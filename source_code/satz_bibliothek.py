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

import contextvars
import json
import os
import re
import threading
import unicodedata

import befund_texte as _bt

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


# ── kaiscribe-gelerntes-einbauen-n1 (Georg Riegler 26.12.2026 „Du sollst es schon in Kaiscribe einbauen“) ──────────────
# Klassifikationen und Krankheitsbilder aus Georgs Lehrbuch (Juli 2026): satz_bibliothek.json → „klassifikationen“.
# „Pipkin 2 rechts.“ → Befund = NUR, was der Typ laut Definition heißt; Ergebnis = Diagnose + Klassifikation + Seite.
# Grad, Typ und Seite kommen nur aus dem Diktat. Steht im Satz etwas, das hier nicht eindeutig verstanden wird
# (Verneinung, Verdacht, Verlauf, eigene Beschreibung), bleibt er wörtlich wie diktiert.
_ZAHL = {"eins": 1, "zwei": 2, "drei": 3, "vier": 4, "fünf": 5, "sechs": 6}
_ROEM = ["", "I", "II", "III", "IV", "V", "VI"]
_TYP = r"(?P<t>VI|IV|V|I{1,3}|[1-6]|eins|zwei|drei|vier|fünf|sechs)(?P<z>\s?[abc])?"
_TYP_BST = r"(?P<t>[ABCD])(?P<z>\s?[1-3](?:\.\d)?)?"
_TYPWORT = r"(?:typ|grad|stadium|stufe|klasse)"
_SEITE_K = r"(?:rechts|links|beidseits|rechtsseitig|linksseitig)"
_KL_NICHT = re.compile(
    r"(?<![\wäöüß])(?:kein\w*|nicht\s+(?:nachweis|abgrenz|sicher)\w*|ohne\s+(?:nachweis|hinweis|anhalt)\w*|ausschlu\w+|verdacht\w*|v\.?\s?a|fraglich\w*|"
    r"möglich\w*|dd|differen[tz]\w*|zustand|z\.\s?n|status|st\.\s?p|alte?[rnsm]?|konsolidiert\w*|verheilt\w*|operiert\w*|"
    r"versorgt\w*|osteosynthe\w*|bekannt\w*|vergleich\w*|unverändert\w*|vor(?:aufnahme|untersuchung|befund)\w*|klassifizier\w*|"
    r"oder|bzw|eher|am\s+ehesten|kontrolle|empfohlen|falls)(?![\wäöüß])|\?", re.I)
_KL_STOPP = {"einer", "eines", "einem", "durch", "zwischen", "sowie", "rechts", "links", "beidseits", "ohne", "nicht",
             "gegenüber", "beiden", "beide", "komplette", "inkomplette"}


# kaiscribe-klassifikation-erkennen-n1 (Georg 26.12.2026 17:31): auch Genant, Castellvi, Neer, Rockwood → Beschreibung;
# nur an, wenn nur_befund.klassifikation_erkennen_an() für diesen Lauf gilt (nur_befund._rendern setzt den Wert)
ERKENNEN = contextvars.ContextVar("sb_klass_erkennen", default=False)


def _staemme(s):
    """Inhaltswörter als 5-Buchstaben-Stämme; Zusammensetzungen zählen über ihren Bestandteil (Fibulafraktur ~ Fibula)."""
    return {w[:5] for w in re.findall(r"[a-zäöüß]{5,}", (s or "").lower().replace("scaph", "skaph")) if w not in _KL_STOPP}


def _eigen_beschrieben(bef, andere):
    """Hat der Arzt dieselbe Stelle selbst beschrieben? (mindestens die Hälfte der Inhaltswörter in einem anderen Satz)"""
    st = _staemme(bef)
    return any(len([x for x in st if x in (a or "").lower()]) * 2 >= len(st) for a in andere) if st else False


def _kl_index():
    d = daten()
    if _CACHE.get("klass") is None:
        out = []
        for e in d.get("klassifikationen") or []:
            if e.get("aktiv", True):
                out.append(dict(e, _titel=re.compile(e["titel"], re.I), _nicht=re.compile(e.get("titel_nicht") or r"(?!x)x", re.I),
                                _name=re.compile(r"(?<![\wäöüß])(?:%s)(?![\wäöüß])" % e["name"], re.I),
                                _diag=re.compile(r"(?<![\wäöüß])(?:%s)(?![\wäöüß])" % e["diag"], re.I) if e.get("diag") else None,
                                _ort=re.compile(r"(?:%s)(?![\wäöüß])" % e["ort"], re.I) if e.get("ort") else None))
        _CACHE["klass"] = out
    return _CACHE["klass"]


def _kl_typ(m, e):
    t = m.group("t")
    if e.get("typart") == "buchstabe":
        return t.upper(), (m.group("z") or "").replace(" ", "")
    n = _ZAHL.get(t.lower()) or (int(t) if t.isdigit() else _ROEM.index(t.upper()))
    return _ROEM[n], (m.group("z") or "").strip().lower()


def _kl_kanon(s, e):
    """BAMIC wird durcheinander diktiert („2b Verletzung des M. soleus nach BAMIC“) → „BAMIC 2b Verletzung des M. soleus“."""
    if e.get("typart") != "ziffer":
        return s
    mn, mt = e["_name"].search(s), re.search(r"(?<![\wäöüß.,])([1-4])\s?([abc])(?![\wäöüß])", s)
    if not mn or not mt:
        return s
    rest = s
    for m in sorted((mn, mt), key=lambda x: -x.start()):
        rest = rest[:m.start()] + " " + rest[m.end():]
    return "BAMIC " + mt.group(1) + mt.group(2) + " " + re.sub(r"\s+", " ", re.sub(r"(?<!\w)(?:nach|der|typ|grad)\s*$", "", rest.strip()))


def _kl_treffer(s, e):
    """Name + Typ in einem Diktatsatz → (Anfang, Ende, Typ, Zusatz) oder None."""
    if not e.get("typen"):
        m = e["_name"].search(s)
        return (m.start(), m.end(), "", "") if m else None
    s = _kl_kanon(s, e)
    typ = _TYP_BST if e.get("typart") == "buchstabe" else _TYP
    n = e["name"]
    tw = "" if e.get("typwort_noetig") else "?"               # „Anterolisthese L4/L5 Grad 1“: ohne „Grad“ ist die Zahl kein Typ
    for rx in (rf"(?<![\wäöüß])(?:nach\s+)?(?:{n})(?:\s*-?\s*(?:fraktur|klassifikation))?[\s,-]*(?:{_TYPWORT}[\s-]*){tw}{typ}(?![\wäöüß%])(?:\s*-?\s*fraktur(?![\wäöüß]))?",
               rf"(?<![\wäöüß]){_TYPWORT}[\s-]*{typ}(?:\s*-\s*fraktur)?[\s,-]*(?:nach\s+)?(?:der\s+)?(?:{n})(?:\s*-?\s*klassifikation)?(?![\wäöüß])"):
        m = re.search(rx, s, re.I)
        # Typ nur als Ziffer, römisch groß oder Zahlwort – „c“/„i“ aus dem Fließtext ist kein Typ
        if m and (m.group("t").isdigit() or m.group("t").lower() in _ZAHL or m.group("t").isupper()):
            t, z = _kl_typ(m, e)
            return m.start(), m.end(), t, z
    return None


