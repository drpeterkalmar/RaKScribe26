# Nachdiktat Brust und Knochendichte in der Übung (kaiscribe-nachdiktat-mamma-dexa-n1-einspielen-n2, 02.01.2027)

## Abschluss
Seit Samstag, 02.01., 16:47, ist es in der Übung, auch die Nerven-Auswahl und der Zusatz zur Inspektion ohne Satzzeichen.
Beispielfälle: Tag 30.12. (den 28.12. habe ich für meine Proben verbraucht). Fall öffnen, nur die Änderung diktieren.
Mammographie: „Neue Herdläsion rechts oben außen, mit 17 mm. Als suspekt zu werten.“
Brust-Ultraschall: „BI-RADS 2.“
Knochendichte: „Ersetze Osteopenie durch geringe Osteopenie.“
Gesperrt bleiben Messwerte, T- und Z-Werte, TBS, FRAX, Verlauf, Tabellen und Bilder.
In die Ordi: Tausch So 03.01. ab 12 Uhr, nutzbar ab Mo 04.01.; Reserve 05./06.01.

## Freigabe und Einspielen
- 3.35.153 voll freigegeben 02.01. 16:10: Soll-Fälle EXE-Kette 1875/1875, Browser 1240/1240, Nur-Befund-Aufnahme, Probe, VM-Gate grün.
  Beleg im Zweig `freigabe-3.35.153`. Windows-UI-Test dieses Release grün (Lauf 53315539258).
- Übung live seit 02.01. 16:47, vorher 3.35.149 (Rückweg `vm_uebung.py zurueck`; Sicherung `sicherung\vor-3.35.153`).
- 185 geprüfte Eingabe-Dateien: nur `zaehler.json` anders. Georg hat danach selbst Fälle vom 17.12. mit 3.35.153 abgegeben.
- 3.35.154 (auf main seit 13:58, anderer Auftrag) ist nicht freigegeben und nicht in der Übung.

## Beleg an der laufenden Übung (rg, &probe, Tag 28.12.)
- Mammographie, Brust-Ultraschall, Knochendichte: je Fälle wörtlich wie Soll, je ein Klick in den Text mit Diktat, EOL mit Änderung.
- „Ersetze“/„Streiche“ auf einen Messwert: Befund gleich, Warnzeile, EOL „Nichts geändert“. „Befund neu“: Messwerte bleiben.
- Messwert von Hand geändert + EOL: abgewiesen, nichts abgelegt. EOL ohne Änderung: „Nichts geändert“.
- kp: kein Knopf, keine Diktatzeile.
- 02.11. RH9 ohne Satzzeichen: voller Normalbefund mit „Positive Familienanamnese.“ 27.09. RH1: „N. radialis“ wirkt, zweiter Klick nimmt zurück.

## Offen
- Lehrbuch-Regeln NICHT auf aktiv: `~/.hermes/lehrbuch` fehlt am Mac, `lehrbuch.py` bricht ab, und für Brust/Knochendichte gibt es
  noch keinen Eintrag. Karte #1028 (Hermes).
