# Bericht kaiscribe-besprochenes-bauen-n3-freigabe (18.12.2026, Mac, 02:00–03:50)

Hinweis: Der Brief `~/cj/briefs/kaiscribe-besprochenes-bauen-n3-freigabe.md` lag am Mac nicht vor (am Hetzner geschrieben,
nicht gespiegelt). Auftrag aus dem Abschnitt „Offen“ von BERICHT-KAISCRIBE-BESPROCHENES-BAUEN-N3.md übernommen.

## Was gemacht wurde
1. **Freigabe 3.35.55** (`tools/uebung/freigabe.py pruefen`, mit Browser + VM): FREIGEGEBEN, Beleg `docs/freigabe/3.35.55.{md,json}`.
   Zweimal gelaufen: zuerst auf c2525a1, nach der Korrektur (Punkt 3) erneut auf 8ceddd0 (der Fingerabdruck `tools/uebung`
   hatte sich geändert). Beide grün; gültig ist der zweite Beleg (Code 49012cb21d15-25cdf8cbecdb-…).
2. **Übung**: `vm_uebung.py einspielen` (Kern 1.3.0, jetzt mit `tagesliste_vorbefund.py` im Programmpaket; Gate vor dem Einspielen
   grün, 810/810, Öffnen 1626/1626) → **live 3.35.34, „Morgen“ 3.35.55** (vorher 3.35.54).
3. **Fehler gefunden und behoben**: `vm_uebung.py tagesliste` schrieb an Tagen ohne Einträge zwei Hilfszeilen
   („hochladen lauf.ps1 …“, „ALSKONTO_RC=0 …“) auf stdout → der Cron hätte Georg jeden Abend eine leere Nachricht geschickt.
   Jetzt gehen die Hilfszeilen auf stderr; neues Gate F7 in `tests/offline/test_tagesliste_ordi.py` (31/31 grün).
   Echter Lauf am Mac gegen die VM für heute, 17., 16., 15.12.: rc 0, stdout leer (in der Übung noch keine Einträge).
4. **Abend-Cron** (Server, wie die anderen KaiScribe-Werkbank-Crons):
   - Mac: `~/.hermes/scripts/kaiscribe_tagesliste_abend.sh` → Link auf `tools/uebung/tagesliste_abend.sh` (Hauptordner),
     Freigabe in `~/.hermes/fleet/werkbank/lauf_erlaubt.txt`.
   - Server: Stummel `werkbank/mac__kaiscribe_tagesliste_abend.sh`, Cron **`66bfbf3749ad`** „KaiScribe Tagesliste Wortlaute →
     Georg (Übung + Ordi)“, Mo–Sa 20:30, no-agent, Zustellung `telegram:-5447406641` (RaK Sonstiges), Fehler `local`.
     Erster Lauf 18.12. 20:30. Die Meldungsruhe-Filter des Servers kennen den Job nicht → die Liste geht durch.
   - Rückweg: `hermes cron pause 66bfbf3749ad` (Server).
5. Stand eingetragen: `~/.hermes/cache/scratch/kaiscribe_stand_1812.md`, Punkt (7b).

## Offen
- Ordi: kein Tausch – erst nach Georgs Ok aus der Übung (gemeinsam mit Mammo 3.35.54, Karte #783). Bis dahin enthält die
  Abendliste nur Übungsfälle; die Ordi sammelt ab dem Tausch auf ≥ 3.35.55 (Schalter rg an, kp aus).

## Abschluss
Version 3.35.55 hat alle Prüfungen bestanden (169 Soll-Fälle, 145 Browser-Fälle, 810 Fälle auf der VM) und läuft in der Übung unter „Morgen“.
Die Abendliste der Wortlaute (Übung + Ordi) kommt ab heute Mo–Sa um 20:30 in „RaK Sonstiges“.
An Tagen ohne Änderung kommt keine Nachricht.
Dabei behoben: die Liste hätte sonst jeden Abend eine leere Nachricht mit Technikzeilen geschickt.
In der Ordi sammelt KaiScribe erst nach dem Tausch auf 3.35.55 – also nach Georgs Ok aus der Übung.
