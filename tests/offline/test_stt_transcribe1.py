"""Gate kaiscribe-transcribe1-umstellung-n1 (Peter 14.12.2026): Endtext-Spracherkennung per Schalter chirp | transcribe1.
Ohne Netz (Attrappen). Aufruf: python3 tests/offline/test_stt_transcribe1.py"""
import io, json, os, pathlib, sys, tempfile, urllib.error
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import numpy as np  # noqa: E402
import stt  # noqa: E402
import keys  # noqa: E402
import nutzung  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else detail)
    fails += (not ok)


# ── Schalter-Datei ──
check("ohne Datei/Kürzel → chirp", stt.wahl_fuer({}, "kp") == "chirp" and stt.wahl_fuer({"befunder": {"kp": "transcribe1"}}, "") == "chirp")
d = {"befunder": {"kp": "transcribe1", "RG": "chirp", "xy": "T1"}}
check("kp → transcribe1, rg → chirp, t1/Groß-Klein", stt.wahl_fuer(d, "kp") == "transcribe1"
      and stt.wahl_fuer(d, "rg") == "chirp" and stt.wahl_fuer(d, "XY") == "transcribe1" and stt.wahl_fuer(d, "ab") == "chirp")
check("Unsinn → chirp", stt.wahl_fuer({"befunder": {"kp": True}}, "kp") == "chirp" and stt.wahl_fuer([], "kp") == "chirp")
tmp = tempfile.mkdtemp()
pf = os.path.join(tmp, "spracherkennung.json")
uhr = [0.0]
sch = stt.WahlSchalter(pf, jetzt=lambda: uhr[0])
check("Datei fehlt → chirp", sch.wahl("kp")[0] == "chirp")
open(pf, "w", encoding="utf-8").write(json.dumps({"befunder": {"kp": "transcribe1", "rg": "chirp"}}))
check("innerhalb 30 s alter Stand", sch.wahl("kp")[0] == "chirp")
uhr[0] = 31
check("nach 30 s neu gelesen → kp transcribe1", sch.wahl("kp") == ("transcribe1", {"befunder": "kp"}))
open(pf, "w", encoding="utf-8").write("\ufeff" + json.dumps({"befunder": {"kp": "chirp"}, "ort": "xx"}))
uhr[0] = 62
check("„Chirp zurück“ ohne neue EXE + Ort aus Datei (Abnahme)", sch.wahl("kp") == ("chirp", {"befunder": "kp", "ort": "xx"}))
open(pf, "w", encoding="utf-8").write("{kaputt")
uhr[0] = 93
check("kaputte Datei → chirp", sch.wahl("kp")[0] == "chirp")
check("Pfad „aus“ → immer chirp", stt.WahlSchalter("aus").wahl("kp")[0] == "chirp")

# ── Anfrage an Transcribe 1 ──
class Antwort(io.BytesIO):
    def __enter__(self): return self
    def __exit__(self, *a): return False


def ok_antwort(text):
    return Antwort(json.dumps({"candidates": [{"content": {"parts": [{"text": text}]}}]}).encode())


gesehen = []


def http(*codes, text="Befund"):
    folge = list(codes)

    def f(req, timeout=None):
        gesehen.append((req.full_url, json.loads(req.data), timeout, dict(req.headers)))
        c = folge.pop(0) if folge else 200
        if c == "timeout":
            raise TimeoutError("timed out")
        if c != 200:
            raise urllib.error.HTTPError(req.full_url, c, "x", {}, None)
        return ok_antwort(text)
    return f


gewartet = []
t = stt.t1_request("TOK", "eu", "QUJD", urlopen=http(200, text=" Hallo Welt. "), vokabel=["a", "b"], warten=gewartet.append)
url, body, frist, hdr = gesehen[-1]
cfg = body["generationConfig"]["audioTranscriptionConfig"]
check("Text zurück (getrimmt)", t == "Hallo Welt.", t)
check("Praxis-Projekt rakscribe, Multi-Region eu, gemini-transcribe-1",
      url == "https://aiplatform.eu.rep.googleapis.com/v1/projects/rakscribe/locations/eu/publishers/google/models/"
             "gemini-transcribe-1:generateContent", url)
