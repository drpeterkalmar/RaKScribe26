# Bericht kuerzel-seite-umstellung-retrotest-n2 (20.12.2026, nur lesend)

Frage (Peter, RaK Sonstiges, 20.12. 18:49): Vor der geplanten Umstellung soll ausführlich rückwirkend getestet werden. Geplant ist: hüop („Hüftgelenk bei Endoprothese“) wird durch
hüpl/hüpr/hüpb ersetzt, usschult („Sonographie der Schulter“) durch sosul/sosur/sosub. Die Seitenkürzel bekommen dazu den Baum des alten Kürzels.

Für diesen Test wurde nur gelesen. CAS lief nur mit SELECT/READ ONLY über den KaiRIS-Lesezugang auf der Automaten-VM, am So 20.12. von 19:20 bis 20:45 Uhr. Es gab keine Änderung in CAS,
kein Plaza, keine Nachricht ans Team und keine Code-Änderung. Geprüft sind alle Buchungen vom 01.01.2024 bis 18.12.2026: 1.256× hüop und 1.666× usschult, ohne
Stornos und ohne den Testpatienten. Die Seite kommt aus dem vidierten Befund: der CDA-Fassung, und wo es keine gibt, aus dem Brief.

## Ergebnis für Peter

1. **Abrechnung 1:1: keine Abweichung, wenn die Bäume vollständig kopiert werden.** Jede Buchung wurde virtuell auf das Seitenkürzel umgebucht und neu bepreist.
   In jedem Fall kommen dieselben Positionen, Mengen und Beträge heraus. Die Abweichung ist **0,00 €** je Kasse. Geprüft wurden seit 07/2025 1.418 Fälle mit 51.437 €, seit 2024
   2.922 Fälle mit 104.080 €:

   | Kasse | hüop Fälle (seit 07/25) | € seit 2024 | usschult Fälle (seit 07/25) | € seit 2024 | Abweichung |
   |---|---|---|---|---|---|
   | ÖGK | 748 (372) | 25.533,07 | 1.196 (578) | 32.169,22 | 0,00 |
   | BVAEB | 315 (157) | 21.472,49 | 309 (150) | 9.681,48 | 0,00 |
   | SVS | 129 (58) | 6.960,64 | 136 (71) | 3.265,48 | 0,00 |
   | SVS-LW | 8 (5) | 418,59 | 17 (5) | 401,13 | 0,00 |
   | KFA | 1 (1) | 60,03 | 1 (1) | 29,48 | 0,00 |
   | Privat | 55 (16) | 4.088,22 | – | – | 0,00, **nur wenn die Privat-Zeile neu angelegt wird** |

   Der Sono-Topf und die Zählung je Position (843, SP7, 763, R318) bleiben gleich. Die Positionen hängen am Tarif, nicht am Kürzel. KaiRIS-Abrechnung,
   DVP, Honorarnote und Cockpit-Leistungswert zählen nach Position. Degression, Kombinationsregeln oder Höchstgrenzen am Kürzel gibt es nicht:
   Die Regel-Tabelle ist leer, Degression steht überall auf „nein“, und es gibt keinen Degressionsvermerk an den Positionen.
   Das Kinder-Kürzel im Baum (hüpb bei hüop, sosub bei usschult) ist nur der Kopf des Baums. In keinem der 2.984 Besuche entstand daraus eine eigene Leistung.

