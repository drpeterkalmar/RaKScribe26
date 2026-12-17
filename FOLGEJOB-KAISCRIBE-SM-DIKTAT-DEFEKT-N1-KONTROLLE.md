# kaiscribe-sm-diktat-defekt-n1-kontrolle – erste echte Roboter-Befunde als „digitales Diktat“ (BF bd)

Vorgeschichte: `BERICHT-KAISCRIBE-SM-DIKTAT-DEFEKT-N1.md` und ris-mods `ordi-hermes/sm_diktat_defekt_n1/ERGEBNIS.md`. Seit
17.12.2026 11:23:25 stellt der Roboter (VM, DB-Dienst-Quellbaum `C:\KaiScribe\Py\ris-mods\ris-mods`) das Kennzeichen
„Diktat vorhanden“ nach dem Speichern über CAS' `ConvertOnlineToDigital` von „o“ auf „d“ (BF bd). Damit soll der Dialog „Das
Diktat scheint defekt zu sein … Backenderkennung?“ beim Öffnen durch die Schreibkraft wegfallen.

> MELDUNGSRUHE: nichts selbst an Telegram; Peter-Aufgaben nur per kanban peter mit Grund. Nur lesen, nichts in CAS ändern.

1. Roboter-Log lesen (VM, `C:\Users\rakauto\AppData\Local\RaK-Befund\db-dienst.log*`, Skill-Skript `vm_ps.py`): alle Zeilen
   `[roboter] <Nr>: digitales Diktat` und `nicht digital` seit 17.12. 11:23 zählen (ok=True / ok=False / Gründe). Nur Nummern
   und Zähler ausgeben.
2. CAS-Verlauf dieser Nummern lesen (als rakauto über `vm_diag_task.sh`, Werkzeug `ordi-hermes/sm_diktat_defekt_n1/q1.py`
   in ris-mods): Kommt im Archiv nach dem Roboter „bd“, und öffnete danach die Schreibkraft (uh/jh, Status S → U → F)?
   Bleibt der Brief-Zähler gleich? Wurde etwas vidiert, bevor der Arzt es tat? Steht `<Nr>.srd` bzw. ein Unterordner
   `backup` mit `<Nr>_*.doc` im Diktat-Ordner (`\\casmed\speech$\diktate`)? Das wäre ein Zeichen für „Ja“ geklickt.
3. Grün: ≥ 1 echter Fall bd, von der Schreibkraft geöffnet und gedruckt, kein `.srd`/backup. Dann Kurzmeldung im
   Abschluss: „Dialog ist weg (n Befunde seit 17.12.)“.
   Kein Fall seit 17.12. (KaiScribe nicht benutzt): nicht rot, eine Woche später noch einmal (not-before +7 Tage).
   Rot (ok=False gehäuft, Status falsch, Abweichung, Fall-Sperre): Notschalter `X:\KaiScribe\Bruecke\diktat_digital_aus.txt`
   anlegen (BF bleibt dann bo wie vorher, nur der Dialog kommt wieder) und einen Fix-Job anlegen.
