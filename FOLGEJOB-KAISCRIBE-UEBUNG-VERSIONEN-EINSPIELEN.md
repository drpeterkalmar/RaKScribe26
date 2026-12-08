# Folgejob kaiscribe-uebung-versionen-einspielen (nach kaiscribe-uebung-versionen-n1, 08.12.2026)

## Auftrag
Georg 07.12.2026 (RaK Senf): Übung mit **Versionswahl** + **automatisch aktuell**. Der Bau-Job
`kaiscribe-uebung-versionen-n1` hat Code + Tests auf main gebracht (Bericht `BERICHT-KAISCRIBE-UEBUNG-VERSIONEN-N1.md`,
Anleitung `tools/uebung/README.md` Punkte 10–11). Er lief in der Leicht-Spur (kein Bau, keine VM). Dieser Job spielt ein
und belegt live.

## Rahmen
- Nur ordifrei schreiben: Mo–Do ab 17:30 bis 06:30, Fr ab 13:30, WE. Uhrzeit mit `date` holen. Der Übungsdienst darf
  tagsüber nicht ausfallen. CAS nur SELECT. **`einspielen` OHNE `--konten`** (keine neuen Kennwörter).
- Rückweg: `vm_uebung.py zurueck` (voriges Paket) bzw. `versionen\versionen.json` umbenennen (Dienst liefert wieder
  die Einzel-App `web\`, ohne Neustart).

## Schritte
1. `python3 tools/uebung/vm_uebung.py lage` und `beleg` (Vorher-Stand notieren).
2. `python3 tools/uebung/vm_uebung.py einspielen` (Hauptordner-Stand main; baut prog + Einzel-App und danach die
   Versionen: Heute live = Release „Latest“ 3.35.0, Morgen falls main > live, 5 ältere Tags 3.33.15–3.33.19 →
   `C:\RaK\kaiscribe_uebung\versionen\<tag>\`). Ältere Tags mit anderem package-lock → `npm ci` in der
   Wegwerf-Arbeitskopie (dauert). `beleg` muss `KERN 1.2.0`, `VERSIONEN_DA …` zeigen.
3. `python3 tools/uebung/vm_uebung.py auffrischen --trocken` (zeigt: Versionen aktuell; Spiegel-Kandidaten). Danach
   `auffrischen` ohne `--trocken`: der jüngste Übungstag ist 27.11. → es wird ein junger voller Tag (≥ 30 kp/rg) mit
   `--max 200` gespiegelt. Klappt `alskonto` am Mac nicht (Vaultwarden rakauto), Weg aus `uebungsdienst.md`
   („RaK Diag Senf“).
4. **Beleg über den Tailscale-Namen** (curl, `--resolve dexa.taild969f0.ts.net:8555:<tailscale-ip>`):
   - `/api/status` → `versionen.live = 3.35.0`, Liste Heute live · Morgen (ausgegraut, wenn keine) · 5 ältere.
   - `/?uebung` und `/v/3.33.19/?uebung` → 200, index enthält `uebung-version.js` mit `data-version`/`data-art`.
   - Anmeldung kp (Kennwort Vaultwarden „KaiScribe-Übung kp“) → `POST /api/version {"wahl":"3.33.19"}` →
     `GET /` mit `Cookie: uebung_k=kp` liefert den 3.33.19-Bau → Probe-Abgabe (`"probe": true`, Kopf
     `X-Uebung-Version: 3.33.19`) → `vm_uebung.py korrekturen --mit-probe` bzw. Antwort zeigt `version` → zurück auf
     `{"wahl":"live"}` (Wahl kp am Ende wieder live!).
   - Roter Balken / Leiste: Browser-Probe (schwere Spur, ein Browser, stumm) gegen die Live-URL am Mac oder
     `e2e_uebung_web.py --probe`: Knopf „KaiScribe 3.35.0 · heute live ☰“ sichtbar, Liste öffnet, Wechsel auf 3.33.19
     und zurück. Screenshot in den Bericht (keine Patientendaten – Probe-Fall bzw. nur Startseite vor Fallwahl).
5. Auffrisch-Lauf prüfen: Server-Cron `dca0d148f07b` (05:30 + 19:30, local, `ssh standby '~/.local/bin/hermes cron list'`)
   → Werkbank-Lauf `kaiscribe_uebung_auffrischen.sh` am Mac (steht in `~/.hermes/fleet/werkbank/lauf_erlaubt.txt`).
   Einmal von Hand probieren: `~/.hermes/scripts/mac_werkbank.sh lauf kaiscribe_uebung_auffrischen.sh` → muss
   „VERSIONEN aktuell“ + AUFFRISCHEN-Zeilen zeigen (geht `gh` im Lauf nicht, nimmt er den neuesten Tag als live).
6. Nur nach echtem Beleg: kurze Mail von hermes@roentgen-am-kai.at („Hermi“) an g.riegler@pucmed.at, Cc
   dr.peter.kalmar@gmail.com, Betreff „KaiScribe-Übung: Versionswahl ist da“, Text sinngemäß: „Versionswahl ist da:
   ☰ → Version (oder roter Knopf unten rechts). Heute live ist Standard und zieht Updates selbst nach – im Browser
   genügt Neuladen, die App sagt Bescheid. Morgen = nächste freigegebene Fassung, dazu die 5 älteren. Nach einem
   Wechsel bei älteren Versionen einmal neu anmelden. Gruß Hermi“. Versandweg + Sent-Prüfung wie in
   `uebungsdienst.md` (smtplib 587 + starttls, IMAP-APPEND „Sent“). Kein Kennwort in die Mail.
7. Bericht `BERICHT-KAISCRIBE-UEBUNG-VERSIONEN-EINSPIELEN.md` mit `## Abschluss` (≤ 4 Zeilen für RaK Senf), committen,
   `claude_job.py zusammenfuehren --test "python3 tests/offline/test_uebung.py && python3 tests/offline/test_uebung_versionen.py"`.
