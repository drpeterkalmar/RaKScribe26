# kaiscribe-geruest-n2 – Gerüst vor dem Diktat: EXE bauen + einspielen, Übung-Live-Ansicht, Plaza-Mitlauf (Phase 2)

Folge von `kaiscribe-geruest-unauffaellig-plaza-n1` (Georg 11.12.2026). Bericht: `BERICHT-KAISCRIBE-GERUEST-UNAUFFAELLIG-PLAZA-N1.md`,
Brief: `/home/hermes/cj/briefs/kaiscribe-geruest-unauffaellig-plaza-n1--kaiscribe-geruest-unauffaellig-plaza-n1.md` (gilt weiter,
inkl. VERBOTEN-Liste und NACHTRAG Georg 18:21 „alle Regionen rechts mit Normalbefund beim Öffnen, links live geändert“).
Startet NACH dem Einspiel-Job von 3.35.11 (`kaiscribe-knie-ganzbein-n1-einspielen`); dessen Ergebnis nicht überschreiben.
Kosten knapp halten (Vorlauf hat 9 $ statt 2,7 $ gebraucht): kein Erledigtes wiederholen.

## Stand (in main, Version siehe Bericht)
Phase 1 im Code und grün (97 Python-Gates, Web 101/101 + 90/90): `source_code/normalgeruest.py`, EXE-Anbindung in
`RaKScribe.py` (Gerüst beim Öffnen, grau = eingesetzt, Live-Check rechts entprellt 1,5 s ohne Modell, diktierte Sätze
farbig, Team-Tagesliste `X:\KaiScribe\Daten\team`), `pipeline.py` (Normal-Bypass „Alles/Rest unauffällig“, Ergebnis b,
KI-Prüfzeile „<Modul>: <Wert> – bitte prüfen“), Regel-Register (Quelle Georg 11.12.2026), Rollback `GERUEST_AUS = alle`.
Tests: `tests/offline/test_geruest_unauffaellig.py`, `tests/offline/test_geruest_ui.py`.

## 1. EXE + Einspielen (Update-Fenster, WE ok)
- Release der Version aus dem Bericht bauen (build-exe.yml per API-Token, siehe Memory release-vom-hetzner), Windows-UI-Test.
- Tausch auf X: nach Tausch-Abmelde-Ablauf; Abnahme 451898 (nie vidieren): Knie+Ganzbein+Schulter „Alles unauffällig“,
  „Schulter: geringgradige Omarthrose. Rest unauffällig.“, „Schulter nicht durchgeführt“ (Team-Zeile da?), Mammo unverändert.
- Logzeilen `[GERÜST]` prüfen; Kosten je Befund aus nutzung (vorher/nachher, 1 Tag) im Bericht nennen.

## 2. Übung gleich wie EXE
- Die Übung rechnet mit der Python-Kette der Version (/api/befund) → Befehle/Ergebnis (b) kommen mit. Offen: die
  Browser-Ansicht „Gerüst beim Öffnen + Live-Check rechts grau/farbig“ in `web_app`/`tools/uebung` nachziehen (Logik aus
  `normalgeruest.live_stand`, keine eigene JS-Logik erfinden – per API liefern). Paritäts-Gate `tools/uebung/paritaet.py`
  um die drei Abnahmefälle erweitern. Browser-Check nur am Mac (Hetzner: kein Browser). Übung RH57/RH9 nachspielen.

## 3. Phase 2 Plaza-Mitlauf (bauen, 1 Woche nur protokollieren)
- `config.ini PLAZA_MITLAUF` (Standard `X:\KaiScribe\Daten\plaza`) ist angelegt, Code fehlt noch.
- NUR C-FIND/Lesen wie weiche/fehlt_pruefen.py (Serienliste des Tages: BodyPart, Laterality, SeriesDescription, Anzahl),
  im Hintergrund, nie warten, Latenz messen; je Auftrag CAS vs. Plaza vs. Diktat protokollieren, abends Auswertung je
  Gerät in Datei. KEINE Wirkung im Befund. Kein C-MOVE/C-GET/C-STORE, keine Bilder, nichts schreiben.
- Nach 1 Woche Bericht an Georg + Kanban-Karte (--grund freigabe) zum Scharfschalten.
