r"""KI-„Mithören“ als stiller MITLAUF (kaiscribe-grundgeruest-bau-c §13, Georg Riegler 12.12.2026: „Passt“, Mitlauf zuerst).

Frage Georg: „kann der KI Gegencheck theoretisch auch dasselbe wie Ursula und Jenny – mithören und zusätzlich korrigieren?“
Messung 2 Wochen, ändert NICHTS am Befund und an der Arbeit der Damen:
  1. zweiter Hördurchgang chirp_3 (EU, ganze Aufnahme, zusätzlich Fachwort-Hinweise der Bibliothek = phrases.json chirp_sm)
  2. Vergleich mit dem ersten Transkript (KaiScribe) → Abweichungen (kurze Wortgruppen)
  3. Lektor-Vergleich (Claude, NUR maskierter Text mit beiden Varianten, nie Ton, kein Gemini) → harmlos / sinnrelevant
  4. Kennzahl: Anteil der Damen-Korrekturen (EOL-Text → vidierte Endfassung, lernen.db), die die KI gefunden hätte
     (an derselben Stelle eine Abweichung) bzw. richtig vorgeschlagen hätte; Kosten je Diktat.
Reine Funktionen (VM und Mac, ohne Netz): tests/offline/test_mithoeren.py.
"""
import difflib
import hashlib
import re

WORT = re.compile(r"[0-9]+(?:[.,][0-9]+)?|[A-Za-zÄÖÜäöüß]+(?:-[A-Za-zÄÖÜäöüß]+)*")
STOPP = {"der", "die", "das", "den", "dem", "des", "ein", "eine", "einer", "eines", "einem", "einen", "und", "oder",
         "mit", "ohne", "im", "in", "am", "an", "auf", "zu", "zur", "zum", "von", "vom", "bei", "ist", "sind", "es",
         "kein", "keine", "keiner", "nicht", "auch", "noch", "wie", "als", "bis", "nach", "vor", "über", "unter", "punkt",
         "komma", "doppelpunkt", "neue", "zeile", "absatz"}
MAX_WORTE = 6                  # längere Unterschiede = Vorlagentext/Umbau, kein Hör-/Tippfehler
CHIRP_USD_JE_MIN = 0.016       # chirp_3 Listenpreis (testkosten.STT_USD_JE_MINUTE)


def falten(w):
    w = (w or "").lower()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):
        w = w.replace(a, b)
    return w


def woerter(t):
    return WORT.findall(t or "")


def _ohne_kopf(t):
    """Befundtext ohne Markdown-Titel/Nummern (Formatunterschiede zählen nicht als Korrektur)."""
    zeilen = []
    for z in (t or "").replace("\r", "").split("\n"):
        z = re.sub(r"^\s*(?:#+\s*|\d+\.\s+|[-•]\s+)", "", z)
        zeilen.append(z)
    return "\n".join(zeilen)


def _kontext(w, i1, i2, n=6):
    return " ".join(w[max(0, i1 - n):i1] + ["⟪"] + w[i1:i2] + ["⟫"] + w[i2:i2 + n])


def unterschiede(a_text, b_text, max_worte=MAX_WORTE, kontext=6):
    """Wort-Unterschiede a → b (ohne Groß/klein): [{alt, neu, i1, i2, ka, kb, art}] – nur kurze Stellen (≤ max_worte
    je Seite); art = „hoerfehler“ (ähnlich geschrieben / gleiche Länge) oder „inhalt“."""
    a, b = woerter(a_text), woerter(b_text)
    fa, fb = [falten(x) for x in a], [falten(x) for x in b]
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, fa, fb, autojunk=False).get_opcodes():
        if op == "equal" or (i2 - i1) > max_worte or (j2 - j1) > max_worte:
            continue
        alt, neu = " ".join(a[i1:i2]), " ".join(b[j1:j2])
        if not alt and all(falten(x) in STOPP for x in b[j1:j2]):
            continue
        if not neu and all(falten(x) in STOPP for x in a[i1:i2]):
            continue
        aehnl = difflib.SequenceMatcher(None, falten(alt).replace(" ", ""), falten(neu).replace(" ", "")).ratio()
        out.append({"alt": alt, "neu": neu, "i1": i1, "i2": i2, "ka": _kontext(a, i1, i2, kontext),
                    "kb": _kontext(b, j1, j2, kontext), "art": "hoerfehler" if (alt and neu and aehnl >= 0.45) else "inhalt"})
    return out


