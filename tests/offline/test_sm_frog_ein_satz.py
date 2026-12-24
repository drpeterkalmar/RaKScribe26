"""senf-frog-diagnose-winkel-ein-satz-n1 (Peter 23.12.2026, RH 59): im Block „IB Lab (FROG):“ des SpeechMagic-Fensters steht
je Diagnose EIN Satz mit ihrem Winkel. Der fertige KaiScribe-Befund (Georg 17.11.2026), die ⚠-Zeilen und der gegliederte
Aufbau bei mehreren Untersuchungen bleiben gleich. Aufruf: python3 tests/offline/test_sm_frog_ein_satz.py (ohne Windows)."""
import contextlib
import io
import json
import os
import pathlib

HIER = pathlib.Path(__file__).resolve().parent
# Attrappen (Wächter, Fenster, Ablage) aus test_senf_gliederung.py – nur bis zum ersten Prüffall
quelle = (HIER / "test_senf_gliederung.py").read_text(encoding="utf-8")
g = {"__file__": str(HIER / "test_senf_gliederung.py"), "__name__": "attrappe"}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(quelle.split('for wer in ("kp", "rg"):')[0], "attrappe", "exec"), g)
Fenster, ablage, frog, ibl_ordner, M = g["Fenster"], g["ablage"], g["frog"], g["ibl_ordner"], g["M"]
import ibl_bausteine as B  # noqa: E402  (Pfad setzt die Attrappe)

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else f"\n{detail}\n")
    fails += (not ok)


NR = "20991223059"
ALT = ("Valgusstellung der Großzehe mit einem Hallux-valgus-Winkel von 31° bei vergrößertem Intermetatarsalwinkel I/II von 15°.")
BEGRIFFE = ["Mittelgradiger Hallux valgus", "Metatarsus primus varus"]
NEU = ["Mittelgradiger Hallux valgus links mit einem Hallux-valgus-Winkel von 31°.",
       "Metatarsus primus varus links mit einem Intermetatarsalwinkel I/II von 15°."]
SOLL = "IB Lab (FROG):\n" + "\n".join(NEU)
SOLL_ALT = "IB Lab (FROG):\n" + ALT + "\nMittelgradiger Hallux valgus links.\nMetatarsus primus varus links."


def ordner(saetze=NEU, stellung=(ALT,), begriffe=BEGRIFFE, gewoelbe=(), nr=NR):
    o = ibl_ordner()
    frog(o, nr, stellung=stellung, gewoelbe=gewoelbe, begriffe=begriffe)
    if saetze:
        p = os.path.join(o, f"{nr}1_frog.json")
        d = json.load(open(p, encoding="utf-8"))
        d["vorbefund"]["befundtext"]["frog"]["diagnosesaetze"] = list(saetze)
        json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False)
    return o


def senf(*zeilen, nr=NR):
    return ablage(nr, "fussl", {"fussl": "Röntgen des linken Fußes in 2 Ebenen"}, list(zeilen))


D = senf("RH 59 · fussl · Befund: Kleiner plantarer Fersensporn links.",
         "RH 59 · fussl · Ergebnis: Kleiner plantarer Fersensporn links.")
ORD, ORD_ALT = ordner(), ordner(saetze=None)

for wer in ("kp", "rg"):
    f = Fenster(D, ORD, wer=wer).takte()
    check(f"A1 RH 59 ({wer}): je Diagnose ein Satz mit Winkel, wörtlich", SOLL in f.text and ALT not in f.text, f.text)
    check(f"A2 ({wer}): nichts doppelt", all(f.text.count(x) == 1 for x in NEU + ["31°", "15°", "IB Lab (FROG)"]), f.text)
    t = f.text
    f.takte(120)
    check(f"A3 ({wer}): weitere Takte ändern nichts", f.text == t, f.text)
    f.zu()
    f.auf(t)
    f.takte(60)
    check(f"A4 ({wer}): Wiederöffnen ändert nichts", f.text == t, f.text)
    h = Fenster(D, ORD, text=t, wer=wer).takte(60)      # anderer PC, ohne Merker
    check(f"A5 ({wer}): anderer PC, Text schon da → nichts doppelt", all(h.text.count(x) == 1 for x in NEU), h.text)
    a = Fenster(D, ORD_ALT, wer=wer).takte()
    check(f"B1 ({wer}): Ablage ohne das neue Feld → Text wie bisher", SOLL_ALT in a.text, a.text)
    h = Fenster(D, ORD, text=a.text, wer=wer).takte(60)
    check(f"B2 ({wer}): alter Block schon im Text → kein zweiter in neuer Fassung", h.text == a.text, h.text)

