"""ibl-altfall-format-n1 (Georg Riegler 04.12.2026, RH 159 vom 16.11.2026: „Warum stehen hier die IB LAMA drinnen?“).
Eine Ablage-Datei des IB-Lab-Abholers von vor einer Regeländerung (LAMA 16.11. 15:01, Abholer 1.3.5: Einzelwerte + IB Labs
eigene varisch/valgisch-Klassifikation) kam unverändert ins KaiScribe-Gerüst. Jetzt übernimmt KaiScribe einen
Baustein nur, wenn ihn ein Abholer im aktuellen Regelstand erzeugt hat (ibl_bausteine.STICHTAG je Modul); ältere stehen nur
in den IB-Lab-Details mit „Altfall vor Regeländerung – nicht übernommen“.
Synthetische Werte (Form wie die Datei vom 16.11., Zahlen aus Georgs Meldung), keine Patientendaten.
Aufruf: python3 tests/offline/test_ibl_altfall.py"""
import json
import os
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import ibl_bausteine as I  # noqa: E402
import sm_einfuegen as M  # noqa: E402

T = json.loads((ROOT / "templates.json").read_text(encoding="utf-8"))
fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅ " if ok else "❌ ") + name + ("" if ok else f"  {detail}"))
    fails += 0 if ok else 1


NR = "20261116901"                     # synthetische Diktatnummer
ACC = NR + "1"
VALG = "Valgische Beinachse links (Klassifikation IB Lab LAMA; Mechanische Achsabweichung (MAD) −1,1 mm)."
VAR = "Varische Beinachse rechts (Klassifikation IB Lab LAMA; Mechanische Achsabweichung (MAD) 12,4 mm)."
# Brücken-Baustein so, wie die Brücke ihn aus der Datei vom 16.11. (Abholer 1.3.5, Regeln vor Georg 17.11.) bildet
LAMA_ALT = {"accno": ACC, "ziffer": 1, "modul": "lama", "name": "LAMA", "modul_name": "IB Lab LAMA", "version": 1,
            "aktualisiert": "2026-11-16T15:01:00", "seiten": ["rechts", "links"],
            "befundteil": ["Beinlänge rechts 84,0 cm (IB Lab LAMA).",
                           "Mechanische Achsabweichung (MAD) rechts 12,4 mm (IB Lab LAMA).",
                           "Beinlänge links 84,2 cm (IB Lab LAMA).",
                           "Mechanische Achsabweichung (MAD) links −1,1 mm (IB Lab LAMA)."],
            "ergebnis": [VALG, VAR],
            "hinweise": ["LAMA: Ergebnistext ist ein Entwurf – bitte prüfen."], "nicht_zugeordnet": []}
RBF = {"accno": ACC, "ziffer": 1, "modul": "rbfracture", "name": "RBfracture", "modul_name": "Radiobotics RBfracture",
       "version": 1, "aktualisiert": "2026-11-16T15:01:00", "seiten": [], "befundteil": [],
       "ergebnis": ["KI: kein Frakturverdacht."], "hinweise": [], "nicht_zugeordnet": []}
# derselbe Fall im aktuellen Regelstand (ris-mods ibl/lama_ergebnis.py: HKA + MAD ohne Norm, Richtung nach HKA,
# MAD erst ≥ 5 mm außerhalb der Norm; IB-Lab-Klassifikation zählt nicht)
SCHLUSS = ("HKA = Hüft-Knie-Sprunggelenk-Winkel, MAD = mechanische Achsabweichung (Mikulicz-Linie). Weitere "
           "Winkelmessungen sind den KI-Auswertungsbildern im PACS zu entnehmen.")
LAMA_NEU = dict(LAMA_ALT, version=2, aktualisiert="2026-12-04T13:40:00",
                befundteil=["HKA-Winkel rechts 2,4° (IB Lab LAMA).", "HKA-Winkel links 0,8° (IB Lab LAMA)."],
                ergebnis=["Regelrechte Beinachse rechts (HKA 2,4°, MAD 12,4 mm). Regelrechte Beinachse links "
                          "(HKA 0,8°, MAD −1,1 mm).", SCHLUSS], hinweise=[])
GB = [{"ziffer": 1, "kurz": "gb", "text": "Ganzbein", "vorlage": "ganzbeinaufnahme_im_stand"}]