check("VERBATIM (nie SMART), de-DE, Vokabel", cfg == {"languageCodes": ["de-DE"], "mode": "VERBATIM", "customVocabulary": ["a", "b"]}, cfg)
check("Frist 20 s je Anfrage", frist == 20, frist)
check("nie Testprojekt im Code", "rakscribe-test" not in stt.t1_url())
gesehen.clear()
t = stt.t1_request("TOK", "eu", "QUJD", urlopen=http(429, 200), vokabel=[], warten=gewartet.append)
check("429 → ein zweiter Versuch nach 10 s, dann Text", t == "Befund" and len(gesehen) == 2 and gewartet == [10], (len(gesehen), gewartet))
check("Wartezeit + 2 Fristen ≤ 15 s Warten (nur 1× warten)", sum(gewartet) <= 15 and len(gewartet) == 1, gewartet)
for codes, soll in (((503, 503), "HTTP 503"), ((404,), "HTTP 404"), ((401,), "HTTP 401"), (("timeout",), "Frist")):
    gesehen.clear()
    try:
        stt.t1_request("TOK", "eu", "QUJD", urlopen=http(*codes), vokabel=[], warten=lambda s: None)
        check(f"{codes} → Fehler", False, "kein Fehler")
    except stt.T1Fehler as e:
        check(f"{codes} → T1Fehler „{soll}“, höchstens 2 Versuche", str(e) == soll and len(gesehen) <= 2, (str(e), len(gesehen)))
check("Vokabel ≤ 1000, dedupliziert", len(stt.t1_vokabel()) <= 1000 and len(set(stt.t1_vokabel())) == len(stt.t1_vokabel()))
ph = json.loads((ROOT / "phrases.json").read_text(encoding="utf-8"))
check("phrases.json hat die Transcribe-1-Liste (eine Quelle für EXE + Mitlauf)", isinstance(ph.get("transcribe1"), list)
      and 85 <= len(ph["transcribe1"]) <= 1000, len(ph.get("transcribe1") or []))

# ── Weiche mit Rückfall ──
log, dauer, buch = [], [], []
stt.LOG = log.append
stt.DAUER = lambda art, d, a, ok: dauer.append((art, ok))
stt.ZAEHLER = lambda s, art="chirp": buch.append((art, round(s)))
stt.DECKEL = None
pcm = np.zeros(16000 * 20, dtype=np.int16)
chirp_aufrufe = []


def chirp_req(token, loc, b64, sm=False):
    chirp_aufrufe.append(token)
    return "chirp text"


def t1_ok(token, ort, b64):
    return "t1 text"


wahl = ["chirp"]
stt.T1_WAHL = lambda: (wahl[0], {"befunder": "kp"})
stt.T1_TOKEN = lambda: "T1TOK"
r = stt.endtext_worker(pcm, 16000, "eu", "CTOK", request=chirp_req, t1_request_fn=t1_ok)
check("Schalter chirp → chirp_3 wie bisher", r == "chirp text" and chirp_aufrufe == ["CTOK"] and dauer == [("chirp", True)], (r, dauer))
wahl[0] = "transcribe1"
chirp_aufrufe.clear(); dauer.clear(); buch.clear()
r = stt.endtext_worker(pcm, 16000, "eu", "CTOK", request=chirp_req, t1_request_fn=t1_ok)
check("Schalter transcribe1 → Transcribe-1-Text, kein Chirp", r == "t1 text" and not chirp_aufrufe, (r, chirp_aufrufe))
check("Zähler: stt_s Art transcribe1 + Dauer", buch == [("transcribe1", 20)] and dauer == [("transcribe1", True)], (buch, dauer))
check("Lauf-Datei erfährt die Art (LETZTE_ART)", stt.LETZTE_ART == "transcribe1", stt.LETZTE_ART)
check("Protokoll ohne Text", log and log[-1].startswith("[STT] transcribe1 ok") and "t1 text" not in log[-1], log[-1:])


