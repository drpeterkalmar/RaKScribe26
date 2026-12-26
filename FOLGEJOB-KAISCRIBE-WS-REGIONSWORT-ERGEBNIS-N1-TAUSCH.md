# Folgeauftrag: nur noch Tausch auf X: und Ordi-Abnahme (kaiscribe-ws-regionswort-ergebnis-n1-tausch)

Zuerst lesen: `BERICHT-KAISCRIBE-WS-REGIONSWORT-ERGEBNIS-N1-EINSPIELEN.md`. Übung, Browser und VM-Proben sind erledigt, nicht wiederholen.
Knapp arbeiten, keine Warte-Schleifen.

1. `gh release download 3.35.89 -p KaiScribe.exe` (ist eine neuere Version „Latest“ und freigegeben: diese), sha256 prüfen.
2. `python3 tools/buero/vm_tausch.py exe 3.35.89 eefe145ad88d7559038efb47c6bdbf9c93b5d6c8cfb23deb33a798cb17d40c82 <datei>`
   (Fr ab 13:30, Wochenende/Feiertag, Mo–Do 20:15–06:20, ohne offenes Diktat). Rückweg: `vm_tausch.py zurueck`.
   Bei `belegt`: nichts hart beenden. Kanban-Karte dieses Themas prüfen, denselben Auftrag mit späterem not-before neu einreihen, beenden.
3. Danach Abnahme Testpatient 451898 rg wie in den drei `FOLGEJOB-…-EINSPIELEN.md` (Abschnitt Ordi) samt kp-Gegenprobe; prüfen, dass
   `ansage_ueberall` = rg wirkt. Nie vidieren. CASWS14: Wächter läuft mit neuer Version, keine Fehlerfenster.
4. Erst wenn belegt live: Bericht ergänzen mit `## Abschluss` an Georg, höchstens 10 Zeilen, deutsch, keine Ursachen/Dateinamen:
   ab wann in Übung und Ordi; Ergebnis RH23 im Wortlaut, Skoliose der KI in einem Satz, RH3 und RH11 im Wortlaut (aus
   `BERICHT-KAISCRIBE-WS-REGIONSWORT-ERGEBNIS-N1.md`); „Vorschlag einarbeiten“ / „Vorschlag 2 einarbeiten“, Knopf „einarbeiten“,
   „Rückgängig“; in der Wortlautliste Normalsatz antippen oder einen Satz neu sprechen (Normalsatz, der dem Befund widerspricht,
   nicht behalten); die 3 Regeln gelten auch in der Ordi; bei Fersensporn/Knieerguss die Seite, bei Hyperlordose den Grad mitsprechen.

VERBOTEN: CAS ändern, C-MOVE/C-GET/C-STORE, Klicks an Befund-PCs.
