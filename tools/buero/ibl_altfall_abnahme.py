r"""Pflicht-Abnahme ibl-altfall-format-n1-einspielen am Büro-PC (Georg 04.12.2026, RH 159: alte IB-LAMA-Texte im Befund).

Fährt EIN echtes KaiScribe-Diktat am Testpatienten 451898 mit dem E2E-Werkzeug der Praxis (ris-mods e2e/diktat_e2e.py,
Muster rho_osteopen_abnahme.py): KaiScribe-KOPIE als Gast, eigene Brücke, CAS-Auftrag, echte KI, EOL → <Nr>.rakscribe.txt.
Statt Audio wird der Diktattext getippt (Selbsttest-Phase text_ins). Der Eintrag braucht EINE Ganzbein-Leistung.
Vor dem Lauf legt das Werkzeug die synthetische Ablage-Datei X:\IBL-Vorbefunde\<Acc>_lama.json an (nie überschreiben:
gibt es sie schon → Abbruch), nach dem Lauf benennt es sie in <Acc>_lama.json.test-ibl-altfall-erledigt um (nichts löschen).
Fälle:  IA = Abholer 1.3.5 (Form vom 16.11.: „Valgische Beinachse …“) → Altfall: KEIN Gerüst, kein LAMA-Text im Befund/Brief
        IN = Abholer 1.3.23, neues Ergebnisformat → Gerüst mit dem neuen Ergebnissatz (Gegenprobe)
Aufruf (py -3.12, nur Standardbibliothek):
  py -3.12 ibl_altfall_abnahme.py --e2e <...\e2e\diktat_e2e.py> IA --nr <Nr> --acc <Nr><Ziffer> [--ablage X:\IBL-Vorbefunde]
         --arbeit <A> --rakscribe <Kopie\KaiScribe.exe> --bruecke <...> --schluessel <...json> [--wiederholung]
  (--acc = Accession der Ganzbein-Leistung des Eintrags = Nr + Ziffer, per SELECT aus BEHANDLUNG)
Schlusszeile: IBLABN=<ok|rot> FALL=<IA|IN> NR=<Nr> FASSUNG=<ja|nein> ALTFALL_LOG=<ja|nein> GERUEST_LOG=<ja|nein>
              LAMA_IM_BEFUND=<ja|nein> LAMA_IM_BRIEF=<ja|nein> NEUER_SATZ=<ja|nein> ABLAGE=<ja|nein> E2E_EXIT=<n>"""
import importlib.util
import json
import os
import re
import sys

DIKTAT = "Ganzbeinaufnahme im Stand beidseits. Regelrechte Stellung der Beine."
VALG = "Valgische Beinachse links (Klassifikation IB Lab LAMA; Mechanische Achsabweichung (MAD) −1,1 mm)."
VAR = "Varische Beinachse rechts (Klassifikation IB Lab LAMA; Mechanische Achsabweichung (MAD) 12,4 mm)."
NEU_SATZ = "Regelrechte Beinachse rechts (HKA 2,4°, MAD 12,4 mm). Regelrechte Beinachse links (HKA 0,8°, MAD −1,1 mm)."
SCHLUSS = ("HKA = Hüft-Knie-Sprunggelenk-Winkel, MAD = mechanische Achsabweichung (Mikulicz-Linie). Weitere "
           "Winkelmessungen sind den KI-Auswertungsbildern im PACS zu entnehmen.")
ENDUNG = ".test-ibl-altfall-erledigt"
FAELLE = {"IA": ("ibl-abholer 1.3.5", 1, "2026-11-16T15:01:00",
                 ["Beinlänge rechts 84,0 cm (IB Lab LAMA).", "Mechanische Achsabweichung (MAD) rechts 12,4 mm (IB Lab LAMA).",
                  "Beinlänge links 84,2 cm (IB Lab LAMA).", "Mechanische Achsabweichung (MAD) links −1,1 mm (IB Lab LAMA)."],
                 [VALG, VAR]),
          "IN": ("ibl-abholer 1.3.23", 2, "2026-12-04T13:40:00",
                 ["HKA-Winkel rechts 2,4° (IB Lab LAMA).", "HKA-Winkel links 0,8° (IB Lab LAMA)."], [NEU_SATZ, SCHLUSS])}


def e2e_laden(pfad):
    sys.path.insert(0, os.path.dirname(os.path.abspath(pfad)))
    spec = importlib.util.spec_from_file_location("diktat_e2e", pfad)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def datei_inhalt(fall, acc):
    programm, version, wann, befundteil, ergebnis = FAELLE[fall]
    return {"format": "ibl-abholer/1", "accession_number": acc, "modul": "lama", "modul_name": "IB Lab LAMA",
            "version": version, "programm": programm, "aktualisiert": wann,
            "vorbefund": {"befundteil": befundteil, "ergebnis_punkte": ergebnis, "hinweise_fuer_befunder": []}}


