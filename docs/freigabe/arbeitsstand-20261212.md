# Freigabe KaiScribe 3.35.13 – FREIGEGEBEN

Stand 2026-12-12T10:10:40, Commit 7fe5fe5cda, Code 4fa106663073-17b8e315515b-33b620de50d0-c82141b34ff4

- Soll-Fälle EXE-Kette: 16/16
- Browser (gerendertes Befundfeld = Soll): 15/15
- Browser-Probe Übung: grün
- VM-Gate: grün
  - `PARITAET   luecken: RH123: usabdfsonografie_abdomen_weiblich`
  - `PARITAET   luecken: RH128: sigiliosakralgelenke_a-p`
  - `PARITAET   luecken: RH128: h�2h�ftgelenk_in_2_ebenen`
  - `PARITAET   luecken: RH131: hand2hand_in_2_ebenen`
  - `PARITAET   luecken: RH132: usabdfsonografie_abdomen_weiblich`
  - `PARITAET   luecken: RH137: usabdfnsonografie_abdomen_weiblich`
  - `PARITAET   luecken: RH157: b�becken�bersicht_stehend`
  - `PARITAET   luecken: RH167: uslksonografie_weichteile`
  - `PARITAET GERUEST faelle=3 gleich=3 abweichend=0 fehler=0`
  - `PARITAET SOLL faelle=16 gruen=16 rot=[]`
  - `PARITAET OHNE_VORLAGE {"usob": 11, "volukneu": 5, "FDVPriv": 4, "volokneu": 4, "phlebo2": 2, "dxaneu": 2, "abd": 1, "phlebol": 1, "kahn": 1}`
  - `PARITAET GESAMT {"tage": 7, "faelle": 618, "gleich": 618, "abweichend": 0, "luecken": 69, "alt": 0, "fehler": 0, "oeffnen_faelle": 1238, "oeffnen_gleich": 1238, "oeffnen_abweichend": 0, "oeffnen_luecken": 0} GRUEN (L�cken nur Hinweis)`

## Je Regel: Fall, Soll, Ist (wörtlich)

### RH57-OEFFNEN – 🟢 grün
Regeln: georg-geruest-vor-diktat, geruest-neuer-teil-cas-reihenfolge, ibl-seite-beleg, uebung-paritaet-gate, uebung-ueberschriften-fett, freigabe-erst-nach-soll · Herkunft: Übung Tag 09.12., RH57 (Georg 12.12.: „rechts nur Ganzbein“) · beim Öffnen

Soll:
```
## Kniegelenk rechts in 2 Ebenen mit Patella axial

## Befund
Normale Form und Stellung der dargestellten Skelettabschnitte. Patella in regelrechter Position, in der axialen Aufnahme zentriert im femoralen Gleitlager. Femoropatellarer Gelenkspalt normal weit. Mineralgehalt und Knochenstruktur sind regelrecht. Glatte und scharfe Kontur der Kortikalis ohne pathologische Konturunterbrechung. Normale Breite der Kompakta. Die Gelenkflächen sind normal geformt und kongruent. Der Gelenkspalt ist allseits normal weit. Kein Hinweis auf freie Gelenkkörper. Keine intra- oder periartikulären Verkalkungen. Unauffällige Weichteile.

## Ganzbeinaufnahme im Stand

## Befund
Extremität: Regelrechte Form und Stellung des Beines, anatomische und mechanische Achse normal.
Gelenke: Regelrechte Artikulation in Articulatio coxae, Articulatio genus und Articulatio talocruralis.
Lange Röhrenknochen: Normal geformt. Mineralgehalt und Knochenstruktur regelrecht. Kortikalis: glatte und scharfe Kontur, ohne pathologische Unterbrechung oder Stufenbildung.
Hüftgelenk: Unauffällige Darstellung, gute Überdachung des normal gerundeten Hüftkopfes durch das Pfannendach.
Kniegelenk: Kongruenz der Gelenkflächen.
Oberes Sprunggelenk: Regelrecht geformt, normale Abbildung der Malleolengabel.
Gelenkspalten: Allseits regelrechte Weiten. Kein Hinweis auf intra- oder periartikuläre Verkalkungen.
Weichteile: Unauffälliger Weichteilmantel.

## Ergebnis
1. Regelrechte Darstellung des Kniegelenkes rechts.
2. Regelrechte Beinachse rechts (HKA 0,8°, MAD 0,3 mm).

Anmerkung: HKA = Hüft-Knie-Sprunggelenk-Winkel, MAD = mechanische Achsabweichung (Mikulicz-Linie/Traglinie des Ganzbeines). Weitere Winkelmessungen sind den KI-Auswertungsbildern im PACS zu entnehmen.
```
Ist EXE-Kette: = Soll
Ist Übung (Browser, gerendert): = Soll

