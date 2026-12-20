"""Gate „keine Regel darf kippen“ (kaiscribe-regeln-festschreiben-2012-n1, Georg Riegler 20.12.2026 10:05: „Prüfe alles
genau und fixiere die Regeln, die wir fixiert haben!! Behalte die Regeln – das ist ganz wichtig!“).

 1  Stand grün: jede Register-Regel + jeder Soll-Fall + Georgs Dezember-Inventar festgeschrieben, nichts abgeschwächt
 2  Rot, wenn ein Soll-Fall gelöscht oder ohne neuen Vermerk „Georg <TT.MM.JJJJ>“ geändert wird (Soll, Eingabe, Regeln)
 3  Rot, wenn eine Register-Regel verschwindet oder keinen Soll-Fall mehr hat
 4  Rot, wenn Georgs Inventar-Eintrag verschwindet oder „fest“ schwächer wird; Inventar-Regeln haben Soll-Fälle
 5  freigabe.py (Pflicht vor jedem Einspielen) ruft Festschreibung + Regel-Register
Aufruf: python3 tests/offline/test_festschreibung.py"""
import copy, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "uebung"))
import festschreiben as FS  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else f"\n{str(detail)[:1500]}\n")
    fails += 0 if ok else 1


# 1 echter Stand
fehler, neu = FS.pruefen()
check("1 Festschreibung grün (nichts abgeschwächt, keine Regel ohne Soll-Fall)", not fehler, fehler)
check("1 alles festgeschrieben (sonst: python3 tools/uebung/festschreiben.py aktualisieren)",
      not [x for x in neu if "(vermerkt)" not in x], neu[:20])
inv = FS._lies("georg_dezember.json")["regeln"]
check("1 Georgs Dezember-Inventar: ≥ 30 Regeln, je Georgs Satz + Datum + Status",
      len(inv) >= 30 and all(e.get("georg") and e.get("datum") and e.get("status") in ("fest", "teil", "offen", "ablauf")
                             for e in inv), len(inv))

# 2–4 Gegenproben: Register-Dateien im Speicher verändern
ECHT = {n: FS._lies(n) for n in ("regeln.json", "soll_faelle.json", "soll_altbestand.json", "georg_dezember.json")}


def mit(aendern):
    daten = copy.deepcopy(ECHT)
    aendern(daten)
    alt = FS._lies
    FS._lies = lambda n: daten[n]
    try:
        return FS.pruefen()
    finally:
        FS._lies = alt


def fall(d, i):
    return next(f for f in d["soll_faelle.json"]["faelle"] if f["id"] == i)


f2, _ = mit(lambda d: d["soll_faelle.json"]["faelle"].remove(fall(d, "RH9-EMPHYSEM-INFILTRAT-STEATOSE")))
check("2 Soll-Fall gelöscht → rot", any("RH9-EMPHYSEM-INFILTRAT-STEATOSE gelöscht" in x for x in f2), f2)


def soll_aendern(d, vermerk=None):
    f = fall(d, "RFS-ERGEBNIS-LUECKENLOS")
    f["soll"] = f["soll"].replace("2. Kleine Baker-Zyste in der Kniekehle.", "Kleine Baker-Zyste in der Kniekehle.")
    if vermerk:
        f["soll_geaendert"] = vermerk + (" | " + f["soll_geaendert"] if f.get("soll_geaendert") else "")


f2, _ = mit(soll_aendern)
check("2 Soll-Befundfeld abgeschwächt ohne Vermerk → rot", any("RFS-ERGEBNIS-LUECKENLOS geändert ohne" in x for x in f2), f2)
f2, n2 = mit(lambda d: soll_aendern(d, "21.12.2026 kaiscribe-test (Georg 21.12.2026 „so passt es“)"))
check("2 … mit neuem Vermerk „Georg 21.12.2026“ → erlaubt", not any("RFS-ERGEBNIS-LUECKENLOS" in x for x in f2)
      and any("RFS-ERGEBNIS-LUECKENLOS geändert (vermerkt)" in x for x in n2), (f2, n2))
f2, _ = mit(lambda d: soll_aendern(d, "21.12.2026 kaiscribe-test: Soll an Ist angeglichen"))
check("2 … Vermerk ohne Georg/Peter + Datum → rot", any("RFS-ERGEBNIS-LUECKENLOS geändert ohne" in x for x in f2), f2)
f2, _ = mit(lambda d: fall(d, "RH10-KLAMMER-LUNGE-ANSAGE")["regeln"].remove("rh9-klammer-befehl"))
check("2 Regel aus einem Soll-Fall gestrichen → rot", any("RH10-KLAMMER-LUNGE-ANSAGE geändert ohne" in x for x in f2), f2)
f2, _ = mit(lambda d: fall(d, "RH10-KLAMMER-LUNGE-ANSAGE")["ereignisse"][0].update(text="Lunge."))
check("2 Eingabe (Diktat) eines Soll-Falls geändert → rot", any("RH10-KLAMMER-LUNGE-ANSAGE geändert ohne" in x for x in f2), f2)
f2, _ = mit(lambda d: fall(d, "RH10-KLAMMER-LUNGE-ANSAGE").update(herkunft="neu formuliert"))
check("2 nur Herkunft umformuliert → grün", not f2, f2)

f3, _ = mit(lambda d: d["regeln.json"]["regeln"].remove(next(r for r in d["regeln.json"]["regeln"]
                                                                if r["id"] == "rh9-emphysem-beschreibung")))
check("3 Register-Regel gelöscht → rot", any("Regel rh9-emphysem-beschreibung fehlt" in x for x in f3), f3)


def ohne_fall(d):
    for f in d["soll_faelle.json"]["faelle"]:
        if "rh10-ergebnis-nur-diagnose" in f["regeln"]:
            f["regeln"].remove("rh10-ergebnis-nur-diagnose")


f3, _ = mit(ohne_fall)
check("3 Regel ohne Soll-Fall → rot", any("Regel rh10-ergebnis-nur-diagnose ohne Soll-Fall" in x for x in f3), f3)

f4, _ = mit(lambda d: d["georg_dezember.json"]["regeln"].pop(0))
check("4 Georgs Inventar-Eintrag gelöscht → rot", any("Inventar E1 fehlt" in x for x in f4), f4)
f4, _ = mit(lambda d: d["georg_dezember.json"]["regeln"][0].update(status="offen", auftrag="x"))
check("4 Inventar „fest“ → „offen“ → rot", any("Inventar E1" in x and "schwächer" in x for x in f4), f4)
f4, _ = mit(lambda d: d["georg_dezember.json"]["regeln"][0].update(register=["gibt-es-nicht"]))
check("4 Inventar zeigt auf fehlende Regel → rot", any("gibt-es-nicht fehlt" in x for x in f4), f4)

# 5 Freigabe vor jedem Einspielen
src = (ROOT / "tools" / "uebung" / "freigabe.py").read_text(encoding="utf-8")
check("5 freigabe.py prüft Festschreibung + Regel-Register vor jedem Einspielen",
      "tools/uebung/festschreiben.py" in src and "tests/offline/test_regel_register.py" in src)

print()
print("FEHLER:", fails) if fails else print("ALLE GRÜN")
sys.exit(1 if fails else 0)
