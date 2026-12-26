"""Hörfehler in der Wortlautliste verstehen (kaiscribe-wortlaut-frei-n1, Georg Riegler 26.12.2026: „Wichtig ist dass du dir mein
diktieren lernst!! D.h. Wenn du den Wortlaut falsch erkennst … soll nicht 1:1 der verstandene Satz rauskommen“).

Nur in der Übung, nur innerhalb der angetippten Zeile: das Erkannte wird gegen Befund, Struktur und Beispielsatz der Zeile gelesen.
1. Grad: „mässige kargeste“ / „mäßig gerade“ → „mäßiggradig(e)“ (Grad-Wort ist gehört, nur „-gradig“ ist verhört).
2. Unbekannte Wörter nach Klang (Kölner Phonetik) gegen die Wörter der Zeile: „HTB“ → „H-TEP“.
3. Bleibt ein unbekanntes Wort: EIN KI-Aufruf (macht der Browser, hier nur Prompt + Prüfung der Antwort).
Nie: Grad, Seite, Höhe, Zahl oder Verneinung ergänzen/ändern (sonst „nochmal sagen“); nie eine andere Diagnose umbiegen.
Nur Standardbibliothek, keine Verbindung, kein Unterprozess. Tests: tests/offline/test_wortlaut_frei.py
"""
from __future__ import annotations

import difflib
import importlib.util
import json
import os
import re

HIER = os.path.dirname(os.path.abspath(__file__))
_WORT = re.compile(r"[A-Za-zÄÖÜäöüß]+(?:-[A-Za-zÄÖÜäöüß]+)*")
_PLATZ = re.compile(r"<[^>]*>")
_GRADIG = re.compile(r"gradig(e[nrms]?)?$", re.I)
_VOR = {"mäßig": "mäßig", "mässig": "mäßig", "massig": "mäßig", "gering": "gering", "geringst": "geringst", "hoch": "hoch", "höher": "höher",
        "mittel": "mittel", "leicht": "leicht"}
_WIE_GRADIG = {"gerade", "gerader", "geraden", "gerades", "grade", "grad", "grades", "graden", "grader", "gradig", "gradige", "gradiger",
               "gradigen", "gradiges", "karge", "karger", "kargen"}
_ALLTAG = set("""der die das des dem den ein eine einer eines einem einen und oder sowie mit ohne bei im in am an auf von vom zur zum nach um ist sind war
 zeigt zeigen sich wie als auch nur noch nicht kein keine keiner keinen keinem keines sehr gut etwas wenig wenige mehr viel viele beide beiden beidseits
 rechts links rechte rechter rechten rechtes linke linker linken linkes sonst ansonsten übrigen unten oben beschriebenen abgesehen zustand status post
 grad arthrose kellgren lawrence befund ergebnis wieder deutlich mäßig mässig gering geringe leicht leichte klein kleine kleiner kleines kleinen groß
 große großer hochgradig höhergradig geringgradig mäßiggradig mittelgradig angedeutet flachbogig streiche ersetze gefüllt leer null eins zwei drei vier
 fünf sechs sieben acht neun zehn zentimeter millimeter hüft h-tep tep hüft-tep knie-tep k-tep hws bws lws cm mm ml ap""".split())
_GRUPPE = (("gering", "leicht", "minimal", "diskret", "beginnend", "inzipient", "angedeutet", "initial"), ("mäßig", "mässig", "mittel"),
           ("deutlich", "stark", "ausgeprägt", "hochgradig", "höhergradig", "schwer", "massiv", "fortgeschritten"), ("klein", "zart"), ("groß", "kräftig"))
_GRAD_W = re.compile(r"(?<![\wäöüß])(" + "|".join(w for g in _GRUPPE for w in g) + r")(?:gradig)?(?:e[nrms]?)?(?![\wäöüß])|"
                     r"(?<![\wäöüß])grad\s+(?:[1-4]|i{1,3}|iv|eins|zwei|drei|vier)(?![\wäöüß])", re.I)
