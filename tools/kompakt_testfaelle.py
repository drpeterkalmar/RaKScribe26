"""KaiScribe Kompakt am Handy (kaiscribe-kompakt-handy-n1, Peter 05.12.2026) – synthetische Testfälle für die Web-App.

Die Vorbefüllung rechnet DIESELBE Logik wie die EXE (source_code/kompakt.py `vorschlag`: Senf-Basis, Normalgerüst,
IB-Lab-Kette, Rho/Vara/Vorbefund, ⚠-Zeilen, kein Modell). Ergebnis:
- web_app/src/kompakt_faelle.json  – je Testfall: Kopfzeile, CAS-Leistungen (Kurzform), Vorschlag mit Senf / ohne Senf
  („Senf kommt später“) / ohne Vara („Vara fällt aus“), Senf-Bausteine für den Nachtrag, erwartete Quellen fürs Lämpchen.
- tests/offline/kompakt_gemeinsam.json – gemeinsame Fälle für die TS-Funktionen (web_app/src/kompakt.ts):
  senf_nachtrag, wert_setzen, werte_lesen, lampe/lampe_text, kopf_text, pruefzeilen – Erwartung = Python.
NUR SYNTHETISCHE DATEN (Pages ist öffentlich): frei formulierte Texte, Fall-Nummern „Test 1…“, accno „TEST-…“, keine
echten RH-/Diktatnummern, keine Patientendaten.

Aufruf: python3 tools/kompakt_testfaelle.py            (schreibt beide Dateien)
        python3 tools/kompakt_testfaelle.py --pruefen  (Exit 1, wenn die Dateien nicht dem Python-Stand entsprechen)
"""
import copy
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests" / "offline"))
import exe_stubs as _S  # noqa: E402,F401  (Attrappen für Windows-Module, falls pipeline sie zieht)
sys.path.insert(0, str(ROOT / "source_code"))
import cas_vorlagen as cv  # noqa: E402
import ibl_bausteine as I  # noqa: E402
import kompakt as K  # noqa: E402
import pipeline as pl  # noqa: E402

T = json.loads((ROOT / "templates.json").read_text(encoding="utf-8"))
DISPLAY = [v.get("display_name", "") for v in T.values()]
ZIEL_FAELLE = ROOT / "web_app" / "src" / "kompakt_faelle.json"
ZIEL_GEMEINSAM = ROOT / "tests" / "offline" / "kompakt_gemeinsam.json"
ZEIT = "2026-12-05T08:00:00"


def L(kurz, text, vorlage, seite=None, mod="Röntgen", ziffer=1, **kw):
    d = {"kurz": kurz, "text": text, "appc": "", "modalitaet": mod, "seite": seite, "vorlage": vorlage,
         "ohne_vorlage": False, "bekannt": True, "ziffer": ziffer}
    d.update(kw)
    return d


def senf(nr, eintraege, zeilen, befund="auffaellig", **kw):
    d = {"v": 2, "nr": f"TEST{nr}", "status": "fertig", "befund": befund, "zeit": ZEIT, "weitere_laufen": False,
         "eintraege": eintraege, "zeilen": zeilen}
    d.update(kw)
    return d


def eintrag(kurz, titel, befund="auffaellig", art="Röntgen", zeilen=None):
    return {"id": f"f_{kurz}", "status": "fertig", "art": art, "untersuchung": kurz,
            "titel": {k: t for k, t in zip(kurz.split(","), titel)}, "befund": befund, "zeilen": zeilen or []}


def abgleich(zeilen, zusatz=()):
    return {"id": "a_1", "status": "fertig", "art": "Abgleich", "befund": "", "zeilen": list(zeilen),
            "abgleich": [{"art": "zusatz", "text": z} for z in zusatz]}


def baustein(modul, name, seiten, befundteil, ergebnis=(), **kw):
    d = {"accno": f"TEST-{modul.upper()}", "ziffer": 1, "modul": modul, "name": name, "modul_name": f"IB Lab {name}",
         "version": 1, "aktualisiert": ZEIT, "seiten": list(seiten), "befundteil": list(befundteil),
         "ergebnis": list(ergebnis), "hinweise": [], "nicht_zugeordnet": []}
    d.update(kw)
    return d


