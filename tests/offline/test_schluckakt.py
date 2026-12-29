"""Gate Satz-Bibliothek Schluckakt/Ösophagus (kaiscribe-schluckakt-pathobausteine-n1, Georg 11.12.2026; freigegeben 29.12.2026,
kaiscribe-schluckakt-frei-n1: Abschnitt 6 = Erkennung über alle 24 Pathologien, im Zweifel bleibt der diktierte Satz wörtlich).
Fixtures anonym (erfundene Diktate, keine Patientendaten): Achalasie allein; Zenker + Penetration; Reflux + Hiatushernie +
tertiäre Kontraktionen; Normal. Dazu: Schalter aus = keine Wirkung, Verneinung, Grad/Größe nur wenn diktiert, Prüfzeile.
Aufruf: python3 tests/offline/test_schluckakt.py"""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import schluckakt as S  # noqa: E402

T = json.loads((ROOT / "templates.json").read_text(encoding="utf-8"))
VIDEO = T["videokinematographie_schluckakt"]
BREI = T["durchleuchtung:_ösophagus-breischluck"]
D = S.daten()
fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else detail)
    fails += (not ok)


def lauf(v, diktat):
    return S.anwenden(v["body"], v["ergebnis"], diktat, erzwingen=True)


# 0. Freigabe Georg 29.12.2026; Schalter aus = Kette unverändert
check("aktiv mit Georgs Freigabe", D.get("aktiv") is True and D.get("freigabe") == "Georg 29.12.2026")
check("Schalter aus: keine Wirkung", S.anwenden(VIDEO["body"], VIDEO["ergebnis"], "Achalasie.", d=dict(D, aktiv=False)) is None)
ids = [p["id"] for p in D["pathologien"]]
check("ids eindeutig", len(ids) == len(set(ids)))
check("jede Pathologie mit Quelle", all(p.get("quelle", {}).get("eigene") or p.get("quelle", {}).get("internet")
                                        for p in D["pathologien"]))
for v, name in ((VIDEO, "Video"), (BREI, "Breischluck")):
    for slot in ("oesophagus", "reflux"):
        check(f"{name}: Normalsatz „{slot}“ gefunden", S.re.search(D["slots"][slot], v["body"]) is not None)

# 1. Normal: Text Zeichen für Zeichen unverändert
r = lauf(VIDEO, "Unauffälliger Schluckakt, keine Penetration oder Aspiration, kein Reflux, keine Hiatushernie.")
check("Normal: Befund unverändert", r["body"] == VIDEO["body"], r["body"])
check("Normal: Ergebnis unverändert", r["ergebnis"] == VIDEO["ergebnis"], r["ergebnis"])
check("Normal: keine Treffer", r["treffer"] == [], r["treffer"])

# 2. Achalasie allein
r = lauf(VIDEO, "Achalasie.")
check("Achalasie: ersetzt Peristaltik-Satz", "Die Oesophagusperistaltik regelrecht." not in r["body"]
      and "Bild einer Achalasie." in r["body"], r["body"])
check("Achalasie: widersprechender Oesophagus-Normalsatz weg", "gut entfaltbar, glatt begrenzt" not in r["body"], r["body"])
check("Achalasie: übrige Normalsätze bleiben", "Der pharyngooesophageale Sphincter öffnet zeitgerecht und vollständig."
      in r["body"] and "kein gastrooesophagealer Reflux nachweisbar" in r["body"])
check("Achalasie: Ergebnis ein Punkt ohne Nummer", r["ergebnis"] == "Achalasie.", r["ergebnis"])
check("Achalasie: nichts dazuerfunden (Dilatation/Vogelschnabel/Grad)",
      not any(w in r["body"] for w in ("Dilatation", "Vogelschnabel", "Mäßig", "deutlich")), r["body"])
r = lauf(VIDEO, "Mäßiggradige Achalasie mit Dilatation auf 4 cm und Vogelschnabel.")
check("Achalasie diktiert mit Details", "Bild einer mäßiggradigen Achalasie mit Dilatation des Oesophagus auf bis zu 4 cm, "
      "glatter, spitz zulaufender Engstellung des oesophagogastralen Übergangs („Vogelschnabel“)." in r["body"], r["body"])
