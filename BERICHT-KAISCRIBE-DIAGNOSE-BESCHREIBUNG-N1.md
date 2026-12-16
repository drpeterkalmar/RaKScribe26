# Bericht kaiscribe-diagnose-beschreibung-n1 (Georg 16.12.2026)

## Stand
- Stufe 1 fertig, auf main: 3.35.35 – Diagnose diktiert → Beschreibung im Nur-Befund-Weg. Der KI-Schritt aus dem klassischen
  Weg (Okt/Nov, maskiert) ist zurück. Danach folgt eine feste Prüfung: nur betroffene Sätze geändert, Grad und Seite wie diktiert,
  Ergebnis unverändert. Sonst wird verworfen und ein Hinweis gezeigt. Dazu feste K&L-/Fuß-Regeln wie im klassischen Weg.
- Stufe 2 (Teil), auf main: 3.35.36 – Fähigkeiten-Parität klassischer Weg ↔ Nur Befund als Dauer-Gate. Alle 20 Fähigkeiten
  sind vorhanden (tests/regel_register/faehigkeiten_paritaet.json). Das Gate hängt in tools/uebung/freigabe.py.
  Neue Regel „diagnose-beschreibt“ im Regel-Register.
- Lokale Gates 3.35.35: EXE 105/105, Browser 94/94, Probe, Nur-Befund-Aufnahme grün. VM-Gate offen (docs/freigabe/3.35.35.md).
- Lauf wegen Kostenbremse (~11 $ statt 3.4 $) aufgeteilt. Der Rest läuft als Folgeaufträge:
  - kaiscribe-diagnose-beschreibung-n1-uebung: Freigabe 3.35.36 mit VM-Gate, Übung „Morgen“, 3 Vorher/Nachher an Georg (Ordi exklusiv).
  - kaiscribe-diagnose-beschreibung-n2: Stufe 2 Rest (Inventur „Geübt & gut befunden“ rg+kp, Qualitäts-Regressionsgate), Stufe 3
    (Regelprüfung Nur-Befund-Weg), Stufe 4 (Wortlaute ohne Kurzliste Georg).
  - kaiscribe-diagnose-beschreibung-n3: Stufe 5 (selbst üben an allen Fällen bis stimmig, Bericht mit 5 Vorher/Nachher).
- Ordi-Schutz: Nachtrag an kaiscribe-punkt-satzende-n1-einspielen – ins Ordi nur bis 3.35.34. 3.35.35+ erst nach Georgs Ok aus der Übung.
- Offen bei Hermes: Datei ~/.hermes/cache/scratch/kaiscribe_zustimmungen.md fehlt noch (für die Inventur in n2).

## Abschluss
Diagnose diktiert → Beschreibung geht im Nur-Befund-Weg wieder, wie im Oktober/November (Version 3.35.35).
Das kann nicht mehr verloren gehen: 20 Fähigkeiten des alten Wegs werden vor jeder neuen Version geprüft (3.35.36).
Lokal sind alle Tests grün (105/105 Fälle, 94/94 im Browser). Die Prüfung auf der Ordi-VM läuft noch.
Danach kommt die Version in die Übung „Morgen“, mit 3 Vorher/Nachher-Beispielen für Georg.
Die Ordi bekommt sie erst nach Georgs Ok aus der Übung.
Die Inventur aller geübten Regeln, die Wortlaute (ohne Kurzliste Georg) und das Selbst-Üben an allen Fällen laufen als nächste Aufträge.
