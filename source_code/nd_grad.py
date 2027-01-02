"""Grad beim Nachbefunden mitändern (kaiscribe-nachdiktat-grad-n1, Georg Riegler 02.01.2027 07:05 „Ja so machen“, nur rg, Übung und Ordi).

Ändert ein Diktat in einem Befund aus der Vidierliste den Grad einer Diagnose im Ergebnis, folgt der Grad in der Beschreibung dieser
Diagnose im Befund. Geändert wird nur, wenn GENAU EIN Satz dazugehört (gleiche Untersuchung, Seite, Höhe, Kompartiment, Gelenk) und sein
Grad der bisherige ist. Ist der Satz wörtlich der Hauswortlaut des alten Grades (georg_wortlaute.json, K&L-Tabelle, Spondylose), kommt der
Hauswortlaut des neuen; sonst wechseln nur die Gradwörter. Maße, Seite und andere Diagnosen ändert hier nichts. Mehrere Sätze, gemischte
Grade („mäßige … mit geringen …“), „mäßig- bis hochgradig“ oder kein Grad: nichts ändern, Hinweis. Nur für Diktat: von Hand Getipptes und
ein nur im Befund geänderter Grad geben einen Hinweis (hinweise()).
Gerechnet wird aus dem Vergleich vorher/nachher, deshalb gilt es für jeden Diktatweg. m = Modul nachdiktat (Aufbau, Sätze).
Test: tests/offline/test_nachdiktat_grad.py, Soll-Fälle ND-GRAD-…"""
from __future__ import annotations

import difflib
import functools
import re
from dataclasses import dataclass, field

import befund_regeln as br
import befundfeld as bf
import beschreibung as bs
import cas_vorlagen as cv
import nd_spezial as nds
import nur_befund as nb

SCHALTER = "nachdiktat_grad"
HINWEIS_E = "Grad im Ergebnis geändert – Beschreibung „{}“ steht unverändert im Befund"
HINWEIS_B = "Grad im Befund geändert – „{}“ steht unverändert im Ergebnis"
VORN = ("Grad im Ergebnis geändert – ", "Grad im Befund geändert – ")

_GRENZE = re.compile(r"[,;]|(?<![\wäöüß])(?:und|sowie|bzw|aber|mit|bei)(?![\wäöüß])", re.I)
_SPANNE = re.compile(r"(?:gradig\w*|gering\w*|m[äa]ßig\w*|leicht\w*|mittel\w*|hoch|deutlich\w*)-?\s+bis(?:\s+zu)?\s*$", re.I)
_VERNEINT = re.compile(r"^(?:derzeit\s+)?(?:kein\w*|ohne)\s", re.I)
_FERTIG = re.compile(r"aufgehoben|vollständig|komplett", re.I)            # „Aufgehobener Gelenksspalt“: das Gradwort allein genügt nicht
_KOMP = re.compile(r"(?<![a-zäöüß])(medial|lateral|ventral|dorsal)", re.I)
_GELENKWORT = re.compile(r"([a-zäöüß]{4,})gelenk(?!s?spalt|fläch|s?erguss|s?erguß|kapsel|s?arthro)", re.I)
# Gelenk je Diagnose bzw. Beschreibung; verschiedene Gelenke gehören nie zusammen
_GELENKE = tuple((k, re.compile(x, re.I)) for k, x in nb._GELENK) + tuple((k, re.compile(x, re.I)) for k, x in (
    ("ft", r"femorotibial|gon-?arthro|kniegelenks?arthro"), ("fp", r"pangonarthro"), ("gh", r"glenohumeral|omarthro|schultergelenk"),
    ("ac", r"(?<![a-z])ACG?(?![a-z])"), ("hg", r"co[xk]arthro|hüftgelenk"), ("facet", r"facettengelenk|wirbelgelenk|spondylarthro"),
    ("band", r"osteochondro|bandscheib|zwischenwirbel|intervertebralra|dis[ck]opath"),
    ("mtp1", r"großzehengrundgelenk|großzehe im grundgelenk|hallux|MTP(?:[\s-]Gelenk)?[\s-]*(?:1|I)(?![\dIV])"), ("osg", r"(?<![a-z])OSG|oberen sprunggelenk"),
    ("usg", r"(?<![a-z])USG|unteren sprunggelenk")))
