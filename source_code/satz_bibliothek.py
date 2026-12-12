"""Satz-Bibliothek KaiScribe (wortlaut-auto-uebernahme-n1, Go Georg 12.12.2026 „ja mach mal so“).

Grundlage: Wortlaut-Jahresauswertung (35.213 eigene Befunde 12/2025–12/2026, maskiert). Automatisch übernommen nur, was
Georgs Regel A erfüllt (≥ 10 Befunde, kein ⚠, nichts Neues an Aussage, nie schärfer, kein Widerspruch zu Normaltext/
Baustein; Mammo/DEXA nie) – Daten: satz_bibliothek.json (Repo-Wurzel, EXE-Bündel, Übungs-Fassung).

Je Eintrag: Standard-Beschreibungssatz + gekoppelter Ergebnis-Wortlaut ("" = kein Ergebnispunkt), Region/Struktur/Befund,
und die Satz-Schablonen der eigenen Original-Formulierungen, die GENAU dasselbe sagen (muster_b/muster_e). Nur ein Satz,
dessen Schablone darunter ist, wird ersetzt – sonst bleibt er wörtlich (nie geraten). Seite/Grad/Höhe/Wert/Strahl kommen
ausschließlich aus dem Originalsatz; was der Standard nicht unterbringt, verhindert den Ersatz (nichts geht verloren).

Genutzt von nur_befund (Teil B): Senf-Übernahme (§8) und „Unverändert zur Voruntersuchung“ (§9) – Wortlaut + Ergebnis-
Kopplung. EINE Bibliothek für alle (Senf, Vorbefund, später Diktat), nicht doppelt.

Rücknahme (Regel E): „Satz N falsch“ (Sprachbefehl bzw. Meldung an Hermes) → Eintrag N aus – nie gelöscht:
- dauerhaft im Repo: "aktiv": false + "aus_grund" (tools/wortlaut/bibliothek_schalter.py aus N --grund …)
- sofort am Arbeitsplatz: Schalter-Datei (JSON {"aus": {"N": {...}}}), Pfad aus KAISCRIBE_SATZ_AUS bzw. config
  (Übung: <basis>/satz_bibliothek_aus.json, EXE: X:\\KaiScribe\\Daten\\satz_bibliothek_aus.json).
Test: tests/offline/test_satz_bibliothek.py (je Eintrag ein Soll-Fall: satz_bibliothek_tests.json).
"""
from __future__ import annotations

import json
import os
import re
import threading
import unicodedata

_HIER = os.path.dirname(os.path.abspath(__file__))
_CACHE: dict = {}
_LOKAL = threading.local()          # „Satz N falsch“ im laufenden Befund (vor dem Schreiben der Schalter-Datei)
SCHALTER_STANDARD = r"X:\KaiScribe\Daten\satz_bibliothek_aus.json"


def _datei():
    import sys as _sys  # noqa: PLC0415
    for d in (_HIER, os.path.dirname(_HIER), getattr(_sys, "_MEIPASS", "")):
        p = os.path.join(d, "satz_bibliothek.json") if d else ""
        if p and os.path.isfile(p):
            return p
    return ""


def daten():
    """satz_bibliothek.json (einmal geladen; fehlt sie → leere Bibliothek, KaiScribe arbeitet wie vorher)."""
    p = _datei()
    stand = os.path.getmtime(p) if p else 0
    if _CACHE.get("stand") != (p, stand):
        d = {"eintraege": []}
        if p:
            try:
                with open(p, encoding="utf-8") as f:
                    d = json.load(f)
            except (OSError, ValueError):
                d = {"eintraege": []}
        _CACHE.clear()
        _CACHE.update(stand=(p, stand), d=d, index=None)
    return _CACHE["d"]


# ── Schalter „Satz N falsch“ ───────────────────────────────────────────────────────────────────────────────────────
def schalter_datei():
    p = os.environ.get("KAISCRIBE_SATZ_AUS")
    if p:
        return p
    return SCHALTER_STANDARD if os.name == "nt" else ""


def aus_nummern(datei=None):
    """Nummern, die aus sind: Repo ("aktiv": false) + Schalter-Datei + im laufenden Befund „Satz N falsch“."""
    aus = {int(e["nr"]) for e in daten().get("eintraege", []) if not e.get("aktiv", True)}
    p = datei if datei is not None else schalter_datei()
    if p:
        try:
            with open(p, encoding="utf-8") as f:
                aus |= {int(k) for k in (json.load(f).get("aus") or {})}
        except (OSError, ValueError, AttributeError, TypeError):
            pass
    aus |= set(getattr(_LOKAL, "aus", ()) or ())
    return aus


