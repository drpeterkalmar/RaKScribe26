"""Gate sm-diktatnummer-unklar-n5 (Kanban #699): das letzte Fenster eines Diktats erkennen.
Live 17.12.2026 (3.35.34): kp 8× „Diktatnummer unklar“, alle das LETZTE Fenster desselben Diktats (.srd der Vorgänger-Nummer
entstand in der Sekunde, in der das Fenster zuging). Nachbau nur mit Zahlen/synthetischen Texten, keine Patientendaten:
  A. Typ A (RH048, RH069): eigene Senf-Zeilen wörtlich da, Arzt hat dazu diktiert (ohne KaiScribe-Zeilen ≥ 40) → Fortsetzung.
  B. Typ B (RH039): Rahmen weg, Inhalt bearbeitet, Text sonst gleich (≥ 95 % bei ≥ 200 Zeichen) → Fortsetzung.
     Nie: fremder Patient mit gleicher (langer) Vorlage und anderem Senf; Rahmen-Inhalt nur Floskeln; Text < 200 Zeichen.
  C. Typ C (RH047/058/084 u. a., RH044 mit offenem Senf): .srd der Kandidat-Nummer entsteht beim Schließen → „war das
     letzte Fenster von <Nr>“ statt „unklar“, nie einfügen; offener Senf kommt beim nächsten Öffnen. RH084: zwei Fenster.
     Nie: .srd einer ANDEREN Nummer, .srd erst nach 5 s, .srd schon vorher da (unverändert), Laufwerk nicht lesbar,
     Startprozess dazwischen, anderer Prozess, Nachweis aus (srd=None) – dann wie bisher genau eine „unklar“-Zeile.
  D. SrdLeser: Frist, fehlende Datei, Ordner nicht lesbar (einmal Log), ungültige Nummer.
Aufruf: python3 tests/offline/test_sm_fortsetzung_n5.py"""
import os, pathlib, sys, tempfile, threading, types

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import sm_einfuegen as M  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else detail)
    fails += (not ok)


def cmd(n, kz="kp", d="20261217"):
    return rf'"C:\casmed\SpeechExec4\CASSpeechMagic.exe" -p 451898 -d {d} -n {n} -u {kz} -h wnd_x -a i'


NR1, NR2, NR_X = "20261217048", "20261217049", "20261217047"
T1 = "CASOnline Diktat - Testpatient eins *** User: kp"
T1B = "CASOnline Diktat - Testpatient eins (2) *** User: kp"
GEHEIM = ("Gelenkspalt", "Retropatellar", "Gonarthrose", "Patellapol", "Millimeter", "Meniskus", "Knorpel", "Weichteile",
          "Kalkaneus", "Sprunggelenk", "Vorlagensatz")
tmp = tempfile.mkdtemp()

DIKTAT = ("Röntgen Sprunggelenk links in zwei Ebenen vom heutigen Tag. Weichteile mäßig geschwollen lateral betont. "
          "Keine frische Fraktur abgrenzbar, Gelenkflächen kongruent, Syndesmose regelrecht. Kalkaneus mit kleinem "
          "plantaren Fersensporn ohne Begleitreaktion. Beurteilung: Distorsion ohne knöcherne Verletzung, Kontrolle "
          "bei anhaltenden Beschwerden in zwei Wochen empfohlen.")


def umschreiben(text, jedes):
    """Erkennung schreibt beim Abschluss um: jedes n-te Wort anders (Reihenfolge-Anteil sinkt)."""
    w = text.split()
    return " ".join(f"umgeschrieben{i}" if i % jedes == 0 else x for i, x in enumerate(w))


