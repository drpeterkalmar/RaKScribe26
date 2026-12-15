"""Diagnose (nur lesen, kaiscribe-kompakt-mammo-n1): alle Mammo-Senf-Ablagen eines Tages + CAS-Leistungen aus dem Log,
als JSON-Zeilen (für den Nachbau des Kompakt-Vorschlags am Mac). Aufruf: python kompakt_mammo_tag.py 20261215"""
import glob, json, os, re, sys
tag = sys.argv[1]
log = open(r"X:\KaiScribe\Programm\rakscribe.log", encoding="utf-8", errors="replace").read().split("\n")
leist = {}
for z in log:
    m = re.search(r"\[CAS\] Leistungen (%s\d+): (.*)$" % tag, z)
    if m:
        leist[m.group(1)] = [(a, b) for a, b in re.findall(r"([^\s,()]+)\(([^()]*)\)", m.group(2))]
kp = {m.group(1) for z in log for m in [re.search(r"\[CAS\] Auftrag (%s\d+) \((\w+)\) angenommen" % tag, z)] if m and m.group(2) == "kp"}
for p in sorted(glob.glob(r"X:\KaiScribe\Daten\senf\%s*.json" % tag)):
    try:
        d = json.load(open(p, encoding="utf-8"))
    except Exception:
        continue
    nr = os.path.basename(p)[:-5]
    t = json.dumps(d, ensure_ascii=True)
    ls = leist.get(nr) or []
    if not (re.search(r"mammo|mamma|Vara:|vorbefund", t, re.I) or any("mamm" in v for _k, v in ls)):
        continue
    print("FALL " + json.dumps({"nr": nr, "kp": nr in kp, "leistungen": ls, "senf": d}, ensure_ascii=True))
print("ENDE")
