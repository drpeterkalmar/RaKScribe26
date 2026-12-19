# BERICHT kaiscribe-diagnose-beschreibung-n10-einspielen (Sa 19.12.2026, Hetzner)

**Stand: 3.35.65 gebaut und auf der Test-VM geprüft (10/10). Freigabe-Beleg (Browser), Tausch auf X: und Übung stehen aus.** X: = 3.35.56 unverändert (sha e54c160ff885).

## Version
3.35.64 (n8-einspielen) enthielt n10/n11 nicht, X: war nie getauscht → keine Doppel-Version: neue **3.35.65** = 3.35.64 + n10 + n11 (Commit 6a49aa2 auf main, Release-Build CI 50470376890 grün, Tag 3.35.65).
`KaiScribe.exe` 57 817 287 B, SHA256 `c861c71b…282a` (Download geprüft). 3.35.64 wird nicht getauscht.

## VM-Probe (Gast auf rakauto, genau diese EXE, Nur-Befund, kein CAS, nichts auf X: geschrieben – X:-EXE vorher = nachher, `spracherkennung.json` unverändert; 0 Traceback; Soll-Fälle mit erfundenen Texten, kein Testpatient)
| Fall | Kürzel | Ergebnis |
|---|---|---|
| a) NB-N10-SCHULTER-VORLAGE | rg | Titel „Sonographie des Schultergelenkes rechts“, Supraspinatussehne nicht im „intakt“-Satz, Text = Soll |
| b) NB-N10-HANDGELENK-PROTHESE-KP | kp | keine Handwurzel-/Scapholunär-/Ulna-Normalsätze |
| c) NB-N10-PHLEBO-ZN-FRAGMENT-KP | kp | ein Ergebnispunkt „Krossektomie … Leistenrezidiv“ |
| d) NB-N10-HEMITHORAX-KNOECHERN-KP | kp | „Keine knöchernen Auffälligkeiten“ nicht im Thorax-Abschnitt |
| e) Becken (NB-N11-RHO-BECKEN-KP, dazu rg-Variante) | rg+kp | kein Rho-Satz/-Titel; Hinweis „Rho: kein Rho-Text – Rho-Region nicht LWS (Rho-Regel)“ |
| e2) NB-N11-RHO-LWS-KP | kp | Teil „Opportunistisches Knochendichtescreening (KI)“ + „Osteopenischer Knochenaspekt“ |
| f) NB-N11-COX-BETONT-KP | kp | „… mit Betonung der superolateralen Gelenksfacette“ im Befund |
| g) NB-N11-LK-ZWEI-REGIONEN-KP | kp | zweiter Teil „Sonographie der Inguinalregion“ mit „inguinal.“ |
10 von 10 ohne Fehler. Probe-Eigenheit (nur Skript): der Rho-Hinweis steht in `cas_hinweise`, nicht in `notizen`; die beiden Becken-Fälle wurden mit korrigierter Prüfung wiederholt (Läufe `*2`). Texte weichen vom Soll ab (echte KI), geprüft wurde strukturell.
Dateien: `docs/einspielen/n10_einspielen/` (probe/, vm_ergebnis/).

## Offen (Mac / Nachtfenster)
Freigabe-Beleg 3.35.65 (Browser-Gates, Windows-UI-Test), Tausch (nur 20:15–06:20, CASWS08 muss KaiScribe schließen, Karte #859), Rückweg-Test, Übung „Heute live“.
Die Tausch-Kette bekam per Nachtrag an `kaiscribe-3-35-59-tausch-wiederholen-9` das Ziel 3.35.65 (keine zweite Kette). Jetzt (10:40) ist Tauschverbot (06:30–20:10).

## Abschluss
KaiScribe 3.35.65 ist gebaut und auf der Test-VM geprüft (10 von 10 Fällen): Schulter-Ultraschall mit Schulter-Text, Prothesen ohne Normaltext daneben, „Bei Z. n. …“ bleibt ein Punkt, Arthrose „medial und lateral“/„beidseits mit Betonung“ bleibt erhalten, der Rho-Satz steht nur bei der LWS, Lymphknoten je Region.
Eine einzige Version für n7 bis n11. Noch nicht in der Ordi: Freigabe-Test am Mac und Tausch folgen; der Tausch hängt weiter daran, dass KaiScribe am PC CASWS08 offen ist.
👉 CASWS08: KaiScribe schließen (Karte #859), bis Mo 21.12. 06:20 – dann tauscht die Wiederholung automatisch.
