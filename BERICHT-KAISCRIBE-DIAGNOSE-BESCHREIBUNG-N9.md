# Bericht kaiscribe-diagnose-beschreibung-n9 — Stufe 5 „selbst üben bis stimmig“ (Fix-Runde „Offen → n9“ + Gutachter g6)

Arbeitsdateien: `~/cj/work/kaiscribe-diagnose-beschreibung-n9/` (Hetzner): feste Runde `r37_fest.json`, Gutachter `g6.json`
(`--alt g5.json` aus n8), Soll-Kandidaten `soll_neu_n9.json` (Bau `soll_bau.py`, Einspielen `soll_upd.py`, Wort-Diff Soll↔Ist
`soll_diff.py`), Hilfen runde.sh/eins.sh/diff.py/wdiff.py/zeig.py/gates.sh/dbg.py (Pfade auf n9).

## Runden

| Runde | Was | Ergebnis |
|---|---|---|
| r37 | feste Runde nach Fix-Runde 1 (Zielliste „Offen → n9“ aus N8) | fest grün 326/326, fest rot 0, 1 begründet (§15 Nerv nicht erkannt, RH10) |
| g6 | Gutachter, nur geänderte Texte (Rest aus g5) | **280/326 stimmig = 85,9 %** (g5: 270), 10 besser, 0 schlechter |

g5 → g6 neu stimmig: kp RH81, kp RH80, kp RH6, kp RH9, kp RH98 (10.12.), kp RH123, RH82, RH84, RH98, RH80 (14.12.).
Rest 46 „nicht stimmig“, davon 21 Mammo (§14, nur auf Georgs Wunsch) → **25 ohne Mammo** (g5: 35).
Hauptfehler g6: widerspruch 25, format 19, abschnitt 11.

## Erledigt (Zielliste aus N8)

- **Doppelte Normalsätze neben wörtlich diktiertem Satz** (kp RH81/RH80/RH6): ein diktierter Normalsatz – auch mit „Zweitens“ und
  ohne Regionswort – ersetzt den Normalsatz desselben Organs („Das einschallbare Pankreas ist unauffällig.“ statt zusätzlich
  „Das Pancreas sonomorphologisch unauffällig.“; „Die Milz o. B. Das Pancreas …“ zählt als zwei Sätze); „Die Milz normgroß und
  homogen.“ ist kein Ergebnispunkt mehr. Halsgefäße: diktierter Carotis-/Vertebralis-Flusssatz ersetzt den Fluss-Normalsatz;
  „Kein Nachweis pathologischer Lymphknoten.“ ersetzt „Kein Anhalt für pathologische Lymphknotenschwellungen.“
- **Durch „Punkt“ zerrissene Sätze** (kp RH9/RH11): Ursache war die Diktat-Erzeugung der Übung – ein Zeilenumbruch MITTEN im Satz
  des vidierten Befunds („… Leberpforte bis⏎27 mm …“, „(Voruntersuchung⏎19 mm)“) wurde als neuer Punkt („Zweitens …“) diktiert.
  `selbst_ueben.bloecke` fügt solche Zeilen jetzt zusammen (nur Übungswerkzeug, kein EXE-Code).
- **Lymphknoten-Regionen** (kp RH11): cervicale/axilläre/inguinale Lymphknoten gehören bei Abdomen + Weichteil-Sono in die
  Weichteil-Sonographie; „Viertens …“ als erster Punkt einer anderen Untersuchung bleibt dort Punkt 1 (Georgs „Zweitens = Punkt 2“
  innerhalb einer Untersuchung unverändert, Parität `ergebnis-zweitens` grün).
- **Nerven-/Fingersono im falschen Abschnitt** (RH82/RH84/RH98): Sehnen-/Band-/Kapsel-Befund ohne Nerv VOR dem einzigen Nerv →
  in dessen Abschnitt (Georgs Lösung RH82); „Zweitens hochgradige Ringband-Stenose …“ nach dem Nerv → eigener Abschnitt
  „Hochauflösende Sonographie <Seite>“; Finger-Befund ganz ohne Nerv → „Hochauflösende Sonographie rechts“ MIT Ergebnis (vorher
  „Hochauflösende Nervensonographie“ ohne Ergebnis); keine Nerv-Prüfzeile mehr dafür. Fehler gefunden: „Tractus iliotibialis“
  wurde als N. tibialis erkannt. Meralgie mit diktiertem Verlauf „direkt über die Spina iliaca …“ ersetzt den Normalsatz
  „… verläuft weit medial der ASIS.“ (nur wenn der Verlauf diktiert ist – Ordi-Soll NS-VM-BLOCKADE-BEFUND unverändert).
- **Armvenen ↔ Beinvenen-Gerüst** (kp RH98 10.12.): CAS „Farbduplex Extremitäten Venen“ hat nur das Beinvenen-Gerüst; sind Armvenen
  diktiert (und keine Beinvenen), heißt der Abschnitt „Farbcodierte Duplexsonographie der Armvenen <Seite>“ und die
  Beinvenen-Normalsätze fallen weg.
- **Hüft-TEP-Abschnitt nimmt Befunde der anderen Hüfte** (kp RH80 03.12.): „Links Coxarthrose …“ wählt bei TEP-Abschnitt (Titel ohne
  Seite) + „Hüftgelenk links“ den Abschnitt mit dieser Seite.
