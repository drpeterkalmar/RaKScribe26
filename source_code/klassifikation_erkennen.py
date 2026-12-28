"""Klassifikation aus der diktierten Beschreibung (kaiscribe-klassifikation-erkennen-n1, Georg Riegler 26.12.2026).

A  automatisch: Genant, Meyerding, Weber, Salter-Harris, Castellvi, Neer, Rockwood – nur wenn das Diktat den Grad EINDEUTIG
   festlegt → „(Genant Grad 2)“ am Ergebnis-Punkt. Umgekehrt (Typ → Beschreibung) liefert typ_beschreibung() den Satz für
   satz_bibliothek.klassifikation (Genant, Castellvi, Neer, Rockwood; die übrigen stehen in satz_bibliothek.json).
B  Vorschlagszeile: alle anderen Einteilungen und nicht eindeutige Fälle → Stand.klass_vorschlag, nie im Befund. Ein Klick
   ({"art": "klass", "id": …, "an": true}) übernimmt, ein zweiter nimmt zurück.
Merkmalslisten: satz_bibliothek.json „einteilungen“ / „beschreibung_vorschlag“. Schalter: nur_befund_regeln.json
„klassifikation_erkennen“ (Übung rg, Ordi leer = aus). Kein KI-Aufruf, keine Rückfrage. BI-RADS/ACR und Messwerte nie."""
import contextvars
import re
from dataclasses import dataclass, field

import satz_bibliothek as sb

ALTER = contextvars.ContextVar("nb_klass_alter", default=None)       # Alter in Jahren (Leistungsdaten des Falls) oder None
GESCHLECHT = contextvars.ContextVar("nb_klass_geschlecht", default=None)     # „w“ | „m“ (Leistungsdaten des Falls) oder None
HAND = contextvars.ContextVar("ke_hand", default=False)       # Grundlage = von Hand geänderter Stand (Übung reicht dafür nur den Text)

_NICHT_TITEL = re.compile(r"mamm|dexa|densito|knochendichte", re.I)
_BLOCK = re.compile(
    r"(?<![\wäöüß])(?:verdacht\w*|v\.?\s?a|fraglich\w*|möglich\w*|dd|differen[tz]ial\w*|zustand|z\.\s?n|status|st\.\s?p|operiert\w*|"
    r"versorgt\w*|osteosynthe\w*|bekannt\w*|vergleich\w*|unverändert\w*|vor(?:aufnahme|untersuchung|befund|bestehend)\w*|früher\w*|"
    r"zuvor|damals|oder|bzw|eher|ausschlu\w+|falls|kontrolle|empfohlen|nicht\s+(?:sicher|eindeutig|beurteilbar)\w*)(?![\wäöüß])|\?", re.I)
_ALT = re.compile(r"(?<![\wäöüß])(?:alte?[rnsm]?|konsolidiert\w*|verheilt\w*)(?![\wäöüß])", re.I)
_TRAUMA = re.compile(r"(?<![\wäöüß])(?:[\wäöüß]*traumat?\w*|[\wäöüß-]*unfall\w*|[\wäöüß-]*sturz\w*|gestürzt\w*|gestolpert)(?![\wäöüß])", re.I)
_TRAUMA_KEIN = re.compile(r"(?<![\wäöüß])(?:kein\w*|ohne|nicht)\s+(?:\w+\s+){0,2}(?:trauma\w*|unfall\w*|sturz\w*)|atraumat\w*", re.I)
_ROEM = {"i": 1, "ii": 2, "iii": 3, "iv": 4, "v": 5, "vi": 6}
_WORT = {"eins": 1, "zwei": 2, "drei": 3, "vier": 4, "fünf": 5, "sechs": 6}
_ZEHNER = {"zehn": 10, "fünfzehn": 15, "zwanzig": 20, "fünfundzwanzig": 25, "dreißig": 30, "fünfunddreißig": 35, "vierzig": 40,
           "fünfundvierzig": 45, "fünfzig": 50, "sechzig": 60, "siebzig": 70, "achtzig": 80, "neunzig": 90, "hundert": 100}
_L, _R = r"(?<![\wäöüß])", r"(?![\wäöüß])"
_EPS = 0.01

NAMEN = {"genant": r"genant", "meyerding": r"meyerding", "weber": r"weber", "salter-harris": r"salter(?:[\s-]*harris)?",
         "castellvi": r"castellvi", "neer": r"neer", "rockwood": r"rockwood", "kl": r"kellgren(?:[\s-]*(?:und\s+|&\s*)?lawrence)?|k\s*&\s*l"}


def _namen():
    return dict(NAMEN, **{e["id"]: e["name"] for e in sb.daten().get("einteilungen") or []})


# ───────────────────────────── Diktat vorbereiten ─────────────────────────────
@dataclass
class Lauf:
    ohne: set = field(default_factory=set)
    klass: list = field(default_factory=list)       # Klick-Ereignisse der Reihe nach


_WIRBELWORT = re.compile(r"(?:[lb]wk|wirbel|sinter|höhenminder|deckplatt|\b(?:l|th|bw|lw)\s?\d)", re.I)
_HOER = [
    (r"(?:schenant|jenant|genand|genan|schenand|genannt)(?=[\s,-]*(?:grad\s*|typ\s*)?(?:[1-3]|i{1,3}|eins|zwei|drei)(?![\wäöüß%]))", "Genant", _WIRBELWORT),
    (r"(?<=ohne )(?:schenant|jenant|genand|schenand)", "Genant", None),
    (r"(?:meierding|mayerding|maierding|meyer-?\s?ding|meier-?\s?ding|meierting|meyerting)", "Meyerding", None),
    (r"(?:kastell?wi|castell?wi|kastell?vi|castelvi|kastel\s?vi)", "Castellvi", None),
    (r"(?:rock\s?wu[td]t?|rock\s?wood|rockwutt|rock\s?wud)", "Rockwood", None),
    (r"(?:nier|nir|neher|near)(?=[\s,-]*(?:grad\s*|typ\s*|klassifikation\s*)?(?:[1-4]|eins|zwei|drei|vier)(?:[\s-]*part)?(?![\wäöüß%]))", "Neer",
     re.compile(r"humerus|tuberculum|oberarmkopf", re.I)),
]


def hoervarianten(t, alles=""):
    """„Schenant 2“ → „Genant 2“ – nur in eindeutigem Zusammenhang („so genannt“, „Niere“ bleiben)."""
    for rx, neu, kontext in _HOER:
        if kontext is None or kontext.search(t) or (neu == "Neer" and kontext.search(alles)):
            t = re.sub(r"(?<![\wäöüß])(?<!oben )(?<!wie )(?<!so )" + rx + _R, neu, t, flags=re.I)
    return t


def _ohne_rx():
    alle = "|".join(sorted(_namen().values(), key=len, reverse=True))
    return re.compile(r"[\s,]*" + _L + r"ohne\s+(?:angabe\s+(?:der|von)\s+|(?:die\s+)?(?:klassifikation|einteilung)\s+nach\s+)?"
                      r"(?P<n>" + alle + r"|klassifikation(?:en)?|einteilung)" + _R +
                      r"(?:[\s-]*(?:klassifikation|einteilung|grad|stadium|typ))?(?!\s*(?:[\d]|i{1,3}\b|iv\b|[a-c]\b|-?prothese|-?fraktur))", re.I)


def vorbereiten(ereignisse):
    """→ (Ereignisse ohne Klicks/„ohne Genant“, Hörvarianten ersetzt; Lauf)."""
    lauf, out = Lauf(), []
    alles = " ".join(str((e or {}).get("text") or "") for e in ereignisse or [])
    rx = _ohne_rx()
    proz = re.search(r"%|prozent", alles, re.I)
    for ev in ereignisse or []:
        if (ev or {}).get("art") == "klass":
            lauf.klass.append(ev)
            continue
        t = alt = str((ev or {}).get("text") or "")
        t = hoervarianten(t, alles)

        def weg(m):
            n = m.group("n")
            treffer = [k for k, r in _namen().items() if re.fullmatch(r, n, re.I)]
            lauf.ohne.update(treffer or ["alle"])
            return ""
        t = rx.sub(weg, t)
        # „Genant 2 L1 und Genant 3 L3“ = zwei Sätze
        t = re.sub(r"(?:,|\s+und|\s+sowie)\s+(?=Genant\s+(?:Grad\s*)?[1-3]\s+(?:LWK|BWK|L|Th)\s?\d)", ". ", t)
        # „Genant 3 L1 und L3“ = derselbe Grad für beide; „Weber C. Distanz …“: „C.“ ist hier das Satzende, keine Abkürzung
        t = re.sub(r"(?P<g>Genant\s+(?:Grad\s*)?(?:[1-3]|I{1,3}))\s+(?P<a>(?:LWK|BWK|L|Th)\s?\d{1,2})\s+und\s+(?P<b>(?:LWK|BWK|L|Th)?\s?\d{1,2})(?!\d)",
                   lambda m: f"{m['g']} {m['a']}. {m['g']} " + (m["b"] if re.match(r"\s*[A-Za-z]", m["b"]) else re.match(r"[A-Za-z]+", m["a"]).group(0) + " " + m["b"].strip()), t, flags=re.I)
        t = re.sub(r"(^|[.!?]\s+)Weber\s*-?\s*([ABC])\.\s+(?=[A-ZÄÖÜ])", r"\1Weber \2 Fraktur. ", t)
        t = re.sub(r"(?<=[\wäöüß])\s+Weber\s*-?\s*([ABC])\.\s+(?=[A-ZÄÖÜ])", r" (Weber \1). ", t)
        t = re.sub(r"(^|[.!?]\s+)((?:Neer\s+)?[1-4][\s-]*Part)[\s-]*Fraktur(?=\s*(?:\.|$))", r"\1\2", t, flags=re.I)
        if proz:                                     # „Genant“ ohne Grad, Prozent diktiert → der Grad kommt aus den Prozent
            t = re.sub(r"[\s,]*" + _L + r"(?:nach\s+)?Genant" + _R + r"(?:[\s-]*Klassifikation)?(?!\s*(?:grad|typ|\d|i{1,3}\b|eins|zwei|drei))", "", t, flags=re.I)
        if t != alt:
            t = re.sub(r"\s+([.,])", r"\1", re.sub(r"^[\s.,]+", "", re.sub(r"([.,])\s*(?=[.,])", "", t))).strip()
            if not re.search(r"[\wäöüß]", t):
                if ev.get("art", "diktat") == "ersetzen":
                    out.append(ev)
                continue
            ev = dict(ev, text=t)
        out.append(ev)
    return out, lauf


# ───────────────────────────── Textbausteine ─────────────────────────────
_NEG_ENDE = r"(?=,|;|\.|\bmit\b|\baber\b|\bbei\b|$)"
_FREI = re.compile(r"(?<![\wäöüß])(?:intakt\w*|unauffällig\w*|frei(?!e[rns]?\s+(?:gelenk|gastro|apo))|erhalten\w*|regelrecht\w*|unversehrt\w*|"
                   r"(?:un|nicht\s+)(?:betroffen|beteiligt)\w*|normal\w*)(?![\wäöüß])", re.I)


