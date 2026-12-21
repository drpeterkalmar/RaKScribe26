# NUR LESEN, Zaehler: Laeufe je Tag/Kuerzel/PC/Maske ab 01.12., Log-Tags heute
import glob, json, collections, re
z = collections.Counter()
for p in glob.glob(r"X:\KaiScribe\Daten\laeufe\*.json"):
    try: d = json.load(open(p, encoding="utf-8"))
    except Exception: continue
    t = str(d.get("zeit", ""))[:10]
    if t >= "2026-12-01": z[(t, str(d.get("benutzer", "")), str(d.get("rechner", ""))[:12], d.get("maske", "") or "-")] += 1
for k, v in sorted(z.items()): print("LAUF", k, v)
tags = collections.Counter()
for x in open(r"X:\KaiScribe\Programm\rakscribe.log", encoding="utf-8", errors="replace"):
    if x.startswith("[2026-12-21"):
        m = re.match(r"^\[[^\]]*\]\s*(\[[A-Za-zÄÖÜ_ -]+\])", x)
        tags[m.group(1) if m else "-"] += 1
print("LOGTAGS_HEUTE", tags.most_common(25))
