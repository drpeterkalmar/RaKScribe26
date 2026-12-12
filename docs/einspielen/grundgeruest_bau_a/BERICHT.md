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

## Freigabe (Folgejob kaiscribe-grundgeruest-bau-a-freigabe, 12.12. 14:58 + 15:14) – GRÜN
- `tools/uebung/freigabe.py pruefen` mit VM-Gate auf main f99ce0b (Teil A + Teil B): **FREIGEGEBEN 3.35.15**,
  Beleg `docs/freigabe/3.35.15.json` + `.md` (Code 46a40ecb6d90-2d87a3239bf5-33b620de50d0-db64c4c9e394).
- Soll-Fälle EXE-Kette 38/38, Browser gerendertes Befundfeld = Soll 35/35 (alle 19 NB-Fälle: 11 Teil A + 8 Teil B),
  Browser-Probe Übung grün (0 Fehler), VM-Gate grün (7 Tage, 618/618 Befunde und 1238/1238 Gerüste Übung ≡ EXE,
  Soll 38/38), alle 7 Georg-Fälle wörtlich = Soll.
- Erster Lauf rot nur wegen Arbeitskopie: `web_app/node_modules` war nicht verlinkt („Web-Bau rot“) → verlinkt, zweiter
  Lauf grün. Kein Code geändert.
- Inzwischen lag auf main ein älterer 3.35.15-Beleg (13:42, Stand a35b1d7 = vor Teil A/B, Code-Stand passt nicht mehr)
  und neue Soll-Fälle „Altbestand Teil 1“ (5d931b7, +10 Fälle). Beleg durch den neuen ersetzt und auf dem Stand inkl.
  5d931b7 nochmals geprüft (15:14): **FREIGEGEBEN**, Soll EXE 48/48, Browser 35+10 = 45/45, Probe grün, VM-Gate grün
  (Soll 48/48, 618/618, 1238/1238), Georg-Fälle 7/7. Dieser zweite Lauf ist der gültige Beleg.
- Damit bekommt das nächtliche Auffrischen (19:30) die Übung „Morgen“ mit Nur Befund für rg. Ordi-EXE unverändert
  (erst nach Georgs Ok).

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
Nur Befund für rg (Teil A und Teil B) hat die große Freigabe-Prüfung bestanden: Version 3.35.15 ist freigegeben.
Geprüft: 48 von 48 Soll-Fällen, 45 von 45 Fällen im Browser wörtlich richtig (davon 19 Nur-Befund-Fälle),
618 von 618 Befunden der letzten 7 Übungstage gleich wie in der Ordi.
Heute Abend um 19:30 kommt der Stand in die Übung unter „Morgen“ zum Ausprobieren.
In der Ordi ändert sich noch nichts – das kommt erst nach Georgs Ok aus der Übung.
👉 Georg: Nur Befund in der Übung (rg) ausprobieren und Ok geben, ab 13.12.
