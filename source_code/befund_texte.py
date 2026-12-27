"""Bestätigte Texte aus „Alle Befunde“ in beide Richtungen (kaiscribe-wortlaut-alle-befunde-n1, Georg Riegler 26.12.2026).

Georg: „das eine ist die Diagnose das andere der Befundtext. Das muss in beide Richtungen funktionieren.“
  Diagnose diktiert      → Beschreibung in den Befund, Diagnose ins Ergebnis
  Beschreibung diktiert  → Diagnose ins Ergebnis, wenn genau eine passt
  beides diktiert        → wie diktiert (hier: None)
Grad, Seite, Höhe und Maß kommen NUR aus dem Diktat. Was hier nicht restlos verstanden wird (ein fremdes Wort im Satz,
Verneinung, Verdacht, Zustand nach …, zwei mögliche Diagnosen), bleibt wörtlich wie diktiert.

Quelle ist eine Contextvar (QUELLE), die nur der Übungsdienst setzt (befund_kette): bestätigte Zeilen des angemeldeten Arztes.
Ohne Quelle – Ordi, kp – liefert jede Funktion nichts, der Text bleibt Zeichen für Zeichen gleich.
  QUELLE = {"texte": [{key, region, befund, b, e, namen: [..], weg: [Satz ..], aktiv, grad}], "regeln": [Einträge für
            wortlaut_regeln], "hoerfehler": [Regeln wie misheard_words.json → person]}
Einhängen: satz_bibliothek.klassifikation (Dateiende) – damit gilt es im Einzelbefund und im ganzen Diktat gleich.
Tests: tests/offline/test_befund_texte.py
"""
from __future__ import annotations

import contextvars
import difflib
import re

QUELLE: contextvars.ContextVar = contextvars.ContextVar("befund_texte", default=None)

_W = r"A-Za-zÄÖÜäöüß"
_REGION = {
    "lws": r"LWS|lendenwirbel", "hws": r"HWS|halswirbel", "bws": r"BWS|brustwirbel",
    "wirbelsäule gesamt": r"wirbelsäule", "hüfte/becken": r"hüft|becken|sacroiliac|iliosa[kc]ral|ISG|SI-Gelenk", "knie": r"knie|patella",
    "fuß": r"fuß|fuss|füße|zehe|calcaneus|sprunggelenk|OSG", "hand": r"hand|finger|daumen|hände",
    "schulter": r"schulter|clavic|klavik", "ellbogen/unterarm": r"ell(?:en)?bogen|unterarm", "thorax": r"thorax|lunge|rippe",
    "abdomen": r"abdom|oberbauch|unterbauch|niere", "schädel/gesicht": r"schädel|gesicht|nase|nebenhöhl|panorama|zahn|kiefer|NNH",
    "gefäß-duplex": r"duplex|carotis|gefäß|venen|arterien", "weichteil-sono": r"weichteil|bewegungsapparat", "schilddrüse/hals": r"schilddrüse|hals",
    "nerven-sono": r"nerv|karpal", "ganzbein": r"ganzbein|beinachse|beinganz|ganzaufn",
    "sakrum": r"sacrum|sakrum|kreuzbein|steißbein", "phlebo": r"phlebogr", "schluckakt": r"schluck|ösoph|oesoph",
}
_NICHT = re.compile(
    r"(?<![\wäöüß])(?:kein\w*|ohne|verdacht\w*|v\.?\s?a|fraglich\w*|möglich\w*|dd|differen[tz]\w*|ausschlu\w+|konsolidiert\w*|verheilt\w*|"
    r"operiert\w*|bekannt\w*|vergleich\w*|unverändert\w*|vor(?:aufnahme|untersuchung|befund)\w*|oder|bzw|eher|empfohlen|falls|regelrecht\w*|"
    r"unauffällig\w*|normal\w*|altersentsprechend\w*|zunahme|abnahme|progredien\w*|neu)(?![\wäöüß])|\?|:", re.I)
_STATUS = re.compile(r"(?<![\wäöüß])(?:zustand\s+nach|status\s+post|z\.\s?n\.?|st\.\s?p\.?|liegende\w*)(?![\wäöüß])", re.I)
# Grad-Wörter: Stamm, gebeugt nur, was hier steht. „bis“ verbindet zwei Stufen zu einer Angabe.
_G = (r"(?:(?:gering|mäßig|mässig|mittel|hoch|höher|höchst|leicht)gradig|mäßig|mässig|gering(?:fügig)?|leicht|deutlich|stark|ausgeprägt|"
      r"schwer|massiv|fortgeschritten|beginnend|inzipient|initial|diskret|minimal|dezent|zart|klein|groß|flachbogig|angedeutet|grenzwertig)")
# „6 mm große …“, „kleines Becken“, „die kleinen Wirbelgelenke“, „minimaler T-Wert“ sind kein Grad (feste Verbindungen)
_GRAD = re.compile(rf"(?<![\w{_W}-])(?<!mm\s)(?<!cm\s)(?!klein\w*\s+(?:becken|(?:zwischen)?wirbelgelenk)|minimale\s+t-wert)(?:(?:gering|mäßig|mässig|mittel)-?\s+bis\s+)?{_G}(e[nrms]?)?(?:\s+bis\s+{_G}(?:e[nrms]?)?)?(?![\w{_W}])", re.I)
# Größenwort als Teil der Beschreibung („Kleine, spitze Knochenausziehungen“, „mit vereinzelten kleinen Zysten“, „grenzwertig groß“):
# nur am Satzanfang direkt vor dem Befund steht es für den Grad („Kleiner Patellasporn“)
_GROESSE = re.compile(r"(?:klein|groß|zart)(?:e[nrms]?)?$", re.I)
_FLACH = re.compile(r"(?<![\wäöüß])flach(?=\s+(?:(?:rechts|links)-?\s?)?(?:konvex|s-förmig))", re.I)
_WIRBEL = r"(?:HWK|BWK|LWK|SWK|Th|C|L|S)\s?\d{1,2}(?:\s?[/-]\s?(?:HWK|BWK|LWK|SWK|Th|C|L|S)?\s?\d{1,2})?"
_ABSCHN = (r"(?:(?:in|an|auf)\s+)?(?:de[rn]|allen|beiden|mehreren)?\s*(?:(?:ober|unter|mittler|caudal|kaudal|cranial|kranial)e[nr]\s+)?"
           r"(?:LWS|BWS|HWS|Segmenten|Etagen|Lendenwirbelsäule|Brustwirbelsäule|Halswirbelsäule)(?:-?\s?(?:Abschnitte?n?|Drittels?|Segmente?n?))?")
_HOEHE = re.compile(rf"(?<![\w{_W}])(?:(?:in\s+(?:den\s+)?Höhen?|auf\s+Höhe|im\s+Segment|in\s+den\s+Segmenten|bei|von)\s+)?{_WIRBEL}"
                    rf"(?:\s*(?:,|und|sowie|bis|gegenüber|zu|-|/)\s*{_WIRBEL})*(?![\w{_W}])|"
                    rf"(?<![\w{_W}]){_ABSCHN}(?![\w{_W}])|(?<![\w{_W}])(?:multisegmental|mehrsegmental|lumbosacral|lumbosakral)(?![\w{_W}])")
_KONVEX = re.compile(r"(rechts|links)\s*-?\s*(?=konvex)", re.I)
_SEITE = re.compile(r"(?<![\wäöüß])(?:(?:auf\s+der\s+)?(rechts|links|beidseits|beiderseits|bds\.?|rechtsseitig|linksseitig|beidseitig)(?:e[nrms]?)?"
                    r"|(rechte|linke)[nrms]?(?:\s+Seite)?)(?![\wäöüß])", re.I)
_WERT = re.compile(rf"(?<![\w{_W}.,/])(?:ca\.\s*)?(\d+(?:[.,]\d+)?(?:\s?[x×]\s?\d+(?:[.,]\d+)?)*)\s?(mm|cm|°|%ige[rnms]?|%|Grad(?!\s?\d)|Jahren?|Monaten?)?(?![\w{_W}])")
_STRAHL = re.compile(rf"(?<![\w{_W}])(?:Strahl\s+)?((?:Dig(?:itus|iti|\.)?\s*)?(?:VIII|VII|VI|IV|V|III|II|I|[1-5]\.)(?:\s*(?:,|und|bis|-)\s*(?:IV|V|III|II|I|[1-5]\.))*)"
                     rf"(?:\s*(?:Strahls?|Zehe|Finger))?(?![\w{_W}])")
_KL = re.compile(r"\s*\(?(?:Arthrose\s+)?(?:Grad\s*(?:\d|I{1,3}|IV)\s*)?(?:nach\s+)?Kellgren\s*(?:&|und|-)?\s*Lawrence(?:\s*Grad\s*\d)?\)?", re.I)
_FUELL = set("der die das des dem den ein eine einer eines einem einen und sowie mit bei im in am an auf von vom zur zum nach um ist sind zeigt "
             "zeigen sich liegt vor besteht bestehen findet finden als jeweils bild einem zeichen degenerativ deformierend mitabgebildet".split())
_LEER_KERN = {"unauffällig", "regelrecht", "normal", "befund", "veränderung", "technik", "messwert"}
_ERSATZ = ((r"ß", "ss"), (r"disko", "disco"), (r"chondrosis", "chondros"), (r"sakr", "sacr"), (r"kaud", "caud"), (r"kran", "cran"), (r"koxar", "coxar"),
           (r"kort", "cort"), (r"gelenkss?palt", "gelenkspalt"), (r"gelenks", "gelenk"), (r"zwischenwirbelr[aä]um", "intervertebralraum"), (r"räum", "raum"),
           (r"phytenbildung", "phyt"), (r"patholog", "path"), (r"spondylosis?\s+deformans", "spondylose"))
_PARTIZIP = re.compile(r"^(?:erhöht|vermehrt|vermindert|verstärkt|vertieft|verdickt|abgeflacht|eingeengt|elongiert|verbreitert|reduziert|erweitert|gefüllt|"
                       r"verschmälert|verkleinert|verlängert|verkürzt|lateralisiert)")
_ART = (("e", r"(?:ung|ose|osis|ie|itis|keit|heit|tion|enz|anz|ität|zyste|haltung|stellung|minderung|sklerose|lyse|plasie|pathie|listhese|schwellung|zunahme|"
              r"lateralisation|asphärizität|valga|vara|profunda|situation|schwiele|plaque|stenose|aufhellung|läsion|minderbelüftung|"
              r"impression|kompression|coxa|situation|milz|tiefe|pforte|dentitio|exostose|koprostase|atrophie|bildung|adhärenz|bronchitis\S*|diastase|kyphose|lordose|osteopenie|einengung)"),
        ("er", r"(?:erguss|hallux|(?:keil|block|übergangs)wirbel|aszites|sludge|hochstand|schiefstand|sporn|meteorismus|valgus|varus|aspekt|buckel|schatten|verlauf|kontakt|knochenabbau|schaltknochen|knochen|"
               r"grad|typ|versatz|hochstand|tiefstand|patellasporn)"),
        ("es", r"(?:(?<![a-zäöüß])os|divertikel|leaking|ödem|emphysem|syndrom|zeichen(?=\s*$)|konkrement|hämatom|glenoid|lipom|bürzel)"))