# Beschreibung ↔ Diagnose zusätzlich zu nur_befund_regeln.json → kopplung
_DAZU = tuple((re.compile(a, re.I), re.compile(b, re.I)) for a, b in (
    (r"osteochondro|dis[ck]opath", r"intervertebralra|bandscheiben(?:raum|räum|fach|fäch)"),
    (r"steatos", r"echogenität|echoreich"), (r"hallux valgus", r"valgusstellung"),
    (r"karpaltunnel|sulcus|guyon", r"eingeengt|einengung|kompr"), (r"spinalkanalstenos|vertebrostenos", r"spinalkanal"),
    (r"foramenstenos", r"foramen|foramina")))
_ARTHROSE = re.compile(r"arthros|arthrot", re.I)
_ARTHROSE_BILD = re.compile(r"gelenkspalt|osteophyt|sklerosierung|randzuschärfung|arthrot", re.I)
_BILDWORT = re.compile(r"^(?:osteophyt|zyst|geröllzyst|randosteophyt)")       # beschreibt die Arthrose, ist keine eigene Diagnose
_NEUTRAL = re.compile(r"(?<![\wäöüß])(?:rechts|links|beidseits|bds|re|li)(?![\wäöüß])|\d+(?:[.,]\d+)?|(?<![A-Za-z])(?:Th|[CTLS])(?=\s?\d)", re.I)


def an(kuerzel):
    return nb.funktion_an(SCHALTER, kuerzel)


# ───────────────────────────── Aussagen: je Gradwort ein Abschnitt des Satzes ─────────────────────────────
@dataclass
class Aussage:
    teil: int
    zeile: int
    sa: int                      # Satz in der Zeile
    se: int
    a: int                       # Abschnitt im Satz
    e: int
    satz: str
    text: str                    # Abschnitt ohne K&L-Klammer
    ort: str                     # wie text, ohne eigene Angabe aus dem Abschnitt davor („…, links geringe“)
    dx: set = field(default_factory=set)
    grad: tuple = ()             # (Anfang, Ende) des Gradworts im Satz
    stufe: int = 0               # 0 = ohne Grad
    spanne: bool = False         # „mäßig- bis hochgradig“


def _ohne_klammer(t):
    for rx in (re.compile(r"\((?=[^)]*\bGrad\b)[^)]*\)"), br._KL_KI):
        t = rx.sub(lambda m: " " * len(m.group(0)), t)
    return t


def _glatt(t):
    return re.sub("gelenksspalt", "gelenkspalt", t or "", flags=re.I)


def _dx(m, t):
    return {x for x in m._dx(t) if not _BILDWORT.match(x)}


def _hat_hauptwort(t):
    return any(w[:1].isupper() and not nb.grad_wort(w) and not nb._seiten_wort(w) for w in re.findall(r"[A-Za-zÄÖÜäöüß]{4,}", t))


def aussagen(m, teil, zeile, sa, satz):
    roh = _ohne_klammer(satz)
    g = nb.grade_in(roh)
    grenzen = [0]
    for (_a, e0, _s), (a1, _e, _s1) in zip(g, g[1:]):
        t = list(_GRENZE.finditer(roh, e0, a1))
        grenzen.append(t[-1].start() if t else a1)
    out = []
    for i, a in enumerate(grenzen):
        e = grenzen[i + 1] if i + 1 < len(grenzen) else len(satz)
        text = roh[a:e]
        vor = out[-1] if out else None
        nackt = vor is not None and not _hat_hauptwort(text)
        ort = text
        if vor is not None:
            for worte in (nb._seiten_wort, _KOMP.findall, nb._HOEHE.findall, _gelenkworte):
                if not worte(text) and not (worte is _gelenkworte and _dx(m, text)):
                    ort += "".join(" " + w for w in sorted(worte(vor.ort)))
        out.append(Aussage(teil, zeile, sa, sa + len(satz), a, e, satz, (vor.text + " " if nackt else "") + text, ort,
                           _dx(m, text) or (vor.dx if nackt else set()), g[i][:2] if g else (), g[i][2] if g else 0,
                           bool(g and _SPANNE.search(roh[:g[i][0]]))))
    return out


def _gelenke(t):
    return {k for k, rx in _GELENKE if rx.search(_glatt(t))}


def _gelenkworte(t):
    return [x.group(0) for _k, rx in _GELENKE for x in [rx.search(_glatt(t))] if x]


@dataclass
class Gruppe:
    """Ein Ergebnis und die Untersuchungen, für die es gilt."""
    teile: list
    ergebnis: list               # Aussagen
    befund: list


