"""Satz-Bibliothek Schluckakt/Ösophagus (Job kaiscribe-schluckakt-pathobausteine-n1, Georg 11.12.2026).

Georg: „Du musst keinen eigenen Textbaustein pro Krankheitsbild machen. Du musst dir die Befundtexte/Textbausteine merken.
Oft ist es so dass mehrere Pathologien in einem Befund vorkommen und du musst alle in einen Befund einfügen. Die
Grundstruktur bleibt wie bei allen anderen Regionen.“

Daten: schluckakt_saetze.json (Repo-Wurzel). Grundstruktur = Normalvorlage der Leistung. Jede diktierte (nicht verneinte)
Pathologie ersetzt genau ihren Normalsatz („ersetzt“) oder kommt nach ihm dazu („nach“); mehrere Pathologien → alle. Ergebnis
nach Rang (dann Diktat-Reihenfolge), ab 2 Punkten „1. 2. 3.“. Grad/Seite/Größe/Höhe/Score nur, wenn diktiert (optionale Teile
⟨…⟩ fallen sonst weg); Unklares → Prüfzeile „Schluckakt: … – bitte prüfen“.

Freigegeben von Georg am 29.12.2026 (Karte #767), Einbau kaiscribe-schluckakt-frei-n1. Sicherung der Erkennung: Ein diktierter
Satz wird nur dann zum Bibliothekssatz, wenn JEDES Wort verstanden ist (woerter der Pathologie, allgemeine Wörter, Werte) und
jede Angabe (Grad, Größe, Seite, Höhe, Abschnitt, Score …) im Bibliothekssatz wieder vorkommt. Alles andere – Verneintes,
Fragliches, „bekannt“, „unverändert“, „Zustand nach“, fremde Wörter – bleibt wörtlich auf dem bisherigen Weg.

Einbau: nur_befund._intern_stand (EXE + Übung, ohne KI) und pipeline._befund_fuer_segment (KI-Weg). Web/TS kennt die
Bibliothek nicht (wie beim Phlebo: dort nur die Vorlagenwahl).
"""
import functools
import json
import os
import re
import sys

GRAD = re.compile(r"\b(geringgradig|mäßiggradig|mässiggradig|hochgradig|mittelgradig|gering|mäßig|mässig|leicht|deutlich|"
                  r"ausgeprägt|minimal|diskret|klein|winzig|groß|gross|zart|flach|etwas)(?:e|er|es|en|em)?\b", re.I)
NEG = re.compile(r"\b(?:kein\w*|ohne|nicht|nie|weder|frei von|nein|ausgeschlossen|ausschluss)\b", re.I)
OPT = re.compile(r"⟨([^⟨⟩]*)⟩")
PH = re.compile(r"\{(\w+)\}")


def _pfad():
    hier = os.path.dirname(os.path.abspath(__file__))
    for d in (hier, os.path.dirname(hier), getattr(sys, "_MEIPASS", "")):
        p = os.path.join(d, "schluckakt_saetze.json") if d else ""
        if p and os.path.isfile(p):
            return p
    return ""


@functools.lru_cache(maxsize=4)
def daten(pfad=None):
    p = pfad or _pfad()
    if not p:
        return {"aktiv": False, "slots": {}, "pathologien": []}
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def aktiv(d=None):
    return bool((d or daten()).get("aktiv"))


# ───────────────────────────────────────────── Diktat zerlegen ─────────────────────────────────────────────
_ENDE = re.compile(r"(?<!\b[A-Za-zÄÖÜäöü])(?<!\bbds)(?<!\bca)(?<!\bfragl)(?<!\bbek)(?<!\bggf)(?<!\bbzw)[.;!?]+(?=\s|$)|\n")


def _saetze(diktat):
    """→ [Satz samt Satzzeichen] (das „?“ bleibt sichtbar)."""
    aus, start = [], 0
    for m in _ENDE.finditer(diktat or ""):
        aus.append(diktat[start:m.end()].strip())
        start = m.end()
    aus.append((diktat or "")[start:].strip())
    return [x for x in aus if re.search(r"\w", x)]


_ADV = re.compile(r"\b(?:jedoch|aber|allerdings|hingegen|dagegen)\b", re.I)
_TRENNER = re.compile(r",|\bund\b|\bsowie\b|\bmit\b", re.I)
# allgemeine Wörter ohne eigene Aussage; bewusst NICHT dabei: als, wie, bei, nach, zum, Zeichen, Verdacht …
_FUELL = re.compile(r"(?:es|zeigt|zeigen|findet|finden|sich|ist|sind|ein(?:e|er|es|en|em)?|de[rmsn]|die|das|im|in|am|an|von|mit|und|sowie|"
                    r"auch|zusätzlich|außerdem|zudem|weiters|jedoch|aber|allerdings|nachweis|nachweisbar|erkennbar|sichtbar|"
                    r"darstellbar)", re.I)