def senf(nr, wort, zeilen=3):
    k = f"RH {int(nr[-3:])} · Knie re · "
    z = [k + f"TESTBEFUND {wort} Gelenkspalt medial auf drei Millimeter verschmälert",
         k + f"Retropatellar {wort} osteophytäre Ausziehungen am oberen Patellapol",
         k + f"Ergebnis: Gonarthrose {wort} medial betont Kellgren zwei"][:zeilen]
    return {"v": 1, "nr": nr, "status": "fertig", "zeit": "2026-12-17T08:00:00", "befund": "auffaellig",
            "zeilen": z + ["IB Lab: KOALA Kellgren-Lawrence Grad 2 rechts"], "weitere_laufen": False}


class Uhr:
    def __init__(self):
        self.t = 1_000_000.0

    def __call__(self):
        return self.t


class Api:
    def __init__(self, uhr):
        self.uhr, self.procs, self.wins, self.texte = uhr, [], [], {}
        self.einfuege = []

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


def neu(senf_da=True, srd_an=True, zeilen=3):
    uhr = Uhr()
    api = Api(uhr)
    cfg = types.SimpleNamespace(sm_senf=["kp", "rg"], sm_ibl=[], senf_ordner="S", ibl_ablage=os.path.join(tmp, "x"),
                                sm_schalter_ordner=os.path.join(tmp, "Bruecke"))
    logs, warn = [], []
    box = {"senf": {NR1: senf(NR1, "eins", zeilen), NR2: senf(NR2, "zwei", zeilen)} if senf_da else {}, "frei": True,
           "srd": {}}
    lese = lambda o, nr: ("da", box["senf"][nr]) if nr in box["senf"] else ("fehlt", None)  # noqa: E731
    ex = lambda p: box["frei"] and p.endswith(M.SM_FREIGABE_DATEI)  # noqa: E731
    srd = (lambda nr: box["srd"].get(nr)) if srd_an else None
    w = M.Waechter(api, cfg, M.Merker(tempfile.mkdtemp(), None, jetzt=uhr), log=logs.append, jetzt=uhr,
                   warnen=lambda nr, text: warn.append(nr), lese_senf=lese, existiert=ex, frist_s=0, srd=srd)
    api.procs.append((7, uhr.t - 3600, cmd(5)))
    w.takt()
    return w, api, uhr, logs, warn, box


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


def ohne_befundtext(logs):
    return not any(g in l for l in logs for g in GEHEIM if "TESTBEFUND" not in l)


def diktat(w, api, uhr, start_text, nr=48, uebernehmen=False):
    """Diktat öffnen (Startprozess), KaiScribe fügt den Senf ein; optional übernimmt der Arzt ihn (Rahmen weg)."""
    takte(w, uhr, 4)
    starter(w, api, uhr, 21, nr)
    zeige(api, T1, start_text)
    takte(w, uhr, 16)
    if uebernehmen:
        api.texte["E100"] = M.ohne_marken(api.texte["E100"])
        takte(w, uhr, 6)
    return api.texte["E100"]


def zeilen(t):
    return M._norm_text(t).split("\n")


def schliessen(w, api, uhr, hwnd=101):
    """Fenster zu, ohne .srd – die „unklar“-Zeile kommt beim Schließen (+ SRD_FRIST_S)."""
    zu(api, hwnd)
    takte(w, uhr, 10)


# ── A. Typ A: eigene Senf-Zeilen wörtlich, Arzt hat dazu diktiert ──
w, api, uhr, logs, warn, box = neu()
alt = diktat(w, api, uhr, DIKTAT)
eig = w.sitzungen[100].eigene | w.sitzungen[100].senf_bekannt
# RH048: Rahmen bleibt, eigene Zeilen alle da, Diktat (ohne KS) von der Erkennung umgeschrieben (86 %)
neu_t = alt.replace(DIKTAT, umschreiben(DIKTAT, 7))
m = M.folge_mass(alt, neu_t, eig)
check("A0. Ausgangslage RH048: ohne KS ≥ 40, Reihenfolge ohne KS < 90 %, ganzer Text ≥ 85 %, eigene 3/3, Rahmen ja/ja",
      m["alt_eigen"] >= 40 and m["folge_eigen"] < 90 and m["folge"] >= 85 and (m["eigene_alt"], m["eigene_neu"]) == (3, 3)
      and m["rahmen_alt"] and m["rahmen_neu"], m)
