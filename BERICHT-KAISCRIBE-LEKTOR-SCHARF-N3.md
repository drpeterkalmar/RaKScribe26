# Bericht kaiscribe-lektor-scharf-n3: Tausch erledigt, aber noch kein voller Ordi-Tag – Schalter bleibt aus

Stand Mi 02.12.2026 01:50 (Hetzner). Nur gelesen, nichts geschaltet, Büro-PC/VM nicht angefasst.

## Lage
- Tausch erledigt: KaiScribe 3.33.12 (enthält den Lektor) läuft seit Di 01.12. 17:43 auf X:
  (`BERICHT-KAISCRIBE-TAUSCH-531-JETZT.md`), `X:\KaiScribe\Daten\lektor.json` mit Schalter AUS angelegt.
- Seit dem Tausch gab es nur den Rest des Abends am 01.12., keinen vollen Ordi-Tag. Erster voller Tag mit
  3.33.12 ist Mi 02.12. → Bedingung (a) (cache_ohne=0, ≤ 2 ct je Aufruf) noch nicht belegbar, Konto-A-Rechnung (b)
  ohne echte 3.33.x-Zahlen nicht sinnvoll. Die Zählerabfrage auf der VM habe ich deshalb nicht ausgeführt
  (Abbruchbedingung des Auftrags greift vorher).
- Die #531-Fristregel (nach 02.12. nur noch nach dem Tausch-Job einreihen) entfällt: der Tausch ist passiert.

## Entscheidung: aus lassen
- `lektor.json` bleibt AUS, nichts geändert.
- Kanban #531: Notiz 02.12. 01:49 (Karte steht auf erledigt, keine neue Peter-Aufgabe).
- Neu eingereiht: `kaiscribe-lektor-scharf-n4`, not-before Mi 02.12. 17:30, Ressourcen ordi + automaten-vm, prio 3.
  Auftrag: `~/cj/work/kaiscribe-lektor-scharf-n3/n4-auftrag.txt` (Hetzner). Neu darin: Tausch erledigt,
  nur LAUF-Zeilen ≥ 3.32.0 ab 02.12. zählen, Konto-A-Summe jetzt ausrechnen.

## Abschluss
Der Lektor bleibt vorerst aus.
KaiScribe 3.33.12 mit Lektor läuft seit gestern 17:43 in der Ordi. Es gab aber noch keinen ganzen Ordi-Tag damit, also noch keine echten Kostenzahlen.
Heute (Mi 02.12.) ist der erste volle Tag. Ab 17:30 prüft ein neuer Lauf die Kosten und schaltet den Lektor für kp und rg ein, wenn sie passen.
Du musst nichts tun.
