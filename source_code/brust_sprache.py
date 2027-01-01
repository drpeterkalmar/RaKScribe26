"""kaiscribe-brust-regeln-0101-n1 (Georg Riegler 01.01.2027): Sprache der Brustbefunde – reine Textfunktionen ohne Zustand.

Beschreibung, Wertung („als suspekt zu werten“), Empfehlung („… empfohlen“, „Kontrolle in …“) und Maß eines diktierten Satzes
trennen; dieselbe Läsion aus Mammographie und Sonographie in EINEN Ergebnispunkt fassen. Nichts wird geraten oder gesteigert."""
import re
from types import SimpleNamespace

import befund_regeln as br
import birads_auswahl as ba

_K = re.I
_L, _R = r"(?<![\wäöüÄÖÜß-])", r"(?![\wäöüÄÖÜß])"
_WERT_VOR = r"(?!ACR|AC\s?R?\s?\d|BI-?\s?RADS|Birads)"

# ───────────── Hörfehler ─────────────
_SPIK = re.compile(_L + r"([Ss])pekul[ie]+rt(e[rnsm]?)?" + _R)
_AC3 = re.compile(_L + r"(?:AC|ACR|A\.?C\.?R\.?|AZR|ACA)\s?-?\s?([1-4]|[a-d])" + _R)
_ACR_WORT = re.compile(_L + r"AC\s?R?\s+(eins|zwei|drei|vier)" + _R, _K)


def hoerfehler(t):
    """„spekulierte“ → „spikulierte“, „AC3“ → „ACR 3“ (nur Brustuntersuchungen)."""
    t = _SPIK.sub(lambda m: m.group(1) + "pikuliert" + (m.group(2) or ""), t or "")
    t = _AC3.sub(lambda m: "ACR " + m.group(1), t)
    return _ACR_WORT.sub(lambda m: "ACR " + str(1 + "eins zwei drei vier".split().index(m.group(1).lower())), t)


# ───────────── Wertung ─────────────
_GRAD = r"(?:(?P<hoch{n}>hoch)\s*-?\s*(?P<gradig{n}>gradig\s+)?)?(?P<w{n}>suspekt|malignitäts?\s?-?(?:verdächtig|suspekt)|karzinom\s?-?(?:verdächtig|suspekt))"
_ENDE_G = r"(?:e[rnsm]?)?" + _R
_NENNER = r"(?:(?:der|die|das|diese[rs]?)\s+(?:oben\s+genannte\s+|beschriebene\s+)?(?:Befund|Veränderung|Läsion|Herd\w*|Raumforderung|\w*[Vv]erkalkung\w*|Verdichtung|Areal)\s+(?:(?:ist|erscheint|wirkt|imponiert)\s+)?)?"
_TUN = (r"(?:zu\s+(?:werten|bewerten|klassifizieren|beurteilen|betrachten|sehen|interpretieren)|einzustufen|einzuschätzen|anzusehen|gewertet|bewertet|eingestuft|zu\s+bezeichnen)")
_W_VOLL = re.compile(r"(?:[,;]?\s*(?:und\s+|somit\s+|daher\s+|insgesamt\s+)?)" + _L + _NENNER + r"(?:als\s+|für\s+)?" + _GRAD.format(n="") + _ENDE_G + r"\s+" + _TUN + _R, _K)
_W_NACH = re.compile(r"(?:,|;|\s[–-])\s*(?:und\s+|somit\s+|daher\s+)?" + _GRAD.format(n="") + r"(?=\s*(?:[,;.]|$))", _K)
_W_SATZ = re.compile(r"^\s*(?:" + _NENNER + r")(?:(?:somit|daher|insgesamt|als|ist|und)\s+)*" + _GRAD.format(n="") + _ENDE_G + r"(?:\s*(?:er\s+)?Befund)?\s*[.!]?\s*$", _K)
_W_ATTR = re.compile(_L + _GRAD.format(n="") + r"e[rnsm]?\s+(?=(?:[a-zäöüß]+\s+){0,6}$)", _K)
_NEIN_VOR = re.compile(_L + r"(?:nicht|kein\w*|ohne|weder|noch|falls|wenn|ob|Ausschluss|sofern)\s+(?:[\wäöüß]+\s+){0,3}$", _K)
_ARTIKEL_VOR = re.compile(_L + r"(?i:de[rsmn]|die|das|diese[rsmn]?|eine[rsm])\s+(?:[a-zäöüß]+\s+)*$")


def _grad(m):
    w = re.sub(r"\s?-?", "", m.group("w").lower())
    return ("hochgradig " if m.group("gradig") else "hoch" if m.group("hoch") else "") + w


