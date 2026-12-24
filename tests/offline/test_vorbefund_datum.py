"""Gate kaiscribe-vorbefund-datum-mammo-n1 (Georg 11.12.2026, Übung RH1 Tag 09.12.): Datum der Voruntersuchung + Mammo aus
dem Vorbefund. Alle Texte synthetisch/anonym (eigene Texte, keine Patientendaten). Die KI ist eine Attrappe – geprüft wird
die deterministische Kette NACH der KI (source_code/voruntersuchung.py, pipeline._vorbefund) und dass der Vorbefund nie im
Prompt steht.
Aufruf: /usr/bin/python3 tests/offline/test_vorbefund_datum.py"""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
sys.path.insert(0, str(ROOT / "tools" / "uebung"))
import cas_vorlagen as cv  # noqa: E402
import pipeline as pl  # noqa: E402
import voruntersuchung as vbf  # noqa: E402

T = json.loads((ROOT / "templates.json").read_text(encoding="utf-8"))
fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else detail)
    fails += 0 if ok else 1


PROMPTS = []


def ctx(antwort, leistungen=None, vorbefund=None, mammo=True):
    def llm(p):
        PROMPTS.append(p)
        return antwort if isinstance(antwort, str) else antwort.pop(0)
    return pl.Kontext(templates=T, display_names=[v.get("display_name", "") for v in T.values()],
                      prompt="{transcription}\n{template}", llm=llm, log=lambda *a, **k: None,
                      cas=cv.CasHinweis(leistungen, T) if leistungen else None, vorbefund=vorbefund,
                      leistungen=leistungen, vorbefund_mammo=mammo)


# ───────────────────────── Teil 1: Datum ─────────────────────────
L_HWS = [{"kurz": "HWS", "text": "HWS 2 Ebenen", "vorlage": "halswirbelsäule_in_2_ebenen", "modalitaet": "Röntgen"}]
VB_HWS = {"nr": "20231205001", "datum": "2023-12-05", "untersuchung": "HWS 2 Ebenen", "text": "HWS: Osteochondrose C5/6."}
KI_HWS = ("## Halswirbelsäule in 2 Ebenen\n\n## Befund\nUnverändert zur Voruntersuchung Osteochondrose C5/6 mit ventralen "
          "Spondylophyten.\n\n## Ergebnis\nUnveränderte Osteochondrose C5/6 im Vergleich zur Voruntersuchung.")
e = pl.befund_aus_diktat("Röntgen HWS. Unverändert zur Voruntersuchung Osteochondrose C5/6 mit ventralen Spondylophyten.",
                         ctx(KI_HWS, L_HWS, VB_HWS))
check("Rö HWS „unverändert zur Voruntersuchung“ → Datum im Befund",
      "Unverändert zur Voruntersuchung vom 05.12.2023 Osteochondrose" in e.report, e.report)
check("Rö HWS → Datum auch im Ergebnis", "im Vergleich zur Voruntersuchung vom 05.12.2023." in e.report, e.report)
check("Rö HWS → keine Prüfzeile Datum", not any("Datum der Voruntersuchung" in h for h in e.cas_hinweise), e.cas_hinweise)
check("Vorbefund-Text geht nie an die KI", not any("Osteochondrose C5/6." in p and "HWS:" in p for p in PROMPTS))

# Diktiertes Datum gilt immer
KI_D = KI_HWS.replace("Unverändert zur Voruntersuchung", "Unverändert zur Voruntersuchung vom 03.04.2021") \
    .replace("im Vergleich zur Voruntersuchung.", "im Vergleich zur Voruntersuchung.")
e = pl.befund_aus_diktat("Röntgen HWS. Unverändert zur Voruntersuchung vom 3.4.2021 Osteochondrose C5/6.",
                         ctx(KI_D, L_HWS, VB_HWS))
check("Diktiertes Datum bleibt, kein zweites Datum", "03.04.2021" in e.report and "05.12.2023" not in e.report, e.report)

