"""kaiscribe-punkt-satzende-n1 (16.12.2026), nur lesen: lernen.db (kaiscribe_lernen, VM) – Diktate eines Tages mit
wörtlichem „Punkt“/„Komma“/„Doppelpunkt“ … in STT, EOL (von KaiScribe übergeben) bzw. final (vidiert). Je Fund RH, Kürzel,
Feld, Lage (Zeilenende/Absatz/…), kurzer Ausschnitt (Nummern maskiert, Ausschnitt nur ±60 Zeichen).
Aufruf: x_lauf_mac.py tools/vm/_diag/punkt_lernen_diag.py <JJJJMMTT> [schema]"""
import re, sqlite3, sys

tag = sys.argv[1] if len(sys.argv) > 1 else "20261216"
modus = sys.argv[2] if len(sys.argv) > 2 else ""
DB = r"C:\RaK\kaiscribe_lernen\daten\lernen.db"
W = re.compile(r"(?<![\w-])(doppelpunkt|semikolon|strichpunkt|fragezeichen|ausrufezeichen|punkt|komma)(?![\w-])", re.I)


def m(s):
    s = re.sub(r"\d{4}(?:0[1-9]|1[0-2])\d\d(\d{3})\d*", lambda x: "RH" + str(int(x.group(1))), str(s))
    s = re.sub(r"\d{9,}", "<N>", s)
    return s.encode("ascii", "backslashreplace").decode()


def lage(t, e):
    nach = t[e:]
    n = nach.lstrip(" \t\u00a0")
    if not n.strip():
        return "Textende"
    if n[:1] in "\r\n":
        return "vor Absatz" if re.match(r"[ \t\u00a0]*\r?\n[ \t\u00a0]*\r?\n", nach) else "vor Zeilenumbruch"
    if n[:1] in ".,;:!?":
        return "vor Satzzeichen " + n[:1]
    if n[:1] in ")]":
        return "vor Klammer zu"
    if re.match(r"[-\u2013]\s", n):
        return "vor Gedankenstrich"
    if n[:1].isdigit():
        return "vor Zahl"
    if n[:1].isupper():
        return "vor Grossbuchstabe"
    return "mitten im Satz"


con = sqlite3.connect("file:" + DB + "?mode=ro", uri=True)
tabs = [r[0] for r in con.execute("select name from sqlite_master where type='table'")]
if modus == "schema":
    for t in tabs:
        print("TAB", t, [r[1] for r in con.execute(f"pragma table_info({t})")],
              con.execute(f"select count(*) from {t}").fetchone())
    sys.exit()
cols = {t: [r[1] for r in con.execute(f"pragma table_info({t})")] for t in tabs}
tab = next(t for t in tabs if {"stt", "eol", "final"} <= set(cols[t]))
c = cols[tab]
nrcol = next(x for x in ("nr", "diktat", "diktatnummer", "id") if x in c)
rows = con.execute(f"select * from {tab} where cast({nrcol} as text) like ?", (tag + "%",)).fetchall()
print("TABELLE", tab, "SPALTEN", c, "ZEILEN", len(rows))
for r in rows:
    d = dict(zip(c, r))
    kz = d.get("kuerzel") or d.get("benutzer") or d.get("arzt") or ""
    zeile = []
    for feld in ("stt", "eol", "final"):
        t = d.get(feld) or ""
        for x in W.finditer(t):
            zeile.append((feld, x.group(1), lage(t, x.end()), m(t[max(0, x.start() - 60):x.end() + 40])))
    print("DIKTAT", m(d[nrcol]), kz, "status", d.get("status"), "eol", len(d.get("eol") or ""), "final",
          len(d.get("final") or ""), "funde", len(zeile))
    for z in zeile:
        if z[0] != "stt":
            print("   ", z[0], z[1], "|", z[2], "|", repr(z[3]))
