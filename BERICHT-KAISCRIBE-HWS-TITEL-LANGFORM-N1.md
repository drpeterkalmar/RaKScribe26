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
