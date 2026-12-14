r"""Wertung für den stillen Mitlauf Gemini Transcribe 1 neben Chirp (kaiscribe-transcribe1-mitlauf-n1, 14.12.2026).

Reine Funktionen, nur Standardbibliothek: läuft auf der Automaten-VM (neben t1_mitlauf.py hochgeladen) und in den
Offline-Tests (tests/offline/test_transcribe1_mitlauf.py). Kennzahlen wie tools/stt_mistral/voxtral_ab.bewerte
(WER, Fachwort, Zahlen, Verneinung, Seite), Zahlen zusätzlich mit Wirbelhöhen (C/Th/L/S + Ziffer).

Endtext eingrenzen: Der vidierte Brief ist redigiert (KaiScribe-Formulierung, Gerüst, Vorlagen). Gewertet werden nur die
Endtext-Wörter, die IRGENDEINE Hörung (Chirp oder Transcribe 1) an ihrer Stelle trifft oder kurz ersetzt (eingrenzen) –
für alle Hörungen dasselbe Stück. Ausschlaggebend ist der ABSTAND zwischen Chirp und
Transcribe 1 am selben Fall, nicht die absolute WER.
"""
import difflib
import re

NEG = re.compile(r"\b(kein\w*|nicht|ohne|negativ)\b", re.I)
SEITE = re.compile(r"\b(rechts\w*|links\w*|rechte\w*|linke\w*|beidseit\w*)\b", re.I)
QUELLEN = ("chirp", "t1", "t1_sm")
NAMEN = {"chirp": "Chirp (Produktion)", "t1": "Transcribe 1 + Chirp-Liste", "t1_sm": "Transcribe 1 + Liste inkl. SM",
         "t1_mittel": "Transcribe 1 + Spezialliste 300", "t1_gross": "Transcribe 1 + Spezialliste 1000",
         "t1_echt": "Transcribe 1 im Echtbetrieb (Spezialliste 300)"}


def norm(t):
    t = (t or "").lower().replace("ä", "a").replace("ö", "o").replace("ü", "u").replace("ß", "ss")
    t = re.sub(r"\{(\w+)\}", r"\1", t)            # chirp-Marker {Punkt} → punkt
    t = re.sub(r"(\d),(\d)", r"\1k\2", t)          # 9,5 bleibt ein Wort
    t = re.sub(r"\b(th|c|l|s)\s+(\d{1,2})\b", r"\1\2", t)   # „Th 4“ ≡ „Th4“
    t = t.replace("°", " grad ")
    return re.sub(r"[^\w\s]", " ", t).split()


BEFEHL = re.compile(r"\{\w+\}|\b(?:neue|nächste|naechste)\s+zeile\b|\bklammer\s+(?:auf|zu)\b|"
                    r"\b(?:punkt|komma|doppelpunkt|strichpunkt|semikolon|absatz|fragezeichen|ausrufezeichen)\b", re.I)


def ohne_befehle(t):
    """Gesprochene Diktier-Befehle („Punkt“, {Punkt}, „neue Zeile“, „Absatz“) aus einer Hörung entfernen – Chirp liefert sie
    als Wörter/Marker, Transcribe 1 meist als Satzzeichen; im Endtext stehen sie nie. Gilt für jede Hörung gleich."""
    return BEFEHL.sub(" ", t or "")


def lev(a, b):
    """Levenshtein auf Wortlisten."""
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i] + [0] * len(b)
        for j, y in enumerate(b, 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y))
        prev = cur
    return prev[-1]


def eingrenzen(ref_w, hyps_w, max_ersatz=4):
    """Endtext-Wörter → sortierte Indizes des diktierten Teils: Wörter, die mindestens eine Hörung an ihrer Stelle trifft
    (gleich) oder kurz ersetzt (≤ max_ersatz Wörter je Seite = Hörfehler). Was KEINE Hörung trifft (Vorlagen-/Gerüst-Text,
    KaiScribe-Formulierung, Kopf/Unterschrift), fällt weg – für alle Hörungen dasselbe Stück. Ohne Treffer → None."""
    behalten = set()
    for h in hyps_w:
        if not h:
            continue
        ops = difflib.SequenceMatcher(None, ref_w, h, autojunk=False).get_opcodes()
        if not any(op == "equal" and i2 - i1 >= 2 for op, i1, i2, _j1, _j2 in ops):
            continue
        for op, i1, i2, j1, j2 in ops:
            if op == "equal" or (op == "replace" and i2 - i1 <= max_ersatz and j2 - j1 <= max_ersatz):
                behalten.update(range(i1, i2))
    return sorted(behalten) or None


