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

## Die vier Fälle (hier am Hetzner nachgerechnet, noch nicht am Live-Stand)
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
- Nicht hier geprüft: Prüfung im Browser, Vergleich mit dem Programm (laufen am Mac mit der Freigabe). Schon vorher rot: test_ibl_altfall, test_untersuchungen_ruecklauf.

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

## Einspielen (Stand 01.01.2027, 04:35)
- Live in der Übung ist noch 3.35.131. n3 ist NICHT live, das Lehrbuch ist unverändert.
- Freigabe 3.35.133 war rot: 1108 von 1109 Browser-Prüfungen grün. Der Schreibraum zeigte offene Hinweise nicht mehr gelb, weil sie seit n3 neben dem Befund stehen.
- Behoben in 3.35.135 (287fe8d): Hinweise wieder gelb mit „Rückfrage an Arzt“, der Befundtext bleibt sauber. Dazu der rote GitHub-Test aus 3.35.134. 3.35.135 enthält n3, Nervenkarte und Zusatzdiktat.
- Freigabe 3.35.135 läuft seit 04:24 am Mac, üblich sind rund zwei Stunden. Bei Grün baut der Hetzner das Release, danach spielt der Lauf nach 15 Minuten Ruhe selbst ein (Sicherung und Prüfsummen vorher und nachher). Bei Rot wird nichts eingespielt. GitHub-Tests zu 287fe8d liefen um 04:33 noch.
- Live-Beleg und Lehrbuch: Folgeauftrag kaiscribe-nerven-diagnose-n3-beleg ab 07:15. Die Aufträge zu Nervenkarte und Zusatzdiktat warten dahinter und nutzen dieselbe Freigabe.

## Abschluss
Die Änderungen am Nervenultraschall sind noch nicht in der Übung. Die Prüfung im Browser fand einen Fehler: Offene Hinweise wurden im Schreibraum nicht mehr gelb gezeigt.
Das ist behoben. Die neue Version wird seit 04:24 geprüft. Ist alles grün, wird sie heute früh eingespielt, sobald du 15 Minuten nichts eingibst.
RH5: vorher Seite und Streichwunsch im Befund, neu Überschrift rechts, Kennmuskulatur weg, kein TOS. RH7: vorher falsch eingeordnet, neu alles beim Karpalkanal.
RH8 und RH9: vorher Befunde gemischt, neu getrennt. Bei RH9 steht radialis statt ulnaris. Die Seite fehlt im Diktat, daher nur ein Hinweis.
Das ist bisher nur nachgerechnet, nicht in der Übung selbst geprüft. Diese Prüfung folgt ab 07:15, das Ergebnis kommt in diesen Chat.
