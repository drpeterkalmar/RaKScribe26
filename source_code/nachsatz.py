"""Nachdiktieren mit gesetztem Cursor (kaiscribe-zusatzdiktat-n1, Georg Riegler 31.12.2026: „Wenn ich was vom Karpalkanal sage gehört
dass dort hin und alles andere vom text bleibt unberührt“). Nur Übung (Schalter nur_befund_regeln.json → cursor_nachsatz).

Ereignis {"art": "cursor", "text", "pos", "gesehen"}: gesehen = der ganze Befundtext, in dem der Cursor stand. Gerechnet wird NUR an
diesem Text (kein Gerüst, keine KI, kein Schritt über fremde Absätze):
  1. nennt der Satz einen Ort (Karpalkanal, Oberarm, „im Innenmeniskus“ …), kommt er in den Absatz dieses Ortes;
  2. sonst genau an die Cursorstelle (ganze Sätze nie mitten in einen fremden Satz);
  3. nennt er eine andere Untersuchung des Falls oder ist er ein Befehl, gilt der gewohnte Weg auf diesem Text.
Alles andere bleibt Zeichen für Zeichen. Ausnahmen: ein Vorlagensatz derselben Untersuchung, dem der neue Satz direkt widerspricht, fällt
weg (gekürzt/„Ansonsten …“ nur im Zielabsatz), und der zugehörige Ergebnispunkt kommt dazu. Abgebrochene Wörter („Bei.“) werden nie geschrieben.
Test: tests/offline/test_nachsatz.py (Vergleich vorher/nachher)."""
from __future__ import annotations

import re

import befund_regeln as br
import cas_vorlagen as cv
import nachdiktat as nd
import normalgeruest as ng
import nur_befund as nb
import selbstkorrektur as skor
import steuersatz as stz
import widerspruchssperre as ws

try:                                   # ältere Fassungen/EXE ohne Nervenkarte: nur der allgemeine Weg
    import nerven_karte as nk
    import nerven_ort as no
    import nervensono as ns
except ImportError:                    # pragma: no cover
    nk = no = ns = None

_K = re.I
_KLEIN = set("links rechts beidseits bds beidseitig medial lateral medialer lateraler ventral dorsal proximal distal kranial kaudal zentral peripher "
             "mit ohne und oder sowie bis im in am an auf bei beim von vom zum zur ca etwa gering geringe geringer geringes geringgradig geringgradige "
             "geringgradiger mäßig mäßige mäßiger mäßiggradig mäßiggradige mäßiggradiger mittelgradig mittelgradige hochgradig hochgradige hochgradiger "
             "deutlich deutliche deutlicher leicht leichte leichter diskret diskrete diskreter nicht kein keine".split())
_ORT_VOR = r"(?:im|am|ins|in\s+der|in\s+den|an\s+der|an\s+den|beim|bei\s+der|auf\s+höhe\s+(?:des|der)|in\s+höhe\s+(?:des|der)|im\s+bereich\s+(?:des|der))"
_ORT_WORT = re.compile(r"(?<![\wäöüß])(?i:" + _ORT_VOR + r")\s+(?:[a-zäöüß]+(?:en|em|er)\s+){0,2}(?P<w>[A-ZÄÖÜ][\wäöüß-]{3,})")
_KEIN_ORT = re.compile(r"^(?:befund|ergebnis|bereich|höhe|verlauf|rahmen|vergleich|vorunter|vorbefund|vorbild|seite|grad|sinne|punkt|satz|text|titel|absatz|normbereich|liegen|stehen|"
                       r"ausmaß|querdurchmesser|durchmesser|längs|quer|ultraschall|röntgen|untersuch|anschluss|übrigen|gesamt|zustand)", _K)
