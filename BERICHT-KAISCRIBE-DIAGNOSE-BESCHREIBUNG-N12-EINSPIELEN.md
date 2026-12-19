# BERICHT kaiscribe-diagnose-beschreibung-n12-einspielen (Sa 19.12.2026)

**Stand: 3.35.66 gebaut, Windows-UI-Test der EXE grün (CI 50476012973), Test-VM 3/3. Freigabe-Beleg (Browser), Tausch auf X: und Übung stehen aus.** X: = 3.35.56 unverändert (sha e54c160ff885).

## Version
3.35.65 (n10-einspielen) enthielt den n12-Commit nicht (n12 kam danach), X: war nie getauscht → keine Doppel-Version: **3.35.66** = 3.35.65 + n12 (Commit dd5658e auf main, Release-Build 50475820396 grün, Tag 3.35.66).
`KaiScribe.exe` 57 820 308 B, SHA256 `e4419fd18d4ee8b75057da6d778c8cc8eea0953561b35df5242fb44a7e970e61`. 3.35.65 wird nicht getauscht.
Tausch-Kette `kaiscribe-3-35-59-tausch-wiederholen-9` per Nachtrag auf Ziel 3.35.66 umgestellt (keine zweite Kette).

## VM-Probe (Gast auf rakauto, genau diese EXE, Nur-Befund, kein CAS, nichts auf X: geschrieben – X:-EXE vorher = nachher, `spracherkennung.json` unverändert; 0 Traceback; erfundene Soll-Texte, kein Testpatient)
| Fall | Kürzel | Ergebnis |
|---|---|---|
| h) NB-N11-RHO-BECKEN (CAS Becken, Titel „Hüftgelenk beidseits in 2 Ebenen“) | rg | Titel „Hüftgelenk beidseits in 2 Ebenen“, kein Beckenskelett/-schaufeln-Text, Hinweis „Vorlage nach gesprochenem Titel …“ |
| h) NB-N12-HUEFT-TITEL-BECKEN-KP | kp | wie oben |
| i) nur „Geringgradige Coxarthrose rechts.“ ohne Titel | kp | Becken-Vorlage bleibt (Titel „Beckenübersicht stehend“), kein Titel-Hinweis |
Die n11-Proben e–g liefen schon in 3.35.65 (10/10, enthält n11) – hier nicht wiederholt.
Dateien: `docs/einspielen/n12_einspielen/` (probe/, vm_ergebnis/).

## Offen (Mac / Nachtfenster)
- Freigabe-Beleg (Browser-Gates, `freigabe.py pruefen`): Browser ist in dieser Leicht-Spur verboten → macht die Tausch-Kette vor dem Tausch. (Windows-UI-Test der EXE ist grün.)
- Tausch (nur Mo–Do 20:15–06:20 / WE ab Fr 13:30; jetzt Sa-Mittag erlaubt, aber CASWS08 hat KaiScribe offen → Karte #859), Rückweg-Test, Übung „Heute live“.

## Abschluss
KaiScribe 3.35.66 ist gebaut und auf der Test-VM geprüft (3 von 3 Fällen). Sagt der Arzt zu Beginn „Hüftgelenk … in 2 Ebenen“, obwohl im Auftrag „Becken“ steht (oder umgekehrt), nimmt KaiScribe die Hüft- (bzw. Becken-)Vorlage; ohne gesprochenen Titel bleibt es bei der Becken-Vorlage.
Noch nicht in der Ordi: Freigabe-Test und Tausch folgen über die bestehende Tausch-Kette (jetzt auf 3.35.66 umgestellt), sobald KaiScribe am PC CASWS08 geschlossen ist.
