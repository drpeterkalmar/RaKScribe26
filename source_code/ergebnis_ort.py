"""Was ins Ergebnis gehört und was nicht (kaiscribe-nerven-regeln-0101-n1, Georg Riegler 01.01.2027). Alle Untersuchungen, Übung und Ordi, nur rg.

1. empfehlung(): „… weiterführende Abklärung empfohlen“, „… indiziert“, „Verlaufskontrolle in 3 Monaten“ stehen nur im Ergebnis, nie in der
   Beschreibung – auch als Nebensatz hinter einem Befund. Sie gehen nie verloren. Kein Anlass („zur Verlaufskontrolle“), nie der DEXA-Satz.
2. teilen(): „In das Ergebnis kommt A und die B“ sind zwei Punkte; ein fehlender Grad kommt aus der Beschreibung desselben Diktats.
3. diktiertes_ergebnis(): Ist das Ergebnis diktiert, kommt ein abgeleiteter Punkt nur dazu, wenn er dort noch nicht steht.
4. ansage_weg(): letzte Kontrolle – ein Satz, der nur die Untersuchung ansagt, steht nie in Befund oder Ergebnis.
Nur heute Diktiertes wird verschoben; übernommener Vorbefund und Handtext bleiben. Tests: tests/offline/test_nerven_regeln_0101.py."""
from __future__ import annotations

import re

import befund_regeln as br

_K = re.I
_A, _E = r"(?<![a-zäöüß])", r"(?![a-zäöüß])"
_ZEIT = r"(?:ca\.?\s+|etwa\s+|spätestens\s+|frühestens\s+)?(?:\d+|einem|einer|zwei|drei|vier|fünf|sechs|acht|zehn|zwölf|wenigen|einigen)(?:\s*(?:bis|-|–)\s*(?:\d+|\w+))?\s+(?:tag|woche|monat|jahr)\w*"
_WORT = re.compile(_A + r"(?:empfohlen\w*|empfehlenswert\w*|empfehle\w*|empfiehlt|anzuraten|angeraten|ratsam|indiziert)" + _E + r"|" + _A + r"(?:verlaufs|befund|röntgen|ultraschall|sono|mrt?-?|ct-?)?kontroll\w*\s+in\s+" + _ZEIT
                   + r"|" + _A + r"empfehlung" + _E + r"\s*:?\s+(?=\S)", _K)
_ANLASS = re.compile(r"(?:^|\s)(?:zur|zum|bei|im\s+rahmen\s+(?:einer|der))\s+(?:\w+\s+)?\w*kontroll\w*\s*$", _K)
_NIE = re.compile(r"\bdexa\b|\bdxa\b|knochendicht|osteodensito|opportunistisch", _K)
_NICHT = re.compile(r"wie\s+empfohlen|bereits\s+empfohlen|nicht\s+indizierte?\s|indizierte\w*\s+(?=\w)|empfohlene\w*\s+(?=[A-ZÄÖÜ])", _K)
_ADJ = (r"(?:(?:ggf\.?|gegebe(?:ne)?nfalls|allenfalls|eventuell|evtl\.?|daher|deshalb|somit|dann|eine|einer|ein|die|der|zusätzlich|ergänzend|weiters|zudem|keine?n?|nicht|dringend|ehebaldig|zeitnah|kurzfristig|engmaschig|"
        r"(?:weiter(?:führend|gehend)?|ergänzend|zusätzlich|kurzfristig|engmaschig|klinisch|sonographisch|sonografisch|bildgebend|bioptisch|histologisch|regelmäßig|zeitnah|dringend|operativ|fachärztlich|orthopädisch|"
        r"neurologisch|chirurgisch|urologisch|gynäkologisch|internistisch|laborchemisch|radiologisch|mammographisch|magnetresonanztomographisch|computertomographisch|elektrophysiologisch|diagnostisch|therapeutisch|nächst|"
        r"jährlich|halbjährlich|invasiv|minimalinvasiv|endoskopisch|weitere?)(?:e[rsnm]?)?)\s+)")
