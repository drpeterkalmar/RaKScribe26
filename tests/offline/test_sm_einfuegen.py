"""Gate senf-ibl-speechmagic-paste-n1 (Peter 21.11.2026): Senf + pathologische IB-Lab-Sätze automatisch ins
SpeechMagic-Diktatfenster – nur kp, einmal je Diktatnummer, nie während der Aufnahme, Cursor und Zwischenablage zurück,
IB Lab nur auffällig und wörtlich wie im KaiScribe-Befund, Sicherheitsnetz bei stehen gebliebener [SENF]-Zeile.
Teil 1: reine Logik (Befehlszeile, Titel, Senf-Zeilen, IB-Lab-Ablage → Sätze). Teil 2: Wächter mit Attrappen-Fenster.
Teil 3: Win32-Einfügen (Markierung + Zwischenablage) mit Attrappen für SendMessage und win32clipboard.
Teil 4: KaiScribe-Fenster startet den Wächter nur unter Windows; Konfiguration SM_SENF/SM_IBL.
Synthetische Texte, keine Patientendaten.  Aufruf: python3 tests/offline/test_sm_einfuegen.py"""
import copy, json, os, pathlib, re, sys, tempfile, types

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import ibl_bausteine as I  # noqa: E402
import sm_einfuegen as M  # noqa: E402
import config as C  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else detail)
    fails += (not ok)


NR = "20261121031"
CMD = rf'"C:\casmed\SpeechExec4\CASSpeechMagic.exe" -p 451898 -d 20261121 -n 31 -u kp -h wnd_cas1frmtWarteListe_port_9201 -nodevexpress -a i'
TITEL = "CASOnline Diktat - Testpatient *** User: kp"

# ───────────────────────────── Teil 1: Logik ─────────────────────────────
k = M.kommandozeile(CMD)
check("Befehlszeile → Nr = -d + -n dreistellig, Kürzel klein, PatId", k == {"nr": NR, "benutzer": "kp", "patid": "451898"}, k)
check("Befehlszeile ohne -n / mit Platzhalter / ohne -u → None",
      M.kommandozeile("CASSpeechMagic.exe -d 20261121 -u kp") is None
      and M.kommandozeile("x.exe -d 20261121 -n %numberinlist% -u kp") is None
      and M.kommandozeile("x.exe -d 20261121 -n 3") is None)
check("Fenstertitel: CASOnline Diktat … User: kp → kp; KP → kp; anderes Fenster → None",
      M.diktat_titel(TITEL) == "kp" and M.diktat_titel("CASOnline Diktat - x User: KP") == "kp"
      and M.diktat_titel("Dokument1 - Word") is None and M.diktat_titel("CASOnline Diktat") is None)

SENF = {"v": 1, "nr": NR, "status": "fertig", "zeit": "2026-11-21T20:00:00", "befund": "auffaellig",
        "zeilen": ["RH 31 · Knie re · Gelenkerguss", "RH 31 · Knie re · Fabella", "MESSUNG {\"a\": 1}"],
        "weitere_laufen": False}
R0, R1 = M.rahmen()                    # senf-je-untersuchung-n1 Nachtrag 2: EIN Rahmen statt „[SENF] “ je Zeile
z = M.senf_zeilen(SENF)
check("Nachtrag 21:13: Senf befundtauglich (ohne „RH xx · Untersuchung ·“), nur kurze Marke [SENF], ohne Messblock; "
      "senf-titel-n1: davor genau EINE Titelzeile mit der Untersuchung",
      z == ("fertig", ["Knie re:", "Gelenkerguss", "Fabella", R1]), z)
check("senf_inhalt: RH-Zeile ohne Untersuchung, mehrteilige Pathologie bleibt, fremde Zeile unverändert",
      M.senf_inhalt("RH 31 · Knie re · Gelenkerguss") == "Gelenkerguss"
      and M.senf_inhalt("RH 7 · LWS · Spondylolisthese L5/S1 · Meyerding I") == "Spondylolisthese L5/S1 · Meyerding I"
      and M.senf_inhalt("RH 7 · Gelenkerguss") == "Gelenkerguss" and M.senf_inhalt("Kleiner Erguss.") == "Kleiner Erguss.")
check("ohne_marken: nur die Marken weg, Inhalt bleibt",
      M.ohne_marken("Diktat.\r\n[SENF] Gelenkerguss\r\n[SENF]Fabella") == "Diktat.\r\nGelenkerguss\r\nFabella")
check("Senf unauffällig → „[SENF] Knie: unauffällig“ (senf-titel-n1; Untersuchung unbekannt → „[SENF] unauffällig“)",
      M.senf_zeilen(dict(SENF, befund="unauffaellig", zeilen=["RH 31 · Knie · unauffällig (…)"]))
      == ("fertig", ["Knie: unauffällig", R1])
      and M.senf_zeilen(dict(SENF, befund="unauffaellig", zeilen=[])) == ("fertig", ["unauffällig", R1]))
check("Senf läuft / weitere Serie läuft → warten; Fehler/übersprungen → nichts",
      M.senf_zeilen(dict(SENF, status="laeuft"))[0] == "warten" and M.senf_zeilen(dict(SENF, weitere_laufen=True))[0]
      == "warten" and M.senf_zeilen(dict(SENF, status="fehler"))[0] == "nichts"
      and M.senf_zeilen(dict(SENF, status="uebersprungen"))[0] == "nichts")
check("senf-rahmen-ohne-wort-n1: nur die Endzeile „——— ——— ———“ (ohne Wort, kein oberer Strich) trägt die Marke (Sicherheitsnetz), "
      "Inhalt ohne [SENF]",
      not any(M.hat_senf(x) for x in z[1][:-1]) and M.hat_senf(z[1][-1]) and not any("[SENF" in x for x in z[1])
      and "————————————" not in z[1] and z[1][-1] == "——— ——— ———"
      and M.rahmen("minus") == ("------------", "--- --- ---"))

FAELLE = json.loads((ROOT / "tests/offline/snapshots/frog10_bausteine.json").read_text(encoding="utf-8"))["faelle"]
F = {f["nr"]: f["baustein"] for f in FAELLE}


def ablage_json(b, nr_neu=None):
    """Brücken-Baustein der Fixture → Ablage-Datei des Abholers (ibl-abholer/1), wie sie in X:\\IBL-Vorbefunde liegt."""
    acc = (nr_neu + b["accno"][-1]) if nr_neu else b["accno"]
    v = {"befundteil": b["befundteil"], "ergebnis_punkte": b["ergebnis"], "hinweise_fuer_befunder": b["hinweise"],
         "nicht_zugeordnet": b["nicht_zugeordnet"]}
    if b.get("befundtext"):
        v["befundtext"] = {b["modul"]: b["befundtext"]}
    return acc, {"format": "ibl-abholer/1", "programm": "ibl-abholer 1.3.23", "accession_number": acc, "modul": b["modul"], "modul_name": b["modul_name"],
                 "version": b["version"], "aktualisiert": b["aktualisiert"], "vorbefund": v,
                 "quellen": [{"seiten": b["seiten"]}]}


tmp = tempfile.mkdtemp()
ABL = os.path.join(tmp, "IBL-Vorbefunde")
os.makedirs(ABL)


def ablegen(b, nr):
    acc, d = ablage_json(b, nr)
    with open(os.path.join(ABL, f"{acc}_{b['modul']}.json"), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)
    return acc


acc11 = ablegen(F[11], NR)
gelesen = M.ibl_bausteine_lesen(ABL, NR)
zl = M.ibl_zeilen(gelesen)
soll = I.auffaellige_zeilen(I.aus_liste([dict(F[11], accno=acc11)]))
check("IB Lab aus der Ablage des Abholers: FROG pathologisch → dieselben Sätze wie die Markierung im KaiScribe-Befund",
      len(zl) == 1 and zl[0][0] == f"ibl:{acc11}_frog"
      and zl[0][1] == ["IB Lab (FROG):"] + [M._mit_punkt(x) for x in soll if not I.ist_schluss(x)], (zl, soll))
check("… wörtlich: Stellungs-/Gewölbesatz und die lateinischen Begriffe (Hallux valgus, Pes cavus) mit Seite",
      F[11]["befundtext"]["stellung"][0] in zl[0][1] and F[11]["befundtext"]["gewoelbe"][0] in zl[0][1]
      and "Pes cavus links." in zl[0][1] and "Hochgradiger Hallux valgus links." in zl[0][1], zl)
check("… ohne Schlussanmerkung, ohne Messzeilen „(IB Lab FROG)“",
      not any(I.ist_schluss(x) or "(IB Lab" in x for x in zl[0][1]), zl)
# Normalbefund (Fixture 4 ohne befundtext) und Rho → kein Text
NR2 = "20261121032"
ablegen(F[4], NR2)
rho = {"accno": "x", "modul": "rho", "modul_name": "IB Lab Rho", "version": 1, "aktualisiert": "", "seiten": [],
       "befundteil": ["Rho-Score 8 von 10 (IB Lab Rho)."], "ergebnis": ["Erhöhte Wahrscheinlichkeit …"], "hinweise": [],
       "nicht_zugeordnet": []}
acc_r, d_r = ablage_json(dict(rho, accno="x2"), NR2)
with open(os.path.join(ABL, f"{acc_r}_rho.json"), "w", encoding="utf-8") as f:
    json.dump(d_r, f)
z4 = M.ibl_zeilen(M.ibl_bausteine_lesen(ABL, NR2))
soll4 = I.auffaellige_zeilen(I.aus_liste([F[4]]))
check("Normalbefund/„kein Text“ und Rho ergeben nichts bzw. nur, was KaiScribe auch markiert",
      all(not k.endswith("_rho") for k, _ in z4) and [z for _, zs in z4 for z in zs if not M.ist_ibl_titel(z)]
      == [M._mit_punkt(x) for x in soll4 if not I.ist_schluss(x)], (z4, soll4))
check("andere Diktatnummer / Ablage aus / fehlt → nichts",
      M.ibl_bausteine_lesen(ABL, "20261121099") == [] and M.ibl_bausteine_lesen("aus", NR) == []
      and M.ibl_bausteine_lesen(os.path.join(tmp, "fehlt"), NR) == [])
kaputt = os.path.join(ABL, f"{NR}9_lama.json")
open(kaputt, "w").write("{halb")
check("halb geschriebene Datei wird übergangen", len(M.ibl_bausteine_lesen(ABL, NR)) == 1)
os.remove(kaputt)

check("Block fürs Ende: eigene Zeilen, Umbruch davor nur, wenn schon Text ohne Zeilenende dasteht",
      M.block(["a", "b"], "") == "a\r\nb" and M.block(["a"], "Diktat.") == "\r\na"
      and M.block(["a"], "Diktat.\r\n") == "a")
check("neue_zeilen: schon im Fenster stehende Zeilen (Leerraum egal) fallen weg",
      M.neue_zeilen(["Pes cavus links", "x"], "Diktat.\r\nPes  cavus links\r\n") == ["x"])
check("Mikrofon: frei / aktiv (App) / unbekannt (Registry nicht lesbar → nie einfügen)",
      M.mikrofon_zustand(lambda: [("a.exe", 5, 9)]) == "frei"
      and M.mikrofon_zustand(lambda: [("a.exe", 5, 9), ("CASSpeechMagic.exe", 10, 0)]) == "aktiv (CASSpeechMagic.exe)"
      and M.mikrofon_zustand(lambda: [("b.exe", 12, 11)]) == "aktiv (b.exe)"
      and M.mikrofon_zustand(None) == "unbekannt" and M.mikrofon_zustand(lambda: 1 / 0) == "unbekannt")


# ───────────────────────────── Teil 2: Wächter ─────────────────────────────
class Uhr:
    def __init__(self):
        self.t = 1_000_000.0

    def __call__(self):
        return self.t


class Api:
    """Attrappe: ein SpeechMagic-Fenster mit Textfeld; einfuegen hängt ans Ende und setzt den Cursor zurück."""

    def __init__(self, uhr):
        self.uhr = uhr
        self.procs, self.wins = [], []
        self.texte = {}
        self.cursor = {}
        self.mikro = "frei"
        self.einfuege_aufrufe = []
        self.clip = "Arzt-Zwischenablage"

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
        # kaiscribe-sm-senf-diktatpause-n1: Sprachpegel der CASSpeechMagic-Aufnahme (Peak, Sitzungen); Standard still
        self.pegel_aufrufe = getattr(self, "pegel_aufrufe", 0) + 1
        p = self.pegel_wert(self.uhr.t) if callable(getattr(self, "pegel_wert", None)) else getattr(self, "pegel_wert", 0.0)
        return (p, getattr(self, "sitzungen", 1)) if p is not None else (None, 0)

    def marken_entfernen(self, edit, marken):
        t = self.texte.get(edit, "")
        n = sum(t.count(m) for m in M.RAHMEN_ZEILEN) + t.count(M.MARKE_KURZ)   # Nachtrag 2: Rahmenzeilen + alte Marken
        self.texte[edit] = M.ohne_marken(t)
        return True, n, ""

    def einfuegen_vor(self, edit, text, zeile, index=None):
        """Nachtrag 2: Zeile(n) vor die letzte Rahmen-Endzeile (bestehender Rahmen, nie ein zweiter)."""
        self.einfuege_aufrufe.append((edit, text))
        t = self.texte.get(edit, "")
        i = t.rfind(zeile) if index is None else M.zeilen_anfang(t, index, zeile)
        if i < 0:
            return False, "Rahmen-Ende nicht gefunden"
        i = max(t.rfind("\r", 0, i), t.rfind("\n", 0, i)) + 1
        self.texte[edit] = t[:i] + text.replace("\r\n", "\n") + "\n" + t[i:]
        return True, ""

    def einfuegen(self, edit, text):
        self.einfuege_aufrufe.append((edit, text))
        vor = self.cursor.get(edit, 0)
        alt_clip = self.clip
        self.clip = text
        self.texte[edit] = self.texte.get(edit, "") + text.replace("\r\n", "\n")
        self.cursor[edit] = vor               # Cursor des Arztes zurück
        self.clip = alt_clip                  # Zwischenablage zurück
        return True, ""


