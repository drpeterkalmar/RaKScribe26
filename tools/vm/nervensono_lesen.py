r"""nervensono_lesen.py (kaiscribe-nervensono-n1, 17.12.2026) – Automaten-VM als rakauto, CAS NUR LESEN (SELECT, ROLLBACK).

Liest die fertigen Befunde 2026 (OBLETTER B oder OBGELESEN J, aktive Zeilen, ohne Testpatient) mit Nervensono-/Blockade-/
Botulinumtoxin-/Interventions-Leistung (usnerv, hnus, usnervkoch, usnervbl, usbot50, usbot100, usinter) und gibt je Befund
NUR maskierte Zeilen aus (Titel = „Aktuelle Untersuchung“, Befund, Ergebnis): Namen, Daten, Jahre, Nummern, Telefon,
Adressen wie wl_extrakt.py. Keine Diktatnummer, kein Datum (nur Monat), Kürzel der Leistungen, Befunder-Kürzel.
Zweck: Gutachter-Check (Ergebnissätze als Diktat durchspielen) und Zuordnung usbot50/usbot100/usinter.

  Mac: python3 tools/vm/x_lauf_mac.py tools/vm/nervensono_lesen.py --max 400      (nur ab 20:15 bzw. Fr ab 13:30)
Ausgabe: eine JSON-Zeile je Befund auf stdout (zwischen ###NS-ANFANG### und ###NS-ENDE###).
"""
import html
import json
import os
import re
import sys

PROG = r"C:\RaK\kaiscribe_lernen\prog"
for p in (PROG, os.path.join(PROG, "bruecke")):
    sys.path.insert(0, p)
import casdb  # noqa: E402

A = sys.argv[1:]
MAX = int(A[A.index("--max") + 1]) if "--max" in A else 400
KUERZEL = ("usnerv", "hnus", "usnervkoch", "usnervbl", "usbot50", "usbot100", "usinter")
TEST = "451898"


def _wortliste(pfad):
    try:
        return {z.strip().split()[0].lower() for z in open(pfad, encoding="utf-8", errors="replace") if z.strip()}
    except OSError:
        return set()


DE = _wortliste(r"C:\RaK\chirp_fw\prog\de_50k.txt")
try:
    NAMEN = {n.lower() for n in json.load(open(os.path.expandvars(r"%LOCALAPPDATA%\chirp_fw\namen_cache.json"),
                                               encoding="utf-8"))["namen"]}
except Exception:  # noqa: BLE001
    NAMEN = set()
MON = (r"(?:Jänner|Januar|Jan|Februar|Feber|Feb|März|Mär|April|Apr|Mai|Juni|Jun|Juli|Jul|August|Aug|September|Sept|Sep|"
       r"Oktober|Okt|November|Nov|Dezember|Dez)")
R_DATUM = [
    (re.compile(r"\b\d{1,2}\.\s?\d{1,2}\.\s?(?:\d{4}|\d{2})?(?!\d)"), "⟦Datum⟧"),
    (re.compile(r"\b\d{1,2}\.?\s*" + MON + r"\.?\s*(?:\d{4}|\d{2})?\b"), "⟦Datum⟧"),
    (re.compile(r"\b" + MON + r"\.?\s+(?:\d{4}|\d{2})\b"), "⟦Datum⟧"),
    (re.compile(r"\b\d{1,2}/(?:19|20)\d{2}\b"), "⟦Datum⟧"),
    (re.compile(r"\b(?:19|20)\d{2}-\d{2}-\d{2}\b"), "⟦Datum⟧"),
    (re.compile(r"\b\d{4}\s?\d{6}\b"), "⟦Nr⟧"),
    (re.compile(r"(?:\+43|\b0)\s?\d{2,4}[\s/\-]?\d{3,}[\s\-]?\d*"), "⟦Tel⟧"),
    (re.compile(r"\b\d{5,}\b"), "⟦Nr⟧"),
    (re.compile(r"\b(?:19|20)\d{2}\b"), "⟦Jahr⟧"),
    (re.compile(r"\b[A-ZÄÖÜ][\wäöüß\-]*(?:straße|strasse|gasse|weg|platz|allee|ring|kai|lände|zeile)\s*\d+\w?\b", re.I),
     "⟦Adresse⟧"),
    (re.compile(r"\b[1-9]\d{3}\s+[A-ZÄÖÜ][a-zäöüß]+"), "⟦PLZ-Ort⟧"),
    (re.compile(r"[\w.\-]+@[\w.\-]+"), "⟦Mail⟧"),
]
R_TITEL = re.compile(r"\b((?:Univ\.?-?\s?)?(?:Prof|Prim|Dr|DDr|OA|OÄ|Doz|Mag|MR|Med\.?-?Rat)\.?(?:\s+(?:med|univ|Dr|scient)\.?)*)"
                     r"\s+([A-ZÄÖÜ][\wäöüß'\-]+)(?:\s+([A-ZÄÖÜ][\wäöüß'\-]+))?")
