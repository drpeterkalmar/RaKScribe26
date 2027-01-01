"""Gate kaiscribe-nur-befund-exe-n1 – EXE-Ablauf der Nur-Befund-Ansicht mit Attrappen (exe_stubs, kein Tk, kein Google).

Georg 15.12.2026: „Ich will in der Ordi aber auch jene Version sehen die ich bei mir zuhause in der Übung habe“ –
„Schau bitte dass es morgen bei mir sicher funktioniert.“ Echter CAS-Weg über die Datei-Schnittstelle der Brücke:
 1  rg öffnet Knie → Nur-Befund-Ansicht, Befund = Gerüst (nur_befund), kein Modell
 2  Aufnahme → Pause: Abschnitt wird eingearbeitet (ohne INS), Testdiktat wörtlich in Beschreibung UND Ergebnis
 3  Leiste ⇄ / ↶ / ✓, Strg+Z = Rückgängig, INS in Ruhe ohne Funktion
 4  EOL während der Aufnahme → vorgemerkt, Aufnahme endet, Rest eingearbeitet, EOL automatisch → CAS-Ergebnis mit Ziel
 5  Markierung + überdiktieren (Beschreibung und Ergebnis ziehen mit)
 6  Ziel „Zur Korrektur“ zentral gemerkt (nächster Fall), Notiz nie im Befund
 7  kp → alte Ansicht; Mammo → Nur-Befund-Gerüst (§14, Schalter mammo_geruest leer → alte Ansicht); zentraler
    Schalter rg=aus → alte Ansicht
 8  Notausgang ⋯ → „Alte Ansicht“ (Schalter geschrieben, sofort alt, nächster Fall alt) und Sprachbefehl „alte Ansicht“
12  Ganzes Diktat in der Ordi (kaiscribe-ganzes-diktat-ordi-n1): Befund sofort, KI ordnet nach, EOL höchstens bis zur Frist,
    zweites EOL sofort, Handänderung bleibt, KI-Ausfall. Teile 1–11 laufen mit der Rückweg-Datei {"rg": "aus"}.
 9  Fehler beim Einarbeiten → Abschnitt wörtlich angehängt (nichts geht verloren)
14  Abbrechen mit offener/pausierter Aufnahme → nächster Fall mit Gerüst, nichts vom alten (kaiscribe-abbrechen-pause-n1)
15  Startansicht ohne Fall: Nur-Befund-Ansicht „Bitte Fall wählen“, Diktieren ohne Patient über ⋯ (kaiscribe-startansicht-n1)
16  „Notiz an Hermes“: nie im Befund, Ablage auch ohne EOL, X: weg → lokal, „doch in den Befund“, kp (kaiscribe-notiz-hermes-n1)
Synthetische Texte, keine Patientendaten.  Aufruf: python3 tests/offline/test_nur_befund_exe_ui.py"""
import json
import os
import sys
import tempfile
import time
import types
import pathlib

HIER = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
import exe_stubs as S  # noqa: E402

mod = S.lade_rakscribe()
mod.keys_ready = lambda: True
mod._get_stt_access_token = lambda: "token"
mod._fokus_ist_eigenes_fenster = lambda: False
cas = mod._cas
MODELL, STT = [], []
DIKTAT = ["Mäßige medial betonte Femoropatellararthrose rechts. Rest unauffällig."]
mod._chirp3_worker = lambda pcm, sr, loc, token: (STT.append(len(pcm)), DIKTAT[0])[1]
mod._llm_aufruf = lambda p: (MODELL.append(p), "## X\n\n## Befund\nX.\n\n## Ergebnis\nX.")[1]
mod._korr.korrigieren = lambda t, key, block="", log=None: (MODELL.append("korrektur"), t)[1]
fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else f"\n{str(detail)[:1500]}\n")
    fails += (not ok)


ORDNER = tempfile.mkdtemp(prefix="rks_nb_cas_")
DATEN = tempfile.mkdtemp(prefix="rks_nb_daten_")
SCHALTER = os.path.join(DATEN, "nur_befund.json")
ZIEL = os.path.join(DATEN, "nur_befund_ziel.json")
mod.CFG.kompakt = ["kp"]
mod.CFG.senf_anzeige = ["kp"]
mod.CFG.sm_senf = []
mod.CFG.live_anzeige_aus = ["kp"]
mod.CFG.geruest_aus = []
mod.CFG.nur_befund = None
mod.CFG.nur_befund_datei = SCHALTER
mod.CFG.nur_befund_ziel_datei = ZIEL
GANZ = os.path.join(DATEN, "ganzes_diktat.json")
with open(GANZ, "w", encoding="utf-8") as f:
    json.dump({"rg": "aus"}, f)
mod.CFG.ganzes_diktat_datei = GANZ
mod.CFG.befund_texte_datei = "aus"
mod.CFG.schreibraum = "an"   # kaiscribe-schreibraum-umschalter-n1: Umschalter an (Teil 6b prüft „aus“)
mod.CFG.team_ordner = tempfile.mkdtemp(prefix="rks_nb_team_")
mod.CFG.lauf_ordner = os.path.join(tempfile.mkdtemp(prefix="rks_nb_laeufe_"), "laeufe")
mod.CFG.senf_ordner = tempfile.mkdtemp(prefix="rks_nb_senf_")


class W(S.FakeWidget):
    def pack(self, *a, **k):
        pass

    def pack_forget(self):
        pass

    def place_forget(self):
        pass

    def winfo_ismapped(self):
        return False


class Tb(S.FakeTb):
    def tag_configure(self, *a, **k):
        pass

    def tag_lower(self, *a):
        pass

    def search(self, *a, **k):
        return ""

    def _o(self, i):
        if isinstance(i, str) and "." in i and i.split(".")[0].isdigit() and "+" not in i:
            z, sp = (int(x) for x in i.split("."))
            zeilen = self.box.text.split("\n")
            return sum(len(x) + 1 for x in zeilen[:z - 1]) + sp
        return super()._o(i)


def L(kurz, text, vorlage, seite=None, ziffer=1):
    return {"kurz": kurz, "text": text, "appc": "", "modalitaet": "Röntgen", "seite": seite, "vorlage": vorlage,
            "ohne_vorlage": False, "bekannt": True, "ziffer": ziffer}


KNIE = [L("knie2r", "Kniegelenk re. 2 Ebenen", "kniegelenk_in_2_ebenen", "rechts")]
MAMMO = [L("mammo", "Mammographie bds.", "mammographie_beidseits", "beidseits")]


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
    app._cas_kanal = cas.Kanal(ORDNER, pid=777, version="3.35.20", prozess_lebt=lambda pid: True)
    app._fensterziel = mod._fz.Fensterziel(None)
    app.destroy = lambda: None
    app.cas_band, app.cas_label, app.main_container = W(), S.FakeWidget(), S.FakeWidget()
    app.senf_zeile, app.senf_box = W(), W()
    app.senf_box.delete = app.senf_box.insert = lambda *a, **k: None
    app.cas_hinweis_label = S.FakeWidget()
    app.result_text._textbox = Tb(app.result_text)
    app._nach_cas_minimieren = lambda: None
    app._senf_start = lambda a: setattr(app, "_senf", None)   # Senf-Takt (Netz) hier nicht – pump() kennt keine Wartezeit
    return app


def bis_ruhe(app, timeout=8):
    S.pump(app, lambda: app._job.zustand in ("READY", "ERROR") and app._status_raw != "PROCESSING"
           and not getattr(app, "_erg_offen", 0), timeout)
    S.pump(app, lambda: False, 0.3)


def aufnehmen(app, n=15):
    S.pump(app, lambda: app._aufnahme is not None and len(app._aufnahme.puffer) >= n)


def pause(app):
    app.sm_record()                      # Record während der Aufnahme = Pause
    S.pump(app, lambda: not getattr(app, "_erg_offen", 0), 6)
    S.pump(app, lambda: False, 0.2)


def antwort(aid):
    p = os.path.join(ORDNER, f"cas_antwort_{aid}.json")
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except OSError:
        return {}


def bef(t):
    return t.split("## Befund", 1)[1].split("## Ergebnis")[0]


def erg(t):
    return t.rsplit("## Ergebnis", 1)[1]


SATZ = "Mäßige medial betonte Femoropatellararthrose rechts"   # Ergebnis: + „(Arthrose Grad 3 nach Kellgren & Lawrence).“
# diagnose-beschreibung-n1 (Georg 16.12.2026 „Wir sagen diagnose und du beschreibst“): im Befund die Beschreibung
KL3 = "Femoropatellar mäßiggradige Gelenksspaltverschmälerung mit mäßigen Osteophyten und subchondraler Sklerosierung."

# ───────────────────────────── 1. Öffnen ─────────────────────────────
app = neue_app()
oeffnen(app, "20261215001", "n1", KNIE)
t1 = app.result_text.text
check("1: rg + Knie → Nur-Befund-Ansicht (Sitzung, Ansicht an)", app._nb is not None and app._nb_aktiv(),
      (app._nb, getattr(app, "_nb_ansicht", None)))
check("1: Befund = Gerüst wie Übung (Titel, Normaltext, Ergebnis), kein Modell", t1.startswith("## Kniegelenk rechts")
      and "Patella in regelrechter Position" in t1 and "## Ergebnis" in t1 and not MODELL, t1)
check("1: Gerüst-Text = Stand der Sitzung (nb_sitzung)", app._nb.letzter == t1)
uebung = app._nb.rechnen([]).text
check("1: Feld ≡ nur_befund.fall_rendern ohne Ereignisse", mod.br.edits_anwenden(uebung, mod.br.nummern_edits(uebung, None)) == t1)