def neu_waechter(cfg=None, senf=None, freigabe=True, aus=False, ordner=None):
    uhr = Uhr()
    api = Api(uhr)
    cfg = cfg or types.SimpleNamespace(sm_senf=["kp"], sm_ibl=["kp"], senf_ordner="S", ibl_ablage=ABL,
                                      sm_schalter_ordner=os.path.join(tmp, "Bruecke"))
    logs, warn = [], []
    senf_box = {"d": senf}
    lese = lambda o, nr: ("da", senf_box["d"]) if senf_box["d"] is not None else ("fehlt", None)  # noqa: E731
    ex = lambda p: (p.endswith(M.SM_FREIGABE_DATEI) and freigabe) or (p.endswith(M.SM_AUS_DATEI) and aus)  # noqa: E731
    merker = M.Merker(ordner or tempfile.mkdtemp(), None, jetzt=uhr)
    w = M.Waechter(api, cfg, merker, log=logs.append, warnen=lambda nr, t: warn.append((nr, t)), jetzt=uhr,
                   lese_senf=lese, existiert=ex)
    return w, api, uhr, logs, warn, senf_box


def oeffnen(api, uhr, hwnd=100, pid=7, cmd=CMD, titel=TITEL, text=""):
    api.procs.append((pid, uhr.t - 1, cmd))
    api.wins.append((hwnd, pid, titel))
    api.texte[f"E{hwnd}"] = text


def schliessen(api, hwnd=100):
    api.wins = [x for x in api.wins if x[0] != hwnd]


def takte(w, uhr, n=3, s=0.5):
    for _ in range(n):
        uhr.t += s
        w.takt()


w, api, uhr, logs, warn, senf_box = neu_waechter(senf=SENF)
takte(w, uhr, 1)                                    # erster Takt: nichts offen
oeffnen(api, uhr)
takte(w, uhr, 6)
txt = api.texte["E100"]
check("kp öffnet SpeechMagic-Diktat → Senf + FROG-Sätze stehen am Ende des Diktats",
      "\nGelenkerguss" in txt and "RH 31" not in txt and "Pes cavus links" in txt, txt)
# kaiscribe-sm-becken-n1 (Peter 15.12.2026): IB Lab nie mehr überschriftslos VOR dem Rahmen – mit Überschrift im Rahmen
check("… IB-Lab-Sätze mit Überschrift „IB Lab (FROG):“ IM Rahmen nach dem Senf (nie überschriftslos davor)",
      R0 not in txt and txt.index("Fabella") < txt.index("IB Lab (FROG):") < txt.index("Pes cavus links.") < txt.index(R1)
      and txt.rstrip().endswith(R1) and txt.count("Pes cavus links") == 1, txt)
check("… in EINEM Einfügen, Cursor des Arztes und Zwischenablage danach wie vorher",
      len(api.einfuege_aufrufe) == 1 and api.cursor.get("E100", 0) == 0 and api.clip == "Arzt-Zwischenablage")
check("… Log ohne Text: Nummer, Zeilenzahl, Quelle", any(NR in l and "eingefügt" in l and "Senf" in l for l in logs), logs)
takte(w, uhr, 40, 1.0)
check("einmal je Diktatnummer: weitere Takte fügen nichts mehr ein", len(api.einfuege_aufrufe) == 1)
# Peter löscht den Senf und schließt → keine Warnung; Wiederöffnen → nichts doppelt
api.texte["E100"] = api.texte["E100"].split(R0)[0]
takte(w, uhr, 6)
schliessen(api)
takte(w, uhr, 2)
check("Senf gelöscht, Diktat zu → keine Warnung", warn == [], warn)
uhr.t += 120
oeffnen(api, uhr, hwnd=101, pid=8, text=api.texte["E100"])
takte(w, uhr, 50, 1.0)
check("Wiederöffnen derselben Nummer → nichts doppelt (Merker)", len(api.einfuege_aufrufe) == 1, api.einfuege_aufrufe)

# ── opus-senf-abgleich-ibl-vara-n1-einspielen: Abgleich IB Lab/Vara (a_…), später v 1 → 2 ──
A_E = {"id": "a_0123456789ab", "art": "Abgleich", "befund": "", "zeilen": ["Vara: neutral (Score 50/100)"],
       "abgleich": [{"art": "zusatz", "modul": "kl", "text": "IB Lab: KL 3 re."}]}
UN1 = {"v": 1, "nr": NR, "status": "fertig", "zeit": "2026-11-24T20:00:00", "befund": "unauffaellig", "zeilen": [],
       "weitere_laufen": False, "eintraege": []}
UN2 = dict(UN1, v=2, eintraege=[A_E])
check("senf_zeilen unauffällig + a_-Eintrag: Vara-Zeile nach „unauffällig“, „IB Lab:“ nur ohne SM_IBL",
      M.senf_zeilen(UN2, False) == ("fertig", ["unauffällig", "IB Lab / Vara:", "Vara: neutral (Score 50/100)",
                                               "IB Lab: KL 3 re.", R1])
      and M.senf_zeilen(UN2, True) == ("fertig", ["unauffällig", "Vara:", "Vara: neutral (Score 50/100)", R1]),
      M.senf_zeilen(UN2, True))
w, api, uhr, logs, warn, senf_box = neu_waechter(senf=UN1)
takte(w, uhr, 1)
oeffnen(api, uhr)
takte(w, uhr, 6)
check("v1 unauffällig → nur „unauffällig“ (+ IB-Lab-Block) im Rahmen",
      R0 not in api.texte["E100"] and api.texte["E100"].startswith("unauffällig\nIB Lab (FROG):") and api.texte["E100"].strip().endswith(R1)
      and "Vara" not in api.texte["E100"],
      api.texte["E100"])
senf_box["d"] = UN2
takte(w, uhr, 40, 1.0)
t = api.texte["E100"]
# senf-struktur-vorrang-n1 (RH 44): SM_IBL liefert hier nur FROG-Sätze → „IB Lab: KL 3 re.“ (KOALA) bleibt im Sammelblock
check("Abgleich kommt später (v 2): GENAU eine Zeile „Vara“ nachgefügt, KOALA-Zeile im Sammelblock (SM_IBL hat nur FROG), "
      "Status nicht doppelt",
      t.count("Vara: neutral (Score 50/100)") == 1 and t.count("IB Lab: KL 3 re.") == 1
      and R0 not in t and t.count("unauffällig") == 1
      and len(api.einfuege_aufrufe) == 2, (t, api.einfuege_aufrufe))
check("… Merker senf:v1 + senf:v2", {"senf:v1", "senf:v2"} <= set(w.merker.lesen(NR)["eingefuegt"]), w.merker.lesen(NR))
takte(w, uhr, 60, 1.0)
check("… weitere Takte fügen nichts mehr ein", len(api.einfuege_aufrufe) == 2)
# Übernehmen (Marken weg) + Wiederöffnen mit demselben Merker → v2 nicht noch einmal
api.texte["E100"] = M.ohne_marken(api.texte["E100"])
schliessen(api)
takte(w, uhr, 2)
uhr.t += 120
oeffnen(api, uhr, hwnd=101, pid=8, text=api.texte["E100"])
takte(w, uhr, 60, 1.0)
check("Wiederöffnen: Merker senf:v2 → nichts doppelt", len(api.einfuege_aufrufe) == 2, api.einfuege_aufrufe)
# Wiederöffnen, Text ohne die Zeile (Peter hat sie gelöscht), v 3 mit neuer Zeile → nur die neue
senf_box["d"] = dict(UN2, v=3, eintraege=[dict(A_E, zeilen=["Vara: neutral (Score 50/100)", "⚠ Prüfen: Seite re."])])
takte(w, uhr, 40, 1.0)
check("v 3: nur die neue ⚠-Zeile wird nachgefügt (Vara-Zeile steht schon als „Vara…“ ohne Marke)",
      api.texte["E101"].count("⚠ Prüfen: Seite re.") == 1 and len(api.einfuege_aufrufe) == 3, api.texte["E101"])
# kp ohne SM_IBL: „IB Lab:“-Zusatz wird mit eingefügt
cfg2 = types.SimpleNamespace(sm_senf=["kp"], sm_ibl=[], senf_ordner="S", ibl_ablage=ABL,
                             sm_schalter_ordner=os.path.join(tmp, "Bruecke"))
w, api, uhr, logs, warn, senf_box = neu_waechter(cfg=cfg2, senf=UN1)
takte(w, uhr, 1)
oeffnen(api, uhr)
takte(w, uhr, 6)
senf_box["d"] = UN2
takte(w, uhr, 40, 1.0)
check("SM_IBL aus: „IB Lab: KL 3 re.“ kommt über den Senf-Abgleich", "\nIB Lab: KL 3 re." in api.texte["E100"], api.texte["E100"])
# Nachlese endet 15 min nach dem Öffnen
w, api, uhr, logs, warn, senf_box = neu_waechter(senf=UN1)
takte(w, uhr, 1)
oeffnen(api, uhr)
takte(w, uhr, 6)
uhr.t += 901
senf_box["d"] = UN2
takte(w, uhr, 10, 1.0)
check("nach 15 min keine Nachlese mehr", len(api.einfuege_aufrufe) == 1, api.einfuege_aufrufe)

# sm-senf-laenge-n1 (Peter 23.11.2026, RH 146): bis 3.22.5 hart bei 300 Zeichen abgeschnitten („… stationär. (V“)
LANG = ("Gelenkerguss im oberen Rezessus mit synovialer Verdickung, Fabella ohne Reizzeichen, keine Fraktur. " * 4
        + "Vergleich zur Voruntersuchung stationär. (Verlauf empfohlen)")
assert 300 < len(LANG) < M.SENF_ZEILE_MAX
z = M.senf_zeilen(dict(SENF, zeilen=["RH 146 · Knie re · " + LANG]))
check("Senf über 300 Zeichen kommt vollständig an (kein „(V“-Abriss)", z == ("fertig", ["Knie re:", LANG, R1]), z)
check("genau 300 / 301 Zeichen bleiben ganz", M.senf_kuerzen("a" * 300) == "a" * 300 and M.senf_kuerzen("b" * 301) == "b" * 301)
RIESIG = ("Erster langer Satz mit Befund. " * 30) + "Zweiter Teil; " * 20 + "Schluss ohne Punkt " * 30
k = M.senf_kuerzen(RIESIG)
check("Zeile über 1200 Zeichen: am letzten Satzende vor der Grenze + „…“, nie mitten im Wort",
      len(RIESIG) > 1200 and len(k) <= M.SENF_ZEILE_MAX + 2 and k.endswith((". …", "; …"))
      and RIESIG.startswith(k[:-2]), (len(k), k[-40:]))
k2 = M.senf_kuerzen("Wort " * 400)
check("ohne Satzende: am letzten Leerzeichen + „…“", k2.endswith("Wort …") and len(k2) <= M.SENF_ZEILE_MAX + 2, k2[-20:])
check("Grenze im Code 1200, kein hartes [:300] mehr",
      M.SENF_ZEILE_MAX == 1200 and "[:300]" not in (ROOT / "source_code/sm_einfuegen.py").read_text(encoding="utf-8"))
w, api, uhr, logs, warn, senf_box = neu_waechter(senf=dict(SENF, zeilen=["RH 146 · Knie re · " + LANG]))
takte(w, uhr, 1)
oeffnen(api, uhr)
takte(w, uhr, 6)
takte(w, uhr, 40, 1.0)
check("langer Senf im Diktat: vollständig und genau einmal (kein doppeltes Einfügen)",
      len(api.einfuege_aufrufe) == 1 and api.texte["E100"].count(LANG) == 1, (api.einfuege_aufrufe, api.texte["E100"][-80:]))
schliessen(api)
uhr.t += 120
oeffnen(api, uhr, hwnd=101, pid=8, text=api.texte["E100"])
takte(w, uhr, 50, 1.0)
check("… Wiederöffnen → nichts doppelt", len(api.einfuege_aufrufe) == 1 and api.texte["E101"].count(LANG) == 1)

# kaiscribe-sm-waechter-bleibt-n1: zwei KaiScribe-Prozesse (z. B. stiller Wächter + neue Instanz/Gast) sehen dasselbe
# SpeechMagic-Fenster, gleicher Merker-Ordner (lokal je PC/Benutzer + X:) → genau EIN Einfügen
gemein = tempfile.mkdtemp()
w1, api, uhr, logs1, _, _ = neu_waechter(senf=SENF, ordner=gemein)
w2, _, _, logs2, _, _ = neu_waechter(senf=SENF, ordner=gemein)
w2.api, w2.jetzt, w2.merker = api, uhr, M.Merker(gemein, None, jetzt=uhr)
takte(w1, uhr, 1)
w2.takt()
oeffnen(api, uhr)
api.pegel_wert = 0.3                   # Peter diktiert: beide erkennen das Fenster, beide warten (Merker noch leer)
for _ in range(3):
    uhr.t += 0.5
    w1.takt()
    w2.takt()
api.pegel_wert = 0.0
for _ in range(14):
    uhr.t += 0.5
    w1.takt()
    w2.takt()
check("zwei Wächter, ein Diktat → genau ein Einfügen (Merker vor dem Einfügen neu gelesen)",
      len(api.einfuege_aufrufe) == 1 and api.texte["E100"].count("\nGelenkerguss") == 1,
      (len(api.einfuege_aufrufe), logs1, logs2))
check("… der zweite loggt „schon eingefügt (Merker)“ statt einzufügen",
      any("schon eingefügt (Merker)" in l for l in logs1 + logs2), logs1 + logs2)
check("Wächter-Sperre: außerhalb von Windows immer frei (Tests), Name je Sitzung (Local\\)",
      M.waechter_sperre() is True and M.WAECHTER_MUTEX.startswith("Local\\"))

# ── kaiscribe-sm-einfuegen-wiederholen-n1 (Peter 24.11.2026): SpeechMagic lädt das Diktat erst nach dem Fenster und
# überschreibt/speichert ein zu frühes Einfügen nicht → Ruhe-Prüfung, Nachkontrolle nach 3 s, bis zu 3 Versuche,
# Wiederöffnen nach Fehlschlag bzw. nach „Marke steht noch drin“ ──
SENF_Z = M.senf_zeilen(SENF)[1]
cfg_s = types.SimpleNamespace(sm_senf=["kp"], sm_ibl=[], senf_ordner="S", ibl_ablage=ABL,
                              sm_schalter_ordner=os.path.join(tmp, "Bruecke"))


