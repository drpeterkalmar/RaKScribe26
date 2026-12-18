# Bericht kaiscribe-uebung-ferien-viele-tage-n1-kontrolle (18.12.2026, Hetzner)

## 1. Grundstock-Lauf
- `\RaK\RaK-UebFerien-grundstock` lief 16:06–21:13 durch, ohne Hänger. Ende: `AUFFRISCHEN fertig tage=51 faelle=5400 von=20261001 bis=20261218`.
  Alle 51 Tage ohne Spiegel-Fehler. Aufgabe danach unregistriert (keine `RaK-UebFerien-*`-Aufgabe mehr auf der VM).
- „geruest mit Fehlern“ im Log, harmlos: (a) 03.12. für die alten Fassungen 3.35.30/32/33 (nicht mehr in `versionen\`, Quelle ohne
  kompakt.py); (b) 17./18.11. Fassung 3.35.59 `PermissionError` beim Ersetzen, weil der 20:45-Cron dieselbe Datei gleichzeitig schrieb –
  die Datei ist vorhanden. Jeder Tag hat Gerüst für alle 5 Fassungen + prog → `geruest.py --alle` war nicht nötig.

## 2. Bestand (bestand_uf.py, 21:58)
51 Tage, 01.10.–18.12.2026, **5.400 Fälle**: kp 3.206 · rg 2.194 · **Röntgen 2.711** · **Sono 957** · Mammo 1.311 · DEXA 659
(Kombis zählen in jeder ihrer Arten). Alle Ziele erfüllt (≥ 30 Tage, ≥ 2.000 Fälle, ≥ 1.500 Röntgen, ≥ 400 Sono).
38 Tage ohne Senf-Vorschlag (alles vor ~23.11. sowie einzelne Tage danach). Kleine Tage (Herbstferien) z. B. 16.10. 15, 27.10. 13, 28.10. 12 Fälle.

## 3. Cron dca0d148f07b
- 06:02 grün (9 Tage). **20:45-Lauf (Ende 21:28) rot**: erster Lauf mit „jüngste 10 + 2 reihum“, 12 Tage, 1.288 Fälle, 2 abweichend
  (15.12. RH76, RH82: Prüfzeilen). Beim Einzel-Nachlauf (nach Ende des Grundstocks) wieder rot → kein Zusammenstoß, echter Unterschied.
- Ursache: `befund_kette.py` auf der VM war noch ohne die Korrektur von main (dd4b77e, rh43-einspielen, heute 19:23): Übung baute den
  IblKontext strenger als die EXE (`hat_inhalt`), der Seiten-Beleg (Hüft-TEP + HIPPO) fehlte → Prüfzeilen anders.
- Behoben: main-Fassung von `befund_kette.py` (SHA256 c455ca6c…) nach `C:\RaK\kaiscribe_uebung\prog\` (alte gesichert:
  `prog_vor_ferien_20261218-1604\befund_kette.py.vor_kontrolle_20261218`). Vorher Probe in Kopie: 15.12. 174/174 gleich.
  Voller Gate-Lauf danach: **PARITAET GESAMT 12 Tage, 1.288/1.288 gleich, Öffnen 2.596/2.596 – GRÜN**.
  Übungsdienst (`RaK KaiScribe Uebung`, Port 18555) neu gestartet, damit die Web-Übung dieselbe Fassung nutzt (läuft, antwortet mit 401 = Anmeldung).
- Die übrigen Dateien auf der VM bleiben bis zum nächsten `einspielen` wie sie sind (dort kommt auch die paritaet.py von main).

Arbeitsdateien: ~/cj/work/kaiscribe-uebung-ferien-viele-tage-n1/ (task_uf.ps1, bestand.py). Ausgaben auf der VM:
C:\RaK\tmp\uebferien\grundstock.txt, gate.txt, par1215*.txt. Kein CAS-Schreiben, nichts gelöscht außer der eigenen Probekopie C:\RaK\tmp\uf_par.

## Abschluss
Die Übung ist fertig aufgefüllt: 51 Ordi-Tage vom 1. Oktober bis 18. Dezember mit 5.400 Fällen.
Davon hat kp 3.206 und rg 2.194 Fälle befundet.
Nach Art: 2.711 Röntgen, 957 Sono, 1.311 Mammo und 659 DEXA (Kombinationen zählen bei jeder Art mit).
Der Auffüll-Lauf ist ohne Fehler durchgelaufen und wurde danach aufgeräumt.
Die Abendprüfung war heute bei 2 von 1.288 Fällen rot: die Übung zeigte dort andere Prüfzeilen als das Programm.
Die Korrektur dafür ist jetzt auch in der Übung; die Prüfung ist wieder grün (1.288 von 1.288 gleich).
Ab jetzt kommt jeden Abend der neue Ordi-Tag dazu.
