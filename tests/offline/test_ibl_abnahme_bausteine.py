"""Gate: Abnahme-Bausteine (tools/ibl_abnahme_bausteine.py) sind für die EXE KEIN Altfall (kaiscribe-uebung-geruest-fehlt-n2).

Abnahme 3.35.14 (12.12.2026): der LAMA-Test-Baustein trug keine Abholer-Fassung („programm“) → „Altfall vor Regeländerung –
nicht übernommen“, KL/GL rot. Jeder erzeugte Baustein muss ibl_bausteine.altfall_grund == "" liefern, auch wenn ein Modul
einen neuen STICHTAG bekommt (dann ABHOLER_AKTUELL mit heben).

Aufruf: /usr/bin/python3 tests/offline/test_ibl_abnahme_bausteine.py"""
import json
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "source_code"))
import ibl_abnahme_bausteine as T  # noqa: E402
import ibl_bausteine as ib  # noqa: E402

fehler = []


def check(name, ok, info=""):
    print(("OK   " if ok else "FAIL ") + name + ("" if ok else f"  → {info}"))
    if not ok:
        fehler.append(name)


akt = tuple(int(x) for x in T.ABHOLER_AKTUELL.split("."))
check("ABHOLER_AKTUELL ≥ jeder STICHTAG", all(akt >= v for v in ib.STICHTAG.values()), (akt, ib.STICHTAG))
with tempfile.TemporaryDirectory() as t:
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        T.main([t, "--lama", "202612120992", "--hippo", "202612120981", "--frog", "202612120971",
                "--frog-ohne", "202612120961", "--squirrel", "202612120951", "--hippo-becken", "202612120941"])
    dateien = sorted(pathlib.Path(t).glob("*.json"))
    check("6 Bausteine geschrieben", len(dateien) == 6, [p.name for p in dateien])
    for p in dateien:
        d = json.loads(p.read_text(encoding="utf-8"))
        check(f"{p.name}: programm gesetzt, kein Altfall", str(d.get("programm", "")).startswith("ibl-abholer ")
              and ib.altfall_grund(d) == "", (d.get("programm"), ib.altfall_grund(d)))
    lama = json.loads((pathlib.Path(t) / "202612120992_lama.json").read_text(encoding="utf-8"))
    check("LAMA trägt die Fassung des Vorrats (_abholer 1.3.15), keine _-Schlüssel",
          lama["programm"] == "ibl-abholer 1.3.15" and not [k for k in lama if k.startswith("_")], lama.get("programm"))

print(f"\n{'ALLE OK' if not fehler else f'{len(fehler)} FEHLER'}")
sys.exit(1 if fehler else 0)
