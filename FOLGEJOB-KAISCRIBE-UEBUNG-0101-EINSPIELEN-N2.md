# KaiScribe: Regeln vom 01.01.2027 freigeben und in die Übung einspielen (kaiscribe-uebung-0101-einspielen-n2)

Besteller: Georg Riegler, 01.01.2027 19:30: „bauen. als regel in der Übung und in der Ordi.“; 11:01: Übung zuerst, spätestens 07.01. alles gleich.
Der Vorlauf `kaiscribe-uebung-0101-einspielen` lief in der Leicht-Spur (kein Browser) und hat NICHT freigegeben und NICHT eingespielt.

## Stand 02.01.2027 ca. 00:45
- Auf main: Brust-Regeln (3.35.146), Nachdiktat Brust/Knochendichte (3.35.147, für rg in der Übung an, Ordi Schalter NACHDIKTAT_MAMMA_DEXA
  aus, am 04.–06.01. NICHT einschalten), Nervenregeln (3.35.148), Startansicht (3.35.143), Cursor-Diktat (ab 3.35.145 einspielen, nicht
  3.35.144), „Notiz an Hermes“ (3.35.145), Mediastinum (3.35.149). Immer den neuesten Stand von main nehmen.
- Berichte: BERICHT-KAISCRIBE-{BRUST-REGELN-0101,NERVEN-REGELN-0101,NACHDIKTAT-CURSOR,NOTIZ-HERMES,STARTANSICHT}-N1.md.
- Behoben: CI rot zu 3.35.148 war ein Fehler im Paritäts-Gate (Textquelle aus früherem Lauf), Commit 509eee0.
- Kein EXE-Release für 3.35.146–149 gebaut (hätte „Latest“ während des Einspielens der Startansicht verschoben).

## Aufgaben
1. Prüfen, dass `kaiscribe-startansicht-n1-einspielen` fertig ist (nie zwei Freigaben, nie ältere über neuere Fassung). CI „Tests“ zum neuesten
   main muss grün sein; rot selbst beheben.
2. Volle Freigabeprüfung samt Ordi-EXE und Windows-Oberfläche, nie abkürzen (Vorlage: /tmp/freigabe-3.35.143.sh, Zeiten und Version anpassen).
3. Übung: erst nach 15 Minuten ohne Eingabe von Georg, Eingaben vorher sichern, nachher vergleichen, Rückweg sichern. Montag 06:30–09:30 ruht.
4. Beleg im Browser an der laufenden Übung als rg, mit Kopien und `&probe`, ohne Abgabe, Georgs Abgaben nicht verändern:
   - 02.11. RH9, RH15, RH17, RH18, RH30 und 27.09. RH1, RH2, RH3, RH4 mit den gespeicherten Diktaten; Soll je Fall aus den Punkten der Berichte.
   - Knopf „Ultraschall weg“ (U✕) anklicken; Auswahl „Nerv nicht erkannt, bitte wählen“ (Klick wählt, zweiter Klick nimmt zurück).
   - Cursor-Diktat: Beispielfall Knie aus der Vidierliste (26.12.), hinter „Gonarthrose“ klicken, „medial“ → „… Gonarthrose medial.“, kein neuer
     Punkt, unten „Eingefügt: …“; zweites Wort ohne Klick geht dahinter weiter; „Rückgängig“. Zusätzlich Handy-Breite/Touch: Stelle bleibt.
   - „Notiz an Hermes: Test.“ in die Tippzeile → Befund unverändert, „Notiz gespeichert“, Datei unter <Übungsordner>/notizen_hermes/<Tag>/;
     Testdatei danach löschen.
5. Ordi: kein eigener Tausch. Version bis So 03.01. 20:00 freigegeben → geht am 04.01. mit (`claude_job.py nachtrag
   kaiscribe-ws-regionswort-ergebnis-n1-tausch`), sonst Reserve 05./06.01. Ergebnis in die Abnahme `kaiscribe-ordi-gleichstand-n1-abnahme`
   eintragen (dort auch: „Notiz an Hermes“ schreibt nach X:\KaiScribe\Daten\notizen_hermes).
6. Nebenbefund ansehen (nicht blockierend): das Übungs-Gerüst zum unauffälligen N. pudendus (rg) schreibt beim Öffnen „erscheinen
   ansonsten regelrecht“, der Ordi-Weg ohne „ansonsten“. War schon vor diesen Regeln im Gate so ausgeglichen; wenn falsch, Folgeauftrag.

VERBOTEN: CAS ändern, C-MOVE/C-GET/C-STORE, Klicks an Befund-PCs, Testversand, Mails, Patientendaten in Berichten. Repo ist ÖFFENTLICH.

## Abschluss (deutsch, höchstens 8 Zeilen, für Georg, einfache Worte, ohne Dateinamen)
Ab wann es in der Übung läuft, je RH-Fall richtig/nicht richtig, was fehlt, wann es in die Ordi kommt. Beim Cursor-Diktat und bei „Notiz an
Hermes“ dazusagen, seit wann das in der Übung ist.
