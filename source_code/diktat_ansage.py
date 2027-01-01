"""Ansage der Untersuchung und Hörfehler des Nervendiktats (kaiscribe-nerven-regeln-0101-n1, Georg Riegler 01.01.2027). Übung und Ordi, nur rg.

Arbeitet am Diktattext, bevor die Kette Sätze daraus macht – Live-Anzeige, Regeln und KI lesen dieselbe Fassung:
1. ansage_trennen(): „Sonographie des Nervus ulnaris geringe Verdickung …“, „MRT des Kniegelenks rechts Ruptur …“ → die Ansage wird ein eigener
   Satz. Sie bestimmt Überschrift, Nerv und Seite und steht nie im Befund. Gilt für alle Untersuchungen, auch ohne Satzzeichen.
2. Eine verhörte Ansage („Sono Kaffee des Nervus radialis“) zählt trotzdem als Ansage: entscheidend ist der genannte Nerv.
3. nerv_glaetten(): Hörfehler, die nur im Nervendiktat gelten (Osborne Faszie, mäßiggradig, Denervationsödem …), und Aussagen ohne Satzzeichen.
4. klammern(): „Klammer auf … Klammer zu“ auch mit einer Abkürzung in der Klammer.
Seite, Grad und Zahl werden nie ergänzt. Tests: tests/offline/test_nerven_regeln_0101.py, Soll-Fälle NR-*."""
from __future__ import annotations

import difflib
import re

import nervensono as ns

_K = re.I
_A, _E = r"(?<![a-zäöüß])", r"(?![a-zäöüß])"
ANSAGE_GELESEN = "„{s}“ als Ansage der Untersuchung gelesen – steht nicht im Befund, bitte prüfen"
NERV_WAEHLEN = "Nerv nicht erkannt, bitte wählen: Knopf neben dem Befund oder Nerv nachdiktieren – „{s}“ hat noch kein Ergebnis"
# Für die Spracherkennung, solange ein Nervenfall offen ist. Adaption, Adaptation und Koaptation meinen dasselbe; der Wortlaut bleibt wie diktiert.
STT_BEGRIFFE = ("Sonographie des Nervus", "Nervenadaptation", "Nervenadaption", "Nervenkoaptation", "Adaptationsstelle", "Koaptationsstelle", "Nervendehiszenz", "Osborne Faszie",
                "Sulcus-nervi-ulnaris-Syndrom", "mäßiggradige Verdickung", "mäßiggradiges", "Axonotmesis", "Denervationsödem", "Handgelenksextensoren", "Ellbogenflexion", "Lumbrikalmuskulatur")
_WAHL = "nerv:"                      # id der Auswahlknöpfe „N. radialis“ (Ereignis „klass“, gleicher Knopf in Übung und Ordi)

_SEITE = r"(?:rechts|links|beidseits|beidseitig|bds\.?)"
_EBENEN = r"(?:in\s+(?:\d|einer|zwei|drei|vier)\s+ebenen?|a\.?\s?-?\s?p\.?|(?:mit|ohne|nach)\s+kontrastmittel(?:gabe)?|nativ|stehend|im\s+stehen|unter\s+belastung)"
_METHODE = (r"(?:(?:hochauflösende[rn]?|native|knöcherne)\s+)?(?:(?:nerven\s?-?|duplex\s?-?|farbduplex\s?-?)?(?:sonogra(?:ph|f)ie|ultraschall(?:untersuchung)?|sono)|röntgen(?:untersuchung|aufnahmen?|bild)?|"
            r"mrt?|magnetresonanztomogra(?:ph|f)ie|kernspintomogra(?:ph|f)ie|ct|computertomogra(?:ph|f)ie|digitale\s+volumentomogra(?:ph|f)ie|dvt)")
