# Bericht kaiscribe-ursula-1812-rh23-rh30-text-n1 (Teil 1, 21.12.2026, Hetzner)

Quelle: Ursulas Kuli-Anmerkungen auf zwei Briefen vom 18.12. (Georg, rg), Fotos von Peter 21.12. 12:43. Es geht nur um den KaiScribe-Text.
Die Leerzeilen- und Dosis-Frage hat der Formatierer-Job erledigt (RaK-Befund 2.5.50). Keine Patientendaten in diesem Bericht.

## Nachvollzug auf der Automaten-VM (nur gelesen)
- **RH 23**: KaiScribe **3.35.56** lief, Nur-Befund-Weg (rg), Leistungen th + hüop (ohne Seite), Diktat 46,6 s, EOL an CAS.
  Die KI-Beschreibung (Diagnose → Beschreibung) hat danach umformuliert, z. B. „Mäßiggradige“.
- **RH 30**: KaiScribe **lief** (rakscribe.log: angenommen 12:00:54, EOL 12:01:23 „ohne Aufnahme“, Leistung hwsmf).
  Es gab kein Diktat. Der Brief ist also das reine Gerüst von 3.35.56: zwei Titel und das Ergebnis doppelt.
  Darum hat die Merkdatei keinen kaiscribe-Teil, denn ohne Diktat gibt es keinen Nachvollzug.
- Lese-Skripte: `~/cj/work/kaiscribe-ursula-1812-rh23-rh30-text-n1/vm/` (r1.py über `lauf.py`).

## Nachgerechnet mit main (3.35.74), dann behoben
| Punkt | 3.35.74 (vorher) | jetzt |
|---|---|---|
| RH 30 Titel/Ergebnis doppelt | **schon behoben** (seit 3.35.57): EIN Titel „Halswirbelsäule in 2 Ebenen mit Funktionsaufnahmen“, EIN Ergebnis „Regelrechte Darstellung der HWS. Kein Hinweis auf eine segmentale Instabilität.“ | Soll-Fall 1812-030 |
| a) Titel „Hüftprothese“ | **schon behoben**: „Hüftgelenk rechts in 2 Ebenen“ (Seite aus dem Diktat, die Leistung hat keine; Seiten-Regel rg „aus“ ändert nichts) | Soll-Fall |
| Satz beginnt mit „Rechts Status post …“ | neu entstanden: Regionswort weg, Seite blieb vorn stehen | Seite steht nur im Titel |
| c) „und als Materialbruch“ | wörtlich übernommen | „… und eines Materialbruchs“ (Hörfehler-Regel, nur hinter „Lockerungszeichen“) |
| **diktierter Satz verloren** | „Kein Nachweis von Lockerungszeichen …“ fehlte ganz, weil „Keine Nachweis einer periprothetischen Fraktur“ ihn als „Normalsatz“ ersetzte | ein anderer diktierter Satz ist nie Normalsatz |
| d) TEP-Status doppelt (Vorlage + Diktat) | doppelt | diktierter Status ersetzt den Vorlagensatz an seiner Stelle |
| b) „Hüftgelenk:“ doppelt zum Titel | blieb stehen | fällt weg, wenn der diktierte Status den Vorlagensatz ersetzt (siehe Frage) |
| d) „Keine Nachweis“ | wörtlich | „Kein Nachweis“ (auch Hinweis/Anhalt; „keine Hinweise“ bleibt) |
| „Knochenstrukturen … unauffällig“ fiel weg | „Kein Nachweis einer periprothetischen Fraktur“ galt als positive Fraktur | bleibt (Verneinung erkannt) |
| d) „. kein Nachweis“ klein | schon behoben (Satzanfang groß) | – |
| d) „Mäßiggradige“ (Befund) / „Mittelgradige“ (Ergebnis) | die KI-Beschreibung tauschte das Grad-Wort | KaiScribe setzt das diktierte Grad-Wort zurück, wenn die KI nur ein Synonym derselben Stufe vor dasselbe Hauptwort schreibt; echte Beschreibungen (K&L) bleiben |
| e) Dosis doppelt | Formatierer, in 2.5.50 behoben | nichts getan |

Code: `nur_befund.py` (Diktat-Schutz in `normalsatz_ersetzen`, `_seite_doppelt_weg`, 2 STT-Regeln in `_STT_NB`),
`normalgeruest.py` (`_tep_status`, Verneinung in `_tep_vorlage`), `beschreibung.py` (`grad_wie_diktiert`).
Die Übung rechnet mit demselben Python-Code, eine eigene Fassung im Browser gibt es nicht.
Register: Regel `ursula-1812-rh23-hueft-tep`. Soll-Fälle: `1812-023-THORAX-HUEFT-TEP`, `1812-023-HUEFT-TEP-DIKTAT-NIE-WEG`,
`1812-023-HUEFT-TEP-KP` (kp, Pflicht seit 19.12.), `1812-030-HWS-FUNKTION-OHNE-DIKTAT`. Neues Gate `tests/offline/test_ursula_1812.py` (23 Prüfungen, in CI).
Nebenbei, beides war schon auf main rot, seit 3.35.74:
- `build-exe.yml` hatte das Modul `seitenregel` nicht als hidden-import (`test_buero_bau` rot). Ist ergänzt.
- `test_nur_befund_exe` P1 hatte 8 Fälle rot. Bei 6 Seiten-Fällen lag es am Test: Die EXE-Sitzung bekam die Stufe des Falls nicht, weil eine zweite Kopie des Moduls geladen war.
  Mit der Stufe rechnen EXE und Übung gleich. 2 Einzel-DEXA-Fälle sind dokumentierte offene Punkte (`browser: false` + Grund) und zählen jetzt als bekannt.