_SEITE_W = re.compile(r"(?<![\wäöüß])(?:(rechts|rechte|dextro|dextra)|(links|linke|sinistro|sinistra)|(beidseit|beiderseit|beide|bds))", re.I)
_HOEHE = re.compile(r"(?<![\w])(?:C|Th|TH|L|S|BWK|LWK|HWK)\s?\d{1,2}(?:\s?[/-]\s?(?:C|Th|L|S)?\s?\d{1,2})?(?!\w)")
_ZAHL = re.compile(r"\d+(?:[.,]\d+)?|(?<![\wäöüß])(?:eins|zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn)(?![\wäöüß])", re.I)
_NEIN = re.compile(r"(?<![\wäöüß])(?:kein\w*|ohne|nicht)(?![\wäöüß])", re.I)
_LEX: dict = {}


# ───────────────────────────── Klang ─────────────────────────────
def klang(wort):
    """Kölner Phonetik ohne Vokale."""
    w = re.sub(r"[^a-zäöüß]", "", (wort or "").lower()).replace("ß", "s").replace("ph", "f")
    aus = []
    for i, c in enumerate(w):
        v, n = w[i - 1] if i else "", w[i + 1] if i + 1 < len(w) else ""
        if c in "aeiouyjäöüh":
            k = "" if c == "h" else "0"
        elif c in "bp":
            k = "1"
        elif c in "dt":
            k = "8" if n and n in "csz" else "2"
        elif c in "fvw":
            k = "3"
        elif c in "gkq":
            k = "4"
        elif c == "c":
            k = "4" if (n and n in "ahkoqrux" and v not in ("s", "z")) else "8"
        elif c == "x":
            k = "48"
        elif c == "l":
            k = "5"
        elif c in "mn":
            k = "6"
        elif c == "r":
            k = "7"
        else:
            k = "8"
        for z in k:
            if not aus or aus[-1] != z:
                aus.append(z)
    return "".join(aus).replace("0", "")


def aehnlich(a, b):
    return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio() if a and b else 0.0


# ───────────────────────────── bekannte Wörter ─────────────────────────────
def _stamm(w):
    return re.sub(r"(?:en|er|es|em|e|n|s)$", "", w) if len(w) > 4 else w


def lexikon(ks=None):
    """Alle Wörter der Vorlagen, der Satz-Bibliothek und der Wortlautliste (klein, dazu Stämme)."""
    orte = [o for o in (ks, os.path.join(HIER, "ks"), os.path.dirname(ks) if ks else None, os.path.dirname(os.path.dirname(HIER)), HIER) if o]
    if tuple(orte) in _LEX:
        return _LEX[tuple(orte)]
    w = set(_ALLTAG)
    for n in ("templates.json", "satz_bibliothek.json", "phrases.json", "wortlaut_liste.json"):
        p = next((os.path.join(o, n) for o in orte + [HIER] if os.path.isfile(os.path.join(o, n))), None)
        if not p:
            continue
        with open(p, encoding="utf-8") as f:
            for x in _WORT.findall(json.dumps(json.load(f), ensure_ascii=False).replace("\\n", " ")):
                w.add(x.lower())
                w.update(t for t in x.lower().split("-") if len(t) > 3)
    aus = w | {_stamm(x) for x in w}
    _LEX[tuple(orte)] = aus
    return aus


def bekannt(wort, lex):
    w = wort.lower()
    if len(w) < 2 or w in lex or _stamm(w) in lex:
        return True
    if "-" in w:
        return all(bekannt(t, lex) for t in w.split("-") if t)
    for i in range(4, len(w) - 3):              # Zusammensetzung aus zwei bekannten Teilen (auch mit Fugen-s)
        a, b = w[:i], w[i:]
        if (b in lex or _stamm(b) in lex) and (a in lex or (a.endswith("s") and a[:-1] in lex)) and len(b) >= 4:
            return True
    return False


def unbekannt(text, lex):
    return [m.group(0) for m in _WORT.finditer(text or "") if not bekannt(m.group(0), lex)]


