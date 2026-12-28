# BI-RADS: letzter Text beim Schließen (birads-letzter-text-beim-schliessen-n1, 24.12.2026)

## Stand
| Teil | Version | Stand |
|---|---|---|
| Vorbelegung (Brücke) | 1.1.5 | auf X: eingespielt 24.12. 14:45, Probe dort grün; gilt je PC ab dem nächsten CAS-Start |
| KaiScribe (Lesen bis zum Schließen) | 3.35.82 | gebaut, **noch nicht eingespielt**: 3.35.81 aus einem anderen Auftrag ist noch nicht abgenommen |

Folgeaufträge sind eingereiht: `…-n2-einspielen` (nach der Abnahme von 3.35.81), `…-n3-kontrolle` (ab 28.12. 20:30).

## 1. Ursache
1. **Zu selten gelesen (RH 9, 57, 105, 117).** Der Wächter las das SpeechMagic-Fenster einmal pro Sekunde. Am Büro-PC gemessen:
   Nach „Fertig stellen“ ist das Fenster in 0,08 s zu, das Textfeld wird dabei geleert. In der Attrappe fehlte die Zahl in
   18 von 20 Fällen, wenn sie 0,1 s vor dem Schließen kam, in 2 von 20 bei 0,9 s, ab 1,0 s nie. Das erklärt die Fälle. Wann die
   Zahl an den Tagen wirklich ins Fenster kam, steht in keinem Protokoll; ab jetzt zeigt es `alter_ms`.
2. **Text aus dem Nachfenster verloren (RH 95).** SpeechMagic öffnete dasselbe Diktat 0,1 s nach dem Schließen noch einmal. Die
   Nummer stand erst über die .srd fest, der fertige Text (ACR 3, BI-RADS 2) wurde nicht weitergegeben. Im Log belegt.

## 2. Lösung
- Eigener Thread liest Mammo-Text alle 0,06 s bis zum Schließen, nur lesend (`SendMessageTimeout`). Antwortet SpeechMagic langsam,
  liest er seltener. Der Text aus dem Nachfenster zählt, sobald die .srd die Nummer beweist.
- Im Zweifel wird nichts gedrückt: letzte Lesung zu alt oder Text kurz vor dem Schließen großteils ersetzt → „Text beim Schließen
  unsicher“. Kein Wert wird geraten oder aus dem Senf genommen. Die Regeln der Vorbelegung sind unverändert.
- Protokoll: `alter_ms`, `luecke_ms`; bei „ohne lesbaren Wert“ höchstens 10 Zeichen direkt nach BI-RADS (Buchstaben als x).

Messung im echten SpeechMagic-Fenster (Büro-PC, Testpatient 451898, aus dem Quelltext, kp und rg):

| Messung | ohne Mitlesen | mit Mitlesen |
|---|---|---|
| Antwortzeit SpeechMagic, Median | 0,13 ms | 0,13 ms |
| längste Antwort | 0,4 ms | 0,5 ms |

| Zahl kommt vor „Fertig stellen“ | gelesen | Alter der letzten Lesung |
|---|---|---|
| 0,3 / 0,2 / 0,1 s | ja (3 von 3) | 82–129 ms |
| im selben Augenblick (0 s) | nein (0 von 2) | 92–95 ms |

Das Vordergrundfenster blieb gleich. **Grenze:** Was in den letzten rund 0,1 s dazukommt, kann fehlen. Fehlt nur die Zahl, bleibt das
Feld leer. Eine Korrektur einer schon vorhandenen Zahl im selben Augenblick würde nicht erkannt; mit der Hand ist das kaum möglich.

## 3. Rückschau seit 21.12. (nur gelesen)
30 Diktate im Protokoll. „ohne lesbaren Wert“ bei 5, alle kp am 23.12.:

| RH | Endgültiger Text in CAS | Folge |
|---|---|---|
| 9 | BI-RADS 4 | zu Recht leer |
| 57, 105 | klarer Wert | beim zweiten Schließen richtig vorgedrückt |
| 95 | ACR 3, BI-RADS 2 | **blieb leer** |
| 117 | ACR 1, BI-RADS 1 | **blieb leer** |

