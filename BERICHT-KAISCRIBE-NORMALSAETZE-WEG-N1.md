# Normalsätze bleiben stehen, wenn ihnen nichts widerspricht (v3.35.129, kaiscribe-normalsaetze-weg-n1, 31.12.2026)

Auftrag: Peter, Karte #985. Am Stand 3.35.128 nachgestellt, alle drei Fehler waren noch da.

## Ursache und Lösung
| Fall | Ursache | Jetzt |
|---|---|---|
| Mamma-Sonographie: „solide“ fiel weg | Als solider Herd zählte schon das Wort „Herdbefunde“ in einem verneinten Satz hinter „Sonographie:“ und das Wort „Karzinom“ in „Zustand nach Mammakarzinom“ | Gekürzt wird nur, wenn ein Herd oder eine Zyste wirklich beschrieben ist. Verneinung, Vorgeschichte und Familienanamnese zählen nicht. „Kein Nachweis weiterer solider oder zystischer Läsionen“ bleibt ganz. |
| Thorax: Zwerchfellsatz fiel weg | Der Knochenbefund widersprach jedem Satz mit „scharf begrenzt“ | Sätze zu Zwerchfell, Herz und Mediastinum fallen nicht mehr wegen eines Knochenbefundes. Bei Zwerchfellhochstand oder Phrenikusparese fällt der Zwerchfellsatz. |
| LWS mit Funktionsaufnahmen | „Osteochondrose“ widersprach dem Bandscheibenfächer; jede Listhese galt als Befund der Bewegung | Osteochondrose oder Listhese ohne Zunahme in der Bewegung lässt „Regelrechte Ausbiegung“, „Bandscheibenfächer“ und „Bewegungsdiagramm: Normal.“ stehen. Die Listhese steht im Hauptabsatz. |

**Unverändert (e1a4012, c534655):** Bei auffälliger Funktionsaufnahme (Instabilität, Zunahme in Ante-/Retroflexion, eingeschränkte Beweglichkeit) fallen die Normalzeilen wie bisher weg.
Beleg für die LWS: In Befunden von Georg Riegler aus 11/2026 stehen die drei Zeilen neben Osteochondrose und Versatz.

Gilt für rg und kp; der Mamma-Teil nur für rg (kp schreibt Mammographien im Kompakt-Weg).

## Geprüft (nur erfundene Diktate im Repo)
- 15 neue Soll-Fälle `NW-…` samt Gegenproben, drei neue Regeln `nw-…`.
- 1599 von 1599 Soll-Fällen grün, 960 von 960 mit den bestätigten Texten der Übung, 645 von 645 in der Web-Fassung, Widerspruchs-Matrix EXE = Web.
- Sieben alte Soll-Fälle bewusst geändert, je mit Vermerk: viermal Leerzeile oder Reihenfolge (RH20-LAUFSATZ-NUMMERIERT, A2512-RH11, A2512-RH11-PUNKT, A2512-LWSF), zweimal bleibt ein Normalsatz (A2512-RH11-NORM, KP-RBFRACTURE-POSITIV), einmal steht die eingeschränkte Bewegung in der Zeile „Bewegungsdiagramm:“ (GANZ-RH11).
- Alle Offline-Tests gelaufen. Rot nur `test_ibl_altfall` und `test_untersuchungen_ruecklauf`, beide schon vorher auf main.

## Grenzen
- HWS: nicht geändert. Dort fällt der Bandscheibenfächer bei Osteochondrose weiter weg, siehe Frage an Georg.
- kp: „Keine pathologischen Ventral- oder Dorsalverlagerungen“ bleibt neben einer Listhese stehen. Das war schon vorher so.

## Frage an Georg
Soll das auch bei der HWS mit Funktionsaufnahmen gelten, also „Bandscheibenfächer“ und „Bewegungsdiagramm: Normal“ neben Osteochondrose oder Listhese stehen bleiben?
Dazu gibt es Karte #999.

## Stand 31.12.2026, 16:15
- 3.35.129 ist freigegeben (15:49): 1599/1599 Soll-Fälle, 1107/1107 Browser-Fälle, Abgleich auf der VM 1035/1035. Beleg im Zweig `freigabe-3.35.129`. Windows-UI-Test und CI grün.
- In der Übung live seit 16:02. Rückweg dort: 3.35.128.
- Am Live-Stand nachgerechnet: die 15 neuen Fälle stimmen, und in den vier gemeldeten Übungsfällen (20261201 RH72, 20261124 RH154, 20261223 RH3 und RH11) steht der Normalsatz wieder; mit 3.35.128 fehlte er.
- Ordi: Nachtrag beim Tausch am 04.01. ab 17:35 (`kaiscribe-ws-regionswort-ergebnis-n1-tausch`), Reserve 05.01. (`kaiscribe-schluckakt-frei-n1-ordi`). Zeitplan und Versionswahl unverändert.
- Nebenbefund, schon vorher so: Bei „Mediastinalverbreiterung“ bleibt „Das Mediastinum normweit“ stehen. Karte #1000, hier nicht geändert.

## Abschluss
Alle drei gemeldeten Fehler sind behoben, seit heute 16:02 in der KaiScribe-Übung. In der Ordi kommt es beim geplanten Tausch am 04.01. ab 17:35 mit (Reserve 05.01.).
- Mamma-Ultraschall: „solide“ fällt nur noch weg, wenn wirklich ein Herd beschrieben ist.
- Thorax: Der Zwerchfellsatz bleibt neben Spondylosis oder Rippenfraktur stehen. Bei Zwerchfellhochstand fällt er weg.
- LWS mit Funktionsaufnahmen: Bei Osteochondrose oder Listhese bleiben Ausbiegung, Bandscheibenfächer und „Bewegungsdiagramm: Normal“ stehen. Ist die Beweglichkeit auffällig, fallen normale Bewegungssätze wie bisher weg.
Frage an Georg: Soll das bei der HWS mit Funktionsaufnahmen genauso gelten? Dort ist nichts geändert.
Noch offen: Bei „Mediastinalverbreiterung“ bleibt „Das Mediastinum normweit“ fälschlich stehen. Das war schon vorher so, bitte bis dahin selbst streichen.
