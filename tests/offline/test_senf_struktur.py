"""Gate senf-struktur-aufraeumen-n1 (Peter 01.12.2026, RaK Senf, Anlass RH 109): Senf-Struktur aufräumen. Soll-Bild in
SpeechMagic UND Senf-Feld: Titel je Untersuchung, Befund/(Nebenbefund)/Ergebnis, Leerzeile zwischen den Blöcken,
Sammelblock „IB Lab / Rho:“ mit jeder Abgleich-Zeile (⚠ Prüfen zuerst), „Vergleich: …“ einmal ganz am Ende, in
SpeechMagic eingerahmt. Kommt der Abgleich später (RH 109: 2 min), landen die Zeilen im Rahmen vor dem Vergleich.
Synthetischer RH-109-artiger Fall, keine Patientendaten.  Aufruf: python3 tests/offline/test_senf_struktur.py"""
import os
import pathlib
import sys
import tempfile
import types

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import senf_anzeige as S  # noqa: E402
import sm_einfuegen as M  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else detail)
    fails += (not ok)


R0, R1 = M.rahmen()
NR = "20261201009"
TITEL = {"lws": "Röntgen der LWS in 2 Ebenen", "bws": "Röntgen der BWS in 2 Ebenen", "bü": "Röntgen des Beckens"}
SENF = ["RH 9 · lws · Befund: Lumbalskoliose mit Osteochondrose; deutliche Osteopenie. Im Wesentlichen unverändert.",
        "RH 9 · lws · Ergebnis: Lumbalskoliose mit Osteochondrose bei Osteopenie, unverändert.",
        "RH 9 · bws · Befund: Verstärkte Kyphose mit Osteochondrose; deutliche Osteopenie, unverändert.",
        "RH 9 · bws · Ergebnis: Hyperkyphose der BWS bei Osteopenie, unverändert.",
        "RH 9 · bü · Befund: Schraubenosteosynthese Schenkelhals rechts, Coxarthrose links mäßig.",
        "RH 9 · bü · Ergebnis: Z. n. Schraubenosteosynthese rechts, Coxarthrose links.",
        "RH 9 · lws · Nebenbefund: Verkalkungen im rechten Oberbauch.",
        "RH 9 · Vergleich: Voraufnahme vor ca. 4,5 J"]
PRUEF = "⚠ Prüfen: RBfracture meldet Fraktur BWS"
RHO = "Rho: Score 9/10; keine DEXA im Haus."
FALL = {"id": "f_000000000009", "status": "fertig", "art": "Röntgen", "untersuchung": "lws,bws,bü", "titel": TITEL,
        "befund": "auffaellig", "zeilen": SENF}
ABGL = {"id": "a_000000000009", "status": "fertig", "art": "Abgleich", "befund": "", "zeilen": [PRUEF, RHO], "pruefen": True,
        "abgleich": [{"art": "zusatz", "modul": "hippo", "text": "IB Lab: HIPPO Vermehrte Überdachung rechts"},
                     {"art": "pruefen", "modul": "rbfracture", "text": PRUEF},
                     {"art": "zusatz", "modul": "rho", "text": RHO}]}


def ablage(v, mit_abgleich):
    # VM ≥ vm_senf 1.18.0: „⚠ Prüfen“ zuerst, dann Senf, dann Rho (Abgleich-Zeilen)
    zeilen = ([PRUEF] if mit_abgleich else []) + SENF + ([RHO] if mit_abgleich else [])
    return {"v": v, "nr": NR, "status": "fertig", "zeit": "2026-12-01T13:15:06", "befund": "auffaellig",
            "zeilen": zeilen, "weitere_laufen": False, "eintraege": [FALL] + ([ABGL] if mit_abgleich else [])}


SOLL_BLOECKE = ["Röntgen der LWS in 2 Ebenen:",
                "Befund: Lumbalskoliose mit Osteochondrose; deutliche Osteopenie. Im Wesentlichen unverändert.",
                "Nebenbefund: Verkalkungen im rechten Oberbauch.",
                "Ergebnis: Lumbalskoliose mit Osteochondrose bei Osteopenie, unverändert.",
                "",
                "Röntgen der BWS in 2 Ebenen:",
                "Befund: Verstärkte Kyphose mit Osteochondrose; deutliche Osteopenie, unverändert.",
                "Ergebnis: Hyperkyphose der BWS bei Osteopenie, unverändert.",
                "",
                "Röntgen des Beckens:",
                "Befund: Schraubenosteosynthese Schenkelhals rechts, Coxarthrose links mäßig.",
                "Ergebnis: Z. n. Schraubenosteosynthese rechts, Coxarthrose links."]
