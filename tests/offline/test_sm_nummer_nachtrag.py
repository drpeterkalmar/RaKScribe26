"""Gate ordifrei-0508-kaiscribe-699 (Kanban #699): SpeechMagic-Diktate ohne erkannte Diktatnummer bekommen trotzdem Senf.
Live 04.12.2026 (3.33.16): 23× rg „Diktatnummer unklar – nichts eingefügt“, jedes Mal 0–1 s nach „Diktat geschlossen“ des
vorigen Diktats (Wechsel direkt ins nächste), Fenster danach 11–63 s offen. Die Startwache lief im Takt-Thread und stand,
solange der Takt beim offenen Diktat arbeitete → der kurze Startprozess (-d/-n) war schon wieder weg.
Geprüft mit Attrappen:
  1. Wechsel bei offenem Diktat: Startprozess von der eigenen Startwache erfasst → nächstes Diktat sofort erkannt, Senf drin.
  2. Befehlszeile des ganz jungen Startprozesses zuerst nicht lesbar → nachgelesen → „Nummer nachträglich bestimmt“, Senf drin.
  3. Startprozess erst NACH dem Fenster erfasst (aber vorher entstanden) → nachträglich bestimmt, richtige Nummer.
  4. Kein Startprozess → nach NACHTRAG_S genau EINE Zeile „Diktatnummer unklar – nichts eingefügt“, nie etwas eingefügt.
  5. Nie ins falsche Diktat: Startprozess NACH dem Fenster (Zwischenfenster), anderes Kürzel, schon vergebener Prozess,
     residenter Prozess mit der Nummer seines ersten Diktats, beim Start schon offenes Fenster → keine Nummer.
  6. Fenster zu vor Ablauf der Nachfrist → wie bisher „unklar“ + „ohne Diktatnummer wieder zu nach n s“.
  7. Thread: Startwache läuft weiter, während der Takt blockiert.
Synthetische Texte, keine Patientendaten.  Aufruf: python3 tests/offline/test_sm_nummer_nachtrag.py"""
import os, pathlib, re, sys, tempfile, threading, time, types

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import sm_einfuegen as M  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else detail)
    fails += (not ok)


def cmd(n, kz="rg", d="20261204"):
    return rf'"C:\casmed\SpeechExec4\CASSpeechMagic.exe" -p 451898 -d {d} -n {n} -u {kz} -h wnd_x -a i'


NR1, NR2, NR3 = "20261204014", "20261204015", "20261204016"
T1 = "CASOnline Diktat - Testpatient eins *** User: rg"
T2 = "CASOnline Diktat - Testpatient zwei *** User: rg"
T3 = "CASOnline Diktat - Testpatient drei *** User: rg"
tmp = tempfile.mkdtemp()


def senf(nr, wort):
    return {"v": 1, "nr": nr, "status": "fertig", "zeit": "2026-12-04T08:00:00", "befund": "auffaellig",
            "zeilen": [f"RH {int(nr[-3:])} · Knie re · TESTBEFUND {wort}"], "weitere_laufen": False}


SENF = {NR1: senf(NR1, "eins"), NR2: senf(NR2, "zwei"), NR3: senf(NR3, "drei")}


class Uhr:
    def __init__(self):
        self.t = 1_000_000.0

    def __call__(self):
        return self.t


class Api:
    """Residenter CASSpeechMagic (pid 7) mit EINEM Diktatfenster (hwnd 100); kurze Startprozesse kommen und gehen."""

    def __init__(self, uhr):
        self.uhr, self.procs, self.wins, self.texte = uhr, [], [], {}
        self.unlesbar = set()          # pids, deren Befehlszeile (noch) leer zurückkommt
        self.einfuege = []
        self.abbruch, self.schritt = False, ""

    def sm_pids(self):
        return [p[0] for p in self.procs]

    def prozess_info(self, pid):
        p = next((p for p in self.procs if p[0] == pid), None)
        if p is None:
            return None
        return (p[1], "" if pid in self.unlesbar else p[2])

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
        self.einfuege.append((edit, text))
        self.texte[edit] = self.texte.get(edit, "") + text.replace("\r\n", "\n")
        return True, ""

    def einfuegen_vor(self, edit, text, zeile):
        return self.einfuegen(edit, text)

    def marken_entfernen(self, edit, marken):
        return True, 0, ""


