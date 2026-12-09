# Folgejob kaiscribe-uebung-ordi-setting-einspielen (nach kaiscribe-uebung-ordi-setting-n1, 09.12.2026)

## Auftrag
Georg 08.12.2026 (RaK Senf): „Die Fälle sollen genauso aufbereitet sein wie wir sie in der Ordination bekommen …
Das Setting muss gleich sein wie in der Arbeit.“ NACHTRAG 09.12. 16:25: „Lösung zeigen“ bleibt (auch Handy), aber
OHNE Vergleich. **Frist: muss bis Do 10.12. früh live auf der VM stehen (Georg will üben).**
Der Bau-Job `kaiscribe-uebung-ordi-setting-n1` hat Code + Tests auf main gebracht (Bericht
`BERICHT-KAISCRIBE-UEBUNG-ORDI-SETTING-N1.md`, Anleitung `tools/uebung/README.md` Punkt 12). Er lief in der
Leicht-Spur (kein Web-Bau, kein Browser, nichts auf der VM). Dieser Job spielt ein, spiegelt und belegt live.

## Rahmen
- Nur ordifrei schreiben: Mo–Do ab 17:30 bis 06:30. Uhrzeit mit `date` holen. Der Übungsdienst darf tagsüber nicht
  ausfallen. CAS nur SELECT. **`einspielen` OHNE `--konten`** (keine neuen Kennwörter).
- Datenschutz: in Bericht/Log/Chat nur Zähler und Ja/Nein – keine Befundtexte, keine Gerüst-Texte, keine RH-Nummern
  mit Inhalt, nie Vara. Screenshots nur von der lokalen Probe (`e2e_uebung_web.py --probe`, synthetische Fälle).
