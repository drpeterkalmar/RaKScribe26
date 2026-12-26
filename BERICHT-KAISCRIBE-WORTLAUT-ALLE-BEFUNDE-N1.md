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
- Freigabe und Einspielen laufen am Mac, Kontrolle im Folgeauftrag `kaiscribe-wortlaut-alle-befunde-n1-abschluss` (samt Prüfsumme von Georgs Eingaben; Sicherung `rg_start.json` liegt im Arbeitsordner, nicht im Repo).
- Unverändert (betrifft auch kp): „Enthesiopathische Veränderungen.“ ohne Ort ergibt „… am Veränderungen.“ (`befund_regeln._enthesio`).
- „Ventralverschiebung L4 gegenüber L5“ passt zu zwei Zeilen: „Anterolisthese“ und „Degenerative Anterolisthese“. Derzeit gewinnt „Degenerative Anterolisthese“ → Frage an Georg.

## Abschluss
Die neue Wortlautliste ist fertig, aber noch nicht in der Übung. Zuerst läuft die Freigabe-Prüfung, dann wird eingespielt; du bekommst eine Nachricht, sobald sie da ist.
Erster Reiter „Alle Befunde“: 640 Befunde mit Text, die häufigsten zuerst. Bei 584 stammt der Text aus deinen Befunden, dem Lehrbuch oder der Satzbibliothek, 56 sind mit „Vorschlag“ markiert.
Fang oben an und tippe „Passt“ oder ändere den Satz. Erst dann gilt er im Übungsdiktat, in beide Richtungen: Diagnose → Beschreibung und umgekehrt.
In den anderen Reitern übst du nur die Aussprache. Falsch Gehörtes wird sofort gelernt, der Text bleibt gleich.
Noch nicht dabei: 225 Einzelwörter haben keinen eigenen Text und stehen nur bei der Aussprache.
Eine Frage: Wenn du nur „Ventralverschiebung L4 gegenüber L5“ diktierst, soll das Ergebnis „Anterolisthese“ oder „Degenerative Anterolisthese“ heißen? Derzeit kommt „Degenerative Anterolisthese“.