# ───────────────────────────── 2. Aufnahme + Pause ─────────────────────────────
app.toggle_recording()
aufnehmen(app)
check("2: Aufnahme ohne Frage, Einbau „nur_befund“, kein Ziel/Cursor", app._einbau == mod.NB_EINBAU and app._nb_lauf
      and app._einfuegen_ziel is None, (app._einbau, app._einfuegen_ziel))
pause(app)
t2 = app.result_text.text
check("2: Pause → Abschnitt eingearbeitet (ohne INS): Beschreibung (K&L) im Befund, Testdiktat wörtlich im Ergebnis",
      KL3 in bef(t2) and SATZ in erg(t2) and "arthrose" not in bef(t2).lower(), t2)
check("2: kein Modellaufruf, genau 1 Spracherkennung (Abschnitt)", not MODELL and len(STT) == 1, (MODELL, STT))
check("2: Aufnahme läuft weiter (Pause), Diktat links (ausgeblendet) mitgeschrieben",
      app._job.zustand == "PAUSED" and DIKTAT[0] in app.transcript_text.text, (app._job.zustand, app.transcript_text.text))

# ───────────────────────────── 3. Leiste + Strg+Z + INS ─────────────────────────────
app._nb_leiste("seite_wechseln")
t3 = app.result_text.text
check("3: ⇄ Seite wechseln (Leiste) in der Pause: Titel, Befund, Ergebnis links", "Kniegelenk links" in t3
      and "Femoropatellararthrose links" in erg(t3) and "rechts" not in t3, t3)
app._nb_leiste("rueckgaengig")
check("3: ↶ Rückgängig (Leiste): wieder rechts", app.result_text.text == t2, app.result_text.text)
app.sm_record()                           # weiter
aufnehmen(app, len(app._aufnahme.puffer) + 10)
DIKTAT[0] = "Kein Gelenkerguss."
app.toggle_recording()                    # F10 = Stopp
bis_ruhe(app)
t3b = app.result_text.text
check("3: Stopp → Rest sofort eingearbeitet, Zustand Ruhe, kein Modell", "Kein Gelenkerguss." in bef(t3b)
      and SATZ in erg(t3b) and app._job.zustand == "READY" and not MODELL and not app._nb_lauf,
      (app._job.zustand, t3b))
app.sm_ins()
check("3: INS in Ruhe ohne Funktion (kein Neuaufbau, kein Modell)", app.result_text.text == t3b and not MODELL)
r = app._rueckgaengig()
check("3: Strg+Z = Rückgängig wie gesprochen (letzter Abschnitt weg)", r == "break" and "Kein Gelenkerguss" not in
      app.result_text.text and SATZ in app.result_text.text, app.result_text.text)
app._nb_leiste("unauffaellig")
check("3: ✓ Rest unauffällig (Leiste) – Befund bleibt, nichts rot", SATZ in app.result_text.text
      and not app._nb.stand.rot)

# ───────────────────────────── 4. EOL während der Aufnahme ─────────────────────────────
DIKTAT[0] = "Kein Gelenkerguss."
app.toggle_recording()
aufnehmen(app)
app.befund_fertig()                       # EOL während der Aufnahme
check("4: EOL während Aufnahme → vorgemerkt, Aufnahme endet", app._nb is None or app._nb.eol.vorgemerkt
      or bool(antwort("n1")), app._job.zustand)
bis_ruhe(app)
S.pump(app, lambda: antwort("n1").get("status") == "fertig", 4)
a = antwort("n1")
txt = open(a.get("text_datei", "/nix"), encoding="utf-8").read() if a.get("text_datei") else ""
check("4: alles eingearbeitet → EOL automatisch: CAS-Ergebnis mit Testdiktat + Nachtrag, Ziel Vidierliste",
      a.get("status") == "fertig" and SATZ in txt and "Kein Gelenkerguss." in txt and a.get("ziel") == "vidierliste"
      and a.get("nur_befund") is True, (a, txt))
check("4: nach EOL Felder leer, Sitzung zu, kein Modell", app._nb is None and not app.result_text.text.strip()
      and not MODELL)
laeufe = os.listdir(mod.CFG.lauf_ordner) if os.path.isdir(mod.CFG.lauf_ordner) else []
check("4: Lauf-Datei je Aufnahme (heute-schon-diktiert-Warnung wie bisher)",
      any(f.startswith("20261215001_") for f in laeufe), laeufe)

# ───────────────────────────── 5. Markierung überdiktieren ─────────────────────────────
DIKTAT[0] = "Geringgradige Gonarthrose medial."
app = neue_app()
oeffnen(app, "20261215002", "n2", KNIE)
app.toggle_recording()
aufnehmen(app)
app.toggle_recording()
bis_ruhe(app)
t5 = app.result_text.text
i = t5.index("Geringgradige")
app.result_text._textbox.sel = (i, i + len("Geringgradige"))
DIKTAT[0] = "Mäßige"
app.toggle_recording()
aufnehmen(app)
app.toggle_recording()
bis_ruhe(app)
t5b = app.result_text.text
check("5: Markierung überdiktiert – Beschreibung UND Ergebnis ziehen mit", "Medial mäßiggradige Gelenksspaltverschmälerung"
      in bef(t5b) and "Mäßiggradige Gonarthrose rechts medial (Arthrose Grad 3" in erg(t5b) and "Geringgradige" not in t5b
      and "eringe Osteophytenbildung" not in t5b, t5b)

# ───────────────────────────── 6. Ziel + Notiz ─────────────────────────────
DIKTAT[0] = "Notiz: bitte Zuweiser anrufen. Zur Korrektur."
app.toggle_recording()
aufnehmen(app)
app.toggle_recording()
bis_ruhe(app)
check("6: „Zur Korrektur“ → Ziel Schreibraum, zentral gemerkt", app._nb.ziel == "schreibraum"
      and json.load(open(ZIEL, encoding="utf-8")).get("rg", {}).get("ziel") == "schreibraum")
check("6: Notiz nie im Befund (Hinweisleiste)", "anrufen" not in app.result_text.text
      and app._nb.stand.notizen == ["Bitte Zuweiser anrufen"], (app._nb.stand.notizen, app.result_text.text[-200:]))
app.befund_fertig()
S.pump(app, lambda: antwort("n2").get("status") == "fertig", 3)
check("6: EOL in Ruhe → sofort, Ziel + Notiz an die Brücke", antwort("n2").get("ziel") == "schreibraum"
      and antwort("n2").get("notizen") == ["Bitte Zuweiser anrufen"], antwort("n2"))
app = neue_app()
oeffnen(app, "20261215003", "n3", KNIE)
check("6: nächster Fall startet mit der gemerkten Einstellung (Schreibraum)", app._nb is not None
      and app._nb.ziel == "schreibraum")
app._nb_ziel_umschalten()
check("6: Umschalter → Vidierliste, gemerkt", json.load(open(ZIEL, encoding="utf-8"))["rg"]["ziel"] == "vidierliste")
app.cas_abbrechen()
S.pump(app, lambda: False, 0.2)

# ─────────────── 6b. SCHREIBRAUM aus (Standard, Brücke kann es nicht): kein Knopf, Sprache wirkungslos ───────────────
mod.CFG.schreibraum = "aus"
with open(ZIEL, "w", encoding="utf-8") as f:
    json.dump({"rg": {"ziel": "schreibraum"}}, f)
app = neue_app()
oeffnen(app, "20261215016", "n16", KNIE)
check("6b: aus → Fall startet mit Vidierliste trotz gemerktem Schreibraum", app._nb is not None
      and app._nb.ziel == "vidierliste", getattr(app._nb, "ziel", None))
app._nb_ziel_umschalten()
check("6b: aus → Umschalter wirkungslos", app._nb.ziel == "vidierliste"
      and json.load(open(ZIEL, encoding="utf-8"))["rg"]["ziel"] == "schreibraum")
DIKTAT[0] = "Zur Korrektur."
app.toggle_recording()
aufnehmen(app)
app.toggle_recording()
bis_ruhe(app)
check("6b: aus → „Zur Korrektur“ bleibt Vidierliste, nichts gemerkt", app._nb.ziel == "vidierliste"
      and json.load(open(ZIEL, encoding="utf-8"))["rg"]["ziel"] == "schreibraum", app._nb.ziel)
app.befund_fertig()
S.pump(app, lambda: antwort("n16").get("status") == "fertig", 3)
check("6b: aus → Brücke bekommt Ziel Vidierliste", antwort("n16").get("ziel") == "vidierliste", antwort("n16"))
mod.CFG.schreibraum = "an"
with open(ZIEL, "w", encoding="utf-8") as f:
    json.dump({"rg": {"ziel": "vidierliste"}}, f)

# ───────────────────────────── 7. alte Ansicht: kp, Mammo, Schalter ─────────────────────────────
app = neue_app()
oeffnen(app, "20261215004", "n4", KNIE, benutzer="kp")
check("7: kp → keine Nur-Befund-Sitzung (alte Ansicht)", app._nb is None and not app._nb_aktiv())
app.cas_abbrechen()
S.pump(app, lambda: False, 0.2)
app = neue_app()
app._nb_ansicht = True                    # vom vorigen rg-Fall
oeffnen(app, "20261215005", "n5", MAMMO)
# kaiscribe-besprochenes-bauen-n2 (§14, Georg 17.12.2026): rg + Mammo → Nur-Befund mit EINEM Mammo-Abschnitt (ohne
# Vorbefund: nur Titel + rote Zeile, nie Normalbefund), keine Mammo-Maske
check("7: rg + Mammo → Nur-Befund-Gerüst (Mammo-Abschnitt, rote Zeile, keine Maske)", app._nb is not None
      and app._nb_aktiv() and "## Mammographie beidseits" in app.result_text.text
      and "⚠ Prüfen: kein Vorbefund übernommen (kein Vorbefund vorhanden) – Befund bitte diktieren" in app.result_text.text
      and "BI-RADS 1" not in app.result_text.text and getattr(app, "_maske", None) is None, app.result_text.text)
