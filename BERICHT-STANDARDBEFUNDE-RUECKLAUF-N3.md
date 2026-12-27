# Bericht: Georgs acht Antworten zu den Standardbefunden (standardbefunde-ruecklauf-n3)

Stand 27.12.2026, 12:00. Version **3.35.105** (Commit c534655) ist auf main. **Seit 27.12. rund 16:00 in der Übung** (siehe Teil 2 unten; die Abschnitte „Noch offen“ und „Karten“ sind damit überholt).

## Umgesetzt
1. Becken + Hüftgelenk: ein zusammengesetzter Text (unten).
2. „Beckenübersicht stehend“: unverändert.
3. Einseitige Hüftprothese: ohne „beidseits“, Seite aus Diktat oder Leistung.
4. Ganzaufnahme der Wirbelsäule: Normaltext ohne Skoliose.
5. Iliosakralgelenke: Mehrzahl, bei einer Seite Einzahl.
6. Skaphoid = Kahnbeinserie, gleicher Text.
7. HWS/LWS/Handgelenk-Kombinationen zusammengesetzt (unten). Bei auffälliger Funktionsaufnahme bleibt der widersprechende Normalsatz weg.
8. Schilddrüse: ohne Volumen im Normaltext.

## Geprüft
- Soll-Fälle 1140 (davon 38 neue zu diesen Punkten): alle grün. Festschreibung grün. Prüfstrecke beim Zusammenführen (17 Tests) grün.
- Übrige Offline-Tests (164): rot nur `test_ibl_altfall` und `test_untersuchungen_ruecklauf`, beide schon vor dieser Änderung rot.
- 12 Diktate mit echter KI (0,31 $): Dabei fiel auf, dass bei eingeschränkter Beweglichkeit „Physiologisches Treppenphänomen“ und „Bandscheibenfächer: Reguläre Form“ stehen blieben. In 3.35.105 behoben, zwei Soll-Fälle dazu. 3.35.104 hat den Fehler noch und wird nie eingespielt.
- Server-Probe `live_server.py`: Trockenlauf 34 Fälle, 0 rot.
- Noch offen: Browser-Prüfung am Mac und Probe an der laufenden Übung (beides im Einspiel-Auftrag).

## Beobachtungen
- (3) Ist keine Seite bekannt, steht „einseitiger Hüft-Totalendoprothese“. Der Satz zum nicht prothetisch versorgten Hüftgelenk bleibt stehen.
- (7) „Keine pathologische Ventral- oder Dorsalverschiebung“ und „Kein Hinweis auf eine segmentale Instabilität“ bleiben, solange weder Gleiten noch Instabilität diktiert ist (bestehende Regel).
- (8) Wird das Volumen diktiert, ersetzt es den Satz „Beide Schilddrüsenlappen von normaler Form und Größe“. Mit KI lautet das Ergebnis „Unauffälliger Befund.“, ohne KI steht dort das Volumen. Mögliche Rückfrage: Soll der Satz zu Form und Größe neben dem Volumen stehen bleiben?

## Ordi
Kein eigener Tausch. Beide Tausch-Aufträge (ab Mo 04.01.2027, 17:35) haben den Nachtrag: 3.35.105 oder neuer, sofern bis 03.01. 20:00 freigegeben und in der Übung fehlerfrei; sonst die nächstältere.

## Karten
#829 und #782 bleiben offen, bis der Beleg aus der laufenden Übung da ist. Notiz mit Verweis auf den Einspiel-Auftrag ist gesetzt.

## Zusammengesetzte Texte

### Punkt 1: Becken und Hüftgelenk rechts (`SR3-BUEH-KOMBI-RE`)

**Beckenübersicht und Hüftgelenk rechts in 2 Ebenen**

Befund:
Anatomisch normale und symmetrische Form des Beckenskeletts. Beide Beckenschaufeln stehen gleich hoch. Mineralgehalt und Knochenstruktur sind regelrecht. Die kortikalen Randkonturen sind normal breit, glatt und scharf abgrenzbar ohne pathologische Konturunterbrechungen. Regelrechte Abbildung beider Pfannendächer. Ordnungsgemäße Stellung der normal geformten Hüftköpfe. Der CCD-Winkel ist im Normbereich. Normal konfigurierte, glatte Gelenkflächen mit allseits normal weitem Gelenkspalt. Die artikulierenden Flächen sind kongruent bei guter Deckung der Hüftköpfe durch die Pfannen. Keine intra- oder periartikulären Verkalkungen. Das Iliosakralgelenk und der Symphysenspalt sind normal weit, glatt und scharf begrenzt. Das Os sacrum und die mitdargestellten Anteile der LWS sind unauffällig. Im Bereich der Weichteile keine pathologischen Verkalkungen oder röntgenschattengebende Fremdkörper.

Ergebnis:
Regelrechte Darstellung des Beckens und des Hüftgelenkes rechts.

