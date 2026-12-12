"""Diagnose (nur lesen): Übung Tag/Fall – Leistungen roh/anonym, Gerüst-Titel je Version, ng.geruest live gerechnet."""
import json, os, re, sys
B = r"C:\RaK\kaiscribe_uebung"
tag = sys.argv[1] if len(sys.argv) > 1 else "20261209"
fid = sys.argv[2] if len(sys.argv) > 2 else "RH57"
d = os.path.join(B, "daten", tag)
def lies(p):
    try:
        with open(p, encoding="utf-8") as f: return json.load(f)
    except Exception as e: return {"_fehler": str(e)}
roh = lies(os.path.join(d, "roh.json")); an = lies(os.path.join(d, "anonym.json"))
print("ROH stand", roh.get("stand"), "version", roh.get("version"))
r = next((x for x in roh.get("faelle") or [] if x.get("id") == fid), None)
a = next((x for x in an.get("faelle") or [] if x.get("id") == fid), None)
if r:
    for l in r.get("leistungen") or []:
        print("ROH-L", {k: l.get(k) for k in ("kurz", "text", "modalitaet", "seite", "vorlage", "ohne_vorlage", "bekannt")})
    print("ROH-DB", [{k: l.get(k) for k in ("kurz", "text", "untersuchung")} for l in r.get("db_leistungen") or []])
if a:
    print("ANON-L", a.get("leistungen"), "kuerzel", a.get("kuerzel"))
# Statistik roh: wieviele Leistungen mit vorlage über alle Tage
for t in sorted(os.listdir(os.path.join(B, "daten"))):
    rr = lies(os.path.join(B, "daten", t, "roh.json"))
    ls = [l for f in rr.get("faelle") or [] for l in f.get("leistungen") or []]
    print("TAG", t, "roh", "ja" if "faelle" in rr else "nein", "leist", len(ls), "mit_vorlage", sum(1 for l in ls if l.get("vorlage")),
          "stand", rr.get("stand"), "geruest", sorted(os.listdir(os.path.join(B, "daten", t, "geruest"))) if os.path.isdir(os.path.join(B, "daten", t, "geruest")) else "-")
gd = os.path.join(d, "geruest")
for n in sorted(os.listdir(gd)) if os.path.isdir(gd) else []:
    g = lies(os.path.join(gd, n))
    f = (g.get("faelle") or {}).get(fid) or {}
    for k, v in f.items():
        txt = v.get("text") or ""
        print("GER", n, g.get("stand"), k, v.get("ansicht"), "normal" if v.get("normal") else "-",
              [z for z in txt.split("\n") if z.startswith("## ")], "zeilen", len(txt.splitlines()))
# Brücke importierbar?
for p in (r"C:\RaK\kaiscribe_lernen\prog\bruecke", r"C:\RaK\kaiscribe_lernen\prog", r"C:\RaKScribe-Py\ris-mods\bruecke"):
    print("BRUECKE-PFAD", p, os.path.isdir(p), os.path.isfile(os.path.join(p, "leistungen.py")))
print("PROG", sorted(os.listdir(os.path.join(B, "prog"))))
ks = os.path.join(B, "prog", "ks")
print("KS normalgeruest", os.path.isfile(os.path.join(ks, "normalgeruest.py")))
m = lies(os.path.join(B, "versionen", "manifest.json")); print("MANIFEST", {k: m.get(k) for k in ("live", "morgen", "aelter")})