_NOMEN = (r"(?:empfehlung|\w*kontroll\w*|\w*abklärung\w*|\w*biopsie\w*|\w*korrelation\w*|\w*vorstellung\w*|\w*untersuchung\w*|mrt?|ct|pet-?ct|magnetresonanz\w*|computertomogra\w*|\w*sonogra\w*|ultraschall\w*|\w*szintigra\w*|"
          r"\w*aufnahmen?|\w*diagnostik|\w*punktion\w*|\w*therapie\w*|\w*sanierung|\w*revision|\w*abgleich|\w*angiogra\w*|arthrogra\w*|koloskopie|gastroskopie|nlg|\w*messung|konsil\w*|resektion|exstirpation|exzision|schonung|ruhigstellung)")
_ANFANG = re.compile(r"(?:^|(?<=\s))" + _ADJ + "{0,4}" + _NOMEN + _E, _K)
_VORN = re.compile(r"^\s*(?:(?:bei|falls|im\s+falle|zum|zur|für|nach|daher|deshalb|somit|ggf|gegebenenfalls|allenfalls|aus\s+(?:radiologischer|unserer)\s+sicht|in\s+(?:diesem|abhängigkeit)|je\s+nach|empf|es\s+(?:wird|ist)|wir\s+empf|"
                   r"hier(?:zu|für)|dies\w*bezüglich|weiter|ergänzend|zusätzlich|eine?|die|der|in\s+" + _ZEIT + r")\b|" + _ADJ + "{0,4}" + _NOMEN + _E + ")", _K)
_DAZU = re.compile(r"^\s*(?:zum|zur|um|da|weil|insbesondere|ggf\.?|gegebenenfalls|allenfalls|vor\s+allem|idealerweise|bevorzugt|in\s+" + _ZEIT + r"|nach\s|bei\s+(?:beschwerde|schmerz|persist|klin|bedarf)|falls)", _K)


def _gross(t):
    return t[:1].upper() + t[1:]


def _punkt(t):
    t = " ".join(t.split()).strip(" ,;")
    return _gross(t) + ("" if t.endswith((".", "!", "?")) else ".") if t else ""


def _klauseln(s):
    """[(Anfang, Ende)] an Komma/Strichpunkt (nicht in Zahlen oder Klammern); Ende = vor dem Zeichen."""
    aus, pos, tief = [], 0, 0
    for i, c in enumerate(s):
        tief += (c == "(") - (c == ")")
        if c in ",;" and tief <= 0 and not (i + 1 < len(s) and s[i + 1].isdigit()):
            aus.append((pos, i))
            pos = i + 1
    return [(a, e) for a, e in aus + [(pos, len(s))] if s[a:e].strip()]