### RH57-KNIE-DIKTIERT – 🟢 grün
Regeln: uebung-geruest-neuer-befund, geruest-neuer-teil-cas-reihenfolge, leitsatz-arzt-diktiert-nur-saetze · Herkunft: Übung Tag 09.12., RH57 (Georg 11.12.: Knie unter Ganzbein) · Diktat: „Kniegelenk: Kleiner Gelenkerguss.“

Soll:
```
## Kniegelenk rechts in 2 Ebenen mit Patella axial

## Befund
Kleiner Gelenkerguss.

## Ganzbeinaufnahme im Stand

## Befund
Extremität: Regelrechte Form und Stellung des Beines, anatomische und mechanische Achse normal.
Gelenke: Regelrechte Artikulation in Articulatio coxae, Articulatio genus und Articulatio talocruralis.
Lange Röhrenknochen: Normal geformt. Mineralgehalt und Knochenstruktur regelrecht. Kortikalis: glatte und scharfe Kontur, ohne pathologische Unterbrechung oder Stufenbildung.
Hüftgelenk: Unauffällige Darstellung, gute Überdachung des normal gerundeten Hüftkopfes durch das Pfannendach.
Kniegelenk: Kongruenz der Gelenkflächen.
Oberes Sprunggelenk: Regelrecht geformt, normale Abbildung der Malleolengabel.
Gelenkspalten: Allseits regelrechte Weiten. Kein Hinweis auf intra- oder periartikuläre Verkalkungen.
Weichteile: Unauffälliger Weichteilmantel.

## Ergebnis
1. Kleiner Gelenkerguss.
2. Regelrechte Beinachse rechts (HKA 0,8°, MAD 0,3 mm).

Anmerkung: HKA = Hüft-Knie-Sprunggelenk-Winkel, MAD = mechanische Achsabweichung (Mikulicz-Linie/Traglinie des Ganzbeines). Weitere Winkelmessungen sind den KI-Auswertungsbildern im PACS zu entnehmen.
```
Ist EXE-Kette: = Soll
Ist Übung (Browser, gerendert): = Soll

### GA-ALLES-UNAUFFAELLIG – 🟢 grün
Regeln: georg-befehl-alles-unauffaellig, georg-ergebnis-b · Herkunft: Abnahme GA (Georg 11.12.) · Diktat: „Alles unauffällig.“

