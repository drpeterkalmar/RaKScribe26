r"""Fehlhör-Liste lernt nachts (kaiscribe-fehlhoer-lernen-n1, Peter 06.12.2026: „Ja. Beides“) – der reine Rechenteil.

Läuft auf der Automaten-VM (vm_sammeln.py, Texte bleiben dort) und am Hetzner (nacht.py, nur Wortpaare/Zähler):
  1. je KaiScribe-Diktat: Chirp-Rohtext (Lauf-Datei stt_roh, nach der AKTUELLEN Fehlhör-Liste) ↔ vidierter Endtext
     (CAS, nur lesen; liegt in lernen.db der KaiScribe-Lernschleife) – Wortausrichtung, nur kurze, ähnlich klingende
     Ersetzungen (≤ 3 Wörter, keine Flexion/Schreibvariante, kein eingefügter Vorlagentext).
  2. Kandidat = gleiche Ersetzung in ≥ 2 verschiedenen Diktaten (je Kürzel und gesamt gezählt).
  3. auto nur, wenn eindeutig: genau ein Ziel, kein Gegenbeleg, kein Konflikt mit bestehenden Regeln, keine Seite,
     Zahl/Grad/Wirbelhöhe, Verneinung, Maßeinheit, nichts „schärfer“, kein korrekt erkanntes Fachwort, Urteil
     „Fehlhörer“ (Sonnet, maskiert). Sonst hint (nie ersetzen, nur rote Prüfzeile) – oder gar nicht.
  4. Rückfall: gelernte Regel, nach der der Endtext in ≥ 2 Diktaten wieder abweicht → auto wird hint, hint fällt weg.
Nur Standardbibliothek, Python ≥ 3.9.
"""
from __future__ import annotations

import datetime as _dt
import difflib
import json
import re
from collections import Counter, defaultdict

VERSION = "1.0.0"
MIN_DIKTATE = 2          # Regel 2: gleiche Ersetzung in ≥ 2 verschiedenen Diktaten
MAX_WOERTER = 3          # Phrasen bis 3 Wörter je Seite
MIN_AEHNLICH = 0.55      # Zeichen-Ähnlichkeit gehört ↔ gemeint (klingt ähnlich)
MAX_NEU_AUTO = 10        # Sicherung je Nacht
MAX_NEU_HINT = 20
QUELLE = "auto-lernen"
KONTEXT = 6              # Wörter links/rechts im (maskierten) Kontext für das Urteil

WORT = re.compile(r"[0-9A-Za-zÄÖÜäöüßÉéÈèÀàÂâÊêÎîÔôÛûÇç]+(?:[-'][0-9A-Za-zÄÖÜäöüßÉéÈèÀàÂâÊêÎîÔôÛûÇç]+)*")

# ── Regel 3: was nie auto wird ──────────────────────────────────────────────────────────────────────────────────────
SEITE = re.compile(r"^(?:links\w*|rechts\w*|linke[nmrs]?|rechte[nmrs]?|li|re|bds|bdsts|beidseit\w*|bilateral\w*|"
                   r"ipsilateral\w*|kontralateral\w*|contralateral\w*|einseitig\w*|seitengleich\w*|seitenge\w*)$")
ZAHLWORT = re.compile(r"^(?:null|eins|zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn|elf|zwölf|zwanzig|dreißig|hundert|"
                      r"tausend|erste[nmrs]?|zweite[nmrs]?|dritte[nmrs]?|vierte[nmrs]?|fünfte[nmrs]?|sechste[nmrs]?|"
                      r"siebte[nmrs]?|achte[nmrs]?|neunte[nmrs]?|zehnte[nmrs]?|halb\w*|doppelt\w*|einfach|zweifach|"
                      r"dreifach|i|ii|iii|iv|v|vi|vii|viii|ix|x|xi|xii)$")
GRAD = re.compile(r"^(?:grad\w*|stadium|stadien|typ|typs|birads|bi-rads|acr|tossy|rockwood|kellgren|lawrence|weber|"
                  r"garden|neer|salter|harris|frykman|ao|score|stufe|klasse|hwk|bwk|lwk|hws|bws|lws|"
                  r"(?:c|th|t|l|s|d|hw|bw|lw)\d+.*|segment\w*)$")
