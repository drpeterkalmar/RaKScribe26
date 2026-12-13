#!/usr/bin/env python3
r"""Vorschläge für fehlende Standardbefunde (untersuchungen-liste-regionen-n4, Go Georg 13.12.2026).

Georg: „Wo keine Standardbefunde vorliegen mach Vorschläge für Standardbefunde.“
Jeder Vorschlag = Titel (Langform) + Normaltext + Normal-Ergebnis, im Stil der vorhandenen Ordi-Vorlagen derselben Modalität
(Satzbau, „Organ: Befund.“-Reihenfolge, Gradwörter „regelrecht/unauffällig/kein Nachweis“, Ergebnis-Zeile am Ende).
NICHTS davon wirkt automatisch: im Sheet als „VORSCHLAG – bitte prüfen“ markiert, eingespielt wird nur nach Georgs „ok“
(ruecklauf.py → Änderungsplan → Übung/Freigabe).

Quellenlage (ehrlich): Stil und Satzbau stammen aus den genannten vorhandenen Ordi-Vorlagen (templates.json). Die Wortlaut-
Jahresauswertung (VM, maskiert) ist auf dem Mac nicht vorhanden – die „häufigste Normalformulierung der CAS-Befunde“ konnte
hier NICHT ausgewertet werden und ist als offener Punkt vermerkt. Normwerte/Anatomie: gängige Lehrbuch-/Leitlinien-Standards
(z. B. DEGUM-Empfehlungen, Radiologie-Lehrbücher), NICHT online abgerufen – bitte fachlich prüfen.

Felder: id, mod (Modalität), region, titel, body (erste Zeile = Titel wie in templates.json), ergebnis, kuerzel (CAS-Kürzel, die
die Vorlage bekommen würden), stil (Ordi-Vorlage als Muster), quelle (Normwerte/Anhalt).
"""
from __future__ import annotations

NORM = "Normwerte: Lehrbuch/DEGUM-Standard, nicht online geprüft"


def _v(i, mod, region, titel, zeilen, ergebnis, kuerzel, stil, quelle=NORM):
    return {"id": i, "mod": mod, "region": region, "titel": titel, "body": titel + "\n\n" + "\n".join(zeilen), "ergebnis": ergebnis,
            "kuerzel": kuerzel, "stil": stil, "quelle": quelle}


