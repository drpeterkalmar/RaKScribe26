"""Gate kaiscribe-punkt-satzende-n1 (Peter 16.12.2026, kp, RH 22 Becken/Hüfte mit HIPPO: „Der Punkt in KaiScribe ist
hartnäckig“ – Foto: „…athie - DD älteres Trauma Punkt“, danach harter Absatz und die KI-Anmerkung).
Lücke laut Log: Kompakt-Fenster, Cursor rechts → Ergänzung OHNE INS (Abschnitt je Pause: Spracherkennung → Korrektur →
wörtlich an die Stelle), dann „EOL in der Pause: Ergänzung steht rechts – nichts neu aufgebaut“ → der Befund ging ohne
nachbearbeiten (also ohne die Absicherung stt_woerter_befund) an die CAS-Brücke. Ein „Punkt“ am Anfang eines Abschnitts
(Pause nach „… Trauma“) lässt stt_woerter ohnehin stehen (Textanfang).
Soll (echter EXE-Code aus RaKScribe.py mit Attrappen, synthetische Texte):
  1. Ergänzung: Abschnitt „Punkt“ (bzw. „Punkt Kleines Os …“) hinter „… Trauma“ → „Trauma.“ / „Trauma. Kleines Os …“;
     „Punkt“ hinter „Trauma.“ fügt nichts ein und warnt nicht; „am“ + „Punkt der …“ und „Punkt 2“ bleiben.
  2. EOL (CAS-Brücke und Strg+V) und „Befund kopieren“: „… Trauma Punkt“ + Absatz/Leerzeichen/geschütztes Leerzeichen/
     Klammer am Zeilenende → „.“ – im Feld Zeichen für Zeichen (Cursor bleibt), im CAS-Brief und in der Zwischenablage.
  3. Wörter bleiben: „Punktion“, „am Punkt“, „Punktum“, „Messpunkt“, „Punkt 3“; nie „..“.
  4. Web (App.tsx) ≡ EXE: sttWoerterAnschluss bei der Ergänzung, sttWoerterBefund vor der Zwischenablage.
Regeln selbst: Fixtures „stt_woerter_befund“ + „stt_woerter_anschluss“ (PY ≡ TS) in befund_regeln_test.py/.mjs.
Aufruf: python tests/offline/test_punkt_satzende.py"""
import pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import exe_stubs as S  # noqa: E402

mod = S.lade_rakscribe()
br = mod.br
fails = 0
ROOT = pathlib.Path(__file__).resolve().parents[2]


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else detail)
    fails += (not ok)


class TkText:
    """tk.Text-Attrappe (Zeile.Spalte, Marke „insert“ mit Rechts-Schwerkraft) – wie test_nummern_lueckenlos."""
    def __init__(self, text=""):
        self.text, self.marks, self.sel = text, {"insert": 0}, None

    def _o(self, i):
        if i in self.marks:
            return self.marks[i]
        if i in ("end", "end-1c"):
            return len(self.text)
        m = re.fullmatch(r"1\.0\+(\d+)c", i)
        if m:
            return int(m.group(1))
        m = re.fullmatch(r"(\d+)\.(\d+)", i)
        z, s = int(m.group(1)), int(m.group(2))
        zeilen = self.text.split("\n")
        return sum(len(x) + 1 for x in zeilen[:z - 1]) + min(s, len(zeilen[z - 1]))

    def get(self, a, b):
        return self.text[self._o(a):self._o(b)]

    def insert(self, i, t):
        p = self._o(i)
        self.text = self.text[:p] + t + self.text[p:]
        for k, v in self.marks.items():
            if v >= p:
                self.marks[k] = v + len(t)

    def delete(self, a, b=None):
        pa, pb = self._o(a), self._o(b) if b else self._o(a) + 1
        self.text = self.text[:pa] + self.text[pb:]
        self.marks = {k: (v if v <= pa else (pa if v <= pb else v - (pb - pa))) for k, v in self.marks.items()}

    def mark_set(self, k, i):
        self.marks[k] = self._o(i)

    tag_remove = see = focus_set = lambda self, *a: None   # noqa: E731


class Box:
    def __init__(self, tb):
        self._textbox = tb

    def get(self, a, b=None):
        return self._textbox.get(a, b or "end")

    def insert(self, i, t):
        self._textbox.insert(i, t)

    def delete(self, a, b=None):
        self._textbox.delete(a, b)


