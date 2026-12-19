# kaiscribe-ergebnis-aufzaehlung-n1 – Ergebnis als Aufzählung auch beim Diktat „in einer Wurst“ (Georg 19.12.2026)

Auftrag: Georg 19.12. (Übung „Korrigieren RH72“, Knie bds. + OSG bds.): „Warum machst du keine Aufzählungen im Ergebnis?“ –
Nachtrag Hermes 18:01: „Muss ich im Diktat Punkt nach jedem Abschnitt sagen oder kann ich einfach in einer Wurst diktieren?“ →
Wurst muss gehen. Nachtrag Georg 18:11 (Übung RH78, Hüfte): Os acetabuli und Fibroostosen am Trochanter major je eigener Punkt.

## Ursache
- `befund_regeln.ergebnis_nummerieren` nummeriert je ZEILE, ab 2 Zeilen „1. 2. 3.“ – das war richtig (der Offline-Befund
  „Mehrfach-Befund nummeriert nicht“ war ein Testfehler, siehe Nachtrag 1).
- Der Nur-Befund-Weg (`normalgeruest.live_stand`, alle_punkte) machte aus JEDEM diktierten Satz genau EINE Ergebnis-Zeile.
  Georg diktiert das Ergebnis als einen langen Komma-Satz (RH72) bzw. ganz ohne Satzzeichen (RH78) → eine Zeile, keine Nummer.
  Die alte Ansicht ließ die KI zerlegen; der Nur-Befund-Weg übernimmt wörtlich.

## Was gebaut ist (nur rg; kp per Schalter unverändert)
1. `normalgeruest.ergebnis_einheiten(satz)`: zerlegt einen diktierten Ergebnis-Satz in eigenständige Aussagen. Wortlaut wörtlich,
   nur Satzanfang groß und Punkt am Ende. Neuer Punkt nur, wenn sicher eine eigene Aussage folgt:
   - am Komma: Eigenschaftswort + Nomen („beginnende Lateralisation …“, „etwas aufgeklappter … Gelenkspalt“), Nomen am Anfang
     („Osteochondrose L5/S1“), Aussage „der Patellatilt-Winkel beträgt 13°“;
   - ohne Komma (RH78): Grad-/Größenwort mit Endung („kleines“, „geringe“ …) direkt hinter einem Befund-Nomen/Seitenwort, vor
     einem Nomen; nie hinter „Zeichen/Nachweis/Hinweis …“, nie nach Präposition („mit geringer …“).
   - bleibt am Punkt davor: „verdächtig auf …“, „vereinbar mit …“, „DD …“, „sowie …“, „mit/ohne/bei …“, „kein …“, Seite,
     Messwert, Grad, Relativsatz, Eigenschafts-Ketten („11 mm messende, nicht vollständig kalzifizierte, wolkige Kalzifikation“),
     Klammern, diktierte Ordnungszahlen („Zweitens …“), Sätze mit Doppelpunkt. Unsicher → nicht trennen.
2. Eingehängt dort, wo der Ergebnis-Punkt entsteht (`live_stand`, auch für „schwache“ Befundsätze); Schalter
   `ergebnis_aufzaehlung.kuerzel` in `nur_befund_regeln.json` (rg). K&L-Klammer hängt danach automatisch am Arthrose-Punkt.
3. `beschreibung.py` (Diagnose → Beschreibung) erkennt den diktierten Satz auch dann als Diagnose, wenn er im Ergebnis zerlegt
   steht (sonst fiel die Beschreibung im Befund weg – RH43-Knie).
4. Nebenbei: Sätze nach gesprochenem „Punkt“/„neue Zeile“ beginnen jetzt groß (`nur_befund.saetze`; vorher „… Patella. etwas …“).
5. EXE und Übung (Übungsdienst rechnet mit demselben source_code, auch die Korrigieren-Ansicht) → gleich. Keine Web-/TS-Änderung.

## Vorher / Nachher RH72 (Diktat wörtlich aus der Übung, ohne Patientendaten)
Vorher (3.35.63):
- Knie: „Zentrale Lage der Patella, etwas aufgeklappter medialer patellofemoraler Gelenkspalt, der Patellatilt-Winkel beträgt 13°,
  beginnende Lateralisation der Patella, geringe Arthrosezeichen patellofemoral, sowie am medialen femorotibialen
  Gelenkkompartiment (Arthrose Grad 2 nach Kellgren & Lawrence).“
- OSG: „Erweiterte Malleolengabel mit 13 mm, verdächtig auf das Vorliegen einer Syndesmosen-Teilruptur, geringe arthrotische
  Gelenksveränderungen des oberen Sprunggelenks, kleine Ossifikation mit 3 mm am Malleolus medialis (Arthrose Grad 2 …).“

