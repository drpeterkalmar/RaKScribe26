"""Gate kaiscribe-normalsatz-raus-allgemein-n1 (Georg 19.12.2026, stehende Regel: „Wenn eine Läsion beschrieben wird, kommt
der Normalsatz raus. Das muss immer so sein. In jedem Befund.“ + Nachtrag „aus der Wortlautliste lernen“; Peter 19.12.:
Kompakt mitverbessern).

 A  Schalter + Datentabelle (nur_befund_regeln.json → normalsatz_widerspruch): rg + kp, Regeln aus der Wortlaut-Liste
 B  Schablone im Code ≡ tools/wortlaut/zerlegen.schablone (die Tabelle ist so gespeichert)
 C  Regel 1: jeder diktierte Satz ohne Normal-/Verneinungsaussage ist Befund („Pankreaslipomatose.“ ist kein Regionsname)
 D  Regel 2a: verneinte Aufzählung wird auf den nicht betroffenen Teil gekürzt („Ansonsten …“), alle Glieder → weg
 E  Regel 2c: Normalsatz-Thema ↔ Befund-Art; Verneinungen („Keine Luxation im AC-Gelenk.“) und „übrige“ bleiben
 F  Regel 3/4-Sicherheitsnetz: genau EINE „bitte prüfen“-Zeile, nie im Text
 G  Regel 4 Lernen: gelöschter Normalsatz in der Übungs-Korrektur → Kandidat in der Abendliste
Aufruf: python3 tests/offline/test_normalsatz_raus.py"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
sys.path.insert(0, str(ROOT / "tools" / "wortlaut"))
sys.path.insert(0, str(ROOT / "tools" / "uebung"))
import normalgeruest as ng  # noqa: E402
import zerlegen as zl  # noqa: E402
import korrekturen as KO  # noqa: E402
import tagesliste_vorbefund as TL  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else f"\n   {str(detail)[:800]}")
    fails += 0 if ok else 1


# A
d = json.loads((ROOT / "nur_befund_regeln.json").read_text(encoding="utf-8"))["normalsatz_widerspruch"]
check("A Schalter rg + kp", ng.normalsatz_raus_an("rg") and ng.normalsatz_raus_an("kp") and not ng.normalsatz_raus_an(""),
      d.get("kuerzel"))
check("A Datentabelle: ≥ 20 Regeln mit Quelle + Häufigkeit, Etiketten, „pruefen“-Liste",
      len(d["regeln"]) >= 20 and all("Befunde mit" in r["quelle"] for r in d["regeln"]) and len(d["etiketten"]) > 100
      and len(d["pruefen"]) >= 1, (len(d["regeln"]), len(d["etiketten"]), len(d["pruefen"])))
check("A Mammo/DEXA: keine automatische Datenregel (Wortlaut-Auto nie Mammo/DEXA)",
      not [r for r in d["regeln"] if r["gruppe"].split("|")[0] in ("Mammo", "DEXA")])

# B
for s in ("Die Gallenblase normal weit, konkrementfrei.", "Geringe Osteochondrose C5/C6 rechts mit 3 mm.",
          "Die Abschlussplatten und Corticalis allseits regelrecht.", "Hallux valgus links (21°)."):
    check(f"B Schablone gleich: {s}", ng.schablone(s) == zl.schablone(s), (ng.schablone(s), zl.schablone(s)))

# C
for s, soll in (("Pankreaslipomatose.", True), ("Mehrere Zysten beidseits.", True), ("Kein Erguss.", False),
                ("Beidseits cervical kein Nachweis pathologischer Lymphknoten.", False), ("Ansonsten unauffällig.", False),
                ("Größenkonstantes Leberhämangiom.", True)):
    check(f"C Befundsatz {s} = {soll}", ng.befund_satz(s) is soll)
check("C „Pankreaslipomatose.“/„Nierenzyste rechts.“ sind keine Regionsnamen, „Kniegelenk links.“ schon",
      not ng._nur_region("Pankreaslipomatose.") and not ng._nur_region("Nierenzyste rechts.")
      and ng._nur_region("Kniegelenk links."))

# D
MS = ("Mammasonographie: Beidseits regelrechte echographische Darstellung des Drüsenparenchyms ohne Nachweis solider oder "
      "zystischer Läsionen oder Architekturstörungen.")
check("D Zyste → „zystischer“ weg, Rest mit „Ansonsten“",
      ng._negliste_kuerzen(MS, ["Mehrere Zysten beidseits."]) == "Mammasonographie: Ansonsten beidseits regelrechte "
      "echographische Darstellung des Drüsenparenchyms ohne Nachweis solider Läsionen oder Architekturstörungen.",
      ng._negliste_kuerzen(MS, ["Mehrere Zysten beidseits."]))
check("D Zyste + Fibroadenom (RH25) → nur Architekturstörungen bleiben",
      ng._negliste_kuerzen(MS, ["Mehrere Zysten beidseits.", "Fibroadenom links."]) == "Mammasonographie: Ansonsten "
      "beidseits regelrechte echographische Darstellung des Drüsenparenchyms ohne Nachweis von Architekturstörungen.")
check("D „Keine intra- oder periartikulären Verkalkungen.“ ↔ Tendinosis calcarea → ganz weg",
      ng._negliste_kuerzen("Keine intra- oder periartikulären Verkalkungen.", ["Tendinosis calcarea der Supraspinatussehne."])
      == "")
check("D Verneinung im Diktat bejaht nichts", ng._negliste_kuerzen(MS, ["Fibroadenom links.", "Keine Zysten."]) ==
      "Mammasonographie: Ansonsten beidseits regelrechte echographische Darstellung des Drüsenparenchyms ohne Nachweis "
      "zystischer Läsionen oder Architekturstörungen.", ng._negliste_kuerzen(MS, ["Fibroadenom links.", "Keine Zysten."]))
check("D „der übrigen Halsweichteile“ bleibt", ng._negliste_kuerzen(
    "Symmetrische Darstellung der übrigen Halsweichteile, kein Nachweis pathologischer Raumforderungen.",
    ["Knoten im rechten Schilddrüsenlappen."]) is None)
check("D Lymphknoten ≠ Knoten (Fibroadenom „axillär“)", ng._negliste_kuerzen(
    "Axillen beidseits frei, kein Nachweis pathologisch vergrößerter Lymphknoten.", ["Fibroadenom im axillären Quadranten."])
    is None)

# E
B = ["Osteochondrose C5/C6 mit Bewegungseinschränkung in Anteflexion."]
for x, soll in (("Normale Weite der Zwischenwirbelräume und des Spinalkanals.", True),
                ("HWS: Regelrechte Stellung in maximaler Ante- und Retroflexion.", True),
                ("Bewegungsdiagramm: Normal.", True),
                ("Keine Luxation im AC-Gelenk.", False),
                ("Mineralgehalt und Knochenstruktur sind unauffällig.", False)):
    check(f"E Thema „{x}“ ↔ Osteochondrose/Bewegungseinschränkung = {soll}", ng._thema_weg(x, B) is soll)
check("E „Der Herz-Gefäßschatten normal konfiguriert.“ ↔ Aortenelongation",
      ng._thema_weg("Der Herz-Gefäßschatten normal konfiguriert.", ["Mäßige Aortenelongation."]))
check("E „Beckenschiefstand: Keiner.“ ↔ diktierter Beckenschiefstand",
      ng._thema_weg("Beckenschiefstand: Keiner.", ["Geringer Beckenschiefstand von 6 mm rechts."])
      and not ng._thema_weg("Beckenschiefstand: Keiner.", ["Osteochondrose L5/S1."]))
check("E Venen-Kompressionssatz bleibt (Georg-Regel tvt-ansonsten)",
      not ng._thema_weg("Die V. poplitea in allen Abschnitten gut komprimierbar, unauffällige Weichteile.",
                        ["Thrombose der V. poplitea."]))
check("E andere Seite ausdrücklich genannt → bleibt",
      not ng._thema_weg("Rechts unauffällige Weichteile.", ["Weichteilschwellung links."]))

# F
txt = ("## Sonographie des Abdomens\n\n## Befund\nMilz und Pankreas sonomorphologisch unauffällig. Splenomegalie mit "
       "14 cm.\n\n## Ergebnis\nSplenomegalie.")
neu, h = ng.normalsatz_raus_text(txt, ["Splenomegalie mit 14 cm."])
check("F Organ-Normalsatz über 2 Organe neben Milz-Befund → bleibt + GENAU EINE „bitte prüfen“-Zeile",
      len(h) == 1 and h[0].endswith("– bitte prüfen") and "Milz und Pankreas" in neu and "bitte prüfen" not in neu, (h, neu))
txt2 = ("## Sonographie des Abdomens\n\n## Befund\nDie Gallenblase normal weit, konkrementfrei. Zustand nach "
        "Cholezystektomie. Das Pancreas sonomorphologisch unauffällig.\n\n## Ergebnis\nZustand nach Cholezystektomie.")
neu2, h2 = ng.normalsatz_raus_text(txt2, ["Zustand nach Cholezystektomie."])
check("F Datentabelle: Z. n. Cholezystektomie → Gallenblasen-Normalsatz weg, Pankreas bleibt, kein Hinweis",
      "Gallenblase normal" not in neu2 and "Pancreas" in neu2 and not h2, (neu2, h2))

# G
ab = ("## Sono\n\n## Befund\nGeringgradige Steatosis hepatis. Die Gallenblase normal weit, konkrementfrei. Die Milz o. B. "
      "Kleine Gallenblasenkonkremente mit 11 mm.\n\n## Ergebnis\n1. Geringgradige Steatosis hepatis.\n2. Kleine "
      "Gallenblasenkonkremente.")
ko = ab.replace(" Die Gallenblase normal weit, konkrementfrei.", "")
k = KO.normalsatz_kandidaten([{"tag": "20261218", "rh": "RH2", "kuerzel": "rg", "quelle": "browser", "abgegeben": ab,
                               "korrigiert": ko}])
check("G gelöschter Normalsatz → Kandidat mit Diagnosen", len(k) == 1 and k[0]["geloescht"].startswith("Die Gallenblase")
      and "Kleine Gallenblasenkonkremente." in k[0]["diagnosen"], k)
check("G unveränderte/markierte Korrektur → kein Kandidat", not KO.normalsatz_kandidaten(
    [{"tag": "t", "rh": "RH1", "kuerzel": "rg", "quelle": "markiert", "abgegeben": ab, "korrigiert": ab}]))
t = TL.text({"standard": [], "senf_falsch": {}, "normalsatz": k}, "2026-12-18")
check("G Abendliste: Abschnitt „Normalsatz gelöscht“ mit N1", "Normalsatz gelöscht" in t and "N1. RH2 rg" in t, t)

print("FEHLER:", fails)
sys.exit(1 if fails else 0)
