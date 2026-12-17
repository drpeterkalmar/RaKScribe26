# Bericht kaiscribe-sm-diktat-defekt-n1 – „Das Diktat scheint defekt zu sein … Backenderkennung?“ (17.12.2026)

Meldung Peter 16.12. (Foto): Öffnet die Schreibkraft einen von KaiScribe geschriebenen Befund, kommt der Hinweis „Das Diktat
scheint defekt zu sein. Wollen Sie es durch die Backenderkennung wiederherstellen? …“. Beispiel: Fuß re. 2 Ebenen, Pes cavus.

Ausführlicher Beleg mit Werkzeugen: ris-mods `ordi-hermes/sm_diktat_defekt_n1/ERGEBNIS.md` (Commits bb3ecff Code, 9ae49c3
Beleg). Arbeitsdateien: `~/cj/work/kaiscribe-sm-diktat-defekt-n1/` (Hetzner).

## 1. Ursache
- Das Programm ist **CAS' Schreibprogramm `CASSpeech.exe`** (2.1.9638), nicht KaiScribe. Die Funktion heißt
  `CommonClass.CorrectDictate` und wird aus `SpeechMagicClass.StartDictate` aufgerufen.
- Der Roboter setzt seit RaK-Befund 2.4.1 (Freigabe `diktat_kennzeichen_an.txt`, an seit 20.10.2026 07:35) nach dem Speichern
  „Diktat vorhanden“. Peter wollte das am 19.10. ausdrücklich. CAS' Funktion dafür schreibt DDANAMNESE **„o“**, also
  Online-/SpeechMagic-Diktat.
- Bei „o“ öffnet CAS den Befund als SpeechMagic-Diktat und sucht `<Nr>.srd`/`.srr`. KaiScribe legt nur `.wav`, `.doc` und
  `.rakscribe.*` ab: 328 KaiScribe-Diktate seit 20.10., keines mit `.srd`. Ein SpeechMagic-Diktat hat immer
  `.srd`+`.srr`. Fehlen die Dateien, fragt CAS nach der Backenderkennung.
- Beim Arzt-Öffnen wird der Befund zu „d“ (13 Fälle, „gd“). Danach kommt der Hinweis nicht mehr. Darum wirkt es so,
  als käme er nur „beim ersten Öffnen“.