_NORM = ((re.compile(r"[’`´]"), "'"),
         (re.compile(r"\bohne (?:adäquate[nr]? )?husten(?:reiz|reflex|stoß)?\b|\bkein(?:en)? (?:adäquate[rn]? )?husten(?:reiz|reflex)?\b", re.I), " HOHNE "),
         (re.compile(r"\bmit (?:adäquatem )?husten(?:reiz|reflex)?\b", re.I), " HMIT "),
         (re.compile(r"\bnicht vollständig(e?)\b", re.I), r"unvollständig\1"),
         (re.compile(r"\bkeine kippung\b", re.I), "fehlende Kippung"))
_ORT_ENDE = r"(?:(?:oe|ö)sophagus(?:drittels?|abschnitte?s?)?|speiseröhre|drittels?|abschnitte?s?)\b"
_ADJ = r"(?:proximale|obere|mittlere|distale|untere)[nrms]?"
_ABSCHNITT = re.compile(r"\b(" + _ADJ + r"(?:(?:\s*,\s*|\s+und\s+|\s+)" + _ADJ + r")*)\s+" + _ORT_ENDE, re.I)
_DRITTEL = re.compile(r"\bbis (?:ins|in das|zum) (proximale|obere|mittlere|distale|untere)[ns]? (?:(?:oe|ö)sophagus)?drittel\b", re.I)
_LAGE = {"proximal": "proximal", "ober": "proximal", "mittler": "mittler", "distal": "distal", "unter": "distal"}
_GROESSE = re.compile(r"(?:\b(mit einer lichten weite von|lichte weite(?: von)?|lumen(?: von)?|mit einer größe von|größe(?: von)?|von)\s+)?"
                      r"(?<![\d,.])(\d+(?:[,.]\d+)?)\s*(mm|cm|millimetern?|zentimetern?)\b"
                      r"(?:\s+(?:im durchmesser|große[srnm]?|messende[srnm]?|weite[srnm]?|breite[srnm]?)\b)?", re.I)
_HOEHE = re.compile(r"(?:\b(?:auf|in)\s+)?(?:\bhöhe\s+(?:von\s+)?)?\b(?:HWK|C)\s?([1-7])(?:\s?[/-]\s?(?:HWK|C)?\s?([1-7]))?\b(?!\s*(?:/|-|bis))", re.I)
_SEITE = re.compile(r"\b(beidseits|beidseitig|bds\b\.?|bilateral|rechts|links)", re.I)
_PAS = re.compile(r"\(?\b(?:rosenbek|pas)\b(?:[\s-]*(?:score|skala|grad|stufe))?(?:\s+(?:von|nach))?\s*:?\s*(\d+)\b\)?", re.I)
_ZEIT = re.compile(r"\b(prä|prae|intra|post)-?deglutitiv(?:e[rnsm]?)?\b", re.I)
_TYP = ((re.compile(r"\bpara(?:oe|ö)sophageale[rn]?\b", re.I), "paraoesophageale"), (re.compile(r"\bgemischte[rn]?\b", re.I), "gemischte"),
        (re.compile(r"\baxiale[rn]?\b|\bgleitende[rn]?\b", re.I), "axiale"))
_LAGE_DIV = ((re.compile(r"\b(?:epiphrenisch|supraphrenisch)(?:e[rnsm]?)?\b", re.I), "epiphrenisch"),
             (re.compile(r"\bthora[kc]al(?:e[rnsm]?)?\b", re.I), "thorakal"))


def _seite(x):
    x = x.lower()
    return "beidseits" if x.startswith(("beid", "bds", "bilat")) else x