### Punkt 7: HWS mit Funktion (`SR3-HWS-FUNKTION`)

**Halswirbelsäule in 2 Ebenen mit Funktionsaufnahmen**

Befund:
Normale Lordose der HWS. Die HWK sind nach Anzahl, Form, Größe und Stellung zueinander regelrecht. Mineralgehalt und Knochenstruktur sind unauffällig. Die kortikalen Randkonturen sind einschließlich der Grund- und Deckplatten glatt und scharf abgrenzbar. Die Dorn-, Quer- und Gelenkfortsätze sind ordnungsgemäß konfiguriert. Die Unkovertebralgelenke und kleinen Zwischenwirbelgelenke sind ohne Auffälligkeiten. Die Bandscheibenräume sind normal hoch. Der Spinalkanal ist normal weit. Regelrechte Darstellung des Dens axis mit unauffälligen Atlantoaxialgelenken.
HWS: Regelrechte Stellung in maximaler Ante- und Retroflexion. Physiologisches Treppenphänomen der Wirbelkörper-Hinterkanten bei Anteflexion. Keine pathologische Ventral- oder Dorsalverschiebung einzelner Vertebrae.
Bandscheibenfächer: Reguläre Form bei beiden Beugeaufnahmen.
Bewegungsdiagramm: Normale Winkelverhältnisse im Bereich HWK 2 bis HWK 7.
Die prävertebralen Weichteile unauffällig.

Ergebnis:
Regelrechte Darstellung der HWS. Kein Hinweis auf eine segmentale Instabilität.

### Punkt 7: HWS mit Foramina (`SR3-HWS-FORAMINA`)

**Halswirbelsäule in 2 Ebenen mit Neuroforaminaaufnahmen**

Befund:
Normale Lordose der HWS. Die HWK sind nach Anzahl, Form, Größe und Stellung zueinander regelrecht. Mineralgehalt und Knochenstruktur sind unauffällig. Die kortikalen Randkonturen sind einschließlich der Grund- und Deckplatten glatt und scharf abgrenzbar. Die Dorn-, Quer- und Gelenkfortsätze sind ordnungsgemäß konfiguriert. Die Unkovertebralgelenke und kleinen Zwischenwirbelgelenke sind ohne Auffälligkeiten. Die Bandscheibenräume sind normal hoch. Der Spinalkanal ist normal weit. Regelrechte Darstellung des Dens axis mit unauffälligen Atlantoaxialgelenken.
Pars interarticularis und Processus articulares: Anatomisch normal geformt, glatt und scharf konturiert. Artikulierende Flächen normal weit zueinander.
Foramina intervertebralia: Normal geformt und regelrecht weit.
Die prävertebralen Weichteile unauffällig.

Ergebnis:
Regelrechte Darstellung der HWS.

### Punkt 7: HWS mit Funktion und Foramina (`SR3-HWS-FUNKTION-FORAMINA`)

**Halswirbelsäule in 2 Ebenen mit Funktionsaufnahmen und Neuroforaminaaufnahmen**

Befund:
Normale Lordose der HWS. Die HWK sind nach Anzahl, Form, Größe und Stellung zueinander regelrecht. Mineralgehalt und Knochenstruktur sind unauffällig. Die kortikalen Randkonturen sind einschließlich der Grund- und Deckplatten glatt und scharf abgrenzbar. Die Dorn-, Quer- und Gelenkfortsätze sind ordnungsgemäß konfiguriert. Die Unkovertebralgelenke und kleinen Zwischenwirbelgelenke sind ohne Auffälligkeiten. Die Bandscheibenräume sind normal hoch. Der Spinalkanal ist normal weit. Regelrechte Darstellung des Dens axis mit unauffälligen Atlantoaxialgelenken.
HWS: Regelrechte Stellung in maximaler Ante- und Retroflexion. Physiologisches Treppenphänomen der Wirbelkörper-Hinterkanten bei Anteflexion. Keine pathologische Ventral- oder Dorsalverschiebung einzelner Vertebrae.
Bandscheibenfächer: Reguläre Form bei beiden Beugeaufnahmen.
Bewegungsdiagramm: Normale Winkelverhältnisse im Bereich HWK 2 bis HWK 7.
Pars interarticularis und Processus articulares: Anatomisch normal geformt, glatt und scharf konturiert. Artikulierende Flächen normal weit zueinander.
Foramina intervertebralia: Normal geformt und regelrecht weit.
Die prävertebralen Weichteile unauffällig.

Ergebnis:
Regelrechte Darstellung der HWS. Kein Hinweis auf eine segmentale Instabilität.

### Punkt 7: LWS mit Funktion und Schrägaufnahmen (`SR3-LWS-FUNKTION-SCHRAEG`)

**Lendenwirbelsäule in 2 Ebenen mit Funktionsaufnahmen und Schrägaufnahmen**