def rein(s):
    """Kleinschreibung, einheitliche Einheiten, Verneintes raus; „nicht disloziert“ → „undisloziert“."""
    t = " " + " ".join((s or "").lower().split()).rstrip(".") + " "
    t = re.sub(r"(?:%|\s?prozent)(?:-?\s?ige[rnsm]?)?" + _R, " % ", t)
    t = re.sub(r"(?<![\wäöüß])(" + "|".join(sorted(_ZEHNER, key=len, reverse=True)) + r")(?=\s*%)", lambda m: str(_ZEHNER[m.group(1)]), t)
    t = re.sub(r"(?<=\d)\s*(?:millimeter|mm)" + _R, " mm", t)
    t = re.sub(r"(?<=\d)\s*(?:zentimeter|cm)" + _R, " cm", t)
    t = re.sub(r"(?:nicht|kein\w*|ohne)\s+(?:wesentlich|nennenswert|relevant)\w*\s+(?:disloziert\w*|dislokation|verschoben\w*)", " ", t)
    t = re.sub(r"(?:nicht|un)\s*-?\s*(?:disloziert|verschoben)\w*|(?:ohne|kein\w*)\s+dislokation\w*|dislokationsfrei\w*", "undisloziert", t)
    t = re.sub(r"(?<![\wäöüß])(?:kein\w*|ohne|nicht)(?![\wäöüß]).*?" + _NEG_ENDE, " ", t)
    teile = re.split(r"(,|;|\bund\b|\bmit\b|\bbei\b|\bsowie\b)", t)
    for i in range(0, len(teile), 2):
        if _FREI.search(teile[i]):
            teile[i] = " "
            j = i - 2
            if j >= 0 and teile[i - 1] == "und" and len(teile[j].split()) <= 3 and not re.search(r"\d|fraktur|disloz", teile[j]):
                teile[j] = " "
    return re.sub(r"\s+", " ", "".join(teile)).strip()


_ZAHL = r"\d+(?:[.,]\d+)?"


def _f(x):
    return float(x.replace(",", "."))


def werte(t, einheit="%"):
    """„über 40 %“, „30–40 %“, „knapp 25 %“ → [(von, bis, Anfang, „auf“?)]"""
    out = []
    for m in re.finditer(r"(?P<v>(?:auf|um|von|bis\s+zu|bis|über|mehr\s+als|unter|weniger\s+als|knapp|gut|mindestens|etwa|ca\.?|circa|rund|zirka|maximal|"
                         r"höchstens)\s+(?:(?:etwa|ca\.?|über|mehr\s+als|unter|knapp|gut|rund)\s+)?)?"
                         rf"(?P<a>{_ZAHL})\s*(?:(?:{re.escape(einheit)}\s*)?(?:-|–|bis(?:\s+zu)?)\s*(?P<b>{_ZAHL})\s*)?{re.escape(einheit)}", t):
        a, v = _f(m["a"]), (m["v"] or "")
        lo, hi = a, _f(m["b"]) if m["b"] else a
        if re.search(r"über|mehr", v):
            lo, hi = hi + _EPS, 1e6
        elif re.search(r"mindestens", v):
            hi = 1e6
        elif re.search(r"unter|weniger", v):
            lo, hi = 0.5, a - _EPS
        elif re.search(r"bis|maximal|höchstens", v) and not m["b"]:
            lo = 0.5
        elif "knapp" in v:
            lo, hi = a - 5, a - _EPS
        elif re.search(r"\bgut", v):
            lo, hi = a + _EPS, a + 5
        out.append((lo, hi, m.start(), bool(re.match(r"auf\b", v))))
    return out


def grad_von(iv, grenzen, auf_ueber=True):
    """Intervall → Grad-Nummer (1 …) oder None, wenn beide Enden nicht denselben Grad geben. grenzen = obere Grenzen."""
    def g(x):
        for i, o in enumerate(grenzen):
            if x <= o:
                return i
        return len(grenzen)
    a, b = g(iv[0]), g(iv[1])
    return a if a == b else None


_WK = re.compile(r"(?<![\wäöüß/])(?:(?P<n1>\d{1,2})\.\s*(?P<w1>lwk|bwk|hwk|lendenwirbel\w*|brustwirbel\w*|halswirbel\w*)|"
                 r"(?P<w2>lwk|bwk|hwk|lw|bw|hw|th|l|d|c|lendenwirbelkörper|brustwirbelkörper|halswirbelkörper)\s?(?P<n2>\d{1,2}))"
                 r"(?P<mehr>(?:\s*(?:,|und|sowie)\s*\d{1,2}(?!\s*(?:%|prozent|mm|cm|[.,]\d|\.\s*[lbh]wk|\d)))*)(?![\wäöüß])", re.I)


def wirbel(t):
    """→ [("LWK 1", Endposition)]; „LWK 1 und 3“ = zwei. Segmente „L4/L5“ sind keine Wirbel."""
    out = []
    for m in _WK.finditer(t):
        if re.match(r"\s*(?:/|-\s*(?:l|s|th|c)?\s?\d|–|bis\b)", t[m.end():], re.I) or re.search(r"(?:/|-|–|bis)\s*$", t[:m.start()], re.I):
            out.append((None, m.end()))
            continue
        w = (m["w1"] or m["w2"]).lower()
        reg = "LWK" if w.startswith("l") else "HWK" if w[0] in "hc" else "BWK"
        out.append((f"{reg} {int(m['n1'] or m['n2'])}", m.end() - len(m["mehr"])))
        for z in re.finditer(r"\d{1,2}", m["mehr"]):
            out.append((f"{reg} {int(z.group(0))}", m.end() - len(m["mehr"]) + z.end()))
    return out


def _anhang(zeile, form, wk=None):
    """„Fraktur des Femurhalses.“ + Garden III → „Fraktur des Femurhalses (Garden III).“"""
    z = zeile.rstrip()
    if wk:
        pos = [e for w, e in wirbel(z) if w == wk]
        if pos and len({w for w, _e in wirbel(z)}) > 1:
            return z[:pos[0]] + f" ({form})" + z[pos[0]:]
    return z.rstrip(".") + f" ({form})."


def seite_von(t):
    s = set(re.findall(_L + r"(rechts|links|beidseits|beidseitig)" + _R, re.sub(_L + r"(recht|link)(?:e[rnsm]?|sseitig\w*)" + _R, r"\1s", (t or "").lower())
                       .replace("beidseitige", "beidseitig").replace("bds.", "beidseits")))
    s = {re.sub("beidseitig", "beidseits", x) for x in s}
    return "beidseits" if "beidseits" in s or len(s) == 2 else next(iter(s), "")


def _seite_erg(dikt_satz, titel):
    s = seite_von(dikt_satz)
    return " " + s if s and seite_von(titel) != s else ""


# ───────────────────────────── Abschnitt: diktierte Sätze ─────────────────────────────
def _norm(s):
    return re.sub(r"[^\wäöüß%]+", " ", (s or "").lower().replace("prozent", "%")).strip()


def _block(s):
    s = re.sub(r"fragment\s+bzw\.?\s+defekt", "fragment", s or "", flags=re.I)       # eigener Bibliothekssatz (OCD), keine Unsicherheit
    return bool(_BLOCK.search(re.sub(r"(?:im\s+)?vergleich\w*\s+(?:zur|mit\s+der)\s+(?:gegen|anderen)\s?seite", "", s, flags=re.I)))


@dataclass
class Satz:
    roh: str
    rein: str
    block: bool
    alt: bool
    dikt: bool


@dataclass
class Abschnitt:
    nr: int
    titel: str
    befund: list
    ergebnis: list
    saetze: list
    dikt: str = ""           # das ganze Diktat (Trauma, „Tossy“ …)
    dikt_saetze: list = field(default_factory=list)
    alter: object = None

    @property
    def alles(self):
        return " . ".join(s.rein for s in self.saetze if not s.block)


@dataclass
class Fund:
    """Ein erkannter Grad. auto = darf ohne Klick ins Ergebnis."""
    id: str
    name: str
    form: str                 # „Genant Grad 2“
    grund: str
    zeile: str = ""           # Muster des Ergebnis-Punkts
    nie_zeile: str = ""
    auto: bool = False
    wk: str = ""
    satz: str = ""            # Befundsatz, der den Grad trägt
    gruppe: str = ""
    befund: str = ""          # nur seltene Diagnosen / Weber-C-Distanz: Beschreibungssatz
    ergebnis: str = ""        # nur seltene Diagnosen: ganzer Ergebnis-Punkt
    weg: tuple = ()
    ausloeser: str = ""
    ersetzt: str = ""         # Muster automatischer Sätze, die der Vorschlag ersetzt
    neue_zeile: str = ""      # Einteilung ohne passenden Punkt: neuer Ergebnis-Punkt


def _diktiert(satz, dikt_n, dikt_st):
    """Steht der Befundsatz so (oder als KI-Wortlaut mit denselben Zahlen) im Diktat dieses Laufs?"""
    n = _norm(satz)
    if not n:
        return False
    if any(d and (n in d or (len(d) > 8 and d in n)) for d in dikt_n):
        return True
    alles = " ".join(dikt_n)
    if any(z not in re.findall(r"\d+", alles) for z in re.findall(r"\d+", n)):
        return False
    st = sb._staemme(satz)
    return bool(st) and len([x for x in st if x in alles]) * 10 >= 6 * len(st)


# ───────────────────────────── A: feste Regeln ─────────────────────────────
_FRAKT = re.compile(r"fraktur|(?:deck|grund|abschluss)platten-?\s?impression|gebrochen|sinter|kompress|keilwirbel|einbruch|eingebrochen", re.I)
_HOEHE = re.compile(r"höhen|sinter|kompr|gemindert|reduzier|abgeflacht|höhe\b", re.I)
_GEN_NIE = re.compile(r"berstung|chance|spaltbruch|spaltfraktur|patholog|metast|tumor|osteolys|scheuermann|schmorl|filia", re.I)
_GEN_GRUND = {1: "20–25 % Höhenminderung", 2: "26–40 % Höhenminderung", 3: "über 40 % Höhenminderung"}
_GEN_ZEILE_RX = r"fraktur|platten-?\s?impression|gebrochen|sinter|kompress|keilwirbel|höhenminder|einbruch"
_WS = re.compile(r"wirbel|\bhws|\bbws|\blws|thorax|rippen", re.I)


def _genant(a):
    if not _WS.search(a.titel):
        return []
    if _TRAUMA.search(_TRAUMA_KEIN.sub(" ", a.dikt)) or any(_GEN_NIE.search(s.rein) for s in a.saetze) or _GEN_NIE.search(a.dikt):
        return []
    frakt, grade, offen, tr = [], {}, [], {}
    selbst = {_nr(m["t"] or m["u"]) for x in a.dikt_saetze if not _block(x) for m in re.finditer(_GEN_TYP, x, re.I)}
    for s in a.saetze:
        t = s.rein
        if s.block or re.search(r"listhes", t):
            continue
        ws = wirbel(t)
        disk = re.search(r"bandscheib|zwischenwirbel|segment|intervertebral|diskus|disc", t)
        if any(w is None for w, _e in ws) or disk:
            continue
        namen = list(dict.fromkeys(w for w, _e in ws))
        if _FRAKT.search(t):
            frakt += [w for w in namen if w not in frakt]
        ps, pos = [], 0
        for teil in re.split(r"([,;.])", t):
            if _HOEHE.search(teil) and not re.search(r"spinalkanal|einengung|hinterkante|dorsal|eingeengt|stenose", teil):
                ps += [(p, pos + p[2]) for p in werte(teil) if not p[3]]
            pos += len(teil)
        if not ps:
            continue
        if len(ps) == 1:
            if len(namen) <= 1 or re.search(r"\bjeweils\b|\bje\b|\bbeide\w*\b", t):
                offen.append((namen, ps[0][0], s, t))
            continue
        folge = sorted([(e, "w", w) for w, e in ws] + [(e, "p", p) for p, e in ps], key=lambda x: x[0])
        art = "".join(x[1] for x in folge)
        if re.fullmatch(r"(?:wp)+", art) or re.fullmatch(r"(?:pw)+", art):
            for i in range(0, len(folge), 2):
                x, y = (folge[i], folge[i + 1]) if folge[i][1] == "w" else (folge[i + 1], folge[i])
                offen.append(([x[2]], y[2], s, t))
    if selbst:                                                   # der Arzt sagt den Grad selbst: nur an die Diagnose schreiben
        if len(selbst) == 1 and len(set(frakt)) == 1 and not any(re.search(r"\(Genant", z, re.I) for z in a.ergebnis):
            s0 = next(s for s in a.saetze if _FRAKT.search(s.rein) and not s.block)
            return [Fund("genant", "Genant", f"Genant Grad {next(iter(selbst))}", "diktiert", zeile=_GEN_ZEILE_RX, nie_zeile=r"^genant|bandscheib", auto=s0.dikt,
                         wk=frakt[0], satz=s0.roh)]
        return []
    for namen, p, s, t in offen:
        ziel = namen or (frakt if len(frakt) == 1 else [])
        for w in ziel:
            grade.setdefault(w, set()).add(grad_von(p, (19.999, 25.5, 40)))
            tr[w] = s
    out = []
    for w, gs in grade.items():
        g = next(iter(gs)) if len(gs) == 1 else None
        if not g:
            continue
        n = int(w.split()[1])
        bereich = (w[0] == "B" and 4 <= n <= 12) or (w[0] == "L" and 1 <= n <= 4)
        out.append(Fund("genant", "Genant", f"Genant Grad {g}", _GEN_GRUND[g] + (f", {w}" if len(grade) > 1 or not bereich else ""),
                        zeile=_GEN_ZEILE_RX, nie_zeile="genant|bandscheib|zwischenwirbel",
                        auto=bereich and w in frakt and tr[w].dikt, wk=w, satz=tr[w].roh))
    return out


