# Bericht sm-runtimeerror-rg-n1 – SM-Wächter „Fehler RuntimeError – nichts eingefügt“ (rg, 17.12.2026)

## Befund (Log über die Automaten-VM gelesen, nur lesen)
- Der Wächter-Prozess 3.35.34 auf RAKCLIENT04/plaza (pid 2520) lief seit 07:27 ohne Neustart. Sein Lebenszeichen war um
  14:11 noch frisch („laeuft“). Im Absturz-Protokoll steht für den 17.12. nur der Start.
- Bis 12:12 wurde jedes Diktat eingefügt (kp und rg). Zwischen 12:15 und 13:06 gibt es keine [SM]-Zeile (Mittag).
  Um 13:06–13:07 kommt 4× „KaiScribe läuft schon – Fenster nach vorne“.
- Ab 13:08 endete jedes rg-Einfügen sofort mit RuntimeError: 10 von 10 bis 14:12, 18 rg-Diktate wurden erkannt.
  Nach 12:15 gab es kein einziges kp-Diktat. Ob kp betroffen gewesen wäre, lässt sich deshalb nicht sagen.
- Die alte EXE schrieb nur den Fehlertyp ins Log, keine Meldung und keinen Traceback. Die Ursache ist deshalb **nicht
  bewiesen**. Der Code und die Begleitumstände sprechen am stärksten für diesen Ablauf:
  - Das Einfügen ist der einzige Schritt im Takt, der jedes Mal einen neuen Thread startet (`_mit_frist`).
  - Fenster, Pegel und Lebenszeichen liefen über Threads, die schon bestanden, und arbeiteten weiter.
  - Plötzlich kam der Fehler in jedem einzelnen Fall, also ist es ein Zustand des Prozesses oder des PCs und hängt nicht
    an den Daten. Das passt zu `RuntimeError: can't start new thread`, wenn der PC keinen Speicher mehr zusagen kann
    oder Threads verloren gehen.
  - Geprüft und verworfen wurde, dass Python 3.12 im Shutdown keine Threads mehr anlegt. Am Hetzner startet ein
    Daemon-Thread auch nach dem Ende des Hauptthreads noch Threads.
  - Zwischenablage und Fokus scheiden aus. Ihre Fehler fängt `Win32` selbst ab und meldet sie als Grund
    („Zwischenablage belegt“ usw.), nie als RuntimeError.

## Umgesetzt (3.35.40, main 0cdbae4, Folgeauftrag 818dbf4)
1. Die Fehlerzeile enthält jetzt die Meldung: `Fehler RuntimeError: <Meldung, gekürzt, lange Zitate maskiert> – nichts
   eingefügt; neuer Versuch in der nächsten Pause (n/3[; k Fehler in Folge])`.
   Der Traceback kommt in `X:\KaiScribe\Programm\fehler\<PC>.log` (rotierend 4 × 512 KB). Der Kopf ist
   maschinenlesbar, dazu kommen „Wo:“ (Schritt) und „Lage:“ (Threads je Name, Hauptthread, Speicher/Zusage, Handles).
   Die Datei enthält keine Diktatnummer und keinen Text.
2. Nach einem Fehler ist das Diktat nicht mehr endgültig aus. Es gibt bis zu 3 neue Versuche, jeder wartet auf eine neue
   Pause. Erst danach wird für dieses Öffnen aufgegeben, beim nächsten Öffnen versucht der Wächter es wieder.
   Bei einem Fehler mitten im Einfügen gilt:
   - nachweislich nichts im Text: der Merker wird zurückgenommen;
   - alles im Text: gilt als eingefügt;
   - sonst bleibt es gemerkt, damit nie etwas doppelt eingefügt wird.
3. Ursache abgefangen: Kann der Wächter keinen Arbeits-Thread starten, fügt er direkt im Takt-Thread ein. Das steht einmal
   im Log und in der Fehler-Datei, die Lage ist dabei. Über Hänger wacht weiter der Herzschlag.
   Endet die Hauptschleife des Wächter-Prozesses unerwartet, steht das jetzt im Log.
4. Melder: Hetzner-crontab `# kaiscribe-fehlermelder` (Mo–Fr alle 20 min 07:00–18:40, eingerichtet und gegen das echte X:
   geprüft: „Ordner fehler noch nicht da – still“).
   - Bei ≥ 3 Fehlern in Folge an einem PC: 1 Zeile in RaK Senf (-5421112142), einmal je PC und Tag.
   - Nie 23–06:30, nicht an ordifreien Tagen, keine Patientendaten.
   - Skripte: `tools/sm_fehler_melder.py`, `tools/vm/sm_fehler_melder_vm.py`. Kopie in `~/cj/work/kaiscribe-fehlermelder/prog`.
   - Rückweg: `tools/sm_fehler_melder_einrichten.sh zurueck`.
5. Tests: `test_sm_runtimeerror.py` (28 Prüfungen) und `test_sm_fehler_melder.py` (15 Prüfungen) sind neu und in der CI.
   Alle SM-Gates sind grün, dazu test_sm_waechter_bleibt, test_import und test_version_sync (über die tk-Attrappe) sowie
   test_bruecke_stand und test_autostart_ueberall.
   Der Skill-Nachtrag liegt in `docs/einspielen/sm_runtimeerror_rg_n1/SKILL-NACHTRAG.md`. Der Spiegel `~/.hermes` ist hier
   nur lesbar, deshalb trägt ihn der nächste Mac-Lauf ein.

## Einspielen
Folgeauftrag `sm-runtimeerror-rg-n1-einspielen` ist eingereiht (Ordi exklusiv, frühestens 17:30). Er tauscht 3.35.40 mit
Sicherung und Rückweg (`vm_tausch.py`) und belegt die Startzeile von RAKCLIENT04. Dann folgt die Abnahme mit 451898,
am Fr 18.12. die Kontrolle. 3.35.40 enthält 3.35.39, deshalb nimmt der 20:15-Auftrag dann nur noch ab.
Arbeitsdateien: `~/cj/work/sm-runtimeerror-rg-n1/` (Leseskript VM, Test-Gate, Logauszug ohne Nummern).

## Offen
- Die Ursache ist erst mit dem ersten echten Traceback bzw. der Zeile „Arbeits-Thread nicht startbar“ bewiesen.
- Bis zum Tausch bekommt Georg auf RAKCLIENT04 weiter keinen Senf. Der PC ist vom Server aus nicht erreichbar, und
  einen Wächter-Neustart dort gibt es nur über den EXE-Tausch oder eine Neuanmeldung.

## Abschluss
Georgs Senf-Ausfall seit 13:08 (RAKCLIENT04) kam vom Senf-Wächter: 10 von 10 Einfügungen sind am selben Fehler gescheitert.
Die genaue Ursache ist noch nicht belegt, weil die alte Version den Fehler nicht genau mitgeschrieben hat.
Die neue Version 3.35.40 schreibt den Fehler jetzt genau mit und versucht es danach bis zu 3× erneut, statt aufzugeben.
Den wahrscheinlichsten Grund fängt sie ab und fügt trotzdem ein.
Ab heute 17:30 wird sie eingespielt. Bei 3 Fehlern in Folge an einem PC kommt eine Zeile hier in RaK Senf.
