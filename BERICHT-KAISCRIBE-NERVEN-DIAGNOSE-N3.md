# Nervensonographie: Befund an seine Stelle, Anweisungen ausführen statt schreiben (v3.35.132, kaiscribe-nerven-diagnose-n3, 31.12.2026)

Auftrag: Georg Riegler, 31.12.2026, vier Übungsfälle (RH5, RH7, RH8, RH9 vom 27.09.). Gilt nur in der Übung. Der Ordi-Tausch am 04.01.2027 und dessen Version sind nicht berührt; ohne Übung rechnet das Programm wie vorher (Vergleich alt/neu gleich).

## Was jetzt gilt
| Regel | Umsetzung |
|---|---|
| Angaben im Diktat (alle Untersuchungen) | Sätze, die nur Seite oder Region nennen, stehen nie im Befund. Die Seite kommt in Überschrift und Ergebnis. Widerspricht sie der Buchung, gilt die bestehende Regel zwei von drei. |
| Anweisungen (alle Untersuchungen) | „… bitte streichen“ und „Ins Ergebnis kommt …“ werden ausgeführt, nicht geschrieben. |
| Schlusskontrolle | Klingt ein Satz nach Anweisung, ist aber nicht eindeutig, bleibt er stehen und daneben erscheint ein Prüfhinweis. Es verschwindet kein Befund. |
| Stelle am Nerv (alle Nervenvorlagen) | Jeder Befund steht im Absatz seiner Stelle, Muskelbefunde im Muskel-Absatz, Diagnosen nur im Ergebnis. Die Normalsätze der anderen Stellen bleiben. |
| Sulcus nervi | „ulnaris“ wird nur ergänzt, wenn der N. ulnaris untersucht wird und kein Nervenname folgt. Web und Programm gleich. |
| Stelle passt nicht zum Nerv | Das Wort bleibt wie diktiert, der Prüfhinweis steht neben dem Befund. |
| Thoracic-Outlet-Syndrom | Wird nie abgeleitet, steht nur im Ergebnis, wenn diktiert. |
| Kinnmuskulatur | Heißt nur in der Nervensonographie Kennmuskulatur. |
| Allgemein gebuchter Nervenultraschall | Kein leerer zweiter Abschnitt hinter dem diktierten Nerv. |

Regeln `nc-…` (9), Soll-Fälle `NC-…` (23, davon 9 Gegenproben, alle erfunden).

## Die vier Fälle (am Live-Stand belegt, siehe unten)
| Fall | Vorher | Jetzt |
|---|---|---|
| RH5 Plexus | Angabe zur Seite und Streichanweisung im Befund, Überschrift ohne Seite | Beides ausgeführt, Überschrift und Ergebnis rechts, Kennmuskulatur weg, Band beim supraclaviculären Absatz, kein TOS |
| RH7 Medianus nach OP | Karpalkanal-Befund falsch eingeordnet | Steht im Absatz Karpalkanal, übriger Text unberührt, drei Ergebnispunkte, kein Karpaltunnelsyndrom |
| RH8 Radialis | Befunde gemischt | Oberarm und Muskeln getrennt, zwei Ergebnispunkte. Die genannte Sulcus-Stelle passt nicht zum Nerv: Wort bleibt, Hinweis daneben |
| RH9 Radialis | „ulnaris“ eingesetzt, Befunde gemischt | Sulcus nervi radialis, richtig eingeordnet, zwei Ergebnispunkte |

RH8 und RH9: Es ist keine Seite diktiert. Sie wird nicht geraten, der Hinweis steht neben dem Befund.

## Geprüft
- Soll-Fälle: 1652, rot 0. Fälle mit Georgs bestätigten Texten: 16 Texte geändert, einzeln gelesen (Befund an richtiger Stelle, Seite im Ergebnis, Prüfhinweis neben statt im Befund), danach neu als Soll gespeichert.
- Schutzprobe Anweisungen: 2143 Diktatsätze und über 18800 fertige Sätze, kein Befundsatz verloren.
- Dauerprüfung Stelle am Nerv: je Nervenvorlage und Stelle mindestens ein erfundenes Diktat (`test_nerven_ort`), beide Prüfungen laufen auch bei GitHub.
- Widerspruchssperre voll grün.
- kp und rg ergeben bei den vier Fällen dasselbe.
- Prüfung im Browser und Vergleich mit dem Programm: grün mit der Freigabe 3.35.135 am Mac (01.01.2027, 05:58). Schon vorher rot: test_ibl_altfall, test_untersuchungen_ruecklauf.

## Durchsicht der automatischen Hörfehler-Regeln
Gesucht: Regeln, die Nerv, Ort, Seite oder Grad einsetzen, die niemand diktiert hat.
- „Sulcus nervi“ → „… ulnaris“: behoben.
- „Pirates“ → „BI-RADS 2“: setzt eine Zahl ein. Wirkt nur als Tipp an die KI, nicht automatisch. Unverändert, sollte „BI-RADS“ ohne Zahl heißen.
- „Füßchenspaltveränderungen“ → „Symphysenspaltveränderungen 3“ (persönliche Liste rg): Zahl zu viel, ebenfalls nur Tipp. Unverändert.
- „rechtszeitig“ → „rechtsseitig“ (persönliche Liste rg): reine Klangberichtigung, die Seite ist gesprochen. In Ordnung.
- „Nervus Lunaris“ → „Nervus ulnaris“, Rho, Lichtman, Garden, Le Fort: nur Schreibweise, die Zahl kommt aus dem Diktat. In Ordnung.