_LIST = r"(?:antero|ventro)listhes\w*|ventralgleiten|ventralverschiebung|spondylolisthes\w*|\blisthes\w*"


def _segment(t):
    m = re.search(r"(?<![\wäöüß])(c|th|l|hwk|bwk|lwk|hw|bw|lw)\s?(\d{1,2})(?:\s*(?:/|-|–|gegenüber|gegen|versus|vs\.?|zu|auf|über|und)\s*(?:dem\s+)?(?:c|th|l|s|hwk|bwk|lwk|swk|hw|bw|lw|sw)?\s?(\d{1,2}))?", t)
    if not m:
        return None
    r = m.group(1)[0]
    return ("L" if r == "l" else "C" if r in "ch" else "T") + m.group(2)


# Mittlere sagittale Tiefe der Deckplatte des unteren Wirbels in mm, Frauen/Männer (CT, 150 Erwachsene, PMC7886465, Tabelle 2, uEPL)
_TIEFE = {"L2": (30.47, 34.46), "L3": (32.44, 35.92), "L4": (32.93, 36.26), "L5": (33.17, 36.57), "S1": (30.83, 33.27)}


def _meyerding_mm(mm, seg, geschlecht):
    """Millimeter → Grad 0…4 über die mittlere Tiefe des UNTEREN Wirbels (Georg 27.12.2026 19:49); ohne Geschlecht das Mittel beider.
    Ohne Höhe nur, wenn alle Wirbel denselben Grad ergeben, sonst None."""
    unten = {"L1": "L2", "L2": "L3", "L3": "L4", "L4": "L5", "L5": "S1", "L6": "S1"}.get(seg)
    if seg and not unten:
        return None
    g = str(geschlecht or "").strip().lower()[:1]
    tiefe = lambda x: x[0] if g in ("w", "f") else x[1] if g == "m" else sum(x) / 2  # noqa: E731
    gs = {grad_von((p, p), (25.5, 50, 75, 100)) for p in (mm / tiefe(_TIEFE[u]) * 100 for u in ([unten] if unten else _TIEFE))}
    return gs.pop() if len(gs) == 1 else None


def _meyerding(a):
    if not _WS.search(a.titel) and not re.search(r"becken|sakr|kreuz", a.titel, re.I):
        return []
    fund, nur_mm = {}, []
    for s in a.saetze:
        t = s.rein
        if s.block:
            continue
        ist = re.findall(_LIST, t)
        if re.search(r"retrolisthes|dorsalgleiten|retroposition", t):
            continue
        funk = re.search(r"anteflexion|retroflexion|inklination|reklination|aggravation|funktionsaufnahme", t)
        if not ist:
            if funk:
                nur_mm.append((t, s))
            continue
        if len(ist) > 1:
            continue
        seg = _segment(t) or ""
        x = fund.setdefault(seg, {"proz": set(), "mm": [], "satz": s, "ger": False, "dikt": True, "mm_dikt": False})
        x["ger"] = x["ger"] or bool(re.search(r"antero|ventro|ventral", ist[0]))
        x["dikt"] = x["dikt"] and s.dikt
        x["proz"] |= {grad_von(p, (25.5, 50, 75, 100)) for p in werte(t)}
        mm = [w[1] if w[1] < 1e5 else w[0] + 1 for w in werte(t, "mm")] + [w[1] * 10 for w in werte(t, "cm") if w[1] < 1e5]
        if s.dikt:                                               # Maße zählen nur aus dem Diktat, nicht aus Sätzen der KI
            x["mm"] += mm
            x["mm_dikt"] = x["mm_dikt"] or bool(mm)
    if len(fund) == 1:
        x = next(iter(fund.values()))
        for t, s in nur_mm:
            if _segment(t) in (None, next(iter(fund))):
                x["mm"] += [w[1] if w[1] < 1e5 else w[0] + 1 for w in werte(t, "mm")]
    out = []
    kopf = dict(zeile=r"listhes|ventralgleiten|ventralverschiebung", nie_zeile=r"meyerding|retrolisthes|\bgrad\s*(?:[1-5]|[iv]+)\b")
    for seg, x in fund.items():
        wk = seg.replace("L", "LWK ").replace("T", "BWK ").replace("C", "HWK ") if len(fund) > 1 and seg else ""
        if x["proz"]:
            g = next(iter(x["proz"])) if len(x["proz"]) == 1 else None
            if g is not None:
                r = ["I", "II", "III", "IV", "V"][g]
                out.append(Fund("meyerding", "Meyerding", f"Meyerding Grad {r}", ["bis 25 %", "26–50 %", "51–75 %", "76–100 %", "über 100 %"][g]
                                + " Versatz", auto=x["ger"] and x["dikt"], wk=wk, satz=x["satz"].roh, **kopf))
            continue
        mm = max(x["mm"], default=0)
        lws = seg[:1] == "L" or (not seg and re.search(r"lendenwirbel|\blws", a.titel, re.I))
        if not mm or not lws or not isinstance(a.alter, (int, float)) or a.alter < 18 or not (x["ger"] and (x["dikt"] or x["mm_dikt"])):
            continue                                             # Kinder, unbekanntes Alter, Richtung nicht gesagt: kein Grad, auch kein Vorschlag
        g = _meyerding_mm(mm, seg, GESCHLECHT.get())
        if g is not None:
            out.append(Fund("meyerding", "Meyerding", f"Meyerding Grad {['I', 'II', 'III', 'IV', 'V'][g]}", f"{mm:g} mm".replace(".", ",") + " Versatz",
                            auto=True, wk=wk, satz=x["satz"].roh, **kopf))
    return out


_WEB_LAGE = (("A", r"(?:unterhalb|distal|kaudal)\s+(?:von\s+)?(?:der\s+)?{o}|infrasyndesmal", "unterhalb der Syndesmose"),
             ("B", r"(?:auf|in)\s+(?:der\s+)?höhe\s+(?:von\s+)?(?:der\s+|des\s+)?{o}|in\s+syndesmosenhöhe|transsyndesmal", "auf Höhe der Syndesmose"),
             ("C", r"(?:oberhalb|proximal|kranial)\s+(?:von\s+)?(?:der\s+)?{o}|suprasyndesmal", "oberhalb der Syndesmose"))
_WEB_C_SATZ = "Die tibiofibulare Distanz ist erweitert wie bei Syndesmosenruptur."
_FIB = r"fibula|außenknöchel|aussenknöchel|lateral\w*\s+malleol|malleolus\s+lateralis"
_WEB_WEG = (r"malleolengabel", r"sprunggelenks?gabel", r"syndesmose", r"tibiofibular")


def _weber(a):
    if not re.search(r"sprunggelenk|unterschenkel|\bosg|knöchel", a.titel, re.I) or re.search(r"maisonneuve", a.dikt, re.I):
        return []
    sicher, vor, tr = set(), set(), None
    for s in a.saetze:
        t = s.rein
        if s.block or not re.search(_FIB, t) or not re.search(r"fraktur|gebrochen", t):
            continue
        for g, rx, txt in _WEB_LAGE:
            if re.search(rx.format(o=r"syndesmose\w*"), t):
                sicher.add((g, txt))
                tr = s
            elif re.search(rx.format(o=r"(?:(?:des|dem|vom)\s+)?(?:oberen\s+)?(?:sprung)?gelenks?spalt\w*"), t):
                vor.add((g, txt.replace("der Syndesmose", "des Sprunggelenkspalts")))
                tr = tr or s
    alle = sicher or vor
    if len({g for g, _t in alle}) != 1:
        return []
    g, txt = next(iter(alle))
    f = Fund("weber", "Weber", f"Weber {g}", f"Fibulafraktur {txt}", zeile=_FIB + "|malleol|sprunggelenk\\w*fraktur", nie_zeile="weber",
             auto=bool(sicher) and tr.dikt, satz=tr.roh)
    out = [f]
    if g == "C" and not _distanz_diktiert(a.dikt):
        out.append(Fund("weber-distanz", "Weber", "", "zu Weber C: Syndesmosenruptur", befund=_WEB_C_SATZ, weg=_WEB_WEG, satz=tr.roh, gruppe="weber-distanz"))
    return out


def _distanz_diktiert(dikt):
    """Sagt der Arzt selbst etwas zu Distanz, Syndesmose oder Gabel? (die Höhenangabe der Fraktur zählt nicht)"""
    t = dikt.lower()
    for _g, rx, _t in _WEB_LAGE:
        t = re.sub(rx.format(o=r"syndesmose\w*"), " ", t)
    return bool(re.search(r"tibiofibular|syndesmos|gabel|distanz", t))


def _salter(a):
    meta_rx, epi_rx, fug_rx = r"meta(?:phys|-)", r"epi(?:phys|-)", r"(?:epiphysen|wachstums)-?\s?fuge\w*|(?<![\wäöüß])fuge\w*|(?<![\wäöüß])physe\b"
    out = []
    for s in a.saetze:
        t = s.rein
        if s.block or not re.search(r"fraktur|gebrochen", t) or not re.search(fug_rx, t) or re.search(r"capitis|femurkopf|epiphys\w*lys|\biliosakral|symphys", t):
            continue
        rest = re.sub(fug_rx, " ", t)
        m, e = re.search(meta_rx, rest), re.search(epi_rx, rest)
        g = "IV" if m and e else "II" if m else "III" if e else "I"
        nah = re.search(r"bis\s+(?:an|zur|knapp|nahe)|angrenzend|nahe|benachbart", t)
        auto = (g != "I" or bool(re.search(r"\bnur\b|ausschließlich|isoliert|lediglich", t))) and not nah
        grund = {"I": "nur Wachstumsfuge", "II": "Wachstumsfuge und Metaphyse", "III": "Wachstumsfuge und Epiphyse",
                 "IV": "Wachstumsfuge, Metaphyse und Epiphyse"}[g]
        out.append(Fund("salter-harris", "Salter-Harris", f"Salter-Harris {g}", grund, zeile=r"fraktur|gebrochen", nie_zeile=r"salter|aitken",
                        auto=auto and s.dikt, satz=s.roh))
    return out if len(out) == 1 else []


