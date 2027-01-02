# KaiScribe: Grad beim Nachbefunden freigeben und in die Übung einspielen (kaiscribe-nachdiktat-grad-n1-einspielen)

Ziel: In der Übung folgt bei Georg (rg) der Grad in der Beschreibung, wenn er ihn per Nachdiktat im Ergebnis ändert; die Ordi bekommt dieselbe Version.
Besteller: Georg Riegler, 02.01.2027 07:05 „Ja so machen“. Zuerst lesen: BERICHT-KAISCRIBE-NACHDIKTAT-GRAD-N1.md. Code auf main ab VERSIONSNR.

1. Erst nach `kaiscribe-uebung-0101-einspielen-n2` und `kaiscribe-nachdiktat-mamma-dexa-n1-einspielen-n2`. Nie zwei Freigaben gleichzeitig, nie eine ältere Fassung
   über eine neuere. Neuesten Stand von main nehmen; CI „Tests“ muss dafür grün sein. Ist eine Version ab VERSIONSNR schon freigegeben und live: nur Punkt 4 und 5.
2. Volle Freigabeprüfung (`tools/uebung/freigabe.py` samt Browser, Ordi-EXE und Windows-Oberfläche), nichts abkürzen.
3. Übung: nicht Mo 06:30–09:30, erst nach 15 Minuten ohne Eingabe von Georg. Eingaben vorher sichern, nachher Anzahl und Inhalt vergleichen. Rückweg notieren.
   „Heute live“ braucht das Release als „Latest“.
4. Beleg im Browser an der laufenden Übung als rg, mit einer Kopie und `&probe`, ohne Abgabe, Georgs Abgaben nicht verändern. Übungstag 26.12., RH1:
   - „Ersetze die mäßiggradige Gonarthrose durch geringgradige Gonarthrose“ → Befund „Geringe Gelenksspaltverschmälerung medial.“, Ergebnis „Geringgradige
     Gonarthrose medial.“, übriger Text Zeichen für Zeichen gleich, unten „Im Befund mitgeändert: …“, keine rote Zeile. Ist der Ausgangstext durch seine Abgabe
     anders, die Kopie mit dem Ausgangstext verwenden.
   - „Rückgängig“ → beides zurück. Dasselbe mit Markierung „Mäßiggradige“ überdiktiert und mit „Korrigiere geringgradig“ am Cursor.
   - Im Ergebnis von Hand „Geringgradige“ tippen → Befund unverändert, Hinweis unten.
   - kp: Ansicht und Fall wie vorher.
5. Ordi: kein eigener Tausch. Rechtzeitig freigegeben → geht mit dem normalen Tausch 04.–06.01. ab 17:35 mit (`claude_job.py nachtrag`, aus einem Job mit
   `env -u CLAUDE_JOB_TAKT_LOKAL`), je Abend nur einer, den Gleichstand nicht verzögern. Wirksam dort erst mit `NACHDIKTAT = rg` nach grüner Abnahme
   `kaiscribe-nachdiktat-vidierliste-n1-abnahme`; dort zusätzlich am Testpatienten prüfen: Grad ersetzen, Rückgängig, EOL.

VERBOTEN: CAS ändern, C-MOVE/C-GET/C-STORE, Klicks an Befund-PCs, Testversand, Mails, Gemini, Patientendaten in Berichten. Repo ist ÖFFENTLICH.
Rot: selbst beheben, sonst Folgejob; nichts halb einspielen.

## Abschluss (deutsch, höchstens 4 Zeilen, für Georg, einfache Worte, ohne Dateinamen)
Seit wann es in der Übung geht, was belegt ist, wann es in die Ordi kommt.