wechsel(api, 100, 101, text=neu_t)
takte(w, uhr, 6)
n_vorher = len(api.einfuege)
check("A1. RH048 → Fortsetzung über „eigene Zeilen 3 von 3“, kein „unklar“",
      fortsetzung(logs, wie="eigene Zeilen 3 von 3") and zahl(logs, "Diktatnummer unklar") == 0, logs[-4:])
takte(w, uhr, 40)
check("… kein Senf doppelt", sum("TESTBEFUND eins" in t for _, t in api.einfuege) == 1 and len(api.einfuege) == n_vorher,
      api.einfuege)

w, api, uhr, logs, warn, box = neu(zeilen=2)
alt = diktat(w, api, uhr, DIKTAT)
eig = w.sitzungen[100].eigene | w.sitzungen[100].senf_bekannt
# RH069: 2 eigene Zeilen, eine davon bearbeitet (1/2), Diktat umgeschrieben (ohne KS < 90 %), ganzer Text ≥ 85 %
neu_t = alt.replace(DIKTAT, umschreiben(DIKTAT, 8)).replace("oberen Patellapol", "kranialen Patellapol")
m = M.folge_mass(alt, neu_t, eig)
check("A2. Ausgangslage RH069: eigene 2/1, ohne KS < 90 %, ganzer Text ≥ 85 %",
      (m["eigene_alt"], m["eigene_neu"]) == (2, 1) and m["folge_eigen"] < 90 and m["folge"] >= 85 and m["alt_eigen"] >= 40, m)
wechsel(api, 100, 101, text=neu_t)
takte(w, uhr, 6)
check("A3. RH069 → Fortsetzung, kein „unklar“", fortsetzung(logs) and zahl(logs, "Diktatnummer unklar") == 0, logs[-4:])

# A4. nie: fremder Patient (anderes Diktat), nur IB-Lab-/Titel-Zeilen gleich, dazu diktiert
w, api, uhr, logs, warn, box = neu()
alt = diktat(w, api, uhr, DIKTAT)
fremd = "\n".join(z for z in zeilen(alt) if "TESTBEFUND" not in z and "Retropatellar" not in z and "Gonarthrose" not in z)
fremd = fremd.replace(DIKTAT, "Sonographie Abdomen mit Leber, Galle, Pankreas und Nieren beidseits ohne Befund heute. " * 3)
wechsel(api, 100, 101, text=fremd)
takte(w, uhr, 30)
schliessen(w, api, uhr)
check("A4. fremder Text mit gleicher IB-Lab-Zeile, Arzt diktiert → keine Fortsetzung, „unklar“, nichts eingefügt",
      w.fortsetzung_n == 0 and zahl(logs, "Diktatnummer unklar") == 1 and len(api.einfuege) == 1, logs[-3:])
check("… kein Befundwort im Log", ohne_befundtext(logs), logs)

# ── B. Typ B: Rahmen weg, Text sonst gleich ──
VORLAGE = ("Vorlagensatz Knie: Röntgen Knie in zwei Ebenen. Gelenkspalt erhalten, keine Fraktur, keine Luxation, "
           "regelrechte Artikulation, Weichteile unauffällig, kein Erguss, Patella zentriert, keine freien Gelenkkörper. ")