_CAST = (("III", r"knöchern\w*\s+(?:fusion|verschmelz|überbrück|verbind)|\bfusion\b|verschmolzen|verschmelzung|fusioniert"),
         ("II", r"gelenkbildung|gelenkig|neoarthros|neartros|nearthros|pseudogelenk|pseudarthros|artikul"),
         ("I", r"verbreiter|vergrößer|hyperplas|megatransvers"))


def _castellvi(a):
    if not re.search(r"wirbel|\blws|becken|sakr|kreuz|hüft", a.titel, re.I):
        return []
    je, tr, ohne_mass, dikt = {}, None, False, True
    for s in a.saetze:
        t = s.rein
        if s.block or not re.search(r"querfort|übergangswirbel|sakralisation|proc\w*\s+transv", t) or re.search(r"fraktur|spondylodese", t):
            continue
        teile = [t]
        if len({g for g, rx in _CAST[:2] if re.search(rx, t)}) > 1:
            teile = re.split(r",|;|\bund\b|\bsowie\b", t)
        for x in teile:
            g = next((g for g, rx in _CAST if re.search(rx, x)), None)
            if g is None or (g != "I" and not re.search(r"sakrum|sacrum|kreuzbein|massa|sakral", t)):
                continue
            if g == "I":
                mm = [w for w in werte(t, "mm")] + [(w[0] * 10, w[1] * 10) for w in werte(t, "cm")]
                if not mm:
                    ohne_mass = True
                elif any(w[0] < 19 for w in mm):
                    continue
            sd = seite_von(x)
            if len(teile) > 1 and not sd:
                return []
            if g not in je.setdefault(sd, []):
                je[sd].append(g)
            tr = s
            dikt = dikt and s.dikt
    if not je or any(len(v) > 1 for v in je.values()):
        return []
    typen = {v[0] for v in je.values()}
    if typen == {"II", "III"} and set(je) == {"rechts", "links"}:
        g, bst = "IV", ""
    elif len(typen) == 1:
        g = next(iter(typen))
        bst = "b" if "beidseits" in je or {"rechts", "links"} <= set(je) else "a" if set(je) & {"rechts", "links"} else ""
    else:
        return []
    grund = {"I": "verbreiterter Querfortsatz" + ("" if ohne_mass else " ab 19 mm"), "II": "Gelenkbildung mit dem Sakrum",
             "III": "knöcherne Fusion mit dem Sakrum", "IV": "eine Seite Gelenkbildung, andere Seite Fusion"}[g]
    if g == "I" and ohne_mass:
        grund += ", wenn mindestens 19 mm"
    return [Fund("castellvi", "Castellvi", f"Castellvi {g}{bst}", grund, zeile=r"querfort|übergangswirbel|assimilation|sakralis|lumbalis|gelenkbildung|neoarthros|fusion",
                 nie_zeile="castellvi", auto=dikt and not (g == "I" and ohne_mass), satz=tr.roh)]


_NEER_SEG = (("Kopf", r"(?:humerus|oberarm)?-?kopf(?:fragment|segment|kalotte|anteil)?\w*(?!-?\s*(?:hals|fraktur))"), ("Tuberculum majus", r"tuberc?k?ulum\s+maj\w*"),
             ("Tuberculum minus", r"tuberc?k?ulum\s+min\w*"), ("Schaft", r"(?:humerus)?schaft\w*"))
_NEER_ORT = r"proximal\w*\s+humerus|humerus\w*\s+proximal|humeruskopf|oberarmkopf|subkapital\w*|tuberc?k?ulum\s+(?:maj|min)|collum\s+chirurgicum|proximal\w*\s+oberarm"


def _neer(a):
    if not re.search(r"schulter|humerus|oberarm", a.titel, re.I):
        return []
    da = [s for s in a.saetze if not s.block]
    alles = " . ".join(s.rein for s in da)
    fr = [s for s in da if re.search(r"fraktur|gebrochen", s.rein) and re.search(_NEER_ORT, s.rein)]
    if not fr or re.search(r"luxation|luxiert|humerusschaft\s*-?fraktur|distal\w*\s+humerus|prothese", alles):
        return []
    t = alles
    if not re.search(r"(?<!un)disloziert|dislokation|verschoben|versatz|abgewichen|abstand|(?:kipp|valgus|varus)[^.]*\d\s*(?:°|grad\b)", t):
        kipp = re.search(r"impakt|kipp|valgus|varus|einge?stauch|\d\s*(?:°|grad\b|mm|cm)", t)
        if "undisloziert" in t:
            return [Fund("neer", "Neer", "Neer 1-Part", "nicht disloziert", zeile=r"humerus|subkapital|tuberc?k?ulum|oberarmkopf", nie_zeile=r"\bneer\b",
                         auto=not kipp and all(s.dikt for s in fr), satz=fr[0].roh)]
        return []
    if re.search(r"undisloziert", t) and re.search(r"alle\s+(?:\w+\s+)?fragmente\s+undisl", t):
        return []                                             # widersprüchlich
    seg, unklar, unter, dikt = set(), False, False, True
    for s in da:
        for x in re.split(r",|;|\bund\b|\bsowie\b", s.rein):
            mm = [w for w in werte(x, "mm")] + [(w[0] * 10, w[1] * 10) for w in werte(x, "cm")]
            wi = werte(x, "°") + werte(x, "grad")
            if not (mm or wi) and not re.search(r"(?<!un)disloziert|dislokation|verschoben", x) or re.search(r"abstand|abduktion|rotation", x):
                continue
            namen = [n for n, rx in _NEER_SEG if re.search(rx, x)]
            dikt = dikt and s.dikt
            ja = any(w[0] > 10 for w in mm) or any(w[0] > 45 for w in wi)
            if (mm or wi) and not ja:
                unter = True
            if not ja or len(namen) != 1:
                unklar = True
            if ja or not (mm or wi):
                seg |= set(namen)
    if {"Kopf", "Schaft"} <= seg:
        seg.discard("Kopf")                                    # ein Bruchspalt, nicht zwei dislozierte Teile
        unklar = True
    if not seg and unter:
        return []
    n = min(len(seg), 3) + 1 if seg else 2
    grund = (f"{', '.join(sorted(seg))} disloziert" if seg else "disloziert") + (", wenn über 1 cm oder 45°" if unklar else " (über 1 cm oder 45°)")
    return [Fund("neer", "Neer", f"Neer {n}-Part", grund, zeile=r"humerus|subkapital|tuberc?k?ulum|oberarmkopf", nie_zeile=r"\bneer\b",
                 auto=bool(seg) and not unklar and not unter and dikt, satz=fr[0].roh)]


_AC = r"\bac-?\s*gelenk\w*|akromioklav|acromioclav|\bacg\b|schultereckgelenk"
_CC = r"[kc]ora[kc]o[kc]lavi[ck]ul\w*|\bcc-?\s*(?:abstand|distanz)"


def _rockwood(a):
    if not re.search(r"schulter|a[kc]romio|\bac[g-]|[kc]lavi[ck]ula", a.titel, re.I) or re.search(r"tossy", a.dikt, re.I):
        return []
    da = [s for s in a.saetze if not s.block and not re.search(r"fraktur", s.rein)]
    alles = " . ".join(s.rein for s in da)
    kopf = dict(zeile=_AC + r"|[kc]lavi[ck]ul|" + _CC, nie_zeile=r"rockwood|tossy|fraktur")
    sicher, vor, tr = [], [], None
    for s in da:
        t = s.rein
        if re.search(r"[kc]lavi[ck]ula", t) and re.search(r"disloziert|luxiert|luxation|verschoben|verlagert|dislokation", t):
            if re.search(r"nach\s+(?:dorsal|hinten)", t):
                sicher.append(("IV", "Klavikula nach dorsal disloziert"))
                tr = s
            if re.search(r"nach\s+(?:kaudal|unten)", t) and re.search(r"unter\w*\s+(?:(?:das|dem|den)\s+)?(?:a[kc]romion|[kc]ora[kc]oid|proc)", t):
                sicher.append(("VI", "Klavikula unter Akromion oder Korakoid disloziert"))
                tr = s
        schaft = re.search(r"schaftbreite", t)
        if schaft and re.search(_AC + r"|[kc]lavi[ck]ula", t):
            tr = tr or s
            if re.search(r"halbe|weniger\s+als\s+(?:eine|1)|unter\s+(?:einer|1)|½", t):
                vor.append(("II", "weniger als eine Schaftbreite"))
            else:
                vor += [("III", "um Schaftbreite, wenn Abstand bis 100 % größer"), ("V", "um Schaftbreite, wenn Abstand über 100 % größer")]
            continue
        if not re.search(_CC, t):
            continue
        for p in werte(t):
            lo, hi = (p[0] - 100, p[1] - 100) if p[3] else p[:2]
            g = grad_von((lo, hi), (0, 24.999, 100))
            tr = s
            if g == 1 and re.search(r"erweiter|subluxation|subluxiert|verbreitert", " . ".join(
                    re.sub(_CC, "", x) for x in alles.split(" . ") if re.search(_AC, x))):
                sicher.append(("II", "korakoklavikulärer Abstand unter 25 % größer, AC-Gelenk erweitert"))
            elif g in (2, 3):
                sicher.append(("III", "korakoklavikulärer Abstand 25–100 % größer") if g == 2 else ("V", "korakoklavikulärer Abstand über 100 % größer"))
            elif g is None:
                sicher += [("?", ""), ("??", "")]
        if not werte(t):
            mm = werte(t, "mm")
            m2 = re.search(rf"({_ZAHL})\s*mm.{{0,40}}?(?:gegenüber|gegenseite|zu|versus|links|rechts)\D{{0,25}}({_ZAHL})\s*mm", t)
            if m2 and _f(m2.group(2)) > 0:
                z = (_f(m2.group(1)) / _f(m2.group(2)) - 1) * 100
                tr = s
                if z > 0:
                    g = "II" if z < 25 else "III" if z <= 100 else "V"
                    vor.append((g, f"korakoklavikulärer Abstand etwa {round(z)} % größer als an der Gegenseite"))
            elif len(mm) == 1 and mm[0][0] > 13:
                gs = sorted({"II" if x < 25 else "III" if x <= 100 else "V" for x in ((mm[0][0] / n - 1) * 100 for n in (13, 11))},
                            key=["II", "III", "V"].index)
                tr = s
                vor += [(g, f"korakoklavikulärer Abstand {mm[0][0]:g} mm, aus dem Normalwert geschätzt") for g in gs]
    alle = sicher or vor
    gs = list(dict.fromkeys(g for g, _x in alle))
    if not alle or (sicher and len(gs) > 1) or len(gs) > 2:
        return []
    return [Fund("rockwood", "Rockwood", f"Rockwood {g}", next(x for y, x in alle if y == g), auto=bool(sicher) and tr.dikt, satz=tr.roh, **kopf)
            for g in gs]


_AUTO = (_genant, _meyerding, _weber, _salter, _castellvi, _neer, _rockwood)


# ───────────────────────────── Umgekehrt: Typ → Beschreibung (für satz_bibliothek.klassifikation) ─────────────────────────────
_FUELL = re.compile(r"(?<![\wäöüß])(?:der|die|das|des|dem|den|von|vom|am|an|im|in|nach|bei|mit|eine[rsmn]?|ein|grad|typ|stadium|klassifikation|"
                    r"rechts|links|beidseits|beidseitig|rechtsseitig|linksseitig|part|parts|teile|teil|und|sowie|entsprechend|entspricht|gemäß|"
                    r"körper)(?![\wäöüß])|[\s.,;:()/-]", re.I)


