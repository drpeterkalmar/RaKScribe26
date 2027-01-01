"""Einfügen an der Cursorstelle eines bestehenden Befunds (kaiscribe-nachdiktat-cursor-n1, Georg Riegler 01.01.2027 „Wenn ich mit dem
cursor in den text gehe und diktiere steht das ergebnis irgendwo“). Reine Textregeln, keine Zuordnung nach Inhalt: das Diktat kommt
genau dorthin, wo der Cursor steht, kein Zeichen woanders ändert sich. Angepasst werden nur die Ränder des Eingefügten (Leerzeichen,
Satzpunkt, Groß/klein). Gerechnet wird das in nachdiktat.py (Nachdiktat.am_cursor).
Test: tests/offline/test_nachdiktat_cursor.py"""
from __future__ import annotations

import re

# führen eine Angabe fort („mit Erguss“, „und Osteophyten“): nie ein eigener Satz
_WEITER = set("mit ohne und oder sowie bis von vom zur zum samt inklusive".split())
_ORT = set("im in am an auf bei beim links rechts beidseits bds medial lateral ventral dorsal proximal distal kranial kaudal zentral peripher".split())
_KLEIN = _WEITER | _ORT | set(
    "ca etwa nicht kein keine keinen keiner noch auch nur sehr eher teils teilweise insgesamt derzeit aktuell hier dort die der das den dem "
    "ein eine einen einer nach vor über unter zwischen neben für als wie durch betont führend beginnend beidseitig".split())
_ADJ = re.compile(r"^[a-zäöüß]{2,}(?:ig|isch|lich|iert|ös|los|bar|ial|eral|tral|imal|istal|orsal|audal|ranial)(?:e|er|es|en|em)?$")
_WORT = re.compile(r"[A-Za-zÄÖÜäöüß]+")
_ENDE = ".!?"


def wortschatz(templates):
    """(klein geschriebene, mitten im Satz groß geschriebene) Wörter der Vorlagen – was „Mäßige“ von „Meniskus“ unterscheidet."""
    klein, gross = set(), set()
    for t in (templates or {}).values():
        for x in (t.values() if isinstance(t, dict) else [t]):
            if not isinstance(x, str):
                continue
            klein.update(re.findall(r"(?<![\wäöüß-])[a-zäöüß]{3,}(?![\wäöüß-])", x))
            gross.update(w.lower() for w in re.findall(r"(?<=[a-zäöüß,] )[A-ZÄÖÜ][a-zäöüß]{2,}", x))
    return klein - gross, gross


def ist_klein(w, schatz=(frozenset(), frozenset())):
    """Schreibt man dieses Wort mitten im Satz klein? Im Zweifel (unbekanntes Hauptwort) nein."""
    if not w or len(w) > 1 and w[1].isupper():
        return False
    k = w.lower()
    return k in _KLEIN or k not in schatz[1] and (k in schatz[0] or bool(_ADJ.match(k)))


def _anfang(t, gross, schatz):
    m = _WORT.match(t)
    if not m:
        return t
    if gross:
        return t[:1].upper() + t[1:]
    return t[:1].lower() + t[1:] if t[:1].isupper() and ist_klein(m.group(0), schatz) and t[m.end():m.end() + 1] != "-" else t


def bruchstueck(t, aussage, schatz):
    """Teil eines Satzes („medial“, „mit Synovitis“, „5 mm“) statt einer eigenen Aussage („Kleine Bakerzyste“)?"""
    w = t.rstrip(" .,;").split()
    if not w or re.search(r"[.!?]\s+\S", t):
        return False
    k = w[0].lower().rstrip(",.")
    if k in _WEITER:
        return True
    if aussage(t):
        return False
    return len(w) == 1 or len(w) <= 5 and (w[0][:1].isdigit() or k in _ORT
                                           or ist_klein(w[0], schatz) and not any(x[:1].isupper() for x in w[1:]))


def _im_wort(z, c):
    """Steht c mitten in einem Wort, Bindestrich-Wort oder einer Zahl („4|,5“)?"""
    v, n, vv, nn = z[c - 1:c], z[c:c + 1], z[c - 2:c - 1] if c > 1 else "", z[c + 1:c + 2]
    b = lambda x: bool(re.match(r"\w", x))   # noqa: E731
    return (b(v) and (b(n) or n in ("-", "/") and b(nn)) or v in ("-", "/") and b(vv) and b(n)
            or v.isdigit() and n in (".", ",") and nn.isdigit() or v in (".", ",") and vv.isdigit() and n.isdigit())


