"""Gate kaiscribe-geruest-unauffaellig-plaza-n1 – Georg 11.12.2026 (Phase 1 + Nachtrag 18:21).

Leitsatz: „Wir diktieren einzelne Sätze Ergebnisse und Kaiscribe baut alles drum herum auf.“ Geprüft (anonyme Fixtures,
EXE-Kette mit KI-Attrappe, Zähler der Modellaufrufe):
 A  Gerüst beim Öffnen: je CAS-Untersuchung Langform-Titel + Normaltext, Ergebnis (b), Prüfzeilen nie im Text
 B  „Alles unauffällig“ / „Schulter: … Rest unauffällig.“ / „Schulter nicht durchgeführt“ / ohne Befehl wie bisher
 C  Ergebnis (b): nummeriert je Untersuchung, eine Untersuchung ohne Nummer
 D  LAMA Varus 7 mm + „alles unauffällig“ → genau EINE Prüfzeile
 E  Mammo unverändert (keine Befehle, kein Gerüst)
 +  STT-Varianten, Grau-Stellen, Live-Stand, Gerüst-Modus-Abschluss
Aufruf: python3 tests/offline/test_geruest_unauffaellig.py"""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import exe_stubs as S  # noqa: E402,F401

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import cas_vorlagen as cv  # noqa: E402
import ibl_bausteine as I  # noqa: E402
import normalgeruest as ng  # noqa: E402
import pipeline as pl  # noqa: E402

T = json.loads((ROOT / "templates.json").read_text(encoding="utf-8"))
DISPLAY = [v.get("display_name", "") for v in T.values()]
PROMPT = (ROOT / "radiology_prompt.txt").read_text(encoding="utf-8")
fails = 0
AUFRUFE = []


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else f"\n{detail}\n")
    fails += 0 if ok else 1


def L(kurz, text, vorlage, seite=None, ziffer=1, modalitaet="Röntgen"):
    return {"kurz": kurz, "text": text, "appc": "", "modalitaet": modalitaet, "seite": seite, "vorlage": vorlage,
            "ohne_vorlage": False, "bekannt": True, "ziffer": ziffer}


def ki(p):
    """KI-Attrappe: Titel der angefragten Untersuchung, Diktat als Befundsatz vorne, Normalsätze der Vorlage, Ergebnis =
    erster Diktat-Satz (wie die echte KI bei einer Pathologie)."""
    AUFRUFE.append(p)
    u = re.search(r"<untersuchung>(.*?)</untersuchung>", p).group(1)
    roh = re.search(r"<diktat>\n(.*?)\n</diktat>", p, re.S)
    k = next((k for k, v in T.items() if v.get("display_name") == u), None)
    body = T[k]["body"].split("\n", 2)[2] if k else "Beschreibung laut Diktat."
    d = (roh.group(1).strip() if roh else "")
    d = d.split(":", 1)[1].strip() if ":" in d[:40] else d
    return f"## {u}\n\n## Befund\n{d}\n{body}\n\n## Ergebnis\n{d.split('.')[0].strip()}."


def lauf(diktat, leistungen, bausteine=None):
    AUFRUFE.clear()
    cas = cv.CasHinweis(leistungen, T)
    ibl = I.IblKontext(I.aus_liste(bausteine), cas_leistungen=leistungen) if bausteine else None
    return pl.befund_aus_diktat(diktat, pl.Kontext(templates=T, display_names=DISPLAY, prompt=PROMPT, llm=ki,
                                                   log=lambda *a: None, cas=cas, ibl=ibl, leistungen=leistungen))


def titel(report):
    return [z[3:] for z in report.split("\n") if z.startswith("## ") and z[3:] not in ("Befund", "Ergebnis")]


def ergebnis(report):
    return report.split("## Ergebnis\n")[-1].strip().split("\n\n")[0].split("\n") if "## Ergebnis" in report else []


def rot(erg):
    return [h for h in erg.cas_hinweise if "bitte prüfen" in h]


