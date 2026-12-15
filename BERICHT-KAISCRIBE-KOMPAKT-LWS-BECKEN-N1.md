# Bericht kaiscribe-kompakt-lws-becken-n1 – Kompakt: doppelter LWS-Titel, Senf als Becken-Befund (RH 137, 15.12.2026, kp)

## Ursache (belegt: Log `X:\KaiScribe\Programm\rakscribe.log` + Senf-Ablage RH 137, über die VM gelesen, nur Struktur)
- 17:01–17:03 dreimal das Kompakt-Fenster geöffnet und wieder geschlossen (`abgebrochen (fenster_zu)`), diktiert wurde danach in
  SpeechMagic (17:03:59). Für das Becken hat Peter in KaiScribe **nichts diktiert** – das Fenster zeigte nur den Vorschlag beim Öffnen.
- Log: `Leistungen 20261215137: lwsmf(funktionsaufnahmen_der_lendenwirbelsäule), bü(beckenübersicht_stehend)` →
  `Vorschlag … neu aufgebaut: 24 Zeilen – Gerüst 7, Senf 1, Prüfen 1` (Nachbau mit 3.35.29: genau dieselben Zahlen und Texte).
- Senf-Ablage: EINE Zeile für beide Untersuchungen `RH 137 · lwsmf,bü · unauffällig: LWS … Instabilitätszeichen … Becken im Stehen …
  (nur visuell, nicht gemessen). (Vergleich …)`, Titel je Kürzel von der VM.
- A (Titel doppelt): „LWS mit Funktionaufnahmen“ wird seit kaiscribe-funktion-n1 in zwei Untersuchungen geteilt (Grund- + Funktions-
  Vorlage) – mit demselben CAS-Kürzel. Der Kompakt-Weg gab beiden den Senf-Titel → zweimal „Röntgen der LWS in 2 Ebenen mit Funktionsaufnahmen“.
- B (Senf im Becken): Kompakt nahm Senf als Basis; die Kombi-Zeile ging als Ganzes an EINE Untersuchung (Titelwort-Zuordnung kannte „LWS“
  nicht, nur Wörter ab 4 Buchstaben → „Becken“ gewann). Der Status „unauffällig:“ in der Zeile wurde nicht als Status erkannt.
- C: Folge von B (Senf-Abschnitt ohne Ergebnis → Prüfzeile).

## Fix (KaiScribe 3.35.30, `source_code/kompakt.py`, EXE + Übung gleich)
- LWS/HWS mit Funktionsaufnahmen = **EIN Abschnitt** „… in 2 Ebenen mit Funktionsaufnahmen“: Normaltext 2 Ebenen + Funktion, EIN Ergebnis
  „Regelrechte Darstellung der LWS. Kein Hinweis auf eine segmentale Instabilität.“ Nie zwei Abschnitte mit gleichem Titel.
  Das Gerüst von rg bleibt zweiteilig (wie nach dem Diktat).
- **Senf nie im Befund** (Entscheid 10.12.): jede Untersuchung bekommt ihren Normaltext (Titel weiter vom Senf). Der Senf-Text steht in der
  Fußleiste („Senf Röntgen des Beckens (unauffällig): …“). Auffälliger Senf → rote Zeile „⚠ Prüfen: Senf auffällig – Befund bitte diktieren“
  (nie still Normaltext über einem auffälligen Senf). Senf nach Peters Änderungen: nur noch Prüfzeilen, keine Senf-Sätze.
  Bleiben wie bisher: Mammo-Vorbefund der VM (3.35.27), Vara-Zeile, ⚠-Zeilen des IB-Lab-/Vara-Abgleichs.
- Kombi-Senf-Zeilen werden je Satz zugeordnet (LWS-Satz → LWS, Becken-Satz → Becken), auch für die Fußleiste.
- Rückweg ohne neue Version: `config.ini` `KOMPAKT_SENF = befund` (alter Weg, Senf als Basis).

## Betroffene Fälle (alle Kompakt-Vorschläge mit Senf seit 09.12., beide Logs, Nachbau alt/neu am Mac)
Senf-Text stand im Kompakt-Befund (so war Kompakt bisher gebaut) bei: 09.12. – RH 44 (Auftrag 04.12.), RH 57, RH 111, RH 123;
10.12. – RH 66, RH 166, RH 173 (Aufträge vom 09.12.); 15.12. – RH 54, RH 137. Doppelter Titel und LWS-Satz im Becken nur bei RH 137.
RH 60 (Mammo) war schon richtig. Mit 3.35.30: 0 von 10 mit Senf-Sätzen im Befund, 0 doppelte Titel.
An anderen Tagen (11.–14.12.) wurde Kompakt nicht geöffnet.

