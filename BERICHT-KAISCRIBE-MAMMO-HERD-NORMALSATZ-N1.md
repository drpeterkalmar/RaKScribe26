# Brust: Normalsätze weichen einem diktierten Herd (v3.35.137, kaiscribe-mammo-herd-normalsatz-n1, 01.01.2027)

Besteller: Georg Riegler, 01.01.2027 09:29; Regel vom 28.12.2026 (Normalsatz nie gegen den Befund). Nur Übung, nur rg. **In der Übung seit 01.01.2027 13:06** (3.35.138), am Live-Stand belegt (Abschnitt „Beleg“). kp unverändert.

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
- Browser und volle Freigabe: nachgeholt, siehe „Einspielen“ und „Beleg“.
- Keine KI-Kosten.

## Gut zu wissen
- Ein Herd in der Mammographie nimmt auch einen alten Normalsatz der Sonographie heraus („Keine suspekte Läsion“) und umgekehrt. Steht sonst nichts in der Sonographie, fehlt ihr Absatz, bis er diktiert ist.
- Ein übernommener Vergleich („Befundkonstanz“) bleibt neben einem neuen Herd stehen, wenn er diktiert wurde (Regel nicht verändert).
- Selbst diktiertes „Unauffälliger Befund“ neben einem Herd bleibt: Das Diktat gilt.

## Einspielen (kaiscribe-mammo-herd-normalsatz-n1-einspielen, 01.01.2027 11:05)
Freigabe 3.35.138 (enthält 3.35.137 und die Nervenschall-Antworten) samt Paritätstest gestartet; bei Grün spielt sie selbst in die Übung ein. Vorher live: 3.35.136. Beleg am Live-Stand: Auftrag `kaiscribe-mammo-herd-normalsatz-n1-beleg`.

## Beleg am Live-Stand (kaiscribe-mammo-herd-normalsatz-n1-beleg, 01.01.2027)
- **Live seit 13:06** (Freigabe 12:42 grün, Paritätstest grün). Georgs Eingaben: 125 Prüfsummen, 0 abweichend. Release 3.35.138 gebaut.
- **RH19 (17.12.2026), Live-Fassung 3.35.138 gegen 3.35.136**, lesend gerechnet, nur Ja/Nein: Herd (Sonographie) und Herd rechts (Mammographie): beide Normalsätze weg, BI-RADS leer, Hinweis nur neben dem Befund, ACR bleibt, Herd im Ergebnis; der Sonographie-Satz steht vollständig im Befund. BI-RADS 4 diktiert: Wert steht, kein Hinweis.
- **Unverändert gegen vorher** (Text und Hinweise gleich): Zyste, unauffällig, ohne Diktat; bei kp alle sechs Proben.
- **Browser am Mac, echte Übung, RH19 als rg**, PC und Handy je 12 von 12 grün: Hinweis sichtbar und nicht im Befund, Merkmal antippen und zurücknehmen, BI-RADS 4 diktiert → Hinweis weg, Wert steht, nichts ragt seitlich hinaus. Diktat als Text eingegeben, nicht gesprochen. Schreibzugriffe waren gesperrt, nichts abgegeben, keine KI-Kosten.
- **Lehrbuch:** Eintrag „Brust: Normalsätze weichen einem diktierten Herd, BI-RADS bleibt leer“, aktiv mit Regel `mamma-herd-normalsatz`.
- **Ordi:** hier nichts geändert. Seit 3.35.141 (`kaiscribe-ordi-gleichstand-n1`) ist der Schalter auf main auch für die Ordi (rg) an; wirksam erst mit deren Tausch.

## Abschluss
Seit heute 13:06 ist es in der Übung, geprüft an RH19 auf PC und Handy.
Diktierst du einen Brustherd, fallen „keine Auffälligkeiten“ und „Unauffälliger Befund“ weg, und der Herd steht auch im Ergebnis.
BI-RADS bleibt leer, daneben steht „BI-RADS bitte diktieren“, bis du den Wert diktierst. ACR bleibt.
In der Übung ist nichts offen. In der Ordi gilt es erst nach dem nächsten Programmtausch.