def wertung_satz(grad):
    return f"Die Veränderung als {grad} zu werten."


# ───────────── Empfehlung ─────────────
_E_ADJ = (r"(?:(?:eine?[nr]?|weitere|weiterführende[rn]?|weitergehende|zusätzliche|zeitnahe|baldige|rasche|dringende|dringend|umgehende|kurzfristige|engmaschige|regelmäßige|jährliche|halbjährliche|"
          r"ergänzende|nochmalige|neuerliche|interdisziplinäre|gezielte|invasive|eventuelle|etwaige|keine|"
          r"[a-zäöüß]+(?:ische|ologische|isierte|gesteuerte|gestützte|gezielte))\s+)")
_E_NOMEN = (r"(?:[\wäöüÄÖÜß-]*(?:abklärung|biops\w+|kontrolle\w*|sonographie|mammographie|untersuchung|punktion|exstirpation|exzision|entfernung|vorstellung|klärung|sicherung|tomosynthese|aufnahmen?|"
            r"zielaufnahme\w*|nachsorge|stanze)|MRT?|MR-[\wäöüß]+|Magnetresonanz\w*|Ultraschall\w*|Procedere|Vorgehen)")
_E_VERB = (r"(?:empfohlen|empfehlenswert|zu\s+empfehlen|indiziert|angeraten|anzuraten|angezeigt|ratsam|sinnvoll|erforderlich|notwendig|nötig|erbeten|wünschenswert|anzustreben|anzuschließen|"
           r"durchzuführen|zu\s+erwägen|vorgeschlagen)")
_FREI = r"(?:" + _WERT_VOR + r"(?!als\s|suspekt)[^.;,]|(?<=\d)[.,](?=\d)|(?<=\bca)\.|(?<=\bbzw)\.)"
_E_MIT = re.compile(_L + r"(?P<adj>(?:" + _E_ADJ + r")*)" + _E_NOMEN + _R + _FREI + r"{0,110}?" + _L + _E_VERB + _R, _K)
_E_FRIST = r"in\s+(?:ca\.\s+|etwa\s+|spätestens\s+)?(?:\d+|ein(?:em|er)|zwei|drei|vier|fünf|sechs|acht|neun|zwölf)(?:\s*(?:bis|-|–)\s*\w+)?\s+(?:Monat\w*|Woche\w*|Jahr\w*|Tag(?:en?)?)"
_E_KONTR = re.compile(_L + r"(?:" + _E_ADJ + r")*(?:[\wäöüÄÖÜß-]*kontrolle(?:n)?|[\wäöüß]*kontroll\w+)\s+(?:\w+\s+)?" + _E_FRIST + r"(?:\s+(?:" + _E_VERB + r"))?" + _R, _K)
_E_KONTR2 = re.compile(_L + r"(?i:in)\s+(?:\d+|ein(?:em|er)|zwei|drei|vier|fünf|sechs|acht|neun|zwölf)\s+(?:Monat\w*|Woche\w*|Jahr\w*|Tag(?:en?)?)\s+(?:" + _E_ADJ + r")*[\wäöüÄÖÜß-]*[Kk]ontrolle(?:\s+(?:" + _E_VERB + r"))?" + _R)
_E_SATZ = re.compile(r"^\s*(?:(?:ich|wir)\s+)?(?:empfehlen?|empfohlen\s+wird|empfehlenswert\s+(?:ist|wäre)|indiziert\s+(?:ist|wäre))\s+.+$", _K)
_ANLASS = re.compile(r"(?<![\wäöüß])(?i:zur|zum|bei|nach|im\s+Rahmen\s+(?:der|einer)|Zustand\s+nach|anlässlich\s+(?:der|einer)|bekannte[rn]?|laufende[rn]?|unter|seit)\s+(?:(?!empf)[a-zäöüß]+\s+)*$")
_E_VORSPANN = re.compile(r"^\s*(?:und\s+|sowie\s+)?(?:bei|falls|ggf\.?|gegebenenfalls|gegebenfalls|zur|zum|daher|deshalb|aus|somit|dennoch|ergänzend|hier|hierzu|dazu|diesbezüglich|weiters|wegen|aufgrund|im\s+Falle|es\s+(?:ist|wird|wäre)|"
                         r"eine?|ist|wird|wäre|nach)(?![\wäöüß])", _K)


def funde(satz):
    """Auffälligkeiten im Satz (dieselben Wörter wie die BI-RADS-Auswahl)."""
    return ba._funde_im_satz(satz or "")


