"""Nachtlauf Korrekturen (kaiscribe-uebung-korrekturen-1912-n1): Abgabe + Browser-Korrektur → korrekturen_sammeln (wie auf
der VM) → korrekturen_nacht.py --json-datei → Markdown mit Soll-Fall-Kandidat (Georgs Wortlaut), Normalsatz-Vorschlag,
Wort-Ersatz, „markiert“; schon gemeldete Korrekturen kommen nicht noch einmal."""
import json
import os
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "uebung"))
import uebung_kern as K  # noqa: E402
import korrekturen_nacht as N  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅ " if ok else "❌ ") + name + ("" if ok else f"  {detail}"))
    if not ok:
        fails += 1


AB = ("## Sonographie des Abdomens\n\n## Befund\nDie Leber von normaler Form, Größe und Struktur. Die Gallenblase normal weit, "
      "konkrementfrei. Gallenblasenkonkrement mit 11 mm.\n\n## Ergebnis\nKleine Gallenblasenkonkremente oberer konfiguriert.")
KO = ("## Sonographie des Abdomens\n\n## Befund\nDie Leber von normaler Form, Größe und Struktur. Gallenblasenkonkrement mit "
      "11 mm.\n\n## Ergebnis\nKleine Gallenblasenkonkremente ovalär konfiguriert.")

with tempfile.TemporaryDirectory() as td:
    d = os.path.join(td, "20261218", "rg")
    os.makedirs(d)
    abg = []
    for rh, korr in (("RH2", KO), ("RH5", AB)):
        stamm = os.path.join(d, f"{rh}_rg")
        with open(stamm + ".korrektur.json", "w", encoding="utf-8") as f:
            json.dump({"rh": rh, "kuerzel": "rg", "tag": "20261218", "abgegeben": AB, "korrigiert": korr,
                       "fassungen": [{"zeit": "2026-12-19T19:29:12", "text": korr}], "zeit": "2026-12-19T19:29:12",
                       "version": "3.35.63"}, f, ensure_ascii=False)
        abg.append({"k": "rg", "tag": "20261218", "id": rh, "befund": AB, "datei": stamm + ".docx", "version": "3.35.63"})
    liste = K.korrekturen_sammeln(abg, seit="20261218")
    check("korrekturen_sammeln: 1 geändert + 1 markiert", sorted(x["quelle"] for x in liste) == ["browser", "markiert"],
          [x["quelle"] for x in liste])
    kj = os.path.join(td, "korr.json")
    with open(kj, "w", encoding="utf-8") as f:
        json.dump(liste, f, ensure_ascii=False)
    aus = os.path.join(td, "aus")
    cmd = [sys.executable, str(ROOT / "tools" / "uebung" / "korrekturen_nacht.py"), "--json-datei", kj, "--aus-dir", aus,
           "--datum", "20261219"]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    check("Nachtlauf rc 0 + Zeile KORREKTUREN_NACHT neu=2 markiert=1", r.returncode == 0 and
          "KORREKTUREN_NACHT neu=2 markiert=1 geaendert=1" in r.stdout, r.stdout + r.stderr)
    md_p = os.path.join(aus, "kaiscribe_korrekturen_20261219.md")
    md = open(md_p, encoding="utf-8").read() if os.path.exists(md_p) else ""
    check("Datei kaiscribe_korrekturen_<datum>.md geschrieben", bool(md))
    check("Normalsatz-Vorschlag („Die Gallenblase normal weit, konkrementfrei“ gelöscht)",
          "[normalsatz_geloescht]" in md and "Gallenblase normal weit" in md, md[:800])
    check("Wort-Ersatz oberer → ovalär", "[wort_ersetzt]" in md and "„oberer“ → „ovalär“" in md, md[:1200])
    check("Soll-Fall-Kandidat = korrigierter Wortlaut", "Kleine Gallenblasenkonkremente ovalär konfiguriert" in md)
    check("markiert: Hinweis kommt per Sprachnachricht", "Sprachnachricht" in md and "RH5" in md)
    r2 = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    check("zweiter Lauf: nichts neu (gesehen gemerkt)", "KORREKTUREN_NACHT neu=0" in r2.stdout, r2.stdout)
    check("zweiter Lauf: „Keine neuen Korrekturen“", "Keine neuen Korrekturen" in open(md_p, encoding="utf-8").read())
    r3 = subprocess.run(cmd[:2] + ["--json-datei", os.path.join(td, "fehlt.json"), "--aus-dir", aus, "--datum", "20261220"],
                        capture_output=True, text=True, timeout=120)
    check("Abruf kaputt → rc 1 + FEHLER in Datei", r3.returncode == 1 and "FEHLER" in open(
        os.path.join(aus, "kaiscribe_korrekturen_20261220.md"), encoding="utf-8").read(), r3.stdout)

check("soll_treffer: RH2 vom 18.12. erkannt, RH25 nicht",
      N.soll_treffer({"tag": "20261218", "rh": "RH2", "kuerzel": "rg"},
                     [{"id": "X", "kuerzel": "rg", "herkunft": "Georg 19.12. (Übung RH2 18.12.)"},
                      {"id": "Y", "kuerzel": "rg", "herkunft": "Georg 19.12. (Übung RH25 Mamma)"}]) == ["X"])
check("bloecke: Diff → (entfernt, neu)", N.bloecke([["=", "a"], ["-", "x y"], ["+", "z"], ["=", "b"]]) == [("x y", "z")])
print(f"\nFEHLER: {fails}")
sys.exit(1 if fails else 0)
