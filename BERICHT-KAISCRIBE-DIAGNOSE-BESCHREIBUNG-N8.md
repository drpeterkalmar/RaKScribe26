# Bericht kaiscribe-diagnose-beschreibung-n8 — Stufe 5 „selbst üben bis stimmig“ (Fixes + Gutachter g4/g5)

Arbeitsdateien: `~/cj/work/kaiscribe-diagnose-beschreibung-n8/` (Hetzner): feste Runden `r34…r36_fest.json`,
Gutachter `g4.json` (`--alt g3.json` aus n7) und `g5.json` (`--alt g4.json`), Soll-Kandidaten `soll_neu_n8.json` (Bau: `soll_bau.py`,
Einspielen ins Register: `soll_upd.py`), Hilfen runde.sh/eins.sh/diff.py/wdiff.py (Wort-Diff zweier Runden)/zeig.py/gates.sh/dbg.py.

## Runden

| Runde | Was | Ergebnis |
|---|---|---|
| r34 | feste Runde nach Fix-Runde 1 (Zielliste aus N7 „Offen → n8“) | fest grün 326/326, fest rot 0, 2 begründet (§15 Nerv) |
| r35 | nach Fix-Runde 2 (übrige g3-Widersprüche) | fest rot 0 |
| g4 | Gutachter, nur geänderte Texte (Rest aus g3) | **268/326 stimmig** (g3: 253), 17 besser, 2 schlechter |
| r36 | nach Fix-Runde 3 (die 2 Verschlechterungen + Lungen/Kalk) | fest rot 0 |
| g5 | Gutachter, nur geänderte Texte (Rest aus g4) | **270/326 stimmig = 82,8 %**, fest rot 0 |

g3 → g5: 18 Fälle „nicht stimmig“ → „stimmig“ (u. a. RH60, RH88, RH92, RH114, RH132, RH140, RH22 kp, RH88 kp, RH12 kp, RH56 kp,
RH59 kp, RH111 kp), 1 umgekehrt: RH68 23.11. (Gutachter bemängelt jetzt „beidseits“ im K&L-Satz der Hüfte – dieser Satz ist
unverändert seit n7, geändert hat sich nur „Die prävertebralen Weichteile ansonsten unauffällig.“ → Gutachter-Streuung).
Rest 56 „nicht stimmig“, davon 21 Mammo (§14, nur auf Georgs Wunsch). Hauptfehler g5: widerspruch 34, format 28, abschnitt 18.

## Erledigt (Zielliste aus N7)

- **Weichteil-Normalsatz neben Weichteilbefund** (RH140, RH88 kp, RH22 kp): Gefäßsklerose/Arteriosklerose, Tendinosis calcarea,
  Kalzifikation, Hämatom … → „Ansonsten regelrechte Weichteilverhältnisse …“ bzw. „Die … Weichteile ansonsten unauffällig.“;
  Hämatom ersetzt den Sono-Allgemeinsatz „Sonomorphologisch unauffällige Verhältnisse …“.
- **Hand** (RH66): Phalanx-/DIP-/PIP-/MCP-Befund → Abschnitt Hand (nicht Handgelenk), Sono-Befund (Tophi) bleibt in der Sonographie;
  Erosion widerspricht dem Kortikalis-Normalsatz (neue Katalog-Kategorie `erosion` in vorlagen_vorrang.json, PY ≡ TS);
  „… mit 2 mm. Geringe …“ ist ein Satzende (vorher verdrängte der K&L-Satz den Erosions-Satz; PY ≡ TS).
- **Knie-Sono ohne Vorlage** (RH114): der allgemeine Abschnitt „Sonographie“ bekommt den gesprochenen Titel
  („Sonographie der Kniegelenke beidseits“); „Kein Nachweis freier Flüssigkeit“ fällt neben einem Gelenkerguss weg.
- **Lymphknoten ↔ Raumforderung** (RH132, RH157, RH31): suspekte/vergrößerte Knoten → „Ansonsten kein Nachweis einer … Raumforderung.“;
  reaktive Knoten → „Ansonsten kein Anhalt für pathologische Lymphknotenschwellungen.“; diktiertes „Ansonsten unauffällige
  Lymphknotenstationen.“ ersetzt den Normalsatz und ist kein eigener Ergebnispunkt.
- **RH92** HWS + Schrägaufnahmen: „Drittens kein Nachweis einer Neuroforamenstenose.“ ist das Ergebnis der Schrägaufnahmen (statt
  „Regelrechte Darstellung der HWS.“), dort „HWK: Ansonsten Anzahl, Form …“.
- **RH60** „Hüftgelenke beidseits in 2 Ebenen“ bei Gerüst Hüfte rechts + Prothesen-Vorlage → EIN Abschnitt mit gesprochenem Titel,
  K&L-Satz mit „Rechts …“ (wie Georgs Lösung).