def _gruppen(m, zeilen, nur_dexa=False):
    teile, out, offen = m.lesen(zeilen), [], []
    for k, t in enumerate(teile):
        offen.append(k)
        if t.label < 0:
            continue
        zu = [x for x in offen if not (nds.ist_dexa_titel(teile[x].titel) or nds.ist_brust_titel(teile[x].titel) or nur_dexa and not teile[x].titel)]
        erg = [] if k not in zu else [x for i in t.punkte for a, e in m._saetze(zeilen[i], m._punkt_vorn(zeilen[i], i == t.label))
                                      for x in aussagen(m, k, i, a, zeilen[i][a:e])]
        bef = [x for n in zu for i in teile[n].befund for a, e in m._saetze(zeilen[i], m._punkt_vorn(zeilen[i]))
               for x in aussagen(m, n, i, a, zeilen[i][a:e])]
        out.append(Gruppe([(n, teile[n].titel) for n in zu], erg, bef))
        offen = []
    return out


def _stelle_gleich(a, b, titel_a="", titel_b=""):
    """Seite, Höhe, Kompartiment und Gelenk widersprechen sich nicht (fehlende Angabe zählt als passend)."""
    def mit(t, titel):
        s = nb._seiten_wort(titel)
        return t if nb._seiten_wort(t) or len(s) != 1 else f"{t} {next(iter(s))}"
    ka, kb = ({x.lower() for x in _KOMP.findall(t)} for t in (a, b))
    ga, gb = _gelenke(a), _gelenke(b)
    return nb._gleiche_stelle(mit(a, titel_a), mit(b, titel_b)) and not (ka and kb and not ka & kb) and not (ga and gb and not ga & gb)


def _fremdes_gelenk(satz, diag, titel):
    """Nennt die Beschreibung ein Gelenk, das weder Diagnose noch Überschrift nennen?"""
    bekannt = f"{diag} {titel}".lower()
    return not _gelenke(satz) & _gelenke(diag) and any(w.lower()[:6] not in bekannt for w in _GELENKWORT.findall(satz))


def _neutral(t):
    t = _NEUTRAL.sub(" ", " ".join(w for w in _glatt(_ohne_klammer(t)).split() if not nb.grad_wort(w.strip(".,;"))))
    return nb._falten(t)


def _georg(diag, titel):
    """Georgs bestätigte Wortlaute für diese Diagnose: {Stufe: Beschreibungssatz} (nur Einträge mit genau einem Satz mit Grad)."""
    out, reg = {}, cv.regionen(titel)
    for e in bs.georg_eintraege():
        er = str(e.get("ergebnis") or "")
        g = nb.grade_in(_ohne_klammer(er))
        v = f"{(e.get('leistung') or {}).get('text') or ''} {e.get('struktur') or ''}"
        if len(g) != 1 or _neutral(er) != _neutral(diag) or reg and cv.regionen(v) and not reg & cv.regionen(v):
            continue
        s = [x for x in nb.saetze(str(e.get("beschreibung") or ""), teilen=False) if nb.grade_in(x)]
        if len(s) == 1:
            out.setdefault(g[0][2], s[0].strip())
    return out


def _gehoert(d, b, titel):
    """Beschreibt die Aussage b (Befund, Untersuchung titel) die Diagnose d?"""
    if not _stelle_gleich(d.ort, b.ort, "", titel) or _fremdes_gelenk(b.ort, d.ort, titel):
        return False
    if b.dx:                                             # nennt selbst eine Diagnose: nur dieselbe
        return bool(d.dx & b.dx)
    return _bild(d, b.text, titel)


def _bild(d, text, titel):
    dt, bt = _glatt(d.text), _glatt(text)
    reg = cv.regionen(titel)
    fam = [f for f in nb.regeln()["kopplung"] if re.search(f["ergebnis"], dt, re.I)]
    for f in fam:
        if (not f.get("region") or not reg or f["region"] in reg) and re.search(f["beschreibung"], bt, re.I):
            return True
    if any(x.search(dt) and y.search(bt) for x, y in _DAZU):
        return True
    if not fam and _ARTHROSE.search(dt) and _ARTHROSE_BILD.search(bt):
        return True
    return any(_neutral(s) == _neutral(bt) for s in _georg(d.text, titel).values())