def _werte(text, pid):
    """→ (Werte, Rest des Textes) oder None: eine Angabe kommt zweimal bzw. unklar vor. Nur was im Text steht."""
    w, rest = {}, text

    def nimm(rx, name, wert, r):
        ms = list(rx.finditer(r))
        if len(ms) > 1:
            raise ValueError(name)
        if ms:
            v = wert(ms[0])
            if v:
                w[name] = v
            r = r[:ms[0].start()] + " " + r[ms[0].end():]
        return r
    try:
        rest = nimm(re.compile("HOHNE|HMIT"), "husten",
                    lambda m: "ohne adäquaten Hustenreiz" if m.group(0) == "HOHNE" else "mit Hustenreflex", rest)
        if pid in ("aspiration",) and re.search(r"\bstille aspiration", rest, re.I):
            if w.get("husten", "ohne").startswith("mit"):
                return None
            w["husten"] = "ohne adäquaten Hustenreiz"
        if pid == "hiatushernie":
            for rx, wert in _TYP:
                if rx.search(rest):
                    if w.get("typ_e"):
                        return None
                    w["typ_e"] = wert
                    rest = rx.sub(" ", rest)
            if re.search(r"gleithernie", rest, re.I):
                if w.get("typ_e", "axiale") != "axiale":
                    return None
                w["typ_e"] = "axiale"
        if pid == "divertikel":
            for rx, wert in _LAGE_DIV:
                if rx.search(rest):
                    if w.get("lage_en"):
                        return None
                    w["lage_en"], w["lage_es"] = wert + "en", wert + "es"
                    rest = rx.sub(" ", rest)
        if pid in ("stenose", "schatzki") and _GROESSE.search(rest) and not re.search(r"licht|lumen", _GROESSE.search(rest).group(1) or "", re.I):
            return None
        rest = nimm(_GROESSE, "groesse", lambda m: m.group(2).replace(".", ",") + " "
                    + {"m": "mm", "z": "cm", "c": "cm"}[m.group(3)[0].lower()], rest)
        rest = nimm(_PAS, "pas", lambda m: m.group(1), rest)
        if w.get("pas") and not (pid == "aspiration" and w["pas"] in "678" or pid == "penetration" and w["pas"] in "2345"):
            return None                        # Score passt nicht zum Befund → wörtlich
        m = _HOEHE.search(rest)
        if m and m.group(2) and int(m.group(2)) != int(m.group(1)) + 1:
            return None                        # „C5 bis C7“ ist ein Bereich, kein Segment
        rest = nimm(_HOEHE, "hoehe", lambda m: f"C{m.group(1)}" + (f"/C{m.group(2)}" if m.group(2) else ""), rest)
        rest = nimm(_ZEIT, "zeit_e", lambda m: {"prae": "prä"}.get(m.group(1).lower(), m.group(1).lower()) + "deglutitive", rest)
        if pid == "reflux":
            rest = nimm(_DRITTEL, "drittel", lambda m: _LAGE[re.sub(r"e$", "", m.group(1).lower())] + "e", rest)
        else:
            m = _ABSCHNITT.search(rest)
            if m:
                adj = [_LAGE[re.sub(r"e[nrms]?$", "", a.lower())] + "en" for a in re.findall(_ADJ, m.group(1), re.I)]
                w["abschnitt"] = ", ".join(adj[:-1]) + (" und " if len(adj) > 1 else "") + adj[-1]
                rest = rest[:m.start()] + " " + rest[m.end():]
                if _ABSCHNITT.search(rest):
                    return None
        if pid == "retention":
            orte = _retention_orte(rest)
            if orte is None:
                return None
            w["orte"], rest = orte, _SEITE.sub(" ", rest)
        else:
            rest = nimm(_SEITE, "seite", lambda m: _seite(m.group(1)), rest)
        g = nimm(GRAD, "grad", lambda m: m.group(1).lower().replace("mässig", "mäßig").replace("gross", "groß"), rest)
        rest = g
    except ValueError:
        return None
    if w.get("grad") and w["grad"] != "etwas":
        for e in ("e", "es", "er", "en"):
            w["grad_" + e] = w["grad"] + e
    return w, rest


def _retention_orte(text):
    """Orte der Retention in der diktierten Reihenfolge, jede Seite gleich hinter ihrem Ort. None = nicht eindeutig."""
    marken = sorted([(m.start(), n) for n, r in (("in den Valleculae", r"valle[ck]ul\w*"), ("im Recessus piriformis", r"piriform\w*"),
                                                 ("im Pharynx", r"pharynx|pharyngeal\w*")) for m in re.finditer(r, text, re.I)])
    seiten = [(m.start(), _seite(m.group(1))) for m in _SEITE.finditer(text)]
    if not marken or len({n for _p, n in marken}) != len(marken) or seiten and seiten[0][0] < marken[0][0]:
        return None
    aus = []
    for i, (pos, name) in enumerate(marken):
        hier = [s for p, s in seiten if p > pos and (i + 1 == len(marken) or p < marken[i + 1][0])]
        if len(hier) > 1:
            return None
        aus.append(name + (" " + hier[0] if hier else ""))
    return " und ".join(aus) if len(aus) < 3 else ", ".join(aus[:-1]) + " und " + aus[-1]


def _treffer_im(satz, d):
    """→ [(Start, Ende, id)] aller Pathologie-Wörter des Satzes (auch verneinte), nach Position."""
    aus = []
    for p in d["pathologien"]:
        nicht = p.get("nicht_wenn")
        if nicht and re.search(nicht, satz, re.I) and not (p["id"] == "retention" and re.search(p["muss"], satz, re.I)):
            continue
        aus += [(m.start(), m.end(), p["id"]) for m in re.finditer(p["muster"], satz, re.I)]
    return sorted(aus)


def _teile(satz, funde):
    """Satz an den Grenzen zwischen verschiedenen Pathologien teilen (letzter Trenner davor)."""
    schnitte = []
    for (_a, e, x), (a2, _e2, y) in zip(funde, funde[1:]):
        if x == y and x != "reflux":
            continue
        zw = satz[e:a2]
        ms = list(_TRENNER.finditer(zw))
        if x == y:
            ms = [m for m in ms if m.group(0) == ","]
        if not ms and x == y:
            continue
        m = ms[-1] if ms else _ADV.search(zw)
        if m is None:
            return None
        schnitte.append(e + m.start())
    g = [0] + schnitte + [len(satz)]
    return [satz[a:b] for a, b in zip(g, g[1:])]