KNIE = L("kniepatr", "Knie re. 2 Ebenen + Patella axial", "kniegelenk_in_2_ebenen_mit_patella_axial", "rechts", 1)
GB = L("uex1", "Untere Extremit.steh.Ganzaufn.1", "ganzbeinaufnahme_im_stand", None, 2)
SCHULTER = L("schulterr", "Schultergelenk rechts", "schultergelenk_in_2_ebenen", "rechts", 3)
MAMMO = L("mammo", "Mammographie bds.", "mammographie_beidseits", "beidseits", 1)
DREI = [KNIE, GB, SCHULTER]
LAMA_VARUS = {"accno": "T-GU-1", "ziffer": 2, "modul": "lama", "name": "LAMA", "version": 1, "seiten": ["rechts"],
              "befundteil": ["Beinlänge rechts 79,8 cm (IB Lab LAMA).", "Femurlänge rechts 45,8 cm (IB Lab LAMA).",
                             "Tibialänge rechts 34,0 cm (IB Lab LAMA)."],
              "ergebnis": ["Varusfehlstellung rechts (HKA 4,6°, MAD 7,0 mm).",
                           "HKA = Hüft-Knie-Sprunggelenk-Winkel, MAD = mechanische Achsabweichung (Mikulicz-Linie). "
                           "Weitere Winkelmessungen sind den KI-Auswertungsbildern im PACS zu entnehmen."],
              "hinweise": [], "aktualisiert": "2026-12-11T10:00:00", "abholer": "ibl-abholer 1.3.25"}
LAMA_NORMAL = dict(LAMA_VARUS, ergebnis=["Regelrechte Beinachse rechts (HKA 3,0°, MAD 2,1 mm).", LAMA_VARUS["ergebnis"][1]])

# ───────────────────────── Befehle erkennen (STT-tolerant) ─────────────────────────
cas3 = cv.CasHinweis(DREI, T)
for d, art in [("Alles unauffällig.", "alles"), ("alles unauffälig", "alles"), ("Alles un auffällig Punkt", "alles"),
               ("Alles o. B.", "alles"), ("Alles rechts unauffällig.", "alles"), ("Insgesamt alles unauffällig.", "alles"),
               ("Schulter: geringgradige Omarthrose. Rest unauffällig.", "rest"),
               ("Schulter: geringgradige Omarthrose, Rest unauffällig.", "rest"),
               ("Schulter: geringgradige Omarthrose. Der Rest ist unauffällig.", "rest"),
               ("Schulter: geringgradige Omarthrose. Übrige Untersuchungen unauffällig.", "rest"),
               ("Schulter: geringgradige Omarthrose. Alles andere unauffällig.", "rest"),
               ("Schulter: geringgradige Omarthrose. Alles unauffällig.", "rest"),
               ("Schulter nicht durchgeführt. Kniegelenk: Gonarthrose.", "nicht_durchgefuehrt"),
               ("Kniegelenk: Gonarthrose. Schulter wurde nicht gemacht.", "nicht_durchgefuehrt"),
               ("Schulter: geringgradige Omarthrose. Rest auffällig.", ""),          # ohne „un“ = KEIN Befehl
               ("Kniegelenk: Gonarthrose, sonst unauffällig.", ""),                # Region-intern, kein Befehl
               ("Kniegelenk unauffällig.", "")]:
    b = ng.befehle(d, cas3, T)
    check(f"Befehl „{d}“ → {art or 'keiner'}", b.name == art, (b.name, b.text))
b = ng.befehle("Alles unauffällig rechts.", cas3, T)
check("„Alles unauffällig rechts“: Seite gemerkt, Text leer", b.alles and b.seite == "rechts" and b.text == "", b)
b = ng.befehle("Schulter: geringgradige Omarthrose. Rest unauffällig.", cas3, T)
check("Rest: Befehls-Satz kommt nie in den Befund-Text", "Rest" not in b.text and "Omarthrose" in b.text, b.text)
check("Mammo-Auftrag: keine Befehle (E)", not ng.befehle("Alles unauffällig.", cv.CasHinweis([MAMMO], T), T).aktiv)
check("ohne CAS: keine Befehle", not ng.befehle("Alles unauffällig.", None, T).aktiv)

# ───────────────────────── 1: Knie + Ganzbein + Schulter „Alles unauffällig“ ─────────────────────────
erg = lauf("Alles unauffällig.", DREI)
check("1: drei Abschnitte mit Langform-Titel in CAS-Reihenfolge",
      titel(erg.report) == ["Kniegelenk rechts in 2 Ebenen mit Patella axial", "Ganzbeinaufnahme im Stand",
                            "Schultergelenk rechts in 2 Ebenen"], titel(erg.report))