_DAZU = re.compile(r"^(?P<ort>(?:beim|bei|im|am|in|an)\s+[^.,:;]{3,40}?)[,:]?\s+(?:bitte\s+)?ergänzen?\s+(?:bitte\s+)?(?P<x>.+)$", _K)
_PUNKTREST = re.compile(r"(?m)(?<=[.!?:])[ \t]+[.,;](?=\s|$)|^[ \t]*[.,;][ \t]+(?=\S)|^[ \t]*(?:\d+\.[ \t]+)?[.,;][ \t]*(?:\n|$)")
RUECK = "rueckgaengig"


def _ck(w):
    return re.sub(r"c(?!h)", "k", w).replace("C", "K") if not w.startswith("Ch") else w


# ───────────────────────────── Stelle ─────────────────────────────
def _zs(text, pos):
    pos = max(0, min(len(text), int(pos or 0)))
    return text.count("\n", 0, pos), pos - (text.rfind("\n", 0, pos) + 1)


def _pos(zeilen, i, c):
    return sum(len(z) + 1 for z in zeilen[:i]) + c


def _teil(l, i):
    """(Untersuchung, Art) der Zeile i: t(itel) | b(efund) | e(rgebnis) | r(est)."""
    teile = l.teile()
    for k, t in enumerate(teile):
        ab = t.kopf if t.kopf >= 0 else 0
        bis = teile[k + 1].kopf if k + 1 < len(teile) else len(l.zeilen)
        if ab <= i < bis:
            if i == t.kopf:
                return k, "t"
            if t.label >= 0 and i >= t.label:
                return k, "r" if i in t.rest else "e"
            return k, "b"
    return (0 if teile else -1), "b"