_PLURAL = re.compile(r"(?:osen|ungen|ien|phyten|zeichen|zysten|schwielen|konkremente|ektasen|verdichtungen|läsionen|stenosen|adhärenzen|ausziehungen|"
                     r"isationen|ationen|exostosen|bänder)$", re.I)


# Namen derselben Diagnose → ein Wort (Georg 27.12.2026 19:50: „Baastrup wird nicht beschrieben“); im Ergebnis steht der diktierte Name
_GLEICH = ((re.compile(r"(?:(?:ne)?arthros(?:is|en?)\s+interspin(?:os[aä]|alis|ale|osum)|interspinal-?arthrosen?|kissing[\s-]*spines?|"
                       r"(?:(?:morbus|m\.)\s+)?baastrup(?:sche[rsn]?\s+(?:krankheit|erkrankung))?(?:[\s-]*(?:syndroms?|phänomens?|zeichen))?)(?![\wäöüß])", re.I), "baastrup"),
           (re.compile(r"(?:un[ck]overtebral(?:gelenk?s?)?-?\s?arthrosen?|un[ck]overtebrale[rn]?\s+(?:gelenk?s-?)?arthrosen?|"
                       r"arthrosen?\s+der\s+un[ck]overtebralgelenke)(?![\wäöüß])", re.I), "unkovertebralarthrose"))
_GLEICH_SYM = (re.compile(r"(?:degenerative[nrs]?\s+)?veränderung(?:en)?\s+(?:(?:der|des|am|an\s+der|in\s+der|im|im\s+bereich\s+(?:der|des))\s+)symphys(?:e|is|en(?:gelenks?|spalt(?:e?s)?))(?:\s+pubica)?(?![\wäöüß])|"
                          r"(?:degenerative[nrs]?\s+)?symphysen(?:spalt)?-?veränderung(?:en)?(?![\wäöüß])|degeneration(?:en)?\s+(?:der|des)\s+symphys(?:e|enspalt(?:e?s)?)(?![\wäöüß])", re.I),
               "veränderung symphyse")                            # Ergebnis hier immer „… degenerative Veränderungen der Symphyse.“
UNKO_LANG = re.compile(r"un[ck]overtebrale[rn]?\s+(?:gelenk?s-?)?arthrosen?(?![\wäöüß])", re.I)


def an():
    return QUELLE.get() is not None


def regeln():
    """Wahl „bleibt/fällt weg“ der bestätigten Zeilen als Einträge für wortlaut_regeln."""
    return list((QUELLE.get() or {}).get("regeln") or [])


def hoerfehler(kuerzel):
    """Sofort gelernte Hörfehler des angemeldeten Arztes (Form wie misheard_words.json → person.<k>.rules)."""
    q = QUELLE.get() or {}
    return list(q.get("hoerfehler") or []) if q and str(q.get("arzt") or "") == str(kuerzel or "").strip().lower() else []


# ───────────────────────────── Satz zerlegen ─────────────────────────────
def _norm(t):
    t = " ".join((t or "").lower().split())
    for rx, x in _GLEICH + (_GLEICH_SYM,):
        t = rx.sub(x, t)
    for rx, x in _ERSATZ:
        t = re.sub(rx, x, t)
    return t


def _stamm(w):
    return re.sub(r"(?:en|er|es|em|e|n|s)$", "", w) if len(w) > 5 else w


def _kern(t):
    aus = set()
    for w in re.findall(r"[a-zäöü]+", _norm(re.sub(r"<[^>]*>", " ", t))):
        s = _stamm(w)
        if len(w) >= 2 and w not in _FUELL and s not in _FUELL:
            aus.add(s)
    return frozenset(aus)


def _region_wort(region):
    return {"lws": ("lws", "lendenwirbelsäule"), "bws": ("bws", "brustwirbelsäule"), "hws": ("hws", "halswirbelsäule")}.get(region, ())


def zerlegen(satz):
    """Diktatsatz → {grade, seite, konvex, hoehen, werte, strahl, kern} (kern = Inhaltswörter ohne all das)."""
    t = " " + _KL.sub(" ", " ".join((satz or "").split()).rstrip(". ")) + " "
    d = {"grade": [], "seiten": [], "konvex": "", "hoehen": [], "werte": [], "strahl": [], "status": bool(_STATUS.search(t))}

    def raus(rx, wohin, wert):
        nonlocal t
        for m in rx.finditer(t):
            wohin.append(wert(m))
        t = rx.sub(" ", t)
    m = _KONVEX.search(t)
    if m:
        d["konvex"] = m.group(1).lower()
        t = _KONVEX.sub("", t)
    t = _FLACH.sub("flachbogige", t)
    raus(_HOEHE, d["hoehen"], lambda m: " ".join(m.group(0).split()))
    raus(_WERT, d["werte"], lambda m: (m.group(1), m.group(2) or ""))
    raus(_SEITE, d["seiten"], lambda m: _seite(m.group(0)))
    raus(_GRAD, d["grade"], lambda m: _grad(m.group(0)))
    d["rest"] = t
    d["kern"] = _kern(_STATUS.sub(" status ", t))
    return d


def _seite(x):
    x = x.lower()
    return "rechts" if "recht" in x else "links" if "link" in x else "beidseits"


def _grad(x):
    x = " ".join(x.split()).replace("ässig", "äßig")
    w = x.split()
    w[-1] = re.sub(r"(?<=[a-zäöüß]{4})e[nrms]?$|(?<=klein)e[nrms]?$|(?<=zart)e[nrms]?$|(?<=groß)e[nrms]?$", "", w[-1])
    return " ".join(w).lower()


# ───────────────────────────── Vorlage füllen ─────────────────────────────
def _endung(danach, bezug):
    """Beugung des Grads nach dem, was in der Vorlage folgt → „e“/„er“/„es“/„“ oder None (unklar → Satz bleibt wörtlich)."""
    w = re.findall(rf"<[^>]*>\w*|[{_W}-]+", danach)
    if not w:
        return ""
    if _PARTIZIP.match(w[0].lower()):                             # „Geringgradig vermehrte Sklerosierung“
        return ""
    n = None
    for i, x in enumerate(w[:5]):
        if x.startswith("<Seite>konvex"):
            return re.sub(r"^.*konvex", "", x)
        if x.startswith("<"):
            continue
        if x[:1].islower():
            if i == 0 and _PARTIZIP.match(x):
                return ""
            m = re.search(r"(e[rs]?)$", x)
            if m and x not in ("eine", "der", "die", "das"):
                return m.group(1)
            if x in ("und", "mit", "der", "des", "am", "an", "im"):
                return ""
            continue
        n = x
        break
    if n is None:
        return ""
    if _PLURAL.search(n):
        return "e"
    kern = n.split("-")[-1]
    for y in (n, kern):
        for e, rx in _ART:
            if re.search(rx + r"$", y, re.I):
                return e
    if bezug and _norm(n) in _norm(bezug.get("satz", "")):
        return bezug.get("endung")
    return None


def _fuellen(vorlage, d, titel, befundteil, grad_dazu=True):
    """Vorlage mit den Angaben des Diktats → Text oder None. Nicht Diktiertes entfällt samt Bindewort."""
    t = re.sub(r"<Höhe>\s+gegenüber\s+<Höhe>", "<Höhe>", vorlage or "").strip()
    if re.search(r"<(?!Grad|Seite|Höhe|Wert|Strahl)", t):
        return None
    t = re.sub(r"(<Grad>\s+)([A-ZÄÖÜ]\w+)", lambda m: m.group(1) + (m.group(2)[:1].lower() + m.group(2)[1:] if _PARTIZIP.match(m.group(2).lower()) else m.group(2)), t)
    # Maß
    n = len(re.findall("<Wert>", t))
    if n and d["werte"]:
        if n != len(d["werte"]):
            return None
        for z, einheit in d["werte"]:
            t = re.sub(r"<Wert>(\s?)(mm|cm|°|%(?:ige[rnms]?)?)?", lambda m, z=z, eh=einheit: z + (
                (m.group(1) if m.group(2) and m.group(2)[0] not in "°%" else "") + m.group(2) if m.group(2) and (not eh or eh == "Grad" or m.group(2)[0] == eh[0])
                else (" " if eh[:1] not in ("°", "%", "") else "") + eh), t, count=1)
    elif n:
        t = re.sub(r"\s*\([^()]*<Wert>[^()]*\)", "", t)
        t = re.sub(r"(?:bis\s+)?(?:maximal\s+)?<Wert>\s?(?:mm|cm)?\s+(?:große[rns]?|messende[rns]?)\s+", "", t)
        t = re.sub(r"\s+(?:um|mit|von)\s+<Wert>\s?(?:mm|cm|°)?", "", t)
        if "<Wert>" in t:
            return None
    # Höhe
    n = len(re.findall("<Höhe>", t))
    h = list(d["hoehen"])
    if n and h:
        if n != len(h):
            return None
        for x in h:
            ohne = t.replace("<Höhe>", "", 1)
            t = ohne if re.search(r"[HBL]WS$", x) and re.search(rf"(?<!\w){x[-3:]}(?!\w)", ohne) else t.replace("<Höhe>", x, 1)
        t = re.sub(r"\b(des|der|von|am)\s+(?:in Höhe|bei|von)\s+", r"\1 ", t)
    elif n:
        t = re.sub(r"\s+(?:des|der|von|am)?\s*<Höhe>", "", t)
        if "<Höhe>" in t:
            return None
    elif h:
        dazu = [x for x in h if not _hoehe_steht(x, t, titel)]
        if len(dazu) == 1 and re.search(r"\d", dazu[0]) and re.search(r"\s(?:in\s+)?der\s+[HBL]WS(?!\w)", t):
            t = re.sub(r"\s(?:in\s+)?der\s+[HBL]WS(?!\w)", " " + dazu[0], t, count=1)
        elif dazu:
            t = _anhaengen(t, " ".join(dazu))
    # Strahl
    if "<Strahl>" in t:
        if d["strahl"]:
            t = t.replace("<Strahl>", d["strahl"][0])
        else:
            t = re.sub(r"\s*<Strahl>\.?", "", t)
    # Seite
    if "<Seite>konvex" in t:
        if not d["konvex"]:
            return None
        t = re.sub(r"(^|[.]\s+)?<Seite>(?=konvex)", lambda m: (m.group(1) or "") + d["konvex"], t)
    elif d["konvex"]:
        return None
    s = d["seiten"][0] if d["seiten"] else ""
    ts = set(re.findall(r"rechts|links|beidseits", (titel or "").lower()))
    if s and befundteil and ts == {s} and not re.search(r"(?:des|der|dem|nach)\s+<Seite>", t):
        t = re.sub(r"\s*<Seite>", "", t)                          # Titel nennt die Seite schon
    elif s:
        if "<Seite>" in t:
            if re.search(r"(?:des|der|dem)\s+<Seite>", t) and s == "beidseits":
                return None
            t = re.sub(r"((?:im|am)\s+)<Seite>(?=\s+[A-ZÄÖÜ])", lambda m: m.group(1) + ("rechten" if s == "rechts" else "linken"), t, flags=re.I) \
                if s != "beidseits" else t
            t = re.sub(r"(^|\.\s+)(Der|Die|Das)\s+<Seite>(?=\s+[A-ZÄÖÜ])", lambda m: f"{m.group(1)}{m.group(2)} {'rechte' if s == 'rechts' else 'linke'}", t) \
                if s != "beidseits" else t
            t = re.sub(r"((?:des|der|dem)\s+)<Seite>", lambda m: m.group(1) + ("rechten" if s == "rechts" else "linken"), t)
            t = t.replace("<Seite>", s)
        elif not re.search(rf"(?<!\w){s}(?!\w)" if s != "beidseits" else r"(?<!\w)(?:beid|bds)", t, re.I):
            t = _anhaengen(t, s)
    else:
        t = re.sub(r"\s+(?:nach\s+)?<Seite>|\s*\(<Seite>\)|<Seite>\s+", "", t)
    # Grad
    n = len(re.findall("<Grad>", t))
    g = list(d["grade"])
    if len(g) > max(n, 1):
        return None
    if g and not n and re.match(re.escape(g[0]), t, re.I):          # Vorlage nennt den Grad schon („Diskrete Rotation …“)
        g = []
    if g and not n and not grad_dazu:                               # Beschreibung bewusst ohne Grad: er steht nur im Ergebnis
        g = []
    if g and not n:
        t = "<Grad> " + (t[:1].lower() + t[1:] if re.match(r"[A-ZÄÖÜ][a-zäöüß]+(?:e[rs]?|t)\s+(?:[A-ZÄÖÜ][a-zäöüß]{3}|[a-zäöüß]{4,}(?:e|er|es)\s)", t) else t)
        n = 1
    while "<Grad>" in t:
        i = t.index("<Grad>")
        danach = t[i + 6:]
        if not g:
            t = t[:i] + danach.lstrip()
            continue
        w = g.pop(0)
        e = "" if w == "angedeutet" and re.match(r"\s*(?:rechts|links)?konvex|\s*(?:rechts|links)konvex", danach) else \
            _endung(re.split(r"[.,;(]", danach)[0], d)
        if w == "flachbogig" and re.match(r"\s*(?:rechts|links)konvexe", danach):
            e = re.match(r"\s*(?:rechts|links)konvex(e[rns]?)", danach).group(1)
        if e is None:
            return None
        if e and re.match(r"\s*[A-ZÄÖÜ]", danach) and re.search(r"(?<!\w)(?:mit|bei|von|nach|zu)\s+$", t[:i]):        # „mit angedeuteter Kyphose“
            e = {"e": "er", "er": "em", "es": "em"}[e] if not _PLURAL.search((re.findall(rf"[A-ZÄÖÜ][{_W}-]+", danach) or [""])[0]) else "en"
        satzanfang = not t[:i].strip() or t[:i].rstrip().endswith(".")
        t = t[:i] + (w[:1].upper() + w[1:] if satzanfang else w) + e + danach
    t = re.sub(r"(?<!\w)(auf Höhe|in Höhe) (?:auf|in) Höhe(?!\w)", r"\1", t)
    t = re.sub(r"\s+([.,;)])", r"\1", re.sub(r"\s{2,}", " ", t)).strip()
    if "<" in t or not re.search(rf"[{_W}]{{3}}", t):
        return None
    t = re.sub(r"(^|(?<=[a-zäöüß)]\.\s))([a-zäöü])", lambda m: m.group(1) + m.group(2).upper(), t)
    return t if t.endswith((".", "!")) else t + "."


