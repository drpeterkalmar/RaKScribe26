"""kaiscribe-sm-becken-n1 (15.12.2026), nur lesen: SM-Wächter-Ablauf je Diktat des Tages (kp), Senf-Ablage und
IB-Lab-Bausteine der genannten RH-Nummern. Nummern maskiert (RH bleibt). Aufruf:
x_lauf_mac.py tools/vm/_diag/sm_becken_diag.py <JJJJMMTT> <RH,RH,…> [hippo]"""
import glob, json, os, re, sys

tag = sys.argv[1] if len(sys.argv) > 1 else "20261215"
rhs = [int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "107,115,164").split(",") if x]
modus = sys.argv[3] if len(sys.argv) > 3 else ""
iso = f"{tag[:4]}-{tag[4:6]}-{tag[6:]}"
lp = r"X:\KaiScribe\Programm\rakscribe.log"


def m(s):
    s = re.sub(tag + r"(\d{3})\d*", lambda x: "RH" + str(int(x.group(1))), str(s))
    return re.sub(r"\d{9,}", "<N>", s)


zeilen = [l.rstrip() for l in open(lp, encoding="utf-8", errors="replace") if l.startswith("[" + iso)]
print("ZEILEN", len(zeilen))
if modus == "hippo":
    # alle Diktate des Tages mit HIPPO-Baustein
    for f in sorted(glob.glob(r"X:\IBL-Vorbefunde\%s*_hippo.json" % tag)):
        print("HIPPO", m(os.path.basename(f)))
for rh in rhs:
    nr = f"{tag}{rh:03d}"
    print(f"\n===== RH {rh} =====")
    for l in zeilen:
        if nr in l:
            print(m(l)[:260])
    for p in (r"C:\RaK\opus_senf\senf\%s.json" % nr, r"X:\KaiScribe\Daten\senf\%s.json" % nr):
        if os.path.exists(p):
            try:
                d = json.load(open(p, encoding="utf-8-sig"))
            except Exception as e:
                print("SENF", p, "unlesbar", e)
                continue
            print("SENF", p, "status", d.get("status"), "befund", d.get("befund"), "v", d.get("v"))
            for k, v in d.items():
                if k in ("zeilen", "eintraege"):
                    print("  ", k, m(json.dumps(v, ensure_ascii=False))[:3000])
            for k in d:
                if k not in ("zeilen", "eintraege"):
                    print("  key", k, m(json.dumps(d[k], ensure_ascii=False))[:300])
            break
    for f in sorted(glob.glob(r"X:\IBL-Vorbefunde\%s*" % nr)):
        print("IBL", m(os.path.basename(f)))
        if f.endswith((".txt",)):
            print("   ", m(open(f, encoding="utf-8-sig", errors="replace").read())[:800])
        if f.endswith(".json"):
            try:
                d = json.load(open(f, encoding="utf-8-sig"))
                v = d.get("vorbefund") or {}
                print("   ", m(json.dumps({k: v.get(k) for k in ("befundteil", "ergebnis_punkte", "hinweise_fuer_befunder",
                                                              "nicht_zugeordnet")}, ensure_ascii=False))[:1500])
                print("    quellen", m(json.dumps(d.get("quellen"), ensure_ascii=False))[:400], "programm", d.get("programm"))
            except Exception as e:
                print("    unlesbar", e)
