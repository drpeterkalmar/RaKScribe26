# sm-runtimeerror-rg-n1-einspielen – KaiScribe 3.35.40 (SM-Wächter nach Fehler) einspielen und abnehmen

Folge von `sm-runtimeerror-rg-n1` (Bau am Hetzner, dort keine EXE/kein Browser). RaKScribe26 main **3.35.40** (0cdbae4)
enthält 3.35.39 (senf-sm-ibl-block-doppelt-n1) und 3.35.38. Ist auf X: schon eine Version ≥ 3.35.40: nicht noch einmal
tauschen, nur Abnahme. Ist main inzwischen höher: die aktuelle main-Version nehmen, nie zurück. Läuft der Folgeauftrag
`senf-sm-ibl-block-doppelt-n1-einspielen` (3.35.39, ab 20:15) danach, findet er ≥ 3.35.39 vor und nimmt nur noch ab.
Nicht mit #783 (3.35.16/17) mischen.

**ZEIT:** Georg meldete den Fehler (bekommt seit 13:08 keinen Senf) → Tausch ab **17:30** (Do 17.12.), nie während eines
Diktats (laufende Aufnahme/offenes Wächter-Diktat im Log prüfen), mit Sicherung + Rückweg (`vm_tausch.py exe`, Rückweg
`vm_tausch.py zurueck`). Der Wächter muss morgen früh von selbst laufen (Autostart wie bisher, Morgen-Check 07:45).

## Was 3.35.40 ändert (Live 17.12.: RAKCLIENT04/plaza, rg ab 13:08 10 von 10 „Fehler RuntimeError – nichts eingefügt“)
1. Log: `Fehler RuntimeError: <Meldung> – nichts eingefügt; neuer Versuch in der nächsten Pause (n/3)`; Traceback + Lage
   (Threads, Hauptthread, Speicher/Zusage des PCs) in `X:\KaiScribe\Programm\fehler\<PC>.log`.
2. Kein Endgültig-Aus mehr: bis zu 3 neue Versuche je Öffnen, erst dann aufgegeben (nächstes Öffnen erneut).
3. Wahrscheinliche Ursache: jedes Einfügen startet einen Arbeits-Thread mit Frist; RuntimeError = „can't start new
   thread“ (Thread-Start scheiterte). Ab 3.35.40 fügt der Wächter dann direkt ein (`Arbeits-Thread nicht startbar … –
   füge ohne Frist direkt ein`). Beweis steht noch aus (alte EXE loggte nur den Typ).
4. Melder läuft schon (Hetzner-crontab `# kaiscribe-fehlermelder`, Mo–Fr alle 20 min): ≥ 3 Fehler in Folge an einem PC
   → 1 Zeile in RaK Senf je PC/Tag. Bis 3.35.40 live ist, still.

## Ablauf
1. Freigabe-Beleg wie üblich (`tools/uebung/freigabe.py pruefen` für 3.35.40, Release per `build-exe.yml`, Windows-UI-Test
   grün). Offline-Gates neu: `tests/offline/test_sm_runtimeerror.py`, `tests/offline/test_sm_fehler_melder.py`.
2. EXE tauschen ab 17:30 (`vm_tausch.py exe`). Danach je PC im Log `[SM] Wächter-Prozess 3.35.40 gestartet (<PC>/…`
   belegen – **besonders RAKCLIENT04/plaza**. Der dortige 3.35.34-Wächter (pid 2520, seit 07:27) muss den EXE-Wechsel
   selbst bemerken (Prüfung jede Minute, wenn kein Diktat offen ist). Kommt bis 30 min nach dem Tausch KEINE Startzeile von
   RAKCLIENT04, ist das ein Befund (Hauptschleife des alten Wächters stand – Prüfung lief nicht): ins Ergebnis schreiben,
   Kanban `--grund vorort` „RAKCLIENT04: einmal ab- und wieder anmelden (KaiScribe-Wächter startet neu)“, bis Fr 07:30.
3. Abnahme Testpatient 451898 (nie vidieren, sofort stornieren), echte Aufnahme in SpeechMagic (kp): Senf wird wie
   bisher genau einmal eingefügt (Log `Versuch 1/10 – … eingefügt`); `X:\KaiScribe\Programm\fehler\` darf leer bleiben.
4. Kontrolle Fr 18.12. ab 08:30: rg/kp-Einfügen auf RAKCLIENT04 im Log (Anzahl „eingefügt“ vs. „Fehler“). Gibt es eine
   Fehler-Datei: Kopf, Meldung, „Wo:“ und „Lage:“ lesen (über die Automaten-VM, `tools/vm/x_lauf_hetzner.py`), Ursache
   benennen; braucht es Code: Folgejob, kein Schnellschuss in der Ordi-Zeit.

## Antwort an RaK Senf
≤ 3 Zeilen, keine Patientendaten/Befundtexte: live ja/nein mit Version, was jetzt anders ist (Fehler → neuer Versuch statt
aus, Meldung bei ≥ 3 Fehlern), RAKCLIENT04 neu gestartet ja/nein.
