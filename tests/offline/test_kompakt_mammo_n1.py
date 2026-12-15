"""Gate kaiscribe-kompakt-mammo-n1 (Peter 15.12.2026, RH 60 kp, 3.35.19: „Mammo ist noch etwas durcheinander“).

Ursache (Log + Senf-Ablage RH 60): die VM nennt die Studie im Senf nur „Mammo“ (Plaza-Name statt CAS-Kürzel) und legt den
Vorbefund im Abgleich-Eintrag a_… ab (nicht oben). Der Kompakt-Weg erkannte darum weder den Vorbefund noch die Zugehörigkeit
zu den CAS-Leistungen mams/uso → Normalgerüst für Mammographie UND Mamma-Sono (BI-RADS 1) + dritter Block „Mammo“ mit dem
Vorbefund (BI-RADS 2), VM-Kopfzeile ohne ⚠ (nicht rot), Titel + erster Absatz zusammengezogen, Leiste ohne ACR.

Soll: EIN Abschnitt, Titel in Langform aus den CAS-Leistungen, nie Normalgerüst, rote Prüfzeile „⚠ Prüfen: Vorbefund vom
<Datum> übernommen“, Vorbefund wörtlich mit seinen Absätzen, Vara-Zeile, Ergebnis = Vorbefund-Ergebnis, Leiste = Text.
Fixture tests/offline/kompakt_mammo_rh60.json (Aufbau wie RH 60, Texte umformuliert – keine Patientendaten).
Aufruf: python3 tests/offline/test_kompakt_mammo_n1.py"""
import copy
import json
import pathlib
import re
import sys

HIER = pathlib.Path(__file__).resolve().parent
ROOT = HIER.parents[1]
sys.path.insert(0, str(HIER))
import exe_stubs as S  # noqa: E402,F401
sys.path.insert(0, str(ROOT / "source_code"))
import cas_vorlagen as cv  # noqa: E402
import kompakt as K  # noqa: E402
import pipeline as pl  # noqa: E402

T = json.loads((ROOT / "templates.json").read_text(encoding="utf-8"))
DISPLAY = [v.get("display_name", "") for v in T.values()]
RH60 = json.loads((HIER / "kompakt_mammo_rh60.json").read_text(encoding="utf-8"))
fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else f"\n{detail}\n")
    fails += 0 if ok else 1


def L(kurz, text, vorlage, seite=None, mod="Röntgen", ziffer=1):
    return {"kurz": kurz, "text": text, "appc": "", "modalitaet": mod, "seite": seite, "vorlage": vorlage,
            "ohne_vorlage": False, "bekannt": True, "ziffer": ziffer}


MODELL = []


def ctx_fuer(ls, vorbefund_mammo=True, vb=None):
    c = pl.Kontext(templates=T, display_names=DISPLAY, prompt="", llm=lambda p: (MODELL.append(p), "")[1],
                   log=lambda *a: None, cas=cv.CasHinweis(ls, T))
    c.vorbefund_mammo = vorbefund_mammo
    if vb is not None:
        c.vorbefund = vb
    return c


def vorschlag(ls, senf, **kw):
    return K.vorschlag(ls, T, senf=senf, ctx=ctx_fuer(ls, **kw), ibl_bausteine=[])


def titel(text):
    return [z[3:] for z in text.split("\n") if z.startswith("## ") and z[3:] not in ("Befund", "Ergebnis")]


def befund(text):
    return text.split("## Befund\n", 1)[1].split("\n\n## Ergebnis")[0].split("\n") if "## Befund" in text else []


def ergebnis(text):
    return text.split("## Ergebnis\n", 1)[1].strip().split("\n") if "## Ergebnis" in text else []


MAMS = L("mams", "Mammographie bds. Screening", "mammographie_beidseits", "beidseits")
USO = L("uso", "Mamma o.V.", "mammasonographie_beidseits", None, "Sono", 2)
LWS = L("lws", "LWS", "lendenwirbelsäule_in_2_ebenen", ziffer=3)
VB = next(e for e in RH60["eintraege"] if e["id"].startswith("a_"))["vorbefund"]
GERUEST = [s for k in ("mammographie_beidseits", "mammasonographie_beidseits")
           for s in re.split(r"(?<=\.)\s+|\n", T[k]["body"]) if len(s) > 30]

