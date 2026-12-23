"""Gate senf-sm-ibl-block-doppelt-n1 (Peter 16.12.2026, SpeechMagic-Fenster kp): Soll-Fälle, maskiert (Diktatnummern
synthetisch, keine Namen; die medizinischen Sätze wörtlich wie im SM-Fenster bzw. aus dem HIPPO-Baustein).

 A  RH 41 (lws + bü, Senf unauffällig, HIPPO 1 mm Beckenschiefstand / 3 mm Beinlängendifferenz): die HIPPO-Sätze standen
    im Block „IB Lab (HIPPO):“ UND als „⚠Prüfen: HIPPO meldet geringer …“ unter einer leeren Überschrift „IB Lab:“ →
    unter der Ergebnis-Schwelle 10 mm (ris-mods ibl/hippo_ergebnis.ERGEBNIS_AB_MM) weder Block-Zeile noch ⚠.
 B  wie A, aber echte HIPPO-Auffälligkeit (Beckenschiefstand 12 mm): Satz im Block unter „Röntgen des Beckens:“, KEINE
    zusätzliche „im Senf nicht genannt“-Zeile (steht schon im Block); die 3-mm-Beinlängendifferenz fällt weg.
 C  RH 87 (bü, Vorrang hat die Senf-Sätze zum Becken gestrichen, Nachtrag Peter 16.12. „der Titel fehlt“): ⚠ oben,
    dann „Röntgen des Beckens:“, darunter „IB Lab (HIPPO):“ + Sätze, Vergleich bei der Untersuchung.
 D  IB-Lab-Block ohne Abweichung (FROG Hallux valgus, Senf nennt ihn): Block unter dem Fuß-Titel, kein ⚠.
 E  Grammatik: verbleibende „nicht genannt“-Zeile (Satz steht nirgends im Block) mit Originalsätzen –
    „⚠ Prüfen: HIPPO – Beckenschiefstand von 12 mm, rechts tieferstehend. – im Senf nicht genannt“.
 F  IB Lab kommt erst nach dem Senf: Block unter SEINE Untersuchung (Becken vor LWS), nicht ans Ende.
 G  KaiScribe-Senf-Feld: ⚠ oben, keine leere Überschrift „IB Lab:“.
Aufruf: python3 tests/offline/test_sm_ibl_block_doppelt.py"""
import json, os, pathlib, sys, tempfile, types

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import senf_anzeige as S  # noqa: E402
import sm_einfuegen as M  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else f"\n{detail}\n")
    fails += (not ok)


R0, R1 = M.rahmen()
tmp = tempfile.mkdtemp()
ABL = os.path.join(tmp, "IBL-Vorbefunde")
os.makedirs(ABL)


def ibl_ablegen(nr, modul, befundteil, ergebnis, befundtext=None, seiten=("rechts", "links")):
    acc = nr + "1"
    v = {"befundteil": list(befundteil), "ergebnis_punkte": list(ergebnis), "hinweise_fuer_befunder": [],
         "nicht_zugeordnet": []}
    if befundtext:
        v["befundtext"] = {modul: befundtext}
    d = {"format": "ibl-abholer/1", "programm": "ibl-abholer 1.3.26", "accession_number": acc, "modul": modul,
         "modul_name": f"IB Lab {modul.upper()}", "version": 1, "aktualisiert": "2026-12-16T10:00:00", "vorbefund": v,
         "quellen": [{"seiten": list(seiten)}]}
    with open(os.path.join(ABL, f"{acc}_{modul}.json"), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)


def ablage(nr, befund, zeilen, faelle, abgleich=None, **extra):
    d = {"v": 2, "nr": nr, "status": "fertig", "zeit": "2026-12-16T10:00:00", "befund": befund, "zeilen": list(zeilen),
         "weitere_laufen": False, "eintraege": list(faelle) + ([abgleich] if abgleich else [])}
    d.update(extra)
    return d


