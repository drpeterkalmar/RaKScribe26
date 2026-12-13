# Bericht untersuchungen-liste-regionen-n4 (13.12.2026)

Sheet: https://docs.google.com/spreadsheets/d/1_NywGoLkcGtgp0r5H8QRK_pRiYiByNFf0Z-e8X2K2AQ (Ordner Standardbefunde).

## Was gebaut ist
- Je Modalität ein Blatt (Röntgen, Ultraschall, Mammographie, DEXA, DVT, Durchleuchtung-Funktion, Infiltration-Intervention, MRT, CT),
  EINE Zeile je Standardbefund, Regionen von Kopf bis Fuß (Röntgen: Schädel → HWS → Schulter/Arm/Hand → Thorax/Abdomen → BWS/LWS/Becken/ISG →
  Hüfte → Knie → Unterschenkel/Fuß → Ganzbein/Gesamte WS; Sono: Hals/SD, Mamma, Abdomen, Unterbauch, Weichteile, Gelenke, Gefäße, Nerven),
  darin häufigste zuerst. Kopfzeile + drei Spalten fixiert, Filter an, Region-Blöcke farbig mit Linie.
- Spalten wie im Brief; Ähnlich/doppelt mit Titel + Text und rotem Wortvergleich wie n3.
- Blätter-Reihenfolge: Erklärung → Modalitäten → (Kurzliste Georg, falls vorhanden) → Vorlagen → Regeln → Untersuchungen (alt, unverändert).
- ruecklauf.py liest die Modalitäts-Blätter über Kopfzeile + Spalte „Schlüssel“: Vorschlag + „ok“ → neue Vorlage + Zuordnung aller Kürzel + Soll-Fall-Gerüst;
  „ändern“ → Normaltext ersetzen. Test 31 Prüfungen grün, Trockentest an 2 echten Zeilen grün. Nichts eingespielt.

## Zahlen
| Modalität | vorhandene Standardbefunde | neue Vorschläge |
|---|---|---|
| Röntgen | 66 | 10 |
| Ultraschall | 33 | 10 |
| Mammographie | 1 | 0 |
| DEXA | 1 | 1 |
| DVT | 2 | 1 |
| Durchleuchtung/Funktion | 10 | 0 |
| Infiltration/Intervention | 1 | 2 |
| MRT | 25 | 0 |
| CT | 6 | 0 |
Gesamt 145 vorhanden, 24 Vorschläge (violett, „VORSCHLAG – bitte prüfen“, Quelle im Kommentar).

## Grenzen (ehrlich)
- Die Wortlaut-Jahresauswertung liegt nur auf der VM; auf dem Mac nicht verfügbar → „häufigste CAS-Normalformulierung“ NICHT ausgewertet. Vorschläge folgen
  Stil/Satzbau der Ordi-Vorlagen derselben Modalität; Normwerte aus Lehrbuch-/DEGUM-Standard, nicht online abgerufen. Folgejob: Abgleich mit der Jahresliste auf der VM.
- Kein Vorschlag für CT/Tomographie/Irrigoskopie/Gallenwege/Zystographie u. Ä. (0 Fälle in 12 Monaten) und Abrechnungs-Zuschläge.
- Kürzel, die zu einer vorhandenen Vorlage passen könnten (z. B. pan, kahn, dens, sp1), stehen als „Mögliche weitere Zuordnung“ in der Spalte Vorschlag Hermes – nur ein Hinweis.

## Georgs Einträge
- Sicherungskopie „Untersuchungen-Standardbefunde-Regeln-Sicherung-20261213-1807“ (id 1V2i4IO24X3SKl-X4aeYt_57m_2y0hb2mnWjZ8yWI4L0), nichts gelöscht.
- Vorher=nachher: Untersuchungen 4 / Vorlagen 0 / Regeln 0 (Beleg ~/dev/RaKScribe26-work/untersuchungen_liste/georg_beleg.json). Ein Blatt „Kurzliste Georg“ gibt es in diesem Sheet nicht.
- Georgs 4 Einträge im alten Blatt „Untersuchungen“ sind dort unverändert; sie sind NICHT auf die neuen Blätter gespiegelt.

## Abschluss
Die Standardbefund-Liste ist jetzt nach Modalität (ein Blatt je Modalität) und darin nach Region von Kopf bis Fuß geordnet, eine Zeile je Standardbefund: 145 vorhanden.
Wo bisher nichts da war, stehen 24 Vorschläge (violett): Röntgen 10, Ultraschall 10, DEXA 1, DVT 1, Intervention 2 – z. B. „Sonographie der Aorta abdominalis“
und „Gesichtsschädel“; bitte prüfen (ok/ändern), Quelle steht im Kommentar. Das alte Blatt „Untersuchungen“ bleibt hinten, deine Einträge sind gesichert und vollständig da.
Nichts wurde eingespielt, KaiScribe selbst blieb unverändert. Offen: Abgleich der Vorschläge mit der Wortlaut-Jahresliste (liegt nur auf der VM).
