"""Gate kaiscribe-stt-risiko-pruefung-n1 (Go Georg 20.12.2026): STT-Risikoprüfung Seite/Verneinung/Zahl.
 1  jeder Soll-Fall (tests/regel_register/stt_risiko_faelle.json): die Prüfung findet genau die erwarteten Fehlerarten
 2  Anzeige NUR im Schreibraum/Vidier-Ansicht: schreibplatz.ansicht liefert „risiko“; kp-Schalter aus; Schalter „an“=false → nichts
 3  nie im Diktat/Befund/CAS: cas_text ohne Prüfzeile, Befundtext unverändert, kein Risiko-Aufruf in RaKScribe.py/nb_sitzung.py
 4  Zählung (Korrektur-Diff) erkennt Seite/Verneinung/Zahl
Aufruf: python3 tests/offline/test_stt_risiko.py"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
sys.path.insert(0, str(ROOT / "tools" / "uebung"))
import schreibplatz as sp  # noqa: E402
import stt_risiko as sr  # noqa: E402
import stt_risiko_zaehlung as Z  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅ " if ok else "❌ ") + name + ("" if ok else f"  → {str(detail)[:600]}"))
    fails += 0 if ok else 1


faelle = json.loads((ROOT / "tests/regel_register/stt_risiko_faelle.json").read_text(encoding="utf-8"))["faelle"]
check("1 mindestens je Art ein Soll-Fall mit Fund", {a for f in faelle for a in f["erwartet"]} == {"seite", "verneinung", "zahl"})
for f in faelle:
    funde = Z.fassung_funde(f["befund"], [{"art": "diktat", "text": f["diktat"], "ton": [0.0, 5.0]}], f["leistungen"])
    arten = sorted({x["art"] for x in funde})
    check(f"1 {f['id']}: Prüfung findet {f['erwartet'] or 'nichts'}", arten == sorted(f["erwartet"]), (arten, [x["grund"] for x in funde]))
    if f["erwartet"]:
        check(f"1 {f['id']}: Fund hat Satz, Grund, Ton-Sprung", all(x["satz"] and x["grund"] and x["ton"] and x["anzeige"].startswith("⚠") for x in funde), funde)

# 2 Schalter
f0 = faelle[0]
d = sp.abgabe(sp.neu(), f0["befund"], [{"art": "diktat", "text": f0["diktat"], "ton": [0.0, 5.0]}], None, leistungen=f0["leistungen"])
a = sp.ansicht(d)
check("2 ansicht liefert risiko (rg an)", bool(a["risiko"]), a.get("risiko"))
check("2 kp aus (Peters Wort fehlt)", not sr.aktiv("kp", {"kuerzel": ["rg"], "kp_an": False}) and sr.aktiv("rg", {"kuerzel": ["rg"]}))
check("2 Regel-Datei: kp_an false", sp.nb.regeln()["stt_risiko"]["kp_an"] is False and sp.nb.regeln()["stt_risiko"]["kuerzel"] == ["rg"])
check("2 kp-Fassung bekommt keine Zeile", sp.risiko(d["fassungen"][-1], "kp") == [])

# 3 nie im Diktat / Befund / CAS
check("3 Befundtext unverändert, cas_text ohne Prüfzeile/Marke", d["fassungen"][-1]["text"] == f0["befund"]
      and "⚠" not in a["cas"] and "Seite im" not in a["cas"], a["cas"])
for n in ("RaKScribe.py", "nb_sitzung.py", "nur_befund.py", "einfuegen.py", "sm_einfuegen.py", "pipeline.py"):
    t = (ROOT / "source_code" / n).read_text(encoding="utf-8")
    check(f"3 {n} ruft die Risikoprüfung nicht auf (nur Schreibraum/Vidier)", "stt_risiko" not in t and "sp.risiko" not in t)

# 4 Zählung
z, n = Z.korrekturen_zaehlen([
    {"tag": "20261201", "rh": "RH1", "kuerzel": "rg", "quelle": "browser", "diff": [["-", "Arthrose links."], ["+", "Arthrose rechts."]]},
    {"tag": "20261201", "rh": "RH2", "kuerzel": "rg", "quelle": "browser", "diff": [["-", "Kein Erguss."], ["+", "Erguss."]]},
    {"tag": "20261201", "rh": "RH3", "kuerzel": "rg", "quelle": "browser", "diff": [["-", "Spalt 5 mm."], ["+", "Spalt 5 cm."]]},
    {"tag": "20261201", "rh": "RH4", "kuerzel": "rg", "quelle": "markiert", "diff": []}])
check("4 Korrektur-Zählung je Art 1/1/1 (markiert zählt nicht)", n == 3 and all(len(z[x]) == 1 for x in Z.ARTEN), (n, dict(z)))

# 5 rh9-n2 (Georg 20.12.2026, Nachtrag 6.1, Regel rh9-einheit-vermerk): cm diktiert, im Befund exakt ×10 mm → Vermerk, kein Zahl-Fehler
LK = [{"kurz": "knier", "text": "Knie re.", "modalitaet": "Röntgen", "seite": "rechts"}]
fu = Z.fassung_funde("## Ergebnis\n1. Gelenkerguss mit 8 mm Ausdehnung.\n2. Kleine Baker-Zyste von 12 mm.",
                     [{"art": "diktat", "text": "Gelenkerguss mit 8 mm Ausdehnung. Kleine Baker-Zyste von 1,2 cm.", "ton": [0.0, 5.0]}], LK)
check("5 cm→mm umgerechnet = Vermerk „Einheit umgerechnet“, kein Zahl-Fehler",
      [x["art"] for x in fu if x["art"] != "seite"] and all(x["art"] == "einheit" for x in fu if x["art"] != "seite")
      and any("Einheit umgerechnet" in x["grund"] and "„1,2 cm“ → „12 mm“" in x["grund"] for x in fu), [(x["art"], x["grund"]) for x in fu])
fu = Z.fassung_funde("## Ergebnis\nKleine Baker-Zyste von 13 mm.",
                     [{"art": "diktat", "text": "Kleine Baker-Zyste von 1,2 cm.", "ton": [0.0, 5.0]}], LK)
check("5 falsch umgerechnet (13 mm ≠ 1,2 cm) bleibt Zahl-Fehler", any(x["art"] == "zahl" for x in fu)
      and not any(x["art"] == "einheit" for x in fu), [(x["art"], x["grund"]) for x in fu])

# 6 kaiscribe-ws-regionswort-ergebnis-n1 (Übung 23.12.2026, RH23): Hörfehler-Verdacht nur als Prüfzeile, Text bleibt
LW = [{"kurz": "gws", "text": "Gesamte Wirbelsäule", "modalitaet": "Röntgen", "seite": None}]
for satz, soll in (("Geringe Osteochondrosezeichen und Diskopathien und unteren BWS.", "der unteren BWS"),
                   ("Spondylolisthesis vera mit Unterbrechung der Interartikulation L5 beidseits.", "Interartikularportion"),
                   ("Osteochondrose der unteren BWS.", None), ("Skoliose der oberen und unteren BWS.", None)):
    fu = Z.fassung_funde("## Ergebnis\n" + satz, [{"art": "diktat", "text": satz, "ton": [0.0, 5.0]}], LW)
    hf = [x["grund"] for x in fu if x["art"] == "hoerfehler"]
    check(f"6 Hörfehler „{satz[:45]}…“ → {soll or 'nichts'}", (any(soll in g for g in hf) if soll else not hf), fu)

print("FEHLER" if fails else "ALLES OK", fails)
sys.exit(1 if fails else 0)