def fall(nr, unters, titel, befund):
    return {"id": f"f_{nr}", "status": "fertig", "art": "Röntgen", "untersuchung": unters, "titel": titel,
            "befund": befund, "zeilen": []}


class Uhr:
    def __init__(self):
        self.t = 1_000_000.0

    def __call__(self):
        return self.t


class Api:
    def __init__(self):
        self.procs, self.wins, self.texte, self.aufrufe, self.mikro = [], [], {}, [], "frei"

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
        self.texte[edit] = M.ohne_marken(self.texte.get(edit, ""))
        return True, 2, ""

    def einfuegen_vor(self, edit, text, zeile, index=None):
        self.aufrufe.append(("vor", text, zeile))
        t = self.texte.get(edit, "")
        i = t.rfind(zeile) if index is None else M.zeilen_anfang(t, index, zeile)
        if i < 0:
            return False, "Rahmen-Ende nicht gefunden"
        i = max(t.rfind("\r", 0, i), t.rfind("\n", 0, i)) + 1
        self.texte[edit] = t[:i] + text.replace("\r\n", "\n") + "\n" + t[i:]
        return True, ""

    def einfuegen(self, edit, text):
        self.aufrufe.append(("ende", text))
        self.texte[edit] = self.texte.get(edit, "") + text.replace("\r\n", "\n")
        return True, ""


def waechter(senf):
    uhr = Uhr()
    api = Api()
    cfg = types.SimpleNamespace(sm_senf=["kp"], sm_ibl=["kp"], senf_ordner="S", ibl_ablage=ABL,
                                sm_schalter_ordner=os.path.join(tmp, "Bruecke"))
    box = {"d": senf}
    lese = lambda o, nr: ("da", box["d"]) if box["d"] is not None else ("fehlt", None)  # noqa: E731
    ex = lambda p: p.endswith(M.SM_FREIGABE_DATEI)  # noqa: E731
    w = M.Waechter(api, cfg, M.Merker(tempfile.mkdtemp(dir=tmp), None, jetzt=uhr), log=lambda *_: None,
                   warnen=lambda nr, t: None, jetzt=uhr, lese_senf=lese, existiert=ex)
    return w, api, uhr


def oeffnen(api, uhr, nr, text="Diktat.\n"):
    cmd = (rf'"C:\casmed\SpeechExec4\CASSpeechMagic.exe" -p 451898 -d {nr[:8]} -n {nr[8:]} -u kp '
           r'-h wnd_cas1frmtWarteListe_port_9201 -nodevexpress -a i')
    api.procs.append((7, uhr.t - 1, cmd))
    api.wins.append((100, 7, "CASOnline Diktat - Testpatient *** User: kp"))
    api.texte["E100"] = text


def takte(w, uhr, n=10, s=0.5):
    for _ in range(n):
        uhr.t += s
        w.takt()


def fenster(senf, nr):
    w, api, uhr = waechter(senf)
    takte(w, uhr, 1)
    oeffnen(api, uhr, nr)
    takte(w, uhr, 12)
    return api.texte["E100"].split("\n"), api


TITEL_41 = {"lws": "Röntgen der LWS in 2 Ebenen", "bü": "Röntgen des Beckens"}
LWS_U, BUE_U = "Röntgen der LWS in 2 Ebenen: unauffällig", "Röntgen des Beckens: unauffällig"

# ───────────────────────── A: RH 41 (Bagatellen) ─────────────────────────
NR_A = "20991216041"
SAETZE_A = ["Geringer Beckenschiefstand von 1 mm, rechts tieferstehend.", "Beinlängendifferenz von 3 mm, links länger."]
ibl_ablegen(NR_A, "hippo", ["Becken a.p.:"], [], befundtext={"format": 1, "saetze": SAETZE_A, "ergebnis": ""})
SENF_A = ablage(NR_A, "unauffaellig", ["RH 41 · lws,bü · unauffällig"],
                [fall("041", "lws,bü", TITEL_41, "unauffaellig")])
