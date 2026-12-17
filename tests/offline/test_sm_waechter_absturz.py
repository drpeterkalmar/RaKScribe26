"""Gate sm-waechter-eingefroren-n1 (09.12.2026, RH030 08:47:38): Der SM-Wächter an Peters PC war nach „füge ein“ still weg
(nativer Absturz, Taskmanager leer, keine Log-Zeile) – RH037 und alle späteren kp-Diktate bekamen keinen Senf.
Geprüft mit Attrappen (kein Windows nötig):
  1. Ablage (Zwischenablage über ctypes): Text ohne Abschluss-Null wird genau in Blockgröße gelesen (nie darüber hinaus),
     GDI-/private Formate werden gar nicht angefasst, zu große nicht, Signaturen zeigerbreit (64 bit), Speicher nach
     erfolgreichem SetClipboardData NICHT freigegeben, nach gescheitertem schon.
  2. Win32.einfuegen über die Ablage: Text landet, Zwischenablage des Arztes danach wieder da (ohne private Formate).
  3. Hängender Einfüge-Empfänger: Frist greift, Takt- und Nebenthreads laufen weiter (Prozess friert nicht ein).
  4. Absturz mitten im Einfügen (Merker „unbestätigt“): nächstes Öffnen fügt ein, wenn der Senf fehlt – genau einmal;
     steht der Rahmen schon drin, nie doppelt. Normalfall: Merker danach bestätigt, Wiederöffnen fügt nichts ein.
  5. Wachhund: Entscheidung (steht → beenden, pid weg → starten erst nach 2× gesehen, Mutex belegt → nichts, beendet →
     Wachhund endet, pid wiederverwendet → nie beenden), Bremse, Ereignisanzeige-Auszug, Befehlszeile.
  6. Absturz-Protokoll: faulthandler in die X:-Datei, X: fehlt → lokal, Ausnahme-Haken schreiben den Traceback.
  7. Lebenszeichen auch lokal, das jüngere gilt.
Synthetische Texte, keine Patientendaten.  Aufruf: python3 tests/offline/test_sm_waechter_absturz.py"""
import ctypes, io, json, os, pathlib, sys, tempfile, threading, time, types

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import sm_einfuegen as M  # noqa: E402
import wachhund as W  # noqa: E402
import absturz as A  # noqa: E402
import lebenszeichen as L  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else detail)
    fails += (not ok)


tmp = tempfile.mkdtemp()


# ───────────────────────── 1. Ablage (ctypes) mit echter Speicher-Attrappe ─────────────────────────
class Fn:
    def __init__(self, f):
        self.f, self.argtypes, self.restype, self.aufrufe = f, None, None, []

    def __call__(self, *a):
        self.aufrufe.append(a)
        return self.f(*a)


class Speicher:
    """GlobalAlloc/Lock/Size/Free über echte ctypes-Puffer (Adresse = Griff)."""

    def __init__(self):
        self.bloecke, self.frei = {}, []

    def neu(self, roh):
        b = ctypes.create_string_buffer(roh, len(roh))       # genau len(roh) Bytes, KEINE Null dahinter
        a = ctypes.addressof(b)
        self.bloecke[a] = b
        return a

    def k32(self):
        k = types.SimpleNamespace()
        k.GlobalAlloc = Fn(lambda fl, n: self.neu(b"\0" * n))
        k.GlobalFree = Fn(lambda g: self.frei.append(g) or None)
        k.GlobalLock = Fn(lambda g: g if g in self.bloecke else None)
        k.GlobalUnlock = Fn(lambda g: 1)
        k.GlobalSize = Fn(lambda g: len(self.bloecke[g]) if g in self.bloecke else 0)
        return k


