"""misheard.py — Fehlhör-Liste (misheard_words.json) für die EXE.

Gleiche Semantik wie web_app/src/misheard.ts. Regeln NUR in der JSON pflegen.
  auto-Regeln: deterministische Ersetzung (Unicode-Wortgrenzen, Groß/Klein egal, Leerzeichen
               tolerant) — läuft auf dem chirp_3-Volltranskript VOR Normalbefund-Bypass/LLM.
  llm-Regeln : nur als <stt_hinweise>-Block im Gen-Prompt (kontextabhängig).
  hint-Regeln: kaiscribe-fehlhoer-lernen-n1 (Peter 06.12.2026) – unsichere, nachts gelernte Verhörer (Seite, Zahl,
               Verneinung, Maßeinheit, mehrere Ziele): NIE ersetzen, nur Hinweis ans Modell („nicht ersetzen“) und
               eine rote Prüfzeile, wenn das Diktat den gehörten Text enthält (hint_pruefzeilen). Ältere EXE/Web
               ignorieren mode 'hint' (weder Regex noch Prompt) – darum sicher über X: verteilbar.

Suchreihenfolge der JSON: neben der EXE (editierbar, gewinnt) → PyInstaller-Bundle (_MEIPASS)
→ Repo-Root (Entwicklung). Fehlt alles: keine Ersetzung, kein Absturz.
"""
import json
import os
import re
import sys
import time

try:
    import befund_texte as bt         # kaiscribe-wortlaut-alle-befunde-n1: sofort Gelerntes aus der Übung
except ImportError:                   # einzeln geladen (wortlaut_hoeren): nur die feste Liste
    bt = None

_FILE = "misheard_words.json"


def _candidates(base_dir):
    yield os.path.join(base_dir, _FILE)
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        yield os.path.join(meipass, _FILE)
    here = os.path.dirname(os.path.abspath(__file__))
    yield os.path.join(here, "..", _FILE)
    yield os.path.join(here, _FILE)


