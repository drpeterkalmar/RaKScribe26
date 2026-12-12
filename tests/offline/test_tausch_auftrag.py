"""Gate: X:-Tausch nur mit grünem Freigabe-Beleg (Georg 12.12.2026 „erst testen, dann freigeben“, tools/buero/tausch_auftrag.py).

Aufruf: /usr/bin/python3 tests/offline/test_tausch_auftrag.py"""
import io
import json
import os
import pathlib
import sys
import tempfile
from contextlib import redirect_stderr, redirect_stdout

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "buero"))
import tausch_auftrag as T  # noqa: E402

FG = T.FG
fehler = []


def check(name, ok, info=""):
    print(("OK   " if ok else "FAIL ") + name + ("" if ok else f"  → {info}"))
    if not ok:
        fehler.append(name)


ARGS = ["--commit", "HEAD", "--groesse", "57135138", "--sha", "a" * 64, "--alt", "3.35.13", "--alt-sha", "480e1f036e34"]


def lauf(v, extra=ARGS):
    o, e = io.StringIO(), io.StringIO()
    with redirect_stdout(o), redirect_stderr(e):
        try:
            rc = T.main([v] + extra)
        except SystemExit as x:
            rc = x.code
    return rc, o.getvalue(), e.getvalue()


with tempfile.TemporaryDirectory() as t:
    FG.ORDNER = t
    ARGS[1] = FG._git("rev-parse", "HEAD")[:12] or "deadbeef"
    rc, out, err = lauf("9.9.1")
    check("ohne Beleg: rc 1, kein Auftrag", rc == 1 and not out and "NICHT FREIGEGEBEN" in err, (rc, out, err))
    json.dump({"freigegeben": False, "grund": "Browser-Probe Soll rot"}, open(os.path.join(t, "9.9.2.json"), "w"))
    rc, out, err = lauf("9.9.2")
    check("roter Beleg: rc 1, Grund genannt", rc == 1 and not out and "Browser-Probe Soll rot" in err, (rc, err))
    json.dump({"freigegeben": True, "zeit": "2026-12-12T12:00:00", "code_stand": "anders"}, open(os.path.join(t, "9.9.3.json"), "w"))
    rc, out, err = lauf("9.9.3")
    check("grüner Beleg, anderer Code: rc 1", rc == 1 and "neu prüfen" in err, (rc, err))
    json.dump({"freigegeben": True, "zeit": "2026-12-12T12:00:00", "code_stand": FG.code_stand(ARGS[1])},
              open(os.path.join(t, "9.9.4.json"), "w"))
    rc, out, err = lauf("9.9.4")
    check("grüner Beleg, selber Code: Auftrag", rc == 0 and "-Schritt exe -Tag 9.9.4 -Sha SHA" in out
          and "57.135.138 Bytes" in out and "-Trotzdem NICHT" in out and "freigegeben 2026-12-12" in out, (rc, err, out[:300]))
    rc, out, err = lauf("9.9.4", ARGS[:4] + ["--sha", "xyz"] + ARGS[6:])
    check("falscher SHA: rc 2", rc == 2 and not out, (rc, out))

print(f"\n{'ALLE OK' if not fehler else f'{len(fehler)} FEHLER'}")
sys.exit(1 if fehler else 0)
