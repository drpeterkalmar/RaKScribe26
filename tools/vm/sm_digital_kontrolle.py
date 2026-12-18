# kaiscribe-sm-diktat-defekt-n1-kontrolle (18.12.2026): läuft auf der Automaten-VM als rakauto (x_lauf_mac.py).
# NUR LESEN: Roboter-Log (digitales Diktat seit 17.12. 11:23:25), CAS nur SELECT (READ ONLY + ROLLBACK), Diktat-Ordner nur
# Dateinamen. Ausgabe: nur Diktatnummern, Kürzel, Status/BF-Kürzel, Zeiten und Zähler – keine Patientendaten.
#   python3 tools/vm/x_lauf_mac.py tools/vm/sm_digital_kontrolle.py [--ab 2026-12-17T11:23:25]
import collections
import glob
import json
import os
import re
import sys

sys.path.insert(0, r"C:\KaiScribe\Py\ris-mods\ris-mods\bruecke")

AB = "2026-12-17T11:23:25"
for a in sys.argv[1:]:
    if a.startswith("--ab="):
        AB = a[5:]
AB_N = re.sub(r"\D", "", AB)                       # 20261217112325
LOGDIR = os.path.join(os.environ.get("LOCALAPPDATA") or r"C:\Users\rakauto\AppData\Local", "RaK-Befund")
if not os.path.isdir(LOGDIR):
    LOGDIR = r"C:\Users\rakauto\AppData\Local\RaK-Befund"
DIKTATE = r"\\casmed\speech$\diktate"
SCHALTER = r"X:\KaiScribe\Bruecke\diktat_digital_aus.txt"

ZEIT = re.compile(r"(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2}):(\d{2})")
RE_DIG = re.compile(r"\[roboter\] (\d{11}): digitales Diktat \(ConvertOnlineToDigital\) ok=(\w+)")
RE_NICHT = re.compile(r"\[roboter\] (\d{11}): digitales Diktat nicht gesetzt – (.*?); bleibt BF bo")
RE_KZ = re.compile(r"\[roboter\] (\d{11}): Kennzeichen „Diktat vorhanden“ ok=(\w+)")
RE_STAT = re.compile(r"\[roboter\] (\d{11}): nach „digital“ Status (\S+) statt (\S+)")
RE_SPERRE = re.compile(r"\[roboter\] (\d{11}): .*(Fall gesperrt|ABWEICHUNG nach „digital“)")

print("logdir", LOGDIR, "ab", AB)
dateien = sorted(glob.glob(os.path.join(LOGDIR, "db-dienst.log*")))
print("logdateien", [os.path.basename(f) for f in dateien])
zaehl = collections.Counter()
gruende = collections.Counter()
nrs_dig, nrs_kz, nrs_nicht = {}, {}, {}
stat_abw, sperren = [], []
beispiel_zeit = None
for f in dateien:
    try:
        zeilen = open(f, encoding="utf-8", errors="replace").read().splitlines()
    except OSError as e:
        print("nicht lesbar", os.path.basename(f), type(e).__name__)
        continue
    for z in zeilen:
        if "[roboter]" not in z:
            continue
        m = ZEIT.search(z[:40])
        if not m:
            zaehl["roboter_zeile_ohne_zeit"] += 1
            continue
        t = "".join(m.groups())
        if beispiel_zeit is None:
            beispiel_zeit = t
        if t < AB_N:
            continue
        wann = "%s-%s-%s %s:%s:%s" % m.groups()
        if (x := RE_DIG.search(z)):
            zaehl["digital_ok=" + x.group(2)] += 1
            nrs_dig[x.group(1)] = (wann, x.group(2))
        elif (x := RE_NICHT.search(z)):
            zaehl["nicht_digital"] += 1
            gruende[re.sub(r"\d", "#", x.group(2))[:80]] += 1
            nrs_nicht[x.group(1)] = (wann, x.group(2)[:80])
        elif (x := RE_KZ.search(z)):
            zaehl["kennzeichen_ok=" + x.group(2)] += 1
            nrs_kz[x.group(1)] = (wann, x.group(2))
        if (x := RE_STAT.search(z)):
            stat_abw.append((x.group(1), x.group(2), x.group(3)))
        if (x := RE_SPERRE.search(z)):
            sperren.append((x.group(1), wann, x.group(2)))
