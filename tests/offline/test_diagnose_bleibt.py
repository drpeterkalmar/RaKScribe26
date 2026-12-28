#!/usr/bin/env python3
"""Diktierte Diagnosen verschwinden nie (kaiscribe-gelerntes-einbauen-n3, Georg Riegler 26.12.2026).

1. Jedes Titelwort der Vorlagen ist ein bekanntes Regions-/Untersuchungswort (neue Vorlage mit neuem Wort → hier rot,
   dann normalgeruest._REGION_TEIL ergänzen – sonst stünde die Ansage als Befund im Text).
2. Diagnose-Wörter mit einer Region darin sind nie Abschnittswahl; ohne Schalter bleibt es wie früher.
3. Sicherung nur_befund.diktat_fehlt: normales Ergebnis + verschwundener Satz → Prüf-Hinweis, sonst Ruhe."""
import json
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, "source_code"))
import cas_vorlagen as cv        # noqa: E402
import normalgeruest as ng       # noqa: E402
import nur_befund as nb          # noqa: E402
import kompakt as kp             # noqa: E402

fehler = []
_AN = ng.diagnose_bleibt_an


def ok(b, was):
    if not b:
        fehler.append(was)
        print("❌", was)


KEINE_ANSAGE = {"ulna-minus", "nervenblockade", "knieprothese", "hüftprothese", "schulterprothese", "daumensattelprothese"}   # selbst schon Befund
ORGAN = ("Magen Lungen Nieren Leber Gallenblasen Schilddrüsen Knie Kniegelenks Schulter Hüft Handgelenks Hand Fuß Finger Becken "
         "Wirbel Rippen Knochen Brust Pankreas Milz Darm Blasen Hals Kiefer Nasen Ösophagus Achillessehnen").split()
DIAG = ("geschwür divertikel varizen perforation lymphom sarkom atelektase kaverne prellung distorsion agenesie raumforderung "
        "verlagerung ulkus tumor zyste fraktur kontusion nekrose infiltrat fibrose läsion defekt sinterung konkrement zerrung "
        "blutung torsion malformation thrombose entzündung kontraktur fremdkörper reizung abszess karzinom metastasen erguss "
        "ödem embolie hernie ganglion sporn prothese steife").split()

ng.diagnose_bleibt_an = lambda: True
for v, t in json.load(open(os.path.join(REPO, "templates.json"), encoding="utf-8")).items():
    titel = (t.get("title") or t.get("titel") or "") if isinstance(t, dict) else ""
    for w in re.findall(r"[a-zäöüß][a-zäöüß-]+", (v.replace("_", " ") + " " + titel).lower()):
        w = w.strip("-")
        if cv.regionen(w) and w not in cv._FUELL and w not in ng._NUR_REGION_FUELL and w not in KEINE_ANSAGE:
            ok(ng._region_wort(w), f"Titelwort „{w}“ ({v}) ist kein bekanntes Regionswort")
for o in ORGAN:
    for d in DIAG:
        ok(not ng._nur_region(o + d + "."), f"„{o}{d}.“ gilt als Abschnittswahl und verschwindet")
for s in ("Kniegelenk rechts.", "Beckenübersicht stehend.", "HWS in 2 Ebenen.", "Lendenwirbelsäule.", "Handgelenk links in 2 Ebenen.",
          "Kniegelnk rechts.", "Iliosakralgelenke.", "Schultergelenk rechts.", "Kniegelenk mit Patella-Defilee-Aufnahmen."):
    ok(ng._nur_region(s), f"Ansage „{s}“ wählt den Abschnitt nicht mehr")
ng.diagnose_bleibt_an = lambda: False
ok(ng._nur_region("Magengeschwür."), "ohne Schalter muss es wie früher bleiben")
ng.diagnose_bleibt_an = _AN

N = "## Magen\n\n## Befund\nRegelrechter Magen.\n\n## Ergebnis\nUnauffälliger Befund."
ok(len(nb.diktat_fehlt(["Teleangiektasie."], {}, N)) == 1, "Sicherung meldet den verschwundenen Satz nicht")
ok(not nb.diktat_fehlt(["Teleangiektasie."], {}, N.replace("Unauffälliger Befund.", "Teleangiektasie.")), "Satz steht im Ergebnis")
ok(not nb.diktat_fehlt(["Teleangiektasie."], {}, N.replace("Magen.\n\n## E", "Magen. Teleangiektasien.\n\n## E")), "Satz steht im Befund")
ok(not nb.diktat_fehlt(["Teleangiektasie."], {"Teleangiektasie.": "Regelrechter Magen."}, N), "umgeschriebener Satz steht da")
ok(not nb.diktat_fehlt(["Kniegelenk rechts.", "Unauffällig.", "Kein Hinweis auf Tumor."], {}, N), "Ansage/Normal-Diktat meldet")
an = json.load(open(os.path.join(REPO, "nur_befund_regeln.json"), encoding="utf-8"))["diagnose_bleibt"]["kuerzel"]
ok({"rg", "kp"} <= set(an), "Schalter diagnose_bleibt ohne rg/kp")

