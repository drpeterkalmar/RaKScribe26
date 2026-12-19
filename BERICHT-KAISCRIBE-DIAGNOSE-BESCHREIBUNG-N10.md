# Bericht kaiscribe-diagnose-beschreibung-n10 — Stufe 5 „selbst üben bis stimmig“ (Fix-Runde „Offen → n10“ + Gutachter g7)

Arbeitsdateien: `~/cj/work/kaiscribe-diagnose-beschreibung-n10/` (Hetzner): feste Runden `r38_fest.json` … `r40_fest.json`,
Gutachter `g7.json` (`--alt g6.json` aus n9), Soll-Kandidaten `soll_neu_n10.json` (Bau `soll_bau.py`, Einspielen `soll_upd.py`),
Hilfen runde.sh/eins.sh/diff.py/wdiff.py/zeig.py/gates.sh/dbg.py/intern.py (Pfade auf n10, `daten` = Link auf n5).

## Runden

| Runde | Was | Ergebnis |
|---|---|---|
| r38 | feste Runde nach Fix-Runde 1 | fest grün 325/326 – 1 rot (kp RH11 Leber-Normalsatz neben „Leberpforte“), 2 Rückschritte (Z.-n.-Bruchstück, „Kein … Raumforderung“ im Ergebnis) |
| r39 | nach Korrektur | **fest grün 326/326, fest rot 0**, nur die 14 Zielfälle geändert |
| g7 | Gutachter, nur geänderte Texte (Rest aus g6) | **289/326 stimmig = 88,7 %** (g6: 280), 9 besser, 0 schlechter |
| r40 | Nachschliff kp RH45/RH10 (nach g7) | fest grün 326/326, nur diese 2 Texte geändert (Gutachter erst in n11) |

g6 → g7 neu stimmig: RH71, RH67 (03.12.), kp RH40, kp RH2 (14.12.), kp RH39, kp RH35, kp RH2 (03.12.), kp RH80 (03.12.), kp RH123 (09.12.).
Rest „nicht stimmig“ ohne Mammo: 16 (g6: 25). Gates (`gates.sh`) grün: **Soll 263/263** inkl. kp, Parität, befund_regeln PY + TS,
Qualitäts-Gate, Regel-Register.

## Erledigt

- **Phlebo „Bei Z. n. Krossektomie.“ als eigener Punkt** (kp RH40): das Bruchstück „Bei Z. n. … .“ gehört vor den nächsten Satz
  („Links: Bei Z. n. Krossektomie Leistenrezidiv …“). Nur mit „Bei“ – „Zustand nach Cholezystektomie.“ bleibt ein eigener Satz.
- **Schulter-Sonographie** (RH71, kp RH45): CAS „Sono Bewegungsapparat“ + diktierter Schulterbefund (Supraspinatus, Bursa
  subacromialis …) → Schulter-Vorlage mit Seite statt Sono-Allgemeinvorlage („Echotextur: Parenchym homogen“). Tendinopathie/
  Kalzifikation nimmt die Sehne aus „Die Subscapularissehne, Supraspinatussehne und die Infraspinatussehne intakt …“ (Befund
  steht danach), Bizepssehnen-Befund ersetzt „Regelrechte Darstellung des Caput longum …“, Bursitis → „Ansonsten, soweit
  sonomorphologisch fassbar, regelrechte Darstellung des subacromialen Raums.“, „Unauffällige Darstellung der
  Infraspinatussehne.“ ersetzt den Sehnen-Restsatz.
- **Prothesen** (kp RH98 14.12., kp RH80 03.12.): Handgelenks-Endoprothese ersetzt die Nativ-Handgelenk-Normalsätze; TEP-Vorlage:
  diktierte Lockerungs-/Luxations-/Fraktur-Aussage ersetzt „Kein Nachweis von Lockerungszeichen …“, „Regelrechte knöcherne
  Integration …“, „Kein Anhaltspunkt für eine periprothetische Fraktur …“; heterotope Ossifikationen streichen „Knochenstrukturen …
  unauffällig“.
- **Abschnitte**: parailiacale LK streichen „Parailiacal beidseits keine Auffälligkeiten.“ (kp RH11); CAS „FD-Sono der
  Extremitätenarterien“ ohne Vorlage → eigener Teil „Farbcodierte Duplexsonographie der Beinarterien beidseits“ mit Ergebnis
  (kp RH39, vorher in der Abdomen-Sono); retroperitoneale Raumforderung → Abdomen-Sono statt Weichteil-Sono, ersetzt den
  Aorta/Cava-Normalsatz (RH10 04.12.); „Keine knöchernen Auffälligkeiten.“ → knöcherner Hemithorax (kp RH35); „… am Nervus
  tibialis Nervus suralis links“ behält beide Nerven (RH67 03.12.).