Soll:
```
## Kniegelenk rechts in 2 Ebenen mit Patella axial

## Befund

Normale Form und Stellung der dargestellten Skelettabschnitte. Patella in regelrechter Position, in der axialen Aufnahme zentriert im femoralen Gleitlager. Femoropatellarer Gelenkspalt normal weit. Mineralgehalt und Knochenstruktur sind regelrecht. Glatte und scharfe Kontur der Kortikalis ohne pathologische Konturunterbrechung. Normale Breite der Kompakta. Die Gelenkflächen sind normal geformt und kongruent. Der Gelenkspalt ist allseits normal weit. Kein Hinweis auf freie Gelenkkörper. Keine intra- oder periartikulären Verkalkungen. Unauffällige Weichteile.

## Ganzbeinaufnahme im Stand

## Befund
Extremität: Regelrechte Form und Stellung des Beines, anatomische und mechanische Achse normal.
Gelenke: Regelrechte Artikulation in Articulatio coxae, Articulatio genus und Articulatio talocruralis.
Lange Röhrenknochen: Normal geformt. Mineralgehalt und Knochenstruktur regelrecht. Kortikalis: glatte und scharfe Kontur, ohne pathologische Unterbrechung oder Stufenbildung.
Hüftgelenk: Unauffällige Darstellung, gute Überdachung des normal gerundeten Hüftkopfes durch das Pfannendach.
Kniegelenk: Kongruenz der Gelenkflächen.
Oberes Sprunggelenk: Regelrecht geformt, normale Abbildung der Malleolengabel.
Gelenkspalten: Allseits regelrechte Weiten. Kein Hinweis auf intra- oder periartikuläre Verkalkungen.
Weichteile: Unauffälliger Weichteilmantel.

## Schultergelenk rechts in 2 Ebenen

## Befund

Normale Form der am Schultergelenk beteiligten Skelettabschnitte. Der Humeruskopf steht in regelrechter Artikulation. Mineralgehalt und Knochenstruktur sind normal. Die Gelenkflächen sind regelrecht konturiert. Der Gelenkspalt ist allseits normal weit. Das AC-Gelenk ist altersentsprechend, keine Luxation.

Unauffällige Darstellung der übrigen angrenzenden Skelettanteile des Schultergürtels und des oberen Thoraxskeletts. Keine Kalzifikationen im Bereich der Rotatorenmanschette.

Normale Weichteile.

## Ergebnis
1. Regelrechte Darstellung des Kniegelenkes rechts.
2. Regelrechte Beinachse rechts (HKA 0,8°, MAD 0,3 mm).
3. Regelrechte Darstellung des Schultergelenkes rechts.

Anmerkung: HKA = Hüft-Knie-Sprunggelenk-Winkel, MAD = mechanische Achsabweichung (Mikulicz-Linie/Traglinie des Ganzbeines). Weitere Winkelmessungen sind den KI-Auswertungsbildern im PACS zu entnehmen.
```
Ist EXE-Kette: = Soll
Ist Übung (Browser, gerendert): = Soll

### GR-REST-UNAUFFAELLIG – 🟢 grün
Regeln: georg-befehl-rest-unauffaellig · Herkunft: Abnahme GR (Georg 11.12.) · Diktat: „Schulter: geringgradige Omarthrose. Rest unauffällig.“

Soll:
```
## Kniegelenk rechts in 2 Ebenen mit Patella axial

## Befund

Normale Form und Stellung der dargestellten Skelettabschnitte. Patella in regelrechter Position, in der axialen Aufnahme zentriert im femoralen Gleitlager. Femoropatellarer Gelenkspalt normal weit. Mineralgehalt und Knochenstruktur sind regelrecht. Glatte und scharfe Kontur der Kortikalis ohne pathologische Konturunterbrechung. Normale Breite der Kompakta. Die Gelenkflächen sind normal geformt und kongruent. Der Gelenkspalt ist allseits normal weit. Kein Hinweis auf freie Gelenkkörper. Keine intra- oder periartikulären Verkalkungen. Unauffällige Weichteile.

## Ganzbeinaufnahme im Stand

## Befund
Extremität: Regelrechte Form und Stellung des Beines, anatomische und mechanische Achse normal.
Gelenke: Regelrechte Artikulation in Articulatio coxae, Articulatio genus und Articulatio talocruralis.
Lange Röhrenknochen: Normal geformt. Mineralgehalt und Knochenstruktur regelrecht. Kortikalis: glatte und scharfe Kontur, ohne pathologische Unterbrechung oder Stufenbildung.
Hüftgelenk: Unauffällige Darstellung, gute Überdachung des normal gerundeten Hüftkopfes durch das Pfannendach.
Kniegelenk: Kongruenz der Gelenkflächen.
Oberes Sprunggelenk: Regelrecht geformt, normale Abbildung der Malleolengabel.
Gelenkspalten: Allseits regelrechte Weiten. Kein Hinweis auf intra- oder periartikuläre Verkalkungen.
Weichteile: Unauffälliger Weichteilmantel.

## Schultergelenk rechts in 2 Ebenen

## Befund
Geringe Osteophytenbildung mit geringer Gelenksspaltverschmälerung und geringer Randzuschärfung.

## Ergebnis
1. Regelrechte Darstellung des Kniegelenkes rechts.
2. Regelrechte Beinachse rechts (HKA 0,8°, MAD 0,3 mm).
3. Geringgradige Omarthrose (Arthrose Grad 2 nach Kellgren & Lawrence).

Anmerkung: HKA = Hüft-Knie-Sprunggelenk-Winkel, MAD = mechanische Achsabweichung (Mikulicz-Linie/Traglinie des Ganzbeines). Weitere Winkelmessungen sind den KI-Auswertungsbildern im PACS zu entnehmen.
```
Ist EXE-Kette: = Soll
Ist Übung (Browser, gerendert): = Soll