def empfehlung_teilen(satz):
    """Satz → (Befundteil, Empfehlung); ohne Empfehlung (satz, ""). Lässt sich der Satz nicht sicher teilen, bleibt er ganz."""
    s = " ".join((satz or "").split())
    m = next((x for x in _WORT.finditer(s) if not _NICHT.match(s[max(0, x.start() - 0):]) and not _ANLASS.search(s[:x.end()].split(" in ")[0])), None)
    if m is None or _NIE.search(s) or _NICHT.search(s):
        return satz, ""
    k = s.rstrip(" .")
    kl = _klauseln(k)
    i = next((n for n, (a, e) in enumerate(kl) if a <= m.start() < max(e, a + 1)), len(kl) - 1)
    von, bis = i, i
    while von > 0 and _ANFANG.match(k[kl[von - 1][0]:kl[von - 1][1]].strip()) and not br.has_pathology(re.sub(_NOMEN, " ", k[slice(*kl[von - 1])], flags=_K)):
        von -= 1                                # „Abklärung mittels MRT, allenfalls CT empfohlen“
    while bis + 1 < len(kl) and _DAZU.match(k[kl[bis + 1][0]:kl[bis + 1][1]]):
        bis += 1
    a, e = kl[von][0], kl[bis][1]
    t = k[a:e]
    if not _VORN.match(re.sub(r"^\s*(?:und|sowie)\s+", "", t, flags=_K)):      # „Geringer Erguss und Verlaufskontrolle in 6 Wochen“: in der Klausel trennen
        z = [x for x in _ANFANG.finditer(t) if x.start() < max(1, m.end() - a)]
        z = [x for x in z if re.match(r"empfehlung", x.group(0), _K) or not re.search(r"(?:^|\s)(?:in|im|an|am|der|des|dem|den|mit|ohne|mittels|nach|vor|zur|zum|laut|aus|durch|per|bei|als|eine[rsnm]?)\s*$", t[:x.start()], _K)]
        if z and t[:z[0].start()].strip():
            a += z[0].start()
        elif br.has_pathology(t):
            return satz, ""
    teil = re.sub(r"^\s*(?:und|sowie)\s+", "", k[a:e], flags=_K)
    vorn = re.sub(r"[\s,;]+(?:und|sowie|daher|deshalb|somit|mit|-|–)?\s*$", "", k[:a], flags=_K).strip(" ,;")
    hinten = re.sub(r"^[\s,;]*(?:und|sowie)?\s*", "", k[e:], flags=_K).strip(" ,;")
    if re.search(_A + r"(?:kein\w*|nicht|ohne|weder|noch)$", vorn, _K):
        return satz, ""                         # nie eine Verneinung von ihrem Wort trennen
    if re.fullmatch(r"(?:(?:erstens|zweitens|drittens|viertens|fünftens|sechstens|außerdem|weiters|ebenso|dennoch|trotzdem|hier|insgesamt|punkt|\d+\.?)[\s,:]*)+", vorn, _K):
        vorn, teil = "", k[:e]                  # „Zweitens weiterführende Abklärung empfohlen“: das Steuerwort bleibt beim Satz
    rest = ". ".join(x for x in (vorn, _gross(hinten)) if x)
    if rest and not re.search(r"[A-ZÄÖÜa-zäöü]{3}", rest):
        rest = ""
    return (_punkt(rest) if rest else ""), _punkt(teil)


def trennen(text, befehl=lambda _s: False):
    """Diktat → Diktat: die Empfehlung hinter einem Befund wird ein eigener Satz („… Erguss, Kontrolle in 6 Wochen“); sonst unverändert."""
    if not _WORT.search(text or ""):
        return text
    aus = []
    for a, e in br.saetze_mit_lage(text):
        s = text[a:e].strip()
        rest, emp = ("", "") if _KOPF.match(s) or befehl(s) else empfehlung_teilen(s)
        aus.append(f"{rest} {emp}" if rest and emp and _norm(s).endswith(_norm(emp)) else s)
    neu = " ".join(aus)
    wie = lambda t: re.sub(r"\b(?:und|sowie|mit|daher|deshalb|somit)\b\s*", "", _norm(t))   # noqa: E731
    return neu if wie(neu) == wie(text) and neu != " ".join(text.split()) else text


def ohne_empfehlung(hinweise, regionen=None):
    """„… ist noch keinem Normalsatz zugeordnet“ gilt nicht für eine Empfehlung (steht im Ergebnis) und nicht für die Ansage der Untersuchung."""
    return [h for h in hinweise if not ("keinem Normalsatz zugeordnet" in h and (m := re.match(r"„(.+?)“ ist", h)) and (empfehlung_teilen(m.group(1))[0] == "" or ist_ansage(m.group(1), regionen)))]


# ───────────────────────────── Text in Abschnitten ─────────────────────────────
def _abschnitte(z):
    """[(Titelzeile, [Befundzeilen], Kopf Ergebnis oder None, [Ergebniszeilen])] als Zeilennummern."""
    aus, akt, im = [], None, False
    for i, x in enumerate(z):
        k = x.strip().lower().rstrip(":")
        if k == "## ergebnis":
            if akt is None:
                akt = [None, [], None, []]
                aus.append(akt)
            akt[2], im = i, True
        elif k == "## befund":
            if akt is None:
                akt = [None, [], None, []]
                aus.append(akt)
            im = False
        elif x.startswith("## "):
            akt, im = [i, [], None, []], False
            aus.append(akt)
        elif akt is not None and x.strip():
            akt[3 if im else 1].append(i)
    return aus