def korrekturen(eol_text, final_text):
    """Damen-Korrekturen: EOL-Text (was KaiScribe abgab) → vidierte Endfassung, ohne Titel-/Nummern-Format."""
    return unterschiede(_ohne_kopf(eol_text), _ohne_kopf(final_text))


def _inhalt(t):
    return {falten(x) for x in woerter(t) if falten(x) not in STOPP and len(x) > 1}


def zuordnen(korr, abw):
    """Damen-Korrektur ↔ KI-Abweichung (2. Hören): gefunden = eine Abweichung betrifft dieselben Inhaltswörter (alt der
    Korrektur steht im alt der Abweichung bzw. bei Einfügungen das neue Wort im neu der Abweichung); richtig = die zweite
    Hörung schlägt genau das Wort der Damen vor. → Liste je Korrektur {gefunden, richtig, abw: index | None}."""
    out = []
    for k in korr:
        ka, kn = _inhalt(k["alt"]), _inhalt(k["neu"])
        best = None
        for i, a in enumerate(abw):
            aa, an = _inhalt(a["alt"]), _inhalt(a["neu"])
            if (ka and ka & aa) or (not ka and kn and kn & an):
                best = i
                if kn and kn <= an:
                    break
        richtig = best is not None and bool(kn) and kn <= _inhalt(abw[best]["neu"])
        out.append({"gefunden": best is not None, "richtig": richtig, "abw": best})
    return out


def maskieren(text, namen=()):
    """Für den Weg aus der VM (Mac/Lektor): Namen (CAS-Namensliste), Daten, Ziffernfolgen ≥ 4 → Platzhalter."""
    t = re.sub(r"\b\d{1,2}\.\s?\d{1,2}\.\s?\d{2,4}\b", "⟦D⟧", text or "")
    t = re.sub(r"\d{4,}", "⟦Z⟧", t)
    nm = {falten(n) for n in namen if n and len(n) >= 3}
    if nm:
        t = WORT.sub(lambda m: "⟦N⟧" if falten(m.group(0)) in nm else m.group(0), t)
    return t


def kennung(nr):
    """Anonyme Fall-Kennung (keine Diktatnummer aus der VM)."""
    return hashlib.sha256(("mithoeren|" + str(nr)).encode()).hexdigest()[:10]


def lektor_schluessel(a):
    return hashlib.sha256((a["ka"] + "\x00" + a["kb"]).encode()).hexdigest()[:16]


LEKTOR_SYSTEM = """Du bist Lektor für radiologische Diktate (österreichische Röntgenordination). Ein Diktat wurde zweimal \
von einer Spracherkennung gehört. Du bekommst Stellen, an denen die zwei Hörungen verschieden sind (⟪…⟫ markiert die \
Stelle, Variante A = erste Hörung, die im Befund steht; Variante B = zweite Hörung). Persönliche Daten sind durch \
Platzhalter wie ⟦N⟧ ersetzt. Beurteile je Stelle NUR anhand des Textes (kein Ton):
- "harmlos": gleiche Bedeutung (Schreibweise, Beugung, Satzzeichen, Füllwort) – nichts zu tun
- "sinnrelevant": die Bedeutung unterscheidet sich (anderes Fachwort, Seite, Zahl, Verneinung, Grad, Lokalisation)
Gib zusätzlich an, welche Variante medizinisch wahrscheinlicher stimmt ("A", "B" oder "?").
Antworte NUR mit JSON: {"stellen": [{"nr": <nr>, "urteil": "harmlos"|"sinnrelevant", "besser": "A"|"B"|"?"}]}"""


