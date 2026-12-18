# kaiscribe-rh43-ergebnis-je-untersuchung-n1-einspielen – RH43 „Ergebnis je Untersuchung“ in die Ordi

Von `kaiscribe-rh43-ergebnis-je-untersuchung-n1` (Fr 18.12.2026, Bericht `BERICHT-KAISCRIBE-RH43-ERGEBNIS-JE-UNTERSUCHUNG-N1.md`,
Code auf main). Georg 18.12.: „alles gleich in die Ordi“ → nächstes ordifreies Einspielfenster (Fr ab 13:30 bzw. abends/Wochenende).

## Ablauf (wie kaiscribe-tausch-1812-frueh, `BERICHT-KAISCRIBE-TAUSCH-1812-FRUEH.md`)
1. Version erst jetzt vergeben (nächste 3.35.x nach dem dann aktuellen main), Release-EXE über CI bauen.
2. Gates: Freigabe (Soll-Fälle, Browser-Übung, VM-Gate, Öffnen) grün; Windows-UI-Test der EXE grün.
3. VM-Probe mit genau dieser EXE an rg-Testfällen, zusätzlich RH43 nachgestellt (Schulter bds + Knie bds, Diktat aus Soll-Fall
   `RH43-ERGEBNIS-JE-UNTERSUCHUNG`): je Untersuchung eigenes Ergebnis, kein „Schulter beidseits“/„Kniegelenk beidseits“ im Text,
   AC-Satz bei Schulter, Hinweisleiste je Abschnitt eine Zeile. kp unverändert (Soll-Fall `RH43-KP-AUS`).
4. Tausch X: mit Sicherung + getestetem Rückweg (`vm_tausch.py lage`), nur außerhalb der Ordi-Zeit, Büro-PC exklusiv.
5. Übung (Web) live mit derselben Fassung; Browser-Check der Übung am Mac.

VERBOTEN wie immer: CAS ändern, C-MOVE/C-GET/C-STORE, Header, CAS-DB schreiben. Keine Patiententexte in Commits/Berichten.
Meldungsruhe: nichts selbst an Telegram; Kurzmeldung in „RaK Sonstiges“ übernimmt die Queue über den `## Abschluss`.
