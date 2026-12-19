# kaiscribe-kp-evolution-freigabe-mac (Sa 19.12.2026 02:50–04:15, Mac)

Auftrag `FOLGEJOB-KAISCRIBE-KP-EVOLUTION-FREIGABE-MAC.md` + NACHTRAG (n4-einspielen, 02:55): Schritt 1 entfällt.

## 1. Freigabe-Beleg – schon da (nicht neu erzeugt)
Beleg `docs/freigabe/3.35.61.json` liegt auf main, am **Tag-Stand** erzeugt (n4-einspielen, 02:43).
`freigabe.py ok 3.35.61 --commit 3.35.61` → `FREIGABE 3.35.61 OK freigegeben 2026-12-19T02:43:10`.
Bewusst **kein** `freigabe.py pruefen` auf main (würde den Beleg mit dem main-Stand überschreiben, vm_tausch prüft gegen den Tag).

## 2. Tausch auf X: – belegt
- EXE `gh release download 3.35.61` in leeren Ordner: 57 774 021 B, SHA256 `cba54892…b8846436` = Soll.
- `vm_tausch.py exe 3.35.61 …` 02:55 (Samstag, Fenster offen): Hochladen auf die VM SHA gleich, dann
  `KS_TAUSCH=belegt` – `X:\KaiScribe\Programm\KaiScribe.exe nicht umbenennbar` (CASWS08 hat KaiScribe offen,
  Wächter `CASWS08 zustand=laeuft`). Kein Druck, kein Hart-Beenden.
- X: unverändert **3.35.56** (57 737 052 B, sha e54c160ff885); Rückweg-Sicherung unverändert
  `KaiScribe.exe.vor3.35.56-20261218-051046.alt` (sha 0e75321e7a71). Rückweg-Test entfällt, solange nicht getauscht ist.
- Kette umgestellt: Nachtrag an `kaiscribe-3-35-59-tausch-wiederholen-5` (Server) – Ziel nur noch 3.35.61, inkl.
  Rückweg-Test nach dem Tausch. Glied 5 (03:30) wieder belegt (04:09 `lage`: CASWS08 läuft), Glied 6 wartet ab 05:40
  (UTC 04:40) mit beiden Nachträgen (n5-einspielen: Ziel 3.35.62, sobald dessen Beleg auf main liegt; bis dahin 3.35.61).
  Karte #859 (vorort) bleibt.

## 3. Übung – Heute live 3.35.61, Gate grün
- `vm_uebung.py einspielen` (02:58–03:25): Paket hoch (SHA gleich), **Gate GRÜN**: 12 Tage, 1007/1007 gleich,
  Gerüst beim Öffnen 2032/2032, Gerüst-Soll 3/3, **Soll 209/209**; Lücken nur Hinweis. 3.35.61 gebaut (c944d014),
  live = 3.35.61, älter 3.35.60/59/57/56/55 (3.35.34 entfernt), `tailscale serve :8555` läuft.
- `vm_uebung.py auffrischen` (03:26–04:07): nichts zu bauen, 51 Tage / 5400 Fälle aufgefrischt (Gerüst mit Zeitbudget,
  Rest im nächsten Lauf), **Gate GRÜN** (1007/1007, Öffnen 2032/2032, Soll 209/209).
- Die Übung ist der Ordi damit einen Tausch voraus (X: 3.35.56), bis die Kette tauscht.

## 4. Kontrolle am echten kp-Fall – noch nicht möglich
Samstag, X: noch 3.35.56 → kein kp-Fall mit der Kompakt-Kette. Folgeauftrag `kaiscribe-kp-evolution-kontrolle`
(Server, Mo 21.12. ab 15:00, Brief `FOLGEJOB-KAISCRIBE-KP-EVOLUTION-KONTROLLE.md`): Lage lesen, nächster kp-Fall
(Kompakt-Fenster, Ergebnis je Untersuchung), kp-Messung vorher/nachher → `BERICHT.md` hier daneben.

Rückweg kp ohne neue Version (unverändert): `nur_befund_regeln.json` `kompakt_kette.kuerzel = []`,
`ergebnis_je_untersuchung`/`tagesliste_ordi` kp herausnehmen.

## Abschluss
KaiScribe 3.35.61 ist freigegeben, läuft in der Ordi aber noch nicht.
Am PC CASWS08 ist KaiScribe offen, deshalb lässt sich die Datei nicht tauschen (Versuch 02:55, Samstag).
Der Tausch wird automatisch alle zwei Stunden wiederholt, bis Montag früh; das Ziel ist jetzt 3.35.61.
Die Übung läuft schon mit 3.35.61: alle Prüfungen grün (1007 von 1007 Fällen gleich, 209 von 209 Soll-Fällen).
Die Kontrolle am echten kp-Fall folgt Montag nachmittag, sobald getauscht ist.
👉 CASWS08: KaiScribe schließen (Karte #859), damit der Tausch gelingt – bis Mo 21.12. 06:20.