### GN-NICHT-DURCHGEFUEHRT – 🟢 grün
Regeln: georg-befehl-nicht-durchgefuehrt · Herkunft: Abnahme GN (Georg 11.12.) · Diktat: „Schulter nicht durchgeführt. Alles unauffällig.“

Soll:
```
## Kniegelenk rechts in 2 Ebenen mit Patella axial

## Befund

Normale Form und Stellung der dargestellten Skelettabschnitte. Patella in regelrechter Position, in der axialen Aufnahme zentriert im femoralen Gleitlager. Femoropatellarer Gelenkspalt normal weit. Mineralgehalt und Knochenstruktur sind regelrecht. Glatte und scharfe Kontur der Kortikalis ohne pathologische Konturunterbrechung. Normale Breite der Kompakta. Die Gelenkflächen sind normal geformt und kongruent. Der Gelenkspalt ist allseits normal weit. Kein Hinweis auf freie Gelenkkörper. Keine intra- oder periartikulären Verkalkungen. Unauffällige Weichteile.

## Ganzbeinaufnahme im Stand

## Befund
Extremität: Regelrechte Form und Stellung des Beines, anatomische und mechanische Achse normal.
Gelenke: Regelrechte Artikulation in Articulatio coxae, Articulatio genus und Articulatio talocruralis.
Lange Röhrenknochen: Normal geformt. Mineralgehalt und Knochenstruktur regelrecht. Kortikalis: glatte und scharfe Kontur, ohne pathologische Unterbrechung oder Stufenbildung.
Hüftgelenk: Unauffällige Darstellung, gute Überdachung des normal gerundeten Hüftkopfes durch das Pfannendach.
Kniegelenk: Kongruenz der Gelenkflächen.
Oberes Sprunggelenk: Regelrecht geformt, normale Abbildung der Malleolengabel.
Gelenkspalten: Allseits regelrechte Weiten. Kein Hinweis auf intra- oder periartikuläre Verkalkungen.
Weichteile: Unauffälliger Weichteilmantel.

## Ergebnis
1. Regelrechte Darstellung des Kniegelenkes rechts.
2. Regelrechte Beinachse rechts (HKA 0,8°, MAD 0,3 mm).

Anmerkung: HKA = Hüft-Knie-Sprunggelenk-Winkel, MAD = mechanische Achsabweichung (Mikulicz-Linie/Traglinie des Ganzbeines). Weitere Winkelmessungen sind den KI-Auswertungsbildern im PACS zu entnehmen.
```
Ist EXE-Kette: = Soll
Ist Übung (Browser, gerendert): = Soll

