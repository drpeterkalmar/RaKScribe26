# Bericht kaiscribe-senf-vorschlag-wie-sm-n1 – Kompakt: auffälliger Senf als Befund-Vorschlag (wie im SpeechMagic-Fenster)

**Auftrag:** Peter 16.12.2026 (RaK Senf), RH 79 clavl: Kompakt zeigte Normaltext + „Unauffällige Darstellung der Clavikula“ + rot
„Senf auffällig – Befund bitte diktieren“, das SM-Fenster dagegen den Senf als Befund. „Warum machst du es nicht so wie im
SpeechMagic-Senf?“ – Nachtrag 11:22: „So kann ich KaiScribe Kompakt nicht verwenden, bitte endlich fixen.“ = Tausch in der Ordi-Zeit erlaubt.
**Version:** 3.35.32 (main 79f4080, enthält 3.35.31 „Punkt“-Fix). **Live:** siehe Abschnitt Einspielen.

## Was jetzt anders ist (source_code/kompakt.py, EXE + Übung gleich)
- **Senf auffällig** für eine Untersuchung → in DIESEM Abschnitt statt Normaltext der Senf-Befund (+ „Nebenbefund: …“) als Befund und der
  Senf-Ergebnissatz als Ergebnis, Titel vom Senf. IB-Lab-Sätze (FROG-Winkel usw.) setzt die bestehende Kette dazu.
- Sichtbar als Vorschlag: Senf-Zeilen im Feld **senf-gelb hinterlegt** (`KP_SENF_TAG`, nur Anzeige, geänderte/diktierte Zeilen verlieren die
  Farbe); Fußleiste „⚠ Senf übernommen – bitte prüfen (Titel)“ – nie im Text. „Übernehmen“ ohne Diktat schickt den Vorschlag (keine Prüfzeile,
  die anhält, außer echten Abgleich-Widersprüchen).
- **Kein Senf-Ergebnis** → Ergebnis leer + rote Prüfzeile „Senf ohne Ergebnis – Ergebnis bitte ergänzen“ (nie aus dem Befund erfunden).
- **Senf unauffällig** → Normalgerüst wie bisher. Mammo/DEXA unverändert.
- Nie im Befund: Metasatz-Klammern „(nur visuell, nicht gemessen)“, Abgleich-Klammern „(RBfracture: …)“/„(IB Lab …)“/„(Rho …)“/„(Vara …)“,
  🔴, „(Vergleich: …)“ und die Vergleichszeile (→ Fußleiste), Status-Präfix „unauffällig:“, Senf anderer Untersuchungen (Zuordnung je
  Untersuchung wie seit RH 137). ⚠-Abgleichzeilen bleiben rote Prüfzeilen.
- Senf kommt erst, nachdem Peter schon geändert hat → sein Text bleibt, wie bisher nur Prüfzeilen; Fußleiste zeigt dann den Senf-Text
  (nicht „übernommen“).
- Rückweg ohne neue Version: `config.ini` `KOMPAKT_SENF = hinweis` (= 3.35.30: immer Normaltext + „Senf auffällig“-Prüfzeile).

## RH 79 jetzt im Kompakt-Fenster (Nachbau mit der echten Senf-Ablage)
```
## Röntgen der linken Clavicula

## Befund
AC-Gelenksarthrose links mit Randanbauten am Acromion und an der lateralen Clavicula, geringer Hochstand der lateralen Clavicula (projektionsabhängig, Tossy I–II nicht sicher abgrenzbar).

## Ergebnis
AC-Gelenksarthrose links.
```
Fußleiste: „⚠ Senf übernommen – bitte prüfen (Röntgen der linken Clavicula)“, „Senf Vergleich: ohne Voraufnahme“. Keine Prüfzeile.

## Nachbau aller Kompakt-Fälle von heute mit Senf (VM, nur lesen; `tools/vm/_diag/senf_vorschlag_faelle.py --tag 20261216`)
| RH | Untersuchung | Senf | 3.35.30 | 3.35.32 |
|---|---|---|---|---|
| 11 | hür | unauffällig | Gerüst | Gerüst (gleich) |
| 14 | fussr | unauffällig (+ FROG) | Gerüst + Prüfzeilen | gleich |
| 22 | bü (+ za24 ohne Vorlage) | auffällig | Gerüst + „Senf auffällig“ | Senf-Befund/-Ergebnis (Tendinosis calcarea), za24-Senf in der Fußleiste |
| 42 | fuss2 | auffällig | Gerüst + „Senf auffällig“ | Senf-Befund + FROG-Satz, Ergebnis Senf + FROG |
| 79 | clavl | auffällig | Gerüst + „Senf auffällig“ | wie oben |
| 91 | fingl | auffällig | Gerüst + „Senf auffällig“ | Senf (Fremdkörper DD Ausrissfragment MCP I) |