def _nr(x):
    x = x.lower()
    return int(x) if x.isdigit() else _WORT.get(x) or _ROEM.get(x)


def _rest(s, *rxs):
    for rx in rxs:
        s = re.sub(rx, " ", s, flags=re.I)
    return _FUELL.sub("", s)


_GEN_TYP = r"(?<![\wäöüß])Genant[\s,-]*(?:Klassifikation\s*)?(?:Grad\s*|Typ\s*)?(?P<t>[1-3]|I{1,3}|eins|zwei|drei)(?![\wäöüß%])|Grad\s*(?P<u>[1-3]|I{1,3})\s+nach\s+Genant" + _R
_GEN_NOMEN = r"(?:(?:frische|osteoporotische|osteoporosebedingte|nicht\s+mehr\s+frische)\s+)?(?:(?:wirbelkörper|kompressions|sinterungs|deckplatten|keil|impressions|osteoporotische\s+|wirbel)-?\s?)*(?:fraktur|sinterung|keilwirbel|höhenminderung|höhenreduktion)" + _R
_GEN_PROZ = {1: "um etwa 20–25 %", 2: "um etwa 26–40 %", 3: "um mehr als 40 %"}


def _seite_wort(s):
    x = seite_von(s)
    return " " + x if x else ""


def typ_beschreibung(s, titel, andere=()):
    """Diktierter Typ ohne eigene Beschreibung → wie satz_bibliothek.klassifikation. Alles, was nicht restlos verstanden wird → None."""
    ti = titel or ""
    for f in (_t_genant, _t_meyerding, _t_castellvi, _t_neer, _t_rockwood):
        k = f(s, ti, [x for x in andere or () if x and " ".join(x.split()).rstrip(". ") != s])
        if k:
            return dict({"zusatz": ""}, **k)
    return None


def _t_genant(s, titel, andere):
    m = re.search(_GEN_TYP, s, re.I)
    ws = wirbel(s)
    if not m or not _WS.search(titel) or len(ws) != 1 or not ws[0][0] or re.search(r"%|prozent", s, re.I):
        return None
    w = ws[0][0]
    n = re.search(_L + "(" + _GEN_NOMEN + ")", s, re.I)
    if _rest(s, _GEN_TYP, _GEN_NOMEN, _WK.pattern):
        return None
    if any(_HOEHE.search(x) and werte(rein(x)) and (not wirbel(x) or w in [y for y, _e in wirbel(x)]) for x in andere):
        return None                                              # der Arzt beschreibt die Höhe selbst
    g = _nr(m["t"] or m["u"])
    nomen = n.group(1) if n else "Fraktur"
    return {"id": "genant", "befund": f"Höhenminderung des {w} {_GEN_PROZ[g]}.", "ergebnis": f"{nomen[:1].upper() + nomen[1:]} des {w} (Genant Grad {g}).",
            "weg": [r"nach\s+anzahl,?\s+form", r"mineralgehalt", r"randkonturen", r"bogenwurzel"]}   # wie bei „Fraktur des LWK 1“


_MEY_TYP = r"Meyerding[\s,-]*(?:Klassifikation\s*)?(?:Grad\s*|Typ\s*)?(?P<t>IV|V|I{1,3}|[1-5]|eins|zwei|drei|vier|fünf)" + _R + r"|Grad\s*(?P<u>IV|V|I{1,3}|[1-5])\s+nach\s+Meyerding" + _R
_MEY_ORT = r"(?<![\wäöüß])(?:(?:LWK|BWK|HWK|L|Th|C)\s?\d{1,2})(?:\s*(?:/|-)\s*(?:LWK|BWK|HWK|SWK|L|Th|C|S)?\s?\d{1,2})?(?![\wäöüß])"
_MEY_DIAG = r"(?:degenerative\s+)?(?:antero|ventro|spondylo)listhes(?:e|is)"
_MEY_TXT = {1: "um bis zu ein Viertel der Wirbelkörpertiefe", 2: "um mehr als ein Viertel bis zur Hälfte der Wirbelkörpertiefe",
            3: "um mehr als die Hälfte bis zu drei Viertel der Wirbelkörpertiefe", 4: "um mehr als drei Viertel der Wirbelkörpertiefe",
            5: "mit vollständigem Abgleiten des Wirbelkörpers"}


def _t_meyerding(s, titel, andere):
    """Was satz_bibliothek („Anterolisthese L4/L5 Meyerding 2“) nicht fasst: „Meyerding 2 L4“, nur ein Wirbel. Wortlaut wie dort."""
    m, o = re.search(_MEY_TYP, s, re.I), re.findall(_MEY_ORT, s, re.I)
    d = re.search(_MEY_DIAG, s, re.I)
    if not m or not _WS.search(titel) or len(o) != 1 or (d and "/" in o[0]) or _rest(s, _MEY_TYP, _MEY_ORT, _MEY_DIAG):
        return None
    if any(re.search(_LIST, x, re.I) for x in andere):
        return None
    g, kopf = _nr(m["t"] or m["u"]), f"{(d.group(0)[:1].upper() + d.group(0)[1:]) if d else 'Anterolisthese'} {o[0]}"
    return {"id": "meyerding", "befund": f"{kopf} {_MEY_TXT[g]}.", "ergebnis": f"{kopf} (Meyerding Grad {['', 'I', 'II', 'III', 'IV', 'V'][g]}).",
            "weg": []}


_CAST_TYP = r"Castellvi[\s,-]*(?:Typ\s*|Grad\s*|Klassifikation\s*)?(?P<t>IV|I{1,3}|[1-4]|eins|zwei|drei|vier)\s?(?P<b>[ab])?" + _R + r"|Typ\s*(?P<u>IV|I{1,3}|[1-4])\s?(?P<c>[ab])?\s+nach\s+Castellvi" + _R


def _t_castellvi(s, titel, andere):
    m = re.search(_CAST_TYP, s, re.I)
    if not m or not re.search(r"wirbel|\blws|becken|sakr|kreuz|hüft", titel, re.I):
        return None
    if _rest(s, _CAST_TYP, r"(?:lumbosakrale[rsn]?\s+)?(?:übergangswirbel|assimilationsstörung|übergangsanomalie)s?", r"(?:LWK|L)\s?[56](?:\s*/\s*S\s?1)?", r"lumbosakral\w*"):
        return None
    if any(re.search(r"querfort|gelenkbildung|neoarthros|fusion", x, re.I) for x in andere):
        return None
    g, b = _nr(m["t"] or m["u"]), (m["b"] or m["c"] or "").lower()
    if g == 4 and b:
        return None
    sd = seite_von(s)
    if (b == "a" and sd == "beidseits") or (b == "b" and sd in ("rechts", "links")):
        return None
    bs_ = " beidseits" if b == "b" or sd == "beidseits" else " " + sd if sd else " einseitig" if b == "a" else ""
    uw = "des lumbosakralen Übergangswirbels"
    bef = {1: f"Verbreiterter Querfortsatz {uw}{bs_} (mindestens 19 mm).",
           2: f"Gelenkbildung zwischen dem verbreiterten Querfortsatz {uw} und dem Sakrum{bs_}.",
           3: f"Knöcherne Fusion des verbreiterten Querfortsatzes {uw} mit dem Sakrum{bs_}.",
           4: f"Gelenkbildung zwischen dem verbreiterten Querfortsatz {uw} und dem Sakrum auf einer Seite, knöcherne Fusion auf der anderen Seite."}[g]
    r = ["", "I", "II", "III", "IV"][g]
    return {"id": "castellvi", "befund": bef, "ergebnis": f"Lumbosakraler Übergangswirbel{' ' + sd if sd and g != 4 else ''} (Castellvi {r}{b}).",
            "weg": list(_CAST_WEG)}


_NEER_TYP = r"Neer[\s,-]*(?:Typ\s*|Grad\s*|Klassifikation\s*)?(?P<t>[1-4]|eins|zwei|drei|vier)(?:[\s-]*(?:parts?|teile?))?" + _R + r"|(?P<u>[1-4]|eins|zwei|drei|vier|one|two|three|four)[\s-]*parts?(?:[\s-]*fraktur)?(?:\s+nach\s+Neer)?" + _R
_NEER_DIAG = r"(?:(?:proximale[rn]?|subkapitale[rn]?)\s+)?(?:humerus(?:kopf)?|oberarmkopf)-?\s?fraktur|fraktur\s+des\s+proximalen\s+humerus|fraktur\s+des\s+humeruskopfe?s|fraktur"
_NEER_TXT = {2: "mit einem dislozierten Segment", 3: "mit zwei dislozierten Segmenten", 4: "mit drei dislozierten Segmenten"}


def _t_neer(s, titel, andere):
    m = re.search(_NEER_TYP, s, re.I)
    if not m or not re.search(r"schulter|humerus|oberarm", titel, re.I) or _rest(s, _NEER_TYP, _NEER_DIAG):
        return None
    if any(re.search(_NEER_ORT + r"|disloz|fragment", x, re.I) for x in andere):
        return None
    x = (m["t"] or m["u"]).lower()
    g = {"one": 1, "two": 2, "three": 3, "four": 4}.get(x) or _nr(x)
    d = re.search(_L + "(" + _NEER_DIAG + ")", re.sub(_NEER_TYP, " ", s, flags=re.I), re.I)
    d = d.group(1) if d and d.group(1).lower() not in ("fraktur", "humerusfraktur") else "Proximale Humerusfraktur"
    se = _seite_erg(s, titel)
    return {"id": "neer", "befund": "Fraktur des proximalen Humerus" + (f"{se} {_NEER_TXT[g]}." if g > 1 else f"{se} ohne Dislokation."),
            "ergebnis": f"{d[:1].upper() + d[1:]}{_seite_wort(s)} (Neer {g}-Part).", "weg": [r"konturunterbrechung", r"kortikalen\s+randkonturen"]}


_ROCK_TYP = r"Rockwood[\s,-]*(?:Typ\s*|Grad\s*|Klassifikation\s*)?(?P<t>IV|VI|V|I{1,3}|[1-6]|eins|zwei|drei|vier|fünf|sechs)" + _R + r"|(?:Typ|Grad)\s*(?P<u>IV|VI|V|I{1,3}|[1-6])\s+nach\s+Rockwood" + _R
_ROCK_DIAG = r"(?:ac-?\s*gelenks?|akromioklavikular-?\s*gelenks?|schultereckgelenks?)-?\s?(?:verletzung|luxation|sprengung|subluxation|läsion|ruptur)|(?:verletzung|luxation|sprengung|läsion)\s+(?:im|des)\s+(?:ac-?\s*gelenke?s?|akromioklavikulargelenke?s?)"
_CCT = "korakoklavikulärer Abstand"
_ROCK_TXT = {2: f"Erweitertes AC-Gelenk{{s}}, {_CCT} um weniger als 25 % größer als an der Gegenseite.",
             3: f"Klavikula{{s}} nach kranial disloziert, {_CCT} um 25–100 % größer als an der Gegenseite.",
             4: "Klavikula{s} nach dorsal disloziert.",
             5: f"Klavikula{{s}} nach kranial disloziert, {_CCT} um mehr als 100 % größer als an der Gegenseite.",
             6: "Klavikula{s} nach kaudal unter das Akromion oder Korakoid disloziert."}


