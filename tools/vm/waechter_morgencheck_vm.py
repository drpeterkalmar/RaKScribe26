"""Morgen-Check SM-Wächter – Leseteil auf der Automaten-VM (rakauto mit X:, nur lesen). kaiscribe-autostart-ueberall-n1.

Aufruf vom Hetzner über tools/vm/x_lauf_hetzner.py (verbindet X: nur für diese Sitzung):
  py -3.12 -X utf8 waechter_morgencheck_vm.py [--ab 06:00] [--tag JJJJMMTT]
Ausgabe: genau eine Zeile „MORGENCHECK_JSON {…}“ – nur PC-Namen, Windows-Benutzer, Versionen, Uhrzeiten, Zähler.
Nie Diktatnummer, Patientenname oder Text (aus den Lauf-Dateien wird nur das Feld „rechner“ gelesen).

Quellen (alle auf X:):
  Lebenszeichen   X:\\KaiScribe\\Daten\\waechter\\<HOST>-<benutzer>.json        (Wächter, jede Minute)
  Anmeldung       X:\\KaiScribe\\Daten\\waechter\\<HOST>-<benutzer>.anmeldung.txt (Wächter-Starter bei der Anmeldung)
  Nutzung         X:\\KaiScribe\\Daten\\protokolle\\bruecke_<HOST>.log (+ X:\\RaKScribe\\…)  CAS-Diktat über die Brücke
                  X:\\KaiScribe\\Daten\\laeufe\\*.json („rechner“)                 KaiScribe-Befund
                  X:\\KaiScribe\\Programm\\rakscribe.log Zeilen „(<HOST>/<benutzer>“ ab 3.33.13 (Wächter/Fenster)
"""
import argparse
import datetime as dt
import glob
import json
import os
import re
import time

WAECHTER = r"X:\KaiScribe\Daten\waechter"
PROTOKOLLE = [r"X:\KaiScribe\Daten\protokolle", r"X:\RaKScribe\Daten\protokolle"]
LAEUFE = [r"X:\KaiScribe\Daten\laeufe", r"X:\RaKScribe\Daten\laeufe"]
RL = [r"X:\KaiScribe\Programm\rakscribe.log", r"X:\KaiScribe\Programm\rakscribe.log.1"]
NAME = re.compile(r"^[A-Za-z0-9_-]{1,40}$")
KENNUNG_RL = re.compile(r"\((?P<host>[A-Za-z0-9_-]{1,40})/(?P<benutzer>[A-Za-z0-9_-]{1,40})[,)]")
START_RL = re.compile(r"\[SM\] Wächter-Prozess (?P<ver>\S+) gestartet \((?P<host>[A-Za-z0-9_-]{1,40})/"
                      r"(?P<benutzer>[A-Za-z0-9_-]{1,40}), pid")
ZEIT_RL = re.compile(r"^\[(\d{4}-\d\d-\d\d) (\d\d:\d\d:\d\d)\]")
BRUECKE = re.compile(r"^bruecke_(?P<host>[A-Za-z0-9_-]{1,40})\.log$", re.I)


def _mtime(p):
    try:
        return os.path.getmtime(p)
    except OSError:
        return None


def lebenszeichen(ordner, jetzt):
    aus = []
    for p in sorted(glob.glob(os.path.join(ordner, "*.json"))):
        try:
            with open(p, encoding="utf-8") as f:
                d = json.load(f)
        except (OSError, ValueError):
            aus.append({"datei": os.path.basename(p)[:60], "lesbar": False})
            continue
        host, benutzer = str(d.get("host", "")), str(d.get("benutzer", ""))
        if not (NAME.match(host) and NAME.match(benutzer)):
            continue
        try:
            zeit = float(d.get("zeit"))
        except (TypeError, ValueError):
            zeit = _mtime(p) or 0.0
        aus.append({"host": host.upper(), "benutzer": benutzer, "version": str(d.get("version", ""))[:20],
                    "zeit": round(zeit, 1), "alter_s": int(jetzt - zeit), "zustand": str(d.get("zustand", ""))[:20],
                    "start": d.get("start"), "pid": d.get("pid") if isinstance(d.get("pid"), int) else None})
    return aus


ANMELDUNG = re.compile(r"^anmeldung \S+ \S+ (?P<host>[A-Za-z0-9_-]{1,40})/(?P<benutzer>[A-Za-z0-9_-]{1,40})\b")


def anmeldungen(ordner, ab):
    """Inhalt „anmeldung <datum> <zeit> HOST/benutzer starter 2“ (PC- und Benutzername dürfen „-“ enthalten → nicht aus
    dem Dateinamen raten); Zeit = Änderungszeit der Datei."""
    aus = []
    for p in sorted(glob.glob(os.path.join(ordner, "*.anmeldung.txt"))):
        t = _mtime(p)
        if t is None or t < ab:
            continue
        try:
            with open(p, encoding="utf-8-sig", errors="replace") as f:
                m = ANMELDUNG.match(f.readline().strip())
        except OSError:
            continue
        if m:
            aus.append({"host": m.group("host").upper(), "benutzer": m.group("benutzer"), "zeit": round(t, 1)})
    return aus