def neu():
    uhr = Uhr()
    api = Api(uhr)
    cfg = types.SimpleNamespace(sm_senf=["kp", "rg"], sm_ibl=[], senf_ordner="S", ibl_ablage=os.path.join(tmp, "x"),
                                sm_schalter_ordner=os.path.join(tmp, "Bruecke"))
    logs = []
    lese = lambda o, nr: ("da", SENF[nr]) if nr in SENF else ("fehlt", None)  # noqa: E731
    ex = lambda p: p.endswith(M.SM_FREIGABE_DATEI)  # noqa: E731
    w = M.Waechter(api, cfg, M.Merker(tempfile.mkdtemp(), None, jetzt=uhr), log=logs.append, jetzt=uhr,
                   lese_senf=lese, existiert=ex, frist_s=0)
    api.procs.append((7, uhr.t - 3600, cmd(5)))       # residenter CASSpeechMagic seit früh (Nummer seines 1. Diktats)
    w.takt()                                          # erster Takt: nichts offen
    return w, api, uhr, logs


def takte(w, uhr, n, s=0.5):
    for _ in range(n):
        uhr.t += s
        w.takt()


def starter(w, api, uhr, pid, n, kz="rg", erfassen=True, vorher=0.05):
    """Kurzer Startprozess: entsteht, wird (optional) von der Startwache erfasst, endet wieder."""
    api.procs.append((pid, uhr.t - vorher, cmd(n, kz)))
    if erfassen:
        w.starts_erfassen()
    api.procs = [p for p in api.procs if p[0] != pid]


def zeige(api, titel, text="Diktat vom Arzt.", hwnd=100, pid=7):
    api.wins = [x for x in api.wins if x[0] != hwnd] + [(hwnd, pid, titel)]
    api.texte[f"E{hwnd}"] = text


def drin(api, wort):
    return any(f"TESTBEFUND {wort}" in t for _, t in api.einfuege)


# 1. Wechsel bei offenem Diktat – Startwache (eigener Thread) erfasst den Startprozess zwischen zwei Takten
w, api, uhr, logs = neu()
starter(w, api, uhr, 21, 14)
zeige(api, T1)
takte(w, uhr, 8)
check("Diktat 1 aus der Ruhe erkannt, Senf eins drin", drin(api, "eins") and any(NR1 in l and "erkannt" in l for l in logs),
      logs)
uhr.t += 0.2
starter(w, api, uhr, 22, 15)                       # Arzt öffnet das nächste, während Diktat 1 noch offen ist
zeige(api, T2)                                     # SpeechMagic schaltet dasselbe Fenster um (Titelwechsel)
takte(w, uhr, 8)
check("1. Wechsel bei offenem Diktat: nächstes Diktat sofort erkannt (ohne Nachtrag), Senf zwei drin, nie eins doppelt",
      drin(api, "zwei") and sum(drin_ for drin_ in [("TESTBEFUND eins" in t) for _, t in api.einfuege]) == 1
      and any(NR2 in l and "erkannt" in l and "nachträglich" not in l for l in logs)
      and not any("unklar" in l for l in logs), logs)

# 2. Befehlszeile des jungen Startprozesses zuerst leer (Prozess entsteht gerade) → nachgelesen
w, api, uhr, logs = neu()
api.procs.append((31, uhr.t - 0.05, cmd(15)))
api.unlesbar.add(31)
w.starts_erfassen()                                # erfasst, aber ohne -d/-n
zeige(api, T2)
takte(w, uhr, 1)
check("2. Startprozess erfasst, Befehlszeile noch nicht lesbar → noch keine Nummer, noch KEIN „unklar“",
      w.sitzungen.get(100) is None and 100 in w.unklar and not any("unklar" in l for l in logs), logs)