# ───────────────────────────── RH 60: Mammo + Mamma-Sono, Senf „Mammo“, Vorbefund im Abgleich ─────────────────────────────
v = vorschlag([MAMS, USO], RH60)
t = v.text
print(t, "\n")
check("RH 60: EIN Abschnitt, Titel in Langform aus den CAS-Leistungen (kein „Mammo“)",
      titel(t) == ["Mammographie beidseits und Mammasonographie beidseits"], titel(t))
check("… kein Normalgerüst/keine Normalvorlage (kein Satz aus den Mammo-/Sono-Vorlagen, kein „BI-RADS 1“)",
      not any(s in t for s in GERUEST) and "BI-RADS 1" not in t and t.count("## Befund") == 1
      and t.count("## Ergebnis") == 1, t)
check("… erste Befundzeile = rote Prüfzeile „⚠ Prüfen: Vorbefund vom <Datum> übernommen“ (VM-Zeile ohne ⚠ weg)",
      befund(t)[0] == f"⚠ Prüfen: Vorbefund vom {VB['datum']} übernommen" and "bitte prüfen" not in t
      and K.pruefzeilen(t) == [befund(t)[0]], befund(t))
check("… Absätze/Überschriften des Vorbefunds je eigene Zeile, VM-Titel nicht mehr vorn angeklebt",
      befund(t)[1:4] == ["Inspektion und Palpation: Unauffälliger Befund.", VB["zeilen"][2], VB["zeilen"][3]]
      and "Screening und Mammasonographie" not in t, befund(t))
check("… Vorbefund wörtlich: jede Zeile des Befundteils (außer Prüf-/Vara-Zeile) steht so im Vorbefund der VM",
      all(any(z in x for x in VB["zeilen"]) for z in befund(t)[1:] if not z.startswith(("⚠", "Vara"))), befund(t))
check("… Vara-Zeile im Befund (Kompakt-Freigabe Peter)", "Vara: neutral (Score 55/100), Dichte ACR c" in befund(t)
      and v.vara, befund(t))
check("… Ergebnis = Vorbefund-Ergebnis (ACR/BI-RADS wie dort), kein zweites Ergebnis",
      ergebnis(t) == ["Fibrozystische Mastopathie beidseits. ACR: 3 BIRADS: 2."], ergebnis(t))
check("… Leiste zeigt dieselben Werte wie der Text: BI-RADS 2, ACR C (ACR 3 = C)",
      K.werte_lesen(t) == {"acr": "C", "birads": "2"}, K.werte_lesen(t))
t2 = K.wert_setzen(t, "birads", "1")
check("… Leiste BI-RADS 1 setzt den Wert im Ergebnis, nie ein zweites Ergebnis",
      t2.count("## Ergebnis") == 1 and ergebnis(t2) == ["Fibrozystische Mastopathie beidseits. ACR: 3 BIRADS: 1."], t2)
t3 = K.wert_setzen(t, "acr", "B")
check("… Leiste ACR B ersetzt „ACR: 3“ im Ergebnis", ergebnis(t3) == ["Fibrozystische Mastopathie beidseits. ACR: B BIRADS: 2."]
      and K.werte_lesen(t3)["acr"] == "B", ergebnis(t3))
check("… kein Modellaufruf, Herkunft ohne Gerüst", not MODELL and "geruest" not in v.zaehlen(), (MODELL, v.zaehlen()))

v0 = vorschlag([], RH60)
check("RH 60 vor den CAS-Leistungen (erster Vorschlag): Titel nie „Mammo“ (VM-Titel aus dem Vorbefund)",
      titel(v0.text) == ["Mammographie beidseits – Screening und Mammasonographie beidseits"]
      and befund(v0.text)[:2] == befund(t)[:2], v0.text)

# ───────────────────────────── Varianten ─────────────────────────────
NEU = copy.deepcopy(RH60)                     # Senf mit CAS-Kürzeln + Vorbefund oben (ältere Ablage/Testfall)
NEU["eintraege"][0].update(untersuchung="mams,uso", titel={"mams": "Mammographie beidseits – Screening",
                                                           "uso": "Mammasonographie beidseits"},
                           zeilen=["RH 60 · mams,uso · unauffällig"])
