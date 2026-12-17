"""Gate sm-waechter-haenger-n1 (03.12.2026, RH030 09:19:09): Der SM-Wächter hing im Einfügen (Merker schon geschrieben,
danach keine [SM]-Zeile mehr für kp) – ein Hänger darf ihn nie mehr für den Rest des Tages lahmlegen.
Geprüft mit Attrappen (Fenster, Zwischenablage, die blockiert):
  1. Frist je Einfüge-Aufruf: hängt er, Abbruch nach der Frist, Merker zurück, Neustart angestoßen, Schritt im Log.
  2. Ohne Neustart (KaiScribe-Fenster): kein zweites Einfügen, solange der hängende Aufruf nicht zurück ist; danach genau einmal.
  3. Hänger NACH dem Einfügen (Zeilen stehen drin) → gilt als eingefügt, nie doppelt.
  4. Neustart mit Übergabe: der Nachfolger bedient das offene Diktat weiter, Senf genau einmal; alte/fehlende Übergabe → nichts.
  5. Herzschlag: Takt steht > 60 s → „Wächter hing seit …, Neustart“, einmal.
  6. Win32: hängender Besitzer der Zwischenablage → gar nicht erst öffnen; nach Abbruch kein WM_PASTE; Schritt bei
     blockierendem GetClipboardData.
  7. Log „Senf noch nicht fertig – warte“ / „geschlossen, Senf war noch nicht fertig“, Wiederöffnen fügt ein.
  8. Hängender Wächter einer älteren EXE wird vom Fenster erkannt.
Synthetische Texte, keine Patientendaten.  Aufruf: python3 tests/offline/test_sm_waechter_haenger.py"""
import os, pathlib, sys, tempfile, threading, time, types

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import sm_einfuegen as M  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else detail)
    fails += (not ok)


NR = "20261203030"
CMD = r'"C:\casmed\SpeechExec4\CASSpeechMagic.exe" -p 451898 -d 20261203 -n 30 -u kp -h wnd_x -a i'
TITEL = "CASOnline Diktat - Testpatient *** User: kp"
SENF = {"v": 1, "nr": NR, "status": "fertig", "zeit": "2026-12-03T09:19:06", "befund": "auffaellig",
        "zeilen": ["RH 30 · Knie re · TESTBEFUND Gelenkerguss"], "weitere_laufen": False}
R0, R1 = M.rahmen()
tmp = tempfile.mkdtemp()


class Uhr:
    def __init__(self):
        self.t = 1_000_000.0

    def __call__(self):
        return self.t


class Api:
    """Ein SpeechMagic-Fenster; einfuegen kann blockieren (Event) wie GetClipboardData bei hängendem Besitzer."""

    def __init__(self, uhr, blockiert=False, nach_einfuegen=False):
        self.uhr, self.procs, self.wins, self.texte = uhr, [], [], {}
        self.aufrufe, self.pastes = 0, 0
        self.tor = threading.Event()
        if not blockiert:
            self.tor.set()
        self.nach_einfuegen = nach_einfuegen      # True: hängt erst NACH dem Einfügen (Zwischenablage zurück)
        self.abbruch = False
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

    def marken_entfernen(self, edit, marken):
        self.schritt = "Markierung lesen"
        self.tor.wait(5)
        t = self.texte.get(edit, "")
        self.texte[edit] = M.ohne_marken(t)
        return True, 2, ""

    def einfuegen_vor(self, edit, text, zeile):
        return False, "nicht erwartet"

    def einfuegen(self, edit, text):
        self.aufrufe += 1
        if self.nach_einfuegen:
            self.pastes += 1
            self.texte[edit] = self.texte.get(edit, "") + text.replace("\r\n", "\n")
            self.schritt = "Zwischenablage zurück"
            self.tor.wait(5)
            return True, ""
        self.schritt = "Zwischenablage sichern (Format 49161)"
        self.tor.wait(5)
        if self.abbruch:
            return False, "abgebrochen (Frist)"
        self.pastes += 1
        self.texte[edit] = self.texte.get(edit, "") + text.replace("\r\n", "\n")
        return True, ""


