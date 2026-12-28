"""Gate kaiscribe-kompakt-n1 (Peter 04.12.2026 + Nachträge 1/2) – Logik der Kompaktansicht (source_code/kompakt.py).

- Ansicht je Kürzel (config.ini KOMPAKT, Standard kp) + gemerkte Menü-Wahl.
- Vorschlag beim Öffnen: Senf ist die Basis (Titel, Befund, Nebenbefund, Ergebnis wörtlich; „ohne Befund“ → „ohne
  Besonderheiten“; keine Empfehlung), Normalgerüst nur für nicht abgedeckte bzw. „unauffällige“ Untersuchungen (Vorlage
  wortgleich), IB Lab über die bestehende Kette (Regel-Register-Wortlaut), Widerspruch → „⚠ Prüfen“, unauffällige Mammo
  mit Vorbefund + Vara-Zeile, KEIN Modellaufruf.
- Senf nach Peters Änderungen: Text bleibt, nur „⚠ Prüfen: Senf …“-Zeilen, nie doppelt.
- Lämpchen grau/gelb/grün/rot + Text, erwartete Quellen (Weichen-Regeln, Vara nur Mammo).
- BI-RADS/ACR-Leiste, Prüfzeilen.
Synthetische Texte (Ablage wie ris-mods opus_senf, RH-44-artig), keine Patientendaten.
Aufruf: python3 tests/offline/test_kompakt.py"""
import copy
import json
import pathlib
import sys

HIER = pathlib.Path(__file__).resolve().parent
ROOT = HIER.parents[1]
sys.path.insert(0, str(HIER))
import exe_stubs as S  # noqa: E402,F401  (Attrappen für die Windows-Module, falls pipeline sie zieht)
sys.path.insert(0, str(ROOT / "source_code"))
import cas_vorlagen as cv  # noqa: E402
import ibl_bausteine as I  # noqa: E402
import kompakt as K  # noqa: E402
import pipeline as pl  # noqa: E402

T = json.loads((ROOT / "templates.json").read_text(encoding="utf-8"))
DISPLAY = [v.get("display_name", "") for v in T.values()]
fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else f"\n{detail}\n")
    fails += 0 if ok else 1


def L(kurz, text, vorlage, seite=None, mod="Röntgen", ziffer=1):
    return {"kurz": kurz, "text": text, "appc": "", "modalitaet": mod, "seite": seite, "vorlage": vorlage,
            "ohne_vorlage": False, "bekannt": True, "ziffer": ziffer}


MODELL = []


def ctx_fuer(leistungen, bausteine=None):
    return pl.Kontext(templates=T, display_names=DISPLAY, prompt="", llm=lambda p: (MODELL.append(p), "")[1],
                      log=lambda *a: None, cas=cv.CasHinweis(leistungen, T),
                      ibl=I.IblKontext(bausteine, cas_leistungen=leistungen) if bausteine else None)


def befund_teil(text):
    return text.split("## Ergebnis")[0]


# ───────────────────────────── Kanban #712: Fragestellung „laut Schein“ ─────────────────────────────
import senf_anzeige as SA  # noqa: E402
import config as CF  # noqa: E402
check("Schein: Ordner neben der Senf-Ablage, config gleich", K.SCHEIN_ORDNER_STANDARD == "X:\\KaiScribe\\Daten\\schein"
      == CF.load_config("gibt_es_nicht.ini").schein_ordner, K.SCHEIN_ORDNER_STANDARD)
check("Schein: SCHEIN_ORDNER = aus → kein Ordner", SA.ordner_kandidaten("aus") == [])
check("Schein: Format 1 → einzeilig; fremdes Format, falscher Typ, leer → „“",
      K.schein_frage({"format": 1, "frage": " Gonarthrose?\n Erguss? "}) == "Gonarthrose? Erguss?"
      and not any(K.schein_frage(d) for d in (None, [], {}, {"format": 2, "frage": "x"}, {"format": 1, "frage": 3},
                                              {"format": 1, "frage": ""})))
_kopf = "RH 44 · Fuß beidseits"
check("Schein: kurz → ganz, lang → mit … gekürzt, Kopf + Frage nie länger als die Grenze",
      K.frage_kurz("Gonarthrose?", _kopf) == "laut Schein: Gonarthrose?" and K.frage_kurz("Schmerz " * 40, _kopf).endswith("…")
      and all(len(_kopf) + len(K.frage_kurz("w" * n, _kopf)) <= K.SCHEIN_KOPF_ZEICHEN for n in range(1, 200)))
check("Schein: langer Kopf → Frage weg statt Bruchstück", K.frage_kurz("Gonarthrose?", "R" * 60) == ""
      and K.frage_kurz("", _kopf) == "")

# ───────────────────────────── Ansicht ─────────────────────────────
check("Ansicht: kp → kompakt, rg → voll (Standardliste kp), KP groß geschrieben → kompakt",
      K.ansicht("kp", ["kp"]) == K.KOMPAKT and K.ansicht("rg", ["kp"]) == K.VOLL and K.ansicht("KP", ["kp"]) == K.KOMPAKT)