NEU["zeilen"][0] = "RH 60 · mams,uso · unauffällig"
NEU["vorbefund"] = NEU["eintraege"][1].pop("vorbefund")
check("Senf mit CAS-Kürzeln (mams,uso) + Vorbefund oben → derselbe Vorschlag", vorschlag([MAMS, USO], NEU).text == t,
      vorschlag([MAMS, USO], NEU).text)

GETRENNT = copy.deepcopy(NEU)                 # je Kürzel ein eigener Senf-Block (senf-je-untersuchung)
GETRENNT["eintraege"][0].update(untersuchung="mams", titel={"mams": "Mammographie beidseits – Screening"},
                                zeilen=["RH 60 · mams · unauffällig"])
GETRENNT["eintraege"].insert(1, {"id": "f_000000000061", "status": "fertig", "zeit": "2026-12-15T10:00:01",
                                 "art": "Sono", "untersuchung": "uso", "befund": "unauffaellig",
                                 "titel": {"uso": "Mammasonographie beidseits"}, "zeilen": ["RH 60 · uso · unauffällig"]})
GETRENNT["zeilen"] = ["RH 60 · mams · unauffällig", "RH 60 · uso · unauffällig", NEU["zeilen"][1]]
tg = vorschlag([MAMS, USO], GETRENNT).text
check("Senf je Kürzel getrennt (mams, uso) → trotzdem EIN Mammo-Abschnitt, kein Gerüst", tg == t, tg)

OHNE_VB = copy.deepcopy(RH60)                 # VM übernimmt keinen Vorbefund (BI-RADS ≥ 3, Vara ≥ 76, wartet noch)
OHNE_VB["eintraege"][1].pop("vorbefund")
OHNE_VB["eintraege"][1]["zeilen"] = OHNE_VB["eintraege"][1]["zeilen"][:1]
tv = vorschlag([MAMS, USO], OHNE_VB).text
check("Mammo unauffällig OHNE Vorbefund → kein Gerüst, EIN Abschnitt, Prüfzeile „Befund bitte diktieren“ + Vara",
      titel(tv) == ["Mammographie beidseits und Mammasonographie beidseits"] and not any(s in tv for s in GERUEST)
      and "⚠ Prüfen: kein Vorbefund übernommen – Befund bitte diktieren" in tv and "Vara: neutral" in tv
      and "BI-RADS 1" not in tv, tv)

AUFF = {"v": 3, "nr": "20261215060", "status": "fertig", "befund": "auffaellig", "zeit": "2026-12-15T10:00:00",
        "eintraege": [{"id": "f_x", "status": "fertig", "art": "Mammo", "untersuchung": "Mammo", "befund": "auffaellig",
                       "zeilen": []},
                      {"id": "a_x", "status": "fertig", "art": "Abgleich", "befund": "",
                       "zeilen": ["Vara: suspekt (Score 82/100), Dichte ACR c"], "abgleich": []}],
        "zeilen": ["RH 60 · Mammo · Befund: Neue unscharf begrenzte Verdichtung rechts oben außen.",
                   "RH 60 · Mammo · Ergebnis: Suspekte Verdichtung rechts. BI-RADS 4.",
                   "Vara: suspekt (Score 82/100), Dichte ACR c"]}
ta = vorschlag([MAMS, USO], AUFF).text
check("Mammo auffällig (Senf „Mammo“, Vara 82) → Senf-Zeilen im EINEN Abschnitt, kein Gerüst, kein Vorbefund",
      titel(ta) == ["Mammographie beidseits und Mammasonographie beidseits"] and not any(s in ta for s in GERUEST)
      and "Neue unscharf begrenzte Verdichtung" in ta and ergebnis(ta) == ["Suspekte Verdichtung rechts. BI-RADS 4."]
      and "Vorbefund" not in ta, ta)

check("Mammo ohne Senf → kein Vorschlag (nie ein Normalgerüst)", vorschlag([MAMS, USO], None).text == "",
      vorschlag([MAMS, USO], None).text)
tl = vorschlag([MAMS, USO, LWS], RH60).text
check("Mammo + LWS → LWS-Gerüst bleibt, Mammo EIN Abschnitt mit Vorbefund",
      titel(tl)[0] == "Mammographie beidseits und Mammasonographie beidseits" and len(titel(tl)) == 2
      and "Lendenwirbelsäule" in titel(tl)[1] and "⚠ Prüfen: Vorbefund vom" in tl, tl)