def lokal_aus(nummern):
    """Für die Dauer eines Befund-Durchlaufs: diese Nummern gelten als aus („Satz N falsch“ im selben Diktat)."""
    _LOKAL.aus = set(int(n) for n in nummern or ())


def deaktivieren(nr, grund="", datei=None, wer="", jetzt=None):
    """„Satz N falsch“ → Eintrag N in der Schalter-Datei aus (nie löschen). → True, wenn geschrieben."""
    import datetime as _dt  # noqa: PLC0415
    p = datei if datei is not None else schalter_datei()
    if not p or eintrag(nr) is None:
        return False
    try:
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        d = d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        d = {}
    aus = d.setdefault("aus", {})
    if str(int(nr)) not in aus:
        aus[str(int(nr))] = {"grund": grund or "Satz falsch", "wer": wer,
                             "zeit": (jetzt or _dt.datetime.now()).isoformat(timespec="seconds")}
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    os.replace(tmp, p)
    return True


def eintrag(nr):
    try:
        n = int(nr)
    except (TypeError, ValueError):
        return None
    return next((e for e in daten().get("eintraege", []) if int(e["nr"]) == n), None)


# ── Schablone (wie tools/wortlaut/zerlegen.schablone – Gleichheit prüft test_satz_bibliothek) ──────────────────────
SEITE = (r"(?:rechts|links|beidseits|beidseitig|bds\.?|re\.|li\.|rechtsseitig|linksseitig|dext(?:ra|er)?\.?|"
         r"sin(?:istra|ister)?\.?|beider(?:seits)?|rechte[nrms]?|linke[nrms]?|beide[nrms]?)")
GRAD = (r"(?:gering(?:st)?(?:gradig)?(?:e[nrms]?)?|leicht(?:gradig)?(?:e[nrms]?)?|minimal(?:e[nrms]?)?|diskret(?:e[nrms]?)?"
        r"|beginnend(?:e[nrms]?)?|mäßig(?:gradig)?(?:e[nrms]?)?|mittel(?:gradig)?(?:e[nrms]?)?|mäßiggradig(?:e[nrms]?)?"
        r"|deutlich(?:e[nrms]?)?|hochgradig(?:e[nrms]?)?|ausgeprägt(?:e[nrms]?)?|fortgeschritten(?:e[nrms]?)?"
        r"|schwer(?:e[nrms]?)?|massiv(?:e[nrms]?)?|stark(?:e[nrms]?)?)")
HOEHE = r"(?:\b(?:C|Th|TH|L|S|BWK|LWK|HWK|HW|BW|LW)\s?\d{1,2}(?:\s?[/-]\s?(?:C|Th|L|S)?\s?\d{1,2})?\b)"
STRAHL = r"(?:\b(?:Dig(?:itus)?\.?\s?|D\s?|MCP\s?|MTP\s?|PIP\s?|DIP\s?|Strahl\s?|Zehe\s?|Finger\s?|MT\s?|MC\s?)(?:[IVX]{1,4}|\d)\b)"
ZAHL = r"(?:\d+(?:[.,]\d+)?(?:\s?[-–x×]\s?\d+(?:[.,]\d+)?)*\s?(?:mm|cm|ml|°|%|grad\b|mmhg|cm/s|m/s)?)"
_ARTEN = (("höhe", HOEHE, 0), ("strahl", STRAHL, re.I), ("x", r"⟦[^⟧]*⟧", 0), ("wert", ZAHL, re.I),
          ("seite", r"\b" + SEITE + r"(?=\W|$)", re.I), ("grad", r"\b" + GRAD + r"\b", re.I))


def schablone(s: str) -> str:
    t = unicodedata.normalize("NFKC", s or "")
    t = re.sub(HOEHE, " <Höhe> ", t)
    t = re.sub(STRAHL, " <Strahl> ", t, flags=re.I)
    t = re.sub(r"⟦[^⟧]*⟧", " <X> ", t)
    t = re.sub(ZAHL, " <Zahl> ", t, flags=re.I)
    t = re.sub(r"\b" + SEITE + r"(?=\W|$)", " <Seite> ", t, flags=re.I)
    t = re.sub(r"\b" + GRAD + r"\b", " <Grad> ", t, flags=re.I)
    t = t.lower()
    t = re.sub(r"[^\wäöüß<> ]+", " ", t)
    t = re.sub(r"(<seite>\s*)+", "<seite> ", t)
    return re.sub(r"\s+", " ", t).strip()


