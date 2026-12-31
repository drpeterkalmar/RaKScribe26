"""befund-gliederung-mehrere-regionen-n1 (Peter 22.12.2026, RH 64): Vorschlag bei mehreren Untersuchungen klar gegliedert,
oberer Strich weg. Aufruf: python3 tests/offline/test_senf_gliederung.py (ohne Windows, ohne Tk)."""
import json
import os
import pathlib
import sys
import tempfile
import types

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import senf_anzeige as S  # noqa: E402
import senf_aufbau as A  # noqa: E402
import sm_einfuegen as M  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else f"\n{detail}\n")
    fails += (not ok)


OBEN, ENDE = M.rahmen()
MINUS_OBEN, MINUS_ENDE = M.rahmen("minus")
tmp = tempfile.mkdtemp()
IBL_N = 0


def ibl_ordner():
    global IBL_N
    IBL_N += 1
    p = os.path.join(tmp, f"IBL{IBL_N}")
    os.makedirs(p)
    return p


def frog(ordner, nr, stellung=(), gewoelbe=(), begriffe=(), seite="links"):
    acc = nr + "1"
    d = {"format": "ibl-abholer/1", "programm": "ibl-abholer 1.3.26", "accession_number": acc, "modul": "frog",
         "modul_name": "IB Lab FROG", "version": 1, "aktualisiert": "2026-12-22T10:00:00",
         "vorbefund": {"befundteil": [f"Fuß {seite}:"], "ergebnis_punkte": [b + " " + seite + "." for b in begriffe],
                       "hinweise_fuer_befunder": [], "nicht_zugeordnet": [],
                       "befundtext": {"frog": {"format": 1, "stellung": list(stellung), "gewoelbe": list(gewoelbe),
                                               "begriffe": [{"text": b, "seite": seite} for b in begriffe]}}},
         "quellen": [{"seiten": [seite]}]}
    with open(os.path.join(ordner, f"{acc}_frog.json"), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)


def ablage(nr, unters, titel, zeilen, v=1, befund="auffaellig", **extra):
    f = {"id": "f_1", "status": "fertig", "art": "Röntgen", "untersuchung": unters, "titel": titel, "befund": befund,
         "zeilen": []}
    d = {"v": v, "nr": nr, "status": "fertig", "zeit": "2026-12-22T10:00:00", "befund": befund, "zeilen": list(zeilen),
         "weitere_laufen": False, "eintraege": [f]}
    d.update(extra)
    return d


class Uhr:
    def __init__(self):
        self.t = 1_000_000.0

    def __call__(self):
        return self.t


class Api:
    """Fenster-Attrappe; einfuegen_vor mit Zeilennummer wie die echte (M.zeilen_anfang)."""

    def __init__(self):
        self.procs, self.wins, self.texte, self.aufrufe, self.verweigert = [], [], {}, 0, 0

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
        self.texte[edit] = M.ohne_marken(self.texte.get(edit, ""))
        return True, 1, ""

    def einfuegen_vor(self, edit, text, zeile, index=None):
        self.aufrufe += 1
        if self.verweigert:
            self.verweigert -= 1
            return False, "Text weicht ab"
        t = self.texte[edit]
        i = M.zeilen_anfang(t, index, zeile) if index is not None else t.rfind(zeile)
        if i < 0:
            return False, "Rahmen-Ende nicht gefunden"
        i = t.rfind("\n", 0, i) + 1
        self.texte[edit] = t[:i] + text.replace("\r\n", "\n") + "\n" + t[i:]
        return True, ""

    def einfuegen(self, edit, text):
        self.aufrufe += 1
        self.texte[edit] = self.texte.get(edit, "") + text.replace("\r\n", "\n")
        return True, ""


