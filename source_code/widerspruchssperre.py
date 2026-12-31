# -*- coding: utf-8 -*-
"""Widerspruchssperre (kaiscribe-widerspruchssperre-n1, Georg 27.12.2026, RH31): In keinem Befund steht ein Normalsatz
neben einem Befund, dem er widerspricht. EINE Schlussprüfung für jeden Ausgang; das Programm entscheidet, nie die KI.

Zuordnung NUR in widerspruch_zuordnung.json (Repo-Wurzel, EXE: neben der Vorlagen-Datei):
- normal: Normalsatz → genannte Strukturen; betroffene Teile fallen weg, sonst „Ansonsten …“ oder der ganze Satz weg
  weich: diese Strukturen lassen den Satz ganz, nur „Ansonsten“ davor (Georg 28.12.2026: Fraktur → Form, Skoliose → Kyphose/Lordose)
- woerter: Wort im Normalsatz → Struktur (für Sätze ohne eigenen Eintrag unter „normal“)
- diagnosen: Diagnose → betroffene Strukturen
Diktiertes wird nie verändert – dort nur eine Prüfzeile. Verneintes, Verdacht, Verlauf, andere Seite/Höhe zählen nicht.
Unbekannte Diagnose: der nächste Normalsatz bekommt „Ansonsten“ + Prüfzeile. Mammographie/DEXA sind ausgenommen.
Eingeschaltet nur in der Übung (befund_texte.QUELLE) und nur für die Kürzel in der Datei.
Tests: tests/offline/test_widerspruchssperre.py (jede Diagnose der Wortlautliste gegen jeden Normalsatz ihrer Region)."""
from __future__ import annotations

import functools
import json
import os
import re
import sys

_AUS = re.compile(r"mammo|mamma|brust(?!wirbel)|tomosynth|dexa|knochendichte|osteodens|trabecular|\bTBS\b", re.I)
_NORMAL = re.compile(r"regelrecht|\bnormal\w*|normweit|normgroß|unauffällig|ohne auffällig|keine auffällig|glatt|intakt|\bfrei(e|er)?\b"
                     r"|o\. ?B\.|\bkein\w*\b|regulär|kongruen|ordnungsgemäß|harmonisch|altersentsprechend|gleichhoch|scharf|erhalten"
                     r"|achsengerecht|median|nicht (ausgeweitet|verdickt|vergrößert|erweitert)|homogen|symmetrisch|stabil|konkrementfrei"
                     r"|im normbereich|gut\w* (komprimierbar|entfaltbar|schluck)|neutralstellung|unter die horizontale|normgerecht|physiologisch|(?<!nicht )mittelständig", re.I)
_REST = re.compile(r"\bansonst(en)?\b|\bübrige[nrsm]?\b|\bsonst\b|abgesehen von", re.I)
_UNSICHER = re.compile(r"\b(v\. ?a\.|verdacht|verdächtig|dd\b|differenzialdiagn|differentialdiagn|fraglich\w*|ausschluss|ausgeschlossen"
                       r"|kontrolle|empfohlen|empfehl\w*|verlauf(skontrolle)?|voruntersuchung|voraufnahme|klinisch)", re.I)
_ZN = re.compile(r"(zustand nach|z\. ?n\.|status post|st\. ?p\.|stattgehabt|konsolidiert)(?![^;]*\b(mit|sowie)\b)[^;]*$", re.I)
_NEG = re.compile(r"\b(kein\w*|ohne|weder|nicht|frei von)\b(?!.*(\bmit\b|\baber\b|\bsowie\b|\bjedoch\b|;))[^;]*$", re.I)
_NEG_INNEN = re.compile(r"\b(kein\w*|ohne|weder|nicht|frei von)\b(?!.*(\bmit\b|\baber\b|\bsowie\b|\bjedoch\b))", re.I)
_NICHT_ADJ = re.compile(r"\bnicht[ -]?(dislo[kz]\w*|signifikant\w*|relevant\w*|aktiviert\w*|frisch\w*|vollständig\w*|konsolidiert\w*|sicher|mehr)", re.I)
_NEG_NACH = re.compile(r"^[^,;.]*\b(nicht (nachweisbar|erkennbar|abgrenzbar|vorhanden|fassbar|sichtbar|zu erkennen)|ausgeschlossen)", re.I)
_PROTHESE = re.compile(r"prothe|TEP\b", re.I)
_BLOCK = re.compile(r"^(HWS|BWS|LWS|Rechts|Links|Rechte Seite|Linke Seite)\s*:", re.I)
_SEG = (("h", re.compile(r"\bC\d|\bHWS\b|\bHWK|zervi[ck]al|[ck]ervi[ck]al|\bdens\b|atlant|halswirbel", re.I)),
        ("b", re.compile(r"\bTh\d|\bBWS\b|\bBWK|thora[ck]al|brustwirbel", re.I)),
        ("l", re.compile(r"\bL\d|\bS1\b|\bLWS\b|\bLWK|lumb|lendenwirbel", re.I)))