app.cas_abbrechen()
S.pump(app, lambda: False, 0.2)
import nur_befund as _NBR  # noqa: E402  (dasselbe Modul wie in der EXE)
_alt_mg = _NBR.regeln().get("mammo_geruest")
_NBR.regeln()["mammo_geruest"] = {"kuerzel": []}      # Schalter mammo_geruest leer = alter Weg
app = neue_app()
app._nb_ansicht = True
oeffnen(app, "20261215015", "n15", MAMMO)
check("7: Schalter mammo_geruest leer → rg + Mammo wie bisher alte Ansicht", app._nb is None and not app._nb_ansicht)
# kaiscribe-rh58-mammo-vb-fehlt-n1 (Georg 18.12.2026 „Das brauch ich nicht.“): rg bekommt auch in der alten Ansicht keine Maske
check("7 RH58: rg (Schalter mammo_maske_aus) → auch in der alten Ansicht keine Mammo-Maske", getattr(app, "_maske", None) is None)
app.cas_abbrechen()
S.pump(app, lambda: False, 0.2)
_NBR.regeln()["mammo_geruest"] = _alt_mg
app = neue_app()
oeffnen(app, "20261215025", "n25", MAMMO, benutzer="xy")
check("7 RH58: anderes Kürzel ohne Nur Befund → Mammo-Maske wie bisher", getattr(app, "_maske", None) is not None)
app.cas_abbrechen()
S.pump(app, lambda: False, 0.2)

# ── kaiscribe-rh58-mammo-vb-fehlt-n1 (RH58/RH74 18.12.2026): Kontext (Vorbefund) kommt Sekunden NACH den Leistungen ──
VB_TEXT = ("Mammographie beidseits und Mammasonographie beidseits\n\nInspektion und Palpation: Unauffällig, Axillen frei."
           "\n\nMammographie: Vergleich mit einer Untersuchung Dezember 24. Keine Befundänderung. Regelrecht strukturiertes "
           "Mammaparenchym.\n\nSonographie: Keine suspekten Veränderungen.\n\nErgebnis:\nUnauffälliger Befund.\nACR: C\n"
           "BIRADS: 1\n\nMit freundlichen Grüßen")
M58 = [L("mam4", "Mammographie Kontrolle bds.", "mammographie_beidseits", "beidseits"),
       L("usmo", "Mamma (Sono)", "mammasonographie_beidseits", "beidseits", 2)]


def kontext(aid, nr, vb):
    datei(f"cas_kontext_{aid}.json", {"protokoll": 1, "auftrag_id": aid, "nr": nr, "zuweiser": "", "info": "",
                                      "vorbefund": vb, "zeit": time.time()})


app = neue_app()
app._nb_ansicht = True
oeffnen(app, "20261218058", "r58", M58)
check("RH58: vor dem Kontext rote Zeile MIT Grund (nie stumm)", "⚠ Prüfen: kein Vorbefund übernommen (kein Vorbefund "
      "vorhanden) – Befund bitte diktieren" in app.result_text.text, app.result_text.text)
kontext("r58", "20261218058", {"nr": "20251126007", "datum": "2025-11-26", "untersuchung": "Mammographie Kontrolle bds.",
                               "kurz": "mam4", "mammo": True, "werte": {"acr": "C", "birads": "1"}, "text": VB_TEXT})
app._cas_einmal()
S.pump(app, lambda: False, 0.4)
t58 = app.result_text.text
check("RH58: Vorbefund kommt nach → Gerüst mit Vorbefund (wörtlich bis ACR/BI-RADS + rote Prüfzeile), keine Maske",
      "⚠ Prüfen: Vorbefund vom 26.11.2025 übernommen – bitte prüfen" in t58 and "kein Vorbefund" not in t58
      and "Regelrecht strukturiertes Mammaparenchym." in t58 and "ACR: C" in t58 and "Grüßen" not in t58
      and app._nb is not None and app._nb.vorbefund and getattr(app, "_maske", None) is None, t58)
check("RH58: Sitzung-Stand = Feld (Reset zeigt den Vorbefund)", app._nb.letzter == t58
      and "Vorbefund vom 26.11.2025" in app._nb.zuruecksetzen().text)
app.cas_abbrechen()
S.pump(app, lambda: False, 0.2)
# RH58 11:09:57 (Log): derselbe Fall neu geöffnet („ersetzt“), unberührtes Gerüst stand noch da → früher keine Sitzung,
# alte Ansicht + Mammo-Maske. Jetzt: Sitzung des neuen Auftrags, Vorbefund nachgetragen, keine Maske
app = neue_app()
app._nb_ansicht = True
oeffnen(app, "20261218058", "r58c", M58)
oeffnen(app, "20261218058", "r58d", M58)
check("RH58 wieder geöffnet: Nur-Befund-Sitzung des neuen Auftrags (nicht alte Ansicht), keine Maske",
      app._nb is not None and app._nb_aktiv() and getattr(app, "_maske", None) is None, (app._nb, app._maske))
kontext("r58d", "20261218058", {"nr": "20251126007", "datum": "2025-11-26", "untersuchung": "Mammographie Kontrolle bds.",
                                "kurz": "mam4", "mammo": True, "werte": {"acr": "C", "birads": "1"}, "text": VB_TEXT})
app._cas_einmal()
S.pump(app, lambda: False, 0.4)
check("RH58 wieder geöffnet: Vorbefund nachgetragen", "Vorbefund vom 26.11.2025 übernommen" in app.result_text.text,
      app.result_text.text)
app.cas_abbrechen()
S.pump(app, lambda: False, 0.2)

app = neue_app()
oeffnen(app, "20261218074", "r74", KNIE)
app._nb_schritt({"art": "diktat", "text": "Unverändert zur Voruntersuchung."}, "Test")
vor = app.result_text.text
kontext("r74", "20261218074", {"nr": "20251201009", "datum": "2025-12-01", "untersuchung": "Kniegelenk re. 2 Ebenen",
                               "kurz": "knie2r", "text": "Kniegelenk rechts\n\nBefund:\nKeine Fraktur. Gelenkspalt "
                               "regelrecht.\n\nErgebnis:\nUnauffälliger Befund."})
app._cas_einmal()
S.pump(app, lambda: False, 0.4)
t74 = app.result_text.text
check("RH74 (alle Untersuchungsarten): „unverändert“ vor dem Kontext → danach mit Vorbefund neu gerechnet",
      "Keine Voruntersuchung vorhanden" in vor and "Keine Voruntersuchung vorhanden" not in t74
      and "01.12.2025" in t74, (vor, t74))
app.cas_abbrechen()
S.pump(app, lambda: False, 0.2)
with open(SCHALTER, "w", encoding="utf-8") as f:
    json.dump({"rg": "aus"}, f)
app = neue_app()
oeffnen(app, "20261215006", "n6", KNIE)
check("7: zentraler Schalter rg=aus → alte Ansicht (Gerüst wie bisher)", app._nb is None and not app._nb_aktiv()
      and "## Kniegelenk rechts" in app.result_text.text)
app.cas_abbrechen()
S.pump(app, lambda: False, 0.2)
os.remove(SCHALTER)

# ───────────────────────────── 8. Notausgang ─────────────────────────────
app = neue_app()
oeffnen(app, "20261215007", "n7", KNIE)
check("8: Fall mit Nur Befund", app._nb_aktiv())
app._nb_alte_ansicht("Menü")
check("8: ⋯ → Alte Ansicht: sofort alt, Befund bleibt stehen", not app._nb_aktiv() and not app._nb_ansicht
      and "## Kniegelenk rechts" in app.result_text.text)
check("8: Schalter zentral rg=aus geschrieben", json.load(open(SCHALTER, encoding="utf-8")).get("rg") == "aus")
MODELL.clear()
DIKTAT[0] = "Kniegelenk: geringgradige Gonarthrose. Rest unauffällig."
app.toggle_recording()
aufnehmen(app)
app.toggle_recording()
bis_ruhe(app)
check("8: danach diktieren geht sofort weiter (alter Weg, Einbau ≠ nur_befund)", app._einbau != mod.NB_EINBAU
      and app._job.zustand == "READY" and "onarthrose" in app.result_text.text, (app._einbau, app.result_text.text))
app.cas_abbrechen()
S.pump(app, lambda: False, 0.2)
app = neue_app()
oeffnen(app, "20261215008", "n8", KNIE)
check("8: nächster Fall alt (Schalter gelesen beim Öffnen)", app._nb is None)
app._nb_wieder_an()
check("8: ☰ → Nur-Befund-Ansicht wieder an → Schalter rg=an", json.load(open(SCHALTER, encoding="utf-8")).get("rg") == "an")
app.cas_abbrechen()
S.pump(app, lambda: False, 0.2)
app = neue_app()
oeffnen(app, "20261215009", "n9", KNIE)
DIKTAT[0] = "Gelenkspalt medial gering verschmälert. Alte Ansicht."
app.toggle_recording()
aufnehmen(app)
app.toggle_recording()
bis_ruhe(app)
check("8: Sprachbefehl „alte Ansicht“: Satz eingearbeitet, Befehl nicht im Befund, danach alt",
      "Gelenkspalt medial gering verschmälert." in app.result_text.text and "Ansicht" not in app.result_text.text
      and not app._nb_aktiv() and json.load(open(SCHALTER, encoding="utf-8")).get("rg") == "aus", app.result_text.text)
