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
# kaiscribe-wortlaut-durchsicht-n1 (Georg 28.12.2026 13:51/13:54): „[…]“ in einer Vorlage steht nur im Befund, wenn es diktiert ist – mit
# Platzhalter darin, wenn der Wert diktiert ist. <Typ> und <Sehne> kommen wie Grad und Seite nur aus dem Diktat.
_OPT = re.compile(r"\[([^\[\]]+)\]")
_TYP = re.compile(rf"(?<![\w{_W}])(?:VI|IV|V|I{{1,3}})(?![\w{_W}]|\.\w)")
_SEHNE_W = r"(?:Supra(?:spinatus)?|Infra(?:spinatus)?|Subs[ck]apularis|Bi[cz]eps|Teres[\s-]minor)"
_SEHNE = re.compile(rf"(?:(?:an|in|im\s+bereich)\s+)?(?:der|des)\s+((?:langen\s+)?(?:{_SEHNE_W}-?\s*(?:,|und|sowie)\s+)*{_SEHNE_W}-?\s?sehnen?|Rotatorenmanschette)(?![\w{_W}])", re.I)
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
        ("er", r"(?:erguss|hallux|digitus|(?:keil|block|übergangs)wirbel|aszites|sludge|hochstand|schiefstand|sporn|meteorismus|valgus|varus|aspekt|buckel|schatten|verlauf|kontakt|knochenabbau|schaltknochen|knochen|"
               r"grad|typ|versatz|hochstand|tiefstand|patellasporn)"),
        ("es", r"(?:(?<![a-zäöüß])os|divertikel|leaking|ödem|emphysem|syndrom|zeichen(?=\s*$)|konkrement|hämatom|glenoid|lipom|bürzel)"))
_PLURAL = re.compile(r"(?:osen|ungen|ien|phyten|zeichen|zysten|schwielen|konkremente|ektasen|verdichtungen|läsionen|stenosen|adhärenzen|ausziehungen|keiten|heiten|"
                     r"isationen|ationen|exostosen|bänder)$", re.I)


# Namen der abgenützten Symphyse → eine Diagnose (Georg 28.12.2026: der Name „Osteochondrosis pubis“ gilt nicht mehr)
_SYM_NAMEN = (r"(?:(?:(?:degenerative|arthrotische)[nrs]?\s+veränderung(?:en)?|degeneration(?:en)?|(?:osteo-?)?arthrosen?|osteochondros(?:e|en|is))\s+"
              r"(?:der|des|an\s+der|am|in\s+der|im|im\s+bereich\s+(?:der|des))\s+symphys(?:e|is|en(?:gelenk\w*|spalt\w*)?)(?:\s+pubi(?:ca|s))?|"
              r"osteochondros(?:is|e)\s+pubis|symphysäre[nrs]?\s+osteochondros(?:e|en|is)|symphysen(?:gelenks|spalt)?-?(?:arthrosen?|osteochondrosen?)|"
              r"(?:degenerative[nrs]?\s+)?symphysen(?:spalt)?-?(?:veränderung(?:en)?|degeneration(?:en)?))(?![\wäöüß])")
_SYM_RX = re.compile(r"(?<![\wäöüß-])" + _SYM_NAMEN, re.I)
SYM_DIAGNOSE = "symphysäre Osteochondrose"

# Namen derselben Diagnose → ein Wort (Georg 27.12.2026 19:50: „Baastrup wird nicht beschrieben“); im Ergebnis steht der diktierte Name
_GLEICH = ((re.compile(r"(?:(?:ne)?arthros(?:is|en?)\s+interspin(?:os[aä]|alis|ale|osum)|interspinal-?arthrosen?|kissing[\s-]*spines?|"
                       r"(?:(?:morbus|m\.)\s+)?baastrup(?:sche[rsn]?\s+(?:krankheit|erkrankung))?(?:[\s-]*(?:syndroms?|phänomens?|zeichen))?)(?![\wäöüß])", re.I), "baastrup"),
           (re.compile(r"(?:un[ck]overtebral(?:gelenk?s?)?-?\s?arthrosen?|un[ck]overtebrale[rn]?\s+(?:gelenk?s-?)?arthrosen?|"
                       r"arthrosen?\s+der\s+un[ck]overtebralgelenke)(?![\wäöüß])", re.I), "unkovertebralarthrose"))
_GLEICH_SYM = (_SYM_RX, "osteochondrosis pubis")
UNKO_LANG = re.compile(r"un[ck]overtebrale[rn]?\s+(?:gelenk?s-?)?arthrosen?(?![\wäöüß])", re.I)


_TEP_NAMEN = re.compile(r"(?:(?:liegende|einliegende|implantierte|intakte)[rsn]?\s+)?(?<![\wäöüß-])(?:knie-?\s?(?:gelenks?-?\s?)?(?:tep|total-?(?:endo)?prothesen?|endoprothesen?)|k-tep)(?![\wäöüß])", re.I)
_TEP_NEIN = re.compile(r"\s*,?\s+(?:und\s+)?(?:kein\w*|ohne)\s+[^,.]*(?:lockerung|materialbruch|periprothet)\w*[^,.]*$", re.I)      # sagt die hinterlegte Beschreibung selbst
_TEP_GUT = re.compile(r"\s+in\s+(?:regelrechter|guter|korrekter|achsengerechter|anatomischer)\s+(?:stellung|lage|position)$", re.I)
KNIE_TEP = "knie|kniegelenk|knie-tep"


def an():
    return QUELLE.get() is not None


def leer(kuerzel):
    """QUELLE ohne bestätigte Texte (es gelten die Regeln der Übung, aber keine eigenen Wortlaute)."""
    return {"arzt": str(kuerzel or "").strip().lower(), "texte": [], "regeln": [], "hoerfehler": []}


def vorarbeit(nb, ereignisse, leistungen, senf):
    """Vorarbeit mit den bestätigten Texten → (Ereignisse, Ansage-Hinweise). EIN Weg für Übung (befund_kette) und EXE
    (nb_sitzung, kaiscribe-ganzes-diktat-ordi-n1); QUELLE ist gesetzt."""
    import normalgeruest as ng      # noqa: PLC0415
    import satz_bibliothek as sb    # noqa: PLC0415
    lt = " ".join(str((x or {}).get("text") or "") for x in leistungen or [])
    ereignisse, ansage_h = nb.ansagen(ereignisse, lt, senf, list(leistungen or []))   # senf-ansage-prueffaelle-n1
    ereignisse = befehl_ausfuehren(ereignisse, lt)
    tx = "Thorax in 2 Ebenen" if re.search("thorax", lt, re.I) else ""                 # wortlaut-zusammenfassen-n1: je Diagnose einzeln
    ereignisse = auflisten(ereignisse, lt, lambda x: sb.klassifikation(x, lt) or tx and (
        sb.klassifikation(x, tx) or ng.emphysem_wortlaut(x, tx) and {"id": "emphysem"}))
    return ereignisse, ansage_h


def regeln():
    """Wahl „bleibt/fällt weg“ der bestätigten Zeilen als Einträge für wortlaut_regeln."""
    aus = []
    for e in (QUELLE.get() or {}).get("regeln") or []:
        r = e.get("regel") or {}
        if "|symphyse|" in str(e.get("id") or "") and set(r.get("kern") or []) & {"osteochondrosi", "osteochondros", "symfys", "arthros"}:
            e = dict(e, regel=dict(r, kern=["symfysaer", "osteochondros"]))      # im Diktat steht jetzt immer „symphysäre Osteochondrose“
        aus.append(e)
    return aus


def hoerfehler(kuerzel):
    """Sofort gelernte Hörfehler des angemeldeten Arztes (Form wie misheard_words.json → person.<k>.rules)."""
    q = QUELLE.get() or {}
    return list(q.get("hoerfehler") or []) if q and str(q.get("arzt") or "") == str(kuerzel or "").strip().lower() else []


# ───────────────────────────── Satz zerlegen ─────────────────────────────
def _norm(t):
    t = " ".join((t or "").lower().split())
    for rx, x in _GLEICH + (_GLEICH_SYM, (_TEP_NAMEN, "knietep")):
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
    d["rest"], d["gesagt"] = t, satz or ""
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


_EIGENSCHAFT = re.compile(r"(?:är|al|isch|ig|iv|ös|ar|ell)e[rs]?$")      # „<Grad> Symphysäre Osteochondrose“ → „Mäßiggradige symphysäre …“


def _nur_gesagtes(vorlage, d):
    """„[…]“ der Vorlage: mit Platzhalter nur mit diktiertem Wert, sonst nur, wenn jedes Inhaltswort im Diktat steht."""
    if "[" not in vorlage:
        return vorlage
    werte = {"Grad": d["grade"], "Seite": d["seiten"] or d["konvex"], "Höhe": d["hoehen"], "Wert": d["werte"], "Strahl": d["strahl"], "Typ": d.get("typ"), "Sehne": d.get("sehne")}
    gesagt = _kern(d.get("gesagt") or "")

    def f(m):
        ph = re.findall(r"<([^>]+)>", m.group(1))
        k = _kern(m.group(1))
        return m.group(1) if (all(werte.get(x) for x in ph) if ph else k and k <= gesagt) else ""
    return re.sub(r"\s+(?=[.,;])", "", re.sub(r"\s{2,}", " ", _OPT.sub(f, vorlage))).strip()


