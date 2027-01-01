"""Merkmal-Auswahl direkt bei der diktierten Auffälligkeit (kaiscribe-birads-auswahl-n1, Georg Riegler 28.12.2026).

Mammographie/Mammasonographie: je diktierter Auffälligkeit eine Auswahlzeile (Stand.birads["zeilen"]), nie im Befund. Ein Klick
({"art": "birads", "id", "merkmal", "wert", "an", "anker"}) ergänzt das Merkmal im Satz, der zweite nimmt es zurück; anderer Klick
ersetzt. Der Satz entsteht jedes Mal neu aus dem DIKTIERTEN Satz (kein KI-Aufruf), Rücknahme ist deshalb immer wörtlich.
Seite, Uhrzeit, Abstände, Maße, Ergebnis und BI-RADS/ACR bleiben unangetastet; nie ein Wert- oder Merkmal-Vorschlag.

Die Merkmallisten liegen NICHT hier (Rechte, Repo ist öffentlich): Datendatei am Übungsserver, vom Dienst übergeben. Ohne Datei =
aus. Aufbau: {"mammo"|"sono": {"herd"|"kalk"|"asymmetrie"|"architektur"|"nonmass": {"name", "merkmale": [{"id", "name", "haupt",
"mehrfach", "vorn" (steht im Satz vor den anderen, z. B. der Verlauf), "statt": [Merkmal-ids, die sich ausschließen], "werte": [{"id", "text", "unter", eins von "adj" (Grundform) | "nach"
(nachgestellt) | "mit" (Dativ, nach „mit“), "syn": [diktierte Formen, „neu*“ = nur gebeugt], "nomen": [Auffälligkeits-Wörter, die das schon sagen]}]}]}}}"""
import hashlib
import contextvars
import re
from dataclasses import dataclass, field

_L, _R = r"(?<![\wäöüÄÖÜß-])", r"(?![\wäöüÄÖÜß-])"
_TITEL = re.compile(r"mammogra|tomosynth|mamma-?\s?sono|sono\w*[^\n]{0,20}(?:mamma|brust)|brust-?\s?(?:sono|ultraschall)", re.I)
_TITEL_NIE = re.compile(r"\bMRT?\b|magnetresonanz", re.I)
MOD_NAME = {"mammo": "Mammo", "sono": "Sono"}

# Auffälligkeit: Wort → (Art, Geschlecht/Mehrzahl, Nominativ)
_WORT = [
    (r"Läsion(?:en)?\s+ohne\s+Raumforderung|Non-?\s?Mass(?:[-\s]?L(?:ä|e)sion(?:en)?)?", "nonmass", "f"),
    (r"(?:Rund)?[Hh]erd(?:befund)?", "herd", "m"), (r"(?:Rund)?[Hh]erd(?:befund)?e", "herd", "p"), (r"Herdschatten", "herd", "m"),
    (r"(?:Rund)?[Hh]erd(?:befund)?(?:es|s|en)", "herd", "x"),
    (r"Knoten", "herd", "m"), (r"Fibroadenom", "herd", "n"), (r"Fibroadenome", "herd", "p"), (r"Fibroadenom(?:s|es|en)", "herd", "x"),
    (r"Raumforderung", "herd", "f"), (r"Raumforderungen", "herd", "p"), (r"Läsion", "herd", "f"), (r"Läsionen", "herd", "p"),
    (r"Verdichtung", "herd", "f"), (r"Verdichtungen", "herd", "p"), (r"Zyste", "zyste", "f"), (r"Zysten", "zyste", "p"),
    (r"(?:[A-ZÄÖÜ][a-zäöüß]*(?:verkalkung|kalzifikation)|Verkalkung|Kalzifikation|Mikrokalkgruppe)", "kalk", "f"),
    (r"(?:[A-ZÄÖÜ][a-zäöüß]*(?:verkalkung|kalzifikation)|Verkalkung|Kalzifikation|Mikrokalkgruppe|Mikrokalkgruppierung)en|Mikrokalkgruppen", "kalk", "p"),
    (r"Mikrokalk|Makrokalk", "kalk", "m"),
    (r"Asymmetrie", "asymmetrie", "f"), (r"Asymmetrien", "asymmetrie", "p"),
    (r"Architekturstörung", "architektur", "f"), (r"Architekturstörungen", "architektur", "p"),
    # kaiscribe-birads-auswahl-n2 (Georg Riegler 31.12.2026, RH19 „Herdläsion“ ohne Menü) + Wörter aus den Brustbefunden von rg/kp
    (r"(?:(?:Rund)?[Hh]erd|Mamma|Brust)läsion", "herd", "f"), (r"(?:(?:Rund)?[Hh]erd|Mamma|Brust)läsionen", "herd", "p"),
    (r"(?:(?:Rund)?[Hh]erd|Tumor|Raum)?[Ff]ormation", "herd", "f"), (r"(?:(?:Rund)?[Hh]erd|Tumor|Raum)?[Ff]ormationen", "herd", "p"),
    (r"[Kk]notige[rn]?\s+Struktur", "herd", "f"), (r"[Kk]notige[rn]?\s+Strukturen", "herd", "p"),
    (r"(?:Herd|Rund)?[Vv]erschattung", "herd", "f"), (r"(?:Herd|Rund)?[Vv]erschattungen", "herd", "p"),
    (r"Tumor", "herd", "m"), (r"Tumoren?", "herd", "p"), (r"Tumors", "herd", "x"),
    (r"(?:Milchgangs?)?[Pp]apillom", "herd", "n"), (r"(?:Milchgangs?)?[Pp]apillome", "herd", "p"), (r"(?:Milchgangs?)?[Pp]apillom(?:s|es|en)", "herd", "x"),
    (r"(?:Fibro|Angio)?[Ll]ipom", "herd", "n"), (r"(?:Fibro|Angio)?[Ll]ipome", "herd", "p"), (r"(?:Fibro|Angio)?[Ll]ipom(?:s|es|en)", "herd", "x"),
    (r"(?:Mamma|Brust)?[Kk]arzinom", "herd", "n"), (r"(?:Mamma|Brust)?[Kk]arzinome", "herd", "p"), (r"(?:Mamma|Brust)?[Kk]arzinom(?:s|es|en)", "herd", "x"),
    (r"Blastomschatten|Fibroadenomknoten|Mammaknoten", "herd", "m"), (r"Echokomplex", "herd", "m"), (r"Echokomplexe", "herd", "p"),
    (r"Verdichtungszone|Parenchymverdichtung", "herd", "f"), (r"Verdichtungszonen|Parenchymverdichtungen", "herd", "p"),
    (r"Verdichtungsbezirk", "herd", "m"), (r"Verdichtungsbezirke", "herd", "p"), (r"Verdichtungsareal", "herd", "n"), (r"Verdichtungsareale", "herd", "p"),
    (r"(?:Mikro|Makro)?[Vv]erkalkungsgruppe|Kalkgruppe", "kalk", "f"), (r"(?:Mikro|Makro)?[Vv]erkalkungsgruppen|Kalkgruppen", "kalk", "p"),
    (r"Gefäßkalk", "kalk", "m"),
    (r"(?:Rest)?(?:[Dd]rüsenkörper|[Dd]rüsen|[Pp]arenchym)asymmetrie", "asymmetrie", "f"),
    (r"(?:Rest)?(?:[Dd]rüsenkörper|[Dd]rüsen|[Pp]arenchym)asymmetrien", "asymmetrie", "p"),
    (r"(?:Architektur|Struktur|Parenchym)?[Dd]istorsion", "architektur", "f"), (r"(?:Architektur|Struktur|Parenchym)?[Dd]istorsionen", "architektur", "p")]
_WORT_N1 = len(_WORT)               # ab hier nur mit Schalter brust_regeln (kaiscribe-brust-regeln-0101-n1, Georg 01.01.2027 „Verkalkungszone“)
_WORT += [(r"(?:Mikro|Makro)?[Vv]erkalkungszone", "kalk", "f"), (r"(?:Mikro|Makro)?[Vv]erkalkungszonen", "kalk", "p"),
          (r"(?:Mikro|Makro)?(?:[Vv]erkalkungs|[Kk]alk)bezirk", "kalk", "m"), (r"(?:Mikro|Makro)?(?:[Vv]erkalkungs|[Kk]alk)bezirke", "kalk", "p"),
          (r"(?:Mikro|Makro)?(?:[Vv]erkalkungs|[Kk]alk)(?:areal|feld|cluster)", "kalk", "n"),
          (r"(?:Mikro|Makro)?(?:[Vv]erkalkungs|[Kk]alk)(?:areale|felder)", "kalk", "p")]
MEHR = contextvars.ContextVar("birads_mehr_woerter", default=False)
_NOMEN = re.compile(_L + "(?:" + "|".join(f"(?P<w{i}>{w})" for i, (w, _a, _g) in enumerate(_WORT)) + ")" + _R)
_KOMPLEX = re.compile(_L + r"(?:komplexe?[rnsm]?|kompliziert\w*|solide?[rnsm]?)" + _R, re.I)
# Diagnose-Wörter: nie Vorgeschichte/Familie, nie bloße Deutung („vereinbar mit …“); Karzinom nur mit Maß oder Uhrzeit
_DIAGNOSE = re.compile(r"karzinom|tumor(?!format)|papillom|lipom|fibroadenomknoten", re.I)
_VORGESCHICHTE = re.compile(r"(?<![\wäöüß])(?:(?:Groß|Ur|Schwieger)?(?:mutter|tante|vater)|Oma|Schwester|Cousine|Tochter|Bruder|Nichte|\w*famili\w*|\w*anamnes\w*|erkrankt\w*|verstorben\w*|"
                            r"operiert\w*|OP|\w*operation|Ablatio\w*|Mastektomie|Lumpektomie|\w*resektion\w*|\w*exstirpation\w*|\w*exzision\w*|\w*entfern[tu]\w*|BET|brusterhaltend\w*|Radiatio|bestrahlt\w*|Bestrahlung|\w*chemo\w*|\w*nachsorge|"
                            r"Risiko\w*|BRCA\w*|Erstdiagnose|ED|damals|früher\w*|seinerzeit\w*|vormals|ehemal\w*|(?:vor|mit)\s+(?:\d+|\w+)\s+Jahr\w*|(?<!\.)(?<!seit\s)(?:19|20)\d\d)(?![\wäöüß])", re.I)
