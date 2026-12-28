# Wortlautliste: Diagnosen zusammenfassen, Kommentar, Auswahl, Grad und Seite (kaiscribe-wortlaut-zusammenfassen-n1)
Stand 27.12.2026. Gebaut und geprüft, **noch nicht in der Übung** (Einspielen = Folgeauftrag `kaiscribe-wortlaut-zusammenfassen-n1-einspielen`).

## Stand früher
Die neue Wortlautliste ist noch nicht in der Übung. Die erste Prüfung heute Nacht war rot, der Fehler lag im Test selbst, nicht in der Liste. Er ist behoben.
Die Prüfung läuft seit 1 Uhr neu und spielt bei Erfolg bis spätestens 5 Uhr von selbst ein. Danach kommt eine eigene Rückmeldung von mir, dann bitte die Seite neu laden.

## Ursachen
- Bestätigte Texte griffen nicht: `befund_texte`/`satz_bibliothek.klassifikation` rechnen je Satz. „A L3/L4, B L5/S1, C S1.“ war ein Satz und passte zu keiner Zeile; dazu standen im KI-Auftrag noch die alten Wortlaute. Jetzt zerlegt `befund_texte.auflisten` das Diktat vor beiden Wegen (auch ohne Satzzeichen), und der KI-Auftrag nennt die bestätigten Texte. Freie KI-Formulierungen derselben Aussage werden ersetzt.
- RH31 HWS: Die Kette schrieb „uncovertebrale Gelenksarthrose“ auf „Unkovertebralgelenksarthrose“ um, die KI nicht. Die Prüfung meldete „fehlt“, daher „repariert“ und der alte Satz samt Normalsatz.
- Nummer „1.“ statt „4.“ in „Formatiert“: Farbmarken um einzelne Nummern trennten die Liste (`web_app/src/berichtHtml.ts`). Den Übungs-Fehler betrifft nur die Web-Anzeige; die Ordi-Fassung zeigt den Text ohne diese Umwandlung.

## Regeln (Register)
texte-in-jedem-weg, texte-feste-woerter-kein-grad, texte-gleiche-namen, platten-nie-uneingeschraenkt, wortlaut-eine-zeile-je-diagnose, wortlaut-kombi-aus-einzelsaetzen, wortlaut-satz-je-grad, spina-bifida-occulta-beschreibung, symphyse-degenerativ-beschreibung, knie-gelenkerguss-lipohaemarthros, thorax-infiltrat-va, thorax-emphysem-jeder-grad, meyerding-aus-mm-immer, anzeige-nummern-wie-befund.

## Selbst entschieden
- Baastrup: Der Normalsatz zu den Dornfortsätzen wird zu „Ansonsten sind die Abgänge der Bogenwurzeln, die Dorn-, Quer- und Gelenkfortsätze ordnungsgemäß konfiguriert.“ (wie bei Spina bifida occulta).
- Streckhaltung/Streck-Keilhaltung: „Normale Lordose der HWS“ fällt daneben weg.
- Meyerding ohne diktierte Höhe: nur, wenn alle Wirbel denselben Grad ergeben. Ohne Geschlecht zählt das Mittel. „Listhese“ ohne Richtung bekommt keinen Grad.
- Beschreibung „vermehrte Sklerosierung … am Symphysenspalt“ allein diktiert: zwei Diagnosen möglich (Osteochondrosis pubis, degenerative Veränderungen), daher keine Diagnose daraus.
- Beim Prüfen gefunden und behoben: „Kein Morbus Baastrup.“ hätte ohne Satzzeichen-Schutz die Diagnose ergeben. Verneintes, Verdacht und „Zustand nach“ werden nie zerlegt.

## Prüfung
- Alle Soll-Fälle grün, Übungs-, Wortlaut-, Web-Tests, Typprüfung und Lint grün. KE-MEYERDING-4/-5/-GEGEN-2 mit Vermerk „Georg 27.12.2026“ geändert.
- Georgs echter Stand (frisch vom Server, nur lokal): 11 Einträge richtiggestellt bzw. ersetzt, 3 neu (Spina bifida occulta, Lipohämarthros, Infiltrat), die anderen Einträge unverändert; keine widersprüchlich bestätigte Diagnose.
- Nicht von hier: `test_untersuchungen_ruecklauf` („Vorschlags-IDs …“) ist auch auf dem alten Stand rot. `test_sm_waechter_absturz` war einmal unter Last rot, nicht wiederholt.
- Oberflächen-Tests der EXE nur in Stichprobe mit Python 3.14 gelaufen; vollständig in GitHub.

