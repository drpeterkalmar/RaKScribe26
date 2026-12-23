"""Gate kaiscribe-seitenregel-n1 (Georg 21.12.2026 08:05 + Zwischenlösung 08:16): Seiten-Regel hinter EINEM Schalter.
 1  Regeldatei: seitenregel.modus rg UND kp „bild“ (Ansage Peter + Georg 22.12.2026), unbekannte Kürzel „aus“
 2  aus = unverändert: titel_angleichen gibt den Text Zeichen für Zeichen zurück, keine Seiten-Prüfzeile im Schreibraum
 3  diktat: nur die diktierte Seite zählt (nie aus der Leistung); voll: Punkte 1–4 (Titel + Prüfzeilen)
 4  Prüfzeilen nur im Schreibraum (schreibplatz.risiko), nie im Befundtext/CAS, nie im Diktierweg (RaKScribe/nb_sitzung)
 5  Soll-Fälle: je Stufe/Punkt mindestens ein Fall in tests/regel_register/soll_faelle.json
 6  bild: Marker der Plaza-Bilder, Mehrheit, rote Zeile, Schreibraum-Zeile, Nachkommen der Marker in der EXE
Aufruf: python3 tests/offline/test_seitenregel.py"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import schreibplatz as sp  # noqa: E402
import seitenregel as sr  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅ " if ok else "❌ ") + name + ("" if ok else f"  → {str(detail)[:600]}"))
    fails += 0 if ok else 1


# 1 Schalter
r = json.loads((ROOT / "nur_befund_regeln.json").read_text(encoding="utf-8"))["seitenregel"]
check("1 Regeldatei: rg bild, kp bild", r["modus"] == {"rg": "bild", "kp": "bild"}, r["modus"])
check("1 modus: rg/kp bild, unbekannt aus", sr.modus("rg") == sr.modus("kp") == sr.BILD and sr.modus("xy") == sr.modus("") == sr.AUS)
sr.TEST_MODUS = {"rg": "voll"}
check("1 TEST_MODUS je Kürzel (rg voll, ungenanntes kp bleibt Vorgabe)", sr.modus("rg") == sr.VOLL and sr.modus("kp") == sr.BILD)
sr.TEST_MODUS = "kaputt"
check("1 unbekannte Stufe = aus", sr.modus("rg") == sr.AUS)
sr.TEST_MODUS = None

KNIE_RE = "## Kniegelenk rechts in 2 Ebenen\n\n## Befund\nKleiner Gelenkerguss.\n\n## Ergebnis\nRegelrechte Darstellung des Kniegelenkes rechts."
S_OHNE = [("Kleiner Gelenkerguss.", "Kleiner Gelenkerguss.")]
S_LI = [("Kniegelenk links.", "Kniegelenk links."), ("Kleiner Gelenkerguss.", "Kleiner Gelenkerguss.")]

# 2 aus = unverändert
sr.TEST_MODUS = "aus"
for k in ("rg", "kp"):
    for s in (S_OHNE, S_LI):
        check(f"2 {k} aus: Text unverändert ({s[0][0]})", sr.titel_angleichen(KNIE_RE, s, k) == (KNIE_RE, []))
L_RE = [{"text": "Kniegelenk re. 2 Ebenen", "seite": "rechts"}]
TEXT_LI = KNIE_RE.replace("rechts", "links")
ev = [{"art": "diktat", "text": "Kniegelenk links. Kleiner Gelenkerguss.", "ton": [0.0, 4.0]}]
d = sp.abgabe(sp.neu(), TEXT_LI, ev, None, leistungen=L_RE)
check("2 Schreibraum ohne Seiten-Prüfzeile bei Schalter aus (rg, kp)",
      not any("Leistung prüfen" in x["grund"] for k in ("rg", "kp") for x in sp.risiko(d["fassungen"][-1], k)))

# 3 diktat / voll
t, a = sr.titel_angleichen(KNIE_RE, S_OHNE, "rg", sr.DIKTAT)
check("3 diktat: Diktat ohne Seite → keine Leistungsseite in Titel und Standardtext",
      t.startswith("## Kniegelenk in 2 Ebenen") and "rechts" not in t and a, t)
t, a = sr.titel_angleichen(KNIE_RE, S_LI, "rg", sr.DIKTAT)
check("3 diktat: diktierte Seite in Titel + Standardtext", t.startswith("## Kniegelenk links in 2 Ebenen") and "rechts" not in t, t)
t, a = sr.titel_angleichen(KNIE_RE, S_OHNE, "rg", sr.VOLL)
check("3 voll P2: ohne Diktat-Seite bleibt die eindeutige Leistungsseite", t == KNIE_RE and not a, t)
t, _a = sr.titel_angleichen(KNIE_RE, S_LI, "rg", sr.VOLL)
check("3 voll P1: Diktat links gewinnt", t.startswith("## Kniegelenk links in 2 Ebenen"), t)
HG = "## Handgelenk beidseits in 2 Ebenen\n\n## Befund\nRegelrecht.\n\n## Ergebnis\nScapholunärer Spalt links erweitert."
t, _a = sr.titel_angleichen(HG, [("Scapholunärer Spalt links erweitert.",) * 2], "rg", sr.VOLL)
check("3 voll P4: Pathologie einer Seite → bleibt beidseits", t == HG, t)
t, _a = sr.titel_angleichen(HG, [("Handgelenk links.",) * 2, ("Scapholunärer Spalt erweitert.",) * 2], "rg", sr.VOLL)
check("3 voll P3: gesprochener Titel einseitig → Titel links", t.startswith("## Handgelenk links in 2 Ebenen"), t)
check("3 Kombi-Titel Becken + Hüfte behält Wortlaut", sr._titel_auf("Beckenübersicht und Hüftgelenke beidseits in 2 Ebenen", "rechts")
      == "Beckenübersicht und Hüftgelenk rechts in 2 Ebenen")
sr.TEST_MODUS = {"rg": "voll"}
gr = [x["grund"] for x in sp.risiko(d["fassungen"][-1], "rg")]
check("3 voll: Prüfzeile im Schreibraum (rg)", "Seite Leistung rechts ≠ Diktat links – Leistung prüfen" in gr, gr)
check("3 voll nur rg: kp ohne Seiten-Prüfzeile", not any("Leistung prüfen" in x["grund"] for x in sp.risiko(d["fassungen"][-1], "kp")))
# 4 nie im Befund/CAS
check("4 cas_text ohne Prüfzeile, Befundtext unverändert", d["fassungen"][-1]["text"] == TEXT_LI
      and "Leistung prüfen" not in sp.cas_text(TEXT_LI)[0])
sr.TEST_MODUS = None
for n in ("RaKScribe.py", "nb_sitzung.py", "kompakt.py"):
    tx = (ROOT / "source_code" / n).read_text(encoding="utf-8")
    check(f"4 {n} kennt die Seiten-Prüfzeilen nicht (nur Schreibraum)", not re.search(r"(?:seitenregel|_sr)\.pruefzeilen", tx))

# 5 Soll-Fälle
faelle = json.loads((ROOT / "tests/regel_register/soll_faelle.json").read_text(encoding="utf-8"))["faelle"]
gedeckt = {x for f in faelle for x in f.get("regeln") or []}
for rid in ("seitenregel-schalter", "seitenregel-zwischenloesung", "seitenregel-p1-diktat-gewinnt",
            "seitenregel-p2-leistung-eindeutig", "seitenregel-p3-beidseits", "seitenregel-p4-erlaubt"):
    check(f"5 Soll-Fall für {rid}", rid in gedeckt)
check("5 Fälle mit Stufe ≠ aus laufen nicht im Browser (Übung hat den Schalter aus)",
      all(f.get("browser") is False for f in faelle if f.get("seitenregel_modus")))

# 6 Stufe „bild“ (kaiscribe-seite-aus-plaza-bild-n1)
def ab(*e, status="laeuft"):
    return {"status": status, "eintraege": [{"bildgeraet": g, "bildseite": {k: {"s": s, "n": n} for k, (s, n) in b.items()}}
                                            for g, b in e]}


check("6 Geräte aus der Regeldatei", sr.bild_geraete() == set(r["bild_geraete"]) and sr.bild_geraete() <= set(sr.BILD_GERAETE))
check("6 Marker R/L/beide/unsicher", sr.bild_seiten(ab(("Multix", {"knie": ("R", 2), "hand": ("?", 1), "schulter": ("B", 2)})))
      == {"knie": ("rechts", 2), "hand": ("", 1), "schulter": ("beidseits", 2)})
check("6 Fuß + Sprunggelenk uneinig → nicht sicher", sr.bild_seiten(ab(("Multix", {"fuss": ("R", 2), "sprunggelenk": ("L", 2)}))) == {"fuss": ("", 4)})
check("6 zwei Einträge einig → sicher, uneinig → nicht", sr.bild_seiten(ab(("Multix", {"knie": ("R", 2)}), ("Luminos", {"knie": ("R", 1)}))) == {"knie": ("rechts", 3)}
      and sr.bild_seiten(ab(("Multix", {"knie": ("R", 2)}), ("Luminos", {"knie": ("L", 1)}))) == {"knie": ("", 3)})
check("6 Gerät nicht freigegeben → nicht sicher", sr.bild_seiten(ab(("Luminos", {"knie": ("R", 2)})), {"Multix"}) == {"knie": ("", 2)})
for kaputt in (None, {}, {"eintraege": None}, {"eintraege": [None, {}, {"bildseite": []}, {"bildseite": {"knie": "R"}}, {"bildseite": {"x": {"s": "R"}}}]}):
    check(f"6 kaputte/leere Ablage harmlos ({str(kaputt)[:40]})", sr.bild_seiten(kaputt) == {} and sr.bild_anwenden(KNIE_RE, S_LI, "rg", kaputt, L_RE, sr.BILD) == (KNIE_RE, [], []))
LI = ab(("Multix", {"knie": ("L", 2)}))
for m in (sr.AUS, sr.DIKTAT, sr.VOLL):
    check(f"6 Stufe {m}: Bild ohne Wirkung", sr.bild_anwenden(KNIE_RE, S_LI, "rg", LI, L_RE, m) == (KNIE_RE, [], []) and sr.leistung_pruefen(TEXT_LI, "rg", LI, L_RE, m) == [])
check("6 bild: Titel-Regel der anderen Stufen greift nicht", sr.titel_angleichen(KNIE_RE, S_LI, "rg", sr.BILD) == (KNIE_RE, []))
t, a, rot = sr.bild_anwenden(KNIE_RE, S_LI, "rg", LI, L_RE, sr.BILD)
check("6 Bild + Diktat links → still links, auch im Standardsatz", t == TEXT_LI and a and not rot, (t, rot))
check("6 … Leistung widerspricht → Schreibraum-Zeile", sr.leistung_pruefen(t, "rg", LI, L_RE, sr.BILD)
      == ["Kniegelenk links in 2 Ebenen: Leistung rechts ≠ Bild/Diktat links – Leistung prüfen"])
alt = KNIE_RE.replace("\n\n## Ergebnis", "\n" + sr.ROT_LEISTUNG.format(name="Kniegelenk in 2 Ebenen", bild="links", leistung="rechts") + "\n\n## Ergebnis")
t, a, rot = sr.bild_anwenden(alt, S_LI, "rg", LI, L_RE, sr.BILD)
check("6 alte rote Zeile weg, sobald das Diktat die Seite klärt", "⚠" not in t and not rot and "Kniegelenk links" in t, t)

# 6b EXE: Marker kommen nach dem Öffnen → unberührtes Gerüst einmal neu, sonst nichts anfassen (Methode ohne Tk)
import ast  # noqa: E402
import types  # noqa: E402
quelle = (ROOT / "source_code/RaKScribe.py").read_text(encoding="utf-8")
fn = {n.name: n for n in ast.walk(ast.parse(quelle)) if isinstance(n, ast.FunctionDef) and n.name in ("_senf_bild", "_senf_bild_neu")}
fehler = []
raum = {"_sr": sr, "_js": types.SimpleNamespace(READY="r", ERROR="e"), "log": lambda *_: None, "log_exception": fehler.append}
exec(compile(ast.Module(body=list(fn.values()), type_ignores=[]), "RaKScribe.py", "exec"), raum)


def fall(ereignisse=(), hand=False, zustand="r", kompakt=False, unberuehrt=True):
    gez = []
    st = types.SimpleNamespace(text="neu")
    s = types.SimpleNamespace(nr="1", ereignisse=list(ereignisse), basis="", stand=types.SimpleNamespace(text="alt"), bild=None,
                              hand_geaendert=lambda _f: hand, start=lambda: st)
    o = types.SimpleNamespace(_cas=types.SimpleNamespace(nr="1", benutzer="rg"), _senf=types.SimpleNamespace(daten=LI), _nb=s, _kompakt=kompakt,
                              _job=types.SimpleNamespace(zustand=zustand), result_text=types.SimpleNamespace(get=lambda *_: "alt"),
                              _nb_anwenden=lambda x, schritt=True: gez.append(x.text), _kp_unberuehrt=lambda: unberuehrt,
                              _kp_vorschlag_pruefen=lambda g: gez.append(g))
    o._senf_bild = lambda: raum["_senf_bild"](o)
    raum["_senf_bild_neu"](o)
    raum["_senf_bild_neu"](o)
    return gez, s.bild


sr.TEST_MODUS = "aus"
check("6b Schalter aus → nichts", fall() == ([], None), fall())
sr.TEST_MODUS = "bild"
check("6b unberührt → genau einmal neu gezeigt", fall() == (["neu"], LI), fall())
check("6b schon diktiert / von Hand geändert → Feld bleibt, Marker zählt ab jetzt", fall(ereignisse=[1]) == ([], LI) and fall(hand=True) == ([], LI))
check("6b Aufnahme läuft → nichts anfassen", fall(zustand="rec") == ([], None))
check("6b Kompakt unberührt → Vorschlag neu, sonst nicht", fall(kompakt=True)[0] == ["Seite im Bild"] and fall(kompakt=True, unberuehrt=False)[0] == [])
check("6b ohne Ausnahme", not fehler, fehler)
sr.TEST_MODUS = None
# 6c EXE-Weg Kompakt beim Öffnen (Abnahme 23.12.: Kontext ohne Auftrag → Kürzel leer → Bild wirkte bei kp nicht)
import cas_vorlagen as cv  # noqa: E402
import kompakt as kp  # noqa: E402
import pipeline as pl  # noqa: E402

fn = {n.name: n for n in ast.walk(ast.parse(quelle)) if isinstance(n, ast.FunctionDef) and n.name == "_kp_vorschlag_bauen"}
T = json.loads((ROOT / "templates.json").read_text(encoding="utf-8"))
raum = {"_kp": kp, "RADIOLOGY_TEMPLATES": T, "CFG": types.SimpleNamespace(), "log": lambda *_: None,
        "log_exception": lambda *_: None, "_pipeline_kontext": lambda cas=None, ibl=None: pl.Kontext(templates=T, display_names={}, prompt="", llm=lambda p: "", cas=cas)}
exec(compile(ast.Module(body=list(fn.values()), type_ignores=[]), "RaKScribe.py", "exec"), raum)
for k in ("kp", "rg"):
    leist = [{"kurz": "hüop", "text": "Hüftgelenk bei Endoprothese", "appc": "", "modalitaet": "Röntgen", "seite": None,
              "vorlage": "hüftprothese", "ohne_vorlage": False, "bekannt": True}]
    a = types.SimpleNamespace(leistungen=leist, benutzer=k, ibl=[])
    bild = {"eintraege": [{"bildgeraet": "Multix", "bildseite": {"huefte": {"s": "R", "n": 2}}}]}
    o = types.SimpleNamespace(_ibl_an=lambda: False, _cas_hinweis_fuer_lauf=lambda: cv.CasHinweis(leist, T),
                              _ibl_fuer_lauf=lambda: None, _kp_senf_daten=lambda: None, _senf_bild=lambda: bild)
    v = raum["_kp_vorschlag_bauen"](o, a)
    check(f"6c {k}: Vorschlag beim Öffnen hat die Seite aus dem Bild", v is not None and "rechts" in v.text.splitlines()[0],
          v and v.text[:80])
for rid in ("mehrheit", "diktat-rot", "leistung", "seitenlos", "kein-marker", "ausnahmen"):
    check(f"6 Soll-Fall für seite-bild-{rid}", f"seite-bild-{rid}" in gedeckt)

print("FEHLER:", fails)
sys.exit(1 if fails else 0)