2. **Heute ist das NICHT so: Ohne Vorarbeit würde die Umstellung alles auf 0 € setzen.** Die Seitenkürzel haben in keinem Katalog einen Baum.
   Nur einblenden hieße also: ab sofort etwa **51.000 € je 18 Monate** ohne Abrechnung. Außerdem muss außer dem Baum mitgenommen werden:
   - **Privat:** hüpl/hüpr/hüpb gibt es im Privatkatalog gar nicht. Die Zeilen müssen neu angelegt werden (R4c×1 + R4f×2). Sonst fehlen seit 07/2025 1.244,63 €. Auffällig: Bei 49 von 55
     Privat-Fällen wurde R4c heute schon von Hand gestrichen. Das bleibt so, gehört aber in die Inventur.
   - **Beidseits** wurde bisher immer als *ein* hüop bzw. usschult mit **Menge 2** gebucht. Das waren 165× Hüfte und 88× Schulter seit 2024, es wurde nie zweimal gebucht und nie von Hand geändert.
     Damit es gleich bleibt, braucht hüpb/sosub den **doppelten** Baum (z. B. 763×2, SP7×2). Bekommt hüpb nur den einfachen Baum und das Team bucht Menge 1, fehlen seit 07/2025
     2.456 € (Hüfte) + 1.159 € (Schulter). hüpl + hüpr für einen Besuch zu buchen, ist abzuraten: Das ergibt zwei Untersuchungen auf der Arbeitsliste.
   - **Kopffelder je Katalog angleichen:** Die Hüft-Seitenkürzel stehen auf Gerät „CR,RF“ statt „CR“. PACS-Auftrag, Tarifgruppe, Degression und Mammo-Kennzeichen sind
     teils leer, und in ÖGK steht „Preis 0“ statt leer. Bei Schulter fehlt die Fachgebiet-Zuordnung. Gerät, Tarifgruppe, Abrechnungskreis und APPC-Code (mit Seite) passen
     sonst schon. Ein leeres PACS-Auftrags-Feld hat die Arbeitsliste 2026 bei anderen Kürzeln nicht verhindert, wir gleichen es trotzdem an.
   - **Kleine Altkataloge** (KFA Wien, GUTG, „ungültig“) haben kein Seitenkürzel, seit 2024 aber auch keine Buchung. Dort hüop/usschult nicht ausblenden oder die Zeilen mit anlegen.

3. **Außerhalb des Tarifs muss Folgendes mit umgestellt werden** (Code gelesen, nichts geändert):
   - **Befund-Titel:** Im Titelkatalog des Formatierers und in den Senf-Titeln fehlen die sechs Seitenkürzel. Der Befund hieße dann
     „Hüfte li./Endoproth.“, bei Schulter stünde nur das nackte Kürzel. Das muss vor dem Einblenden ergänzt und eingespielt werden.
   - **Cockpit/Online-Termin:** Die Regionen-Regel „Gelenke/Sehnen“ erkennt sosul/sosur/sosub nicht. Statistiken nach Kürzelkombination beginnen mit neuen
     Schlüsseln. Die KaiRIS-Monatsprüfung meldet „Untersuchung nicht gebucht“, solange Termine noch das alte Kürzel tragen. Das ist in der Übergangszeit ein Fehlalarm.
   - **Schon gleichwertig, nichts zu tun:** Geräte-Arbeitsliste/Modalität (folgt dem Gerätefeld), Sonographer-Honorar (zählt Ultraschall nach Gerät, nicht nach
     Kürzel), IB-Lab-Weiche/HIPPO (Hüft-Seitenkürzel schon eingetragen), Dosis-Gruppe Becken/Hüfte, Sono-Gruppe im Cockpit, KaiScribe-Vorlage und Seitenerkennung,
     APPC/ELGA (der Code mit Seite ist hinterlegt). Diagnosen, Terminkalender, Formulare, Vorlagen und Ersatzkürzel-Regeln im CAS verweisen nirgends auf die
     Kürzel. Die Online-Buchung bietet die beiden Untersuchungen nicht an.
   - **Neu durch die Seite:** Bei hüop sagt der Befundtext oft nicht eindeutig, welche Seite gemeint ist. Seit 07/2025 war das in 158 von 553 einseitigen Fällen so, in 157 weiteren
     nannte der Text beide Hüften. Die Anmeldung muss die Seite also aus der Zuweisung nehmen. Ein falsch gewähltes Kürzel ändert den Betrag nicht, kann aber einen Seitenwiderspruch im
     Befund erzeugen. Bei Schulter ist die Seite in 95 % eindeutig.