class Lauf:
    def __init__(self, text, pos, templates, geruest, kuerzel):
        if pos is not None:                  # Punktrest nach dem Löschen weg, der Cursor bleibt an seiner Stelle
            pos = max(0, min(len(text), int(pos or 0)))
            m = _PUNKTREST.search(text)
            while m:
                text = text[:m.start()] + text[m.end():]
                pos = pos - (m.end() - m.start()) if pos >= m.end() else min(pos, m.start())
                m = _PUNKTREST.search(text)
        self.stapel = [nd.Lage(text)]
        self.i, self.c = _zs(text, pos) if pos is not None else (None, 0)     # None = kein Cursor (nur Nervenbefund, s. ohne_cursor)
        self.h = nd.Helfer(templates, {"intern": geruest or ""}, kuerzel)
        self.orte = [(self.i, self.c)]       # Cursor je Stand (Rückgängig stellt auch ihn zurück)
        self.meldungen, self.hinweise, self.nicht = [], [], []
        self.nr = None                       # Station des vorigen Satzes (Nerven)
        self.folge_zeile = None              # Zielabsatz des vorigen Satzes („Im Karpalkanal Narbe. Nerv verdickt.“)

    @property
    def l(self):
        return self.stapel[-1]

    def neu(self):
        self.stapel.append(self.l.kopie())
        self.orte.append((self.i, self.c))
        return self.l

    def rueckgaengig(self):
        if len(self.stapel) < 2:                       # nichts mehr da: der gewohnte Weg meldet es
            return False
        self.stapel.pop()
        self.orte.pop()
        self.i, self.c = self.orte[-1]
        self.meldungen.append("✓ Rückgängig")
        return True

    # ── Ort ──
    def _nerv(self, k):
        if no is None or k < 0:
            return None
        n = ns.nerv_finden(self.l.teile()[k].titel)
        return n.id if n is not None and n.id in nk.KARTE else None

    def _nerv_zeile(self, k, nr):
        """Zeile des Absatzes nr der Nervenvorlage: über die Wörter der Vorlage, von Hand Geändertes stört nicht."""
        nerv, t = self._nerv(k), self.l.teile()[k]
        g = self.h.geruest(t.titel).split("\n")
        gt = nd.lesen(g)
        vor = [g[i] for i in gt[0].befund] if gt else []
        j = nr - (1 if nerv == "plexus_cervicalis" else 0)
        if not 0 <= j < len(vor):
            return None
        w = lambda z: {x.lower()[:9] for x in re.findall(r"[A-Za-zÄÖÜäöüß]{5,}", z)}   # noqa: E731
        ziel = w(vor[j])
        wert = [(len(w(self.l.zeilen[i]) & ziel) / (len(ziel) or 1), -abs(p - j), i) for p, i in enumerate(t.befund)]
        best = max(wert, default=(0, 0, None))
        return best[2] if best[0] >= .3 else None

    def ort(self, s, k):
        """Zeile des Absatzes, den der Satz nennt, oder None. → (Zeile, Nervenstation)"""
        nerv, self.ziel_c = self._nerv(k), None
        if nerv:
            nr, grund = nk.station(s, nerv)
            if grund in ("ort", "muskel"):
                z = self._nerv_zeile(k, nr)
                if z is not None:
                    return z, nr
                if grund == "ort":
                    return None, None
            if self.i is None:
                nr = nk.station(s, nerv, self.nr)[0]
                return self._nerv_zeile(k, nr), nr
        m = re.match(r"\s*(?P<w>[A-ZÄÖÜ][\wäöüß-]{3,})\s*:\s+\S", s)
        for w in ([m.group("w")] if m else []) + [x.group("w") for x in _ORT_WORT.finditer(s)]:
            if _KEIN_ORT.match(w):
                continue
            t = self.l.teile()[k]
            da = [i for i in t.befund if any(nd._gleich(_ck(x), _ck(w), False) for x in nd._TOKEN.findall(self.l.zeilen[i]))]
            if len(da) != 1:
                if self.i in da:
                    return None, None          # der Cursor steht schon in einem Absatz mit diesem Ort
                continue
            i, z = da[0], self.l.zeilen[da[0]]
            sz = [(a, e) for a, e in nd._saetze(z, 0) if any(nd._gleich(_ck(x), _ck(w), False) for x in nd._TOKEN.findall(z[a:e]))]
            if self.i == i and (len(sz) != 1 or sz[0][0] <= self.c <= sz[0][1]):
                return None, None
            self.ziel_c = sz[0][1] if len(sz) == 1 else None      # einzeiliger Befund: hinter den Satz dieses Orts
            return i, None
        return None, None

    # ── Einfügen ──
    def _spannen(self, i):
        z = self.l.zeilen[i]
        return nd._saetze(z, nd._punkt_vorn(z, i in [t.label for t in self.l.teile()]))

    def kurz(self, s):
        """Einzelnes Wort/Wortgruppe mitten im Satz („links“, „mit 5 mm“) → genau an der Cursorstelle eingesetzt? """
        w = s.rstrip(" .").split()
        if not w or self.i >= len(self.l.zeilen):
            return False
        z = self.l.zeilen[self.i]
        klein = nb._falten(w[0]) in {nb._falten(x) for x in _KLEIN} or w[0][:1].isdigit()
        if not (len(w) <= 2 or klein and len(w) <= 5) or nb._falten(w[0]) != "mit" and (br.has_pathology(s) or sum(x[:1].isupper() for x in w[1:]) > 1):
            return False
        innen = next(((a, e) for a, e in self._spannen(self.i) if a <= self.c <= e), None)
        if _teil(self.l, self.i)[1] == "t":
            innen = (0, len(z))
        if innen is None or self.c == innen[0] or self.c == innen[1] and not klein:
            return False
        c, falt = self.c, nb._falten(" ".join(w))
        if falt in ("links", "rechts", "beidseits") and falt in (nb._falten((re.findall(r"[\wäöüß]+", z[:c]) or [""])[-1]), nb._falten((re.findall(r"[\wäöüß]+", z[c:]) or [""])[0])):
            self.meldungen.append(f"„{falt}“ steht schon da")
            return True
        l = self.neu()
        if c == innen[1] and z[c - 1:c] in ".!?":       # Cursor hinter dem Satzpunkt: davor („Fraktur links.“)
            c -= 1
        while 0 < c < len(z) and re.match(r"[\wäöüß]", z[c]) and re.match(r"[\wäöüß]", z[c - 1]):
            c += 1                                      # nie mitten in ein Wort
        t = " ".join(w)
        if klein:
            t = t[:1].lower() + t[1:]
        vor, nach = z[:c].rstrip(), z[c:].lstrip()
        x = (vor + " " if vor else "") + t
        l.zeilen[self.i] = x + ("" if not nach or nach[0] in ".,;:)!?" else " ") + nach
        self.c = len(x)
        self.meldungen.append(f"✓ Eingefügt: „{t}“")
        return True

    def _in_zeile(self, l, i, c, text):
        """Ganze Sätze an Stelle c der Zeile i – steht der Cursor in einem Satz, dahinter. → Ende des Eingefügten"""
        z = l.zeilen[i]
        for a, e in self._spannen(i):
            if a < c <= e:
                c = e
                break
        vor, nach = z[:c].rstrip(), z[c:].lstrip()
        if vor and vor[-1] not in ".!?:;,–-" and not nd._punkt_vorn(z) >= len(vor):
            vor += "."
        x = (vor + " " if vor else "") + text
        l.zeilen[i] = x + (" " + nach if nach else "")
        return len(x)

    def _punkt(self, l, k, satz):
        """Neuer Ergebnis-Punkt an der Cursorstelle (Cursor in der Ergebnis-Liste)."""
        t = l.teile()[k]
        p = [i for i in t.punkte if i != t.label]
        normal = len(t.punkte) == 1 and nd._ist_normal_ergebnis(l.zeilen[t.punkte[0]][nd._punkt_vorn(l.zeilen[t.punkte[0]], t.punkte[0] == t.label):])
        if self.i not in p or normal or len(p) != len(t.punkte):
            nd._punkt_dazu(l, k, satz)
            return
        if len(p) == 1 and not nd._NR.match(l.zeilen[p[0]]):
            l.zeilen[p[0]] = "1. " + l.zeilen[p[0]].lstrip()
            self.c += 3
        z = l.zeilen[self.i]
        i = self.i if self.c <= nd._punkt_vorn(z) else self.i + 1
        l.zeilen.insert(i, ("1. " if nd._NR.match(z) else "") + satz)
        nd._nummern(l, k)
        l.diktiert.append(satz)

    def _folgen(self, l, k, neu, ziel):
        """Vorlagensätze, denen neu direkt widerspricht: fallen weg; gekürzt bzw. „Ansonsten …“ nur in der Zielzeile."""
        t = l.teile()[k]
        kennt = ws.gruppe(t.titel)[1] is not None
        vorlage = {nb._norm_satz(x) for x in self.h.vorlage} | {nb._norm_satz(g[a:e]) for g in self.h.geruest(t.titel).split("\n") for a, e in nd._saetze(g, 0)}
        for i in reversed(t.befund):
            for a, e in reversed(nd._saetze(l.zeilen[i], nd._punkt_vorn(l.zeilen[i]))):
                s = l.zeilen[i][a:e]
                if s in l.diktiert or s in neu:
                    continue
                g = {nd._gegenteil(s, n) for n in neu}
                wird = "" if "ganz" in g else s
                for n in neu if kennt else ():
                    wird = nd._teil_ws(t.titel, n, wird, self.h.vorlage) if wird else ""
                if wird == s and "teil" not in g:
                    continue
                if wird == s or nb._norm_satz(s) not in vorlage or wird and i != ziel:
                    self.hinweise.append(f"„{s}“ passt nicht mehr zu „{neu[0]}“ – bitte prüfen")
                    continue
                nd._satz_setzen(l, i, a, e, wird)
                if wird:
                    l.folge.append(wird)

    def satz(self, s):
        """Ein Satz (kein Befehl) → eingearbeitet."""
        teile = self.l.teile()
        k, art = _teil(self.l, self.i) if self.i is not None else (0 if len(teile) == 1 else -1, "b")
        if k < 0:
            return False
        titel = teile[k].titel
        nur_e = nb.ergebnis_kopf(s)
        if nur_e:
            nd._punkt_dazu(self.neu(), k, nd._satz_form(nur_e))
            self.meldungen.append("✓ Eingefügt")
            return True
        zeile, nr = self.ort(s, k)
        if self.i is None and zeile is None:
            return False
        if zeile is None and self.folge_zeile is None and self.kurz(s):
            return True
        if zeile is None and self.folge_zeile is not None and art == "b":
            zeile = self.folge_zeile
        nerv, seite = self._nerv(k), br.wid_seite(titel) or ""
        text = nd._satz_form(s)
        b, e = [text], []
        l = self.neu()
        if art == "e" and zeile is None:                # Cursor im Ergebnis, kein Ort genannt: dort und nur dort
            self._punkt(l, k, text)
            self.meldungen.append("✓ Ins Ergebnis eingefügt")
            return True
        if nerv:
            z0 = l.zeilen[zeile] if zeile is not None and nr else ""
            zahl = max(n[0] for n in nk.KARTE[nerv])
            vers = 2 if nerv == "plexus_cervicalis" else 1
            leer = [f"§{x}" for x in range(zahl + 1)]
            if z0:
                leer[nr - (1 if vers == 2 else 0)] = z0
            aus = no.einordnen("\n\n".join(leer), nerv, [text], seite)
            abs_ = aus[0].split("\n\n") if aus else []
            e = list(aus[1]) + list(aus[2]) if aus else []
            if aus and z0 and len(abs_) == len(leer) and any(x != y for x, y in zip(abs_, leer)):
                if [x for x, y in zip(abs_, leer) if x != y and y != z0]:
                    return self._zurueck()
                l.zeilen[zeile] = next(x for x, y in zip(abs_, leer) if y == z0)
                b = list(aus[4])
                l.diktiert += b
                self.i, self.c = zeile, self._ende(l.zeilen[zeile], b)
                self.folge_zeile, self.nr = zeile, nr
                self._fertig(l, k, e)
                return True
            if aus and not aus[4]:                      # reine Diagnose: nur ins Ergebnis, außer der Cursor steht in der Beschreibung
                e = e or [text]
        else:
            _b, e = self.h.zerlegen(titel, s)
        for x in list(e):
            p = nd._steht_anders(l, k, x)
            if p:
                self.hinweise.append(f"Im Ergebnis steht „{p}“ – passt das noch zu „{x}“?")
                e.remove(x)
        if zeile is not None:
            nach = self.folge_zeile == zeile
            self.c = self._in_zeile(l, zeile, self.c if nach and self.i == zeile else self.ziel_c if self.ziel_c is not None else self._rest_ab(l.zeilen[zeile]), text)
            self.i = self.folge_zeile = zeile
        else:
            z = l.zeilen[self.i] if self.i < len(l.zeilen) else ""
            t = l.teile()[k]
            if art in ("t", "r") or z.strip().startswith(("#", "⚠")):
                nd._befund_dazu(l, k, [text], None)
                self.i = next(i for i in l.teile()[k].befund if text in l.zeilen[i])
                self.c = l.zeilen[self.i].find(text) + len(text)
            elif not z.strip():
                nahe = [i for i in t.befund if i < self.i]
                if self.i + 1 >= len(l.zeilen) or not nahe or l.zeilen[self.i + 1].strip().startswith("## Erg"):
                    ziel = nahe[-1] if nahe else None   # Leerzeile vor dem Ergebnis: eigene Zeile, Abstand bleibt
                    if ziel is not None:
                        l.zeilen.insert(ziel + 1, text)
                        self.i, self.c = ziel + 1, len(text)
                    else:
                        l.zeilen.insert(self.i, text)
                        self.c = len(text)
                else:
                    l.zeilen[self.i:self.i + 1] = ["", text, ""]
                    self.i, self.c = self.i + 1, len(text)
            else:
                self.c = self._in_zeile(l, self.i, self.c, text)
        l.diktiert.append(text)
        self._folgen_mit_cursor(l, k, [text], text)
        self._fertig(l, k, e)
        return True

    def _zurueck(self):
        self.stapel.pop()
        self.orte.pop()
        self.i, self.c = self.orte[-1] if self.orte else (self.i, self.c)
        return False

    @staticmethod
    def _ende(z, b):
        return max([z.find(x) + len(x) for x in b if x in z] or [len(z)])

    @staticmethod
    def _rest_ab(z):
        """Ende des Absatzes, aber vor einem „Ansonsten …“-Satz."""
        for a, _e in nd._saetze(z, 0):
            if a and ws._VORN_REST.match(z[a:]):
                return len(z[:a].rstrip())
        return len(z)

    def _folgen_mit_cursor(self, l, k, neu, text):
        zahl = len(l.zeilen)
        self._folgen(l, k, neu, self.i)
        if len(l.zeilen) != zahl or text not in l.zeilen[self.i]:
            self.i = min((i for i, z in enumerate(l.zeilen) if text in z), key=lambda i: abs(i - self.i), default=min(self.i, len(l.zeilen) - 1))
        z = l.zeilen[self.i]
        j = z.find(text)
        self.c = j + len(text) if j >= 0 else min(self.c, len(z))
        self.folge_zeile = self.i if self.folge_zeile is not None else None

    def _fertig(self, l, k, e):
        for x in e:
            if br.has_pathology(x) or nb._diagnosen(x):
                nd._punkt_dazu(l, k, nd._satz_form(x))
        self.hinweise += [r.lstrip("⚠ ") for r in l.rot]
        l.rot = []
        self.meldungen.append("✓ Eingefügt" + (" (am genannten Ort)" if self.folge_zeile is not None else " (am Cursor)"))

    def korrigieren(self, s):
        """„Korrigiere mäßiggradig“ / „Nein, links“ mit dem Cursor im gemeinten Satz (+ derselbe Satz im Ergebnis)."""
        r = skor.korrektur(s)
        if not r or self.i is None or stz.ort_korrektur(s):
            return False
        a, e = next(((a, e) for a, e in self._spannen(self.i) if a <= self.c <= e), (0, 0)) if self.i < len(self.l.zeilen) else (0, 0)
        alt = self.l.zeilen[self.i][a:e] if e else ""
        neu = skor._versuch(alt, r, False) if alt else None
        if not neu or neu == alt:
            return False
        k, art = _teil(self.l, self.i)
        l = self.neu()
        l.zeilen[self.i] = l.zeilen[self.i][:a] + neu + l.zeilen[self.i][e:]
        l.diktiert.append(neu)
        self._partner(l, k, art, alt, neu, r)
        self.c = a + len(neu)
        self.meldungen.append(f"✓ Korrigiert: „{neu}“")
        return True


    def _partner(self, l, k, art, alt, neu, r):
        """Korrektur im Befund zieht den Ergebnispunkt mit und umgekehrt – nur wenn genau einer in Frage kommt."""
        t = l.teile()[k]
        reihen = [(i, nd._punkt_vorn(l.zeilen[i], i == t.label)) for i in t.punkte] if art == "b" else [(i, 0) for i in t.befund]
        weg = {nd._stamm(w) for w in nd._TOKEN.findall(alt)} - {nd._stamm(w) for w in nd._TOKEN.findall(neu)}
        paar = [(i, x, y, z) for i, ab in reihen for x, y in nd._saetze(l.zeilen[i], ab) if (z := skor._versuch(l.zeilen[i][x:y], r, False))
                and z != l.zeilen[i][x:y]]
        for passt in (lambda q: nb._diagnosen(q) & nb._diagnosen(alt), lambda q: weg & {nd._stamm(w) for w in nd._TOKEN.findall(q)}):
            da = [p for p in paar if passt(l.zeilen[p[0]][p[1]:p[2]])]
            if len(da) == 1:
                i, x, y, z = da[0]
                l.zeilen[i] = l.zeilen[i][:x] + z + l.zeilen[i][y:]
                l.diktiert.append(z)
                return
            if da:
                self.hinweise.append(f"Korrigiert: „{neu}“ – {'Ergebnis' if art == 'b' else 'Befund'} bitte prüfen")
                return


