"""Gate sm-runtimeerror-rg-n1 (17.12.2026, RAKCLIENT04 ab 13:08: jedes rg-Einfügen „Fehler RuntimeError – nichts eingefügt“,
danach bekam das Diktat nie wieder einen Versuch; Meldung und Traceback fehlten im Log).
Geprüft mit Attrappen (Fenster, Einfügen, das eine Ausnahme wirft):
  1. Fehlerzeile mit Meldung (gekürzt, lange Zitate maskiert) + Traceback in die Fehler-Datei des PCs (Kopf für den Melder).
  2. Kein Endgültig-Aus: bis zu 3 neue Versuche, je in der nächsten Pause; klappt einer → genau einmal eingefügt.
  3. Nach 1 + 3 Fehlern: aufgegeben (wie bisher), Log sagt es.
  4. Ausnahme NACH dem Einfügen (Zeilen stehen drin) → gilt als eingefügt, nie doppelt.
  5. Arbeits-Thread nicht startbar (RuntimeError „can't start new thread“) → direkt im Takt eingefügt, einmal geloggt.
  6. Fehler-Datei: rotiert, keine Diktatnummer/kein Text; prozess_lage nennt Threads und Hauptthread.
  7. „Fehler in Folge“ zählt über Diktate, gelungenes Einfügen setzt zurück.
Synthetische Texte, keine Patientendaten.  Aufruf: python3 tests/offline/test_sm_runtimeerror.py"""
import os, pathlib, re, sys, tempfile, threading, types

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import sm_einfuegen as M  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else detail)
    fails += (not ok)


NR = "20261217124"
CMD = r'"C:\casmed\SpeechExec4\CASSpeechMagic.exe" -p 451898 -d 20261217 -n 124 -u rg -h wnd_x -a i'
TITEL = "CASOnline Diktat - Testpatient *** User: rg"
SENF = {"v": 1, "nr": NR, "status": "fertig", "zeit": "2026-12-17T13:08:00", "befund": "auffaellig",
        "zeilen": ["RH 124 · Knie re · TESTBEFUND Gelenkerguss"], "weitere_laufen": False}
tmp = tempfile.mkdtemp()


class Uhr:
    def __init__(self):
        self.t = 1_000_000.0

    def __call__(self):
        return self.t


class Api:
    """Ein SpeechMagic-Fenster; einfuegen wirft `fehler` (die ersten `n_fehler` Aufrufe), auf Wunsch NACH dem Einfügen."""

    def __init__(self, uhr, n_fehler=0, fehler=None, nach_einfuegen=False):
        self.uhr, self.procs, self.wins, self.texte = uhr, [], [], {}
        self.aufrufe, self.pastes = 0, 0
        self.n_fehler, self.fehler, self.nach_einfuegen = n_fehler, fehler, nach_einfuegen
        self.schritt = ""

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
        return "frei"

    def pegel(self):
        return 0.0, 1

    def einfuegen_vor(self, edit, text, zeile):
        return False, "nicht erwartet"

    def einfuegen(self, edit, text):
        self.aufrufe += 1
        kaputt = self.aufrufe <= self.n_fehler
        if kaputt and not self.nach_einfuegen:
            raise self.fehler
        self.pastes += 1
        self.texte[edit] = self.texte.get(edit, "") + text.replace("\r\n", "\n")
        if kaputt:
            raise self.fehler
        return True, ""


class Protokoll:
    def __init__(self):
        self.eintraege = []

    def __call__(self, e, folge, wo=""):
        self.eintraege.append((type(e).__name__, str(e), folge, wo, e.__traceback__ is not None))


