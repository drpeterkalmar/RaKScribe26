"""Gate kaiscribe-kompakt-n1 – EXE-Ablauf der Kompaktansicht mit Attrappen (exe_stubs, kein Tk-Fenster, kein Google).

Echter CAS-Weg über die Datei-Schnittstelle der Brücke (Auftrag, Leistungen, IB-Lab-Bausteine) + Senf-Ablage:
1. kp → Kompaktansicht, rg → Vollansicht (config.ini KOMPAKT); Menü-Wahl gemerkt je Kürzel.
2. Beim Öffnen vorbefüllt: Normalgerüst → IB Lab → Senf eingearbeitet, still neu aufgebaut solange unberührt,
   KEIN Modellaufruf (Spione auf Befund-KI und Korrektur).
3. Lämpchen gelb → grün; Senf-Fehler → rot.
4. „Übernehmen“ mit „⚠ Prüfen“-Zeile: erst Warnung (nichts an CAS), zweites Übernehmen schickt; KaiScribe löscht nie
   selbst eine Prüfzeile.
5. Peter hat editiert → neuer Senf nur als „⚠ Prüfen: Senf …“-Zeilen, sein Text bleibt, nie doppelt.
6. Keine messagebox im Kompaktmodus (Dialog-Weiche → Ja/Nein-Leiste im Fenster), kein Senf-Feld/Band.
7. kaiscribe-kp-evolution-kompakt-n1: Diktat ohne Cursor → gemeinsame Kette (wie Nur Befund, ohne INS, ohne KI-Umbau),
   Peters Text bleibt; Rückweg Schalter kompakt_kette leer → Ergänzung, danach „Neu strukturieren“ (wie bis 3.35.60).
Synthetische Texte, keine Patientendaten.  Aufruf: python3 tests/offline/test_kompakt_ui.py"""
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
cas, senf, kp = mod._cas, mod._senf, mod._kp
MODELL = []
mod._chirp3_worker = lambda pcm, sr, loc, token: "Zusätzlich Weichteilschwellung am Vorfuß."
mod._llm_aufruf = lambda p: (MODELL.append("befund"), "## Fuß\n\n## Befund\nX.\n\n## Ergebnis\nX.")[1]
mod._korr.korrigieren = lambda t, key, block="", log=None: (MODELL.append("korrektur"), t)[1]
fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else f"\n{detail}\n")
    fails += (not ok)


ORDNER = tempfile.mkdtemp(prefix="rks_kp_cas_")
SENF = os.path.join(tempfile.mkdtemp(prefix="rks_kp_senf_"), "senf")
os.makedirs(SENF)
mod.CFG.senf_ordner = SENF
mod.CFG.senf_anzeige = ["kp"]
mod.CFG.kompakt = ["kp"]
SCHEIN = os.path.join(tempfile.mkdtemp(prefix="rks_kp_schein_"), "schein")
os.makedirs(SCHEIN)
mod.CFG.schein_ordner = SCHEIN
mod.CFG.lauf_ordner = os.path.join(tempfile.mkdtemp(prefix="rks_kp_laeufe_"), "laeufe")
mod.CFG.sm_senf = []


class W(S.FakeWidget):
    def __init__(self):
        super().__init__()
        self.sichtbar = False

    def pack(self, *a, **k):
        self.sichtbar = True

    def pack_forget(self):
        self.sichtbar = False

    def place_forget(self):
        self.sichtbar = False

    def winfo_ismapped(self):
        return self.sichtbar


def L(kurz, text, vorlage, seite=None, ziffer=1):
    return {"kurz": kurz, "text": text, "appc": "", "modalitaet": "Röntgen", "seite": seite, "vorlage": vorlage,
            "ohne_vorlage": False, "bekannt": True, "ziffer": ziffer}


FUSS2 = L("fuss2", "Fuß bds.", "fuß_in_2_ebenen", "beidseits")
src = (HIER / "test_senf_struktur_vorrang.py").read_text(encoding="utf-8")
ABL = json.loads(src.split("ABLAGE = json.loads(r'''")[1].split("''')")[0])
F19 = json.loads((HIER / "snapshots" / "frog_1911_beidseits.json").read_text(encoding="utf-8"))


