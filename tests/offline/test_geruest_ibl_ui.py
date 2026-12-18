"""Gate kaiscribe-uebung-geruest-fehlt-n2 – EXE-Ablauf mit Attrappen (exe_stubs, kein Tk-Fenster, kein Google).

Georg 12.12.2026 (Übung RH57, „rechts wieder nur Ganzbein“) im echten EXE-Ablauf: rg öffnet Knie mit Patella axial +
Ganzbein, der IB-Lab-LAMA-Baustein kommt über die Brücken-Datei cas_ibl_<id>.json → Gerüst mit LAMA-Ergebnis; dann
Aufnahme (SpeechMike/F10) „Kniegelenk: …“ → Gerüst-Modus, EIN Ergebnis (1./2./3.), Ganzbein behält seinen Normaltext
(normalgeruest.ibl_teile_aus_normal, 3.35.14), LAMA-Satz bleibt, Knie vor Ganzbein.
Dazu (kaiscribe-uebung-geruest-fehlt-n3, Abnahme KL 12.12.): „Befund aus Text“/INS mit getipptem Text bei unberührtem
Gerüst rechnet wie die Aufnahme und die Übung im Gerüst-Modus (bis 3.35.14: neuer Befund, je Abschnitt ein Ergebnis).
Synthetische Texte, keine Patientendaten.  Aufruf: python3 tests/offline/test_geruest_ibl_ui.py"""
import json
import os
import pathlib
import sys
import tempfile
import time

HIER = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
import exe_stubs as S  # noqa: E402

mod = S.lade_rakscribe()
mod.keys_ready = lambda: True
mod._get_stt_access_token = lambda: "token"
mod._fokus_ist_eigenes_fenster = lambda: False
cas = mod._cas
MODELL = []
DIKTAT = ["Kniegelenk: Geringgradige laterale und mäßige mediale Gonarthrose. Zentrierte Lage der Patella, Sulcusneigungswinkel im Normbereich."]
mod._chirp3_worker = lambda pcm, sr, loc, token: DIKTAT[0]
mod._llm_aufruf = lambda p: (MODELL.append(p), "## Kniegelenk rechts in 2 Ebenen mit Patella axial\n\n## Befund\nLateral geringe Osteophyten. Medial mäßige Gelenkspaltverschmälerung.\n\n## Ergebnis\n1. Geringgradige laterale Gonarthrose rechts.\n2. Mäßige mediale Gonarthrose rechts.")[1]
mod._korr.korrigieren = lambda t, key, block="", log=None: (MODELL.append("korrektur"), t)[1]
fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else f"\n{detail}\n")
    fails += (not ok)


ORDNER = tempfile.mkdtemp(prefix="rks_gu_cas_")
TEAM = tempfile.mkdtemp(prefix="rks_gu_team_")
mod.CFG.kompakt = ["kp"]
mod.CFG.senf_anzeige = ["kp"]
mod.CFG.sm_senf = []
mod.CFG.live_anzeige_aus = []
mod.CFG.geruest_aus = []
mod.CFG.nur_befund = "aus"   # kaiscribe-nur-befund-exe-n1: bisherige Ansicht (Nur Befund: test_nur_befund_exe_ui.py)
mod.CFG.nur_befund_datei = "aus"
mod.CFG.team_ordner = TEAM
mod.CFG.lauf_ordner = os.path.join(tempfile.mkdtemp(prefix="rks_gu_laeufe_"), "laeufe")


class Tb(S.FakeTb):
    """Tk-Text-Attrappe mit mehreren Bereichen je Tag (Grau/Diktiert) und Tk-Indizes „Zeile.Spalte“."""
    def __init__(self, box):
        super().__init__(box)
        self.bereiche = {}

    def _o(self, i):
        if isinstance(i, str) and "." in i and i.split(".")[0].isdigit() and "+" not in i:
            z, sp = (int(x) for x in i.split("."))
            zeilen = self.box.text.split("\n")
            return sum(len(x) + 1 for x in zeilen[:z - 1]) + sp
        return super()._o(i)

    def tag_configure(self, *a, **k):
        pass

    def tag_lower(self, *a):
        pass

    def tag_add(self, tag, a, b):
        if tag in ("geruest_grau", "geruest_diktiert"):
            self.bereiche.setdefault(tag, []).append((self._o(a), self._o(b)))
        else:
            super().tag_add(tag, a, b)

    def tag_remove(self, tag, a=None, b=None):
        if tag in ("geruest_grau", "geruest_diktiert"):
            self.bereiche.pop(tag, None)
        else:
            super().tag_remove(tag, a, b)

    def search(self, *a, **k):
        return ""

    def texte(self, tag):
        return [self.box.text[x:y] for x, y in self.bereiche.get(tag, [])]