# kaiscribe-sm-becken-n1 (Peter 15.12.2026): im SpeechMagic-Rahmen keine Leerzeilen; HIPPO meldet eine Fehlstellung, die
# der Senf nicht nennt → ⚠-Prüfzeile im Sammelblock
HW = "⚠ Prüfen: HIPPO meldet vermehrte Überdachung rechts – im Senf nicht genannt"
SOLL_BLOECKE_SM = [x for x in SOLL_BLOECKE if x]
# senf-sm-ibl-block-doppelt-n1 (Peter 16.12.2026, RH 41): ⚠ ganz oben; keine „HIPPO meldet … im Senf nicht genannt“-Zeile,
# wenn der HIPPO-Satz im Block steht (SM_IBL bzw. „IB Lab: HIPPO …“) – HW gibt es nicht mehr
SOLL_SM = [R0, PRUEF] + SOLL_BLOECKE_SM + ["Rho:", RHO, "Vergleich: Voraufnahme vor ca. 4,5 J", R1]

z = M.senf_zeilen(ablage(2, True), True)
check("SpeechMagic = Soll-Bild RH 109: Rahmen, Titel, Leerzeilen, Nebenbefund vor Ergebnis, Sammelblock, Vergleich am Ende",
      z == ("fertig", SOLL_SM), "\n".join(z[1]))
check("… keine „[SENF]“-Marke vor den Zeilen, kein Kürzel-Kopf, Vergleich genau einmal",
      not any("[SENF" in x or " · " in x for x in z[1]) and sum(x.startswith("Vergleich") for x in z[1]) == 1)
check("… ohne SM_IBL kommt der IB-Lab-Zusatz in den Sammelblock (vor dem Vergleich)",
      M.senf_zeilen(ablage(2, True), False)[1][-5:-1] == ["IB Lab / Rho:", RHO, "IB Lab: HIPPO Vermehrte Überdachung "
                                                        "rechts", "Vergleich: Voraufnahme vor ca. 4,5 J"]
      and not any("nicht genannt" in x for x in M.senf_zeilen(ablage(2, True), False)[1]))
zu, t = S.anzeige(ablage(2, True))
f = t.split("\n")
check("Senf-Feld: dieselbe Gliederung (Titel, Leerzeilen, Sammelblock, Vergleich am Ende), ohne Rahmen",
      zu == "fertig" and f[0] == PRUEF and f[1] == "" and f[2] == "Röntgen der LWS in 2 Ebenen:" and f[6] == ""
      and f.count("") == 4
      and f[f.index("IB Lab / Rho:") + 1] == RHO and f[-1] == "RH 9 · Vergleich: Voraufnahme vor ca. 4,5 J"
      and "IB Lab: HIPPO Vermehrte Überdachung rechts" in f and "Senf————" not in t, t)
# Feld mit denselben Blöcken wie SpeechMagic (nur ohne Kürzel-Kopf-Kürzung): Zeilenzahl gleich
check("… Feld und SpeechMagic haben gleich viele Zeilen (+1 HIPPO-Zusatz und 4 Leerzeilen im Feld, ohne Rahmen)",
      len(f) == len(SOLL_SM) - 2 + 1 + 4, (len(f), len(SOLL_SM)))

# ── neue_zeilen: Leerzeilen zählen nie selbst ──
txt = "Diktat.\r\n" + "\r\n".join(SOLL_SM)
check("Wiederöffnen: alles da → nichts neu (Leerzeilen nie „neu“)", M.neue_zeilen(SOLL_SM, txt) == [])
check("Leerzeile geht nur mit, wenn die Zeile danach neu ist",
      M.neue_zeilen(["a", "", "b:", "c"], "a") == ["", "b:", "c"] and M.neue_zeilen(["a", "", "b"], "b") == ["a"])
nach = M.ohne_marken(txt)
check("Übernehmen: nur die zwei Rahmenzeilen weg, Leerzeilen/Titel bleiben",
      nach == "Diktat.\r\n" + "\r\n".join(SOLL_SM[1:-1]), nach)
check("Sammelblock-Titel / Vergleich erkannt", S.SAMMEL_TITEL.match("IB Lab / Rho:") and S.SAMMEL_TITEL.match("Vara:")
      and not S.SAMMEL_TITEL.match("Röntgen des Beckens:") and S.ist_vergleich("RH 9 · Vergleich: x")
      and not S.ist_vergleich("RH 9 · lws · Vergleich: x") and S.ist_zusatz("RH 9 · IB Lab: KL 3")
      and not S.ist_zusatz("RH 9 · lws · IB Lab: x"))