def senf_bearbeitet(alt, fremd=False):
    """Rahmen-Inhalt vom Arzt bearbeitet (keine eigene Zeile mehr wörtlich)."""
    aus, im = [], M.rahmen()[0] not in alt      # befund-gliederung-mehrere-regionen-n1: kein oberer Strich mehr
    for z in zeilen(alt):
        k = z.strip()
        if k in M.RAHMEN_ZEILEN:
            im = k not in M.RAHMEN_ENDEN
            aus.append(z)
            continue
        if im and ("TESTBEFUND" in z or "Retropatellar" in z or "Gonarthrose" in z):
            if fremd:
                z = "Knorpelglatze lateral mit subchondraler Zyste im Tibiaplateau, Patella alta ohne Luxation links"
            else:       # Arzt ergänzt je Zeile ein Wort → keine Zeile mehr wörtlich, Wörter von alt alle in Reihenfolge
                w0 = z.split(" ", 1)
                z = w0[0] + " deutlich " + w0[1]
        aus.append(z)
    return "\n".join(aus)


def typ_b(fremd=False, vorlage="", nur_floskel=False):
    w, api, uhr, logs, warn, box = neu()
    if nur_floskel:
        box["senf"][NR1]["zeilen"] = ["Knie re: unauffällig", "Senf: unauffällig", "Vergleich: keine Voraufnahme"]
    alt0 = diktat(w, api, uhr, "")
    alt = senf_bearbeitet(alt0)
    if vorlage and not fremd:
        alt = vorlage + "\n" + alt
    api.texte["E100"] = alt
    takte(w, uhr, 6)
    # übernommen: Rahmen weg, sonst gleich (bzw. fremder Patient: lange Vorlage, Senf gleicher Struktur, ohne Rahmen)
    neu_t = "\n".join(z for z in zeilen(senf_bearbeitet(alt0, fremd) if fremd else alt) if z.strip() not in M.RAHMEN_ZEILEN)
    if fremd and vorlage:
        neu_t = vorlage + "\n" + neu_t
    m = M.folge_mass(alt, neu_t, w.sitzungen[100].eigene | w.sitzungen[100].senf_bekannt)
    wechsel(api, 100, 101, text=neu_t)
    takte(w, uhr, 30)
    schliessen(w, api, uhr)
    return w, api, logs, m


w, api, logs, m = typ_b()
check("B0. Ausgangslage RH039: eigene Zeilen 0 wörtlich, Rahmen ja/nein, ≥ 200 Zeichen, ≥ 95 %",
      m["eigene_neu"] == 0 and m["folge_rahmen"] == 100 and m["rahmen_alt"] and not m["rahmen_neu"] and m["alt_ohne_rahmen"] >= 200
      and m["folge_ohne_rahmen_genau"] >= 95, m)
# befund-gliederung-mehrere-regionen-n1: ohne oberen Strich gelten ganz umgeschriebene Vorschlagszeilen als Arzttext –
# der Beleg läuft dann über „Text ohne KaiScribe-Zeilen wieder da“ (gleich streng: ganzer Text wörtlich)
check("B1. RH039 → Fortsetzung („Rahmen weg“ oder Text wörtlich wieder da), kein „unklar“, nichts eingefügt",
      fortsetzung(logs) and zahl(logs, "Diktatnummer unklar") == 0
      and len(api.einfuege) == 1, logs[-4:])
w, api, logs, m = typ_b(vorlage=VORLAGE)
check("B2. RH039 mit diktierter Vorlage außerhalb des Rahmens → Fortsetzung (Weg „ohne KaiScribe-Zeilen“ oder „Rahmen weg“)",
      fortsetzung(logs) and zahl(logs, "Diktatnummer unklar") == 0, logs[-3:])
w, api, logs, m = typ_b(fremd=True, vorlage=VORLAGE * 4)
check("B3. fremder Patient: lange Vorlage im neuen Fenster, anderer Senf → nie Fortsetzung, „unklar“",
      w.fortsetzung_n == 0 and zahl(logs, "Diktatnummer unklar") == 1 and len(api.einfuege) == 1
      and m["folge_rahmen"] < 95, (m, logs[-3:]))
check("… Diagnose nennt Rahmen-Inhalt nur als Zahl, kein Befundwort", any("Rahmen-Inhalt" in l for l in logs)
      and ohne_befundtext(logs), logs[-3:])
