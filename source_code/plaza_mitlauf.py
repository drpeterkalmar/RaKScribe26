"""Plaza-Mitlauf (kaiscribe-geruest-n2, Phase 2 von Georgs Gerüst 11.12.2026) – NUR LESEN, NUR PROTOKOLL.

Eine Woche lang wird je CAS-Auftrag festgehalten, was CAS (Leistungen), Plaza (Serien des Tages) und Diktat über die
untersuchten Regionen sagen. KEINE Wirkung im Befund, keine Hinweise, keine Anzeige. KaiScribe macht selbst keine
DICOM-Abfrage: die Automaten-VM fragt die Plaza per C-FIND (nur Serien-Ebene: BodyPartExamined, Laterality,
SeriesDescription, Anzahl Bilder, StationName; ris-mods weiche/plaza_mitlauf.py) und legt die Serienliste des Tages ab:

  <ordner>\\serien_<JJJJMMTT>.json   {format: "plaza-serien/1", stand, find_s, fehler, auftraege: {<AccNo>: [
                                      {mod, teil, seite, text, n, station, zeit}]}}      (keine Namen/PID/UIDs)
KaiScribe liest die Datei im Hintergrund (Thread, nie warten, Fehler nur ins Log) und hängt je Ereignis eine Zeile an
  <ordner>\\mitlauf_<JJJJMMTT>.jsonl  {zeit, ereignis: offen|befund, nr, rechner, kuerzel, cas, plaza, diktat,
                                      nur_cas, nur_plaza, nicht_diktiert, stimmt, geraete, lese_ms, alter_s, bild_bis_export_s}
Die Abend-Auswertung je Gerät (auswertung_<JJJJMMTT>.txt) schreibt die VM aus diesen Zeilen (auswertung() hier = Gate).
Schalter: config.ini PLAZA_MITLAUF (Ordner; aus = kein Mitlauf).
"""
from __future__ import annotations

import datetime as _dt
import json
import os
import re
import threading
import time

FORMAT = "plaza-serien/1"

# Region → Schlüsselwörter (Kleinschrift, Wortanfang). Reihenfolge: spezifisch vor allgemein (Ganzbein vor Knie usw.).
REGIONEN = (
    ("ganzbein", ("ganzbein", "ganze bein", "lower limb", "lowerlimb", "leg length", "beinachse", "lama", "beinlänge")),
    ("hws", ("hws", "halswirbel", "c-spine", "cspine", "cervical")),
    ("bws", ("bws", "brustwirbel", "t-spine", "tspine", "thoracic spine")),
    ("lws", ("lws", "lendenwirbel", "l-spine", "lspine", "lumbar")),
    ("gws", ("gws", "ganzwirbel", "ganze wirbel", "whole spine", "wholespine", "skoliose")),
    ("becken", ("becken", "pelvis", "iliosakral", "isg", "sacrum", "kreuzbein")),
    ("huefte", ("hüft", "huef", "hueft", "hip", "femurkopf", "coxa")),
    ("knie", ("knie", "knee", "patella", "kniescheibe")),
    ("ogs", ("sprunggelenk", "osg", "ogs", "ankle", "knöchel", "malleol")),
    ("fuss", ("fuß", "fuss", "foot", "vorfuß", "vorfuss", "zehe", "toe", "calcaneus", "ferse")),
    ("schulter", ("schulter", "shoulder", "humeruskopf", "ac-gelenk", "acg", "clavicula", "schlüsselbein")),
    ("ellbogen", ("ellbogen", "ellenbogen", "elbow")),
    ("hand", ("hand", "finger", "daumen", "thumb", "kahnbein", "scaphoid", "carpus", "wrist", "handgelenk")),
    ("unterarm", ("unterarm", "forearm", "radius", "ulna")),
    ("oberarm", ("oberarm", "humerus")),
    ("unterschenkel", ("unterschenkel", "tibia", "fibula")),
    ("oberschenkel", ("oberschenkel", "femur")),
    ("thorax", ("thorax", "lunge", "chest", "rippe", "rib", "sternum")),
    ("abdomen", ("abdomen", "abdom", "bauch")),
    ("schaedel", ("schädel", "schaedel", "skull", "nasenneben", "nnh", "kiefer", "opg", "orthopantomo")),
    ("mamma", ("mamma", "mammo", "breast")),
)
# DICOM BodyPartExamined (Plaza schreibt Englisch, oft Großschrift) → Region
BODYPART = {
    "KNEE": "knie", "PATELLA": "knie", "SHOULDER": "schulter", "CLAVICLE": "schulter", "HIP": "huefte",
    "PELVIS": "becken", "SACRUM": "becken", "CSPINE": "hws", "TSPINE": "bws", "LSPINE": "lws", "SPINE": "gws",
    "WHOLESPINE": "gws", "CHEST": "thorax", "RIB": "thorax", "STERNUM": "thorax", "ABDOMEN": "abdomen",
    "SKULL": "schaedel", "HEAD": "schaedel", "SINUS": "schaedel", "JAW": "schaedel", "HAND": "hand",
    "FINGER": "hand", "THUMB": "hand", "WRIST": "hand", "ELBOW": "ellbogen", "FOREARM": "unterarm",
    "ARM": "oberarm", "HUMERUS": "oberarm", "FOOT": "fuss", "TOE": "fuss", "CALCANEUS": "fuss", "ANKLE": "ogs",
    "LEG": "unterschenkel", "LOWERLEG": "unterschenkel", "TIBIA": "unterschenkel", "FEMUR": "oberschenkel",
    "THIGH": "oberschenkel", "LOWERLIMB": "ganzbein", "EXTREMITY": "", "BREAST": "mamma",
}
_SEITE_RE = (("re", re.compile(r"\b(rechts?|re\.?|r|right|dx|dext)\b", re.I)),
             ("li", re.compile(r"\b(links?|li\.?|l|left|sin)\b", re.I)))