## Tests / Freigabe
- Soll-Fälle neu: `RH79-KP-SENF-VORSCHLAG`, `RH91-KP-SENF-VORSCHLAG`, `RH42-KP-SENF-FROG` (maskiert, FROG beidseits), `KP-MEHRFACH-EINE-AUFFAELLIG`,
  `KP-SENF-OHNE-ERGEBNIS`; `KP-LWS-FUNKTION`/`RH80-KP-OEFFNEN` auf die neue Regel; `RH137-KP-OEFFNEN` unverändert grün (Senf unauffällig).
  Regel `kp-senf-vorschlag-auffaellig` neu, `kp-senf-nie-im-befund` angepasst.
- test_kompakt, test_kompakt_lws_becken, test_kompakt_ui (+ Senf-Farbe), test_uebung_geruest, Windows-UI Fall K nachgezogen; Web-Testfälle neu
  erzeugt (TS ≡ PY grün). Offline-Sammlung (114) grün bis auf die bekannten Mac-Ausfälle (maske_ablauf, live_anzeige_aus,
  sm_waechter_absturz; deploy_guard nur unter 3.14).
- **Freigabe-Beleg 3.35.32 GRÜN** (`docs/freigabe/3.35.32.md`): Soll 88/88, Browser 77/77, Browser-Probe, Nur-Befund-Aufnahme, VM-Gate (660/660).
- Release 3.35.32 (Latest), KaiScribe.exe 57 376 444 B, SHA256 `6aae0693…024933`; Windows-UI-Test grün; CI-Tests + Pages grün.
- **Probe mit echter Aufnahme am Testpatienten 451898: NICHT gelaufen** – Büro-PC casws14 seit 3 Tagen offline (Tailscale), die CAS-Abnahme
  geht nur dort. Kanban #825 (tun): nachholen, sobald er da ist. Der Diktat-/Aufnahme-Weg selbst ist unverändert; geändert ist nur der
  Vorschlag beim Öffnen (deterministisch, ohne Aufnahme) – belegt durch Windows-UI-Test (echte EXE) + Nachbau der echten Fälle.

## Einspielen
- Stand 16.12. 14:18: live auf den Ordi-PCs noch **3.35.30** (casws08/10, rakclient04). Kein Tausch in der Ordi-Zeit: es wurde laufend
  diktiert (letzte Ablage vor 7 min, keine ruhige Lücke), und die Probe mit echter Aufnahme (451898) fehlt noch (casws14 offline) –
  Peters Bedingung im Nachtrag war „Probe mit echter Aufnahme ok“.
- Tausch läuft mit dem schon eingereihten Abend-Job **kaiscribe-punkt-satzende-n1-einspielen** (ab 20:10, Ordi exklusiv): Nachtrag gesetzt
  → spielt **3.35.32** statt 3.35.31 ein (enthält beide Fixes), Ruhe-Sperre, Sicherung + Rollback, danach RH-79-Abnahme und Meldung an Peter.
- Kanban #825: Probe 451898 nachholen, sobald casws14 wieder online ist.

## Abschluss
Senf im Kompakt-Fenster ist gebaut (Version 3.35.32), alle Tests und Soll-Fälle grün.
RH 79 sähe jetzt so aus: Befund „AC-Gelenksarthrose links mit Randanbauten am Acromion und an der lateralen Clavicula,
geringer Hochstand der lateralen Clavicula (…)“, Ergebnis „AC-Gelenksarthrose links.“ – gelb hinterlegt als Senf-Vorschlag,
unten der Hinweis „Senf übernommen – bitte prüfen“. „Übernehmen“ ohne Diktat übernimmt den Senf.
Unauffälliger Senf → wie bisher das graue Normalgerüst. Senf ohne Ergebnis → Ergebnis leer + rote Prüfzeile.
Live: noch nicht – heute wurde laufend diktiert und der Büro-PC für die Probe mit echter Aufnahme ist offline.
Eingespielt wird 3.35.32 heute ab 20:10 automatisch (mit Sicherung), danach kommt die Meldung.

Arbeitsdateien: `~/cj/work/senf-vorschlag-wie-sm-n1/` (Senf-Abzüge maskiert, Tausch-Skripte, Freigabe-Log).

## Nachtrag 22.12.2026 (kaiscribe-abnahme-451898-buero-pc-n1)
- CAS-Probe 451898 am Büro-PC nachgeholt, 3.35.76: grün, storniert, #825 zu. Details: BERICHT-KAISCRIBE-ABNAHME-451898-BUERO-PC-N1.md.