app.cas_abbrechen()
S.pump(app, lambda: False, 0.2)
os.remove(SCHALTER)

# ───────────────────────────── 9. Fehler beim Einarbeiten → nichts geht verloren ─────────────────────────────
app = neue_app()
oeffnen(app, "20261215010", "n10", KNIE)
app._nb.ereignis = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("Testfehler"))
DIKTAT[0] = "Kleiner Satz zum Retten."
app.toggle_recording()
aufnehmen(app)
app.toggle_recording()
bis_ruhe(app)
check("9: Rechenfehler → Abschnitt wörtlich im Befund, Zustand Ruhe", "Kleiner Satz zum Retten" in app.result_text.text
      and app._job.zustand == "READY", (app._job.zustand, app.result_text.text[-300:]))

# ───────────────────── 10. Befund-Vorschau / Druckansicht (Georg 17.12.2026, besprochenes-bauen-n1) ─────────────────────
class _TkAttrappe:
    """tk-Ersatz für das Vorschau-Fenster: zählt, was gezeichnet wird (kein echtes Fenster)."""
    offen = []

    class _W:
        def __init__(self, *a, **k):
            self.k, self.items, self.bind_ = k, [], {}

        def __getattr__(self, n):
            if n.startswith("create_"):
                return lambda *a, **k: self.items.append((n, a, k))
            return lambda *a, **k: None

        def bind(self, ev, fn):
            self.bind_[ev] = fn

        def winfo_exists(self):
            return self in _TkAttrappe.offen

        def destroy(self):
            if self in _TkAttrappe.offen:
                _TkAttrappe.offen.remove(self)

    class Toplevel(_W):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            _TkAttrappe.offen.append(self)

    Frame = Label = Button = Scrollbar = _W

    class Canvas(_W):
        alle = []

        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            _TkAttrappe.Canvas.alle.append(self)


_echtes_tk = mod.tk
mod.tk = _TkAttrappe
app = neue_app()
app.winfo_screenheight = lambda: 1080
oeffnen(app, "20261215020", "n20", KNIE)
vorher = app.result_text.text
n = app._druck_vorschau("Menü")
lw = _TkAttrappe.Canvas.alle[-1] if _TkAttrappe.Canvas.alle else None
texte = [k.get("text") for n_, a, k in (lw.items if lw else []) if n_ == "create_text"]
check("10: ⋯ → Vorschau (rg): Fenster mit 1 Seite, Briefkopf, Titel, Gruß, Unterschrift Riegler, QR-Feld",
      (n == 1 and app._druck_zustand()["offen"] and "BEFUND" in texte and "Kniegelenk rechts in 2 Ebenen" in texte
       and "Mit bestem Dank für die Überweisung" in texte and "Priv.-Doz. Dr. Georg Riegler" in texte and "QR" in texte
       and "Ergebnis:" in texte), (n, texte[:40]))
check("10: Vorschau ändert nichts am Befund (nur Ansicht), keine Antwort an CAS", app.result_text.text == vorher
      and antwort("n20").get("status") != "fertig", (antwort("n20"), app.result_text.text[:200]))
app._druck_schliessen()
check("10: Schließen → zu, zurück zum Befund", not app._druck_zustand()["offen"] and app.result_text.text == vorher)
DIKTAT[0] = "Mäßige medial betonte Femoropatellararthrose rechts. Vorschau."
app.toggle_recording()
aufnehmen(app)
app.toggle_recording()
bis_ruhe(app)
S.pump(app, lambda: app._druck_zustand()["offen"], 2)
check("10: Sprachbefehl „Vorschau“ (eigener Satz): Satz eingearbeitet, „Vorschau“ nicht im Befund, Fenster offen",
      SATZ in app.result_text.text and "Vorschau" not in app.result_text.text and app._druck_zustand()["offen"],
      (app.result_text.text[-300:], app._druck_zustand()))
app.befund_fertig()
S.pump(app, lambda: antwort("n20").get("status") == "fertig", 3)
check("10: EOL wie bisher (Befund an CAS), Vorschau danach geschlossen", antwort("n20").get("status") == "fertig"
      and not _TkAttrappe.offen, (antwort("n20"), _TkAttrappe.offen))
app = neue_app()
app.winfo_screenheight = lambda: 1080
oeffnen(app, "20261215021", "n21", KNIE, benutzer="kp")
check("10: kp → keine Vorschau (Schalter kp aus, alte Ansicht unverändert)", not app._druck_an()
      and app._druck_vorschau("Menü") is None and not _TkAttrappe.offen)
app.cas_abbrechen()
S.pump(app, lambda: False, 0.2)
mod.tk = _echtes_tk

# ───── 11. rh59-herkunft (17.12.2026): Pause eingearbeitet, dann Fenster zu bzw. Abbrechen (ohne Stopp) → Lauf-Datei ─────
def _laeufe(nr):
    o = mod.CFG.lauf_ordner
    return [f for f in (os.listdir(o) if os.path.isdir(o) else []) if f.startswith(nr + "_") and f.endswith(".json")]   # .tmp = wird gerade geschrieben


def _lauf(nr):
    with open(os.path.join(mod.CFG.lauf_ordner, sorted(_laeufe(nr))[-1]), encoding="utf-8") as f:
        return json.load(f)


DIKTAT[0] = "Mäßige medial betonte Femoropatellararthrose rechts. Rest unauffällig."
for weg, nr, aid in (("Fenster zu", "20261215031", "n31"), ("Abbrechen", "20261215032", "n32")):
    app = neue_app()
    app._ergaenzung_offen_fragen = lambda *a: False
    oeffnen(app, nr, aid, KNIE)
    app.toggle_recording()
    aufnehmen(app)
    pause(app)
    check(f"11 {weg}: nach Pause noch keine Lauf-Datei", not _laeufe(nr), _laeufe(nr))
    app._job.zustand = "READY"     # Aufnahme steht (Pause), Fenster bzw. Auftrag wird zugemacht
    if weg == "Fenster zu":
        app._schliessen()
    else:
        app.cas_abbrechen()
    S.pump(app, lambda: bool(_laeufe(nr)), 3)
    d = _lauf(nr) if _laeufe(nr) else {}
    check(f"11 {weg}: genau 1 Lauf-Datei mit STT-Rohtext (Diktat) und Befund, Maske nur_befund",
          len(_laeufe(nr)) == 1 and SATZ in (d.get("stt_roh") or "") and d.get("maske") == "nur_befund"
          and SATZ in (d.get("ergebnis_vorschlag") or ""), (_laeufe(nr), d))
    app._nb_lauf_beim_schliessen()
    S.pump(app, lambda: False, 0.3)
    check(f"11 {weg}: zweites Schließen schreibt nichts doppelt", len(_laeufe(nr)) == 1, _laeufe(nr))
app = neue_app()
oeffnen(app, "20261215033", "n33", KNIE)
check("11: neuer Fall → Diktat des vorigen Falls ist weg (nie mitprotokolliert)",
      not getattr(app, "_nb_diktat", "") and not _laeufe("20261215033"))
app._nb_diktat, app._nb_protokolliert = "alt", False
oeffnen(app, "20261215034", "n34", KNIE)
check("11: Fallwechsel leert _nb_diktat", app._nb_diktat == "")

# ───── 12. ganzes Diktat in der Ordi (kaiscribe-ganzes-diktat-ordi-n1, Georg 26.12.2026 „Bezüglich Ordi ja“) ─────
import threading  # noqa: E402
sys.path.insert(0, str(HIER.parents[1] / "tools" / "uebung"))
import soll_faelle as SF  # noqa: E402

os.remove(GANZ)
FALL = next(f for f in SF.faelle_lesen() if f["id"] == "GANZ-RH25-EIN-PUNKT")
SOLL_T = "7. bis 9. Rippe rechts"


class Ki:
    """KI-Weiche als Attrappe: antwortet erst, wenn „los“ gesetzt ist; fehler = Ausfall."""
    anbieter, sender, namen, zuletzt = "anthropic", object(), [], "attrappe"

    def __init__(self):
        self.los, self.rufe, self.fehler = threading.Event(), 0, None

    def __call__(self, prompt, *_a, **_k):
        self.rufe += 1
        self.los.wait(15)
        if self.fehler:
            raise self.fehler
        return SF.attrappe("\n".join(z for z in prompt.split("\n") if not z.startswith("[Anweisung] Befund neu ordnen")))

    def name(self):
        return "attrappe"


def fall12(nr, aid, text=None, ki=None):
    global app
    mod.KI_GEN = ki = ki or Ki()
    app = neue_app()
    oeffnen(app, nr, aid, FALL["leistungen"])
    DIKTAT[0] = text or FALL["ereignisse"][0]["text"]
    app.toggle_recording()
    aufnehmen(app)
    app.toggle_recording()
    bis_ruhe(app)
    return ki


def gesendet(aid):
    a = antwort(aid)
    return a, (open(a["text_datei"], encoding="utf-8").read() if a.get("text_datei") else "")


def stand12():
    return (app._nb.stand.ganzes_diktat or {}).get("weg") if app._nb is not None else None


alt_gen = mod.KI_GEN
ki = fall12("20261230001", "g1")
regel = app.result_text.text
check("12: Fall rechnet mit dem ganzen Diktat, Befund steht sofort da, KI läuft im Hintergrund, Diktat frei",
      app._nb.ganz and SOLL_T in regel and stand12() == "wartet" and ki.rufe == 1 and app._job.zustand == "READY", (stand12(), ki.rufe, regel))
