# Bericht kaiscribe-uebung-ferien-viele-tage-n1 (Fr 18.12.2026)

Georg 18.12.: viele Tage + viele Übungsfälle für die Weihnachtsferien; Nachtrag: Schwerpunkt Röntgen + Sono, Filter „nur Röntgen/nur Sono“.

## Bestand vorher (15:55, nur gelesen)
9 Tage (23.11.–14.12.), 813 Fälle; Tage nur 1×/Woche, höchstens 10 Tage zurück, nach 8 Wochen gelöscht.

## Was jetzt anders ist (Code auf main daf2220, auf der VM seit 16:04, Dienst neu gestartet)
- `auffrischen.py`/`uebung_kern.py`: alle Werktage ab 01.10.2026 (≥ 10 fertige kp/rg-Fälle, bis 300 Fälle/Tag). Am Abend wird
  der heutige Ordi-Tag gespiegelt, 2 Tage später noch einmal (spät vidierte Befunde), dann werden Lücken gefüllt. CAS wird nur
  ordifrei gelesen (Mo–Do ab 20:15, Fr ab 13:30, Wochenende, nachts), ein langer Lauf hält bei Ordi-Beginn an. Sperre gegen
  doppelte Läufe, kleine Tage in `_ausgelassen.json` (7.12. 0 Fälle, 8.12. Feiertag, 11.12. 9 Fälle).
- **Nichts löschen bis 01.02.2027** (`AUFRAEUMEN_AB`), danach erst ab 120 Tagen.
- Tage ohne Senf-Ablage werden trotzdem aufgenommen; der Vorschlag ist dann leer und die Fallkarte sagt
  „Vorschlag leer: für diesen Tag nicht mehr gespeichert“.
- Tagesauswahl: `/api/tage` liefert die Zahlen je Tag. Die Versionsleiste (hängt in jeder Fassung, also auch in „Heute live“
  = Ordi-Version 3.35.56) beschriftet die Auswahl so: „Mo 23.11.2026 · 174 Fälle · kp 127 · rg 47 · Rö 88 · Sono 42“.
  Daneben gibt es den Filter „Alle Arten / nur Röntgen / nur Sono / nur Mammo / nur DEXA“ (`/api/faelle?art=`).
- Cron dca0d148f07b von 05:30/19:30 auf **05:45/20:45** verlegt; 19:30 lag Mo–Do vor der 20:15-Grenze.
- Paritäts-Gate: die jüngsten 10 Tage plus 2 ältere reihum (mit allen Tagen würde die Cron-Frist reißen; `--alle-tage` prüft alle).
  Gerüst-Nachrechnen mit Zeitbudget.
- Tests: `test_uebung.py`, `test_uebung_versionen.py` grün (neue Prüfungen für Kandidaten, Ordi-Zeit, Nichtlöschen, Nachspiegeln,
  Gate-Auswahl, Arten, Tag-Info, Filter, Beschriftung); die Tests für Gerüst und Parität sind ebenfalls grün.
- Auf der VM ist auf `paritaet.py` nur die Tage-Auswahl aufgesetzt; die neuere Fassung auf main (a3a6d19) kommt erst mit
  dem nächsten `einspielen`. Sicherung der alten Programme: `C:\RaK\kaiscribe_uebung\prog_vor_ferien_20261218-1604`.

## Bestand jetzt (18:51, Grundstock läuft weiter)
30 Tage (04.11.–18.12.), **3.407 Fälle**: kp 2.050 · rg 1.357 · **Röntgen 1.741** · **Sono 607** · Mammo 815 · DEXA 396
(Kombis zählen in jeder ihrer Arten; Mamma-Sono zählt zu Mammo). 17 Tage ohne Senf-Vorschlag (vor ~1.12.).
Der Lauf (`\RaK\RaK-UebFerien-grundstock`) füllt heute Abend die Tage bis 01.10. auf, erwartet sind rund 50 Tage und
über 5.000 Fälle. Danach kommt jeden Abend der neue Ordi-Tag dazu.

## Speicher
Die Übungsdaten liegen auf der VM-Platte C: (rund 400 GB frei, etwa 1,5 MB je 100 Fälle), nichts davon auf dem NAS. Auf X: kommen
wie bisher nur die Abgaben (KB je Fall; X: hat 256 GB frei).

## Offen / Folgejob
- `kaiscribe-uebung-ferien-viele-tage-n1-kontrolle`: Endstand nach dem Grundstock, Aufgabe aufräumen, Gate der Cron-Läufe prüfen.
- Browser-Sichtprüfung der neuen Tagesauswahl ging am Hetzner nicht (kein Browser). Abgedeckt ist sie durch die Node-Prüfung
  der Beschriftung und die Dienst-Tests.
- Arbeitsdateien: ~/cj/work/kaiscribe-uebung-ferien-viele-tage-n1/

## Abschluss
Die Übung hat jetzt 30 Ordi-Tage mit 3.407 Fällen (vorher 9 Tage, 813 Fälle).
Davon sind 1.741 Röntgen- und 607 Sono-Fälle, dazu 815 Mammo und 396 DEXA. 2.050 Fälle hat kp befundet, 1.357 rg.
Heute Abend kommen automatisch die übrigen Tage bis 1. Oktober dazu (erwartet: rund 50 Tage, über 5.000 Fälle).
Ab jetzt wird jeder Ordi-Tag am Abend dazugenommen. Bis Ende Jänner wird nichts gelöscht.
In der Tagesauswahl steht bei jedem Tag die Zahl der Fälle (gesamt, kp/rg, Röntgen/Sono).
Daneben kann man „nur Röntgen“ oder „nur Sono“ (auch Mammo/DEXA) wählen.
Bei älteren Tagen ist kein Senf-Vorschlag mehr gespeichert; die Fallkarte sagt das dann dazu.
Der Endstand kommt nach der Kontrolle morgen in diesen Chat.