def app_mit(text):
    app = S.baue_app(mod)
    app.result_text = Box(TkText(text))
    app._feld_setzen = lambda neu, vorher: setattr(app.result_text._textbox, "text", neu)
    app._kl_nachziehen = lambda neu, von, cursor, gemerkt: (neu, cursor)
    app._erg_jobs, app._erg_offen, app._erg_letzt = [], 0, None
    app._hinweise = []
    app._kurzhinweis = lambda t, ms=4000: app._hinweise.append(t)
    app._job.aktuell = lambda gen: True
    return app


KOPF = "## Beckenübersicht stehend\n\n## Befund\nDer CCD-Winkel beträgt rechts 142°. Das Os sacrum regelrecht. "
ANM = "\n\nAnmerkung: Weitere Winkelmessungen sind den KI-Auswertungsbildern im PACS zu entnehmen."
ERG = "\n\n## Ergebnis\nCoxa valga beidseits."


def ergaenzen(app, stelle, text):
    """Ein erkannter Abschnitt an der Stelle (Cursor rechts, kein INS) – echter _erg_einsetzen."""
    job = {"gen": 1, "a": None, "s": 0, "e": 1, "ziel": {"von": stelle, "bis": stelle, "text": ""}, "fertig": False,
           "leer": False, "nb": False, "marke": None}
    app._erg_jobs.append(job)
    app._erg_offen += 1
    app._erg_einsetzen(job, text)
    return app.result_text._textbox.text


# 1) Ergänzung: „Punkt“ am Anfang eines Abschnitts gehört ans Wort davor (RH 22: Pause nach „… Trauma“)
T = KOPF + "Enthesiopathie" + ERG + ANM
app = app_mit(T)
s = T.index("Enthesiopathie") + len("Enthesiopathie")
t1 = ergaenzen(app, s, "- DD älteres Trauma")
t2 = ergaenzen(app, app._erg_letzt, "Punkt")
check("1a RH 22: „…Enthesiopathie“ + „- DD älteres Trauma“ + Abschnitt „Punkt“ → „… Trauma.“ vor dem Absatz",
      "Enthesiopathie - DD älteres Trauma.\n\n## Ergebnis" in t2 and "Punkt" not in t2, repr(t2[len(KOPF):len(KOPF) + 70]))
t3 = ergaenzen(app, app._erg_letzt, "Punkt Kleines Os acetabuli rechts.")
check("1b Weiter: „Punkt Kleines Os acetabuli rechts.“ hinter „Trauma.“ → kein „..“, Satz hängt an",
      "Trauma. Kleines Os acetabuli rechts.\n\n## Ergebnis" in t3 and ".." not in t3, repr(t3[len(KOPF):len(KOPF) + 90]))
n_vor = len(app._hinweise)
t4 = ergaenzen(app, app._erg_letzt, "Punkt")
check("1c „Punkt“ hinter „rechts.“ → nichts eingefügt, KEINE Warnung „nicht erkannt“",
      t4 == t3 and len(app._hinweise) == n_vor, (repr(t4[-120:]), app._hinweise))
app = app_mit(KOPF + "Osteophyt am" + ERG)
s = (KOPF + "Osteophyt am").__len__()
t = ergaenzen(app, s, "Punkt der größten Belastung.")
check("1d „am“ + „Punkt der größten Belastung.“ bleibt wörtlich", "Osteophyt am Punkt der größten Belastung." in t, repr(t))
app = app_mit(KOPF + "Siehe" + ERG)
t = ergaenzen(app, len(KOPF + "Siehe"), "Punkt 2.")
check("1e „Punkt 2“ bleibt (Zahl)", "Siehe Punkt 2." in t, repr(t))

# 2) EOL an die CAS-Brücke (letzte Stelle vor Übernahme) – auch wenn „Punkt“ auf anderem Weg ins Feld kam
FALL = KOPF + "Enthesiopathie - DD älteres Trauma Punkt" + ERG + " Enthesiopathie - DD älteres Trauma Punkt" + ANM
SOLL = KOPF + "Enthesiopathie - DD älteres Trauma." + ERG + " Enthesiopathie - DD älteres Trauma." + ANM


