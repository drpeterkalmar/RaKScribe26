# sm-diktatnummer-unklar-n5-kontrolle – Live-Kontrolle „Diktatnummer unklar“ nach 3.35.47 (Kanban #699)

Folge von `sm-diktatnummer-unklar-n5` (Bericht `BERICHT-SM-DIKTATNUMMER-UNKLAR-N5.md`). **NUR LESEN** über die VM (wie n4-Kontrolle),
nichts am Büro-PC/an den Befund-PCs ändern, keine Befundtexte lesen oder ausgeben (Skripte maskieren Nummern, nur Zahlen/Zeiten).
Zeit: Mo–Do ab 11:30 (erster Termin Mo 21.12.2026). Läuft vorher noch nicht ≥ 3.35.47 auf X: (Einspielen nicht passiert):
nur Lage notieren, Kontrolle auf den nächsten Werktag Mo–Do 11:30 neu einreihen.

## Skripte
`~/cj/work/sm-diktatnummer-unklar-n5-kontrolle/k6.ps1` (= n4-k6 + neue Zeilen) und `k7.ps1` (Vorgänger der „unklar“-Fälle),
Aufruf wie in der n4-Kontrolle (`lauf_k6.cmd`/`lauf_k7.cmd`, Ordner `%TEMP%\ksn3` auf der VM, `C:\RaK\laufwerke.cmd`).
Vorher anpassen: in k6 `$TAG`/`$TD` und die Tage-Schleife (Zeilen mit `ANPASSEN`), in k7 `$TAG`/`$TD` und die Liste der Nummern
(= die „unklar“-Vorgänger aus k6 Abschnitt 7e).

## Was 3.35.46/3.35.47 neu loggt
- Fortsetzung über neue Wege: `eigene Zeilen M von N wieder da` jetzt auch bei mitdiktiertem Text (Typ A),
  `Rahmen weg, Text sonst gleich (NN % in Reihenfolge)` (Typ B).
- Typ C: `[SM] <Nr>: Fenster ohne Nummer (kp) war das letzte Fenster von <Nr> (.srd beim Schließen, x s danach gesehen; Fenster
  n s offen) – nichts eingefügt[, Senf noch nicht eingefügt – kommt beim nächsten Öffnen]` statt „Diktatnummer unklar“; frühere
  Fenster derselben Kette: `… war ein früheres Fenster von <Nr> (.srd beim Schließen des letzten)`.
- „Diktatnummer unklar“ kommt bei einem Fenster mit Kandidat jetzt **erst beim Schließen (+2 s)**, nicht mehr 8 s nach dem Öffnen.
- Beim Wächter-Start einmal: `[SM] M:\Diktate lesbar – .srd-Nachweis fürs letzte Fenster an` bzw. `nicht lesbar – … aus`.

## Prüfen
1. Wächter-Version je PC (CASWS08 kp, CASWS10 rg, RAKCLIENT04) ≥ 3.35.47 und die Zeile `M:\Diktate lesbar|nicht lesbar` je PC.
   Steht „nicht lesbar“: Typ C wirkt dort nicht (nur A/B) → im Bericht nennen, Folgejob (anderer Pfad, z. B. UNC des Diktat-Ordners
   aus der CAS-/SpeechMagic-Konfiguration) als Kanban-Karte Spalte tun.
2. Zahlen je Kürzel: erkannt, Fortsetzung je Weg (neu `rahmenWeg`, `eigen…`), **„unklar“ (Ziel ≤ 2 je Kürzel und Tag)**,
   „letztes Fenster (.srd)“, „früheres Fenster (.srd)“, Senf-Hinweis „kommt beim nächsten Öffnen“.
3. **Fehl-Einordnung/Fehl-Einfügung = 0:** Abschnitt 8 – jede „letzte Fenster“-Zeile: .srd der genannten Nummer existiert und ihre
   LastWriteTime liegt höchstens ~3 s vor der Logzeile (Zeile kommt beim Sehen der .srd). Alle Einfügungen vor der .srd ihrer Nummer
   (wie n4-Kontrolle), keine Einfügung in einem „unklar“/„letzte Fenster“-Fenster. Fälle mit „Senf noch nicht eingefügt – kommt
   beim nächsten Öffnen“: beim nächsten Öffnen dieser Nummer Senf eingefügt? (Zeit, ja/nein)
4. Verbleibende „unklar“: Gründe (7b/7c) als Zahlen-Tabelle wie im n4-Bericht.

## Ergebnis
- Ziel erreicht (≤ 2 „unklar“ je Kürzel, 0 Fehl-Einfügungen, 0 falsche „letzte Fenster“): Kanban #699 schließen
  (`python3 ~/.hermes/scripts/kanban.py` – Notiz + Spalte fertig).
- Nicht erreicht: Zahlen + Typen in den Bericht, Folgejob `sm-diktatnummer-unklar-n6` (Bau am Hetzner) einreihen.
- Nachtrag in `BERICHT-SM-DIKTATNUMMER-UNKLAR-N5.md` (Abschnitt „Nachtrag Live-Kontrolle“) + `## Abschluss` (≤ 10 Zeilen, einfach).
