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

kaiscribe-uebung-ferien-viele-tage-n1 (Georg 18.12.2026, „viele Tage und Übungsfälle“ für die Weihnachtsferien):
  1'. Statt 1 Tag/Woche: ALLE Werktage ab K.SPIEGEL_AB (1.10.2026), jüngste zuerst – heute selbst, sobald die Ordi zu ist
     (Mo–Do ab 20:15, Fr ab 13:30), dann einmal Nachspiegeln am Ordi-Tag gespiegelter Tage (spät vidierte Befunde),
     dann Lücken. Höchstens --max-tage Tage je Lauf (Cron 3; Grundstock einmal mit --max-tage 80) und nie während der
     Ordi-Zeit (K.ordifrei). Tage mit < K.SPIEGEL_MIN_FAELLE fertigen Fällen merkt sich daten\_ausgelassen.json.
     Die Senf-Ablage deckelt die Tage NICHT mehr (ohne Ablage: Vorschlag leer + Hinweis, spiegel.OHNE_ABLAGE_HINWEIS).
  2'. Gelöscht wird bis K.AUFRAEUMEN_AB (01.02.2027) nichts, danach Tage > K.TAGE_AUFHEBEN (120) Tage.
  3'. Gerüst mit Zeitbudget (--budget-s, jüngste Tage zuerst); was nicht fertig wird, rechnet der nächste Lauf.
  Sperre daten\_spiegel.lock: zwei Läufe (Cron + Grundstock) spiegeln nie gleichzeitig.

  py -3.12 -X utf8 auffrischen.py [--basis C:\RaK\kaiscribe_uebung] [--trocken] [--ohne-spiegel] [--max-tage N]
                                  [--budget-s S] [--immer]