def load(base_dir):
    """v3.2.1: Die NEUESTE Liste gewinnt (Feld "version", z. B. "2026-10-05b" — lexikographisch sortierbar).
    Vorher gewann immer die Datei neben der EXE, auch wenn sie aus einem alten Release stammte und das
    Update eine neuere Liste mitbrachte (neue Verhörer kamen dann nie an). Bei Gleichstand gewinnt die
    Datei neben der EXE (= dort editierte Liste)."""
    best = None
    for p in _candidates(base_dir):
        if not os.path.exists(p):
            continue
        try:
            with open(p, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            continue
        data["_path"] = p
        if best is None or str(data.get("version", "")) > str(best.get("version", "")):
            best = data
    return best or {"version": "none", "rules": [], "_path": None}


def _escape_literal(s):
    return r"\s+".join(re.escape(tok) for tok in s.strip().split())


def _regex(r, h):
    core = h if r.get("regex") else _escape_literal(h)
    return re.compile(r"(?<!\w)(?:" + core + r")(?!\w)", re.IGNORECASE)


def _bedingt(repl, nur, nicht):
    """nur_wenn/nicht_wenn (kaiscribe-nerven-diagnose-n3): Muster über den ganzen Text – die Regel greift nur, wenn das eine darin
    vorkommt und das andere nicht. So wird nie ein Nerv eingesetzt, den der Arzt nicht untersucht. Sync: misheard.ts."""
    ja, nein = (re.compile(x, re.IGNORECASE) if x else None for x in (nur, nicht))

    def f(m):
        if ja is not None and not ja.search(m.string) or nein is not None and nein.search(m.string):
            return m.group(0)
        return m.expand(repl)
    return f


def compile_rules(data):
    out = []
    for r in data.get("rules", []):
        if r.get("mode") != "auto":
            continue
        repl = re.sub(r"\$(\d)", r"\\\1", r["mean"])
        if r.get("nur_wenn") or r.get("nicht_wenn"):
            repl = _bedingt(repl, r.get("nur_wenn"), r.get("nicht_wenn"))
        for h in r["hear"]:
            out.append((_regex(r, h), repl))
    return out


HINT_ZEILE = "Möglicher Hörfehler: „{gehoert}“ – gemeint vielleicht „{mean}“? Bitte prüfen (nicht automatisch ersetzt)"


def hint_pruefzeilen(text, data):
    """kaiscribe-fehlhoer-lernen-n1: rote Prüfzeilen für hint-Regeln, deren gehörter Text im Diktat steht (je Regel
    höchstens eine Zeile, Reihenfolge der Liste). Ersetzt wird nichts. Sync: misheard.ts misheardHinweisZeilen."""
    zeilen = []
    if not text:
        return zeilen
    for r in (data or {}).get("rules", []):
        if r.get("mode") != "hint":
            continue
        for h in r.get("hear", []):
            m = _regex(r, h).search(text)
            if m:
                z = HINT_ZEILE.format(gehoert=" ".join(m.group(0).split()), mean=r.get("mean_show") or r["mean"])
                if z not in zeilen:
                    zeilen.append(z)
                break
    return zeilen


def apply(text, compiled):
    for rx, repl in compiled:
        text = rx.sub(repl, text)
    return text


def _fmt(r):
    shown = " / ".join(f'"{h}"' for h in r.get("show") or r["hear"])
    note = f" ({r['note']})" if r.get("note") else ""
    return f"- {shown} → \"{r.get('mean_show') or r['mean']}\"{note}"


def prompt_block_web(data):
    """Exakt der Block, den die Web-App in Call 0 einsetzt (Spiegel von misheardPromptBlock in misheard.ts)."""
    rules = data.get("rules", [])
    stt = [r for r in rules if r.get("group", "stt") != "jargon" and r.get("mode") != "hint"]
    jargon = [r for r in rules if r.get("group") == "jargon" and r.get("mode") != "hint"]
    hint = [r for r in rules if r.get("mode") == "hint"]
    teile = ["## BEKANNTE STT-FEHLER (automatisch korrigieren):", *map(_fmt, stt), "",
             "## PRAXIS-JARGON (Dr. Kalmar / Dr. Riegler Shortcut-Phrasen):", *map(_fmt, jargon)]
    if hint:   # kaiscribe-fehlhoer-lernen-n1: nur wenn es hint-Regeln gibt (sonst Block byte-gleich wie bisher)
        teile += ["", HINT_KOPF_WEB, *map(_fmt, hint)]
    return "\n".join(teile)


HINT_KOPF_WEB = "## MÖGLICHE STT-FEHLER (NICHT ersetzen – wörtlich lassen, die Stelle wird zum Prüfen markiert):"
HINT_KOPF = ("Mögliche Verhörer (unsicher): NICHT ersetzen, den diktierten Wortlaut unverändert übernehmen – "
             "KaiScribe markiert die Stelle zum Prüfen:")


def prompt_block(data, only_llm=True):
    """<stt_hinweise> für den Gen-Prompt der EXE (auto-Regeln sind dann schon ersetzt)."""
    rules = [r for r in data.get("rules", []) if r.get("mode") != "hint" and (not only_llm or r.get("mode") == "llm")]
    hint = [r for r in data.get("rules", []) if r.get("mode") == "hint"]
    if not rules and not hint:
        return ""
    lines = ["<stt_hinweise>"]
    if rules:
        lines.append("Bekannte Spracherkennungs-Verhörer (chirp_3). Korrigiere sie NUR, wenn der Kontext passt; "
                     "Zahlen, Seitenangaben und korrekt erkannte Fachbegriffe bleiben unverändert:")
        lines += [_fmt(r) for r in rules]
    if hint:   # kaiscribe-fehlhoer-lernen-n1: ohne hint-Regeln bleibt der Block byte-gleich (Prompt-Cache)
        lines.append(HINT_KOPF)
        lines += [_fmt(r) for r in hint]
    lines.append("</stt_hinweise>")
    return "\n".join(lines)


# ───────────── Persönliche Hörfehler (kaiscribe-hoerfehler-rg-n1, Georg Riegler 26.12.2026 „Wichtig ist dass du dir mein
# diktieren lernst“) ─────────────
# Zweig "person" → {kürzel: {"rules": […]}} derselben Datei, gleiche Felder wie rules. auto = ersetzen, hint = Wortlaut
# bleibt (Schreibraum-Prüfzeile + Paar für die KI). Nachts kommen neue dazu → Datei wird bei Änderung neu gelesen.
PERSON_ZEILE = "gehört ‹{gehoert}› – gemeint ‹{mean}›?"
_PERSON = {"schau": 0.0, "stand": None, "daten": {}, "regeln": {}}


def _person_basis():
    return os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(__file__))


