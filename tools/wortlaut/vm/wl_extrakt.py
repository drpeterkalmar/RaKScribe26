r"""wl_extrakt.py (wortlaut-jahresauswertung-n1, 12.12.2026) – Automaten-VM als rakauto, CAS NUR LESEN (SELECT, READ ONLY,
ROLLBACK). Liest die fertigen Befunde (OBLETTER B oder OBGELESEN J, aktive Zeilen, ohne Testpatient) eines Zeitraums,
nimmt den Befundteil (ohne Kopf/Anschrift) mit Zeilenformat (fett/unterstrichen/Größe) und MASKIERT jede Zeile auf der VM:
Namen (Patient/Zuweiser des Besuchs, Titel+Name, CAS-Namensliste ohne Wörterbuch-Treffer), Daten, Jahre, Nummern ≥ 5
Ziffern, SVNR, Telefon, Adressen/PLZ-Ort. Ausgabe je Monat aus\JJJJMM.jsonl – nur maskierte Zeilen, Kürzel, L-Codes,
Kurz-ID (Hash der warterowid, keine Diktatnummer, kein Datum außer Monat).

  py -3.12 -X utf8 wl_extrakt.py --von 20251212 --bis 20261212 [--aus DIR] [--max N] [--pause 0.5]
"""
import hashlib
import html
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
PROG = r"C:\RaK\kaiscribe_lernen\prog"
for p in (PROG, os.path.join(PROG, "bruecke"), HIER):
    sys.path.insert(0, p)
import casdb  # noqa: E402
import rho_titel_kontrolle as rtk  # noqa: E402  (markieren, zeilen_mit_format)

A = sys.argv[1:]


def arg(n, d=None):
    return A[A.index(n) + 1] if n in A else d


VON, BIS = arg("--von"), arg("--bis")
AUS = arg("--aus", os.path.join(HIER, "aus"))
MAX = int(arg("--max", "0"))
PAUSE = float(arg("--pause", "0.5"))
STAND = arg("--stand", "stand.json")
TEST = "451898"
STAPEL = 25
STOPP = os.path.join(HIER, "stopp.txt")
os.makedirs(AUS, exist_ok=True)

# ── Masken ──────────────────────────────────────────────────────────────────────────────────────────────────────────
def _wortliste(pfad):
    try:
        return {z.strip().split()[0].lower() for z in open(pfad, encoding="utf-8", errors="replace") if z.strip()}
    except OSError:
        return set()


DE = _wortliste(r"C:\RaK\chirp_fw\prog\de_50k.txt") | _wortliste(os.path.join(HIER, "erlaubt.txt"))
try:
    NAMEN = {n.lower() for n in json.load(open(os.path.expandvars(r"%LOCALAPPDATA%\chirp_fw\namen_cache.json"),
                                               encoding="utf-8"))["namen"]}
except Exception:  # noqa: BLE001
    NAMEN = set()

MON = r"(?:Jänner|Januar|Jan|Februar|Feber|Feb|März|Mär|April|Apr|Mai|Juni|Jun|Juli|Jul|August|Aug|September|Sept|Sep|Oktober|Okt|November|Nov|Dezember|Dez)"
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
    (re.compile(r"\b[A-ZÄÖÜ][\wäöüß\-]*(?:straße|strasse|gasse|weg|platz|allee|ring|kai|lände|zeile)\s*\d+\w?\b", re.I), "⟦Adresse⟧"),
    (re.compile(r"\b[1-9]\d{3}\s+[A-ZÄÖÜ][a-zäöüß]+(?:\s(?:an der|am|im|bei)\s[A-ZÄÖÜ][a-zäöüß]+)?"), "⟦PLZ-Ort⟧"),
    (re.compile(r"[\w.\-]+@[\w.\-]+"), "⟦Mail⟧"),
]
R_TITEL = re.compile(r"\b((?:Univ\.?-?\s?)?(?:Prof|Prim|Dr|DDr|OA|OÄ|Doz|Mag|MR|Med\.?-?Rat)\.?(?:\s+(?:med|univ|Dr|scient)\.?)*)"
                     r"\s+([A-ZÄÖÜ][\wäöüß'\-]+)(?:\s+([A-ZÄÖÜ][\wäöüß'\-]+))?")
R_ANREDE = re.compile(r"\b(Frau|Herr|Herrn|Koll(?:ege|egin|\.)|Pat(?:ient(?:in)?|\.)|Patientin|Kollegen)\s+([A-ZÄÖÜ][\wäöüß'\-]+)")
R_WORT = re.compile(r"[A-Za-zÄÖÜäöüß][A-Za-zÄÖÜäöüß'\-]+")


def besuchs_namen(b):
    t = " ".join(str(b.get(k) or "") for k in ("pn", "pv", "wn", "wv", "zn", "zv"))
    return {x.lower() for x in R_WORT.findall(t) if len(x) >= 3 and x.lower() not in {"dr", "med", "univ", "prof", "mag"}}


