# Bericht seite-leistung-fehlerquote-n3 (20.12.2026, nur Messung)

Frage (Peter, RaK Sonstiges, 20.12. 18:12): Die Kasse prüft die Seite in der CAS-Leistung nie. KaiScribe übernimmt die Seite aber
zuerst aus der Leistung. Wie oft ist die Seite der Leistung falsch?

Für diese Messung wurde nur gelesen: CAS nur mit SELECT über den KaiRIS-Lesezugang auf der Automaten-VM, kein Plaza, keine Bilder, nichts an KaiScribe, am
Regel-Register oder an der Ordi geändert. Gelaufen ist das am So 20.12. zwischen 19:00 und 20:00 Uhr, also außerhalb der Ordi-Zeit. Rohdaten liegen nur auf dem Hetzner unter
`~/cj/work/seite-leistung-fehlerquote-n3/` (siehe LIESMICH.md dort).

## Methode

- **Grundmenge:** alle Leistungen 2026 (01.01.–18.12.), deren Kürzel eine Seite trägt (`…r`, `…l`, `…2`, dazu `kniepat` = rechts, `bühü`, `uex2`,
  `patdef2`, `pa2`, `fdexa2`, `fdexv2` und Tarifziffern mit „beids.“ im Leistungstext). Mammographie ist nicht dabei. Eine Tarifziffer zählt nicht,
  wenn derselbe Besuch schon ein Buchstaben-Kürzel derselben Region mit derselben Seite hat. Ergebnis: 12.188 Leistungen in 10.307 Besuchen.
- **Seite im Befund** (letzte CDA-Version; bei mehreren Versionen auch die erste): Zuerst die Kopfzeile des Befundes (also die Titelzeile, die diktiert oder von KaiScribe gesetzt wurde), sonst
  die Ergebnis-Sätze, sonst die Beschreibungs-Sätze. Es zählen nur Sätze, die die Region der Leistung nennen. Das ist die Logik von
  `wahr()` aus der rh9-Analyse mit **einer Abweichung:** Der CDA-Abschnitt „Aktuelle Untersuchung“ fällt weg. Er ist der
  Leistungstext aus CAS und keine Aussage des Arztes. Mit ihm passt die Seite zwangsläufig zur Leistung; das alte `wahr()` ergibt hier 11.252 von 12.003
  Übereinstimmungen und sagt nichts aus.
- **Klassen:**

  | Klasse | Bedeutung |
  |---|---|
  | passt | Seite im Befund = Seite der Leistung |
  | echt-seitenverkehrt | Leistung rechts, Befund links (oder umgekehrt) |
  | echt-einseitig-leistung-bds-befund | Leistung einseitig, Titel im Befund „beidseits“ |
  | echt-bds-leistung-einseitige-kopfzeile | Leistung beidseits, Titel nennt nur eine Seite und der Text nicht die andere |
  | erlaubt-geschwister | Im selben Besuch gibt es eine zweite Leistung derselben Region mit der anderen Seite, oder eine Ganzbeinaufnahme |
  | erlaubt-becken | Hüfte/Oberschenkel einseitig zusammen mit Beckenübersicht; der Text nennt beide Hüften |
  | erlaubt-andere-modalitaet | z. B. Rö Schulter re + US Schulter li, Rö Hüfte + Hüfte bei Endoprothese |
  | erlaubt-bds-einseitiger-befund | beidseits-Leistung, der Text nennt nur bei einer Seite einen Befund |
  | erlaubt-text-nennt-gegenseite | Messwert oder Vergleich zur Gegenseite im Text, der Titel ist einseitig |
  | unklar-mehrteilig | mehrteiliger Befund mit mehreren seitigen Leistungen; die Zuordnung ist nicht eindeutig |
  | gemischt | Befund nennt beide Seiten |
  | ohne-seite / kein-text | nicht bewertbar |

  Je Klasse wurden 10 Stichproben gezogen und gelesen (`stichproben.jsonl`, intern mit Besuchs-Nr.). Danach wurden die Becken- und Ganzbein-Ausnahme und die Ausnahme
  „Gegenseite nur im Text“ nachgeschärft. Die gelesenen echten Fälle sind tatsächlich Widersprüche, z. B. Leistung „Sprunggelenk links + Fersenbein links“ und Befund „Sprunggelenk
  und Ferse rechts“, oder Leistung „Kniegelenk rechts“ und Befund „Kniegelenk links“.

## Ergebnis

| | Anzahl |
|---|---|
| Leistungen mit Seite (nach Dubletten) | 12.188 |
| davon mit Seite im Befund (bewertbar) | 11.863 |
| passt | 11.534 |
| **echte Widersprüche** | **84 = 0,71 %** (≈ 1 von 140); je Besuch 81 von 10.086 = 0,80 % |
| davon seitenverkehrt (re ↔ li) | 54 (0,46 %) |
| davon einseitig abgerechnet, beidseits befundet | 20 |
| davon beidseits abgerechnet, einseitig befundet | 10 |
| erlaubte Abweichungen (Geschwister, Becken, andere Modalität, beidseits mit einseitigem Befund, Gegenseite im Text) | 186 |
| unklar (mehrteilig/gemischt) | 59; im ungünstigsten Fall wären alle falsch, dann Obergrenze 143 = 1,2 % |

