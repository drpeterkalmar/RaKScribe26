"""Gate senf-becken-ibl-mischen-n1 (Peter 16.12.2026 RH 104 Becken „Senf und IBL-Befund noch besser zusammen mischen“,
Nachtrag 17.12.2026 RH 34 Knie): die VM (ris-mods opus_senf senf_abgleich ≥ 1.16.0, IBL_MISCHEN) schreibt HIPPO/KOALA in
den Senf-Text und meldet sie im Ablage-Feld „ibl_gemischt“. KaiScribe setzt dafür KEINEN eigenen „IB Lab (X):“-Block und
keine „im Senf nicht genannt“-Zeile; läuft der Senf noch, wartet SM_IBL für HIPPO/KOALA (höchstens IBL_SENF_WARTEN_S).
Maskiert (synthetische Nummern, keine Namen).

 M1  RH 34 (knier,patdef1, Senf „unauffällig“, KOALA KL 2): EIN Satz „Geringgradige Gonarthrose rechts (KL 2).“ + EINE
     ⚠-Zeile oben, kein KOALA-Block, kein „sonst unauffällig“, kein „(Senf zu …)“.
 M2  HIPPO gemischt: kein „IB Lab (HIPPO):“-Block; läuft der Senf beim Öffnen noch, wartet SM_IBL (≤ IBL_SENF_WARTEN_S).
 M3  Alte VM (kein ibl_gemischt): HIPPO-Block wie bisher.
 M4  HIPPO gemischt: abgleich_klar ohne „im Senf nicht genannt“; Senf-Feld zeigt ⚠ oben und den gemischten Text.
 M5  Keine Senf-Ablage: SM_IBL wartet nicht.
Aufruf: python3 tests/offline/test_senf_becken_ibl_mischen.py"""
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

    def einfuegen_vor(self, edit, text, zeile):
        self.aufrufe.append(("vor", text, zeile))
        t = self.texte.get(edit, "")
        i = t.rfind(zeile)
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



TITEL_34 = {"knier": "Röntgen des rechten Kniegelenks in 2 Ebenen", "patdef1": "Defileeaufnahmen der Patella in 30°, 60° und 90°"}
WARN_34 = "⚠ Senf unauffällig – KOALA: Geringgradige Gonarthrose rechts (KL 2) – bitte prüfen"
KL_34 = "Geringgradige Gonarthrose rechts (KL 2)."


def senf_34(nr, gemischt=True):
    if gemischt:
        zeilen = [WARN_34, f"RH 34 · knier,patdef1 · {KL_34}", "RH 34 · Vergleich: Voraufnahme vor 11 J"]
        a = {"id": "a_034", "status": "fertig", "art": "Abgleich", "befund": "", "zeilen": [WARN_34], "pruefen": True,
             "abgleich": [{"art": "pruefen", "modul": "koala", "text": WARN_34}],
             "vorrang": {"zeilen": zeilen[1:], "feld": zeilen[1:], "gemischt": ["koala"]}}
        return ablage(nr, "auffaellig", zeilen, [fall("034", "knier,patdef1", TITEL_34, "unauffaellig")], a,
                      zeilen_feld=list(zeilen), ibl_gemischt=["koala"], senf_befund="unauffaellig",
                      senf_original=["RH 34 · knier,patdef1 · unauffällig (Vergleich: Voraufnahme vor 11 J)"])
    zeilen = ["RH 34 · knier,patdef1 · sonst unauffällig", "(Senf zu KOALA: unauffällig)"]
    a = {"id": "a_034", "status": "fertig", "art": "Abgleich", "befund": "", "zeilen": [],
         "abgleich": [{"art": "zusatz", "modul": "koala", "text": "IB Lab: KL 2"},
                      {"art": "klammer", "modul": "koala", "text": "Senf: unauffällig"}]}
    return ablage(nr, "auffaellig", zeilen, [fall("034", "knier,patdef1", TITEL_34, "unauffaellig")], a,
                  senf_befund="unauffaellig",
                  zeilen_feld=["RH 34 · knier,patdef1 · sonst unauffällig",
                               "IB Lab: KOALA Geringgradige Gonarthrose (Kellgren-Lawrence-Grad 2). (Senf: unauffällig)"],
                  senf_original=["RH 34 · knier,patdef1 · unauffällig (Vergleich: Voraufnahme vor 11 J)"])


