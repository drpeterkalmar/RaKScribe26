# Bericht kaiscribe-besprochenes-bauen-n3 (18.12.2026, Hetzner-Nachtspur)

## Was gemacht wurde
0. **Punkt 2 des Briefs (Freigabe Mammo)**: nichts zu tun – 3.35.54 war laut n2-Bericht grün (docs/freigabe/3.35.54.md).
1. **§9 Tagesliste Wortlaute auch aus der Ordi** – gebaut, auf main als **v3.35.55**, hinter Schalter
   `nur_befund_regeln.json → tagesliste_ordi.kuerzel` (rg an, kp aus).
   - EXE (`source_code/tagesliste_ordi.py`, Einhänger `RaKScribe._nb_tagesliste` beim Lauf-Protokoll des Nur-Befund-Diktats,
     im Hintergrund): jede Standardisierung beim „Unverändert zur Voruntersuchung“ (alt → Standard) maskiert in
     `X:\KaiScribe\Daten\tagesliste\<Tag>_<PC>.json` – gleiches Format wie die Übung (`teil_b`). Maske wie für die KI
     (Namen aus dem Auftrag, Nummern, Adressen, E-Mail, Datum → Platzhalter); was danach noch nach Personendaten aussieht
     (Ziffernfolge ≥ 5, Datum, „@“, bekannter Name), wird gar nicht geschrieben. Fall-Kennung `ordi/<kürzel>/<Prüfsumme>`
     statt Auftragsnummer. Im Log nur die Anzahl.
   - Abendliste (`tools/uebung/tagesliste_vorbefund.py --ordi … --still`): EINE Liste aus Übung + Ordi, gleicher Wortlaut =
     eine Zeile, Häufigkeit über beide („3×, davon Ordi 2“), Restprüfung vor der Ausgabe, leer = keine Ausgabe.
   - Rückweg EXE → Mac: **geprüft** – `tools/untersuchungen_liste/ruecklauf.py` ist der Weg Google-Sheet (Georgs Korrekturen)
     → Änderungsplan; er trägt keine Daten von den Befund-PCs und passt daher nicht. Genutzt wird stattdessen der schon
     vorhandene Weg der Lauf-/Nutzungsdateien: EXE schreibt auf X:, die Automaten-VM liest als rakauto
     (`vm_uebung.py tagesliste`, wie `kaiscribe_nutzung_lesen.py`). Am Befund-PC wird nichts Neues installiert.
   - Abend-Cron: Skript `tools/uebung/tagesliste_abend.sh` (Mac, no-agent, Zustellung RaK Sonstiges, Fehler `local`).
     Einrichten geht nur am Mac → Folgeauftrag (s. u.).
2. **Nebenbei gefundener Fehler behoben**: Vorbefund-Standardisierung machte aus „Z.n. Meniskusnaht.“
   „Zustand nach. Meniskusnaht.“ (Punkt mitten im Satz). Jetzt „Zustand nach Meniskusnaht.“ (gilt auch für „V.a.“).

## Belege (Hetzner)
- Neues Gate `tests/offline/test_tagesliste_ordi.py`: 30/30 grün (Schalter, Maske, Sammeln je Fall, Format Übung ≡ EXE,
  Abendliste, EXE-Einhänger, Bau-Liste, VM-Aufruf); in `.github/workflows/test.yml` eingetragen.
- Soll-Fall `NB-TAGESLISTE-ORDI`, Regeln `nur-befund-tagesliste-ordi` + `vorbefund-standard-zustand-nach`.
- CI-Offline-Liste 129/129 grün, Soll-Fälle EXE 169/169, Qualitäts-Gate 0 rot (98 Referenzfälle).
  `test_untersuchungen_ruecklauf` rot wie auf main (bekannte Ausnahme, Vorlagen-Vorschläge, nicht berührt).

## Offen (nur am Mac möglich) → Folgeauftrag `kaiscribe-besprochenes-bauen-n3-freigabe` (eingereiht)
- Freigabe 3.35.55 mit Browser-Soll-Fällen + VM-Gate (am Hetzner kein Browser), `vm_uebung.py einspielen/auffrischen`
  → Übung „Morgen“ 3.35.55, Abend-Cron einrichten, Stand in `~/.hermes/cache/scratch/kaiscribe_stand_*.md` (vom Hetzner
  aus nicht schreibbar). Brief: ~/cj/briefs/kaiscribe-besprochenes-bauen-n3-freigabe.md.
- TypeScript/ESLint nicht betroffen (keine Web-Änderung).
- Ordi: kein Tausch – erst nach Georgs Ok aus der Übung (gemeinsam mit Mammo 3.35.54, Karte #783).

## Abschluss
Die Wortlaut-Liste für den Abend kann jetzt auch die Fälle aus der Ordi enthalten.
Beim „Unverändert zur Voruntersuchung“ merkt sich KaiScribe am Befund-PC, welcher alte Wortlaut in den Standard geändert wurde – ohne Namen, Nummern oder Daten.
Abends kommt EINE Liste aus Übung und Ordi, gleiche Wortlaute in einer Zeile mit Häufigkeit. An Tagen ohne Änderung kommt keine Nachricht.
Dabei behoben: aus „Z.n. Meniskusnaht“ wurde fälschlich „Zustand nach. Meniskusnaht.“.
Alle Prüfungen ohne Browser sind grün (129 Prüfungen, 169 Soll-Fälle). Die Version heißt 3.35.55.
Browser-Prüfung, Übung „Morgen“ und die Abendnachricht richtet der nächste Auftrag am Mac ein.
In der Ordi gilt es erst nach Georgs Ok aus der Übung.