class Laedt(Api):
    """SpeechMagic-Attrappe: lädt den gespeicherten Text erst `lade_s` nach dem Öffnen und überschreibt dabei das Feld;
    `schlucken` = so viele Einfügungen gehen verloren (sofort: `sofort`, sonst 1 s später überschrieben)."""

    def __init__(self, uhr, lade_s=None, gespeichert="Diktat vom Arzt.\r\n", schlucken=0, sofort=True):
        super().__init__(uhr)
        self.lade_s, self.gespeichert, self.schlucken, self.sofort = lade_s, gespeichert, schlucken, sofort
        self.offen_seit, self.geladen, self.ueberschreib = {}, set(), {}

    def text(self, edit):
        t0 = self.offen_seit.get(edit)
        if self.lade_s is not None and t0 is not None and edit not in self.geladen and self.uhr.t - t0 >= self.lade_s:
            self.texte[edit] = self.gespeichert           # Laden überschreibt alles, was bis dahin im Feld stand
            self.geladen.add(edit)
        u = self.ueberschreib.get(edit)
        if u and self.uhr.t >= u[0]:
            self.texte[edit] = u[1]
            del self.ueberschreib[edit]
        return self.texte.get(edit)

    def einfuegen(self, edit, text):
        vorher = self.texte.get(edit, "")
        ok, g = super().einfuegen(edit, text)
        if self.schlucken > 0:
            self.schlucken -= 1
            if self.sofort:
                self.texte[edit] = vorher                 # Paste verpufft
            else:
                self.ueberschreib[edit] = (self.uhr.t + 1.0, vorher)   # erst da, 1 s später überschrieben
        return ok, g


def neu_laedt(**kw):
    w, _, uhr, logs, warn, box = neu_waechter(cfg=cfg_s, senf=SENF, ordner=kw.pop("ordner", None))
    api = Laedt(uhr, **kw)
    w.api = api
    return w, api, uhr, logs, warn, box


def oeffnen_l(api, uhr, hwnd=100, pid=7, text=""):
    oeffnen(api, uhr, hwnd=hwnd, pid=pid, text=text)
    api.offen_seit[f"E{hwnd}"] = uhr.t


# 1. Feld lädt nach dem Öffnen nach (überschreibt) → erst einfügen, wenn ruhig
w, api, uhr, logs, warn, box = neu_laedt(lade_s=1.5)
takte(w, uhr, 1)
oeffnen_l(api, uhr)
t_auf = uhr.t
zeiten = []
for _ in range(20):
    uhr.t += 0.5
    n = len(api.einfuege_aufrufe)
    w.takt()
    if len(api.einfuege_aufrufe) > n:
        zeiten.append(uhr.t - t_auf)
t = api.texte["E100"]
check("Ruhe: Feld lädt 1,5 s nach dem Öffnen nach → genau EIN Einfügen, erst danach (Diktat + Senf beide da)",
      len(api.einfuege_aufrufe) == 1 and t.startswith("Diktat vom Arzt.") and all(z in t for z in SENF_Z), (zeiten, t, logs))
check("… frühestens 2 s nach dem Öffnen und ≥ 1 s nach dem Laden (zwei gleiche Lesungen)",
      zeiten and zeiten[0] >= max(M.RUHE_ALTER_S, 1.5 + M.RUHE_GLEICH_S), zeiten)
check("… Log „Versuch 1/N … eingefügt“ und „Kontrolle nach 3 s – steht drin“",
      any(f"Versuch 1/{M.VERSUCHE}" in l and "eingefügt" in l for l in logs) and any("Kontrolle nach 3 s – steht drin" in l for l in logs),
      logs)
# Ruhe gilt für jedes Einfügen: solange sich der Text ändert (Arzt tippt), wird nicht eingefügt
w, api, uhr, logs, warn, box = neu_laedt()
takte(w, uhr, 1)
oeffnen_l(api, uhr, text="a")
for i in range(12):
    api.texte["E100"] += "x"                              # jede Lesung anders
    uhr.t += 0.5
    w.takt()
n_tippen = len(api.einfuege_aufrufe)
takte(w, uhr, 6)
check("Ruhe: Text ändert sich laufend → nichts; steht er still → eingefügt (Log „Feld nicht ruhig“ einmal)",
      n_tippen == 0 and len(api.einfuege_aufrufe) == 1 and sum("Feld nicht ruhig" in l for l in logs) == 1, logs)

# 2. Fehlschlag „nicht im Text“ → Merker zurück, Versuch 2/3 nach 2 s, dann eingefügt
w, api, uhr, logs, warn, box = neu_laedt(schlucken=1)
takte(w, uhr, 1)
oeffnen_l(api, uhr)
takte(w, uhr, 6)
check("Fehlschlag sofort: Merker zurückgenommen (kein „senf“ gemerkt)", "senf" not in w.merker.lesen(NR)["eingefuegt"]
      and any(f"Versuch 1/{M.VERSUCHE}" in l and "NICHT eingefügt (nicht im Text)" in l and "nächster in 2 s" in l for l in logs), logs)
takte(w, uhr, 12)
t = api.texte["E100"]
check("… Versuch 2/N eingefügt, Senf genau einmal, Merker „senf“ wieder gesetzt",
      len(api.einfuege_aufrufe) == 2 and t.count(SENF_Z[0]) == 1 and "senf" in w.merker.lesen(NR)["eingefuegt"]
      and any(f"Versuch 2/{M.VERSUCHE}" in l and "eingefügt" in l and "NICHT" not in l for l in logs), (t, logs))
# Nachtrag 10:49 (a): eingefügt, Prüfung bestanden, 1 s später von SpeechMagic überschrieben → Kontrolle nach 3 s
w, api, uhr, logs, warn, box = neu_laedt(schlucken=1, sofort=False)
takte(w, uhr, 1)
oeffnen_l(api, uhr)
takte(w, uhr, 6)
n1 = len(api.einfuege_aufrufe)
takte(w, uhr, 20)
t = api.texte["E100"]
check("Nachkontrolle: sofort drin, 1 s später überschrieben → nach 3 s erkannt, wiederholt, am Ende genau einmal drin",
      n1 == 1 and len(api.einfuege_aufrufe) == 2 and t.count(SENF_Z[0]) == 1
      and any(f"Kontrolle nach 3 s – 3 Zeile(n) nicht mehr im Text – Versuch 1/{M.VERSUCHE}" in l for l in logs), (t, logs))
# Arzt bearbeitet in den 3 s (übernimmt = Marken weg) → zählt als da, kein zweites Einfügen
w, api, uhr, logs, warn, box = neu_laedt()
takte(w, uhr, 1)
oeffnen_l(api, uhr)
takte(w, uhr, 5)
api.texte["E100"] = M.ohne_marken(api.texte["E100"])
takte(w, uhr, 20)
check("Nachkontrolle: Marken in den 3 s übernommen → steht drin, nichts doppelt",
      len(api.einfuege_aufrufe) == 1 and any("steht drin" in l for l in logs), logs)

# 3. alle 3 Versuche scheitern → aufgegeben; nächstes Öffnen desselben Diktats → erneut, einmal
gem = tempfile.mkdtemp()
w, api, uhr, logs, warn, box = neu_laedt(schlucken=M.VERSUCHE + 2, ordner=gem)
takte(w, uhr, 1)
oeffnen_l(api, uhr)
takte(w, uhr, 900)
check("alle Fehlschläge → genau VERSUCHE Versuche, „Versuch N/N, aufgegeben; beim nächsten Öffnen erneut“, Merker ohne senf",
      len(api.einfuege_aufrufe) == M.VERSUCHE and any(f"Versuch {M.VERSUCHE}/{M.VERSUCHE}, aufgegeben" in l for l in logs)
      and "senf" not in w.merker.lesen(NR)["eingefuegt"], (len(api.einfuege_aufrufe), logs))
schliessen(api)
takte(w, uhr, 2)
check("… Diktat zu: keine Warnung (keine Marke im Text)", warn == [], warn)
api.schlucken = 0
uhr.t += 120
oeffnen_l(api, uhr, hwnd=101, pid=8, text=api.texte["E100"])
takte(w, uhr, 20)
check("Wiederöffnen nach Fehlschlag → Senf jetzt eingefügt, genau einmal",
      len(api.einfuege_aufrufe) == M.VERSUCHE + 1 and api.texte["E101"].count(SENF_Z[0]) == 1, (api.einfuege_aufrufe[-1:], logs[-4:]))
api.texte["E101"] = M.ohne_marken(api.texte["E101"]).split("Gelenkerguss")[0]     # Arzt löscht den Senf
takte(w, uhr, 3)
schliessen(api, 101)
takte(w, uhr, 2)
uhr.t += 120
oeffnen_l(api, uhr, hwnd=102, pid=9, text=api.texte["E101"])
takte(w, uhr, 20)
check("… danach übernommen/gelöscht und wieder geöffnet → nichts doppelt", len(api.einfuege_aufrufe) == M.VERSUCHE + 1, logs[-3:])

# 4. Nachtrag 10:49 (b), RH 58: eingefügt + Kontrolle bestanden, geschlossen mit Marke, SpeechMagic hat es nicht gespeichert
w, api, uhr, logs, warn, box = neu_laedt(lade_s=0.2)
takte(w, uhr, 1)
oeffnen_l(api, uhr)
takte(w, uhr, 16)
schliessen(api)
takte(w, uhr, 6)                                         # sm-diktatnummer-unklar-n2: Warnung erst nach FOLGE_S (keine Fortsetzung)
check("RH 58: eingefügt, Kontrolle bestanden, zu mit Marke → Warnung, senf_offen", len(api.einfuege_aufrufe) == 1
      and len(warn) == 1 and w.merker.lesen(NR)["senf_offen"] is True, (warn, logs))
uhr.t += 1000
oeffnen_l(api, uhr, hwnd=101, pid=8)                     # lädt den gespeicherten Stand – ohne Senf
takte(w, uhr, 20)
t = api.texte["E101"]
check("… Wiederöffnen, Senf fehlt im Text (Arzt hat ihn nicht gelöscht) → erneut eingefügt, genau einmal",
      len(api.einfuege_aufrufe) == 2 and t.startswith("Diktat vom Arzt.") and t.count(SENF_Z[0]) == 1
      and any("zuletzt mit [SENF]-Marke geschlossen" in l for l in logs), (t, logs))
# … Senf (mit Marke, vom Arzt ergänzt) steht beim Wiederöffnen da → nur gemerkt
schliessen(api, 101)
takte(w, uhr, 2)
api.gespeichert = "Diktat vom Arzt.\r\n[SENF] Gelenkerguss, klein\r\n"
uhr.t += 100
oeffnen_l(api, uhr, hwnd=102, pid=9)
takte(w, uhr, 20)
check("… Marke steht beim Wiederöffnen (bearbeitet) → nicht neu eingefügt", len(api.einfuege_aufrufe) == 2,
      (api.texte["E102"], logs[-3:]))
# … zuletzt „übernommen bzw. gelöscht“ geschlossen → nie neu, auch wenn der Senf fehlt
w, api, uhr, logs, warn, box = neu_laedt(lade_s=0.2)
takte(w, uhr, 1)
oeffnen_l(api, uhr)
takte(w, uhr, 16)
api.texte["E100"] = "Diktat vom Arzt.\r\n"                # Arzt löscht den Senf
takte(w, uhr, 3)
schliessen(api)
takte(w, uhr, 2)
uhr.t += 100
oeffnen_l(api, uhr, hwnd=101, pid=8)
takte(w, uhr, 20)
check("… zuletzt „Senf übernommen bzw. gelöscht“ → beim Wiederöffnen nicht neu eingefügt",
      len(api.einfuege_aufrufe) == 1 and "[SENF" not in api.texte["E101"] and w.merker.lesen(NR)["senf_offen"] is False,
      logs[-4:])
# … zu vor der Kontrolle, Zeilen schon wieder weg → nicht als eingefügt gemerkt, nächstes Öffnen erneut
w, api, uhr, logs, warn, box = neu_laedt(schlucken=1, sofort=False)
takte(w, uhr, 1)
oeffnen_l(api, uhr)
takte(w, uhr, 5)
uhr.t += 1.0
w.takt()                                                 # Lesung: überschrieben
schliessen(api)
takte(w, uhr, 2)
check("zu vor der Kontrolle, Zeilen fehlten → Merker zurück („beim nächsten Öffnen erneut“)",
      "senf" not in w.merker.lesen(NR)["eingefuegt"] and any("vor der Kontrolle" in l for l in logs), logs[-3:])

# Übernehmen (Taste): nur die Marken weg, danach keine Warnung beim Schließen
w, api, uhr, logs, warn, senf_box = neu_waechter(senf=SENF)
takte(w, uhr, 1)
oeffnen(api, uhr)
takte(w, uhr, 6)
api.texte["E100"] = "Kniegelenk rechts: kein Erguss.\n" + api.texte["E100"]
w.uebernehmen_anfordern()
takte(w, uhr, 1)
t = api.texte["E100"]
check("Übernehmen: Marken entfernt, Senf-Inhalt + Diktat + IB-Lab-Sätze bleiben wörtlich",
      not M.hat_senf(t) and "Gelenkerguss" in t and "Fabella" in t and t.startswith("Kniegelenk rechts: kein Erguss.")
      and "Pes cavus links" in t, t)
check("… Log nennt die Zahl der Marken (ohne Text)", any("Übernehmen – 1 Marke(n) entfernt" in l for l in logs), logs)
api.texte["E100"] += "\nGelenkerguss mit Begleitsynovitis."      # Peter ergänzt frei
takte(w, uhr, 6)
schliessen(api)
takte(w, uhr, 2)
check("… übernommen und frei ergänzt → beim Schließen KEINE Warnung (nur die Marke zählt, nie der Inhalt)", warn == [], warn)
w.uebernehmen_anfordern()
takte(w, uhr, 1)
check("Übernehmen ohne offenes Diktat → nur Log, nichts geändert", any("kein offenes SpeechMagic-Diktat" in l for l in logs))

# ── kaiscribe-senf-titel-n1 (Peter 30.11.2026): Titelzeile je Untersuchung; Übernehmen + Wiederöffnen → nie doppelt ──
SENF_ZWEI = {"v": 4, "nr": NR, "status": "fertig", "zeit": "2026-11-30T10:00:00", "befund": "auffaellig",
             "zeilen": ["RH 31 · lws,knie2 · Osteochondrose L4/5", "RH 32 · mams, uso · Herdbefund links"],
             "weitere_laufen": False,
             "eintraege": [{"id": "f_000000000001", "status": "fertig", "art": "Röntgen", "untersuchung": "lws,knie2",
                            "befund": "auffaellig", "zeilen": ["RH 31 · lws,knie2 · Osteochondrose L4/5"]},
                           {"id": "f_000000000002", "status": "fertig", "art": "Mammo", "untersuchung": "mams, uso",
                            "befund": "auffaellig", "zeilen": ["RH 32 · mams, uso · Herdbefund links"]}]}