def _verstehen(teil, p, d):
    """Teilsatz mit GENAU dieser Pathologie → Treffer oder None (irgendein Wort nicht verstanden, eine Angabe ginge verloren)."""
    t = " ".join(teil.split()).strip(" ,").rstrip(".;!").strip()
    if re.search(r"[?:%/+=<>]", re.sub(r"C\s?\d\s?/\s?C?\s?\d", "", t, flags=re.I)):
        return None
    if p.get("muss") and not re.search(p["muss"], t, re.I) and not (p["id"] == "stenose" and _ABSCHNITT.search(t)):
        return None
    if NEG.search(t):
        return None
    wr = _werte(t, p["id"])
    if wr is None:
        return None
    w, rest = wr
    eigen = [p["woerter"]] + [z[2] for z in p.get("zusatz", []) if len(z) > 2 and z[2] and re.search(z[0], t, re.I)]
    rx = re.compile("(?:" + "|".join(eigen) + ")", re.I)
    for tok in re.findall(r"[A-Za-zÄÖÜäöüß0-9']+", rest):
        if not _FUELL.fullmatch(tok) and not rx.fullmatch(tok):
            return None
    tr = {"id": p["id"], "satz": t, "werte": w}
    voll = _satz(p, tr, "befund") + " " + _satz(p, tr, "ergebnis")
    k = voll.lower()
    for name in ("grad", "groesse", "seite", "hoehe", "husten", "zeit_e", "abschnitt", "drittel", "typ_e", "lage_en"):
        v = (w.get(name) or "").lower()
        if v and (v[:-1] if name in ("zeit_e", "typ_e", "lage_en", "drittel") else v) not in k:
            return None
    if w.get("pas") and f"score {w['pas']}" not in k or re.search(r"horizontale", t, re.I) and "horizontale" not in k:
        return None
    if re.search(r"\bunvollständig|\binkomplett", t, re.I) and "inkomplett" not in k:
        return None
    return tr


_REFLUX_NEG = re.compile(r"(?:kein(?:e[nrs]?)?|bei|in|im|unter|sowie|und|der|gastro\w*sophageale[rn]?|reflux|nachweisbar|erkennbar|kopftieflagerung|kopftieflage|"
                         r"provokation|husten|pressen|nachweis|eines?|refluxes)", re.I)


_NAME = re.compile(r"^\s*(?:(?:video)?schluckakt|(?:(?:oe|ö)sophagus-?)?breischluck|videokinematogra(?:ph|f)ie(?:\s+des\s+schluckaktes)?)\s*:\s*", re.I)


def _satz_lesen(satz, d):
    """→ (Treffer, Restsätze, verneinte ids) oder None = der ganze Satz bleibt wörtlich."""
    pmap = {p["id"]: p for p in d["pathologien"]}
    n = _NAME.sub("", satz)                    # „Schluckakt: Kleines Zenker-Divertikel.“
    benannt = n != satz
    for rx, neu in _NORM:
        n = rx.sub(neu, n)
    funde = _treffer_im(n, d)
    if not funde:
        return None
    teile = _teile(n, funde)
    if teile is None:
        return None
    treffer, rest, neg = [], [], []
    vorher_neg = False
    for t in teile:
        ids = {x for _a, _e, x in _treffer_im(t, d)}
        if re.match(r"[\s,]*(?:(?:und|sowie|jedoch|aber|auch)\s+)*(?:es\s+(?:zeigt|findet)\s+sich\s+)?kein(?:e[nrsm]?)?\b", t, re.I) \
                or ids == {"reflux"} and re.search(r"\bkein", t, re.I):
            neg.append((ids, t))
            vorher_neg = True
            continue
        if NEG.search(t) or len(ids) != 1 or vorher_neg and not _ADV.search(t):
            return None                        # „Keine Penetration und Aspiration“ / „A und B nicht nachweisbar“
        vorher_neg = False
        tr = _verstehen(t, pmap[ids.pop()], d)
        if tr is None:
            return None
        if benannt:
            tr["bezug"] = True
        treffer.append(tr)
    if not treffer:
        return None
    # „Geringe Penetration und Aspiration, Rosenbek 7“: Grad/Zeit/Score gelten vielleicht für beide → wörtlich
    mehr = [t for t in treffer if t["id"] in ("penetration", "aspiration", "retention")]
    if len(mehr) > 1 and len({tuple(sorted(k for k in t["werte"] if k in ("grad", "zeit_e", "pas", "husten"))) for t in mehr}) > 1:
        return None
    weg = set()
    for ids, t in neg:
        if ids == {"reflux"} and _reflux_siphon(treffer):
            if not all(_REFLUX_NEG.fullmatch(x) for x in re.findall(r"[A-Za-zÄÖÜäöüß]+", t)):
                return None
            continue                           # steht schon im Siphon-Satz („… kein Reflux nachweisbar, jedoch …“)
        weg |= ids
        x = re.sub(r"^[\s,]*(?:(?:und|sowie|jedoch|aber|auch)\s+)*", "", t).strip(" ,.;!")
        rest.append(x[:1].upper() + x[1:] + ".")
    if any(t["id"] in weg for t in treffer):
        return None
    return treffer, rest, weg


def _reflux_siphon(treffer):
    return any(t["id"] == "reflux" and re.search("siphon", t["satz"], re.I) and not re.search("kopftief|provokation|pressen", t["satz"], re.I)
               for t in treffer)


