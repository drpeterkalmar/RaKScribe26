"""Gate birads-vorbelegen-sm-n1 (Peter 17.12.2026: „ACR und BI-RADS aus dem Mammabefund ins CAS-BI-RADS-Fenster – spart gute
28.000 Mausklicks im Jahr“): Beim Schließen eines SpeechMagic-Diktats mit Nummer legt der Wächter den letzten Text ab und
startet die BI-RADS-Vorbelegung der Brücke (ris-mods bruecke/birads_vorbelegen.py --sm <json>).
Geprüft mit Attrappen (kein Windows):
  1. Mammo-Diktat schließt → <lokal>\\sm_text\\<Nr>.json mit Nummer, Kürzel, Text, eigenen Zeilen; Start
     [pythonw, birads_vorbelegen.py, --sm, <json>]; Log ohne Text.
  2. Kein Mammo-Bezug im Text → keine Ablage, kein Start.
  3. Fortsetzung (dasselbe Diktat im neuen Fenster) → Ablage mit dem NEUEN Text überschrieben, erneuter Start.
  4. Python oder Skript fehlt → Ablage ja, Start nein, eine Log-Zeile.
  5. Haken wirft → Wächter läuft weiter (Log-Zeile), nichts sonst betroffen; ohne Haken (sm_text=None) wie bisher.
  6. Aufräumen: Ablagen älter als 2 Tage weg.
Synthetische Texte, keine Patientendaten.  Aufruf: python3 tests/offline/test_sm_birads_text.py"""
import json, os, pathlib, sys, tempfile, types

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import sm_einfuegen as M  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else detail)
    fails += (not ok)


def cmd(n, kz="kp", d="20261217"):
    return rf'"C:\casmed\SpeechExec4\CASSpeechMagic.exe" -p 451898 -d {d} -n {n} -u {kz} -h wnd_x -a i'


NR = "20261217014"
T1 = "CASOnline Diktat - Testpatient eins *** User: kp"
MAMMO = ("Mammographie beidseits Screening und Mammasonographie beidseits\nSonographie: Beidseits keine Auffälligkeiten.\n"
         "Ergebnis: Fibrozystische Mastopathie beidseits. Kein Hinweis auf Malignität.\nACR: 3 BIRADS: 2")
KNIE = "Röntgen Knie rechts in zwei Ebenen. Gelenkspalt medial verschmälert, kein Erguss, keine Fraktur."


class Uhr:
    def __init__(self):
        self.t = 1_000_000.0

    def __call__(self):
        return self.t


class Api:
    def __init__(self):
        self.procs, self.wins, self.texte = [], [], {}

    def sm_pids(self):
        return [p[0] for p in self.procs]

    def prozess_info(self, pid):
        p = next((p for p in self.procs if p[0] == pid), None)
        return None if p is None else (p[1], p[2])

    def fenster(self):
        return list(self.wins)

    def textfeld(self, hwnd):
        return f"E{hwnd}"

    def text(self, edit):
        return self.texte.get(edit)

    def mikrofon(self):
        return "frei"

    def pegel(self):
        return 0.0, 1

    def einfuegen(self, edit, text):
        self.texte[edit] = self.texte.get(edit, "") + text
        return True, ""

    def einfuegen_vor(self, edit, text, zeile):
        return self.einfuegen(edit, text)

    def marken_entfernen(self, edit, marken):
        return True, 0, ""


def neu(haken_fn="echt", python_da=True, skript_da=True):
    uhr, api = Uhr(), Api()
    lokal = tempfile.mkdtemp()
    cfg = types.SimpleNamespace(sm_senf=["kp"], sm_ibl=[], senf_ordner="S", ibl_ablage=os.path.join(lokal, "x"),
                                sm_schalter_ordner=os.path.join(lokal, "Bruecke"))
    logs, starts = [], []
    py, sk = r"C:\KaiScribe\Py\python\pythonw.exe", r"C:\KaiScribe\Py\diktat\ris-mods\bruecke\birads_vorbelegen.py"

    def ex_haken(p):
        return (p == py and python_da) or (p == sk and skript_da)
    haken = None
    if haken_fn == "echt":
        haken = M.birads_haken(lokal, log=logs.append, python=(py,), skript=sk, existiert=ex_haken,
                               popen=lambda c, **k: starts.append(c), synchron=True, jetzt=uhr)
    elif haken_fn == "wirft":
        def haken(*a):
            raise RuntimeError("kaputt")
    ex = lambda p: p.endswith(M.SM_FREIGABE_DATEI)  # noqa: E731
    w = M.Waechter(api, cfg, M.Merker(tempfile.mkdtemp(), None, jetzt=uhr), log=logs.append, jetzt=uhr,
                   lese_senf=lambda o, nr: ("aus", None), existiert=ex, frist_s=0, sm_text=haken)
    api.procs.append((7, uhr.t - 3600, cmd(5)))
    w.takt()
    return w, api, uhr, logs, starts, lokal