_METHODE_KURZ = ((re.compile(r"(?:magnetresonanz|kernspin)tomogra(?:ph|f)ie", _K), "MRT"), (re.compile(r"computertomogra(?:ph|f)ie", _K), "CT"))
# Womit ein Befund nach der Ansage weitergeht, ohne dass ein Satz beginnt: dann ist der Nerv selbst das Subjekt („… im Sulcus verdickt“)
_WEITER = re.compile(r"(?:im|am|in|an|auf|bei|knapp|proximal|distal|oberhalb|unterhalb|zeigt|ist|stellt|wird|weist|verläuft|verdickt|aufgetrieben|eingeengt|komprimiert|deutlich\s+verdickt|luxiert)" + _E, _K)
_NICHT_TRENNEN = re.compile(r"(?:un\s?-?auff|o\.?\s?b\b|ohne\s+(?:path|befund|auff)|normal|regelrecht|und" + _E + r"|sowie" + _E + r"|oder" + _E + r"|nervus|nervi|n\.|[.!?]|$)", _K)
_EINGRIFF = re.compile(r"gezielt|gesteuert|blockade|injektion|infiltration|intervention|hydrodiss|bot[ou][lx]|punktion", _K)
_KEIN_ANSAGEWORT = re.compile(r"(?:aufsuch|verfolg|ramus|rami" + _E + r"|sul[ck]us|atroph|auffäll|schad|schäd|trauma|troph|plas|path|itis|ose" + _E + r"|om" + _E + r"|lyse|naht|riss|ruptur|ödem|lähm|parese|dick|eng|breit|schwell|treib|läsion|komp|luxat|verlag|schnapp|narb|fraktur|"
                              r"status|zustand|verlauf|verläuf|ast" + _E + r"|äste|abgang|aufteil|teilung|bereich|höhe|nähe|umgebung|kaliber|querschn|fläche|breite|kontinu|motil|struktur|textur|echo|signal|darstell|"
                              r"befund|bild|zeichen|syndrom|affekt|irrit|reiz|schädig|verletz|durchtrenn|resekt|transpl|rekonstr|adapt|koapt|operat|release|neuro|axono|block|infiltr|injekt|variante|anomal|"
                              r"defekt|stumpf|hämat|zyste|gangl|tumor|raumford|ummauer|ummantel|verwachs|entzünd|kontroll|verdacht|kein|ohne|nicht|patient|klin|schmerz|funktion|nachweis|ausfall|test|tinel|"
                              r"musk|sehne|faszie|arteri|vene|knochen|ligament|anastomos|innerv|versorg|mitte|drittel|segment|anteil|rand|hülle|faszik|wurzel|strang)", _K)
_ANSAGE_KLANG = ("sonographie", "sonografie", "ultraschall", "nervensonographie", "nervenultraschall", "hochauflösendesonographie")


def _gross(t):
    return t[:1].upper() + t[1:]


def _klang(w):
    """Wie sehr klingt das nach „Sonographie“ bzw. „Ultraschall“? 0 … 1"""
    w = re.sub(r"[^a-zäöüß]", "", w.lower())
    return max(difflib.SequenceMatcher(None, w, x, autojunk=False).ratio() for x in _ANSAGE_KLANG) if w else 0.0


_NERVNAME = re.compile(r"(?:(?P<art>des|der|vom|von|dem|am|im|den)\s+)?(?P<vs>(?:rechten?|linken?)\s+)?(?P<w>(?:nervus|nervi|nerven|nervs|nerv|n\.|plexus)\s+)(?=[a-zäöüß]{4,})", _K)
_NAME_ENDE = re.compile(r"(?:\s+(?:femoris|lateralis|medialis|major|minor|magnus|superficialis|profundus|communis|posterior|anterior|longus|superior|inferior|brachialis|cervicalis|brachii|antebrachii|dorsalis|palmaris|"
                        r"(?:und|sowie)\s+(?:des\s+)?(?:nervus\s+|n\.\s+)?ilioinguinalis))*", _K)