# Sono ohne Vorbefund → Prüfzeile, nichts geraten
L_SONO = [{"kurz": "SOSCH", "text": "Sonographie der Schulter re.", "vorlage": "sonographie_schulter", "modalitaet": "Sono",
           "seite": "rechts"}]
KI_SONO = ("## Sonographie der Schulter rechts\n\n## Befund\nIm Vergleich zur Voruntersuchung größenregrediente Bursitis "
           "subacromialis.\n\n## Ergebnis\nRegrediente Bursitis subacromialis.")
e = pl.befund_aus_diktat("Sono Schulter rechts. Im Vergleich zur Voruntersuchung größenregrediente Bursitis subacromialis.",
                         ctx(KI_SONO, L_SONO, None))
check("Sono ohne Vorbefund → Prüfzeile", vbf.PRUEF_DATUM in e.cas_hinweise, e.cas_hinweise)
check("Sono ohne Vorbefund → kein Datum erfunden", "vom " not in e.report, e.report)

# Platzhalter der KI „vom [Datum]“ → Datum bzw. „…“ + nur EINE Prüfzeile
KI_PH = KI_HWS.replace("Unverändert zur Voruntersuchung Osteochondrose", "Vergleich zur Voruntersuchung vom [Datum]: Osteochondrose")
e = pl.befund_aus_diktat("Röntgen HWS. Unverändert zur Voruntersuchung Osteochondrose C5/6.", ctx(KI_PH, L_HWS, VB_HWS))
check("Platzhalter [Datum] → Vorbefund-Datum", "Voruntersuchung vom 05.12.2023: Osteochondrose" in e.report
      and "[Datum]" not in e.report and not any("Platzhalter" in h for h in e.cas_hinweise), (e.report, e.cas_hinweise))
e = pl.befund_aus_diktat("Röntgen HWS. Unverändert zur Voruntersuchung Osteochondrose C5/6.", ctx(KI_PH, L_HWS, None))
check("Platzhalter ohne Vorbefund → „…“ + Prüfzeile Datum (keine zweite Platzhalter-Zeile)",
      "Voruntersuchung vom …:" in e.report and vbf.PRUEF_DATUM in e.cas_hinweise
      and not any("Platzhalter" in h for h in e.cas_hinweise), (e.report, e.cas_hinweise))

# andere Region/Seite → Prüfzeile
VB_LWS = {"nr": "20220101002", "datum": "2022-01-01", "untersuchung": "LWS 2 Ebenen", "text": "LWS: unauffällig."}
e = pl.befund_aus_diktat("Röntgen HWS. Unverändert zur Voruntersuchung Osteochondrose C5/6.", ctx(KI_HWS, L_HWS, VB_LWS))
check("Vorbefund andere Region → kein Datum, Prüfzeile",
      "2022" not in e.report and vbf.PRUEF_DATUM in e.cas_hinweise, (e.report, e.cas_hinweise))
L_KNIE = [{"kurz": "KNRE", "text": "Kniegelenk re. 2 Ebenen", "vorlage": "kniegelenk_in_2_ebenen", "seite": "rechts"}]
VB_KNIE_LI = {"nr": "x", "datum": "2024-02-02", "untersuchung": "Kniegelenk li. 2 Ebenen", "text": "Knie links: Gonarthrose."}
KI_KNIE = ("## Kniegelenk rechts in 2 Ebenen\n\n## Befund\nIm Vergleich zur Voraufnahme zunehmende Gonarthrose.\n\n## Ergebnis\n"
           "Zunehmende Gonarthrose rechts.")
e = pl.befund_aus_diktat("Knie rechts. Im Vergleich zur Voraufnahme zunehmende Gonarthrose.", ctx(KI_KNIE, L_KNIE, VB_KNIE_LI))
check("Vorbefund andere Seite → kein Datum, Prüfzeile", "2024" not in e.report and vbf.PRUEF_DATUM in e.cas_hinweise,
      (e.report, e.cas_hinweise))

