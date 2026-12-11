# Bericht kaiscribe-hws-titel-langform-n1: Wirbelsäulen-Titel immer Langform (3.35.7)

Do 10.12.2026, 21:25–22:45. Peters Go (DM ~20:30): HWS-Kurzform (W47) zurücknehmen, W48 LWS/BWS verworfen (#607).

## Geändert (main 86034ca, Werkzeug-Fix c783b4c)
- `source_code/befund_regeln.py` + `web_app/src/befundRegeln.ts`: `WS_KURZ` HWS/LWS/BWS alle `aktiv: False`, Kommentar wie im
  Brief („W47 … zurückgenommen, W48 … verworfen – Titel immer Langform. Kürzungen im Endbrief sind Bequemlichkeit, kein
  Lernsignal.“). Mechanik bleibt, nichts sonst am Titel-/Vorlagen-Code.
- Fixtures `lernen_w47` (Fall 1 jetzt „Halswirbelsäule in 2 Ebenen“, Doku neu) und `georg_2011` RH 81 (Eingabe Langform,
  W47 hatte gekürzt) – PY und TS, „zweimal gleich“ bleibt.
- Regel-Register `lernen-w47-hws-titel`: Titel Langform, Quelle „Peter 10.12.2026 zurückgenommen (W48 #607)“, Datum 2026-12-10,
  Prüfwort `"aktiv": False` für HWS und BWS (PY + TS). `test_regel_register.py`: Regel ist jetzt Pflicht, dazu eine
  Verhaltensprüfung (HWS/LWS/BWS diktiert → Titel Langform; WS_KURZ alle aus). Gegenprobe: Schalter HWS an → 3 Prüfungen rot.
- `test_cas_leistungen.py` (RH 97, Funktions-Schleife, Befund aus Text, CAS-Bestätigung) und `tools/buero/abend_abnahme.py`
  (W0/W1 prüfen jetzt Langform) angepasst. Übrige Treffer von „HWS in 2 Ebenen“ im Repo sind keine W47-Folgen und bleiben:
  Eingaben/Diktate in Tests, Regel 4c (Eingabe „HWS beidseits …“ → „HWS …“), Kopf-Beispiel `cas_vorlagen.py`, alte Berichte.

## Prüfungen
- Alle 91 Python-Gates aus test.yml grün (venv mit tkinter, 3 Portionen); TS-Fixtures 520/520.
- CI auf 86034ca: Tests, Build Windows EXE, Windows UI-Test (EXE), Pages – alle grün.
- Release **3.35.7**: KaiScribe.exe 57 044 172 B, SHA256 `babd5562c882f998e19d4a70654665e49322e6e6f141715e8a7bbbac99568c9e`.

## Abnahme 451898 (Gast-Kopie 3.35.7, 22:02–22:17)
| Fall | Diktat | Weg | Titel |
|---|---|---|---|
| W0 (RH184) | „HWS in zwei Ebenen. Unauffällig.“ | Bypass, kein KI-Aufruf | Halswirbelsäule in 2 Ebenen |
| W1 (RH185) | „HWS in zwei Ebenen. Osteochondrose C5/6.“ | KI (sonnet-5-5, 4,3 s) | Halswirbelsäule in 2 Ebenen |
| W2 (RH186) | „Halswirbelsäule in zwei Ebenen. …“ | KI (3,5 s) | Halswirbelsäule in 2 Ebenen |
- Die Schlusszeile war formal rot, nur weil mein Titelvergleich in `abend_abnahme.py` das „## “ mitnahm. Behoben (c783b4c),
  lokal nachgeprüft: Langform ja, Kurzform nein. Inhalt 3/3 richtig.
- 3/3 storniert (strecke.py hing an „fremde RDP-Sitzung hermes-standby“, storno.ps1 direkt mit PatNr-Prüfung), 0 vidiert,
  Live-PIDs unverändert.

## Eingespielt (22:33–22:38)
- `kaiscribe_x_tauschen.ps1` 2.1 `-Schritt exe -Tag 3.35.7`, Ruhe 25,7 min, ohne `-Trotzdem`: X:\KaiScribe\Programm\KaiScribe.exe
  = babd5562c882 (dieselbe Datei wie in der Abnahme). Rückweg: `KaiScribe.exe.vor3.35.7-20261210-223414.alt` (= 3.35.6, 6c827122e6bd).
- Fenster „KaiScribe 3.35.7 – Kompakt“, Wächter 3.35.7 (pid 43052) + Wachhund (26036) je 1 Paar, RL 0 Fehler.
  CASWS08/10/RAKCLIENT04 waren aus (v3.35.5), stellen beim nächsten Start um.
- GitHub-Release 3.35.7 ist „Latest“.

Arbeitsdateien: `~/cj/work/kaiscribe-hws-titel-langform-n1/` (a1/t2 Aufträge + Ausgaben, gates.sh, version.sh, gh.py, rel.py).

## Offen
- Live-Beleg am nächsten Ordi-Tag (nur lesen): Folgejob `kaiscribe-hws-titel-langform-n1-kontrolle`, frühestens Fr 11.12. 12:00,
  Brief `FOLGEJOB-KAISCRIBE-HWS-TITEL-LANGFORM-N1-KONTROLLE.md`.
- Hinweis: `strecke.py storno` wartet weiter auf eine nicht verbundene hermes-standby-Sitzung (bekannt, Karte #493).

## Abschluss
KaiScribe 3.35.7 ist eingespielt (Do 10.12., 22:34, Büro-PC; die anderen PCs stellen beim nächsten Start um).
Diktiertes „HWS“ gibt jetzt wieder den Titel „Halswirbelsäule in 2 Ebenen“, wie bei LWS und BWS.
Testpatient grün: 3 von 3 Läufen mit Langform, ohne KI (Normalbefund) und mit KI. Alles storniert, nichts vidiert.
Live-Beleg am echten Befund folgt Freitag ab 12:00.

## Nachtrag Live-Beleg (Fr 11.12.2026 12:02–12:05, nur lesen, Job kaiscribe-hws-titel-langform-n1-kontrolle)
- Alle 4 PCs laufen mit 3.35.7 (Lebenszeichen 12:04): CASWS08, CASWS10, CASWS14, RAKCLIENT04. X:\KaiScribe\Programm\KaiScribe.exe
  = 57 044 172 B, SHA babd5562c882.
- **Kein Live-Fall:** In `\\casmed\speech$\diktate` gibt es am 11.12. keine `.rakscribe.txt`. Die jüngste ist vom 10.12. 22:08, also
  vor dem Tausch (Gast-Abnahme), und hat die Titelzeile `## Halswirbelsäule in 2 Ebenen`. Vortage: 1–4 Ablagen je Tag.
- Wirbelsäulen-Fälle 11.12. laut DB (nur SELECT): 15, davon 4 mit HWS-Leistung (RH008, RH024, RH063, RH076). 13 Fälle haben Status U
  und noch kein Diktat. 2 (RH049, RH079, beide nur LWS) wurden per SpeechMagic von einem anderen Arzt diktiert, ohne KaiScribe-Ablage.
  RL am 11.12.: 18 Zeilen (nur Wächter-Starts), 0 `[INIT]`, 0 `[KI]`, 0 `[BYPASS]`, 0 Zeilen mit einer der 15 Nummern.
  Passt zum Befund der SM-Kontrolle von heute: kp/rg haben heute nicht mit KaiScribe diktiert.
- Gut zu wissen: Die `.rakscribe.txt` enthält nur das Befund-Markdown (Titel/Befund/Ergebnis), kein Diktat und keine Metadaten. Ob „HWS“
  diktiert wurde, lässt sich daraus nicht ablesen, dafür braucht es RL, `.srr` oder den Verlauf am PC. An CASWS14 erscheint jeder
  KaiScribe-Prozess doppelt. Das liegt am Entpacken der EXE (Eltern- und Kindprozess), es ist kein Doppelstart.
- Punkt 4 des Briefs: einmaliger zweiter Versuch `kaiscribe-hws-titel-langform-n1-kontrolle2` ist eingereiht (Ordi, nur lesen, ab Mo 14.12.
  12:00), Brief `FOLGEJOB-KAISCRIBE-HWS-TITEL-LANGFORM-N1-KONTROLLE2.md`. Gibt es wieder keinen Fall, bleibt es bei der Notiz „kein Fall“.
  Dann ist die Abnahme am Testpatienten der Beleg.
- Lese-Auftrag und Antwort: `~/cj/work/kaiscribe-hws-titel-langform-n1-kontrolle/` (k1_auftrag.txt, k1_out.txt).

## Abschluss (Live-Beleg 11.12.)
Heute gab es noch keinen echten HWS-Befund aus KaiScribe: kp und rg haben bis 12 Uhr nicht damit diktiert (0 Ablagen).
Alle 4 PCs laufen mit 3.35.7. Die letzte Ablage (Testpatient, gestern) hat den Titel „Halswirbelsäule in 2 Ebenen“.
Ein zweiter Versuch ist für Montag, 14.12., ab 12 Uhr eingeplant.
Dein Handgriff: keiner.