check("Ansicht: KOMPAKT = aus (leere Liste) → überall voll; ohne Kürzel → voll",
      K.ansicht("kp", []) == K.VOLL and K.ansicht("", ["kp"]) == K.VOLL)
check("Ansicht: gemerkte Menü-Wahl je Kürzel gilt vor der Liste",
      K.ansicht("kp", ["kp"], {"kp": "voll"}) == K.VOLL and K.ansicht("rg", ["kp"], {"rg": "kompakt"}) == K.KOMPAKT
      and K.ansicht("rg", ["kp"], {"kp": "voll"}) == K.VOLL)
check("Kopfzeile: „RH 44 · Fuß bds.“ (RH-Nr. + Untersuchung)",
      K.rh_text("20261123044") == "RH 44" and K.kopf_text("20261123044", ["Fuß bds."]) == "RH 44 · Fuß bds."
      and K.rh_text("4711") == "4711")

# ───────────────────────────── Vorschlag Röntgen: Senf + IB Lab FROG (RH-44-artig) ─────────────────────────────
# Die Abschnitte bis „Lämpchen“ prüfen den Senf-als-Basis-Weg = Rückweg config.ini KOMPAKT_SENF = befund. Standard seit
# kaiscribe-kompakt-lws-becken-n1 (15.12.2026): Senf nie im Befund → eigener Abschnitt am Ende und test_kompakt_lws_becken.py.
K.SENF_IM_BEFUND = True
src = (HIER / "test_senf_struktur_vorrang.py").read_text(encoding="utf-8")
ABL = json.loads(src.split("ABLAGE = json.loads(r'''")[1].split("''')")[0])
F19 = json.loads((HIER / "snapshots" / "frog_1911_beidseits.json").read_text(encoding="utf-8"))
FUSS2 = L("fuss2", "Fuß bds.", "fuß_in_2_ebenen", "beidseits")
BS = I.aus_liste([F19["bruecke_neu"]])
MODELL.clear()
v = K.vorschlag([FUSS2], T, senf=ABL, ctx=ctx_fuer([FUSS2], BS), ibl_bausteine=BS)
t = v.text
zeilen = t.split("\n")
check("Struktur: Titel (Senf-Langform) · Befund · Ergebnis in dieser Reihenfolge",
      zeilen[0] == "## Röntgen beider Füße in 2 Ebenen" and t.index("## Befund") < t.index("## Ergebnis"), t)
check("Senf-Befund- und Nebenbefundsätze wörtlich im Befund (Label „Befund:“ entfernt)",
      "Gelenkspalt MTP I beidseits erhalten. Keine Fraktur, keine Osteolyse, übrige Gelenke altersentsprechend." in
      befund_teil(t) and "Nebenbefund: Kleine Ossikel lateral der MTP-V-Gelenke beidseits am ehesten akzessorische "
      "Sesambeine." in befund_teil(t) and "Befund: Gelenkspalt" not in t, t)
check("Widerspruch IB Lab ↔ Senf (VM-Abgleich) → rote „⚠ Prüfen“-Zeile im Befund, nicht still gelöscht",
      "⚠ Prüfen: Vorschlag Hallux valgus beidseits, gering- bis mäßiggradig – FROG Hallux-valgus-Winkel normal (re. 14°, li. "
      "14°)" in befund_teil(t), t)
frog_saetze = [z for z in F19["abholer_datei"].get("befundtext", {}).get("frog", [])] if isinstance(
    F19["abholer_datei"].get("befundtext"), dict) else []
check("IB Lab FROG wortgleich aus dem Baustein (Regel-Register) im Befund, Ergebnis aus IB Lab",
      "Varusstellung der Kleinzehe beidseits mit einem Metatarsophalangealwinkel V von rechts 17° und links 13°." in
      befund_teil(t) and "Digitus quintus varus beidseits." in t.split("## Ergebnis")[1], t)
check("Senf-Ergebnis „siehe IB Lab“ fällt mit IB-Lab-Baustein weg (IB Lab setzt das Ergebnis selbst)",
      "siehe IB Lab" not in t.lower(), t)
check("IB-Lab-Zusatzzeile „IB Lab: FROG …“ nicht doppelt (Baustein da)", "IB Lab: FROG" not in t, t)
check("kein Modellaufruf beim Öffnen (ctx.llm gesperrt, nie gerufen)", MODELL == [] and v.text, MODELL)
check("Herkunft intern gezählt (Senf, IB Lab, Prüfen), nicht im Text",
      v.zaehlen().get("senf", 0) >= 3 and v.zaehlen().get("ibl", 0) >= 1 and v.zaehlen().get("pruefen", 0) >= 1
      and "Senf 3" in K.herkunft_text(v) or "Senf" in K.herkunft_text(v), K.herkunft_text(v))
