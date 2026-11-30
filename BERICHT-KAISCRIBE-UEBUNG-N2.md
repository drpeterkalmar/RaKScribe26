# BERICHT kaiscribe-uebung-n2 – Übung: Korrigieren im Browser statt Word (Handy + Heim-PC)

Anlass: Peter 30.11.2026: „mir wär's lieber, wenn wir nicht nachher in der Ordi Word öffnen müssen, sondern alles am
Handy oder Heim-PC ansehen können.“ Gebaut am 30.11. ab 14:20. Keine Patientendaten in diesem Bericht und in den Tests.

## Was jetzt geht
1. **Korrigieren im Browser:** Nach der Abgabe öffnet sich sofort „Korrigieren“. Der Befund steht im CAS-Layout da (Praxis-Kopf,
   QR-Platzhalter, Fallzeile, Titel fett unterstrichen, „Befund:“, „Ergebnis:“, Unterschrift-Zeile). Jeder Abschnitt ist direkt
   editierbar. „Korrektur speichern“ geht mehrmals (die letzte Fassung gilt, alle bleiben), „Verwerfen“ geht zurück auf die letzte Fassung.
   Ein Fall, der schon abgegeben ist (z. B. in der Ordi), lässt sich später am Handy/Heim-PC wieder öffnen und korrigieren.
2. **Dienst:** `POST /api/korrektur` (angemeldet, Kürzel aus der Anmeldung, nur zur eigenen Abgabe) schreibt neben die Abgabe
   `<RH>_<kürzel>.korrektur.json` (abgegeben, Fassungen mit Zeit, korrigiert, Versuch) + `.korrektur.html` (abgegeben → korrigiert).
   `GET /api/korrektur` liefert den Stand. Sonst kein neuer Weg. Die Sperr-Tests kennen die vollständige Endpunkt-Liste,
   `/api/korrektur` ist der einzige neue Eintrag. Dazu 0 Ausgänge.
3. **Lösung in drei Stufen:** KaiScribe-Abgabe, eigene Korrektur, damals vidierter Befund. 1 und 2 sind gegen den echten Befund
   markiert (rot = fehlt, grün = zusätzlich), jeweils mit Prozent. Am PC stehen sie nebeneinander, am Handy umschaltbar („KaiScribe | Korrektur | Damals“).
4. **Handy (iPhone 390 px):** Fall-Auswahl oben statt Liste, Fallkarte, „Befund aus Text“ sichtbar, kein seitliches Scrollen,
   alle Knöpfe mindestens 44 px. Unten stehen fest „Diktat“ und „Abgabe“ (nach der Abgabe „Korrigieren“). Den Schlüssel lädt man über
   „Schlüssel-Datei wählen“ (Dateiauswahl → Google Drive). F10/F12 bleiben am PC.
5. **Word nur optional:** Der Knopf „Word“ lädt die docx aufs Gerät, die Ablage auf X: bleibt. Nichts im Ablauf braucht Word oder X:.
   Ändert jemand die docx in X: trotzdem, wird das weiter als Korrektur erkannt (Befundteil der docx gegen die Abgabe;
   der Leser ist jetzt robust gegen das, was Word beim Speichern aus der Datei macht: Absatz-Attribute, geteilte Runs,
   Änderungsverfolgung). Ein Leser dafür existierte vorher **nicht**, er ist jetzt in `korrekturen.py`.
6. **Vorschläge einsammeln:** `python3 tools/uebung/vm_uebung.py korrekturen [--seit JJJJMMTT] [--json]` (läuft als rakauto, nur
   lesen, anonym: Tag, RH, Kürzel, Quelle browser/word, Wort-Diff). Das ist die Quelle für Regel-Vorschläge. Wortlaute kommen nur
   über das Regel-Register mit Test, nichts geht automatisch live. Live-Proben (`?uebung&probe`) sind als Testeintrag gekennzeichnet
   und zählen nicht (`--mit-probe` zeigt sie).