_DEUTUNG = re.compile(r"(?<![\wäöüß])(?:Verdacht\s+auf|V\.\s?a\.?|DD:?|Differen[tz]ialdiagnos\w*:?|vereinbar\s+mit|kompatibel\s+mit|entsprechend|passend\s+zu|suspekt\s+auf|hinweisend\s+auf|"
                      r"(?:Bild\s+)?wie\s+bei|in\s+erster\s+Linie|am\s+ehesten)(?![\wäöüß])[^,;.]{0,40}$", re.I)
_ANGABEN = re.compile(r"\s*(?:Zuweisung\w*|\w*anamnese|Klinik|Klinische\s+Angaben?|Fragestellung|Indikation|Vorgeschichte)\s*:", re.I)

_NEG = re.compile(_L + r"(?:kein\w*|ohne|nicht|weder|noch|Ausschluss|ausgeschlossen)" + _R, re.I)
_NEG_NACH = re.compile(r"nicht\s+(?:mehr\s+)?(?:sicher\s+)?(?:abgrenz|nachweis|darstell|erkenn|sicht|vorhanden|nachzuweisen)|ausgeschlossen|ausschließ", re.I)
_FRUEHER = re.compile(r"(?<![\wäöüß])(?:Zustand\s+nach|Z\.\s?n\.?|Status\s+post|St\.\s?p\.?|vorbekannt\w*\s+operiert\w*|Exstirpation|Exzision|entfernt\w*)(?![\wäöüß])", re.I)
_EMPF = re.compile(r"empfehl|empfohlen|abklärung|(?<![\wäöüß])(?:verlaufs)?kontrolle|biopsie|stanz|MRT|falls|bei\s+(?:Beschwerde|Wachstum)", re.I)
_BEZUG = re.compile(r"(?:(?<![\wäöüß])(?:im|am|vom|zum|innerhalb|außerhalb|neben|um)\s+(?:(?:de[rsmn]|diese[rsmn])\s+)?|(?<![\wäöüß])(?:de[sm]|Sinne\s+(?:von|eine[rs])|Typ)\s+)(?:[a-zäöüß]+\s+)?$", re.I)
_ORT = re.compile(r"(?<![\wäöüß])(?:links|rechts|beidseits|bds|linke[rnsm]?|rechte[rnsm]?|\d{1,2}(?:[:.]\d\d)?\s*Uhr|\d+(?:[.,]\d+)?\s*(?:mm|cm))(?![\wäöüß])", re.I)
_ARTIKEL = re.compile(r"(?<![\wäöüß])(?:ein|eine[mnr]?|zwei|drei|mehrere|multiple|einzelne|weitere[rns]?)(?![\wäöüß])", re.I)
_GEGEN = re.compile(r"(?<![\wäöüß])(?:aber|jedoch|hingegen|dagegen|sondern|bis\s+auf|außer|abgesehen)(?![\wäöüß])|;", re.I)
_SONO = re.compile(r"echo|schall|sonogra|zyst|duplex|elastogra", re.I)
_MAMMO = re.compile(r"mammogra|tomosynth|kalk|kalzifik|asymmetri|architektur|verdicht|herdschatten|verschatt|blastomsch|distorsion|dicht|dens(?![\wäöüß]*itom)|projektion|in\s+(?:nur\s+)?einer\s+Ebene", re.I)
_ENDE = r"(?:er|es|en|em|e)?"
_VERB = re.compile(r"(?<![\wäöüß])(?:ist|sind|war|waren|wird|werden|zeigt|zeigen|findet|finden|fand|stellt|stellen|imponier\w+|misst|messen|besteht|bestehen|"
                   r"kommt|kommen|liegt|liegen|sieht|erkennt|hat|haben|weist|weisen|erscheint|entspricht|entsprechen|dass|der|die|das)(?![\wäöüß])", re.I)
_MASS = r"(?:(?:ca\.|etwa|bis|zirka|Durchmesser|Größe|Ausdehnung|Areal)\s+(?:von\s+|zu\s+)?)*\d+(?:[.,]\d+)?(?:\s*(?:mm|cm))?(?:\s*(?:[x×]|mal)\s*\d+(?:[.,]\d+)?(?:\s*(?:mm|cm))?){0,2}(?<=m)(?:\s+(?:groß|messend|Durchmesser|Ausdehnung))?"
_TEIL = [("mam", r"(?:(?:MA|Mamillenabstand|Abstand\s+(?:zur|von\s+der)\s+Mamille)\s*:?\s*(?:von\s+)?\d+(?:[.,]\d+)?\s*(?:mm|cm)|\d+(?:[.,]\d+)?\s*(?:mm|cm)\s+"
          r"(?:Mamillenabstand|(?:von|zur|ab)\s+(?:der\s+)?Mamille(?:\s+entfernt)?))"),
         ("ort", r"(?:(?:auf|bei|in|um)\s+)?\d{1,2}(?:[:.]\d\d)?(?:\s*(?:bis|-|–|/)\s*\d{1,2})?\s*Uhr(?:[-\s](?:Position|Stellung|Richtung|Lage))?"),
         ("ort", r"(?:links|rechts|beidseits|bds\.?|oben|unten|außen|innen|lateral|medial|kranial|kaudal|zentral|retromamillär|retroareolär|laterokranial|"
          r"laterokaudal|mediokranial|mediokaudal|präpektoral|axillär|[ou][äi]Q|O[ÄAI]Q|U[ÄAI]Q)"),
         ("mass", _MASS)]


@dataclass
class Lauf:
    """Ein Rendern: Katalog der Datendatei + Klicks."""
    katalog: dict
    klicks: list = field(default_factory=list)
    text: str = ""               # Grundlage vor dem Rechnen (von Hand Geschriebenes)


@dataclass
class Fund:
    zeile: int
    a: int                       # Satz in der Zeile [a, e)
    e: int
    satz: str
    n0: int                      # Wort im Satz
    n1: int
    art: str
    form: str                    # m | f | n | p | x (gebeugt)
    s0: int                      # Abschnitt des Satzes, der zu dieser Auffälligkeit gehört
    s1: int
    mod: str = ""                # mammo | sono | "" = unklar
    abschnitt: int = 0
    seite: str = ""
    uhr: str = ""
    k: int = 0                   # wievielte Auffälligkeit in diesem Satz
    id: str = ""
    folge: list = field(default_factory=list)      # Folgesätze ohne eigene Auffälligkeit („Echoarm.“, „Der Herd ist …“)
    mit: str = ""                # „… mit Verkalkungen“ (steht im Teil der nächsten Auffälligkeit)
    wahl: dict = field(default_factory=dict)
    neu: str = ""
    hinweis: str = ""
    neu_diktiert: bool = False   # Auswahl stammt vom früheren Diktat derselben Auffälligkeit


def norm(s):
    return re.sub(r"[^\wäöüß]+", " ", str(s or "").lower()).strip()


_HERDLAESION = re.compile(r"(?<![\wäöüÄÖÜß-])(rund)?herd(?:(?:el)?[-\s]?l[äei]sion|elesion|el\s+ist\s+schon)(en)?(?![\wäöüÄÖÜß-])(?!\s+ohne\s+Raumforderung)", re.I)


def hoerfehler(ereignisse):
    """„Herdlesion“, „Herdel ist schon“ → „Herdläsion“ (Georg, RH19 31.12.2026) – der Aufrufer prüft: nur Brustuntersuchung."""
    um = lambda t: _HERDLAESION.sub(lambda m: ("Rundherdläsion" if m.group(1) else "Herdläsion") + (m.group(2) or ""), t)  # noqa: E731
    return [dict(e, text=um(e["text"])) if isinstance(e, dict) and e.get("art") in ("diktat", "ersetzen") and isinstance(e.get("text"), str) else e
            for e in ereignisse or []]


def ist_brust(intern, leistungen):
    """Steht im Fall eine Mammographie/Mammasonographie (Titel im Gerüst oder Leistung)?"""
    t = [z[3:] for z in str(intern or "").split("\n") if z.startswith("## ")] + [str((x or {}).get("text") or "") for x in leistungen or []]
    return any(_TITEL.search(x) and not _TITEL_NIE.search(x) for x in t)


def _nr(m):
    return next(i for i in range(len(_WORT)) if m.group(f"w{i}"))


def _nomen(t):
    """Wörter einer Auffälligkeit im Text."""
    return [m for m in _NOMEN.finditer(t) if MEHR.get() or _nr(m) < _WORT_N1]


def _seite(t):
    s = {("links" if x.lower().startswith("link") else "rechts") for x in re.findall(r"(?<![\wäöüß])(?:links|rechts|linke[rnsm]?|rechte[rnsm]?)(?![\wäöüß])", t, re.I)}
    if re.search(r"(?<![\wäöüß])(?:beidseits|bds|beide[rnsm]?)(?![\wäöüß])", t, re.I) or len(s) == 2:
        return "beidseits"
    return s.pop() if s else ""


def _uhr(t):
    m = re.search(r"(\d{1,2})(?:[:.]\d\d)?\s*Uhr", t, re.I)
    return m.group(1) if m else ""


def _stueck(satz, pos):
    """Satzteil zwischen Kommas/„;“ um pos → (a, e)."""
    a = max([m.end() for m in re.finditer(r",(?!\d)|;", satz[:pos])] or [0])
    m = re.search(r",(?!\d)|;", satz[pos:])
    return a, pos + m.start() if m else len(satz)


