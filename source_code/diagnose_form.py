"""Form der Diagnose im Ergebnis (kaiscribe-unsichere-diagnosen-n1, Georg Riegler 28.12.2026 14:17–17:08; nur Übung, nur rg).

Schlussregel, kein KI-Schritt: die Beschreibung steht nur im Befund, im Ergebnis steht die Diagnose in ihrer festgelegten Form
  A „Bild wie bei …“ · B „Suspekt auf das Vorliegen …“ · C „Kompatibel mit …“ · D die Diagnose selbst.
- „wie bei“ diktiert → immer „Bild wie bei …“, auch bei Diagnosen ohne Gruppe und bei bestätigten Ergebnissätzen (Infiltrat ausgenommen).
- Etwas anderes diktiert (V. a., DD, bekannt, Zustand nach, Verneinung, Verlauf …) → bleibt wörtlich.
- Diagnose in keiner Gruppe → wie diktiert. Einzahl/Mehrzahl, Seite, Grad, Maß nur aus dem Diktat.
- Nur Sätze aus dem aktuellen Diktat: Vorbefund, Senf und von Hand Geändertes bleiben.
- Eine Zeile der Wortlautliste, die Georg nach STICHTAG geändert hat, geht der Tabelle vor.
- Was sich nicht sicher zerlegen lässt, bleibt wie diktiert (Prüfhinweis neben dem Befund).
Beugung: Geschlecht und Endungen stehen je Name in TABELLE. Ohne befund_texte.QUELLE (Ordi, kp) geschieht nichts.
Tests: tests/offline/test_diagnose_form.py, Soll-Fälle UD-*."""
from __future__ import annotations

import re

import befund_texte as bt

_K = re.I
STICHTAG = "2026-12-28T17:08"


class Diagnose:
    """Ein Name einer Diagnose. sg/pl = Muster des Hauptworts, gen/dpl = Endung im Genitiv Einzahl bzw. Dativ Mehrzahl,
    adj = Eigenschaftswort, das zum Namen gehört, wo = muss im selben Satzteil stehen, titel = nur in dieser Untersuchung."""

    def __init__(self, id_, gruppe, sg, genus, gen="", pl="", dpl="", adj="", wo="", titel="", paarig=False, artikel=True, fest=""):
        self.id, self.gruppe, self.genus, self.gen, self.dpl, self.paarig, self.artikel, self.fest = id_, gruppe, genus, gen, dpl, paarig, artikel, fest
        v, n = r"(?<![\wäöüß-])", r"(?![\wäöüß]|-\w)"
        self.sg = re.compile(v + f"(?P<n>{sg})(?:{gen or '(?!)'})?" + n, _K) if sg else None
        self.pl = re.compile(v + f"(?P<n>{pl})(?:{dpl or '(?!)'})?" + n, _K) if pl else None
        self.adj, self.wo, self.titel = (re.compile(x, _K) if x else None for x in (adj, wo, titel))