def maskieren(s, eigen):
    for r, ers in R_DATUM:
        s = r.sub(ers, s)

    def titel(m):
        n2 = m.group(3)
        if n2 and n2.lower() in DE and n2.lower() not in NAMEN:
            return m.group(1) + " ⟦Name⟧ " + n2
        return m.group(1) + " ⟦Name⟧"
    s = R_TITEL.sub(titel, s)
    s = R_ANREDE.sub(lambda m: m.group(1) + " ⟦Name⟧" if m.group(2).lower() not in DE or m.group(2).lower() in eigen
                     else m.group(0), s)

    def wort(m):
        w = m.group(0)
        lw = w.lower().strip("'-")
        if lw in eigen:
            return "⟦Name⟧"
        if w[0].isupper() and len(lw) >= 3 and lw in NAMEN and lw not in DE:
            teile = [t for t in lw.split("-") if t]
            if not all(t in DE for t in teile):
                return "⟦Name⟧"
        return w
    return R_WORT.sub(wort, s)


# ── DB ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
E = casdb.Einstellungen({})
BEFEHL = [casdb.sqlplus_finden(E.sqlplus)]
ANM = casdb.anmeldung_lesen(E.anmeldung)


def sql(text, frist=240):
    _c, aus = casdb.sqlplus_ausfuehren(BEFEHL, E.ziel, ANM[0], ANM[1], text, frist_s=frist)
    return casdb.abschnitte(aus)


def liste(von, bis):
    q = f"""
SELECT JSON_OBJECT('wrid' VALUE TO_CHAR(w.warterowid), 'pid' VALUE TO_CHAR(w.patientid),
  'dd' VALUE LOWER(TRIM(w.ddwer)), 'sd' VALUE LOWER(TRIM(w.sdwer)), 'obl' VALUE w.obletter, 'obg' VALUE w.obgelesen,
  'm' VALUE TO_CHAR(l.listdate,'YYYY-MM'),
  'codes' VALUE (SELECT LISTAGG(le.positionnumb, ',') WITHIN GROUP (ORDER BY le.positionnumb) FROM sysadm.behandlung b
       JOIN sysadm.leistung le ON le.zuid = b.id WHERE b.warterowid = w.warterowid AND b.art = 'L' AND NVL(b.status,'?') <> '!'),
  'mammo' VALUE (SELECT COUNT(*) FROM sysadm.mammodouble md WHERE md.warterowid = w.warterowid),
  'pn' VALUE (SELECT MAX(a.name) FROM sysadm.patients p JOIN sysadm.privadress a ON a.id = p.adressid WHERE p.id = w.patientid),
  'pv' VALUE (SELECT MAX(a.vorname) FROM sysadm.patients p JOIN sysadm.privadress a ON a.id = p.adressid WHERE p.id = w.patientid),
  'wn' VALUE w.name, 'wv' VALUE w.vorname, 'zn' VALUE w.senderdname, 'zv' VALUE w.senderdvorname
  RETURNING VARCHAR2(4000))
FROM sysadm.warterow w JOIN sysadm.wartelist l ON l.id = w.wartelistid
WHERE l.listdate >= TO_DATE('{von}','YYYYMMDD') AND l.listdate < TO_DATE('{bis}','YYYYMMDD')
  AND NVL(w.status,'?') <> '!' AND (w.obletter = 'B' OR w.obgelesen = 'J')
  AND EXISTS (SELECT 1 FROM sysadm.letters t WHERE t.id = w.warterowid);"""
    _v, _f, a, fehler = sql(casdb._KOPF + casdb._abschnitt("liste", q) + "SELECT '###ENDE###' FROM dual;\nROLLBACK;\nEXIT\n", 600)
    bs = [b for b in casdb._json_zeilen(a.get("liste")) if re.fullmatch(r"\d+", str(b.get("wrid") or ""))]
    return [b for b in bs if str(b.get("pid")) != TEST], fehler


def monate(von, bis):
    y, m = int(von[:4]), int(von[4:6])
    out = []
    while True:
        a = f"{y:04d}{m:02d}01"
        ny, nm = (y + 1, 1) if m == 12 else (y, m + 1)
        e = f"{ny:04d}{nm:02d}01"
        out.append((max(a, von), min(e, bis), f"{y:04d}{m:02d}"))
        if e >= bis:
            return out
        y, m = ny, nm


def zeilen(roh):
    mk = casdb._klartext(rtk.markieren(roh))
    a_, e_ = mk.find("<bf0>"), mk.find("</bf0>")
    if a_ >= 0 and e_ > a_:
        mk = mk[a_ + 5:e_]
    mk = casdb._TAG.sub("", mk)
    return [z for z, _f, _u, _p in rtk.zeilen_mit_format(mk)]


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


