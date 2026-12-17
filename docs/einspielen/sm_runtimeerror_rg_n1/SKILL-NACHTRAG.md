# Nachtrag für Skill rakscribe26-pipeline `references/sm-senf-waechter.md` (beim nächsten Mac-Lauf einfügen)

Der Spiegel `~/.hermes` am Hetzner ist nur lesbar, deshalb steht der Text hier.
Ort: Abschnitt „Diagnose ‚Senf fehlt im SpeechMagic‘“, als neuer Punkt nach 4.

```
5. `[SM] <nr>: Fehler <Typ>…` (sm-runtimeerror-rg-n1, 17.12.2026: RAKCLIENT04 ab 13:08 jedes rg-Einfügen „Fehler
   RuntimeError – nichts eingefügt“, 10 von 10 bis 14:12; vorher alles ok, Wächter-Prozess seit 07:27 ohne Neustart):
   - Bis 3.35.39 stand nur der Typ im Log und das Diktat bekam danach nie wieder einen Versuch. Ab 3.35.40:
     `Fehler RuntimeError: <Meldung gekürzt> – nichts eingefügt; neuer Versuch in der nächsten Pause (n/3[; k Fehler in Folge])`,
     nach 1 + 3 Fehlern `… aufgegeben (beim nächsten Öffnen erneut)`. Ein Fehler mitten im Einfügen nimmt den Merker
     zurück, wenn nachweislich nichts im Text steht (sonst „gilt als eingefügt“ bzw. gemerkt – nie doppelt).
   - Traceback je PC: `X:\KaiScribe\Programm\fehler\<PC>.log` (rotierend 4 × 512 KB). Kopf
     `=== <Datum Zeit> · <PC>/<Benutzer> · <Version> · pid <p> · Fehler in Folge <n> · <Typ> ===`, danach `Meldung:`,
     `Wo:` (Schritt, z. B. `Einfügen (einfuegen) – WM_PASTE`), `Lage:` (Threads je Name, Hauptthread lebt/BEENDET,
     PC-Speicher + freie Zusage, privater Speicher/Handles des Wächters) und der Traceback. Keine Nummer, kein Text.
     Lesen über die Automaten-VM: `tools/vm/x_lauf_hetzner.py` mit einem kleinen Leseskript (wie sm_fehler_melder_vm.py).
   - `Arbeits-Thread nicht startbar (RuntimeError: can't start new thread) – füge ohne Frist direkt ein (Lage …)` = der
     Wächter konnte keinen neuen Thread anlegen (wahrscheinlichster Grund für den 17.12.: jedes Einfügen startet einen
     Arbeits-Thread mit Frist). Ab 3.35.40 fügt er dann direkt ein (der Herzschlag wacht weiter über Hänger). Die
     Lage-Angaben zeigen, ob der PC keinen Speicher mehr zusagen kann (Zusage frei ≈ 0 MB → am PC andere Programme
     schließen/neu starten) oder der Wächter selbst Threads/Handles verliert (→ Code).
   - Melder: Hetzner-crontab `# kaiscribe-fehlermelder` (Mo–Fr alle 20 min 07:00–18:40, `tools/sm_fehler_melder.py`,
     Kopie in `~/cj/work/kaiscribe-fehlermelder/prog`): ≥ 3 Fehler in Folge an einem PC → EINE Zeile in RaK Senf je PC und
     Tag, nie 23–06:30, nicht an ordifreien Tagen. Log `~/cj/work/kaiscribe-fehlermelder/lauf.log`.
     Rückweg: `tools/sm_fehler_melder_einrichten.sh zurueck`.
   - `rakscribe.log` hat bei `[SM] <nr>:`-Zeilen keinen PC: der Wächter-Prozess nennt PC/Benutzer nur in Start/Ende-Zeilen.
     Für „welcher PC“ die Fehler-Datei (`<PC>.log`) bzw. die Lebenszeichen `X:\KaiScribe\Daten\waechter\` nehmen.
```