def _gilt(satz, m, art):
    """Ist das Wort hier eine beschriebene Auffälligkeit (nicht verneint, kein Zustand nach, keine Empfehlung, kein Bezug)?"""
    a, e = _stueck(satz, m.start())
    vor, teil = satz[:m.start()], satz[a:e]
    if _BEZUG.search(vor) or satz.rstrip().endswith(":") or _NEG_NACH.search(satz[m.end():e]) or _EMPF.search(teil):
        return False
    if _NEG_NACH.search(satz[m.end():]) and not _ORT.search(teil):
        return False
    if _DIAGNOSE.search(m.group(0)):
        if _VORGESCHICHTE.search(satz) or _DEUTUNG.search(vor) and not re.search(r"\d\s*(?:mm|cm|Uhr)", teil, re.I):
            return False
        if re.search("karzinom", m.group(0), re.I) and not re.search(r"\d\s*(?:mm|cm|Uhr)", satz, re.I):
            return False
    for rx in (_NEG, _FRUEHER):
        t = [x for x in rx.finditer(vor)]
        if not t:
            continue
        zwischen = vor[t[-1].end():]
        if t[-1].start() >= a or not (_GEGEN.search(zwischen) or _ORT.search(teil) or _ARTIKEL.search(satz[a:m.start()])):
            if not _GEGEN.search(zwischen):
                return False
    if art == "zyste":
        k = _KOMPLEX.search(satz)
        return bool(k) and not _NEG.search(satz[max(0, k.start() - 25):k.start()])
    return True


def _funde_im_satz(satz):
    """→ [(Wort-Anfang, -Ende, Art, Form, Teil-Anfang, Teil-Ende)]."""
    if _ANGABEN.match(satz):
        return []
    alle = [(m, *_WORT[_nr(m)][1:]) for m in _nomen(satz)]
    gut = []
    for m, art, form in alle:
        if not _gilt(satz, m, art):
            continue
        if gut and _DIAGNOSE.search(m.group(0)) and _DEUTUNG.search(satz[:m.start()]):
            continue                              # „Herd …, vereinbar mit Papillom“: die Deutung ist keine zweite Auffälligkeit
        if re.search(r"[Kk]noten$|Blastomschatten", m.group(0)) and re.search(r"(?:zwei|drei|vier|mehrere|multiple|einzelne|[a-zäöüß]{3,}e)\s+$", satz[:m.start()]):
            form = "p"
        gut.append((m, "herd" if art == "zyste" else art, form))
    out = []
    for i, (m, art, form) in enumerate(gut):
        s0 = 0 if not i else out[-1][5]
        s1 = len(satz)
        if i + 1 < len(gut):                      # Grenze: letztes „und/sowie/mit/,“ vor dem nächsten Wort (samt dessen Ort)
            n = gut[i + 1][0].start()
            g = [x for x in re.finditer(r",(?!\d)|;|(?<![\wäöüß])(?:und|sowie|mit)(?![\wäöüß])", satz[m.end():n])]
            ort = [x for x in g if re.search(r"^\s*(?:(?:und|sowie|mit)\s+)?(?:links|rechts|beidseits|ein|eine[rnm]?|weitere)", satz[m.end() + x.start():].lstrip(",; "), re.I)]
            s1 = m.end() + (ort or g)[-1].start() if g else n
        out.append((m.start(), m.end(), art, form, s0, s1))
    return out


# ───────────── Merkmale im diktierten Text ─────────────
def _rx(wert):
    out = []
    for x in [wert.get("adj") or wert.get("nach") or wert.get("mit")] + list(wert.get("syn") or []):
        if x:
            x, ende = (x[:-1], _ENDE[:-1]) if str(x).endswith("*") else (x, _ENDE)
            y = r"\s+".join(re.escape(z) for z in str(x).split())
            out.append((x, re.compile(r"(?<![\wäöüÄÖÜß])(?P<s>" + y + ")(?P<e>" + ende + r")(?![\wäöüÄÖÜß])", re.I)))
    return out


def _mit(f, merkmale):
    """Diktiertes hinter „mit …“, das zur nächsten Auffälligkeit gerechnet ist: nur Begleitendes, nie deren Eigenschaftswörter."""
    return _diktiert(f.mit, [m for m in merkmale if not any(w.get("adj") for w in m["werte"])]) if f.mit else {}


def _merkmale(katalog, mod, art):
    return ((katalog.get(mod) or {}).get(art) or {}).get("merkmale") or []


def _wert(m, wid):
    return next((w for w in m["werte"] if w["id"] == wid), None)


def _diktiert(text, merkmale, nomen=""):
    """→ {merkmal: [(wert, Anfang, Ende, Stamm, Endung)]}; längste Form zuerst, jede Stelle zählt einmal, Verneintes nie."""
    kand = []
    for m in merkmale:
        for w in m["werte"]:
            for x, rx in _rx(w):
                kand += [(t.end() - t.start(), t.start(), t.end(), m["id"], w["id"], t.group("s"), t.group("e"), x) for t in rx.finditer(text)]
    belegt, aus = [], {}
    for _n, a, e, mid, wid, st, en, x in sorted(kand, key=lambda k: (-k[0], k[1])):
        if any(a < e2 and a2 < e for a2, e2 in belegt):
            continue
        belegt.append((a, e))
        vor = re.search(r"(?:nicht|kein\w*|ohne|weder|noch)\s+(?:[a-zäöüß]+\s+)?$", text[:a], re.I)
        if vor and not re.match(r"nicht|kein|ohne", x, re.I):
            continue
        aus.setdefault(mid, []).append((wid, a, e, st, en))
    for m in merkmale:
        for w in m["werte"]:
            if nomen and any(re.fullmatch(n, nomen, re.I) for n in w.get("nomen") or []) and not any(y[0] == w["id"] for y in aus.get(m["id"], [])):
                aus.setdefault(m["id"], []).append((w["id"], None, None, "", ""))
    return aus


# ───────────── Satz bilden ─────────────
_NOM = {"m": "er", "f": "e", "n": "es", "p": "e"}
_DAT = {"m": "em", "n": "em", "f": "er", "p": "en"}


def _endung(f, vor, dik):
    """Beugung der Eigenschaftswörter vor dem Wort: vom diktierten Nachbarn, sonst Artikel/Vorwort; None = unsicher."""
    if dik:
        return dik
    if f.form == "x":
        return "en" if re.search(r"(?<![\wäöüß])(?:eines|des|einem|dem|den|von|mit|bei|zwei|mehreren)\s+(?:[a-zäöüß]+en\s+)*$", vor, re.I) else None
    kette = re.search(r"(?:^|(?<=[\s,]))((?:[a-zäöüß]+(?:er|es|en|em|e),?\s+)*)$", vor)
    adj = re.findall(r"[a-zäöüß]+", kette.group(1)) if kette else []
    fest = {"ein", "eine", "einer", "eines", "einen", "einem", "der", "die", "das", "den", "dem", "des", "diese", "dieser", "dieses", "mehrere", "weitere", "multiple"}
    if adj and adj[-1] not in fest and len(adj[-1]) > 4:
        return re.search(r"(?:er|es|en|em|e)$", adj[-1]).group(0)
    w = (re.findall(r"[A-Za-zÄÖÜäöüß]+", vor.lower()) or [""])[-1]
    if re.search(r"[,.:;]\s*$", vor) or not w:
        return _NOM[f.form]
    if w in ("mit", "bei", "von", "neben", "nach", "aus", "zu", "samt"):
        return _DAT[f.form]
    if w in ("den", "dem", "des", "einem", "einen", "eines", "dieses", "diesem", "diesen") or w in ("einer", "der", "dieser") and f.form == "f" or w in ("die", "diese") and f.form == "p":
        return "en"
    if w in ("der", "die", "das", "dieser", "diese"):
        return "e"
    if f.form == "m" and _VERB.search(vor) and w != "ein":
        return None
    return _NOM[f.form]


def _reihe(l):
    return l[0] if len(l) == 1 else ", ".join(l[:-1]) + " und " + l[-1]


def _gross(s):
    m = re.search(r"[A-Za-zÄÖÜäöüß]", s)
    return s[:m.start()] + s[m.start()].upper() + s[m.start() + 1:] if m and not s[:m.start()].strip() else s


def _klein(s):
    m = re.match(r"\s*([A-ZÄÖÜ])([a-zäöüß]+)", s)
    return s[:m.start(1)] + m.group(1).lower() + s[m.start(1) + 1:] if m else s


def _stichwort(teil, wort, merkmale, dik, weg, neu, f):
    """Reiner Stichwort-Satzteil („Herd links, 2 Uhr, 8 mm, echoarm“) → neu geordnet; None = enthält noch etwas anderes."""
    if re.match(r"\s*mit(?![\wäöüß])", teil, re.I):
        return None
    rest = [(wort[0], wort[1])]
    stellen = {"ort": [], "mass": [], "mam": []}
    w_alt = {(mid, wid): (st, en) for mid, l in dik.items() for wid, a, _e, st, en in l if a is not None}
    rest += [(a, e) for l in dik.values() for _w, a, e, _s, _n in l if a is not None]
    for art, p in _TEIL:
        for m in re.finditer(r"(?<![\wäöüÄÖÜß])(?:" + p + r")(?![\wäöüÄÖÜß])", teil, re.I):
            if not any(m.start() < e and a < m.end() for a, e in rest):
                rest.append((m.start(), m.end()))
                stellen[art].append((m.start(), m.group(0)))
    offen = "".join(" " if any(a <= i < e for a, e in rest) else c for i, c in enumerate(teil))
    if re.sub(r"(?<![\wäöüß])(?:und|mit)(?![\wäöüß])|[\s,.]", "", offen):
        return None
    vor, nach, mit = [], [], []
    for m in merkmale:
        ids = [w for w, *_ in dik.get(m["id"], []) if (m["id"], w) not in weg] + [w for w in neu.get(m["id"], [])]
        for wid in dict.fromkeys(ids):
            w = _wert(m, wid)
            st = w_alt.get((m["id"], wid))
            if st is None and wid not in neu.get(m["id"], []):
                continue                                      # steckt schon im Wort selbst
            if w.get("adj"):
                vor.append((st[0][:1].lower() + st[0][1:] if st else w["adj"]) + _NOM[f.form])
            elif w.get("nach"):
                nach.append(st[0][:1].lower() + st[0][1:] + st[1] if st else w["nach"])
            else:
                mit.append(st[0] + st[1] if st else w["mit"])
    orte = [re.sub(r"^(?=\d)", "auf ", x) if re.search(r"Uhr", x, re.I) else x for _p, x in sorted(stellen["ort"])]
    orte = [x[:1].lower() + x[1:] if x.lower() in ("links", "rechts", "beidseits", "bds", "bds.", "auf", "bei") or re.match(r"(?:Auf|Bei|In|Um)\s", x) else x for x in orte]
    nomen = teil[wort[0]:wort[1]]
    s = " ".join(orte + ([", ".join(vor)] if vor else []) + [_klein(nomen) if nomen.startswith("Knotige") else nomen])
    s += "".join(", " + x for x in nach)
    s += (("," if nach else "") + " mit " + _reihe(mit)) if mit else ""
    for k in ("mam", "mass"):
        s += "".join(", " + (x[:1].lower() + x[1:] if re.match(r"(?:Ca|Etwa|Bis)\b", x) else x) for _p, x in sorted(stellen[k]))
    return s


