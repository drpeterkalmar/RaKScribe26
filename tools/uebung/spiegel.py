r"""KaiScribe-Übung: einen vergangenen Ordi-Tag spiegeln (kaiscribe-uebung-n1, 25.11.2026) – Automaten-VM, rakauto.

NUR LESEN: CAS ausschließlich per SELECT über casdb (sqlplus, READ ONLY, am Ende ROLLBACK), dazu die Senf-Ablage
(C:\RaK\opus_senf\senf\<nr>.json bzw. X:\RaKScribe\Daten\senf\) und die IB-Lab-Bausteine (X:\IBL-Vorbefunde\<AccNo>_<modul>.json;
seit kaiscribe-uebung-ordi-setting-n1 JSON statt .txt, Sätze rechnet geruest.py mit den aktuellen Regeln).
Keine Bilder, kein C-MOVE/C-STORE, kein Header, nichts an Befund-PCs. Testpatient 451898 nie.

Ergebnis (bleibt auf der VM): <basis>\daten\<JJJJMMTT>\anonym.json + haus.json – je Fall (nur vidierte/gedruckte
Befunde der Kürzel kp und rg):
  id (RH<Tageslisten-Nr.>), kuerzel, zeit, untersuchungen, leistungen, alter, geschlecht, ibl, senf, vorbefund, loesung
  anonym: kein Name, keine SVNR/Pat.-Nr./Diktatnummer, kein Geburtsdatum (nur Alter), keine Adresse; Vorbefund und
          Lösung maskiert (ki_maske wie KaiFormat, Vorbefund-Daten bleiben), Restprüfung – unsicher → Text ausgeblendet
  haus:   wie CAS (Name, Diktatnummer, Zuweiser) – nur für einen ausdrücklich eingeschalteten LAN-Zugang
Konsole: nur Zähler.

  py -3.12 -X utf8 spiegel.py --tag 20261123 [--basis C:\RaK\kaiscribe_uebung] [--max 80] [--erkunden]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
for _p in (r"C:\RaK\kaiscribe_lernen\prog\bruecke", r"C:\RaK\kaiscribe_lernen\prog", r"C:\RaKScribe-Py\ris-mods\bruecke"):
    if os.path.isdir(_p):
        sys.path.insert(0, _p)
import uebung_kern as K  # noqa: E402

TESTPATIENT = "451898"
SENF_ORDNER = [r"C:\RaK\opus_senf\senf", r"X:\RaKScribe\Daten\senf", r"X:\KaiScribe\Daten\senf"]
IBL_ORDNER = r"X:\IBL-Vorbefunde"
VERBOTEN_SQL = re.compile(r"\b(INSERT|UPDATE|DELETE|MERGE|CREATE|ALTER|DROP|TRUNCATE|GRANT|REVOKE|COMMIT|EXECUTE|EXEC|CALL|LOCK)\b",
                          re.I)
GESCHLECHT_SPALTEN = ("SEX", "GESCHLECHT", "SEXUS", "GENDER")
TEXT_MAX = 6000


def sql_sicher(sql):
    """Nur lesende Skripte: kein DML/DDL/COMMIT (PL/SQL-Blöcke gibt es hier nicht). Wirft ValueError."""
    ohne_text = re.sub(r"'[^']*'", "''", sql)
    m = VERBOTEN_SQL.search(ohne_text)
    if m:
        raise ValueError("SQL nicht lesend: " + m.group(1).upper())
    if "ROLLBACK" not in sql.upper() or "SET TRANSACTION READ ONLY" not in sql.upper():
        raise ValueError("SQL ohne READ ONLY/ROLLBACK")
    return sql


def liste_sql(casdb, tag):
    if not K.TAG_RE.match(tag):
        raise ValueError("tag")
    nr = "TO_CHAR(l.listdate,'YYYYMMDD') || LPAD(w.numberinlist,3,'0')"
    return sql_sicher(casdb._KOPF + casdb._abschnitt("liste", f"""
SELECT JSON_OBJECT('nr' VALUE {nr}, 'rh' VALUE TO_CHAR(w.numberinlist), 'pid' VALUE TO_CHAR(w.patientid),
  'wer' VALUE LOWER(TRIM(w.ddwer)), 'rt' VALUE TO_CHAR(w.recordtime,'HH24:MI'), 'ob' VALUE w.obletter,
  'gel' VALUE w.obgelesen RETURNING VARCHAR2(4000))
