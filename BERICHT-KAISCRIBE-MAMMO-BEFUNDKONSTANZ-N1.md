# Bericht kaiscribe-mammo-befundkonstanz-n1 (29.12.2026)

Mammographie: Befundkonstanz mit Datum der Voruntersuchung, Vorbefund ohne Prüfzeile (nur Übung, rg). **Gebaut und auf main, noch nicht in der Übung** (Teil 2 gebündelt mit `kaiscribe-senf-ansage-prueffaelle-n1-einspielen`).

## Ursache
- Stand der Vorbefund schon im Gerüst, übersprang `unveraendert_anwenden` den diktierten Satz ohne Meldung.
- Weitere Lücke gefunden: Bei gesperrtem Vorbefund (auffälliger Vorschlag, Vara ab 76) wurde er nach einem diktierten Satz und „unverändert“ doch übernommen. In der Übung für rg behoben, in der Ordi besteht das weiter (Schalter aus).

## Geändert
- `voruntersuchung.py`: Vergleich erkennen (alle Formeln, „Befund Konstanz“ getrennt, eigenes Datum, BI-RADS im selben Satz), Satz bilden, alte Vergleiche aus dem übernommenen Text nehmen.
- `nur_befund.py`: eigener Zweig für die Mammographie. Die Prüfzeile bleibt innen als Kennzeichen und kommt nie in den Text. Nach einer Handänderung wird das Kennzeichen wiederhergestellt, die Sperren greifen weiter.
- Übung: vorgerechnetes Gerüst, Korrigieren-Fenster und Lösungsansicht ohne die Zeile. Gespeicherte Abgaben bleiben unverändert.
- Schalter `mammo_befundkonstanz` in `nur_befund_regeln.json`: Übung rg, Ordi leer.

## Entscheidungen
- „Unverändert“ und „keine Änderung“ bleiben im Wortlaut („Im Vergleich zum … unveränderter Befund.“), nur „idem“ und „wie Vorbefund“ werden „Befundkonstanz“.
- Aus einem alten Vergleichssatz mit Inhalt fällt nur der Vergleich weg, der Inhalt bleibt.
- Ohne diktierten Vergleich bleibt der Vorbefundtext wie bisher, auch ein alter Vergleichssatz darin (mit dem Datum des Vorbefunds, seit 17.12.).
- Gesperrter Vorbefund: „Befund bitte diktieren“ bleibt stehen, der diktierte Vergleich steht ohne Datum darunter. Nur das kurze „Unverändert.“ ersetzt die Zeile weiter (Georg 18.12.).
- Nur Mamma-Sono ohne Mammographie: unverändert. Dort bewirkt „Befundkonstanz“ weiterhin nichts Sichtbares.

## Geprüft
- Neuer Test `test_mammo_befundkonstanz.py` (in GitHub Actions): alter Stand 63 rot, jetzt alle grün.
- 11 neue Soll-Fälle `MK-…`, Regel `mamma-befundkonstanz`; 11 bestehende Soll-Fälle für die Übung angepasst (Vermerk Georg 29.12.2026).
- Alle Soll-Fälle, Festschreibung, Regel-Register, Parität und die übrige Offline-Suite grün. Am Mac auf dem alten Stand genauso rot: live_anzeige_aus, maske_ablauf, sm_waechter_absturz; deploy_guard läuft hier nicht (yaml fehlt).
- Browser-Probe `e2e_birads.py` PC und Handy 40/40. Kosten 0 $.
- Nebenbei: `test_nur_befund_exe.py` war durch die Soll-Fälle `MO-…` (3.35.120) rot. Der Test rechnet diese Brustfälle jetzt wie der Übungsdienst.

## Offen für Teil 2
- Volle Freigabe mit Browser-Soll-Lauf und VM-Gate, Release, Einspielen.
- Zählung auf der VM: `mamma_zaehlung.py` rechnet jetzt auch die Befundkonstanz je Fall durch (nur lesend, nur Zahlen, Feld `befundkonstanz`). Beleg RH6 vom 17.12.

## Beleg in der Übung (30.12.2026, 3.35.124)
- Zählung: 948 Brustfälle mit übernommenem Vorbefund; Datum richtig, ohne Prüfzeile, ACR/BIRADS gleich je 948. Ein Vergleich 930, Ergebnis ohne Vergleich 924: 23 davon durch eine weitere Untersuchung im selben Fall, 1 durch einen Vergleich, der schon im alten Ergebnis stand.
- 20261217 RH6: Vergleich mit Datum vorn im Absatz Mammographie. E2E BI-RADS grün. kp und Röntgen unverändert.
- Lehrbuch auf aktiv (nur Übung).

## Abschluss
Ist in der Übung: „Mammographie: Im Vergleich zum 03.05.2024 Befundkonstanz. Kein suspekter Herdbefund.“
Das Datum stimmt in allen 948 Übungsfällen mit Vorbefund, die Prüfzeile steht nicht mehr im Befund.
Ohne passenden Vorbefund bleibt „Befund bitte diktieren“.
