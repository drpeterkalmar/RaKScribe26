"""Gate sm-diktatnummer-unklar-n3 (Kanban #699): Fortsetzungs-Beleg „Text anders“ greift live nie.
Live 14.12.2026 (3.35.15): kp 2×, rg 16× „Diktatnummer unklar“, 0× Fortsetzung; 14× „gleicher Prozess wie <Nr> (Text
anders)“, 4× zweites Fenster derselben Kette ohne Kandidat – alle 18 dasselbe Diktat (.srd der Vorgänger-Nummer erst danach).
Geprüft mit Attrappen (Aufbau wie test_sm_fortsetzung.py), synthetische Texte, keine Patientendaten:
  A. Bausteine: folge_eigen (Rahmen samt Inhalt, eingefügte Zeilen, Marken weg), folge_mass nur Zahlen.
  B. Fortsetzung trotz anderem Text: andere Umbrüche/Absätze, Senf-Rahmen weg (Einfügen nicht gespeichert), Ende von der
     Erkennung geändert, weiter diktiert (angehängt), Text erst abgeschnitten und dann ganz geladen, Textfeld beim ersten
     Takt noch das falsche RichEdit-Kind.
  C. Nie raten: fremder Text gleich lang, fremder Text mit gleichem Anfang, abgeschnitten bleibt (< FOLGE_ANTEIL), nur der
     Senf-Rahmen gleich → „unklar“ mit Zahlen-Diagnose, nichts eingefügt; im Log kein Wort aus dem Befundtext.
  D. Zweites Fenster einer Kette: „unklar“-Fenster (Text noch nicht da) bleibt ~60 s offen, danach neues Fenster mit dem Text
     → Fortsetzung der Vorgänger-Nummer; nicht bei Startprozess im „unklar“-Fenster, nicht bei anderem Prozess, nicht, wenn
     das nächste Fenster einen fremden Text zeigt. Warnung „Rahmen steht noch drin“ kommt trotzdem genau einmal.
Aufruf: python3 tests/offline/test_sm_fortsetzung_n3.py"""
import os, pathlib, sys, tempfile, types

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import sm_einfuegen as M  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else detail)
    fails += (not ok)


def cmd(n, kz="rg", d="20261214"):
    return rf'"C:\casmed\SpeechExec4\CASSpeechMagic.exe" -p 451898 -d {d} -n {n} -u {kz} -h wnd_x -a i'


NR1, NR2 = "20261214061", "20261214062"
T1 = "CASOnline Diktat - Testpatient eins *** User: rg"
T2 = "CASOnline Diktat - Testpatient zwei *** User: rg"
TEXT1 = ("Röntgen Knie rechts in zwei Ebenen.\nGelenkspalt medial verschmälert, kein Erguss, keine Fraktur.\n"
         "Retropatellar beginnende Ausziehungen.\nBeurteilung: mäßige Gonarthrose medial betont.")
TEXT2 = ("Sonographie Schulter links mit Bursa.\nSupraspinatussehne durchgehend dargestellt, kleiner Erguss, "
         "Kalkdepot.\nBizepssehne zentriert im Sulkus.\nBeurteilung: Tendinitis calcarea ohne Ruptur sichtbar.")
TEXT1_ANFANG = ("Röntgen Knie rechts in zwei Ebenen.\nWeichteile schlank ohne Verkalkung, Kniescheibe zentriert, "
                "Femurkondylen glatt.\nBeurteilung: unauffälliger Befund ohne Arthrosezeichen links.")
GEHEIM = ("Gelenkspalt", "Retropatellar", "Gonarthrose", "Supraspinatussehne", "Bizepssehne", "Femurkondylen", "Knie")
tmp = tempfile.mkdtemp()


def senf(nr, wort):
    return {"v": 1, "nr": nr, "status": "fertig", "zeit": "2026-12-14T08:00:00", "befund": "auffaellig",
            "zeilen": [f"RH {int(nr[-3:])} · Knie re · TESTBEFUND {wort} Gonarthrose medial betont"],
            "weitere_laufen": False}


class Uhr:
    def __init__(self):
        self.t = 1_000_000.0

    def __call__(self):
        return self.t