# Kombi: je Abschnitt (HWS hat Vorbefund, LWS nicht)
L_KOMBI = L_HWS + [{"kurz": "LWS", "text": "LWS 2 Ebenen", "vorlage": "lendenwirbelsäule_in_2_ebenen", "modalitaet": "Röntgen"}]
KI_LWS = ("## Lendenwirbelsäule in 2 Ebenen\n\n## Befund\nIm Vergleich zur Voruntersuchung zunehmende Osteochondrose L4/5.\n\n"
          "## Ergebnis\nZunehmende Osteochondrose L4/5.")
e = pl.befund_aus_diktat("HWS: Unverändert zur Voruntersuchung Osteochondrose C5/6. LWS: Im Vergleich zur Voruntersuchung "
                         "zunehmende Osteochondrose L4/5.", ctx([KI_HWS, KI_LWS], L_KOMBI, VB_HWS))
hws, _, lws = e.report.partition("## Lendenwirbelsäule")
# Kanban #770: die Brücke nennt je Leistung ein eigenes Datum → jeder Abschnitt bekommt seines, keine Prüfzeile
VB_JE = dict(VB_HWS, je_leistung=[{"kurz": "HWS", "untersuchung": "", "datum": "2023-12-05", "nr": "20231205001"},
                                  {"kurz": "LWS", "untersuchung": "LWS 2 Ebenen", "datum": "2021-03-04", "nr": "20210304002"}])
e2 = pl.befund_aus_diktat("HWS: Unverändert zur Voruntersuchung Osteochondrose C5/6. LWS: Im Vergleich zur Voruntersuchung "
                          "zunehmende Osteochondrose L4/5.", ctx([KI_HWS, KI_LWS], L_KOMBI, VB_JE))
h2, _, l2 = e2.report.partition("## Lendenwirbelsäule")
check("Kombi je Leistung: HWS 05.12.2023, LWS 04.03.2021, keine Prüfzeile", "05.12.2023" in h2 and "04.03.2021" in l2
      and "05.12.2023" not in l2 and not any(vbf.PRUEF_DATUM in h for h in e2.cas_hinweise), (e2.report, e2.cas_hinweise))
check("Kombi: HWS-Abschnitt bekommt das Datum", "Voruntersuchung vom 05.12.2023" in hws, e.report)
check("Kombi: LWS-Abschnitt kein fremdes Datum", "05.12.2023" not in lws, e.report)
check("Kombi: Prüfzeile nur für LWS", any(h.startswith("Lendenwirbelsäule") and vbf.PRUEF_DATUM in h for h in e.cas_hinweise)
      and not any(h.startswith("Halswirbelsäule") for h in e.cas_hinweise if vbf.PRUEF_DATUM in h), e.cas_hinweise)

# ohne Bezug auf eine Voruntersuchung: bit-gleich; Verneinung zählt nicht
KI_N = "## Halswirbelsäule in 2 Ebenen\n\n## Befund\nOsteochondrose C5/6.\n\n## Ergebnis\nOsteochondrose C5/6."
e0 = pl.befund_aus_diktat("Röntgen HWS. Osteochondrose C5/6.", ctx(KI_N, L_HWS, None))
e1 = pl.befund_aus_diktat("Röntgen HWS. Osteochondrose C5/6.", ctx(KI_N, L_HWS, VB_HWS))
check("ohne Voruntersuchung im Diktat: bit-gleich", e0.report == e1.report and e0.cas_hinweise == e1.cas_hinweise)
KI_V = KI_N.replace("Osteochondrose C5/6.\n\n## Ergebnis", "Osteochondrose C5/6. Keine Voruntersuchung vorliegend.\n\n## Ergebnis")
e = pl.befund_aus_diktat("Röntgen HWS. Osteochondrose C5/6. Keine Voruntersuchung vorliegend.", ctx(KI_V, L_HWS, VB_HWS))
check("„Keine Voruntersuchung vorliegend“ → kein Datum, keine Prüfzeile",
      "05.12.2023" not in e.report and vbf.PRUEF_DATUM not in e.cas_hinweise, (e.report, e.cas_hinweise))