# B4. Schwelle direkt: Vorlage (≥ 200 Zeichen) + Rahmen mit Senf von Patient eins → neu = Vorlage + Senf von Patient zwei
# (gleiche Titel/Struktur) bzw. Vorlage + nur Floskel-Senf → „Rahmen weg“ nie erfüllt
r0, r1 = M.rahmen()
s1 = "\n".join(senf(NR1, "eins")["zeilen"][:3])
s2 = "\n".join(senf(NR2, "zwei")["zeilen"][:3])
for name, alt_t, neu_t in (
        ("Vorlage + anderer Senf gleicher Struktur", VORLAGE * 2 + "\n" + r0 + "\n" + s1 + "\n" + r1, VORLAGE * 2 + "\n" + s2),
        ("Vorlage + Floskel-Senf", VORLAGE * 2 + "\n" + r0 + "\nKnie re: unauffällig\nSenf: unauffällig\n" + r1,
         VORLAGE * 2 + "\nKnie re: unauffällig\nSenf: unauffällig"),
        ("nur Vorlage im Rahmen gleich, Senf fremd",
         r0 + "\n" + VORLAGE + "\n" + s1 + "\n" + r1, VORLAGE + "\n" + s2)):
    m = M.folge_mass(alt_t, neu_t)
    check(f"B4. {name} → „Rahmen weg“ nicht erfüllt", not M.folge_rahmen_weg(m), m)
m = M.folge_mass(VORLAGE + "\n" + r0 + "\n" + s1 + "\n" + r1, VORLAGE + "\n" + s1)
check("B4. Gegenprobe: Vorlage + Senf desselben Patienten, Rahmen weg → erfüllt", M.folge_rahmen_weg(m), m)


def kurz_b():
    w, api, uhr, logs, warn, box = neu(zeilen=1)
    alt = senf_bearbeitet(diktat(w, api, uhr, ""))
    api.texte["E100"] = alt
    takte(w, uhr, 6)
    neu_t = "\n".join(z for z in zeilen(alt) if z.strip() not in M.RAHMEN_ZEILEN)
    m = M.folge_mass(alt, neu_t, w.sitzungen[100].eigene)
    wechsel(api, 100, 101, text=neu_t)
    takte(w, uhr, 30)
    return w, logs, m


w, logs, m = kurz_b()
check("B5. Rahmen weg bei < 200 Zeichen → kein „Rahmen weg“-Beleg", m["alt"] < 200 and not fortsetzung(logs, wie="Rahmen weg"),
      (m, logs[-3:]))

# ── C. Typ C: .srd beim Schließen ──
SRD = (4096, 1765958400.0)


def typ_c(senf_da=True, srd_an=True, srd=lambda box: box["srd"].__setitem__(NR1, SRD), srd_vorher=None, nach_s=0.0,
          pid=7, start=False, fenster_s=20, zwei=False):
    """Reines Diktat, die Erkennung schreibt beim Abschluss um (Reihenfolge ~75 %) → „Text anders“. Beim Schließen des
    neuen Fensters entsteht (nach `nach_s`) die .srd."""
    w, api, uhr, logs, warn, box = neu(senf_da=senf_da, srd_an=srd_an)
    if srd_vorher is not None:
        box["srd"][NR1] = srd_vorher
    diktat(w, api, uhr, DIKTAT)
    api.texte["E100"] = DIKTAT      # Senf übernommen/bearbeitet bzw. gelöscht: im Text keine KaiScribe-Zeile mehr (Typ C)
    takte(w, uhr, 6)
    if start:
        starter(w, api, uhr, 31, 0, lesbar=False)
    n0 = len(api.einfuege)
    t_neu = umschreiben(DIKTAT, 4)
    wechsel(api, 100, 101, text=t_neu, pid=pid)
    if zwei:     # RH084: erstes neues Fenster 6 s, dann ein zweites (gleicher Prozess), das mit der .srd zugeht
        takte(w, uhr, 12)
        wechsel(api, 101, 102, titel=T1B, text=t_neu, pid=pid)
        takte(w, uhr, 2 * fenster_s)
        zu(api, 102)
    else:
        takte(w, uhr, 2 * fenster_s)
        zu(api, 101)
    takte(w, uhr, int(2 * nach_s))
    srd(box)
    takte(w, uhr, 20)
    return w, api, logs, box, n0