# Senf nennt die Diagnose ohne Winkel als eigene Zeile: das ist kein alter FROG-Block
liste = M._ibl.ablage_lesen(ORD, NR) if hasattr(M._ibl, "ablage_lesen") else M.ibl_bausteine_lesen(ORD, NR)
check("B3 Diagnose ohne Winkel im Text → neue Sätze", M.ibl_zeilen(liste, "Mittelgradiger Hallux valgus links.")[0][1][1:] == NEU,
      M.ibl_zeilen(liste, "Mittelgradiger Hallux valgus links."))
check("B4 bisher=True (Abgleich, ⚠-Zeilen) → bisherige Sätze",
      M.ibl_zeilen(liste, bisher=True) == M.ibl_zeilen(M.ibl_bausteine_lesen(ORD_ALT, NR)), M.ibl_zeilen(liste, bisher=True))

# ⚠-Zeilen: Senf sagt etwas anderes als FROG – mit und ohne Feld dieselben Warnungen
W = senf("RH 59 · fussl · Befund: Kein Hallux valgus links.", "RH 59 · fussl · Ergebnis: Unauffälliger Fuß links.",
         "⚠ Prüfen: Senf Geringer Hallux valgus links – FROG mittelgradiger Hallux valgus (li. 31°)")
fn, fa = Fenster(W, ORD).takte(), Fenster(W, ORD_ALT).takte()
warn = [[z for z in x.text.split("\n") if z.startswith("⚠")] for x in (fn, fa)]
check("C1 ⚠-Zeilen gleich wie ohne das Feld", warn[0] == warn[1] and warn[0], warn)
check("C2 sonst nur der FROG-Block anders", fn.text.replace(SOLL, "") == fa.text.replace(SOLL_ALT, ""), fn.text + "\n--\n" + fa.text)

# mehrere Untersuchungen (befund-gliederung-mehrere-regionen-n1): Aufbau unverändert
G = g["D64"]
CALC = g["CALC"]
o1 = ordner(saetze=["Pes planus links mit einer Calcaneusneigung von 13°."], stellung=(), gewoelbe=(CALC,),
            begriffe=["Pes planus"], nr=G["nr"])
f = Fenster(G, o1).takte()
check("D1 RH 64 mit neuem Feld: gegliederter Text unverändert", f.text.strip() == g["SOLL"], f.text)

# fertiger KaiScribe-Befund (Georg 17.11.2026): alles, was er liest, ist mit und ohne Feld gleich
bn, ba = (B.aus_liste(M.ibl_bausteine_lesen(o, NR)) for o in (ORD, ORD_ALT))
check("E1 Feld kommt an", bn[0].befundtext.get("diagnosesaetze") == NEU, bn[0].befundtext)
check("E2 fertiger Befund: übrige Felder bitgleich",
      {k: v for k, v in bn[0].befundtext.items() if k != "diagnosesaetze"} == ba[0].befundtext, ba[0].befundtext)
check("E3 Markierung „auffällig“ gleich", B.auffaellige_zeilen(bn) == B.auffaellige_zeilen(ba), B.auffaellige_zeilen(bn))
if hasattr(B, "_frog_plan"):
    import inspect
    check("E4 der Textplan des fertigen Befunds liest das Feld nicht", "diagnosesaetze" not in inspect.getsource(B._frog_plan))

print("FEHLER:" if fails else "alle grün", fails or "")
raise SystemExit(1 if fails else 0)
