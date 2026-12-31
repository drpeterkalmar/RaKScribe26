# Rho immer automatisch in KaiScribe und SpeechMagic (v3.35.127, rho-immer-automatisch-n1, 31.12.2026)

Auftrag: Georg Riegler, 31.12.2026 08:52: „Ändere meine Regel Rho muss immer überall automatisch in die Diktate rein. Bis auf Widerruf“.
Ersetzt die Regel vom 18.11.2026 (KaiScribe schrieb den Rho-Text nur nach „Rho“ im Diktat).

## Was gilt
- **Bedingungen unverändert:** Score ab 7, LWS oder BWS, sicher keine DEXA in den letzten 2 Jahren. Sonst kein Text. Ist der DEXA-Stand unbekannt, kommt ebenfalls kein Text.
- **Beleg** ist die Zeile „Rho: Score n/10 an der LWS …“ in der Vorschlags-Ablage. Die Automaten-VM schreibt sie nur, wenn die ganze Regel laut CAS erfüllt ist. KaiScribe fragt CAS nicht selbst.
- **KaiScribe (rg, kp, einzelnes und ganzes Diktat):** Der Schlussbefund „Opportunistisches Knochendichtescreening (KI)“ steht einmal ganz am Ende und ist vor „Übernehmen“ sichtbar. „Osteopenischer Knochenaspekt.“ ersetzt den Normalsatz. Kommt die Auswertung während des offenen Falls, wird der Text ergänzt.
- **SpeechMagic-Fenster:** derselbe Schlussbefund am Ende des eingesetzten Vorschlags. Die frühere Kurzangabe „Rho-Score 8/10 …“ im LWS-Ergebnis entfällt dort.
- **Alle übrigen Wege** (Vertreter, kein Vorschlag, Rho erst nach dem Diktat): Der Formatierer am Schreibplatz ergänzt den Text, ab 2.5.58 (Einspielen 31.12. ab 20:20, eigener Auftrag).
- **Nie doppelt:** Selbst diktiertes Rho gewinnt. Steht der Titel schon im Dokument, setzt der Formatierer nichts ein.
- **Gestrichen bleibt gestrichen:** KaiScribe und der SpeechMagic-Wächter legen `X:\KaiScribe\Daten\rho_satz\<nr>.txt` an. Diese Datei liest auch der Formatierer.
- **Widerruf ohne neue Version:** `X:\KaiScribe\Daten\rho_automatisch.json` mit `{"modus": "aus"}` stellt den Stand bis 30.12.2026 wieder her. Für den Schreibplatz: leere Datei `X:\KaiScribe\Bruecke\rho_satz_aus.txt`. Die Übung kennt den Schalter nicht, dort gilt der Versionsstand.

Code: `source_code/rho_auto.py` (Regel, Schalter, Merkdatei), Einbau in `nur_befund.py`, `kompakt.py`, `pipeline.py`, `RaKScribe.py`, `sm_einfuegen.py`, `senf_aufbau.py`, `tools/uebung/geruest.py`.

## Geprüft (nur erfundene Fälle)
- `test_rho_immer_automatisch.py`: Score 8 an LWS und BWS → Text ohne Diktat. Score 6, DEXA in 2 Jahren, DEXA unbekannt, Hand/Becken → kein Text. Diktiert → einmal. Gestrichen → bleibt weg. Befund ohne Rho unverändert. Schalter aus → alter Stand.
- 1584 Soll-Fälle: genau zwei geändert (GANZ-RH11, SM-RH64-GLIEDERUNG), beide gewollt und mit Georgs Vermerk festgeschrieben.
- Alle Offline-Tests gelaufen. Rot nur `test_ibl_altfall` und `test_untersuchungen_ruecklauf`, beide schon vorher auf main.
- Dabei behoben: Zwei nachträgliche Ergänzungen an derselben Stelle im SpeechMagic-Fenster scheiterten bisher, der Text landete ganz unten.

## Grenzen
- Eine DEXA am selben Tag in einem anderen Auftrag, die erst nach der Rho-Auswertung angelegt wird, sieht KaiScribe nicht.
- Im SpeechMagic-Fenster bleibt ein selbst diktierter Normalsatz zum Mineralgehalt stehen. Diktiert der Arzt Rho dort erst nach dem Einsetzen, steht es zweimal da.
- KaiScribe schreibt vor dem Ergebnissatz zusätzlich „mittels CE-zertifizierter, klinisch validierter KI-Software (Rho)“ (Georgs Wortlaut vom November). Der Text des Formatierers hat diesen Zusatz nicht; Titel und Empfehlung sind gleich.
- IB Lab liefert seit 29.12. keine Rho-Werte. Bis wieder welche kommen, erscheint nirgends ein Text.