D_ = Diagnose
_LUNGE = r"lunge|pulmonal|(?:ober|mittel|unter)(?:lappen|feld)|hil[äu]"
_KNOCHEN = r"(?:LWK|BWK|HWK|SWK)|wirbel|knochen|knöchern|ossär|becken|femur|humerus|tibia|rippe|sa[kc]rum|os\s+il|skelett|schädel"
_NIERE = r"niere|renal"
TABELLE = (
    # A – „Bild wie bei …“
    D_("pneumonie", "A", r"(?:My[ck]oplasmen|Virus|COVID(?:[\s-]?19)?|Corona(?:virus)?|SARS-CoV-2)[\s-]?pneumonie", "f", pl=r"(?:My[ck]oplasmen|Virus|COVID(?:[\s-]?19)?)[\s-]?pneumonien"),
    D_("pneumonie", "A", r"Pneumonie(?=\s+durch\s+(?:My[ck]oplasmen|Viren|COVID))", "f"),
    D_("pneumonie", "A", r"Pneumonie", "f", pl="Pneumonien", adj=r"^viral"),
    D_("tuberkulose", "A", r"(?:Lungen|Miliar)?-?tuber[kc]ulose|Tbc", "f"),
    D_("sarkoidose", "A", r"(?:Lungen)?sar[kc]oidose", "f"),
    D_("sarkoidose", "A", r"(?:Morbus|M\.)\s+Boeck", "m"),
    D_("lungenfibrose", "A", r"Lungenfibrose", "f", pl="Lungenfibrosen"),
    D_("lungenfibrose", "A", r"Fibrose", "f", adj=r"^(?:pulmonal|interstitiell)"),
    D_("lungenfibrose", "A", r"(?:Lungen)?-?(?:erkrankung|gerüsterkrankung)", "f", pl=r"(?:Lungen)?-?(?:erkrankungen|gerüsterkrankungen)", adj=r"^interstitiell"),
    D_("lungenfibrose", "A", r"Fibrose", "f", titel=r"thorax|lunge"),
    D_("silikose", "A", r"Sili[kc]ose|Asbestose", "f"),
    D_("perikarderguss", "A", r"(?:Peri[kc]ard|Herzbeutel)-?ergu(?:ss|ß)", "m", "es", pl=r"(?:Peri[kc]ard|Herzbeutel)-?ergüsse", dpl="n"),
    D_("stauung", "A", r"Lungenstauung", "f"),
    D_("stauung", "A", r"Stauung", "f", adj=r"^(?:kardio-?)?pulmonal(?:venös)?"),
    D_("stauung", "A", r"Stauung", "f", titel=r"thorax|lunge"),
    D_("bronchitis", "A", r"(?:Peri)?bronchitis", "f"),
    D_("sakroiliitis", "A", r"Sa[kc]roiliitis", "f", pl="Sa[kc]roiliitiden", paarig=True),
    D_("bechterew", "A", r"(?:Morbus|M\.)\s+Bechterew", "m"),
    D_("bechterew", "A", r"Spondylitis", "f", adj=r"^ankylosierend"),
    D_("bechterew", "A", r"Spondylitis\s+ankylosans", "f"),
    D_("arthritis", "A", r"Arthritis", "f", adj=r"^rheumatoid", paarig=True),
    D_("arthritis", "A", r"Psoriasis-?\s?arthritis|Arthritis\s+psoriatica", "f", paarig=True),
    D_("gicht", "A", r"Gicht(?:arthropathie|arthritis)?|Arthritis\s+urica", "f", paarig=True),
    D_("osteomyelitis", "A", r"Osteomyelitis", "f", paarig=True),
    D_("spondylodiszitis", "A", r"(?:Spondylo)?dis[zck]+itis", "f", pl=r"(?:Spondylo)?dis[zck]+itiden"),
    D_("hueftkopfnekrose", "A", r"(?:Hüft|Femur)-?kopfnekrose", "f", pl=r"(?:Hüft|Femur)-?kopfnekrosen", paarig=True),
    D_("hueftkopfnekrose", "A", r"Nekrose(?=\s+de[sr]\s+(?:(?:rechten|linken)\s+)?(?:Hüft|Femur)-?kopf)", "f", paarig=True),
    D_("forestier", "A", r"(?:Morbus|M\.)\s+Forestier(?:\s+\(DISH\))?", "m"),
    D_("forestier", "A", r"DISH", "f"),
    D_("forestier", "A", r"Skeletth?yperostose", "f", adj=r"diffus|idiopathisch"),
    D_("chondrokalzinose", "A", r"Chondro[kc]al[zc]inose", "f", paarig=True),
    D_("cholezystitis", "A", r"Chole[zc]ystitis", "f"),
    D_("appendizitis", "A", r"Appendi[zc]itis", "f"),
    D_("thyreoiditis", "A", r"(?:(?:Hashimoto|Immun|Autoimmun)-?)?thyreoiditis(?:\s+(?:Hashimoto|de\s+Quervain))?", "f"),
    D_("leberzirrhose", "A", r"Leber[zc]irrhose|Cirrhosis\s+hepatis", "f"),
    D_("vaskulitis", "A", r"(?:Großgefäß)?vas[kc]ulitis|Riesenzell-?arteriitis|Arteriitis\s+temporalis|Takayasu-Arteriitis", "f", pl=r"Vas[kc]ulitiden"),
    D_("refluxoesophagitis", "A", r"Reflux-?(?:ö|oe)sophagitis", "f"),
    D_("partialruptur", "A", r"(?:Partial|Teil)-?ruptur", "f", pl=r"(?:Partial|Teil)-?rupturen", wo=r"sehne|rotatorenmanschette|(?:supra|infra)spinatus|subs[ck]apularis|bizeps|biceps|achilles",
       titel=r"sono|ultraschall", paarig=True),
    D_("achalasie", "A", r"Achalasie", "f"),
    D_("pankreatitis", "A", r"Pan[kc]reatitis", "f"),
    D_("divertikulitis", "A", r"(?:Sigma)?diverti[kc]ulitis", "f"),
    D_("ansatztendinose", "A", r"Ansatztendinose(?=\s+am\s+Tuberculum)", "f", paarig=True),     # bestätigter Satz der Wortlautliste
    # B – „Suspekt auf das Vorliegen …“
    D_("lungenmetastasen", "B", r"Lungenmetastase|Lungenfilia", "f", pl=r"Lungenmetastasen|Lungenfiliae"),
    D_("lungenmetastasen", "B", r"Metastase", "f", pl=r"Metastasen", adj=r"^(?:pulmonal|intrapulmonal)"),
    D_("lungenmetastasen", "B", r"Metastase(?=\s+(?:in|im)\s)", "f", pl=r"Metastasen(?=\s+(?:in|im)\s)", wo=_LUNGE),
    D_("bronchuskarzinom", "B", r"Bronch(?:us|ial)-?[kc]ar[zc]inom|Lungen-?[kc]ar[zc]inom", "n", "s", pl=r"(?:Bronch(?:us|ial)|Lungen)-?[kc]ar[zc]inome", dpl="n"),
    D_("nierentumor", "B", r"Nierentumor", "m", "s", pl=r"Nierentumore", dpl="n", paarig=True),
    D_("nierentumor", "B", r"Tumor(?=\s+(?:de[rn]|in\s+der|an\s+der)\s+(?:(?:rechten|linken)\s+)?Niere)", "m", "s", pl=r"Tumore(?=n?\s+(?:de[rn]|in\s+der|an\s+der)\s+(?:(?:rechten|linken)\s+)?Niere)", dpl="n", paarig=True),
    D_("knochenmetastasen", "B", r"(?:Knochen|Wirbelkörper|Skelett)-?metastase", "f", pl=r"(?:Knochen|Wirbelkörper|Skelett)-?metastasen"),
    D_("knochenmetastasen", "B", r"Metastase", "f", pl="Metastasen", adj=r"^(?:ossär|knöchern|osteolytisch|osteoblastisch)"),
    D_("knochenmetastasen", "B", r"Metastase(?=\s+(?:in|im|am|an|des|der)\s)", "f", pl=r"Metastasen(?=\s+(?:in|im|am|an|des|der)\s)", wo=_KNOCHEN),
    D_("knochentumor", "B", r"Knochentumor", "m", "s", pl="Knochentumore", dpl="n", paarig=True),
    # C – „Kompatibel mit …“
    D_("mediastinaltumor", "C", r"Mediastinaltumor", "m", "s", pl="Mediastinaltumore", dpl="n"),
    D_("mediastinaltumor", "C", r"Tumor", "m", "s", pl="Tumore", dpl="n", adj=r"^mediastinal"),
    D_("mediastinaltumor", "C", r"Tumor(?=\s+(?:im|des)\s+(?:\w+\s+)?Mediastinum)", "m", "s"),
    D_("leberhaemangiom", "C", r"Leberhäm?angiom", "n", "s", pl="Leberhäm?angiome", dpl="n"),
    D_("leberhaemangiom", "C", r"Häm?angiom", "n", "s", pl="Häm?angiome", dpl="n", wo=r"leber|segment"),
    D_("lebermetastasen", "C", r"Lebermetastase|Leberfilia", "f", pl="Lebermetastasen|Leberfiliae"),
    D_("lebermetastasen", "C", r"Metastase", "f", pl="Metastasen", adj=r"^(?:hepatisch|intrahepatisch)"),
    D_("lebermetastasen", "C", r"Metastase(?=\s+(?:in|im|der)\s)", "f", pl=r"Metastasen(?=\s+(?:in|im|der)\s)", wo=r"leber|segment"),
    D_("angiomyolipom", "C", r"(?:Nieren-?)?angiomyolipom", "n", "s", pl="(?:Nieren-?)?angiomyolipome", dpl="n", paarig=True),
    D_("crps", "C", r"(?:CRPS|(?:Morbus|M\.)\s+Sudeck)(?:\s*\((?:(?:Morbus|M\.)\s+Sudeck|CRPS)\))?", "n", artikel=False, fest="CRPS (Morbus Sudeck)", paarig=True),
    # D – die Diagnose selbst
    D_("gallenblasenpolyp", "D", r"Gallenblasen-?polyp", "m", "en", pl="Gallenblasen-?polypen"),
    D_("inguinalhernie", "D", r"(?:Inguinal|Leisten)-?hernie", "f", pl="(?:Inguinal|Leisten)-?hernien", paarig=True),
    D_("lipom", "D", r"Lipom", "n", "s", pl="Lipome", dpl="n"),
    D_("pronator", "D", r"Pronator(?:-|\s+)teres(?:-|\s+)Syndrom", "n", "s", paarig=True),
    D_("tos", "D", r"Thoracic(?:-|\s+)Outlet(?:-|\s+)Syndrom", "n", "s", paarig=True),
    D_("neurom", "D", r"(?:Morton-?\s?)?neurom", "n", "s", pl="(?:Morton-?\s?)?neurome", dpl="n"),
    D_("paget", "D", r"(?:Morbus|M\.)\s+Paget", "m"),
    D_("stressfraktur", "D", r"(?:Stress|Ermüdungs)-?fraktur", "f", pl="(?:Stress|Ermüdungs)-?frakturen", paarig=True),
    D_("scheuermann", "D", r"(?:Morbus|M\.)\s+Scheuermann", "m"),
)