VERNEINUNG = re.compile(r"^(?:kein|keine[nmrs]?|ohne|nicht|nie|niemals|weder|nichts|ausgeschlossen|fehlend\w*|"
                        r"negativ\w*|frei|los)$")
EINHEIT = re.compile(r"^(?:mm|cm|dm|m|km|ml|l|dl|cl|kg|g|mg|µg|ug|prozent|millimeter|zentimeter|meter|milliliter|liter|"
                     r"msv|sv|gy|hu|kv|mas|sd|sekunde\w*|minute\w*|stunde\w*|jahr\w*|monat\w*|woche\w*|tag\w*|°|%)$")
SCHAERFER = ("fraktur", "frakturen", "ruptur", "luxation", "karzinom", "malign", "metasta", "tumor", "neoplas", "abszess",
             "thromb", "embol", "nekros", "ischäm", "infarkt", "blutung", "hämatom", "erguss", "ödem", "stenose",
             "hochgradig", "ausgeprägt", "massiv", "schwer", "deutlich", "fortgeschritten", "verdacht", "suspekt",
             "pathologisch", "auffällig", "osteolys", "destru", "entzünd", "itis", "arthrose", "chondrose", "spondylose")
GRUND_TEXT = {"seite": "Seitenangabe", "zahl": "Zahl/Grad/Wirbelhöhe", "verneinung": "Verneinung",
              "einheit": "Maßeinheit", "schaerfer": "könnte medizinisch schärfer machen", "mehrdeutig": "mehrere Ziele",
              "gegenbeleg": "gehörtes Wort blieb anderswo stehen", "konflikt": "Konflikt mit bestehender Regel",
              "fachwort": "gehörtes Wort ist selbst ein Fachwort", "kurz": "zu kurz", "urteil": "Urteil nicht eindeutig",
              "getrennt": "nur Getrennt-/Zusammenschreibung"}


def jetzt_datum():
    return _dt.date.today().isoformat()


# ── Text → Wörter ────────────────────────────────────────────────────────────────────────────────────────────────────
def woerter(text):
    """Wörter (mit Original-Schreibweise). Markdown-Zeichen/Überschriften-Rauten fallen weg (nur WORT-Treffer)."""
    return WORT.findall(str(text or ""))


def _low(w):
    return w.lower()


# Chirp schreibt diktierte Satzzeichen/Befehle und Fülllaute als Wörter („Punkt“, „Komma“, „neue Zeile“, „äh“) – die
# stehen nie im Endtext und zerreißen sonst die Ausrichtung. Nur alleinstehende Wörter (Druckpunkt bleibt).
_GESPROCHEN = re.compile(r"(?<![\wÄÖÜäöüß-])(?:neue[rs]?\s+(?:zeile|absatz)|nächste[rs]?\s+(?:zeile|absatz)|klammer\s+(?:auf|zu)|"
                         r"punkt|komma|doppelpunkt|strichpunkt|semikolon|absatz|fragezeichen|ausrufezeichen|schrägstrich|"
                         r"bindestrich|ähm|äh|öhm|öh|ähem|hmm|hm)(?![\wÄÖÜäöüß-])", re.IGNORECASE)


def bereinigen(stt):
    """Chirp-Text ohne gesprochene Satzzeichen/Füllwörter (für die Ausrichtung)."""
    return re.sub(r"\s+", " ", _GESPROCHEN.sub(" ", str(stt or ""))).strip()


def _norm_schreib(s):
    """Schreibvarianten gleich machen (Klavikula/Clavicula, Rezessus/Recessus, Ödem/Oedem, Bindestrich, ph/f, th/t, y/i)."""
    s = s.lower().replace("-", "").replace(" ", "")
    for a, b in (("ae", "ä"), ("oe", "ö"), ("ue", "ü"), ("ph", "f"), ("th", "t"), ("rh", "r"), ("y", "i"), ("c", "k"),
                 ("z", "k"), ("ss", "ß"), ("kk", "k")):
        s = s.replace(a, b)
    return s


