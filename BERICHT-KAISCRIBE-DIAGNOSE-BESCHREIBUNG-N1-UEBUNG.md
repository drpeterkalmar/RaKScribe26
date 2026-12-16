# Bericht kaiscribe-diagnose-beschreibung-n1-uebung (Georg 16.12.2026)

## Stand
- Freigabe 3.35.36 (main 203785e, Code aa967d23b491-…) **grün**, Beleg docs/freigabe/3.35.36.md/.json:
  Soll-Fälle EXE 105/105, Diagnose → Beschreibung grün, Fähigkeiten-Parität grün, Browser 94/94, Browser-Probe grün,
  Nur-Befund-Aufnahme grün, VM-Gate grün (8 Tage, 660/660 Fälle gleich, Öffnen 1326/1326, Soll 105/105, Lücken nur Hinweis).
- Erster Lauf rot nur wegen der Arbeitskopie: `web_app/node_modules` war ein leerer Ordner statt der Verknüpfung zum
  Hauptordner → „Web-Bau rot“. Verknüpfung gesetzt, neu geprüft → grün. Kein Code-Fix nötig.
- Übung aufgefrischt (`vm_uebung.py auffrischen`): Heute live = 3.35.34, **Morgen = 3.35.36**, ältere 3.35.33/32/30/29/27.
  Gate der eingespielten Fassung danach grün (660/660). Zweiter Trockenlauf: „aktuell (nichts zu bauen)“.
- Ordi NICHT getauscht (bleibt 3.35.34) – erst nach Georgs Ok aus der Übung (Freigabe-Regel 12.12., nur außerhalb 06:30–20:10).

## Vorher/Nachher (Vorher = 3.35.34 „Heute live“, Nachher = 3.35.36 „Morgen“, Nur-Befund-Weg, KI-Antwort aus den
aufgezeichneten Soll-Fällen tests/offline/beschreibung_faelle.json; keine Patientendaten)

### 1. RH123, 09.12., Schultergelenk rechts in 2 Ebenen – Diktat „Mäßiggradige Omarthrose.“
Vorher – Befund: „… Mineralgehalt und Knochenstruktur sind normal. **Mäßiggradige Omarthrose.** Das AC-Gelenk …“
Ergebnis: „Mäßiggradige Omarthrose.“
Nachher – Befund: „Mineralgehalt und Knochenstruktur sind normal. **Mäßiggradige Gelenksspaltverschmälerung mit multiplen
Osteophyten und subchondraler Sklerosierung.** Das AC-Gelenk ist altersentsprechend, keine Luxation. …“
Ergebnis: „Mäßiggradige Omarthrose rechts (Arthrose Grad 3 nach Kellgren & Lawrence).“

### 2. Kniegelenk links in 2 Ebenen – Diktat „Mäßiggradige Gonarthrose medial.“
Vorher – Befund: „… Normale Breite der Kompakta. **Mäßiggradige Gonarthrose medial.** Kein Hinweis auf freie Gelenkkörper. …“
Ergebnis: „Mäßiggradige Gonarthrose medial.“
Nachher – Befund: „… Normale Breite der Kompakta. **Medial mäßiggradige Gelenksspaltverschmälerung mit multiplen Osteophyten
und subchondraler Sklerosierung.** Kein Hinweis auf freie Gelenkkörper. …“
Ergebnis: „Mäßiggradige Gonarthrose links medial (Arthrose Grad 3 nach Kellgren & Lawrence).“

### 3. RH59, Fuß links in 2 Ebenen – Diktat „Zustand nach Arthrodese des Großzehengrundgelenkes.“
Vorher – Befund: Normaltext unverändert („… Anzahl und Stellung der Phalangen … bei ordnungsgemäßen Gelenkwinkeln … Die
gelenkbildenden Flächen sind regelrecht …“) + „Zustand nach Arthrodese …“ angehängt. Ergebnis: **„Regelrechte Darstellung des
Fußskeletts links.“** (Widerspruch, Arthrodese fehlte im Ergebnis)
Nachher – Befund: widersprechende Normalsätze eingeschränkt („… Anzahl der Phalangen …“, „Das Fußgewölbe ist regulär
ausgebildet.“, „**Im Übrigen** sind die gelenkbildenden Flächen regelrecht …“) + „Zustand nach Arthrodese des
Großzehengrundgelenkes.“ Ergebnis: **„Zustand nach Arthrodese des Großzehengrundgelenkes.“**

## Offen
- Georgs Ok aus der Übung „Morgen“ → danach Einspiel-Job Ordi 3.35.36 (außerhalb 06:30–20:10).
- Folgeaufträge n2/n3 unverändert (siehe BERICHT-KAISCRIBE-DIAGNOSE-BESCHREIBUNG-N1.md).

## Abschluss
In der Übung „Morgen“ läuft jetzt Version 3.35.36. Alle Prüfungen vorher waren grün (105/105 Fälle, 94/94 im Browser, Ordi-VM 660/660 gleich).
Neu: Sagst du nur die Diagnose, schreibt KaiScribe die Beschreibung in den Befund.
Beispiel RH123 (09.12., Schulter rechts): „Mäßiggradige Omarthrose“ → im Befund „Mäßiggradige Gelenksspaltverschmälerung mit multiplen Osteophyten und subchondraler Sklerosierung“, im Ergebnis „… rechts (Arthrose Grad 3 nach Kellgren & Lawrence)“.
Knie links „mäßiggradige Gonarthrose medial“ → Befund „Medial mäßiggradige Gelenksspaltverschmälerung …“.
RH59 (Fuß links, Arthrodese): Ergebnis heißt jetzt „Zustand nach Arthrodese …“ statt „Regelrechte Darstellung“.
Grad und Seite bleiben wie diktiert. Passt etwas nicht, bleibt dein Text und ein Hinweis erscheint.
Bitte probier es in der Übung „Morgen“ und gib ein Ok. Erst dann kommt die Version in die Ordi.
