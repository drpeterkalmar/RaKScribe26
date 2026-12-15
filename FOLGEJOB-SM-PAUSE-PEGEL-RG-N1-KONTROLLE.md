# sm-pause-pegel-rg-n1-kontrolle – 1 Ordi-Tag mit 3.35.23 (Pausenerkennung rg), nur lesen + Meldung RaK Senf

Von `sm-pause-pegel-rg-n1` (Bau 15.12.2026, Teil 1). Eingespielt werden soll 3.35.23 (enthält 3.35.21) am 15.12. abends über den Nachtrag im
Job `kaiscribe-nur-befund-exe-n1-einspielen` (dort Bericht: eingespielt ja/nein, SHA, Zeile `PEGEL_STILL_rg = 0.035` in
`X:\KaiScribe\Programm\config.ini` gesetzt ja/nein). Bericht Teil 1: `docs/einspielen/sm_pause_pegel_rg_n1/BERICHT.md`.

## Vorbedingung
- Lebenszeichen `X:\KaiScribe\Daten\waechter\RAKCLIENT04-*.json` (rg) zeigt Version **3.35.23** (oder neuer) und im RL steht für
  RAKCLIENT04 eine Startzeile `[SM] Wächter-Prozess 3.35.23 gestartet (…; Stille-Schwelle 0.020, rg 0.035 + Rauschboden)`.
  Nein (nicht eingespielt / Zeile fehlt / Wächter lief nicht von selbst) → Grund feststellen, nicht melden an Georg; bei
  „nicht eingespielt“ Folgejob `sm-pause-pegel-rg-n1-einspielen` (ordi,automaten-vm, not-before nächster Abend 17:35)
  mit den Punkten aus dem Nachtrag (BERICHT Teil 1) einreihen und enden. Freitags nie auswerten (rg nicht da).

## Lesen (nur über die VM, Muster ~/cj/work/sm-diktatnummer-unklar-n2-kontrolle2/vm.sh + k3.ps1; RL = X:\KaiScribe\Programm\rakscribe.log und .log.1)
Für den Ordi-Tag (16.12., sonst der erste Mo–Do nach dem Einspielen), je Kürzel kp und rg getrennt, keine Befundtexte:
1. Diktate = `SpeechMagic-Diktat (<kürzel>) erkannt – Senf an` (je Öffnung; Nummern nur als Anzahl).
2. Eingefügt = Nummern mit `Pause erkannt … – füge ein` und danach `Kontrolle nach 3 s – steht drin` (bzw. „steht schon da“).
   Anteil eingefügt je Kürzel; Vergleich 15.12. (3.35.19, Schwelle 0,02): rg 15 Diktate, nur 3 eingefügt, 2 nie.
3. Nie eingefügt: `Diktat geschlossen, Senf fertig, aber noch nicht eingefügt` – je Fall letzte `es wird gesprochen (Peak p,
   Schwelle s, Rauschboden b)`-Zeile: Peak-Verteilung, Schwelle, Boden (zeigt, ob 0,035 noch knapp ist).
4. Schwellen aus `Pause erkannt (x s still, Peak ≤ p, Schwelle s, Rauschboden b)`: Verteilung von p, s, b je Kürzel.
5. **Pflicht-Sicherheit**: keine Einfügung mitten im Sprechen. Je Einfügung: zwischen `Pause erkannt` und dem nächsten
   Text-Wachstum ≥ RUHE_GLEICH_S (2 s) – belegbar dadurch, dass die Zeile „Feld … s unverändert“ ≥ 2,0 s nennt, und dass
   in den 3 s danach kein `NICHT eingefügt`/`nicht mehr im Text` folgt, das auf eine Änderung durch Weiterdiktieren
   deutet. Dazu je Kürzel zählen: `Pause erkannt` mit Peak ≤ p > 0,03 (Grenzfälle) – Auffälligkeiten einzeln nennen.

## Entscheidung (selbst, ohne Peter)
- rg Anteil eingefügt ≥ 80 % und keine Einfügung im Sprechen → bleibt so; Kanban-Notiz.
- rg noch < 80 % und Nicht-Eingefügte mit Peak 0,035–0,06 ohne Sprache (Boden nahe Peak) → `PEGEL_STILL_rg` in
  X:\KaiScribe\Programm\config.ini schrittweise auf 0,045 heben (Sicherung daneben, wirkt binnen 30 s, Ordi-Zeit egal:
  nur Abends/ordifrei schreiben) und Folgekontrolle einreihen.
- Hinweis auf Einfügen im Sprechen → `PEGEL_STILL_rg` zurück auf 0,02 (Zeile löschen) und Fix-Folgejob mit Belegen.

## Abschluss (≤ 3 Zeilen, geht in RaK Senf, keine Patientendaten/Befundtexte)
Beispiel: „Senf im SpeechMagic bei Georg: seit dem Update erkennt der Wächter die Diktatpause trotz Grundrauschen. 16.12.: rg
x von y Diktaten eingefügt (vorher 3 von 15), kp x von y; keine Einfügung beim Sprechen.“
Bericht als `BERICHT-SM-PAUSE-PEGEL-RG-N1-KONTROLLE.md` ins Repo (zusammenführen mit `--keine-tests`).