_AGGR = re.compile(                                               # Lehrbuch „Listhese bei Funktionsaufnahmen“
    r"^(?P<d>(?:Antero|Retro)listhese)\s+(?:von\s+)?(?P<a>(?:C|Th|L)\s?\d{1,2})\s*(?:gegenüber|gegen|zu|auf|/|-)?\s*(?P<b>(?:C|Th|L|S)\s?\d{1,2})"
    r"(?:\s+in\s+(?:der\s+)?(?:Ante|Retro)flexion|\s+in\s+(?:der\s+)?Neutral\w*)?\s+(?:mit|um|von)\s+(?P<x>\d+(?:,\d+)?)\s?mm,?\s*(?:(?:und|mit)\s+)?"
    r"(?:\w+gradige[rn]?\s+|deutliche[rn]?\s+|leichte[rn]?\s+)?Aggravation\s+(?:in|bei)\s+(?:der\s+)?(?P<f>Ante|Retro)flexion\s+(?:mit|auf|bis)\s+"
    r"(?P<y>\d+(?:,\d+)?)\s?mm$", re.I)


def _aggravation(s, titel):
    """Funktionsaufnahmen: ein Satz im Befund, EIN Punkt im Ergebnis („… mit Aggravation in Anteflexion (von 5 mm auf 8 mm)“)."""
    m = _AGGR.match(s) if re.search(r"funktionsaufnahme", titel or "", re.I) else None
    if not m or float(m["y"].replace(",", ".")) <= float(m["x"].replace(",", ".")):
        return None
    return {"id": "listhese-aggravation", "befund": s + ".", "weg": [r"physiologisches\s+treppenphänomen"], "zusatz": "",
            "ergebnis": f"{m['d']} {m['a'].replace(' ', '')}/{m['b'].replace(' ', '')} mit Aggravation in {m['f'].capitalize()}flexion "
                        f"(von {m['x']} mm auf {m['y']} mm)."}


_SSP_ART = re.compile(r"(?<![\wäöüß])(partial-?\s*ruptur|transmural-?\s*ruptur|transmurale\s+ruptur|partielle\s+ruptur)(?![\wäöüß])", re.I)
_SSP_LAGE = re.compile(r"(?<![\wäöüß])(?:gelenk(?:s)?seitig|bursa-?\s*seitig|interstitiell)(?:e[rn]?)?(?![\wäöüß])", re.I)
_SSP_DRITTEL = re.compile(r"(?<![\wäöüß])(?:im|am)\s+(anterioren|mittleren|posterioren)\s+drittel(?![\wäöüß])", re.I)
_SSP_FOOT = re.compile(r"(?<![\wäöüß])(?:am|im\s+bereich\s+des)\s+foot-?\s*prints?(?![\wäöüß])", re.I)
_SSP_AP = re.compile(r"(?:anterior-?\s*(?:nach\s+)?posterior|a\.?\s?p\.?)\s*:?\s*(?:mit\s+|von\s+)?(\d+(?:,\d+)?)\s*mm", re.I)
_SSP_LO = re.compile(r"longitudinal\s*:?\s*(?:mit\s+|von\s+)?(\d+(?:,\d+)?)\s*mm", re.I)
_SSP_MM = re.compile(r"(\d+(?:,\d+)?)\s*(?:mm\s*)?(?:x|×|mal)\s*(\d+(?:,\d+)?)\s*mm", re.I)
_SSP_REST = re.compile(r"(?<![\wäöüß])(?:an|der|die|des|zeigt|sich|eine[r]?|mit|und|einer|ausdehnung|größe|von|supraspinatus-?\s*sehne|"
                       r"rechts|links)(?![\wäöüß])|[\s().,:;x-]", re.I)


def _ssp_riss(s, titel):
    """kaiscribe-gelerntes-einbauen-n2, Lehrbuch „Schema für Risse der Supraspinatussehne“ (Georg 29.07.2026): ein Satz mit
    fester Reihenfolge, nur diktierte Teile; Ergebnis kurz (Rissart + Lage). Jedes weitere Wort („inkomplett“, eine
    Ursache, Retraktion) → wörtlich."""
    if not (re.search(r"schulter", titel or "", re.I) and re.search(r"sono|ultraschall", titel or "", re.I)
            and re.search(r"supraspinatus-?\s*sehne", s, re.I)):
        return None
    art = _SSP_ART.findall(s)
    lage, dr, foot = _SSP_LAGE.findall(s), _SSP_DRITTEL.findall(s), _SSP_FOOT.search(s)
    ap, lo, mm = _SSP_AP.search(s), _SSP_LO.search(s), _SSP_MM.search(s)
    if len(art) != 1 or len(lage) > 1 or len(dr) > 1:
        return None
    rest = s
    for rx in (_SSP_ART, _SSP_LAGE, _SSP_DRITTEL, _SSP_FOOT, _SSP_AP, _SSP_LO, _SSP_MM, _SSP_REST):
        rest = rx.sub(" ", rest)
    if rest.strip():
        return None
    art = "Transmuralruptur" if art[0].lower().startswith("trans") else "Partialruptur"
    lage = re.sub(r"\s+|-", "", re.sub(r"e[rn]?$", "", lage[0].lower())) if lage else ""
    lage = {"gelenkseitig": "gelenksseitig"}.get(lage, lage)
    seite = re.search(r"(?<![\wäöüß])(?:rechts|links)(?![\wäöüß])", s, re.I)
    seite = " " + seite.group(0).lower() if seite and seite.group(0).lower() not in (titel or "").lower() else ""
    masse = [f"anterior-posterior: {ap.group(1)} mm"] if ap else []
    masse += [f"longitudinal: {lo.group(1)} mm"] if lo else []
    if mm and not masse:
        masse = [f"{mm.group(1)} x {mm.group(2)} mm"]
    ort = " ".join(x for x in ((f"im {dr[0].lower()} Drittel" if dr else ""), "am Foot-Print" if foot else "", lage) if x)
    return {"id": "ssp-riss", "zusatz": "", "weg": [],
            "befund": f"An der Supraspinatussehne{seite} zeigt sich{' ' + ort if ort else ''} eine {art}"
                      + (f" (Ausdehnung: {'; '.join(masse)})" if masse else "") + ".",
            "ergebnis": f"{art} der Supraspinatussehne{' ' + lage if lage else ''}{seite}."}


