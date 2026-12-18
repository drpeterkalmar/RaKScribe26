# kaiscribe-sm-diktat-defekt-n1-kontrolle (18.12.2026): NUR SELECT (READ ONLY + ROLLBACK) auf der VM als rakauto.
# Briefe je Besuch (nur Kürzel/Zeiten, kein Text) für die genannten Nummern + Vergleich: Anteil Besuche mit 2+ Briefen
# (kp/rg, gedruckt, seit 01.12., ohne Testpatient) je DDANAMNESE. Keine Patientendaten.
#   python3 tools/vm/x_lauf_mac.py tools/vm/sm_digital_briefe.py 20261218023,20261218078
import json
import sys

sys.path.insert(0, r"C:\KaiScribe\Py\ris-mods\ris-mods\bruecke")
import casdb  # noqa: E402

nrs = [x for x in (sys.argv[1] if len(sys.argv) > 1 else "").split(",") if x.strip()]
an = casdb.anmeldung_lesen()
sp = casdb.sqlplus_finden()
basis = "FROM sysadm.warterow w JOIN sysadm.wartelist l ON l.id = w.wartelistid"
sql = casdb._KOPF
for nr in nrs:
    wo = casdb._wo(nr)
    sql += casdb._abschnitt("s" + nr.translate(str.maketrans("0123456789", "abcdefghij")), f"""
SELECT JSON_OBJECT('z' VALUE ROWIDTOCHAR(t.rowid), 'wer' VALUE LOWER(TRIM(t.wer)), 'a1' VALUE LOWER(TRIM(t.a1)), 'wann' VALUE {casdb._t('t.wann')},
 'gedruckt' VALUE {casdb._t('t.wanngedruckt')}, 'wererl' VALUE LOWER(TRIM(t.wererl)))
FROM sysadm.letters t WHERE t.id IN (SELECT w.warterowid {basis} WHERE {wo}) ORDER BY t.wann;
""")
sql += casdb._abschnitt("vergleich", f"""
SELECT JSON_OBJECT('dda' VALUE NVL(w.ddanamnese,'-'), 'briefe' VALUE x.n, 'besuche' VALUE COUNT(*))
FROM sysadm.warterow w JOIN sysadm.wartelist l ON l.id = w.wartelistid
JOIN (SELECT t.id, COUNT(*) n FROM sysadm.letters t GROUP BY t.id) x ON x.id = w.warterowid
WHERE l.listdate >= TO_DATE('20261201','YYYYMMDD') AND NVL(w.status,'?') <> '!' AND w.patientid <> 451898
  AND LOWER(w.ddwer) IN ('kp','rg') AND w.obletter = 'B'
GROUP BY NVL(w.ddanamnese,'-'), x.n ORDER BY NVL(w.ddanamnese,'-'), x.n;
""")
sql += "ROLLBACK;\nSELECT '###ENDE###' FROM dual;\nEXIT\n"
rc, out = casdb.sqlplus_ausfuehren([sp], casdb.ZIEL, an[0], an[1], sql, frist_s=170)
v, f, ab, fe = casdb.abschnitte(out)
print("sql rc", rc, "verbunden", v, "fertig", f, "fehler", fe)
for k, z in ab.items():
    print("==", k if k == "vergleich" else k[1:].translate(str.maketrans("abcdefghij", "0123456789")))
    for d in casdb._json_zeilen(z):
        print("  ", json.dumps(d, ensure_ascii=False))