_AUFFAELLIG = re.compile(r"(osen?|ose|itis|itiden|iasis|pathien?|zysten?|tumor\w*|(?<!str)om|ome|fraktur\w*|ruptur\w*|läsion\w*|defekt\w*|erguss\w*"
                         r"|verdickung\w*|verschmälerung\w*|verbreiterung\w*|verkalkung\w*|verdichtung\w*|verschattung\w*|vermehrung"
                         r"|minderung\w*|stenosen?|insuffizienz\w*|schwellung\w*|raumforderung\w*|fehlstellung\w*|erweiterung\w*|hernien?"
                         r"|atrophien?|dysplasien?|hypoplasien?|nekrosen?|ödem\w*|schwielen?|unregelmäßigkeit\w*)\b", re.I)
_VORN = re.compile(r"^(kein\w*|normal\w*|unauffällig\w*|regelrecht\w*|regulär\w*|glatt\w*|gute?\b|symmetrisch\w*|harmonisch\w*|anatomisch|ordnungsgemäß\w*|physiologisch\w*)\b", re.I)
_VERB = re.compile(r"^(.{3,90}?\b(?:ist|sind|steht|stehen|ragen|weisen|zeigt|zeigen|erscheinen|erscheint|kommen|öffnet|gleitet))\b (.+)$")
_PRAED = re.compile(r"^(.{3,120}?) ((?:beidseits |allseits |sonomorphologisch |annähernd )?(?:normal|unauffällig|regelrecht|glatt|frei\b|o\. ?B|ohne|nicht|intakt|von (?:normal|unauff)|mit homogen|in (?:normal|regelrecht)|normweit|im norm|gut).*)$", re.I)


def _pfad():
    hier = os.path.dirname(os.path.abspath(__file__))
    for d in (hier, os.path.dirname(hier), getattr(sys, "_MEIPASS", "")):
        p = os.path.join(d, "widerspruch_zuordnung.json") if d else ""
        if p and os.path.isfile(p):
            return p
    return ""


@functools.lru_cache(maxsize=1)
def daten():
    p = _pfad()
    if not p:
        return {"kuerzel": [], "gruppen": {}, "neutral": []}
    with open(p, encoding="utf-8") as f:
        d = json.load(f)
    k = lambda x: re.compile(x, re.I)
    for g in d["gruppen"].values():
        g["_titel"] = k(g["titel"])
        g["_nicht"] = k(g["titel_nicht"]) if g.get("titel_nicht") else None
        for n in g["normal"]:
            n["_r"] = k(n["r"])
            n["_n"] = k(n["nicht"]) if n.get("nicht") else None
            n["_f"] = [(t, k(m), w) for t, m, w in n.get("f", [])]
            n["_m"] = k(n["m"]) if n.get("m") else n["_r"]
        g["_w"] = [(k(r), t) for r, t in g.get("woerter", [])]
        for x in g["diagnosen"]:
            x["_r"] = k(x["r"].replace("[^.;]*", r"(?:[^.;]|(?<=\b[VNMA])\.|(?<=\d)\.)*"))  # „V. saphena“, „10. Rippe“ trennen keinen Satz
            x["_n"] = k(x["nicht"]) if x.get("nicht") else None
    d["_neutral"] = [k(x) for x in d.get("neutral", [])]
    return d


def an(kuerzel) -> bool:
    return str(kuerzel or "").strip().lower() in daten().get("kuerzel", [])


def gruppe(titel):
    """Regionsgruppe zum Titel (erste passende) → (id, Daten) oder (None, None); Mammographie/DEXA nie."""
    if not titel or _AUS.search(titel):
        return None, None
    for i, g in daten()["gruppen"].items():
        if g["_titel"].search(titel) and not (g["_nicht"] and g["_nicht"].search(titel)):
            return i, g
    return None, None


# ── Lesen ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def _segmente(s):
    return {k for k, r in _SEG if r.search(s)}


def _seiten(s):
    if re.search(r"beidseit|beide[nrs]?\b|bds", s, re.I):
        return set()
    out = {k for k, r in (("r", r"\brecht(s|e[nrsm]?)\b"), ("l", r"\blink(s|e[nrsm]?)\b")) if re.search(r, s, re.I)}
    return out if len(out) == 1 else set()


def _gilt(s, m, zn):
    """Zählt dieser Treffer als Befund? Nicht: verneint, Verdacht/Verlauf, „Zustand nach“ (außer zn)."""
    vor = _NICHT_ADJ.sub(lambda x: "_" * len(x.group()), s[:m.start()])
    if _NEG.search(vor) or _NEG_NACH.search(s[m.end():]):
        return False
    if _UNSICHER.search(vor[-60:]):
        return False
    # verneint innerhalb des Treffers („Supraspinatussehne intakt ohne Nachweis einer Tendinose“): nur der Teil davor zählt
    innen = _NICHT_ADJ.sub(lambda x: "_" * len(x.group()), m.group())
    neg = _NEG_INNEN.search(innen)
    if neg and not m.re.search(m.group()[:neg.start()]):
        return False
    return bool(zn) or not _ZN.search(s[:m.start()])