def _nerv_nach(s):
    """Nerv unmittelbar am Anfang von s („des Nervus ulnaris rechts …“) → (Match Artikel/Seite, Ende des Namens) oder None."""
    m = _NERVNAME.match(s)
    if m is None:
        return None
    von = m.start("w")
    n = ns.nerv_finden(s[von:von + 70])
    if n is None or n.start > len(m.group("w")) + 1 or ns._DIAGNOSE_NAME.search(s[von + n.start:von + n.ende + 12]):
        return None
    ende = von + n.ende
    return m, ende + _NAME_ENDE.match(s[ende:]).end()


def _ansage_nerv(s, erster):
    """Satz beginnt mit der (auch verhörten) Ansage einer Nervensonographie → (Ansage, Rest, gelesene Wörter oder "") oder None."""
    worte = list(re.finditer(r"\S+", s))[:7]
    for k in range(0, min(len(worte), 5)):
        pos = worte[k].start()
        t = _nerv_nach(s[pos:])
        if t is None:
            continue
        m, ende = t
        vor = s[:pos].strip(" ,;:")
        fremd = [w for w in re.findall(r"[A-Za-zÄÖÜäöüß-]+", vor) if w.lower() not in ns._KOPF_FUELL]
        if re.search(r"\d", vor) or _EINGRIFF.search(vor) or not vor and not m.group("art"):
            return None                         # „Nervus ulnaris im Sulcus verdickt“: kein Ansagewort, bisheriger Weg
        gelesen = ""
        if fremd:
            wort = " ".join(fremd)
            if _KEIN_ANSAGEWORT.search(vor):
                return None                     # „Hypoplasie des Nervus medianus“, „Unauffälliger Befund entlang des Nervus …“
            klingt = (_klang(wort) >= 0.55 or bool(re.search(_A + r"(?:sono\w*|ultraschall\w*)" + _E, vor, _K))) and not re.search(r"atroph|plasie|pathie|szinti", wort, _K)
            if not klingt and (not erster or not m.group("art") or m.group("art").lower() not in ("des", "der", "vom", "von") or max(map(len, fremd)) > 10 or ns.patho(s[:pos])):
                return None                     # unbekanntes langes Fachwort: lieber stehen lassen
            gelesen = "" if klingt else vor
        elif not re.search(_METHODE, vor, _K) or re.search(r"\bram(?:us|i)\b", vor, _K):
            return None
        name = s[pos + m.start("w"):pos + ende]
        sd = re.match(r"\s*,?\s*(?:auf\s+der\s+(?:rechten|linken)\s+seite|" + _SEITE + ")" + _E, s[pos + ende:], _K)
        rest = s[pos + ende + (sd.end() if sd else 0):]
        seite = ns.seite_finden(sd.group(0)) if sd else ns.seite_finden(vor + " " + (m.group("vs") or ""))
        return f"Sonographie des {_gross(name) if name[:1].islower() and not name.startswith('n.') else name}{' ' + seite if seite else ''}", rest, gelesen
    return None


_ALLG = re.compile(r"^\s*(?P<m>" + _METHODE + r")\s+(?:(?:des|der|vom|von|am|beider|beide)\s+)?(?P<r>\S.*)$", _K)


