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
# Aufgezeichnete ECHTE Antworten des ganzen Diktats (Sonnet 5.6, 27.12.2026): Fußskelett-Satz genau einmal, Rest wie bestätigt
FL = next(e["leistung"] for e in EINTR if e["befund"] == "Hallux valgus")
for d, b, x in (
        ('mäßiggradiger Hallux valgus rechts', ['Das Fußskelett ist nach Form, Größe und Anzahl der Phalangen, Ossa metatarsalia und der Fußwurzelknochen normal.', 'Mäßiggradige Valgusstellung der Großzehe im Grundgelenk.', 2, 3, 4, 5, 6, 7, 8], ['Mäßiggradiger Hallux valgus rechts.']),
        ('dorsaler Fersensporn rechts', ['Das Fußskelett ist nach Form, Größe, Anzahl und Stellung der Phalangen, Ossa metatarsalia und der Fußwurzelknochen normal, abgesehen vom dorsalen Calcaneus.', 'Knöcherne Ausziehung dorsal am Calcaneus.', 2, 3, 4, 5, 6, 7, 8], ['Dorsaler Fersensporn rechts.']),
        ('Geringer Hallux valgus rechts. Dorsaler Fersensporn rechts.', ['Geringe Valgusstellung der Großzehe im Grundgelenk.', 'Ansonsten ist das Fußskelett nach Form, Größe, Anzahl und Stellung der Phalangen, Ossa metatarsalia und der Fußwurzelknochen normal, abgesehen vom dorsalen Calcaneus.', 'Knöcherne Ausziehung dorsal am Calcaneus.', 2, 3, 4, 5, 6, 7, 8], ['Geringer Hallux valgus rechts.', 'Dorsaler Fersensporn rechts.']),
        ('Hallux valgus. Fraktur Metatarsale 5.', ['Valgusstellung der Großzehe im Grundgelenk. Fraktur des Os metatarsale V.', 'Ansonsten ist das Fußskelett nach Form, Größe, Anzahl und Stellung der Phalangen, Ossa metatarsalia und der Fußwurzelknochen normal.', 'Das Fußgewölbe ist regulär ausgebildet.', 3, 'Ansonsten glatte und scharfe Abgrenzbarkeit der normal breiten Kortikalis ohne pathologische Konturunterbrechung.', 5, 6, 7, 8], ['Hallux valgus rechts.', 'Fraktur des Os metatarsale V rechts.'])):
    e, ant = [{"art": "diktat", "text": d}], {}
    for _ in range(4):
        t = f.nur_befund(e, [FL], None, kuerzel="rg", uebung="rg", antworten=ant)
        neu = [p for p in (t.get("prompts") or t.get("offen") or []) if p.get("id") not in ant]
        if not neu:
            break
        for p in neu:
            ganz = p["prompt"].lstrip().startswith("Du schreibst aus dem ganzen")
            ant[p["id"]] = json.dumps({"abschnitte": {"A": {"befund": b, "ergebnis": x}}, "gehoert": [], "pruefen": []} if ganz else {"ersetzen": [], "ergaenzen": []})
    bf = t["text"].partition("## Ergebnis")[0]
    ok(ant and len(re.findall(r"Fußskelett[^.]*normal", bf)) == 1 and bf.count("Fußgewölbe") == 1 and ("ordnungsgemäßen Gelenkwinkeln" in bf) == ("Hallux" not in d)
       and ("abgesehen vom dorsalen Calcaneus. Knöcherne Ausziehung dorsal am Calcaneus." in bf and "Kortikalis" not in bf) == ("Fersensporn" in d), f"echte KI-Antwort „{d}“", bf)

# kaiscribe-hallux-sprunggelenk-fuss-n1: dieselben Sätze bei „Sprunggelenk mit ganzem Fuß“ (aufgezeichnete ECHTE Antworten)
SPF = {"kurz": "sprufur", "text": "Sprunggelenk re.u.ganzer Fuß", "appc": "", "modalitaet": "Röntgen", "seite": "rechts",
       "vorlage": "sprunggelenk_mit_fuss", "ohne_vorlage": False, "bekannt": True}