def _tags(liste, titel):
    out = set()
    for t in liste:
        a, _, b = t.partition(":")
        if not b or re.search(b, titel, re.I):
            out.add(a)
    return out


def _seitenwort_weg(s):
    return re.sub(r"(sehne|gelenk)s\b", r"\1", s)


def diagnosen(satz, g, titel=""):
    """→ (Strukturen, [ids], bekannt). bekannt=True auch bei verneint/„ohne-normalsatz“."""
    tags, ids, bekannt = set(), [], False
    for d in g["diagnosen"]:
        for m in d["_r"].finditer(satz):
            bekannt = True
            if d["_n"] and d["_n"].search(satz):
                continue
            if _gilt(satz, m, d.get("zn")):
                tags |= _tags(d["t"], titel)
                ids.append(d["id"])
                break
    return tags, ids, bekannt


def _normal_eintrag(satz, g):
    s = re.sub(r"^(?:rechts|links): ", "", satz, flags=re.I)
    for n in g["normal"]:
        if n["_r"].search(s) and not (n["_n"] and n["_n"].search(s)):
            return n
    # Sätze der Nebenvorlagen ohne eigenen Eintrag: Strukturen aus den genannten Wörtern, eingeschränkt mit „Ansonsten“
    t = {x for r, ts in g["_w"] if r.search(s) for x in ts}
    return {"t": sorted(t), "_f": [], "_m": re.compile(""), "auto": True} if t else None


def _n_tags(satz, n):
    return ({t for t, r, _w in n["_f"] if r.search(satz)} if n["_f"] else set(n["t"])) | _weich(n)


def _weich(n):
    return set(n.get("weich", ())) or ({"bruch"} & set(n["t"]) if n.get("auto") else set())


def ist_normal(satz, g, titel=""):
    """Normalsatz? Ja, wenn normal formuliert und keine (nicht verneinte) Diagnose darin steht."""
    n = _NORMAL.search(satz) or any(n.get("immer") and n["_r"].search(satz) for n in g["normal"])
    return bool(n) and not diagnosen(satz, g, titel)[0]


def neutral(satz):
    return any(r.search(satz) for r in daten()["_neutral"])


# ── Schreiben ─────────────────────────────────────────────────────────────────────────────────────────────────────
def _gross(s):
    return s[:1].upper() + s[1:]


def _klein(s):
    return s[:1].lower() + s[1:]


def ansonsten(s):
    """Allgemeine Einschränkung eines Normalsatzes; None = geht sprachlich nicht."""
    m = re.match(r"^([A-ZÄÖÜ][\wäöüß\- ]{2,40}(?:\([^()]{2,40}\))?: )(.+)$", s)
    if m:
        r = ansonsten(_gross(m.group(2)))
        return m.group(1) + r if r else None
    if _VORN.search(s):
        return "Ansonsten " + _klein(s)
    m = _VERB.match(s)
    if m:
        return f"{m.group(1)} ansonsten {m.group(2)}"
    m = _PRAED.match(s)
    return f"{m.group(1)} ansonsten {m.group(2)}" if m else None


_VORN_REST = re.compile(r"^ansonsten (?:(ist|sind) )?", re.I)
_WEICH_WORT = re.compile(r"\bform\b|geformt|lordose|kyphose|krümmung|haltung", re.I)


def ansonsten_vorn(s):
    """Form-, Kyphose- und Lordosesatz neben Fraktur bzw. Skoliose: „Ansonsten“ steht vorne, der Wortlaut bleibt
    („Ansonsten normale Form …“, „Ansonsten ist das Fußskelett nach Form …“; Georg 28.12.2026)."""
    m = re.match(r"^((?:Das|Die|Der|Form)\b.+?) (ist|sind) (.+)$", s)
    if m:
        x = m.group(1)
        return f"Ansonsten {m.group(2)} {x if x.startswith('Form') else _klein(x)} {m.group(3)}"
    return "Ansonsten " + _klein(s) if s.startswith("Nach ") else ansonsten(s)


def _aufzaehlung(w):
    return w[0] if len(w) == 1 else ", ".join(w[:-1]) + " und " + w[-1]


def einschraenken(satz, n, treffer, seiten):
    """Normalsatz ohne die getroffenen Strukturen → neuer Satz oder "" (weg)."""
    p = re.match(r"^((?:rechts|links): )(.*)$", satz, re.I | re.S)
    if p:
        r = einschraenken(p.group(2), n, treffer, seiten)
        return p.group(1) + r if r else ""
    weich = _weich(n)
    if treffer & weich:
        r = einschraenken(satz, n, treffer - weich, seiten) if treffer - weich else satz
        return ansonsten_vorn(r) or "" if r and _WEICH_WORT.search(r) and not _REST.search(r) else r
    if n["_f"]:
        da = [(t, w) for t, r, w in n["_f"] if r.search(satz)]
        rest = [w for t, w in da if t not in treffer]
        if not rest:
            return ""
        m = n["_m"].search(satz)
        tpl = n.get("satz1") if len(rest) == 1 and n.get("satz1") else n["satz"]
        for i in range(1, (m.re.groups if m else 0) + 1):
            tpl = tpl.replace(f"\\{i}", m.group(i) or "")
        return _gross(tpl.replace("{}", _aufzaehlung(rest)))
    if n.get("seite") and len(seiten) == 1:
        return n["seite"][next(iter(seiten))]
    m = n["_m"].search(satz)
    for tags, ersatz in n.get("wenn", []):
        if treffer <= set(tags):
            return m.expand(ersatz) if m and "\\" in ersatz else ersatz
    for muster, ersatz in n.get("restm", []):
        if re.search(muster, satz, re.I):
            return ersatz
    if n.get("auto"):
        return ansonsten(satz) or ""
    return n.get("rest", "")