_VERBINDER = re.compile(r"^\s*(?:,|und|sowie|bis|–|-|/)?\s*(?:(?:,|und|sowie|bis|–|-|/)\s*)?$", re.I)


def werte(s: str):
    """Platzhalter-Werte des Originalsatzes in Satzreihenfolge [(art, text)] – gleiche Reihenfolge der Ersetzungen wie
    schablone(); direkt aufeinanderfolgende gleiche Art („L3/L4 und L4/L5“, „16 bis 18“) = EIN Wert (Originaltext)."""
    t = unicodedata.normalize("NFKC", s or "")
    treffer = []                                     # (start, ende, art)
    frei = [True] * len(t)
    for art, muster, fl in _ARTEN:
        for m in re.finditer(muster, t, fl):
            a, e = m.span()
            while a < e and t[a].isspace():
                a += 1
            while e > a and t[e - 1].isspace():
                e -= 1
            if a >= e or not all(frei[a:e]):
                continue
            for i in range(a, e):
                frei[i] = False
            treffer.append((a, e, art))
    treffer.sort()
    out = []
    for a, e, art in treffer:
        if out and out[-1][0] == art and art in ("höhe", "wert", "strahl") and _VERBINDER.match(t[out[-1][2]:a]):
            out[-1] = (art, out[-1][1], e)
            continue
        out.append((art, a, e))
    return [(art, t[a:e]) for art, a, e in out]


def werte_mit_folgewort(s: str):
    """wie werte(), aber [(art, text, folgewort)] – Folgewort = nächstes Wort nach dem Wert im Original."""
    t = unicodedata.normalize("NFKC", s or "")
    out, pos = [], 0
    for art, w in werte(t):
        i = t.find(w, pos)
        pos = i + len(w) if i >= 0 else pos
        m = re.match(r"\s*([A-Za-zÄÖÜäöüß][\wÄÖÜäöüß'-]*)", t[pos:]) if i >= 0 else None
        out.append((art, w, m.group(1) if m else ""))
    return out


# ── Grad-Endung (Adjektiv vor Nomen bzw. Adverb vor Adjektiv) ───────────────────────────────────────────────────────
_GRAD_STAMM = re.compile(r"^(gering(?:st)?(?:gradig)?|leicht(?:gradig)?|minimal|diskret|beginnend|mäßig(?:gradig)?|"
                         r"mittel(?:gradig)?|deutlich|hochgradig|ausgeprägt|fortgeschritten|schwer|massiv|stark)", re.I)
_MASK = ("mus", "stand", "erguss", "sporn", "befund", "aspekt", "spalt", "buckel", "rest", "schatten", "defekt",
         "knochen", "tiefstand", "hochstand", "schiefstand")


def _endung_fuer(wort):
    w = (wort or "").lower().strip(".,;:")
    if not w:
        return ""
    if w[:1].islower() and not (wort or "")[:1].isupper():                 # Adjektiv/Partizip folgt
        for e in ("en", "er", "es", "e"):
            if w.endswith(e):
                return e
        return ""
    if w.endswith(_MASK):
        return "er"
    return "e"                                                             # -ose/-ie/-ung/-itis … und Mehrzahl


def _grad_form(token, folgewort_alt, folgewort_neu):
    """Grad-Wort des Originals an die neue Stelle anpassen – gleiches Folgewort → Original unverändert."""
    if (folgewort_alt or "").lower() == (folgewort_neu or "").lower():
        return token
    m = _GRAD_STAMM.match(token or "")
    if not m:
        return token
    stamm = m.group(1).lower()
    neu_klein = (folgewort_neu or "")[:1].islower()
    alt_klein = (folgewort_alt or "")[:1].islower()
    if neu_klein and alt_klein and token.lower() == stamm:                 # „gering verstärkte“ bleibt Adverb
        return stamm
    return stamm + _endung_fuer(folgewort_neu)


def schluessel(sch):
    """Schablone → Such-Schlüssel: Grad und Seite sind optional (fehlt die Stelle im Standard, bleibt der Wert übrig →
    kein Ersatz), mehrere Höhen/Zahlen/Strahlen hintereinander („L3/L4 und L4/L5“) = ein Wert."""
    k = re.sub(r"<(höhe|zahl|strahl)>(?:\s(?:und |sowie |bis )?<\1>)+", r"<\1>", sch or "")
    k = re.sub(r"<(?:grad|seite)>", " ", k)
    return re.sub(r"\s+", " ", k).strip()


