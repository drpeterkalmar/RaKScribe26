"""Nervensonographie: Diktat in Einzelaussagen mit Seite zerlegen, dann je Seite bauen (kaiscribe-nerven-diagnose-n2, Georg Riegler
31.12.2026). N. medianus und N. ulnaris, nur Übung (befund_texte.QUELLE); Ordi und kp unverändert.

1. zerlegen(sätze, …): ein Diktatsatz – auch ohne Satzzeichen – wird an neuen Aussagen getrennt. Weggelassene Hauptwörter („sowie
   geringgradig links mit …“, „links median“) werden aus der Aussage davor ergänzt; „beidseits“ gilt für jede Seite.
   Nennt das Diktat beide Seiten, stehen die Aussagen danach je Seite. Ohne eindeutige Seite: Prüfhinweis, nichts geraten.
2. aufteilen(sätze, nerv): Aussagen mit festem Platz – Thenarast, Motilität, faszikuläre Struktur (nur Befund), Atrophie der
   Kennmuskeln, Tendovaginitis, Luxation des N. ulnaris (Befund und Ergebnis), Querschnitt der Loge de Guyon, verneinte Diagnose.
3. Einbau(abschnitt): setzt sie ein und nimmt Normalsätze weg, die ihnen auf DIESER Seite widersprechen.
Tests: tests/offline/test_nerv_aussagen.py, Soll-Fälle NA-*."""
from __future__ import annotations

import re

import befund_texte as bt
import nervensono as ns

_K = re.I
_MM = r"(?:mm²|mm2|quadratmillimeter\w*)"
_SD = r"(?:rechts|links|beidseits|bds\.?)"
_NB = r"(?<![a-zäöüß])"
_NA = r"(?![a-zäöüß])"
_GRADW = (r"(?:(?:gering|mäßig|mässig|mittel|hoch|leicht|schwer|höher)(?:gradig)?-?\s+bis\s+)?"
          r"(?:geringst|gering|mäßig|mässig|mittel|mittelschwer|hoch|leicht|schwer|höher|stark|deutlich|diskret|minimal|marginal|ausgeprägt|"
          r"beginnend|moderat|erheblich|massiv)(?:gradig)?")
_GRAD_ALLEIN = re.compile(_NB + _GRADW + _NA, _K)
_DIAGNOSE = (r"(?:[kc]arpal\s?-?tunnel[\s-]*syndrom\w*|[KC]TS\b|(?:sul[ck]us[\s-]*(?:nervi?[\s-]*|n\.\s*)?(?:ulnaris[\s-]*)?|[kc]ubital\s?-?tunnel[\s-]*|"
             r"(?:logen?[\s-]*de[\s-]*)?guyon[\s-]*(?:logen?[\s-]*)?)syndrom\w*|SUS\b|syndrom\w*)")
_EIGEN_HW = (r"(?:(?:nerven)?motilität\w*|\w*atrophie\w*|(?:sub)?luxation\w*|tendovaginitis\w*|tenosynovitis\w*|neurom\w*|narbenbildung\w*)")
_LAESION = r"(?:druckläsion|(?:nerven)?kompression|einengung|einklemmung|verdickung|auftreibung|schwellung)"
_ADJ = r"(?:(?!(?:sowie|wie|keine?|eine?|ohne|beide|diese|jede|oder|aber|unter|über|hinter|bei|der|die|des|dieser|einer|eines|seine|ihre)\s)[a-zäöüß-]+(?:e|er|es)\s+)"
_ADV = r"(?:(?:deutlich|stark|leicht|gering|geringgradig|mäßig|mäßiggradig|hochgradig|mittelgradig|erheblich|etwas|diskret)\s+)?"
# Beginn einer neuen Aussage im 1. Fall („mäßiggradige Atrophie …“, „kein Nachweis …“, „der motorische Thenarast entspringt …“)
_NP = (r"(?:zusätzlich\w*\s+)?" + _ADV + _ADJ + r"{0,3}(?:" + _DIAGNOSE + "|" + _EIGEN_HW + r")(?!\s*(?:der|des)\s+(?:befund|patient))")
_KEIN = r"kein(?:e|en)?\s+(?:\w+\s+)?(?:nachweis|anhalt|hinweis\w*|zeichen|" + _DIAGNOSE + "|" + _EIGEN_HW + r"|\w+)"
_ART = (r"(?:der\s+(?:motorische\s+)?(?:thenarast|thenare\s+ast|motorische\s+ast)|die\s+(?:faszikuläre\s+(?:struktur|textur|zeichnung|binnenstruktur)|"
        r"(?:nerven)?motilität|beweglichkeit|querschnittsfläche|(?:hypo)?thenarmuskulatur|lumbri[kc]almuskulatur)|das\s+faszikuläre\s+muster)")
_THENARAST = re.compile(r"thenar\s?-?ast|(?:motorische\w*|thenare\w*)\s+ast\b|ramus\s+(?:thenaris|recurrens)", _K)
_VERB = r"(?:entspringt|ist|sind|beträgt|misst|zeigt|stellt|verläuft|liegt|wird|hat|geht)"
_VERNEINT = re.compile(_NB + r"(?:kein\w*|ohne|nicht|weder|noch|ausgeschlossen)" + _NA, _K)
_NORMAL = re.compile(r"unauffäll|regelrecht|normal|erhalten|ungestört|frei\b|unbehindert|nicht\s+(?:eingeschränkt|reduziert|vermindert|gestört)", _K)
_ORT_MASS = re.compile(r"guyon|sul[ck]us|karpal|carpal|[kc]ubital|oberarm|unterarm|handgelenk|pronator|epicondyl|axilla|ellen", _K)
_KOPF = re.compile(r"^\s*(?:(?:hochauflösende[rn]?\s+)?(?:nerven\s?-?)?(?:sonograph?f?ie|sonografie|ultraschall|ultraschalluntersuchung|sono)\w*\s+)"
                   r"(?:(?:des|der|vom|am)\s+)?(?:nervus|nervi|n\.)\s*(?:medianus|ulnaris)(?:\s+" + _SD + r")?" + _NA, _K)
_KURZKOPF = re.compile(r"^\s*(?:nervus|n\.)\s*(?:medianus|ulnaris)(?:\s+" + _SD + r")?\s*[.,:;]?\s*$", _K)
SEITE_OFFEN = "Seite nicht genannt: „{s}“ – steht nicht im Befund, bitte prüfen"
SULCUS_NORM = 10            # mm², Georg 01.01.2027 (nervensono._CSA_NORM_NEU)
SULCUS_OFFEN = "Sulcus nervi ulnaris: auffällig beschrieben, aber kein Sulcus-nervi-ulnaris-Syndrom diktiert – Ergebnis bitte prüfen"
FEHLT = "{t}: „{s}“ ist diktiert, fehlt aber – bitte prüfen"


def _gross(t):
    return t[:1].upper() + t[1:]


def _punkt(t):
    return _gross(t.strip(" ,;:.")) + "."


def _seiten(s):
    return [ns.seite_norm(m.group(1)) for m in ns._SEITE_RE.finditer(re.sub(r"(?<=\w)seitig(?:e[nrsm]?)?\b", "", s))]