Nur vidierte/fertige Befunde ergeben dieselbe Quote (84/11.827 = 0,71 %). Kein einziger der Widersprüche wurde also beim Vidieren bemerkt.

**Je Kürzel** (ab 100 bewertbaren Fällen):

| Kürzel | Fehler | Quote |
|---|---|---|
| fersel | 7/105 | 6,7 % |
| ripur | 3/113 | 2,7 % |
| hür | 7/384 | 1,8 % |
| sprul | 4/222 | 1,8 % |
| fussr | 6/345 | 1,7 % |
| sprur | 3/245 | 1,2 % |

Bei `fersel` steht dreimal derselbe Fall-Typ: Leistung „Sprunggelenk links + Fersenbein links“, Befund „Sprunggelenk und Ferse
rechts“. Ohne Fehler sind unter anderem `uex2`, `hü2`, `bühü`, `fuss2`, `kniepat2`, `patdef2`, `ellbr`, `spru2`, `clavr/l`.
Leistungen mit links und mit rechts sind gleich anfällig (1,7 % bzw. 1,6 %), beidseits-Leistungen nur mit 0,3 %.

**Je Monat:** 0,2 % (08) bis 1,1 % (02, 07). Einen Trend gibt es nicht, auch nicht ab November.

**Je erfassender Person** (CAS `LEISTUNG.WER`, nur Kürzel):

| Kürzel | Fehler | Quote |
|---|---|---|
| ea | 29/5.682 | 0,5 % |
| mr | 25/3.592 | 0,7 % |
| mb | 17/1.691 | 1,0 % |
| to | 1/190 | 0,5 % |
| da | 2/161 | 1,2 % |
| ju | 5/183 | 2,7 % |
| kj | 2/132 | 1,5 % |

Die kleinen Gruppen (unter 100 Fälle) sind statistisch nicht belastbar.

**Je Gerät/Raum:** In CAS nicht lesbar. Die Accession ist rein numerisch, `EXTSOURCE` ist leer, die Warteliste hat keinen Raum. Über Plaza ginge es nur mit einem
C-FIND je Untersuchung; das wurde bewusst nicht gemacht (siehe offene Punkte).

### Titel gegen Text, Nachbefunde

- **Kopfzeile ≠ Diktattext** (einseitige Leistung, Kopfzeile und Ergebnis/Beschreibung nennen verschiedene Seiten): 2 von 6.694 prüfbaren Befunden
  (0,03 %), beide vor KaiScribe. Bei beidseits-Leistungen wird das nicht gezählt, weil der Befund dort zwei Teile mit je einem Titel hat (z. B. Phlebographie
  bds.).
- **Mehrere CDA-Versionen** (Nachbefund/Korrektur): 2.298 Leistungen. Bei 4 wurde die Seite zwischen erster und letzter Version geändert, alle 4 von der
  falschen auf die Leistungsseite (Phlebographie 2×, Handgelenk, Knie). In keinem Fall wurde eine passende Seite nachträglich falsch gemacht.

### KaiScribe (kp + rg ab 10.11.) gegen vorher

| Gruppe | Leistungen | Fehlerquote | Kopf ≠ Text | Kopf = Leistung, Text andere Seite |
|---|---|---|---|---|
| KaiScribe (kp/rg ab 10.11.) | 961 | 5/939 = 0,53 % | 0/541 | 0 |
| kp/rg vor 10.11. | 7.107 | 48/6.971 = 0,69 % | 2/3.902 | 1 |
| andere Ärzte ab 10.11. | 500 | 4/464 = 0,86 % | 0/238 | 0 |
| andere Ärzte vor 10.11. | 3.620 | 27/3.489 = 0,77 % | 0/2.013 | 0 |

- Die 5 KaiScribe-Fälle: In 4 davon steht die **diktierte** Seite im Titel, die Leistung hat die andere („Rechte Schulter“ bei `schultl`, 2× „Sprunggelenk
  und Ferse rechts“ bei `sprul`+`fersel`) bzw. die Leistung ist einseitig und das Diktat beidseits (`hür` mit „Hüftgelenke beidseits“). Im fünften ist die Leistung beidseits, das Diktat nennt eine Seite
  (`phlebo2`, „linkes Bein“). KaiScribe hat die diktierte Seite also nicht mit der Leistungsseite überschrieben.
- KaiScribe-Protokoll (21.11.–19.12.): **0×** „Seite laut CAS in die Überschrift“ (einseitig ergänzt) und **7×** „beidseits laut CAS“. Die
  Senf-Ablage (878 Einträge, 09.–18.12.) enthält keinen CAS-Seitenvermerk.
