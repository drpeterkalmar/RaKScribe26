r"""Abnahme „Senf-Vorschlag ohne Diktat übernehmen“ (Karte #825) am Büro-PC, Testpatient 451898, Kürzel kp, Kompakt.

Wie kompakt_abnahme.py: KaiScribe-Kopie (= EXE von X:) als Gast über ris-mods e2e/diktat_e2e.py. In der config.ini der KOPIE
zeigt SENF_ORDNER auf einen eigenen Ordner; dieses Skript legt dort eine künstliche, auffällige Ablage <Nr>.json ab
(Wortlaut = Soll-Fall RH79-KP-SENF-VORSCHLAG). X:\KaiScribe\Daten\senf bleibt unberührt.
Fall S1 (CAS-Leistung clavl): Auftrag öffnen → Vorschlag aus der Ablage steht im Feld → Übernehmen OHNE Diktat → EOL an CAS
→ Brieftext <Nr>.rakscribe.txt = Soll. Nie vidieren, Storno macht der Aufrufer.
Aufruf: py -3.12 kp_senf_abnahme.py --e2e <diktat_e2e.py> --senf <Ordner> S1 --nr <Nr> --arbeit <A>
        --rakscribe <Kopie\KaiScribe.exe> --bruecke <...> --schluessel <...> [--formatierer <...>]
Schlusszeile: KPSENF=<ok|rot> NR=.. VORSCHLAG=.. MARKIERT=.. HINWEIS=.. OHNE_DIKTAT=.. UEBERNEHMEN=.. TEXT=<gleich|anders|fehlt>"""
import importlib.util
import json
import os
import re
import sys

BEFUND = ("AC-Gelenksarthrose links mit Randanbauten am Acromion und an der lateralen Clavicula, geringer Hochstand der "
          "lateralen Clavicula (projektionsabhängig, Tossy I–II nicht sicher abgrenzbar).")
ERGEBNIS = "AC-Gelenksarthrose links."
TITEL = "Röntgen der linken Clavicula"


def ablage(nr):
    rh = int(nr[8:])
    z = [f"RH {rh} · clavl · Befund: {BEFUND}", f"RH {rh} · clavl · Ergebnis: {ERGEBNIS}",
         f"RH {rh} · Vergleich: ohne Voraufnahme"]
    zeit = f"{nr[:4]}-{nr[4:6]}-{nr[6:8]}T12:00:00"
    return {"v": 1, "nr": nr, "status": "fertig", "befund": "auffaellig", "zeit": zeit, "weitere_laufen": False, "zeilen": z,
            "eintraege": [{"id": "f_abnahme", "status": "fertig", "zeit": zeit, "art": "Röntgen", "untersuchung": "clavl",
                           "titel": {"clavl": TITEL}, "befund": "auffaellig", "zeilen": z}]}


def flach(t):
    return re.sub(r"\s+", " ", re.sub(r"[#*]+", " ", t or "")).strip()


def finde(o, name):
    """Stand „merke:<name>“ irgendwo im Selbsttest-JSON (die Verschachtelung wechselt je Fassung)."""
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, dict) and (k == name or k.endswith((":" + name, "#" + name))):
                return v
        for v in o.values():
            t = finde(v, name)
            if t:
                return t
    return {}


def text_urteil(txt):
    f = flach(txt)
    if not f:
        return "fehlt"
    i, j, k = f.find(TITEL), f.find(BEFUND), f.rfind(ERGEBNIS)
    fremd = re.search(r"Unauffällige Darstellung|Vorschlag|Senf|⚠|Prüfen|Vergleich:|RH \d", f)
    return "gleich" if 0 <= i < j < k and not fremd and f.count(BEFUND) == 1 else "anders"


def main(argv):
    if "--e2e" not in argv or "--senf" not in argv or "S1" not in argv or "--nr" not in argv:
        print(__doc__)
        return 2
    opt = {}
    for n in ("--e2e", "--senf"):
        i = argv.index(n)
        opt[n] = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    nr = argv[argv.index("--nr") + 1]
    if not re.fullmatch(r"\d{11}", nr) or os.path.abspath(opt["--senf"]).lower().startswith("x:"):
        print("KPSENF=rot GRUND=Nummer_oder_Ordner")
        return 2
    sys.path.insert(0, os.path.dirname(os.path.abspath(opt["--e2e"])))
    spec = importlib.util.spec_from_file_location("diktat_e2e", opt["--e2e"])
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    os.makedirs(opt["--senf"], exist_ok=True)
    with open(os.path.join(opt["--senf"], nr + ".json"), "w", encoding="utf-8") as fh:
        json.dump(ablage(nr), fh, ensure_ascii=False)
    m.FAELLE["S1"] = {"titel": "Kompakt: auffälliger Senf → Vorschlag, Übernehmen ohne Diktat", "eol": True, "abschnitte": 1,
                      "ablauf": m._START + [{"warte_s": 12}, {"merke": "vorschlag"}, {"trigger": "kp_uebernehmen#1"},
                                            {"warte_auf": "kein_cas", "timeout_s": 90}, {"merke": "nach_eol"}, {"ende": True}]}
    rc = m.main(["fall"] + argv)
    a = {argv[k]: argv[k + 1] for k in range(len(argv) - 1) if argv[k].startswith("--")}
    r = m.json_lesen(os.path.join(os.path.abspath(a["--arbeit"]), "S1", "ergebnis.json")) or {}
    txt = (r.get("ablage") or {}).get("txt") or ""
    s = finde(r.get("zustand") or {}, "vorschlag")
    k = s.get("kompakt") or {}
    feld = str(s.get("result_voll") or "")
    print("\n--- Feld vor dem Übernehmen ---\n" + feld + "\n--- Kompakt-Stand ---\n" + json.dumps(k, ensure_ascii=False))
    print("--- abgelegter Text ---\n" + txt + "\n--- Ende ---")
    log = os.path.join(os.path.dirname(os.path.abspath(a["--rakscribe"])), "rakscribe.log")
    zl = [z for z in m.log_zeilen(log, r.get("start")) if re.search(r"\[(KOMPAKT|SENF|CAS|STT|WAV|AUDIO|ERROR)\]|Traceback", z)]
    print("--- Log der Kopie ---\n" + "\n".join(z[:260] for z in zl[-60:]) + "\n--- Ende ---")
    ohne = not any(re.search(r"\[STT\]|sprich|RECORD", z) for z in zl)
    vor, nach = text_urteil(feld), text_urteil(txt)
    mark = int(k.get("senf_markiert") or 0)
    hin = "übernommen – bitte prüfen" in (str(k.get("status")) + " " + str(k.get("herkunft")) + " " + str(s.get("status")))
    angeh = any("Übernehmen angehalten" in z for z in zl)
    ok = vor == nach == "gleich" and mark >= 1 and ohne and not angeh
    print(f"KPSENF={'ok' if ok else 'rot'} NR={nr} VORSCHLAG={vor} MARKIERT={mark} HINWEIS={'ja' if hin else 'nein'} "
          f"OHNE_DIKTAT={'ja' if ohne else 'nein'} UEBERNEHMEN={'angehalten' if angeh else ('eol' if txt else 'nein')} "
          f"TEXT={nach} E2E_EXIT={rc}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