check("Achalasie Grad im Ergebnis", r["ergebnis"] == "Mäßiggradige Achalasie.", r["ergebnis"])

# 3. Zenker + Penetration (Verneinung „keine Aspiration, jedoch …“)
r = lauf(VIDEO, "Kleines Zenker Divertikel mit 8 mm. Keine Aspiration, jedoch geringe intradeglutitive Penetration, Rosenbek 3.")
check("Z+P: beide erkannt, Aspiration nicht", sorted(r["treffer"]) == ["penetration", "zenker"], r["treffer"])
check("Z+P: Zenker nach dem Sphincter-Satz", "öffnet zeitgerecht und vollständig. Es zeigt sich ein kleines Zenker'sches "
      "Divertikel mit 8 mm." in r["body"], r["body"])
check("Z+P: Penetration nach dem Epiglottis-Satz", "Die Kippung der Epiglottis unter die Horizontale. Geringe intradeglutitive "
      "Penetration von Kontrastmittel in den supraglottischen Larynx (Rosenbek Score 3)." in r["body"], r["body"])
check("Z+P: Ergebnis nummeriert", r["ergebnis"] == "1. Kleines Zenker'sches Divertikel mit 8 mm.\n"
      "2. Geringe intradeglutitive Penetration in den supraglottischen Larynx (Rosenbek Score 3).", r["ergebnis"])

# 4. Reflux + Hiatushernie + tertiäre Kontraktionen (Breischluck-Vorlage ohne Peristaltik-Satz)
r = lauf(BREI, "Reflux im Wasser-Siphon-Test bis ins mittlere Drittel. Kleine axiale Hiatushernie. "
               "Tertiäre Kontraktionen im distalen Ösophagus.")
check("R+H+T: alle drei", sorted(r["treffer"]) == ["hiatushernie", "reflux", "tertiaer"], r["treffer"])
check("R+H+T: Reflux-Satz ersetzt (Siphon-Variante)", "jedoch im Rahmen des Wasser-Siphon-Tests ein gastrooesophagealer "
      "Reflux bis ins mittlere Oesophagusdrittel erkennbar." in r["body"]
      and "Auch im Rahmen des Wasser-Siphon-Tests kein" not in r["body"], r["body"])
check("R+H+T: Hernie nach dem Oesophagus-Satz", "Schleimhautbeschlagsbild. Es zeigt sich eine kleine axiale Hiatushernie."
      in r["body"], r["body"])
check("R+H+T: tertiäre Kontraktionen im Befund", "Tertiäre Kontraktionen im distalen Oesophagus." in r["body"], r["body"])
check("R+H+T: Ergebnis 3 Punkte nach Bedeutung", r["ergebnis"] == "1. Kleine axiale Hiatushernie.\n"
      "2. Tertiäre Kontraktionen des distalen Oesophagus.\n3. Gastrooesophagealer Reflux im Rahmen des Wasser-Siphon-Tests.",
      r["ergebnis"])
r = lauf(VIDEO, "Reflux im Wasser-Siphon-Test.")
check("Reflux allein = bestehende Hausform", "Bei Kopftieflagerung sowie unter Provokation kein gastrooesophagealer Reflux "
      "nachweisbar, jedoch im Rahmen des Wasser-Siphon-Tests ein gastrooesophagealer Reflux erkennbar." in r["body"]
      and r["ergebnis"] == "Gastrooesophagealer Reflux im Rahmen des Wasser-Siphon-Tests.", r["body"] + " | " + r["ergebnis"])

# 5. Weitere Regeln
r = lauf(VIDEO, "Stille Aspiration postdeglutitiv. Retention in den Valleculae. Sphinkter öffnet verzögert. Divertikel 2 cm.")
check("stille Aspiration → ohne adäquaten Hustenreiz", "Postdeglutitive Aspiration von Kontrastmittel in die Trachea ohne "
      "adäquaten Hustenreiz." in r["body"], r["body"])
check("Sphincter: nur „verzögert“ diktiert", "Der pharyngooesophageale Sphincter öffnet verzögert." in r["body"]
      and "Verzögerte Öffnung des pharyngooesophagealen Sphincters." in r["ergebnis"], r["body"] + r["ergebnis"])