ki.los.set()
S.pump(app, lambda: stand12() == "neu", 5)
check("12: Antwort da → Befund wie in der Übung", stand12() == "neu" and SF.norm(app.result_text.text).split("## Ergebnis")[1]
      == SF.norm(FALL["soll"]).split("## Ergebnis")[1] and "Kallusbildung" in bef(app.result_text.text), app.result_text.text)
app.befund_fertig()
S.pump(app, lambda: antwort("g1").get("status") == "fertig", 4)
a, txt = gesendet("g1")
check("12: EOL → Befund an CAS, keine Prüfzeile, Weg im Nachvollzug", a.get("status") == "fertig" and not a.get("pruefzeilen")
      and a.get("ziel") == "vidierliste" and "ganzes Diktat: neu" in (a.get("nachvollzug") or {}).get("modell", ""), a)

ki = fall12("20261230002", "g2")
app.befund_fertig()
S.pump(app, lambda: False, 0.3)
check("12: EOL, während die KI rechnet → vorgemerkt, nichts gesendet", app._nb is not None and app._nb.eol.vorgemerkt and antwort("g2").get("status") != "fertig")
ki.los.set()
S.pump(app, lambda: antwort("g2").get("status") == "fertig", 5)
a, txt = gesendet("g2")
check("12: … geht von selbst mit dem geordneten Befund hinaus", a.get("status") == "fertig" and not a.get("pruefzeilen") and SOLL_T in txt, a)

ki = fall12("20261230003", "g3")
regel = app.result_text.text
app.befund_fertig()
S.pump(app, lambda: False, 0.2)
app._nb.ki_bis = time.monotonic() - 1
app._nb_frist_um(app._nb, app._nb._ki_lauf)
S.pump(app, lambda: antwort("g3").get("status") == "fertig", 4)
a, txt = gesendet("g3")
check("12: Frist um → EOL geht mit dem Befund, der dasteht, Prüfzeile, Ziel Schreibraum", a.get("status") == "fertig" and SOLL_T in txt
      and a.get("ziel") == "schreibraum" and len(a.get("pruefzeilen") or []) == 1 and "⚠" not in txt, a)
ki.los.set()
S.pump(app, lambda: False, 0.5)
check("12: Antwort nach dem Absenden ändert nichts mehr", app._nb is None and not app.result_text.text.strip(), app.result_text.text)

ki = fall12("20261230004", "g4")
app.befund_fertig()
S.pump(app, lambda: False, 0.1)
app.befund_fertig()
S.pump(app, lambda: False, 0.2)
check("12: Doppelklick auf EOL sendet nicht versehentlich", antwort("g4").get("status") != "fertig")
app._nb_eol_seit -= 2
app.befund_fertig()
S.pump(app, lambda: antwort("g4").get("status") == "fertig", 4)
check("12: zweites EOL → geht sofort so hinaus, Prüfzeile", antwort("g4").get("status") == "fertig" and antwort("g4").get("pruefzeilen"), antwort("g4"))
ki.los.set()

ki = fall12("20261230005", "g5")
app.result_text.text += " Von Hand."
hand = app.result_text.text
ki.los.set()
S.pump(app, lambda: not app._nb.ki_laeuft(), 5)
S.pump(app, lambda: False, 0.3)
check("12: spätes Ergebnis nie über eine Handänderung", app.result_text.text == hand, app.result_text.text)
app.befund_fertig()
S.pump(app, lambda: antwort("g5").get("status") == "fertig", 4)
a, txt = gesendet("g5")
check("12: … und sie geht so hinaus", "Von Hand." in txt, a)

ki = fall12("20261230006", "g6")
regel = app.result_text.text
ki.fehler = mod._la.OhneKi("Schlüssel", "beschreibung")
ki.los.set()
S.pump(app, lambda: stand12() == "ohne_ki", 5)
check("12: KI-Ausfall → bisheriger Befund bleibt, Prüfzeile", stand12() == "ohne_ki" and app.result_text.text == regel, (stand12(), app.result_text.text))
ki.fehler = None
app._nb_leiste("neu_ordnen")
S.pump(app, lambda: stand12() == "neu", 5)
check("12: ⟲ Neu ordnen → jetzt geordnet", stand12() == "neu", stand12())
geordnet = app.result_text.text
app.toggle_recording()
aufnehmen(app)
DIKTAT[0] = "Kein Pneumothorax."
app.toggle_recording()
bis_ruhe(app)
S.pump(app, lambda: not app._nb.ki_laeuft(), 5)
check("12: danach weiter diktieren geht, nichts verloren", "Pneumothorax" in app.result_text.text and SOLL_T in app.result_text.text, app.result_text.text)
app._nb_leiste("rueckgaengig")
S.pump(app, lambda: not app._nb.ki_laeuft(), 5)
S.pump(app, lambda: False, 0.2)
check("12: ↶ Rückgängig → wieder der Befund davor", app.result_text.text == geordnet, app.result_text.text)
app.cas_abbrechen()
S.pump(app, lambda: False, 0.2)

ki = Ki()
mod.KI_GEN = ki
app = neue_app()
oeffnen(app, "20261230007", "g7", FALL["leistungen"], benutzer="kp")
check("12: kp unverändert (kein ganzes Diktat, kein Aufruf)", not (app._nb is not None and app._nb.ganz) and not ki.rufe)
app.cas_abbrechen()
S.pump(app, lambda: False, 0.2)
mod.KI_GEN = alt_gen

# ───── 13. Ordi = Übung (kaiscribe-ordi-gleichstand-n1, Georg 01.01.2027 „immer alles für die Übung und für die Ordi“) ─────
from katalog_attrappe import KAT  # noqa: E402  (erfundene Merkmale)

KATALOG, KNOPF, FUNK = (os.path.join(DATEN, n) for n in ("birads_merkmale.json", "birads_auswahl_an.json", "ordi_funktionen.json"))
with open(KATALOG, "w", encoding="utf-8") as f:
    json.dump(KAT, f, ensure_ascii=False)
mod.CFG.birads_datei, mod.CFG.birads_an_datei, mod.CFG.ordi_funktionen_datei = KATALOG, KNOPF, FUNK
MAMMASONO = [dict(L("mammasono", "Mammasonographie bds.", "mammasonographie_beidseits", "beidseits"), modalitaet="Ultraschall")]


def fertige_ki():
    ki = Ki()
    ki.los.set()
    mod.KI_GEN = ki
    return ki


def fall13(nr, aid, liste=KNIE):
    global app
    fertige_ki()
    app = neue_app()
    oeffnen(app, nr, aid, liste)


def ruhig():
    S.pump(app, lambda: app._nb is None or not app._nb.ki_laeuft(), 6)
    S.pump(app, lambda: False, 0.3)


def sage(text):
    DIKTAT[0] = text
    app.toggle_recording()
    aufnehmen(app)
    app.toggle_recording()
    bis_ruhe(app)
    ruhig()


def zeilen(typ=None):
    return [z for z in getattr(app, "_nb_unten_zeilen", None) or [] if typ in (None, z["typ"])]


def knopf(text):
    return next((k for z in app._nb_unten_zeilen for k in z["teile"] if isinstance(k, dict) and k["text"].startswith(text)), None)


def klick_auf(text):
    k = knopf(text)
    assert k, (text, app._nb_unten_kurz())
    app._nb_unten_klick(k)
    ruhig()


fall13("20270101001", "o1")
check("13: Leiste unten leer, solange nichts zu zeigen ist", app._nb.ganz and not zeilen(), zeilen())
sage("Mäßige Gonarthrose.")
sage("Streiche Meniskusriss.")
z = zeilen("nicht")
check("13: „Nicht im Befund“ mit Grund steht unter dem Befund, nicht in der Warnleiste", len(z) == 1 and "Streiche Meniskusriss." in z[0]["teile"][0]
      and "nicht gefunden" in z[0]["teile"][0], app._nb_unten_kurz())
app._nb_getippt("Es betrifft links.")
ruhig()
check("13: getippter Satz = wie diktiert (auch links mitgeschrieben)", any("Es betrifft links" in str(x["teile"][0]) for x in zeilen("nicht"))
      and "Es betrifft links." in app.transcript_text.text, app._nb_unten_kurz())
klick_auf("doch übernehmen")
check("13: „doch übernehmen“ holt den Satz in den Befund", "betrifft links" in app.result_text.text, app.result_text.text)
app._nb_getippt("Rückgängig.")
ruhig()
check("13: Sprachbefehl getippt („Rückgängig“) nimmt es wieder heraus", "betrifft links" not in app.result_text.text, app.result_text.text)

# Nachdiktat am Cursor: Klick, dann Diktat → genau dort; ohne frischen Klick wie bisher
feld = app.result_text.text
stelle = feld.index("Keine intra")
app.result_text._textbox.sel = None
app.result_text._textbox.tag_ranges = lambda *_a: ()
app._offset = lambda *_a: stelle
app._nb_klick_merken()
app.toggle_recording()
aufnehmen(app)
app._nb_kopf_aktualisieren()
check("13: Klick im Befund → Aufnahme am Cursor", app._nb.cursor is not None and app._nb_klick is None, (app._nb.cursor, app._nb_klick))
DIKTAT[0] = "Kleiner Sporn am oberen Patellapol."
app.toggle_recording()
bis_ruhe(app)
ruhig()
feld2 = app.result_text.text
check("13: Nachdiktat steht genau an der Cursorstelle", "Kleiner Sporn am oberen Patellapol. Keine intra" in feld2, feld2)
app._nb_klick = (5, time.monotonic() - 61, feld2)
check("13: Klick älter als 60 s zählt nicht", not app._nb_cursor_festhalten() and app._nb.cursor is None)
app._nb_klick = (stelle, time.monotonic(), feld)
check("13: Feld nach dem Klick neu geordnet → dieselbe Stelle wird gesucht", app._nb_cursor_festhalten()
      and feld2[app._nb.cursor["pos"]:].startswith(("Keine intra", "Kleiner Sporn")), app._nb.cursor)