FROM sysadm.warterow w JOIN sysadm.wartelist l ON l.id = w.wartelistid
WHERE l.listdate >= TO_DATE('{tag}','YYYYMMDD') AND l.listdate < TO_DATE('{tag}','YYYYMMDD') + 1
  AND NVL(w.status,'?') <> '!' AND LOWER(TRIM(w.ddwer)) IN ({",".join("'" + k + "'" for k in K.KUERZEL)})
  AND EXISTS (SELECT 1 FROM sysadm.letters t WHERE t.id = w.warterowid)
ORDER BY w.numberinlist;""") + "SELECT '###ENDE###' FROM dual;\nROLLBACK;\nEXIT\n")


def spalten_sql(casdb):
    return sql_sicher(casdb._KOPF + casdb._abschnitt("spalten", """
SELECT column_name FROM all_tab_columns WHERE owner = 'SYSADM' AND table_name = 'PRIVADRESS'
  AND column_name IN ('SEX','GESCHLECHT','SEXUS','GENDER','BIRTHDATEDATE');""") + "SELECT '###ENDE###' FROM dual;\nROLLBACK;\nEXIT\n")


def patient_sql(casdb, pids, sex_spalte):
    ids = ",".join(str(int(p)) for p in pids if str(p).isdigit()) or "0"
    sex = f"'sex' VALUE a.{sex_spalte}, " if sex_spalte in GESCHLECHT_SPALTEN else ""
    return sql_sicher(casdb._KOPF + casdb._abschnitt("patient", f"""
SELECT JSON_OBJECT('pid' VALUE TO_CHAR(p.id), 'name' VALUE a.name, 'vorname' VALUE a.vorname, {sex}
  'geb' VALUE TO_CHAR(a.birthdatedate,'DD.MM.YYYY') RETURNING VARCHAR2(4000))
