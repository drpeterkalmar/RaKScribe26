# Bericht senf-struktur-vorrang-n1 (KaiScribe-Teil) – SpeechMagic-Rahmen mit Sammelblock „IB Lab“ (RH 44)

Anlass: Peter 02.12.2026, Foto SpeechMagic RH 44 (fuss2): im Senf-Rahmen nur Titel, eine Fließtext-Zeile und „Vergleich“,
kein Block „IB Lab / Rho:“, obwohl das Senf-Feld ihn zeigte.

Ursache: `sm_einfuegen.senf_zeilen` warf bei aktivem SM_IBL (kp) JEDE Zeile „IB Lab: …“ aus dem Rahmen, damit der
IB-Lab-Satz nicht doppelt in den Brief kommt. Das galt auch, wenn SM_IBL zu diesem Modul selbst nichts einfügt.

## Geändert (Version beim Zusammenführen, enthält 3.33.13)
- `senf_zeilen(..., ibl_module=…)`: Bei SM_IBL fällt eine „IB Lab: <MODUL> …“-Zeile nur noch weg, wenn SM_IBL für GENAU
  dieses Modul selbst Sätze hat (Wächter liest dafür dieselbe IB-Lab-Ablage wie SM_IBL). Sonst bleibt sie im Sammelblock.
  Ist das Modul unbekannt (None), gilt wie bisher: die Zeile fällt weg.
- SM_IBL: Steht die „IB Lab: <MODUL>“-Zeile schon im Senf-Rahmen (Text, offene oder bekannte Senf-Zeilen), kommt der
  SM_IBL-Satz zu diesem Modul nicht zusätzlich (Log „steht schon im Senf-Rahmen – nicht doppelt“).
- Senf-Feld unverändert (zeigte den Sammelblock schon). Reihenfolge im Sammelblock bleibt (⚠ zuerst, Regel RH 109).
- VM-Seite (ris-mods opus_senf senf_abgleich 1.7.0): Befund/Nebenbefund/Ergebnis bleiben nach dem IB-Lab-Vorrang
  erhalten, „⚠ Prüfen“ bei Widerspruch zu einem FROG-Messwert. Kommt mit dem VM-Einspielen.

## Tests
- Neu: `tests/offline/test_senf_struktur_vorrang.py` (RH-44-artige Ablage aus der VM-Logik, Rahmen = Soll-Bild, mit und
  ohne SM_IBL-FROG-Satz, Wächter ohne Dopplung).
- Angepasst (bewusst): `test_senf_struktur.py` v2 (HIPPO-Zeile bleibt, SM_IBL hat keinen HIPPO-Satz),
  `test_sm_einfuegen.py` (KOALA-Zeile bleibt, SM_IBL liefert nur FROG).
- Grün: test_senf_struktur_vorrang, test_senf_struktur, test_senf_je_untersuchung, test_senf_titel, test_sm_einfuegen.
  (`test_senf_anzeige.py` braucht tkinter, am Hetzner nicht lauffähig, wie bisher.)

## Einspielen
Gemeinsamer Tausch mit `kaiscribe-autostart-ueberall-n1-einspielen` (heute ab 17:35, eine EXE mit beiden Änderungen,
Nachtrag dort gesetzt). Abnahme: im rakscribe.log beim ersten kp-Diktat mit IB-Lab-Vorrang ein Rahmen mit „IB Lab:“-Block;
kein doppelter FROG-Satz.