check("Senf-Fassung gemerkt (Lämpchen: eingebaut)", v.senf_v == 2, v.senf_v)

# ohne Baustein: „siehe IB Lab“ → Prüfzeile, IB-Lab-Zusatz → Prüfzeile
v2 = K.vorschlag([FUSS2], T, senf=ABL, ctx=ctx_fuer([FUSS2]), ibl_bausteine=[])
check("ohne IB-Lab-Baustein: „siehe IB Lab“ → ⚠-Zeile, Zusatz „IB Lab: FROG …“ → ⚠-Zeile, kein leeres Versprechen",
      "⚠ Prüfen: Ergebnis des Vorschlags „siehe IB Lab“" in v2.text and "⚠ Prüfen: IB Lab: FROG Digitus quintus varus rechts"
      in v2.text and "Siehe IB Lab" not in v2.text, v2.text)

# ───────────── Senf-Prüfzeile nennt den IB-Lab-Messwert: IB-Lab-Satz bleibt trotzdem (Windows-UI-Test Fall K) ─────────────
FUSSL = L("fussl", "Fuß li.", "fuß_in_2_ebenen", "links")
FROG_LI = {"accno": "T-0101", "ziffer": 1, "modul": "frog", "name": "FROG", "modul_name": "IB Lab FROG", "version": 1,
           "aktualisiert": "2026-10-13T18:00:00", "seiten": ["links"],
           "befundteil": ["Calcaneusneigungswinkel links 12,4° (IB Lab FROG)."],
           "ergebnis": ["Pes planus links (Calcaneusneigungswinkel 12,4°)."], "hinweise": [], "nicht_zugeordnet": []}
SENF_PL = {"v": 2, "status": "fertig", "befund": "auffaellig", "zeit": "2026-12-05T09:40:00", "weitere_laufen": False,
           "eintraege": [{"id": "f_k1", "status": "fertig", "art": "Röntgen", "untersuchung": "fussl",
                          "titel": {"fussl": "Röntgen des linken Fußes in 2 Ebenen"}, "befund": "auffaellig", "zeilen": []}],
           "zeilen": ["RH 44 · fussl · Befund: Abgeflachtes Längsgewölbe. Keine Fraktur, keine Osteolyse.",
                      "RH 44 · fussl · Nebenbefund: Kleiner plantarer Fersensporn.",
                      "⚠ Prüfen: Senf Pes planus links – FROG Calcaneusneigungswinkel 12,4°",
                      "RH 44 · fussl · Ergebnis: Pes planus links."]}
BS_L = I.aus_liste([FROG_LI])
vp = K.vorschlag([FUSSL], T, senf=SENF_PL, ctx=ctx_fuer([FUSSL], BS_L), ibl_bausteine=BS_L)
check("Senf-Prüfzeile mit „Calcaneusneigungswinkel 12,4°“ verdrängt den IB-Lab-Satz nicht (Kette sieht ⚠-Zeilen nicht)",
      "Calcaneusneigungswinkel links 12,4° (IB Lab FROG)." in befund_teil(vp.text)
      and befund_teil(vp.text).count("⚠ Prüfen: Vorschlag Pes planus links") == 1
      and vp.text.index("Nebenbefund: Kleiner plantarer Fersensporn.") < vp.text.index("⚠ Prüfen: Vorschlag Pes planus"),
      vp.text)

check("IB-Lab-Satz im Befund integriert – kein eigener Absatz zwischen Befund und Ergebnis (Screenshot 05.12.)",
      "\n\nCalcaneusneigungswinkel" not in vp.text and "## Befund\n" in vp.text
      and befund_teil(vp.text).strip().split("## Befund\n")[1].count("\n\n") == 0, repr(vp.text))
check("befund_buendig: Leerzeilen nur im Befundteil weg, vor der nächsten Überschrift bleibt eine",
      K.befund_buendig("## T\n\n## Befund\nA.\n\nB.\n\n## Ergebnis\n1. X.\n\nAnmerkung: Y.")
      == "## T\n\n## Befund\nA.\nB.\n\n## Ergebnis\n1. X.\n\nAnmerkung: Y.")

SQ = json.loads((HIER / "squirrel_bausteine.json").read_text(encoding="utf-8"))[0]["baustein"]
GWS = L("gws", "Gesamte Wirbelsäule a.p.", "ganzaufnahme_der_wirbelsäule_a-p")
SENF_GWS = {"v": 2, "status": "fertig", "befund": "auffaellig", "zeit": "2026-12-05T08:00:00",
            "eintraege": [{"id": "f_g", "status": "fertig", "art": "Röntgen", "untersuchung": "gws",
                           "titel": {"gws": "Ganzaufnahme der Wirbelsäule a.p."}, "befund": "auffaellig", "zeilen": []}],
            "zeilen": ["RH 4 · gws · Befund: Leichte skoliotische Fehlhaltung der BWS. Beckenkämme gleich hoch.",
                       "RH 4 · gws · Ergebnis: Leichte Skoliose der BWS."]}
