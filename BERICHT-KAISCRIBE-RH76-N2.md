# Bericht kaiscribe-rh76-n2 (20.12.2026, Hetzner-Nachtspur)

Das ist der Rest aus kaiscribe-rh76-n1: Georgs Nachträge 4–7 und 11a vom 19.12.2026. Alles gilt für rg und für kp in der
Kompakt-Kette (Peter 19:53 „Kompaktmodus mitverbessern“). Nichts davon ist „nur rg“.

## Was gebaut ist
1. **Regionswort am Satzanfang (Nachtrag 4.1/5.2, RH36).** „Sonographie Abdomen mäßiggradige Steatosis hepatis“ und
   „Sono Abdomen …“ steuern nur noch, in welche Untersuchung der Satz kommt. Das Wort steht nicht mehr im Befund oder
   Ergebnis (RH43 gilt jetzt auch für Sono): `normalgeruest.regionswort_weg` + `_MODALITAET_VOR`.
2. **Steatosis hepatis (Nachtrag 5.1/6/7, RH2/RH36).** Der Befund bekommt die Beschreibung je Grad aus der Wortlautliste,
   z. B. „Mäßiggradig erhöhte Echogenität des Leberparenchyms.“. Der Grad kommt nur aus dem Diktat.
   Ersetzt wird nur der Struktur-Teil des Leber-Normalsatzes. Der Rest bleibt: „Die Leber ansonsten von normaler Form und
   Größe.“. Das Ergebnis heißt nur „Mäßiggradige Steatosis hepatis.“. Ein Satz mit weiterem Inhalt (z. B. „Steatosis hepatis
   Grad 1-2 ohne fokale Läsionen, DD …“) bleibt wörtlich. Code: `steatose_wortlaut`, `_leber_echo_ersetzen`.
3. **Organ-Zuordnung (Nachtrag 7, RH2).**
   - Ursache bei RH2: „… mit maximal 11 mm. 3 mm messende parapelvine Nierenzyste rechts.“ galt als EIN Satz. Eine Zahl
     nach „mm.“ wurde nicht als neuer Satzanfang erkannt. So hatte der Satz zwei Organe und kam ans Ende.
   - Jetzt gilt dort eine Satzgrenze (`_MASS_SATZGRENZE`). Der Gallenstein ersetzt den Gallenblasen-Satz. Die kleine Zyste
     steht im Nieren-Teil: „3 mm messende parapelvine Nierenzyste rechts. Beide Nieren ansonsten von normaler Form, Größe
     und Struktur.“.
   - Komplizierte oder große Zysten (cm, Abklärung) ersetzen den Nieren-Satz wie bisher.
   - Jeder Befund ist ein eigener Ergebnispunkt. Andere Organe ersetzen wie bisher den Normalsatz ihres Organs.
4. **Titel-Sprachbefehle (Nachtrag 5.3, RH36).** Neue Befehle:
   - „Titel: …“ und „Überschrift …“ setzen den Titel.
   - „Ersetze Weichteile durch …“, „Streiche Weichteile und ersetze durch …“ und „statt Weichteile …“ wirken auch auf den
     Titel. Aus „Sonographie der Weichteile“ wird z. B. „Sonographie der peripheren Lymphknotenstationen“.
   - „Nur Text“ macht den Abschnitt ohne Normaltext, es bleibt nur das Diktierte.
   - Kurzform „(Sonographie der) periphere(n) Lymphknotenstationen“ am Anfang eines Weichteil-Sono-Diktats: Der Titel wird
     „Sonographie der peripheren Lymphknotenstationen“, dazu kommt der Lymphknoten-Normaltext. Das ist der häufigste
     Ordi-Wortlaut aus 133 echten Befunden.
   - Es gibt keine Auto-Erkennung aus der Leistung.
   - Die Befehle stehen in der Befehlsliste/Hilfe (`spickzettel_sprache`).
   - „Lymphknoten Stationen“ wird zu „Lymphknotenstationen“ zusammengeschrieben.
