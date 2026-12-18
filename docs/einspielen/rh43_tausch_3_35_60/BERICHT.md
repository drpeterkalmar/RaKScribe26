# kaiscribe-rh43-tausch-3-35-60 (Fr 18.12.2026, 22:58–23:30, Hetzner)

Auftrag `FOLGEJOB-KAISCRIBE-RH43-TAUSCH-3-35-60.md`. Stand: **3.35.60 noch nicht auf X:** (X: = 3.35.56, sha e54c160ff885).

## 1. Tausch – weiter belegt
- Release-EXE 3.35.60 frisch geladen (`~/cj/work/kaiscribe-rh43-tausch-3-35-60/exe/`, `gh` fehlt am Hetzner → curl):
  57 758 998 B, SHA256 `006ce572…44bb4` = Soll. `freigabe.py ok 3.35.60 --commit 3.35.60` → OK.
- `vm_tausch.py exe 3.35.60 …` 23:01 (Hochladen einmal gescheitert, sofort wiederholt), 23:03, 23:21: jedes Mal
  `KS_TAUSCH=belegt` („nicht umbenennbar“). Wächter CASWS08 „laeuft“ (3.35.56, alter_min 0); alle anderen PCs beendet.
  Letzte Diktat-Ablage > 9 h her. Keine Gewalt, kein Fernzugriff auf CASWS08 (Peter 17:12: „alle heimgegangen“).
- Rückweg unverändert: `KaiScribe.exe.vor3.35.56-20261218-051046.alt` (sha 0e75321e7a71). Rückweg-Test (zurueck → wieder
  3.35.60) erst nach gelungenem Tausch möglich → in der Tausch-Kette (unten).
- **Eine Tausch-Kette statt zwei:** `kaiscribe-3-35-59-tausch-wiederholen-3` hatte schon Glied 4 eingereiht (Ziel 3.35.60, alle 2 h,
  bis Mo 21.12. 06:20, nie hart beenden). Glied 3 per Nachtrag angehalten (keine eigenen Versuche, keine weiteren Glieder);
  Glied 4 bleibt die einzige Kette und hat per Nachtrag die RH43-Pflichten bekommen (Rückweg-Test, Kontrolle am echten rg-Fall,
  Antwortzeile RH43). Kein Dauer-Polling (Peter: „NICHT dauerlaufen, Folgejob +2 h“).
- Kanban **#859** (peter, vorort): „KaiScribe auf CASWS08 schließen (nicht mitten im Diktat)“, Frist 21.12.

## 2. VM-Probe mit genau dieser EXE – grün
Gast auf der Automaten-VM (rakauto, Interactive-Task, EXE von GitHub geladen, SHA geprüft), kein CAS, kein X:-Schreiben
(`spracherkennung.json`-Hash und X:-EXE vorher = nachher). Skripte: `probe/gp_rh43.py`, `probe/gp43.ps1`.

| Fall | Leistungen | Abschnitte | Ergebnis je Abschnitt | bds-Regionswort im Text | Traceback |
|---|---|---|---|---|---|
| Soll RH43-ERGEBNIS-JE-UNTERSUCHUNG | schub, knieb | 2 | ja/ja | nein | 0 |
| RH43 (Tag 18.12., echte Leistungen) | schult2, knie2 | 2 | ja/ja | nein | 0 |
| RH10 | th | 1 | ja | nein | 0 |
| RH16 | knie2, bü, hü2 | 2 | ja/ja | nein | 0 |
| RH22 | bühü | 1 | ja | nein | 0 |
| RH28 | kniel | 1 | ja | nein | 0 |
| RH46 | lws, bü, hüop, za24 | 2 | ja/ja | nein | 0 |
| RH53 | th, schult2, hand2, vofu2 | 4 | ja×4 | nein | 0 |
| RH78 | hür | 1 | ja | nein | 0 |

9/9 ohne Fehler: Nur-Befund aktiv, Diktat eingearbeitet, EOL „fertig“ → Vidierliste, Ablage geschrieben, 0 Traceback.
Soll-Fall RH43 im Detail: beide `## Ergebnis` **wörtlich gleich dem Soll** (Schulter 1. Tendinose, 2. AC-Gelenksarthrose; Knie
Fibroostosen …); AC-Satz bei der Schulter, nicht beim Knie; Titel „Schultergelenk/Kniegelenk beidseits in 2 Ebenen“, im Text kein
„Schulter beidseits“/„Kniegelenk beidseits“. Hinweisleiste: genau 1 Zeile je Abschnitt. Unterschied zum Soll nur in den
zwei Befund-Sätzen, die die **echte** KI (Diagnose → Beschreibung) formuliert – das Soll ist mit einer Attrappe gebaut, erwartet.
kp: nicht in der Probe (3.35.60 enthält die kp-Evolution noch nicht; kp unverändert, belegt durch Soll `RH43-KP-AUS` in der
Freigabe 3.35.60).

## 3./4. Übungs-Programm einspielen, Übung live, Browser-Check – an den Mac übergeben
`vm_uebung.py einspielen` und `auffrischen` bauen die Web-App (npm/vite); am Hetzner gibt es kein `node_modules` und keine Builds,
Browser ebenso nicht. Daher Folgejob **`kaiscribe-rh43-uebung-3-35-60-mac`** (Mac-Werkbank, `--after` diesem Job, Antwort `keine`,
`FOLGEJOB-KAISCRIBE-RH43-UEBUNG-3-35-60-MAC.md`): einspielen (Gate Pflicht) → `paritaet --tag 20261215` grün → auffrischen
(Heute live = 3.35.60 = Release Latest) → `e2e_uebung_web.py --soll` (ein Browser, stumm); nicht in den Cron-Fenstern
05:40–06:35 / 20:40–21:35. Ergebnis in `UEBUNG_MAC.md` hier daneben. Bis dahin bleibt Cron dca0d148f07b rot (bekannt, Ursache
wie im Auftrag: VM-`prog` vor dd4b77e).

## 5. Kontrolle am echten rg-Fall
Erst nach dem Tausch möglich → Glied 4ff der Tausch-Kette (Nachtrag gesetzt: `tools/vm/x_lauf_hetzner.py`, nur lesen).

## Offen
- Tausch (CASWS08) – Kette alle 2 h bis Mo 21.12. 06:20; Karte #859.
- Übung einspielen/live + Browser-Check – Mac-Folgejob.
- Rückweg-Test und Kontrolle – nach dem Tausch, in der Kette.

## Abschluss
KaiScribe 3.35.60 läuft noch nicht in der Ordi: Am PC CASWS08 ist KaiScribe seit Nachmittag offen, deshalb lässt sich die Datei nicht tauschen (3 Versuche bis 23:21).
Ich beende dort nichts mit Gewalt. Ein automatischer Versuch läuft alle 2 Stunden bis Montag früh.
Die neue Version ist auf der VM geprüft: 9 von 9 Probefällen fehlerfrei, kein Absturz.
Schulter bds und Knie bds bekommen jetzt je ein eigenes Ergebnis, ohne „beidseits“ im Text, mit AC-Satz bei der Schulter (nur rg).
Die Übung wird am Mac auf 3.35.60 umgestellt (eigener Folgeauftrag).
👉 KaiScribe am PC CASWS08 schließen (nicht mitten im Diktat), bis Mo 21.12. früh – dann tauscht es beim nächsten Versuch.