# kaiscribe-t1-punkt-n1 (Peter 15.12.2026): VERBATIM liefert „Punkt“ als Wort → zentral nach der Erkennung „.“
chirp_aufrufe.clear()
r = stt.endtext_worker(pcm, 16000, "eu", "CTOK", request=chirp_req,
                       t1_request_fn=lambda *a: "LWS in 2 Ebenen Punkt Rechtskonvexe Skoliose Punkt Punktion nicht nötig Punkt")
check("Transcribe 1: nacktes „Punkt“ → „.“ (Punktion bleibt)",
      r == "LWS in 2 Ebenen. Rechtskonvexe Skoliose. Punktion nicht nötig.", r)
wahl[0] = "chirp"
r = stt.endtext_worker(pcm, 16000, "eu", "CTOK", request=lambda *a, **k: "Skoliose Punkt Kein Gleiten {Punkt}")
check("chirp per Schalter: nacktes Wort ebenso, Chirp-Marke bleibt für stt_satzzeichen", r == "Skoliose. Kein Gleiten {Punkt}", r)
wahl[0] = "transcribe1"
check("satzzeichen_woerter: None/leer unverändert", stt.satzzeichen_woerter(None) is None and stt.satzzeichen_woerter("") == "")
import nur_befund as _nb  # noqa: E402
check("Nur Befund: „Skoliose Punkt.“ (VERBATIM) → „Skoliose.“ (Senf 15.12.)",
      _nb.saetze("LWS in 2 Ebenen Punkt. Rechtskonvexe Skoliose Punkt. Kein Gleitwirbel Punkt")
      == ["LWS in 2 Ebenen.", "Rechtskonvexe Skoliose.", "Kein Gleitwirbel."])


def t1_fehler(token, ort, b64):
    raise stt.T1Fehler("HTTP 404")


for name, fn, tok, grund in (("Fehler (falscher Ort)", t1_fehler, "T1TOK", "HTTP 404"),
                             ("leerer Text", lambda *a: "  ", "T1TOK", "leerer Text"),
                             ("kein Token", t1_ok, None, "kein Token"),
                             ("Absturz", lambda *a: 1 / 0, "T1TOK", "ZeroDivisionError")):
    stt.T1_TOKEN = lambda tok=tok: tok
    chirp_aufrufe.clear(); dauer.clear(); log.clear()
    r = stt.endtext_worker(pcm, 16000, "eu", "CTOK", request=chirp_req, t1_request_fn=fn)
    check(f"Rückfall bei {name} → chirp_3-Text, Zeile „[STT] transcribe1→chirp Grund {grund}“",
          r == "chirp text" and chirp_aufrufe == ["CTOK"] and any(z.startswith(f"[STT] transcribe1→chirp Grund {grund}") for z in log)
          and ("rueckfall", False) in dauer and stt.LETZTE_ART == "rueckfall", (r, log, dauer))
# 429 → danach 30 s gleich chirp_3 (kein erneutes Warten)
stt.T1_TOKEN = lambda: "T1TOK"


def t1_429(token, ort, b64):
    raise stt.T1Fehler("HTTP 429")


stt._QUOTE["bis"] = -1.0
chirp_aufrufe.clear(); log.clear()
stt.endtext_worker(pcm, 16000, "eu", "CTOK", request=chirp_req, t1_request_fn=t1_429)
t1_gerufen = []
r = stt.endtext_worker(pcm, 16000, "eu", "CTOK", request=chirp_req, t1_request_fn=lambda *a: t1_gerufen.append(1) or "x")
check("nach 429: nächstes Diktat ohne Transcribe-1-Versuch direkt chirp_3 (Grund Quote)", r == "chirp text"
      and not t1_gerufen and any("Grund Quote" in z for z in log), (r, t1_gerufen, log))
