# Brustbefunde nach Georgs acht Regeln (v3.35.146, kaiscribe-brust-regeln-0101-n1)

Besteller: Georg Riegler, 01.01.2027 „bauen. als regel in der Übung und in der Ordi.“ Gilt nur für rg, Übung und Ordi rechnen mit demselben
Code (`source_code/brust_regeln.py`, `brust_sprache.py`), Schalter `brust_regeln` in `nur_befund_regeln.json`; in der Ordi über die Rückweg-Datei
abschaltbar. **Noch nicht freigegeben und nicht eingespielt** (macht kaiscribe-uebung-0101-einspielen).

## Gebaut
1. „Unauffälliger Befund“ ohne übernommenen Vorbefund schreibt den freigegebenen Normalbefund, mit Ultraschall nur bei passender Leistung.
2. Zusatz zum Standard („bei Inspektion und Palpation …“) steht unter Inspektion und Palpation.
3. Absatz per Sprache streichen, „Rückgängig“ holt ihn zurück. „O.B..“ wird „O.B.“.
4. Titelzusatz „– Screening“ / „, kurativ“ aus Diktat, sonst CAS-Leistung. Ohne Ultraschall-Leistung wird kein Ultraschall übernommen.
   Ultraschall entfernen: per Sprache oder Knopf U✕.
5. Empfehlungen stehen nur im Ergebnis, bei allen Untersuchungen.
6. Wertung nur im Ergebnis, als eigener Satz. Übernommener BI-RADS-Wert wird bei neuer suspekter Läsion geleert; neue Läsion ist Punkt 1.
7. Dieselbe Läsion aus Mammographie und Ultraschall ist ein Punkt. „spekuliert“ wird „spikuliert“. Die Auswahl bleibt beim Nachdiktat stehen.
8. Nachdiktiertes Maß kommt in den Satz der Läsion, auch wenn der Text schon von Hand geändert war. ACR und BIRADS stehen unter dem letzten
   Punkt auf eigenen Zeilen. „Keine palpablen Resistenzen“ steht unter Inspektion.

## Entscheidungen
- Mammographie nur einer Seite: Titel mit Seite, der Satz „… beidseits“ entfällt.
- Stehen zwei Läsionen im Befund, wird bei Maß oder Wertung ohne Ortsangabe nicht geraten: Text bleibt erhalten, Hinweis.
- Ultraschall ohne CAS-Leistung, der schon im Text steht: bleibt, mit Hinweis „Ultraschall im CAS nicht eingetragen“.
- Zu Regel 8 (RH30): Der Ultraschall-Satz stand schon vor dem letzten Cursor-Diktat im Text. Woher er kam, ist nicht belegbar, weil jede
  Handänderung und jedes Cursor-Diktat den angezeigten Text zur neuen Grundlage macht und die früheren Schritte nicht mitgespeichert werden.

## Geprüft
- Soll-Fälle: 1759 gleich im Übungs- und EXE-Weg, davon 33 neue (BR-…, mit Gegenproben). Paritäts-Gate EXE ≡ Übung ≡ Soll 1588/1588.
- kp vorher/nachher: 1650 Fälle, je als Übung und als Ordi gerechnet, kein Unterschied (Text und Hinweise).
- Alle Offline-Tests aus `test.yml` grün, Gleichstand-Gate Ordi = Übung grün.

## Geänderte alte Soll-Fälle (22)
- Titelzusatz bzw. BI-RADS-Hinweis neben dem Befund: MO-FREMDER-FALL-OEFFNEN, -DIKTAT, -OHNE-VB; MK-BEFUNDKONSTANZ, MK-ZWEIMAL-GETRENNT,
  MK-OHNE-SONO, MK-ALTER-VERGLEICH, MK-EIGENES-DATUM, MK-KEIN-DATUM, MK-HERD-DAZU, MK-OHNE-VERGLEICH, MK-BIRADS-3, MK-VORSCHLAG-AUFFAELLIG,
  MK-OHNE-VORBEFUND; BA-RH19-HERDLAESION; MH-HERD-VORBEFUND-1, MH-FREMDER-FALL-2, MH-HERD-RECHTS-3, MH-BIRADS-DIKTIERT-4, MH-ZYSTE-5,
  MH-UNAUFFAELLIG-6.
- Empfehlung nur im Ergebnis: ZD-ERGAENZEND-BLEIBT.

## Offen
- Knopf U✕ im Browser und im EXE-Fenster nicht angeklickt (am Hetzner kein Browser, kein Windows). Die Fensterprüfung
  `tests/windows/exe_ui_test.py` prüft beim Bau der EXE nur, dass der Knopf in der Liste steht, nicht den Klick.
- Mit echtem Sprachdienst nicht geprüft, nur mit Texten.
- Freigabe und Einspielen in Übung und Ordi.

## Abschluss
Alle acht Regeln für Brustbefunde sind gebaut, für die Übung und die Ordi gleich.
Geprüft mit 33 neuen Testbefunden samt Gegenproben; bei Kompakt-Befunden von kp ändert sich nichts.
Stehen zwei Läsionen im Befund und du sagst nur ein Maß, rät das Programm nicht, sondern zeigt einen Hinweis.
Woher der Ultraschall-Satz bei RH30 kam, ließ sich nicht mehr klären.
Noch nicht geprüft: der neue Knopf „Ultraschall weg“ am Bildschirm.
Das Einspielen kommt noch in einem eigenen Schritt, bis dahin siehst du die Änderungen nicht.
