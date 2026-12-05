# ordifrei-0508-kaiscribe-699 – SM-Diktate ohne erkannte Diktatnummer trotzdem mit Senf (Kanban #699)

Sa 05.12.2026, ordifreies Fenster. Live auf X: ist jetzt **KaiScribe 3.33.19**. Abnahme am Testpatienten 451898 grün.
Der Beleg mit echtem Verkehr folgt am Mi 09.12. in `sm-waechter-haenger-n1-kontrolle2` (dort als Nachtrag eingetragen).

## Ursache (RL, nur gelesen, maskiert)
- Am 04.12. gab es **23× „Diktatnummer unklar“, alle von rg** (bei 114 erkannten rg-Diktaten). Davon 6 zwischen 07:30 und 09:40.
  Die Fenster blieben 11, 19, 36, 39, 57 und 63 s offen.
- **Muster in allen 23 Fällen:** Die „unklar“-Zeile kommt in derselben oder der nächsten Sekunde nach „Diktat geschlossen“ des
  vorigen Diktats. Das heißt, der Arzt geht direkt aus dem Diktat ins nächste. Öffnet er nach ein paar Sekunden Pause (3–12 s),
  wird die Nummer jedes Mal erkannt.
- Die Diktatnummer steht nur in der Befehlszeile des kurzen CASSpeechMagic-Startprozesses. Der lebt am Büro-PC 103–216 ms
  (Probe 05.12.), das Fenster kommt 0,4–0,7 s nach seinem Start.
- **Die Startwache (alle 50 ms) lief bisher im selben Thread wie der Takt.** Solange ein Diktat offen ist, arbeitet der Takt:
  Fenstertitel und Text liest er per SendMessageTimeout (bis 0,5 + 1 s je Fenster, wenn SpeechMagic gerade speichert oder
  umschaltet), dazu Sprachpegel, Senf- und IB-Lab-Ablage auf X: und den Merker beim Schließen.
  In dieser Zeit steht die Startwache. Ein Startprozess von 0,1–0,2 s fällt dann leicht ganz in so eine Lücke.
- Die Brücke ist kein Weg zur Nummer. An RAKCLIENT04 gab es am 04.12. keinen einzigen Brücken-Aufruf. SpeechMagic („Online
  Spracherkennung“) läuft dort nicht über die Brücke, und die Brücke leitet nur an SpeechExec4 weiter.
- Die Befehlszeile des residenten CASSpeechMagic ist auch kein Weg. Sie trägt die Nummer seines **ersten** Diktats (belegt am
  21.11. und am 05.12.: „-n 1“ beim Diktat 004–007).
- Der Fenstertitel nennt nur den Patientennamen, keine Nummer. Danach zuordnen wäre geraten, deshalb gibt es das nicht.

## Probe am Büro-PC (Testpatient, Grundlinie 3.33.17)
Werkzeug `tools/buero/sm_startprobe.py`, nur lesend, Takt 10 ms. Arbeitsdateien unter `~/cj/work/ordifrei-0508-kaiscribe-699/` (p1/p2).
- P1: Öffnen bei offenem Diktat geht in SpeechMagic gar nicht. Es kommt der Dialog „Diktieren läuft noch, vor neuem Diktat beenden“.
  Der live gesehene Fall ist also „schließen, dann sofort das nächste“.
- P2: „Fertig stellen“ öffnet kein nächstes Diktat von selbst. Zweimal „Abbruch“ und danach innerhalb von +3/+5 ms das nächste
  Diktat: Mit 3.33.17 wurde jedes Mal erkannt.
- Damit war **der Fehlfall am Büro-PC nicht nachstellbar**. Der Büro-PC ist schnell, und das Testdiktat hatte keine Aufnahme zum
  Speichern. Live betroffen war RAKCLIENT04 mit echten Diktaten.

## Änderung (KaiScribe 3.33.18 → 3.33.19), `source_code/sm_einfuegen.py`
1. **Eigene Startwache** (`Thread._wache`, `STARTWACHE_EIGEN_S = 0,025`): Ein eigener Thread läuft unabhängig vom Takt und
   holt die Prozessliste. Nur neue PIDs werden geöffnet. Der Zugriff auf die Startliste ist gesperrt (`_starts_sperre`).
