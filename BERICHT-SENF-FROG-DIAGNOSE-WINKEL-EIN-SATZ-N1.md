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

## Abschluss
Noch nicht live: Alles ist gebaut und geprüft. Einspielen und Test am Testpatienten laufen automatisch, frühestens heute ab 20:15.
RH 59 neu: „Mittelgradiger Hallux valgus links mit einem Hallux-valgus-Winkel von 31°.“ / „Metatarsus primus varus links mit einem Intermetatarsalwinkel I/II von 15°.“
An allen 47 Fuß-Messungen seit 17.12. verglichen: Kein Winkel und keine Diagnose fehlt, nichts steht doppelt.
Es gilt dann für neue Messungen; schon gespeicherte wie RH 59 selbst behalten den alten Text.