# kaiscribe-geruest-n3: Leistungen, die die Plaza-Abfrage (nur CR/DX) nie sieht – Sono, Mammo, DEXA, MR, CT. Ohne diesen
# Filter zählten z. B. „Mammasonographie beidseits“ oder Sono neben Röntgen als CAS-Region (falsches nur_cas).
_NICHT_CRDX_RE = re.compile(r"sonogra|ultraschall|mammogra|osteodensit|dexa|magnetreson|kernspin|computertomo|"
                            r"(?<![a-zäöüß])(?:us|mrt?|ct)(?![a-zäöüß])", re.I)
_BDS_RE = re.compile(r"\b(beidseits|bds\.?|beide|bilateral|bilat)\b", re.I)


def region_aus_text(text: str) -> str:
    """Erste passende Region eines Textes (CAS-Leistung, SeriesDescription) oder ''."""
    t = " " + str(text or "").lower() + " "
    for reg, worte in REGIONEN:
        for w in worte:
            if re.search(r"(?<![a-zäöüß])" + re.escape(w), t):
                return reg
    return ""


def regionen_im_text(text: str) -> list[str]:
    """Alle Regionen, die ein (Diktat-)Text nennt (Reihenfolge des Vorkommens, ohne Doppelte)."""
    t = " " + str(text or "").lower() + " "
    funde = []
    for reg, worte in REGIONEN:
        pos = [m.start() for w in worte for m in re.finditer(r"(?<![a-zäöüß])" + re.escape(w), t)]
        if pos:
            funde.append((min(pos), reg))
    aus = []
    for _p, reg in sorted(funde):
        if reg not in aus:
            aus.append(reg)
    # Ganzbein schließt Knie/Hüfte als Wortteil nicht aus – nur Doppelnennung durch „Ganzbein“ selbst vermeiden
    return aus


def seite_aus_text(text: str) -> str:
    t = str(text or "")
    if _BDS_RE.search(t):
        return "bds"
    for s, rx in _SEITE_RE:
        if rx.search(t):
            return s
    return ""


def _seite_norm(s: str) -> str:
    s = str(s or "").strip().lower()
    if s in ("r", "re", "rechts", "right"):
        return "re"
    if s in ("l", "li", "links", "left"):
        return "li"
    if s in ("b", "bds", "beidseits", "beide"):
        return "bds"
    return ""


def _mit_seite(reg: str, seite: str) -> str:
    return f"{reg} {seite}" if reg and seite else reg


def cas_regionen(leistungen) -> list[str]:
    """CAS-Leistungen → ['knie re', 'ganzbein', …] (ohne Abrechnungsposten)."""
    aus = []
    for l in leistungen or []:
        if not isinstance(l, dict) or l.get("ohne_vorlage"):
            continue
        if _NICHT_CRDX_RE.search(str(l.get("text") or "")):
            continue
        reg = region_aus_text(f"{l.get('text') or ''} {l.get('kurz') or ''}")
        if not reg:
            continue
        seite = _seite_norm(l.get("seite")) or seite_aus_text(l.get("text"))
        r = _mit_seite(reg, seite)
        if r not in aus:
            aus.append(r)
    return aus


def serie_region(s: dict) -> str:
    """Plaza-Serie {teil, seite, text} → 'knie re' bzw. 'knie' ('' = nicht zuordenbar, z. B. Dosis-/SC-Serie)."""
    teil = re.sub(r"[^A-Z]", "", str(s.get("teil") or "").upper())
    reg = BODYPART.get(teil, "") or region_aus_text(s.get("text"))
    if not reg:
        return ""
    seite = _seite_norm(s.get("seite")) or seite_aus_text(s.get("text"))
    return _mit_seite(reg, seite)