KOALA_ERG = ["Geringgradige Gonarthrose (Kellgren-Lawrence-Grad 2)."]
# KOALA-Baustein RH 34 (17.12.2026), maskiert: nur Befund-/Ergebnisteil, Messwerte und Aufnahme-Art, keine UIDs/Patient
KOALA_34 = json.loads(r'''{"vorbefund": {"befundteil": ["Kellgren-Lawrence-Grad 2 (IB Lab KOALA).", "Minimale Gelenkspaltweite medial 3,8 mm (IB Lab KOALA).", "Minimale Gelenkspaltweite lateral 5 mm (IB Lab KOALA).", "Gelenkspaltverschmälerung (OARSI-Grad) 1 (IB Lab KOALA).", "Subchondrale Sklerose (OARSI-Grad) 1 (IB Lab KOALA).", "Osteophyten (OARSI-Grad) 2 (IB Lab KOALA)."], "ergebnis_punkte": ["Geringgradige Gonarthrose (Kellgren-Lawrence-Grad 2)."], "hinweise_fuer_befunder": ["IB Lab KOALA: Seite fehlt im SR – ohne Seite übernommen, bitte Seite am Bild prüfen."], "nicht_zugeordnet": [], "messwerte": [{"modul": "koala", "schluessel": "kl_grad", "name": "Kellgren-Lawrence-Grad", "seite": "", "anzeige": "2", "vergleich": "2", "einheit": "1", "region": "Knie", "projektion": "", "zusatz": {}, "aufnahme": 1, "sicher": true, "regeln": true}, {"modul": "koala", "schluessel": "gelenkspalt_min_medial", "name": "Minimale Gelenkspaltweite medial", "seite": "", "anzeige": "3,8 mm", "vergleich": "3.8", "einheit": "mm", "region": "Knie", "projektion": "", "zusatz": {"kompartiment": "Medial compartment of knee"}, "aufnahme": 1, "sicher": true, "regeln": true}, {"modul": "koala", "schluessel": "gelenkspalt_min_lateral", "name": "Minimale Gelenkspaltweite lateral", "seite": "", "anzeige": "5 mm", "vergleich": "5", "einheit": "mm", "region": "Knie", "projektion": "", "zusatz": {"kompartiment": "Lateral compartment of knee"}, "aufnahme": 1, "sicher": true, "regeln": true}, {"modul": "koala", "schluessel": "oarsi_jsn", "name": "Gelenkspaltverschmälerung (OARSI-Grad)", "seite": "", "anzeige": "1", "vergleich": "1", "einheit": "1", "region": "Knie", "projektion": "", "zusatz": {}, "aufnahme": 1, "sicher": true, "regeln": true}, {"modul": "koala", "schluessel": "oarsi_sklerose", "name": "Subchondrale Sklerose (OARSI-Grad)", "seite": "", "anzeige": "1", "vergleich": "1", "einheit": "1", "region": "Knie", "projektion": "", "zusatz": {}, "aufnahme": 1, "sicher": true, "regeln": true}, {"modul": "koala", "schluessel": "oarsi_osteophyten", "name": "Osteophyten (OARSI-Grad)", "seite": "", "anzeige": "2", "vergleich": "2", "einheit": "1", "region": "Knie", "projektion": "", "zusatz": {}, "aufnahme": 1, "sicher": true, "regeln": true}], "aufnahmen": [{"modul": "koala", "nr": 1, "beschriftung": "Knie (Aufnahme 1, Seite am Bild prüfen)", "region": "Knie", "projektion": null, "seite": null, "seite_quelle": null, "kopf": "ok", "regeln": true}]}, "quellen": [{"seiten": [""], "eingaben": [{"modul": "KOALA", "seite": null, "messungen": {"kl_grad": {"wert": "2"}, "oarsi_jsn": {"wert": "1"}, "oarsi_sklerose": {"wert": "1"}, "oarsi_osteophyten": {"wert": "2"}, "gelenkspalt_min_medial": {"wert": "3.8", "einheit": "millimeter", "kompartiment": "Medial compartment of knee"}, "gelenkspalt_min_lateral": {"wert": "5", "einheit": "millimeter", "kompartiment": "Lateral compartment of knee"}}, "qualitaet": {"status": "ok"}, "quelle": "DICOM-SR"}]}]}''')


def koala_ablegen(nr):
    acc = nr + "1"
    d = {"format": "ibl-abholer/1", "programm": "ibl-abholer 1.3.28", "accession_number": acc, "modul": "koala",
         "modul_name": "IB Lab KOALA", "version": 1, "aktualisiert": "2026-12-17T09:04:04", **KOALA_34}
    with open(os.path.join(ABL, f"{acc}_koala.json"), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)

KNIE_U = "Röntgen des rechten Kniegelenks in 2 Ebenen und Defileeaufnahmen der Patella in 30°, 60° und 90°"

