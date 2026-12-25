"""Bestätigte Wahl „bleibt / fällt weg“ je Diagnose (kaiscribe-wortlaut-antippen-n1, Georg Riegler 25.12.2026).

Georg (Übung, Reiter „Wortlautliste“): „Ich möchte beispielsweise fällt weg ändern.“ – Grundsatz 20.12.: „Keep it as simple as
possible. Nur klicks und diktieren“. In der Liste tippt er einen Normalsatz an (bleibt ↔ fällt weg) bzw. diktiert einen
Beschreibungs-/Ergebnissatz neu. tools/wortlaut/training_regeln.py schreibt das je bestätigter Zeile als „regel“ nach
georg_wortlaute.json; hier wird sie angewendet – in der Übungsliste (sofort, auf den angezeigten Text) und in der Kette von
Ordi und Übung (nur_befund._rendern_kern, direkt VOR dem Schlussschritt Normalsatz-Abgleich), also EIN Code für beide.

regel = {"untersuchung": Titel ohne Seite, "kern": [Diagnose-Wörter ohne Grad/Seite/Höhe/Zahl], "bleibt": [Normalsatz …],
         "weg": [Normalsatz …], "saetze": [{"teil": "B"|"E", "alt": Satz der Kette, "neu": Satz des Arztes}]}

Sicherheit:
- gleiche Untersuchung UND diktierte, nicht verneinte Diagnose; Grad und Seite sind egal (nur für bleibt/weg).
- „bleibt“ nur für Sätze der Vorlage dieser Untersuchung. Ein ANDERER Befund, der dem Satz widerspricht, gewinnt; danach läuft
  immer der Normalsatz-Abgleich (harter Widerspruch, z. B. „Gelenkspalt normal weit“ neben Coxarthrose → Satz fällt).
- „weg“ nimmt nie einen diktierten Satz heraus.
- „saetze“: nur wenn genau der ersetzte Satz wieder dasteht (gleicher Grad); Seite kommt aus dem heutigen Satz, Grad/Zahl/neue
  Befunde müssen im heutigen Diktat stehen – sonst bleibt der Satz der Kette.
- nur Kürzel aus nur_befund_regeln.json → wortlaut_antippen.kuerzel (rg; kp aus).
Tests: tests/offline/test_wortlaut_antippen.py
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
    t = _SEITE_VORN.sub(" ", _ohne_kl(satz))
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
    nur diese Wörter – sonst alle Inhaltswörter."""
    d = kern_woerter(satz)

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
        return d
    for x in treffer(struktur) or []:
        if x not in k:
            k.append(x)
    return k


def passt(k, satz):
    """Diagnose-Kern steht (nicht verneint, gleicher Status) in diesem diktierten Satz."""
    if not k or _VERNEINT.search(satz or "") or _ANDERS.search(satz or ""):
        return False
    w = kern_woerter(satz)
    return all(x in w for x in k)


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


def _anwenden(t, g, dikt, k, bleibt, weg, saetze):
    """Eine Regel auf einen Abschnitt → ([behaltene Normalsätze], [neue Sätze])."""
    fest, neue = [], []
    d_n = {norm(d) for d in dikt}
    vorlage = {norm(x[3]) for x in _saetze(g, ng._rest_abschnitt(g)[0])} if g else set()
    bef, erg = ng._rest_abschnitt(t)
    andere = [d for d in dikt if not passt(k, d)] + [x for _z, _a, _e, x in _saetze(t, erg) if not passt(k, x)]
    for x in weg:
        if norm(x) not in vorlage or norm(x) in d_n:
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
    for s in saetze:
        for zi, a, e, y in _saetze(t, ng._rest_abschnitt(t)[0 if s.get("teil") == "B" else 1]):
            nr = ng._NUM.match(y)
            rumpf = y[nr.end():] if nr else y
            n = satz_uebertragen(s.get("alt") or "", s.get("neu") or "", rumpf, " ".join(d for d in dikt if passt(k, d))) if norm(rumpf) else None
            if n is None:
                continue
            z = t["zeilen"][zi]
            t["zeilen"][zi] = z[:a] + (nr.group(0) if nr else "") + n + z[e:]
            neue.append(n)
            break
    return fest, neue


