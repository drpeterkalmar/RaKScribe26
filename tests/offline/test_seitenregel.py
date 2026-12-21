"""Gate kaiscribe-seitenregel-n1 (Georg 21.12.2026 08:05 + Zwischenlösung 08:16): Seiten-Regel hinter EINEM Schalter.
 1  Regeldatei: seitenregel.modus rg UND kp „aus“ (Umstellung nur auf ausdrückliche Ansage)
 2  aus = unverändert: titel_angleichen gibt den Text Zeichen für Zeichen zurück, keine Seiten-Prüfzeile im Schreibraum
 3  diktat: nur die diktierte Seite zählt (nie aus der Leistung); voll: Punkte 1–4 (Titel + Prüfzeilen)
 4  Prüfzeilen nur im Schreibraum (schreibplatz.risiko), nie im Befundtext/CAS, nie im Diktierweg (RaKScribe/nb_sitzung)
 5  Soll-Fälle: je Stufe/Punkt mindestens ein Fall in tests/regel_register/soll_faelle.json
Aufruf: python3 tests/offline/test_seitenregel.py"""
import json
import pathlib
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
check("1 Regeldatei: rg aus, kp aus", r["modus"] == {"rg": "aus", "kp": "aus"}, r["modus"])
check("1 modus(rg/kp/unbekannt) = aus", sr.modus("rg") == sr.modus("kp") == sr.modus("xy") == sr.modus("") == sr.AUS)
sr.TEST_MODUS = {"rg": "voll"}
check("1 TEST_MODUS je Kürzel (rg voll, kp bleibt aus)", sr.modus("rg") == sr.VOLL and sr.modus("kp") == sr.AUS)
sr.TEST_MODUS = "kaputt"
check("1 unbekannte Stufe = aus", sr.modus("rg") == sr.AUS)
sr.TEST_MODUS = None

KNIE_RE = "## Kniegelenk rechts in 2 Ebenen\n\n## Befund\nKleiner Gelenkerguss.\n\n## Ergebnis\nRegelrechte Darstellung des Kniegelenkes rechts."
S_OHNE = [("Kleiner Gelenkerguss.", "Kleiner Gelenkerguss.")]
S_LI = [("Kniegelenk links.", "Kniegelenk links."), ("Kleiner Gelenkerguss.", "Kleiner Gelenkerguss.")]

# 2 aus = unverändert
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
    check(f"4 {n} kennt die Seiten-Prüfzeilen nicht (nur Schreibraum)", "pruefzeilen(" not in tx or "seitenregel" not in tx)

# 5 Soll-Fälle
faelle = json.loads((ROOT / "tests/regel_register/soll_faelle.json").read_text(encoding="utf-8"))["faelle"]
gedeckt = {x for f in faelle for x in f.get("regeln") or []}
for rid in ("seitenregel-schalter", "seitenregel-zwischenloesung", "seitenregel-p1-diktat-gewinnt",
            "seitenregel-p2-leistung-eindeutig", "seitenregel-p3-beidseits", "seitenregel-p4-erlaubt"):
    check(f"5 Soll-Fall für {rid}", rid in gedeckt)
check("5 Fälle mit Stufe ≠ aus laufen nicht im Browser (Übung hat den Schalter aus)",
      all(f.get("browser") is False for f in faelle if f.get("seitenregel_modus")))

print("FEHLER:", fails)
sys.exit(1 if fails else 0)
