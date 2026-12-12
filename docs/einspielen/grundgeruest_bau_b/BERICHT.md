# KaiScribe „Nur Befund“ Teil B (kaiscribe-grundgeruest-bau-b) – 12.12.2026

Bau-Go Georg 12.12. Gilt nur für Kürzel **rg** (kp unverändert). Befehle/Kopplung zentral in `nur_befund_regeln.json`,
Regeln im Regel-Register (`nur-befund-senf-*`, `nur-befund-unveraendert-*`, `nur-befund-tagesliste`). Setzt auf Teil A auf.

## Gebaut (Übung zuerst)
- §8 Senf per Sprache: Senf-Punkte je Untersuchung nummeriert (Liste mit Knöpfen in der Übung), „Senf n übernehmen“
  (auch „Senf 1 und 3“), „Senf übernehmen“ nimmt alles außer ⚠/Trauma/Tumor, „Senf n falsch“ wird gesammelt.
  Übernahme im Ordi-Wortlaut, Ergebnis gleich mitgekoppelt, Herkunft „Standard“. Senf-Fachwörter gehen als Hinweisliste an die Spracherkennung.
- §9 „Unverändert zur Voruntersuchung“: Vorbefund nach Region zerlegt und in unser Schema + Ordi-Wortlaut gebracht
  (Ersatzliste `vorbefund_standard`), Titel von heute, Ergebnis aus dem Vorbefund bzw. abgeleitet + Konsistenzprüfung,
  Messwerte von heute (Abweichung → eine Prüfzeile), auch teilweise („Knie unverändert“), Diktat gewinnt, großer Brief →
  nachladen, Mammo über die bestehende Mammo-Übernahme.
- Tagesliste für Georg (`tools/uebung/tagesliste_vorbefund.py`): alter Wortlaut → Standard, Häufigkeit, Nummern zum
  Abhaken, „Senf falsch“-Sammlung, ohne Patientendaten.
- Ergebnis mit ≥ 2 Punkten im Befundfeld nummeriert (Übung hatte neue Punkte nicht nummeriert).

## Prüfung (12.12.)
- Soll-Fälle je Regel (EXE-Kette, `soll_faelle`): alle grün, davon 8 neu (NB-SENF-*, NB-UNVERAENDERT-*).
- Browser-Probe Übung `e2e_uebung_web.py --soll`: 55/55 grün (alle 8 neuen Fälle wörtlich = Soll); `--probe` 0 Fehler.
- Gerüst-beim-Öffnen-Gate (test_soll_faelle) und Paritäts-Gate EXE≡Übung (test_uebung_paritaet) grün; uebung_test.mjs 96/96.
- Offline-Tests: test_nur_befund J1–J9/K1–K14/I1–I5 grün. Rot, aber auf main genauso (nicht von Teil B):
  test_ibl_altfall, test_live_anzeige_aus, test_maske_ablauf, test_buero_bau, test_sm_waechter_absturz, test_ibl_nur_auffaellig.
- Freigabe-Beleg (`tools/uebung/freigabe.py pruefen`, mit VM-Gate): übernimmt der wartende Folgejob
  `kaiscribe-grundgeruest-bau-a-freigabe` für den main-Stand inkl. Teil B (Nachtrag gesetzt).
- Freigabe-Beleg 12.12. 15:14 (main inkl. Teil B + Altbestand Teil 1): **3.35.15 FREIGEGEBEN** (Soll EXE 48/48, Browser 45/45
  inkl. 8 Teil-B-Fälle, Probe grün, VM-Gate grün 618/618) – `docs/freigabe/3.35.15.md`.

## Noch nicht (bewusst)
- Ordi-EXE: erst nach Georgs Ok aus der Übung (Abnahme 451898, nie vidieren).

## Spickzettel für Georg (rg, neu mit Teil B)
| Sprache | Was passiert |
|---|---|
| „Senf 2 übernehmen“ / „Senf 1 und 3 übernehmen“ | diese Senf-Punkte in den Befund, Ergebnis gleich dazu |
| „Senf übernehmen“ (Zeichen S) | alle Senf-Punkte außer ⚠/Trauma/Tumor (die nur einzeln per Nummer) |
| „Senf 2 falsch“ | Punkt als falsch merken (gesammelt, kommt nicht in den Befund) |
| „Unverändert zur Voruntersuchung“ (Zeichen ≡) | Vorbefund standardisiert übernommen, Titel und Messwerte von heute |
| „Knie unverändert“ | nur dieser Teil aus dem Vorbefund; was diktiert wird, gewinnt |

## Abschluss
„Nur Befund“ Teil B für rg ist fertig gebaut und liegt im Hauptstand.
Neu: Senf per Sprache („Senf 2 übernehmen“, „Senf übernehmen“, „Senf 2 falsch“) und „Unverändert zur Voruntersuchung“,
auch teilweise („Knie unverändert“). Alte Abkürzungen im Vorbefund werden in den Praxis-Wortlaut gebracht.
Prüfung: alle 8 neuen Testfälle wörtlich richtig, im Browser 55 von 55 grün.
Die Übung bekommt den Stand nach dem Freigabe-Beleg (Folgeauftrag läuft heute noch).
Die Ordi-Version kommt erst nach Georgs Ok aus der Übung.