class Brett:
    """Zwischenablage-Attrappe auf user32-Ebene."""

    def __init__(self, sp):
        self.sp, self.daten, self.offen, self.setzen_ok = sp, {}, False, True

    def u32(self):
        u = types.SimpleNamespace()
        u.OpenClipboard = Fn(lambda h: (setattr(self, "offen", True) or 1) if not self.offen else 0)
        u.CloseClipboard = Fn(lambda: (setattr(self, "offen", False) or 1))
        u.EmptyClipboard = Fn(lambda: self.daten.clear() or 1)

        def enum(f):
            ks = sorted(self.daten)
            nach = [k for k in ks if k > f]
            return nach[0] if nach else 0
        u.EnumClipboardFormats = Fn(enum)
        u.IsClipboardFormatAvailable = Fn(lambda f: int(f in self.daten))
        u.GetClipboardData = Fn(lambda f: self.daten.get(f))

        def setzen(f, g):
            if not self.setzen_ok:
                return None
            self.daten[f] = g
            return g
        u.SetClipboardData = Fn(setzen)
        return u

    def roh(self, f):
        g = self.daten[f]
        return bytes(self.sp.bloecke[g]) if g in self.sp.bloecke else g


sp = Speicher()
brett = Brett(sp)
u32, k32 = brett.u32(), sp.k32()
ab = M.Ablage(user32=u32, kernel32=k32)
check("Ablage: GetClipboardData/SetClipboardData/GlobalLock zeigerbreit (c_void_p, 64-bit-Griffe)",
      u32.GetClipboardData.restype is ctypes.c_void_p and u32.SetClipboardData.argtypes[1] is ctypes.c_void_p
      and k32.GlobalLock.restype is ctypes.c_void_p and k32.GlobalAlloc.restype is ctypes.c_void_p
      and k32.GlobalSize.restype is ctypes.c_size_t)
# Text OHNE Abschluss-Null (so legen manche Programme CF_UNICODETEXT ab – pywin32 las bis zur nächsten Null weiter)
roh = "Arzt-Text ohne Null".encode("utf-16-le")
brett.daten[13] = sp.neu(roh)
brett.daten[0x0300] = 0xDEAD            # GDI-Objekt-Format: Griff ist KEIN Speicher
brett.daten[0x0210] = 0xBEEF            # privates Format
brett.daten[15] = sp.neu(b"\x14\0\0\0HDROP-Daten")
ab.OpenClipboard()
t = ab.GetClipboardData(13)
lock_vorher = len(k32.GlobalLock.aufrufe)
try:
    ab.GetClipboardData(0x0300)
    gdi = "gelesen"
except OSError:
    gdi = "abgelehnt"
try:
    ab.GetClipboardData(0x0210)
    priv = "gelesen"
except OSError:
    priv = "abgelehnt"
check("Ablage: Text ohne Abschluss-Null → genau der Blockinhalt (nie darüber hinaus gelesen)", t == "Arzt-Text ohne Null", t)
check("Ablage: GDI-/private Formate (0x200–0x3FF) werden gar nicht angefasst (kein GetClipboardData, kein GlobalLock)",
      gdi == priv == "abgelehnt" and len(k32.GlobalLock.aufrufe) == lock_vorher
      and all(a[0] not in (0x0300, 0x0210) for a in u32.GetClipboardData.aufrufe), (gdi, priv))
check("Ablage: CF_HDROP als rohe Bytes (genau Blockgröße)", ab.GetClipboardData(15) == b"\x14\0\0\0HDROP-Daten")
brett.daten[13] = sp.neu("mit\0Rest".encode("utf-16-le"))
check("Ablage: Text mit Null mittendrin → bis zur Null", ab.GetClipboardData(13) == "mit")
for f in (2, 3, 9, 14, 0x80, 0x8E):
    check(f"ablage_format_sichern({f:#x}) = nein (kein HGLOBAL)", not M.ablage_format_sichern(f))
check("ablage_format_sichern: Text, Unicode, DIB, HDROP, registrierte Formate = ja",
      all(M.ablage_format_sichern(f) for f in (1, 7, 8, 13, 15, 16, 17, 0xC0FE)))
gross = sp.neu(b"x" * 16)
k32.GlobalSize.f = lambda g: M.ABLAGE_MAX_BYTES + 1 if g == gross else len(sp.bloecke.get(g, b""))
brett.daten[8] = gross
try:
    ab.GetClipboardData(8)
    check("Ablage: zu großes Format wird nicht gesichert", False)
except OSError:
    check("Ablage: zu großes Format wird nicht gesichert", True)
k32.GlobalSize.f = lambda g: len(sp.bloecke[g]) if g in sp.bloecke else 0
ab.EmptyClipboard()
g = ab.SetClipboardData(13, "Senf")
check("Ablage: SetClipboardData(str) → UTF-16 mit Abschluss-Null, Speicher NICHT freigegeben (gehört jetzt Windows)",
      brett.roh(13) == "Senf".encode("utf-16-le") + b"\0\0" and g not in sp.frei, (brett.roh(13), sp.frei))