def _saetze(zeile):
    return [zeile[a:e].strip() for a, e in br.saetze_mit_lage(zeile) if zeile[a:e].strip()]


def _ohne_nr(z):
    return re.sub(r"^\s*\d+\.\s+", "", z)


def _norm(s):
    return " ".join(re.findall(r"[a-zäöüß0-9]+", (s or "").lower()))


def _worte(s):
    return set(re.findall(r"[a-zäöüß]{4,}|\d+", (s or "").lower()))


def _raus(zeile, satz):
    return re.sub(r"[ \t]{2,}", " ", zeile.replace(satz, "", 1)).strip()


def _dazu(z, t, punkt):
    """Punkt ans Ende des Ergebnisses, vor ACR/BI-RADS und Prüfzeilen; nur mit vorhandenem Ergebnis nummeriert."""
    if t[2] is None:
        i = max([t[0] if t[0] is not None else 0] + t[1])
        z[i] = f"{z[i]}\n\n## Ergebnis\n{punkt}"
        return
    p = [i for i in t[3] if z[i].strip() and not re.match(r"\s*(?:acr|bi-?\s?rads|⚠)", z[i], _K)]
    if not p:
        z[t[2]] = f"{z[t[2]]}\n{punkt}"
        return
    nr = [int(x.group(1)) for i in p for x in [re.match(r"\s*(\d+)\.\s+", z[i])] if x]
    z[p[-1]] = f"{z[p[-1]]}\n" + (f"{max(nr) + 1}. " if nr else "") + punkt


def empfehlung(text, dikt):
    """Empfehlungen aus der Beschreibung ins Ergebnis. → (Text, [neue Sätze])."""
    heute = [e for s in dikt for x in _saetze(s) for e in [empfehlung_teilen(x)[1]] if e]
    if not heute:
        return text, []
    worte = [_worte(x) for x in heute]
    z, neu = text.split("\n"), []
    for t in _abschnitte(z):
        if t[0] is None:
            continue                            # Leistung ohne Vorlage: das Diktat steht als Text da
        weg = []
        for i in t[1]:
            if z[i].lstrip().startswith("⚠"):
                continue
            marke = re.match(r"\s*[A-ZÄÖÜ][\wäöüß /()-]{2,40}:\s+(?=\S)", z[i])
            for s in _saetze(z[i]):
                m = re.match(re.escape(marke.group(0).strip()) + r"\s*", s) if marke else None
                kern = s[m.end():] if m else s
                rest, e = empfehlung_teilen(kern)
                w = _worte(e)
                if not e or not any(len(w & x) >= 0.7 * len(w) for x in worte):
                    continue
                z[i] = z[i].replace(kern, rest, 1) if rest else _raus(z[i], kern if m else s)
                z[i] = re.sub(r"[ \t]{2,}", " ", z[i]).rstrip()
                weg.append(e)
                if rest:
                    neu.append(rest)
        da = " ".join(z[i] for i in t[3]) if t[2] is not None else ""
        for e in dict.fromkeys(weg):
            neu.append(e)
            if not _norm(e) in _norm(da) and not (_worte(e) and _worte(e) <= _worte(da)):
                _dazu(z, t, e)
                da += " " + e
    return re.sub(r"\n{4,}", "\n\n\n", "\n".join(z)), neu


# ───────────────────────────── Ergebnis diktiert ─────────────────────────────
_GRAD = (r"(?:(?:gering|mäßig|mittel|hoch|leicht)(?:gradig)?-?\s+bis\s+)?(?:geringst|gering|mäßig|mässig|mittel|hoch|leicht|schwer|deutlich|diskret|minimal|ausgeprägt|beginnend|moderat|erheblich|massiv|fortgeschritten)(?:gradig)?e[rsnm]?")
_GRAD_VORN = re.compile(r"^(" + _GRAD + r")\s+", _K)
_FUELL = {"rechts", "links", "beidseits", "einer", "eines", "einem", "eine", "nervus", "musculus", "nach", "sowie", "des", "der", "die", "das", "und", "mit", "bei", "am", "im"}
_KOPF = re.compile(r"^\s*(?:(?:und\s+)?(?:in|ins)\s+(?:das\s+)?ergebnis\s+(?:kommt|kommen|gehört|gehören|schreib\w*(?:\s+(?:wir|bitte))?)|ergebnis|beurteilung)\s*:?\s+(?P<r>\S.*)$", _K)


