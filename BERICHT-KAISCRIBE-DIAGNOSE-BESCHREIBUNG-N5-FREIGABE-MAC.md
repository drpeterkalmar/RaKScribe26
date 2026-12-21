# kaiscribe-diagnose-beschreibung-n5-freigabe-mac (Sa 19.12.2026 04:45–06:20, Mac)

Auftrag `FOLGEJOB-KAISCRIBE-DIAGNOSE-BESCHREIBUNG-N5-FREIGABE-MAC.md`.

## 1. Windows-UI-Test der EXE – grün
`test-exe-windows.yml` Lauf 50434681505 (02:57 UTC) am Commit 4e253f4 (= Tag 3.35.62): success.

## 2. Freigabe-Beleg 3.35.62 – grün, auf main (37f3d28)
`freigabe.py pruefen` am Stand b06c90a (zu Tag 3.35.62 keine Änderung in `tools/uebung`), ein Browser, stumm:
Soll-Fälle EXE-Kette 211/211, Browser 178/178, Probe/Nur-Befund-Aufnahme grün, VM-Gate grün (12 Tage, 1007/1007,
Öffnen 2032/2032). `freigabe.py ok 3.35.62 --commit 3.35.62` → OK. Darin u. a. grün:
NB-N5-PHLEBO-JE-BEIN, NB-N5-MAMMO-INSUSPEKT-OHNE-VB, NS-*/NB-MAMMO-*; Schilddrüse und Nervensono RH105
über die Regel-Tests (CI, Bericht N5).

## 3. Tausch auf X: – belegt
EXE `gh release download 3.35.62` (57 778 813 B, SHA = Soll). `vm_tausch.py exe 3.35.62 …` 05:09 (Samstag, Fenster offen):
Hochladen SHA gleich, dann `KS_TAUSCH=belegt` – X:\…\KaiScribe.exe nicht umbenennbar, Wächter `CASWS08 zustand=laeuft`.
X: unverändert **3.35.56** (sha e54c160ff885), Rückweg-Sicherung unverändert. Rückweg-Test entfällt bis zum Tausch.
Kette: Nachtrag an `kaiscribe-3-35-59-tausch-wiederholen-6` (Server, ab 05:40): Ziel nur noch 3.35.62, Beleg liegt auf main,
nach dem Tausch Rückweg-Test. Keine zweite Kette. Karte #859 (vorort) bleibt.

## 4. Übung – Heute live 3.35.62, Gate grün
- `vm_uebung.py einspielen` (05:13–05:37): Gate GRÜN (1007/1007, Öffnen 2032/2032, Soll 215/215); live = 3.35.62,
  älter 3.35.61/60/59/57/56 (3.35.55 entfernt).
- `vm_uebung.py auffrischen` (05:38–06:15): 51 Tage / 5400 Fälle, Gerüst mit Zeitbudget (Rest im nächsten Lauf),
  Gate GRÜN (1007/1007, Soll 215/215).

## 5. Kontrolle am echten rg-Fall – noch nicht möglich
X: noch 3.35.56. Nachtrag an `kaiscribe-kp-evolution-kontrolle` (Server, Mo 21.12. ab 15:00): bei X: = 3.35.62 nächster rg-Fall
nur lesen (0 Traceback, n5-Punkte ja/nein) → Abschnitt hier anhängen.

## Abschluss
3.35.62 live: nein – freigegeben (211/211 Soll, Übung läuft damit), Tausch belegt, weil KaiScribe an CASWS08 offen ist; 👉 dort KaiScribe schließen (Karte #859), bis Mo 21.12. 06:20 – die Wiederholung tauscht dann automatisch.
Phlebo: Bei beiden Beinen wählt „Rechts:“/„Links:“ die richtige Zeile, und das Ergebnis nennt die Seite je Bein.
Nervensono: „Unauffälliger Befund am N. X sowie N. Y“ bleibt mit beiden Nerven im Ergebnis.
Mammo ohne Vorbefund: gutartige Befunde werden eigene Ergebnispunkte; Schilddrüse: diktierter Knoten bzw. Größe ersetzt den passenden Normalsatz.

## n5 – Kontrolle am echten rg-Fall (kaiscribe-kp-evolution-kontrolle, Mo 21.12.2026 15:05, Hetzner, nur lesen)
X: = **3.35.73** (≥ 3.35.62; erstmals ≥ 3.35.61 am 19.12. 21:01, zuletzt getauscht 21.12. 05:04).
Lauf-Dateien rg mit ≥ 3.35.62 seit dem Tausch: 41, **alle vom Prüf-PC DEXA** (Maske `nur_befund`, Proben) – **0 echte rg-Fälle**
aus der Ordi (letzter echter rg-Lauf 18.12., CASWS10, 3.35.56). Traceback in `rakscribe.log` seit 18.12.: **0**.
Phlebo beidseits / Nervensono zweiter Nerv / Mammo gutartig ohne Vorbefund / Schilddrüse Knoten-Größe: am echten Fall
**nicht vorhanden** (kein Fall). Nur als Hinweis an den DEXA-Proben (je 1 Fall): Seite je Bein ja, zweiter Nerv ja,
≥ 2 Ergebnispunkte ja, Normalsatz ersetzt ja. Nachkontrolle beim ersten echten Fall: Karte #888.
