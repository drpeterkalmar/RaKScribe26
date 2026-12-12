# BERICHT wortlaut-jahresauswertung-n1 – Wortlaut-Jahresliste für Georg (12.12.2026)

Go Georg 12.12.2026 „Liste starten“. Nur Auswertung + Sheet, **KaiScribe nicht umgebaut** (keine Änderung an
source_code/web_app/Vorlagen; neu sind nur Werkzeuge unter `tools/wortlaut/` + ein Offline-Test).

## Ergebnis
- **Sheet:** „KaiScribe Wortlaut-Liste 12/2025–12/2026 (Prüfliste Georg)“
  https://docs.google.com/spreadsheets/d/1dR4O_cGMOJHkn_o-xInH4fVa_YTbqxPiYofa8lX-fXE/edit
  Ablage Drive `Hermes/KaiScribe Wortlaut-Liste` (gehört Peter), Schreibrecht nur Georg (georg.riegler@gmx.net), ohne
  Benachrichtigungs-Mail. Bewusst NICHT unter `Röntgen am Kai/Projekte`: der Ordner ist auch für roentgen.am.kai@ freigegeben,
  der Auftrag sagt „Freigabe nur Georg + Peter“.
- Blätter: Erklärung · 21 Regionen (nach Anzahl Befunde, Hüfte/Becken zuerst) · Phlebo + Schluckakt · Mammo · DEXA · Wörter.
  Spalten wie bestellt (Nr · Region · Struktur · Befund · Grad/Seite · Vorschlag Beschreibung · Vorschlag Ergebnis ·
  Häufigkeit · 3 häufigste Original-Varianten (maskiert) · Georg ja/nein/ändern (Dropdown) · Kommentar), dazu
  „davon Vertreter (Kürzel)“ und „Hinweis (KI)“ (⚠ = Originale widersprüchlich/KI unsicher).