def _fuellen(vorlage, d, titel, befundteil, grad_dazu=True):
    """Vorlage mit den Angaben des Diktats → Text oder None. Nicht Diktiertes entfällt samt Bindewort."""
    t = re.sub(r"<Höhe>\s+gegenüber\s+<Höhe>", "<Höhe>", _nur_gesagtes(vorlage or "", d)).strip()
    if "<Typ>" in t and d.get("typ"):
        t = t.replace("<Typ>", d["typ"])
    t = t.replace("<Sehne>", d.get("sehne") or "Rotatorenmanschette")
    if re.search(r"<(?!Grad|Seite|Höhe|Wert|Strahl)", t):
        return None
    t = re.sub(r"(<Grad>\s+)([A-ZÄÖÜ]\w+)(?=(\s+[A-ZÄÖÜ])?)", lambda m: m.group(1) + (m.group(2)[:1].lower() + m.group(2)[1:] if _PARTIZIP.match(
        m.group(2).lower()) or m.group(3) and _EIGENSCHAFT.search(m.group(2)) else m.group(2)), t)
    # Maß
    n = len(re.findall("<Wert>", t))
    if n and d["werte"]:
        if n != len(d["werte"]):
            return None
        for z, einheit in d["werte"]:
            t = re.sub(r"<Wert>(\s?)(mm|cm|°|%(?:ige[rnms]?)?)?", lambda m, z=z, eh=einheit: z + (
                (m.group(1) if m.group(2) and m.group(2)[0] not in "°%" else "") + m.group(2) if m.group(2) and (not eh or eh == "Grad" or m.group(2)[0] == eh[0])
                else (" " if eh[:1] not in ("°", "%", "") else "") + eh + m.group(1)), t, count=1)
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
    m = re.search(r"\s*(?:\([^()]*\))?\s*(?:(?<!\s[A-Z])\.(?=\s|$)|$)", t)
    return t[:m.start()] + " " + x + t[m.start():]


# ───────────────────────────── Zeilen ─────────────────────────────
_CACHE: dict = {}
_INDEX: list = []                       # [(texte-Liste, Index)] der letzten vier Listen


def _ohne_wert(x):
    x = re.sub(r"\s*\([^()]*<Wert>[^()]*\)|<Wert>\s?(?:mm|cm)\s+(?:große[rns]?|messende[rns]?)\s+|\s+(?:um|mit|von)\s+<Wert>\s?(?:mm|cm|°|%)?", " ", x)
    return re.sub(r"<Wert>\s?(?:mm|cm|°|%)?", " ", x)


def _index():
    q = QUELLE.get() or {}
    texte = q.get("texte") or []
    if not texte:
        return ()
    for von, index in _INDEX:
        if von is texte:
            return index
    aus = []
    for z in texte:
        b, e = " ".join(z.get("b") or []), " ".join(z.get("e") or [])
        rw = {_stamm(_norm(x)) for x in _region_wort(z.get("region"))}
        strahl = "<Strahl>" in b + e

        def kerne(xs):
            ks = {zerlegen(y)["kern"] - rw for x0 in xs if x0 for x in {_OPT.sub(r"\1", x0), _OPT.sub(" ", x0)} for y in (x, _ohne_wert(x))}
            return {k for k in ks if k and not k <= _LEER_KERN}
        genau = kerne([e])
        vor = genau | kerne(z.get("namen") or [])
        eine = lambda x: x and not re.search(r"\.\s+[A-ZÄÖÜ<]", x)  # noqa: E731
        kb = kerne(([b] if eine(b) else []) + (list(z.get("rueck") or []) if eine(b) else [])) - vor
        st = {g: " ".join(x) for g, x in (z.get("stufen") or {}).items() if x}
        ks = {k for x in st.values() if eine(x) for k in kerne([x])} - vor - kb          # eigener Satz je Grad führt auch zur Diagnose
        aus.append(dict(z, _b=b, _e=e, _ke=zerlegen(e)["kern"], _genau=genau, _vor=vor, _rueck=kb | ks, _nur_stufe=ks, _stufen=st, _rw=rw, _gruppe=z.get("gruppe") or zerlegen(e)["kern"],
                        _titel=re.compile(_REGION[z["region"]], re.I) if z.get("region") in _REGION else None,
                        _strahl=strahl, _typ="<Typ>" in b + e, _sehne="<Sehne>" in b + e, _status=bool(_STATUS.search(e))))
    index = tuple(aus)
    _INDEX[:] = [(texte, index)] + _INDEX[:3]          # in einem Schritt ersetzt (EXE: Oberfläche und KI-Faden rechnen gleichzeitig)
    return index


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
        for f, da, rx, gr in (("typ", z["_typ"], _TYP, 0), ("sehne", z["_sehne"], _SEHNE, 1)):
            m = rx.search(d["rest"]) if da else None
            if m:
                d[f] = " ".join(m.group(gr).split())
                d["kern"] = _kern(_STATUS.sub(" status ", d["rest"][:m.start()] + " " + d["rest"][m.end():]))
        k = d["kern"] - z["_rw"]
        if z["key"] == KNIE_TEP and d["status"] != z["_status"]:   # „Knie-TEP rechts.“ ohne „Status post“: dieselbe Diagnose (Georg 28.12.2026)
            if k - {_stamm("status")} == {"knietep"}:
                funde.append((z, dict(d, wort=True), "vor"))
            continue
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
    if not vor and len({f[0]["_gruppe"] for f in funde}) > 1 and len({f[0]["_e"] for f in funde if f[0].get("aktiv")} | {"" for f in funde if not f[0].get("aktiv")}) > 1:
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
    vb = re.sub(r"\[([^\[\]]*\.)\]", lambda m: m.group(0) if _kern(m.group(1)) <= _kern(s) else "", vb).strip()      # ganzer Satz „[….]“: steht sonst selbst im Diktat
    eigen = z["_stufen"].get(stufe(d["grade"]) or "") if weg == "vor" else None
    if eigen:                                                     # eigener Satz für diesen Grad: das Gradwort steht schon darin
        vb, db = eigen, d if "<Grad>" in eigen else dict(d, grade=[])
    if weg == "rueck" and any(d["grade"] and (d["kern"] - z["_rw"], d["grade"]) == (x["kern"] - z["_rw"], x["grade"]) for x in map(zerlegen, z["_stufen"].values())) \
            or weg == "rueck" and (d["kern"] - z["_rw"]) in z["_nur_stufe"]:
        de = dict(d, grade=[])                                    # „Deutliche Spondylophyten …“ beschreibt, nennt aber keinen Grad
    b = _fuellen(vb, db, titel, True, not (z.get("grad_ergebnis") and vb == z["_b"])) if _nur_gesagtes(vb, db) else s[:1].upper() + s[1:] + "."
    e = _fuellen(z["_e"], de, titel, False) if z["_e"] else ""
    e = _sym_name(e) if e else e
    if d.get("wort"):
        e = s[:1].upper() + s[1:] + "."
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


def _in_klammer(s, titel):
    """Der Arzt sagt den „[…]“-Teil einer bestätigten Diagnose dazu („…, derzeit ohne hämodynamische Wirksamkeit“)."""
    k = zerlegen(s)["kern"]
    return any("[" in z["_b"] + z["_e"] and k - z["_rw"] in z["_vor"] and _region_passt(z, titel) for z in _index() if z.get("aktiv"))


def _in_diagnose(s, titel, wort):
    """Das bestätigte Ergebnis nennt das Wort selbst („Daumensattelgelenksprothese rechts in regelrechter Stellung“)."""
    k = zerlegen(s)["kern"]
    return any(_norm(wort) in _norm(z["_e"]).split() and k - z["_rw"] in z["_genau"] and _region_passt(z, titel) for z in _index() if z.get("aktiv"))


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
    if _KEIN_ANFANG.match(vor) or _KEIN_ANFANG.match(w[i]) or re.search(r"\d\s?%(?:ige[rnms]?)?$", vor) or vor[:1].islower() and re.search(r"(?:e[nrsm]?|gradig|^bis)$", vor) and vor.lower() != "doppelpunkt" or re.fullmatch(r"\d+(?:[.,]\d+)?", vor):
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
        if not normal and len(sonst) == 1 and sonst[0] > auff[-1] and not re.match("die ", b[sonst[0]], re.I) and \
                not re.search("platten", b[sonst[0]], re.I):
            continue                        # schon eingeschränkt; mit Platten → Georgs Wortlaut (_PLATTEN_REST) direkt hinter der Beschreibung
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


_SYM_ERSATZ = re.compile(r"(?P<a>(?<![\wäöüß-])[\wäöüß-]+(?:gradig|gering|mäßig|leicht|deutlich|ausgeprägt)?e[nr]\s+)?(?<![\wäöüß-])(?P<n>" + _SYM_NAMEN + r")(?!\s*(?:,|und|sowie)\s+(?:de[rs]|beide[rn]?|am)\s)", re.I)


def _sym_name(t):
    """„Osteochondrosis pubis“, „degenerative Veränderungen der Symphyse“ … → „symphysäre Osteochondrose“ (Georg 28.12.2026)."""
    def f(m):
        a, n = m.group("a") or "", SYM_DIAGNOSE
        davor = t[:m.start()] + a
        if re.search(r"grad|gering|mäßig|leicht|deutlich|ausgeprägt", a, re.I):       # „mit geringen degenerativen Veränderungen …“
            a = re.sub(r"en(\s+)$", r"er\1", a)
            n = "symphysärer Osteochondrose"
        elif re.search(r"(?<!\w)(?:mit|bei|einer|von|zu)\s+$", davor, re.I):
            n = "symphysärer Osteochondrose"
        if not davor.strip() or re.search(r"[.:]\s+$", davor):
            n = n[:1].upper() + n[1:]
        return a + n
    return _SYM_ERSATZ.sub(f, t or "")


def gleiche_namen(t):
    """Nur Übung: verschiedene Schreibungen derselben Diagnose → die in „Alle Befunde“ (sonst sucht die Prüfung nach dem anderen Wort)."""
    if QUELLE.get() is None:
        return t
    t = UNKO_LANG.sub(lambda m: "Unkovertebralgelenksarthrose" + ("n" if m.group(0).endswith("n") else ""), t or "")
    return _sym_name(t)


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