def person_regeln(kuerzel, daten=None):
    """→ {"auto": [(regex, ersatz)], "hint": [(regex, regel)], "paare": [(gehört, gemeint, sicher)]} für ein Kürzel."""
    k = str(kuerzel or "").strip().lower()
    if daten is None:
        jetzt = time.monotonic()
        if _PERSON["stand"] is None or jetzt - _PERSON["schau"] > (600 if getattr(sys, "frozen", False) else 15):
            basis, stand = _person_basis(), []
            for p in _candidates(basis):
                try:
                    stand.append((p, os.path.getmtime(p)))
                except OSError:
                    pass
            if stand != _PERSON["stand"]:
                _PERSON.update(stand=stand, daten=load(basis), regeln={})
            _PERSON["schau"] = jetzt
        if k not in _PERSON["regeln"]:
            _PERSON["regeln"][k] = _person_bauen(_PERSON["daten"], k)
        return _person_sofort(_PERSON["regeln"][k], k)
    return _person_bauen(daten, k)


def _person_sofort(fest, k):
    """Beim Aussprache-Üben eben Gelerntes dazu (befund_texte.QUELLE, nur Übung) – gilt bis zum Nachtlauf neben der festen Liste."""
    neu = bt.hoerfehler(k) if bt is not None else []
    if not neu:
        return fest
    marke = json.dumps([k, neu], sort_keys=True, ensure_ascii=False)
    if _PERSON.get("sofort", ("", None))[0] != marke:
        _PERSON["sofort"] = (marke, _person_bauen({"person": {k: {"rules": neu}}}, k))
    dazu = _PERSON["sofort"][1]
    return {x: fest[x] + dazu[x] for x in fest}


def _person_bauen(daten, k):
    p = (daten.get("person") or {}).get(k)
    regeln = (p.get("rules") or []) if k and isinstance(p, dict) else []
    out = {"auto": [], "hint": [], "paare": []}
    for r in regeln:
        try:
            auto = compile_rules({"rules": [r]})
            hint = [(_regex(r, h), r) for h in r["hear"]] if r.get("mode") == "hint" else []
            paare = [(s, r.get("mean_show") or r["mean"], r.get("mode") == "auto") for s in r.get("show") or r["hear"]]
        except (KeyError, TypeError, re.error):
            continue                                     # eine kaputte Regel darf nie das Diktat stören
        out["auto"] += auto
        out["hint"] += hint
        out["paare"] += paare if auto or hint else []
    return out


def person_anwenden(text, kuerzel, daten=None):
    """Sichere Hörfehler dieses Arztes ersetzen. Großer Anfangsbuchstabe bleibt groß."""
    t = text or ""
    for rx, ersatz in person_regeln(kuerzel, daten)["auto"]:
        def f(m, e=ersatz):
            neu = m.expand(e)
            return neu[:1].upper() + neu[1:] if m.group(0)[:1].isupper() else neu
        t = rx.sub(f, t)
    return re.sub(r"[ \t]*\.[ \t]*\.(?=[ \t]|$)|[ \t]+\.(?=[ \t]|$)", ".", t) if t != (text or "") else t


def person_hinweise(text, kuerzel, daten=None):
    """Unsichere Hörfehler im Text → [(gehört, gemeint)]; ersetzt wird nichts. Was eine sichere Regel löst, zählt nicht."""
    out, t = [], person_anwenden(text, kuerzel, daten)
    for rx, r in person_regeln(kuerzel, daten)["hint"]:
        m = rx.search(t)
        if m:
            x = (" ".join(m.group(0).split()), r.get("mean_show") or r["mean"])
            if x not in out:
                out.append(x)
    return out