def stueck(final, hyps):
    """Endtext → eingegrenzte Wortliste (diktierter Teil) und Gesamtlänge; None ohne Treffer."""
    ref_all = norm(final)
    idx = eingrenzen(ref_all, [norm(ohne_befehle(t)) for t in hyps.values() if t])
    return (None, len(ref_all)) if idx is None else ([ref_all[i] for i in idx], len(ref_all))


def zahlen(woerter):
    return [w for w in woerter if re.fullmatch(r"(?:th|c|l|s)\d{1,2}|\d+(?:k\d+)?", w)]


def _treffer(r, h):
    return sum(min(r.count(x), h.count(x)) for x in set(r)), len(r)


def fachwoerter_in(ref_txt, liste_norm):
    return [p for p in liste_norm if p and re.search(r"\b" + re.escape(p) + r"\b", ref_txt)]


def liste_norm(phrasen):
    out = []
    for p in phrasen:
        n = " ".join(norm(p))
        if n and n not in out and len(n) >= 4:
            out.append(n)
    return out


def bewerte(ref_w, hyp, fachliste_norm):
    """ref_w = eingegrenzte Endtext-Wörter; hyp = Text einer Hörung → Kennzahlen (nur Zahlen)."""
    h = norm(ohne_befehle(hyp))
    ref_txt, hyp_txt = " ".join(ref_w), " ".join(h)
    fw = fachwoerter_in(ref_txt, fachliste_norm)
    zr, zh = zahlen(ref_w), zahlen(h)
    nr_ = [m.lower() for m in NEG.findall(ref_txt)]
    nh_ = [m.lower() for m in NEG.findall(hyp_txt)]
    sr = [m.lower()[:4] for m in SEITE.findall(ref_txt)]
    sh = [m.lower()[:4] for m in SEITE.findall(hyp_txt)]
    return {"n_ref": len(ref_w), "fehler": lev(ref_w, h),
            "fachwort": [sum(bool(re.search(r"\b" + re.escape(p) + r"\b", hyp_txt)) for p in fw), len(fw)],
            "zahlen": list(_treffer(zr, zh)), "verneinung": list(_treffer(nr_, nh_)),
            "seite": list(_treffer(sr, sh)), "seite_falsch": int(sorted(sr) != sorted(sh))}


def fall_werten(final, hyps, fachliste_norm):
    """final = Endtext; hyps = {quelle: text} → {"eingrenzung": [n_stueck, n_gesamt], quelle: kennzahlen} oder None."""
    ref_w, n = stueck(final, hyps)
    if not ref_w:
        return None
    out = {"eingrenzung": [len(ref_w), n]}
    for q, t in hyps.items():
        if t:
            out[q] = bewerte(ref_w, t, fachliste_norm)
    return out


def wortpaare(ref_w, chirp, t1, fachliste_norm, max_n=4):
    """Stellen, an denen genau eine Hörung ein Fachwort des Endtexts trifft → [(fachwort, art)] mit art t1_besser|chirp_besser.
    Nur Wörter der Fachwortliste (keine Namen), für die Ausgabe nach außen."""
    ref_txt = " ".join(ref_w)
    ct, tt = " ".join(norm(ohne_befehle(chirp))), " ".join(norm(ohne_befehle(t1)))
    out = []
    for p in fachwoerter_in(ref_txt, fachliste_norm):
        c = bool(re.search(r"\b" + re.escape(p) + r"\b", ct))
        t = bool(re.search(r"\b" + re.escape(p) + r"\b", tt))
        if c != t:
            out.append((p, "t1_besser" if t else "chirp_besser"))
    return out[:max_n]


