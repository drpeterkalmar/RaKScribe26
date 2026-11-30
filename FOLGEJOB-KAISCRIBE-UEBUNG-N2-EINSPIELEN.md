# kaiscribe-uebung-n2-einspielen – Übungsdienst 1.1.0 (Korrigieren im Browser, Handy) auf der Automaten-VM einspielen

Von `kaiscribe-uebung-n2-korrektur-browser` (30.11.2026, Bericht `BERICHT-KAISCRIBE-UEBUNG-N2.md`). Code ist auf main und
lokal geprüft (Dienst-Tests, Web 53/53, Browser-Test iPhone + PC grün). Es fehlt nur Einspielen + Live-Beleg.

> **MELDUNGSRUHE (Peter 11.11.2026):** nichts selbst an Telegram. Was nur Peter kann → `kanban.py peter …` + Zeile „👉 …“.

## Voraussetzung (sonst nicht anfangen, `not-before` neu setzen)
- Nach Ordi-Schluss (Mo–Do ab 17:30, Fr ab 13:30, Sa/So) **und** nach dem Auffrisch-Cron 702c89533711 vom 30.11. 18:05
  (Web-App auf Regelstand 3.33.5, Übungstag 27.11.). Beleg: `python3 tools/uebung/vm_uebung.py beleg` zeigt
  `TAGE …20261127…` und `WEB_STAND` ab 30.11. 18:05 (die Zeile gibt es erst mit diesem Paket – vorher reicht `TAGE`
  + `AUFGABE letzter=` nach 18:05). Läuft der Cron noch/gar nicht: nicht einspielen, später erneut.
- Automaten-VM frei (kein anderer Job an der VM, `python3 ~/.hermes/scripts/claude_job.py status`).

## Regelstand (wichtig)
Der Cron 702c89533711 baut die Übungs-Web-App bewusst auf **Regelstand 3.33.5** (= was in der Ordi live ist). main steht
bei 3.33.7+. `vm_uebung.py einspielen` baut aus dem Arbeitsstand → würde den Regelstand verschieben. Darum zuerst
nachsehen, was der Cron gebaut hat (Hermes-Cron-Ausgabe / sein Skript, Versions-Chip der Seite). Ist live in der Ordi
inzwischen dieselbe Version wie main → einfach von main einspielen. Sonst: Arbeitskopie auf dem Stand, den der Cron
genommen hat (z. B. Tag/Commit 3.33.5), dazu die n2-Dateien von main übernehmen (`tools/uebung/*`,
`web_app/src/uebung.ts`, die Übungs-Teile von `web_app/src/App.tsx` + `index.css`; App.tsx ggf. per
`git diff <n1-stand>..main -- web_app/src/App.tsx` nur die Übungs-Hunks), dort `vm_uebung.py einspielen` ausführen.
Danach muss der Versions-Chip den Regelstand zeigen, den der Cron gesetzt hat.

## Ablauf (Mac)
1. `python3 tools/uebung/vm_uebung.py lage` – Dienst läuft, Port 8555 nur durch unser serve.
2. `python3 tools/uebung/vm_uebung.py einspielen` **ohne `--konten`** (Kennwörter bleiben). Neu: das vorige Paket wird
   vorher nach `C:\RaK\kaiscribe_uebung\vorher\` gesichert.
3. `python3 tools/uebung/vm_uebung.py beleg` → `KERN 1.1.0`, `KORREKTUR_PY=True VORHER=True`, `TAGE` enthält 20261127,
   `STATUS {"dienst": "kaiscribe-uebung", "version": "1.1.0", …}`.
4. curl-Probe über den Tailscale-Namen:
   `curl -s --resolve dexa.taild969f0.ts.net:8555:<Tailnet-IP der VM> https://dexa.taild969f0.ts.net:8555/api/status`
   → version 1.1.0; `…/` liefert index.html.
5. **Live-Beleg iPhone** (Kürzel kp, Kennwort aus Vaultwarden, echter Praxis-Schlüssel, ein Fall, Claude maskiert = Cent-
   Bereich, keine STT-Kosten):
   `PRAXIS_KEY=<datei> /usr/bin/python3 tools/uebung/e2e_uebung_web.py --url "https://dexa.taild969f0.ts.net:8555/?uebung"
   --kuerzel kp --faelle 1 --start -1 --handy --kennzeichnen --tag 20261127 --resolve dexa.taild969f0.ts.net=<IP>`
   (`--kennzeichnen` = `&probe=1`: Abgabe + Korrektur sind Testeinträge). Erwartet: alle ✅ bis Korrektur gespeichert und
   Lösung in drei Stufen. Bildschirmfotos (`~/dev/RaKScribe26-work/shots_uebung/…_handy_*.png`) per vision ansehen.
   Hinweis: Der Fall gilt danach für kp als abgegeben (Lösung frei) – deshalb `--start -1` = letzter Fall der Liste;
   die RH (`ablage` in der ERGEBNIS-Zeile) im Bericht nennen.
6. `python3 tools/uebung/vm_uebung.py korrekturen` → `KORREKTUREN 0` (Probe zählt nicht); mit `--mit-probe` genau 1.
7. Übungstag 27.11. und Regelstand weiter richtig: `beleg` (TAGE), Web-App-Version im Kopf der Seite (v3.33.x wie vorher).

## Rückweg
`python3 tools/uebung/vm_uebung.py zurueck` (voriges Paket aus `vorher\`, Neustart) bzw. `vm_uebung.py aus`.

## Bericht
`BERICHT-KAISCRIBE-UEBUNG-N2.md` um „Eingespielt“ ergänzen (Zeit, beleg-Zeilen, curl, E2E-Ergebnis-Zeile, Probe-RH),
committen, `claude_job.py zusammenfuehren --test "python3 tests/offline/test_uebung.py"`.
Abschluss (≤ 4 Zeilen): live seit …, am Handy getestet (Fall bis Korrektur gespeichert), was offen ist.