_TRENN = re.compile(r"(?:(?<=[a-zäöüß]{4}\.)(?<!inkl\.)(?<!evtl\.)(?<!Proc\.)(?<!Ligg\.)(?<!caud\.)(?<!kran\.)(?<!prox\.)(?<!dist\.)|(?<=o\. B\.)|(?<=o\.B\.)"
                    r"|(?<=[a-zäöüßS]\.)(?=\s(?:Die|Der|Das|Ansonsten|Mineralgehalt|Kein|Keine) )) (?=[A-ZÄÖÜ][a-zäöüß]{2})")


def _elemente(t):
    """[[Zeilenanfang, Satz]] – Sammelelemente („… der HWS. Die HWK …“) zusätzlich getrennt."""
    out = []
    for j, y in enumerate(t["befund"]):
        for i, x in enumerate(_TRENN.split(y)):
            # „Fraktur der 10. | Rippe rechts“, „des N. | ulnaris“: Punkt einer Zahl oder Abkürzung ist kein Satzende
            if out and not (j in t["nl"] and i == 0) and (x[:1].islower() or re.search(r"\b(der|des|am|im|und|bis|an|die|–|-) ?\d{1,2}\.$", out[-1][1])):
                out[-1][1] += " " + x
            else:
                out.append([j in t["nl"] and i == 0, x])
    return out


def _bloecke(z):
    out, akt = [], ""
    for _n, s in z:
        m = _BLOCK.match(s)
        if m:
            akt = m.group(1)[:1].lower() if m.group(1).upper() in ("HWS", "BWS", "LWS") else ("R" if m.group(1).lower().startswith("recht") else "L")
        out.append(akt)
    return out


_ABTEIL = {"m": re.compile(r"\bmedial(?!e?s? betont)", re.I), "l": re.compile(r"\blateral(?!e?s? betont)", re.I), "f": re.compile(r"femoro-?patell|retropatell", re.I)}


def _anderes_abteil(satz, befund):
    """„Lateral normal weiter Gelenkspalt.“ neben „mediale Gonarthrose“: anderes Gelenkfach, kein Widerspruch."""
    eig = next((k for k, r in _ABTEIL.items() if r.match(satz)), None)
    sonst = {k for k, r in _ABTEIL.items() if r.search(befund)}
    return bool(eig and sonst and eig not in sonst and not re.search(r"betont|pangon|trikompart|alle\w* kompart", befund, re.I))


def _passt(f, block, titel_seg, satz=""):
    """Betrifft Befund f den Normalsatz in diesem Block (Höhe bzw. Seite)?"""
    if _anderes_abteil(satz, f["s"]):
        return False
    if f["seiten"] and _seiten(satz) and not f["seiten"] & _seiten(satz):       # „Der linke Sinus frei.“ neben „Erguss rechts“
        return False
    if block in ("R", "L"):
        return not f["seiten"] or block.lower() in f["seiten"]
    seg = {block} if block in ("h", "b", "l") else titel_seg
    return not (seg and f["seg"] and not (seg & f["seg"]))


def _norm(s):
    return re.sub(r"[^\wäöüß]+", " ", re.sub(r"^\s*\d+\.\s+", "", s or "").lower()).strip()


@functools.lru_cache(maxsize=4)
def _teilsaetze(vorlage):
    """Vorlagensätze (schon klein, ohne Satzzeichen) samt „Rechts: …“/„Ansonsten …“-freier Fassung und Einzelsätzen."""
    out = set()
    for x in vorlage:
        for y in _TRENN.split(x):
            n = _norm(re.sub(r"^(rechts|links|hws|bws|lws)\s*:\s*", "", y, flags=re.I))
            out |= {_norm(y), n, "rechts " + n, "links " + n}
    return out


_MARKE_VORN = re.compile(r"^([A-ZÄÖÜ][\wäöüß-]+: )")


def _ohne_ansonsten(s):
    """„Ansonsten harmonische Kyphose.“ → „Harmonische Kyphose.“; „Ansonsten ist das …“ → „Das … ist …“ (nur zum Vergleichen)."""
    return _gross(_VORN_REST.sub("", s))


