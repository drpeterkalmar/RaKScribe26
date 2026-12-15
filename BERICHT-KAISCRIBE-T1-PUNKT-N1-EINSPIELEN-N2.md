# Bericht kaiscribe-t1-punkt-n1-einspielen-n2 (Di 15.12.2026) – 3.35.27 live auf X:

## Abschluss
KaiScribe 3.35.27 ist seit 17:48 live auf X: („Punkt“ → „.“, SM-Fortsetzung, Kompakt-Mammo als ein Abschnitt, alles von 3.35.20 bis 3.35.26 dabei).
Getauscht wurde die 3.35.27 statt der 3.35.25, weil sie diese enthält; Freigabe-Beleg grün (Soll 57/57, Browser 54/54, Windows-UI-Test 159/159).
Der Tausch ging erst um 17:48, weil bis dahin ständig diktiert wurde (Ruhe-Sperre 20 Minuten); nichts wurde unterbrochen.
Die Arzt-PCs holen die neue Version beim nächsten CAS-Start; die alte EXE (3.35.19) liegt als Sicherung bereit.
Die Übung ist mit 3.35.27 aufgefrischt (Prüfung gegen die Ordi-Kette: 618/618 gleich).
Noch offen: die Probe mit echter Aufnahme (Büro-PC aus, seit dem Tausch kein neues Diktat) – sie läuft beim ersten kp-Diktat mit.

## Belegt
- `freigabe.py ok 3.35.27 --commit 3.35.27` rc 0; Release-Datei SHA256 098ea5d1…15fd, 57 343 699 B.
- `vm_tausch.py exe … --trotzdem` (Peters Wort 10:31): 18 Versuche alle ~5 min („belegt: jüngste Ablage vor 0–6 min“), Versuch 18 um 17:48:40
  `KS_TAUSCH=ok` neu=098ea5d16ef5, alt=838d0ad02606, Sicherung `KaiScribe.exe.vor3.35.27-20261215-174834.alt`.
  `vm_tausch.py lage` 17:50: X: 57343699 B, 33 Sicherungen; Rückweg `vm_tausch.py zurueck --trotzdem` nähme diese Sicherung (3.35.19).
  Wächter-Lebenszeichen: CASWS08/10 beendet (Feierabend, alter 22/62 min) – laufen beim nächsten Start mit 3.35.27.
- Release 3.35.27 = „Latest“ (`gh release edit --prerelease=false --latest`).
- `vm_uebung.py auffrischen`: Heute live = 3.35.27, Versionen aktuell, Parität GRÜN (618 Fälle gleich, Soll 56/56, Gerüst 3/3).
- Log-Beleg kp-Fall LWS 15.12. vormittags (`tools/vm/_diag/punkt_lws_diag.py`, nur Struktur): 09:09 kp-Vorschlag „8 Zeilen – Gerüst 3“,
  STT `[STT] transcribe1 ok (… kp)` ohne Rückfall (Transcribe 1 trägt den Satz, nicht chirp); Übernahme über den Kompakt-Pfad
  (Senf „V eingebaut“, danach „neu aufgebaut (IB Lab/Leistungen)“). Vormittags nur ein einziges `transcribe1chirp`-Ereignis (10:11, leerer Text, 1 s).
  Das Log trägt den Satztext nicht, ob „Punkt“ dort wörtlich ankam, ist daraus nicht ablesbar (vor 3.35.24 galt das alte Verhalten).

## Offen
1. Probe mit echter Aufnahme (Testpatient 451898 oder nächstes kp-Diktat: „… Skoliose Punkt. Kein Gleitwirbel Punkt“ → „.“; „Punktion“, „am Punkt“ bleiben).
   Log danach: `python3 tools/vm/x_lauf_mac.py tools/vm/_diag/punkt_lws_diag.py 2026-12-16`; Kompakt-Mammo: `[KOMPAKT] Vorschlag … Vorbefund N, Prüfen 1, Vara 1` ohne „Gerüst“.
2. Der Job sm-diktatnummer-unklar-n4-einspielen muss nicht nochmal tauschen (3.35.27 ≥ 3.35.25 live).