def _t_rockwood(s, titel, andere):
    m = re.search(_ROCK_TYP, s, re.I)
    if not m or not re.search(r"schulter|a[kc]romio|\bac[g-]|[kc]lavi[ck]ula", titel, re.I) or _rest(s, _ROCK_TYP, _ROCK_DIAG):
        return None
    g = _nr(m["t"] or m["u"])
    if g == 1 or any(re.search(_AC + "|" + _CC + r"|[kc]lavi[ck]ula", x, re.I) for x in andere):
        return None                                              # Typ I: im Röntgen unauffällig → wörtlich
    d = re.search(_L + "(" + _ROCK_DIAG + ")", s, re.I)
    d = d.group(1) if d else "AC-Gelenksverletzung"
    return {"id": "rockwood", "befund": _ROCK_TXT[g].format(s=_seite_erg(s, titel)),
            "ergebnis": f"{d[:1].upper() + d[1:]}{_seite_wort(s)} (Rockwood {['', 'I', 'II', 'III', 'IV', 'V', 'VI'][g]}).",
            "weg": list(_ROCK_WEG)}


# ───────────────────────────── B: Merkmalsliste → Vorschläge ─────────────────────────────
_NACHSATZ = re.compile(r"^(?:abkippung|verkippung|dislokation|undisloziert|disloziert|impakt|varus|valgus|(?:komplett|vollständig|teilweise)\w*\s+disloziert)", re.I)


def _rx(x):
    return re.compile(x, re.I)


def _typ_diktiert(name, dikt):
    """Name MIT Grad diktiert → der Arzt hat selbst klassifiziert, nie ein (anderer) Vorschlag."""
    t = r"\s*(?:typ|grad|stadium|klassifikation)?[\s:-]*(?:\d|i{1,3}|iv|vi?|eins|zwei|drei|vier|fünf|sechs|[a-c]|c[0-6])" + _R
    return bool(re.search(_L + rf"(?:{name})(?:[\s-]*wrist)?" + _R + t + rf"|(?:typ|grad|stadium)\s*(?:\d|[iv]+)\s?[a-c]?\s+nach\s+(?:{name})", dikt, re.I))


def _merkmale(a, e):
    """Die Sätze, in denen die Merkmale dieser Einteilung stehen dürfen → (Text, Satz)."""
    k, u = _rx(e.get("kontext") or r"(?!x)x"), _rx(e.get("und") or ".")
    da, tr = [], None
    for i, s in enumerate(a.saetze):
        if s.block or s.alt or (e.get("nie") and re.search(e["nie"], s.rein, re.I)):
            continue
        if k.search(s.rein) and u.search(s.rein):
            da.append(s.rein)
            tr = tr or s
            nach = a.saetze[i + 1] if i + 1 < len(a.saetze) else None
            if nach and not nach.block and len(nach.rein.split()) <= 6 and _NACHSATZ.search(nach.rein):
                da.append(nach.rein)
    return " , ".join(da), tr


def _treffer(muster, text, alles):
    return bool(re.search(muster[1:], alles, re.I) if muster.startswith("§") else re.search(muster, text, re.I))


def _b_stufen(a, e):
    if e.get("braucht") and not re.search(e["braucht"], a.alles, re.I):
        return []
    text, tr = _merkmale(a, e)
    if not tr:
        return []
    out = {}
    for g, alle, keins, grund in e["stufen"]:
        if g not in out and all(_treffer(x, text, a.alles) for x in alle) and not any(_treffer(x, text, a.alles) for x in keins):
            out[g] = (grund, tr)
    return [(g, gr, t) for g, (gr, t) in out.items()]


def _b_keros(a, e):
    out = {}
    for s in a.saetze:
        if s.block or not re.search(r"olfaktori|olfactori|riechgrube|riechrinne|lamina\s+cribrosa|crista\s+galli|keros", s.rein) or not re.search(r"tief|tiefe|höhe", s.rein):
            continue
        for w in werte(s.rein, "mm"):
            g = grad_von((w[0], min(w[1], 17)), (0.99, 3.4, 7.4, 16.4))
            if g in (1, 2, 3):
                out[str(g)] = (f"Tiefe {['1–3', '4–7', '8–16'][g - 1]} mm", s)
    return [(g, x, t) for g, (x, t) in out.items()]


def _b_hach(a, e):
    out, fund = {}, None
    for s in a.saetze:
        t = s.rein
        if s.block or not re.search(r"magna|\bvsm\b", t) or re.search(r"parva|\bvsp\b", t) or not re.search(r"insuffizi|reflux|variko|varik|variz", t):
            continue
        g = ("IV", "Reflux bis zum Knöchel") if re.search(r"bis\s+(?:\w+\s+){0,3}\w*(?:knöchel|sprunggelenk|malleol)", t) else \
            ("III", "Reflux bis zum Unterschenkel") if re.search(r"bis\s+(?:\w+\s+){0,3}\w*(?:unterschenkel|wade)", t) else \
            ("II", "Reflux bis zum Oberschenkel oder Knie") if re.search(r"bis\s+(?:\w+\s+){0,3}\w*(?:oberschenkel|knie)", t) else \
            ("I", "nur Crosse") if re.search(r"(?:nur|isoliert\w*|ausschließlich|lediglich)\s+(?:\w+\s+){0,3}(?:crosse|mündung|krosse)", t) else None
        if g:
            fund = s
            out[g[0]] = (g[1], fund)
    return [(g, x, t) for g, (x, t) in out.items()] if len(out) == 1 else []


def _b_pedret(a, e):
    text, tr = _merkmale(a, e)
    if not tr:
        return []
    frei, apo = re.search(r"freie\w*\s+(?:gastrocnemius-?\s*)?aponeuros", text), re.search(r"(?<!freie )(?<!freien )(?<!freier )(?<!gastrocnemius-)(?<!myo)aponeuros", text)
    proz = [w for x in text.split(" , ") for w in werte(x)]
    if frei and apo:
        return [("4", "Aponeurose und freie Aponeurose", tr)]
    if frei:
        return [("3", "freie Gastrocnemius-Aponeurose", tr)]
    if re.search(r"myoaponeurot", text) and not apo:
        return [("1", "myoaponeurotischer Übergang", tr)]
    if apo:
        if len(proz) == 1:
            g = grad_von(proz[0][:2], (49.995, 50))
            return [("2A", "Aponeurose, weniger als 50 % der Breite", tr)] if g == 0 else [("2B", "Aponeurose, mehr als 50 % der Breite", tr)] if g == 2 else []
        return [("2A", "Aponeurose, wenn weniger als 50 % der Breite", tr), ("2B", "Aponeurose, wenn mehr als 50 % der Breite", tr)] if not proz else []
    return []


def _b_bamic(a, e):
    text, tr = _merkmale(a, e)
    proz = [w for x in text.split(" , ") for w in werte(x)] if re.search("querschnitt", text) else []
    if not tr or len(proz) != 1:
        return []
    ort = [b for b, rx in (("a", "myofaszial"), ("b", r"myotendin|muskelsehn"), ("c", "intratendin")) if re.search(rx, text)]
    g = grad_von(proz[0][:2], (0, 9.99, 50, 99.99))
    if len(ort) != 1 or g not in (1, 2, 3) or (g == 1 and ort[0] == "c"):
        return []
    return [(f"{g}{ort[0]}", ["unter 10 %", "10–50 %", "über 50 %"][g - 1] + " des Querschnitts, " + {"a": "myofaszial", "b": "am Muskel-Sehnen-Übergang", "c": "intratendinös"}[ort[0]], tr)]


_B_ART = {"keros": _b_keros, "hach": _b_hach, "pedret": _b_pedret, "bamic": _b_bamic}


def _vorschlaege(a, ohne):
    out = []
    for e in sb.daten().get("einteilungen") or []:
        if e["id"] in ohne or not re.search(e["titel"], a.titel, re.I) or _typ_diktiert(e["name"], a.dikt) \
                or any(re.search(_L + rf"(?:{e['name']})" + _R, x, re.I) and re.search(r"\d|[iv]+\b|\b[a-c]\b", x, re.I) for x in a.ergebnis):
            continue
        fs = (_B_ART.get(e.get("art")) or _b_stufen)(a, e)
        if not 1 <= len(fs) <= 2:
            continue
        for g, grund, s in fs:
            zeile = e.get("zeile") or {"keros": r"olfaktori|olfactori|riech|cribrosa|crista", "hach": r"magna|variko|varik|insuffizi"}[e["id"]]
            out.append(Fund(e["id"], e["name"], e["form"].format(g=g), grund, zeile=zeile, nie_zeile=e.get("nie_zeile", ""), satz=s.roh,
                            neue_zeile=e["form"].format(g=g) + "." if e["id"] == "keros" else ""))
    return out


def _selten(a, ohne):
    """Seltene Diagnosen mit Beschreibungssatz (beschreibung_vorschlag)."""
    out = []
    zeilen = [z for z in a.ergebnis + a.befund]
    for v in sb.daten().get("beschreibung_vorschlag") or []:
        if re.sub(r"-\w+$", "", v["id"]) in ohne or "alle" in ohne or not re.search(v["titel"], a.titel, re.I):
            continue
        rx, winkel = _rx(_L + "(?:" + v["ausloeser"] + ")" + _R), None
        # nur ausdrücklich diktiert, nicht verneint/fraglich
        ds = [x for x in a.dikt_saetze if rx.search(x) and not _block(x) and rx.search(rein(x))]
        if v.get("winkel"):
            m = re.search(r"radios[kc]apho?id\w*\s*-?winkel\D{0,20}(\d+)|radio-?s[kc]apho?id\w*\D{0,15}(\d+)\s*(?:°|grad)", a.dikt, re.I)
            winkel = float(m.group(1) or m.group(2)) if m else None
            if winkel is not None and not v["winkel"][0] <= winkel <= v["winkel"][1]:
                continue
            if not ds and winkel is not None:
                ds = [x for x in a.dikt_saetze if re.search(r"lunatum|kienböck|lichtman", x, re.I) and re.search(r"kollaps|kollabiert|lichtman+\s*(?:stadium\s*)?(?:3|iii)\b(?!\s?[abc])", x, re.I) and not _block(x)]
        if not ds or (v.get("nicht") and re.search(v["nicht"], " . ".join(ds), re.I)):
            continue
        if not any(re.search(v["erg_zeile"], z, re.I) or rx.search(z) for z in zeilen) and not v.get("winkel"):
            continue
        name = rx.search(ds[0])
        andere = [re.sub(rx.pattern, " ", x, flags=re.I) for x in a.dikt_saetze]
        if winkel is None and sb._eigen_beschrieben(v["befund"], andere):
            continue
        se = _seite_erg(ds[0], a.titel)
        erg = v["ergebnis"].replace("{s}", se) if "{s}" in v["ergebnis"] else v["ergebnis"] + se
        if v["id"].startswith("perthes") and "Fragment" not in erg:
            m = re.search(r"(?:kondensations|initial|früh|reparations|fragmentations|end)-?\s*(?:stadium|phase)", ds[0], re.I)
            erg += f", {m.group(0)}" if m else ""
        if v.get("art") == "sufe":
            m = re.search(r"abrutschwinkel\D{0,20}(\d+)", a.dikt, re.I)
            if m:
                w = int(m.group(1))
                erg += ", " + ("leichtgradig" if w < 30 else "mittelgradig" if w <= 50 else "hochgradig") + f" (Abrutschwinkel {w}°)"
        grund = v["grund"] if winkel is None else f"radioskaphoidaler Winkel {winkel:g}°, " + ("bis 60°" if winkel <= 60 else "über 60°")
        out.append(Fund(v["id"], v["id"], "", grund, zeile=v["erg_zeile"], befund=v["befund"], ergebnis=erg + ".", weg=tuple(v["weg"]),
                        ausloeser=v["ausloeser"] if name else v["erg_zeile"], ersetzt=v.get("auto", ""), gruppe=v.get("gruppe", ""), satz=ds[0]))
    return out