check("Anker für Nachzügler: Vergleich im Rahmen (davor Leerzeile?), sonst die Endzeile",
      M.nachtrag_anker(f"x\n{R0}\nA:\nB\n\nVergleich: v\n{R1}", R1) == ("Vergleich: v", True)
      and M.nachtrag_anker(f"Vergleich: alt\n{R0}\nA:\nB\n{R1}", R1) == (R1, False))


# ── Abgleich kommt 2 min später (RH 109) → Sammelblock VOR den Vergleich, Leerzeile nur einmal ──
class Uhr:
    def __init__(self):
        self.t = 1_000_000.0

    def __call__(self):
        return self.t


class Api:
    def __init__(self, uhr):
        self.uhr, self.procs, self.wins, self.texte, self.mikro = uhr, [], [], {}, "frei"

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
        return self.mikro

    def pegel(self):
        return 0.0, 1

    def marken_entfernen(self, edit, marken):
        t = self.texte.get(edit, "")
        n = sum(t.count(m) for m in M.RAHMEN_ZEILEN)
        self.texte[edit] = M.ohne_marken(t)
        return True, n, ""

    def einfuegen_vor(self, edit, text, zeile):
        t = self.texte.get(edit, "")
        i = t.rfind(zeile)
        if i < 0:
            return False, "nicht gefunden"
        i = max(t.rfind("\r", 0, i), t.rfind("\n", 0, i)) + 1
        self.texte[edit] = t[:i] + text.replace("\r\n", "\n") + "\n" + t[i:]
        return True, ""

    def einfuegen(self, edit, text):
        self.texte[edit] = self.texte.get(edit, "") + text.replace("\r\n", "\n")
        return True, ""


CMD = r'"C:\casmed\SpeechExec4\CASSpeechMagic.exe" -p 451898 -d 20261201 -n 9 -u kp -h x -nodevexpress -a i'
tmp = tempfile.mkdtemp()
uhr = Uhr()
api = Api(uhr)
box = {"d": ablage(1, False)}
cfg = types.SimpleNamespace(sm_senf=["kp"], sm_ibl=["kp"], senf_ordner="S", ibl_ablage=os.path.join(tmp, "IBL"),
                            sm_schalter_ordner=os.path.join(tmp, "Bruecke"))
logs = []
w = M.Waechter(api, cfg, M.Merker(tempfile.mkdtemp(), None, jetzt=uhr), log=logs.append, warnen=lambda nr, t: None,
               jetzt=uhr, lese_senf=lambda o, nr: ("da", box["d"]),
               existiert=lambda p: p.endswith(M.SM_FREIGABE_DATEI))


def takte(n, s=0.5):
    for _ in range(n):
        uhr.t += s
        w.takt()


takte(1)
api.procs.append((7, uhr.t - 1, CMD))
api.wins.append((100, 7, "CASOnline Diktat - Testpatient *** User: kp"))
api.texte["E100"] = "Diktat vom Arzt."
takte(6)
t1 = api.texte["E100"].split("\n")
check("v1 (Senf ohne Abgleich): Blöcke, Vergleich direkt darunter (keine Leerzeile), Rahmen",
      t1 == ["Diktat vom Arzt.", R0] + SOLL_BLOECKE_SM + ["Vergleich: Voraufnahme vor ca. 4,5 J", R1], t1)
box["d"] = ablage(2, True)
takte(40, 1.0)
t2 = api.texte["E100"].split("\n")
# senf-struktur-vorrang-n1 (RH 44): hier liefert SM_IBL keinen HIPPO-Satz (keine IB-Lab-Ablage) → die HIPPO-Zeile bleibt
# im Sammelblock (bis 3.33.13 fiel sie bei SM_IBL immer weg, der Rahmen zeigte dann nichts von IB Lab)
# senf-sm-ibl-block-doppelt-n1: der späte ⚠ kommt ganz oben in den stehenden Rahmen, der Rest vor den Vergleich
SOLL_SM_V2 = [R0, PRUEF] + SOLL_BLOECKE_SM + ["IB Lab / Rho:", RHO, "IB Lab: HIPPO Vermehrte Überdachung rechts"] \
    + SOLL_SM[-2:]
check("v2 (Abgleich 2 min später): ⚠ ganz oben, „IB Lab / Rho:“ + Rho (+ IB Lab ohne SM_IBL-Satz) VOR dem Vergleich "
      "= Soll-Bild", t2 == ["Diktat vom Arzt."] + SOLL_SM_V2, "\n".join(t2))
check("… nie ein zweiter Rahmen, nichts doppelt", t2.count(R0) == 1 and t2.count(PRUEF) == 1, t2)
takte(40, 1.0)
check("… weitere Takte fügen nichts mehr ein", api.texte["E100"].split("\n") == t2)

print(f"\n{'ALLE GRÜN' if not fails else f'{fails} FEHLER'}")
sys.exit(1 if fails else 0)