def neu(api=None, senf=SENF, frist_s=0.2, neustart="liste", uebergabe=None, merker_ordner=None, senf_box=None):
    uhr = api.uhr if api is not None else Uhr()
    api = api or Api(uhr)
    cfg = types.SimpleNamespace(sm_senf=["kp"], sm_ibl=[], senf_ordner="S", ibl_ablage=os.path.join(tmp, "ibl"),
                                sm_schalter_ordner=os.path.join(tmp, "Bruecke"))
    logs, starts = [], []
    box = senf_box if senf_box is not None else {"d": senf}
    lese = lambda o, nr: ("da", box["d"]) if box["d"] is not None else ("fehlt", None)  # noqa: E731
    ex = lambda p: p.endswith(M.SM_FREIGABE_DATEI)  # noqa: E731
    merker = M.Merker(merker_ordner or tempfile.mkdtemp(dir=tmp), None, jetzt=uhr)
    ns = starts.append if neustart == "liste" else neustart
    w = M.Waechter(api, cfg, merker, log=logs.append, jetzt=uhr, lese_senf=lese, existiert=ex, frist_s=frist_s,
                   neustart=ns, uebergabe=uebergabe)
    return w, api, uhr, logs, starts, box


def oeffnen(api, uhr, hwnd=100, pid=7, text="Diktat vom Arzt.\r\n"):
    api.procs.append((pid, uhr.t - 1, CMD))
    api.wins.append((hwnd, pid, TITEL))
    api.texte[f"E{hwnd}"] = text


def takte(w, uhr, n=3, s=0.5):
    for _ in range(n):
        uhr.t += s
        w.takt()


# ── 1. Frist: Einfügen hängt (GetClipboardData) → Abbruch, Merker zurück, Neustart, Schritt im Log ──
w, api, uhr, logs, starts, _ = neu(api=Api(Uhr(), blockiert=True))
takte(w, uhr, 1)
oeffnen(api, uhr)
t0 = time.monotonic()
takte(w, uhr, 8)
dauer = time.monotonic() - t0
check("Einfügen hängt → nach der Frist abgebrochen, Takt läuft weiter (nicht für immer blockiert)",
      api.aufrufe == 1 and dauer < 3 and any("Einfügen hängt seit 0.2 s" in l for l in logs), (api.aufrufe, dauer, logs))
check("… Log nennt den Schritt (Zwischenablage sichern) und „nichts im Text, Merker zurückgenommen; Wächter startet neu“",
      any("Zwischenablage sichern (Format 49161)" in l and "Merker zurückgenommen" in l and "Wächter startet neu" in l
          for l in logs), logs)
check("… Merker ohne „senf“ (Nachfolger fügt ein), zählt nicht als Versuch", "senf" not in w.merker.lesen(NR)["eingefuegt"]
      and w.sitzungen[100].versuch == 0, (w.merker.lesen(NR), w.sitzungen[100].versuch))
check("… Neustart genau einmal angestoßen, Grund mit Schritt", len(starts) == 1 and "Zwischenablage sichern" in starts[0],
      starts)
check("… hängender Aufruf bekommt „abbruch“ (schickt danach kein WM_PASTE mehr)", api.abbruch is True)
ueb = w.uebergabe()
check("Übergabe: offenes Diktat mit hwnd/Titel/Nummer/Hänger, kein Text",
      ueb == [{"hwnd": 100, "titel": TITEL, "benutzer": "kp", "nr": NR, "t0": w.sitzungen[100].t0, "haenger": 1}], ueb)
api.tor.set()
time.sleep(0.05)
check("… Text unverändert, nachdem der hängende Aufruf zurückkam (abgebrochen → kein Einfügen)",
      api.texte["E100"] == "Diktat vom Arzt.\r\n" and api.pastes == 0, api.texte["E100"])