_NACHSATZ = re.compile(r"\bnicht\b|unverändert|fraglich|bekannt|möglich|unsicher|\bidem\b|rückläufig|vorbestehend|konstant|ausgeschlossen|"
                       r"widerruf|falsch|früher|progredient|zunehmend|zunahme|abnahme|kein\w* (?:sicher|eindeutig)|verdacht|zustand nach|"
                       r"\bstatus\b|operiert|\bnein\b|differentialdiagnos|differenzialdiagnos|\bDD\b", re.I)
_VORSATZ = re.compile(r"verdacht|zustand nach|bekannt|früher|vorbefund|vorunters|voraufnahme|anamnes|zuweis|frage|indikation|klinik|klinisch|"
                      r"ausschluss|vergleich|\bZ\. ?n\.|\bV\. ?a\.", re.I)


def lesen(texte, d=None, nur=None, fest=()):
    """Liste diktierter Texte (je ein oder mehrere Sätze) → [{"treffer": […], "rest": "…"}] gleicher Länge. rest = was wörtlich
    auf dem bisherigen Weg bleibt (ohne Treffer: der Text unverändert). nur = Prüf-Funktion (Treffer → bool, z. B. Kombi).
    fest = weitere diktierte Texte, die nie umgesetzt werden, aber mitzählen („Ergebnis: Verdacht auf Achalasie.“)."""
    d = d or daten()
    alle = []                                  # [Text-Nr, Satz, Ergebnis]
    for i, t in enumerate(texte):
        alle += [[i, s, _satz_lesen(s, d)] for s in _saetze(t)]
    for k, (_i, _s, erg) in enumerate(alle):
        if erg is None:
            continue
        nach = alle[k + 1][1] if k + 1 < len(alle) else ""
        vor = alle[k - 1][1] if k else ""
        if nach and len(re.findall(r"\w+", nach)) <= 6 and _NACHSATZ.search(nach) and not _treffer_im(nach, d):
            alle[k][2] = None                  # „Hiatushernie. Unverändert.“ / „… Nicht nachweisbar.“
        elif vor and not _treffer_im(vor, d) and (vor.rstrip().endswith(":") or len(re.findall(r"\w+", vor)) <= 4 and _VORSATZ.search(vor)):
            alle[k][2] = None                  # „Verdacht auf.“ / „Vorbefund:“ davor
        elif nur is not None and not all(nur(t) for t in erg[0]):
            alle[k][2] = None
    # dieselbe Pathologie anderswo verneint oder nur wörtlich (V. a., bekannt …) genannt → beides wörtlich
    while True:
        treffer = [t for _i, _s, e in alle if e for t in e[0]]
        sip = _reflux_siphon(treffer)
        wort = {x for _i, s, e in alle if e is None for _a, _e, x in _treffer_im(s, d) if not (x == "reflux" and sip and _nur_reflux_neg(s))}
        wort |= {x for _i, _s, e in alle if e for x in e[2]}
        wort |= {x for t in fest for s in _saetze(t) if _satz_lesen(s, d) is None for _a, _e, x in _treffer_im(s, d)}
        if {"achalasie", "stenose"} & {t["id"] for t in treffer}:
            wort.add("oesophagitis")           # „in allen Abschnitten gut entfaltbar“ passt nicht daneben
        k = next((k for k, (_i, _s, e) in enumerate(alle) if e and any(t["id"] in wort for t in e[0])), None)
        if k is None:
            break
        alle[k][2] = None
    sip = _reflux_siphon([t for _i, _s, e in alle if e for t in e[0]])
    aus = []
    for i, t in enumerate(texte):
        hier = [(s, e) for n, s, e in alle if n == i]
        if not any(e for _s, e in hier) and not (sip and any(_nur_reflux_neg(s) for s, _e in hier)):
            aus.append({"treffer": [], "rest": t})
            continue
        rest = [x for s, e in hier for x in (e[1] if e else [] if sip and _nur_reflux_neg(s) else [s])]
        aus.append({"treffer": [x for _s, e in hier if e for x in e[0]], "rest": " ".join(rest)})
    return _doppelte_weg(aus, d)


def _nur_reflux_neg(s):
    """„Bei Kopftieflagerung kein Reflux.“ – steht neben „Reflux im Wasser-Siphon-Test“ schon im Bibliothekssatz."""
    return bool(re.search(r"\bkein", s, re.I) and re.search(r"reflux", s, re.I) and re.search("kopftief|provokation|pressen", s, re.I)
                and all(_REFLUX_NEG.fullmatch(x) for x in re.findall(r"[A-Za-zÄÖÜäöüß]+", s)))


def _doppelte_weg(aus, d):
    """Dieselbe Pathologie zweimal: gleicher Satz einmal; bloße Nennung entfällt neben der ausführlicheren (nur Zusätze)."""
    def angaben(t):
        return {(k, v) for k, v in t["werte"].items()} | {("wort", z[0]) for z in pm[t["id"]].get("zusatz", []) if re.search(z[0], t["satz"], re.I)}
    pm = {p["id"]: p for p in d["pathologien"]}
    alle = [t for x in aus for t in x["treffer"]]
    weg = set()
    for i, a in enumerate(alle):
        for j, b in enumerate(alle):
            if i != j and j not in weg and a["id"] == b["id"] and a["id"] != "reflux" and angaben(a) <= angaben(b) \
                    and (angaben(a) != angaben(b) or i > j and _satz(pm[a["id"]], a, "befund") == _satz(pm[b["id"]], b, "befund")):
                weg.add(i)
                break
    for i in weg:
        alle[i]["doppelt"] = True
    return aus


