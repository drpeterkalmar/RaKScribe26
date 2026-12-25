# KaiScribe: Vorschlag einarbeiten (kaiscribe-vorschlag-einarbeiten-n1, 25.12.2026)

Version 3.35.88, auf main. **Noch nicht live** (weder Übung noch Ordi) – Einspielen im Folgeauftrag.

## Was gebaut ist
- „Vorschlag einarbeiten“ / „Vorschlag 2 einarbeiten“ (auch „Senf einarbeiten“, zusammengeschrieben, „Arbeite den Vorschlag ein“, „außer 2“). Knopf je
  Punkt „einarbeiten“, darüber „alle einarbeiten“, in der Leiste S✎ (auch EXE). „übernehmen“ bleibt 1:1.
- Wirkt wie ein Diktat derselben Diagnosen: Beschreibung im Befund, Diagnose im Ergebnis, passende Normalsätze fallen weg.
- Geht auch nach „übernehmen“, nichts wird doppelt. „Rückgängig“ stellt den Stand davor her.
- Seite, Höhe und Maße bleiben. Widerspricht das Diktat, gilt das Diktat. ⚠/Trauma/Tumor nur einzeln mit Nummer. Mammographie/DEXA bleiben 1:1.
- Normalsatz: bei Retro-/Antero-/Spondylolisthesis steht nicht mehr „… und Stellung zueinander regelrecht“ (Diktat, übernehmen, einarbeiten).

## Zwei Wege, eine Bedienung
- **Übung, rg:** rechnet über das ganze Diktat (Opus 5.6 low, seit 3.35.86). Knopf und Befehl sind dieselben.
- **Ordi und kp:** heutiger Weg (Satz-Bibliothek, dann Beschreibungs-Schritt), solange „ganzes Diktat“ dort aus ist; auch Rückfall der Übung.

## RH1 (23.12.) „Vorschlag einarbeiten“, live gerechnet
**Übung (ganzes Diktat):**
> Normale Lordose der Lendenwirbelsäule. Geringe Retrolisthesis L1/L2, L2/L3 und L3/L4. Die übrigen LWK sind nach Anzahl, Form, Größe und Stellung
> zueinander regelrecht. Mineralgehalt und Knochenstruktur sind unauffällig. Geringe Verschmälerung der Intervertebralräume mit subchondraler
> Sklerosierung der Abschlussplatten, betont L3/L4. Geringe ventrale Spondylophytenbildung, betont L3/L4. Ansonsten die kortikalen Randkonturen glatt und
> scharf abgrenzbar. Mäßige degenerative Veränderungen der kleinen Wirbelgelenke der unteren LWS, betont L4/L5 und L5/S1. Ansonsten die Abgänge der
> Bogenwurzeln, die Dorn- und Querfortsätze ordnungsgemäß konfiguriert. Normale Weite des Spinalkanals. Gefäßverkalkungen der Aorta abdominalis und der
> Iliacalgefäße. Ansonsten die paravertebralen Weichteile unauffällig.
>
> 1. Geringe degenerative Retrolisthesis L1 bis L4. 2. Geringe Osteochondrosis, betont L3/L4. 3. Geringe ventrale Spondylosis, betont L3/L4.
> 4. Mäßige Spondylarthrosen der unteren LWS, betont L4/L5 und L5/S1. 5. Gefäßverkalkungen der Aorta abdominalis und der Iliacalgefäße.

**Ordi (heutiger Weg):**
> Normale Lordose der Lendenwirbelsäule. Die LWK sind nach Anzahl, Form und Größe regelrecht. Mineralgehalt und Knochenstruktur sind unauffällig. Mäßige
> Spondylarthrosen der unteren LWS, betont L4/5 und L5/S1. Geringe Osteochondrose und Discopathie, betont L3/4. Geringe ventrale deformierende
> Spondylose, betont L3/4. Geringer dorsaler Versatz von L1/L2, von L2/L3 und von L3/L4. Gefäßverkalkungen der Aorta abdominalis und der Iliacalgefäße.
> Die paravertebralen Weichteile unauffällig.
>
> 1. Geringe Retrolisthesis L1/L2, L2/L3 und L3/L4. 2. Geringe Osteochondrose und ventrale Spondylose, betont L3/4. 3. Mäßige Spondylarthrosen der
> unteren LWS, betont L4/5 und L5/S1. 4. Gefäßverkalkungen der Aorta abdominalis und der Iliacalgefäße.

„Osteochondrose und Discopathie“ und „deformierende Spondylose“ sind Georgs bestätigte Wortlaute, wie beim Diktat.
Die KI formuliert nicht jedes Mal gleich: im zweiten Lauf dieselben fünf Punkte, Punkt 3 ohne „ventrale“, der Befund leicht anders gegliedert.

## Prüfungen
- 146 von 146 Python-Tests der CI-Liste grün (drei waren zuerst rot: zwei hier behoben, einer schon in main), Web-Tests und TypeScript-Prüfung ohne Fehler. 23 neue Soll-Fälle.
- Alle 379 Vorschläge der Übungstage: „übernehmen“ alt/neu nur in 2 Fällen anders (beide der Listhesis-Satz), kein Absturz, kein Fehler beim Rückgängig,
  „übernehmen, dann einarbeiten“ = „einarbeiten“. kp vollständig vor den letzten Änderungen gerechnet, danach eine Stichprobe von 48: gleich.