brett.setzen_ok = False
try:
    ab.SetClipboardData(8, b"abc")
    erg = "kein Fehler"
except OSError:
    erg = "Fehler"
check("Ablage: SetClipboardData scheitert → OSError und eigener Speicher wieder freigegeben",
      erg == "Fehler" and len(sp.frei) == 1, (erg, sp.frei))
brett.setzen_ok = True
try:
    ab.SetClipboardData(15, ("datei.txt",))
    erg = "gesetzt"
except TypeError:
    erg = "TypeError"
check("Ablage: unbekannter Datentyp (Tupel) → TypeError, nichts gesetzt", erg == "TypeError")
ab.CloseClipboard()
brett.offen = True
try:
    ab.OpenClipboard()
    erg = "offen"
except OSError:
    erg = "belegt"
check("Ablage: Zwischenablage belegt → OSError (wie win32clipboard.error, _clip_offen versucht es erneut)", erg == "belegt")
brett.offen = False


# ───────────────────────── 2. Win32.einfuegen über die Ablage ─────────────────────────
class Feld:
    def __init__(self, ab):
        self.ab, self.text, self.sel, self.pastes = ab, "Diktat.", (3, 5), 0

    def sende(self, h, msg, wp=0, lp=0, frist=2000):
        if msg == 0x00B0:
            return self.sel[0] | (self.sel[1] << 16)
        if msg == 0x00B1:
            self.sel = (min(wp, len(self.text)), min(lp, len(self.text)))
        if msg == 0x0302:
            self.pastes += 1
            a, e = self.sel
            self.ab.OpenClipboard()
            try:
                neu = self.ab.GetClipboardData(13)
            finally:
                self.ab.CloseClipboard()
            self.text = self.text[:a] + neu + self.text[e:]
        return 0


sp = Speicher()
brett = Brett(sp)
ab = M.Ablage(user32=brett.u32(), kernel32=sp.k32())
brett.daten[13] = sp.neu("Arzt-Text".encode("utf-16-le"))           # ohne Null
brett.daten[0x0300] = 0xDEAD
brett.daten[0xC123] = sp.neu(b"\x01\x02\x03")
f = Feld(ab)
wx = object.__new__(M.Win32)
wx._cb = ab
wx._sende, wx.text, wx._schlaf = f.sende, (lambda edit: f.text), (lambda s: None)
wx._schreibgeschuetzt = lambda edit: False
wx._ablage_halter = lambda: None
wx._ablage_folge = lambda: None
wx._ablage_haengt = lambda: None
ok, grund = wx.einfuegen(42, "\r\nSenf")
check("Win32 über Ablage: Senf am Ende eingefügt, genau ein WM_PASTE", ok and f.text == "Diktat.\r\nSenf" and f.pastes == 1,
      (ok, grund, f.text))
check("Win32 über Ablage: Zwischenablage des Arztes danach wieder da (Text + registriertes Format), GDI-Format ausgelassen",
      brett.roh(13).decode("utf-16-le").rstrip("\0") == "Arzt-Text" and brett.roh(0xC123) == b"\x01\x02\x03"
      and 0x0300 not in brett.daten and not brett.offen, {k: brett.roh(k) for k in brett.daten})
check("Win32 über Ablage: Markierung des Arztes zurück", f.sel == (3, 5), f.sel)
check("Win32._ablage: ohne _cb (Test-Attrappe) → win32clipboard-Modul",
      (sys.modules.__setitem__("win32clipboard", "ATTRAPPE") or object.__new__(M.Win32)._ablage()) == "ATTRAPPE")
del sys.modules["win32clipboard"]


# ───────────────────────── 3./4. Wächter: hängender Empfänger, Absturz mitten im Einfügen ─────────────────────────
NR = "20261209030"
CMD = r'"C:\casmed\SpeechExec4\CASSpeechMagic.exe" -p 451898 -d 20261209 -n 30 -u kp -h wnd_x -a i'
TITEL = "CASOnline Diktat - Testpatient *** User: kp"
SENF = {"v": 1, "nr": NR, "status": "fertig", "zeit": "2026-12-09T08:47:31", "befund": "auffaellig",
        "zeilen": ["RH 30 · Knie re · TESTBEFUND Gelenkerguss"], "weitere_laufen": False}