4. **Die usschult-Buchungen im Kürzelkatalog 9999 wurden nicht abgerechnet.** Seit 07/2025 sind es 4 Fälle, seit 2024 sind es 7. In jedem Fall lag der *ganze* Besuch in 9999, auch das Röntgen
   daneben. Es gab keine Tarifposition und keine Rechnung. Das ist ein Besuch ohne Abrechnung und hat nichts mit dem Kürzel zu tun. Mit sosul/sosur wäre es genauso (0 €).

5. **Empfehlung: Umstellen ja, aber erst als Teil von Paket 1 der Leistungskatalog-Inventur und nach der Team-Abstimmung.** Reihenfolge:
   (a) Seitenkürzel in jedem Katalog vorbereiten und dabei ausgeblendet lassen: Baum kopieren, beidseits ×2, Privat-Zeilen neu, Kopffelder angleichen.
   (b) Per Abfrage gleich belegen. Die Prüfabfrage dafür liegt bereit.
   (c) Titel und Senf-Titel ergänzen und einspielen, dazu die Cockpit-Regel.
   (d) Team einweisen: beidseits = ein bds-Kürzel, Menge 1.
   (e) Umschalten nach Ordi-Schluss zu Peters Termin.
   Der Rückweg ist dasselbe Feld „ausgeblendet“ rückwärts. Die vorbereiteten Bäume dürfen bleiben, und schon gebuchte Fälle rechnen gleich ab. Die Klick- und
   Rückweg-Liste liegt bei den Rohdaten. Die Menüpfade der CAS-Oberfläche sind dort nicht geprüft.

## Rohdaten, Übergabe

Hetzner `~/cj/work/kuerzel-seite-umstellung-retrotest-n2/`: `LIESMICH.md` (Dateiliste), `ergebnis.json` (alle Zahlen für den Inventur-Job
cas-leistungskatalog-bereinigung-n1 bzw. leistungskatalog-bereinigung-analyse-n1, ohne Neuberechnung übernehmbar), `KLICKLISTE.md` (Vorbereitung, Umschalten, Rückweg,
Prüfabfrage), VM-Abfragen `vm/rt_*.py` mit Ausgaben, Auswertung `bin/*.py`. Besuche stehen nur als Hash-ID, ohne Namen und ohne Texte.

## Offene Punkte

- Menüpfade in der CAS-Tarifverwaltung sind vor Ort nicht gesehen. Die Klickliste nennt die Datenbankfelder.
- Ob 763×2 (ÖGK) für beidseitige Prothesen tariflich richtig ist, wurde nicht geprüft. Bei normalen Hüften gibt es für beidseits die Position 762. Das wird bei der Umstellung nicht geändert,
  gehört aber in die Inventur, ebenso der Privat-Baum mit dem gestrichenen R4c.
- Ein Privat-Kürzel für Schulter-Sono mit Seite gibt es nicht (Privat bucht usschul). Für „ein Kürzel für alle Kassen“ fehlen sosul/sosur/sosub in Privat.

## Abschluss

Der Rückblick-Test ist fertig, alles wurde nur gelesen und in CAS nichts geändert. Geprüft sind 2.922 Buchungen seit 2024 (104.080 €).
Werden die Bäume vollständig kopiert, ändert sich bei keiner Kasse ein Cent.
Heute haben die Seitenkürzel aber noch gar keinen Tarif. Nur einblenden hieße 0 €.
Mitzunehmen sind außerdem: neue Privat-Zeilen für die Hüfte, ein doppelter Baum für beidseits (bisher Menge 2: 165 Hüften, 88 Schultern) und einige Kopffelder.
Außerhalb von CAS fehlen die Befund-Titel für die sechs Seitenkürzel und eine Cockpit-Regel. Arbeitsliste, Honorare und Weiche passen schon.
Die 4 Schulter-Sonos im Kürzelkatalog waren Besuche ganz ohne Abrechnung. Das liegt nicht am Kürzel.
Empfehlung: umstellen ja, als Teil von Paket 1 der Katalog-Inventur, nach der Team-Abstimmung. Erst ausgeblendet vorbereiten und prüfen, dann umschalten.
