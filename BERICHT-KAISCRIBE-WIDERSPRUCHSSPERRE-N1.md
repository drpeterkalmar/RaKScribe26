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