### KI-WIDERSPRICHT – 🟢 grün
Regeln: georg-ki-widerspricht-unauffaellig · Herkunft: Georg 11.12. (LAMA Varus + alles unauffällig) · Diktat: „Alles unauffällig.“

Soll:
```
## Kniegelenk rechts in 2 Ebenen mit Patella axial

## Befund

Normale Form und Stellung der dargestellten Skelettabschnitte. Patella in regelrechter Position, in der axialen Aufnahme zentriert im femoralen Gleitlager. Femoropatellarer Gelenkspalt normal weit. Mineralgehalt und Knochenstruktur sind regelrecht. Glatte und scharfe Kontur der Kortikalis ohne pathologische Konturunterbrechung. Normale Breite der Kompakta. Die Gelenkflächen sind normal geformt und kongruent. Der Gelenkspalt ist allseits normal weit. Kein Hinweis auf freie Gelenkkörper. Keine intra- oder periartikulären Verkalkungen. Unauffällige Weichteile.

## Ganzbeinaufnahme im Stand

## Befund
Extremität: Regelrechte Form und Stellung des Beines, anatomische und mechanische Achse normal.
Gelenke: Regelrechte Artikulation in Articulatio coxae, Articulatio genus und Articulatio talocruralis.
Lange Röhrenknochen: Normal geformt. Mineralgehalt und Knochenstruktur regelrecht. Kortikalis: glatte und scharfe Kontur, ohne pathologische Unterbrechung oder Stufenbildung.
Hüftgelenk: Unauffällige Darstellung, gute Überdachung des normal gerundeten Hüftkopfes durch das Pfannendach.
Kniegelenk: Kongruenz der Gelenkflächen.
Oberes Sprunggelenk: Regelrecht geformt, normale Abbildung der Malleolengabel.
Gelenkspalten: Allseits regelrechte Weiten. Kein Hinweis auf intra- oder periartikuläre Verkalkungen.
Weichteile: Unauffälliger Weichteilmantel.

## Ergebnis
1. Regelrechte Darstellung des Kniegelenkes rechts.
2. Varusfehlstellung rechts (HKA 4,6°, MAD 7,0 mm).

Anmerkung: HKA = Hüft-Knie-Sprunggelenk-Winkel, MAD = mechanische Achsabweichung (Mikulicz-Linie/Traglinie des Ganzbeines). Weitere Winkelmessungen sind den KI-Auswertungsbildern im PACS zu entnehmen.
```
Ist EXE-Kette: = Soll
Ist Übung (Browser, gerendert): = Soll

### LIVE-CHECK – 🟢 grün
Regeln: georg-live-check · Herkunft: Georg 11.12. 18:21 (rechts live) · Diktat: „Kniegelenk: Kleiner Gelenkerguss.“

Soll:
```
## Kniegelenk rechts in 2 Ebenen mit Patella axial

## Befund
Normale Form und Stellung der dargestellten Skelettabschnitte. Patella in regelrechter Position, in der axialen Aufnahme zentriert im femoralen Gleitlager. Femoropatellarer Gelenkspalt normal weit. Mineralgehalt und Knochenstruktur sind regelrecht. Glatte und scharfe Kontur der Kortikalis ohne pathologische Konturunterbrechung. Normale Breite der Kompakta. Die Gelenkflächen sind normal geformt und kongruent. Der Gelenkspalt ist allseits normal weit. Kein Hinweis auf freie Gelenkkörper. Keine intra- oder periartikulären Verkalkungen. Kleiner Gelenkerguss.

## Ganzbeinaufnahme im Stand

## Befund
Extremität: Regelrechte Form und Stellung des Beines, anatomische und mechanische Achse normal.
Gelenke: Regelrechte Artikulation in Articulatio coxae, Articulatio genus und Articulatio talocruralis.
Lange Röhrenknochen: Normal geformt. Mineralgehalt und Knochenstruktur regelrecht. Kortikalis: glatte und scharfe Kontur, ohne pathologische Unterbrechung oder Stufenbildung.
Hüftgelenk: Unauffällige Darstellung, gute Überdachung des normal gerundeten Hüftkopfes durch das Pfannendach.
Kniegelenk: Kongruenz der Gelenkflächen.
Oberes Sprunggelenk: Regelrecht geformt, normale Abbildung der Malleolengabel.
Gelenkspalten: Allseits regelrechte Weiten. Kein Hinweis auf intra- oder periartikuläre Verkalkungen.
Weichteile: Unauffälliger Weichteilmantel.

## Ergebnis
1. Kleiner Gelenkerguss.
2. Regelrechte Beinachse rechts (HKA 0,8°, MAD 0,3 mm).

Anmerkung: HKA = Hüft-Knie-Sprunggelenk-Winkel, MAD = mechanische Achsabweichung (Mikulicz-Linie/Traglinie des Ganzbeines). Weitere Winkelmessungen sind den KI-Auswertungsbildern im PACS zu entnehmen.
```
Ist EXE-Kette: = Soll