# ───────────────────────────── 1. Zerlegen ─────────────────────────────
def glaetten(s, nerv):
    """Hörfehler und Sprechweisen des Nervendiktats. „Losregion“ = Loge de Guyon nur beim N. ulnaris."""
    if nerv == "ulnaris":
        s = re.sub(_NB + r"(?:in\s+der\s+)?lo(?:s|ß|ss|sch|g|sh|ge|gen|ts|tz|dg)[\s-]?(?:region|gegend)\w*", lambda m: ("in der " if m.group(0).lower().startswith("in") else "")
                   + "Loge de Guyon", s, flags=_K)
        s = re.sub(_NB + r"lo(?:s|sch|g|ge|gen|sche|dge)[\s-]+(?:de|the|der?)[\s-]+(?:gu?[iy]+j?on|gion|region|guion|gujon|goyon|kion)" + _NA, "Loge de Guyon", s, flags=_K)
    s = re.sub(r"(?:im|am)\s+(distalen|proximalen)\s+[kc]arpal\s?-?(kanal|tunnel)[\s-]+(?:aus|ein)gang",
               lambda m: f"am {m.group(1)} Karpal{m.group(2).lower()}{'eingang' if m.group(0).lower().endswith('eingang') else 'ausgang'}", s, flags=_K)
    s = re.sub(_NB + r"(tendovaginitis|atrophie)[\s-]+zeichen", lambda m: _gross(m.group(1)) + "zeichen", s, flags=_K)
    s = re.sub(r"mit\s+(?:einer\s+)?(?:querschnittsfläche|CSA)(?:\s+des\s+nervs)?(?:\s+an\s+(?:der|seiner)\s+dicksten\s+stelle)?\s+(?:mit|von)?\s*(\d+(?:,\d+)?)\s*" + _MM,
               lambda m: f"mit einer Querschnittsfläche von {m.group(1)} mm²" if re.search("querschnitt", m.group(0), _K) and
               re.search(r"einer|des\s+nervs|dicksten|mit\s+\d", m.group(0), _K) else m.group(0), s, flags=_K)
    s = re.sub(r"sul[ck]us\s?-?syndrom", "Sulcus-nervi-ulnaris-Syndrom", s, flags=_K) if nerv == "ulnaris" else s
    if len(re.findall(_NB + ns._GRAD_WORT + _NA, s, _K)) < 2:
        s = ns._BEIDE.sub("beidseits", s)                     # „Atrophie rechts und links“
    return _mass_wort(s)


def _mass_wort(s):
    """„…syndrom links mit 10 mm²“ → „… mit einer Querschnittsfläche von 10 mm²“ (Vorlagensatz samt Normwert greift dann)."""
    if re.search(_DIAGNOSE, s, _K):
        s = re.sub(r"(syndrom\w*(?:\s+(?:rechts|links|beidseits))?|" + _GRADW + r"\s+(?:rechts|links))\s+mit\s+(\d+(?:,\d+)?)\s*" + _MM, r"\1 mit einer Querschnittsfläche von \2 mm²", s, flags=_K)
    return s


_ORT = (r"(?:im\s+sul[ck]us(?:\s+(?:nervi\s+)?ulnaris)?|in\s+der\s+loge\s+de\s+guyon|(?:im|am)\s+(?:distalen\s+|proximalen\s+)?(?:karpal|carpal|kubital|cubital)(?:kanal|tunnel)\w*|"
        r"am\s+(?:gesamten\s+|distalen\s+|proximalen\s+)?(?:ober|unter)arm|am\s+handgelenk|in\s+der\s+ell(?:en)?(?:bogen)?beuge)")
_ORT_ZAHL = re.compile(r"(?P<sep>\s*,\s*(?:und\s+|sowie\s+)?|\s+(?:und|sowie)\s+)(?P<o>" + _ORT + r")\s+(?:mit\s+|von\s+|beträgt\s+(?:sie\s+)?|misst\s+(?:er\s+)?)?(?P<n>\d+(?:,\d+)?)\s*" + _MM, _K)
_ZAHL_ORT = re.compile(r"(?P<sep>\s*,\s*(?:und\s+|sowie\s+)?|\s+(?:und|sowie)\s+)(?:(?:mit|von)\s+)?(?P<n>\d+(?:,\d+)?)\s*" + _MM + r"\s+(?P<o>" + _ORT + ")", _K)


def _masse_trennen(s):
    """Mehrere Orte mit eigenem Maß in einem Satz: „im Sulcus 12 mm² und in der Loge de Guyon 5 mm²“ → je Ort ein Satz."""
    erst = re.search(_ORT, s, _K)
    m = _ORT_ZAHL.search(s) or _ZAHL_ORT.search(s)
    if not m or not erst or erst.start() >= m.start() or not re.search(r"\d", s[:m.start()]) or not re.search(r"querschnitt|CSA|misst|messen|fläche|" + _MM, s, _K):
        return [s]
    vor, nach = s[:m.start()].strip(), s[m.end():].strip(" .")
    if not re.search(_MM + r"(?![a-z])", vor, _K):              # „im Sulcus 12 und in der Loge 5 mm²“: Einheit gilt für beide
        vor = re.sub(r"(\d)(?!.*\d)", r"\1 mm²", vor, count=1)
    q = re.match(r"^(?:(?:die\s+)?(?:querschnittsfläche|CSA)(?:\s+des\s+(?:nervs|n\.\s*\w+|nervus\s+\w+))?|(?:der\s+)?(?:nerv|n\.\s*\w+|nervus\s+\w+)\s+misst)\s+(" + _ORT
                 + r")\s+(?:beträgt\s+|mit\s+|von\s+)?(\d+(?:,\d+)?)\s*" + _MM + "$", vor, _K)
    vor = f"Querschnittsfläche des Nervs {q.group(1)} {q.group(2)} mm²" if q else vor
    return [vor] + _masse_trennen(f"Querschnittsfläche des Nervs {m.group('o')} {m.group('n')} mm²" + (" " + nach if nach else ""))


_VERGLEICH = re.compile(r"\s*,?\s*(?:und\s+zwar\s+|dabei\s+)?(?P<a>rechts|links)\s+(?P<w>(?:etwas\s+|deutlich\s+)?(?:stärker|mehr|ausgeprägter|deutlicher|geringer|weniger)(?:\s+ausgeprägt)?)\s+als\s+(?P<b>rechts|links)" + _NA, _K)


def _vergleich_trennen(s):
    """„… beidseits, links stärker als rechts“ → je Seite eine Aussage; der Vergleich steht nur bei der genannten Seite."""
    v = _VERGLEICH.search(s)
    if not v or v.group("a").lower() == v.group("b").lower() or _seiten(s[:v.start()] + s[v.end():]) != ["beidseits"]:
        return [s]
    a, b, rest = v.group("a").lower(), v.group("b").lower(), s[v.end():]
    mit = lambda t, x: re.sub(_NB + r"(?:beidseits|bds\.?)" + _NA, x, t, count=1, flags=_K)   # noqa: E731
    return [mit(s[:v.start()] + rest, b), mit(s[:v.start()], a) + f", {v.group('w')} als {b}" + rest]


def _kern(t):
    """Aussage ohne Maß/Zusatz und ohne Seite: „Mäßiggradiges Karpaltunnelsyndrom rechts mit 18 mm²“ → „Mäßiggradiges Karpaltunnelsyndrom“."""
    t = re.split(r"\s+mit\s+|,", t)[0]
    return " ".join(re.sub(_NB + _SD + _NA, " ", t, flags=_K).split())


def _grad_setzen(kern, grad):
    """Grad der Ellipse in die Aussage davor: „Deutlich reduzierte Nervenmotilität“ + geringgradig; „Hochgradiges …syndrom“ → „Geringgradiges …“."""
    m = _GRAD_ALLEIN.match(kern) or re.match(_NB + "(?:" + _GRADW + r")(?=(?:e|er|es)" + _NA + ")", kern, _K)
    if m:
        return _gross(grad) + kern[m.end():]
    w = kern.split()
    if re.search(r"syndrom|[KC]TS\b|SUS\b", kern):
        return f"{_gross(grad)}es {kern}"
    if len(w) and re.match(r"[A-ZÄÖÜ]", w[0]):
        return f"{_gross(grad)}e {kern}"
    return ""


_GRENZE_KOMMA = re.compile(r"(?:\s*[,;:](?!\d)\s*(?:und\s+|sowie\s+|dabei\s+|außerdem\s+)?|\s+(?:und|sowie)\s+)(?=(?:(?:die\s+)?Querschnittsfläche(?:\s+des\s+nervs)?\s+(?:im|in\s+der|am)|" + _KEIN + "|" + _NP + "|" + _ART + r"[^,;]*?\s" + _VERB + r")" + _NA + ")", _K)
_GRENZE_OHNE = re.compile(r"(?:(?<=rechts)|(?<=links)|(?<=beidseits)|(?<=mm²)|(?<=mm2)|(?<=syndrom)|(?<=medianus)|(?<=ulnaris)|(?<=nervs)|(?<=muskulatur)|(?<=atrophie)|"
                          r"(?<=motilität)|(?<=kanal)|(?<=tunnel))\s+(?=(?:" + _KEIN + "|" + _NP + "|" + _ART + r"[^,;]*?\s" + _VERB + r"|der\s+[a-zäöüß]+e\s+[A-ZÄÖÜ]\w+\s+" + _VERB + ")" + _NA + ")", _K)
