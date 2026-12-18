# Bericht kaiscribe-diagnose-beschreibung-n4 – Georgs 5 Antworten + Stufe 5 „selbst üben“ weiter (18.12.2026)

## 1. Georgs Antworten zu den 5 Rückfragen (Georg 18.12.2026 „So wie du vorgeschlagen hast“, Karte #841)

Alle fünf im Regel-Register (Quelle „Georg 18.12.2026“), je Punkt ein Soll-Fall, Abschnitt C in
`docs/inventur/geuebt_gut_befunden_1712.md` als beantwortet markiert. Nur-Befund-Weg (rg an, kp unverändert).

| # | Entscheidung | Umsetzung | Soll-Fall / Gate |
|---|---|---|---|
| 1 | Fraktur + Dislokation = EIN Ergebnispunkt | „Distale Radiusfraktur mit geringer Dislokation des distalen Fragments nach dorsal.“; im Befund steht die Dislokation direkt hinter der Fraktur; Register-Vermerk „ohne Log abgeleitet – Georg bestätigen“ entfernt | NB-GEORG1812-FRAKTUR-DISLOKATION, Parität fraktur-dislokation-ein-punkt jetzt „da“ |
| 2 | Beinvenen-Duplex mit TVT: Normalsatz bleibt mit „Ansonsten“ | „TVT der Vena poplitea rechts. Ansonsten die V. femoralis, … ohne Hinweis auf Thrombose.“, Ergebnis = TVT; Phlebo-/Duplex-Satzbibliothek unverändert; „TVT“ zählt jetzt als Pathologie (Python + Web gleich) | Regel georg-tvt-ansonsten-1812, NB-GEORG1812-TVT-ANSONSTEN, Parität tvt-normalsatz-weg „da“ |
| 3 | „Bild wie bei …“ / „vereinbar mit …“ wie diktiert | Nur-Befund-Weg übernimmt beides wörtlich, kein Austausch | Regel georg-wie-diktiert-1812, zwei Soll-Fälle (beide Richtungen) |
| 4 | Gesperrter, unauffälliger Befund: „Unverändert“ reicht | Mammo-Vorbefund gesperrt (Vorschlag auffällig / Vara ≥ 76): diktiertes „Unverändert.“ steht als eigener Satz statt der roten Zeile – vorher wurde es verschluckt | Regel georg-gesperrt-unveraendert-1812, NB-GEORG1812-GESPERRT-UNVERAENDERT |
| 5 | Zweiter Spracherkennungs-Durchgang: NEIN | nicht gebaut, im Register unter „verworfen“ (stt-zweiter-durchgang) | – |

Offen-Liste der Fähigkeiten-Parität ist damit leer (41/41 „da“).
Hinweis zu 3: Der KI-Prompt des klassischen Wegs (gilt auch für kp) tauscht weiter „vereinbar mit“ → „Bild wie bei“.
kp-Weg nur mit Peters Wort – nicht geändert.

## 2. Stufe 5 „selbst üben“ – Kurzstand je Runde

Arbeitsdaten (anonymisiert, außerhalb des Repos) vom Server geholt nach `~/cj/work/kaiscribe-diagnose-beschreibung-n4/`.
Seit n3 prüft das Werkzeug auch Mammo-Fälle (main 3.35.6x): prüfbar jetzt 326 statt 258.