def flexion(a, b):
    """Nur andere Endung (regelrechte → regelrechter, Sehne → Sehnen)? Gilt nicht als Verhörer (Grammatik der KI)."""
    a, b = a.lower(), b.lower()
    if a == b:
        return True
    n = 0
    while n < min(len(a), len(b)) and a[n] == b[n]:
        n += 1
    return min(len(a), len(b)) >= 4 and max(len(a), len(b)) - n <= 3 and n >= max(len(a), len(b)) - 3


def _erweitert(a, b):
    """Ein Teil steckt vollständig am Anfang/Ende des anderen (Schulter/Schultergelenk, Untersuchung/Voruntersuchung,
    Coxarthrosezeichen/Coxarthrose) → Erweiterung/Kürzung durch Vorlage oder KI."""
    k, l = (a, b) if len(a) <= len(b) else (b, a)
    return len(k) >= 4 and k != l and (l.startswith(k) or l.endswith(k))


def aehnlich(a, b):
    return difflib.SequenceMatcher(None, a.lower(), b.lower(), autojunk=False).ratio()


def ersetzungen(stt, final):
    """Ausrichtung stt → final; liefert je kurzer, ähnlich klingender Ersetzung
    {hear, mean, i, j, art} (hear/mean = Original-Wörter mit Leerzeichen; i/j = Wortposition in stt/final)."""
    q, z = woerter(bereinigen(stt)), woerter(final)
    ql, zl = [_low(w) for w in q], [_low(w) for w in z]
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ql, zl, autojunk=False).get_opcodes():
        if op != "replace" or not (1 <= i2 - i1 <= MAX_WOERTER) or not (1 <= j2 - j1 <= MAX_WOERTER):
            continue
        a, b = " ".join(q[i1:i2]), " ".join(z[j1:j2])
        aj, bj = a.lower().replace(" ", ""), b.lower().replace(" ", "")
        if len(aj) < 3 or len(bj) < 3:
            continue
        if aj.replace("-", "") == bj.replace("-", ""):
            if i2 - i1 > 1 and j2 - j1 == 1 and "-" not in b:     # Chirp trennt ein Fachwort („Supra spinatus“)
                out.append({"hear": a, "mean": b, "i": i1, "j": j1, "art": "getrennt"})
            continue                                                # sonst nur Bindestrich/Leerzeichen → Schreibweise
        if _norm_schreib(a) == _norm_schreib(b):
            continue                                                # lateinisch/deutsch, Umlaut-Umschrift
        if i2 - i1 == 1 and j2 - j1 == 1 and flexion(a, b):
            continue
        if _erweitert(aj, bj):
            continue                                                # Schulter → Schultergelenk: Vorlage/KI, kein Verhörer
        if aehnlich(aj, bj) < MIN_AEHNLICH:
            continue                                                # Umformulierung/Vorlagentext, kein Verhörer
        out.append({"hear": a, "mean": b, "i": i1, "j": j1, "art": "ersetzt"})
    return out


def behalten(stt, final, hear):
    """Steht die gehörte Wortfolge in stt an einer Stelle, die im Endtext unverändert blieb (Gegenbeleg)?"""
    q, z = [_low(w) for w in woerter(stt)], [_low(w) for w in woerter(final)]
    h = [_low(w) for w in woerter(hear)]
    if not h:
        return False
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, q, z, autojunk=False).get_opcodes():
        if op != "equal":
            continue
        for k in range(i1, i2 - len(h) + 1):
            if q[k:k + len(h)] == h:
                return True
    return False


def kontext(text, pos, n, breite=KONTEXT):
    w = woerter(text)
    return " ".join(w[max(0, pos - breite):pos]), " ".join(w[pos:pos + n]), " ".join(w[pos + n:pos + n + breite])