def _hoehe_steht(x, t, titel):
    """Abschnitt („der HWS“, „in mehreren Segmenten“) steht schon in der Vorlage oder im Titel; Wirbelhöhen nie."""
    if _norm(x) in _norm(t):
        return True
    if re.search(r"mehreren|segmental", x):
        return bool(re.search(r"mehreren|segmental", t))
    if re.search(r"(?:ober|unter|mittler|caudal|kaudal|cranial|kranial|drittel|\d)", x, re.I):
        return False
    rx = next((rx for k, rx in (("HWS|hals", r"HWS|hals"), ("BWS|brust", r"BWS|brust"), ("LWS|lend|lumbos", r"LWS|lend|lumbos")) if re.search(k, x, re.I)), None)
    return bool(rx and re.search(rx, t + " " + (titel or ""), re.I))


def _anhaengen(t, x):
    """Seite/Höhe ohne Platz in der Vorlage: ans Ende des ersten Satzes, vor eine Klammer."""
    m = re.search(r"\s*(?:\([^()]*\))?\s*(?:\.(?=\s|$)|$)", t)
    return t[:m.start()] + " " + x + t[m.start():]


# ───────────────────────────── Zeilen ─────────────────────────────
_CACHE: dict = {}


def _ohne_wert(x):
    x = re.sub(r"\s*\([^()]*<Wert>[^()]*\)|<Wert>\s?(?:mm|cm)\s+(?:große[rns]?|messende[rns]?)\s+|\s+(?:um|mit|von)\s+<Wert>\s?(?:mm|cm|°|%)?", " ", x)
    return re.sub(r"<Wert>\s?(?:mm|cm|°|%)?", " ", x)


def _index():
    q = QUELLE.get() or {}
    texte = q.get("texte") or []
    if not texte:
        return ()
    if _CACHE.get("von") is texte:
        return _CACHE["index"]
    aus = []
    for z in texte:
        b, e = " ".join(z.get("b") or []), " ".join(z.get("e") or [])
        rw = {_stamm(_norm(x)) for x in _region_wort(z.get("region"))}
        strahl = "<Strahl>" in b + e

        def kerne(xs):
            ks = {zerlegen(y)["kern"] - rw for x in xs if x for y in (x, _ohne_wert(x))}
            return {k for k in ks if k and not k <= _LEER_KERN}
        genau = kerne([e])
        vor = genau | kerne(z.get("namen") or [])
        eine = lambda x: x and not re.search(r"\.\s+[A-ZÄÖÜ<]", x)  # noqa: E731
        kb = kerne(([b] if eine(b) else []) + (list(z.get("rueck") or []) if eine(b) else [])) - vor
        st = {g: " ".join(x) for g, x in (z.get("stufen") or {}).items() if x}
        ks = {k for x in st.values() if eine(x) for k in kerne([x])} - vor - kb          # eigener Satz je Grad führt auch zur Diagnose
        aus.append(dict(z, _b=b, _e=e, _ke=zerlegen(e)["kern"], _genau=genau, _vor=vor, _rueck=kb | ks, _nur_stufe=ks, _stufen=st, _rw=rw, _gruppe=z.get("gruppe") or zerlegen(e)["kern"],
                        _titel=re.compile(_REGION[z["region"]], re.I) if z.get("region") in _REGION else None,
                        _strahl=strahl, _status=bool(_STATUS.search(e))))
    _CACHE.update(von=texte, index=tuple(aus))
    return _CACHE["index"]


def _region_passt(z, titel):
    if z["_titel"] is None or not z["_titel"].search(titel or "") or z.get("titel_nicht") and re.search(z["titel_nicht"], titel or "", re.I):
        return False
    r = z["region"]
    ganz = re.search(r"ganzbein|beinachse|beinganz|ganzaufn", titel or "", re.I)
    if (r == "ganzbein") != bool(ganz):
        return False
    if r == "wirbelsäule gesamt" and re.search(r"LWS|HWS|BWS|lenden|hals|brust", titel or "", re.I):
        return False
    if r in ("weichteil-sono", "schilddrüse/hals", "gefäß-duplex", "nerven-sono") and re.search(r"röntgen|ebene", titel or "", re.I):
        return False
    return True


def _finden(satz, titel):
    """→ (Zeile, zerlegtes Diktat, "vor"|"rueck") oder None. Beschreibung → Diagnose nur, wenn keine andere Zeile (auch
    unbestätigt) dieselbe Beschreibung mit anderer Diagnose hat. Diagnose → Beschreibung: die bestätigte Zeile, bei mehreren die
    dem Satz ähnlichste, sonst die häufigste (Reihenfolge der Quelle)."""
    funde = []
    d0 = zerlegen(satz)
    for z in _index():
        if not _region_passt(z, titel):
            continue
        d = dict(d0)
        if z["_strahl"]:
            m = _STRAHL.search(d["rest"])
            if m:
                d.update(strahl=[" ".join(m.group(1).split())])
                d["kern"] = _kern(_STATUS.sub(" status ", d["rest"][:m.start()] + " " + d["rest"][m.end():]))
        k = d["kern"] - z["_rw"]
        if not k or d["status"] != z["_status"]:
            continue
        if k in z["_vor"]:
            funde.append((z, d, "vor"))
        elif k in z["_rueck"]:
            funde.append((z, d, "rueck"))
    vor = [f for f in funde if f[2] == "vor"]
    funde = [f for f in vor if (f[1]["kern"] - f[0]["_rw"]) in f[0]["_genau"]] or vor or funde      # Ergebnistext vor bloßem Namen
    if not funde:
        return None
    if not vor and len({f[0]["_gruppe"] for f in funde}) > 1:
        return None
    aktiv = [f for f in funde if f[0].get("aktiv")]
    if not vor and aktiv and aktiv[0][0].get("gruppe"):          # eine Diagnose mit mehreren Namen: der geläufigste der Region
        return aktiv[0]
    return max(aktiv, key=lambda f: difflib.SequenceMatcher(None, _norm(satz), _norm(f[0]["_e"])).ratio()) if aktiv else None


def _gleich_beschrieben(z, andere, titel):
    """Der Arzt sagt die andere Hälfte selbst (Diagnose UND Beschreibung) → wie diktiert."""
    for a in andere:
        ka = zerlegen(a)["kern"] - z["_rw"]
        if ka in z["_vor"] or any(len(ka & x) * 2 > len(x) for x in z["_rueck"]):
            return True
    return False


