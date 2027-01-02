"""Bestätigte Wahl „bleibt / fällt weg“ je Diagnose (kaiscribe-wortlaut-antippen-n1, Georg Riegler 25.12.2026).

Georg (Übung, Reiter „Wortlautliste“): „Ich möchte beispielsweise fällt weg ändern.“ – Grundsatz 20.12.: „Keep it as simple as
possible. Nur klicks und diktieren“. In der Liste tippt er einen Normalsatz an (bleibt ↔ fällt weg) bzw. diktiert einen
Beschreibungs-/Ergebnissatz neu. tools/wortlaut/training_regeln.py schreibt das je bestätigter Zeile als „regel“ nach
georg_wortlaute.json; hier wird sie angewendet – in der Übungsliste (sofort, auf den angezeigten Text) und in der Kette von
Ordi und Übung (nur_befund._rendern_kern, direkt VOR dem Schlussschritt Normalsatz-Abgleich), also EIN Code für beide.

regel = {"untersuchung": Titel ohne Seite, "kern": [Diagnose-Wörter ohne Grad/Seite/Höhe/Zahl], "bleibt": [Normalsatz …],
         "weg": [Normalsatz …], "saetze": [{"teil": "B"|"E"|"N", "alt": Satz der Kette, "neu": Satz des Arztes}],
         "trotzdem": [Normalsatz …], "satz": Diagnosesatz der Zeile}
saetze (kaiscribe-wortlaut-frei-n1, Georg 26.12.2026 „wenn ich jede Zeile ändern könnte“): alt leer = „+ Satz“, neu leer = Satz fällt
weg, teil N = eigener Satz statt des Vorlagensatzes alt. trotzdem = Wahl gegen den Vorschlag der Automatik („trotzdem behalten“/
„trotzdem weg“, Georg 26.12.2026 09:15 „Falls es einmal nicht stimmt muss ich es ändern können“).

Sicherheit:
- gleiche Untersuchung UND diktierte, nicht verneinte Diagnose; Grad und Seite sind egal (nur für bleibt/weg).
- „bleibt“ nur für Sätze der Vorlage dieser Untersuchung. Eine ANDERE Diagnose im selben Befund, die dem Satz widerspricht,
  gewinnt immer (Regel normalsatz-endgueltig, Georg 20.12.2026) – auch über „trotzdem“ und über eigene Sätze statt der Vorlage.
- Ohne „trotzdem“ entscheidet danach der Normalsatz-Abgleich (harter Widerspruch, z. B. „Gelenkspalt normal weit“ neben Coxarthrose
  → Satz fällt). Mit „trotzdem“ gilt die Wahl des Arztes gegen SEINE eigene Diagnose der Zeile: der Satz bleibt stehen.
- „weg“ nimmt einen selbst diktierten Satz nur mit „trotzdem“ heraus (er hat genau das in der Zeile so entschieden).
- „+ Satz“ und „Satz fällt weg“ gelten nur, wenn heute derselbe Diagnosesatz diktiert ist (gleicher Grad, Seite von heute); der
  letzte Ergebnispunkt fällt nie.
- „saetze“: nur wenn genau der ersetzte Satz wieder dasteht (gleicher Grad); Seite kommt aus dem heutigen Satz, Grad/Zahl/neue
  Befunde müssen im heutigen Diktat stehen – sonst bleibt der Satz der Kette.
- Harnblase: der Füllungszustand allein („mäßiggradig gefüllt“) macht aus „glatt begrenzt, endoluminal unauffällig“ den Satz
  „Soweit beurteilbar glatt begrenzt und endoluminal unauffällig.“ (Georg 27.12.2026 08:02 „3. Passt.“).
- nur Kürzel aus nur_befund_regeln.json → wortlaut_antippen.kuerzel (rg; kp aus).
Tests: tests/offline/test_wortlaut_antippen.py, tests/offline/test_wortlaut_frei.py
"""
from __future__ import annotations

import re

import befund_regeln as br
import normalgeruest as ng
import satz_bibliothek as sb

_SEITE = re.compile(r"(?<![\wäöüß])(?:rechts|links|beidseits|beiderseits|beidseitig\w*|bds\.?|re\.|li\.|rechte[nrms]?|linke[nrms]?|"
                    r"beide[nrms]?|rechtsseitig\w*|linksseitig\w*)(?![\wäöüß])", re.I)
_SEITE_VORN = re.compile(r"(?<![\wäöüß])(?:rechts|links)-?(?=konvex|betont|lateral|gerichtet)", re.I)
_RL = re.compile(r"(?<![\wäöüß])(rechts|links|rechte|linke|rechten|linken|rechter|linker|rechtes|linkes)(?=konvex|betont|seitig|[^\wäöüß]|$)",
                 re.I)
_FUELL = {"der", "die", "das", "des", "dem", "den", "ein", "eine", "einer", "eines", "einem", "einen", "und", "sowie", "oder", "mit",
          "ohne", "bei", "im", "in", "am", "an", "auf", "von", "vom", "zur", "zum", "nach", "um", "ist", "sind", "zeigt", "sich", "wie",
          "bild", "art", "hoehe", "bereich", "befund"}
_VERNEINT = re.compile(r"(?<![\wäöüß])(?:kein\w*|ohne|nicht|frei\s+von|ausschluss)(?![\wäöüß])", re.I)
_ANDERS = re.compile(r"(?<![\wäöüß])(?:zustand\s+nach|status\s+post|z\.\s?n\.|st\.\s?p\.|verdacht|fraglich\w*|v\.\s?a\.)", re.I)
_STATUS = re.compile(r"(?<![\wäöüß])(?:zustand\s+nach|status\s+post|z\.\s?n\.|st\.\s?p\.)", re.I)
_TEP = re.compile(r"(?<![\wäöüß])(h|hüft|k|knie)(?:gelenks?)?[-\s]?(?:tep|totalendoprothesen?|endoprothesen?)(?![\wäöüß])", re.I)
_FUELLUNG = sb.HARNBLASE_GEFUELLT
_EINSCHR = re.compile(r"^(?:ansonsten|im\s+übrigen|sonst|übrige[nrs]?)\s+", re.I)
_KOPF = re.compile(r"^\s*[A-ZÄÖÜ][\wäöüß-]{1,30}:\s+")


