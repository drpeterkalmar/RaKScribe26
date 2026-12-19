"""Gate kaiscribe-geruest-n2 – Plaza-Mitlauf (Phase 2 von Georgs Gerüst 11.12.2026): NUR lesen/protokollieren.

 A  Regionen aus CAS-Leistung, Plaza-Serie (BodyPart/Laterality/SeriesDescription) und Diktat
 B  Zuordnung AccNo = Diktatnummer (+ 1 Ziffer) bzw. accession je Leistung, fremde Aufträge nie
 C  Abgleich stimmt / nur_cas / nur_plaza / Seite anders / nicht diktiert
 D  Hintergrund: kehrt sofort zurück, Datei fehlt → keine Liste, kein Fehler; Zeile ohne Diktattext
 E  Abend-Auswertung je Gerät
 F  EXE: Hook an Leistungen + EOL, Schalter PLAZA_MITLAUF, Bau-Liste
 G  Woche 14.–18.12. (geruest-n3): Sono/Mammo/DEXA/MR/CT keine CAS-Region, leeres Diktat ≠ „nicht diktiert“, EOL nimmt
    im Nur-Befund den STT-Rohtext
Aufruf: python3 tests/offline/test_plaza_mitlauf.py"""
import json, pathlib, sys, tempfile, time
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import plaza_mitlauf as P  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅ " if ok else "❌ ") + name + ("" if ok else f"  → {detail}"))
    fails += 0 if ok else 1


L_KNIE = {"kurz": "kniepatr", "text": "Kniegelenk rechts in 2 Ebenen mit Patella axial", "seite": "re", "accession": "4518981"}
L_GB = {"kurz": "uex1", "text": "Ganzbeinaufnahme im Stand", "seite": "", "accession": "4518982"}
L_SCH = {"kurz": "schultr", "text": "Schultergelenk rechts", "seite": "re"}
L_ABR = {"kurz": "km", "text": "Kontrastmittel", "ohne_vorlage": True}

# A
check("A1 CAS-Regionen", P.cas_regionen([L_KNIE, L_GB, L_SCH, L_ABR]) == ["knie re", "ganzbein", "schulter re"],
      P.cas_regionen([L_KNIE, L_GB, L_SCH, L_ABR]))
check("A2 Serie BodyPart+Laterality", P.serie_region({"teil": "KNEE", "seite": "L"}) == "knie li")
check("A3 Serie nur Beschreibung", P.serie_region({"teil": "", "text": "Schulter re a.p."}) == "schulter re")
check("A4 Dosis-/Bericht-Serie nicht zuordenbar", P.serie_region({"teil": "", "text": "Dose Report"}) == "")
check("A5 Ganzbein vor Knie", P.serie_region({"teil": "LOWERLIMB", "text": "Ganzbein"}) == "ganzbein")
d = P.regionen_im_text("Knie rechts: geringe Gonarthrose. Ganzbein: Varus 3 mm. Rest unauffällig.")
check("A6 Diktat-Regionen", "knie" in d and "ganzbein" in d and "schulter" not in d, d)
check("A7 Thorax-Diktat (Sinus) ≠ Schädel", "schaedel" not in P.regionen_im_text("Sinus phrenicocostales frei."))

# B
daten = {"format": P.FORMAT, "stand": "2026-12-14T09:30:00", "find_s": 0.8, "auftraege": {
    "4518981": [{"mod": "DX", "teil": "KNEE", "seite": "R", "text": "Knie re ap", "n": 2, "station": "MULTIX", "zeit": "092500"},
                {"mod": "DX", "teil": "KNEE", "seite": "R", "text": "Patella axial", "n": 1, "station": "MULTIX", "zeit": "092700"}],
    "4518982": [{"mod": "DX", "teil": "LOWERLIMB", "seite": "", "text": "Ganzbein", "n": 1, "station": "MULTIX", "zeit": "092900"}],
    "45189": [{"mod": "CR", "teil": "CHEST", "seite": "", "text": "Thorax", "n": 1, "station": "LUMINOS", "zeit": "080000"}],
    "4518999": [{"mod": "CR", "teil": "HAND", "seite": "L", "text": "Hand", "n": 2, "station": "LUMINOS", "zeit": "081000"}]}}
