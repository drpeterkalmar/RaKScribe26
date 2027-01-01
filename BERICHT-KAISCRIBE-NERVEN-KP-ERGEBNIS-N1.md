# Nervenschall bei kp: Diagnose im Ergebnis, Satz im richtigen Absatz (v3.35.140, kaiscribe-nerven-kp-ergebnis-n1, 01.01.2027)

Auftrag: Georg Riegler, 01.01.2027 09:29, Kanban #1008. Gilt nur in der Übung für kp. rg, Ordi-Fassung, `templates.json` und Ordi-Tausch am 04.01.2027 unverändert.

## Abschluss
Seit 01.01., 16:43 Uhr, steht die Nervendiagnose bei Peter auch in „Nur Befund“ der Übung im Ergebnis; in seiner Kompakt-Ansicht war es schon richtig.
Am laufenden Stand geprüft: alle 15 Probefälle stimmen, bei dir ändert sich dadurch nichts.
In der Ordi ist Peter noch betroffen: Beim Nachrechnen alter Nervenbefunde fehlten 124 Ergebnissätze in 117 von 441 Befunden.

## Ursache
1. Nervenkarte und Nervendiagnose hingen an der Textquelle (`befund_texte.QUELLE`). Die gibt es in der Übung nur für rg, bei kp ist sie leer.
2. Mit „Ergebnis:“ angesagte Sätze kamen nur mit derselben Textquelle sicher ins Ergebnis.
3. Der Satz „N. ulnaris … unauffällig“ galt bei kp als krankhafter Befund und wurde hinten angehängt.

## Was gilt
- Schalter `nerven_karte.uebung: ["kp"]` in `nur_befund_regeln.json`. Maßgeblich ist, wer angemeldet ist, nicht wem der Fall gehört. Rückweg: Liste leeren.
- kp bekommt die Zuordnung und die Diagnose im Ergebnis. Nicht übertragen: Wortlautliste, neue Normwerte (Ulnaris, Tibialis), Widerspruchssperre, Vorlage N. saphenus, „ca. 7 bis 8 cm“, Wegfall des Thenarast-Satzes, Umschreiben von Diagnosen.
- „Unauffällig“ und „allgemein gebucht ohne genannten Nerv“ bleiben Zeichen für Zeichen wie bisher.
- Zwei verschiedene Schweregrade: der erste gilt, mit Hinweis. Ohne diktierte Seite oder Grad steht keiner da.

## Messung (Alt gegen Neu, 890 Nervenbefunde)
| | vorher | jetzt |
|---|---|---|
| kp: Satz im richtigen Absatz | 1307 von 3312 (39,5 %) | 2969 (89,6 %; rg 2973) |
| rg, Ordi kp, Ordi rg: geänderte Ausgaben | – | 0 |
| kp: diktierter Ergebnissatz fehlt im Ergebnis, vor → nach Ursache 2 | 68 | 49 (rg ebenso 49) |

**Ordi, nur gelesen:** ja, der Fehler tritt auch dort auf. Bei kp fehlt in 124 von 441 Befunden mit diktiertem Ergebnis mindestens ein Ergebnissatz im Ergebnis; 1311 von 3312 Sätzen (39,6 %) stehen im richtigen Absatz. Gerechnet mit dem Ordi-Weg dieses Standes, nicht am Befund-PC beobachtet.

## Prüfung
- Neu: `test_nerven_kp` (alle 12 Nervenvorlagen mit Diagnose und Gegenprobe unauffällig, Schalter, nichts geraten, nichts verloren) und 15 Soll-Fälle `NKP-…`.
- Alle Soll-Fälle (über 1.700) ohne Abweichung, Festschreibung, Widerspruchssperre und `test_nur_befund_exe` grün. Alle Offline-Tests gelaufen (vor dem Zusammenführen mit den neuen Normwerten, danach Soll-Fälle und Nerven-Tests erneut); rot bleiben `test_ibl_altfall` und `test_untersuchungen_ruecklauf`, beide schon vorher.
- Mitbehoben: `test_testkosten` war an jedem Monatsersten rot, weil die Testbuchungen auf „heute“ fielen.
- Nicht gelaufen (kein Browser am Hetzner): Browser-Lauf und volle Freigabe, beides im Folgeauftrag.

## Grenzen
- Bei 49 Befunden fehlt ein diktierter Ergebnissatz weiter, bei kp und rg gleich, zumeist weil Seite oder „unauffällig“ widersprüchlich diktiert ist.
- In 2 Befunden steht ein Nebenbefund (Muskelschwund, Normvariante) bei rg im Ergebnis, bei kp nur im Befund. Im nachgerechneten Fall ist das Ergebnis dann leer, mit dem Hinweis „Ergebnis nicht diktiert – bitte prüfen“.
- **Ansicht:** kp öffnet in der Übung derzeit die Kompakt-Ansicht (#1009), die über das Sprachmodell rechnet, nicht über „Nur Befund“. Dort mit echtem Claude geprüft, sechs erfundene Diktate (Medianus zweimal, Ulnaris, Tibialis, Peroneus, einmal unauffällig): Diagnose 5 von 5 im Ergebnis und im passenden Absatz, unauffällig bleibt unauffällig. Diese Ansicht war also nicht betroffen und ist nicht geändert. Die Korrektur wirkt, sobald kp „Nur Befund“ bekommt.
- In der Ordi rechnet Peters Kompakt-Ansicht dagegen über dieselbe Kette wie „Nur Befund“ (seit 18.12.2026). Daher die Ordi-Zahl oben. Behebung dort gehört in `kaiscribe-ordi-gleichstand-kp-n1`.

## Einspielen und Beleg (kaiscribe-nerven-kp-ergebnis-n1-einspielen, 01.01.2027)
- Keine eigene Freigabe: 3.35.141 (42abd55, enthält 3.35.140) war durch `kaiscribe-nerven-normwerte-n1-einspielen` schon seit 16:43 in der Übung. Freigabe, Sicherung der Eingaben und Rückweg stehen im Bericht `BERICHT-KAISCRIBE-NERVEN-NORMWERTE-N1.md`. CI „Tests“ zu 42abd55 grün; der Windows-Oberflächentest der EXE ist rot (bekannter Fehler im Testskript, betrifft die Übung nicht).
- Live-Fassung auf der VM (nur lesen): 15 von 15 Soll-Fällen `NKP-…` als kp ohne Textquelle zeichengleich. Dieselben Diktate als rg: 3.35.141 gleich 3.35.138 (Stand davor), 15 von 15, mit Serverliste, leerer und ohne Liste. Diese Diktate enthalten keine Maße, die neuen Normwerte greifen darin nicht.
- Browser am Mac, echte Übung, angemeldet als kp, Kompakt-Ansicht, KI als Attrappe, Schreibzugriffe gesperrt: ein Medianus-Fall, Diagnose im Ergebnis. Belegt ist damit nur, dass die Oberfläche die Diagnose nicht verliert, nicht, was das echte Modell schreibt (dafür die Probe mit echtem Claude unter „Grenzen“).