def _zurueckholen(z, grund, funde, g, titel, segm, erlaubt):
    """Georg 28.12.2026: Der Normalsatz zur Form (neben Fraktur) bzw. zur Kyphose/Lordose (neben Skoliose) bleibt. Frühere Schritte
    nehmen ihn ganz heraus – hier kommt er aus der Grundlage hinter den Befund zurück, die Prüfung danach setzt „Ansonsten“ davor.
    → neue Elemente oder None."""
    neu_z, dazu = [list(x) for x in z], False
    for blk, s0 in grund:
        if _REST.search(s0) or not ist_normal(s0, g, titel):
            continue
        n = _normal_eintrag(s0, g)
        weich = _weich(n) if n else set()
        nt = _n_tags(s0, n) if n else set()
        hit = [f for f in funde if f["tags"] & nt and _passt(f, blk, segm, s0)]
        hinter = [f["s"] for f in hit if f["wo"] == "b" and f["tags"] & weich]
        if not hinter or not erlaubt(s0, hit):
            continue
        rest = einschraenken(s0, n, set().union(*(f["tags"] & nt for f in hit)), {"r", "l"})
        if not rest or not _WEICH_WORT.search(rest):
            continue
        bl = _bloecke(neu_z)
        achse = re.compile(r"lordos|kyphos", re.I) if "skoliose" in weich else None

        def schon(x):
            if achse:
                return bool(achse.search(x))
            nx = _normal_eintrag(_ohne_ansonsten(x), g)
            return _norm(x) == _norm(s0) or bool(nx and _weich(nx) & weich and (_REST.search(x) or nx is n) and _WEICH_WORT.search(x))
        if any(b == blk and schon(x) for b, (_n, x) in zip(bl, neu_z) if not _BLOCK.fullmatch(x)):
            continue
        stellen = [i for i, (_n, x) in enumerate(neu_z) if x in hinter]
        im_block = [i for i in stellen if bl[i] == blk]
        if im_block:
            i = im_block[-1]
            m = _MARKE_VORN.match(s0)
            if m and neu_z[i][1].startswith(m.group(1)):          # „Extremität: Fraktur. …“: Beschriftung nicht doppelt
                s0 = _gross(s0[m.end():])
            neu_z.insert(i + 1, [False, s0])
        else:                                                     # Wirbelsäule gesamt: Skoliose steht schon in einem Abschnitt darüber
            i = next((i for i, b in enumerate(bl) if b == blk), None)
            if i is None or not stellen or stellen[-1] > i:
                continue
            kopf = bool(_BLOCK.fullmatch(neu_z[i][1].strip()))
            if kopf and i + 1 < len(neu_z):
                neu_z.insert(i + 1, [neu_z[i + 1][0], s0])
                neu_z[i + 2][0] = False
            else:
                continue
        dazu = True
    return neu_z if dazu else None


# N. medianus/ulnaris: nerv_diagnose/nerv_aussagen ordnen die Normalsätze je Ort – (Normalsatz eines anderen Orts, Befund an diesem Ort)
_NERV_ORT = {"medianus": (re.compile(r"musculus pronator teres", re.I), re.compile(r"pronator|oberarm|axilla|ell(?:en)?bogen|ellenbeuge", re.I)),
             "ulnaris": (re.compile(r"in der loge de guyon", re.I), re.compile(r"guyon", re.I))}
_NERV_MUSKEL = re.compile(r"hypothenar|thenar(?!\s?-?ast)|lumbri[kc]al|adductor", re.I)


def _muskeln(s):
    return {m.lower().replace("c", "k") for m in _NERV_MUSKEL.findall(s)}


def _nerv_geordnet(titel):
    import nervensono as ns   # noqa: PLC0415
    return ns.geordnet(titel)


