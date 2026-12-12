"""Satz-Bibliothek: Eintrag aus-/einschalten (Regel E, wortlaut-auto-uebernahme-n1) – für Meldungen „Satz N falsch“ an Hermes.

  python3 tools/wortlaut/bibliothek_schalter.py liste [--uebung <basis>]      # ausgeschaltete Einträge (Repo + Übung)
  python3 tools/wortlaut/bibliothek_schalter.py aus <N> --grund "<Text>"      # dauerhaft: "aktiv": false in satz_bibliothek.json
  python3 tools/wortlaut/bibliothek_schalter.py an <N>                        # wieder einschalten

Nie löschen: der Eintrag bleibt in satz_bibliothek.json (mit aus_grund). Danach committen + mit dem nächsten Einspielen
an Übung/EXE. Sprachbefehl „Satz N falsch“ schaltet sofort am Arbeitsplatz (Schalter-Datei, source_code/satz_bibliothek.py).
"""
from __future__ import annotations

import datetime
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PFAD = os.path.join(REPO, "satz_bibliothek.json")


def _laden():
    with open(PFAD, encoding="utf-8") as f:
        return json.load(f)


def _speichern(d):
    tmp = PFAD + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    os.replace(tmp, PFAD)


def main(a):
    if not a or a[0] not in ("liste", "aus", "an"):
        print(__doc__)
        return 2
    d = _laden()
    if a[0] == "liste":
        aus = [e for e in d["eintraege"] if not e.get("aktiv", True)]
        for e in aus:
            print(f"Satz {e['nr']} ({e['region']}): {e['beschreibung']} – aus: {e.get('aus_grund') or '?'}")
        if "--uebung" in a:
            p = os.path.join(a[a.index("--uebung") + 1], "satz_bibliothek_aus.json")
            try:
                for nr, x in (json.load(open(p, encoding="utf-8")).get("aus") or {}).items():
                    print(f"Satz {nr} (Übung, {x.get('wer', '')} {x.get('zeit', '')}): {x.get('beschreibung', '')}")
            except (OSError, ValueError):
                pass
        if not aus:
            print("keine Einträge ausgeschaltet")
        return 0
    nr = int(a[1])
    e = next((x for x in d["eintraege"] if int(x["nr"]) == nr), None)
    if e is None:
        print(f"Satz {nr} gibt es nicht")
        return 1
    if a[0] == "aus":
        grund = a[a.index("--grund") + 1] if "--grund" in a else "Satz falsch (Meldung)"
        e["aktiv"] = False
        e["aus_grund"] = f"{grund} ({datetime.date.today().strftime('%d.%m.%Y')})"
    else:
        e["aktiv"] = True
        e.pop("aus_grund", None)
    _speichern(d)
    print(f"Satz {nr} {'aus' if a[0] == 'aus' else 'an'}: {e['beschreibung']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
