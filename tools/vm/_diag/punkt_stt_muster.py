"""kaiscribe-punkt-satzende-n1 (16.12.2026), nur lesen: Wie schreibt die Spracherkennung gesprochene Satzzeichen? Aus lernen.db
(STT-Rohtext aller Fälle ab <JJJJMMTT>) je Vorkommen von „Punkt“/„Komma“/… ein kurzer Ausschnitt (±35 Zeichen, Nummern
maskiert) als JSON-Zeile – am Mac gegen befund_regeln.stt_woerter geprüft. Aufruf: x_lauf_mac.py … punkt_stt_muster.py 20261201"""
import json, re, sqlite3, sys

ab = sys.argv[1] if len(sys.argv) > 1 else "20261201"
DB = r"C:\RaK\kaiscribe_lernen\daten\lernen.db"
W = re.compile(r"(?<![\w-])(doppelpunkt|semikolon|strichpunkt|fragezeichen|ausrufezeichen|punkt|komma)(?![\w-])", re.I)
con = sqlite3.connect("file:" + DB + "?mode=ro", uri=True)
n = 0
for nr, kz, stt, eol in con.execute("select nr, benutzer, stt, eol from faelle where cast(nr as text) >= ?", (ab,)):
    for x in W.finditer(stt or ""):
        a = stt[max(0, x.start() - 35):x.end() + 35]
        a = re.sub(r"\d{5,}", "<N>", a)
        print("MUSTER " + json.dumps({"tag": str(nr)[:8], "kz": kz, "a": a}, ensure_ascii=True))
        n += 1
print("ANZAHL", n)
