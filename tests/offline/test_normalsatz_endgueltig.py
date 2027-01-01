"""kaiscribe-normalsatz-endgueltig-n1 (Georg Riegler 20.12.2026 09:54: „Die Normalsatzprüfung muss immer greifen. Bei jedem
Befund. Fixiere das endgültig!“, Regel normalsatz-endgueltig).

A  Architektur: jeder Ausgang in normalgeruest.AUSGAENGE ruft normalsatz_abgleich (AST), jede Weiterleitung ruft ihr Ziel,
   und JEDER Aufruf eines Befund-Moduls (nur_befund, kompakt, normalgeruest, pipeline, nb_sitzung) aus den Einstiegen der
   EXE und der Übung ist eingeordnet (Ausgang / Weiterleitung / ohne Befundtext mit Grund). Ein neuer Pfad, der nicht
   eingeordnet ist, macht den Test rot – er muss den Abgleich rufen oder begründet ausgenommen werden.
B  Verhalten: RH22 (Coxarthrose li/re + ISG-Arthrose), Seite kürzen, Marke kürzen, Kombi Becken + Hüfte, Ergebnis zählt
   für den Befund, Lunge quer (Pneumothorax), Mammographie unberührt, diktierte Sätze bleiben (→ Prüfzeile), ohne
   Pathologie Zeichen für Zeichen gleich, Schalter je Kürzel, Gate-Prüfung normalsatz_widersprueche.
Aufruf: python3 tests/offline/test_normalsatz_endgueltig.py"""
import ast
import warnings
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import normalgeruest as ng  # noqa: E402

warnings.simplefilter("ignore", SyntaxWarning)   # RaKScribe.py (fremd) beim AST-Lesen
fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else detail)
    fails += 0 if ok else 1


MODULE = {"nur_befund", "kompakt", "normalgeruest", "pipeline", "nb_sitzung"}
EINSTIEGE = ["source_code/RaKScribe.py", "source_code/nb_sitzung.py", "tools/uebung/befund_kette.py",
             "tools/uebung/uebung_dienst.py"]
# Weiterleitung → Ziel (der Ausgang mit Abgleich liegt dahinter)
WEITER = {("nur_befund", "fall_rendern"): "rendern", ("nur_befund", "rendern"): "_rendern",
          ("nur_befund", "_rendern"): "_rendern_kern",
          ("kompakt", "kette_sitzung"): "Sitzung", ("kompakt", "kette_rechnen"): "fall_rendern",
          ("nb_sitzung", "Sitzung"): "fall_rendern"}