2. **Befehlszeile nachlesen:** Ist die Befehlszeile eines Prozesses, der höchstens 3 s alt ist, noch nicht lesbar (kein -d/-n),
   wird sie erneut gelesen (`START_NACHLESEN_S`).
3. **Nummer nachträglich bestimmen** (`_nachtragen`, `NACHTRAG_S = 8`): Ein Fenster ohne Nummer gilt noch nicht sofort als
   „unklar“. Bis 8 s nach seinem Erscheinen sucht der Wächter weiter nach seinem Startprozess. Der muss **vor** dem Fenster
   entstanden sein (Spielraum 0,1 s), das Kürzel muss passen, und er darf noch keinem Fenster gehören.
   Findet er ihn, schreibt er „<Nr>: SpeechMagic-Diktat (<kz>) erkannt – …, Nummer nachträglich bestimmt (Startprozess n s nach
   dem Fenster erfasst)“ und fügt normal ein. Merker, Pause und Kontrolle bleiben wie bisher, es wird nie doppelt eingefügt.
4. **Nie ins falsche Diktat:**
   - Ein Startprozess, der nach dem Fenster entsteht (z. B. beim Zwischenfenster beim Schließen), zählt nicht.
   - Die Befehlszeile eines Fensters, das beim Start des Wächters schon offen war, wird nie weitergegeben.
   - Ein Titelwechsel zählt jetzt auch bei Fenstern ohne Sitzung als neues Diktat. Bisher blieb ein einmal ignoriertes Fenster
     für immer ignoriert, auch wenn SpeechMagic darin schon das nächste Diktat zeigte.
5. **„Diktatnummer unklar – nichts eingefügt (<Diagnose>)“:** Diese Zeile kommt erst nach der Nachfrist oder beim Schließen.
   Die Diagnose nennt:
   - den letzten Startprozess des Kürzels (wie lange vor dem Fenster, schon vergeben?) oder „kein Startprozess (<kz>) in den 2 min davor erfasst“
   - Startprozesse ohne lesbare Befehlszeile
   - „Takt bis n s“, wenn der Takt beim Erscheinen des Fensters stand

   Der Anfang der Zeile ist gleich geblieben, die bisherigen Zählungen passen also weiter.
   Ein verbleibender Fall lässt sich so am Log erklären: kein Startprozess erfasst, schon vergeben oder Takt stand.

## Tests
- Neu: `tests/offline/test_sm_nummer_nachtrag.py` (24 Prüfungen, in `.github/workflows/test.yml`). Geprüft wird:
  - Wechsel bei offenem Diktat, Befehlszeile erst leer und dann nachgelesen, Startprozess erst nach dem Fenster erfasst.
  - Ohne Startprozess genau eine „unklar“-Zeile mit Diagnose.
  - Zwischenfenster, fremdes Kürzel, vergebener Prozess, residenter Prozess eines beim Start offenen Fensters, Titelwechsel in der Nachfrist.
  - Der Thread läuft weiter, während der Takt steht, und paralleler Zugriff ist sicher.
- Alle SM-, Senf-, Autostart- und Versions-Gates sind grün (15 Gates, `~/cj/work/ordifrei-0508-kaiscribe-699/tests.sh`).
- CI auf a28f86b: Tests grün, Build Windows EXE grün, **Windows UI-Test (EXE) grün**.
- Release **3.33.19**: KaiScribe.exe = rakscribe26.exe, 56 917 886 B, SHA256 `000dc0f05708378e0037f73ededa1613b787100bbef869ecb9e0395c6e2d83f2`.
  3.33.18 (ohne Diagnose, SHA 1ba71cfa…) war nie live.