BS_G = I.aus_liste([SQ])
vg = K.vorschlag([GWS], T, senf=SENF_GWS, ctx=ctx_fuer([GWS], BS_G), ibl_bausteine=BS_G)
check("IB-Lab-Hinweis mit eigenem ⚠ → genau ein „⚠ Prüfen:“ (kein „⚠ Prüfen: ⚠ …“)",
      "⚠ Prüfen: ⚠" not in vg.text and K.pruefzeilen(vg.text), vg.text)

# ───────────────────────────── ohne Senf: Normalgerüst wortgleich + IB Lab ─────────────────────────────
v3 = K.vorschlag([FUSS2], T, senf=None, ctx=ctx_fuer([FUSS2]), ibl_bausteine=[])
body = T["fuß_in_2_ebenen"]["body"].split("\n", 2)[2].strip()
check("ohne Senf, ohne IB Lab: Normalgerüst der CAS-Untersuchung wortgleich (Vorlage), Titel mit Seite, Normal-Ergebnis",
      v3.text.startswith("## Fuß beidseits in 2 Ebenen") and body in v3.text
      and "## Ergebnis" in v3.text and K.herkunft_text(v3).startswith("Gerüst"), v3.text)
check("… direkt unter „Befund“ keine Leerzeile", "## Befund\n\n" not in v3.text, v3.text)
v4 = K.vorschlag([FUSS2], T, senf=None, ctx=ctx_fuer([FUSS2], BS), ibl_bausteine=BS)
check("ohne Senf, mit FROG: Gerüst + FROG-Sätze an der Stelle des Normalsatzes, Ergebnis aus IB Lab",
      "Varusstellung der Kleinzehe beidseits" in befund_teil(v4.text) and "Digitus quintus varus beidseits." in v4.text
      and "Das Fußskelett ist nach Form" not in v4.text, v4.text)
check("keine Leistungen, kein Senf → kein Vorschlag (Feld bleibt leer)", K.vorschlag([], T, ctx=ctx_fuer([])).text == "")

# ───────────────────────────── zwei Untersuchungen: Senf je Untersuchung, eine „unauffällig“ ─────────────────────────────
LWS = L("lws", "LWS", "lendenwirbelsäule_in_2_ebenen", ziffer=1)
BUE = L("bü", "Beckenübersicht", "beckenübersicht_stehend", ziffer=2)
ZWEI = {"v": 1, "nr": "20261205102", "status": "fertig", "befund": "auffaellig", "zeit": "2026-12-05T08:00:00",
        "eintraege": [{"id": "f_1", "status": "fertig", "art": "Röntgen", "untersuchung": "lws,bü",
                       "titel": {"lws": "Röntgen der LWS in 2 Ebenen", "bü": "Röntgen des Beckens"},
                       "befund": "auffaellig", "zeilen": []}],
        "zeilen": ["RH 102 · lws · Befund: Osteochondrose L5/S1 mit Höhenminderung des Bandscheibenfachs. Lot ohne Befund.",
                   "RH 102 · lws · Nebenbefund: Aortensklerose.",
                   "RH 102 · lws · Ergebnis: Osteochondrose L5/S1. MRT-Abklärung empfohlen.",
                   "RH 102 · bü · unauffällig"]}
v5 = K.vorschlag([LWS, BUE], T, senf=ZWEI, ctx=ctx_fuer([LWS, BUE]), ibl_bausteine=[])
t5 = v5.text
check("zwei Untersuchungen in CAS-Reihenfolge, je mit Senf-Titel", t5.index("## Röntgen der LWS in 2 Ebenen")
      < t5.index("## Röntgen des Beckens"), t5)
lws_teil = t5.split("## Röntgen des Beckens")[0]
check("LWS: Senf-Befund + Nebenbefund + Ergebnis wörtlich, „ohne Befund“ → „ohne Besonderheiten“",
      "Osteochondrose L5/S1 mit Höhenminderung des Bandscheibenfachs. Lot ohne Besonderheiten." in lws_teil
      and "Nebenbefund: Aortensklerose." in lws_teil and "Osteochondrose L5/S1." in lws_teil.split("## Ergebnis")[1]
      and "ohne Befund" not in t5, lws_teil)
check("keine (erfundene) Empfehlung aus dem Senf im Vorschlag", "empfohlen" not in t5 and "MRT-Abklärung" not in t5, t5)
becken = t5.split("## Röntgen des Beckens")[1]
bk_body = T[BUE["vorlage"]]["body"].split("\n", 2)[2].strip().split("\n")[0]
check("Becken „unauffällig“ laut Senf → Normalgerüst der Vorlage (wortgleich) unter dem Senf-Titel",
      bk_body[:60] in becken and "## Ergebnis" in becken, becken)
check("Senf ohne Mammo → keine Vara erwartet", not K.vara_erwartet([LWS, BUE]))