# Aufrufe ohne (neuen) Befundtext – je mit Grund
OHNE = {
    ("kompakt", "frage_kurz"): "Kopfzeile (Fragestellung laut Schein)", ("kompakt", "schein_frage"): "liest Schein-Datei",
    ("kompakt", "ansicht"): "Ansicht-Schalter", ("kompakt", "herkunft_text"): "Herkunft-Anzeige",
    ("kompakt", "ibl_erwartet"): "Lämpchen", ("kompakt", "ibl_zustand"): "Lämpchen", ("kompakt", "kette_an"): "Schalter",
    ("kompakt", "kette_fall"): "Schalter", ("kompakt", "kopf_text"): "Kopfzeile", ("kompakt", "lampe"): "Lämpchen",
    ("kompakt", "lampe_text"): "Lämpchen", ("kompakt", "pruefzeilen"): "liest Prüfzeilen",
    # kaiscribe-senf-korrigieren-pruefzeile-n1: EOL trennt nur „⚠“-Zeilen ab (Text sonst unverändert, schon abgeglichen)
    ("nur_befund", "handsatz_an"): "Schalter",
    ("nur_befund", "ohne_punktrest"): "nimmt nur einen einzeln stehenden Punkt aus dem Stand vor dem Rechnen (zusatzdiktat-n1)",
    ("nur_befund", "texte_vorarbeit"): "löst Ansagen/Aufzählungen im Diktat auf, der Befund entsteht danach in fall_rendern",
    ("nur_befund", "pruefzeilen"): "liest Prüfzeilen", ("nur_befund", "pruef_notiz"): "Notiz-Format",
    ("nur_befund", "ansagen"): "löst Ansagen im Diktat auf (senf-ansage-prueffaelle-n1), der Befund entsteht danach in fall_rendern",
    ("nur_befund", "mammo_anzeige"): "nimmt nur die Zeile „Vorbefund vom … übernommen“ aus dem fertigen Text (mammo-befundkonstanz-n1)",
    ("nur_befund", "mammo_marke_zurueck"): "setzt nur diese Zeile als Kennzeichen zurück (Mammographie, eigene Regeln §14)",
    ("nur_befund", "ohne_pruefzeilen"): "nimmt nur ⚠-Zeilen aus dem fertigen Text",
    ("kompakt", "senf_auffaellig_schluessel"): "Schlüssel", ("kompakt", "senf_hat_vara"): "Schalter",
    ("kompakt", "senf_schluessel"): "Schlüssel", ("kompakt", "vara_erwartet"): "Lämpchen",
    ("kompakt", "werte_lesen"): "liest ACR/BI-RADS",
    ("kompakt", "senf_nachtrag"): "nur „⚠ Prüfen: Senf …“-Zeilen (Text bleibt; Prüfzeilen ignoriert der Abgleich)",
    ("kompakt", "einfuegungen_anwenden"): "fügt nur die Prüfzeilen von senf_nachtrag ein",
    ("kompakt", "wert_setzen"): "ACR/BI-RADS-Wert (Mammographie, eigene Regeln §14)",
    ("kompakt", "kette_anzeige"): "nur Format (Nummern, Leerzeilen) eines Stands der Kette (Abgleich davor)",
    # kaiscribe-ganzes-diktat-ordi-n1: gerechnet wird in Sitzung/fall_rendern
    ("nb_sitzung", "KeineKI"): "Fehlerklasse", ("nb_sitzung", "ganz_schalter"): "Schalter-Datei",
    ("nb_sitzung", "texte_laden"): "liest die Wortlautliste",
    # kaiscribe-ordi-gleichstand-n1
    ("nb_sitzung", "funktionen_schalter"): "Schalter-Datei", ("nb_sitzung", "ohne_vorlage_an"): "Schalter", ("nb_sitzung", "birads_laden"): "liest die Merkmaldatei",
    ("nb_sitzung", "birads_an_lesen"): "Schalter-Datei", ("nb_sitzung", "birads_an_schreiben"): "Schalter-Datei",
    ("nb_sitzung", "cursor_aus"): "sucht nur die Cursorstelle", ("nb_sitzung", "unten"): "Zeilen unter dem Befund (Anzeige)",
    ("nb_sitzung", "alte_ansicht_heraus"): "Ansicht", ("nb_sitzung", "ansicht_an"): "Schalter",
    ("nb_sitzung", "ereignis_aus"): "Leisten-Ereignis", ("nb_sitzung", "leiste"): "Leiste",
    ("nb_sitzung", "sono_im_text"): "Leiste (Knopf zeigen?)",
    ("nb_sitzung", "leisten_text"): "Leiste", ("nb_sitzung", "marke_aus"): "Marke", ("nb_sitzung", "marken"): "Marken",
    ("nb_sitzung", "schalter_lesen"): "Schalter", ("nb_sitzung", "schalter_schreiben"): "Schalter",
    ("nb_sitzung", "spickzettel"): "Hilfe", ("nb_sitzung", "status_text"): "Statuszeile",
    ("nb_sitzung", "titel_am_cursor"): "Titel lesen", ("nb_sitzung", "tooltip"): "Hilfe",
    ("nb_sitzung", "vorschau_an"): "Schalter", ("nb_sitzung", "vorschau_heraus"): "Vorschau-Ansicht",
    ("normalgeruest", "emphysem_wortlaut"): "nur Erkennung: ist der Satz ein Emphysem? (auflisten, Text bleibt)",
    ("normalgeruest", "aktiv"): "Schalter", ("normalgeruest", "graue_stellen"): "Markierung",
    ("normalgeruest", "mammo_an"): "Schalter", ("normalgeruest", "mammo_auftrag"): "Schalter",
    ("normalgeruest", "mammo_maske_aus"): "Mammo-Maske (eigene Regeln §14)", ("normalgeruest", "normal_saetze"): "Menge",
    ("normalgeruest", "team_schreiben"): "Team-Datei", ("normalgeruest", "tk_index"): "Cursor",
    ("nur_befund", "ziel_lesen"): "Vidierliste/Schreibraum", ("nur_befund", "ziel_schreiben"): "Vidierliste/Schreibraum",
    ("nur_befund", "EolVormerkung"): "EOL-Vormerkung", ("nur_befund", "aktiv"): "Schalter", ("nur_befund", "funktion_an"): "Schalter",
    ("nur_befund", "regeln"): "Regeldatei", ("nur_befund", "saetze"): "Satzgrenzen",
    ("nur_befund", "intern_aus_text"): "Format intern",
    ("pipeline", "Kontext"): "Kontext-Objekt",
    ("pipeline", "nur_text_aus_diktat"): "„Nur Text“ ohne Vorlage – keine Normalsätze",
}


