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
    for n in os.listdir(LAEUFE):
        p = os.path.join(LAEUFE, n)
        if os.path.getmtime(p) < seit or not n.endswith(".json"):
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
    for n in os.listdir(DIKTATE):
        m = re.match(r"^(\d{11})\.wav$", n, re.I)
        if m and os.path.getmtime(os.path.join(DIKTATE, n)) >= seit:
            w[time.strftime("%m-%d", time.localtime(os.path.getmtime(os.path.join(DIKTATE, n))))] += 1
except OSError as e:
    print("DIKTATE-FEHLER", type(e).__name__)
print("WAV", sorted(w.items()), "ORDNER", DIKTATE)
