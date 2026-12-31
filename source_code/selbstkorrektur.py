"""Gesprochene Selbstkorrektur (kaiscribe-nerven-diagnose-n2, Georg Riegler 31.12.2026): „… im Sulcus. Korrigiere im Karpalkanal.“,
„… rechts, nein links“, „Korrektur: 14 mm²“. Das Korrigierte ersetzt den passenden Teil der unmittelbar vorigen Aussage und wird nie
geschrieben. Passt es nicht genau an EINE Stelle, bleibt alles wie diktiert und es kommt ein Prüfhinweis (nichts raten).
„Korrigiere X durch Y“, „Korrigiere Punkt 2 …“ usw. sind weiter Befehle in nur_befund. Nur Übung (Schalter dort).
Tests: tests/offline/test_nerv_aussagen.py, Soll-Fälle NA-KORREKTUR-*."""
from __future__ import annotations

import re

_K = re.I
HINWEIS = "Gesprochene Korrektur „{k}“ passt nicht eindeutig zur vorigen Aussage – bitte prüfen"

_WORT = r"(?:ich\s+)?(?:korrigiere(?:n)?|korrigier|korrektur)(?:\s+(?:mich|bitte))?"
_NEIN = r"nein"
_ART2 = r"(?:der|des|einer|eines|von|vom|durch|mittels|nach|mit|bei|beim|zur|zum|bezüglich|osteotomie\w*|spondylodese\w*|operation\w*|eingriff\w*|in|statt|anstatt)\b"
# „Korrektur der Fehlstellung“, „Korrektur nach OP“ sind Befundtext: das Hauptwort nur mit Zeichen dahinter oder vor Seite, Maß, Ort
_ANFANG = re.compile(rf"^\s*(?:(?P<k>(?:ich\s+)?korrigiere?n?(?:\s+(?:mich|bitte))?)\s*[:,.;–-]?\s+|korrektur\s*[:,;–-]\s*|korrektur\s+(?!{_ART2})|{_NEIN}\s*[:,;–-]?\s+)"
                     r"(?P<r>\S.*)$", _K | re.S)
_INNEN = re.compile(rf"(?:\s*[,;–-]\s*|\s+)(?:(?:ich\s+)?korrigiere(?:\s+(?:mich|bitte))?\s*[:,]?\s+|korrektur\s*[:,]\s*|(?:oh\s+)?{_NEIN}\s*[:,]?\s+)(?P<r>\S.*)$", _K | re.S)
_FUELL = re.compile(r"^(?:(?:auf|zu|es\s+(?:ist|sind|heißt)|sondern|doch|und\s+zwar|das\s+(?:ist|heißt))\s+)+", _K)

_SEITE = {"rechts", "links", "beidseits"}
_RICHTUNG = r"(?:post(?:ero)?|ant(?:ero)?|dorso|ventro)?-?(?:medial|lateral|median|ventral|dorsal|kranial|cranial|kaudal|caudal|proximal|distal|radial|ulnar|plantar|palmar|anterior|posterior|volar)"
_GRAD = (r"(?:geringst|gering|mäßig|mässig|mittel|hoch|leicht|schwer|höher)gradig|gering|mäßig|mässig|mittelschwer|leicht|schwer|stark|deutlich|diskret|"
         r"minimal|ausgeprägt|beginnend|moderat|erheblich|massiv")
_EINHEIT = {"mm²", "mm2", "cm²", "mm", "cm", "ml", "cm³", "ccm", "°", "%", "grad", "hu", "quadratmillimeter", "millimeter", "zentimeter", "milliliter"}
_END = r"(?:e[nrms]?)?"
_LOK = {"im": "in", "in": "in", "am": "an", "an": "an", "auf": "auf", "unter": "unter", "über": "über", "hinter": "hinter", "vor": "vor", "zwischen": "zwischen"}
_ARTIKEL = {"der", "dem", "den", "die", "das", "beiden"}
_GRENZE = {"mit", "und", "sowie", "ohne", "bei", "aber", "nach", "vom", "von", "bis", "als", "ist", "sind", "beträgt", "zeigt", "zeigen", "kein", "keine"}
_ANSCHLUSS = re.compile(r"^(?:mit|und|sowie|ohne|bei)\b|^,", _K)