- **RH88** „Hochgradige Coxarthrose links sowie geringgradig rechts“ → zwei Ergebnispunkte mit je eigenem K&L-Grad, Befundsatz je
  Seite (KL_DOPPEL auch mit „sowie“, PY ≡ TS; dabei TS an PY angeglichen: „… geringgradig“ → „Geringgradige …“).
- Zusätzlich aus g3/g4: AC-Gelenksarthrose → „Keine Luxation im AC-Gelenk.“; Rundherde → „Die übrigen Lungenfelder …“, diffuse
  Lungengerüstveränderung streicht den Lungenfelder-Normalsatz; Intima-Hyperplasie streicht den IMT-Normalsatz; Tendinosis
  calcarea streicht „Keine Kalzifikationen im Bereich der Rotatorenmanschette“; Befund ohne Stichwort („Vermehrtes subkutanes
  Fettgewebe“) ersetzt den Sono-Allgemeinsatz (nie ein verneinter Satz).
- Soll-Fälle: 17 neue `NB-N8-*` (davon 7 kp), 7 bestehende bewusst nachgezogen (RH43-DREI-EINE-PATHO, RH43-ERGEBNIS-JE-UNTERSUCHUNG,
  RH43-KP-AN, NB-GEORG1812-VEREINBAR/BILD-WIE-BEI, NB-N6-LK-SUSPEKT-NORMALSATZ, NB-N7-HWS-SCHWESTER-ABSCHNITT – nur „Ansonsten …“,
  „Keine Luxation im AC-Gelenk.“, Neuroforamen-Ergebnis). Soll 239/239 grün inkl. kp; befund_regeln_test PY + TS grün; Fixtures ergänzt.

## Bewusst nicht geändert

- **RH94** „hochgradige MTP-I-Arthrose rechts (Grad 3)“: Diktat ist in sich widersprüchlich (Grad 3 = mäßiggradig); der K&L-Satz folgt
  dem diktierten Grad (Georg-Standardsatz). Georgs eigene Lösung schreibt „hochgradig … arthrotisch verändert“ – ob das Adjektiv den
  Standardsatz überstimmen soll, ist eine Regel-Frage an Georg (nicht von mir entschieden).
- **K&L-Klammer aus dem Adjektiv** (RH88/RH66 „erfunden“ laut Gutachter): ist Georgs Regel 69 (Grad zum Adjektiv) – bleibt.
- Mammo §14 nur auf Georgs Wunsch.

## Offen → n9

- Restliche Widersprüche g5 (ohne Mammo 35 Fälle): u. a. Pankreas-/Vertebralis-Normalsatz doppelt neben wörtlich diktiertem Satz
  (kp RH81/RH80), Diktat mit „Punkt“ mitten im Satz zerreißt Satz/Ergebnis (kp RH9/RH11), Nerven-/Fingersono im falschen Abschnitt
  (RH84/RH98/RH82), Beinvenen-Gerüst bei Armvenen (kp RH98 10.12.), Hüft-TEP-Abschnitt nimmt Befunde der anderen Hüfte (kp RH80 03.12.),
  HWS-Funktion: Normalsätze neben Bewegungseinschränkung/Atlantodentalarthrose (kp RH34), Schilddrüse „Parenchym homogen“ neben Knoten.
- Gutachter erst nach 2–3 Fix-Runden wieder (`--alt g5.json`).
- TS-Typprüfung (tsc/eslint) für die kleine Änderung in `web_app/src/befundRegeln.ts` lief am Hetzner nicht (kein node_modules);
  die TS-Fixtures (node --experimental-strip-types) sind grün, tsc macht die CI.
- Folgejobs eingereiht: `kaiscribe-diagnose-beschreibung-n8-einspielen` (nach n6-freigabe-mac, Einspielfenster) und `…-n9`.

## Abschluss

Die Übung ist weiter: Der Prüfarzt (KI-Gutachter) findet jetzt 270 von 326 Befunden stimmig (83 %, vorher 253).
18 Befunde sind neu stimmig. Einer ist laut Prüfarzt schlechter, dort hat sich aber nur ein Weichteil-Satz geändert. Feste Regelverstöße: weiterhin 0.
Neu: Weichteil- und Lymphknoten-Sätze bekommen „Ansonsten“ neben einem Befund, Fingerbefunde stehen bei der Hand statt beim Handgelenk,
Knie-Ultraschall ohne eigene Vorlage trägt den gesprochenen Titel, „Hüftgelenke beidseits“ mit Prothese ergibt einen einzigen Abschnitt.
Die Änderungen sind auf main und gehen mit dem nächsten Einspielen in die Ordi.
Offen für n9: etwa 35 Befunde ohne Mammographie (doppelte Normalsätze, Sätze, die beim Diktat durch „Punkt“ zerrissen werden, Nervenultraschall).