- **699 Wortlaut-Zeilen** (Gruppen in ≥ 5 Befunden) + 15 Phlebo-Zeilen (#769) + 24 Schluckakt-Zeilen (#767) übernommen
  (nicht neu erarbeitet; Notiz auf beiden Karten) + **261 Wörter** (seltene, gut klingende Fachbegriffe/Formulierungen).
- Kanban **#783** (Spalte peter, Grund arzt, für Georg, Frist 19.12.): Liste prüfen. Nichts wirkt automatisch; „ja“-Zeilen
  kommen erst in einem späteren Auftrag (nach Georgs „bauen“) in die Satz-Bibliothek.

## Zahlen
- Quelle: CAS, aktive Besuche 12.12.2025–11.12.2026 mit fertigem Brief (OBLETTER B oder OBGELESEN J), ohne Testpatient:
  **35.213 Befunde** (kp 13.146, rg 11.341, Vertreter 10.726: ben30, ben13r, ben17r, ben17k, ben13k, ben33 …),
  **358.911 Sätze**. Text aus dem ELGA-CDA (Abschnitte „Befund“ + „Zusammenfassung / Ergebnis“, neueste Version), bei
  192 Befunden ohne CDA aus dem RTF-Brief. 0 Lesefehler.
- Normal abgehakt (Satz = Normaltext aus templates.json/ordi_bausteine.json): 79.696 Sätze; dazu von der KI als
  „normal/Ausschluss“ erkannte Satzmuster – beide werden nicht vorgelegt.

| Blatt | Befunde | Sätze | davon Normal | KI-etikettierte Satzmuster | Zeilen (Gruppen ≥ 5 Befunde) |
|---|---:|---:|---:|---:|---:|
| Mammo | 8270 | 104277 | 20311 | 3348 | 60 |
| Hüfte/Becken | 3814 | 21239 | 1284 | 1221 | 71 |
| LWS | 3622 | 20715 | 1325 | 1382 | 47 |
| Knie | 3086 | 16094 | 1668 | 961 | 35 |
| Fuß | 2869 | 16045 | 1146 | 1130 | 42 |
| DEXA | 2780 | 38121 | 11551 | 142 | 38 |
| Abdomen | 2755 | 31249 | 12424 | 1101 | 53 |
| Thorax | 2438 | 14028 | 5192 | 552 | 37 |
| HWS | 2020 | 11979 | 973 | 855 | 47 |
| Hand | 1977 | 11172 | 1917 | 598 | 30 |
| Schulter | 1839 | 11152 | 1931 | 712 | 31 |
| Gefäß-Duplex | 1640 | 8651 | 3077 | 369 | 14 |
| BWS | 1511 | 6508 | 396 | 474 | 28 |
| Weichteil-Sono | 1234 | 6021 | 1300 | 297 | 16 |
| Schilddrüse/Hals | 925 | 4452 | 618 | 257 | 11 |
| Schädel/Gesicht | 815 | 5007 | 1261 | 282 | 17 |
| Wirbelsäule gesamt | 763 | 4679 | 295 | 413 | 34 |
| Nerven-Sono | 723 | 12859 | 5971 | 410 | 44 |
| Ganzbein | 666 | 2317 | 52 | 218 | 23 |
| Schluckakt | 528 | 4935 | 4068 | 0 | 24 (#767) |
| Ellbogen/Unterarm | 511 | 2658 | 666 | 161 | 6 |
| Sonstige | 261 | 1743 | 691 | 84 | 12 |
| Phlebo | 185 | 2837 | 1575 | 0 | 15 (#769) |
| Knochenalter | 55 | 173 | 4 | 13 | 3 |

(„Befunde“ je Blatt = Befunde mit mindestens einem Satz dieser Region; ein Befund mit 2 Regionen zählt in beiden.)

## Kosten / Laufzeit
- KI (Anthropic-Listenpreis, Konto A, nur maskierte Einzelsätze): **≈ 12,22 $** gesamt
  - Etiketten (Struktur/Befund/Art je Satzmuster, 14.983 Muster in ≥ 2 Befunden): Sonnet 5.5 medium, 281 Aufrufe, 8,84 $
  - Vorschläge (699 Gruppen): Sonnet 5.5 medium 1,82 $; 60 häufigste „schwierige“ Gruppen nachgeschärft mit Opus 5.5 medium 0,99 $
  - Wörter (900 Kandidaten → 261): Sonnet 5.5 medium ≈ 0,57 $
- Laufzeit gesamt ≈ 80 min (Sa 09:20–10:45); CAS-Auszug auf der VM 41 min (09:32–10:13, bis zu 3 Leseläufe parallel, niedrige
  Priorität, Wochenende), KI-Stufen ≈ 30 min.

## Ablauf / Datenschutz
1. VM (rakauto, geplante Aufgabe in der Sitzung, nur SELECT/READ ONLY/ROLLBACK): `tools/wortlaut/vm/wl_extrakt.py` liest je
   Monat die Befunde und **maskiert auf der VM** (Namen des Patienten/Zuweisers des Besuchs, Titel+Name, CAS-Namensliste ohne
   Wörterbuch-Treffer, Daten, Jahre, Nummern ≥ 5 Ziffern, SVNR, Telefon, Adresse/PLZ-Ort, Mail). Nur maskierte Zeilen +
   Kürzel + L-Codes + Hash-ID gingen auf den Hetzner. Rohtexte blieben auf der VM (gar nicht gespeichert).
2. Hetzner lokal (`zerlegen.py`): Abschnitte (Titel → Region per Stichwort), Ergebnis-Zeilen bei mehreren Regionen per
   Stichwort/Höhe zugeordnet, Sätze, Schablonen (Seite/Grad/Höhe/Strahl/Zahlen → Platzhalter), Normal-Abgleich.
3. KI (`auswertung.py`): Etiketten je Muster → Gruppen (Region|Struktur|Befund|verneint) → Vorschlag je Gruppe nach dem
   Regel-Register (Langform, K&L/KOALA-Grade, SI-Gelenksarthrose, Fersensporn, Enkapsulation, Tuberculum Gerdy, nie schärfer,
   Platzhalter). Vor jedem Aufruf Sperre gegen Reste (Ziffernfolgen ≥ 5, Datum, Titel/Anrede ohne Maske).
4. `blatt.py`: Sheet schreiben (wiederholbar; übernimmt Georgs Spalten je Zeile beim Neuschreiben, löscht nichts im Drive).

Daten (nur maskiert): VM `C:\RaK\einrichtung\wortlaut\aus\JJJJMM.jsonl`, Hetzner `~/cj/work/wortlaut-jahresauswertung-n1/daten/`
(schablonen/etiketten/gruppen/vorschlaege/woerter/kosten/sheet.json). Geplante VM-Aufgaben wieder gelöscht.
Neu rechnen: `python3 tools/wortlaut/auswertung.py lokal|etiketten|gruppen|vorschlag [--opus]|woerter`, dann
`~/.hermes/hermes-agent/venv/bin/python tools/wortlaut/blatt.py`.

## Offene Punkte / Grenzen
- Gruppen kommen aus KI-Etiketten: verwandte Bezeichnungen stehen teils getrennt (z. B. LWS „Spondylarthrose“ vs.
  „Facettengelenksarthrose“, „Osteochondrose“ vs. „Chondrose“/„Discopathie“). Gewollt sichtbar – Georg entscheidet den Standard;
  beim späteren Einbau zusammenführen.
- 276 Zeilen mit ⚠ (Originale uneinheitlich); Opus hat die 60 häufigsten nachgeschärft, der Rest ist Sonnet.
- Häufigkeit zählt nur Formulierungen aus ≥ 2 Befunden (Einzelformulierungen fehlen in der Zahl); Wörter-Zählung ist bei
  > 25 Befunden gedeckelt (dort nur „selten“ gesucht).
- Etwa die Hälfte der Befunde (v. a. ältere Röntgenbefunde) hat keinen Ergebnis-Teil → dort leitet der Vorschlag das Ergebnis
  aus der Beschreibung ab (Georg prüfen).
- Maskierung etwas übervorsichtig: vereinzelt „und“ (aus Praxisnamen des Zuweisers) oder ein großgeschriebenes Adjektiv am
  Satzanfang als ⟦Name⟧ ersetzt – kein Datenschutzproblem, nur kleine Lücken in Varianten.
- Mitteilung an Georg (RaK Sonstiges) nicht selbst geschickt (Meldungsruhe) – kommt über den Abschluss.

## Abschluss
Die Wortlaut-Liste für Georg ist fertig, alle Regionen auf einmal:
https://docs.google.com/spreadsheets/d/1dR4O_cGMOJHkn_o-xInH4fVa_YTbqxPiYofa8lX-fXE/edit (nur Georg + Peter).
Grundlage: 35.213 Befunde der letzten 12 Monate, 358.911 Sätze, ohne Patientendaten.
Darin 699 Vorschläge in 24 Blättern (häufigste Region zuerst), dazu Phlebo/Schluckakt aus den Einzel-Jobs und 261 seltene Wörter.
Beispiele: LWS „<Grad> Osteochondrose und Discopathie <Höhe>.“ (878 Befunde) ·
Fuß „Kleiner dorsaler Fersensporn.“ → Ergebnis „Dorsaler Fersensporn <Seite>.“ (588) ·
Hüfte „<Grad> SI-Gelenksarthrose <Seite>.“ (945).
Je Zeile ja/nein/ändern wählen; nichts wirkt automatisch. KI-Kosten ≈ 12 $.
👉 Georg: Liste durchsehen und ja/nein/ändern eintragen, bis 19.12.
