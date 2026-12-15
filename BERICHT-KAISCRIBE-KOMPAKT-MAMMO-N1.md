# Bericht kaiscribe-kompakt-mammo-n1 – Mammo im Kompaktmodus „durcheinander“ (RH 60, 15.12.2026, kp)

## Ursache (belegt: Log + Senf-Ablage RH 60 auf X:, gelesen über die VM)
- Log `X:\KaiScribe\Programm\rakscribe.log` 10:13: erster Vorschlag „11 Zeilen – Senf 5, Vara 1“ (kein „Vorbefund“), dann
  `[CAS] Leistungen …: mams(mammographie_beidseits), uso(mammasonographie_beidseits)` und
  „Vorschlag neu aufgebaut (IB Lab/Leistungen): 30 Zeilen – **Gerüst 5**, Senf 5, Vara 1“ → genau die 3 Blöcke vom Foto.
- Senf-Ablage RH 60: Die VM nennt die Studie nur **„Mammo“** (Plaza-Name, kein CAS-Kürzel, kein Titel) und legt den Vorbefund
  **im Abgleich-Eintrag** ab (`eintraege[a_…].vorbefund`), nicht oben in der Datei. Der Kompakt-Weg las nur oben.
  Folge: (1) der Vorbefund galt als gewöhnliche Senf-Befundzeilen, (2) der Block „Mammo“ passte zu keiner CAS-Leistung →
  Normalgerüst für Mammographie UND Mamma-Sono (BI-RADS 1) + dritter Block „Mammo“ (BI-RADS 2).
- Dazu packt die VM die Absätze für SpeechMagic auf höchstens 6 Zeilen (Titel + „Inspektion und Palpation“ in einer Zeile) und
  schreibt „Vorbefund vom … übernommen – bitte prüfen“ ohne ⚠ (darum nicht rot). Die Leiste kannte „ACR: 3“ nicht (nur A–D).

## Fix (3.35.27, `source_code/kompakt.py`, TS-Zwilling `web_app/src/kompakt.ts`)
- Alle Mammo-/Mamma-Sono-Leistungen (`normalgeruest.ist_mammo`) = **EIN Abschnitt**, Titel in Langform aus den CAS-Leistungen
  („Mammographie beidseits und Mammasonographie beidseits“), **nie Normalgerüst**. Senf-Blöcke „Mammo“/mams/uso/mit Vorbefund
  oder Vara werden zusammengeführt (auch wenn der Senf je Kürzel getrennt ist).
- Vorbefund oben ODER im Abgleich-Eintrag. Erste Befundzeile rot: „⚠ Prüfen: Vorbefund vom <Datum> übernommen“.
  Vorbefund wörtlich, Absätze/Überschriften wieder getrennt (VM-Titel vorn weg, Trennung an „. Überschrift:“ / „…:“,
  ACR/BI-RADS nie), Vara-Zeile, Ergebnis = Vorbefund-Ergebnis.
- Kein Vorbefund (BI-RADS ≥ 3, auffälliger Senf, Vara ≥ 76, VM wartet noch auf Vara): Senf-Zeilen bzw. Prüfzeile
  „kein Vorbefund übernommen – Befund bitte diktieren“; ohne Senf kein Mammo-Vorschlag. Regeln der VM unverändert.
- Leiste: „ACR: 3“ = Taste C, Hausform „ACR: 22 BIRADS: 22“ (re/li gleich) = B / 2; setzt den Wert im Ergebnis, nie zweites Ergebnis.
- **Welcher Weg gilt für kp:** Im Kompakt-Vorschlag kommt der Vorbefund nur über den Senf der VM. `Kontext.vorbefund_mammo`
  (aus für kp) wirkt dort nicht (Test belegt). Er wirkt erst, wenn kp danach diktiert: dann bleibt die EXE-Mammo-Übernahme
  (Teil 2) für kp aus, nur das Datum der Voruntersuchung wird ergänzt.

## Tests
- Neu `tests/offline/test_kompakt_mammo_n1.py` (27 Prüfungen, in test.yml), Fixture `tests/offline/kompakt_mammo_rh60.json`
  (Aufbau 1:1 wie RH 60, Texte umformuliert, keine Patientendaten). Web-Testfall `mammo-plaza-name`, gemeinsame TS≡PY-Fälle
  (+Hausform ACR/BI-RADS), `kompakt_test.mjs` 278/278, tsc + eslint grün.
- **Nachbau mit allen 23 echten Mammo-Ablagen vom 15.12.** (am Mac, nur Struktur ausgegeben): 23/23 ein Mammo-Abschnitt,
  0 Gerüst-Sätze, jeder Vorbefund mit roter Prüfzeile, RH 60 = Soll (Leiste ACR C / BI-RADS 2).
- Ganze Offline-Sammlung aus test.yml: grün bis auf die bekannten Mac-Umgebungsfehler (deploy_guard/yaml, sm_waechter_absturz,
  maske_ablauf, live_anzeige_aus – auf main genauso). CI „Tests“ grün.
- **Freigabe-Beleg 3.35.27 GRÜN** (14:56): Soll-Fälle 57/57, Browser 54/54, Browser-Probe, Nur-Befund-Aufnahme, VM-Gate.
  Windows-UI-Test 159/159 grün. Release 3.35.27 = Vorabversion, KaiScribe.exe 57 343 699 B,
  SHA256 `098ea5d16ef57dc5464c8bf390a014f5461c0ee952ed7036cce80536337b15fd`.

## Einspielen
- 15:00 Tausch über die VM versucht (`vm_tausch.py exe … --trotzdem`, neu, Peters Wort 10:31): **„belegt – jüngste Ablage vor
  0 min“** – es wurde gerade diktiert, nichts geändert. X: läuft weiter 3.35.19 (CASWS08/CASWS10).
- Übernimmt der Job `kaiscribe-t1-punkt-n1-einspielen-n2` (ab 17:30, Nachtrag gesetzt): **3.35.27 statt 3.35.25** tauschen, sobald
  20 min Diktat-Ruhe, Rückweg `vm_tausch.py zurueck --trotzdem`, danach Latest + Übung, Log-Probe der nächsten kp-Mammo.
- Skill `rakscribe26-pipeline` (Pitfalls): Lehre „Senf-Ablage der VM ≠ Testfixture“ ergänzt.

Arbeitsdateien: `~/cj/work/kompakt-mammo-n1/` (Diagnose, Nachbau, gates.sh, test.sh, version.sh).

## Abschluss
Ursache: Der Senf nennt die Untersuchung nur „Mammo“ und legt den Vorbefund an einer anderen Stelle ab. KaiScribe Kompakt hat beides
nicht erkannt. Darum kamen zwei Normalbefunde (BI-RADS 1) und ein dritter Block mit dem Vorbefund (BI-RADS 2).
Neu (3.35.27): Mammo und Mamma-Sono stehen in EINEM Abschnitt mit langem Titel. Es gibt nie einen Normalbefund. Der Vorbefund
steht wörtlich mit seinen Absätzen da, die Prüfzeile darüber ist rot. Das Ergebnis ist das Vorbefund-Ergebnis.
Die BI-RADS-/ACR-Leiste zeigt dieselben Werte wie der Text („ACR: 3“ = C).
Geprüft mit allen 23 echten Mammos von heute: 23 von 23 richtig. Alle Tests und die Freigabe sind grün.
Noch nicht live: Um 15:00 wurde gerade diktiert, darum wurde nicht getauscht. Der Tausch folgt automatisch bei 20 Minuten
Diktat-Pause, spätestens nach Ordi-Schluss. Bis dahin läuft 3.35.19.
