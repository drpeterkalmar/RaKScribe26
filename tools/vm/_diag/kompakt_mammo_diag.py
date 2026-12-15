"""Diagnose (nur lesen, kaiscribe-kompakt-mammo-n1): Senf-Ablage, Lauf-Dateien und Log-Zeilen einer Diktatnummer.
Aufruf: python kompakt_mammo_diag.py 20261215060"""
import glob, json, os, re, sys
nr = sys.argv[1]
for b in (r"X:\KaiScribe\Daten\senf", r"X:\KaiScribe\senf", r"X:\RaKScribe\senf"):
    p = os.path.join(b, nr + ".json")
    if os.path.isfile(p):
        print("SENF", p)
        print(json.dumps(json.load(open(p, encoding="utf-8")), ensure_ascii=False, indent=1))
for p in sorted(glob.glob(r"X:\KaiScribe\Daten\laeufe\**\*%s*" % nr, recursive=True)):
    print("LAUF", p, os.path.getsize(p))
    try:
        d = json.load(open(p, encoding="utf-8"))
        print(json.dumps(d, ensure_ascii=False, indent=1)[:12000])
    except Exception as e:
        print("  nicht lesbar", e)
logs = glob.glob(r"X:\KaiScribe\Programm\*.log") + glob.glob(r"X:\KaiScribe\Daten\logs\**\*.log", recursive=True) + glob.glob(r"X:\KaiScribe\Daten\log\**\*.log", recursive=True)
print("LOGS", logs)
kurz = nr[-3:].lstrip("0")
for lp in logs:
    try:
        zs = open(lp, encoding="utf-8", errors="replace").read().split("\n")
    except Exception as e:
        print("LOG", lp, e); continue
    idx = [i for i, z in enumerate(zs) if nr in z]
    if not idx:
        continue
    print("=== LOG", lp, len(idx), "Treffer")
    a, e = max(0, idx[0] - 5), min(len(zs), idx[-1] + 60)
    for z in zs[a:e]:
        if "2026-12-15" in z or z.startswith(" ") or "[" in z:
            print(z[:400])
