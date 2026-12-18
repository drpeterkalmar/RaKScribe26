# Bericht kaiscribe-besprochenes-bauen-n2 (17./18.12.2026)

## Was gemacht wurde
1. **§14 Mammo / Mamma-Sono im Nur-Befund-Gerüst** (Georg 17.12. Bau-Go) – gebaut, auf main, freigegeben, in der Übung „Morgen“.
   - Mammo-Auftrag öffnet für rg in der Nur-Befund-Ansicht mit EINEM Abschnitt: unauffälliger Vorbefund (BI-RADS 1/2,
     Doppelbefundung) wörtlich bis „ACR … BIRADS …“ + rote Zeile „⚠ Prüfen: Vorbefund vom … übernommen – bitte prüfen“.
   - Kein Vorbefund / BI-RADS ≥ 3 / auffälliger Vorschlag / Vara ≥ 76 → nur rote Zeile „kein Vorbefund übernommen – Befund
     bitte diktieren“. Mamma-Sono allein: Normaltext wie jede Sono. Zweitlesung/kurativ wie im Brief.
   - Schalter `nur_befund_regeln.json` → `mammo_geruest`: rg an, kp aus (Kompakt-Mammo 3.35.27 für kp unverändert).
   - 13 Soll-Fälle NB-MAMMO-* / NB-MAMMASONO-ALLEIN, Regeln nb-mammo-geruest + nb-mammo-diktat.
2. Bei der Freigabe gefundene Übung≠EXE-Stellen behoben (3.35.51 und 3.35.53 waren rot, Belege in docs/freigabe/):
   - Übungs-Gerüst wendet die Mammo-Sperre (Vorschlag auffällig) schon beim Öffnen an (wie die EXE-Sitzung).
   - Klassisch „Befund aus Text“ ersetzt ein Nur-Befund-Mammo-Gerüst statt es zu erhalten (Georg-Fall RH1-MAMMO-VORBEFUND).
   - Paritäts-Gate rechnet „EXE beim Öffnen“ mit Senf (VM-Tag 04.12. RH49).
   - NB-MAMMO-KP-AUS nur EXE-Kette/Gerüst-Datei (die Browser-Probe öffnet Nur-Befund-Fälle als rg).
   - Gate test_senf_ohne_wort war auf main rot (Log-Zusatz aus sm_einfuegen.py) → als Log erlaubt.
3. **§9 Tagesliste aus der Ordi**: nicht in diesem Lauf (Kostenbremse) → Folgeauftrag `kaiscribe-besprochenes-bauen-n3`
   (Brief ~/.hermes/claude-jobs/briefs/kaiscribe-besprochenes-bauen-n3.md), startet nach diesem Job.

## Belege
- Freigabe 3.35.54 FREIGEGEBEN (docs/freigabe/3.35.54.md): Soll EXE 168/168, Browser 144/144, Browser-Probe, NB-Aufnahme,
  Qualitäts-Gate, Diagnose→Beschreibung, Fähigkeiten-Parität, VM-Gate (810/810 Fälle, Öffnen 1626/1626) grün.
- Offline-Gates am Mac: alle grün außer den 8 bekannten Mac-Ausnahmen.
- Übung: `vm_uebung.py auffrischen` → live 3.35.34, **Morgen 3.35.54**.
- Ordi: nicht getauscht – erst nach Georgs Ok aus der Übung (Notiz auf Karte #783).

## Abschluss
Mammographie und Mamma-Sono öffnen jetzt im Nur-Befund-Modus (rg) mit fertigem Gerüst.
Ein unauffälliger Vorbefund (BI-RADS 1/2) wird wörtlich übernommen, oben steht eine rote Prüfzeile.
Bei BI-RADS ab 3, auffälligem Vorschlag oder Vara ab 76 steht nur die rote Zeile „Befund bitte diktieren“.
kp bleibt bei der bisherigen Kompakt-Mammo.
Version 3.35.54 hat alle Prüfungen bestanden (168 Soll-Fälle, 144 Browser-Fälle, 810 Fälle auf der VM) und läuft in der Übung unter „Morgen“.
Die Tagesliste der Wortlaute aus der Ordi kommt im nächsten Auftrag (n3, schon eingereiht).
👉 Georg: Mammo-Fälle in der Übung „Morgen“ ausprobieren und Ok für die Ordi geben, bis 19.12.