def _weg_schneiden(teil, a, e):
    """Diktiertes Merkmal aus dem Satz nehmen (nur ersetzt durch anderen Klick) → Text oder None (steht in einer Aufzählung)."""
    vor, nach = teil[:a], teil[e:]
    mit = re.search(r"(?<![\wäöüß])mit\s+$", vor, re.I)
    if re.search(r"(?<![\wäöüß])(?:und|sowie|oder|bis)\s*$", vor, re.I) or re.match(r"\s*(?:und|sowie|oder|bis)(?![\wäöüß])", nach, re.I):
        return None
    vor = vor[:mit.start()] if mit else vor
    t = vor.rstrip() + (" " if re.match(r"\s+[^\s,.;]", nach) or re.match(r"[^\s,.;]", nach) else "") + nach.lstrip()
    if re.search(r",\s*$", vor) and re.match(r"\s*[,.;]|\s*$", nach):
        t = re.sub(r",\s*$", "", vor) + nach.lstrip()
    elif not vor.strip():
        t = re.sub(r"^[\s,]+", "", nach)
    return t


def _einbauen(teil, f, merkmale, neu, allein):
    """Merkmale neu {merkmal: [wert]} in den Satzteil bringen → (Teil, Zusatzsatz, Hinweis)."""
    nomen = teil[f.n0 - f.s0:f.n1 - f.s0]
    wort = (f.n0 - f.s0, f.n1 - f.s0)
    dik = {k: [(w, *((None, None) if a is not None and a < wort[1] and wort[0] < e else (a, e)), s, n) for w, a, e, s, n in v]
           for k, v in _diktiert(teil, merkmale, nomen).items()}      # steckt im Wort selbst („Gefäßverkalkungen“) = keine eigene Stelle
    namen = {m["id"]: m for m in merkmale}
    weg = set()
    for mid in neu:
        ziel = [] if namen[mid].get("mehrfach") else [mid]
        ziel += [x for x in namen[mid].get("statt") or [] if x in namen]
        weg |= {(x, w) for x in ziel for w, *_ in dik.get(x, [])}
    if any(a is None for x, l in dik.items() for w, a, *_ in l if (x, w) in weg):
        return None, "", "steht schon im Wort „" + nomen + "“ – bitte im Text ändern"
    if f.form != "x":
        s = _stichwort(teil, wort, merkmale, dik, weg, neu, f)
        if s is not None:
            return s, "", ""
    # Satz mit Zeitwort, Artikel oder weiteren Angaben: an Ort und Stelle
    marke = "\x00"
    t = teil[:wort[0]] + marke + teil[wort[1]:]                 # das Wort selbst bleibt fest
    ver = lambda p: p if p <= wort[0] else p - (wort[1] - wort[0]) + 1  # noqa: E731
    offen = {k: list(v) for k, v in neu.items()}
    for a, e, mid, wid, en in sorted(((ver(a), ver(e), mid, wid, en) for mid, l in dik.items() for wid, a, e, _s, en in l if (mid, wid) in weg), reverse=True):
        vm, zahl = re.search(r"(?<![\wäöüß])mit\s+$", t[:a], re.I), re.search(r"(?:,|(?<![\wäöüß])(?:und|sowie))\s*$", t[:a]) or re.match(r"\s*(?:und|sowie)\s", t[e:])
        alt, ers = _wert(namen[mid], wid), next((_wert(namen[mid], w) for w in offen.get(mid, []) if not namen[mid].get("mehrfach")), None)
        if ers is not None and alt.get("adj") and ers.get("adj"):
            t = t[:a] + (ers["adj"] if a or not t[:1].isupper() else ers["adj"][:1].upper() + ers["adj"][1:]) + en + t[e:]
            offen.pop(mid)
            continue
        if ers is not None and not alt.get("adj") and not ers.get("adj") and (ers.get("mit") if not vm else ers.get("mit") or not zahl) and not (zahl and not vm and ers.get("nach")):
            t = t[:vm.start() if vm else a] + (("mit " if vm or not zahl else "") + ers["mit"] if ers.get("mit") else ers["nach"]) + t[e:]
            offen.pop(mid)
            continue
        t = _weg_schneiden(t, a, e)
        if t is None or marke not in t:
            return None, "", "steht in einer Aufzählung – bitte im Text ändern"
    vor, nach, mit = [], [], []
    for m in merkmale:
        for w in (_wert(m, x) for x in offen.get(m["id"], [])):
            (vor if w.get("adj") else nach if w.get("nach") else mit).append(w.get("adj") or w.get("nach") or w["mit"])
    i = t.index(marke)
    zusatz_adj = []
    if vor:
        # zusammenhängende diktierte Merkmale direkt vor dem Wort: davor einsetzen
        p, dik_e = i, ""
        d2 = sorted(((a, e, en, k) for k, l in _diktiert(t, merkmale).items() for _w, a, e, _s, en in l if a is not None and e <= i and en), reverse=True)
        for a, e, en, k in d2:
            if t[e:p].strip(" ,") == "":
                dik_e = dik_e or en
                if namen[k].get("vorn"):          # „neu aufgetretene“ bleibt vorne: das Gewählte kommt dahinter
                    break
                p = a
        end = _endung(f, t[:p], dik_e)
        if end is None:
            zusatz_adj = vor
        else:
            ein = ", ".join(x + end for x in vor) + (", " if p < i else " ")
            anfang = not t[:p].strip()
            t = t[:p] + (_gross(ein) if anfang and t[p:p + 1] != marke and t[p:p + 1].isupper() or anfang and f.s0 == 0 else ein) + (_klein(t[p:]) if anfang else t[p:])
    zusatz_rest = bool(nach or mit) and (bool(_VERB.search(teil)) or not allein)
    if (nach or mit) and not zusatz_rest:
        s = t.rstrip()
        punkt = s[-1:] if s[-1:] in ".!?" else ""
        s = s[:len(s) - len(punkt)]
        t = s + "".join(", " + x for x in nach) + (", mit " + _reihe(mit) if mit else "") + punkt
    zusatz = ""
    if zusatz_adj or zusatz_rest:
        grund = {"x": re.sub(r"(?:es|s|en)$", "", nomen)}.get(f.form, nomen)
        kopf = {"m": "Der", "n": "Das", "f": "Die", "p": "Die", "x": "Das" if re.search("adenom|karzinom|papillom|lipom", nomen, re.I) else "Der"}[f.form] + " " + grund
        if not allein:
            kopf += (" " + f.seite if f.seite else "") + (f" auf {f.uhr} Uhr" if f.uhr else "")
        liste = zusatz_adj + (nach if zusatz_rest else [])
        ist = [" sind ", " ist "] if zusatz_adj or not re.match(r"ohne|im\s|nur", (liste or [""])[0]) else [" zeigen sich ", " zeigt sich "]
        zusatz = kopf + ist[f.form != "p"] + _reihe(liste) if liste else ""
        if zusatz_rest and mit:
            zusatz = zusatz + ", mit " + _reihe(mit) if zusatz else kopf + (" zeigen sich mit " if f.form == "p" else " zeigt sich mit ") + _reihe(mit)
        zusatz += "."
    return t.replace(marke, nomen), zusatz, ""


# ───────────── Ablauf ─────────────
def _aehnlich(a, b):
    x, y = set(norm(a).split()), set(norm(b).split())
    return len(x & y) / len(x | y) if x | y else 0.0


def pruefe_katalog(k):
    """Datendatei brauchbar? Falsch aufgebaut = Funktion aus."""
    if not isinstance(k, dict):
        return False
    arten = [a for mod in ("mammo", "sono") for a in (k.get(mod) or {}).values() if isinstance(a, dict)]
    try:
        return bool(arten) and all(m["id"] and m["name"] and m["werte"] and all(w["id"] and w["text"] and sum(bool(w.get(x)) for x in ("adj", "nach", "mit")) == 1
                                   for w in m["werte"]) for a in arten for m in a.get("merkmale") or [])
    except (KeyError, TypeError):
        return False


def vorbereiten(ereignisse, intern, katalog):
    """→ (Ereignisse ohne Klicks, intern, Lauf|None). „fest“ (Befund von Hand geändert = neue Grundlage): der gebildete Satz geht
    zurück auf den diktierten, die Klicks bauen ihn unverändert wieder auf – von Hand Geändertes wird nicht gefunden und bleibt."""
    klicks = [e for e in ereignisse or [] if (e or {}).get("art") == "birads"]
    rest = [e for e in ereignisse or [] if (e or {}).get("art") != "birads"]
    if not katalog or not pruefe_katalog(katalog):
        return rest, intern, None
    for e in klicks:
        a = e.get("anker") or {}
        neu, alt = str(e.get("satz_neu") or ""), str(a.get("satz") or "")
        if e.get("fest") and neu and alt and neu != alt:
            i = intern.find(neu)
            if MEHR.get() and i >= 0 and intern.rfind("\n## ", 0, i) == intern.rfind("\n## Ergebnis", 0, i) >= 0:
                i = -1                      # steht nur noch im Ergebnis: dort nie aufbauen (brust-regeln-0101-n1)
            e["_da"] = i >= 0
            if i >= 0:
                intern = intern[:i] + alt + intern[i + len(neu):]
    return rest, intern, Lauf(katalog, klicks, intern)


def _felder(zeile):
    m = re.match(r"\s*([A-ZÄÖÜ][\wäöüß /-]{3,40}?)\s*:\s*", zeile)
    if not m:
        return None, 0
    n = m.group(1).lower()
    return ("sono" if re.search("sono|ultraschall", n) else "mammo" if re.search("mammogra|tomosynth", n) else "anders"), m.end()