VORSCHLAEGE = [
    # ── Ultraschall: Abdomen
    _v("sono_oberbauch", "Ultraschall", "Abdomen", "Sonographie des Oberbauchs", [
        "Leber: Normal groß, glatt begrenzt, homogenes Parenchymecho. Keine fokalen Läsionen, kein Anhalt für Steatosis hepatis.",
        "Gallenblase/Gallenwege: Gallenblase normal groß, wandglatt, steinfrei. Intra- und extrahepatische Gallenwege nicht erweitert. "
        "Ductus choledochus normkalibrig.",
        "Pankreas: Soweit einsehbar regelrecht konfiguriert, Parenchym unauffällig. Keine umschriebenen Raumforderungen.",
        "Milz: Orthotop, normal groß, homogenes Binnen-Echo.",
        "Gefäße: Aorta abdominalis und Vena cava inferior normkalibrig. Kein Nachweis freier intraabdominaler Flüssigkeit."],
        "Unauffälliger Befund der Oberbauchorgane.", ["usob", "soob", "us3", "us1", "us4", "us2"],
        "Sonografie Abdomen (Komplett) – ohne Niere/Blase; Leber–Galle–Pankreas–Milz-Block wörtlich übernommen"),
    _v("sono_oberbauch_nieren", "Ultraschall", "Abdomen", "Sonographie der Oberbauchorgane einschließlich der Nieren und des Retroperitoneums", [
        "Leber: Normal groß, glatt begrenzt, homogenes Parenchymecho. Keine fokalen Läsionen, kein Anhalt für Steatosis hepatis.",
        "Gallenblase/Gallenwege: Gallenblase normal groß, wandglatt, steinfrei. Intra- und extrahepatische Gallenwege nicht erweitert. "
        "Ductus choledochus normkalibrig.",
        "Pankreas: Soweit einsehbar regelrecht konfiguriert, Parenchym unauffällig. Keine umschriebenen Raumforderungen.",
        "Milz: Orthotop, normal groß, homogenes Binnen-Echo.",
        "Nieren: Beidseits regelrecht nach Lage, Form und Größe. Zentrales Reflexband ungestört, kein Aufstau, keine Konkremente. "
        "Parenchym-Pyelon-Index im Normbereich. Nebennierenlogen unauffällig.",
        "Retroperitoneum: Aorta abdominalis und Vena cava inferior normkalibrig. Keine pathologisch vergrößerten Lymphknoten. "
        "Kein Nachweis freier Flüssigkeit."],
        "Unauffälliger Befund der Oberbauchorgane und Nieren.", ["usobn", "usob+"],
        "Sonografie Abdomen (Komplett) – ohne Harnblase/Raum"),
    _v("sono_nieren_retroperitoneum", "Ultraschall", "Abdomen", "Sonographie der Nieren, Nebennieren und des Retroperitoneums", [
        "Nieren: Beidseits regelrecht nach Lage, Form und Größe. Zentrales Reflexband ungestört, kein Aufstau, keine Konkremente. "
        "Parenchym-Pyelon-Index im Normbereich. Keine Zysten oder soliden Raumforderungen.",
        "Nebennieren: Nebennierenlogen beidseits unauffällig, keine Raumforderung.",
        "Retroperitoneum: Aorta abdominalis und Vena cava inferior normkalibrig. Keine pathologisch vergrößerten Lymphknoten."],
        "Unauffälliger Befund der Nieren und des Retroperitoneums.", ["us5"],
        "Sonografie Abdomen (Komplett), Zeile Nieren"),
    _v("sono_aorta", "Ultraschall", "Gefäße", "Sonographie der Aorta abdominalis", [
        "Aorta abdominalis: Im gesamten einsehbaren Verlauf normkalibrig (maximaler Durchmesser [Wert] mm), glatt begrenzt, "
        "ohne Wandverdickung oder Thrombus. Kein Nachweis eines Aneurysmas. Abgänge der Viszeralarterien soweit einsehbar unauffällig.",
        "Umgebung: Kein Nachweis pathologisch vergrößerter retroperitonealer Lymphknoten. Keine freie Flüssigkeit."],
        "Kein Aneurysma der Aorta abdominalis.", ["usaort", "soan"],
        "Sonografie Abdomen (Komplett), Zeile Gefäße; Platzhalter [Wert] wie in der DEXA-Vorlage",
        NORM + "; Aneurysma-Grenze > 30 mm"),
    _v("sono_unterbauch_weiblich", "Ultraschall", "Unterbauch/Becken", "Sonographie des Unterbauchs (weiblich)", [
        "Harnblase: Gut gefüllt, wandglatt, echofreier Inhalt, keine Konkremente oder Raumforderungen.",
        "Uterus: Anteflektiert, normal groß, homogenes Myometrium. Endometrium altersentsprechend. Keine fokalen Läsionen.",
        "Adnexe: Beide Ovarien soweit einsehbar normal groß, ohne Zysten oder solide Raumforderungen. Keine adnexielle Raumforderung.",
        "Umgebung: Kein Nachweis freier Flüssigkeit im kleinen Becken. Keine pathologisch vergrößerten Lymphknoten."],
        "Unauffälliger Befund des Unterbauchs.", ["usubf", "souw", "usub", "soub"],
        "Sonografie Abdomen (weiblich)"),
    _v("sono_unterbauch_maennlich", "Ultraschall", "Unterbauch/Becken", "Sonographie des Unterbauchs (männlich)", [
        "Harnblase: Gut gefüllt, wandglatt, echofreier Inhalt, keine Konkremente oder Raumforderungen. Kein relevanter Restharn.",
        "Prostata: Normal groß, homogene Binnenstruktur, glatt begrenzt. Samenblasen symmetrisch, unauffällig.",
        "Umgebung: Kein Nachweis freier Flüssigkeit im kleinen Becken. Keine pathologisch vergrößerten Lymphknoten."],
        "Unauffälliger Befund des Unterbauchs.", ["usubm", "soum"], "Sonografie Abdomen (männlich)"),
    _v("sono_endovaginal", "Ultraschall", "Unterbauch/Becken", "Sonographie des Unterbauchs endovaginal", [
        "Uterus: Anteflektiert, normal groß, homogenes Myometrium. Endometrium altersentsprechend und homogen. Keine fokalen Läsionen.",
        "Ovarien: Beidseits normal groß, follikuläre Binnenstruktur, keine Zysten oder soliden Raumforderungen.",
        "Douglas-Raum: Kein Nachweis freier Flüssigkeit. Keine adnexielle Raumforderung."],
        "Unauffälliger endovaginaler Befund.", ["us10"], "Sonografie Abdomen (weiblich), Zeilen Uterus/Adnexe"),
    _v("sono_transrektal", "Ultraschall", "Unterbauch/Becken", "Sonographie des Unterbauchs transrektal", [
        "Prostata: Normal groß (Volumen [Wert] ml), glatt begrenzt, homogene Binnenstruktur. Keine fokalen echoarmen Areale.",
        "Samenblasen: Symmetrisch, unauffällig. Rektumwand soweit einsehbar unauffällig."],
        "Unauffälliger transrektaler Befund der Prostata.", ["us11"], "Sonografie Abdomen (männlich), Zeile Prostata"),
    _v("sono_skrotum", "Ultraschall", "Unterbauch/Becken", "Sonographie des Skrotalinhaltes", [
        "Hoden: Beidseits normal groß, homogenes Binnenecho. Keine fokalen Läsionen. Farbdopplersonographisch seitengleiche Perfusion.",
        "Nebenhoden: Beidseits unauffällig, keine Vergrößerung. Keine Hydrozele, keine Varikozele in Ruhe und beim Pressversuch.",
        "Skrotalhaut: Unauffällig."],
        "Unauffälliger Befund des Skrotalinhaltes.", ["sp10"], "Sonographie der Weichteile (Satzbau)"),
    # ── Ultraschall: Gefäße / Intervention
    _v("sono_extremitaetenarterien", "Ultraschall", "Gefäße", "Farbcodierte Duplexsonographie der Extremitätenarterien", [
        "Die Arterien der untersuchten Extremität kommen sonomorphologisch unauffällig zur Darstellung. Farbdopplersonographisch in "
        "allen Gefäßabschnitten normaler, triphasischer Flow nachweisbar. Keine hämodynamisch relevante Stenose, kein Nachweis von "
        "Plaques oder Verschlüssen. Intima-Media-Komplex im Normbereich."],
        "Unauffälliger Befund der Extremitätenarterien.", ["fd4", "fdexa", "fdexa2", "fda", "soar", "fd3"],
        "Farbcodierte Duplexsonographie der Halsgefäße (gleicher Satzbau)"),
    # ── Ultraschall: Interventionen (Infiltration/Intervention)
    _v("us_botulinum", "Infiltration/Intervention", "Weichteile/Muskulatur", "Ultraschallgezielte Botulinumtoxin-Injektion", [
        "Es erfolgt nach mündlicher Aufklärung des Pat. über mögliche Risiken (insbesondere: Infektion, Blutung, Nervenverletzung, "
        "vorübergehende Schwäche benachbarter Muskulatur) sowie Einwilligung des Patienten unter Einhaltung hygienischer Standards "
        "eine Ultraschall-gezielte Injektion von [X] I.E. Botulinumtoxin in [Muskel/Region, Seite]. Kein Nachweis von Komplikationen."],
        "", ["usbot50", "usbot100", "i2", "i3"], "Ultraschall-gezielte Blockade (Wortlaut-Gerüst)"),
    _v("us_intervention", "Infiltration/Intervention", "Sonstige", "Ultraschallgezielte Intervention", [
        "Es erfolgt nach mündlicher Aufklärung des Pat. über mögliche Risiken (insbesondere: Infektion, Blutung, Nervenverletzung) sowie "
        "Einwilligung des Patienten unter Einhaltung hygienischer Standards eine Ultraschall-gezielte [Art der Intervention] in "
        "[Region, Seite]. Kein Nachweis von Komplikationen."],
        "", ["usinter", "i1"], "Ultraschall-gezielte Blockade (Wortlaut-Gerüst)"),
    # ── DEXA / DVT
    _v("dexa_ganzkoerper", "DEXA", "Ganzkörper", "Ganzkörperzusammensetzung (Core Scan)", [
        "Ganzkörper-Osteodensitometrie mit Bestimmung der Körperzusammensetzung:",
        "Gesamt-Körperfett: [Wert_Fett] % (Fettmasse [Wert_Fettmasse] kg).",
        "Fettfreie Masse (Magermasse): [Wert_Magermasse] kg. Android-/Gynoid-Fettverteilung: [Wert_AG_Ratio].",
        "Viszerales Fettgewebe: [Wert_VAT] g."],
        "", ["dxaneu", "dxn", "dxfneu", "dxfn"], "Knochendichtemessung (DEXA) – Platzhalter in [eckigen Klammern]"),
    _v("dvt_ober_unterkiefer", "DVT", "Zähne/Kiefer", "Digitale Volumentomographie des Ober- und Unterkiefers", [
        "Zahnstatus: Zähne in Anzahl, Stellung und Form regelrecht. Kein Nachweis von periapikalen Beherdungen, Wurzelfrakturen oder retinierten Zähnen.",
        "Alveolarknochen: Regelrechte Alveolarkammhöhe und normale Knochenstruktur von Maxilla und Mandibula. Canalis nervi alveolaris "
        "inferioris beidseits unauffällig verlaufend, ohne knöcherne Einengung oder Unterbrechung.",
        "Kieferhöhlen: Der mitdargestellte Rezessus alveolaris des Sinus maxillaris beidseits frei belüftet, ohne Anhalt für "
        "Sekretretention oder Schleimhautschwellungen.",
        "Kiefergelenke: Regelrechte Artikulation beider Gelenkköpfchen in der Fossa mandibularis bei glatten Knochenkonturen."],
        "Unauffälliger Befund.", ["vol2", "vol2n", "vol2neu"], "DVT Oberkiefer + DVT Unterkiefer (Zeilen zusammengeführt)"),
    # ── Röntgen: Kiefer/Gesicht/Schädel
    _v("gesichtsschaedel", "Röntgen", "Schädel/NNH/Zähne", "Gesichtsschädel", [
        "Weitgehend symmetrische, anatomisch regelrechte Ausbildung des dargestellten Gesichtsschädels. Mineralgehalt und Knochenstruktur "
        "sind regelrecht. Glatte und scharfe Kontur der knöchernen Begrenzungen von Orbitae, Jochbeinen und Maxilla. Kein Nachweis von "
        "Frakturlinien oder Stufenbildungen.",
        "Die Nasennebenhöhlen zeigen — soweit abgebildet — keine Pathologie. Keine Weichteilschwellung oder röntgenschattengebende Fremdkörper."],
        "Regelrechte Darstellung des Gesichtsschädels.", ["gesicht", "schg"], "Orbita p.-a.-Aufnahme"),
    _v("kiefergelenke_beidseits", "Röntgen", "Schädel/NNH/Zähne", "Röntgen beider Kiefergelenke", [
        "Die Gelenkköpfchen der Mandibula beidseits normal konfiguriert, glatt und scharf begrenzt. Die Fossae mandibulares regelrecht "
        "ausgebildet. Gelenkspalt beidseits normal weit und seitengleich. Keine degenerativen Veränderungen, keine Verkalkungen oder "
        "Frakturlinien. Mineralgehalt und Knochenstruktur regelrecht. Unauffällige Weichteile."],
        "Regelrechte Darstellung beider Kiefergelenke.", ["kiefgel2", "kieb"], "Nasenbein / Orbita (Satzbau Knochen + Weichteile)"),
    _v("kiefergelenk_einseitig", "Röntgen", "Schädel/NNH/Zähne", "Röntgen des <Seite> Kiefergelenks", [
        "Das Gelenkköpfchen der Mandibula normal konfiguriert, glatt und scharf begrenzt. Die Fossa mandibularis regelrecht ausgebildet. "
        "Gelenkspalt normal weit. Keine degenerativen Veränderungen, keine Verkalkungen oder Frakturlinien. Mineralgehalt und "
        "Knochenstruktur regelrecht. Unauffällige Weichteile."],
        "Regelrechte Darstellung des Kiefergelenks.", ["kiefgell", "kiefgel", "kiefgelr", "kiel", "kier"], "wie Kiefergelenke beidseits"),
    _v("unterkiefer", "Röntgen", "Schädel/NNH/Zähne", "Röntgen des Unterkiefers", [
        "Regelrechte Form und Stellung der Mandibula. Mineralgehalt und Knochenstruktur normal. Glatte und scharfe Kortikalisbegrenzung "
        "ohne Konturunterbrechung oder Frakturlinie. Kiefergelenke regelrecht eingestellt. Unauffälliger Zahnstatus, soweit beurteilbar. Unauffällige Weichteile."],
        "Regelrechte Darstellung des Unterkiefers.", ["ukief2", "ukiefl", "ukiefr", "ukb", "ukl", "ukr"], "Nasenbein / Steißbein in 2 Ebenen"),
    _v("oberkiefer", "Röntgen", "Schädel/NNH/Zähne", "Röntgen des Oberkiefers", [
        "Regelrechte Form und Stellung der Maxilla. Mineralgehalt und Knochenstruktur normal. Glatte und scharfe Kortikalisbegrenzung "
        "ohne Konturunterbrechung oder Frakturlinie. Die Kieferhöhlen — soweit abgebildet — frei belüftet. Unauffälliger Zahnstatus, soweit beurteilbar. Unauffällige Weichteile."],
        "Regelrechte Darstellung des Oberkiefers.", ["okb", "okief2", "okiefl", "okiefr", "okl", "okr"], "wie Unterkiefer"),
    _v("schlaefenbein", "Röntgen", "Schädel/NNH/Zähne", "Röntgen beider Felsenbeine (Pyramiden)", [
        "Die Felsenbeine beidseits seitengleich, normal konfiguriert. Pneumatisation der Mastoidzellen beidseits regelrecht, ohne "
        "Verschattung. Pyramidenoberkanten nach Form und Kontur unauffällig. Der innere Gehörgang beidseits normal weit und seitengleich."],
        "Regelrechte Darstellung beider Felsenbeine.", ["pyrb", "schl", "wfs2"], "Orbita p.-a.-Aufnahme (Pyramidenoberkanten-Satz)"),
    _v("schaedelbasis_sella", "Röntgen", "Schädel/NNH/Zähne", "Schädelbasis / Sella", [
        "Die dargestellten knöchernen Strukturen der Schädelbasis ohne Auffälligkeiten. Die Sella normal weit, der Sellaboden eben, "
        "Dorsum sellae unauffällig. Die mitdargestellten Nebenhöhlen o. B."],
        "Unauffälliger Befund.", ["schb", "schäba", "sel"], "Schädelfernröntgen (Wortlaut fast gleich)"),
    # ── Röntgen: Thorax/Schulter
    _v("sternoklavikulargelenk", "Röntgen", "Thorax/Abdomen", "Röntgen des Sternoklavikulargelenks", [
        "Normale Form und Stellung der dargestellten Skelettabschnitte. Glatte und scharfe Abgrenzung der kongruenten Gelenkflächen. "
        "Normal weiter Gelenkspalt. Mineralgehalt und Knochenstruktur normal. Keine Frakturlinie, keine Verkalkungen. Unauffällige Weichteile."],
        "Regelrechte Darstellung des Sternoklavikulargelenks.", ["steclar", "stecla2", "steclal", "stcb", "stcl", "stcr"],
        "Akromioklavikulargelenk / Sprunggelenk in 2 Ebenen (Gelenksatz)"),
    # ── Röntgen: Abdomen / Sonstige
    _v("nierenleeraufnahme", "Röntgen", "Thorax/Abdomen", "Nierenleeraufnahme", [
        "Die Nierenschatten beidseits normal groß und regelrecht konfiguriert. Kein Nachweis röntgendichter Konkremente im Verlauf "
        "der ableitenden Harnwege. Psoasränder scharf. Regelrechte Darmgasverteilung. Unauffälliges Skelettsystem, soweit abgebildet."],
        "Kein Nachweis röntgendichter Harnkonkremente.", ["nile", "nina"], "Abdomen im Liegen"),
    _v("praeparatradiographie", "Röntgen", "Sonstige", "Präparatradiographie", [
        "Das Präparat [Art/Lokalisation] ist vollständig abgebildet. Kein Nachweis von Verkalkungen oder röntgendichten Fremdkörpern. "
        "Befund: [Befund]."],
        "", ["präp", "p1"], "Gerüst – kein Normalbefund im engeren Sinn, Platzhalter"),
]