_GRENZE_LAESION = re.compile(r"(?:(?<=rechts)|(?<=links)|(?<=mm²))(?:\s*,\s*|\s+und\s+|\s+sowie\s+|\s+)(?=" + _ADV + _ADJ + "{0,2}" + _LAESION + _NA + ")", _K)
# „… sowie geringgradig links mit …“ / „…, links geringgradig“
_ELLIPSE = re.compile(r"(?:\s*[,;]\s*|\s+)(?:und\s+|sowie\s+|aber\s+)?(?:(?P<g1>" + _GRADW + r")(?:e[rs]?)?\s+(?P<s1>rechts|links)|(?P<s2>rechts|links)\s+(?P<g2>" + _GRADW + r")(?:e[rs]?)?)"
                      r"(?=\s*(?:$|[.,;]|mit\s|und\s|sowie\s|bei\s|" + _KEIN + "|" + _NP + "|" + _ART + "))", _K)
_KEINES = re.compile(r"(?:\s*[,;]\s*|\s+)(?:und\s+|sowie\s+|aber\s+)?(?P<s>rechts|links)\s+(?:jedoch\s+)?(?:keine?s?|nicht)(?=\s*(?:$|[.,;]|" + _NP + "|" + _ART + "))", _K)
_MASS_SEITE = re.compile(r"(?:\s*[,;]\s*|\s+)(?:und\s+|sowie\s+)?(?:(?:mit\s+)?(?:einer\s+)?(?:Querschnittsfläche|CSA)\s+(?:von\s+)?)?(?P<s>rechts|links)\s+(?:mit\s+)?(?:einer\s+Querschnittsfläche\s+von\s+|von\s+)?"
                         r"(?P<n>\d+(?:,\d+)?)\s*" + _MM, _K)


def _stuecke(s, eigen):
    """Satz an neuen Aussagen trennen. eigen = der Satz nennt beide Seiten (dann trennen auch Einengung/Verdickung mit Seite)."""
    grenzen = set()
    kopf = _KOPF.match(s)
    anf = 0
    if kopf and re.match(r"\s*[,:;]?\s*(?:" + _KEIN + "|" + _NP + "|" + _ADV + _ADJ + "{0,2}" + _LAESION + ")" + _NA, s[kopf.end():], _K):
        anf = kopf.end()
        grenzen.add((anf, anf + len(re.match(r"\s*[,:;]?\s*", s[anf:]).group(0))))
    for rx in (_GRENZE_KOMMA, _GRENZE_OHNE) + ((_GRENZE_LAESION,) if eigen else ()):
        for m in rx.finditer(s):
            if m.start() < anf or not s[anf:m.start()].strip() and not anf:
                continue
            vor, sep = s[anf:m.start()], m.group(0)
            if m.start() == anf:
                continue
            if re.fullmatch(r"\s*(?:(?:rechts|links|beid)seit\w*|(?:auf\s+der\s+)?(?:rechten?|linken?)\s+seite)(?:\s+(?!" + _VERB + r")\w+){0,4}\s*", vor, _K) and not re.search(_LAESION + r"|unauff|regelrecht|eingeengt|verdickt", vor, _K):
                continue                                      # „Linksseitig bereits in Ruheposition | geringe Subluxation …“: der Kopf bleibt dran
            # „Atrophie der Thenarmuskulatur und der Lumbrikalmuskulatur“, „Verdickung und Einengung“: eine Aussage; Adjektiv ohne Satzteil davor
            if re.search(_NB + r"(?:mit|bei|eine[rsnm]?|der|des|einer|trotz|durch|und|sowie|ohne|von|zur|im|am)\s*$", vor, _K):
                continue
            if re.search(r"und|sowie", sep, _K) and re.match(r"kein", s[m.end():], _K) is None and _VERNEINT.search(vor) and not _GRAD_ALLEIN.match(s[m.end():]):
                continue                                      # „kein Nachweis einer Atrophie und Tendovaginitis“
            if re.search(r"und|sowie", sep, _K) and not re.match(_ART + "|kein|zusätzl|Querschnitt|" + _GRADW, s[m.end():], _K):
                continue
            if not re.search(_DIAGNOSE + "|" + _EIGEN_HW + "|" + _LAESION + "|" + _ART + "|" + _MM + r"|eingeengt|komprimiert|verdickt|unauffällig|muskulatur", vor, _K):
                continue
            grenzen.add((m.start(), m.end()))
    aus, pos = [], 0
    for a, e in sorted(grenzen):
        if a < pos:
            continue
        aus.append(s[pos:a])
        pos = e
    return [x for x in aus + [s[pos:]] if x.strip(" ,;.")]


def _ellipsen(t, allein):
    """Eine Aussage mit angehängten Ellipsen → vollständige Aussagen. allein = der ganze Diktatsatz (dann bleibt „rechts geringgradig,
    links hochgradig eingeengt“ beim bisherigen Weg)."""
    t = t.strip(" ,;")
    if ns.antworten() and _THENARAST.search(t) and not re.search(_NB + _VERB + _NA, t, _K):     # „Thenarast rechts radial, links ulnar“
        t = re.sub(r"^(?:der\s+)?(?:(?:motorische\w*|thenare\w*)\s+)*(?:thenar\s?-?ast|ast\b)\s+(?=(?:rechts|links)" + _NA + ")", "Der motorische Thenarast entspringt ", t, flags=_K)
    # „Kopf SEITE1 P1 und SEITE2 P2 Rest“: „Der Thenarast entspringt rechts radial und links median aus dem N. medianus“
    m = re.match(r"^(?P<k>[^,;]*?" + _NB + _VERB + r"(?:\s+[^,;]*?)?)\s+(?P<s1>rechts|links)\s+(?P<p1>[^,;]+?)(?:\s*,\s*(?:und\s+)?|\s+und\s+|\s+sowie\s+)(?P<s2>rechts|links)\s+(?P<p2>[^,;]+)$", t, _K)
    if m and m.group("s1").lower() != m.group("s2").lower() and not re.match(_KEIN, m.group("p2"), _K):
        p1, p2 = m.group("p1").strip(), m.group("p2").strip()
        w = re.match(r"(?:" + _GRADW + r"|radial\w*|median|medial\w*|ulnar\w*|vom\s+\w+\s+Anteil)" + _NA, p2, _K)
        if w and re.fullmatch(r"(?:" + _GRADW + r"|radial\w*|median|medial\w*|ulnar\w*|vom\s+\w+\s+Anteil)", p1, _K):
            p1 += p2[w.end():]
        elif re.fullmatch(_GRADW, p2, _K) and _GRAD_ALLEIN.match(p1):      # „rechts deutlich reduziert, links geringgradig“
            p2 += p1[_GRAD_ALLEIN.match(p1).end():]
        k = m.group("k").strip()
        if not (allein and re.search(r"eingeengt|komprimiert", t, _K)):
            return [f"{k} {m.group('s1').lower()} {p1}", f"{k} {m.group('s2').lower()} {p2}"]
    # „Der Thenarast entspringt links median“ ohne zweite Seite: bleibt
    funde = []
    for rx, art in ((_ELLIPSE, "grad"), (_KEINES, "kein"), (_MASS_SEITE, "mass")):
        for x in rx.finditer(t):
            if x.start() and not any(a.start() < x.end() and x.start() < a.end() for a, _w in funde):
                funde.append((x, art))
    funde.sort(key=lambda f: f[0].start())
    if not funde:
        return [t]
    erst = t[:funde[0][0].start()].strip(" ,;")
    # „Karpaltunnelsyndrom rechts hochgradig, links geringgradig“: die erste Fundstelle gehört zur Aussage selbst
    if funde and not set(_seiten(erst)) & {"rechts", "links"} and len(funde) >= 2 and not re.search(_VERB + r"\b|eingeengt|komprimiert", t, _K):
        kern = re.sub(_NB + r"beidseits" + _NA, "", erst, flags=_K).strip(" ,;")
        gemeinsam = [kern]
    elif len(set(_seiten(erst)) & {"rechts", "links"}) == 1 and "beidseits" not in _seiten(erst):
        gemeinsam = [_kern(erst)]
    else:
        return [t]
    if not gemeinsam[0] or not re.search(_DIAGNOSE + "|" + _EIGEN_HW + "|" + _LAESION + r"|motilität|Querschnittsfläche|CSA", gemeinsam[0], _K):
        return [t]
    if allein and len(funde) == 1 and funde[0][1] == "grad" and not re.search(_MM, t) and not re.search(_EIGEN_HW, gemeinsam[0], _K):
        return [t]                                            # „… rechts mäßig, links geringgradig“: bisheriger Weg (nerven-diagnose-n1)
    selbst = gemeinsam[0] == erst or not set(_seiten(erst)) & {"rechts", "links"}
    aus = [] if selbst else [erst]
    for k, (x, art) in enumerate(funde):
        ende = funde[k + 1][0].start() if k + 1 < len(funde) else len(t)
        rest = t[x.end():ende].strip(" ,;")
        kern = gemeinsam[0]
        if art == "grad":
            sd, g = (x.group("s1") or x.group("s2")).lower(), (x.group("g1") or x.group("g2")).lower()
            neu = _grad_setzen(kern, g)
        elif art == "kein":
            sd, neu = x.group("s").lower(), "Kein Nachweis " + ("eines Karpaltunnelsyndroms" if re.search(r"karpal|[KC]TS", kern, _K) else
                                                               "eines Sulcus-nervi-ulnaris-Syndroms" if re.search(r"sul[ck]us|SUS|ubital", kern, _K) else "") if re.search(_DIAGNOSE, kern, _K) else ""
        else:
            sd = x.group("s").lower()
            neu = (f"{kern} von" if re.search(r"(?:Querschnittsfläche|CSA)\s*(?:beträgt)?$", kern, _K) else f"{kern} mit einer Querschnittsfläche von") + f" {x.group('n')} mm²"
        if not neu or neu.endswith("Nachweis "):
            return [t]
        neu = re.sub(r"^((?:(?! mit | von ).)*)", lambda y: y.group(1).rstrip() + " " + sd, neu, count=1)
        aus.append((neu + (" " + rest if rest else "")).strip())
    return aus