# ── Kandidaten über alle Diktate ─────────────────────────────────────────────────────────────────────────────────────
def kandidaten(paare, min_diktate=MIN_DIKTATE, maske=None):
    """paare: [{nr, kuerzel, stt (nach aktueller Liste), final}] → Liste Kandidaten
    {hear, mean, n, kuerzel{kp:n}, formen_hear, formen_mean, ziele{mean_l:n}, gegen, art, kontexte[…]}.
    maske(text) → maskierter Text (Namen/Ziffern raus) für die Kontexte (nur die verlassen die VM)."""
    treffer = defaultdict(list)       # (hear_l, mean_l) → [(nr, kuerzel, e, paar)]
    paare = [dict(p, stt=bereinigen(p["stt"])) for p in paare]
    for p in paare:
        gesehen = set()
        for e in ersetzungen(p["stt"], p["final"]):
            k = (e["hear"].lower(), e["mean"].lower())
            if k in gesehen:
                continue
            gesehen.add(k)
            treffer[k].append((p["nr"], p.get("kuerzel") or "?", e, p))
    ziele = defaultdict(Counter)      # hear_l → {mean_l: Diktate}
    for (h, m), lst in treffer.items():
        ziele[h][m] = len({t[0] for t in lst})
    out = []
    for (h, m), lst in treffer.items():
        nrs = {t[0] for t in lst}
        if len(nrs) < min_diktate:
            continue
        kz = Counter()
        for nr in nrs:
            kz[next(t[1] for t in lst if t[0] == nr)] += 1
        gegen = sum(1 for p in paare if p["nr"] not in nrs and behalten(p["stt"], p["final"], h))
        kontexte = []
        for nr, _k, e, p in lst[:3]:
            l1, mitte, r1 = kontext(p["stt"], e["i"], len(woerter(e["hear"])))
            l2, mitte2, r2 = kontext(p["final"], e["j"], len(woerter(e["mean"])))
            k1 = {"gehoert": f"{l1} [[{mitte}]] {r1}".strip(), "endtext": f"{l2} [[{mitte2}]] {r2}".strip()}
            if maske:
                k1 = {a: maske(b) for a, b in k1.items()}
            kontexte.append(k1)
        out.append({"hear": h, "mean": m, "n": len(nrs), "kuerzel": dict(sorted(kz.items())),
                    "formen_hear": Counter(t[2]["hear"] for t in lst).most_common(1)[0][0],
                    "formen_mean": Counter(t[2]["mean"] for t in lst).most_common(1)[0][0],
                    "ziele": dict(ziele[h]), "gegen": gegen, "art": lst[0][2]["art"], "kontexte": kontexte})
    out.sort(key=lambda c: (-c["n"], c["hear"]))
    return out


# ── Regel 3: Einordnung ──────────────────────────────────────────────────────────────────────────────────────────────
def _tok(s):
    return [_low(w) for w in woerter(s)]


def gruende(kand, regeln=None, fachwoerter=frozenset(), keep_faelle=()):
    """Warum NICHT auto? → Liste Gründe (leer = auto möglich, Urteil vorausgesetzt)."""
    h, m = kand["hear"], kand["mean"]
    th, tm = _tok(h), _tok(m)
    g = []
    alle = th + tm
    if any(SEITE.match(w) for w in alle):
        g.append("seite")
    if any(re.search(r"\d", w) or ZAHLWORT.match(w) or GRAD.match(w) for w in alle):
        g.append("zahl")
    if any(VERNEINUNG.match(w) for w in alle) or _un_wechsel(th, tm) or _frei_los_wechsel(h, m):
        g.append("verneinung")
    if any(EINHEIT.match(w) for w in alle) or re.search(r"[°%]", h + m):
        g.append("einheit")
    hl, ml = h.lower(), m.lower()
    if any(s in ml and s not in hl for s in SCHAERFER):
        g.append("schaerfer")
    if len([z for z, n in (kand.get("ziele") or {}).items() if n >= 1]) > 1:
        g.append("mehrdeutig")
    if kand.get("gegen"):
        g.append("gegenbeleg")
    if regeln is not None and konflikt(kand, regeln, keep_faelle):
        g.append("konflikt")
    if hl in fachwoerter or (len(th) == 1 and th[0] in fachwoerter):
        g.append("fachwort")
    if len(hl.replace(" ", "")) < 4:
        g.append("kurz")
    return g


