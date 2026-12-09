"""Lebenszeichen des SpeechMagic-Wächters (kaiscribe-autostart-ueberall-n1, Georg 02.12.2026: „es soll immer überall alles
laufen, wenn wir in der Früh starten“) — ohne Tk/Windows importierbar (tests/offline/test_autostart_ueberall.py).

Befund 02.12.: An RAKCLIENT04 (Benutzer plaza) lief bis 08:17 kein Wächter; die einzige Start-Zeile des Morgens (07:27:39)
war keinem PC zuzuordnen, weil rakscribe.log auf X: von allen PCs gemeinsam beschrieben wird und die Wächter-Zeilen weder
PC noch Benutzer nannten. Darum:
  - jede Start-/End-Zeile des Wächters nennt „<HOST>/<benutzer>“ (kennung()),
  - der Wächter schreibt jede Minute X:\\KaiScribe\\Daten\\waechter\\<HOST>-<benutzer>.json (Version, Zeit, pid),
  - der Wächter-Starter (Autostart/geplante Aufgabe) legt bei der Anmeldung <HOST>-<benutzer>.anmeldung.txt daneben.
sm-waechter-eingefroren-n1 (09.12.2026): zusätzlich eine lokale Kopie (%LOCALAPPDATA%\\RaKScribe\\speechmagic) – der
Wachhund (wachhund.py) nimmt die jüngere der beiden, damit ein kurz fehlendes X: nie einen gesunden Wächter beenden lässt.
Der Morgen-Check (tools/waechter_morgencheck.py, Hetzner, no-agent) liest beides über die Automaten-VM und meldet einen PC
mit Anmeldung/Nutzung seit 06:00, aber ohne frisches Lebenszeichen. Keine Patientendaten in diesen Dateien.
"""
import os
import re
import threading
import time

ORDNER_STANDARD = "X:\\KaiScribe\\Daten\\waechter"
TAKT_S = 60
ENDUNG = ".json"
ANMELDUNG_ENDUNG = ".anmeldung.txt"
FORMAT = 1


def _sauber(text, standard):
    """Wie nutzung.pc_name: nur A–Z, 0–9, _ und - (Dateiname auf X:, gleiches Muster im VBS-Starter)."""
    return re.sub(r"[^A-Za-z0-9_-]", "_", str(text or "").strip())[:40] or standard


def host(environ=None):
    env = os.environ if environ is None else environ
    return _sauber(env.get("COMPUTERNAME") or env.get("HOSTNAME"), "pc")


def benutzer(environ=None):
    env = os.environ if environ is None else environ
    return _sauber(env.get("USERNAME") or env.get("USER"), "benutzer")


def kennung(environ=None):
    """„HOST/benutzer“ für die Protokollzeilen (rakscribe.log liegt auf X: und gilt für alle PCs)."""
    return f"{host(environ)}/{benutzer(environ)}"


def datei_name(environ=None):
    return f"{host(environ)}-{benutzer(environ)}"


def aus(ordner):
    return not ordner or str(ordner).strip().lower() in ("aus", "-", "0", "nein")


def pfad(ordner, environ=None):
    return os.path.join(ordner, datei_name(environ) + ENDUNG)


def daten(version, pid, start, nachfolger=False, jetzt=None, environ=None, zustand="laeuft", grund=""):
    """Inhalt der Lebenszeichen-Datei — nur Technik (PC, Windows-Benutzer, Version, Zeiten)."""
    t = time.time() if jetzt is None else jetzt
    d = {"format": FORMAT, "host": host(environ), "benutzer": benutzer(environ), "version": str(version),
         "pid": int(pid), "zeit": round(float(t), 1),
         "zeit_text": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t)),
         "start": round(float(start), 1), "nachfolger": bool(nachfolger), "zustand": zustand}
    if grund:
        d["grund"] = str(grund)[:120]
    return d