w, api, logs, box, n0 = typ_c()
check("C1. RH047/RH058 nachgebaut: .srd beim Schließen → „war das letzte Fenster von <Nr>“, kein „unklar“",
      zahl(logs, f"war das letzte Fenster von {NR1} (.srd beim Schließen") == 1 and zahl(logs, "Diktatnummer unklar") == 0
      and w.srd_n == 1, logs[-4:])
check("… nichts eingefügt (nie auf Grund der .srd), kein Befundwort im Log",
      len(api.einfuege) == n0 and ohne_befundtext(logs), (api.einfuege, logs))

w, api, logs, box, n0 = typ_c(srd_vorher=(100, 1.0))
check("C2. .srd war schon da und wird beim Schließen neu geschrieben → „letzte Fenster“",
      zahl(logs, "war das letzte Fenster") == 1 and zahl(logs, "Diktatnummer unklar") == 0, logs[-3:])

w, api, logs, box, n0 = typ_c(nach_s=1.5)
check("C3. .srd 1,5 s nach dem Schließen → noch „letzte Fenster“",
      zahl(logs, "war das letzte Fenster") == 1 and zahl(logs, "Diktatnummer unklar") == 0, logs[-3:])

w, api, logs, box, n0 = typ_c(zwei=True)
check("C4. RH084: zwei Fenster, das zweite geht mit der .srd zu → beide eingeordnet, 0× „unklar“",
      zahl(logs, "war das letzte Fenster") == 1 and zahl(logs, "war ein früheres Fenster") == 1
      and zahl(logs, "Diktatnummer unklar") == 0 and len(api.einfuege) == n0, logs[-6:])

# RH044: Senf noch offen (nicht fertig) beim Schließen → Zeile sagt es, Merker bleibt → nächstes Öffnen fügt ein
w, api, uhr, logs, warn, box = neu(senf_da=False)
diktat(w, api, uhr, DIKTAT)
t_neu = api.texte["E100"].replace(DIKTAT, umschreiben(DIKTAT, 6))
wechsel(api, 100, 101, text=t_neu)
takte(w, uhr, 60)
zu(api, 101)
box["srd"][NR1] = SRD
takte(w, uhr, 10)
check("C5. RH044 (Senf offen): „letzte Fenster … Senf noch nicht eingefügt – kommt beim nächsten Öffnen“, 0× „unklar“",
      any("war das letzte Fenster" in l and "Senf noch nicht eingefügt – kommt beim nächsten Öffnen" in l for l in logs)
      and zahl(logs, "Diktatnummer unklar") == 0 and api.einfuege == [], logs[-3:])
box["senf"][NR1] = senf(NR1, "eins")
takte(w, uhr, 10)
starter(w, api, uhr, 41, 48)
zeige(api, T1, t_neu, hwnd=110)
takte(w, uhr, 20)
check("… beim nächsten Öffnen (Startprozess, Nummer) kommt der Senf genau einmal",
      sum("TESTBEFUND eins" in t for _, t in api.einfuege) == 1, (api.einfuege, logs[-4:]))