FROM sysadm.patients p LEFT JOIN sysadm.privadress a ON a.id = p.adressid
WHERE p.id IN ({ids});""") + "SELECT '###ENDE###' FROM dual;\nROLLBACK;\nEXIT\n")


def alter_am(geb, tag):
    try:
        g = dt.datetime.strptime(geb, "%d.%m.%Y").date()
        t = dt.datetime.strptime(tag, "%Y%m%d").date()
        return t.year - g.year - ((t.month, t.day) < (g.month, g.day))
    except (TypeError, ValueError):
        return None


def geschlecht(v):
    s = str(v or "").strip().upper()[:1]
    return {"M": "m", "W": "w", "F": "w", "1": "m", "2": "w"}.get(s, "")


def senf_text(d):
    """Ablage-Inhalt → Senf-Text wie KaiScribe (source_code/senf_anzeige.anzeige, hier nachgebaut: senf_anzeige zieht
    KaiScribes umzug.py, das auf der VM mit dem gleichnamigen Brücken-Modul kollidiert) oder None (läuft/kein Ergebnis)."""
    if not isinstance(d, dict) or str(d.get("status") or "").strip().lower() != "fertig":
        return None
    zeilen = [" ".join(str(z).split()) for z in d.get("zeilen") or [] if str(z).strip()]
    bef = str(d.get("befund") or "").strip().lower()
    if bef == "unauffaellig":
        text = "Vorschlag: unauffällig"           # senf-rahmen-ohne-wort-n1: wie senf_anzeige, nie „Senf“
    elif bef == "nicht_beurteilbar":
        text = "\n".join(["Vorschlag: nicht beurteilbar"] + zeilen)
    else:
        text = "\n".join(zeilen) if zeilen else ("Vorschlag: auffällig" if bef == "auffaellig" else "Vorschlag: kein Ergebnis")
    extra = []
    for e in d.get("eintraege") or []:
        if not isinstance(e, dict) or not str(e.get("id") or "").startswith("a_"):
            continue
        for z in e.get("zeilen") or []:
            z = " ".join(str(z).split())
            if z and z not in extra:
                extra.append(z)
        for a in e.get("abgleich") or []:
            if isinstance(a, dict) and str(a.get("art") or "").lower() == "zusatz":
                z = " ".join(str(a.get("text") or "").split())
                if z and z not in extra:
                    extra.append(z)
    extra = [z for z in extra if z not in text.split("\n")]
    if extra:
        text += "\n" + "\n".join(extra)
    return re.sub(r"senf(?!korn)", lambda m: "VORSCHLAG" if m.group(0).isupper() else (
        "Vorschlag" if m.group(0)[:1].isupper() else "vorschlag"), text, flags=re.I)[:2000]   # = senf_anzeige.ohne_senf_wort


def senf_lesen(nr):
    for o in SENF_ORDNER:
        p = os.path.join(o, nr + ".json")
        try:
            with open(p, encoding="utf-8-sig") as f:
                d = json.load(f)
        except (OSError, ValueError):
            continue
        return senf_text(d), d
    return None, None


_IBL_DATEI = re.compile(r"^(\d{12})_([a-z0-9]{2,20})\.json$", re.I)
IBL_NAMEN = {"frog": "FROG", "squirrel": "SQUIRREL", "hippo": "HIPPO", "koala": "KOALA", "lama": "LAMA", "panda": "PANDA",
             "rho": "Rho", "rbfracture": "RBfracture"}


def ibl_module(nr, listdir=os.listdir):
    """kaiscribe-uebung-ordi-setting-n1: Die Abholer-Ablage heißt <AccNo>_<modul>.json (AccNo = Diktatnummer + 1 Ziffer je
    Leistung; bis 08.12. suchte der Spiegel .txt → immer 0 Fälle mit IB Lab). Hier nur, WELCHE Module da sind (für die
    Fallkarte); die Sätze rechnet geruest.py mit den aktuellen Regeln und dem KaiScribe-Code."""
    try:
        namen = sorted(listdir(IBL_ORDNER))
    except OSError:
        return []
    out = []
    for n in namen:
        m = _IBL_DATEI.match(n)
        if m and m.group(1).startswith(nr):
            name = IBL_NAMEN.get(m.group(2).lower(), m.group(2).upper())
            if name not in out:
                out.append(name)
    return out


UEBUNG_MODULE = ("hippo", "lama", "frog", "squirrel")     # Becken/Hüfte, Ganzbein, Fuß, GWS (Georg 08.12.)


def tag_bewertung(tag, listdir=os.listdir):
    """Wie gut taugt ein Tag zum Üben? (kaiscribe-uebung-ordi-setting-n1) Zählt Diktatnummern des Tags mit IB-Lab-Baustein
    der eingeübten Module und mit Senf-Datei – nur Dateinamen, nichts geöffnet. → {ibl, senf, punkte = 2·ibl + senf}."""
    ibl, senf = set(), set()
    try:
        for n in listdir(IBL_ORDNER):
            m = _IBL_DATEI.match(n)
            if m and m.group(1).startswith(tag) and m.group(2).lower() in UEBUNG_MODULE:
                ibl.add(m.group(1)[:11])
    except OSError:
        pass
    for o in SENF_ORDNER:
        try:
            senf |= {n[:11] for n in listdir(o) if n.startswith(tag) and re.fullmatch(r"\d{11}\.json", n)}
        except OSError:
            continue
    return {"ibl": len(ibl), "senf": len(senf), "punkte": 2 * len(ibl) + len(senf)}


OHNE_ABLAGE_HINWEIS = "Vorschlag leer: für diesen Tag nicht mehr gespeichert (Senf-Ablage reicht nicht so weit zurück)"


class BrueckeFehlt(RuntimeError):
    """Brücken-Modul (leistungen.py + Katalog + Zuordnung) nicht da – dann wird NICHT gespiegelt."""


def leistungen_bruecke(db_leistungen, streng=True):
    """CAS-Leistungen der Datenbank → Format der Brücke (kurz, text, appc, modalitaet, seite, vorlage, ohne_vorlage, ziffer …)
    – genau das, was KaiScribe am Diktier-PC bekommt (ris-mods bruecke/leistungen.aus_datenbank + Katalog/Zuordnung).
    kaiscribe-knie-ganzbein-n1 (Georg 11.12.2026 „ES MUSS SO EINE UMGEBUNG WIE IN DER ORDINATION SEIN“): KEIN stiller
    Rückfall mehr auf eine Minimalform ohne Vorlage (die Übung hätte dann anders gerechnet als die Ordi) – ohne Brücke,
    Katalog oder Zuordnung wirft streng=True BrueckeFehlt. streng=False nur für Tests ohne Brücke."""
    try:
        import leistungen as LB  # noqa: PLC0415 – Brücke (C:\\RaK\\kaiscribe_lernen\\prog\\bruecke)
        kd = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(LB.__file__))), "katalog")
        kat = LB.katalog_laden([LB.KATALOG_LIVE, os.path.join(kd, LB.KATALOG_PAKET)])
        zu = LB.zuordnung_lesen(os.path.join(kd, LB.ZUORDNUNG))
        if not zu:
            raise BrueckeFehlt("Zuordnung leer")
        return [dict(x) for x in LB.aus_datenbank(db_leistungen or [], kat, zu)]
    except Exception as e:   # noqa: BLE001
        if streng:
            raise BrueckeFehlt(f"{type(e).__name__}: {e}"[:200]) from e
        return [{"kurz": l.get("kurz"), "text": l.get("text") or "", "appc": "", "modalitaet": l.get("modalitaet"),
                 "seite": None, "vorlage": None, "ohne_vorlage": False, "bekannt": bool(l.get("text")),
                 "ziffer": l.get("ziffer")} for l in db_leistungen or [] if l.get("untersuchung")]


DB_FELDER = ("kurz", "text", "modalitaet", "untersuchung", "ziffer", "accession", "mammo", "seq")


def db_roh(db_leistungen):
    """CAS-Rohdaten der Leistungen (nur Kürzel/Tarif-Text/Modalität/Ziffer – keine Patientendaten) für das Paritäts-Gate
    (paritaet.py rechnet daraus die Leistungen mit der Brücke von HEUTE neu und vergleicht mit roh.json)."""
    return [{k: l.get(k) for k in DB_FELDER if k in l} for l in db_leistungen or [] if isinstance(l, dict)]


VARA = re.compile(r"(?<!coxa )(?<!coxa-)(?<!tibia )(?<!tibia-)\bvara\b", re.I)   # Mammo-KI „Vara“, NICHT der Fachbegriff „Coxa vara“/„Tibia vara“ (n2-übung 17.12.2026: RH102 14.12. Ergebnis „Coxa vara links.“ fehlte in der Übung)


def ohne_vara(text):
    """Vara-Ergebnisse nie in der Übung (Brief: „Vara-Ergebnisse nie in Übung, Log oder Chat“)."""
    if not text:
        return text
    return "\n".join(z for z in str(text).split("\n") if not VARA.search(z)).strip("\n") or None


def untersuchungen(leistungen):
    out = []
    for l in leistungen or []:
        if l.get("untersuchung") and l.get("text"):
            t = " ".join(str(l["text"]).split())
            if t not in out:
                out.append(t)
    return out


def fall_bauen(b, ausk, pat, tag):
    """→ (haus, anonym, roh) für einen Besuch. ausk = casdb-Auskunft (besuch, leistungen, vorbefund, befundtext).
    roh (nur VM, nie ausgeliefert): Eingaben für geruest.py – Leistungen im Brücken-Format, Senf-Ablage, Nummer, Alter,
    Namen/Geburtsdatum nur für die Maske."""
    rh = int(b["rh"])
    fid = f"RH{rh}"
    namen = [x for x in (pat.get("name"), pat.get("vorname")) if x and len(str(x).strip()) >= 2]
    bes = ausk.get("besuch") or {}
    zw = str(bes.get("zuweiser") or "")
    zw_namen = [w for w in re.findall(r"[A-ZÄÖÜ][a-zäöüß\-]{2,}", zw) if w.lower() not in ("dr", "med", "univ", "prof")]
    alle_namen = namen + zw_namen
    geb = pat.get("geb") or None
    # kaiscribe-uebung-geruest-fehlt-n1: Fallkarte zeigt die Leistungen wie die Brücke (mit Vorlage/Seite) – gerechnet wird
    # weiter aus roh.json (Brücken-Format); anonym.json enthält keine Patientendaten der Leistungen
    bru = {str(x.get("kurz") or ""): x for x in leistungen_bruecke(ausk.get("leistungen"), streng=False)}
    leist = [{"kurz": l.get("kurz"), "text": l.get("text"), "modalitaet": l.get("modalitaet"),
              "vorlage": (bru.get(str(l.get("kurz") or "")) or {}).get("vorlage"),
              "seite": (bru.get(str(l.get("kurz") or "")) or {}).get("seite")}
             for l in ausk.get("leistungen") or [] if l.get("untersuchung")]
    vb = ausk.get("vorbefund") or None
    senf, senf_roh = senf_lesen(b["nr"])
    senf = ohne_vara(senf)
    ibl = [{"modul": m, "text": ""} for m in ibl_module(b["nr"])]
    loesung = (ausk.get("befundtext") or "")[:TEXT_MAX]
    gemeinsam = {"id": fid, "kuerzel": b["wer"], "zeit": b.get("rt"), "untersuchungen": untersuchungen(ausk.get("leistungen")),
                 "leistungen": leist, "alter": alter_am(geb, tag), "geschlecht": geschlecht(pat.get("sex"))}
    haus = dict(gemeinsam, nr=b["nr"], patient=" ".join(namen), zuweisung=zw, info=bes.get("info") or "",
                ibl=ibl, senf=senf, loesung=loesung,
                vorbefund=({"datum": vb.get("datum"), "kurz": vb.get("kurz"), "text": vb.get("text")} if vb else None))
    hinweise = []

    def anon(text, was):
        t = K.anzeige_maske(text, alle_namen, geb)
        if K.rest_unsicher(t, alle_namen, geb):
            hinweise.append(f"{was} ausgeblendet (Maske unsicher)")
            return ""
        return t
    anonym = dict(gemeinsam,
                  ibl=ibl,
                  senf=(anon(senf, "Senf") if senf else None),
                  loesung=anon(loesung, "Lösung"),
                  zuweisung=(anon(bes.get("info") or "", "Zuweisung")[:300] or None),
                  vorbefund=({"datum": vb.get("datum"), "kurz": vb.get("kurz"), "text": anon(vb.get("text"), "Vorbefund")}
                             if vb else None))
    anonym["hinweise"] = hinweise
    roh = {"id": fid, "nr": b["nr"], "kuerzel": b["wer"], "alter": gemeinsam["alter"], "namen": alle_namen, "geb": geb,
           "leistungen": leistungen_bruecke(ausk.get("leistungen")), "db_leistungen": db_roh(ausk.get("leistungen")),
           "senf": senf_roh}
    return haus, anonym, roh


def verbinden():
    """casdb + Einstellungen + frage(sql) – None ohne sqlplus/Anmeldung."""
    import casdb
    e = casdb.Einstellungen({})
    befehl = [casdb.sqlplus_finden(e.sqlplus)]
    anm = casdb.anmeldung_lesen(e.anmeldung)
    if not befehl[0] or not anm:
        print("SPIEGEL FEHLER kein sqlplus/keine Anmeldung")
        return None

    def frage(sql, frist=180):
        _c, aus = casdb.sqlplus_ausfuehren(befehl, e.ziel, anm[0], anm[1], sql_sicher(sql), frist_s=frist)
        _v, _f, abs_, fehler = casdb.abschnitte(aus)
        return abs_, fehler

    return casdb, e, frage


def final_besuche(casdb, frage, tag):
    """Vidierte/gedruckte Befunde der Kürzel kp/rg an einem Tag (ohne Testpatient) → (Liste, Geschlechts-Spalte)."""
    abs_, fehler = frage(spalten_sql(casdb))
    spalten = [str(z).strip().upper() for z in abs_.get("spalten") or [] if str(z).strip()]
    sex_spalte = next((s for s in GESCHLECHT_SPALTEN if s in spalten), None)
    print(f"SPIEGEL spalten geschlecht={sex_spalte or '-'} geb={'BIRTHDATEDATE' in spalten} fehler={','.join(fehler) or '-'}")
    abs_, fehler = frage(liste_sql(casdb, tag))
    besuche = [b for b in casdb._json_zeilen(abs_.get("liste"))
               if re.fullmatch(r"\d{11}", str(b.get("nr") or "")) and str(b.get("wer") or "") in K.KUERZEL
               and str(b.get("pid") or "").lstrip("0") != TESTPATIENT and str(b.get("rh") or "").isdigit()]
    final = [b for b in besuche if casdb.befundstand({"obletter": b.get("ob"), "obgelesen": b.get("gel")})["vidiert"]
             or str(b.get("ob") or "") == "B"]
    print(f"SPIEGEL liste={len(besuche)} final={len(final)} " +
          " ".join(f"{k}={sum(1 for b in final if b['wer'] == k)}" for k in K.KUERZEL) + f" fehler={','.join(fehler) or '-'}")
    return final, sex_spalte


def zaehlen(tag, verbindung=None):
    """Wie viele fertige kp/rg-Fälle hat der Tag? (nur SELECT, schreibt nichts) → {kürzel: n} oder None."""
    v = verbindung or verbinden()
    if not v:
        return None
    final, _s = final_besuche(v[0], v[2], tag)
    return {k: sum(1 for b in final if b["wer"] == k) for k in K.KUERZEL}


def tag_spiegeln(tag, basis, max_n=120, verbindung=None, geruest=True):
    """Einen Tag spiegeln → Zähler-dict (None bei Fehler). Schreibt nur <basis>\\daten\\<tag>\\."""
    v = verbindung or verbinden()
    if not v:
        return None
    casdb, e, frage = v
    final, sex_spalte = final_besuche(casdb, frage, tag)
    final = final[:max_n]
    if not final:               # ferien-viele-tage-n1: Tag ohne fertige kp/rg-Fälle (Feiertag) → kein leerer Übungstag
        print("SPIEGEL leer – nichts geschrieben")
        return {"ok": 0, "fehler": 0, "leer": True}
    # ferien-viele-tage-n1 (Brief: „Tage ohne Senf-Ablage trotzdem aufnehmen, Vorschlag dann einfach leer, als solcher
    # gekennzeichnet“): reicht die Senf-Ablage nicht bis zu diesem Tag zurück, trägt jeder Fall einen Hinweis
    ohne_ablage = tag_bewertung(tag)["senf"] == 0
    pats = {}
    pids = sorted({b["pid"] for b in final})
    for i in range(0, len(pids), 200):
        abs_, _f = frage(patient_sql(casdb, pids[i:i + 200], sex_spalte))
        for z in casdb._json_zeilen(abs_.get("patient")):
            pats[str(z.get("pid"))] = z
    direkt = casdb.Direkt(e)
    haus_l, anon_l, roh_l, z = [], [], [], {"ok": 0, "fehler": 0, "senf": 0, "ibl": 0, "vorbefund": 0, "loesung": 0, "ausgeblendet": 0}
    for b in final:
        ant = direkt.fragen(b["nr"], teile=("besuch", "leistungen", "vorbefund", "mammo", "brief"), frist_s=120)
        if not ant.ok or not (ant.daten or {}).get("gefunden"):
            z["fehler"] += 1
            continue
        h, an, r = fall_bauen(b, ant.daten, pats.get(str(b["pid"]), {}), tag)
        if ohne_ablage and not an.get("senf"):
            an["hinweise"] = list(an.get("hinweise") or []) + [OHNE_ABLAGE_HINWEIS]
        haus_l.append(h)
        anon_l.append(an)
        roh_l.append(r)
        z["ok"] += 1
        z["senf"] += bool(an.get("senf"))
        z["ibl"] += bool(an.get("ibl"))
        z["vorbefund"] += bool(an.get("vorbefund"))
        z["loesung"] += bool(an.get("loesung"))
        z["ausgeblendet"] += len([x for x in an.get("hinweise") or [] if x != OHNE_ABLAGE_HINWEIS])
    ziel = os.path.join(basis, "daten", tag)
    os.makedirs(ziel, exist_ok=True)
    stand = K.jetzt().isoformat(timespec="seconds")
    for name, faelle in (("roh", roh_l), ("haus", haus_l), ("anonym", anon_l)):
        d = {"tag": tag, "variante": name, "stand": stand, "version": K.VERSION, "faelle": faelle,
             "senf_fehlt": sum(1 for f in faelle if not f.get("senf")), "ohne_senf_ablage": ohne_ablage}
        tmp = os.path.join(ziel, name + ".tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False)
        os.replace(tmp, os.path.join(ziel, name + ".json"))
    print("SPIEGEL " + json.dumps(z) + " " + " ".join(f"{k}={sum(1 for f in anon_l if f['kuerzel'] == k)}" for k in K.KUERZEL))
    if geruest:                 # kaiscribe-uebung-ordi-setting-n1: Gerüst wie in der Ordi (eigener Prozess je Fassung)
        import geruest as G  # noqa: PLC0415
        z["geruest_fehler"] = G.alle(basis, [tag])
    return z


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--basis", default=r"C:\RaK\kaiscribe_uebung")
    ap.add_argument("--max", type=int, default=120)
    ap.add_argument("--erkunden", action="store_true", help="nur Spalten/Zähler, nichts schreiben")
    a = ap.parse_args()
    if not K.TAG_RE.match(a.tag):
        sys.exit("tag JJJJMMTT")
    if a.erkunden:
        sys.exit(0 if zaehlen(a.tag) is not None else 1)
    try:
        sys.exit(0 if tag_spiegeln(a.tag, a.basis, a.max) is not None else 1)
    except BrueckeFehlt as e:          # kaiscribe-knie-ganzbein-n1: ohne Brücken-Code kein Spiegel (nichts geschrieben)
        print(f"SPIEGEL FEHLER Brücke nicht verfügbar – nichts geschrieben ({e})")
        sys.exit(1)


if __name__ == "__main__":
    main()
