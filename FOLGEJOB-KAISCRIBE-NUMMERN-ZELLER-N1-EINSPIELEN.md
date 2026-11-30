# Teil 2 zu kaiscribe-nummern-zeller-n1: einspielen + Abnahme an 451898 (rg und kp)

Bericht Teil 1: `BERICHT-KAISCRIBE-NUMMERN-ZELLER-N1.md`. Version **__VERSION__** (auf main). Sie enthält alles davor. Ist bis zum Einspielen schon ein anderer KaiScribe-Stand freigegeben, wird nur
EINMAL getauscht, und zwar auf den neuesten main-Stand, der beides enthält.

Neu (Georg 30.11.2026):
1. **Ergebnis sofort lückenlos.** Wird im rechten Befundfeld ein nummerierter Ergebnispunkt gelöscht, eingefügt oder
   verschoben, stehen die Punkte ~0,3 s später wieder 1., 2., 3. … Das gilt auch nach Diktat-Ergänzung, Reset und
   Restructure, und vor Kopieren/EOL/CAS-Brief immer. Bleibt ein Punkt übrig, verschwindet die Nummer; bei wieder ≥ 2
   wird nummeriert. Cursor und Markierung bleiben stehen. Befundtext, Messwerte und Datum bleiben unberührt, ebenso ein
   Ergebnis-Absatz ganz ohne Nummern (Ordi-Baustein, IB-Lab-Absatz).
2. **Unklar-Gate für Namens-Begriffe.** Ein „X-Y-Sklerose“-artiger Begriff, dessen Name weder im Fachwortschatz noch in
   den Vorlagen vorkommt (z. B. „Zeller-Ortens-Sklerose“), wird nicht übernommen. Stattdessen erscheint eine rote
   Prüfzeile mit dem Satz wörtlich.

Regeln wie im Hauptauftrag: Ordi-Systeme nur Mo–Do ab 17:30, Fr ab 13:30 oder am Wochenende. 451898 nie vidieren, alles
stornieren. Nie in die CAS-DB schreiben. Keine Patientendaten nach außen, nur Nr./Abschnittsnamen. Meldungsruhe.
VERBOTEN: C-MOVE/C-GET/C-STORE, Bilder holen/senden, Header, dcm4chee, Klicks an Befund-PCs außer dem Abnahme-Ablauf 451898,
CAS ändern.

## A. Vorbedingung
GitHub: „Build Windows EXE“ und „Windows UI-Test (EXE)“ für den main-Stand grün (SHA aus dem API-`digest`). Im UI-Test
muss die neue Prüfung „Ergebnis lückenlos im echten Textfeld (1,2,3,6,8,9 → 1–6, Cursor bleibt …)“ grün sein. Die CI
prüft außerdem `tsc`/`eslint` der Web-App. Am Hetzner gab es keine node_modules, deshalb dort nur Node-Tests der Module.
Ist etwas rot: nicht tauschen, Ursache beheben (Folgejob), nichts melden.

## B. Abnahme an 451898 mit der KaiScribe-KOPIE, VOR dem Tausch (Befunder rg, ein Lauf zusätzlich kp)
Werkzeug wie bei den letzten Abnahmen (`tools/buero/*_abnahme.py` über ris-mods `e2e/diktat_e2e.py`): Kopie als Gast,
echter CAS-Auftrag, echte Spracherkennung aus einer WAV der Teststrecke (LWS-Diktat mit ≥ 4 Ergebnispunkten), echte KI
über Konto A. Je Fall einen frischen Eintrag.
1. **N1:** Befund erzeugen (INS). Im rechten Feld 2 Ergebnispunkte aus der Mitte löschen (z. B. Punkt 2 und 4, je ganze
   Zeile). Erwartet ≤ 1 s später: lückenlos 1., 2., 3. … und der Cursor an der Löschstelle. Danach EOL.
   **Brieftext als Beleg:** `<nr>.rakscribe.txt` in der Ablage, Abschnitt Ergebnis lückenlos.
2. **N2:** Bis auf 1 Punkt löschen, dann ist die Nummer weg. Einen Punkt tippen, dann steht wieder „1.“/„2.“. Danach
   „Befund kopieren“: In der Zwischenablage ist das Ergebnis lückenlos.
3. **N3 (Unklar-Gate):** Ein LWS-Diktat, dessen Transkript „neue Zeller-Ortens-Sklerose“ enthält. Das liefert z. B. eine
   STT-Attrappe der Kopie mit genau diesem Rohtext: Im Original-Fall 20261130139 kam der Begriff schon aus Chirp. Erwartet: Der Satz fehlt im Befund, rechts
   steht die rote Zeile „… nicht übernommen – „Zeller-Ortens-Sklerose“ unbekannt (Hörfehler?), bitte prüfen“, und im Log
   steht `[UNKLAR] 1 Satz/Sätze …` ohne den Wortlaut.
4. Im Log der Kopie: `[BEFUNDFELD] Ergebnis lückenlos neu nummeriert (…)` bzw. `(…, vor dem Weiterschicken)`.
5. Alle Läufe stornieren, nie vidieren. Seitenbild ohne Patientendaten nur vom Befundbereich (falls Bild:
   `docs/einspielen/nummern_lueckenlos_451898.png`, Tailscale-Adresse für Georg).
Bei Rot: nicht tauschen bzw. Rollback (`-Schritt zurueck`), Ursache beheben (Folgejob/Karte „tun“), nichts melden.

## C. Tausch
Wie bei den letzten Einspielungen (`kaiscribe_x_tauschen.ps1 -Schritt exe -Tag <version> -Sha <sha>`, `.alt` bleibt).
Achtung, X:-EXE-Halter (SM-Wächter) und Büro-Sitzung cas: siehe die offenen Lektor-Tausch-Jobs (n3), nicht doppelt
tauschen. Beleg je PC über `bruecke_<PC>.log` bzw. den Fenstertitel.

## D. Bericht + Meldung (erst wenn belegt live)
Nachtrag in `BERICHT-KAISCRIBE-NUMMERN-ZELLER-N1.md` (≤ 8 Zeilen): Version live seit, N1–N3, Brieftext-Auszug
(nur Ergebnis-Abschnitt des Testpatienten). Vor 07:00 kurzer Bericht an Georg (Gruppe RaK Sonstiges) über die Queue-
Abschlusszeile: „Ergebnis-Punkte nummerieren sich beim Löschen/Einfügen sofort neu; erfundene Namens-Begriffe wie
‚Zeller-Ortens-Sklerose‘ kommen nicht mehr in den Befund, sondern als rote Prüfzeile.“
