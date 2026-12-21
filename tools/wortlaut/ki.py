"""KI-Aufrufe der Wortlaut-Auswertung: Claude (Konto A, ~/.hermes/scripts/claude_llm.py), Sonnet 5.6 medium; Opus 5.6
nur für schwierige Gruppen. Vor jedem Aufruf Sperre gegen Reste von Patientendaten (Ziffernfolgen ≥ 5, Datumsmuster,
Titel/Anrede ohne Maske). Kosten = Anthropic-Listenpreis (wie source_code/llm_anbieter.PREISE)."""
from __future__ import annotations

import json
import os
import re
import sys
import threading
import time

_LOCK = threading.Lock()

# 5.6-Preise = ANNAHME wie 5.5 (21.12.2026)
PREISE = {"claude-sonnet-5-5": (2.00, 10.00), "claude-opus-5-5": (4.00, 20.00),
          "claude-sonnet-5-6": (2.00, 10.00), "claude-opus-5-6": (4.00, 20.00)}
SONNET, OPUS = "claude-sonnet-5-6", "claude-opus-5-6"   # = llm_anbieter (test_modelle_gleich.py)
KOSTEN_DATEI = os.environ.get("WL_KOSTEN", os.path.expanduser("~/cj/work/wortlaut-jahresauswertung-n1/daten/kosten.json"))

_SPERRE = [re.compile(r"\d{5,}"), re.compile(r"\b\d{1,2}\.\s?\d{1,2}\.\s?(?:19|20)?\d{2}\b"),
           re.compile(r"\b(?:Dr|Prof|Prim|DDr|OA)\.?\s+(?!⟦)[A-ZÄÖÜ][a-zäöüß]+"),
           re.compile(r"\b(?:Herr|Herrn|Frau)\s+(?!⟦)[A-ZÄÖÜ][a-zäöüß]+"), re.compile(r"@")]


def sauber(text: str) -> bool:
    return not any(r.search(text) for r in _SPERRE)


def satz_ok(s: str) -> bool:
    """Einzelsatz darf hinaus (sonst wird er nicht gesendet)."""
    return sauber(s)


def _kosten_laden():
    try:
        return json.load(open(KOSTEN_DATEI))
    except (OSError, ValueError):
        return {}


def _kosten_buchen(modell, stufe, tin, tout, sek):
    with _LOCK:
        _kosten_buchen_x(modell, stufe, tin, tout, sek)


def _kosten_buchen_x(modell, stufe, tin, tout, sek):
    k = _kosten_laden()
    e = k.setdefault(f"{stufe}|{modell}", {"aufrufe": 0, "in": 0, "out": 0, "usd": 0.0, "sek": 0.0})
    p_in, p_out = PREISE.get(modell, PREISE[SONNET])
    e["aufrufe"] += 1
    e["in"] += tin
    e["out"] += tout
    e["usd"] = round(e["usd"] + tin / 1e6 * p_in + tout / 1e6 * p_out, 4)
    e["sek"] = round(e["sek"] + sek, 1)
    os.makedirs(os.path.dirname(KOSTEN_DATEI), exist_ok=True)
    json.dump(k, open(KOSTEN_DATEI, "w"), indent=1)


def kosten_summe():
    return round(sum(v["usd"] for v in _kosten_laden().values()), 2)


def llm(system: str, text: str, modell=SONNET, stufe="?", max_tokens=8000, effort="medium"):
    if not sauber(text):
        raise ValueError("Sperre: Rest von Patientendaten im Prompt")
    os.environ.update(CLAUDE_LLM_WEICHE="0", CLAUDE_CRON_EFFORT=effort,
                      CLAUDE_LLM_TOKEN_FILE=os.path.expanduser("~/cj/secrets/claude-a-token"))
    sys.path.insert(0, os.path.expanduser("~/.hermes/scripts"))
    import claude_llm  # noqa: E402
    t = time.time()
    for versuch in range(3):
        try:
            d = claude_llm.chat_completions({"model": modell, "max_tokens": max_tokens, "messages": [
                {"role": "system", "content": system}, {"role": "user", "content": text}]}, job="wortlaut-jahresauswertung")
            break
        except Exception:  # noqa: BLE001
            if versuch == 2:
                raise
            time.sleep(20 * (versuch + 1))
    u = d.get("usage") or {}
    _kosten_buchen(modell, stufe, int(u.get("prompt_tokens") or 0), int(u.get("completion_tokens") or 0), time.time() - t)
    return d["choices"][0]["message"]["content"]


def json_aus(antwort: str):
    m = re.search(r"\[.*\]", antwort, re.S)
    if not m:
        raise ValueError("keine JSON-Liste")
    return json.loads(m.group(0))
