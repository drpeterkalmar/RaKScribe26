r"""Pflicht-Abnahme mammo-maske-cursor-rechts-n1 am Büro-PC (Peter 03.12.2026, RH091: bei Mammo landete das Diktat an
der Cursor-Stelle rechts im Maskenfeld „Inspektion“, und der Befund wurde neu aus der Maske gebaut).

Fährt EIN echtes KaiScribe-Diktat am Testpatienten 451898 mit dem E2E-Werkzeug der Praxis (ris-mods e2e/diktat_e2e.py:
KaiScribe-KOPIE im WAV-Modus als Gast, eigene Brücke, CAS-Auftrag + Leistungen aus der Datenbank, echte Spracherkennung
aus den WAV-Dateien der Teststrecke, echte KI, EOL → <Nr>.rakscribe.txt = Brieftext, JobFinished). Eintrag mit EINER
Mammographie-Leistung (wie E2a/E2b), damit die Mammo-Maske aufgeht. Fälle:
  MC1 = Maske diktieren (Inspektion, Mammographie, Sono, Ergebnis) → INS → Befund rechts → Einzelklick vor den Sono-Text
        im Befund (ohne Auswahl) → RECORD → Ergänzung sprechen → RECORD (Pause = sofort eingefügt) → INS → das Diktat
        steht wörtlich an der Klick-Stelle, Rest Zeichen für Zeichen gleich, Maske unverändert (kein Neubau) → EOL
  MC2 = wie MC1, aber „Nur Text“ an und Text im Befund markiert → das Diktat ERSETZT genau die Markierung → EOL
Aufruf (py -3.12, nur Standardbibliothek; alle weiteren Argumente gehen unverändert an diktat_e2e.py fall):
  py -3.12 mammo_cursor_abnahme.py --e2e <...\e2e\diktat_e2e.py> MC1 --nr <Nr> --arbeit <A> --rakscribe <Kopie\KaiScribe.exe>
         --bruecke <...> --schluessel <Praxis-Schlüssel.json> [--wiederholung]
  --nur-auswerten: kein neuer Lauf, nur <arbeit>\<fall>\ergebnis.json eines früheren Laufs neu auswerten (keine GUI,
  nichts an CAS/DB).
Bewertung: die eigenen Prüfungen unten + alle Prüfungen von diktat_e2e AUSSER den drei E2b-Prüfungen, die für MC
nicht passen (Abnahme 03.12.2026): „Ohne Sono-Diktat“ (MC diktiert Sono absichtlich als Klickziel), „E4a Korrektur im
Feld“ (MC soll das Maskenfeld gerade NICHT ändern) und „EOL → Ablage“ (vergleicht mit dem Befund nach dem ersten INS;
MC vergleicht die Ablage selbst mit dem Befund nach der Ergänzung, siehe ABLAGE).
Ausgabe: die Prüfzeilen von diktat_e2e, danach die eingefügte Stelle (synthetisch) und eine Schlusszeile
  MCABN=<ok|rot> FALL=<MC1|MC2> NR=<Nr> STATUS_CURSOR=<ja|nein> KEIN_MASKENFELD=<ja|nein> STELLE=<ja|nein>
         REST_GLEICH=<ja|nein> MASKE_GLEICH=<ja|nein> ABLAGE=<ja|nein> E2E_EXIT=<rc>
Schreibt nichts außer über den normalen Brücken-Weg (diktat_e2e: Sicherung nur 451898, nie vidieren)."""
import importlib.util
import json
import os
import sys

E2B_NICHT_FUER_MC = ("Ohne Sono-Diktat", "E4a Korrektur im Feld", "EOL → Ablage")
KLICK = "befund_klick_vor#Keine suspekten|mammären|axillären|Sonographie:"   # vor den Sono-Text (e2_sono.wav)
MARK = "befund_suchen#axillären Herde|axillaeren Herde|Herde"


def e2e_laden(pfad):
    sys.path.insert(0, os.path.dirname(os.path.abspath(pfad)))
    spec = importlib.util.spec_from_file_location("diktat_e2e", pfad)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def faelle(m):
    maske = m._START + [{"warte_auf": "maske", "timeout_s": 30}, {"trigger": "geraet#ambient"}, {"merke": "maske_offen"},
                        {"taste": "RECORD"}, {"sprich": "e2_inspektion.wav"}, {"taste": "FF"},
                        {"sprich": "e2_mammo.wav"}, {"taste": "FF"}, {"merke": "feld_sono"},
                        {"sprich": "e2_sono.wav"}, {"taste": "FF"}, {"sprich": "e2_ergebnis.wav"}] + m._INS
    ergaenzung = [{"taste": "RECORD"}, {"merke": "start"}, {"sprich": "e4_maske_korrektur.wav"},
                  {"taste": "RECORD", "danach_s": 6}, {"merke": "pause"},
                  {"taste": "INS"}, {"warte_auf": "kontrolle", "timeout_s": 300}, {"merke": "nach_korrektur"}]
    return {
        "MC1": maske + [{"trigger": KLICK}, {"merke": "markiert"}] + ergaenzung + m._EOL,
        "MC2": maske + [{"trigger": "nur_text_an#mc2"}, {"trigger": MARK}, {"merke": "markiert"}] + ergaenzung
        + [{"trigger": "nur_text_aus#mc2"}] + m._EOL,
    }


