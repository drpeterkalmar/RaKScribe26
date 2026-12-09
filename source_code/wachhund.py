"""Wachhund des SpeechMagic-Wächters (sm-waechter-eingefroren-n1, Peter 09.12.2026) — Entscheidung ohne Windows testbar.

Live 09.12. 08:47:38 (RH030, Peters PC CASWS10): Der Wächter-Prozess war nach „füge ein“ still weg (nativer Absturz) –
Frist und Herzschlag im selben Prozess sind dann mit weg, und an diesem PC lief kein KaiScribe-Fenster, das ihn neu
gestartet hätte. RH037 und alle späteren kp-Diktate bekamen keinen Senf, bis Peter um 09:15 KaiScribe neu startete.

Darum bewacht ihn jetzt ein eigener kleiner Prozess von AUSSEN: KaiScribe.exe --sm-waechter-wachhund (einer je
Windows-Sitzung, Mutex Local\\KaiScribe-SM-Wachhund; der Wächter startet ihn beim Start und jede Minute, falls er fehlt).
Alle WACHHUND_TAKT_S liest er das Lebenszeichen <PC>-<benutzer>.json (lokal und X:, das jüngere gilt):
  - zustand „laeuft“, die pid lebt, ist KaiScribe mit --sm-waechter und passt zur Startzeit, aber das Lebenszeichen ist
    älter als ALT_S (Takt 60 s) → genau diese pid beenden (TerminateProcess, nie nach Muster) und als Nachfolger neu
    starten. Log „[SM] Wachhund (<PC>/<benutzer>): Wächter pid … stand seit …, beendet und neu gestartet“.
  - zustand „laeuft“, aber die pid gibt es nicht mehr (oder sie gehört inzwischen einem anderen Prozess) und kein
    Wächter hält den Mutex (zweimal hintereinander gesehen) → neu starten. Log „… Wächter pid … ist weg (Absturz?) …“,
    dazu – falls lesbar – der letzte „Application Error“ der EXE aus der Windows-Ereignisanzeige (Modul, Code, Offset).
  - zustand „beendet“ (Abmeldung, SM aus, neue EXE) und kein Wächter → der Wachhund endet auch.
  - neue EXE am selben Ort → Wachhund aus der neuen EXE starten und enden.
Nie doppelt einfügen: der Nachfolger übernimmt keine beim Start offenen Diktate ohne Übergabe, der Merker bleibt; ein
Einfügen ohne Abschluss wird beim nächsten Öffnen anhand des Textes entschieden (sm_einfuegen, Merker „unbestätigt“).
Bremse: nach jedem Start PAUSE_S Ruhe, höchstens MAX_STARTS je Stunde.
"""
import os
import re
import subprocess
import sys
import time

WACHHUND_ARG = "--sm-waechter-wachhund"   # enthält „--sm-waechter“: Brücke/Starter/Tausch zählen ihn nie als Fenster
WAECHTER_ARG = "--sm-waechter"
MUTEX = "Local\\KaiScribe-SM-Wachhund"
WAECHTER_MUTEX = "Local\\KaiScribe-SM-Waechter"
WACHHUND_TAKT_S = 20
ALT_S = 150                  # Lebenszeichen älter (Takt 60 s) → Wächter steht
EXE_NAMEN = ("kaiscribe.exe", "rakscribe26.exe")   # alter und neuer Name derselben EXE
START_TOLERANZ_S = 30        # Startzeit im Lebenszeichen ↔ Prozess-Erstellzeit (pid wiederverwendet?)
PAUSE_S = 180                # nach einem Neustart so lange nichts tun
MAX_STARTS = 5               # je Stunde
WEG_BESTAETIGEN = 2          # „pid weg + kein Mutex“ so oft hintereinander, bevor er startet (kein Wettlauf mit Neustart)
STARTWARTEN_S = 30           # neuer Wachhund wartet so lange auf den Mutex des alten


def _zahl(x, standard=0.0):
    try:
        return float(x)
    except (TypeError, ValueError):
        return standard


def passt(info, lz, exe_name):
    """Ist der Prozess info = (erstellt, befehlszeile) der Wächter aus dem Lebenszeichen lz? (Name + Argument + Startzeit)"""
    if not info:
        return False
    erstellt, cmd = info
    c = str(cmd or "").lower()
    if WAECHTER_ARG not in c or WACHHUND_ARG in c:
        return False
    if exe_name and exe_name.lower() not in c and not any(n in c for n in EXE_NAMEN):
        return False
    if erstellt is None:
        return False
    return abs(float(erstellt) - _zahl(lz.get("start"))) <= START_TOLERANZ_S