# 4. kaiscribe-kp-diagnose-bleibt-n1 (Karte 955): kp nur dieser Teil – Georgs Reste, sein Wortlaut und die Widerspruchssperre
#    bleiben bei ihm; der Prüf-Hinweis steht in Kompakt nur in der Oberfläche (Stand.hinweise), nie im Befundtext.
R = json.load(open(os.path.join(REPO, "nur_befund_regeln.json"), encoding="utf-8"))
R["widerspruchssperre"] = json.load(open(os.path.join(REPO, "widerspruch_zuordnung.json"), encoding="utf-8"))
for k in ("diagnose_bleibt_zusatz", "klassifikation_wortlaut", "hausform", "widerspruchssperre"):
    ok("rg" in R[k]["kuerzel"] and "kp" not in R[k]["kuerzel"], f"Schalter {k} darf nicht für kp gelten")
hinweis = nb._FEHLT_HINWEIS.format("Teleangiektasie")
echt, nb.diktat_fehlt = nb.diktat_fehlt, lambda *a: [hinweis]
try:
    st = kp.kette_rechnen(N, [{"art": "diktat", "text": "Magen."}], {}, kuerzel="kp")
finally:
    nb.diktat_fehlt = echt
ok(hinweis in st.hinweise, "Kompakt (kp): Prüf-Hinweis fehlt in der Oberfläche")
ok("Diktiert, steht" not in kp.kette_anzeige(st.text), "Kompakt (kp): Prüf-Hinweis steht im Befundtext")

# Steht am Ende des Befundteils eine „⚠“-Zeile, kommt der diktierte Satz davor (an ihr angehängt ginge er bei EOL weg)
V = ("## Fuß beidseits in 2 Ebenen\n\n## Befund\n{}⚠ Prüfen: Vorschlag auffällig – Befund bitte diktieren\n\n"
     "## Ergebnis\nRegelrechte Darstellung des Fußskeletts beidseits.")
BEF = "Das Fußskelett ist normal. Die Weichteile sind unauffällig.\n\nVon Hand: Weichteilschwellung am Vorfuß.\n"
for vor in (BEF, ""):
    for satz in ("Plantarer Fersensporn rechts.", "Zusätzlich Weichteilschwellung am Vorfuß.", "Hallux valgus links."):
        t = kp.kette_rechnen(V.format(vor), [{"art": "diktat", "text": satz}], {}, kuerzel="kp").text
        eol = nb.ohne_pruefzeilen(t).split("## Ergebnis")
        ok(satz in eol[0] and satz in eol[1], f"„{satz}“ fehlt nach dem Weglassen der Prüfzeilen: {t}")
        ok("⚠ Prüfen: Vorschlag auffällig – Befund bitte diktieren\n" in t, f"Prüfzeile verändert: {t}")
        ok(not vor or "Von Hand: Weichteilschwellung am Vorfuß." in eol[0], f"„{satz}“ verdrängt den Satz von Hand: {t}")
# Gegenfall: der Weichteil-NORMALsatz wird weiterhin ersetzt bzw. „ansonsten“, eine Ansage ändert nichts
t = kp.kette_rechnen(V.format("Knochen normal. Die Weichteile sind unauffällig.\n"),
                     [{"art": "diktat", "text": "Weichteilschwellung am Vorfuß."}], {}, kuerzel="kp").text
ok("Weichteile sind unauffällig" not in t and "Weichteilschwellung am Vorfuß." in t.split("⚠")[0], t)
t = kp.kette_rechnen(V.format(BEF), [{"art": "diktat", "text": "Fuß beidseits."}], {}, kuerzel="kp").text
ok("Regelrechte Darstellung" in t and "Fuß beidseits.\n" not in t, t)

print("❌ ROT" if fehler else "✅ Diagnose bleibt: ok")
sys.exit(1 if fehler else 0)
