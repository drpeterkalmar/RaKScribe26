# senf-je-untersuchung-n1-einspielen – KaiScribe 3.33.8 (Senf je Untersuchung, Befund/Ergebnis, Senf-Rahmen, Langtitel) bauen, abnehmen, einspielen

**ERLEDIGT bis auf die Abnahme 01.12.2026 17:43 (kaiscribe-tausch-531-jetzt):** Release 3.33.12 gebaut (UI-Test grün) und live auf X:. Abnahme 2.g/2.h am 451898 offen → `FOLGEJOB-KAISCRIBE-TAUSCH-531-KONTROLLE.md` Punkt 3.

**Stand 01.12.2026 abends (sm-waechter-nicht-eingefuegt-n1):** gebündelt zu **3.33.12** (= 3.33.11 + SM-Wächter: Zwischenablage
frei abwarten, bis zu 4 sofortige Wiederholungen, 10 Versuche mit wachsendem Abstand, Nachkontrolle nach 10/30 s; Bericht
`BERICHT-SM-WAECHTER-NICHT-EINGEFUEGT-N1.md`). Überall unten gilt 3.33.12 statt 3.33.11. Möglichst schon als Ziel von Tausch #531
(Nachtrag 4 in `FOLGEJOB-KAISCRIBE-LEKTOR-TAUSCH-N3.md`), dann gibt es nur einen Tausch.
Zusätzliche Abnahme (2.h) am 451898: ein Diktat mit Senf öffnen. Im Log steht `Versuch 1/10 … eingefügt` und
`Kontrolle nach 3 s – steht drin`, nach 10 s und 30 s je `Kontrolle nach … – steht drin`. Dann das Diktat schließen, ohne zu
speichern, und neu öffnen: nichts doppelt. Senf von Hand löschen und weiterschreiben: nach 10/30 s „nichts nachgelegt“.

**Stand 01.12.2026 (senf-struktur-aufraeumen-n1, Anlass RH 109):** gebündelt zu **3.33.11** (= 3.33.10 + Senf-Struktur). Überall
unten gilt 3.33.11 statt 3.33.8/3.33.10; nach Tausch #531 (Ziel 3.33.10) als EIN eigener Tausch. Neu in 3.33.11 (Bericht
`BERICHT-SENF-STRUKTUR-AUFRAEUMEN-N1.md`, Gate `tests/offline/test_senf_struktur.py`): Leerzeile zwischen den Blöcken, Sammelblock
„IB Lab / Rho:“ (alle Abgleich-Zeilen, „⚠ Prüfen …“ zuerst) vor „Senf Ende“, „Vergleich: …“ einmal als letzte Zeile, Nebenbefund-Zeile
vor dem Ergebnis; Nachzügler (Abgleich später) kommen im Rahmen VOR die Vergleich-Zeile. Die VM liefert das schon (opus_senf
server_senf 1.12.1 / vm_senf 1.18.0 / senf_abgleich 1.5.0, live seit 01.12. 13:44/13:58).
Zusätzliche Abnahme (2.g): synthetische Ablage wie in `test_senf_struktur.py` (3 Blöcke mit `titel`, `RH 1 · lws · Nebenbefund: …`,
`RH 1 · Vergleich: Voraufnahme vor ca. 4,5 J`), erst ohne a_-Eintrag öffnen → Blöcke + Leerzeile + Vergleich; dann `v` + 1 mit
a_-Eintrag `⚠ Prüfen: RBfracture meldet Fraktur BWS` + `Rho: …` → `IB Lab / Rho:` + beide Zeilen stehen VOR dem Vergleich, genau eine
Leerzeile davor; Leerzeilen in SpeechMagic/CAS/Word prüfen (kommen sie an, bleiben sie nach Strg+Alt+S?).

**Stand 30.11.2026 (senf-titel-langform-n1):** gebündelt zu **3.33.8** = 3.33.7 + Senf-Untersuchungstitel wie der Befundtitel
(„Röntgen der LWS in 2 Ebenen:“ statt „LWS:“; Titel kommt von der Senf-VM, Ablage-Eintrag `titel`, opus_senf vm_senf 1.17.0;
Bericht `BERICHT-SENF-TITEL-LANGFORM-N1.md`). Überall unten gilt 3.33.8 statt 3.33.7. 3.33.7 nie einzeln einspielen.

Von `senf-je-untersuchung-n1` (30.11.2026, Bericht `BERICHT-SENF-JE-UNTERSUCHUNG-N1.md`). main `e6eca72` = 3.33.7, enthält 3.33.6
(Titel) und 3.33.5. **Ersetzt** `FOLGEJOB-KAISCRIBE-SENF-TITEL-N1-EINSPIELEN.md` (3.33.6 nie einzeln einspielen).
Release 3.33.7 ist **noch nicht** gebaut; CI-Lauf vom Hetzner aus nicht geprüft (kein gh) – beim Bauen ansehen.