# ───────────────────────────── Mammo unauffällig: Vorbefund-Übernahme + Vara ─────────────────────────────
MAMS = dict(L("mams", "Mammographie bds. Screening", "mammographie_beidseits" if "mammographie_beidseits" in T else
              next(k for k in T if k.startswith("mammo")), "beidseits"), mammo="screening")
VB = ["Im Vergleich zur Voraufnahme vom 05.06.2024:",
      "Mammographie: Beidseits unverändert vereinzelte insuspekte Verkalkungen. Cutis und Subcutis unauffällig.",
      "Ergebnis: Unauffälliger Befund beidseits. ACR B, BI-RADS 2."]
MAMMO = {"v": 2, "nr": "20261205005", "status": "fertig", "befund": "unauffaellig", "zeit": "2026-12-05T09:00:00",
         "eintraege": [{"id": "f_m", "status": "fertig", "art": "Mammographie", "untersuchung": "mams",
                        "titel": {"mams": "Mammographie beidseits"}, "befund": "unauffaellig",
                        "zeilen": ["RH 5 · mams · unauffällig"]},
                       {"id": "a_m", "status": "fertig", "art": "Abgleich", "befund": "",
                        "zeilen": VB + ["Vara: 23 (unauffällig)"], "abgleich": []}],
         "zeilen": ["RH 5 · mams · unauffällig"],
         "vorbefund": {"datum": "05.06.2024", "zeilen": VB}}
v6 = K.vorschlag([MAMS], T, senf=MAMMO, ctx=ctx_fuer([MAMS]), ibl_bausteine=[])
t6 = v6.text
check("Mammo unauffällig: Vorbefund-Text der VM wörtlich im Befund (bis ACR/BI-RADS im Ergebnis), Titel vom Senf",
      t6.startswith("## Mammographie beidseits") and VB[1] in befund_teil(t6)
      and "Unauffälliger Befund beidseits. ACR B, BI-RADS 2." in t6.split("## Ergebnis")[1], t6)
check("… mit roter Prüfzeile „⚠ Prüfen: Vorbefund vom … übernommen“ (kompakt-mammo-n1) und der Vara-Zeile",
      "⚠ Prüfen: Vorbefund vom 05.06.2024 übernommen" in t6 and "Vara: 23 (unauffällig)" in t6
      and v6.vara, t6)
SONO_M = L("x-mamma-sono", "Ultraschall der Mamma o.V.", "mammasonographie_beidseits", mod="Sono", ziffer=2)
v7 = K.vorschlag([MAMS, SONO_M], T, senf=MAMMO, ctx=ctx_fuer([MAMS, SONO_M]), ibl_bausteine=[])
check("Mammo + Mamma-Sono mit übernommenem Vorbefund → kein zweiter (Normal-)Sono-Block, EIN Titel in Langform (n1)",
      v7.text == t6.replace("## Mammographie beidseits\n", "## Mammographie beidseits und Mammasonographie beidseits\n", 1),
      v7.text)
check("Mammo im Auftrag → Vara erwartet, IB Lab nicht", K.vara_erwartet([MAMS]) and K.ibl_erwartet([MAMS], T) == set())
check("Senf mit Vara-Zeile erkannt", K.senf_hat_vara(MAMMO) and not K.senf_hat_vara(ZWEI))

# ───────────────────────────── Senf nach Peters Änderungen: nur Prüfzeilen ─────────────────────────────
peter = v3.text.replace("## Ergebnis", "Zusätzlich diktiert: Weichteilschwellung am Vorfuß.\n\n## Ergebnis")
einf, keys = K.senf_nachtrag(peter, ABL, [FUSS2])
neu = K.einfuegungen_anwenden(peter, einf)
check("Senf nach Edit: Peters Text bleibt Zeile für Zeile, nur neue Zeilen „⚠ Prüfen: Senf …“ dazu",
      all(z in neu.split("\n") for z in peter.split("\n")) and einf
      and all(z.startswith("⚠") for _p, z in einf) and len(neu.split("\n")) == len(peter.split("\n")) + len(einf), neu)
check("… am Ende des Befundteils (vor „Ergebnis“)", all(neu.index(z) < neu.index("## Ergebnis") for _p, z in einf), neu)
check("… Senf-Punkte als „⚠ Prüfen: Senf …“, VM-Prüfzeile unverändert",
      any(z.startswith("⚠ Prüfen: Vorschlag Gelenkspalt MTP I") for _p, z in einf)
      and any(z.startswith("⚠ Prüfen: Vorschlag Hallux valgus") for _p, z in einf), einf)
einf2, keys2 = K.senf_nachtrag(neu, ABL, [FUSS2], gesehen=keys)
check("nie doppelt: zweiter Durchlauf (gleicher Senf) ergänzt nichts", einf2 == [], einf2)
ABL3 = copy.deepcopy(ABL)
ABL3["zeilen"].insert(2, "RH 4 · fuss2 · Befund: Os tibiale externum rechts.")
einf3, _k = K.senf_nachtrag(neu, ABL3, [FUSS2], gesehen=keys | keys2)
check("neue Senf-Fassung: nur der wirklich neue Punkt kommt dazu",
      [z for _p, z in einf3] == ["⚠ Prüfen: Vorschlag Os tibiale externum rechts."], einf3)
