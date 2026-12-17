# Bericht kaiscribe-diagnose-beschreibung-n2-uebung (17.12.2026)

## Was gemacht wurde
1. Freigabe-Prüfung (`tools/uebung/freigabe.py pruefen`, Browser + VM + Qualitäts-Gate mit Gutachter):
   - 3.35.48 zuerst rot (Browser-Soll, VM-Gate) → behoben in den Vorläufen (Nervensono doppelter Kopf, Gutachter-Widerspruch,
     Web-Bau in Arbeitskopien, Coxa-vara-Filter, leeres Nerven-Gerüst, kp-Soll-Fälle im Browser).
   - 3.35.49 grün (Soll 138/138, Browser 116/116, VM-Gate grün).
   - Nach dem Rebase auf 3.35.50 (Job n3, Stufe 5) war das Qualitäts-Gate rot: Übungsfall RH9 (zwei Arthrose-Diagnosen)
     bekam denselben K&L-Satz doppelt in den Befund → Fix in `source_code/beschreibung.py` (`_anwenden_abschnitt`:
     ein Satz, der im Abschnitt schon steht oder dazukam, kommt nicht noch einmal).
   - 3.35.50 (fa9d201) grün: Soll 147/147, Browser 125/125, VM-Gate grün, Qualitäts-Gate 98 Referenzfälle 0 rot.
     Beleg `docs/freigabe/3.35.50.md`.
2. Übung „Morgen“ = 3.35.50 auf der VM gebaut (`vm_uebung.py auffrischen`; Kontrolle `--trocken`: „aktuell, nichts zu bauen“).
   Heute live bleibt 3.35.34. Kein Ordi-Tausch (wartet auf Georgs Ok).
3. Qualitäts-Referenz ergänzt (nicht neu geschrieben): 6 Fälle `ub:` aus den Übungsdienst-Ablagen
   (`tests/regel_register/uebung_ablagen.json`, nur maskiert). Okt/Nov lieferte nur 1 verwertbaren Fall (23.11.), dazu
   5 aus Dez; 7 Proben + 1 ohne Diktat ausgelassen; auf der Übungs-VM liegen keine Korrekturen. `abgaben.json` kennt nicht
   alle Abgaben → `ablage_referenz.py` liest jetzt auch die Ablage-Ordner.
4. Stand-Datei `~/.hermes/cache/scratch/kaiscribe_stand_1812.md` Punkt (3) nachgetragen: grün in der Übung.

## Offen (nicht geraten)
- Rückfrage an Georg (Kanban): Fraktur+Dislokation als ein Ergebnispunkt; TVT-Normalsatz „Ansonsten …“.
- Am Mac (Python 3.14) sind test_live_anzeige_aus, test_maske_ablauf, test_sm_waechter_absturz auch auf main rot
  (Umgebung, CI läuft mit 3.12) – nicht von diesem Job.

## Abschluss
KaiScribe 3.35.50 hat die volle Freigabe-Prüfung bestanden: 147 von 147 Soll-Fällen, 125 von 125 im Browser,
VM-Gate und Qualitäts-Gate grün.
Dabei fiel ein Fehler auf und ist behoben: Bei zwei ähnlichen Arthrose-Diagnosen stand ein Beschreibungssatz doppelt im Befund.
Die Übung hat 3.35.50 jetzt als „Morgen“-Fassung; „Heute live“ bleibt 3.35.34.
Die Qualitäts-Prüfung kennt jetzt 6 echte Übungsfälle mehr (aus Okt/Nov gab es nur einen verwertbaren).
In der Ordi wird nichts getauscht, bevor Georg Ok sagt.
Zwei Fragen an Georg (Fraktur mit Verschiebung als ein Punkt, TVT-Normalsatz) sind weiter offen.
