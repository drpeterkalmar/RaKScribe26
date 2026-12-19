# BERICHT kaiscribe-diagnose-beschreibung-n5-einspielen (Sa 19.12.2026, Hetzner)

**Stand: 3.35.62 gebaut und auf der Test-VM geprüft; Freigabe-Beleg (Browser) und Tausch auf X: stehen aus.** X: = 3.35.56 (sha e54c160ff885), CASWS08 hat KaiScribe offen (Karte #859).

## Version
3.35.62 (VERSION, Commit 4e253f4 auf main), Release-Build CI grün, `KaiScribe.exe` 57 778 813 B, SHA256 `865382cc…a626` (nach Download geprüft).
Enthält alles von 3.35.61 (n4 + kp) und n5 (bis 71b639d). Kein anderer Job hatte schon eine Version ≥ 71b639d getauscht.

## VM-Probe (Gast auf rakauto, genau diese EXE, rg, Nur-Befund, kein CAS, nichts auf X: geschrieben – X:-EXE und `spracherkennung.json` vorher = nachher; 0 Traceback)
| Fall | Ergebnis |
|---|---|
| a) NB-N5-PHLEBO-JE-BEIN | Seite „rechts“ und „links“ im Ergebnis, Stammvenen-Insuffizienz (V. saphena) im Ergebnis |
| b) NS-N5-ZWEI-NERVEN („…N. medianus sowie N. ulnaris rechts.“) | beide Nerven im Ergebnis |
| c) NB-N5-MAMMO-INSUSPEKT-OHNE-VB | insuspekte Verkalkungen im Ergebnis; Text wörtlich = Soll |
| d) NB-N5-SCHILDDRUESE-KNOTEN | Knoten im Befund, Normalsatz „Keine fokalen Läsionen“ ersetzt |
Testpatient nicht nötig (Fälle als Gast mit erfundenen Texten, wie bei den Vorgängern). Dateien: `docs/einspielen/n5_einspielen/` (probe/, vm_ergebnis/).

## Offen (Mac)
Freigabe-Beleg (Browser-Gates), Windows-UI-Test prüfen, Tausch, Rückweg-Test, Übung „Heute live“ → `FOLGEJOB-KAISCRIBE-DIAGNOSE-BESCHREIBUNG-N5-FREIGABE-MAC.md`.
Die Tausch-Kette (`kaiscribe-3-35-59-tausch-wiederholen-6ff`) bekommt 3.35.62 als Ziel, sobald die Freigabe auf main liegt.

## Abschluss
KaiScribe 3.35.62 ist gebaut und auf der Test-VM geprüft (4 von 4 Fällen): Phlebographie beider Beine zeigt die Seite je Bein im Ergebnis, Nervensono behält beide Nerven, Mammo mit insuspekten Verkalkungen ohne Vorbefund nimmt sie ins Ergebnis, Schilddrüsenknoten ersetzen den Normalsatz.
Noch nicht in der Ordi: Die Freigabe braucht einen Browser-Test am Mac, und der Tausch hängt weiter daran, dass KaiScribe am PC CASWS08 offen ist.
👉 CASWS08: KaiScribe schließen (Karte #859), damit der Tausch gelingt.