def an(kuerzel):
    return ng.wortlaut_an(kuerzel)


def norm(s):
    return " ".join(ng._NUM.sub("", s or "").split()).strip().rstrip(".").lower()


def _ohne_kl(s):
    return re.sub(r"\s*\(Arthrose Grad [^)]*\)", "", s or "")


def titel_schluessel(titel):
    """Titel ohne Seite („Hüftgelenk rechts in 2 Ebenen“ = „Hüftgelenk links in 2 Ebenen“)."""
    return br.vorlage_normalisieren(_SEITE.sub(" ", titel or ""))


# ───────────────────────────── Diagnose-Kern ─────────────────────────────
def _stamm(w):
    w = w.replace("gelenks", "gelenk")
    return re.sub(r"(?:en|er|es|em|e|n|s)$", "", w) if len(w) > 6 else w


def kern_woerter(satz):
    """Inhaltswörter ohne Grad, Seite, Höhe, Strahl, Zahl (normalisiert, ohne Beugung)."""
    t = _TEP.sub(lambda m: " hüfttep " if m.group(1).lower()[0] == "h" else " knietep ", _ohne_kl(satz))
    t = _SEITE_VORN.sub(" ", _STATUS.sub(" ", t))
    t = _SEITE.sub(" ", t)
    for muster, fl in ((sb.HOEHE, 0), (sb.STRAHL, re.I), (r"\b" + sb.ZAHL, re.I), (r"\b" + sb.GRAD + r"\b", re.I)):
        t = re.sub(muster, " ", t, flags=fl)
    aus = []
    for w in br.vorlage_normalisieren(t).split():
        if len(w) >= 3 and w not in _FUELL and _stamm(w) not in aus:
            aus.append(_stamm(w))
    return aus


def kern(satz, befund="", struktur=""):
    """Diagnose-Kern eines diktierten Satzes: trifft er den Namen der Listen-Zeile („Coxarthrose“, „Arthrose“ + „STT-Gelenk“),
    nur diese Wörter – sonst alle Inhaltswörter. „Status post …“/„Zustand nach …“ zählt als eigenes Kennwort STATUS."""
    d = kern_woerter(satz)
    st = [STATUS] if d and _STATUS.search(satz or "") else []

    def treffer(name):
        aus = []
        for b in kern_woerter(re.sub(r"\([^)]*\)", " ", name or "")):
            x = next((w for w in d if b in w or (len(w) >= 6 and w in b)), None)
            if x is None:
                return None
            if x not in aus:
                aus.append(x)
        return aus or None
    k = treffer(befund)
    if not k:
        return st + d
    for x in treffer(struktur) or []:
        if x not in k:
            k.append(x)
    return st + k


STATUS = "status post"


def passt(k, satz):
    """Diagnose-Kern steht (nicht verneint, gleicher Status) in diesem diktierten Satz."""
    if not k or _VERNEINT.search(satz or ""):
        return False
    rest = _STATUS.sub(" ", satz or "") if STATUS in k else satz or ""
    if _ANDERS.search(rest) or (STATUS in k and not _STATUS.search(satz or "")):
        return False
    w = kern_woerter(satz)
    return all(x in w for x in k if x != STATUS)


# ───────────────────────────── Sätze eines Abschnitts ─────────────────────────────
def _saetze(t, idx):
    return [(zi, a, e, t["zeilen"][zi][a:e].strip()) for zi in idx if not t["zeilen"][zi].strip().startswith("⚠")
            for a, e in ng._organ_lage(t["zeilen"][zi]) if t["zeilen"][zi][a:e].strip()]


def _variante(x, y):
    """y = eingeschränkte Fassung von x („Ansonsten unauffällige Weichteile.“ zu „Unauffällige Weichteile.“)."""
    m = _EINSCHR.match(y or "")
    return bool(m) and norm(y[m.end():]) == norm(x)


def _abschnitt_zu(teile, titel):
    k = [t for t in teile if titel_schluessel(t["titel"]) == titel_schluessel(titel)]
    return k[0] if k else None


def _paare(teile, gt):
    """Je Abschnitt der zugehörige Abschnitt des Gerüsts (oder None). Kaiscribe-titel-normalsatz-n1 (Karte #1010): „Titel Kniegelenk
    rechts.“/„Funktionsaufnahmen“ benennt den Abschnitt um, das Gerüst heißt weiter „… in 2 Ebenen“ – dann zählt der einzige
    übrige Abschnitt des Gerüsts, bei mehreren der einzige mit derselben Region. Nicht eindeutig → None."""
    aus = [_abschnitt_zu(gt, t["titel"]) for t in teile]
    offen = [i for i, g in enumerate(aus) if g is None and teile[i]["titel"]]
    frei = [g for g in gt if g["titel"] and not any(g is x for x in aus)]
    if len(offen) == len(frei) == 1 and len(teile) == len(gt):
        aus[offen[0]] = frei[0]
        return aus
    import cas_vorlagen as cv  # noqa: PLC0415
    reg = {i: cv.regionen(teile[i]["titel"]) for i in offen}
    for i in offen:
        k = [g for g in frei if cv.regionen(g["titel"]) & reg[i]]
        if len(k) == 1 and not any(j != i and reg[j] & cv.regionen(k[0]["titel"]) for j in offen):
            aus[i] = k[0]
    return aus