def _stamm(w):
    w = re.sub(r"zeichen$", "", w.lower())
    return re.sub(r"(?:e[rsnm]?|s|n)$", "", w) if len(w) > 5 else w


def _inhalt(s):
    """Inhaltswörter ohne Grad, Maß und Füllwörter."""
    s = re.sub(_A + _GRAD + _E, " ", re.sub(r"\([^()]*\)", " ", s or ""), flags=_K)
    return {_stamm(w) for w in re.findall(r"[A-Za-zÄÖÜäöüß]{3,}|[A-Z]\d+|\d+", s) if w.lower() not in _FUELL}


def _grade(s):
    return {re.sub(r"gradig$", "", re.sub(r"e[rsnm]?$", "", g.lower())) for g in re.findall(_A + "(" + _GRAD + ")" + _E, s, _K)}


def _grad_dazu(teil, beschreibung):
    """„Atrophie des M. X“ + beschrieben „Geringe Atrophiezeichen des M. X“ → „Geringe Atrophie des M. X“. Nur eindeutig, sonst wie diktiert."""
    k = teil.strip().rstrip(".")
    if re.search(_A + _GRAD + _E, k, _K) or not re.match(r"[A-ZÄÖÜ]", _gross(k)) or re.search(_A + r"(?:kein\w*|ohne|nicht)" + _E, k, _K):
        return teil
    kopf = re.match(r"[A-Za-zÄÖÜäöüß-]+", k)
    if kopf is None:
        return teil
    w, grade = kopf.group(0), {}
    rest = _inhalt(k) - {_stamm(w)}
    for s in beschreibung:
        for m in re.finditer(_A + "(" + _GRAD + r")\s+(" + re.escape(w) + r"(?:zeichen)?)" + _E, s, _K):
            if m.group(2).lower() != w.lower() and not w.lower().endswith(("ie", "ung", "ion", "ose")):
                continue
            if re.search(r"\b(?:kein\w*|ohne|nicht)\b[^,;]*$", s[:m.start()], _K) or not rest <= _inhalt(s):
                continue
            grade[m.group(1).lower()] = 1
    return _gross(next(iter(grade))) + " " + _gross(k) + "." if len(grade) == 1 else teil


def _zwei(r):
    """„A bei B und die C“ → [A bei B, C]; ohne sichere Grenze [r]. „der“ trennt nur, wenn davor kein Genitiv mit „der“ steht."""
    for m in re.finditer(r"\s+(?:und|sowie)\s+(?:auch\s+)?(?P<a>die|das|der|eine?)\s+(?=\S)", r, _K):
        b, a = r[m.end():], r[:m.start()]
        if not (br.has_pathology(b) or re.match(r"(?:\w+\s+)?\w*(?:atrophie|luxation|verdickung|kompression|erguss|ödem)", b, _K)) or not br.has_pathology(a) and len(a.split()) < 2:
            continue
        if m.group("a").lower() == "der" and re.search(_A + r"(?:der|des|einer)\s+(?:\S+\s+)?\S+$", a, _K):
            continue                            # „Zeichen der Gonarthrose und der Chondrokalzinose“
        return [a, b]
    return [r]