## Einspielen + Abnahme (Sa 05.12., Ordi-Hermes, Büro-PC)
- Ruhe vor dem Tausch: 36 min. **Tausch 08:28 ok** (Skript 2.1): `KS_TAUSCH=ok … neu=000dc0f05708 … alt=01a5fb88efda sicherung=KaiScribe.exe.vor3.33.19-20261205-082758.alt`.
- **Rückweg: 3.33.17** (nicht 3.33.16 wie im Brief – 3.33.17 kam am 04.12. um 20:47 durch `ibl-altfall-format-n1-einspielen-abend`).
  Rückweg-Datei `X:\KaiScribe\Programm\KaiScribe.exe.vor3.33.19-20261205-082758.alt`, SHA 01a5fb88efda…, 56 898 487 B.
  Ausführen mit `kaiscribe_x_tauschen.ps1 -Schritt zurueck`.
- Büro-Wächter: um 08:30:00 kam `Wächter-Prozess 3.33.19 gestartet (CASWS14/cas, pid 52400, Nachfolger …)`.
  CASWS10 (kp) und RAKCLIENT04 (rg) holen sich 3.33.19 beim nächsten Wächter-Start bzw. stellen sich selbst um.
- Abnahme am 451898 mit Test-Senf je Diktat (Buchstabe A–F):

| Fall | was | Ergebnis |
|---|---|---|
| R1 rg | aus der Ruhe | A eingefügt, steht drin |
| R2 rg | „Fertig stellen“, nächstes nach +3 ms (Live-Fall) | nur C (nicht B) |
| R3 rg | „Abbruch“, nächstes nach +9 ms | nur D |
| K1 kp | aus der Ruhe | E |
| K2 kp | „Fertig stellen“, nächstes sofort | nur F |

  0× „unklar“, 0× „nachträglich“ (alle Nummern gleich erkannt), 0 Startwache-/Takt-Fehler, 0 Traceback.
  Alle Einträge storniert, nichts vidiert, Test-Senf-Dateien gelöscht.
- **Offen:** Der Nachtrags-Weg selbst ist nur offline geprüft, weil der Fehlfall am Büro-PC nicht auftrat.
  Den echten Beleg liefert die Mittwochs-Kontrolle.
- Liegen geblieben: Die Dateien `20261205004/009/012.srd/.wav` im Diktat-Ordner (von „Fertig stellen“ ohne Aufnahme an stornierten
  Testeinträgen) und die 6 Merker-Dateien der Testeinträge (X:\KaiScribe\Daten\speechmagic). Beides ist harmlos.

## Beleg mit echtem Verkehr
Nachtrag an `sm-waechter-haenger-n1-kontrolle2` (Mi 09.12.). Gezählt werden je Kürzel und PC:
- „erkannt“
- „Nummer nachträglich bestimmt“
- „Diktatnummer unklar“ samt Diagnose und Fensterdauer
- Fehl-Einfügungen (dann sofort Rückweg bzw. tagsüber Notschalter `speechmagic_einfuegen_aus.txt`)
- Startwache-/Takt-Fehler

Ziel: höchstens 2× unklar je Kürzel und Tag und 0 Fehl-Einfügungen, dann ist #699 erledigt.
Vergleichswert 04.12.: rg 23× unklar bei 114 erkannt. Kanban #699 steht auf „wartet“ (Notiz eingetragen).

## Abschluss
Die Diktate ohne erkannte Nummer (am 04.12. bei Georg 23 Stück, also ohne Senf) sind repariert.
Ursache: Beim direkten Wechsel ins nächste Diktat hat KaiScribe den kurzen Start von SpeechMagic verpasst.
Neu in KaiScribe 3.33.19: Der Start wird jetzt eigens überwacht. Fehlt die Nummer trotzdem, sucht KaiScribe noch 8 s lang nach ihr.
Ist sie dann nicht sicher, wird wie bisher nichts eingefügt, nie in ein falsches Diktat.
Seit heute 08:28 ist 3.33.19 eingespielt. Am Testpatienten passte der Senf 5 von 5 Mal, als Georg und als Peter, auch beim schnellen Wechsel.
Der Rückweg auf 3.33.17 liegt bereit.
Den Beleg im echten Betrieb prüft die Kontrolle am Mittwoch, 09.12.
