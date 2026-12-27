# Wortlaut-Training einspielen (26.12.2026)

**Stand (nachgesehen 27.12.2026, 09:07): auf main seit 3.35.99 und seit 27.12., 07:03 in der Übung (3.35.100).**
Die erste Freigabe (02:06) war rot: 5 veraltete Vergleichstexte und das Browser-Prüfwerkzeug, nicht das Programm
(behoben mit 2eb4f38 und 258d4df). Zweiter Lauf grün um 06:39 (1.055/1.055 Soll-Fälle, 927/927 im Browser),
„EINSPIELEN FERTIG rc=0“ um 07:05. Ordi-Tausch: die wartenden Tausch-Aufträge.
Die 10 damals nicht übernommenen Zeilen sind inzwischen auf main (3.35.102, `kaiscribe-wortlaut-zehn-saetze-n1`);
dieser Auftrag prüft und spielt sie selbst ein. Der Abschnitt „Nicht übernommen“ und der Abschluss unten sind Stand 26.12.

## Übernommen
7 neue Zeilen aktiv (zusammen mit den 3 vom 25.12. sind es 10).

## Nicht übernommen (in `georg_wortlaute.json` inaktiv, mit Grund)
- Kette gibt den bestätigten Wortlaut nicht wieder: Pankreas, Femoropatellararthrose, Harnblase, Gonarthrose,
  Beckenschiefstand, Fersensporn.
- Hallux valgus: behält den Gelenkwinkel-Satz, den Georgs Regel vom 15.12. streicht (Fähigkeiten-Test rot).
- Hüft-TEP: „Liegende Hüfttotalendoprothese“ widerspricht Soll-Fall HF-RG-HUEFTE-HTB.
- Facettengelenksarthrose: gesprochene Anweisung „Übernimm hier …“ stand als Befundsatz drin (Karte #956).
- Intima-Media 6 mm mit Ergebnis „Unauffällig“: medizinisch fraglich (vermutlich 0,6 mm).

## Hörfehler
„keiner → kleiner“ (2×) war schon in der Liste. „gradige/gradiger“ ist nur die Trennung „mäßig gradige“,
„geringgradiger“ wurde richtig gehört und von Georg bewusst geändert.

## Prüfungen
Soll-Fälle 900/900; die Sammelzeilen „Normalsatz widerspricht Diagnose = 8“ und „Ergebnis-Punkt ohne Nummer = 1“
sind rot wie ohne diese Änderung. `test_ibl_altfall` und `test_untersuchungen_ruecklauf` waren auch ohne sie rot.
Windows-UI-Test 3.35.99 grün. Der rote GitHub-Testlauf zu 3.35.99 war LB3-NORMALSAETZE-BELEGT-1
(gelerntes-einbauen-n3, dort mit 0b23c9b gekennzeichnet).

## Abschluss
Georgs Training: 20 Zeilen bestätigt, davon gestern 3 und heute 7 neu als feste Regel übernommen.
10 sind noch nicht übernommen.
6 davon gibt das Programm noch nicht wortgleich wieder: Pankreas, Kniescheibenarthrose, Harnblase, Kniearthrose, Beckenschiefstand, Fersensporn.
👉 Georg, bei Gelegenheit: Hallux valgus – Gelenkwinkel-Satz doch behalten? Hüft-TEP – „Liegende Prothese“ oder „Status post“ im Befund? Intima-Media – 0,6 statt 6 mm?
Bei den Facettengelenken stand „Übernimm hier die Beschreibung“ im Text, bitte neu diktieren.
In Übung und Ordi ist es noch nicht: die Prüfung läuft, die Übung folgt danach automatisch, Kontrolle am Vormittag.