R0, R1 = M.rahmen()


class Absturz(BaseException):
    """Steht für den nativen Absturz: nichts im Wächter fängt ihn (BaseException), bestätigt wird nichts mehr."""


class Uhr:
    def __init__(self):
        self.t = 2_000_000.0

    def __call__(self):
        return self.t


class Api:
    def __init__(self, uhr, art="ok"):
        self.uhr, self.art, self.procs, self.wins, self.texte = uhr, art, [], [], {}
        self.pastes, self.abbruch, self.schritt = 0, False, ""
        self.tor = threading.Event()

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
        if self.art == "absturz":
            raise Absturz()
        if self.art == "haengt":
            self.schritt = "WM_PASTE"
            self.tor.wait(5)                   # Empfänger antwortet nicht
            return False, "abgebrochen (Frist)"
        self.pastes += 1
        self.texte[edit] = self.texte.get(edit, "") + text.replace("\r\n", "\n")
        return True, ""


def neu(api, merker_ordner, frist_s=0.2):
    uhr = api.uhr
    cfg = types.SimpleNamespace(sm_senf=["kp"], sm_ibl=[], senf_ordner="S", ibl_ablage=os.path.join(tmp, "ibl"),
                                sm_schalter_ordner=os.path.join(tmp, "Bruecke"))
    logs, starts = [], []
    w = M.Waechter(api, cfg, M.Merker(merker_ordner, None, jetzt=uhr), log=logs.append, jetzt=uhr,
                   lese_senf=lambda o, nr: ("da", SENF), existiert=lambda p: p.endswith(M.SM_FREIGABE_DATEI),
                   frist_s=frist_s, neustart=starts.append)
    return w, logs, starts


def oeffnen(api, uhr, hwnd=100, pid=7, text="Diktat vom Arzt.\r\n"):
    api.procs = [(pid, uhr.t - 1, CMD)]
    api.wins = [(hwnd, pid, TITEL)]
    api.texte[f"E{hwnd}"] = text


def takte(w, uhr, n=3, s=0.5):
    for _ in range(n):
        uhr.t += s
        w.takt()


# 3. hängender Einfüge-Empfänger: Frist greift, Nebenthreads (Lebenszeichen/Herzschlag) laufen derweil weiter
uhr = Uhr()
api = Api(uhr, "haengt")
mo = tempfile.mkdtemp(dir=tmp)
w, logs, starts = neu(api, mo)
takte(w, uhr, 1)
oeffnen(api, uhr)
ticks = []
stopp = threading.Event()
neben = threading.Thread(target=lambda: [ticks.append(1) or time.sleep(0.02) for _ in iter(lambda: stopp.is_set(), True)],
                         daemon=True)
neben.start()
t0 = time.monotonic()
takte(w, uhr, 12)
dauer = time.monotonic() - t0
stopp.set()
check("Hängender Empfänger: Frist greift (Takt nach < 2 s zurück), Neustart angestoßen, Log nennt den Schritt",
      dauer < 2 and len(starts) == 1 and any("Einfügen hängt seit" in l and "WM_PASTE" in l for l in logs),
      (dauer, starts, logs[-3:]))
check("Hängender Empfänger: ein anderer Thread lief währenddessen weiter (Prozess friert nicht ein)", len(ticks) >= 5,
      len(ticks))
api.tor.set()

# 4a. Absturz mitten im Einfügen → Merker „unbestätigt“ bleibt; nächster Wächter fügt beim Öffnen ein (Senf fehlt)
uhr = Uhr()
api = Api(uhr, "absturz")
mo = tempfile.mkdtemp(dir=tmp)
w, logs, starts = neu(api, mo)
takte(w, uhr, 1)
oeffnen(api, uhr)
abgestuerzt = False
try:
    takte(w, uhr, 12)
except Absturz:
    abgestuerzt = True
m = json.load(open(os.path.join(mo, f"{NR}.json"), encoding="utf-8"))
check("Absturz im Einfügen: Merker steht auf „eingefügt“ UND „unbestätigt“ (kein Abschluss)",
      abgestuerzt and "senf" in m.get("eingefuegt", {}) and "senf" in m.get("unbestaetigt", {}), m)