def _grenze(s, pos):
    """Anfang des Satzteils vor pos (nach dem letzten „,“ „;“ oder „. “)."""
    return max([m.end() for m in re.finditer(r",(?!\d)|;|[.!?]\s", s[:pos])] or [0])


def empfehlungen_in(s):
    """→ [(Anfang, Ende)] der Empfehlungen im Satz. „zur Verlaufskontrolle“ (Anlass) ist keine."""
    if _E_SATZ.match(s) and not funde(s):
        return [(0, len(s))]
    out = []
    for rx in (_E_MIT, _E_KONTR, _E_KONTR2):
        for m in rx.finditer(s):
            a, e = m.start(), m.end()
            if any(a < e2 and a2 < e for a2, e2 in out):
                continue
            g = _grenze(s, a)
            vor = s[g:a]
            if rx is not _E_MIT and _ANLASS.search(vor):
                continue
            # zweite Grenze: eine Auffälligkeit oder ein Ort im Vorspann gehört zur Beschreibung, nicht zur Empfehlung
            if vor.strip() and _E_VORSPANN.match(vor) and not funde(vor + "x") and not re.search(r"links|rechts|Quadrant|Uhr\b|suspekt", vor, _K):
                a = g
            elif rx is _E_MIT and _ANLASS.search(vor):
                k = re.search(r"(?:zur|zum|bei|nach)\s+(?:[a-zäöüß]+\s+)*$", vor, _K)
                a = g + k.start() if k else a
            out.append((a, e))
    return sorted(out)


def _sauber(t):
    """Rest nach dem Herausnehmen: lose Bindewörter und Zeichen weg, Satz groß mit Punkt; "" = nichts übrig."""
    t = re.sub(r"\s+", " ", t)
    t = re.sub(r"\s+(?:und|sowie|daher|somit)\s*(?=[.,;])", "", t, flags=_K)
    t = re.sub(r"\s+(?=[.,;])", "", re.sub(r"(?:\s*[,;–-])+\s*(?=[.,;]|$)|(?<=[.;,])\s*(?:,|;)", "", t))
    t = re.sub(r"(?:[\s,;]+(?:und|sowie|somit|daher|mit|deshalb|eine?|ist|insgesamt))+\s*[.]?\s*$", "", t, flags=_K)
    t = re.sub(r"^\s*(?:[,;.]\s*)*(?:(?:und|sowie|somit|daher)\s+)?", "", t, flags=_K).strip(" ,;")
    if not re.search(r"[A-Za-zÄÖÜäöüß0-9]", t) or re.fullmatch(r"(?:und|sowie|ist|als|somit|daher|eine?)\W*", t, _K):
        return ""
    t = t[:1].upper() + t[1:]
    return t if t.endswith((".", "!", "?")) else t + "."


def zerlegen(satz, attributiv=True, nur_empfehlung=False):
    """Diktierter Satz → (Beschreibung bzw. Werte "" möglich, [Wertungsgrade], [Empfehlungssätze]). Unverändert = (satz, [], [])."""
    s = " ".join(str(satz or "").split())
    w, weg = [], []
    emp = empfehlungen_in(s)
    weg += emp
    frei = lambda a, e: not any(a < e2 and a2 < e for a2, e2 in weg)    # noqa: E731
    attributiv = attributiv and not nur_empfehlung
    for rx in () if nur_empfehlung else (_W_VOLL, _W_NACH):
        for m in rx.finditer(s):
            if frei(m.start("w"), m.end()) and not _NEIN_VOR.search(s[:m.start("hoch") if m.group("hoch") else m.start("w")]):
                w.append(_grad(m))
                weg.append((m.start(), m.end()))
    if not w and not emp and not nur_empfehlung:
        m = _W_SATZ.match(s)
        if m:
            return "", [_grad(m)], []
    if attributiv:
        for f in reversed(funde(s)):
            m = _W_ATTR.search(s[:f[0]])
            if m and frei(m.start(), m.end()) and not _NEIN_VOR.search(s[:m.start()]) and not _ARTIKEL_VOR.search(s[:m.start()]):
                w.insert(0, _grad(m))
                weg.append((m.start(), m.end()))
    if not weg:
        return satz, [], []
    rest, pos = "", 0
    for a, e in sorted(weg):
        rest += s[pos:a] + " "
        pos = max(pos, e)
    rest = _sauber(rest + s[pos:])
    m = _W_SATZ.match(rest) if rest and not nur_empfehlung else None
    if m:
        w, rest = w + [_grad(m)], ""
    return rest, list(dict.fromkeys(w)), [x for x in (_sauber(s[a:e]) for a, e in emp) if x]


