import json, os, sys
B = r"C:\RaK\kaiscribe_uebung"
sys.path.insert(0, os.path.join(B, "prog"))
import befund_kette as BK
d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "p3.json"), encoding="utf-8"))
f = BK.fassung(os.path.join(B, "versionen", sys.argv[1], "_ks") if len(sys.argv) > 1 else os.path.join(B, "prog", "ks"))
ant = {}
for _ in range(5):
    e = f.befund(d["diktat"], [dict(x) for x in d["leist"]], None, ant)
    if e["fertig"]:
        break
    for p in e["prompts"]:
        ant[p["id"]] = d["ki"]
print("GLEICH_WIE_EXE", e["report"] == d["exe"])
print("TITEL", [z for z in e["report"].splitlines() if z.startswith("## ")])
print("HINWEISE", e["hinweise"])
print(e["report"])