- Nie schärfer: 182 Vorschläge mit Vorlage (vor den letzten Änderungen), keine andere Seite, kein höherer Grad, keine neue Zahl.
- Nichts verloren: 990 Satzteile, es fehlen drei verneinte Halbsätze („kein Erguss“, „Keine Fraktur …“, „ohne Besonderheiten“).
- Diese Vergleiche betreffen den heutigen Weg. Über das ganze Diktat liefen live nur 3 Aufrufe mit RH1, alle ohne Prüfmeldung.

## Unterwegs behoben
- Sammelname („HWS …, Knie …, Füße …“) stand als Text im Befund und schob die Patella zur HWS → jeder Satz geht zur passenden Untersuchung.
- „Lateralisation der Patella, geringe Retropatellararthrose“: der erste Teil ging verloren → beide Diagnosen stehen einzeln.
- Windows-Bau: `ganzes_diktat` fehlte in der Modulliste (seit 3.35.86, zwei Tests rot) → ergänzt.

## Kosten
Je Einarbeiten in der Übung 4–5 Cent, beim ersten Aufruf nach einer Pause rund 10 Cent; im heutigen Weg rund 4,5 Cent, „übernehmen“ dort 0.
Dauer Übung 9, 11 und 21 s (nach 20 s bricht die App ab und zeigt den heutigen Weg), heutiger Weg 8 und 45 s. Bei 300 Einarbeitungen im Monat
(Annahme) 12–30 $. Test 0,28 $.

## kp
Eingeschaltet: wirkt nur, wenn kp den Befehl sagt oder tippt. Übernehmen bleibt bis auf den Listhesis-Satz gleich. Neu sichtbar sind die Knöpfe. Der
Kompakt-Vorschlag beim Öffnen ist mit einem Soll-Fall festgehalten, ein großer Alt/neu-Vergleich dafür lief nicht.

## Offen
- Browser-Prüfung der Knöpfe (am Hetzner nicht erlaubt), Übung, Ordi, Abnahme → als Nachtrag an `kaiscribe-ws-regionswort-ergebnis-n1-einspielen`
  gehängt (25.12. 22:57, ein gemeinsames Einspielen), Schritte in `FOLGEJOB-KAISCRIBE-VORSCHLAG-EINARBEITEN-N1-EINSPIELEN.md`.
- GitHub „Tests“ und Windows-EXE für 3.35.88 liefen bei Abschluss noch (gestartet 22:53); der Einspiel-Auftrag prüft sie zuerst. 3.35.86/87 waren dort rot.
- Beim „übernehmen“ steht ein Untersuchungsname über 60 Zeichen weiter im Befundtext (alt, 1:1-Weg nicht angefasst).

## Rückweg
`nur_befund_regeln.json → senf_einarbeiten.kuerzel` leeren oder vorige EXE/Übungsversion.
Arbeitsdateien: `~/cj/work/kaiscribe-vorschlag-einarbeiten-n1/` (Patientendaten, nur lokal).

## Abschluss
1. Neu gebaut: „Vorschlag einarbeiten“. Der Text wird mitgeändert, wie wenn du die Diagnosen selbst diktierst. „Übernehmen“ bleibt 1:1.
2. Du sagst „Vorschlag einarbeiten“ oder „Vorschlag 2 einarbeiten“, oder du tippst neben dem Vorschlag auf „einarbeiten“. Das geht auch nach dem Übernehmen. „Rückgängig“ holt den alten Text zurück.
3. RH1, Befund neu: „Geringe Retrolisthesis L1/L2, L2/L3 und L3/L4. Die übrigen LWK sind nach Anzahl, Form, Größe und Stellung zueinander regelrecht. … Geringe Verschmälerung der Intervertebralräume mit subchondraler Sklerosierung der Abschlussplatten, betont L3/L4. Geringe ventrale Spondylophytenbildung, betont L3/L4. … Mäßige degenerative Veränderungen der kleinen Wirbelgelenke der unteren LWS, betont L4/L5 und L5/S1. … Gefäßverkalkungen der Aorta abdominalis und der Iliacalgefäße.“
4. RH1, Ergebnis neu: „1. Geringe degenerative Retrolisthesis L1 bis L4. 2. Geringe Osteochondrosis, betont L3/L4. 3. Geringe ventrale Spondylosis, betont L3/L4. 4. Mäßige Spondylarthrosen der unteren LWS, betont L4/L5 und L5/S1. 5. Gefäßverkalkungen der Aorta abdominalis und der Iliacalgefäße.“
5. In der Ordi klingt die Beschreibung vorerst etwas anders, weil dort noch der bisherige Weg rechnet.
6. Es ist noch nicht in der Übung und nicht in der Ordi. Das Einspielen ist eingereiht, danach bekommst du Bescheid.
