# Nervenschall bei kp: Diagnose im Ergebnis, Satz im richtigen Absatz (v3.35.140, kaiscribe-nerven-kp-ergebnis-n1, 01.01.2027)

Auftrag: Georg Riegler, 01.01.2027 09:29, Kanban #1008. Gilt nur in der Übung für kp. rg, Ordi-Fassung, `templates.json` und Ordi-Tausch am 04.01.2027 unverändert.

## Abschluss
Gebaut und geprüft, in der Übung ist es noch nicht; das Einspielen ist eingereiht.
Peters heutige Kompakt-Ansicht in der Übung war in fünf Probediktaten schon richtig. Falsch rechnete bei Peter „Nur Befund“: Dort steht die Nervendiagnose jetzt im Ergebnis, und 90 statt 39 von 100 Sätzen stehen im richtigen Absatz.
Bei Georg ändert sich nichts, Peter behält seine Vorlagentexte.
Die Ordi ist bei Peter betroffen: Dort fehlt in 124 von 441 nachgerechneten Befunden mit diktiertem Ergebnis ein Ergebnissatz. Dort wurde nichts geändert.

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