check("1: KEIN Modellaufruf (Kosten 0)", not AUFRUFE, len(AUFRUFE))
check("1: Ergebnis (b) – ein Ergebnis, nummeriert je Untersuchung",
      erg.report.count("## Ergebnis") == 1 and ergebnis(erg.report) == [
          "1. Regelrechte Darstellung des Kniegelenkes rechts.", "2. Regelrechte Darstellung der Beinachsen.",
          "3. Regelrechte Darstellung des Schultergelenkes rechts."], erg.report)
check("1: Normaltext je Abschnitt wörtlich aus der Vorlage",
      "Patella in regelrechter Position" in erg.report and "Kongruenz der Gelenkflächen" in erg.report
      and "Humeruskopf steht in regelrechter Artikulation" in erg.report, erg.report)
check("1: keine Prüfzeile „nicht diktiert“, Befehl gemerkt",
      not any("nicht diktiert" in h for h in erg.cas_hinweise) and erg.befehl == "alles", erg.cas_hinweise)
check("1: Befehl-Wort nie im Befund", "unauffällig." not in erg.report.lower().split("## ergebnis")[0]
      or "Alles" not in erg.report, erg.report)
check("1: teile_report hält je Abschnitt ein Ergebnis (Merge-Schritte)", erg.teile_report.count("## Ergebnis") == 3,
      erg.teile_report)

# ───────────────────────── 2: „Schulter: geringgradige Omarthrose. Rest unauffällig.“ ─────────────────────────
erg = lauf("Schulter: geringgradige Omarthrose. Rest unauffällig.", DREI)
check("2: drei Abschnitte, CAS-Reihenfolge (Knie, Ganzbein, Schulter)",
      titel(erg.report) == ["Kniegelenk rechts in 2 Ebenen mit Patella axial", "Ganzbeinaufnahme im Stand",
                            "Schultergelenk rechts in 2 Ebenen"], titel(erg.report))
check("2: genau EIN Modellaufruf (nur der diktierte Abschnitt)", len(AUFRUFE) == 1, len(AUFRUFE))
check("2: Schulter mit den diktierten Sätzen, Rest Normaltext",
      "eringgradige Omarthrose" in erg.report and "Patella in regelrechter Position" in erg.report, erg.report)
e = ergebnis(erg.report)
check("2: Ergebnis (b) – 3 Punkte, Omarthrose als 3. Punkt",
      len(e) == 3 and e[0].startswith("1. Regelrechte Darstellung des Kniegelenkes") and "Omarthrose" in e[2], e)
check("2: keine Prüfzeile „nicht diktiert“", not any("nicht diktiert" in h for h in erg.cas_hinweise), erg.cas_hinweise)

# ───────────────────────── 3: „Schulter nicht durchgeführt“ ─────────────────────────
erg = lauf("Schulter nicht durchgeführt. Alles unauffällig.", DREI)
check("3: Schulter-Abschnitt entfällt, Knie + Ganzbein bleiben",
      titel(erg.report) == ["Kniegelenk rechts in 2 Ebenen mit Patella axial", "Ganzbeinaufnahme im Stand"], erg.report)
check("3: Team-Hinweis „Leistung bitte stornieren“ (Tagesliste), nicht rot",
      erg.team and "stornieren" in erg.team[0] and "Schulter" in erg.team[0] and not any("stornieren" in h for h in rot(erg)),
      (erg.team, erg.cas_hinweise))
check("3: Ergebnis (b) mit 2 Punkten", len(ergebnis(erg.report)) == 2, erg.report)
erg = lauf("Schulter nicht durchgeführt. Kniegelenk: Gonarthrose.", DREI)
check("3b: ohne „unauffällig“: Schulter weg, Ganzbein nicht diktiert → bisherige Regel (Prüfzeile)",
      "Schultergelenk rechts in 2 Ebenen" not in titel(erg.report)
      and any("nicht diktiert" in h for h in erg.cas_hinweise), (titel(erg.report), erg.cas_hinweise))

# ───────────────────────── 4: ohne Befehl wie bisher ─────────────────────────
erg = lauf("Schulter: geringgradige Omarthrose.", DREI)
check("4: ohne Befehl: nicht diktierte Untersuchungen → eine Prüfzeile (bisherige Regel), kein (b)",
      titel(erg.report) == ["Schultergelenk rechts in 2 Ebenen"]
      and any("bestellt, aber nicht diktiert" in h for h in erg.cas_hinweise) and not erg.befehl, (erg.report, erg.cas_hinweise))