def vorlage_angleichen(text, vorlage):
    """Vorlage mit den Überschriften des Textes, wo ein Abschnitt umbenannt wurde (siehe _paare) – für Schlussschritte, die den
    Abschnitt der Vorlage am gleichen Titel erkennen. Ohne Umbenennung Zeichen für Zeichen dieselbe Vorlage."""
    teile, gt = ng._abschnitte(text or ""), ng._abschnitte(vorlage or "")
    neu = {g["titel"]: t["titel"] for t, g in zip(teile, _paare(teile, gt)) if g is not None and g["titel"] != t["titel"]}
    neu = {a: b for a, b in neu.items() if sum(g["titel"] == a for g in gt) == 1}
    if not neu:
        return vorlage
    return "\n".join("## " + neu[z[3:].strip()] if z.startswith("## ") and z[3:].strip() in neu else z for z in vorlage.split("\n"))


def normalsaetze(text, geruest):
    """Alle Normalsätze des Gerüsts mit ihrem Stand im Text → [{"satz", "weg", "als"}] (als = eingeschränkte Fassung)."""
    aus, teile = [], ng._abschnitte(text)
    gt = ng._abschnitte(geruest)
    for g in gt:
        t = _abschnitt_zu(teile, g["titel"]) or (teile[0] if len(teile) == 1 and len(gt) == 1 else None)
        da = [x for _z, _a, _e, x in _saetze(t, ng._rest_abschnitt(t)[0])] if t else []
        for _z, _a, _e, x in _saetze(g, ng._rest_abschnitt(g)[0]):
            v = next((y for y in da if _variante(x, y)), "")
            aus.append({"satz": x, "weg": not v and norm(x) not in {norm(y) for y in da}, "als": v})
    return aus


def _heraus(t, zi, a, e):
    z = t["zeilen"][zi]
    k = _KOPF.match(z[a:e].lstrip())
    rest = z[e:].strip()
    neu = (z[:a].rstrip() + " " + ((k.group(0).strip() + " ") if k and rest and not a else "") + rest).strip()
    t["zeilen"][zi] = "" if _KOPF.fullmatch(neu + " ") else neu


def _hinein(t, g, x):
    """Normalsatz x an seine Stelle der Vorlage zurück (neben die noch vorhandenen Nachbarsätze)."""
    gs = _saetze(g, ng._rest_abschnitt(g)[0])
    i = next((k for k, y in enumerate(gs) if norm(y[3]) == norm(x)), None)
    if i is None:
        return False
    bef = ng._rest_abschnitt(t)[0]
    da = _saetze(t, bef)

    def lage(y):
        return next((s for s in da if norm(s[3]) == norm(y) or _variante(y, s[3])), None)
    gleiche = [k for k in range(len(gs)) if gs[k][0] == gs[i][0]]
    for k in [k for k in reversed(gleiche) if k < i] + [k for k in gleiche if k > i]:
        s = lage(gs[k][3])
        if s:
            z = t["zeilen"][s[0]]
            p = s[2] if k < i else s[1]
            t["zeilen"][s[0]] = (z[:p].rstrip() + " " + x + " " + z[p:].lstrip()).strip()
            return True
    for k in range(i - 1, -1, -1):
        s = lage(gs[k][3])
        if s:
            t["zeilen"].insert(s[0] + 1, x)
            return True
    if bef:
        t["zeilen"].insert(bef[0], x)
        return True
    ei = next((k for k, z in enumerate(t["zeilen"]) if z.strip().lower().rstrip(":") == "## befund"), None)
    t["zeilen"].insert(1 if ei is None else ei + 1, x)
    return True


def _widerspricht(x, andere):
    return any(br.widerspruch_saetze(x, br.widerspruch_befunde(b)) for b in andere)


def _frei(x, andere, titel=""):
    """Keine ANDERE Diagnose des Befunds widerspricht Satz x (auch nicht der Normalsatz-Abgleich, nur mit den anderen gerechnet)."""
    if _widerspricht(x, andere):
        return False
    if re.search(r"fuß(?:gewölbe|skelett)", x, re.I) and any(br.fuss_winkel_befund(b) or br.fuss_stellung_befund(b) for b in andere):
        return False                                       # Pes planus, Arthrodese … neben Hallux valgus: Regel georg-fuss-winkel-1512
    if re.search(r"abgesehen vom[^.]*calcaneus", x, re.I) and any(re.search(r"fersenspor|[ck]al[ck]an", b, re.I) for b in andere):
        return False                                       # auch plantar etwas: „abgesehen vom dorsalen Calcaneus“ stimmt nicht
    if not andere:
        return True
    w = {y for y in kern_woerter(x) if len(y) >= 7}
    if any(w & set(kern_woerter(b)) and not ng.vorlagen_normalsatz(b) and not _VERNEINT.search(b) for b in andere):
        return False                                       # dieselbe Struktur anders beschrieben („Verschmälerung des Gelenkspalts“)
    zeilen = "\n".join(andere)
    neu, _h = ng.normalsatz_abgleich(f"## {titel or 'Untersuchung'}\n\n## Befund\n{x}\n{zeilen}\n\n## Ergebnis\n{zeilen}", None,
                                     geschuetzt=andere, immer=True)
    return norm(x) in {norm(y) for t in ng._abschnitte(neu) for _z, _a, _e, y in _saetze(t, ng._rest_abschnitt(t)[0])}


