"""Gate birads-letzter-text-beim-schliessen-n1 (Peter 23.12.2026, RH 117: „Birads buttons fehlen“; im Protokoll „BI-RADS ohne
lesbaren Wert“, im CAS stand die Zahl). Der Wächter las den Text nur 1× je Sekunde – eine Zahl aus der letzten Sekunde vor dem
Schließen fehlte. Dazu Peter 23.12.: „Bitte die birads buttons für alle Ärzte aktivieren“ → übrige Kürzel nur mitlesen.
Geprüft mit Attrappen (kein Windows):
  1. Zahl 0,1–0,9 s vor dem Schließen, 20 Lagen zum Takt, kp, rg und ben17k → immer der fertige Text (alter Weg: fehlte in 2–18).
  2. Im Zweifel nichts: Leselücke > 0,7 s bzw. Text kurz vor dem Ende großteils ersetzt → kein Text, „unsicher“.
     SpeechMagic antwortet beim Schließen nicht mehr (Speichern) → Stand gilt, Alter wird gemeldet.
     Feld beim Schließen geleert → der Text davor (höchstens 1 s alt).
  3. Gleiches Fenster, nächster Patient: nie dessen Text unter der alten Nummer.
  4. Übrige Kürzel: nur lesen – kein Einfügen, kein Übernehmen, kein Merker, keine Warnung, auch wenn Senf/IB Lab bereitliegt
     und ein Rahmen im Text steht; Knie-Diktat → keine Zeile, keine Ablage; Nummer unklar → nur Log-Zeile.
  5. Schalter SM_BIRADS: aus → nichts; Kürzelliste; kp/rg davon unabhängig; Standard alle; waechter_noetig.
  6. Fensterwechsel desselben Diktats und Neustart des Wächters (Übergabe) bei übrigen Kürzeln.
  8. RH 95 (23.12.): letztes Fenster ohne Nummer, erst über die .srd beim Schließen zugeordnet → dessen fertiger Text geht mit.
     Ohne .srd-Beleg, mit anderer .srd oder anderem Titel → nichts.
  7. Echter Thread: liest neben einem blockierten Takt weiter; langsames SpeechMagic → seltener.
Synthetische Texte, keine Patientendaten.  Aufruf: python3 tests/offline/test_sm_birads_letzter_text.py"""
import json, os, pathlib, sys, tempfile, threading, time, types

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import config as C  # noqa: E402
import sm_einfuegen as M  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else detail)
    fails += (not ok)


NR = "20261223117"
OHNE = "Mammographie beidseits.\nErgebnis: Unauffälliger Befund beidseits, Kontrolle empfohlen.\nACR 1, BIRADS "
FERTIG = OHNE + "1"
KNIE = "Röntgen Knie rechts in zwei Ebenen. Gelenkspalt medial verschmälert, kein Erguss, keine Fraktur."


def titel(kz, wer="eins"):
    return f"CASOnline Diktat - Testpatient {wer} *** User: {kz}"


def cmd(n, kz):
    return rf'"C:\casmed\SpeechExec4\CASSpeechMagic.exe" -p 451898 -d 20261223 -n {n} -u {kz} -h wnd_x -a i'


class Uhr:
    def __init__(self):
        self.t = 1_000_000.0

    def __call__(self):
        return self.t


class Api:
    def __init__(self):
        self.procs, self.wins, self.texte, self.aendernd = [], [], {}, []

    def sm_pids(self):
        return [p[0] for p in self.procs]

    def prozess_info(self, pid):
        p = next((p for p in self.procs if p[0] == pid), None)
        return None if p is None else (p[1], p[2])

    def fenster(self):
        return list(self.wins)

    def titel_kurz(self, hwnd):
        return next((t for h, _p, t in self.wins if h == hwnd), "")

    def textfeld(self, hwnd):
        return f"E{hwnd}" if any(h == hwnd for h, _p, _t in self.wins) else None

    def text(self, edit):
        return self.texte.get(edit)

    def mikrofon(self):
        return "frei"

    def pegel(self):
        return 0.0, 1

    def _aendern(self, *a):
        self.aendernd.append(a)
        return True, ""

    einfuegen = einfuegen_vor = _aendern

    def marken_entfernen(self, edit, marken):
        self.aendernd.append(("marken", edit))
        return True, 1, ""