schon = v.text
einf4, _k = K.senf_nachtrag(schon, ABL, [FUSS2])
check("Punkte, die schon (aus dem Vorschlag) dastehen, kommen nicht noch einmal",
      not any("Gelenkspalt MTP I" in z for _p, z in einf4), einf4)
check("senf_schluessel: alle Senf-Punkte des Vorschlags (für „nie doppelt“)", len(K.senf_schluessel(ABL, [FUSS2])) >= 3)

K.SENF_IM_BEFUND = False

# ───────────────────────────── Lämpchen ─────────────────────────────
N, W, D, E, F = K.NICHT, K.WARTET, K.DA, K.EINGEBAUT, K.FEHLER
check("Lämpchen grau: nichts erwartet", K.lampe({}) == K.GRAU and K.lampe({"senf": N, "ibl": N, "vara": N}) == K.GRAU)
check("Lämpchen gelb: etwas fehlt noch bzw. liegt vor, aber noch nicht eingebaut",
      K.lampe({"senf": W}) == K.GELB and K.lampe({"senf": E, "ibl": D}) == K.GELB)
check("Lämpchen grün: alles Erwartete eingebaut (Rest nicht zuständig)", K.lampe({"senf": E, "ibl": E, "vara": N}) == K.GRUEN)
check("Lämpchen rot: ein erwartetes Ergebnis mit Fehler/Zeitüberschreitung (auch wenn anderes noch wartet)",
      K.lampe({"senf": F, "ibl": W}) == K.ROT and K.lampe({"senf": E, "vara": F}) == K.ROT)
txt = K.lampe_text({"senf": E, "ibl": N, "vara": W}, {"senf": "08:12"})
check("Text beim Drüberfahren: „Senf ✓ eingebaut 08:12 · IB Lab – nicht zuständig · Vara … wartet“",
      txt == "Vorschlag ✓ eingebaut 08:12 · IB Lab – nicht zuständig · Vara … wartet", txt)
check("… Fehler mit Grund", "Vorschlag ✗ kein Ergebnis (Zeitüberschreitung)" in K.lampe_text({"senf": F}, {}, {"senf": "Zeitüberschreitung"}))
check("Farben je Zustand definiert (grau/gelb/grün/rot)", set(K.FARBEN) == {K.GRAU, K.GELB, K.GRUEN, K.ROT})

# erwartete IB-Lab-Module (Weichen-Regeln)
KNIE = L("knie", "Kniegelenk re.", "kniegelenk_in_2_ebenen" if "kniegelenk_in_2_ebenen" in T else
         next(k for k in T if k.startswith("knie")), "rechts")
SONO_KNIE = L("usknie", "Sonographie Knie re.", "sonografie_schultergelenk", "rechts", mod="Sono")
HANDL = L("handl", "Hand li.", next(k for k in T if k.startswith("hand")), "links")
ZEHE = L("zehe", "Großzehe re.", next((k for k in T if "zehe" in k), "fuß_in_2_ebenen"), "rechts")
check("IB Lab erwartet: Becken → HIPPO, Knie → KOALA, Fuß → FROG",
      "HIPPO" in K.ibl_erwartet([BUE], T) and K.ibl_erwartet([KNIE], T) == {"KOALA"} and K.ibl_erwartet([FUSS2], T) == {"FROG"},
      (K.ibl_erwartet([BUE], T), K.ibl_erwartet([KNIE], T), K.ibl_erwartet([FUSS2], T)))
check("IB Lab nicht erwartet: Sono-Knie, Zehe allein, LWS ohne Alter",
      K.ibl_erwartet([SONO_KNIE], T) == set() and "FROG" not in K.ibl_erwartet([ZEHE], T) and K.ibl_erwartet([LWS], T) == set(),
      (K.ibl_erwartet([SONO_KNIE], T), K.ibl_erwartet([ZEHE], T), K.ibl_erwartet([LWS], T)))
check("Rho erst ab 50 J. (Alter bekannt), nicht mit DEXA im Auftrag; PANDA nur bei „handl“ allein",
      "RHO" in K.ibl_erwartet([LWS], T, alter=60) and "RHO" not in K.ibl_erwartet([LWS], T, alter=40)
      and "RHO" not in K.ibl_erwartet([LWS, L("dexa", "Knochendichtemessung DEXA", "knochendichtemessung_dexa")], T, alter=60)
      and K.ibl_erwartet([HANDL], T) == {"PANDA"} and "PANDA" not in K.ibl_erwartet([HANDL, KNIE], T))