def titel_ohne(leistungen):
    """Befund ohne Untersuchungstitel (Fall eines anderen Arztes ohne Mammo-Gerüst): Titel aus den Leistungen, wenn alle Brust sind."""
    t = [str((x or {}).get("text") or "") for x in leistungen or []]
    return " und ".join(t) if t and all(_TITEL.search(x) and not _TITEL_NIE.search(x) for x in t) else ""


def finden(intern, saetze_fn, diktiert, katalog, anker=(), titel=""):
    """titel = Untersuchung, solange im Text kein Titel steht (titel_ohne). Auffälligkeiten in den diktierten Sätzen der Mammo-/Mammasono-Abschnitte → ([Fund], [(Abschnitt, mod, Satz)] alle Sätze)."""
    zeilen, funde, alle = intern.split("\n"), [], []
    dn = [norm(x) for x in diktiert if norm(x)]
    an = [(norm(a.get("satz")), a) for a in anker if norm(a.get("satz"))]
    klebt, sprech = "", {}
    for x in diktiert:                            # gesprochener Bereich („Sonographie: …“) gilt bis zum nächsten
        fmod, _p = _felder(x)
        klebt = fmod if fmod in ("mammo", "sono") else klebt
        sprech.setdefault(norm(x), klebt)
    nr, sek, absatz, zuletzt = -1, "befund", None, None
    hat = {-1: {"titel": titel, "f": set()}}
    for z in zeilen:                              # welche Bereiche hat der Abschnitt?
        s = z.strip()
        if s.startswith("## ") and s[3:].strip().lower().rstrip(":") not in ("befund", "ergebnis"):
            nr += 1
            hat[nr] = {"titel": s[3:], "f": set()}
        else:
            hat[nr]["f"].add(_felder(z)[0])
    nr = -1
    for i, z in enumerate(zeilen):
        s = z.strip()
        if s.startswith("## "):
            kl = s[3:].strip().lower().rstrip(":")
            if kl in ("befund", "ergebnis"):
                sek = kl
            else:
                nr, titel, sek = nr + 1, s[3:], "befund"
            absatz = zuletzt = None
            continue
        if not s:
            absatz = zuletzt = None
            continue
        if sek != "befund" or s.startswith("⚠") or _ANGABEN.match(s) or not _TITEL.search(titel) or _TITEL_NIE.search(titel):
            continue
        fmod, ab0 = _felder(z)
        if fmod:
            absatz, zuletzt = fmod, None
        h = hat.get(nr) or {"titel": titel, "f": set()}
        nur = "sono" if re.search("sono|ultraschall|brust", titel, re.I) and not re.search("mammogra|tomosynth", titel, re.I) else \
            "mammo" if re.search("mammogra|tomosynth", titel, re.I) and not re.search("sono|ultraschall", titel, re.I) and "sono" not in h["f"] else ""
        for a, e in saetze_fn(z):
            a = max(a, ab0)                       # ohne die Überschrift „Mammographie:“
            satz = kern = z[a:e]
            alle.append((nr, nur or (absatz if absatz in ("mammo", "sono") else ""), satz))
            n = norm(kern)
            if not n:
                continue
            quelle = next((x for x in dn if n == x or n in x or x in n and len(x) > 3), None) \
                or next((x for x in dn if _aehnlich(n, x) >= 0.7), None)
            ank = next((y for x, y in an if x == n), None) or next((y for x, y in an if _aehnlich(x, n) >= 0.5 or _aehnlich(y.get("neu"), n) >= 0.5), None)
            if ank is None and an and MEHR.get():
                ank = _anker_ort(kern, an, norm(intern), nur or absatz)
            if quelle is None and ank is None:
                zuletzt = None
                continue
            treffer = _funde_im_satz(satz)
            if treffer and zuletzt is not None and zuletzt.art == treffer[0][2] and not re.search(r"\d\s*(?:mm|cm|Uhr)", kern, re.I) \
                    and _seite(kern) in ("", zuletzt.seite) \
                    and re.search(r"(?:^|\s)(?:der|die|das|dieser|diese|dieses)\s+(?:[a-zäöüß]+\s+){0,2}$", satz[:treffer[0][0]], re.I):
                zuletzt.folge.append(satz)
                treffer = treffer[1:]             # „Der Herd zeigt Verkalkungen“: die Verkalkungen bekommen ihre eigene Zeile
                if not treffer:
                    continue
            if not treffer:
                if zuletzt is not None and not _nomen(kern) and not _EMPF.search(kern):
                    zuletzt.folge.append(satz)
                    if not zuletzt.mod and _SONO.search(satz):
                        zuletzt.mod = "sono"
                continue
            erster = None
            for k, (n0, n1, art, form, s0, s1) in enumerate(treffer):
                teil = satz[s0:s1]
                mod = nur
                if not mod:
                    mod = "sono" if art == "nonmass" or _SONO.search(teil) else "mammo" if _MAMMO.search(teil) or art in ("asymmetrie", "architektur") else ""
                    gesagt = sprech.get(quelle, "") if quelle else ""
                    if not mod and gesagt and gesagt == absatz:
                        mod = gesagt
                    if not mod and ank and ank.get("mod") in ("mammo", "sono"):
                        mod = ank["mod"]
                x0, x1 = _stueck(satz, n0)
                nah = satz[max(x0, s0):min(x1, s1)]
                f = Fund(i, a, e, satz, n0, n1, art, form, s0, s1, mod, nr, _seite(nah) or _seite(teil) or _seite(kern), _uhr(nah) or _uhr(teil), k)
                if k + 1 < len(treffer) and re.search(r"(?<![\wäöüß])mit\s", satz[n1:treffer[k + 1][0]]):       # „Herd … mit Verkalkungen“: Begleitbefund UND eigene Zeile
                    j = k + 1
                    while j + 1 < len(treffer) and not _ORT.search(satz[treffer[j][1]:treffer[j + 1][0]]):
                        j += 1
                    f.mit = satz[s1:treffer[j][5]]
                funde.append(f)
                erster = f if not k else erster
            zuletzt = erster if len(treffer) == 1 or erster.mit else None
    zahl = {}
    for f in funde:
        b = f"{f.art}|{norm(f.satz)}|{f.k}"
        zahl[b] = zahl.get(b, 0) + 1
        f.id = hashlib.sha256(f"{b}|{zahl[b]}".encode()).hexdigest()[:16]
    return funde, alle


def _zuordnen(funde, klicks, hand=""):
    """Klick → Auffälligkeit: gleiche Kennung, sonst die ähnlichste derselben Art/Seite (nach „Korrigiere …“); sonst verfällt er."""
    ids = {f.id: f for f in funde}
    genannt = {str(e.get("id")) for e in klicks}
    aus = {}
    for e in klicks:
        k = str(e.get("id"))
        if k in ids:
            aus.setdefault(k, ids[k])
        elif k not in aus:
            a = e.get("anker") or {}
            frei = [(max(_aehnlich(a.get("satz"), f.satz), _aehnlich(e.get("satz_neu"), f.satz)), f) for f in funde
                    if f.id not in genannt and f not in aus.values() and f.art == a.get("art") and f.k == int(a.get("k") or 0)
                    and (not a.get("seite") or not f.seite or a["seite"] == f.seite)]
            if MEHR.get() and any(f.mod and f.mod == a.get("mod") for _w, f in frei):      # dieselbe Läsion steht oft in beiden Absätzen
                frei = [x for x in frei if x[1].mod == a["mod"]]
            frei = sorted((x for x in frei if x[0] >= (0.5 if not a.get("uhr") or x[1].uhr == a["uhr"] else 0.7)), key=lambda x: -x[0])
            aus[k] = frei[0][1] if frei and (len(frei) == 1 or frei[0][0] > frei[1][0]) else None
            if aus[k] is None and MEHR.get():
                aus[k] = _neu_diktiert(a, e, [f for f in funde if f.id not in genannt and f not in aus.values() and not (e.get("fest") and f.satz in hand)])
    return aus


def _anker_ort(satz, an, text, absatz):
    """Anker derselben Auffälligkeit (Art, Seite, Ort, Verfahren), wenn ihr alter Satz nicht mehr dasteht."""
    import brust_sprache as sp      # noqa: PLC0415
    o, arten = sp.ort(satz), {x[2] for x in _funde_im_satz(satz)}
    if not o[0] or not o[1]:
        return None
    da = [y for x, y in an if x not in text and y.get("art") in arten and sp.ort(str(y.get("satz") or "")) == o
          and (absatz not in ("mammo", "sono") or not y.get("mod") or y["mod"] == absatz)]
    return da[0] if len(da) == 1 else None


def _neu_diktiert(a, e, funde):
    """Dieselbe Auffälligkeit neu diktiert (gleiche Art, Seite, Quadrant/Uhrzeit, Verfahren): die Auswahl bleibt (brust-regeln-0101-n1)."""
    import brust_sprache as sp      # noqa: PLC0415 – dort wird dieses Modul gebraucht
    alt, mod = sp.ort(str(a.get("satz") or "")), e.get("mod") or a.get("mod")
    if not alt[0] or not alt[1]:
        return None
    da = [f for f in funde if f.art == a.get("art") and sp.ort(f.satz) == alt and (not mod or not f.mod or f.mod == mod)]
    da = [f for f in da if mod and f.mod == mod] or da
    if len(da) != 1:
        return None
    da[0].neu_diktiert = True
    return da[0]


