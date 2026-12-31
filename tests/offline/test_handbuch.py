"""Gate kaiscribe-zusatzdiktat-n1: Jeder Befehl und jedes Beispiel im Handbuch ist wahr – für rg und kp gerechnet auf dem ganzen Weg der Übung.
Das PDF gehört zum Stand der Quelle (nur_befund_regeln.json → handbuch) und hat höchstens 2 Seiten.
Aufruf: python3 tests/offline/test_handbuch.py"""
import json
import re
import sys

import zd_hilfe as H

sys.path.insert(0, str(H.ROOT / "tools/handbuch"))
import bauen  # noqa: E402

check = H.Pruefer()
regeln = json.loads((H.ROOT / "nur_befund_regeln.json").read_text(encoding="utf-8"))
h = regeln["handbuch"]
zeilen = [z for s in h["seiten"] for a in s for z in a.get("zeilen") or []]
for k in ("rg", "kp"):
    for z in zeilen:
        im = lambda t: " ".join(t.split())   # noqa: E731
        if z.get("marke"):
            st = H.rechne(z["fall"], [z["vorher"], {"art": "ersetzen", "alt": z["marke"], "text": z["sagen"], "nr": 0}], k)
        elif z.get("cursor"):
            vor, st = H.am_cursor(z["fall"], z["vorher"], z["cursor"], z["sagen"], k)
            a, b = vor.split("\n"), st["text"].split("\n")
            neu = [x for x in b if x not in a]
            check(f"{k}: „{z['sagen']}“ steht im genannten Absatz", any(z["im_absatz"] in x and z["ist"][0] in x for x in neu), st["text"])
        elif z.get("vorher2"):
            erst, zweit = re.split(r"(?<=\.)\s", z["vorher"], maxsplit=1)
            st = H.rechne(z["fall"], [erst, zweit, z["sagen"]], k)
            check(f"{k}: „{z['sagen']}“ = Stand davor", st["text"] == H.rechne(z["fall"], [erst], k)["text"], st["text"])
        else:
            st = H.rechne(z["fall"], [x for x in (z["vorher"], z["sagen"]) if x], k)
        t = im(st["text"])
        fehlt = [x for x in z["ist"] if im(x) not in t]
        zuviel = [x for x in z["weg"] if re.search(r"(?<!\w)" + re.escape(x), t)]
        check(f"{k}: „{z['sagen']}“ → {z['steht']}", not fehlt and not zuviel, (fehlt, zuviel, st["text"]))
        if z.get("im_ergebnis"):
            check(f"{k}: „{z['sagen']}“ im Ergebnis", z["im_ergebnis"] in st["text"].split("## Ergebnis")[-1], st["text"])

pdf = bauen.ZIEL.read_bytes()
check("PDF gehört zur aktuellen Quelle (sonst tools/handbuch/bauen.py)", b"quelle-" + bauen.pruefsumme(h).encode() in pdf)
check("PDF hat höchstens 2 Seiten", len(re.findall(rb"/Type\s*/Page\b(?!s)", pdf)) in (1, 2))
befehle = " ".join(z["sagen"].split()[0].strip(".") for z in h["seiten"][0][0]["zeilen"])
check("fünf Befehle im ersten Abschnitt", all(b in befehle for b in ("Korrigiere", "Streiche", "Ergänze", "Titel", "Rückgängig")), befehle)
ts = (H.ROOT / "web_app/src/nurBefund.ts").read_text(encoding="utf-8")
check("Spickzettel aus derselben Quelle, Handbuch im Menü", "R.handbuch?.seiten" in ts and "window.open(HANDBUCH" in (H.ROOT / "web_app/src/App.tsx").read_text(encoding="utf-8"))
check.ende()