5. **LWS-Diagnosen (Nachtrag 11a, RH8).** Jede Diagnose ist ein eigener Ergebnispunkt. Im Befund steht der Ordi-Wortlaut
   der Wortlautliste, also Diagnose mit Grad und Höhe, z. B. „Mäßiggradige Facettengelenksarthrosen L4/L5 und L5/S1.“.
   Es gibt keinen K&L-Text und die KI formuliert den Satz nicht um (Beschreibungs-Schritt: BESCHRIEBEN).
   Widersprechende Normalsätze fallen weg: kleine Wirbelgelenke, Zwischenwirbelräume. Neu: Bei einer Listhese wird gekürzt
   auf „Die LWK sind nach Anzahl, Form und Größe regelrecht.“.
   - Ursache bei 3.35.63: Das Segment war gesprochen („L4 L5“) und die Listhese war kein Ergebnis-Wort (beides seit
     rh76-n1/uebung-korrekturen behoben). Es gab keine Regel für „Stellung zueinander regelrecht“. Der Diagnose-Satz ging an
     die KI, die laut Prompt Deskriptoren statt Diagnose-Namen schreiben soll. Das widerspricht Georgs eigenem Wortlaut.
   - Abgestimmt mit kaiscribe-normalsatz-raus-allgemein-n1: Diese Wortlaut-Tabelle hat keine LWS-Regel. Der Katalog
     entfernt die Sätze wie bisher, nur der Stellungs-Teil ist neu.

## Wortlautliste: warum sie bisher nicht automatisch wirkte
- Die Satz-Bibliothek (Regel A, automatisch übernommen) wirkt nur bei Vorschlag (Senf) und „Unverändert zur
  Voruntersuchung“. Beim Diktat wirkt sie nicht (im Code als „später Diktat“ vermerkt).
- Beim Diktat sieht nur der KI-Beschreibungsschritt die Wortlaute als `<ordi_wortlaute>`, und zwar nur Einträge der
  Bibliothek.
- „Steatosis hepatis“ ist in der Jahresauswertung als „schwierig“ markiert (die Originale sind uneinheitlich). Deshalb kam es
  nie in die Bibliothek: dort gibt es 0 Einträge dazu.
- Die Wirbelsäulen-Wortlaute sind Diagnose-Namen. Der Prompt verlangt aber Deskriptoren.
- **Vorschlag:** Die Diagnosen mit fertiger Beschreibung schrittweise wie hier fest einbauen, je mit Soll-Fall.
  - 429 Gruppen haben einen Vorschlag. Davon haben 175 eine echte Beschreibung (anders als das Ergebnis) und sind nicht
    „schwierig“.
  - 91 davon kommen in ≥ 40 Befunden vor. Die Liste steht in `~/cj/work/kaiscribe-rh76-n2/wortlaut_beschreibungen.md`.
  - Die häufigsten: LWS Spondylose („<Grad> deformierende Spondylose.“), Nearthrosis interspinosa, Spondylarthrose,
    Hüftkopftiefstand, AC-Gelenksarthrose, Großzehengrundgelenksarthrose, Kalksalzminderung → Osteopenie, Gelenkerguss Knie,
    Hallux valgus, Patellasporn, Knie-TEP, Zustand nach Cholezystektomie („Die Gallenblase wurde entfernt.“).

## Soll-Fälle und Register
- 5 neue Regeln (Datum 19.12., jede mit kp-Soll-Fall):
  - `rh36-regionswort-sono`
  - `rh2-steatose-wortlaut`
  - `rh2-organ-zuordnung`
  - `rh36-titel-befehle`
  - `rh8-ws-wortlaut`
- 16 neue Soll-Fälle (8 rg + 8 kp). Darin sind Georgs Übungsdiktate RH1/RH36, RH2 und RH8 vom 18.12. wörtlich enthalten,
  dazu Titel, Streiche/Ersetze, statt, Nur Text und Lymphknoten-Kurzform.
- 4 Soll-Fälle bewusst nachgezogen, wegen Georgs neuer Regel (Steatose-Beschreibung, Zyste im Nieren-Teil):
  - NB-N3-ORGAN-STEATOSE (rg)
  - NB-N4-HALSGEFAESSE-OHNE-KOPF (rg)
  - NS-RH2-STEATOSE-KONKREMENT-NIERENZYSTE (rg)
  - NS-RH2-…-KP (kp)
- Alle anderen rg-Soll-Fälle sind unverändert grün.
- Die Ergebnis-Aufzählung für kp stand schon auf [rg, kp]. Der kp-Fall RH72 (Knie bds. + OSG bds.) existiert schon
  (RH72-ERGEBNIS-AUFZAEHLUNG-KP) und ist grün.
- Soll-Fälle insgesamt: 346 Fälle. Bei 346 von 346 ist das Befundfeld gleich dem Soll.