def _ersetzen(t, idx_teil, alt, neu):
    """Satz alt im Befund (0)/Ergebnis (1) durch neu ersetzen (leer = heraus) → True, wenn er da war."""
    for zi, a, e, y in _saetze(t, ng._rest_abschnitt(t)[idx_teil]):
        nr = ng._NUM.match(y)
        rumpf = y[nr.end():] if nr else y
        if norm(rumpf) != norm(alt) and not (idx_teil == 0 and _variante(alt, rumpf)):
            continue
        z = t["zeilen"][zi]
        if neu:
            t["zeilen"][zi] = z[:a] + (nr.group(0) if nr else "") + neu + z[e:]
        elif idx_teil:
            if not (z[:a] + z[e:]).strip():
                del t["zeilen"][zi]
            else:
                t["zeilen"][zi] = (z[:a] + z[e:]).strip()
        else:
            _heraus(t, zi, a, e)
        return True
    return False


def _dazu(t, g, teil, neu):
    """„+ Satz“: Beschreibung hinter den letzten Satz, der nicht aus der Vorlage ist; Ergebnis als weiterer Punkt. Schon da → nichts."""
    i = 0 if teil == "B" else 1
    idx = ng._rest_abschnitt(t)[i]
    da = _saetze(t, idx)
    if norm(neu) in {norm(y) for _z, _a, _e, y in da}:
        return False
    if teil == "B":
        vorlage = {norm(x[3]) for x in _saetze(g, ng._rest_abschnitt(g)[0])} if g else set()
        eigene = [s for s in da if norm(s[3]) not in vorlage and not any(_variante(v, s[3]) for v in vorlage)]
        if eigene:
            zi, _a, e, _y = eigene[-1]
            z = t["zeilen"][zi]
            t["zeilen"][zi] = (z[:e].rstrip() + " " + neu + " " + z[e:].lstrip()).strip()
            return True
    ei = next((k for k, z in enumerate(t["zeilen"]) if z.strip().lower().rstrip(":") == ("## befund" if i == 0 else "## ergebnis")), None)
    ziel = (da[-1][0] + 1) if da and i else (ei + 1 if ei is not None else (len(t["zeilen"]) if i else 1))
    t["zeilen"].insert(ziel, neu)
    return True


def fuellung(teile, gt, dikt, titel_egal=False):
    """Georg 26.12.2026 (Zeile Harnblase/Füllungszustand): „Die Harnblase mäßiggradig gefüllt.“ sagt nur etwas über die Füllung –
    der Normalsatz „Die Harnblase glatt begrenzt, endoluminal unauffällig.“ bleibt, solange kein anderer Blasen-Befund da ist –
    seit 27.12.2026 (Georg 08:02 „3. Passt.“) als „Soweit beurteilbar glatt begrenzt und endoluminal unauffällig.“ gleich hinter
    der Füllung. Ändert teile → [Sätze, die stehen bleiben]."""
    fest = []
    soweit = (sb.daten().get("hausbefunde") or {}).get("harnblase_soweit") or ""
    f = [d for d in dikt if _FUELLUNG.match(norm(d))]
    if not f or any(re.search(r"blase|harnstau|restharn", d, re.I) for d in dikt if d not in f):
        return fest
    for t, g in zip(teile, _paare(teile, gt)):
        g = g or (gt[0] if titel_egal and len(gt) == 1 and len(teile) == 1 else None)
        if g is None:
            continue
        bef, erg = ng._rest_abschnitt(t)
        da = _saetze(t, bef)
        voll = next((s for s in da if _FUELLUNG.match(norm(s[3]))), None)
        if voll is None or any(re.search(r"blase", y, re.I) and not _FUELLUNG.match(norm(y)) for _z, _a, _e, y in _saetze(t, erg)):
            continue
        for _z, _a, _e, x in _saetze(g, ng._rest_abschnitt(g)[0]):
            if not re.match(r"(?:die\s+)?harnblase\b", x, re.I) or not re.search(r"unauffällig|glatt", x, re.I):
                continue
            if any(re.match(r"(?:die\s+)?harnblase\b", y, re.I) and norm(y) != norm(x) and not _FUELLUNG.match(norm(y)) for _q, _r, _s, y in da):
                continue
            neu = soweit or x
            if neu != x:
                _ersetzen(t, 0, x, "")
                da = _saetze(t, ng._rest_abschnitt(t)[0])
                voll = next(s for s in da if _FUELLUNG.match(norm(s[3])))
            if norm(neu) not in {norm(s[3]) for s in da}:
                z = t["zeilen"][voll[0]]
                t["zeilen"][voll[0]] = (z[:voll[2]].rstrip() + " " + neu + " " + z[voll[2]:].lstrip()).strip()
                da = _saetze(t, ng._rest_abschnitt(t)[0])
            fest.append(neu)
    return fest


def fuellung_text(text, geruest, diktat, kuerzel=None):
    """Übungsliste: dasselbe auf einen fertigen Text (die live-Fassung kann älter sein). Ohne Anlass Zeichen für Zeichen gleich."""
    if not an(kuerzel):
        return text
    teile = ng._abschnitte(text)
    vor = [list(t["zeilen"]) for t in teile]
    fuellung(teile, ng._abschnitte(geruest or ""), br_saetze(diktat), True)
    return _text(teile) if [t["zeilen"] for t in teile] != vor else text