def _teil_pruefen(t, fest, hand, vorlage=(), dikt=(), grund=None):
    """Ein Untersuchungsteil → (Elemente oder None, neue Sätze, Hinweise, offene Widersprüche). hand: nur Vorlagensätze
    (vorlage) neben einem gerade DIKTIERTEN Befund (dikt) werden geändert, alles andere bekommt eine Prüfzeile."""
    # Sätze, die weder aus einer Vorlage stammen noch einen eigenen Eintrag haben, sind Beschreibungen – nie anfassen
    # („Kontrastmittelausstülpung … mit glatten radiären Falten“). Vorlagensatz kann als Teil in einem längeren stecken.
    fremd = lambda s: bool(vorlage) and _norm(s) not in teilsaetze
    teilsaetze = _teilsaetze(vorlage) if vorlage else ()
    eigen = lambda s, f: hand and not (_norm(s) in teilsaetze and any(_norm(x["s"]) in dikt for x in f))
    gid, g = gruppe(t["titel"])
    if g is None:
        return None, [], [], []
    if gid == "nerv" and not hand and _nerv_geordnet(t["titel"]):
        return None, [], [], []
    titel, z = t["titel"], _elemente(t) if t.get("_z") is None else t["_z"]
    segm = _segmente(titel) if gid == "ws" else set()
    segm = segm if len(segm) == 1 else set()
    t_seite = _seiten(titel)
    funde = []
    for wo, liste in (("b", [s for _n, s in z]), ("e", t["ergebnis"])):
        for i, s in enumerate(liste):
            if _REST.search(s) and wo == "b" and _NORMAL.search(s):
                continue
            tags, ids, bekannt = diagnosen(s, g, titel)
            se = _seiten(s)
            if se and t_seite and not se & t_seite:
                continue
            offen_s = not (tags or bekannt or neutral(s) or _NORMAL.search(s) or _UNSICHER.search(s) or _ZN.search(s + " "))
            if offen_s and wo == "b" and (_AUFFAELLIG.search(s) or fremd(s)):     # unbekannt: über die genannte Struktur zuordnen
                tags, ids = {x for r, ts in g["_w"] if r.search(s) for x in ts}, ["wort"]
            if tags or offen_s and (_AUFFAELLIG.search(s) or wo == "b" and fremd(s)):
                funde.append({"wo": wo, "i": i, "s": s, "tags": tags, "ids": ids, "seiten": se,
                              "seg": _segmente(s) if gid == "ws" else set()})
    nerv = next((n for n in _NERV_ORT if gid == "nerv" and n in titel.lower()), "")
    if nerv:                       # kaiscribe-nerven-diagnose-n2: Aussagen ohne Normalsatz (Motilität, Struktur …) hat nerv_diagnose gesetzt
        funde = [f for f in funde if f["tags"]]
    if not funde:
        return None, [], [], []
    if grund:
        z0 = _elemente(grund)
        zz = _zurueckholen(z, [(b, s) for b, (_n, s) in zip(_bloecke(z0), z0) if not fremd(s)], funde, g, titel, segm,
                           lambda s, f: not eigen(s, f) and _norm(s) not in fest)
        if zz is not None:
            return _teil_pruefen(dict(t, _z=zz), fest, hand, vorlage, dikt)
    block = _bloecke(z)
    # „Hüftgelenk (nicht prothetisch versorgt): …“ beschreibt die andere Seite – die Prothese schränkt dort nichts ein
    andere, in_andere = [], False
    for n0, s in z:
        in_andere = "(nicht prothetisch versorgt)" in s or in_andere and not n0
        andere.append(in_andere)
    gilt = lambda f, i: not (andere[i] and _PROTHESE.search(f["s"]))
    aktion, hinweise, offen, form_neu = {}, [], [], set()
    for i, (_n, s) in enumerate(z):
        kopf = _BLOCK.match(s)
        if _VORN_REST.match(s) and not kopf:           # schon eingeschränkt, aber der Satz stimmt gar nicht mehr (Skoliose, dann Streckhaltung)
            s0 = _ohne_ansonsten(s)
            n = _normal_eintrag(s0, g)
            hit = [f for f in funde if n and _weich(n) and f["tags"] & _n_tags(s0, n) - _weich(n) and _passt(f, block[i], segm, s0)]
            if hit and not einschraenken(s0, n, set().union(*(f["tags"] & _n_tags(s0, n) for f in hit)), {"r", "l"}):
                offen.append((s, hit[0]["s"], hit[0]["ids"]))
                if eigen(s0, hit) or _norm(s) in fest:
                    hinweise.append(f"Normalsatz „{s}“ neben „{hit[0]['s']}“ – bitte prüfen")
                else:
                    aktion[i] = ("", -1)
                continue
        if (kopf and not s[kopf.end():].strip()) or _REST.search(s) or not ist_normal(s, g, titel):
            continue
        n = _normal_eintrag(s, g)
        if n is None or n.get("auto") and fremd(s):
            continue
        nt = _n_tags(s, n)
        hit = [f for f in funde if f["tags"] & nt and gilt(f, i) and _passt(f, block[i], segm, s)]
        if not hit:
            continue
        if nerv and _muskeln(s) and all(_muskeln(f["s"]) and not _muskeln(f["s"]) & _muskeln(s) for f in hit):
            continue                                   # Atrophie des Thenars neben unauffälligen Lumbrikalmuskeln: verschiedene Muskeln
        offen.append((s, hit[0]["s"], hit[0]["ids"]))
        treffer = set().union(*(f["tags"] & nt for f in hit))
        if nerv and treffer == {"kompr"} and _NERV_ORT[nerv][0].search(s) and not any(_NERV_ORT[nerv][1].search(f["s"]) for f in hit):
            offen.pop()                                # Druckläsion an einem anderen Ort: kein „ansonsten“ am Pronator bzw. in der Loge
            continue
        if _norm(s) in fest and treffer <= _weich(n):  # selbst diktiert: „Skoliose. Harmonische Kyphose.“ ist kein Widerspruch
            continue
        if eigen(s, hit) or _norm(s) in fest:
            hinweise.append(f"Normalsatz „{s}“ neben „{hit[0]['s']}“ – bitte prüfen")
            continue
        seiten = set().union(*(f["seiten"] or {"r", "l"} for f in hit))
        neu = einschraenken(s, n, treffer, seiten)
        ziel = max([f["i"] for f in hit if f["wo"] == "b"], default=-1)
        if neu and _REST.search(neu):
            if ziel > i and block[ziel] != block[i] or (ziel < 0 and i == 0):
                neu = ""
        else:
            ziel = -1
        aktion[i] = (neu, ziel if ziel > i else -1)
        if treffer & _weich(n):
            form_neu.add(neu)
    # unbekannte Diagnose: nie uneingeschränkt stehen lassen
    vorne, vorzug = {}, {}
    # steht der erste Normalsatz schon als „Ansonsten normale Form …“ hinter der Fraktur, übernimmt der nächste seine Stelle
    ein = lambda s: ansonsten(s) or (ansonsten_vorn(s) if form_neu else None)
    im_befund = {_norm(f["s"]) for f in funde if f["wo"] == "b"}
    for f in funde:
        if f["tags"] or f["wo"] == "e" and _norm(f["s"]) in im_befund:
            continue
        kand = [i for i, (_n, s) in enumerate(z) if ist_normal(s, g, titel) and not _REST.search(s) and i not in aktion
                and not _BLOCK.fullmatch(s) and not fremd(s) and gilt(f, i) and (_norm(s) not in fest) and _passt(f, block[i], segm, s)]
        if any(_REST.search(s) for _n, s in z[f["i"] + 1:f["i"] + 2]) and f["wo"] == "b":
            continue
        if f["wo"] == "b" and not hand:      # vor den ersten Normalsatz seines Abschnitts: „Ansonsten“ gilt dann für alle folgenden
            b = block[f["i"]]
            if b not in vorne:
                k0 = next((i for i in kand if i < f["i"] and block[i] == b and not _BLOCK.match(z[i][1]) and ein(z[i][1])), None)
                if k0 is not None:
                    vorne[b] = k0
                    aktion[k0] = (ein(z[k0][1]), -1)
            if vorne.get(b, f["i"]) < f["i"]:
                vorzug.setdefault(vorne[b], []).append(f["i"])
                hinweise.append(f"„{f['s']}“ ist noch keinem Normalsatz zugeordnet – Normalsätze bitte prüfen")
                continue
        nach = [i for i in kand if f["wo"] == "b" and i > f["i"]] or kand[::-1]
        if not nach:
            continue
        if not eigen(z[nach[0]][1], [f]):
            for i in nach:
                neu = ansonsten(z[i][1])
                if neu:
                    if i < f["i"] and f["wo"] == "b":
                        if block[i] != block[f["i"]]:
                            continue
                        aktion[i] = (neu, f["i"])
                    elif i == 0:
                        continue
                    else:
                        aktion[i] = (neu, -1)
                    break
        hinweise.append(f"„{f['s']}“ ist noch keinem Normalsatz zugeordnet – Normalsätze bitte prüfen")
    if not aktion:
        return None, [], hinweise, offen
    neu_s, anhang, out = [], {}, []
    for i, (neu, ziel) in sorted(aktion.items()):
        if neu:
            neu_s.append(neu)
            if ziel >= 0 and neu not in anhang.setdefault(ziel, []) and not any(_norm(neu) == _norm(s) for _n, s in z):
                anhang[ziel].append(neu)
    uebertrag = False
    for i, (n0, s) in enumerate(z):
        neu, ziel = aktion.get(i, (s, -1))
        for j in vorzug.get(i, []):
            out.append([n0 or uebertrag, z[j][1]])
            n0 = uebertrag = False
        if any(i in x for x in vorzug.values()):
            uebertrag = uebertrag or n0
            continue
        if i in aktion and (not neu or ziel >= 0):
            uebertrag = uebertrag or n0
        else:
            out.append([n0 or uebertrag, neu])
            uebertrag = False
        for x in anhang.get(i, []):
            out.append([False, x])
    for (_v, vor), z1 in zip(out, out[1:]):               # nie zweimal „Ansonsten“ hintereinander neben einem Form-/Kyphose-/Lordosesatz
        if z1[1] in neu_s and vor.startswith("Ansonsten ") and z1[1].startswith("Ansonsten ") and {vor, z1[1]} & form_neu:
            neu_s.append("Im Übrigen " + z1[1][len("Ansonsten "):])
            z1[1] = neu_s[-1]
    return out, neu_s, hinweise, offen