check("Retention ohne Grad bleibt ohne Grad", "Kontrastmittelretention in den Valleculae." in r["body"]
      and "Geringe Kontrastmittelretention" not in r["body"], r["body"])
check("Divertikel ohne Lage → Prüfzeile", any("Lage unklar – bitte prüfen" in z for z in r["pruefzeilen"]), r["pruefzeilen"])
check("übriger Oesophagus bei lokalem Befund", "Der übrige Oesophagus in allen Abschnitten" in r["body"], r["body"])
r = lauf(VIDEO, "Zenker-Divertikel mit Kontrastmittelretention.")
check("Retention im Zenker zählt nicht als Valleculae-Retention", r["treffer"] == ["zenker"]
      and "Es zeigt sich ein Zenker'sches Divertikel mit Kontrastmittelretention." in r["body"], r)
r = lauf(VIDEO, "Keine Achalasie, kein Zenker, keine Hiatushernie.")
check("Verneinungen ändern nichts", r["body"] == VIDEO["body"] and r["ergebnis"] == VIDEO["ergebnis"], r)

# 6. Erkennung (kaiscribe-schluckakt-frei-n1): im Zweifel wörtlich – der Satz kommt NICHT aus der Bibliothek
JE = {   # je Pathologie: einfaches Diktat, das den Bibliothekssatz auslöst
    "achalasie": "Achalasie", "aspiration": "Geringe Aspiration", "penetration": "Geringe Penetration",
    "zenker": "Kleines Zenker-Divertikel", "sphincter": "Dyskinesie des oberen Ösophagussphinkters",
    "crico_bar": "Cricopharyngeal bar", "retention": "Geringe Retention in den Valleculae",
    "boluskontrolle": "Verminderte orale Boluskontrolle", "leaking": "Geringes Leaking",
    "ausloesung": "Verzögerte Schluckauslösung", "hyoid": "Eingeschränkte Hebung von Hyoid und Larynx",
    "epiglottis": "Verminderte Kippung der Epiglottis", "pharyngozele": "Laterale Pharyngozele rechts",
    "tertiaer": "Tertiäre Kontraktionen", "spasmus": "Diffuser Ösophagusspasmus",
    "motilitaet": "Motilitätsstörung des Ösophagus", "hiatushernie": "Kleine Hiatushernie",
    "reflux": "Reflux im Wasser-Siphon-Test", "web": "Web im proximalen Ösophagus", "schatzki": "Schatzki-Ring",
    "stenose": "Stenose des distalen Ösophagus", "osteophyten": "Impression des Ösophagus durch Spondylophyten",
    "divertikel": "Epiphrenisches Divertikel", "oesophagitis": "Zeichen einer Refluxösophagitis"}
check("Matrix nennt alle Pathologien", sorted(JE) == sorted(ids), set(ids) ^ set(JE))
RAHMEN = ["{} nicht nachweisbar.", "{} ist nicht nachweisbar.", "{} kann nicht nachgewiesen werden.", "{} nicht erkennbar.",
          "{}: nein.", "{} ausgeschlossen.", "Kein Nachweis von {}.", "Kein Hinweis auf {}.", "Ausschluss {}.",
          "Verdacht auf {}.", "V. a. {}.", "V.a. {}.", "DD {}.", "{}, DD Motilitätsstörung.", "Fraglich {}.", "{} fraglich.", "{}?",
          "Mögliche {}.", "{} möglich.", "{} nicht auszuschließen.", "Am ehesten {}.", "Wahrscheinlich {}.", "{} denkbar.",
          "Bekannt {}.", "Bekannte {}, unverändert.", "{} unverändert.", "{} im Verlauf größenprogredient.", "{}, idem.",
          "Zustand nach {}.", "Z. n. {}.", "Z.n. Operation bei {}.", "Zustand nach {}-Operation.", "{} operiert.",
          "Früher {}.", "{} in der Voruntersuchung.", "{}, rückläufig.", "Anamnestisch {}.", "Zuweisung wegen {}.",
          "Fragestellung: {}.", "{}. Nicht nachweisbar.", "{}. Unverändert.", "{}. Fraglich.", "{} gegenüber 2024 zunehmend.",
          "{} im Kindesalter.", "Mutter mit {}.", "Tendenz zu {}.", "Beginnend {}.", "{} nur angedeutet."]