def lesen(ordner, environ=None):
    """Lebenszeichen dieses PCs/Benutzers aus ordner → dict | None (fehlt/kaputt/X: nicht erreichbar)."""
    import json
    if aus(ordner):
        return None
    try:
        with open(pfad(ordner, environ), encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return None
    return d if isinstance(d, dict) else None


def juengstes(ordner_liste, environ=None):
    """Das jüngste Lebenszeichen (Feld zeit) aus mehreren Ordnern (lokal + X:) → dict | None."""
    alle = [d for d in (lesen(o, environ) for o in ordner_liste if o) if d is not None]
    def zeit(d):
        try:
            return float(d.get("zeit") or 0)
        except (TypeError, ValueError):
            return 0.0
    return max(alle, key=zeit) if alle else None


def schreiben(ordner, inhalt, environ=None):
    """Atomar schreiben (tmp + replace). → True/False; X: fehlt → False (nie eine Ausnahme)."""
    import json
    if aus(ordner):
        return False
    ziel = pfad(ordner, environ)
    tmp = f"{ziel}.{os.getpid()}.tmp"
    try:
        os.makedirs(ordner, exist_ok=True)
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(inhalt, f, ensure_ascii=False)
        os.replace(tmp, ziel)
        return True
    except OSError:
        try:
            os.remove(tmp)
        except OSError:
            pass
        return False


class Takt:
    """Hintergrund-Thread: sofort und dann jede Minute das Lebenszeichen schreiben. Ins Protokoll nur Wechsel
    (erstes Mal geschrieben / X: nicht erreichbar / wieder da) — nicht jede Minute eine Zeile."""

    def __init__(self, ordner, version, pid=None, nachfolger=False, log=None, takt_s=TAKT_S, uhr=time.time,
                 environ=None, schreiber=schreiben, lokal=None):
        self.ordner, self.version, self.nachfolger = ordner, version, nachfolger
        self.lokal = lokal          # sm-waechter-eingefroren-n1: lokale Kopie für den Wachhund (None = keine)
        self.pid = os.getpid() if pid is None else pid
        self.log = log or (lambda *a: None)
        self.takt_s, self.uhr, self.environ, self.schreiber = takt_s, uhr, environ, schreiber
        self.start = uhr()
        self.ok = None            # None = noch nie versucht
        self.anzahl = 0
        self._stopp = threading.Event()
        self._thread = None

    def einmal(self, zustand="laeuft", grund=""):
        if aus(self.ordner):
            return False
        inhalt = daten(self.version, self.pid, self.start, self.nachfolger, jetzt=self.uhr(), environ=self.environ,
                       zustand=zustand, grund=grund)
        ok = bool(self.schreiber(self.ordner, inhalt, self.environ))
        if self.lokal and not aus(self.lokal):
            try:
                self.schreiber(self.lokal, inhalt, self.environ)
            except Exception:
                pass
        if ok:
            self.anzahl += 1
        if ok != self.ok:
            ziel = pfad(self.ordner, self.environ)
            if ok:
                self.log(f"[SM] Lebenszeichen {'wieder ' if self.ok is False else ''}geschrieben: {ziel} "
                         f"(jede {self.takt_s} s)")
            else:
                self.log(f"[SM] Lebenszeichen nicht schreibbar: {ziel} (X: fehlt?) – versuche es jede {self.takt_s} s")
        self.ok = ok
        return ok

    def _lauf(self):
        while not self._stopp.is_set():
            try:
                self.einmal()
            except Exception:
                pass
            self._stopp.wait(self.takt_s)

    def starten(self):
        if aus(self.ordner):
            self.log("[SM] Lebenszeichen aus (WAECHTER_ORDNER = aus)")
            return self
        self._thread = threading.Thread(target=self._lauf, name="waechter-lebenszeichen", daemon=True)
        self._thread.start()
        return self

    def beenden(self, grund=""):
        self._stopp.set()
        try:
            self.einmal(zustand="beendet", grund=grund)
        except Exception:
            pass
