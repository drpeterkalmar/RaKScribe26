# senf-je-untersuchung-n1-einspielen – KaiScribe 3.33.7 (Senf je Untersuchung, Befund/Ergebnis, Senf-Rahmen) bauen, abnehmen, einspielen

Von `senf-je-untersuchung-n1` (30.11.2026, Bericht `BERICHT-SENF-JE-UNTERSUCHUNG-N1.md`). main `e6eca72` = 3.33.7, enthält 3.33.6
(Titel) und 3.33.5. **Ersetzt** `FOLGEJOB-KAISCRIBE-SENF-TITEL-N1-EINSPIELEN.md` (3.33.6 nie einzeln einspielen).
Release 3.33.7 ist **noch nicht** gebaut; CI-Lauf vom Hetzner aus nicht geprüft (kein gh) – beim Bauen ansehen.

> **MELDUNGSRUHE (Peter 11.11.2026):** nichts selbst an Telegram. Was nur Peter kann → `kanban.py peter …` + Zeile „👉 …“.

## Voraussetzung
- Tausch #531 (3.33.5, `FOLGEJOB-KAISCRIBE-LEKTOR-TAUSCH-N3.md`) ist erledigt. Nie zwei Tausche in einem Fenster. Nur ordifrei
  (Mo–Do ab 17:30, Fr ab 13:30, Sa/So).
- opus_senf 1.16.0 ist live (ris-mods `~/cj/work/senf-je-untersuchung-n1/OK`, sonst `einspielen.log`). Bis dahin zeigt 3.33.7
  alte Ablagen wie 3.33.6 – kein Hindernis, aber die Abnahme braucht die neuen Zeilen (synthetisch, s. u.).
- **Vor oder mit 3.33.7:** Brücken-Kontrolle #470 auf dem DB-Dienst der Automaten-VM (ris-mods `bruecke/casdb.py` + `bruecke/senf_marke.py`,
  feste Kopien `ordi-hermes/senf_marke_n1/`, Weg `automaten_vm/mac/senf1_dienst_vm.py probe|tauschen`, braucht den Mac) – sie sucht
  jetzt auch „Senf Ende“, „- Senf -“ und den Gedankenstrich. Ohne das meldet die Vidierlisten-Kontrolle stehen gebliebene Rahmen nicht
  (die KaiScribe-Warnung beim Schließen gibt es trotzdem).

## Ablauf
1. Release bauen: `gh workflow run build-exe.yml -f release=true`. Windows-UI-Test (EXE) + Tests grün, sha256 von `KaiScribe.exe` notieren.
2. Abnahme am Testpatienten 451898, nur mit einer Kopie (neuer Ordner), nie vidieren, alles stornieren.
   a. Synthetische Senf-Ablage für eine 451898-Diktatnummer, ein Eintrag `untersuchung` „lws,bü“, Zeilen
      `RH 1 · lws · Befund: Osteochondrose L5/S1`, `RH 1 · lws · Ergebnis: Osteochondrosis L5/S1.`, `RH 1 · bü · bü: unauffällig`.
      SpeechMagic-Diktat (kp) öffnen. Erwartet genau einmal:
      `————Senf————` / `LWS:` / `Befund: …` / `Ergebnis: …` / `bü: unauffällig` / `————Senf Ende————`.
   b. **Gedankenstrich prüfen** in SpeechMagic, im CAS-Brief und in Word (Formatierer). Kommt „—“ verstümmelt an (?, Kästchen, Ã¢…):
      in `config.ini` `SM_SENF_RAHMEN = minus` → `----- Senf -----` / `----- Senf Ende -----`, a. wiederholen, im Bericht sagen.
   c. Abgleich später: Ablage `v` + 1 mit a_-Eintrag `Vara: x` → die Zeile kommt VOR `————Senf Ende————`, kein zweiter Rahmen.
   d. Strg+Alt+S: genau die zwei Rahmenzeilen weg, Inhalt bleibt. Diktat zu → keine Warnung; wieder auf → nichts doppelt.
   e. Rahmen stehen lassen, Diktat zu → rote Warnung „Senf-Rahmen … Vidieren“. Altes Diktat mit `[SENF] …`-Zeilen öffnen → nichts
      eingefügt, Strg+Alt+S entfernt die alten Marken.
   f. Senf-Feld (Brücke, CAS-Auftrag mit Leistungen): gleiche Blöcke, lesbare Namen („Beckenübersicht: unauffällig“), ohne Rahmen.
   Rot → nicht einspielen, Fix-Job.
3. Tausch wie gehabt: `kaiscribe_x_tauschen.ps1 -Schritt exe -Tag <ver> -Sha <sha>` (alte EXE → `.alt`, Wächter über den Nachfolger-Weg,
   kein Kill). Wächter-PID + `[INIT]` mit 3.33.7 belegen.
4. Erster echter kp-Fall mit Senf: Log `[SM] … eingefügt` (Zeilenzahl), nur Nummern/Längen protokollieren.
5. Nachtrag in `BERICHT-SENF-JE-UNTERSUCHUNG-N1.md` (≤ 6 Zeilen). Die Meldung an Peter macht die Queue.
