# Nervensonographie: jede Seite für sich, jeder Satz an seinen Ort (v3.35.130, kaiscribe-nerven-diagnose-n2, 31.12.2026)

Auftrag: Georg Riegler, 31.12.2026, vier korrigierte Übungsfälle (RH1 bis RH4 vom 27.09.). Gilt nur in der Übung. Der Ordi-Tausch am 04.01.2027 und dessen Version sind nicht berührt.

## Was jetzt gilt
| Regel | Umsetzung |
|---|---|
| Seiten trennen | Ein beidseitiges Diktat wird zuerst in einzelne Aussagen mit Seite zerlegt, auch ohne Satzzeichen und mit weggelassenem Hauptwort („sowie geringgradig links“). Danach entstehen Befund und Ergebnis je Seite. Ist keine Seite erkennbar, steht ein Prüfhinweis außerhalb des Befunds. |
| Karpalkanal | Druckläsion, Motilität, Struktur, Tendovaginitis und Thenarast stehen im Absatz Karpalkanal, der Pronator-Satz beim Oberarm. |
| Nur Beschreibung | Thenarast, Nervenmotilität und faszikuläre Struktur stehen nie im Ergebnis. |
| Atrophie, Tendovaginitis | Der Normalsatz fällt weg, der diktierte Befund steht im Befund und im Ergebnis. Unbeteiligte Muskeln behalten ihren Normalsatz, „seitensymmetrisch“ entfällt auf beiden Seiten. |
| Luxation des N. ulnaris | Zählt als Schnappen: kein „Kein Nachweis eines Schnappens“. Sie steht als eigener Punkt nach dem Sulcus-nervi-ulnaris-Syndrom im Ergebnis. Bei verneinter Luxation bleibt der Normalsatz. |
| Loge de Guyon | Das Maß steht im Satz zur Loge, mit Normwert < 6 mm². Ab 6 mm² entfallen „normal“ und „unauffällig“, eine Diagnose wird nicht abgeleitet. „Losregion“ und Ähnliches gelten nur beim N. ulnaris als Loge de Guyon. |
| Maße | Jedes Maß bleibt bei dem Ort, bei dem es diktiert ist. |
| Selbstkorrektur | „Korrigiere …“, „Korrektur …“, „nein, …“ ersetzt den passenden Teil der vorigen Aussage und wird nie geschrieben. Das gilt für alle Untersuchungen. Passt es nicht eindeutig, kommt ein Prüfhinweis. |
| Endkontrolle | Fehlt eine krankhafte Aussage im Befund oder im Ergebnis ihrer Seite, kommt ein Prüfhinweis. |

## Die vier Fälle
Gerechnet mit der gebuchten Untersuchung aus der Übung (allgemeiner Nervenultraschall ohne Seite) und dem Stand der Wortlautliste vom 31.12., ohne KI-Aufruf.

| Fall | Vorher | Jetzt |
|---|---|---|
| RH1 | Thenarast im Ergebnis, links ein Satzrest, Druckläsion vor dem Pronator-Satz | rechts zwei Punkte, links „Kein Nachweis eines Karpaltunnelsyndroms links.“ |
| RH2 | alles rechts, links leer | jede Seite mit eigenem Befund und Ergebnis |
| RH3 | Schnapp-Satz neben der Luxation, Maß der Loge nicht im Satz zur Loge | Schnapp-Satz weg, Luxation als Punkt 2, Loge mit 5 mm² und Normwert |
| RH4 | Struktur, Motilität und „Korrigiere …“ im Ergebnis, Atrophie verloren | drei Punkte: Karpaltunnelsyndrom, Atrophie, Tendovaginitis |

Alle vier ohne Prüfhinweis und im geforderten Soll.

## Geprüft (im Repo nur erfundene Diktate)
- 30 neue Soll-Fälle `NA-…` samt Gegenproben, neun neue Regeln `na-…`, neuer Test `test_nerv_aussagen`.
- 21 ältere Soll-Fälle `ND-…` bewusst geändert, je mit Vermerk: Pronator-Satz beim Oberarm, kein „ansonsten“ ohne Befund an der Stelle, Thenarast nicht mehr im Ergebnis, Luxation als eigener Punkt.
- 1629 von 1629 Soll-Fällen grün, 960 von 960 mit den bestätigten Texten.
- Widerspruchssperre voll in allen sechs Teilen grün. Sie hielt eine Atrophie des Thenars und den Normalsatz zu den Lumbrikalmuskeln für einen Widerspruch; berichtigt, es sind verschiedene Muskeln.
- Alle Offline-Tests gelaufen, dazu der lange Test der EXE-Kette. Rot nur `test_ibl_altfall` und `test_untersuchungen_ruecklauf`, beide schon vorher auf main. `test_uebung_paritaet` und die Browser-Prüfung laufen am Mac mit der Freigabe.

## Grenzen
- Mit der Tonspur wurde nicht verglichen, geprüft wurde am erkannten Diktattext.
- Diktiert Georg in der Übung einen Nervenfall eines anderen Arztes, hängt hinter den richtigen Abschnitten zusätzlich ein allgemeiner Normalabschnitt „Hochauflösende Nervensonographie“. Das war schon vorher so und ist an kaiscribe-nerven-diagnose-n3 übergeben.
- Andere Nerven (N. radialis usw.) und der Zustand nach CTS-Release sind Auftrag kaiscribe-nerven-diagnose-n3.

## Abschluss
Beim Nervenschall wird jede Seite für sich gebaut. Thenarast, Motilität und Faserstruktur stehen nur mehr in der Beschreibung.
RH1: Druckläsion jetzt beim Karpalkanal, links steht „Kein Nachweis eines Karpaltunnelsyndroms links“. RH2: rechts und links haben je eigenen Befund und eigenes Ergebnis, vorher war links leer.
RH3: Schnapp-Satz weg, Luxation als Punkt 2 im Ergebnis, Loge de Guyon mit 5 mm² und Normwert. RH4: Atrophie und Tendovaginitis stehen im Ergebnis, „Korrigiere …“ wird ausgeführt und nicht mehr geschrieben.
Alle vier Fälle stimmen in der Nachrechnung.
Noch nicht in der Übung: Das Einspielen ist als eigener Auftrag eingereiht und startet erst, wenn du 15 Minuten nichts eingibst.
Offen: RH7 bis RH9 und die anderen Nerven kommen im nächsten Auftrag.