- Ergebnis: KaiScribe hat keine Widersprüche „Titel = Leistung, Text = andere Seite“ eingeschleppt, die beim Vidieren durchgerutscht wären.
- **Grenze der Messung:** Ist die Leistung falsch und nennt das Diktat keine Seite, folgt der ganze Befund der falschen Leistung. Dieser Fehler ist
  im Text unsichtbar und hier **nicht** gezählt. Die 0,71 % sind deshalb eine Untergrenze. Belegen ließe sich das nur mit den Bildern (Plaza-Laterality ist leer, das zeigt
  die rh9-Analyse) oder mit dem Roh-Diktat.

## Vorschlag harte Regel (zur Entscheidung, nicht umgesetzt)

1. **Diktat nennt eine Seite → das Diktat gewinnt** in Titel und Text. Weicht die Leistung ab: Prüfzeile **im Schreibraum/bei der Vidierung** „Seite
   Leistung ‹links› ≠ Diktat ‹rechts› – Leistung prüfen“. Beim Diktieren gibt es keine Prüfzeile (Georgs Vorgabe).
2. **Diktat nennt keine Seite → Leistungsseite**, aber nur, wenn sie eindeutig ist: genau eine seitige Leistung dieser Region im Besuch. Gibt es zwei
   Leistungen derselben Region mit verschiedenen Seiten oder ist die Leistung seitenlos, gibt es eine Prüfzeile im Schreibraum statt einer geratenen Seite.
3. **Beidseits-Leistung, Diktat nennt nur eine Seite im Titel:** heute erzwingt KaiScribe „beidseits“ (v3.15.4). Die Daten zeigen dazu 10 Fälle im Jahr, in denen der
   Titel tatsächlich einseitig war (Hand, Handgelenk, Schulter, Rippen, Vorfuß, Phlebo). Vorschlag: Titel wie diktiert, dazu eine Prüfzeile im Schreibraum
   „Leistung beidseits, Diktat einseitig“. Umgekehrt (Leistung einseitig, Diktat „beidseits“, 20×/Jahr) gilt dasselbe.
4. Keine Prüfzeile in den erlaubten Fällen: andere Modalität derselben Region (US re + Rö li), Beckenübersicht mit Hüfte, Ganzbein mit Knie/Hüfte,
   beidseits-Leistung mit Pathologie nur auf einer Seite.

Aufwand im Schreibraum: etwa 85–145 Prüfzeilen im Jahr bei rund 12.000 seitigen Leistungen, also rund eine je 100 Befunde.
Die Prüfung „Seite im Satz ≠ Seite der CAS-Leistung“ in `stt_risiko.py` ist bereits der passende Ort dafür.

## Offene Punkte

- Gerät/Raum: nur über Plaza-C-FIND (StationName) je Untersuchung. Das wäre ein eigener nächtlicher Lauf für etwa 12.000 Abfragen. Nicht gemacht, weil die Quote
  über alle Gruppen gleichmäßig niedrig ist.
- Die Regel braucht Georgs Entscheidung, ergänzt auf Karte #875 (Seite).

## Abschluss

Die Seite in der CAS-Leistung stimmt fast immer. 2026 gab es 12.188 Leistungen mit Seite.
- Bei 84 davon (0,7 %, etwa 1 von 140) widerspricht der vidierte Befund der Leistung. 54 davon sind echt seitenverkehrt (rechts statt links).
  Beim Vidieren wurde keiner davon bemerkt. Nachträglich korrigiert wurden nur 4.
- Am schlimmsten sind Fersenbein links (6,7 %), Rippen rechts (2,7 %) und Hüfte rechts (1,8 %). Monate und erfassende Personen
  liegen meist zwischen 0,5 und 1 %. Das Gerät oder der Raum ist in CAS nicht ablesbar.
- KaiScribe hat keine falschen Titel erzeugt. Seit 10.11. liegen kp und rg bei 0,5 % (vorher 0,7 %), Titel und Text widersprechen sich 0×.
  KaiScribe hat die Seite nie allein aus der Leistung in den Titel gesetzt.
- Nicht messbar ist der Fall, dass die Leistung falsch ist und das Diktat keine Seite nennt. Die 0,7 % sind deshalb eine Untergrenze.
- Vorschlag: Nennt das Diktat eine Seite, gewinnt das Diktat. Weicht die Leistung ab, gibt es eine Prüfzeile im Schreibraum. Die Leistungsseite gilt nur, wenn das Diktat nichts
  sagt und die Leistung eindeutig ist. Auch bei „beidseits“ gewinnt das Diktat. Das ergibt etwa eine Prüfzeile je 100 Befunde, beim Diktieren keine.
👉 Peter + Georg: Seiten-Regel entscheiden (steht auf Karte #875), bis 23.12.
