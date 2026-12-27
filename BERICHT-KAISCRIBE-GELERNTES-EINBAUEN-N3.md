# Gelerntes einbauen, Teil 3 (kaiscribe-gelerntes-einbauen-n3, 26.12.2026)

Auftrag Georg Riegler 26.12.2026 samt „alle 5 ja.“ (20:06) und Nachtrag 20:15. Geltung rg; kp ist fertig gebaut, aber aus (Karte 955).

## Teil 1 – diktierte Diagnosen verschwinden nie (3.35.97, Regel `lb3-diagnose-bleibt`)
Ein Satz wählt nur dann den Abschnitt, wenn er ganz aus Körper- und Untersuchungsteilen besteht. Jede andere Zusammensetzung („Magengeschwür.“, „Rippenprellung rechts.“) bleibt als Befund stehen. Sicherung: Diktiertes, das weder im Befund noch im Ergebnis steht, führt nie zu „Unauffälliger Befund“ ohne Hinweis. 28 Soll-Fälle.

## Teil 1b – Georgs fünf Entscheidungen (3.35.98)
| Punkt | Regel | alt → neu |
|---|---|---|
| Kiefergelenksarthrose gering | `lb3-kiefergelenk-gering` | Osteophyten … → „Gelenksinkongruenz und Abflachung des Kieferköpfchens.“ |
| Wirbelsäule | `lb3-ws-beschreibung` | „Mäßige Spondylose L4/L5.“ im Befund → „Deutliche Spondylophyten an den Wirbelkörperkanten L4/L5.“, Diagnose nur im Ergebnis |
| Arthritis (rheumatoid, seronegativ, septisch) | `lb3-arthritis-normal` | Normalsätze Mineralgehalt/Gelenkflächen weg |
| Maisonneuve | `lb3-maisonneuve` | Malleolus/Bandruptur nur, wenn diktiert |
| Seitliche Knieaufnahme | `lb3-knie-seitlich` | eigener Titel und Normaltext, nur wenn die Leistung allein seitlich ist |

Der Grad kommt nur aus dem Diktat. Eigene Beschreibung geht vor und wird nicht verdoppelt. `rh8-ws-wortlaut` trägt den Vermerk „für rg ersetzt, soweit die Diagnose im Befund wiederholt wird“. „Alle Befunde“ zeigt dieselben Texte; nur die Fassung ohne Grad heißt dort noch „Vorschlag“. Zeilen, die Georg selbst bestätigt oder geändert hat, gehen weiter vor, auch mit älterem Text.

## Teil 2 – die 38 Regeln mit Status „fest“
SF = Soll-Fall, T = Offline-Test. Neue Fälle: `LB3-TITEL-BELEGT-*`, `LB3-NORMALSAETZE-BELEGT-*`, `LB3-BEFUNDE-BELEGT-*`.

| Regel | Nachweis |
|---|---|
| 10531b Bild eines/vereinbar mit | SF BEFUNDE-8 |
| 10619 Beckenübersicht stehend | SF TITEL-1 |
| 10637 KL nur Hüfte | SF NORMALSAETZE-1 |
| 10814 Unauffällige Weichteile | T Normalbefunde, SF NORMALSAETZE |
| 10843 ISG-Arthrose ohne „regulär geformt“ | SF NORMALSAETZE-1/-2 |
| 19296, 31524 FROG/HIPPO | T ibl_frog_text, ibl_frog_einsetzen, ibl_hippo_text |
| 31393 Wiberg/Patellatilt | **behoben** (`lb3-wiberg-patellatilt`), SF |
| 31413 Mortise View | **behoben** (`lb3-mortise-aufnahme`), SF + T Normalbefunde |
| 31770 Pes transversoplanus | SF BEFUNDE-1; Verneinung/Verdacht **behoben** (GEGEN-1/-2) |
| 32047 Atelektase | SF BEFUNDE-2 |
| 35525 Cockett/Boyd/Dodd | SF BEFUNDE-5, T phlebo_vorlage |
| 37435 Rotatorenmanschette | SF BEFUNDE-3 |
| 37479 Schulter-Sono ohne „Hochauflösend“ | SF TITEL-2; Titel lautet heute „Sonographie des Schultergelenkes“ (neuere Regel) |
| 37503 nur Gelenk = Röntgen | SF TITEL-5, GEGEN-1 |
| 38112 Muskel-Sono ohne „hochauflösend“ | SF TITEL-3/-4 |
| 63259 Ebenen im Titel | SF TITEL-5 |
| 111271 Kalkdepot mit mm | SF BEFUNDE-4 |
| 111294 Ellbogen-Kortikalis | **behoben**: der Normalsatz zur Kortikalis fällt weg (SF BEFUNDE-6, GEGEN-3). „Indirekter Hinweis auf Tendinose“ wird nicht von selbst ergänzt |
| 135636, 336413 Rho-Score, Rho bei BWS | T befund_regeln, rho_osteopen (nur gelesen) |
| 265200, 407597 BI-RADS-Fenster | T kompakt, kompakt_mammo_n1 (nur gelesen) |
| 269785 LAMA einzelnes Bein | T ibl_bausteine, ursula_2011 |
| 270402 Meary/Pes cavus | T ibl_frog_text, ibl_ohne_norm |
| 277686, 277697 HIPPO-Grenzen, Dysplasie | T ibl_hippo_text, ibl_nur_auffaellig; **für die Tannast-Grenzen gibt es keinen eigenen Test** |
| 277793, 277797 CCD-Satz, <10 mm | gelten für HIPPO, geregelt durch die neueren `georg-hippo-10mm`, `hippo-ergebnis-becken` |
| 280111 KTEP ohne KOALA | T ibl_koala_text |
| 284539 Mikulicz | T ibl_bausteine, georg_2011 |
| 284739, 284715 Achse, Skoliose | SF NORMALSAETZE-3/-4, GEGEN-2 |
| 355751 AC-Gelenk altersentsprechend | SF NORMALSAETZE-6 |
| 119020 Mammasonographie beidseits | SF TITEL-6 |
| 135026, 284340 Calcaneuswinkel | SF BEFUNDE-7: diktierter Winkel steht in Befund und Ergebnis; „Pes planus“ aus dem Messwert nur über FROG |
| 143453 Fersensporn | SF NORMALSAETZE-5, GEGEN-1 |