# ───────────────────────── 5: LAMA Varus 7 mm + „alles unauffällig“ ─────────────────────────
erg = lauf("Alles unauffällig.", DREI, [LAMA_VARUS])
pz = [h for h in erg.cas_hinweise + list((erg.ibl.hinweise if erg.ibl else []) or []) if "LAMA" in h and "prüfen" in h]
check("5: LAMA Varus 7 mm → GENAU EINE Prüfzeile „LAMA: … – bitte prüfen“",
      len(pz) == 1 and pz[0].startswith("LAMA: Varusfehlstellung rechts (HKA 4,6°, MAD 7,0 mm)"), pz)
check("5: sonst nichts Rotes", len(rot(erg)) == 1, rot(erg))
check("5: LAMA-Ergebnis im Befund (Werte wörtlich), Titel Ganzbein", "Varusfehlstellung rechts" in erg.report, erg.report)
erg = lauf("Alles unauffällig.", DREI, [LAMA_NORMAL])
check("5b: LAMA regelrecht → keine Prüfzeile", not rot(erg), erg.cas_hinweise)
erg = lauf("Kniegelenk: Gonarthrose. Rest unauffällig.", DREI, [dict(LAMA_VARUS, ergebnis=[
    "Varusfehlstellung rechts (HKA 4,2°, MAD 4,0 mm).", LAMA_VARUS["ergebnis"][1]])])
check("5c: MAD 4 mm (< 5 mm) → keine KI-Prüfzeile", not any(h.startswith("LAMA:") for h in rot(erg)), erg.cas_hinweise)

# ───────────────────────── 6: Mammo unverändert ─────────────────────────
erg = lauf("Alles unauffällig.", [MAMMO])
check("6: Mammo: kein Befehl, kein (b), Weg wie bisher", not erg.befehl and erg.report.count("## Ergebnis") <= 1, erg.report)
check("6: Mammo: kein Gerüst", ng.geruest([MAMMO], T) is None)

# ───────────────────────── 7: Ergebnis (b) ─────────────────────────
zwei = "## A rechts\n\n## Befund\nx.\n\n## Ergebnis\nRegelrechte Darstellung A.\n\n\n## B links\n\n## Befund\ny.\n\n## Ergebnis\n1. Befund B1.\n2. Befund B2."
b2 = ng.ergebnis_b(zwei)
check("7: (b) – Punkte aller Abschnitte durchnummeriert, ein Ergebnis am Schluss",
      b2.endswith("## Ergebnis\n1. Regelrechte Darstellung A.\n2. Befund B1.\n3. Befund B2.") and b2.count("## Ergebnis") == 1, b2)
check("7: (b) zweimal angewandt gleich", ng.ergebnis_b(b2) == b2, ng.ergebnis_b(b2))
eins = "## A rechts\n\n## Befund\nx.\n\n## Ergebnis\nRegelrechte Darstellung A."
check("7: eine Untersuchung → unverändert, ohne Nummer", ng.ergebnis_b(eins) == eins)
anm = zwei + "\n\nAnmerkung: HKA = Hüft-Knie-Sprunggelenk-Winkel."
check("7: Schlussanmerkung bleibt unter den Punkten", ng.ergebnis_b(anm).endswith("3. Befund B2.\n\nAnmerkung: HKA = Hüft-Knie-Sprunggelenk-Winkel."),
      ng.ergebnis_b(anm))

# ───────────────────────── 8: Gerüst beim Öffnen ─────────────────────────
ctx = pl.Kontext(templates=T, display_names=DISPLAY, prompt=PROMPT, llm=ki, log=lambda *a: None, cas=cas3,
                 ibl=I.IblKontext(I.aus_liste([LAMA_VARUS]), cas_leistungen=DREI), leistungen=DREI)
AUFRUFE.clear()
g = ng.geruest(DREI, T, ctx, I.aus_liste([LAMA_VARUS]))
check("8: Gerüst: 3 Titel (Langform), Ergebnis (b), kein Modellaufruf",
      g is not None and g.titel == ["Kniegelenk rechts in 2 Ebenen mit Patella axial", "Ganzbeinaufnahme im Stand",
                                    "Schultergelenk rechts in 2 Ebenen"] and g.text.count("## Ergebnis") == 1 and not AUFRUFE,
      g.text if g else None)
