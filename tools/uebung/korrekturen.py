r"""KaiScribe-Übung: Korrekturen einsammeln (kaiscribe-uebung-n2, 30.11.2026) – NUR LESEN, läuft auf der VM.

Je abgegebenem Fall: abgegeben (KaiScribe) → korrigiert (Arzt), aus der Browser-Korrektur (<RH>_<kürzel>.korrektur.json)
und aus einer nachträglich in Word geänderten <RH>_<kürzel>.docx der Ablage. Anonym: Tag, RH, Kürzel, KaiScribe-Version der Abgabe, Quelle,
Wort-Diff. „Korrektur speichern“ ohne Textänderung erscheint als Quelle „markiert“ (kaiscribe-rh76-n1: Georg
markiert den Fall, der Hinweis kommt per Sprachnachricht über Hermes).
Diese Liste ist die Quelle für Regel-Vorschläge – Wortlaute gehen nur über das Regel-Register mit Test live, nie
automatisch. Probe-Einträge (Live-Proben des Jobs) zählen nicht (außer --mit-probe).

  py -3.12 -X utf8 korrekturen.py [--basis C:\RaK\kaiscribe_uebung] [--seit JJJJMMTT] [--json] [--mit-probe]
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import uebung_kern as K  # noqa: E402


def abgaben_lesen(basis):
    try:
        with open(os.path.join(basis, "abgaben.json"), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, list) else []
    except (OSError, ValueError):
        return []


def als_text(liste):
    zeilen = [f"KORREKTUREN {len(liste)}"]
    for x in liste:
        z = x["zahlen"]
        zeilen.append(f"KORREKTUR {x['tag']} {x['rh']} {x['kuerzel']} v{x.get('version', '?')} {x['quelle']} Fassungen={x['fassungen']} "
                      f"entfernt={z['fehlt']} neu={z['neu']} gleich={z['gleich']}")
        if x["quelle"] == "markiert":
            zeilen.append("  (Text unverändert gespeichert – Fall markiert, Hinweis kommt per Sprachnachricht)")
        alt = []
        for op, t in x["diff"]:
            if op == "=":
                if alt:
                    zeilen.append("  " + " | ".join(alt))
                    alt = []
                continue
            alt.append(("- " if op == "-" else "+ ") + t.replace("\n", " ⏎ ")[:300])
        if alt:
            zeilen.append("  " + " | ".join(alt))
    return "\n".join(zeilen)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--basis", default=r"C:\RaK\kaiscribe_uebung")
    ap.add_argument("--seit", default=None)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--mit-probe", action="store_true")
    a = ap.parse_args(argv)
    if a.seit and not K.TAG_RE.match(a.seit):
        sys.exit("--seit JJJJMMTT")
    liste = K.korrekturen_sammeln(abgaben_lesen(a.basis), seit=a.seit, mit_probe=a.mit_probe)
    print(json.dumps(liste, ensure_ascii=False) if a.json else als_text(liste), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