def accessions(nr: str, leistungen=None) -> set[str]:
    """AccNo dieses Auftrags: Diktatnummer selbst, Accession je Leistung (Diktatnummer + Ziffer)."""
    aus = {str(nr or "").strip()} - {""}
    for l in leistungen or []:
        if isinstance(l, dict) and l.get("accession"):
            aus.add(str(l["accession"]).strip())
    return aus


def serien_fuer(daten: dict, nr: str, leistungen=None) -> list[dict]:
    """Serien der Tagesliste zu diesem Auftrag (AccNo = Diktatnummer oder Diktatnummer + 1 Ziffer)."""
    nr = str(nr or "").strip()
    if not nr or not isinstance(daten, dict):
        return []
    acc = accessions(nr, leistungen)
    aus = []
    for a, serien in (daten.get("auftraege") or {}).items():
        a = str(a).strip()
        if a in acc or (len(a) == len(nr) + 1 and a.startswith(nr) and a[-1:].isdigit()):
            aus += [s for s in serien or [] if isinstance(s, dict)]
    return aus


def _basis(r: str) -> str:
    return r.split(" ")[0]


def vergleich(cas: list[str], plaza: list[str], diktat: list[str] | None) -> dict:
    """Regionen-Abgleich. Seite zählt nur, wenn beide Seiten eine Seite nennen (sonst Region allein)."""
    def passt(a, b):
        if _basis(a) != _basis(b):
            return False
        sa, sb = a[len(_basis(a)):].strip(), b[len(_basis(b)):].strip()
        return not sa or not sb or sa == sb or "bds" in (sa, sb)
    nur_cas = [c for c in cas if not any(passt(c, p) for p in plaza)] if plaza else []
    nur_plaza = [p for p in plaza if not any(passt(p, c) for c in cas)]
    seiten = [c for c in cas if any(_basis(c) == _basis(p) for p in plaza) and not any(passt(c, p) for p in plaza)]
    aus = {"cas": cas, "plaza": plaza, "nur_cas": nur_cas, "nur_plaza": nur_plaza, "seite_anders": seiten,
           "stimmt": bool(plaza) and not nur_cas and not nur_plaza}
    if diktat is not None:
        d = {_basis(x) for x in diktat}
        aus["diktat"] = diktat
        aus["nicht_diktiert"] = [c for c in cas if _basis(c) not in d]
    return aus


def lesen(ordner: str, tag: str | None = None) -> tuple[dict | None, float, float | None]:
    """Serienliste des Tages lesen → (daten|None, lese_ms, alter_s). Fehlt/kaputt → (None, ms, None)."""
    tag = tag or _dt.date.today().strftime("%Y%m%d")
    t0 = time.perf_counter()
    pfad = os.path.join(ordner, f"serien_{tag}.json")
    try:
        with open(pfad, encoding="utf-8") as f:
            daten = json.load(f)
        alter = time.time() - os.path.getmtime(pfad)
    except (OSError, ValueError):
        return None, round((time.perf_counter() - t0) * 1000, 1), None
    if not isinstance(daten, dict) or daten.get("format") != FORMAT:
        return None, round((time.perf_counter() - t0) * 1000, 1), None
    return daten, round((time.perf_counter() - t0) * 1000, 1), round(alter, 1)


def _hms_s(hms: str) -> int | None:
    h = re.sub(r"\D", "", str(hms or ""))[:6]
    if len(h) < 4:
        return None
    h = h.ljust(6, "0")
    return int(h[:2]) * 3600 + int(h[2:4]) * 60 + int(h[4:6])


def zeile(ereignis: str, nr: str, leistungen, daten: dict | None, diktat: str | None = None, *, lese_ms=None,
          alter_s=None, rechner="", kuerzel="", jetzt=None) -> dict:
    """Eine Protokollzeile (ohne Patientendaten, ohne Diktattext: nur Regionen)."""
    t = jetzt or _dt.datetime.now()
    if diktat is not None and not str(diktat).strip():
        diktat = None    # kaiscribe-geruest-n3: leerer Text = kein Diktat bekannt (sonst „nicht diktiert“ für alles)
    serien = serien_fuer(daten or {}, nr, leistungen)
    plaza = []
    for s in serien:
        r = serie_region(s)
        if r and r not in plaza:
            plaza.append(r)
    v = vergleich(cas_regionen(leistungen), plaza, regionen_im_text(diktat) if diktat is not None else None)
    bild = None
    stand = _hms_s(str((daten or {}).get("stand") or "")[11:19])
    zeiten = [x for x in (_hms_s(s.get("zeit")) for s in serien) if x is not None]
    if stand is not None and zeiten:
        bild = stand - max(zeiten)
    z = {"zeit": t.strftime("%Y-%m-%d %H:%M:%S"), "ereignis": ereignis, "nr": str(nr or ""), "rechner": rechner,
         "kuerzel": kuerzel, "liste": daten is not None, "serien": len(serien),
         "geraete": sorted({str(s.get("station") or "?") for s in serien}), **v,
         "lese_ms": lese_ms, "alter_s": alter_s, "bild_bis_export_s": bild,
         "find_s": (daten or {}).get("find_s")}
    return z