SENF = {"v": 1, "nr": NR, "status": "fertig", "zeit": "2026-12-23T08:00:00", "befund": "auffaellig",
        "zeilen": ["RH 117 · Knie re · TESTBEFUND"], "weitere_laufen": False}


class Lauf:
    def __init__(self, kz="kp", sm_senf=("kp", "rg"), birads=("alle",), senf_da=False, uebergabe=None, uhr=None, api=None, srd=None):
        self.kz, self.uhr, self.api = kz, uhr or Uhr(), api or Api()
        self.lokal, self.merk = tempfile.mkdtemp(), tempfile.mkdtemp()
        cfg = types.SimpleNamespace(sm_senf=list(sm_senf), sm_ibl=list(sm_senf), sm_birads=list(birads), senf_ordner="S",
                                    ibl_ablage=os.path.join(self.lokal, "x"),
                                    sm_schalter_ordner=os.path.join(self.lokal, "Bruecke"))
        self.logs, self.starts, self.warn, self.gelesen = [], [], [], []
        haken = M.birads_haken(self.lokal, log=self.logs.append, python=("py",), skript="sk", existiert=lambda p: True,
                               popen=lambda c, **k: self.starts.append(c), synchron=True, jetzt=self.uhr)

        def lese_senf(o, nr):
            self.gelesen.append(nr)
            return ("da", SENF) if senf_da else ("aus", None)
        self.w = M.Waechter(self.api, cfg, M.Merker(self.merk, None, jetzt=self.uhr), log=self.logs.append, jetzt=self.uhr,
                            lese_senf=lese_senf, existiert=lambda p: p.endswith(M.SM_FREIGABE_DATEI), frist_s=0,
                            sm_text=haken, srd=srd, warnen=lambda *a: self.warn.append(a), uebergabe=uebergabe)
        self.naechster_takt = self.uhr.t

    def bis(self, ziel, lesen=True, schritt=0.06):
        """Zeit läuft: Mitleser alle 0,06 s, Takt alle 0,5 s."""
        while self.uhr.t < ziel - 1e-9:
            self.uhr.t = min(ziel, self.uhr.t + schritt)
            if lesen:
                self.w.mitleser.runde()
            if self.uhr.t >= self.naechster_takt:
                self.naechster_takt = self.uhr.t + 0.5
                self.w.takt()
        return self

    def oeffnen(self, text, hwnd=100, n=117, wer="eins", start=True):
        if not self.api.procs:
            self.api.procs.append((7, self.uhr.t - 3600, cmd(5, self.kz)))
        self.bis(self.uhr.t + 4)
        if start:
            self.api.procs.append((1000 + n, self.uhr.t - 0.05, cmd(n, self.kz)))
            self.w.starts_erfassen()
            self.api.procs = self.api.procs[:1]
        self.api.wins = [(hwnd, 7, titel(self.kz, wer))]
        self.api.texte[f"E{hwnd}"] = text
        return self

    def zu(self):
        self.api.wins = []
        self.api.texte.clear()
        return self

    def ablage(self, nr=NR):
        p = os.path.join(self.lokal, M.SM_TEXT_ORDNER, nr + ".json")
        return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


# 1. Zahl kurz vor dem Schließen
for kz in ("kp", "rg", "ben17k"):
    schlecht, alter = [], []
    for zehntel in range(1, 10):
        for lage in range(20):
            x = Lauf(kz).oeffnen(OHNE)
            zu = x.uhr.t + 5 + lage * 0.05
            x.bis(zu - zehntel / 10)
            x.api.texte["E100"] = FERTIG
            x.bis(zu).zu().bis(zu + 1.2)
            d = x.ablage()
            if not d or d["text"] != FERTIG or d["kuerzel"] != kz or d["stand"]["unsicher"] or len(x.starts) != 1:
                schlecht.append((zehntel, lage, d))
            else:
                alter.append(d["stand"]["alter_ms"])
    check(f"1. {kz}: Zahl 0,1–0,9 s vor dem Schließen (180 Lagen) → immer der fertige Text, ein Start", not schlecht,
          schlecht[:3])
    check(f"1. {kz}: Alter der letzten Lesung in der Ablage (≤ 0,6 s inkl. Warten auf den Takt)",
          alter and max(alter) <= 620 and min(alter) >= 0, (min(alter or [0]), max(alter or [0])))
check("1. Log nennt nur Zahlen, nie Text", any("letzter Text beim Schließen" in z or "nur mitgelesen" in z for z in x.logs)
      and not any("Unauffälliger" in z or "BIRADS 1" in z or "Testpatient" in z for z in x.logs), x.logs)