# ───────────────────────────── Absätze der VM entpacken ─────────────────────────────
abs_, dat = K.vorbefund_absaetze([
    "Vorbefund vom 01.02.2023 übernommen – bitte prüfen",
    "Mammographie beidseits Inspektion und Palpation: Unauffällig. Mammographie: Beidseits keine Herde. Cutis zart. "
    "Ergebnis: Unauffälliger Befund. ACR B, BI-RADS 1"])
check("gepackte VM-Zeile → Absätze an „. Überschrift:“ getrennt, ACR/BI-RADS bleiben im Satz, Datum aus der Kopfzeile",
      abs_ == ["Inspektion und Palpation: Unauffällig.", "Mammographie: Beidseits keine Herde. Cutis zart.",
               "Ergebnis: Unauffälliger Befund. ACR B, BI-RADS 1"] and dat == "01.02.2023", abs_)
check("eigene Titelzeile der VM fällt weg, „Im Vergleich …:“ bleibt",
      K.vorbefund_absaetze(["Mammographie beidseits", "Im Vergleich zur Voraufnahme vom 01.02.2023:",
                            "Mammographie: Keine Herde."])[0]
      == ["Im Vergleich zur Voraufnahme vom 01.02.2023:", "Mammographie: Keine Herde."])
check("echte Überschrift „Mammographie beidseits: …“ bleibt unverändert",
      K.vorbefund_absaetze(["Mammographie beidseits: Keine Herde."])[0] == ["Mammographie beidseits: Keine Herde."])
check("VM-Titelzeile einer anderen Untersuchung („Röntgen des Thorax in 2 Ebenen“) fällt weg, „Im Vergleich …:“ + Überschrift getrennt",
      K.vorbefund_absaetze(["Vorbefund vom 01.02.2023 übernommen – bitte prüfen", "Röntgen des Thorax in 2 Ebenen",
                            "Im Vergleich zur Voraufnahme vom 01.02.2023: Inspektion und Palpation: Unauffällig."])[0]
      == ["Im Vergleich zur Voraufnahme vom 01.02.2023:", "Inspektion und Palpation: Unauffällig."])
check("VM-Titel vorn an einem Satz ohne Trenner („… beidseits Die Patientin …“) fällt weg, „Inspektion & Palpation“ erkannt",
      K.vorbefund_absaetze(["Mammographie beidseits und Mammasonographie beidseits Die Patientin kommt zur Kontrolle.",
                            "Inspektion & Palpation: Unauffällig."])[0]
      == ["Die Patientin kommt zur Kontrolle.", "Inspektion & Palpation: Unauffällig."]
      and K.vorbefund_absaetze(["Mammographie beidseits – Screening und Mammasonographie beidseits Inspektion & Palpation: "
                                "Unauffällig."])[0] == ["Inspektion & Palpation: Unauffällig."])
check("Leiste liest Hausform „ACR: 22 BIRADS: 22“ (re/li gleich) als ACR B / BI-RADS 2, nicht die Vara-Dichte",
      K.werte_lesen("## M\n\n## Befund\nVara: neutral, Dichte ACR d\n\n## Ergebnis\nUnauffällig. ACR: 22 BIRADS: 22")
      == {"acr": "B", "birads": "2"})
check("Vorbefund-Feld: oben oder im Abgleich-Eintrag", K.vorbefund_ablage(RH60) == VB and K.vorbefund_ablage(NEU) == VB
      and K.vorbefund_ablage({}) == {})

# ───────────────────────────── Kontext.vorbefund_mammo (kp: aus) im Kompakt-Weg ─────────────────────────────
VB_CAS = {"mammo": True, "datum": "2024-11-04", "text": "Mammographie: Keine Herde.\nErgebnis: Unauffällig. BI-RADS 1",
          "werte": {"birads": "1"}}
check("Kontext.vorbefund_mammo wirkt im Kompakt-Vorschlag nicht (Vorbefund kommt nur über den Senf der VM)",
      vorschlag([MAMS, USO], RH60, vorbefund_mammo=False, vb=VB_CAS).text
      == vorschlag([MAMS, USO], RH60, vorbefund_mammo=True, vb=VB_CAS).text == t)

print(f"\n{'❌ ' + str(fails) + ' FAIL' if fails else '✅ alle grün'}")
sys.exit(1 if fails else 0)
