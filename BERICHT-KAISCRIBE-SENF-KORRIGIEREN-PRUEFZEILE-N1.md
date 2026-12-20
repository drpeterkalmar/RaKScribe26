# Bericht kaiscribe-senf-korrigieren-pruefzeile-n1 (Georg 20.12.2026, Übung 3.35.70)

## Gebaut (rg Nur-Befund, EXE + Übung, ein Weg `nur_befund.py` / `nur_befund_regeln.json`)
1. **Senf/Ergebnis-Punkt per Sprache** (STT-tolerant: „Senf.2“, „beim Senf 2“, „Senf Punkt 2“, „Punkt zwei“, „korrigiere.3“):
   - „Korrigiere Vorschlag|Senf|Punkt n: …“ / „Ersetze Punkt n durch …“ / „… und schreibe X“ → Punkt n + Befundsatz ersetzt
     (Beschreibung neu über Diagnose→Beschreibung).
   - „Streiche Punkt n“ / „Punkt n weg“ → Punkt + Befundsatz raus, neu nummeriert; Rückgängig holt ihn zurück.
   - „Vorschlag außer n übernehmen“, „Vorschlag n ohne <Teil> übernehmen“, „Streiche <Wörter>“ (Befund + Ergebnis).
   - Mehrere Befehle in einem Diktat werden getrennt ausgeführt (RH21 18.12. = Soll-Fall NB-SENF-KORRIGIEREN-HAND).
   - Nicht da → Prüfzeile mit klarem Text („Vorschlag 4 nicht gefunden (Vorschlag hat nur 1–3)“).
   - Befehlsliste/Hilfe + Leiste (neues Zeichen ⚠✕).
2. **Rote Prüfzeile**: entfernbar per Klick (EXE: ⚠ anklicken; Übung: ×) und per Sprache („Prüfzeile weg“, „Prüfung erledigt“,
   „Passt so“, „Rote Zeile weg“). Bei EOL (rg, nicht kp) gehen offene ⚠-Zeilen NIE in den CAS-Text, sondern als `pruefzeilen`
   + Notizen „Prüfen: …“ in die fertig-Antwort (→ `<Nr>.ziel.json`); mit Schreibraum-Umschalter geht der Befund dann in den
   Schreibraum. Schreibraum-/Vidier-Ansicht (`schreibplatz.ansicht`) zeigt sie als rote Kopfzeile „⚠ Prüfen (Arzt): …“
   über dem Text, gemeinsam mit der STT-Risikoprüfung. Anzeige im Formatierer beim Öffnen mit T: Folgeauftrag
   kaiscribe-pruefzeile-formatierer-n1 (Brief liegt bereit).
3. **Übungsliste Schreibraum**: Block „⚠ Übung: Prüfzeilen“ (Fall + Prüfzeile + was tun, `nur_befund_regeln.json`
   `schreibraum_pruefzeilen`) + Fälle mit offener Prüfzeile stehen in der Schreibraum-Liste zuerst mit ⚠.
4. **Vidierliste → Diktieren**: bestätigt (17.12. 13:01–13:09 fünf CAS-Aufträge ohne Annahme). Ursache: Ja/Nein-Frage
   „heute schon diktiert“ hielt den Auftrag auf (Fenster hinter der Vidierliste, Brücke „keine Antwort“) – trifft genau
   KaiScribe-Befunde (Lauf-Datei von heute). Jetzt: sofort annehmen, nur roter Hinweis (`cas_auftrag.heute_diktiert_hinweis`).

## Gates (Mac, Python 3.14)
test_nur_befund, test_nur_befund_exe, test_georg_2011_ui, test_regel_register, test_soll_faelle, test_stt_risiko,
test_kompakt_ui, test_uebung_paritaet: grün; `tsc --noEmit` grün. Soll-Fälle neu: NB-SENF-KORRIGIEREN-HAND, NB-PUNKT-STREICHEN,
NB-SENF-AUSSER, NB-SENF-OHNE-TEIL, NB-STREICHE-WORTGRUPPE, NB-PRUEFZEILE-WEG, NB-PUNKT-NICHT-DA.
Nebenbei: `tests/regel_register/stt_risiko_faelle.json` war durch .gitignore verschluckt – nachgebaut und freigeschaltet.

## Einspielen
Keine Versionsnummer vergeben. Folgeauftrag kaiscribe-senf-korrigieren-pruefzeile-n1-einspielen (Version, EXE, UI-Test,
Tausch vor Mo 21.12. 06:20) eingereiht.

## Abschluss
Neu in KaiScribe (kommt mit dem nächsten Einspielen, vor Montag früh):
- „Korrigiere Vorschlag 2: …“ / „Ersetze Punkt 2 durch …“ ersetzt Punkt und Befundsatz; mehrere Korrekturen in einem Diktat gehen.
- „Streiche Punkt 2“, „Vorschlag außer 2 übernehmen“, „Vorschlag 2 ohne Zysten übernehmen“, „Streiche <Wörter>“.
- Rote Prüfzeile: anklicken (⚠ bzw. ×) oder sagen „Prüfzeile weg“ / „Passt so“.
- Bei EOL steht eine offene Prüfzeile nie im Brief; sie erscheint dem Schreibraum als rote Zeile über dem Befund.
- Schreibraum-Übung hat eine Liste „Prüfzeilen“ mit Fall und was zu tun ist.
- „Diktieren“ aus der Vidierliste: KaiScribe hat den Auftrag bei schon diktierten Fällen mit einer Rückfrage aufgehalten – jetzt sofort angenommen.