class Api:
    def __init__(self, uhr):
        self.uhr, self.procs, self.wins, self.texte = uhr, [], [], {}
        self.einfuege = []
        self.falsches_feld = {}          # hwnd → so oft zuerst ein falsches (kleines) Textfeld liefern

    def sm_pids(self):
        return [p[0] for p in self.procs]

    def prozess_info(self, pid):
        p = next((p for p in self.procs if p[0] == pid), None)
        return None if p is None else (p[1], p[2])

    def fenster(self):
        return list(self.wins)

    def textfeld(self, hwnd):
        if self.falsches_feld.get(hwnd):
            self.falsches_feld[hwnd] -= 1
            return f"K{hwnd}"
        return f"E{hwnd}"

    def text(self, edit):
        if edit.startswith("K"):
            return "Kommentar"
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
    api.procs.append((7, uhr.t - 3600, cmd(5)))       # residenter CASSpeechMagic seit früh
    w.takt()
    return w, api, uhr, logs, warn, box


def takte(w, uhr, n, s=0.5):
    for _ in range(n):
        uhr.t += s
        w.takt()


def starter(w, api, uhr, pid, n, kz="rg", lesbar=True):
    api.procs.append((pid, uhr.t - 0.05, cmd(n, kz) if lesbar else ""))
    w.starts_erfassen()
    api.procs = [p for p in api.procs if p[0] != pid]


def zeige(api, titel, text, hwnd=100, pid=7):
    api.wins = [x for x in api.wins if x[0] != hwnd] + [(hwnd, pid, titel)]
    api.texte[f"E{hwnd}"] = text


def zu(api, hwnd):
    api.wins = [x for x in api.wins if x[0] != hwnd]


def wechsel(api, alt, neu_h, titel=T1, text=None, pid=7):
    t = api.texte[f"E{alt}"] if text is None else text
    zu(api, alt)
    zeige(api, titel, t, hwnd=neu_h, pid=pid)


def n_senf(api, wort):
    return sum(f"TESTBEFUND {wort}" in t for _, t in api.einfuege)


def diktat1(w, api, uhr, text=TEXT1):
    takte(w, uhr, 4)
    starter(w, api, uhr, 21, 61)
    zeige(api, T1, text)
    takte(w, uhr, 16)


def zahl(logs, s):
    return sum(s in l for l in logs)


def fortsetzung(logs, nr=NR1, wie=""):
    return any(nr in l and "Fortsetzung desselben Diktats" in l and wie in l for l in logs)


def ohne_befundtext(logs):
    return not any(g in l for l in logs for g in GEHEIM if "TESTBEFUND" not in l)


def ohne_rahmen(text):
    """SpeechMagic hat das Einfügen nicht gespeichert: Rahmen samt Inhalt fehlen im neuen Fenster."""
    return M.folge_eigen(text).replace(" Retropatellar", "\nRetropatellar")


# ── A. Bausteine ──
rahmen = M.rahmen()
mit = TEXT1 + "\n" + rahmen[0] + "\nRH 61 · Knie re · TESTBEFUND eins Gonarthrose medial betont\n" + rahmen[1] + "\n"
check("A1. folge_eigen: Rahmen samt Inhalt weg, Leerraum flach", M.folge_eigen(mit) == " ".join(TEXT1.split()),
      M.folge_eigen(mit))
check("A2. folge_eigen: eingefügte Zeile ohne Rahmen (übernommen) und alte „[SENF] “-Marke weg",
      M.folge_eigen(TEXT1 + "\n[SENF] RH 61 · Knie re · TESTBEFUND eins", {"[SENF] RH 61 · Knie re · TESTBEFUND eins"})
      == " ".join(TEXT1.split()))
m = M.folge_mass(mit, TEXT1.replace("\n", "\r\n\r\n"))
check("A3. folge_mass: Senf weg, Umbrüche anders → ohne KaiScribe-Zeilen ganz drin, 100 % in Reihenfolge, Rahmen alt ja/neu nein",
      m["eigen_drin"] and m["folge_eigen"] == 100 and m["rahmen_alt"] and not m["rahmen_neu"], m)
m = M.folge_mass(TEXT1, TEXT1[:40])
check("A4. folge_mass: abgeschnitten → „neu = Anfang von alt“, Anfang < 50 %", m["neu_anfang_von_alt"] and m["anfang"] < 50, m)
m = M.folge_mass(TEXT1, TEXT2)
txt = M.folge_mass_text(m)
check("A5. fremder Text: Reihenfolge < 30 %; Log-Kurzform nur Zahlen, kein Wort aus dem Text",
      m["folge_eigen"] < 30 and not any(g in txt for g in GEHEIM) and "Zeichen" in txt, (m, txt))
lang_a = " ".join(f"wort{i % 50} satz{i}" for i in range(3000))
import time as _t  # noqa: E402
t0 = _t.process_time()
M.folge_mass(lang_a, lang_a + " ende")
check("A6. folge_mass auch bei 6000 Wörtern schnell (< 0,5 s CPU)", _t.process_time() - t0 < 0.5, _t.process_time() - t0)

