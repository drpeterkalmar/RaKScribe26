# Diktierte Diagnosen verschwinden auch bei kp nie (kaiscribe-kp-diagnose-bleibt-n1, Karte 955)

Stand 28.12.2026: gebaut und auf main, **noch nicht in der Übung**. Einspielen = Nachtrag an `kaiscribe-wortlaut-durchsicht-n1-einspielen`.

## Ursache
- Der Schalter `diagnose_bleibt` galt nur für rg. Bei kp (Kompakt) zählte „Magengeschwür.“ als Regionsansage: Der Satz fiel weg, im Ergebnis stand „Unauffälliger Befund.“.
- **Zusätzlich gefunden (rg und kp, schon vorher):** Stand am Ende des Befundteils eine „⚠ Prüfen“-Zeile, wurde der diktierte Satz an sie angehängt. Diese Zeilen gehen bei EOL nicht mit, der Satz fehlte dann im Befundteil (im Ergebnis stand er). Außerdem ersetzte ein diktierter Weichteilbefund einen schon vorhandenen Weichteil**befund** (nicht nur den Normalsatz), wenn dieser am Zeilenende stand.

## Änderung
- `nur_befund_regeln.json`: `diagnose_bleibt` = kp und rg. Georgs Reste, die am selben Schalter hingen (Mortise, seitliche Aufnahme, „Patella Typ …“, verneinter Ort), haben den eigenen Schalter `diagnose_bleibt_zusatz` = nur rg.
- Nicht für kp: Georgs Wortlaut und Textbausteine, Widerspruchssperre.
- `normalgeruest.py`: Diktat kommt immer vor die „⚠“-Zeilen; ein vorhandener Weichteilbefund bleibt stehen.
- Der Hinweis „Diktiert, steht aber nicht im Befund“ erscheint bei kp nur in der Fußleiste, nie im Befundtext; im Protokoll steht der Diktatwortlaut nicht.

## Prüfung
- 10 neue kp-Fälle `KP-DIAGNOSE-BLEIBT-…` (3 Fälle, 7 Gegenfälle). Alle 1347 Soll-Fälle grün, kein rg-Soll geändert.
- Geändertes Soll: `LB3-DIAGNOSE-BLEIBT-GEGEN-6` (prüfte bisher „bei kp aus“).
- 1061 rg-Fälle als kp gerechnet, alt gegen neu (nur für den Schalter, vor der ⚠-Korrektur): 28 anders, alle 28 vorher verlorene Diagnosen.
- `test_kompakt_ui` Punkt 7 hatte das Verschwinden als richtig festgeschrieben („Regelrechte Darstellung …“ trotz diktierter Schwellung); Erwartung berichtigt.
- `test_normalsatz_endgueltig` war seit 3.35.114 rot (zwei neue Anzeige-Funktionen nicht eingeordnet); eingeordnet, grün.
- Offline-Reihe: 168 Tests, rot nur `test_ibl_altfall` und `test_untersuchungen_ruecklauf`, beide schon ohne diese Änderung rot; nicht behoben.
- **Nicht gelaufen:** `test_uebung_paritaet`, Browser-Tests, VM-Gate (kommen mit der Freigabe beim Einspielen).

## Grenzen
- Der Hinweis in der Fußleiste ist nur mit einer Attrappe geprüft; in den 1061 Fällen löste er nie aus.
- Mammographie und DEXA laufen bei kp weiter im bisherigen Kompakt-Weg und sind nicht betroffen.

## Abschluss
Peter, wenn du nur eine Diagnose wie „Magengeschwür“ diktierst, bleibt sie künftig in der Kompaktansicht stehen. Bisher konnte dort „Unauffälliger Befund“ herauskommen.
Dabei habe ich einen zweiten Fehler gefunden und behoben: Dein Satz konnte an einer „Prüfen“-Zeile landen und beim Abschicken aus dem Befundteil fallen.
Fertig gebaut und am Server geprüft, aber noch nicht eingespielt. Zuerst kommt es in die Übung, das ist beauftragt.
In die Ordi kommt es mit dem Tausch ab 04.01.2027, 17:35, wenn es bis 03.01. in der Übung fehlerfrei läuft.
Georgs eigener Wortlaut und die Widerspruchssperre gelten für dich weiterhin nicht.
