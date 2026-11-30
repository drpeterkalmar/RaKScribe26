# Bericht kaiscribe-senf-titel-n1: Untersuchung als kleiner Titel vor dem Senf (KaiScribe 3.33.6)

Mo 30.11.2026, Hetzner. Auftrag Peter (RaK Senf): „vor dem Befund-Senf steht die Art der Untersuchung als kleiner Titel“.
Arbeitsdateien: `~/cj/work/kaiscribe-senf-titel-n1/` (version.sh, tests.sh, mit_fake_tk.py = tkinter-Attrappe für die
EXE-Ablauftests, weil der Hetzner kein tkinter hat).

## Eingebaut (main `9c0cd46`, Version `1a4f6a8` = 3.33.6)
- **Eine** Gliederung für beide Wege: `senf_anzeige.gliederung()`. Sie wird genutzt von `sm_einfuegen.senf_zeilen()` (SpeechMagic)
  und von `senf_anzeige.anzeige()` (Senf-Feld im KaiScribe-Fenster).
  - Vor den Senf-Zeilen jeder Untersuchung steht genau EINE Titelzeile, z. B. SpeechMagic `[SENF] LWS und Knie:`, im Feld `LWS und Knie:`.
  - Unauffällig: `[SENF] LWS: unauffällig` bzw. im Feld `LWS: unauffällig`. Nicht beurteilbar ist gleich aufgebaut, mit eigenem Wort je Untersuchung.
    Ist die Untersuchung unbekannt, bleibt es wie bisher: `[SENF] unauffällig` bzw. `Senf: unauffällig`.
  - Woher die Untersuchung kommt: aus dem Kopf jeder Senf-Zeile (`RH 31 · lws,knie2 · …`). Hat die VM den Kopf gekürzt (`…`), wird die volle
    `untersuchung` aus dem passenden Eintrag genommen. Abgleich-Zeilen ohne eigenen Kopf kommen zur Untersuchung mit derselben RH-Nummer,
    sonst zur Untersuchung davor.
- Lesbare Namen kommen aus `cas_vorlagen.kuerzel_name()`. Es gibt keine zweite Tabelle. Reihenfolge:
  1. CAS-Leistung im Auftrag → `label()` wie im Band, z. B. „Mammographie bds. und Mamma (Sono)“.
  2. Sonst eine eindeutige Region über `regionen()` und `REGION_NAMEN` (die Map aus `_region_name`, nur herausgezogen, Verhalten gleich).
     Beispiele: lws → LWS, knie2/kniel → Knie. Die Seite wird nie geraten.
  3. Sonst das Kürzel roh (hü2, mams, uso, phlebo2, becken).
  Liste: „A und B“ bzw. „A, B und C“, nie leer.
- Das Feld bekommt die CAS-Leistungen beim Anzeigen (`Verfolgung(..., leistungen=lambda: a.leistungen)`), weil sie erst Sekunden nach dem Auftrag kommen.
- „Übernehmen“ entfernt weiter nur die Marken. Der Titel bleibt als Zwischenüberschrift im Text. `neue_zeilen()` erkennt ihn danach wieder,
  auch ohne Merker (anderer PC). Kommt der Abgleich später (Datei-Feld v steigt), werden nur neue Zeilen nachgefügt: nie ein Titel doppelt,
  nie ein Titel allein.
- Unverändert: Wortlaut, Kürzen auf 1200 Zeichen, höchstens 6 Senf-Zeilen (der Titel kommt dazu), IB-Lab-Filter, Reihenfolge.
  Scheitert die Gliederung an unerwarteten Daten, kommt der Senf wie vor 3.33.6 (ohne Titel).

## Tests
- Neu: `tests/offline/test_senf_titel.py` (in test.yml). Geprüft werden eine und zwei Untersuchungen, unauffällig und nicht beurteilbar,
  ein unbekanntes Kürzel, ein gekürzter Kopf, die RH-Zuordnung, der IB-Lab-Filter, die 6-Zeilen-Grenze, Übernehmen mit Wiedererkennen
  und der Rückfall ohne Titel.
- `test_sm_einfuegen.py`: neuer Wächter-Ablauf. Zwei Untersuchungen einfügen → Übernehmen → Wiederöffnen, einmal mit Merker und einmal
  ohne (anderer PC), dazu Abgleich v5 → keine Doppelung.
- Bestehende Erwartungen angepasst: `test_sm_einfuegen`, `test_senf_anzeige` und `test_uebung`.
  Der Übungs-Spiegel auf der VM ist ein eigener Nachbau und bleibt ohne Titel. Verglichen wird dort der Senf-Inhalt.
- Alle 76 Python-Gates aus test.yml sind am Hetzner grün; die Tk-Tests liefen mit Attrappe. GitHub: Tests 46408085679 grün, Pages 46408808722 grün.
  Die Node-Tests sind unberührt.

## Ausrollen
- **Nicht eingespielt.** Den Tausch #531 (3.33.5, Fenster ab 30.11. 17:30) habe ich nicht angefasst. Es gibt noch kein Release 3.33.6
  (der Build läuft nur per Tag oder von Hand). Folgejob: `FOLGEJOB-KAISCRIBE-SENF-TITEL-N1-EINSPIELEN.md`
  (nach #531 bzw. gebündelt mit dem nächsten Release, nur in ordifreier Zeit, Abnahme am 451898).

## Offen
- Im SpeechMagic-Weg gibt es keine CAS-Leistungen. Dort steht der Titel als Region oder roh, z. B. „[SENF] LWS und hü2:“, „[SENF] mams und uso:“.
  Lesbar wie „Mammographie …“ ist er nur im KaiScribe-Feld mit Brücken-Auftrag. Vorschlag in Kanban **#638** (tun): die VM schreibt den
  CAS-Kurztext mit in die Ablage, der Katalog ist privat in ris-mods.
- Ein Blick am echten Büro-PC (SpeechMagic-Fenster und Senf-Feld) ist nur offline nachgebaut; das ist Teil der Abnahme im Folgejob.

## Abschluss
Vor dem Senf steht jetzt je Untersuchung eine kleine Titelzeile. Das gilt in SpeechMagic und im Senf-Feld von KaiScribe.
Beispiel: „[SENF] LWS und Knie:“, danach der Senf wie bisher. Bei unauffällig: „[SENF] LWS: unauffällig“.
„Übernehmen“ nimmt nur die Marken weg, der Titel bleibt als Zwischenüberschrift. Beim erneuten Öffnen wird nichts doppelt eingefügt.
Im Senf-Feld ist der Name lesbar, z. B. „Mammographie bds. und Mamma (Sono)“. In SpeechMagic steht bei unbekannten Kürzeln vorerst das
Kürzel selbst, z. B. „mams und uso“. Eine Karte für bessere Namen liegt bereit.
Version 3.33.6, alle Tests grün. Noch nicht live: wird nach dem laufenden Tausch auf 3.33.5 in ordifreier Zeit eingespielt.