def beschreibungen(dikt, titel):
    """Bestätigte Beschreibungen der diktierten Diagnosen: sie stehen für das Diktat („Ventralverschiebung L4/L5 um 7 mm.“)."""
    if QUELLE.get() is None:
        return []
    return [k["befund"] for x in dikt if x for k in [treffer(_listhese(x), titel)] if k]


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
        fest = {_listhese(x) for x in beschreibungen(dikt, t["titel"])}      # bestätigter Wortlaut des Arztes bleibt im Befund
        for m, satz in saetze_:
            art = re.search(r"antero|ventro|retro", m["d"], re.I).group(0)
            gleich = lambda x, a=art, h=m["h"]: re.search(a + "listhes", x, re.I) and h.lower() in _listhese(x).lower().replace(" gegenüber ", "/")  # noqa: E731
            for j, x in enumerate(t["ergebnis"]):
                if gleich(x) and not re.search(r"\d\s?(?:mm|cm)", x) and re.fullmatch(r"[^.,;]*" + re.escape(m["h"]) + r"\.?", x.replace(" gegenüber ", "/"), re.I):
                    t["ergebnis"][j] = satz
                    neu.append(satz)
            for j, x in enumerate(t["befund"]):
                if x in fest:
                    continue
                frei = art.lower() != "retro" and re.match(r"ventral(?:verschiebung|versatz|gleiten)\s", x, re.I) and m["h"].lower() in x.lower() and x not in dikt
                if frei or gleich(x) and not prozent and re.search(r"%|prozent", x, re.I):      # die KI umschreibt oder schätzt
                    t["befund"][j] = satz
                    neu.append(satz)
    return (text_fn(teile), neu) if neu else (text, neu)


# ───────────────────────────── Schlussregeln (kaiscribe-wortlaut-durchsicht-n1) ─────────────────────────────
# Georgs Antworten und Kommentare vom 28.12.2026 zur Durchsicht der Wortlautliste. Nur
# Übung (QUELLE); arbeitet zeilenweise auf dem fertigen Text, damit Absätze, Anmerkungen und Prüfzeilen an ihrer Stelle bleiben.
_AUS_TITEL = re.compile(r"mamma|mammogra|dexa|densito|osteodens|knochendichte", re.I)
_NORMAL_ERG = re.compile(r"^(?:\d+\.\s+)?(?:(?:im\s+übrigen|ansonsten|sonst)\s+)?(?:unauffällig|regelrecht|altersentsprechend|normalbefund|normale?r?\s+befund)\w*(?![^.]*(?:fehlstellung|ose\b|fraktur))", re.I)
_NR = re.compile(r"^\s*\d{1,2}\.\s+(?!Ripp)")

# Normvarianten, die nur in der Beschreibung stehen (Antwort 3). Übergangswirbel, rudimentäre 12. Rippe, Os acetabuli, Ulna-Variante: Ergebnis.
_NV = re.compile(r"(?<![\wäöüß])(?:fabella\w*|os\s+trigonum|os\s+peron(?:a?e)um|os\s+tibiale\s+externum|os\s+sesamoideum\s+(?:bi|multi)partitum|"
                 r"(?:zwei|mehr)geteilt\w*\s+(?:\w+\s+){0,3}\w*sesam\w*|(?:bi|multi)partit\w*\s+(?:\w+\s+){0,3}\w*sesam\w*|\w*sesam\w*\s+(?:bi|multi)partit\w*)(?![\wäöüß])", re.I)
_NV_BEIWORT = re.compile(r"(?<![\wäöüß-])(?:kleine?[rsn]?|zarte?[rsn]?|große?[rsn]?|akzessorische?[rsn]?|variantenhafte?[rsn]?|mediale?[rsn]?|laterale?[rsn]?|rechts|links|beidseits|beidseitig\w*|"
                         r"als|anatomische?|normvarianten?|im\s+sinne\s+einer|eine?[srn]?|am|des|der|die|das|fuß\w*|hallux|sesam\w*|vorhanden|mit|\d+(?:[.,]\d+)?|mm|cm)(?![\wäöüß-])|[(),.\d]", re.I)

_VGL = re.compile(r"^(?:im\s+)?vergleich\s+zu[rm]?\s+(?:voruntersuchung|voraufnahme|vorbefund)(?P<v>\s+vom\s+\d[\d.\s]*\d{2,4})?\s*,?\s+(?P<g>[a-zäöüß]+e\s+)?befund\s?(?P<w>konstanz|progredienz|regredienz)\.?$", re.I)
_VGL_ALT = re.compile(r"^(?:unveränderter\s+befund\s+im\s+vergleich|unverändert(?:er\s+befund)?|konstanter\s+befund|befundkonstanz|idente?r?\s+befund)\s+zu[rm]\s+(?:voruntersuchung|voraufnahme|vorbefund)(?P<v>\s+vom\s+[\d.]+\d)?\.?$", re.I)
_BEURT = re.compile(r"^(?:(?P<vor>(?:aufgrund|wegen|bei|durch|infolge)\s+(?:von\s+|eines\s+|des\s+)?[^.;:]{3,60}?)\s+)?(?:(?:ist\s+)?(?:die\s+)?)?(?P<g>[a-zäöüß]+(?:gradig)?e?\s+)?eingeschränkte\s+beurteilbarkeit"
                    r"(?P<u>\s*,?\s+(?:aufgrund|wegen|bei|durch|infolge)\s+[^.;:]{3,80})?\.?$", re.I)
_BEURT_TITEL = re.compile(r"abdom|bauch|niere|harn|leber|becken(?=.*(?:sono|ultraschall))|sono\w*\s+(?:des\s+)?beckens", re.I)
UNNUMMERIERT = re.compile(r"^(?:im\s+)?vergleich\s+zu[rm]?\s+(?:voruntersuchung|voraufnahme|vorbefund)(?:\s+vom\s+[\d.\s]+)?\s*,?\s+(?:[a-zäöüß]+e\s+)?befund\s?(?:progredienz|regredienz|konstanz)\.?$|"
                          r"^(?:[a-zäöüß]+\s+)?eingeschränkte\s+beurteilbarkeit(?:\s*,?\s+(?:aufgrund|wegen|bei|durch|infolge)\s[^.;:]{3,80})?\.?$|"
                          r"^(?:aufgrund|wegen|bei|durch|infolge)\s+[^.;:]{3,60}\s+eingeschränkte\s+beurteilbarkeit\.?$|"
                          r"^soweit\s+bei\s+eingeschränkter\s+beurteilbarkeit[^.;:]{0,90}\s+beurteilbar\s+unauffälliger\s+befund\.?$", re.I)      # Sync: befundRegeln.ts UNNUM_UEBUNG

_SYM_AUFF = re.compile(r"skleros|verschmäler|randzack|randzuschärf|osteophyt|unregelmäß|degenerat|arthro|osteochondro|ausziehung|zyst", re.I)
_SYM_NIE = re.compile(r"fraktur|fissur|spreng|diastase|ruptur|klaff|erweiter|verbreiter|locker|infekt|entzünd|itis\b|ödem|tumor|metast|osteolys|(?<!skl)erosi|destru|platte\b|osteosynth|verschraub|"
                      r"(?<!\w)(?:kein\w*|ohne|unauffällig\w*|regelrecht\w*|normal\w*|nicht)(?!\w)|v\.\s?a|verdacht|fraglich", re.I)
_LOCKER = re.compile(r"locker|aufhellungs(?:zone|saum)|lyse|osteolys|resorptions", re.I)


def _grad_wort(mm):
    return "gering" if mm < 1.4 else "mäßiggradig" if mm < 1.9 else "hochgradig"


def _imt_mm(zahl, einheit):
    return round(float(zahl.replace(",", ".")) * (10 if einheit.lower()[0] in "cz" else 1), 3)


IMT_MAX = 5.0                                                     # darüber ist es kein Zehntel-Wert mehr („9 mm“): nichts daraus ableiten, nie umrechnen


def intima(s):
    """Diktierter Satz zur Intima-Media-Dicke → "" (bis 0,9 mm normal), Ergebnis-Satz (ab 1,0 mm) oder None (bleibt wie diktiert).
    Zahl, Einheit und Seite wie gesagt; 1,0–1,3 gering, 1,4–1,8 mäßiggradig, ab 1,9 hochgradig (Georg 28.12.2026, Antwort 1)."""
    werte = [(m.group(1), m.group(2) or "", m.start()) for m in re.finditer(r"(?<![\w.,])(\d+(?:[.,]\d+)?)\s*(mm|cm|millimeter\w*|zentimeter\w*)?", s, re.I)]
    eh = next((e for _z, e, _p in reversed(werte) if e), "")
    if not werte or not eh:
        return None
    werte = [(z, e or next((x for _z, x, p2 in werte if x and p2 > p), eh), p) for z, e, p in werte]
    mm = [_imt_mm(z, e) for z, e, _p in werte]
    if any(not 0 < x <= IMT_MAX for x in mm):
        return None
    if max(mm) <= 0.9:
        return ""
    if max(mm) < 1.0:
        return None
    kurz = lambda i: f"{werte[i][0]} {'cm' if werte[i][1].lower()[0] in 'cz' else 'mm'}"  # noqa: E731
    seiten = [_seite(m.group(0)) for m in _SEITE.finditer(s)]
    g = [_grad_wort(x) if x >= 1.0 else "" for x in mm]
    name = "Intima-Media-Hyperplasie"
    if len(werte) == 2 and sorted(seiten) == ["links", "rechts"]:
        if g[0] and g[0] == g[1]:
            t = f"{g[0]}e {name} beidseits ({seiten[0]} bis {kurz(0)}, {seiten[1]} bis {kurz(1)})"
        else:
            t = " und ".join(f"{g[i]}e {name} {seiten[i]} (bis {kurz(i)})" for i in (0, 1) if g[i])
    else:
        i = mm.index(max(mm))
        se = "beidseits" if len(set(seiten)) == 2 else seiten[0] if len(set(seiten)) == 1 else ""
        t = f"{g[i]}e {name}{' ' + se if se else ''} (bis {kurz(i)})"
    return t[:1].upper() + t[1:] + "."


class _Teil:
    """Ein Abschnitt des Befundtexts mit den Zeilennummern von Befund und Ergebnis."""

    def __init__(self, titel):
        self.titel, self.b, self.e, self.kopf = titel, [], [], None

    def saetze(self, z):
        return [(i, x) for i in self.b if z[i].strip() and not z[i].lstrip().startswith("⚠") for x in _satzliste(z[i])]

    def punkte(self, z):
        return [i for i in self.e if z[i].strip() and not z[i].lstrip().startswith(("⚠", "Anmerkung:")) and not re.match(r"\s*(?:Weitere Winkelmessungen|HKA =|LCE =|AI =|CCD =)", z[i])]


