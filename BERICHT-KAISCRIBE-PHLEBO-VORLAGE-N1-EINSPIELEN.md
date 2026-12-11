# Bericht kaiscribe-phlebo-vorlage-n1-einspielen (Fr 11.12.2026, 22:52–23:45)

## Abschluss
KaiScribe 3.35.10 läuft seit 23:28 auf X: (CASWS14, Wächter ok, 0 Netzfehler) und ist auf GitHub „Latest“.
Neu: Die Phlebographie hat jetzt einen Standardbefund – beide Beine bzw. Seite laut CAS-Leistung, Kontrastmittel 50 ml + neuerliche 50 ml (bei beiden Beinen „je Bein“). Diktierte Menge oder Präparat ersetzt den Standard immer.
Georgs Fall RH46 (09.12., Leistung phlebo2) ergibt in der Übung jetzt „Aszendierende Pressphlebographie beider Beine“, kein „nur Diktat“ mehr; „Heute live“ in der Übung = 3.35.10.
Die Satz-Bibliothek (phlebo.py) ist enthalten, aber aus; sie wird erst nach Georgs „passt“ per eigenem Folgejob eingeschaltet.

## Ablauf
- Lage: Run „Windows UI-Test (EXE)“ 48837668432 grün, Build grün, SHA 506410fe1122… (57.084.491 Bytes). X: stand auf 3.35.9 (Vorgänger fertig).
- Gast-Abnahme am Büro-PC, Testpatient 451898 (`a1_*`): **W0 W1 W2 S1 V1 P1 P2 alle ok**, 0 Traceback, 16 Einträge von heute alle storniert, 0 vidiert, X: unverändert.
  P1 (phlebo2, Bypass): Titel „…beider Beine“, KM 50 ml je Bein ohne Präparat, Rechts:/Links:, Ergebnis je Seite. P2 (phlebor, Modell): Titel rechtes Bein, 80 ml Iomeron + 20 ml laut Diktat, Magna Stadium III im Ergebnis. Beim Anlegen von P2 erschien ein CAS-Dialog „Phlebographie drucken“ (per Esc geschlossen, Eintrag korrekt). Eine `[PHLEBO]`-Logzeile gab es in beiden Fällen nicht (die Ersetzung greift nur bei der Modellregel; Vorlagenwahl steht als `[CAS] Abschnitt …`-Zeile im Log); alle Prüfungen sind trotzdem grün.
- Tausch (`a2_*`): 7 Versuche 23:08–23:27 („belegt“ wegen eigener Abnahme-Ablage < 20 min, Ruhe-Prüfung nicht umgangen), dann `KS_TAUSCH=ok neu=506410fe1122 alt=f59681843168`, Titel „KaiScribe 3.35.10 – Kompakt“, ESET nein, 4 Wächter-Prozesse, SHA X: ok. `rakscribe26.exe` fehlt auf X: (wie seit 3.35.8). Andere PCs (CASWS08/10, RAKCLIENT04) melden noch 3.35.7, beendet. Danach `make_latest` für 3.35.10 (API bestätigt).
- Übung: `auffrischen --ohne-spiegel` per Mac-peer-run → live 3.35.10, morgen 3.35.12, Paritäts-Gate grün. VM-Probe RH46 (Tag 09.12., Text „Phlebographie unauffällig.“): Leistung phlebo2 (beidseits) → Vorlage `aszendierende_pressphlebographie_beider_beine`, Titel „Aszendierende Pressphlebographie beider Beine“, keine Hinweise; sowohl `versionen\3.35.10\_ks` als auch `prog\ks`. Probe: `docs/einspielen/phlebo_vorlage_n1/vm_rh46.py`.