R_ANREDE = re.compile(r"\b(Frau|Herr|Herrn|Koll(?:ege|egin|\.)|Pat(?:ient(?:in)?|\.)|Patientin|Kollegen)\s+([A-ZÄÖÜ][\wäöüß'\-]+)")
R_WORT = re.compile(r"[A-Za-zÄÖÜäöüß][A-Za-zÄÖÜäöüß'\-]+")


def maskieren(s, eigen):
    for r, ers in R_DATUM:
        s = r.sub(ers, s)
    s = R_TITEL.sub(lambda m: m.group(1) + " ⟦Name⟧", s)
    s = R_ANREDE.sub(lambda m: m.group(1) + " ⟦Name⟧" if m.group(2).lower() not in DE or m.group(2).lower() in eigen
                     else m.group(0), s)

    def wort(m):
        w = m.group(0)
        lw = w.lower().strip("'-")
        if lw in eigen:
            return "⟦Name⟧"
        if w[0].isupper() and len(lw) >= 3 and lw in NAMEN and lw not in DE:
            return "⟦Name⟧"
        return w
    return R_WORT.sub(wort, s)


E = casdb.Einstellungen({})
BEFEHL = [casdb.sqlplus_finden(E.sqlplus)]
ANM = casdb.anmeldung_lesen(E.anmeldung)


def sql(text, frist=300):
    _c, aus = casdb.sqlplus_ausfuehren(BEFEHL, E.ziel, ANM[0], ANM[1], text, frist_s=frist)
    return casdb.abschnitte(aus)


def liste():
    k = ",".join("'%s'" % x for x in KUERZEL)
    q = f"""
SELECT JSON_OBJECT('wrid' VALUE TO_CHAR(w.warterowid), 'pid' VALUE TO_CHAR(w.patientid),
  'dd' VALUE LOWER(TRIM(w.ddwer)), 'm' VALUE TO_CHAR(l.listdate,'YYYY-MM'),
  'codes' VALUE (SELECT LISTAGG(le.positionnumb, ',') WITHIN GROUP (ORDER BY le.positionnumb) FROM sysadm.behandlung b
       JOIN sysadm.leistung le ON le.zuid = b.id WHERE b.warterowid = w.warterowid AND b.art = 'L' AND NVL(b.status,'?') <> '!'),
  'pn' VALUE (SELECT MAX(a.name) FROM sysadm.patients p JOIN sysadm.privadress a ON a.id = p.adressid WHERE p.id = w.patientid),
  'pv' VALUE (SELECT MAX(a.vorname) FROM sysadm.patients p JOIN sysadm.privadress a ON a.id = p.adressid WHERE p.id = w.patientid),
  'wn' VALUE w.name, 'wv' VALUE w.vorname, 'zn' VALUE w.senderdname, 'zv' VALUE w.senderdvorname
  RETURNING VARCHAR2(4000))
FROM sysadm.warterow w JOIN sysadm.wartelist l ON l.id = w.wartelistid
WHERE l.listdate >= TO_DATE('20260101','YYYYMMDD') AND NVL(w.status,'?') <> '!' AND (w.obletter = 'B' OR w.obgelesen = 'J')
  AND EXISTS (SELECT 1 FROM sysadm.behandlung b JOIN sysadm.leistung le ON le.zuid = b.id
              WHERE b.warterowid = w.warterowid AND b.art = 'L' AND NVL(b.status,'?') <> '!'
                AND LOWER(TRIM(le.positionnumb)) IN ({k}))
  AND ROWNUM <= {int(MAX)};"""
    _v, _f, a, fehler = sql(casdb._KOPF + casdb._abschnitt("liste", q) + "SELECT '###ENDE###' FROM dual;\nROLLBACK;\nEXIT\n")
    bs = [b for b in casdb._json_zeilen(a.get("liste")) if re.fullmatch(r"\d+", str(b.get("wrid") or ""))]
    return [b for b in bs if str(b.get("pid")) != TEST], fehler