# ───────────────────────────── die synthetischen Fälle ─────────────────────────────
def faelle():
    out = []

    fl = L("fussl", "Fuß li.", "fuß_in_2_ebenen", "links")
    out.append(dict(
        id="fuss-frog", name="Fuß li. – FROG widerspricht dem Senf", leistungen=[fl],
        senf=senf(1, [eintrag("fussl", ["Röntgen des linken Fußes in 2 Ebenen"])], [
            "RH 1 · fussl · Befund: Längsgewölbe regelrecht. Beginnende Arthrose im Großzehengrundgelenk. "
            "Keine Fraktur, keine Osteolyse.",
            "RH 1 · fussl · Nebenbefund: Kleiner dorsaler Fersensporn.",
            "⚠ Prüfen: Senf Längsgewölbe regelrecht – FROG Calcaneusneigungswinkel 13,1° (abgeflacht)",
            "RH 1 · fussl · Ergebnis: Beginnende Arthrose im Großzehengrundgelenk links."]),
        bausteine=[baustein("frog", "FROG", ["links"], ["Calcaneusneigungswinkel links 13,1° (IB Lab FROG)."],
                            ["Pes planus links (Calcaneusneigungswinkel 13,1°)."])]))

    bue = L("bü", "Beckenübersicht", "beckenübersicht_stehend")
    hippo_bt = {"format": 1, "saetze": ["Geringer Beckenschiefstand von 5 mm, links tieferstehend.",
                                        "Der LCE-Winkel beträgt rechts 31° und links 29°.",
                                        "Der CCD-Winkel beträgt rechts 131° und links 133°."],
                "ergebnis": "", "schluss": "LCE = lateraler Center-Edge-Winkel nach Wiberg, CCD = Caput-Collum-"
                "Diaphysen-Winkel. Weitere Winkelmessungen sind den KI-Auswertungsbildern im PACS zu entnehmen.",
                "kind": False, "becken": True, "ergebnis_becken": []}
    out.append(dict(
        id="becken-hippo", name="Becken – HIPPO-Messwerte", leistungen=[bue],
        senf=senf(2, [eintrag("bü", ["Röntgen des Beckens"])], [
            "RH 2 · bü · Befund: Mäßige Coxarthrose beidseits mit Gelenkspaltverschmälerung und randständigen "
            "Osteophyten. Iliosakralgelenke unauffällig.",
            "RH 2 · bü · Ergebnis: Mäßige Coxarthrose beidseits."]),
        bausteine=[baustein("hippo", "HIPPO", ["rechts", "links"], [
            "LCE-Winkel nach Wiberg rechts 31,2° (IB Lab HIPPO).", "CCD-Winkel rechts 131,4° (IB Lab HIPPO).",
            "LCE-Winkel nach Wiberg links 28,8° (IB Lab HIPPO).", "CCD-Winkel links 133,0° (IB Lab HIPPO).",
            "Beckenhöhendifferenz 5 mm (IB Lab HIPPO)."], [], vorwerte=[], befundtext=hippo_bt)]))

    kn = L("knie", "Kniegelenk re.", "kniegelenk_in_2_ebenen", "rechts")
    out.append(dict(
        id="knie-koala", name="Knie re. – KOALA", leistungen=[kn],
        senf=senf(3, [eintrag("knie", ["Röntgen des rechten Kniegelenks in 2 Ebenen"])], [
            "RH 3 · knie · Befund: Medial betonte Gelenkspaltverschmälerung mit kleinen Osteophyten. Kein Erguss.",
            "RH 3 · knie · Ergebnis: Mediale Gonarthrose rechts."]),
        bausteine=[baustein("koala", "KOALA", ["rechts"], [
            "Kellgren-Lawrence-Grad rechts 2 (IB Lab KOALA).",
            "Minimale Gelenkspaltweite medial rechts 3,4 mm (IB Lab KOALA).",
            "Minimale Gelenkspaltweite lateral rechts 5,9 mm (IB Lab KOALA)."],
            ["Geringgradige Gonarthrose rechts (Kellgren-Lawrence-Grad 2)."])]))

    gws = L("gws", "Gesamte Wirbelsäule a.p.", "ganzaufnahme_der_wirbelsäule_a-p")
    sq_bt = {"format": 1, "saetze": ["Rechtskonvexe skoliotische Krümmung der BWS (Th6–Th11) mit einem Cobb-Winkel "
                                     "von 18°."],
             "cobb_satz": "Cobb-Winkel 18° (Th6–Th11).", "ergebnis": "Geringgradige rechtskonvexe Skoliose der BWS.",
             "schluss": "Weitere Winkelmessungen sind den KI-Auswertungsbildern im PACS zu entnehmen.", "coronal": "",
             "anatomisch": True, "kind": False, "achse_normal_weg": True,
             "kruemmungen": [{"cobb": 18, "grad": "geringgradig", "konvex": "rechtskonvex", "region": "BWS",
                              "hoehe": "Th6–Th11", "satz": "Rechtskonvexe skoliotische Krümmung der BWS (Th6–Th11) "
                              "mit einem Cobb-Winkel von 18°.", "ergebnis": "Geringgradige rechtskonvexe Skoliose der "
                              "BWS.", "verlauf": ""}]}
    out.append(dict(
        id="gws-squirrel", name="Gesamte Wirbelsäule – SQUIRREL", leistungen=[gws],
        senf=senf(4, [eintrag("gws", ["Ganzaufnahme der Wirbelsäule a.p."])], [
            "RH 4 · gws · Befund: Leichte skoliotische Fehlhaltung der BWS. Wirbelkörper regelrecht konfiguriert. "
            "Beckenkämme gleich hoch.",
            "RH 4 · gws · Ergebnis: Leichte Skoliose der BWS."]),
        bausteine=[baustein("squirrel", "SQUIRREL", ["rechts"], [
            "Cobb-Winkel 1. Krümmung (T6-T11, rechtskonvex) 18,3° (IB Lab SQUIRREL)."], [], modul_name="SQUIRREL",
            vorwerte=[], befundtext=sq_bt)]))

    lws = L("lws", "LWS", "lendenwirbelsäule_in_2_ebenen")
    out.append(dict(
        id="lws-rho", name="LWS – Rho 8 von 10", leistungen=[lws],
        senf=senf(5, [eintrag("lws", ["Röntgen der LWS in 2 Ebenen"]),
                      abgleich([], ["Rho: Score 8 von 10 (LWS) – Rho-Regel erfüllt, DEXA-Abklärung prüfen"])], [
            "RH 5 · lws · Befund: Osteochondrose L4/5 mit Höhenminderung des Bandscheibenfachs. Spondylarthrose "
            "der unteren LWS. Lot ohne Befund.",
            "RH 5 · lws · Ergebnis: Osteochondrose L4/5, Spondylarthrose. Kontrolle in 12 Monaten empfohlen."]),
        bausteine=[]))

    th = L("thorax", "Thorax p.a. und seitlich", "thorax_in_2_ebenen")
    out.append(dict(
        id="thorax", name="Thorax – ohne IB Lab", leistungen=[th],
        senf=senf(6, [eintrag("thorax", ["Röntgen des Thorax in 2 Ebenen"])], [
            "RH 6 · thorax · Befund: Herz normal groß. Keine Infiltrate, keine Stauungszeichen. Sinus frei.",
            "RH 6 · thorax · Nebenbefund: Degenerative Veränderungen der BWS.",
            "RH 6 · thorax · Ergebnis: Kein Hinweis auf ein akutes kardiopulmonales Geschehen."]),
        bausteine=[]))

    mam = L("mams", "Mammographie bds. Screening", "mammographie_beidseits", "beidseits", mammo="screening")
    vb = ["Im Vergleich zur Voraufnahme vom 12.03.2025:",
          "Mammographie: Beidseits unverändert fibroglanduläres Drüsengewebe, keine suspekten Verdichtungen, keine "
          "suspekten Mikroverkalkungen. Cutis und Subcutis unauffällig.",
          "Ergebnis: Unauffälliger Befund beidseits. ACR B, BI-RADS 2."]
    out.append(dict(
        id="mammo-unauffaellig", name="Mammo unauffällig – Vorbefund + Vara", leistungen=[mam],
        senf=senf(7, [eintrag("mams", ["Mammographie beidseits"], "unauffaellig", "Mammographie",
                              ["RH 7 · mams · unauffällig"]),
                      abgleich(vb + ["Vara: 18 (unauffällig)"])],
                  ["RH 7 · mams · unauffällig"], befund="unauffaellig",
                  vorbefund={"datum": "12.03.2025", "zeilen": vb}),
        bausteine=[]))

    # kaiscribe-kompakt-mammo-n1 (RH-60-artig, 15.12.2026): Senf nennt die Studie nur „Mammo“ (Plaza-Name), Vorbefund im
    # Abgleich-Eintrag, VM-Titel + erster Absatz in einer Zeile → EIN Abschnitt, Langform-Titel, kein Gerüst
    mam3 = L("mams", "Mammographie bds. Screening", "mammographie_beidseits", "beidseits", mammo="screening")
    uso3 = L("uso", "Mamma o.V.", "mammasonographie_beidseits", None, "Sono", 2)
    vb3 = ["Vorbefund vom 20.05.2024 übernommen – bitte prüfen",
           "Mammographie beidseits – Screening und Mammasonographie beidseits Inspektion und Palpation: Unauffällig.",
           "Mammographie: Verglichen zur Voruntersuchung vom 20.05.2024 keine Änderung. Kein suspekter Mikrokalk.",
           "Sonographie: Beidseits einzelne kleine Zysten.",
           "Ergebnis: Fibrozystische Mastopathie beidseits. ACR: 3 BIRADS: 2"]
    ab3 = abgleich(["Vara: neutral (Score 40/100), Dichte ACR c"] + vb3)
    ab3["vorbefund"] = {"datum": "20.05.2024", "vergleich": "20.05.2024", "ersetzt": 1, "sono": True, "zeilen": vb3}
    out.append(dict(
        id="mammo-plaza-name", name="Mammo + Sono – Senf „Mammo“, Vorbefund (ein Abschnitt)", leistungen=[mam3, uso3],
        senf=senf(10, [{"id": "f_mammo", "status": "fertig", "art": "Mammo", "untersuchung": "Mammo",
                        "befund": "unauffaellig", "zeilen": ["RH 10 · Mammo · unauffällig (Vergleich: Voraufnahme vor 2 J)"]},
                       ab3],
                  ["RH 10 · Mammo · unauffällig (Vergleich: Voraufnahme vor 2 J)",
                   "Vara: neutral (Score 40/100), Dichte ACR c"], befund="unauffaellig"),
        bausteine=[]))

    mam2 = L("mams", "Mammographie bds. Screening", "mammographie_beidseits", "beidseits", mammo="screening")
    out.append(dict(
        id="mammo-auffaellig", name="Mammo auffällig – BI-RADS 4, Vara 81", leistungen=[mam2],
        senf=senf(8, [eintrag("mams", ["Mammographie beidseits"], "auffaellig", "Mammographie"),
                      abgleich(["Vara: 81 (auffällig)"])], [
            "RH 8 · mams · Befund: Neu aufgetretene, unscharf begrenzte Verdichtung rechts oben außen von etwa 9 mm. "
            "Links unverändert, keine suspekten Mikroverkalkungen.",
            "RH 8 · mams · Ergebnis: Neue suspekte Verdichtung rechts oben außen. ACR C, BI-RADS 4. Histologische "
            "Abklärung empfohlen."]),
        bausteine=[]))

    lws2 = L("lws", "LWS", "lendenwirbelsäule_in_2_ebenen", ziffer=1)
    bue2 = L("bü", "Beckenübersicht", "beckenübersicht_stehend", ziffer=2)
    out.append(dict(
        id="mehrfach", name="LWS + Becken – zwei Untersuchungen", leistungen=[lws2, bue2],
        senf=senf(9, [eintrag("lws,bü", ["Röntgen der LWS in 2 Ebenen", "Röntgen des Beckens"])], [
            "RH 9 · lws · Befund: Mehrsegmentale Osteochondrose L3–S1. Aortensklerose.",
            "RH 9 · lws · Ergebnis: Mehrsegmentale Osteochondrose der unteren LWS.",
            "RH 9 · bü · unauffällig"]),
        bausteine=[baustein("hippo", "HIPPO", ["rechts", "links"], [
            "LCE-Winkel nach Wiberg rechts 33,0° (IB Lab HIPPO).", "LCE-Winkel nach Wiberg links 32,1° (IB Lab HIPPO).",
            "Beckenhöhendifferenz 2 mm (IB Lab HIPPO)."], [], vorwerte=[],
            befundtext={"format": 1, "saetze": ["Der LCE-Winkel beträgt rechts 33° und links 32°."], "ergebnis": "",
                        "schluss": "LCE = lateraler Center-Edge-Winkel nach Wiberg. Weitere Winkelmessungen sind den "
                        "KI-Auswertungsbildern im PACS zu entnehmen.", "kind": False, "becken": True,
                        "ergebnis_becken": []}, ziffer=2)]))
    return out