def satz_uebertragen(alt, neu, heute, diktat):
    """Neu diktierter Satz des Arztes für den heutigen Satz `heute` (gleich `alt` bis auf die Seite) → Satz oder None.
    Nie Grad, Seite, Zahl oder einen neuen Befund aus dem Übungsdiktat übernehmen."""
    import beschreibung as bs  # noqa: PLC0415
    import nur_befund as nb  # noqa: PLC0415

    def rl(s):
        return {"rechts" if m.group(1).lower().startswith("re") else "links" for m in _RL.finditer(s or "")}
    if norm(heute) != norm(alt):
        if norm(_RL.sub("§", heute)) != norm(_RL.sub("§", alt)):
            return None
    if rl(neu):
        if len(rl(neu)) != 1 or rl(neu) != rl(alt) or len(rl(heute)) != 1:
            return None
        ziel = next(iter(rl(heute)))
        neu = _RL.sub(lambda m: nb._seite_tausch(m.group(1), ziel), neu)
    elif bs._seiten(neu) - bs._seiten(heute):
        return None
    quelle = f"{heute} {diktat}"
    if bs._stufen(neu) - bs._stufen(quelle) or set(bs._ZAHL.findall(neu)) - set(bs._ZAHL.findall(quelle)):
        return None
    ql = quelle.lower()
    if any(re.search(m, neu.lower()) and not re.search(m, ql) and not re.search(a, ql) for m, a in bs._NEUER_BEFUND):
        return None
    return neu


def _text(teile):
    return "\n\n\n".join(re.sub(r"\n{3,}", "\n\n", "\n".join(t["zeilen"])).strip() for t in teile).strip()


def _fast_gleich(x, y):
    """„… die Dorn- und Querfortsätze ordnungsgemäß konfiguriert.“ ≈ „… die Dorn-, Quer- und Gelenkfortsätze …“ (Fassung der KI)."""
    import difflib  # noqa: PLC0415
    return difflib.SequenceMatcher(None, norm(x), norm(y)).ratio() >= 0.8


def _verkuerzt(x, y):
    """Satz y = Normalsatz x mit weggelassenen Wörtern (die KI des ganzen Diktats nimmt etwa nur „Stellung“ heraus)."""
    wx, wy = re.findall(r"\w+", norm(x)), re.findall(r"\w+", norm(y))
    return wy != wx and wy[:2] == wx[:2] and set(wy) <= set(wx) | {"und", "ansonst", "ansonsten", "sonst"} and len(wy) >= 0.7 * len(wx)


_FUELL = {"ist", "sind", "und", "ansonst", "ansonsten", "sonst", "im", "übrigen"}


def _worte(x):
    return set(re.findall(r"\w+", norm(x))) - _FUELL


# kaiscribe-hallux-sprunggelenk-fuss-n1 (Georg 27.12.2026 08:02): die Kombination enthält die Fußsätze wörtlich → gleiche Regeln
_SEITEN = {"rechts", "links", "beidseits"}
KOMBI = {"sprunggelenk in 2 ebenen mit fuss": "fuss in 2 ebenen"}


def _gilt_fuer(titel, r, regeln):
    """Regel gilt für diese Untersuchung – auch in der Kombination, außer der Arzt hat dort dieselbe Diagnose eigens bestätigt."""
    t, u = titel_schluessel(titel), titel_schluessel(r.get("untersuchung"))
    return t == u or (KOMBI.get(t) == u and not any(titel_schluessel(e["regel"].get("untersuchung")) == t
                                                    and set(e["regel"]["kern"]) == set(r["kern"]) for e in regeln))


def _ki_fassung_zurueck(t, g, s_alt, n, d_n):
    """Umformulierungen der KI rund um den Normalsatz s_alt (Arztsatz: n) zurück auf die Vorlage: „Das übrige Fußskelett ist …“,
    „… bei ansonsten ordnungsgemäßen Gelenkwinkeln“; und der Zusatz „abgesehen vom …“ steht nur in n, nicht auch in anderen Sätzen."""
    zusatz = _worte(n) - _worte(s_alt) - _SEITEN if "abgesehen" in _worte(n) else set()
    normal = [x[3] for x in _saetze(g, ng._rest_abschnitt(g)[0])]
    for zi, a, e, y in reversed(_saetze(t, ng._rest_abschnitt(t)[0])):
        if norm(y) in d_n or norm(y) in {norm(x) for x in normal} or norm(y) == norm(n):
            continue
        w = _worte(y) - {"übrige"}
        x = s_alt if w == _worte(s_alt) else None
        if x is None and zusatz and zusatz <= w:
            x = next((x for x in normal if norm(x) != norm(s_alt) and w - zusatz - _SEITEN == _worte(x) - _SEITEN), None)
        if x is None:
            continue
        if norm(x) in {norm(v[3]) for v in _saetze(t, ng._rest_abschnitt(t)[0])}:
            _heraus(t, zi, a, e)
        else:
            z = t["zeilen"][zi]
            t["zeilen"][zi] = z[:a] + x + z[e:]


def _dahinter(t, x, y):
    """Satz x gehört hinter Satz y: steht er davor, wandert er direkt dahinter."""
    def lage(z):
        return next((s for s in _saetze(t, ng._rest_abschnitt(t)[0]) if norm(s[3]) == norm(z)), None)
    sx, sy = lage(x), lage(y)
    if not sx or not sy or sx[:2] > sy[:2]:
        return
    _heraus(t, *sx[:3])
    zi, _a, e, _y = lage(y)
    z = t["zeilen"][zi]
    t["zeilen"][zi] = (z[:e].rstrip() + " " + sx[3] + " " + z[e:].lstrip()).strip()


def _reihenfolge(t, g, saetze, neue, beschreibung):
    """„Ansonst …“ steht hinter der Beschreibung der Diagnose, eigene Sätze untereinander in der Folge der Vorlage."""
    lage = [norm(x[3]) for x in _saetze(g, ng._rest_abschnitt(g)[0])]
    eigene = [(lage.index(norm(s["alt"])), s["neu"]) for s in saetze
              if s.get("teil") == "N" and s.get("neu") and norm(s.get("alt")) in lage and norm(s["neu"]) in {norm(x) for x in neue}]
    for _i, x in eigene:
        if re.match(r"ansonst", x, re.I):
            for y in beschreibung:
                _dahinter(t, x, y)
    eigene.sort()
    for (i, x), (j, y) in zip(eigene, eigene[1:]):
        if j == i + 1:
            _dahinter(t, y, x)