## Für kaiscribe-zusatzdiktat-n1
- Einziger Weg für Sätze an KaiScribe ist `source_code/steuersatz.py`; dort erweitern, keinen zweiten bauen. Unsichere Sätze bleiben stehen, der Hinweis kommt über die Hinweisliste.
- Die Einordnung am Nerv macht `source_code/nerven_ort.py` mit der Karte `nerven_karte.py`. Die Tabelle darin wird aus `tools/nerven/karte_quelle.py` erzeugt, nicht von Hand ändern.
- Beides läuft nur in der Übung. Spätere Abgleiche dürfen eingeordnete Nervenabschnitte nicht mehr ändern.
- `test_steuersatz` prüft alle Diktate und fertigen Texte gegen neue Muster: zu weite Muster fallen dort sofort auf.
- Offen und dort zu bauen: Nachdiktat am Cursor (zweite Fassung), Neudiktat, die fünf Befehle, Handbuch, Einordnung außerhalb der Nervensonographie.

## Grenzen
Bei unbekannten Stellen oder anderen Strukturen (z. B. eine Sehne neben dem Nerv) steht der Satz am Ende des Befunds mit Prüfhinweis.

## Einspielen und Beleg (01.01.2027)
- Die erste Freigabe (3.35.133) war rot, weil der Schreibraum offene Hinweise nicht mehr gelb zeigte. Behoben in 3.35.135 (287fe8d), Freigabe 05:58 grün.
- 3.35.135 ist seit etwa 06:15 in der Übung live (Abschluss des Einspielens 06:17, rc=0). Sicherung vorher, Prüfsummen nachher: 123 Dateien, 0 Abweichungen.
- Live-Beleg ab 07:20 auf der VM mit den echten Übungsdiktaten (nur gelesen, Übungstag und Abgaben unverändert):

| Prüfung | Ergebnis |
|---|---|
| RH5 | Überschrift und Ergebnis rechts, keine Angabe oder Anweisung im Text, keine Kennmuskulatur, Band supraclaviculär, kein TOS |
| RH7 | Einengung, Motilität und Status post im Absatz Karpalkanal, drei Ergebnispunkte, kein Karpaltunnelsyndrom. Geändert sind nur die Absätze Karpalkanal und Muskeln, die drei anderen sind gleich dem Normalbefund |
| RH8 | Verdickung im Oberarm, Muskeln getrennt, zwei Punkte, Hinweise zu Stelle und Seite neben dem Befund |
| RH9 | Sulcus nervi radialis, kein ulnaris, zwei Punkte, Hinweis zur Seite |
| RH1 bis RH4 | wortgleich mit 3.35.131, im Ergebnis keine Faszikelstruktur und keine Motilität |
| Soll-Fälle NC | 23 von 23 |
| kp ohne Übungsarzt | 8 von 8 gleich 3.35.131 |
| kp mit Übungsarzt rg | 8 von 8 gleich rg |
| Allgemein gebucht | ein Abschnitt, kein leerer zweiter |

- Zu RH7 gibt es eine zweite Aufnahme, die nur das Wort „bei“ enthält. Daraus entsteht jetzt kein Befund mehr, vorher stand „Bei. Bei.“ im Text.
- Das „Nein“ bei RH1 und RH2 (Ergebnis ohne Struktur) im Prüfskript ist ein Messfehler: Es las bei zwei Nerven über beide Abschnitte. Je Ergebnis einzeln geprüft: sauber.
- Lehrbuch: die drei Einträge zu Anweisungen, Stelle am Nerv und Faszikelstruktur stehen auf aktiv.
- Nervenkarte und Zusatzdiktat sind in derselben Version live, ihren Beleg machen die eigenen Aufträge.

## Abschluss
Die Änderungen am Nervenultraschall laufen seit heute etwa 06:15 in der Übung und sind dort mit deinen Diktaten geprüft. Jeder Befund steht jetzt bei seiner Stelle am Nerv, Anweisungen werden ausgeführt statt geschrieben.
RH5: vorher standen Seitenangabe und Streichwunsch im Befund, jetzt sind Überschrift und Ergebnis rechts, die Kennmuskulatur ist weg, kein TOS.
RH7: vorher war der OP-Befund bei den Muskeln, jetzt steht er beim Karpalkanal, mit drei Ergebnispunkten.
RH8: vorher gemischt, jetzt sind Oberarm und Muskeln getrennt, mit zwei Ergebnispunkten. Die diktierte Sulcus-Stelle passt nicht zum Radialis, das Wort bleibt und daneben steht ein Hinweis.
RH9: vorher „ulnaris“ und gemischt, jetzt Sulcus nervi radialis und zwei Ergebnispunkte.
Offen: Bei RH8 und RH9 ist keine Seite diktiert. Sie wird nicht geraten, bitte bei Bedarf nachdiktieren. In der Ordi wurde nichts eingespielt.
