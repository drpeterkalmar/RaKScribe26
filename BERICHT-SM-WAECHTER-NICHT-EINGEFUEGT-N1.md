# sm-waechter-nicht-eingefuegt-n1 – Senf öfter wirklich ins SpeechMagic (KaiScribe @@VERSION@@)

## Abschluss
Ursache: Das Einfügen verpufft zufällig, etwa bei jedem zweiten ersten Versuch (Zwischenablage kurz belegt, noch nicht live belegt). Am Inhalt und an der Pause lag es nicht. Heute: 33 Diktate sofort drin, 25 erst beim 2. bis 4. Versuch, 5 aufgegeben.
Version: KaiScribe @@VERSION@@. Bis zu 4 sofortige Wiederholungen, dann bis zu 10 Versuche über etwa 5 min. Nachkontrolle nach 10 und 30 s, neu eingefügt nur wenn SpeechMagic neu geladen hat. Der Grund jedes Fehlschlags steht im Log.
Live: nein. Kommt mit dem Tausch #531 am Abend, wenn bis dahin gebaut und abgenommen.

## Befund (Log X:\KaiScribe\Programm\rakscribe.log, nur [SM]-Zeilen 01.12., über den VM-Task „RaK Diag Senf“)
- 138 Diktate mit [SM]-Zeilen. Bei 69 wurde eingefügt: 33 gleich beim ersten Versuch drin, 36 mit gescheitertem ersten Versuch.
  Davon wurden 25 später doch eingefügt und 5 nach allen Versuchen aufgegeben (RH 039, 120, 121, 159, 168). 6 wurden vor dem nächsten Versuch geschlossen.
- Alle Fehlschläge melden „NICHT eingefügt (nicht im Text)“ ohne Fehlergrund. WM_PASTE kam also an, aber der Text blieb unverändert.
  Beim Schließen stand nie ein Senf-Rahmen im Diktat: Es landete wirklich nichts (keine Doppelten).
- Die Fehlschläge treffen zufällig einzelne Versuche, nicht einzelne Diktate. Gleicher Senf, gleiches Feld: Versuch 1 scheitert,
  Versuch 2 oder 3 klappt (RH 023, 050, 062 …), auch ganz ohne Sprechen dazwischen (RH 062: 3 Versuche in 8 s, der dritte klappt).
  Peak und Feldruhe unterscheiden geglückte und gescheiterte Versuche nicht (Median 0,013 gegen 0,016, gleich viele mit „Feld ≤ 3 s“).
  Das neue opus_senf ab 14:08 änderte nichts (ca. 1 aufgegeben je Stunde, vorher wie nachher).
- So ein Muster entsteht, wenn WM_PASTE still verpufft. RichEdit fügt nichts ein, wenn es die Zwischenablage nicht öffnen kann. Gleich
  nach unserem Setzen lesen andere Programme sie (Zwischenablage-Verlauf, RIS, Fernwartung), siehe auch clipboard_win.py
  (Gutachten 05.10.). Das wurde schon für Strg+V ins RIS behoben, für den SM-Wächter fehlte es.
  Möglich ist auch ein kurz schreibgeschütztes Feld. Live prüfen ließ sich beides heute nicht: Am Büro-PC war kein SpeechMagic-Fenster
  offen, und an die Arzt-PCs kommen wir nicht heran.
  Deshalb schreibt der Wächter ab @@VERSION@@ bei jedem Fehlschlag den Grund ins Log: „Zwischenablage belegt von <exe>“, „Feld
  schreibgeschützt“ oder „4× ohne Wirkung, Zwischenablage frei, Feld beschreibbar“. Wird er trotzdem nach dem 2. bis 4. Einfügen fertig,
  steht im Log „eingefügt (beim n. Einfügen)“. Das ist der Beleg für die Zwischenablage.