def main(argv):
    if "--e2e" not in argv:
        print(__doc__)
        return 2
    i = argv.index("--e2e")
    m = e2e_laden(argv[i + 1])
    rest = argv[:i] + argv[i + 2:]
    fall = rest[0] if rest else ""
    f = faelle(m)
    if fall not in f:
        print(f"MCABN=rot GRUND=fall_unbekannt ({fall})")
        return 2
    for name, ablauf in f.items():
        m.FAELLE[name] = {"titel": f"Mammo-Cursor-Abnahme {name}: Diktat an Cursor/Markierung rechts trotz offener Maske",
                          "eol": True, "abschnitte": 1, "maske": True, "werte": {"ACR": "2", "BIRADS": "1"},
                          "ablauf": ablauf}
    nur_auswerten = "--nur-auswerten" in rest
    rest = [x for x in rest if x != "--nur-auswerten"]
    rc = None if nur_auswerten else m.main(["fall"] + rest)
    a = {rest[k]: rest[k + 1] for k in range(len(rest) - 1) if rest[k].startswith("--")}
    r = m.json_lesen(os.path.join(os.path.abspath(a.get("--arbeit", ".")), fall, "ergebnis.json")) or {}
    z = r.get("zustand") or {}
    mk = (z.get("markiert") or {}).get("markiert") or {}
    st = z.get("start") or {}
    ni, nk = z.get("nach_ins") or {}, z.get("nach_korrektur") or {}
    txt = (r.get("ablage") or {}).get("txt") or ""
    n = len(mk.get("text") or "")
    soll_status = f"Ersetzt markierten Text ({n} Zeichen)" if fall == "MC2" else "Ergänzung an Cursor-Stelle"
    status_ok = soll_status in str(st.get("status_text") or "") and st.get("einfuegen_ziel") is not None
    sm, km = st.get("maske") or {}, nk.get("maske") or {}
    kein_feld = sm.get("offen") is True and sm.get("abschnitte_offen") == 0 \
        and not any(f.get("wartet") for f in sm.get("felder") or [])
    maske_gleich = bool(km) and km.get("version") == (ni.get("maske") or {}).get("version") \
        and km.get("befund_version") == (ni.get("maske") or {}).get("befund_version")
    vor, nach = mk.get("vorher"), mk.get("nachher")
    erg = nk.get("result_voll") or ""
    rest_gleich = vor is not None and nach is not None and erg.startswith(vor) and erg.endswith(nach)
    mitte = erg[len(vor):len(erg) - len(nach)] if rest_gleich else ""
    stelle = rest_gleich and bool(mitte.strip()) and (fall != "MC2" or (mk.get("text") or "\0") not in mitte)
    print("\n--- Stelle ---\n" + json.dumps({k: mk.get(k) for k in ("text", "von", "bis")}, ensure_ascii=False)
          + "\n--- dort jetzt ---\n" + mitte + "\n--- Status bei RECORD ---\n" + str(st.get("status_text"))
          + "\n--- abgelegter Text (<Nr>.rakscribe.txt, synthetisch) ---\n" + txt + "\n--- Ende ---")
    ablage = bool(txt) and m._gleich(txt, erg)
    pr = r.get("pruefungen") or []
    e2e_rot = [q["pruefung"] for q in pr if not q.get("ok") and not q["pruefung"].startswith(E2B_NICHT_FUER_MC)]
    e2e_ok = bool(pr) and not e2e_rot
    for q in e2e_rot:
        print("E2E rot: " + q)
    ok = status_ok and kein_feld and stelle and rest_gleich and maske_gleich and ablage and e2e_ok
    j = lambda b: "ja" if b else "nein"   # noqa: E731
    print(f"MCABN={'ok' if ok else 'rot'} FALL={fall} NR={a.get('--nr')} STATUS_CURSOR={j(status_ok)} "
          f"KEIN_MASKENFELD={j(kein_feld)} STELLE={j(stelle)} REST_GLEICH={j(rest_gleich)} "
          f"MASKE_GLEICH={j(maske_gleich)} ABLAGE={j(ablage)} E2E={'ok' if e2e_ok else 'rot'} "
          f"E2E_EXIT={'-' if rc is None else rc}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