def _region_ende(r, titel, regionen):
    """Ende der Regionsangabe am Anfang von r („Kniegelenks rechts in 2 Ebenen | Ruptur …“) oder 0. Region = nennt ein Titelwort oder eine bekannte Region."""
    stamm = {w[:6].lower() for t in titel for w in re.findall(r"[A-Za-zÄÖÜäöüß]{4,}", t)} - {"sonogr", "hochau", "unauff", "ebenen", "beids", "beidse", "rechts", "links"}
    w = list(re.finditer(r"[^\s,;:.]+", r))[:5]
    ende = 0
    for k, x in enumerate(w):
        if re.fullmatch(r"(?:rechten?|linken?|beider|beiden|der|des|und|gesamten|ganzen|oberen|unteren)", x.group(0), _K):
            continue
        if k and re.search(r"[,;:.]", r[w[k - 1].end():x.start()]):
            break
        if x.group(0)[:6].lower() in stamm or regionen(x.group(0)):
            ende = x.end()
            if not (k + 1 < len(w) and re.fullmatch(r"und|sowie", w[k + 1].group(0), _K)):
                break                           # „Sonographie Abdomen Leber vergrößert“: die Leber gehört schon zum Befund
        elif k > 1:
            break
    if not ende:
        return 0
    z = re.match(r"\s+(?:stationen?|regionen?|region|übersicht|bereich\w*|weichteile|gelenke?s?|abschnitte?|organe)" + _E, r[ende:], _K)
    ende += z.end() if z else 0
    m = re.match(r"(?:\s*,?\s*(?:" + _SEITE + "|" + _EBENEN + r")(?![a-zäöüß]))+", r[ende:], _K)
    return ende + (m.end() if m else 0)


_OHNE_METHODE = re.compile(r"^\s*(?P<a>[A-ZÄÖÜ][\wäöüß-]+(?:\s+(?:und|sowie)\s+[A-ZÄÖÜ][\wäöüß-]+)?(?:\s+" + _SEITE + r")?\s+in\s+(?:\d|zwei|drei|vier)\s+Ebenen)\s*[,:;]?\s+(?=\S)", _K)


def _ansage_allgemein(s, titel, regionen):
    """„MRT des Kniegelenks rechts Ruptur des Innenmeniskus“ → („MRT des Kniegelenks rechts“, „Ruptur des Innenmeniskus“) oder None."""
    m = _ALLG.match(s)
    if m is None:
        o = _OHNE_METHODE.match(s)              # „Kniegelenk rechts in 2 Ebenen geringer Erguss“
        if o is None or not _region_ende(o.group("a"), titel, regionen) or len(s[o.end():].split()) < 2:
            return None
        kopf, rest, region = o.group("a").strip(), s[o.end():], o.group("a")
    else:
        e = _region_ende(m.group("r"), titel, regionen)
        if not e:
            return None
        kopf, rest, region = s[:m.start("r") + e].strip(), m.group("r")[e:], m.group("r")[:e]
    kurz = kopf
    for rx, neu in _METHODE_KURZ:
        kurz = rx.sub(neu, kurz)
    if not rest.strip(" ,.;:-–!?"):             # der Satz ist nur die Ansage: bisheriger Weg, nur „Magnetresonanztomographie“ kennt er nicht
        return (kurz + ".", "") if kurz != kopf else None
    wort = [t for t in titel if _region_ende(region, [t], lambda _w: frozenset())]
    passt = wort or [t for t in titel if regionen(region) & regionen(t)]
    sd, n = ns.seite_finden(kopf), set(re.findall(r"\d", kopf))
    if len(passt) == 1 and sd in ("", ns.seite_finden(passt[0])) and n <= set(re.findall(r"\d", passt[0])):
        if len(titel) == 1:
            return "", rest                     # sagt nur, was die Überschrift schon weiß
        if wort:                                # mehrere Untersuchungen: die Ansage wählt den Abschnitt („Kniegelenk rechts: …“)
            return re.sub(r"\s+in\s+\d+\s+Ebenen.*$|:\s*$", "", passt[0].strip(), flags=_K) + ":", rest
    return kurz + ".", rest


_ABK = r"(?:z\.\s?B|ca|bzw|ggf|evtl|inkl|incl|max|min|bds|li|re|v\.\s?a|V\.\s?a|St\.\s?p|Z\.\s?n|z\.\s?n|n|N|M|m|R|r|Mm|Nn|Rr|Lig|lig|A|V|a|v|p|o\.\s?B|sog|dig|Dig|D\.\s?d|u\.\s?a|d\.\s?h|Nr|Abb)"
_SATZ = re.compile(r"(?:(?<=[.!?])|(?<=\s[Pp]unkt))\s+(?=[A-ZÄÖÜ„\"(])")


