# „Titel …“ nimmt keinen bestätigten Satz mehr weg (kaiscribe-titel-normalsatz-n1, 02.01.2027)

Karte #1010. Beispiel (rg, erfundenes Diktat): „Mäßige Gonarthrose.“ + „Titel Kniegelenk rechts.“

## Ursache
Georgs bestätigte Wahl „bleibt“ gilt für „Kniegelenk in 2 Ebenen“. Nach „Titel …“ heißt der Abschnitt anders als im Gerüst. Die Regelkette
ordnete beide nur über den gleichen Titel zu, fand nichts, und der Satz „Normale Form und Stellung …“ fiel weg. Dasselbe geschah, wenn der
Titel von Hand geändert war, und an der Wirbelsäule mit den Sätzen „Ansonsten die kortikalen Randkonturen …“ und „Ansonsten normale Lordose …“.

## Änderung
- `wortlaut_regeln._paare`: ein umbenannter Abschnitt gehört zum einzigen übrigen Abschnitt des Gerüsts, bei mehreren zum einzigen derselben Region.
- `wortlaut_regeln.vorlage_angleichen`: die Schlussschritte für „Ansonsten …“ bekommen die Vorlage mit derselben Überschrift.

## Prüfung
- 641 Zeilen der Wortlautliste, je ohne Titel, mit „Titel …“ und mit Titel von Hand: vorher 70 bzw. 38 abweichende Texte, jetzt 6 bzw. 0.
  Ohne Titelwechsel ist kein Text anders als vorher.
- Die 6 übrigen: N. ulnaris mit dem künstlichen Titel „… des N. ulnaris gesamt“; das wird nicht als Titelbefehl ausgeführt. Übliche Titel
  („Titel Sonographie des N. ulnaris links.“) gehen. War schon vorher so, nicht geändert.
- Soll-Fälle 1880/1880, neu: TN-KNIE, TN-KNIE-OHNE-TITEL, TN-KNIE-ORDI, TN-LWS-SKOLIOSE, TN-HWS-OSTEOCHONDROSE (Regel `titel-nur-ueberschrift`).
- kp: 1771 Fälle in Übung und Ordi unverändert. Ordi = Übung (rg) grün.
- CI „Tests“ zu 0e4c400 grün (samt Ordi/Übung-Parität).

## Offen
Volle Freigabe, Einspielen in die Übung und Live-Beleg: Folgeauftrag `kaiscribe-titel-normalsatz-n1-einspielen` (Mac). Am 02.01. um 14:01 lief dort
noch die Freigabe von 3.35.153; zwei gleichzeitig sind nicht erlaubt. Karte #1010 wird dort nach dem Live-Beleg auf fertig gesetzt.
Diese Arbeit hat an der Ordi nichts geändert. Der Code gilt für Übung und Ordi gleich; er kommt erst mit einem Ordi-Tausch ab 3.35.154 dort an.

## Abschluss
Der Fehler ist behoben, aber noch nicht in der Übung.
Nach „Titel Kniegelenk rechts.“ bleibt der Satz „Normale Form und Stellung der dargestellten Skelettabschnitte.“ stehen.
Derselbe Fehler steckte an der Wirbelsäule bei den Sätzen mit „Ansonsten …“. Auch das ist behoben.
Alle automatischen Prüfungen sind grün, bei Peter ändert sich nichts.
Die Übung bekommt die neue Fassung mit dem nächsten Einspielen. Der Auftrag dafür ist eingereiht, davor sind zwei andere dran.
An der Ordi wurde nichts geändert.
