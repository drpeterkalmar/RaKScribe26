# Ganzes Diktat in der Ordi (rg): Übung, Tausch, Kontrolle

Bericht Teil 1: BERICHT-KAISCRIBE-GANZES-DIKTAT-ORDI-N1.md (VERSION im Kopf). Termin: live und abgenommen bis Di 05.01.2027 abends, sicher am 07.01.
Fest: VERBOTEN: CAS ändern, C-MOVE/C-GET/C-STORE, nichts hart beenden, Testpatient 451898 nie vidieren. Repo ist öffentlich: keine Patientendaten. Nie zwei Tausche oder Freigaben gleichzeitig. kp bleibt aus.

## A – Übung und Freigabe: ERLEDIGT 30.12.2026 mit 3.35.126 (siehe Bericht, Teil A)
1. Neueste Version von main (mindestens die Version im Kopf des Berichts) freigeben: `tools/uebung/freigabe.py pruefen` ungekürzt samt VM-Gate und Browser-Lauf. Schon vorher rot: test_ibl_altfall, test_untersuchungen_ruecklauf.
2. In der Übung einspielen: jeder Tag, nur Montag 06:30–09:30 ruht, erst nach 15 min ohne Eingabe von Georg. Seine Dateien vorher sichern, nachher vergleichen. Rückweg `vm_uebung.py zurueck`.
3. Wortlautliste auf X: schreiben, auf der VM: `befund_texte_export.py --basis <Übungs-Basis> --arzt rg --ziel X:\KaiScribe\Daten\befund_texte_rg.json`, danach mit `--pruefen` (Exit 0). X: braucht `schtasks /it` (vm.sh). Täglich vor 07:00 und nach dem Nachtlernen wiederholen, am besten an die bestehende Morgenaufgabe der VM hängen. Exit 3 = Liste geschrumpft, alte bleibt: Ursache suchen.
4. Georgs Übungsfälle, Korrekturen und Meldungen seit 26.12. durchsehen: Beschreibung falsch oder Diktiertes verloren? Ergebnis (Version x: ja/nein, mit Zahl der Fälle) in den Bericht. Fehler beheben oder nächstältere Version nennen.
5. 12 rg-Soll-Fälle haben keine gespeicherte KI-Antwort: `~/cj/work/kaiscribe-ganzes-diktat-ordi-n1/echt.py --rechnen` am Hetzner, Kosten über testkosten.py (eigener Jobname im Skript setzen, unter 1 $).

## B – Tausch und Abnahme (Mo 04.01. 17:35, Reserve Di 05.01. 17:35)
1. Versionswahl: neueste Version nur, wenn bis 03.01. 20:00 freigegeben und in der Übung fehlerfrei (A4). Sonst die nächstältere mit beiden Belegen, nie warten. Ohne die Version aus dem Bericht kommt das ganze Diktat nicht mit: dann ehrlich melden und am 05.01. nachholen.
2. Vor dem Tausch: laufende EXE sichern (Rückweg), `X:\KaiScribe\Daten\befund_texte_rg.json` frisch (`--pruefen`).
3. Abnahme als rg am Testpatienten 451898, nie vidieren:
   a) in einem Zug diktieren; b) nach „Fertig“ weiter diktieren; c) „Streiche …“; d) „Neu ordnen“; e) Vorschlag übernehmen und einarbeiten; f) Rückgängig; g) Handkorrektur bleibt nach dem nächsten Diktat; h) KI nicht erreichbar: Befund nach Regeln samt Hinweis, kein Hänger; i) Übergabe in CAS bzw. Schreibraum: Text gleich wie im Feld; j) großer Fall mit mehreren Leistungen (Zeit messen); k) ein bestätigter Wortlaut aus der Liste greift.
   Sollwert = Text der Übung bei gleichem Diktat. kp: ein Fall unverändert.
4. Rückweg live prüfen: `X:\KaiScribe\Daten\ganzes_diktat.json` mit `{"rg":"aus"}` → neuer Fall rechnet nach Regeln; Datei wieder entfernen → an.
5. Rot und nicht am selben Abend behebbar: Rückweg-Datei auf „aus“ lassen, der Rest der Version bleibt.
6. Abschluss für Georg, höchstens 6 Zeilen: live ja/nein mit Uhrzeit, was sich beim Diktieren ändert, Wartezeit gemessen, was noch nicht sicher ist, wie abschalten. Noch nur in der Übung: Grade aus Maßen, BI-RADS-Auswahl, Befundkonstanz bei Mammographie, Nachdiktat.

## C – Kontrolle (07.01.2027, nach Georgs ersten Befunden; nur lesen)
Zuerst zählen, ob rg überhaupt diktiert hat. Logzeilen der EXE je Fall: Weg neu/repariert/alt, Wartezeit, Fristablauf, Fehler. Diktat gegen Endtext: Diagnose verloren oder erfunden? Was hat Georg von Hand geändert? Bei verlorener oder erfundener Diagnose: Rückweg-Datei auf „aus“ und melden. Abschluss höchstens 5 Zeilen.