api.art = "ok"
api.wins = []
w2, logs2, _ = neu(api, mo)              # Wachhund startet einen neuen Wächter
takte(w2, uhr, 1)
oeffnen(api, uhr, hwnd=101, pid=8)        # Peter öffnet das Diktat wieder
takte(w2, uhr, 14)
txt = api.texte["E101"]
check("… nächstes Öffnen: Senf fehlt im Text → eingefügt, genau einmal",
      txt.count("TESTBEFUND Gelenkerguss") == 1 and api.pastes == 1, (txt, logs2))
check("… Log nennt „Einfügen beim letzten Mal ohne Abschluss“",
      any("ohne Abschluss" in l and "erkannt" in l for l in logs2), logs2[:3])
m = json.load(open(os.path.join(mo, f"{NR}.json"), encoding="utf-8"))
check("… danach Merker bestätigt (kein „unbestätigt“ mehr)", "senf" in m["eingefuegt"] and not m.get("unbestaetigt"), m)
api.wins = []
takte(w2, uhr, 2)
oeffnen(api, uhr, hwnd=102, pid=9, text=txt)
takte(w2, uhr, 14)
check("… noch einmal öffnen → nichts mehr eingefügt (nie doppelt)", api.pastes == 1
      and api.texte["E102"].count("TESTBEFUND") == 1, api.texte["E102"])

# 4b. Absturz NACH dem WM_PASTE (Senf-Rahmen steht schon drin) → beim nächsten Öffnen nur gemerkt
uhr = Uhr()
api = Api(uhr, "absturz")
mo = tempfile.mkdtemp(dir=tmp)
w, logs, _ = neu(api, mo)
takte(w, uhr, 1)
oeffnen(api, uhr)
try:
    takte(w, uhr, 12)
except Absturz:
    pass
api.art = "ok"
api.wins = []
w2, logs2, _ = neu(api, mo)
takte(w2, uhr, 1)
schon = "Diktat vom Arzt.\r\n" + R0 + "\r\nRH 30 · Knie re · TESTBEFUND Gelenkerguss (vom Arzt gekürzt)\r\n" + R1
oeffnen(api, uhr, hwnd=101, pid=8, text=schon)
takte(w2, uhr, 14)
check("Absturz nach dem Einfügen (Rahmen steht drin) → nächstes Öffnen fügt nichts ein (nie doppelt)",
      api.pastes == 0 and api.texte["E101"] == schon, (api.pastes, logs2))

# 4c. Normalfall: Merker nach dem Einfügen bestätigt, Wiederöffnen ohne „ohne Abschluss“
uhr = Uhr()
api = Api(uhr, "ok")
mo = tempfile.mkdtemp(dir=tmp)
w, logs, _ = neu(api, mo)
takte(w, uhr, 1)
oeffnen(api, uhr)
takte(w, uhr, 14)
m = json.load(open(os.path.join(mo, f"{NR}.json"), encoding="utf-8"))
check("Normalfall: genau einmal eingefügt, Merker ohne „unbestätigt“", api.pastes == 1 and not m.get("unbestaetigt"), m)
api.texte["E100"] = "Neu formuliert vom Arzt.\r\n"     # Arzt löscht den Senf (und formuliert um)
takte(w, uhr, 70)
api.wins = []
takte(w, uhr, 2)
w2, logs2, _ = neu(api, mo)
takte(w2, uhr, 1)
oeffnen(api, uhr, hwnd=101, pid=8)        # Senf vom Arzt gelöscht → trotzdem nie erneut
takte(w2, uhr, 14)
check("Normalfall: Wiederöffnen (Senf vom Arzt gelöscht) → nichts erneut, kein „ohne Abschluss“",
      api.pastes == 1 and not any("ohne Abschluss" in l for l in logs2), logs2[:2])
mk = M.Merker(tempfile.mkdtemp(dir=tmp), None)
mk.schreiben(NR, ["senf"], unbestaetigt=True)
mk.zuruecknehmen(NR, ["senf"])
check("Merker: zuruecknehmen trägt auch „unbestätigt“ aus", mk.lesen(NR)["unbestaetigt"] == {} and
      mk.lesen(NR)["eingefuegt"] == {})