def _un_wechsel(th, tm):
    for a in th:
        for b in tm:
            if (a.startswith("un") and a[2:] == b) or (b.startswith("un") and b[2:] == a):
                return True
            if (a.startswith("nicht") and a[5:].lstrip("-") == b) or (b.startswith("nicht") and b[5:].lstrip("-") == a):
                return True
    return False


def _frei_los_wechsel(h, m):
    h, m = h.lower(), m.lower()
    return any(h.endswith(s) != m.endswith(s) for s in ("frei", "los", "losigkeit"))


def _rx(r, h):
    core = h if r.get("regex") else r"\s+".join(re.escape(t) for t in h.strip().split())
    return re.compile(r"(?<!\w)(?:" + core + r")(?!\w)", re.IGNORECASE)


def konflikt(kand, regeln, keep_faelle=()):
    """Kollidiert die neue Regel mit der bestehenden Liste?
    – gleiche gehörte Form schon in einer Regel (anderes Ziel/Modus) · Ziel einer Regel = neue gehörte Form (Rückweg)
    – neue Regel träfe den Zieltext einer bestehenden Regel · eine bestehende Regel träfe die neue gehörte Form oder das
      neue Ziel · ein keep-Testfall würde verändert."""
    h, m = kand["hear"], kand["mean"]
    neu = _rx({}, h)
    for r in regeln:
        for hh in r.get("hear", []):
            try:
                rx = _rx(r, hh)
            except re.error:
                continue
            if rx.search(h) or rx.search(m):
                return True
        mean = re.sub(r"\$\d", "", str(r.get("mean", "")))
        if neu.search(mean) or mean.lower() == h.lower():
            return True
    for c in keep_faelle:
        if neu.search(c.get("in", "")):
            return True
    return False


def einordnen(kand, urteil, regeln, fachwoerter=frozenset(), keep_faelle=()):
    """→ ("auto"|"hint"|None, gründe). urteil: "fehlhoerer" | "unklar" | "inhaltlich" | "schreibweise" | None.
    inhaltlich/schreibweise → None (nicht aufnehmen). Ohne Urteil (None) → None (nächste Nacht wieder)."""
    if urteil in ("inhaltlich", "schreibweise") or urteil is None:
        return None, [urteil or "kein_urteil"]
    if kand.get("gegen", 0) >= kand.get("n", 0):
        return None, ["meist_richtig"]          # gehörtes Wort blieb öfter stehen als es korrigiert wurde
    if not unterscheidbar(kand["hear"]):
        return None, ["nicht_unterscheidbar"]   # „bis 1“, „zweite“: Prüfzeile käme bei fast jedem Diktat
    g = gruende(kand, regeln, fachwoerter, keep_faelle)
    if "konflikt" in g and any(r for r in regeln if any(x.lower() == kand["hear"] for x in r.get("hear", [])) and
                               str(r.get("mean", "")).lower() == kand["mean"]):
        return None, ["schon_in_liste"]
    if urteil != "fehlhoerer":
        g.append("urteil")
    return ("hint" if g else "auto"), g


# ── Rückfall (Regel 5) ───────────────────────────────────────────────────────────────────────────────────────────────
_ALLTAG = frozenset("""und oder aber auch noch nur sehr mehr weniger etwas eine einer einen einem eines der die das den dem
des ein bis von vom zum zur mit bei nach über unter ohne sich ist sind wird werden wurde zeigt zeigen sowie erste zweite
dritte vierte fünfte weitere weiterer weiteres weiteren andere anderer anderen gleich gleiche gering geringe geringer
leicht leichte mäßig mäßige deutlich deutliche zentral zentrale links rechts beidseits""".split())


def unterscheidbar(hear):
    """Taugt die gehörte Form als Auslöser? Mindestens ein Wort mit ≥ 5 Buchstaben, das kein Allerweltswort ist."""
    return any(len(w) >= 5 and not re.search(r"\d", w) and w.lower() not in _ALLTAG for w in woerter(hear))