# ── 2. Ohne Neustart (KaiScribe-Fenster/Selbsttest): warten, bis der Aufruf zurück ist, dann genau einmal ──
w, api, uhr, logs, starts, _ = neu(api=Api(Uhr(), blockiert=True), neustart=None)
takte(w, uhr, 1)
oeffnen(api, uhr)
takte(w, uhr, 8)
takte(w, uhr, 20, 1.0)
check("ohne Neustart: solange der Aufruf hängt, kein zweiter Einfüge-Versuch, Hinweis einmal",
      api.aufrufe == 1 and sum("voriges Einfügen hängt noch" in l for l in logs) == 1
      and any("nächster Versuch, wenn der Aufruf zurück ist" in l for l in logs), (api.aufrufe, logs[-4:]))
api.tor.set()
time.sleep(0.05)
takte(w, uhr, 20, 1.0)
t = api.texte["E100"]
check("… Aufruf zurück → nächste Pause fügt genau einmal ein", api.aufrufe == 2 and t.count("TESTBEFUND Gelenkerguss") == 1
      and any("abgebrochenes Einfügen ist zurück" in l for l in logs), (api.aufrufe, t, logs[-5:]))
check("… Merker „senf“ jetzt gesetzt", "senf" in w.merker.lesen(NR)["eingefuegt"])

# ── 3. Hänger NACH dem Einfügen (Zwischenablage zurück) → Zeilen stehen drin → gilt als eingefügt, nie doppelt ──
w, api, uhr, logs, starts, _ = neu(api=Api(Uhr(), blockiert=True, nach_einfuegen=True))
takte(w, uhr, 1)
oeffnen(api, uhr)
takte(w, uhr, 8)
check("Hänger nach dem Einfügen → „stehen trotzdem drin“, Merker bleibt, Neustart",
      any("stehen trotzdem drin" in l for l in logs) and "senf" in w.merker.lesen(NR)["eingefuegt"] and len(starts) == 1,
      logs[-3:])
api.tor.set()
time.sleep(0.05)
takte(w, uhr, 40, 1.0)
check("… Kontrolle „steht drin“, kein zweites Einfügen", api.pastes == 1
      and api.texte["E100"].count("TESTBEFUND Gelenkerguss") == 1 and any("Kontrolle nach 3 s – steht drin" in l for l in logs),
      (api.pastes, logs[-3:]))

# ── 4. Neustart mit Übergabe: Nachfolger bedient das offene Diktat weiter, genau einmal ──
mo = tempfile.mkdtemp(dir=tmp)
w1, api1, uhr, logs1, starts1, _ = neu(api=Api(Uhr(), blockiert=True), merker_ordner=mo)
takte(w1, uhr, 1)
oeffnen(api1, uhr)
takte(w1, uhr, 8)
pfad = os.path.join(tmp, "lokal", M.UEBERGABE_DATEI)
check("Übergabe-Datei geschrieben", M.uebergabe_schreiben(pfad, w1.uebergabe(), jetzt=uhr) and os.path.exists(pfad))
uhr.t += 5
api1.tor.set()                                            # alter Prozess ist weg (os._exit)
api2 = Api(uhr)
api2.procs, api2.wins, api2.texte = [], list(api1.wins), dict(api1.texte)   # Startprozess längst weg, Fenster offen
ueb = M.uebergabe_lesen(pfad, jetzt=uhr)
check("Übergabe gelesen und gelöscht (gilt nur einmal)", len(ueb) == 1 and not os.path.exists(pfad), ueb)
w2, api2, uhr, logs2, starts2, _ = neu(api=api2, uebergabe=ueb, merker_ordner=mo)
takte(w2, uhr, 20, 0.5)
t = api2.texte["E100"]
check("Nachfolger: Diktat „vom Vorgänger übernommen“, Senf genau einmal eingefügt",
      any("vom Vorgänger übernommen" in l for l in logs2) and t.count("TESTBEFUND Gelenkerguss") == 1
      and t.count(R0) == 1 and api2.pastes == 1, (t, logs2))
