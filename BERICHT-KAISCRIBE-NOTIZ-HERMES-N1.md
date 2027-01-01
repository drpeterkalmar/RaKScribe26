# „Notiz an Hermes“ beim Diktieren (v3.35.145, kaiscribe-notiz-hermes-n1)

Ziel: Georg (rg) sagt beim Diktieren „Notiz an Hermes: …“; der Satz steht nie im Befund und liegt abends für die Auswertung bereit.
Besteller: Georg Riegler, 01.01.2027 19:39 „ja beides so bauen.“

## Was es tut (rg, Übung und Ordi gleich)
- Auslöser am Satzanfang: „Notiz an Hermes“, auch Hermi und verhörte Formen (Hermann …), mit oder ohne „Doppelpunkt“. Gilt auch in der Tippzeile.
- Die Notiz reicht bis zum Ende der Aufnahme. **Ende der Aufnahme = Pause oder Stopp.** Was nach der Pause diktiert wird, ist wieder Befund. „Notiz Ende“ schließt früher.
- Abgetrennt wird vor dem Einarbeiten: der Befund sieht die Notiz nie. Eine reine Notiz ändert weder Text noch Markierung oder Cursor; die Live-Vorschau zeigt sie auch nicht.
- Unter dem Befund: „Notiz gespeichert: …“ mit Knopf „doch in den Befund“.
- Nicht sicher (ähnlicher Name, mitten im Satz, nur „An Hermes“): Der Satz bleibt im Befund, mit Hinweis. Fehlt nach einem Satz der Punkt, gilt das als „mitten im Satz“.
- „Notiz: …“ bleibt die Notiz fürs Sekretariat.

## Ablage (liest kaiscribe-lernen-abend-n1)
Je Notiz eine JSON-Datei (UTF-8), sofort geschrieben, auch ohne EOL:
- Ordi: `X:\KaiScribe\Daten\notizen_hermes\<JJJJ-MM-TT>\<HHMMSS>_<kürzel>_<id>.json`
- Übung: `<Übungsordner>\notizen_hermes\<JJJJ-MM-TT>\<HHMMSS>_<kürzel>_<id>.json`
- Felder: `schema` (1), `id`, `zeit` (Ortszeit ISO), `kuerzel`, `ort` („ordi“/„uebung“), `rechner`, `version`, `fall` (Ordi: Auftragsnummer, Übung: Fall-Id),
  `falltag` (nur Übung), `untersuchung` (Liste), `notiz`, `befund` (KaiScribe-Text zu diesem Zeitpunkt), `zurueckgeholt` (null oder Zeit).
- Lesen: `notiz_hermes.lesen(ordner, "JJJJ-MM-TT")`. `zurueckgeholt` gesetzt = Georg wollte den Satz doch im Befund, keine Notiz.
- Die Dateien enthalten Befundtext: nie ins Repo, in Protokolle oder in den Chat.
- Netz weg: Ordi sichert zuerst lokal (`%APPDATA%\KaiScribe\notizen_hermes`) und reicht nach (nach jeder Notiz, beim nächsten Fall, sonst jede Minute).
  Die Übung puffert im Browser und reicht beim nächsten Fall nach. Ist der Übungsdienst beim Trennen selbst weg, bleibt der Satz im Befund und wird zusätzlich als Notiz nachgereicht.

## Grenzen
- Ordi: nur mit eingeschaltetem ganzem Diktat und den Regeln der Übung (Normalfall bei rg), nicht in der „Alten Ansicht“.
- Rückweg ohne neue EXE: `notiz_hermes` in `ordi_funktionen.json` auf „aus“.

## Prüfungen
- Neuer Test `test_notiz_hermes.py` (Erkennung, Befund gleich, Ablage, Dienst, Browser-Puffer): grün, läuft in der CI.
- Drei neue Soll-Fälle NH-* in der Dauerprüfung; Gegenprobe mit abgeschalteter Erkennung: alle drei rot.
- EXE-Ablauf `test_nur_befund_exe_ui.py` mit neuem Teil 16: alles grün. Alle betroffenen Offline-Tests grün.
- kp: 1710 Soll-Fälle samt Handänderung und Nachdiktat vorher/nachher gerechnet: zeichengleich.
- Handbuch ergänzt, weiterhin 2 Seiten.
