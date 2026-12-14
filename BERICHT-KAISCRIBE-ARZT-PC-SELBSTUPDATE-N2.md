# Bericht kaiscribe-arzt-pc-selbstupdate-n2 (15.12.2026, 00:40–01:05)

Folgejob von N1 (RaK-Start 1.9 zieht die KaiScribe-Brücke beim CAS-Start selbst nach). Büro-PC CASWS14 ist aus (Nachtrag 12.12.),
darum lief alles über die Automaten-VM (nur lesen). Arbeitsdateien: `~/cj/work/kaiscribe-arzt-pc-selbstupdate-n2/`
(`lage2_vm.py`/`lage2.txt` = Stand je PC, `log2_vm.py`/`log2.txt` = bruecke.log-Zählung 14./15.12.).

## 1. Versionsstand je Arzt-PC (RaK-Start-Protokoll `X:\RaK-Start\protokoll`, Mo 14.12.)
X:-Fassung der Brücke: **2.5.42** (`X:\KaiScribe\Py\…\bruecke.py`).

| PC | erster CAS-Start 14.12. | Zeile | später |
|---|---|---|---|
| CASWS08 (cas) | 07:25:34 | `kaiscribe=aktualisiert 2.5.27->2.5.42 (diktat) … kaiscribe_einrichten=ok` | 07:56 `schon 2.5.42` |
| CASWS10 (cas, Peter) | 07:24:16 | `kaiscribe=aktualisiert 2.5.40->2.5.42 (diktat) … kaiscribe_einrichten=ok` | 08:02 `schon 2.5.42` |
| RAKCLIENT04 (plaza, Georg) | 07:25:39 | `kaiscribe=aktualisiert 2.5.40->2.5.42 (diktat) … kaiscribe_einrichten=ok` | 14:04 `schon 2.5.42` |

Kein `fehler`/`gesperrt`/`zurueck` → nichts zu beheben, keine Karte. CASWS08 stand vorher sogar auf 2.5.27 (nicht 2.5.40 wie im N1-Bericht).
CASWS14 (Nie-Liste, aus) und CASWS15 (`kaiscribe=nicht eingerichtet`) wie vorgesehen unberührt.

## Morgen-Check
- Lief 14.12. 07:45 und 08:15 (still, alles grün) – **aber ohne Brücken-Abschnitt**: Der Cron nutzt die Kopie in
  `~/cj/work/kaiscribe-morgencheck/prog/`, und die stand noch auf dem 07.12.; N1 hatte den neuen Teil nur ins Repo gebracht.
- **Behoben 15.12. 00:55**: `tools/waechter_morgencheck.py`, `_cron.sh`, `vm/x_lauf_hetzner.py`, `vm/waechter_morgencheck_vm.py`
  nach `prog/` kopiert (Sicherungen `*.vor_bruecke_1512`), VM-Leseteil + `x_lauf_huelle.ps1` nach `dexa-rakauto:C:\RaK\einrichtung\frogdiag\`.
  crontab unverändert (Zeilen waren schon richtig). Test `tests/offline/test_bruecke_stand.py` ALLE GRÜN.
- Probe (ohne Senden, `--jetzt 2026-12-14T08:15`): `bruecke X 2.5.42: CASWS08 ? [schon 2.5.42] ok, CASWS10 2.5.42 [schon 2.5.42] ok, RAKCLIENT04 2.5.35 [schon 2.5.42] ok`.
  (Die Wächter-Zeile meldete in der Probe „fehlt“, weil nachts kein Lebenszeichen frisch ist – kein Fehler.)
  Ab heute 07:45 steht die Brückenzeile in `~/cj/work/kaiscribe-morgencheck/lauf.log`.
- Lehre: Bei Änderungen am Morgen-Check immer auch `tools/waechter_morgencheck_einrichten.sh` (bzw. die Kopier-Schritte) laufen lassen.

## 2. Abnahme
- **Beleg aus echtem Betrieb (CASWS10, 14.12.)**: `bruecke_CASWS10.log` 9× `[start] v2.5.42` (erste 08:07, rg, Digitales Diktat; 2 davon Prüfstarts 08:10),
  4× `[fertig]`, 0 Fehler/Traceback. Die nachgezogene Brücke läuft also im Alltag.
  CASWS08 und RAKCLIENT04: am 14.12. keine Brücken-Starts (dort wird über SpeechMagic diktiert) – Stand nur aus der RaK-Start-Zeile.
- **Testpatient-Abnahme 451898 von CASWS10: erledigt-unmöglich.** CASWS10 ist von der VM nicht erreichbar (Name nicht auflösbar,
  3389/445/5985 zu), vom Büro-PC war er es schon vorher nicht, und der Büro-PC ist aus. Keine Karte: Der echte Betrieb
  (9 Starts auf 2.5.42 ohne Fehler) belegt mehr als ein einzelnes Testdiktat. Nichts vidiert, nichts angelegt, CASWS14 nicht berührt.

## Abschluss
Alle drei Arzt-PCs haben sich die neue KaiScribe-Brücke am Montag früh selbst geholt, ohne dass jemand etwas tun musste.
CASWS08 um 07:25 (vorher 2.5.27), CASWS10 um 07:24 (vorher 2.5.40), RAKCLIENT04 um 07:25 (vorher 2.5.40). Alle laufen jetzt auf 2.5.42, der aktuellen Fassung.
An CASWS10 wurde am Montag schon mit der neuen Fassung diktiert (9 Starts), ohne Fehler.
Der tägliche Morgen-Check sieht ab heute früh auch nach dem Brücken-Stand. Dieser Teil war bisher nicht eingeschaltet, jetzt ist er nachgerüstet.
Ein eigenes Testdiktat an CASWS10 ging aus der Ferne nicht, weil der Büro-PC aus ist. Wegen der echten Diktate ist es auch nicht nötig.
