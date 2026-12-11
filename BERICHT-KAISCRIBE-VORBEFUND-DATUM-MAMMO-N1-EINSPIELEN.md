# Bericht kaiscribe-vorbefund-datum-mammo-n1-einspielen (Fr 11.12.2026, 20:30–22:35)

## Abschluss
KaiScribe 3.35.9 ist seit 21:06 auf X: (CASWS14 läuft damit, Wächter ok, 0 Netzfehler) und auf GitHub „Latest“.
Neu: Sagt man „im Vergleich zur Voruntersuchung …“ ohne Datum, trägt KaiScribe das Datum der Voruntersuchung ein (bei allen Untersuchungen). Gibt es keine, steht rot „Datum bitte prüfen“.
Mammographie (rg): Der Vorbefund ist der Ausgangstext, nur Diktiertes wird ersetzt, rot „bitte prüfen“.
In der Übung („Heute live“ = 3.35.9, ☰ → Version) ist das ebenfalls drin. Georgs Fall RH1 vom 09.12. nachgestellt: im ersten Lauf Datum 05.12.2024 und Sono-Satz richtig.
Grenze: Teilt die KI das Diktat in „Mammographie“ und „Mammasonographie“, bekommt der Mammo-Teil nur die rote Prüfzeile (Kanban #776, zusammen mit #770). Bei mehreren Untersuchungen in einem Diktat bekommt nur die mit Vorbefund das Datum.
Peter (kp): Mammo-Maske unverändert, nur das Datum kommt jetzt auch im freien Diktat.

## Ablauf
- n2 fertig (X: = 3.35.8 seit 20:19). Gast-Abnahme 3.35.9 am Büro-PC, Testpatient 451898: **W0 W1 W2 S1 V1 alle ok** (`docs/einspielen/vorbefund_datum_mammo_n1/a1_*`).
  V1: 451898 hat keinen HWS-Vorbefund (Brücken-Log „Vorbefund nein“) → kein Datum im Text, KaiScribe-Log „[VORBEFUND] 1 Prüfzeile(n) Datum – kein Vorbefund“ = grün. Einträge 20261211105–109 storniert, 0 vidiert, X: unverändert.
- Tausch 21:06 (`kaiscribe_x_tauschen.ps1` 2.1, ohne -Trotzdem): KS_TAUSCH=ok neu f59681843168 alt fbd802909ed2, Titel „KaiScribe 3.35.9 – Kompakt“, 0 Netzfehler, kein ESET-Dialog, 4 Wächter-Prozesse (1 Paar + Wachhund-Paar), SHA X: ok. `rakscribe26.exe` fehlt auf X: (wie schon bei 3.35.8). Andere PCs (CASWS08/10, RAKCLIENT04) melden noch 3.35.7, beendet. Danach `gh release edit 3.35.9 --latest`.
  Hinweis: Release 3.35.10 (Phlebo) existiert, ist aber nicht Latest und nicht eingespielt (anderer Folgejob).
- Übung: `auffrischen --ohne-spiegel` → live 3.35.9, morgen 3.35.12. Der Übungsdienst wurde danach mit `einspielen` (Paket + Neustart, WEB_STAND 22:11) auf den Stand von main gebracht; alle 7 Übungstage neu gespiegelt (haus.json mit Vorbefund). Paritäts-Gate: 615 Fälle Übung = Ordi gleich, 0 Abweichung.
- Georgs Fall RH1 (Tag 09.12., rg, Heute live 3.35.9, Text-Diktat „Mammographie und Sonographie …“, echte Claude-Maskierung, Testeintrag `&probe`): 
  Lauf 1: Datum 05.12.2024 beim Vergleich ja; Sono-Satz aus dem Diktat ja; Gruß/Befunder im Text nein; keine Zeile „Mammasonographie … nicht diktiert“ ja; Mammo-Teil: Inspektions-/Drüsentext steht da (ob aus Vorbefund oder Normaltext, ist ohne Fallinhalt nicht unterscheidbar), die rote Zeile „Vorbefund … übernommen“ war NICHT zu sehen.
  Lauf 2: KI teilte in Mammographie + Mammasonographie → rote Zeile „Mammographie beidseits: Datum der Voruntersuchung bitte prüfen (+1)“, kein Datum, kein Vorbefund-Übernahmehinweis. → Kanban #776.
  Georgs gespeicherte Versionswahl (rg = Morgen) wurde nach dem Test wiederhergestellt.

## Werkzeug-Fixes (Übungs-Gate, `tools/uebung/paritaet.py`)
Das Paritäts-Gate war vor dem ersten echten Einspielen nie gelaufen und blockierte:
1. `import uebung_kern` lag vor dem Einsetzen des Pakets → ModuleNotFoundError (jetzt nach `ks_aus_paket`).
2. Auf der VM gibt es ein zweites `spiegel` (IB Lab) → AttributeError bei allen Fällen; jetzt wird `spiegel.py` per Dateipfad geladen.
3. Mammasonographie-Leistung gilt als erledigt, wenn der Mammo-Abschnitt die Sono enthält (3.35.9-Nebenbefund) – sonst 17 falsche Lücken.
4. Lücken (69 in älteren Tagen, z. B. Beckenübersicht, Abdomen-Sono) sind Befund der Ordi-Kette selbst, nicht Übung≠Ordi: nur noch Hinweis, kein Rot. **Offen: diese 69 Lücken ansehen** (Folgejob/Kanban).
Außerdem `e2e_uebung_web.py`: `--diktat`, `--fall`, `--version`, `--version-bleibt` (Version im ☰ wählen und danach zurückstellen).
`e2e_uebung_web.py --probe` (lokal) läuft nach dem Öffnen eines Falls in einen Timeout (auch mit der unveränderten Fassung von main/3.35.12, nicht durch diese Änderung); stattdessen echter Lauf gegen die VM (oben) – 5/6/K1/K2/8/9 ✅, nur „7 Lösung enthält Gonarthrose-Text“ ist fallspezifisch (Knie) und bei RH1 erwartbar ❌.
