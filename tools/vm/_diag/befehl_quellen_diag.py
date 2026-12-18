"""kaiscribe-senf-befehl-varianten-n1, nur lesen: Wo liegt Georgs (rg) STT-Rohtext? Zähler aus lernen.db + Schlüssel der
Lauf-Dateien (X:\\KaiScribe\\Daten\\laeufe) ab <JJJJMMTT>. Kein Befundtext."""
import collections, glob, json, os, sqlite3, sys
ab = sys.argv[1] if len(sys.argv) > 1 else "20261204"
con = sqlite3.connect(r"file:C:\RaK\kaiscribe_lernen\daten\lernen.db?mode=ro", uri=True)
z = collections.Counter()
for nr, b, q, stt in con.execute("select nr, benutzer, quelle, stt from faelle where cast(nr as text) >= ?", (ab,)):
    z[(str(b), str(q), bool(stt))] += 1
print("DB", sorted(z.items()))
for w in (r"X:\KaiScribe\Daten\laeufe", r"X:\RaKScribe\Daten\laeufe"):
    fs = [f for f in glob.glob(os.path.join(w, "**", "*"), recursive=True) if os.path.isfile(f)]
    print("ORDNER", w, len(fs))
    neu = sorted(fs, key=os.path.getmtime)[-3:]
    for f in neu:
        print("DATEI", os.path.relpath(f, w).replace("\\", "/")[:12], os.path.splitext(f)[1], os.path.getsize(f))
        try:
            d = json.load(open(f, encoding="utf-8"))
            print("KEYS", sorted(d.keys()) if isinstance(d, dict) else type(d).__name__)
            for k in ("nur_befund", "nb", "ereignisse"):
                if isinstance(d, dict) and k in d:
                    v = d[k]
                    print("SUB", k, sorted(v.keys()) if isinstance(v, dict) else (type(v).__name__, len(v)))
        except Exception as e:
            print("ERR", type(e).__name__)