def _tok(s):
    return [(m.start(), m.end(), m.group(0)) for m in re.finditer(r"[^\s,;:()„“\"]+", s or "")]


def _kern(w):
    return w.rstrip(".").lower() if not re.fullmatch(r"(?:n|m|lig|re|li|bds)\.", w, _K) else w.lower()


def _klasse(w):
    k = _kern(w)
    k = {"re.": "rechts", "li.": "links", "bds": "beidseits", "bds.": "beidseits", "beidseitig": "beidseits"}.get(k, k)
    if k in _SEITE:
        return "seite"
    if re.fullmatch(r"(?:rechte|linke)[nrs]?", k):
        return "seite_adj"
    if re.fullmatch(r"\d+(?:[.,]\d+)?(?:x\d+(?:[.,]\d+)?)*", k):
        return "zahl"
    if re.fullmatch(r"(?:hwk|bwk|lwk|swk|th|c|l|s|d)?\d{1,2}(?:[/-](?:hwk|bwk|lwk|swk|th|c|l|s|d)?\d{1,2})?", k):
        return "hoehe"
    if k in _EINHEIT:
        return "einheit"
    if re.fullmatch(r"(?:i{1,3}|iv|v|vi)[ab]?|\d[a-c]", k):
        return "stufe"
    if re.fullmatch(_RICHTUNG + _END, k):
        return "richtung"
    if re.fullmatch(f"(?:{_GRAD}){_END}", k):
        return "grad"
    return ""


def _angleichen(alt, neu):
    """Endung des alten Worts: „geringgradiges … Korrigiere mäßiggradig“ → „mäßiggradiges“; Großschreibung wie vorher."""
    for r in (_GRAD, _RICHTUNG):
        a, n = re.fullmatch(f"({r})({_END})", alt, _K), re.fullmatch(f"({r})({_END})", neu, _K)
        if a and n and (a.group(2) or not n.group(2)):      # dasselbe Hauptwort folgt → derselbe Fall („im medialen Anteil“)
            neu = n.group(1) + a.group(2)
    return neu[:1].upper() + neu[1:] if alt[:1].isupper() and _klasse(alt) in ("grad", "richtung") else neu


def _fenster(alt, neu):
    """Gleich lange Wortfolge der vorigen Aussage, in der sich nur Seite, Zahl, Höhe, Grad oder Richtung unterscheiden → [(von, bis, Text)]."""
    a, n, out = _tok(alt), _tok(neu), []
    if not n or not any(_klasse(w) for _x, _y, w in n):
        return []
    for i in range(len(a) - len(n) + 1):
        paare = [(a[i + k][2], n[k][2]) for k in range(len(n))]
        ungleich = [(x, y) for x, y in paare if _kern(x) != _kern(y)]
        # gleich viele gleiche wie verschiedene Wörter sind egal – jede Abweichung muss dieselbe Art von Angabe sein
        if not ungleich or not all(_klasse(x) and _klasse(x) == _klasse(y) for x, y in ungleich):
            continue
        von, bis = a[i][0], a[i + len(n) - 1][1]
        teil, zu = alt[von:bis], 0
        for k in range(len(n)):
            x, y = paare[k]
            if _kern(x) != _kern(y):
                p, q = a[i + k][0] - von + zu, a[i + k][1] - von + zu
                y = _angleichen(x.rstrip("."), y.rstrip(".")) + ("." if k < len(n) - 1 and x[-1:] == y[-1:] == "." else "")     # „der 6. Rippe“
                teil, zu = teil[:p] + y + teil[q:], zu + len(y) - (q - p)
        out.append((von, bis, teil))
    return out


