r"""transcribe1-mitlauf-n1 (Peter 14.12.2026: „Ja“ zum stillen Mitlauf) – läuft auf der Automaten-VM als rakauto.

Echte KaiScribe-Diktate (kp/rg, vidiert, PCM-WAV in M:\Diktate bzw. \\casmed\speech$\Diktate, seit 02.11., keine
Testpatienten) gehen ein zweites Mal an Gemini Transcribe 1 – Testprojekt, Multi-Region eu, VERBATIM, de-DE,
Fachwortliste = die Chirp-Liste der Produktion (phrases.json "chirp"). KaiScribe selbst bleibt unverändert bei chirp_3.
Verglichen wird mit dem Chirp-Rohtext der Produktion (lernen.db stt, 0 € extra) gegen die vidierte Endfassung.

Jedes Diktat wird nur EINMAL geschickt (Ergebnis bleibt auf der VM: %LOCALAPPDATA%\t1_mitlauf\hyp.jsonl).
Ausgabe nur Summen/Zähler – keine Texte, keine Diktatnummern.
  py -3.12 t1_mitlauf.py <max_neue_minuten> [ab_JJJJMMTT_fuer_teilsumme]
Daneben: tok.json (1-h-Token des Testprojekts, wird nach dem Lesen gelöscht), phrases.json, misheard.py,
misheard_words.json, de_50k.txt.
"""
import array
import base64
import collections
import difflib
import io
import json
import os
import re
import sqlite3
import struct
import sys
import time
import urllib.error
import urllib.request
import wave

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
AUS = os.path.expandvars(r"%LOCALAPPDATA%\t1_mitlauf")
DB = r"C:\RaK\kaiscribe_lernen\daten\lernen.db"
DIKTATE = "M:\\Diktate" if os.path.isdir("M:\\Diktate") else r"\\casmed\speech$\Diktate"
TESTPAT = "451898"
MODELL, HOST = "gemini-transcribe-1", "https://aiplatform.eu.rep.googleapis.com"
MAX_MIN_JE_DIKTAT = 7.0          # Inline-Grenze 20 MB (16 kHz PCM, base64)
os.makedirs(AUS, exist_ok=True)
MAX_NEU_MIN = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
TEIL_AB = sys.argv[2] if len(sys.argv) > 2 else "20261214"
TOKF = os.path.join(HIER, "tok.json")
tok = json.load(open(TOKF, encoding="utf-8"))
try:
    os.remove(TOKF)
except OSError:
    pass
PROJEKT, TOKEN = tok["projekt"], tok["token"]
URL = "%s/v1/projects/%s/locations/eu/publishers/google/models/%s:generateContent" % (HOST, PROJEKT, MODELL)
WORT = re.compile(r"[0-9]+(?:[.,][0-9]+)?|[A-Za-zÄÖÜäöüß]+(?:-[A-Za-zÄÖÜäöüß]+)*")
PH = json.load(open(os.path.join(HIER, "phrases.json"), encoding="utf-8"))
VOKABEL = list(dict.fromkeys(PH["chirp"]))[:1000]


def wav_info(p):
    b = open(p, "rb").read()
    if b[:4] != b"RIFF":
        return None
    i, sr, ch, bits, data = 12, 16000, 1, 16, None
    while i + 8 <= len(b):
        cid, n = b[i:i + 4], struct.unpack("<I", b[i + 4:i + 8])[0]
        if cid == b"fmt ":
            tag, ch, sr = struct.unpack("<HHI", b[i + 8:i + 16])
            bits = struct.unpack("<H", b[i + 22:i + 24])[0]
            if tag != 1 or bits != 16:
                return None
        elif cid == b"data":
            data = b[i + 8:i + 8 + n]
        i += 8 + n + (n & 1)
    if data is None:
        return None
    a = array.array("h")
    a.frombytes(data[:len(data) // 2 * 2])
    if ch == 2:
        a = a[::2]
    return a, sr


def als_wav_bytes(a, sr):
    f = io.BytesIO()
    w = wave.open(f, "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes(a.tobytes())
    w.close()
    return f.getvalue()


def t1(a, sr):
    body = {"contents": [{"role": "user", "parts": [{"inlineData": {"mimeType": "audio/wav",
             "data": base64.b64encode(als_wav_bytes(a, sr)).decode()}}]}],
            "generationConfig": {"audioTranscriptionConfig": {"languageCodes": ["de-DE"], "mode": "VERBATIM",
                                                              "customVocabulary": VOKABEL}}}
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "Authorization": "Bearer " + TOKEN})
    for versuch in range(6):
        t0 = time.time()
        try:
            with urllib.request.urlopen(req, timeout=240) as r:
                d = json.loads(r.read())
            parts = d["candidates"][0]["content"]["parts"]
            txt = "".join(x.get("text", "") for x in parts if not x.get("thought")).strip()
            return txt, round(time.time() - t0, 2), d.get("usageMetadata", {})
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 503) and versuch < 5:
                time.sleep(15 * (versuch + 1))
                continue
            return "\x00FEHLER HTTP %s" % e.code, 0, {}
        except Exception as e:  # noqa: BLE001
            return "\x00FEHLER " + type(e).__name__, 0, {}


