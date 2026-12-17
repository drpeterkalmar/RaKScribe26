"""Gate sm-diktatnummer-unklar-n4 (Kanban #699): Fortsetzung, wenn der Text fast nur aus KaiScribe-Zeilen besteht.
Live 15.12.2026 (3.35.19): kp 4× „unklar“; RH048 und RH061 = Text der vorigen Sitzung GANZ aus KaiScribe-Zeilen (kp übernimmt
den Senf als Befund) → ohne KaiScribe-Zeilen 0 Zeichen, Weg 2/3 greifen nie. Vierter Weg: eigene (patientenbezogene) Zeilen
der Sitzung wörtlich im neuen Fenster (≥ FOLGE_EIGEN_ANTEIL, zusammen ≥ FOLGE_MIN_ZEICHEN) oder ≥ 1 davon + ganzer Text
≥ FOLGE_GANZ_ANTEIL in Reihenfolge. Attrappen wie test_sm_fortsetzung_n3.py, synthetische Texte, keine Patientendaten:
  A. Bausteine: folge_floskel (Titel, Sammel-Titel, „…: unauffällig“, Senf/Vergleich, IB Lab), folge_eigene_zeilen,
     Diagnose „eigene Zeilen alt N / davon in neu M“ nur Zahlen.
  B. Fortsetzung: Nachbau RH048 (übernommener Senf, neu = Anfangsstück von alt, Rahmen alt ja/neu nein), Nachbau RH061
     (übernommen, umgestellt, eine Zeile bearbeitet, 59 Zeichen weiter diktiert).
  C. Nie raten: fremder Patient mit gleichen Titeln/Floskeln/IB-Lab-Zeile, nur Sammel-Titel gleich, eine eigene Zeile bei
     sonst fremdem Text, anderer Prozess, Startprozess dazwischen, Text vorher zu kurz (RH100 bleibt unklar).
Aufruf: python3 tests/offline/test_sm_fortsetzung_n4.py"""
import os, pathlib, sys, tempfile, types

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import sm_einfuegen as M  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else detail)
    fails += (not ok)


def cmd(n, kz="kp", d="20261215"):
    return rf'"C:\casmed\SpeechExec4\CASSpeechMagic.exe" -p 451898 -d {d} -n {n} -u {kz} -h wnd_x -a i'


NR1, NR2 = "20261215048", "20261215049"
T1 = "CASOnline Diktat - Testpatient eins *** User: kp"
T2 = "CASOnline Diktat - Testpatient zwei *** User: kp"
TEXT1 = ("Röntgen Knie rechts in zwei Ebenen.\nGelenkspalt medial verschmälert, kein Erguss, keine Fraktur.\n"
         "Retropatellar beginnende Ausziehungen.\nBeurteilung: mäßige Gonarthrose medial betont.")
TEXT2 = ("Sonographie Schulter links mit Bursa.\nSupraspinatussehne durchgehend dargestellt, kleiner Erguss, "
         "Kalkdepot.\nBizepssehne zentriert im Sulkus.\nBeurteilung: Tendinitis calcarea ohne Ruptur sichtbar.")
TEXT1_ANFANG = ("Röntgen Knie rechts in zwei Ebenen.\nWeichteile schlank ohne Verkalkung, Kniescheibe zentriert, "
                "Femurkondylen glatt.\nBeurteilung: unauffälliger Befund ohne Arthrosezeichen links.")
GEHEIM = ("Gelenkspalt", "Retropatellar", "Gonarthrose", "Supraspinatussehne", "Bizepssehne", "Femurkondylen", "Knie")
tmp = tempfile.mkdtemp()