def takte(w, uhr, n, s=0.5):
    for _ in range(n):
        w.mitleser.runde()          # birads-letzter-text-beim-schliessen-n1: eigener Lese-Thread (hier von Hand)
        uhr.t += s
        w.takt()


def diktat(w, api, uhr, text, hwnd=100, n=14):
    takte(w, uhr, 4)
    api.procs.append((21, uhr.t - 0.05, cmd(n)))
    w.starts_erfassen()
    api.procs = [p for p in api.procs if p[0] != 21]
    api.wins = [(hwnd, 7, T1)]
    api.texte[f"E{hwnd}"] = text
    takte(w, uhr, 8)


def ablage(lokal, nr=NR):
    p = os.path.join(lokal, M.SM_TEXT_ORDNER, nr + ".json")
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as f:
        return json.load(f)


# 1. Mammo-Diktat schließt → Ablage + Start
w, api, uhr, logs, starts, lokal = neu()
diktat(w, api, uhr, MAMMO)
check("1. Diktat offen: noch keine Ablage, kein Start", ablage(lokal) is None and starts == [], (starts, logs))
api.wins = []
takte(w, uhr, 2)
d = ablage(lokal)
check("1. beim Schließen: Ablage <Nr>.json mit Nummer, Kürzel und letztem Text",
      d is not None and d["nr"] == NR and d["kuerzel"] == "kp" and d["text"] == MAMMO, d)
check("1. Start [pythonw, birads_vorbelegen.py, --sm, <json>] genau einmal",
      len(starts) == 1 and starts[0][0].endswith("pythonw.exe") and starts[0][1].endswith("birads_vorbelegen.py")
      and starts[0][2] == "--sm" and starts[0][3].endswith(NR + ".json"), starts)
check("1. Log ohne Text (nur Nummer)", any(NR in l and "Vorbelegung gestartet" in l for l in logs)
      and not any("Mastopathie" in l for l in logs), logs)

# 2. Kein Mammo-Bezug → nichts
w, api, uhr, logs, starts, lokal = neu()
diktat(w, api, uhr, KNIE)
api.wins = []
takte(w, uhr, 2)
check("2. Knie-Diktat: keine Ablage, kein Start", ablage(lokal) is None and starts == [], (starts, logs))

# 3. Fortsetzung → neuer Text überschreibt, erneuter Start
w, api, uhr, logs, starts, lokal = neu()
diktat(w, api, uhr, MAMMO)
api.wins = []
takte(w, uhr, 1)
neu_text = MAMMO.replace("BIRADS: 2", "BIRADS: 2\nKontrolle in zwei Jahren.")
api.wins = [(101, 7, T1)]
api.texte["E101"] = neu_text
takte(w, uhr, 8)
api.wins = []
takte(w, uhr, 2)
d = ablage(lokal)
check("3. Fortsetzung erkannt und beim zweiten Schließen neuer Text abgelegt, Start erneut",
      w.fortsetzung_n == 1 and d is not None and d["text"] == neu_text and len(starts) == 2, (w.fortsetzung_n, d, starts, logs))

# 4. Python bzw. Skript fehlt
for py_da, sk_da, wort in ((False, True, "kein pythonw"), (True, False, "Brücken-Skript fehlt")):
    w, api, uhr, logs, starts, lokal = neu(python_da=py_da, skript_da=sk_da)
    diktat(w, api, uhr, MAMMO)
    api.wins = []
    takte(w, uhr, 2)
    check(f"4. {wort}: Ablage ja, Start nein, Log-Zeile", ablage(lokal) is not None and starts == []
          and any(wort in l for l in logs), (starts, logs))

# 5. Haken wirft / kein Haken
w, api, uhr, logs, starts, lokal = neu(haken_fn="wirft")
diktat(w, api, uhr, MAMMO)
api.wins = []
takte(w, uhr, 2)
takte(w, uhr, 4)
check("5. Haken wirft → Log-Zeile, Wächter läuft weiter (Diktat geschlossen geloggt)",
      any("Text-Ablage für BI-RADS: Fehler RuntimeError" in l for l in logs)
      and any("Diktat geschlossen" in l for l in logs), logs)
w, api, uhr, logs, starts, lokal = neu(haken_fn=None)
diktat(w, api, uhr, MAMMO)
api.wins = []
takte(w, uhr, 2)
check("5. ohne Haken: keine Ablage, wie bisher", ablage(lokal) is None and any("Diktat geschlossen" in l for l in logs),
      logs)

# 6. Aufräumen
o = tempfile.mkdtemp()
for name, alter in (("20261210001.json", 3 * 86400), ("20261217001.json", 3600)):
    p = os.path.join(o, name)
    open(p, "w").close()
    os.utime(p, (uhr.t - alter, uhr.t - alter))
n = M.sm_text_aufraeumen(o, jetzt=uhr)
check("6. Ablagen älter als 2 Tage gelöscht, jüngere bleiben", n == 1 and os.listdir(o) == ["20261217001.json"],
      os.listdir(o))

print(f"\nbirads-vorbelegen-sm-n1 (Wächter): {'alle grün' if not fails else f'{fails} rot'}")
sys.exit(1 if fails else 0)