def saetze(text):
    return _saetze(text)


def kandidat(texte, d=None):
    """Schneller Vorabtest: Nennt das Diktat überhaupt eine Pathologie der Bibliothek?"""
    d = d or daten()
    return any(_treffer_im(s, d) for t in texte for s in _saetze(t))


_TITEL = re.compile(r"schluck|kinematogra|(?:oe|ö)sophag", re.I)
_TITEL_NICHT = re.compile(r"magen|duoden|\bMDP\b|\bCT\b|\bMRT?\b|tomogra|sonogra|darm|abdomen|thorax", re.I)
_NUM = re.compile(r"^\s*\d{1,2}\.\s+(?=\D)")


def zustaendig(titel):
    """Schluckakt/Breischluck (Magen-Duodenum, CT, MR … nicht)."""
    return bool(_TITEL.search(titel or "")) and not _TITEL_NICHT.search(titel or "")


def in_abschnitt(zeilen, treffer, d=None):
    """Zeilen EINES Berichts (## Titel / ## Befund / ## Ergebnis) + Treffer → Zeilen. Ergebnis ohne Nummern: Bibliothekspunkte nach
    Rang, dann die übrigen; Normal-Ergebnis weg. Steht der Satz schon da (Grundlage), kommt er nicht doppelt."""
    d = d or daten()
    ei = next((i for i, z in enumerate(zeilen) if z.strip().lower().rstrip(":") == "## ergebnis"), len(zeilen))
    oben, unten = zeilen[:ei], zeilen[ei + 1:]
    kopf = 1 + next((i for i, z in enumerate(oben) if z.strip().lower().rstrip(":") == "## befund"), 0)
    warn = [z for z in oben[kopf:] if z.strip().startswith("⚠")]
    text = "\n".join(z for z in oben[kopf:] if not z.strip().startswith("⚠")).strip("\n")
    offen = [t for t in treffer if befundsatz(t, d) not in text]
    pkt = punkte(treffer, d)

    def norm(x):
        return " ".join(x.split()).rstrip(".").lower()
    schon = {norm(x) for x in pkt}
    alt = [_NUM.sub("", z.strip()) for z in unten if z.strip()]
    alt = [z for z in alt if not ergebnis_normal(z, d) and norm(z) not in schon]
    return oben[:kopf] + [einsetzen(text, offen, d) if offen else text] + warn + ["", "## Ergebnis"] + pkt + alt


def ergebnis_normal(zeile, d=None):
    return bool(re.match((d or daten())["ergebnis_normal"], zeile.strip()))


def passt(zeilen, treffer, d=None):
    """Hat dieser (von Hand geänderte) Befund zu jedem Treffer den Normalsatz, an dem der Bibliothekssatz hängt?"""
    d = d or daten()
    pm, text = {p["id"]: p for p in d["pathologien"]}, "\n".join(zeilen)
    return all(re.search(d["slots"][pm[t["id"]].get("ersetzt") or pm[t["id"]]["nach"]], text) for t in treffer)


def pruefzeilen(treffer, d=None):
    return _pruefzeilen(treffer, {p["id"]: p for p in (d or daten())["pathologien"]})


def erkennen(diktat, d=None):
    """→ [{id, satz, werte}] je diktierter Pathologie, die sicher verstanden ist (Diktat-Reihenfolge)."""
    return [t for x in lesen([diktat], d) for t in x["treffer"] if not t.get("doppelt")]


# ───────────────────────────────────────────── Sätze bauen ─────────────────────────────────────────────
def _fuellen(vorlage, w):
    def opt(m):
        teil = m.group(1)
        namen = PH.findall(teil)
        if any(not w.get(n.lower() if n[:1].isupper() else n) for n in namen):
            return ""
        return teil
    s = OPT.sub(opt, vorlage)
    s = PH.sub(lambda m: str(w.get(m.group(1).lower() if m.group(1)[:1].isupper() else m.group(1)) or ""), s)
    s = re.sub(r"\s+([.,)])", r"\1", re.sub(r"\s{2,}", " ", s)).strip()
    return s[:1].upper() + s[1:] if s else s


def _zusatz(p, satz):
    """Diktierte Zusätze; ab dem zweiten wird ein führendes „ mit “ zu „, “ (kein „… mit … mit …“)."""
    teile = [z[1] for z in p.get("zusatz", []) if re.search(z[0], satz, re.I)]
    return "".join(t if i == 0 or not t.startswith(" mit ") else ", " + t[5:] for i, t in enumerate(teile))