## Gutachter (Übungsfälle 14.–18.12. mit Gutachter-Urteil, 225 Fälle; 19.12. hat in den Daten keine kp-Fälle)
| | vorher (main 8a0f20a) | nachher |
|---|---|---|
| rg stimmig | 96/116 = 83 % | 96/116 = 83 % |
| kp stimmig | 76/109 = 70 % | 76/109 = 70 % |
| feste Prüfungen rot rg / kp | 2 / 12 | 2 / 12 |

- Nur 4 Texte haben sich geändert (2× Steatose rg, 2× Nierenzyste kp). Die Übungsdiktate sind meist Ergebnis-Sätze.
- Im ersten Lauf bemängelte der Gutachter bei kp RH104 und RH24 „Beide Nieren von normaler …“ ohne Einschränkung neben einer
  Zyste. Deshalb steht dort jetzt „ansonsten“. Danach waren alle 4 stimmig.
- Die feste Prüfung `widerspruch_organ` zählt einen mit „ansonsten“ eingeschränkten Organsatz nicht mehr als Widerspruch.
  Das ist dieselbe Logik wie bei der Normalsatz-Regel.
- Dateien: `~/cj/work/kaiscribe-rh76-n2/v_fest.json` (vorher), `n_fest.json` (nachher).

## Gates (Hetzner, Fake-Tk)
- Alle 133 Tests aus test.yml sind grün, mit einer Ausnahme: `test_nur_befund_exe` P1 ist rot, 2 Fälle „ohne Vorlage“.
  Dieses Rot gibt es schon auf main (aus rh76-n1). Der laufende Mac-Job `kaiscribe-ergebnis-aufzaehlung-n2-einspielen`
  behebt es (nbAn ohne geruest_normal). Ich habe es nicht angefasst, damit es keinen Konflikt gibt.
- `test_vorbefund_datum` war einmal rot. Bei 3 Einzelläufen und einem Blocklauf war er grün, er ist also nicht durch diesen
  Job verursacht.
- tsc/eslint und Browser gehen am Hetzner nicht. Das prüft der Freigabe-Beleg beim Einspielen.

## Einspielen
- Kein eigener Versionssprung, denn zwei Einspiel-Jobs sind schon in der Queue: `ergebnis-aufzaehlung-n2-einspielen`
  läuft am Mac, `uebung-korrekturen-1912-n1-einspielen` wartet. Der wartende Job startet von main und bekommt einen
  Nachtrag: rh76-n2 ist dabei, dazu VM-Probe RH1/RH2/RH8 und die Titelbefehle in der Übung.
- Georgs Übungs-Korrekturen vom 19.12.: Der Abruf über die VM brach mit „scp Connection closed“ ab. Die Diktate habe ich
  direkt geholt (schreibplatz 20261218 RH1/RH2/RH8 + abgaben.json). Weitere RH2/RH36/RH25/RH8-Korrekturen lagen dort nicht.

## Offen
- „Streiche Weichteile und ersetze durch periphere Lymphknotenstationen“ ändert nur den Titel, der Weichteil-Normaltext
  bleibt. Den Lymphknoten-Normaltext gibt es nur mit der Kurzform am Diktatanfang, wie im Nachtrag beschrieben.
- Browser-Probe der neuen Befehle in der Übung macht der Einspiel-Job (am Mac).

## Abschluss
- Georgs Nachträge 4–7 und 11a sind gebaut, für ihn und im Kompaktmodus.
- Leberverfettung: Im Befund steht jetzt die Beschreibung, z. B. „Mäßiggradig erhöhte Echogenität des Leberparenchyms“. Im
  Ergebnis steht nur die Diagnose.
- Organbefunde wie die kleine Nierenzyste kommen in den Satz ihres Organs, nicht mehr ans Ende. Jeder Befund ist ein eigener
  Punkt.
- „Sonographie Abdomen …“ am Satzanfang steht nicht mehr im Text.
- Neue Sprachbefehle: „Titel: …“, „Ersetze Weichteile durch …“ (wirkt auf den Titel), „Nur Text“ und die Kurzform
  „periphere Lymphknotenstationen“.
- LWS: Jede Diagnose ist ein eigener Ergebnispunkt. Im Befund steht Georgs Wortlaut, widersprechende Normalsätze fallen weg.
- 346 von 346 Soll-Fällen sind grün, 16 davon sind neu.
- Gutachter vorher → nachher: Georg 83 → 83 %, Kompakt 70 → 70 %. Nichts ist schlechter geworden.
- In die Ordi kommt es mit dem nächsten Einspielen.
