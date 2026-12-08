# KaiScribe-Übungsmodus (kaiscribe-uebung-n1, 25.11.2026)

Georg 24./25.11.: „Man spiegelt einen Tag … nichts wird irgendwo hin geschickt.“ Peter 25.11.: „1a mit Senf, 2 rg und kp,
auch von zuhause mit der Web-App.“

## Ablauf

1. **Spiegel** (`spiegel.py`, VM, rakauto, nur SELECT): ein vergangener Tag → `C:\RaK\kaiscribe_uebung\daten\<JJJJMMTT>\`
   `anonym.json` (Pseudonym RH<Tageslisten-Nr.>, Alter, Geschlecht, CAS-Leistung, IB Lab, Senf, Vorbefund/Lösung maskiert)
   und `haus.json` (wie CAS; nur für einen ausdrücklich eingeschalteten LAN-Zugang, Standard aus).
2. **Übungsdienst** (`uebung_dienst.py`, VM, Aufgabe `\RaK\RaK KaiScribe Uebung`): liefert die Web-App + `/api/…` auf
   127.0.0.1:18555, im Tailnet über `tailscale serve` als **https://dexa.taild969f0.ts.net:8555/?uebung**.
   Anmeldung je Kürzel (kp/rg, Kennwörter in Vaultwarden „KaiScribe-Übung kp|rg“), über Tailscale immer „anonym“.
3. **Web-App** (`web_app/src/uebung.ts`): roter Dauerbalken, Fallliste links, Fallkarte (Leistung, Alter, IB Lab, Senf,
   Vorbefund), Diktat wie live (Browser-Mikro/Headset/SpeechMike, F10, Befund aus Text), **EOL/F12 = Abgabe** statt
   Kopieren. Danach „Lösung zeigen“ (echter vidierter Befund, maskiert, Unterschiede markiert) und „Word“.
4. **Ablage**: `X:\KaiScribe-Übung\<JJJJMMTT>\<kürzel>\<RH>_<kürzel>.docx` (CAS-Befundlayout, QR-Platzhalter) +
   `.html` (Vergleich, Diktat). Weitere Versuche `_2`, `_3`. Ohne X: → `C:\RaK\kaiscribe_uebung\ablage\…`.
5. **Korrigieren im Browser** (kaiscribe-uebung-n2, 30.11.2026, Peter: „nicht nachher in der Ordi Word öffnen“): nach der
   Abgabe öffnet „Korrigieren“ den Befund im CAS-Layout (Kopf, QR-Platzhalter, Titel fett unterstrichen, Befund:,
   Ergebnis:, Unterschrift), jeder Abschnitt direkt editierbar. „Korrektur speichern“ (mehrfach, die letzte gilt, alle
   Fassungen bleiben) → `POST /api/korrektur` → daneben `<RH>_<kürzel>.korrektur.json` (abgegeben, Fassungen mit Zeit,
   korrigiert, Versuch) + `.korrektur.html` (abgegeben → korrigiert). „Verwerfen“ = zurück auf die letzte Fassung.
   Ein schon abgegebener Fall (z. B. in der Ordi) lässt sich später am Handy/Heim-PC wieder öffnen und korrigieren.
6. **Lösung zeigen**: drei Stufen – KaiScribe-Abgabe, eigene Korrektur, damals vidierter Befund (1 und 2 gegen den
   echten markiert). Am PC nebeneinander, am Handy umschaltbar.
7. **Handy** (iPhone 390 px): Fall-Auswahl oben, Knöpfe ≥ 44 px, unten fest „Diktat“ und „Abgabe“ (danach
   „Korrigieren“), Schlüssel über „Schlüssel-Datei wählen“ (Dateiauswahl → Google Drive). F10/F12 bleiben am PC.
8. **Word nur optional**: „Word“ lädt die docx aufs Gerät, die Ablage auf X: bleibt. Wird die docx in X: trotzdem in
   Word geändert, erkennt `korrekturen.py` das weiter (Befundteil der docx ≠ abgegeben).
9. **Regel-Vorschläge einsammeln** (nur lesen, anonym): `vm_uebung.py korrekturen [--seit JJJJMMTT] [--json]` – je Fall
   Tag, RH, Kürzel, Quelle (browser/word), Wort-Diff. Wortlaute gehen nur über das Regel-Register mit Test live, nie
   automatisch. Live-Proben (`?uebung&probe`) sind als Testeintrag gekennzeichnet und zählen nicht (`--mit-probe`).

10. **Versionen umschalten** (kaiscribe-uebung-versionen-n1, Georg 07.12.2026: „Peters Version für morgen gegen eine
    ältere“): ☰ → **Version** bzw. der rote Knopf unten rechts („KaiScribe 3.35.0 · heute live ☰“). Zur Wahl:
    **Heute live** (Standard, folgt jedem Update) · **Morgen** (neuere, schon zusammengeführte, aber noch nicht in der
    Ordi eingespielte Fassung; ausgegraut, wenn es keine gibt) · die **5 älteren** Release-Tags. Jede Version ist ein
    eigener Web-Bau unter `C:\RaK\kaiscribe_uebung\versionen\<tag>\` (URL `/v/<tag>/`, gleiche Sperre, roter Balken
    nennt die Version). Die Wahl speichert der Dienst je Kürzel (`versionen_wahl.json`, gilt an jedem Gerät); „/“
    öffnet die gewählte Version (Hinweis-Cookie `uebung_k` = nur das Kürzel, ohne Cookie: Heute live, nach der
    Anmeldung wechselt die Seite selbst). Wechsel = Seite lädt neu, neue Bauten melden sich mit einem Einmal-Code
    (120 s) ohne Kennwort an, ältere Bauten einmal mit Kennwort. Abgaben/Korrekturen speichern die Version
    (`abgaben.json`, `.korrektur.json`, Vergleich-HTML „KaiScribe x.y.z“), `korrekturen.py` zeigt sie (`v3.35.0`).
    Die Versionsleiste `/uebung-version.js` liefert der Dienst selbst und hängt sie in jede index.html ein – so geht
    das Umschalten auch in alten Bauten ohne eigenes Menü.
11. **Automatisch aktuell**: Hermes-Cron „KaiScribe-Übung auffrischen“ 05:30 + 19:30 (ordifrei; Server-Cron `dca0d148f07b`
    → Werkbank-Lauf am Mac `~/.hermes/scripts/kaiscribe_uebung_auffrischen.sh` im Hauptordner) →
    `vm_uebung.py auffrischen`: Heute live = GitHub-Release „Latest“ (= in der Ordi eingespielt), Morgen = VERSION auf
    `origin/main` bzw. neuerer Tag, dazu 5 ältere Tags; fehlende oder von anderem Commit stammende Bauten werden am Mac
    gebaut (Wegwerf-Arbeitskopie, Vite-Basis `/v/<tag>/`) und hochgeladen, nicht mehr angebotene gelöscht – **ohne
    Neustart** (der Dienst liest `versionen.json` je Anfrage). Danach auf der VM `auffrischen.py`: ist der jüngste Tag
    ≥ 7 Tage alt, wird der jüngste Werktag der letzten 10 Tage mit ≥ 30 fertigen kp/rg-Fällen gespiegelt (`--max 200`,
    CAS nur SELECT); Tage älter als 8 Wochen gehen weg (die neuesten 3 bleiben immer, alte Tage also ≥ 4 Wochen).
    Hat sich die Live-Version geändert, zeigt die offene App „Neue Version verfügbar – neu laden“ (Abfrage alle 5 min).

## Harte Sperre (Code, keine Einstellung)

- Web: `sperreEinrichten()` vor dem ersten Render – Zwischenablage, sendBeacon, WebSocket, window.open und jedes
  fetch/XHR-Ziel außer STT/Befund-KI/Drive-Schlüssel/Übungsdienst werden abgefangen und gezählt (`uebung_test.mjs`).
- Dienst: neue Wege seit n2 `POST /api/korrektur` und seit versionen-n1 `GET/POST /api/version` (Wahl je Kürzel) (schreibt nur neben die eigene Abgabe; Test kennt die
  vollständige Endpunkt-Liste). Keine ausgehende Verbindung, kein Unterprozess, kein CAS/Brücke/Roboter/Plaza/ELGA/SpeechMagic-Import
  (`tests/offline/test_uebung.py`, 0 Aufrufe abgefangen). Der Spiegel lässt nur `SET TRANSACTION READ ONLY` + SELECT +
  ROLLBACK zu.
- STT-Deckel der Übung: 60 min/Tag je Kürzel (Aufnahme ×2 gebucht: Live-Anzeige + chirp_3), an Ordi-Tagen vor 17:00
  zusammen höchstens 20 min. Das Live-Kontingent der Ordi bleibt unberührt.

## Bedienung (Mac)

```
python3 tools/uebung/vm_uebung.py lage|beleg|start|aus
python3 tools/uebung/vm_uebung.py einspielen [--konten]      # Web bauen, Paket hoch, Aufgabe + serve
python3 tools/uebung/vm_uebung.py spiegeln 20261123          # Tag spiegeln (CAS nur lesen)
/usr/bin/python3 tools/uebung/e2e_uebung_web.py --probe      # Browser-Probe lokal, ohne Geld
```
`python3 tools/uebung/vm_uebung.py korrekturen --seit 20261127`   # Korrekturen (nur lesen, anonym)
`python3 tools/uebung/vm_uebung.py auffrischen [--trocken] [--ohne-spiegel]`   # Versionen bauen/hochladen + junger Tag
`python3 tools/uebung/vm_uebung.py einspielen` baut seit versionen-n1 fehlende Versionen gleich mit (`--ohne-versionen`: nicht)
`python3 tools/uebung/vm_uebung.py zurueck`   # voriges Paket (vor dem letzten einspielen) zurück + Neustart
`/usr/bin/python3 tools/uebung/e2e_uebung_web.py --probe --handy`   # iPhone-Größe (390×844, Touch), lokal ohne Geld

Rückweg: `vm_uebung.py zurueck` (voriges Paket) bzw. `vm_uebung.py aus` (Aufgabe aus, `tailscale serve --https=8555 off`). Live-Betrieb (EXE, Brücke, Roboter) ist
nicht berührt.
