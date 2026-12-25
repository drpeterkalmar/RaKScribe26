# Folgeauftrag: Ganzes Diktat in die Übung einspielen und abnehmen (kaiscribe-ganzes-diktat-n1-einspielen)

Repo RaKScribe26. Code liegt auf main (Version ab 3.35.86; ist main weiter, die neueste nehmen). Zuerst lesen: `BERICHT-KAISCRIBE-GANZES-DIKTAT-N1.md`.
Bau ist fertig, NICHT neu bauen. Ordi (X:) wird hier NICHT getauscht; `ganzes_diktat.ordi` bleibt leer bis Georgs Ja, kp bleibt aus.

1. GitHub „Tests“ und Windows-EXE grün, Freigabe-Beleg wie üblich (`tools/uebung/freigabe.py`). Ohne grünen Beleg nichts einspielen.
   Ist die Übung durch `kaiscribe-ws-regionswort-ergebnis-n1-einspielen` schon auf dieser Version: nur Punkt 3–5.
2. Übung über Mac-peer-run einspielen (nie am Hetzner bauen), nur wenn keine Sitzung aktiv ist. Abgaben und Korrekturen vorher/nachher zählen.
3. Prüfen, dass rg das ganze Diktat rechnet (Aufruf mit Opus 5.6 low) und kp nicht. RH23, RH3, RH11 (Tag 23.12.) und RH12, RH22 (Tag 18.12.) mit den echten
   Diktaten rechnen, mit dem Bericht vergleichen. Ein Fall mit Ergänzung nach „Fertig“ und einer mit „Streiche …“.
4. Browser-Check am Mac: geänderte Stellen kurz farbig, Knopf ⟲ „Neu ordnen“, Prüfzeile nur im Schreibraum, Rückfall nach der Frist.
5. Ist `kaiscribe-vorschlag-einarbeiten-n1` auf main: RH1 (23.12.) mit „Vorschlag einarbeiten“ im ganzen Diktat rechnen. Danach den dritten Lauf für die
   restlichen 19 Abgaben (`~/cj/work/kaiscribe-ganzes-diktat-n1/messen`, live.py/bilanz.py; Testbudget dieses Auftrags, ca. 0,6 $).
6. Bericht mit `## Abschluss`, höchstens 5 Zeilen für Georg: ab wann in der Übung, was er ausprobieren soll, Vorschlag einarbeiten ja/nein, Frage Ordi ja/nein.

Sperren: CAS nicht ändern, kein C-MOVE/C-GET/C-STORE, keine Klicks an Befund-PCs. Live-KI nur über `tools/testkosten.py`. Keine eigenen Telegram-Meldungen.
Rückweg: `nur_befund_regeln.json → ganzes_diktat.uebung` leeren bzw. vorige Übungsversion.
