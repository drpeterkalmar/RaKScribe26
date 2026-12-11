import json, os, sys
B = r"C:\RaK\kaiscribe_uebung"
sys.path.insert(0, os.path.join(B, "prog"))
import befund_kette as BK
roh = json.load(open(os.path.join(B, "daten", "20261209", "roh.json"), encoding="utf-8"))
r = next(x for x in roh["faelle"] if x.get("id") == "RH46")
leist = r.get("leistungen") or []
print("LEIST", [(l.get("kurz"), l.get("vorlage"), l.get("seite")) for l in leist])
k = json.load(open(os.path.join(B, "daten", "20261209", "kette.json"), encoding="utf-8"))
print("KETTE faelle_mit_ibl", len(k.get("faelle") or {}), "RH46" in (k.get("faelle") or {}))
def att(p):
    t = p.rsplit("<untersuchung>", 1)[1].split("</untersuchung>")[0]
    return "## %s\n\n## Befund\nBeschreibung laut Diktat, ausreichend lang.\n\n## Ergebnis\nBefund." % t
D = "Phlebographie unauffaellig."
for q in (os.path.join(B, "versionen", "3.35.10", "_ks"), os.path.join(B, "prog", "ks")):
    f = BK.fassung(q)
    ant = {}
    for _ in range(5):
        e = f.befund(D, leist, None, ant)
        if e["fertig"]:
            break
        for p in e["prompts"]:
            ant[p["id"]] = att(p["prompt"])
    tit = [z[3:] for z in e["report"].splitlines() if z.startswith("## ") and z[3:] not in ("Befund", "Ergebnis")]
    print("FASSUNG", os.path.basename(os.path.dirname(q)) + "/" + os.path.basename(q), "TITEL", tit)
    print("  VORLAGEN", e["vorlagen"], "HINWEISE", e["hinweise"])