# ───────────────────────────── Zeile ─────────────────────────────
def _fest(text):
    """Was nie geändert werden darf: Grade, Seiten, Höhen, Zahlen, Verneinung."""
    t = _HOEHE.sub(" ", text or "")
    grade = set()
    for m in _GRAD_W.finditer(t):
        w = (m.group(1) or m.group(0)).lower()
        grade.add("mäßig" if w == "mässig" else w)
    seiten = {n for m in _SEITE_W.finditer(t) for n, g in zip("rlb", m.groups()) if g}
    return {"Grad": grade, "Seite": seiten, "Höhe": {re.sub(r"\s", "", x).lower() for x in _HOEHE.findall(text or "")},
            "Zahl": {x.lower() for x in _ZAHL.findall(t)}, "Verneinung": bool(_NEIN.search(t))}


def geaendert(gehoert, satz):
    a, b = _fest(gehoert), _fest(satz)
    return [k for k in a if a[k] != b[k]]


def _worte_der_zeile(z):
    aus = []
    for f in ("sag", "ergebnis", "beschreibung", "befund", "struktur"):
        for w in _WORT.findall(_PLATZ.sub(" ", str(z.get(f) or ""))):
            if len(w) >= 3 and w.lower() not in {x.lower() for x in aus} and not _GRAD_W.fullmatch(w) and not _GRADIG.search(w) \
                    and not _SEITE_W.match(w) and not _NEIN.fullmatch(w) and (w.lower() not in _ALLTAG or "tep" in w.lower()):
                aus.append(w)
    return aus


def _namen(z):
    return [_stamm(w.lower()) for w in _WORT.findall(re.sub(r"\([^)]*\)", " ", str(z.get("befund") or ""))) if len(w) >= 5]


def andere_diagnose(z, text, zeilen):
    """Name einer ANDEREN Diagnose der Liste im Text, während die eigene fehlt → Name oder ''."""
    t = " ".join(_WORT.findall(text.lower()))
    eigen = _namen(z)
    if eigen and all(n in t for n in eigen):
        return ""
    treffer = [x for x in zeilen if not x.get("wort") and x.get("befund") != z.get("befund") and _namen(x)
               and max(map(len, _namen(x))) >= 7 and all(n in t for n in _namen(x))]
    selbst = " ".join(str(z.get(f) or "") for f in ("sag", "ergebnis", "beschreibung", "befund")).lower()
    ohne = [x for x in treffer if not set(_namen(x)) & set(eigen) and not all(n in selbst for n in _namen(x))]
    return max(ohne, key=lambda x: len(x["befund"]))["befund"] if ohne else ""


def _grad_regel(z, text, lex):
    """„mäßig gerade“ → „mäßiggradig“ (Endung wie im Beispielsatz der Zeile)."""
    sag = next((m for w in _WORT.findall(str(z.get("sag") or "")) for m in [_GRADIG.search(w)] if m), None)

    def tausch(m):
        a, b = m.group(1), m.group(2)
        vor = re.sub(r"e[nrms]?$", "", a.lower())
        vor = vor if vor in _VOR else a.lower()
        if vor not in _VOR or not (b.lower() in _WIE_GRADIG or (not bekannt(b, lex) and aehnlich(klang(b), "4724") >= 0.65)):
            return m.group(0)
        g = _GRADIG.search(b)
        ende = (g.group(1) or "") if g else (sag.group(1) or "") if sag else a[len(vor):]
        w = _VOR[vor] + "gradig" + ende
        return w[:1].upper() + w[1:] if a[:1].isupper() else w
    def ein_wort(m):                             # „Geringradige“, „messiggradige“: gleicher Klang wie ein Grad-Wort
        w = m.group(0)
        ende = re.search(r"(?:e[nrms]?)?$", w.lower()).group(0)
        g = next((x for x in ("geringgradig", "mäßiggradig", "hochgradig", "höhergradig", "mittelgradig")
                  if klang(x + ende) == klang(w) and x[0] == w[0].lower()), None) if len(w) >= 8 and not bekannt(w, lex) else None
        return w if g is None else (g[:1].upper() if w[:1].isupper() else g[:1]) + g[1:] + ende
    t = re.sub(r"([A-Za-zÄÖÜäöüß]+)\s+([A-Za-zÄÖÜäöüß]+)", tausch, text)
    return re.sub(r"[A-Za-zÄÖÜäöüß]+", ein_wort, t)




