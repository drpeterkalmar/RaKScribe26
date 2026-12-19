# Bericht kaiscribe-diagnose-beschreibung-n12 — Stufe 5 „selbst üben bis stimmig“ (Fix-Runde „Offen → n12“ + Gutachter g9)

Arbeitsdateien: `~/cj/work/kaiscribe-diagnose-beschreibung-n12/` (Hetzner): feste Runde `r42_fest.json`, Gutachter `g9.json`
(`--alt g8.json`), Soll-Kandidaten `soll_neu_n12.json` (Bau `soll_bau.py`, Einspielen `soll_upd.py`), neu `p1.py` (P1-Parität
EXE-Sitzung ≡ Übung ≡ Soll für einzelne NB-Fälle, der ganze `test_nur_befund_exe.py` braucht > 170 s). Übrige Hilfen wie n11
(Pfade auf n12, `daten` = Link auf n5). Georg-Fragen (Kanban #864) weiter ohne Antwort → Venen-Satz, „Zweitens“-Reihenfolge,
RH94 unverändert.

## Runden

| Runde | Was | Ergebnis |
|---|---|---|
| r42 | feste Runde nach Fix | **326/326 fest grün, fest rot 0**; gegenüber r41 genau 1 Text geändert (RH73) |
| g9 | Gutachter, nur geänderte Texte (Rest aus g8) | **297/326 stimmig = 91,1 %** (g8: 296), RH73 neu stimmig, 0 schlechter |

Gates (`gates.sh`) grün: **Soll 276/276** (3 neu) inkl. kp, Parität, befund_regeln PY + TS, Qualitäts-Gate, Regel-Register.
P1 (`test_nur_befund_exe.py`, EXE-Sitzung ≡ Übung ≡ Soll) für alle 162 Nur-Befund-Soll-Fälle grün (p1.py in Teilen).

## Erledigt

- **Gesprochener Titel wählt die Vorlage** (RH73): Beginnt das Diktat mit „Hüftgelenk beidseits in 2 Ebenen.“ und die CAS-Leistung
  ist „Becken“, baut der Nur-Befund-Weg das Gerüst mit der Hüft-Vorlage (Titel wie gesprochen, Seite aus dem Titel) – wie Georgs
  vidierter Befund. Gegenrichtung („Beckenübersicht stehend.“ bei CAS „Hüftgelenk“) ebenso. Grenzen: nur Becken ↔ Hüftgelenk,
  nur EINE Untersuchung, nicht mit IB-Lab-Sätzen, nie Prothese/Kombi (die bleiben bei der CAS-Vorlage), nicht nach Hand-Änderung.
  Hinweis „Vorlage nach gesprochenem Titel: … statt … (CAS: …)“. Code: `normalgeruest.vorlage_nach_titel`, aufgerufen in
  `nur_befund.fall_rendern` (EIN Weg für EXE-Sitzung und Übung).
- **Alt-rotes `test_nur_befund_exe` P1** (NB-N8-AC-LUXATION-KP): Ursache war nicht die EXE – EXE-Sitzung ≡ Übung. Der Soll-Text
  enthält den K&L-Satz aus dem Beschreibungs-Schritt (Attrappe), der Fall war aber nicht als `soll_mit_ki` markiert; P1 rechnete
  deshalb ohne Beschreibung. Markierung gesetzt → grün.
- Soll-Fälle: 3 neu (`NB-N12-HUEFT-TITEL-BECKEN-KP`, `NB-N12-HUEFT-TITEL-RECHTS`, `NB-N12-BECKEN-TITEL-HUEFTE`), 1 bewusst
  nachgezogen (`NB-N11-RHO-BECKEN` – jetzt Hüft-Vorlage, mit `soll_geaendert`).

## Rest „nicht stimmig“ (g9): 29 = 21 Mammo (§14 nur auf Georgs Wunsch) + 8 Georg-Fälle

- Georg-Fragen #864: RH49, RH24 04.12. (Venen-Satz, georg-tvt-ansonsten-1812); RH101, RH46, kp RH11 („Zweitens“,
  georg-ergebnis-einfuegen); RH94 (hochgradig vs. mäßiggradig).
- Georg-Regel K&L-Klammer (Regel 69): RH66, kp RH9 – unverändert.
- **Ohne Georg-Fälle und Mammo: 0 offen** (vorher 1) → Ziel 0 Regelverstöße und ≥ 98 % erreicht.

## Offen

- Gesehen, nicht geändert (kein Übungsfall): „Hüftprothese links in 2 Ebenen.“ als erster Satz gilt nicht als Titel und landet als
  Befundsatz – erst angehen, wenn ein echter Fall es zeigt.
- Nach Georgs Antwort auf #864: Venen-Satz, „Zweitens“-Reihenfolge, RH94. **Kein weiterer Übungs-Folgejob eingereiht** (nur noch
  Georg-Fälle offen); nach der Antwort neu beauftragen.

Einspielen: `kaiscribe-diagnose-beschreibung-n10-einspielen` lief schon (kein Nachtrag möglich) → Folgejob
`kaiscribe-diagnose-beschreibung-n12-einspielen` danach (Brief `FOLGEJOB-KAISCRIBE-DIAGNOSE-BESCHREIBUNG-N12-EINSPIELEN.md`,
eine Version für n11 + n12, kein Doppel-Tausch).

## Abschluss

Der Prüfarzt (KI-Gutachter) findet jetzt 297 von 326 Übungsbefunden stimmig (vorher 296). Feste Regelverstöße: weiterhin 0.
Neu: Sagt der Arzt zu Beginn „Hüftgelenk beidseits in 2 Ebenen“, obwohl im Auftrag nur „Becken“ steht, nimmt KaiScribe die
Hüft-Vorlage mit genau diesem Titel – wie in Georgs Befund. Umgekehrt (Becken gesagt, Hüfte im Auftrag) genauso.
Ohne Mammo und ohne die offenen Fragen an Georg ist jetzt kein Befund mehr offen.
Offen sind nur noch 8 Befunde, die von Georgs Antwort abhängen (Venen-Satz nach Thrombose, „Zweitens“-Reihenfolge, hochgradige
Arthrose, K&L-Klammer), dazu Mammo. Bis zur Antwort übt KaiScribe nicht weiter.
Die Änderung kommt nach dem laufenden Einspielen als eine gemeinsame Version in Übung und Ordi.
