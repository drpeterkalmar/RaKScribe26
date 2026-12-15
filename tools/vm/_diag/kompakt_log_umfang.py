"""Diagnose (nur lesen, kaiscribe-kompakt-lws-becken-n1): welche KaiScribe-Logs gibt es, ab wann, wie viele
Kompakt-Vorschläge je Tag (mit/ohne Senf). Aufruf: python kompakt_log_umfang.py"""
import glob, os, re
for p in sorted(glob.glob(r"X:\KaiScribe\Programm\*.log*") + glob.glob(r"X:\KaiScribe\Daten\**\*.log*", recursive=True)):
    try:
        zs = open(p, encoding="utf-8", errors="replace").read().split("\n")
    except Exception as e:
        print("LOG", p, e); continue
    tage = {}
    erst = next((z[1:11] for z in zs if z.startswith("[20")), "-")
    for z in zs:
        m = re.search(r"^\[(\d{4}-\d\d-\d\d)[^\]]*\] \[KOMPAKT\] Vorschlag (\d{11})[^:]*: (.*)$", z)
        if m:
            t = tage.setdefault(m.group(1), [set(), set()])
            t[0].add(m.group(2))
            if "Senf" in m.group(3):
                t[1].add(m.group(2))
    print("LOG", p, os.path.getsize(p), "ab", erst, {k: (len(a), len(b)) for k, (a, b) in sorted(tage.items())})