def cda_zeilen(zeilen_sqlplus):
    x = "".join(zeilen_sqlplus or [])
    bef = _sektion(x, "Befund")
    erg = _sektion(x, "Zusammenfassung / Ergebnis")
    if bef and erg:
        bef = bef + ["Ergebnis:"] + erg
    return bef, (_sektion(x, "Aktuelle Untersuchung") or [])[:6]


def lesen(teil):
    """Stapel → {wrid: (zeilen, untersuchung, quelle)}; CDA (neueste Version), sonst RTF-Brief."""
    abc = "abcdefghijklmnopqrstuvwxyz"
    s = casdb._KOPF
    for k, b in enumerate(teil):
        s += casdb._abschnitt("c_" + abc[k], f"SELECT c.cdaletter FROM sysadm.cdaletter c WHERE c.warterowid = {int(b['wrid'])}"
                              f" AND c.versionnum = (SELECT MAX(c2.versionnum) FROM sysadm.cdaletter c2 WHERE c2.warterowid = c.warterowid) AND ROWNUM = 1;")
    s += "SELECT '###ENDE###' FROM dual;\nROLLBACK;\nEXIT\n"
    _v, _f, a, _fe = sql(s, 300)
    out, fehlt = {}, []
    for k, b in enumerate(teil):
        z, u = cda_zeilen(a.get("c_" + abc[k]))
        if z:
            out[b["wrid"]] = (z, u, "cda")
        else:
            fehlt.append(b)
    if fehlt:
        s = casdb._KOPF
        for k, b in enumerate(fehlt):
            s += casdb._abschnitt("b_" + abc[k], f"SELECT t.letter FROM sysadm.letters t WHERE t.id = {int(b['wrid'])} AND ROWNUM = 1;")
        s += "SELECT '###ENDE###' FROM dual;\nROLLBACK;\nEXIT\n"
        _v, _f, a, _fe = sql(s, 300)
        for k, b in enumerate(fehlt):
            roh = casdb._brief_roh(a["b_" + abc[k]]) if "b_" + abc[k] in a else ""
            if roh:
                try:
                    out[b["wrid"]] = (zeilen(roh), [], "rtf")
                except Exception:  # noqa: BLE001
                    pass
    return out


def main():
    if not (BEFEHL[0] and ANM and VON and BIS):
        print("FEHLER sqlplus/Anmeldung/Argumente")
        sys.exit(1)
    stand = {"start": time.strftime("%H:%M:%S"), "monate": {}}
    gesamt = 0
    for von, bis, mon in monate(VON, BIS):
        ziel = os.path.join(AUS, mon + ".jsonl")
        if os.path.exists(ziel + ".fertig"):
            stand["monate"][mon] = "schon"
            continue
        bs, fehler = liste(von, bis)
        if MAX:
            bs = bs[:MAX]
        n_ok = n_gross = n_leer = n_fehl = 0
        with open(ziel, "w", encoding="utf-8") as f:
            for i in range(0, len(bs), STAPEL):
                teil = bs[i:i + STAPEL]
                if os.path.exists(STOPP):
                    print("STOPP", flush=True)
                    return
                try:
                    got = lesen(teil)
                except Exception as ex:  # noqa: BLE001
                    n_fehl += len(teil)
                    print(f"STAPEL {mon} {i} FEHLER {type(ex).__name__}", flush=True)
                    continue
                for b in teil:
                    if b["wrid"] not in got:
                        n_leer += 1
                        continue
                    zz, unt, quelle = got[b["wrid"]]
                    n_gross += quelle == "rtf"
                    eigen = besuchs_namen(b)
                    rec = {"id": hashlib.sha1(("wl" + b["wrid"]).encode()).hexdigest()[:10], "m": b.get("m"),
                           "dd": b.get("dd") or "", "sd": b.get("sd") or "", "obg": b.get("obg") or "",
                           "codes": b.get("codes") or "", "mammo": int(b.get("mammo") or 0), "q": quelle,
                           "u": [maskieren(z, eigen) for z in unt], "z": [maskieren(z, eigen) for z in zz]}
                    f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    n_ok += 1
                time.sleep(PAUSE)
                stand["laeuft"] = f"{mon} {i + len(teil)}/{len(bs)}"
                json.dump(stand, open(os.path.join(AUS, STAND), "w"))
        stand["monate"][mon] = {"liste": len(bs), "ok": n_ok, "leer": n_leer, "rtf": n_gross, "fehler": n_fehl,
                                "listfehler": len(fehler)}
        gesamt += n_ok
        if not MAX:
            open(ziel + ".fertig", "w").write("1")
        json.dump(stand, open(os.path.join(AUS, STAND), "w"))
        print(f"MONAT {mon} {stand['monate'][mon]}", flush=True)
    stand["ende"] = time.strftime("%H:%M:%S")
    stand.pop("laeuft", None)
    json.dump(stand, open(os.path.join(AUS, STAND), "w"))
    print(f"FERTIG {gesamt}")


if __name__ == "__main__":
    main()