def _orte(s):
    """Ortsangaben „im Sulcus“, „in der Loge de Guyon“ → [(von, bis, Vorwort)]."""
    t, out, i = _tok(s), [], 0
    while i < len(t):
        k = _kern(t[i][2])
        if k in _LOK and i + 1 < len(t):
            j, haupt = i + 1, False
            while j < len(t):
                w = t[j][2]
                if "," in s[t[j - 1][1]:t[j][0]] or _kern(w) in _GRENZE or _kern(w) in _LOK or _klasse(w) in ("seite", "zahl"):
                    break
                if w[:1].isupper():
                    haupt = True
                elif haupt and _kern(w) not in _ARTIKEL and _kern(w) not in ("de", "des", "nervi", "ulnaris", "carpi") and not re.fullmatch(r"[a-z]+(?:us|is|um|ae|i|a)", w):
                    break
                j += 1
            if haupt:
                out.append((t[i][0], t[j - 1][1], _LOK[k]))
                i = j
                continue
        i += 1
    return out


def _einsetzen(alt, neu, am_ende=False):
    """→ neuer Satz oder None. Genau eine passende Stelle; am_ende: die unmittelbar davor stehende gewinnt."""
    st = _fenster(alt, neu)
    if not st:
        o = _orte(neu)
        if len(o) != 1 or o[0][0] != 0 or o[0][1] < len(neu.rstrip(" .")):
            return None
        da = _orte(alt)
        st = [(v, b, neu.rstrip(" .")) for v, b, p in da if p == o[0][2]] or [(v, b, neu.rstrip(" .")) for v, b, _p in da]
        st = [(v, b, x if v else x[:1].upper() + x[1:]) for v, b, x in st]
    if am_ende and len(st) > 1:
        st = [x for x in st if x[1] >= len(alt.rstrip(" .,;"))]
    if len(st) != 1:
        return None
    v, b, x = st[0]
    punkt = "." if alt[v:b].endswith(".") and not x.endswith(".") else ""
    return alt[:v] + x + punkt + alt[b:]


def _versuch(alt, rest, am_ende):
    rest = _FUELL.sub("", rest.strip())
    r = rest.rstrip(" .")
    x = _einsetzen(alt, r, am_ende)
    if x is not None:
        return x if x.rstrip().endswith(".") or not rest.endswith(".") else x + "."
    tok = _tok(r)
    for n in range(len(tok) - 1, 0, -1):                  # „nein links mit Erguss“: der Anfang korrigiert, der Rest geht weiter
        zu = r[tok[n - 1][1]:]
        if not am_ende and not _ANSCHLUSS.match(zu.strip()):
            continue
        x = _einsetzen(alt, r[:tok[n - 1][1]], am_ende)
        if x is not None:
            return x.rstrip(" .") + (zu if zu.startswith(",") else " " + zu.strip()) + "."
    return None


def korrektur(satz):
    """Ganzer Satz ist eine gesprochene Korrektur → das Neue, sonst ""."""
    m = _ANFANG.match(satz or "")
    if not m:
        return ""
    r = m.group("r").strip()
    if not m.group("k") and re.match(r"\s*korrektur\s+[^:,;–-]", satz, _K):       # „Korrektur links“ ja, „Korrektur Hallux valgus“ nein
        w = _tok(r)
        if not w or not (_klasse(w[0][2]) or _kern(w[0][2]) in _LOK):
            return ""
    return r if re.search(r"\w", r) else ""


def anwenden(voriger, satz):
    """(voriger Satz, Korrektur-Satz) → neuer voriger Satz oder None (nicht eindeutig)."""
    r = korrektur(satz)
    return _versuch(voriger, r, False) if r and (voriger or "").strip() else None


def im_satz(s):
    """„Fraktur rechts, nein links.“ → („Fraktur links.“, Hinweise)."""
    h = []
    for _x in range(4):
        m = None
        for m in _INNEN.finditer(s):
            break
        if m is None or not s[:m.start()].strip():
            return s, h
        # „Bruchspalt nein“ ohne Fortsetzung oder „Pleuraerguss: nein, Pneumothorax: nein“ ist eine Liste, keine Korrektur
        if re.search(r":\s*$", s[:m.start()]) or re.search(r":\s*nein\b", s, _K):
            return s, h
        vor = s[:m.start()]
        neu = _versuch(vor, m.group("r"), True)
        if neu is None:
            h.append(HINWEIS.format(k=m.group(0).strip(" ,;.")))
            return vor.rstrip(" ,;") + ".", h
        s = neu if neu.rstrip().endswith((".", "!", "?")) or not s.rstrip().endswith(".") else neu + "."
    return s, h