# 2. im Zweifel nichts
for kz in ("kp", "ben13"):
    x = Lauf(kz).oeffnen(OHNE + "2")
    x.bis(x.uhr.t + 5).bis(x.uhr.t + 0.9, lesen=False)
    x.zu().bis(x.uhr.t + 1.2, lesen=False)
    d = x.ablage()
    check(f"2. {kz}: Leselücke über 0,7 s → Text nicht mitgegeben, Grund steht dabei",
          d and d["text"] == "" and "zu alt" in d["stand"]["unsicher"] and any("UNSICHER" in z for z in x.logs), (d, x.logs))
    x = Lauf(kz).oeffnen(FERTIG)
    x.bis(x.uhr.t + 5)
    x.api.texte["E100"] = None                    # SpeechMagic speichert 3 s lang und antwortet nicht
    x.bis(x.uhr.t + 3).zu().bis(x.uhr.t + 1)
    d = x.ablage()
    check(f"2. {kz}: antwortet beim Speichern 3 s nicht → Stand gilt, Alter ≥ 3000 ms gemeldet, Lücke klein",
          d and d["text"] == FERTIG and not d["stand"]["unsicher"] and d["stand"]["alter_ms"] >= 3000
          and d["stand"]["luecke_ms"] <= 100, d)
    x = Lauf(kz).oeffnen(FERTIG)
    x.bis(x.uhr.t + 5)
    x.api.texte["E100"] = ""
    x.bis(x.uhr.t + 0.3).zu().bis(x.uhr.t + 1)
    d = x.ablage()
    check(f"2. {kz}: Feld beim Schließen geleert → Text davor, vermerkt", d and d["text"] == FERTIG and d["stand"]["geleert"], d)
    x = Lauf(kz).oeffnen(FERTIG)
    x.bis(x.uhr.t + 5)
    x.api.texte["E100"] = "Mammographie anderer Text, der mit dem vorigen gar nichts gemeinsam hat. BIRADS 2"
    x.bis(x.uhr.t + 0.3).zu().bis(x.uhr.t + 1)
    d = x.ablage()
    check(f"2. {kz}: Text kurz vor dem Schließen großteils ersetzt → nichts", d and d["text"] == ""
          and "ersetzt" in d["stand"]["unsicher"], d)

# 3. gleiches Fenster, nächster Patient
for kz in ("kp", "ben13k"):
    schlecht = []
    for lage in range(12):
        for vor in (0.0, 0.06, 0.2):              # neuer Text schon so lange vor dem neuen Titel im Feld
            x = Lauf(kz).oeffnen(FERTIG)
            x.bis(x.uhr.t + 5 + lage * 0.05)
            fremd = "Mammographie links, Zustand nach Operation, Verlaufskontrolle ohne Rezidiv.\nACR 3, BIRADS 2"
            x.api.texte["E100"] = fremd
            x.bis(x.uhr.t + vor)
            x.api.wins = [(100, 7, titel(kz, "zwei"))]
            x.bis(x.uhr.t + 1.2)
            d = x.ablage()
            if not d or d["text"] not in (FERTIG, "") or vor == 0.0 and d["text"] != FERTIG:
                schlecht.append((lage, vor, d))
    check(f"3. {kz}: Text des nächsten Patienten nie unter der alten Nummer", not schlecht, schlecht[:2])

# 4. übrige Kürzel: nur lesen
rahmen = "\n".join((M.RAHMEN_ARTEN["strich"][0], "Knie rechts:", "TESTBEFUND", M.RAHMEN_ARTEN["strich"][1]))
for kz in ("ben13", "ben13k", "ben13r", "ben17", "ben17k", "ben17r", "ben32r"):
    x = Lauf(kz, senf_da=True).oeffnen(FERTIG + "\n" + rahmen)
    x.bis(x.uhr.t + 20)
    x.w.uebernehmen_anfordern()
    x.bis(x.uhr.t + 2)
    sitz = [s for s in x.w.sitzungen.values() if s is not None]
    x.zu().bis(x.uhr.t + 12)
    d = x.ablage()
    check(f"4. {kz}: Kürzel erkannt, Text abgelegt, sonst nichts angefasst (kein Einfügen/Übernehmen/Merker/Senf-Lesen/Warnung)",
          M.diktat_titel(titel(kz)) == kz and d and d["kuerzel"] == kz and not x.api.aendernd and not sitz and not x.gelesen
          and not os.listdir(x.merk) and not x.warn and len(x.starts) == 1, (d, x.api.aendernd, sitz, x.gelesen, x.warn))