# ───────────────────────────── „etwas anderes diktiert“ ─────────────────────────────
_V, _N = r"(?<![\wäöüß])", r"(?![\wäöüß])"
_UNSICHER = r"v\.?\s?a\.?(?=\s)|verdacht\w*|verdächtig\w*|dd|differen[tz]\w*|suspekt\w*|kompatibel|vereinbar\w*|passend\w*|fraglich\w*|(?:kein\w*|ohne)\s+(?:\w+\s+)?(?:hinweis\w*|nachweis|anhalt|zeichen)|ausschlu\w+"
_ERBT = re.compile(_V + f"(?:{_UNSICHER})" + _N, _K)              # gilt auch für die weiteren Glieder der Aufzählung
_ANDERS = re.compile(
    _V + f"(?:{_UNSICHER}|(?:vor)?bekannt\\w*|gesichert\\w*|histolog\\w*|biopt\\w*|biopsie\\w*|zustand\\s+nach|status\\s+post|st\\.\\s?p\\.?|z\\.\\s?n\\.?|möglich\\w*|eventuell\\w*|"
    r"evtl\.?|vermutlich\w*|wahrscheinlich\w*|ehesten|eher|unklar\w*|hinweis\w*|nachweis(?!bar)\w*|zeichen|aspekt\w*|bild|anmutend\w*|typisch\w*|im\s+sinne|im\s+rahmen|kein\w*|ohne|nicht|"
    r"nie|ausgeschlossen|rückgebildet\w*|rückbildung|(?:re|pro)gredien\w*|unverändert\w*|(?:größen|befund)?-?(?:stationär|konstan)\w*|(?:im\s+)?verlauf\w*|vor(?:untersuchung|aufnahme|befund)\w*|"
    r"vergleich\w*|(?:ab|aus)geheilt\w*|verheilt\w*|alte[rsn]?|ehemalig\w*|stattgehabt\w*|behandelt\w*|operiert\w*|therapiert\w*|neu(?:e[rsn]?|\s+aufgetreten\w*)?|"
    r"(?:zu|ab)nehmend\w*|(?:zu|ab)nahme|kontroll\w*|falls|oder\s+doch)" + _N, _K)
_ZUSAMMENHANG = re.compile(_V + r"(?:bei|nach|mit|durch|wegen|aufgrund|infolge|für|auf|zu[rm]?|als|gegen)\s+(?:(?:eine[rmsn]?|de[rmsn])\s+)?(?:[a-zäöüß-]+\s+)*$", _K)
_WIE = re.compile(_V + r"wie\s+(bei[m]?)\s+", _K)
_WIE_NICHT = re.compile(r"^(?:(?:de[rmn]|eine[rmn]?|unsere[rmn]?|seine[rmn]?|ihre[rmn]?)\s+)?(?:letzte\w*|frühere\w*|vor\w*|vergleich\w*|zuletzt|dort|hier|oben|heute|damals|aufnahme\w*|untersuchung\w*|"
                        r"patient\w*|kind\w*|jugendlich\w*|adipos\w*|raucher\w*|infiltrat\w*|v\.\s?a\.|verdacht\w*|dd\b|zustand\s+nach|status\s+post|st\.\s?p\.|z\.\s?n\.|bekannt\w*|fraglich\w*|möglich\w*)", _K)
_VORSATZ = re.compile(r"^(?:(?P<w>bild\s+wie\s+bei)|(?P<b>suspekt\s+auf\s+das\s+vorliegen)|(?P<c>kompatibel\s+mit)|(?P<v>verdacht\s+auf|v\.\s?a\.)|(?P<z>zeichen|bild)|(?P<o>(?:es\s+)?(?:zeigt|zeigen|findet|finden)\s+sich|es\s+bestehe?n?t?))\s+(?:(?:eine[rsmn]?|ein|von|de[rs])\s+)?", _K)

# Beschreibung (steht nur im Befund) und eigener Befund (geht im Ergebnis nie verloren)
_BESCHR = re.compile(
    r"verdichtung|verschattung|aufhellung|raumforderung|rundherd|(?<![a-zäöüß])herde?(?![a-zäöüß])|läsion|struktur|zeichnung|verkalkung|erosion|usur|sklerosierung|verdickung|verbreiterung|"
    r"verschmälerung|erweiterung|echogenität|echoarm|echoreich|unregelmäßig|kontur|entkalkung|mineralis|destruktion|osteoly|auflockerung|ausziehung|formation|flüssigkeit|schwellung|"
    r"aufweitung|abflachung|spreizung|umverteilung|verlagerung|vaskularisation|deformierung|defekt|saum|weichteildicht|milchglas|trübung|konsolidier|elevation|periost|unterbrechung|"
    r"rissbildung|vorwölbung|unschärfe|einengung|dilat|wandstarr|kerley|ödem|vergröber|vermehrung|ossifikation|verknöcherung|osteophyt|spangenbildung|ankylos", _K)
