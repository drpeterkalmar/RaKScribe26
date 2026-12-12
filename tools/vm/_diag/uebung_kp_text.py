import json, os, sys
B = r"C:\RaK\kaiscribe_uebung"
g = json.load(open(os.path.join(B, "daten", sys.argv[1], "geruest", sys.argv[3] + ".json"), encoding="utf-8"))
f = g["faelle"][sys.argv[2]]
for k, v in f.items():
    print("=====", k, v.get("ansicht"), v.get("hinweise"))
    print(v.get("text"))
    print("-- senf:", v.get("senf"))