def neu(api, frist_s=0.0):
    uhr = api.uhr
    cfg = types.SimpleNamespace(sm_senf=["rg"], sm_ibl=[], senf_ordner="S", ibl_ablage=os.path.join(tmp, "ibl"),
                                sm_schalter_ordner=os.path.join(tmp, "Bruecke"))
    logs = []
    lese = lambda o, nr: ("da", dict(SENF, nr=nr))  # noqa: E731
    ex = lambda p: p.endswith(M.SM_FREIGABE_DATEI)  # noqa: E731
    merker = M.Merker(tempfile.mkdtemp(dir=tmp), None, jetzt=uhr)
    prot = Protokoll()
    w = M.Waechter(api, cfg, merker, log=logs.append, jetzt=uhr, lese_senf=lese, existiert=ex, frist_s=frist_s,
                   neustart=None, fehler_protokoll=prot)
    return w, uhr, logs, prot


def oeffnen(api, uhr, hwnd=100, pid=7, cmd=CMD, text="Diktat vom Arzt.\r\n"):
    api.procs.append((pid, uhr.t - 1, cmd))
    api.wins.append((hwnd, pid, TITEL))
    api.texte[f"E{hwnd}"] = text


def schliessen(api, hwnd=100):
    api.wins = [x for x in api.wins if x[0] != hwnd]


def takte(w, uhr, n=3, s=0.5):
    for _ in range(n):
        uhr.t += s
        w.takt()


def zaehle(api, hwnd=100):
    return api.texte[f"E{hwnd}"].count("TESTBEFUND Gelenkerguss")


# ── 1 + 2. Zwei Fehler, dann klappt es: Meldung im Log, Traceback ins Protokoll, genau einmal eingefügt ──
api = Api(Uhr(), n_fehler=2, fehler=RuntimeError("can't start new thread"))
w, uhr, logs, prot = neu(api)
takte(w, uhr, 1)
oeffnen(api, uhr)
takte(w, uhr, 8)
z1 = [l for l in logs if "Fehler RuntimeError" in l]
check("Fehlerzeile mit Meldung „RuntimeError: can't start new thread“ und „neuer Versuch (1/3)“",
      len(z1) == 1 and "RuntimeError: can't start new thread" in z1[0] and "neuer Versuch in der nächsten Pause (1/3)" in z1[0],
      logs)
check("… Traceback ans Fehler-Protokoll (Typ, Meldung, Folge 1, Traceback vorhanden)",
      prot.eintraege[:1] == [("RuntimeError", "can't start new thread", 1, "Einfügen (einfuegen)", True)], prot.eintraege)
s = w.sitzungen[100]
check("… Merker nach dem Fehler zurückgenommen, Senf wieder offen, zählt nicht als Versuch x/10",
      "senf" not in (w.merker.lesen(NR).get("eingefuegt") or {}) and s.senf_offen and s.versuch == 0,
      (w.merker.lesen(NR), s.senf_offen, s.versuch))
takte(w, uhr, 40, 0.5)
check("… zweiter Fehler (2/3), dritter Versuch fügt ein – genau einmal", api.aufrufe == 3 and zaehle(api) == 1
      and any("(2/3)" in l for l in logs) and any("Versuch 1/10 – " in l and "eingefügt" in l for l in logs),
      (api.aufrufe, zaehle(api), logs[-6:]))
check("… Merker „senf“ jetzt gesetzt", "senf" in w.merker.lesen(NR)["eingefuegt"])
check("… gelungenes Einfügen setzt „Fehler in Folge“ zurück", w.fehler_folge == 0 and w.fehler_n == 2, w.fehler_folge)
takte(w, uhr, 80, 0.5)
check("… danach kein weiteres Einfügen (Kontrolle steht drin)", api.aufrufe == 3 and zaehle(api) == 1, api.aufrufe)

# ── 3. Immer Fehler: 1 + 3 Versuche, dann aufgegeben ──
api = Api(Uhr(), n_fehler=99, fehler=RuntimeError("weg"))
w, uhr, logs, prot = neu(api)
takte(w, uhr, 1)
oeffnen(api, uhr)
takte(w, uhr, 200, 0.5)
check("immer Fehler → genau 4 Aufrufe (1 + 3 neue Versuche), dann aufgegeben", api.aufrufe == 4
      and any("3 neue Versuche gescheitert, aufgegeben" in l for l in logs), (api.aufrufe, logs[-3:]))