# ── C. nie raten ──
for name, kw in (("Nachweis aus (srd=None) → wie bisher", dict(srd_an=False)),
                 (".srd einer ANDEREN Nummer beim Schließen", dict(srd=lambda b: b["srd"].__setitem__(NR_X, SRD))),
                 (".srd erst nach 5 s", dict(nach_s=5.0)),
                 (".srd schon vorher da, unverändert", dict(srd_vorher=SRD, srd=lambda b: None)),
                 ("Laufwerk nicht lesbar (SRD_FEHLER)", dict(srd=lambda b: b["srd"].__setitem__(NR1, M.SRD_FEHLER))),
                 ("anderer Prozess", dict(pid=9)),
                 ("Startprozess dazwischen", dict(start=True))):
    w, api, logs, box, n0 = typ_c(**kw)
    check(f"C6. {name} → genau 1× „unklar“, kein „letzte Fenster“, nichts eingefügt",
          zahl(logs, "Diktatnummer unklar") == 1 and zahl(logs, "letzte Fenster") == 0 and len(api.einfuege) == n0
          and w.srd_warten == [], logs[-4:])

w, api, logs, box, n0 = typ_c(zwei=True, srd=lambda b: None)
check("C7. RH084 ohne .srd → beide Fenster „unklar“ (2×), keine hängenden Zeilen",
      zahl(logs, "Diktatnummer unklar") == 2 and zahl(logs, "ohne Diktatnummer wieder zu") == 2 and w.srd_warten == []
      and not any(e.get("srd_offen") for e in w.zu), logs[-6:])

w, api, logs, box, n0 = typ_c(srd=lambda b: None, fenster_s=30)
i_unklar = next((i for i, l in enumerate(logs) if "Diktatnummer unklar" in l), -1)
i_zu = next((i for i, l in enumerate(logs) if "ohne Diktatnummer wieder zu" in l), -1)
check("C8. Zeile „unklar“ kommt erst nach dem Schließen (+2 s), vor „wieder zu“",
      0 <= i_unklar < i_zu, logs[-4:])

# ── D. SrdLeser ──
log_d = []
st = types.SimpleNamespace(st_size=10, st_mtime=5.0)


def stat_ok(p):
    if p.endswith(NR1 + ".srd"):
        return st
    raise FileNotFoundError(p)


r = M.SrdLeser("M:\\Diktate", log=log_d.append, stat=stat_ok, isdir=lambda p: True)
check("D1. vorhanden → (Größe, Zeit); fehlt → None; ungültige Nummer → SRD_FEHLER; Start-Prüfung loggt einmal „lesbar“",
      r.pruefen() is r and r(NR1) == (10, 5.0) and r(NR2) is None and r("abc") == M.SRD_FEHLER
      and log_d == ["[SM] M:\\Diktate lesbar – .srd-Nachweis fürs letzte Fenster an"], log_d)
log_d.clear()
r = M.SrdLeser("M:\\Diktate", log=log_d.append, stat=stat_ok, isdir=lambda p: False)
check("D2. Ordner nicht lesbar → SRD_FEHLER, einmal Log", r(NR1) == M.SRD_FEHLER and r(NR1) == M.SRD_FEHLER
      and len(log_d) == 1 and "nicht lesbar" in log_d[0], log_d)
halt = threading.Event()


def stat_haengt(p):
    halt.wait(5)
    return st


r = M.SrdLeser("M:\\Diktate", log=log_d.append, stat=stat_haengt, isdir=lambda p: True, frist_s=0.05)
check("D3. stat hängt → SRD_FEHLER nach Frist, solange er hängt ebenso (kein zweiter Thread)",
      r(NR1) == M.SRD_FEHLER and r(NR1) == M.SRD_FEHLER and sum(t.name == "sm-srd" for t in threading.enumerate()) == 1)
halt.set()


def stat_fehler(p):
    raise PermissionError(p)


r = M.SrdLeser("M:\\Diktate", log=log_d.append, stat=stat_fehler, isdir=lambda p: True)
check("D4. Zugriff verweigert → SRD_FEHLER (nie Nachweis)", r(NR1) == M.SRD_FEHLER)

print(f"\n{'ALLE GRÜN' if not fails else f'{fails} ROT'}")
sys.exit(1 if fails else 0)