7. **Rückweg verbessert:** `einspielen` sichert das vorige Paket nach `C:\RaK\kaiscribe_uebung\vorher\`. `vm_uebung.py zurueck` holt
   es zurück und startet neu. `beleg` zeigt jetzt auch `KERN <Version>`, `WEB_STAND`, `KORREKTUR_PY`, `VORHER`.

## Tests
- `tests/offline/test_uebung.py`: 0 rot. Neu sind Korrektur 401/403/400, zwei Fassungen, die letzte gilt, .json + .html, Abruf,
  drei Stufen, „korrigiert“ in der Fallliste, in Word geänderte docx erkannt (unveränderte nicht), `--seit`, anonyme Felder,
  Probe zählt nicht, Endpunkt-Liste, statische Import-Sperre auch für `korrekturen.py`, Sperre 0 Ausgänge.
- `web_app/uebung_test.mjs`: 53/53. Neu: Die Korrektur geht nur an den Übungsdienst (`/api/korrektur` an Pages- oder Fremd-Herkunft
  gesperrt), Client-Pfade, Probe-Kennzeichen, Abschnitte verlustfrei hin und zurück, Handy-Knöpfe, F12 bleibt.
- Browser-E2E `tools/uebung/e2e_uebung_web.py --probe` (lokal, Google/Claude abgefangen, kein Geld), Ablauf Anmelden → Fall →
  Befund aus Text → Abgabe → Korrigieren → zweimal Speichern → Verwerfen → Lösung mit drei Stufen → Word:
  **PC 1500×900: 0 Fehler (2 Fälle); iPhone 390×844 Touch: 0 Fehler (2 Fälle + Probe-Kennzeichen)**. Die Bildschirmfotos habe ich
  per vision angesehen (`~/dev/RaKScribe26-work/shots_uebung_n2/`). Dabei habe ich zwei Dinge behoben: Textfelder wachsen jetzt mit
  dem Text, Leerzeilen erscheinen nicht mehr als grüne Striche.
- Ganze Offline-Suite (alle Schritte aus `test.yml`): alles grün bis auf 3 Tests, die schon **vor** dieser Änderung am Mac rot sind
  (unveränderter Stand geprüft): `test_cas_auftrag` (ris-mods `roboter.py` braucht Python ≥ 3.12), `test_maske_ablauf`,
  `test_live_anzeige_aus`. Sie gehören nicht zur Übung.

## Eingespielt
Noch **nicht**. Das Einspielen ist nur nach Ordi-Schluss und nach dem Auffrisch-Cron 702c89533711 (30.11. 18:05) erlaubt,
der Job lief um 14–15 Uhr. Dafür gibt es den Folgeauftrag `kaiscribe-uebung-n2-einspielen` (`FOLGEJOB-KAISCRIBE-UEBUNG-N2-EINSPIELEN.md`,
frühestens 30.11. 18:30): lage → einspielen ohne `--konten` → beleg + curl → Live-Probe iPhone kp (ein Fall bis Korrektur
gespeichert, als Testeintrag) → `korrekturen` zeigt 0. Wichtig darin: Der Regelstand der Übung (Cron: 3.33.5) darf durch das
Einspielen nicht auf main springen.

## Anleitung für Peter und Georg (fertiger Text)

**KaiScribe-Übung – am Handy, Heim-PC oder in der Ordi**

EINMALIG
1. Tailscale am Gerät an (Georg: Peters Freigabe „dexa“ angenommen).
2. Link öffnen: https://dexa.taild969f0.ts.net:8555/?uebung
3. Praxis-Schlüssel laden: „Schlüssel-Datei wählen“ → am iPhone „Durchsuchen → Google Drive“ → praxis-key.json.
   Er bleibt in diesem Browser gespeichert.

JEDES MAL
1. Mit dem eigenen Kürzel (kp/rg) und Kennwort anmelden (Vaultwarden „KaiScribe-Übung …“).
2. Fall wählen: am PC links in der Liste, am Handy oben in der Auswahl. Die Fallkarte zeigt Leistung, Alter, IB Lab, Senf, Vorbefund.
3. Diktieren wie immer (Handy: unten „Diktat“, PC: F10/SpeechMike) oder Text tippen und „Befund aus Text“.
4. Befund ansehen, bei Bedarf ändern.
5. Abgeben: Handy „Abgabe“ unten, PC F12/EOL oder „Abgeben“. Es wird nichts gesendet, der Befund landet nur in der Übungsablage.
6. **Korrigieren** (öffnet sich gleich nach der Abgabe, sonst Knopf „Korrigieren“): Der Befund steht wie im CAS da. Direkt
   hineinschreiben, wie Sie ihn vidieren würden, dann „Korrektur speichern“. Mehrmals speichern geht, die letzte Fassung gilt.
   „Verwerfen“ geht zurück auf die letzte gespeicherte Fassung. Das geht auch später noch: Fall wieder wählen → „Korrigieren“.
   Word braucht es dafür nicht mehr.
7. **Lösung zeigen:** drei Stufen – was KaiScribe abgegeben hat, Ihre Korrektur, der damals vidierte Befund. Rot heißt „fehlt“,
   grün heißt „zusätzlich“, jeweils gegen den damaligen Befund. Am Handy oben umschalten (KaiScribe | Korrektur | Damals).
   Aus Ihren Korrekturen macht Hermes Regel-Vorschläge. Die gehen nur mit Test und Freigabe live, nie automatisch.

Optional: „Word“ lädt die Datei aufs Gerät. Die Ablage auf X: gibt es weiter, und Änderungen dort werden auch erkannt.

## Rückweg
`python3 tools/uebung/vm_uebung.py zurueck` (voriges Paket) bzw. `vm_uebung.py aus`. Live-Betrieb (EXE, Brücke, Roboter) ist nicht berührt.

## Abschluss
- Die Übung geht jetzt ganz im Browser, auch am iPhone: Fall wählen, diktieren oder Text, abgeben, **im Browser korrigieren**
  (CAS-Ansicht, mehrfach speichern), Lösung in drei Stufen (KaiScribe – eigene Korrektur – damals vidiert). Word ist nur noch optional.
- Getestet am iPhone-Format und am PC, jeweils der ganze Ablauf, 0 Fehler. Die Korrekturen lassen sich anonym als Liste für Regel-Vorschläge einsammeln.
- **Noch nicht live:** Einspielen darf erst nach Ordi-Schluss und nach der Auffrischung um 18:05 laufen. Ein Folgeauftrag spielt es
  heute Abend ein und macht die Live-Probe am Handy.

## Eingespielt (kaiscribe-uebung-n2-einspielen, 30.11.2026 18:37, erneut 18:44)
- **Regelstand:** Der Cron 702c89533711 hatte die Web-App auf 3.33.5 gebaut (main = 3.33.8). Eingespielt wurde daher aus einem
  Arbeitsordner `~/dev/RaKScribe26-work/stand335` = Stand v3.33.5 + n2-Patch (Commit d0c4dd8 für tools/web_app/tests).
  Versions-Chip der Seite nach dem Einspielen: **v3.33.5** (wie vorher).
- **Gefundener Fehler (Handy):** Das Lösungs-Fenster ließ sich auf dem Handy nicht scrollen (Stufen-Knöpfe außerhalb des Bildschirms).
  Fix: `uebung-korr-gate` auch am Lösungs-Fenster (web_app/src/App.tsx, 1 Zeile), auf main und im Stand 3.33.5; Paket neu eingespielt.
- **beleg:** `KERN 1.1.0`, `KORREKTUR_PY=True VORHER=True`, `TAGE 20261123,20261124,20261126,20261127`,
  `STATUS {"dienst": "kaiscribe-uebung", "version": "1.1.0", "variante": "anonym", "kuerzel": ["kp", "rg"]}`, Aufgabe läuft, Port 8555 nur über serve.
- **curl** (Tailscale-Name, --resolve 100.76.169.124): `/api/status` → version 1.1.0; `/` liefert index.html.
- **Live-Probe iPhone (kp, Testeintrag, Tag 27.11., Fall 4):** alle ✅ bis Korrektur gespeichert (2 Fassungen), Lösung in drei Stufen,
  Stufen umschaltbar, Word-Download, Sperre; `FEHLER: 0`. ERGEBNIS: `{"kuerzel":"kp","groesse":"handy","faelle":[{"fall":1,"art":"text","s":4.9,"ablage":"RH43_kp.docx"}],"sperre_versuche":0,"anfragen":17,"fremd":0}`.
  Ein früherer Lauf (letzter Fall, **RH70**) brach an dem oben genannten Handy-Fehler ab, hinterließ aber Abgabe + Korrektur als Testeintrag.
  Beide Fälle (RH43, RH70) gelten für kp nun als abgegeben (Lösung frei).
- **korrekturen:** `KORREKTUREN 0`; `--mit-probe` zeigt 2 Proben (RH43, RH70; statt 1, wegen des abgebrochenen Laufs).
- Rückweg: `vm_uebung.py zurueck` (voriges Paket in `C:\RaK\kaiscribe_uebung\vorher\`).
- Der Praxis-Schlüssel wurde für die Probe von der VM nach `~/dev/RaKScribe26-work/schluessel/praxis-key.json` (Rechte 600) kopiert.

## Abschluss
Der Übungsdienst 1.1.0 läuft seit 30.11. 18:44 auf der Automaten-VM, die Übungs-Seite bleibt auf Regelstand 3.33.5 (Tag 27.11.).
Am iPhone getestet (kp, Testeintrag): Fall bis Korrektur gespeichert, Lösung in drei Stufen, keine Fehler.
Dabei einen Handy-Fehler im Lösungs-Fenster (nicht scrollbar) gefunden und behoben. Offen: nichts.