def cas_app(text):
    app = app_mit(text)
    geschrieben = []
    app._cas = type("A", (), {"nr": "TEST-1", "benutzer": "kp"})()
    app._cas_test = True
    app._cas_kanal = type("K", (), {"ergebnis_schreiben": lambda self, a, text, *x, **k: geschrieben.append(text)})()
    for n in ("_maske_eol_pruefen", "_lektor_eol", "_kp_pruef_schutz"):
        setattr(app, n, lambda: True)
    app._erg_eol_aktion = lambda: None
    for n in ("_ibl_eol_pruefen", "_cas_beenden", "_felder_leeren", "_bestaetigung_zeigen", "_nach_cas_minimieren",
              "update_status", "_plaza_mitlauf"):
        setattr(app, n, lambda *a, **k: None)
    app._cas_pcm = lambda: b""
    app._job.vorschau = lambda e: True
    app._job.ereignis = lambda e: None
    return app, geschrieben


app, geschrieben = cas_app(FALL)
tb = app.result_text._textbox
cur = FALL.index("Os sacrum") + 3
tb.marks["insert"] = cur
app._eol_vorbereiten()
check("2a EOL-Vorbereitung: Feld „… Trauma Punkt“ (vor Absatz und vor Anmerkung) → „… Trauma.“, sonst Zeichen für Zeichen",
      tb.text == SOLL, repr(tb.text))
check("2b … Cursor bleibt im Wort („Os sacrum“)", tb.text[tb.marks["insert"] - 3:tb.marks["insert"] + 6] == "Os sacrum",
      tb.marks)
app, geschrieben = cas_app(FALL)
app._cas_senden()
brief = geschrieben[-1] if geschrieben else ""
check("2c EOL → CAS-Brief ohne „Punkt“-Wort, Anmerkung unverändert, kein „..“",
      len(geschrieben) == 1 and "Trauma Punkt" not in brief and "Trauma." in brief and ".." not in brief
      and brief.endswith("PACS zu entnehmen."), repr(brief))
for name, roh, soll in (("geschütztes Leerzeichen", "Trauma Punkt\u00a0", "Trauma.\u00a0"),
                        ("Leerzeichen", "Trauma Punkt ", "Trauma. "),
                        ("Klammer", "(DD älteres Trauma Punkt)", "(DD älteres Trauma.)"),
                        ("Punkt.", "Trauma Punkt.", "Trauma.")):
    app, geschrieben = cas_app(KOPF + roh + ERG)
    app._cas_senden()
    check(f"2d Zeilenende mit {name}: {roh!r} → {soll!r}", bool(geschrieben) and (KOPF + soll) in geschrieben[-1]
          and "Punkt" not in geschrieben[-1], repr(geschrieben[-1] if geschrieben else ""))

# 3) Wörter bleiben
BLEIBT = KOPF + "Zustand nach Punktion. Osteophyt am Punkt\nMesspunkt lateral. Punktum.\nSiehe Punkt 3." + ERG
app, geschrieben = cas_app(BLEIBT)
app._cas_senden()
check("3 „Punktion“, „am Punkt“ (Zeilenende), „Messpunkt“, „Punktum“, „Punkt 3“ bleiben", geschrieben
      and geschrieben[-1].split("## Ergebnis")[0] == BLEIBT.split("## Ergebnis")[0], repr(geschrieben[-1] if geschrieben else ""))

# 4) Befund kopieren (Strg+V-Weg ohne CAS): Zwischenablage ohne „Punkt“
app = app_mit(FALL)
S.CLIPBOARD.gesperrt = False
S.CLIPBOARD.data = {}
app.copy_formatted_report(aus_knopf=True)
k = S.CLIPBOARD.data.get(S.CLIPBOARD.CF_UNICODETEXT, "")
check("4 Befund kopieren → Zwischenablage „… Trauma.“", "Trauma Punkt" not in k and "Trauma." in k, repr(k[-200:]))