x = Lauf("kp", senf_da=True).oeffnen(FERTIG)
x.bis(x.uhr.t + 20)
check("4. Gegenprobe kp: Senf wird weiter eingefügt", any("TESTBEFUND" in str(a) for a in x.api.aendernd), x.logs)
x = Lauf("ben13").oeffnen(KNIE)
x.bis(x.uhr.t + 5).zu().bis(x.uhr.t + 12)
check("4. Knie-Diktat: keine Ablage, kein Start, keine Log-Zeile zum Diktat", x.ablage() is None and not x.starts
      and not any("ben13" in z for z in x.logs), x.logs)
x = Lauf("ben13").oeffnen(FERTIG, start=False)
x.bis(x.uhr.t + 12).zu().bis(x.uhr.t + 2)
check("4. Nummer unklar: keine Ablage, eine Log-Zeile", not x.starts
      and sum("ohne Diktatnummer" in z for z in x.logs) == 1, x.logs)
x = Lauf("ben13")
x.api.procs.append((7, x.uhr.t - 3600, cmd(5, "ben13")))
x.api.wins, x.api.texte = [(100, 7, titel("ben13"))], {"E100": FERTIG}
x.bis(x.uhr.t + 5).zu().bis(x.uhr.t + 2)
check("4. beim Start des Wächters schon offen → nichts", not x.starts, x.logs)

# 5. Schalter
for birads, kz, soll in (((), "ben13", 0), (("ben13",), "ben13", 1), (("ben13",), "ben17k", 0), ((), "kp", 1), ((), "rg", 1)):
    x = Lauf(kz, birads=birads).oeffnen(FERTIG)
    x.bis(x.uhr.t + 5).zu().bis(x.uhr.t + 2)
    check(f"5. SM_BIRADS = {', '.join(birads) or 'aus'}, {kz}: {'ja' if soll else 'nein'}", len(x.starts) == soll, x.logs)
x = Lauf("ben13", sm_senf=()).oeffnen(FERTIG)
x.bis(x.uhr.t + 5).zu().bis(x.uhr.t + 2)
check("5. SM_SENF/SM_IBL leer, SM_BIRADS alle → trotzdem mitgelesen", len(x.starts) == 1, x.logs)


sek = next((z.strip() for z in open(ROOT / "config.ini", encoding="utf-8-sig") if z.startswith("[")), "[Einstellungen]")


def cfg_aus(zeilen):
    p = os.path.join(tempfile.mkdtemp(), "config.ini")
    with open(p, "w", encoding="utf-8") as f:
        f.write(sek + "\n" + zeilen)
    return C.load_config(p)


check("5. config: Standard alle, aus, Liste", cfg_aus("").sm_birads == ["alle"] and cfg_aus("SM_BIRADS = aus\n").sm_birads == []
      and cfg_aus("SM_BIRADS = ben13, ben17k\n").sm_birads == ["ben13", "ben17k"],
      (cfg_aus("").sm_birads, cfg_aus("SM_BIRADS = aus\n").sm_birads))
ns = types.SimpleNamespace
check("5. waechter_noetig: nur SM_BIRADS genügt, alles aus → nein",
      M.waechter_noetig(ns(sm_senf=[], sm_ibl=[], sm_birads=["alle"])) and not M.waechter_noetig(ns(sm_senf=[], sm_ibl=[], sm_birads=[])))

# 6. Fensterwechsel / Neustart
x = Lauf("ben17").oeffnen(OHNE)
x.bis(x.uhr.t + 5)
x.api.wins, x.api.texte = [(101, 7, titel("ben17"))], {"E101": OHNE}
x.bis(x.uhr.t + 4)
x.api.texte["E101"] = FERTIG
x.bis(x.uhr.t + 0.1).zu().bis(x.uhr.t + 2)
check("6. dasselbe Diktat im neuen Fenster → Nummer bleibt, fertiger Text", len(x.starts) == 2 and x.ablage()["text"] == FERTIG,
      (x.logs, x.ablage()))
