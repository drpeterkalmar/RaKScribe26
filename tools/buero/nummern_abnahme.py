r"""Abnahme kaiscribe-nummern-zeller-n1 am Büro-PC (Georg 30.11.2026: „Wenn wir Punkte ändern, musst du direkt die Punkte
darunter auch ändern“ + „Neue Zeller-Ortens-Sklerose“).

Fährt EIN echtes KaiScribe-Diktat am Testpatienten 451898 mit dem E2E-Werkzeug der Praxis (ris-mods e2e/diktat_e2e.py:
KaiScribe-KOPIE im WAV-Modus als Gast, eigene Brücke, CAS-Auftrag + Leistungen aus der Datenbank, echte KI, EOL →
<Nr>.rakscribe.txt = Brieftext, JobFinished). Die Hand-Änderungen im Befund rechts macht die Kopie selbst über die
Selbsttest-Trigger ergebnis_loeschen#/ergebnis_tippen#/befund_kopieren (echte Tk-Löschungen → <<Modified>> → entprellt).
Fälle:
  N1  = LWS-WAV der Teststrecke (echte Spracherkennung) → INS → Ergebnis-Punkte 2 und 4 löschen → nach 1,5 s lückenlos,
        Cursor an der Löschstelle → EOL → Brieftext lückenlos
  N1T = wie N1, aber das LWS-Diktat getippt (text_ins, falls die WAV weniger als 4 Ergebnispunkte ergibt)
  N2  = getipptes LWS-Diktat → INS → bis auf Punkt 1 löschen (Nummer weg) → Punkt tippen (wieder 1./2.) →
        „Befund kopieren“ (Text, der in die Ablage ginge, lückenlos) → EOL → Brieftext lückenlos
  N3  = getipptes LWS-Diktat mit „neue Zeller-Ortens-Sklerose“ (wie Roh-Transkript 20261130139) → INS → Satz fehlt,
        rote Prüfzeile „… nicht übernommen – „Zeller-Ortens-Sklerose“ unbekannt …“ → EOL → Brief ohne den Satz
Aufruf (py -3.12, nur Standardbibliothek; alle weiteren Argumente gehen unverändert an diktat_e2e.py fall):
  py -3.12 nummern_abnahme.py --e2e <...\e2e\diktat_e2e.py> N1 --nr <Nr> --arbeit <A> --rakscribe <Kopie\KaiScribe.exe>
         --bruecke <...> --schluessel <Praxis-Schlüssel.json>
Ausgabe: Prüfzeilen von diktat_e2e, Ergebnis-Abschnitte (synthetisch) und eine Schlusszeile
  NUMABN=<ok|rot> FALL=<..> NR=<Nr> VOR=<Nummern> NACH=<Nummern> CURSOR=<ok|rot> KOPIE=<ok|rot|-> BRIEF=<ok|rot>
         UNKLAR=<ok|rot|-> E2E_EXIT=<rc>
Schreibt nichts außer über den normalen Brücken-Weg (diktat_e2e: Sicherung nur 451898, nie vidieren)."""
import importlib.util
import os
import re
import sys

LWS = ("Lendenwirbelsäule in 2 Ebenen. Mineralgehalt regelrecht. Osteochondrose L4/L5 mit Höhenminderung des "
       "Bandscheibenfaches. Spondylophytenbildung L2/L3, mäßig. Facettengelenksarthrose L5/S1. Linkskonvexe Skoliose "
       "der LWS. Hyperlordose. Kein Frakturnachweis.")
ZELLER = ("Lendenwirbelsäule in 2 Ebenen. Mineralgehalt regelrecht. neue Zeller-Ortens-Sklerose. Spondylophytenbildung "
          "L2/L3, mäßig. Osteochondrose L4/L5. Neoarthrosis interspinosa L2 bis S1.")


def e2e_laden(pfad):
    sys.path.insert(0, os.path.dirname(os.path.abspath(pfad)))
    spec = importlib.util.spec_from_file_location("diktat_e2e", pfad)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def faelle(m):
    tippen = lambda t: m._START + [{"trigger": "text_ins#1|" + t, "danach_s": 3},   # noqa: E731
                                   {"warte_auf": "kontrolle", "timeout_s": 300}, {"merke": "nach_ins"}]
    loeschen = [{"trigger": "ergebnis_loeschen#2,4"}, {"warte_s": 1.5}, {"merke": "nach_loeschen"}]
    return {
        "N1": m._START + [{"taste": "RECORD"}, {"sprich": "e1_lws.wav"}] + m._INS + loeschen + m._EOL,
        "N1T": tippen(LWS) + loeschen + m._EOL,
        "N2": tippen(LWS) + [{"trigger": "ergebnis_loeschen#2,3,4,5,6,7,8,9,10,11,12"}, {"warte_s": 1.5},
                             {"merke": "nach_eins"}, {"trigger": "ergebnis_tippen#Neuer Punkt von Hand."},
                             {"warte_s": 1.5}, {"merke": "nach_tippen"}, {"trigger": "befund_kopieren"},
                             {"merke": "kopiert"}] + m._EOL,
        "N3": tippen(ZELLER) + m._EOL,
    }