def _sonderwerte(p, t):
    """Pathologie-eigene Werte (Wortwahl je nach Diktat)."""
    w, s = dict(t["werte"]), t["satz"]
    w["zusatz"] = _fuellen(_zusatz(p, s), w) if p.get("zusatz") else ""
    if w["zusatz"] and not w["zusatz"].startswith((" ", ",")):
        w["zusatz"] = " " + w["zusatz"][:1].lower() + w["zusatz"][1:]
    pid = p["id"]
    if pid == "sphincter":
        verz = bool(re.search(r"verzögert|verspätet", s, re.I))
        ink = bool(re.search(r"inkomplett|unvollständig|nicht vollständig", s, re.I))
        w["oeffnung"] = " und ".join([x for x, j in (("verzögert", verz), ("inkomplett", ink)) if j])
        w["oeffnung_kurz"] = " und ".join([x for x, j in (("verzögerte", verz), ("inkomplette", ink)) if j])
        if w["oeffnung_kurz"]:
            w["oeffnung_kurz"] += " Öffnung"
    elif pid == "epiglottis":
        adj = [a for a, r in (("asymmetrische", r"asymmetr"), ("zeitverzögerte", r"verzögert"),
                              ("verminderte", r"vermindert|eingeschränkt|inkomplett"), ("fehlende", r"fehlend|keine kippung"))
               if re.search(r, s, re.I)]
        if re.search(r"nur bis (?:in |zur )?(?:die )?horizontale|bis (?:in )?die horizontale|bis zur horizontale", s, re.I):
            w["epiglottis_satz"] = w["epiglottis_erg"] = "Die Kippung der Epiglottis nur bis in die Horizontale."
        else:
            g = (w["grad"] + " ") if w.get("grad") and "zeitverzögerte" in adj else ""
            k = g + " und ".join(adj) + " Kippung der Epiglottis"
            if not ({"verminderte", "fehlende"} & set(adj)) and re.search(r"unter die horizontale", s, re.I):
                k += " unter die Horizontale"
            w["epiglottis_satz"] = w["epiglottis_erg"] = _fuellen(k + ".", {})
    elif pid == "pharyngozele":
        bds = w.get("seite") == "beidseits" or bool(re.search(r"pharyngozelen", s, re.I))
        n = "Pharyngozelen" if bds else "Pharyngozele"
        seite = " " + w["seite"] if w.get("seite") else ""
        w["zele_befund"] = f"Laterale {n}{seite}⟨ mit {{groesse}}⟩."
        w["zele_erg"] = ("⟨{grad_e} ⟩" if bds else "⟨{grad_e} ⟩") + f"laterale {n}{seite}."
    elif pid == "reflux":
        siphon = bool(re.search(r"siphon", s, re.I))
        liegen = bool(re.search(r"kopftief|provokation|pressen", s, re.I))
        rest = "⟨{grad_er} ⟩gastrooesophagealer Reflux⟨ bis ins {drittel} Oesophagusdrittel⟩"
        if siphon and not liegen:
            w["reflux_satz"] = ("Bei Kopftieflagerung sowie unter Provokation kein gastrooesophagealer Reflux nachweisbar, "
                                "jedoch im Rahmen des Wasser-Siphon-Tests ein " + rest + " erkennbar.")
            w["reflux_erg"] = "⟨{grad_er} ⟩gastrooesophagealer Reflux im Rahmen des Wasser-Siphon-Tests."
        elif siphon:
            w["reflux_satz"] = "Bei Kopftieflagerung, unter Provokation sowie im Rahmen des Wasser-Siphon-Tests " + rest + \
                               " nachweisbar."
            w["reflux_erg"] = "⟨{grad_er} ⟩gastrooesophagealer Reflux."
        else:
            w["reflux_satz"] = "Bei Kopftieflagerung sowie unter Provokation " + rest + " nachweisbar."
            w["reflux_erg"] = "⟨{grad_er} ⟩gastrooesophagealer Reflux."
    elif pid == "stenose":
        w["stenose_wort"] = "Striktur" if re.search(r"striktur", s, re.I) else "Stenose"
    elif pid == "oesophagitis":
        w["oesophagitis_wort"] = "Refluxoesophagitis" if re.search(r"reflux", s, re.I) else "Oesophagitis"
        w["relief"] = (" mit vergröbertem Schleimhautrelief als Zeichen einer " + w["oesophagitis_wort"]
                       if re.search(r"vergröbert|relief", s, re.I)
                       else ", glatt begrenzt, mit Zeichen einer " + w["oesophagitis_wort"])
    return w


def _satz(p, t, art):
    w = _sonderwerte(p, t)
    vorlage = p[art]
    if p["id"] == "sphincter" and not w.get("oeffnung"):
        vorlage = "⟨{grad_e} ⟩Dyskinesie des pharyngooesophagealen Sphincters."
    if p["id"] == "sphincter" and art == "ergebnis" and not re.search(r"dyskines", t["satz"], re.I) and w.get("oeffnung"):
        vorlage = "⟨{grad} ⟩" + w["oeffnung_kurz"] + " des pharyngooesophagealen Sphincters."
    # zweistufig: Sonder-Sätze enthalten selbst Platzhalter
    s = PH.sub(lambda m: w.get(m.group(1), m.group(0)) if m.group(1) in (
        "epiglottis_satz", "epiglottis_erg", "zele_befund", "zele_erg", "reflux_satz", "reflux_erg", "relief") else m.group(0),
        vorlage)
    return _fuellen(s, w)