takte(w2, uhr, 60, 1.0)
check("… weitere Takte: nichts doppelt", api2.pastes == 1)
# Hänger, Nachfolger fügt ein, und der alte Aufruf käme doch noch (abbruch) → nie doppelt
check("… alter Aufruf (abgebrochen) hat nichts eingefügt", api1.pastes == 0)
# ohne Übergabe: beim Start offene Fenster werden wie bisher nie angefasst
w3, api3, uhr3, logs3, _, _ = neu()
oeffnen(api3, uhr3)
takte(w3, uhr3, 20, 1.0)
check("ohne Übergabe: beim Start schon offenes Diktat bleibt unberührt", api3.pastes == 0 and w3.sitzungen.get(100) is None)
# Übergabe zu alt / anderer Titel / zu viele Hänger → nicht übernehmen
M.uebergabe_schreiben(pfad, [{"hwnd": 100, "titel": TITEL, "benutzer": "kp", "nr": NR, "t0": uhr.t, "haenger": 0}],
                      jetzt=lambda: uhr.t - M.UEBERGABE_MAX_S - 1)
check("Übergabe älter als UEBERGABE_MAX_S → leer", M.uebergabe_lesen(pfad, jetzt=uhr) == [])
w4, api4, uhr4, logs4, _, _ = neu(uebergabe=[{"hwnd": 100, "titel": "CASOnline Diktat - anderer *** User: kp",
                                               "benutzer": "kp", "nr": NR, "t0": 0, "haenger": 0}])
oeffnen(api4, uhr4)
takte(w4, uhr4, 20, 1.0)
check("Übergabe mit anderem Titel (anderes Diktat im selben Fenster) → nicht übernehmen", api4.pastes == 0)
w5, api5, uhr5, logs5, _, _ = neu(uebergabe=[{"hwnd": 100, "titel": TITEL, "benutzer": "kp", "nr": NR, "t0": 0,
                                               "haenger": M.HAENGER_MAX}])
oeffnen(api5, uhr5)
takte(w5, uhr5, 20, 1.0)
check(f"nach {M.HAENGER_MAX} Hängern im selben Öffnen → nicht mehr, „beim nächsten Öffnen erneut“",
      api5.pastes == 0 and any("Hängern in diesem Öffnen nicht mehr" in l for l in logs5), logs5)

# ── 5. Herzschlag ──
class FT:
    def __init__(self):
        self.puls, self.puls_wand = 100.0, time.mktime((2026, 12, 3, 9, 19, 9, 0, 0, -1))
        self.w = types.SimpleNamespace(wo_jetzt=lambda: "Einfügen (einfuegen) – Zwischenablage leeren (setzen)")


ft, jetzt, hl, hs = FT(), [130.0], [], []
h = M.Herzschlag(ft, neustart=hs.append, log=hl.append, jetzt=lambda: jetzt[0])
check("Herzschlag: Takt 30 s alt → in Ordnung", h.pruefen() is False and not hl and not hs)
jetzt[0] = 100.0 + M.HERZ_FRIST_S + 1
check("Takt > 60 s alt → „Wächter hing seit 09:19:09 (61 s, bei: …), Neustart“, Neustart einmal",
      h.pruefen() is True and hl == ["[SM] Wächter hing seit 09:19:09 (61 s, bei: Einfügen (einfuegen) – Zwischenablage "
                                     "leeren (setzen)), Neustart"] and hs == ["Takt hing seit 09:19:09"], (hl, hs))
jetzt[0] += 30
h.pruefen()
check("… nicht wiederholt", len(hl) == 1 and len(hs) == 1)
ft.puls = jetzt[0]
check("… läuft wieder → Log", h.pruefen() is False and hl[-1] == "[SM] Wächter-Takt läuft wieder", hl)
hl2 = []
h2 = M.Herzschlag(FT(), neustart=None, log=hl2.append, jetzt=lambda: 1000.0)
h2.pruefen()
check("ohne Neustart (KaiScribe-Fenster): nur Log", hl2 and hl2[0].endswith("kein Neustart (läuft im KaiScribe-Fenster)"),
      hl2)