def _einer(s, titel, andere):
    f = _finden(s, titel)
    if not f:
        return None
    z, d, weg = f
    if z.get("grad") and d["grade"] != [z["grad"]]:               # Arthrose-Text gilt nur für die Stufe, für die er bestätigt ist
        return None
    n = re.findall(rf"[{_W}-]+", d["rest"])
    m = re.search(rf"(?<![\w{_W}-]){_G}(e[rs]?)\s", s, re.I)
    d = dict(d, satz=d["rest"] if n else "", endung=m.group(1) if m else None)
    if d["werte"] and "<Wert>" not in z["_b"] + (z["_e"] if weg == "vor" else ""):
        return None
    if weg == "vor" and _gleich_beschrieben(z, andere, titel):
        return None
    if weg == "rueck" and any(zerlegen(a)["kern"] - z["_rw"] in z["_vor"] for a in andere):
        return None
    vb, db, de = z["_b"], d, d
    eigen = z["_stufen"].get(stufe(d["grade"]) or "") if weg == "vor" else None
    if eigen:                                                     # eigener Satz für diesen Grad: das Gradwort steht schon darin
        vb, db = eigen, d if "<Grad>" in eigen else dict(d, grade=[])
    if weg == "rueck" and any(d["grade"] and (d["kern"] - z["_rw"], d["grade"]) == (x["kern"] - z["_rw"], x["grade"]) for x in map(zerlegen, z["_stufen"].values())) \
            or weg == "rueck" and (d["kern"] - z["_rw"]) in z["_nur_stufe"]:
        de = dict(d, grade=[])                                    # „Deutliche Spondylophyten …“ beschreibt, nennt aber keinen Grad
    b = _fuellen(vb, db, titel, True, not (z.get("grad_ergebnis") and vb == z["_b"]))
    e = _fuellen(z["_e"], de, titel, False) if z["_e"] else ""
    kd = d["kern"] - z["_rw"]
    if weg == "vor" and kd < z["_ke"] - z["_rw"] and re.search(r"(?<!\w)(?:und|sowie|mit)(?!\w)|,", z["_e"]):
        e = s[:1].upper() + s[1:] + "."                             # nie eine zweite Diagnose dazu („Osteochondrose“ ≠ „… und Discopathie“)
    if weg == "vor" and e and not re.search(r"degenerativ|deformierend", s, re.I):
        e = re.sub(r"(?<!\w)(?:degenerativ|deformierend)e[rs]?\s+", "", e, flags=re.I)
        e = e[:1].upper() + e[1:]
    if weg == "rueck":
        b = s[:1].upper() + s[1:] + "."
    elif z.get("wie_diktiert") or any(rx.search(s) for rx, _x in _GLEICH):                                   # Beschreibung gilt aus einer anderen Untersuchung: Name und Maß wie gesagt
        e = s[:1].upper() + s[1:] + "."
    ts = set(re.findall(r"rechts|links", (titel or "").lower()))
    if e and z.get("seite_titel") and len(ts) == 1 and not d["seiten"] and "<Seite>" in z["_e"]:
        e = e.rstrip(".") + " " + ts.pop() + "."                  # Seite der Untersuchung, wenn keine diktiert ist
        ss = s + " " + e.rstrip(".").rsplit(" ", 1)[1]
    else:
        ss = s
    if b is None or e is None or _neues(e, ss) or (weg == "vor" and _neues(b, s, False, vb)):   # Verneinung in der bestätigten Beschreibung ist gelesen und gewollt
        return None
    return {"id": "text:" + z["key"], "befund": b, "ergebnis": e, "zusatz": "", "titel": titel, **({"rueck": True} if weg == "rueck" else {}),
            **({"eigen": True} if z.get("eigen") else {}),
            "weg": [r"^\s*(?:[\wÄÖÜäöüß/ -]{2,30}:\s*)?" + r"\s+".join(re.escape(w) for w in re.sub(r"^[^:]{2,30}:\s*", "", x).rstrip(". ").split()) + r"\s*\.?\s*$"
                    for x in z.get("weg") or []]}


def _neues(text, satz, nein=True, vorlage=""):
    """Was der Arzt nicht gesagt hat: Verneinung („nicht signifikanter …“ aus einem Beispiel mit anderem Maß), Grad, Zahl."""
    rx = r"(?<![\wäöüß])(?:nicht|kein\w*|ohne)(?![\wäöüß])"
    if nein and re.search(rx, text or "", re.I) and not re.search(rx, satz or "", re.I):
        return True
    if set(re.findall(r"\d+", text or "")) - set(re.findall(r"\d+", satz or "")):
        return True
    sd = {_seite(m.group(0)) for m in _SEITE.finditer(satz or "")} | {m.group(1).lower() for m in _KONVEX.finditer(satz or "")}
    st = {_seite(m.group(0)) for m in _SEITE.finditer(text or "")} | {m.group(1).lower() for m in _KONVEX.finditer(text or "")}
    return bool(set(_grade(text)) - set(_grade(satz)) - set(_grade(vorlage)) or st - sd)


def _grade(t):
    return [x for m in _GRAD.finditer(_FLACH.sub("flachbogige", t or "")) for x in _grad(m.group(0)).split(" bis ")]


def ergebnis_dazu(punkte, neu):
    """Ganzes Diktat: Diagnose als eigener Punkt, außer die KI nennt sie schon (auch in einem gemeinsamen Punkt)."""
    if not neu:
        return punkte
    k = _kern(_GRAD.sub(" ", _HOEHE.sub(" ", _SEITE.sub(" ", neu))))
    if any(k <= _kern(x) for x in punkte):
        return punkte
    return [x for x in punkte if not re.match(r"\s*(?:(?:im\s+übrigen\s+)?(?:unauffällig|regelrecht|altersentsprechend)\w*)\b", x, re.I)] + [neu]


def vorlage_aus(text, grad=True):
    """Text mit Beispiel-Angaben („Mäßiggradige Spondylophytenbildung L3/L4 rechts.“) → Vorlage mit Platzhaltern. Grad, Seite,
    Höhe und Maß werden nie fest gemerkt – sie kommen immer aus dem Diktat; nicht Diktiertes entfällt. grad=False: eigener Satz
    für genau einen Grad („Deutliche Spondylophyten …“) – das Gradwort gehört dort zum Satz."""
    t = _KONVEX.sub("<Seite>", _FLACH.sub("flachbogige", " ".join((text or "").split())))
    t = re.sub(rf"(?<![\w{_W}])(?:in\s+Höhe\s+|auf\s+Höhe\s+)?{_WIRBEL}(?:\s*(?:,|und|sowie|bis|gegenüber|-)\s*{_WIRBEL})*(?![\w{_W}])", "<Höhe>", t)
    t = re.sub(r"(?<![\w.,])\d+(?:[.,]\d+)?(?=\s?(?:mm(?!²)|cm(?!²)|°|%))", "<Wert>", t)
    t = re.sub(r"(?<![\wäöüß])(der|des|dem|die|das)\s+(?:rechte|linke)[nrms]?(?![\wäöüß])", r"\1 <Seite>", t)
    t = re.sub(r"(?<![\wäöüß])(?:rechts|links|beidseits|beiderseits|bds\.?)(?![\wäöüß])", "<Seite>", t)
    if not grad:
        return t

    def g(m):
        w, danach = m.group(0), t[m.end():]
        fest = _GROESSE.match(w) and (danach.startswith(",") or not re.search(r"(?:^|[.:]\s+)$", t[:m.start()]))
        return w if fest else "<Grad>"
    return _GRAD.sub(g, t)


def ohne_region(text):
    """„Skoliose der HWS.“ → „Skoliose.“ (Ergebnis einer Diagnose, die für die ganze Wirbelsäule gilt)."""
    return re.sub(r"\s+(?:der|in\s+der)\s+[HBL]WS(?!\w)", "", text or "")


def stufe(grade):
    """Diktierter Grad → „gering“ | „mäßig“ | „hoch“ | „“ (keiner) | None (Zwischenstufe, anderes Wort)."""
    if not grade:
        return ""
    m = re.fullmatch(r"(?:(gering|leicht)|(mäßig|mittel)|(hoch|schwer|ausgeprägt))(?:gradig)?", grade[0]) if len(grade) == 1 else None
    return None if not m else "gering" if m.group(1) else "mäßig" if m.group(2) else "hoch"


def _woertlich_beschrieben(s, titel):
    k = zerlegen(s)["kern"]
    return any(k - z["_rw"] in z["_rueck"] and _region_passt(z, titel) for z in _index() if z.get("aktiv"))


def ws_texte():
    """Bestätigte Einzelsätze der Wirbelsäule {art: Satz bzw. {Grad: Satz}} – aus ihnen setzt satz_bibliothek.ws_beschreibung
    auch Kombinationen zusammen („Osteochondrose, Unkovertebralarthrose und Spondylarthrose C5/C6“)."""
    aus = {}
    for z in (QUELLE.get() or {}).get("texte") or []:
        if z.get("ws") and z.get("aktiv") and z["ws"] not in aus:
            aus[z["ws"]] = dict({g: " ".join(x) for g, x in (z.get("stufen") or {}).items() if x}, **{"": " ".join(z["b"])})
    return aus


def ws_satz(texte, g, lage, spondylose=None):
    """Bestätigter Einzelsatz mit Grad („Mäßige“) und Lage („C5/C6 rechts“) aus dem Diktat; eigener Satz je Grad geht vor."""
    w = _grad(g) if g else ""
    st = stufe([w]) if w else ""
    if st is None and spondylose:                                 # „geringe bis mäßige“: Zwischenstufe wie bisher
        x = spondylose["zwischen"]
    else:
        x = texte.get(st or "") or texte[""]
    x = x if "<Höhe>" in x or not lage else _anhaengen(x, "<Höhe>")
    x = re.sub(r"\s+(?:nach\s+)?<(?:Seite|Strahl)>", "", x)
    if g and "<Grad>" in x:
        rest = x[x.index("<Grad>") + 6:].lstrip()
        if _PARTIZIP.match(rest.lower()):                         # „Mäßig vermehrte …“
            x = x.replace("<Grad> " + rest[:1], (w[:1].upper() + w[1:] if x.startswith("<Grad>") else w) + " " + rest[:1].lower(), 1)
        elif not x.startswith("<Grad>"):
            x = x.replace("<Grad>", g[:1].lower() + g[1:], 1)
    x = x.replace("<Grad>", g if g and "<Grad>" in x[:7] else "").replace("<Höhe>", lage)
    return re.sub(r"\s+", " ", x).strip()


# Mehrere Diagnosen in EINEM Satz („Mäßiggradige Facettengelenksarthrose L3 L4, geringgradige Osteochondrose L5 S1, Spina bifida
# occulta S1.“, Georg 27.12.2026 RH1): jede ist ein eigener Satz, sonst greift keine einzige bestätigte Beschreibung.
_SEG_GESPROCHEN = re.compile(r"(?<![\w/])(C|Th|L|S)\s?(\d{1,2})\s+(C|Th|L|S)\s?(\d{1,2})(?![\w/])")
_KEIN_ANFANG = re.compile(r"(?:mit|ohne|bei|im|in|am|an|auf|vor|nach|von|vom|zu|zum|zur|der|die|das|des|dem|den|und|sowie|oder|bzw|wie|als|betont|"
                          r"rechts|links|beidseits|teils|teilweise|vereinbar|passend|bis|ca|etwa|kein\w*|nicht|dd|eher|vor\s+allem)(?![\wäöüß])", re.I)


def _segmente(t):
    def f(m):
        a, n, b, k = m.group(1), int(m.group(2)), m.group(3), int(m.group(4))
        nachbar = a == b and k == n + 1 or (a, n, b, k) in {("C", 7, "Th", 1), ("Th", 12, "L", 1), ("L", 5, "S", 1), ("L", 6, "S", 1)}
        return f"{a}{n}/{b}{k}" if nachbar else m.group(0)
    return _SEG_GESPROCHEN.sub(f, t)