def _pruefzeilen(treffer, pmap):
    aus = []
    for t in treffer:
        p = pmap[t["id"]]
        if p.get("unklar_ohne") == "lage" and not t["werte"].get("lage_en"):
            aus.append(f"Schluckakt: „{p['name']}“ diktiert, Lage unklar – bitte prüfen")
    return aus


def punkte(treffer, d=None):
    """Ergebnis-Punkte der Bibliothek nach Rang, dann Diktat-Reihenfolge (ohne Nummern)."""
    pmap = {p["id"]: p for p in (d or daten())["pathologien"]}
    return list(dict.fromkeys(_satz(pmap[t["id"]], t, "ergebnis") for t in sorted(treffer, key=lambda t: pmap[t["id"]]["rang"])))


def befundsatz(t, d=None):
    return _satz(next(p for p in (d or daten())["pathologien"] if p["id"] == t["id"]), t, "befund")


def einsetzen(body, treffer, d=None):
    """Bibliothekssätze an ihre Stelle im Befundtext (Normalsatz ersetzen bzw. danach einfügen). Titelzeilen/übrige Sätze bleiben."""
    d = d or daten()
    pmap = {p["id"]: p for p in d["pathologien"]}
    slots = {k: re.compile(v) for k, v in d["slots"].items()}
    folge = {id(t): i for i, t in enumerate(treffer)}
    # je Slot: Ersatz (bester Rang) + Zusätze danach
    ersatz, dazu = {}, {}
    for t in sorted(treffer, key=lambda t: pmap[t["id"]]["rang"]):
        p = pmap[t["id"]]
        if p.get("ersetzt") and p["ersetzt"] not in ersatz:
            ersatz[p["ersetzt"]] = t
        else:
            dazu.setdefault(p.get("ersetzt") or p["nach"], []).append(t)
    for k in dazu:
        dazu[k].sort(key=lambda t: folge[id(t)])
    streichen = {sl for t in treffer for sl in pmap[t["id"]].get("streicht", [])} - set(ersatz)
    hernie = any(t["id"] == "hiatushernie" for t in treffer)
    neu = body
    offen = []      # Sätze zu Normalsätzen, die diese Vorlage nicht hat → vor den nächsten vorhandenen Normalsatz
    for slot in d["slots"]:
        m = slots[slot].search(neu)
        hier = slot in ersatz or slot in dazu
        saetze = [_satz(pmap[t["id"]], t, "befund") for t in dazu.get(slot, [])]
        if not m:
            if hier:
                offen += ([_satz(pmap[ersatz[slot]["id"]], ersatz[slot], "befund")] if slot in ersatz else []) + saetze
            continue
        if not hier and not offen and slot not in streichen and not (hernie and slot == "reflux"):
            continue
        alt = m.group(0)
        if slot in streichen:
            alt = ""
        elif slot in ersatz:
            alt = _satz(pmap[ersatz[slot]["id"]], ersatz[slot], "befund")
        elif any(pmap[t["id"]].get("uebrig") for t in dazu.get(slot, [])) and slot in d.get("uebrig", {}):
            a, b = d["uebrig"][slot]
            alt = alt.replace(a, b)
        if hernie:                             # „Im Liegen keine Hiatushernie, kein … Reflux.“ neben der diktierten Hernie
            alt = alt.replace("keine Hiatushernie, kein", "kein")
        neu = neu[:m.start()] + " ".join(x for x in offen + [alt] + saetze if x) + neu[m.end():]
        offen = []
    if offen:
        neu = neu.rstrip() + " " + " ".join(offen)
    return "\n".join(re.sub(r"  +", " ", z).strip() for z in neu.split("\n")) if neu != body else body


def anwenden(body, ergebnis, diktat, d=None, erzwingen=False):
    """Normalvorlage (body, ergebnis) + Diktat → {"body", "ergebnis", "pruefzeilen", "treffer", "rest"}; rest = diktierte Sätze, die
    wörtlich bleiben (setzt der Aufrufer ein). None, wenn die Bibliothek abgeschaltet ist (aktiv=false) und nicht erzwungen wird."""
    d = d or daten()
    if not (erzwingen or aktiv(d)):
        return None
    gelesen = lesen([diktat], d)[0]
    treffer = [t for t in gelesen["treffer"] if not t.get("doppelt")]
    if not treffer:
        return {"body": body, "ergebnis": ergebnis, "pruefzeilen": [], "treffer": [], "rest": diktat}
    pkt = punkte(treffer, d)
    erg = pkt[0] if len(pkt) == 1 else "\n".join(f"{i}. {x}" for i, x in enumerate(pkt, 1))
    return {"body": einsetzen(body, treffer, d), "ergebnis": erg, "pruefzeilen": _pruefzeilen(treffer, {p["id"]: p for p in d["pathologien"]}),
            "treffer": [t["id"] for t in treffer], "rest": gelesen["rest"]}
