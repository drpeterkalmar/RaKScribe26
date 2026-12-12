# Satz-Bibliothek in die Übung (wortlaut-auto-uebernahme-n1-freigabe) – 12.12.2026

Folgeauftrag zu wortlaut-auto-uebernahme-n1 (Go Georg 12.12.2026 „ja mach mal so“). Freigabe-Regel Georg 12.12.: Soll-Fälle
grün, Browser-Probe Übung grün, Paritäts-Gate EXE ≡ Übung – erst Übung, Ordi nach Georgs Ok.

## 1. Version + Freigabe-Beleg
- **3.35.16** unter der Versions-Sperre beim Zusammenführen gesetzt (main 34e1fd2; enthält 3.35.15 + Teil C Schreibraum/Mitlauf
  + Satz-Bibliothek).
- `tools/uebung/freigabe.py pruefen` mit VM-Gate → `docs/freigabe/3.35.16.md/.json` **FREIGEGEBEN** (19:59, main 633a80f):
  Soll-Fälle EXE-Kette 56/56 · Browser (gerendertes Befundfeld = Soll) 53/53 · Browser-Probe grün · VM-Gate grün
  (7 Tage, 618/618 Fälle nach Diktat gleich, 1238/1238 beim Öffnen gleich, Soll auf der VM 56/56; 69 Lücken nur Hinweis,
  dieselben wie bei 3.35.15). `freigabe.py ok 3.35.16 --commit origin/main` rc 0.
- Paket-Prüfung: `satz_bibliothek.json` ist im Übungs-Paket (`vm_uebung.ks_dateien` nimmt alle Wurzel-*.json → `prog\ks\`
  und `versionen\3.35.16\_ks\`, beide auf der VM nachgesehen) und im EXE-Bündel (`build-exe.yml`:
  `--add-data "../satz_bibliothek.json;."` + `--hidden-import=satz_bibliothek`).

## 2. Übung
- `vm_uebung.py einspielen` (der Übungsdienst hatte noch den Stand vor Teil C/Satz-Bibliothek – „Satz N falsch“ und die
  Schalter-Datei brauchen den neuen Dienst): Gate vor dem Einspielen grün (618/618), Dienst neu, Version 3.35.16 gebaut und
  hochgeladen. Danach `vm_uebung.py auffrischen` rc 0: **Heute live = 3.35.15** (wie Ordi), **Morgen = 3.35.16** (freigegeben),
  älter 3.35.14/13/11/10/9; kein neuer Tag fällig (jüngster 09.12.), Gerüste für 3.35.16 neu gerechnet (0 Fehler),
  Gate danach GRÜN.
- **Stichprobe (rg, Nur Befund)**: Vorbefund Beckenübersicht „ISG-Arthrose re. Unauffällige Weichteile.“ + Diktat
  „Unverändert zur Voruntersuchung.“ → EXE-Kette UND Übung im Browser (Übungsdienst + Web-App, gerendert) gleich:
  ```
  ## Beckenübersicht stehend

  ## Befund
  SI-Gelenksarthrose rechts. Unauffällige Weichteile.

  ## Ergebnis
  1. Unveränderter Befund im Vergleich zur Voruntersuchung vom 01.03.2024.
  2. SI-Gelenksarthrose rechts.
  ```
  (Browser-Lauf: Sperre „keine Anfrage an fremde Ziele“ grün, 0 Fehler.)
- **Schalter-Datei** `C:\RaK\kaiscribe_uebung\satz_bibliothek_aus.json` fehlte (entsteht sonst erst beim ersten „Satz N falsch“)
  → leer angelegt (`{"aus": {}}`), rakauto darf ändern; der Dienst schreibt dort bei „Satz N falsch“. Ausgeschaltet: keiner.

## 3. Ordi
Kein Tausch auf X: (Nur Befund läuft in der Ordi noch nicht). EXE-Tausch erst nach Georgs Ok aus der Übung (Kanban #783).

## Kosten
Keine KI-Aufrufe (kein Gemini, kein Claude im Test). Job selbst: Claude Opus 5.5 (Coding-Queue) – Verbrauch rechnet die Queue.

## Abschluss
Die Satz-Bibliothek ist jetzt in der Übung: Version „Morgen“ = KaiScribe 3.35.16, „Heute live“ bleibt 3.35.15 wie in der Ordi.
Vorher alles geprüft und freigegeben: Soll-Fälle 56 von 56, Übung im Browser 53 von 53, Ordi und Übung bei 618 echten Fällen gleich.
Stichprobe: Vorbefund „ISG-Arthrose re.“ + „Unverändert zur Voruntersuchung“ → „SI-Gelenksarthrose rechts.“ in Befund und Ergebnis.
Ein falscher Satz lässt sich in der Übung mit „Satz N falsch“ ausschalten (bleibt gespeichert, nichts wird gelöscht).
In der Ordi ändert sich nichts, bis Georg Ok gibt.
👉 Georg: in der Übung ☰ Version „Morgen“ ausprobieren und Blatt „Kurzliste Georg“ durchsehen, dann Ok für die Ordi, bis 19.12.
