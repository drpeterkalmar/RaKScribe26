# KaiScribe „Nur Befund“ Teil A (kaiscribe-grundgeruest-bau-a) – 12.12.2026

Bau-Go Georg 12.12. Gilt nur für Kürzel **rg** (Schalter je Arzt in `nur_befund_regeln.json` → `kuerzel_standard`; kp unverändert).
Befehle, Leiste und Kopplung stehen an EINER Stelle: `nur_befund_regeln.json`; Regeln im Regel-Register (`nur-befund-*`).

## Gebaut (Übung zuerst)
- §1 Nur-Befund-Ansicht: rechts nur der Befund, Diktatfenster ausgeblendet (über ⋯ für Diagnose einblendbar).
- §2 Live-Einarbeitung: jeder Satz wird sofort eingearbeitet (ohne KI-Modell, 0 $), diktierte Stellen markiert.
- §3 „Fertig“/EOL wird vorgemerkt, solange noch eingearbeitet wird, und läuft dann von selbst.
- §4 Sprachkorrektur: „Korrigiere … statt …“, „Ersetze … durch …“, „Streiche …“, „Rückgängig“.
- §5 Markierung fest: markierter Text wird überdiktiert (Markierung beim Aufnahmestart festgehalten).
- §6 Beschreibung ↔ Ergebnis gekoppelt (Grad/Seite ziehen mit; Widerspruch → rote Prüfzeile).
- §11 Kurzbefehl-Leiste links vom Befund: 7 Zeichen + ⋯, Tooltip je Zeichen, alles auch diktierbar.
- „Notiz: …“ → Hinweisleiste fürs Sekretariat, nie im Befund; liegt bei der Abgabe neben dem Befund.
- §7 Umschalter „→ Vidierliste / → Schreibraum“ + „zur Korrektur“/„direkt vidieren“; letzte Einstellung je Arzt zentral gemerkt.

## Prüfung
- Soll-Fälle je Regel (EXE-Kette): 27/27 grün (11 neue NB-Fälle).
- Browser-Probe der Übung: 26/26 grün (inkl. 11 Nur-Befund-Fälle: getippt wie diktiert, Markierung, Notiz, Ziel, EOL).
- Offline-Tests: alle wie auf main (keine neue Rotmeldung).
- Ergebnis mit ≥ 2 Punkten wird im Befundfeld nummeriert (wie bisher); Soll NB-MARKIERUNG entsprechend.
- Freigabe-Beleg mit VM-Gate (`tools/uebung/freigabe.py pruefen`): Folgejob `kaiscribe-grundgeruest-bau-a-freigabe`
  (heute vor 19:30, damit die Übung „Morgen“ den Stand bekommt).

## Noch nicht (bewusst)
- Ordi-EXE: erst nach Georgs Ok aus der Übung (Abnahme 451898, nie vidieren). Dazu gehört der Roboter-Weg für den
  CAS-Status je Befund (Schreibraum = bleibt „diktiert“) – Ist-Weg belegen, beide Wege an 451898 zeigen.
- „≡ Unverändert zur Voruntersuchung“ und „S Senf übernehmen“: Zeichen sichtbar, Wirkung folgt mit Teil B.

## Spickzettel für Georg (Kürzel rg)
| Zeichen | Was | Sprache |
|---|---|---|
| ✓ | Alles/Rest unauffällig | „Alles unauffällig“ / „Rest unauffällig“ |
| ≡ | Unverändert zur Voruntersuchung (folgt Teil B) | „Unverändert zur Voruntersuchung“ |
| ⊘ | Nicht durchgeführt | „<Region> nicht durchgeführt“ |
| S | Senf übernehmen (folgt Teil B) | „Senf übernehmen“ |
| ⇄ | Seite wechseln | „Seite wechseln“ / „Seite links“ / „Seite rechts“ |
| ↶ | Rückgängig | „Rückgängig“ |
| ⏎ | Fertig (EOL, wartet bis alles eingearbeitet ist) | „Fertig“ |

Weitere Sprachbefehle: „Korrigiere mäßige statt geringe“ · „Streiche den letzten Satz“ · „Streiche Erguss-Satz“ ·
„Ergebnis: …“ (Beschreibung zieht mit) · „Notiz: …“ (nur fürs Sekretariat) · „Zur Korrektur“ / „Direkt vidieren“.

## Abschluss
Nur Befund für rg ist gebaut und auf main: Befund rechts allein, Sätze werden sofort eingearbeitet, Korrektur per Sprache,
Markierung überdiktieren, Beschreibung und Ergebnis ziehen gemeinsam mit, Kurzbefehl-Leiste links (7 Zeichen),
„Notiz: …“ fürs Sekretariat und Umschalter Vidierliste/Schreibraum (bleibt je Arzt gemerkt).
Prüfung: 27 von 27 Soll-Fällen grün, Browser-Probe 26 von 26 grün.
Die große Freigabe-Prüfung läuft heute noch als eigener Schritt; danach steht es in der Übung unter „Morgen“ zum Ausprobieren.
In der Ordi ändert sich noch nichts – das kommt erst nach Georgs Ok aus der Übung.
👉 Georg: Nur Befund in der Übung (rg) ausprobieren und Ok geben, ab 13.12.