def als_dict():
    return {v["id"]: v for v in VORSCHLAEGE}


# Vorhandene Vorlage passt schon – nur die CAS-Zuordnung fehlt (keine neue Vorlage nötig). → Hinweis in der Zeile der Vorlage.
ZUORDNUNG_HINWEIS = {
    "orthopantomogramm_des_kiefer-_und_gesichtsschädels": ["pan"],
    "naviculareserie": ["kahn"],
    "defileeaufnahmen_der_patella_in_30°_60°_und_90°": ["pa", "pa1", "pa2", "ptb", "ptl", "ptr"],
    "knochendichtemessung_dexa": ["dens"],
    "dvt_oberkiefer": ["volokn", "volokneu"],
    "dvt_unterkiefer": ["volukn", "volukneu"],
    "mammasonographie_beidseits": ["sp5", "bkfs", "bkfrs"],
    "sonografie_schilddrüse": ["sp1"],
    "sonografie_halsweichteile": ["sp2"],
    "sonografie_halsgefaesse": ["fd1"],
    "sonografie_beinvenen": ["fd5"],
    "varizensonografie": ["fd6", "fdvpriv"],
    "sonografie_weichteile": ["sp6"],
    "abdomen_im_liegen": ["abd", "al", "al+z"],
    "ganzbeinaufnahme_im_stand": ["bld", "bld1", "bld2"],
    "mammographie_beidseits": ["mamson", "bkfm", "m4", "bkfrmz"],
}