def log_text(z: dict) -> str:
    """Kurze Logzeile [PLAZA] (nur Regionen/Zahlen)."""
    if not z.get("liste"):
        return f"[PLAZA] {z['nr']} {z['ereignis']}: keine Serienliste (lesen {z.get('lese_ms')} ms)"
    teile = [f"CAS={','.join(z['cas']) or '-'}", f"Plaza={','.join(z['plaza']) or '-'}"]
    if "diktat" in z:
        teile.append(f"Diktat={','.join(z['diktat']) or '-'}")
    if z["nur_cas"]:
        teile.append(f"nur_CAS={','.join(z['nur_cas'])}")
    if z["nur_plaza"]:
        teile.append(f"nur_Plaza={','.join(z['nur_plaza'])}")
    if z.get("nicht_diktiert"):
        teile.append(f"nicht_diktiert={','.join(z['nicht_diktiert'])}")
    return (f"[PLAZA] {z['nr']} {z['ereignis']}: {' '.join(teile)} stimmt={'ja' if z['stimmt'] else 'nein'} "
            f"Geräte={','.join(z['geraete']) or '-'} lesen={z.get('lese_ms')} ms Liste_alt={z.get('alter_s')} s")


def schreiben(ordner: str, z: dict) -> str | None:
    """Zeile an mitlauf_<JJJJMMTT>.jsonl anhängen (Ordner fehlt → nichts)."""
    if not ordner or not os.path.isdir(ordner):
        return None
    pfad = os.path.join(ordner, f"mitlauf_{z['zeit'][:10].replace('-', '')}.jsonl")
    with open(pfad, "a", encoding="utf-8") as f:
        f.write(json.dumps(z, ensure_ascii=False) + "\n")
    return pfad


def im_hintergrund(ordner: str, ereignis: str, nr: str, leistungen, diktat=None, *, log=None, rechner="", kuerzel=""):
    """Lesen + protokollieren in einem Daemon-Thread. Kehrt sofort zurück (→ Thread oder None); nie Wirkung im Befund."""
    if not ordner or not nr:
        return None
    leistungen = [dict(l) for l in leistungen or [] if isinstance(l, dict)]

    def lauf():
        try:
            if not os.path.isdir(ordner):       # Ordner (noch) nicht angelegt → Mitlauf still aus (im Thread: X: kann hängen)
                return
            daten, ms, alter = lesen(ordner)
            z = zeile(ereignis, nr, leistungen, daten, diktat, lese_ms=ms, alter_s=alter, rechner=rechner,
                      kuerzel=kuerzel)
            schreiben(ordner, z)
            if log:
                log(log_text(z))
        except Exception as ex:  # noqa: BLE001 – Mitlauf darf nie stören
            if log:
                log(f"[PLAZA] {nr} {ereignis}: Fehler {type(ex).__name__}")
    th = threading.Thread(target=lauf, name="plaza-mitlauf", daemon=True)
    th.start()
    return th


def auswertung(zeilen: list[dict]) -> dict[str, dict]:
    """Je Gerät: Aufträge (letzte Zeile je Nr), mit Plaza-Serien, stimmt, nur_cas, nur_plaza, seite_anders,
    nicht_diktiert, Mittel/Max „Bild → Export“ (s). Ohne Serien: Gerät „ohne_plaza“."""
    letzte: dict[str, dict] = {}
    for z in zeilen:
        if isinstance(z, dict) and z.get("nr"):
            alt = letzte.get(z["nr"])
            if alt is None or (z.get("ereignis") == "befund" or alt.get("ereignis") != "befund"):
                letzte[z["nr"]] = z
    aus: dict[str, dict] = {}
    for z in letzte.values():
        for g in (z.get("geraete") or ["ohne_plaza"]) if z.get("serien") else ["ohne_plaza"]:
            a = aus.setdefault(g, {"auftraege": 0, "stimmt": 0, "nur_cas": 0, "nur_plaza": 0, "seite_anders": 0,
                                   "nicht_diktiert": 0, "bild_export_s": []})
            a["auftraege"] += 1
            a["stimmt"] += 1 if z.get("stimmt") else 0
            for k in ("nur_cas", "nur_plaza", "seite_anders", "nicht_diktiert"):
                a[k] += 1 if z.get(k) else 0
            if isinstance(z.get("bild_bis_export_s"), (int, float)):
                a["bild_export_s"].append(z["bild_bis_export_s"])
    return aus