# ── Fälle ──
seit = time.mktime(time.strptime("20261102", "%Y%m%d"))
db = sqlite3.connect("file:" + DB + "?mode=ro", uri=True)
faelle, z_aus = [], collections.Counter()
for nr, ben, final, stt_roh in db.execute("SELECT nr, benutzer, final, stt FROM faelle "
                                          "WHERE status = 'final' AND benutzer IN ('kp','rg')"):
    p = os.path.join(DIKTATE, nr + ".wav")
    if not os.path.exists(p) or os.path.getmtime(p) < seit:
        z_aus["ohne_wav"] += 1
        continue
    if not final or TESTPAT in final or not (stt_roh or "").strip():
        z_aus["ohne_ref_oder_chirp"] += 1
        continue
    faelle.append({"nr": nr, "ben": ben, "ref": final, "chirp": stt_roh, "wav": p,
                   "neu": time.strftime("%Y%m%d", time.localtime(os.path.getmtime(p))) >= TEIL_AB})

HYP = os.path.join(AUS, "hyp.jsonl")
alt = {}
if os.path.exists(HYP):
    for zl in open(HYP, encoding="utf-8"):
        d = json.loads(zl)
        if not d["hyp"].startswith("\x00"):
            alt[d["nr"]] = d
offen = [f for f in faelle if f["nr"] not in alt]
gesendet_min, usage, n_neu = 0.0, collections.Counter(), 0
for f in offen:
    w = wav_info(f["wav"])
    if w is None:
        z_aus["wav_unlesbar"] += 1
        continue
    a, sr = w
    m = len(a) / sr / 60
    if m < 1 / 60 or m > MAX_MIN_JE_DIKTAT:
        z_aus["zu_kurz_oder_lang"] += 1
        continue
    if gesendet_min + m > MAX_NEU_MIN:
        z_aus["deckel_naechstes_mal"] += 1
        continue
    hyp, dt, um = t1(a, sr)
    gesendet_min += m
    for k in ("promptTokenCount", "candidatesTokenCount", "totalTokenCount"):
        usage[k] += int(um.get(k, 0) or 0)
    n_neu += 1
    with open(HYP, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"nr": f["nr"], "hyp": hyp, "dt": dt, "min": round(m, 3)}, ensure_ascii=False) + "\n")
    if not hyp.startswith("\x00"):
        alt[f["nr"]] = {"nr": f["nr"], "hyp": hyp, "dt": dt, "min": round(m, 3)}
    else:
        z_aus["fehler_" + hyp[1:30]] += 1

print("FAELLE gesamt %d mit_t1 %d neu_gesendet %d ausgelassen %s" % (len(faelle), len(alt), n_neu, dict(z_aus)))
print("MINUTEN_GESENDET %.2f" % gesendet_min)
print("USAGE " + json.dumps(dict(usage)))


# ── Auswertung (nur Summen) ──
def norm(t):
    return [w.lower() for w in WORT.findall(t or "")]


def lev(a, b):
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i] + [0] * len(b)
        for j, y in enumerate(b, 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y))
        prev = cur
    return prev[-1]


LISTE = set()
for p in PH["chirp"] + PH.get("chirp_sm", []):
    for w in norm(p):
        if len(w) >= 5 and not w.isdigit():
            LISTE.add(w)
