"""Diagnose (nur lesen, kaiscribe-senf-vorschlag-wie-sm-n1): Senf-Ablage + CAS-Leistungen + IB-Lab-Bausteine zu
Diktatnummern (Log „[CAS] Leistungen <nr>: …“, X:\\KaiScribe\\Daten\\senf\\<nr>.json, IB-Lab-Ablage) als JSON-Zeilen
für den maskierten Nachbau am Mac. Nur Befundtext/Struktur – keine Namen (Senf-Ablage hat keine).
Aufruf: python senf_vorschlag_faelle.py 20261216079 20261216042 …
        python senf_vorschlag_faelle.py --tag 20261216   (alle Kompakt-Vorschläge des Tages mit fertiger Senf-Ablage)"""

import json
import os
import re
import sys

nrn = sys.argv[1:]
log = []
for lp in (r"X:\KaiScribe\Programm\rakscribe.log.1", r"X:\KaiScribe\Programm\rakscribe.log"):
    try:
        log += open(lp, encoding="utf-8", errors="replace").read().split("\n")
    except Exception:
        pass
leist, kompakt = {}, {}
for z in log:
    m = re.search(r"\[CAS\] Leistungen (\d{11}): (.*)$", z)
    if m:
        leist[m.group(1)] = [(a, b) for a, b in re.findall(r"([^\s,()]+)\(([^()]*)\)", m.group(2))]
    m = re.search(r"\[KOMPAKT\] (?:Vorschlag )?(\d{11})[^:]*: (.*)$", z)
    if m:
        kompakt.setdefault(m.group(1), []).append(z[1:20] + " " + m.group(2)[:200])


if nrn[:1] == ["--tag"]:
    nrn = sorted(n for n in kompakt if n.startswith(nrn[1]))
for nr in nrn:
    p = os.path.join(r"X:\KaiScribe\Daten\senf", nr + ".json")
    try:
        d = json.load(open(p, encoding="utf-8"))
    except Exception as e:
        d = {"fehler": type(e).__name__}
    print("FALL " + json.dumps({"nr": nr, "leistungen": leist.get(nr) or [], "log": kompakt.get(nr, [])[-8:],
                               "senf": d}, ensure_ascii=True))
print("ENDE")
