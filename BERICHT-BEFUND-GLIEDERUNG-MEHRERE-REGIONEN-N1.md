# Bericht befund-gliederung-mehrere-regionen-n1 (Teil 1: Bau und Prüfung, Hetzner, Mi 23.12.2026)

**Stand: fertig gebaut und auf main, noch NICHT eingespielt.** Das Einspiel-Fenster (20:15–06:20) war bei Fertigstellung zu.
Einspielen und Abnahme: `befund-gliederung-mehrere-regionen-n1-einspielen`, ab 23.12. 20:15.

## Was gebaut ist
- Neuer Aufbau (`source_code/senf_aufbau.py`) für SpeechMagic und Vorschlags-Feld, kp und rg gleich: ⚠-Zeilen oben, dann je Untersuchung
  Titel, Befund, Ergebnis; genau eine Leerzeile dazwischen, keine im Block.
- IB Lab (alle Module) steht wörtlich in Befund und Ergebnis seiner Untersuchung. Rho steht einmal im Ergebnis der LWS/BWS, ohne Prozentwerte.
- Ergebnis nummeriert, ein Punkt je Diagnose, rein mechanisch ohne Modell. Verdacht, Verneinung und gemeinsamer Grad/Seite werden nicht
  zerlegt, damit nichts schärfer wird. Eine Diagnose, die nur im Befund steht, kommt wörtlich als Punkt dazu.
- Oberer Strich weg, in jedem Fall. Der Anfang des Vorschlags wird nur an nachweislich selbst eingefügten Zeilen erkannt. Diktat darüber
  wird nie angefasst. Alte Texte mit oberem Strich werden weiter erkannt.
- Nachzügler (neue Fassung, spätes IB Lab) kommen als eigene Zeilen in ihren Block; Vorhandenes wird nie umgeschrieben.
- Fehler im neuen Aufbau → automatisch der alte Aufbau (ohne oberen Strich).
- **ris-mods, Brücke:** Die Warnung „Rahmen steht noch im Brief“ erkannte in der Schreibweise `\emdash` nur den oberen Strich. Ohne ihn
  wäre sie dort still ausgefallen. Behoben (main 95fafe24), muss **vor** KaiScribe auf die Automaten-VM. `opus_senf` unverändert.

## Prüfung
- RH 64: Fenster wörtlich gleich dem Soll, für kp und rg. Einzige Abweichung vom Soll im Auftrag: die ⚠-Zeilen stehen im vollen Wortlaut da
  (Regel 6 geht vor).
- Alle 379 Ablagen seit 17.12. alt gegen neu: 95 mit mehreren Untersuchungen, 284 einzelne.
  - ⚠-Zeilen verloren: 0. Befundsätze verloren: 0. Neu doppelt: 0.
  - Weg sind nur gewollte Teile: Rho-Prozentzeile (jetzt ein Satz im Ergebnis), „ohne Voraufnahme“, Überschrift „IB Lab / Rho“.
  - 284 von 284 Einzelfällen gleich bis auf den oberen Strich.
- Offline-Tests: alle `test_senf_*`, `test_sm_*`, `test_kompakt*`, Regel-Register grün. Rot, aber schon vor dieser Änderung genauso rot
  (gegen v3.35.79 nachgeprüft): `test_ibl_altfall`, `test_ibl_nur_auffaellig` (PANDA).
- Bestehende Tests wurden dort angepasst, wo sie den oberen Strich oder den alten Aufbau erwarteten.
- **Nicht geprüft:** echtes SpeechMagic-Fenster, fertige EXE, volle Freigabe-Prüfung (geht nur mit Büro-PC/VM am Abend).

## Entscheidungen
- Fasst die VM mehrere Röntgen-Untersuchungen in EINEN Text zusammen, wird dieser nicht zerlegt (die Zuordnung wäre geraten). Ergebnis
  nummeriert und IB Lab eingemischt wird trotzdem. Gemeinsamer Text für Mammographie + Sonographie bleibt unverändert.
- IB Lab bei sonst unauffälliger Untersuchung: „Sonst unauffällig.“ hinter den IB-Lab-Sätzen.
- IB Lab ohne passende Untersuchung (z. B. HIPPO ohne Hüfte/Becken) bleibt eigene Zeile am Ende, ebenso Hersteller-Hinweise.
- Steht schon Diktat im Feld, kommt eine Leerzeile, dann der Vorschlag.
- Der Fersensporn wird nach dem Soll von RH 64 eigener Ergebnispunkt.

## Rückweg
KaiScribe: vorige EXE (3.35.79) auf X: zurücktauschen. Brücke: gesicherte `casdb.py` zurück (die neue Suche schadet auch mit alter EXE nicht).

## Nachprüfung Do 24.12.2026
Auf dem neuesten Stand (main 0cd7c7d, inkl. kanban-kleinbau-n1) sind acht Testdateien zu Senf/SpeechMagic erneut gelaufen: alle grün.
Der Einspiel-Auftrag ist noch nicht gelaufen; er steht in der Warteschlange, wartete auf das Ende dieses Laufs und ist seit 23.12. 20:15 freigegeben.

## Abschluss
Der neue Aufbau ist fertig gebaut, aber noch nicht live. Das Einspielen ist eingereiht und kommt als Nächstes, sobald der Büro-PC frei ist.
Oberer Strich: im neuen Stand überall weg, der untere bleibt.
RH 64: im Test wie gewünscht, mit Block je Untersuchung und nummeriertem Ergebnis. FROG steht beim Fuß, Rho einmal bei der LWS.
Alle 379 Vorschläge seit 17.12. verglichen: kein Befundsatz und keine ⚠-Zeile verloren.
Offen: Einspielen und Prüfung im echten SpeechMagic-Fenster am Testpatienten.
