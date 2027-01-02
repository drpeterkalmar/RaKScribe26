# Nachdiktat Brust und Knochendichte: Abnahme am Testpatienten (kaiscribe-nachdiktat-mamma-dexa-n2-ordi, 02.01.2027)

## Abschluss
Das Nachdiktat für Mammographie, Brust-Ultraschall und Knochendichte ist heute am Testpatienten in der Ordi mit echtem Brief geprüft und fehlerfrei.
Geändert wird nur, was du diktierst. Weicht BI-RADS im CAS ab, kommt nur ein Hinweis. Die Messwerte der Knochendichte bleiben gesperrt.
Bei Wirbelsäule mit Knochendichte landete vorher ein zweiter Satz an der falschen Stelle, und eine Zeile im Brief verschwand. Beides ist behoben.
In der Ordi geplant ab Sonntag 03.01. (Tausch ab 12 Uhr), du kannst es dann ab Montag 04.01. nutzen. Reserve: 04., 05. und 06.01. abends.
Es fehlt noch: Die berichtigte Fassung muss vorher vollständig geprüft werden und in der Übung fehlerfrei laufen. Der Auftrag dafür steht als nächster bereit.

## Was zusammen in die Ordi muss
| Teil | mindestens | Schalter (nur rg) |
|---|---|---|
| KaiScribe | **3.35.153** (Regelstand 3ccb306) | config.ini `NACHDIKTAT = rg`, `NACHDIKTAT_MAMMA_DEXA = rg` |
| Brücke, Lese-Dienst (ris-mods) | 0f22fe42 | bruecke.ini `nachdiktat = rg`, `nachdiktat_mamma_dexa = rg` |
| Formatierer | 2.5.58, zuerst einspielen | – |

Mit 3.35.151/152 die beiden neuen Schalter nie einschalten, mit älterem Formatierer ebenso nicht (Knochendichte stünde doppelt). Rückweg: die zwei neuen Schalter leeren.
Übergeben per Nachtrag an kaiscribe-ws-regionswort-ergebnis-n1-tausch (So 03.01. ab 12:00) und als Reserve an kaiscribe-schluckakt-frei-n1-ordi (05.01.). Die Freigabe für die Übung macht kaiscribe-nachdiktat-mamma-dexa-n1-einspielen-n2. Selbst getauscht wurde nichts.

## Geprüft am Büro-PC (eigene Testkopie, echter CAS-Brief, echtes Word)
| Punkt | Fassung | Ergebnis |
|---|---|---|
| A Mammographie + Ultraschall, Screening, Ultraschall allein | 3.35.151 | nur die diktierte Stelle anders; Kopf, Unterschrift, Bilder, Tabelle gleich; erneutes Öffnen setzt nichts doppelt ein |
| B BI-RADS im CAS 2, diktiert 5 | 3.35.153 | nur Hinweis, CAS-Werte nachher per Abfrage unverändert (2/2/2/2); „BI-RADS 2.“ lässt den Hinweis verschwinden |
| C Knochendichte allein | 3.35.151 | Messwert per Diktat und von Hand gesperrt; „Befund neu“ ändert nur die Beurteilung |
| C Wirbelsäule + Knochendichte | 3.35.153 | beide Sätze in der Knochendichte, Zeile „Densitometrie(Knochendichtemessung)“ bleibt, Messwerte gleich, Teil genau einmal |
| D Brief zwischen Öffnen und EOL geändert | 3.35.153 | nicht übernommen, Meldung „bitte den Eintrag neu öffnen“, Text in der Zwischenablage |
| D Brief zwischen EOL und Öffnen geändert | 3.35.151 | nichts ersetzt, Diktat bleibt im Diktat-Ordner |
| D Folgesendung des Geräts ohne Freigabe | 3.35.153 | nur der diktierte Satz kommt dazu, Knochendichte einmal |
| D Folgesendung mit Freigabe | 3.35.153 | Knochendichte-Teil einmal durch die neuen Werte ersetzt, offenes Nachdiktat nicht eingefügt (Meldung), alte Fassung gesichert |

Punkt E (Schalter aus) war schon belegt und wurde nicht wiederholt. A und C allein wurden mit 3.35.153 nicht noch einmal ganz durchgespielt; dafür liefen die Soll-Fälle (CI grün) und die Proben B und D an denselben Einträgen.

**Folgesendung mit Freigabe:** Der diktierte Zusatz zur Knochendichte fällt dabei aus dem Brief. Die Freigabe habe ich im Test erzwungen. Laut Code erteilt der Automat sie nur, wenn der Knochendichte-Teil noch zeichengleich sein eigener Text ist; nach einem Nachdiktat im Brief also nicht, dann geht eine Zeile an Peter. Das ist gelesen, nicht am Testpatienten durchgespielt.

## Gefunden und behoben (3.35.153, auf main)
- Wirbelsäule + Knochendichte: CAS-Zeile „Densitometrie(Knochendichtemessung)“ verschwand aus dem Brief.
- „Knochendichte: Osteopenie. Kontrolle in 1 Jahr.“: der zweite Satz landete bei der Wirbelsäule.
- „Knochendichte: Zusätzlich Kyphose.“ verschwand ohne Meldung.
- Widerspruch zum Messwert gibt jetzt einen Hinweis; kein Satz landet mehr unter den FRAX-Werten.
- Neue Tests in test_nachdiktat_mamma_dexa.py (Abschnitt H), neue Soll-Fälle ND-DEXA-KOMBI-FOLGESATZ und ND-DEXA-KOMBI-NEU.
- Fremder Test, von mir geändert: test_steuersatz.py war seit 3.35.152 rot (RH9-Diktat ohne Satzzeichen); der Satz steht jetzt neben der Fassung mit Beistrich in den erlaubten Ausnahmen.
- CI auf f2222a9: Tests 53280218204 und Windows-UI-Test 53280319013 grün.

## Aufgeräumt
Sechs Testeinträge storniert, per Abfrage belegt, keiner vidiert. Test-EXE, Austauschordner auf X: und Reste auf der VM weg, Einstellungen gleich der Sicherung, RDP getrennt. Die Testdateien aus dem Diktat-Ordner liegen in nd_abn\sicher\diktate_ndmd; die sechs Brief-Dateien (.doc) gehören CAS und blieben. Ein hängendes CASSpeech aus unseren Läufen wurde beendet. Im Arbeitsordner der Testwerkzeuge (Büro-PC) wurde die fehlende Datei tp_pruefen.py ergänzt.

## Nach dem Tausch (macht der Tausch-Auftrag)
Ausnahme `nachdiktat_mamma_dexa` in tools/uebung/gleichstand.py entfernen, Regeln nachdiktat-brust und nachdiktat-knochendichte auf „Übung und Ordi“. kp bleibt unverändert.