def _anwenden(t, g, dikt, k, bleibt, weg, saetze, trotzdem=(), trotz=None, satz=""):
    """Eine Regel auf einen Abschnitt → ([behaltene Normalsätze], [neue Sätze]). trotzdem: Wahl gegen den Vorschlag; Sätze, die der
    Schlussschritt deshalb stehen lassen muss, kommen nach trotz. satz: Diagnosesatz der Zeile (für „+ Satz“/„fällt weg“)."""
    tz = {norm(x) for x in trotzdem}
    trotz = [] if trotz is None else trotz
    fest, neue = [], []
    d_n = {norm(d) for d in dikt}
    vorlage = {norm(x[3]) for x in _saetze(g, ng._rest_abschnitt(g)[0])} if g else set()
    bef, erg = ng._rest_abschnitt(t)
    andere = [d for d in dikt if not passt(k, d)] + [x for _z, _a, _e, x in _saetze(t, erg) if not passt(k, x)]
    import befund_texte as bt    # noqa: PLC0415
    if bt.an():                  # nur Übung: „Unkovertebralarthrose und Spondylarthrose C5/C6“ – auch die andere Hälfte des Satzes widerspricht
        andere += [y for d in dikt if passt(k, d) for y in re.split(r",\s*|\s+(?:und|sowie|mit)\s+", d) if len(y) > 7 and not passt(k, y)]
    for x in weg:
        if norm(x) not in vorlage or (norm(x) in d_n and norm(x) not in tz):
            continue
        for zi, a, e, y in reversed(_saetze(t, ng._rest_abschnitt(t)[0])):
            if norm(y) == norm(x) or _variante(x, y):
                _heraus(t, zi, a, e)
    for x in bleibt:
        if norm(x) not in vorlage or _widerspricht(x, andere):
            continue
        da = _saetze(t, ng._rest_abschnitt(t)[0])
        v = next((s for s in da if _variante(x, s[3])), None)
        if v:
            z = t["zeilen"][v[0]]
            t["zeilen"][v[0]] = z[:v[1]] + x + z[v[2]:]
        elif norm(x) not in {norm(s[3]) for s in da} and not _hinein(t, g, x):
            continue
        fest.append(norm(x))
        if norm(x) in tz and _frei(x, andere, t["titel"]):
            trotz.append(x)
    dd = [d for d in dikt if passt(k, d)]
    heute = next((d for d in dd if satz and satz_uebertragen(satz, satz, d, " ".join(dd)) is not None), None)
    for s in saetze:
        s_alt, s_neu = s.get("alt") or "", s.get("neu") or ""
        if s.get("teil") == "N":
            n = satz_uebertragen(s_alt, s_neu, s_alt, " ".join(dd)) if s_neu and norm(s_alt) in vorlage else None
            if n is None or not (_frei(n, andere, t["titel"]) and _frei(s_alt, andere, t["titel"])):
                continue
            # kaiscribe-wortlaut-zehn-saetze-n1: hat die KI denselben Satz schon (gekürzt oder fertig umgestellt), steht er nur einmal da
            _ki_fassung_zurueck(t, g, s_alt, n, d_n)
            for zi, a, e, y in reversed(_saetze(t, ng._rest_abschnitt(t)[0])):
                if norm(y) != norm(n) and norm(y) not in d_n and (_verkuerzt(s_alt, y) or bt.an() and norm(y) != norm(s_alt) and _fast_gleich(y, n)):
                    _heraus(t, zi, a, e)
            da = [y[3] for y in _saetze(t, ng._rest_abschnitt(t)[0]) if norm(y[3]) != norm(s_alt)]
            y = next((y for y in da if norm(y) == norm(n)), None) or next(
                (y for y in da if _worte(y) >= _worte(n) and norm(y) not in d_n and norm(y) not in vorlage), None)
            if y:                                              # „Ansonsten ist das Fußskelett … normal, abgesehen vom dorsalen Calcaneus.“
                _ersetzen(t, 0, s_alt, "")
                if _worte(y) == _worte(n) and norm(y) != norm(n):
                    _ersetzen(t, 0, y, n)
                    y = n
                neue.append(y)
                trotz.append(y)
                continue
            if not any(norm(y[3]) == norm(s_alt) or _variante(s_alt, y[3]) for y in _saetze(t, ng._rest_abschnitt(t)[0])):
                _hinein(t, g, s_alt)
            if _ersetzen(t, 0, s_alt, n):
                neue.append(n)
                trotz.append(n)
            continue
        if not s_alt:
            n = satz_uebertragen(satz, s_neu, heute, " ".join(dd)) if heute and s_neu else None
            if n and _frei(n, andere, t["titel"]) and _dazu(t, g, s.get("teil"), n):
                neue.append(n)
            continue
        if not s_neu:
            i = 0 if s.get("teil") == "B" else 1
            alle = _saetze(t, ng._rest_abschnitt(t)[i])
            ziel = next((y for _z, _a, _e, y in alle if heute and satz_uebertragen(s_alt, s_alt, ng._NUM.sub("", y), " ".join(dd))), None)
            rest = [y for tl in ng._rest_abschnitt(t) for _z, _a, _e, y in _saetze(t, tl) if y is not ziel]
            if ziel and (i == 0 or len(alle) > 1) and any(passt(k, y) for y in rest):
                _ersetzen(t, i, ng._NUM.sub("", ziel), "")
            continue
        for zi, a, e, y in _saetze(t, ng._rest_abschnitt(t)[0 if s.get("teil") == "B" else 1]):
            nr = ng._NUM.match(y)
            rumpf = y[nr.end():] if nr else y
            if "mit multiplen Osteophyten" in rumpf:         # die Hausform „mäßigen“ (rg) setzt die Kette erst danach ein
                s_alt = s_alt.replace("mit mäßigen Osteophyten", "mit multiplen Osteophyten")
            n = satz_uebertragen(s_alt, s.get("neu") or "", rumpf, " ".join(d for d in dikt if passt(k, d))) if norm(rumpf) else None
            if n is None:
                continue
            z = t["zeilen"][zi]
            t["zeilen"][zi] = z[:a] + (nr.group(0) if nr else "") + n + z[e:]
            neue.append(n)
            break
    return fest, neue