def klassifikation(satz, titel, andere=()):
    """Diktierter Satz im Abschnitt titel → {"id", "befund", "ergebnis", "weg": [Normalsatz-Muster]} oder None (Satz bleibt
    wörtlich). andere = die übrigen diktierten Sätze: eine eigene Beschreibung des Arztes hat Vorrang."""
    s = " ".join((satz or "").split()).strip().rstrip(".").strip()
    if not s or len(s) > 260 or _KL_NICHT.search(s) or re.search(r"mamma|mammogra|dexa|densito", titel or "", re.I):
        return None
    ag = _aggravation(s, titel)
    if ag:
        return ag
    if ERKENNEN.get():
        import klassifikation_erkennen as ke      # noqa: PLC0415
        neu = ke.typ_beschreibung(s, titel, andere)
        if neu:
            return neu
    ssp = _ssp_riss(s, titel)
    if ssp or len(s) > 160:
        return ssp
    funde = [(e, k) for e in _kl_index() if e["_titel"].search(titel or "") and not e["_nicht"].search(titel or "")
             for k in [_kl_treffer(s, e)] if k]
    mit_typ = [x for x in funde if x[0].get("typen")]
    funde = sorted(mit_typ or funde, key=lambda x: -x[0].get("vorrang", 0))
    if not funde or (len(funde) > 1 and funde[0][0].get("vorrang", 0) == funde[1][0].get("vorrang", 0)):
        return None                                              # nichts oder mehrdeutig
    e, (a, b, typ, zusatz) = funde[0]
    if e.get("uebung") and _bt.an():                             # neuer Wortlaut, der erst in der Übung gilt (Ordi unverändert)
        e = dict(e, **e["uebung"])
    if e.get("name_zuerst"):                                     # Ergebnis: Diagnose zuerst, dann die diktierte Beschreibung
        rest = re.sub(r"(?:^|(?<=\s))(?:im\s+sinne\s+eine[rs]|vereinbar\s+mit(?:\s+einem)?|bei|mit|ein(?:es|em)?)$", "", s[:a].strip(" ,(–-"),
                      flags=re.I).strip(" ,(–-")
        nach = s[b:].strip(" )")
        if not rest:
            return None                                          # steht schon vorn
        return {"id": e["id"], "befund": s + ".", "ergebnis": f"{e['diagnose']}{' ' + nach if nach and not nach.startswith(',') else nach}, {rest}.",
                "weg": list(e.get("weg") or []), "zusatz": ""}
    if e["befund"].get("") == "{satz}":                          # nur ein Normalsatz wird falsch, Text wie diktiert
        erg = s
        if e.get("erg_fest"):                                    # Lehrbuch: feste Ergebnis-Bezeichnung, „mit …“ ohne Maß bleibt
            m = re.search(r"\s(?:mit|und|sowie)\s[^\d]*$", s[b:])
            sd = re.search(r"(?<![\wäöüß])(?:rechts|links|beidseits)(?![\wäöüß])", s, re.I)
            sd = " " + sd.group(0).lower() if sd and sd.group(0).lower() not in (titel or "").lower() else ""
            erg = e["erg_fest"] + sd + (m.group(0) if m and not re.search(r"rechts|links|beidseits", m.group(0), re.I) else "")
        return {"id": e["id"], "befund": s + ".", "ergebnis": erg + ".", "weg": list(e.get("weg") or []), "zusatz": "",
                "vorn": bool(e.get("vorn"))}
    s = _kl_kanon(s, e)
    schl = typ + zusatz if typ + zusatz in e["befund"] else typ
    bef = e["befund"].get(schl)
    if bef is None or (zusatz and schl == typ and not e.get("zusatz_frei")):
        return None
    vor, nach = s[:a].strip(" ,"), s[b:].strip()
    # Zusatz nach Komma/„mit“/„ohne“/„bei“ bleibt wörtlich am Satz
    mz = re.search(r"(?:^|\s|,\s*)(?=(?:mit|ohne|bei|sowie)\s)|,\s*", nach, re.I)
    zus = nach[mz.start():].strip() if mz else ""
    kern = nach[:mz.start()].strip() if mz else nach
    if not e.get("typen"):                                       # Krankheitsbild: Name selbst ist die Diagnose
        diagnose = s[a:b]
    else:
        diagnose = ""
        if e["_diag"]:
            for teil in ("vor", "kern"):
                m = e["_diag"].search(vor if teil == "vor" else kern)
                if m and not diagnose:
                    diagnose = m.group(0)
                    if teil == "vor":
                        vor = vor[:m.start()] + " " + vor[m.end():]
                    else:
                        kern = kern[:m.start()] + " " + kern[m.end():]
        if e.get("name_ist_diag"):                               # „Anterolisthese L4/L5 Grad 1“: Höhe steht im Namen
            diagnose = s[a:b]
            m = e["_ort"].search(diagnose)
            kern = (m.group(0) + " " if m else "") + kern
            diagnose = re.sub(rf"\s*[\s,-]{_TYPWORT}[\s-]*{_TYP}\s*$", "", diagnose[:m.start()] if m else diagnose, flags=re.I).strip()
        if e.get("diag_noetig") and not diagnose:
            return None
        if diagnose.lower() == "fraktur" and e.get("diagnose"):
            diagnose = ""
    seite = ""
    ort = ""
    for teil in ("kern", "vor", "zus"):
        x = {"kern": kern, "vor": vor, "zus": zus}[teil]
        m = re.search(rf"(?:^|(?<=[\s,])){_SEITE_K}(?![\wäöüß])", x, re.I)
        if m and not seite and (teil != "zus" or not x[:m.start()].strip(" ,")):
            seite = {"rechtsseitig": "rechts", "linksseitig": "links"}.get(m.group(0).lower(), m.group(0).lower())
            x = x[:m.start()] + " " + x[m.end():]
        if e["_ort"] and teil != "zus" and not ort:
            m = e["_ort"].search(x)
            if m:
                ort = " ".join(m.group(0).split())
                x = x[:m.start()] + " " + x[m.end():]
        x = re.sub(r"\s+", " ", x).strip(" ,") if teil != "zus" else re.sub(r"\s+", " ", x).strip()
        if teil == "kern":
            kern = x
        elif teil == "vor":
            vor = x
        else:
            zus = x.strip(" ,") if not x.strip(" ,") else (x if x.startswith(",") else x)
    rest = re.sub(r"(?<![\wäöüß])(?:eine[rs]?|ein|nach|typ|grad|stadium|bild|zeichen)(?![\wäöüß])", " ", vor + " " + kern, flags=re.I)
    if re.search(r"[\wäöüß]", rest):
        return None
    if zus and (re.search(r"fraktur|listhes|arthros|\d\s*(?:mm|cm|%)|" + _TYPWORT + r"\b", zus, re.I)
                or _staemme(zus) & _staemme(bef)):
        return None                                              # eigene Beschreibung im Satz → wörtlich
    if e.get("ort_noetig") and not ort:
        return None
    if e.get("diag_ort") and not ort:                            # „Distale Radiusfraktur Salter-Harris II“ → des distalen Radius
        m = re.match(r"(?:(distale|proximale)\s+)?(radius|tibia|fibula|humerus|ulna|femur)-?\s*fraktur", diagnose, re.I)
        if m:
            w = m.group(2).capitalize()
            art = "der" if w in ("Tibia", "Fibula", "Ulna") else "des"
            ort_b = f"{art} {m.group(1).lower() + 'n ' if m.group(1) else ''}{w}{'s' if w == 'Femur' else ''}"
        else:
            ort_b = ""
    else:
        ort_b = ort
        g = re.match(r"(der|des)\s+(.+)$", ort, re.I) if e["lehrbuch"] == "magen-ulkus-karzinom-lymphom" else None
        if g:                                                    # „Malignes Magenulkus der kleinen Kurvatur“ → im Befund
            w = re.sub(r"^antrums$", "Antrum", g.group(2), flags=re.I)   # „an der …“/„im Antrum“, Ergebnis wie diktiert
            ort_b = ("im " if g.group(1).lower() == "des" else "an der ") + w
        if e.get("ort_zahl") and ort:
            ort_b = re.search(r"(?:[IVX]+|\d+)$", ort).group(0)
    for rx, x in (e.get("ort_wort") or {}).items():              # „Subkapitale Schenkelhalsfraktur Garden III“
        if re.search(rx, diagnose, re.I):
            ort_b = x
    f = {"ort": ort_b or e.get("ort_standard", ""), "diag": diagnose or e.get("diagnose", ""),
         "seite": " " + seite if seite else ""}                  # {seite}: Seite mitten im Satz statt am Ende
    h = re.findall(r"(?:C|Th|L|S)\s?\d{1,2}", ort) if e.get("hoehe") else []
    if e.get("hoehe") and h and len(h) != 2:
        return None
    f["hoehe"] = f" {h[0].replace(' ', '')}/{h[1].replace(' ', '')}" if h else ""   # stehende Regel: Segment „L4/L5“
    if h:
        ort = f"{h[0].replace(' ', '')}/{h[1].replace(' ', '')}"
        f["ort"] = ort
    seite_fest = "{seite}" in bef
    bef = re.sub(r"\s+(?=[.,])", "", re.sub(r"\s+", " ", bef.format(**f))).strip()
    if _eigen_beschrieben(bef, [x for x in andere if x and " ".join(x.split()).rstrip(". ") != s]):
        return None
    kopf = diagnose or e.get("diagnose", "")
    if e.get("typart") == "ziffer":
        typ = str(_ROEM.index(typ))
    klass = e["klasse"].format(t=typ + zusatz) if e.get("klasse") else ""
    ort_e = ort if ort and ort.lower() not in kopf.lower() else ""
    erg = [kopf, ort_e, klass] if e.get("hoehe") else [kopf, klass, ort_e]
    if e.get("erg_form"):
        am_ort = " " + seite if seite and "{ort} " in e["erg_form"] else ""      # „… des M. soleus links nach …“
        erg = [" ".join(e["erg_form"].format(t=typ + zusatz, ort=ort + am_ort, diag=kopf).split())]
        if e.get("erg_deutsch") and re.search(e["erg_deutsch"][0], s, re.I):      # deutsch diktiert bleibt deutsch
            erg[0] = erg[0].replace(e["erg_deutsch"][1], e["erg_deutsch"][2])
        seite_e = "" if am_ort else seite
        if e.get("erg_seite_titel") and not seite:               # „Lipohämarthros im Kniegelenk rechts.“: Seite der Untersuchung
            tt = set(re.findall(r"(?<![\wäöüß])(?:rechts|links)(?![\wäöüß])", (titel or "").lower()))
            seite_e = tt.pop() if len(tt) == 1 else ""
    else:
        seite_e = seite
    anh = (zus if zus.startswith(",") else " " + zus) if zus else ""
    ts = re.findall(r"(?<![\wäöüß])(?:rechts|links|beidseits)(?![\wäöüß])", (titel or "").lower())
    sb = "" if not seite or seite_fest or ts == [seite] else " " + seite         # Titel nennt die Seite schon
    anh_b = re.sub(r"^ mit ", " sowie ", anh) if re.search(r"(?<!\w)mit\s", bef) else anh   # nie „mit … mit …“
    gross = lambda x: x[:1].upper() + x[1:]  # noqa: E731
    return {"id": e["id"], "befund": gross(bef.rstrip(".") + sb + anh_b) + ".",
            "ergebnis": gross(" ".join(x for x in erg + [seite_e] if x) + anh) + ".", "weg": list(e.get("weg") or []),
            "zusatz": zus}


