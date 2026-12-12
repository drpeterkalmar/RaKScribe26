# Bericht untersuchungen-vorlagen-regeln-liste-n2 (12.12.2026)

Georg 12.12.: „Liste aller Untersuchungen, unsere Standardbefunde und Regeln dazu … was schon da ist, eventuell doppelt und was
noch gemacht gehört … falls was fehlt gleich direkt korrigieren.“ KaiScribe-Logik unverändert; nur Liste + Rücklauf-Werkzeug.

## Google-Sheet
https://docs.google.com/spreadsheets/d/1_NywGoLkcGtgp0r5H8QRK_pRiYiByNFf0Z-e8X2K2AQ
Liegt im Drive-Ordner **Standardbefunde** (Zugriff erbt: Peter, Georg [gmx], Ordi-Konto). Blätter: Erklärung · Untersuchungen ·
Vorlagen · Regeln. Georg-Spalten „ok / ändern / neu“ (Dropdown) + „Korrektur“ (Freitext, darf den Normaltext direkt umschreiben).

## Zahlen (Stand 12.12., Häufigkeit = CAS-Leistungen der letzten 365 Tage, casdb nur SELECT, nur Zähler)
| | |
|---|---|
| Zeilen im Blatt Untersuchungen | 801 (CAS-Katalog (588 eindeutige Kürzel) + 213 Codes, die in CAS vorkommen, aber nicht im Katalog stehen) |
| davon Abrechnung/Tarifnummer (keine Vorlage nötig) | 221 |
| ⚠ ohne Vorlage | 194 (zusammen 16 597 Leistungen in 12 Monaten) |
| ⚠ doppelt/ähnlich (Vorlage ≥ 0,9 ähnlich) | 62 Leistungen · 15 Vorlagen (z. B. Sono Abdomen komplett/weiblich/männlich 0,96–0,99, Sono Nerv allgemein/Nerven 0,99, Sprunggelenk/Mortise 0,98) |
| ⚠ widersprüchlich (Region Leistung ≠ Region Vorlage) | 2 (`video` → Schluckakt, `cosa` → CT Wirbelsäule) |
| ⚠ ohne Soll-Fall | 316 Leistungen |
| Vorlagen gesamt / ohne Leistung (verwaist) | 146 / 72 |
| Regeln im Register / ohne Soll-Fall | 175 / 152 (Altbestand vor 10.12., wird nachgerüstet; 1 Regel „ersetzt“) |

Drei Beispielzeilen:
1. `mamson` „Mammographie BKFP bds. inkl. Sonogr.“ – 4 216 ×, nicht im Katalog, keine Vorlage. Vorschlag Hermes: vorhandene Vorlage
   „Mammasonographie beidseits“ prüfen (Quelle templates.json).
2. `usabdf` „Sono Abdomen F.“ – 845 ×, Vorlage `sonografie_abdomen_weiblich` – ⚠ ähnlich zu komplett/männlich (0,96/0,97), ohne Soll-Fall.
3. `video` „Video Ösoph. Halsorgane Larynx“ – 419 ×, Vorlage Schluckakt, ⚠ widersprüchlich (Halsweichteile ≠ Schluck) – Georg soll
   entscheiden.

Zusatzfund: 2 Vorlagen haben kein Normal-Ergebnis (`ultraschall_gezielte_blockade`, `knochendichtemessung_dexa`).
Die „Vorschläge Hermes“ stammen nur aus vorhandenen Vorlagen/Ordi-Bausteinen (Region-Treffer, Quelle genannt); wo nichts passt,
steht „Georgs Text nötig“ – nichts erfunden. Die Region-Zuordnung der Regeln ist ein Stichwort-Treffer (Näherung), keine feste Verknüpfung.

## Rücklauf (gebaut, nicht eingespielt)
`tools/untersuchungen_liste/ruecklauf.py --sheet <id> [--kopie]` liest Georgs Einträge und erzeugt einen Änderungsplan
(`plan.json/.md` in `~/dev/RaKScribe26-work/untersuchungen_liste/`): ändern → Normaltext/Titel/Ergebnis der Vorlage; neu → neue Vorlage
+ Zeile für `kuerzel_vorlage.tsv` (ris-mods, privat); Regel-Wünsche → Regel-Auftrag; je Änderung ein Soll-Fall-Gerüst. Mit `--kopie`
wird der Plan nur auf eine Kopie von templates.json angewandt und geprüft. Echtes Einspielen: Übung zuerst, dann
`tools/uebung/freigabe.py pruefen`, erst auf Georgs Wort. Trockentest an 2 Beispielzeilen + 1 Regel: `tests/offline/test_untersuchungen_ruecklauf.py`
grün; Lauf gegen das echte (noch unausgefüllte) Sheet: leerer Plan, Prüfung grün.

Weitere Dateien: `tools/untersuchungen_liste/bauen.py` (baut/aktualisiert das Sheet; liest den privaten Katalog aus ris-mods zur
Laufzeit, kopiert nichts ins öffentliche Repo), `tools/vm/leistungen_haeufigkeit.py` (VM, nur SELECT, Hex-Ausgabe wegen Umlauten).
Keine Patientendaten, CAS nur gelesen, kein Plaza/Bilder/Header/Klicks an Befund-PCs.

## Abschluss
Die Liste ist fertig: Google-Sheet im Ordner „Standardbefunde“ (Georg, Peter und Ordi-Konto haben Zugriff).
801 Leistungen, nach Häufigkeit sortiert; 194 haben keine Vorlage (v. a. Mamma-Abrechnungscodes und Sono-Kürzel), 62 hängen an
doppelten/sehr ähnlichen Vorlagen (z. B. Sono Abdomen), 2 widersprechen sich (Video-Schluckakt, CT Os sacrum), 72 Vorlagen werden
von keiner Leistung genutzt. 152 von 175 Regeln haben noch keinen Soll-Fall (Altbestand).
Georg wählt je Zeile ok/ändern/neu und schreibt die Korrektur hinein; daraus erzeugt das Rücklauf-Werkzeug einen Änderungsplan.
Eingespielt wird erst nach Übung und Freigabe-Prüfung, auf Georgs Wort. An KaiScribe selbst wurde nichts verändert.
