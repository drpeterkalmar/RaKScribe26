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
  Brücken-Stand   (kaiscribe-arzt-pc-selbstupdate-n1, 12.12.2026) Schlüssel „kaiscribe“: Version der Ablage
                  X:\\KaiScribe\\Py, je PC letzte RaK-Start-Zeile mit „kaiscribe=…“ (X:\\RaK-Start\\protokoll\\<PC>.txt,
                  RaK-Start ab 1.9) und letzte „[start] v…“-Version aus bruecke_<PC>.log – nur Version/Uhrzeit, nie Nummern.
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
PY_X = r"X:\KaiScribe\Py\diktat\ris-mods\bruecke\bruecke.py"
RAKSTART_PROT = r"X:\RaK-Start\protokoll"
VER_PY = re.compile(r'^VERSION = "([0-9A-Za-z._-]{1,20})"', re.M)
RAK_ZEILE = re.compile(r"^(?P<zeit>\d{4}-\d\d-\d\d \d\d:\d\d:\d\d) (?P<host>[A-Za-z0-9_-]{1,40}) \S+ RaK-Start "
                       r"(?P<rv>[0-9.]{1,8}) ")
RAK_KS = re.compile(r" kaiscribe=(?P<ks>.*?)(?: kaiscribe_einrichten=(?P<ke>.*?))? dauer_ms=")
START_BR = re.compile(r"^(?P<zeit>\d{4}-\d\d-\d\d \d\d:\d\d:\d\d) \[start\] v(?P<v>[0-9A-Za-z._-]{1,20}) ")
STAND_TAGE = 14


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


def _ts(text):
    try:
        return round(dt.datetime.strptime(text, "%Y-%m-%d %H:%M:%S").timestamp(), 1)
    except ValueError:
        return None


def _ende(p, n=256 * 1024):
    """letzte n Bytes einer Textdatei als Zeilen (Protokolle können groß sein)."""
    with open(p, "rb") as f:
        f.seek(0, os.SEEK_END)
        g = f.tell()
        f.seek(max(0, g - n))
        roh = f.read()
    zeilen = roh.decode("utf-8", errors="replace").splitlines()
    return zeilen[1:] if g > n else zeilen


def kaiscribe_stand(tag_iso, jetzt, py_x=PY_X, rak_prot=RAKSTART_PROT, protokolle=None):
    """{"x_version", "pcs": {PC: {rak_zeit, rak_version, ks, ke, cas_heute, bruecke_version, bruecke_zeit}}} –
    nur Versionen, Uhrzeiten und die kurzen Zustandswörter aus RaK-Start (keine Diktatnummern)."""
    aus = {"x_version": None, "pcs": {}}
    try:
        with open(py_x, encoding="utf-8", errors="replace") as f:
            m = VER_PY.search(f.read(64 * 1024))
        aus["x_version"] = m.group(1) if m else "?"
    except OSError:
        aus["x_version"] = None
    grenze = jetzt - STAND_TAGE * 86400
    for p in glob.glob(os.path.join(rak_prot, "*.txt")):
        t = _mtime(p)
        if t is None or t < grenze:
            continue
        for z in _ende(p, 128 * 1024):
            m = RAK_ZEILE.match(z)
            if not m or not NAME.match(m.group("host")):
                continue
            pc = aus["pcs"].setdefault(m.group("host").upper(), {})
            if z.startswith(tag_iso) and not pc.get("cas_heute"):
                pc["cas_heute"] = _ts(m.group("zeit"))
            k = RAK_KS.search(z)
            if k:
                pc.update({"rak_zeit": _ts(m.group("zeit")), "rak_version": m.group("rv"),
                           "ks": k.group("ks")[:160], "ke": (k.group("ke") or "")[:80]})
    for d in protokolle if protokolle is not None else PROTOKOLLE[:1]:
        for p in glob.glob(os.path.join(d, "bruecke_*.log")):
            m = BRUECKE.match(os.path.basename(p))
            t = _mtime(p)
            if not m or t is None or t < grenze:
                continue
            letzte = None
            for z in _ende(p):
                s = START_BR.match(z)
                if s:
                    letzte = s
            if letzte:
                pc = aus["pcs"].setdefault(m.group("host").upper(), {})
                pc.update({"bruecke_version": letzte.group("v"), "bruecke_zeit": _ts(letzte.group("zeit"))})
    return aus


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
    try:
        ks = kaiscribe_stand(tag_iso, jetzt)
    except Exception as e:  # stört den Wächter-Check nie
        ks = None
        fehler.append(f"kaiscribe_stand: {type(e).__name__}")
    aus = {"format": 1, "jetzt": round(jetzt, 1), "tag": tag_iso, "ab": round(ab, 1),
           "x_da": os.path.isdir("X:\\KaiScribe"), "waechter_ordner_da": os.path.isdir(WAECHTER),
           "lebenszeichen": lz, "anmeldungen": an, "aktiv": aktiv, "starts": starts, "fehler": fehler, "kaiscribe": ks}
    print("MORGENCHECK_JSON " + json.dumps(aus, ensure_ascii=False, separators=(",", ":")))


if __name__ == "__main__":
    main()