_KL_ANSAGE = re.compile(                                          # „Hüfte rechts Pipkin 2.“: die Ansage gehört nicht zum Satz
    r"^(?:(?:röntgen|sono\w*)\s+)?(?:HWS|BWS|LWS|Becken\w*|Hüft\w*|Knie\w*|Sprunggelenk\w*|OSG|Handgelenk\w*|Hand|Fuß|Vorfuß|"
    r"Nasenbein|Gesichtsschädel|Steißbein)\s+(?:(rechts|links)\s*[,:]?\s+)?(?=[A-ZÄÖÜ])", re.I)


_KL_ANSAGE_NEU = re.compile(r"^(?:röntgen\s+)?(?:Schulter\w*|AC-?\s*Gelenk|Oberarm|Lendenwirbelsäule|Brustwirbelsäule)\s+"
                            r"(?:(rechts|links)\s*[,:]?\s+)?(?=[A-ZÄÖÜ])", re.I)


def kl_mit_ansage(s, titel, andere):
    k = klassifikation(s, titel, andere)
    m = None if k else _KL_ANSAGE.match(s) or (_KL_ANSAGE_NEU.match(s) if ERKENNEN.get() else None)
    if not m:
        return k
    ts, seite = set(re.findall(r"rechts|links", (titel or "").lower())), (m.group(1) or "").lower()
    if seite and len(ts) == 1 and ts != {seite}:
        return None                                              # Ansage meint die andere Untersuchung
    rest = s[m.end():].rstrip(". ")
    return klassifikation(rest + (" " + seite if seite and not re.search(r"rechts|links|beidseits", rest, re.I) else ""), titel, andere)


def _normal_weg_ganz(t, muster, normal, norm):
    """Normalsätze, denen die eingesetzte Beschreibung widerspricht, aus dem fertigen KI-Stand nehmen (Zeilenumbrüche bleiben)."""
    aus, nl = [], False
    for j, x in enumerate(t["befund"]):
        n = j in (t.get("nl") or ())
        if norm(x) in normal and any(re.search(rx, x, re.I) for rx in muster):
            nl = nl or n
            continue
        aus.append([n or nl, x])
        nl = False
    t["befund"], t["nl"] = [x for _n, x in aus], {j for j, (n, _x) in enumerate(aus) if n}