# ───────────── Maß ─────────────
_ZAHL = r"\d+(?:[.,]\d+)?"
_MASZ = r"(?P<m1>" + _ZAHL + r")\s*(?P<e1>mm|cm|Millimeter|Zentimeter)?(?:\s*(?:x|×|mal)\s*(?P<m2>" + _ZAHL + r")\s*(?P<e2>mm|cm|Millimeter|Zentimeter)?)?(?:\s*(?:x|×|mal)\s*(?P<m3>" + _ZAHL + r")\s*(?P<e3>mm|cm|Millimeter|Zentimeter)?)?"
_NACHMASZ = re.compile(r"^\s*(?:(?:der|die|das|diese[rs]?)\s+(?:\w*[Hh]erd\w*|Läsion|Raumforderung|Befund|Veränderung|\w*[Vv]erkalkung\w*|Verdichtung)\s+)?"
                       r"(?:(?:(?:die|der|eine)\s+(?=Größe|Ausdehnung|Durchmesser)|beträgt|misst|ist|hat|mit|von|bis|Ausdehnung|Größe|Durchmesser|Ausdehnung|Maße|Größenausdehnung|in\s+einer\s+Größe|mit\s+einer?\s+(?:Größe|Ausdehnung|Durchmesser)|eine[rn]?\s+(?:Größe|Ausdehnung|Durchmesser))\s*:?\s*(?:von\s+)?)*"
                       r"(?P<ca>ca\.?\s+|circa\s+|zirka\s+|etwa\s+|bis\s+zu\s+|bis\s+)?" + _MASZ + r"\s*(?:groß(?:e[rnsm]?)?|messend(?:e[rnsm]?)?|im\s+Durchmesser|Durchmesser|haltend|im\s+Ausmaß)?\s*[.!]?\s*$", _K)
_MASZ_DA = re.compile(_ZAHL + r"\s*(?:mm|cm|Millimeter|Zentimeter)" + _R + r"(?!\s*(?:von\s+der\s+|zur\s+)?(?:Mamille|MA|Mamillenabstand))", _K)


def _einheit(e):
    return {"m": "mm", "z": "cm"}.get((e or "")[:1].lower(), "cm") if e else ""


def nachmasz(satz):
    """„Mit 17 mm x 13 mm.“, „Misst 8 mm.“ → „17 x 13 mm“ / „ca. 8 mm“; None = kein reiner Größen-Nachsatz."""
    m = _NACHMASZ.match(" ".join(str(satz or "").split()))
    if not m or not (m.group("e1") or m.group("e2") or m.group("e3")):
        return None
    z = [(m.group(f"m{i}"), _einheit(m.group(f"e{i}"))) for i in (1, 2, 3) if m.group(f"m{i}")]
    letzte = [e for _z, e in z if e][-1]
    gleich = all(e in ("", letzte) for _z, e in z)
    t = " x ".join(a for a, _e in z) + " " + letzte if gleich else " x ".join(f"{a} {e or letzte}" for a, e in z)
    ca = (m.group("ca") or "").strip().lower()
    return ("bis " if ca.startswith("bis") else "ca. " if ca else "") + t


def hat_masz(satz):
    return bool(_MASZ_DA.search(satz or ""))


def masz_einbauen(satz, masz, k=0):
    """Maß vor das Wort der Auffälligkeit: „… spikulierte Herdläsion …“ → „… spikulierte 17 x 13 mm große Herdläsion …“."""
    f = funde(satz)
    if len(f) <= k:
        return None
    n0, n1, _art, form, _s0, _s1 = f[k]
    vor = satz[:n0]
    endung = ba._endung(SimpleNamespace(form=form), vor, "")
    if endung is None:
        return satz[:n1] + f" mit {masz}" + satz[n1:]
    komma = ", " if re.search(r"[a-zäöüß](?:e[rnsm]?),\s+[a-zäöüß][^,.;]*$", vor) else ""
    wort = satz[n0:n1]
    if not vor.strip():
        return masz[:1].upper() + masz[1:] + f" groß{endung} " + wort + satz[n1:]
    return (vor.rstrip() + komma if komma else vor) + f"{masz} groß{endung} " + wort + satz[n1:]


# ───────────── Datum des Vorbefunds ─────────────
_VGL_OHNE = re.compile(r"(?P<k>(?:im\s+Vergleich|verglichen)\s+(?:zur|zum|mit\s+der|mit\s+dem)\s+(?:letzten\s+|vorigen\s+)?(?:Voruntersuchung|Voraufnahme|Vorbefund|Vormammographie))" + _R
                       + r"(?!\s*(?:,\s*)?(?:(?:vom|von|aus|im|am)\s+)?(?:\d|Jän|Jan|Feb|Mär|Apr|Mai|Jun|Jul|Aug|Sep|Okt|Nov|Dez))", _K)