| Runde | fest grün / rot | Gutachter | Was geändert |
|---|---|---|---|
| r11 (n3, Ende) | 234 / 24 (258 prüfbar) | – | – |
| r12 (main 3.35.60 + Georg 1–4) | 280 / 46 (326 prüfbar, davon Mammo 19 rot) | – | Georgs Punkte; 4 Sono-Fälle schon auf main rot (Nervensono) |
| r13 (nur fest) | 282 / 44 | – | Nervensono: „Zweitens …“ nie im Text/Ergebnis, unbekannte Struktur im nummerierten Diktat bekommt ihr Ergebnis; Widerspruchstabelle: Skoliose ↔ Lordose/Kyphose + „Stellung regelrecht“, Finger-/Handwurzel-Arthrose ↔ „Gelenkspalten normal weit“, Erosion ↔ Kortikalis-Normalsatz, ACG-Arthrose ↔ AC-Normalsatz, Intima-Media-Hyperplasie/verbreiterter IMK ↔ IMT-/Carotis-Normalsatz. Keine neuen roten Fälle. |
| r14 (Gutachter, --alt r10, KI aus Cache) | 274 / 52 (inkl. KI verworfen 12) | 212 / 326 stimmig (65 %); auf den 258 Fällen von r10: 179 (r10: 178); rg 130/210, kp 82/116 | Hauptfehler rg: Format 55, Abschnitt 48, Widerspruch 34, fehlt 32 – größter Block Mammo (Zweitens wörtlich, „Unauffälliger Befund“ ohne Ergebnis) |
| r15 (nur fest) | 288 / 38 (Mammo 19 → 13) | – | Mammo: „Zweitens …“ nie im Text und immer ein Ergebnispunkt; diktiertes „Unauffälliger Befund.“ ist das Ergebnis (statt „Ergebnis nicht diktiert“). 6 Fälle neu grün, keine neuen roten. |
| r16 (nur fest) | 288 / 38 | – | Halsgefäß-Befund (Intima-Media, Carotis, ACI) ohne Kopfwort → Duplex der Halsgefäße statt Abdomen/Thorax (RH21, RH49); verbreiterter Intima-Media-Komplex ersetzt den Carotis-Normalsatz. Keine neuen roten. |

Tests: Regel-Gates (Register, Parität, Soll-Fälle 209/209, Qualitäts-Gate, Diagnose→Beschreibung, Satz-Bibliothek,
Befundregeln, Georg-2011, Gerüst, Markierung, Kompakt) grün. Offline-CI-Liste am Mac: 127/131 grün; rot nur
Tk-/Zeit-abhängige UI-Tests (test_maske_ablauf, test_live_anzeige_aus, test_sm_waechter_absturz – auf main am Mac genauso rot)
und test_deploy_guard (Modul yaml fehlt in Python 3.14, mit Python 3.11 grün). `test_nervensono.py` (nicht in der CI-Liste)
ist schon auf main rot (seit RH43 „Ergebnis je Untersuchung“) – Nervensono-Soll-Fälle NS-* sind grün.

Kosten: Gutachter r14 ≈ 2,8 $ (185 neue Urteile, Rest aus r10 übernommen), Beschreibungs-KI 0,17 $ (fast alles aus dem Cache).
Ziel 0 Regelverstöße / ≥ 98 % stimmig nicht erreicht; nach der Kostenbremse Rest als `kaiscribe-diagnose-beschreibung-n5` eingereiht
(startet nach dem Einspielen).

## Folgejobs
- `kaiscribe-diagnose-beschreibung-n4-einspielen` (Brief `FOLGEJOB-KAISCRIBE-DIAGNOSE-BESCHREIBUNG-N4-EINSPIELEN.md`, + Nachtrag
  Mammo/Halsgefäße): EINE neue Version mit allem auf main (inkl. kp-Kette), Gates, VM-Probe, Tausch im heutigen Fenster, Übung gleich.
- `kaiscribe-diagnose-beschreibung-n5`: weiter üben (Format, Abschnitt, Widerspruch, fehlt; offene Einzelfälle im Auftrag).

## Abschluss
Georgs 5 Antworten sind eingebaut und mit eigenen Prüffällen abgesichert:
1. Fraktur + Dislokation = ein Ergebnispunkt („… mit geringer Dislokation …“).
2. Beinvenen mit TVT: TVT-Satz zuerst, danach „Ansonsten die V. femoralis, …“ (bisheriger Wortlaut).
3. „Bild wie bei“ und „vereinbar mit“ bleiben wie diktiert (bei Peter (kp) unverändert).
4. Gesperrter Mammo-Befund: diktiertes „Unverändert.“ steht als eigener Satz (wurde vorher verschluckt).
5. Zweiter Spracherkennungs-Durchgang: nicht gebaut, als verworfen vermerkt.
Dazu beim Üben behoben: bei Mammo steht „Zweitens“ nicht mehr im Text, Halsgefäß-Befunde landen in der richtigen Untersuchung.
Übungsfälle: feste Fehler 46 → 38 von 326; KI-Gutachter 212 von 326 stimmig (65 %), Ziel 98 % noch offen.
Die neue Version geht heute Abend in die Ordi und die Übung (eigener Einspiel-Auftrag), das Weiterüben läuft als n5.