def klassifikation_ganz(teile, diktat, normal, norm):
    """Ganzes Diktat (Übung): dieselben Beschreibungen im fertigen KI-Stand. teile = [{titel, befund, ergebnis, nl}], wird
    geändert. → (eingesetzte Texte, Prüfungen [(Titel, Ergebnis)]: diktiert, aber im Ergebnis nicht wiedergefunden)."""
    saetze = [re.sub(r"^[^:]{0,40}:\s*", "", x).strip() for x in diktat if x and x.strip()]
    gesetzt, fehlt = [], []
    for t in teile:
        gesetzt += _bt.infiltrat_woertlich(t["befund"], t["titel"], saetze)
    for s in saetze:
        andere = [x for x in saetze if x != s]
        treffer = [(t, k) for t in teile for k in [kl_mit_ansage(s, t["titel"], andere)] if k]
        if len(treffer) > 1:                                      # mehrere Untersuchungen möglich: dort, wo die KI sie hinschrieb
            da = [(t, k) for t, k in treffer
                  if any((klassifikation(x, t["titel"]) or {}).get("id") == k["id"] for x in t["ergebnis"])]
            treffer = da if len(da) == 1 else []
        for t, k in treffer:
            e_da, drin = False, list(t["ergebnis"])
            for j, x in enumerate(drin):
                kx = klassifikation(x, t["titel"])
                if kx and kx["id"] == k["id"] and not k.get("normal_erg"):
                    drin[j], e_da = kx["ergebnis"], True
                    if _bt.an() and set(_bt.zerlegen(x)["seiten"]) - set(re.findall(r"rechts|links|beidseits", (" ".join(diktat) + " " + t["titel"]).lower())) \
                            and not re.search(r"(?<![\wäöüß])(?:beid|bds|recht|link|bilateral)", " ".join(diktat), re.I):
                        drin[j] = k["ergebnis"]                   # nie eine Seite, die niemand gesagt hat (senf-ansage-prueffaelle-n1)
            if k["id"] == "listhese-aggravation" and not e_da:
                alt = [j for j, x in enumerate(drin) if re.search(r"listhese|aggravation", x, re.I)]
                if alt:
                    drin[alt[0]], e_da = k["ergebnis"], True
                    drin = [x for j, x in enumerate(drin) if j not in alt[1:]]
            if k.get("normal_erg"):                               # nichts Auffälliges: nur, wenn sonst kein Punkt da ist
                drin, e_da = [x for x in drin if not re.match(r"unauffällig|regelrecht|normal", x, re.I)
                              and not (klassifikation(x, t["titel"]) or {}).get("normal_erg")] or [k["ergebnis"]], True
            if k.get("rueck"):                                    # nur die Beschreibung diktiert: sie gehört nicht noch einmal ins Ergebnis
                drin = [x for x in drin if not _bt.dieselbe_beschreibung(x, k["befund"])]
            if not e_da and _bt.an() and _bt.ergebnis_einzeln(drin, k["ergebnis"]):
                e_da = True                                       # die KI nennt jede Diagnose als eigenen Punkt
            if not e_da:
                if k["ergebnis"] not in drin and k["id"].startswith("text:"):   # „Alle Befunde“: Name ist dem Arzt bekannt
                    drin = _bt.ergebnis_dazu(drin, k["ergebnis"])
                elif k["ergebnis"] not in drin:
                    fehlt.append((t["titel"], k["ergebnis"]))
                    continue
            t["ergebnis"] = drin
            st, fremd = _staemme(k["befund"]), set().union(*[_staemme(x) for x in andere]) if andere else set()
            ziel, neu = None, k["befund"]
            if _bt.an():                                          # andere Fassung derselben Beschreibung („Spondylophyten …“ neben „Kleine, spitze …“)
                saetze_k = _bt.saetze(k["befund"])
                da = {norm(x) for x in t["befund"]}
                weg_j = [j for j, x in enumerate(t["befund"]) if norm(x) not in normal and norm(x) not in {norm(y) for y in saetze_k}
                         and any(_bt.gleiche_zeile(x, y, t["titel"]) for y in saetze_k)]
                if len(saetze_k) > 1 or all(norm(y) in da for y in saetze_k):
                    rest = [y for y in saetze_k if norm(y) not in da]
                    for j in weg_j:                               # Satz für Satz: jede Beschreibung an die Stelle ihrer Fassung der KI
                        y = next((y for y in rest if _bt.gleiche_zeile(t["befund"][j], y, t["titel"])), None)
                        t["befund"][j] = y or ""
                        rest = [z for z in rest if z != y]
                    nl_alt = t.get("nl") or set()
                    behalten = [j for j, x in enumerate(t["befund"]) if x]
                    t["befund"], t["nl"] = [t["befund"][j] for j in behalten], {n for n, j in enumerate(behalten) if j in nl_alt}
                    if not rest:
                        gesetzt += saetze_k + [x for x in drin if x == k["ergebnis"] or (klassifikation(x, t["titel"]) or {}).get("id") == k["id"]]
                        _normal_weg_ganz(t, k["weg"], normal, norm)
                        continue
                    k = dict(k, befund=" ".join(rest))
                    neu = k["befund"]
            frei = [j for j, x in enumerate(t["befund"]) if norm(x) not in normal]
            for j in frei:
                kx = klassifikation(t["befund"][j], t["titel"])
                if kx and kx["id"] == k["id"]:
                    ziel, neu = j, (k if k["id"].startswith("hb-") else kx)["befund"]   # Hausbefund: Wert, Seite, Wortlaut wie diktiert
                    break
                if norm(t["befund"][j]) == norm(k["befund"]):
                    ziel = j
                    break
            if ziel is None:
                wert = {j: len([w for w in st if w in t["befund"][j].lower()]) / max(1, len(st)) for j in frei}
                j = max(wert, key=wert.get, default=None)
                if j is not None and wert[j] >= 0.4:
                    x = _staemme(t["befund"][j])
                    if k["zusatz"] or (x & fremd) - st:           # die KI hat anderes Diktiertes mit hineingeschrieben
                        ziel, neu = j, t["befund"][j]
                    else:
                        ziel = j
            if ziel is None and _bt.an():                         # freie Formulierung der KI an derselben Höhe („Fehlender Bogenschluss S1.“)
                ziel = _bt.freie_fassung(t["befund"], frei, k["befund"], saetze, t["titel"], _staemme)
            if ziel is None and not k["zusatz"]:                  # andere Worte der KI: genau ein neuer Satz, der sonst niemandem gehört
                rest = [j for j in frei if not (_staemme(t["befund"][j]) & fremd) and not re.search(
                    r"ansonsten|sonst|übrig|normal|regelrecht|unauffällig|(?<!\w)kein|ordnungsgemäß", t["befund"][j], re.I)]
                ziel = rest[0] if len(rest) == 1 else None
            z = [[j in (t.get("nl") or ()), x, j == ziel] for j, x in enumerate(t["befund"])]
            if ziel is None:
                stelle = [j for j, x in enumerate(z) if norm(x[1]) in normal and any(re.search(rx, x[1], re.I) for rx in k["weg"])]
                wt = next((j for j, x in enumerate(z) if j and norm(x[1]) in normal and re.search("weichteil", x[1], re.I) and not x[0]), len(z))
                z.insert(stelle[-1] + 1 if stelle else wt, [False, neu, True])
            else:
                z[ziel][1] = neu
            aus, nl = [], False
            for n, x, unser in z:
                if not unser and norm(x) in normal and any(re.search(rx, x, re.I) for rx in k["weg"]):
                    nl = nl or n
                    continue
                aus.append([n or nl, x])
                nl = False
            t["befund"], t["nl"] = [x for _n, x in aus], {j for j, (n, _x) in enumerate(aus) if n}
            gesetzt += [neu] + [x for x in drin if (klassifikation(x, t["titel"]) or {}).get("id") == k["id"] or x == k["ergebnis"]]
    return gesetzt, fehlt


# ── kaiscribe-gelerntes-einbauen-n3 (Georg 26.12.2026 20:06 „alle 5 ja.“ und 20:15 „s3 und f2 mäßig immer nur wenn mäßig genannt
# wird ansonst gering oder hochgradig.“): Wirbelsäule (Röntgen) – im Befund steht die Beschreibung, die Diagnose nur im Ergebnis.
# Grad, Höhe und Seite kommen nur aus dem Diktat; ohne diktierten Grad kein Gradwort. Texte: satz_bibliothek.json → wirbelsaeule.
_W0, _W1 = r"(?<![\wäöüß])", r"(?![\wäöüß])"
_WS_G1 = r"(?:(?:gering|mäßig|mässig|mittel|hoch)-?(?:gradig)?|leicht(?:gradig)?|moderat|deutlich|ausgeprägt|schwer|beginnend|inzipient|minimal|diskret)"
_WS_G = rf"(?:{_WS_G1}(?:e[nrms]?)?-?\s+bis\s+)?{_WS_G1}(?:e[nrms]?)?(?:\s+ausgeprägt(?:e[nrms]?)?)?"
_WS_N = (r"(?P<o>osteochondros(?:en?|is|ezeichen)(?:\s+intervertebralis)?)|(?P<d>dis[ck]opathien?)|"
         r"(?P<s>spondylos(?:en?|is|ezeichen)(?:\s+deformans)?)|(?P<f>(?:facetten?gelenk?s?|spondyl)-?arthros(?:en?|is))|"
         r"(?P<u>un[ck]overtebral(?:gelenk?s?)?-?arthros(?:en?|is))")
