r"""KaiScribe-Übung: Übungstage automatisch frisch halten (kaiscribe-uebung-versionen-n1, 08.12.2026) – VM, rakauto.

Georg 07.12.: „wie man am leichtesten Updates aktualisiert“. Läuft nightly mit `vm_uebung.py auffrischen` (ordifrei):
  1. Ist der jüngste gespiegelte Tag ≥ 7 Tage alt (oder keiner da), wird ein junger VOLLER Ordi-Tag gespiegelt:
     Werktage von gestern rückwärts (höchstens 10 Tage – die Senf-Ablage hält nur ca. 14), der erste mit ≥ 30 fertigen
     kp/rg-Fällen, `--max 200`. CAS nur SELECT (spiegel.py), Daten bleiben auf der VM.
     kaiscribe-uebung-ordi-setting-n1 (Georg 08.12.): unter den vollen Tagen gewinnt der mit den meisten IB-Lab-Fällen
     (Becken, Ganzbein, Fuß, GWS – Module HIPPO/LAMA/FROG/SQUIRREL doppelt gezählt) und Senf (spiegel.tag_bewertung).
  2. Tage älter als 8 Wochen werden gelöscht (alte Tage bleiben also ≥ 4 Wochen), die neuesten 3 bleiben immer.
     Die Ablage der Abgaben/Korrekturen (X:\KaiScribe-Übung) bleibt unberührt.
  3. Gerüst wie in der Ordi (geruest.py) für jeden Tag × jede angebotene Version nachrechnen, wo es fehlt/veraltet ist.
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
    ap.add_argument("--ohne-geruest", action="store_true", help="Gerüst nicht nachrechnen")
    ap.add_argument("--tage-auflisten", action="store_true", help="nur die vorhandenen Übungstage nennen (vm_uebung neu-spiegeln)")
    a = ap.parse_args(argv)
    daten = os.path.join(a.basis, "daten")
    if a.tage_auflisten:            # kaiscribe-knie-ganzbein-n1: alle Tage mit dem Brücken-Code neu erzeugen
        for t in K.tage(daten):
            print(f"AUFFRISCHEN TAG {t}")
        return 0
    heute = heute or K.jetzt().date()
    vorhanden = K.tage(daten)
    p = plan(vorhanden, heute)
    print(f"AUFFRISCHEN tage={len(vorhanden)} juengster={vorhanden[0] if vorhanden else '-'} faellig={p['faellig']}", flush=True)
    rc = 0
    if p["faellig"] and not a.ohne_spiegel:
        if spiegel_modul is None:
            import spiegel as spiegel_modul  # noqa: PLC0415 – erst hier (casdb nur auf der VM)
        v = None if a.trocken else spiegel_modul.verbinden()
        gespiegelt, voll = None, []
        for t in p["kandidaten"]:
            if a.trocken:
                print(f"AUFFRISCHEN kandidat {t} (trocken)")
                continue
            if not v:
                rc = 1
                break
            n = spiegel_modul.zaehlen(t, v)
            summe = sum((n or {}).values())
            bew = getattr(spiegel_modul, "tag_bewertung", None)
            b = bew(t) if (bew and summe >= K.SPIEGEL_MIN_FAELLE) else {"punkte": 0}
            print(f"AUFFRISCHEN kandidat {t} " + " ".join(f"{k}={(n or {}).get(k, 0)}" for k in K.KUERZEL)
                  + (f" ibl={b.get('ibl', 0)} senf={b.get('senf', 0)}" if bew else ""), flush=True)
            if summe >= K.SPIEGEL_MIN_FAELLE:
                voll.append((b.get("punkte", 0), t))
                if not bew:
                    break               # ohne Bewertung wie bisher: der jüngste volle Tag
        if voll:
            t = max(voll, key=lambda x: (x[0], x[1]))[1]
            z = spiegel_modul.tag_spiegeln(t, a.basis, K.SPIEGEL_MAX, v)
            if z and z.get("ok"):
                gespiegelt = t
                print(f"AUFFRISCHEN gespiegelt {t} ok={z['ok']} fehler={z['fehler']}")
            else:
                rc = 1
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
    if not a.trocken and not a.ohne_geruest:
        try:
            import geruest as G  # noqa: PLC0415
            if G.alle(a.basis, nur_fehlende=True):
                print("AUFFRISCHEN geruest mit Fehlern (Fälle ohne Gerüst bleiben übbar)")
        except Exception as ex:   # noqa: BLE001 – Gerüst darf das Auffrischen nie kippen
            print(f"AUFFRISCHEN geruest nicht gerechnet ({type(ex).__name__})")
    print(f"AUFFRISCHEN fertig tage={','.join(K.tage(daten))}")
    return rc


if __name__ == "__main__":
    sys.exit(main())
