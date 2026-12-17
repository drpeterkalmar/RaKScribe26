"""Gate sm-diktatnummer-unklar-n2 (Kanban #699): Fenster ohne Diktatnummer = Fortsetzung DESSELBEN Diktats.
Live 09.12.2026 kp 16×, 10.12. kp 17× „Diktatnummer unklar – nichts eingefügt“ (3.35.x), 0× „nachträglich“: das Fenster
kommt 0–1 s nach unserem „Diktat geschlossen“, im selben CASSpeechMagic-Prozess, ohne Startprozess; die .srd des vorigen
Diktats entsteht in M:\\Diktate erst, wenn das letzte Fenster der Kette zugeht (13 Ketten mit 1–4 Fenstern geprüft).
Geprüft mit Attrappen:
  1. Neues Fenster (gleicher Titel, gleicher Prozess, ganzer Text) → „Fortsetzung desselben Diktats“, keine „unklar“-Zeile,
     nichts doppelt, die rote Warnung kommt NICHT beim Wechsel, sondern erst beim echten Schließen.
  2. Selbes Fenster, Titel gewechselt, Senf-Rahmen im Text → Fortsetzung.
  3. Senf beim Wechsel noch nicht fertig → kommt im neuen Fenster unter der richtigen Nummer, genau einmal.
  4. Kette mit kurzem Zwischenfenster (1 s) und drei Fenstern → „nichts zu tun“ statt „unklar“, jede Fortsetzung erkannt.
  5. Fenster erscheint kurz VOR dem Schließen des alten (Überlappung) → Fortsetzung.
  6. Nie raten: Text anders, Text wechselt vor dem zweiten Beleg (anderes Diktat lädt), Startprozess dazwischen, anderer
     Prozess, zu spät (> FOLGE_S), Text vorher zu kurz, Titel anders ohne KaiScribe-Zeile, anderes Kürzel → „unklar“ mit
     Diagnose „gleicher Prozess wie <Nr> (Grund)“ bzw. ohne, nie etwas eingefügt.
  7. Freigabe weg, während eine Warnung wartet → Warnung kommt trotzdem.
Synthetische Texte, keine Patientendaten.  Aufruf: python3 tests/offline/test_sm_fortsetzung.py"""
import os, pathlib, sys, tempfile, types

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import sm_einfuegen as M  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else detail)
    fails += (not ok)


def cmd(n, kz="kp", d="20261210"):
    return rf'"C:\casmed\SpeechExec4\CASSpeechMagic.exe" -p 451898 -d {d} -n {n} -u {kz} -h wnd_x -a i'


NR1, NR2 = "20261210014", "20261210015"
T1 = "CASOnline Diktat - Testpatient eins *** User: kp"
T1B = "CASOnline Diktat - Testpatient eins (Korrektur) *** User: kp"
T2 = "CASOnline Diktat - Testpatient zwei *** User: kp"
TEXT1 = "Röntgen Knie rechts in zwei Ebenen. Gelenkspalt medial verschmälert, kein Erguss, keine Fraktur."
TEXT2 = "Röntgen Hüfte links. Gelenkspalt regelrecht, keine Arthrose, kein Hinweis auf eine Fraktur hier."
tmp = tempfile.mkdtemp()


def senf(nr, wort):
    return {"v": 1, "nr": nr, "status": "fertig", "zeit": "2026-12-10T08:00:00", "befund": "auffaellig",
            "zeilen": [f"RH {int(nr[-3:])} · Knie re · TESTBEFUND {wort} Gonarthrose medial betont"],
            "weitere_laufen": False}


class Uhr:
    def __init__(self):
        self.t = 1_000_000.0

    def __call__(self):
        return self.t


class Api:
    """Residenter CASSpeechMagic (pid 7); Diktatfenster kommen und gehen, kurze Startprozesse nur beim Öffnen aus CAS."""

    def __init__(self, uhr):
        self.uhr, self.procs, self.wins, self.texte = uhr, [], [], {}
        self.einfuege = []
        self.abbruch, self.schritt = False, ""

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
        self.einfuege.append((edit, text))
        self.texte[edit] = self.texte.get(edit, "") + text.replace("\r\n", "\n")
        return True, ""

    def einfuegen_vor(self, edit, text, zeile):
        return self.einfuegen(edit, text)

    def marken_entfernen(self, edit, marken):
        return True, 0, ""