# ── Summen (Hetzner-Seite, aus den anonymen Fall-Zeilen) ──
def summe(faelle, quelle):
    s = {"faelle": 0, "min": 0.0, "n_ref": 0, "fehler": 0, "fachwort": [0, 0], "zahlen": [0, 0], "verneinung": [0, 0],
         "seite": [0, 0], "seite_falsch": 0, "dt": 0.0, "dt_min": 0.0}
    for f in faelle:
        k = (f.get("w") or {}).get(quelle)
        if not k:
            continue
        s["faelle"] += 1
        s["min"] += f.get("min") or 0
        s["n_ref"] += k["n_ref"]
        s["fehler"] += k["fehler"]
        for x in ("fachwort", "zahlen", "verneinung", "seite"):
            s[x][0] += k[x][0]
            s[x][1] += k[x][1]
        s["seite_falsch"] += k["seite_falsch"]
        dt = (f.get("dt") or {}).get(quelle)
        if dt:
            s["dt"] += dt
            s["dt_min"] += f.get("min") or 0
    s["wer"] = round(100.0 * s["fehler"] / s["n_ref"], 1) if s["n_ref"] else None
    s["s_je_min"] = round(s["dt"] / s["dt_min"], 1) if s["dt_min"] else None
    return s


def je_fall(faelle, a="chirp", b="t1"):
    """Vorzeichen je Fall: b besser / schlechter / gleich (Fehler gegen dasselbe Endtext-Stück)."""
    z = {"besser": 0, "schlechter": 0, "gleich": 0}
    for f in faelle:
        w = f.get("w") or {}
        if a in w and b in w:
            d = w[b]["fehler"] - w[a]["fehler"]
            z["besser" if d < 0 else "schlechter" if d > 0 else "gleich"] += 1
    return z


def _q(x):
    return f"{x[0]}/{x[1]}"


def tabelle(faelle, quellen=QUELLEN):
    """Markdown-Tabelle Chirp vs. Transcribe 1 (nur Zahlen)."""
    z = ["| Hörung | Fälle | Audio-min | WER % (Endtext-Stück) | Abstand zu Chirp | Fachwörter | Zahlen/Wirbelhöhen | "
         "Seite (Fälle falsch) | Verneinung | s je Audio-min |", "|---|---|---|---|---|---|---|---|---|---|"]
    basis = [f for f in faelle if "chirp" in (f.get("w") or {})]
    for q in quellen:
        # Vergleich nur an Fällen, die BEIDE Hörungen haben
        teil = [f for f in basis if q in (f.get("w") or {})]
        if not teil:
            continue
        s = summe(teil, q)
        c_teil = summe(teil, "chirp")
        abst = "–" if q == "chirp" or s["wer"] is None or c_teil["wer"] is None else f"{s['wer'] - c_teil['wer']:+.1f} Pkt"
        tempo = "–" if s["s_je_min"] is None else f"{s['s_je_min']:.1f}"
        z.append(f"| {NAMEN.get(q, q)} | {s['faelle']} | {s['min']:.1f} | {'–' if s['wer'] is None else s['wer']} | {abst} | "
                 f"{_q(s['fachwort'])} | {_q(s['zahlen'])} | {_q(s['seite'])} ({s['seite_falsch']}) | {_q(s['verneinung'])} | "
                 f"{tempo} |")
    return "\n".join(z)


def empfehlung(faelle, min_faelle=30):
    """Faustregel für den Bericht (Peter entscheidet): → (kurz, begründung)."""
    teil = [f for f in faelle if "chirp" in (f.get("w") or {}) and "t1" in (f.get("w") or {})]
    if len(teil) < min_faelle:
        return ("keine Empfehlung", f"nur {len(teil)} vergleichbare Fälle (unter {min_faelle}) – zu wenig für eine Umstellung")
    c, t = summe(teil, "chirp"), summe(teil, "t1")
    jf = je_fall(teil)
    fw_c = c["fachwort"][0] / max(1, c["fachwort"][1])
    fw_t = t["fachwort"][0] / max(1, t["fachwort"][1])
    zl_c = c["zahlen"][0] / max(1, c["zahlen"][1])
    zl_t = t["zahlen"][0] / max(1, t["zahlen"][1])
    gruende = (f"WER {t['wer']} % gegen {c['wer']} %, je Fall besser {jf['besser']} / schlechter {jf['schlechter']}, "
               f"Fachwörter {fw_t:.0%} gegen {fw_c:.0%}, Zahlen {zl_t:.0%} gegen {zl_c:.0%}, "
               f"Seite falsch {t['seite_falsch']} gegen {c['seite_falsch']}")
    if (t["wer"] <= c["wer"] + 0.5 and fw_t >= fw_c and zl_t >= zl_c and t["seite_falsch"] <= c["seite_falsch"]
            and jf["besser"] >= jf["schlechter"]):
        return ("umstellen (mit Fachwortliste)", gruende)
    return ("nicht umstellen (kein klarer Vorsprung)", gruende)