# ───────────────────────────── Hauswortlaut ─────────────────────────────
def _kl_grad(text):
    g = br._kl_grad_zeile(_ohne_klammer(text))
    return int(g) if g and not br._KL_AUSNAHME.search(text) else 0


def _tabelle(satz):
    """K&L-Standardsatz (auch Georgs Hausform „mit mäßigen Osteophyten“) → (Grad, davor, dahinter) | None"""
    return bf._kl_tabellensatz(re.sub(r"(verschmälerung mit )mäßigen( Osteophyten und subchondraler)", r"\1multiplen\2", satz))


def _spondylose(stufe):
    import satz_bibliothek as sb  # noqa: PLC0415
    w = (sb.daten().get("wirbelsaeule") or {}).get("spondylose") or {}
    return str(w.get({1: "gering", 2: "mäßig", 3: "hochgradig"}[stufe]) or "")


def _hauswortlaut(alt, neu, satz, titel):
    """Ist satz wörtlich der Hauswortlaut zu alt? → (ja, Satz für neu | "")"""
    s = satz.strip()
    if re.search(r"spondylos(?!e\s*deformans)", alt.text, re.I) and alt.stufe and neu.stufe:
        v, n = _spondylose(alt.stufe), _spondylose(neu.stufe)
        if "<Höhe>" in v and "<Höhe>" in n:
            a, e = v.split("<Höhe>")
            if s.startswith(a.rstrip()) and s.endswith(e) and re.fullmatch(r"(?:\s+[\w/–-]+(?:\s+(?:bis|und|sowie)\s+[\w/–-]+)*)?", s[len(a.rstrip()):len(s) - len(e)]):
                h = s[len(a.rstrip()):len(s) - len(e)].strip()
                return True, " ".join(n.replace("<Höhe>", h).split()).replace(" .", ".")
    g = _georg(alt.text, titel)
    kl, ka, kn = _tabelle(s), _kl_grad(alt.text), _kl_grad(neu.text)
    tab = bool(kl and ka and kl[0] == ka)
    if not tab and not (alt.stufe in g and _neutral(g[alt.stufe]) == _neutral(s)):
        return False, ""
    zahl = lambda x: re.findall(r"\d+(?:[.,]\d+)?", x)   # noqa: E731
    if neu.stufe != alt.stufe and neu.stufe in g:
        x = g[neu.stufe]
        if tab and kl[1].strip() and not x.lower().startswith(kl[1].strip().lower()):
            x = kl[1] + x[:1].lower() + x[1:]
        if tab and kl[2]:
            x = x.rstrip(".") + kl[2] + "."
        if zahl(x) == zahl(s) and nb._seiten_wort(x) == nb._seiten_wort(s):
            return True, x
    return tab, bf._kl_satz(kn, kl[1], kl[2]) if tab and kn else ""


# ───────────────────────────── was hat sich geändert ─────────────────────────────
def _schluessel(x):
    return x.ort if x.dx else x.ort + " " + _neutral(x.text)


def _paare(alt, neu, titel):
    """Diagnosen, deren Grad sich im Ergebnis geändert hat: [(vorher, nachher)]."""
    va, vn = {(" ".join(x.satz.split()), x.a) for x in alt}, {(" ".join(x.satz.split()), x.a) for x in neu}
    rest = [x for x in alt if (" ".join(x.satz.split()), x.a) not in vn]
    out = []
    for n in neu:
        if (" ".join(n.satz.split()), n.a) in va or not n.stufe:
            continue
        k = [x for x in rest if (x.dx & n.dx if x.dx or n.dx else _neutral(x.text) and _neutral(x.text) == _neutral(n.text)) and _stelle_gleich(x.ort, n.ort)]
        k = [x for x in k if _stelle_wie(x, n)] or k
        if len(k) == 1 and (k[0].stufe != n.stufe or _kl_grad(k[0].text) != _kl_grad(n.text)):
            out.append((k[0], n))
    return out


def _stelle_wie(a, b):
    return (nb._seiten_wort(a.ort), set(_KOMP.findall(a.ort.lower())), set(nb._HOEHE.findall(a.ort))) == \
        (nb._seiten_wort(b.ort), set(_KOMP.findall(b.ort.lower())), set(nb._HOEHE.findall(b.ort)))