# kp-lampe-ibl-n1 (Peter 09.12.2026, RH057): KOALA nur, wo die Weiche ihn schickt (Knie a.p., ohne Prothese, ohne Ganzbein)
KNIEPAT = L("kniepatr", "Knie re. 2 Ebenen + Patella axial", "kniegelenk_in_2_ebenen_mit_patella_axial", "rechts")
GANZBEIN = L("ganzbein", "Ganzbeinaufnahme im Stand", "ganzbeinaufnahme_im_stand")
PAT_ALLEIN = L("ptr", "Patella re. axial", "kniegelenk_in_2_ebenen", "rechts")
KNIE_SEITL = L("kniesl", "Knie re. seitlich", "kniegelenk_in_2_ebenen", "rechts")
KNIE_TEP = L("knier", "Knie re. 2 Ebenen bei Knie-TEP", "knieprothese", "rechts")
check("IB Lab erwartet: Knie 2 Ebenen + Patella axial → KOALA", K.ibl_erwartet([KNIEPAT], T) == {"KOALA"},
      K.ibl_erwartet([KNIEPAT], T))
check("RH057: Knie + Patella axial + Ganzbein → LAMA, kein KOALA (Weiche schickt ihn neben Ganzbein nicht sicher)",
      K.ibl_erwartet([KNIEPAT, GANZBEIN], T) == {"LAMA"}, K.ibl_erwartet([KNIEPAT, GANZBEIN], T))
UEX = L("uex", "Untere Extremität im Stand", "ganzbeinaufnahme_im_stand")
UEX_OHNE = dict(L("uex2", "Untere Extremitäten bds. stehend", "ganzbeinaufnahme_im_stand"), vorlage=None)
check("Ganzbein auch über die CAS-Kürzel uex/bld (ohne das Wort „Ganzbein“) → LAMA, kein KOALA",
      K.ibl_erwartet([KNIEPAT, UEX], T) == {"LAMA"} and "LAMA" in K.ibl_erwartet([UEX_OHNE], T),
      (K.ibl_erwartet([KNIEPAT, UEX], T), K.ibl_erwartet([UEX_OHNE], T)))
check("Kein KOALA: Patella allein, Knie nur seitlich, Knie mit Prothese",
      "KOALA" not in K.ibl_erwartet([PAT_ALLEIN], T) and "KOALA" not in K.ibl_erwartet([KNIE_SEITL], T)
      and "KOALA" not in K.ibl_erwartet([KNIE_TEP], T),
      (K.ibl_erwartet([PAT_ALLEIN], T), K.ibl_erwartet([KNIE_SEITL], T), K.ibl_erwartet([KNIE_TEP], T)))

# Lämpchen-Anteil IB Lab (ibl_zustand): vermutete, nicht gekommene Module halten nie auf gelb
z, g = K.ibl_zustand({"KOALA", "LAMA"}, {"LAMA", "RBFRACTURE"}, True, 290)
check("RH057: LAMA + RBfracture da und eingebaut, KOALA nicht gekommen → eingebaut (grün), Info „KOALA nicht gekommen“",
      z == E and g == "KOALA nicht gekommen" and K.lampe({"senf": E, "ibl": z}) == K.GRUEN, (z, g))
txt = K.lampe_text({"senf": E, "ibl": z}, {"ibl": "12:27"}, {"ibl": g})
check("… Drüberfahr-Text nennt KOALA nur als Info", "IB Lab ✓ eingebaut 12:27 (KOALA nicht gekommen)" in txt, txt)
check("… vorhandener Baustein noch nicht eingebaut → gelb (liegt vor)",
      K.ibl_zustand({"KOALA"}, {"LAMA"}, False, 30) == (D, "") and K.lampe({"senf": E, "ibl": D}) == K.GELB)
check("… alle erwarteten da und eingebaut → grün ohne Info", K.ibl_zustand({"LAMA"}, {"LAMA"}, True, 30) == (E, ""))
check("Gegenprobe: nichts da, KOALA erwartet → gelb (wartet), nach 10 min rot",
      K.ibl_zustand({"KOALA"}, set(), False, 0) == (W, "") and K.ibl_zustand({"KOALA"}, set(), False, K.IBL_FRIST_S - 1)[0] == W
      and K.ibl_zustand({"KOALA"}, set(), False, K.IBL_FRIST_S) == (F, "nach 10 min noch nichts")
      and K.lampe({"senf": E, "ibl": F}) == K.ROT)
check("Nichts erwartet, nichts da → nicht zuständig", K.ibl_zustand(set(), set(), False, 9999) == (N, ""))
check("Modul kommt später doch (nach Einbau von LAMA) → kurz gelb, nach Einbau wieder grün",
      K.ibl_zustand({"KOALA", "LAMA"}, {"LAMA", "KOALA"}, False, 400)[0] == D
      and K.ibl_zustand({"KOALA", "LAMA"}, {"LAMA", "KOALA"}, True, 420) == (E, ""))

# ───────────────────────────── BI-RADS-/ACR-Leiste, Prüfzeilen ─────────────────────────────
check("werte_lesen: stehende Werte für die markierte Taste", K.werte_lesen(t6) == {"acr": "B", "birads": "2"}
      and K.werte_lesen("## X\n\n## Ergebnis\nBefund.") == {"acr": "", "birads": ""}, K.werte_lesen(t6))