KLASSE = None                                                     # satz_bibliothek trägt hier klassifikation ein
SATZLAGE = None                                                   # befund_regeln trägt hier seine Satztrennung ein (dieses Modul lädt nichts nach)


def _satzliste(zeile):
    return [zeile[a:e].strip() for a, e in SATZLAGE(zeile, ordinal=True) if zeile[a:e].strip()] if SATZLAGE else _saetze(zeile)


def _lesen(z):
    out, sek = [], ""
    for i, x in enumerate(z):
        s = x.strip()
        if s.lower().rstrip(":") in ("## befund", "## ergebnis"):
            if not out:
                out.append(_Teil(""))
            sek = "e" if "ergebnis" in s.lower() else "b"
            if sek == "e":
                out[-1].kopf = i
        elif s.startswith("## "):
            out.append(_Teil(s[3:].strip()))
            sek = ""
        elif out and sek:
            getattr(out[-1], sek).append(i)
    return out


def _satz_raus(zeile, satz):
    i = zeile.find(satz)
    return zeile if i < 0 else re.sub(r"[ \t]{2,}", " ", zeile[:i] + zeile[i + len(satz):]).strip()


def durchsicht(text, dikt, vorlage=""):
    """→ (Text, [neue Sätze]). vorlage = Gerüst des Falls (Normal-Ergebnis und IB-Lab-Sätze)."""
    if QUELLE.get() is None or not (text or "").strip():
        return text, []
    z, neu = text.split("\n"), []
    vz = (vorlage or "").split("\n")
    v_teile = {t.titel: t for t in _lesen(vz)}
    for t in _lesen(z):
        if _AUS_TITEL.search(t.titel) or t.kopf is None:
            continue
        v = v_teile.get(t.titel) or next((x for k, x in v_teile.items() if len(v_teile) == 1), None)
        for regel in (_r_symphyse, _r_intima, _r_iblab, _r_prothese, _r_nur_beschreibung, _r_normvariante, _r_beurteilbarkeit, _r_vergleich, _r_platzhalter):
            regel(t, z, neu, dikt, v, vz)
    aus = "\n".join(x for x in z if x is not None)
    return (aus, [x for x in dict.fromkeys(neu) if x]) if aus != text else (text, [])


def _erg_setzen(t, z, i, x):
    """Ergebniszeile i ersetzen („“ = weg)."""
    if x:
        m = _NR.match(z[i])
        z[i] = (m.group(0) if m else "") + x
    else:
        z[i] = None
        t.e.remove(i)


def _erg_dazu(t, z, x, vorne=False):
    """Neuer Ergebnispunkt: vor dem ersten bzw. nach dem letzten Punkt; ein Normal-Ergebnis fällt weg."""
    p = t.punkte(z)
    if not p:
        z[t.kopf] = z[t.kopf] + "\n" + x
    elif vorne:
        z[p[0]] = x + "\n" + z[p[0]]
    elif all(_NORMAL_ERG.match(z[i]) for i in p):
        z[p[0]] = x
    else:
        z[p[-1]] = z[p[-1]] + "\n" + x


def _r_symphyse(t, z, neu, dikt, v, vz):
    """Auffälligkeit an der Symphyse: im Ergebnis immer „<Grad> symphysäre Osteochondrose“, „Osteochondrosis pubis“ nie."""
    if not re.search("symphys|pubis", "\n".join(z[i] for i in t.b + t.e), re.I):
        return
    for i in list(t.b + t.e):
        x = _sym_name(z[i]) if not z[i].lstrip().startswith("⚠") else z[i]
        if x != z[i]:
            alt = _satzliste(z[i])
            z[i] = x
            neu += [y for y in _satzliste(x) if y not in alt]
    da = [i for i in t.punkte(z) if SYM_DIAGNOSE.lower() in z[i].lower()]
    for i in t.punkte(z):                                         # nur die Beschreibung diktiert: sie steht im Befund, das Ergebnis nennt die Diagnose
        x = _NR.sub("", z[i]).strip()
        if i in da or not re.search("symphys", x, re.I) or not _SYM_AUFF.search(x) or _SYM_NIE.search(x) or re.search(r",|\bund\b(?=.*(?:SI-|iliosakral|hüft|becken))|SI-Gelenk|hüft|[ck]oxarthr", x, re.I):
            continue
        g = _grade(x)
        n = (g[0] + "e " if len(g) == 1 and re.search(r"gradig$|^(?:gering|mäßig|deutlich|leicht|ausgeprägt|beginnend|diskret)$", g[0]) else "") + SYM_DIAGNOSE + "."
        n = n[:1].upper() + n[1:]
        _erg_setzen(t, z, i, "" if da else n)
        if not da:
            da.append(i)
            neu.append(n)
    ganz = [i for i in t.punkte(z) if re.fullmatch(rf"(?:[a-zäöüß]+e\s+(?:bis\s+[a-zäöüß]+e\s+)?)?{SYM_DIAGNOSE}\.?", _NR.sub("", z[i]).strip(), re.I)]
    if len(ganz) > 1:                                             # zwei Namen derselben Diagnose diktiert: ein Punkt, der mit Grad
        behalten = next((i for i in ganz if len(_NR.sub("", z[i]).split()) > 2), ganz[0])
        for i in ganz:
            if i != behalten and _NR.sub("", z[i]).strip().lower() in (_NR.sub("", z[behalten]).strip().lower(), SYM_DIAGNOSE.lower() + "."):
                _erg_setzen(t, z, i, "")
    isg = [(i, x) for i, x in t.saetze(z) if re.match(r"das iliosakralgelenk (?:ist )?(?:regelrecht|normal weit)", x, re.I)]
    for i, x in isg[1:]:                                          # derselbe Normalsatz in zwei Fassungen
        z[i] = _satz_raus(z[i], x)
    if not da and not any(re.search("symphys", z[i], re.I) for i in t.punkte(z)):
        geruest = {x for i in (v.b if v else []) for x in _satzliste(vz[i])}
        if any(re.search("symphys", x, re.I) and _SYM_AUFF.search(x) and not _SYM_NIE.search(x) and x not in geruest and re.search(
                "skleros|unregelmäß|verschmäler|osteophyt|randz", x, re.I) for _i, x in t.saetze(z)) and all(_NORMAL_ERG.match(z[i]) for i in t.punkte(z)):
            n = SYM_DIAGNOSE[:1].upper() + SYM_DIAGNOSE[1:] + "."
            _erg_dazu(t, z, n)
            neu.append(n)


def _r_intima(t, z, neu, dikt, v, vz):
    """„Intima-Media-Hyperplasie bis 1,2 mm.“ ohne diktierten Grad: der Grad folgt aus dem diktierten Wert."""
    if any(re.search(r"intima\S*\s*(?:media\S*\s*)?hyperplas", z[i], re.I) for i in t.punkte(z)):
        for i in t.punkte(z):                                     # die Beschreibung ist kein zweiter Punkt
            if re.fullmatch(r"(?:\d+\.\s+)?(?:der|die)\s+intima-?\s?media-?\s?(?:komplex|dicke)[^.;]*(?:verdickt|verbreitert|\d\s?(?:mm|cm))\.?", z[i].strip(), re.I):
                _erg_setzen(t, z, i, "")
    for i in t.punkte(z):
        x = _NR.sub("", z[i]).strip()
        m = re.fullmatch(r"(?:beidseitige\s+)?intima-?\s?(?:media-?\s?)?hyperplasie(?P<r>[^.;]*?(?:bis|von|mit|auf)[^;]*?\d+(?:[.,]\d+)?\s?(?:mm|cm)[^;]*?)\.?", x, re.I)
        w = re.findall(r"(\d+(?:[.,]\d+)?)\s?(mm|cm)", x)
        if not m or len(w) != 1 or re.search("plaque|stenose|verkalk", x, re.I) or not 1.0 <= _imt_mm(*w[0]) <= IMT_MAX:
            continue
        n = _grad_wort(_imt_mm(*w[0])) + "e " + (x if x[:1].isupper() and re.match("intima", x, re.I) else x[:1].lower() + x[1:])
        _erg_setzen(t, z, i, n[:1].upper() + n[1:])
        neu.append(n[:1].upper() + n[1:])


_IBL_ART = (                                                       # IB Lab misst dasselbe: Muster der Messung | der Diagnose/Beschreibung aus dem Diktat
    ("planus", r"abgeflachtes\s+längsgewölbe|pes\s+(?:plano|planus)", r"pes\s+planus|platt-?fuß|senk-?fuß|abflachung\s+des\s+(?:fuß)?-?(?:längs)?-?gewölbes|abgeflachtes\s+(?:fuß)?(?:längs)?gewölbe"),
    ("spreiz", r"metatarsus\s+primus\s+varus|intermetatarsalwinkel[^.]*vergrößert|vergrößert\w*\s+intermetatarsalwinkel|spreizfuß|pes\s+transvers", r"(?:pes\s+transversus\s*/\s*)?spreiz-?fuß(?:stellung)?|pes\s+transversus|divergierende\s+stellung\s+der\s+ossa\s+metatarsalia"),
    ("varus", r"varusfehlstellung", r"varus-?(?:fehlstellung|achse|abweichung)|genu\s+varum|varische\s+achs\w+|beinachse\s+[^.]*medial\s+der\s+kniegelenksmitte"),
    ("valgus", r"valgusfehlstellung", r"valgus-?(?:fehlstellung|achse|abweichung)|genu\s+valgum|valgische\s+achs\w+|beinachse\s+[^.]*lateral\s+der\s+kniegelenksmitte"))