def _funktion(modul, name):
    pfad = ROOT / "source_code" / f"{modul}.py"
    baum = ast.parse(pfad.read_text(encoding="utf-8"))
    for n in ast.walk(baum):
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == name:
            return n
    return None


def _ruft(knoten, name):
    for n in ast.walk(knoten):
        if isinstance(n, ast.Call):
            f = n.func
            if (isinstance(f, ast.Attribute) and f.attr == name) or (isinstance(f, ast.Name) and f.id == name):
                return True
    return False


# ── A Architektur ──
check("A AUSGAENGE nicht leer", len(ng.AUSGAENGE) >= 6, ng.AUSGAENGE)
for modul, funktion in ng.AUSGAENGE:
    fn = _funktion(modul, funktion)
    ok = fn is not None and (_ruft(fn, "normalsatz_abgleich") or _ruft(fn, "_normalsatz_abgleich"))
    check(f"A Ausgang {modul}.{funktion} ruft normalsatz_abgleich", ok)
for (modul, funktion), ziel in WEITER.items():
    fn = _funktion(modul, funktion)
    check(f"A Weiterleitung {modul}.{funktion} → {ziel}", fn is not None and _ruft(fn, ziel))
ausgang = {tuple(x) for x in ng.AUSGAENGE} | {("nur_befund", "_rendern")}
gefunden = set()
for d in EINSTIEGE:
    baum = ast.parse((ROOT / d).read_text(encoding="utf-8"))
    alias = {}
    for n in ast.walk(baum):
        if isinstance(n, ast.Import):
            for a in n.names:
                if a.name in MODULE:
                    alias[a.asname or a.name] = a.name
    for n in ast.walk(baum):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name) \
                and n.func.value.id in alias:
            gefunden.add((alias[n.func.value.id], n.func.attr, d))
offen = sorted({(m, f, d) for m, f, d in gefunden if (m, f) not in ausgang and (m, f) not in WEITER and (m, f) not in OHNE})
check("A jeder Befund-Pfad aus EXE/Übung eingeordnet (neuer Pfad → Abgleich rufen oder in OHNE begründen)", not offen,
      offen)
check("A Einstiege gefunden (Aufrufe erkannt)", len(gefunden) >= 40, len(gefunden))

# ── B Verhalten ──
RH22 = """## Beckenübersicht und Hüftgelenke beidseits in 2 Ebenen

## Befund
Skelett: Symmetrische Beckenform. Mineralgehalt und Knochenstruktur regelrecht. Geringgradige Coxarthrose links und mäßiggradige rechts. Geringe kaudal betonte SI-Gelenksarthrose beidseits.
Hüftgelenke: Gelenkflächen glatt und kongruent, Gelenkspalten normal weit.
Iliosakralgelenke und Symphysenspalt: Normal weit, glatt und scharf begrenzt.
Weichteile: Unauffällig.

## Ergebnis
1. Geringgradige Coxarthrose links und mäßiggradige rechts.
2. Geringe kaudal betonte SI-Gelenksarthrose beidseits."""
neu, h = ng.normalsatz_abgleich(RH22, "rg")
check("B RH22: Hüft-Normalsatz weg", "Gelenkspalten normal weit" not in neu, neu)
check("B RH22: ISG/Symphyse → nur Symphysenspalt", "\nSymphysenspalt: Normal weit, glatt und scharf begrenzt." in neu
      and "Iliosakralgelenke" not in neu, neu)
check("B RH22: Rest unverändert", "Mineralgehalt und Knochenstruktur regelrecht." in neu and "Weichteile: Unauffällig." in neu)
check("B RH22: kein Hinweis nötig", h == [], h)
check("B Gate vorher 2, nachher 0", len(ng.normalsatz_widersprueche(RH22)) == 2 and ng.normalsatz_widersprueche(neu) == [],
      ng.normalsatz_widersprueche(RH22))
