# Diktat an der Cursorstelle im Befund aus der Vidierliste (v3.35.144, kaiscribe-nachdiktat-cursor-n1, 01.01.2027)

Besteller: Georg Riegler (rg). Auf main ab 3.35.144 (EXE-Bau vollständig ab 2c218c7, also ab 3.35.145). **Noch nicht in der Übung, noch nicht in der Ordi.**

## Ursache
Bei einem Befund aus der Vidierliste wurde der Cursor absichtlich verworfen, in der Übung und in der EXE. „Medial.“ lief deshalb als neuer Satz durch die Zuordnung: einmal ans Ende des Befunds, einmal als eigener Ergebnispunkt.

## Was jetzt gilt
- Das Diktat kommt genau an den Cursor, auch mitten im Satz. Mitten in einem Wort geklickt: hinter das Wort. Leerzeichen, Satzpunkt und Groß/klein passen sich an.
- Ein einzelnes Wort oder eine Ergänzung („medial“, „mit Synovitis“) kommt vor den Satzpunkt, ein ganzer Satz („Kleine Bakerzyste.“) dahinter, in dieselbe Zeile.
- Sonst ändert sich kein Zeichen: kein zusätzlicher Satz, kein neuer Ergebnispunkt. Dasselbe gilt jetzt beim Überdiktieren einer Markierung.
- Widerspricht das Eingefügte einem anderen Satz („Kein Gelenkserguss.“), bleibt dieser stehen; darunter steht ein Hinweis. Ohne Cursor fällt er weiter weg wie bisher.
- Der Cursor wandert hinter das Eingefügte, das nächste Diktat geht ohne neuen Klick dort weiter. „Rückgängig“ nimmt je ein Diktat zurück.
- Unten steht „Eingefügt: …“.
- Ohne Cursor: ein einzelnes Wort ohne Ziel ändert nichts, Hinweis unten. Eine Diagnose in einem Wort („Bakerzyste“) gilt als ganze Aussage und wird eingetragen wie bisher.
- Messwerte der Knochendichte sind für Cursor und Markierung gesperrt. Wirksam erst, wenn kaiscribe-nachdiktat-mamma-dexa-n1 die Knochendichte öffnet; bis dahin sind Mammographie, Mamma-Sono und Knochendichte vom Nachdiktat ausgenommen.

## Dabei gefunden und behoben
- „Füge … an“ und „Korrigiere hochgradig“ standen bisher als Text im Befund. „Füge bei Gonarthrose medial an“, „Füge bei Punkt 1 medial an“, „Füge medial an“ (am Cursor) und „Korrigiere …“ (im Satz des Cursors) werden jetzt ausgeführt.

## Geprüft
- 13 Soll-Fälle `ND-CURSOR-…` (Regel `nachdiktat-cursor`), Gegenprobe: am alten Stand alle 13 rot.
- Jede Cursorstelle in drei erfundenen Befunden mit wechselnden Diktaten: nur das Diktierte kommt dazu, an einer Stelle (`tests/offline/test_nachdiktat_cursor.py`).
- Echter Browser auf GitHub: 13/13 getippt, 13/13 mit Aufnahme (Mikrofon- und Erkennungs-Attrappe). Mausklick in der formatierten Ansicht (Satzmitte, Satzende, Ergebnispunkt); in der Bearbeiten-Ansicht Klick ins Feld, Stelle per Skript gesetzt. EOL danach jeweils geprüft.
- EXE: Sitzung rechnet dasselbe wie die Übung; Ablauftest mit nachgebildetem Textfeld (Klick, drei Diktate, Rückgängig). Volle Prüfreihe auf GitHub und allgemeiner Windows-UI-Test grün; letzterer enthält keinen Cursor-Fall im Vidierlisten-Befund.
- kp: kein Nachdiktat aus der Vidierliste, Ergebnis wie vorher.

## Nicht geprüft
- Handy: nach dem Diktat bleibt die formatierte Ansicht stehen (Tastatur springt nicht auf), die Stelle ist gemerkt, der Cursor aber nicht sichtbar. Nicht am Gerät probiert.
- Echte EXE mit echtem Befund aus CAS: Abnahme am Testpatienten.

## Wie es weitergeht
- Übung: mit `kaiscribe-uebung-0101-einspielen` (Nachtrag gesetzt).
- Ordi: mit dem Tausch 04.–06.01. kommt der Code. Wirksam erst, wenn das Nachdiktat aus der Vidierliste dort eingeschaltet wird (`NACHDIKTAT = rg`, nach grüner Abnahme `kaiscribe-nachdiktat-vidierliste-n1-abnahme`, Nachtrag gesetzt).

## Abschluss
In einem Befund aus der Vidierliste kommt dein Diktat jetzt genau an den Cursor, auch ein einzelnes Wort mitten im Satz: „medial“ hinter Gonarthrose wird „Gonarthrose medial.“, sonst ändert sich nichts. Unten steht „Eingefügt: …“, und auch „Füge … an“ klappt jetzt.
Geprüft an 13 erfundenen Fällen im Browser, getippt und mit simulierter Aufnahme, alle richtig. Ein einzelnes Wort ohne Cursor ändert nichts, unten steht dann ein Hinweis.
In die Übung kommt es mit dem nächsten Einspielen, das schon eingereiht ist.
In die Ordi kommt es mit dem Tausch zwischen 04. und 06.01.; nutzbar ist es dort, sobald das Nachdiktieren aus der Vidierliste am Testpatienten abgenommen und eingeschaltet ist.