check("… nichts eingefügt, Merker leer (nächstes Öffnen erneut)", zaehle(api) == 0
      and "senf" not in (w.merker.lesen(NR).get("eingefuegt") or {}), w.merker.lesen(NR))
check("… ab dem 3. Fehler „3 Fehler in Folge“ im Log", any("3 Fehler in Folge" in l for l in logs)
      and not any("2 Fehler in Folge" in l for l in logs), logs)
check("… Fehler-Protokoll mit Folge 1–4", [e[2] for e in prot.eintraege] == [1, 2, 3, 4], prot.eintraege)
check("… zwischen zwei Versuchen liegt eine neue Pause (nicht im selben Takt)", len([l for l in logs if "Pause erkannt" in l]) == 4,
      [l for l in logs if "Pause erkannt" in l])
# nächstes Öffnen (neues Diktat): „Fehler in Folge“ zählt weiter
schliessen(api)
takte(w, uhr, 4)
api.procs.append((8, uhr.t - 1, CMD.replace("-n 124", "-n 125")))
api.wins.append((101, 8, TITEL))
api.texte["E101"] = "Zweites Diktat.\r\n"
takte(w, uhr, 10)
check("… Fehler im nächsten Diktat → „5 Fehler in Folge“", any("20261217125" in l and "5 Fehler in Folge" in l for l in logs),
      logs[-3:])

# ── 4. Ausnahme NACH dem Einfügen: Zeilen stehen drin → gilt als eingefügt, nie doppelt ──
api = Api(Uhr(), n_fehler=1, fehler=RuntimeError("danach"), nach_einfuegen=True)
w, uhr, logs, prot = neu(api)
takte(w, uhr, 1)
oeffnen(api, uhr)
takte(w, uhr, 80, 0.5)
check("Ausnahme nach dem Einfügen → „stehen drin – gilt als eingefügt“, kein zweites Einfügen",
      api.pastes == 1 and zaehle(api) == 1 and any("gilt als eingefügt" in l for l in logs)
      and "senf" in w.merker.lesen(NR)["eingefuegt"], (api.pastes, logs[-4:]))

# ── 5. Arbeits-Thread nicht startbar → direkt im Takt eingefügt, einmal geloggt ──
api = Api(Uhr())
w, uhr, logs, prot = neu(api, frist_s=5.0)
alt_start = threading.Thread.start


def kein_start(self):
    if str(self.name).startswith("sm-"):
        raise RuntimeError("can't start new thread")
    return alt_start(self)


threading.Thread.start = kein_start
try:
    takte(w, uhr, 1)
    oeffnen(api, uhr)
    takte(w, uhr, 10)
    oeffnen(api, uhr, hwnd=102, pid=9, cmd=CMD.replace("-n 124", "-n 126"))
    takte(w, uhr, 10)
finally:
    threading.Thread.start = alt_start
check("Thread nicht startbar → trotzdem eingefügt (direkt, ohne Frist)", zaehle(api) == 1 and zaehle(api, 102) == 1
      and not any("Fehler RuntimeError" in l for l in logs), (zaehle(api), logs[-4:]))
check("… „Arbeits-Thread nicht startbar“ genau einmal im Log, mit Lage (Threads, Hauptthread)",
      sum("Arbeits-Thread nicht startbar (RuntimeError: can't start new thread)" in l for l in logs) == 1
      and any("Threads " in l and "Hauptthread lebt" in l for l in logs), logs)

# ── 6. Fehler-Datei + Hilfen ──
check("fehler_kurz: Typ + Meldung, eine Zeile", M.fehler_kurz(RuntimeError("dictionary changed\n size during iteration"))
      == "RuntimeError: dictionary changed size during iteration")
