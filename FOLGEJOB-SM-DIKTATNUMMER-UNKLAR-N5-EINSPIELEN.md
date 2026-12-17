# sm-diktatnummer-unklar-n5 – Teil 2: Einspielen + Abnahme 3.35.47 (Kanban #699)

Gebündelt per Nachtrag in `sm-runtimeerror-rg-n1-einspielen` (Do 17.12.2026, Tausch ab 17:30, nimmt die aktuelle main-Version).
Dieser Text gilt auch für einen eigenen Folgeauftrag `sm-diktatnummer-unklar-n5-einspielen`, falls der Nachtrag abgelehnt wurde.

**Version:** RaKScribe26 main **3.35.47** (e611e91; Code 718cabe + 5e43fea, 3.35.46 = 045f9d8). Enthält alles bis 3.35.45
(u. a. 3.35.40 sm-runtimeerror, 3.35.39 Senf-Block, 3.35.41 Rahmen ohne Wort, 3.35.45 Nervensono). Ist main höher: die nehmen.
Ist auf X: schon ≥ 3.35.47: nicht noch einmal tauschen, nur Abnahme.

## Ablauf (Regeln der Einspiel-Aufträge unverändert: ab 17:30 bzw. 20:10, nie während eines Diktats, vm_tausch.py exe + Rückweg)
1. Freigabe-Beleg für die getauschte Version (`tools/uebung/freigabe.py pruefen`, Release per `build-exe.yml`, Windows-UI-Test
   grün). Offline-Gate neu: `tests/offline/test_sm_fortsetzung_n5.py` (am Hetzner grün, alle 125 CI-Skripte grün).
2. Nach dem Tausch je PC im rakscribe.log (über die VM, nur lesen): `[SM] Wächter-Prozess 3.35.47 gestartet` und die neue Zeile
   **`[SM] M:\Diktate lesbar – .srd-Nachweis fürs letzte Fenster an`** (bzw. `nicht lesbar – … aus`). Das ist der offene Beleg aus
   Teil 1: ob `M:\Diktate` aus der Wächter-Sitzung an CASWS08 (kp) / CASWS10 (rg) lesbar ist. „nicht lesbar“ ist kein Fehler
   (Wächter arbeitet wie bisher, nur ohne Typ C) → im Bericht nennen; die Kontrolle entscheidet über einen Folgejob.
3. Abnahme Testpatient 451898 (nie vidieren, sofort stornieren): normales SM-Diktat kp mit Senf → Senf kommt wie bisher
   (keine Änderung am Einfügen). Ein Fenster ohne Nummer lässt sich am Testpatienten nicht gezielt erzeugen → Live-Beleg über die
   Kontrolle.
4. Kontrolle ist schon eingereiht: `sm-diktatnummer-unklar-n5-kontrolle` (Mo 21.12. ab 11:30, nur lesen).
5. Nachtrag „Einspielen“ in `BERICHT-SM-DIKTATNUMMER-UNKLAR-N5.md`. Meldung an Peter (über den Abschluss des Einspiel-Auftrags):
   live ja/nein mit Version, ob M:\Diktate lesbar ist, und dass „Diktatnummer unklar“ künftig seltener kommt (Kontrolle Mo).