check("B idempotent", ng.normalsatz_abgleich(neu, "rg")[0] == neu)
LI = RH22.replace(" und mäßiggradige rechts", "").replace("SI-Gelenksarthrose beidseits", "SI-Gelenksarthrose links")
neu_li, _h = ng.normalsatz_abgleich(LI, "rg")
check("B nur links: Hüfte rechts bleibt", "Hüftgelenk rechts: Gelenkflächen glatt und kongruent, Gelenkspalt normal weit." in neu_li,
      neu_li)
check("B nur links: ISG rechts + Symphyse bleiben", "Iliosakralgelenk rechts und Symphysenspalt: Normal weit" in neu_li, neu_li)
NUR_ERG = RH22.replace(" Geringgradige Coxarthrose links und mäßiggradige rechts. Geringe kaudal betonte SI-Gelenksarthrose "
                       "beidseits.", "")
neu_e, _h = ng.normalsatz_abgleich(NUR_ERG, "rg")
check("B Diagnose nur im Ergebnis zählt für den Befund", "Gelenkspalten normal weit" not in neu_e, neu_e)
check("B Schalter: Kürzel ohne Regel → unverändert", ng.normalsatz_abgleich(RH22, "xx")[0] == RH22)
NORMAL = RH22.split("## Befund")[0] + """## Befund
Hüftgelenke: Gelenkflächen glatt und kongruent, Gelenkspalten normal weit.

## Ergebnis
Regelrechte Darstellung."""
check("B ohne Pathologie Zeichen für Zeichen gleich", ng.normalsatz_abgleich(NORMAL, "rg") == (NORMAL, []))
KOMBI = """## Beckenübersicht stehend

## Befund
Anatomisch normale und symmetrische Form des Beckenskeletts. Normal konfigurierte, glatte Gelenkflächen mit allseits normal weitem Gelenkspalt. Das Os sacrum ist unauffällig.

## Ergebnis
Regelrechte Darstellung des Beckens.


## Hüftgelenk links in 2 Ebenen

## Befund
Der CCD-Winkel ist im Normbereich. Mäßiggradige Gelenksspaltverschmälerung mit multiplen Osteophyten.

## Ergebnis
Mäßiggradige Coxarthrose links."""
neu_k, _h = ng.normalsatz_abgleich(KOMBI, "kp")
check("B Kombi Becken + Hüfte: Gelenkspalt-Satz im Becken weg", "allseits normal weitem Gelenkspalt" not in neu_k
      and "Das Os sacrum ist unauffällig." in neu_k, neu_k)
THX = """## Thorax in 2 Ebenen

## Befund
Die Sinus beidseits frei. Die Lungenfelder und Gefäßzeichnung von unauffälliger Struktur und Helligkeit. Pneumothorax rechts apikal mit 20 mm.

## Ergebnis
Pneumothorax rechts apikal mit 20 mm.


## Knöcherner Hemithorax rechts

## Befund
Normale Abbildung der Weichteile und der mitdargestellten Anteile von Lunge, Herz und Mediastinum.

## Ergebnis
Unauffälliger Befund."""
neu_t, _h = ng.normalsatz_abgleich(THX, "rg")
check("B Pneumothorax: Lungen-Normalsatz weg, Aufzählung ohne Lunge",
      "Lungenfelder" not in neu_t and "Anteile von Herz und Mediastinum." in neu_t, neu_t)
MAMMO = """## Mammographie beidseits

## Befund
Kein Nachweis von Herdbefunden. Gruppierter Mikrokalk links.

## Ergebnis
BI-RADS 4."""
check("B Mammographie unberührt", ng.normalsatz_abgleich(MAMMO, "rg")[0] == MAMMO)
neu_s, h_s = ng.normalsatz_abgleich(RH22, "rg", geschuetzt=["Hüftgelenke: Gelenkflächen glatt und kongruent, Gelenkspalten "
                                                              "normal weit."])
check("B diktierter Normalsatz bleibt → genau eine Prüfzeile", "Gelenkspalten normal weit" in neu_s and len(h_s) == 1
      and "bitte prüfen" in h_s[0], (neu_s, h_s))
check("B Artikulation bleibt neben Arthrose/Valgus", "Regelrechte Artikulation" in ng.normalsatz_abgleich(
    "## Ganzbeinaufnahme\n\n## Befund\nGelenke: Regelrechte Artikulation in Articulatio coxae und genus.\n\n## Ergebnis\n"
    "Valgusfehlstellung links. Gonarthrose links.", "rg")[0])
print("FAILS", fails)
sys.exit(1 if fails else 0)
