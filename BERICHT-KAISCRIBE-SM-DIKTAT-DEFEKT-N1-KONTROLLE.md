# Bericht kaiscribe-sm-diktat-defekt-n1-kontrolle – erste echte Roboter-Befunde als „digitales Diktat“ (BF bd)

Stand 18.12.2026 abends. Nur gelesen: Roboter-Log, CAS nur SELECT (READ ONLY + ROLLBACK), Diktat-Ordner nur Dateinamen.
Nichts in CAS geändert, kein Notschalter angelegt. Ausgaben nur Nummern, Kürzel, Status/BF, Zeiten, Zähler.

Werkzeuge (neu, nur lesend, laufen über `tools/vm/x_lauf_mac.py` als rakauto auf der Automaten-VM):
- `tools/vm/sm_digital_kontrolle.py` – Log-Zähler seit 17.12. 11:23:25, Diktat-Ordner (`.srd`/`.srr`/`backup`), CAS-Stand +
  Archiv je Nummer, Notschalter vorhanden?
- `tools/vm/sm_digital_briefe.py` – Briefzeilen je Nummer (nur Kürzel/Zeiten) + Vergleich Briefe je Besuch seit 01.12.
- `tools/vm/_diag/sm_digital_logzeilen.py` – Roboter-Logzeilen einer Nummer (Ziffernfolgen maskiert).

## 1. Roboter-Log (db-dienst.log … .log.3, seit 17.12. 11:23:25)

| Zeile | Anzahl |
|---|---|
| `Kennzeichen „Diktat vorhanden“ ok=True` | 4 |
| `digitales Diktat (ConvertOnlineToDigital) ok=True` | **4** |
| `ok=False` | 0 |
| `digitales Diktat nicht gesetzt – …` | 0 |
| `nach „digital“ Status … statt …` | 0 |
| ABWEICHUNG / Fall gesperrt | 0 |

Nummern (alle 18.12., Befunder rg): 20261218023 (10:36:45), 20261218043 (11:26:49), 20261218078 (12:00:31),
20261218030 (12:02:14). Am 17.12. nach 11:23 kein KaiScribe-Fall. Umstellung je 754–839 ms.

## 2. CAS-Verlauf je Fall (warterow_archive)

| Nr | nach Roboter | Schreibkraft öffnet | Ende | Briefe | vidiert | .srd/.srr | backup |
|---|---|---|---|---|---|---|---|
| …023 | 10:36 b → **bd** | uh 10:37:59 S → U (2 min), dann Rückfrage „rd“ (Knopf), wieder bd | **Bd / F** 11:31 uh | 2 (s. u.) | nein | keine | 0 |
| …043 | 11:26 b → **bd** | uh 11:31:21 S → U 11:36:32 | **Bd / F** 11:36 uh | 1 | nein | keine | 0 |
| …030 | 12:02 b → **bd** | jh 12:08:28 S → U 12:10:05 | **Bd / F** 12:10 jh | 1 | nein | keine | 0 |
| …078 | 12:00 b → bo → **bd** | jh öffnete schon 12:00:23 (BF noch „b“, s. u.) | **Bd / F** 12:00:43 jh | 2 (s. u.) | nein | keine | 0 |

- Dateien im Diktat-Ordner je Fall nur `.doc`, `.wav`, `.rakscribe.json/.txt`, `.ziel.json`. Kein `.srd`, kein `.srr`, kein
  `backup\<Nr>_*` → niemand hat „Ja“ (Backenderkennung) geklickt. DDANAMNESE steht weiter auf „d“.
- Nichts vidiert (OBGELESEN leer bei allen 4); gedruckt ohne Vidieren ist der normale Weg (wie die SpeechMagic-Befunde).
- Status richtig: S → U → F, STATUSSAVE U. Keine Fall-Sperre.
- **Drei saubere Fälle** (023, 043, 030): von der Schreibkraft erst nach „bd“ geöffnet und gedruckt – genau das Grün-Kriterium.
- **078 (Wettlauf, schon vor dem Fix möglich):** jh öffnete den Befund 9 s vor dem Kennzeichen (BF noch „b“, also ohne
  Diktat-Kennzeichen – kein SpeechMagic-Weg). Das Kennzeichen setzte den Status währenddessen S → U, danach „bd“; jh
  speicherte 12:00:38 und druckte 12:00:43. Der Roboter erkannte es („danach noch geöffnet bei jh@CASWS03“). Ergebnis in
  Ordnung (Bd/F, nicht vidiert, keine SpeechMagic-Dateien). Kein Fix nötig; nur beobachten.
- **Zwei Briefzeilen** bei 023 und 078: Beide Zeilen haben dieselbe Speicher- und Druckzeit von der Schreibkraft
  (a1 uh bzw. jh, Druck 11:31:20 bzw. 12:00:43). Sie entstanden beim Drucken, nicht durch den Roboter (dessen
  Nachkontrolle nach „digital“ meldete keine Brief-Abweichung). Vergleich kp/rg gedruckt seit 01.12.: 2+ Briefe bei
  92 von 1038 „o“-Besuchen, 6 von 137 ohne Kennzeichen, 4 von 19 „d“ – also üblich (z. B. Kopie an zweiten Empfänger).

## 3. Bewertung

**Grün.** 4 echte Befunde seit 17.12., alle 4 als digitales Diktat (bd) umgestellt, ok=False 0. Alle 4 von der
Schreibkraft (uh/jh) geöffnet und gedruckt, davon 3 sauber nach „bd“. Keine Spur von „Ja“ (kein `.srd`/`backup`), nichts
vorzeitig vidiert, kein Status-Fehler, keine Fall-Sperre. Notschalter `diktat_digital_aus.txt` nicht nötig, nicht angelegt
(existiert nicht). Kein Fix-Job, kein Wiederholungstermin.

Hinweis zur Belegkraft: Den Dialog selbst sieht man nirgends im Log. Belegt ist sein Wegfall indirekt: Mit „d“ öffnet CAS
über den Digital-Weg (kein CorrectDictate), und die Spuren von „Ja“ fehlen. Rückmeldung der Schreibkräfte wäre die
direkte Bestätigung (kein Muss).

Ordi-Einspielen (Georgs stehende Regel): betrifft diesen Job nicht – keine KaiScribe-Änderung, nur Lesewerkzeuge.

## Abschluss
Kontrolle grün: Der Hinweis „Das Diktat scheint defekt zu sein“ ist weg (4 Befunde seit 17.12.).
Alle 4 KaiScribe-Befunde von heute (rg) hat der Roboter als „digitales Diktat“ markiert, ohne einen Fehler.
Die Schreibkräfte (uh, jh) haben alle 4 geöffnet und gedruckt, ganz normal.
Es gibt keine Spur von „Ja“ (keine SpeechMagic-Neuerkennung), nichts wurde vorzeitig vidiert, kein Fall wurde gesperrt.
Der Notschalter war nicht nötig. Es ist nichts weiter zu tun.
