"""Gate kaiscribe-geruest-unauffaellig-plaza-n1 – EXE-Ablauf mit Attrappen (exe_stubs, kein Tk-Fenster, kein Google).

Georg 11.12.2026 (Nachtrag 18:21): „alle regionen rechts bereits mit Normalbefund beim öffnen … durch diktieren links live
geändert – dann hat man sowas wie einen check“. Echter CAS-Weg über die Datei-Schnittstelle der Brücke:
1. rg öffnet Knie + Ganzbein + Schulter → rechts das Gerüst (3 Titel, Ergebnis b), grau markiert, KEIN Modellaufruf.
2. Aufnahme: Live-Check rechts nach Satzende – Schulter-Abschnitt ändert sich, Satz farbig, Rest grau, kein Modell.
3. Von Hand rechts geändert → Live-Check aus, Text bleibt.
4. Stopp mit „Schulter: … Rest unauffällig.“ → EIN Modellaufruf, 3 Abschnitte, Ergebnis je Untersuchung (RH43), keine Prüfzeile.
5. „Schulter nicht durchgeführt“ → Team-Tagesliste (Datei), Abschnitt weg.
6. GERUEST_AUS = rg → altes Verhalten (Feld bleibt leer ohne IB Lab).
7. Mammo-Auftrag → kein Gerüst.
Synthetische Texte, keine Patientendaten.  Aufruf: python3 tests/offline/test_geruest_ui.py"""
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
# Der Erkenner-Ersatz liefert hier nichts: sein „Knie rechts unauffällig“ kam sonst manchmal in den Live-Stand (rund 3 % rot)
mod.speech_client = S.FakeSpeechClient(S.streaming_stub(antworten=()))
mod.keys_ready = lambda: True
mod._get_stt_access_token = lambda: "token"
mod._fokus_ist_eigenes_fenster = lambda: False
cas = mod._cas
MODELL = []
DIKTAT = ["Schulter: geringgradige Omarthrose. Rest unauffällig."]
mod._chirp3_worker = lambda pcm, sr, loc, token: DIKTAT[0]
mod._llm_aufruf = lambda p: (MODELL.append(p), "## Schultergelenk rechts in 2 Ebenen\n\n## Befund\nGeringgradige "
                                               "Omarthrose.\n\n## Ergebnis\nGeringgradige Omarthrose rechts.")[1]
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
mod.CFG.team_ordner = TEAM
mod.CFG.nur_befund = "aus"   # kaiscribe-nur-befund-exe-n1: hier die bisherige Ansicht (Nur Befund: test_nur_befund_exe_ui.py)
mod.CFG.nur_befund_datei = "aus"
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


# ───────────────────────────── 1. Gerüst beim Öffnen ─────────────────────────────
app = neue_app()
oeffnen(app, "20261211051", "g1", DREI)
t1 = app.result_text.text
check("1: rg öffnet Knie + Ganzbein + Schulter → Gerüst mit 3 Langform-Titeln",
      titel(t1) == ["Kniegelenk rechts in 2 Ebenen mit Patella axial", "Ganzbeinaufnahme im Stand",
                    "Schultergelenk rechts in 2 Ebenen"], t1[:300])
# RH43 (Georg 18.12.2026): rg – Ergebnis je Untersuchung statt Variante (b) (Schalter ergebnis_je_untersuchung)
check("1: Ergebnis je Untersuchung – 3 Ergebnisse, Schulter-Ergebnis im Schulter-Abschnitt",
      t1.count("## Ergebnis") == 3 and "## Ergebnis\nRegelrechte Darstellung des Schultergelenkes rechts."
      in t1.split("## Schultergelenk")[1], t1[-300:])
grau = app.result_text._textbox.texte("geruest_grau")
check("1: Normaltext grau markiert (Titel nie)", any("Patella in regelrechter Position" in x for x in grau)
      and not any("##" in x for x in grau), grau[:3])
check("1: kein Modellaufruf beim Öffnen", MODELL == [], MODELL)
check("1: Feld gilt als unberührtes Gerüst (Diktat → Gerüst-Modus)", app._nur_geruest())

# ───────────────────────────── 2. Live-Check während der Aufnahme ─────────────────────────────
app.toggle_recording()
S.pump(app, lambda: app._aufnahme is not None and len(app._aufnahme.puffer) >= 15)
check("2: Aufnahme im Gerüst-Modus", app._einbau == mod._bf.GERUEST, app._einbau)
app.stream_transcript = "Schulter: geringgradige Omarthrose. "
app._live_rechts()
S.pump(app, lambda: False, 0.2)
t2 = app.result_text.text
check("2: Live – Satz im Schulter-Abschnitt, Schulter-Ergebnis ersetzt (je Untersuchung)",
      "Geringgradige Omarthrose." in t2.split("## Schultergelenk")[1]
      and "## Ergebnis\nGeringgradige Omarthrose." in t2.split("## Schultergelenk")[1], t2[-500:])