check("13: „Weiter“ ohne neuen Klick behält den Cursor", app._nb_cursor_festhalten(weiter=True) and app._nb.cursor is not None)
app._nb_leiste("unauffaellig")
check("13: Leistenbefehl gilt dem ganzen Befund (Cursor weg)", app._nb.cursor is None)
ruhig()
app.cas_abbrechen()
S.pump(app, lambda: False, 0.2)

# Vorschlagszeile der Klassifikationen
K = next(f for f in SF.faelle_lesen() if f["id"] == "KE-GENANT-8")
fall13("20270101002", "o2", K["leistungen"])
sage(K["ereignisse"][0]["text"])
k = next((k for z in zeilen("klass") for k in z["teile"] if isinstance(k, dict)), {})
check("13: Vorschlagszeile wie in der Übung", k and not k["an"] and "Genant" in k["text"] and "Genant" not in erg(app.result_text.text), app._nb_unten_kurz())
klick_auf("Vorschlag")
check("13: Klick übernimmt den Grad ins Ergebnis", "Genant" in erg(app.result_text.text) and knopf("✓ Übernommen"), (app.result_text.text, app._nb_unten_kurz()))
klick_auf("✓ Übernommen")
check("13: zweiter Klick nimmt ihn zurück", "Genant" not in erg(app.result_text.text), app.result_text.text)
app.cas_abbrechen()
S.pump(app, lambda: False, 0.2)

# BI-RADS-Auswahl (erfundener Katalog), Knopf, Abgabe-Hinweis
fall13("20270101003", "o3", MAMMASONO)
sage("Herd links, 2 Uhr, 8 mm, blau.")
check("13: Auswahlzeile bei der diktierten Auffälligkeit", app._nb.birads and zeilen("br_titel") and knopf("wolkig"), app._nb_unten_kurz())
klick_auf("wolkig")
check("13: Merkmal antippen → steht im Befund", "wolkig" in bef(app.result_text.text).lower() and knopf("wolkig")["an"], app.result_text.text)
check("13: nie ein BI-RADS-Wert vorgeschlagen", "BI-RADS" not in erg(app.result_text.text).replace("BI-RADS:", ""), erg(app.result_text.text))
vorher = app.result_text.text
app._nb_birads_umschalten()
S.pump(app, lambda: os.path.exists(KNOPF), 3)
check("13: BI-RADS aus → Auswahl weg, Befund bleibt, zentral gemerkt", not zeilen("br") and app.result_text.text == vorher
      and mod._nbs.birads_an_lesen(KNOPF, "rg") is False, app._nb_unten_kurz())
app._nb_birads_umschalten()
S.pump(app, lambda: mod._nbs.birads_an_lesen(KNOPF, "rg"), 3)
app.befund_fertig()
S.pump(app, lambda: antwort("o3").get("status") == "fertig", 5)
a = antwort("o3")
check("13: EOL → Merkmal-Hinweise als Notiz fürs Sekretariat, Ziel wie in der Übung", a.get("status") == "fertig"
      and a.get("ziel") == "vidierliste", a)

# Widerspruch beim Absenden: als Notiz, nie still
fall13("20270101004", "o4")
sage("Mäßige Gonarthrose.")
app._nb.abgabe_pruefen = lambda feld, an=True: ["Widerspruch: Test"]
app.befund_fertig()
S.pump(app, lambda: antwort("o4").get("status") == "fertig", 5)
check("13: EOL: Prüfung beim Abgeben geht als Notiz mit", any("Widerspruch: Test" in n for n in antwort("o4").get("notizen") or []), antwort("o4"))

# Rückweg je Funktion ohne neue EXE; fehlende Merkmaldatei
with open(FUNK, "w", encoding="utf-8") as f:
    json.dump({"rg": {"cursor_nachsatz": "aus", "klassifikation_erkennen": "aus", "birads_auswahl": "aus"}}, f)
fall13("20270101005", "o5", K["leistungen"])
sage(K["ereignisse"][0]["text"])
app._nb_klick = (30, time.monotonic(), app.result_text.text)
check("13: Rückweg-Datei: Cursor und Vorschlagszeile aus, Fall rechnet sonst weiter", not app._nb_cursor_festhalten() and not zeilen("klass")
      and app._nb.ganz and "Fraktur" in app.result_text.text, app._nb_unten_kurz())
app.cas_abbrechen()
S.pump(app, lambda: False, 0.2)
os.remove(FUNK)
os.remove(KATALOG)
fall13("20270101006", "o6", MAMMASONO)
sage("Herd links, 2 Uhr, 8 mm, blau.")
check("13: Merkmaldatei fehlt → keine Auswahl, kein Fehler", app._nb is not None and not app._nb.birads and not zeilen("br") and "Herd" in app.result_text.text)
app.cas_abbrechen()
S.pump(app, lambda: False, 0.2)
fertige_ki()
app = neue_app()
oeffnen(app, "20270101007", "o7", KNIE, benutzer="kp")
app._nb_unten_zeigen()
check("13: kp: keine Leiste unten, kein Cursor-Ziel", not app._nb_unten_zeilen and not app._nb_cursor_festhalten())
app.cas_abbrechen()
S.pump(app, lambda: False, 0.2)
# Leistung ohne Vorlage / DEXA: wie in der Übung leeres Feld in Nur Befund, das Diktat steht danach als Text da; kp und Rückweg = alte Ansicht
OHNE_V = [dict(L("24", "24/30", ""), ohne_vorlage=True)]
DEXA = [L("dexa", "Densitometrie(Knochendichtemessung)", "knochendichtemessung_dexa")]
for i, (liste, satz) in enumerate(((OHNE_V, "Os naviculare rechts unauffällig."), (DEXA, "Osteopenie der LWS."))):
    fall13(f"2027010101{i}", f"ov{i}", liste)
    leer = app._nb is not None and app._nb_aktiv() and not app.result_text.text.strip()
    sage(satz)
    check(f"13: ohne Vorlage {liste[0]['text']}: Nur Befund, leeres Feld, Diktat im Befund", leer and satz in app.result_text.text, app.result_text.text)
    app.cas_abbrechen()
    S.pump(app, lambda: False, 0.2)
    fertige_ki()
    app = neue_app()
    oeffnen(app, f"2027010102{i}", f"ok{i}", liste, benutzer="kp")
    check(f"13: ohne Vorlage {liste[0]['text']}: kp alte Ansicht", app._nb is None)
    app.cas_abbrechen()
    S.pump(app, lambda: False, 0.2)
with open(FUNK, "w", encoding="utf-8") as f:
    json.dump({"rg": {"ohne_vorlage": "aus"}}, f)
fall13("20270101030", "ov9", OHNE_V)
check("13: Rückweg ohne_vorlage aus → alte Ansicht", app._nb is None)
app.cas_abbrechen()
S.pump(app, lambda: False, 0.2)
os.remove(FUNK)
mod.KI_GEN = alt_gen

# ───── 14. Abbrechen mit offener Aufnahme (kaiscribe-abbrechen-pause-n1): nächster Fall mit Gerüst, nichts vom alten Fall ─────
FRAGEN, ANTWORT = [], [False]
mod.messagebox.askyesno = lambda *a, **k: (FRAGEN.append(a[0]), ANTWORT[0])[1]
DIKTAT[0] = "Mäßige medial betonte Femoropatellararthrose rechts. Rest unauffällig."
GERUEST = t1                              # Gerüst des Knie-Falls aus Teil 1


def naechster(nr, aid, name):
    """Nächster Fall: Gerüst wie bei einem frischen Start, keine alte Aufnahme, kein alter Text, Aufnahme startbar."""
    oeffnen(app, nr, aid, KNIE)
    check(f"14 {name}: nächster Fall mit Gerüst, Nur Befund, ohne alten Text", app._nb_aktiv() and app.result_text.text == GERUEST
          and not app.transcript_text.text.strip() and app._job.zustand == "READY", (app._job.zustand, app.result_text.text))
    check(f"14 {name}: alte Aufnahme gehört nicht zum nächsten Fall", app._cas_aufnahmen == [] and app._aufnahme is None,
          app._cas_aufnahmen)


def abbruchfall(i):
    global app
    FRAGEN.clear()
    ANTWORT[0] = False
    fertige_ki()
    app = neue_app()
    oeffnen(app, f"2027010120{i}", f"a{i}", KNIE)
    app.toggle_recording()
    aufnehmen(app)


# a) Pause, alles eingearbeitet → keine Frage
abbruchfall(1)
pause(app)
alt_a = app._aufnahme
app.cas_abbrechen()
S.pump(app, lambda: bool(_laeufe("20270101201")), 3)
check("14 Pause: keine Rückfrage, Brücke „abgebrochen“, Aufnahme zu", not FRAGEN and antwort("a1").get("status") == "abgebrochen"
      and app._job.zustand == "READY" and not app.is_recording and alt_a is not None, (FRAGEN, antwort("a1"), app._job.zustand))
check("14 Pause: Befund bleibt zum Nachlesen stehen, Diktat in der Lauf-Datei", SATZ in app.result_text.text
      and len(_laeufe("20270101201")) == 1, _laeufe("20270101201"))
