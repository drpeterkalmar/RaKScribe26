"""kaiscribe-senf-befehl-varianten-n1 (Georg 18.12.2026), nur lesen: Welche gesprochenen Befehle (übernehmen/einfügen/
streiche/rückgängig/Seite/Senf/Vorschlag …) stehen im STT-Rohtext eines Kürzels (Standard rg) ab <JJJJMMTT> – und stehen sie
auch im übergebenen Text (eol)? Je Fundstelle ein Ausschnitt (±45 Zeichen, Nummern maskiert) als JSON-Zeile; am Mac gegen
nur_befund.befehl geprüft. Aufruf: x_lauf_mac.py tools/vm/_diag/befehl_stt_suche.py 20261204 rg"""
import json, re, sys

ab = sys.argv[1] if len(sys.argv) > 1 else "20261204"
kz = (sys.argv[2] if len(sys.argv) > 2 else "rg").lower()
DB = r"C:\RaK\kaiscribe_lernen\daten\lernen.db"
W = re.compile(r"(übernehm|uebernehm|übernimm|übernommen|einfüg|einsetz|streich|lösch|loesch|entfern|rückgängig|"
               r"rueckgaengig|seite\s+(?:links|rechts|wechseln|tauschen)|seitenwechsel|andere\s+seite|senf|vorschlag|"
               r"korrigier|ersetz|notiz|zur\s+korrektur|vidier|befund\s+fertig|\bfertig\b|neue\s+zeile|absatz|"
               r"satz\s+\w+\s+falsch|ist\s+falsch|unverändert\s+zur)", re.I)
import glob, os
n = f = 0
for pfad in sorted(glob.glob(r"X:\KaiScribe\Daten\laeufe\*.json")):
    if os.path.basename(pfad)[:8] < ab:
        continue
    try:
        d = json.load(open(pfad, encoding="utf-8"))
    except Exception:
        continue
    if str(d.get("benutzer") or "").lower() != kz:
        continue
    f += 1
    stt = d.get("stt_roh") or ""
    eol = d.get("ergebnis_vorschlag") or ""
    if not isinstance(eol, str):
        eol = json.dumps(eol, ensure_ascii=False)
    for x in W.finditer(stt):
        a = stt[max(0, x.start() - 45):x.end() + 45]
        a = re.sub(r"\d{5,}", "<N>", a)
        w = x.group(0)
        print("FUND " + json.dumps({"tag": os.path.basename(pfad)[:8], "v": d.get("kaiscribe"), "m": d.get("maske"),
                                    "w": w, "a": a, "erg": w.lower() in eol.lower()}, ensure_ascii=True))
        n += 1
print("FAELLE", f, "FUNDE", n)