r, h = vbf.datum_einsetzen("## X\n\n## Befund\nIm Vergleich zur Voruntersuchung nicht wesentlich verändert.\n\n## Ergebnis\nStabil.",
                           "im Vergleich zur Voruntersuchung nicht wesentlich verändert", VB_HWS, L_HWS,
                           ["halswirbelsäule_in_2_ebenen"], T)
check("„… nicht wesentlich verändert“ ist keine Verneinung → Datum", "Voruntersuchung vom 05.12.2023 nicht" in r, r)
r, h = vbf.datum_einsetzen("## X\n\n## Befund\nIm Vergleich zu den Voruntersuchungen progredient.\n\n## Ergebnis\nProgredient.",
                           "im Vergleich zu den Voruntersuchungen progredient", VB_HWS, L_HWS,
                           ["halswirbelsäule_in_2_ebenen"], T)
check("Mehrzahl „den Voruntersuchungen“ → nicht raten, Prüfzeile", "05.12.2023" not in r and vbf.PRUEF_DATUM in h, (r, h))
r, h = vbf.datum_einsetzen(KI_HWS.replace("Unverändert zur Voruntersuchung", "Unverändert zur Voruntersuchung vor 3 Jahren"),
                           "unverändert zur Voruntersuchung vor 3 Jahren", VB_HWS, L_HWS, ["halswirbelsäule_in_2_ebenen"], T)
check("„vor 3 Jahren“ diktiert → bleibt", "05.12.2023" not in r and not h, (r, h))

# Restructure: Datum auch dort (Teil 1)
e = pl.befund_umbauen(KI_HWS, "", ctx(KI_HWS, L_HWS, VB_HWS))
check("Restructure: Datum eingesetzt", "Voruntersuchung vom 05.12.2023" in e.report, e.report)

# ───────────────────────── Teil 2: Mammographie ─────────────────────────
VB_TEXT = """Mammographie beidseits – Screening

Inspektion und Palpation: Unauffällig, Axillen frei.

Mammographie: Verglichen zur Voruntersuchung vom 07.12.2022 beidseits unverändert vereinzelte insuspekte Verkalkungen. Involutiver Drüsenkörper. Cutis und Subcutis unauffällig.

Sonographie: Keine suspekten mammären oder axillären Veränderungen.

Ergebnis:
Mastopathie mit insuspekten Verkalkungen.
ACR: B
BIRADS: 2

Verlaufskontrolle bei unverändertem klinischem Befund nach den Vorgaben des österreichischen Brustkrebsfrüherkennungsprogrammes in zwei Jahren empfehlenswert.

Ihr Befund ist unauffällig. Your findings are normal.

Erstbefunder:		Zweitbefunder:
Dr. Erst Befunder		Dr. Zweit Befunder"""
VB_M = {"nr": "20241205003", "datum": "2024-12-05", "untersuchung": "Mammographie Screening", "text": VB_TEXT, "mammo": True,
        "werte": {"acr": "B", "birads": "2"}}
L_M = [{"kurz": "MAMS", "text": "Mammographie Screening", "vorlage": "mammographie_beidseits", "mammo": "screening"},
       {"kurz": "MASO", "text": "Mammasonographie beidseits", "vorlage": "mammasonographie_beidseits", "modalitaet": "Sono"}]
TB = T["mammographie_beidseits"]["body"].split("\n")
KI_M = ("## Mammographie beidseits – Screening\n\n## Befund\n" + TB[2] + "\n\n" + TB[4] + "\n\nSonographie: Rechts bei 10 Uhr "
        "neue einfache Zyste von 6 mm.\n\n## Ergebnis\n1. Befundänderung im Vergleich zur Voruntersuchung.\n"
        "2. Neue einfache Zyste rechts.\nBI-RADS 2 beidseits.")
D_M = ("Mammographie und Sonographie. Im Vergleich zur Voruntersuchung Befundänderung. Sonographie rechts bei 10 Uhr neue "
       "einfache Zyste 6 mm. BI-RADS 2.")