def _nerv_von(s, nerv):
    n = ns.nerv_finden(re.sub(r"(?:flexor|extensor)\s+carpi\s+\w+|(?:arteria|a\.|vena|v\.)\s*(?:ulnaris|radialis)", " ", s, flags=_K))
    return n.id if n is not None else nerv


def _nur_kopf(s):
    k = _KOPF.match(s)
    return bool(_KURZKOPF.match(s)) or bool(k and not s[k.end():].strip(" .,:;"))


def _normal_oder_verneint(s):
    return bool(re.match(r"kein|ohne", s.strip(), _K)) or bool(_NORMAL.search(s)) and not re.search(
        r"syndrom|atroph|luxation|verdick|eingeengt|einengung|druckläsion|tendovaginitis", s, _K)


def _auf_seite(s, sd, nerv):
    """Aussage für genau diese Seite: „beidseits“ → Seite; ohne Seitenwort bleibt sie, wie sie ist."""
    s = re.sub(_NB + r"(?:beidseits|bds\.?)" + _NA, sd, s, flags=_K)
    s = re.sub(r"^\s*(?:rechts|links)(?:\s*[,:]\s*|\s+(?=" + _GRADW + r"(?:e[rs]?)?\s+" + _LAESION + "))", "", s, flags=_K)
    if re.fullmatch(r"\s*(?:rechts|links)?\s*(?:ist\s+)?(?:der\s+(?:nerv|befund)\s+)?(?:ist\s+)?(?:un[\s-]?auffällig\w*|normal\w*|regelrecht\w*)(?:\s+(?:rechts|links|befund))*\W*", s, _K):
        return f"N. {nerv} {sd} unauffällig."
    return _punkt(s)


def zerlegen(saetze, cas_nerv=""):
    """[Satz] → ([Satz], [Prüfhinweise]). Ohne Übung oder ohne N. medianus/ulnaris unverändert.
    cas_nerv: der einzige gebuchte Nerv – gilt, solange das Diktat keinen nennt („Geringgradiges Sulcussyndrom.“)."""
    if not ns._uebung():
        return list(saetze), []
    nerv, laeufe = "", []                                     # [(nerv, [(satz, original)])]
    for s in saetze:
        n = _nerv_von(s, "")
        if not n and nerv == "" and re.search(r"karpal|carpal|thenar(?!.*hypo)", s, _K):
            n = "medianus"
        if n in ("medianus", "ulnaris") and nerv and nerv != n and ns.antworten() and _nur_erwaehnt(s):
            n = nerv
        n = n or nerv or cas_nerv
        if n and n != nerv or not laeufe:
            nerv = n or nerv
            laeufe.append((nerv, []))
        laeufe[-1][1].append(s)
    aus, hinw = [], []
    for nerv, teile in laeufe:
        if nerv not in ("medianus", "ulnaris"):
            aus += teile
            continue
        a, h = _lauf(teile, nerv)
        if a and not aus and ns._kopf_nerv(a[0]) is None and not _starr(a[0]) and re.match(r"\s*(?:" + _KEIN + r"|(?:die\s+)?Querschnittsfläche|" + _GRADW + r"(?:e[rs]?)?\s)", a[0], _K):
            # „Kein Nachweis eines Karpaltunnelsyndroms beidseits.“ als erster Satz: der Nerv steht nur im Satz, der Abschnitt fehlt
            sd = {x for s in a for x in _seiten(s)}
            a = [f"N. {nerv}{' ' + sd.pop() if len(sd) == 1 else ''}."] + a
        aus += a
        hinw += h
    return aus, hinw


def _mehrere_nerven(s):
    """Zwei ausgeschriebene Nerven in einem Satz: nie nach Maß oder Seite zerteilen, sonst bekommt der erste Nerv die Zahl des zweiten."""
    namen = {x.lower() for x in re.findall(_NB + r"(?:nervus|nerven|n\.)\s*(medianus|ulnaris|radialis|musculocutaneus|axillaris)" + _NA, s, _K)}
    return len(namen) > 1


def _nur_erwaehnt(s):
    """N. medianus/ulnaris mitten im Befund eines anderen Nervs („Auftreibungen des N. medianus am Oberarm“): kein Wechsel. Wechsel nur mit
    Überschrift („N. medianus rechts …“), Diagnose („Karpaltunnelsyndrom“) oder „Kompression des N. medianus …“."""
    return not (_nur_kopf(s) or re.match(r"\s*(?:nervus|n\.)\s", s, _K) or ns._DIAGNOSE_NAME.search(s) or ns._BEFUND_DES_NERVS.match(s))


def _starr(s):
    """Eingriff, „Zweitens …“, „ansonsten unauffällig“: gehen unverändert den bisherigen Weg."""
    return bool(ns._EINGRIFF.search(s) or ns._ORDINAL_ANFANG.match(s) or ns._REST.match(s.strip()) or ns.unbekannter_nerv(ns.kopf(s, 4))
                and ns.nerv_finden(s) is None)


def _lauf(teile, nerv):
    k = next((i for i, s in enumerate(teile) if _starr(s)), len(teile))
    aus, h = _ohne_starr(teile[:k], nerv) if k else ([], [])
    return aus + list(teile[k:]), h