def _sektion(x, titel):
    i = x.find("<title>%s</title>" % titel)
    if i < 0:
        return None
    e = x.find("</section>", i)
    t = x[i:e if e > 0 else len(x)]
    t = re.sub(r"<br\s*/?>", "\n", t)
    t = re.sub(r"</paragraph>|</tr>|</item>", "\n", t)
    t = re.sub(r"<title>.*?</title>", "", t, flags=re.S)
    t = re.sub(r"<[^>]+>", "", t)
    return [html.unescape(z).strip() for z in t.split("\n") if z.strip()]


def lesen(teil):
    abc = "abcdefghijklmnopqrstuvwxyz"
    s = casdb._KOPF
    for k, b in enumerate(teil):
        s += casdb._abschnitt("c_" + abc[k], f"SELECT c.cdaletter FROM sysadm.cdaletter c WHERE c.warterowid = {int(b['wrid'])}"
                              f" AND c.versionnum = (SELECT MAX(c2.versionnum) FROM sysadm.cdaletter c2 WHERE "
                              f"c2.warterowid = c.warterowid) AND ROWNUM = 1;")
    s += "SELECT '###ENDE###' FROM dual;\nROLLBACK;\nEXIT\n"
    _v, _f, a, _fe = sql(s)
    out = {}
    for k, b in enumerate(teil):
        x = "".join(a.get("c_" + abc[k]) or [])
        out[b["wrid"]] = (_sektion(x, "Aktuelle Untersuchung") or [], _sektion(x, "Befund") or [],
                          _sektion(x, "Zusammenfassung / Ergebnis") or [])
    return out


def main():
    if not (BEFEHL[0] and ANM):
        print("FEHLER sqlplus/Anmeldung")
        sys.exit(1)
    bs, fehler = liste()
    print(f"LISTE {len(bs)} Befunde" + (f" (Fehler: {str(fehler)[:120]})" if fehler else ""), flush=True)
    print("###NS-ANFANG###")
    for i in range(0, len(bs), 20):
        teil = bs[i:i + 20]
        try:
            got = lesen(teil)
        except Exception as ex:  # noqa: BLE001
            print(f"STAPEL {i} FEHLER {type(ex).__name__}", flush=True)
            continue
        for b in teil:
            eigen = {x.lower() for x in R_WORT.findall(" ".join(str(b.get(k) or "") for k in ("pn", "pv", "wn", "wv", "zn", "zv")))
                     if len(x) >= 3}
            u, bef, erg = got.get(b["wrid"], ([], [], []))
            print(json.dumps({"m": b.get("m"), "dd": b.get("dd") or "", "codes": b.get("codes") or "",
                              "u": [maskieren(z, eigen) for z in u[:6]], "b": [maskieren(z, eigen) for z in bef],
                              "e": [maskieren(z, eigen) for z in erg]}, ensure_ascii=False), flush=True)
    print("###NS-ENDE###")


if __name__ == "__main__":
    main()
