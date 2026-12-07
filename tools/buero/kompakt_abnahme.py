r"""Pflicht-Abnahme kaiscribe-kompakt-n2-einspielen (Peter 07.12.2026) am Büro-PC, Testpatient 451898, Kürzel kp.

Wie fehlhoer_abnahme.py: KaiScribe-Kopie (= Live-EXE 3.35.0 + config.ini + misheard_words.json aus X:\KaiScribe\Programm)
läuft über diktat_e2e.py als Gast mit Benutzer kp. Ein Fall K1:
  CAS-Auftrag öffnen → Selbsttest-Stand „vorbefuellt“ (Kompakt an, Kopf, Vorschlag, IB-Lab-Satz, Lämpchen)
  → echtes Diktat per Audio (RECORD, e4_knie.wav, INS; ohne Cursor = Ergänzung, Titel bleibt) → Stand „nach_diktat“ (Ergänzung eingebaut, Neustrukturierung)
  → Übernehmen (kp_uebernehmen; mit stehender ⚠-Prüfzeile hält es an = auch ein gültiges Ergebnis, dann Folge-Lauf K2)
  → EOL an CAS → Brieftext <Nr>.rakscribe.txt. Nie vidieren.
K2 = wie K1, aber zweites Übernehmen unmittelbar danach (bestätigt „trotzdem senden“ der Prüfzeile).
Aufruf: py -3.12 kompakt_abnahme.py --e2e <...\e2e\diktat_e2e.py> K1 --nr <Nr> --arbeit <A> --rakscribe <Kopie\KaiScribe.exe>
        --bruecke <...> --schluessel <Schlüssel.json> [--log <rakscribe.log der Kopie>]
Schlusszeile: KKABN=<ok|rot> NR=.. ANSICHT=<kompakt|voll|ungeprüft> VORSCHLAG=<ja|nein|ungeprüft> IBL_SATZ=<ja|nein>
              ERGAENZUNG=<ja|nein|ungeprüft> STRUKTUR=<ja|nein|ungeprüft> UEBERNEHMEN=<eol|angehalten|ungeprüft> TEXT=<ja|nein>
Schreibt nichts außer über den normalen Brücken-Weg (nie vidieren). Synthetisches Diktat, kein Patiententext."""
import importlib.util
import json
import os
import re
import sys

DIKTAT = "e4_knie.wav (Audio aus e2e\\audio, Knie-Diktat; echte Spracherkennung, 1 Lauf)"


def e2e_laden(pfad):
    sys.path.insert(0, os.path.dirname(os.path.abspath(pfad)))
    spec = importlib.util.spec_from_file_location("diktat_e2e", pfad)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def faelle_eintragen(m):
    basis = m._START + [{"merke": "vorbefuellt"},
                        {"taste": "RECORD"}, {"sprich": "e4_knie.wav"}, {"taste": "INS"},
                        {"warte_auf": "kontrolle", "timeout_s": 300}, {"merke": "nach_diktat"},
                        {"warte_s": 40}, {"merke": "nach_umbau"},
                        {"trigger": "kp_uebernehmen#1"}, {"merke": "uebernehmen1"}]
    m.FAELLE["K1"] = {"titel": "Kompakt-Abnahme K1: kp, vorbefüllt, Ergänzung, Übernehmen", "eol": True, "abschnitte": 1,
                      "ablauf": basis + [{"warte_auf": "kein_cas", "timeout_s": 90}, {"merke": "nach_eol"}, {"ende": True}]}
    m.FAELLE["K2"] = {"titel": "Kompakt-Abnahme K2: wie K1 mit zweitem Übernehmen", "eol": True, "abschnitte": 1,
                      "ablauf": basis + [{"trigger": "kp_uebernehmen#2"}, {"warte_auf": "kein_cas", "timeout_s": 90},
                                         {"merke": "nach_eol"}, {"ende": True}]}


def log_zeilen(pfad):
    if not pfad or not os.path.exists(pfad):
        return []
    with open(pfad, encoding="utf-8", errors="replace") as f:
        return [z.rstrip() for z in f if "[KOMPAKT]" in z or "Ergänzung" in z or "[CAS] EOL" in z]


def stand(r, name):
    s = (r.get("merken") or r.get("stand") or {}).get(name) or r.get(name) or {}
    return s.get("kompakt") or s if isinstance(s, dict) else {}


def main(argv):
    if "--e2e" not in argv:
        print(__doc__)
        return 2
    i = argv.index("--e2e")
    m = e2e_laden(argv[i + 1])
    rest = argv[:i] + argv[i + 2:]
    opt = {}
    if "--log" in rest:
        j = rest.index("--log")
        opt["--log"] = rest[j + 1]
        rest = rest[:j] + rest[j + 2:]
    fall = rest[0] if rest else ""
    if fall not in ("K1", "K2"):
        print(f"KKABN=rot GRUND=fall_unbekannt ({fall})")
        return 2
    faelle_eintragen(m)
    rc = m.main(["fall"] + rest)
    a = {rest[k]: rest[k + 1] for k in range(len(rest) - 1) if rest[k].startswith("--")}
    pfad = os.path.join(os.path.abspath(a.get("--arbeit", ".")), fall, "ergebnis.json")
    r = m.json_lesen(pfad) or {}
    txt = (r.get("ablage") or {}).get("txt") or ""
    print("\n--- abgelegter Text (<Nr>.rakscribe.txt, synthetisch) ---\n" + txt + "\n--- Ende ---")
    print("--- ergebnis.json (Schlüssel) ---\n" + json.dumps(list(r.keys()), ensure_ascii=False))
    zl = log_zeilen(opt.get("--log"))
    print("--- [KOMPAKT]-Zeilen ---\n" + "\n".join(zl) + "\n--- Ende ---")
    gel = "\n".join(zl)
    ansicht = "ungeprüft" if not zl else ("kompakt" if re.search(r"Ansicht: Kompakt \((Kürzel kp|Start, zuletzt kp)\)", gel) else "voll")
    vorschlag = "ungeprüft" if not zl else ("ja" if re.search(r"Vorschlag \d+", gel) else "nein")
    erg = "ungeprüft" if not zl else ("ja" if "Ergänzung:" in gel and "eingebaut" in gel else "nein")
    struk = "ungeprüft" if not zl else ("ja" if "Nach Diktat neu strukturieren" in gel else "nein")
    uebern = "ungeprüft" if not zl else ("angehalten" if "Übernehmen angehalten" in gel else
                                         ("eol" if txt.strip() else "ungeprüft"))
    ibl = "calcaneusneigungswinkel" in txt.lower() or "ib lab" in txt.lower()
    ok = bool(txt.strip()) and ansicht == "kompakt" and vorschlag != "nein" and erg != "nein"
    print(f"KKABN={'ok' if ok else 'rot'} NR={a.get('--nr')} ANSICHT={ansicht} VORSCHLAG={vorschlag} "
          f"IBL_SATZ={'ja' if ibl else 'nein'} ERGAENZUNG={erg} STRUKTUR={struk} UEBERNEHMEN={uebern} "
          f"TEXT={'ja' if txt.strip() else 'nein'} E2E_EXIT={rc}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
