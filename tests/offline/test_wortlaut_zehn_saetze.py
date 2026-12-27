#!/usr/bin/env python3
"""Georgs bestätigte Sätze kommen wörtlich heraus (kaiscribe-wortlaut-zehn-saetze-n1, Georg Riegler 27.12.2026 08:02/08:07).

1. Alle Einträge aus georg_wortlaute.json: Beschreibung, Ergebnis und eigene Normalsätze stehen im Befund – mit und ohne Schlusspunkt.
2. hausbefund(): Grenzen (10/11 mm, cm, 0,9 mm, diktierter Grad, andere Untersuchung).
3. Ganzes Diktat: „Die Milz o. B. Das Pancreas …“ sind zwei Sätze; „Unauffällig.“ nur ohne andere Diagnose."""
import json
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(REPO, "tools", "uebung"), os.path.join(REPO, "source_code")]
import befund_kette as BK        # noqa: E402
import ganzes_diktat as gd       # noqa: E402
import satz_bibliothek as sb     # noqa: E402
import soll_faelle as SF         # noqa: E402

fehler = 0


def ok(b, was, mehr=""):
    global fehler
    print(("✅ " if b else "❌ ") + was + ("" if b else f"\n     {mehr}"))
    fehler += not b


f = BK.fassung(os.path.join(REPO, "source_code"))
EINTR = json.load(open(os.path.join(REPO, "georg_wortlaute.json"), encoding="utf-8"))["eintraege"]


def saetze(t):
    return [x for x in re.split(r"(?<=\.)\s+(?=[A-ZÄÖÜ])", t or "") if x]


def kette(e, d, k="rg"):
    return SF.exe_ist(f, {"id": "x", "leistungen": [e["leistung"]], "ereignisse": [{"art": "diktat", "text": d}], "art": "nurbefund", "kuerzel": k})["text"]


ok(len(EINTR) == 20 and all(e["aktiv"] for e in EINTR), "alle 20 bestätigten Zeilen aktiv")
for e in EINTR:
    d = e["diktat"].strip().rstrip(".")
    for dd in ((d, d + ".") if e.get("berichtigt") else (e["diktat"],)):      # die übrigen spielen die bestätigte Antwort ab
        b, _, x = kette(e, dd).partition("## Ergebnis")
        # Coxarthrose mäßig: „multiplen“ → „mäßigen“ (Georg 27.12.2026 „1: mäßig“)
        soll = saetze(e["beschreibung"].replace("multiplen Osteophyten", "mäßigen Osteophyten"))
        fehlt = [s for s in soll + [y["neu"] for y in (e.get("regel") or {}).get("saetze", []) if y["teil"] == "N"] if s not in b]
        fehlt += ["Ergebnis: " + s for s in saetze(e["ergebnis"]) if s not in x]
        ok(not fehlt, f"„{dd}“", fehlt)

BEC, HAL, ABD, FUS = "Beckenübersicht stehend", "Farbcodierte Duplex-Sonographie der Halsgefäße", "Sonographie des Abdomens", "Fuß rechts in 2 Ebenen"
for s, zusatz in (("nach rechts um 6 mm", 1), ("nach links um 10 mm", 1), ("um 0,8 cm nach links", 1), ("nach rechts um 11 mm", 0), ("nach rechts um 10,5 mm", 0),
                  ("nach rechts um 1,2 cm", 0), ("nach rechts", 0), ("nach rechts um 6 mm mit Skoliose", 0)):
    h = sb.hausbefund(f"Beckenschiefstand {s}.", BEC)
    ok(bool(h) == bool(zusatz) and (not h or h["ergebnis"].startswith("Geringgradiger, nicht signifikanter Beckenschiefstand ")), f"Beckenschiefstand {s}: Zusatz {bool(zusatz)}", h)
ok(sb.hausbefund("Mäßiggradiger Beckenschiefstand nach rechts um 6 mm.", BEC) is None, "diktierter Grad geht vor")
for w, normal in (("0,6 mm", 1), ("0,8 mm", 1), ("0,9 mm", 0), ("6 mm", 0), ("0,09 cm", 0)):
    h = sb.hausbefund(f"Die Intima-Media-Dicke beträgt beidseits {w}.", HAL) or {}
    ok(bool(h.get("normal_erg")) == bool(normal) and w in h.get("befund", ""), f"Intima-Media {w}: unauffällig {bool(normal)}, Zahl wörtlich", h)
ok(sb.hausbefund("Kein Hallux valgus.", FUS) is None and sb.hausbefund("Hallux rigidus.", FUS) is None and sb.hausbefund("Hallux valgus.", BEC) is None, "nur bejahter Hallux valgus am Fuß")

ok(gd.ob_saetze("Die Milz o. B. Das Pancreas sonomorphologisch unauffällig.") == ["Die Milz o. B.", "Das Pancreas sonomorphologisch unauffällig."]
   and gd.ob_saetze("Die Milz o.B. Das Pancreas unauffällig.")[0] == "Die Milz o.B." and gd.ob_saetze("Alles o. B.") == ["Alles o. B."], "„o. B.“ + neuer Satz = zwei Sätze")
P = "Das Pankreas darmgasüberlagert und nicht suffizient einsehbar."
for mehr, soll in (([], ["Unauffällig."]), (["Steatosis hepatis."], ["Steatosis hepatis."])):
    t = [{"titel": ABD, "befund": ["Die Milz o. B.", P] + mehr, "ergebnis": [P] + mehr, "nl": set()}]
    sb.klassifikation_ganz(t, [P] + mehr, set(), gd._n)
    ok(t[0]["ergebnis"] == soll and P in t[0]["befund"], f"ganzes Diktat, Pankreas{' + ' + mehr[0] if mehr else ''}: Ergebnis {soll}", t)
sys.path.insert(0, os.path.join(REPO, "tools", "wortlaut"))
import training_regeln as TR  # noqa: E402
bv = {"berichtigt": "Georg Riegler 27.12.2026 08:02/08:07 (x)"}
ok(TR._berichtigt_gilt(bv, {"zeit": "2026-12-26T17:08:45", "bestaetigt_zeit": "2026-12-26T17:08:51"}) and not TR._berichtigt_gilt(bv, {"zeit": "2026-12-27T09:00:00"})
   and not TR._berichtigt_gilt({}, {"zeit": "2026-12-26T17:08:45"}) and not TR._berichtigt_gilt(None, {}), "Nachtlauf: Berichtigung gilt, bis Georg die Zeile danach selbst ändert")
print("FEHLER:" if fehler else "alles grün", fehler or "")
sys.exit(1 if fehler else 0)
