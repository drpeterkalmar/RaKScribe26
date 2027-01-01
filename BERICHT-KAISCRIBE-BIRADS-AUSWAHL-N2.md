# Bericht kaiscribe-birads-auswahl-n2 (31.12.2026)

Menü auch bei „Herdläsion“ und vielen weiteren Wörtern, Hörfehler „Herdlesion“, neues Merkmal „Verlauf“. Nur Übung, nur rg. **Seit 01.01.2027 02:19 in der Übung (Version 3.35.131).** kp und Ordi unverändert.

## Warum bei RH19 kein Menü kam
„Herdlesion“ wurde falsch geschrieben, und auch das richtige Wort „Herdläsion“ stand nicht in der Auslöserliste.

## Neu
- **Auslöser** samt Beugung: Herdläsion, Rundherdläsion, Mammaläsion, (Herd-, Tumor-, solide) Formation, knotige Struktur, Verschattung, Blastomschatten, Tumor, Papillom, Lipom, Fibroadenomknoten, Mammaknoten, Echokomplex, Verdichtungszone/-bezirk/-areal, Parenchymverdichtung, Verkalkungsgruppe, Gefäßkalk, Drüsenkörper-/Parenchymasymmetrie, Distorsion (= Architekturstörung).
- **Karzinom** nur mit Maß oder Uhrzeit. Karzinom, Tumor, Papillom, Lipom und Fibroadenomknoten nie bei Vorgeschichte, Familie, Operation, Jahreszahl oder bloßer Deutung („vereinbar mit …“). Zeilen wie „Anamnese:“ oder „Zuweisungsdiagnose:“ lösen nie aus.
- **Hörfehler** „Herdlesion“, „Herdel ist schon“, „Herd Läsion“ → „Herdläsion“, nur bei Brustuntersuchungen, nur rg in der Übung.
- **Verlauf** beim Herd und bei der Läsion ohne Raumforderung: neu aufgetreten, größenkonstant, größenprogredient, größenregredient. Steht als Erstes in der Zeile, Diktiertes ist markiert, nur auf Klick, ohne Datum. Er liegt in der Merkmal-Datei am Übungsserver (neue Datei sha256 `65bfb719…`, Sicherung am Hetzner, alte Fassung daneben als `.vor-n2.json`). Fehlt die neue Datei, fehlt nur diese Gruppe.
- **Knopf beim Öffnen:** Diese Ursache war schon behoben (3.35.120, in der Übung seit 30.12.). Heute lesend nachgezählt mit 3.35.129: 32 von 32 Brustfällen an drei Tagen, auch dem 17.12., öffnen mit Gerüst und Knopf. Kein weiterer Umbau. Das Menü selbst erscheint erst bei einer diktierten Auffälligkeit; ein übernommener Vorbefund löst bewusst keines aus.
- Normalsätze, Ergebnis und BI-RADS/ACR: nicht angefasst.

## Gezählt an echten Brustbefunden (nur Wörter und Zahlen)
489 Befunde rg, 838 kp. Neu erkannt werden 252 Stellen, am häufigsten Herdläsion 58, Blastomschatten 47, Fibroadenomknoten 46, Parenchymasymmetrie 13, Verkalkungsgruppe 12. Kein neuer Treffer aus der Familienanamnese. 9 alte Treffer fallen weg, weil sie in Zeilen wie „Zuweisungsdiagnose:“ stehen.
Bewusst ohne Menü: Ölzyste und einfache Zyste, Narbe, Hautfibrom, Hämatom/Serom, Lymphknoten, Duktektasie, Strukturunruhe.

## Geprüft
- `test_birads_auswahl.py` grün: 151 neue Prüfungen (RH19 in Mamma-Sono und im gemeinsamen Befund, je Auslöser ein erfundener Fall mit drei Gegenproben, Vorgeschichte, Hörfehler, Verlauf, Rücknahme wörtlich).
- Mit der echten Merkmal-Datei 17.467 Klick-Kombinationen, 0 Fehler (Zahlen, Ergebnis, Satzzeichen).
- Neue Soll-Fälle `BA-RH19-HERDLAESION`, `BA-HOERFEHLER-HERDEL`, `BA-HOERFEHLER-ORDI` (Gegenprobe) und Regel `ba-ausloeser`.
- Grün außerdem: alle Soll-Fälle (EXE-Kette), Soll mit bestätigten Texten, Nur Befund, EXE-Weg, Übungsdienst, Gerüst, Brustfälle öffnen, Mammo-Befundkonstanz, Übungs-Parität, Festschreibung, Regel-Register. Nach dem Zusammenführen mit den Nerven-Änderungen (3.35.130) wiederholt: eigener Test, Nur Befund, Brustfälle öffnen, Parität, Festschreibung, Regel-Register, neue Soll-Fälle; die übrigen laufen in der Freigabe wieder.
- **Nicht gelaufen** (leichte Spur, kein Browser): Browser-Probe PC und Handy (`e2e_birads.py`, um RH19 und Verlauf erweitert: H1, H2) und die volle Freigabe. Beides im Folgeauftrag.
- Keine KI-Kosten.

## Einspielen und Beleg (`kaiscribe-birads-auswahl-n2-einspielen`, 01.01.2027)
- Browser-Probe `e2e_birads.py` PC und Handy: 44/44 grün, H1 und H2 auf Anhieb; am Handy nichts seitlich hinaus.
- Freigabe 3.35.131 (Commit 34b7844) 01:56 grün: Soll EXE 1632/1632, Browser 1109/1109, Qualitäts- und VM-Gate grün. Beleg im Zweig `freigabe-3.35.131`.
- Release „Latest“ 02:04, eingespielt 02:06–02:19 nach fast 5 Stunden ohne Eingabe. Gesichert unter `sicherung\vor-3.35.131`, 122 Prüfsummen vorher = nachher.
- Merkmal-Datei danach getauscht, sha256 `65bfb719…`, alte in `sicherung\vor-3.35.131\daten`.
- Beleg an der laufenden Übung (speichernde Aufrufe abgefangen): RH19 vom 17.12. öffnet mit Knopf „ein“; Pflichtdiktat → „Herdläsion“, Menü, „neu aufgetreten“ markiert; „größenprogredient“ angetippt und wörtlich zurückgenommen. Verschattung, Papillom, Distorsion mit Menü; Familienanamnese und Verneinung ohne. kp ohne Knopf und Menü. Eingaben vorher = nachher.
- Nicht enthalten: 3.35.132 bis 3.35.134 (Nervenschall, Zusatzdiktat) kamen während der Freigabe bzw. waren beim Start noch rot; sie haben eigene Läufe.
- Aufgefallen an RH19, nicht geändert: Neben der neuen Herdläsion bleiben „Sonographie: Beidseits keine Auffälligkeiten.“ und im Ergebnis „Unauffälliger Befund.“ stehen.

## Abschluss
Es ist seit heute 02:19 in der Übung, bitte die Seite neu laden. An RH19 geprüft.
Das Menü kommt jetzt auch bei Herdläsion, Formation, knotiger Struktur, Verschattung, Blastomschatten, Tumor, Papillom, Lipom, Verkalkungsgruppe und Distorsion.
Neu darin ist „Verlauf“: neu aufgetreten, größenkonstant, größenprogredient, größenregredient.
Der Knopf „BI-RADS ein/aus“ steht neben „Aufnahme starten“.
Offen: Kein Menü bei einfachen Zysten, Narben und Hämatomen.
Bitte beachten: Bei RH19 bleiben „keine Auffälligkeiten“ und „Unauffälliger Befund“ neben dem neuen Herd stehen.