for pid, kern in JE.items():
    r = lauf(VIDEO, kern + ".")
    check(f"{pid}: einfaches Diktat → Bibliothekssatz", r["treffer"] == [pid], r["treffer"])
    schlecht = []
    for f in RAHMEN:
        if "Motilitäts" in f and pid == "motilitaet":
            continue
        r = lauf(VIDEO, f.format(kern))
        if r["treffer"] or r["body"] != VIDEO["body"] or r["ergebnis"] != VIDEO["ergebnis"]:
            schlecht.append(f.format(kern))
    check(f"{pid}: verneint/fraglich/bekannt/früher bleibt wörtlich ({len(RAHMEN)} Rahmen)", not schlecht, schlecht)

WOERTLICH = [
    "Penetration und Aspiration nicht nachweisbar.", "Verdacht auf Achalasie.", "Zustand nach Zenker-Operation.",
    "Bekannte Hiatushernie, unverändert.", "Kein Zenker-Divertikel, Achalasie oder Hiatushernie.",
    "Keine Aspiration, Penetration oder Retention.", "Keine Penetration und Aspiration.",
    "Penetration, Aspiration, Retention nicht nachweisbar.", "Hiatushernie und Reflux sind nicht erkennbar.",
    "Weder Penetration noch Aspiration.", "Hiatushernie oder Reflux.", "Achalasie versus Spasmus.",
    "Multiple kleine Divertikel.", "Zwei Divertikel im distalen Ösophagus.", "Magendivertikel.", "Leistenhernie rechts.",
    "Bandscheibenhernie C5/C6.", "Zwerchfellhernie.", "Killian-Jamieson-Divertikel links.", "Spinalkanalstenose C5/C6.",
    "Mitralstenose.", "Carotisstenose links.", "Trachealstenose.", "Osteophyten C5/C6.", "Morbus Forestier.", "Reflux.",
    "Vesikoureteraler Reflux.", "Öffnungsstörung des unteren Ösophagussphinkters.", "Unauffällige Peristaltik.",
    "Kippung der Epiglottis unter die Horizontale.", "Orale Boluskontrolle intakt.", "Hebung von Hyoid und Larynx regelrecht.",
    "Sphinkter öffnet nicht verzögert.", "Geringe Penetration und Aspiration.", "Zenker-Divertikel 2 x 3 cm.",
    "Zenker-Divertikel mit 10 bis 12 mm.", "Zenker-Divertikel links.", "Stenose im distalen Ösophagus mit 60 %.",
    "Filiforme Stenose des distalen Ösophagus.", "Maligne Stenose des distalen Ösophagus.",
    "Hiatushernie mit Cameron-Ulkus.", "Gering bis mäßiggradige Hiatushernie.", "Rosenbek 1.",
    "Aspiration mit 5 ml.", "Penetration bei flüssigem Bolus.", "Retention im Magen.", "Web der Zehen.",
    "Zenker-Divertikel nach Laser-Therapie.", "Ösophagusvarizen.", "Kardiospasmus.", "Vergleich zur Hiatushernie."]
for x in WOERTLICH:
    r = lauf(VIDEO, x)
    check(f"wörtlich: {x}", r["treffer"] == [] and r["body"] == VIDEO["body"] and r["ergebnis"] == VIDEO["ergebnis"],
          [r["treffer"], r["ergebnis"]])

