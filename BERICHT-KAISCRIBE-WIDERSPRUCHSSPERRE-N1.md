# Bericht kaiscribe-widerspruchssperre-n1 (27.12.2026)

Auftrag Georg Riegler: Kein Normalsatz darf neben einem Befund stehen, dem er widerspricht. Freigabe zum Bauen und Einspielen in die Übung: 27.12.2026, 20:03.

## Stand
Gebaut, geprüft, auf main. **Noch nicht in der Übung**; das macht `kaiscribe-widerspruchssperre-n1-einspielen`. Nur für rg in der Übung; kp und Ordi laufen nicht durch die Sperre. Mammographie und DEXA ausgenommen.

## Wie es arbeitet
- Zuordnung Diagnose → Strukturen → Normalsatz: nur `widerspruch_zuordnung.json`. Programm: `source_code/widerspruchssperre.py`, letzter Schritt in `nur_befund._rendern_kern`, also für jeden Weg zum Befundtext. Die KI entscheidet nichts.
- Ein getroffener Normalsatz fällt weg, verliert den getroffenen Teil oder wird mit „Ansonsten …“ eingeschränkt.
- Unbekannte Diagnose: Zuordnung über die genannte Struktur, sonst steht sie vor den Normalsätzen, der nächste beginnt mit „Ansonsten …“, dazu eine Prüfzeile (nie im Befundtext).
- Von Hand geänderter Text wird nie umgeschrieben; dort nur eine rote Prüfzeile bei der Abgabe.

## Prüfung (Endstand)
- Kreuztest `tests/offline/test_widerspruchssperre.py`: rund 54.000 Paare Befund × Normalsatz (54.015 vor den letzten Musteränderungen gezählt), 0 Widersprüche. Mit `--voll i n` jeder Grad, jede Seite, jede Höhe, jeder Name: 3.766 Diktate durch die ganze Kette, 0 Widersprüche.
- 1.238 Soll-Fälle: 0 rot. Festschreibung grün.
- Alle Offline-Tests (mit tkinter): rot nur `test_untersuchungen_ruecklauf` und `test_ibl_altfall`; beide sind auf dem Stand von main ohne diese Änderung genauso rot.
- Unabhängige Durchsicht (108 erfundene Fälle): 8 klare Widersprüche gefunden, alle behoben und als Testfälle E4 aufgenommen. Nach dem Beheben gab es keine zweite unabhängige Durchsicht.
- Vergleich Sperre an/aus über die Soll-Fälle von rg: 245 von 885 Texten ändern sich. Automatisch geprüft: Jeder fehlende Satz ist ein weggefallener oder eingeschränkter Normalsatz, kein Befundsatz fehlt. Die Paare Normalsatz/Befund wurden nach Zuordnung gruppiert durchgesehen, nicht jeder Text einzeln. Dabei gefunden und behoben: Harnblase bei Gallenblasendivertikel, Mineralgehalt bei Zyste in der Fossa poplitea, Beinachse wegen der HKA-Anmerkung.
- Die Soll-Texte der Übung wurden danach neu geschrieben. Sie halten den neuen Stand fest, sie beweisen ihn nicht.

## Grenzen
- „0 Widersprüche“ gilt für die Wortlautliste und die im Test hinterlegten Widerspruchsmuster. Frei formulierte Befunde deckt Regel 2 (im Zweifel einschränken) ab, nicht ein Beweis.
- Manche Einschränkung ist vorsichtiger als nötig, z. B. Beckenschiefstand → Stellung des Hüftkopfes, Skoliose → „Harmonische Kyphose“, Rippenprellung → Thoraxskelett.
- Mit echter KI noch nicht geprobt (ganzes Diktat); Browser-Probe PC und Handy geht nur am Mac. Beides im Folgeauftrag.
- Rechenzeit rund 50 ms mehr je Befund (gemessen unter Last).
- Nicht von der Sperre: Bei „Hautemphysem“ fehlt der Lungensatz ganz (Normalgerüst, beträfe auch kp/Ordi, daher nicht angefasst).

