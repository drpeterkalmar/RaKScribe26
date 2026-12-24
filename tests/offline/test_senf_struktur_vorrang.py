"""Gate senf-struktur-vorrang-n1 (Peter 02.12.2026, Foto SpeechMagic RH 44 fuss2: „Senfstruktur ist suboptimal“).

SpeechMagic-Rahmen und Senf-Feld zeigen dasselbe Soll-Bild: Titel · Befund · Nebenbefund · Ergebnis · Leerzeile ·
Sammelblock (⚠ Prüfen, IB Lab) · Vergleich am Ende. Bis 3.33.13 fiel bei SM_IBL JEDE „IB Lab: …“-Zeile aus dem Rahmen
(RH 44: kein Sammelblock); jetzt nur noch für Module, zu denen SM_IBL selbst einen Satz einfügt (keine Dopplung), und
SM_IBL lässt ein Modul aus, dessen Zeile schon im Rahmen steht. Ablage = Ausgabe der VM (ris-mods opus_senf
senf_abgleich 1.7, RH-44-artig, anonymisiert/synthetisch).  Aufruf: python3 tests/offline/test_senf_struktur_vorrang.py"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import senf_anzeige as S  # noqa: E402
import sm_einfuegen as M  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else detail)
    fails += (not ok)


R0, R1 = M.rahmen()
ABLAGE = json.loads(r'''{
 "v": 2,
 "nr": "20261123044",
 "eintraege": [
  {
   "id": "f_00000000a044",
   "status": "fertig",
   "zeit": "2026-12-02T09:40:00",
   "art": "Röntgen",
   "untersuchung": "fuss2",
   "titel": {
    "fuss2": "Röntgen beider Füße in 2 Ebenen"
   },
   "befund": "auffaellig",
   "zeilen": [
    "RH 4 · fuss2 · Befund: Hallux valgus beidseits, gering- bis mäßiggradig, mit medialer Pseudoexostose am Metatarsale-I-Köpfchen; Gelenkspalt MTP I beidseits erhalten. Keine Fraktur, keine Osteolyse, übrige Gelenke altersentsprechend; kleine Ossikel lateral der MTP-V-Gelenke beidseits am ehesten akzessorische Sesambeine.",
    "RH 4 · fuss2 · Ergebnis: Hallux valgus beidseits, gering- bis mäßiggradig.",
    "RH 4 · Vergleich: ohne Voraufnahme"
   ]
  },
  {
   "id": "a_6766fb1c96d4",
   "status": "fertig",
   "zeit": "2026-12-02T09:40:00",
   "art": "Abgleich",
   "befund": "",
   "zeilen": [
    "⚠ Prüfen: Senf Hallux valgus beidseits, gering- bis mäßiggradig – FROG Hallux-valgus-Winkel normal (re. 14°, li. 14°)"
   ],
   "pruefen": true,
   "abgleich": [
    {
     "art": "zusatz",
     "modul": "frog",
     "text": "IB Lab: FROG Digitus quintus varus rechts"
    },
    {
     "art": "pruefen",
     "modul": "frog",
     "text": "⚠ Prüfen: Senf Hallux valgus beidseits, gering- bis mäßiggradig – FROG Hallux-valgus-Winkel normal (re. 14°, li. 14°)"
    }
   ],
   "sig": "6a37f7473bc621b0",
   "vorrang": {
    "basis": "4f2a5cf69604",
    "zeilen": [
     "RH 4 · fuss2 · Befund: Gelenkspalt MTP I beidseits erhalten. Keine Fraktur, keine Osteolyse, übrige Gelenke altersentsprechend.",
     "RH 4 · fuss2 · Nebenbefund: Kleine Ossikel lateral der MTP-V-Gelenke beidseits am ehesten akzessorische Sesambeine.",
     "RH 4 · fuss2 · Ergebnis: siehe IB Lab.",
     "RH 4 · Vergleich: ohne Voraufnahme"
    ],
    "feld": [
     "RH 4 · fuss2 · Befund: Gelenkspalt MTP I beidseits erhalten. Keine Fraktur, keine Osteolyse, übrige Gelenke altersentsprechend.",
     "RH 4 · fuss2 · Nebenbefund: Kleine Ossikel lateral der MTP-V-Gelenke beidseits am ehesten akzessorische Sesambeine.",
     "IB Lab: FROG Digitus quintus varus rechts.",
     "RH 4 · fuss2 · Ergebnis: siehe IB Lab.",
     "RH 4 · Vergleich: ohne Voraufnahme"
    ],
    "auffaellig": false,
    "module": [
     "frog"
    ],
    "gestrichen": 2
   }
  }
 ],
 "status": "fertig",
 "befund": "auffaellig",
 "zeilen": [
  "⚠ Prüfen: Senf Hallux valgus beidseits, gering- bis mäßiggradig – FROG Hallux-valgus-Winkel normal (re. 14°, li. 14°)",
  "RH 4 · fuss2 · Befund: Gelenkspalt MTP I beidseits erhalten. Keine Fraktur, keine Osteolyse, übrige Gelenke altersentsprechend.",
  "RH 4 · fuss2 · Nebenbefund: Kleine Ossikel lateral der MTP-V-Gelenke beidseits am ehesten akzessorische Sesambeine.",
  "RH 4 · fuss2 · Ergebnis: siehe IB Lab.",
  "RH 4 · Vergleich: ohne Voraufnahme"
 ],
 "senf_original": [
  "RH 4 · fuss2 · Befund: Hallux valgus beidseits, gering- bis mäßiggradig, mit medialer Pseudoexostose am Metatarsale-I-Köpfchen; Gelenkspalt MTP I beidseits erhalten. Keine Fraktur, keine Osteolyse, übrige Gelenke altersentsprechend; kleine Ossikel lateral der MTP-V-Gelenke beidseits am ehesten akzessorische Sesambeine.",
  "RH 4 · fuss2 · Ergebnis: Hallux valgus beidseits, gering- bis mäßiggradig.",
  "RH 4 · Vergleich: ohne Voraufnahme"
 ],
 "zeilen_feld": [
  "⚠ Prüfen: Senf Hallux valgus beidseits, gering- bis mäßiggradig – FROG Hallux-valgus-Winkel normal (re. 14°, li. 14°)",
  "RH 4 · fuss2 · Befund: Gelenkspalt MTP I beidseits erhalten. Keine Fraktur, keine Osteolyse, übrige Gelenke altersentsprechend.",
  "RH 4 · fuss2 · Nebenbefund: Kleine Ossikel lateral der MTP-V-Gelenke beidseits am ehesten akzessorische Sesambeine.",
  "IB Lab: FROG Digitus quintus varus rechts.",
  "RH 4 · fuss2 · Ergebnis: siehe IB Lab.",
  "RH 4 · Vergleich: ohne Voraufnahme"
 ],
 "weitere_laufen": false,
 "zeit": "2026-12-02T09:40:00",
 "senf_befund": "auffaellig"
}''')
PRUEF = ("⚠ Prüfen: Vorschlag Hallux valgus beidseits, gering- bis mäßiggradig – FROG Hallux-valgus-Winkel normal "
         "(re. 14°, li. 14°)")
FROG = "IB Lab: FROG Digitus quintus varus rechts"
BLOCK = ["Röntgen beider Füße in 2 Ebenen:",
         "Befund: Gelenkspalt MTP I beidseits erhalten. Keine Fraktur, keine Osteolyse, übrige Gelenke altersentsprechend.",
         "Nebenbefund: Kleine Ossikel lateral der MTP-V-Gelenke beidseits am ehesten akzessorische Sesambeine.",
         "Ergebnis: siehe IB Lab."]

z = M.senf_zeilen(ABLAGE, True, ibl_module=set())
check("SM_IBL ohne FROG-Satz: Rahmen = Soll-Bild RH 44 (Befund/Nebenbefund/Ergebnis, Sammelblock mit ⚠ + IB Lab, "
      "Vergleich am Ende)",
      # senf-sm-ibl-block-doppelt-n1: ⚠ ganz oben; im SM-Rahmen keine Leerzeilen (kaiscribe-sm-becken-n1)
      z == ("fertig", [PRUEF] + BLOCK + ["IB Lab:", FROG, "Vergleich: ohne Voraufnahme", R1]), "\n".join(z[1]))
check("… ohne SM_IBL genauso", M.senf_zeilen(ABLAGE, False) == z, M.senf_zeilen(ABLAGE, False))
z2 = M.senf_zeilen(ABLAGE, True, ibl_module={"frog"})
check("SM_IBL fügt FROG selbst ein → nur die FROG-Zeile fehlt im Rahmen, Sammelblock (⚠) bleibt",
      z2 == ("fertig", [PRUEF] + BLOCK + ["Vergleich: ohne Voraufnahme", R1]), "\n".join(z2[1]))
check("SM_IBL-Module unbekannt (None) → wie bis 3.33.13 (IB-Lab-Zeile weg)", M.senf_zeilen(ABLAGE, True) == z2)
zu, t = S.anzeige(ABLAGE)
f = t.split("\n")
check("Senf-Feld: dieselbe Gliederung ohne Rahmen (Kopf „RH n · Vergleich“ wie bisher)",
      zu == "fertig" and f == [PRUEF, "", BLOCK[0]] + ["RH 4 · fuss2 · " + x for x in BLOCK[1:]]
      + ["", "IB Lab:", FROG, "RH 4 · Vergleich: ohne Voraufnahme"], f)
check("Modul einer Zeile", M.ibl_modul(FROG) == "frog" and M.ibl_modul("IB Lab: KL 3 re.") == "koala"
      and M.ibl_modul("IB Lab: RBfracture Fraktur Radius") == "rbfracture" and M.ibl_modul("IB Lab: xyz") is None
      and M.ibl_module_von([("ibl:202612020441_frog", ["x"])]) == {"frog"})

# ── Wächter: Zeile steht schon im Rahmen → SM_IBL fügt FROG nicht noch einmal ein ──
import tempfile, types  # noqa: E401,E402


# Uhr + Api wörtlich wie tests/offline/test_sm_einfuegen.py (Attrappe ohne Windows)
class Uhr:
    def __init__(self):
        self.t = 1_000_000.0

    def __call__(self):
        return self.t


class Api:
    """Attrappe: ein SpeechMagic-Fenster mit Textfeld; einfuegen hängt ans Ende und setzt den Cursor zurück."""

    def __init__(self, uhr):
        self.uhr = uhr
        self.procs, self.wins = [], []
        self.texte = {}
        self.cursor = {}
        self.mikro = "frei"
        self.einfuege_aufrufe = []
        self.clip = "Arzt-Zwischenablage"

    def sm_pids(self):
        return [p[0] for p in self.procs]

    def prozess_info(self, pid):
        return next(((p[1], p[2]) for p in self.procs if p[0] == pid), None)

    def fenster(self):
        return list(self.wins)

    def textfeld(self, hwnd):
        return f"E{hwnd}"

    def text(self, edit):
        return self.texte.get(edit)

    def mikrofon(self):
        return self.mikro

    def pegel(self):
        # kaiscribe-sm-senf-diktatpause-n1: Sprachpegel der CASSpeechMagic-Aufnahme (Peak, Sitzungen); Standard still
        self.pegel_aufrufe = getattr(self, "pegel_aufrufe", 0) + 1
        p = self.pegel_wert(self.uhr.t) if callable(getattr(self, "pegel_wert", None)) else getattr(self, "pegel_wert", 0.0)
        return (p, getattr(self, "sitzungen", 1)) if p is not None else (None, 0)

    def marken_entfernen(self, edit, marken):
        t = self.texte.get(edit, "")
        n = sum(t.count(m) for m in M.RAHMEN_ZEILEN) + t.count(M.MARKE_KURZ)   # Nachtrag 2: Rahmenzeilen + alte Marken
        self.texte[edit] = M.ohne_marken(t)
        return True, n, ""

    def einfuegen_vor(self, edit, text, zeile):
        """Nachtrag 2: Zeile(n) vor die letzte Rahmen-Endzeile (bestehender Rahmen, nie ein zweiter)."""
        self.einfuege_aufrufe.append((edit, text))
        t = self.texte.get(edit, "")
        i = t.rfind(zeile)
        if i < 0:
            return False, "Rahmen-Ende nicht gefunden"
        i = max(t.rfind("\r", 0, i), t.rfind("\n", 0, i)) + 1
        self.texte[edit] = t[:i] + text.replace("\r\n", "\n") + "\n" + t[i:]
        return True, ""

    def einfuegen(self, edit, text):
        self.einfuege_aufrufe.append((edit, text))
        vor = self.cursor.get(edit, 0)
        alt_clip = self.clip
        self.clip = text
        self.texte[edit] = self.texte.get(edit, "") + text.replace("\r\n", "\n")
        self.cursor[edit] = vor               # Cursor des Arztes zurück
        self.clip = alt_clip                  # Zwischenablage zurück
        return True, ""




uhr = Uhr()
api = Api(uhr)
cfg = types.SimpleNamespace(sm_senf=["kp"], sm_ibl=["kp"], senf_ordner="S", ibl_ablage="IBL",
                            sm_schalter_ordner=tempfile.mkdtemp())
ibl_box = {"l": []}
FROG_BAUSTEIN = {"accno": "202612020441", "modul": "frog"}
logs = []
w = M.Waechter(api, cfg, M.Merker(tempfile.mkdtemp(), None, jetzt=uhr), log=logs.append, warnen=lambda nr, t: None,
               jetzt=uhr, lese_senf=lambda o, nr: ("da", ABLAGE), lese_ibl=lambda o, nr: ibl_box["l"],
               existiert=lambda p: p.endswith(M.SM_FREIGABE_DATEI))
orig_ibl_zeilen = M.ibl_zeilen
M.ibl_zeilen = lambda liste, *a, **k: [("ibl:202612020441_frog", ["Digitus quintus varus rechts."])] if liste else []


def takte(n, s=0.5):
    for _ in range(n):
        uhr.t += s
        w.takt()


takte(1)
api.procs.append((7, uhr.t - 1, r'"C:\casmed\SpeechExec4\CASSpeechMagic.exe" -p 1 -d 20261202 -n 44 -u kp -h x -a i'))
api.wins.append((100, 7, "CASOnline Diktat - Test *** User: kp"))
api.texte["E100"] = "Diktat vom Arzt."
takte(8)
t1 = api.texte["E100"]
check("Wächter: SM_IBL hat (noch) nichts zu FROG → FROG-Zeile im Rahmen-Sammelblock", FROG in t1 and R1 in t1 and R0 not in t1, t1)
ibl_box["l"] = [FROG_BAUSTEIN]                 # FROG-Satz kommt später in der IB-Lab-Ablage an
takte(60, 1.0)
t2 = api.texte["E100"]
check("… später kommender SM_IBL-Satz zu FROG wird NICHT zusätzlich eingefügt (keine Dopplung)",
      "Digitus quintus varus rechts." not in t2.replace(FROG, "") and t2.count(FROG) == 1
      and any("schon im Senf-Rahmen" in x for x in logs), (t2, logs))
M.ibl_zeilen = orig_ibl_zeilen

print(f"\n{'ALLE GRÜN' if not fails else f'{fails} FEHLER'}")
sys.exit(1 if fails else 0)