TITEL_ZWEI = ["LWS und Knie:", "Osteochondrose L4/5", "", "mams und uso:", "Herdbefund links"]   # befund-gliederung-mehrere-regionen-n1: Leerzeile zwischen den Untersuchungen
w, api, uhr, logs, warn, senf_box = neu_waechter(senf=SENF_ZWEI)
takte(w, uhr, 1)
oeffnen(api, uhr)
takte(w, uhr, 6)
t = api.texte["E100"]
check("senf-titel: zwei Untersuchungen im SpeechMagic-Diktat → je genau EIN Titel vor ihrem Senf",
      t.replace("\r", "").split("\n")[:7] == TITEL_ZWEI + ["", "IB Lab (FROG):"] and t.rstrip().endswith(R1)
      and t.count("LWS und Knie:") == 1 and R0 not in t, t)
w.uebernehmen_anfordern()
takte(w, uhr, 1)
t = api.texte["E100"]
check("senf-titel: Übernehmen → nur Marken weg, Titel bleibt als Zwischenüberschrift „LWS und Knie:“",
      not M.hat_senf(t) and "LWS und Knie:" in t and "mams und uso:" in t and "Osteochondrose L4/5" in t, t)
schliessen(api)
takte(w, uhr, 2)
uhr.t += 120
oeffnen(api, uhr, hwnd=101, pid=8, text=t)
takte(w, uhr, 50, 1.0)
check("senf-titel: Wiederöffnen nach Übernehmen (gleicher Merker) → nichts doppelt",
      len(api.einfuege_aufrufe) == 1 and api.texte["E101"].count("LWS und Knie:") == 1, api.einfuege_aufrufe)
# anderer PC / Merker verloren: nur die Wiedererkennung im Text schützt (neue_zeilen) – Titel zählt als „schon da“
w2, api2, uhr2, logs2, warn2, _ = neu_waechter(senf=SENF_ZWEI)
takte(w2, uhr2, 1)
oeffnen(api2, uhr2, text=t)
takte(w2, uhr2, 50, 1.0)
check("senf-titel: Wiederöffnen ohne Merker (anderer PC) → Titel + Senf erkannt, nichts eingefügt",
      api2.einfuege_aufrufe == [] and api2.texte["E100"] == t
      and any("steht schon im Diktat" in l for l in logs2), (api2.einfuege_aufrufe, logs2[-3:]))
check("senf-titel: neue_zeilen erkennt Titel ohne Marke, Titel allein im Text deckt den Senf NICHT ab",
      M.neue_zeilen([R0] + TITEL_ZWEI + [R1], M.ohne_marken("\r\n".join([R0] + TITEL_ZWEI + [R1]))) == []
      and M.neue_zeilen(TITEL_ZWEI, "LWS und Knie:\r\nmams und uso:") == ["Osteochondrose L4/5", "Herdbefund links"])

# senf-titel: Abgleich kommt später (v steigt) → nur die neue Zeile, bekannter Titel nicht noch einmal; eine neue
# Untersuchung bringt ihren Titel mit; ein Titel, dessen Zeile schon im Text steht, kommt nie allein
w, api, uhr, logs, warn, senf_box = neu_waechter(senf=SENF_ZWEI)
takte(w, uhr, 1)
oeffnen(api, uhr)
takte(w, uhr, 6)
api.texte["E100"] += "\r\nSteilstellung"                              # Peter hat das schon selbst diktiert
senf_box["d"] = dict(SENF_ZWEI, v=5, zeilen=SENF_ZWEI["zeilen"] + ["RH 33 · hws · Steilstellung"],
                     eintraege=SENF_ZWEI["eintraege"] + [{"id": "a_0123456789ab", "zeilen": ["RH 32 · Vara: Score 80"],
                                                          "abgleich": []}])
takte(w, uhr, 40, 1.0)
t = api.texte["E100"]
check("senf-titel: später v 5 → nur „Vara: Score 80“ nachgefügt; kein zweiter Titel, kein Titel allein (HWS)",
      t.count("Vara: Score 80") == 1 and t.count("mams und uso:") == 1 and "HWS:" not in t
      and len(api.einfuege_aufrufe) == 2, (t, api.einfuege_aufrufe))

# Auslöser-Datei (live L2: injizierte Tasten erreichen den keyboard-Hook nicht) → derselbe Weg wie die Taste
w, api, uhr, logs, warn, senf_box = neu_waechter(senf=SENF)
aus_datei = os.path.join(tmp, "sm_uebernehmen.txt")
w.ausloeser = aus_datei
w.existiert = lambda p, alt=w.existiert: os.path.exists(p) if p == aus_datei else alt(p)
takte(w, uhr, 1)
oeffnen(api, uhr)
takte(w, uhr, 6)
open(aus_datei, "w").write("x")
takte(w, uhr, 1)
check("Auslöser-Datei: Marken weg wie mit der Taste, Datei sofort gelöscht",
      "[SENF" not in api.texte["E100"] and "Gelenkerguss" in api.texte["E100"] and not os.path.exists(aus_datei)
      and any("Auslöser-Datei" in l for l in logs), logs)

# Sicherheitsnetz: Senf bleibt stehen, Fenster zu → Warnung + Merker senf_offen
w, api, uhr, logs, warn, senf_box = neu_waechter(senf=SENF)
takte(w, uhr, 1)
oeffnen(api, uhr)
takte(w, uhr, 6)
schliessen(api)
takte(w, uhr, 6)                                         # sm-diktatnummer-unklar-n2: Warnung erst nach FOLGE_S (keine Fortsetzung)
check("Sicherheitsnetz: [SENF]-Marke beim Schließen noch drin → Warnung mit Diktatnummer",
      len(warn) == 1 and warn[0][0] == NR and "Vorschlags-Rahmen" in warn[0][1] and "Vidieren" in warn[0][1], warn)
check("… Merker senf_offen = true (für die spätere Vidierlisten-Prüfung)", w.merker.lesen(NR)["senf_offen"] is True)

# nur kp: rg-Fenster → nichts
w, api, uhr, logs, warn, senf_box = neu_waechter(senf=SENF)
takte(w, uhr, 1)
oeffnen(api, uhr, cmd=CMD.replace("-u kp", "-u rg"), titel=TITEL.replace("User: kp", "User: rg"))
takte(w, uhr, 30, 1.0)
check("nur kp: rg öffnet SpeechMagic → nichts eingefügt, nichts gelesen", api.einfuege_aufrufe == [] and
      not any("erkannt" in l for l in logs), logs)

# getrennt schaltbar: Senf aus, IB Lab an
cfg = types.SimpleNamespace(sm_senf=[], sm_ibl=["kp"], senf_ordner="S", ibl_ablage=ABL,
                            sm_schalter_ordner=os.path.join(tmp, "Bruecke"))
w, api, uhr, logs, warn, senf_box = neu_waechter(cfg=cfg, senf=SENF)
takte(w, uhr, 1)
oeffnen(api, uhr)
takte(w, uhr, 6)
check("SM_SENF = aus, SM_IBL = kp → nur die IB-Lab-Sätze", "Pes cavus links" in api.texte["E100"]
      and "[SENF" not in api.texte["E100"], api.texte["E100"])
cfg2 = types.SimpleNamespace(sm_senf=["kp"], sm_ibl=[], senf_ordner="S", ibl_ablage=ABL,
                             sm_schalter_ordner=os.path.join(tmp, "Bruecke"))
w, api, uhr, logs, warn, senf_box = neu_waechter(cfg=cfg2, senf=SENF)
takte(w, uhr, 1)
oeffnen(api, uhr)
takte(w, uhr, 6)
check("SM_SENF = kp, SM_IBL = aus → nur der Senf", M.hat_senf(api.texte["E100"]) and "Pes cavus" not in api.texte["E100"])

# Freigabe-Datei fehlt / Notschalter liegt → nichts
for frei, aus, name in ((False, False, "Freigabe-Datei fehlt"), (True, True, "Notschalter liegt")):
    w, api, uhr, logs, warn, senf_box = neu_waechter(senf=SENF, freigabe=frei, aus=aus)
    takte(w, uhr, 1)
    oeffnen(api, uhr)
    takte(w, uhr, 10, 1.0)
    check(f"{name} → nichts eingefügt", api.einfuege_aufrufe == [])

# nicht während der Aufnahme (kaiscribe-sm-senf-diktatpause-n1: Sprachpegel statt Mikrofonanzeige)
SM_MIK = "aktiv (CASSpeechMagic.exe)"
w, api, uhr, logs, warn, senf_box = neu_waechter(senf=SENF)
api.mikro, api.pegel_wert = SM_MIK, 0.4
takte(w, uhr, 1)
oeffnen(api, uhr)
takte(w, uhr, 40, 0.5)
check("es wird gesprochen (Pegel 0,4) → wartet, fügt nichts ein (Log „es wird gesprochen“ einmal)",
      api.einfuege_aufrufe == [] and sum("es wird gesprochen" in l for l in logs) == 1, logs)
api.pegel_wert = None
takte(w, uhr, 20, 0.5)
check("Pegel nicht messbar → ebenfalls nichts (Log „nicht messbar“)", api.einfuege_aufrufe == []
      and any("Sprachpegel nicht messbar" in l for l in logs), logs)
api.pegel_wert, api.sitzungen = 0.0, 0
takte(w, uhr, 20, 0.5)
check("keine CASSpeechMagic-Aufnahmesitzung gefunden, Anzeige sagt SpeechMagic aktiv → unbekannt, nichts",
      api.einfuege_aufrufe == [])
api.sitzungen = 1
api.mikro = "aktiv (Teams.exe)"
takte(w, uhr, 20, 0.5)
check("fremde App nimmt auf (Anzeige) → nichts, auch bei stillem SpeechMagic", api.einfuege_aufrufe == []
      and any("andere App nimmt auf" in l for l in logs), logs)
api.mikro = SM_MIK
takte(w, uhr, 6, 0.5)
check("Pause (Pegel still) → jetzt eingefügt, Log „Pause erkannt“", len(api.einfuege_aufrufe) == 1
      and M.hat_senf(api.texte["E100"]) and any("Pause erkannt" in l for l in logs), logs)


# ── kaiscribe-sm-senf-diktatpause-n1 (Georg 24.11.2026, RH 105–126): CASSpeechMagic belegt das Mikrofon vom Öffnen bis
# zum Schließen → die Mikrofonanzeige meldet immer „aktiv“; Pause = Sprachpegel ≥ 2 s still UND Feld ≥ 2 s unverändert ──
def lauf(w, api, uhr, sek, schritt=0.5, sprache=None, erkennung=None):
    """sek Sekunden takten; sprache(t_rel) → Pegel; erkennung(t_rel) → True = SM schreibt gerade erkannten Text.
    → Zeitpunkte (relativ zum Öffnen) der Einfügungen."""
    zeiten = []
    for _ in range(int(sek / schritt)):
        uhr.t += schritt
        rel = uhr.t - api.t_auf
        if sprache:
            api.pegel_wert = sprache(rel)
        if erkennung and erkennung(rel):
            api.texte["E100"] = api.texte.get("E100", "") + "wort "
        n = len(api.einfuege_aufrufe)
        w.takt()
        if len(api.einfuege_aufrufe) > n:
            zeiten.append(rel)
    return zeiten


def neu_pause(text="", mik=SM_MIK):
    w, api, uhr, logs, warn, box = neu_waechter(cfg=cfg_s, senf=SENF)
    api.mikro = mik
    takte(w, uhr, 1)
    oeffnen(api, uhr, text=text)
    api.t_auf = uhr.t
    return w, api, uhr, logs


# RH 126: Georg wartet bewusst, Mikrofon „aktiv (CASSpeechMagic)“ ab dem Öffnen, kein Pegel → eingefügt
w, api, uhr, logs = neu_pause(text="Diktat vom Arzt.\r\n")
z = lauf(w, api, uhr, 10, sprache=lambda t: 0.003)
check("RH 126: Mikrofon ab dem Öffnen „aktiv (CASSpeechMagic)“, niemand spricht → eingefügt, genau einmal, ≥ 2 s nach dem Öffnen",
      len(z) == 1 and z[0] >= M.PAUSE_S and all(x in api.texte["E100"] for x in SENF_Z), (z, logs))
check("… Log „Pause erkannt (x s still …)“", any(re.search(r"Pause erkannt \(\d+\.\d s still", l) for l in logs), logs)

# Aufnahme startet 1 s nach dem Öffnen (Georg), Dauersprechen 60 s → nie
w, api, uhr, logs = neu_pause()
z = lauf(w, api, uhr, 60, sprache=lambda t: 0.0 if t < 1.0 else 0.35, erkennung=lambda t: t > 1.5)
check("Aufnahme 1 s nach dem Öffnen, 60 s Dauersprechen → nie eingefügt", z == [] and api.einfuege_aufrufe == [], (z, logs))
check("… Log „es wird gesprochen“", any("es wird gesprochen" in l for l in logs), logs)
# Sprechen mit kurzen Atempausen (≤ 1 s still) → nie
w, api, uhr, logs = neu_pause()
z = lauf(w, api, uhr, 40, sprache=lambda t: 0.0 if t < 1.0 or (t % 3.0) < 1.0 else 0.3, erkennung=lambda t: t > 1.5)
check("Sprechen mit Atempausen ≤ 1 s → nie eingefügt", z == [], (z, logs))

# Pause 3 s mitten im Diktat → eingefügt (erst wenn Pegel ≥ 2 s still UND Feld ≥ 2 s unverändert)
w, api, uhr, logs = neu_pause()
spricht = lambda t: 0.3 if 1.0 <= t < 10.0 or 13.0 <= t < 30.0 else 0.0   # noqa: E731
erk = lambda t: 1.5 <= t < 10.5 or 13.5 <= t < 30.5                          # noqa: E731  Erkennung hinkt 0,5 s nach
z = lauf(w, api, uhr, 40, sprache=spricht, erkennung=erk)
check("Pause 3 s mitten im Diktat (10–13 s) → genau einmal eingefügt, in der Pause",
      len(z) == 1 and 12.0 <= z[0] < 13.0 and len(api.einfuege_aufrufe) == 1, (z, logs))
check("… frühestens 2 s nach dem letzten Pegel und 2 s nach der letzten Textänderung",
      z and z[0] - 10.0 >= M.PAUSE_S and z[0] - 10.5 >= M.RUHE_GLEICH_S - 0.5, z)
check("… nach der Pause kein zweites Einfügen, Senf genau einmal im Text",
      api.texte["E100"].count(SENF_Z[0]) == 1, api.texte["E100"][-120:])

