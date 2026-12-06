r"""Pflicht-Abnahme kaiscribe-fehlhoer-lernen-n1 (Peter 06.12.2026) am Büro-PC, Testpatient 451898.

Wie nicht_diktiert_abnahme.py: ein getipptes Diktat (text_ins) → echte KI → EOL → <Nr>.rakscribe.txt (Brieftext).
Geprüft wird der Verteilweg des Nachtlaufs: die Fehlhör-Liste liegt NEBEN der EXE (wie X:\KaiScribe\Programm\
misheard_words.json) und wird beim Start geladen; eine auto-Regel wirkt im Brief.
Vorbereitung: KaiScribe-Kopie = Live-EXE + config.ini + misheard_words.json aus X:\KaiScribe\Programm in einen Ordner.
Fall:  F1 = „Schultergelenk rechts in zwei Ebenen. Szene Partie der Supraspinatussehne.“ → Brief enthält „Tendinopathie“,
            nicht „Szene Partie“; im Protokoll der Kopie „[INIT] Fehlhör-Liste <version>: … aus <Kopie>\misheard_words.json“.
Aufruf: py -3.12 fehlhoer_abnahme.py --e2e <...\e2e\diktat_e2e.py> F1 --nr <Nr> --arbeit <A> --rakscribe <Kopie\KaiScribe.exe>
        --bruecke <...> --schluessel <Schlüssel.json> [--log <rakscribe.log der Kopie>] [--version <erwartete Listenversion>]
Schlusszeile: FHABN=<ok|rot> NR=.. TENDINOPATHIE=<ja|nein> SZENE=<ja|nein> LISTE=<version|ungeprüft> NEBEN_EXE=<ja|nein|ungeprüft>
Schreibt nichts außer über den normalen Brücken-Weg (nie vidieren). Synthetisches Diktat, kein Patiententext."""
import importlib.util
import os
import re
import sys

DIKTATE = {"F1": "Schultergelenk rechts in zwei Ebenen. Szene Partie der Supraspinatussehne."}


def e2e_laden(pfad):
    sys.path.insert(0, os.path.dirname(os.path.abspath(pfad)))
    spec = importlib.util.spec_from_file_location("diktat_e2e", pfad)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def faelle_eintragen(m):
    for name, text in DIKTATE.items():
        m.FAELLE[name] = {"titel": f"Fehlhör-Abnahme {name}: getipptes Diktat → Befund → EOL → Ablage (Brieftext)",
                          "eol": True, "abschnitte": 1,
                          "ablauf": m._START + [{"trigger": f"text_ins#{name.lower()}|{text}"},
                                                {"warte_auf": "kontrolle", "timeout_s": 300}, {"merke": "nach_ins"}]
                          + m._EOL}


def init_zeile(pfad):
    """Letzte „[INIT] Fehlhör-Liste“-Zeile der Kopie → (version, pfad) oder None."""
    if not pfad or not os.path.exists(pfad):
        return None
    with open(pfad, encoding="utf-8", errors="replace") as f:
        zeilen = [z for z in f if "[INIT] Fehlhör-Liste" in z]
    if not zeilen:
        return None
    m = re.search(r"Fehlhör-Liste (\S+): .* aus (.+?)\s*$", zeilen[-1])
    return (m.group(1), m.group(2)) if m else None


def main(argv):
    if "--e2e" not in argv:
        print(__doc__)
        return 2
    i = argv.index("--e2e")
    m = e2e_laden(argv[i + 1])
    rest = argv[:i] + argv[i + 2:]
    opt = {}
    for k in ("--log", "--version"):
        if k in rest:
            j = rest.index(k)
            opt[k] = rest[j + 1]
            rest = rest[:j] + rest[j + 2:]
    fall = rest[0] if rest else ""
    if fall not in DIKTATE:
        print(f"FHABN=rot GRUND=fall_unbekannt ({fall})")
        return 2
    faelle_eintragen(m)
    rc = m.main(["fall"] + rest)
    a = {rest[k]: rest[k + 1] for k in range(len(rest) - 1) if rest[k].startswith("--")}
    r = m.json_lesen(os.path.join(os.path.abspath(a.get("--arbeit", ".")), fall, "ergebnis.json")) or {}
    txt = (r.get("ablage") or {}).get("txt") or ""
    print("\n--- abgelegter Text (<Nr>.rakscribe.txt, synthetisch) ---\n" + txt + "\n--- Ende ---")
    low = txt.lower()
    tendi, szene = "tendinopathie" in low, "szene partie" in low
    ini = init_zeile(opt.get("--log"))
    neben = None
    if ini and a.get("--rakscribe"):
        neben = os.path.normcase(os.path.dirname(os.path.abspath(ini[1]))) == os.path.normcase(
            os.path.dirname(os.path.abspath(a["--rakscribe"])))
    ok = bool(txt.strip()) and tendi and not szene and neben is not False and (
        "--version" not in opt or (ini is not None and ini[0] == opt["--version"]))
    print(f"FHABN={'ok' if ok else 'rot'} NR={a.get('--nr')} TENDINOPATHIE={'ja' if tendi else 'nein'} "
          f"SZENE={'ja' if szene else 'nein'} LISTE={ini[0] if ini else 'ungeprüft'} "
          f"NEBEN_EXE={'ungeprüft' if neben is None else ('ja' if neben else 'nein')} E2E_EXIT={rc}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