def anwenden(intern, geruest, dikt, kuerzel=None, eintraege=None):
    """Bestätigte Regeln auf den Stand der Kette → (intern, behaltene Normalsätze (normiert), neue Sätze). Ohne passende Regel
    bleibt der Text Zeichen für Zeichen gleich."""
    if not an(kuerzel) or not (intern or "").strip() or not dikt:
        return intern, [], []
    if eintraege is None:
        import beschreibung as bs  # noqa: PLC0415
        eintraege = bs.georg_eintraege()
    k_ = str(kuerzel).strip().lower()
    regeln = [e for e in eintraege if isinstance(e.get("regel"), dict) and str(e.get("kuerzel") or "").lower() == k_
              and e["regel"].get("kern")]
    if not regeln:
        return intern, [], []
    # genauere Diagnose und jüngere Bestätigung zuletzt = gewinnt
    regeln.sort(key=lambda e: (len(e["regel"]["kern"]), str(e.get("datum") or ""), str(e.get("id") or "")))
    teile, gt = ng._abschnitte(intern), ng._abschnitte(geruest or "")
    zeilen = [z for t in teile for z in t["zeilen"]]
    import beschreibung as bs  # noqa: PLC0415
    fest, neue, getan, pos = [], [], False, 0
    for t in teile:
        a, pos = pos, pos + len(t["zeilen"])
        hier = bs._diktat_im_abschnitt(zeilen, a, pos, dikt) or (list(dikt) if len(teile) == 1 else [])
        g = _abschnitt_zu(gt, t["titel"])
        if g is None or not hier:
            continue
        stand, saetze, k_alle = {}, [], []
        for e in regeln:
            r = e["regel"]
            if titel_schluessel(t["titel"]) != titel_schluessel(r.get("untersuchung")) or not any(passt(r["kern"], d) for d in hier):
                continue
            for x in r.get("weg") or []:
                stand[norm(x)] = (x, "weg", r["kern"])
            for x in r.get("bleibt") or []:
                stand[norm(x)] = (x, "bleibt", r["kern"])
            saetze += r.get("saetze") or []
            k_alle.append(r["kern"])
        vorher = list(t["zeilen"])
        for x, was, k in stand.values():
            f, _n = _anwenden(t, g, hier, k, [x] if was == "bleibt" else [], [x] if was == "weg" else [], [])
            fest += f
        if saetze:
            _f, n = _anwenden(t, g, hier, k_alle[-1], [], [], saetze)
            neue += n
        getan = getan or t["zeilen"] != vorher
    return (_text(teile) if getan else intern), fest, neue


def vom_arzt_behalten(satz, diagnose):
    """Für die Gates: Normalsatz neben dieser Diagnose ist eine bestätigte Entscheidung des Arztes (aktive Regel „bleibt“)."""
    import beschreibung as bs  # noqa: PLC0415
    return any(norm(satz) in {norm(x) for x in e["regel"].get("bleibt") or []} and passt(e["regel"].get("kern"), diagnose)
               for e in bs.georg_eintraege() if isinstance(e.get("regel"), dict))


def wahl_anwenden(text, geruest, diktat, k, bleibt=(), weg=(), saetze=(), kuerzel=None):
    """Übungsliste: Antippen/neu Diktiertes auf den angezeigten Text (eine Untersuchung) – gleicher Weg wie anwenden(), danach
    der Normalsatz-Abgleich. saetze gelten hier wörtlich (der Arzt hat genau diesen Satz gerade ersetzt). → Text."""
    teile, gt = ng._abschnitte(text), ng._abschnitte(geruest or "")
    dikt = br_saetze(diktat)
    for t in teile:
        g = _abschnitt_zu(gt, t["titel"]) or (gt[0] if len(gt) == 1 and len(teile) == 1 else None)
        if g is not None:
            _anwenden(t, g, dikt, k, list(bleibt), list(weg), [])
    neu = _text(teile) if bleibt or weg else text
    for s in saetze:
        neu = _satz_tauschen(neu, s)
    neu, _h = ng.normalsatz_abgleich(neu, kuerzel, geschuetzt=dikt + [s["neu"] for s in saetze])
    return neu


def br_saetze(text):
    return [text[a:e].strip() for a, e in br.saetze_mit_lage(text or "") if text[a:e].strip()]


def _satz_tauschen(text, s):
    teile = ng._abschnitte(text)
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
    """Erster diktierter Befundsatz (kein Normalsatz, nicht verneint, kein „Zustand nach …“) oder None."""
    return next((x for x in br_saetze(diktat) if ng.ergebnisrelevant_nb_schwach(x) and not ng.vorlagen_normalsatz(x)
                 and not _VERNEINT.search(x) and not _ANDERS.search(x)), None)


def kern_aus(diktat, befund="", struktur=""):
    d = diagnosesatz(diktat)
    return kern(d, befund, struktur) if d else []


def regel_bauen(titel, geruest, text, diktat, befund, struktur, bleibt, weg, saetze):
    """Bestätigte Zeile → regel (None, wenn nichts Übertragbares gewählt ist). Übernommen wird, was im bestätigten Text wirklich
    so steht: „bleibt“ nur, wenn der Satz dasteht, „weg“ nur, wenn er fehlt."""
    ist = {norm(n["satz"]): n["weg"] for n in normalsaetze(text, geruest)}
    r = {"untersuchung": titel_schluessel(titel), "kern": kern_aus(diktat, befund, struktur),
         "bleibt": [x for x in bleibt if ist.get(norm(x)) is False],
         "weg": [x for x in weg if ist.get(norm(x)) is True],
         "saetze": [{x: s[x] for x in ("teil", "alt", "neu")} for s in saetze]}
    return r if r["kern"] and (r["bleibt"] or r["weg"] or r["saetze"]) else None