_MARKE_Z = re.compile(r"^[A-ZÄÖÜ][\wäöüß ]{2,30}:\s+")
_IBL_BEIWORT = re.compile(rf"(?<![{_W}-]){_G}(?:e[nrms]?)?(?![{_W}])|(?<![{_W}])(?:rechts|links|beidseits|beidseitig\w*|bds|die|der|des|im|am|an|bei|einer?|eine?s?|linken?|rechten?|kniegelenk\w*|knie|fuß\w*|bein\w*|"
                          rf"verläuft|achs\w*|etwa|ca|um|mit|von|mm|cm|vorliegend\w*|bild)(?![{_W}])|[\d.,()°/ -]", re.I)


def _r_iblab(t, z, neu, dikt, v, vz):
    """IB Lab hat Fußgewölbe, Vorfuß oder Beinachse gemessen: seine Beschreibung und seine Diagnose gehen vor, der eigene Satz zum selben
    Befund steht nicht noch einmal daneben (Georg 28.12.2026). Misst IB Lab etwas anderes, bleibt das Diktat."""
    if v is None or not re.search(r"fuß|fuss|bein|ganzaufn|extremit", t.titel, re.I):
        return
    mess = lambda x: bool(re.search(r"\d\s?°|HKA|MAD", x))  # noqa: E731
    vb = [x for i in v.b for x in _satzliste(vz[i])]
    ve = [_NR.sub("", vz[i]).strip() for i in v.punkte(vz)]
    ibl_b, ibl_e = [x for x in vb if mess(x)], [x for x in ve if not _NORMAL_ERG.match(x) or mess(x)]
    if not ibl_b and not any(mess(x) for x in ibl_e):
        return
    for _art, rx_ibl, rx in _IBL_ART:
        alle = " ".join(ibl_b + ibl_e)
        m = re.search(rx_ibl, alle, re.I)
        if not m:
            continue
        ziel = next((x for x in ibl_e if re.search(rx_ibl, x, re.I) or re.search(rx, x, re.I)), "")
        seite_i = {_seite(y.group(0)) for x in ibl_b + ibl_e if re.search(rx_ibl, x, re.I) for y in _SEITE.finditer(x)}

        def eigen(x):
            x = _MARKE_Z.sub("", x)
            se = {_seite(y.group(0)) for y in _SEITE.finditer(x)}
            return x not in vb and not mess(x) and re.search(rx, x, re.I) and not _NICHT.search(x) and (
                not se or not seite_i or se <= seite_i or "beidseits" in seite_i) and not _IBL_BEIWORT.sub("", re.sub(rx, "", x, flags=re.I)).strip()
        weg_b = [(i, x) for i, x in t.saetze(z) if eigen(x)]
        weg_e = [i for i in t.punkte(z) if eigen(_NR.sub("", z[i]).strip())]
        gleich = [i for i in weg_e if _NR.sub("", z[i]).strip() == ziel]
        weg_e = [i for i in weg_e if i not in gleich] + gleich[1:]
        da = [i for i in t.punkte(z) if ziel and ziel.rstrip(".").lower() in z[i].lower()]
        if ziel and not da and (weg_e or weg_b):                  # die Kopplung hatte den gemessenen Punkt schon durch das Diktat ersetzt
            if weg_e:
                _erg_setzen(t, z, weg_e.pop(0), ziel)
            else:
                _erg_dazu(t, z, ziel)
            neu.append(ziel)
            da = [0]
        for i, x in weg_b:
            m = _MARKE_Z.match(x)
            z[i] = _satz_raus(z[i], x[m.end():] if m else x)
            if m and z[i].strip() == m.group(0).strip():          # „Gelenke:“ stand nur für diesen Satz: Zeile der Vorlage zurück
                z[i] = next((vz[j] for j in v.b if vz[j].startswith(m.group(0).strip())), None)
                if z[i] is None:
                    t.b.remove(i)
                    continue
            for y in [y for y in ibl_b if re.search(rx_ibl, y, re.I)]:
                if not any(y in z[j] for j in t.b):
                    z[i] = (z[i] + " " + y).strip()
        if da:
            for i in weg_e:
                _erg_setzen(t, z, i, "")
    achse = r"beinachse|(?:varus|valgus)-?(?:fehlstellung|achse|abweichung)|genu\s+(?:varum|valgum)"
    for y in ibl_e:                                               # gemessene Beinachse steht immer da, auch wenn das Diktat etwas anderes sagt
        if mess(y) and re.search(achse, y, re.I) and any(re.search(achse, x, re.I) for x in dikt) and not any(y.rstrip(".") in z[i] for i in t.punkte(z)):
            _erg_dazu(t, z, y)
            neu.append(y)


def _r_prothese(t, z, neu, dikt, v, vz):
    """„Intakte Knie-Totalendoprothese … ohne Nachweis von Lockerungszeichen oder eines Materialbruchs. Kein Nachweis einer periprothetischen Fraktur.“
    gilt nur, soweit das Diktat nichts davon beschreibt."""
    alle = t.saetze(z)
    for i, x in [(i, x) for n, (i, x) in enumerate(alle) if re.match(r"kein nachweis einer periprothetischen fraktur", x, re.I) and x in [y for _i, y in alle[:n]]]:
        j = z[i].rfind(x)
        z[i] = re.sub(r"[ \t]{2,}", " ", z[i][:j] + z[i][j + len(x):]).strip()
    fest = next(((i, x) for i, x in alle if re.search(r"prothese[^.]*ohne\s+nachweis\s+von\s+lockerungszeichen\s+oder\s+eines\s+materialbruchs", x, re.I)), None)
    if not fest:
        return
    i, x = fest
    kf = next((y for _j, y in alle if re.match(r"kein\s+nachweis\s+einer\s+periprothetischen\s+fraktur", y, re.I)), "")
    rest = [y for y in dikt if y.strip(" .") not in (x.strip(" ."), kf.strip(" ."))]
    ja = lambda rx: any(re.search(rx, y, re.I) and not re.search(r"(?<!\w)(?:kein\w*|ohne|nicht)(?!\w)", y, re.I) for y in rest)  # noqa: E731
    nein = lambda rx: any(re.search(rx, y, re.I) and re.search(r"(?<!\w)(?:kein\w*|ohne)(?!\w)", y, re.I) for y in rest)  # noqa: E731
    lo, ma, fr, st = _LOCKER.pattern, r"material(?:bruch|ermüd|fraktur)|implantatbruch|gebrochen", r"periprothet\w*\s+fraktur|fraktur|infraktion", r"fehlstellung|disloka|luxation|versatz|abkippung|einsinken|subsidenz"
    l_weg, m_weg = ja(lo) or nein(lo), ja(ma) or nein(r"material")
    y = x
    if l_weg and m_weg:
        y = re.sub(r"\s+ohne\s+nachweis\s+von\s+lockerungszeichen\s+oder\s+eines\s+materialbruchs", "", y, flags=re.I)
    elif l_weg:
        y = re.sub(r"von\s+lockerungszeichen\s+oder\s+eines", "eines", y, flags=re.I)
    elif m_weg:
        y = re.sub(r"\s+oder\s+eines\s+materialbruchs", "", y, flags=re.I)
    if ja(lo) or ja(ma) or ja(fr) or ja(st):
        y = re.sub(r"^intakte\s+(\w)", lambda m: m.group(1).upper(), y, flags=re.I)
    if ja(st):
        y = re.sub(r"\s+in\s+regelrechter\s+stellung", "", y, flags=re.I)
    if y != x:
        z[i] = z[i].replace(x, y, 1)
        neu.append(y)
    if kf and (ja(fr) or nein(r"fraktur")):
        for j in t.b:
            z[j] = _satz_raus(z[j], kf) if kf in z[j] else z[j]


def _r_nur_beschreibung(t, z, neu, dikt, v, vz):
    """Sätze, die eine bestätigte Diagnose als „[….]“ zur Beschreibung zählt, sind selbst diktiert nie ein eigener Ergebnispunkt."""
    nur = {_norm(m.group(1)).strip(" .") for y in _index() if y.get("aktiv") and "[" in y["_b"] and _region_passt(y, t.titel) for m in re.finditer(r"\[([^\[\]]*\.)\]", y["_b"])}
    for i in t.punkte(z) if nur else []:
        if len(t.punkte(z)) > 1 and _norm(_NR.sub("", z[i])).strip(" .") in nur:
            _erg_setzen(t, z, i, "")


def _r_normvariante(t, z, neu, dikt, v, vz):
    """Fabella, zweigeteiltes Sesambein, Os trigonum, Os peroneum, Os tibiale externum: nur Beschreibung, nie Ergebnispunkt."""
    for i in t.punkte(z):
        m0 = _NR.match(z[i])
        x = z[i][m0.end():].strip() if m0 else z[i].strip()
        if not _NV.search(x) or _NICHT.search(_NV_BEIWORT.sub(" ", x)):
            continue
        teile = re.split(r"\s*(?:,|;|(?<!\w)und(?!\w)|(?<!\w)sowie(?!\w))\s+", x.rstrip(". "))
        frei = [y for y in teile if y and not (_NV.search(y) and not _NV_BEIWORT.sub("", _NV.sub("", y)).strip())]
        if len(frei) == len(teile):
            continue
        if frei:
            n = ", ".join(frei[:-1]) + (" und " if len(frei) > 1 else "") + frei[-1] + "."
            _erg_setzen(t, z, i, n[:1].upper() + n[1:])
            neu.append(n[:1].upper() + n[1:])
            continue
        if len(t.punkte(z)) > 1:
            _erg_setzen(t, z, i, "")
        else:                                                     # nichts Auffälliges bleibt: Ergebnis der Vorlage
            n = next((_NR.sub("", vz[j]).strip() for j in (v.punkte(vz) if v else []) if _NORMAL_ERG.match(vz[j])), "Unauffällig.")
            _erg_setzen(t, z, i, n)
            neu.append(n)