def _ohne_starr(teile, nerv):
    alle, getrennt = [], False
    beide = {"rechts", "links"} <= set(x for s in teile for x in _seiten(s))
    for roh in teile:
        s = glaetten(roh, nerv)
        if ns.antworten() and _mehrere_nerven(s):
            alle.append(s)                                     # „N. medianus rechts mit 24 mm² sowie N. ulnaris rechts mit 20 mm²“: jeder Nerv behält seine Zahl
            continue
        st = [z for y in _stuecke(s, beide) for x in _vergleich_trennen(y) for z in _masse_trennen(x)]
        kopf = 1 if st and _nur_kopf(st[0]) else 0
        einzeln = [y for k, x in enumerate(st) for y in (_ellipsen(x, len(st) - kopf == 1 and k >= kopf) if k >= kopf else [x])]
        einzeln = [_punkt(_mass_wort(x)) for x in einzeln]
        getrennt = getrennt or len(einzeln) > 1
        alle += einzeln if len(einzeln) > 1 else [s]
    sd_alle = [set(_seiten(s)) for s in alle]
    einzel = [x & {"rechts", "links"} for x in sd_alle]
    genannt = set().union(*einzel) if einzel else set()
    kopf_beid = bool(alle) and _nur_kopf(alle[0]) and "beidseits" in sd_alle[0]
    zwei = genannt == {"rechts", "links"} or len(genannt) == 1 and any("beidseits" in x for x in sd_alle)
    if not zwei:
        return alle, []
    if any(len(x) == 2 for x in einzel) or ns.antworten() and any("lınks" in s.lower() for s in alle):   # ein Satz nennt noch beide Seiten (auch der
        # verdeckte Vergleich „rechts mehr als links“, nervensono.planen): bisheriger Weg
        return alle, []
    # nur einteilen, wenn die bisherige Zuordnung nicht reicht: ein Kopf je Seite und nichts zerlegt → unverändert
    koepfe = [k for k, s in enumerate(alle) if _nur_kopf(s) and einzel[k]]
    if not getrennt and len(koepfe) >= 2 and not any("beidseits" in x for x in sd_alle):
        return alle, []
    if len(alle) == 1 or not getrennt and not kopf_beid and len(genannt) == 1:
        return alle, []
    seiten, hinw, akt, vor = {"rechts": [], "links": []}, [], "", ""
    folge = []
    for s, sd in zip(alle, sd_alle):
        w = next(iter(sd & {"rechts", "links"}), "")
        if _nur_kopf(s) or re.fullmatch(r"\s*(?:rechts|links)\W*", s, _K):
            akt = vor = w
            if w:
                folge.append(w)
            continue
        if w:
            wo = [w]
            if re.match(r"\s*(?:auf\s+der\s+\w+\s+seite|rechts|links)(?:seitig)?" + _NA, s, _K) or re.match(r"\s*(?:nervus|n\.)\s*" + nerv + r"\s+" + w, s, _K):
                akt = w
            vor = w
        elif "beidseits" in sd:
            wo, vor = ["rechts", "links"], ""
        elif akt:
            wo = [akt]
        elif vor and re.match(r"\s*(?:die\s+)?(?:querschnittsfläche|CSA)\b", s, _K) and not _ORT_MASS.search(s):
            wo = [vor]                                        # bloßes Maß direkt hinter der Diagnose
        elif _normal_oder_verneint(s):
            wo = ["rechts", "links"]
        else:
            hinw.append(SEITE_OFFEN.format(s=s.strip().rstrip(".")[:120]))
            continue
        folge += wo
        for x in wo:
            seiten[x].append(_auf_seite(s, x, nerv))
    aus = []
    for x in dict.fromkeys(folge + ["rechts", "links"]):
        aus += [f"N. {nerv} {x}."] + seiten[x]
    return aus, hinw


# ───────────────────────────── 2. Aussagen mit festem Platz ─────────────────────────────
_UNSICHER = re.compile(r"\bv\.\s?a\.|verdacht|\bdd\b|fraglich|möglich|eventuell|evtl|vermutlich|wahrscheinlich|unklar|vereinbar|empf[eo]hl|voruntersuchung|"
                       r"zustand\s+nach|z\.\s?n\.|status\s+post|operation|operier|release", _K)
_ANDERE_SEHNE = re.compile(r"streck|extensor|quervain|ringband|\bA1\b|beugesehne\w*\s+(?:des\s+)?(?:fingers|daumens|[IVX]+)|strahl", _K)
_MUSKELN = {"medianus": [(r"(?<!hypo)thenar(?!\s?-?ast)", "die Thenarmuskulatur"), (r"lumbri[kc]al", "die vom N. medianus versorgte Lumbrikalmuskulatur")],
            "ulnaris": [(r"hypothen[ae]r", "die Hypothenarmuskulatur"), (r"lumbri[kc]al", "die vom N. ulnaris versorgte Lumbricalmuskulatur"),
                        (r"add?u[ck]t[ou]r\s+pol+i[cz]is|adduktor", "der M. adductor pollicis")]}


_KEINE = re.compile(r"\s*(?:rechts\s+|links\s+)?keine?\s+(?:(?:nachweis|hinweis\w*|anhalt\w*|zeichen)\s+\w+\s+)?(?:muskel|thenar\w*|hypothenar\w*)?-?"
                    r"(?:atrophie|tendovaginitis|bursitis)", _K)
_MUSKEL_WORT = re.compile(r"atroph", _K)


def _ohne_seite(s):
    return " ".join(re.sub(r"\s*" + _NB + r"(?:rechts|links|beidseits)" + _NA, "", s, flags=_K).split()).replace(" .", ".")


def art(s, nerv):
    """Kennbuchstabe der Aussage oder "" (bleibt beim bisherigen Weg)."""
    import nerv_diagnose as nd   # noqa: PLC0415
    if _UNSICHER.search(s) or len(ns._NERV_RE) and _nerv_von(s, nerv) != nerv:
        return ""
    andere = nd.einengungen(s) or nd._KOMPR.search(s) or nd.diagnosen(s)
    if nerv == "medianus" and _THENARAST.search(s) and not andere and not re.search(r"neurom|verdick|durchtrenn|läsion", s, _K):
        return "T"
    if re.search(r"motilität|gleitfähigkeit|beweglichkeit\s+des\s+nerv", s, _K) and not andere and not re.search(r"atroph|tendovag|verdick", s, _K):
        return "M"
    if re.search(r"faszikuläre\w*\s+(?:struktur|textur|zeichnung|muster|binnenstruktur|echostruktur|aufbau)", s, _K) and not andere and not re.search(r"atroph|tendovag|verdick", s, _K):
        return "F"
    if nerv == "medianus" and re.search(r"tendovaginit|tenosynovit", s, _K) and not andere and not _VERNEINT.search(s) and not _ANDERE_SEHNE.search(s) \
            and not re.search(r"atroph|motilität|verdickung\s+des\s+nerv|\d\s*mm²", s, _K):
        return "TV"
    if re.search(r"atroph", s, _K) and not andere and not _VERNEINT.search(s) and any(re.search(r, s, _K) for r, _n in _MUSKELN[nerv]) \
            and not re.search(r"motilität|tendovag|denervat|echogen|echoreich|faszikulation|verfett", s, _K):
        return "A"
    if _KEINE.match(s) and not andere and "," not in s and not _ANDERE_SEHNE.search(s) and (
            nerv == "medianus" and re.search(r"tendovaginitis|bursitis", s, _K) and not _MUSKEL_WORT.search(s)
            or _MUSKEL_WORT.search(s) and _muskeln(s, nerv) and not re.search(r"tendovag|bursitis", s, _K)):
        return "N"
    if nerv == "ulnaris" and re.search(r"luxation|luxier|schnapp", s, _K) and not _VERNEINT.search(s) and not _NORMAL.search(s):
        return "L+" if andere else "L"
    if nerv == "ulnaris" and re.match(r"\s*(?:rechts\s+|links\s+)?keine?\s+(?:(?:nachweis|hinweis\w*|anhalt\w*|zeichen)\s+\w+\s+)?(?:\w+\s+)?(?:sub)?luxation", s, _K) and not andere:
        return "LN"
    if nerv == "ulnaris" and re.search(r"guyon", s, _K) and re.search(r"\d\s*" + _MM, s) and not andere and not re.search(
            r"verdick|auftreib|aufgetrieb|geschwoll|sul[ck]us|[kc]ubital|neurom|ganglion|zyste", s, _K):
        return "G"
    d = nd.diagnosen(s)
    if d and set(d.values()) == {"nein"} and not nd.einengungen(s) and re.match(r"\s*(?:rechts\s+|links\s+)?kein", s, _K) \
            and not re.search(r"atroph|motilität|tendovag|verdick|,", s, _K):
        return "DN"
    return ""


def fremder_nerv(s, nerv):
    """„Der Plexus brachialis supraclaviculär verdickt.“ beim N. ulnaris → True."""
    import nerven_ort as no   # noqa: PLC0415
    return bool(no.fremder_nerv(s, nerv))