naechster("20270101211", "a1b", "Pause")
app.toggle_recording()
aufnehmen(app)
app.toggle_recording()
bis_ruhe(app)
check("14 Pause: im nächsten Fall wird normal diktiert", SATZ in erg(app.result_text.text) and app._job.zustand == "READY", app.result_text.text)
app.befund_fertig()
S.pump(app, lambda: antwort("a1b").get("status") == "fertig", 4)
check("14 Pause: … und mit EOL gesendet", antwort("a1b").get("status") == "fertig", antwort("a1b"))

# b) Aufnahme läuft → Frage; Ja = erst einarbeiten, der Fall bleibt offen; danach ohne Frage
abbruchfall(2)
ANTWORT[0] = True
app.cas_abbrechen()
check("14 Aufnahme: Rückfrage, Ja → Fall bleibt offen", len(FRAGEN) == 1 and app._cas is not None, FRAGEN)
bis_ruhe(app)
check("14 Aufnahme: Ja → Diktat steht im Befund", SATZ in erg(app.result_text.text) and app._job.zustand == "READY", app.result_text.text)
app.cas_abbrechen()
check("14 Ruhe: keine zweite Frage", len(FRAGEN) == 1 and app._cas is None, FRAGEN)
naechster("20270101212", "a2b", "Ruhe")

# c) Aufnahme läuft, Nein = verwerfen
abbruchfall(3)
app.cas_abbrechen()
check("14 Aufnahme: Nein → abgebrochen, Aufnahme zu", len(FRAGEN) == 1 and app._cas is None and app._job.zustand == "READY", FRAGEN)
naechster("20270101213", "a3b", "Aufnahme")

# d) Abschnitt wird noch erkannt: das späte Ergebnis darf nicht in den nächsten Fall
abbruchfall(4)
los = threading.Event()
chirp = mod._chirp3_worker
mod._chirp3_worker = lambda *a: (los.wait(10), DIKTAT[0])[1]
app.sm_record()
S.pump(app, lambda: False, 0.2)
app.cas_abbrechen()
check("14 Erkennung läuft: Rückfrage", len(FRAGEN) == 1 and app._cas is None, FRAGEN)
naechster("20270101214", "a4b", "Erkennung läuft")
los.set()
S.pump(app, lambda: False, 0.8)
check("14 Erkennung läuft: spätes Ergebnis verworfen", app.result_text.text == GERUEST and not app._nb_diktat
      and not getattr(app, "_erg_offen", 0), app.result_text.text)
mod._chirp3_worker = chirp

# e) Stopp gedrückt, Verarbeitung läuft
abbruchfall(5)
los.clear()
mod._chirp3_worker = lambda *a: (los.wait(10), DIKTAT[0])[1]
app.toggle_recording()
check("14 Verarbeitung: Ausgangslage", app._job.zustand == "PROCESSING", app._job.zustand)
app.cas_abbrechen()
naechster("20270101215", "a5b", "Verarbeitung")
los.set()
S.pump(app, lambda: False, 0.8)
check("14 Verarbeitung: spätes Ergebnis verworfen", app.result_text.text == GERUEST and app._job.zustand == "READY", app.result_text.text)
mod._chirp3_worker = chirp

# f) nach dem Abbrechen neu Geschriebenes gehört dem Benutzer: bleibt wie bisher stehen
abbruchfall(6)
pause(app)
app.cas_abbrechen()
app.result_text.text += " Von Hand."
oeffnen(app, "20270101216", "a6b", KNIE)
check("14 danach geändert: Text bleibt stehen (wie bisher), alte Aufnahme nicht dabei", "Von Hand." in app.result_text.text
      and app._cas_aufnahmen == [], (app._cas_aufnahmen, app._job.zustand, app.result_text.text))

# f2) Diktat vor den Leistungen (ohne Auftrag begonnen): kommt der Auftrag dazu, bleibt das Diktat stehen (war in 3.35.141 weg)
fertige_ki()
app = neue_app()
app.result_text.text = "Schon diktierter Satz."
oeffnen(app, "20270101217", "a8", KNIE)
check("14 schon Text da: neuer Auftrag leert ihn nie still", "Schon diktierter Satz." in app.result_text.text, app.result_text.text)

# g) kp: unverändert – Abbrechen fasst Aufnahme und Felder nicht an
app = neue_app()
oeffnen(app, "20270101207", "a7", KNIE, benutzer="kp")
app.toggle_recording()
aufnehmen(app)
app.sm_record()
S.pump(app, lambda: False, 0.2)
app.cas_abbrechen()
check("14 kp: unverändert (Aufnahme bleibt pausiert, kein Merker)", app._job.zustand == "PAUSED" and app._aufnahme is not None
      and getattr(app, "_abgebrochen_text", None) is None, app._job.zustand)
app.reset_dictation()
S.pump(app, lambda: False, 0.2)

# ───── 15. Startansicht ohne Fall (kaiscribe-startansicht-n1, Georg 01.01.2027): Nur-Befund-Ansicht „Bitte Fall wählen“ ─────
MERKER = {}
mod.einstellung_lesen = lambda name, standard=None: MERKER.get(name, standard)
mod.einstellung_schreiben = lambda name, wert: MERKER.__setitem__(name, wert)
with open(SCHALTER, "w", encoding="utf-8") as f:
    json.dump({}, f)
OHNE = mod._nbs.OHNE_FALL


def start15(letzter, **merker):
    MERKER.clear()
    MERKER.update({"kp_letzter_benutzer": letzter}, **merker)
    a = neue_app()
    a._nb_start()
    S.pump(a, lambda: getattr(a, "_nb_ansicht", False), 1.0)
    return a


fertige_ki()
app = start15("rg")
check("15: Start, zuletzt rg → Nur-Befund-Ansicht ohne Sitzung, Felder leer", app._nb_ansicht and app._nb is None
      and app._nb_ohne_fall() and app._beide_felder() == ("", ""))
n_stt = len(STT)
MODELL.clear()
for name, fn in (("F10/Knopf", app.toggle_recording), ("SpeechMike Record", app.sm_record), ("INS", app.sm_ins), ("EOL", app.befund_fertig),
                 ("Leiste", lambda: app._nb_leiste("unauffaellig")), ("Audio laden", lambda: app.audio_laden("x.wav"))):
    app._letzter_hinweis = ""
    fn()
    S.pump(app, lambda: False, 0.1)
    check(f"15: ohne Fall {name} → nur der Hinweis, nichts läuft", OHNE in app._letzter_hinweis and app._job.zustand == "READY"
          and app._aufnahme is None and not app.is_recording, (app._letzter_hinweis, app._job.zustand))
check("15: nichts erkannt, kein Modell", len(STT) == n_stt and not MODELL, MODELL)
oeffnen(app, "20270101301", "s1", KNIE)
check("15: Fall kommt → gleiche Ansicht mit Gerüst", app._nb_aktiv() and app.result_text.text == GERUEST, app.result_text.text)
app.toggle_recording()
aufnehmen(app)
app.toggle_recording()
bis_ruhe(app)
app.befund_fertig()
S.pump(app, lambda: antwort("s1").get("status") == "fertig", 4)
S.pump(app, lambda: False, 0.2)
check("15: Diktat → EOL wie vorher, danach wieder leere Startansicht", antwort("s1").get("status") == "fertig" and app._nb_ohne_fall()
      and app._beide_felder() == ("", ""), antwort("s1"))

# Diktieren ohne Patient bleibt möglich: ⋯ → alte Ansicht, bis zum nächsten Fall
app._nb_ohne_patient()
check("15: ⋯ „Diktieren ohne Patient“ → alte Ansicht, nicht gemerkt", not app._nb_ansicht and not app._nb_schalter())
app.toggle_recording()
aufnehmen(app)
check("15: … Aufnahme läuft wie bisher", app._job.zustand == "RECORDING", app._job.zustand)
app.reset_dictation()
S.pump(app, lambda: False, 0.2)
app._nb_startansicht()
check("15: … bleibt bis zum nächsten Fall (kein Zurückspringen)", not app._nb_ansicht)
app._nb_wieder_an()
check("15: ☰ → zurück zur Startansicht", app._nb_ohne_fall() and not app._nb_schalter())
app._nb_ohne_patient()
app.toggle_recording()
aufnehmen(app)
oeffnen(app, "20270101302", "s2", KNIE)
check("15: Diktat schon begonnen, dann kommt der Fall → Diktat bleibt (wie bisher)", app._job.zustand == "RECORDING"
      and app._cas_aufnahmen == [app._aufnahme], app._job.zustand)
app.cas_abbrechen()
S.pump(app, lambda: False, 0.3)

# nach einem Fall in der alten Ansicht (DEXA, kein Gerüst): mit EOL/Abbrechen zurück zur Startansicht, nie über stehendem Text
app = start15("rg")
app._cas = cas_auftrag = types.SimpleNamespace(nr="20270101303", benutzer="rg")
app._nb_layout(False)
app._cas = None
app.result_text.text = "Noch stehender Text."
app._nb_ende()
S.pump(app, lambda: False, 0.2)
check("15: alte Ansicht mit Text → bleibt", not app._nb_ansicht)
app.result_text.text = ""
app._nb_ende()
S.pump(app, lambda: False, 0.2)
check("15: alte Ansicht, Felder leer → Startansicht", app._nb_ohne_fall())

# kp, unbekannt, Notausgang, Abnahme-Ablauf: wie bisher
check("15: zuletzt kp bzw. niemand → keine Startansicht", not getattr(start15("kp"), "_nb_ansicht", False)
      and not getattr(start15(""), "_nb_ansicht", False))