def _klang_regel(z, text, lex):
    """Unbekannte Wörter (allein oder mit Nachbarn) → gleich klingendes Wort der Zeile."""
    worte = _worte_der_zeile(z)
    kl = [(w, klang(w)) for w in worte]
    for _ in range(4):
        ms = list(_WORT.finditer(text))
        bestes = None
        for i, m in enumerate(ms):
            if bekannt(m.group(0), lex) or _GRAD_W.fullmatch(m.group(0)):
                continue
            for a in range(max(0, i - 2), i + 1):
                for b in range(i, min(len(ms), i + 3)):
                    if b - a > 2 or any(_GRAD_W.fullmatch(x.group(0)) or _SEITE_W.match(x.group(0)) or _NEIN.fullmatch(x.group(0))
                                        for x in ms[a:b + 1]):
                        continue
                    stueck = "".join(x.group(0) for x in ms[a:b + 1])
                    ks = klang(stueck)
                    for w, k in kl:
                        if len(k) < 4 or len(ks) < 4:
                            ok = ks == k and len(k) >= 2 and stueck[:1].lower() == w[:1].lower() and abs(len(stueck) - len(w)) <= 3
                            p = 1.0 if ok else 0
                        else:
                            p = aehnlich(ks, k)
                        p -= 0.02 * (b - a)
                        if p >= 0.75 and (bestes is None or p > bestes[0]):
                            bestes = (p, ms[a].start(), ms[b].end(), w)
        if not bestes:
            break
        _p, a, b, w = bestes
        if w.lower() in text[:a].lower() + text[b:].lower():      # steht schon da → nicht doppelt
            break
        text = text[:a] + w + text[b:]
    return text


def paare(gehoert, verstanden):
    """Wortweise Unterschiede → [[gehört, verstanden], …]."""
    a, b = gehoert.split(), verstanden.split()
    k = lambda x: x.strip(".,;:").lower()  # noqa: E731
    aus = []
    for op, i, j, m, n in difflib.SequenceMatcher(None, [k(x) for x in a], [k(x) for x in b], autojunk=False).get_opcodes():
        if op != "equal":
            aus.append([" ".join(a[i:j]).strip(".,;:"), " ".join(b[m:n]).strip(".,;:")])
    return aus


def prompt(z, text, satz=""):
    return ("Ein Radiologe übt Diktate. Die Spracherkennung hat sich vermutlich verhört. Er hat diese Zeile angetippt:\n"
            f"Diagnose: {z.get('befund') or ''}\nStruktur: {z.get('struktur') or ''}\nBeispielsatz: {z.get('sag') or ''}\n"
            + (f"Er spricht diesen Satz neu: {satz}\n" if satz else "") +
            f"Gehört: {text}\n\n"
            "Welcher Satz ist gemeint? Nur verhörte Wörter durch die ähnlich klingenden richtigen Fachwörter ersetzen, alles andere wörtlich "
            "lassen. NIE einen Grad, eine Seite, eine Höhe, eine Zahl oder eine Verneinung ergänzen, ändern oder aus dem Beispielsatz "
            "übernehmen. Klingt es nach einer anderen Diagnose: gemeint = \"andere\". Nicht erkennbar: gemeint = \"unklar\".\n"
            'Antworte nur mit JSON: {"gemeint": "diese"|"andere"|"unklar", "satz": "…"}')


def _antwort(text):
    m = re.search(r"\{.*\}", text or "", re.S)
    try:
        d = json.loads(m.group(0)) if m else {}
    except ValueError:
        d = {}
    return d if isinstance(d, dict) else {}


def gleich_klang(a, b):
    """Dasselbe gesprochen, nur anders geschrieben („Kolezüstektomi“ = „Cholezystektomie“)."""
    return klang(a) == klang(b)


_PERSON: dict = {}


def _person(text, kuerzel, ks=None):
    """Gelernte sichere Hörfehler dieses Arztes (misheard_words.json → person, dieselbe Liste wie im echten Diktat)."""
    ort = next((o for o in (ks, os.path.join(HIER, "ks"), os.path.join(os.path.dirname(os.path.dirname(HIER)), "source_code"))
                if o and os.path.isfile(os.path.join(o, "misheard.py"))), None)
    if not kuerzel or not ort:
        return text
    try:
        if ort not in _PERSON:
            sp = importlib.util.spec_from_file_location("_wh_misheard", os.path.join(ort, "misheard.py"))
            m = importlib.util.module_from_spec(sp)
            sp.loader.exec_module(m)
            _PERSON[ort] = m
        return _PERSON[ort].person_anwenden(text, kuerzel)
    except Exception:   # noqa: BLE001 – ältere Fassung ohne persönliche Liste: wie gehört
        return text