s = P.serien_fuer(daten, "451898", [L_KNIE, L_GB])
check("B1 eigene Serien (accession + Nr+Ziffer)", len(s) == 3, len(s))
check("B2 fremde Nummern nie (45189 / 4518999 ohne Leistung)", len(P.serien_fuer(daten, "451898", [])) == 3 and
      all(x["station"] == "MULTIX" for x in s), [x["station"] for x in P.serien_fuer(daten, "451898", [])])
check("B3 kurze Nummer trifft nicht", P.serien_fuer(daten, "4517", []) == [] and P.serien_fuer(daten, "45189", []) and P.serien_fuer(daten, "45189", [])[0]["station"] == "LUMINOS" and len(P.serien_fuer(daten, "45189", [])) == 1)

# C
z = P.zeile("befund", "451898", [L_KNIE, L_GB], daten, "Knie rechts: Gonarthrose Grad 2. Rest unauffällig.")
check("C1 stimmt", z["stimmt"] and not z["nur_cas"] and not z["nur_plaza"], z)
check("C2 nicht diktiert = ganzbein", z["nicht_diktiert"] == ["ganzbein"], z["nicht_diktiert"])
check("C3 Bild → Export 60 s", z["bild_bis_export_s"] == 60, z["bild_bis_export_s"])
check("C4 kein Diktattext in der Zeile", "Gonarthrose" not in json.dumps(z, ensure_ascii=False))
z2 = P.zeile("offen", "451898", [L_KNIE, L_GB, L_SCH], daten)
check("C5 nur_cas Schulter (nicht durchgeführt?)", z2["nur_cas"] == ["schulter re"] and not z2["stimmt"], z2)
v = P.vergleich(["knie li"], ["knie re"], None)
check("C6 Seite anders", v["seite_anders"] == ["knie li"] and v["nur_cas"] == ["knie li"] and not v["stimmt"], v)
v = P.vergleich(["knie re"], [], None)
check("C7 ohne Plaza: kein nur_cas, stimmt nein", v["nur_cas"] == [] and not v["stimmt"], v)
check("C8 Logzeile", "stimmt=ja" in P.log_text(z) and "nicht_diktiert=ganzbein" in P.log_text(z), P.log_text(z))

# D
with tempfile.TemporaryDirectory() as tmp:
    logs = []
    t0 = time.perf_counter()
    th = P.im_hintergrund(tmp, "offen", "451898", [L_KNIE], None, log=logs.append, rechner="CASWS14", kuerzel="kp")
    dauer = time.perf_counter() - t0
    th.join(5)
    check("D1 kehrt sofort zurück", dauer < 0.2, dauer)
    check("D2 ohne Liste: Zeile + Log, kein Fehler", logs and "keine Serienliste" in logs[0], logs)
    tag = time.strftime("%Y%m%d")
    pathlib.Path(tmp, f"serien_{tag}.json").write_text(json.dumps(daten), encoding="utf-8")
    logs.clear()
    P.im_hintergrund(tmp, "befund", "451898", [L_KNIE, L_GB], "Knie rechts unauffällig. Ganzbein unauffällig.",
                     log=logs.append, rechner="CASWS14", kuerzel="kp").join(5)
    zeilen = [json.loads(x) for x in pathlib.Path(tmp, f"mitlauf_{tag}.jsonl").read_text(encoding="utf-8").splitlines()]
    check("D3 zwei Zeilen, zweite mit Liste + stimmt", len(zeilen) == 2 and zeilen[1]["liste"] and zeilen[1]["stimmt"], zeilen)
    check("D4 Alter/Lesezeit gemessen", zeilen[1]["alter_s"] is not None and zeilen[1]["lese_ms"] is not None)
    pathlib.Path(tmp, f"serien_{tag}.json").write_text("{kaputt", encoding="utf-8")
    logs.clear()
    P.im_hintergrund(tmp, "offen", "1", [], None, log=logs.append).join(5)
    check("D5 kaputte Datei → keine Liste", logs and "keine Serienliste" in logs[0], logs)
    check("D6 Ordner fehlt → nichts geschrieben", P.schreiben(tmp + "/fehlt", zeilen[0]) is None)
    check("D7 ohne Ordner/Nr kein Thread", P.im_hintergrund("", "offen", "1", []) is None)

