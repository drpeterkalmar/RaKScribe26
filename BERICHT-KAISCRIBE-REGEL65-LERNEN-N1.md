# KaiScribe: Regel 65, Lernvorschlag W50, Mischen HIPPO/KOALA (n1, 24.12.2026)

## Abschluss
- Vergleichssatz („unverändert zur Voruntersuchung“): behoben und seit heute Mittag mit KaiScribe 3.35.80 im Einsatz. Der Satz steht an erster Stelle ohne Nummer, die übrigen Punkte zählen ab 1. Alle Regel-Tests sind grün, der Fall mit mehreren Punkten wird jetzt mitgeprüft.
- Lernvorschlag Woche 50: abgelehnt. Er wollte „Verglichen mit <Datum> unverändert“ bei Mammographien streichen. Dieser Satz kommt absichtlich aus dem Vorbefund, und nur 2 Briefe sprachen dafür.
- Zusammenführen von Bild-KI und IB Lab bei Hüfte und Knie: läuft. Vom 18. bis 23.12. wurden 39 echte Befunde zusammengeführt, keiner enthält eine doppelte Zeile. Widersprüche stehen als Warnzeile oben.
- Am Programm wurde nichts geändert, es gibt keine neue Version. Alle drei Karten sind zu.

## #887 Fall 65
Gelöst durch 0cd7c7d (kanban-kleinbau-n1), enthalten in 3.35.80 (Freigabe 5374497). Echte Befunde mit Vergleich („Zunahme des Ergusses …“) bleiben nummeriert.
Neu hier: Fixture „65 Verlauf bei mehreren Punkten“ (PY + TS, auch zweimal gleich). Nur Test, kein Produktcode.

## #758 Lernvorschlag 2026-W50: Nein
Vorschlag `b|verglich unveränd`. Der Satz wird fest gesetzt (`source_code/maske.py`, `vergleich()`; Register `vorbefund-datum`, `vorbefund-mammo-uebernahme`), eine Prompt-Regel hätte also keine Wirkung. Beleg nur 2 Briefe von 2 Ärzten, beide ganz von Hand überarbeitet; Gegenbeispiel 23.11. behielt einen solchen Satz. Die Lern-Datenbank wurde nur gelesen, der Vorschlag steht dort weiter auf „neu“.

## #846 Mischen (auto)
- Wächter auf X: alle vier 3.35.79/3.35.80, also über der Schwelle 3.35.49.
- Senf-Ablage auf X: (nur gelesen): `ibl_gemischt` 18.12. 5, 21.12. 13, 22.12. 12, 23.12. 9 = 39; je Eintrag 0 bis 2 ⚠-Zeilen, 0 doppelte Zeilen. HIPPO, KOALA und beides zusammen kommen vor.
- RH 34 / RH 104: über Soll-Fälle, nicht an den alten Ablagen selbst. `RH34-KP-IBL-KOALA`, `RH34-KP-IBL-KOALA-NUR-SENF`, `KP-HIPPO-SENF-UNAUFFAELLIG`, `KP-HIPPO-OHNE-BAUSTEIN` stehen im Freigabe-Beleg 3.35.80 (EXE-Kette 449/449, Browser 341/341). `tests/offline/test_senf_becken_ibl_mischen.py`: alle grün.
- Leseskript: `~/cj/work/kaiscribe-regel65-lernen-n1/vm/misch.py`.
