# Brust: Normalsätze weichen einem diktierten Herd (v3.35.137, kaiscribe-mammo-herd-normalsatz-n1, 01.01.2027)

Besteller: Georg Riegler, 01.01.2027 09:29; Regel vom 28.12.2026 (Normalsatz nie gegen den Befund). Nur Übung, nur rg. **Gebaut, noch nicht eingespielt** (Folgeauftrag `kaiscribe-mammo-herd-normalsatz-n1-einspielen`). kp und Ordi unverändert.

## Ursache
Bei vorhandenem unauffälligem Vorbefund (BI-RADS 1/2) wurden dessen Normalsätze, Ergebnis und BI-RADS-Wert übernommen und blieben neben dem neu diktierten Herd stehen.

## Neu (Schalter `mammo_herd`, Übung rg, Ordi leer)
- **Auslöser** sind dieselben Auffälligkeiten wie beim Auswahlmenü (`birads_auswahl.py`). Kein Auslöser: einfache Zyste, Narbe, Hämatom, Verneintes, Vorgeschichte, Familie.
- Nicht diktierte **Normalsätze** derselben Seite weichen in Befund und Ergebnis, auch mit altem Tippfehler („Unaufällig“). Bleibt ein wahrer Teil, wird nur gekürzt („Keine suspekten Herdbefunde oder Verkalkungen“ → „Keine suspekten Verkalkungen“). Getrennt stehende Sätze zur anderen Seite bleiben. Ist keine Seite diktiert, weichen nur allgemeine und beidseitige Aussagen.
- Der Herd steht im **Ergebnis**, mit Seite, soweit diktiert.
- **BI-RADS:** Ein übernommener Wert wird geleert, neben dem Befund steht „BI-RADS bitte diktieren“ (im Schreibraum als offen). Die rote Zeile dazu im Befund entfällt. Diktierter oder gewählter Wert und ACR bleiben. Nie ein Wert als Vorschlag.
- **Diktiertes** bleibt wörtlich, von Hand Geschriebenes auch.
- Regeln zu Befundkonstanz und BI-RADS-Vordruck sind nicht verändert.

## Geprüft
- **Pflichtfall 17.12.2026 RH19**, echte Fallangaben, lesend am Übungsserver gerechnet (Live 3.35.135 gegen neu, nur Ja/Nein ausgegeben): beide Normalsätze weg, BI-RADS leer mit Hinweis, ACR bleibt, Herd in Befund und Ergebnis, Diktat vollständig. BI-RADS 4 diktiert bleibt. Zyste und Öffnen ohne Diktat zeichengleich mit der Live-Fassung.
- Neue Regel `mamma-herd-normalsatz`, sieben Soll-Fälle `MH-…` mit erfundenen Texten (Vorbefund, Fall von kp, nur rechts, BI-RADS diktiert, Zyste, unverändert, Ordi) und `test_mammo_herd_normalsatz.py` (in der CI).
- Fünf alte Soll-Fälle mit Vermerk angepasst: `BA-GRUNDSATZ`, `BA-RH19-HERDLAESION`, `BA-HOERFEHLER-HERDEL`, `MO-FREMDER-FALL-SONO`, `MK-HERD-DAZU`; dazu drei Erwartungen in `test_mammo_befundkonstanz.py`.
- Grün: alle Soll-Fälle (EXE-Kette), Soll mit bestätigten Texten, EXE ≡ Übung ≡ Soll, Widerspruchssperre voll (6 von 6 Teilen), ganzes Diktat Ordi, Übungsdienst, Festschreibung, Regel-Register und die übrigen Offline-Tests der CI.
- CI „Tests“ zu 3.35.137 vollständig grün, darin auch Übungs-Parität und Qualitäts-Gate (am Hetzner an der Zeitgrenze abgebrochen).
- **Nicht gelaufen:** Browser und volle Freigabe, beides im Folgeauftrag.
- Keine KI-Kosten.

## Gut zu wissen
- Ein Herd in der Mammographie nimmt auch einen alten Normalsatz der Sonographie heraus („Keine suspekte Läsion“) und umgekehrt. Steht sonst nichts in der Sonographie, fehlt ihr Absatz, bis er diktiert ist.
- Ein übernommener Vergleich („Befundkonstanz“) bleibt neben einem neuen Herd stehen, wenn er diktiert wurde (Regel nicht verändert).
- Selbst diktiertes „Unauffälliger Befund“ neben einem Herd bleibt: Das Diktat gilt.

## Abschluss
Gebaut, aber noch nicht in der Übung: Das Einspielen läuft als eigener Auftrag.
Bei einem diktierten Herd in der Brust fallen Sätze wie „Beidseits keine Auffälligkeiten“ und „Unauffälliger Befund“ weg, der Herd steht im Ergebnis.
BI-RADS bleibt leer, daneben steht „BI-RADS bitte diktieren“. Dein diktierter Wert, ACR und alles Diktierte bleiben. An RH19 vom 17.12. nachgerechnet: stimmt.
Offen: die Prüfung im Browser. Ein Herd in der Mammographie nimmt auch den alten Normalsatz der Sonographie heraus, die Sonographie bitte dann diktieren.
