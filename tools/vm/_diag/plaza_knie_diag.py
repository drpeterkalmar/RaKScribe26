"""kaiscribe-geruest-n3, nur lesen: Abend-Läufe (DEXA) 15./18.12. – woher kommt Diktat-Region „knie“ im Plaza-Mitlauf?
Je Lauf: hat stt_roh / ergebnis „knie“? Ausschnitte ±35 Zeichen, Ziffern maskiert. Aufruf: plaza_knie_diag.py 20261215 20261218"""
import glob, json, os, re, sys
from collections import Counter
c = Counter(); bsp = Counter()
for t in sys.argv[1:]:
    for pfad in sorted(glob.glob(r"X:\KaiScribe\Daten\laeufe\%s*.json" % t)):
        b = os.path.basename(pfad)
        try:
            d = json.load(open(pfad, encoding="utf-8"))
        except Exception:
            continue
        stt = str(d.get("stt_roh") or "")
        erg = d.get("ergebnis_vorschlag") or ""
        erg = erg if isinstance(erg, str) else json.dumps(erg, ensure_ascii=False)
        k = "%s|%s|%s" % (t, str(d.get("rechner") or d.get("computer") or "?"), d.get("benutzer"))
        c[k + "|laeufe"] += 1
        c[k + "|stt_knie=%s|erg_knie=%s" % ("knie" in stt.lower(), "knie" in erg.lower())] += 1
        for quelle, txt in (("stt", stt), ("erg", erg)):
            for m in re.finditer(r"(?<![a-zäöüß])knie", txt.lower()):
                bsp[quelle + ": " + re.sub(r"\d", "#", txt[max(0, m.start() - 35):m.start() + 35]).replace("\n", " ")] += 1
        if c[k + "|keys"] == 0:
            c[k + "|keys"] = 1
            print("KEYS %s %s name=%s" % (k, sorted(d.keys())[:40], re.sub(r"\d", "#", b)))
print("ZAEHL " + json.dumps(dict(c), ensure_ascii=False))
for s, n in bsp.most_common(25):
    print("BSP %d %s" % (n, s))
print("ENDE")