# Was nach dem Teilen allein stehen darf, ohne selbst hinterlegt zu sein: ein Hauptwort, das eine Diagnose oder ein Befund ist. „Abrutschwinkel
# 35 Grad“, „Fragment teilweise abgelöst“, „umgekehrt schräg verlaufend“, „Hawkins 3“, „Geringe“ gehören zur Diagnose daneben.
_AUSSAGE = re.compile(rf"(?<![{_W}])[{_W}-]*(?:osen?|osis|itis|itiden|pathien?|fraktur(?:en)?|fissur(?:en)?|ruptur(?:en)?|listhes(?:en?|is)|lysen?|lysis|erguss|ergüsse|"
                      r"ödeme?|zysten?|sporn|sporne|phyten|haltung|fehlstellung|schwellung|verdichtung(?:en)?|verschattung(?:en)?|infiltrate?|stauung|emphysem|kardiomegalie|"
                      r"elongation|atelektasen?|plasien?|valgus|vara|valga|varus|planus|schiefstand|hochstand|hernien?|tumor(?:en)?|metastasen?|läsion(?:en)?|einengung|"
                      r"verschmälerung(?:en)?|verkalkung(?:en)?|ossifikation(?:en)?|bifida(?:\s+occulta)?|baastrup|veränderung(?:en)?|sklerosierung(?:en)?|luxation|subluxation|"
                      r"prothese|endoprothese|fremdkörper|konkremente?|usuren?|erosion(?:en)?|dehiszenz|impression(?:en)?|protrusion(?:en)?|degeneration(?:en)?|fibroostosen?)(?![\wäöüß])", re.I)


def _allein(x, kennt):
    """Darf dieser Teil als eigener Satz stehen?"""
    x = x.strip()
    return bool(kennt(x.rstrip(". ")) or _AUSSAGE.search(x) or re.search(r"(?<!\w)(?:kein|unauffällig|regelrecht|normal)", x, re.I) and re.search(r"[A-ZÄÖÜ]\w{2}", x)) \
        and not re.search(r"^[,;]|[,;]$", x)


def aufzaehlung(satz, titel, kennt=None):
    """Satz mit mehreren Diagnosen → [Einzelsätze] oder None. Getrennt wird nur am Komma und nur, wenn mindestens ein Teil
    eine Beschreibung hat; zusammengehörige Wirbelsäulen-Diagnosen („ws-“) setzt ws_beschreibung als Ganzes um. Fehlt einem Teil die Höhe, die ein späterer nennt
    („Osteochondrose, Spondylose L4/L5“), bleibt der Satz ganz: die Höhe gilt dann für beide."""
    s = _segmente(_listhese(" ".join((satz or "").split()).rstrip(". ")))
    kennt = kennt or (lambda x: treffer(x, titel))
    m = re.match(r"[\wÄÖÜäöüß /-]{2,40}?(?::|\s+doppelpunkt)\s+", s, re.I)      # „Thorax Doppelpunkt …“: die Ansage bleibt davor
    kopf, s = (m.group(0), s[m.end():]) if m else ("", s)
    grob = _aufteilen(s, titel, kennt)
    fein = [y for x in grob or [s] for y in _ohne_satzzeichen(x, kennt)]
    if len(fein) < 2:
        return None
    fein = [x[:1].upper() + x[1:] + ("" if re.search(r"(?:doppelpunkt|:|\.)$", x, re.I) else ".") for x in fein]      # „… Beckenübersicht Doppelpunkt“
    return [kopf + fein[0]] + fein[1:]


def _anfang(w, i):
    """Kann an Wort i eine neue Aussage beginnen? Hauptwort oder Gradwort, davor kein Bindewort und kein gebeugtes Eigenschaftswort."""
    if i == 0:
        return True
    vor = w[i - 1]
    if _KEIN_ANFANG.match(vor) or _KEIN_ANFANG.match(w[i]) or vor[:1].islower() and re.search(r"(?:e[nrsm]?|gradig|^bis)$", vor) and vor.lower() != "doppelpunkt" or re.fullmatch(r"\d+(?:[.,]\d+)?", vor):
        return False
    if re.match(rf"{_WIRBEL}$|(?:HWS|BWS|LWS)$", w[i]):
        return False
    return bool(w[i][:1].isupper() and len(w[i]) > 4 or _GRAD.match(" ".join(w[i:i + 3])))


def _ohne_satzzeichen(s, kennt):
    """„Spina bifida occulta S1 mäßiggradige Osteochondrose L3 bis S1 Anterolisthese L5 versus S1 …“ (kein Satzzeichen gehört): jede
    vollständig bekannte Diagnose wird ein eigener Satz, was nicht erkannt wird, bleibt dazwischen wörtlich stehen."""
    w = s.rstrip(". ").split()
    if len(w) < 2 or kennt(" ".join(w)):
        return [s]
    grenzen = [i for i in range(len(w)) if _anfang(w, i)] + [len(w)]
    aus, offen, i = [], 0, 0
    while i < len(w):
        vor = re.sub(r"(?i)(?<!\w)(?:unauffällig|regelrecht|normal)\w*|:", " ", " ".join(w[offen:i]))      # „Kein Morbus Baastrup“, „V. a. …“
        j = None if _NICHT.search(vor) or _STATUS.search(vor) else next(
            (j for j in reversed(grenzen) if i < j <= i + 14 and i in grenzen and not (j < len(w) and _NICHT.match(w[j]) and not re.match("unauff|regelr|normal|kein|ohne", w[j], re.I)) and not _NICHT.search(" ".join(w[i:j])) and kennt(" ".join(w[i:j]))), None)
        if j is None:
            i += 1
            continue
        if offen < i:
            aus.append(" ".join(w[offen:i]))
        aus.append(" ".join(w[i:j]))
        offen = i = j
    if offen < len(w):
        aus.append(" ".join(w[offen:]))
    return aus if len(aus) > 1 and all(_allein(x, kennt) for x in aus) else [s]


def _aufteilen(s, titel, kennt):
    teile = []
    for x in re.split(r",\s+", s):                                # „Spondylolisthesis vera …, sowie Anterolisthese …“: bleibt ein Satz, wenn der erste Teil nicht hinterlegt ist
        y = re.sub(r"^(?:und|sowie)\s+", "", x.strip())
        if teile and y != x.strip() and not kennt(teile[-1]):
            teile[-1] += ", " + x.strip()
        else:
            teile.append(y)
    if len(teile) < 2 or any(re.fullmatch(r"[A-ZÄÖÜ][a-zäöüß]+-(?:Fraktur|Läsion|Deformität)", x) for x in teile[1:]) or _NICHT.search(s) or str((kennt(s) or {}).get("id") or "").startswith("ws-") or any(len(x) < 5 or _KEIN_ANFANG.match(x) for x in teile):
        return None
    z = [zerlegen(x) for x in teile]
    if any(not x["kern"] for x in z) or any(not a["hoehen"] and any(b["hoehen"] for b in z[i + 1:]) and _braucht_hoehe(teile[i], titel) for i, a in enumerate(z)):
        return None
    bekannt = [kennt(x) for x in teile]
    if not any(bekannt) or not all(_allein(x, kennt) for x in teile):
        return None
    if kennt(s) and len({str(k.get("id")) for k in bekannt if k}) < 2:      # „…, Colles-Fraktur“: der ganze Satz ist EINE hinterlegte Diagnose
        return None
    return teile


def _saetze(t):
    return [x for x in re.split(r"(?<=[a-zäöüß0-9)][.!?])\s+(?=[A-ZÄÖÜ])", (t or "").strip()) if x.strip()]


def auflisten(ereignisse, titel, kennt=None):
    """Übungsdiktat: jede Diagnose als eigener Satz; beschreibt der Arzt sein Infiltrat in einem zweiten Satz selbst, werden beide einer.
    → dieselben Ereignisse, wenn nichts zu ändern ist."""
    if QUELLE.get() is None:
        return ereignisse
    weiss = kennt or (lambda x: treffer(x, titel))

    def segment(x):                                               # „L4 L5“ → „L4/L5“, wo der Satz dadurch erkannt wird
        x = _listhese(x)
        y = _segmente(x)
        return y if y != x and weiss(y.rstrip(". ")) else x
    je = [[y for x in _saetze(e.get("text")) for y in (aufzaehlung(x, titel, kennt) or [segment(x)])] if (e or {}).get("art") == "diktat" else None for e in ereignisse or []]
    if re.search(r"thorax|lunge", titel or "", re.I):
        _infiltrat_verbinden(je)
    aus = []
    for e, neu in zip(ereignisse or [], je):
        if neu is not None and " ".join(neu) != " ".join((e.get("text") or "").split()):
            if not neu:
                continue
            e = dict(e, text=" ".join(neu))
        aus.append(e)
    return aus


_PLATTEN_NORMAL = re.compile(r"^die\s+kortikalen\s+randkonturen\s+sind\s+einschließlich\s+der\s+(?:grund-\s+und\s+deck|deck-\s+und\s+grund)platten\s+glatt\s+und\s+scharf\s+abgrenzbar\.?$", re.I)
_PLATTEN_SONST = re.compile(r"^(?:ansonsten?|sonst|im\s+übrigen|die\s+übrigen)\b[^,;]*\brandkonturen\b[^,;]*(?:platten\b|\bglatt\s+und\s+scharf\b)", re.I)
_PLATTEN_AUFF = re.compile(r"(?:deck|grund|abschluss)platten?\b", re.I)
_PLATTEN_WAS = re.compile(r"sklerosier|unschärfe|unscharf|unregelmäßig|erosi|arrodier|destru|impression|impressionen|einbruch|eingebrochen|einsenkung|schmorl|fraktur|höhenminder", re.I)
_PLATTEN_REST = "Ansonsten die kortikalen Randkonturen einschließlich der Grund- und Deckplatten glatt und scharf abgrenzbar."


def platten_rest(text, vorlage, dikt, teile_fn, text_fn):
    """Auffällige Deck-/Grundplatte im Befund (HWS, BWS, LWS): der Normalsatz bleibt nie uneingeschränkt stehen. Nach der Beschreibung folgt
    „Ansonsten die kortikalen Randkonturen …“ (Georg 27.12.2026 19:50, RH31). Fehlt der Normalsatz schon, kommt der Rest-Satz nur bei
    Sklerosierung/Unschärfe dazu; diktiert der Arzt selbst etwas zu den Randkonturen, bleibt alles. → (Text, [neue Sätze])"""
    hatte = {t["titel"] for t in teile_fn(vorlage) if sum(bool(_PLATTEN_NORMAL.match(x)) for x in t["befund"]) == 1}
    teile, neu = teile_fn(text), []
    if not hatte or any(re.search("randkontur", x, re.I) for x in dikt):
        return text, neu
    for t in teile:
        b = t["befund"]
        auff = [j for j, x in enumerate(b) if _PLATTEN_AUFF.search(x) and _PLATTEN_WAS.search(x) and not re.search(r"(?<!\w)(?:kein\w*|ohne|ansonsten?)(?!\w)", x, re.I)]
        normal = [j for j, x in enumerate(b) if _PLATTEN_NORMAL.match(x)]
        sonst = [j for j, x in enumerate(b) if _PLATTEN_SONST.match(x)]
        if t["titel"] not in hatte or not auff or not (normal or sonst or any(re.search("sklerosier|unschärfe", b[j], re.I) for j in auff)):
            continue
        if not normal and len(sonst) == 1 and sonst[0] > auff[-1] and not re.match("die ", b[sonst[0]], re.I) and (
                sonst[0] > auff[-1] + 1 or not re.search("platten", b[sonst[0]], re.I)):
            continue                        # schon eingeschränkt; direkt dahinter mit Platten → Georgs Wortlaut (_PLATTEN_REST)
        aus, nl, beginn = [], set(), False
        for j, x in enumerate(b):
            beginn = beginn or j in (t.get("nl") or ())
            if j not in normal and j not in sonst:
                if beginn:
                    nl.add(len(aus))
                aus.append(x)
                beginn = False
            if j == auff[-1]:
                aus.append(_PLATTEN_REST)
        t["befund"], t["nl"] = aus, nl
        neu.append(_PLATTEN_REST)
    return (text_fn(teile), neu) if neu else (text, neu)