def anwenden(intern, geruest, dikt, kuerzel=None, eintraege=None, trotz=None, ursprung=None, vorlage=None):
    """Bestätigte Regeln auf den Stand der Kette → (intern, behaltene Normalsätze (normiert), neue Sätze). Ohne passende Regel
    bleibt der Text Zeichen für Zeichen gleich. trotz (Liste) bekommt Sätze, die der Normalsatz-Abgleich danach stehen lässt.
    ursprung: eingesetzte Beschreibung → diktierter Satz (die Diagnose steht nur dort: „Valgusstellung der Großzehe …“).
    vorlage: Gerüst ohne Handänderung, falls geruest der von Hand geänderte Text ist (nur für den Namen der Untersuchung)."""
    urs = {norm(k): v for k, v in (ursprung or {}).items()}            # Diktat ohne Schlusspunkt gilt genauso
    trotz = [] if trotz is None else trotz
    if not an(kuerzel) or not (intern or "").strip() or not dikt:
        return intern, [], []
    if eintraege is None:
        import beschreibung as bs  # noqa: PLC0415
        import befund_texte as bt  # noqa: PLC0415
        eintraege = bs.georg_eintraege() + bt.regeln()             # „Alle Befunde“ (nur Übung): bestätigte Wahl gilt sofort
    k_ = str(kuerzel).strip().lower()
    regeln = [e for e in eintraege if isinstance(e.get("regel"), dict) and str(e.get("kuerzel") or "").lower() == k_
              and e["regel"].get("kern")]
    if not regeln:
        return _nur_fuellung(intern, geruest, dikt, trotz)
    # genauere Diagnose und jüngere Bestätigung zuletzt = gewinnt
    regeln.sort(key=lambda e: (len(e["regel"]["kern"]), str(e.get("datum") or ""), str(e.get("id") or "")))
    teile, gt = ng._abschnitte(intern), ng._abschnitte(geruest or "")
    zeilen = [z for t in teile for z in t["zeilen"]]
    import beschreibung as bs  # noqa: PLC0415
    fest, neue, getan, pos = [], [], False, 0
    for t, g, v in zip(teile, _paare(teile, gt), _paare(teile, ng._abschnitte(vorlage or geruest or ""))):
        a, pos = pos, pos + len(t["zeilen"])
        hier = bs._diktat_im_abschnitt(zeilen, a, pos, dikt) or (list(dikt) if len(teile) == 1 else [])
        hier = [urs.get(norm(d), d) for d in hier]
        if g is None or not hier:
            continue
        untersuchung = (v or g)["titel"]                       # umbenannter Abschnitt: es zählt die Untersuchung des Gerüsts
        stand, mit = {}, []
        for e in regeln:
            r = e["regel"]
            if not _gilt_fuer(untersuchung, r, regeln) or not any(passt(r["kern"], d) for d in hier):
                continue
            for x in r.get("weg") or []:
                stand[norm(x)] = (x, "weg", r)
            for x in r.get("bleibt") or []:
                stand[norm(x)] = (x, "bleibt", r)
            mit.append(r)
        vorher = list(t["zeilen"])
        for x, was, r in stand.values():
            f, _n = _anwenden(t, g, hier, r["kern"], [x] if was == "bleibt" else [], [x] if was == "weg" else [], [],
                              r.get("trotzdem") or [], trotz)
            fest += f
        for r in mit:
            if r.get("saetze"):
                _f, n = _anwenden(t, g, hier, r["kern"], [], [], r["saetze"], (), trotz, r.get("satz") or "")
                neue += n
                _reihenfolge(t, g, r["saetze"], n, [x for x, d in urs.items() if passt(r["kern"], d)])
        getan = getan or t["zeilen"] != vorher
    aus = _text(teile) if getan else intern
    aus, f, _n = _nur_fuellung(aus, geruest, dikt, trotz)
    return aus, fest + f, neue


def _nur_fuellung(intern, geruest, dikt, trotz):
    teile = ng._abschnitte(intern)
    vor = [list(t["zeilen"]) for t in teile]
    f = fuellung(teile, ng._abschnitte(geruest or ""), dikt)
    trotz += f
    return (_text(teile) if [t["zeilen"] for t in teile] != vor else intern), [norm(x) for x in f], []


def vom_arzt_behalten(satz, diagnose):
    """Für die Gates: Normalsatz neben dieser Diagnose ist eine bestätigte Entscheidung des Arztes (aktive Regel „bleibt“)."""
    import beschreibung as bs  # noqa: PLC0415
    return any(norm(satz) in {norm(x) for x in e["regel"].get("bleibt") or []} and passt(e["regel"].get("kern"), diagnose)
               for e in bs.georg_eintraege() if isinstance(e.get("regel"), dict))