th = M.Thread(types.SimpleNamespace(), takt_s=0.5)
check("Thread hat von Anfang an einen frischen Puls", abs(time.monotonic() - th.puls) < 1)
check("Konstanten: Einfüge-Frist ≤ 15 s, Herzschlag 60 s, Prüftakt ≤ 10 s",
      0 < M.EINFUEGEN_FRIST_S <= 15 and M.HERZ_FRIST_S == 60 and M.HERZ_TAKT_S <= 10)

# ── 6. Win32 ──
class Clip:
    CF_UNICODETEXT = 13

    def __init__(self, blockiert=None):
        self.daten = {13: "Arzt-Text"}
        self.offen, self.oeffnungen = False, 0
        self.blockiert = blockiert          # Event: GetClipboardData wartet darauf (WM_RENDERFORMAT an hängenden Besitzer)

    def OpenClipboard(self):
        if self.offen:
            raise RuntimeError("belegt")
        self.offen = True
        self.oeffnungen += 1

    def CloseClipboard(self):
        self.offen = False

    def EnumClipboardFormats(self, f):
        ks = sorted(self.daten)
        if f == 0:
            return ks[0] if ks else 0
        i = ks.index(f) + 1
        return ks[i] if i < len(ks) else 0

    def GetClipboardData(self, f):
        if self.blockiert is not None:
            self.blockiert.wait(5)
        return self.daten[f]

    def EmptyClipboard(self):
        self.daten = {}

    def SetClipboardData(self, f, d):
        self.daten[f] = d


class Feld:
    def __init__(self):
        self.text, self.sel, self.pastes = "Diktat.", (3, 5), 0

    def sende(self, h, msg, wp=0, lp=0, frist=2000):
        if msg == 0x00B0:
            return self.sel[0] | (self.sel[1] << 16)
        if msg == 0x00B1:
            self.sel = (min(wp, len(self.text)), min(lp, len(self.text)))
        if msg == 0x0302:
            self.pastes += 1
            a, e = self.sel
            self.text = self.text[:a] + clip.daten[13] + self.text[e:]
        return 0


def win_mit(f, haengt=None):
    wx = object.__new__(M.Win32)
    wx._sende, wx.text, wx._schlaf = f.sende, (lambda edit: f.text), (lambda s: None)
    wx._schreibgeschuetzt = lambda edit: False
    wx._ablage_halter = lambda: None
    wx._ablage_folge = lambda: None
    wx._ablage_haengt = lambda: haengt
    return wx


clip = Clip()
sys.modules["win32clipboard"] = clip
f = Feld()
ok, grund = win_mit(f, haengt="Ditto.exe").einfuegen(42, "\r\nSenf")
check("Win32: Besitzer der Zwischenablage antwortet nicht → nicht öffnen, kein WM_PASTE, Grund nennt das Programm",
      (ok, grund) == (False, "Zwischenablage: Ditto.exe antwortet nicht") and clip.oeffnungen == 0 and f.pastes == 0
      and f.text == "Diktat.", (ok, grund, clip.oeffnungen))
f = Feld()
wx = win_mit(f)
wx.abbruch = True
ok, grund = wx.einfuegen(42, "\r\nSenf")
check("Win32: nach Fristablauf (abbruch) kein WM_PASTE, Zwischenablage zurück",
      not ok and grund == "abgebrochen (Frist)" and f.pastes == 0 and clip.daten == {13: "Arzt-Text"} and not clip.offen,
      (ok, grund, clip.daten))
f = Feld()
wx = win_mit(f)
ok, grund = wx.einfuegen(42, "\r\nSenf")
check("Win32: normal → eingefügt, Schritt am Ende „fertig“", ok and f.text == "Diktat.\r\nSenf" and wx.schritt == "fertig",
      (ok, grund, f.text, getattr(wx, "schritt", None)))
wx = object.__new__(M.Win32)
check("Win32: _ablage_haengt ohne user32 (Attrappe) → None (unbekannt, Ablauf wie bisher)", wx._ablage_haengt() is None)
# GetClipboardData blockiert (verzögerte Bereitstellung, Besitzer hängt) → Frist greift, Schritt im Log
tor = threading.Event()
clip = Clip(blockiert=tor)
sys.modules["win32clipboard"] = clip
f = Feld()
wx = win_mit(f)
uhr = Uhr()
wb = M.Waechter(wx, types.SimpleNamespace(sm_senf=["kp"], sm_ibl=[]), M.Merker(tempfile.mkdtemp(dir=tmp)), log=lambda *_: 0,
                jetzt=uhr, frist_s=0.2)