def mit_datum(satz, datum):
    return _VGL_OHNE.sub(lambda m: f"{m.group('k')} vom {datum}", satz, count=1) if datum else satz


def ohne_datum(satz, datum):
    return re.sub(r"(" + _VGL_OHNE.pattern.split(_R)[0].replace("?P<k>", "") + r")\s+vom\s+" + re.escape(datum), r"\1", satz, count=1, flags=_K) if datum else satz


# ───────────── Ort und Eigenschaftswörter ─────────────
_QUADR = re.compile(r"(?P<h>ober|unter)\w*[\s-]*(?:und\s+)?(?P<s>äußer|inner|aussen|außen|innen|lateral|medial)\w*\s*(?:Quadrant\w*)?", _K)
_QUADR2 = re.compile(r"(?P<s>äußer|inner|lateral|medial)\w*\s+(?P<h>ober|unter)\w*\s*Quadrant\w*", _K)
_KURZ = {"oäq": "oa", "oaq": "oa", "oiq": "oi", "uäq": "ua", "uaq": "ua", "uiq": "ui"}
_ORT_REST = re.compile(r"retro(?:mamillär|areolär)|subareolär|axillär|zentral|präpektoral|Axilla", _K)
_LAGE = re.compile(r"\s*(?:,\s*)?(?:(?:(?:im|am|in|auf|bei|an)\s+(?:der\s+|dem\s+)?)?(?:(?:ober|unter|äußer|inner|lateral|medial)\w*\s+){1,2}(?:und\s+(?:äußer|inner)\w*\s+)?Quadrant\w*(?:\s+(?:der|in\s+der)\s+(?:rechten|linken)\s+(?:Mamma|Brust))?|"
                   r"(?:(?:auf|bei|in|um)\s+)?(?:ca\.\s+)?\d{1,2}(?:[:.]\d\d)?\s*Uhr(?:[-\s](?:Position|Stellung|Richtung|Lage))?|[ou][äi]Q|"
                   r"(?:in|an)\s+der\s+(?:rechten|linken)\s+(?:Mamma|Brust)|(?:der\s+)?(?:rechten|linken)\s+(?:Mamma|Brust)|Mamma\s+(?:rechts|links)|"
                   r"retro(?:mamillär|areolär)|subareolär|axillär|zentral|rechts|links|beidseits)" + _R, _K)


def ort(satz):
    """→ (Seite, {Quadrant/Uhrzeit/…}) so wie diktiert; nichts wird ineinander umgerechnet."""
    o = set()
    for rx in (_QUADR, _QUADR2):
        for m in rx.finditer(satz):
            o.add(("q", ("o" if m.group("h").lower() == "ober" else "u") + ("a" if m.group("s").lower()[:2] in ("äu", "au", "la") else "i")))
    o |= {("q", v) for k, v in _KURZ.items() if re.search(_L + k + _R, satz, _K)}
    if ba._uhr(satz):
        o.add(("u", ba._uhr(satz)))
    o |= {("x", m.group(0).lower()) for m in _ORT_REST.finditer(satz)}
    return ba._seite(satz), frozenset(o)


_KEIN_ADJ = set("ein eine einer eines einem einen der die das den dem des diese dieser dieses im in am an auf bei mit von vom zur zum und oder sowie als ohne kein keine keiner nicht rechts links beidseits nach vor seit "
                "ist sind war zeigt zeigen sich findet finden besteht hier dort wie unter neben aus durch für ca mehrere weitere zwei drei vier dabei weiterhin nun".split())


def gruppen(vor):
    """Eigenschaftswort-Gruppen direkt vor dem Nomen: „neu aufgetretene unscharf begrenzte spikulierte“ → (Anfang, [Gruppen])."""
    t = list(re.finditer(r"\S+", vor))
    i = len(t)
    while i > 0:
        w = t[i - 1].group(0)
        k = w.rstrip(",").lower()
        if k in _KEIN_ADJ or re.match(r"[A-ZÄÖÜ]", w) and i > 1 or re.match(r"\d+\.\d+\.", w) or re.search(r"[.;:!?]$", w) and w.lower() != "ca.":
            break
        i -= 1
    out, akt = [], []
    for m in t[i:]:
        w = m.group(0).rstrip(",")
        akt.append(w)
        if re.search(r"[a-zäöüß]{3,}e[rnsm]?$|^große?[rnsm]?$", w) and w.lower() not in ("sehr",) or m.group(0).endswith(","):
            out.append(" ".join(akt))
            akt = []
    if akt:
        return len(vor), []                            # Wort ohne Beugung vor dem Nomen: nicht sicher zerlegbar
    return (t[i].start() if i < len(t) else len(vor)), out


