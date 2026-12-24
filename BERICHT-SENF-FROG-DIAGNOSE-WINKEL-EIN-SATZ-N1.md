# FROG im Vorschlag: je Diagnose ein Satz mit ihrem Winkel (senf-frog-diagnose-winkel-ein-satz-n1, 24.12.2026)

**Noch nicht live.** Gebaut, geprüft und auf main. Einspielen und Abnahme: Folgeauftrag
`senf-frog-diagnose-winkel-ein-satz-n1-einspielen` (ab 24.12. 20:15, hinter 3.35.81 und 3.35.82).

## Wortlaut
RH 59 (23.12.), Block „IB Lab (FROG):“, kp und rg gleich:

    Mittelgradiger Hallux valgus links mit einem Hallux-valgus-Winkel von 31°.
    Metatarsus primus varus links mit einem Intermetatarsalwinkel I/II von 15°.

Vorher: ein Beschreibungssatz mit beiden Winkeln und darunter die zwei Diagnosen ohne Winkel.
Ist die Zuordnung nicht eindeutig oder fehlt das neue Feld in der Ablage, bleibt der alte Text.

## Was geändert ist
| Teil | Version | Stand |
|---|---|---|
| Abholer (ris-mods `ibl/`) | 1.3.32: neues Feld `befundtext.frog.diagnosesaetze` | main; spielt `kanban-vm-belege-n3` heute ab 20:15 ein |
| Formatierer / `ibl_einfuegen` | 2.5.56 / 1.13.0: setzt Winkel, die schon bei der Diagnose stehen, nicht noch einmal ein | EXE liegt auf X:, noch nicht umgeschaltet |
| KaiScribe | 3.35.83: Block aus dem neuen Feld | main, EXE gebaut; auf X: läuft 3.35.80 |

**Reihenfolge ist Pflicht: Formatierer vor KaiScribe.** Gegenprobe mit dem alten Einfüge-Code: Er setzt den Beschreibungssatz
zusätzlich ein, die Winkel stünden doppelt im Brief. Der VM-Formatierer (Roboter) hat weiter `ibl_einfuegen` 1.11.0 und wurde
nicht angefasst.

## Prüfungen
- Alt/neu über alle 47 FROG-Ablagen seit 17.12.: 33 mit Block, 31 mit neuen Sätzen, 2 unverändert (nur Altershinweis). In 33 von 33
  alle Werte und Diagnosen da, nichts doppelt. Alle anderen Felder in 47 von 47 gleich.
- Neuer Test (23 Prüfungen): Wortlaut RH 59 für kp und rg, Wiederöffnen, anderer PC, alte Ablage, ⚠-Zeilen, gegliederter Aufbau bei
  mehreren Untersuchungen, fertiger KaiScribe-Befund (Georgs Fußtext vom 17.11.) bitgleich.
- 65 betroffene Offline-Tests: grün bis auf `test_ibl_altfall`; der ist auch ohne diese Änderung rot. GitHub „Tests“ grün.
- ris-mods: `ibl/tests` 917 grün. Formatierer unter Windows 67 von 67 grün, EXE-Bau und 6 Proben in Ordnung.

## Offen
- „Windows UI-Test (EXE)“ und die Freigabe-Prüfung am Mac für 3.35.83 waren bei Berichtsende noch nicht fertig. Ohne Grün wird nicht getauscht.
- Abnahme am Testpatienten 451898 (kp und rg, samt Brief in Word) macht der Folgeauftrag.
- Bestehende Ablagen, auch RH 59 selbst, behalten den alten Text. Neu gilt es ab der nächsten Messung.

## Rückweg
KaiScribe auf 3.35.82; Formatierer: `C:\RaK\tmp\zentral_umschalten.ps1 -Version 2.5.55-1d7e7d2` (nur zusammen mit KaiScribe);
Abholer: `C:\RaK\ibl\prog.vorher`.

Arbeitsdateien: `~/cj/work/senf-frog-ein-satz-n1/` (Ablagen mit Patientendaten nur dort), Formatierer in `fmt56/`.

## Teil 2: eingespielt und abgenommen (24./25.12.2026)

Eingespielt wurde nach Nachtrag der neuere Stand (kanban-technik-rest-n1):
- Formatierer **2.5.57** (924de43, sha256 5cc8a104…), 67 von 67 Tests auf der VM, Zeiger 24.12. 20:58. Rückweg: `zentral_umschalten.ps1 -Version 2.5.55-1d7e7d2` (nur zusammen mit KaiScribe ≤ 3.35.82).
- Abholer **1.3.32** lief schon (Fehler 0).
- KaiScribe **3.35.84** (sha256 836ee5ef…) auf X: 24.12. 22:51. Rückweg: `KaiScribe.exe.vor3.35.84-20261224-225144.alt` (3.35.82).

**Zwei Hindernisse, beide behoben**
- Freigabe zuerst rot: `tools/uebung/paritaet.py` stürzte bei einer Vorlage ohne „mit“-Zusatz ab (Commit 1230a71, #777). Behoben (cac455d, mit Test), danach grün: Soll 451/451, Browser 341/341, VM-Vergleich 1273/1273.
- Tausch 22:15–22:40 „belegt“: Die Wächter am Büro-PC hielten die EXE auf X: fest. Wächter und Wachhunde sanft beendet (kein Diktat offen), getauscht, KaiScribe neu gestartet; Wächter meldet 3.35.84.

**Abnahme 451898 (CASWS14), kp und rg, im echten SpeechMagic-Fenster**
- a) genau die zwei Sätze (31° Hallux valgus, 15° Metatarsus primus varus): grün
- b) nach 60 s und nach Wiederöffnen nichts doppelt: grün
- c) Ablage ohne das neue Feld → alter Text: grün
- d) Brief in Word, Formatierer 2.5.57 im Automatik-Modus: jeder Winkel genau einmal: grün
- e) fertiger KaiScribe-Befund: **nicht am PC durchgeklickt**, nur durch die automatischen Prüfungen belegt (Test E2/E3 bitgleich, Soll 451/451).

Nichts vidiert; Test-Ablagen gelöscht, RDP getrennt. Die Testeinträge 20261224017–020 sind **nicht storniert** (roboter_fertig.py: nicht fertig) – Karte #936.

Übung: Programm und Web-App stehen auf 3.35.84, „Heute live“ noch auf 3.35.82 (der Release-Tag c05c7ea liegt vor dem Prüfskript-Fix, die Freigabe-Sperre lehnt ihn ab; nicht gelockert, zieht mit der nächsten Version nach).

Protokollzeile 3.35.84: Wächter CASWS14. Die anderen Schreib-PCs bekommen es beim nächsten CAS-Start.

## Abschluss
Live: ja, am Büro-PC getestet (kp und rg); die anderen PCs bekommen es beim nächsten CAS-Start.
RH 59 neu: „Mittelgradiger Hallux valgus links mit einem Hallux-valgus-Winkel von 31°.“ / „Metatarsus primus varus links mit einem Intermetatarsalwinkel I/II von 15°.“
Im Brief steht jeder Winkel genau einmal. Schon gespeicherte Fälle wie RH 59 selbst behalten den alten Text.
Offen: vier Test-Einträge stornieren; die Übung zieht erst mit der nächsten Version ganz nach.

