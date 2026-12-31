# Nachdiktat und Anweisungen im Diktat, alle Untersuchungen (v3.35.134, kaiscribe-zusatzdiktat-n1, 01.01.2027)

Übung, rg und kp. Ordi unverändert (Schalter `saetze_einordnen` und `cursor_nachsatz` dort leer).

## Was gebaut ist
- **Einordnen**: Jeder Satz des Diktats ist Befund, Angabe, Korrektur, Ergänzung, Neudiktat, Anweisung oder abgebrochener Wortrest. Nur der Befund steht im Text. Was nicht ausgeführt werden kann, steht mit seinem Inhalt unter „Nicht im Befund“ und lässt sich mit einem Klick doch übernehmen.
- **Befehle**: Korrigiere, Streiche, Ergänze, Titel, Rückgängig. Geändert wird nur die gemeinte Stelle. Ist sie nicht eindeutig, bleibt der Befund, wie er ist, und die Anweisung steht daneben. Grad, Seite und Zahl werden nie geraten.
- **Nachdiktat am Cursor**: Der Satz kommt an die Schreibstelle, ein widersprochener Normalsatz geht weg, das Ergebnis wird ergänzt.
- **Handbuch**: höchstens zwei Seiten, Menüpunkt „Handbuch“ in KaiScribe.

Regeln: `zd-einordnen`, `zd-befehle`, `zd-neudiktat`, `zd-ergebnis-empfehlung`, `zd-doch`, `zd-cursor`. Soll-Fälle: 16 `ZD-…` (12 rg, 4 kp), alle mit erfundenen Diktaten.

## Zahlen (offline, Hetzner)
| Prüfung | Ergebnis |
|---|---|
| Erfundene Diktate richtig eingeordnet | 64 von 64 (Befund 16, Angabe 6, Korrektur 18, Ergänzung 6, Neudiktat 4, Anweisung 12, Wortrest 2) |
| Anweisungen im Befund | 0 |
| Verlorene Befundsätze | 0; Schutzprobe mit 2.146 Diktatsätzen und 18.861 fertigen Sätzen: 0 |
| Echte Übungsdiktate, 62 Fassungen für rg und kp (124 Läufe) | 12 anders: nur Befehle oder Wortreste entfernt bzw. neben den Befund gestellt |
| Tempo je Befund (Mittel / Median) | vorher 0,090 / 0,069 s, nachher 0,086 / 0,071 s |
| Soll-Fälle gesamt | 1.671, keiner rot |

Die 64 Diktate sind selbst erfunden und dienten auch dem Bau; die Trefferquote bei neuen echten Diktaten kann niedriger sein.

Pflichtfälle nach dem Zusammenführen mit 3.35.133 gerechnet: RH4, RH5, RH7 (auch mit Nachdiktat am Cursor und abgebrochenem Wort) richtig. RH21: Zwei Korrekturen ohne eindeutige Stelle stehen mit ihrem Inhalt neben dem Befund.

## Ordi
- Derselbe Fehler besteht dort: Im Nur-Befund-Weg meldet die EXE die Schreibstelle nicht, ein Nachdiktat wird nach dem Inhalt einsortiert. In der Kompakt-Ansicht von kp kommt es wörtlich an die Schreibstelle.
- Vor einer Übernahme fehlt die Anzeige „Nicht im Befund“. Ohne sie würden Anweisungen still verschwinden; deshalb ist das Einordnen dort aus. Das gilt auch für die Einordnung aus 3.35.132, die sonst in die Ordi gelangt wäre.
- Vergleich mit 3.000 Läufen: 28 anders als 3.35.133, nur durch dieses Ausschalten. 36 anders als 3.35.131, durch die Nervenort-Regeln aus 3.35.132, nicht durch diesen Auftrag. Das betrifft die Versionswahl am 04.01.2027.

## Grenzen
- Noch nicht gelaufen: Browser, `test_uebung_paritaet`, `test_nur_befund_exe` (nur am Mac möglich). Folgeauftrag kaiscribe-zusatzdiktat-n1-einspielen.
- Ein Befehl, der eine Stelle nur ungenau nennt, wird nicht ausgeführt, sondern daneben gezeigt.

## Abschluss
Fertig gebaut, aber noch nicht in der Übung; das Einspielen ist als nächster Auftrag eingereiht, heute, sobald Sie 15 Minuten nichts eingeben.
Neu für Sie und Peter: KaiScribe trennt Befund und Anweisung. „Korrigiere“, „Streiche“, „Ergänze“, „Titel“ und „Rückgängig“ ändern nur die gemeinte Stelle; ein Nachdiktat kommt dorthin, wo der Cursor steht.
Geprüft: 64 von 64 erfundenen Diktaten richtig erkannt, kein Befundsatz verloren, gleich schnell wie vorher.
Was KaiScribe nicht sicher zuordnen kann, steht neben dem Befund und lässt sich mit einem Klick übernehmen.
Das Handbuch öffnen Sie nach dem Einspielen in KaiScribe im Menü unter „Handbuch“.
Offen: die Prüfung im Browser. Die Ordi bleibt unverändert.