def _fuge(vor, t, nach):
    """vor + t + nach mit genau den nötigen Leerzeichen; vorhandene bleiben. → (Zeile, Ende von t)"""
    if vor and not vor[-1].isspace() and t[:1] not in ".,;:!?)":
        vor += " "
    x = vor + t
    if nach and not nach[0].isspace() and nach[0] not in ".,;:!?)":
        nach = " " + nach
    return x + nach, len(x)


def _schluss(x):
    """Ein eigener Satz endet mit genau einem Satzzeichen."""
    return x if x[-1:] in ".!?:" else x.rstrip(" ,;") + "."


def einsetzen(z, c, roh, ab, saetze, aussage, schatz, titel=False):
    """Diktat roh an Zeichen c der Zeile z (Inhalt ab Zeichen ab, saetze = [(a, e)] darin).
    → (neue Zeile, Cursor dahinter, was eingesetzt wurde)"""
    t = " ".join((roh or "").split()).strip()
    c = max(ab, min(c, len(z)))
    while ab < c < len(z) and _im_wort(z, c):
        c += 1
    ohne = t.rstrip(" .,;")
    frag = bruchstueck(t, aussage, schatz)

    def mitten(c):
        x = _anfang(ohne, not z[ab:c].strip(), schatz)
        return (*_fuge(z[:c], x, z[c:]), x)

    def eigener(c):
        x = _schluss(_anfang(t, True, schatz))
        return (*_fuge(z[:c], x, z[c:]), x)

    def davor(c):                                       # vor das erste Wort eines Satzes („Deutliche | mäßige …“)
        x = _anfang(ohne, True, schatz)
        return (*_fuge(z[:c], x, _anfang(z[c:], False, schatz)), x)

    if titel:
        return mitten(c)
    if not z[ab:].strip():
        return eigener(len(z) if z.strip() else c)
    a, e = next(((a, e) for a, e in saetze if a <= c <= e), (None, None))
    if a is None:                                       # Leerraum hinter einem Satz gehört zu ihm
        vorher = [(x, y) for x, y in saetze if y <= c]
        if not vorher:
            return davor(c) if frag else eigener(c)
        (a, e), c = vorher[-1], vorher[-1][1]
    if c == a:
        return davor(c) if frag else eigener(c)
    punkt = z[e - 1:e] in _ENDE
    if punkt and (c == e or not z[c:e - 1].strip()):    # unmittelbar vor bzw. hinter dem Satzpunkt
        return mitten(min(c, e - 1)) if frag else eigener(e)
    if c == e and not frag:                             # Zeile der Schreibkraft ohne Satzpunkt
        v = z[:c].rstrip()
        if v[-1:] in ":,;–-":
            x = _schluss(_anfang(t, False, schatz))
            return (*_fuge(z[:c], x, z[c:]), x)
        x = _schluss(_anfang(t, True, schatz))
        return (*_fuge(v + ".", x, z[c:]), x)
    return mitten(c)


def stelle(gesehen, pos, ziel):
    """Dieselbe Stelle in ziel, das sich davor nur in Leerzeichen/Leerzeilen von gesehen unterscheiden darf → Zeichen oder None."""
    pos = max(0, min(len(gesehen), int(pos or 0)))
    if ziel[:pos] == gesehen[:pos]:
        return pos
    v = re.sub(r"\s+", "", gesehen[:pos])
    n = i = 0
    while n < len(v) and i < len(ziel):
        if not ziel[i].isspace():
            if ziel[i] != v[n]:
                return None
            n += 1
        i += 1
    if n < len(v):
        return None
    luft = pos - len(gesehen[:pos].rstrip())
    while luft and i < len(ziel) and ziel[i].isspace():
        i, luft = i + 1, luft - 1
    return i


def mitnehmen(alt, neu, pos):
    """Cursor nach einer Änderung an anderer Stelle (alt → neu): bleibt an seinen Wörtern, in der Änderung selbst dahinter."""
    a = h = 0
    kurz = min(len(alt), len(neu))
    while a < kurz and alt[a] == neu[a]:
        a += 1
    while h < kurz - a and alt[-1 - h] == neu[-1 - h]:
        h += 1
    if pos <= a:
        return pos
    return pos + len(neu) - len(alt) if pos >= len(alt) - h else len(neu) - h
