"""Gate kaiscribe-uebung-geruest-fehlt-n1 (Georg 12.12.2026: „Du solltest es immer vor der Freigabe vorher testen ob es so
ist wie es sein soll … Das gilt auch für alle anderen Regeln!“).

 1  Jeder Soll-Fall (tests/regel_register/soll_faelle.json) ergibt in der EXE-Kette WÖRTLICH das Soll-Befundfeld
 2  Jede Regel im Register hat einen Soll-Fall (außer dem eingefrorenen Altbestand, der nur schrumpfen darf)
 3  Übung: geruest.py (Gerüst beim Öffnen, wie /api/fall es ausliefert) = Soll für alle Öffnen-Fälle (rg UND kp-Datei da)
 4  Paritäts-Gate „Gerüst beim Öffnen“ findet den Fehler vom 12.12. (RH57 rechts nur Ganzbein) und Lücken
Aufruf: python3 tests/offline/test_soll_faelle.py"""
import json, os, pathlib, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "uebung"))
import soll_faelle as S  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else f"\n{str(detail)[:1500]}\n")
    fails += 0 if ok else 1


# 1 EXE-Kette = Soll
erg = S.alle()
for e in erg:
    check(f"1 Soll-Fall {e['id']} – EXE-Kette wörtlich = Soll", e["ok"], e["grund"] + "\n" + S.norm(e["ist"]["text"]))
faelle = S.faelle_lesen()
check("1 mindestens ein Georg-Fall je gemeldetem Übungsfall (RH57, RH46, RH9, RH1)",
      {"RH57", "RH46", "RH9", "RH1"} <= {f["id"].split("-")[0] for f in faelle if f.get("georg_fall")})
check("1 Soll-Fälle eindeutig", len({f["id"] for f in faelle}) == len(faelle))

# 2 Abdeckung
ohne, unbekannt, alt = S.abdeckung(faelle)
check("2 jede Regel hat einen Soll-Fall (außer Altbestand)", not ohne, ohne)
check("2 Soll-Fälle nennen nur Regeln aus dem Register", not unbekannt, unbekannt)
reg = {r["id"]: r for r in json.loads(pathlib.Path(S.REGISTER).read_text(encoding="utf-8"))["regeln"]}
alt_ids = json.loads(pathlib.Path(S.ALT).read_text(encoding="utf-8"))["regeln"]
check("2 Altbestand nur Regeln VOR dem 10.12.2026 (wächst nie: neue Regel braucht sofort einen Fall)",
      all(i in reg and (reg[i].get("datum") or "") < "2026-12-10" for i in alt_ids),
      [i for i in alt_ids if i not in reg or (reg[i].get("datum") or "") >= "2026-12-10"])
check("2 Altbestand höchstens 152 (Stand 12.12.2026, nur schrumpfen)", len(alt_ids) <= 152, len(alt_ids))

# 3 Übung (geruest.py) = Soll beim Öffnen
td = tempfile.mkdtemp(prefix="soll_basis_")
ids = S.basis_bauen(td)
g = json.loads((pathlib.Path(td) / "daten" / S.SOLL_TAG / "geruest" / "prog.json").read_text(encoding="utf-8"))
for fa in faelle:
    if fa.get("diktat") or fa.get("art") in ("nurbefund", "kompakt", "senffenster"):   # eigener Weg, soll_faelle.py
        continue
    e = g["faelle"][ids[fa["id"]]]
    kz = "kp" if (fa.get("kuerzel") or "rg") == "kp" else "rg"   # n3: kp-Fälle = Kompakt-Vorschlag mit Senf
    check(f"3 Übung-Gerüst beim Öffnen {fa['id']} ({kz}, {'Kompakt' if kz == 'kp' else 'Vollansicht'}) = Soll",
          S.norm(e[kz]["text"]) == S.norm(fa["soll"])
          and (e["rg"].get("normal") is True or not fa["soll"].strip()), (e["rg"], fa["soll"]))   # nachbefund: alles befundet = kein Gerüst
    check(f"3 {fa['id']}: kp-Eintrag da (Kompakt wie die EXE)", e["kp"]["ansicht"] == "kompakt" and bool(e["kp"]["text"]))

# 4 Paritäts-Gate „Gerüst beim Öffnen“
import paritaet as P  # noqa: E402
P.bruecke_leistungen = lambda db: [dict(x) for x in db]          # Mac: Brücke = Leistungen wie gespeichert
roh_p = pathlib.Path(td) / "daten" / S.SOLL_TAG / "roh.json"
roh = json.loads(roh_p.read_text(encoding="utf-8"))
for r in roh["faelle"]:
    r["db_leistungen"] = r["leistungen"]
roh_p.write_text(json.dumps(roh, ensure_ascii=False), encoding="utf-8")
z = P.oeffnen_pruefen(td, S.SOLL_TAG, str(ROOT / "source_code"), None, roh)
check("4 Gate: alle Fälle × kp/rg gleich (Übung ≡ EXE beim Öffnen)", z["gleich"] == z["faelle"] == 2 * sum(fa.get("art") != "senffenster" for fa in faelle)
      and not z["abweichend"] and not z["luecken"], z)
# Fehler vom 12.12.: Übung zeigt für RH57 nur das IB-Lab-Gerüst (Ganzbein) – das Gate MUSS rot werden
gp = pathlib.Path(td) / "daten" / S.SOLL_TAG / "geruest" / "prog.json"
alt = json.loads(gp.read_text(encoding="utf-8"))
alt["faelle"][ids["RH57-OEFFNEN"]]["rg"]["text"] = ("## Ganzbeinaufnahme im Stand\n\n## Ergebnis\nRegelrechte Beinachse rechts "
                                                    "(HKA 0,8°, MAD 0,3 mm).")
gp.write_text(json.dumps(alt, ensure_ascii=False), encoding="utf-8")
z = P.oeffnen_pruefen(td, S.SOLL_TAG, str(ROOT / "source_code"), None, roh)
rh = ids["RH57-OEFFNEN"]
check("4 Gate rot beim alten Fehler (RH57 rg nur Ganzbein): abweichend + Lücke",
      any(x.startswith(f"{rh}/rg") for x in z["abweichend"]) and any(x.startswith(f"{rh}/rg") for x in z["luecken"]), z)
z = P.oeffnen_pruefen(td, "20991213", str(ROOT / "source_code"), None, roh)
check("4 Gate rot ohne Gerüst-Datei der Fassung", bool(z["fehlt"]), z)

print()
print("FEHLER:", fails) if fails else print("ALLE GRÜN")
sys.exit(1 if fails else 0)