## Änderung (source_code/sm_einfuegen.py)
- `Win32.einfuegen`: Bewirkt ein Einfügen nichts und ist das Feld schreibgeschützt (ES_READONLY), meldet er „Feld schreibgeschützt“; als
  Versuch zählt das nicht. Vor jedem WM_PASTE wartet er höchstens 0,3 s, bis die Zwischenablage frei ist. Danach vergleicht er den
  ganzen Fenstertext. Ist er unverändert, folgt nach 0,15, 0,3 und 0,6 s erneut ein WM_PASTE. Ist der Text nicht lesbar, folgt kein
  zweites WM_PASTE, also nie doppelt. Hat ein anderes Programm die Zwischenablage neu belegt, setzt er den Text neu.
  `einfuegen_vor` wartet ebenso auf eine freie Zwischenablage.
- Wächter: `VERSUCHE` 3 → 10, Abstände 2/4/8/15/30/60 s (dann 60 s), zusammen etwa 5 min, solange das Diktat offen ist. Danach
  „aufgegeben; beim nächsten Öffnen erneut“ wie bisher.
- Nachkontrollen nach 10 s und 30 s (`NACHKONTROLLEN_S`), die das Einfügen nicht blockieren:
  - steht drin → Log „Kontrolle nach 10 s – steht drin“
  - teilweise weg oder Rahmen ohne Inhalt → „bearbeitet“, nichts nachgelegt
  - ganz weg und der Text **genau** wie vor dem Einfügen → „SpeechMagic hat neu geladen“, in der nächsten Pause erneut
  - ganz weg und das Diktat sonst verändert → „vom Arzt gelöscht?“, nichts nachgelegt
  Grenze: Löscht der Arzt den Senf-Block samt dem Zeilenumbruch davor genau so, dass der alte Text übrig bleibt, und das binnen 30 s,
  kommt er einmal wieder.
- Die Log-Zählung „Kontrolle nach 3 s – steht drin“ bleibt gleich. Bei Fehlschlägen heißt es jetzt „Versuch n/10“ statt „n/3“.
  👉 Skill-Referenz rakscribe26-pipeline/references/sm-senf-waechter.md („bis 3 Versuche“, „Versuch n/3“) beim nächsten Mac-Lauf
  anpassen. Der Spiegel hier ist nur lesbar.

## Tests
`tests/offline/test_sm_einfuegen.py`, Teil 5 (neu, 16 Prüfungen):
- wachsende Abstände: 4 Fehlschläge, der 5. Versuch klappt, Senf genau einmal drin
- Neuladen nach 10 s bzw. 30 s → einmal neu eingefügt
- Arzt löscht und schreibt weiter, streicht einen Teil oder übernimmt → nichts doppelt
- gesperrtes Feld → kein „aufgegeben“
- Win32-Attrappe: 2× verpufft und dann geklappt; immer verpufft → Grund im Log; schreibgeschützt; Zwischenablage zwischendurch ersetzt
Alte Erwartungen „n/3“ auf `M.VERSUCHE` umgestellt. Mit tkinter-venv sind alle offline-Gates grün, bis auf test_testkosten und
test_ibl_nur_auffaellig. Die sind auf main genauso rot (Kanban #578).

## Ausrollen
Nicht gebaut, nicht eingespielt (Ordi-Zeit; Tausch #531 wartet auf Peters Go). Ziel des Tauschs jetzt @@VERSION@@, falls bis dahin
gebaut und abgenommen: Nachtrag 4 in `FOLGEJOB-KAISCRIBE-LEKTOR-TAUSCH-N3.md`, Bau und Abnahme in
`FOLGEJOB-KAISCRIBE-SENF-JE-UNTERSUCHUNG-N1-EINSPIELEN.md` (Punkt 2.h).
Arbeitsdateien: `~/cj/work/sm-waechter-nicht-eingefuegt-n1/` (diag_sm.ps1, sm.txt = maskierte [SM]-Zeilen 01.12.).