# ───────────────────────────── rechnen ─────────────────────────────
def ctx_fuer(leistungen, bausteine):
    return pl.Kontext(templates=T, display_names=DISPLAY, prompt="", llm=lambda p: "", log=lambda *a: None,
                      cas=cv.CasHinweis(leistungen, T),
                      ibl=I.IblKontext(bausteine, cas_leistungen=leistungen) if bausteine else None)


def vorschlag(f, senf_d):
    bs = I.aus_liste(copy.deepcopy(f["bausteine"])) if f["bausteine"] else []
    return K.vorschlag(f["leistungen"], T, senf=senf_d, ctx=ctx_fuer(f["leistungen"], bs), ibl_bausteine=bs).text


def ohne_vara(senf_d):
    d = copy.deepcopy(senf_d)
    d["zeilen"] = [z for z in d.get("zeilen", []) if "Vara:" not in z]
    for e in d.get("eintraege", []):
        e["zeilen"] = [z for z in e.get("zeilen", []) if "Vara:" not in z]
    return d


def bloecke(senf_d, leistungen):
    st = K.senf_stand(senf_d, leistungen)
    return [{"name": b.name, "befund": b.befund, "neben": b.neben, "ergebnis": b.ergebnis, "vara": b.vara,
             "pruef": b.pruef} for b in st.bloecke] if st else []