## Gates (Hetzner)
Soll gesamt **421/421 grün** (417 alte unverändert + 4 neue), Normalsatz-, Einheiten- und Nummern-Gate je 0, Regel-Register grün,
die übrigen CI-Offline-Tests grün, `test_nur_befund_exe` jetzt ganz grün. Nicht gelaufen sind die tkinter-UI-Tests (am Hetzner gibt es kein tkinter), sie kommen in Teil 2 mit der Freigabe.
Schon auf main rot (nicht von hier): `befund_regeln_test` Fall 65 (Vergleichssatz als 1. Punkt, seit rh9-n2). Das ist auf Karte #887 (tun) notiert.

## An Georgs Vorlagen (nur gemeldet, nichts geändert)
- `hüftprothese` beginnt mit „Hüftgelenk: Zustand nach Hüft-TEP …“. Ohne diktierten Status bleibt das Etikett stehen und doppelt den Titel (Ursula b).
- HWS: „Die prävertebralen Weichteile unauffällig.“ ist in `halswirbelsäule_in_2_ebenen` ein eigener Absatz. Darum steht die Zeile allein.
- `funktionsaufnahmen_der_halswirbelsäule` hat Etiketten „HWS:“, „Bandscheibenfächer:“, „Bewegungsdiagramm:“ und „HWK 2 bis HWK 7“
  (seit 06/2026 unverändert). Ursula hat „HWS:“, „Bewegungsdiagramm:“ und „bis“ blau markiert. „Bandscheibenfächer“ wiederholt
  die „Bandscheibenräume“ aus der 2-Ebenen-Vorlage.

## Version
**3.35.75** (main 4bad98c). Enthält 3.35.74 (Seiten-Regel, Schalter aus).

## Teil 2
Der Nachtrag hängt am wartenden Auftrag `kaiscribe-seitenregel-n1-einspielen` (kein eigener Folgeauftrag).
Dort wird direkt 3.35.75 statt 3.35.74 eingespielt, in einem Tausch; der Rückweg bleibt 3.35.73.
Zur Abnahme kommen dazu: freigabe.py für 3.35.75 und eine VM-Probe hüop + Diktat an 451898 (nie vidieren), die wörtlich wie das Soll sein muss.
Dann eine Meldung an Georg. Nachtrag-Text: `~/cj/work/kaiscribe-ursula-1812-rh23-rh30-text-n1/nachtrag.txt`.
Arbeitsdateien (VM-Lesen, Nachrechnung, Fall-Generator): `~/cj/work/kaiscribe-ursula-1812-rh23-rh30-text-n1/`.

## Abschluss
- Schon behoben war RH 30 (HWS-Ergebnis doppelt, zwei Titel; seit 3.35.57 ein Titel, ein Ergebnis), außerdem der Titel „Hüftprothese“ (jetzt „Hüftgelenk rechts …“) und das kleine „kein“ am Satzanfang.
- Neu behoben in **3.35.75** (RH 23): Ein diktierter Satz zu den Lockerungszeichen ging verloren. Das passiert nicht mehr.
  Der Satz „Zustand nach TEP“ steht nur einmal, „Hüftgelenk:“ steht nicht mehr doppelt zum Titel, und „Rechts“ steht nicht mehr vorne im Satz.
  Statt „Keine Nachweis“ steht „Kein Nachweis“, statt „und als Materialbruch“ steht „und eines Materialbruchs“. Das Grad-Wort bleibt wie diktiert („Mittelgradige“).
- Prüffälle: 421 von 421 grün, darunter 4 neue. Eingespielt wird heute Abend zusammen mit der Seiten-Regel.
- An Georgs Vorlagen fällt auf (nur gemeldet): Die Funktions-Vorlage der HWS hat die Etiketten „HWS:“, „Bandscheibenfächer:“, „Bewegungsdiagramm:“ und „HWK 2 bis HWK 7“. In der 2-Ebenen-Vorlage steht „prävertebrale Weichteile“ als eigener Absatz.
- Frage an Georg: Soll „Hüftgelenk:“ am Anfang der Vorlage „Hüftprothese“ ganz weg, auch wenn nichts dazu diktiert ist?