# Pegel still, aber die Erkennung schreibt noch (Text ändert sich) → warten, Log „Feld nicht ruhig“
w, api, uhr, logs = neu_pause()
z = lauf(w, api, uhr, 20, sprache=lambda t: 0.3 if 1.0 <= t < 3.0 else 0.0, erkennung=lambda t: 1.5 <= t < 8.0)
check("Pegel still, Erkennung schreibt noch bis 8 s → erst danach eingefügt (Feld ≥ 2 s unverändert)",
      len(z) == 1 and z[0] >= 8.0 + M.RUHE_GLEICH_S - 0.5 and any("Feld nicht ruhig" in l for l in logs), (z, logs))

# Pegel unbekannt (Core Audio nicht lesbar) → nie
w, api, uhr, logs = neu_pause()
z = lauf(w, api, uhr, 30, sprache=lambda t: None)
check("Pegel unbekannt → nie eingefügt", z == [], (z, logs))
# ein einzelner stiller Wert nach „unbekannt“ reicht nicht: Pause beginnt erst mit der ersten gültigen Messung
w, api, uhr, logs = neu_pause()
z = lauf(w, api, uhr, 10, sprache=lambda t: None if t < 5.0 else 0.0)
check("nach „unbekannt“ zählt die Pause erst ab der ersten stillen Messung (≥ 2 s danach)",
      len(z) == 1 and z[0] >= 5.0 + M.PAUSE_S - 0.5, (z, logs))

# RH 58 (SpeechMagic überschreibt das Einfügen 1 s später) mit Mikrofon „aktiv (CASSpeechMagic)“ → Kontrolle fängt es ab
w, _, uhr, logs, warn, box = neu_waechter(cfg=cfg_s, senf=SENF)
api = Laedt(uhr, schlucken=1, sofort=False)
api.mikro = SM_MIK
w.api = api
takte(w, uhr, 1)
oeffnen_l(api, uhr)
api.t_auf = uhr.t
lauf(w, api, uhr, 30, sprache=lambda t: 0.0)
t = api.texte["E100"]
check("RH 58 bei SpeechMagic-Mikrofon „aktiv“: überschrieben → Kontrolle, erneut in der Pause, am Ende genau einmal",
      len(api.einfuege_aufrufe) == 2 and t.count(SENF_Z[0]) == 1
      and any(f"nicht mehr im Text – Versuch 1/{M.VERSUCHE}" in l for l in logs), (t, logs))
# … während des Wiederholungs-Abstands wird gesprochen → zweiter Versuch erst in der nächsten Pause
w, _, uhr, logs, warn, box = neu_waechter(cfg=cfg_s, senf=SENF)
api = Laedt(uhr, schlucken=1, sofort=False)
api.mikro = SM_MIK
w.api = api
takte(w, uhr, 1)
oeffnen_l(api, uhr)
api.t_auf = uhr.t
z = lauf(w, api, uhr, 40, sprache=lambda t: 0.3 if 4.0 <= t < 20.0 else 0.0)
check("RH 58 + Sprechen ab 4 s: Wiederholung nie während gesprochen wird, erst in der Pause danach",
      len(z) == 2 and z[1] >= 20.0 + M.PAUSE_S - 0.5 and api.texte["E100"].count(SENF_Z[0]) == 1, (z, logs))
check("Pegel-Messung nur, solange etwas einzufügen ist (nicht dauernd)",
      api.pegel_aufrufe < 40 / 0.5, api.pegel_aufrufe)
check("Win32.pegel: Core Audio nicht lesbar (hier: kein Windows) → (None, 0) = unbekannt, nie Ausnahme",
      M.Win32.pegel(types.SimpleNamespace(_sm_pids={7}, _pids=lambda: [7])) == (None, 0))
check("Selbsttest zeigt den Sprachpegel (für die Abnahme am PC)",
      "pegel={api.pegel()}" in (ROOT / "source_code/RaKScribe.py").read_text(encoding="utf-8"))
check("Konstanten: Pause 2 s, Feld 2 s, Schwelle < 0,05", M.PAUSE_S == 2.0 and M.RUHE_GLEICH_S == 2.0
      and 0 < M.PEGEL_STILL < 0.05)

# ── sm-pause-pegel-rg-n1 (15.12.2026, Georg RH 39): Grundrauschen ~0,02 → 3× geöffnet, nie „Pause erkannt“ ──────────
# Schwelle einstellbar (config.ini PEGEL_STILL, je Kürzel PEGEL_STILL_<kürzel>) + adaptiver Rauschboden je Diktat
check("rauschboden: < 6 Peaks → None; 20.-Perzentil der letzten 10 s (ältere zählen nicht)",
      M.rauschboden([(0, 0.02)] * 5, 0) is None
      and M.rauschboden([(t, v) for t, v in enumerate([0.019, 0.021, 0.022, 0.025, 0.03, 0.4, 0.5, 0.3, 0.2, 0.6])], 9)
      == 0.021
      and M.rauschboden([(-30 + i, 0.5) for i in range(10)] + [(i, 0.02) for i in range(6)], 5) == 0.02)
check("still_schwelle: max(Schwelle, Boden × 1,6), gedeckelt bei 0,06; ohne Boden = Schwelle",
      M.still_schwelle(0.02, None) == 0.02 and abs(M.still_schwelle(0.02, 0.021) - 0.0336) < 1e-9
      and M.still_schwelle(0.035, 0.018) == 0.035 and M.still_schwelle(0.02, 0.3) == M.PEGEL_DECKEL
      and M.still_schwelle(0.2, None) == M.PEGEL_DECKEL and M.PEGEL_DECKEL == 0.06)

pp = os.path.join(tmp, "pegel.ini")
open(pp, "w", encoding="utf-8").write("[SETTINGS]\nPEGEL_STILL_rg = 0,035\nPEGEL_STILL_mh = 0.2\nPEGEL_STILL_xy = abc\n")
c = C.load_config(pp)
check("config: PEGEL_STILL Standard 0.02; PEGEL_STILL_rg = 0,035 (Komma) → rg 0.035; > 0,06 gedeckelt; Unsinn ignoriert, "
      "beides mit Warnung", C.Config().sm_pegel_still == 0.02 and c.sm_pegel_still == 0.02
      and c.sm_pegel_still_kuerzel == {"rg": 0.035, "mh": 0.06}
      and sum("PEGEL_STILL_" in x for x in c.warnungen) == 2, (c.sm_pegel_still_kuerzel, c.warnungen))
open(pp, "w", encoding="utf-8").write("[SETTINGS]\nPEGEL_STILL = 0.025\nPEGEL_STILL_RG = 0.04\n")
check("config: PEGEL_STILL = 0.025 gilt für alle; Kürzel groß geschrieben → klein; pegel_still_lesen liest neu; "
      "Datei fehlt → None", C.pegel_still_lesen(pp) == (0.025, {"rg": 0.04})
      and C.load_config(pp).sm_pegel_still == 0.025 and C.pegel_still_lesen(pp + ".fehlt") is None)
check("config.ini-Beispiel nennt PEGEL_STILL und PEGEL_STILL_rg",
      "# PEGEL_STILL = 0.02" in (ROOT / "config.ini").read_text(encoding="utf-8")
      and "# PEGEL_STILL_rg = 0.035" in (ROOT / "config.ini").read_text(encoding="utf-8"))

CMD_RG = CMD.replace("-u kp", "-u rg")
TITEL_RG = TITEL.replace("User: kp", "User: rg")
RAUSCHEN = (0.021, 0.030, 0.019, 0.022, 0.025, 0.020, 0.028, 0.018)     # Georg 15.12.: Peaks 0,016–0,030 ohne Sprache


def rauschen(t):
    return RAUSCHEN[int(round(t * 2)) % len(RAUSCHEN)]


def neu_pegel(kuerzel="rg", standard=0.02, je=None, pegel_lesen=None, text=""):
    cfg = types.SimpleNamespace(sm_senf=["kp", "rg"], sm_ibl=[], senf_ordner="S", ibl_ablage=ABL,
                                sm_schalter_ordner=os.path.join(tmp, "Bruecke"), sm_pegel_still=standard,
                                sm_pegel_still_kuerzel=dict(je or {}))
    w, api, uhr, logs, warn, box = neu_waechter(cfg=cfg, senf=SENF)
    w.pegel_lesen = pegel_lesen
    api.mikro = SM_MIK
    takte(w, uhr, 1)
    if kuerzel == "rg":
        oeffnen(api, uhr, cmd=CMD_RG, titel=TITEL_RG, text=text)
    else:
        oeffnen(api, uhr, text=text)
    api.t_auf = uhr.t
    return w, api, uhr, logs


# Gegenprobe: ohne Rauschboden (alte feste Schwelle 0,02) wäre RH 39 nie eingefügt worden
alt = M.RAUSCH_MIN_PROBEN
M.RAUSCH_MIN_PROBEN = 10 ** 6
w, api, uhr, logs = neu_pegel(text="Diktat vom Arzt.\r\n")
z = lauf(w, api, uhr, 100, sprache=rauschen)
M.RAUSCH_MIN_PROBEN = alt
check("RH 39 nachgestellt, alte feste Schwelle 0,02: Grundrauschen 0,018–0,030 → 100 s nie „Pause erkannt“ (Fehlerbild)",
      z == [] and any("es wird gesprochen (Peak 0.0" in l for l in logs), (z, logs[-3:]))
# rg mit PEGEL_STILL_rg = 0.035 → eingefügt, Log nennt Schwelle und Rauschboden
w, api, uhr, logs = neu_pegel(je={"rg": 0.035}, text="Diktat vom Arzt.\r\n")
z = lauf(w, api, uhr, 30, sprache=rauschen)
check("RH 39 mit PEGEL_STILL_rg = 0.035: Grundrauschen → eingefügt (genau einmal, ≥ 2 s nach dem Öffnen)",
      len(z) == 1 and z[0] >= M.PAUSE_S and api.texte["E100"].count(SENF_Z[1]) == 1, (z, logs))
check("… Log „Pause erkannt (… Schwelle 0.035, Rauschboden 0.0xx)“",
      any(re.search(r"Pause erkannt \(.*Schwelle 0\.035, Rauschboden (–|0\.0[12]\d)\)", l) for l in logs), logs)
# ohne Kürzel-Wert, nur adaptiv: Rauschboden × 1,6 hebt die Schwelle über Georgs Grundrauschen
w, api, uhr, logs = neu_pegel(text="Diktat vom Arzt.\r\n")
z = lauf(w, api, uhr, 30, sprache=rauschen)
check("RH 39 nur mit Rauschboden (Schwelle 0,02): eingefügt, sobald ≥ 6 Peaks gemessen sind (Boden × 1,6 > 0,030)",
      len(z) == 1 and z[0] <= 10 and any(re.search(r"Pause erkannt .*Schwelle 0\.03\d, Rauschboden 0\.0", l)
                                          for l in logs), (z, logs))
# kp bleibt bei 0,02, auch wenn rg 0,035 hat
w, api, uhr, logs = neu_pegel(kuerzel="kp", je={"rg": 0.035})
check("Schwelle je Kürzel: kp → Standard 0.02, rg → 0.035, unbekannt → Standard; nie über 0,06",
      w.pegel_basis("kp") == 0.02 and w.pegel_basis("rg") == 0.035 and w.pegel_basis("RG") == 0.035
      and w.pegel_basis("xy") == 0.02 and neu_pegel(je={"rg": 0.5})[0].pegel_basis("rg") == M.PEGEL_DECKEL)

# Sicherheit: Georg spricht (0,1–0,4) mit Grundrauschen in den Wortlücken → nie eingefügt (Schwelle höchstens 0,06)
w, api, uhr, logs = neu_pegel(je={"rg": 0.035})
sprechen = lambda t: rauschen(t) if t < 1.0 or (t % 3.0) >= 2.0 else (0.1, 0.25, 0.4, 0.15)[int(t * 2) % 4]  # noqa: E731
z = lauf(w, api, uhr, 60, sprache=sprechen, erkennung=lambda t: t > 1.5)
s_rg = next(x for x in w.sitzungen.values() if x is not None)
check("Sprechen 0,1–0,4 mit 1-s-Lücken im Grundrauschen, 60 s → nie eingefügt; Schwelle blieb ≤ 0,06",
      z == [] and s_rg.schwelle <= M.PEGEL_DECKEL, (z, s_rg.schwelle, logs[-3:]))
check("… Log „es wird gesprochen (Peak …, Schwelle …, Rauschboden …)“",
      any(re.search(r"es wird gesprochen \(Peak 0\.\d{3}, Schwelle 0\.0\d\d, Rauschboden", l) for l in logs), logs)
# Sprechen bis 20 s, dann Pause im Grundrauschen (Erkennung fertig bei 20,5 s) → in der Pause eingefügt
w, api, uhr, logs = neu_pegel(je={"rg": 0.035})
z = lauf(w, api, uhr, 40, sprache=lambda t: (0.3 if 1.0 <= t < 20.0 else rauschen(t)), erkennung=lambda t: 1.5 <= t < 20.5)
check("Sprechen bis 20 s, danach Grundrauschen → eingefügt nach ≥ 2 s Pegel-Stille und ≥ 2 s ruhigem Feld",
      len(z) == 1 and z[0] >= 20.0 + M.PAUSE_S and z[0] >= 20.5 + M.RUHE_GLEICH_S - 0.5, (z, logs))
# lauter Raum über dem Deckel (0,07) → nie (Sprache und Rauschen nicht mehr trennbar)
w, api, uhr, logs = neu_pegel(je={"rg": 0.035})
z = lauf(w, api, uhr, 30, sprache=lambda t: 0.07)
check("Grundrauschen 0,07 (über dem Deckel 0,06) → nie eingefügt", z == [], (z, logs[-2:]))

# config.ini wird alle 30 s neu gelesen: PEGEL_STILL_rg erst später eingetragen → wirkt ohne Neustart
box_cfg = {"w": (0.02, {})}
M_alt = M.RAUSCH_MIN_PROBEN
M.RAUSCH_MIN_PROBEN = 10 ** 6                    # nur die eingestellte Schwelle prüfen
w, api, uhr, logs = neu_pegel(pegel_lesen=lambda: box_cfg["w"], text="Diktat vom Arzt.\r\n")
z1 = lauf(w, api, uhr, 20, sprache=rauschen)
box_cfg["w"] = (0.02, {"rg": 0.035})
z2 = lauf(w, api, uhr, 45, sprache=rauschen)
M.RAUSCH_MIN_PROBEN = M_alt
check("config.ini neu gelesen (alle 30 s): PEGEL_STILL_rg nachgetragen → ohne Neustart eingefügt, Log „Stille-Schwelle … neu“",
      z1 == [] and len(z2) == 1 and any("Stille-Schwelle aus config.ini neu: Standard 0.020, rg 0.035" in l for l in logs),
      (z1, z2, logs[-4:]))
