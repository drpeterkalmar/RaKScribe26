# Unsichere und klare Diagnosen im Ergebnis (kaiscribe-unsichere-diagnosen-n1)

Stand 29.12.2026: gebaut und seit 29.12. **in der Übung** (Version 3.35.118, Release „Latest“).
Gilt nur in der Übung für rg; kp und Ordi rechnen gleich wie vorher (458 Vergleichsläufe alt/neu ohne Übungstexte, kein Unterschied).

## Gebaut
- `source_code/diagnose_form.py`: Tabelle der Diagnosen mit Gruppe, Synonymen, Geschlecht und Mehrzahl (A „Bild wie bei“, B „Suspekt auf das Vorliegen“, C „Kompatibel mit“, D direkt) und die Schlussregel dazu. Kein KI-Schritt. Läuft nach der Widerspruchssperre.
- `befund_texte.py`: „Bild wie bei <Diagnose>“ diktiert → im Befund steht die bestätigte Beschreibung.
- `wortlaut_texte.py`: Ändert Georg eine Zeile der Wortlautliste nach dem 28.12.2026 17:08, geht sie der Tabelle vor.
- 9 Regeln `ud-…`, 93 Soll-Fälle `UD-…`, `tests/offline/test_diagnose_form.py`; 13 ältere Soll-Fälle nur in ihrer Übungsfassung und `WD-OPT-HERNIE` angepasst.
- Zeitgrenze des Browser-Laufs in der Freigabe von 12000 auf 18000 s (letzter Lauf knapp 2,5 h, dazu 14 neue Browser-Fälle).

## Festgelegte Lesarten
- „wie bei“ gilt auch für Diagnosen in keiner Gruppe („Bild wie bei Rhizarthrose.“). Infiltrat bleibt „V.a. Infiltrat“, auch nach „wie bei“, weil es ausdrücklich unverändert bleiben soll.
- Bei „<Beschreibung> wie bei …“ kommen eine eindeutig diktierte Seite (paarige Gelenke und Organe) und eine Wirbelhöhe mit ins Ergebnis, Maß und Lappen nicht.
- Ein eigener Befund in der Beschreibung (z. B. Kardiomegalie, Pleuraerguss) bleibt ein eigener Ergebnispunkt.
- Beschreibung und Diagnose in zwei Sätzen: Nur vor „Bild wie bei …“ fällt der Beschreibungssatz aus dem Ergebnis. Vor einer Diagnose ohne „wie bei“ bleiben beide Punkte, sonst könnte ein zweiter Befund verloren gehen.
- Chondrokalzinose, Bronchitis und Peribronchitis hatten bestätigte Ergebnissätze ohne „Bild wie bei“. Georgs Liste von 14:44 ist jünger und gilt. „Bronchitiszeichen“ bleibt, wenn so diktiert oder nur beschrieben.
- Zwei Diagnosen mit einer Seite am Ende: Die Seite wird nicht übertragen, dafür steht ein Prüfhinweis neben dem Befund.
- Nach „Verdacht auf“, „DD“ usw. bleiben auch die weiteren Glieder der Aufzählung wie diktiert.
- Was sich nicht sicher beugen lässt, bleibt wie diktiert, mit Prüfhinweis.
- Pneumonie ohne Erreger, Metastasen ohne Ort und Arthritis ohne Zusatz stehen in keiner Gruppe: wie diktiert.

## Prüfung
- Soll-Fälle ohne bestätigte Texte (EXE-Kette) und mit bestätigten Texten grün; Festschreibung und Regel-Register grün; Parität grün.
- Browser: 38 von 38 (alle neuen und geänderten Browser-Fälle plus Stichprobe). Der volle Browser-Lauf gehört zur Freigabe.
- Am Mac rot und schon bei den vorigen Aufträgen als rot vermerkt: ibl_altfall, live_anzeige_aus, maske_ablauf, sm_waechter_absturz, untersuchungen_ruecklauf.
- Nicht geprüft: echte Antworten des Modells. Mögliche Antworten sind nachgestellt (Beschreibung ohne Diagnose, nur Diagnose, ergänztes „Bild wie bei“/„Verdacht auf“).

## Einspielen und Beleg (29.12.2026, `kaiscribe-unsichere-diagnosen-n1-einspielen`)
- Freigabe 3.35.118 grün. Erster Browser-Lauf 1049 von 1050: eine kp-Gegenprobe lief im Test als rg. Test korrigiert (kp-Fälle werden mit kp-Regeln gerechnet), die 56 kp-Fälle neu gelaufen (56 grün), die übrigen 994 Ergebnisse aus dem ersten Lauf übernommen (Programmcode unverändert). Alle anderen Prüfungen samt Server-Gate neu gelaufen.
- Server-Gate: 1076 von 1076 Fällen gleich, Soll-Fälle 1482 von 1482.
- Wortlautliste: nur die zwei Zeilen Inguinalhernie und Chondrokalzinose geändert (Stand davor gesichert). Abgaben, Schreibplatz, Übungstag 20260927 und Ablage prüfsummengleich.
- Laufende Übung als rg, erfundene Diktate, nichts gespeichert, kein KI-Aufruf: alle Gruppen, „wie bei“, V. a., DD, bekannt, Zustand nach, Verneinung, Ein-/Mehrzahl, zwei Diagnosen, Nachdiktat, Infiltrat wie festgelegt. Anlassfall 20261223 RH14 nachgerechnet: „Bild wie bei Mykoplasmenpneumonie.“, Beschreibung nur im Befund.
- kp auf dem Server in allen 93 Fällen gleich wie mit 3.35.117. Sechs Vergleiche mit Georgs echter Liste weichen vom erfundenen Soll nur in Beschreibungstexten ab.
- Lehrbuch: Eintrag aktiv, 9 Regeln `ud-…`. Ordi und kp nicht angefasst.

## Abschluss
Deine Form für Diagnosen im Ergebnis ist jetzt in der Übung.
Beispiele: „Bild wie bei Sarkoidose.“ · „Suspekt auf das Vorliegen eines Nierentumors rechts.“ · „Kompatibel mit Lebermetastasen.“ · „Inguinalhernie rechts.“
Sagst du „wie bei“, steht immer „Bild wie bei“, und die Beschreibung bleibt nur im Befund; dein Fall mit der Mykoplasmenpneumonie ergibt das jetzt so.
V. a., DD, bekannt, Zustand nach und Verneinung bleiben, wie du sie diktierst; Infiltrat bleibt „V.a. Infiltrat“.
Offen: Nennst du die Diagnose erst im nächsten Satz ohne „wie bei“, bleiben Beschreibung und Diagnose im Ergebnis. Wenn du das anders willst, sag es.