check("2: Live – diktierter Satz farbig, Knie-Normaltext weiter grau",
      any("Omarthrose" in x for x in app.result_text._textbox.texte("geruest_diktiert"))
      and any("Patella" in x for x in app.result_text._textbox.texte("geruest_grau")), repr(app.result_text._textbox.bereiche)[:600])
check("2: Live ohne Modellaufruf", MODELL == [], len(MODELL))

# ───────────────────────────── 3. Von Hand rechts geändert → Live aus ─────────────────────────────
hand = app.result_text.text + "\nVon Hand."
app.result_text.text = hand
app.stream_transcript += "Kniegelenk: Gelenkerguss. "
app._live_rechts()
check("3: Eingriff von Hand → Live-Check aus, Text bleibt", app.result_text.text == hand and app._live_rechts_aus)

# ───────────────────────────── 4. Stopp → fertiger Befund ─────────────────────────────
app.toggle_recording()
bis_ruhe(app)
t4 = app.result_text.text
befund_aufrufe = [p for p in MODELL if p != "korrektur"]
check("4: „Rest unauffällig“ → genau EIN Befund-Modellaufruf (nur die Schulter)", len(befund_aufrufe) == 1, len(befund_aufrufe))
check("4: 3 Abschnitte, CAS-Reihenfolge, Ergebnis je Untersuchung (RH43)",
      titel(t4) == ["Kniegelenk rechts in 2 Ebenen mit Patella axial", "Ganzbeinaufnahme im Stand",
                    "Schultergelenk rechts in 2 Ebenen"] and t4.count("## Ergebnis") == 3, t4)
check("4: keine Prüfzeile „nicht diktiert“; rot nur die Seite des seitenlosen Ganzbeins (wird nie geraten)",
      [h for h in app._cas_hinweise if "bitte prüfen" in h] == [
          "Untere Extremit.steh.Ganzaufn.1: Seite weder in der CAS-Leistung noch im Diktat – bitte prüfen (wird nicht geraten)"],
      repr(app._cas_hinweise))
check("4: Normaltext bleibt grau (Check), Schulter-Satz nicht", any("Patella" in x for x in app.result_text._textbox.texte(
    "geruest_grau")) and not any("Omarthrose" in x for x in app.result_text._textbox.texte("geruest_grau")))
check("4: Strg+Z holt das Gerüst", app._rueck == t1 or app._vor_lauf == t1)
app.cas_abbrechen()
S.pump(app, lambda: False, 0.3)

# ───────────────────────────── 5. „nicht durchgeführt“ → Team-Tagesliste ─────────────────────────────
MODELL.clear()
DIKTAT[0] = "Schulter nicht durchgeführt. Alles unauffällig."
app = neue_app()
oeffnen(app, "20261211052", "g2", DREI)
app.toggle_recording()
S.pump(app, lambda: app._aufnahme is not None and len(app._aufnahme.puffer) >= 15)
app.toggle_recording()
bis_ruhe(app)
S.pump(app, lambda: any(f.startswith("team_") for f in os.listdir(TEAM)), 3)
t5 = app.result_text.text
check("5: Schulter-Abschnitt weg, Knie + Ganzbein normal, kein Modellaufruf",
      titel(t5) == ["Kniegelenk rechts in 2 Ebenen mit Patella axial", "Ganzbeinaufnahme im Stand"] and not MODELL,
      (t5[:200], app.transcript_text.text, app.final_transcript, [str(m)[-200:] for m in MODELL]))
dateien = [f for f in os.listdir(TEAM) if f.startswith("team_")]
inhalt = open(os.path.join(TEAM, dateien[0]), encoding="utf-8").read() if dateien else ""
check("5: Team-Tagesliste: „Leistung bitte stornieren“ mit Diktatnummer, ohne Patientendaten",
      "stornieren" in inhalt and "20261211052" in inhalt and "Schulter" in inhalt, inhalt)
app.cas_abbrechen()
S.pump(app, lambda: False, 0.3)

# ───────────────────────────── 6. Rollback-Schalter ─────────────────────────────
mod.CFG.geruest_aus = ["rg"]
app = neue_app()
oeffnen(app, "20261211053", "g3", DREI)
check("6: GERUEST_AUS = rg → kein Gerüst (altes Verhalten)", app.result_text.text == "", app.result_text.text[:100])
app.cas_abbrechen()
mod.CFG.geruest_aus = []

# ───────────────────────────── 7. Mammo ─────────────────────────────
app = neue_app()
oeffnen(app, "20261211054", "g4", MAMMO)
check("7: Mammo-Auftrag → kein Normal-Gerüst", "## Mammographie" not in app.result_text.text
      and app._normalgeruest_aktuell() is None, app.result_text.text[:100])
app.cas_abbrechen()

print(f"\n{'OK' if not fails else 'FEHLER'}: {fails} Fehler")
sys.exit(1 if fails else 0)