def _prueflinien_zurueck(alt, neu):
    """„⚠ …“-Zeilen stehen nicht in den Teilen – an ihre Stelle zurück (Anfang oder Ende desselben Abschnitts)."""
    kopf = lambda z: z.strip().startswith("## ")
    merk, nr, leer = {}, -1, True
    for z in alt.split("\n"):
        if kopf(z):
            nr, leer = nr + 1, True
        elif z.strip().startswith("⚠"):
            merk.setdefault((nr, leer), []).append(z)
        elif z.strip():
            leer = False
    if not merk:
        return neu
    absch = [[]]
    for z in neu.split("\n"):
        if kopf(z):
            absch.append([])
        absch[-1].append(z)
    for (nr, anfang), zl in merk.items():
        a = absch[min(nr + 1, len(absch) - 1)]
        if anfang:
            a[1 if a and kopf(a[0]) else 0:0] = zl
        else:
            e = len(a)
            while e and not a[e - 1].strip():
                e -= 1
            a[e:e] = zl
    return "\n".join(z for a in absch for z in a)


def _absaetze_zurueck(alt, neu):
    """Leerzeilen zwischen Absätzen des Befunds (text_aus schreibt nur Zeilen) an ihre Stelle zurück."""
    absatz, nr, kopf = [], 0, lambda z: z.startswith("## ")
    abschnitt = 0       # nur im selben Abschnitt suchen: Ergebniszeilen stehen oft wörtlich auch im Befund
    for z in alt.split("\n"):
        if not z.strip():
            nr += 1
        elif kopf(z):
            abschnitt += 1
        else:
            absatz.append((abschnitt, nr, z))
    out, vor, abschnitt = [], None, 0
    for z in neu.split("\n"):
        nr = None
        if kopf(z):
            abschnitt += 1
        if z.strip() and not kopf(z):
            for s in re.split(r"(?<=\.)(?<!\bN\.) ", re.sub(r"^\s*\d+\.\s+", "", z)):
                k = [n for a, n, y in absatz if a == abschnitt and s in y]
                if k:
                    nr = next((n for n in k if vor is None or n >= vor), k[-1])
                    break
            if nr is not None and vor is not None and nr != vor and out and out[-1].strip() and not kopf(out[-1]):
                out.append("")
        out.append(z)
        vor = nr if nr is not None else (None if kopf(z) and "Befund" not in z else vor)
    return "\n".join(out)