_EIGEN = re.compile(
    r"(?<!skler)(?<!nekr)(?<![a-zäöüß])[\wäöüß-]*(?:(?<!skler)(?<!ankyl)osen?|itis|itiden|ergu(?:ss|ß)|ergüsse|fraktur(?:en)?|hernien?|megalie|syndrom|ruptur(?:en)?|ektasien?|zysten?|lithiasis|emphysem|thorax|"
    r"aszites|stenosen?|prothesen?|tep|konkremente?|hämatom|karzinome?|tumor(?:en|e)?|metastasen?|luxation|listhese|infiltrate?|atelektasen?|steatosis|struma|polyp(?:en)?|adenome?|ganglion|sporn|"
    r"lipome?|angiome?|myome?|neurome?|stauung|nekrosen?)(?![a-zäöüß])", _K)
_ALLGEMEIN = re.compile(r"^(?:bild|befunde?|aspekt|zeichen|veränderung(?:en)?|zustand|situation|konstellation|darstellung|gesamtbild)$", _K)
_VERB = re.compile(_V + r"(?:ist|sind|wird|werden|zeigt|zeigen|besteht|bestehen|liegt|liegen|findet|finden|nachweisbar|sichtbar|vor)" + _N, _K)
_OHNE_SEITE = re.compile(r"thorax|lunge|abdom|oberbauch|unterbauch|wirbels|\b[HBL]WS\b|schädel|gesicht|schilddr|ösoph|oesoph|schluck", _K)
_WIRBEL = re.compile(r"(?<!\w)(?:HWK|BWK|LWK|SWK|Th|C|L|S)\s?\d{1,2}(?:\s?[/-]\s?(?:HWK|BWK|LWK|SWK|Th|C|L|S)?\s?\d{1,2})?(?!\w)")
_PRAEP = re.compile(r"^(?:im|in|am|an|auf|unter|über|hinter|vor|neben|zwischen|rechts|links|beidseits|bds\.?)$", _K)
_BIND = {"und", "bis", "sowie", "sehr", "teils", "teilweise", "ca.", "x", "×", "mm", "cm"}
_KEIN_ADJ = {"mit", "bei", "durch", "als", "wie", "nach", "auf", "im", "in", "am", "an", "für", "zu", "zur", "zum", "von", "vom", "des", "der", "die", "das", "dem", "den", "oder", "sich", "aber",
             "jedoch", "neben", "ohne", "kein", "keine", "nicht", "aus", "um", "über", "unter"}
_FUELL = {"doch", "also", "nun", "somit", "insgesamt", "dies", "das", "nur", "so", "hier", "sonst", "ansonsten", "daher", "am", "ehesten"}
UNKLAR = "Ergebnis: Form der Diagnose nicht eindeutig: „{s}“ – steht wie diktiert, bitte prüfen"
SEITE = "Ergebnis: Gilt „{x}“ auch für „{s}“? – bitte prüfen"


def _gross(t):
    return t[:1].upper() + t[1:]


def _norm(s):
    return re.sub(r"\s+", " ", re.sub(r"^\s*\d{1,2}\.\s+(?=\D)", "", s or "")).strip().rstrip(".!").strip().lower()


def _worte(s):
    return set(re.findall(r"[a-zäöüß]{3,}|\d+", (s or "").lower()))


def _echt(vor):
    """Nennt der Teil vor „wie bei“ wirklich etwas (nicht nur „Bild“, „Veränderungen am Gelenk“)?"""
    if _BESCHR.search(vor):
        return True
    t = re.findall(r"[\wäöüß-]+", vor)
    k = next((i for i, w in enumerate(t) if _PRAEP.match(w) or w.lower() in _KEIN_ADJ), len(t))
    haupt = [w for i, w in enumerate(t[:k]) if re.match(r"[A-ZÄÖÜ]", w) and (i or k == 1 or not re.search(r"e[rs]?$", w))]
    return any(not _ALLGEMEIN.match(w) and w.lower() not in _FUELL for w in haupt)


# ───────────────────────────── Diagnose im Satzteil ─────────────────────────────
class Fund:
    def __init__(self, d, m, mehrzahl, s):
        self.d, self.a, self.e, self.name, self.mehrzahl = d, m.start(), m.end(), m.group("n"), mehrzahl
        self.vor, self.nach = s[:m.start()], s[m.end():]


def funde(s, titel=""):
    """Diagnosen der Tabelle in s, nach Stelle, ohne Überschneidung (die längere gewinnt)."""
    aus = []
    for d in TABELLE:
        if d.titel and not d.titel.search(titel or "") or d.wo and not d.wo.search(s):
            continue
        for rx, mz in ((d.pl, True), (d.sg, False)):
            for m in rx.finditer(s) if rx else ():
                if d.adj and not any(d.adj.search(w) for w in re.findall(r"[\wäöüß-]+", re.split(r"[,;]", s[:m.start()])[-1])[-3:]):
                    continue
                aus.append(Fund(d, m, mz, s))
    aus.sort(key=lambda f: (f.a, -(f.e - f.a)))
    frei = []
    for f in aus:
        if not frei or f.a >= frei[-1].e:
            frei.append(f)
    return frei


def _teil_um(s, a, e):
    """Satzteil (zwischen Komma/Strichpunkt/„aber“) um die Stelle a…e → (davor, danach)."""
    return re.split(r"[;:]|,(?!\d)|\s(?:aber|jedoch|sondern)\s", s[:a])[-1], re.split(r"[;:]|,(?!\d)|\s(?:aber|jedoch|sondern)\s", s[e:])[0]


