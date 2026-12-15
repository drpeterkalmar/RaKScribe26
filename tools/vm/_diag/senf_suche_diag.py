"""kaiscribe-sm-becken-n1, nur lesen: Senf-Ablagen eines Tages, deren Inhalt ein Muster enthält → RH + Zeilen (maskiert).
Aufruf: x_lauf_mac.py tools/vm/_diag/senf_suche_diag.py <JJJJMMTT> <muster>"""
import glob, json, re, sys
tag, muster = sys.argv[1], re.compile(sys.argv[2].replace("_", " "), re.I)
for f in sorted(glob.glob(r"C:\RaK\opus_senf\senf\%s*.json" % tag)):
    try:
        d = json.load(open(f, encoding="utf-8-sig"))
    except Exception:
        continue
    s = json.dumps(d, ensure_ascii=False)
    if muster.search(s):
        rh = int(f[-8:-5])
        print("== RH", rh, "befund", d.get("befund"), "v", d.get("v"))
        for e in d.get("eintraege") or []:
            print("  E", e.get("id", "")[:2], e.get("untersuchung"), e.get("titel"), re.sub(r"\d{9,}", "<N>", json.dumps(e.get("zeilen"), ensure_ascii=False))[:900])
            if e.get("abgleich"):
                print("    abgleich", json.dumps(e.get("abgleich"), ensure_ascii=False)[:600])
        print("  zeilen", json.dumps(d.get("zeilen"), ensure_ascii=False)[:900])
