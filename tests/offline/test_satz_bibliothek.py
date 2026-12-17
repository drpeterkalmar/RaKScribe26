"""Gate wortlaut-auto-uebernahme-n1 – Satz-Bibliothek (Go Georg 12.12.2026 „ja mach mal so“).

 S  je Eintrag ein Soll-Fall (satz_bibliothek_tests.json): echtes Original (maskiert) → Standard-Beschreibung WÖRTLICH +
    gekoppeltes Ergebnis WÖRTLICH ("" = kein Ergebnispunkt, null = bleibt wörtlich/nicht ersetzbar)
 R  Regel A in den Daten: ≥ 10 Befunde, Mammo/DEXA nie, keine feste Seite/Empfehlung, Quelle „auto 12.12.2026“, nie löschen
 N  nie raten: fremde Sätze, Zusatzangaben (Ort, Messwert-Einheit, 2. Seite) und mehrdeutige Sätze bleiben wörtlich
 Z  Schablone ≡ tools/wortlaut/zerlegen.schablone (Auswertung und KaiScribe zerlegen gleich)
 E  Rücknahme „Satz N falsch“: Sprachbefehl → Stand.satz_falsch + sofort nicht mehr verwendet; Schalter-Datei schaltet aus
 B  Einbau Teil B: Senf-Punkt und „Unverändert zur Voruntersuchung“ nutzen den Standard-Wortlaut + gekoppeltes Ergebnis
Aufruf: python3 tests/offline/test_satz_bibliothek.py"""
import json
import os
import pathlib
import re
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
sys.path.insert(0, str(ROOT / "tools" / "wortlaut"))
os.environ.pop("KAISCRIBE_SATZ_AUS", None)
import satz_bibliothek as SB  # noqa: E402
import zerlegen as Z  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅ " if ok else "❌ ") + name + ("" if ok else f"  → {str(detail)[:900]}"))
    fails += 0 if ok else 1


D = json.loads((ROOT / "satz_bibliothek.json").read_text(encoding="utf-8"))
T = json.loads((ROOT / "satz_bibliothek_tests.json").read_text(encoding="utf-8"))["faelle"]
E = D["eintraege"]

# ── S: je Eintrag ein Soll-Fall ──
nrs = {e["nr"] for e in E if e.get("aktiv", True)}
check("S0 jeder aktive Eintrag hat einen Soll-Fall", nrs <= {t["nr"] for t in T}, sorted(nrs - {t["nr"] for t in T}))
falsch = []
for t in T:
    r = SB.treffer(t["eingabe"], "B", region=t["region"])
    ist = (r["text"], r["ergebnis"]) if r else (None, None)
    if ist != (t["soll"], t["soll_ergebnis"]):
        falsch.append((t["nr"], t["eingabe"], ist, (t["soll"], t["soll_ergebnis"])))
check(f"S1 {len(T)} Soll-Fälle wörtlich (Beschreibung + gekoppeltes Ergebnis)", not falsch, falsch[:5])
anwendbar = sum(1 for t in T if t["soll"])
n_aus = sum(1 for e in E if not e.get("aktiv", True))     # ausgeschaltete Einträge (Handdurchsicht/„Satz N falsch“)
check(f"S2 Einträge mit ersetzbarem Original: {anwendbar}/{len(T)} (davon aus: {n_aus})", anwendbar >= len(T) - 5 - n_aus,
      anwendbar)

# ── R: Regel A in den Daten ──
check("R1 nur Häufigkeit ≥ 10", all(e["haeufigkeit"] >= 10 for e in E), [e["nr"] for e in E if e["haeufigkeit"] < 10])
check("R2 nie Mammo/DEXA (eigene Regeln)", not [e for e in E if e["region"] in ("Mammo", "DEXA")])
fest = re.compile(r"(?<![<\w])(rechts|links|beidseits|beidseitig)(?![\w>])", re.I)
check("R3 keine feste Seite (nur <Seite>)", not [e["nr"] for e in E if fest.search(re.sub(r"<[^>]+>", " ", e["beschreibung"] + " " + e["ergebnis"]))])
check("R4 keine Empfehlung", not [e["nr"] for e in E if re.search(r"empf[oe]hl|kontroll|abklärung", e["beschreibung"] + e["ergebnis"], re.I)])
check("R5 Quelle „Wortlaut-Jahresauswertung, n Befunde, auto 12.12.2026“ bzw. „… Rest ohne Kurzliste Georg 17.12.2026 "
      "(Regeln geprüft)“ (kaiscribe-diagnose-beschreibung-n2, Stufe 4)",
      all(re.fullmatch(r"Wortlaut-Jahresauswertung, \d+ Befunde, (?:auto 12\.12\.2026|Rest ohne Kurzliste Georg 17\.12\.2026 "
                       r"\(Regeln geprüft\))", e["quelle"]) for e in E))