def _saetze(t):
    """Grobe Satzgrenzen; „N. ulnaris“, „ca. 5“, „2. Finger“ trennen nicht."""
    aus, pos = [], 0
    for m in _SATZ.finditer(t):
        if re.search(r"(?<![A-Za-zäöüßÄÖÜ])" + _ABK + r"\.$", t[pos:m.start()]) or re.search(r"(?<![\d,])\d{1,2}\.$", t[pos:m.start()]):
            continue
        aus.append(t[pos:m.end()])
        pos = m.end()
    return aus + [t[pos:]]


def _erster_fall(x):
    """„geringer Verdickung am …“ → „geringe Verdickung am …“, „einem kleinen Neurom“ → „kleines Neurom“ (nach „mit“)."""
    w = re.sub(r"^eine[rm]\s+", "", x, flags=_K).split()
    vorn = []
    while w and w[0][:1].islower():
        vorn.append(w.pop(0))
    if not w:
        return x
    endung = "e" if re.search(r"(?:ung|(?<!gangl)ion|ie|itis|ose|enz|ur|e)$", w[0]) else "es" if re.search(r"(?:syndrom|ödem|neurom|lipom|ganglion|hämatom|band)$", w[0], _K) else "er"
    return " ".join([re.sub(r"(?<=[a-zäöüß]{3})e[rnm]$", endung, v) for v in vorn] + w)


def ansage_trennen(text, titel=(), nerv=False, regionen=lambda _w: frozenset()):
    """Diktat → (Diktat mit der Ansage als eigenem Satz, [Hinweise])."""
    aus, hinw, erster = [], [], True
    for s in _saetze(text):
        lz = re.match(r"\s*", s).group(0)
        k = s.strip()
        a = _ansage_nerv(k, erster) if nerv else None
        if a is not None:
            kopf, rest, gelesen = a
            r = rest.lstrip(" ,;:-–")
            fest = r.strip(" .!?") == ""
            if gelesen:
                hinw.append(ANSAGE_GELESEN.format(s=k[:k.find(r)].strip(" .,;:") if not fest and r in k else k.strip(" .")))
            if fest:
                k = kopf + "."
            elif _NICHT_TRENNEN.match(r):
                k = kopf + rest                 # „… rechts unauffällig.“, „… und des Nervus ulnaris“: wie bisher, nur das Ansagewort stimmt jetzt
            elif re.match(r"mit\s", r, _K):
                k = f"{kopf}. {_gross(_erster_fall(re.sub(r'^mit ', '', ' '.join(r.split()), flags=_K)))}"
            elif _WEITER.match(r):
                k = f"{kopf}. {kopf.split(' des ', 1)[1]} {r}"
            else:
                k = f"{kopf}. {_gross(r)}"
        elif (b := _ansage_allgemein(k, titel, regionen) if not nerv else None) is not None:
            kopf, rest = b
            r = rest.lstrip(" ,;:-–")
            if not r.strip(" .!?"):
                k = kopf
            elif not _NICHT_TRENNEN.match(r) and not _WEITER.match(r) and not re.match(r"(?:mit|ohne|nach|zur?|zum|vom|von|bis|bei|wegen|empf|nicht|als)" + _E, r, _K) \
                    and not re.search(r"empfohlen|empfehl|indiziert|angeraten|ergänzend", k, _K) \
                    and len(r.split()) > 1:
                k = f"{kopf} {_gross(r)}" if kopf else _gross(r)
        aus.append(lz + k + (re.search(r"\s*$", s).group(0) if k else ""))
        erster = erster and not k.strip()
    return "".join(aus), hinw