w.pegel_lesen = lambda: None
w._pegel_cfg = (w._pegel_cfg[0], uhr.t - 60)     # Lesen fällig
check("config.ini nicht lesbar (None) → letzter Stand bleibt",
      w.pegel_basis("rg") == 0.035 and w._pegel_cfg[1] == uhr.t, w._pegel_cfg)
check("Wächter-Prozess liest die Schwellen aus config.ini neu und nennt sie in der Startzeile",
      "pegel_lesen=lambda: _cfg.pegel_still_lesen(CONFIG_FILE_PATH)" in (ROOT / "source_code/RaKScribe.py").read_text(
          encoding="utf-8") and "_sme.schwellen_text(CFG)" in (ROOT / "source_code/RaKScribe.py").read_text(encoding="utf-8"))
check("Startzeile: „Stille-Schwelle 0.020, rg 0.035 + Rauschboden“; cfg ohne Felder → Standard",
      M.schwellen_text(types.SimpleNamespace(sm_pegel_still=0.02, sm_pegel_still_kuerzel={"rg": 0.035}))
      == "Stille-Schwelle 0.020, rg 0.035 + Rauschboden"
      and M.schwellen_text(types.SimpleNamespace()) == "Stille-Schwelle 0.020 + Rauschboden")

# Senf kommt später: läuft → fertig (nachladen alle 15 s)
w, api, uhr, logs, warn, senf_box = neu_waechter(senf=dict(SENF, status="laeuft"))
takte(w, uhr, 1)
oeffnen(api, uhr, text="Diktat begonnen.")
takte(w, uhr, 6)
n_ibl = len(api.einfuege_aufrufe)
senf_box["d"] = SENF
takte(w, uhr, 20, 1.0)
check("Senf läuft beim Öffnen → IB Lab sofort, Senf nach dem Nachladen (eigenes Einfügen)",
      n_ibl == 1 and len(api.einfuege_aufrufe) == 2 and M.hat_senf(api.einfuege_aufrufe[1][1])
      and "Pes cavus" not in api.einfuege_aufrufe[1][1], api.einfuege_aufrufe)
check("… Umbruch vor dem Block, wenn schon Diktat dasteht", api.einfuege_aufrufe[0][1].startswith("\r\n"))
# kein Senf nach 10 min → aufgeben
w, api, uhr, logs, warn, senf_box = neu_waechter(cfg=cfg2, senf=None)
takte(w, uhr, 1)
oeffnen(api, uhr)
for _ in range(45):
    uhr.t += 15
    w.takt()
check("kein Senf nach 10 min → aufgegeben, nichts eingefügt, kein Dauer-Nachladen",
      api.einfuege_aufrufe == [] and any("kein Senf" in l for l in logs), logs[-3:])

# Diktatnummer unklar: Fenster ohne passenden frischen Start (residenter Prozess von früher, Startprozess verpasst)
w, api, uhr, logs, warn, senf_box = neu_waechter(senf=SENF)
api.procs.append((7, uhr.t - 3600, CMD))           # residenter Prozess, Befehlszeile einer alten Nummer
takte(w, uhr, 1)
api.wins.append((100, 7, TITEL))
api.texte["E100"] = ""
takte(w, uhr, 10, 1.0)
check("Fenster eines alten (residenten) Prozesses → Nummer unklar, nichts eingefügt",
      api.einfuege_aufrufe == [] and any("unklar" in l for l in logs), logs)
# residenter Prozess + frischer Startprozess mit neuer Nummer → die neue gilt
w, api, uhr, logs, warn, senf_box = neu_waechter(senf=SENF)
api.procs.append((7, uhr.t - 3600, CMD.replace("-n 31", "-n 5")))
takte(w, uhr, 1)
api.procs.append((9, uhr.t - 0.3, CMD))            # Startprozess (endet gleich wieder)
takte(w, uhr, 1)
api.procs = [p for p in api.procs if p[0] != 9]
api.wins.append((100, 7, TITEL))
api.texte["E100"] = ""
takte(w, uhr, 6)
check("residenter Prozess übernimmt: Befehlszeile des kurzen Startprozesses zählt (Nr 031, nicht 005)",
      len(api.einfuege_aufrufe) == 1 and any(NR in l and "erkannt" in l for l in logs), logs)
# Live 21.11. (L1, Diktat 036): Startprozess lebt kürzer als ein Takt – nur die Startwache (50 ms) sieht ihn
w, api, uhr, logs, warn, senf_box = neu_waechter(senf=SENF)
api.procs.append((7, uhr.t - 3600, CMD.replace("-n 31", "-n 5")))
takte(w, uhr, 1)
check("Startwache nur bei Freigabe aktiv", w.schnell() is True)
uhr.t += 0.05
api.procs.append((9, uhr.t - 0.02, CMD))
w.starts_erfassen()                                # zwischen zwei Takten
api.procs = [p for p in api.procs if p[0] != 9]    # nach 0,2 s wieder weg
uhr.t += 0.2
api.wins.append((100, 7, TITEL))
api.texte["E100"] = ""
takte(w, uhr, 6)
check("… Startprozess nur zwischen zwei Takten sichtbar → Nummer trotzdem richtig, eingefügt",
      len(api.einfuege_aufrufe) == 1 and any(NR in l and "erkannt" in l for l in logs), logs)
w2, *_ = neu_waechter(senf=SENF, freigabe=False)
w2.takt()
check("Startwache ohne Freigabe aus (keine Prozessliste alle 50 ms)", w2.schnell() is False)

# KaiScribe startet, während schon ein Diktat offen ist → dieses Fenster nie
w, api, uhr, logs, warn, senf_box = neu_waechter(senf=SENF)
oeffnen(api, uhr)
takte(w, uhr, 10, 1.0)
check("Diktat war schon vor KaiScribe offen → nicht angefasst", api.einfuege_aufrufe == [])
# steht schon da (z. B. von Hand kopiert) → nur merken
w, api, uhr, logs, warn, senf_box = neu_waechter(cfg=cfg2, senf=SENF)
takte(w, uhr, 1)
oeffnen(api, uhr, text="Diktat.\n" + "\n".join(M.senf_zeilen(SENF)[1]) + "\n")
takte(w, uhr, 6)
check("Senf steht schon im Diktat → nicht doppelt, nur gemerkt", api.einfuege_aufrufe == []
      and "senf" in w.merker.lesen(NR)["eingefuegt"], logs)
# Merker nicht schreibbar → nie einfügen
w, api, uhr, logs, warn, senf_box = neu_waechter(senf=SENF, ordner=os.path.join(tmp, "datei_statt_ordner"))
open(os.path.join(tmp, "datei_statt_ordner"), "w").write("x")
takte(w, uhr, 1)
oeffnen(api, uhr)
takte(w, uhr, 6)
check("Merker nicht schreibbar → nichts eingefügt (lieber nichts als doppelt)", api.einfuege_aufrufe == []
      and any("Merker nicht schreibbar" in l for l in logs), logs)


# Fehler im Fenster → still nichts, Takt läuft weiter
class Kaputt(Api):
    def einfuegen(self, edit, text):
        raise RuntimeError("weg")


w, api, uhr, logs, warn, senf_box = neu_waechter(senf=SENF)
w.api = api = Kaputt(uhr)
takte(w, uhr, 1)
oeffnen(api, uhr)
takte(w, uhr, 6)
check("Fehler beim Einfügen → nichts, Log, kein Absturz", any("Fehler RuntimeError" in l for l in logs), logs)

# Thread: Takt alle 0,5 s, dazwischen Startwache alle 50 ms (nur wenn schnell())
class Zaehler:
    def __init__(self):
        self.takte, self.erfasst = 0, 0
        self.merker = types.SimpleNamespace(aufraeumen=lambda: 0)

    def takt(self):
        self.takte += 1

    def schnell(self):
        return True

    def starts_erfassen(self):
        self.erfasst += 1


import time as _t  # noqa: E402
# sm-senf-laenge-n1: macOS bündelt Timer unter Last (Event.wait(0.05) dauerte 0,23 s) → Erwartung an die gemessene
# Wartegenauigkeit dieses Rechners anpassen (Windows/CI: ~0,05 s → wie bisher ≥ 10)
_e, _t0 = __import__("threading").Event(), _t.monotonic()
for _ in range(5):
    _e.wait(M.STARTWACHE_S)
_g = max(M.STARTWACHE_S, (_t.monotonic() - _t0) / 5)
z = Zaehler()
th = M.Thread(z, log=lambda *a: None).start()
_t.sleep(1.2)
th.stop()
_soll = max(1, min(10, int(0.6 / _g)))
check(f"Thread: ~2 Takte in 1,2 s, dazwischen ≥ {_soll}× Startwache", 2 <= z.takte <= 4 and z.erfasst >= _soll,
      (z.takte, z.erfasst, round(_g, 3)))

# Merker lokal + X: (Wiederöffnen an einem anderen PC)
lok1, lok2, xo = tempfile.mkdtemp(), tempfile.mkdtemp(), tempfile.mkdtemp()
m1, m2 = M.Merker(lok1, xo), M.Merker(lok2, xo)
m1.schreiben(NR, ["senf"])
check("Merker: zweiter PC (anderer lokaler Ordner) sieht den Eintrag über X:", "senf" in m2.lesen(NR)["eingefuegt"])
alt = os.path.join(lok1, "20261101001.json")
open(alt, "w").write("{}")
os.utime(alt, (0, 0))
check("Merker: lokale Einträge älter als 14 Tage werden aufgeräumt", m1.aufraeumen() == 1 and not os.path.exists(alt))


# ───────────────────────────── Teil 3: Win32-Einfügen (Attrappen) ─────────────────────────────
class Clip:
    CF_UNICODETEXT = 13

    def __init__(self):
        self.daten = {13: "Arzt-Text", 49999: b"Format des Arztes"}
        self.offen = False
        self.log = []

    def OpenClipboard(self):
        assert not self.offen
        self.offen = True

    def CloseClipboard(self):
        self.offen = False

    def EnumClipboardFormats(self, f):
        ks = sorted(self.daten)
        if f == 0:
            return ks[0] if ks else 0
        i = ks.index(f) + 1
        return ks[i] if i < len(ks) else 0

    def GetClipboardData(self, f):
        return self.daten[f]

    def EmptyClipboard(self):
        self.daten = {}

    def SetClipboardData(self, f, d):
        self.daten[f] = d


clip = Clip()
sys.modules["win32clipboard"] = clip
wi = object.__new__(M.Win32)
gesendet = []
feld = {"text": "Diktat.", "sel": (3, 5)}


def sende(h, msg, wp=0, lp=0, frist=2000):
    gesendet.append((msg, wp, lp))
    if msg == 0x00B0:
        a, e = feld["sel"]
        return a | (e << 16)
    if msg == 0x00B1:
        feld["sel"] = (min(wp, len(feld["text"])), min(lp, len(feld["text"])))
        return 0
    if msg == 0x0302:
        a, e = feld["sel"]
        feld["text"] = feld["text"][:a] + clip.daten[13] + feld["text"][e:]
        feld["sel"] = (a + len(clip.daten[13]),) * 2
        return 0
    return 0


wi._sende = sende
ok, grund = wi.einfuegen(42, "\r\n[SENF] unauffällig")
check("Win32: Text landet am ENDE (nicht an der Cursorstelle des Arztes)", ok and feld["text"] == "Diktat.\r\n[SENF] unauffällig",
      (ok, grund, feld))
check("Win32: Markierung des Arztes danach exakt wie vorher (3–5)", feld["sel"] == (3, 5), feld)
check("Win32: Zwischenablage danach wie vorher (Text + eigenes Format), Zwischenablage geschlossen",
      clip.daten == {13: "Arzt-Text", 49999: b"Format des Arztes"} and not clip.offen, clip.daten)
check("Win32: Reihenfolge Markierung lesen → ans Ende → WM_PASTE → Markierung zurück",
      [g[0] for g in gesendet] == [0x00B0, 0x00B1, 0x0302, 0x00B1], gesendet)
check("Win32: Text nicht lesbar → genau EIN WM_PASTE (nie doppelt)", sum(g[0] == 0x0302 for g in gesendet) == 1, gesendet)


def sende_haengt(h, msg, wp=0, lp=0, frist=2000):
    return None if msg == 0x0302 else sende(h, msg, wp, lp, frist)


wi._sende = sende_haengt
feld.update(text="Diktat.", sel=(7, 7))
ok, grund = wi.einfuegen(42, "x")
check("Win32: Fenster antwortet nicht → (False, Grund), Zwischenablage trotzdem zurück",
      not ok and "antwortet" in grund and clip.daten[13] == "Arzt-Text", (ok, grund))
wi._sende = lambda *a, **k: 0xFFFFFFFF
check("Win32: Markierung nicht lesbar (Text > 64k) → nichts", wi.einfuegen(42, "x") == (False, "Markierung nicht lesbar"))

# Übernehmen in Win32: RichEdit zählt Absätze als ein Zeichen (\r), WM_GETTEXT liefert \r\n
class Feld:
    def __init__(self, text, sel, crlf_intern=False):
        self.t = text.replace("\r\n", "\n").replace("\n", "\r\n" if crlf_intern else "\r")
        self.sel, self.crlf, self.undo = sel, crlf_intern, []

    def gettext(self):
        return self.t if self.crlf else self.t.replace("\r", "\r\n")

    def sende(self, h, msg, wp=0, lp=0, frist=2000):
        if msg == 0x00B0:
            return self.sel[0] | (self.sel[1] << 16)
        if msg == 0x00B1:
            self.sel = (wp, lp)
        if msg == 0x0303:
            a, e = self.sel
            self.undo.append(self.t)
            self.t = self.t[:a] + self.t[e:]
            self.sel = (a, a)
        if msg == 0x00C7 and self.undo:
            self.t = self.undo.pop()
        return 0


for crlf in (False, True):
    f = Feld("Diktat.\r\n[SENF] Gelenkerguss\r\n[SENF] Fabella", (3, 3), crlf_intern=crlf)
    wi2 = object.__new__(M.Win32)
    wi2._sende = f.sende
    wi2.text = lambda edit, f=f: f.gettext()
    ok, n, grund = wi2.marken_entfernen(1, (M.SENF_FOLGE, M.MARKE_KURZ))
    check(f"Win32 Übernehmen ({'CRLF' if crlf else 'CR'} intern): 2 Marken weg, Text sonst gleich, Cursor (3) unverändert",
          ok and n == 2 and f.gettext().replace("\r\n", "\n").replace("\r", "\n") == "Diktat.\nGelenkerguss\nFabella"
          and f.sel == (3, 3), (ok, n, grund, repr(f.gettext()), f.sel))