## Tests / Freigabe
- Neu `tests/offline/test_kompakt_lws_becken.py` (20 Prüfungen, in test.yml); Soll-Fälle `RH137-KP-OEFFNEN` (maskiert), `KP-LWS-FUNKTION`
  (LWS + Funktion allein, Senf auffällig), `KP-LWS-FUNKTION-BECKEN`; Regeln `kp-senf-nie-im-befund`, `kp-funktion-ein-abschnitt`.
  RH57/RH80-KP-OEFFNEN, test_kompakt(_ui), test_uebung_geruest, Windows-UI Fall K auf die neue Regel umgestellt.
- Offline-Sammlung: grün bis auf die 4 bekannten Mac-Ausfälle (deploy_guard/yaml, sm_waechter_absturz, maske_ablauf, live_anzeige_aus).
- **Freigabe-Beleg 3.35.30 GRÜN** (`docs/freigabe/3.35.30.md`): Soll 82/82, Browser 76/76, Browser-Probe, Nur-Befund-Aufnahme, VM-Gate.
  Windows-UI-Test 159/159. Release 3.35.30 = Latest, KaiScribe.exe 57 368 810 B, SHA256 `7dcea36b…51fc4a`.

## Einspielen
- 22:35 `vm_tausch.py exe 3.35.30 …` (nach Ordi-Schluss, Ruhe: letzte Ablage vor 310 min, kein Diktat): `KS_TAUSCH=ok`.
  Davor lief auf X: **3.35.29** (zwischen 22:20 und 22:35 von anderer Seite getauscht, sha 99b4523268e6 = Release 3.35.29).
  Sicherung `KaiScribe.exe.vor3.35.30-20261215-223549.alt`; Rückweg `python3 tools/buero/vm_tausch.py zurueck` → 3.35.29.
- Arzt-PCs (CASWS08/10) holen 3.35.30 beim nächsten CAS-Start. Übung aufgefrischt: Heute live = 3.35.30, Parität 618/618 grün.
- Folgejob `kaiscribe-sm-becken-n1-einspielen` (wartet): Hinweis im Brief, die EXE nicht erneut zu tauschen.

## Offen
- Erster echter kp-Kompakt-Fall morgen im Log: `[KOMPAKT] Vorschlag … Gerüst N` ohne „Senf“ (außer Mammo), keine doppelten Titel
  (`python3 tools/vm/x_lauf_mac.py tools/vm/_diag/kompakt_senf_tag.py 20261216`).
- Nach Peters Diktat in KaiScribe bleibt LWS + Funktion wie bisher zweiteilig (Diktat-Weg kaiscribe-funktion-n1) – nur der Vorschlag beim Öffnen ist jetzt einteilig.

Arbeitsdateien: `~/cj/work/kompakt-lws-becken-n1/` (Diagnose, Nachbau, Soll-Skript, Freigabe-Log).

## Abschluss
Ursache: „LWS mit Funktion“ zählt KaiScribe als zwei Untersuchungen, und beide bekamen denselben Titel; der Senf-Satz (LWS + Becken in einer Zeile) landete als Befund beim Becken.
Neu: LWS mit Funktionsaufnahmen ist ein Abschnitt mit einem Ergebnis („Regelrechte Darstellung der LWS. Kein Hinweis auf eine segmentale Instabilität.“).
Das Becken bekommt seinen Normaltext.
Senf steht nie mehr im Befund, nur unten in der Fußleiste; ist der Senf auffällig, steht eine rote Prüfzeile „Senf auffällig – Befund bitte diktieren“.
Betroffen (Senf-Text im Kompakt-Befund): 09.12. RH 44, 57, 111, 123 · 10.12. RH 66, 166, 173 · 15.12. RH 54, 137; doppelter Titel nur RH 137.
Mit der neuen Version: 0 von 10.
Alle Tests und die Freigabe sind grün.
Live: ja, KaiScribe 3.35.30 seit 22:35 auf X:, die PCs holen sie beim nächsten Start.