stt._QUOTE["bis"] = -1.0
stt.T1_WAHL = lambda: 1 / 0
chirp_aufrufe.clear()
check("Schalter wirft → chirp", stt.endtext_worker(pcm, 16000, "eu", "CTOK", request=chirp_req, t1_request_fn=t1_ok) == "chirp text")
stt.T1_WAHL = lambda: ("transcribe1", {"befunder": "kp", "ort": "xx"})
orte = []
stt.endtext_worker(pcm, 16000, "eu", "CTOK", request=chirp_req, t1_request_fn=lambda tok, ort, b64: orte.append(ort) or "x")
check("Ort aus der Schalter-Datei (Abnahme: absichtlich falsch)", orte == ["xx"], orte)

# Länge: bis 5 min am Stück, darüber Segmente
stt.T1_WAHL = lambda: ("transcribe1", {})
stuecke = []
stt.endtext_worker(np.zeros(16000 * 290, dtype=np.int16), 16000, "eu", "C", request=chirp_req,
                   t1_request_fn=lambda tok, ort, b64: stuecke.append(len(b64)) or "a b c")
check("290 s → ein Aufruf (ganzes Diktat)", len(stuecke) == 1, len(stuecke))
stuecke.clear()
r = stt.endtext_worker(np.zeros(16000 * 600, dtype=np.int16), 16000, "eu", "C", request=chirp_req,
                       t1_request_fn=lambda tok, ort, b64: stuecke.append(len(b64)) or "eins zwei drei")
check("600 s → Segmente (240 s + 4 s), zusammengefügt", len(stuecke) == 3 and r.startswith("eins zwei drei"), (len(stuecke), r))


# Deckel gilt auch für Transcribe 1
class D:
    def vorher(self, pcm=None): return "grenze"
    def buchen(self, s, art="chirp"): pass
stt.DECKEL = D()
chirp_aufrufe.clear()
r = stt.endtext_worker(pcm, 16000, "eu", "CTOK", request=chirp_req, t1_request_fn=t1_ok)
check("Tagesgrenze → None + letzte_sperre, kein Aufruf", r is None and stt.letzte_sperre() == "grenze" and not chirp_aufrufe)
stt.DECKEL = None
stt.LOG = stt.DAUER = stt.ZAEHLER = stt.T1_WAHL = stt.T1_TOKEN = None

# ── Nutzung ──
nd = tempfile.mkdtemp()
z = nutzung.Zaehler(lambda: nd, pc="PC1")
z.stt(20, "transcribe1"); z.stt(30)
z.stt_aufruf("transcribe1", 2.5, 20, True); z.stt_aufruf("transcribe1", 4.5, 60, True)
z.stt_aufruf("rueckfall", 0, 60, False); z.stt_aufruf("chirp", 6.0, 60, True)
dd = json.load(open(next(pathlib.Path(nd).glob("*_PC1.json")), encoding="utf-8"))
td = list(dd["tage"].values())[0]
check("stt_s: Art transcribe1 neben chirp", td["stt_s"] == {"transcribe1": 20.0, "chirp": 30.0}, td["stt_s"])
check("stt_aufrufe je Art: n, Dauer, max, Audio, fehl", td["stt_aufrufe"]["transcribe1"] == {"n": 2, "dauer_s": 7.0, "max_s": 4.5, "audio_s": 80.0}
      and td["stt_aufrufe"]["rueckfall"]["fehl"] == 1, td["stt_aufrufe"])
tag = list(dd["tage"])[0]
txt, _w = nutzung.tagesbericht(nd, tag)
zeile = [x for x in txt.splitlines() if x.startswith("Endtext-Erkennung heute")]
check("Tagesbericht-Zeile Endtext", zeile and "Transcribe 1 2 Aufrufe" in zeile[0] and "Ø 3.5 s" in zeile[0]
      and "Rückfälle auf Chirp 1 (50 %)" in zeile[0] and "Chirp 1 Aufrufe" in zeile[0], zeile)