> **MELDUNGSRUHE (Peter 11.11.2026):** nichts selbst an Telegram. Was nur Peter kann → `kanban.py peter …` + Zeile „👉 …“.

## Voraussetzung
- Tausch #531 (3.33.5, `FOLGEJOB-KAISCRIBE-LEKTOR-TAUSCH-N3.md`) ist erledigt. Nie zwei Tausche in einem Fenster. Nur ordifrei
  (Mo–Do ab 17:30, Fr ab 13:30, Sa/So).
- opus_senf 1.16.0 ist live (ris-mods `~/cj/work/senf-je-untersuchung-n1/OK`, sonst `einspielen.log`), für die Langtitel auch
  vm_senf 1.17.0 (`~/cj/work/senf-titel-langform-n1/OK`). Ohne 1.17.0 zeigt 3.33.8 die Kurznamen wie 3.33.7 („LWS:“). Bis dahin zeigt 3.33.7
  alte Ablagen wie 3.33.6 – kein Hindernis, aber die Abnahme braucht die neuen Zeilen (synthetisch, s. u.).
- **Vor oder mit 3.33.7:** Brücken-Kontrolle #470 auf dem DB-Dienst der Automaten-VM (ris-mods `bruecke/casdb.py` + `bruecke/senf_marke.py`,
  feste Kopien `ordi-hermes/senf_marke_n1/`, Weg `automaten_vm/mac/senf1_dienst_vm.py probe|tauschen`, braucht den Mac) – sie sucht
  jetzt auch „Senf Ende“, „- Senf -“ und den Gedankenstrich. Ohne das meldet die Vidierlisten-Kontrolle stehen gebliebene Rahmen nicht
  (die KaiScribe-Warnung beim Schließen gibt es trotzdem).

## Ablauf
1. Release bauen: `gh workflow run build-exe.yml -f release=true` (Stand 3.33.8). Windows-UI-Test (EXE) + Tests grün, sha256 von `KaiScribe.exe` notieren.
2. Abnahme am Testpatienten 451898, nur mit einer Kopie (neuer Ordner), nie vidieren, alles stornieren.
   a. Synthetische Senf-Ablage für eine 451898-Diktatnummer, ein Eintrag `untersuchung` „lws,bü“, Zeilen
      `RH 1 · lws · Befund: Osteochondrose L5/S1`, `RH 1 · lws · Ergebnis: Osteochondrosis L5/S1.`, `RH 1 · bü · bü: unauffällig`.
      SpeechMagic-Diktat (kp) öffnen. Erwartet genau einmal:
      `————Senf————` / `LWS:` / `Befund: …` / `Ergebnis: …` / `bü: unauffällig` / `————Senf Ende————`.
      Mit Langtitel (Eintrag zusätzlich `"titel": {"lws": "Röntgen der LWS in 2 Ebenen", "bü": "Röntgen des Beckens"}`):
      `Röntgen der LWS in 2 Ebenen:` / `Befund: …` / `Ergebnis: …` / `Röntgen des Beckens: unauffällig` – im Senf-Feld dieselben Titel.
   b. **Gedankenstrich prüfen** in SpeechMagic, im CAS-Brief und in Word (Formatierer). Kommt „—“ verstümmelt an (?, Kästchen, Ã¢…):
      in `config.ini` `SM_SENF_RAHMEN = minus` → `----- Senf -----` / `----- Senf Ende -----`, a. wiederholen, im Bericht sagen.
   c. Abgleich später: Ablage `v` + 1 mit a_-Eintrag `Vara: x` → die Zeile kommt VOR `————Senf Ende————`, kein zweiter Rahmen.
   d. Strg+Alt+S: genau die zwei Rahmenzeilen weg, Inhalt bleibt. Diktat zu → keine Warnung; wieder auf → nichts doppelt.
   e. Rahmen stehen lassen, Diktat zu → rote Warnung „Senf-Rahmen … Vidieren“. Altes Diktat mit `[SENF] …`-Zeilen öffnen → nichts
      eingefügt, Strg+Alt+S entfernt die alten Marken.
   f. Senf-Feld (Brücke, CAS-Auftrag mit Leistungen): gleiche Blöcke, gleiche Titel wie SpeechMagic (mit `titel` der Langtitel,
      ohne `titel` lesbare CAS-Namen wie „Beckenübersicht: unauffällig“), ohne Rahmen.
   Rot → nicht einspielen, Fix-Job.
3. Tausch wie gehabt: `kaiscribe_x_tauschen.ps1 -Schritt exe -Tag <ver> -Sha <sha>` (alte EXE → `.alt`, Wächter über den Nachfolger-Weg,
   kein Kill). Wächter-PID + `[INIT]` mit 3.33.8 belegen.
4. Erster echter kp-Fall mit Senf: Log `[SM] … eingefügt` (Zeilenzahl), nur Nummern/Längen protokollieren.
5. Nachtrag in `BERICHT-SENF-JE-UNTERSUCHUNG-N1.md` (≤ 6 Zeilen). Die Meldung an Peter macht die Queue.
