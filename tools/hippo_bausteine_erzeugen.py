"""HIPPO-Bausteine für tests/offline/test_ibl_hippo_text.py erzeugen (kai-sonntag-kaiscribe-hippo-rot-n1, Kanban #527).
Mit dem Code von ris-mods (Abholer ibl/vorbefund.py + ibl/hippo_ergebnis.py, Brücke bruecke/ibl_bausteine.py) und den
echten Fällen vom 18.11.2026 aus ris-mods ibl/tests/fixtures_hippo/faelle_20261118.json (anonym: lfd. Nr. + TT.MM., nur
Messwerte) – dieselben Eingaben wie ris-mods ibl/tests/test_hippo_ergebnis.py (test_faelle_20261118).
Aufruf: python3 tools/hippo_bausteine_erzeugen.py [Pfad zu ris-mods] [--bld-seite aus|hippo|abstand]
        → tests/offline/hippo_bausteine.json   (Standard = Schalter des Abholers, ab 1.3.17 „aus“)"""
import json, pathlib, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
RM = pathlib.Path(ARGS[0] if ARGS else pathlib.Path.home() / "dev" / "ris-mods")
BLD = sys.argv[sys.argv.index("--bld-seite") + 1] if "--bld-seite" in sys.argv else None
sys.path[:0] = [str(RM / "ibl"), str(RM / "bruecke")]
from gemeinsam import kataloge_laden, regeln_laden  # noqa: E402
from vorbefund import erstelle_vorbefund  # noqa: E402
import ibl_bausteine as BR  # noqa: E402  (Brücke)

K, R = kataloge_laden(), regeln_laden()
if BLD:
    R = dict(R, hippo=dict(R["hippo"], ergebnistext=dict(R["hippo"]["ergebnistext"], bld_seite=BLD)))


def huefte(seite, lce=None, ai=None, ccd=None, kennung="b1", region="Becken"):
    m = {k: {"wert": str(v), "einheit": "deg"} for k, v in (("lce_winkel", lce), ("acetabulumindex", ai),
                                                              ("ccd_winkel", ccd)) if v is not None}
    return {"modul": "HIPPO", "seite": seite, "messungen": m, "qualitaet": {"status": "ok"},
            "aufnahme": {"id": kennung, "kopf": "ok", "region": region, "projektion": "ap", "projektion_text": "a.p."}}


def becken(phd=None, lld=None, tiefer=None, kuerzer=None, prothese=(), alter_monate=600, kennung="b1", troch=None,
           region="Becken"):
    m = {}
    if phd is not None:
        m["beckenhoehendifferenz"] = {"wert": str(phd), "einheit": "mm"}
    if lld is not None:
        m["beinlaengendifferenz"] = {"wert": str(lld), "einheit": "mm"}
    return {"modul": "HIPPO", "seite": None, "messungen": m, "qualitaet": {"status": "ok"},
            "hippo": {"becken_tiefer": tiefer, "bein_kuerzer": kuerzer, "prothese": list(prothese),
                      "alter_monate": alter_monate,
                      **({"trochanter_mm": {"rechts": troch[0], "links": troch[1]}} if troch else {})},
            "aufnahme": {"id": kennung, "kopf": "ok", "region": region, "projektion": "ap", "projektion_text": "a.p."}}


def baustein(nr, vorbefund):
    accno = f"T-{nr}"
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / f"{accno}_hippo.json"
        p.write_text(json.dumps({"format": BR.FORMAT, "accession_number": accno, "modul": "hippo",
                                 "modul_name": "IB Lab HIPPO", "version": 1, "aktualisiert": "2026-11-18T10:00:00",
                                 "vorbefund": vorbefund}, ensure_ascii=False, default=str), encoding="utf-8")
        return BR.fuer_rakscribe(BR.baustein_lesen(str(p), accno, "hippo"))


fix = json.loads((RM / "ibl" / "tests" / "fixtures_hippo" / "faelle_20261118.json").read_text(encoding="utf-8"))
out = []
for f in fix["faelle"]:
    ein = []
    for a in f["aufnahmen"]:
        ein += [huefte(s, **w, kennung=a["kennung"], region=a["region"]) for s, w in a["seiten"].items()]
        if a.get("becken"):
            ein.append(becken(**a["becken"], kennung=a["kennung"], region=a["region"]))
    b = baustein(f["nr"], erstelle_vorbefund(ein, K, R))
    b["ziffer"] = 1                       # wie im Test (eine Ziffer je Accession)
    b.setdefault("alter", f["alter_jahre"])
    out.append({"nr": f["nr"], "datum": f["datum"], "baustein": b})
ziel = ROOT / "tests" / "offline" / "hippo_bausteine.json"
ziel.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8")
print(f"{len(out)} Bausteine → {ziel.relative_to(ROOT)}")
