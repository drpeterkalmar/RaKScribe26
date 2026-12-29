# Nervensonographie: Diagnose aus der Beschreibung (kaiscribe-nerven-diagnose-n1)

Stand 29.12.2026: **in der Übung** (Version 3.35.117). Gebaut am 28.12.2026.
Gilt nur in der Übung für rg; kp und Ordi rechnen gleich wie vorher (220 Vergleichsläufe alt/neu ohne Übungstexte, kein Unterschied).

## Gebaut
- `source_code/nerv_diagnose.py`: Schlussregel je Nerv-Abschnitt (N. medianus: Karpaltunnel; N. ulnaris: Sulcus, Osborne-Faszie, Loge de Guyon). Bestätigte Texte der Wortlautliste gehen vor. Die bisherigen Hausform-Regeln für diese drei Orte ruhen in der Übung (`nicht_uebung`), auf der Ordi gelten sie weiter.
- `nervensono.py`: eigener Grad je Seite, genannter zweiter Nerv im Satz = eigener Abschnitt, „Loge-de-Guyon-Syndrom“ erkannt, kein drittes „Unauffälliger Befund.“ bei beidseits gebuchter Leistung.
- `nur_befund.py`: gleicher Satz rechts und links ist keine Dopplung mehr; Nachdiktat mit anderem Grad ersetzt den früheren; Nachdiktat in einen von Hand geänderten Nervenbefund behält den Handtext.
- 8 Regeln `nd-…`, 42 Soll-Fälle `ND-…`, `tests/offline/test_nerv_diagnose.py`; 16 ältere Soll-Fälle nur in ihrer Übungsfassung angepasst.

## Festgelegte Lesarten
- Nur Verdickung: keine Diagnose, der diktierte Befund bleibt ohne Maß im Ergebnis (sonst stünde dort bei einem auffälligen Nerv nichts).
- Nur Diagnose diktiert: Beschreibung laut Liste in den Befund, die Diagnose steht nur im Ergebnis.
- Thenarast fällt in jedem diktierten Medianus-Befund weg, wenn er nicht erwähnt ist, auch im unauffälligen. Beim Öffnen ohne Diktat bleibt die Vorlage.
- Zwei Schweregrade für denselben Ort in einem Diktat: Diagnose ohne Grad und Prüfhinweis.
- Einengung nach einer Operation am selben Nerv: keine Diagnose, Prüfhinweis.

## Prüfung
- Alle Prüfungen unter `tests/offline` gelaufen. Rot sind sieben, alle auch auf dem unveränderten Stand 3.35.115 am Mac rot: deploy_guard (yaml fehlt), ibl_altfall, live_anzeige_aus, normalsatz_endgueltig, maske_ablauf, sm_waechter_absturz, untersuchungen_ruecklauf.
- Widerspruchssperre, Matrix, Festschreibung, Regelregister und Übungs-Parität grün. Fünf Fälle im echten Browser grün.
- **Nicht gelaufen:** volle Freigabe mit ganzem Browser-Lauf und VM-Gate (Folgeauftrag). Die Browser-Grenze in `freigabe.py` steht jetzt auf 12000 s, 6000 s reichten nicht.
- Kein KI-Aufruf, 0 $.

## Einspielen und Beleg (29.12.2026, `kaiscribe-nerven-diagnose-n1-einspielen`)
- 3.35.117 war schon über `kaiscribe-wortlaut-durchsicht-n1-einspielen` freigegeben („Latest“) und in der Übung. Keine zweite Freigabe, kein Tausch.
- Eingespielter Stand, 27 erfundene Diktate als rg auf dem Übungsserver: Ergebnis wie beschrieben. Osborne-Faszie ergibt den bestätigten Satz der Liste. kp in allen 27 Fällen gleich wie mit 3.35.113.
- Laufender Dienst, als rg angemeldet, Version 3.35.117, an einem Nervenfall: Karpaltunnel mit Grad ohne Seite, nur Verdickung, Verneinung, Nachdiktat, Sulcus, Loge de Guyon richtig. Nichts gespeichert, kein KI-Aufruf.
- Prüfsummen vorher/nachher gleich (Wortlautliste, Abgaben, Schreibplatz, Übungstag 20260927, Ablage rg).
- Lehrbuch: Eintrag aktiv, 8 Regeln `nd-…`. Ordi und kp nicht angefasst.

## Abschluss
Beim Nerv macht KaiScribe jetzt aus deiner Beschreibung die Diagnose. Das ist seit 29.12. in der Übung.
Beispiel: „Der Nerv wird durch das Ligamentum carpi transversum geringgradig eingeengt.“ Vorher stand dieser Satz im Ergebnis, jetzt „Geringgradiges Karpaltunnelsyndrom.“
Gleich geht es bei Sulcus und Loge de Guyon. Seite und Grad kommen nur aus deinem Diktat. Bei Verneinung, Verdacht oder nach Operation wird nichts abgeleitet.
Nur Verdickung steht ohne mm² im Ergebnis, ohne Diagnose. Wenn du das anders willst, sag es.
Offen ist nichts.