api.unlesbar.discard(31)
w.starts_erfassen()                                # Startwache liest nach (Prozess lebt noch)
api.procs = [p for p in api.procs if p[0] != 31]
takte(w, uhr, 8)
check("… nachgelesen → „Nummer nachträglich bestimmt“ mit der richtigen Nummer, Senf zwei drin, kein „unklar“",
      drin(api, "zwei") and any(NR2 in l and "Nummer nachträglich bestimmt" in l for l in logs)
      and not any("unklar" in l for l in logs) and w.nachtrag_n == 1, logs)
check("… Merker unter der richtigen Nummer", "senf" in w.merker.lesen(NR2)["eingefuegt"]
      and not w.merker.lesen(NR1)["eingefuegt"])

# 2b. Befehlszeile bleibt leer, Prozess älter als START_NACHLESEN_S → nicht ewig nachlesen
w, api, uhr, logs = neu()
api.procs.append((32, uhr.t - M.START_NACHLESEN_S - 1, cmd(15)))
api.unlesbar.add(32)
w.starts_erfassen()
api.unlesbar.discard(32)
n0 = w.starts[32]
w.starts_erfassen()
check("2b. alter Prozess ohne lesbare Befehlszeile wird nicht erneut geöffnet", w.starts[32] == n0 and n0[1] is None, n0)

# 3. Startprozess entstand vor dem Fenster, wurde aber erst danach erfasst (Takt sah das Fenster zuerst)
w, api, uhr, logs = neu()
zeige(api, T3)
takte(w, uhr, 1)
api.procs.append((41, uhr.t - 0.6, cmd(16)))       # entstanden ~0,1 s vor dem Fenster
w.starts_erfassen()
api.procs = [p for p in api.procs if p[0] != 41]
takte(w, uhr, 8)
check("3. Startprozess erst nach dem Fenster erfasst → nachträglich bestimmt, Senf drei drin",
      drin(api, "drei") and any(NR3 in l and "Nummer nachträglich bestimmt" in l for l in logs), logs)

# 4. Kein Startprozess (verpasst) → nach der Nachfrist genau eine „unklar“-Zeile, nichts eingefügt
w, api, uhr, logs = neu()
zeige(api, T2)
takte(w, uhr, int(M.NACHTRAG_S / 0.5) - 2)
check("4. ohne Startprozess: innerhalb der Nachfrist noch keine „unklar“-Zeile", not any("unklar" in l for l in logs), logs)
takte(w, uhr, 40)
check("… danach genau EINE „Diktatnummer unklar – nichts eingefügt“, nichts eingefügt",
      sum("Diktatnummer unklar – nichts eingefügt" in l for l in logs) == 1 and api.einfuege == [], logs)
check("… Diagnose in derselben Zeile: kein Startprozess erfasst (ohne Patientendaten)",
      any("Diktatnummer unklar – nichts eingefügt (kein Startprozess (rg) in den 2 min davor erfasst)" in l for l in logs), logs)
api.wins = []
takte(w, uhr, 1)
check("… beim Schließen die Dauer (lang = echtes Diktat ohne Nummer), keine zweite „unklar“-Zeile",
      any("ohne Diktatnummer wieder zu nach 2" in l for l in logs)
      and sum("Diktatnummer unklar" in l for l in logs) == 1, logs)

# 5a. Zwischenfenster: der Startprozess des NÄCHSTEN Diktats entsteht erst nach dem Fenster → nicht diesem Fenster
w, api, uhr, logs = neu()
zeige(api, T1)
takte(w, uhr, 2)                                   # Zwischenfenster (ohne Startprozess) seit 1 s offen
starter(w, api, uhr, 51, 15, vorher=0.0)           # jetzt erst der Startprozess für Diktat 2
takte(w, uhr, 1)
check("5a. Startprozess NACH dem Fenster → nie diesem Fenster (Zwischenfenster bleibt ohne Nummer)",
      w.sitzungen.get(100) is None and not any("nachträglich" in l for l in logs), logs)
