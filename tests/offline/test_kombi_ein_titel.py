"""Gate kai-sonntag-kaiscribe-n1 (Kanban #566): Kombibefund Becken + Hüfte – die KI liefert in 1 von 5 Läufen trotzdem
zwei Titel (Abend-Abnahme 24.11., 451898 Fall F1, 3.26.2: „Beckenübersicht stehend rechts“ + „Hüftgelenk rechts in 2
Ebenen“, obwohl KaiScribe EINEN Kombi-Abschnitt gebaut hatte). Deterministischer Nachlauf in pipeline.befund_fuer_segment
(_kombi_ein_titel): alle Titel → Kombi-Titel, dann teile_zusammenlegen.
20 Läufe durch die ganze EXE-Kette (CAS bü + hür, Diktat F1) mit einer KI-Attrappe, die abwechselnd richtig (1 Titel)
und falsch (zwei volle Teile / zwei Titel direkt hintereinander / Seite nur im KI-Titel) antwortet: jeder Lauf ergibt
genau EINEN Befund „Becken sowie Hüftgelenk in 2 Ebenen rechts“ mit der Coxarthrose im Befund und im Ergebnis, ohne
doppelte Sätze. Dazu: getrennt diktierte Teile bleiben zwei, Rho bleibt eigener Teil, Prothesen-Kombi.
kai-sonntag-kaiscribe-n2 (Abnahme 29.11. F1, 1 von 16 Läufen): EIN Titel, aber ohne „Becken“ („Hüftgelenk rechts in 2
Ebenen“) → vorher strich abschnitte_bereinigen den ISG-/Symphysensatz als fremd; jetzt Kombi-Titel, ISG-Satz bleibt.
Keine Patientendaten (Diktate nachgebaut).  Aufruf: python3 tests/offline/test_kombi_ein_titel.py"""
import json, pathlib, random, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import exe_stubs as S  # noqa: E402,F401

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import befund_regeln as br  # noqa: E402
import cas_vorlagen as cv  # noqa: E402
import pipeline as pl  # noqa: E402

T = json.loads((ROOT / "templates.json").read_text(encoding="utf-8"))
DISPLAY = [v.get("display_name", "") for v in T.values()]
PROMPT = (ROOT / "radiology_prompt.txt").read_text(encoding="utf-8")
fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else f"\n{detail}\n")
    fails += 0 if ok else 1


def L(kurz, text, vorlage, seite, ziffer=1):
    return {"kurz": kurz, "text": text, "appc": "", "modalitaet": "Röntgen", "seite": seite, "vorlage": vorlage,
            "ohne_vorlage": False, "bekannt": True, "ziffer": ziffer}


LOG = []


def kontext(llm, leistungen):
    return pl.Kontext(templates=T, display_names=DISPLAY, prompt=PROMPT, llm=llm, log=LOG.append,
                      cas=cv.CasHinweis(leistungen, T))


BUE = L("bü", "Beckenübersicht", "beckenübersicht_stehend", "", 1)
HUE_R = L("hür", "Hüfte re.", "hüftgelenk_in_2_ebenen", "rechts", 2)
HUEOP = L("hüop", "Hüft-OP", "hüftgelenk_in_2_ebenen", "", 2)
F1 = "Beckenübersicht und Hüfte rechts in zwei Ebenen. Beginnende Coxarthrose rechts."
KOMBI_BODY = T["beckenübersicht_und_hüfte"]["body"].split("\n", 2)[2]
BECKEN_BODY = T["beckenübersicht_stehend"]["body"].split("\n", 2)[2]
HUEFTE_BODY = T["hüftgelenk_in_2_ebenen"]["body"].split("\n", 2)[2]
COX = "Beginnende Coxarthrose rechts mit diskreter Gelenkspaltverschmälerung."