m1 = K.wert_setzen(t6, "birads", "1")
check("BI-RADS-Leiste: vorhandener Wert im Ergebnis wird ersetzt (sonst nichts geändert)",
      "ACR B, BI-RADS 1." in m1 and m1.replace("BI-RADS 1.", "BI-RADS 2.") == t6, m1)
m2 = K.wert_setzen(t6, "acr", "C")
check("ACR-Leiste: „ACR B“ → „ACR C“", "ACR C, BI-RADS 2." in m2, m2)
ohne = "## Mammographie beidseits\n\n## Befund\nUnauffällig.\n\n## Ergebnis\nUnauffälliger Befund."
m3 = K.wert_setzen(ohne, "birads", "2")
check("BI-RADS fehlt → eigene Zeile am Ende des Ergebnisses (nummeriert wie das Ergebnis)",
      m3.split("## Ergebnis")[1].strip().split("\n")[-1].endswith("BI-RADS 2."), m3)
check("Prüfzeilen im Text gefunden (Übernehmen warnt)", len(K.pruefzeilen(t)) >= 1 and K.pruefzeilen(v3.text) == [])

# ───────────── Standard seit senf-vorschlag-wie-sm-n1 (Peter 16.12.2026): auffälliger Senf = Befund-Vorschlag des Abschnitts ─────────────
v8 = K.vorschlag([LWS, BUE], T, senf=ZWEI, ctx=ctx_fuer([LWS, BUE]), ibl_bausteine=[])
lws8, bk8 = v8.text.split("## Röntgen des Beckens")
check("Standard: LWS (Senf auffällig) = Senf-Befund + Nebenbefund + Senf-Ergebnis wie im SM-Fenster, kein Normaltext",
      "Osteochondrose L5/S1 mit Höhenminderung des Bandscheibenfachs. Lot ohne Besonderheiten." in lws8
      and "Nebenbefund: Aortensklerose." in lws8 and "Osteochondrose L5/S1." in lws8.split("## Ergebnis")[1]
      and "Normale Lordose" not in lws8 and "Regelrechte Darstellung der LWS" not in lws8, v8.text)
check("… keine „Senf auffällig“-Prüfzeile mehr, keine Empfehlung, Becken (unauffällig) = Normaltext ohne Senf",
      K.SENF_AUFFAELLIG not in v8.text and "empfohlen" not in v8.text and "Regelrechte Darstellung des Beckens." in bk8
      and "Osteochondrose" not in bk8, v8.text)
check("… Fußleiste „Senf übernommen – bitte prüfen (Titel)“, nie im Text; Senf-Zeilen für die Farbe",
      "Vorschlag übernommen – bitte prüfen (Röntgen der LWS in 2 Ebenen)" in v8.senf_hinweise
      and K.SENF_UEBERNOMMEN not in v8.text and "Nebenbefund: Aortensklerose." in v8.senf_zeilen
      and all(z in v8.text for z in v8.senf_zeilen) and not any("Lordose" in z for z in v8.senf_zeilen),
      str(v8.senf_hinweise) + str(v8.senf_zeilen))
v9 = K.vorschlag([FUSS2], T, senf=ABL, ctx=ctx_fuer([FUSS2], BS), ibl_bausteine=BS)
check("Standard mit FROG: Senf-Sätze + IB-Lab-Sätze, Abgleich-Prüfzeile bleibt rot, IB-Lab-Satz nicht senf-markiert",
      "Varusstellung der Kleinzehe beidseits" in v9.text and "Gelenkspalt MTP I beidseits erhalten" in v9.text
      and "⚠ Prüfen: Vorschlag Hallux valgus beidseits" in v9.text
      and not any("Varusstellung" in z for z in v9.senf_zeilen), v9.text + str(v9.senf_zeilen))
v10 = K.vorschlag([LWS, BUE], T, senf=ZWEI, ctx=ctx_fuer([LWS, BUE]), ibl_bausteine=[], senf_vorschlag=False)
check("Rückweg senf_vorschlag=False (KOMPAKT_SENF = hinweis) = 3.35.30: Normaltext + „Senf auffällig“-Prüfzeile",
      "Osteochondrose" not in v10.text and K.PRUEF + K.SENF_AUFFAELLIG in v10.text
      and any("Osteochondrose L5/S1" in h for h in v10.senf_hinweise), v10.text)
check("Rückweg senf_im_befund=True (KOMPAKT_SENF = befund) = alter Weg",
      "Osteochondrose L5/S1" in K.vorschlag([LWS, BUE], T, senf=ZWEI, ctx=ctx_fuer([LWS, BUE]), ibl_bausteine=[],
                                            senf_im_befund=True).text)

print("\n" + ("✅ alle Prüfungen bestanden" if not fails else f"❌ {fails} FAIL"))
sys.exit(1 if fails else 0)
