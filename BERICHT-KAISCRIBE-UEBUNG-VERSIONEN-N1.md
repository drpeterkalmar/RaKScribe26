# Bericht kaiscribe-uebung-versionen-n1 (08.12.2026)

Georg 07.12.2026 (RaK Senf): Übung auf seinem Computer leicht aktuell halten + „Versionen switchen, z. B. Peters Version
für morgen gegen eine ältere“. Umsetzung zentral im Übungsdienst der VM (kein lokaler Nachbau bei Georg).

## Was gebaut ist
- **Versionswahl** (☰ → „Version“ bzw. roter Knopf unten rechts „KaiScribe 3.35.0 · heute live ☰“): Heute live
  (Standard, folgt jedem Update) · Morgen (neuere, schon zusammengeführte Fassung; ausgegraut ohne) · 5 ältere Tags.
  Jede Version eigener Web-Bau `versionen\<tag>\` (URL `/v/<tag>/`), gleiche Sperre. Wahl je Kürzel auf dem Server
  (`versionen_wahl.json`), „/“ öffnet die gewählte (Hinweis-Cookie = nur Kürzel). Neue Bauten wechseln ohne Kennwort
  (Einmal-Code 120 s), Bauten vor dieser Änderung einmal mit Kennwort.
- **Versionsleiste** `tools/uebung/uebung_version.js`: vom Dienst in jede index.html eingehängt → geht auch in den alten
  Bauten 3.33.15–3.35.0; trägt `X-Uebung-Version` an jede Abgabe; „Neue Version verfügbar – neu laden“ (alle 5 min).
- **Abgaben/Korrekturen speichern die Version** (`abgaben.json`, `.korrektur.json`, Vergleich-HTML), `korrekturen.py`
  zeigt `v3.35.0`. Einziger neuer Endpunkt `GET/POST /api/version`; Befund-KI/STT-Deckel unverändert.
- **Automatisch aktuell**: `vm_uebung.py auffrischen` (Release „Latest“ = live, fehlende Bauten bauen + hochladen ohne
  Neustart) + `auffrischen.py` auf der VM (≥ 1×/Woche junger voller Tag ≥ 30 kp/rg, `--max 200`; Tage > 8 Wochen weg,
  neueste 3 bleiben). Server-Cron `dca0d148f07b` 05:30 + 19:30 (local) → Werkbank-Lauf am Mac
  (`~/.hermes/scripts/kaiscribe_uebung_auffrischen.sh`, Eintrag in `fleet/werkbank/lauf_erlaubt.txt`). `einspielen` baut Versionen gleich mit.
- App (ab der nächsten Version): Balken „ÜBUNG – nichts wird gesendet · KaiScribe x.y.z“, ☰-Eintrag „Version“,
  Anmeldung per Einmal-Code; `index.html`-Neuladen nach fehlender Datei behält `?uebung`.

## Tests
- `tests/offline/test_uebung_versionen.py` neu: 66/66 (Plan, Wahl, Liste, Leiste, Einmal-Code, Spiegel-Plan,
  auffrischen mit Attrappe, HTTP: „/“ je Kürzel, /v/<tag>/, Wechsel live↔älter, Abgabe/Korrektur mit Version,
  Update → neue Live-Version, ohne Bauten alte Einzel-App, Pfad-Ausbruch, Endpunkt-Liste).
- `tests/offline/test_uebung.py` grün (Endpunkt-Liste + Korrektur-Felder angepasst), `web_app/uebung_test.mjs` 64/64,
  `tsc --noEmit` + `eslint src` sauber. Trockenlauf `vm_uebung.py auffrischen --trocken --ohne-spiegel` gegen die VM:
  live 3.35.0, Morgen keine, zu bauen 3.35.0 + 3.33.15–3.33.19.

## Offen (Folgejob `kaiscribe-uebung-versionen-einspielen`, schwere Spur, ordifrei)
Leicht-Spur: kein Web-Bau, kein Browser, nichts auf der VM. Einspielen, Versionen bauen, jungen Tag spiegeln,
curl-/Browser-Beleg über `dexa.taild969f0.ts.net:8555` und die Mail an Georg macht der Folgejob
(`FOLGEJOB-KAISCRIBE-UEBUNG-VERSIONEN-EINSPIELEN.md`). Keine Versionsnummer vergeben (Änderung betrifft nur Übung/Web);
die App-Teile (☰-Eintrag, Balken mit Version) kommen mit der nächsten Release-Version, bis dahin deckt die Leiste alles ab.

## Abschluss
Versionswahl für die KaiScribe-Übung ist gebaut und getestet, aber noch nicht auf der VM.
- Im Übungs-Browser künftig ☰ → Version (oder roter Knopf unten rechts): Heute live, Morgen, 5 ältere Versionen.
- Die Wahl gilt je Kürzel an jedem Gerät; Abgaben merken sich die Version.
- Updates kommen von selbst: morgens 05:30 und abends 19:30 baut der Mac fehlende Versionen nach, 1×/Woche kommt ein junger Übungstag dazu. Im Browser genügt Neuladen.
- Einspielen, Live-Beleg und Mail an Georg macht heute Abend der Folgejob.
