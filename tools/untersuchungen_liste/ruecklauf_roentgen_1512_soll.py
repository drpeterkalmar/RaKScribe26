#!/usr/bin/env python3
"""Soll-Fälle je geänderter Röntgen-Vorlage (Georg 15.12.2026): Soll = aus Georgs Text gebaut (nicht aus der Engine),
dann gegen die EXE-Kette geprüft. Aufruf (venv mit numpy): python soll_bauen.py <repo> [--schreiben]"""
import json
import os
import sys

REPO = sys.argv[1]
HIER = os.path.expanduser("~/dev/RaKScribe26-work/roentgen_ruecklauf_n1")  # Arbeitsordner (roentgen.json, plan.json)
sys.path.insert(0, os.path.join(REPO, "tools", "uebung"))
import befund_kette as BK  # noqa: E402
import soll_faelle as SF  # noqa: E402

SONO = "--sono" in sys.argv
plan = json.load(open(os.path.join(HIER, "plan_sono.json" if SONO else "plan.json"), encoding="utf-8"))
rows = (json.load(open(os.path.join(HIER, "alle_2031.json"), encoding="utf-8"))["Ultraschall"] if SONO
        else json.load(open(os.path.join(HIER, "roentgen.json"), encoding="utf-8")))
kopf = rows[0]
kz = {}
for r in rows[1:]:
    d = dict(zip(kopf, list(r) + [""] * (len(kopf) - len(r))))
    kl = [k.strip() for k in d["CAS-Leistungen (Kürzel)"].replace("…", "").split(",") if k.strip()]
    kz[d["Schlüssel"].strip()] = kl
REGEL = "georg-standardbefunde-roentgen-1512"
f = BK.fassung(os.path.join(REPO, "source_code"))
faelle, rot = [], []
for p in plan["aenderungen"]:
    key, neu = p["vorlage"], p["neu"]
    if key.startswith("mammasonographie"):     # Mammo: kein Normalgerüst beim Öffnen (Regel-Register), Maske/Kompakt-Weg
        continue
    titel, rest = neu["body"].split("\n\n", 1)
    soll = "## %s\n\n## Befund\n%s\n\n## Ergebnis\n%s" % (titel, rest.replace("\n\n", "\n"), neu["ergebnis"])
    ku = (kz.get(key) or [None])[0]
    fall = {"id": ("STB-US-" if SONO else "STB-RO-") + key.upper().replace("Ü", "UE").replace("Ä", "AE").replace("Ö", "OE").replace("ß", "SS")[:40],
            "herkunft": "Georg Rücklauf Standardbefunde %s 15.12.2026" % ("Ultraschall" if SONO else "Röntgen") + " (%s)" % p["quelle"],
            "regeln": [REGEL],
            "leistungen": [{"kurz": ku or key[:8], "text": neu["display_name"], "appc": "", "modalitaet": "Sono" if SONO else "Röntgen", "seite": None,
                            "vorlage": key, "ohne_vorlage": False, "bekannt": True}],
            "kuerzel": "rg", "soll": soll}
    ist = SF.exe_ist(f, fall)
    it = SF.norm(ist["text"])
    if it.startswith("## " + titel) and it.split("\n", 1)[1] == SF.norm(soll).split("\n", 1)[1]:
        fall["soll"] = it          # Titelzeile wie die Kette (z. B. „… beidseits“), Befund + Ergebnis = Georgs Text
        if it.split("\n", 1)[0] != "## " + titel:
            print("Titel laut Kette:", it.split("\n", 1)[0])
    ok, grund = SF.vergleichen(fall, ist)
    if not ok:
        rot.append((key, ku, grund, ist["text"][:600]))
    faelle.append(fall)
print("%d Fälle, %d rot" % (len(faelle), len(rot)))
for r in rot:
    print("ROT", r[0], r[1], r[2])
    print(r[3])
    print("---")
if "--schreiben" in sys.argv and not rot:
    pf = os.path.join(REPO, "tests", "regel_register", "soll_faelle.json")
    d = json.load(open(pf, encoding="utf-8"))
    ids = {x["id"] for x in faelle}
    d["faelle"] = [x for x in d["faelle"] if x["id"] not in ids] + faelle
    open(pf, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    print("geschrieben")