def gelernt_am(r):
    s = str(r.get("source") or "")
    m = re.match(QUELLE + r" (\d{4}-\d\d-\d\d)", s)
    return m.group(1) if m else None


def rueckfall(paare, daten, anwenden):
    """paare: [{nr, erst_datum (JJJJ-MM-TT), stt_roh, final}]; daten = aktuelle Liste; anwenden(text, regeln) wendet
    auto-Regeln an. Zählt je gelernter Regel (source „auto-lernen …“) nur Diktate NACH dem Lerntag:
      auto: Regel griff, Endtext weicht an der Stelle wieder ab → „rueckfall“
      hint: gehörter Text stand im Diktat und blieb im Endtext stehen → „unnoetig“; zum Ziel geändert → „bestaetigt“.
    → {index: {"art": mode, "rueckfall": n, "unnoetig": n, "bestaetigt": n}}"""
    regeln = daten.get("rules", [])
    out = {}
    for idx, r in enumerate(regeln):
        tag = gelernt_am(r)
        if not tag or r.get("mode") not in ("auto", "hint"):
            continue
        z = {"art": r["mode"], "rueckfall": 0, "unnoetig": 0, "bestaetigt": 0}
        for p in paare:
            if (p.get("erst_datum") or "") <= tag:
                continue
            if r["mode"] == "auto":
                ohne = anwenden(p["stt_roh"], [x for k, x in enumerate(regeln) if k != idx])
                if not any(_rx(r, h).search(ohne) for h in r["hear"]):
                    continue
                mit = bereinigen(anwenden(p["stt_roh"], regeln))
                if not behalten(mit, p["final"], r["mean"]):
                    z["rueckfall"] += 1
            else:
                mit = bereinigen(anwenden(p["stt_roh"], regeln))
                if not any(_rx(r, h).search(mit) for h in r["hear"]):
                    continue
                if any(behalten(mit, p["final"], h) for h in r["hear"]):
                    z["unnoetig"] += 1
                elif re.search(r"(?<!\w)" + re.escape(r["mean"].lower()) + r"(?!\w)", p["final"].lower()):
                    z["bestaetigt"] += 1
        out[idx] = z
    return out


# ── Einbau in misheard_words.json (am Hetzner) ───────────────────────────────────────────────────────────────────────
def naechste_version(alt, datum=None):
    datum = datum or jetzt_datum()
    alt = str(alt or "")
    if alt.startswith(datum) and len(alt) == len(datum) + 1 and alt[-1].isalpha() and alt[-1] < "z":
        return datum + chr(ord(alt[-1]) + 1)
    v = datum + "a"
    return v if v > alt else alt + "a"