def entscheiden(lz, jetzt, info, waechter_mutex, exe_name, weg_zaehler=0):
    """Reine Entscheidung → (aktion, grund, weg_zaehler). aktion: None | "beenden" (pid beenden + Nachfolger starten) |
    "starten" (Wächter neu starten) | "ende" (Wachhund endet).
    lz = Lebenszeichen-dict | None, info = (erstellt, befehlszeile) der lz-pid | None (gibt es nicht),
    waechter_mutex = hält irgendein Wächter dieser Sitzung den Mutex (True/False/None = unbekannt)."""
    if lz is None:
        return None, "kein Lebenszeichen", 0
    zustand = str(lz.get("zustand") or "")
    alter = jetzt - _zahl(lz.get("zeit"), jetzt)
    seit = time.strftime("%H:%M:%S", time.localtime(_zahl(lz.get("zeit"), jetzt)))
    pid = lz.get("pid")
    if zustand != "laeuft":
        if waechter_mutex is False:
            return "ende", f"Wächter beendet ({lz.get('grund') or zustand})", 0
        return None, "Wächter beendet, ein anderer hält den Mutex", 0
    if passt(info, lz, exe_name):
        if alter > ALT_S:
            return "beenden", f"Wächter pid {pid} stand seit {seit} ({alter:.0f} s)", 0
        return None, "läuft", 0
    # pid weg (Absturz) oder an einen anderen Prozess vergeben
    if waechter_mutex is False:
        weg_zaehler += 1
        if weg_zaehler >= WEG_BESTAETIGEN:
            return "starten", (f"Wächter pid {pid} ist weg (Absturz?), letztes Lebenszeichen {seit} "
                               f"({alter:.0f} s)"), 0
        return None, "pid weg – noch einmal prüfen", weg_zaehler
    return None, "pid weg, ein anderer Wächter hält den Mutex", 0


class Bremse:
    """Nach jedem Start PAUSE_S Ruhe, höchstens MAX_STARTS je Stunde."""

    def __init__(self, pause_s=PAUSE_S, max_starts=MAX_STARTS):
        self.pause_s, self.max_starts = pause_s, max_starts
        self.starts = []
        self.gemeldet = False

    def darf(self, jetzt):
        self.starts = [t for t in self.starts if jetzt - t < 3600]
        if self.starts and jetzt - self.starts[-1] < self.pause_s:
            return False
        return len(self.starts) < self.max_starts

    def gestartet(self, jetzt):
        self.starts.append(jetzt)


_EREIGNIS_FELDER = re.compile(r"(Name des fehlerhaften Moduls|Faulting module name|Ausnahmecode|Exception code|"
                              r"Fehleroffset|Fault offset|Name der fehlerhaften Anwendung|Faulting application name)"
                              r"\s*:?\s*([^,\r\n]+)", re.I)


def ereignis_kurz(text, exe_name):
    """wevtutil-Text (/f:text) → kurze Zeile aus dem jüngsten „Application Error“ der EXE (Modul, Code, Offset) | ""."""
    if not text:
        return ""
    for block in re.split(r"(?m)^Event\[\d+\]", text):
        if exe_name and exe_name.lower() not in block.lower():
            continue
        felder = [f"{m.group(1).strip()}: {m.group(2).strip()}" for m in _EREIGNIS_FELDER.finditer(block)]
        felder = [f for f in felder if "anwendung" not in f.lower() and "application name" not in f.lower()]
        if felder:
            return "; ".join(felder)[:300]
    return ""