def alles_text(bs):
    """Alles, was KaiScribe aus den Bausteinen in Gerüst, Befund und Prompt bringen könnte."""
    g = I.geruest(bs, GB, T)
    ki = ("## Ganzbeinaufnahme im Stand\n\n## Befund\nRegelrechte Stellung.\n\n## Ergebnis\n"
          "Regelrechte Darstellung der Beinachsen.")
    e = I.einsetzen(ki, bs, diktat="Ganzbein.", cas_leistungen=GB, templates=T)
    return "\n".join([g.report if g else "", e.report, I.prompt_block(bs) or "", "\n".join(I.auffaellige_zeilen(bs)),
                      "\n".join(z for _, zs in M.ibl_zeilen([dict(vars(b)) for b in bs]) for z in zs)])


# ── 1. Regel-Stichtag je Modul ──
G = I.altfall_grund
check("Stichtage: LAMA/FROG 1.3.15, HIPPO 1.3.18, SQUIRREL 1.3.14, PANDA 1.3.10, KOALA 1.3.19",
      I.STICHTAG == {"lama": (1, 3, 15), "frog": (1, 3, 15), "hippo": (1, 3, 18), "squirrel": (1, 3, 14),
                     "panda": (1, 3, 10), "koala": (1, 3, 19)}, I.STICHTAG)
check("LAMA 1.3.5 (16.11.) und 1.3.14 alt, 1.3.15/1.3.23/1.4.0 aktuell",
      G({"modul": "lama", "programm": "ibl-abholer 1.3.5"}) == "ibl-abholer 1.3.5"
      and G({"modul": "lama", "programm": "ibl-abholer 1.3.14"})
      and not G({"modul": "lama", "programm": "ibl-abholer 1.3.15"})
      and not G({"modul": "lama", "programm": "ibl-abholer 1.3.23"})
      and not G({"modul": "LAMA", "programm": "ibl-abholer 1.4.0"}))
check("HIPPO 1.3.17 alt (Becken ≥ 10 mm fehlt), 1.3.18 aktuell; SQUIRREL 1.3.13/1.3.14; PANDA 1.3.9/1.3.10",
      G({"modul": "hippo", "programm": "ibl-abholer 1.3.17"}) and not G({"modul": "hippo", "programm": "ibl-abholer 1.3.18"})
      and G({"modul": "squirrel", "programm": "ibl-abholer 1.3.13"})
      and not G({"modul": "squirrel", "programm": "ibl-abholer 1.3.14"})
      and G({"modul": "panda", "programm": "ibl-abholer 1.3.9"}) and not G({"modul": "panda", "programm": "ibl-abholer 1.3.10"}))
check("Datei ohne Fassungsangabe (programm leer/fremd) = Altfall; Feld fehlt (Ablage nicht gelesen) = wie bisher",
      G({"modul": "frog", "programm": ""}) == "Abholer ohne Fassungsangabe"
      and G({"modul": "frog", "programm": "anderes 2.0"}) == "anderes 2.0" and G({"modul": "frog"}) == "")
check("Rho/RBfracture haben keinen Stichtag (eigene Regel bzw. nur Hinweis)",
      not G({"modul": "rho", "programm": "ibl-abholer 1.0.0"})
      and not G({"modul": "rbfracture", "programm": "ibl-abholer 1.0.0"}))

# ── 2. RH 159 nachgestellt: LAMA von 1.3.5 → nichts ins Gerüst ──
bs = I.aus_liste([dict(LAMA_ALT, programm="ibl-abholer 1.3.5"), dict(RBF, programm="ibl-abholer 1.3.5")])
lama = next(b for b in bs if b.modul == "lama")
check("RH 159: LAMA als Altfall erkannt, ohne Text, alter Text nur gemerkt",
      lama.altfall == "ibl-abholer 1.3.5" and not lama.befundteil and not lama.ergebnis and VALG in lama.alt_text
      and VAR in lama.alt_text, vars(lama))
txt = alles_text(bs)
check("RH 159: kein „Valgische Beinachse … MAD −1,1 mm“ (und nichts von LAMA) in Gerüst, Befund, Prompt, Markierung, Senf",
      "Valgische" not in txt and "Varische" not in txt and "−1,1" not in txt and "IB Lab LAMA" not in txt, txt)