Vier von fünf hatten also einen klaren Wert, bei zweien musste der Arzt selbst drücken. rg: seit 18.12. keine Mammo als Erstbefunder,
daher noch keine Protokollzeile.

## 4. Für wen es gilt
Schalter `birads_vorbelegen.txt`: `kp us_gleich`, `rg us_gleich` (Georg 24.12.), `alle` (Peter 23.12.); nicht verändert. Bei allen
anderen Ärzten liest der Wächter nur mit: nie Senf, IB Lab, Warnfenster, Fokus oder Zwischenablage. Ausschalten: `SM_BIRADS = aus`
in `X:\KaiScribe\Programm\config.ini` oder sofort `X:\KaiScribe\Bruecke\birads_vorbelegen_aus.txt`.

| Arzt-Kürzel | Erstbefunde seit 25.10. | davon SpeechMagic-Diktat | Vorbelegung |
|---|---|---|---|
| kp, rg | 649, 386 | – | ACR, Mammo-Knopf; Sono-Knopf nach `us_gleich` |
| ben17r | 56 | 47 | bei 27 lesbar |
| ben17k | 39 | 31 | bei 22 lesbar |
| ben32r | 18 | 12 | bei 8 lesbar |
| ben13k | 53 | 42 | **bei keinem**: im Diktat ist kein Abschnitt „Ergebnis“ erkennbar |
| ben13r | 11 | 1 | **bei keinem**, gleicher Grund |
| ben13, ben17 | 79, 20 | 0 gefunden | zuletzt 30.10. bzw. 29.10.; nicht prüfbar |

- Nachgerechnet an den 57 lesbaren: ACR immer richtig; Mammo-Knopf 2× anders als gespeichert (ben32r, Mammo+Sono: diktiert
  Gesamt 2, gespeichert Mammo 1 / Sono 2). Der Sono-Knopf bleibt bei diesen Ärzten frei.
- Sie arbeiten an CASWS08, CASWS10 und RAKCLIENT04. Wächter und Brücke sind dort vorhanden. Titel wie „ben17k“ werden erkannt.
- Bis 3.35.82 eingespielt ist, wird bei den anderen Ärzten nichts gelesen und nichts vorgedrückt.
- **Zweitbefund:** Windows-Test mit rg, ben13, ben13k, ben17, ben17k, ben32r: nichts gedrückt, auch nicht mit Auto-Ok.
- Georg, Nachrechnung seit 1.11. mit Sono-Knopf: 315 statt 243 Felder richtig, falsch unverändert 4 (3 Fälle).

## 5. Prüfungen
- KaiScribe: neuer Test `test_sm_birads_letzter_text.py` (je 180 Zeitpunkte für kp, rg, ben17k) und alle SpeechMagic-Tests grün.
- Brücke: 109 Tests grün; Windows-Test an der Fenster-Attrappe (VM) 26 von 26 grün.
- GitHub „Tests“ zu 3.35.82 war einmal rot: `test_nur_befund_exe_ui.py` griff eine Datei, die gerade geschrieben wurde (Testfehler,
  nicht das Programm). Test berichtigt, danach grün. „Windows UI-Test (EXE)“ zu 3.35.82 grün.
- `test_ibl_altfall.py` ist hier rot, auch ohne diese Änderung.
- Die Freigabeprüfung 3.35.82 am Mac wartet auf die von 3.35.81 und wird im Folgeauftrag ausgewertet.

- Skill-Texte (cas-mammo-doppelbefundung.md, sm-senf-waechter.md) am Mac ergänzt (Commit 0aba9f0, dort noch nicht gepusht). Der
  Spiegel am Hetzner hat sie noch nicht; bei einer Bearbeitung dort zuerst die Fassung vom Mac übernehmen.