f = Feld("[SENF] Erguss\r\nDiktat", (20, 20))
wi2._sende, wi2.text = f.sende, (lambda edit, f=f: f.gettext())
ok, n, grund = wi2.marken_entfernen(1, (M.SENF_FOLGE, M.MARKE_KURZ))
check("Win32 Übernehmen: Cursor hinter der Marke rückt um die gelöschten Zeichen nach vorn",
      ok and f.sel == (20 - len(M.SENF_FOLGE),) * 2, (ok, f.sel))


class Stur(Feld):
    def sende(self, h, msg, wp=0, lp=0, frist=2000):
        if msg == 0x0303:              # löscht das Falsche
            self.undo.append(self.t)
            self.t = self.t[1:]
            return 0
        return Feld.sende(self, h, msg, wp, lp, frist)


f = Stur("Diktat.\r\n[SENF] Erguss", (0, 0))
wi2._sende, wi2.text = f.sende, (lambda edit, f=f: f.gettext())
vorher = f.gettext()
ok, n, grund = wi2.marken_entfernen(1, (M.SENF_FOLGE, M.MARKE_KURZ))
check("Win32 Übernehmen: Text weicht nach dem Löschen ab → Rückgängig, Text unverändert, ok=False",
      not ok and n == 0 and f.gettext() == vorher, (ok, n, grund, f.gettext()))


# ── senf-je-untersuchung-n1 Nachtrag 2: Win32 – Übernehmen löscht genau die Rahmenzeilen, Nachfügen VOR die Endzeile ──
class FeldP(Feld):
    def sende(self, h, msg, wp=0, lp=0, frist=2000):
        if msg == 0x0302:                                  # WM_PASTE an der Markierung
            a, e = self.sel
            ein = clip.daten[13].replace("\r\n", "\n").replace("\n", "\r\n" if self.crlf else "\r").rstrip("\r\n")   # wie das echte Fenster
            self.undo.append(self.t)
            self.t = self.t[:a] + ein + self.t[e:]
            self.sel = (a + len(ein),) * 2
            return 0
        return Feld.sende(self, h, msg, wp, lp, frist)


R0, R1 = M.rahmen()
for crlf in (False, True):
    f = FeldP(f"Diktat.\r\n{R0}\r\nLWS:\r\nBefund: Osteochondrose\r\nErgebnis: Osteochondrosis.\r\n{R1}", (3, 3), crlf)
    wi2 = object.__new__(M.Win32)
    wi2._sende, wi2.text = f.sende, (lambda edit, f=f: f.gettext())
    ok, n, grund = wi2.marken_entfernen(1, M.uebernehmen_marken())
    t = f.gettext().replace("\r\n", "\n").replace("\r", "\n")
    check(f"Win32 Übernehmen Rahmen ({'CRLF' if crlf else 'CR'} intern): genau Start- und Endzeile weg, Inhalt bleibt",
          ok and n == 2 and t == "Diktat.\nLWS:\nBefund: Osteochondrose\nErgebnis: Osteochondrosis." and f.sel == (3, 3),
          (ok, n, grund, repr(t)))
    clip.daten = {13: "Arzt-Text"}
    f = FeldP(f"Diktat.\r\n{R0}\r\nLWS:\r\nOsteochondrose\r\n{R1}\r\nNachdiktat", (66, 66), crlf)
    wi2._sende, wi2.text = f.sende, (lambda edit, f=f: f.gettext())
    ok, grund = wi2.einfuegen_vor(1, "Vara: x\r\nIB Lab: y", R1)
    t = f.gettext().replace("\r\n", "\n").replace("\r", "\n")
    check(f"Win32 einfuegen_vor ({'CRLF' if crlf else 'CR'} intern): neue Zeilen VOR die Endzeile, nie ein zweiter Rahmen, "
          f"Zwischenablage + Markierung (verschoben) zurück",
          ok and t == f"Diktat.\n{R0}\nLWS:\nOsteochondrose\nVara: x\nIB Lab: y\n{R1}\nNachdiktat"
          and clip.daten == {13: "Arzt-Text"} and f.sel[0] > 66, (ok, grund, repr(t), f.sel, clip.daten))
f = FeldP("Diktat ohne Rahmen", (0, 0))
wi2._sende, wi2.text = f.sende, (lambda edit, f=f: f.gettext())
check("Win32 einfuegen_vor: kein Rahmen im Text → nichts, ok=False",
      wi2.einfuegen_vor(1, "x", R1) == (False, "Rahmen-Ende nicht gefunden") and f.gettext() == "Diktat ohne Rahmen")
for crlf in (False, True):
    for zeile, idx, soll in ((R1, None, f"Neu\n{R1}"), ("A", 0, f"Neu\nA\n{R1}"), ("", 1, f"A\nNeu\n\n{R1}")):
        start = R1 if zeile == R1 else f"A\r\n{R1}" if idx == 0 else f"A\r\n\r\n{R1}"
        f = FeldP(start, (0, 0), crlf)
        wi2._sende, wi2.text = f.sende, (lambda edit, f=f: f.gettext())
        ok, grund = wi2.einfuegen_vor(1, "Neu", zeile, idx)
        t = f.gettext().replace("\r\n", "\n").replace("\r", "\n")
        check(f"Win32 einfuegen_vor verschluckter End-Umbruch ({'CRLF' if crlf else 'CR'}, Zeile {idx}): eigene Zeile",
              ok and t == soll, (ok, grund, repr(t)))
del sys.modules["win32clipboard"]

# ── Nachtrag 2: Rahmen-Logik ohne Windows ──
check("ohne_marken: Rahmenzeilen samt Umbruch weg (CRLF/LF, beide Arten), alte [SENF]-Marken weg, Inhalt bleibt",
      M.ohne_marken(f"A\r\n{R0}\r\nLWS:\r\nErguss\r\n{R1}") == "A\r\nLWS:\r\nErguss"
      and M.ohne_marken(f"A\n{R0}\nErguss\n{R1}\nB") == "A\nErguss\nB"
      and M.ohne_marken("A\n----- Senf -----\nErguss\n----- Senf Ende -----") == "A\nErguss"
      and M.ohne_marken("A\n[SENF] Erguss") == "A\nErguss")
check("hat_senf: Start- ODER Endzeile (jede Art) oder alte [SENF-Marke; Inhalt allein nicht",
      M.hat_senf(R0) and M.hat_senf("x\n" + R1) and M.hat_senf("----- Senf Ende -----") and M.hat_senf("[SENF] x")
      and not M.hat_senf("LWS:\nErguss\nSenf ist gut"))
check("neue_zeilen: Rahmenzeilen zählen nie als neu (nach Übernehmen kein leerer Rahmen)",
      M.neue_zeilen([R0, "Erguss", R1], "Diktat\nErguss") == [] and M.neue_zeilen([R0, "Erguss", R1], "") == ["Erguss"])
check("rahmen_ende_im_text: nur als eigene Zeile, letzte gewinnt",
      M.rahmen_ende_im_text(f"x\n{R1}\n") == R1 and M.rahmen_ende_im_text(f"x {R1} y") is None
      and M.rahmen_ende_im_text("a\n----- Senf Ende -----") == "----- Senf Ende -----")

# Ablauf: Einfügen → Abgleich später → Zeile VOR die Endzeile → Übernehmen → keine Warnung → Wiederöffnen nichts doppelt
SENF_B = {"v": 1, "nr": NR, "status": "fertig", "zeit": "2026-11-30T10:00:00", "befund": "auffaellig",
          "zeilen": ["RH 31 · lws · Befund: Osteochondrose L5/S1", "RH 31 · lws · Ergebnis: Osteochondrosis L5/S1.",
                     "RH 31 · bü · unauffällig"], "weitere_laufen": False,
          "eintraege": [{"id": "f_000000000001", "status": "fertig", "art": "Röntgen", "untersuchung": "lws,bü",
                         "befund": "auffaellig", "zeilen": ["x"]}]}
cfg_n = types.SimpleNamespace(sm_senf=["kp"], sm_ibl=[], senf_ordner="S", ibl_ablage=ABL,
                              sm_schalter_ordner=os.path.join(tmp, "Bruecke"))
w, api, uhr, logs, warn, senf_box = neu_waechter(cfg=cfg_n, senf=SENF_B)
takte(w, uhr, 1)
oeffnen(api, uhr, text="Diktat vom Arzt.")
takte(w, uhr, 6)
t = api.texte["E100"].replace("\r", "")
check("Nachtrag 2: SpeechMagic bekommt EINEN Rahmen, darin Titel/Befund/Ergebnis und „bü: unauffällig“, keine [SENF]",
      t == f"Diktat vom Arzt.\n\nLWS:\nBefund: Osteochondrose L5/S1\nErgebnis: Osteochondrosis L5/S1.\n"
           f"\nbü: unauffällig\n{R1}", t)
senf_box["d"] = dict(SENF_B, v=2, eintraege=SENF_B["eintraege"] + [{"id": "a_0123456789ab", "zeilen": [],
                                                                      "abgleich": [{"art": "zusatz", "text": "IB Lab: KL 3 re."}]}])
api.texte["E100"] += "\nNachdiktat des Arztes"
takte(w, uhr, 40, 1.0)
t = api.texte["E100"].replace("\r", "")
check("Nachtrag 2: Abgleich später → neue Zeile VOR die Endzeile im bestehenden Rahmen, nie ein zweiter Rahmen",
      R0 not in t and t.count(R1) == 1 and t.index("IB Lab: KL 3 re.") < t.index(R1)
      and t.endswith(f"{R1}\nNachdiktat des Arztes"), t)
w.uebernehmen_anfordern()
takte(w, uhr, 1)
t = api.texte["E100"].replace("\r", "")
check("Nachtrag 2: Übernehmen (Strg+Alt+S) entfernt genau die Endzeile, Inhalt + Nachdiktat bleiben",
      not M.hat_senf(t) and t == "Diktat vom Arzt.\n\nLWS:\nBefund: Osteochondrose L5/S1\nErgebnis: Osteochondrosis L5/S1."
                                  "\n\nbü: unauffällig\nIB Lab: KL 3 re.\nNachdiktat des Arztes"
      and any("Übernehmen – 1 Marke(n) entfernt" in l for l in logs), (t, logs[-2:]))
schliessen(api)
takte(w, uhr, 2)
check("Nachtrag 2: übernommen → beim Schließen keine Warnung", warn == [], warn)
uhr.t += 120
oeffnen(api, uhr, hwnd=101, pid=8, text=api.texte["E100"])
takte(w, uhr, 60, 1.0)
w2, api2, uhr2, logs2, _, _ = neu_waechter(cfg=cfg_n, senf=senf_box["d"])
takte(w2, uhr2, 1)
oeffnen(api2, uhr2, text=api.texte["E100"])
takte(w2, uhr2, 50, 1.0)
check("Nachtrag 2: Wiederöffnen nach Übernehmen (mit Merker und ohne, anderer PC) → nichts doppelt, kein leerer Rahmen",
      len(api.einfuege_aufrufe) == 2 and api2.einfuege_aufrufe == [] and not M.hat_senf(api2.texte["E100"]),
      (api.einfuege_aufrufe[2:], api2.einfuege_aufrufe))
# Rahmen bleibt stehen → Warnung beim Schließen
w, api, uhr, logs, warn, senf_box = neu_waechter(cfg=cfg_n, senf=SENF_B)
takte(w, uhr, 1)
oeffnen(api, uhr)
takte(w, uhr, 6)
api.texte["E100"] = api.texte["E100"].replace(R0 + "\n", "")       # Peter löscht nur die Startzeile
schliessen(api)
takte(w, uhr, 6)                                         # sm-diktatnummer-unklar-n2: Warnung erst nach FOLGE_S (keine Fortsetzung)
check("Nachtrag 2: nur noch die Endzeile im Diktat → trotzdem Warnung (jede Rahmenzeile zählt)",
      len(warn) == 1 and "Vorschlags-Rahmen" in warn[0][1] and w.merker.lesen(NR)["senf_offen"] is True, warn)
# Altformat: Diktat aus 3.33.6 mit [SENF]-Zeilen → erkannt, übernehmbar, nichts doppelt
ALT_TEXT = "Diktat.\r\n[SENF] LWS:\r\n[SENF] Befund: Osteochondrose L5/S1\r\n[SENF] Ergebnis: Osteochondrosis L5/S1.\r\n[SENF] bü: unauffällig"
w, api, uhr, logs, warn, senf_box = neu_waechter(cfg=cfg_n, senf=SENF_B)
takte(w, uhr, 1)
oeffnen(api, uhr, text=ALT_TEXT)
takte(w, uhr, 50, 1.0)
check("Nachtrag 2 Altformat: [SENF]-Zeilen im geöffneten Diktat werden wiedererkannt → nichts eingefügt, kein Rahmen",
      api.einfuege_aufrufe == [] and R0 not in api.texte["E100"], (api.einfuege_aufrufe, logs[-2:]))
w.uebernehmen_anfordern()
takte(w, uhr, 1)
check("Nachtrag 2 Altformat: Übernehmen entfernt die alten [SENF]-Marken weiter",
      api.texte["E100"].replace("\r", "") == "Diktat.\nLWS:\nBefund: Osteochondrose L5/S1\nErgebnis: Osteochondrosis L5/S1.\n"
                                             "bü: unauffällig", api.texte["E100"])
# Rückfall „minus“ über config
cfg_m = types.SimpleNamespace(sm_senf=["kp"], sm_ibl=[], senf_ordner="S", ibl_ablage=ABL, sm_senf_rahmen="minus",
                              sm_schalter_ordner=os.path.join(tmp, "Bruecke"))
w, api, uhr, logs, warn, senf_box = neu_waechter(cfg=cfg_m, senf=SENF_B)
takte(w, uhr, 1)
oeffnen(api, uhr)
takte(w, uhr, 6)
t = api.texte["E100"].replace("\r", "")
check("Nachtrag 2: SM_SENF_RAHMEN = minus → unten „--- --- ---“, kein oberer Strich (Rückfall ohne Gedankenstrich, ohne Wort)",
      "------------" not in t and t.endswith("\n--- --- ---") and "—" not in t and "Senf" not in t, t)

# ───────────────────────────── Teil 4: Konfiguration + Fenster ─────────────────────────────
d = tempfile.mkdtemp()
p = os.path.join(d, "config.ini")
open(p, "w", encoding="utf-8").write("[SETTINGS]\nLLM_PROVIDER = gemini\n")
c = C.load_config(p)
check("config: Standard SM_SENF = SM_IBL = kp, Taste Übernehmen Strg+Alt+S",
      c.sm_senf == ["kp"] and c.sm_ibl == ["kp"] and c.sm_uebernehmen_taste == "ctrl+alt+s")
