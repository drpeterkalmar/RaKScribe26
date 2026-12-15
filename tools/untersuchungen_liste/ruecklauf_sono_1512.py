#!/usr/bin/env python3
"""Ultraschall-Rücklauf Georg 15.12.2026 (Nachtrag 2 „Alle Standardbefunde fertig“): bestehende Vorlagen mit Georgs
Freitext wörtlich (Titel/Schlüssel bleiben). Liest ~/dev/RaKScribe26-work/roentgen_ruecklauf_n1/alle_2031.json.
Aufruf: python3 ruecklauf_sono_1512.py <repo> [--anwenden]"""
import json
import os
import re
import sys

ARBEIT = os.path.expanduser("~/dev/RaKScribe26-work/roentgen_ruecklauf_n1")
REPO = sys.argv[1]
rows = json.load(open(os.path.join(ARBEIT, "alle_2031.json"), encoding="utf-8"))["Ultraschall"]
kopf = rows[0]
Z = {i: dict(zip(kopf, list(r) + [""] * (len(kopf) - len(r)))) for i, r in enumerate(rows[1:], 2)}
T = json.load(open(os.path.join(REPO, "templates.json"), encoding="utf-8"))
UEBERNEHMEN = [3, 4, 5, 7, 10]       # bestehende Vorlagen mit „ändern“ + ganzem Text
tipp, plan = [], []


def satzpunkt(s, q, was):
    s = s.strip()
    if s and not s.endswith((".", "!", "?")):
        tipp.append("%s: Schlusspunkt im %s ergänzt" % (q, was))
        s += "."
    return s


for i in UEBERNEHMEN:
    z = Z[i]
    key = z["Schlüssel"].strip()
    alt = T[key]
    q = "Ultraschall Z%d (%s)" % (i, z["Titel (Langform)"])
    kor = z["Georg: Korrektur (Freitext)"].replace("\r\n", "\n").strip()
    if "o. B.." in kor:
        kor = kor.replace("o. B..", "o. B.")
        tipp.append("%s: „o. B..“ → „o. B.“ (doppelter Punkt)" % q)
    zeilen = kor.split("\n")
    titel = zeilen[0].strip()
    rest = "\n".join(zeilen[1:])
    erg = None
    m = re.search(r"(?:^|\n|\s)Ergebnis\s*:?\s*\n?(.*)$", rest, re.S)
    if m:
        erg = satzpunkt(" ".join(m.group(1).split()), q, "Ergebnis")
        rest = rest[:m.start()]
    absaetze = [" ".join(a.split()) for a in re.split(r"\n\s*\n", rest) if a.strip()]
    # einfache Zeilenumbrüche innerhalb eines Absatzes bleiben Zeilen (wie Georg sie setzt)
    absaetze = ["\n".join(" ".join(l.split()) for l in a.split("\n") if l.strip()) for a in re.split(r"\n\s*\n", rest) if a.strip()]
    body = alt["display_name"] + "\n\n" + "\n\n".join(absaetze)
    neu = {"display_name": alt["display_name"], "body": body, "ergebnis": erg or alt.get("ergebnis")}
    if titel != alt["display_name"]:
        tipp.append("%s: Georgs Titel „%s“ – Titel „%s“ bleibt (Umbenennung mit Erkennung = Folgejob)" % (q, titel, alt["display_name"]))
    plan.append({"zeile": i, "quelle": q, "vorlage": key, "freitext": z["Georg: Korrektur (Freitext)"], "alt": alt, "neu": neu})
if "--anwenden" in sys.argv:
    for p in plan:
        T[p["vorlage"]] = p["neu"]
    open(os.path.join(REPO, "templates.json"), "w", encoding="utf-8").write(json.dumps(T, ensure_ascii=False, indent=2) + "\n")
json.dump({"aenderungen": plan, "hinweise": tipp}, open(os.path.join(ARBEIT, "plan_sono.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
md = ["# Plan Ultraschall-Rücklauf Georg 15.12.2026", ""]
for p in plan:
    md += ["## %s → `%s`" % (p["quelle"], p["vorlage"]), "", "**Freitext Georg:**", "```", p["freitext"], "```", "**alt:**", "```",
           p["alt"]["body"], "Ergebnis: " + str(p["alt"].get("ergebnis")), "```", "**neu:**", "```", p["neu"]["body"],
           "Ergebnis: " + str(p["neu"].get("ergebnis")), "```", ""]
md += ["## Hinweise", ""] + ["- " + t for t in tipp]
open(os.path.join(ARBEIT, "plan_sono.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
for p in plan:
    print("-", p["vorlage"], "| erg:", p["neu"]["ergebnis"])
    print(p["neu"]["body"][:400].replace("\n", " ⏎ "))
for t in tipp:
    print("*", t)
