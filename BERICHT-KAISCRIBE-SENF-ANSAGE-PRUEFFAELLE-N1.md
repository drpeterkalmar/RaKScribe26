# Vorschlag per Diktat kürzen, Standardbeschreibung per Ansage (kaiscribe-senf-ansage-prueffaelle-n1)

Stand 29.12.2026: gebaut und auf main, **noch nicht in der Übung** (Version 3.35.119). Einspielen = Folgeauftrag `kaiscribe-senf-ansage-prueffaelle-n1-einspielen`.
Gilt nur in der Übung für rg; kp und Ordi bleiben auf dem bisherigen Weg.

## Abgesichert
- 40 Soll-Fälle `SA-…` mit erfundenen Diktaten, 7 Regeln `sa-…` und `tests/offline/test_senf_ansage.py`. Sie laufen in der Prüfung vor jeder Version; ein roter Fall sperrt sie.
- Kürzen: „einarbeiten“ und „übernehmen“, entfernen/streichen/weglassen, ganzer Punkt, halber Satz, einzelnes Wort.
- „Standardbeschreibung übernehmen/verwenden/einsetzen“: mehrere Regionen, mit und ohne Grad, Seite und Höhe, auch zwei Diagnosen und nach einem Vorschlag.
- Gegenproben: nicht Genanntes bleibt; ohne bestätigten Satz keine erfundene Beschreibung, dafür ein Prüfhinweis; die Ansage steht nie im Befund.

## Was dabei auffiel und behoben ist
- Beim Streichen blieben Satzreste stehen (Beiwort oder Endung ohne Hauptwort). Jetzt bleibt der Satz ganz.
- „… weglassen“ und „lass … weg“ wirken wie „streiche …“.
- „Der/Die X ist …, <weiterer Befund>“: Beim Streichen von X fiel der weitere Befund ohne Hinweis weg. Jetzt bleibt er stehen; lässt er sich nicht sicher trennen, kommt ein Prüfhinweis.
- Feste Nachprüfung im Programm nach der KI: Gestrichenes kommt nicht zurück, Verlorenes wird repariert oder gemeldet, eine nicht gesagte Seite fällt weg.

## Prüfung
- Offline-Tests am Mac einzeln gelaufen, alle Soll-Fälle, Festschreibung, Regel-Register und Parität grün. Nach der letzten Korrektur (weiterer Befund im selben Satz) sind die Soll-Fälle und die Befund-Tests wiederholt, die übrigen und die Parität nicht.
- Am Mac rot, schon in früheren Aufträgen vermerkt: live_anzeige_aus, maske_ablauf, sm_waechter_absturz. `sm_nummer_nachtrag` war unter Last einmal rot, einzeln wiederholt grün.
- Nicht gelaufen: Browser und echte Antworten des Modells (nachgestellt). Der volle Browser-Lauf gehört zur Freigabe.

## Beleg in der Übung (30.12.2026, 3.35.124)
- Freigabe 3.35.124 grün (Soll-Fälle 1583/1583 samt SA-…), Release Latest, eingespielt 29.12. 23:22.
- Standardbeschreibung per Ansage an erfundenen Diktaten (Knie, LWS, ISG, Fersensporn, unbekannte Diagnose): Ansage nie im Befund, ohne bestätigten Satz Prüfhinweis; kp unverändert. Anlassfälle RH3/RH11 nur gelesen und nachgerechnet.
- Streichen per Diktat ist über die Soll-Fälle der Freigabe belegt.
- Die Regeln sa-… stehen nur im Regel-Register, nicht im Lehrbuch (dort kein Eintrag zum Umstellen).
- Nebenbefund, schon in 3.35.118 so, als Karte angelegt: Zwerchfell-Normalsatz (Thorax) und „solide“ (Mamma-Sono) fallen in bestimmten Fällen weg.

## Abschluss
Beides ist jetzt in der Übung: Du kannst einen Vorschlag per Diktat kürzen und „Standardbeschreibung übernehmen“ sagen.
Die Ansage steht nie im Befund; fehlt dein bestätigter Satz, wird nichts erfunden und du siehst einen Hinweis.
Offen: Manchmal fällt ein Normalsatz zu viel weg (Zwerchfell beim Thorax, „solide“ beim Brust-Ultraschall); das ist vorgemerkt.