def _r_beurteilbarkeit(t, z, neu, dikt, v, vz):
    """Abdomen, „eingeschränkte Beurteilbarkeit aufgrund von Meteorismus“: im Ergebnis kein eigener Punkt, sondern vor dem ersten; sonst
    nichts Auffälliges → „Soweit bei eingeschränkter Beurteilbarkeit … beurteilbar unauffälliger Befund.“ Ursache nur, wenn diktiert."""
    if not _BEURT_TITEL.search(t.titel):
        return
    x = next((y for _i, y in t.saetze(z) if _BEURT.match(y)), "") or next((_NR.sub("", z[i]).strip() for i in t.punkte(z) if _BEURT.match(_NR.sub("", z[i]).strip())), "")
    if not x:
        return
    for i in t.punkte(z):
        if (_BEURT.match(_NR.sub("", z[i]).strip()) or z[i].startswith("Soweit bei eingeschränkter Beurteilbarkeit")) and len(t.punkte(z)) > 1:
            _erg_setzen(t, z, i, "")
    p = t.punkte(z)
    rest = [i for i in p if not _NORMAL_ERG.match(z[i]) and not z[i].startswith("Soweit bei eingeschränkter Beurteilbarkeit") and not _BEURT.match(_NR.sub("", z[i]).strip()) and not _VGL.match(_NR.sub("", z[i]).strip()) and not _VGL_ALT.match(_NR.sub("", z[i]).strip())]
    if rest:
        n = x.rstrip(". ") + "."
        z[rest[0]] = n + "\n" + z[rest[0]]
    else:
        m = _BEURT.match(x)
        u = " ".join((m.group("u") or m.group("vor") or "").strip(" ,").split())
        u = re.sub(r"^(?:bei|infolge\s+von|(?:wegen|durch)(?=\s+[A-ZÄÖÜ]\S*$))\s+(?!de[rsnm]\s|eine[rsnm]?\s)", "aufgrund von ", u[:1].lower() + u[1:])
        n = "Soweit bei eingeschränkter Beurteilbarkeit" + (" " + u if u else "") + " beurteilbar unauffälliger Befund."
        ziel = next((i for i in p if not _VGL.match(_NR.sub("", z[i]).strip()) and not _VGL_ALT.match(_NR.sub("", z[i]).strip())), None)
        if ziel is None:
            _erg_dazu(t, z, n)
        else:
            z[ziel] = n
    neu.append(n)


def _r_vergleich(t, z, neu, dikt, v, vz):
    """„Im Vergleich zur Voruntersuchung vom <Datum> Befundkonstanz/-progredienz/-regredienz.“ bei jeder Untersuchung: im Befund zuerst, im
    Ergebnis derselbe Satz ohne Nummer vor den Punkten. Ohne Datum fehlt nur „vom …“."""
    def form(x):
        x = _NR.sub("", x).strip()
        m = _VGL.match(x)
        if m:
            g = (m.group("g") or "").strip()
            return f"Im Vergleich zur Voruntersuchung{' vom ' + ''.join(m.group('v').split()[1:]) if m.group('v') else ''} {g + ' ' if g else ''}Befund{m.group('w').lower()}."
        m = _VGL_ALT.match(x)
        return f"Im Vergleich zur Voruntersuchung{m.group('v') or ''} Befundkonstanz." if m else ""
    in_b = [(i, x) for i, x in t.saetze(z) if form(x)]
    in_e = [i for i in t.punkte(z) if form(z[i])]
    if not in_b and not in_e:
        return
    n = form(z[in_e[0]] if in_e else in_b[0][1])
    if len(in_b) > 1 and len({form(x) for _i, x in in_b}) > 1 or len(in_e) > 1:
        return                                                    # verschieden diktiert: nichts entscheiden
    erste = next(iter(t.saetze(z)), (None, ""))
    if not (len(in_b) == 1 and in_b[0] == erste and erste[1] == n):
        for i, x in in_b:
            z[i] = _satz_raus(z[i], x)
        bz = [i for i in t.b if z[i] and z[i].strip() and not z[i].lstrip().startswith("⚠")]
        if bz:
            z[bz[0]] = n + (" " if not re.match(r"[\wäöüßÄÖÜ -]{3,40}:", z[bz[0]]) else "\n") + z[bz[0]].lstrip()
        elif t.b:
            z[t.b[0]] = n + ("\n" + z[t.b[0]] if z[t.b[0]] else "")
        neu.append(n)
    if in_e:
        z[in_e[0]] = None
        t.e.remove(in_e[0])
    _erg_dazu(t, z, n, vorne=True)
    neu.append(n)


_PH = re.compile(r"[⟨⟦]\s*[\w&-]+\s*[⟩⟧]|<(?:Grad|Seite|Höhe|Wert|Strahl|Typ|Sehne|Datum|Ort|K&L)>")


def _r_platzhalter(t, z, neu, dikt, v, vz):
    """Nie ein leerer Platzhalter im Befund: was die KI unausgefüllt übernimmt, entfällt samt Bindewort."""
    leer = {"grade": [], "seiten": [], "konvex": "", "hoehen": [], "werte": [], "strahl": [], "satz": "", "endung": None}
    for i in t.b + t.e:
        if z[i] is None or not _PH.search(z[i]):
            continue
        for x in [y for w in z[i].split("\n") for y in _satzliste(w) if _PH.search(y)]:
            y = re.sub(r"\s+vom\s+[<⟦⟨]\s*Datum\s*[>⟧⟩]", "", x)
            y = (_fuellen(re.sub(r"⟦|⟨", "<", re.sub(r"⟧|⟩", ">", y)), leer, t.titel, i in t.b) or "") if _PH.search(y) else y
            z[i] = z[i].replace(x, y, 1).strip()
            neu.append(y)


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
            if "[" in z["_b"] + z["_e"]:
                zeile += " – was in […] steht, nur wenn diktiert; die Klammern selbst nie schreiben"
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


_VERSCHIEBUNG = re.compile(r"(?P<a>ventral|dorsal)verschiebung\s", re.I)


def _verschiebung_stelle(befund, frei, neu):
    """Bestätigt „Ventralverschiebung L5/S1 um 10 mm.“: es ersetzt „Anterolisthese L5 gegenüber S1 um etwa 30 %.“ der KI (kaiscribe-handsatz-wortlaut-n1, #973)."""
    m = _VERSCHIEBUNG.search(neu)
    h = re.search(_HOEHE_PAAR, neu, re.I)
    if not (m and h):
        return None
    art = r"(?:antero|ventro)listhes|ventral(?:verschiebung|versatz|gleiten)" if m["a"].lower() == "ventral" else r"retrolisthes|dorsal(?:verschiebung|versatz)"
    glatt = lambda x: re.sub(r"\s*(?:gegenüber|versus|auf|zu|/|-|–)\s*(?=(?:C|Th|L|S)\d)", "/", x, flags=re.I).lower()  # noqa: E731
    aus = [j for j in frei if re.search(art, befund[j], re.I) and glatt(h.group(0)) in glatt(befund[j]) and not re.search(r"(?<!\w)kein|spondylolyse", befund[j], re.I)]
    return aus[0] if len(aus) == 1 else None


_HOEHE_PAAR = r"(?:C|Th|L)\d{1,2}/(?:C|Th|L|S)?\d{1,2}"


def freie_fassung(befund, frei, neu, diktat, titel, staemme):
    """Zu einer nur als Diagnose diktierten Aussage mit bestätigtem Text darf keine freie KI-Formulierung stehen bleiben (Georg 27.12.2026
    19:44, RH11). → Nummer des Satzes, der dieselbe Höhe nennt und zu keinem diktierten Satz und keiner anderen bestätigten Zeile gehört."""
    ziel = _verschiebung_stelle(befund, frei, neu)
    if ziel is not None:
        return ziel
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


_BILD_WIE = re.compile(r"^bild\s+wie\s+bei\s+(?:eine[rm]\s+)?", re.I)


def treffer(satz, titel, andere=()):
    """Wie satz_bibliothek.klassifikation: {"id", "befund", "ergebnis", "weg", "zusatz"} oder None (Satz bleibt wörtlich)."""
    if QUELLE.get() is None:
        return None
    s = " ".join((satz or "").split()).strip().rstrip(".").strip()
    m = _BILD_WIE.match(s)
    if m and not re.search("infiltrat", s, re.I):                 # kaiscribe-unsichere-diagnosen-n1: „Bild wie bei <Diagnose>“ – Befund wie hinterlegt, Ergebnis wie diktiert
        k = treffer(s[m.end():], titel, andere) or _einer(s, titel, [x for x in andere if x and x.strip(" .") != s])      # der bestätigte Text heißt selbst „Bild wie bei …“
        return dict(k, ergebnis=s[:1].upper() + s[1:] + ".") if k and "+" not in k["id"] else None
    s_ganz = ""
    kurz = _TEP_GUT.sub("", _TEP_NEIN.sub("", s))
    if kurz != s and _TEP_NAMEN.search(kurz):
        s_ganz, s = s, kurz
    nicht = _NICHT.search(_KL.sub(" ", s))
    if nicht and nicht.group(0) not in "?:" and (
            _woertlich_beschrieben(s, titel) or _in_klammer(s, titel) or _in_diagnose(s, titel, nicht.group(0))):
        nicht = None                                              # die bestätigte Beschreibung sagt selbst „ohne …“
    if _BEURT.match(s):                                           # gilt für die ganze Untersuchung, nicht für ein Organ mit diesem Namen („Adnexen“)
        return None
    if not s or len(s) > 260 or nicht or re.search(r"mamma|mammogra|dexa|densito|osteodens", titel or "", re.I):
        return None
    andere = [" ".join(x.split()).rstrip(". ") for x in andere if x and " ".join(x.split()).rstrip(". ") != s]
    k = _einer(s, titel, andere)
    if k and s_ganz:                                              # „Status post Knie-TEP, keine Lockerungszeichen“: Ergebnis wie diktiert
        k["ergebnis"] = s_ganz[:1].upper() + s_ganz[1:] + "."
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