### RH46-PHLEBO-BDS – 🟢 grün
Regeln: phlebo-vorlage-cas, phlebo-km-standard · Herkunft: Übung Tag 09.12., RH46 (Georg 11.12.) · beim Öffnen

Soll:
```
## Aszendierende Pressphlebographie beider Beine

## Befund
Anlegen einer Staubinde in der Knöchelregion. Punktion einer Fußrückenvene sowie Applikation von 50 ml Kontrastmittel je Bein. Danach Öffnen der Staubinde sowie neuerliche Applikation von 50 ml je Bein über das oberflächliche Venensystem.
Rechts: Die tiefen Unterschenkelvenen paarig angelegt, unauffällig kontrastiert. Die V. poplitea sowie die V. femoralis superficialis regelrecht verlaufend, zeigen unauffälligen Klappenapparat. Freier Abstrom über die Beckenvenen. Beim Pressen kein retrograder Blutstrom im Bereich der V. saphena magna bzw. parva nachweisbar.
Links: Die tiefen Unterschenkelvenen paarig angelegt, unauffällig kontrastiert. Die V. poplitea sowie die V. femoralis superficialis regelrecht verlaufend, zeigen unauffälligen Klappenapparat. Freier Abstrom über die Beckenvenen. Beim Pressen kein retrograder Blutstrom im Bereich der V. saphena magna bzw. parva nachweisbar.

## Ergebnis
1. Unauffälliger Befund rechts.
2. Unauffälliger Befund links.
```
Ist EXE-Kette: = Soll
Ist Übung (Browser, gerendert): = Soll

### RH9-SCHULTER – 🟢 grün
Regeln: schulter-humeruskopf · Herkunft: Übung Tag 04.12., RH9 (Georg: „2 Ebenen“, Standardtext Schulter) · Diktat: „Schulter rechts: Kleine Zyste im Humeruskopf.“

Soll:
```
## Schultergelenk rechts in 2 Ebenen

## Befund
Kleine Zyste im Humeruskopf.

## Ergebnis
Kleine Zyste im Humeruskopf.
```
Ist EXE-Kette: = Soll
Ist Übung (Browser, gerendert): = Soll

### RH9-SCHULTER-OEFFNEN – 🟢 grün
Regeln: georg-geruest-vor-diktat · Herkunft: Übung Tag 04.12., RH9 · beim Öffnen

Soll:
```
## Schultergelenk rechts in 2 Ebenen

## Befund
Normale Form der am Schultergelenk beteiligten Skelettabschnitte. Der Humeruskopf steht in regelrechter Artikulation. Mineralgehalt und Knochenstruktur sind normal. Die Gelenkflächen sind regelrecht konturiert. Der Gelenkspalt ist allseits normal weit. Das AC-Gelenk ist altersentsprechend, keine Luxation.
Unauffällige Darstellung der übrigen angrenzenden Skelettanteile des Schultergürtels und des oberen Thoraxskeletts. Keine Kalzifikationen im Bereich der Rotatorenmanschette.
Normale Weichteile.

## Ergebnis
Regelrechte Darstellung des Schultergelenkes rechts.
```
Ist EXE-Kette: = Soll
Ist Übung (Browser, gerendert): = Soll