# ───────────────────────── 5. Wachhund ─────────────────────────
J = 3_000_000.0
LZ = {"pid": 21036, "zeit": J - 20, "start": J - 4000, "zustand": "laeuft"}
WCMD = r'"X:\KaiScribe\Programm\KaiScribe.exe" --sm-waechter'
info_ok = (J - 4001, WCMD)
check("Wachhund: Lebenszeichen frisch → nichts", W.entscheiden(LZ, J, info_ok, True, "KaiScribe.exe")[0] is None)
a, g, _ = W.entscheiden(dict(LZ, zeit=J - 151), J, info_ok, True, "KaiScribe.exe")
check("Wachhund: Lebenszeichen 151 s alt, pid lebt und ist der Wächter → beenden (+ Nachfolger)",
      a == "beenden" and "pid 21036 stand seit" in g, (a, g))
check("Wachhund: 149 s alt → noch nichts", W.entscheiden(dict(LZ, zeit=J - 149), J, info_ok, True, "KaiScribe.exe")[0] is None)
a, g, n = W.entscheiden(dict(LZ, zeit=J - 1600), J, None, False, "KaiScribe.exe", 0)
check("Wachhund: pid weg + kein Mutex → erst beim 2. Mal starten (kein Wettlauf mit einem Selbst-Neustart)",
      a is None and n == 1, (a, g, n))
a, g, n = W.entscheiden(dict(LZ, zeit=J - 1600), J, None, False, "KaiScribe.exe", n)
check("… beim 2. Mal → starten, Grund „ist weg (Absturz?)“", a == "starten" and "ist weg (Absturz?)" in g, (a, g))
check("Wachhund: pid weg, aber ein anderer Wächter hält den Mutex → nichts",
      W.entscheiden(dict(LZ, zeit=J - 1600), J, None, True, "KaiScribe.exe", 1)[0] is None)
a, g, _ = W.entscheiden(dict(LZ, zeit=J - 1600), J, (J - 10, r"C:\Windows\notepad.exe"), True, "KaiScribe.exe")
check("Wachhund: pid an ein anderes Programm vergeben → NIE beenden", a is None, (a, g))
a, g, _ = W.entscheiden(dict(LZ, zeit=J - 1600), J, (J - 10, WCMD), True, "KaiScribe.exe")
check("Wachhund: pid ist ein JÜNGERER Wächter (Startzeit passt nicht) → nie beenden", a is None, (a, g))
a, g, _ = W.entscheiden(dict(LZ, zeit=J - 1600), J, (J - 4001, WCMD + " " + W.WACHHUND_ARG), True, "KaiScribe.exe")
check("Wachhund: pid ist ein Wachhund → nie beenden", a is None, (a, g))
check("Wachhund: Wächter mit altem EXE-Namen rakscribe26.exe wird erkannt",
      W.passt((J - 4001, r'"X:\KaiScribe\Programm\rakscribe26.exe" --sm-waechter --nachfolger'), LZ, "KaiScribe.exe"))
a, g, _ = W.entscheiden(dict(LZ, zustand="beendet", grund="Windows-Abmeldung"), J, None, False, "KaiScribe.exe")
check("Wachhund: Wächter beendet (Abmeldung) und kein Mutex → Wachhund endet", a == "ende" and "Abmeldung" in g, (a, g))
check("Wachhund: kein Lebenszeichen → nichts", W.entscheiden(None, J, None, False, "KaiScribe.exe")[0] is None)
check("Wachhund-Argument enthält „--sm-waechter“ (Brücke/Starter/Tausch zählen ihn nie als Fenster), startet aber nie "
      "den Wächter-Modus", "--sm-waechter" in W.WACHHUND_ARG and M.waechter_gewuenscht([W.WACHHUND_ARG]) == (False, False))