## 6. Rückweg
- Brücke: `x_tauschen.py zurueck` (Sicherung `X:\_Archiv\birads_sm_live_20261224-144512`, Fassung 1.1.4).
- KaiScribe: noch nichts getauscht; später 3.35.81 zurücktauschen.
- Arbeitsdateien: `~/cj/work/birads-letzter-text/`.

## Teil 2: 3.35.82 eingespielt und abgenommen (24.12.2026, Folgeauftrag n2-einspielen)
- Voraussetzung: 3.35.81 abgenommen (kp und rg grün). Freigabe 3.35.82 grün, Beleg in `docs/freigabe/`. „Windows UI-Test (EXE)“ zu
  8cafe98 grün; „Tests“ dort rot nur durch die bekannte Testdatei-Kollision, im Folge-Commit 265c116 (gleicher Programmcode) grün.
- Tausch auf X: 17:19 (sha `81cca5f4d142`), Sicherung `KaiScribe.exe.vor3.35.82-20261224-171951.alt`. Wegen der Zeitsperre des
  Skripts (Donnerstag) mit `--trotzdem`; der Auftrag gibt 24.–27.12. frei.
- **Störung am Büro-PC 17:19–17:33:** Fehlerfenster „Could not load PyInstaller's embedded PKG archive“, rund jede Minute, kein
  Wächter. CASWS14 las die neue EXE nur bis zur Länge der alten (58020319 statt 58031287 Bytes); VM und Server lasen richtig.
  Kein Offline-Cache. Behoben, indem das alte KaiScribe-Fenster (3.35.80) normal geschlossen und neu gestartet wurde; danach sofort
  vollständig lesbar. Ursache damit sehr wahrscheinlich, aber nicht bewiesen. Karte #933 und der Auftrag für 3.35.83 sind ergänzt.
- Startzeile 17:34:12: Wächter 3.35.82 auf CASWS14, „BI-RADS mitlesen alle“.
- Kurztest 451898 im echten SpeechMagic-Fenster, Zahl 0,2 s vor „Fertig stellen“ ergänzt:

| Kürzel | Zahl in der Ablage | alter_ms |
|---|---|---|
| kp | ja („BIRADS 1“) | 117 |
| rg | ja („BIRADS 1“) | 461 |