def fall_json(f):
    voll = vorschlag(f, f["senf"])
    ohne = vorschlag(f, None)
    vara = K.vara_erwartet(f["leistungen"])
    ov = ohne_vara(f["senf"])
    d = {
        "id": f["id"], "name": f["name"],
        "kopf": K.kopf_text(f"Test {len(_FAELLE_JSON) + 1}", [x["text"] for x in f["leistungen"]]),
        "untersuchungen": [x["text"] for x in f["leistungen"]],
        "ibl": sorted(K.ibl_erwartet(f["leistungen"], T)), "ibl_da": bool(f["bausteine"]),
        "vara": vara, "mammo": vara,
        "vorschlag": voll, "ohne_senf": ohne,
        "ohne_vara": vorschlag(f, ov) if vara else voll,
        "senf": bloecke(f["senf"], f["leistungen"]),
        "senf_ohne_vara": bloecke(ov, f["leistungen"]) if vara else None,
    }
    _FAELLE_JSON.append(d)
    return d


_FAELLE_JSON = []


def gemeinsam(fj):
    """Gemeinsame Fälle für web_app/kompakt_test.mjs – Eingaben + Erwartung aus kompakt.py."""
    g = {"senf_nachtrag": [], "wert_setzen": [], "werte_lesen": [], "lampe": [], "kopf": [], "pruefzeilen": []}
    for f, d in zip(faelle(), fj):
        peter = d["ohne_senf"].replace("## Ergebnis", "Zusätzlich diktiert: Weichteile unauffällig.\n\n## Ergebnis", 1)
        for text in (d["ohne_senf"], peter, d["vorschlag"]):
            einf, keys = K.senf_nachtrag(text, f["senf"], f["leistungen"])
            neu = K.einfuegungen_anwenden(text, einf)
            einf2, _k = K.senf_nachtrag(neu, f["senf"], f["leistungen"], gesehen=keys)
            g["senf_nachtrag"].append({"fall": d["id"], "text": text, "einf": [[p, z] for p, z in einf],
                                       "neu": neu, "keys": sorted(keys), "zweiter": [[p, z] for p, z in einf2]})
        for text in (d["vorschlag"], d["ohne_senf"]):
            g["werte_lesen"].append({"text": text, "werte": K.werte_lesen(text)})
            g["pruefzeilen"].append({"text": text, "zeilen": K.pruefzeilen(text)})
            if d["mammo"]:
                for art, wert in (("birads", "1"), ("birads", "4"), ("acr", "C"), ("acr", "A")):
                    g["wert_setzen"].append({"text": text, "art": art, "wert": wert, "neu": K.wert_setzen(text, art, wert)})
    for text in ("## Mammographie beidseits\n\n## Befund\nUnauffällig.\n\n## Ergebnis\nUnauffälliger Befund.",
                 "## Mammographie beidseits\n\n## Befund\nUnauffällig.\n\n## Ergebnis\n1. Zyste rechts.\n2. ACR B.",
                 "Freitext ohne Abschnitte, BI-RADS 3.", "",
                 # kaiscribe-kompakt-mammo-n1: Hausform alter Briefe „ACR: 3 BIRADS: 2“ / „ACR: 22 BIRADS: 22“ (re/li gleich)
                 "## Mammographie beidseits\n\n## Befund\nVara: neutral, Dichte ACR c\n\n## Ergebnis\nMastopathie. ACR: 3 BIRADS: 2",
                 "## Mammographie beidseits\n\n## Befund\nVara: neutral, Dichte ACR d\n\n## Ergebnis\nUnauffällig. ACR: 22 BIRADS: 22",
                 "## Mammographie beidseits\n\n## Befund\nX.\n\n## Ergebnis\nBefund. ACR: 23 BIRADS: 12"):
        for art, wert in (("birads", "2"), ("acr", "D")):
            g["wert_setzen"].append({"text": text, "art": art, "wert": wert, "neu": K.wert_setzen(text, art, wert)})
        g["werte_lesen"].append({"text": text, "werte": K.werte_lesen(text)})
    N, W, D, E, F = K.NICHT, K.WARTET, K.DA, K.EINGEBAUT, K.FEHLER
    for z in ({}, {"senf": W}, {"senf": E, "ibl": D}, {"senf": E, "ibl": E, "vara": N}, {"senf": F, "ibl": W},
              {"senf": E, "vara": F}, {"senf": N, "ibl": N, "vara": N}, {"senf": W, "vara": W}):
        for zeiten, gruende in (({}, {}), ({"senf": "08:12", "ibl": "08:13"}, {"vara": "keine Vara-Zeile nach 15 min",
                                                                              "ibl": "nicht im Auftrag"})):
            g["lampe"].append({"zustaende": z, "zeiten": zeiten, "gruende": gruende, "farbe": K.lampe(z),
                               "text": K.lampe_text(z, zeiten, gruende)})
    for nr, labels in (("20261123044", ["Fuß bds."]), ("Test 3", ["Knie re."]), ("4711", []),
                       ("Test 9", ["LWS", "Beckenübersicht", "Hand", "Knie", "Fuß"]), ("", ["Thorax"])):
        g["kopf"].append({"nr": nr, "labels": labels, "kopf": K.kopf_text(nr, labels), "rh": K.rh_text(nr)})
    return g