- **HWS-Funktion** (kp RH34): Atlantodentalarthrose → „Regelrechte Darstellung des Dens axis.“ (ohne „mit unauffälligen
  Atlantoaxialgelenken“), Bewegungseinschränkung streicht „Normale Winkelverhältnisse …“, Osteochondrose streicht
  „Bandscheibenfächer: Reguläre Form …“.
- **Schilddrüse Parenchym ↔ Knoten** (kp RH123): „Parenchym: Ansonsten homogen, echonormal.“
- Soll-Fälle: 13 neue `NB-N9-*` (davon 7 kp), 4 bestehende bewusst nachgezogen (NS-N4-UNBEKANNT-NUMMERIERT – Tractus jetzt im
  Peroneus-Abschnitt wie Georgs Lösung; NS-N6-ZWEITENS-PUNKT-GANZ – Titel „Hochauflösende Sonographie“ statt Nervensonographie;
  NB-N7-HWS-SCHWESTER-ABSCHNITT, NB-N8-HWS-NEUROFORAMEN-PUNKT – Osteochondrose streicht „Bandscheibenfächer: Reguläre Form“).
  Gates (`gates.sh`) grün: Soll 252/252 inkl. kp, Parität, befund_regeln PY + TS, Qualitäts-Gate, Regel-Register.

## Bewusst nicht geändert

- **RH94** (hochgradig vs. Grad 3): Regel-Frage an Georg, unverändert offen.
- Mammo §14 nur auf Georgs Wunsch.
- RH82: Ergebnis-Reihenfolge („1. Unauffälliger Befund am N. peroneus links. 2. Tractus …“) – Georg hat den Tractus zuerst; der
  Gutachter wertet trotzdem „stimmig“.

## Offen → n10

25 Befunde ohne Mammo „nicht stimmig“ (g6), u. a.:
- Phlebo: Normalsatz „V. fibularis … komprimierbar“ neben diktierter Fibularis-/Poplitea-Thrombose (RH49, RH24 04.12.); kp RH40
  Phlebo „Links: Bei Z. n. Krossektomie.“ als eigener Punkt.
- Sono-Allgemeinvorlage bei Schulter (RH71: „Echotextur: Parenchym homogen“, Herdbefund-Normalsatz neben Kalzifikation/Bursitis);
  kp RH45 Schulter-Sono: Sehnen-Normalsätze neben Tendinopathie/Tenosynovitis.
- Prothesen: Handgelenks-Endoprothese mit Nativ-Normaltext (kp RH98 14.12.); TEP-Normalsätze „kein Lockerungszeichen“ neben
  diktiertem „kein sicherer Lockerungssaum“ / heterotopen Ossifikationen (kp RH80 03.12.).
- Abschnitt: kp RH11 „Parailiacal beidseits keine Auffälligkeiten“ neben parailiacalen LK; kp RH32 inguinale LK-Aussage gehört in
  die zweite (Inguinal-)Sonographie; RH10 04.12. retroperitoneale RF in Weichteil- statt Abdomen-Sono; kp RH39 Beinarterien im
  Abdomen; kp RH35 knöcherner Hemithorax; RH73 Knochendichtescreening im Hüftbefund; RH67 03.12. N. suralis fehlt.
- Ergebnis fehlt/Reihenfolge: kp RH2 14.12. (Leber-RF fehlt im Ergebnis), kp RH2 03.12. (Pharyngozelen), RH101/RH46 Nummerierung.
- kp RH123 09.12.: „Normale Form der … Skelettabschnitte“ neben Humerusfraktur; kp RH34: Gutachter will auch den Dens-Satz weg.
- K&L-Klammer aus dem Adjektiv (RH66, kp RH9 14.12.) = Georgs Regel 69 – bleibt.
- Gutachter erst nach 2–3 Fix-Runden wieder (`--alt g6.json`).

Einspielen: der wartende Job `kaiscribe-diagnose-beschreibung-n8-einspielen` bekommt per Nachtrag „Version ≥ n9-Stand auf main“
(eine Version für n7+n8+n9, kein Doppel-Tausch). Folgejob `kaiscribe-diagnose-beschreibung-n10` eingereiht.

## Abschluss

Die Übung ist weiter: Der Prüfarzt (KI-Gutachter) findet jetzt 280 von 326 Befunden stimmig (86 %, vorher 270).
10 Befunde sind neu stimmig, keiner ist schlechter. Feste Regelverstöße: weiterhin 0.
Neu: ein diktierter Normalsatz ersetzt den gleichen Vorlagensatz (kein Pankreas- oder Halsgefäß-Satz mehr doppelt).
Sehnen-, Band- und Fingerbefunde beim Nervenultraschall stehen im richtigen Abschnitt, mit Ergebnis.
Armvenen bekommen nicht mehr den Beinvenen-Text, Befunde der linken Hüfte stehen nicht mehr im Prothesen-Abschnitt der rechten.
HWS-Funktion und Schilddrüsenknoten: kein widersprechender Normalsatz mehr.
Die Änderungen sind auf main und gehen mit dem nächsten Einspielen (zusammen mit n7/n8) in die Ordi.
Offen für n10: 25 Befunde ohne Mammographie (vor allem Venen-Normalsätze neben Thrombosen, Schulter-Ultraschall, Prothesen).