# ───────────────────────── M1: RH 34 gemischt (KOALA) ─────────────────────────
NR_1 = "20991217034"
koala_ablegen(NR_1)
check("M0 KOALA hat in KaiScribe keinen eigenen SM_IBL-Block (KOALA_KNIE_AUTOMATIK aus) – der KOALA-Satz kam bisher nur "
      "als VM-Zeile „IB Lab: KL 2“", M.ibl_zeilen(M.ibl_bausteine_lesen(ABL, NR_1)) == [])
t, api1 = fenster(senf_34(NR_1), NR_1)
check("M1a ⚠ ganz oben im Rahmen", t[2] == WARN_34.replace("⚠ Senf", "⚠ Vorschlag"), t)
check("M1b KL-Satz genau einmal, kein IB-Lab-Block, kein Fragment, keine (Senf …)",
      sum("Gonarthrose" in z for z in t) == 2 and KL_34 in t and not any(z.startswith("IB Lab") for z in t)
      and not any("sonst unauffällig" in z or "(Senf" in z or "nicht genannt" in z for z in t), "\n".join(t))
check("M1c Vergleich zuletzt im Rahmen", t[-2] == "Vergleich: Voraufnahme vor 11 J", t)
t3, _ = fenster(senf_34("20991217036", gemischt=False), "20991217036")
check("M1d alte VM (Beleg vorher): „sonst unauffällig“ + „IB Lab: KL 2“ + ⚠ „Senf unauffällig – KOALA …“",
      "sonst unauffällig" in t3 and "IB Lab: KL 2" in t3, "\n".join(t3))

# ───────────────────────── M2/M3/M5: HIPPO (eigener SM_IBL-Block) ─────────────────────────
HIPPO_BT = {"format": 1, "saetze": ["Kein Beckenschiefstand.", "Der LCE-Winkel beträgt rechts 18° und links 17°."],
            "ergebnis": "Hüftdysplasie beidseits bei steilem Pfannendach."}
W_H = "⚠ Senf unauffällig – HIPPO: Hüftdysplasie beidseits bei steilem Pfannendach – bitte prüfen"
TEXT_H = "Hüftdysplasie beidseits bei steilem Pfannendach. Der LCE-Winkel beträgt rechts 18° und links 17°."


def senf_h(nr, gemischt=True):
    if gemischt:
        zeilen = [W_H, f"RH 3 · bü · {TEXT_H}", "RH 3 · Vergleich: ohne Voraufnahme"]
        return ablage(nr, "auffaellig", zeilen, [fall("003", "bü", {"bü": "Röntgen des Beckens"}, "unauffaellig")],
                      {"id": "a_003", "status": "fertig", "art": "Abgleich", "befund": "", "zeilen": [W_H]},
                      zeilen_feld=list(zeilen), ibl_gemischt=["hippo"], senf_befund="unauffaellig")
    return ablage(nr, "auffaellig", ["(Senf zu HIPPO: unauffällig)", "RH 3 · Vergleich: ohne Voraufnahme"],
                  [fall("003", "bü", {"bü": "Röntgen des Beckens"}, "unauffaellig")],
                  {"id": "a_003", "status": "fertig", "art": "Abgleich", "befund": "", "zeilen": [],
                   "abgleich": [{"art": "zusatz", "modul": "hippo",
                                 "text": "IB Lab: HIPPO Hüftdysplasie beidseits bei steilem Pfannendach"}]},
                  senf_original=["RH 3 · bü · unauffällig (ohne Voraufnahme)"])


NR_2 = "20991217035"
ibl_ablegen(NR_2, "hippo", ["Becken a.p.:"], [HIPPO_BT["ergebnis"]], befundtext=HIPPO_BT)
check("M2-0 HIPPO-Baustein ergibt ohne Mischen einen SM_IBL-Block",
      bool(M.ibl_zeilen(M.ibl_bausteine_lesen(ABL, NR_2))), M.ibl_zeilen(M.ibl_bausteine_lesen(ABL, NR_2)))
t, _ = fenster(senf_h(NR_2), NR_2)
check("M2a HIPPO gemischt: kein „IB Lab (HIPPO):“-Block, Dysplasie-Satz einmal, ⚠ oben",
      not any(z.startswith("IB Lab") for z in t) and t.count(TEXT_H) == 1 and t[2] == W_H.replace("⚠ Senf", "⚠ Vorschlag"), "\n".join(t))
w, api, uhr = waechter({"v": 1, "nr": NR_2, "status": "laeuft", "befund": "", "zeilen": [], "eintraege": []})
takte(w, uhr, 1)
oeffnen(api, uhr, NR_2)
takte(w, uhr, 60, 1.0)
t_warte = api.texte["E100"].split("\n")
check("M2b Senf läuft beim Öffnen → SM_IBL wartet (noch kein HIPPO-Block)",
      not any(z.startswith("IB Lab") for z in t_warte), t_warte)