def gesagt(s, f):
    """Wie steht die Diagnose im Diktatsatz? „wie“ (wie bei), „anders“ (bleibt wörtlich) oder „schlicht“."""
    vor, nach = _teil_um(s, f.a, f.e)
    w = [m for m in _WIE.finditer(s[:f.a])]
    if w and not re.search(r";|" + _V + r"(?:sowie|aber|jedoch)" + _N, s[w[-1].end():f.a]):
        if _ANDERS.search(re.sub(r"\bbild\b", "", _teil_um(s, w[-1].start(), w[-1].start())[0], flags=_K)) or _WIE_NICHT.match(s[w[-1].end():]) or _ANDERS.search(nach.split(" und ")[0]):
            return "anders"
        return "wie"
    if _ANDERS.search(vor) or _ANDERS.search(re.split(r"\s(?:und|sowie)\s", nach)[0]) or _ERBT.search(s[:f.a].split(";")[-1]) or _ZUSAMMENHANG.search(vor):
        return "anders"
    return "schlicht"


# ───────────────────────────── Beugung ─────────────────────────────
def beugen(w, ende):
    """Eigenschaftswort mit der Endung „e/er/es/em/en“; Umstandswörter, Zahlen und Bindewörter bleiben."""
    if w.lower() in _BIND or re.search(r"\d", w) or w.endswith("-"):
        return w
    m = re.match(r"^(.{3,}?)(e[rsnm]?)(,?)$", w)
    return m.group(1) + ende + m.group(3) if m else w


_STARK = {"dat": {"f": "er", "m": "em", "n": "em"}, "nom": {"f": "e", "m": "er", "n": "es"}}


def _zerlegt(f):
    """Wörter vor dem Namen → (Artikel?, [Eigenschaften], vorangestellter Ort) oder None (nicht sicher zu zerlegen)."""
    t = f.vor.split()
    if t and re.match(r"^eine?[nrms]?$", t[0], _K):
        art, t = True, t[1:]
    else:
        art = False
    ort = ""
    if t and _PRAEP.match(t[0]):                              # „Im rechten Oberlappen großes Bronchuskarzinom“
        k = max([i for i, w in enumerate(t) if i and re.match(r"[A-ZÄÖÜ]|\d+$", w)] or [0])
        ort, t = " ".join(t[:k + 1]), t[k + 1:]
        ort = ort[:1].lower() + ort[1:]
        if t and re.match(r"^eine?[nrms]?$", t[0], _K):
            art, t = True, t[1:]
    adj = [w[:1].lower() + w[1:] if i == 0 and not ort else w for i, w in enumerate(t)]
    if any(w.lower().strip(",") in _KEIN_ADJ or re.match(r"[A-ZÄÖÜ]", w) or _VERB.fullmatch(w) for w in adj) or _VERB.search(f.nach):
        return None
    return art, adj, ort


def nominalgruppe(f, fall, artikel=None):
    """Artikel + Eigenschaften + Name im verlangten Fall („dat“, „gen“, „nom“) → Text oder None."""
    z = _zerlegt(f)
    if z is None:
        return None
    art, adj, ort = z
    art = art if artikel is None else artikel
    d, name = f.d, f.d.fest or f.name
    if f.mehrzahl:
        ende, art_w = "e" if fall == "nom" else "en", ""
        name += "" if fall == "nom" else d.dpl
    elif fall == "gen":
        ende, art_w = "en", "einer" if d.genus == "f" else "eines"
        name += d.gen
    else:
        art_w = "" if not art or fall == "nom" else "einer" if d.genus == "f" else "einem"
        ende = "en" if art_w else _STARK[fall][d.genus]
    return " ".join(x for x in [art_w] + [beugen(w, ende) for w in adj] + [name, ort] if x) + f.nach.rstrip()


def form(f, gruppe):
    """Ergebnistext der Diagnose in der Form ihrer Gruppe (ohne Satzpunkt) oder None."""
    if gruppe == "A":
        t = nominalgruppe(f, "dat")
        return t and "Bild wie bei " + t
    if gruppe == "B":
        t = nominalgruppe(f, "dat" if f.mehrzahl else "gen")
        return t and "Suspekt auf das Vorliegen " + ("von " if f.mehrzahl else "") + t
    if gruppe == "C":
        t = nominalgruppe(f, "dat", f.d.artikel)
        return t and "Kompatibel mit " + t
    t = nominalgruppe(f, "nom", False)
    return t and _gross(t)


# ───────────────────────────── Teile eines Ergebnissatzes ─────────────────────────────
def _glieder(s, titel):
    """Aufzählung → [(Bindewort davor, Text)]; getrennt nur, wo danach eine eigene Diagnose/ein eigener Befund steht."""
    aus, pos, binde = [], 0, ""
    for m in re.finditer(r"\s*,\s+(?:und\s+|sowie\s+)?|\s+(?:und|sowie|oder|bzw\.)\s+", s):
        if m.start() < pos:
            continue
        rest = s[m.end():]
        kopf = re.split(r",\s|\s(?:und|sowie|oder|bzw\.|mit|bei)\s", rest)[0]
        f = funde(kopf, titel)
        eig = _EIGEN.search(kopf)
        if not (f or eig) or not (funde(s[pos:m.start()], titel) or _EIGEN.search(s[pos:m.start()])):
            continue
        # „… mit Aszites und Pleuraerguss“, „der Sehnen X und Y“: gehört noch zum Glied davor
        if re.search(_V + r"(?:mit|bei|durch|des|der|von|nach)\s+(?:[a-zäöüß-]+\s+)*$", s[pos:m.start()] + " ") or re.search(r"\smit\s", s[pos:m.start()]) and re.match(r"[a-zäöüß-]+e[mrn]\s", rest):
            continue
        if re.search(r"\w-$", s[pos:m.start()]):
            continue
        aus.append((binde, s[pos:m.start()]))
        binde, pos = m.group(0), m.end()
    return aus + [(binde, s[pos:])]


