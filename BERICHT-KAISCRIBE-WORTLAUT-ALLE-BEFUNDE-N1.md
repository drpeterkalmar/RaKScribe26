# Wortlautliste „Alle Befunde“ + Aussprache-Reiter (kaiscribe-wortlaut-alle-befunde-n1, 26.12.2026)

Auftrag Georg Riegler 26.12.2026 17:40–18:11. Nur rg, nur Übung; kp und Ordi rechnen unverändert (`befund_texte.QUELLE` setzt nur der Übungsdienst).

## Was gebaut ist
- **Erster Reiter „Alle Befunde“** (nur Text): 865 Zeilen der Liste, davon 640 mit Befundtext, absteigend nach Häufigkeit. 225 Zeilen sind Einzelwörter ohne eigenen Befund und stehen nur in den Aussprache-Reitern. „Passt“, Satz sprechen/schreiben, „Zurück“.
- **Herkunft der Vorausfüllung** (ohne Georgs eigene bestätigte Zeilen, die gehen vor): 482 aus bisherigen Befunden, 65 Lehrbuch, 37 Satzbibliothek = 584 hinterlegt; 56 „Vorschlag“. In 9 der 640 Zeilen gibt es nur ein Ergebnis und keine Beschreibung.
- **Übrige Reiter** nur Aussprache: Text bleibt; falsch Gehörtes wird sofort gelernt (alle Zeilen, Übungsdiktat), anderer Satz lernt nichts, „stimmt nicht? antippen“ nimmt es zurück.
- **Beide Richtungen** im Übungsdiktat für bestätigte Zeilen; Grad, Seite, Höhe, Wert nur aus dem Diktat. „Beschreibung übernehmen“ ist ein Befehl.
- Drei Registerregeln (`texte-beide-richtungen`, `texte-befehl-uebernehmen`, `aussprache-sofort-lernen`), neun Soll-Fälle `TX-*`.
- Behoben, schon vorher auf main rot: bestätigter Satz mit „mäßigen Osteophyten“ passte nicht zum Kettensatz (`test_wortlaut_antippen`).

## Geprüft
Offline-Prüfungen grün (Texte, Modul, Antippen, Frei, Register, Festschreibung, Soll-Fälle, ganzes Diktat, Übung), Oberflächen-Logik 39/39, 635 Zeilen durch die echte Kette ohne Ausnahme.
**Nicht hier gelaufen:** Browser (am Hetzner gesperrt) → neue Probe `tools/uebung/e2e_alle_befunde_web.py` läuft am Mac vor der Freigabe; `test_uebung_paritaet` lief hier in das Zeitlimit, `test_nur_befund_exe` nicht gestartet → beide in GitHub.

## Offen
- Unverändert (betrifft auch kp): „Enthesiopathische Veränderungen.“ ohne Ort ergibt „… am Veränderungen.“ (`befund_regeln._enthesio`).
- „Ventralverschiebung L4 gegenüber L5“ passt zu zwei Zeilen: „Anterolisthese“ und „Degenerative Anterolisthese“. Derzeit gewinnt „Degenerative Anterolisthese“ → Frage an Georg.

## Stand Übung (Kontrolle 26.12.2026, 22:45, kaiscribe-wortlaut-alle-befunde-n1-abschluss)
- **In der Übung live seit 26.12.2026 22:10** (3.35.96; Gerüste und Beleg fertig 22:12, alles rc 0). Soll-Fälle 774/774, Browser-Proben PC, Handy und Wortlaut grün.
- **GitHub:** Bau und Windows UI-Test für 64cb4a0 grün. „Tests“ für 64cb4a0 selbst war **rot**: `test_nur_befund_exe` rechnete die Fälle `TX-*` ohne die bestätigten Texte. Ursache lag im Test, behoben in 9b73a41 (nur Test und ein Bericht geändert, kein Programmcode); dort „Tests“ ganz grün, auch `test_uebung_paritaet` und `test_nur_befund_exe`.
- **Georgs Eingaben:** Datei Byte für Byte gleich wie vor dem Umbau, 21 von 21 Einträgen, nichts Neues dazugekommen.
- **Echte Seite im Browser (PC + Handy, stumm):** „Alle Befunde“ ist der erste Reiter und offen (19 von 640 erledigt), 25 Aussprache-Reiter mit 1051 Zeilen ohne Textknöpfe, keine Seitenfehler. Weg: Seite von der Übung, Datenaufrufe an einen lokalen Dienst mit Kopie von Georgs Datei; auf der VM nichts angemeldet oder gespeichert. Die Anmeldung mit Georgs Konto auf der VM ist damit nicht geprüft; die Dateien des Reiters und des Dienstes dort sind gleich wie in der Freigabe (Prüfsummen).

## Abschluss
Die neue Wortlautliste ist seit heute, 22:10 Uhr, in der Übung. Bitte die Seite einmal neu laden.
Fang oben beim ersten Reiter „Alle Befunde“ an; 19 von 640 sind durch deine früheren Eingaben schon erledigt.
Geprüft an PC und Handy: alles in Ordnung, deine 21 bisherigen Eingaben sind unverändert da.