check("RH 159: Gerüst entsteht gar nicht (RBfracture ist nur Hinweis)", I.geruest(bs, GB, T) is None)
check("RH 159: IblKontext leer → Prompt bleibt bit-gleich", not I.IblKontext(bs, GB))
h = I.anzeige_hinweise(bs)
check("Anzeige: „LAMA: Altfall vor Regeländerung – nicht übernommen (ibl-abholer 1.3.5)“, alte Entwurfs-Hinweise weg",
      "LAMA: Altfall vor Regeländerung – nicht übernommen (ibl-abholer 1.3.5)" in h
      and not any("Entwurf" in x for x in h), h)
check("Band: „LAMA beidseits (Altfall)“ ohne Haken", "LAMA beidseits (Altfall)" in I.band_text(bs)
      and "LAMA beidseits ✓" not in I.band_text(bs), I.band_text(bs))
check("Einsetzen nach der KI: nichts behandelt, Befund unverändert",
      I.einsetzen("## Ganzbeinaufnahme im Stand\n\n## Befund\nRegelrechte Stellung.", bs, diktat="Ganzbein.",
                  cas_leistungen=GB, templates=T).zeilen == [])

# Gegenprobe: derselbe Fall, vom aktuellen Abholer neu geschrieben → aktueller Text kommt ins Gerüst, ohne „valgisch“
bs2 = I.aus_liste([dict(LAMA_NEU, programm="ibl-abholer 1.3.23")])
g = I.geruest(bs2, GB, T)
check("Gegenprobe aktueller Regelstand: Gerüst mit dem neuen Ergebnistext, kein „valgisch bei MAD −1,1 mm“",
      g is not None and LAMA_NEU["ergebnis"][0] in g.report and "Valgische" not in g.report and not bs2[0].altfall,
      g.report if g else None)
check("Gegenprobe: alter Text mit aktueller Fassung (Brücke reicht kein programm) bleibt wie bis 3.33.16",
      I.geruest(I.aus_liste([LAMA_ALT]), GB, T) is not None)

# ── 3. Abholer-Fassung aus der Ablage nachladen (Brücke reicht programm nicht durch) ──
abl = tempfile.mkdtemp(prefix="ibl_altfall_")


def ablage(modul, version, programm, accno=ACC):
    d = {"format": I.ABLAGE_FORMAT, "accession_number": accno, "modul": modul, "version": version,
         "aktualisiert": "2026-11-16T15:01:00", "vorbefund": {"befundteil": LAMA_ALT["befundteil"],
                                                              "ergebnis_punkte": LAMA_ALT["ergebnis"],
                                                              "hinweise_fuer_befunder": LAMA_ALT["hinweise"]}}
    if programm is not None:
        d["programm"] = programm
    pathlib.Path(abl, f"{accno}_{modul}.json").write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")


ablage("lama", 1, "ibl-abholer 1.3.5")
liste, gelesen = I.programm_nachladen([dict(LAMA_ALT), dict(RBF)], abl)
check("gleiche Fassung: programm aus der Ablage, RBfracture unberührt",
      liste[0].get("programm") == "ibl-abholer 1.3.5" and "programm" not in liste[1]
      and gelesen == ["LAMA v1: ibl-abholer 1.3.5"], (liste, gelesen))
check("… und damit Altfall in aus_liste", I.aus_liste(liste)[0].altfall == "ibl-abholer 1.3.5")
ablage("lama", 2, "ibl-abholer 1.3.5")
liste, _ = I.programm_nachladen([dict(LAMA_ALT)], abl)
check("Datei schon neuer, aber auch alt → die ältere Kopie der Brücke ist erst recht alt",
      liste[0].get("programm") == "ibl-abholer 1.3.5", liste)
ablage("lama", 2, "ibl-abholer 1.3.23")
liste, _ = I.programm_nachladen([dict(LAMA_ALT)], abl)
check("Datei neuer und aktuell → keine Aussage über die ältere Kopie (Feld bleibt weg)", "programm" not in liste[0], liste)
ablage("lama", 1, None)
liste, _ = I.programm_nachladen([dict(LAMA_ALT)], abl)
check("Datei ohne programm (sehr alt) → Altfall", liste[0].get("programm") == ""
      and I.aus_liste(liste)[0].altfall == "Abholer ohne Fassungsangabe", liste)
