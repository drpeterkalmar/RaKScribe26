# Bericht untersuchungen-liste-aehnlich-n3 (12.12.2026)

Sheet: https://docs.google.com/spreadsheets/d/1_NywGoLkcGtgp0r5H8QRK_pRiYiByNFf0Z-e8X2K2AQ (Ordner Standardbefunde).

## Was gebaut ist
- Blatt „Untersuchungen“: direkt rechts neben „Normaltext (voll)“ zwei neue Spalten „Ähnliche Vorlage (Titel + Ähnlichkeit)“ und
  „Ähnlicher Normaltext (voll)“. Lesbarer Titel, interner Schlüssel klein in Klammern dahinter. Die ähnlichste Vorlage ganz, weitere als Titel-Liste.
- Abweichende Wörter in BEIDEN Texten rot + fett (Wortvergleich, Rich-Text über die Sheets-API; 115 Zellen). Gleicher Wortlaut → „IDENTISCH“ rot am Anfang.
- Blatt „Vorlagen“: neue Spalte „Gruppe (ähnlich)“; 7 Gruppen (15 ähnliche Vorlagen) stehen ganz oben direkt untereinander, abwechselnd
  gelb/blau hinterlegt; Unterschiede ebenfalls rot.
- Zeilen mit „⚠ doppelt/ähnlich“ per Bedingungsformat hellgelb (bleibt auch nach Sortieren/Filtern); Zeilenumbruch an, Spalten breit, Kopfzeile + erste Spalte fixiert.
- Status nennt jetzt „xx % ähnlich zu <Titel> (<Schlüssel>)“ bzw. „IDENTISCH“.
- ruecklauf.py: findet Spalten über die Kopfzeile (Verschiebung egal), nennt bei „ändern“ die ähnliche Vorlage im Plan; Test erweitert (14 Prüfungen grün), Trockenlauf am echten Sheet grün.

## Georgs Einträge
- Sicherung vorher: Kopie „Untersuchungen-Standardbefunde-Regeln-Sicherung-20261212-1837“ im selben Ordner (id 1HU0wrwpwoBGJF02RpJcD3VsUcfVZ0RJvEdd8dksv9YE); nichts gelöscht.
- Übernahme je Kürzel / Vorlagen-Schlüssel / Regel-ID. Vorher=nachher: 0 / 0 / 0 Einträge (Georg hatte bisher nichts eingetragen) – die Übernahme-Logik ist getestet.
  Beleg: ~/dev/RaKScribe26-work/untersuchungen_liste/georg_beleg.json, Rohdaten in …/sicherung/.

## Beispiel Sono Abdomen weiblich/männlich
Kürzel usabdf: „Sonografie Abdomen (weiblich)“ ↔ „Sonografie Abdomen (männlich)“ 96 % ähnlich (dritte: „Komplett“ 96 %); die Unterschiede stehen rot im Sheet.

## Abschluss
Im Sheet steht ab jetzt direkt neben dem Normaltext die ähnliche Vorlage mit vollem Text; die abweichenden Wörter sind rot. Ähnliche Vorlagen stehen im Blatt „Vorlagen“ als Gruppe untereinander.
Deine bisherigen Einträge: 0 übernommen (es gab noch keine); Sicherungskopie liegt im Ordner. KaiScribe selbst blieb unverändert.