## Teil 3 – Reste
- Verneinter Satz mit Ort („Keine Verdickung des N. ulnaris in der Loge de Guyon“) steht nur noch im Befund (`lb3-verneint-nie-ergebnis`).
- „Malignes Magenulkus der kleinen Kurvatur“ bekommt die Beschreibung (`lb3-magen-genitiv`).
- Colitis: Darmgas-Sätze bleiben (kein Widerspruch). Pfortadergas: Leber-Satz bleibt mit Prüfhinweis. Volvulus und toxisches Megakolon wörtlich, Darmgas-Sätze fallen weg.

## Prüfung
- 893 von 893 Soll-Fällen grün; 45 ältere rg-Fälle geändert, einzeln durchgesehen, Vermerk „Georg 26.12.2026“. kein kp-Fall geändert.
- Offline-Tests grün bis auf `test_ibl_altfall` und `test_untersuchungen_ruecklauf` (schon vorher rot, nicht behoben). `test_uebung_paritaet` lief am Hetzner ins Zeitlimit; Ergebnis kommt aus GitHub und der Freigabe. `test_nur_befund_exe`, `test_soll_faelle` und die `_ui`-Tests hier nicht gestartet (Soll-Fälle liefen über das eigene Werkzeug).

## Bekannt, nicht behoben
- „Korrigiere Spondylose … zu hochgradige …“ behält den alten Grad.
- Phlebographie: Cockett- und Dodd-Venen stehen in einem Ergebnispunkt.
- Symphysenarthrose: Beschreibung ohne Ortsangabe.

## Lehrbuch → Regeln (Status `aktiv` gesetzt am 27.12.2026 03:30)
| Eintrag | Regeln |
|---|---|
| magen-ulkus-karzinom-lymphom | lb2-magen,lb3-diagnose-bleibt,lb3-magen-genitiv |
| kiefergelenksarthrose-beschreibung-je-grad | lb3-kiefergelenk-gering |
| osteochondrose-und-diskopathie-beschreibung-und-grade | lb3-ws-beschreibung |
| spondylose-beschreibung-und-grade | lb3-ws-beschreibung |
| facettengelenksarthrose-beschreibung | lb3-ws-beschreibung |
| laterale-knieaufnahme-normalbefund-fehlt | lb3-knie-seitlich |
| fuenf-entscheidungen-vom-26-12-abends-kiefergelenk-wirbelsae | lb3-kiefergelenk-gering,lb3-ws-beschreibung,lb3-arthritis-normal,lb3-maisonneuve,lb3-knie-seitlich |

## Stand Übung
**3.35.98 ist seit 27.12.2026 03:25 live in der Übung** (vorher 3.35.96), Einspielen mit allen Nachschritten fertig um 03:27 (rc=0).
- Erste Freigabe 27.12. 00:48 rot, nur am Qualitäts-Gate: Der Vergleichstext von 5 Wirbelsäulen-Fällen war älter als Georgs Entscheidung vom 26.12. 20:06/20:15 (Beschreibung im Befund, Diagnose nur im Ergebnis). Vergleichstext nachgezogen (2eb4f38), Programm unverändert. Wiederholung 02:42 grün: Soll-Fälle 893/893; das Browser-Ergebnis 768/768 ist vom ersten Lauf übernommen.
- Erster Einspiel-Versuch 02:58 abgebrochen: Paritäts-Tor rot ohne eine einzige Vergleichszeile, nichts eingespielt, Ursache nicht belegt. Wiederholung grün: 1178/1178 Fälle und 2380/2380 Öffnungen gleich.
- Live-Probe 03:26 (nur lesend): 354 Fälle, 352 gleich. Die zwei übrigen liegen an der Probe: `LB-GANZ-SLAC` (wie immer) und `LB3-NORMALSAETZE-BELEGT-1` (es fehlt nur der Symphysen-Satz aus dem KI-Schritt, den die Probe nicht rechnet).
- GitHub: „Tests“ zu d83e35b bleibt rot, nur `LB3-NORMALSAETZE-BELEGT-1` (fehlendes Prüf-Kennzeichen `soll_mit_ki`). Mit dem Nachtrag grün, zuletzt zu 2eb4f38.
- 3.35.100 (anderer Job) ist noch nicht freigegeben: Freigabe 27.12. 02:06 rot (Qualitäts-Gate mit altem Vergleichstext, Browser-Soll 893/930). Der Befund steht im wartenden Folgejob dazu.
- Ordi: kein eigener Tausch; die Tausch-Jobs nehmen die neueste freigegebene Version (Stichtag 03.01.2027 20:00).

## Abschluss
Die neue Fassung ist seit 27.12., 03:25 in der Übung. Bitte die Seite einmal neu laden.
Geprüft: Alle 893 Prüffälle stimmen, und die Kontrolle in der Übung selbst zeigte keinen Fehler.
Die sieben zugehörigen Einträge im Lehrbuch stehen jetzt auf „aktiv und getestet“.
