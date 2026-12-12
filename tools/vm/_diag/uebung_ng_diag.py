"""Diagnose (nur lesen): normalgeruest.geruest für einen Fall mit einer Fassung direkt rechnen, Ausnahme zeigen."""
import hashlib, json, os, sys, traceback
B = r"C:\RaK\kaiscribe_uebung"
tag, fid = sys.argv[1], sys.argv[2]
ver = sys.argv[3] if len(sys.argv) > 3 else ""
vo = os.path.join(B, "versionen")
print("VERSIONEN", sorted(os.listdir(vo)) if os.path.isdir(vo) else "-")
quelle = os.path.join(vo, ver, "_ks") if ver else os.path.join(B, "prog", "ks")
print("QUELLE", quelle, os.path.isdir(quelle))
for n in ("geruest.py",):
    p = os.path.join(B, "prog", n); print("PROG-SHA", n, hashlib.sha1(open(p, "rb").read()).hexdigest()[:12])
sys.path.insert(0, os.path.join(B, "prog"))
import geruest as G
with open(os.path.join(B, "daten", tag, "roh.json"), encoding="utf-8") as f:
    roh = json.load(f)
r = next(x for x in roh["faelle"] if x.get("id") == fid)
ks = G.Ks(quelle)
print("CONFIG", ks.config_pfad, "kompakt", getattr(ks.cfg, "kompakt", None), "geruest_aus", getattr(ks.cfg, "geruest_aus", None))
print("normal_an rg", ks.normal_an("rg"), "ng", ks.ng)
leist = [dict(x) for x in r["leistungen"]]
rechner = G.Neurechner()
liste = G.ibl_liste(ks.sm, G.IBL_ABLAGE, str(r.get("nr") or ""), rechner)
bausteine = ks.ibl.aus_liste(liste)
print("IBL module", [b.label for b in bausteine])
cas = ks.cv.CasHinweis(leist, ks.templates)
print("CAS alle", [(l.kurz, l.vorlage, l.spezifisch, l.vorlage in ks.templates, ks.ng.ist_mammo(l)) for l in cas.alle])
print("ng.aktiv", ks.ng.aktiv(cas, ks.templates), "AN", ks.ng.AN)
try:
    ctx = ks.kontext(leist, bausteine)
    g = ks.ng.geruest(leist, ks.templates, ctx, bausteine if ctx.ibl is not None else None)
    print("GERUEST", None if g is None else [z for z in g.text.split("\n") if z.startswith("## ")])
except Exception:
    traceback.print_exc()
aus, n = ks.fall(r, ["rg"], G.IBL_ABLAGE, rechner)
print("FALL rg normal", aus["rg"].get("normal"), "hinweise", aus["rg"]["hinweise"], [z for z in aus["rg"]["text"].split("\n") if z.startswith("## ")])