SK = "nach Form, Größe, Anzahl und Stellung der Phalangen, Ossa metatarsalia und der Fußwurzelknochen normal"
MALL = "Normale Form und Stellung der dargestellten Skelettabschnitte bei ordnungsgemäßer Konfiguration der Malleolengabel."
for d, b, x in (
        ('mäßiggradiger Hallux valgus rechts', ['Mäßiggradige Valgusstellung der Großzehe im Grundgelenk.', 'Ansonsten normale Form und Stellung der dargestellten Skelettabschnitte bei ordnungsgemäßer Konfiguration der Malleolengabel.', 2, 3, 'Das übrige Fußskelett ist nach Form, Größe, Anzahl und Stellung der Phalangen, Ossa metatarsalia und der Fußwurzelknochen normal.', 'Das Fußgewölbe ist regulär ausgebildet bei ansonsten ordnungsgemäßen Gelenkwinkeln.', 6, 7, 8, 9, 10, 11], ['Mäßiggradiger Hallux valgus rechts.']),
        ('dorsaler Fersensporn rechts', ['Normale Form und Stellung der dargestellten Skelettabschnitte bei ordnungsgemäßer Konfiguration der Malleolengabel, abgesehen vom dorsalen Calcaneus.', 2, 3, 'Das Fußskelett ist nach Form, Größe, Anzahl und Stellung der Phalangen, Ossa metatarsalia und der Fußwurzelknochen normal, abgesehen vom dorsalen Calcaneus.', 'Knöcherne Ausziehung dorsal am Calcaneus.', 5, 6, 7, 8, 9, 10, 11], ['Dorsaler Fersensporn rechts.']),
        ('Hallux valgus.', ['Normale Form und Stellung im oberen Sprunggelenk bei ordnungsgemäßer Konfiguration der Malleolengabel.', 2, 3, 'Das Fußskelett ist nach Form, Größe und Anzahl der Phalangen, Ossa metatarsalia und der Fußwurzelknochen normal.', 'Valgusstellung der Großzehe im Grundgelenk.', 5, 6, 7, 8, 9, 10, 11], ['Hallux valgus rechts.']),
        ('Fraktur Metatarsale 5 rechts', ['Fraktur des Os metatarsale V.', 'Ansonsten normale Form und Stellung der dargestellten Skelettabschnitte bei ordnungsgemäßer Konfiguration der Malleolengabel.', 2, 3, 'Das übrige Fußskelett ist nach Form, Größe, Anzahl und Stellung der Phalangen, Ossa metatarsalia und der Fußwurzelknochen normal.', 5, 6, 'Im Übrigen weisen sie eine glatte und scharfe Kortikalisbegrenzung ohne pathologische Konturunterbrechungen auf.', 8, 9, 10, 11], ['Fraktur Metatarsale V rechts.'])):
    ant, ev = {}, [{"art": "diktat", "text": d}]
    for _ in range(4):
        t = f.nur_befund(ev, [SPF], None, kuerzel="rg", uebung="rg", antworten=ant)
        neu = [p for p in (t.get("prompts") or t.get("offen") or []) if p.get("id") not in ant]
        if not neu:
            break
        for p in neu:
            ganz = p["prompt"].lstrip().startswith("Du schreibst aus dem ganzen")
            ant[p["id"]] = json.dumps({"abschnitte": {"A": {"befund": b, "ergebnis": x}}, "gehoert": [], "pruefen": []} if ganz else {"ersetzen": [], "ergaenzen": []})
    bf = t["text"].partition("## Ergebnis")[0]
    if "Hallux" in d:
        gut = f"Ansonst das Fußskelett {SK}. Das Fußgewölbe ist regulär ausgebildet. Die mit" in bf and "Gelenkwinkel" not in bf and bf.index("Valgusstellung") < bf.index("Ansonst das")
    else:
        gut = "Das Fußgewölbe ist regulär ausgebildet bei ordnungsgemäßen Gelenkwinkeln." in bf
    if "Fersensporn" in d:
        gut = gut and MALL in bf and bf.count("abgesehen vom") == 1 and f"Das Fußskelett ist {SK}, abgesehen vom dorsalen Calcaneus. Knöcherne Ausziehung dorsal am Calcaneus." in bf
    ok(ant and gut and len(re.findall(r"Fußskelett[^.]*normal", bf)) == 1 and bf.count("Fußgewölbe") == 1, f"Sprunggelenk mit Fuß, echte KI-Antwort „{d}“", bf)

sys.path.insert(0, os.path.join(REPO, "tools", "wortlaut"))
import training_regeln as TR  # noqa: E402
bv = {"berichtigt": "Georg Riegler 27.12.2026 08:02/08:07 (x)"}
ok(TR._berichtigt_gilt(bv, {"zeit": "2026-12-26T17:08:45", "bestaetigt_zeit": "2026-12-26T17:08:51"}) and not TR._berichtigt_gilt(bv, {"zeit": "2026-12-27T09:00:00"})
   and not TR._berichtigt_gilt({}, {"zeit": "2026-12-26T17:08:45"}) and not TR._berichtigt_gilt(None, {}), "Nachtlauf: Berichtigung gilt, bis Georg die Zeile danach selbst ändert")
print("FEHLER:" if fehler else "alles grün", fehler or "")
sys.exit(1 if fehler else 0)