def _dazu(aktiv, host, quelle, t):
    h = host.upper()
    q = aktiv.setdefault(h, {})
    alt = q.get(quelle)
    q[quelle] = min(alt, round(t, 1)) if alt else round(t, 1)


def bruecken(aktiv, ab, tag_iso):
    for d in PROTOKOLLE:
        for p in glob.glob(os.path.join(d, "bruecke_*.log")):
            m = BRUECKE.match(os.path.basename(p))
            t = _mtime(p)
            if not m or t is None or t < ab:
                continue
            erste = None
            try:
                with open(p, encoding="utf-8", errors="replace") as f:
                    for z in f:
                        if z.startswith(tag_iso):
                            try:
                                zt = dt.datetime.strptime(z[:19], "%Y-%m-%d %H:%M:%S").timestamp()
                            except ValueError:
                                continue
                            if zt >= ab:
                                erste = zt
                                break
            except OSError:
                continue
            if erste:
                _dazu(aktiv, m.group("host"), "bruecke", erste)


def laeufe(aktiv, ab):
    for d in LAEUFE:
        for p in glob.glob(os.path.join(d, "*.json")):
            t = _mtime(p)
            if t is None or t < ab:
                continue
            try:
                with open(p, encoding="utf-8") as f:
                    rechner = str(json.load(f).get("rechner", ""))
            except (OSError, ValueError, AttributeError):
                continue
            if NAME.match(rechner):
                _dazu(aktiv, rechner, "kaiscribe_befund", t)


def rakscribe_log(aktiv, ab, tag_iso):
    starts = []
    for p in RL:
        t = _mtime(p)
        if t is None or t < ab:
            continue
        try:
            with open(p, encoding="utf-8", errors="replace") as f:
                zeilen = [z for z in f if z.startswith("[" + tag_iso)]
        except OSError:
            continue
        for z in zeilen:
            mz = ZEIT_RL.match(z)
            if not mz:
                continue
            try:
                zt = dt.datetime.strptime(mz.group(1) + " " + mz.group(2), "%Y-%m-%d %H:%M:%S").timestamp()
            except ValueError:
                continue
            if zt < ab:
                continue
            ms = START_RL.search(z)
            if ms:
                starts.append({"host": ms.group("host").upper(), "benutzer": ms.group("benutzer"),
                               "version": ms.group("ver")[:20], "zeit": round(zt, 1),
                               "nachfolger": "Nachfolger" in z})
            mk = KENNUNG_RL.search(z)
            if mk and "[SM]" in z:
                _dazu(aktiv, mk.group("host"), "rakscribe_log", zt)
    starts.sort(key=lambda s: s["zeit"])
    return starts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ab", default="06:00")
    ap.add_argument("--tag", default=None)
    a = ap.parse_args()
    heute = dt.datetime.strptime(a.tag, "%Y%m%d").date() if a.tag else dt.date.today()
    hh, mm = (int(x) for x in a.ab.split(":"))
    ab = dt.datetime(heute.year, heute.month, heute.day, hh, mm).timestamp()
    tag_iso = heute.isoformat()
    jetzt = time.time()
    fehler = []
    aktiv = {}
    try:
        lz = lebenszeichen(WAECHTER, jetzt)
        an = anmeldungen(WAECHTER, ab)
    except OSError as e:
        lz, an = [], []
        fehler.append(f"waechter: {type(e).__name__}")
    for fn, args in ((bruecken, (aktiv, ab, tag_iso)), (laeufe, (aktiv, ab))):
        try:
            fn(*args)
        except Exception as e:  # nur lesen – ein Fehler einer Quelle darf den Check nicht verhindern
            fehler.append(f"{fn.__name__}: {type(e).__name__}")
    try:
        starts = rakscribe_log(aktiv, ab, tag_iso)
    except Exception as e:
        starts = []
        fehler.append(f"rakscribe_log: {type(e).__name__}")
    for x in an:
        _dazu(aktiv, x["host"], "anmeldung", x["zeit"])
    aus = {"format": 1, "jetzt": round(jetzt, 1), "tag": tag_iso, "ab": round(ab, 1),
           "x_da": os.path.isdir("X:\\KaiScribe"), "waechter_ordner_da": os.path.isdir(WAECHTER),
           "lebenszeichen": lz, "anmeldungen": an, "aktiv": aktiv, "starts": starts, "fehler": fehler}
    print("MORGENCHECK_JSON " + json.dumps(aus, ensure_ascii=False, separators=(",", ":")))


if __name__ == "__main__":
    main()