def senf(nr, wort):
    """Senf mit drei Inhaltszeilen (patientenbezogen) + Abgleich-Zeile (Baustein, bei vielen Patienten gleich)."""
    k = f"RH {int(nr[-3:])} · Knie re · "
    return {"v": 1, "nr": nr, "status": "fertig", "zeit": "2026-12-15T08:00:00", "befund": "auffaellig",
            "zeilen": [k + f"TESTBEFUND {wort} Gelenkspalt medial auf drei Millimeter verschmälert",
                       k + f"Retropatellar {wort} osteophytäre Ausziehungen am oberen Patellapol",
                       k + f"Ergebnis: Gonarthrose {wort} medial betont Kellgren zwei",
                       "IB Lab: KOALA Kellgren-Lawrence Grad 2 rechts"],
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


def takte(w, uhr, n, s=0.5):
    for _ in range(n):
        uhr.t += s
        w.takt()


def starter(w, api, uhr, pid, n, kz="kp", lesbar=True):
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


def zahl(logs, s):
    return sum(s in l for l in logs)


def fortsetzung(logs, nr=NR1, wie=""):
    return any(nr in l and "Fortsetzung desselben Diktats" in l and wie in l for l in logs)


GEHEIM = ("Gelenkspalt", "Retropatellar", "Gonarthrose", "Patellapol", "Millimeter", "Meniskus", "Knorpel")


def ohne_befundtext(logs):
    return not any(g in l for l in logs for g in GEHEIM if "TESTBEFUND" not in l)


def kp_uebernimmt(w, api, uhr, start_text=""):
    """kp öffnet das Diktat (noch nichts diktiert), KaiScribe fügt den Senf ein, kp übernimmt ihn als Befund (Rahmen
    weg). Der Text besteht dann ganz aus KaiScribe-Zeilen (wie RH048/RH061 am 15.12.)."""
    takte(w, uhr, 4)
    starter(w, api, uhr, 21, 48)
    zeige(api, T1, start_text)
    takte(w, uhr, 16)
    api.texte["E100"] = M.ohne_marken(api.texte["E100"])
    takte(w, uhr, 6)
    return api.texte["E100"]


def zeilen(t):
    return [z for z in M._norm_text(t).split("\n")]


# ── A. Bausteine ──
for z, soll in (("Knie re:", True), ("IB Lab / Rho:", True), ("Knie: unauffällig", True), ("unauffällig", True),
                ("Senf: auffällig", True), ("Vergleich: Voraufnahme vor ca. 4,5 J", True), (M.rahmen()[0], True),
                ("IB Lab: KOALA Kellgren-Lawrence Grad 2 rechts", True), ("⚠ Prüfen: KOALA am KI-Bild prüfen", True),
                ("Ergebnis: Gonarthrose medial betont Kellgren zwei", False),
                ("Retropatellar osteophytäre Ausziehungen am oberen Patellapol", False)):
    check(f"A1. folge_floskel({z!r}) = {soll}", M.folge_floskel(z) == soll)
eig = {"Knie re:", "Gelenkspalt medial auf drei Millimeter verschmälert",
       "Retropatellar osteophytäre Ausziehungen am oberen Patellapol", "IB Lab: KOALA Kellgren-Lawrence Grad 2 rechts"}
alt = "\n".join(sorted(eig))
check("A2. folge_eigene_zeilen: nur Nicht-Floskeln zählen (N = 2), beide drin",
      M.folge_eigene_zeilen(alt, alt, eig)[:2] == (2, 2), M.folge_eigene_zeilen(alt, alt, eig))
check("A3. … Zeile nur halb im neuen Text zählt nicht (M = 1)",
      M.folge_eigene_zeilen(alt, alt.replace("Patellapol", "Pol"), eig)[:2] == (2, 1))
check("A4. … eigene Zeile, die im alten Text nicht steht, zählt nicht (N = 1)",
      M.folge_eigene_zeilen(alt.replace("Gelenkspalt", "Spalt"), alt, eig)[:2] == (1, 1))
txt = M.folge_mass_text(M.folge_mass(alt, "Knie re:", eig))
check("A5. Diagnose „eigene Zeilen alt 2 / davon in neu 0“, kein Befundwort",
      "eigene Zeilen alt 2 / davon in neu 0" in txt and not any(g in txt for g in GEHEIM), txt)

# ── B. Fortsetzung, Text ganz aus KaiScribe-Zeilen ──
w, api, uhr, logs, warn, box = neu()
alt = kp_uebernimmt(w, api, uhr)
m0 = M.folge_mass(alt, alt, w.sitzungen[100].eigene | w.sitzungen[100].senf_bekannt)
check("B0. Ausgangslage: Senf eingefügt und übernommen, ohne KaiScribe-Zeilen 0 Zeichen, kein Rahmen",
      sum("TESTBEFUND eins" in t for _, t in api.einfuege) == 1 and m0["alt_eigen"] == 0 and not M.hat_senf(alt)
      and m0["eigene_alt"] == 3, (m0, alt))
# RH048: neu = Anfangsstück von alt (letzte Zeile[n] noch nicht geladen)
zs = [z for z in zeilen(alt)]
letzte = max(i for i, z in enumerate(zs) if "Ergebnis" in z)
wechsel(api, 100, 101, text="\r\n".join(zs[:letzte]))
takte(w, uhr, 6)
check("B1. RH048 nachgebaut: neu = Anfangsstück von alt (2 von 3 eigenen Zeilen) → Fortsetzung über eigene Zeilen",
      fortsetzung(logs, wie="eigene Zeilen 2 von 3 wieder da") and zahl(logs, "Diktatnummer unklar") == 0, logs)
takte(w, uhr, 40)
check("… nichts nachgefüllt, kein Senf doppelt, keine Warnung",
      sum("TESTBEFUND eins" in t for _, t in api.einfuege) == 1 and warn == [], (api.einfuege, warn))

w, api, uhr, logs, warn, box = neu()
alt = kp_uebernimmt(w, api, uhr)
zs = zeilen(alt)
mit_rahmen = alt + "\n" + M.rahmen()[0] + "\nNachzügler TESTBEFUND eins\n" + M.rahmen()[1]
w.sitzungen[100].eigene |= {M.rahmen()[0], "Nachzügler TESTBEFUND eins", M.rahmen()[1]}
api.texte["E100"] = mit_rahmen
takte(w, uhr, 6)
wechsel(api, 100, 101, text=alt)
takte(w, uhr, 6)
check("B2. RH048 mit Rahmen alt ja / neu nein (Nachzügler nicht gespeichert) → Fortsetzung",
      fortsetzung(logs, wie="eigene Zeilen") and zahl(logs, "Diktatnummer unklar") == 0, logs)

w, api, uhr, logs, warn, box = neu()
alt = kp_uebernimmt(w, api, uhr)
zs = zeilen(alt)
inhalt = [z for z in zs if "TESTBEFUND" in z or "Retropatellar" in z]
rest = [z for z in zs if z not in inhalt]
neu_t = "\n".join([inhalt[1], inhalt[0].replace("drei Millimeter", "3 mm")] + rest
                   + ["Zusätzlich kleiner Erguss im Recessus suprapatellaris, Meniskus intakt."])
wechsel(api, 100, 101, text=neu_t)
takte(w, uhr, 6)
m = M.folge_mass(alt, neu_t, w.sitzungen.get(101).eigene | w.sitzungen.get(101).senf_bekannt) if w.sitzungen.get(101) else {}
check("B3. RH061 nachgebaut: umgestellt, eine Zeile bearbeitet, weiter diktiert → Fortsetzung",
      fortsetzung(logs) and zahl(logs, "Diktatnummer unklar") == 0, (m, logs))

w, api, uhr, logs, warn, box = neu()
alt = kp_uebernimmt(w, api, uhr)
zs = zeilen(alt)
neu_t = "\n".join(z.replace("drei Millimeter", "3 mm").replace("oberen", "kranialen") for z in zs)
wechsel(api, 100, 101, text=neu_t)
takte(w, uhr, 6)
check("B4. zwei von drei Zeilen leicht bearbeitet (1 von 3 wörtlich), Rest gleich → Fortsetzung über „Text zu N %“",
      fortsetzung(logs, wie="fast nur KaiScribe-Zeilen") and zahl(logs, "Diktatnummer unklar") == 0, logs)

# ── C. Nie raten ──
def fremd_text(alt):
    """Fremder Patient, gleiche Titel/Floskeln/IB-Lab-Zeile, andere Inhaltszeilen."""
    aus = []
    for z in zeilen(alt):
        if "TESTBEFUND" in z:
            aus.append("Knorpelglatze lateral, subchondrale Zyste im Tibiaplateau zwei Zentimeter")
        elif "Retropatellar" in z:
            aus.append("Patella alta, Sulcuswinkel abgeflacht ohne Luxationszeichen links")
        elif "Gonarthrose" in z:
            aus.append("Ergebnis: Chondromalazie lateral, kein Gelenkerguss sichtbar")
        else:
            aus.append(z)
    return "\n".join(aus)


def ein_zeile(alt):
    zs = zeilen(fremd_text(alt))
    eine = next(z for z in zeilen(alt) if "Retropatellar" in z)
    return "\n".join([eine] + zs + ["Weitere fremde Diagnose mit langer Beschreibung ohne Bezug zum Befund oben."] * 3)


for name, f, pid, start in (("fremder Patient, gleiche Titel/Floskeln/IB-Lab-Zeile", fremd_text, 7, False),
                            ("nur Sammel-Titel und Abgleich gleich",
                             lambda a: "IB Lab / Rho:\nIB Lab: KOALA Kellgren-Lawrence Grad 2 rechts\nKnie re:", 7, False),
                            ("eine eigene Zeile bei sonst fremdem Text", ein_zeile, 7, False),
                            ("anderer Prozess, gleicher Text", lambda a: a, 9, False),
                            ("Startprozess dazwischen, gleicher Text", lambda a: a, 7, True)):
    w, api, uhr, logs, warn, box = neu()
    alt = kp_uebernimmt(w, api, uhr)
    if start:
        starter(w, api, uhr, 31, 0, lesbar=False)
    wechsel(api, 100, 101, text=f(alt), pid=pid)
    takte(w, uhr, 30)
    check(f"C. {name} → keine Fortsetzung, „unklar“, nichts eingefügt",
          w.fortsetzung_n == 0 and zahl(logs, "Diktatnummer unklar") == 1 and len(api.einfuege) == 1, logs)
    check("… kein Wort aus dem Befundtext im Log", ohne_befundtext(logs), logs)
    if pid == 7 and not start:
        check("… Diagnose nennt „eigene Zeilen alt 3 / davon in neu M“",
              any("eigene Zeilen alt 3 / davon in neu" in l for l in logs), logs)

w, api, uhr, logs, warn, box = neu(senf_da=False)
takte(w, uhr, 4)
starter(w, api, uhr, 21, 48)
zeige(api, T1, "Knie re:\nkurz.")
takte(w, uhr, 16)
wechsel(api, 100, 101)
takte(w, uhr, 30)
check("C6. Text vorher < 40 Zeichen (RH100) → bleibt „unklar“ (Text vorher zu kurz)",
      w.fortsetzung_n == 0 and any("Text vorher zu kurz" in l and "Diktatnummer unklar" in l for l in logs), logs)

print(f"\n{'ALLE GRÜN' if not fails else f'{fails} ROT'}")
sys.exit(1 if fails else 0)
