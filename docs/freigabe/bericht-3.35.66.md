# Freigabe 3.35.66 – Kurzbericht (Job kaiscribe-freigabe-3-35-66-mac, Sa 19.12.2026)

**Ergebnis: 3.35.66 NICHT freigegeben.** Ein einziger Browser-Fall ist rot (242/243). Ursache: ein Fehler in der
Anonymisierung der Übungsanzeige, nicht in der EXE. Der Fix liegt auf main. Er ändert den geprüften Code der Übung, deshalb
braucht es eine neue Version (3.35.67) mit eigenem Beleg. Es gab keinen Tausch, wie im Auftrag vorgesehen.

## Lauf
- Stand: main ebc841f. Der Code ist gleich wie Tag 3.35.66 (dd5658e); main hat danach nur Doku-Commits.
- `freigabe.py pruefen` mit Python 3.14, 12:25–13:10. Ein Browser, nacheinander, stumm (`--mute-audio`).
- Soll-Fälle EXE-Kette **276/276** · Diagnose→Beschreibung grün · Fähigkeiten-Parität grün · Qualitäts-Gate grün ·
  Browser-Probe Übung grün · Nur-Befund-Aufnahme grün · VM-Gate grün (1007/1007 Fälle, Öffnen 2032/2032, Soll 276/276).
- **Browser-Soll 242/243.** Rot ist nur `NB-N10-SCHULTER-VORLAGE` (RH254, neu seit n10).
- Beleg: `docs/freigabe/3.35.66.json` + `.md` (rot, Grund „Browser-Probe Soll rot“). `freigabe.py ok 3.35.66 --commit 3.35.66`
  → rc 1 „Beleg rot“. So soll es sein: Die Tausch-Kette tauscht 3.35.66 nicht.

## Ursache
Die Übung zeigt in der Variante „anonym“ alle Texte durch `anzeige_maske()` (tools/uebung/uebung_kern.py). Diese Funktion nutzt
die KaiFormat-Maske `source_code/ki_maske.py`. Deren Adress-Muster liest „… einer Rissbildung. 11 mm …“ als Straße mit
Hausnummer: Das Wortende „g.“ gilt dort als Kürzel für Gasse, die 11 als Hausnummer. Im Browser stand deshalb
„… einer [Adresse] mm messende …“. Die EXE-Kette ist = Soll, denn dort wird der Platzhalter nach der KI-Antwort
zurückgesetzt.

## Fix (auf main)
- `tools/uebung/uebung_kern.py`: Folgt einem Adress-Platzhalter eine Maßeinheit oder Dezimalstelle (mm, cm, x, °, %, Wochen …),
  zeigt die Übung den Originaltext. Das gilt nicht, wenn darin ein bekannter Name steckt.
- `ki_maske.py` bleibt unverändert. Die Datei ist wortgleich mit ris-mods/bruecke und hat einen Web-Zwilling
  (`test_llm_anbieter`, `test_ki_maske_web`). Für die KI ist das zu viele Maskieren ungefährlich, weil der Platzhalter zurückgesetzt wird.
- Test: `tests/offline/test_uebung.py` prüft jetzt 4 Messwert-Sätze (bleiben stehen) und 5 Adressen (werden maskiert).
  Ergebnis: FEHLER 0.
- Browser-Nachtest mit Fix (`e2e_uebung_web.py --soll`): **243/243 grün**, auch NB-N10-SCHULTER-VORLAGE.

## Weiter
- Folgejob `kaiscribe-3-35-67-maskenfix-einspielen` baut 3.35.67 (= 3.35.66 + Masken-Fix), lässt den Windows-UI-Test der EXE
  laufen und erzeugt den Freigabe-Beleg 3.35.67.
- Nachtrag an `kaiscribe-3-35-59-tausch-wiederholen-10`: 3.35.66 nicht tauschen. Neues Ziel ist 3.35.67, sobald
  `docs/freigabe/3.35.67.json` grün ist und der UI-Test grün ist.

## Abschluss
KaiScribe 3.35.66 ist nicht freigegeben. Es wird deshalb nicht getauscht.
- Fast alles war grün: 276/276 Soll-Fälle, VM-Abgleich 1007/1007, Browser 242 von 243.
- Rot war nur ein Schulter-Fall in der Übung. Die Anonymisierung hielt „Rissbildung. 11 mm“ für eine Adresse und zeigte „[Adresse] mm“.
  Die EXE selbst schreibt den Text richtig.
- Den Fehler habe ich behoben und auf main gestellt. Mit dem Fix ist der Browser-Test 243/243 grün.
- Weil sich der geprüfte Code geändert hat, kommt eine neue Version 3.35.67. Ein Folgejob baut sie, testet sie und erzeugt den Beleg.
- Die Tausch-Kette wartet auf 3.35.67 und tauscht bis dahin nichts. X: bleibt auf 3.35.56.