def aufteilen(saetze, nerv):
    """→ (Sätze für den bisherigen Weg, [(Art, Satz)]). Dieselbe Aussage später nochmals diktiert ersetzt die frühere."""
    if not ns._uebung() or nerv not in ("medianus", "ulnaris"):
        return list(saetze), []
    import nerv_diagnose as nd   # noqa: PLC0415
    import nerven_karte as nk   # noqa: PLC0415
    import nerven_ort as no   # noqa: PLC0415
    bleibt, eigen, ort = [], [], False
    for s in saetze:
        a = art(s, nerv)
        # nerven-anatomie-n2: Motilität und Struktur gehören zur Stelle, von der gerade die Rede ist – die Nervenkarte ordnet sie ein
        ort = ort or nk.station(s, nerv)[1] in ("ort", "fest") and not _VERNEINT.search(s)
        if a in ("M", "F") and ort:
            a, s = "", _punkt(_ohne_seite(s))
        if a == "DN" and any(nd.einengungen(x) or "ja" in nd.diagnosen(x).values() for x in saetze if x is not s):
            a = ""                                            # Widerspruch im Diktat: Prüfhinweis des bisherigen Wegs
        if a in ("", "L+"):
            bleibt.append(s)
        if a:
            def gleich(x):
                return x[0] == a and (a in ("T", "G", "DN", "TV") or a in ("M", "F") and not _ORT_MASS.search(x[1] + s)
                                      or a == "A" and _muskeln(x[1], nerv) == _muskeln(s, nerv))
            if no._nur(s, ns.NUR_ERGEBNIS.get()) and any(x[0] == a and (a != "A" or _muskeln(x[1], nerv) & _muskeln(s, nerv)) for x in eigen):
                if a == "L+":
                    eigen.append((a, _punkt(s)))
                continue                                      # im Ergebnis wiederholt: die Beschreibung im Befund bleibt, wie sie diktiert ist
            eigen = [x for x in eigen if not gleich(x)] + [(a, _punkt(s))]
    return bleibt, eigen


def _muskeln(s, nerv):
    return {n for r, n in _MUSKELN[nerv] if re.search(r, s, _K)}


def hat_ergebnis(eigen):
    return any(a in ("A", "TV", "L", "L+", "DN") for a, _s in eigen)


def befundtext(a, s, nerv):
    """Text der Aussage im Befund."""
    if a == "T":
        w = {"radial" if re.search(r"radial", s, _K) else "", "median" if re.search(r"media[nl](?!us)", s, _K) else ""} - {""}
        ulnar = "ulnar" if ns.antworten() and re.search(r"ulnar(?!is)", s, _K) else ""          # Georg 01.01.2027: „radialen, medianen und ulnaren“
        w |= {ulnar} - {""}
        rest = re.search(r"trans\w*|extra\w*|sub\w*|durch\s+das|" + ("" if ulnar else "ulnar|") + r"zentral|variante|doppelt|zwei|akzessor|supra\w*|unauffäll|regelrecht", s, _K)
        if len(w) == 1 and not rest and not _VERNEINT.search(s):
            lig = "infraligamentär " if re.search(r"infraligament", s, _K) else ""
            return f"Der motorische Thenarast entspringt {lig}vom {ulnar or ('radial' if 'radial' in w else 'median')}en Anteil des N. medianus."
        return _punkt(_ohne_seite(s))
    if a in ("M", "F"):
        return _punkt(_ohne_seite(s))
    if a == "TV":
        return _punkt(_ohne_seite(s))
    if a == "A":
        m = re.match(r"^\s*((?:\w+\s+)*?)(hypothenar|thenar|lumbrikal|lumbrical)(?:muskel|muskulatur)?s?-?atrophie(zeichen)?\s*(?:rechts|links)?\W*$", s, _K)
        if m:
            n = {"hypothenar": "Hypothenarmuskulatur", "thenar": "Thenarmuskulatur"}.get(m.group(2).lower(), "Lumbrikalmuskulatur")
            return _punkt(f"{m.group(1)}Atrophie{m.group(3) or ''} der {n}")
        return _punkt(s)
    if a == "G":
        n = re.search(r"(\d+(?:,\d+)?)\s*" + _MM, s).group(1)
        if float(n.replace(",", ".")) < 6:
            return f"In der Loge de Guyon unauffällige Darstellung des Nervs mit normaler Querschnittsfläche von {n} mm² (Normwert < 6 mm²)."
        return f"In der Loge de Guyon Querschnittsfläche des Nervs von {n} mm² (Normwert < 6 mm²)."
    return _punkt(_ohne_seite(s)) if a == "L" else ""


def ergebnistext(a, s, nerv, seite):
    """Ergebnispunkt der Aussage oder ""."""
    x = re.sub(r"^\s*zusätzlich(?:e[rsn]?)?\s+(?:(?:zeigt|zeigen|findet|finden|besteht|bestehen)\s+(?:sich\s+)?)?(?:eine?n?\s+)?", "", s, flags=_K).strip(" .")
    x = re.sub(r"\s+zusätzlich" + _NA, "", x, flags=_K)
    mit = lambda t: _punkt(t if not seite or ns.seite_finden(t) else f"{t} {seite}")   # noqa: E731
    if a == "A":                                              # nerven-diagnose-n3: im Ergebnis die Diagnose, nicht die Zeichen; der Zusatz „vom N. … versorgt“ steht im Befund
        x = re.sub(r"(\bmit\s+(?:(?:\w+\s+bis|teils|teilweise)\s+)?\w+e)n(\s+)atrophiezeichen", r"\1r\2Atrophie", x, flags=_K)
        x = re.sub(r"(?<=\w)atrophiezeichen", "atrophie", x, flags=_K)
        x = re.sub(r"atrophiezeichen", "Atrophie", x, flags=_K)
        if not ns.regeln_0101():                              # Georg 01.01.2027: der Nervenzusatz zur Muskulatur wird nie gekürzt
            x = re.sub(r"\s+vo[nm]\s+(?:nervus|n\.)\s+\w+\s+versorgten?(?=\s)", "", x, flags=_K)
        x = re.sub(r"\bder\s+(\w+muskulatur)\s+und\s+(?=\w+muskulatur)", r"der \1 und der ", x, flags=_K)
    if a in ("A", "TV"):
        return mit(x)
    if a in ("L", "L+"):
        if a == "L+":
            m = re.search(r"(?:sub)?luxation.*?(?=\s+(?:mit|und|sowie)\s|,|$)", x, _K)
            if not m:
                return ""
            x = m.group(0)
        x = re.sub(_NB + r"des\s+(?:nervs|nerven|nervus\s+ulnaris)" + _NA, "des N. ulnaris", x, flags=_K)
        v = re.match(r"^(?:der\s+(?:nerv|n\.\s*ulnaris|nervus\s+ulnaris)\s+)(sub)?luxiert\s*(.*)$", x, _K)
        if v:
            x = f"{'Subluxation' if v.group(1) else 'Luxation'} des N. ulnaris {v.group(2)}"
        elif re.match(r"^(?:deutliche\s+|geringe\s+)?(?:sub)?luxation(?![a-zäöüß]|\s+des)", x, _K):
            x = re.sub(r"^((?:\w+\s+)?(?:sub)?luxation)", r"\1 des N. ulnaris", x, count=1, flags=_K)
        return mit(" ".join(x.split()))
    if a == "DN":
        x = re.sub(r"(Nachweis|Hinweis\w*|Anhalt)\s+eines\s+([\w-]*[kc]arpal\s?-?tunnel[\s-]*syndrom)(?!s)" + _NA, r"\1 eines \2s", x, flags=_K)
        x = re.sub(r"karpal\s?-?tunnel[\s-]*syndrom", "Karpaltunnelsyndrom", x, flags=_K)
        x = re.sub(r"sul[ck]us[\s-]+(?:nervi?|n\.)[\s-]+ulnaris[\s-]*syndrom", "Sulcus-nervi-ulnaris-Syndrom", x, flags=_K)
        x = re.sub(r"(eines\s+Sulcus-nervi-ulnaris-Syndrom)(?!s)", r"\1s", x)
        return mit(x)
    return ""


# ───────────────────────────── 3. Einbau in den fertigen Abschnitt ─────────────────────────────
_PRONATOR = re.compile(r"^(?:ansonsten |im übrigen )?anatomisch regelrechter verlauf des nervs am musculus pronator teres", _K)
_ANSONSTEN = re.compile(r"^(?:Ansonsten|Im Übrigen)\s+(\w)")
_ANKER = {"medianus": [r"kein nachweis einer tendovaginitis/bursitis der flexorensehne", r"der motorische thenarast entspringt", r"entlang der endäste"],
          "ulnaris": [r"kein nachweis einer nervenkompression am medialen septum", r"die osborne faszie/das retinaculum", r"kein nachweis eines schnappens",
                      r"keine kompression des nervs durch die osborne"]}
