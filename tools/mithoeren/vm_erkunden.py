r"""kaiscribe-grundgeruest-bau-c §13 Schritt 0 (VM, rakauto, NUR LESEN): was liegt für den stillen Mitlauf da?
Nur Zähler/Struktur, kein Text: lernen.db (Tabellen, Spalten, Fälle je Befunder/Tag mit stt/final), Änderungen,
KaiScribe-WAVs in M:\Diktate je Tag, Lauf-Dateien je Befunder.
  python3 tools/vm/x_lauf_mac.py tools/mithoeren/vm_erkunden.py
"""
import collections
import json
import os
import re
import sqlite3
import time
import functools
print = functools.partial(print, flush=True)  # noqa: A001

DB = r"C:\RaK\kaiscribe_lernen\daten\lernen.db"
LAEUFE = r"X:\KaiScribe\Daten\laeufe"
DIKTATE = "M:\\Diktate" if os.path.isdir("M:\\Diktate") else r"\\casmed\speech$\Diktate"
seit = time.time() - 21 * 86400

db = sqlite3.connect("file:" + DB + "?mode=ro", uri=True)
for (t,) in db.execute("SELECT name FROM sqlite_master WHERE type='table'"):
    print("TABELLE", t, [r[1] for r in db.execute(f"PRAGMA table_info({t})")],
          db.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0])
z = collections.Counter()
for nr, ben, st, ez, stt, fin in db.execute("SELECT nr, benutzer, status, erst_zeit, stt, final FROM faelle"):
    if (ez or 0) < seit:
        continue
    z[(str(ben), str(st), time.strftime("%m-%d", time.localtime(ez or 0)), bool(stt), bool(fin))] += 1
for k, v in sorted(z.items()):
    print("FALL", k, v)
lauf = collections.Counter()
try:
    for e in os.scandir(LAEUFE):
        n, p = e.name, e.path
        if not n.endswith(".json") or e.stat().st_mtime < seit:
            continue
        try:
            j = json.load(open(p, encoding="utf-8-sig"))
        except Exception:
            continue
        lauf[(str(j.get("benutzer") or "?").lower(), time.strftime("%m-%d", time.localtime(os.path.getmtime(p))),
              tuple(sorted(k for k in j if k in ("stt_roh", "diktat", "kaiscribe", "ergebnis_vorschlag"))))] += 1
except OSError as e:
    print("LAEUFE-FEHLER", type(e).__name__)
for k, v in sorted(lauf.items()):
    print("LAUF", k, v)
w = collections.Counter()
try:
    t0 = time.time()
    for e in os.scandir(DIKTATE):  # scandir: mtime kommt beim Auflisten mit (SMB, viele Dateien)
        if time.time() - t0 > 120:
            print("WAV-ABBRUCH nach 120 s")
            break
        if re.match(r"^(\d{11})\.wav$", e.name, re.I):
            mt = e.stat().st_mtime
            if mt >= seit:
                w[time.strftime("%m-%d", time.localtime(mt))] += 1
except OSError as e:
    print("DIKTATE-FEHLER", type(e).__name__)
print("WAV", sorted(w.items()), "ORDNER", DIKTATE)
# Nachtrag Mitlauf (12.12. abends): Nacht-Läufe von kaiscribe_lernen, rg-Fälle mit EOL+final, Programm-Ordner
for row in db.execute("SELECT start, ende FROM naechte ORDER BY start DESC LIMIT 3"):
    print("NACHT", [time.strftime("%m-%d %H:%M", time.localtime(float(x))) if isinstance(x, (int, float)) else str(x)[:16]
                    for x in row])
print("RG_EOL_FINAL", db.execute("SELECT COUNT(*), SUM(LENGTH(eol)>0), SUM(LENGTH(stt)>0), MIN(nr) FROM faelle "
                                 "WHERE benutzer='rg' AND status='final' AND LENGTH(final)>0").fetchone()[:3])
for d in (r"C:\RaK\kaiscribe_lernen\prog\bruecke", r"C:\RaK\kaiscribe_uebung\prog", r"C:\RaK\kaiscribe_uebung",
          r"C:\RaK\chirp_fw\prog"):
    try:
        print("ORDNER", d, sorted(n for n in os.listdir(d) if n.endswith(".py"))[:40])
    except OSError as e:
        print("ORDNER", d, "fehlt", type(e).__name__)
