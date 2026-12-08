# Bericht kaiscribe-uebung-versionen-einspielen (08.12.2026, 19:57–20:15)

## Abschluss
Die Versionswahl in der KaiScribe-Übung ist live (Übungsdienst 1.2.0): ☰ → Version bzw. roter Knopf unten rechts.
Heute live = 3.35.0 (Standard, zieht Updates selbst nach), dazu 5 ältere (3.33.15–3.33.19); „Morgen“ ist ausgegraut, solange nichts Neues freigegeben ist.
Probe belegt: Wahl 3.33.19, Probe-Abgabe trägt die Version, danach wieder „live“. Georg hat die Mail von Hermi (Cc Peter).

## Verlauf
- Vorher: Kern 1.1.0, keine Versionen. `einspielen` (ohne `--konten`): Kern **1.2.0**, `VERSIONEN_DA` 3.33.15–3.33.19 + 3.35.0.
- `auffrischen`: jüngster Übungstag war 27.11. → Spiegel 04.12. (49 Fälle, 0 Fehler; kp=3, rg=46 – unter der 30er-Grenze bei kp,
  aber jüngster verfügbarer Tag; 05.12.–07.12. leer). Danach Tage 23./24./26./27.11. + 04.12.
- Tailscale-Beleg (`dexa.taild969f0.ts.net:8555`): `/api/status` → `versionen.live 3.35.0`, Liste live · morgen (da=false) · 5 ältere;
  `/?uebung` und `/v/3.33.19/?uebung` 200 mit `uebung-version.js` (`data-version`/`data-art`); kp: `POST /api/version 3.33.19` →
  `GET /` mit Cookie liefert 3.33.19; Probe-Abgabe (RH33, `probe:true`, Kopf `X-Uebung-Version`) → Antwort `"version":"3.33.19"`;
  zurück auf `live` → `GET /` liefert 3.35.0. Wahl kp steht am Ende auf live.
- Browser-Probe (stumm, ein Browser, Startseite vor Anmeldung, keine Patientendaten): Knopf „KaiScribe 3.35.0 · heute live ☰“,
  Liste öffnet (Screenshots `docs/einspielen/uebung_versionen/start.png`, `liste.png`). Der Wechsel selbst im Browser wurde nicht
  durchgeklickt (braucht Anmeldung), nur per API belegt.
- Cron `dca0d148f07b` aktiv (05:30 + 19:30, local, nächster Lauf 09.12. 05:30). Werkbank-Lauf von Hand
  (`SSH_ORIGINAL_COMMAND="lauf kaiscribe_uebung_auffrischen.sh" mac_werkbank.sh`): „VERSIONEN aktuell“ + AUFFRISCHEN-Zeilen, rc 0.
- Mail „KaiScribe-Übung: Versionswahl ist da“ von hermes@ an g.riegler@pucmed.at, Cc Peter, über den Server (smtplib 587, SEND `{}`,
  IMAP-APPEND „Sent“ OK). Das Kennwort steht nur dort, nicht in der Mail.
- `korrekturen --mit-probe`: zeigt die beiden Echt-Korrekturen vom 27.11. (v?); die Probe-Abgabe ist als Probe nicht mitgelistet.

## Hinweise
- Die Probe-Abgabe RH33_kp liegt als Probe auf der VM (`probe: true`), zählt nicht als echte Abgabe.