def neu(senf_da=True):
    uhr = Uhr()
    api = Api(uhr)
    cfg = types.SimpleNamespace(sm_senf=["kp", "rg"], sm_ibl=[], senf_ordner="S", ibl_ablage=os.path.join(tmp, "x"),
                                sm_schalter_ordner=os.path.join(tmp, "Bruecke"))
    logs, warn = [], []
    box = {"senf": {NR1: senf(NR1, "eins"), NR2: senf(NR2, "zwei")} if senf_da else {}, "frei": True}
    lese = lambda o, nr: ("da", box["senf"][nr]) if nr in box["senf"] else ("fehlt", None)  # noqa: E731
    ex = lambda p: box["frei"] and p.endswith(M.SM_FREIGABE_DATEI)  # noqa: E731
    w = M.Waechter(api, cfg, M.Merker(tempfile.mkdtemp(), None, jetzt=uhr), log=logs.append, jetzt=uhr,
                   warnen=lambda nr, text: warn.append(nr), lese_senf=lese, existiert=ex, frist_s=0)
    api.procs.append((7, uhr.t - 3600, cmd(5)))       # residenter CASSpeechMagic seit früh (Nummer seines 1. Diktats)
    w.takt()
    return w, api, uhr, logs, warn, box


def takte(w, uhr, n, s=0.5):
    for _ in range(n):
        uhr.t += s
        w.takt()


def starter(w, api, uhr, pid, n, kz="kp"):
    api.procs.append((pid, uhr.t - 0.05, cmd(n, kz)))
    w.starts_erfassen()
    api.procs = [p for p in api.procs if p[0] != pid]


def zeige(api, titel, text, hwnd=100, pid=7):
    api.wins = [x for x in api.wins if x[0] != hwnd] + [(hwnd, pid, titel)]
    api.texte[f"E{hwnd}"] = text


def zu(api, hwnd):
    api.wins = [x for x in api.wins if x[0] != hwnd]


def wechsel(api, alt, neu_h, titel=T1, text=None, pid=7):
    """SpeechMagic zeigt dasselbe Diktat in einem neuen Fenster (altes zu, neues auf, Text gleich)."""
    t = api.texte[f"E{alt}"] if text is None else text
    zu(api, alt)
    zeige(api, titel, t, hwnd=neu_h, pid=pid)


def n_senf(api, wort):
    return sum(f"TESTBEFUND {wort}" in t for _, t in api.einfuege)


def diktat1(w, api, uhr, text=TEXT1):
    """Diktat 1 aus CAS geöffnet (Startprozess erfasst), Senf eingefügt und kontrolliert."""
    takte(w, uhr, 4)
    starter(w, api, uhr, 21, 14)
    zeige(api, T1, text)
    takte(w, uhr, 16)


def zahl(logs, s):
    return sum(s in l for l in logs)


# 1. Live-Fall: neues Fenster, gleicher Titel/Prozess/Text → Fortsetzung, Warnung erst beim echten Schließen
w, api, uhr, logs, warn, box = neu()
diktat1(w, api, uhr)
check("1. Ausgangslage: Diktat 1 erkannt, Senf eins eingefügt (Rahmen steht drin)",
      n_senf(api, "eins") == 1 and M.hat_senf(api.texte["E100"]), logs)
wechsel(api, 100, 101)
takte(w, uhr, 4)
check("1. neues Fenster ohne Startprozess → „Fortsetzung desselben Diktats“ mit Nummer 1, keine „unklar“-Zeile",
      any(NR1 in l and "Fortsetzung desselben Diktats (neues Fenster, Titel gleich" in l for l in logs)
      and zahl(logs, "Diktatnummer unklar") == 0 and w.fortsetzung_n == 1, logs)
check("… Warnung „Rahmen steht noch drin“ beim Wechsel NICHT gezeigt, im Log „entfällt“, Merker senf_offen wieder false",
      warn == [] and any("entfällt" in l for l in logs) and w.merker.lesen(NR1)["senf_offen"] is False, (warn, logs))
takte(w, uhr, 30)
check("… im neuen Fenster nichts doppelt eingefügt", n_senf(api, "eins") == 1 and len(api.einfuege) == 1, api.einfuege)
zu(api, 101)
takte(w, uhr, 2)
check("… echtes Schließen mit Rahmen: Warnung wartet noch (FOLGE_S)", warn == [], warn)
takte(w, uhr, 6)
check("… danach genau EINE Warnung mit Nummer 1, Merker senf_offen true", warn == [NR1]
      and w.merker.lesen(NR1)["senf_offen"] is True, (warn, logs[-4:]))

# 2. Selbes Fenster, Titel gewechselt, Senf-Rahmen im Text → Fortsetzung („selbes Fenster, Titel anders“)
w, api, uhr, logs, warn, box = neu()
diktat1(w, api, uhr)
zeige(api, T1B, api.texte["E100"], hwnd=100)
takte(w, uhr, 4)
check("2. Titelwechsel im selben Fenster, Rahmen im Text → Fortsetzung (selbes Fenster, Titel anders)",
      any(NR1 in l and "Fortsetzung desselben Diktats (selbes Fenster, Titel anders" in l for l in logs)
      and zahl(logs, "Diktatnummer unklar") == 0 and warn == [], logs)