def _wahl_lesen(f, klicks, zu, katalog):
    for e in klicks:
        if zu.get(str(e.get("id"))) is not f:
            continue
        if e.get("fest"):
            alt = str((e.get("anker") or {}).get("satz") or "")
            f.wahl = {str(k): [str(x) for x in v] for k, v in (e.get("wahl") or {}).items() if isinstance(v, list)} \
                if e.get("_da") or str(e.get("satz_neu") or alt) == alt or f.neu_diktiert else {}
            if e.get("mod") in ("mammo", "sono") and not f.mod:
                f.mod = e["mod"]
            continue
        mid, wid = str(e.get("merkmal") or ""), str(e.get("wert") or "")
        if mid == "_mod":
            if wid in ("mammo", "sono"):
                f.mod = wid if e.get("an", True) else ""
                f.wahl = {}
            continue
        m = next((x for x in _merkmale(katalog, f.mod, f.art) if x["id"] == mid), None)
        if m is None or _wert(m, wid) is None:
            continue
        akt = [x for x in f.wahl.get(mid, []) if x != wid]
        if e.get("an"):
            akt = akt + [wid] if m.get("mehrfach") else [wid]
            for x in m.get("statt") or []:
                f.wahl.pop(x, None)
        f.wahl[mid] = akt
        if not akt:
            f.wahl.pop(mid)
    if f.neu_diktiert and f.wahl:       # was neu diktiert ist, geht der alten Auswahl vor
        merkmale = {m["id"]: m for m in _merkmale(katalog, f.mod, f.art)}
        gesagt = _diktiert(f.satz[f.s0:f.s1], list(merkmale.values()), f.satz[f.n0:f.n1])
        f.wahl = {k: v for k, v in f.wahl.items() if k in merkmale and (merkmale[k].get("mehrfach") or k not in gesagt)
                  and not any(x in gesagt for x in merkmale[k].get("statt") or [])}


def _titel(f):
    w = f.satz[f.n0:f.n1]
    return " ".join(x for x in (re.sub(r"(?<=d)(?:es|en)$|(?<=[dnmr])s$", "", w) if f.form == "x" else w, f.seite, f"{f.uhr} Uhr" if f.uhr else "") if x)


_NORMAL_WAS = {"herd": r"(?<![\wäöüß])(?:rund)?(?:herd|läsion|raumforder|knoten)", "kalk": r"kalk|kalzifik", "asymmetrie": r"asymmetri", "architektur": r"architekturstör", "nonmass": r"läsion"}


def pruefzeilen(funde, alle):
    """Normalsatz derselben Seite widerspricht der Auffälligkeit → rote Prüfzeile (Schreibraum), nichts wird geändert."""
    out = []
    for f in funde:
        for nr, mod, satz in alle:
            m = re.search(r"(?<![\wäöüß])(?:ohne|kein\w*)(?![\wäöüß])[^.;]*", satz, re.I)
            if nr != f.abschnitt or satz == f.satz or not m or mod and f.mod and mod != f.mod or not re.search(_NORMAL_WAS[f.art], re.sub(r"(?<!oder\s)(?<!und\s)zystische[rn]?\s+Läsion\w*", "", m.group(0)), re.I) \
                    or re.search(r"ansonsten|im\s+übrigen|sonst|weitere|übrige|\bzusätzlich", satz, re.I):
                continue
            s = _seite(satz)
            if s in ("", "beidseits") or f.seite in ("", "beidseits", s):
                z = f"Prüfen: „{satz.strip().rstrip('.')}“ neben „{_titel(f)}“"
                if z not in out:
                    out.append(z)
    return out


def anwenden(intern, diktiert, lauf, saetze_fn, titel=""):
    """Letzter Schritt des Renderns → (intern, [(alter Satz, neuer Satz)], {"zeilen", "pruef"}). Ergebnis bleibt unberührt."""
    kat = lauf.katalog
    anker = [dict(e.get("anker") or {}, neu=e.get("satz_neu") or "", mod=e.get("mod") or "") for e in lauf.klicks if e.get("fest")]
    funde, alle = finden(intern, saetze_fn, diktiert, kat, anker, titel)
    zu = _zuordnen(funde, lauf.klicks, lauf.text)
    for f in funde:
        _wahl_lesen(f, lauf.klicks, zu, kat)
    zeilen = intern.split("\n")
    geaendert, gruppen = [], {}
    for f in funde:
        gruppen.setdefault((f.zeile, f.a), []).append(f)
    for (i, a), fs in sorted(gruppen.items(), reverse=True):
        satz, zus = fs[0].satz, []
        for f in reversed(fs):
            if not f.wahl:
                continue
            merkmale = _merkmale(kat, f.mod, f.art)
            fremd = _diktiert(" ".join(f.folge), merkmale) if f.folge else {}
            for k, v in _mit(f, merkmale).items():
                fremd.setdefault(k, []).extend(v)
            namen = {m["id"]: m for m in merkmale}
            for mid in list(f.wahl):              # im Folgesatz diktiert („Echoarm.“): dort ändern, nie zwei Angaben nebeneinander
                betrifft = ([] if namen[mid].get("mehrfach") else [mid]) + list(namen[mid].get("statt") or [])
                if any(x in fremd for x in betrifft):
                    f.wahl.pop(mid)
                    f.hinweis = f"„{namen[mid]['name']}“ ist weiter hinten diktiert – bitte dort ändern"
            teil = f.satz[f.s0:f.s1]
            schon = _diktiert(teil, merkmale, f.satz[f.n0:f.n1])
            neu = {k: [w for w in v if w not in {x[0] for x in schon.get(k, []) + fremd.get(k, [])}] for k, v in f.wahl.items()}
            neu = {k: v for k, v in neu.items() if v}
            if not neu:
                continue
            kopf = teil[:len(teil) - len(teil.lstrip())]
            verb = re.match(r"\s*(?:,|und|sowie|mit)?\s*", teil[len(kopf):]).group(0) if f.k else ""
            kopf += verb
            punkt = re.search(r"[.!?]\s*$|\s+$", teil)
            kern = teil[len(kopf):punkt.start() if punkt else len(teil)]
            hinten = teil[len(kopf) + len(kern):]
            g = Fund(**{**f.__dict__, "s0": f.s0 + len(kopf)})
            if verb.strip() == "mit" and not re.search(r"mit\s*$", kern):
                kern, kopf, g.s0 = verb.lstrip(", ") + kern, kopf[:len(kopf) - len(verb.lstrip(", "))], g.s0 - len(verb.lstrip(", "))
            t, z, h = _einbauen(kern, g, merkmale, neu, len(fs) == 1)
            if t is None:
                f.hinweis, f.wahl = h, {k: v for k, v in f.wahl.items() if k not in neu}
                continue
            if not f.k:
                t = _gross(t)
            satz = satz[:f.s0] + kopf + t + hinten + satz[f.s1:]
            if z:
                zus.insert(0, z)
        if zus:
            satz = satz.rstrip() + ("" if satz.rstrip()[-1:] in ".!?" else ".") + " " + " ".join(zus)
        for f in fs:
            f.neu = satz
        if satz != fs[0].satz:
            zeilen[i] = zeilen[i][:a] + satz + zeilen[i][a + len(fs[0].satz):]
            geaendert.append((fs[0].satz, satz))
    aus = []
    for f in funde:
        merkmale = _merkmale(kat, f.mod, f.art)
        if f.mod and not merkmale:
            continue
        z = {"id": f.id, "titel": _titel(f), "satz": f.neu, "mod": f.mod, "hinweis": f.hinweis, "wahl": f.wahl, "merkmale": [],
             "anker": {"satz": f.satz, "art": f.art, "seite": f.seite, "uhr": f.uhr, "k": f.k, **({"mod": f.mod} if MEHR.get() and f.mod else {})}}
        if not f.mod:
            z["bereiche"] = [{"id": k, "text": v} for k, v in MOD_NAME.items() if _merkmale(kat, k, f.art)]
            if not z["bereiche"]:
                continue
        dik = _diktiert(f.satz[f.s0:f.s1], merkmale, f.satz[f.n0:f.n1])
        dazu = list(_diktiert(" ".join(f.folge), merkmale).items())
        dazu += list(_mit(f, merkmale).items())
        for k, v in dazu:
            dik.setdefault(k, []).extend(v)
        for m in merkmale:
            d, w = {x[0] for x in dik.get(m["id"], [])}, f.wahl.get(m["id"], [])
            ersetzt = bool(w) and not m.get("mehrfach") or any(f.wahl.get(x["id"]) for x in merkmale if m["id"] in (x.get("statt") or []))
            z["merkmale"].append({"id": m["id"], "name": m["name"], "haupt": bool(m.get("haupt")), "werte": [
                {"id": x["id"], "text": x["text"], **({"unter": x["unter"]} if x.get("unter") else {}),
                 "an": x["id"] in w or x["id"] in d and not ersetzt, "diktiert": x["id"] in d} for x in m["werte"]]})
        aus.append(z)
    return "\n".join(zeilen), geaendert, {"zeilen": aus, "pruef": pruefzeilen(funde, alle)}


def lage(zeilen, text):
    """Wievielte gleiche Stelle im fertigen Text ist der Satz der Zeile? → zeile["nr"] (die Anzeige sucht damit die Stelle)."""
    pos = {}
    for z in zeilen:
        if z["anker"]["k"] and z["satz"] in pos:
            z["nr"] = pos[z["satz"]] - 1
            continue
        z["nr"] = pos.get(z["satz"], 0)
        pos[z["satz"]] = z["nr"] + 1
    return [z for z in zeilen if text.count(z["satz"]) > z["nr"]]


