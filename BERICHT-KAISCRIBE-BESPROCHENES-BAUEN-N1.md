# Bericht kaiscribe-besprochenes-bauen-n1 (17.12.2026)

## Erledigt
- Schritt 1 Bestandsaufnahme: `docs/**/besprochenes_bauen_n1/BESTANDSAUFNAHME.md`. Fast alles Besprochene war schon gebaut
  (Leiste links, Vorschlag per Sprache, Unverändert zur Voruntersuchung, Schreibraum-Umschalter, Nervensono, Nachbefund, Diagnose→Beschreibung n2).
- Befund-Vorschau (Druckansicht) vor EOL, Georgs „Ja“ 17.12.: **v3.35.48 auf main**. Briefkopf wie Befund-PDF, Unterschrift,
  QR rechts darunter, mehrseitig „---bitte wenden---“, Mammo Erst-/Zweitbefunder. Nur Ansicht, speichert/sendet nichts.
  EXE: ⋯ → Vorschau oder „Vorschau“ sagen; Übung gleich (druckansicht.ts ≡ druckansicht.py). Schalter `vorschau`: rg an, kp aus.
  Soll-Fälle VS-* (1 Seite, mehrseitig, Mammo, mehrere Untersuchungen) + VS-NB-BEFUND-UNVERAENDERT, Browser-Probe grün.

## Tests
134 Schritte aus test.yml am Mac (Python 3.14, Node, tsc, eslint): grün bis auf die 8 bekannten Umgebungsfehler, die auf main
genauso rot sind (deploy_guard, ibl_altfall, ibl_nur_auffaellig, live_anzeige_aus, maske_ablauf, sm_waechter_absturz, testkosten,
untersuchungen_ruecklauf). Nach dem Rebase (3.35.46/47 anderer Jobs): Vorschau-, Soll-Fall-, Nur-Befund-, Versions-Gates + tsc/eslint grün.

## Offen → Folgeauftrag kaiscribe-besprochenes-bauen-n2
Mammo/Mamma-Sono im Nur-Befund-Gerüst; Tagesliste „unverändert“-Wortlaute auch aus der Ordi. Kommt nur in die Ordi, wenn grün.

## Abschluss
Die Befund-Vorschau ist fertig und geprüft (Version 3.35.48).
Im Befundfenster „Vorschau“ sagen oder ⋯ → Vorschau: der Befund erscheint mit Briefkopf, Unterschrift und QR-Code wie auf dem Ausdruck.
Bei mehreren Seiten steht unten auf Seite 1 „---bitte wenden---“. Die Vorschau speichert und sendet nichts; Schließen → zurück, EOL wie immer.
Eingeschaltet für rg, für kp noch aus. Sie ist morgen früh im Übungs-/Tausch-Paket.
Fast alles andere Besprochene war schon gebaut und läuft.
Noch offen: Mammo/Mamma-Sono im neuen Gerüst und die Abendliste der Wortlaute aus der Ordi – das ist als nächster Auftrag eingereiht.