lang = M.fehler_kurz(KeyError("Gelenkerguss im oberen Recessus mit Synovitis und Baker-Zyste"))
check("fehler_kurz: langes Zitat (möglicher Diktat-/Senf-Text) maskiert", "Gelenkerguss" not in lang and "…" in lang, lang)
check("fehler_kurz: gekürzt auf FEHLER_TEXT_MAX", len(M.fehler_kurz(ValueError("x " * 400))) == M.FEHLER_TEXT_MAX)
lage = M.prozess_lage()
check("prozess_lage: Threads + Hauptthread", lage.startswith("Threads ") and "Hauptthread lebt" in lage, lage)
toter = threading.Thread(target=lambda: None)
toter.start()
toter.join()
check("prozess_lage: beendeter Hauptthread erkannt", "Hauptthread BEENDET" in M.prozess_lage(haupt=toter))

ordner = os.path.join(tmp, "Programm", M.FEHLER_ORDNER)
fp = M.FehlerProtokoll(ordner, "RAKCLIENT04", "RAKCLIENT04/plaza", "3.35.40", jetzt=lambda: 1797512898.0,
                       lage=lambda: "Threads 9; Hauptthread lebt")
try:
    {}["x"] = [k for k in {"a": 1}.items() if (_ for _ in ()).throw(RuntimeError("Set changed size during iteration"))]
except RuntimeError as e:
    fehler = e
check("FehlerProtokoll schreibt", fp(fehler, 3, "Einfügen (einfuegen) – WM_PASTE"))
inhalt = open(os.path.join(ordner, "RAKCLIENT04.log"), encoding="utf-8").read()
kopf = inhalt.splitlines()[0]
check("… Kopf maschinenlesbar (Zeit · PC/Benutzer · Version · pid · Fehler in Folge · Typ)",
      re.match(r"^=== \d{4}-\d\d-\d\d \d\d:\d\d:\d\d · RAKCLIENT04/plaza · 3\.35\.40 · pid \d+ · Fehler in Folge 3 · "
               r"RuntimeError ===$", kopf) is not None, kopf)
check("… Meldung, Wo, Lage und Traceback mit Datei/Zeile", "Meldung: RuntimeError: Set changed size during iteration" in inhalt
      and "Wo: Einfügen (einfuegen) – WM_PASTE" in inhalt and "Lage: Threads 9" in inhalt
      and "Traceback (most recent call last):" in inhalt and "test_sm_runtimeerror.py" in inhalt, inhalt)
check("… keine Diktatnummer, kein Senf-Text", NR not in inhalt and "TESTBEFUND" not in inhalt)
M_MAX = M.FEHLER_DATEI_MAX
M.FEHLER_DATEI_MAX = 300
try:
    for _ in range(8):
        fp(fehler, 1)
finally:
    M.FEHLER_DATEI_MAX = M_MAX
namen = sorted(os.listdir(ordner))
check("… rotiert (höchstens .1 – .3)", namen == ["RAKCLIENT04.log", "RAKCLIENT04.log.1", "RAKCLIENT04.log.2",
                                               "RAKCLIENT04.log.3"], namen)
check("… nicht schreibbar → False, keine Ausnahme",
      M.FehlerProtokoll(os.path.join(tmp, "datei.txt", "x"), "PC", "PC/u", "v")(fehler, 1) is False
      if open(os.path.join(tmp, "datei.txt"), "w").close() is None else False)

# ── 7. Wächter ohne Fehler-Protokoll (alte Aufrufer) läuft wie bisher ──
api = Api(Uhr(), n_fehler=1, fehler=RuntimeError("weg"))
w, uhr, logs, prot = neu(api)
w.fehler_protokoll = None
takte(w, uhr, 1)
oeffnen(api, uhr)
takte(w, uhr, 40)
check("ohne Fehler-Protokoll: Log + neuer Versuch, eingefügt", zaehle(api) == 1 and any("(1/3)" in l for l in logs), logs[-4:])

print()
print("FEHLER:", fails)
sys.exit(1 if fails else 0)