class W(S.FakeWidget):
    def pack(self, *a, **k):
        pass

    def pack_forget(self):
        pass

    def place_forget(self):
        pass

    def winfo_ismapped(self):
        return False


def L(kurz, text, vorlage, seite=None, ziffer=1):
    return {"kurz": kurz, "text": text, "appc": "", "modalitaet": "Röntgen", "seite": seite, "vorlage": vorlage,
            "ohne_vorlage": False, "bekannt": True, "ziffer": ziffer}


DREI = [L("kniepatr", "Knie re. 2 Ebenen + Patella axial", "kniegelenk_in_2_ebenen_mit_patella_axial", "rechts", 1),
        L("uex1", "Untere Extremit.steh.Ganzaufn.1", "ganzbeinaufnahme_im_stand", None, 2),
        L("schulterr", "Schultergelenk rechts", "schultergelenk_in_2_ebenen", "rechts", 3)]
MAMMO = [L("mammo", "Mammographie bds.", "mammographie_beidseits", "beidseits", 1)]


def datei(name, d):
    p = os.path.join(ORDNER, name)
    with open(p + ".tmp", "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)
    os.replace(p + ".tmp", p)


def oeffnen(app, nr, aid, liste, benutzer="rg"):
    datei(cas.AUFTRAG, {"protokoll": 1, "auftrag_id": aid, "nr": nr, "benutzer": benutzer, "bruecke_pid": 4242,
                        "zeit": time.time(), "zeit_text": "", "testbefund": False})
    app._cas_einmal()
    S.pump(app, lambda: False, 0.3)
    datei(f"cas_leistungen_{aid}.json", {"protokoll": 1, "auftrag_id": aid, "nr": nr, "leistungen": liste,
                                         "zeit": time.time()})
    app._cas_einmal()
    S.pump(app, lambda: False, 0.4)


def neue_app():
    app = S.baue_app(mod)
    app.after_cancel = lambda *a: None
    app._cas, app._cas_aufnahmen, app._cas_test = None, [], False
    app._cas_kanal = cas.Kanal(ORDNER, pid=777, version="3.35.12", prozess_lebt=lambda pid: True)
    app._fensterziel = mod._fz.Fensterziel(None)
    app.destroy = lambda: None
    app.cas_band, app.cas_label, app.main_container = W(), S.FakeWidget(), S.FakeWidget()
    app.senf_zeile, app.senf_box = W(), W()
    app.senf_box.delete = app.senf_box.insert = lambda *a, **k: None
    app.cas_hinweis_label = S.FakeWidget()
    app.result_text._textbox = Tb(app.result_text)
    return app


def bis_ruhe(app, timeout=8):
    S.pump(app, lambda: app._job.zustand in ("READY", "ERROR") and app._status_raw != "PROCESSING", timeout)
    S.pump(app, lambda: False, 0.3)


def titel(t):
    return [z[3:] for z in t.split("\n") if z.startswith("## ") and z[3:] not in ("Befund", "Ergebnis")]


F = json.loads((HIER.parent / "regel_register" / "soll_faelle.json").read_text(encoding="utf-8"))
FALL = [x for x in (F["faelle"] if isinstance(F, dict) else F) if x["id"] == "RH57-KNIE-DIKTIERT"][0]
ZWEI = [dict(x, ziffer=x.get("ziffer") or i + 1) for i, x in enumerate(FALL["leistungen"])]


def geoeffnet(aid, nr="20261212027"):
    app = neue_app()
    oeffnen(app, nr, aid, ZWEI)
    datei(f"cas_ibl_{aid}.json", {"protokoll": 1, "auftrag_id": aid, "nr": nr, "bausteine": FALL["ibl"],
                                  "zeit": time.time()})
    app._cas_einmal()
    S.pump(app, lambda: False, 0.5)
    return app


# ───────────────────────────── 1. Öffnen: Gerüst mit LAMA ─────────────────────────────
app = geoeffnet("k1")
t1 = app.result_text.text
check("1: Knie vor Ganzbein, LAMA-Ergebnis im Gerüst, Feld = unberührtes Gerüst",
      titel(t1) == ["Kniegelenk rechts in 2 Ebenen mit Patella axial", "Ganzbeinaufnahme im Stand"]
      and "HKA 0,8°" in t1 and t1.count("## Ergebnis") == 2 and app._nur_geruest(), t1[-400:])   # RH43: je Untersuchung

# ───────────────────────────── 2. Aufnahme „Kniegelenk: …“ → Gerüst-Modus ─────────────────────────────
app.toggle_recording()
S.pump(app, lambda: app._aufnahme is not None and len(app._aufnahme.puffer) >= 15)
check("2: Aufnahme im Gerüst-Modus", app._einbau == mod._bf.GERUEST, app._einbau)
app.toggle_recording()
bis_ruhe(app)
t2 = app.result_text.text
gb = t2.split("## Ganzbeinaufnahme im Stand", 1)[-1].split("## Ergebnis")[0]
erg = t2.rsplit("## Ergebnis", 1)[-1]
erg_knie = t2.split("## Ganzbeinaufnahme im Stand", 1)[0].split("## Ergebnis")[-1]
check("2: Knie vor Ganzbein", titel(t2) == ["Kniegelenk rechts in 2 Ebenen mit Patella axial", "Ganzbeinaufnahme im Stand"],
      titel(t2))
check("2: Ganzbein behält den Normaltext (Georg 12.12., RH57)", "Regelrechte Artikulation in Articulatio coxae" in gb
      and "Unauffälliger Weichteilmantel" in gb, gb[:300])
# RH43 (Georg 18.12.2026, rg): Ergebnis je Untersuchung – Gonarthrose 1./2. unter dem Knie, LAMA-Beinachse unter dem Ganzbein
check("2: Ergebnis je Untersuchung: Gonarthrose 1./2. beim Knie, LAMA-Beinachse beim Ganzbein", t2.count("## Ergebnis") == 2
      and "1. Geringgradige laterale Gonarthrose" in erg_knie and "\nRegelrechte Beinachse rechts (HKA 0,8°, MAD 0,3 mm)."
      in erg and "Beinachse" not in erg_knie, t2[-900:])
check("2: Anmerkung (Traglinie) bleibt unter dem Ergebnis", "Traglinie des Ganzbeines" in erg, erg[-200:])

# ─────────── 3. getippter Text + INS (Abnahme text_ins, KL 12.12.) = Gerüst-Modus wie die Aufnahme (n3) ───────────
for kontrolle in (True, False):
    app = geoeffnet(f"k3{int(kontrolle)}", f"2026121203{int(kontrolle)}")
    app.transcript_text.delete("1.0", "end")
    app.transcript_text.insert("1.0", DIKTAT[0])
    app.befund_aus_text(kontrolle=kontrolle)
    einbau = app._einbau
    bis_ruhe(app)
    t3 = app.result_text.text
    wie = "INS" if kontrolle else "Knopf"
    erg3 = t3.rsplit("## Ergebnis", 1)[-1]
    erg3_knie = t3.split("## Ganzbeinaufnahme im Stand", 1)[0].split("## Ergebnis")[-1]
    gb3 = t3.split("## Ganzbeinaufnahme im Stand", 1)[-1].split("## Ergebnis")[0]
    check(f"3 ({wie}): getippter Text bei unberührtem Gerüst → Gerüst-Modus", einbau == mod._bf.GERUEST, einbau)
    check(f"3 ({wie}): Knie vor Ganzbein, Ergebnis je Untersuchung (RH43; LAMA beim Ganzbein)",
          titel(t3) == ["Kniegelenk rechts in 2 Ebenen mit Patella axial", "Ganzbeinaufnahme im Stand"]
          and t3.count("## Ergebnis") == 2 and "1. Geringgradige laterale Gonarthrose" in erg3_knie
          and "\nRegelrechte Beinachse rechts (HKA 0,8°, MAD 0,3 mm)." in erg3, t3)
    check(f"3 ({wie}): Ganzbein behält den Normaltext", "Unauffälliger Weichteilmantel" in gb3, gb3[:300])

print(f"\nFEHLER: {fails}")
sys.exit(1 if fails else 0)