# 2b. Titel anders, aber nur noch übernommene Senf-Zeile (Rahmen weg) → eingefügte Zeile reicht als Beleg
w, api, uhr, logs, warn, box = neu()
diktat1(w, api, uhr)
ohne_rahmen = "\n".join(z for z in api.texte["E100"].split("\n") if not M.ist_rahmen(z))
api.texte["E100"] = ohne_rahmen                     # Peter hat übernommen (Rahmen gelöscht)
takte(w, uhr, 3)
zeige(api, T1B, ohne_rahmen, hwnd=100)
takte(w, uhr, 4)
check("2b. Titel anders, Rahmen übernommen, eingefügte Senf-Zeile steht → Fortsetzung, kein Warnfenster",
      any(NR1 in l and "Fortsetzung desselben Diktats" in l for l in logs) and warn == [], logs)

# 3. Senf beim Wechsel noch nicht fertig → kommt im neuen Fenster, unter Nummer 1, genau einmal
w, api, uhr, logs, warn, box = neu(senf_da=False)
diktat1(w, api, uhr)
check("3. Ausgangslage: Senf noch nicht fertig, nichts eingefügt", api.einfuege == [], api.einfuege)
wechsel(api, 100, 101)
takte(w, uhr, 4)
check("3. Wechsel ohne Senf, Text gleich (gleicher Titel) → Fortsetzung",
      any(NR1 in l and "Fortsetzung desselben Diktats" in l for l in logs), logs)
box["senf"][NR1] = senf(NR1, "eins")
takte(w, uhr, 40)
check("… Senf kommt danach ins NEUE Fenster (E101), genau einmal, Merker unter Nummer 1",
      n_senf(api, "eins") == 1 and api.einfuege[0][0] == "E101" and "senf" in w.merker.lesen(NR1)["eingefuegt"]
      and zahl(logs, "Diktatnummer unklar") == 0, (api.einfuege, logs[-5:]))

# 4. Kette: kurzes Zwischenfenster (1 s, gleicher Text) + zwei lange Fenster → „nichts zu tun“, keine „unklar“-Zeile
w, api, uhr, logs, warn, box = neu()
diktat1(w, api, uhr)
wechsel(api, 100, 101)
takte(w, uhr, 1)
wechsel(api, 101, 102)                              # 101 war nur ~0,5 s offen
takte(w, uhr, 6)
check("4. Zwischenfenster zu vor dem 2. Beleg → „Fortsetzung von <Nr> … nichts zu tun“; nächstes Fenster als Fortsetzung",
      any(f"Fortsetzung von {NR1}" in l and "nichts zu tun" in l for l in logs)
      and any(NR1 in l and "Fortsetzung desselben Diktats" in l for l in logs)
      and zahl(logs, "Diktatnummer unklar") == 0, logs)
wechsel(api, 102, 103)
takte(w, uhr, 6)
wechsel(api, 103, 104)
takte(w, uhr, 6)
check("… Kette mit 4 Fenstern: jede Fortsetzung erkannt, Senf nur einmal, keine Warnung zwischendurch",
      w.fortsetzung_n == 3 and n_senf(api, "eins") == 1 and warn == [] and zahl(logs, "Diktatnummer unklar") == 0,
      (w.fortsetzung_n, logs))
zu(api, 104)
takte(w, uhr, 8)
starter(w, api, uhr, 22, 15)                        # danach das nächste Diktat ganz normal aus CAS
zeige(api, T2, TEXT2, hwnd=105)
takte(w, uhr, 16)
check("… am Ende genau eine Warnung (Nr 1); nächstes Diktat normal erkannt, Senf zwei drin",
      warn == [NR1] and n_senf(api, "zwei") == 1 and any(NR2 in l and "erkannt – Senf an" in l for l in logs), (warn, logs))

# 5. Überlappung: neues Fenster erscheint 0,5 s BEVOR das alte zugeht
w, api, uhr, logs, warn, box = neu()
diktat1(w, api, uhr)
zeige(api, T1, api.texte["E100"], hwnd=101)
takte(w, uhr, 1)
zu(api, 100)
takte(w, uhr, 4)
check("5. neues Fenster kurz vor dem Schließen des alten → Fortsetzung",
      any(NR1 in l and "Fortsetzung desselben Diktats" in l for l in logs) and zahl(logs, "Diktatnummer unklar") == 0,
      logs)