- Nicht geprüft: das Vordrücken in CAS. Am Büro-PC fehlt das Brücken-Skript unter `C:\` (Log „Brücken-Skript fehlt“, auch schon
  vor dem Tausch), daher keine Zeile in `birads_CASWS14.jsonl`. Ein drittes Kürzel nicht am PC probiert (nur mit dem Profil eines
  echten Benutzers möglich); dafür gilt der Windows-Test aus Teil 1.
- Nie vidiert, RDP getrennt, `config.ini` und Schalter unverändert, kein Rechner neu gestartet. CASWS08, CASWS10 und RAKCLIENT04
  waren aus; dort gilt 3.35.82 ab dem nächsten CAS-Start.
- Rückweg: `VM_SSH_HOST=dexa-vm-admin python3 tools/buero/vm_tausch_hetzner.py zurueck --trotzdem` (auf 3.35.81), danach am
  Büro-PC das KaiScribe-Fenster neu starten. Skripte: `~/cj/work/birads-letzter-text/abn82/`.

## Teil 3: erste echte Fälle (28.12.2026, nur gelesen)
**Versionen:** Wächter 3.35.84 mit „BI-RADS mitlesen alle“ läuft auf allen vier PCs (CASWS08, CASWS10, RAKCLIENT04 seit 28.12. früh,
CASWS14 seit 24.12.). Vorbelegung auf X: 1.1.6 (nicht 1.1.5, Stand 24.12. 15:49); belegt gelaufen an CASWS08.
Für CASWS10 und RAKCLIENT04 gibt es noch keine Protokollzeile mit 1.1.6, weil dort niemand Mammo diktiert hat.

**Wer hat befundet?** Laut CAS am 28.12. nur ben17 (28 Erstbefunde, alle an CASWS08; 79 Zweitbefunde). kp zuletzt am 23.12.,
rg und die übrigen Ärzte seit dem Tausch gar nicht. Für sie gibt es daher **noch keinen Fall**; das ist kein Fehlerbeleg.

**ben17: 30 Mammo-Diktate, davon 28 mit Eintrag im CAS-Mammafenster**

| Feld | vorgedrückt | wie in CAS gespeichert | falsch |
|---|---|---|---|
| Mammo-Knopf | 21 | 21 | 0 |
| ACR | 12 | 12 | 0 |
| Sono-Knopf (reine Sonographie, diktiert „Sono BIRADS 3“) | 1 | 1 | 0 |

Damit der Vergleich nicht nur zeigt, dass der Arzt den Vorschlag stehen ließ, wurden alle Werte auch gegen den endgültigen Text in der
SpeechMagic-Datei geprüft: 30 von 30 gleich gelesen, also ging beim Schließen nichts verloren.

Ganz ohne Vorbelegung blieben 8 Diktate:

| Anzahl | Grund |
|---|---|
| 2 | BI-RADS 3 bei Mammo+Sono ohne Zuordnung (gespeichert einmal 3/3, einmal 2/3: zu Recht offen) |
| 1 | „Biopsie“ im Ergebnis, Arzt entscheidet |
| 1 | zwei verschiedene Werte im Text (3, später Rückstufung 2) |
| 1 | SpeechMagic schrieb „BIRADS Seide“ statt „zwei“; wird nicht geraten |
| 1 | Arzt bediente das Fenster schon |
| 2 | kein BI-RADS im Text, auch kein Eintrag im Mammafenster |

- ACR blieb bei 9 der 21 Mammo-Fälle offen: 4× hat SpeechMagic „ACR“ verstümmelt („A 22“, „C2“, „A 23“), 5× bediente der Arzt das
  Fenster schon (dann drückt die Software absichtlich nicht weiter).
- Sono-Knopf: bei Mammo+Sono nie gedrückt. Nur bei BI-RADS 1 darf er es nach der Regel (Gesamt 1 heißt beide 1); in den 3 Fällen kam
  der Arzt zuvor.
- Alter der letzten Lesung: Median 327 ms, größtes 506 ms, kein „unsicher“. Das ist mehr als die rund 100 ms der Messung am Büro-PC.
  Eine Zahl, die erst in der letzten halben Sekunde kommt, könnte also fehlen; in den 30 Fällen kam das nicht vor.
- rakscribe.log: alle 30 „nur mitgelesen“; kein Senf, kein IB Lab, keine andere Einfügung.
- Zweitbefund: 79 bei ben17, dazu keine einzige Protokollzeile, also nichts vorgedrückt.
- 1.1.6-Regel „letzte Angabe im Text“: griff 4×, 3× vorgedrückt und richtig, 1× BI-RADS 3 ohne Zuordnung.

**Offen:** An CASWS14 fehlt das Brücken-Skript unter `C:\KaiScribe\Py` („Brücken-Skript fehlt“, 24.12.; nur Testfälle). RaK-Start richtet
KaiScribe dort nicht ein. Solange das so ist, wird an diesem PC nichts vorgedrückt. Seit 21.12. ist dort kein echtes Mammo-Diktat im
BI-RADS-Protokoll.

Nichts geändert, kein Rückweg nötig. Zweite und letzte Kontrolle für kp, rg und die übrigen Ärzte: `…-n4-kontrolle`, ab 04.01.2027 20:30.
Skripte und Ausgaben: `~/cj/work/birads-letzter-text/k3_2812/`.

## Abschluss
Erster Praxistag 28.12.: ben17 mit 30 Diktaten, 34 Werte vorgedrückt, alle richtig, keiner falsch. Im Zweifel blieb das Feld leer.
Peter, Georg und die anderen Ärzte hatten seit dem Umstellen noch keine Mammo, daher noch kein Fall.
Bei keinem Zweitbefund wurde etwas vorgedrückt, und es wurde nirgends sonst Text eingefügt.
Nächste Kontrolle am 4. Jänner abends.