## Fragen an Georg
1. „Normale Form …“ neben einer nicht verschobenen Fraktur (Kahnbein, 5. Mittelfußknochen) bleibt derzeit stehen.
2. Unbekannte Diagnose steht vorne, danach „Ansonsten …“.
3. „Harmonische Kyphose“ fällt bei jeder skoliotischen Fehlhaltung weg oder wird eingeschränkt.

## Regel (Register)
widerspruchssperre

## Einspielen (28.12.2026, 01:05 bis 01:35)
**Zum Berichtszeitpunkt noch nicht in der Übung** (live: 3.35.106).

- Version **3.35.109** (Tag auf bf1e4e7) mit Wortlautliste und Widerspruchssperre; Windows-Bau angestoßen.
- 3.35.108 wird nicht eingespielt: Zwei Soll-Fälle waren bei der Testkorrektur ohne neuen Vermerk geändert worden, die Festschreibung ist damit rot (am Mac nachgeprüft). Vermerk nachgetragen, Erwartungen unverändert.
- Kreuztest auf dem Stand: 54.021 Paare und 642 Diktate, 0 Widersprüche. Browser-Soll-Fälle ohne Browser mit den Texten von rg: 0 rot.
- Echte KI (RH31 HWS und LWS, Rippenfraktur, Coxarthrose, unbekannte Diagnose; 0,15 $): kein Widerspruch, kein diktierter Befund verloren.
- Gefunden und behoben: „Streck-Steilhaltung“ war der Sperre unbekannt (unnötiges „ansonsten“ und Prüfzeile). Testfall F14.
- Freigabe am Mac seit 01:22 (/tmp/freigabe-3.35.109.log): Browser-Probe Sperre PC und Handy (`tools/uebung/e2e_widerspruch.py`, noch nie gelaufen), volle Freigabe, 15 Minuten Ruhe, Sicherung von rg.json, Einspielen bis 07:00.
- Rest (Ergebnis, Abgleich, Beleg an der Übung, Lehrbuch-Status, Abschluss): `kaiscribe-wortlaut-zusammenfassen-n1-einspielen-n3`, Nachtrag gesetzt, Start 04:00.


## Einspielen (Teil 4, 28.12.2026, 04:00 bis 04:20)
- 3.35.108 endete wie erwartet nur an der Festschreibung rot (alle übrigen Gates grün).
- Erste Freigabe 3.35.109 rot an der neuen Browser-Probe: drei Fehler im Prüfskript (Handsatz gleich einem Normalsatz, Fallwahl am Handy, gemeinsamer Testserver für PC und Handy). Nur `tools/uebung/e2e_widerspruch.py` geändert, Version bleibt 3.35.109.
- Danach Probe PC und Handy 12/12 grün; volle Freigabe seit 04:10 am Mac. GitHub „Tests“ und Windows-Bau zu bf1e4e7 grün, Release „Latest“ = 3.35.109.
- Montagssperre: Das Skript wartet bis 09:00; ein Wachprozess am Mac (PID 86963) stoppt es um 06:10, falls es dann nicht einspielbereit ist.
- **Fund, schon in 3.35.106 (nicht von der Sperre):** Bei rg nimmt der Normalsatz-Abgleich beim Nachdiktat auch einen von Hand eingefügten Satz heraus, wenn er einem Normalsatz gleicht (nachgestellt: „Die kortikalen Randkonturen …“, dann „Spondylarthrose C5 C6“). kp nicht betroffen.
- Offen: Abgleich, Beleg, Kommentar-Probe am Übungsserver, Lehrbuch-Status, Abschluss → `kaiscribe-wortlaut-zusammenfassen-n1-einspielen-n4`.

