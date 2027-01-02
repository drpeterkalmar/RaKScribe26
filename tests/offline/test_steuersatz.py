"""kaiscribe-nerven-diagnose-n3 (Georg Riegler 31.12.2026): Sätze an KaiScribe werden ausgeführt, nie geschrieben – und kein Befundsatz geht
dabei verloren. Schutzprobe über alle Soll-Fälle und über alle Normaltexte. Kein Modell. Aufruf: python3 tests/offline/test_steuersatz.py"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import befund_regeln as br  # noqa: E402
import nur_befund as nb  # noqa: E402
import steuersatz as z  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else str(detail)[:1500])
    fails += (not ok)


ANGABEN = {
    "Es betrifft die rechte Seite.": ("rechts", ""), "Das ist die linke Seite.": ("links", ""), "Das Ganze rechts.": ("rechts", ""),
    "Es betrifft den Plexus brachialis rechts.": ("rechts", "Plexus brachialis"), "Die Aufnahmen sind von der linken Schulter.": ("links", "Schulter"),
    "Es handelt sich um das rechte Knie.": ("rechts", "Knie"), "Untersucht wurde die linke Hand.": ("links", "Hand"), "Rechte Seite.": ("rechts", ""),
}
for s, soll in ANGABEN.items():
    check(f"Angabe: {s}", z.angabe(s) == soll, z.angabe(s))
BEFUNDE = [
    "Die Fraktur betrifft den Radius rechts.", "Es betrifft vor allem das mediale Kompartiment.", "Es betrifft das mediale Kompartiment rechts.",
    "Es handelt sich um eine Zyste rechts.", "Das ist eine Fraktur links.", "Es besteht eine Arthrose rechts.", "Rechts Gonarthrose.",
    "Das Osteosynthesematerial wurde entfernt.", "Zustand nach Materialentfernung rechts.", "Die Schraube ist zu entfernen.", "Knie rechts unauffällig.",
    "Es betrifft nicht die rechte Seite.", "Beide Seiten unauffällig.", "Im Ergebnis zeigt sich eine Besserung.", "Die Aufnahme zeigt eine Fraktur der rechten Hand.",
    "Die rechte Seite ist stärker betroffen.", "Es ist rechts mehr als links.", "Die linke Hüfte ist arthrotisch verändert.", "Es sind 3 Rippen rechts gebrochen.",
]
for s in BEFUNDE:
    check(f"Befundsatz bleibt: {s}", z.umschreiben([s], nb.befehl, False) == [s] and z.angabe(s) is None and not z.rest(s), (z.umschreiben([s], nb.befehl, False), z.angabe(s), z.rest(s)))
for s, soll in {
    "Die Kennmuskulatur bitte vollständig aus dem Befund streichen.": "Streiche Kennmuskulatur.",
    "Nimm den Weichteilsatz aus dem Befund heraus.": "Streiche Weichteilsatz.",
    "Ins Ergebnis kommt dann zusätzlich Chondrokalzinose.": "Ergebnis: Chondrokalzinose.",
}.items():
    aus = z.umschreiben([s], nb.befehl, False)
    check(f"Anweisung: {s}", aus == [soll], aus)
    check(f"Schluss-Gate meldet: {s}", bool(z.rest("## Befund\n" + s)))
check("Kinnmuskulatur nur beim Nerv", z.kennmuskel("Atrophie der Kinnmuskulatur.", True) == "Atrophie der Kennmuskulatur." and z.kennmuskel("Kinnmuskulatur.", False) == "Kinnmuskulatur.")

# Schutzprobe 1: jeder Satz aller Soll-Fälle, den die Regel anfasst, steht hier mit Grund – neue Treffer machen rot
ERLAUBT = {"Seite links.", "Den Gelenkerguss weglassen.", "Aortensklerose bitte streichen.", "Den Gelenkerguss bitte entfernen.",
           "Thorax entferne die teilweise kantenverbindenden Spondylophyten.",   # Streichbefehl mit Region davor: wird ausgeführt
           # kaiscribe-brust-regeln-0101-n1: Streich- und Ergänzbefehle zu einem Absatz der Brust, werden ausgeführt (test_brust_regeln)
           "Mammographie beidseits Screening die Sonographie bitte rauslöschen", "Die Sonographie bitte streichen.", "Die Sonographie bitte rauslöschen.", "Inspektion und Palpation bitte löschen",
           "unauffälliger Befund, korrigiere bei der Inspektion und Palpation positive Familienanamnese",
           "unauffälliger Befund Korrigiere bei der Inspektion und Palpation positive Familienanamnese"}   # RH9 ohne Satzzeichen (3.35.152)
faelle = json.loads((ROOT / "tests/regel_register/soll_faelle.json").read_text(encoding="utf-8"))["faelle"]
n, neu = 0, []
for f in faelle:
    if f["id"].startswith(("NC-", "ZD-", "NR-", "ND-MAMMO-SONO-WEG")):       # dort stehen Anweisungen mit Absicht
        continue
    for e in f.get("ereignisse") or []:
        t = e.get("text") or ""
        for a, b in br.saetze_mit_lage(t):
            s, n = t[a:b].strip(), n + 1
            if s not in ERLAUBT and (z.umschreiben([s], nb.befehl, False) != [s] or z.angabe(s) is not None):
                neu.append((f["id"], s))
check(f"Schutzprobe Diktate: {n} Sätze, kein Befundsatz verloren", n > 1500 and not neu, neu)

# Schutzprobe 2: kein Satz der Soll-Befunde und der Normaltexte klingt wie eine Anweisung
# (bewusst unsicherer Soll-Fall: der Satz bleibt stehen, daneben steht der Hinweis)
BEWUSST = {"Es betrifft das rechte Knie.", "Es betrifft links."}      # zweiter: ZD-DOCH, mit einem Klick bewusst übernommen
n, neu = 0, []
texte = [f.get("soll") or "" for f in faelle]


def _sammeln(o):
    if isinstance(o, str):
        texte.append(o)
    elif isinstance(o, dict):
        for x in o.values():
            _sammeln(x)
    elif isinstance(o, list):
        for x in o:
            _sammeln(x)


for p in ("templates.json", "source_code/templates.json"):
    if (ROOT / p).exists():
        _sammeln(json.loads((ROOT / p).read_text(encoding="utf-8")))
for t in dict.fromkeys(texte):
    n += len(re.findall(r"[.!?](?:\s|$)", t))
    neu += [x for x in z.rest(t) if x not in BEWUSST]
check(f"Schutzprobe fertige Texte: {n} Sätze, keiner gilt als Anweisung", n > 3000 and not neu, neu)
print("FEHLER", fails)
sys.exit(bool(fails))