print("erste_zeit_im_log", beispiel_zeit)
print("ZAEHLER", json.dumps(zaehl, sort_keys=True))
print("GRUENDE_nicht_digital", json.dumps(gruende, ensure_ascii=False))
print("DIGITAL", json.dumps(nrs_dig))
print("NICHT_DIGITAL", json.dumps(nrs_nicht, ensure_ascii=False))
print("KENNZEICHEN", json.dumps(nrs_kz))
print("STATUS_ABWEICHUNG", stat_abw)
print("SPERREN_ABWEICHUNG", sperren)
print("notschalter_da", os.path.exists(SCHALTER))

alle = sorted(set(nrs_dig) | set(nrs_nicht) | set(nrs_kz))
if not alle:
    print("KEINE_FAELLE")
    sys.exit(0)

# Diktat-Ordner: nur Dateinamen (srd/srr/backup = Zeichen für „Ja“ geklickt)
try:
    namen = os.listdir(DIKTATE)
except OSError as e:
    namen = []
    print("diktate_nicht_lesbar", type(e).__name__)
try:
    bnamen = os.listdir(os.path.join(DIKTATE, "backup"))
except OSError:
    bnamen = []
for nr in alle:
    eig = sorted(n[11:] for n in namen if n.startswith(nr))
    bk = [n for n in bnamen if n.startswith(nr + "_")]
    print("DATEIEN", nr, eig, "backup", len(bk))

import casdb  # noqa: E402

an = casdb.anmeldung_lesen()
sp = casdb.sqlplus_finden()
print("anmeldung", bool(an), "sqlplus", bool(sp))
basis = "FROM sysadm.warterow w JOIN sysadm.wartelist l ON l.id = w.wartelistid"
sql = casdb._KOPF
for nr in alle:
    wo = casdb._wo(nr)
    sql += casdb._abschnitt("s" + nr.translate(str.maketrans("0123456789", "abcdefghij")), f"""
SELECT JSON_OBJECT('k' VALUE 'w', 'test' VALUE CASE WHEN w.patientid = 451898 THEN 'T' ELSE '-' END,
 'status' VALUE w.status, 'ssave' VALUE w.statussave, 'obl' VALUE w.obletter, 'obg' VALUE w.obgelesen,
 'dda' VALUE w.ddanamnese, 'ddwer' VALUE LOWER(w.ddwer), 'sdwer' VALUE LOWER(w.sdwer), 'wer' VALUE LOWER(w.wer),
 'briefe' VALUE (SELECT COUNT(*) FROM sysadm.letters t WHERE t.id = w.warterowid)) {basis} WHERE {wo};
SELECT JSON_OBJECT('k' VALUE 'a', 'v' VALUE TO_CHAR(r.version), 'wann' VALUE {casdb._t('r.wann')}, 'bf' VALUE r.bf,
 'st' VALUE r.status, 'wer' VALUE LOWER(r.wer))
FROM sysadm.warterow_archive r WHERE r.warterowid IN (SELECT w.warterowid {basis} WHERE {wo}) ORDER BY r.version;
""")
sql += "ROLLBACK;\nSELECT '###ENDE###' FROM dual;\nEXIT\n"
rc, out = casdb.sqlplus_ausfuehren([sp], casdb.ZIEL, an[0], an[1], sql, frist_s=170)
v, f, ab, fe = casdb.abschnitte(out)
print("sql rc", rc, "verbunden", v, "fertig", f, "fehler", fe)
for k, z in ab.items():
    print("== CAS", k[1:].translate(str.maketrans("abcdefghij", "0123456789")))
    for d in casdb._json_zeilen(z):
        print("  ", json.dumps(d, ensure_ascii=False))