def einbauen(daten, neu, rueck, datum=None):
    """daten = misheard_words.json (dict, wird nicht verändert) · neu = [{kand, mode, gruende, urteil}] · rueck =
    rueckfall()-Ergebnis. → (neue_daten, protokoll[Zeilen], aenderungen{"neu_auto","neu_hint","auf_hint","entfernt"})."""
    datum = datum or jetzt_datum()
    d = json.loads(json.dumps(daten, ensure_ascii=False))
    regeln = d["rules"]
    prot, zahl = [], {"neu_auto": 0, "neu_hint": 0, "auf_hint": 0, "entfernt": 0}
    weg = set()
    for idx, z in sorted(rueck.items()):
        r = regeln[idx]
        if z["art"] == "auto" and z["rueckfall"] >= 2:
            r["mode"] = "hint"
            r["source"] = f"{r.get('source', '')}; Rückfall {datum} ({z['rueckfall']}×) → hint"
            zahl["auf_hint"] += 1
            prot.append(f"- auf hint (Rückfall {z['rueckfall']}×): „{' / '.join(r['hear'])}“ → „{r['mean']}“")
        elif z["art"] == "hint" and z["unnoetig"] >= 2 and not z["bestaetigt"]:
            weg.add(idx)
            zahl["entfernt"] += 1
            prot.append(f"- entfernt (hint {z['unnoetig']}× unnötig): „{' / '.join(r['hear'])}“ → „{r['mean']}“")
    if weg:
        d["rules"] = regeln = [r for k, r in enumerate(regeln) if k not in weg]
    vorhanden = {(h.lower(), str(r.get("mean", "")).lower()) for r in regeln for h in r.get("hear", [])}
    n_auto = n_hint = 0
    for x in neu:
        k, mode = x["kand"], x["mode"]
        if (k["hear"], k["mean"]) in vorhanden or mode not in ("auto", "hint"):
            continue
        if mode == "auto" and n_auto >= MAX_NEU_AUTO or mode == "hint" and n_hint >= MAX_NEU_HINT:
            continue
        kz = "/".join(sorted(k.get("kuerzel") or {})) or "?"
        mean = k.get("formen_mean") or k["mean"]
        if mode == "hint":
            andere = [z for z in (k.get("ziele") or {}) if z != k["mean"]]
            mean_show = mean + (" oder " + " oder ".join(andere) if andere else "")
        regel = {"hear": [k.get("formen_hear") or k["hear"]], "mean": mean, "mode": mode,
                 "source": f"{QUELLE} {datum} ({k['n']}×, {kz})",
                 "lernen": {"datum": datum, "n": k["n"], "kuerzel": k.get("kuerzel") or {}, "urteil": x.get("urteil"),
                            "gruende": x.get("gruende") or []}}
        if mode == "hint" and mean_show != mean:
            regel["mean_show"] = mean_show
        regeln.append(regel)
        vorhanden.add((k["hear"], k["mean"]))
        if mode == "auto":
            n_auto += 1
        else:
            n_hint += 1
        g = ", ".join(GRUND_TEXT.get(y, y) for y in x.get("gruende") or [])
        prot.append(f"- neu {mode}: „{regel['hear'][0]}“ → „{regel.get('mean_show') or mean}“ ({k['n']}×, {kz}"
                    + (f"; {g}" if g else "") + ")")
    zahl["neu_auto"], zahl["neu_hint"] = n_auto, n_hint
    if any(zahl.values()):
        d["version"] = naechste_version(daten.get("version"), datum)
    return d, prot, zahl


def testfaelle_ergaenzen(tests, neue_daten, alt_daten):
    """Für jede neu gelernte auto-Regel einen Testfall (in = gehört, out = gemeint) in misheard_tests.json – so prüft
    das Gate jede Nacht Python UND TypeScript. → neue tests (dict)."""
    t = json.loads(json.dumps(tests, ensure_ascii=False))
    alt = {(tuple(r.get("hear", [])), r.get("mean"), r.get("mode")) for r in alt_daten.get("rules", [])}
    da = {c.get("in") for c in t["cases"]}
    for r in neue_daten.get("rules", []):
        if r.get("mode") != "auto" or not gelernt_am(r) or (tuple(r["hear"]), r["mean"], "auto") in alt:
            continue
        ein = f"Befund: {r['hear'][0]} ."
        if ein not in da:
            t["cases"].append({"in": ein, "out": f"Befund: {r['mean']} .", "quelle": r["source"]})
    return t


def schreiben_json(pfad, d):
    """Format wie im Repo: indent=1, ensure_ascii=False, \\n am Ende (sonst wird der Diff zur Neuformatierung)."""
    with open(pfad, "w", encoding="utf-8") as f:
        f.write(json.dumps(d, ensure_ascii=False, indent=1) + "\n")


def fuer_x(daten, hint_erlaubt):
    """Liste für X: (neben KaiScribe.exe). Kennt die EXE an den PCs mode 'hint' noch nicht (Logzeile fehlt), fallen hint-
    Regeln weg – sonst stünden sie im Nur-Text-Call-0 unter „automatisch korrigieren“."""
    if hint_erlaubt:
        return daten
    d = dict(daten)
    d["rules"] = [r for r in daten.get("rules", []) if r.get("mode") != "hint"]
    return d