# ───────────────────────────── Ansagen: „Standardbeschreibung übernehmen“, „… weglassen“ ─────────────────────────────
# kaiscribe-senf-ansage-prueffaelle-n1 (Auftrag Georg Riegler 28.12.2026). Bis dahin
# verstand nur die KI diese Ansagen; jetzt löst sie das Programm auf, bevor irgendetwas gerechnet wird. Nur Übung (QUELLE).
_STD = r"standard-?\s?(?:be-?\s?schreib(?:ung(?:en)?|e)|texte?|s(?:atz|ätze)|formulierung(?:en)?|wortlaute?)"
_STD_VERB = (r"(?:übernehmen|übernommen|übernimm|übernehme|verwenden|verwendet|verwende|einsetzen|eingesetzt|einfügen|einbauen|nehmen|nimm|nutzen|"
             r"benutzen|benützen|schreiben|hinschreiben)")
_STD_ART = r"(?:(?:bitte|hier|jeweils|wieder|die|den|das|eine|unsere|meine|deine)\s+)*"
_STD_X = r"[^.!?;:]{3,90}?"
_STD_VOR = r"(?:für|bei|zu|zum|zur|von|vom|der|des)"
_STD_FORMEN = [re.compile(x, re.I) for x in (
    rf"(?<![\wäöüß])(?:bitte\s+)?(?:für|bei|zu|zum|zur|von|vom)\s+(?P<x>{_STD_X})\s*,?\s+{_STD_ART}(?P<w>{_STD}|beschreibung)\s+(?:bitte\s+|hier\s+)*{_STD_VERB}(?![\wäöüß])",
    rf"(?<![\wäöüß])(?:bitte\s+)?(?:übernimm|übernehme|verwende|nimm|nehme|nutze|benutze|setze?|schreibe?)\s+{_STD_ART}(?:für|bei|zu|zum|zur|von|vom)\s+(?P<x>{_STD_X})\s*,?\s+{_STD_ART}(?P<w>{_STD}|beschreibung)(?:\s+(?:hier\s+)?ein)?(?![\wäöüß])",
    rf"(?<![\wäöüß]){_STD_ART}(?P<w>{_STD})\s+{_STD_VOR}\s+(?P<x>{_STD_X})\s+(?:bitte\s+|hier\s+)*{_STD_VERB}(?![\wäöüß])",
    rf"(?<![\wäöüß])(?:bitte\s+)?(?:übernimm|übernehme|verwende|nimm|nehme|nutze|benutze|setze?|schreibe?)\s+{_STD_ART}(?P<w>{_STD})(?:\s+{_STD_VOR}\s+(?P<x>{_STD_X}))?(?:\s+(?:hier\s+)?ein)?(?=\s*(?:[.!?;]|$))",
    rf"(?<![\wäöüß])(?:bitte\s+)?(?:für|bei|zu|zum|zur|von|vom)\s+(?P<x>{_STD_X})\s*,?\s+{_STD_ART}(?P<w>{_STD})(?=\s*(?:[.!?;,]|$))",
    rf"(?<![\wäöüß]){_STD_ART}(?P<w>{_STD})(?:\s+{_STD_VOR}\s+(?P<x>{_STD_X}))?(?:\s+(?:bitte\s+|hier\s+)*{_STD_VERB})?(?=\s*(?:[.!?;,]|$))")]
_STD_REST = re.compile(rf"[^.!?;]*(?<![\wäöüß]){_STD}(?![\wäöüß])[^.!?;]*[.!?;]?", re.I)
OHNE_SATZ = "„{x}“: keine bestätigte Standardbeschreibung in der Wortlautliste – steht wie diktiert, bitte prüfen"
OHNE_GRAD = "„{x}“: Standardbeschreibung braucht den Grad – steht wie diktiert, bitte prüfen"
OHNE_ANGABE = "„{x}“: für die Standardbeschreibung fehlt eine Angabe (Grad, Seite, Höhe oder Maß) – steht wie diktiert, bitte prüfen"
ERSETZT = "„{x}“ ist durch die Standardbeschreibung ersetzt ({s}) – bitte prüfen"
NICHT_VERSTANDEN = "Ansage nicht verstanden, nichts übernommen: „{x}“ – bitte prüfen"


def _std_finden(t):
    """Erste Ansage im Text → (Anfang, Ende, Diagnose oder "") oder None."""
    for rx in _STD_FORMEN:
        m = rx.search(t)
        if m:
            x = re.sub(r"(?:\s+(?:bitte|hier|jeweils))+$|\s*,\s*$", "", (m.groupdict().get("x") or "").strip(" ,"), flags=re.I)
            return m.start(), m.end(), x
    return None


def _nominativ(x):
    """„den kleinen Gelenkerguss“ → „Kleiner Gelenkerguss“ (Beiwörter nach dem Hauptwort gebeugt), ohne Artikel."""
    m = re.match(r"(de[nrms]|die|das|eine[nrms]?|ein)\s+", x, re.I)
    art = m.group(1).lower() if m else ""
    w = (x[m.end():] if m else x).split()
    k = next((i for i, y in enumerate(w) if y[:1].isupper() and i), None) if w and re.search(r"e[nrms]?$", w[0]) else None
    if k and all(re.search(r"e[nrms]?$", y) or y in ("und", "bis") or y.endswith("-") for y in w[:k]):
        e = _endung(" ".join(w[k:]), None)
        if e is None:
            e = {"die": "e", "das": "es", "den": "er", "dem": "er", "der": "e"}.get(art)
        if e:
            w[:k] = [re.sub(r"e[nrms]?$", "", y) + e if re.search(r"e[nrms]?$", y) else y for y in w[:k]]
    t = re.sub(r"(\s(?:und|sowie)|,)\s+(?:die|den|das|dem|der)\s+", r"\1 ", " ".join(w), flags=re.I)
    return t[:1].upper() + t[1:]


def _std_satz(x, quellen, titel):
    """Genannte Diagnose + schon Gesagtes/Übernommenes derselben Diagnose → Satz mit Grad (Ansage vor Quelle), Seite und Höhe."""
    ohne = lambda y: re.sub(r"-?zeichen(?![\wäöüß])", "", y, flags=re.I)  # noqa: E731 – „SI-Gelenksarthrose(zeichen)“ = dieselbe Sache
    t, dx = _nominativ(x), zerlegen(ohne(x))
    k = _id(t, titel)
    for q in reversed(quellen):
        dq = zerlegen(ohne(q))
        if not dx["kern"] or not (dx["kern"] <= dq["kern"] or k and k == _id(q, titel)):
            continue
        neu = [f for f in ("grade", "seiten", "hoehen", "werte") if dx[f] and dx[f] != dq[f]]
        if not neu and (dq["kern"] == dx["kern"] or k and k == _id(q, titel)):
            return q.rstrip(". ") + ".", q
        if not dx["grade"] and dq["grade"]:
            g = re.search(rf"(?<![\w{_W}-]){_G}", q, re.I)
            e = _endung(t, None) if g else None
            if g and e is not None:
                t = dq["grade"][0][:1].upper() + dq["grade"][0][1:] + e + " " + (t if re.match(r"[A-ZÄÖÜ][\w-]*(?:\s|$)", t) and not re.match(r"\S+e[rs]?\s+[A-ZÄÖÜ]", t) else t[:1].lower() + t[1:])
        if not dx["hoehen"] and dq["hoehen"]:
            t += " " + " ".join(dq["hoehen"])
        if not dx["seiten"] and len(set(dq["seiten"])) == 1:
            t += " " + dq["seiten"][0]
        return t.rstrip(". ") + ".", q
    return t.rstrip(". ") + ".", ""


def _id(satz, titel):
    k = (KLASSE or treffer)(satz.rstrip(". ") + ".", titel)
    return k["id"] if k and not k.get("rueck") else ""


_ZEICHEN = re.compile(r"(?<=[\wäöüß])-?zeichen(?![\wäöüß])", re.I)


def _zeichen_zeile(satz, titel):
    """„SI-Gelenksarthrosezeichen“: die Liste kennt nur „SI-Gelenksarthrose“ → deren Zeile auch für diesen Namen, Ergebnis wie gesagt."""
    if not _ZEICHEN.search(satz) or _id(satz, titel):
        return None
    ohne = _ZEICHEN.sub("", satz)
    f = _finden(ohne, titel) if _id(ohne, titel).startswith("text:") else None
    return dict({k: v for k, v in f[0].items() if not k.startswith("_")}, key=f[0]["key"] + "|zeichen", namen=[_nominativ(zerlegen(satz)["rest"].strip())], e=[satz],
                wie_diktiert=True, eigen=True) if f else None


def _std_grund(satz, titel):
    """"" = hinterlegte Beschreibung da (Liste, Hausbefund, Kellgren-Tabelle mit Grad), sonst der Prüfhinweis."""
    if _id(satz, titel):
        return ""
    if re.search(r"(?:cox|gon|om|rhiz|patell?ar|radiokarpal|gelenks?)-?arthros|^\W*(?:\S+\s+)?arthros", satz, re.I) and not re.search(
            r"facett|spondyl|unko|unco|wirbel|\bSI-|\bIS-|ISG|iliosa|sa[ck]roil", satz, re.I):
        return "" if zerlegen(satz)["grade"] or _KL.search(satz) else OHNE_GRAD
    k = zerlegen(satz)["kern"]
    return OHNE_ANGABE if any(z.get("aktiv") and _region_passt(z, titel) and k - z["_rw"] in z["_vor"] for z in _index()) else OHNE_SATZ


def _einzelne(x, titel):
    """„A und B“ → [A, B], wenn der Name nicht als Ganzes hinterlegt ist."""
    if _id(_nominativ(x), titel):
        return [x]
    ks = [re.sub(r"^(?:für|bei|von|zu)\s+", "", y.strip(), flags=re.I) for y in re.split(rf"\s*,\s*(?:und\s+|sowie\s+)?|\s+(?:und|sowie)\s+(?!{_WIRBEL})", x) if y.strip()]
    return ks if len(ks) > 1 and all(re.search(r"[A-ZÄÖÜ][\wäöüß-]{3}", y) for y in ks) else [x]


