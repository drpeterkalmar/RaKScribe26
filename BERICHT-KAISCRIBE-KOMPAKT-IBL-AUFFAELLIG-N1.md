# Bericht kaiscribe-kompakt-ibl-auffaellig-n1 (17.12.2026)

Kompakt: auffälliges IB Lab bei „unauffälligem“ Senf → Vorschlag statt Satzfragment + 3 roter Zeilen.

## Stand
- Einbau: Commit 33a31b4, Version **3.35.38** (9886946), auf main (auf 3.35.36-Basis, mit 3.35.37 zusammen).
  Auf main liegt inzwischen 3.35.39 (anderer Job, SM-Senf-Block) – enthält diese Änderung mit.
- Gate `tests/offline/test_kompakt_ibl_auffaellig.py`: alle Prüfungen grün (Nachlauf 17.12. nach Kostenbremse-Abbruch).
- Regel `kp-ibl-auffaellig-vorschlag`, 11 Soll-Fälle (RH 34 maskiert, KL 1–4, beidseits, HIPPO mit Baustein,
  gemischt Senf-Erguss + KOALA, Senf nennt Gonarthrose schon → keine Doppelung, RBfracture positiv).
- Rückweg: `config.ini` `KOMPAKT_IBL_VORSCHLAG = aus`.

## Was die Änderung tut
- Senf-Rest ohne Bezug („sonst unauffällig“, „Rest unauffällig“) gilt als unauffällig, steht nie allein als Befund.
- KOALA KL ≥ 2: Normaltext, widersprechende Normalsätze raus, K&L-Satz hinein, Ergebnis je Seite aus der Leistung,
  nie schärfer als KOALA. KL 0/1: Normaltext ohne Hinweis.
- HIPPO/FROG/LAMA/SQUIRREL/PANDA mit Baustein über dieselbe Kette; RBfracture positiv → „Verdacht auf Fraktur im Bereich …“.
- Senf auffällig + IB Lab: IB Lab nur dazu, wenn der Senf das Thema nicht nennt.
- Hinweise: genau EINE Zeile „IB Lab übernommen – bitte prüfen (Titel)“ in der Hinweisleiste; „Senf zu KOALA“,
  „IB Lab: KL 2“ und „Senf ohne Ergebnis“ entfallen. Vorschlag gelb wie Senf-Vorschlag.

## RH 34 vorher / nachher (Röntgen Knie rechts)
- Vorher (3.35.34): Befund „sonst unauffällig“, kein Ergebnis, 3 rote Prüfzeilen.
- Nachher (3.35.38): Normaltext Knie mit „Geringe Osteophytenbildung mit geringer Gelenksspaltverschmälerung und
  geringer Randzuschärfung.“; Ergebnis „Geringgradige Gonarthrose rechts (Arthrose Grad 2 nach Kellgren & Lawrence).“;
  eine Hinweiszeile. Patella-Defilee unverändert Normaltext.

## Live
Nein. Ordi läuft 3.35.34; Tausch erst mit Peters/Georgs Ok (3.35.36-Übung) bzw. auf Peters Wort – der eingereihte
Tausch auf 3.35.39 bringt diese Änderung mit.

## Abschluss
RH 34 (Knie re., KOALA KL 2, Senf „unauffällig“):
- vorher: Befund nur „sonst unauffällig“, kein Ergebnis, 3 rote Prüfzeilen
- jetzt: Knie-Normaltext mit „Geringe Osteophytenbildung mit geringer Gelenksspaltverschmälerung und geringer Randzuschärfung.“,
  Ergebnis „Geringgradige Gonarthrose rechts (Arthrose Grad 2 nach Kellgren & Lawrence).“, eine gelbe Vorschlagsmarkierung und eine Prüfzeile.
Gilt genauso für HIPPO, FROG, LAMA, SQUIRREL, PANDA und RBfracture; kein Text kommt doppelt, wenn auch der Senf etwas meldet.
11 Testfälle grün. Version 3.35.38 (steckt auch in 3.35.39). Live: noch nein, kommt mit dem nächsten freigegebenen Tausch.