### HWS-FUNKTION – 🟢 grün
Regeln: lernen-w47-hws-titel · Herkunft: 3.35.8 Funktionsaufnahmen (Georg 04.12.) · beim Öffnen

Soll:
```
## Halswirbelsäule in 2 Ebenen

## Befund
Normale Lordose der HWS. Die HWK sind nach Anzahl, Form, Größe und Stellung zueinander regelrecht. Mineralgehalt und Knochenstruktur sind unauffällig. Die kortikalen Randkonturen sind einschließlich der Grund- und Deckplatten glatt und scharf abgrenzbar. Die Dorn-, Quer- und Gelenkfortsätze sind ordnungsgemäß konfiguriert. Die Unkovertebralgelenke und kleinen Zwischenwirbelgelenke sind ohne Auffälligkeiten. Die Bandscheibenräume sind normal hoch. Der Spinalkanal ist normal weit. Regelrechte Darstellung des Dens axis mit unauffälligen Atlantoaxialgelenken.
Die prävertebralen Weichteile unauffällig.

## Funktionsaufnahmen der Halswirbelsäule

## Befund
HWS: Regelrechte Stellung in maximaler Ante- und Retroflexion. Physiologisches Treppenphänomen der Wirbelkörper-Hinterkanten bei Anteflexion. Keine pathologische Ventral- oder Dorsalverschiebung einzelner Vertebrae.
Bandscheibenfächer: Reguläre Form bei beiden Beugeaufnahmen.
Bewegungsdiagramm: Normale Winkelverhältnisse im Bereich HWK 2 bis HWK 7.

## Ergebnis
1. Regelrechte Darstellung der HWS.
2. Regelrechte Darstellung der HWS. Kein Hinweis auf eine segmentale Instabilität.
```
Ist EXE-Kette: = Soll
Ist Übung (Browser, gerendert): = Soll

### HWS-DIKTAT-KURZ – 🟢 grün
Regeln: lernen-w47-hws-titel · Herkunft: Peter 10.12. (HWS-Titel Langform) · Diktat: „HWS unauffällig.“

Soll:
```
## Halswirbelsäule in 2 Ebenen

## Befund

Normale Lordose der HWS. Die HWK sind nach Anzahl, Form, Größe und Stellung zueinander regelrecht. Mineralgehalt und Knochenstruktur sind unauffällig. Die kortikalen Randkonturen sind einschließlich der Grund- und Deckplatten glatt und scharf abgrenzbar. Die Dorn-, Quer- und Gelenkfortsätze sind ordnungsgemäß konfiguriert. Die Unkovertebralgelenke und kleinen Zwischenwirbelgelenke sind ohne Auffälligkeiten. Die Bandscheibenräume sind normal hoch. Der Spinalkanal ist normal weit. Regelrechte Darstellung des Dens axis mit unauffälligen Atlantoaxialgelenken.

Die prävertebralen Weichteile unauffällig.

## Ergebnis
Regelrechte Darstellung der HWS.
```
Ist EXE-Kette: = Soll
Ist Übung (Browser, gerendert): = Soll

### BLD-LAENGER – 🟢 grün
Regeln: ibl-bld-laenger · Herkunft: Georg 10.12. („+ heißt länger“) · beim Öffnen