class _Lauf:
    """Ein Abschnitt (Untersuchung) des Befundtexts."""

    def __init__(self, t, z, dikt, fest, teile=(), ergaenzen=True):
        self.t, self.z, self.fest, self.neu, self.h = t, z, fest, [], []
        self.ergaenzen, self.alle_ergebnisse = ergaenzen, lambda: [z[i] for x in teile for i in x.punkte(z)]
        self.dikt = dikt
        self.weg, self.gewandelt = [], []

    # ── Diktat ──
    def _status(self, f, teil):
        """Diktierte Fassung dieser Diagnose, die am besten zum Ergebnissatz passt → „wie/anders/schlicht“ oder "" (nicht diktiert)."""
        best = None
        w = _worte(teil)
        for k, s in enumerate(self.dikt):
            for g in funde(s, self.t.titel):
                if g.d.id != f.d.id:
                    continue
                vor, nach = _teil_um(s, g.a, g.e)
                x = _worte(vor + s[g.a:g.e] + nach)
                wert = (len(w & x) / max(1, len(w | x)), k)
                if best is None or wert >= best[0]:
                    best = (wert, gesagt(s, g))
        if best:
            return best[1]
        for s in self.dikt:                                   # aus der bestätigten Beschreibung hergeleitet
            k = bt.treffer(s, self.t.titel)
            if k and any(g.d.id == f.d.id for g in funde(k["ergebnis"], self.t.titel)) and not _ANDERS.search(s):
                return "schlicht"
        return ""

    def _juenger(self, f):
        """Hat Georg den Ergebnissatz dieser Diagnose nach dem Stichtag selbst in der Wortlautliste festgelegt?"""
        for y in bt._index():
            if y.get("aktiv") and str(y.get("zeit") or "") > STICHTAG and bt._region_passt(y, self.t.titel) and any(g.d.id == f.d.id for g in funde(re.sub(r"<[^>]*>\s*", "", y["_e"]), self.t.titel)):
                return True
        return False

    # ── „wie bei“ ──
    def _wie_quelle(self, obj):
        """Diktatsatz mit „wie bei“ und derselben Diagnose → (Nummer, Satz, Treffer) oder None."""
        kern = self._kopfwort(obj)
        for k in range(len(self.dikt) - 1, -1, -1):
            for m in _WIE.finditer(self.dikt[k]):
                if kern and self._kopfwort(self.dikt[k][m.end():]) == kern and not _WIE_NICHT.match(self.dikt[k][m.end():]):
                    return k, self.dikt[k], m
        return None

    def _kopfwort(self, obj):
        f = funde(obj, self.t.titel)
        if f and not re.search(r"[A-ZÄÖÜ]", obj[:f[0].a].replace(obj[:1], "", 1)):
            return f[0].d.id
        m = re.search(r"(?<![\wäöüß])[A-ZÄÖÜ][\wäöüß-]+(?:\s+[A-ZÄÖÜ][\wäöüß-]+)?", obj)
        return m.group(0).lower() if m else ""

    def _orte(self, obj, beschr, f):
        """Seite und Wirbelhöhe der Beschreibung an die Diagnose, wenn sie eindeutig diktiert sind und dort fehlen."""
        dazu = ""
        if not _WIRBEL.search(obj):
            h = {" ".join(m.group(0).split()) for m in _WIRBEL.finditer(beschr)}
            dazu += " " + h.pop() if len(h) == 1 else ""
        if not bt._SEITE.search(obj) and (f.d.paarig if f else not _OHNE_SEITE.search(self.t.titel)):
            s = {bt._seite(m.group(0)) for m in bt._SEITE.finditer(bt._KONVEX.sub("", beschr))} | ({"beidseits"} if re.search(_V + r"beide[nr]?" + _N, beschr, _K) else set())
            dazu += " " + s.pop() if len(s) == 1 else ""
        return dazu

    def _wie(self, s, m):
        """„<Beschreibung> wie bei <Diagnose>“ → [Ergebnissätze] oder None (nicht zuständig)."""
        vor, obj = s[:m.start()].strip(" ,"), s[m.end():].strip()
        letzter = re.split(r"[;:]|,(?!\d)", vor)[-1]
        if _WIE_NICHT.match(obj) or _ANDERS.search(re.sub(_V + r"(?:bild|aspekt|zeichen)" + _N, "", letzter, flags=_K)) or not re.search(r"[A-ZÄÖÜ]", obj):
            return None
        q = self._wie_quelle(obj)
        if q is None:
            return None
        teile = re.split(r",\s+", obj)
        n = 1
        while n < len(teile) and (_ERBT.match(teile[n]) or re.match(r"(?:oder|bzw)", teile[n], _K) or not (_EIGEN.search(teile[n]) or funde(teile[n], self.t.titel))):
            n += 1
        kopf, rest = ", ".join(teile[:n]), ", ".join(teile[n:])
        f = funde(kopf, self.t.titel)
        f = f[0] if f else None
        k, qs, qm = q
        q_vor = qs[:qm.start()].strip(" ,")
        beschr = vor or q_vor
        stuecke = [x for x in re.split(r",\s+|\s+(?:und|sowie)\s+", vor) if x]
        eigen = [x for x in stuecke if (_EIGEN.search(x) or funde(x, self.t.titel)) and not re.match(r"(?:kein\w*|ohne|nicht)\b", x, _K)]
        punkte = []
        if eigen:                                             # ein eigener Befund in der Beschreibung bleibt Ergebnispunkt
            punkte = [vor] if re.search(r"\smit\s", vor) or any(re.match(r"(?:links|rechts|beidseits)\b", x) for x in stuecke) else eigen
            beschr = " ".join(x for x in stuecke if x not in eigen) if punkte == eigen else ""
        echt = _echt(q_vor)
        if not echt and all(_ALLGEMEIN.match(w) or w.lower() in _FUELL for w in re.findall(r"[\wäöüß]+", q_vor)):     # nur „Bild wie bei …“: die Beschreibung ist der Satz davor
            davor = self.dikt[k - 1] if k else ""
            if davor and self._nur_beschreibung(davor):
                self.weg.append(_norm(davor))
                beschr = davor
        elif echt and "," in q_vor:                           # „Verdichtungen rechts, Bild wie bei …“ steht als zwei Punkte da
            for x in [q_vor] + re.split(r",\s+", q_vor):
                if self._nur_beschreibung(x):
                    self.weg.append(_norm(x))
                    beschr = beschr if _BESCHR.search(beschr) else x
        self.gewandelt.append(self._kopfwort(obj))
        kopf = re.sub(r"\s+", " ", kopf)
        best = self._bestaetigt(kopf, beschr) if n == 1 and not f else ""
        if best:
            return [_gross(x) for x in punkte] + [best] + ([y for y in self.satz(_gross(rest))] if rest else [])
        dazu = self._orte(kopf, beschr, f)
        if dazu and re.search(r",", kopf):                    # „Sakroiliitis, DD Arthrose“
            a, b = kopf.split(",", 1)
            kopf = a + dazu + "," + b
        else:
            kopf += dazu
        aus = [_gross(x) for x in punkte] + ["Bild wie " + m.group(1).lower() + " " + kopf]
        return aus + ([y for x in [_gross(rest)] for y in self.satz(x)] if rest else [])

    def _bestaetigt(self, obj, beschr):
        """Bestätigter Ergebnissatz der Wortlautliste, der selbst „Bild wie bei …“ lautet (Ansatztendinose)."""
        kern = self._kopfwort(obj)
        for y in bt._index():
            if y.get("aktiv") and re.match(r"bild\s+wie\s+bei", y["_e"], _K) and bt._region_passt(y, self.t.titel) and kern and self._kopfwort(y["_e"][13:]) == kern:
                x = bt._fuellen(y["_e"], bt.zerlegen(beschr + " " + obj), self.t.titel, False)
                return x.rstrip(". ") if x and x.startswith("Bild") else ""
        return ""

    def _nur_beschreibung(self, s):
        return bool(_BESCHR.search(s)) and not _EIGEN.search(s) and not funde(s, self.t.titel) and not _ANDERS.search(s) and not _WIE.search(s)

    # ── ein Ergebnissatz ──
    def satz(self, s):
        """Ergebnissatz ohne Punkt → [Sätze ohne Punkt]."""
        if _norm(s) in self.fest:
            return [s]
        m = _WIE.search(s)
        if m:
            x = self._wie(s, m)
            if x is not None:
                return x
        if not funde(s, self.t.titel):
            return [s]
        glieder = _glieder(s, self.t.titel)
        aus, geaendert = [], False                            # [(Form, Text, Bindewort)]
        for i, (binde, x) in enumerate(glieder):
            art, y = self._glied(x, s if len(glieder) == 1 else x)
            geaendert |= y != x
            aus.append((art, y, binde, x))
        if not geaendert:
            return [s]
        zeilen = []
        for i, (art, y, binde, x) in enumerate(aus):
            davor = aus[i - 1][0] if i else ""
            oder = re.search(r"oder|bzw", binde)
            if i and art == davor and art in ("A", "B", "C"):
                kern = re.sub(r"^(?:Bild wie bei|Suspekt auf das Vorliegen|Kompatibel mit) ", "", y)
                if art == "B" and " Vorliegen von " in zeilen[-1] and kern.startswith("von "):
                    kern = kern[4:]
                zeilen[-1] += (binde if binde.strip() != "," or i == len(aus) - 1 else ", ") + kern
            elif oder:                                        # „A oder B“ verschiedener Form ist eine Alternative: bleibt wie diktiert
                self.h.append(UNKLAR.format(s=s[:120]))
                return [s]
            else:
                zeilen.append(_gross(y))
        sd = bt._SEITE.search(glieder[-1][1])
        if len(zeilen) > 1 and sd and not re.search(r"^(?:rechte|linke)", sd.group(0), _K):
            for art, y, _b, x in aus[:-1]:
                f = funde(x, self.t.titel)
                if f and f[0].d.paarig and not bt._SEITE.search(x) and not bt._SEITE.search(self.t.titel):
                    self.h.append(SEITE.format(x=bt._seite(sd.group(0)), s=f[0].name))
        return zeilen

    def _glied(self, x, ganz):
        """Ein Glied → (Gruppe oder "", Text)."""
        v = _VORSATZ.match(x)
        kern = x[v.end():] if v and not (v.group("o") and _VERB.search(x[v.end():])) else x
        f = funde(kern, self.t.titel)
        if not f:
            return "", x
        f = f[0]
        if v is None and re.search(r"zeichen$", kern[:f.a]) or _ANDERS.search(_teil_um(kern, f.a, f.e)[0]) or _ANDERS.search(_teil_um(kern, f.a, f.e)[1]):
            return "", x
        st = self._status(f, x)
        if st not in ("wie", "schlicht") or st == "schlicht" and self._juenger(f):
            return "", x
        gr = "A" if st == "wie" else f.d.gruppe
        if gr == "D" and (v is None or not (v.group("w") or v.group("v"))):
            return "D", x
        rest = re.match(r"^(.*?)\s+mit\s+(.+)$", f.nach)      # „… mit Wandverdickung“ ist Beschreibung, „… mit 8 mm“/„… mit Aszites“ nicht
        if rest and _BESCHR.search(rest.group(2)) and not _EIGEN.search(rest.group(2)) and not re.search(r"\d", rest.group(2)):
            f.nach = rest.group(1)
        y = form(f, gr)
        if y is None:
            self.h.append(UNKLAR.format(s=ganz[:120]))
            return "", x
        return gr, y

    # ── der Abschnitt ──
    def laufen(self):
        t, z = self.t, self.z
        for i in list(t.punkte(z)):
            nr = bt._NR.match(z[i])
            alt = bt._satzliste(z[i][nr.end():] if nr else z[i])
            neu = []
            for s in alt:
                ende = re.search(r"[.!]*\s*$", s).group(0).strip()
                y = self._zeichen(s[:len(s) - len(ende)] if ende else s)
                neu.append([s] if y is None else [q.rstrip(" .") + "." for q in y])
            flach = [y for x in neu for y in x]
            if flach == alt:
                continue
            self.neu += [y for y in flach if y not in alt]
            z[i] = (nr.group(0) if nr else "") + ("\n" if len(alt) == 1 else " ").join(flach)
        self._wie_ohne()
        self._fehlende()
        self._aufraeumen()
        if self.gewandelt:
            self._befund()

    def _zeichen(self, s):
        """„Bronchitiszeichen“ aus der Liste, diktiert war „Bronchitis“ → Diagnose; sonst satz()."""
        m = re.search(r"(?<![\wäöüß])((?:Peri)?bronchitis)zeichen(?![\wäöüß])", s, _K)
        if m and _norm(s) not in self.fest and any(re.search(_V + m.group(1) + _N, x, _K) for x in self.dikt) and not any(re.search(_V + m.group(0) + _N, x, _K) for x in self.dikt):
            kern = s[:m.end(1)] + s[m.end():]
            y = self.satz(kern)
            return y if y != [kern] else None
        y = self.satz(s)
        return None if y == [s] else y

    def _wie_ohne(self):
        """„wie bei X“ diktiert, im Ergebnis steht X ohne „wie bei“ (bestätigter Satz oder Modell) → „Bild wie bei X“."""
        t, z = self.t, self.z
        for k, s in enumerate(self.dikt):
            for m in _WIE.finditer(s):
                obj = s[m.end():]
                kern = self._kopfwort(obj)
                if not kern or kern in self.gewandelt or funde(obj, t.titel) or _WIE_NICHT.match(obj) or any(kern in x.lower() for j, x in enumerate(self.dikt) if j != k):
                    continue
                p = [i for i in t.punkte(z) if kern in z[i].lower()]
                if len(p) != 1 or _norm(z[p[0]]) in self.fest or _ANDERS.search(z[p[0]]) or len(_glieder(bt._NR.sub("", z[p[0]]), t.titel)) > 1:
                    continue
                x = self._wie(s.rstrip(". "), m)
                if x:
                    y = " ".join(q.rstrip(" .") + "." for q in x)
                    bt._erg_setzen(t, z, p[0], y)
                    self.neu.append(y)

    def _fehlende(self):
        """Diktierte Diagnose (Gruppe oder „wie bei“), die in keinem Ergebnis steht, aber im Befund dieses Abschnitts → Ergebnispunkt."""
        if not self.ergaenzen:
            return
        t, z = self.t, self.z
        for s in self.dikt:
            if not any(_norm(s) in _norm(x) or _norm(x) in _norm(s) for _i, x in t.saetze(z)):
                continue
            x = s.rstrip(". ")
            m = _WIE.search(x)
            kern = self._kopfwort(x[m.end():]) if m else ""
            ff = funde(x, t.titel)
            if m and kern and kern not in self.gewandelt and not self._im_ergebnis(kern):
                neu = self._wie(x, m)
            elif not m and ff and all(gesagt(x, f) == "schlicht" and not self._im_ergebnis(f.d.id) for f in ff):
                neu = self.satz(x)
            else:
                continue
            if not neu:
                continue
            neu = [y.rstrip(" .") + "." for y in neu]
            p = t.punkte(z)
            if p and all(bt._NORMAL_ERG.match(z[i]) for i in p):
                for i in p[1:]:
                    bt._erg_setzen(t, z, i, "")
                z[p[0]] = "\n".join(neu)
            else:
                bt._erg_dazu(t, z, "\n".join(neu))
            self.neu += neu

    def _im_ergebnis(self, kern):
        def nennt(x):
            return kern in x.lower() or any(f.d.id == kern for f in funde(x, self.t.titel))
        return any(nennt(x) for x in self.alle_ergebnisse())

    def _aufraeumen(self):
        """Beschreibung, die ein Satz vorher diktiert ist („…. Bild wie bei …“), und wortgleiche Punkte."""
        t, z, da = self.t, self.z, set()
        befund = {_norm(s) for _i, s in t.saetze(z)}
        for i in list(t.punkte(z)):
            zeilen = []
            for x in z[i].split("\n"):
                n = _norm(x)
                if n in da and n not in self.fest or n in self.weg and any(n in b for b in befund) and n not in self.fest:
                    continue
                da.add(n)
                zeilen.append(x)
            if not zeilen:
                z[i] = None
                t.e.remove(i)
            else:
                z[i] = "\n".join(zeilen)

    def _befund(self):
        """„<Beschreibung> wie bei <Diagnose>“: im Befund bleibt die Beschreibung."""
        for i, s in self.t.saetze(self.z):
            m = _WIE.search(s)
            if not m or _norm(s) in self.fest or not _echt(s[:m.start()]) or _ANDERS.search(re.sub(_V + r"(?:bild|aspekt)" + _N, "", s[:m.start()], flags=_K)):
                continue
            if self._kopfwort(s[m.end():]) not in self.gewandelt or self._wie_quelle(s[m.end():]) is None:
                continue
            obj = s[m.end():].rstrip(". ")
            teile = re.split(r",\s+", obj)
            n = 1
            while n < len(teile) and (_ERBT.match(teile[n]) or re.match(r"(?:oder|bzw)", teile[n], _K)):
                n += 1
            x = re.sub(r"[\s,]+(?:(?:das\s+)?bild|(?:der\s+)?aspekt|und|sowie|mit)?[\s,]*$", "", s[:m.start()], flags=_K)
            x = ", ".join([x] + teile[n:]) + "."
            self.z[i] = self.z[i].replace(s, x, 1)
            self.neu.append(x)


