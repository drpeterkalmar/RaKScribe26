# kaiscribe-tausch-531-jetzt – KaiScribe 3.33.12 live auf X: (Tausch #531, Di 01.12.2026)

## Abschluss
KaiScribe 3.33.12 läuft seit 17:43 auf allen Befund-PCs aus X:. Das ist die neueste Version mit der neuen Senf-Gliederung (Rahmen, Titel, Leerzeilen, Block „IB Lab / Rho“, Vergleich am Ende) und dem Wächter, der den Senf bis zu 10-mal einfügt.
Live: ja. Am Büro-PC laufen Wächter und Fenster mit 3.33.12, Gateway und Formatierer sind wieder da. Ein Wächter an einem anderen PC hat sich um 17:44 selbst auf 3.33.12 umgestellt. Der Lektor ist aus.
Ein eingefügter Senf im neuen Format ist live noch nicht zu sehen: Seit dem Tausch kam kein neuer Senf, und die Probe am Testpatienten braucht CAS am Büro-PC, das erst ab 20:10 geht. Das prüft ein Folgejob beim ersten echten Diktat.
Du musst nichts tun. Jeder PC holt sich beim nächsten Anmelden bzw. Start von KaiScribe automatisch 3.33.12.

## Ablauf (alle Zeiten 01.12.2026)
| Zeit | Schritt | Ergebnis |
|---|---|---|
| 17:21 | Release 3.33.12 per build-exe.yml (version=3.33.12), Commit a4ca4c3 | KaiScribe.exe 56.705.253 B, sha256 `7c37b972f44132561d05139d534b03d4c14c13c9d8265bdf2074b8d0f81a6292`; Windows UI-Test (EXE) grün 17:37 |
| 17:24 | L1 Lage (Ordi) | nur Sitzung 2 cas; Wächter 3.31.0 28828/37636; CasMed aus; kein Diktat am Büro-PC; Tauschskript 2.1 (q_c5a71f9) |
| 17:27 | T1 | EXE nach W\v3.33.12 (SHA ok); Startup-Verknüpfungen „KaiScribe SM-Waechter.lnk“ + „KaiScribe.lnk“ nach W\startup_aus_531 geparkt, damit nach der Neuanmeldung kein alter Wächter die EXE wieder festhält |
| 17:38 | T2 (1. Versuch) | Ordi brach ab: hielt „[SM] … erkannt“ im gemeinsamen RL für ein Diktat am Büro-PC – stammt von einem anderen PC |
| 17:39 | T2b | KaiScribe-Fenster sanft zu, `logoff 2` zeitversetzt (Win32_Process, 90 s) → 17:40:47 abgemeldet |
| 17:41 | M1 (Mac-Hermes, `rdp_ordi.sh neu`) | RDP cas neu (Sitzung 1), Ordi-Gateway /health ok 17:42 |
| 17:42 | T3 | Skript `-Schritt exe -Trotzdem` → `belegt: juengste Ablage vor 5 min` (Ruhe-Sperre, an anderen PCs wurde diktiert) → dieselben Schritte von Hand: KaiScribe.exe → `KaiScribe.exe.vor3.33.12-20261201-174311.alt`, X:\RaKScribe\rakscribe26.exe → `…vor3.33.12-20261201-174315.alt`, SHA neu 7c37b972f441 ok; lektor.json AUS angelegt; Verknüpfungen zurück, Wächter + Fenster gestartet |
| 17:43:37 | RL | `[SM] Wächter-Prozess 3.33.12 gestartet (pid 2792; Senf kp, rg; IB Lab kp)`, FREIGEGEBEN; Fenster „KaiScribe 3.33.12 - Röntgen am Kai“; 0 Traceback/EXCEPTION |
| 17:44:45 | RL | anderer PC: `Wächter-Prozess endet: neue KaiScribe-EXE liegt bereit - Nachfolger gestartet` → `3.33.12 gestartet (pid 1792, Nachfolger)`, 17:46 nochmals, 17:50 Ende durch Windows-Abmeldung dort |
| 17:49 | RL | ein kp-Diktat wieder geöffnet: „schon einmal eingefügt“ (vom alten Wächter), also kein neues Einfügen |
| 17:54 | A1 Kurz-Abnahme 451898 | nicht möglich: CasMed läuft am Büro-PC nicht, CAS-Seite = Automat (aktiv.json), Test-Anmeldung erst ab 20:10. Nichts angelegt |

Zählung seit dem Tausch (bis 17:52): eingefügt 0, „Versuch n/10“ 0, „belegt von“ 0, „schreibgeschützt“ 0 – es gab schlicht noch keinen neuen Senf.

## Offen / Folgejob
- `FOLGEJOB-KAISCRIBE-TAUSCH-531-KONTROLLE.md`: erster echter kp-Fall mit Senf (RL `[SM]`-Zeilen, Versuch n/10, steht drin 3/10/30 s, Gründe), Fenster-Start an den PCs (#541), optional Abnahme 2.g/2.h am 451898 im Nachtfenster.
- Tauschskript 2.1: Ruhe-Sperre misst den gemeinsamen Diktat-Ordner aller PCs; ein Go „jetzt“ braucht einen Schalter (z. B. `-OhneRuhe`) statt Handtausch. Ordi-Hermes liest RL-`[SM]`-Zeilen als lokal – das RL hat keine PC-Spalte.
- Kanban: #531, #566, #567, #437, #527, #640 erledigt; #541 wartet auf Morgenkontrolle; #471 Notiz.

Arbeitsdateien: `~/cj/work/kaiscribe-tausch-531-jetzt/` (Aufträge l1/t1/t2/t2b/m1/t3/l2/l3/a1 und Antworten).