# ── Schlüssel ──
kd = tempfile.mkdtemp()
sa = {"type": "service_account", "project_id": "rakscribe", "private_key": "x", "client_email": "a@b"}
open(os.path.join(kd, keys.PRAXIS_KEY_NAME), "w").write(json.dumps({"vertex_api_key": "k", "stt": {}, "transcribe1": sa}))
check("Feld transcribe1 im Praxis-Schlüssel", keys.load_t1_key(kd, os.path.join(kd, "nix.json")) == sa)
open(os.path.join(kd, keys.PRAXIS_KEY_NAME), "w").write(json.dumps({"transcribe1": dict(sa, project_id="rakscribe-test")}))
check("Testprojekt-Dienstkonto wird abgelehnt (Patientenaudio nie dorthin)", keys.load_t1_key(kd, os.path.join(kd, "nix.json")) is None)
open(os.path.join(kd, keys.PRAXIS_KEY_NAME), "w").write(json.dumps({"vertex_api_key": "k"}))
check("ohne Feld → None (bleibt chirp_3)", keys.load_t1_key(kd, os.path.join(kd, "nix.json")) is None)

# ── EXE-Verdrahtung (Quelltext) ──
src = (ROOT / "source_code" / "RaKScribe.py").read_text(encoding="utf-8")
check("alle Aufrufer über die Weiche (_chirp3_worker = stt.endtext_worker)", "_chirp3_worker = _stt.endtext_worker" in src)
check("Abschnitts-Reparatur der Live-Anzeige bleibt chirp_3", "roh = _anzeige_worker(pcm[start:ende]" in src
      and "return _stt.chirp3_worker(pcm, sr, 'eu', token)" in src)
check("Schalter je Befunder des CAS-Diktats", "_stt.T1_WAHL = getattr(app, \"_endtext_wahl\", None)" in src
      and "STT_WAHL.wahl(getattr(a, \"benutzer\", \"\")" in src)
check("Token/Log/Dauer gesetzt", "_stt.T1_TOKEN = _get_t1_access_token" in src and "_stt.DAUER = NUTZUNG.stt_aufruf" in src)
cfgsrc = (ROOT / "source_code" / "config.py").read_text(encoding="utf-8")
check("config.ini STT_DATEI, Standard X:\\KaiScribe\\Daten\\spracherkennung.json",
      'sek.get("STT_DATEI"' in cfgsrc and 'X:\\\\KaiScribe\\\\Daten\\\\spracherkennung.json' in cfgsrc)
# ── Mitlauf (nur im Repo; im Praxis-Zweig 3.35.15 gibt es ihn nicht) ──
if (ROOT / "tools" / "transcribe1" / "mitlauf.py").exists():
    sys.path.insert(0, str(ROOT / "tools" / "transcribe1"))
    sys.path.insert(0, str(ROOT / "tools" / "vm" / "transcribe1"))
    import mitlauf as M  # noqa: E402
    import t1_mitlauf as TM  # noqa: E402
    z = M.echt_zahlen("ENDTEXT 2026-12 PC1 2026-12-15 art=transcribe1 n=4 dauer_s=10.00 max_s=4.00 audio_s=240.0 fehl=0\n"
                      "ENDTEXT 2026-12 PC2 2026-12-15 art=transcribe1 n=1 dauer_s=6.00 max_s=6.00 audio_s=60.0 fehl=0")
    check("Mitlauf-Bericht: Protokoll-Zahlen je Art summiert", z["transcribe1"]["n"] == 5 and z["transcribe1"]["max_s"] == 6.0, z)
    check("Mitlauf: kp und rg ab 15.12. Echtbetrieb (nicht doppelt senden)", M.ECHT_AB == {"kp": "20261215", "rg": "20261215"})
    e = TM.echt_ab_lesen("kp=20261215, rg=20261216,xx")
    check("--echt-ab gelesen", set(e) == {"kp", "rg"} and e["rg"] > e["kp"], e)
print("\n✅ TRANSCRIBE1 PASS" if not fails else f"\n❌ {fails} rot")
sys.exit(1 if fails else 0)
