# kaiscribe-kp-evolution-kontrolle – kp-Kompakt im echten Betrieb prüfen (Server, nur lesen)

Von `kaiscribe-kp-evolution-freigabe-mac` (Bericht `docs/einspielen/kp_evolution_einspielen/BERICHT_FREIGABE.md`).
Stand 19.12. 04:10: Freigabe 3.35.61 grün, Übung „Heute live“ 3.35.61 (Gate grün), **X: noch 3.35.56** – Tausch belegt
(CASWS08 hat KaiScribe offen, Karte #859). Die Tausch-Kette `kaiscribe-3-35-59-tausch-wiederholen-6ff` versucht alle ~2 h
bis Mo 21.12. 06:20 (Ziel 3.35.61 bzw. 3.35.62, sobald dessen Beleg auf main liegt; beide enthalten die kp-Kette).

1. `python3 tools/buero/vm_tausch.py lage` (nur lesen): Ist auf X: eine Version ≥ 3.35.61?
   - Nein → keine Kontrolle möglich. Kein eigener Tauschversuch (macht die Kette). Kurz in den Bericht, Ende.
2. Ja → nächster echter kp-Fall seit dem Tausch, nur lesen über `tools/vm/x_lauf_hetzner.py` (Lauf-Ordner
   `X:\KaiScribe\Daten\laeufe`): Wurde das Kompakt-Fenster gezeigt? Ergebnis je Untersuchung (eigenes `## Ergebnis` je Region)?
   Nur Zähler/ja-nein, keine Patiententexte.
3. kp-Messung: `~/cj/work/kaiscribe-kp-evolution-kompakt-n1/vm/kp_mess.py` auf der VM in `C:\RaK\tmp\kpevo` laufen lassen
   → Zahl vorher (vor dem Tausch) / nachher in `docs/einspielen/kp_evolution_einspielen/BERICHT.md`.
4. Auffällig (kein Kompakt-Fenster, Ergebnis zusammengelegt, Fehler im Lauf) → Ursache lesen; Rückweg ohne neue Version:
   `nur_befund_regeln.json` `kompakt_kette.kuerzel = []`, `ergebnis_je_untersuchung`/`tagesliste_ordi` kp herausnehmen –
   nur als Vorschlag im Bericht (braucht neue Version/Freigabe), nicht selbst einspielen.

VERBOTEN: CAS ändern, C-MOVE/C-GET/C-STORE, Header, Klicks an Befund-PCs, EXE tauschen. Keine Patiententexte in Commits/Berichten.
