"""Gate kaiscribe-unsichere-diagnosen-n1 (Georg Riegler 28.12.2026 14:17–17:08): Form der Diagnose im Ergebnis – was die Soll-Fälle UD-…
nicht zeigen: Zuordnung vollständig, Beugung, anders Diktiertes, Antworten des Modells, Vorbefund/Hand/Streichen, jüngere Zeile der
Wortlautliste, kp/Ordi unverändert. Erfundene Diktate, kein Modell.
Aufruf: python3 tests/offline/test_diagnose_form.py"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/uebung"))
import befund_kette as BK  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else str(detail)[:900])
    fails += (not ok)


F = BK.fassung(str(ROOT / "source_code"))
LEER = {"arzt": "rg", "texte": [], "regeln": [], "hoerfehler": []}
TH, AB, BE, WE = "thorax_in_2_ebenen", "sonografie_abdomen_komplett", "beckenübersicht_stehend", "sonografie_weichteile"


def befund(t, v=TH, q=LEER, k="rg", **kw):
    ev = [{"art": "diktat", "text": x} for x in ([t] if isinstance(t, str) else t)]
    ls = [{"kurz": "x", "text": v.replace("_", " "), "appc": "", "modalitaet": "", "seite": None, "vorlage": v, "ohne_vorlage": False, "bekannt": True}]
    return F.nur_befund(ev, ls, None, kuerzel=k, texte=q, **kw)


erg = lambda t: t.split("## Ergebnis")[1].strip() if "## Ergebnis" in t else None  # noqa: E731
teil1 = lambda t: t.split("## Ergebnis")[0]  # noqa: E731

GRUPPEN = {
    "A": ["pneumonie", "tuberkulose", "sarkoidose", "lungenfibrose", "silikose", "perikarderguss", "stauung", "bronchitis", "sakroiliitis", "bechterew", "arthritis", "gicht",
          "osteomyelitis", "spondylodiszitis", "hueftkopfnekrose", "forestier", "chondrokalzinose", "cholezystitis", "appendizitis", "thyreoiditis", "leberzirrhose", "vaskulitis",
          "refluxoesophagitis", "partialruptur", "achalasie", "pankreatitis", "divertikulitis", "ansatztendinose"],
    "B": ["lungenmetastasen", "bronchuskarzinom", "nierentumor", "knochenmetastasen", "knochentumor"],
    "C": ["mediastinaltumor", "leberhaemangiom", "lebermetastasen", "angiomyolipom", "crps"],
    "D": ["gallenblasenpolyp", "inguinalhernie", "lipom", "pronator", "tos", "neurom", "paget", "stressfraktur", "scheuermann"]}

with F._eingesetzt():
    import befund_texte as bt
    import diagnose_form as df
    check("A Zuordnung vollständig, je Diagnose genau eine Gruppe", {g: sorted({d.id for d in df.TABELLE if d.gruppe == g}) for g in "ABCD"} == {g: sorted(x) for g, x in GRUPPEN.items()},
          {g: {d.id for d in df.TABELLE if d.gruppe == g} ^ set(x) for g, x in GRUPPEN.items()})

    # ── Beugung: Text in der Form seiner Gruppe ──
    def f1(s, titel="Thorax"):
        f = df.funde(s, titel)
        return df.form(f[0], f[0].d.gruppe) if f else ""
    for s, titel, soll in (
            ("Geringe Sakroiliitis rechts", "Becken", "Bild wie bei geringer Sakroiliitis rechts"),
            ("Eine geringe Sakroiliitis rechts", "Becken", "Bild wie bei einer geringen Sakroiliitis rechts"),
            ("Gering- bis mäßiggradige Sakroiliitis", "Becken", "Bild wie bei gering- bis mäßiggradiger Sakroiliitis"),
            ("Großer Perikarderguss", "Thorax", "Bild wie bei großem Perikarderguss"),
            ("Virale Pneumonie", "Thorax", "Bild wie bei viraler Pneumonie"),
            ("Partialrupturen der Supraspinatussehne", "Sonographie der Schulter", "Bild wie bei Partialrupturen der Supraspinatussehne"),
            ("Ein kleiner Nierentumor links", "Abdomen", "Suspekt auf das Vorliegen eines kleinen Nierentumors links"),
            ("Tumor der linken Niere", "Abdomen", "Suspekt auf das Vorliegen eines Tumors der linken Niere"),
            ("Multiple Nierentumore", "Abdomen", "Suspekt auf das Vorliegen von multiplen Nierentumoren"),
            ("4 cm großes Bronchuskarzinom rechts", "Thorax", "Suspekt auf das Vorliegen eines 4 cm großen Bronchuskarzinoms rechts"),
            ("Im rechten Unterlappen großes Bronchuskarzinom", "Thorax", "Suspekt auf das Vorliegen eines großen Bronchuskarzinoms im rechten Unterlappen"),
            ("Ossäre Metastase im Os ilium", "Becken", "Suspekt auf das Vorliegen einer ossären Metastase im Os ilium"),
            ("Metastasen in der Leber", "Abdomen", "Kompatibel mit Metastasen in der Leber"),
            ("Einzelne Lebermetastase", "Abdomen", "Kompatibel mit einer einzelnen Lebermetastase"),
            ("Mediastinale Tumore", "Thorax", "Kompatibel mit mediastinalen Tumoren"),
            ("Morbus Sudeck links", "Hand", "Kompatibel mit CRPS (Morbus Sudeck) links"),
            ("CRPS (Morbus Sudeck) links", "Hand", "Kompatibel mit CRPS (Morbus Sudeck) links"),
            ("Pneumonie", "Thorax", ""), ("Metastasen", "Thorax", ""), ("Warthin-Tumor", "Hals", ""), ("Arthritis", "Hand", ""), ("Partialruptur des Musculus gastrocnemius", "Sonographie", ""),
            ("Partialruptur der Achillessehne", "MR", ""), ("Gichttophus", "Fuß", ""), ("Bronchitiszeichen", "Thorax", ""), ("Stauungszeichen", "Thorax", "")):
        check(f"B {s}", f1(s, titel) == soll, f1(s, titel))
    check("B2 unklare Wortfolge wird nicht geraten", f1("Pleuraerguss mit Lungenmetastasen") is None)

    # ── wie diktiert? ──
    def g1(s, titel="Thorax"):
        return [df.gesagt(s, f) for f in df.funde(s, titel)]
    for s, soll in (("Sarkoidose.", ["schlicht"]), ("Verdichtungen wie bei Sarkoidose.", ["wie"]), ("V. a. Sarkoidose.", ["anders"]), ("V.a. Sarkoidose.", ["anders"]),
                    ("DD Sarkoidose, Tuberkulose.", ["anders"] * 2), ("Kein Hinweis auf Sarkoidose, Tuberkulose.", ["anders"] * 2), ("Kein Pleuraerguss, Sarkoidose.", ["schlicht"]),
                    ("Zustand nach Tuberkulose, Sarkoidose.", ["anders", "schlicht"]), ("Sarkoidose, histologisch gesicherte Tuberkulose.", ["schlicht", "anders"]),
                    ("Vorbekannte Sarkoidose.", ["anders"]), ("Sarkoidose nicht ausgeschlossen.", ["anders"]), ("Am ehesten Sarkoidose.", ["anders"]), ("Abgeheilte Tuberkulose.", ["anders"]),
                    ("Unveränderte Sarkoidose.", ["anders"]), ("Progrediente Lungenfibrose.", ["anders"]), ("Veränderungen bei Sarkoidose.", ["anders"]), ("Im Sinne einer Sarkoidose.", ["anders"]),
                    ("Status post Tuberkulose.", ["anders"]), ("Ohne Zeichen einer Sarkoidose.", ["anders"]), ("Keine Verdichtungen wie bei Sarkoidose.", ["anders"]),
                    ("Verdichtungen wie bei bekannter Sarkoidose.", ["anders"]), ("Differentialdiagnostisch Sarkoidose.", ["anders"])):
        check(f"C {s}", g1(s) == soll, g1(s))

    # ── Schlussregel allein: Antworten des Modells, Vorbefund, Hand, Streichen ──
    def lauf(e, dikt, b="Lunge.", intern="", titel="Thorax in 2 Ebenen", q=LEER, **kw):
        bt.QUELLE.set(q)
        try:
            t, neu, h = df.anwenden(f"## {titel}\n\n## Befund\n{b}\n\n## Ergebnis\n{e}", dikt, intern, **kw)
        finally:
            bt.QUELLE.set(None)
        return t.split("## Ergebnis\n")[1], t.split("## Befund\n")[1].split("\n\n## Erg")[0], h
    W = "Fleckige Verdichtungen beidseits wie bei Sarkoidose."
    check("D1 Modell hat „wie bei“ im Befund schon weggelassen", lauf(W, [W], "Fleckige Verdichtungen beidseits.")[:2] == ("Bild wie bei Sarkoidose.", "Fleckige Verdichtungen beidseits."), lauf(W, [W], "Fleckige Verdichtungen beidseits."))
    check("D2 Modell schreibt nur die Diagnose → „Bild wie bei“, weil so diktiert", lauf("Sarkoidose.", [W])[0] == "Bild wie bei Sarkoidose.", lauf("Sarkoidose.", [W]))
    check("D3 klare Diagnose, „wie bei“ diktiert, bestätigter Satz ohne „wie bei“", lauf("Gelenkerguss im Kniegelenk rechts.", ["Verschattung rechts wie bei Gelenkerguss."], titel="Kniegelenk in 2 Ebenen")[0] == "Bild wie bei Gelenkerguss rechts.",
          lauf("Gelenkerguss im Kniegelenk rechts.", ["Verschattung rechts wie bei Gelenkerguss."], titel="Kniegelenk in 2 Ebenen"))
    check("D4 klare Diagnose: vom Modell ergänztes „Bild wie bei“/„Verdacht auf“ fällt weg", [lauf(x, ["Kleine Inguinalhernie links."], titel="Sonographie der Weichteile")[0] for x in ("Bild wie bei einer kleinen Inguinalhernie links.", "Verdacht auf kleine Inguinalhernie links.")]
          == ["Kleine Inguinalhernie links."] * 2, lauf("Bild wie bei einer kleinen Inguinalhernie links.", ["Kleine Inguinalhernie links."], titel="Sonographie der Weichteile"))
    check("D5 Infiltrat bleibt", lauf("V.a. Infiltrat rechts.", ["Verdichtung rechts wie bei Infiltrat."])[0] == "V.a. Infiltrat rechts.")
    check("D6 nicht diktiert (Vorbefund, Senf) → bleibt", lauf("Sarkoidose.", ["Pleuraerguss rechts."])[0] == "Sarkoidose.")
    check("D7 stand schon in der Grundlage (Hand) → bleibt, auch wenn nochmals diktiert", lauf("Sarkoidose.", ["Sarkoidose."], intern="## Ergebnis\n1. Sarkoidose.")[0] == "Sarkoidose.")
    check("D8 „wie bei“ im Handtext des Befunds bleibt", lauf("Bild wie bei Sarkoidose.", [W], W, intern=W)[1] == W)
    check("D9 fehlende diktierte Diagnose kommt ins Ergebnis …", lauf("Pleuraerguss rechts.", ["Pleuraerguss rechts.", "Sarkoidose."], "Pleuraerguss rechts. Sarkoidose.")[0] == "Pleuraerguss rechts.\nBild wie bei Sarkoidose.",
          lauf("Pleuraerguss rechts.", ["Pleuraerguss rechts.", "Sarkoidose."], "Pleuraerguss rechts. Sarkoidose."))
    check("D9 … aber nicht, wenn gestrichen wurde", lauf("Pleuraerguss rechts.", ["Pleuraerguss rechts.", "Sarkoidose."], "Pleuraerguss rechts. Sarkoidose.", ergaenzen=False)[0] == "Pleuraerguss rechts.")
    check("D10 kein Doppel", lauf("Sarkoidose.\nBild wie bei Sarkoidose.", ["Sarkoidose.", "Bild wie bei Sarkoidose."])[0] == "Bild wie bei Sarkoidose.", lauf("Sarkoidose.\nBild wie bei Sarkoidose.", ["Sarkoidose.", "Bild wie bei Sarkoidose."]))
    check("D11 Vergleich ist keine Diagnose", lauf("Verdichtung wie bei der letzten Untersuchung.", ["Verdichtung wie bei der letzten Untersuchung."])[0] == "Verdichtung wie bei der letzten Untersuchung.")
    check("D12 Mammographie und DEXA unberührt", lauf("Lipom wie bei Lipom.", ["Lipom wie bei Lipom."], titel="Mammographie beidseits")[0] == "Lipom wie bei Lipom.")
    for q in (None, dict(LEER, arzt="kp")):
        check(f"D13 ohne Übungstexte bzw. für kp nichts ({'kp' if q else 'Ordi'})", lauf("Sarkoidose.", ["Sarkoidose."], q=q)[0] == "Sarkoidose.")
    z = {"key": "knie|menisken|chondrokalzinose", "region": "knie", "befund": "Chondrokalzinose", "b": ["Erfunden."], "e": ["Chondrokalzinose <Seite>."], "namen": ["Chondrokalzinose"], "aktiv": True}
    k = lambda zeit: lauf("Chondrokalzinose links.", ["Chondrokalzinose links."], titel="Kniegelenk in 2 Ebenen", q=dict(LEER, texte=[dict(z, **zeit)]))[0]  # noqa: E731
    check("D14 Zeile der Wortlautliste vor der Zuordnung → Zuordnung gilt; danach geändert → die Zeile gilt", (k({}), k({"zeit": "2026-12-30T10:00:00"})) == ("Bild wie bei Chondrokalzinose links.", "Chondrokalzinose links."),
          (k({}), k({"zeit": "2026-12-30T10:00:00"})))

# ── ganze Kette ──
x = befund(["Sarkoidose.", "Streiche Sarkoidose."])
check("E1 gestrichen bleibt gestrichen", "arkoidose" not in x["text"], x["text"])
b = befund("Pleuraerguss rechts.")["text"].replace("Pleuraerguss rechts.", "Pleuraerguss rechts. Verdichtung wie bei Tuberkulose.", 1) + "\nTuberkulose."
x = befund("Leberzirrhose.", basis=b)["text"]
check("E2 von Hand Geändertes bleibt, Neues bekommt seine Form", "Verdichtung wie bei Tuberkulose." in teil1(x) and "Tuberkulose." in erg(x) and "wie bei Tuberkulose" not in erg(x) and "Bild wie bei Leberzirrhose." in erg(x), x)
for k in ("rg", "kp"):
    x = befund("Verdichtungen beidseits wie bei Sarkoidose.", q=None, k=k)["text"]
    check(f"E3 {k} ohne Übungstexte wie bisher", "Bild wie bei" not in x and "wie bei Sarkoidose" in erg(x), x)
x = befund("Lebermetastasen.", AB, q=None)["text"]
check("E3 Ordi rg: Diagnose wie bisher", erg(x) == "Lebermetastasen.", x)
x = befund("Kardiomegalie. Sarkoidose. Lungenmetastasen rechts.")
check("E4 Punkte lückenlos nummeriert", [z[:3] for z in erg(x["text"]).split("\n")] == ["1. ", "2. ", "3. "], x["text"])
print("\nFEHLER:", fails)
sys.exit(1 if fails else 0)
