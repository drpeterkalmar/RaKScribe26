# Folgeauftrag: Ansage überall / Nachdiktat / Funktionsaufnahmen einspielen und abnehmen (kaiscribe-ws-regionswort-ergebnis-n1-einspielen)

Repo RaKScribe26. Code liegt auf main (Commit „rg: Regionswort als Ansage überall …“, Version ab 3.35.85; ist main weiter, die neueste Version nehmen).
Zuerst lesen: `BERICHT-KAISCRIBE-WS-REGIONSWORT-ERGEBNIS-N1.md` (Soll im Wortlaut, Rückweg).

1. **EXE und Freigabe:** GitHub „Tests“ und Windows-EXE grün, dann `python3 tools/uebung/freigabe.py pruefen` (Soll-Fälle, Browser-Probe
   der Übung samt `A2512-…`, VM-Gate). Ohne grünen Beleg nichts einspielen.
2. **Übung:** Übungsdienst auf der VM erst neu starten, wenn keine Sitzung aktiv ist (Georg übt am Tag 23.12.). Abgaben und Korrekturen
   müssen erhalten bleiben: vorher und nachher zählen. Übung auf die neue Version, dann RH23, RH3 und RH11 (Tag 23.12.) mit den
   echten Diktaten neu rechnen und mit dem Bericht vergleichen.
3. **Ordi:** Tausch auf X: nur Fr ab 13:30, Wochenende/Feiertag oder Mo–Do 20:15–06:20, nur ohne offenes Diktat. Sichern, sha256 prüfen, Rückweg notieren.
   Regel-Datei `nur_befund_regeln.json` steckt in der EXE: nach dem Tausch prüfen, dass `ansage_ueberall` = rg wirkt.
4. **Abnahme (Testpatient 451898, rg):** a) RH23-Diktat mit Kommas → 6 Punkte, kein „BWS/LWS“ als Ansage. b) RH3 beide Diktate →
   nichts doppelt, Kardiomegalie im Thorax, Rippe im Hemithorax. c) RH11 → Bewegungsdiagramm mit dem diktierten Satz, Überdachung bleibt.
   d) Gegenprobe kp mit einem Satz: unverändert. Befundfeld wörtlich in den Bericht.
5. **Meldung** erst wenn belegt live: an Georg (Chat des Bestellers dieses Auftrags) höchstens 5 Zeilen: Ergebnis RH23 im Wortlaut, ab wann in Übung und
   Ordi, die Skoliose der KI in einem Satz; dazu RH3 und RH11 im Wortlaut. Keine Ursachen, keine Dateinamen. Der Text kommt in den
   Bericht unter `## Abschluss`; nicht selbst senden.

VERBOTEN: CAS ändern, C-MOVE/C-GET/C-STORE, Klicks an Befund-PCs mit offenem Diktat. kp-Weg nicht ändern.
Rückweg: vorige EXE (3.35.84) zurücktauschen, Übung auf 3.35.84.