zeige(api, T2)                                     # SpeechMagic zeigt das echte Diktat 2
takte(w, uhr, 8)
check("… das echte Diktat 2 bekommt ihn, Senf zwei drin, Zwischenfenster als „unklar“ (kurz) im Log",
      drin(api, "zwei") and not drin(api, "eins") and any(NR2 in l and "erkannt" in l for l in logs)
      and any("ohne Diktatnummer wieder zu nach 2 s" in l for l in logs), logs)

# 5b. Startprozess eines anderen Kürzels → nie
w, api, uhr, logs = neu()
starter(w, api, uhr, 61, 15, kz="kp")
zeige(api, T2)
takte(w, uhr, 30)
check("5b. Startprozess eines anderen Kürzels (kp) → rg-Fenster bleibt ohne Nummer, nichts eingefügt",
      api.einfuege == [] and sum("Diktatnummer unklar" in l for l in logs) == 1, logs)

# 5c. Startprozess schon einem Fenster gegeben → nie ein zweites Mal (auch nicht nachträglich)
w, api, uhr, logs = neu()
starter(w, api, uhr, 71, 14)
zeige(api, T1)
takte(w, uhr, 8)
zeige(api, T2)                                     # Wechsel, Startprozess verpasst
takte(w, uhr, 30)
check("5c. vergebener Startprozess (Diktat 1) nie für Diktat 2 → unklar, Senf eins nur einmal, zwei nie",
      not drin(api, "zwei") and sum(("TESTBEFUND eins" in t) for _, t in api.einfuege) == 1
      and sum("Diktatnummer unklar" in l for l in logs) == 1, logs)
check("… Diagnose: letzter Startprozess (rg) schon vergeben",
      any("Diktatnummer unklar" in l and "letzter Startprozess (rg)" in l and "schon vergeben" in l for l in logs), logs)

# 5d. residenter Prozess frisch für Diktat 1 gestartet, Fenster beim Start des Wächters schon offen → seine
#     Befehlszeile (Diktat 1) nie für das nächste Diktat innerhalb von START_FENSTER_S
uhr = Uhr()
api = Api(uhr)
api.procs.append((8, uhr.t - 10, cmd(14)))         # frisch gestartet für Diktat 1, Fenster offen
zeige(api, T1, pid=8)
logs = []
w = M.Waechter(api, types.SimpleNamespace(sm_senf=["rg"], sm_ibl=[], senf_ordner="S", ibl_ablage="x",
                                          sm_schalter_ordner=os.path.join(tmp, "B")),
               M.Merker(tempfile.mkdtemp(), None, jetzt=uhr), log=logs.append, jetzt=uhr,
               lese_senf=lambda o, nr: ("da", SENF[nr]) if nr in SENF else ("fehlt", None),
               existiert=lambda p: p.endswith(M.SM_FREIGABE_DATEI), frist_s=0)
w.takt()                                           # erster Takt: Fenster war schon offen → nie anfassen
zeige(api, T2, pid=8)                              # Wechsel zu Diktat 2 (Startprozess verpasst)
takte(w, uhr, 30)
check("5d. beim Start schon offenes Fenster: Befehlszeile des residenten Prozesses (Diktat 1) nie für Diktat 2",
      api.einfuege == [] and not any(NR1 in l and "erkannt" in l for l in logs)
      and sum("Diktatnummer unklar" in l for l in logs) == 1, logs)

# 5e. dasselbe, aber der Startprozess von Diktat 2 wird erfasst → Titelwechsel des beim Start offenen Fensters zählt
#     jetzt als neues Diktat (bisher blieb ein ignoriertes Fenster für immer ignoriert)
starter(w, api, uhr, 81, 16)
zeige(api, T3, pid=8)
takte(w, uhr, 8)
check("5e. Titelwechsel eines Fensters ohne Sitzung → neues Diktat, mit erfasstem Startprozess erkannt, Senf drei drin",
      drin(api, "drei") and any(NR3 in l and "erkannt" in l for l in logs) and not drin(api, "eins"), logs)