_WEG_X = r"(?:(?:die|den|das|der)\s+)?(?:wort\s+)?(?P<x>[^.!?;:,]{3,80}?)"
_WEG_FORMEN = (
    re.compile(rf"(?<![\wäöüß])(?:bitte\s+)?(?:lass(?:e|en)?|nimm|nehme|nehmen)\s+(?:bitte\s+)?{_WEG_X}\s+(?:bitte\s+)?(?:weg|raus|heraus)(?![\wäöüß])", re.I),
    re.compile(rf"(?:^|(?<=[.!?;:,]))\s*(?:(?:aber|und|bitte|dabei|jedoch)\s+)*{_WEG_X}\s+(?:bitte\s+)?(?:weglassen|weg\s+lassen|weglasse|streichen|entfernen|löschen|"
               r"herausnehmen|rausnehmen|herausstreichen|rausstreichen)(?=\s*(?:[.!?;,]|$))", re.I))
_WEG_NIE = re.compile(r"prüf|pruef|warn|rote[nr]?\s+zeile|(?<!\w)(?:zum|zur|beim|nach|vor|wurde|ist|sind|wird|kein\w*|nicht)(?!\w)", re.I)
_WEG_MITTEN = re.compile(r"(?<=[\wäöüß])\s*,?\s+(?:und\s+|bitte\s+|aber\s+)?(?=(?:entferne|streiche|lösche)\s+\S)", re.I)


def weglassen(t):
    """„Lass X weg“, „X weglassen/streichen/entfernen“ → „Streiche X.“ (denselben Befehl versteht das Programm schon immer)."""
    if not re.search(r"weg|raus|streich|entfern|lösch", t or "", re.I):
        return t
    aus = re.sub(r"(?<![\wäöüß])bitte\s+(entferne|streiche|lösche)\s+", r"\1 ", t, flags=re.I)
    aus = re.sub(r"(?<![\wäöüß])(entferne|streiche|lösche)\s+(?:mir\s+)?bitte\s+", r"\1 ", aus, flags=re.I)
    for rx in _WEG_FORMEN:
        def f(m):
            if _WEG_NIE.search(m.group("x")):
                return m.group(0)
            return ("" if re.search(r"^$|[.!?]\s*$", m.string[:m.start()]) else ".") + " Streiche " + m.group("x").strip() + "."
        aus = rx.sub(f, aus)
    if not re.search(r"(?:^|[.!?;:]\s*)(?:bitte\s+)?(?:entferne|streiche|lösche)\s", aus, re.I) or _WEG_MITTEN.search(aus):
        aus = _WEG_MITTEN.sub(lambda m: m.group(0) if re.search(r"(?:^|[.!?;:]\s*)\S+$", aus[:m.start()]) and not re.search(
            r"[,]", m.group(0)) and len(aus[:m.start()].split()) == 1 else ". ", aus)
    if aus == t:
        return t
    aus = aus[:1].upper() + aus[1:]
    aus = re.sub(r"\s*[,;:]?\s*\.(?:\s*[.,;])+|\s*[,;]\s*\.(?=\s)", ".", " ".join(aus.split()))
    return re.sub(r"(?<=\.\s)[a-zäöü]", lambda m: m.group(0).upper(), re.sub(r"\s+\.", ".", aus))


def ansagen(ereignisse, titel, uebernommen=None, schritte=None):
    """Ansagen des Arztes auflösen → (Ereignisse, Prüfhinweise). „Standardbeschreibung übernehmen“ wird zum Diktat der genannten
    Diagnose; die Beschreibung setzt danach das Programm aus der Liste ein (treffer). Ohne bestätigten Satz bleibt die Diagnose,
    wie sie gesagt ist, mit Prüfhinweis. uebernommen(text) → Sätze der im Text übernommenen Vorschläge (Seite/Höhe von dort);
    schritte(text) → [(Satz, Befehlsart oder "")]. Aufruf über nur_befund.ansagen."""
    q = QUELLE.get()
    if not q or not ereignisse:
        return ereignisse, []
    aus, gesagt, marken = [], [], []                              # marken = [(Ereignis, Satz, Hinweise, ohne bestätigten Satz?, Zeile)]
    for e in ereignisse:
        e = dict(e or {})
        t = str(e.get("text") or "")
        if (e.get("art") or "diktat") == "diktat" and t:
            t = weglassen(t)
            for _n in range(12):
                m = _std_finden(t)
                if m is None or not re.search(_STD, t[m[0]:m[1]], re.I) and not m[2]:
                    break
                t = _std_aufloesen(t, m, e, titel, gesagt, uebernommen, marken, aus)
            r = _STD_REST.search(t)
            if r:                                                 # Rest, den keine Form trifft: nie in den Befund
                marken.append((len(aus), "", [NICHT_VERSTANDEN.format(x=r.group(0).strip(" .,;"))], False, None))
                t = " ".join((t[:r.start()] + " " + t[r.end():]).split())
            if t != str(e.get("text") or ""):
                e["text"] = t if t.strip(" .") else ""
            gesagt += (uebernommen(t) if uebernommen else []) + _saetze_v(t)
        aus.append(e)
    marken = _ohne_zurueckgenommene(aus, marken, schritte)
    frei, dazu = [m[1] for m in marken if m[3]], [m[4] for m in marken if m[4]]
    if frei or dazu:                                              # ohne bestätigten Satz: der Name selbst ist der Text – die KI erfindet nichts dazu
        marke = (id(q.get("texte")), tuple(dict.fromkeys(frei)), tuple(z["key"] + z["e"][0] for z in dazu))
        if (_CACHE.get("frei") or (None,))[0] != marke:           # gleiche Liste → gleicher Index (Aufbau dauert bei der echten Liste Sekunden)
            zeilen = [{"key": f"ohne|{r}|{x}", "region": r, "befund": x.rstrip("."), "b": [x], "e": [x], "namen": [x.rstrip(".")], "rueck": [], "weg": [],
                       "aktiv": True, "eigen": True, "wie_diktiert": True} for x in dict.fromkeys(frei) for r in _REGION]
            _CACHE["frei"] = (marke, list(q.get("texte") or []) + zeilen + dazu, q)
        QUELLE.set(dict(q, texte=_CACHE["frei"][1], ohne=sorted(set(frei))))
    return [e for e in aus if e.get("text") or "text" not in e or (e.get("art") or "diktat") != "diktat"], list(dict.fromkeys(h for m in marken for h in m[2]))


def _std_aufloesen(t, m, e, titel, gesagt, uebernommen, marken, aus):
    """Eine gefundene Ansage in t → t mit der diktierten Diagnose an ihrer Stelle."""
    a, b, x = m
    vor, nach = t[:a].rstrip(" ,;"), t[b:].lstrip(" .,;!")
    vorher = _saetze_v(vor)
    quellen = gesagt + [y for y in (uebernommen(vor) if uebernommen else [])] + vorher
    diktiert = {_norm(z).rstrip(". ") for z in vorher + [y for d in aus for y in _saetze_v(str(d.get("text") or ""))]}
    if not x:
        alle = [y for y in quellen if re.search(r"[A-ZÄÖÜ]", y) and not _NICHT.search(y)]
        x = alle[-1].rstrip(". ") if alle else ""
        if not x:
            marken.append((len(aus), "", [NICHT_VERSTANDEN.format(x=" ".join(t[a:b].split()))], False, None))
    neu = []
    for y in _einzelne(x, titel) if x else []:
        satz, von = _std_satz(y, quellen, titel)
        zz = _zeichen_zeile(satz, titel)
        grund = "" if zz else _std_grund(satz, titel)
        h = [grund.format(x=satz.rstrip("."))] if grund else []
        if _norm(satz).rstrip(". ") not in diktiert:
            neu.append(satz)
            if von:
                e["statt"] = [*(e.get("statt") or []), (satz, von)]        # steht im Vorschlag: dort ersetzen, nicht dazustellen
            rest = re.search(r"\s(?:mit|bei)\s.*[A-ZÄÖÜ].*$", von.rstrip(". "))
            if rest and not grund and rest.group(0) not in satz:
                h.append(ERSETZT.format(x=rest.group(0).strip(), s=satz.rstrip(".")))
        marken.append((len(aus), satz, h, bool(grund), zz))
    return " ".join(z for z in ((vor + ("" if vor[-1:] in ".!?:" else ".")) if vor else "", " ".join(neu), nach) if z)


def _ohne_zurueckgenommene(ereignisse, marken, schritte):
    """„Rückgängig“ nach der Ansage nimmt auch ihren Hinweis und ihre Zeile zurück."""
    if not marken or not schritte or not any(re.search("rückgängig|rueckgaengig", str(e.get("text") or ""), re.I) for e in ereignisse):
        return marken
    stapel, weg = [], set()
    for n, e in enumerate(ereignisse):
        for s, art in schritte(str(e.get("text") or "")):
            if art == "rueckgaengig":
                weg |= stapel.pop() if stapel else set()
            else:
                stapel.append({i for i, m in enumerate(marken) if m[0] == n and m[1] and _norm(m[1]).rstrip(". ") == _norm(s).rstrip(". ")})
    return [m for i, m in enumerate(marken) if i not in weg]


def wie_gesagt(satz):
    """Diagnose nach „Standardbeschreibung übernehmen“, zu der es keinen bestätigten Satz gibt: bleibt, wie sie gesagt ist."""
    return any(_norm(satz).rstrip(". ") == _norm(x).rstrip(". ") for x in (QUELLE.get() or {}).get("ohne") or ())


def _saetze_v(t):
    return [y.strip() for x in _satzliste(t or "") for y in re.split(r"(?<=[a-zäöüß][:;])\s+|,\s+", x) if y.strip(" .")]


def ohne_satz(text, satz):
    """text ohne diesen Satz bzw. ohne den Ergebnis-Satz derselben Diagnose → Text."""
    k = lambda x: zerlegen(re.sub(r"-?zeichen(?![\wäöüß])", "", x, flags=re.I))["kern"]  # noqa: E731
    ks = k(satz)
    return " ".join(x for x in _satzliste(text or "") if _norm(x).rstrip(". ") != _norm(satz).rstrip(". ") and not (k(x) and k(x) <= ks))

