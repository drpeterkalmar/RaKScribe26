# Wortlautliste: Diagnosen zusammenfassen, Kommentar, Auswahl, Grad und Seite (kaiscribe-wortlaut-zusammenfassen-n1)
Stand 27.12.2026. Gebaut und geprüft, **noch nicht in der Übung** (Einspielen = Folgeauftrag `kaiscribe-wortlaut-zusammenfassen-n1-einspielen`).

## Abschluss
Alles aus deinen Nachrichten bis 19:51 ist gebaut, aber noch nicht in der Übung. Das Einspielen ist ein eigener Schritt; du bekommst Bescheid, dann bitte die Seite neu laden.
Die Liste hat danach 519 statt 640 Zeilen, 36 davon sind erledigt.
Warum deine Texte fehlten: Standen mehrere Diagnosen in einem Satz, wurde der Satz nicht zerlegt. Von 21 geprüften Texten griffen so 18 nicht, jetzt greifen alle.
Neu nach Antippen einer Zeile: Kommentar an Hermes, weitere Beschreibungen, Grad und Seite. Das Suchfeld ist oben.
Spina bifida occulta, Baastrup, Symphyse, Kniegelenkserguss, Infiltrat und Emphysem haben deine Sätze. 9 mm L5/S1 bei einer Frau ergibt Meyerding Grad II.
Bitte gegenprüfen: „Morbus Baastrup L1 bis S1“, „Osteochondrose C3 bis C5“, „Anterolisthese L5/S1 um 9 mm“.
Noch offen: Antworten auf deine Kommentare kommen erst nach dem Einspielen, einmal täglich.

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

## Offen für den Folgeauftrag
Browser-Probe PC und Handy (in dieser Spur nicht erlaubt), echte KI mit RH1/RH11/RH31, Freigabe, Einspielen, Beleg, täglicher Lauf `tools/wortlaut/kommentare.py` am Server samt Probezeile, Lehrbuch-Status.