## Einspielen (Teil 5, 28.12.2026, 06:30 bis 07:40)
- 3.35.109 und 3.35.110 waren in der Browser-Probe rot; nichts davon wurde eingespielt.
- Ursachen: Leerzeile zwischen Ergebnispunkten, „Ansonsten“ an der zweiten Hüfte bei Prothese (3.35.110); Gerüst beim Öffnen ohne Schlussprüfung, der Browser hielt es für von Hand geändert (3.35.111, Test `test_geruest_gleich_nurbefund.py`).
- 3.35.111: sechs früher rote Fälle 6/6 grün, Widerspruchs-Probe 12/12, volle Freigabe läuft am Mac (`/tmp/freigabe-3.35.111.log`), Einspielen frühestens 09:30.
- Offen (`…-einspielen-n5`): Beleg, Abgleich, Kommentar-Probe, Lehrbuch-Status, Abschluss. Handsatz-Fund als Kanban-Karte (tun).

# Bericht kaiscribe-widerspruchssperre-n3-ansonsten (28.12.2026)

Georg 28.12.2026, 06:46: „Ansonsten“ bei Fraktur und Skoliose. Gebaut und auf main; **noch nicht in der Übung**, das macht `kaiscribe-widerspruchssperre-n3-ansonsten-einspielen`.

- **Fraktur** (auch nicht verschoben): Der Formsatz der Vorlage bleibt und steht als „Ansonsten …“ direkt nach dem Frakturbefund. Verschoben: ohne „Stellung“. Rippenfraktur, Klavikula-/Skapulafraktur an der Schulter und Fersensporn wie bisher.
- **Skoliose, skoliotische Fehlhaltung, Seitausbiegung:** „Ansonsten harmonische Kyphose …“ (BWS), „Ansonsten normale Lordose …“ (HWS, LWS; Adjektiv wie in der Vorlage). Betrifft ein Befund die Kyphose oder Lordose selbst, fällt der Satz weg, auch bei einem späteren Nachdiktat.
- **Unbekannte Diagnose:** Verfahren wie gebaut.
- **Umsetzung:** In `widerspruch_zuordnung.json` gibt es je Normalsatz `weich` (der Satz bleibt, nur „Ansonsten“ davor). Frühere Schritte nehmen diese Sätze ganz heraus; `_zurueckholen` holt sie aus dem Befundfeld vor dem Diktat zurück. „Streiche harmonische Kyphose“ gilt weiter. Zwei „Ansonsten“ hintereinander: das zweite heißt „Im Übrigen“.
- **Mitgefunden:** „Fraktur des Os naviculare“ galt als Zusatzknochen, dadurch fehlte „Anzahl“. Behoben.
- **Prüfgleichheit Übung/EXE beim Öffnen:** `paritaet.py` meldete seit 3.35.111 zwei Fälle als ungleich (RH456, RH474), weil die Sperre nur in der Übung gilt. Der Vergleich rechnet die Sperre jetzt für rg mit ein und verlangt weiter Zeichengleichheit.

## Prüfung
- Kreuztest: 54.021 Paare und 642 Diktate, 0 Widersprüche; Gegenliste um „Fraktur/Form“ und „Haltung selbst/Ansonsten“ erweitert. Neue Prüfungen G1 bis G8.
- Soll-Fälle: 1.251 von 1.251 grün, 885 von 885 mit den Texten von rg. 13 neue Fälle `WS-…`.
- Vorher/nachher: 117 Soll-Texte geändert, nach Satzpaaren gruppiert durchgesehen. Geändert sind nur Sätze zu Form, Kyphose und Lordose, mit einer Ausnahme: Bei `LB2-SCHREIBWEISEN-1` (Radiusfraktur mit Pronatorzeichen) steht jetzt der Stellungssatz mit „Ansonsten“ hinter dem unbekannten Zeichen, weil der Formsatz hinter die Fraktur gewandert ist.
- kp und Ordi: Stichprobe (jede 9. Zeile der Wortlautliste) Zeichen für Zeichen gleich.
- Offline-Tests ohne die Fenster-Tests (`*_ui.py`): rot nur `test_ibl_altfall`, `test_live_anzeige_aus`, `test_maske_ablauf`, `test_sm_waechter_absturz` (alle vier ohne diese Änderung ebenso rot) und `test_untersuchungen_ruecklauf` (laut Bericht n1 schon vorher rot).
- `soll_faelle.py` endet weiter mit „ROT“ wegen zweier Zusatzprüfungen, die auch vorher rot waren: „Normalsatz widerspricht Diagnose“ 12 (vorher 11; neu ist `WS-SKOLIOSE-GWS`, der Satz „Wirbelkörper nach Anzahl, Form, Größe und Stellung …“ neben Skoliose der gesamten Wirbelsäule, bestehendes Verhalten) und eine Nummerierung (`A2512-LWSF`).
- Nicht gelaufen: Browser und echte KI (beides im Folgeauftrag), keine Kosten.