# 6. Nie raten
w, api, uhr, logs, warn, box = neu()
diktat1(w, api, uhr)
wechsel(api, 100, 101, titel=T1, text=TEXT2)
takte(w, uhr, 30)
check("6a. Text anders (anderes Dokument) → „unklar“ mit „gleicher Prozess wie <Nr> (Text anders: <Zahlen>)“, nichts eingefügt",
      any("Diktatnummer unklar" in l and f"gleicher Prozess wie {NR1} (Text anders: " in l for l in logs)
      and len(api.einfuege) == 1 and w.fortsetzung_n == 0, logs)
check("… Warnung (Rahmen stand beim Schließen von Nr 1) kommt trotzdem, genau einmal", warn == [NR1], warn)

w, api, uhr, logs, warn, box = neu(senf_da=False)
diktat1(w, api, uhr)
wechsel(api, 100, 101)
takte(w, uhr, 1)                                    # 1. Lesung: alter Text (Fenster wiederverwendet) …
api.texte["E101"] = TEXT2                           # … dann lädt ein anderes Diktat
box["senf"][NR1] = senf(NR1, "eins")
takte(w, uhr, 30)
check("6b. Text wechselt vor dem 2. Beleg → keine Fortsetzung, Senf 1 nie ins andere Diktat",
      w.fortsetzung_n == 0 and api.einfuege == [] and zahl(logs, "Diktatnummer unklar") == 1, (api.einfuege, logs))

w, api, uhr, logs, warn, box = neu()
diktat1(w, api, uhr)
wechsel(api, 100, 101)
api.procs.append((23, uhr.t - 0.3, ""))             # irgendein Startprozess (Befehlszeile nicht lesbar)
w.starts_erfassen()
api.procs = [p for p in api.procs if p[0] != 23]
takte(w, uhr, 30)
check("6c. Startprozess dazwischen (CAS öffnet etwas) → nie Fortsetzung, „unklar“ mit Grund",
      w.fortsetzung_n == 0 and any("gleicher Prozess wie" in l and "Startprozess dazwischen" in l for l in logs)
      and len(api.einfuege) == 1, logs)

w, api, uhr, logs, warn, box = neu()
diktat1(w, api, uhr)
wechsel(api, 100, 101, pid=9)
takte(w, uhr, 30)
check("6d. anderer Prozess → nie Fortsetzung, „unklar“ ohne Bezug", w.fortsetzung_n == 0
      and zahl(logs, "Diktatnummer unklar") == 1 and not any("gleicher Prozess wie" in l for l in logs), logs)

w, api, uhr, logs, warn, box = neu()
diktat1(w, api, uhr)
t1 = api.texte["E100"]
zu(api, 100)
takte(w, uhr, 6)                                    # 3 s nichts offen
zeige(api, T1, t1, hwnd=101)
takte(w, uhr, 30)
check("6e. neues Fenster erst nach > FOLGE_S → nie Fortsetzung (Warnung kam schon)", w.fortsetzung_n == 0
      and zahl(logs, "Diktatnummer unklar") == 1 and warn == [NR1], (warn, logs))

w, api, uhr, logs, warn, box = neu(senf_da=False)
diktat1(w, api, uhr, text="Knie re.")
wechsel(api, 100, 101)
takte(w, uhr, 30)
check("6f. Text vorher zu kurz (kein Beleg möglich) → „unklar“ (Text vorher zu kurz)", w.fortsetzung_n == 0
      and any("gleicher Prozess wie" in l and "Text vorher zu kurz" in l for l in logs), logs)

w, api, uhr, logs, warn, box = neu(senf_da=False)
diktat1(w, api, uhr)
wechsel(api, 100, 101, titel=T2)
takte(w, uhr, 30)
check("6g. Titel anders und keine KaiScribe-Zeile im Text → nie Fortsetzung (anderer Patient denkbar)",
      w.fortsetzung_n == 0 and any("Titel anders, keine KaiScribe-Zeile" in l for l in logs), logs)

w, api, uhr, logs, warn, box = neu()
diktat1(w, api, uhr)
wechsel(api, 100, 101, titel="CASOnline Diktat - Testpatient eins *** User: rg")
takte(w, uhr, 30)
check("6h. anderes Kürzel → nie Fortsetzung", w.fortsetzung_n == 0 and zahl(logs, "Diktatnummer unklar") == 1, logs)

# 7. Freigabe weg, während die Warnung wartet → Warnung kommt trotzdem
w, api, uhr, logs, warn, box = neu()
diktat1(w, api, uhr)
zu(api, 100)
takte(w, uhr, 1)
box["frei"] = False
w._schalter = (True, -1e9)                         # Schalter sofort neu prüfen
takte(w, uhr, 1)
check("7. Freigabe weg mit wartender Warnung → Warnung gezeigt", warn == [NR1], (warn, logs))

print(f"\n{'ALLE GRÜN' if not fails else f'{fails} ROT'}")
sys.exit(1 if fails else 0)
