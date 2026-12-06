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


def compile_rules(data):
    out = []
    for r in data.get("rules", []):
        if r.get("mode") != "auto":
            continue
        repl = re.sub(r"\$(\d)", r"\\\1", r["mean"])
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
