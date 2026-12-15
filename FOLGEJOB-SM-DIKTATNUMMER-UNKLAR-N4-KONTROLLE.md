# sm-diktatnummer-unklar-n4-kontrolle – Live-Kontrolle 3.35.25 (Kanban #699), nur lesen

Von `sm-diktatnummer-unklar-n4` (Bau 15.12.2026). Erst laufen lassen, wenn ≥ 3.35.25 an CASWS08/CASWS10 läuft (Lebenszeichen
bzw. Startzeile `[SM] Wächter-Prozess 3.35.25 gestartet`). An einem Mo–Do ab 11:30 (nicht freitags), nur lesen über die VM
(`tools/vm/umzug_n3/vm.sh`), Lese-Skript `~/cj/work/sm-diktatnummer-unklar-n3-kontrolle/k5.ps1` kopieren, `$TAG`/`$TD` auf den Tag
anpassen. Keine Befundtexte lesen oder ausgeben (Memory „Live-Kontrolle: wer diktiert?“, PS-`$T=$t`-Falle).

## Zählen (heute, je Kürzel kp/rg, nur Zeit ab Wächter-Start ≥ 3.35.25)
- `erkannt – Senf`, `Fortsetzung desselben Diktats`, getrennt nach Weg: `ganzer Text wieder da` / `Text ohne KaiScribe-Zeilen
  wieder da` / `Text zu NN % wieder da` / **neu:** `eigene Zeilen M von N wieder da` / `Text zu NN % wieder da (fast nur
  KaiScribe-Zeilen, …)`; `bleibt Kandidat fürs nächste Fenster`, **`Diktatnummer unklar`** samt Grund.
- Bei „Text anders“ die Zahlen der Logzeile als Tabelle wie im Bericht n3-Nachtrag, **neu mit „eigene Zeilen alt N / davon in neu M“**.
- Fehl-Einfügungen: je Fortsetzung (vor allem den neuen Wegen) prüfen, dass die .srd der Nummer erst NACH dem letzten Fenster der
  Kette entsteht, und dass kein Senf einer Nummer in einem Fenster landet, das zu einem eigenen Startprozess gehört.

## Ziel
Höchstens 2× „Diktatnummer unklar“ je Kürzel und Tag, 0 Fehl-Einfügungen → Kanban #699 schließen (Notiz mit Zahlen). Sonst
Fix-Folgejob `sm-diktatnummer-unklar-n5` mit den Zahlen. Bericht als Nachtrag in `BERICHT-SM-DIKTATNUMMER-UNKLAR-N4.md`.

Vergleich 15.12. (3.35.19): kp 4× unklar (2× Text ganz aus KaiScribe-Zeilen, 1× kurzer Text Anfang umgeschrieben, 1× < 40 Zeichen),
rg 0×; 18 Fortsetzungen, 0 Fehl-Einfügungen. Mit n4 erwartet: kp ≤ 2 (die zwei Rest-Fälle sind bewusst „unklar“).