_WS_WK = r"(?:C|Th|T|L|S)\s?\d{1,2}"
_WS_SG = rf"{_WS_WK}(?:\s*(?:/|-|–|bis|zu|auf|versus|gegenüber)?\s*(?:C|Th|T|L|S)?\s?\d{{1,2}})?"
_WS_SGL = rf"{_WS_SG}(?:\s*(?:,|und|sowie|bis)\s*{_WS_SG})*"
_WS_LAGE = r"(?:gesamten?|unteren?|mittleren?|oberen?|distalen?|proximalen?|cervikalen|zervikalen|thorakalen|lumbalen|lumbosakralen)"
_WS_REG = (rf"(?:(?:in|an|im\s+bereich)\s+)?(?:der|den|des|dem|allen|mehreren)\s+(?:{_WS_LAGE}(?:(?:\s+und|,|\s+bis)\s+{_WS_LAGE})*\s+)?"
           r"(?:HWS|BWS|LWS|(?:Hals|Brust|Lenden)wirbelsäule|Wirbelsäule|Segmente?n?s?|Höhen|Etagen)")
_WS_BETONT = rf"(?:,?\s*(?:am\s+stärksten|(?:punctum\s+maximum|mit\s+betonung|vor\s+allem|betont)(?:\s+(?:in|im|von|auf))?)(?:\s+(?:höhe|segment))?\s+(?:{_WS_SGL}|{_WS_REG}))"
_WS_H = re.compile(rf"\s*(?P<h>(?:(?:in|auf)\s+(?:der\s+)?höhe\s+(?:von\s+)?|(?:im|in\s+den)\s+segment(?:en)?\s+|zwischen\s+)?(?:{_WS_SGL}|{_WS_REG})"
                   rf"{_WS_BETONT}?|{_WS_BETONT})(?P<se>\s+(?:rechts|links|beidseits))?{_W1}", re.I)
_WS_T = re.compile(rf"\s*(?:(?:eine[rmn]?|die|den|der)\s+)?(?:(?P<g>{_WS_G})\s+)?(?P<a>(?:(?:degenerative|deformierende|multisegmentale|ventrale|dorsale|"
                   rf"rechtsseitige|linksseitige|beidseitige)[nrs]?\s+)*)(?:{_WS_N}){_W1}", re.I)
_WS_TR = re.compile(r"\s*(?:,\s*(?:und\s+|sowie\s+|mit\s+)?|(?:und|sowie|mit|samt|bei)\s+)", re.I)
_WS_BESCHR = {                                                    # eigene Beschreibung des Arztes zur selben Diagnose
    "o": r"(?:intervertebral|zwischenwirbel|bandscheiben)\w*[^.]*(?:verschmäler|erniedrig|höhenminder|höhengemindert|niedrig|reduzier)|"
         r"(?:verschmäler|erniedrig|höhenminder|höhengemindert|höhenreduzier)\w*[^.]*(?:intervertebral|zwischenwirbel|bandscheib)|bandscheiben\w*höhenminderung",
    "s": r"spondylophyt|randzacken|osteophyt|knochenausziehung|randausziehung|randzuschärfung",
    "f": r"(?:wirbel|facetten)gelenk\w*[^.]*(?:verschmäler|sklerosier|hypertroph)|(?:verschmäler|sklerosier|hypertroph)\w*[^.]*(?:wirbel|facetten)gelenk"}
_WS_BESCHR["d"] = _WS_BESCHR["o"]


def _ws_grad(g):
    """Diktierter Grad → „Geringe“/„Mäßiggradige“/„Geringe bis mäßige“ (nur die Endung wird angepasst)."""
    if not g:
        return ""
    return re.sub(r"\s+", " ", " bis ".join(x if x.endswith(("e", "-")) else re.sub(r"e[nrms]$", "", x) + "e" for x in re.split(r"\s+bis\s+", g.strip().lower())))


def _ws_stufe(g):
    """„gering“ | „mäßig“ | „hochgradig“ | „“ (kein Grad) | None (Zwischenstufe/anderes Wort → „<Grad> Spondylophytenbildung …“)."""
    if not g:
        return ""
    m = re.fullmatch(r"(?:(gering|leicht)|(mäßig|mässig|mittel|moderat)|(hoch|schwer|ausgeprägt))(?:gradig)?e(?:\s+ausgeprägte)?", g)
    return None if not m else "gering" if m.group(1) else "mäßig" if m.group(2) else "hochgradig"


def _ws_hoehen(t):
    return {re.sub(r"\D", "", x) for x in re.findall(r"(?:C|Th|T|L|S)\s?\d{1,2}", t or "")}