PROMPTS.clear()
e = pl.befund_aus_diktat(D_M, ctx(KI_M, L_M, VB_M))
R = e.report
check("Mammo: Mammographie-Teil wörtlich aus dem Vorbefund, altes Vergleichsdatum → 05.12.2024",
      "Mammographie: Verglichen zur Voruntersuchung vom 05.12.2024 beidseits unverändert vereinzelte insuspekte "
      "Verkalkungen. Involutiver Drüsenkörper. Cutis und Subcutis unauffällig." in R and "07.12.2022" not in R, R)
check("Mammo: Inspektion wörtlich aus dem Vorbefund", "Inspektion und Palpation: Unauffällig, Axillen frei." in R, R)
check("Mammo: nur der diktierte Sono-Satz ist neu", "Sonographie: Rechts bei 10 Uhr neue einfache Zyste von 6 mm." in R
      and "Keine suspekten mammären" not in R, R)
check("Mammo: Normaltext der Vorlage nicht im Befund", "Symmetrisches Drüsenparenchym" not in R, R)
check("Mammo: Datum im Ergebnis (Teil 1)", "Befundänderung im Vergleich zur Voruntersuchung vom 05.12.2024." in R, R)
check("Mammo: Ergebnis nummeriert, kein loses „beidseits.“", "1. Befundänderung" in R and "2. Neue einfache Zyste" in R
      and "\nbeidseits." not in R, R)
check("Mammo: BI-RADS diktiert (2), ACR aus dem Vorbefund", "BIRADS: 2" in R and "ACR: B" in R, R)
check("Mammo: ACR-Übernahme mit „bitte prüfen“", any(h.startswith("ACR aus dem Vorbefund vom 05.12.2024") for h in e.cas_hinweise),
      e.cas_hinweise)
check("Mammo: Übernahme nie still – Prüfzeile", any(h.startswith("Mammographie: Vorbefund vom 05.12.2024 übernommen")
                                                     and h.endswith("bitte prüfen") for h in e.cas_hinweise), e.cas_hinweise)
check("Mammo: ohne Gruß, Befunder, Sprachzeilen", all(x not in R for x in ("Befunder", "Your findings", "Ihr Befund ist")), R)
check("Mammo: Kontrollsatz des Vorbefunds bleibt (BI-RADS gleich, nichts anderes diktiert)",
      "Verlaufskontrolle bei unverändertem klinischem Befund" in R, R)
check("Mammo + diktierte Sono: keine Prüfzeile „Mammasonographie … nicht diktiert“",
      not any("Mammasonographie" in h and "nicht diktiert" in h for h in e.cas_hinweise), e.cas_hinweise)
check("Mammo: Vorbefund geht nie an die KI", PROMPTS and not any("Involutiver Drüsenkörper" in p for p in PROMPTS))

# Mammo-Diktat mit eigenem Datum → bleibt
KI_MD = KI_M.replace("Befundänderung im Vergleich zur Voruntersuchung.", "Befundänderung im Vergleich zur Voruntersuchung vom 01.06.2023.")
e = pl.befund_aus_diktat(D_M.replace("Voruntersuchung Befundänderung", "Voruntersuchung vom 1.6.2023 Befundänderung"),
                         ctx(KI_MD, L_M, VB_M))
check("Mammo-Diktat mit eigenem Datum → bleibt", "Voruntersuchung vom 01.06.2023." in e.report
      and "Voruntersuchung vom 05.12.2024." not in e.report.split("## Ergebnis")[1], e.report)

# kp: Maske bleibt – keine Übernahme in der Befundkette, nur das Datum
e = pl.befund_aus_diktat(D_M, ctx(KI_M, L_M, VB_M, mammo=False))
check("kp: keine Mammo-Übernahme (Peters Maske unverändert)", "Involutiver Drüsenkörper" not in e.report
      and "Symmetrisches Drüsenparenchym" in e.report, e.report)
check("kp: Datum trotzdem", "Voruntersuchung vom 05.12.2024." in e.report, e.report)