# ───────────────────────────── Klammern ─────────────────────────────
_KL = re.compile(r"[\s,;]*" + _A + r"klammer\s+auf" + _E + r"[\s,;:]*(?P<i>(?:(?!klammer\s+(?:auf|zu)).)+?)[\s,;]*" + _A + r"klammer\s+zu" + _E, _K)


def klammern(t):
    """„Klammer auf z.B. Druckschädigung Klammer zu“ → „(z. B. Druckschädigung)“ – der Punkt der Abkürzung schließt die Klammer nicht."""
    return _KL.sub(lambda m: " (" + re.sub(r"\bz\.\s?B\.\s*", "z. B. ", m.group("i").strip(" .,;")) + ")", t) if re.search(r"klammer", t, _K) else t


# ───────────────────────────── Hörfehler im Nervendiktat ─────────────────────────────
_GRAD_KURZ = {"mäßig": "mäßiggradig", "maessig": "mäßiggradig", "mässig": "mäßiggradig", "gering": "geringgradig", "mittel": "mittelgradig", "hoch": "hochgradig"}
_LAESION = r"(?:verdickung|verbreiterung|auftreibung|schwellung|einengung|kompression|druckläsion|abflachung|atrophie|affektion|läsion|denervation|reduktion|narb)"
_NEUTRUM = r"(?:\w*[\s-]*(?:nervi?[\s-]+|n\.\s*)?(?:ulnaris[\s-]*)?\w*syndrom|sul[ck]us|[kc]arpal\s?-?tunnel|[kc]ubital\s?-?tunnel|supinator|pronator|loge|guyon|\w*ödem)"


def _grad_syndrom(m):
    return _gleich(m.group("g"), _GRAD_KURZ[m.group("g").lower()] + "es ")


def _gleich(alt, neu):
    return _gross(neu) if alt[:1].isupper() else neu