def lektor_prompt(stellen):
    """stellen: [(nr, abweichung)] → Benutzer-Text (nur maskierte Kontexte)."""
    z = []
    for nr, a in stellen:
        z.append(f"Stelle {nr}:\nA: {a['ka']}\nB: {a['kb']}")
    return "\n\n".join(z)


def lektor_lesen(antwort):
    import json  # noqa: PLC0415
    m = re.search(r"\{.*\}", antwort or "", re.S)
    try:
        d = json.loads(m.group(0)) if m else {}
    except ValueError:
        d = {}
    out = {}
    for s in d.get("stellen") or []:
        try:
            out[int(s.get("nr"))] = {"urteil": "sinnrelevant" if s.get("urteil") == "sinnrelevant" else "harmlos",
                                     "besser": s.get("besser") if s.get("besser") in ("A", "B") else "?"}
        except (TypeError, ValueError):
            continue
    return out


def kennzahl(faelle):
    """faelle: [{kuerzel, dauer_s, chirp_usd, lektor_usd, korr: [...], abw: [...], zuordnung: [...]}] (abw mit
    „urteil“ nach dem Lektor) → Summen: Damen-Korrekturen, davon gefunden (2. Hören), gefunden + sinnrelevant
    (Lektor), richtig vorgeschlagen, Fehlalarme (sinnrelevante Abweichung ohne Damen-Korrektur), Kosten je Diktat."""
    s = {"diktate": 0, "minuten": 0.0, "korrekturen": 0, "hoerfehler": 0, "gefunden": 0, "gefunden_sinn": 0, "richtig": 0,
         "abweichungen": 0, "sinnrelevant": 0, "fehlalarm": 0, "chirp_usd": 0.0, "lektor_usd": 0.0}
    for f in faelle:
        s["diktate"] += 1
        s["minuten"] += float(f.get("dauer_s") or 0) / 60.0
        s["chirp_usd"] += float(f.get("chirp_usd") or 0)
        s["lektor_usd"] += float(f.get("lektor_usd") or 0)
        abw = f.get("abw") or []
        s["abweichungen"] += len(abw)
        sinn = {i for i, a in enumerate(abw) if a.get("urteil") == "sinnrelevant"}
        s["sinnrelevant"] += len(sinn)
        getroffen = set()
        for k, z in zip(f.get("korr") or [], f.get("zuordnung") or []):
            s["korrekturen"] += 1
            s["hoerfehler"] += int(k.get("art") == "hoerfehler")
            if z.get("gefunden"):
                s["gefunden"] += 1
                getroffen.add(z.get("abw"))
                if z.get("abw") in sinn:
                    s["gefunden_sinn"] += 1
            s["richtig"] += int(bool(z.get("richtig")))
        s["fehlalarm"] += len(sinn - getroffen)
    n = max(1, s["korrekturen"])
    s["anteil_gefunden"] = round(100.0 * s["gefunden"] / n, 1) if s["korrekturen"] else None
    s["anteil_gefunden_sinn"] = round(100.0 * s["gefunden_sinn"] / n, 1) if s["korrekturen"] else None
    s["anteil_richtig"] = round(100.0 * s["richtig"] / n, 1) if s["korrekturen"] else None
    s["usd_je_diktat"] = round((s["chirp_usd"] + s["lektor_usd"]) / s["diktate"], 4) if s["diktate"] else None
    s["minuten"] = round(s["minuten"], 2)
    s["chirp_usd"] = round(s["chirp_usd"], 4)
    s["lektor_usd"] = round(s["lektor_usd"], 4)
    return s