def kommas(satz):
    """Ergebnis: neben „neu aufgetretene“ mindestens zwei weitere Eigenschaften → mit Beistrichen (Georg, RH18/RH30)."""
    f = funde(satz)
    if not f:
        return satz
    a, g = gruppen(satz[:f[0][0]])
    if len(g) < 3 or not re.match(r"neu(?:\s|$)", g[0], _K):
        return satz
    return satz[:a] + ", ".join(g) + " " + satz[f[0][0]:]


def _stamm(g):
    g = re.sub(r"e[rnsm]?$", "", " ".join(g.lower().split()))
    return re.sub(r"(?<=dunk)l$", "el", g)


def _endungslos(g):
    w = g.split()
    w[-1] = re.sub(r"e[rnsm]?$", "", w[-1])
    w[-1] = re.sub(r"(?<=[Dd]unk)l$", "el", w[-1])
    return " ".join(w)[:1].lower() + " ".join(w)[1:]


_RAND = (re.compile(r"(?<![\wäöüß])(?:scharf|glatt)\w*(?:\s+(?:begrenzt|berandet|konturiert))?", _K), re.compile(r"unscharf\w*(?:\s+begrenzt\w*)?|spikulier\w*|mikrolobulier\w*", _K))
_FORM = (re.compile(r"(?<![\wäöüß])(?:oval|rund)(?:e[rnsm]?)?(?![\wäöüß])", _K), re.compile(r"irregulär\w*|unregelmäßig\w*", _K))


def widerspruch(a, b):
    """Rand oder Form in Mammographie und Sonographie gegensätzlich → Hinweis, sonst ""."""
    for name, (x, y) in (("Rand", _RAND), ("Form", _FORM)):
        for s, t in ((a, b), (b, a)):
            if x.search(s) and y.search(t) and not x.search(t) and not y.search(s):
                return f"{name} in Mammographie und Sonographie verschieden („{x.search(s).group(0)}“ / „{y.search(t).group(0)}“) – bitte prüfen"
    return ""


def zusammenfassen(m_satz, s_satz):
    """Mammographie-Satz + Sonographie-Satz derselben Läsion → ein Satz; was nicht sicher zerlegbar ist, folgt wörtlich als eigener Satz."""
    fm, fs = funde(m_satz), funde(s_satz)
    m_kurz = m_satz.rstrip().rstrip(".")
    ganz = m_kurz + ". " + s_satz.strip()
    if len(fm) != 1 or len(fs) != 1 or fm[0][2] != fs[0][2]:
        return ganz
    a, g = gruppen(s_satz[:fs[0][0]])
    vor = s_satz[:a].strip(" ,")
    if re.sub(_L + r"(?:eine?|sonographisch|sonografisch|hier|korrespondierend|auch|dort|im\s+Ultraschall)" + _R, "", vor, flags=_K).strip(" ,"):
        return ganz
    rest, nach = s_satz[fs[0][1]:].rstrip(" ."), ""
    while True:
        m = _LAGE.match(rest)
        if m:
            rest = rest[m.end():]
            continue
        m = re.match(r"\s*(?:,\s*)?(?:(?:ca\.\s+)?" + _ZAHL + r"[\d\s.,x×m]*(?:mm|cm)(?:\s+(?:groß|messend))?|mit\s+" + _ZAHL + r"[\d\s.,x×m]*(?:mm|cm))" + _R, rest, _K)
        if m and not re.match(r"\s*(?:von|zur|Abstand|Mamill)", rest[m.end():], _K):
            g.append(re.sub(r"^mit\s+", "", m.group(0).strip(" ,"), flags=_K) + ("" if re.search(r"groß|messend", m.group(0)) else " messend"))
            rest = rest[m.end():]
            continue
        break
    lage = re.search(r"\s(?:im|in)\s[^,.]*" + _L + r"(?:rechts|links|Brust|Mamma)" + _R, m_kurz)
    nach = re.sub(r"\s+", " ", rest.replace(lage.group(0), " ") if lage else rest).replace(" ,", ",").strip(" ,")
    if nach and not re.match(r"(?:und\s+)?(?:mit|ohne)(?![\wäöüß])|[a-zäöüß]+(?:\s+[a-zäöüß]+)?$", nach) \
            and not (re.match(r"[a-zäöüß]+(?:\s+[\wäöüß-]+){1,7}$", nach) and not re.search(_L + r"(?:ist|sind|zeigt|zeigen|findet|finden|besteht|und|sowie|DD)" + _R, nach, _K)):
        return ganz
    stamm = " ".join(m_kurz.lower().split())
    neu = [_endungslos(x) for x in g if not re.search(r"(?<![\wäöüß])" + re.escape(_stamm(x)) + r"(?:e[rnsm]?)?(?![\wäöüß])", stamm)]
    neu = [x for x in neu if x.lower() not in ("neu aufgetreten", "neu")]
    neu = [x for x in neu if not re.search(r"\d", x)] + [x for x in neu if re.search(r"\d", x)]
    teile = neu + ([nach] if nach and nach.lower() not in stamm else [])
    return m_kurz + (", sonographisch " + ", ".join(teile) if teile else "") + "."


