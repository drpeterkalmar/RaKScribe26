# Bericht kaiscribe-birads-auswahl-n1 (28.12.2026)

Merkmal-Auswahl direkt bei der diktierten Brust-Auffälligkeit, Mammographie und Mammasonographie. Nur Übung, nur rg. **Gebaut und auf main, noch nicht in der Übung** (Folgeauftrag `kaiscribe-birads-auswahl-n1-einspielen`). kp und Ordi unverändert.

Schritt 0: `live` in versionen.json war 3.35.112 (gelesen 28.12.2026), deshalb gebaut.

## Rechte
Die Merkmale stehen nicht im Repo, auch nicht in Tests oder hier. Sie liegen nur in der Datendatei (Sicherung am Hetzner `~/.hermes/work/birads_auswahl/`). Alle Tests rechnen mit erfundenen Merkmalen.

## Was gebaut ist
- `source_code/birads_auswahl.py`: erkennt die Auffälligkeit im diktierten Satz, ordnet Mammo oder Sono zu, markiert Diktiertes, bildet den Satz ohne KI. Der Satz entsteht immer neu aus dem diktierten Satz, deshalb ist jede Rücknahme wörtlich.
- `nur_befund.py`: letzter Schritt des Renderns. Ein Fehler darin schaltet nur die Auswahl ab, der Befund bleibt.
- Schalter `birads_auswahl` (Übung rg, Ordi leer). Zusätzlich braucht es die Datendatei, die nur der Übungsdienst übergibt. Die EXE übergibt nie eine: der Tausch am 04.01.2027 kann die Funktion nicht einschalten.
- Übungsdienst: `POST /api/birads` merkt den Knopf je Kürzel, Startwert ein. Prüfzeile „Normalsatz neben Auffälligkeit“ kommt bei der Abgabe in den Schreibraum, nur wenn der Knopf ein ist.
- Web: Zeile unter dem Satz, beim Bearbeiten unter dem Feld. Der Knopf rechnet nichts neu, Aufnahme und Cursor bleiben unberührt.

## Verhalten in Grenzfällen
- Gemeinsamer Befund und keine klare Angabe: „Mammo | Sono“ zum Antippen, es wird nicht geraten.
- Diktiertes in einer Aufzählung, im Wort selbst oder in einem späteren Satz wird nicht ersetzt; die Zeile sagt „bitte im Text ändern“ bzw. „weiter hinten diktiert“.
- Verkalkungen „beim Herd mit …“ bekommen eine eigene Zeile und sind beim Herd als Begleitbefund markiert.
- Seite im Browser neu laden: wie bisher beginnt der offene Fall dann von vorn, also auch die Auswahl. Der Knopf bleibt gemerkt.

## Geprüft
- `tests/offline/test_birads_auswahl.py` grün (Schalter, Gegenproben, Satzbau, Nachdiktat, Korrigieren, Handänderung, Dienst, Web-Anzeige ohne Browser).
- Mit der echten Datendatei 9.210 Klick-Kombinationen an 21 erfundenen Sätzen: 0 Fehler (Zahlen, Ergebnis, Satzzeichen, Anzeige der Wahl).
- Soll-Fälle, Festschreibung, Regel-Register, Parität, EXE-Weg „Nur Befund“ und Übungsdienst grün. `tsc` und `eslint` sauber.
- Rot am Mac, ohne diese Änderung ebenso rot: `test_maske_ablauf`, `test_live_anzeige_aus`, `test_sm_waechter_absturz`.
- **Nicht gelaufen:** Browser (PC und Handy), `test_qualitaet_gate` (hier nach 170 s abgebrochen), volle Freigabe. Die Browser-Probe `tools/uebung/e2e_birads.py` ist geschrieben, aber noch nie gelaufen. Alles im Folgeauftrag.
- Keine KI-Kosten.

# Einspielen (kaiscribe-birads-auswahl-n1-einspielen, 28.12.2026)

**3.35.113 läuft seit 28.12.2026, 18:08 in der Übung.** Merkmal-Datei abgelegt (Prüfsumme gleich), Funktion nur rg. kp und Ordi unverändert.

- **Browser-Probe** (erster Lauf): PC und Handy 28/28 grün; zwei Fehler nur im Prüfskript (halber Probe-Schlüssel, Knopf zu früh geprüft). Bilder angesehen: Zeile direkt unter dem Satz, am Handy nichts seitlich hinaus.
- **Gates:** Qualitäts-Test 0 rot; volle Freigabe grün, auch VM-Gate (`docs/freigabe/3.35.113.md`). Der Browser-Soll-Lauf (1025/1025) lief eigens und kam mit `--browser-json` in die Freigabe, weil er die eingebaute Frist von 6000 s überschreitet.
- **Release** 3.35.113 „Latest“ auf a50ccc6. **Einspielen** rc 0, Paritäts-Gate grün. Georg war seit 14:20 ohne Eingabe. Seine Dateien vorher gesichert (`sicherung\vor-3.35.113-20261228`), nachher und nach dem Beleg prüfsummengleich. Rückweg: `vm_uebung.py zurueck` bzw. Merkmal-Datei umbenennen.
- **Beleg live** (Browser als rg, erfundene Diktate, speichernde Aufrufe abgefangen, KI durch feste Antwort ersetzt): Mammasonographie, gemeinsamer Befund, Mammographie, Klick und Rücknahme wörtlich, „Mammo | Sono“, ohne suspekte Herdbefunde keine Zeile, kp ohne Auswahl, Versionsnummer. 22/22 grün.
- **Lehrbuch:** auf aktiv.

**Offen (Karte angelegt, nicht durch diese Funktion verursacht):** Bei Mamma-Fällen meldet der Dienst beim Öffnen „kein Gerüst“ (3.35.112 ebenso); der Knopf erscheint deshalb erst nach dem ersten Satz.

## Abschluss
In der Übung ist es seit heute 18:08 (Seite neu laden).
Der Knopf „BI-RADS ein/aus“ steht oben neben „Aufnahme starten“, nach dem ersten diktierten Satz.
Diktiere einen Herd: Darunter erscheinen die Merkmale zum Antippen, und der Satz wird ergänzt. Nochmal tippen nimmt es zurück.
Es fehlt noch: kp und die Ordi (erst nach Ja).