check("A0 Bagatelle erkannt: HIPPO < 10 mm ja, 10 mm nein, anderes Modul nie",
      S.ibl_bagatelle("hippo", SAETZE_A[0]) and S.ibl_bagatelle("hippo", SAETZE_A[1])
      and not S.ibl_bagatelle("hippo", "Beckenschiefstand von 10 mm, rechts tieferstehend.")
      and not S.ibl_bagatelle("lama", SAETZE_A[1]) and not S.ibl_bagatelle("hippo", "Der LCE-Winkel beträgt rechts 24°."))
check("A1 HIPPO nur mit Bagatellen → kein SM_IBL-Block",
      M.ibl_zeilen(M.ibl_bausteine_lesen(ABL, NR_A)) == [], M.ibl_zeilen(M.ibl_bausteine_lesen(ABL, NR_A)))
t, _ = fenster(SENF_A, NR_A)
# befund-gliederung-mehrere-regionen-n1 (Peter 22.12.2026): mehrere Untersuchungen = Leerzeile dazwischen, IB Lab in Befund/Ergebnis
SOLL_A = ["Diktat.", "", LWS_U, "", BUE_U, R1]
check("A2 SpeechMagic-Fenster RH 41 = Soll: nur die zwei Titel, kein HIPPO-Block, kein ⚠, keine leere Überschrift",
      t == SOLL_A, "\n".join(t))
check("A3 … abgleich_klar mit den Original-SM_IBL-Texten: kein „meldet“-⚠ für 1 mm / 3 mm",
      not any(z.startswith("⚠") for z in S.abgleich_klar([], SENF_A, {"hippo": [x.rstrip(".") for x in SAETZE_A]})))

# ───────────────────────── B: echte HIPPO-Auffälligkeit ≥ 10 mm ─────────────────────────
NR_B = "20991216042"
SAETZE_B = ["Beckenschiefstand von 12 mm, rechts tieferstehend.", "Beinlängendifferenz von 3 mm, links länger."]
ibl_ablegen(NR_B, "hippo", ["Becken a.p.:"], ["Beckenschiefstand von 12 mm, rechts tieferstehend."],
            befundtext={"format": 1, "saetze": SAETZE_B, "ergebnis": "",
                        "ergebnis_becken": ["Beckenschiefstand von 12 mm, rechts tieferstehend."]})
SENF_B = dict(SENF_A, nr=NR_B)
t, _ = fenster(SENF_B, NR_B)
SOLL_B = ["Diktat.", "", LWS_U, "", "Röntgen des Beckens:", "Befund: " + SAETZE_B[0] + " Sonst unauffällig.",
          "Ergebnis: " + SAETZE_B[0], R1]
check("B1 HIPPO 12 mm: Satz in Befund und Ergebnis des Beckens, 3 mm fällt weg, KEIN zusätzliches ⚠",
      t == SOLL_B, "\n".join(t))
check("B2 … nichts doppelt: der 12-mm-Satz je einmal in Befund und Ergebnis, keine „nicht genannt“-Zeile",
      sum(SAETZE_B[0].rstrip(".") in z for z in t) == 2 and not any("nicht genannt" in z for z in t), t)

# ───────────────────────── C: RH 87 Becken, Titel fehlte ─────────────────────────
NR_C = "20991216087"
SAETZE_C = ["Der LCE-Winkel beträgt rechts 21°.", "Geringer Beckenschiefstand von 4 mm, links tieferstehend."]
ibl_ablegen(NR_C, "hippo", ["Becken a.p.:"], ["Grenzwertige Überdachung des rechten Hüftkopfes."],
            befundtext={"format": 1, "saetze": SAETZE_C, "ergebnis": "Grenzwertige Überdachung des rechten Hüftkopfes"})