Nachher:
```
Knie                                                   OSG
1. Zentrale Lage der Patella.                          1. Erweiterte Malleolengabel mit 13 mm, verdächtig auf das
2. Etwas aufgeklappter medialer patellofemoraler          Vorliegen einer Syndesmosen-Teilruptur.
   Gelenkspalt.                                        2. Geringe arthrotische Gelenksveränderungen des oberen
3. Der Patellatilt-Winkel beträgt 13°.                    Sprunggelenks (Arthrose Grad 2 nach Kellgren & Lawrence).
4. Beginnende Lateralisation der Patella.              3. Kleine Ossifikation mit 3 mm am Malleolus medialis.
5. Geringe Arthrosezeichen patellofemoral, sowie am
   medialen femorotibialen Gelenkkompartiment
   (Arthrose Grad 2 nach Kellgren & Lawrence).
```
RH78 (Diktat ohne Komma): 1. Geringgradige Coxarthrose rechts (Arthrose Grad 2 nach Kellgren & Lawrence). 2. Kleines 2 mm
messendes Os acetabuli als anatomische Variante. 3. Geringe Fibroostosen am Trochanter major.
Auf der VM liegt zu RH78 keine gespeicherte Korrektur (nur Abgabe Fassung 1) → Soll = Georgs Wortlaut aus dem Nachtrag.

## „Punkt“ im Diktat (Beleg)
Ein Satzende ergibt schon heute einen neuen Ergebnis-Punkt (Soll-Fall `RH72-PUNKT-NEUE-ZEILE`, OSG mit „Punkt“/„neue Zeile“ →
dieselben 3 Punkte). Einschränkung: Mit „Punkt“ getrennte reine BESCHREIBUNGEN ohne Krankheitswort („Zentrale Lage der Patella.“,
„Der Patellatilt-Winkel beträgt 13°.“, „Beginnende Lateralisation der Patella.“) gehen nach der bestehenden Regel (RH59: steht
schon eine Diagnose im Ergebnis, bleibt reine Beschreibung im Befund) in den Befund, nicht ins Ergebnis. In der Wurst stehen sie
im Ergebnis. → Frage an Georg im Abschluss; nicht eigenmächtig geändert (Georg-Regel).

## Regel-Register / Soll-Fälle
- Neue Regel `nb-ergebnis-aufzaehlung` (Pflicht-Regel in `test_regel_register.py`); Prüfwort `georg-live-check` nachgezogen
  (Kopfzeile `live_stand` mit `aufzaehlen=False`).
- Neue Soll-Fälle: `RH72-ERGEBNIS-AUFZAEHLUNG` (beide Abschnitte), `RH78-NEBENBEFUND-EIGENER-PUNKT`, `RH72-PUNKT-NEUE-ZEILE`,
  `ERGEBNIS-KOMMAKETTE-EINZEL` (eine Untersuchung), `ERGEBNIS-EIN-PUNKT-KOMMA` (1 Punkt ohne Nummer), `RH78-KP-UNVERAENDERT`.
- Nachgezogen (gewollt, von Hand geprüft): `RH43-ERGEBNIS-JE-UNTERSUCHUNG` – Knie „Geringe Fibroostosen …, marginale
  patellofemorale Gelenksarthrose.“ → 2 Punkte. Kein anderer der 276 bestehenden Fälle hat sich geändert.

## Tests (Hetzner, Fake-Tk, 19.12. ~18:30–19:10)
Ganze Offline-Liste aus test.yml (132 Tests) grün, darunter Soll-Fälle 282/282, Regel-Register, Qualitäts-Gate, Übungs-Parität,
Nur-Befund, Diagnose-Beschreibung. Nicht hier: tsc/eslint (keine TS-Änderung), Browser-Übung, EXE-Bau, Windows-UI-Test, VM-Probe →
Einspiel-Folgeauftrag. Arbeitsdateien: `~/cj/work/kaiscribe-ergebnis-aufzaehlung-n1/` (Nachstellung, Fall-Erzeugung, Testlogs).

## Einspielen
Folgeauftrag `kaiscribe-ergebnis-aufzaehlung-n1-einspielen` (Brief `FOLGEJOB-KAISCRIBE-ERGEBNIS-AUFZAEHLUNG-N1-EINSPIELEN.md`):
Version vergeben, Release bauen, Freigabe-Gates + Windows-UI-Test, VM-Probe RH72/RH78, Übung gleiche Version, Tausch X: im
nächsten freien Fenster (Wochenende) mit Rückweg; wartende Tausch-Kette auf die neue Version umstellen.

## Abschluss
Das Ergebnis wird jetzt auch dann aufgezählt, wenn in einem Stück diktiert wird – „Punkt“ sagen ist nicht nötig.
RH72 vorher: je Untersuchung ein langer Satz. Jetzt: Knie 5 Punkte, Sprunggelenk 3 Punkte, die Arthrose-Klammer steht beim Arthrose-Punkt.
RH78: Coxarthrose, Os acetabuli und Fibroostosen am Trochanter major sind je ein eigener Punkt.
Was zusammengehört, bleibt zusammen („Erweiterte Malleolengabel …, verdächtig auf …“); im Zweifel wird nicht getrennt, nichts dazuerfunden.
„Punkt“ oder „neue Zeile“ im Diktat gehen weiterhin und ergeben ebenfalls einen neuen Punkt.
Gilt für rg im Programm, in der Übung und in der Korrigieren-Ansicht; kp bleibt wie bisher.
Alle 282 Musterfälle grün (6 neue, RH43-Knie jetzt 2 Punkte). Das Einspielen (neue Version, Übung gleich) läuft als eigener Auftrag im nächsten freien Fenster.
Frage an Georg: Sagt man „Punkt“ nach „Zentrale Lage der Patella“, landet diese reine Beschreibung im Befund, nicht im Ergebnis. Soll sie dann auch ins Ergebnis?