br = W.Bremse(pause_s=180, max_starts=3)
z = [br.darf(J)]
br.gestartet(J)
z += [br.darf(J + 100), br.darf(J + 181)]
br.gestartet(J + 181)
br.gestartet(J + 400)
z += [br.darf(J + 700), br.darf(J + 3700)]
check("Wachhund-Bremse: 180 s Pause nach jedem Start, höchstens 3 je Stunde", z == [True, False, True, False, True], z)
ev = ("Event[0]:\r\n  Log Name: Application\r\n  Source: Application Error\r\nDescription:\r\nName der fehlerhaften Anwendung: "
      "KaiScribe.exe, Version: 0.0.0.0\r\nName des fehlerhaften Moduls: python312.dll, Version: 3.12.8150.1013\r\n"
      "Ausnahmecode: 0xc0000005\r\nFehleroffset: 0x00000000001a2b3c\r\nEvent[1]:\r\n  Source: Application Error\r\n"
      "Name der fehlerhaften Anwendung: chrome.exe\r\nName des fehlerhaften Moduls: x.dll\r\n")
kurz = W.ereignis_kurz(ev, "KaiScribe.exe")
check("Ereignisanzeige-Auszug: Modul, Ausnahmecode, Offset des KaiScribe-Eintrags (fremde Programme nicht)",
      "python312.dll" in kurz and "0xc0000005" in kurz and "0x00000000001a2b3c" in kurz and "x.dll" not in kurz, kurz)
check("Ereignisanzeige: nicht lesbar → leer, nie Ausnahme",
      W.ereignis_lesen("KaiScribe.exe", run=lambda *a, **k: (_ for _ in ()).throw(OSError("kein wevtutil"))) == "")
befehle = []
check("Wachhund starten: Befehl mit Lebenszeichen-Ordner, losgelöst",
      W.starten(r"X:\KaiScribe\Programm\KaiScribe.exe", r"X:\KaiScribe\Daten\waechter",
                popen=lambda cmd, **k: befehle.append((cmd, k))) and befehle[0][0][1:] ==
      [W.WACHHUND_ARG, "--lz", r"X:\KaiScribe\Daten\waechter"] and "PYINSTALLER_RESET_ENVIRONMENT" in befehle[0][1]["env"],
      befehle)
check("Wachhund-Argumente: --lz <Ordner>", W.argumente([W.WACHHUND_ARG, "--lz", "Y:\\w"]) == "Y:\\w"
      and W.argumente([W.WACHHUND_ARG]) is None)
check("Wachhund: ohne Windows Mutex unbekannt → sichern startet nichts", W.mutex_da(W.MUTEX) is None
      and W.sichern(r"X:\K.exe", "o") is False)
quelle = (ROOT / "source_code" / "RaKScribe.py").read_text(encoding="utf-8")
check("RaKScribe.py: Wachhund-Weiche VOR den schweren Imports (keyboard, Tk)",
      0 < quelle.find("--sm-waechter-wachhund") < quelle.find("import keyboard"))
check("RaKScribe.py: Wächter richtet Absturz-Protokoll ein, Lebenszeichen lokal, Wachhund jede Minute",
      "_abs.einrichten(" in quelle and "lokal=lokal).starten()" in quelle and quelle.count("wachhund_sichern()") >= 3)
check("build-exe.yml: absturz + wachhund gebündelt",
      all(f"--hidden-import={m}" in (ROOT / ".github" / "workflows" / "build-exe.yml").read_text(encoding="utf-8")
          for m in ("absturz", "wachhund")))


# ───────────────────────── 6. Absturz-Protokoll ─────────────────────────
class FH:
    def __init__(self):
        self.an = None

    def enable(self, file=None, all_threads=False):
        self.an = (file, all_threads)


xo, lo = os.path.join(tmp, "X", "protokolle"), os.path.join(tmp, "lokal")
fh = FH()
logs = []
alt_sys, alt_thr = sys.excepthook, threading.excepthook
sys.excepthook = lambda *a: None                        # Standard-Haken (druckt) für den Test stumm
pfad = A.einrichten(xo, lo, "CASWS10", "3.35.1", "CASWS10/cas", log=logs.append, fh=fh)
check("Absturz-Protokoll: X:\\…\\protokolle\\absturz_<PC>.log, faulthandler für alle Threads an",
      pfad == os.path.join(xo, "absturz_CASWS10.log") and fh.an is not None and fh.an[1] is True, (pfad, fh.an))
try:
    raise ValueError("Testfehler")
except ValueError:
    sys.excepthook(*sys.exc_info())