# ───────────────────────────── Einsetzen, Klick, Rücknahme ─────────────────────────────
_ERG_NORMAL = re.compile(r"^(?:\d+\.\s*)?(?:regelrecht\w*|unauffällig\w*|normal\w*)\s+(?:darstellung|befund|\w*verhältnis)", re.I)


def _zeile_finden(erg, f):
    kand = [i for i, z in enumerate(erg) if not _ERG_NORMAL.match(z.strip()) and re.search(f.zeile, z, re.I) and not (f.nie_zeile and re.search(f.nie_zeile, z, re.I))]
    if f.wk:
        mit = [i for i in kand if f.wk in [w for w, _e in wirbel(erg[i])] or _segment(erg[i].lower()) == f.wk[0].replace("B", "T").replace("H", "C") + f.wk.split()[-1]]
        kand = mit or [i for i in kand if not wirbel(erg[i])]
    return kand[0] if kand else None


_GEN_ZEILE = re.compile(r"^(?P<n>" + _GEN_NOMEN.replace("höhenminderung|höhenreduktion|", "").replace("|höhenminderung|höhenreduktion", "") + r")\s*(?P<r>.*)$", re.I)
_GEN_ANHANG = re.compile(r"^(?:ventral\w*\s+|vordere\w*\s+)?(?:höhen(?:minderung|reduktion|verlust)\w*)[^.]*(?:%|prozent)[^.]*\.?$", re.I)
_GEN_WAND = re.compile(r"^(?:die\s+)?(?:dorsale\w*|hintere\w*|hinter)\s?(?:wirbelkörper)?(?:kante|wand|begrenzung)\w*\s+(?:ist\s+)?(?:intakt|erhalten|unauffällig)\.?$|^hinterkante\s+(?:ist\s+)?(?:intakt|erhalten|unauffällig)\.?$", re.I)


def _genant_zeile(erg, i, f):
    """„Fraktur L1.“ + „Höhenminderung 30 Prozent.“ + „… intakt.“ → „Fraktur des LWK 1 (Genant Grad 2).“ """
    z, neu = erg[i], None
    m = _GEN_ZEILE.match(z.strip())
    if m and len({w for w, _e in wirbel(z)}) == 1:
        r = re.sub(_WK.pattern, " ", m["r"], flags=re.I)
        r = re.sub(r"(?:ventral\w*|vordere\w*|höhen\w+|sinterung|höhe|gemindert|reduziert|keilförmig\w*|deformierung|um|etwa|ca|circa|rund|über|unter|mehr|als|knapp|gut|"
                   r"weniger|bis|zu|prozent\w*|%\w*|-|–|\d+|dorsale\w*|hintere\w*|wirbelkörper\w*|hinterkante|kante|wand|intakte?\w*|erhalten\w*)(?![\wäöüß])", " ", r, flags=re.I)
        if not _FUELL.sub("", r).replace("%", "").strip():
            n = re.sub(r"^wirbelkörper-?\s?", "", m["n"], flags=re.I)
            neu = f"{n[:1].upper() + n[1:]} des {f.wk} ({f.form})."
    out = list(erg)
    out[i] = neu or _anhang(z, f.form, f.wk)
    j = i + 1
    while j < len(out) and (re.fullmatch(r"(?:" + _GEN_TYP + r")\.?", out[j].strip(), re.I) or _GEN_ANHANG.match(out[j].strip()) and not wirbel(out[j]) or _GEN_WAND.match(out[j].strip())):
        del out[j]
    return out


_FORTSETZUNG = {"salter-harris": r"^\W*(?:die\s+|der\s+)?(?:meta|epi)(?:phys|-)|fuge", "castellvi": r"querfort|fusion|gelenkbildung|verschmelz|neoarthros",
                "neer": r"tuberc|kopf|schaft|disloz|fragment|segment", "rockwood": r"[kc]lavi[ck]ul|ac-|a[kc]romio"}


_NEER_KURZ = re.compile(r"^((?:proximale\s+humerus|subkapitale\s+(?:humerus|oberarm)|humeruskopf|oberarmkopf)-?\s?fraktur)(?![\wäöüß])", re.I)


def _ins_ergebnis(t, f):
    """Grad in den passenden Ergebnis-Punkt → True, wenn es einen gibt."""
    i = _zeile_finden(t["ergebnis"], f)
    if i is None:
        if f.neue_zeile:
            t["ergebnis"] = [z for z in t["ergebnis"] if f.neue_zeile != z] + [f.neue_zeile]
            return True
        return False
    dazu = _FORTSETZUNG.get(f.id)                                # Beschreibung an den Kommas zerlegt → wieder ein Punkt
    j = i + 1
    while dazu and j < len(t["ergebnis"]) and re.search(dazu, t["ergebnis"][j], re.I) and _norm(" ".join(t["ergebnis"][i:j + 1])) in _norm(f.satz):
        j += 1
    if j > i + 1:
        n = " ".join(f.satz.split()).rstrip(".")
        z = _norm(" ".join(t["ergebnis"][i:j]))
        t["ergebnis"][i:j] = [n + "." if _norm(n) == z else ", ".join(x.strip().rstrip(".") for x in t["ergebnis"][i:j]) + "."]
    if f.id == "genant":
        t["ergebnis"] = _genant_zeile(t["ergebnis"], i, f)
    elif f.id == "neer" and _NEER_KURZ.match(t["ergebnis"][i]) and _norm(t["ergebnis"][i]) in _norm(f.satz):
        z = t["ergebnis"][i]                                     # Einzelheiten stehen im Befund: „Proximale Humerusfraktur <Seite> (Neer 2-Part).“
        t["ergebnis"][i] = _anhang(_NEER_KURZ.match(z).group(1) + _seite_wort(z) + ".", f.form)
    else:
        t["ergebnis"][i] = _anhang(t["ergebnis"][i], f.form, f.wk)
    return True


def _befund_rein(t, satz, weg, normal, nach=None, ersetzt=None, name=None):
    """Beschreibungssatz an seine Stelle; ein reiner Namens-/Automatiksatz wird ersetzt, eigene Sätze bleiben."""
    if satz in t["befund"]:
        return
    ziel = None
    kern = re.match(r"Kollaps des Os lunatum", satz)              # Lichtman IIIa/b: der Arzt nennt Kollaps + Winkel schon selbst
    for i, x in enumerate(t["befund"]):
        if kern and kern.group(0).lower() in x.lower() and _norm(x) != _norm(kern.group(0)):
            t["befund"][i] = x.replace(kern.group(0), satz.rstrip("."), 1)
            return
        if _norm(x) in normal:
            continue
        if ersetzt and re.search(ersetzt, x, re.I):
            ziel = i
            break
        if name and re.search(name, x, re.I) and not _FUELL.sub("", re.sub(name, " ", x, flags=re.I)):
            ziel = i
            break
    z = [[i in (t.get("nl") or ()), x] for i, x in enumerate(t["befund"])]
    if ziel is not None:
        z[ziel][1] = satz
    else:
        stelle = next((i for i, x in enumerate(z) if nach and x[1] == nach), None)
        if stelle is None and name:
            stelle = next((i for i, x in enumerate(z) if re.search(name, x[1], re.I) and _norm(x[1]) not in normal), None)
        if stelle is None:
            stelle = next((i for i, x in enumerate(z) if _norm(x[1]) in normal and any(re.search(r, x[1], re.I) for r in weg)), None)
        if stelle is None:
            z.insert(0, [False, satz])
        else:
            z.insert(stelle + 1, [False, satz])
    aus, nl = [], False
    for n, x in z:
        if x != satz and _norm(x) in normal and any(re.search(r, x, re.I) for r in weg):
            nl = nl or n
            continue
        aus.append((n or nl, x))
        nl = False
    t["befund"], t["nl"] = [x for _n, x in aus], {i for i, (n, _x) in enumerate(aus) if n}


_CAST_WEG = (r"querfortsätze|quer-\s*und|dorn-,\s*quer", r"nach\s+anzahl,?\s+form")
_ROCK_WEG = (r"ac-gelenk", r"stellung\s+von\s+a[kc]romion", r"akromioklavikular", r"^gelenkspalt\s+normal\s+weit")
_WEG_AUTO = {"castellvi": _CAST_WEG, "rockwood": _ROCK_WEG}


def _normal_weg(t, weg, normal):
    """Normalsätze, die der erkannte Grad widerlegt, streichen (Zeilenanfänge bleiben)."""
    aus, nl = [], False
    for i, x in enumerate(t["befund"]):
        n = i in (t.get("nl") or ())
        if _norm(x) in normal and any(re.search(r, x, re.I) for r in weg):
            nl = nl or n
            continue
        aus.append((n or nl, x))
        nl = False
    t["befund"], t["nl"] = [x for _n, x in aus], {i for i, (n, _x) in enumerate(aus) if n}


def _ein(t, f, normal):
    """Vorschlag f in den Abschnitt t übernehmen → True."""
    if f.ergebnis:                                               # seltene Diagnose: Beschreibung + ganzer Ergebnis-Punkt
        if f.weg:                                                # „Regelrechte Darstellung …“ widerspricht der Diagnose
            t["ergebnis"] = [z for z in t["ergebnis"] if not _ERG_NORMAL.match(z.strip())]
        rx = _L + "(?:" + f.ausloeser + "|" + f.zeile + (r"|kollaps\s+des\s+os\s+lunatum" if f.id.startswith("lichtman-3") else "") + ")" + _R
        i = next((i for i, z in enumerate(t["ergebnis"]) if re.search(rx, z, re.I)), None)
        if i is None:
            t["ergebnis"].append(f.ergebnis)
        else:
            rest = re.sub(r"schenkelhals-?\s?fraktur|talushals-?\s?fraktur|talus-?\s?fraktur|fraktur|läsion|verletzung|(?:muskelfaser)?riss|ruptur|musculus|(?:der|des|im)\s+(?:femurhalses|talushalses|m\.?\s*gastrocnemius\w*)|"
                          r"medial\w*|m\.|gastrocnemius\w*|wrist|lunatummalazie|morbus|kienböck|lichtman+|osteonekrose|os|lunatum|iii?\s?[ab]?|frühphase|"
                          r"\w*stadium|\w*phase|(?:abrutsch|radio-?s[kc]apho?id\w*\s*-?)winkel\D{0,15}\d+\s?(?:°|grad)?", " ", re.sub(rx, " ", t["ergebnis"][i], flags=re.I), flags=re.I)
            rest = re.sub(r"\b(?:[1-4]|i{1,3}|iv)\s?[ab]?\b", " ", rest, flags=re.I)
            if not _FUELL.sub("", rest).strip():                 # mehr diktiert: der Punkt bleibt
                t["ergebnis"][i] = f.ergebnis
                if i + 1 < len(t["ergebnis"]) and re.fullmatch(r"(?:abrutsch|radio-?s[kc]apho?id\w*\s*-?)winkel\D{0,15}\d+\s?(?:°|grad)?\.?", t["ergebnis"][i + 1].strip(), re.I):
                    del t["ergebnis"][i + 1]
        _befund_rein(t, f.befund, f.weg, normal, ersetzt=f.ersetzt or None, name=rx)
        return True
    if f.befund:                                                 # nur Beschreibung (Weber-C-Distanz)
        _befund_rein(t, f.befund, f.weg, normal, nach=f.satz)
        return True
    return _ins_ergebnis(t, f)


