"""Absturz-Protokoll des SpeechMagic-Wächters (sm-waechter-eingefroren-n1, 09.12.2026) — ohne Tk/Windows importierbar.

Live 09.12. 08:47:38 (RH030): Der Wächter-Prozess an Peters PC war nach „füge ein“ einfach weg (Taskmanager leer), ohne
Log-Zeile und ohne Traceback – ein nativer Absturz (Zugriffsverletzung o. ä.) beendet den Prozess, bevor Python etwas
schreiben kann. Darum schreibt der Wächter ab jetzt:
  - faulthandler (alle Threads) in X:\\KaiScribe\\Daten\\protokolle\\absturz_<PC>.log (X: fehlt → lokal
    %LOCALAPPDATA%\\RaKScribe\\speechmagic\\absturz.log) – bei einem nativen Absturz steht dort der Python-Stack jedes Threads,
  - nicht gefangene Python-Fehler (sys.excepthook, threading.excepthook) ebenfalls dorthin und ins rakscribe.log.
Kein Diktattext, keine Namen: nur Stack (Dateien, Zeilen, Funktionen), Zeit, PC, Version, pid.
Hinweis: faulthandler meldet unter Windows auch Ausnahmen, die Windows selbst danach abfängt („Windows fatal exception“
ohne folgendes Prozessende) – entscheidend ist die letzte Meldung vor dem Verschwinden der pid (Wachhund-Zeile im Log).
"""
import os
import sys
import threading
import time
import traceback

DATEI_X = "absturz_{host}.log"
DATEI_LOKAL = "absturz.log"
MAX_BYTES = 2_000_000          # größer → beim Start auf .alt verschieben (eine Generation)

_OFFEN = []                    # offene Datei (faulthandler braucht sie bis zum Prozessende)


def _kopf(version, pid, wer, jetzt=None):
    t = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(time.time() if jetzt is None else jetzt))
    return f"=== {t} KaiScribe {version} Wächter pid {pid} ({wer}) – Absturz-Protokoll an ===\n"


def oeffnen(ordner_x, lokal, host, oeffne=open, groesse=os.path.getsize, ersetzen=os.replace):
    """Datei fürs Absturz-Protokoll öffnen: zuerst X:, sonst lokal → (datei, pfad) | (None, None)."""
    for ordner, name in ((ordner_x, DATEI_X.format(host=host)), (lokal, DATEI_LOKAL)):
        if not ordner:
            continue
        p = os.path.join(ordner, name)
        try:
            os.makedirs(ordner, exist_ok=True)
            try:
                if groesse(p) > MAX_BYTES:
                    ersetzen(p, p + ".alt")
            except OSError:
                pass
            f = oeffne(p, "a", encoding="utf-8")
            return f, p
        except OSError:
            continue
    return None, None


def einrichten(ordner_x, lokal, host, version, wer, log=None, fh=None):
    """faulthandler + Ausnahme-Haken einrichten → Pfad der Datei | None. Nie eine Ausnahme."""
    log = log or (lambda *_: None)
    try:
        f, pfad = oeffnen(ordner_x, lokal, host)
        if f is None:
            log(f"[SM] Absturz-Protokoll nicht schreibbar ({ordner_x} / {lokal})")
            return None
        f.write(_kopf(version, os.getpid(), wer))
        f.flush()
        _OFFEN.append(f)
        if fh is None:
            import faulthandler as fh
        fh.enable(file=f, all_threads=True)
        haken_setzen(f, log)
        return pfad
    except Exception as e:      # noqa: BLE001 – Protokoll darf den Wächter nie verhindern
        try:
            log(f"[SM] Absturz-Protokoll nicht eingerichtet ({type(e).__name__}: {e})")
        except Exception:
            pass
        return None


def _schreiben(f, text):
    try:
        f.write(text)
        f.flush()
    except Exception:
        pass


def haken_setzen(f, log):
    """sys.excepthook und threading.excepthook: Traceback in die Absturz-Datei und eine Zeile ins Log."""
    alt_sys = sys.excepthook

    def sys_haken(typ, wert, tb):
        t = time.strftime("%Y-%m-%d %H:%M:%S")
        _schreiben(f, f"--- {t} nicht gefangener Fehler (Hauptthread) ---\n" + "".join(traceback.format_exception(typ, wert, tb)))
        try:
            log(f"[SM] Wächter: nicht gefangener Fehler {typ.__name__}: {wert} (Traceback im Absturz-Protokoll)")
        except Exception:
            pass
        try:
            alt_sys(typ, wert, tb)
        except Exception:
            pass

    def thread_haken(a):
        if a.exc_type is SystemExit:
            return
        t = time.strftime("%Y-%m-%d %H:%M:%S")
        name = getattr(a.thread, "name", "?")
        _schreiben(f, f"--- {t} nicht gefangener Fehler im Thread {name} ---\n"
                   + "".join(traceback.format_exception(a.exc_type, a.exc_value, a.exc_traceback)))
        try:
            log(f"[SM] Wächter: Thread {name} mit Fehler beendet ({a.exc_type.__name__}: {a.exc_value})")
        except Exception:
            pass

    sys.excepthook = sys_haken
    threading.excepthook = thread_haken
    return sys_haken, thread_haken