def teilen(text):
    """Diktat → Diktat: „In das Ergebnis kommt A und die B“ → „Ergebnis: A. Ergebnis: B.“, fehlender Grad aus der Beschreibung davor."""
    if not re.search(r"ergebnis|beurteilung", text, _K):
        return text
    st = [text[a:e] for a, e in br.saetze_mit_lage(text)]
    davor, aus = [], []
    for s in st:
        m = _KOPF.match(s)
        if m is None or re.match(r"(?:kommt|kommen|gehör|wie|unveränd|unauff|\d+\.)", m.group("r"), _K):
            aus.append(s.strip())
            davor.append(s)
            continue
        teile = _zwei(m.group("r").strip().rstrip("."))
        neu = [_grad_dazu(x, davor) for x in teile]
        aus.append(s.strip() if neu == teile == [m.group("r").strip().rstrip(".")] else " ".join("Ergebnis: " + _punkt(x) for x in neu))
    return " ".join(aus) if aus != [x.strip() for x in st] else text


def _dasselbe(p, q):
    """Sagen zwei Ergebnispunkte dasselbe (gleiche Diagnose/Struktur, kein Widerspruch in Seite, Höhe oder Verneinung)? q = diktiert."""
    wp, wq = _inhalt(p), _inhalt(q)
    if not wp or not wq or bool(re.search(r"\bkein", p, _K)) != bool(re.search(r"\bkein", q, _K)):
        return False
    seiten = [{x.lower() for x in re.findall(_A + r"(rechts|links|beidseits)" + _E, y, _K)} for y in (p, q)]
    if seiten[0] and seiten[1] and seiten[0] != seiten[1]:
        return False
    zahl = [{x for x in w if re.search(r"\d", x)} for w in (wp, wq)]
    if zahl[0] and zahl[1] and zahl[0] != zahl[1]:
        return False
    return wp <= wq or wq <= wp and len(wq) >= 1 and not _mehr(wp - wq)


def _mehr(w):
    """Nennt der abgeleitete Punkt noch eine weitere Diagnose?"""
    return any(re.search(r"(?:os|itis|om|ruptur|fraktur|läsion|syndrom|atroph|luxation|erguss|zyst|stenose|hernie|ödem)$|riss$", x) for x in w)


_NERV = re.compile(r"(?:\bn\.\s*|\bnervus\s+|plexus\s+)([a-zäöüß]{4,})", _K)


def diktiertes_ergebnis(text, erg_dikt, nerv=False):
    """Abgeleitete Ergebnispunkte neben dem diktierten Ergebnis: nie doppelt. → (Text, [neue Sätze], [Hinweise])."""
    erg_dikt = [x for x in erg_dikt if x.strip()]
    if not erg_dikt:
        return text, [], []
    z, neu, hinw = text.split("\n"), [], []
    dn = [_norm(x) for x in erg_dikt]
    for t in _abschnitte(z):
        punkte = [i for i in t[3] if not re.match(r"\s*(?:acr|bi-?\s?rads|⚠)", z[i], _K)]
        bef = " ".join(z[i] for i in t[1])
        def ist_dikt(i):
            n = _norm(_ohne_nr(z[i]))
            w = _inhalt(_ohne_nr(z[i]))
            return any(n and (n.startswith(x) or x.startswith(n)) or w and w == _inhalt(y) for x, y in zip(dn, erg_dikt))
        diktiert = [i for i in punkte if ist_dikt(i)]
        # dieselbe Diagnose zweimal (eine mit, eine ohne Grad): EIN Punkt
        for i in list(punkte):
            if z[i] is None or i not in punkte:
                continue
            for j in diktiert:
                if i == j or z[j] is None or z[i] is None or len(diktiert) > 1 and i in diktiert and i < j:
                    continue
                p, q = _ohne_nr(z[i]), _ohne_nr(z[j])
                gleich = _dasselbe(p, q) or nerv and i not in diktiert and _nerv_schon_da(p, q)
                if not gleich:
                    continue
                gp, gq = _grade(p), _grade(q)
                if gp and gq and gp != gq and _dasselbe(p, q):
                    hinw.append(f"Grad verschieden: Ergebnis „{q.rstrip('.')}“, beschrieben „{p.rstrip('.')}“ – bitte prüfen")
                if i in diktiert and len(_worte(p)) > len(_worte(q)):
                    i, j = j, i                 # beide diktiert: der ausführlichere bleibt
                z[i] = None
                break
        # „Ergebnis: X“ steht wortgleich zweimal in der Beschreibung: einmal genügt
        gesehen = set()
        for i in t[1]:
            for s in _saetze(z[i]):
                n = _norm(s)
                if n in gesehen and any(n == x for x in dn):
                    k = z[i].rfind(s)
                    z[i] = re.sub(r"[ \t]{2,}", " ", z[i][:k] + z[i][k + len(s):]).strip()
                gesehen.add(n)
        del bef
    z = [x for x in z if x is not None]
    return _nummern("\n".join(z)), neu, hinw