def _weg_passt(satz, wort):
    a, b = _norm(satz), _norm(_VORN_REST.sub("", str(wort or "").strip()))
    return bool(b) and (b in a or a in b)


def zurueck_moeglich(grundlage, wort, teile_fn):
    """Meint „Streiche <wort>“ einen Form-, Kyphose- oder Lordosesatz der Grundlage, den _zurueckholen zurückbringen könnte?"""
    for t in teile_fn(grundlage or ""):
        g = gruppe(t["titel"])[1]
        for _n, s in _elemente(t) if g else ():
            n = _normal_eintrag(s, g) if _WEICH_WORT.search(s) and _weg_passt(s, wort) else None
            if n and _weich(n):
                return True
    return False


_SEITENWORT = re.compile(r"\b(rechts|links|beidseits|rechter|linker|rechtes|linkes|beider?)\b", re.I)


def _grundteil(t, i, teile, grund):
    """Abschnitt der Grundlage zu diesem Abschnitt: gleicher Titel, sonst gleicher Titel ohne Seite."""
    ohne = lambda x: " ".join(_SEITENWORT.sub(" ", x or "").lower().split())
    for k in (lambda x: x, ohne):
        p = [y for y in grund if k(y["titel"]) == k(t["titel"])]
        if len(p) == 1:
            return p[0]
        if p and len(grund) == len(teile) and grund[i] in p:
            return grund[i]
    return None


def pruefen(text, teile_fn, text_fn, geschuetzt=(), hand=False, vorlage=(), grundlage="", weg=()):
    """Schlussprüfung → (Text, neue Sätze, Hinweise). hand=True: Grundlage von Hand geändert (siehe _teil_pruefen).
    grundlage: Befundfeld vor dem Diktat (siehe _zurueckholen); weg: Sätze, die der Arzt selbst gestrichen oder ersetzt hat."""
    if not (text or "").strip():
        return text, [], []
    fest = {_norm(x) for s in geschuetzt or () for x in [s] + re.split(r"(?<=[a-zäöüß)]\.)\s+", s or "") if x}
    vorlage = frozenset(vorlage or ())
    teile, neu, hinweise, geaendert = teile_fn(text), [], [], False
    grund, weg = teile_fn(grundlage) if (grundlage or "").strip() else [], [x for x in weg or () if _norm(x)]
    for i, t in enumerate(teile):
        gt = _grundteil(t, i, teile, grund)
        if gt and weg:
            z = [(j in gt["nl"], x) for j, x in enumerate(gt["befund"]) if not any(_weg_passt(x, w) for w in weg)]
            gt = dict(gt, nl={j for j, (n0, _x) in enumerate(z) if n0}, befund=[x for _n0, x in z])
        z, n, h, _o = _teil_pruefen(t, fest, hand, vorlage, fest, gt)
        hinweise += [x for x in h if x not in hinweise]
        if z is not None:
            t["befund"], t["nl"], geaendert = [s for _n, s in z], {j for j, (n0, _s) in enumerate(z) if n0}, True
            neu += n
    return (_prueflinien_zurueck(text, _absaetze_zurueck(text, text_fn(teile))) if geaendert else text), neu, hinweise[:1]


def abgabe_pruefen(text, teile_fn):
    """Beim Abgeben: Prüfzeilen für den Schreibraum zu offenen Widersprüchen (der Text bleibt, nichts hält auf)."""
    return [f"Prüfen: Normalsatz „{n}“ neben „{b}“" for n, b, _i in widersprueche(text, teile_fn)][:3]


def widersprueche(text, teile_fn):
    """Alle offenen Widersprüche [(Normalsatz, Befund, ids)] – für Tests und Auswertung."""
    return [o for t in teile_fn(text or "") for o in _teil_pruefen(t, set(), False)[3]]