SENF_C = ablage(NR_C, "auffaellig", ["(Senf zu HIPPO: unauffällig)", "RH 87 · Vergleich: Voraufnahme vor 2 J"],
                [fall("087", "bü", {"bü": "Röntgen des Beckens"}, "unauffaellig")],
                {"id": "a_087", "status": "fertig", "art": "Abgleich", "befund": "", "zeilen": [],
                 "abgleich": [{"art": "zusatz", "modul": "hippo",
                               "text": "IB Lab: HIPPO Grenzwertige Überdachung des rechten Hüftkopfes"},
                              {"art": "klammer", "modul": "hippo", "text": "Senf: unauffällig"}]},
                senf_original=["RH 87 · bü · unauffällig (Vergleich: Voraufnahme vor 2 J)"])
t, api_c = fenster(SENF_C, NR_C)
SOLL_C = ["Diktat.", "", "⚠ Prüfen: Vorschlag unauffällig – HIPPO grenzwertige Überdachung des rechten Hüftkopfes",
          "Röntgen des Beckens:", "IB Lab (HIPPO):", SAETZE_C[0], "Grenzwertige Überdachung des rechten Hüftkopfes.",
          "Vergleich: Voraufnahme vor 2 J", R1]
check("C1 SpeechMagic-Fenster RH 87 = Soll: ⚠ oben, Titel „Röntgen des Beckens:“, HIPPO darunter, Vergleich zuletzt",
      t == SOLL_C, "\n".join(t))
check("C2 … in EINEM Einfügen", len(api_c.aufrufe) == 1, api_c.aufrufe)
st, zc = M.senf_zeilen(SENF_C, True, ibl_module={"hippo"},
                       ibl_texte={"hippo": [SAETZE_C[0], "Grenzwertige Überdachung des rechten Hüftkopfes."]})
check("C3 senf_zeilen allein: Titel steht auch ohne eigene Senf-Zeile („titel_leer“), nur wenn SM_IBL darunter einfügt",
      zc == [SOLL_C[2], "Röntgen des Beckens:", "Vergleich: Voraufnahme vor 2 J", R1]
      and "Röntgen des Beckens:" not in M.senf_zeilen(SENF_C, False)[1], (zc, M.senf_zeilen(SENF_C, False)))

# ───────────────────────── D: IB Lab ohne Abweichung ─────────────────────────
NR_D = "20991216011"
FROG_BT = {"format": 1, "stellung": ["Valgusstellung der Großzehe mit einem Hallux-valgus-Winkel von 24°."],
           "gewoelbe": [], "begriffe": [{"text": "Hallux valgus", "seite": "rechts"}]}
ibl_ablegen(NR_D, "frog", ["Fuß rechts:"], ["Hallux valgus rechts."], befundtext=FROG_BT, seiten=("rechts",))
SENF_D = ablage(NR_D, "auffaellig", ["RH 11 · fussr · Befund: Hallux valgus rechts.", "RH 11 · fussr · Ergebnis: Hallux "
                                     "valgus rechts.", "RH 11 · Vergleich: ohne Voraufnahme"],
                [fall("011", "fussr", {"fussr": "Röntgen des rechten Fußes in 2 Ebenen"}, "auffaellig")])
t, _ = fenster(SENF_D, NR_D)
SOLL_D = ["Diktat.", "", "Röntgen des rechten Fußes in 2 Ebenen:", "Befund: Hallux valgus rechts.",
          "Ergebnis: Hallux valgus rechts.", "IB Lab (FROG):", FROG_BT["stellung"][0], "Hallux valgus rechts.",
          "Vergleich: ohne Voraufnahme", R1]
check("D1 IB Lab = Senf (Hallux valgus): FROG-Block unter dem Fuß, kein ⚠, keine Sammel-Überschrift",
      t == SOLL_D, "\n".join(t))