# ── Index / Treffer ────────────────────────────────────────────────────────────────────────────────────────────────
def _index():
    d = daten()
    if _CACHE.get("index") is None:
        idx = {}
        for e in d.get("eintraege", []):
            for teil, feld in (("B", "muster_b"), ("E", "muster_e")):
                for m in e.get(feld) or []:
                    lst = idx.setdefault((teil, schluessel(m)), [])
                    if e not in lst:
                        lst.append(e)
        _CACHE["index"] = idx
    return _CACHE["index"]


def region_von(titel):
    """Abschnitts-Titel → Blatt der Auswertung („Knie“, „Hüfte/Becken“ …) laut satz_bibliothek.json/regionen."""
    t = (titel or "").lower()
    for name, muster in daten().get("regionen") or []:
        if re.search(muster, t):
            return name
    return None


_EINHEIT = re.compile(r"^\s?(mm|cm|ml|°|%)")


def _seite_wort(wert, art_stelle):
    w = (wert or "").lower().strip(". ")
    if w.startswith(("rechts", "rechte", "dext", "re")):
        stamm, adj = "rechts", "recht"
    elif w.startswith(("links", "linke", "sin", "li")):
        stamm, adj = "links", "link"
    elif w.startswith(("beid", "bds")):
        stamm, adj = "beidseits", "beid"
    else:
        return None
    if art_stelle == "fuge":                         # „<Seite>konvexe“
        return stamm if stamm != "beidseits" else None
    if art_stelle in ("der", "die", "das"):
        return adj + "e" if stamm != "beidseits" else "beiden" if art_stelle == "die" else None
    if art_stelle in ("den", "dem", "des"):
        return adj + "en" if stamm != "beidseits" else None
    return stamm


def _fuellen(ziel, vorrat, seite_titel=None, satzanfang=True, streng=True):
    """Standard-Satz mit Platzhaltern + Werte (je Art eine Liste) → Text oder None (Lücke, die nicht weg darf)."""
    fugen = list(vorrat.get("fuge") or [])
    folge = {k: list(v) for k, v in (vorrat.get("_folge") or {}).items()}
    vorrat = {k: list(v) for k, v in vorrat.items() if k not in ("fuge", "_folge")}
    fest = re.sub(r"<[^>]+>", " ", ziel)
    for k in ("höhe", "wert", "strahl"):                       # steht der Wert wörtlich im Standard („C7“, „12.“) → verbraucht
        for w in list(vorrat.get(k) or []):
            if re.search(r"(?<![\wÄÖÜäöüß])" + re.escape(w) + r"(?![\wÄÖÜäöüß])", fest):
                i = vorrat[k].index(w)
                vorrat[k].pop(i)
                if folge.get(k):
                    folge[k].pop(i)
    hat_wert = "<Wert>" in ziel
    teile = re.split(r"(<(?:Seite|Grad|Höhe|Wert|Strahl)>)", ziel)
    out = []
    for i, tl in enumerate(teile):
        if not (tl.startswith("<") and tl.endswith(">")):
            out.append(tl)
            continue
        art = tl[1:-1].lower()
        davor = "".join(out)
        danach = teile[i + 1] if i + 1 < len(teile) else ""
        quelle = vorrat.get(art) or []
        if art == "höhe" and not quelle and not hat_wert:
            quelle = vorrat.get("wert") or []          # Zahnschema „Wurzelbehandelter 16“: Zahl statt Höhe
            art_q = "wert"
        else:
            art_q = art
        if art == "seite":
            m = re.search(r"\b(der|die|das|den|dem|des)\s*$", davor, re.I)
            stelle = "fuge" if re.match(r"[a-zäöü]", danach) else (m.group(1).lower() if m else "frei")
            if not quelle and stelle == "fuge" and fugen:
                out.append(fugen.pop(0).lower())
                continue
            if quelle:
                q = quelle[0]
                if stelle in ("der", "die", "das", "den", "dem", "des") and re.fullmatch(r"(?i)(recht|link|beid)e[nrms]?", q):
                    w = q.lower()                                   # Adjektiv-Form des Originals („der linken“)
                else:
                    w = _seite_wort(q, stelle)
                if w is None:
                    return None
                vorrat[art_q] = quelle[1:]
                out.append(w)
                continue
            if seite_titel and stelle == "frei" and _seite_wort(seite_titel, "frei"):
                out.append(_seite_wort(seite_titel, "frei"))
                continue
            if stelle != "frei" or re.search(r"\bnach\s*$", davor, re.I):
                return None
            out.append("")                                   # Seite nicht genannt → weglassen
            continue
        if art == "grad":
            if quelle:
                vorrat[art_q] = quelle[1:]
                fw_alt = (folge.get("grad") or [""]).pop(0) if folge.get("grad") else ""
                fw_neu = (re.match(r"\s*([A-Za-zÄÖÜäöüß][\wÄÖÜäöüß'-]*)", danach) or [None, ""])[1] or ""
                if not "".join(out).strip():                    # Satzanfang = Nominativ: Endung neu bestimmen
                    fw_alt = "\x00"
                out.append(_grad_form(quelle[0], fw_alt, fw_neu).lower())
            else:
                out.append("")
            continue
        if not quelle:
            return None                                       # Höhe/Wert/Strahl fehlt → Satz bliebe lückenhaft
        w = quelle[0]
        vorrat[art_q] = quelle[1:]
        if art == "wert":
            m = _EINHEIT.match(danach)
            if m:
                w = re.sub(r"\s?" + re.escape(m.group(1)) + r"$", "", w)
        out.append(w)
    rest = sum(len(v) for k, v in vorrat.items() if k not in ("x",)) + (len(fugen) if streng else 0)
    if rest and streng:
        return None                                           # Original hatte mehr Angaben → nichts verlieren
    t = "".join(out)
    t = re.sub(r"\s+([.,;:)])", r"\1", re.sub(r"\(\s+", "(", re.sub(r"\s{2,}", " ", t))).strip()
    t = re.sub(r"\s+$", "", t)
    if satzanfang and t:
        t = t[:1].upper() + t[1:]
    if t and not t.endswith((".", "!", "?", ":")):
        t += "."
    return t