# ── B. Fortsetzung trotz anderem Text ──
w, api, uhr, logs, warn, box = neu()
diktat1(w, api, uhr)
check("B0. Ausgangslage: Senf eins eingefügt, Rahmen steht drin", n_senf(api, "eins") == 1 and M.hat_senf(api.texte["E100"]))
wechsel(api, 100, 101, text=api.texte["E100"].replace("\n", "\r\n\r\n  "))
takte(w, uhr, 4)
check("B1. andere Umbrüche/Absätze → Fortsetzung (ganzer Text), keine „unklar“-Zeile",
      fortsetzung(logs, wie="ganzer Text wieder da") and zahl(logs, "Diktatnummer unklar") == 0, logs)

w, api, uhr, logs, warn, box = neu()
diktat1(w, api, uhr)
wechsel(api, 100, 101, text=ohne_rahmen(api.texte["E100"]))
takte(w, uhr, 4)
check("B2. Senf-Rahmen weg (Einfügen nicht gespeichert) → Fortsetzung „Text ohne KaiScribe-Zeilen wieder da“",
      fortsetzung(logs, wie="Text ohne KaiScribe-Zeilen wieder da") and zahl(logs, "Diktatnummer unklar") == 0, logs)
takte(w, uhr, 40)
check("… danach nur Senf der eigenen Nummer im neuen Fenster, nichts Fremdes",
      all("TESTBEFUND eins" in t for _, t in api.einfuege) and n_senf(api, "zwei") == 0, api.einfuege)
check("… Warnung beim Wechsel nicht gezeigt", warn == [], warn)

w, api, uhr, logs, warn, box = neu()
diktat1(w, api, uhr)
t = api.texte["E100"].replace("mäßige Gonarthrose medial betont.", "mäßige Gonarthrose medial betont, ohne Erguss.")
wechsel(api, 100, 101, text=t.replace("kein Erguss", "kein Gelenkerguss"))
takte(w, uhr, 4)
check("B3. Erkennung hat ein Wort geändert und angehängt → Fortsetzung „Text zu N % wieder da“",
      fortsetzung(logs, wie="% wieder da") and zahl(logs, "Diktatnummer unklar") == 0, logs)

w, api, uhr, logs, warn, box = neu()
diktat1(w, api, uhr)
wechsel(api, 100, 101, text=api.texte["E100"] + "\nNachtrag: Baker-Zyste zwei Zentimeter in der Kniekehle.")
takte(w, uhr, 4)
check("B4. weiter diktiert (angehängt) → Fortsetzung", fortsetzung(logs) and zahl(logs, "Diktatnummer unklar") == 0, logs)

w, api, uhr, logs, warn, box = neu()
diktat1(w, api, uhr)
voll = api.texte["E100"]
wechsel(api, 100, 101, text=voll[:30])
takte(w, uhr, 3)
check("B5. Text erst abgeschnitten (lädt noch) → noch keine Fortsetzung", not fortsetzung(logs), logs)
api.texte["E101"] = voll
takte(w, uhr, 4)
check("… dann ganz geladen → Fortsetzung, keine „unklar“-Zeile", fortsetzung(logs)
      and zahl(logs, "Diktatnummer unklar") == 0, logs)

w, api, uhr, logs, warn, box = neu()
diktat1(w, api, uhr)
api.falsches_feld[101] = 2
wechsel(api, 100, 101)
takte(w, uhr, 6)
check("B6. erstes Textfeld war das falsche (Fenster baut sich auf) → neu gesucht, Fortsetzung",
      fortsetzung(logs) and zahl(logs, "Diktatnummer unklar") == 0, logs)

# ── C. Nie raten ──
for name, text in (("fremder Text gleich lang", TEXT2), ("fremder Text, gleicher Anfang (Vorlage)", TEXT1_ANFANG),
                   ("bleibt abgeschnitten", TEXT1[:60]),
                   ("nur der Senf-Rahmen gleich", TEXT2 + "\n" + rahmen[0] + "\nRH 61 · Knie re · TESTBEFUND eins "
                    "Gonarthrose medial betont\n" + rahmen[1])):
    w, api, uhr, logs, warn, box = neu()
    diktat1(w, api, uhr)
    wechsel(api, 100, 101, text=text)
    takte(w, uhr, 30)
    check(f"C. {name} → „unklar“ mit Zahlen-Diagnose, keine Fortsetzung, nichts eingefügt",
          w.fortsetzung_n == 0 and len(api.einfuege) == 1
          and any(f"gleicher Prozess wie {NR1} (Text anders: alt " in l and "in Reihenfolge" in l for l in logs), logs)
    check("… kein Wort aus dem Befundtext im Log; Warnung genau einmal", ohne_befundtext(logs) and warn == [NR1],
          (warn, logs))