_VORN = r"^(?:ansonsten |im übrigen )?"


def _ohne_ansonsten(s):
    s = _ANSONSTEN.sub(lambda m: m.group(1).upper(), s)
    return re.sub(r"\s+ansonsten(?=\s)", "", s)


class Einbau:
    """Setzt die Aussagen eines Abschnitts ein. ab = nerv_diagnose._Abschnitt nach laufen()."""

    def __init__(self, ab, eigen):
        self.ab, self.eigen, self.t, self.z, self.nerv = ab, eigen, ab.t, ab.z, ab.nerv

    def saetze(self):
        return self.t.saetze(self.z)

    def _raus(self, i, s):
        self.ab._raus(i, s)

    def _setze(self, texte):
        """Vor den ersten Anker-Normalsatz am Karpaltunnel bzw. Sulcus; fehlt er, ans Ende der Diagnose-Zeile."""
        texte = [x for x in texte if x and x not in [s for _i, s in self.saetze()]]
        if not texte:
            return
        self.ab.neu += texte
        block = " ".join(texte)
        for r in _ANKER[self.nerv]:
            for i, s in self.saetze():
                if re.match(_VORN + r, s, _K) and not self.ab._selbst(s):
                    self.z[i] = self.z[i].replace(s, block + " " + s, 1)
                    return
        rx = re.compile(r"karpal|carpi" if self.nerv == "medianus" else r"sulcus|epicondylus|osborne", _K)
        da = [i for i, s in self.saetze() if rx.search(s) and not _PRONATOR.match(s) and not re.match("darstellung des", s, _K)]
        i = da[-1] if da else self.t.b[-1] if self.t.b else None
        zeilen = [k for k in self.t.b if (self.z[k] or "").strip()]
        i = i if da else (zeilen[-1] if zeilen else i)
        if i is not None:
            self.z[i] = (self.z[i].rstrip() + " " + block).strip()

    def _weg(self, muster):
        for i, s in self.saetze():
            if re.match(_VORN + muster, s, _K) and not self.ab._selbst(s):
                self._raus(i, s)

    def roh_weg(self):
        """Dieselbe Aussage steht schon wörtlich im Text (bisheriger Weg, Nachdiktat): dort weg, sie kommt an ihren Platz."""
        roh = {bt._norm(x) for a, x in self.eigen if a != "L+"} | {bt._norm(_ohne_seite(x)) for a, x in self.eigen if a != "L+"}
        for i, s in self.saetze():
            if bt._norm(s) in roh:
                self._raus(i, s)

    def laufen(self):
        nach = {}
        for a, s in self.eigen:
            nach.setdefault(a, []).append(s)
        self.roh_weg()
        text = lambda a: [befundtext(a, s, self.nerv) for s in nach.get(a, [])]   # noqa: E731
        am_ort = []                                           # Motilität, Struktur, Tendovaginitis in der Reihenfolge des Diktats
        for a, s in self.eigen:
            if a in ("M", "F", "TV", "L"):
                o = re.search(r"oberarm|unterarm", s, _K)
                if a in ("M", "F") and o:
                    self._am_arm(o.group(0).lower(), befundtext(a, s, self.nerv))
                else:
                    am_ort.append(befundtext(a, s, self.nerv))
        krank = [s for a in ("M", "F") for s in nach.get(a, []) if not _NORMAL.search(s) and not re.search("oberarm|unterarm", s, _K)]
        if nach.get("TV"):
            self._weg(r"kein nachweis einer tendovaginitis/bursitis der flexorensehne")
        if nach.get("LN") and not any(re.match(_VORN + r"kein nachweis eines schnappens", s, _K) for _i, s in self.saetze()):
            self._setze([_punkt(_ohne_seite(s)) for s in nach["LN"]])      # sonst sagt es schon der Normalsatz
        for s in nach.get("N", []):                           # „keine Atrophie/Tendovaginitis“: sagt schon der Normalsatz
            if not self._schon_normal(s):
                self._setze([_punkt(_ohne_seite(s))])
        if nach.get("L") or nach.get("L+"):
            self._weg(r"anatomisch regelrechter verlauf des nervs am sulcus")
            self._weg(r"kein nachweis eines schnappens")
        self._setze(am_ort)
        if krank and self.nerv == "medianus":
            self._weg(r"unauffällige darstellung des karpaltunnels")
        if krank and self.nerv == "ulnaris":
            self._weg(r"anatomisch regelrechter verlauf des nervs am sulcus")
        for x in text("T"):
            self._thenarast(x)
        for x in text("G"):
            self._guyon(x)
        if nach.get("A"):
            self._muskulatur(nach["A"], text("A"))
        self._ergebnis()

    def _schon_normal(self, s):
        da = [x for _i, x in self.saetze() if not self.ab._selbst(x)]
        if _MUSKEL_WORT.search(s):
            return any(x.endswith(ns._MUSKEL_NORMAL.strip()) or x.endswith(ns._MUSKEL_NORMAL.replace(" seitensymmetrisch", "").strip())
                       for x in da if _muskeln(s, self.nerv) <= _muskeln(x, self.nerv))
        return any(re.match(_VORN + r"kein nachweis einer tendovaginitis", x, _K) for x in da)

    def _am_arm(self, wo, x):
        for i, s in self.saetze():
            if re.match(r"am gesamten " + wo, s, _K):
                self.z[i] = self.z[i].replace(s, x + " " + s, 1)
                self.ab.neu.append(x)
                return
        self._setze([x])

    def _thenarast(self, x):
        alt = [(i, s) for i, s in self.saetze() if _THENARAST.search(s)]
        self.ab.neu.append(x)
        if alt:
            for i, s in alt[1:]:
                self._raus(i, s)
            self.z[alt[0][0]] = self.z[alt[0][0]].replace(alt[0][1], x, 1)
            return
        for i, s in self.saetze():
            if re.match(_VORN + r"entlang der endäste", s, _K):
                self.z[i] = self.z[i].replace(s, x + " " + s, 1)
                return
        self._setze([x])

    def _guyon(self, x):
        for i, s in self.saetze():
            if re.match(_VORN + r"in der loge de guyon (?:ansonsten )?unauffällige darstellung", s, _K):
                self.z[i] = self.z[i].replace(s, x, 1)
                self.ab.neu.append(x)
                return
        self._setze([x])

    def _muskulatur(self, roh, texte):
        """Betroffene Muskeln wie diktiert, die übrigen als Normalsatz ohne „seitensymmetrisch“ (die Gegenseite ist krank)."""
        krank = set().union(*(_muskeln(s, self.nerv) for s in roh))
        block = list(dict.fromkeys(texte))
        for i, s in self.saetze():
            if not re.match(r"^die (?:hypo)?thenarmuskulatur|^die vom n\. (?:medianus|ulnaris) versorgte lumbri|^der m\. adductor", s, _K) or self.ab._selbst(s):
                continue
            frei = [n for r, n in _MUSKELN[self.nerv] if re.search(r, s, _K) and n not in krank]
            if frei:
                block.append(ns._muskel_kette(frei) + ns._MUSKEL_NORMAL.replace(" seitensymmetrisch", ""))
            self.z[i] = self.z[i].replace(s, " ".join(block), 1)
            self.ab.neu += block
            return
        zeilen = [k for k in self.t.b if (self.z[k] or "").strip()]
        if zeilen:
            self.z[zeilen[-1]] += "\n\n" + " ".join(block)
            self.ab.neu += block

    def _luxation(self):
        """Georg 01.01.2027 (ersetzt 31.12.2026): die Luxation steht nur im Befund. Ist sie der einzige Befund am N. ulnaris, steht sie im Ergebnis,
        „ohne sichere sonographische Zeichen eines Sulcus-nervi-ulnaris-Syndroms“ – außer Maß oder Befund im Sulcus sprechen dagegen.
        → (Ergebnispunkt, "" = nur Befund, None = bisheriger Weg; Hinweis)"""
        import nerv_diagnose as nd   # noqa: PLC0415
        l_s = [(a, s) for a, s in self.eigen if a in ("L", "L+")]
        if self.nerv != "ulnaris" or not l_s:
            return None, ""
        nur = next((s for s in ns.NUR_ERGEBNIS.get() if art(s, "ulnaris") in ("L", "L+")), "")
        if nur:                                               # „Ergebnis: Luxation …“ ausdrücklich diktiert
            return ergebnistext("L", nur, "ulnaris", self.ab.sd or self.ab.seite), ""
        alle = list(self.ab.dikt)
        rest = [s for s in alle if art(s, "ulnaris") not in ("L", "LN", "T", "N", "DN") and (ns.patho(s) or art(s, "ulnaris") == "L+")]
        diag = {w for s in alle for o, w in nd.diagnosen(s).items() if o == "sulcus"}
        breit = any(float(n.replace(",", ".")) >= SULCUS_NORM for s in alle if not re.search(r"guyon|unterarm|oberarm|handgelenk|axill", s, _K) for n in re.findall(r"(\d+(?:,\d+)?)\s*" + _MM, s))
        druck = any(re.search(r"sul[ck]us|osborne|[kc]ubital", s, _K) and any(not nd._verneint(s, m) for rx in (nd._KOMPR, nd._FLACH) for m in rx.finditer(s)) for s in alle)
        zeilen = "\n".join(self.z[i] for i in sorted({self.t.kopf, *self.t.e}) if self.z[i] is not None).split("## Ergebnis")[-1].split("\n") if self.t.kopf is not None else []
        erg = [x for z in zeilen if z.strip() for x in bt._satzliste(re.sub(r"^\s*\d+\.\s+", "", z))]
        offen = (breit or druck) and not diag and not any(nd._DIAG["sulcus"].search(x) for x in erg)
        h = SULCUS_OFFEN if offen else ""
        da = [x for x in erg if not bt._NORMAL_ERG.match(x) and not re.match(r"(?:\w+\s+)?(?:sub)?luxation", x, _K)]
        if rest and (da or any(a in ("A", "TV") for a, _s in self.eigen)):
            return "", h
        a, s = l_s[0]
        x = ergebnistext(a, s, "ulnaris", "").rstrip(". ")
        x = re.sub(r"\bsul[ck]us\b(?!\s+(?:nervi|n\.))", "Sulcus nervi ulnaris", x, count=1, flags=_K)
        sd = ns.seite_finden(x) or self.ab.sd or self.ab.seite
        x = " ".join(ns._SEITE_RE.sub(" ", x).split()) + (f" {sd}" if sd else "")
        return _punkt(x if offen or rest or diag else x + " ohne sichere sonographische Zeichen eines Sulcus-nervi-ulnaris-Syndroms"), h

    # ── Ergebnis ──
    def _ergebnis(self):
        t, z = self.t, self.z
        lux, lux_h = self._luxation() if ns.regeln_0101() else (None, "")
        if lux_h:
            self.ab.h.append(lux_h)
        punkte = [(a, x) for a, s in self.eigen for x in [lux if lux is not None and a in ("L", "L+") else ergebnistext(a, s, self.nerv, self.ab.sd or ("" if a in ("L", "L+") else self.ab.seite))] if x]
        nie = {bt._norm(y) for a, s in self.eigen for y in (s, _ohne_seite(s), befundtext(a, s, self.nerv))} - {bt._norm(x) for _a, x in punkte}
        if t.kopf is not None and z[t.kopf] is not None:
            for i in list(t.punkte(z)):
                alle = bt._satzliste(re.sub(r"^\s*\d+\.\s+", "", z[i]))
                frei = [s for s in alle if bt._norm(s) not in nie and bt._norm(_ohne_seite(s)) not in nie and not (
                    punkte and bt._NORMAL_ERG.match(s)) and not (any(a in ("L", "L+") for a, _x in (self.eigen if lux is not None else punkte)) and re.match(r"(?:sub)?luxation", s, _K))]
                if len(frei) != len(alle):
                    bt._erg_setzen(t, z, i, " ".join(frei))
        if not punkte:
            return
        da = [bt._norm(re.sub(r"^\s*\d+\.\s+", "", z[i])) for i in t.punkte(z)] if t.kopf is not None and z[t.kopf] is not None else []
        neu = [x for _a, x in punkte if bt._norm(x) not in da]
        if not neu:
            return
        self.ab.neu += neu
        if t.kopf is None or z[t.kopf] is None:
            k = max(i for i in t.b if (z[i] or "").strip())
            z[k] += "\n\n## Ergebnis\n" + "\n".join(neu)
            return
        p = t.punkte(z)
        if p:
            z[p[-1]] += "\n" + "\n".join(neu)
        else:
            z[t.kopf] += "\n" + "\n".join(neu)


