# Bericht kaiscribe-sonnet56-n1 (Teil 1, Hetzner, 21./22.12.2026)

**Stand: 3.35.76 mit Sonnet 5.6 (low) und Lektor Opus 5.6 (medium) ist gebaut und auf main, aber NICHT eingespielt.**
Auf X: läuft unverändert 3.35.75 mit 5.5. Freigabe (Browser, VM) und Tausch macht `kaiscribe-sonnet56-n1-einspielen` am Mac.

## Geändert
- **Modell an einer Stelle:** `source_code/llm_anbieter.py` (EXE, Lektor, Werkzeuge) und `web_app/src/llmAnbieter.ts` (Browser);
  `tests/offline/test_modelle_gleich.py` hält beide gleich. Die Denk-Einstellung folgt dem Modellnamen: 5.6 bekommt
  `adaptive` + `effort low`, 5.5 bleibt wie bisher. 5.6 lehnt „Denken aus“ mit HTTP 400 ab.
- **Preise 5.6 sind eine Annahme** und im Code so gekennzeichnet.
- **Prompt** (`2026-12-21-diagnose-wortlaut`): Diagnose-Namen wörtlich (Retropatellararthrose, Discopathiezeichen; Georgs
  „patellofemorale Arthrose“ → Femoropatellararthrose bleibt). Bei Fraktur entfallen nur Normalsätze des gebrochenen Knochens, der
  AC-Satz bleibt. Konvexität und Skoliose sind zwei Ergebnispunkte; nach einem Wirbelversatz „Die übrigen LWK/HWK …“.
  Drei neue Register-Regeln: `diagnose-name-woertlich`, `fraktur-normalsatz-bleibt`, `konvexitaet-skoliose-versatz`.

## Messung (Konto B, erfundene Diktate, 4,31 $)
| | Sonnet 5.5 | Sonnet 5.6 low |
|---|---|---|
| 20 Testdiktate, Antwortzeit Median / längste | 2,2 s / 3,7 s | 6,9 s / 11,9 s |
| Kosten je Befund (5.6 mit Preis-Annahme) | ~1,9 ct | ~2,7 ct |
| Treue-Prüfung | 74/88 | 74/88 |
| fehlender Inhalt / verworfen / Fehler | 0 / 0 / 0 | 0 / 0 / 0 |
| Beschreibungs-Schritt im Nur-Befund-Weg, 16 Fälle | 0 rot | 0 rot |

- Die 20 Diktate liefen **vor** den letzten zwei Prompt-Ergänzungen (Konvexität/Versatz, Kortikalis-Satz). Danach wurden nur die
  betroffenen Fälle wiederholt: HWS 3/3, LWS 3/3, Schulterfraktur 5/5.
- Drei bekannte Fälle je 5× mit 5.6: Retropatellararthrose, Discopathiezeichen, AC-Satz je 5/5. In den Wiederholungen Median 9–11 s,
  längste 12,9 s. Die Frist von 45 s reicht und bleibt.
- Rückweg 5.5 mit neuem Code und neuem Prompt live geprüft: 16 Fälle, 0 rot.
- Widerspruchs-Prüfung: 5.6 und 5.5 gleich (EXE 7/8, Web 8/8). Der eine Fall (Fersensporn/Calcaneus) war schon vorher rot.
- Lektor Opus 5.6, 8 Aufrufe: 0 Ausfälle, Median 12,5 s, p90 23,1 s (5.5 früher 4,9 / 10,2 s), 1,48 ct je Aufruf. Er läuft im
  Hintergrund mit 90 s Frist. Längere Laufzeit heißt: öfter noch nicht fertig, wenn der Befund sofort abgeschlossen wird.

## Tests
- 152 Offline-Tests und Web-Tests: kein neues Rot. Auf dem Vorstand 164d627 ebenso rot: test_ibl_altfall, test_ibl_nur_auffaellig,
  test_testkosten (2), test_uebung (SPERRE), test_untersuchungen_ruecklauf, befund_regeln (georg_2311). Web detect, ki_maske,
  druckansicht und misheard_hint brauchen ein Argument und laufen über die Python-Gates. Regel-Register: 0 Fehler.
- EXE-Bau Lauf 50919390834 grün, SHA256 `ffae9d26…11fe`. Windows-UI-Test Lauf 50919702678: grün.
- Der GitHub-Lauf „Tests“ ist rot, auf main schon seit 3.35.74.
- **Nicht gelaufen:** ganze Live-Suite (Kostengrenze), tsc/Vite-Build, Browser- und VM-Gate, Freigabe.

## Für das Einspielen wichtig
- In der config.ini auf X: steht 5.5 fest. Erst EXE tauschen, dann diese Zeile auskommentieren, nicht auf 5.6 setzen: so bekommt eine
  zurückgetauschte alte EXE nie 5.6.
- Der Lektor ist bei rg eingeschaltet, bei kp aus. Das bleibt so.
- Der tägliche Nur-Befund-Weg von rg und kp ist fest programmiert, das Modell arbeitet dort nur im Beschreibungs-Schritt.
  Die längere Antwortzeit trifft daher nur Befunde mit diesem Schritt.
- `bruecke/ki_format.py` (ris-mods) steht im Standard noch auf 5.5, ist laut den letzten Berichten aber auf X: abgeschaltet
  (`ki_format_aus.txt`). Nicht umgebaut.

## Abschluss
Peter, KaiScribe läuft noch nicht auf 5.6: Die neue Version ist fertig gebaut, die Freigabe mit Browser- und Ordi-Test läuft als eigener Auftrag am Mac.
Eingespielt wird nur, wenn dort alles grün ist, und nur außerhalb der Ordi-Zeit. Bis dahin bleibt in der Ordi alles auf 5.5.
Wartezeit auf die KI im Test: bisher rund 2 Sekunden, mit 5.6 rund 7, höchstens 13. Der Lektor braucht rund 12 statt 5 Sekunden, läuft aber im Hintergrund.
Inhaltlich ist 5.6 im Test gleich gut. Retropatellararthrose, Discopathiezeichen und der AC-Gelenk-Satz kamen in allen Wiederholungen richtig.
Zurück auf 5.5 geht ohne neue Version.
