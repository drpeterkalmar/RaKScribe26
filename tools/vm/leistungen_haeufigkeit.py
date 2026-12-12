r"""leistungen_haeufigkeit.py 1.0 (untersuchungen-vorlagen-regeln-liste-n2, 12.12.2026) – NUR LESEN, Automaten-VM als rakauto.

Zählt je CAS-Leistungs-Kürzel, wie oft es in den letzten 12 Monaten bei einem aktiven Besuch vorkam (nur SELECT über casdb,
READ ONLY, am Ende ROLLBACK). Ausgabe: Zeilen "H<TAB>kürzel-hex<TAB>anzahl<TAB>besuche<TAB>vergütungstext-hex" – keine Patientendaten, nur Zähler.

  python3 tools/vm/x_lauf_mac.py tools/vm/leistungen_haeufigkeit.py [--tage 365]
"""
import os
import sys

PROG = r"C:\RaK\kaiscribe_lernen\prog"
for p in (PROG, os.path.join(PROG, "bruecke")):
    sys.path.insert(0, p)
import casdb  # noqa: E402

A = sys.argv[1:]
TAGE = int(A[A.index("--tage") + 1]) if "--tage" in A else 365
TAGE = max(1, min(TAGE, 800))

e = casdb.Einstellungen({})
befehl = [casdb.sqlplus_finden(e.sqlplus)]
anm = casdb.anmeldung_lesen(e.anmeldung)
if not befehl[0] or not anm:
    print("FEHLER kein sqlplus/keine Anmeldung")
    sys.exit(2)
sql = casdb._KOPF + casdb._abschnitt("haeufig", f"""
SELECT RAWTOHEX(UTL_RAW.CAST_TO_RAW(le.positionnumb)) || CHR(9) || COUNT(*) || CHR(9) || COUNT(DISTINCT w.warterowid) || CHR(9) ||
  NVL(RAWTOHEX(UTL_RAW.CAST_TO_RAW(SUBSTR((SELECT MAX(v.bezeichung) FROM sysadm.vergutung v WHERE v.positionnumb = le.positionnumb), 1, 120))), '-')
FROM sysadm.warterow w JOIN sysadm.wartelist l ON l.id = w.wartelistid
JOIN sysadm.behandlung b ON b.warterowid = w.warterowid AND b.art IN ('L','l') AND NVL(b.status,'?') <> '!'
JOIN sysadm.leistung le ON le.zuid = b.id
WHERE l.listdate >= TRUNC(SYSDATE) - {TAGE} AND l.listdate < TRUNC(SYSDATE) + 1 AND NVL(w.status,'?') <> '!'
GROUP BY le.positionnumb
ORDER BY COUNT(*) DESC;
""") + "SELECT '###ENDE###' FROM dual;\nROLLBACK;\nEXIT\n"
_c, aus = casdb.sqlplus_ausfuehren(befehl, e.ziel, anm[0], anm[1], sql, frist_s=600)
_v, fertig, a, fehler = casdb.abschnitte(aus)
if fehler or "haeufig" not in a:
    print("FEHLER", fehler or "kein Abschnitt")
    sys.exit(3)
n = 0
for z in a["haeufig"]:
    t = z.strip()
    if t.count("\t") == 3:      # Hex-Bytes, damit Umlaute (DB-Zeichensatz) nicht verloren gehen; Auswertung am Mac
        print("H\t" + t)
        n += 1
print("ZEILEN", n, "TAGE", TAGE)
