# BERICHT kaiscribe-diagnose-beschreibung-n6-einspielen (Sa 19.12.2026, Hetzner)

**Stand: 3.35.63 gebaut und auf der Test-VM geprüft; Freigabe-Beleg (Browser) und Tausch auf X: stehen aus.** X: = 3.35.56, CASWS08 hat KaiScribe offen (Karte #859).

## Version
Kein anderer Job hatte eine Version ≥ 5e16384 gebaut (3.35.62 enthielt n6 nicht) → neue Version **3.35.63** (VERSION, Commit 49ef343 auf main), Release-Build CI grün (Lauf 50448957660),
`KaiScribe.exe` 57 789 574 B, SHA256 `1f8d0779…4b6f` (Download geprüft). Enthält 3.35.62 + n6. Windows-UI-Test (CI, Lauf 50449119290): success.

## VM-Probe (Gast auf rakauto, genau diese EXE, rg, Nur-Befund, kein CAS, nichts auf X: geschrieben – X:-EXE und `spracherkennung.json` vorher = nachher; 0 Traceback; Testpatient nicht nötig)
| Fall | Ergebnis |
|---|---|
| a) NB-N6-LK-SUSPEKT-NORMALSATZ | „Kein Anhalt für pathologische Lymphknotenschwellungen“ ohne „Ansonsten“ nicht mehr im Befund |
| b) NB-N6-TITEL-OHNE-ABSCHNITT (Hand bds.) | Titel „Röntgen des Daumens …“ nicht im Text |
| c) NS-N6-ZWEITENS-PUNKT-GANZ (Nervensono) | genau 2 Ergebnispunkte |
| d) Becken+Hüfte „Grenzwertige Überdachung des rechten Hüftkopfes.“ | steht in der Zeile „Hüftgelenke:“, sonst nirgends |
Dateien: `docs/einspielen/n6_einspielen/` (probe/, vm_ergebnis/). Hinweis: Fall d verwendet die Leistungen bü+hür aus dem Soll-Fall TSK-BECKEN-HUEFTE-RE-OEFFNEN.

## Offen (Mac)
Freigabe-Beleg, UI-Test prüfen, Tausch, Rückweg-Test, Übung → `FOLGEJOB-KAISCRIBE-DIAGNOSE-BESCHREIBUNG-N6-FREIGABE-MAC.md`. Tausch-Kette `…-tausch-wiederholen-7` per Nachtrag auf 3.35.63.
Hinweis: der wartende Job `…-n7-einspielen` baut ggf. eine weitere Version; dann gilt dort dasselbe (nur eine Tausch-Kette, höchste Version zuletzt).

## Abschluss
KaiScribe 3.35.63 ist gebaut und auf der Test-VM geprüft (4 von 4 Fällen): Lymphknoten ersetzen den Normalsatz, gesprochene Titel stehen nicht mehr im Text, Nervensono liefert genau zwei Ergebnispunkte, Hüftbefunde landen in der Zeile „Hüftgelenke:“.
Noch nicht in der Ordi: Freigabe-Test am Mac und Tausch folgen, der Tausch hängt weiter daran, dass KaiScribe am PC CASWS08 offen ist.
👉 CASWS08: KaiScribe schließen (Karte #859), bis Mo 21.12. 06:20 – dann tauscht die Wiederholung automatisch.