# ───────────────────────────── Ereignisse ─────────────────────────────
def _befehl(s, titel):
    """Kein Befundsatz: Befehl, Korrektur, Angabe, reine Ansage → gewohnter Weg."""
    return bool(nb.befehl(s) is not None or skor.korrektur(s) or stz.befehlssatz(s) or stz.angabe(s) is not None
                or stz.neudiktat(s, titel) is not None or nd._geruest_befehl(s) or ng._nur_region(s)
                or stz.umschreiben([s], nb.befehl, False) != [s])


def _andere(l, k, s):
    """Nennt der Satz am Anfang eine andere Untersuchung dieses Falls?"""
    teile = l.teile()
    reg = cv.regionen(s.split(":", 1)[0] if ":" in s[:60] else cv.kopf(s))
    return bool(reg and k >= 0 and not reg & cv.regionen(teile[k].titel) and any(reg & cv.regionen(t.titel) for t in teile))


def _nur_rueck(ev):
    if (ev or {}).get("art") not in (None, "", "diktat"):
        return None
    x = nb.saetze(str(ev.get("text") or ""), teilen=False)
    b = nb.befehl(x[0]) if x else None
    return x[1:] if b is not None and b.art == RUECK else None


def ohne_cursor(basis):
    """Nur EIN Nervenbefund: dort hat jede Aussage ihren Absatz (nerven_karte), auch ohne Cursor bleibt der übrige Text unberührt."""
    t = nd.lesen(str(basis).split("\n"))
    n = ns.nerv_finden(t[0].titel) if ns is not None and len(t) == 1 else None
    return n is not None and n.id in nk.KARTE and ns._geruest_eingriff(t[0].titel) is None