def ordnen(ab):
    """„Ansonsten“ und Pronator-Satz: der Pronator steht beim Oberarm; „ansonsten“ dort bzw. in der Loge de Guyon nur, wenn dort selbst
    etwas Auffälliges diktiert ist."""
    t, z = ab.t, ab.z
    eigene = [s for s in ab.dikt if not re.search(r"^\s*(?:" + _SD + r"\W*)?kein", s, _K) and not _NORMAL.search(s)]
    if ab.nerv == "medianus":
        oben = any(re.search(r"oberarm|pronator|axilla|ellen(?:bogen|beuge)|ellbogen", s, _K) for s in eigene)
        pro = [(i, s) for i, s in t.saetze(z) if _PRONATOR.match(s)]
        arm = [(i, s) for i, s in t.saetze(z) if re.match(r"am gesamten oberarm|ansonsten am oberarm", s, _K)]
        if pro and not oben:
            i, s = pro[0]
            glatt = _ohne_ansonsten(s)
            if arm and arm[-1][0] != i:
                ab._raus(i, s)
                z[arm[-1][0]] = z[arm[-1][0]].rstrip() + " " + glatt
            elif glatt != s:
                z[i] = z[i].replace(s, glatt, 1)
            if glatt != s:
                ab.neu.append(glatt)
    if ab.nerv == "ulnaris" and not any(re.search(r"guyon", s, _K) and not re.search(r"\d\s*" + _MM, s) or art(s, "ulnaris") != "G" and re.search(r"guyon", s, _K) for s in eigene):
        for i, s in t.saetze(z):
            if re.match(r"in der loge de guyon ansonsten", s, _K):
                x = _ohne_ansonsten(s)
                z[i] = z[i].replace(s, x, 1)
                ab.neu.append(x)


def kontrolle(ab, eigen):
    """Endkontrolle je Seite: jede krankhafte diktierte Aussage steht im Abschnitt, Diagnosen auch im Ergebnis – sonst Prüfhinweis."""
    import nerv_diagnose as nd   # noqa: PLC0415
    ganz = "\n".join(x for x in ab.z if x is not None) if ab.t is None else "\n".join(ab.z[i] for i in sorted(set(
        ab.t.b + ab.t.e + ([ab.t.kopf] if ab.t.kopf is not None else []))) if ab.z[i] is not None)
    bef, _x, erg = ganz.partition("## Ergebnis")
    nb, ne, h = bt._norm(bef), bt._norm(erg), []
    for a, s in eigen:
        b, e = befundtext(a, s, ab.nerv), ergebnistext(a, s, ab.nerv, ab.seite)
        if a in ("L", "L+") and ns.regeln_0101():
            e = ""                                            # steht nur im Befund (Georg 01.01.2027)
        if b and bt._norm(b) not in nb or e and bt._norm(e)[:25] not in ne:
            h.append(FEHLT.format(t=ab.t.titel, s=s.rstrip(".")))
    for s in ab.dikt:
        for o, w in nd.diagnosen(s).items():
            if w == "ja" and not nd._DIAG[o].search(erg):
                h.append(FEHLT.format(t=ab.t.titel, s=s.rstrip(".")))
    return h


def gegenseite(abschnitte, z):
    """Atrophie auf einer Seite: auch auf der anderen ist die Muskulatur nicht mehr „seitensymmetrisch“."""
    neu = []
    for a in abschnitte:
        if a.hand or not any(b.nerv == a.nerv and any(x == "A" for x, _s in b.aussagen) for b in abschnitte):
            continue
        for i, s in a.t.saetze(z):
            if s.startswith("Die ") and s.endswith(ns._MUSKEL_NORMAL.strip()) and " seitensymmetrisch" in s:
                x = s.replace(" seitensymmetrisch", "", 1)
                z[i] = z[i].replace(s, x, 1)
                neu.append(x)
    return neu
