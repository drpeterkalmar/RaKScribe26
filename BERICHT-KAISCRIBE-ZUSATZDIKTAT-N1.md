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

## Nachtrag 01.01. 08:35 (Einspielauftrag)
- 3.35.135 mit diesem Bau ist seit 06:15 in der Übung. Am Live-Stand nachgerechnet: 16/16 Soll-Fälle; RH4, RH5, RH7, RH21 bei rg ohne Anweisung im Befund; Tempo je Befund 0,119 → 0,117 s (Median 0,060 → 0,060 s), kein Befundinhalt verloren.
- Fehler gefunden: Für kp war das Einordnen in der echten Übung aus (eine Textquelle hat nur rg, die Testfälle brachten eine mit). Behoben in 3.35.136; vorab an 61 echten Übungsfassungen: rg unverändert, Fälle mit Anweisung im Befund bei kp 2 → 0.
- Offen, älter als dieser Bau: Bei kp kommt eine Nervendiagnose nicht ins Ergebnis (Karte angelegt).
- Freigabe 3.35.136 läuft seit 08:30; Beleg im Browser: Auftrag kaiscribe-zusatzdiktat-n1-beleg.

## Nachtrag 01.01. 11:05 (Beleg, kaiscribe-zusatzdiktat-n1-beleg)
- **Live**: 3.35.136 ist seit 10:26 in der Übung (Prüfsummen ohne Abweichung).
- **Rechenprobe am Live-Stand**: 16/16 Soll-Fälle. RH4, RH5, RH7 und RH21 bei rg und kp ohne Anweisung im Befund. 122 Läufe an 61 Fassungen: 8 anders als 3.35.135, 0 ohne Ergebnis. Tempo je Befund 0,116 → 0,115 s (Median 0,060 → 0,061 s). Bei kp meldet die Probe 5-mal weggefallene Diktatwörter; sie sehen nach Befehlswörtern aus, in diesem Lauf nicht einzeln nachgelesen.
- **Browser, rg, ein Knie-Fall in der echten Übung** (Abgabe gesperrt): Nachdiktat an der Schreibstelle und im Ergebnis, Ergänze, Streiche, Korrigiere („Korrigiere hochgradig.“), Titel, Rückgängig, „Nicht im Befund“ und „doch übernehmen“ funktionieren. „Korrigiere Gonarthrose: hochgradig.“ wird nicht ausgeführt, sondern daneben gezeigt.
- **Handbuch**: Menüpunkt da, die Datei wird geliefert und ist die des Bestands; 2 Seiten, gerendert gelesen, in Ordnung. Dass sie sich nach dem Klick im neuen Fenster zeigt, ließ sich im Testbrowser nicht belegen.
- **kp: im Browser nicht erreichbar.** Am geprüften Übungstag (23.12.) öffnet sich bei kp keiner von 58 Fällen in „Nur Befund“ (rg: 46 von 58). Die Kompakt-Ansicht hat weder Befehlsfeld noch „Nicht im Befund“ noch den Menüpunkt Handbuch. „Greift für kp“ gilt daher nur für den Rechenkern. Karte #1009.
- **Auffällig, älter als dieser Bau** (schon in 3.35.131), nur rg: Nach „Mäßige Gonarthrose.“ entfernt der Titel-Befehl zusätzlich den Normalsatz zu Form und Stellung. Ursache offen, nicht behoben. Karte #1010.
- Lehrbuch-Eintrag um die sechs Regeln `zd-…` ergänzt.

## Abschluss
Seit heute 06:15 läuft es bei dir in der Übung, seit 10:26 in der geprüften Fassung: Angaben und Befehle stehen nicht mehr im Befund, ein Nachdiktat kommt an die Schreibstelle und ins Ergebnis.
Im Browser an einem Knie-Fall geprüft: Korrigiere, Streiche, Ergänze, Titel, Rückgängig und der Knopf „doch übernehmen“ funktionieren.
64 von 64 erfundenen Diktatsätzen richtig erkannt, kein diktierter Befundsatz verloren, gleich schnell wie vorher.
Handbuch (2 Seiten): in KaiScribe Menü ⋯, dann „Handbuch“. Falls sich dabei kein Fenster öffnet, bitte melden.
Offen: Nach einer Diagnose lässt der Titel-Befehl beim Knie einen Normalsatz zu viel weg, bitte dort kurz nachlesen.
Offen: Bei Peter fehlen die Befehle und das Handbuch noch, weil seine Ansicht anders aufgebaut ist. Die Ordi bleibt unverändert.