def rechnen(ereignisse, templates, geruest="", kuerzel="", basis=""):
    """→ dict(basis, ereignisse, woertlich, lauf) oder None (kein Cursor-Ereignis). basis = neuer Text; ereignisse = was der gewohnte
    Weg darauf noch zu tun hat; woertlich = der Text gilt Zeichen für Zeichen."""
    evs = list(ereignisse or [])
    n = max((i for i, e in enumerate(evs) if (e or {}).get("art") == "cursor"), default=-1)
    if n < 0:                                          # ohne Cursor: von Hand geänderter Nervenbefund, sonst der gewohnte Weg
        if not (basis or "").strip() or not ohne_cursor(basis):
            return None
        n = next((i for i, e in enumerate(evs) if (e or {}).get("art") in (None, "", "diktat")), -1)
        if n < 0 or any((e or {}).get("art") not in (None, "", "diktat", "handsatz", "nd_neu") for e in evs):
            return None
        evs[n] = dict(evs[n], art="cursor", gesehen=basis, pos=None,
                      text=" ".join(nb._punktsatz(e.get("text")) for e in evs[n:] if (e or {}).get("art") in (None, "", "diktat") and str(e.get("text") or "").strip()))
        evs = [e for i, e in enumerate(evs) if i <= n or e.get("art") not in (None, "", "diktat")]
    ev, danach = evs[n], evs[n + 1:]
    if ohne_cursor(ev.get("gesehen") or ""):           # Nerven: auch die folgenden Diktate kennen ihren Absatz
        dazu = []
        while danach and danach[0].get("art") in (None, "", "diktat") and _nur_rueck(danach[0]) is None:
            dazu.append(nb._punktsatz(danach.pop(0).get("text")))
    else:
        dazu = []
    vorne = [e for e in evs[:n] if (e or {}).get("art") in ("nd_neu", "handsatz") or (e or {}).get("fest")]
    lauf = Lauf(str(ev.get("gesehen") or ""), ev.get("pos"), templates, geruest, kuerzel)
    rest = []
    titel = lambda o: sum(1 for t in lauf.l.teile() if cv.regionen(o) & cv.regionen(t.titel)) == 1   # noqa: E731
    for s in nb.saetze(str(ev.get("text") or ""), teilen=False) + [x for d in dazu for x in nb.saetze(d, teilen=False)]:
        if rest:                                       # danach gilt der Bezug des gewohnten Wegs („Kniegelenk: … Erguss.“)
            rest.append(s)
            continue
        if stz.fragment(s) and not (nb._falten(s.strip(" .")) in ("links", "rechts", "beidseits")):
            lauf.nicht.append({"text": s, "grund": "abgebrochen", "inhalt": ""})
            continue
        b = nb.befehl(s)
        if b is not None and b.art == RUECK and lauf.rueckgaengig():
            continue
        x = stz.ergaenzung(s, titel)
        m = _DAZU.match(s)
        if x:
            s = x
        elif m and not (cv.regionen(m.group("ort")) and _andere(lauf.l, _teil(lauf.l, lauf.i or 0)[0], m.group("ort"))):
            s = re.sub(r"^beim\b", "Im", m.group("ort"), flags=_K) + " " + m.group("x")     # „Beim Karpalkanal ergänze eine Zyste“
        if nb._falten(s.strip(" .")) in ("links", "rechts", "beidseits") and lauf.i is not None and lauf.kurz(s):
            continue
        if lauf.i is not None and _andere(lauf.l, _teil(lauf.l, lauf.i)[0], s):
            rest.append(s)
        elif _befehl(s, titel):
            if not lauf.korrigieren(s):
                rest.append(s)
        elif not lauf.satz(s):
            rest.append(s)
    while danach and not rest and len(lauf.stapel) > 1:
        r = _nur_rueck(danach[0])
        if r is None:
            break
        while len(lauf.stapel) > 1:                    # ein Diktat am Cursor = ein Schritt
            lauf.stapel.pop()
            lauf.orte.pop()
        lauf.i, lauf.c = _zs(lauf.l.text, ev.get("pos"))
        lauf.meldungen, lauf.hinweise, lauf.nicht = ["✓ Rückgängig"], [], []
        danach = ([dict(danach[0], text=" ".join(r))] if r else []) + danach[1:]
    dazu = ([{"art": "diktat", "text": " ".join(rest)}] if rest else []) + danach
    return {"basis": lauf.l.text, "ereignisse": vorne + dazu, "woertlich": not dazu, "lauf": lauf,
            "pos": _pos(lauf.l.zeilen, lauf.i, lauf.c) if lauf.i is not None else None}