def _beschreibungen(g, d, neu):
    """→ {Satz: (Untersuchung, dazugehörige Aussagen, Hauswortlaut für neu, ist Hauswortlaut)}; d = Diagnose mit altem Grad."""
    out = {}
    for titel_nr, titel in g.teile:
        for b in [x for x in g.befund if x.teil == titel_nr]:
            if _VERNEINT.match(b.satz):
                continue
            k = (b.zeile, b.sa)
            if k not in out:
                haus, x = _hauswortlaut(d, neu, b.satz, titel) if _stelle_gleich(d.ort, b.ort, "", titel) else (False, "")
                if haus:
                    out[k] = (titel, [b], x, True)
                    continue
            elif out[k][3]:
                continue
            if b.stufe and _gehoert(d, b, titel):
                out.setdefault(k, (titel, [], "", False))[1].append(b)
    return out


def _andere(g, n, d, b, titel):
    """Passt die Beschreibung auch zu einer anderen Diagnose im Ergebnis?"""
    return any(x is not n and (x.zeile, x.sa, x.a) != (n.zeile, n.sa, n.a) and (x.dx or _ARTHROSE.search(x.text)) and not (x.dx and x.dx & n.dx and not _stelle_gleich(x.ort, b.ort, "", titel))
               and _gehoert(x, b, titel) for x in g.ergebnis)


def _klammer(alt, neu):
    """Steht ein Kellgren-Grad dabei, folgt er dem Gradwort (gering 2, mäßig 3, hochgradig 4). → neuer Abschnittstext | None"""
    va = br._KL_KI.search(alt.satz, alt.a, alt.e)
    g, t = _kl_grad(neu.text), neu.satz[neu.a:neu.e]
    if not va or not g:
        return None
    ist = lambda m: br._KL_WERT.get((m.group(1) or m.group(2) or "").lower(), "")   # noqa: E731
    vn = br._KL_KI.search(neu.satz, neu.a, neu.e)
    if vn is None:                                       # mit überdiktiert
        kern = t.rstrip(" .,;")
        return f"{kern} {br.kl_klammer(g)}{t[len(kern):]}" if "(" in va.group(0) else None
    if ist(vn) != ist(va) or ist(vn) == str(g):
        return None
    x = re.sub(r"(Grad\s+)" + br._KL_G_KI + r"(?=\s+nach)", lambda m: m.group(1) + str(g), vn.group(0), count=1, flags=re.I)
    return t[:vn.start() - neu.a] + x + t[vn.end() - neu.a:]


def mitziehen(m, l, alt_zeilen):
    """l = Lage nach dem Diktat, alt_zeilen = davor. Ändert l. → (Verschiebungen [(Zeichen, Länge alt, Länge neu)] im Text vor dem
    Mitziehen, [(alter Satz, neuer Satz)] im Befund, [erledigt?] je geänderter Diagnose)"""
    va, vn = _gruppen(m, alt_zeilen, l.nur_dexa), _gruppen(m, l.zeilen, l.nur_dexa)
    edits, saetze, erledigt = {}, [], []
    if len(va) != len(vn) or [g.teile for g in va] != [g.teile for g in vn]:
        return [], [], []
    for ga, gn in zip(va, vn):
        for d, n in _paare(ga.ergebnis, gn.ergebnis, ""):
            x = _klammer(d, n)
            if x is not None:
                edits[(n.zeile, n.sa + n.a, n.sa + n.e)] = (x, None)
            b = _beschreibungen(gn, d, n) if d.stufe else {}
            stufen = [{y.stufe for y in v[1]} for v in b.values() if not v[3]]
            if b and len(stufen) == len(b) and all(s == {n.stufe} for s in stufen):
                erledigt.append(True)                    # passt schon
                continue
            erledigt.append(False)
            if len(b) != 1 or n.spanne or d.spanne:
                continue
            (z, sa), (titel, aus, haus, ist_haus) = next(iter(b.items()))
            satz, se = aus[0].satz, aus[0].se
            if m.gesperrt(l, z, sa, se) or any(_andere(gn, n, d, y, titel) for y in aus) or any(k[0] == z and k[1] < se and sa < k[2] for k in edits):
                continue
            if haus:
                neu = haus
            elif any(y.spanne or y.stufe != d.stufe for y in aus) or _FERTIG.search(satz):
                continue
            elif d.stufe == n.stufe:
                erledigt[-1] = True
                continue
            else:
                neu = satz
                for y in sorted(aus, key=lambda q: -q.grad[0]):
                    a, e = y.grad
                    neu = neu[:a] + nb.grad_form(n.stufe, satz[a:e]) + neu[e:]
                kl = br._KL_KI.search(neu)
                if kl and _kl_grad(n.text):
                    neu = neu[:kl.start()] + re.sub(r"(Grad\s+)" + br._KL_G_KI + r"(?=\s+nach)", lambda q: q.group(1) + str(_kl_grad(n.text)),
                                                    kl.group(0), count=1, flags=re.I) + neu[kl.end():]
            erledigt[-1] = True
            if neu != satz:
                edits[(z, sa, se)] = (neu, satz)
                saetze.append((satz, neu))
    schub = []
    for (z, a, e), (neu, satz) in sorted(edits.items(), reverse=True):
        schub.append((m._zeichen(l.zeilen, z, a), e - a, len(neu)))
        voll = l.zeilen[z]
        l.zeilen[z] = voll[:a] + neu + voll[e:]
        if satz is None:
            s = next((l.zeilen[z][x:y] for x, y in m._saetze(l.zeilen[z], m._punkt_vorn(l.zeilen[z])) if x <= a < y), neu)
            l.diktiert.append(s.strip())
            alt_s = next((voll[x:y] for x, y in m._saetze(voll, m._punkt_vorn(voll)) if x <= a < y), "")
            l.rot = [r for r in l.rot if not (alt_s and alt_s.strip() in r and "Grad in der Klammer" in r)]
        else:
            l.folge.append(neu)
    # Verschiebungen gelten für den Text davor: von hinten gesammelt, die Stellen davor sind noch unverändert
    return schub, saetze, erledigt