_HOER = [
    (re.compile(_A + r"(?!osborne[\s-]faszie)(?:os|aus|ors|ost|oss|es|as)[\s-]?[bw](?:o|u|ou|e|a)r+(?:n|m)?e?(?:s|sche[nrs]?|'s)?[\s-]*(?:faszie|fazie|fascie|fas[cz]ia|phase|farce|vasi?e|fasie)" + _E, _K), "Osborne Faszie"),
    # „mäßiger die Sulcus…syndrom“, „mäßig gerade …“: nur vor einer Diagnose bzw. einem Nervenbefund
    (re.compile(_A + r"(?P<g>gering|mäßig|mässig|maessig|mittel|hoch)(?:er|e|es)?\s*(?:die|der|das|gerade[sr]?|grade[sr]?|gradig|grad(?:iges)?|gradi)(?:\s+es)?\s+(?=" + _NEUTRUM + ")", _K), _grad_syndrom),
    (re.compile(_A + r"(?P<g>gering|mäßig|mässig|maessig|mittel|hoch)(?:er|e)?\s+(?:gerade|grade|gradige?|die)\s+(?=" + _LAESION + ")", _K), lambda m: _gleich(m.group("g"), _GRAD_KURZ[m.group("g").lower()] + "e ")),
    (re.compile(_A + r"(?P<w>messbar|messegradig|messgradig|maßgradig|massgradig|messiggradig|massiggradig)(?P<e>e[rsnm]?)\s+(?=" + _LAESION + ")", _K),
     lambda m: _gleich(m.group("w"), "mäßiggradig" + m.group("e") + " ")),
    (re.compile(_A + r"ell(?:en)?bogen[\s-]+(flexion|extension|beugung|streckung)" + _E, _K), lambda m: "Ellbogen" + m.group(1).lower()),
    (re.compile(r"(bei\s+(?:der\s+)?(?:ell(?:en)?bogen|arm)?(?:flexion|beugung))\s+der\s+(?=Osborne Faszie)", _K), r"\1 durch die "),
    (re.compile(_A + r"denervations?[\s-]*syndrom(e?s|e)?" + _E, _K), lambda m: "Denervationsödem" + ("s" if (m.group(1) or "").endswith("s") else "")),
    (re.compile(_A + r"(der|die|den)\s+handgelenks?[\s-]*(?:extensoren|extension(?:en)?|extensor|strecker)" + _E, _K), lambda m: m.group(1) + " Handgelenksextensoren"),
    (re.compile(_A + r"kein(e)?\s+nachweis\s+in\s+der\s+(?=(?:nerven\s?-?)?(?:dehiszenz|verdickung|kompression|einengung|auftreibung|läsion|schwellung|unterbrechung|durchtrennung)|kontinuitäts)", _K),
     lambda m: _gleich(m.group(0), "kein Nachweis einer ")),
    (re.compile(_A + r"nerven[\s-]+(dehiszenz|ad[ao]pt(?:at)?ion|koaptation|coaptation|naht|verdickung|kompression|läsion|motilität)" + _E, _K), lambda m: "Nerven" + re.sub("^coapt", "koapt", re.sub("^adopt", "adapt", m.group(1).lower()))),
    (re.compile(_A + r"(ad[ao]pt(?:at)?ions|[kc]oaptations?)[\s-]*stelle(n?)" + _E, _K), lambda m: _gross(re.sub("^c", "k", re.sub("^adopt", "adapt", m.group(1).lower()))).rstrip("s") + "sstelle" + m.group(2)),
    (re.compile(_A + r"eben[\s-]+dort" + _E, _K), lambda m: _gleich(m.group(0), "ebendort")),
    (re.compile(_A + r"handgelenks?[\s-]+(extensoren)" + _E, _K), r"Handgelenks\1"),
]
# Aussage ohne Satzzeichen davor: nach einem abgeschlossenen Nervenbefund beginnt eine neue („… 17 mm² funktionell deutliche Abflachung des Nervs …“)
_GRADADJ = r"(?:(?:geringst|gering|mäßig|mässig|mittel|hoch|leicht|deutlich|diskret|minimal|ausgeprägt|beginnend|moderat|erheblich)(?:gradig)?e[rs]?\s+)"
_NEU = re.compile(r"(?<=[a-zäöüß²)])(?P<sep>\s*,\s*|\s+)(?=(?:(?:funktionell|dynamisch|zusätzlich|außerdem|weiters)\s+(?:" + _GRADADJ + r")?(?:abflachung|einengung|kompression|luxation|verdickung)|" + _GRADADJ
                  + r"(?:abflachung|luxation|(?:\w+muskel)?atrophie(?:zeichen)?|denervationsödem))" + _E + ")", _K)
_OFFEN = re.compile(r"(?:^|\s)(?:mit|bei|ohne|und|sowie|oder|durch|wie|als|einer?|eines|einem|einen|der|die|das|des|dem|den|im|am|in|an|auf|von|vom|zur|zum|zu|kein\w*|nicht|funktionell|dynamisch|zusätzlich|geringe?[rs]?|"
                    r"deutliche?[rs]?|noch|auch|begleitende[rn]?|neben|trotz|nach|wegen|aufgrund)$", _K)


def _trennen(t):
    def f(m):
        vor = t[:m.start()]
        satz = re.split(r"[.!?]\s", vor)[-1]
        if _OFFEN.search(satz.rstrip(" ,")) or len(satz.split()) < 3:
            return m.group(0)
        return ". "
    t2 = _NEU.sub(f, t)
    return re.sub(r"(?<=[a-zäöüß²)])\. ([a-zäöü])(?=\w*\s)", lambda m: ". " + m.group(1).upper(), t2) if t2 != t else t


_ANSAGE_MITTEN = re.compile(r"(?<=[a-zäöüß²)])\s+(?=(?:hochauflösende\s+)?(?:nerven\s?-?)?(?:sonogra(?:ph|f)ie|ultraschall)\s+(?:(?:des|der|vom)\s+)?(?:(?:rechten|linken)\s+)?(?:nervus|nervi|n\.|plexus)\s)", _K)