def verstehen(z, diktat, zeilen=(), ks=None, satz="", antwort=None, kuerzel=""):
    """Gehörtes gegen die Zeile lesen → {"diktat", "paare", "nochmal": ["Grad" …], "andere", "unklar": [Wörter], "prompt"?}."""
    lex = lexikon(ks)
    t = " ".join((diktat or "").split())
    aus = {"diktat": t, "paare": [], "nochmal": [], "andere": "", "unklar": []}
    if not t or z.get("wort"):
        return aus
    neu = _grad_regel(z, t, lex)
    nah = _person(_klang_regel(z, neu, lex), kuerzel, ks)       # die Wörter der Zeile gehen vor
    aus["andere"] = andere_diagnose(z, nah, zeilen)
    if not aus["andere"]:
        neu = nah
        rest = unbekannt(neu, lex)
        wie_grad = [w for w in rest if aehnlich(klang(w), "4724") >= 0.65 and len(klang(w)) <= 5]
        if wie_grad and "Grad" not in aus["nochmal"] and not _fest(neu)["Grad"]:
            aus["nochmal"].append("Grad")
        elif rest and antwort is None:
            aus["prompt"] = prompt(z, neu, satz)
        elif rest:
            d = _antwort(antwort)
            s = " ".join(str(d.get("satz") or "").split())[:400]
            if d.get("gemeint") == "diese" and s:
                weg = geaendert(neu, s)
                if weg:
                    aus["nochmal"] += [w for w in weg if w not in aus["nochmal"]]
                elif not andere_diagnose(z, s, zeilen) and aehnlich(klang(neu), klang(s)) >= 0.5:
                    neu = s
            elif d.get("gemeint") == "andere":
                aus["andere"] = "?"
            if s and neu != s and not geaendert(neu, s) and gleich_klang(neu, s):       # klingt gleich = nur die Schreibweise, kein Umbiegen
                neu = s
        aus["unklar"] = unbekannt(neu, lex)
    aus["diktat"] = neu
    aus["paare"] = paare(t, neu)
    return aus


# ───────────────────────────── stimmt die bestätigte Zeile? ─────────────────────────────
def _stufen(text):
    t = re.sub(r"\([^)]*\)", " ", text or "").lower()
    return {i for m in _GRAD_W.finditer(t) if m.group(1) for i, g in enumerate(_GRUPPE[:3]) if m.group(1) in g}


def unstimmig(e, ks=None):
    """Was gegen die Übernahme als Regel spricht → Hinweise (leer = stimmig). Selbst geschriebene Wörter gelten als bekannt."""
    lex = lexikon(ks)
    eigen = {w.lower() for s in e.get("saetze") or [] if s.get("q") == "geschrieben" for w in _WORT.findall(s.get("neu") or "")}
    neu = " ".join(s.get("neu") or "" for s in e.get("saetze") or [] if s.get("q") != "geschrieben")
    b, erg, d = str(e.get("beschreibung") or ""), str(e.get("ergebnis") or ""), str(e.get("diktat") or "")
    aus, fremd = [], []
    for w in unbekannt(f"{d} {neu}", lex):
        if w.lower() not in eigen and w not in fremd:
            fremd.append(w)
    if fremd:
        aus.append("Wort nicht verstanden: " + ", ".join(fremd[:4]))
    if _stufen(b) and _stufen(erg) and not _stufen(b) & _stufen(erg):
        aus.append("Grad in Beschreibung und Ergebnis verschieden")
    sb, se = _fest(b)["Seite"], _fest(re.sub(r"\([^)]*\)", " ", erg))["Seite"]
    if sb and se and not sb & se:
        aus.append("Seite in Beschreibung und Ergebnis verschieden")
    return aus