def ergebnis(text):
    """Zeilen des (letzten) Ergebnis-Abschnitts."""
    teile = re.split(r"(?mi)^\s*#+\s*Ergebnis:?\s*$", text or "")
    if len(teile) < 2:
        return []
    return [z for z in re.split(r"(?m)^\s*#", teile[-1])[0].split("\n") if z.strip()]


def nummern(zeilen):
    return [int(m.group(1)) for m in (re.match(r"\s*(\d+)\.\s", z) for z in zeilen) if m]


def lueckenlos(zeilen):
    n = nummern(zeilen)
    return n == list(range(1, len(n) + 1)) and (len(n) >= 2 or not n)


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
        print(f"NUMABN=rot GRUND=fall_unbekannt ({fall})")
        return 2
    for name, ablauf in f.items():
        m.FAELLE[name] = {"titel": f"Nummern-Abnahme {name}: Ergebnis lückenlos / Unklar-Gate", "eol": True,
                          "abschnitte": 1, "ablauf": ablauf}
    rc = m.main(["fall"] + rest)
    a = {rest[k]: rest[k + 1] for k in range(len(rest) - 1) if rest[k].startswith("--")}
    r = m.json_lesen(os.path.join(os.path.abspath(a.get("--arbeit", ".")), fall, "ergebnis.json")) or {}
    z = r.get("zustand") or {}
    txt = (r.get("ablage") or {}).get("txt") or ""
    vor = ergebnis((z.get("nach_ins") or {}).get("result_voll"))
    brief = ergebnis(txt)
    aus = {"VOR": ",".join(map(str, nummern(vor))) or "-"}
    ok, cur, kop, unklar = bool(txt) and rc == 0 and lueckenlos(brief), "-", "-", "-"
    print("\n--- Ergebnis nach INS ---\n" + "\n".join(vor))
    if fall in ("N1", "N1T"):
        nach_z = z.get("nach_loeschen") or {}
        nach = ergebnis(nach_z.get("result_voll"))
        edit = nach_z.get("ergebnis_edit") or {}
        geloescht = len(edit.get("geloescht") or [])
        zeile = ((nach_z.get("cursor") or {}).get("zeile") or "")
        # Cursor an der Löschstelle: in der Zeile, die vorher direkt nach Punkt 2 kam (Text ohne Nummer gleich)
        ohne = lambda s: re.sub(r"^\s*\d+\.\s*", "", s or "").strip()   # noqa: E731
        cur = "ok" if zeile and ohne(zeile) == ohne(edit.get("cursor_nach")) else "rot"
        aus["NACH"] = ",".join(map(str, nummern(nach))) or "-"
        ok = ok and len(vor) >= 3 and lueckenlos(nach) and len(nach) == len(vor) - geloescht and cur == "ok"
        print("--- nach Löschen (1,5 s) ---\n" + "\n".join(nach) + f"\n--- Cursor-Zeile ---\n{zeile}")
    elif fall == "N2":
        eins = ergebnis((z.get("nach_eins") or {}).get("result_voll"))
        zwei = ergebnis((z.get("nach_tippen") or {}).get("result_voll"))
        kopie = ergebnis((z.get("kopiert") or {}).get("kopiert"))
        kop = "ok" if len(kopie) == 2 and lueckenlos(kopie) else "rot"
        aus["NACH"] = f"eins:{len(eins)}/{nummern(eins) or 'ohne'};zwei:{','.join(map(str, nummern(zwei)))}"
        ok = ok and len(eins) == 1 and not nummern(eins) and nummern(zwei) == [1, 2] and kop == "ok"
        print("--- ein Punkt übrig ---\n" + "\n".join(eins) + "\n--- Punkt getippt ---\n" + "\n".join(zwei)
              + "\n--- kopiert (Ergebnis) ---\n" + "\n".join(kopie))
    else:
        ins = z.get("nach_ins") or {}
        hinw = [h for h in (ins.get("cas_hinweise") or []) if "Zeller-Ortens-Sklerose" in h and "nicht übernommen" in h]
        unklar = "ok" if hinw and "Zeller" not in (ins.get("result_voll") or "") and "Zeller" not in txt else "rot"
        aus["NACH"] = "-"
        ok = ok and unklar == "ok"
        print("--- Prüfzeilen ---\n" + "\n".join(ins.get("cas_hinweise") or []))
    print("--- Brieftext Ergebnis (<Nr>.rakscribe.txt, synthetisch) ---\n" + "\n".join(brief) + "\n--- Ende ---")
    print(f"NUMABN={'ok' if ok else 'rot'} FALL={fall} NR={a.get('--nr')} VOR={aus['VOR']} NACH={aus['NACH']} "
          f"CURSOR={cur} KOPIE={kop} BRIEF={'ok' if txt and lueckenlos(brief) else 'rot'} UNKLAR={unklar} E2E_EXIT={rc}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