_DORN_NORMAL = re.compile(r"^die\s+abgänge\s+der\s+bogenwurzeln,\s+die\s+(dorn-,\s+quer-\s+und\s+gelenkfortsätze)\s+sind\s+(ordnungsgemäß\s+konfiguriert)\.?$|"
                          r"^die\s+(dorn-,\s+quer-\s+und\s+gelenkfortsätze)\s+sind\s+(ordnungsgemäß\s+konfiguriert)\.?$", re.I)


def dorn_rest(text, dikt, teile_fn, text_fn):
    """Bestätigte Baastrup-Beschreibung im Befund: „Die Abgänge der Bogenwurzeln, die Dorn-, … sind ordnungsgemäß“ wird zum Rest-Satz dahinter."""
    teile, neu = teile_fn(text), []
    for t in teile:
        b = t["befund"]
        auff = [j for j, x in enumerate(b) if re.search(r"processus\s+spinosi", x, re.I) and re.search("sklerosier", x, re.I) and not re.search(r"(?<!\w)kein", x, re.I)]
        norm_ = [j for j, x in enumerate(b) if _DORN_NORMAL.match(x) and x not in dikt]
        if len(norm_) != 1 or not auff:
            continue
        x = "Ansonsten sind die " + re.sub(r"\s+sind\s+", " ", b[norm_[0]][4:], count=1)
        nl = t.get("nl") or set()
        z = [[j in nl, y] for j, y in enumerate(b)]
        n0 = z[norm_[0]][0]
        z[norm_[0]] = None
        if n0 and norm_[0] + 1 < len(z) and z[norm_[0] + 1]:
            z[norm_[0] + 1][0] = True
        z.insert(auff[-1] + 1, [False, x])
        z = [y for y in z if y]
        t["befund"], t["nl"] = [y for _n, y in z], {j for j, (n, _y) in enumerate(z) if n}
        neu.append(x)
    return (text_fn(teile), neu) if neu else (text, neu)


_LISTH_MM = re.compile(r"((?:antero|ventro|retro|spondylo)listhes(?:e|is)\s+)(?:von\s+)?(C|Th|L)\s?(\d{1,2})\s*(?:/|-|versus|vs\.?|gegenüber|gegen|zu|auf|über)?\s*"
                       r"(?:dem\s+)?(C|Th|L|S)\s?(\d{1,2}),?\s+(?:mit|um|von)\s+(?:(?:einem\s+)?(?:versatz\s+)?(?:von\s+|um\s+)?)?(?=(?:ca\.\s+|etwa\s+)?\d+(?:[.,]\d+)?\s?(?:mm|cm)(?!\w))", re.I)


_SYM_NAME = re.compile(r"((?:degenerative|arthrotische)[nrs]?\s+veränderung(?:en)?)\s+(?:des|am|im|im\s+bereich\s+des)\s+symphysenspalt(?:e?s)?(?![\wäöüß])", re.I)
_SYM_WORT = re.compile(r"(?:degenerative[nrs]?\s+)?symphysen(?:spalt)?-?veränderung(?:en)?(?![\wäöüß])", re.I)


def gleiche_namen(t):
    """Nur Übung: verschiedene Schreibungen derselben Diagnose → die in „Alle Befunde“ (sonst sucht die Prüfung nach dem anderen Wort)."""
    if QUELLE.get() is None:
        return t
    t = UNKO_LANG.sub(lambda m: "Unkovertebralgelenksarthrose" + ("n" if m.group(0).endswith("n") else ""), t or "")
    return _SYM_WORT.sub("degenerative Veränderungen der Symphyse", _SYM_NAME.sub(r"\1 der Symphyse", t))


_HALTUNG = re.compile(rf"(?:{_G}(?:e[nrms]?)?\s+)?(?:(?:streck|steil|keil|fehl)-?\s?(?:und\s+)?)?(?:streck|steil|keil)-?(?:fehl)?(?:haltung|stellung)(?:\s+der\s+(?:HWS|BWS|LWS))?\.?$", re.I)
_LORDOSE_AUFF = re.compile(r"(?:streck|steil|keil)-?(?:fehl)?(?:haltung|stellung)|(?:abgeflacht|aufgehoben|verstrichen|vermindert|verstärkt|vermehrt)\w*\s+(?:physiologische\s+)?(?:hals|lenden)?-?lordose", re.I)


def haltung_rest(text, dikt, teile_fn, text_fn):
    """Streckhaltung/Streck-Keilhaltung diktiert: nie daneben „Normale Lordose“, und sie steht auch im Ergebnis."""
    teile, neu, anders = teile_fn(text), [], False
    for t in teile:
        if not re.search(_REGION["wirbelsäule gesamt"] + "|HWS|BWS|LWS", t["titel"] or "", re.I):
            continue
        auff = [x for x in t["befund"] + t["ergebnis"] if _LORDOSE_AUFF.search(x) and not _NICHT.search(x)]
        weg = {j for j, x in enumerate(t["befund"]) if re.match(r"normale\s+lordose\s+der\s+(?:HWS|LWS|(?:hals|lenden)wirbelsäule)\.?$", x, re.I) and x not in dikt}
        if auff and len(weg) == 1:
            nl = t.get("nl") or set()
            z = [[j in nl or j - 1 in weg and j - 1 in nl, x] for j, x in enumerate(t["befund"]) if j not in weg]
            t["befund"], t["nl"], anders = [x for _n, x in z], {j for j, (n, _x) in enumerate(z) if n}, True
        for x in t["befund"]:
            if x in dikt and _HALTUNG.match(x) and not any(re.search(r"haltung|stellung", y, re.I) for y in t["ergebnis"]):
                t["ergebnis"], anders = [x] + [y for y in t["ergebnis"] if not re.match(r"(?:unauffällig|regelrecht|altersentsprechend)\w*\.?", y, re.I)], True
                neu.append(x)
    return (text_fn(teile), neu) if anders else (text, neu)


def _listhese(t):
    """„Anterolisthese L5 versus S1 mit 9 mm“ → „Anterolisthese L5/S1 um 9 mm“ (Georg 27.12.2026 19:49)."""
    return _LISTH_MM.sub(lambda m: f"{m.group(1)}{m.group(2)}{m.group(3)}/{m.group(4)}{m.group(5)} um ", gleiche_namen(t))


_LISTH_SATZ = re.compile(r"(?P<d>(?:.*\s)?(?:antero|ventro|retro)listhes(?:e|is))\s+(?P<h>(?:C|Th|L)\d{1,2}/(?:C|Th|L|S)\d{1,2})(?P<m>\s+um\s+(?:ca\.\s+|etwa\s+)?\d+(?:[.,]\d+)?\s?(?:mm|cm))\.?$", re.I)


def listhese_rest(text, dikt, teile_fn, text_fn):
    """Diktiertes Maß der Listhese steht auch im Ergebnis („Anterolisthese L5/S1 um 9 mm“); im Befund dasselbe,
    nie ein geschätzter Prozentwert."""
    saetze_ = [(m, " ".join(x.split()).rstrip(".") + ".") for x in dikt for m in [_LISTH_SATZ.match(" ".join(x.split()))] if m]
    if not saetze_:
        return text, []
    teile, neu = teile_fn(text), []
    prozent = any(re.search(r"%|prozent", x, re.I) for x in dikt)
    for t in teile:
        for teil in ("befund", "ergebnis"):                       # „… von 8 mm“, „L5 gegenüber S1 mit 8 mm“ der KI
            for j, x in enumerate(t[teil]):
                y = _listhese(x)
                if y != x:
                    t[teil][j] = y
                    neu.append(y)
        for m, satz in saetze_:
            art = re.search(r"antero|ventro|retro", m["d"], re.I).group(0)
            gleich = lambda x, a=art, h=m["h"]: re.search(a + "listhes", x, re.I) and h.lower() in _listhese(x).lower().replace(" gegenüber ", "/")  # noqa: E731
            for j, x in enumerate(t["ergebnis"]):
                if gleich(x) and not re.search(r"\d\s?(?:mm|cm)", x) and re.fullmatch(r"[^.,;]*" + re.escape(m["h"]) + r"\.?", x.replace(" gegenüber ", "/"), re.I):
                    t["ergebnis"][j] = satz
                    neu.append(satz)
            for j, x in enumerate(t["befund"]):
                frei = art.lower() != "retro" and re.match(r"ventral(?:verschiebung|versatz|gleiten)\s", x, re.I) and m["h"].lower() in x.lower() and x not in dikt
                if frei or gleich(x) and not prozent and re.search(r"%|prozent", x, re.I):      # die KI umschreibt oder schätzt
                    t["befund"][j] = satz
                    neu.append(satz)
    return (text_fn(teile), neu) if neu else (text, neu)


def _infiltrat_verbinden(je):
    """„Infiltrat im rechten Unterlappen. Streifige Verdichtung im rechten Unterlappen.“ → „Streifige Verdichtung im rechten Unterlappen im
    Sinne eines Infiltrats.“ – nur bei genau einem schlichten Infiltrat und genau einer Beschreibung derselben Stelle."""
    alle = [(li, n, x) for li in je if li is not None for n, x in enumerate(li)]
    inf = [(li, x, i) for li, _n, x in alle for i in [_inf_zerlegen(x)] if i]
    if len(inf) != 1 or inf[0][2]["beschr"] or inf[0][2]["zusatz"]:
        return
    li, x, i = inf[0]
    b = [(l2, y) for l2, _n, y in alle if y is not x and not re.search("infiltrat", y, re.I) and _INF_BESCHR.search(y) and not _INF_NICHT.search(y)
         and not re.search(r"\d|:", y) and _inf_gleicher_ort(i["ort"], y)]
    if len(b) != 1:
        return
    l2, y = b[0]
    t = y.strip(" .") + (" " + i["ort"] if i["ort"] and not _inf_ort_aus(y) else "")
    adj = " ".join(re.sub(r"(?:es|en|er|e)$", "", a) + "en" for a in i["adj"])
    li[li.index(x)] = t + (" im Sinne von " + (re.sub("en( |$)", r"en\1", adj) + " " if adj else "") + "Infiltraten." if i["mehrzahl"]
                          else " im Sinne eines " + (adj + " " if adj else "") + "Infiltrats.")
    l2.remove(y)


def wortlaute(titel):
    """Bestätigte Texte der Untersuchung für den KI-Auftrag: {Kern der Diagnose: Zeile} – ersetzen dort ältere Wortlaute."""
    aus = {}
    for z in _index():
        if z.get("aktiv") and z["_b"] and z["_vor"] and _region_passt(z, titel):
            zeile = f"- {z['befund']} (bestätigt): Befundtext „{z['_b']}“" + "".join(f" (bei „{g}“: „{x}“)" for g, x in z["_stufen"].items()) + (
                f" · Ergebnis „{z['_e']}“" if z["_e"] else "")
            if z["key"] == INFILTRAT:
                zeile += " – nur wenn schlicht diktiert; eigene Beschreibung des Arztes geht vor; „kein Infiltrat“, Verlauf und „DD Infiltrat“ bleiben wörtlich"
            for k in z["_vor"]:
                aus.setdefault(k, zeile)
    return aus


