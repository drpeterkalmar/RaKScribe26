import json, os, sys, re
B = r"C:\RaK\kaiscribe_uebung"
TAG = "20261209"
sys.path.insert(0, os.path.join(B, "prog"))
import befund_kette as BK
roh = json.load(open(os.path.join(B, "daten", TAG, "roh.json"), encoding="utf-8"))
r = next(x for x in roh["faelle"] if x.get("id") == "RH57")
leist = r.get("leistungen") or []
print("LEIST", [(l.get("kurz"), l.get("vorlage"), l.get("seite")) for l in leist])
k = json.load(open(os.path.join(B, "daten", TAG, "kette.json"), encoding="utf-8"))
ibl = ((k.get("faelle") or {}).get("RH57") or {}).get("ibl") or None
print("IBL-Bausteine", len(ibl or []))
g = {}
for v in ("3.35.11", None):
    p = os.path.join(B, "daten", TAG, "geruest", (v or "prog") + ".json")
    try:
        g = json.load(open(p, encoding="utf-8"))["faelle"]["RH57"]
        print("GERUEST-Datei", v or "prog"); break
    except Exception as e:
        print("kein Geruest", v, type(e).__name__)
ger = (g.get("rg") or {}).get("text") or ""
print("GERUEST Zeichen", len(ger), "Titel", [z[3:] for z in ger.splitlines() if z.startswith("## ") and z[3:] not in ("Befund", "Ergebnis")])
def att(p):
    t = p.rsplit("<untersuchung>", 1)[1].split("</untersuchung>")[0]
    return "## %s\n\n## Befund\nBeschreibung laut Diktat, ausreichend lang.\n\n## Ergebnis\nBefund." % t
D = "Kniegelenk: Geringgradige laterale und maessige mediale Gonarthrose. Zentrierte Lage der Patella, Sulcusneigungswinkel im Normbereich."
for q in (os.path.join(B, "versionen", "3.35.11", "_ks"), os.path.join(B, "prog", "ks")):
    f = BK.fassung(q)
    ant = {}
    for _ in range(6):
        e = f.befund(D, leist, ibl, ant, geruest=ger)
        if e["fertig"]:
            break
        for p in e["prompts"]:
            ant[p["id"]] = att(p["prompt"])
    tit = [z[3:] for z in e["report"].splitlines() if z.startswith("## ") and z[3:] not in ("Befund", "Ergebnis")]
    print("FASSUNG", os.path.basename(os.path.dirname(q)) + "/" + os.path.basename(q), "TITEL", tit)
    print("  VORLAGEN", e["vorlagen"], "HINWEISE", e["hinweise"])