# ── D. Zweites Fenster einer Kette ──
def kette(w, api, uhr, start=False, pid=7, text2=None):
    diktat1(w, api, uhr)
    voll = api.texte["E100"]
    wechsel(api, 100, 101, text="")             # Text im 1. neuen Fenster nicht lesbar/noch leer
    takte(w, uhr, 20)                            # 10 s → „unklar“
    if start:
        starter(w, api, uhr, 31, 0, lesbar=False)
    takte(w, uhr, 100)                           # Fenster ~60 s offen
    wechsel(api, 101, 102, text=(voll + "\nWeiter diktiert: Meniskus medial degeneriert.") if text2 is None else text2,
            pid=pid)
    takte(w, uhr, 20)                            # > NACHTRAG_S (sonst stünde „unklar“ noch aus)


w, api, uhr, logs, warn, box = neu()
kette(w, api, uhr)
check("D1. 1. Fenster ohne Text → genau eine „unklar“-Zeile (Text anders, Zahlen)",
      zahl(logs, "Diktatnummer unklar") == 1 and any("(Text anders: alt" in l for l in logs), logs)
check("… beim Schließen „bleibt Kandidat fürs nächste Fenster“",
      any("ohne Diktatnummer wieder zu" in l and f"{NR1} bleibt Kandidat" in l for l in logs), logs)
check("… 2. Fenster (60 s später) mit dem Text → Fortsetzung von Nr 1, keine 2. „unklar“-Zeile",
      fortsetzung(logs) and zahl(logs, "Diktatnummer unklar") == 1, logs)
check("… Warnung „Rahmen steht noch drin“ genau einmal (kam beim „unklar“), nichts doppelt eingefügt",
      warn == [NR1] and n_senf(api, "eins") == 1, (warn, api.einfuege))
zu(api, 102)
takte(w, uhr, 8)
starter(w, api, uhr, 22, 62)
zeige(api, T2, TEXT2, hwnd=105)
takte(w, uhr, 16)
check("… danach nächstes Diktat normal erkannt, Senf zwei nur dort", n_senf(api, "zwei") == 1
      and all(e == "E105" for e, t in api.einfuege if "zwei" in t), api.einfuege)

w, api, uhr, logs, warn, box = neu()
kette(w, api, uhr, start=True)
check("D2. Startprozess während des „unklar“-Fensters → 2. Fenster keine Fortsetzung, „unklar“",
      w.fortsetzung_n == 0 and zahl(logs, "Diktatnummer unklar") == 2 and len(api.einfuege) == 1, logs)

w, api, uhr, logs, warn, box = neu()
kette(w, api, uhr, pid=9)
check("D3. 2. Fenster in anderem Prozess → keine Fortsetzung", w.fortsetzung_n == 0
      and zahl(logs, "Diktatnummer unklar") == 2 and len(api.einfuege) == 1, logs)

w, api, uhr, logs, warn, box = neu()
kette(w, api, uhr, text2=TEXT2)
check("D4. 2. Fenster mit fremdem Text → keine Fortsetzung, „unklar“ mit Bezug auf Nr 1",
      w.fortsetzung_n == 0 and zahl(logs, "Diktatnummer unklar") == 2 and len(api.einfuege) == 1
      and sum(f"gleicher Prozess wie {NR1} (Text anders" in l for l in logs) == 2 and ohne_befundtext(logs), logs)

w, api, uhr, logs, warn, box = neu()
diktat1(w, api, uhr)
voll = api.texte["E100"]
wechsel(api, 100, 101, text="")
takte(w, uhr, 20)
zu(api, 101)
takte(w, uhr, 10)                               # 5 s nichts offen (> FOLGE_S)
zeige(api, T1, voll, hwnd=102)
takte(w, uhr, 30)
check("D5. nach dem „unklar“-Fenster > FOLGE_S Pause → keine Fortsetzung (Kandidat abgelaufen)",
      w.fortsetzung_n == 0 and zahl(logs, "Diktatnummer unklar") == 2, logs)

print(f"\n{'ALLE GRÜN' if not fails else f'{fails} ROT'}")
sys.exit(1 if fails else 0)