def bauen():
    _FAELLE_JSON.clear()
    fj = [fall_json(f) for f in faelle()]
    meta = {"hinweis": "Synthetische Testfälle (kaiscribe-kompakt-handy-n1) – keine Patientendaten. Erzeugt mit "
                       "tools/kompakt_testfaelle.py aus source_code/kompakt.py (gleiche Logik wie die EXE).",
            "farben": K.FARBEN, "pruef": K.PRUEF}
    return ({"meta": meta, "faelle": fj}, gemeinsam(fj))


def text(d):
    return json.dumps(d, ensure_ascii=False, indent=1) + "\n"


def main():
    faelle_d, gem_d = bauen()
    if "--pruefen" in sys.argv:
        alt = [p.read_text(encoding="utf-8") if p.exists() else "" for p in (ZIEL_FAELLE, ZIEL_GEMEINSAM)]
        ok = alt == [text(faelle_d), text(gem_d)]
        print("✅ Testfälle = Python-Stand" if ok else "❌ Testfälle veraltet – python3 tools/kompakt_testfaelle.py")
        return 0 if ok else 1
    ZIEL_FAELLE.write_text(text(faelle_d), encoding="utf-8")
    ZIEL_GEMEINSAM.write_text(text(gem_d), encoding="utf-8")
    for f in faelle_d["faelle"]:
        print(f"── {f['id']} · {f['kopf']} · IB Lab {f['ibl']} · Vara {f['vara']}\n{f['vorschlag']}\n")
    print(f"{len(faelle_d['faelle'])} Fälle, {sum(len(v) for v in gem_d.values())} gemeinsame Prüfungen")
    return 0


if __name__ == "__main__":
    sys.exit(main())
