# Wortlautliste: jeder Satz änderbar (kaiscribe-wortlaut-frei-n1, 26.12.2026)

**In der Übung live seit 26.12.2026 10:15** (Stand a072c36, ohne neue EXE, `vm_uebung.py einspielen --ohne-versionen`). Ordi: Code ist ab 3.35.91 in main, kommt mit dem nächsten regulären Tausch. kp unverändert (Schalter aus).

- Browser-Probe PC + Handy grün: sprechen, schreiben, Esc, leer speichern, „+ Satz“, „Zurück“, „trotzdem behalten“, Neuladen, HTB → H-TEP samt Zurücknehmen; Sperre 0 Versuche.
- Paritäts-Tor grün (516/516 Soll-Fälle, 1227 Fälle gleich). Vor/nach dem Einspielen alle 2.106 Datendateien (Abgaben, Korrekturen, Schreibplatz, Wortlaute) per Prüfsumme gleich; 75 min Ruhe davor.
- Hörfehler: die vier Fälle aus dem Auftrag + Gegenproben offline grün; echte KI-Probe mit 6 Sätzen (0,03 $).
- Danach offen gesetzt: Hüft-TEP (HTB) und Steatosis hepatis (Grad verschieden), mit Hinweis in der Zeile. Harnblase zeigt den fälschlich weggefallenen Satz wieder.
- `training.py` übernimmt keine Zeile mit unbekanntem Wort oder verschiedenem Grad/Seite.
- Für `kaiscribe-hoerfehler-rg-n1`: `wortlaut\rg.json` → `zeilen[key].paare[] = {gehoert, richtig, zeile, quelle: automatisch | Georg gesprochen | Georg geschrieben, bestaetigt, zeit}`; Verstehen in `tools/uebung/wortlaut_hoeren.py`.
- Rückweg: `vm_uebung.py zurueck` (Programm); Daten: VM `C:\RaK\einrichtung\sicherung_wlfrei_20261226`, `wortlaut\rg_vor_wlfrei.bak`.

Offen: Hermes fragt Georg bei Steatosis hepatis nach dem Grad (steht auch als Hinweis in der Zeile).

## Abschluss
- Die neue Wortlautliste ist seit 10:15 in der Übung, bitte die Seite neu laden.
- An jedem Satz sind zwei Knöpfe: Mikrofon = neu sprechen, Stift = schreiben. Leer speichern löscht den Satz, dazu gibt es „+ Satz“ und „Zurück“.
- „Bleibt draußen“ ist nur ein Vorschlag: „trotzdem behalten“ antippen, dann gilt deine Wahl.
- Aus „HTB“ wird jetzt „H-TEP“. Darüber steht „gehört → verstanden“, ein Tipp nimmt es zurück.
- Bitte zwei Zeilen neu sprechen: Hüft-TEP, und Steatosis hepatis (gering- oder mäßiggradig?).
- Noch nicht: In der Ordi gelten deine Änderungen erst mit einer der nächsten Versionen, Hörfehler im echten Diktat kommen extra.