class Fenster:
    """Ein Wächter mit einem offenen Diktat."""

    def __init__(self, d, ibl=None, text="", rahmen="strich", wer="kp", merker=None):
        self.uhr, self.api, self.box, self.logs, self.warn = Uhr(), Api(), {"d": d}, [], []
        self.ibl = ibl or ibl_ordner()
        self.nr, self.wer = d["nr"], wer
        self.merker = merker or tempfile.mkdtemp(dir=tmp)
        cfg = types.SimpleNamespace(sm_senf=["kp", "rg"], sm_ibl=["kp", "rg"], senf_ordner="S", ibl_ablage=self.ibl,
                                    sm_schalter_ordner=os.path.join(tmp, "Bruecke"), sm_senf_rahmen=rahmen)
        self.w = M.Waechter(self.api, cfg, M.Merker(self.merker, None, jetzt=self.uhr), log=self.logs.append,
                            warnen=lambda nr, t: self.warn.append(t), jetzt=self.uhr,
                            lese_senf=lambda o, nr: ("da", self.box["d"]) if self.box["d"] and nr == self.nr else ("fehlt", None),
                            existiert=lambda p: p.endswith(M.SM_FREIGABE_DATEI))
        self.n = 100
        self.takte(1)
        self.auf(text)

    def auf(self, text, nr=None):
        nr = nr or self.nr
        self.n += 1
        cmd = (rf'"C:\casmed\SpeechExec4\CASSpeechMagic.exe" -p 451898 -d {nr[:8]} -n {nr[8:]} -u {self.wer} -h x '
               r'-nodevexpress -a i')
        self.api.procs = [(self.n, self.uhr.t - 1, cmd)]
        self.api.wins = [(self.n, self.n, f"CASOnline Diktat - Testpatient *** User: {self.wer}")]
        self.text = text

    def zu(self):
        self.api.procs, self.api.wins = [], []
        self.takte(4)

    def takte(self, n=14, s=0.5):
        for _ in range(n):
            self.uhr.t += s
            self.w.takt()
        return self

    @property
    def text(self):
        return self.api.texte[f"E{self.n}"]

    @text.setter
    def text(self, t):
        self.api.texte[f"E{self.n}"] = t


# ═════════ RH 64 (Zeilen wie in der Ablage der VM) ═════════
NR = "20991222064"
TITEL = {"lws": "Röntgen der LWS in 2 Ebenen", "bü": "Röntgen des Beckens", "fussl": "Röntgen des linken Fußes in 2 Ebenen"}
W1 = "⚠ Prüfen: RBfracture meldet Fraktur LWS"
W2 = ("⚠ Prüfen: Senf Geringer Hallux valgus links mit Lateralisation der Sesambeine – FROG Hallux-valgus-Winkel normal "
      "(li. 10°)")
RHO = ("Rho: Score 8/10 an der LWS (Osteopenie/-porose 98 %, Osteoporose 28 % in dieser Score-Gruppe); keine DEXA im Haus. "
       "Knochendichtemessung (DEXA) empfohlen.")
Z64 = [W1, W2,
       "RH 64 · lws · Befund: Geringe Retrolisthese L2 versus L3. Flachbogig rechtskonvexe Skoliose thoracolumbal. Gering "
       "degenerative Veränderungen mit kleinen Spondylophyten am thoracolumbalen Übergang sowie Spondylarthrosen der unteren LWS.",
       "RH 64 · lws · Ergebnis: Geringe Retrolisthese L2 versus L3. Flachbogig rechtskonvexe Skoliose. Spondylarthrosen der "
       "unteren LWS. Rho-Score 8/10, Abklärung mittels DEXA empfohlen.",
       "RH 64 · bü · Befund: Geringer Beckenschiefstand mit Tiefstand links (stehend). Geringe SI-Gelenksarthrosezeichen.",
       "RH 64 · bü · Ergebnis: Geringer Beckenschiefstand mit Tiefstand links.",
       "RH 64 · fussl · Befund: Beugefehlstellung der Kleinzehen. Kleiner plantarer Fersensporn links.",
       "RH 64 · fussl · Ergebnis: Beugefehlstellung der Kleinzehen.",
       "RH 64 · Vergleich: ohne Voraufnahme", RHO]