check("Ablage aus / fehlt / Datei fehlt / kaputt → unverändert, wirft nie",
      I.programm_nachladen([dict(LAMA_ALT)], "aus")[0] == [LAMA_ALT]
      and I.programm_nachladen([dict(LAMA_ALT)], os.path.join(abl, "fehlt"))[0] == [LAMA_ALT]
      and I.programm_nachladen([dict(LAMA_ALT, accno=NR + "2")], abl)[0] == [dict(LAMA_ALT, accno=NR + "2")]
      and I.programm_nachladen([None, "x"], abl)[0] == [None, "x"])
pathlib.Path(abl, f"{ACC}_lama.json").write_text("{halb", encoding="utf-8")
check("halb geschriebene Datei → unverändert", I.programm_nachladen([dict(LAMA_ALT)], abl)[0] == [LAMA_ALT])
check("Brücke liefert programm schon selbst → nicht überschrieben",
      I.programm_nachladen([dict(LAMA_ALT, programm="ibl-abholer 1.3.23")], abl)[0][0]["programm"] == "ibl-abholer 1.3.23")

# ── 4. SpeechMagic-Senf liest die Ablage direkt (sm_einfuegen.ibl_bausteine_lesen) ──
ablage("lama", 1, "ibl-abholer 1.3.5")
gl = M.ibl_bausteine_lesen(abl, NR)
check("Senf: alte Datei → programm gelesen, keine LAMA-Zeile im Senf",
      gl and gl[0].get("programm") == "ibl-abholer 1.3.5" and M.ibl_zeilen(gl) == [], (gl, M.ibl_zeilen(gl)))
ablage("lama", 1, "ibl-abholer 1.3.23")
check("Senf: dieselbe Datei im aktuellen Stand → Zeilen wie bisher", M.ibl_zeilen(M.ibl_bausteine_lesen(abl, NR)) != [])

# ── 5. andere Module: HIPPO/FROG/SQUIRREL/PANDA alt → nichts eingesetzt ──
SQ = json.loads((ROOT / "tests/offline/squirrel_bausteine.json").read_text(encoding="utf-8"))
HI = json.loads((ROOT / "tests/offline/hippo_bausteine.json").read_text(encoding="utf-8"))
PA = json.loads((ROOT / "tests/offline/snapshots/panda_bausteine.json").read_text(encoding="utf-8"))
FR = json.loads((ROOT / "tests/offline/snapshots/frog10_bausteine.json").read_text(encoding="utf-8"))["faelle"]


def erster(x, modul):
    """Erster Baustein des Moduls mit Inhalt aus einer Fixture (Liste, dict mit Listen oder Fällen)."""
    kand = []
    def sammeln(o):
        if isinstance(o, dict):
            if o.get("modul") == modul and o.get("accno"):
                kand.append(o)
            for v in o.values():
                sammeln(v)
        elif isinstance(o, list):
            for v in o:
                sammeln(v)
    sammeln(x)
    for d in kand:
        bs = I.aus_liste([d])
        if bs and I.hat_inhalt(bs[0]):
            return d
    return None


for modul, fx, alt, neu in (("hippo", HI, "ibl-abholer 1.3.17", "ibl-abholer 1.3.18"),
                            ("squirrel", SQ, "ibl-abholer 1.3.13", "ibl-abholer 1.3.14"),
                            ("panda", PA, "ibl-abholer 1.3.9", "ibl-abholer 1.3.10"),
                            ("frog", FR, "ibl-abholer 1.3.14", "ibl-abholer 1.3.15")):
    d = erster(fx, modul)
    if d is None:
        check(f"{modul.upper()}: Fixture mit Inhalt gefunden", False)
        continue
    b_alt, b_neu = I.aus_liste([dict(d, programm=alt)])[0], I.aus_liste([dict(d, programm=neu)])[0]
    check(f"{modul.upper()} {alt.split()[-1]}: Altfall, nichts in Gerüst/Befund; {neu.split()[-1]}: wie bisher",
          b_alt.altfall and not I.hat_inhalt(b_alt) and I.geruest([b_alt], None, T) is None
          and not I.auffaellige_zeilen([b_alt]) and not b_neu.altfall and I.hat_inhalt(b_neu))