ANTWORTEN = {
    # so, wie es in 4 von 5 Läufen kam: ein Titel
    "richtig": (f"## Beckenübersicht und Hüfte rechts\n\n## Befund\n{KOMBI_BODY.replace('Keine Coxarthrosezeichen.', COX)}"
                "\n\n## Ergebnis\nBeginnende Coxarthrose rechts."),
    # F1 24.11.: zwei volle Teile
    "zwei_teile": (f"## Beckenübersicht stehend rechts\n\n## Befund\n{BECKEN_BODY}\n\n## Ergebnis\nRegelrechte Darstellung des "
                   f"Beckens.\n\n\n## Hüftgelenk rechts in 2 Ebenen\n\n## Befund\n{COX} {HUEFTE_BODY}\n\n## Ergebnis\n"
                   "Beginnende Coxarthrose rechts."),
    # zwei Titel direkt hintereinander, ein Befund
    "titel_gestapelt": (f"## Beckenübersicht stehend\n## Hüftgelenk rechts in 2 Ebenen\n\n## Befund\n{COX} {BECKEN_BODY}"
                        "\n\n## Ergebnis\nBeginnende Coxarthrose rechts."),
    # zwei Teile, beide Ergebnisse nennen den Befund (kein Doppelpunkt im Ergebnis)
    "zwei_teile_doppelt": (f"## Beckenübersicht stehend\n\n## Befund\n{COX} {BECKEN_BODY}\n\n## Ergebnis\nBeginnende "
                           f"Coxarthrose rechts.\n\n\n## Hüftgelenk rechts\n\n## Befund\n{COX} {HUEFTE_BODY}\n\n## Ergebnis\n"
                           "Beginnende Coxarthrose rechts."),
    # Abnahme 29.11. F1 (3.33.3, P5 17:48): EIN Titel ohne Becken, Kombi-Vorlage im Befund
    "nur_huefte": (f"## Hüftgelenk rechts in 2 Ebenen\n\n## Befund\n{KOMBI_BODY.replace('Keine Coxarthrosezeichen.', COX)}"
                   "\n\n## Ergebnis\nBeginnende Coxarthrose rechts."),
    "nur_huefte_ohne_seite": (f"## Hüftgelenk in 2 Ebenen\n\n## Befund\n{KOMBI_BODY.replace('Keine Coxarthrosezeichen.', COX)}"
                              "\n\n## Ergebnis\nBeginnende Coxarthrose rechts."),
}


def titel(report):
    return [z.strip()[3:] for z in report.split("\n") if z.strip().startswith("## ")
            and z.strip()[3:].strip().lower() not in ("befund", "ergebnis")]


def saetze_doppelt(report):
    bef = " ".join(z for z in report.split("\n") if z.strip() and not z.startswith("#"))
    s = [bef[a:b].strip() for a, b in br.saetze_mit_lage(bef)]
    return sorted({x for x in s if len(x) > 20 and s.count(x) > 1})


# ───────────────────────────── 20 Läufe ─────────────────────────────
rnd = random.Random(566)
arten = ["richtig", "zwei_teile", "titel_gestapelt", "zwei_teile_doppelt", "nur_huefte", "nur_huefte_ohne_seite"]
folge = (arten * 4)[:20]               # 20 Läufe, jede Antwortart 3–4×, gemischt
rnd.shuffle(folge)
gruen = 0
for n, art in enumerate(folge, 1):
    LOG.clear()
    aufrufe = []
    erg = pl.befund_aus_diktat(F1, kontext(lambda p, a=art: (aufrufe.append(p), ANTWORTEN[a])[1], [BUE, HUE_R]))
    r = erg.report or ""
    t = titel(r)
    erg_teil = r.split("## Ergebnis", 1)[1] if "## Ergebnis" in r else ""
    ok = (len(aufrufe) == 1 and t == ["Becken sowie Hüftgelenk in 2 Ebenen rechts"] and r.count("## Befund") == 1
          and r.count("## Ergebnis") == 1 and "Osteophytenbildung" in r.split("## Ergebnis")[0]
          and "Coxarthrose rechts (Arthrose Grad 1 nach Kellgren & Lawrence)" in erg_teil
          and r.count("Im Übrigen") + r.count("im Übrigen") <= 1 and "Regelrechte Darstellung des Beckens" not in erg_teil
          and "Iliosakralgelenk" in r and "Symphysenspalt" in r and not saetze_doppelt(r))
    gruen += ok
    check(f"Lauf {n:2d}/20 ({art}): EIN Kombi-Befund, Titel „Becken sowie Hüftgelenk in 2 Ebenen rechts“, "
          "K&L-Satz und ISG-Satz im Befund, Coxarthrose Grad 1 im Ergebnis, „Im Übrigen“ höchstens 1×, kein Satz doppelt", ok,
          f"Titel {t}\nDoppelt: {saetze_doppelt(r)}\n{r}\nLog: {LOG}")
    if art.startswith("nur_huefte"):
        check(f"Lauf {n:2d}: Protokoll nennt den Titel-Nachlauf, kein ISG-Satz als fremd gestrichen",
              any("KI-Titel ohne Becken → Kombi-Titel" in z for z in LOG)
              and not any("fremder Vorlagensatz weg: Iliosakral" in z for z in LOG), str(LOG))
    elif art != "richtig":
        check(f"Lauf {n:2d}: Protokoll nennt den Nachlauf (ohne Diktatinhalt)",
              any("[CAS] Kombi beckenübersicht_und_hüfte: KI lieferte 2 Titel → 1 Befund" in z for z in LOG), str(LOG))
