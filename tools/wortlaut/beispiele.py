"""Fertiger, sprechbarer Beispielsatz je Zeile der Wortlautliste (kaiscribe-wortlaut-antippen-n1, Georg Riegler 25.12.2026).

Georg: „Was muss ich immer genau sagen?“ – die Zeile zeigte nur Platzhalter („<Grad> Coxarthrose <Seite>“). Aus dem
Vorschlag der Liste (Ergebnis, sonst Beschreibung) wird EIN Satz mit Grad, Seite, Höhe und Wert: „Mäßiggradige Coxarthrose
rechts.“ Nur Anzeige – der Satz ist nie eine Regel. Aufruf: training.py liste (neu aus dem Sheet) bzw. training.py beispiele.
"""
from __future__ import annotations

import re

_LEER = re.compile(r"^(?:kein\s+(?:ergebnispunkt|beschreibungssatz)|entfällt|–|-|laut diktat|[„]?gleich)", re.I)
_NEUTRUM = re.compile(r"(?:ödem|emphysem|hämatom|syndrom|serom|bild|impingement|kinking|coiling|genu|valgum|varum|gleiten|ganglion|"
                      r"lymphödem|-zeichen|osteophytom|lipom|fibrom|genua|volumen|kaliber|crus|konkrement|residuum|papillom)$", re.I)
_MASK = re.compile(r"(?:erguss|sporn|stand|valgus|varus|spalt|versatz|defekt|aspekt|reflux|knoten|aufstau|harnstau|hydrops|verschluss|"
                   r"verlust|rundrücken|kalk|riss|einriss|abstand|prolaps|bulging|rand|schatten|anteil|hochwuchs|umbau|hallux|pes|"
                   r"knick|senkfuß|spreizfuß|plattfuß|hohlfuß|plaque-besatz|besatz|überhang|tonus|befund|index|status|saum|"
                   r"uterus|sinus|recessus|rest|aszites|meteorismus|sludge|beckenschiefstand|gelenkserguss|lungenhochstand|blutfluss|gleitwirbel|anbau)$", re.I)
_VOR_N = re.compile(r"(?<![\wäöüß])(?:eine)\s+$", re.I)
_VOR_EN = re.compile(r"(?<![\wäöüß])(?:einem|einen|dem|den|des|der|die|im|am|zum|vom)\s+$", re.I)
# Zeilen, deren Vorschlag sich nicht allgemein füllen lässt
_FEST = {"thorax|rippen|fraktur": "Fraktur der sechsten Rippe rechts."}
_HOEHE = {"HWS": "C5/C6", "BWS": "Th7/Th8", "LWS": "L4/L5", "Wirbelsäule gesamt": "L4/L5",
          "Schädel/Gesicht": "Regio 36"}


def _grad(davor, danach):
    w = re.match(r"\s*([A-Za-zÄÖÜäöüß-]+)", danach or "")
    w = w.group(1) if w else ""
    if not w or w.lower() in ("und", "sowie", "im", "in", "der", "nach"):
        return "mäßiggradig"
    if w[:1].islower():                                    # Eigenschaftswort folgt
        nomen = re.match(r"\s*(?:[a-zäöüß-]+\s+)+([A-ZÄÖÜ][\wäöüß-]+)", danach)
        if re.match(r"(?:ein|ver|ge|er|zer|auf|ab|aus|herab|wieder|be)\w*t(?:e[nrs]?)?$", w) or not nomen or w.endswith(("t", "ig", "isch")):
            return "mäßiggradig"
        return "mäßiggradig" + (re.search(r"(en|er|es|e)$", w) or [""])[0]
    if _VOR_N.search(davor):
        return "mäßiggradige"
    if re.search(r"(?<![\wäöüß])(?:einem|einen|dem|den|des|im|am|zum|vom|die|eines)\s+$", davor, re.I):
        return "mäßiggradigen"
    if re.search(r"(?<![\wäöüß])(?:der|einer|zur)\s+$", davor, re.I):
        return "mäßiggradigen"
    if _NEUTRUM.search(w):
        return "mäßiggradiges"
    if _MASK.search(w):
        return "mäßiggradiger"
    if re.search(r"(?<![\wäöüß])(?:mit|bei|von|nach)\s+$", davor, re.I) and not w.endswith(("en", "n")):
        return "mäßiggradiger"
    return "mäßiggradige"