w.lese_senf = lambda o, nr: ("da", senf_h(NR_2))
takte(w, uhr, 40, 1.0)
t2 = api.texte["E100"].split("\n")
takte(w, uhr, 300, 1.0)
t2b = api.texte["E100"].split("\n")
check("M2c Senf gemischt angekommen → kein HIPPO-Block, auch später nicht",
      t2.count(TEXT_H) == 1 and not any(z.startswith("IB Lab") for z in t2b) and t2b == t2, "\n".join(t2b))
w, api, uhr = waechter({"v": 1, "nr": NR_2, "status": "laeuft", "befund": "", "zeilen": [], "eintraege": []})
takte(w, uhr, 1)
oeffnen(api, uhr, NR_2)
takte(w, uhr, M.IBL_SENF_WARTEN_S + 60, 1.0)
check("M2d Senf hängt → nach IBL_SENF_WARTEN_S kommt der HIPPO-Block doch (nie verloren)",
      "IB Lab (HIPPO):" in api.texte["E100"].split("\n"), api.texte["E100"])

NR_3 = "20991217038"
ibl_ablegen(NR_3, "hippo", ["Becken a.p.:"], [HIPPO_BT["ergebnis"]], befundtext=HIPPO_BT)
t3, _ = fenster(senf_h(NR_3, gemischt=False), NR_3)
check("M3 alte VM (kein ibl_gemischt): HIPPO-Block wie bisher", "IB Lab (HIPPO):" in t3, "\n".join(t3))

NR_5 = "20991217037"
ibl_ablegen(NR_5, "hippo", ["Becken a.p.:"], [HIPPO_BT["ergebnis"]], befundtext=HIPPO_BT)
w, api, uhr = waechter(None)
takte(w, uhr, 1)
oeffnen(api, uhr, NR_5)
takte(w, uhr, 30, 1.0)
check("M5 keine Senf-Ablage → HIPPO-Block ohne Warten", "IB Lab (HIPPO):" in api.texte["E100"].split("\n"),
      api.texte["E100"])

# ───────────────────────── M4: HIPPO gemischt – abgleich_klar / Senf-Feld ─────────────────────────
W4 = "⚠ Senf unauffällig – HIPPO: Hüftdysplasie beidseits bei steilem Pfannendach – bitte prüfen"
D4 = ablage("20991217103", "auffaellig",
            [W4, "RH 3 · bü · Hüftdysplasie beidseits bei steilem Pfannendach. Der LCE-Winkel beträgt rechts 18°."],
            [fall("103", "bü", {"bü": "Röntgen des Beckens"}, "unauffaellig")], ibl_gemischt=["hippo"],
            zeilen_feld=[W4, "RH 3 · bü · Hüftdysplasie beidseits bei steilem Pfannendach. Der LCE-Winkel beträgt rechts 18°."])
z4 = S.abgleich_klar(D4["zeilen"], D4, {"hippo": ["Hüftdysplasie beidseits bei steilem Pfannendach", "Coxa valga beidseits"]})
check("M4a gemischtes HIPPO: keine „im Senf nicht genannt“-Zeile", not any("nicht genannt" in z for z in z4), z4)
E4 = ablage("20991217043", "auffaellig", ["RH 43 · bü · Befund: Geringe Coxarthrose rechts."],
            [fall("043", "bü", {"bü": "Röntgen des Beckens"}, "auffaellig")],
            zeilen_feld=["RH 43 · bü · Befund: Geringe Coxarthrose rechts.",
                         "IB Lab: HIPPO Beckenschiefstand von 12 mm, rechts tieferstehend."])
z4b = S.abgleich_klar(E4["zeilen"], E4)
z4c = S.abgleich_klar(E4["zeilen"], dict(E4, ibl_gemischt=["hippo"]))
check("M4b ohne ibl_gemischt (alte VM) bleibt die Prüfzeile wie bisher, mit ibl_gemischt nicht",
      any("nicht genannt" in z for z in z4b) and not any("nicht genannt" in z for z in z4c), (z4b, z4c))
_, f4 = S.anzeige(D4)
check("M4c Senf-Feld: ⚠ oben, gemischter Text darunter", f4.split("\n")[0] == W4.replace("⚠ Senf", "⚠ Vorschlag")
      and "Hüftdysplasie beidseits bei steilem Pfannendach. Der LCE-Winkel beträgt rechts 18°." in f4, f4)
check("M4d ibl_gemischt liest nur Listen", S.ibl_gemischt(D4) == {"hippo"} and S.ibl_gemischt({"ibl_gemischt": "x"}) == set()
      and S.ibl_gemischt(None) == set())

print(f"\n{'ALLE GRÜN' if not fails else f'{fails} FEHLER'}")
sys.exit(1 if fails else 0)
