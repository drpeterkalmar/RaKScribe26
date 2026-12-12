# Bericht kaiscribe-uebung-geruest-fehlt-n4 (12.12.2026)

## Stand
- Mac-Freigabeprüfung 3.35.15 (run_e8bc4e43…): FREIGEGEBEN – Soll 30/30, Browser 27/27, Browser-Probe grün, VM-Gate grün
  (618/618, Öffnen 1238/1238). Beleg von origin/freigabe-3.35.15 nach main (b2f9fbd), `freigabe.py ok 3.35.15 --commit a35b1d7` rc 0.
- Ordi-Abnahme in Gast-Kopie am 451898 (run_fcbcdc49…): KL/GL/GA/GR/GN/W0/KG1 ok, KL_EINBAU=geruest, KL genau ein „## Ergebnis“,
  LAMA_WEG=ja, STORNO=ok, VIDIERT=0. (E2E_EXIT=1 bei KL/GL/GA/GR/GN = bekannte „Befund rechts nach INS“-Prüfung, wie 3.35.14.)
- Release 3.35.15 war schon gebaut (Build a35b1d7, Windows-UI-Test grün, Latest), EXE-SHA 71c31589…a952730.
- Tausch X: 14:49 (run_c973d951…): KS_TAUSCH=ok neu=71c31589b372 alt=6631b18aa6ec, Sicherung KaiScribe.exe.vor3.35.15-20261212-144941.alt,
  Titel „KaiScribe 3.35.15 – Kompakt“, 0 Netzfehler, kein ESET-Dialog, Wächter 3.35.15 hat sich selbst umgestellt.
  Andere PCs (CASWS08/10, RAKCLIENT04) waren beendet → bekommen 3.35.15 beim nächsten Start.
- Übung (Mac, run_00a677a8…, Commit c49e309 = a35b1d7 + Beleg): einspielen --nach-spiegeln + auffrischen rc 0, live = 3.35.15,
  alle 7 Tage neu gespiegelt, Gate GRÜN (618/618, Öffnen 1238/1238), 3.35.8 entfernt.
- Punkt 3 Soll-Fälle Altbestand, Teil 1 (5d931b7): 10 Fälle, 18 Regeln → Altbestand 152 → 134. EXE-Kette 48/48 grün;
  im Browser beim Freigabe-Lauf eines anderen Jobs (b851561) 45/45 grün mitgelaufen.
  Neu: AB-PROZENT, AB-TH-NUMMER, AB-KONKREMENT, AB-SI-SCHREIBWEISE, AB-PLATZHALTER, AB-TROCHANTAER, AB-SEITE-CAS-KL,
  AB-RHO-8, AB-RHO-6, AB-IM-UEBRIGEN-FOLGE.
  Nicht per Attrappe prüfbar (Regel wirkt nur im Prompt/über die KI-Ausgabe): z. B. 3k loco tipico, 3x Steuerbefehle,
  ursula-ws-ohne-seite, georg-befundanfang (Ergebnis der Attrappe wäre Unsinn) – brauchen eigene Fallform (Modellantwort als Eingabe).
- Fund: Diktat „Beinvenen links: Kein Hinweis auf eine DVT.“ (CAS vel) → Erkennung „Digitale Volumentomographie des Oberkiefers“.
  Kanban #789 (tun).

## Achtung
- docs/freigabe/3.35.15.json auf main wurde danach von einem anderen Job (dcc85a3/b851561) mit dem Code-Stand von main
  (Nur Befund Teil A+B, VERSION weiter 3.35.15) überschrieben. Der Beleg zum Release-Stand a35b1d7 steht in b2f9fbd
  bzw. Zweig origin/freigabe-3.35.15. Übung ist davon nicht betroffen (live 3.35.15 schon eingespielt); bei der nächsten
  Version wieder sauber getrennt.

Arbeitsordner: ~/cj/work/kaiscribe-uebung-geruest-fehlt-n3 (t1/u1-Aufträge + Ausgaben, kand*.json, probe_g.txt).

## Abschluss
KaiScribe 3.35.15 ist jetzt live: auf X: getauscht (14:49) und in der Übung eingespielt.
Vorher war alles grün: Test-Freigabe 30 von 30 Soll-Fällen und 27 von 27 im Browser, Abnahme am Testpatienten 7 von 7.
Damit gibt „Befund aus Text“ mit getipptem Text im Gerüst nur noch ein Ergebnis, und der Kompakt-Vorschlag kommt ohne Vermerk-Sätze.
Die anderen Befund-PCs bekommen 3.35.15 beim nächsten Start.
Für 18 ältere Regeln gibt es jetzt feste Prüffälle (offen: noch 134 von 152).
Nebenbei gefunden: „DVT“ im Beinvenen-Diktat wird als Kiefer-Untersuchung erkannt – als Aufgabe #789 notiert.