# „unverändert“ diktiert → Vergleichssatz wie die Maske; Ergebnis/BI-RADS aus dem Vorbefund mit Prüfzeile
KI_U = ("## Mammographie beidseits – Screening\n\n## Befund\n" + TB[2] + "\n\nMammographie: Unverändert zur Voruntersuchung.\n\n"
        "Sonographie: Unverändert.\n\n## Ergebnis\nUnauffälliger Befund. BI-RADS 1 beidseits.")
e = pl.befund_aus_diktat("Mammographie und Sonographie unverändert zur Voruntersuchung.", ctx(KI_U, L_M, VB_M))
R = e.report
check("„unverändert“: Mammographie = Vorbefund mit Datum 05.12.2024", "Verglichen zur Voruntersuchung vom 05.12.2024 beidseits "
      "unverändert vereinzelte insuspekte Verkalkungen" in R, R)
check("„unverändert“: Sonographie = Vergleichssatz", "Sonographie: Verglichen mit 05.12.2024 weiterhin keine suspekten" in R, R)
check("„unverändert“: Ergebnis + Werte aus dem Vorbefund (nicht „BI-RADS 1“ der Vorlage)",
      "Mastopathie mit insuspekten Verkalkungen." in R and "BIRADS: 2" in R and "BI-RADS 1" not in R, R)
check("„unverändert“: ACR und BIRADS mit „bitte prüfen“", any(h.startswith("ACR und BIRADS aus dem Vorbefund") for h in e.cas_hinweise),
      e.cas_hinweise)

# Widerspruch: neues BI-RADS diktiert → Ergebnis aus dem Diktat
KI_B = KI_M.replace("BI-RADS 2 beidseits.", "BI-RADS 3 rechts.")
e = pl.befund_aus_diktat(D_M.replace("BI-RADS 2", "BI-RADS 3"), ctx(KI_B, L_M, VB_M))
check("BI-RADS anders diktiert → Diktat gilt, kein Kontrollsatz des Vorbefunds",
      "BIRADS: 3" in e.report and "Mastopathie" not in e.report and "Verlaufskontrolle" not in e.report, e.report)

# Ausnahme: Vorbefund BI-RADS 3 / Brief ≠ Doppelbefundung → keine Übernahme
VB_3 = dict(VB_M, werte={"acr": "B", "birads": "3"}, text=VB_TEXT.replace("BIRADS: 2", "BIRADS: 3"))
e = pl.befund_aus_diktat(D_M, ctx(KI_M, L_M, VB_3))
check("Vorbefund BI-RADS 3 → keine Übernahme, Prüfzeile", "Involutiver Drüsenkörper" not in e.report
      and any("BI-RADS 3" in h and "nicht übernommen" in h for h in e.cas_hinweise), (e.report, e.cas_hinweise))
VB_X = dict(VB_M, werte={"acr": "B", "birads": "1"})
e = pl.befund_aus_diktat(D_M, ctx(KI_M, L_M, VB_X))
check("Brief BI-RADS ≠ Doppelbefundung → keine Übernahme, Prüfzeile", "Involutiver Drüsenkörper" not in e.report
      and any("Doppelbefundung" in h for h in e.cas_hinweise), e.cas_hinweise)

# keine Sono heute → Sono-Teil des Vorbefunds fällt weg
L_M1 = L_M[:1]
KI_M1 = ("## Mammographie beidseits – Screening\n\n## Befund\n" + TB[2] + "\n\n" + TB[4] + "\n\n## Ergebnis\n"
         "Unauffälliger Befund. BI-RADS 1 beidseits.")
e = pl.befund_aus_diktat("Mammographie Screening unauffällig.", ctx(KI_M1, L_M1, VB_M))
check("ohne Sono heute: kein Sono-Teil aus dem Vorbefund", "Sonographie" not in e.report and "Involutiver" in e.report, e.report)

# ───────────────────────── Übung: dieselbe Kette mit Vorbefund ─────────────────────────
import befund_kette as BK  # noqa: E402
f = BK.Fassung(str(ROOT / "source_code"))
erg = f.befund("Röntgen HWS. Unverändert zur Voruntersuchung Osteochondrose C5/6 mit ventralen Spondylophyten.", L_HWS,
               vorbefund={"datum": "2023-12-05", "kurz": "HWS", "text": "HWS: Osteochondrose C5/6."}, kuerzel="rg")