de = {}
for i, zl in enumerate(open(os.path.join(HIER, "de_50k.txt"), encoding="utf-8")):
    t = zl.split()
    if t:
        de.setdefault(t[0].lower(), i)
SEITE = {"links", "rechts", "beidseits", "li", "re", "linke", "linken", "linker", "linkes", "rechte", "rechten",
         "rechter", "rechtes", "beidseitig"}
VERNEIN = {"kein", "keine", "keinen", "keiner", "keines", "keinem", "nicht", "ohne", "frei", "unauffällig"}
KLASSEN = (("liste", lambda w: w in LISTE),
           ("selten", lambda w: len(w) >= 6 and not w.isdigit() and de.get(w, 10 ** 9) >= 20000),
           ("seite", lambda w: w in SEITE), ("zahl", lambda w: w[:1].isdigit()), ("vernein", lambda w: w in VERNEIN))


def fehlhoerer(h, r, max_len=4, min_ahnl=0.45):
    out = {k: [0, 0] for k, _ in KLASSEN}
    out["alle"] = [0, 0]
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, h, r, autojunk=False).get_opcodes():
        if op == "equal":
            for w in r[j1:j2]:
                out["alle"][0] += 1
                for k, sel in KLASSEN:
                    if sel(w):
                        out[k][0] += 1
        elif op == "replace" and (i2 - i1) <= max_len and (j2 - j1) <= max_len:
            a, b = "".join(h[i1:i2]), "".join(r[j1:j2])
            if a != b and difflib.SequenceMatcher(None, a, b).ratio() < min_ahnl:
                continue
            for w in r[j1:j2]:
                out["alle"][1] += 1
                for k, sel in KLASSEN:
                    if sel(w):
                        out[k][1] += 1
    return out


import misheard  # noqa: E402
MH = misheard.compile_rules(misheard.load(HIER))
QUELLEN = {"chirp_prod": lambda f: f["chirp"], "t1_liste": lambda f: alt[f["nr"]]["hyp"]}

mit = [f for f in faelle if f["nr"] in alt]
gruppen = [("alle", mit), ("kp", [f for f in mit if f["ben"] == "kp"]), ("rg", [f for f in mit if f["ben"] == "rg"]),
           ("seit_%s" % TEIL_AB, [f for f in mit if f["neu"]])]
for g, idx in gruppen:
    mins = sum(alt[f["nr"]]["min"] for f in idx)
    dts = sum(alt[f["nr"]]["dt"] for f in idx)
    print("GRUPPE %s faelle %d min %.1f t1_s_je_min %.1f" % (g, len(idx), mins, dts / max(mins, 1e-9)))
    for mh in (False, True):
        for q, hol in QUELLEN.items():
            s, fh = collections.Counter(), collections.defaultdict(lambda: [0, 0])
            for f in idx:
                h = hol(f)
                if mh:
                    h = misheard.apply(h, MH)
                hh, rr = norm(h), norm(f["ref"])
                s["lev"] += lev(hh, rr)
                s["n_ref"] += len(rr)
                for k, v in fehlhoerer(hh, rr).items():
                    fh[k][0] += v[0]
                    fh[k][1] += v[1]
            t = "%s%s WER=%.1f%%" % (q, "+fehlhoer" if mh else "", 100 * s["lev"] / max(1, s["n_ref"]))
            for k in ("alle", "liste", "selten", "seite", "zahl", "vernein"):
                ok_, f_ = fh[k]
                t += " FH_%s=%d/%d" % (k, f_, ok_ + f_)
            print("ERG %s %s" % (g, t))
    z = collections.Counter()
    for f in idx:
        a0 = fehlhoerer(norm(misheard.apply(f["chirp"], MH)), norm(f["ref"]))
        a1 = fehlhoerer(norm(misheard.apply(alt[f["nr"]]["hyp"], MH)), norm(f["ref"]))
        for k in ("alle", "seite", "zahl"):
            z[k + "_" + ("t1_besser" if a1[k][1] < a0[k][1] else "t1_schlechter" if a1[k][1] > a0[k][1]
                         else "gleich")] += 1
    print("JEFALL %s %s" % (g, dict(sorted(z.items()))))
print("T1_OK")