check("R5b nie Mammo/DEXA-Wortlaut und nie maskierter Platzhalter ⟦…⟧ im Wortlaut",
      not [e["nr"] for e in E if re.search(r"BI-?RADS|\bACR\b|T-?Score|⟦", e["beschreibung"] + " " + e["ergebnis"])])
check("R6 Nummern eindeutig + Schalter je Eintrag", len({e["nr"] for e in E}) == len(E) and all("aktiv" in e for e in E))
check("R7 Region/Struktur/Befund je Eintrag", all(e["region"] and e["struktur"] and e["befund"] for e in E))

# ── N: nie raten ──
def tr(s, region=None, teil="B"):
    r = SB.treffer(s, teil, region=region)
    return r["text"] if r else None


check("N1 fremder Satz bleibt", tr("Kein Hinweis auf eine frische ossäre Läsion.") is None)
check("N2 Ort-Zusatz geht nicht verloren (Spondylarthrosen der unteren HWS ≠ Standard)",
      tr("Spondylarthrosen der unteren HWS.", "HWS") is None)
check("N3 Einheit „Jahre“ geht nicht verloren", tr("Das ermittelte Knochenalter nach Greulich und Pyle beträgt 10 Jahre.", "Knochenalter") is None)
check("N4 Seiten-Wort an fester Stelle („der linken Massa“) bleibt Original-Form",
      tr("Tiefertreten der linken Massa lateralis um 4 mm.", "Hüfte/Becken") == "Tiefertreten der linken Massa lateralis um 4 mm.")
check("N5 Abkürzung → Standard (Status post CHE)", tr("Status post CHE.", "Abdomen") == "Die Gallenblase wurde entfernt.")
check("N6 ISG → SI-Gelenksarthrose (Regel-Register), Seite aus dem Satz",
      tr("ISG-Arthrose rechts.", "Hüfte/Becken") == "SI-Gelenksarthrose rechts.", tr("ISG-Arthrose rechts.", "Hüfte/Becken"))
check("N7 Grad aus dem Satz, nie geraten", tr("Mäßige SI-Gelenksarthrose links.", "Hüfte/Becken") == "Mäßige SI-Gelenksarthrose links."
      and tr("SI-Gelenksarthrose links.", "Hüfte/Becken") == "SI-Gelenksarthrose links.")
r = SB.treffer("Strähnige Kalksalzminderung.", "B", region="LWS")
check("N8 gekoppeltes Ergebnis (Kalksalzminderung → Osteopenie)", r and r["ergebnis"] == "Osteopenie.", r)
check("N9 mehrere Höhen = ein Wert", tr("Geringe Facettengelenksarthrosen L3/L4 und L4/L5.", "LWS")
      == "Geringe Facettengelenksarthrosen L3/L4 und L4/L5.", tr("Geringe Facettengelenksarthrosen L3/L4 und L4/L5.", "LWS"))
check("N10 Patientendaten-Maske ⟦…⟧ → nie ersetzt", tr("Status post CHE ⟦Name⟧.", "Abdomen") is None)

# ── Z: Schablone gleich wie die Auswertung ──
proben = [t["eingabe"] for t in T] + ["Geringe Osteochondrose L4/L5 links, Th12 bds., 3,5 mm, D II–IV.", "Z. n. CHE ⟦Name⟧ 12.3."]
check("Z1 schablone() ≡ zerlegen.schablone()", all(SB.schablone(s) == Z.schablone(s) for s in proben),
      [s for s in proben if SB.schablone(s) != Z.schablone(s)][:3])

