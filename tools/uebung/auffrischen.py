r"""KaiScribe-Übung: Übungstage automatisch frisch halten (kaiscribe-uebung-versionen-n1, 08.12.2026) – VM, rakauto.

Georg 07.12.: „wie man am leichtesten Updates aktualisiert“. Läuft nightly mit `vm_uebung.py auffrischen` (ordifrei):
  1. Ist der jüngste gespiegelte Tag ≥ 7 Tage alt (oder keiner da), wird ein junger VOLLER Ordi-Tag gespiegelt:
     Werktage von gestern rückwärts (höchstens 10 Tage – die Senf-Ablage hält nur ca. 14), der erste mit ≥ 30 fertigen
     kp/rg-Fällen, `--max 200`. CAS nur SELECT (spiegel.py), Daten bleiben auf der VM.
  2. Tage älter als 8 Wochen werden gelöscht (alte Tage bleiben also ≥ 4 Wochen), die neuesten 3 bleiben immer.
     Die Ablage der Abgaben/Korrekturen (X:\KaiScribe-Übung) bleibt unberührt.
Kein Neustart des Übungsdienstes nötig (er liest die Tagesdateien bei jeder Anfrage). Konsole: nur Zähler.

  py -3.12 -X utf8 auffrischen.py [--basis C:\RaK\kaiscribe_uebung] [--trocken] [--ohne-spiegel]
"""
from __future__ import annotations

import argparse
import os
import shutil
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import uebung_kern as K  # noqa: E402


def plan(vorhanden, heute):
    return {"faellig": K.spiegel_faellig(vorhanden, heute), "kandidaten": K.spiegel_kandidaten(vorhanden, heute),
            "weg": K.tage_veraltet(vorhanden, heute)}


def main(argv=None, spiegel_modul=None, heute=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--basis", default=r"C:\RaK\kaiscribe_uebung")
    ap.add_argument("--trocken", action="store_true", help="nur sagen, was passieren würde")
    ap.add_argument("--ohne-spiegel", action="store_true", help="nur alte Tage aufräumen")
    a = ap.parse_args(argv)
    daten = os.path.join(a.basis, "daten")
    heute = heute or K.jetzt().date()
    vorhanden = K.tage(daten)
    p = plan(vorhanden, heute)
    print(f"AUFFRISCHEN tage={len(vorhanden)} juengster={vorhanden[0] if vorhanden else '-'} faellig={p['faellig']}", flush=True)
    rc = 0
    if p["faellig"] and not a.ohne_spiegel:
        if spiegel_modul is None:
            import spiegel as spiegel_modul  # noqa: PLC0415 – erst hier (casdb nur auf der VM)
        v = None if a.trocken else spiegel_modul.verbinden()
        gespiegelt = None
        for t in p["kandidaten"]:
            if a.trocken:
                print(f"AUFFRISCHEN kandidat {t} (trocken)")
                continue
            if not v:
                rc = 1
                break
            n = spiegel_modul.zaehlen(t, v)
            summe = sum((n or {}).values())
            print(f"AUFFRISCHEN kandidat {t} " + " ".join(f"{k}={(n or {}).get(k, 0)}" for k in K.KUERZEL), flush=True)
            if summe >= K.SPIEGEL_MIN_FAELLE:
                z = spiegel_modul.tag_spiegeln(t, a.basis, K.SPIEGEL_MAX, v)
                if z and z.get("ok"):
                    gespiegelt = t
                    print(f"AUFFRISCHEN gespiegelt {t} ok={z['ok']} fehler={z['fehler']}")
                else:
                    rc = 1
                break
        if not gespiegelt and not a.trocken:
            print("AUFFRISCHEN kein voller Tag gespiegelt")
        vorhanden = K.tage(daten)
        p["weg"] = K.tage_veraltet(vorhanden, heute)
    for t in p["weg"]:
        ziel = os.path.join(daten, t)
        if a.trocken:
            print(f"AUFFRISCHEN weg {t} (trocken)")
            continue
        if os.path.realpath(ziel).startswith(os.path.realpath(daten) + os.sep) and K.TAG_RE.match(t):
            shutil.rmtree(ziel, ignore_errors=True)
            print(f"AUFFRISCHEN weg {t}")
    print(f"AUFFRISCHEN fertig tage={','.join(K.tage(daten))}")
    return rc


if __name__ == "__main__":
    sys.exit(main())