def nerv_glaetten(t):
    for rx, neu in _HOER:
        t = rx.sub(neu, t)
    t = _ANSAGE_MITTEN.sub(lambda m: m.group(0) if _OFFEN.search(t[:m.start()]) or re.search(_A + r"(?:punkt|hochauflösende[rn]?|nerven)$", t[:m.start()], _K) else ". ", t)
    return _trennen(t)

_HAEUFIG = ("medianus", "ulnaris", "radialis", "peroneus", "tibialis", "ischiadicus", "femoralis", "cfl")


def wahl_lesen(ereignisse):
    """Klick auf „N. …“ (Nerv nicht erkannt) → (Ereignisse ohne diese Klicks, gewählter Nerv oder ""). Der letzte Klick gilt."""
    wahl, aus = "", []
    for e in ereignisse or []:
        if (e or {}).get("art") == "klass" and str(e.get("id") or "").startswith(_WAHL):
            wahl = str(e["id"])[len(_WAHL):] if e.get("an") and not e.get("fest") else ""
        else:
            aus.append(e)
    name = next((n for i, n, _v, _r in ns._NERV_RE if i == wahl), "")
    for k, e in enumerate(aus if name else ()):
        if (e or {}).get("art", "diktat") == "diktat" and str(e.get("text") or "").strip():
            aus[k] = dict(e, text=f"Sonographie des {name}. {e['text']}")
            break
    return aus, wahl if name else ""


def wahl_zeilen(wahl, hinweise, text):
    """Auswahl neben dem Befund, solange kein Nerv erkannt ist (bzw. der gewählte, zum Zurücknehmen)."""
    offen = any(h.startswith(ns.NERV_UNKLAR[:18]) for h in hinweise) and not re.search(r"(?m)^## .*(?:\bN\. |Plexus )", text)
    return [{"id": _WAHL + i, "text": n, "grund": "gewählt – noch ein Klick nimmt es zurück" if i == wahl else "Nerv nicht erkannt, bitte wählen", "gruppe": "nerv", "titel": "Nerv", "aktiv": i == wahl}
            for i, n, _v, _r in sorted(ns._NERV_RE, key=lambda x: _HAEUFIG.index(x[0]) if x[0] in _HAEUFIG else 99) if i == wahl or offen and not wahl]


_OFFENE = re.compile(r"Seite nicht (?:diktiert|genannt|eindeutig)|^Nerv nicht erkannt|Ergebnis nicht diktiert|Ergebnis bitte prüfen|ist diktiert, fehlt aber|liegt nicht am|Stelle nicht diktiert")


def offene_punkte(hinweise):
    """Hinweise des Nervendiktats, die auch der Schreibraum gelb zeigt."""
    return [h for h in hinweise if _OFFENE.search(h)]


def vorbereiten(ereignisse, intern, nerv, regionen):
    """Ereignisse eines Falls → (Ereignisse mit geordnetem Diktattext, Hinweise). nerv = Nervensonographie."""
    titel = [z[3:] for z in str(intern or "").split("\n") if z.startswith("## ") and z[3:].strip().lower().rstrip(":") not in ("befund", "ergebnis")]
    aus, hinw, k = [], [], 0
    for e in ereignisse or []:
        t = str((e or {}).get("text") or "")
        if (e or {}).get("art", "diktat") in ("diktat", "ersetzen", "doch", "cursor", None) and t.strip():
            neu = klammern(t)
            if nerv:
                neu = nerv_glaetten(neu)
            if e.get("art", "diktat") == "diktat" and not re.match(r"\s*(?:titel|korrigier|korrektur|ersetz|streich|notiz|nur\s+text)", neu, _K):
                neu, h = ansage_trennen(neu, titel, nerv, regionen)
                hinw += h if k == 0 else []
                k += 1
            if neu != t:
                e = dict(e, text=neu)
        aus.append(e)
    return aus, hinw
