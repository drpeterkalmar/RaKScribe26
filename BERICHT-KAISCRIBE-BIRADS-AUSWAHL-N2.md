# Bericht kaiscribe-birads-auswahl-n2 (31.12.2026)

Menü auch bei „Herdläsion“ und vielen weiteren Wörtern, Hörfehler „Herdlesion“, neues Merkmal „Verlauf“. Nur Übung, nur rg. **Gebaut (Version VERSIONSNUMMER), noch nicht in der Übung** (Folgeauftrag `kaiscribe-birads-auswahl-n2-einspielen`). kp und Ordi unverändert.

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

## Abschluss
Es ist gebaut, aber noch nicht in der Übung. Es fehlt die Probe an PC und Handy, dann wird es eingespielt; die Meldung kommt hierher.
Bei der Mammographie kam kein Menü, weil „Herdläsion“ nicht erkannt und als „Herdlesion“ geschrieben wurde. Beides ist behoben.
Das Menü kommt dann auch bei Herdläsion, Formation, knotiger Struktur, Verschattung, Blastomschatten, Tumor, Papillom, Lipom, Verkalkungsgruppe und Distorsion.
Neu im Menü ist „Verlauf“: neu aufgetreten, größenkonstant, größenprogredient, größenregredient.
Der Knopf „BI-RADS ein/aus“ steht neben „Aufnahme starten“, gleich beim Öffnen eines Brustfalls.
Offen: Bei einfachen Zysten, Narben und Hämatomen kommt kein Menü. Normalsätze und Ergebnis ändern sich nicht von selbst.