try:
    wb._api("einfuegen", 42, "\r\nSenf")
    erg = "kein Hänger"
except M.Haenger as e:
    erg = e
check("Frist um echtes Win32.einfuegen: GetClipboardData blockiert → Haenger mit Schritt „Zwischenablage sichern (Format 13)“",
      isinstance(erg, M.Haenger) and erg.schritt == "Zwischenablage sichern (Format 13)" and wx.abbruch is True, erg)
tor.set()
time.sleep(0.1)
check("… hängender Aufruf kommt zurück: kein WM_PASTE (abgebrochen), Zwischenablage wieder zu und wie vorher",
      f.pastes == 0 and f.text == "Diktat." and not clip.offen and clip.daten == {13: "Arzt-Text"}, (f.pastes, clip.daten))
check("Wo-Angabe für den Herzschlag", (setattr(wb, "wo", "Einfügen (einfuegen)") or wb.wo_jetzt())
      == "Einfügen (einfuegen) – fertig", wb.wo_jetzt())

# Übernehmen hängt → abgebrochen + Neustart
w, api, uhr, logs, starts, _ = neu()
takte(w, uhr, 1)
oeffnen(api, uhr)
takte(w, uhr, 12)
api.tor.clear()
w.uebernehmen_anfordern()
takte(w, uhr, 1)
check("Übernehmen hängt → nach der Frist abgebrochen, Neustart", any("Übernehmen hängt seit" in l for l in logs)
      and len(starts) == 1, logs[-2:])
api.tor.set()

# ── 7. Senf noch nicht fertig beim Öffnen → Log, beim Schließen Log, Wiederöffnen fügt ein ──
box = {"d": None}
w, api, uhr, logs, starts, box = neu(senf_box=box)
takte(w, uhr, 1)
oeffnen(api, uhr)
takte(w, uhr, 40, 1.0)
check("Senf fehlt beim Öffnen → genau einmal „Senf noch nicht fertig (noch keine Ablage) – warte“",
      sum("Senf noch nicht fertig (noch keine Ablage) – warte" in l for l in logs) == 1, logs)
api.wins = []
takte(w, uhr, 2)
check("… Schließen → „Diktat geschlossen, Senf war noch nicht fertig – beim nächsten Öffnen“",
      any(l.endswith("Diktat geschlossen, Senf war noch nicht fertig – beim nächsten Öffnen") for l in logs), logs[-2:])
box["d"] = dict(SENF, status="laeuft")
oeffnen(api, uhr, hwnd=101, pid=8, text=api.texte["E100"])
takte(w, uhr, 20, 1.0)
check("… Wiederöffnen, Senf läuft noch → „(läuft noch) – warte“", any("Senf noch nicht fertig (läuft noch)" in l for l in logs))
box["d"] = SENF
takte(w, uhr, 30, 1.0)
check("… Senf fertig, Diktat noch offen → eingefügt, genau einmal", api.texte["E101"].count("TESTBEFUND Gelenkerguss") == 1,
      api.texte["E101"])
# Senf fertig, aber keine Pause bis zum Schließen
w, api, uhr, logs, starts, box = neu()
api.pegel = lambda: (0.5, 1)
takte(w, uhr, 1)
oeffnen(api, uhr)
takte(w, uhr, 20, 1.0)
api.wins = []
takte(w, uhr, 2)
check("Senf fertig, aber nie eine Pause → „geschlossen, Senf fertig, aber noch nicht eingefügt“",
      any("Senf fertig, aber noch nicht eingefügt" in l for l in logs) and api.pastes == 0, logs[-2:])