# ───────────── kaiscribe-mammo-herd-normalsatz-n1 (Georg Riegler 01.01.2027): Normalsätze weichen einem diktierten Herd ─────────────
# Dieselben Auslöser wie die Auswahlzeile, ohne Katalog. Geändert wird nur NICHT Diktiertes (Vorlage, übernommener Vorbefund).
_KEIN_WIDERSPRUCH = re.compile(r"(?<![\wäöüß])(?:ansonsten|im\s+übrigen|sonst\w*|weitere\w*|übrige\w*|zusätzlich\w*|bis\s+auf|abgesehen|außer)(?![\wäöüß])", re.I)
_ORGAN = re.compile(r"axill|haut|(?<![\wäöüß])[ck]utis|mamille|areol|lymph|inspektion|palpation|tastbefund|implantat|prothes|pektoral|pector|thorax|milchg|gefäß|narbe", re.I)
_G_WORT = re.compile(r"(?<![\wäöüß])(?:unauff?ällig\w*|regelrecht\w*|normal\w*|normbefund|o\.\s?B\.?)(?![\wäöüß])", re.I)
_G_SACHE = re.compile(r"auff?älligkeit|besonderheit|malign|(?<!vor)befund|patholog|karzinom|tumor|bösartig", re.I)
_K_HERD = r"(?<![\wäöüß])(?:(?:rund|tumor|raum)?(?:herd|formation)|läsion|raumforder|knoten|tumor|verdichtung|verschattung|solide[rnsm]?(?![\wäöüß]))"
_K_SACHE = {"herd": _K_HERD, "nonmass": _K_HERD, "kalk": r"kalk|kalzifik", "asymmetrie": r"asymmetri", "architektur": r"architektur|distorsion"}
_K_KOPF = re.compile(r"(?<![\wäöüß])(?P<neg>ohne|kein\w*)(?![\wäöüß])(?P<nw>\s+(?:sicher\w*\s+|eindeutig\w*\s+)?(?:Nachweis|Hinweise?n?|Anhalt\w*|Zeichen)(?![\wäöüß])(?:\s+(?:auf|für|von|eine[rs])(?![\wäöüß]))?)?\s+", re.I)
_K_TRENN = re.compile(r"\s*,(?!\d)\s*(?:(?:und|oder|sowie|noch)\s+)?|\s+(?:oder|und|bzw\.?|sowie|noch)\s+", re.I)
_K_ENDE = re.compile(r"(?:\s+(?:nachweisbar|abgrenzbar|erkennbar|sichtbar|darstellbar|vorhanden|nachzuweisen|abzugrenzen|erkennen|beidseits|bds\.?|links|rechts|mammographisch|sonographisch))+\s*$", re.I)
_K_AUSSAGE = re.compile(r"(?<![\wäöüß])(?:frei|zart\w*|intakt\w*|glatt\w*|symmetrisch\w*|ohne|kein\w*)(?![\wäöüß])", re.I)
_FUELL = re.compile(r"(?<![\wäöüß])(?:beidseits|bds\.?|links|rechts|linke[rnsm]?|rechte[rnsm]?|beide[rnsm]?|beiderseits|es|sich|zeigt|zeigen|findet|finden|fand|besteht|bestehen|ergibt|ergeben|ist|sind|derzeit|aktuell|weiterhin|insgesamt|auch|somit|"
                    r"hier|dabei|in|im|an|der|die|das|den|und|sowie|mammographisch\w*|sonographisch\w*|echographisch\w*|mammae|mamma|brüsten?|brust|seiten?|mammographie|mammasonographie|sonographie|bereich)(?![\wäöüß])", re.I)
_G_NOMEN = re.compile(r"(?<![\wäöüß])(?:\w*befund\w*|darstellung|mammogra\w*|\w*sonogra\w*|\w*parenchym\w*|drüsen\w*|mamma|mammae|brust|brüste|struktur\w*|verhältnisse|bild)(?![\wäöüß])", re.I)
_BR_WERT = re.compile(r"(?:(?:mammo|sono)\w*-\s?)?BI-?\s?RADS\b(?:\s*[-:]?\s*(?:Kategorie|Klassifikation|Stufe|Grad|Typ)?)?\s*:?\s*(?:[0-6][abc]?|IV|V|VI|I{1,3})?(?![\wäöüß])(?:\s*(?:beidseits|bds\.?|links|rechts))?", re.I)
_BR_ZEILE = re.compile(r"\s*BI-?\s?RADS\s*:\s*(?P<v>.*?)\s*$", re.I)


def _leer(t):
    return not re.sub(r"[\W_]+", "", _FUELL.sub(" ", t))


def _satzteil_normal(t, seiten, grund):
    """Satzteile ohne Verneinung: „Unauffälliger Befund“, „Regelrechte Darstellung des Drüsenparenchyms“ raus, Beschreibendes bleibt."""
    out = []
    for x in re.split(r"(,(?!\d)\s*|;\s*)", t):
        g = _G_WORT.search(x)
        if not g or not _trifft(x, seiten, grund) or _ORGAN.search(x) or re.match(r"[,;]", x):
            out.append(x)
        elif not (_G_NOMEN.search(x) or _leer(x[:g.start()] + x[g.end():])):
            out.append(_gross(re.sub(r"\s{2,}", " ", x[:g.start()] + x[g.end():].lstrip())) if not x[:g.start()].strip() else x[:g.start()] + x[g.end():].lstrip())
        else:
            out.append("")
    return re.sub(r"(?:[,;]\s*){2,}", ", ", "".join(out))


def _trifft(t, seiten, grund=""):
    s = _seite(t) or grund
    return s in ("", "beidseits") or s in seiten or "beidseits" in seiten


def normal_kuerzen(satz, arten, seiten, grund=""):
    """Nicht diktierter Normalsatz neben einer Auffälligkeit (arten, seiten) → Satz ohne den widersprechenden Teil ("" = ganz weg)."""
    if _KEIN_WIDERSPRUCH.search(satz) or not (_G_WORT.search(satz) or _K_KOPF.search(satz) or re.search(r"(?<![\wäöüß])weder(?![\wäöüß])", satz, re.I)):
        return satz
    punkt = (re.search(r"[.!?]\s*$", satz) or [""])[0].strip()
    t = satz.rstrip()
    t = t[:len(t) - len(punkt)] if punkt else t
    was = re.compile("|".join(sorted({_K_SACHE[a] for a in arten})), re.I)
    satz_s = _seite(satz) if not re.search(r"(?<![\wäöüß])links(?![\wäöüß]).*(?<![\wäöüß])rechts(?![\wäöüß])|(?<![\wäöüß])rechts(?![\wäöüß]).*(?<![\wäöüß])links(?![\wäöüß])", satz, re.I) else ""
    if re.search(r"(?<![\wäöüß])weder(?![\wäöüß])", t, re.I):
        return "" if was.search(t) and not _ORGAN.search(t) and _trifft(t, seiten, grund) else satz
    stueck, pos, geaendert = [], 0, False
    while True:
        m = _K_KOPF.search(t, pos)
        if not m:
            stueck.append(("t", t[pos:]))
            break
        nx = _K_KOPF.search(t, m.end())
        ende = nx.start() if nx else len(t)
        sem = t.find(";", m.end(), ende)
        ende = sem if sem >= 0 else ende
        roh = t[m.end():ende]
        schluss = re.search(r"[\s,]*(?:(?:und|sowie|oder)\s*)?$", roh).start() if nx else len(roh)
        liste, tr, p = [], [], 0                  # Aufzählung hinter „ohne/kein“, endet vor dem nächsten eigenen Satzteil („, Axillen frei“)
        for s in list(_K_TRENN.finditer(roh, 0, schluss)) + [None]:
            e = s.start() if s else schluss
            x = roh[p:e]
            if liste and (_K_AUSSAGE.search(x) or _G_WORT.search(x) or _VERB.search(x) or _EMPF.search(x)):
                break
            liste.append(x)
            tr.append(roh[e:s.end()] if s else "")
            p = s.end() if s else schluss
        else:
            p = schluss
        weiter = m.end() + (p if p >= schluss else p - len(tr[-1]))
        nach = ""
        e_ = _K_ENDE.search(liste[-1])
        if e_:
            liste[-1], nach = liste[-1][:e_.start()], liste[-1][e_.start():]
        trifft = _trifft(t[pos:weiter], seiten, satz_s or grund)
        weg = [trifft and not _ORGAN.search(x) and bool(was.search(x) and not re.match(r"\s*(?:einfache\w*\s+)?zystische\w*\s", x, re.I) or _G_SACHE.search(x) and not re.search(r"befund", x, re.I)
                                                       or re.fullmatch(r"(?:[a-zäöüß]+\s+)*befund\w*\s*", x, re.I)) for x in liste]
        vor = t[pos:m.start()]
        if not any(weg):
            stueck += [("t", vor), ("n", t[m.start():weiter], m)]
        else:
            geaendert = True
            rest = [i for i, w in enumerate(weg) if not w]
            stueck.append(("t", vor))
            if rest:
                neu = [liste[i] for i in rest]
                if weg[0]:                        # „ohne suspekte Herde, Verkalkungen“ → „ohne suspekte Verkalkungen“, nie eine stärkere Aussage
                    adj = re.match(r"(?:[a-zäöüß]+\s+)*", liste[0]).group(0)
                    neu[0] = adj + neu[0] if adj and not re.match(r"[a-zäöüß]", neu[0]) else neu[0]
                    if re.search(r"(?<![\wäöüß])ein\w*\s*$", m.group(0), re.I):      # „Nachweis einer suspekten Herdläsion, einer Architekturstörung“
                        neu[0] = re.sub(r"^\s*ein(?:e[rsnm]?)?\s+", "", neu[0])
                if weg[-1] and re.fullmatch(r"[a-zäöüß]+", neu[-1]):      # „zystischer oder solider Läsionen“ → „zystischer Läsionen“
                    neu[-1] += " " + liste[-1].split()[-1]
                if m.group("nw") or m.group("neg").lower() == "ohne" or not weg[0] \
                        or m.group("neg").lower() == "keine" and re.match(r"[a-zäöüß]+en\s", neu[0]) and re.search(r"en\s*$", neu[0]):
                    bind = next((x for x in reversed(tr) if x.strip(" ,")), " oder ").strip(" ,")
                    stueck.append(("n", m.group(0) + (", ".join(neu[:-1]) + f" {bind} " if len(neu) > 1 else "") + neu[-1] + nach, m))
        pos = weiter
    # Reste zusammensetzen: bloßes „Beidseits“, „Es zeigt sich“ trägt nur mit Inhalt
    out = ""
    for i, x in enumerate(stueck):
        if x[0] == "n":
            kopf = out.strip(" ,;")
            if re.match(r"ohne", x[1], re.I) and (not kopf or _leer(kopf)) and not (i and stueck[i - 1][1].strip(" ,;") == kopf and kopf and not geaendert):
                if not x[2].group("nw"):
                    continue                      # „ohne X“ trägt allein keinen Satz
                out = (kopf + " " if kopf else "") + ("k" if kopf else "K") + "ein" + x[1][4:]
            else:
                out += x[1]
            continue
        neu = _satzteil_normal(x[1], seiten, satz_s or grund)
        if neu != x[1]:
            geaendert = True
            s_ = re.match(r"\s*(beidseits|links|rechts)(?![\wäöüß])", x[1], re.I)
            neu = s_.group(1) + " " if s_ and not neu.strip() and i + 1 < len(stueck) else neu
        out += neu
    if not geaendert:
        return satz
    out = re.sub(r"\s+([,;])", r"\1", re.sub(r"\s{2,}", " ", re.sub(r"(?:[,;]\s*){2,}", ", ", out))).strip(" ,;")
    out = re.sub(r"\s+(?:und|sowie|oder|bei|mit)$", "", re.sub(r"^(?:und|sowie|oder)\s+", "", out))
    return "" if _leer(out) else _gross(out) + punkt