DRIN = [   # Diktat, Treffer, Text im Befund, Ergebnis
    ("Geringe Retention in den Valleculae beidseits.", ["retention"], "Geringe Kontrastmittelretention in den Valleculae beidseits.",
     "Geringe Kontrastmittelretention in den Valleculae beidseits."),
    ("Retention in den Valleculae und im Recessus piriformis beidseits.", ["retention"],
     "Kontrastmittelretention in den Valleculae und im Recessus piriformis beidseits.", None),
    ("Retention im Recessus piriformis links.", ["retention"], "Kontrastmittelretention im Recessus piriformis links.", None),
    ("Deutliche postdeglutitive Aspiration mit Hustenreflex, Rosenbek Score 6.", ["aspiration"],
     "Deutliche postdeglutitive Aspiration von Kontrastmittel in die Trachea mit Hustenreflex (Rosenbek Score 6).", None),
    ("Prädeglutitive Aspiration ohne Hustenreiz, Rosenbek 8.", ["aspiration"],
     "Prädeglutitive Aspiration von Kontrastmittel in die Trachea ohne adäquaten Hustenreiz (Rosenbek Score 8).", None),
    ("Laterale Pharyngozelen beidseits.", ["pharyngozele"], "Laterale Pharyngozelen beidseits.", "Laterale Pharyngozelen beidseits."),
    ("Kleine Pharyngozele links mit 7 mm.", ["pharyngozele"], "Laterale Pharyngozele links mit 7 mm.", "Kleine laterale Pharyngozele links."),
    ("Impression der Ösophagushinterwand durch Osteophyten auf Höhe C5/C6.", ["osteophyten"],
     "Impression der Oesophagushinterwand durch Spondylophyten auf Höhe C5/C6.", None),
    ("Tertiäre Kontraktionen im mittleren und unteren Ösophagusdrittel.", ["tertiaer"],
     "Tertiäre Kontraktionen im mittleren und distalen Oesophagus.", None),
    ("Kleine Hiatushernie, kein Reflux.", ["hiatushernie"], "Es zeigt sich eine kleine Hiatushernie.", "Kleine Hiatushernie."),
    ("Zenker-Divertikel mit 12 mm und kleine axiale Hiatushernie.", ["zenker", "hiatushernie"],
     "Es zeigt sich ein Zenker'sches Divertikel mit 12 mm.",
     "1. Zenker'sches Divertikel mit 12 mm.\n2. Kleine axiale Hiatushernie."),
    ("Der pharyngoösophageale Sphinkter öffnet verzögert und inkomplett.", ["sphincter"],
     "Der pharyngooesophageale Sphincter öffnet verzögert und inkomplett.", None),
    ("Kippung der Epiglottis nur bis in die Horizontale.", ["epiglottis"], "Die Kippung der Epiglottis nur bis in die Horizontale.", None),
    ("Schatzki-Ring mit einer lichten Weite von 12 mm.", ["schatzki"], "Schatzki-Ring am oesophagogastralen Übergang mit einer "
     "lichten Weite von 12 mm.", "Schatzki-Ring mit einer lichten Weite von 12 mm."),
    ("In Kopftieflage kein Reflux, im Wasser-Siphon-Test jedoch geringer Reflux bis ins proximale Drittel.", ["reflux"],
     "ein geringer gastrooesophagealer Reflux bis ins proximale Oesophagusdrittel erkennbar.",
     "Geringer gastrooesophagealer Reflux im Rahmen des Wasser-Siphon-Tests."),
    ("Kleine Hiatushernie. Kleine axiale Hiatushernie.", ["hiatushernie"], "Es zeigt sich eine kleine axiale Hiatushernie.",
     "Kleine axiale Hiatushernie."),
]
for x, tr, b, e in DRIN:
    r = lauf(VIDEO, x)
    check(f"Bibliothek: {x}", r["treffer"] == tr and b in r["body"] and (e is None or r["ergebnis"] == e), r)

# 7. Nichts Diktiertes geht verloren: jede Zahl/Seite/Höhe des Diktats steht im Befund oder der Satz bleibt wörtlich
for pid, kern in JE.items():
    for z, muss in ((" links", "links"), (" beidseits", "beidseits"), (" mit 7 mm", "7 mm"), (" auf Höhe C5/C6", "C5/C6"),
                    (", Rosenbek 5", "5"), (" im mittleren Drittel", "mittler"), (", deutlich", "deutlich"), (" im distalen Ösophagus", "distal")):
        if muss in kern:
            continue
        r = lauf(VIDEO, kern + z + ".")
        check(f"{pid}{z}: Angabe bleibt", not r["treffer"] or muss in (r["body"].replace(VIDEO["body"], "") + r["ergebnis"]).lower()
              or muss in r["body"] + r["ergebnis"], r)

print("FEHLER:", fails) if fails else print("alle Schluckakt-Prüfungen grün")
if __name__ == "__main__":
    sys.exit(1 if fails else 0)