# ───────────── Befehle und Titel ─────────────
_ABS = r"(?P<abs>Inspektion(?:\s+und\s+Palpation)?|Palpation|(?:Mamma|Mamm|Brust)?\s?-?\s?Sono(?:gra(?:ph|f)ie)?|Ultraschall|Mammogra(?:ph|f)ie)"
_ABS_VOR = r"(?:(?:den|die|das|der)\s+)?(?:gesamte\w*\s+|ganze\w*\s+)?(?:(?:Absatz|Abschnitt|Teil|Text)\s+(?:(?:der|zur|zum|über\s+die|für\s+die|mit\s+der)\s+)?)?"
_BITTE = r"(?:(?:bitte|wieder|komplett|ganz|auch|einfach|noch|kannst\s+du|soll|ist|wird|wurde)\s+)*"
_WEG_V = r"(?:(?:he)?raus(?:\s*(?:lösch\w*|streich\w*|nehm\w*))?|weg(?:\s*(?:lassen|lösch\w*|streich\w*|nehm\w*|machen|tun))?|(?:ge)?lösch\w*|(?:ge)?str(?:eich|ich)\w*|entfern\w*|entfällt|nicht\s+(?:durchgeführt|gemacht|erfolgt))"
_BEF_HINTEN = re.compile(r"^(?P<vor>.*?)[,.;\s]*" + _L + _BITTE + _ABS_VOR + _ABS + r"(?:\s+(?:beidseits|bds\.?|rechts|links))?\s+" + _BITTE + _WEG_V + r"(?:\s+bitte)?\s*[.!]?\s*$", _K)
_BEF_VORN = re.compile(r"^(?P<vor>.*?)[,.;\s]*" + _L + r"(?:bitte\s+)?(?:streiche?n?|lösche?n?|entferne?n?|nimm)\s+(?:bitte\s+)?" + _ABS_VOR + _ABS + r"(?:\s+(?:beidseits|bds\.?|rechts|links))?(?:\s+(?:bitte\s+)?(?:weg|(?:he)?raus))?(?:\s+bitte)?\s*[.!]?\s*$", _K)
_TITEL = re.compile(r"^\s*(?:Mammogra(?:ph|f)ie|(?:Mamma|Brust)\s?-?\s?sonogra(?:ph|f)ie)(?:\s+(?P<s>beidseits|bds\.?|rechts|links))?(?P<sono>\s+(?:und|mit)\s+(?:Mamma|Brust)?\s?-?\s?[Ss]onogra(?:ph|f)ie(?:\s+(?:beidseits|bds\.?|rechts|links))?)?"
                    r"\s*[,–:-]?\s*(?P<z>Screening|kurativ\w*)?\s*[.]?\s*$", _K)


def feld(name):
    n = (name or "").lower()
    return "inspektion" if n.startswith(("insp", "palp")) else "mammographie" if n.startswith("mammogra") else "sonographie"


def titelansage(s):
    """Reine Titelansage „Mammographie beidseits Screening“ → {zusatz, seite, sono} oder None."""
    m = _TITEL.match(s or "")
    if not m or not (m.group("z") or m.group("s")):
        return None
    z = (m.group("z") or "").lower()
    return {"zusatz": "screening" if z.startswith("screen") else "kurativ" if z else "", "seite": {"bds": "beidseits"}.get((m.group("s") or "").lower().rstrip("."), (m.group("s") or "").lower()),
            "sono": bool(m.group("sono"))}


def streichbefehl(s):
    """„[Titelansage] die Sonographie bitte rauslöschen“ → (Text davor, Feld) oder None."""
    for rx in (_BEF_HINTEN, _BEF_VORN):
        m = rx.match(s or "")
        if m and not re.search(r"(?:kein\w*|ohne|nicht)\s*$", m.group("vor"), _K):
            return m.group("vor").strip(" ,.;"), feld(m.group("abs"))
    return None