D64 = ablage(NR, "lws,bü,fussl", TITEL, Z64)
CALC = "Abgeflachtes Längsgewölbe mit einer Calcaneusneigung von 13°."
IBL64 = ibl_ordner()
frog(IBL64, NR, gewoelbe=[CALC], begriffe=["Pes planus"])
# kaiscribe-rho-immer-automatisch-n1 (Georg 31.12.2026, bis auf Widerruf): im SpeechMagic-Fenster der ganze Rho-Schlussbefund
# ganz am Ende statt der Kurzangabe im LWS-Ergebnis
# Wortlaut des Auftrags; die zwei ⚠-Zeilen stehen im vollen Wortlaut der VM (nie kürzen: Regel 6)
SOLL = f"""{W1}
{W2.replace("Senf ", "Vorschlag ", 1)}

Röntgen der LWS in 2 Ebenen:
Befund: Geringe Retrolisthese L2 versus L3. Flachbogig rechtskonvexe Skoliose thoracolumbal. Gering degenerative Veränderungen mit kleinen Spondylophyten am thoracolumbalen Übergang sowie Spondylarthrosen der unteren LWS.
Ergebnis:
1. Geringe Retrolisthese L2 versus L3.
2. Flachbogig rechtskonvexe Skoliose.
3. Spondylarthrosen der unteren LWS.

Röntgen des Beckens:
Befund: Geringer Beckenschiefstand mit Tiefstand links (stehend). Geringe SI-Gelenksarthrosezeichen.
Ergebnis:
1. Geringer Beckenschiefstand mit Tiefstand links.
2. Geringe SI-Gelenksarthrosezeichen.

Röntgen des linken Fußes in 2 Ebenen:
Befund: Abgeflachtes Längsgewölbe mit einer Calcaneusneigung von 13°. Beugefehlstellung der Kleinzehen. Kleiner plantarer Fersensporn links.
Ergebnis:
1. Pes planus links.
2. Beugefehlstellung der Kleinzehen.
3. Kleiner plantarer Fersensporn links.

{chr(10).join(M._ra.sm_block(8))}
——— ——— ———"""

for wer in ("kp", "rg"):
    f = Fenster(D64, IBL64, wer=wer).takte()
    check(f"A1 RH 64 ({wer}): Fenster = Soll des Auftrags, wörtlich, ohne oberen Strich", f.text.strip() == SOLL, f.text)
stand = f.text
f.takte(60, 1.0)
check("A2 … weitere Takte: nichts doppelt", f.text == stand, f.text)
f.zu()
f.takte(400, 1.0)
check("A3 Diktat zu mit unterem Strich → Warnung", len(f.warn) == 1, f.warn)
f.auf(stand)
f.takte(60, 1.0)
check("A4 Wiederöffnen (auch nach der Warnung): nichts doppelt", f.text == stand, f.text)
f.w.uebernehmen_anfordern()
f.takte(4)
check("A5 Übernehmen: nur der untere Strich weg", f.text.strip() == SOLL[:-len(ENDE)].strip(), f.text)
ohne = f.text
f.takte(60, 1.0)
check("A6 … danach nichts nachgelegt", f.text == ohne, f.text)
zust, feld = S.anzeige(D64)
check("A7 Vorschlags-Feld: gleiche Gliederung, ohne Strich, Rho einmal, keine Prozente",
      feld.count("Rho") == 1 and "%" not in feld and "\n\nRöntgen des Beckens:\n" in feld and "2. Geringe SI-Gelenks" in feld
      and "ohne Voraufnahme" not in feld and "RH 64" not in feld, feld)