# ── E: Rücknahme ──
with tempfile.TemporaryDirectory() as td:
    p = os.path.join(td, "aus.json")
    os.environ["KAISCRIBE_SATZ_AUS"] = p
    nr = SB.treffer("Status post CHE.", "B", region="Abdomen")["nr"]
    check("E1 deaktivieren schreibt Schalter-Datei (kein Löschen in satz_bibliothek.json)",
          SB.deaktivieren(nr, "Test") and str(nr) in json.load(open(p))["aus"]
          and any(e["nr"] == nr for e in json.loads((ROOT / "satz_bibliothek.json").read_text(encoding="utf-8"))["eintraege"]))
    check("E2 ausgeschaltet → Satz bleibt wörtlich", tr("Status post CHE.", "Abdomen") is None)
    check("E3 unbekannte Nummer → nichts geschrieben", not SB.deaktivieren(99999, "x"))
    os.environ.pop("KAISCRIBE_SATZ_AUS")
check("E4 ohne Schalter wieder an", tr("Status post CHE.", "Abdomen") == "Die Gallenblase wurde entfernt.")

import nur_befund as NB  # noqa: E402
b = NB.befehl("Satz 17 falsch.")
check("E5 Sprachbefehl „Satz 17 falsch“ (auch „Satz Nummer 3 ist falsch“, „Satz zwei stimmt nicht“)",
      b and b.art == "satz_falsch" and b.nummern == (17,) and NB.befehl("Satz Nummer 3 ist falsch").nummern == (3,)
      and NB.befehl("Satz zwei stimmt nicht").nummern == (2,) and NB.befehl("Der Satz ist falsch formuliert.") is None, b)

# ── B: Einbau Teil B (Senf + Vorbefund) über die EXE-Kette ──
sys.path.insert(0, str(ROOT / "tools" / "uebung"))
import befund_kette as BK  # noqa: E402
F = BK.fassung(str(ROOT / "source_code"))


def L(kurz, text, vorlage, seite=None):
    return {"kurz": kurz, "text": text, "appc": "", "modalitaet": "Röntgen", "seite": seite, "vorlage": vorlage,
            "ohne_vorlage": False, "bekannt": True}


BECKEN = [L("becken", "Beckenübersicht stehend", "beckenübersicht_stehend")]
VB = {"datum": "2024-03-01", "kurz": "becken", "text": "Beckenübersicht stehend\n\nISG-Arthrose bds. Osteopenischer Knochenaspekt. "
      "Unauffällige Weichteile.\n\nIhr Befund ist unauffällig.\nDr. Muster"}
st = F.nur_befund([{"art": "diktat", "text": "Unverändert zur Voruntersuchung."}], BECKEN, None, vorbefund=VB, kuerzel="rg")
check("B1 Vorbefund: Satz-Bibliothek-Wortlaut im Befund (ISG → SI-Gelenksarthrose beidseits)",
      st and "SI-Gelenksarthrose beidseits." in st["text"] and "ISG" not in st["text"], st and st["text"])
check("B2 Vorbefund ohne Ergebnis: gekoppeltes Ergebnis (Osteopenischer Knochenaspekt → Osteopenie)",
      st and "Osteopenie." in st["text"].split("## Ergebnis")[-1], st and st["text"])
check("B3 genutzte Einträge mit Nummer (für „Satz N falsch“)", st and len(st["bibliothek"]) >= 2
      and all(x["nr"] for x in st["bibliothek"]), st and st.get("bibliothek"))
nr_si = next((x["nr"] for x in (st or {}).get("bibliothek", []) if "SI-Gelenks" in x["neu"]), None)
st2 = F.nur_befund([{"art": "diktat", "text": f"Unverändert zur Voruntersuchung. Satz {nr_si} falsch."}], BECKEN, None,
                   vorbefund=VB, kuerzel="rg")
check("B4 „Satz N falsch“ im selben Diktat: Eintrag sofort nicht mehr verwendet + gemeldet + nie im Befund",
      st2 and "SI-Gelenksarthrose beidseits." not in st2["text"] and [x["nr"] for x in st2["satz_falsch"]] == [nr_si]
      and "falsch" not in st2["text"], st2 and (st2["text"], st2["satz_falsch"]))
st3 = F.nur_befund([{"art": "diktat", "text": "Unverändert zur Voruntersuchung."}], BECKEN, None, vorbefund=VB, kuerzel="rg")
check("B5 danach (ohne Schalter-Datei) wieder wie vorher", st3 and st3["text"] == st["text"])

wf = (ROOT / ".github" / "workflows" / "build-exe.yml").read_text(encoding="utf-8")
check("X1 EXE-Bau: Modul + satz_bibliothek.json im Bündel", "--hidden-import=satz_bibliothek" in wf
      and '--add-data "../satz_bibliothek.json;."' in wf)

print(f"\nFEHLER: {fails}")
sys.exit(1 if fails else 0)
