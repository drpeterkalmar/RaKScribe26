# BERICHT kaiscribe-diagnose-beschreibung-n8-einspielen (Sa 19.12.2026, Hetzner)

**Stand: 3.35.64 gebaut und auf der Test-VM geprüft; Freigabe-Beleg (Browser), Tausch auf X: und Übung stehen aus.** X: = 3.35.56 (CASWS08 hat KaiScribe offen, Karte #859).

## Version
3.35.63 (n6) enthielt nur n7 (bis 525b223), nicht n8 (aae56e5) und n9 (49f9d19). Kein anderer Job hatte schon eine Version ≥ 49f9d19 getauscht oder gebaut →
neue Version **3.35.64** (VERSION, Commit 06a833c auf main; Tests am Hetzner nur mit `mit_fake_tk.py`), Release-Build CI grün (Lauf 50461652786),
`KaiScribe.exe` 57 802 236 B, SHA256 `4e73709c…5192` (Download geprüft). Enthält 3.35.63 + n7 + n8 + n9 (kein Doppel-Tausch).

## VM-Probe (Gast auf rakauto, genau diese EXE, Nur-Befund, kein CAS, nichts auf X: geschrieben – X:-EXE vorher = nachher (e54c160ff885), `spracherkennung.json` unverändert; 0 Traceback; kein Testpatient nötig, Soll-Fälle mit erfundenen Texten)
| Fall | Kürzel | Ergebnis |
|---|---|---|
| a) NB-N8-WEICHTEIL-ANSONSTEN (Handgelenk re, STT-Arthrose + „Zweitens Gefäßsklerose“) | rg | „Gefäßsklerose. Ansonsten regelrechte Weichteilverhältnisse …“ im Befund |
| b) NB-N8-LK-RAUMFORDERUNG (Lymphknoten retroauriculär) | rg | „Ansonsten kein Nachweis einer soliden oder zystischen Raumforderung.“, Text = Soll |
| c) NB-N8-KL-SOWIE (Becken+Hüfte „… links sowie geringgradig rechts“) | rg | 2 Ergebnispunkte (Grad 4 / Grad 2), Befund „Links …“ und „Rechts …“, Text = Soll |
| d) NB-N9-ORGAN-NORMAL-WOERTLICH-KP und Kurzdiktat „Steatosis hepatis. Zweitens das einschallbare Pankreas ist unauffällig.“ | kp | Pankreas-Satz genau einmal im Befund, nicht im Ergebnis, „sonomorphologisch unauffällig“ weg |
| e) NB-N9-HWS-FUNKTION-KP und Kurzdiktat „Atlantodentalarthrose. Osteochondrose C5/C6 mit Bewegungseinschränkung.“ | kp | kein „Normale Winkelverhältnisse …“, kein „Bandscheibenfächer: Reguläre Form …“ |
7 von 7 ohne Fehler. Hinweis: Bei Fall a, d, e weicht der Wortlaut vom Soll ab (die Probe läuft mit echter KI, das Soll mit Attrappe); die strukturellen Prüfungen sind grün.
Probe-Eigenheiten (nur Skript, nicht die EXE): kp braucht `KAISCRIBE_KOMPAKT=kp` und Geometrie leer; ein übrig gebliebener KaiScribe-Prozess verhinderte den Start des nächsten Falls („kein ready“) → das Skript beendet jetzt KaiScribe.exe zwischen den Fällen; die kp-Fälle warten über den Ereigniszähler statt über das Statusfeld.
Dateien: `docs/einspielen/n8_einspielen/` (probe/, vm_ergebnis/: `lauf_aus.txt` = rg-Läufe, der dort stehende kp-Fall ist ein ungültiger Erstversuch ohne Kompakt; `lauf_kp_aus.txt` = gültiger kp-Lauf).

## Offen (Mac)
Freigabe-Beleg (Browser-Gates), Windows-UI-Test, Tausch (Wächter CASWS08), Rückweg-Test, Übung „Heute live“ → Folgejob am Mac. Die Tausch-Kette (…-tausch-wiederholen-7, Ziel bisher 3.35.63) braucht 3.35.64 als Ziel, sobald die Freigabe auf main liegt; keine zweite Kette.

## Abschluss
KaiScribe 3.35.64 ist gebaut und auf der Test-VM geprüft (7 von 7 Fällen): Gefäßsklerose und Lymphknoten ersetzen die Normalsätze („Ansonsten …“), Hüftarthrose „links sowie rechts“ gibt zwei Ergebnispunkte, der diktierte Pankreas-Satz steht genau einmal, die HWS-Funktion ohne widersprechende Normalsätze.
Es ist eine einzige Version für n7, n8 und n9. Noch nicht in der Ordi: Freigabe-Test am Mac und Tausch folgen, der Tausch hängt weiter daran, dass KaiScribe am PC CASWS08 offen ist.
👉 CASWS08: KaiScribe schließen (Karte #859), bis Mo 21.12. 06:20 – dann tauscht die Wiederholung automatisch.