def _anderer_ort(lauf, h):
    """„Normalsatz „A“ neben „B“ – bitte prüfen“, aber A und B liegen an verschiedenen Stationen des Nervs: kein Widerspruch."""
    m = re.match(r"^Normalsatz „(.+?)“ neben „(.+)“ – bitte prüfen$", h)
    n = lauf._nerv(0) if m and len(lauf.l.teile()) == 1 else None
    a, b = (nk.station(m.group(1), n), nk.station(m.group(2), n)) if n else ((None, ""), (None, ""))
    return a[1] == b[1] == "ort" and a[0] != b[0]


def abschliessen(st, e):
    """Stand des gewohnten Wegs um das am Cursor Eingearbeitete ergänzen."""
    lauf = e["lauf"]
    if e["woertlich"]:
        st.text = st.intern = e["basis"]
        st.diktiert, st.gekoppelt, st.rot, st.grau, st.standard = [], [], [], [], []
        nd._marken(st, lauf.l)
        st.prompts = []
    st.meldungen = lauf.meldungen + list(st.meldungen or [])
    st.hinweise = [h for h in dict.fromkeys(list(st.hinweise or []) + lauf.hinweise) if not _anderer_ort(lauf, h)]
    st.klaeren = list(dict.fromkeys(list(st.klaeren or []) + [h for h in lauf.hinweise if not _anderer_ort(lauf, h)]))   # Schreibraum: gelb
    st.nicht = lauf.nicht + list(st.nicht or [])
    return st
