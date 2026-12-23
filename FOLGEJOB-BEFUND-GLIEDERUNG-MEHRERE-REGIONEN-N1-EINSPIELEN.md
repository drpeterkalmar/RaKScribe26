# Vorschlag klar gegliedert, oberer Strich weg – Einspielen + Abnahme (Teil 2 von befund-gliederung-mehrere-regionen-n1)

Zuerst lesen: BERICHT-BEFUND-GLIEDERUNG-MEHRERE-REGIONEN-N1.md (main). Ursprünglicher Auftrag:
`/home/hermes/cj/briefs/befund-gliederung-mehrere-regionen-n1--befund-gliederung-mehrere-regionen-n1.md`. Bau NICHT wiederholen.
Fenster: 20:15–06:20 (Fr ab 13:30, Sa/So/Feiertag frei). Tagsüber nichts an Büro-PC, Befund-PCs, Automaten-VM. Peter hat Bau und Einspielen beauftragt.

1. **Zuerst die Brücken-Kontrolle** (Automaten-VM, DB-Dienst): nur die Funktion `_rahmen_rtf` aus ris-mods main (Commit 95fafe24) in die dort laufende
   `casdb.py` übernehmen. Live-Stand vorher vergleichen (SHA); weicht er sonst ab, nur diese Funktion ändern. Sicherung `*.vor-gliederung`,
   Ablauf wie `ordi-hermes/senf_rahmen_ohne_wort_n1/README.md`. Danach einmal `senf_marke_tage` nur lesend: nichts Fremdes darf treffen.
   Klappt das nicht: KaiScribe NICHT tauschen (sonst könnte die Warnung vor dem Vidieren ausfallen).
2. KaiScribe: neue Version aus main (VERSION +1), Bau, voller Freigabelauf. Rot: selbst beheben, nicht abschwächen. `test_ibl_altfall` und
   `test_ibl_nur_auffaellig` waren am Hetzner schon mit 3.35.79 rot – prüfen, ob der Freigabelauf sie braucht. `senf_aufbau` ist als
   hidden-import eingetragen; in der EXE prüfen, dass es drin ist (sonst fällt der Aufbau still auf den alten zurück).
3. Tausch auf X: wie bei 3.35.79 (tools/buero/vm_tausch*.py), Sicherung der alten EXE, Übung mitziehen. Alter Wächter stellt sich erst nach
   Ab-/Anmelden um.
4. Abnahme an Testpatient 451898 im echten SpeechMagic-Fenster mit der EXE von X:, für kp UND rg:
   (a) RH-64-Nachbau (Daten in tests/offline/test_senf_gliederung.py): Text gleich Soll, kein oberer Strich, nach 60 s nichts doppelt;
   (b) Diktat steht schon da → bleibt unverändert, eine Leerzeile, dann Vorschlag;
   (c) neue Fassung/spätes FROG → Sätze im richtigen Block. Hier läuft erstmals die echte Einfügung MITTEN im Text (`einfuegen_vor` mit `index`);
       Zeilenzählung und Cursor genau ansehen;
   (d) Übernehmen → nur der untere Strich weg, danach nichts nachgelegt; (e) Schließen mit Strich → Warnung; (f) anderer Patient → nichts eingefügt;
   (g) eine einzelne Untersuchung → wie bisher, nur ohne oberen Strich.
   Wird nur die Gliederung nicht grün: oberen Strich allein einspielen (`gilt()` in senf_aufbau.py auf False) und das melden (Auftrag Peter).
5. Erster echter Fall mit mehreren Untersuchungen danach: Log lesen (Einfügen ok, kein Rückfall auf den alten Aufbau, nichts doppelt).
6. Bericht ergänzen (inkl. `## Abschluss`), Rückweg notieren. Skill-Referenz `sm-senf-waechter.md` (am Mac) auf den neuen Aufbau nachziehen.
Keine Patientendaten in Bericht/Log/Commit/Chat. Keine eigenen Telegram-Meldungen.

Abschluss (höchstens 5 kurze Zeilen, keine Dateinamen, für Peter): Live ja/nein, oberer Strich weg ja/nein, RH 64 im neuen Aufbau (Text), was offen ist.