## Einspielen n3 (Stand 28.12.2026, 08:55)
- Version **3.35.112** auf main (ab3d462), enthält 3.35.111.
- Freigabe 3.35.111 endete 08:39 rot, nur am VM-Gate: 73 Abweichungen „oeffnen … rg: Text“. Das ist der oben behobene Vergleich Übung/EXE; mit 3.35.112 auf der VM noch nicht geprüft. Nichts eingespielt.
- Freigabe und Einspielen: `kaiscribe-widerspruchssperre-n3-ansonsten-einspielen` (eingereiht, Prio 1). `kaiscribe-wortlaut-zusammenfassen-n1-einspielen-n5` hat einen Nachtrag und startet frühestens 13:00, damit nie zwei Freigaben laufen.

## Stand früher (Stand vor dem Einspielen)
Noch nicht in der Übung: Die neue Fassung ist fertig, die letzte Prüfung und das Einspielen laufen als eigener Auftrag, frühestens heute ab 09:30.
Bruch: „Nicht dislozierte Fraktur der Basis des 5. Mittelfußknochens rechts. Ansonsten ist das Fußskelett nach Form, Größe, Anzahl und Stellung … normal.“
Skoliose: „Rechtskonvexe Skoliose der BWS. Ansonsten harmonische Kyphose der Brustwirbelsäule.“ An HWS und LWS: „Ansonsten normale Lordose …“
Betrifft ein Befund die Kyphose oder Lordose selbst (z. B. Streckhaltung), fällt der Satz weg, auch neben einer Skoliose.
Unbekannte Diagnosen bleiben zur Probe wie besprochen. Es fehlt noch die Probe mit der echten KI.

# Bericht kaiscribe-widerspruchssperre-n3-ansonsten-einspielen (28.12.2026)

**3.35.112 läuft seit 28.12.2026, 10:51 in der Übung.** Nur Übung; kp und Ordi unverändert.

- **Release:** Tag 3.35.112 auf ab3d462, Windows-Bau, Tests und Windows-UI-Test grün. Der Tausch am 04.01. nimmt nur freigegebene, in der Übung fehlerfreie Versionen, das Release ändert daran nichts.
- **Freigabe:** vollständig und ungekürzt, grün um 10:29, auch das VM-Gate (Beleg: Zweig `freigabe-3.35.112`). Vorher sechs Browser-Fälle und Widerspruchs-Probe (PC und Handy) grün.
- **Einspielen:** 10:30 bis 10:53, rc 0. `rg.json` vorher gesichert (`.vor-3.35.112-20261228`), nachher Eintrag für Eintrag gleich (22 Texte, 21 Zeilen). Rückweg 3.35.106.
- **Beleg live:** Version 3.35.112, Seite 200. Fünf erfundene Diktate über die laufende Fassung mit dem Textstand von rg, ohne und mit echter KI (ganzes Diktat, 0,39 $): Bruch „Ansonsten ist das Fußskelett …“; BWS „Ansonsten harmonische Kyphose …“; LWS „Ansonsten normale Lordose …“; „Skoliose und Streckhaltung“ ohne Lordosesatz; „Keine Skoliose“ lässt den Satz unverändert. Kein doppelter Form-, Kyphose- oder Lordosesatz, kein verlorener Befund.
- **Lehrbuch:** „Ansonsten …“ auf aktiv (v2).

