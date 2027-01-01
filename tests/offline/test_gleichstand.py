"""Gate kaiscribe-ordi-gleichstand-n1 (Georg Riegler 01.01.2027 „immer alles für die Übung und für die Ordi“): die Dauerprüfung
tools/uebung/gleichstand.py ist grün und schlägt bei jeder Art von Abweichung an.  Aufruf: python3 tests/offline/test_gleichstand.py"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools" / "uebung"), str(ROOT / "source_code")]
import gleichstand as G  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅ " if ok else "❌ ") + name + ("" if ok else f"  → {str(detail)[:1500]}"))
    fails += 0 if ok else 1


check("Ordi = Übung für rg", not G.pruefen(), G.pruefen())
R = json.loads(G.lies("nur_befund_regeln.json"))
neu = dict(R, neue_regel={"uebung": ["rg"], "ordi": []})
check("neuer Schalter nur Übung → rot", any("neue_regel" in z for z in G.schalter(neu)))
check("neuer Schalter nur für kp → nicht rot", G.schalter(dict(R, neue_regel={"uebung": ["kp"], "ordi": []})) == G.schalter(R))
check("Ordi ohne Übungs-Liste → rot, wenn rg fehlt", any("neue_regel" in z for z in G.schalter(dict(R, neue_regel={"ordi": []}))))
check("veraltete Ausnahme → rot", any("veraltet" in z for z in G.schalter(dict(R, nachdiktat={"uebung": ["rg"], "ordi": ["rg"]}))))
check("Code fragt nur die Übung → rot", any("x.f" in z for z in G.abfragen({"x": "def f():\n    return gd.UEBUNG.get()\n"})))
check("Code kennt beide → gut", not any("x.f" in z for z in G.abfragen({"x": "def f():\n    return gd.UEBUNG.get() or gd.ORDI.get()\n"})))
app, ts, exe = G.lies("web_app", "src", "App.tsx"), G.lies("web_app", "src", "nurBefund.ts"), G.lies("source_code", "RaKScribe.py") + G.lies("source_code", "nb_sitzung.py")
check("neues Bedienelement im Browser → rot", any("nb-neu" in z for z in G.bedienung(app + '<div className="nb-neues-ding">', ts, exe)))
check("neues Ereignis im Browser → rot", any("zaubern" in z for z in G.bedienung(app + "{ art: 'zaubern' }", ts, exe)))
check("neuer Menüpunkt → rot", any("Menü" in z for z in G.bedienung(app.replace('<button role="menuitem"', '<button role="menuitem"/><button role="menuitem"'), ts, exe)))
check("EXE verliert die Leiste → rot", any("nb-unten" in z for z in G.bedienung(app, ts, exe.replace("self.nb_unten", "self.weg"))))
check("jede Ausnahme hat einen Grund", all(len(v) > 8 for d in (G.SCHALTER, G.ABFRAGEN, G.OHNE_GEGENSTUECK) for v in d.values()))
check("Pflicht in der Freigabe", "tools/uebung/gleichstand.py" in G.lies("tools", "uebung", "freigabe.py"))
print("\nFEHLER:", fails)
sys.exit(1 if fails else 0)