def _nerv_schon_da(p, q):
    """Nervenbefund p, und das diktierte Ergebnis q nennt denselben Nerv schon (Muskelbefunde zählen für sich)."""
    if re.search(r"atroph|denervat|muskul|\bmm?\.\s|ödem", p, _K) or not (a := {x.lower() for x in _NERV.findall(p)}):
        return False
    return bool(a & {x.lower() for x in _NERV.findall(q)}) and not re.search(r"atroph|denervat|muskul", q.split(" bei ")[0], _K)


def _nummern(text):
    """Ergebnis je Abschnitt neu zählen; ein einzelner Punkt steht ohne Nummer."""
    z = text.split("\n")
    for t in _abschnitte(z):
        p = [i for i in t[3] if re.match(r"\s*\d+\.\s+", z[i])]
        for n, i in enumerate(p, 1):
            z[i] = (f"{n}. " if len(p) > 1 else "") + _ohne_nr(z[i])
    return "\n".join(z)


# ───────────────────────────── Ansage ─────────────────────────────
_ANSAGE = re.compile(r"^(?:(?:hochauflösende[rn]?|native)\s+)?(?:nerven\s?-?)?(?:sonogra(?:ph|f)ie|ultraschall(?:untersuchung)?|röntgen(?:untersuchung|aufnahme)?|mrt?|ct|magnetresonanztomogra(?:ph|f)ie|computertomogra(?:ph|f)ie)\s+"
                     r"(?:(?:des|der|vom|von|beider)\s+)?(?:(?:rechten?|linken?)\s+)?(?P<r>[^,;:]{3,60})$", _K)
_BEFUNDWORT = re.compile(r"unauff|regelrecht|normal|o\.?\s?b\b|empf|indiziert|kein|ohne|nicht|zeigt|ergibt|ist\b|wurde|erfolgt|gering|mäßig|deutlich|\d\s*mm|vom\s+\d|extern|vorlieg|vergleich|bekannt|verdacht|zustand|status", _K)


def ist_ansage(satz, regionen=None):
    """„Sonographie des Nervus ulnaris rechts.“ – nur die Untersuchung, kein Befund."""
    s = satz.strip().rstrip(" .")
    m = _ANSAGE.match(s)
    if m is None or _BEFUNDWORT.search(m.group("r")) or br.has_pathology(s):
        return False
    return bool(_NERV.search(m.group("r") + " ")) or regionen is not None and bool(regionen(m.group("r")))


def ansage_weg(text, dikt, regionen):
    """Letzte Kontrolle: ein Satz, der nur die Untersuchung ansagt und so diktiert ist, kommt aus Befund und Ergebnis. → Text"""
    heute = {_norm(x) for s in dikt for x in _saetze(s) if ist_ansage(x, regionen)}
    if not heute:
        return text
    z = text.split("\n")
    for t in _abschnitte(z):
        if t[0] is None:
            continue
        for i in t[1] + t[3]:
            for s in _saetze(_ohne_nr(z[i])):
                if ist_ansage(s, regionen) and (_norm(s) in heute or _norm(s).replace(" n ", " nervus ") in heute):
                    z[i] = _raus(z[i], s)
            if re.fullmatch(r"\s*\d+\.\s*", z[i]):
                z[i] = ""
    z = [x for i, x in enumerate(z) if x.strip() or i not in {k for t in _abschnitte(text.split("\n")) for k in t[3]}]
    return _nummern("\n".join(z))