def schieben(schub, pos):
    """Cursor im Text vor dem Mitziehen → im Text danach (im geänderten Satz: an dessen Ende)."""
    p = pos
    for a, alt, neu in schub:
        if pos >= a + alt:
            p += neu - alt
        elif pos > a:
            p = p - pos + a + min(pos - a, neu)
    return p


# ───────────────────────────── Hinweise (nichts ändern) ─────────────────────────────
def hinweise(m, alt_text, neu_text, nur_dexa=False):
    """Grad nur im Ergebnis oder nur im Befund geändert, das Gegenstück steht noch mit dem alten Grad da → Hinweiszeilen."""
    if alt_text == neu_text:
        return []
    va, vn = _gruppen(m, alt_text.split("\n"), nur_dexa), _gruppen(m, neu_text.split("\n"), nur_dexa)
    if len(va) != len(vn):
        return []
    out = []
    for ga, gn in zip(va, vn):
        geaendert = _paare(ga.ergebnis, gn.ergebnis, "")
        for d, n in geaendert:
            for _t, aus, _h, haus in (_beschreibungen(gn, d, n) if d.stufe != n.stufe else {}).values():
                if haus or any(y.stufe != n.stufe for y in aus):
                    out.append(HINWEIS_E.format(aus[0].satz.strip()))
                    break
        neu_e = {(n.zeile, n.sa, n.a) for _d, n in geaendert}
        for d, n in _befund_paare(ga.befund, gn.befund):
            titel = dict(gn.teile).get(n.teil, "")
            for x in gn.ergebnis:
                if (x.zeile, x.sa, x.a) not in neu_e and x.stufe == d.stufe and x.stufe != n.stufe and _gehoert(x, n, titel):
                    out.append(HINWEIS_B.format(x.satz.strip()))
                    break
    return list(dict.fromkeys(out))


def _befund_paare(alt, neu):
    """Aussagen im Befund, an denen sich nur der Grad geändert hat."""
    ka, kn = ([(x.teil, _neutral(x.satz), x.a > 0) for x in v] for v in (alt, neu))
    for art, i, j, k, n in difflib.SequenceMatcher(None, ka, kn, autojunk=False).get_opcodes():
        if art == "equal":
            for x, y in zip(alt[i:j], neu[k:n]):
                if x.stufe and y.stufe and x.stufe != y.stufe:
                    yield x, y


@functools.lru_cache(maxsize=8)
def _von_hand(alt, neu, nur_dexa):
    import nachdiktat as m  # noqa: PLC0415
    return tuple(hinweise(m, alt, neu, nur_dexa))


def von_hand(info, feld):
    """Feld von Hand geändert (info = Stand.nachdiktat): Hinweise zum jetzigen Text, None = hier nicht zuständig."""
    if not (info or {}).get("grad") or info.get("neu"):
        return None
    return list(_von_hand(info["alt"], nb.ohne_pruefzeilen(feld), bool(info.get("nur_dexa"))))