# E
a = P.auswertung([z2, z, {"nr": "9", "ereignis": "offen", "serien": 0, "geraete": [], "stimmt": False}])
check("E1 je Gerät, letzte Zeile je Nr (befund)", a["MULTIX"]["auftraege"] == 1 and a["MULTIX"]["stimmt"] == 1 and
      a["MULTIX"]["nicht_diktiert"] == 1, a)
check("E2 ohne Plaza eigene Gruppe", a["ohne_plaza"]["auftraege"] == 1, a)

# G (kaiscribe-geruest-n3, Zuordnungsfehler aus der Mitlauf-Woche)
L_MAM = {"kurz": "mam4", "text": "Mammographie beidseits", "seite": "B"}
L_MSO = {"kurz": "usmo", "text": "Mammasonographie beidseits"}
L_USN = {"kurz": "usnerv", "text": "Sonografie Nerv allgemein"}
L_HUE = {"kurz": "hür", "text": "Hüftgelenk in 2 Ebenen", "seite": "re"}
check("G1 Mammo/Sono keine CAS-Region", P.cas_regionen([L_MAM, L_MSO, L_USN]) == [], P.cas_regionen([L_MAM, L_MSO, L_USN]))
check("G2 Röntgen neben Sono bleibt", P.cas_regionen([L_USN, L_HUE]) == ["huefte re"], P.cas_regionen([L_USN, L_HUE]))
dh = {"format": P.FORMAT, "stand": "2026-12-18 12:00:00", "auftraege": {"7000001": [{"teil": "HIP", "text": "T Hüfte a.p. R", "zeit": "114427"}]}}
zl = P.zeile("befund", "700000", [L_HUE], dh, "")
check("G3 leeres Diktat → kein Diktat-Abgleich", "diktat" not in zl and "nicht_diktiert" not in zl and zl["stimmt"], zl)
zd = P.zeile("befund", "700000", [L_HUE], dh, "Hüfte rechts: Coxarthrose Grad 1.")
check("G4 Diktat mit Region → diktiert", zd.get("nicht_diktiert") == [] and zd.get("diktat") == ["huefte"], zd)
src_g = (ROOT / "source_code" / "RaKScribe.py").read_text(encoding="utf-8")
check("G5 EOL: Nur-Befund nimmt STT-Rohtext", '"_cas_nachvollzug", None) or {}).get("stt_roh")' in src_g)

# F
src = (ROOT / "source_code" / "RaKScribe.py").read_text(encoding="utf-8")
check("F1 Hook nach Leistungen", '_plaza_mitlauf("offen")' in src)
check("F2 Hook nach EOL", '_plaza_mitlauf("befund"' in src)
cfg = (ROOT / "source_code" / "config.py").read_text(encoding="utf-8")
check("F3 Schalter PLAZA_MITLAUF", "PLAZA_MITLAUF" in cfg and "plaza_mitlauf" in cfg)
check("F4 Bau-Liste", "--hidden-import=plaza_mitlauf" in (ROOT / ".github/workflows/build-exe.yml").read_text(encoding="utf-8"))
mod = (ROOT / "source_code" / "plaza_mitlauf.py").read_text(encoding="utf-8")
check("F5 kein DICOM/Netz im Modul", not any(w in mod for w in ("pynetdicom", "C_MOVE", "send_c", "socket", "urllib")))

print(f"\n{'ALLE GRÜN' if not fails else f'{fails} ROT'}")
sys.exit(1 if fails else 0)