def ws_beschreibung(satz, titel, andere=()):
    """„Mäßige Spondylose L3 bis L5.“ im Wirbelsäulen-Röntgen → {"befund": „Deutliche Spondylophyten an den Wirbelkörperkanten L3
    bis L5.“, "ergebnis": wie diktiert, …} oder None (Satz bleibt wörtlich: Verneinung, Verdacht, Vorbefund, eigene Beschreibung,
    unbekannter Rest)."""
    c = daten().get("wirbelsaeule") or {}
    if not c.get("aktiv") or not re.search(c["titel"], titel or "", re.I) or re.search(c["titel_nicht"], titel or "", re.I):
        return None
    import normalgeruest as ng                                   # noqa: PLC0415 (lädt dieses Modul)
    eigen = _bt.ws_texte()                                       # „Alle Befunde“ (nur Übung): bestätigte Einzelsätze gehen vor
    s = " ".join((satz or "").split()).strip().rstrip(".").strip()
    s = ng._WS_SEG_GESPROCHEN.sub(lambda m: f"{m.group(1)}{m.group(2)}/{m.group(3)}{m.group(4)}" if ng._ws_nachbar(m) else m.group(0), s)
    if eigen:                                                    # derselbe Name anders gebeugt („uncovertebrale Gelenksarthrose“)
        s = _bt.UNKO_LANG.sub("Unkovertebralgelenksarthrose", s)
    if not s or len(s) > 260 or "." in s or _KL_NICHT.search(s):
        return None
    teile, pos, rest = [], 0, ""
    while pos < len(s):
        tr = _WS_TR.match(s, pos) if teile else None
        m = _WS_T.match(s, tr.end() if tr else pos)
        if m and (tr or not teile):
            art = next(k for k in "odsfu" if m.group(k))
            t = {"art": art, "g": _ws_grad(m.group("g")), "a": (m.group("a") or "").lower(), "h": "", "se": "", "wort": m.group(0).strip(),
                 "und": bool(tr) and not re.search("mit|bei|samt", tr.group(0), re.I)}
            pos = m.end()
            h = _WS_H.match(s, pos)
            if h:
                t["h"], t["se"] = h.group("h").strip(), (h.group("se") or "").strip()
                pos = h.end()
            elif re.match(r"\s+(?:rechts|links|beidseits)(?=\s*(?:$|,|mit|und|sowie))", s[pos:], re.I):
                x = re.match(r"\s+(\w+)", s[pos:])
                t["se"], pos = x.group(1), pos + x.end()
            teile.append(t)
            continue
        rest = s[pos:].strip()
        break
    if not teile or all(t["art"] == "u" for t in teile):
        return None
    if rest and (not re.match(r"(?:mit|ohne|bei)\s|,\s*(?:mit|ohne|bei|vor\s+allem)\s", rest, re.I)
                 or re.search(r"fraktur|listhes|arthros|spondylos|chondros|pathie|verschmäler|sklerosier|spondylophyt|osteophyt|höhenminder|\d\s*(?:mm|cm|%)", rest, re.I)):
        return None
    for i in range(len(teile) - 2, -1, -1):                      # „Osteochondrose und Spondylose L4/L5“: Höhe gilt für beide
        if not teile[i]["h"] and teile[i + 1]["h"] and teile[i + 1]["und"]:
            teile[i]["h"], teile[i]["se"] = teile[i + 1]["h"], teile[i]["se"] or teile[i + 1]["se"]
            teile[i]["geerbt"] = True
    for i in range(1, len(teile)):                                # „Geringe Osteochondrose und Spondylose“: Grad gilt für beide
        if not teile[i]["g"] and teile[i]["und"] and (teile[i - 1].get("geerbt") or not teile[i - 1]["h"]):
            teile[i]["g"] = teile[i - 1]["g"]
    arten = {t["art"] for t in teile}
    texte, weg = [], []
    for t in teile:
        if t["art"] == "d" and any(x["art"] == "o" and x["h"] == t["h"] for x in teile):
            continue                                             # „Osteochondrose und Diskopathie L5/S1“: ein Satz
        hs = _ws_hoehen(t["h"])
        for x in andere or ():
            x = " ".join((x or "").split())
            if t["art"] in _WS_BESCHR and x and x.rstrip(". ") != s and re.search(_WS_BESCHR[t["art"]], x, re.I) and not re.search(
                    r"(?<!\w)(?:kein\w*|ohne|nicht)(?!\w)", x, re.I) and (not hs or not _ws_hoehen(x) or hs & _ws_hoehen(x)):
                return None                                      # selbst beschrieben: geht vor, nie doppelt
        mehr = len(re.findall(r"/|bis|–", t["h"])) > 1 or bool(re.search(r"(?<!\w)(?:bis|der|den|des|allen|mehreren|betont)(?!\w)", t["h"], re.I)) \
            or bool(re.search(r"(?:chondros|pathi)en(?!\w)|multisegmental", t["wort"], re.I)) or bool(re.search(_WS_WK + r"\s*-\s*" + _WS_WK, t["h"], re.I))
        lage = " ".join(x for x in (re.sub(r"^(?=(?:der|des)\s)", "", t["h"]), t["se"]) if x)
        if re.match(r",?\s*(?:betont|vor\s+allem|punctum|mit\s+betonung|am\s+st)", lage, re.I):
            lage = "\0, " + lage.lstrip(", ")
        g, stufe = t["g"], _ws_stufe(t["g"])
        if "multisegmental" in t["a"] and not t["h"]:
            lage = ("in mehreren Segmenten " + lage).strip()
        se = re.search(r"(rechts|links|beid)seitig", t["a"])
        if se and not t["se"]:
            lage = (lage + " " + {"beid": "beidseits"}.get(se.group(1), se.group(1))).strip()
        if eigen.get(t["art"]):
            x = _bt.ws_satz(eigen[t["art"]], g, lage, c["spondylose"] if t["art"] == "s" else None)
            if t["art"] == "s" and "Wirbelkörperkanten" in x and re.search("ventral|dorsal", t["a"]) and not re.search("ventral|dorsal", x):
                x = x.replace("Wirbelkörperkanten", ("ventralen" if "ventral" in t["a"] else "dorsalen") + " Wirbelkörperkanten", 1)
            if mehr and t["art"] in "od":
                x = x.replace("des Intervertebralraums", "der Intervertebralräume")
        elif t["art"] == "u":                                    # nicht entschieden: wie diktiert
            x = ("" if re.match(_WS_G1, t["wort"], re.I) or not g else g + " ") + t["wort"] + " " + lage
        elif t["art"] == "s":
            kanten = "an den " + ("ventralen " if "ventral" in t["a"] else "dorsalen " if "dorsal" in t["a"] else "") + "Wirbelkörperkanten"
            x = (c["spondylose"]["zwischen"].replace("<Grad>", g) if stufe is None else c["spondylose"][stufe]).replace(
                "an den Wirbelkörperkanten", kanten).replace("<Höhe>", lage)
        else:
            x = c[{"o": "osteochondrose", "d": "diskopathie", "f": "facettengelenksarthrose"}[t["art"]]].replace("<Grad>", g).replace("<Höhe>", lage)
            if mehr:
                x = x.replace("des Intervertebralraums", "der Intervertebralräume")
        x = re.sub(r"(betont[^.]*?)\s+mit\s", r"\1, mit ", x)
        x = re.sub(r"\s+([.,])", r"\1", re.sub(r"\s+", " ", x.replace("\0", ""))).strip().rstrip(".")
        texte.append(x[:1].upper() + x[1:] + ".")
        weg += c["weg"].get(t["art"], [])
    if rest:
        x = texte[-1].rstrip(".")
        texte[-1] = x + (" " if not rest.startswith(",") else "") + (re.sub(r"^mit\s", "sowie ", rest, flags=re.I) if re.search(r"(?<!\w)mit\s", x) else rest) + "."
    ww = ng.wirbelsaeule_wortlaut(s + ".", titel)
    return {"id": "ws-" + "".join(sorted(arten)), "befund": " ".join(dict.fromkeys(texte)), "ergebnis": ww[1] if ww else s[:1].upper() + s[1:] + ".",
            "weg": list(dict.fromkeys(weg)), "zusatz": rest, "tausch": True, **({"bestaetigt": True} if arten <= set(eigen) else {})}


# ── kaiscribe-wortlaut-zehn-saetze-n1 (Georg Riegler 27.12.2026 08:02 „2. Wenn es nur den Hallux valgus betrifft ja. … 3. Passt.
# 4. 0,6mm, 5 ja“ und 08:07 „1-6 passt. … 1: mäßig. 2. Ab 11mm“): bestätigte Sätze der Wortlautliste, die für jeden Grad, jede Seite
# und jeden Wert gelten. Grad, Seite und Zahl nur aus dem Diktat; alles, was über den schlichten Satz hinausgeht, bleibt wörtlich.
# Texte: satz_bibliothek.json → hausbefunde. Normalsätze (bleibt/weg/eigener Satz): georg_wortlaute.json → regel.
_HB_G = r"(?:(?:eine[rmn]?\s+)?(?P<g>" + _WS_G + r")\s+)?"
_HB_SE = r"(?:\s+(?P<se>rechts|links|beidseits))?"
_HB_ST = r"(?P<st>status\s+post|zustand\s+nach|st\.\s?p\.|z\.\s?n\.)\s+"
_HB_FERSE = re.compile(rf"{_HB_G}dorsale[rn]?\s+(?:fersen|[ck]al[ck]aneus)-?sporn{_HB_SE}", re.I)
_HB_HALLUX = re.compile(rf"{_HB_G}hallux\s+valgus(?:-?(?:fehl)?stellung)?{_HB_SE}", re.I)
_HB_TEP = re.compile(rf"{_HB_ST}(?:implantation\s+eine[rs]\s+)?(?:h-|hüft-?\s?(?:gelenks?-?\s?)?)(?:tep|totalendoprothesen?){_HB_SE}", re.I)
_HB_SCHIEF = re.compile(r"beckenschiefstand(?:\s+nach\s+(?:rechts|links))?\s+(?:um|von)\s+(?:ca\.\s+|etwa\s+)?(\d+(?:[.,]\d+)?)\s*(mm|cm|millimetern?|zentimetern?)"
                        r"(?:\s+nach\s+(?:rechts|links)|,?\s+(?:rechts|links)\s+tiefer(?:stehend)?)?", re.I)
_HB_IMT = re.compile(r"(?:(?:der|die|das)\s+)?intima-?\s?media-?\s?(?:dicke|komplex)(?:\s+(?:beträgt|misst|mit|von|bis|zu|maximal|ca\.|beidseits|beiderseits|"
                     r"rechts|links|und|jeweils|eine(?:r)?\s+(?:dicke|breite)|\d+(?:[.,]\d+)?|mm|cm|millimetern?|zentimetern?))+", re.I)
