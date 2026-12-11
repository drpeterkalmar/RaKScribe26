# kaiscribe-phlebo-vorlage-n1-einspielen – KaiScribe 3.35.10 (Phlebographie) abnehmen, auf X: tauschen, Übung nachziehen

Folge von `kaiscribe-phlebo-vorlage-n1` (Fr 11.12.2026, Georg: „Gibt es für die Phlebographie schon einen
Standardbefund?“, Übung Tag 09.12. RH46). Bericht: `BERICHT-KAISCRIBE-PHLEBO-VORLAGE-N1.md`. Startet erst NACH
`kaiscribe-vorbefund-datum-mammo-n1-einspielen` (3.35.9-Tausch), denn 3.35.10 enthält 3.35.9. Dessen Ergebnis wird
nicht überschrieben, nur darauf aufgebaut.

Stand: main = **3.35.10**. Release 3.35.10 von build-exe.yml (Run 48837181565 grün, SHA256 `506410fe1122e1ed3e59a056e363c7e237237747b9092b8074f239207bc89338`, 57.084.491 Bytes) ist bewusst **nicht** „Latest“ (Latest = 3.35.8). Zuerst Ergebnis „Windows UI-Test (EXE)“ Run 48837668432 prüfen (lief beim Abschluss noch); rot → erst beheben.
„Latest“ bleibt beim Stand vor diesem Job, damit die Vorgänger-Tausche und die Übung „Heute live“ ihre Version sehen.

## Was 3.35.10 an der EXE ändert
- `cas_vorlagen.phlebo_vorlage`: Jede CAS-Leistung „Phlebographie bds./re./li.“ führt zu einer eigenen Vorlage, auch
  wenn die Brücken-Zuordnung „?“ sagt oder alt „Beinphlebographie“ (phub/phul/phur). Die Vorlagen:
  `aszendierende_pressphlebographie_beider_beine` (Rechts:/Links:, Ergebnis je Seite nummeriert),
  `aszendierende_pressphlebographie` (rechts) und `aszendierende_pressphlebographie_links`. Obere Extremität und
  Leistungen ohne Seite bleiben wie bisher. Die Seite gibt die CAS-Leistung vor (abgleich).
- Kontrastmittel nach Georgs Standard: „50 ml Kontrastmittel … neuerliche Applikation von 50 ml“ (bei beiden Beinen „je
  Bein“), nie ein erfundenes Präparat. Eine diktierte Menge oder ein diktiertes Präparat ersetzt den Standard immer
  (`befund_regeln.phlebo_km`, nach der KI, Logzeile `[PHLEBO]`).
- `detect`: „Pressphlebographie links/beide Beine“ wählt die passende Vorlage (EXE = Web). Bypass: „Phlebographie
  unauffällig“ ist ein Normalbefund.
- `phlebo.py` (Satz-Bibliothek) ist enthalten, aber **AUS**. Sie wird erst nach Georgs „passt“ eingeschaltet, über einen
  eigenen Folgejob (Kanban, siehe Bericht).

## Ablauf (wie 3.35.9, Vorlage `docs/einspielen/uebung_cas_leistungen_n1/` bzw. die des 3.35.9-Einspielens)
1. Lage: Ist der Vorgänger fertig, und steht X: auf 3.35.9? Falls X: noch auf 3.35.8 oder älter steht, wird trotzdem
   direkt auf 3.35.10 getauscht (enthält alles). Das kommt in den Bericht.
2. Gast-Abnahme am Büro-PC, Testpatient **451898** (nie vidieren, Einträge sofort stornieren), `tools/buero/abend_abnahme.py`,
   Fälle **W0 W1 W2 S1 V1** (Regression) plus **P1** (CAS `phlebo2`, „Phlebographie unauffällig.“ → Titel „…beider Beine“,
   KM 50 ml je Bein ohne Präparat, Rechts:/Links:, Ergebnis je Seite) und **P2** (CAS `phlebor`, Befund mit „80 ml Iomeron
   und nach Öffnen … 20 ml“ → Titel rechtes Bein, KM laut Diktat, Magna im Ergebnis). Es braucht 0 Traceback, 0 vidiert,
   und X: bleibt unverändert. Büro-PC belegt oder Peter am PC → nicht stören, später erneut versuchen.
3. Tausch per `kaiscribe_x_tauschen.ps1 -Schritt exe` mit Tag 3.35.10 und SHA aus dem Release, Mo–Fr ab 20:15 oder am
   Wochenende, kein `-Trotzdem`. Live-SHA muss die getestete SHA sein. Erst danach
   `gh release edit 3.35.10 --latest` bzw. API `make_latest`.
4. Übung nachziehen (Mac-Werkbank `vm_uebung.py auffrischen --ohne-spiegel` aus frischer Arbeitskopie origin/main, nie
   `--konten`). Dann „Heute live“ = 3.35.10, Beleg `/api/status`. Georgs **RH46 (Tag 09.12.)** per Text-Diktat auf der
   VM nachstellen (VM-Probe ohne Modell wie Memory „Übung = EXE-Kette“): Leistung phlebo2 → Vorlage
   `aszendierende_pressphlebographie_beider_beine`, kein „nur Diktat“ mehr. Ausgegeben werden nur Titel, Vorlage und
   Hinweise, keine Patientendaten.

## Meldung
Abschluss (≤ 5 Zeilen) an Georg: KaiScribe 3.35.10 live seit …, Phlebographie hat jetzt den Standardbefund
(beide Beine bzw. Seite laut CAS, KM 50 + 50 ml, Diktiertes ersetzt), Übung „Heute live“ = 3.35.10, Satz-Bibliothek
wartet auf sein „passt“. Rote Tests werden nicht gemeldet, sondern behoben oder als Folgejob angelegt.