def anwenden(text, dikt, intern="", ergaenzen=True):
    """→ (Text, [neue Sätze], [Prüfhinweise]). dikt = diktierte Sätze (ohne Senf und Vorbefund), intern = Grundlage vor dem Diktat
    (Vorlage, Vorbefund, Handtext) – was dort schon stand, bleibt. ergaenzen = False: per Befehl wurde etwas gestrichen, nichts Fehlendes nachtragen."""
    q = bt.QUELLE.get()
    dikt = [y.strip() for x in dikt or () for y in bt._satzliste(x or "") if y.strip()]
    if not q or str(q.get("arzt") or "") != "rg" or not dikt or not (text or "").strip():
        return text, [], []
    z = text.split("\n")
    fest = {_norm(s) for x in (intern or "").split("\n") if x.strip() and not x.startswith("#") for s in bt._satzliste(re.sub(r"^\s*\d{1,2}\.\s+(?=\D)", "", x))}
    neu, h = [], []
    teile = bt._lesen(z)
    for t in teile:
        if t.kopf is None or bt._AUS_TITEL.search(t.titel):
            continue
        a = _Lauf(t, z, dikt, fest, teile, ergaenzen)
        a.laufen()
        neu += a.neu
        h += a.h
    aus = "\n".join(x for x in z if x is not None)
    return (aus, [x for x in dict.fromkeys(neu) if x], list(dict.fromkeys(h))) if aus != text else (text, [], list(dict.fromkeys(h)))