def datei(name, d):
    p = os.path.join(ORDNER, name)
    with open(p + ".tmp", "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)
    os.replace(p + ".tmp", p)


def auftrag(nr, aid, benutzer="kp"):
    datei(cas.AUFTRAG, {"protokoll": 1, "auftrag_id": aid, "nr": nr, "benutzer": benutzer, "bruecke_pid": 4242,
                        "zeit": time.time(), "zeit_text": "", "testbefund": False})


def leistungen(aid, nr, liste):
    datei(f"cas_leistungen_{aid}.json", {"protokoll": 1, "auftrag_id": aid, "nr": nr, "leistungen": liste,
                                         "zeit": time.time()})


def ibl(aid, nr, liste):
    datei(f"cas_ibl_{aid}.json", {"protokoll": 1, "auftrag_id": aid, "nr": nr, "quelle": "ibl-abholer/1",
                                  "bausteine": liste, "zeit": time.time()})


def senf_ablage(nr, d):
    d = dict(d, nr=nr)
    with open(os.path.join(SENF, nr + ".json"), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)


def ergebnis(nr):
    p = os.path.join(ORDNER, f"cas_ergebnis_{nr}.txt")
    return open(p, encoding="utf-8").read() if os.path.exists(p) else None


FRAGEN = []


def neue_app():
    S.AUFZ.tasten.clear()
    S.AUFZ.dialoge.clear()
    app = S.baue_app(mod)
    app._spaet = []

    def after(ms, fn=None, *a):
        if ms == senf.PRUEF_MS:
            time.sleep(0.005)
        (app._spaet if ms >= senf.NACHLADEN_S * 1000 else app._queue).append((fn, a))
    app.after = after
    app._cas, app._cas_aufnahmen, app._cas_test = None, [], False
    app._cas_kanal = cas.Kanal(ORDNER, pid=777, version="3.34.0", prozess_lebt=lambda pid: True)
    app._fensterziel = mod._fz.Fensterziel(None)
    app.destroy = lambda: None
    app.cas_band, app.cas_label, app.main_container = W(), S.FakeWidget(), S.FakeWidget()
    app.senf_zeile, app.senf_box = W(), W()
    app.senf_box.delete = app.senf_box.insert = lambda *a, **k: None
    for n in ("kp_birads", "kp_frage_leiste", "kp_status", "kp_kopf_label", "kp_schein_label", "kp_tipp"):
        setattr(app, n, W())
    app._kp_bereit = True          # Kompaktansicht verfügbar (Oberfläche als Attrappe)
    app._kp_widgets = True         # → Dialog-Weiche leitet in die Fußleiste
    app._kp_layout = lambda an: None
    app._kp_frage = lambda text: (FRAGEN.append(text), True)[1]
    mod.messagebox = mod._DialogWeiche(S.stubs()[1], app)
    return app


def takt(app, s=2.0):
    S.pump(app, lambda: False, s)


def nachladen(app):
    app._queue.extend(app._spaet)
    app._spaet.clear()


def bis_ruhe(app, timeout=8):
    S.pump(app, lambda: app._job.zustand in ("READY", "ERROR") and app._status_raw != "PROCESSING", timeout)
    S.pump(app, lambda: False, 0.3)


# ───────────────────────────── 1. Ansicht nach Kürzel ─────────────────────────────
app = neue_app()
auftrag("20261205040", "k1", benutzer="rg")
app._cas_einmal()
takt(app, 0.5)
check("rg öffnet CAS-Diktat → Vollansicht (Kompakt nur für KOMPAKT = kp)", app._cas is not None
      and not getattr(app, "_kompakt", False))
app.cas_abbrechen()
takt(app, 0.3)

auftrag("20261205044", "k2")
app._cas_einmal()
takt(app, 0.5)
check("kp öffnet CAS-Diktat → Kompaktansicht", app._cas is not None and app._kompakt, getattr(app, "_kompakt", None))
check("Kompakt: kein CAS-Band, kein Senf-Feld (alles im einen Feld)", not app.cas_band.sichtbar
      and not app.senf_zeile.sichtbar)
check("Kopfzeile: RH-Nr.", app._kp_kopf.startswith("RH 44"), app._kp_kopf)
leistungen("k2", "20261205044", [FUSS2])
app._cas_einmal()
takt(app, 0.5)
t1 = app.result_text.text
check("Leistungen da → Feld vorbefüllt mit dem Normalgerüst der CAS-Untersuchung", t1.startswith("## Fuß beidseits in 2 Ebenen")
      and "## Befund" in t1 and "## Ergebnis" in t1, t1[:200])
check("Kopfzeile: RH-Nr. + Untersuchung", app._kp_kopf.startswith("RH 44 · ") and "Fuß" in app._kp_kopf, app._kp_kopf)
check("Lämpchen gelb: Senf und IB Lab (FROG) werden erwartet, liegen noch nicht vor",
      app._kp_lampe == kp.GELB and "Vorschlag … wartet" in app._kp_lampe_text and "IB Lab … wartet" in app._kp_lampe_text
      and "Vara – nicht zuständig" in app._kp_lampe_text, app._kp_lampe_text)

ibl("k2", "20261205044", [F19["bruecke_neu"]])
app._cas_einmal()
takt(app, 0.5)
t2 = app.result_text.text
check("IB Lab kommt (Feld unberührt) → still neu aufgebaut, FROG-Satz wortgleich an der Stelle",
      "Varusstellung der Kleinzehe beidseits mit einem Metatarsophalangealwinkel V von rechts 17° und links 13°." in t2
      and "Digitus quintus varus beidseits." in t2 and app._kp_vorschlag_n >= 2, t2)
check("… Strg+Z holt den Stand davor (Normalgerüst)", app._rueck == t1)

senf_ablage("20261205044", ABL)
nachladen(app)
takt(app, 2.5)
t3 = app.result_text.text
check("Senf kommt (Feld unberührt, Senf auffällig) → Senf-Titel, Senf-Befund als Vorschlag + FROG, Abgleich-Prüfzeile, "
      "keine „Senf auffällig“-Zeile (senf-vorschlag-wie-sm-n1, wie im SM-Fenster)",
      t3.startswith("## Röntgen beider Füße in 2 Ebenen") and "Gelenkspalt MTP I beidseits erhalten." in t3
      and "⚠ Prüfen: Vorschlag Hallux valgus" in t3 and "Varusstellung der Kleinzehe beidseits" in t3
      and kp.SENF_AUFFAELLIG not in t3 and "Das Fußskelett ist nach Form" not in t3, t3)
check("… Fußleiste „Senf übernommen – bitte prüfen“ (Warnungen „senf“), nicht im Text",
      any(h.startswith(kp.SENF_UEBERNOMMEN) for h in app._kp_warnungen.get("senf", [])) and kp.SENF_UEBERNOMMEN not in t3,
      app._kp_warnungen)
check("… Senf-Zeilen im Feld senf-gelb markiert (eigene Farbe, nur Anzeige)",
      app._kp_senf_zeilen and any("Gelenkspalt MTP I" in z for z in app._kp_senf_zeilen)
      and not any("Varusstellung" in z for z in app._kp_senf_zeilen), app._kp_senf_zeilen)
check("kein Modellaufruf beim Öffnen/Vorbefüllen (Befund-KI und Korrektur unberührt)", MODELL == [], MODELL)
check("Lämpchen grün: Senf + IB Lab eingebaut, Vara nicht zuständig", app._kp_lampe == kp.GRUEN
      and app._kp_lampe_text.startswith("Vorschlag ✓ eingebaut") and "IB Lab ✓ eingebaut" in app._kp_lampe_text,
      (app._kp_lampe, app._kp_lampe_text))
check("Senf-Feld bleibt aus (Senf steht im Befund)", not app.senf_zeile.sichtbar)
check("Zurück (Reset) = dieser Vorschlag", app._stand_erst == t3)
check("keine messagebox, kein Fenster", S.AUFZ.dialoge == [] and FRAGEN == [], (S.AUFZ.dialoge, FRAGEN))

# ───────────────────────────── 4. Übernehmen mit Prüfzeile ─────────────────────────────
app._kp_uebernehmen()
check("Übernehmen mit „⚠ Prüfen“-Zeile → angehalten, nichts an CAS, Warnung in der Fußleiste",
      ergebnis("20261205044") is None and app._cas is not None and "Prüfzeile" in app._kp_status_text()
      and S.AUFZ.dialoge == [], (ergebnis("20261205044"), app._kp_status_text()))
app._kp_uebernehmen()
erg = ergebnis("20261205044") or ""
check("zweites Übernehmen → an CAS (sichtbarer Befund, Prüfzeile nicht von KaiScribe gelöscht)",
      erg.strip() == t3.strip() and "⚠ Prüfen" in erg and app._cas is None, erg[:200])
check("nach EOL: Lämpchen grau, Kopf „bereit“, Feld leer", app._kp_lampe == kp.GRAU
      and app._kp_kopf == "KaiScribe – bereit" and app.result_text.text == "", (app._kp_lampe, app._kp_kopf))
check("Bestätigung in der Fußleiste statt grünem Band", "An CAS übergeben" in app._kp_status_text(),
      app._kp_status_text())

# ───────────────────────────── 5. Peter editiert, Senf kommt danach ─────────────────────────────
auftrag("20261205045", "k3")
leistungen("k3", "20261205045", [FUSS2])
app._cas_einmal()
takt(app, 0.5)
app._cas_einmal()
takt(app, 0.5)
vorschlag = app.result_text.text
peter = vorschlag.replace("## Ergebnis", "Von Hand: Weichteilschwellung am Vorfuß.\n\n## Ergebnis")
app.result_text.text = peter
senf_ablage("20261205045", ABL)
nachladen(app)
takt(app, 2.5)
t5 = app.result_text.text
check("Senf nach Edit: Peters Text bleibt Zeile für Zeile, nur Prüfzeilen (Abgleich + „Senf auffällig“), Senf-Sätze "
      "nicht im Text, sondern in der Fußleiste (lws-becken-n1; Peters Text hat Vorrang, kein „übernommen“)",
      all(z in t5.split("\n") for z in peter.split("\n")) and "Gelenkspalt MTP I" not in t5
      and "⚠ Prüfen: " + kp.SENF_AUFFAELLIG in t5 and "⚠ Prüfen: Vorschlag Hallux valgus" in t5
      and len(t5.split("\n")) > len(peter.split("\n"))
      and any("Gelenkspalt MTP I" in h for h in app._kp_warnungen.get("senf", [])), t5)
n5 = t5.count("⚠")
app._kp_senf_neu()
check("nie doppelt (gleicher Senf noch einmal)", app.result_text.text.count("⚠") == n5)
check("Meldung in der Fußleiste: Senf nachgekommen", "Vorschlag nachgekommen" in app._kp_status_text(), app._kp_status_text())

# ───────────── 7. Diktat ohne Cursor → gemeinsame Kette (kaiscribe-kp-evolution-kompakt-n1, Peter 18.12.2026) ─────────────
UMBAU = []
app.befund_umbauen = lambda: UMBAU.append(app.result_text.text)
check("7: kp-Kompakt-Fall hat die Sitzung der gemeinsamen Kette (Nur-Befund-Ansicht bleibt aus)",
      app._nb is not None and app._kp_kette_aktiv() and app._nb_aktiv() and not getattr(app, "_nb_ansicht", False),
      (app._nb, getattr(app, "_kp_kette", None)))
n_mod = len(MODELL)
app.toggle_recording()
S.pump(app, lambda: app._aufnahme is not None and len(app._aufnahme.puffer) >= 15)
check("7: Aufnahme = Einarbeiten je Abschnitt (Einbau nur_befund, kein Cursor-Ziel)", app._einbau == mod.NB_EINBAU
      and app._nb_lauf and app._einfuegen_ziel is None, (app._einbau, app._einfuegen_ziel))
app.toggle_recording()
bis_ruhe(app)
t7 = app.result_text.text
check("7: Diktat ohne Cursor über die Kette: Satz im Fuß-Befund, Peters Zeilen + Prüfzeilen bleiben, kein KI-Umbau, "
      "kein Modell (keine Call-0-Korrektur)",
      "Weichteilschwellung am Vorfuß" in t7.split("## Ergebnis")[0]
      # kaiscribe-normalsatz-endgueltig-n1 (Georg 20.12.2026): „Die Weichteile sind unauffällig.“ neben der
      # Weichteilschwellung geht über die Kette raus (Normalsatz-Abgleich), alles andere bleibt
      and all(z.replace(" Die Weichteile sind unauffällig.", "") in t7 for z in peter.split("\n")
              if z.strip() and not z.startswith("## Ergebnis")
              # kaiscribe-kp-diagnose-bleibt-n1 (Karte 955): der Satz geht nicht mehr als „Ansage“ verloren, also steht er
              # im Ergebnis anstelle von „Regelrechte Darstellung …“ – und nie an einer „⚠“-Zeile (fiele bei EOL weg)
              and not z.startswith("Regelrechte Darstellung"))
      and "Weichteilschwellung am Vorfuß" in t7.split("## Ergebnis")[1] and "Regelrechte" not in t7.split("## Ergebnis")[1]
      and not any("Zusätzlich" in z for z in t7.split("\n") if z.startswith("⚠"))
      and "Weichteile sind unauffällig" not in t7.split("## Ergebnis")[0]
      and t7.count("⚠") >= n5 and UMBAU == [] and len(MODELL) == n_mod, (t7[-500:], UMBAU, MODELL[n_mod:]))
check("7: Kompakt-Feld: eine Leerzeile zwischen den Abschnitten, Ergebnis nummeriert wie immer", "\n\n\n" not in t7, t7)
r = app._rueckgaengig()
check("7: Strg+Z = „Rückgängig“ wie gesprochen (Satz wieder weg)", r == "break"
      and "Zusätzlich Weichteilschwellung" not in app.result_text.text, app.result_text.text[-300:])
app.cas_abbrechen()
takt(app, 0.3)
check("7: Fall zu → Sitzung weg", app._nb is None and not app._nb_aktiv())

# ───────────── 7b. Rückweg ohne neue Version: kompakt_kette leer → Ergänzung + „Neu strukturieren“ (wie bis 3.35.60) ─────────────
_kk = mod._nbf.regeln().get("kompakt_kette")
mod._nbf.regeln()["kompakt_kette"] = {"kuerzel": []}
auftrag("20261205047", "k7")
leistungen("k7", "20261205047", [FUSS2])
app._cas_einmal()
takt(app, 0.5)
app._cas_einmal()
takt(app, 0.5)
check("7b: Schalter leer → keine Kette (alter Kompakt-Weg)", app._nb is None and not app._kp_kette_aktiv())
vor7b = app.result_text.text
app.toggle_recording()
S.pump(app, lambda: app._aufnahme is not None and len(app._aufnahme.puffer) >= 15)
app.toggle_recording()
bis_ruhe(app)
S.pump(app, lambda: bool(UMBAU), 3)
check("7b: Diktat ohne Cursor: Ergänzung im passenden Abschnitt (Text bleibt), danach „Neu strukturieren“",
      "Zusätzlich Weichteilschwellung am Vorfuß." in app.result_text.text
      and all(z in app.result_text.text for z in vor7b.split("\n") if z.strip()) and len(UMBAU) == 1,
      (app.result_text.text[-400:], UMBAU))
mod._nbf.regeln()["kompakt_kette"] = _kk
app.cas_abbrechen()
takt(app, 0.3)

# ───────────────────────────── 3. Senf-Fehler → rot; Frage im Fenster ─────────────────────────────
auftrag("20261205046", "k4")
leistungen("k4", "20261205046", [FUSS2])
senf_ablage("20261205046", {"v": 1, "status": "fehler", "befund": "", "zeilen": [], "eintraege": [],
                            "zeit": "2026-12-05T10:00:00"})
app._cas_einmal()
takt(app, 0.5)
app._cas_einmal()
takt(app, 2.0)
check("Senf mit Fehler → Lämpchen rot („kein Ergebnis“), Diktieren nicht blockiert", app._kp_lampe == kp.ROT
      and "Vorschlag ✗ kein Ergebnis" in app._kp_lampe_text and app.result_text.text.startswith("## Fuß"),
      (app._kp_lampe, app._kp_lampe_text))
r = mod.messagebox.askyesno("Bereits diktiert", "Fall 20261205046 wurde heute schon diktiert. Trotzdem?")
check("askyesno im Kompaktmodus → Ja/Nein-Leiste im Fenster, keine messagebox", r is True and FRAGEN
      and S.AUFZ.dialoge == [], (FRAGEN, S.AUFZ.dialoge))
mod.messagebox.showinfo("Info", "Kein Text diktiert.")
check("showinfo im Kompaktmodus → Fußleiste", "Kein Text diktiert." in app._kp_status_text() and S.AUFZ.dialoge == [])

# ───────────────────────────── 1b. Vollansicht per Menü, gemerkt je Kürzel ─────────────────────────────
app._kp_wahl(kp.VOLL)
check("⋯ → Vollansicht: wirkt sofort, Band + Senf-Feld wieder da, gemerkt für kp",
      not app._kompakt and app.cas_band.sichtbar and mod.einstellung_lesen("kp_ansicht", {}).get("kp") == "voll",
      (app._kompakt, mod.einstellung_lesen("kp_ansicht", {})))
mod.messagebox.showinfo("Info", "Vollansicht-Dialog")
check("Vollansicht: Dialoge wie bisher (echte messagebox)", S.AUFZ.dialoge and S.AUFZ.dialoge[-1][0] == "showinfo")
app.cas_abbrechen()
takt(app, 0.3)
auftrag("20261205047", "k5")
app._cas_einmal()
takt(app, 0.5)
check("nächstes kp-Diktat: gemerkte Vollansicht bleibt", app._cas is not None and not app._kompakt)
app._kp_wahl(kp.KOMPAKT)
check("☰ → Kompaktansicht: wieder kompakt, gemerkt", app._kompakt
      and mod.einstellung_lesen("kp_ansicht", {}).get("kp") == "kompakt")

# ───────────── Schönheitsfehler aus den EXE-Screenshots (kaiscribe-kompakt-handy-n1, 05.12.2026) ─────────────
app._kp_lampe_text = "Vorschlag ✓ eingebaut 11:21 · IB Lab ✓ eingebaut 11:21 · Vara – nicht zuständig"
app._kp_tipp(True)
check("Lämpchen-Detail steht unten in der Statuszeile (verdeckt den Titel nicht mehr)",
      app._kp_status_text() == app._kp_lampe_text, app._kp_status_text())
app._kp_tipp(False)
check("… weg nach dem Verlassen", app._kp_status_text() != app._kp_lampe_text)
QUELLE = (HIER.parents[1] / "source_code" / "RaKScribe.py").read_text(encoding="utf-8")
check("Menüpunkt deutsch „Feld leeren“ statt „Clear all“", 'label="Feld leeren"' in QUELLE
      and "Clear all (Befundfeld leeren)" not in QUELLE)
check("Standardhöhe kleiner (≤ 520 px statt 720)", int(mod.KP_GEOMETRIE.split("x")[1]) <= 520, mod.KP_GEOMETRIE)
check("BI-RADS/ACR-Leiste unter dem Kopf (nicht in der Fußleiste, das Menü überdeckt sie nicht) + gewählte Taste markiert",
      "self.kp_birads = ctk.CTkFrame(rc," in QUELLE and "_kp_leiste_markieren" in QUELLE)
check("IB-Lab-Satz in Kompakt ohne Sonderfarbe (normale Befundfarbe)",
      'tag_configure("ibl_auffaellig", foreground=KP_TEXT' in QUELLE)
app.cas_abbrechen()

# ───────────── kp-lampe-ibl-n1: echter Weg – Fuß li + Knie li, FROG kommt, KOALA nicht → IB Lab eingebaut ─────────────
FROG_LI = {"accno": "T-0101", "ziffer": 1, "modul": "frog", "name": "FROG", "modul_name": "IB Lab FROG",
           "version": 1, "aktualisiert": "2026-10-13T18:00:00", "seiten": ["links"],
           "befundteil": ["Calcaneusneigungswinkel links 12,4° (IB Lab FROG)."],
           "ergebnis": ["Pes planus links (Calcaneusneigungswinkel 12,4°)."], "hinweise": [], "nicht_zugeordnet": []}
app = neue_app()
auftrag("20261205045", "kk2")                      # wie im Windows-Test: vorher ein anderer Auftrag, abgebrochen
app._cas_einmal()
takt(app, 0.5)
leistungen("kk2", "20261205045", [L("fussl", "Fuß li.", "fuß_in_2_ebenen", "links")])
ibl("kk2", "20261205045", [FROG_LI])
app._cas_einmal()
takt(app, 3.0)
app.cas_abbrechen()
takt(app, 0.5)
auftrag("20261205046", "kk3")
app._cas_einmal()
takt(app, 0.5)
leistungen("kk3", "20261205046", [L("fussl", "Fuß li.", "fuß_in_2_ebenen", "links"),
                                  L("kniel", "Kniegelenk li.", "kniegelenk_in_2_ebenen", "links")])
ibl("kk3", "20261205046", [FROG_LI])
app._cas_einmal()
takt(app, 4.0)
check("RH057 echter Weg: FROG im Vorschlag, KOALA nicht gekommen → IB Lab ✓ eingebaut (KOALA nur Info)",
      "IB Lab ✓ eingebaut" in app._kp_lampe_text and "KOALA nicht gekommen" in app._kp_lampe_text
      and "Calcaneusneigungswinkel links 12,4°" in app.result_text.text,
      (app._kp_lampe_text, getattr(app, "_ibl_im_befund", None), app.result_text.text))
app.cas_abbrechen()
takt(app, 0.3)

# ───────────── kp-lampe-ibl-n1 (Peter 09.12.2026, RH057): vermutetes KOALA hält das Lämpchen nicht auf gelb ─────────────
from types import SimpleNamespace as _NS  # noqa: E402
_hat = mod._ibl.hat_inhalt
mod._ibl.hat_inhalt = lambda b: True
app._ibl_an = lambda: True
app._senf = None
app._kp_zeiten = {}
app._cas = _NS(benutzer="kp", leistungen=[
    L("kniepatr", "Knie re. 2 Ebenen + Patella axial", "kniegelenk_in_2_ebenen_mit_patella_axial", "rechts"),
    L("ganzbein", "Ganzbeinaufnahme im Stand", "ganzbeinaufnahme_im_stand"),
    L("kniel", "Kniegelenk li.", "kniegelenk_in_2_ebenen", "links")])
BS = [_NS(modul="lama", schluessel="lama1", version=1), _NS(modul="rbfracture", schluessel="rbf1", version=2)]
app._ibl_bausteine = lambda: BS
app._kp_t0 = time.time() - 290
app._ibl_im_befund = {}
z, _zt, g = app._kp_lampe_zustaende()
check("RH057: LAMA + RBfracture da, noch nicht im Befund → IB Lab gelb (liegt vor)", z["ibl"] == kp.DA, (z, g))
app._ibl_im_befund = {"lama1": 1, "rbf1": 2}
z, _zt, g = app._kp_lampe_zustaende()
check("RH057: beide im Befund, KOALA (KNIEL) nicht gekommen → IB Lab eingebaut (grün), KOALA nur als Info",
      z["ibl"] == kp.EINGEBAUT and g.get("ibl", "") in ("", "KOALA nicht gekommen"), (z, g))
app._ibl_bausteine = lambda: []
app._kp_t0 = time.time() - 30
z, _zt, g = app._kp_lampe_zustaende()
check("Gegenprobe: nichts da, LAMA erwartet → gelb (wartet)", z["ibl"] == kp.WARTET, (z, g))
app._kp_t0 = time.time() - kp.IBL_FRIST_S - 1
z, _zt, g = app._kp_lampe_zustaende()
check("… nach 10 min rot („nach 10 min noch nichts“)", z["ibl"] == kp.FEHLER and g.get("ibl") == "nach 10 min noch nichts",
      (z, g))
mod._ibl.hat_inhalt = _hat
app._cas = None


# ───────────────────────────── 8. Kanban #712: Fragestellung „laut Schein“ in der Kopfzeile ─────────────────────────────
def schein(nr, frage="Marknagel-Frage?", d=None):
    with open(os.path.join(SCHEIN, nr + ".json"), "w", encoding="utf-8") as f:
        json.dump(d or {"format": 1, "nr": nr, "frage": frage, "zeit": "2026-12-05T08:00:00"}, f, ensure_ascii=False)


LOGS = []
_log = mod.log
mod.log = lambda *a, **k: (LOGS.append(" ".join(map(str, a))), _log(*a, **k))[1]
app = neue_app()
TEXTE = []
app.kp_schein_label.configure = lambda **k: TEXTE.append(k.get("text"))
schein("20261205050")
auftrag("20261205050", "s1")
leistungen("s1", "20261205050", [FUSS2])
app._cas_einmal()
takt(app, 0.5)
app._cas_einmal()
takt(app, 0.5)
check("8: Frage steht klein in der Kopfzeile („laut Schein: …“)", app.kp_schein_label.sichtbar
      and TEXTE[-1] == "laut Schein: Marknagel-Frage?", TEXTE)
check("8: nicht in Kopf-Wert, Befundfeld, Log", "Marknagel" not in app._kp_kopf and "Marknagel" not in app.result_text.text
      and not any("Marknagel" in z for z in LOGS) and any("[SCHEIN] 20261205050" in z for z in LOGS))
app._kp_uebernehmen()
if app._cas is not None:
    app._kp_uebernehmen()
takt(app, 0.3)
check("8: nichts davon an CAS; Fall zu → Frage weg", ergebnis("20261205050") and "Marknagel" not in ergebnis("20261205050")
      and not app.kp_schein_label.sichtbar and TEXTE[-1] == "", (ergebnis("20261205050"), TEXTE[-1]))
auftrag("20261205051", "s2")
app._cas_einmal()
takt(app, 0.5)
check("8: keine Datei → Kopfzeile wie bisher", app._kompakt and not app.kp_schein_label.sichtbar)
schein("20261205051", "Nachgekommen?")
nachladen(app)
takt(app, 0.5)
check("8: Schein nachträglich gelesen → erscheint", app.kp_schein_label.sichtbar and TEXTE[-1] == "laut Schein: Nachgekommen?")
_lesen = senf.lesen
senf.lesen = lambda o, nr, **k: (time.sleep(3), ("da", {"format": 1, "frage": "zu spaet"}))[1] if o == SCHEIN else _lesen(o, nr, **k)
app.cas_abbrechen()
takt(app, 0.3)
auftrag("20261205052", "s3")
t0 = time.time()
app._cas_einmal()
check("8: zähes Laufwerk hält das Öffnen nicht auf", time.time() - t0 < 1.0 and app._cas is not None)
takt(app, 1.5)
check("8: … nach 1 s aufgegeben, keine Frage", not app.kp_schein_label.sichtbar)
senf.lesen = _lesen
app.cas_abbrechen()
takt(app, 0.3)
schein("20261205053")
auftrag("20261205053", "s4", benutzer="rg")
app._cas_einmal()
takt(app, 0.5)
check("8: Vollansicht (rg) liest keinen Schein", app._cas is not None and not app.kp_schein_label.sichtbar)
app._cas = None
mod.log = _log

print("\n" + ("✅ alle Prüfungen bestanden" if not fails else f"❌ {fails} FAIL"))
sys.exit(1 if fails else 0)