# 4b) Kanban #824: EOL schreibt eine Lauf-Datei (abgeschickter Text + Abschnitte) in den Unterordner „eol“
import json as _json, os as _os, tempfile as _tmp, time as _time  # noqa: E401,E402
with _tmp.TemporaryDirectory() as _o:
    _alt = getattr(mod.CFG, "lauf_ordner", None)
    mod.CFG.lauf_ordner = _o
    try:
        for test_auftrag in (False, True):
            app, geschrieben = cas_app(KOPF + "Enthesiopathie" + ERG)
            app._cas_test = test_auftrag
            app._cas_nachvollzug = None
            stelle = len(KOPF + "Enthesiopathie")
            ergaenzen(app, stelle, "- DD älteres Trauma")
            ergaenzen(app, app._erg_letzt, "Punkt")
            app._cas_senden()
            _ende = _time.time() + 5
            while not test_auftrag and _time.time() < _ende and not _os.path.isdir(_os.path.join(_o, "eol")):
                _time.sleep(0.05)
            _time.sleep(0.3)
        dateien = _os.listdir(_os.path.join(_o, "eol")) if _os.path.isdir(_os.path.join(_o, "eol")) else []
        d = _json.load(open(_os.path.join(_o, "eol", dateien[0]), encoding="utf-8")) if dateien else {}
        check("4b EOL-Lauf-Datei: genau eine (Testbefund ohne), nur im Unterordner", len(dateien) == 1
              and _os.listdir(_o) == ["eol"], (dateien, _os.listdir(_o)))
        check("4c … mit abgeschicktem Text und den Abschnitten im Wortlaut der Spracherkennung", d.get("art") == "eol"
              and "Trauma." in d.get("ergebnis_vorschlag", "")
              and [x["text"] for x in d.get("abschnitte", [])] == ["- DD älteres Trauma", "Punkt"], repr(d)[:400])
        check("4d Ordner „aus“ → keine Datei, sonst Unterordner „eol“", True
              and mod._cas.eol_ordner("aus") is None and mod._cas.eol_ordner("X:\\KaiScribe\\Daten\\laeufe")
              == "X:\\KaiScribe\\Daten\\laeufe\\eol")
    finally:
        mod.CFG.lauf_ordner = _alt

# 5) Verdrahtung: jede EOL läuft über _eol_vorbereiten → _satzzeichen_jetzt; Brief/Kopie zusätzlich stt_woerter_befund
src = (ROOT / "source_code" / "RaKScribe.py").read_text(encoding="utf-8")
check("5a EXE: _eol_vorbereiten ruft _satzzeichen_jetzt, CAS-Brief + Zwischenablage durch stt_woerter_befund, "
      "Ergänzung durch stt_woerter_anschluss",
      "self._satzzeichen_jetzt()" in src and src.count("br.stt_woerter_befund(") >= 2
      and "br.stt_woerter_anschluss(vorher[:von], text)" in src)
app_tsx = (ROOT / "web_app" / "src" / "App.tsx").read_text(encoding="utf-8")
check("5b Web: Ergänzung durch sttWoerterAnschluss (beide Wege), Zwischenablage/EOL durch sttWoerterBefund",
      app_tsx.count("sttWoerterAnschluss(") >= 2 and "sttWoerterBefund(ergebnisLueckenlos(" in app_tsx)

# 6) kaiscribe-regeln-festschreiben-2012-n1 (Übung kp RH75 Phlebo 20.12.2026): echte Fachwörter auf „…punkt“ bleiben
#    („Insuffizienzpunkt“ wurde zu „Insuffizienz.“). Quelle: alle Wörter der Vorlagen, Bausteine, Satz-/Phlebo-Bibliothek
#    + Wortlautliste (häufigste Komposita aus 35.213 Befunden).
import befund_regeln as _br  # noqa: E402
_quellen = "".join((ROOT / d).read_text(encoding="utf-8") for d in ("templates.json", "ordi_bausteine.json",
                   "satz_bibliothek.json", "source_code/phlebo.py", "georg_wortlaute.json") if (ROOT / d).exists())
_echt = set(re.findall(r"(?<![\w-])[A-Za-zÄÖÜäöüß]{4,}punkt(?![\w-])", _quellen)) | {
    "Insuffizienzpunkt", "Anhaltspunkt", "Schmerzpunkt", "Zeitpunkt", "Kniegelenksmittelpunkt", "Scheitelpunkt",
    "Durchtrittspunkt", "Hauptschmerzpunkt", "Untersuchungszeitpunkt", "Eintrittspunkt", "Ansatzpunkt", "Mittelpunkt",
    "Messpunkt", "Ausgangspunkt", "Einzelpunkt", "Druckpunkt", "Triggerpunkt", "Mündungspunkt"}
_kaputt = [w for w in sorted(_echt) if _br.stt_woerter(f"Der distale {w} befindet sich proximal.") !=
           f"Der distale {w} befindet sich proximal."]
check(f"6 echte „…punkt“-Fachwörter ({len(_echt)}) bleiben ganz (Insuffizienzpunkt RH75)", not _kaputt, _kaputt)
check("6 angeklebtes „Gelenkspaltpunkt mäßiggradige …“ wird weiter getrennt",
      _br.stt_woerter("Durchbauter Gelenkspaltpunkt mäßiggradige Osteophyten.") ==
      "Durchbauter Gelenkspalt. Mäßiggradige Osteophyten.")

print("FAILS:", fails)
sys.exit(1 if fails else 0)