def _seite(davor, danach, plural=False):
    w = re.match(r"\s*([A-Za-zÄÖÜäöüß-]+)", danach or "")
    w = w.group(1) if w else ""
    if re.match(r"[nrs]\s", danach or ""):                  # „des <Seite>n lateralen …“
        return "rechte"
    if danach[:1].isalpha() or danach[:1] == "-":           # „<Seite>konvexe“
        return "rechts"
    if not w or not w[:1].isupper() or re.search(r"(?:um|bis|von|auf|mit|cm|mm)$", w):
        return "rechts" if not re.match(r"\s+[a-zäöü]+(?:en|er|es|e)\s+[A-ZÄÖÜ]", danach) or not _VOR_EN.search(davor) else \
            ("rechte" if re.search(r"\bdie\s+$", davor, re.I) else "rechten")
    if re.search(r"(?<![\wäöüß])(?:des|dem|den|im|am|vom|zum|beim|einem|einen)\s+$", davor, re.I):
        return "rechten"
    if re.search(r"(?<![\wäöüß])der\s+$", davor, re.I):
        return "rechte" if re.match(r"^\s*(?:der)\s+$", davor, re.I) else "rechten"
    if re.search(r"(?<![\wäöüß])(?:die|das|eine)\s+$", davor, re.I):
        return "rechten" if w.endswith("en") else "rechte"
    return "rechts"


def _wert(davor, danach, z):
    t = (davor[-60:] + " " + danach[:12] + " " + z.get("befund", "")).lower()
    if re.search(r"bi-?rads|acr|klassifikation", davor[-22:], re.I):
        return "2"
    if re.search(r"t-wert|t-score", davor[-30:], re.I):
        return "minus 1,5"
    if re.search(r"tbs|trabekel", davor, re.I) and not danach.strip()[:1].isalpha():
        return "1,35"
    if re.search(r"tbs(?:\s+über)?\s*$", davor, re.I):
        return "1,35"
    if re.search(r"kontrolle in\s+$", davor, re.I):
        return "6 Monaten"
    if re.search(r"knochenalter|\balter\s+$", davor, re.I) and not re.search(r"körpergröße", davor, re.I):
        return "8 Jahre"
    if re.search(r"körpergröße|körperlänge", davor, re.I):
        return "130 cm"
    if re.search(r"struma\s+$", davor, re.I):
        return "Grad 2"
    if "°" in danach[:4] or "grad" in danach[:6].lower():
        return "14"
    if "winkel" in t and not re.match(r"\s*(?:mm|cm)", danach):
        return "14°"
    if "mm²" in danach[:6]:
        return "14"
    if "ml" in danach[:5]:
        return "12"
    if "cm" in danach[:5]:
        return "2"
    if "%" in danach[:4]:
        return "50"
    if re.search(r"jahr", danach[:9], re.I):
        return "8"
    if not re.match(r"\s*(?:mm|cm|mal|x)\b", danach) and re.search(r"(?:misst|messende?|beträgt|höhe|größe|\bmit|^)\s*$", davor, re.I):
        return "6 mm"
    return "6"