def faelle_eintragen(m):
    for name in FAELLE:
        m.FAELLE[name] = {"titel": f"IBL-Altfall-Abnahme {name}: getipptes Diktat → Befund → EOL → Ablage (Brieftext)",
                          "eol": True, "abschnitte": 1,
                          "ablauf": m._START + [{"trigger": f"text_ins#{name.lower()}|{DIKTAT}"},
                                                {"warte_auf": "kontrolle", "timeout_s": 300}, {"merke": "nach_ins"}]
                          + m._EOL}


def main(argv):
    if "--e2e" not in argv:
        print(__doc__)
        return 2
    i = argv.index("--e2e")
    m = e2e_laden(argv[i + 1])
    rest = argv[:i] + argv[i + 2:]
    fall = rest[0] if rest else ""
    a = {rest[k]: rest[k + 1] for k in range(len(rest) - 1) if rest[k].startswith("--")}
    if fall not in FAELLE or not re.fullmatch(r"\d{12}", a.get("--acc", "")):
        print(f"IBLABN=rot GRUND=fall_oder_acc_ungueltig ({fall})")
        return 2
    acc = a["--acc"]
    abl_dir = a.get("--ablage", r"X:\IBL-Vorbefunde")
    pfad = os.path.join(abl_dir, f"{acc}_lama.json")
    if os.path.exists(pfad):
        print(f"IBLABN=rot GRUND=ablage_datei_existiert_schon (nicht ueberschrieben) ACC={acc}")
        return 3
    # --acc / --ablage gehören nicht zu diktat_e2e
    rest2, k = [], 0
    while k < len(rest):
        if rest[k] in ("--acc", "--ablage"):
            k += 2
            continue
        rest2.append(rest[k])
        k += 1
    faelle_eintragen(m)
    with open(pfad, "w", encoding="utf-8") as f:
        json.dump(datei_inhalt(fall, acc), f, ensure_ascii=False)
    rc = 1
    try:
        rc = m.main(["fall"] + rest2)
    finally:
        try:
            os.replace(pfad, pfad + ENDUNG)
        except OSError as ex:
            print(f"WARNUNG Umbenennen: {ex}")
    arbeit = os.path.abspath(a.get("--arbeit", "."))
    r = m.json_lesen(os.path.join(arbeit, fall, "ergebnis.json")) or {}
    txt = (r.get("ablage") or {}).get("txt") or ""
    befund = ((r.get("zustand") or {}).get("nach_ins") or {}).get("result_voll") or ""
    rk_log = os.path.join(os.path.dirname(os.path.abspath(a.get("--rakscribe", "."))), "rakscribe.log")
    log = [l for l in m.log_zeilen(rk_log, r.get("start")) if "[IBL]" in l]
    print("\n--- [IBL]-Logzeilen der Kopie ---\n" + "\n".join(l[:220] for l in log) + "\n--- Befund nach INS (synthetisch) ---\n"
          + befund + "\n--- abgelegter Text (<Nr>.rakscribe.txt) ---\n" + txt + "\n--- Ende ---")
    programm = FAELLE[fall][0]
    fassung = any("Abholer-Fassung aus der Ablage" in l and programm in l for l in log) if fall == "IA" else True
    altfall = any("Altfall vor Regeländerung – nicht übernommen" in l and "LAMA" in l for l in log)
    gerueste = any("[IBL] Gerüst" in l for l in log)
    lama = lambda t: bool(re.search(r"Valgische|Varische|IB Lab LAMA|LAMA", t))
    in_befund, in_brief = lama(befund), lama(txt)
    neu = "Regelrechte Beinachse" in befund or "Regelrechte Beinachse" in txt
    if fall == "IA":
        ok = fassung and altfall and not gerueste and not in_befund and not in_brief
    else:
        ok = not altfall and gerueste and neu and "Valgische" not in befund + txt
    ok = ok and bool(txt) and bool(befund)
    ja = lambda b: "ja" if b else "nein"
    print(f"IBLABN={'ok' if ok else 'rot'} FALL={fall} NR={a.get('--nr')} FASSUNG={ja(fassung)} ALTFALL_LOG={ja(altfall)} "
          f"GERUEST_LOG={ja(gerueste)} LAMA_IM_BEFUND={ja(in_befund)} LAMA_IM_BRIEF={ja(in_brief)} NEUER_SATZ={ja(neu)} "
          f"ABLAGE={ja(txt)} E2E_EXIT={rc}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