_HB_PANKREAS = re.compile(r"(?:das\s+)?pan[ck]reas\s+(?:(?:ist|darmgas\w*|gas\w*|überlager\w*|bei|durch|wegen|aufgrund|und|daher|somit|deutlich|teilweise|"
                          r"partiell|nur|nicht|eingeschränkt|suffizient|ausreichend|vollständig|sicher|von|darm|luft\w*|meteorismus)[\s,]+)*"
                          r"(?:einsehbar|beurteilbar|darstellbar|überlagert|darmgasüberlagert)", re.I)


HARNBLASE_GEFUELLT = re.compile(r"^(?:die\s+)?harnblase\s+(?:ist\s+)?(?:(?!mit\b|von\b|durch\b|kaum\b|nicht\b|un|kein)[\wäöüß-]+\s+){0,3}gefüllt$", re.I)


def _hb_mm(zahl, einheit):
    return round(float(zahl.replace(",", ".")) * (10 if einheit.lower()[0] in "cz" else 1), 3)      # 0,09 cm = 0,9 mm


def hausbefund(satz, titel, andere=()):
    """Schlichter diktierter Satz → {"befund", "ergebnis", …} wie klassifikation() oder None (Satz bleibt wie diktiert).
    normal_erg = nichts Auffälliges: „Unauffällig.“ steht nur da, wenn sonst kein Ergebnispunkt kommt."""
    c = daten().get("hausbefunde") or {}
    s = " ".join((satz or "").split()).strip().rstrip(".").strip()
    if not c.get("aktiv") or not s or len(s) > 160 or re.search(r"mamma|mammogra|dexa|densito", titel or "", re.I):
        return None
    tl, rest = (titel or "").lower(), " ".join(andere or ()).lower()

    def aus(kennung, befund, ergebnis=None, weg=(), **mehr):
        e = s[:1].upper() + s[1:] + "."
        return dict({"id": "hb-" + kennung, "befund": befund or e, "ergebnis": ergebnis or e, "weg": list(weg), "zusatz": "", "tausch": True}, **mehr)

    def text(m, vorlage):
        """<Grad> und Seite aus dem Diktat; die Seite entfällt, wenn der Titel genau sie schon nennt."""
        g, se = _ws_grad(m.group("g")), (m.group("se") or "").lower()
        x = (g + " " + vorlage[:1].lower() + vorlage[1:]) if g and not re.match(r"[A-ZÄÖÜ]\w*(?:ung|ose)\b", vorlage) else (g + " " + vorlage).strip()
        x = x[:1].upper() + x[1:]
        return x.rstrip(".") + (" " + se if se and set(re.findall(r"rechts|links|beidseits", tl)) != {se} else "") + "."
    if re.search(r"fuß|fuss|ferse|[ck]al[ck]aneus|zehe|hallux", tl):
        m = _HB_FERSE.fullmatch(s)
        if m and not re.search(r"ausziehung[^.]*[ck]al[ck]aneus|[ck]al[ck]aneus[^.]*ausziehung", rest):
            return aus("fersensporn-dorsal", text(m, c["fersensporn_dorsal"]), None, ["kortikalis"])
        m = _HB_HALLUX.fullmatch(s)
        if m and not re.search(r"valgus-?(?:fehl)?stellung|winkel", rest):
            return aus("hallux-valgus", text(m, c["hallux_valgus"]))
    if re.search(r"becken|hüft", tl):
        m = _HB_TEP.fullmatch(s)
        if m and not re.search(r"prothese|\btep\b", tl) and not re.search(r"(?:liegende|intakte|regelrecht)\w*[^.]*(?:prothese|tep)", rest):
            return aus("hueft-tep", c["hueft_tep"].rstrip(".") + (" " + m.group("se").lower() if m.group("se") else "") + ".")
        m = _HB_SCHIEF.fullmatch(s) if "becken" in tl else None
        if m and 0 < _hb_mm(*m.groups()[:2]) <= c["beckenschiefstand_bis_mm"]:
            return aus("beckenschiefstand", "", c["beckenschiefstand_zusatz"] + " " + s[:1].upper() + s[1:] + ".")
    if re.search(r"hals|carotis|karotis", tl) and _HB_IMT.fullmatch(s):
        werte = re.findall(r"(\d+(?:[.,]\d+)?)\s*(?:(mm|cm|millimetern?|zentimetern?)|(?=.*?\s(mm|cm|millimetern?|zentimetern?)))", s, re.I)
        if werte and _bt.an():                                    # Übung: bis 0,9 mm normal, ab 1,0 mm Hyperplasie mit Grad (Georg 28.12.2026)
            e = _bt.intima(s)
            return aus("intima-media", "", c["unauffaellig"] if e == "" else e, ["intima-media"], **({"normal_erg": True} if e == "" else {}))
        if werte:
            normal = all(0 < _hb_mm(z, a or b) < c["intima_media_ab_mm"] for z, a, b in werte)
            return aus("intima-media", "", c["unauffaellig"] if normal else None, ["intima-media"], **({"normal_erg": True} if normal else {}))
    if re.search(r"abdom|oberbauch", tl) and _HB_PANKREAS.fullmatch(s) and re.search(r"nicht|eingeschränkt|überlager|nur", s, re.I):
        return aus("pankreas", "", c["unauffaellig"], normal_erg=True)
    if re.search(r"abdom|bauch|harn|niere|blase|becken", tl) and HARNBLASE_GEFUELLT.match(s):
        return aus("harnblase", "", c["unauffaellig"], normal_erg=True)     # „Soweit beurteilbar …“ setzt wortlaut_regeln.fuellung
    return None


# ── kaiscribe-wortlaut-alle-befunde-n1 (Georg 26.12.2026): dahinter Georgs bestätigte Texte aus „Alle Befunde“ – im Einzelbefund
# und im ganzen Diktat. Ohne Quelle (Ordi, kp) liefert befund_texte nichts → Zeichen für Zeichen wie vorher.
_klass_buch = klassifikation


def klassifikation(satz, titel, andere=()):
    k = _bt.infiltrat(satz, titel, andere)
    if k:
        return k
    k = _bt.treffer(satz, titel, andere)
    if k:                              # dieselbe Wirbelsäulen-Beschreibung: widersprechende Normalsätze fallen wie dort weg
        w = ws_beschreibung(satz, titel, andere)
        if w and (w["befund"] == k["befund"] or w.get("bestaetigt") and not k.get("rueck")):      # dort auch Mehrzahl („Intervertebralräume L3 bis S1“)
            k = dict(k, befund=w["befund"], weg=list(dict.fromkeys(list(k["weg"]) + w["weg"])))
    if k and k.get("eigen") and not re.search(r"kellgren|(?<!\w)(?:typ|stadium|grad)\s*[\dIV]", satz or ""):
        return k                       # selbst umformuliert geht vor dem Buch; ein gesagter Klassifikationsgrad bleibt beim Buch
    h = hausbefund(satz, titel, andere)
    if h:
        return h
    b = _klass_buch(satz, titel, andere) or ws_beschreibung(satz, titel, andere)
    if not b and k and andere and ws_beschreibung(satz, titel):
        return None                    # der Arzt beschreibt die Wirbelsäulen-Diagnose selbst → wie diktiert, nie doppelt
    return b or k


_bt.KLASSE = klassifikation             # senf-ansage-prueffaelle-n1: „Standardbeschreibung übernehmen“ fragt dieselbe Zuordnung
