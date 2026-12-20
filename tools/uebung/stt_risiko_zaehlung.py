"""STT-Risikoprüfung: Zählung (kaiscribe-stt-risiko-pruefung-n1, Go Georg 20.12.2026) – nur LESEN, maskiert.

Zählt je Fehlerart (Seite / Verneinung / Zahl+Einheit) …
  A  gespeicherte Übungs-Korrekturen (korrekturen.py --json: abgegeben → korrigiert, rg + kp): hat der Arzt eine Seite, eine
     Verneinung oder eine Zahl geändert?  (arten_aus_diff)
  B  die Prüfung selbst über alle Soll-Fälle mit Diktat-Ereignissen und alle Schreibplatz-Diktate (Übungs-VM): wie viele
     rote Zeilen gäbe es? (Soll-Fälle sind rg UND kp; kp zählt nur als Statistik, der Schalter bleibt aus.)
Namen/Daten sind in den Quellen schon maskiert; hier wird nichts außer Satz + Grund ausgegeben.
  python3 tools/uebung/stt_risiko_zaehlung.py [--korrekturen korr.json] [--schreibplatz <ordner>] [--json]
"""
import argparse
import collections
import glob
import json
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, os.path.join(REPO, "source_code"))
import schreibplatz as sp  # noqa: E402
import stt_risiko as sr  # noqa: E402

ARTEN = ("seite", "verneinung", "zahl")


def korrekturen_zaehlen(liste):
    """→ ({art: [Beispiel]}, Zahl geprüfter Korrekturen mit Textänderung)"""
    z, n = collections.defaultdict(list), 0
    for x in liste:
        if x.get("quelle") == "markiert":
            continue
        n += 1
        minus = [t for o, t in x.get("diff") or [] if o == "-"]
        plus = [t for o, t in x.get("diff") or [] if o == "+"]
        for a in sr.arten_aus_diff(" ".join(minus), " ".join(plus)):
            z[a].append(f"{x['tag']} {x['rh']} {x['kuerzel']}: „{' '.join(minus)[:80]}“ → „{' '.join(plus)[:80]}“")
    return z, n


def fassung_funde(text, ereignisse, leistungen, kuerzel="rg"):   # Statistik: Schalter egal (kp zählt hier mit)
    d = sp.abgabe(sp.neu(), text, ereignisse, None, leistungen=leistungen)
    return sp.risiko(d["fassungen"][-1], kuerzel, ohne_schalter=True)


def bestand_zaehlen(soll_faelle, schreibplatz_dateien):
    z = collections.defaultdict(list)
    n = collections.Counter()
    for f in soll_faelle:
        if not f.get("ereignisse") or not f.get("soll"):
            continue
        k = (f.get("kuerzel") or "rg")
        n[k] += 1
        for x in fassung_funde(f["soll"], f["ereignisse"], f.get("leistungen"), k):
            z[x["art"]].append(f"{f['id']} ({k}): „{x['satz'][:90]}“ – {x['grund']}")
    for p in schreibplatz_dateien:
        d = sp.laden(p)
        if not d.get("fassungen"):
            continue
        n["schreibplatz"] += 1
        for x in sp.risiko(d["fassungen"][-1], "rg", ohne_schalter=True):
            z[x["art"]].append(f"{os.path.basename(p)}: „{x['satz'][:90]}“ – {x['grund']}")
    return z, n


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--korrekturen")
    ap.add_argument("--schreibplatz")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    kz, kn = ({}, 0)
    if a.korrekturen:
        kz, kn = korrekturen_zaehlen(json.load(open(a.korrekturen, encoding="utf-8")))
    faelle = json.load(open(os.path.join(REPO, "tests", "regel_register", "soll_faelle.json"), encoding="utf-8"))["faelle"]
    dat = sorted(glob.glob(os.path.join(a.schreibplatz, "*", "*", "*.json"))) if a.schreibplatz else []
    bz, bn = bestand_zaehlen(faelle, dat)
    out = {"korrekturen_geprueft": kn, "korrekturen": {x: kz.get(x, []) for x in ARTEN},
           "bestand_geprueft": dict(bn), "bestand_funde": {x: bz.get(x, []) for x in ARTEN}}
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return 0
    print(f"A Gespeicherte Korrekturen mit Textänderung: {kn}")
    for x in ARTEN:
        print(f"  {x}: {len(out['korrekturen'][x])}", *("\n    " + b for b in out["korrekturen"][x][:5]))
    print(f"B Bestand geprüft: {dict(bn)}")
    for x in ARTEN:
        print(f"  {x}: {len(out['bestand_funde'][x])} rote Zeilen", *("\n    " + b for b in out["bestand_funde"][x][:8]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
