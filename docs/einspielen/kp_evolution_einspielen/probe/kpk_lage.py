# NUR LESEN, nur Zaehler: Log-Stand + Laeufe je Tag/Kuerzel/Version (letzte 10 Tage)
import os, glob, json, re, collections
for p in glob.glob(r"X:\KaiScribe\Programm\rakscribe.log*"):
    zs = open(p, encoding="utf-8", errors="replace").read().split("\n")
    ts = [z[1:20] for z in zs if re.match(r"^\[\d{4}-", z)]
    heute = [z for z in zs if z.startswith("[2026-12-21")]
    print("LOG", os.path.basename(p), os.path.getsize(p), "erst", ts[:1], "letzt", ts[-1:], "heute", len(heute),
          "heute_kompakt", sum("[KOMPAKT]" in z for z in heute), "heute_tb", sum("Traceback" in z for z in heute),
          "heute_kennungen", collections.Counter(m for z in heute for m in re.findall(r"\(([A-Z0-9-]+/[a-z]+)[,)]", z)).most_common(8))
z = collections.Counter()
for p in glob.glob(r"X:\KaiScribe\Daten\laeufe\*.json"):
    try: d = json.load(open(p, encoding="utf-8"))
    except Exception: continue
    t = str(d.get("zeit", ""))[:10]
    if t >= "2026-12-11": z[(t, str(d.get("benutzer", "")), d.get("kaiscribe", ""))] += 1
for k, v in sorted(z.items()): print("LAUF", k, v)
for p in sorted(glob.glob(r"X:\KaiScribe\Daten\**\*.log", recursive=True))[:40]:
    print("ANDERES_LOG", p, os.path.getsize(p))
