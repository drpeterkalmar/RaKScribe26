# kaiscribe-tausch-531-kontrolle – erster echter Senf mit KaiScribe 3.33.12 (ab Mi 02.12.2026, nach 10:00)

Vorgeschichte: `BERICHT-KAISCRIBE-TAUSCH-531-JETZT.md`. 3.33.12 ist seit 01.12. 17:43 live (sha 7c37b972…6292), Wächter 3.33.12 startet an
jedem PC beim Anmelden. Bis zum Tausch-Ende kam kein neuer Senf, die Abnahme am 451898 ging tagsüber nicht (kein CasMed am Büro-PC).

> MELDUNGSRUHE: nichts selbst an Telegram; Peter-Aufgaben nur per kanban peter mit Grund.

1. Nur lesen (Ordi-Hermes, RL X:\KaiScribe\Programm\rakscribe.log, gemeinsame Datei aller PCs, ohne PC-Spalte): alle `[SM]`-Zeilen seit
   01.12. 17:43. Zählen: Wächter-Starts 3.33.12, „eingefügt“, „Kontrolle nach 3/10/30 s – steht drin“, „Versuch n/10“, „beim n. Einfügen“,
   „Zwischenablage belegt von …“, „Feld schreibgeschützt“, „aufgegeben“, „bearbeitet“, „neu geladen“. Nur Nummern/Zähler, kein Text.
   Grün: ≥ 1 Senf „eingefügt“ + „steht drin“ und weniger „aufgegeben“ als am 01.12. (5 von 69).
2. #541: Kam an den Befund-PCs nach der Anmeldung heute früh das KaiScribe-Fenster (starter.log / `[INIT] KaiScribe 3.33.12`)?
3. Optional, nur ordifrei ab 20:10 (cas_anmelden -Test): Abnahme 2.g/2.h aus `FOLGEJOB-KAISCRIBE-SENF-JE-UNTERSUCHUNG-N1-EINSPIELEN.md`
   am 451898. Fertiger Auftrag: `~/cj/work/kaiscribe-tausch-531-jetzt/a1_auftrag.txt` (Senf-Datei im neuen Format + Soll-Bild).
4. Rot (Senf nicht drin / falsches Format / Fehlerzeilen): Fix-Job, Rückweg `kaiscribe_x_tauschen.ps1 -Schritt zurueck` (→ 3.31.0) nur bei
   echtem Schaden. Kanban #471/#541 fortschreiben.