"""
from __future__ import annotations

import argparse
import os
import shutil
import sys
import time
import json

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import uebung_kern as K  # noqa: E402


AUSGELASSEN = "_ausgelassen.json"
SPERRE = "_spiegel.lock"
SPERRE_ALT_S = 8 * 3600


def _json_lesen(p, leer):
    try:
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, type(leer)) else leer
    except (OSError, ValueError):
        return leer


def _json_schreiben(p, d):
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    os.replace(tmp, p)


def staende(daten, tage):
    """{tag: stand des Spiegels} aus anonym.json (nur der Kopf zählt)."""
    aus = {}
    for t in tage:
        d = _json_lesen(os.path.join(daten, t, "anonym.json"), {})
        if d.get("stand"):
            aus[t] = d["stand"]
    return aus


def plan(vorhanden, heute, jetzt=None, daten=None):
    """Was dieser Lauf tun würde: Kandidaten in Reihenfolge (neu heute/jüngste Lücken, Nachspiegeln, ältere Lücken)."""
    jetzt = jetzt or K.jetzt()
    ausgelassen = set(_json_lesen(os.path.join(daten, AUSGELASSEN), {})) if daten else set()
    mit_heute = jetzt.date() == heute and heute.weekday() < 5 and K.ordifrei(jetzt) and jetzt.hour >= 12
    neu = K.spiegel_kandidaten(vorhanden, heute, mit_heute=mit_heute, ausgelassen=ausgelassen)
    nach = K.nachspiegeln(staende(daten, vorhanden), heute) if daten else []
    kand = neu[:1] + [t for t in nach if t not in neu[:1]] + neu[1:]
    return {"faellig": bool(kand), "kandidaten": kand, "nach": nach, "ordifrei": K.ordifrei(jetzt),
            "weg": K.tage_veraltet(vorhanden, heute)}


def sperre_nehmen(daten):
    p = os.path.join(daten, SPERRE)
    try:
        if time.time() - os.path.getmtime(p) < SPERRE_ALT_S:
            return False
        os.remove(p)
    except OSError:
        pass
    try:
        fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, f"{os.getpid()} {K.jetzt().isoformat(timespec='seconds')}".encode())
        os.close(fd)
        return True
    except OSError:
        return False


def sperre_geben(daten):
    try:
        os.remove(os.path.join(daten, SPERRE))
    except OSError:
        pass


def spiegeln(a, daten, p, heute, spiegel_modul, uhr=None):
    """Kandidaten spiegeln (höchstens a.max_tage Tage, Zeitbudget) → rc."""
    if spiegel_modul is None:
        import spiegel as spiegel_modul  # noqa: PLC0415 – erst hier (casdb nur auf der VM)
    if a.trocken:
        for t in p["kandidaten"][:a.max_tage]:
            print(f"AUFFRISCHEN kandidat {t} (trocken)")
        return 0
    v = spiegel_modul.verbinden()
    if not v:
        return 1
    ausgelassen = _json_lesen(os.path.join(daten, AUSGELASSEN), {})
    start, n_tage, n_zaehl, rc = time.monotonic(), 0, 0, 0
    for t in p["kandidaten"]:
        if n_tage >= a.max_tage or n_zaehl >= 4 * a.max_tage + 6 or time.monotonic() - start > a.budget_s * 0.6:
            print("AUFFRISCHEN spiegel pausiert (Rest → nächster Lauf)")
            break
        if not (a.immer or K.ordifrei(K.jetzt() if uhr is None else uhr())):    # langer Lauf: bei Ordi-Beginn aufhören
            print("AUFFRISCHEN spiegel angehalten (Ordi-Zeit beginnt)")
            break
        n = spiegel_modul.zaehlen(t, v)
        n_zaehl += 1
        if n is None:
            rc = 1
            continue
        summe = sum(n.values())
        print(f"AUFFRISCHEN kandidat {t} " + " ".join(f"{k}={n.get(k, 0)}" for k in K.KUERZEL), flush=True)
        if summe < K.SPIEGEL_MIN_FAELLE:
            if (heute - K._tag_datum(t)).days >= 3 and t not in p["nach"]:      # später vidiert? 3 Tage abwarten
                ausgelassen[t] = summe
                _json_schreiben(os.path.join(daten, AUSGELASSEN), ausgelassen)
            continue
        z = spiegel_modul.tag_spiegeln(t, a.basis, K.SPIEGEL_MAX, v)
        n_tage += 1
        if z and z.get("ok"):
            print(f"AUFFRISCHEN gespiegelt {t} ok={z['ok']} fehler={z['fehler']}", flush=True)
        else:
            rc = 1
    return rc


def main(argv=None, spiegel_modul=None, heute=None, jetzt=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--basis", default=r"C:\RaK\kaiscribe_uebung")
    ap.add_argument("--trocken", action="store_true", help="nur sagen, was passieren würde")
    ap.add_argument("--ohne-spiegel", action="store_true", help="nur alte Tage aufräumen")
    ap.add_argument("--ohne-geruest", action="store_true", help="Gerüst nicht nachrechnen")
    ap.add_argument("--tage-auflisten", action="store_true", help="nur die vorhandenen Übungstage nennen (vm_uebung neu-spiegeln)")
    ap.add_argument("--max-tage", type=int, default=K.SPIEGEL_JE_LAUF, help="höchstens so viele Tage spiegeln")
    ap.add_argument("--budget-s", type=int, default=1200, help="Zeitbudget des Laufs (Spiegel ≤ 60 %%, Gerüst danach)")
    ap.add_argument("--immer", action="store_true", help="auch während der Ordi-Zeit spiegeln (nur von Hand)")
    a = ap.parse_args(argv)
    daten = os.path.join(a.basis, "daten")
    if a.tage_auflisten:            # kaiscribe-knie-ganzbein-n1: alle Tage mit dem Brücken-Code neu erzeugen
        for t in K.tage(daten):
            print(f"AUFFRISCHEN TAG {t}")
        return 0
    test_jetzt = jetzt is not None
    jetzt = jetzt or K.jetzt()
    heute = heute or jetzt.date()
    vorhanden = K.tage(daten)
    p = plan(vorhanden, heute, jetzt, daten)
    print(f"AUFFRISCHEN tage={len(vorhanden)} juengster={vorhanden[0] if vorhanden else '-'} "
          f"kandidaten={len(p['kandidaten'])} nach={len(p['nach'])} ordifrei={p['ordifrei']}", flush=True)
    rc = 0
    t0 = time.monotonic()
    if p["faellig"] and not a.ohne_spiegel:
        if not (p["ordifrei"] or a.immer):
            print("AUFFRISCHEN spiegel nicht jetzt (Ordi-Zeit: Mo–Do ab 20:15, Fr ab 13:30, Wochenende)")
        elif not a.trocken and not (os.makedirs(daten, exist_ok=True) or sperre_nehmen(daten)):
            print("AUFFRISCHEN spiegel läuft schon (Sperre) – dieser Lauf spiegelt nicht")
        else:
            try:
                rc = spiegeln(a, daten, p, heute, spiegel_modul, uhr=(lambda: jetzt) if test_jetzt else None)
            finally:
                if not a.trocken:
                    sperre_geben(daten)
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
            rest = max(60, a.budget_s - (time.monotonic() - t0))
            if G.alle(a.basis, nur_fehlende=True, bis=time.monotonic() + rest):
                print("AUFFRISCHEN geruest mit Fehlern (Fälle ohne Gerüst bleiben übbar)")
        except Exception as ex:   # noqa: BLE001 – Gerüst darf das Auffrischen nie kippen
            print(f"AUFFRISCHEN geruest nicht gerechnet ({type(ex).__name__})")
    tg = K.tage(daten)
    print(f"AUFFRISCHEN fertig tage={len(tg)} faelle={sum(_faelle(daten, t) for t in tg)} "
          f"von={tg[-1] if tg else '-'} bis={tg[0] if tg else '-'}")
    return rc


def _faelle(daten, t):
    return len(_json_lesen(os.path.join(daten, t, "anonym.json"), {}).get("faelle") or [])


if __name__ == "__main__":
    sys.exit(main())