def _vorrat(satz):
    v = {}
    folge = {}
    for art, w, fw in werte_mit_folgewort(satz):
        v.setdefault(art, []).append(w)
        folge.setdefault(art, []).append(fw)
    v["fuge"] = re.findall(r"(?i)\b(rechts|links)(?=konvex)", satz or "")
    v["_folge"] = folge
    return v


def _einheit_verloren(satz, text):
    """Wort direkt nach einem Messwert im Original („10 Jahre“) muss im Standard-Satz stehen – sonst ginge es verloren."""
    neu = (text or "").lower()
    for art, _w, fw in werte_mit_folgewort(satz):
        if art == "wert" and fw and fw.lower() in ("jahre", "jahren", "monate", "monaten", "wochen", "tage", "zähne",
                                                     "segmente", "stück", "fach", "mal") and fw.lower() not in neu:
            return True
    return False


def treffer(satz, teil="B", region=None, seite=None):
    """Satz → {nr, alt, text, ergebnis, eintrag} oder None. teil "B" = Beschreibung (text = Standard-Beschreibung,
    ergebnis = gekoppelter Ergebnis-Wortlaut oder "" = kein Ergebnispunkt bzw. None = nicht bildbar), "E" = Ergebnis-
    Satz (text = Standard-Ergebnis). region = Blatt (region_von(titel)); seite = Seite aus dem Titel (nur Ergebnis)."""
    s = " ".join(str(satz or "").split())
    if not s or "⟦" in s:
        return None
    sch = schluessel(schablone(s))
    kand = [e for e in _index().get((teil, sch), []) if int(e["nr"]) not in aus_nummern()]
    if region:
        k2 = [e for e in kand if e.get("region") == region]
        kand = k2 or [e for e in kand if not e.get("region")]
    if not kand:
        return None
    if len({(e["beschreibung"], e["ergebnis"]) for e in kand}) > 1:
        return None                                           # mehrdeutig → wörtlich lassen
    e = kand[0]
    vorrat = _vorrat(s)
    ziel = e["beschreibung"] if teil == "B" else e["ergebnis"]
    if not ziel:
        return None
    text = _fuellen(ziel, vorrat, seite_titel=seite if teil == "E" else None)
    if not text or _einheit_verloren(s, text):
        return None
    erg = None
    if teil == "B":
        # Ergebnis = Zusammenfassung: darf Angaben der Beschreibung weglassen (Messwert, 2. Höhe), nie dazuerfinden
        erg = "" if not e.get("ergebnis") else _fuellen(e["ergebnis"], vorrat, seite_titel=seite, streng=False)
    return {"nr": int(e["nr"]), "alt": s, "text": text, "ergebnis": erg, "eintrag": e}


def anwenden(satz, teil="B", region=None, seite=None):
    """→ (Text, nr|None): Standard-Wortlaut, wenn der Satz in der Bibliothek ist, sonst unverändert."""
    t = treffer(satz, teil, region, seite)
    if not t:
        return satz, None
    return t["text"], t["nr"]
