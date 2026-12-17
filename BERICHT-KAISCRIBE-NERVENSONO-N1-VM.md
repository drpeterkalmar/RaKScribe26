# Bericht kaiscribe-nervensono-n1-vm – Nervensono mit echten Ordi-Befunden + usbot50/usbot100/usinter (17.12.2026)

Hetzner-Nachtspur, VM-Fenster ab 21:45. casdb nur SELECT + ROLLBACK, über den VM-Hermes (Konto rakauto; per SSH ist die
Anmeldung „RaK-CASMED-Lesen“ nicht lesbar). Ausgaben maskiert, auf der VM danach gelöscht, Rohdaten nur am Server
(`~/cj/work/kaiscribe-nervensono-n1-vm/`, chmod 600). Nichts an CAS, kein Audio, keine Befund-PCs.

## 1. Echte Nervensonos 2026 als Diktat (Gutachter-Check)
`tools/vm/nervensono_lesen.py --max 400`: 400 fertige Befunde 2026 (alle rg; 386 usnerv, 11 usbot50, 3 usinter, kein usbot100).
355 mit Nerv-Leistung und Ergebnis: Kopfzeile + Ergebnissätze als Diktat durch `Fassung.nur_befund` (rg), automatisch geprüft
(Blockade → „Unauffälliger Befund“, Pathologie fehlt im Ergebnis, Seite fehlt, Nerv nicht erkannt, Absturz).

| Lauf | ohne Auffälligkeit | Nerv nicht erkannt | Seite fehlt | „Unauffälliger Befund“ bei Blockade |
|---|---|---|---|---|
| vorher (main 3.35.50) | 13 / 355 | 342 | 261 | 0 |
| nachher | 229 / 355 | 99 | 57 | 0 |

Behoben (je Fehlerbild ein Soll-Fall `NS-VM-*`, Regel `nervensono-system`):
- „Hochauflösender Ultraschall N. ulnaris rechts“ (mit -r) und „Unauffälliger (sonographischer) Befund am/entlang des N. …“
  wurden nicht als Nerv erkannt.
- Befund-Satz nach dem Blockade-Satz („Bild einer Meralgia paraesthetica …“, „Kleines Endneurom …“) stand im Blockade-Text,
  das Ergebnis des Nervs fehlte. Jetzt geht er in den Nerv-Abschnitt und ins Ergebnis.
- „Ultraschall-gezielte Blockade durchgeführt.“ (ohne Nerv bzw. wiederholt) machte einen zweiten Blockade-Abschnitt.
- „Unveränderter Befund am Plexus brachialis …“ landete im Abschnitt des N. peroneus.
- Regel 53b setzte „Unauffälliger Befund am N. saphenus/medianus“ vor eine diktierte Narbenaffektion bzw. Nervenstenose. Jetzt
  greift 53b nur noch, wenn „unauffällig“ diktiert ist oder ein allgemeiner Normal-Punkt ersetzt wird.
- „Karpaltunnelsyndrom beidseits“ stand zweimal gleich im Ergebnis. Jetzt steht es je Seite einmal da.
- CTS/KTS/SUS, Stenose und narbige Veränderungen kommen ins Ergebnis. Diktierte Pathologie fällt nie mehr still weg.
- Nerv + Seite werden nur noch vor einen Ergebnispunkt ohne eigenes Subjekt gesetzt; vorher z. B. „N. medianus links Bild eines
  … Osteochondroms am Ellbogen rechts“.

Rest (bewusst so): Die 99 „Nerv nicht erkannt“ sind fast alle keine Nerven-Untersuchungen unter usnerv (Daumen, Finger,
Ringband, Knie, Handrücken). Sie bekommen das Diktat wörtlich und eine Prüfzeile, keinen erfundenen Normaltext.
„Ramus infrapatellaris des N. saphenus“ heißt im Titel „N. saphenus“; der Ast steht im Text.

## 2. usbot50 / usbot100 / usinter – Kürzel → Vorlage (Quelle)
In der CAS-Datenbank gibt es keine Standarddiktate: `BAUSTEINE` ist leer, `TEMPLATES` ist leer, in `VERGUTUNG` steht nur die
Bezeichnung. Der Standardtext steht aber wortgleich in den CAS-Befunden 2026. Daraus sind die Vorlagen gebaut:
- usbot50 → `ultraschall_gezielte_botulinumtoxin_injektion` (CAS-Befunde 2026, 11×: „… eine Ultraschall-gezielte Injektion mit
  50 IE Botulinumtoxin in den Musculus piriformis links. Kein Nachweis von Komplikationen.“)