def _abschnitt_bauen(i, t, dikt, normal, alter, um=()):
    dn = [_norm(x) for x in dikt if x and x.strip()] + [_norm(x) for x in um if x]
    st = [Satz(x, rein(x), _block(x), bool(_ALT.search(x)), _diktiert(x, dn, None)) for x in t["befund"] if _norm(x) not in normal]
    return Abschnitt(i, t["titel"], t["befund"], t["ergebnis"], st, " . ".join(dikt), list(dikt), alter)


def _delta(vor, nach):
    """Was hat der Klick geändert? → rueck (für die Rücknahme nach einer Handänderung)."""
    e_alt = [x for x in vor["ergebnis"] if x not in nach["ergebnis"]]
    e_neu = [x for x in nach["ergebnis"] if x not in vor["ergebnis"]]
    weg = []
    for i, x in enumerate(vor["befund"]):
        if x not in nach["befund"]:
            weg.append([vor["befund"][i - 1] if i else "", x])
    return {"titel": vor["titel"], "e_alt": e_alt, "e_neu": e_neu, "b_neu": [x for x in nach["befund"] if x not in vor["befund"]], "b_weg": weg}


def _zurueck(teile, r):
    """Übernommenen Vorschlag aus einem von Hand geänderten Stand wieder herausnehmen – nur, was noch genau so dasteht."""
    neu = []
    for t in teile:
        if (r.get("titel") or "") != t["titel"] or not (set(r.get("e_neu") or []) & set(t["ergebnis"]) or set(r.get("b_neu") or []) & set(t["befund"])
                                                        or any(_klammer(x) and _klammer(x) in z for x in r.get("e_neu") or [] for z in t["ergebnis"])):
            continue
        for k, x in enumerate(r.get("e_neu") or []):
            alt = (r.get("e_alt") or [])[k:k + 1]
            if k == len(r["e_neu"]) - 1:
                alt = (r.get("e_alt") or [])[k:]
            if x in t["ergebnis"]:
                j = t["ergebnis"].index(x)
                t["ergebnis"][j:j + 1] = alt
                neu += alt
            elif _klammer(x):
                t["ergebnis"] = [z.replace(" " + _klammer(x), "") for z in t["ergebnis"]]
        z = [[bool(i) and i in (t.get("nl") or ()), x] for i, x in enumerate(t["befund"])]
        for x in r.get("b_neu") or []:
            z = [y for y in z if y[1] != x]
        for vorg, x in r.get("b_weg") or []:
            if any(y[1] == x for y in z):
                continue
            j = next((i for i, y in enumerate(z) if y[1] == vorg), None)
            z.insert(0 if not vorg else len(z) if j is None else j + 1, [False, x])
            neu.append(x)
        t["befund"], t["nl"] = [x for _n, x in z], {i for i, (n, _x) in enumerate(z) if n and i}
        break
    return neu


def _klammer(x):
    m = re.search(r"\([^()]*\)(?=[^()]*$)", x or "")
    return m.group(0) if m else ""


def _slug(f):
    return re.sub(r"[^\wäöüß]+", "-", (f.form or f.id).lower()).strip("-")


def anwenden(intern, dikt, lauf, normal, alter=None, hand=False, teile_fn=None, text_fn=None, abgleich=None, norm=None):
    """Letzter Schritt des Renderns → (intern, neue Sätze für die Farbe, klass_vorschlag). normal = _norm der Normalsätze.
    Zeilen „⚠ …“ gehen beim Zerlegen verloren und werden danach wieder angehängt."""
    teile = teile_fn(intern)
    if not teile:
        return intern, [], []
    if norm is not None:                                         # Menge in der Normalform von normalgeruest → hier dieselbe
        normal = {_norm(x) for t in teile for x in t["befund"] if norm(x) in normal}
    kopie = lambda t: dict(t, befund=list(t["befund"]), ergebnis=list(t["ergebnis"]), nl=set(t.get("nl") or ()))  # noqa: E731
    vor_alles = [kopie(t) for t in teile]
    dikt = [x for x in dikt if x and x.strip()]
    d_alles = " . ".join(dikt)
    namen = _namen()
    funde = []                                                   # [(Abschnitt, Fund)]
    aktiv, fest = {}, {}
    for ev in lauf.klass:
        k = str(ev.get("id") or "")
        aktiv.pop(k, None)
        fest.pop(k, None)
        if ev.get("fest"):
            fest[k] = ev
        elif ev.get("an"):
            aktiv[k] = ev
    neu = []
    for k, ev in fest.items():
        if not ev.get("an"):
            neu += _zurueck(teile, ev.get("rueck") or {})
    for i, t in enumerate(teile):
        if _NICHT_TITEL.search(t["titel"] or "") or not t["ergebnis"]:
            continue
        if lauf.ohne & {"kl", "alle"}:
            t["ergebnis"] = [re.sub(r"\s*\((?:K\s*&\s*L|Kellgren)[^)]*\)", "", z) for z in t["ergebnis"]]
        # A8/Weber C: diktierter Typ C → Distanz-Satz
        if "weber" not in lauf.ohne and re.search(r"\bweber\s*-?\s*(?:typ\s*)?c\b", d_alles, re.I) and any(re.search(r"\bWeber C\b", z) for z in t["ergebnis"]) \
                and not _distanz_diktiert(d_alles) and _WEB_C_SATZ not in t["befund"] \
                and not any(re.search(r"\bweber\b", x, re.I) and _block(x) for x in dikt):
            nach = next((x for x in t["befund"] if re.search(_FIB, x, re.I) and _norm(x) not in normal), None)
            _befund_rein(t, _WEB_C_SATZ, _WEB_WEG, normal, nach=nach, name=r"\bweber\b")
        a = _abschnitt_bauen(i, t, dikt, normal, alter, um=sb._bt.beschreibungen(dikt, t["titel"]))
        if len(t["ergebnis"]) > 1:                               # nur der Name ohne Grad ist kein Ergebnis
            t["ergebnis"] = [z for z in t["ergebnis"] if not re.fullmatch("(?:" + "|".join(namen.values()) + r")(?:-?\s?klassifikation)?\.?", z.strip(), re.I)] or t["ergebnis"]
        if "alle" in lauf.ohne:
            continue
        for fn in _AUTO:
            for f in fn(a):
                haupt = f.id.replace("-distanz", "")
                if haupt in lauf.ohne or f.grund != "diktiert" and re.search(_L + "(?:" + namen[haupt] + ")" + _R, d_alles, re.I):
                    continue                                     # „ohne …“ oder selbst klassifiziert
                if f.auto and not (hand and not f.satz):
                    if f.id == "genant" and hand and not any(_norm(f.satz) in _norm(x) or _norm(x) in _norm(f.satz) for x in dikt):
                        continue
                    _ins_ergebnis(t, f)
                    _normal_weg(t, _WEG_AUTO.get(f.id) or (), normal)
                else:
                    funde.append((i, f))
        funde += [(i, f) for f in _vorschlaege(a, lauf.ohne) + _selten(a, lauf.ohne)]
        if hand:                                                 # von Hand geändert: nichts automatisch, aber die Zeile bleibt bedienbar
            a = _abschnitt_bauen(i, t, dikt + [x for x in t["befund"] if _norm(x) not in normal], normal, alter)
            namens = lambda f: re.search(_L + "(?:" + namen[f.id.replace("-distanz", "")] + ")" + _R, " ".join(t["ergebnis"]), re.I)  # noqa: E731
            funde += [(i, f) for fn in _AUTO for f in fn(a) if f.id.replace("-distanz", "") not in lauf.ohne and not namens(f)]
            funde += [(i, f) for f in _vorschlaege(a, lauf.ohne) + _selten(a, lauf.ohne)]
    # Vorschlagszeile + Klicks
    liste, je_id = [], {}
    for i, f in funde:
        probe = kopie(teile[i])
        if not _ein(probe, f, normal) or (probe["ergebnis"] == teile[i]["ergebnis"] and probe["befund"] == teile[i]["befund"]):
            continue
        k = f"{i}:{f.id}:{_slug(f)}" + (":" + f.wk.replace(" ", "") if f.wk else "")
        if k in je_id:
            continue
        je_id[k] = (i, f)
        text = f.form or (f.befund if not f.ergebnis else f"{f.ergebnis} – {f.befund}")
        liste.append({"id": k, "text": text, "grund": f.grund, "aktiv": False, "gruppe": f"{i}:{f.gruppe or f.id}:{f.wk}",
                      "titel": teile[i]["titel"] if len(teile) > 1 else "", "rueck": {}})
    letzter = {}                                                 # in einer Gruppe gilt der letzte Klick (Garden III ↔ IV)
    for k in aktiv:
        if k in je_id:
            letzter[next(x["gruppe"] for x in liste if x["id"] == k)] = k
    for k in letzter.values():
        i, f = je_id[k]
        vor = kopie(teile[i])
        _ein(teile[i], f, normal)
        if f.befund and abgleich is not None:
            teile[i] = dict((teile_fn(abgleich(text_fn([teile[i]]), [f.befund])) or [teile[i]])[0])
        x = next(x for x in liste if x["id"] == k)
        x["aktiv"], x["rueck"] = True, _delta(vor, teile[i])
    for k, ev in fest.items():                                   # nach einer Handänderung: übernommen, solange es noch dasteht
        r, da = ev.get("rueck") or {}, " \n".join("\n".join(t["ergebnis"] + t["befund"]) for t in teile)
        steht = any(x in da or (_klammer(x) and _klammer(x) in da) for x in list(r.get("e_neu") or []) + list(r.get("b_neu") or []))
        if ev.get("an") and steht and not any(x["id"] == k for x in liste):
            v = ev.get("v") or {}
            liste.append({"id": k, "text": str(v.get("text") or ""), "grund": str(v.get("grund") or ""), "aktiv": True,
                          "gruppe": str(v.get("gruppe") or k), "titel": str(v.get("titel") or ""), "rueck": r, "fest": True})
    geaendert = [j for j, t in enumerate(teile) if t["befund"] != vor_alles[j]["befund"] or t["ergebnis"] != vor_alles[j]["ergebnis"]]
    if not geaendert:
        return intern, [], liste
    for j in geaendert:
        neu += [x for x in teile[j]["befund"] if x not in vor_alles[j]["befund"]] + [x for x in teile[j]["ergebnis"] if x not in vor_alles[j]["ergebnis"]]
    return _einbauen(intern, vor_alles, teile, geaendert, text_fn), neu, liste


def _einbauen(intern, vorher, nachher, geaendert, text_fn):
    """Nur die geänderten Abschnitte neu schreiben; „⚠“-Zeilen dieses Abschnitts bleiben."""
    zeilen = intern.split("\n")
    starts = [i for i, z in enumerate(zeilen) if z.strip().startswith("## ") and z.strip()[3:].strip().lower().rstrip(":") not in ("befund", "ergebnis")]
    if not vorher[0]["titel"] or len(starts) != len(vorher):
        starts = [0] if len(vorher) == 1 else None
    if starts is None:
        return text_fn(nachher)
    grenzen = starts + [len(zeilen)]
    out = zeilen[:starts[0]]
    for j in range(len(vorher)):
        block = zeilen[grenzen[j]:grenzen[j + 1]]
        if j in geaendert:
            leer = len(block) - len("\n".join(block).rstrip().split("\n"))
            warn = [z for z in block if z.strip().startswith("⚠")]
            num = any(re.match(r"\s*\d+\.\s", z) for z in block[-(leer + len(vorher[j]["ergebnis"]) or 1):]) and len(nachher[j]["ergebnis"]) > 1
            neu = text_fn([dict(nachher[j], ergebnis=[f"{n}. {x}" for n, x in enumerate(nachher[j]["ergebnis"], 1)] if num else nachher[j]["ergebnis"])]).split("\n")
            block = neu + warn + [""] * leer
        out += block
    return "\n".join(out)
