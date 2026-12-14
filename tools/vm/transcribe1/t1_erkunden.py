r"""transcribe1-mitlauf-n1: Erkundung auf der Automaten-VM (rakauto), NUR LESEN, nur Zähler (keine Nummern, keine Texte).

  py -3.12 t1_erkunden.py [--seit JJJJMMTT]
"""
import collections
import json
import os
import sqlite3
import sys
import time

DB = r"C:\RaK\kaiscribe_lernen\daten\lernen.db"
A = sys.argv[1:]
SEIT = A[A.index("--seit") + 1] if "--seit" in A else "20261207"


def diktate():
    for p in ("M:\\Diktate", r"\\casmed\speech$\Diktate"):
        try:
            if os.path.isdir(p):
                return p
        except OSError:
            pass
    return None


def main():
    z = {"py": sys.version.split()[0]}
    d = diktate()
    z["diktate"] = d
    db = sqlite3.connect("file:" + DB + "?mode=ro", uri=True)
    z["spalten"] = [r[1] for r in db.execute("PRAGMA table_info(faelle)")]
    n = db.execute("SELECT MAX(start), MAX(ende) FROM naechte").fetchone()
    z["letzte_nacht"] = [time.strftime("%d.%m. %H:%M", time.localtime(x)) if x else None for x in n]
    seit = time.mktime(time.strptime(SEIT, "%Y%m%d"))
    tage = collections.defaultdict(collections.Counter)
    for nr, ben, st, stt, fin, lf, ez in db.execute(
            "SELECT nr, benutzer, status, stt, final, laeufe, erst_zeit FROM faelle WHERE erst_zeit >= ?", (seit,)):
        t = time.strftime("%m-%d", time.localtime(ez))
        c = tage[t]
        c["faelle"] += 1
        c["st_" + str(st)] += 1
        c["ben_" + str(ben or "?")] += 1
        if (stt or "").strip():
            c["mit_stt"] += 1
        if (lf or 1) > 1:
            c["mehr_laeufe"] += 1
        if st == "final" and (stt or "").strip() and (fin or "").strip():
            c["paar"] += 1
            if d:
                w = os.path.join(d, nr + ".wav")
                j = os.path.join(d, nr + ".rakscribe.json")
                if os.path.exists(w):
                    c["paar_wav"] += 1
                    s = os.path.getsize(w)
                    sek = max(0, s - 44) / 32000.0
                    c["paar_wav_sek"] += int(sek)
                    if sek < 2.5:
                        c["paar_wav_kurz"] += 1
                if os.path.exists(j):
                    c["paar_json"] += 1
                    try:
                        m = json.load(open(j, encoding="utf-8-sig"))
                        if isinstance(m.get("kaiscribe"), dict):
                            c["paar_json_ks"] += 1
                            if (m["kaiscribe"].get("stt_roh") or "").strip():
                                c["paar_json_ks_stt"] += 1
                    except (OSError, ValueError):
                        c["paar_json_kaputt"] += 1
    z["tage"] = {t: dict(c) for t, c in sorted(tage.items())}
    if d:   # heutige/letzte WAVs im Ordner (nur Zähler)
        heute = collections.Counter()
        grenze = time.time() - 8 * 86400
        for e in os.scandir(d):
            if e.name.endswith(".wav") and e.name[:-4].isdigit():
                try:
                    st = e.stat()
                except OSError:
                    continue
                if st.st_mtime >= grenze:
                    t = time.strftime("%m-%d", time.localtime(st.st_mtime))
                    heute[t + "_wav"] += 1
                    if st.st_size < 44 + 32000 * 2:
                        heute[t + "_wav_unter2s"] += 1
            elif e.name.endswith(".rakscribe.json"):
                try:
                    if e.stat().st_mtime >= grenze:
                        heute[time.strftime("%m-%d", time.localtime(e.stat().st_mtime)) + "_json"] += 1
                except OSError:
                    pass
        z["ordner"] = dict(sorted(heute.items()))
    print("T1E " + json.dumps(z, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # noqa: BLE001
        print("T1E FEHLER", type(e).__name__, str(e)[:200])