- Rückweg: `python3 tools/uebung/vm_uebung.py zurueck` (voriges Paket prog+web, Kern 1.2.0). Gerüst-Dateien
  (`daten\<tag>\geruest\`) und `roh.json` stören den alten Dienst nicht.
- Schwere Spur: ein Browser, stumm (`--mute-audio`), WebGL über `--use-angle=metal`.

## Schritte
1. `date` (≥ 17:30?) · `python3 tools/uebung/vm_uebung.py lage` und `beleg` (Vorher: Kern 1.2.0, Tage, Versionen).
2. `python3 tools/uebung/vm_uebung.py einspielen` (Hauptordner = main). Neu im Paket: `prog\geruest.py` + `prog\ks\`
   (source_code + Vorlagen/Regeln/config.ini der Fassung). ALLE Versionen werden einmal neu gebaut (Bauten bekommen
   `_ks` = source_code der Fassung; `zu_bauen` erkennt fehlendes `ks`). `beleg` muss `KERN 1.3.0` + `VERSIONEN_DA …`
   zeigen. Prüfen: `https://dexa…:8555/v/<live>/_ks/kompakt.py` → **404** (nie ausgeliefert).
3. Jungen vollen Tag spiegeln (`--max 200`): Kandidaten 09.12., 07.12., 05.12., 04.12. mit
   `vm_uebung.py spiegeln <tag> --erkunden` zählen (kp+rg ≥ 30; bei Gleichstand der mit mehr IB-Lab-Fällen – Becken/
   Ganzbein/Fuß/GWS). Dann `vm_uebung.py spiegeln <tag> --max 200`. Am Ende müssen `GERUEST <tag> prog {…}` und je
   Version eine Zeile kommen: `faelle` > 0, **`ibl` > 0**, `mit_geruest` > 0, `fehler` 0, `ibl_neu_gerechnet` > 0.
   Zusätzlich 04.12. neu spiegeln (`--max 200`, Senf-Ablage hält ~14 Tage), damit zwei Tage ein Gerüst haben; die
   Abgaben bleiben (gleiche RH-Ids). Tage davor (26./27.11.) haben kein `roh.json` → bleiben ohne Gerüst (so lassen
   oder auch neu spiegeln, wenn Senf noch da – Bericht).
   - `ibl` = 0 trotz IB-Lab-Fällen → Ablage-Namen auf der VM prüfen (`dir X:\IBL-Vorbefunde\<JJJJMMTT>*` nur zählen,
     12-stellige AccNo = 11-stellige Nr + Ziffer) und `spiegel.ibl_module`/`sm_einfuegen.ibl_bausteine_lesen` anpassen.
   - `ibl_neu_gerechnet` = 0 → `C:\RaK\ibl\prog\ibl\vorbefund.py` vorhanden? (`geruest.IBL_PROG`); Import-Fehler im
     Abholer-Code → Fehlertext ansehen und beheben, sonst bleibt der Ablage-Stand (Altfall = nichts im Gerüst).
   - Import-Fehler im KaiScribe-Code (`GERUEST FEHLER … rc=1`) → fehlende Datei in `ks_dateien` ergänzen.
   - Danach `vm_uebung.py geruest` (alle Tage × Versionen) – nur Zählerzeilen.
4. **Beleg über den Tailscale-Namen** (curl `--resolve dexa.taild969f0.ts.net:8555:<tailscale-ip>`, Kennwörter aus
   Vaultwarden „KaiScribe-Übung kp|rg“, Ausgabe NUR Ja/Nein/Zahlen – keine Texte ins Log):
   - `/api/status` → Kern 1.3.0. Anmeldung kp und rg → `/api/faelle?tag=<neu>` liefert für BEIDE dieselbe Liste
     (Anzahl = kp+rg des Tags).
   - Je kp und rg einen Fall mit `ibl_band` „HIPPO“ (Becken/Hüfte): `geruest` nicht leer, enthält einen HIPPO-Satz
     (Muster `LCE-Winkel|CCD-Winkel|AI-Winkel|Beckenschiefstand|Beinlängendifferenz`) → nur `ja` ausgeben; `ansicht`
     kp = kompakt, rg = voll; kein `vara`/`loesung`/`kuerzel` im JSON. Wenn möglich je 1 Fall LAMA/FROG/SQUIRREL.
   - Mit Kopf `X-Uebung-Version: <älterer Tag>` → `geruest_version` = dieser Tag (bzw. prog, wenn die Fassung kein
     kompakt.py hat – Versionen vor 3.34).
   - Probe-Abgabe kp (`"probe": true`) an einem Fall → Antwort ohne `zahlen`; `GET /api/loesung` → `vergleich: false`,
     `loesung` nicht leer (nur Länge ausgeben).
5. Browser: `/usr/bin/python3 tools/uebung/e2e_uebung_web.py --probe` und `--probe --handy` (lokal, synthetisch, ohne
   Geld): G1 Gerüst mit HIPPO-Satz im Befund, 3 alle 4 Fälle, 6 ohne „Übereinstimmung“, 7/7b Lösung sichtbar ohne
   del/ins/Stufen. Rot → beheben (e2e wurde im Bau-Job nicht ausgeführt!). Screenshots `docs/einspielen/uebung_ordi_setting/`.
   Optional live (nur Startseite/Fallliste, keine Fallkarte im Bild).
6. Auffrisch-Lauf: `~/.hermes/scripts/mac_werkbank.sh lauf kaiscribe_uebung_auffrischen.sh` (bzw.
   `SSH_ORIGINAL_COMMAND="lauf kaiscribe_uebung_auffrischen.sh" …`) → „VERSIONEN aktuell“, AUFFRISCHEN-Zeilen, keine
   `GERUEST FEHLER`.
7. Bericht `BERICHT-KAISCRIBE-UEBUNG-ORDI-SETTING-EINSPIELEN.md` mit `## Abschluss` (≤ 4 Zeilen für RaK Senf, keine
   Patientendaten/Befundtexte: was jetzt anders ist, welcher Tag, wie viele Fälle mit IB-Lab-Gerüst), committen,
   `python3 ~/.hermes/scripts/claude_job.py zusammenfuehren --test "python3 tests/offline/test_uebung.py && python3 tests/offline/test_uebung_versionen.py && python3 tests/offline/test_uebung_geruest.py"`.