# „Diktatnummer unklar“: Dauer beim Schließen ins Log (kurz = Schließ-Zwischenfenster, lang = echtes Diktat ohne Nummer)
w, api, uhr, logs, starts, box = neu()
takte(w, uhr, 1)
api.wins.append((200, 9, TITEL))                          # Fenster ohne passenden Startprozess
api.texte["E200"] = ""
takte(w, uhr, 2, 0.5)
api.wins = []
takte(w, uhr, 1, 0.5)
check("Fenster „Diktatnummer unklar“ → beim Schließen „ohne Diktatnummer wieder zu nach 1 s“",
      any("Diktatnummer unklar" in l for l in logs) and logs[-1] == "[SM] SpeechMagic-Fenster (kp) ohne Diktatnummer wieder zu nach 1 s",
      logs)

# ── 8. Hängender Wächter einer älteren EXE ──
seit = 50_000.0
P = [(11, seit - 7200, r'"X:\KaiScribe\Programm\KaiScribe.exe" --sm-waechter'),        # alter Wächter (hängt)
     (12, seit - 7201, r'"X:\KaiScribe\Programm\KaiScribe.exe" --sm-waechter'),        # sein Bootloader
     (13, seit - 3600, r'"X:\KaiScribe\Programm\KaiScribe.exe" --minimiert'),          # altes Fenster: nie
     (14, seit + 30, r'"X:\KaiScribe\Programm\KaiScribe.exe" --sm-waechter --nachfolger'),   # neuer Wächter
     (15, None, "--sm-waechter")]
check("alte Wächter: vor der EXE gestartet + EXE ≥ 10 min da → genau die alten Wächter-PIDs (nie Fenster, nie neue)",
      M.alte_waechter(P, seit, seit + M.ALT_WAECHTER_S, eigene_pid=99) == [11, 12], M.alte_waechter(P, seit, seit + 601, 99))
check("… EXE erst 5 min da (gesunder Wächter stellt sich noch selbst um) / unbekannt → nichts",
      M.alte_waechter(P, seit, seit + 300, 99) == [] and M.alte_waechter(P, None, seit + 9999, 99) == [])
check("… eigene PID nie", M.alte_waechter(P, seit, seit + 601, eigene_pid=11) == [12])
bl, beendet = [], []
api_b = types.SimpleNamespace(eigene_prozesse=lambda name: P if name == "KaiScribe.exe" else [],
                              beenden=lambda pid: beendet.append(pid) or True)
st = types.SimpleNamespace(st_mtime=seit - 86400, st_ctime=seit)
M.exe_seit.__defaults__ = (lambda p: st, True)
n = M.alte_waechter_beenden(r"X:\KaiScribe\Programm\KaiScribe.exe".replace("\\", os.sep), api_b, log=bl.append,
                            jetzt=lambda: seit + 700, eigene_pid=99)
M.exe_seit.__defaults__ = (os.stat, os.name == "nt")
check("exe_seit: Windows = max(Bauzeit, Anlage); sonst nur Änderungszeit; fehlt → None",
      M.exe_seit("x", stat=lambda p: st, windows=True) == seit and M.exe_seit("x", stat=lambda p: st, windows=False)
      == seit - 86400 and M.exe_seit(os.path.join(tmp, "fehlt.exe")) is None and M.exe_seit(None) is None,
      (M.exe_seit("x", stat=lambda p: st, windows=True), M.exe_seit("x", stat=lambda p: st, windows=False)))
check("… beenden: beide Prozesse, Log nennt Anzahl und PIDs; Tausch-Zeit = Anlage (Kopie behält alte Änderungszeit)",
      n == 2 and beendet == [11, 12] and bl and "2 von 2 Prozess(en) beendet (pid 11, 12)" in bl[0], (n, beendet, bl))
check("… ohne EXE/API → 0", M.alte_waechter_beenden(None, api_b) == 0 and M.alte_waechter_beenden("x.exe", None) == 0)
M.waechter_sperre_freigeben()
check("Mutex freigeben ohne Sperre (Linux/Test) → kein Fehler", M._SPERRE == [])

print(f"\n{'ALLE GRÜN' if not fails else f'{fails} FEHLER'}")
sys.exit(1 if fails else 0)
