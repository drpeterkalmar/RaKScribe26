# Bericht kaiscribe-seitenregel-n1 (Teil 1, 21.12.2026, Hetzner)

Auftrag: harte Seiten-Regel (Georg 21.12. 08:05, Punkte 1–4 aus BERICHT-SEITE-LEISTUNG-FEHLERQUOTE-N3.md), dazu der Nachtrag
mit der Zwischenlösung (Georg 08:16): Die Regel wird gebaut, aber nur hinter EINEM Schalter, der für rg UND kp AUS ist.
Teil 1 = Code, Tests, Version, main. Es gab nichts an Büro-PC, Befund-PCs oder CAS.

## Was gebaut ist (KaiScribe 3.35.74, main 16658af)
- `source_code/seitenregel.py` ist neu und hat einen Schalter `nur_befund_regeln.json → seitenregel.modus` je Kürzel. Er hat drei Stufen:
  - **aus** (rg + kp, Standard): Das Verhalten ist Zeichen für Zeichen wie 3.35.73.
  - **diktat** (Zwischenlösung): Nur die diktierte Seite zählt, die Leistung gibt nie eine Seite. Nennt das Diktat keine Seite, steht der Titel ohne Seite da, dazu die rote Zeile „Seite weder …“.
  - **voll** (Regel 1–4): Das Diktat gilt. Ohne Diktat-Seite gilt die eindeutige Leistungsseite. Der Beidseits-Zwang entfällt.
    Diskrepanzen erscheinen nur als Prüfzeile im Schreibraum bzw. bei der Vidierung (`stt_risiko` → `schreibplatz.risiko`), beim Diktieren nie.
- Eingehängt ist das in den Nur-Befund-Weg (`nur_befund.py`, nach `titel_seite_aus_diktat`). Dieser Weg gilt für Georgs Ansicht und auch für die kp-Kompakt-Kette.
  Der klassische Weg (`pipeline.py`, Beidseits-Zwang v3.15.4) bleibt unverändert. Er wird erst bei einer Umstellung auf „voll“ mitgezogen.
- Mammo/DEXA sind unberührt (keine paarige Region).

## Prüffälle (Soll-Fälle, `tests/regel_register/soll_faelle.json`, je Punkt mindestens 1)
| Fall | Stufe | Ergebnis |
|---|---|---|
| SEITE-AUS-RG-WIE-HEUTE / SEITE-AUS-KP-WIE-HEUTE | aus | wie 3.35.73 |
| SEITE-DIKTAT-OHNE-SEITE (Nachtrag Punkt 2) | diktat | „Kniegelenk in 2 Ebenen“, keine Leistungsseite, rote Zeile |
| SEITE-DIKTAT-NENNT-SEITE | diktat | „Kniegelenk links …“ |
| SEITE-P1-DIKTAT-GEWINNT | voll | Titel links + Schreibraum „Seite Leistung rechts ≠ Diktat links – Leistung prüfen“ |
| SEITE-P2-EINDEUTIG / -SEITENLOS / -ZWEI-LEISTUNGEN | voll | Leistungsseite bzw. Prüfzeile „Seite weder …“ / „Zwei Leistungen …“ |
| SEITE-P3-BDS-LEISTUNG-DIKTAT-EINSEITIG / -EINSEITIG-LEISTUNG-DIKTAT-BDS | voll | Titel wie diktiert + Prüfzeile |
| SEITE-P4-BDS-PATHO-EINE-SEITE / -ANDERE-MODALITAET / -BECKEN-HUEFTE / -GANZBEIN-KNIE | voll | keine Prüfzeile |

Im Register stehen 6 neue Regeln `seitenregel-*`. Neues Gate ist `tests/offline/test_seitenregel.py` (in CI). Die Fälle mit Stufe ≠ aus haben `browser: false`, weil die Übung den Schalter aus hat.

## Gates (Hetzner)
Soll gesamt **417/417 grün**. Darin sind alle 403 alten Fälle unverändert, das ist der Nachweis „Schalter aus = heute“.
Qualitäts-Gate grün (98 Referenzfälle, 0 rot), Regel-Register 0 Fehler, `test_stt_risiko`, `test_schreibplatz`, `test_titel_seite_kombi` und `test_seitenregel` sind grün.
Nicht gelaufen sind die tkinter-UI-Tests (`test_import`, `*_ui`, `test_version_sync`), weil es am Hetzner kein tkinter gibt. Sie laufen in der Freigabe in Teil 2.

## Befund – Entscheidung nötig
Der Nachtrag geht davon aus, dass KaiScribe heute nur die diktierte Seite nimmt. **Im Nur-Befund-/Kompakt-Weg stimmt das nicht:**
- Das Gerüst setzt die Titel-Seite aus der CAS-Leistung. Bei einem Diktat ohne Seite steht dann „Kniegelenk rechts in 2 Ebenen“.
- Diktiert der Arzt „Kniegelenk links.“ bei der Leistung „Knie re.“, bleibt der Titel heute „rechts“.

Mit Schalter „aus“ bleibt genau dieses Verhalten. So verlangt es der Nachtrag in Punkt 4 („identisch“).
Georgs „Nur das gilt“ wird erst mit der Stufe „diktat“ wahr. Das ist eine Zeile in `nur_befund_regeln.json` (`"rg": "diktat"`), braucht aber Georgs ausdrückliche Ansage.
Der Befund ist auf Karte #875 notiert.

## Teil 2
Eingereiht ist `kaiscribe-seitenregel-n1-einspielen` mit prio 5, Ressourcen ordi und automaten-vm, frühestens ab 21.12. 17:35. Das Einspielen ist erst ab 20:15 erlaubt.
Es gab keinen wartenden KaiScribe-Einspiel-Auftrag zum Bündeln. Die Einzelheiten stehen in `FOLGEJOB-KAISCRIBE-SEITENREGEL-N1-EINSPIELEN.md`.
Arbeitsdateien (Probe, Fall-Generator) liegen unter `~/cj/work/kaiscribe-seitenregel-n1/`.

**Rückweg:** Ein Satz genügt: `seitenregel.modus` auf „aus“ lassen bzw. zurückstellen, oder auf 3.35.73 zurücktauschen.

## Abschluss
Die Seiten-Regel ist fertig gebaut (Version 3.35.74), aber für Georg und Peter **ausgeschaltet**.
- Mit Schalter aus arbeitet KaiScribe genau wie heute. Alle 403 bisherigen Prüffälle sind unverändert grün, dazu 14 neue Fälle für die Regel.
- Eingebaut sind zwei Stufen: „nur die diktierte Seite zählt“ (Zwischenlösung) und die volle Regel 1–4. Bei der vollen Regel gibt es Hinweise nur im Schreibraum.
- Wichtig: KaiScribe nimmt die Seite heute **doch** aus der Leistung, wenn keine diktiert ist. Eine diktierte andere Seite ändert den Titel heute nicht.
  Die Zwischenlösung „nur das Diktat gilt“ greift erst, wenn Georg die Stufe „diktat“ freigibt.
- Eingespielt wird heute Abend ab 20:15 (eigener Folgeauftrag), nur wenn alles grün ist.
- Rückweg: Schalter aus lassen oder auf 3.35.73 zurück.
👉 Georg: sagen, ob für rg jetzt die Stufe „nur diktierte Seite“ gelten soll (Karte #875), bis 23.12.