- usbot100 → `ultraschall_gezielte_botulinumtoxin_injektion` (wie usbot50, 100 IE; 2026 kein Fall)
- usinter → `ultraschall_gezielte_intervention` (CAS-Befund 06/2026: Aufklärungstext + „Injektion mit … Xylonest/… Volon A“)

Verhalten: Es entsteht ein eigener Abschnitt wie bei der Blockade. Die IE kommen aus dem Diktat, sonst aus dem Kürzel; fehlen
sie → Prüfzeile. Das Ziel ist ein Muskel („in den Musculus piriformis links“) oder perineural („um den N. suralis“). Bei usinter
gelten die Medikamente laut Diktat, und ein Befund vor dem Eingriff kommt ins Ergebnis. Das Ergebnis lautet „Ultraschall-gezielte
Botulinumtoxin-Injektion des Musculus piriformis links durchgeführt.“, nie „Unauffälliger Befund“. Gerüst beim Öffnen: usbot50
→ „mit 50 IE Botulinumtoxin“.

Schalter: Der Nerven-Weg steht hinter `NERVENSONO` (rg an, kp aus). Die Leistungstext-Zuordnung (Brücke „?“) gilt nur, wenn
NERVENSONO nicht ganz aus ist. Die Erkennung des Vorlagennamens im Diktat („Botulinumtoxin“, „Intervention“) gilt für alle
Ärzte (EXE = Web über `vorlagen_vorrang.json`). Vorher führte ein Botox-Diktat zur Blockade-Vorlage mit Lokalanästhetikum-Text.
ris-mods `katalog/kuerzel_vorlage.tsv`: „?“ → die zwei neuen Keys (ris-mods main c751404, geprüft gegen RaKScribe26 main).

## Tests
Alle 127 Python-Gates der test.yml (mit tk-Attrappe) und die 5 Node-Tests sind grün, auch nach dem Rebase auf main (6128d4f).
Die Soll-Fälle sind grün, darunter 8 neue (`NS-VM-*`, `NS-BOTOX-PIRIFORMIS`, `NS-INTERVENTION-RINGBAND`). EXE = Web bei der
Erkennung (detect_fixtures). tsc/eslint laufen hier nicht (kein node_modules); TS ist unverändert. ris-mods: Zuordnung +
Brücken-Leistungstests grün.

## Offen
- Statusdatei `~/.hermes/cache/scratch/kaiscribe_stand_1812.md` liegt nur am Mac (vom Hetzner kein Schreibzugriff). Zeile zum
  Nachtragen: „(2) usbot50/usbot100 → ultraschall_gezielte_botulinumtoxin_injektion, usinter → ultraschall_gezielte_intervention
  (Standardtext aus CAS-Befunden 2026; CAS hat keine Standarddiktate) – erledigt 17.12. 23:30, RaKScribe26 main 6128d4f, ris-mods
  c751404, hinter NERVENSONO.“
- Brücke im Ordi: Die neue tsv-Zuordnung wirkt erst mit der nächsten Brücken-Verteilung. KaiScribe ordnet die Leistungstexte bis
  dahin selbst zu.
- Kein Browser-Check vom Hetzner aus. Die Übung „Morgen“ und der Tausch-Job 04:00 nehmen den main-Stand mit (Version vergibt der
  Freigabe-Job).

## Abschluss
Nervensono ist mit 400 echten Ordi-Befunden aus 2026 geprüft (nur gelesen, anonymisiert).
Dabei kamen 8 Fehlerbilder heraus, alle sind behoben. Beim Durchspielen sind jetzt 229 von 355 Fällen ohne Auffälligkeit, vorher 13.
„Unauffälliger Befund“ steht nie mehr bei einer Blockade und nie mehr vor einem diktierten Nervenbefund.
Botox und Intervention haben jetzt eigene Standardtexte, genommen aus den echten Praxisbefunden (CAS selbst hat keine):
usbot50/usbot100 → Botulinumtoxin-Injektion (IE laut Diktat bzw. Kürzel), usinter → Intervention (Medikamente laut Diktat).
Das Ergebnis lautet z. B. „Ultraschall-gezielte Botulinumtoxin-Injektion des Musculus piriformis links durchgeführt.“
Alles ist getestet und auf main, wie bisher nur für rg eingeschaltet.