# ───────────────────────── E: Grammatik der verbleibenden „nicht genannt“-Zeile ─────────────────────────
SENF_E = ablage("20991216043", "auffaellig", ["RH 43 · bü · Befund: Geringe Coxarthrose rechts."],
                [fall("043", "bü", {"bü": "Röntgen des Beckens"}, "auffaellig")],
                zeilen_feld=["RH 43 · bü · Befund: Geringe Coxarthrose rechts.",
                             "IB Lab: HIPPO Beckenschiefstand von 12 mm, rechts tieferstehend."])
ze = S.abgleich_klar(SENF_E["zeilen"], SENF_E)
check("E1 Satz steht nirgends im Block → ⚠ mit Originalsatz, kein verbogener Kasus",
      ze[-1] == "⚠ Prüfen: HIPPO – Beckenschiefstand von 12 mm, rechts tieferstehend. – im Vorschlag nicht genannt"
      and not any("meldet" in z for z in ze), ze)
ze2 = S.abgleich_klar(SENF_E["zeilen"] + ["IB Lab: HIPPO Beckenschiefstand von 12 mm, rechts tieferstehend."], SENF_E)
check("E2 … steht er als „IB Lab: HIPPO …“-Zeile im Block → keine ⚠-Zeile", not any("⚠" in z for z in ze2), ze2)

# ───────────────────────── F: IB Lab kommt nach dem Senf ─────────────────────────
NR_F = "20991216044"
SENF_F = ablage(NR_F, "auffaellig", ["RH 44 · bü · Befund: Coxarthrose rechts.", "RH 44 · lws · Befund: Osteochondrose.",
                                     "RH 44 · Vergleich: ohne Voraufnahme"],
                [fall("044", "bü,lws", {"bü": "Röntgen des Beckens", "lws": "Röntgen der LWS in 2 Ebenen"}, "auffaellig")])
w, api, uhr = waechter(SENF_F)
takte(w, uhr, 1)
oeffnen(api, uhr, NR_F)
takte(w, uhr, 12)
t1 = api.texte["E100"].split("\n")
ibl_ablegen(NR_F, "hippo", ["Becken a.p.:"], ["Beckenschiefstand von 15 mm, links tieferstehend."],
            befundtext={"format": 1, "saetze": ["Beckenschiefstand von 15 mm, links tieferstehend."], "ergebnis": ""})
takte(w, uhr, 40, 1.0)
t2 = api.texte["E100"].split("\n")
SOLL_F = ["Diktat.", "", "Röntgen des Beckens:", "Befund: Coxarthrose rechts.",
          "Beckenschiefstand von 15 mm, links tieferstehend.", "", "Röntgen der LWS in 2 Ebenen:", "Befund: Osteochondrose.", R1]
check("F1 später HIPPO-Satz: unter „Röntgen des Beckens“, vor dem LWS-Block (nicht ans Ende)",
      R0 not in t1 and R1 in t1 and t2 == SOLL_F, "\n".join(t2))

# ───────────────────────── G: KaiScribe-Senf-Feld ─────────────────────────
G = ablage("20991216045", "auffaellig", ["⚠ Prüfen: Seite IB Lab", "RH 45 · lws · Osteochondrose"],
           [fall("045", "lws", {"lws": "Röntgen der LWS in 2 Ebenen"}, "auffaellig")])
zg, tg = S.anzeige(G)
check("G1 Senf-Feld: ⚠ ganz oben, keine leere Überschrift „IB Lab:“",
      tg.split("\n")[0] == "⚠ Prüfen: Seite IB Lab" and "IB Lab:" not in tg.split("\n"), tg)
check("G2 Sammelblock-Überschrift nur mit Inhalt", S.gliederung(G, ["⚠ x", "RH 1 · lws · y"])[0] == ("warnung", "⚠ x")
      and not any(a == "sammel" for a, _ in S.gliederung(G, ["⚠ x", "RH 1 · lws · y"])))

print(f"\n{'ALLE GRÜN' if not fails else f'{fails} FEHLER'}")
sys.exit(1 if fails else 0)