# 5f. Fenster ohne Nummer wechselt während der Nachfrist zu einem anderen Diktat: der Startprozess des neuen Diktats
#     gehört dem NEUEN Titel, nie dem alten
w, api, uhr, logs = neu()
zeige(api, T1)
takte(w, uhr, 2)
starter(w, api, uhr, 91, 15)
zeige(api, T2)
takte(w, uhr, 8)
check("5f. Titelwechsel während der Nachfrist → Diktat 2 erkannt (Senf zwei), altes Fenster als „unklar“ beendet",
      drin(api, "zwei") and not drin(api, "eins") and any(NR2 in l and "erkannt" in l and "nachträglich" not in l
                                                           for l in logs)
      and any("ohne Diktatnummer wieder zu" in l for l in logs), logs)

# 5g. Diagnose „Takt stand“: der Takt, in dem das Fenster erscheint, dauert lange (SendMessageTimeout an SpeechMagic)
class Langsam(Api):
    langsam = False

    def fenster(self):
        if self.langsam:
            self.langsam = False
            time.sleep(0.35)
        return super().fenster()


w, api, uhr, logs = neu()
w.api = api2 = Langsam(uhr)
api2.procs = api.procs
zeige(api2, T2)
api2.langsam = True
takte(w, uhr, 30)
check("5g. Diagnose nennt den langen Takt beim Erscheinen des Fensters",
      any("Diktatnummer unklar" in l and re.search(r"Takt bis 0\.[3-9] s", l) for l in logs), logs)

# 6. Fenster zu vor Ablauf der Nachfrist (Zwischenfenster ~1 s) → wie bisher
w, api, uhr, logs = neu()
zeige(api, T1)
takte(w, uhr, 2)
api.wins = []
takte(w, uhr, 1)
check("6. Zwischenfenster (zu nach ~1 s) → eine „unklar“-Zeile + „ohne Diktatnummer wieder zu nach 1 s“",
      sum("Diktatnummer unklar – nichts eingefügt" in l for l in logs) == 1
      and any("ohne Diktatnummer wieder zu nach 1 s" in l for l in logs), logs)


# 7. Thread: eigene Startwache, auch wenn der Takt steht
class Zaehler:
    def __init__(self):
        self.takte, self.erfasst, self.im_takt = 0, 0, 0
        self.merker = types.SimpleNamespace(aufraeumen=lambda: 0)
        self.in_takt = False

    def takt(self):
        self.takte += 1
        self.in_takt = True
        time.sleep(0.6)                            # Takt steht (z. B. SendMessageTimeout an SpeechMagic)
        self.in_takt = False

    def schnell(self):
        return True

    def starts_erfassen(self):
        self.erfasst += 1
        if self.in_takt:
            self.im_takt += 1


z = Zaehler()
th = M.Thread(z, log=lambda *a: None).start()
time.sleep(1.5)
th.stop()
time.sleep(0.1)
check("7. Startwache läuft als eigener Thread weiter, während der Takt steht", z.takte >= 1 and z.im_takt >= 5,
      (z.takte, z.erfasst, z.im_takt))
check("… Thread-Namen sm-einfuegen + sm-startwache", th.t.name == "sm-einfuegen" and th.wache.name == "sm-startwache")

# 8. Gleichzeitig: Startwache-Thread und Takt greifen nie gleichzeitig auf die Startliste zu (kein Absturz)
w, api, uhr, logs = neu()
stop = threading.Event()
fehler = []


def wache():
    i = 1000
    while not stop.is_set():
        try:
            api.procs.append((i, uhr.t - 0.01, cmd(15)))
            w.starts_erfassen()
            api.procs = [p for p in api.procs if p[0] != i]
            i += 1
        except Exception as e:      # noqa: BLE001
            fehler.append(repr(e))


tw = threading.Thread(target=wache, daemon=True)
tw.start()
for _ in range(300):
    uhr.t += 1.0
    w.takt()
stop.set()
tw.join(2)
check("8. Startwache-Thread + Takt parallel (Aufräumen alter PIDs) ohne Fehler", not fehler
      and not any("Fehler" in l for l in logs), (fehler[:3], [l for l in logs if "Fehler" in l][:3]))

print(f"\n{'ALLE GRÜN' if not fails else f'{fails} ROT'}")
sys.exit(1 if fails else 0)