## Einspielen (Teil 2, 27.12.2026 abends)
- Version **3.35.108** (2f0094b) statt .107. Vor der Freigabe gefunden und behoben: bestätigte Texte zerrissen manche Diktatsätze, der Satz zu den Randkonturen stand doppelt; die Soll-Fälle laufen jetzt auch mit den Texten von rg.
- Browser-Probe „Alle Befunde“ am Mac, PC und Handy je 25/25 (Stand 9c769b4); Nummern in „Formatiert“ in 7 Fällen gleich wie im Befundtext. Echte KI mit RH1/3/8/11/31: 0,18 $.
- GitHub-Lauf „Tests“ zu 2f0094b grün, Windows-Bau grün, Release „Latest“ = 3.35.108.
- Trockenlauf des Belegs mit Georgs echtem Stand (21:39 geholt, seit 18:44 unverändert): RH1, RH3, RH8, RH11, RH31 wie Soll; 38 bestätigte Zeilen einzeln und im ganzen Diktat, 0 rot (4 weitere sind Klassifikationen mit eigenem Weg).
- Abgleich Eintrag für Eintrag: 11 geändert, 3 neu, 11 gleich, 21 Zeilen gleich; genau die erlaubten. Die alten Sätze von Erguss und Symphyse stehen im Verlauf.
- Sicherung: `rg.json.vor-3.35.108-20261227` am Übungsserver neben der Datei, dazu eine Kopie am Hetzner (nicht im Repo).
- Freigabe am Mac losgelöst gestartet um 21:32 (Log /tmp/freigabe-3.35.108.log), spielt nach 15 Minuten Ruhe selbst ein, Grenze 28.12. 05:00.
- **Fehler in der Kommentar-Auswertung behoben:** Die Kennung eines Kommentars ist eine lange Zahl. Die Sperre gegen Patientendaten hielt deshalb jeden Lauf auf. An die KI geht jetzt nur eine kurze Kennung, der Test prüft das. Betrifft nur den Lauf am Hetzner, keine neue Version nötig.
- Kommentar-Probe mit echter KI lokal in einer Kopie der Ablage: Antwort steht darunter, Text gilt unverändert, Probe gelöscht, Texte wie vorher. Keine Nachricht.
- Cron am Hetzner täglich 06:30: `~/cj/work/kaiscribe-wortlaut-kommentare/lauf.sh` (eigener Klon, zieht main nach; Ausgabe nur bei Fragen an telegram:-5447406641).

## Offen (Folgeauftrag kaiscribe-wortlaut-zusammenfassen-n1-einspielen-n2)
Ergebnis der Freigabe, Beleg an der laufenden Übung, Abgleich danach, Kommentar-Probe am Übungsserver, Lehrbuch-Status, Abschluss. Andere Einspielaufträge (z. B. Widerspruchssperre) erst danach.

## Einspielen (Teil 3, 28.12.2026, 00:45 bis 01:10)
- Erste Freigabe rot: 73 von 1024 Browser-Fällen ohne bestätigte Texte. Ursache im Testskript (`e2e_uebung_web.py`, Hülle ohne „ganzes Diktat“ hatte kein Feld `texte`), nicht im Programm. Ohne Browser und direkt im Übungsdienst kamen die Texte an.
- Nach der Korrektur 71/73 grün; 2 Schreibraum-Erwartungen (Gelenkerguss) auf die bestätigten Texte ergänzt (`soll_schreibplatz_texte`).
- Freigabe 3.35.108 um 01:02 am Mac neu gestartet (Stand 78e9aa9 = 2f0094b + Testkorrektur, Version unverändert; erstes Log: /tmp/freigabe-3.35.108-lauf1.log). Schritte 2 bis 7 übernimmt `…-einspielen-n3`.

## Einspiel-Abschluss n5 (28.12.2026, 13:10)
- Live 3.35.112 (enthält 3.35.111), Seite 200. 3.35.109 und .110 waren rot (Leerzeile im Ergebnis, TEP „Ansonsten“, Gerüst beim Öffnen ohne Sperre), 3.35.111 am VM-Gate; nichts davon eingespielt. 3.35.113 liegt auf main, Einspielen ist ein eigener Auftrag.
- Live-Beleg: 18 Abweichungen (lokal mit neuerem Stand 21). Mit dem Textstand von 10:30 sind es 0 (38 Einträge), die Abweichungen stammen also aus Georgs 95 neuen Texten von heute. Kein Rückweg. Ein Teil sind echte Fehler (Karte #973), ein Teil Lücken des Belegs (Zeilen ohne eigenen Beschreibungstext).
- Sperre an der laufenden Fassung ohne KI: HWS, LWS, Fraktur, Arthrose, unbekannte Diagnose ohne widersprechenden Normalsatz.
- Abgleich gegen die Sicherung vor 3.35.112 (gleich der vor 3.35.108; eine vor 3.35.111 gibt es nicht): 11 geändert, 3 neu, nichts fehlt.
- Kommentar-Probe zuerst rot: Ablege-Befehl länger als die Windows-Grenze, scheiterte still. Behoben (0ce0b19, in Stücken, mit Test), Probe grün, Cron-Klon nachgezogen. Die Cron-Zeile bleibt.
- Lehrbuch: fünf Einträge auf aktiv. /tmp/wlz108 bis wlz111 am Mac entfernt.

## Abschluss
Seit heute 10:51 in der Übung (Seite neu laden): Wortlautliste und Widerspruchssperre, für alle Untersuchungen außer Mammographie und Knochendichte.
Geprüft: 54.021 Paare und 642 Diktate ohne Widerspruch. Die Liste hat 519 Zeilen, 101 davon sind erledigt (Stand 13:01).
Bestätigte Texte fehlten früher, weil mehrere Diagnosen in einem Satz nicht zerlegt wurden.
Kommentare werden täglich um 06:30 beantwortet, ein Vorschlag gilt erst mit „Passt“. Ein Fehler, der die Antworten verschluckt hätte, ist behoben.
Noch offen: Einige heute neu bestätigte Texte greifen noch nicht, z. B. bei Symphyse und Anterolisthese (der Satz steht dort doppelt). Das ist als eigene Aufgabe notiert, bitte solche Befunde kurz gegenlesen.