app = start15("kp")
app.toggle_recording()
aufnehmen(app)
check("15: kp diktiert ohne Patient wie bisher", app._job.zustand == "RECORDING", app._job.zustand)
app.reset_dictation()
S.pump(app, lambda: False, 0.2)
app = start15("rg")
app._nb_alte_ansicht("Test")
check("15: „Alte Ansicht“ ohne Fall → für rg gemerkt, keine Startansicht", app._nb_schalter().get("rg") == "aus"
      and not app._nb_ansicht and not app._nb_startansicht() and not getattr(start15("rg"), "_nb_ansicht", False))
app._nb_wieder_an()
check("15: ☰ → wieder an, Startansicht gleich da", app._nb_ohne_fall() and app._nb_schalter().get("rg") == "an")

# ── 16 kaiscribe-nachdiktat-cursor-n1: Befund aus der Vidierliste, Klick in den Text, Diktat genau dort (NACHDIKTAT = rg) ──
import nachdiktat as nd16  # noqa: E402
nd16.AN_ORDI = ["rg"]
fertige_ki()
app = neue_app()
BEST16 = "Kniegelenk rechts in 2 Ebenen\n\nKein Gelenkserguss. Regelrechte Stellung.\n\nErgebnis:\n1. Mäßige Gonarthrose.\n2. Kleine Bakerzyste."
datei(cas.AUFTRAG, {"protokoll": 1, "auftrag_id": "v1", "nr": "20270101401", "benutzer": "rg", "bruecke_pid": 4242, "zeit": time.time(), "zeit_text": "", "testbefund": False})
app._cas_einmal()
S.pump(app, lambda: False, 0.3)
datei("cas_leistungen_v1.json", {"protokoll": 1, "auftrag_id": "v1", "nr": "20270101401", "leistungen": KNIE, "zeit": time.time(),
                                 "bestand": {"text": BEST16, "pruefsumme": "0" * 16, "quelle": "cas", "datum": "2026-12-31", "stand": {"geschrieben": True}}})
app._cas_einmal()
S.pump(app, lambda: False, 0.4)
v16 = app.result_text.text
check("16: geschriebener Befund steht im Feld", app._nd_wortgleich() and "1. Mäßige Gonarthrose." in v16, v16)
tb16, marken16 = app.result_text._textbox, []
tb16.sel, tb16.tag_ranges, tb16.see = None, lambda *_a: (), lambda *_a: None
tb16.mark_set = lambda n, i: marken16.append((n, i))
app._offset = lambda *_a: v16.index("Gonarthrose") + 11
app._nb_klick_merken()
app._nb_klick = (app._nb_klick[0], time.monotonic() - 600, app._nb_klick[2])       # der Cursor steht schon lange dort
sage("Medial.")
n16 = app.result_text.text
check("16: „Medial.“ steht genau hinter Gonarthrose, sonst nichts geändert", n16 == v16.replace("1. Mäßige Gonarthrose.", "1. Mäßige Gonarthrose medial."), n16)
z16 = next(k for k, z in enumerate(n16.split("\n"), 1) if "medial" in z)
check("16: Cursor sichtbar hinter dem Eingefügten", ("insert", f"{z16}.{len('1. Mäßige Gonarthrose medial')}") in marken16, marken16)
check("16: Zeile unten „Eingefügt: …“", any("Eingefügt: „medial“" in str(x["teile"]) for x in zeilen()), app._nb_unten_kurz())
sage("Mit Synovitis.")
check("16: nächstes Diktat ohne neuen Klick geht dort weiter", app.result_text.text == n16.replace("medial.", "medial mit Synovitis."), app.result_text.text)
sage("Rückgängig.")
check("16: Rückgängig holt den Stand davor", app.result_text.text == n16, app.result_text.text)
app._nb.cursor, app._nb_klick = None, None
sage("Lateral.")
check("16: ohne Cursor: nichts geändert, Hinweis unten", app.result_text.text == n16 and len(zeilen("nicht")) == 1, (app.result_text.text, app._nb_unten_kurz()))
app.cas_abbrechen()
S.pump(app, lambda: False, 0.3)
nd16.AN_ORDI = []

# ───────────────────────────── 17. „Notiz an Hermes“ (kaiscribe-notiz-hermes-n1) ─────────────────────────────
nh = mod._nh
NOTIZEN, mod.USER_KEY_DIR = os.path.join(DATEN, "notizen_hermes"), tempfile.mkdtemp(prefix="rks_nb_puffer_")
mod.CFG.notizen_hermes = NOTIZEN
PUFFER = os.path.join(mod.USER_KEY_DIR, "notizen_hermes")
da_echt, DA = cas._laufwerk_da, [False]
cas._laufwerk_da = lambda p: DA[0]


class KiSpaeter:
    """KI antwortet während dieses Teils nicht: es zählt der sofort stehende Befund."""
    anbieter, sender, namen, zuletzt = "anthropic", object(), [], "attrappe"

    def __call__(self, *_a, **_k):
        time.sleep(60)
        raise OSError("spät")

    def name(self):
        return "attrappe"


ki_vorher, mod.KI_GEN = mod.KI_GEN, KiSpaeter()


def abgelegt(ordner=NOTIZEN):
    return [e for t in (os.listdir(ordner) if os.path.isdir(ordner) else []) for e in nh.lesen(ordner, t)]


def sagen(app, text):
    DIKTAT[0] = text
    if app._job.zustand == "PAUSED":
        app.sm_record()
    else:
        app.toggle_recording()
    aufnehmen(app, len(app._aufnahme.puffer) + 10 if app._aufnahme is not None else 10)
    pause(app)
    return app.result_text.text


app = neue_app()
app._hermes_uhr = 1                       # 60-s-Takt hier nicht – pump() kennt keine Wartezeit
oeffnen(app, "20270107001", "h1", KNIE)
vor = sagen(app, "Mäßige Gonarthrose.")
ev0 = len(app._nb.ereignisse)
nach = sagen(app, "Notiz an Hermes: Bitte den Satz zum Meniskus kürzer.")
check("17: reine Notiz: Befund Zeichen für Zeichen gleich, kein Ereignis", nach == vor and len(app._nb.ereignisse) == ev0, nach)
check("17: … steht neben dem Befund, nicht im Diktat", [n["text"] for n in app._nb.hermes] == ["Bitte den Satz zum Meniskus kürzer."]
      and "Hermes" not in app.transcript_text.text and "Hermes" not in app._nb_diktat, app.transcript_text.text)
check("17: X: nicht erreichbar → liegt lokal, auch ohne EOL", not abgelegt() and len(abgelegt(PUFFER)) == 1, abgelegt(PUFFER))
DA[0] = True
t = sagen(app, "Kein Gelenkerguss. Notiz an Hermes: Das fehlt in der Liste. Notiz Ende. Patella alta.")
check("17: Befund vor und nach der Notiz eingearbeitet, Notiz nicht", "Kein Gelenkerguss" in t and "Patella alta" in t and "Liste" not in t, t)
S.pump(app, lambda: len(abgelegt()) == 2 and not nh.offen(PUFFER), 5)
l = abgelegt()
check("17: X: wieder da → beide abgelegt, lokal leer", len(l) == 2 and not nh.offen(PUFFER), l)
n = next((x for x in l if "Liste" in x["notiz"]), {})
check("17: Ablage mit Fall, Kürzel, Untersuchung und KaiScribe-Text dazu", n.get("fall") == "20270107001" and n.get("kuerzel") == "rg"
      and n.get("ort") == "ordi" and n.get("untersuchung") == ["Kniegelenk re. 2 Ebenen"] and n.get("befund") == t, n)
t = sagen(app, "Notiz an Hermelin: Kleine Bakerzyste.")
check("17: nicht sicher erkannt → Satz im Befund, Hinweis daneben", "akerzyste" in t and app._nb.hermes_hinweise and len(app._nb.hermes) == 2, t)
x = app._nb.hermes[0]
x["text"] = "Freier Gelenkkörper."
app._hermes_doch(app._nb, {"art": "hermes_doch", "id": x["id"], "text": x["text"]})
S.pump(app, lambda: any(e["zurueckgeholt"] for e in abgelegt()), 5)
check("17: „doch in den Befund“ → eingearbeitet, Ablage vermerkt, Zeile weg", "elenkkörper" in app.result_text.text and len(app._nb.hermes) == 1
      and [e["id"] for e in abgelegt() if e["zurueckgeholt"]] == [x["id"]], app.result_text.text)
app.cas_abbrechen()
S.pump(app, lambda: False, 0.3)
check("17: Abbrechen: Notizen bleiben abgelegt", len(abgelegt()) == 2)
oeffnen(app, "20270107002", "h2", KNIE)
check("17: nächster Fall: keine alte Notiz", app._nb is not None and not app._nb.hermes and not app._nb.hermes_hinweise)
app.cas_abbrechen()
S.pump(app, lambda: False, 0.3)
cas._laufwerk_da, mod.KI_GEN = da_echt, ki_vorher

src = (HIER.parents[1] / "source_code" / "RaKScribe.py").read_text(encoding="utf-8")
check("Selbsttest-Phasen für den Windows-UI-Test (Nur Befund) vorhanden",
      all(f'"{p}"' in src for p in ("nb_leiste", "nb_alte_ansicht", "nb_druck", "nb_druck_zu", "nb_tippen", "nb_knopf", "nb_birads", "nb_spickzettel",
                                          "nb_ohne_patient")))

print(f"\n{'ALLES GRÜN' if not fails else f'FEHLER: {fails}'}")
sys.exit(1 if fails else 0)