check("20/20 Läufe ein Titel (vorher 4/5)", gruen == 20, f"{gruen}/20")

# ───────────────────────────── Grenzen ─────────────────────────────
LOG.clear()
erg = pl.befund_aus_diktat("Beckenübersicht: unauffällig. Hüftgelenk rechts: geringe Coxarthrose rechts.",
                           kontext(lambda p: ANTWORTEN["zwei_teile"], [BUE, HUE_R]))
check("getrennt diktiert (kein Kombi-Abschnitt) → Nachlauf greift nicht (zwei KI-Aufrufe, je ein Teil)",
      not any("KI lieferte" in z for z in LOG), str(LOG))

RHO_ANTWORT = ANTWORTEN["zwei_teile"]
erg = pl.befund_aus_diktat(F1 + " Rho Score 8.", kontext(lambda p: RHO_ANTWORT, [BUE, HUE_R]))
check("Rho-Teil zählt nicht als zweiter Untersuchungs-Titel (bleibt eigener Teil, wird nach der Rho-Regel behandelt)",
      [x for x in titel(erg.report) if x != br.RHO_TITEL] == ["Becken sowie Hüftgelenk in 2 Ebenen rechts"], erg.report)

LOG.clear()
TEP = (f"## Beckenübersicht mit einseitiger Hüftprothese\n\n## Befund\nRegelrechter Sitz der Hüft-TEP rechts.\n\n## Ergebnis\n"
       f"Regelrechter Sitz der Hüft-TEP rechts.\n\n\n## Hüftprothese rechts\n\n## Befund\nKein Lockerungszeichen.\n\n"
       f"## Ergebnis\nKein Lockerungszeichen.")
erg = pl.befund_aus_diktat("Beckenübersicht und Hüftgelenk rechts nach Hüft-TEP. Kein Lockerungszeichen.",
                           kontext(lambda p: TEP, [BUE, HUEOP]))
check("Prothesen-Kombi mit zwei KI-Titeln → EIN Teil „Becken sowie Hüftgelenk in 2 Ebenen rechts nach Hüft-TEP“",
      titel(erg.report) == ["Becken sowie Hüftgelenk in 2 Ebenen rechts nach Hüft-TEP"] and erg.report.count("## Befund") == 1
      and "Kein Lockerungszeichen" in erg.report, erg.report + "\n" + str(LOG))

LOG.clear()
erg = pl.befund_aus_diktat(F1, kontext(lambda p: ANTWORTEN["richtig"].replace("## Beckenübersicht und Hüfte rechts",
                                                                             "## Becken sowie Hüftgelenk in 2 Ebenen rechts"),
                                       [BUE, HUE_R]))
check("ein Titel MIT Becken bleibt unangetastet (kein Titel-Nachlauf)",
      not any("KI-Titel ohne Becken" in z for z in LOG) and titel(erg.report) == ["Becken sowie Hüftgelenk in 2 Ebenen rechts"],
      erg.report + "\n" + str(LOG))

LOG.clear()
TEP1 = "## Hüftprothese rechts\n\n## Befund\nRegelrechter Sitz der Hüft-TEP rechts. Kein Lockerungszeichen.\n\n## Ergebnis\nRegelrechter Sitz der Hüft-TEP rechts."
erg = pl.befund_aus_diktat("Beckenübersicht und Hüftgelenk rechts nach Hüft-TEP. Kein Lockerungszeichen.",
                           kontext(lambda p: TEP1, [BUE, HUEOP]))
check("Prothesen-Kombi mit EINEM Titel ohne Becken → „Becken sowie Hüftgelenk in 2 Ebenen rechts nach Hüft-TEP“",
      titel(erg.report) == ["Becken sowie Hüftgelenk in 2 Ebenen rechts nach Hüft-TEP"], erg.report + "\n" + str(LOG))

print(f"\nFEHLER: {fails}" if fails else "\nALLE GRÜN")
sys.exit(1 if fails else 0)