th = threading.Thread(target=lambda: 1 / 0, name="sm-test")
th.start()
th.join()
inhalt = open(pfad, encoding="utf-8").read()
check("Absturz-Protokoll: Kopf (Version, pid), Traceback aus Hauptthread und Thread „sm-test“",
      "KaiScribe 3.35.1 Wächter pid" in inhalt and "ValueError: Testfehler" in inhalt and "Thread sm-test" in inhalt
      and "ZeroDivisionError" in inhalt, inhalt[-400:])
check("Absturz-Protokoll: Log-Zeilen zu beiden Fehlern",
      any("nicht gefangener Fehler ValueError" in l for l in logs) and any("Thread sm-test" in l for l in logs), logs)
sys.excepthook, threading.excepthook = alt_sys, alt_thr
datei_statt_ordner = os.path.join(tmp, "keinordner")
open(datei_statt_ordner, "w").close()
fh2 = FH()
pfad2 = A.einrichten(os.path.join(datei_statt_ordner, "protokolle"), lo, "CASWS10", "3.35.1", "w", fh=fh2)
sys.excepthook, threading.excepthook = alt_sys, alt_thr
check("Absturz-Protokoll: X: nicht schreibbar → lokal absturz.log", pfad2 == os.path.join(lo, "absturz.log") and fh2.an,
      pfad2)
pfad3 = A.einrichten(None, None, "PC", "v", "w", log=logs.append, fh=FH())
check("Absturz-Protokoll: gar nichts schreibbar → None, Log-Zeile, keine Ausnahme",
      pfad3 is None and any("nicht schreibbar" in l for l in logs))


# ───────────────────────── 6b. Abnahme-Auslöser ─────────────────────────
tf = os.path.join(tmp, "sm_testfall.txt")
open(tf, "w", encoding="utf-8").write("einfrieren\n")
check("Testfall: „einfrieren“ gelesen und Datei sofort gelöscht (einmalig)", M.testfall_lesen(tf) == "einfrieren"
      and not os.path.exists(tf))
check("Testfall: ohne Datei → None", M.testfall_lesen(tf) is None)
open(tf, "w", encoding="utf-8").write("absturz")
check("Testfall: zu alte Datei → None (bleibt liegen)", M.testfall_lesen(tf, jetzt=lambda: time.time() + 1000) is None
      and os.path.exists(tf))
open(tf, "w", encoding="utf-8").write("irgendwas")
check("Testfall: unbekannter Inhalt → None", M.testfall_lesen(tf) is None)
_src = (ROOT / "source_code" / "sm_einfuegen.py").read_text(encoding="utf-8")
check("Testfall „absturz“: nativer Thread statt ctypes.string_at (das fängt ctypes als OSError ab)",
      "k.CreateThread(None, 0, 1, None, 0, None)" in _src and "TerminateProcess" in _src
      and "ctypes.string_at(1, 1)  " not in _src.replace("ctypes.string_at(1, 1) fängt", ""))
check("Win32.einfuegen ruft den Testfall vor dem ersten Schritt auf",
      "self._testfall()\n        self._schritt(\"Markierung lesen\")" in (ROOT / "source_code" / "sm_einfuegen.py").read_text(encoding="utf-8"))


# ───────────────────────── 7. Lebenszeichen lokal ─────────────────────────
xw, lw = os.path.join(tmp, "Xw"), os.path.join(tmp, "lw")
env = {"COMPUTERNAME": "CASWS10", "USERNAME": "cas"}
uhr_lz = [100.0]
tk = L.Takt(xw, "3.35.1", pid=4068, environ=env, uhr=lambda: uhr_lz[0], lokal=lw)
tk.einmal()
check("Lebenszeichen: auf X: und lokal geschrieben", L.lesen(xw, env)["pid"] == 4068 and L.lesen(lw, env)["pid"] == 4068)
uhr_lz[0] = 200.0
tk.ordner = os.path.join(datei_statt_ordner, "w")       # X: weg
tk.einmal()
tk.ordner = xw
check("Lebenszeichen: X: weg → lokal weiter frisch, juengstes nimmt das lokale",
      L.juengstes([lw, xw], env)["zeit"] == 200.0 and L.lesen(xw, env)["zeit"] == 100.0)
check("Lebenszeichen: nichts da → None", L.juengstes([os.path.join(tmp, "nix")], env) is None)

print(f"\n{'ALLE GRÜN' if not fails else f'{fails} ROT'}")
sys.exit(1 if fails else 0)