# ═════════ Diktat und Vorschlag im selben Feld ═════════
DIKTAT = "Röntgen der LWS in 2 Ebenen:\nEigener Satz des Arztes.\n"
f = Fenster(D64, IBL64, text=DIKTAT).takte()
check("B1 Diktat steht schon da: unverändert, eine Leerzeile, dann der ganze Vorschlag", f.text.strip() == DIKTAT + "\n" + SOLL, f.text)
f = Fenster(D64, IBL64).takte()
f.text = "Vorher diktiert.\n" + f.text.rstrip("\n") + "\nNachher diktiert.\n"
t = f.text
f.takte(60, 1.0)
check("B2 Vorschlag zuerst, dann Diktat darüber und darunter: nichts angefasst", f.text == t, f.text)

# ═════════ spätere Fassung und spätes IB Lab ═════════
D_V2 = dict(D64, v=2, zeilen=Z64[:3] + [Z64[3]] + [Z64[4] + " Coxarthrose rechts."] + [Z64[5] + " Coxarthrose rechts."] + Z64[6:])
f = Fenster(D64, IBL64, text="Diktat.\n").takte()
f.text = "Mein Satz.\n" + f.text
f.box["d"] = D_V2
f.takte(60, 1.0)
z = f.text.split("\n")
i = z.index("Röntgen des Beckens:")
check("C1 neue Fassung: der neue Satz im Becken-Block, Punkt mit nächster Nummer, sonst nichts",
      z[i + 1:i + 8] == ["Befund: Geringer Beckenschiefstand mit Tiefstand links (stehend). Geringe SI-Gelenksarthrosezeichen.",
                         "Coxarthrose rechts.", "Ergebnis:", "1. Geringer Beckenschiefstand mit Tiefstand links.",
                         "2. Geringe SI-Gelenksarthrosezeichen.", "3. Coxarthrose rechts.", ""]
      and f.text.count("Pes planus") == 1 and f.text.startswith("Mein Satz.\nDiktat.\n") and f.text.count("Coxarthrose") == 2
      and f.text.count(ENDE) == 1 and OBEN not in f.text, f.text)
t = f.text
f.takte(60, 1.0)
check("C2 … und bleibt so", f.text == t, f.text)

spaet = ibl_ordner()
f = Fenster(D64, spaet, text="Diktat.\n").takte()
check("C3 ohne IB Lab: Fuß-Block ohne Pes planus", "Pes planus" not in f.text and "1. Beugefehlstellung" in f.text, f.text)
frog(spaet, NR, gewoelbe=[CALC], begriffe=["Pes planus"])
f.takte(60, 1.0)
z = f.text.split("\n")
i = z.index("Röntgen des linken Fußes in 2 Ebenen:")
check("C4 FROG kommt später: Sätze im Fuß-Block, kein eigener Block",
      z[i + 1:i + 8] == ["Befund: Beugefehlstellung der Kleinzehen. Kleiner plantarer Fersensporn links.", CALC, "Ergebnis:",
                         "1. Beugefehlstellung der Kleinzehen.", "2. Kleiner plantarer Fersensporn links.",
                         "3. Pes planus links.", ""] and f.text.rstrip().endswith("\n".join(M._ra.sm_block(8) + [ENDE])) and "IB Lab (" not in f.text, f.text)

f = Fenster(D64, IBL64).takte()
f.text = "Übernommen.\n" + M.ohne_marken(f.text)
f.box["d"] = D_V2
f.takte(60, 1.0)
check("C5 nach „Übernehmen“: Nachtrag als eigener Block unten, davor nur eine Leerzeile, kein oberer Strich",
      f.text.rstrip().endswith("\n\nRöntgen des Beckens:\nBefund: Coxarthrose rechts.\nErgebnis: Coxarthrose rechts.\n" + ENDE)
      and OBEN not in f.text and f.text.startswith("Übernommen.\n"), f.text)

f = Fenster(D64, IBL64).takte()
f.box["d"], f.api.verweigert = D_V2, 1
f.takte(60, 1.0)
check("C6 Stelle im Block passt nicht → Nachtrag vollständig unten, nichts verloren, nichts doppelt",
      f.text.count("Coxarthrose rechts.") == 2 and f.text.startswith("\n" * (len(f.text) - len(f.text.lstrip("\n"))) + SOLL), f.text)

