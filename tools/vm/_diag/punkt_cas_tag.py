"""kaiscribe-punkt-satzende-n1 (16.12.2026), nur lesen: Befundtexte (CAS, nur SELECT über spiegel.py/casdb, READ ONLY +
ROLLBACK) aller kp/rg-Diktate eines Tages nach wörtlichem „Punkt“/„Komma“/„Doppelpunkt“ … durchsuchen. Ausgabe je Fund:
RH, Kürzel, Uhrzeit, Befundstand, Lage (Zeilenende/Absatz/…), Ausschnitt ±50 Zeichen (Namen über die Übungs-Maske, Nummern
maskiert). Testpatient nie. Aufruf: x_lauf_mac.py tools/vm/_diag/punkt_cas_tag.py <JJJJMMTT>"""
import re, sys

sys.path.insert(0, r"C:\RaK\kaiscribe_uebung\prog")
import spiegel as S  # noqa: E402
K = S.K

tag = sys.argv[1] if len(sys.argv) > 1 else "20261216"
SUCH = sys.argv[2] if len(sys.argv) > 2 else ""     # optional: Wort, dessen Umgebung je Text gezeigt wird (z. B. Trauma)
W = re.compile(r"(?<![\w-])(doppelpunkt|semikolon|strichpunkt|fragezeichen|ausrufezeichen|punkt|komma)(?![\w-])", re.I)


def m(s):
    s = re.sub(r"\d{4}(?:0[1-9]|1[0-2])\d\d(\d{3})\d*", lambda x: "RH" + str(int(x.group(1))), str(s))
    s = re.sub(r"\d{6,}", "<N>", s)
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


v = S.verbinden()
if not v:
    sys.exit(1)
casdb, e, frage = v
abs_, fehler = frage(S.liste_sql(casdb, tag))
besuche = [b for b in casdb._json_zeilen(abs_.get("liste"))
           if re.fullmatch(r"\d{11}", str(b.get("nr") or "")) and str(b.get("pid") or "").lstrip("0") != S.TESTPATIENT]
print("LISTE", len(besuche), "fehler", ",".join(fehler) or "-")
direkt = casdb.Direkt(e)
n_text = n_fund = 0
for b in besuche:
    ant = direkt.fragen(b["nr"], teile=("besuch", "brief"), frist_s=120)
    if not ant.ok or not (ant.daten or {}).get("gefunden"):
        print("FEHLT", m(b["nr"]), b.get("wer"))
        continue
    t = (ant.daten or {}).get("befundtext") or ""
    if not t.strip():
        continue
    n_text += 1
    st = casdb.befundstand({"obletter": b.get("ob"), "obgelesen": b.get("gel")})
    funde = [x for x in W.finditer(t)]
    print("TEXT", m(b["nr"]), b.get("wer"), b.get("rt"), "vidiert" if st.get("vidiert") else "offen", "zeichen", len(t),
          "| suchwort:", [repr(m(K.anzeige_maske(t[max(0, x.start() - 40):x.end() + 40], [], None)))
                          for x in re.finditer(SUCH, t, re.I)][:3] if SUCH else "")
    if not funde:
        continue
    n_fund += 1
    namen = []
    print("DIKTAT", m(b["nr"]), b.get("wer"), b.get("rt"), "vidiert" if st.get("vidiert") else "offen", "ob", b.get("ob"),
          "zeichen", len(t))
    for x in funde:
        aus = K.anzeige_maske(t[max(0, x.start() - 50):x.end() + 30], namen, None)
        print("   ", x.group(1), "|", lage(t, x.end()), "|", repr(m(aus)))
print("TEXTE", n_text, "MIT_FUND", n_fund)