def ereignis_lesen(exe_name, minuten=20, run=subprocess.run):
    """Letzte „Application Error“-Einträge der Ereignisanzeige (nur lesen, eigener PC) → kurze Zeile | ""."""
    q = (f"*[System[Provider[@Name='Application Error'] and TimeCreated[timediff(@SystemTime) <= "
         f"{int(minuten * 60000)}]]]")
    try:
        r = run(["wevtutil", "qe", "Application", f"/q:{q}", "/c:5", "/rd:true", "/f:text"], capture_output=True,
                timeout=20, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        roh = r.stdout or b""
        for enc in ("utf-8", "cp1252", "cp850"):
            try:
                text = roh.decode(enc)
                break
            except UnicodeDecodeError:
                continue
        else:
            text = roh.decode("utf-8", errors="replace")
    except Exception:
        return ""
    return ereignis_kurz(text, exe_name)


# ───────────────────────────── Windows ─────────────────────────────
def _k32():
    import ctypes
    from ctypes import wintypes as w
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateMutexW.argtypes, k.CreateMutexW.restype = [ctypes.c_void_p, w.BOOL, w.LPCWSTR], w.HANDLE
    k.OpenMutexW.argtypes, k.OpenMutexW.restype = [w.DWORD, w.BOOL, w.LPCWSTR], w.HANDLE
    k.CloseHandle.argtypes = [w.HANDLE]
    k.OpenProcess.argtypes, k.OpenProcess.restype = [w.DWORD, w.BOOL, w.DWORD], w.HANDLE
    k.GetExitCodeProcess.argtypes = [w.HANDLE, ctypes.POINTER(w.DWORD)]
    k.TerminateProcess.argtypes = [w.HANDLE, w.UINT]
    k.WaitForSingleObject.argtypes, k.WaitForSingleObject.restype = [w.HANDLE, w.DWORD], w.DWORD
    return ctypes, k


def mutex_da(name):
    """Hält jemand in dieser Sitzung den Mutex name? → True/False, None = unbekannt (kein Windows)."""
    try:
        ctypes, k = _k32()
    except (ImportError, AttributeError, OSError):
        return None
    h = k.OpenMutexW(0x00100000, False, name)
    if h:
        k.CloseHandle(h)
        return True
    return False


def wachhund_laeuft():
    return mutex_da(MUTEX)


_SPERRE = []


def sperre_nehmen(name=MUTEX):
    try:
        ctypes, k = _k32()
    except (ImportError, AttributeError, OSError):
        return True
    h = k.CreateMutexW(None, False, name)
    schon = ctypes.get_last_error() == 183
    if not h:
        return True
    if schon:
        k.CloseHandle(h)
        return False
    _SPERRE.append(h)
    return True


def sperre_freigeben():
    while _SPERRE:
        try:
            _k32()[1].CloseHandle(_SPERRE.pop())
        except Exception:
            pass


def prozess_lebt(pid):
    """True = Prozess pid läuft noch (STILL_ACTIVE), False = weg, None = unbekannt (kein Zugriff)."""
    try:
        ctypes, k = _k32()
        from ctypes import wintypes as w
    except (ImportError, AttributeError, OSError):
        return None
    h = k.OpenProcess(0x1000, False, int(pid))
    if not h:
        return False if ctypes.get_last_error() == 87 else None      # ERROR_INVALID_PARAMETER = gibt es nicht
    try:
        code = w.DWORD(0)
        if not k.GetExitCodeProcess(h, ctypes.byref(code)):
            return None
        return code.value == 259
    finally:
        k.CloseHandle(h)


def beenden(pid, warten_s=10):
    """Genau diese pid hart beenden und auf das Ende warten → True/False."""
    try:
        ctypes, k = _k32()
    except (ImportError, AttributeError, OSError):
        return False
    h = k.OpenProcess(0x0001 | 0x00100000, False, int(pid))   # PROCESS_TERMINATE | SYNCHRONIZE
    if not h:
        return False
    try:
        if not k.TerminateProcess(h, 3):
            return False
        k.WaitForSingleObject(h, int(warten_s * 1000))
        return True
    finally:
        k.CloseHandle(h)


def befehl(exe, ordner):
    return [exe, WACHHUND_ARG] + (["--lz", ordner] if ordner else [])


def starten(exe, ordner, popen=None, umgebung=None):
    """Wachhund losgelöst starten → True/False (wie sm_einfuegen.waechter_starten)."""
    if not exe:
        return False
    import sm_einfuegen as _sme
    popen = popen or subprocess.Popen
    flags = 0
    for n in ("DETACHED_PROCESS", "CREATE_NEW_PROCESS_GROUP", "CREATE_NO_WINDOW"):
        flags |= getattr(subprocess, n, 0)
    try:
        popen(befehl(exe, ordner), creationflags=flags, close_fds=True, cwd=os.path.dirname(exe) or None,
              env=_sme.kind_umgebung(os.environ if umgebung is None else umgebung),
              stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except (OSError, ValueError):
        return False


def sichern(exe, ordner, log=None):
    """Im Wächter (beim Start und jede Minute): läuft kein Wachhund, einen starten → True, wenn gestartet."""
    if not exe or wachhund_laeuft() is not False:
        return False
    ok = starten(exe, ordner)
    if log:
        log(f"[SM] Wachhund {'gestartet' if ok else 'NICHT gestartet'}")
    return ok


def argumente(argv):
    a = list(argv or ())
    ordner = None
    if "--lz" in a:
        i = a.index("--lz")
        ordner = a[i + 1] if i + 1 < len(a) else None
    return ordner


def main(argv):
    """KaiScribe.exe --sm-waechter-wachhund [--lz <Lebenszeichen-Ordner auf X:>] (ohne Tk, ohne die Oberflächen-Module)."""
    import lebenszeichen as _lz
    import protokoll as _prot
    import sm_einfuegen as _sme
    import cas_auftrag as _cas
    exe = os.path.abspath(sys.executable) if getattr(sys, "frozen", False) else None
    log_pfad = os.path.join(os.path.dirname(exe) if exe else os.getcwd(), "rakscribe.log")
    wer = _lz.kennung()

    def log(text):
        try:
            _prot.datei_logger(log_pfad).info(text)
        except Exception:
            pass

    frist = time.time() + STARTWARTEN_S
    while not sperre_nehmen():
        if time.time() >= frist:
            return 0                            # es wacht schon einer
        time.sleep(1)
    ordner = argumente(argv) or _lz.ORDNER_STANDARD
    lokal = os.path.join(_cas.ordner_standard(), "speechmagic")
    exe_name = os.path.basename(exe) if exe else ""
    stand0 = _sme.exe_stand(exe)
    zuletzt_stand = stand0
    bremse = Bremse()
    weg = 0
    log(f"[SM] Wachhund gestartet ({wer}, pid {os.getpid()}; prüft alle {WACHHUND_TAKT_S} s, Grenze {ALT_S} s)")
    from sm_einfuegen import Win32
    try:
        api = Win32()
    except Exception:
        api = None
    while True:
        time.sleep(WACHHUND_TAKT_S)
        try:
            stand = _sme.exe_stand(exe)
            if stand0 is not None and stand is not None and stand != stand0 and stand == zuletzt_stand:
                sperre_freigeben()
                ok = starten(exe, ordner)
                log(f"[SM] Wachhund ({wer}): neue KaiScribe-EXE – Wachhund {'neu gestartet' if ok else 'NICHT neu gestartet'}")
                return 0
            if stand is not None:
                zuletzt_stand = stand
            lz = _lz.juengstes([lokal, ordner])
            jetzt = time.time()
            info = None
            if lz is not None and lz.get("pid"):
                lebt = prozess_lebt(lz.get("pid"))
                if lebt is not False and api is not None:
                    info = api.prozess_info(int(lz.get("pid")))
            aktion, grund, weg = entscheiden(lz, jetzt, info, mutex_da(WAECHTER_MUTEX), exe_name, weg)
            if aktion == "ende":
                log(f"[SM] Wachhund endet ({wer}): {grund}")
                return 0
            if aktion in ("beenden", "starten"):
                if not bremse.darf(jetzt):
                    if not bremse.gemeldet:
                        bremse.gemeldet = True
                        log(f"[SM] Wachhund ({wer}): {grund} – zu viele Neustarts in der letzten Stunde, warte")
                    continue
                bremse.gemeldet = False
                if aktion == "beenden":
                    # nur genau diese pid, nur wenn sie noch der Wächter ist (oben geprüft: Name, Argument, Startzeit)
                    weg_ok = beenden(int(lz["pid"]))
                    ok = _sme.waechter_starten(exe, nachfolger=True)
                    log(f"[SM] Wachhund ({wer}): {grund}, {'beendet' if weg_ok else 'NICHT beendet'} und "
                        f"{'neu gestartet' if ok else 'NICHT neu gestartet'}")
                else:
                    ereignis = ereignis_lesen(exe_name) if exe_name else ""
                    ok = _sme.waechter_starten(exe, nachfolger=True)
                    log(f"[SM] Wachhund ({wer}): {grund} – {'neu gestartet' if ok else 'NICHT neu gestartet'}"
                        + (f"; Ereignisanzeige: {ereignis}" if ereignis else ""))
                bremse.gestartet(jetzt)
        except Exception as e:      # noqa: BLE001 – der Wachhund läuft immer weiter
            log(f"[SM] Wachhund-Fehler ({wer}) {type(e).__name__}: {e}")