_ERG_BEI = re.compile(r"^\s*(?:bitte\s+)?(?:korrigier\w*|ergänz\w*|schreib\w*|füg\w*)\s*:?\s*(?:bitte\s+)?(?:bei|beim|unter|in|im|zu|zur)\s+(?:de[rmn]\s+)?(?:Absatz\s+|Abschnitt\s+)?" + _ABS
                      + r"\s*[:,]?\s*(?:hinzu\s*:?\s*|dazu\s*:?\s*|ein\s*:?\s*)?(?P<x>.{4,}?)\s*$", _K)


_INSP_OHNE = re.compile(r"^\s*(?:(?:bei|in)\s+der\s+)?(?P<abs>Inspektion\s+und\s+Palpation)\s+(?!und\s|bitte\s|ist\s|sind\s|war\s|entf|nicht\s)(?P<x>[^:]{4,}?)\s*$", _K)


def ergaenze_bei(s):
    """„korrigiere bei der Inspektion und Palpation positive Familienanamnese“ → „Inspektion und Palpation: Positive Familienanamnese.“"""
    m = _ERG_BEI.match(s or "") or _INSP_OHNE.match(s or "")
    if not m or re.search(_L + r"(?:mit|durch|statt|gegen|auf|anstatt)" + _R + r"|streich|lösch", m.group("x"), _K):
        return None
    x = re.sub(r"\s+(?:ergänzen|hinzufügen|dazuschreiben|einfügen)\s*\.?$", "", m.group("x"), flags=_K)
    return {"inspektion": "Inspektion und Palpation", "mammographie": "Mammographie", "sonographie": "Sonographie"}[feld(m.group("abs"))] + ": " + _sauber(x)


INSP_IMMER = re.compile(r"palpab\w*\s+(?:Resistenz|Knoten|Herd|Befund)|Familienanamnese|tastbare?\s+(?:Resistenz|Knoten)|^\s*Keine?\s+(?:tastbar|palpab)", _K)
SONO_WORT = re.compile(r"sonogra|ultraschall|echo|schall|duplex|elastogra", _K)
STANDARD = re.compile(r"^\s*(?:(?P<abs>Mammogra(?:ph|f)ie|(?:Mamma|Brust)?-?[Ss]onogra(?:ph|f)ie|Ultraschall)(?:\s+(?:beidseits|bds\.?|rechts|links))?(?:\s+und\s+(?P<abs2>(?:Mamma)?-?sonogra(?:ph|f)ie)(?:\s+(?:beidseits|bds\.?|rechts|links))?)?\s*:?\s*)?"
                      r"(?:ist\s+|sind\s+)?(?:alles\s+|(?:ein\s+)?(?:insgesamt\s+|völlig\s+|komplett\s+|beidseits\s+)?)?(?:unauff?ällige?[rsn]?(?:\s+(?:befund|mammogra(?:ph|f)ie|untersuchung|darstellung|verhältnisse))?|normal\s?befund|o\.\s?B\.?|ohne\s+Befund)(?:\s+beidseits)?\s*[.!]?\s*$", _K)


_STANDARD_HINTEN = re.compile(r"^\s*((?:ein\s+)?(?:unauff?ällige[rn]?\s+befund|normal\s?befund))\s+(?:(?:bei|in)\s+der\s+|der\s+|in\s+|bei\s+)?((?:Mammogra(?:ph|f)ie|(?:Mamma|Brust)?-?sonogra(?:ph|f)ie)(?:\s+und\s+(?:der\s+)?(?:Mamma)?-?sonogra(?:ph|f)ie)?)\s*\.?\s*$", _K)


_BEIDE_EINZELN = re.compile(r"^\s*(Mammogra(?:ph|f)ie(?:\s+(?:beidseits|bds\.?|rechts|links))?)\s*:?\s*(?:unauffällig(?:er\s+Befund)?|o\.\s?B\.?)\s*(?:,|und)\s*((?:Mamma)?-?sonogra(?:ph|f)ie)", _K)


def standard_ansage(s):
    """„Unauffälliger Befund.“ / „Alles unauffällig.“ / „Sonographie unauffällig.“ → {"alles"} bzw. {Feld, …} oder None."""
    s = _BEIDE_EINZELN.sub(r"\1 und \2", _STANDARD_HINTEN.sub(r"\2: \1.", s or ""))
    m = STANDARD.match(s or "")
    if not m:
        return None
    if not m.group("abs"):
        return {"alles"} if re.search(r"befund|alles|o\.\s?B|normal", s, _K) else None
    return {feld(m.group("abs"))} | ({"sonographie"} if m.group("abs2") else set())
