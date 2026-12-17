# Bericht kaiscribe-paritaet-rh102-n1 – Übung-Gate ROT (Kanban #834), 17.12.2026

## Ursache
- Seit 17.12. 05:51 war der Cron dca0d148f07b ROT mit `oeffnen_abweichend=1`. Grund: Der Tag **20261214** kam am 17.12. um 05:37
  **neu** in die Übung (9. Tag; am 16.12. abends waren es 8 Tage). Die Übung selbst war seit 15.12. unverändert.
- RH102/rg (Hüfte, IB Lab HIPPO): Die EXE öffnet mit dem Ergebnis „Coxa vara links.“, in der Übung blieb das Ergebnis leer.
  Der **Vara-Filter der Übung** (soll die Mammo-KI „Vara“ ausblenden) löschte jede Zeile mit dem Wort „vara“, also auch den
  Fachbegriff „Coxa vara“. Das ist ein echter Rechenunterschied Übung ≠ Ordi und kein Artefakt des Gates.
- Der Fix lag schon auf main (aa6cdbf, 17.12. 19:09, n2-übung), war aber noch nicht auf der VM: Die Übungsdateien in `prog` stammen
  vom 15.12.

## Fix
- **VM (nur Übung, Ordi-Programm unberührt, kein EXE-Tausch):** In `prog\geruest.py`, `prog\spiegel.py` und
  `prog\uebung_dienst.py` die Vara-Zeile wortgleich auf den Stand von main gesetzt
  (`(?<!coxa )(?<!coxa-)(?<!tibia )(?<!tibia-)\bvara\b`). Vorher gesichert unter `C:\RaK\tmp\par834\vorher\`.
  Danach Gerüst 20261214 (alle Fassungen) neu gerechnet und den Übungsdienst neu gestartet. Mit dem nächsten
  `vm_uebung.py einspielen` kommen die Dateien ohnehin in dieser Form.
- **Cron-Ausgabe (Repo):** Die Cron-Ausgabe behält nur das Ende (am Server die letzten 40 Zeilen). Davor standen rund 90
  Lücken-Hinweise, und jeder Block wurde nach 40 Zeilen abgeschnitten. Deshalb fehlte die Zeile mit RH102.
  - `paritaet.py`: Abweichung, fehlt und Fehler stehen je Block zuerst und ungekürzt, die Lücken danach (≤ 40). Am Ende kommt
    ein `PARITAET GRUND n …`-Block mit allem, was ROT macht, direkt vor `PARITAET GESAMT`. `--zeige`-Wortunterschiede stehen
    als eigene Zeilen; vorher zählten sie als Abweichung mit.
  - `vm_uebung.paritaet_zeilen` (Mac): stellt die Lücken-Hinweise nach vorn und baut den GRUND-Block auch für das ältere,
    eingespielte Gate. Das wirkt sofort, sobald der Mac-Hauptordner main hat.
  - Test `tests/offline/test_uebung_paritaet_ausgabe.py` (CI); `test_uebung_paritaet.py` bleibt grün.

## Gate-Beleg (von Hand, echter Cron-Weg `werkbank.py lauf kaiscribe_uebung_auffrischen.sh`, 17.12. ~22:40)
`PARITAET GESAMT {"tage": 9, "faelle": 810, "gleich": 810, "abweichend": 0, "luecken": 97, "oeffnen_faelle": 1626,
"oeffnen_gleich": 1626, "oeffnen_abweichend": 0} GRUEN` · Gerüst 3/3 · Soll 56/56 · `UEBUNG_VM PARITAET GRUEN`.

## Nebenbefund (kein Handlungsbedarf für den Cron)
- Prüfläufe über eine Interactive-Aufgabe von rakauto (vom Hetzner aus; `alskonto` geht dort nicht, weil der
  Vaultwarden-Eintrag fehlt) lesen X: manchmal still leer. `sm_einfuegen.ibl_bausteine_lesen` fängt den OSError ab und
  liefert dann „kein IB Lab“. Ein solcher Nachrechen-Lauf (Gerüst 20261203, 21:32) erzeugte 4 Schein-Abweichungen.
  Die Datei habe ich beiseitegelegt (`C:\RaK\tmp\par834\prog_20261203_flake.json`), der Cron-Weg hat sie sauber neu gerechnet.
  Belege und Skripte liegen unter `~/cj/work/kaiscribe-paritaet-rh102-n1/` (Hetzner).

## Abschluss
- Ursache: Der Tag 14.12. kam am 17.12. früh neu in die Übung. Bei RH102 strich der Vara-Filter der Übung das Ergebnis
  „Coxa vara links.“, die Ordi zeigt es.
- Fix: Die Korrektur von main (Filter nur noch für die Mammo-KI „Vara“) läuft jetzt auch auf der Übungs-VM, und das Gerüst ist
  neu gerechnet. Die Cron-Ausgabe zeigt die Ursache künftig ungekürzt direkt vor der Schlusszeile.
- Gate von Hand: GRÜN, Öffnen 1626/1626 gleich, Diktat 810/810, Soll-Fälle 56/56. Karte #834 ist geschlossen.
