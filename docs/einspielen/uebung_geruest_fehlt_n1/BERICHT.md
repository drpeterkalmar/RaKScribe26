# kaiscribe-uebung-geruest-fehlt-n1 – Bericht (12.12.2026)

Auftrag: Georg 12.12. „rechts wieder nur Ganzbein im Stand“ (Übung 3.35.13, Tag 09.12., RH57) + Nachtrag Georg 08:21
„erst testen, dann freigeben – gilt für alle Regeln“.

## Ursache
- Nach dem Diktat (EXE + Übung): `normalgeruest.abschluss` hielt nur die nackten IB-Lab-Teile (Titel + Ergebnis) fest →
  bei „Alles unauffällig“/„Kniegelenk: …“ verlor die Ganzbeinaufnahme ihren Normaltext. Fix: `ibl_teile_aus_normal`
  (IB-Lab-Teile so, wie sie im Normal-Gerüst stehen), EXE (`RaKScribe.py`) und Übung (`befund_kette.py`) gleich.
- Spiegel: `anonym.json` trug keine Brücken-Vorlage/Seite je Leistung → jetzt `vorlage` + `seite` (aus
  `leistungen_bruecke`, nur Kurz/Text, keine Patientendaten).
- Übung „Befund aus Text“ ging bei unberührtem Gerüst in den Neu-Modus statt Gerüst-Modus (EXE: Gerüst-Modus) → gleich
  wie EXE (`App.tsx`).
- Warum das Gate es nicht fing: es verglich nur den Befund NACH dem Diktat. Neu: Gerüst-beim-Öffnen Übung ≡ EXE für
  alle Fälle aller Übungstage + „jede Leistung mit Vorlage hat ihren Abschnitt“ (`paritaet.py`).

## Freigabe-Regel (Georg 12.12., dauerhaft)
- `tools/uebung/freigabe.py pruefen`: (1) Soll-Fälle EXE-Kette, (2) Browser: gerendertes Befundfeld wörtlich = Soll +
  Browser-Probe, (3) VM-Gate mit dem Paket des Stands (`vm_uebung.py gate-paket`), (4) Georg-Fälle wörtlich im Beleg.
  Beleg `docs/freigabe/<Version>.json/.md`.
- `vm_uebung.py auffrischen` macht eine Version nur mit grünem Beleg zum selben Code „Heute live“/„Morgen“, sonst bleibt
  die alte („NICHT FREIGEGEBEN“ + Grund).
- Register: Regel `freigabe-erst-nach-soll`; jede Regel seit 11.12. hat einen Soll-Fall (Abdeckungs-Test rot ohne).
  Altbestand ohne Soll-Fall: 152 Regeln → Nachrüsten = Folgejob.

## Ergebnis Prüfung Arbeitsstand (12.12. 10:10, `docs/freigabe/arbeitsstand-20261212.md`, je Regel Fall/Soll/Ist wörtlich)
- Soll-Fälle EXE-Kette 16/16 grün, Browser gerendert 15/15 grün, Browser-Probe grün (Probe-Fix: Text neu tippen, bis
  der Knopf frei ist – der Fall lädt asynchron nach).
- VM-Gate grün: 7 Tage, 618 Fälle Befund gleich, Gerüst beim Öffnen 1238/1238 gleich, 0 Lücken beim Öffnen.
- Georg-Fälle: RH57 öffnen + Knie diktiert, RH46 Phlebo bds., RH9 Schulter (öffnen + Diktat), RH1 VU-Datum + Mammo-Vorbefund
  – alle = Soll. RH57 beim Öffnen (gerendert = Soll):

```
## Kniegelenk rechts in 2 Ebenen mit Patella axial
## Befund
Normale Form und Stellung der dargestellten Skelettabschnitte. Patella in regelrechter Position, in der axialen Aufnahme zentriert im femoralen Gleitlager. … Unauffällige Weichteile.
## Ganzbeinaufnahme im Stand
## Befund
Extremität: Regelrechte Form und Stellung des Beines, anatomische und mechanische Achse normal. … Weichteile: Unauffälliger Weichteilmantel.
## Ergebnis
1. Regelrechte Darstellung des Kniegelenkes rechts.
2. Regelrechte Beinachse rechts (HKA 0,8°, MAD 0,3 mm).
Anmerkung: HKA = … im PACS zu entnehmen.
```

## Nicht in diesem Lauf (Kostenbremse) → Folgejob `kaiscribe-uebung-geruest-fehlt-n2`
- Version vergeben, `freigabe.py pruefen` mit der neuen Version, EXE-Release + Tausch X: + Abnahme 451898,
  Übung einspielen + alle Tage neu spiegeln, RH57 Tag 09.12. auf der VM (rg + kp) wörtlich prüfen, Kurzbericht an Georg.
- kp-Gerüst: Senf-Sätze unter „## Befund“ – Übung ≡ EXE (Gate grün); klären, ob die EXE das so soll (Regel 04.12.).
- Soll-Fälle für die 152 Altbestand-Regeln.

## Abschluss
Das fehlende Knie über der Ganzbeinaufnahme ist behoben: Die Übung zeigt jetzt beim Öffnen dasselbe wie KaiScribe in der
Ordi – Knie mit Patella axial, dann Ganzbein, beide mit Normaltext, Ergebnis 1./2.
Neu gilt Georgs Regel „erst testen, dann freigeben“: Eine Version kommt nur noch live, wenn alle Soll-Fälle, der
Browser-Test und die Prüfung aller Übungsfälle grün sind – sonst bleibt die alte.
Geprüft: 16/16 Soll-Fälle, 15/15 im Browser, 618 Übungsfälle und 1238 Gerüste beim Öffnen gleich wie die EXE.
Das Einspielen (neue Version in Übung und Ordi, Abnahme 451898, Nachricht an Georg) läuft als eigener Auftrag gleich danach.