def diagnose_kern(name):
    return zerlegen(name)["kern"]


def saetze(t):
    return re.findall(r"\S.*?[a-zäöüß0-9)][.!?](?=\s+[A-ZÄÖÜ]|$)", t or "") or [t]


def gleiche_zeile(a, b, titel):
    """Zwei Befundsätze, die dieselbe Diagnose nur anders beschreiben (auch der bloße Name) – Höhen dürfen sich nicht widersprechen."""
    da, db = zerlegen(a), zerlegen(b)
    ha, hb = {re.sub(r"\s", "", x) for x in da["hoehen"] if re.search(r"\d", x)}, {re.sub(r"\s", "", x) for x in db["hoehen"] if re.search(r"\d", x)}
    if ha and hb and ha != hb or da["seiten"] and db["seiten"] and da["seiten"] != db["seiten"] or _NICHT.search(a):
        return False
    return any(da["kern"] - z["_rw"] in z["_rueck"] | z["_vor"] and db["kern"] - z["_rw"] in z["_rueck"] for z in _index() if z.get("aktiv") and _region_passt(z, titel))


def freie_fassung(befund, frei, neu, diktat, titel, staemme):
    """Zu einer nur als Diagnose diktierten Aussage mit bestätigtem Text darf keine freie KI-Formulierung stehen bleiben (Georg 27.12.2026
    19:44, RH11). → Nummer des Satzes, der dieselbe Höhe nennt und zu keinem diktierten Satz und keiner anderen bestätigten Zeile gehört."""
    hoehe = lambda x: {re.sub(r"\s", "", y) for y in zerlegen(x)["hoehen"] if re.search(r"\d", y)}  # noqa: E731
    h = hoehe(neu)
    if not h:
        return None
    fremd = [k for x in diktat for k in [staemme(x)] if k]
    aus = [j for j in frei if hoehe(befund[j]) == h and not any(len(staemme(befund[j]) & k) >= max(1, len(staemme(befund[j])) / 2) for k in fremd)
           and not any(zerlegen(befund[j])["kern"] - z["_rw"] in z["_rueck"] for z in _index() if z.get("aktiv") and _region_passt(z, titel))
           and not re.search(r"ansonsten|übrig|regelrecht|unauffällig|(?<!\w)kein", befund[j], re.I)]
    return aus[0] if len(aus) == 1 else None


def ergebnis_einzeln(punkte, ganz):
    """Kombination „A, B und C L4/L5.“ steht als einzelne Punkte da?"""
    teile = [_kern(_GRAD.sub(" ", _HOEHE.sub(" ", _SEITE.sub(" ", x)))) for x in re.split(rf",\s+(?:und\s+|sowie\s+)?|\s+(?:und|sowie|mit)\s+(?!{_WIRBEL})", ganz.rstrip(". "))]
    return len(teile) > 1 and all(t and any(t <= _kern(p) for p in punkte) for t in teile)


def dieselbe_beschreibung(a, b):
    ka, kb = zerlegen(a)["kern"], zerlegen(b)["kern"]
    return len(ka) > 1 and (ka <= kb or len(ka) > 2 and len(ka & kb) >= 0.7 * len(ka))


def _braucht_hoehe(satz, titel):
    f = _finden(satz, titel)
    return bool(f and "<Höhe>" in f[0]["_b"] + f[0]["_e"])


ERGUSS = "knie|kniegelenk|gelenkserguss"
LIPO = "knie|kniegelenk|lipohämarthros"
INFILTRAT = "thorax|lunge|infiltrat"
_LIPO = re.compile(r"lipo-?\s?hämarthros|fett-?\s?flüssigkeits-?\s?spiegel", re.I)
LIPO_SATZ = "Vermehrte weichteildichte Verschattung des Recessus suprapatellaris mit Verlagerung des suprapatellaren Fettstreifens und Fett-Flüssigkeitsspiegel."


# ───────────────────────────── Infiltrat (Georg 27.12.2026 19:26) ─────────────────────────────
# „bei Infiltrat im Ergebnis immer: V.a. Infiltrat … und in der Beschreibung: fleckförmige Verdichtungen im … ausser man sagt beim Infiltrat
# dezitiert was anderes in der Beschreibung.“ Beide Sätze stehen in der Zeile „Infiltrat“ (änderbar). Ort und Seite nur aus dem Diktat.
_INF_NICHT = re.compile(r"(?<![\wäöüß])(?:kein\w*|ohne|nicht|dd|differen[tz]\w*|ausschlu\w+|ausgeschlossen|rück\w*|regredien\w*|progredien\w*|zunahme|abnahme|"
                        r"zunehmend\w*|abnehmend\w*|zustand|status|z\.\s?n|st\.\s?p|bekannt\w*|unverändert\w*|konstant\w*|vergleich\w*|verlauf\w*|vor(?:aufnahme|untersuchung|befund)\w*|"
                        r"abgeheilt\w*|residu\w*|narb\w*|konsolidiert\w*|aufgelöst\w*|oder|bzw|beziehungsweise|eher|am\s+ehesten|fraglich\w*|möglich\w*|falls|neu\w*|weiterhin|"
                        r"nachweisbar|abgrenzbar|empfohlen|kontrolle)(?![\wäöüß])|\?", re.I)
_INF_TITEL = re.compile(r"^(?:röntgen\s+(?:des\s+)?)?thorax\b|\blungen?\b", re.I)
_INF_TITEL_NICHT = re.compile(r"hemithorax|rippe|\bct\b|\bmr\b|sono|computertomo|magnetres", re.I)
_INF_ORT_W = (r"(?:im|in|am|an|der|des|den|dem|beide[rn]?|rechte[nrs]?|linke[nrs]?|rechts|links|beidseits|bds\.?|basal\w*|api[ck]al\w*|basoapikal\w*|zentral\w*|peripher\w*|"
              r"(?:para|peri|supra|infra)?hil[äa]r\w*|parakardial\w*|para[ck]ardial\w*|retro[ck]ardial\w*|dorsal\w*|dorsobasal\w*|laterobasal\w*|mediobasal\w*|ventral\w*|lateral\w*|medial\w*|"
              r"anterior\w*|posterior\w*|paravertebral\w*|pleuranah\w*|(?:ober|mittel|unter)(?:lappen|geschoss|feld|feldes)s?|lungen(?:ober|mittel|unter)?(?:lappen|feld|hälfte|spitze|basis|abschnitt)\w*|"
              r"(?:ober|mittel|unter)(?:e[nrs]?|lere[nrs]?)|(?:mittlere|untere|obere)[nrs]?|lingula|lunge|segment\w*|s\s?\d{1,2}|\d{1,2}|bereich|von|bis|übergang\w*|zum|und|sowie|hilus|sinus|randwinkel|abschnitt\w*)")
_INF_ORT = re.compile(rf"(?:{_INF_ORT_W}(?:[\s,/]+|$))+", re.I)
_INF_DESK = r"(?:verdichtung|verschattung|transparenzminderung|trübung|eintrübung|zeichnungsvermehrung|strukturvermehrung|konsolidierung)"
_INF_BESCHR = re.compile(rf"\w*{_INF_DESK}(?:en)?(?![\wäöüß])", re.I)
_INF_ADJ = re.compile(r"(?:grob|fein|klein|groß)?(?:fleck|streif|fläch|konfluier|milchglas|retikul|nodul|diffus|wolk|homogen|inhomogen|strähn)\w*$", re.I)
_INF_BEW = re.compile(r"\s*,?\s+(?:(?:im|in)\s+sinne?\s+(?:von|eine[rs])|vereinbar\s+mit|kompatibel\s+mit|passend\s+zu|verdächtig\s+auf|(?:als\s+)?(?:zeichen|ausdruck)\s+eine[rs]|"
                      r"(?:bild\s+)?wie\s+bei|bei|(?:mit\s+)?(?:v\.?\s?a\.?|verdacht)(?:\s+auf)?)(?:\s+eine[mnrs]?)?\s+(?=(?:[a-zäöüß-]+\s+){0,2}infiltrat)", re.I)
_INF_KOPF = re.compile(r"^(?:(?:v\.?\s?a\.?|verdacht)(?:\s+auf)?\s+)?(?:eine?n?\s+)?(?P<adj>(?:[a-zäöüß-]+\s+){0,2}?)(?P<n>infiltrat(?:en|e|s)?)(?=$|[\s,])\s*,?\s*(?P<rest>.*)$", re.I)


def _inf_ort(t):
    """Ortsangabe am Anfang von t → (Ort, Rest)."""
    m = _INF_ORT.match(t)
    ort = re.sub(r"\s+(?:und|sowie|von|bis)$|[\s,]+$", "", m.group(0)) if m else ""
    return ort, t[len(ort):].strip(" ,")


def _inf_nominativ(t):
    """„flächiger Transparenzminderung“ → „flächige Transparenzminderung“ (nach „mit“)."""
    return re.sub(rf"(?<![\wäöüß])([a-zäöüß-]+?)(?:er|en)(?=\s+(?:[a-zäöüß-]+(?:er|en)\s+)?\w*{_INF_DESK})", r"\1e", t, flags=re.I)


def _inf_zerlegen(satz):
    """→ {ort, adj, mehrzahl, beschr, zusatz} oder None (nicht verstanden, verneint, DD, Verlauf → wie diktiert)."""
    s = " ".join((satz or "").split()).strip(" .")
    if not re.search(r"infiltrat", s, re.I) or _INF_NICHT.search(s) or len(re.findall(r"infiltrat", s, re.I)) != 1:
        return None
    vor, m = "", _INF_BEW.search(s)
    if m and _INF_BESCHR.search(s[:m.start()]):
        vor, s = s[:m.start()].strip(" ,"), s[m.end():]
    k = _INF_KOPF.match(s)
    if not k:
        teile = re.split(r",\s+", s)                              # „Streifige Verdichtung rechts basal, Infiltrat“
        if len(teile) == 2 and _INF_BESCHR.search(teile[0]) and not vor:
            vor, k = teile[0], _INF_KOPF.match(teile[1])
        if not k:
            return None
    adj, rest, zusatz = k.group("adj").split(), k.group("rest"), ""
    ort, rest = _inf_ort(rest)
    if rest:
        z = re.match(r"(?:mit|und|sowie|bei|als)\s+(.+)$", rest, re.I)
        if _INF_BESCHR.search(rest) and not vor:
            vor = _inf_nominativ(re.sub(r"^(?:mit|und|sowie|bei|als)\s+", "", rest, flags=re.I))
        elif z and re.match(r"mit\s", rest, re.I):
            zusatz = rest
        else:
            return None
    if vor and not ort:
        o = re.search(rf"(?<![\wäöüß])(?=(?:im|in|am|an|rechts|links|beidseits|basal|api[ck]al|perihil|parahil|retro)\b){_INF_ORT.pattern}$", vor, re.I)
        ort = o.group(0).strip() if o else ""
    return {"ort": ort, "adj": adj, "mehrzahl": k.group("n").lower().startswith("infiltrate"), "beschr": vor, "zusatz": zusatz}