x = Lauf("ben17").oeffnen(FERTIG)
x.bis(x.uhr.t + 5)
x.api.wins, x.api.texte = [(101, 7, titel("ben17", "zwei"))], {"E101": FERTIG}
x.bis(x.uhr.t + 12).zu().bis(x.uhr.t + 2)
check("6. anderer Titel ohne Startprozess → keine Nummer übernommen", len(x.starts) == 1, x.logs)
x = Lauf("ben17").oeffnen(FERTIG)
x.bis(x.uhr.t + 5)
ue = json.loads(json.dumps(x.w.uebergabe()))
check("6. Diktat offen (Mitlesung) → kein EXE-Wechsel mittendrin", M.diktat_offen(x.w) and len(ue) == 1 and FERTIG not in str(ue), ue)
y = Lauf("ben17", uebergabe=ue, uhr=x.uhr, api=x.api)
y.bis(y.uhr.t + 5).zu().bis(y.uhr.t + 2)
check("6. Neustart des Wächters: Nummer übernommen, nichts eingefügt", len(y.starts) == 1 and y.ablage()["text"] == FERTIG
      and not y.api.aendernd, y.logs)

# 7. echter Thread
x = Lauf("kp")
x.uhr = time.time
api = x.api
api.wins, api.texte = [(100, 7, titel("kp"))], {"E100": OHNE}
mit = M.Mitleser(api)
mit.neu(100, titel("kp"), "kp", NR, time.time())
blockiert = threading.Event()
ruhend = types.SimpleNamespace(takt=lambda: blockiert.wait(5), schnell=lambda: False, mitleser=mit,
                               merker=types.SimpleNamespace(aufraeumen=lambda: None))
th = M.Thread(ruhend, log=x.logs.append).start()
time.sleep(1.5)
api.texte["E100"] = FERTIG
time.sleep(0.25)
api.texte["E100"] = None
m = mit.nehmen(100)
s = m.schluss(time.time())
check("7. Takt blockiert, Mitleser liest weiter: Zahl nach 0,25 s da", s["text"] == FERTIG and not s["unsicher"], s)
check("7. etwa 16 Lesungen je Sekunde, nicht mehr", 5 <= m.n <= 32, m.n)
n0 = [0]


def langsam(edit):
    n0[0] += 1
    time.sleep(0.03)
    return FERTIG


api.text = langsam
mit.neu(100, titel("kp"), "kp", NR, time.time())
time.sleep(2.0)
mit.nehmen(100)
th.stop()
blockiert.set()
check("7. SpeechMagic braucht 30 ms je Lesung → höchstens ~2–3 Lesungen je Sekunde", 2 <= n0[0] <= 7, n0[0])

# 8. zweite Ursache (RH 95): fertiger Text im Fenster ohne Nummer
ANDERS = "Mammographie bds. Drüsenkörper dicht, sonst regelrecht.\nErgebnis: Zysten beidseits.\nACR 3, BIRADS 2"


def rh95(kz, beleg=True, wer="eins", andere=False):
    ablage = {}
    x = Lauf(kz, srd=lambda nr: ablage.get(nr)).oeffnen(OHNE)
    x.bis(x.uhr.t + 6).zu().bis(x.uhr.t + 0.7)
    x.api.wins, x.api.texte = [(101, 7, titel(kz, wer))], {"E101": ANDERS[:-1]}
    x.bis(x.uhr.t + 19.5)
    x.api.texte["E101"] = ANDERS
    x.bis(x.uhr.t + 0.2).zu()
    if beleg:
        ablage["20261223118" if andere else NR] = (4711, 1.0)
    return x.bis(x.uhr.t + 4)


for kz in ("kp", "rg"):
    x = rh95(kz)
    d = x.ablage()
    check(f"8. {kz}: letztes Fenster per .srd zugeordnet → fertiger Text abgelegt, nichts eingefügt",
          len(x.starts) == 2 and d["text"] == ANDERS and not x.api.aendernd and any("war das letzte Fenster" in z for z in x.logs),
          (x.logs, d))
    for was, kw in (("ohne .srd", dict(beleg=False)), (".srd einer anderen Nummer", dict(andere=True)),
                    ("anderer Titel", dict(wer="zwei"))):
        x = rh95(kz, **kw)
        check(f"8. {kz}: {was} → kein zweiter Text", len(x.starts) == 1 and x.ablage()["text"] == OHNE, x.logs)

print(f"\nbirads-letzter-text-beim-schliessen-n1 (Wächter): {'alle grün' if not fails else f'{fails} rot'}")
sys.exit(1 if fails else 0)