# ── 6. EXE-Ablauf: CAS-Takt holt die Abholer-Fassung, kein Gerüst, Hinweis + Details ──
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import time  # noqa: E402
import exe_stubs as S  # noqa: E402


class Band:
    def __init__(self):
        self.sichtbar, self.cfg = False, {}

    def pack(self, **k):
        self.sichtbar = True

    def pack_forget(self):
        self.sichtbar = False

    def winfo_ismapped(self):
        return self.sichtbar

    def configure(self, **k):
        self.cfg.update(k)

    def cget(self, k):
        return self.cfg.get(k, "")


class Var:
    def __init__(self, v):
        self.v = v

    def get(self):
        return self.v


mod = S.lade_rakscribe()
mod.keys_ready = lambda: True
mod._fokus_ist_eigenes_fenster = lambda: False
ablage("lama", 1, "ibl-abholer 1.3.5")
mod.CFG.ibl_ablage = abl
ORDNER, AID = tempfile.mkdtemp(prefix="rks_altfall_"), "a1"


def schreiben(name, d):
    p = os.path.join(ORDNER, name)
    pathlib.Path(p + ".tmp").write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    os.replace(p + ".tmp", p)


schreiben(mod._cas.AUFTRAG, {"protokoll": 1, "auftrag_id": AID, "nr": NR, "benutzer": "rg", "bruecke_pid": 4242,
                             "zeit": time.time(), "zeit_text": "", "testbefund": False})
schreiben(f"cas_leistungen_{AID}.json", {"protokoll": 1, "auftrag_id": AID, "nr": NR, "roh": "Datenbank: gb",
                                        "leistungen": GB})
schreiben(f"cas_ibl_{AID}.json", {"protokoll": 1, "auftrag_id": AID, "nr": NR, "quelle": "ibl-abholer/1",
                                 "bausteine": [LAMA_ALT, RBF], "zeit": time.time()})
S.AUFZ.tasten.clear(); S.AUFZ.dialoge.clear()
app = S.baue_app(mod)
app._cas, app._cas_aufnahmen, app._cas_test = None, [], False
app._cas_kanal = mod._cas.Kanal(ORDNER, pid=777, version="3.33.16", prozess_lebt=lambda pid: True)
app._fensterziel = mod._fz.Fensterziel(None)
app.cas_label, app.cas_hinweis_label, app.bestaetigung_label = S.FakeWidget(), S.FakeWidget(), S.FakeWidget()
app.cas_band, app.bestaetigung_band, app.main_container = Band(), Band(), None
app.ibl_label, app.ibl_hinweis_label, app.ibl_zeile, app.ibl_knopf = Band(), Band(), Band(), Band()
app.ibl_var = Var(True)
app.destroy = lambda: None
app._lauf_protokollieren = lambda *a, **k: None
app._cas_einmal()
app._cas_einmal()                                     # 1. Takt: Auftrag, 2. Takt: IB-Lab-Datei
bs = app._ibl_bausteine()
lama = next((b for b in bs if b.modul == "lama"), None)
check("EXE: CAS-Takt liest die Abholer-Fassung aus der Ablage → LAMA Altfall",
      lama is not None and lama.altfall == "ibl-abholer 1.3.5", [vars(b) for b in bs])
check("EXE: kein Gerüst im Befund-Feld (RH 159: vorher 3 Zeilen)", not app.result_text.text.strip()
      and not getattr(app, "_ibl_geruest_text", None), app.result_text.text)
check("EXE: Band „LAMA beidseits (Altfall)“", "LAMA beidseits (Altfall)" in app.ibl_label.cfg.get("text", ""),
      app.ibl_label.cfg)
S.AUFZ.dialoge.clear()
app._ibl_details()
info = "\n".join(str(x) for d in S.AUFZ.dialoge for x in d)
check("EXE: IB-Lab-Details nennen den Altfall und zeigen den alten Text als nicht übernommen",
      "Altfall vor Regeländerung – nicht übernommen (ibl-abholer 1.3.5):" in info and VALG in info, info)

print(f"\n{'❌ ' + str(fails) + ' FAIL' if fails else '✅ alle grün'}")
sys.exit(1 if fails else 0)