Soll:
```
## Ganzbeinaufnahme im Stand

## Befund
Extremität: Regelrechte Form und Stellung des Beines, anatomische und mechanische Achse normal.
Gelenke: Regelrechte Artikulation in Articulatio coxae, Articulatio genus und Articulatio talocruralis.
Lange Röhrenknochen: Normal geformt. Mineralgehalt und Knochenstruktur regelrecht. Kortikalis: glatte und scharfe Kontur, ohne pathologische Unterbrechung oder Stufenbildung.
Hüftgelenk: Unauffällige Darstellung, gute Überdachung des normal gerundeten Hüftkopfes durch das Pfannendach.
Kniegelenk: Kongruenz der Gelenkflächen.
Oberes Sprunggelenk: Regelrecht geformt, normale Abbildung der Malleolengabel.
Gelenkspalten: Allseits regelrechte Weiten. Kein Hinweis auf intra- oder periartikuläre Verkalkungen.
Weichteile: Unauffälliger Weichteilmantel.

## Ergebnis
1. Beinlängendifferenz von 11 mm, rechts länger.
2. Beidseits regelrechte Beinachse (rechts HKA 0,4°, MAD −2,0 mm; links HKA 0,7°, MAD 3,1 mm).

Anmerkung: HKA = Hüft-Knie-Sprunggelenk-Winkel, MAD = mechanische Achsabweichung (Mikulicz-Linie/Traglinie des Ganzbeines). Weitere Winkelmessungen sind den KI-Auswertungsbildern im PACS zu entnehmen.
```
Ist EXE-Kette: = Soll
Ist Übung (Browser, gerendert): = Soll

### RH1-VU-DATUM – 🟢 grün
Regeln: vorbefund-datum · Herkunft: Übung Tag 09.12., RH1 (3.35.9) · Diktat: „HWS: Unverändert zur Voruntersuchung Osteochondrose C5/6.“

Soll:
```
## Halswirbelsäule in 2 Ebenen

## Befund
Unverändert zur Voruntersuchung vom 05.12.2023 Osteochondrose C5/6.

## Ergebnis
Unverändert zur Voruntersuchung vom 05.12.2023 Osteochondrose C5/6.
```
Ist EXE-Kette: = Soll
Ist Übung (Browser, gerendert): = Soll

### RH1-MAMMO-VORBEFUND – 🟢 grün
Regeln: vorbefund-mammo-uebernahme, mammo-sono-im-befund · Herkunft: Übung Tag 09.12., RH1 (3.35.9, Mammo aus Vorbefund) · Diktat: „Mammographie und Sonographie unverändert. Sonographie rechts bei 10 Uhr neue einfache Zyste 6 mm. BI-RADS 2.“

Soll:
```
## Mammographie beidseits

## Befund
Mammographie und Sonographie unverändert. Sonographie rechts bei 10 Uhr neue einfache Zyste 6 mm. BI-RADS 2.

Inspektion und Palpation: Unauffällig, Axillen frei.

Mammographie: Verglichen zur Voruntersuchung vom 05.12.2024 beidseits unverändert vereinzelte insuspekte Verkalkungen. Involutiver Drüsenkörper. Cutis und Subcutis unauffällig.

Sonographie: Keine suspekten mammären oder axillären Veränderungen.

## Ergebnis
1. Mammographie und Sonographie unverändert.
2. Bei 10 Uhr neue einfache Zyste 6 mm rechts.
ACR: B
BIRADS: 2

Verlaufskontrolle bei unverändertem klinischem Befund nach den Vorgaben des österreichischen Brustkrebsfrüherkennungsprogrammes in zwei Jahren empfehlenswert.
```
Ist EXE-Kette: = Soll
Ist Übung (Browser, gerendert): = Soll

### SCHULTER-SONO-NICHT-DIKTIERT – 🟢 grün
Regeln: cas-andere-art-nicht-diktiert · Herkunft: CAS gleiche Region andere Art (11.12.) · Diktat: „Schulter rechts: Kleine Zyste im Humeruskopf.“

Soll:
```
## Schultergelenk rechts in 2 Ebenen

## Befund
Kleine Zyste im Humeruskopf.

## Ergebnis
Kleine Zyste im Humeruskopf.
```
Ist EXE-Kette: = Soll
Ist Übung (Browser, gerendert): = Soll