def _fuellen(t, z):
    t = re.sub(r"⟨\s*(?:Grad)\s*⟩|\{\s*Grad\s*\}", "<Grad>", t)
    t = re.sub(r"⟦Datum⟧", "<Datum>", t).replace("⟦Name⟧", "Muster").replace("G<Grad>", "G2").replace(" > ", " über ")
    q = re.search(r"„([^“]+)“", t)
    if q and re.search(r"[⟨{]|ersetzt|nach |nur wenn|bzw\.", t):
        t = q.group(1)
    t = re.sub(r"\s*\((?:ersetzt|nach|nur|statt)[^)]*\)", "", t)
    t = re.sub(r"\s*\(Arthrose Grad[^)]*\)", "", t)
    t = re.sub(r"\s*\(Normwert[^)]*\)|\s*\(Rosenbek[^)]*\)", "", t)
    t = re.sub(r"[⟨{]([^⟩}]*)[⟩}]", lambda m: "" if re.search(r"…|\[|\d\)|Score", m.group(1)) else m.group(1).split("/")[0].strip(), t)
    aus, pos = "", 0
    for m in re.finditer(r"<([^<>]+)>|\[([^\]]+)\]", t):
        aus += t[pos:m.start()]
        n, danach = (m.group(1) or m.group(2)).strip(), t[m.end():]
        if n == "Grad":
            w = _grad(aus, danach)
        elif n == "Seite":
            w = _seite(aus, danach)
        elif n == "Höhe":
            w = _HOEHE.get(z.get("region") or "", "L4/L5")
            if re.search(r"region\s+$", aus, re.I):
                w = w.replace("Regio ", "")
            elif re.search(r"behandelter\s+$", aus, re.I):
                w = w.replace("Regio", "Zahn")
            if re.search(r"nerv|sono", (z.get("region") or ""), re.I):
                w = "des Ellbogens" if re.search(r"höhe\s+$", aus, re.I) else "des Sulcus" if re.search(r"höhe der\s+$", aus, re.I) else "Ellbogen"
        elif n == "Strahl":
            w = "Digitus II"
        elif n == "Datum":
            w = "12.03.2025"
        elif n == "medial/lateral":
            w = "medial"
        elif n == "Richtung":
            w = "mesial"
        elif n == "Zahn":
            w = "Zahn 38"
        elif n == "Ort":
            w = "distalen"
        elif n.startswith("K&L"):
            return ""
        else:
            w = _wert(aus, danach, z)
        aus += w
        pos = m.end()
    t = aus + t[pos:]
    t = re.sub(r"[…„“]", "", t)
    t = re.sub(r"^(\w+)(?:\s/\s[\w ]+?)+(?=\s[A-ZÄÖÜ]\w+\sder)", r"\1", t)     # „A / B / C Kippung der …“ → „A Kippung der …“
    t = re.sub(r"^\(([^()]*)\)\.?$", r"\1", t)
    t = re.sub(r"\s+([.,;:])", r"\1", re.sub(r"\s{2,}", " ", t)).strip(" ,;:")
    t = re.sub(r"\.{2,}", ".", t)
    return t


def beispiel(z):
    """Zeile der Liste → ein sprechbarer Satz mit Grad und Seite (wo die Zeile sie vorsieht)."""
    if z.get("wort"):
        return z.get("befund") or ""
    if z.get("key") in _FEST:
        return _FEST[z["key"]]
    for q in (z.get("ergebnis"), z.get("beschreibung")):
        q = (q or "").strip()
        if not q or _LEER.match(q):
            continue
        t = _fuellen(q, z)
        if re.search(r"[A-Za-zÄÖÜäöüß0-9]{2,}", t):
            break
    else:
        t = " ".join(x for x in (z.get("befund"), z.get("struktur") if z.get("struktur") not in ("allgemein", None) else "") if x)
    soll = " ".join(str(z.get(x) or "") for x in ("grad", "ergebnis", "beschreibung"))
    t = re.sub(r"\s*\(verneint\)", "", t).rstrip(" .")
    if "<Grad>" in soll and "mäßiggradig" not in t.lower() and not re.search(r"\bG[1-3]\b", t):
        t = _ersatz_grad(t)
    if "<Seite>" in soll and not re.search(r"\brecht", t, re.I):
        t = re.sub(r"^((?:\w+ge \s*)?)Skoliose", r"\1Rechtskonvexe Skoliose", t) if re.match(r"(?:\w+ )?Skoliose", t) else t + " rechts"
    return t[:1].upper() + t[1:] + "."


def _ersatz_grad(t):
    m = re.match(r"^(?:Kleine[rs]?|Beginnende[rs]?|Inzipiente[rs]?|Geringe[rs]?|Leichte[rs]?|Hochgradige[rs]?|Deutliche[rs]?)\s", t)
    if m:
        return t
    m = re.match(r"^(Verdacht auf|Bild wie bei|Bild wie bei einer|Zeichen einer)\s+(.*)$", t)
    if m:
        return m.group(1) + " " + (_grad("", " " + m.group(2)) if m.group(1).startswith("Verdacht") else "mäßiggradiger") + " " + m.group(2)
    if re.match(r"^[A-ZÄÖÜ][a-zäöüß]+e[nrs]?\s+(?:[a-zäöüß]+\s+)*[A-ZÄÖÜ]", t) and not re.match(r"^\w+(?:ose[ns]?|ie|itis|ese|ion|ung)\s", t):
        t = t[:1].lower() + t[1:]                           # „Degenerative Veränderungen“ → „Mäßiggradige degenerative …“
        return "mäßiggradige " + t
    return _grad("", " " + t) + " " + t