def _br_raus(satz):
    """BI-RADS-Angabe aus einem nicht diktierten Satz nehmen; ACR bleibt."""
    t = _BR_WERT.sub("", satz)
    t = re.sub(r"(?:\s*[,;/]\s*|\s+(?:und|sowie|entsprechend)\s*)(?=[.,;]|$)", "", t)
    t = re.sub(r"^\s*[,;/]\s*", "", re.sub(r"\s{2,}", " ", t)).strip()
    return "" if _leer(t) else t


_GUTARTIG = re.compile(r"(?<![\wäöüß])(?:insuspekt|(?:typisch\s+)?benign|gutartig)", re.I)


def herd_abgleich(intern, saetze_fn, diktiert, erg_diktat=(), grund=None, hand=(), wert=False, ergaenzen=True, titel=""):
    """Diktierte Auffälligkeit → widersprechende Normalsätze derselben Seite und ein übernommener BI-RADS-Wert weichen.
    grund = Gerüst-Text, wenn die Grundlage von Hand geändert ist (nur dessen Sätze dürfen weichen); hand = eingefügte Sätze;
    wert = BI-RADS diktiert; ergaenzen = Herd ins Ergebnis, wenn er dort fehlt. → (intern, [neue Zeilen], ausgelöst, Wert fehlt)"""
    dn, en = [norm(x) for x in diktiert if norm(x)], {norm(x) for x in erg_diktat if norm(x)}
    if not intern.strip() or not dn and grund is None:
        return intern, [], False, False
    ohne_kopf = {norm(re.sub(r"^\s*(?:[A-ZÄÖÜ][\wäöüß /-]{3,40}?\s*(?::|Doppelpunkt)\s*|(?:erstens|zweitens|drittens|viertens|fünftens)[\s,:]*)+", "", str(x))) for x in diktiert}
    zu = {norm(x) for h in hand or () for y in str(h).split("\n") for x in [y] + [y[max(a, _felder(y)[1]):e] for a, e in saetze_fn(y)]} - {""}
    gn = None if grund is None else {norm(y[max(a, _felder(y)[1]):e]) for y in grund.split("\n") for a, e in saetze_fn(y)}
    zeilen, bloecke, akt = intern.split("\n"), [], None
    akt = {"titel": titel, "z": [], "k": None}
    bloecke.append(akt)
    for z in zeilen:
        kl = z.strip()[3:].strip().lower().rstrip(":") if z.strip().startswith("## ") else ""
        if kl and kl not in ("befund", "ergebnis"):
            akt = {"titel": z.strip()[3:], "z": []}
            bloecke.append(akt)
        akt["z"].append(z)
    neue, aus, fehlt, out = [], False, False, []
    for b in bloecke:
        if not _TITEL.search(b["titel"]) or _TITEL_NIE.search(b["titel"]):
            out += b["z"]
            continue
        saetze, sek = [], "befund"                # [Zeile, Anfang, Ende, Abschnitt, Satz, Seite der Zeile]
        for i, z in enumerate(b["z"]):
            s = z.strip()
            if s.startswith("## "):
                sek = "ergebnis" if s[3:].strip().lower().startswith("ergebnis") else "befund"
                continue
            if not s or s.startswith("⚠") or _ANGABEN.match(s):
                continue
            ab0 = max(_felder(z)[1], (re.match(r"\s*\d+\.\s+", z) or re.match("", z)).end())
            zs = _seite(z[:ab0]) or _seite((re.match(r"\s*(?:\w+\s+)?(?:links|rechts|linke\w*|rechte\w*)(?:\s+\w+)?\s*:", z, re.I) or [""])[0])
            saetze += [(i, max(a, ab0), e, sek, z[max(a, ab0):e], zs) for a, e in saetze_fn(z) if e > ab0]
        im_text = {norm(x[4]) for x in saetze}

        def dikt(n, art):
            """Steht der Satz so im Diktat? Im Ergebnis zählt nur, was für das Ergebnis diktiert ist."""
            if n in zu or gn is not None and n not in gn:
                return True
            if art == "ergebnis" and n not in dn:
                return n in en or any(n in x for x in en)
            return n in dn or n in ohne_kopf or any(n in x and not any(y and y != n and n in y and y in x for y in im_text) for x in dn)
        funde = []
        for i, a, e, art, s, zs in saetze:
            n = norm(s)
            if art != "befund" and any(x[3] == "befund" and norm(x[4]) == n for x in saetze):
                continue
            q = n and (n in dn or any((n in x or x in n) and min(len(n), len(x)) > 3 for x in dn) or any(_aehnlich(n, x) >= 0.7 for x in dn))
            for n0, _n1, kind, _form, s0, s1 in _funde_im_satz(s) if q else []:
                x0, x1 = _stueck(s, n0)
                if MEHR.get() and _GUTARTIG.search(s[x0:x1]):
                    continue                      # „insuspekte Verkalkungen“: kein Anlass, den übernommenen Wert zu leeren
                funde.append((kind, _seite(s[max(x0, s0):min(x1, s1)]) or _seite(s[s0:s1]) or _seite(s) or zs, s, art,
                              bool(re.search(r"(?:^|\s)(?:der|die|das|dieser|diese|dieses)\s+(?:[a-zäöüß]+\s+){0,2}$", s[:n0], re.I))))
        hand_herd = gn is not None and any(norm(x[4]) not in gn and _funde_im_satz(x[4]) for x in saetze)
        if not funde:
            if hand_herd and not any(re.search(r"BI-?\s?RADS\W*[0-6IV]", z, re.I) for z in b["z"]):
                fehlt = True
            out += b["z"]
            continue
        aus = True
        genannt = {k: {f[1] for f in funde if f[0] == k and f[1]} for k, *_ in funde}
        alt_herd = gn is not None and any(norm(x[4]) not in gn and norm(x[4]) not in dn and not any(norm(x[4]) in y for y in dn) and _funde_im_satz(x[4]) for x in saetze)
        wert_bleibt = wert or alt_herd            # von Hand geänderte Grundlage mit Herd: der Wert dort ist gesetzt, nicht übernommen
        gz = {z.strip() for z in (grund or "").split("\n")}
        z_neu = list(b["z"])
        for i, a, e, art, s, zs in sorted(saetze, key=lambda x: (-x[0], -x[1])):
            z = z_neu[i]
            if _BR_ZEILE.match(z):
                if not wert_bleibt and (grund is None or z.strip() in gz):
                    z_neu[i] = None
                continue
            if re.match(r"\s*ACR\s*:", z, re.I) or dikt(norm(s), art):
                continue
            t = s
            if not wert_bleibt and _BR_WERT.search(t):
                t = _br_raus(t)
            for kind, seiten in genannt.items():
                t = normal_kuerzen(t, [kind], seiten, zs) if t and not _ORGAN.search(z[:_felder(z)[1]]) else t    # „Inspektion und Palpation: …“ bleibt
            if t != s:
                z_neu[i] = (z[:a] + t + (z[e:] if t else z[e:].lstrip())).rstrip()
                if t:
                    neue.append(t)
                kopf = z_neu[i][:_felder(z_neu[i])[1]] or (re.match(r"\s*\d+\.\s*", z_neu[i]) or [""])[0]
                if not z_neu[i].strip() or z_neu[i].strip() in (kopf.strip(), "-") or _felder(z_neu[i] + " x")[1] >= len(z_neu[i].rstrip()) and z_neu[i].rstrip().endswith(":"):
                    z_neu[i] = None
        z_neu = [z for z in z_neu if z is not None]
        erg = next((i for i, z in enumerate(z_neu) if z.strip().lower().rstrip(":") == "## ergebnis"), None)
        if ergaenzen and not en and not any(f[3] == "ergebnis" for f in funde):
            da = [z for z in z_neu[erg + 1:] if z.strip()] if erg is not None else []
            da_f = {(k, _seite(z)) for z in da for _a, _b, k, *_ in _funde_im_satz(z)}
            dazu = list(dict.fromkeys(f[2] for f in funde if not f[4] and (f[0], _seite(f[2])) not in da_f
                                      and not any(norm(f[2]) in norm(z) or _aehnlich(f[2], z) >= 0.6 for z in da)))
            if dazu:
                if erg is None:
                    while z_neu and not z_neu[-1].strip():
                        z_neu.pop()
                    z_neu += ["", "## Ergebnis"]
                    erg = len(z_neu) - 1
                w = next((i for i in range(erg + 1, len(z_neu)) if re.match(r"\s*(?:ACR|BI-?\s?RADS)\s*:", z_neu[i], re.I)), None)
                w = w if w is not None else max([erg] + [i for i in range(erg + 1, len(z_neu)) if z_neu[i].strip()]) + 1
                dazu = [_gross(x) for x in dazu]
                z_neu[w:w] = dazu
                neue += dazu
        text = "\n".join(z_neu)
        if "## Ergebnis" in text and not text.split("## Ergebnis", 1)[1].strip():
            z_neu = text.split("## Ergebnis", 1)[0].rstrip().split("\n") + [""]
        z_neu = re.sub(r"(?<=## Befund\n)\n+(?=[^\s#])", "", re.sub(r"\n{3,}(?=\S)", "\n\n", "\n".join(z_neu).rstrip("\n"))).split("\n") + [""] * (len(b["z"]) - len("\n".join(b["z"]).rstrip("\n").split("\n")))
        if not wert and not any(re.search(r"BI-?\s?RADS\W*[0-6IV]", z, re.I) for z in z_neu if not z.strip().startswith("⚠")):
            fehlt = True
        out += z_neu
    return "\n".join(out), neue, aus, fehlt