- **Ergebnis fehlt**: Raumforderung (nicht verneint) und Pharyngozelen sind Ergebnispunkte (kp RH2 14.12./03.12.).
- **Fraktur ↔ Form**: diktierte Fraktur streicht „Normale Form der am … beteiligten Skelettabschnitte.“ (kp RH123 09.12.).
- Soll-Fälle: 11 neue `NB-N10-*` (davon 8 kp), 2 bewusst nachgezogen (NB-N9-LK-REGION-WEICHTEIL-KP – Parailiacal-Satz weg;
  NB-N9-HUEFTE-SEITE-TEP-KP – TEP-Normalsätze neben diktierter TEP-Aussage weg).

## Bewusst nicht geändert (Georg-Regeln)

- **RH49, RH24 04.12. (Venen-Normalsatz neben Thrombose)**: Regel `georg-tvt-ansonsten-1812` (Georg 18.12.) – „der Normalsatz für
  die übrigen Venen bleibt im **bestehenden Wortlaut** mit ‚Ansonsten‘“. Der Gutachter will die thrombosierte Vene aus der Liste
  („Ansonsten die V. femoralis, die V. poplitea sowie tibialis posterior …“, so steht es auch in Georgs vidiertem RH49). Fix war
  gebaut, Soll NB-GEORG1812-TVT-ANSONSTEN wurde rot → zurückgenommen. **Rückfrage an Georg**: thrombosierte Vene aus dem
  Ansonsten-Satz nehmen (bei RH24 sind alle Venen der Liste betroffen)?
- **RH101, RH46, kp RH11 (Reihenfolge im Ergebnis)**: Regel `georg-ergebnis-einfuegen` – „Zweitens …“ = Punkt 2, auch wenn der erste
  Block mehrere Punkte hat (Parität `ergebnis-zweitens`); RH46 zusätzlich Schulter-Reihenfolge (Gelenk → AC → Enthesiopathie).
  Block-Sortierung war gebaut, Parität rot → zurückgenommen. Rückfrage an Georg nur, wenn er „Zweitens = nach allen Sätzen des
  ersten Blocks“ will.
- RH94 (hochgradig vs. Grad 3), Mammo §14, K&L-Klammer (RH66, kp RH9) – unverändert wie Brief.

## Offen → n11

Georg-Fragen gesammelt auf Kanban-Karte #864 (a Venen-Satz, b „Zweitens“-Reihenfolge, c RH94), Frist 23.12.

16 Befunde ohne Mammo „nicht stimmig“ (g7): die 5 Georg-Regel-Fälle oben, RH94/RH66/kp RH9 (Georg), dazu
- RH73: Knochendichtescreening steht im Becken-Befund – CAS hat keine Rho-Leistung (nur Becken + Format), Titel aus CAS.
- kp RH32: inguinale LK-Aussage („cervical oder inguinal“) nur bei Halsweichteilen, Inguinal-Sono bleibt Allgemeinvorlage.
- kp RH98 14.12.: Gutachter will auch „Regelrechte Weichteilverhältnisse ohne … Fremdkörper“ neben Endoprothese weg.
- RH68/RH120: Coxarthrose-Beschreibung verliert „beidseits“ bzw. „lateral“; kp RH34: Dens-Satz neben Atlantodentalarthrose.
- r40-Nachschliff (kp RH45, RH10) noch ohne Gutachter → in n11 mit `--alt g7.json`.

Einspielen: `kaiscribe-diagnose-beschreibung-n8-einspielen` läuft schon mit 3.35.64 (n7–n9) → Folgejob
`kaiscribe-diagnose-beschreibung-n10-einspielen` nach dessen Ende (Brief `FOLGEJOB-KAISCRIBE-DIAGNOSE-BESCHREIBUNG-N10-EINSPIELEN.md`,
eine Version, kein Doppel-Tausch). Folgejob `kaiscribe-diagnose-beschreibung-n11` eingereiht.

## Abschluss

Der Prüfarzt (KI-Gutachter) findet jetzt 289 von 326 Übungsbefunden stimmig (89 %, vorher 280).
9 Befunde sind neu stimmig, keiner ist schlechter. Feste Regelverstöße: weiterhin 0.
Neu: Schulter-Ultraschall bekommt den Schulter-Text, Sehnen- und Schleimbeutel-Befunde ersetzen den passenden Normalsatz.
Prothesen: kein Normaltext des natürlichen Gelenks mehr neben einer Handgelenksprothese, kein doppelter Lockerungs-Satz bei der Hüft-TEP.
Beinarterien, Rippen und Bauchraum-Befunde landen im richtigen Abschnitt; fehlende Ergebnispunkte (Leber-Raumforderung, Pharyngozelen) sind da.
Zwei Wünsche des Prüfarztes widersprechen Georgs Regeln vom 18.12. und bleiben deshalb so:
Venen-Satz nach einer Thrombose bleibt wörtlich mit „Ansonsten“, und „Zweitens“ ist immer Punkt 2.
👉 Georg: 3 Regel-Fragen beantworten (Venen-Satz, „Zweitens“, RH94 – Kanban-Karte #864), bis 23.12.
Die Änderungen sind auf main und gehen mit dem nächsten Einspielen in die Ordi.