## 2. Was „Ja“ / „Nein“ bewirken (aus CAS' Code belegt, nicht geklickt)
- **Ja = schädlich:** CAS startet `SpeechCorrection.exe -silent` und schließt sich. Das Programm verschiebt die
  formatierte `<Nr>.doc` (und .srd/.srr) in `backup\` und schickt den Ton zur SpeechMagic-Neuerkennung (bis 5 min).
  Beim nächsten Öffnen baut CAS den Befund aus der Erkennung = unformatierter Rohtext.
- **Nein = richtig:** CAS spielt den Ton über SpeechExec ab, der von KaiScribe/Roboter geschriebene Befund bleibt
  unverändert. Die 7 Fälle vom 15./16.12. liefen danach normal: S → U → gedruckt (Bo/F), 1 Brief, nicht vidiert. Das
  entspricht den 3245 SpeechMagic-Befunden seit 20.10. Status, Vidierliste und k sind nicht betroffen.
- **Anweisung an die Schreibkraft:** Bei diesem Hinweis immer **„Nein“** klicken. Nur alte KaiScribe-Befunde bis 17.12.
  11:23 können ihn noch zeigen.

## 3. Fix (live)
- Der Roboter stellt jetzt direkt nach dem Kennzeichen über CAS' eigene Funktion `CASSpeech.DatabaseClass.ConvertOnlineToDigital`
  auf **digitales Diktat** um (o → d, BF **bd**). „Diktat vorhanden“ bleibt. CAS öffnet ihn wie ein Philips-Diktat
  (SpeechExec), ohne SpeechMagic-Prüfung. Die Schreibkräfte öffnen täglich solche Befunde (135 „d“ kp/rg seit 20.10.).
- Kein eigenes SQL, keine SpeechMagic-Konfiguration geändert. Schutz: Vorprüfung STATUSSAVE (A/U/D/F) und nicht
  vidiert/gedruckt, Nachkontrolle Text/Brief/nicht vidiert (sonst Fall-Sperre). Scheitert die Umstellung, bleibt BF bo
  wie vorher. Notschalter `X:\KaiScribe\Bruecke\diktat_digital_aus.txt`.
- **Live seit 17.12.2026 11:23:25** auf der Automaten-VM (DB-Dienst-Quellbaum, sanfter Neustart 3 s, Startzeile „… als
  digitales Diktat (BF bd): an“). Der Roboter steht weiter auf v2.5.46, die Brücke auf 2.5.41. Es gibt keine neue
  Versionsnummer: Der Fix betrifft nur den Roboter auf der VM, nicht die Brücken-EXE an den Befund-PCs und nicht die
  KaiScribe-EXE (KaiScribe bleibt 3.35.34/3.35.36). Rückweg: `automaten_vm/sd1_dienst_vm.ps1 -Schritt zurueck`
  (Sicherungen `*.vor-sd1`).

## 4. Betroffene Befunde
- Seit **20.10.2026** (RaK-Befund 2.4.1): **92** echte KaiScribe-Roboter-Befunde mit „o“. **75** davon öffnete die
  Schreibkraft zuerst (Dialog), 13 der Arzt, 4 noch nicht. Spitzen: 20.11. (34) und 23.11. (33), dann 15./16.12. (7).
  Mammographien sind seit 2.4.5 nie betroffen, DEXA nie.

## 5. Tests und Probe
- ris-mods Brücke: 1463 Tests grün (16 neu in `test_roboter_digital.py`). Zusätzlich liefen die Roboter-Tests mit den
  Live-Ständen bruecke/casdb 2.5.41.
- VM-Probe vor dem Tausch: Import, Versionen, Fix-Merkmale ok.
- **Testpatient 451898** (20261124176, Bo/o): `ConvertOnlineToDigital` ok in 888 ms, danach **d**. Status F und STATUSSAVE F
  blieben, nicht vidiert, 1 Brief. Nichts vidiert.
- **Offen:** Das echte Öffnen mit T am Schreibkraft-PC ist von hier nicht prüfbar. VM und Büro-PC haben keine
  Philips-Lizenz (EnterpriseLicenseException), die Schreibkraft-PCs sind nicht erreichbar. Belegt ist es über den CAS-Code
  und die 135 täglich geöffneten „d“-Befunde. Die Kontrolle am ersten echten Fall läuft als Folgejob
  `FOLGEJOB-KAISCRIBE-SM-DIKTAT-DEFEKT-N1-KONTROLLE.md` (18.12. abends). Bis zum Fix (17.12. 11:23) gab es heute keinen
  KaiScribe-Fall.

## Abschluss
Ursache: Der Roboter markiert KaiScribe-Befunde als „SpeechMagic-Diktat“. CAS sucht dann SpeechMagic-Dateien, die es bei
KaiScribe nicht gibt, und meldet „Diktat defekt“.
Für die Schreibkraft gilt: bei diesem Hinweis immer **„Nein“**. Der Befund bleibt dann unverändert. **„Ja“** schiebt den
formatierten Befund beiseite und lässt SpeechMagic neu erkennen, also nie „Ja“.
Live: **ja**, seit heute 11:23 auf dem Roboter (Brücke 2.5.41/Roboter 2.5.46, KaiScribe unverändert 3.35.34). Neue Befunde
werden als „digitales Diktat“ markiert. „Diktat vorhanden“ bleibt, der Hinweis kommt nicht mehr.
Betroffen seit 20.10.: 92 Befunde, 75-mal sah die Schreibkraft den Hinweis. Ältere Befunde (bis heute 11:23) können ihn
beim erneuten Öffnen noch zeigen, dann „Nein“.
Am Testpatienten geprüft. Ob der Hinweis am Schreibkraft-PC wirklich weg ist, prüft morgen Abend eine Kontrolle am ersten echten Fall.
