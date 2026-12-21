#!/usr/bin/env python3
"""kaiscribe-sonnet56-n1 (Peter 21.12.2026): ein Modellname für EXE, Web und Werkzeuge; Denk-Einstellung folgt dem Modell;
ein Rückweg auf 5.5 bzw. ein unbekanntes Modell bekommt nie eine Einstellung, die die API ablehnt."""
import importlib.util
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "source_code"), str(ROOT / "tools")]
import config  # noqa: E402
import lektor as L  # noqa: E402
import llm_anbieter as la  # noqa: E402

FEHLER = 0


def check(name, ok, info=""):
    global FEHLER
    print(("ok   " if ok else "FEHLER ") + name + ("" if ok else f"  {info}"))
    FEHLER += not ok


def quelle(p):
    return (ROOT / p).read_text(encoding="utf-8")


S, O = la.ANTHROPIC_MODELL, la.LEKTOR_MODELL
check("Standard = Sonnet 5.6, Lektor = Opus 5.6", (S, O) == ("claude-sonnet-5-6", "claude-opus-5-6"), (S, O))
check("config + lektor nehmen dieselbe Stelle", config.Config().anthropic_modell == S and L.MODELL == O)
ts = quelle("web_app/src/llmAnbieter.ts")
check("Web gleiches Modell", re.search(r"ANTHROPIC_MODELL = '([^']+)'", ts).group(1) == S)
for m, e in la.DENKEN.items():
    z = re.search(re.escape(f"'{m}': ") + r"(.+),", ts)
    soll = ("DENKEN_LOW" if "output_config" in e else e["thinking"]["type"])
    check(f"Web gleiche Denk-Einstellung {m}", z and soll in z.group(1), z and z.group(1))
for p, muster, soll in (("tools/testkosten.py", r'^SONNET = "([^"]+)"', S), ("tools/wortlaut/ki.py", r'^SONNET, OPUS = "([^"]+)"', S),
                        ("tools/wortlaut/ki.py", r'^SONNET, OPUS = "[^"]+", "([^"]+)"', O),
                        ("tools/mithoeren/lauf.py", r'^LEKTOR_MODELL = "([^"]+)"', S),
                        ("tools/fehlhoer/nacht.py", r'^URTEIL_MODELL = "([^"]+)"', S)):
    check(f"{p} gleich", re.search(muster, quelle(p), re.M).group(1) == soll)

b = la.anthropic_body("FEST", "Rest", "Sys")
check("5.6: adaptive + low, 8000 Token", b["thinking"] == {"type": "adaptive"} and b["output_config"] == {"effort": "low"}
      and b["max_tokens"] == 8000 and b["model"] == S, b)
b = la.anthropic_body("FEST", "Rest", "Sys", "claude-sonnet-5-5")
check("Rückweg 5.5: between_tools, kein effort, 4000 Token", b["thinking"] == {"type": "between_tools"}
      and "output_config" not in b and b["max_tokens"] == 4000, b)
check("unbekanntes Modell nie disabled/between_tools", la.denk_einstellung("claude-sonnet-6")["thinking"]["type"] == "adaptive")
check("Preise für beide Modelle", S in la.PREISE and O in la.PREISE)

import os  # noqa: E402
import tempfile  # noqa: E402
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, "config.ini")
    for zeile, soll in (("", S), ("ANTHROPIC_MODELL =\n", S), ("ANTHROPIC_MODELL = claude-sonnet-5-5\n", "claude-sonnet-5-5")):
        open(p, "w", encoding="utf-8").write("[SETTINGS]\nLLM_ANBIETER = anthropic\n" + zeile)
        check(f"config.ini {zeile.strip() or 'ohne Zeile'!r} → {soll}", config.load_config(p).anthropic_modell == soll)
    s = os.path.join(d, "lektor.json")
    for inhalt, soll in (({"befunder": {"rg": True}}, O), ({"modell": "claude-opus-5-5"}, "claude-opus-5-5"),
                         ({"modell": "quatsch"}, O), ({"modell": "claude-sonnet-5-5"}, O)):
        json.dump(inhalt, open(s, "w"))
        check(f"Lektor-Schalter {inhalt} → {soll}", L.Schalter(s).modell() == soll)
check("Lektor-Body folgt dem Modell", L.body("x", "claude-opus-5-5")["model"] == "claude-opus-5-5" and L.body("x")["model"] == O)
check("eingebaute config.ini pinnt kein Modell", not re.search(r"^ANTHROPIC_MODELL", quelle("config.ini") + "\n" +
                                                                config.STANDARD_INHALT, re.M))
print("ALLE OK" if not FEHLER else f"{FEHLER} FEHLER")
sys.exit(bool(FEHLER))