check("8: Prüf-/KI-Zeilen nie im Text (Hinweisleiste)", g is not None and "⚠" not in g.text and "prüfen" not in g.text.lower()
      and any("LAMA" in h for h in g.hinweise), (g.text, g.hinweise) if g else None)
check("8: ctx bleibt unverändert (llm nicht gesperrt)", ctx.llm is ki)
g2 = ng.geruest(DREI, T, ctx, I.aus_liste([LAMA_VARUS]), weg=[cas3.alle[2]])
check("8: Gerüst ohne „nicht durchgeführte“ Schulter", g2 is not None and len(g2.titel) == 2, g2.titel if g2 else None)

# ───────────────────────── 9: Grau = eingesetzt ─────────────────────────
g = ng.geruest(DREI, T)
menge = ng.normal_saetze(T, g.intern)
grau = ng.graue_stellen(g.text, menge)
grau_text = " ".join(g.text[a:e] for a, e in grau)
check("9: im Gerüst ist der ganze Normaltext grau (Titel nie)", "Patella in regelrechter Position" in grau_text
      and "Regelrechte Darstellung des Schultergelenkes rechts." in grau_text and "##" not in grau_text, grau_text[:200])
fertig = lauf("Schulter: geringgradige Omarthrose. Rest unauffällig.", DREI).report
grau = ng.graue_stellen(fertig, menge)
check("9: diktierter Satz nicht grau, Normaltext grau",
      not any("Omarthrose" in fertig[a:e] for a, e in grau) and any("Patella" in fertig[a:e] for a, e in grau), grau)
check("9: Tk-Index", ng.tk_index("ab\ncd", 4) == "2.1")

# ───────────────────────── 10: Live-Stand (ohne Modell) ─────────────────────────
AUFRUFE.clear()
lv = ng.live_stand(g.intern, "Schulter: geringgradige Omarthrose", T, cas3)
check("10: Live – Satz landet im Schulter-Abschnitt, Ergebnis-Punkt 3 ersetzt, kein Modell",
      "Geringgradige Omarthrose." in lv.text.split("## Schultergelenk")[1] and not AUFRUFE
      and "3. Geringgradige Omarthrose." in lv.text, lv.text)
check("10: Live – diktierter Satz farbig markiert, Knie-Normaltext grau",
      any("Omarthrose" in lv.text[a:e] for a, e in lv.diktiert) and any("Patella" in lv.text[a:e] for a, e in lv.grau), lv)
lv = ng.live_stand(g.intern, "Schulter nicht durchgeführt.", T, cas3)
check("10: Live – „nicht durchgeführt“ nimmt den Abschnitt sofort raus, Nummern laufen mit (2 Punkte)",
      "Schultergelenk" not in lv.text and len(ergebnis(lv.text)) == 2 and any("stornieren" in h for h in lv.hinweise), lv.text)
lv = ng.live_stand(g.intern, "Kniegelenk: Mediale Gelenkspaltverschmälerung.", T, cas3)
check("10: Live – widersprechender Normalsatz ersetzt (nicht doppelt)",
      "Der Gelenkspalt ist allseits normal weit" not in lv.text.split("## Ganzbein")[0]
      and lv.text.count("Mediale Gelenkspaltverschmälerung.") == 2 and "1. Mediale Gelenkspaltverschmälerung." in lv.text,
      lv.text[:900])
lv = ng.live_stand(g.intern, "Alles unauffällig.", T, cas3)
check("10: Live – „Alles unauffällig“: nichts mehr grau (bestätigt)", not lv.grau and lv.befehl == "alles", lv.grau[:3])

# ───────────────────────── 11: Gerüst-Modus-Abschluss (EXE + Übung) ─────────────────────────
erg = lauf("Schulter: geringgradige Omarthrose. Rest unauffällig.", DREI, [LAMA_NORMAL])
ig = I.geruest(I.aus_liste([LAMA_NORMAL]), DREI, T)
rep, gh = ng.abschluss(erg.teile_report, I.anmerkung_absetzen(ig.report), "Schulter: geringgradige Omarthrose. Rest unauffällig.")
check("11: Abschluss: IB-Lab-Teil (Ganzbein) bleibt, (b) am Schluss, 3 Titel",
      len(titel(rep)) == 3 and rep.count("## Ergebnis") == 1 and "Regelrechte Beinachse rechts" in rep, rep)

print(f"\n{'OK' if not fails else 'FEHLER'}: {fails} Fehler")
sys.exit(1 if fails else 0)