def wahl_anwenden(text, geruest, diktat, k, bleibt=(), weg=(), saetze=(), kuerzel=None, trotzdem=()):
    """Übungsliste: Antippen/Umschreiben/neu Diktiertes auf den angezeigten Text (eine Untersuchung) – gleicher Weg wie anwenden(),
    danach der Normalsatz-Abgleich. saetze gelten hier wörtlich (der Arzt hat genau diesen Satz gerade geändert). → Text."""
    teile, gt = ng._abschnitte(text), ng._abschnitte(geruest or "")
    dikt = br_saetze(diktat)
    trotz = fuellung(teile, gt, dikt, True) if an(kuerzel) else []
    for t in teile:
        g = _abschnitt_zu(gt, t["titel"]) or (gt[0] if len(gt) == 1 and len(teile) == 1 else None)
        if g is None:
            continue
        tz = {norm(x) for x in trotzdem}
        _anwenden(t, g, dikt, k, [x for x in bleibt if norm(x) not in tz], list(weg), [], trotzdem)
        for x in [x for x in bleibt if norm(x) in tz]:          # „trotzdem behalten“: gegen jeden Widerspruch
            _vorlage_hinein(t, g, x)
            trotz.append(x)
        for s in saetze:
            if s.get("teil") == "N" and s.get("neu") and _vorlage_hinein(t, g, s["alt"]):
                _ersetzen(t, 0, s["alt"], s["neu"])
    neu = _text(teile)
    for s in saetze:
        if s.get("teil") != "N" and s.get("alt"):
            neu = _satz_tauschen(neu, s)
    dazu = [s for s in saetze if s.get("teil") != "N" and not s.get("alt") and s.get("neu")]
    if dazu:
        teile = ng._abschnitte(neu)
        for s in dazu:
            if teile:
                _dazu(teile[0], gt[0] if gt else None, s["teil"], s["neu"])
        neu = _text(teile)
    if any(s.get("teil") == "E" and not (s.get("alt") and s.get("neu")) for s in saetze):
        neu = br.ergebnis_nummerieren(neu)
    eigene = [x for s in saetze for x in [s["neu"]] + br_saetze(s["neu"]) if x]
    neu, _h = ng.normalsatz_abgleich(neu, kuerzel, geschuetzt=dikt + eigene + trotz, entschieden=[norm(x) for x in trotz + eigene])
    return neu


def _vorlage_hinein(t, g, x):
    """Vorlagensatz x steht (wieder) wörtlich im Befund."""
    da = _saetze(t, ng._rest_abschnitt(t)[0])
    if norm(x) in {norm(y[3]) for y in da}:
        return True
    v = next((y for y in da if _variante(x, y[3])), None)
    if v:
        z = t["zeilen"][v[0]]
        t["zeilen"][v[0]] = z[:v[1]] + x + z[v[2]:]
        return True
    return _hinein(t, g, x)


def br_saetze(text):
    return [text[a:e].strip() for a, e in br.saetze_mit_lage(text or "") if text[a:e].strip()]


def _satz_tauschen(text, s):
    teile = ng._abschnitte(text)
    if not s["neu"]:                                            # Satz fällt weg
        for t in teile:
            if _ersetzen(t, 0 if s.get("teil") == "B" else 1, s.get("alt") or "", ""):
                return _text(teile)
    for t in teile:
        for zi, a, e, y in _saetze(t, ng._rest_abschnitt(t)[0 if s.get("teil") == "B" else 1]):
            nr = ng._NUM.match(y)
            if norm(y) == norm(s.get("alt")):
                z = t["zeilen"][zi]
                t["zeilen"][zi] = z[:a] + (nr.group(0) if nr else "") + s["neu"] + z[e:]
                return _text(teile)
    kopf, trenn, rest = text.partition("## Ergebnis")          # Satzgrenze anders gezogen (Abkürzung) → wörtlich
    if s.get("teil") == "B":
        return kopf.replace(s.get("alt") or "\0", s["neu"], 1) + trenn + rest
    return kopf + trenn + rest.replace(s.get("alt") or "\0", s["neu"], 1)


def diagnosesatz(diktat):
    """Erster diktierter Befundsatz (kein Normalsatz, nicht verneint); „Status post …“ nur, wenn es keinen anderen gibt. Sonst None."""
    da = [x for x in br_saetze(diktat) if ng.ergebnisrelevant_nb_schwach(x) and not ng.vorlagen_normalsatz(x) and not _VERNEINT.search(x)]
    return next((x for x in da if not _ANDERS.search(x)), None) or \
        next((x for x in da if _STATUS.search(x) and not _ANDERS.search(_STATUS.sub(" ", x))), None)


def kern_aus(diktat, befund="", struktur=""):
    d = diagnosesatz(diktat)
    return kern(d, befund, struktur) if d else []


def regel_bauen(titel, geruest, text, diktat, befund, struktur, bleibt, weg, saetze, trotzdem=()):
    """Bestätigte Zeile → regel (None, wenn nichts Übertragbares gewählt ist). Übernommen wird, was im bestätigten Text wirklich
    so steht: „bleibt“ nur, wenn der Satz dasteht, „weg“ nur, wenn er fehlt."""
    ist = {norm(n["satz"]): n["weg"] for n in normalsaetze(text, geruest)}
    r = {"untersuchung": titel_schluessel(titel), "kern": kern_aus(diktat, befund, struktur),
         "bleibt": [x for x in bleibt if ist.get(norm(x)) is False],
         "weg": [x for x in weg if ist.get(norm(x)) is True],
         "saetze": [{x: s[x] for x in ("teil", "alt", "neu")} for s in saetze]}
    tz = [x for x in trotzdem if x in r["bleibt"] or x in r["weg"]]
    if tz:
        r["trotzdem"] = tz
    if any(s["teil"] != "N" and not (s["alt"] and s["neu"]) for s in r["saetze"]):
        r["satz"] = diagnosesatz(diktat) or ""
    return r if r["kern"] and (r["bleibt"] or r["weg"] or r["saetze"]) else None