open(p, "w", encoding="utf-8").write("[SETTINGS]\nSM_SENF = aus\nSM_IBL = kp, MH\n")
c = C.load_config(p)
check("config: SM_SENF = aus → niemand, SM_IBL = kp, MH → [kp, mh]", c.sm_senf == [] and c.sm_ibl == ["kp", "mh"])
check("config: SM_SENF_RAHMEN Standard strich; minus wählbar; Unsinn → strich (Nachtrag 2)",
      c.sm_senf_rahmen == "strich" and (open(p, "w", encoding="utf-8").write("[SETTINGS]\nSM_SENF_RAHMEN = Minus\n") or True)
      and C.load_config(p).sm_senf_rahmen == "minus"
      and (open(p, "w", encoding="utf-8").write("[SETTINGS]\nSM_SENF_RAHMEN = xyz\n") or True)
      and C.load_config(p).sm_senf_rahmen == "strich")
check("config.ini im Repo dokumentiert SM_SENF/SM_IBL",
      "SM_SENF" in (ROOT / "config.ini").read_text(encoding="utf-8")
      and "SM_IBL" in (ROOT / "config.ini").read_text(encoding="utf-8"))
check("ohne Windows kein Win32 (Wächter bleibt aus)", M.win32_oder_none() is None)
src = (ROOT / "source_code/RaKScribe.py").read_text(encoding="utf-8")
check("KaiScribe-Fenster startet den Wächter, Warnung über Warteschlange (nie aus dem Thread in Tk)",
      "self._sm_start()" in src and "w.uebernehmen_anfordern" in src and "_sm_warnungen.append" in src and "popleft" in src)
check("EXE-Bau nimmt das Modul mit", "--hidden-import=sm_einfuegen" in (ROOT / ".github/workflows/build-exe.yml").read_text())
check("Senf im KaiScribe-Diktatweg bleibt unberührt: senf_anzeige wird hier nur gelesen, nicht geändert",
      "Der Senf landet NIE von selbst in Befund" in (ROOT / "source_code/senf_anzeige.py").read_text(encoding="utf-8"))

# ───────────── Teil 5: sm-waechter-nicht-eingefuegt-n1 (01.12.2026) – Paste verpufft, mehr Versuche, 10/30 s ─────────────
check("Abstände wachsen: 2, 4, 8, 15, 30, 60, dann 60 s; ≥ 8 Versuche, zusammen ≥ 4 min",
      [M.versuch_abstand(n) for n in range(1, 9)] == [2, 4, 8, 15, 30, 60, 60, 60] and M.VERSUCHE >= 8
      and sum(M.versuch_abstand(n) for n in range(1, M.VERSUCHE)) >= 240)

# a) erste 4 Versuche verpuffen (wie RH 039/120/121/159/168 am 01.12.) → 5. Versuch klappt, genau einmal drin
w, api, uhr, logs, warn, box = neu_laedt(schlucken=4)
takte(w, uhr, 1)
oeffnen_l(api, uhr)
takte(w, uhr, 200)
t = api.texte["E100"]
check("4 Fehlschläge → wachsender Abstand (2/4/8/15 s), 5. Versuch eingefügt, Senf genau einmal",
      len(api.einfuege_aufrufe) == 5 and t.count(SENF_Z[1]) == 1
      and [re.search(r"nächster in (\d+) s", l).group(1) for l in logs if "nächster in" in l] == ["2", "4", "8", "15"]
      and any("Versuch 5/" in l and "eingefügt" in l and "NICHT" not in l for l in logs), (t, logs))

# b) Nachkontrolle 10 s: SpeechMagic lädt nach bestandener 3-s-Kontrolle neu (Text wie vorher) → erneut, genau einmal
w, api, uhr, logs, warn, box = neu_laedt()
takte(w, uhr, 1)
oeffnen_l(api, uhr, text="Diktat vom Arzt.\r\n")
takte(w, uhr, 12)                                         # eingefügt + 3-s-Kontrolle bestanden
n1 = len(api.einfuege_aufrufe)
api.texte["E100"] = "Diktat vom Arzt.\r\n"                 # SpeechMagic lädt den gespeicherten Stand
takte(w, uhr, 30)
t = api.texte["E100"]
check("10 s: Senf weg, Text wie vor dem Einfügen → „SpeechMagic hat neu geladen“, erneut eingefügt, genau einmal",
      n1 == 1 and len(api.einfuege_aufrufe) == 2 and t.count(SENF_Z[1]) == 1
      and any("Kontrolle nach 10 s – Senf weg, Text wie vor dem Einfügen" in l for l in logs)
      and "senf" in w.merker.lesen(NR)["eingefuegt"], (t, logs))
takte(w, uhr, 80)
check("… danach Nachkontrollen 10/30 s „steht drin“, kein drittes Einfügen",
      len(api.einfuege_aufrufe) == 2 and any("Kontrolle nach 30 s – steht drin" in l for l in logs), logs[-4:])
# 30 s: neu geladen erst nach der 10-s-Kontrolle
w, api, uhr, logs, warn, box = neu_laedt()
takte(w, uhr, 1)
oeffnen_l(api, uhr, text="Diktat vom Arzt.\r\n")
takte(w, uhr, 30)                                         # 15 s: 3-s- und 10-s-Kontrolle bestanden
api.texte["E100"] = "Diktat vom Arzt.\r\n"
takte(w, uhr, 40)
check("30 s: erst dann neu geladen → erneut eingefügt, genau einmal",
      len(api.einfuege_aufrufe) == 2 and api.texte["E100"].count(SENF_Z[1]) == 1
      and any("Kontrolle nach 30 s – Senf weg, Text wie vor dem Einfügen" in l for l in logs), logs[-5:])

# c) Arzt löscht den Senf selbst (Text sonst verändert) bzw. bearbeitet ihn → nie nachlegen
w, api, uhr, logs, warn, box = neu_laedt()
takte(w, uhr, 1)
oeffnen_l(api, uhr, text="Diktat vom Arzt.\r\n")
takte(w, uhr, 12)
api.texte["E100"] = "Diktat vom Arzt.\r\nSelbst ergänzt.\r\n"
takte(w, uhr, 80)
# kaiscribe-sm-becken-n1 Nachtrag 2 (RH 107): Senf ganz weg, der Text des Arztes steht vollständig (nur länger) da = so
# schreibt SpeechMagic beim Erkennen das Feld neu (22× am 15.12.) → erneut einfügen, höchstens UEBERSCHRIEBEN_MAX je Öffnen
check("Senf ganz weg, Diktat nur weitergeschrieben (SpeechMagic überschreibt beim Erkennen) → einmal erneut eingefügt",
      len(api.einfuege_aufrufe) == 2 and api.texte["E100"].count(SENF_Z[1]) == 1
      and any("SpeechMagic hat beim Erkennen überschrieben" in l for l in logs), logs[-6:])
# Grenze: nach UEBERSCHRIEBEN_MAX Neu-Einfügen im selben Öffnen → „nichts nachgelegt“
w, api, uhr, logs, warn, box = neu_laedt()
takte(w, uhr, 1)
oeffnen_l(api, uhr, text="Diktat vom Arzt.\r\n")
takte(w, uhr, 12)
w_s = next(x for x in w.sitzungen.values() if x is not None)
w_s.ueberschrieben_n = M.UEBERSCHRIEBEN_MAX
api.texte["E100"] = "Diktat vom Arzt.\r\nSelbst ergänzt.\r\n"
takte(w, uhr, 80)
check("… höchstens UEBERSCHRIEBEN_MAX-mal je Öffnen, danach „nichts nachgelegt“",
      len(api.einfuege_aufrufe) == 1 and any("Diktat sonst verändert" in l for l in logs), logs[-4:])
w, api, uhr, logs, warn, box = neu_laedt()
takte(w, uhr, 1)
oeffnen_l(api, uhr, text="Diktat vom Arzt.\r\nZweiter Satz.\r\n")
takte(w, uhr, 12)
api.texte["E100"] = "Ganz anderer Text.\r\n"
takte(w, uhr, 80)
check("Arzt löscht den Senf UND ändert seinen Text (nicht nur länger) → „vom Arzt gelöscht?“, nichts nachgelegt",
      len(api.einfuege_aufrufe) == 1 and any("Diktat sonst verändert" in l for l in logs), logs[-3:])
w, api, uhr, logs, warn, box = neu_laedt()
takte(w, uhr, 1)
oeffnen_l(api, uhr, text="Diktat vom Arzt.\r\n")
takte(w, uhr, 12)
api.texte["E100"] = api.texte["E100"].replace(SENF_Z[2] + "\n", "")      # eine Zeile gestrichen
takte(w, uhr, 80)
check("Arzt streicht nur einen Teil → „bearbeitet“, nichts nachgelegt", len(api.einfuege_aufrufe) == 1
      and any("Senf bearbeitet" in l for l in logs), logs[-3:])
w, api, uhr, logs, warn, box = neu_laedt()
takte(w, uhr, 1)
oeffnen_l(api, uhr, text="Diktat vom Arzt.\r\n")
takte(w, uhr, 12)
w.uebernehmen_anfordern()                                 # Übernehmen (Rahmen weg) zählt als „steht drin“
takte(w, uhr, 80)
check("Übernehmen vor der 10-s-Kontrolle → steht drin, nichts doppelt", len(api.einfuege_aufrufe) == 1
      and sum("steht drin" in l for l in logs) == 3, logs[-4:])

# d) Feld schreibgeschützt → zählt nicht als Versuch, einmal geloggt, später eingefügt
class Gesperrt(Laedt):
    def __init__(self, uhr, gesperrt_n=0, **kw):
        super().__init__(uhr, **kw)
        self.gesperrt_n = gesperrt_n

    def einfuegen(self, edit, text):
        if self.gesperrt_n > 0:
            self.gesperrt_n -= 1
            return False, M.GRUND_GESPERRT
        return super().einfuegen(edit, text)


w, api, uhr, logs, warn, box = neu_waechter(cfg=cfg_s, senf=SENF)
api = Gesperrt(uhr, gesperrt_n=M.VERSUCHE + 3)
w.api = api
takte(w, uhr, 1)
oeffnen_l(api, uhr)
takte(w, uhr, 120)
t = api.texte["E100"]
check("Feld gesperrt (VERSUCHE+3 mal) → kein „aufgegeben“, danach Versuch 1 eingefügt, Hinweis nur einmal",
      t.count(SENF_Z[1]) == 1 and not any("aufgegeben" in l for l in logs)
      and sum(M.GRUND_GESPERRT in l for l in logs) == 1 and any("Versuch 1/" in l and "eingefügt" in l for l in logs),
      (t, logs[-6:]))

# e) Win32: WM_PASTE verpufft (Zwischenablage kurz von einem anderen Programm belegt) → im selben Versuch wiederholen
class FeldW:
    def __init__(self, text="Diktat.", verpufft=0, gesperrt=False):
        self.text, self.sel, self.verpufft, self.gesperrt, self.pastes = text, (3, 5), verpufft, gesperrt, 0

    def sende(self, h, msg, wp=0, lp=0, frist=2000):
        if msg == 0x00B0:
            return self.sel[0] | (self.sel[1] << 16)
        if msg == 0x00B1:
            self.sel = (min(wp, len(self.text)), min(lp, len(self.text)))
        if msg == 0x0302:
            self.pastes += 1
            if self.gesperrt:
                pass                                       # schreibgeschützt: Paste ohne Wirkung
            elif self.verpufft > 0:
                self.verpufft -= 1                         # Paste ohne Wirkung (Ablage belegt)
            else:
                a, e = self.sel
                self.text = self.text[:a] + clip.daten[13] + self.text[e:]
        return 0


def win_mit(f, folge=None):
    wx = object.__new__(M.Win32)
    wx._sende, wx.text, wx._schlaf = f.sende, (lambda edit: f.text), (lambda s: None)
    wx._schreibgeschuetzt = lambda edit: f.gesperrt
    wx._ablage_halter = lambda: "cbdhsvc.exe"
    wx._ablage_folge = folge or (lambda: None)
    return wx


sys.modules["win32clipboard"] = clip
clip.daten = {13: "Arzt-Text"}
f = FeldW(verpufft=2)
wx = win_mit(f)
ok, grund = wx.einfuegen(42, "\r\nSenf")
check("Win32: 2× verpufft → 3. WM_PASTE wirkt, Text genau einmal, Hinweis „beim 3. Einfügen“, Ablage + Markierung zurück",
      ok and f.text == "Diktat.\r\nSenf" and f.pastes == 3 and wx.hinweis == "beim 3. Einfügen"
      and clip.daten == {13: "Arzt-Text"} and f.sel == (3, 5) and not clip.offen, (ok, grund, f.text, wx.hinweis))
f = FeldW(verpufft=99)
wx = win_mit(f)
ok, grund = wx.einfuegen(42, "\r\nSenf")
check("Win32: immer verpufft → (False, „4× ohne Wirkung, Zwischenablage frei, …“), Text unverändert, Ablage zurück",
      not ok and grund.startswith(f"{1 + len(M.PASTE_WIEDERHOLEN_S)}× ohne Wirkung") and f.text == "Diktat."
      and clip.daten == {13: "Arzt-Text"}, (ok, grund, f.text))
f = FeldW(gesperrt=True)
wx = win_mit(f)
ok, grund = wx.einfuegen(42, "\r\nSenf")
check("Win32: Feld schreibgeschützt → ein WM_PASTE ohne Wirkung, dann Grund „Feld schreibgeschützt“, Ablage zurück",
      (ok, grund) == (False, M.GRUND_GESPERRT) and f.pastes == 1 and f.text == "Diktat."
      and clip.daten == {13: "Arzt-Text"}, (ok, grund, f.pastes))
zaehler = iter([5, 6, 7, 7, 7, 7, 7, 7])                    # nach dem Setzen hat jemand die Ablage neu belegt
f = FeldW(verpufft=1)
wx = win_mit(f, folge=lambda: next(zaehler))
ok, grund = wx.einfuegen(42, "\r\nSenf")
check("Win32: Zwischenablage zwischendurch ersetzt → unser Text neu gesetzt, eingefügt, Hinweis nennt es",
      ok and f.text == "Diktat.\r\nSenf" and "ersetzt" in wx.hinweis, (ok, grund, f.text, wx.hinweis))

print(f"\n{'ALLE GRÜN' if not fails else f'{fails} FEHLER'}")
sys.exit(1 if fails else 0)
