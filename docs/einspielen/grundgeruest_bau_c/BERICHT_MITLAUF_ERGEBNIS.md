# „Mithören“ der KI – Ergebnis für Georg (27.12.2026)

Die Frage war: Kann die KI wie Ursula und Jenny ein Diktat mithören und die Fehler finden?

**Empfehlung: nein**, keine gelben Stellen im Schreibraum. Die Entscheidung triffst du.

Am Befund wurde nichts geändert. Die KI hat im Hintergrund jedes KaiScribe-Diktat von dir, zu dem es eine vidierte
Fassung gab, ein zweites Mal gehört und mit dem ersten Mal verglichen. „Korrektur der Damen“ heißt: Unterschied zwischen
dem abgeschickten Text und der vidierten Endfassung.

## Zahlen

| | Mitlauf ab 12.12. | Vorlauf (ältere Diktate, 23.11.–03.12.) |
|---|---|---|
| Diktate | 3 | 60 |
| Korrekturen der Damen | 11 | 167 |
| davon hätte die KI bemerkt | 1 (9 %) | 6 (4 %) |
| davon auch als „ändert den Sinn“ markiert | 1 | 1 |
| richtig vorgeschlagen | 0 | 2 (1 %) |
| Stellen, die gelb geworden wären | 8 | 42 |
| davon Fehlalarm (dort hatten die Damen nichts geändert) | 7 | 41 |
| Kosten je Diktat | 1,0 US-Cent | 1,0 US-Cent |

Zusammen: Von 50 gelben Stellen wären 48 Fehlalarm gewesen. Von 178 Korrekturen hätte die KI 7 bemerkt (4 %).

## Was die Damen eigentlich ändern

| Art der Korrektur | Anzahl (alle 63 Diktate) | von der KI bemerkt | richtig vorgeschlagen |
|---|---|---|---|
| klingt oder schreibt sich ähnlich (mögliche Hörfehler) | 37 (21 %) | 2 | 1 |
| Inhalt oder Umformulierung | 141 (79 %) | 5 | 1 |

Die Einteilung macht das Programm nach der Ähnlichkeit der Wörter. Auch eine andere Wortendung zählt als „ähnlich“, die
echten Hörfehler sind also eher noch weniger als 37. Sehr lange Umbauten (mehr als 6 Wörter am Stück) sind gar nicht
mitgezählt.

Der größte Teil der Korrekturen ist damit nichts, was man durch nochmaliges Hören finden kann. Und auch bei den
möglichen Hörfehlern hat die KI nur 2 von 37 bemerkt.

## Warum der Mitlauf so wenige Diktate hat

- Seit 12.12. gab es nur 12 echte KaiScribe-Diktate von dir mit vidierter Fassung, alle vom 16. bis 18.12.
- Nur bei 5 davon lag auch der abgeschickte Text vor. Von diesen war bei 1 die Tonaufnahme nicht lesbar und bei 1 kam
  beim zweiten Hören nichts heraus. Bleiben 3.
- Nach dem 18.12. gab es in KaiScribe keine echten Diktate von dir mehr. Was über SpeechMagic diktiert wird, hört der
  Mitlauf nicht.

3 Diktate allein sagen nichts aus. Die Empfehlung stützt sich vor allem auf die 60 älteren Diktate. Die 3 neuen zeigen
in dieselbe Richtung.

## Warum auch kein „anders“

- Nur jene Stellen gelb zu machen, bei denen die KI die zweite Hörung für richtiger hält, hilft nicht: Das wären 17
  Stellen gewesen, davon 1 mit einer Korrektur der Damen.
- Länger messen lohnt nicht. Von 4 % auf einen brauchbaren Wert bringt das nichts.
- Mehr bringt das, was schon läuft: die Wortlautliste und deine persönliche Hörfehler-Liste.

## Lektor (der echte, seit 12.12. für dich eingeschaltet)

Seit 12.12. **0 Aufrufe, 0 $**. Der Lektor prüft nur Befunde, die KaiScribe selbst schreibt, und davon gab es keinen.
Der Schalter steht unverändert auf „ein“ (Deckel 40 $ im Monat). Ob er etwas taugt, ist damit noch offen.

## Technik

- Nachholen am 27.12.: ohne Fehler, keine neuen Fälle, 0 $. Er lief zweimal (09:02 und 09:04),
  beide Male mit gleichem Ergebnis.
- 13 der 14 Abendläufe stehen im Protokoll, der 19.12. fehlt. Es ging nichts verloren, weil jeder Lauf alles ab 12.12.
  neu durchsucht.
- VM-Zähler: chirp_fehler 0, maske_ohne_cas 0, kontext_ausgeblendet 0, deckel_aufgeschoben 0 (im Mitlauf; beim Vorlauf
  wurden 16 aufgeschoben und im zweiten Durchgang nachgeholt), wav_unlesbar 1, chirp_leer 1. Lektor-Fehler 0.
- Kosten Mitlauf ab 12.12.: 0,03 $. Vorlauf: 0,57 $.
- Der Abend-Cron läuft nicht mehr.