ant = {p["id"]: KI_HWS for p in erg.get("prompts") or []}
erg = f.befund("Röntgen HWS. Unverändert zur Voruntersuchung Osteochondrose C5/6 mit ventralen Spondylophyten.", L_HWS,
               antworten=ant, vorbefund={"datum": "2023-12-05", "kurz": "HWS", "text": "HWS: Osteochondrose C5/6."}, kuerzel="rg")
check("Übung (Fassung = source_code): Datum der Voruntersuchung", erg.get("fertig") and "vom 05.12.2023" in erg["report"], erg)

# ───────── kaiscribe-rh58-mammo-vb-fehlt-n1 (RH58/RH74 18.12.2026): nie stumm, Mamma-Leistung zählt, Sitzung nachtragen ─────────
VB58 = ("Inspektion und Palpation: Unauffällig.\n\nMammographie: Vergleich mit einer Untersuchung Dezember 24. Keine "
        "Befundänderung. Regelrecht strukturiertes Mammaparenchym.\n\nErgebnis:\nUnauffällig.\nACR: C\nBIRADS: 1")
check("RH58: Vorbefund mit Untersuchung „Ultraschall der Mamma“ + Brief mit Mammographie-Feld = Mammo",
      vbf.ist_mammo({"untersuchung": "Ultraschall der Mamma", "kurz": "usmo", "text": VB58}))
check("RH58: Kürzel mam4 + Mammographie-Feld = Mammo", vbf.ist_mammo({"untersuchung": "Kontrolle", "kurz": "mam4", "text": VB58}))
check("RH58: Knie-Vorbefund ohne Mammographie-Feld bleibt keine Mammo",
      not vbf.ist_mammo({"untersuchung": "Kniegelenk re.", "kurz": "knie2r", "text": "Befund: Keine Fraktur."}))
gr = [vbf.mammo_geruest(v, [], {})[3] for v in (None, {"text": " "}, {"untersuchung": "Kniegelenk re.", "text": "Keine Fraktur."})]
check("RH58: „kein Vorbefund übernommen“ nennt immer einen Grund", all(gr) and gr[0] == "kein Vorbefund vorhanden"
      and gr[1] == "Vorbefund-Brief leer" and "keine Mammographie" in gr[2], gr)
b, _e, ok, _g = vbf.mammo_geruest({"datum": "2025-11-26", "untersuchung": "Ultraschall der Mamma", "kurz": "usmo",
                                   "werte": {"acr": "C", "birads": "1"}, "text": VB58}, [], {})
check("RH58: Doppelbefund über die Sono-Leistung → Vorbefund übernommen", ok and "Regelrecht strukturiertes" in "\n".join(b), b)
import nb_sitzung as nbs  # noqa: E402
s_ = nbs.Sitzung("## Kniegelenk rechts\n\n## Befund\nKeine Fraktur.", {}, kuerzel="rg", nr="1")
st0 = s_.start()
check("Sitzung: Vorbefund nachtragen ohne Ereignis/ohne neues Gerüst → kein neuer Stand, aber gemerkt",
      s_.vorbefund_nachtragen({"text": "x"}, None, st0.text) is None and s_.vorbefund == {"text": "x"})
s_ = nbs.Sitzung("## Kniegelenk rechts\n\n## Befund\nKeine Fraktur.", {}, kuerzel="rg", nr="1")
s_.start()
check("Sitzung: Feld von Hand geändert → Gerüst bleibt, kein neuer Stand",
      s_.vorbefund_nachtragen({"text": "x"}, "## Neu\n\n## Befund\nY.", "von Hand") is None and "Keine Fraktur" in s_.intern)
check("Sitzung: Vorbefund schon da → nichts", s_.vorbefund_nachtragen({"text": "y"}, None, "") is None
      and s_.vorbefund == {"text": "x"})

print()
print("FEHLER:", fails) if fails else print("ALLE GRÜN")
sys.exit(1 if fails else 0)
