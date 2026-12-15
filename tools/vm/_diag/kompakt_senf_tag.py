"""Diagnose (nur lesen, kaiscribe-kompakt-lws-becken-n1): alle Kompakt-Vorschläge mit Senf an den Tagen (Log
„[KOMPAKT] Vorschlag <nr> …: … Senf N“) + CAS-Leistungen aus dem Log + Senf-Ablage, als JSON-Zeilen für den Nachbau am Mac.
Aufruf: python kompakt_senf_tag.py 20261210 20261211 …"""
import json, os, re, sys
tage = sys.argv[1:]
log = []
for lp in (r"X:\KaiScribe\Programm\rakscribe.log.1", r"X:\KaiScribe\Programm\rakscribe.log"):
    try:
        log += open(lp, encoding="utf-8", errors="replace").read().split("\n")
    except Exception:
        pass
tage_log = {t[:4] + "-" + t[4:6] + "-" + t[6:] for t in tage}
leist, vorschlag, version = {}, {}, {}
akt_version = ""
for z in log:
    m = re.search(r"KaiScribe (\d+\.\d+\.\d+)", z)
    if m and ("Startup" in z or "[INIT]" in z or "Version" in z):
        akt_version = m.group(1)
    m = re.search(r"\[CAS\] Leistungen (\d{11}): (.*)$", z)
    if m:
        leist[m.group(1)] = [(a, b) for a, b in re.findall(r"([^\s,()]+)\(([^()]*)\)", m.group(2))]
    m = re.search(r"\[KOMPAKT\] Vorschlag (\d{11})[^:]*: (.*)$", z)
    if m and z[1:11] in tage_log:
        vorschlag.setdefault(m.group(1), []).append(z[1:20] + " " + m.group(2))
for nr in sorted(vorschlag):
    if not any("Senf" in s for s in vorschlag[nr]):
        continue
    p = os.path.join(r"X:\KaiScribe\Daten\senf", nr + ".json")
    try:
        d = json.load(open(p, encoding="utf-8"))
    except Exception:
        d = None
    print("FALL " + json.dumps({"nr": nr, "leistungen": leist.get(nr) or [], "log": vorschlag[nr], "senf": d},
                               ensure_ascii=True))
print("ENDE")