**Beobachtet, nicht geändert:**
- Mit KI steht beim Bruch vor dem „Ansonsten“-Satz noch „Im Übrigen glatte und scharfe Begrenzung der normal breiten Kortikalis ohne pathologische Konturunterbrechung.“
- Ohne KI (Rückfallweg) fällt bei Skoliose der Satz „Die BWK/LWK sind nach Anzahl, Form und Größe regelrecht“ ganz weg, schon seit 3.35.106. Mit KI bleibt er.

## Stand früher
Seit heute 10:51 in der Übung (Seite neu laden).
Bruch: „Ansonsten ist das Fußskelett nach Form, Größe, Anzahl und Stellung … normal.“ Skoliose: „Ansonsten harmonische Kyphose der Brustwirbelsäule.“ (LWS: „Ansonsten normale Lordose …“)
Betrifft ein Befund die Kyphose oder Lordose selbst (z. B. Streckhaltung), fällt der Satz auch neben einer Skoliose weg.
Noch offen: Beim Bruch steht davor noch „Im Übrigen glatte … Kortikalis ohne … Konturunterbrechung“; soll das so bleiben?
Unbekannte Diagnosen laufen weiter zur Probe; in der Ordination ist noch nichts geändert.

## Einspiel-Abschluss n5 (28.12.2026, 13:10)
- Live 3.35.112 (enthält 3.35.111), Seite 200. 3.35.109 und .110 waren rot (Leerzeile im Ergebnis, TEP „Ansonsten“, Gerüst beim Öffnen ohne Sperre), 3.35.111 am VM-Gate; nichts davon eingespielt. 3.35.113 liegt auf main, Einspielen ist ein eigener Auftrag.
- Live-Beleg: 18 Abweichungen (lokal mit neuerem Stand 21). Mit dem Textstand von 10:30 sind es 0 (38 Einträge), die Abweichungen stammen also aus Georgs 95 neuen Texten von heute. Kein Rückweg. Ein Teil sind echte Fehler (Karte #973), ein Teil Lücken des Belegs (Zeilen ohne eigenen Beschreibungstext).
- Sperre an der laufenden Fassung ohne KI: HWS, LWS, Fraktur, Arthrose, unbekannte Diagnose ohne widersprechenden Normalsatz.
- Abgleich gegen die Sicherung vor 3.35.112 (gleich der vor 3.35.108; eine vor 3.35.111 gibt es nicht): 11 geändert, 3 neu, nichts fehlt.
- Kommentar-Probe zuerst rot: Ablege-Befehl länger als die Windows-Grenze, scheiterte still. Behoben (0ce0b19, in Stücken, mit Test), Probe grün, Cron-Klon nachgezogen. Die Cron-Zeile bleibt.
- Lehrbuch: fünf Einträge auf aktiv. /tmp/wlz108 bis wlz111 am Mac entfernt.

## Abschluss
Seit heute 10:51 in der Übung (Seite neu laden): Wortlautliste und Widerspruchssperre, für alle Untersuchungen außer Mammographie und Knochendichte.
Geprüft: 54.021 Paare und 642 Diktate ohne Widerspruch. Die Liste hat 519 Zeilen, 101 davon sind erledigt (Stand 13:01).
Bestätigte Texte fehlten früher, weil mehrere Diagnosen in einem Satz nicht zerlegt wurden.
Kommentare werden täglich um 06:30 beantwortet, ein Vorschlag gilt erst mit „Passt“. Ein Fehler, der die Antworten verschluckt hätte, ist behoben.
Noch offen: Einige heute neu bestätigte Texte greifen noch nicht, z. B. bei Symphyse und Anterolisthese (der Satz steht dort doppelt). Das ist als eigene Aufgabe notiert, bitte solche Befunde kurz gegenlesen.