W3 = "⚠ Prüfen: RBfracture meldet Fraktur Becken"
f = Fenster(D64, IBL64, text="Diktat.\n").takte()
f.box["d"] = dict(D64, v=2, zeilen=[W3] + Z64)
f.takte(60, 1.0)
check("C7 späte ⚠-Zeile: oben bei den ⚠-Zeilen, unter dem Diktat", f.text.startswith("Diktat.\n\n⚠") and
      f.text.index(W3) < f.text.index("Röntgen der LWS"), f.text)

# ═════════ alter Text mit oberem Strich, Rückfall minus ═════════
ALT = f"Diktat.\n{OBEN}\nRöntgen der LWS in 2 Ebenen:\nBefund: Alt.\n{ENDE}\nMehr.\n"
check("D1 alter Text mit oberem Strich wird erkannt und übernommen",
      M.hat_senf(ALT) and M.rahmen_bereich(ALT) == (2, 4) and M.ohne_marken(ALT) == "Diktat.\nRöntgen der LWS in 2 Ebenen:\nBefund: Alt.\nMehr.\n")
f = Fenster(D64, IBL64, text="Diktat.\n", rahmen="minus").takte()
check("D2 Rückfall minus: auch ohne oberen Strich", MINUS_OBEN not in f.text and OBEN not in f.text and
      f.text.rstrip().endswith(MINUS_ENDE), f.text)
check("D3 Anfang ohne oberen Strich: nur nachweislich eigene Zeilen, Diktat nie",
      M.rahmen_bereich(f"Diktat.\nA.\nB.\n{ENDE}\n", {"A.", "B."}) == (1, 3)
      and M.rahmen_bereich(f"A.\nDiktat.\nB.\n{ENDE}\n", {"A.", "B."}) == (2, 3)
      and M.rahmen_bereich(f"Diktat.\n{ENDE}\n") == (1, 1) and M.rahmen_bereich("Diktat.") is None)

# ═════════ eine Untersuchung: nur der obere Strich fehlt ═════════
SCH = ablage("20991222070", "schr", {"schr": "Röntgen der rechten Schulter in 2 Ebenen"},
             ["RH 70 · schr · unauffällig (ohne Voraufnahme)", "RH 70 · schr · Nebenbefund: Kleine Verkalkung rechts."])
alt_zeilen = M.senf_zeilen(SCH, True)[1]
f = Fenster(SCH, text="Diktat.\n").takte()
check("E1 Schulter unauffällig + Nebenbefund: Diktat, Leerzeile, Vorschlag, unterer Strich",
      f.text.strip().split("\n") == ["Diktat.", ""] + alt_zeilen and OBEN not in f.text and alt_zeilen[-1] == ENDE
      and "Kleine Verkalkung rechts." in f.text and "unauffällig" in f.text, f.text)
f.box["d"] = dict(SCH, v=2, zeilen=SCH["zeilen"] + ["RH 70 · schr · Nebenbefund: AC-Gelenksarthrose rechts."])
f.takte(60, 1.0)
check("E2 … Nachtrag vor den unteren Strich, kein oberer Strich, nichts doppelt",
      f.text.count("AC-Gelenksarthrose") == 1 and f.text.count("Verkalkung") == 1 and f.text.count(ENDE) == 1
      and OBEN not in f.text and f.text.startswith("Diktat.\n"), f.text)
t = f.text
f.auf("Anderer Patient.\n", nr="20991222071")
f.takte(20)
check("E3 anderer Patient: nichts eingefügt", f.text == "Anderer Patient.\n", f.text)

# ═════════ gemeinsamer Block mehrerer Röntgen-Untersuchungen (die VM fasst sie zusammen) ═════════
NRG = "20991222081"
GT = {"knie2": "Röntgen beider Kniegelenke in 2 Ebenen", "fuss2": "Röntgen beider Füße in 2 Ebenen"}
DG = ablage(NRG, "knie2,fuss2", GT, [
    "RH 81 · knie2,fuss2 · Befund: Geringe Gonarthrose links. Winkel an der Herstellergrenze (Hinweis: Messwert prüfen).",
    "RH 81 · knie2,fuss2 · Ergebnis: Geringe Gonarthrose links.", "RH 81 · Vergleich: ohne Voraufnahme"])