Befund:
Harmonische Lordose der Lendenwirbelsäule. Die LWK sind nach Anzahl, Form, Größe und Stellung zueinander normal. Mineralgehalt und Knochenstruktur sind regelrecht. Die kortikalen Randkonturen sind einschließlich der Grund- und Deckplatten glatt begrenzt. Die Abgänge der Bogenwurzeln und die Dorn-, Quer- und Gelenkfortsätze sind regulär konfiguriert. Die Zwischenwirbelräume und der Spinalkanal sind normal weit. Regelrechte Ausbildung der Interartikularportionen und der Wirbelbögen ohne Nachweis eines spaltförmigen Defektes. Die Processus articulares sind anatomisch normal geformt. Die artikulierenden Flächen sind glatt und scharf abgrenzbar und stehen normal weit zueinander.
LWS: Regelrechte Ausbiegung bei seitlichen Aufnahmen in maximaler Retro- bzw. Anteflexion. Keine pathologischen Ventral- oder Dorsalverlagerungen einzelner Wirbelkörper.
Bandscheibenfächer: Physiologische, gleichgerichtete Form bei beiden Beugeaufnahmen.
Bewegungsdiagramm: Normal.
In den abgebildeten Weichteilen kein Hinweis auf Fremdkörper oder Verkalkungen.

Ergebnis:
Regelrechte Darstellung der LWS. Regelrechte Darstellung der Interartikularportionen der LWK. Kein Hinweis auf eine segmentale Instabilität.

### Punkt 7: Handgelenk mit Kahnbeinserie (`SR3-HANDGELENK-KAHNBEIN`)

**Handgelenk rechts in 2 Ebenen und Kahnbeinserie**

Befund:
Nach Form, Größe und Anzahl regelrechte Abbildung der Skelettanteile des Handgelenkes. Die Stellung der einzelnen Handwurzelknochen zueinander, zu den Metakarpalia sowie zu Radius und Ulna ist ordnungsgemäß. Form, Größe und Stellung des Os scaphoideum sind normal. Mineralgehalt und Knochenstruktur sind regelrecht. Glatte und scharfe Begrenzung der Kortikalis ohne Nachweis einer pathologischen Konturunterbrechung. Die Gelenkflächen sind regulär geformt. Normal weite Gelenkspalten. Die mitabgebildeten Anteile von Radius, Ulna und der Metakarpalia sind unauffällig. Die Scapholunäre Distanz regelrecht. Neutralstellung der Ulna. Regelrechte Weichteilverhältnisse ohne röntgenschattengebende Fremdkörper oder Verkalkungen.

Ergebnis:
Regelrechte Darstellung des Handgelenkes rechts. Regelrechte Darstellung des Os scaphoideum.

## Einspielen (Teil 2, Zwischenstand 27.12.2026, ca. 14:20)
- 3.35.103 ist fertig (live seit 14:05), am Mac lief keine andere Freigabe.
- Tag 3.35.105 auf c534655, Windows-Bau grün, GitHub-Release „Latest“ = 3.35.105 (EXE sha256 74341972096799e564276103d57f14523ebc8c96f75187f4d662ce4f38dda316).
- Freigabeprüfung am Mac läuft seit 14:15; sie spielt bei Grün selbst in die Übung ein (spätestens 22:00).
- Offen (Folgeauftrag `standardbefunde-ruecklauf-n3-einspielen-n2`, ab ca. 15:47): Stand lesen, Probe an der laufenden Übung, Zweig `freigabe-3.35.105` prüfen, Karten #829/#782, /tmp/standard105 am Mac entfernen.

## Einspielen abgeschlossen (27.12.2026, 16:10)
- Freigabeprüfung 3.35.105 im Browser grün (15:45), Zweig `freigabe-3.35.105` (e54e9b7) ist auf origin.
- Eingespielt, `EINSPIELEN FERTIG rc=0` um 16:03 (Einspielen, Gerüst, Beleg, Lage je 0).
- Probe an der laufenden Übung 16:08: live 3.35.105, 34 Fälle, 0 rot. Übungsseite antwortet (HTTP 200).
- Karten #829 und #782 erledigt. `/tmp/standard105` am Mac entfernt.

## Abschluss
Deine acht Punkte gelten seit heute rund 16 Uhr in der Übung, bitte die Seite neu laden. Alle 34 Probefälle dazu stimmen.
Am Ordi kommen sie frühestens mit dem Tausch am 4. Jänner ab 17:35.
Die zusammengesetzten Texte (Punkt 1 und 7) stehen nicht im Sheet: Du siehst sie in der Übung, wenn du einen Fall mit diesen Leistungen befundest.
Eine Frage zur Schilddrüse: Soll „Beide Schilddrüsenlappen von normaler Form und Größe“ stehen bleiben, wenn du ein Volumen diktierst? Derzeit ersetzt das Volumen den Satz.