def infiltrat(satz, titel, andere=()):
    """Thorax-Röntgen, bestätigte Zeile „Infiltrat“ (nur Übung) → {"befund", "ergebnis", …} oder None."""
    if QUELLE.get() is None or not _INF_TITEL.search(titel or "") or _INF_TITEL_NICHT.search(titel or ""):
        return None
    z = next((x for x in (QUELLE.get().get("texte") or []) if x["key"] == INFILTRAT and x.get("aktiv")), None)
    if not z:
        return None
    s = " ".join((satz or "").split()).strip(" .")
    i, vb, ve = _inf_zerlegen(s), " ".join(z["b"]), " ".join(z["e"])
    if i is None:                                                 # Rückweg: genau die hinterlegte Beschreibung
        m = re.match(re.escape(re.sub(r"\s*<Ort>|\.$", "", vb)).replace("Verdichtungen", "Verdichtung(?:en)?") + r"(?=$|\s)", s, re.I)
        ort, rest = _inf_ort(s[m.end():].strip()) if m else ("", "x")
        if not m or rest or _INF_NICHT.search(s) or any(re.search("infiltrat", x or "", re.I) for x in andere):
            return None
        i = {"ort": ort, "adj": [], "mehrzahl": False, "beschr": s, "zusatz": ""}
    ort = i["ort"]
    adj_b = [a for a in i["adj"] if _INF_ADJ.match(a)]
    if i["beschr"]:
        b = i["beschr"]
        if ort and not re.search(re.escape(ort), b, re.I) and not _inf_ort_aus(b):
            b += " " + ort
        ort = ort or _inf_ort_aus(b)
    else:
        b = vb.replace(" <Ort>", " " + ort if ort else "").rstrip(".")
        if adj_b:                                                 # „Streifiges Infiltrat …“: sein Wort statt „Fleckförmige“
            b = re.sub(r"^Fleckförmige", re.sub(r"e[nrms]?$", "", adj_b[0]).capitalize() + "e", b)
    if i["zusatz"] and i["zusatz"].lower() not in b.lower():
        b += " " + i["zusatz"]
    adj = " ".join(re.sub(r"(?:es|en|er|e)$", "", a.lower()) + ("e" if i["mehrzahl"] else "es") for a in i["adj"] if a not in adj_b)
    e = ve.replace(" <Ort>", " " + ort if ort else "").rstrip(".")
    e = re.sub(r"Infiltrat(?![\wäöüß])", (adj + " " if adj else "") + ("Infiltrate" if i["mehrzahl"] else "Infiltrat"), e, count=1)
    if i["zusatz"] and re.search(r"erguss|stauung|atelektas|dystelektas|einschmelz|abszess|fraktur|pneumothorax|kardiomegal", i["zusatz"], re.I):
        e += " " + i["zusatz"]
    gross = lambda x: x[:1].upper() + x[1:] + "."  # noqa: E731
    return {"id": "text:" + INFILTRAT, "befund": gross(b), "ergebnis": gross(e), "weg": [], "zusatz": "", "titel": titel}


def infiltrat_woertlich(befund, titel, diktat):
    """Ganzes Diktat: „Infiltrat … rückgebildet“ und „DD Infiltrat“ bleiben wie diktiert – die KI darf daraus keine „fleckförmigen
    Verdichtungen“ machen. Ändert die Satzliste befund. → [eingesetzter Satz]"""
    if QUELLE.get() is None or not _INF_TITEL.search(titel or "") or _INF_TITEL_NICHT.search(titel or "") or any(re.search("fleckförmig", x, re.I) for x in diktat):
        return []
    alle = [x for x in diktat if re.search("infiltrat", x, re.I)]
    woertlich = [x for x in alle if _inf_zerlegen(x) is None and not re.match(r"\s*(?:kein|ohne)", x, re.I)]
    j = [i for i, x in enumerate(befund) if re.search("fleckförmig", x, re.I)]
    if len(alle) == len(woertlich) == len(j) == 1:
        befund[j[0]] = woertlich[0][:1].upper() + woertlich[0][1:].rstrip(". ") + "."
        return [befund[j[0]]]
    return []


def _inf_ort_aus(t):
    o = [m for m in _INF_ORT.finditer(t) if re.search(r"rechts|links|beid|recht|link|lappen|basal|api|hil|lingula|kardial|feld|geschoss", m.group(0), re.I)]
    return re.sub(r"\s+(?:und|sowie|von|bis)$|[\s,]+$", "", o[-1].group(0)) if o else ""


def _inf_gleicher_ort(a, satz):
    """Beschreibung und Infiltrat meinen dieselbe Stelle (oder eine Seite nennt keinen Ort)."""
    b = _inf_ort_aus(satz)
    w = lambda x: {re.sub(r"(?:en|er|es|em|e|n|s)$", "", y) for y in re.findall(r"[a-zäöü]{4,}", x.lower())}  # noqa: E731
    return not a or not b or w(a) <= w(b) or w(b) <= w(a)


def treffer(satz, titel, andere=()):
    """Wie satz_bibliothek.klassifikation: {"id", "befund", "ergebnis", "weg", "zusatz"} oder None (Satz bleibt wörtlich)."""
    if QUELLE.get() is None:
        return None
    s = " ".join((satz or "").split()).strip().rstrip(".").strip()
    nicht = _NICHT.search(_KL.sub(" ", s))
    if nicht and nicht.group(0) not in "?:" and _woertlich_beschrieben(s, titel):
        nicht = None                                              # die bestätigte Beschreibung sagt selbst „ohne …“
    if not s or len(s) > 260 or nicht or re.search(r"mamma|mammogra|dexa|densito|osteodens", titel or "", re.I):
        return None
    andere = [" ".join(x.split()).rstrip(". ") for x in andere if x and " ".join(x.split()).rstrip(". ") != s]
    k = _einer(s, titel, andere)
    if k:
        if k["id"] == "text:" + ERGUSS and any(_LIPO.search(a) and not _NICHT.search(a) for a in andere):
            k["befund"] = LIPO_SATZ                               # beides diktiert: im Befund nur der Lipohämarthros-Satz (Georg 27.12.2026)
        return k
    # „Mäßiggradige Spondylose und Osteochondrose L4/5“: jede Diagnose bekommt ihre Beschreibung, das Ergebnis bleibt wie diktiert
    teile = [x.strip() for x in re.split(rf"\s*,\s*(?:und\s+|sowie\s+)?|\s+(?:und|sowie)\s+(?!{_WIRBEL})", s) if x.strip()]
    if not 2 <= len(teile) <= 4:
        return None
    ende = zerlegen(teile[-1])
    for i, x in enumerate(teile[:-1]):                            # „… und … L4/L5 rechts“: Höhe und Seite am Ende gelten für alle
        f, dx = _finden(x, titel), zerlegen(x)
        if f and "<Höhe>" in f[0]["_b"] and not dx["hoehen"] and len(ende["hoehen"]) == 1:
            teile[i] += " " + ende["hoehen"][0]
        if f and "<Seite>" in f[0]["_b"] and "<Seite>konvex" not in f[0]["_b"] and not dx["seiten"] and len(ende["seiten"]) == 1:
            teile[i] += " " + ende["seiten"][0]
    ks = [_einer(x, titel, andere) for x in teile]
    if any(x is None or "text:" not in x["id"] for x in ks) or len({x["id"] for x in ks}) != len(ks):
        return None
    if any(x["befund"] == LIPO_SATZ for x in ks):
        ks = [x for x in ks if x["id"] != "text:" + ERGUSS]
    return {"id": "+".join(x["id"] for x in ks), "befund": " ".join(x["befund"] for x in ks), "ergebnis": s[:1].upper() + s[1:] + ".",
            "weg": [w for x in ks for w in x["weg"]], "zusatz": ""}


# ───────────────────────────── Befehl „Beschreibung übernehmen“ ─────────────────────────────
# „(Die) Beschreibung (der/des …) übernehmen“, „Übernimm (hier) die Beschreibung …“ – Befehl, nie Befundtext
BEFEHL = re.compile(r"(?<![\wäöüß])(?:(?:bitte\s+)?(?:die\s+)?beschreibung(?P<a>\s+(?:de[rs]|für|von|zur|zum)\s+[^.!?]{3,60}?|\s+hier)?\s+"
                    r"(?:hier\s+)?(?:übernehmen|einsetzen|übernimm)|(?:bitte\s+)?(?:übernimm|übernehme|setze?)\s+(?:bitte\s+|hier\s+)*(?:die\s+)?"
                    r"beschreibung(?P<b>\s+(?:de[rs]|für|von|zur|zum)\s+[^.!?]{3,60}?)?(?:\s+(?:hier\s+)?ein)?)\s*(?:[.!?]|$)", re.I)


def befehl(text):
    """→ (Text ohne den Befehl, genannte Diagnose oder "") bzw. None, wenn kein Befehl drin steht."""
    m = BEFEHL.search(text or "")
    if not m:
        return None
    was = re.sub(r"^\s*(?:de[rs]|für|von|zur|zum)\s+|\s*hier\s*$", "", (m.group("a") or m.group("b") or "")).strip()
    return " ".join((text[:m.start()] + " " + text[m.end():]).split()), was


def befehl_ausfuehren(ereignisse, titel):
    """Übungsdiktat: der Befehl steht nie im Befund. Die genannte (sonst die davor diktierte) Diagnose bekommt ihre hinterlegte
    Beschreibung, auch wenn sie noch nicht mit „Passt“ bestätigt ist. → Ereignisse (dieselben, wenn kein Befehl vorkommt)."""
    q = QUELLE.get()
    if not q or not any(befehl((e or {}).get("text")) for e in ereignisse or []):
        return ereignisse
    aus, frei, davor = [], set(), ""
    alle = [dict(z, aktiv=True) for z in q.get("texte") or []]
    for e in ereignisse:
        e = dict(e or {})
        while befehl(e.get("text")):
            m = BEFEHL.search(e["text"])
            rest, was = befehl(e["text"])
            vorher = (davor + " " + e["text"][:m.start()]).strip()
            letzter = [x for x in re.split(r"(?<=[.!?])\s+", vorher) if x.strip(" .")][-1:]
            QUELLE.set(dict(q, texte=alle))
            try:
                k = treffer(was or (letzter[0] if letzter else ""), titel)
            finally:
                QUELLE.set(q)
            if k:
                frei |= {x[5:] for x in k["id"].split("+")}
                if was and not zerlegen(was)["kern"] <= zerlegen(vorher)["kern"]:      # Diagnose nur im Befehl genannt
                    rest = (e["text"][:m.start()].strip() + " " + was[:1].upper() + was[1:] + ". " + e["text"][m.end():].strip()).strip()
            e["text"] = rest
        davor = (davor + " " + str(e.get("text") or "")).strip()
        if e.get("text") or "text" not in e:
            aus.append(e)
    if frei:
        QUELLE.set(dict(q, texte=[dict(z, aktiv=z.get("aktiv") or z["key"] in frei) for z in q["texte"]]))
    return aus