IBG = ibl_ordner()
frog(IBG, NRG, gewoelbe=[CALC], begriffe=["Pes planus"])
f = Fenster(DG, IBG).takte()
check("G1 gemeinsamer Block: FROG eingemischt, Ergebnis nummeriert, kein eigener Modul-Block, kein oberer Strich",
      "IB Lab" not in f.text and f.text.count("Pes planus links.") == 1 and f.text.count(CALC) == 1
      and "\n1. " in f.text and "\n2. " in f.text and OBEN not in f.text and f.text.count(ENDE) == 1
      and "Winkel an der Herstellergrenze" in f.text and "ohne Voraufnahme" not in f.text and ".." not in f.text, f.text)
f.box["d"] = dict(DG, v=2, zeilen=[DG["zeilen"][0] + " Kleiner Gelenkserguss rechts.", DG["zeilen"][1] + " Gelenkserguss rechts."]
                  + DG["zeilen"][2:])
f.takte(60, 1.0)
check("G2 … neue Fassung: der neue Satz je einmal, sonst nichts doppelt", f.text.count("Kleiner Gelenkserguss rechts.") == 1
      and f.text.count("Gelenkserguss rechts.") == 2, f.text)
check("G3 … Bestand nicht doppelt", f.text.count("Pes planus") == 1 and f.text.count(CALC) == 1 and f.text.count(ENDE) == 1
      and f.text.count("Herstellergrenze") == 1 and f.text.count("Gonarthrose") == 2, f.text)
DU = ablage(NRG, "knie2,fuss2", GT, ["RH 81 · knie2,fuss2 · unauffällig (ohne Voraufnahme)"], befund="unauffaellig")
f = Fenster(DU, IBG).takte()
check("G4 gemeinsam unauffällig + FROG: „Sonst unauffällig“, kein doppelter Punkt", "Sonst unauffällig." in f.text
      and f.text.count("Pes planus links.") == 1 and ".." not in f.text and "IB Lab" not in f.text, f.text)

# ═════════ Ergebnis-Punkte ═════════
P = A.ergebnis_punkte
check("F1 ein Punkt je Satz", P("Geringe Coxarthrose rechts. Fersensporn links.") == ["Geringe Coxarthrose rechts.", "Fersensporn links."])
check("F2 „Z. n.“, „V. a.“ nie zerrissen", P("Z. n. Osteosynthese rechts. V. a. Fraktur links.") ==
      ["Z. n. Osteosynthese rechts.", "V. a. Fraktur links."], P("Z. n. Osteosynthese rechts. V. a. Fraktur links."))
check("F3 Verdacht und Verneinung nie zerlegt (sonst schärfer)", len(P("Verdacht auf Fraktur, Infraktion der Basis links.")) == 1
      and len(P("Kein Hinweis auf Fraktur, Luxation.")) == 1)
check("F4 „geringe“ und Seite am Ende gelten evtl. für alle → bleibt zusammen", len(P("Geringe Spondylose, Osteochondrose.")) == 1
      and len(P("Coxarthrose, Fersensporn beidseits.")) == 1)
check("F5 fehlende Diagnose wörtlich, Verneintes nie", A.fehlende_diagnosen("Kein Fersensporn. Geringe Gonarthrose links.", ["Coxarthrose."])
      == ["Geringe Gonarthrose links."] and A.fehlende_diagnosen("Mäßige Coxarthrose rechts.", ["Coxarthrose rechts."]) == [])
check("F6 nur ein Punkt: ohne Nummer", A.ergebnis_zeilen(["X."]) == ["Ergebnis: X."])

print(f"\n{'ALLE GRÜN' if not fails else f'{fails} FEHLER'}")
sys.exit(1 if fails else 0)
