r"""Stiller Mitlauf Gemini Transcribe 1 neben Chirp – VM-Teil (kaiscribe-transcribe1-mitlauf-n1, Peter 14.12.2026 „Ja“).

Läuft auf der Automaten-VM als rakauto, gestartet vom Hetzner (tools/transcribe1/mitlauf.py, Nachtlauf 22:00 nach der
Lern-Nacht 21:30). KaiScribe selbst bleibt bei chirp_3; dieser Lauf liefert NIE Text in einen Befund.

Je KaiScribe-Diktat (kaiscribe_lernen lernen.db: status final, stt = Chirp-Rohtext der Produktion, final = vidierter bzw.
gedruckter Brief aus CAS; Testpatient zählt nicht) mit KaiScribe-WAV in M:\Diktate (PCM 16 bit – SpeechMagic-WAVs sind
Philips-CELP und werden nie gelesen; 1-s-Stille-WAVs übersprungen; nur lesen):
  1. Transcribe 1 (gemini-transcribe-1, Vertex Multi-Region eu, Praxis-Projekt rakscribe, eigenes Dienstkonto
     kaiscribe-t1-mitlauf nur mit Vertex-AI-Nutzerrolle, 1-h-Token), VERBATIM, de-DE, customVocabulary = die
     Chirp-Liste der Produktion (phrases.json „chirp“); Variante t1_sm zusätzlich mit der SM-Liste.
     Jedes Diktat geht je Variante nur EINMAL hinaus (Zwischenspeicher C:\RaK\t1_mitlauf\daten, 30 Tage).
  2. Wertung (t1_wertung.py) gegen das eingegrenzte Endtext-Stück: Chirp-Rohtext vs. Transcribe 1.
Ausgabe nach außen nur Zahlen je Fall (Tag, Kürzel, Minuten, Kennzahlen – keine Nummer, kein Text) und Fachwort-
Paare aus der Fachwortliste; jede Zeile mit Ziffern ≥ 5 oder Datum wird verworfen (wie vm_sammeln.ausgabe).

  py -3.12 t1_mitlauf.py --ab 20261102 --max-min 60 [--varianten t1,t1_sm] [--nur-auswerten] [--loeschen]
"""
import argparse
import array
import base64
import collections
import hashlib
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
sys.path.insert(1, os.path.join(HIER, "..", "..", "transcribe1"))   # im Repo (Tests); auf der VM liegt sie daneben
import t1_wertung as W  # noqa: E402

DB = os.environ.get("T1_DB", r"C:\RaK\kaiscribe_lernen\daten\lernen.db")
DATEN = os.environ.get("T1_DATEN", r"C:\RaK\t1_mitlauf\daten")
TESTPAT = "451898"
MODELL, HOST = "gemini-transcribe-1", "https://aiplatform.eu.rep.googleapis.com"
MIN_S, MAX_MIN = 2.5, 7.0            # Stille-WAVs (1 s) / Inline-Grenze 20 MB (16 kHz PCM, base64)
AUFBEWAHREN_S = 30 * 86400
SPERRE = re.compile(r"\d{5,}|\b\d{1,2}\.\d{1,2}\.")


def diktate():
    p = os.environ.get("T1_DIKTATE")
    if p:
        return p
    return "M:\\Diktate" if os.path.isdir("M:\\Diktate") else r"\\casmed\speech$\Diktate"


def aus(art, d, z):
    """Eine Zeile nach außen – mit Ziffern-/Datumssperre."""
    t = json.dumps(d, ensure_ascii=False)
    if SPERRE.search(t):
        z["zeile_gesperrt"] += 1
        return
    print(art + " " + t, flush=True)


def wav_lesen(p):
    """→ (int16-Array mono, Rate) oder (None, Grund). Nur PCM 16 bit."""
    try:
        b = open(p, "rb").read()
    except OSError:
        return None, "unlesbar"
    if b[:4] != b"RIFF":
        return None, "kein_riff"
    i, sr, ch, data = 12, 16000, 1, None
    while i + 8 <= len(b):
        cid, n = b[i:i + 4], struct.unpack("<I", b[i + 4:i + 8])[0]
        if cid == b"fmt ":
            tag, ch, sr = struct.unpack("<HHI", b[i + 8:i + 16])
            bits = struct.unpack("<H", b[i + 22:i + 24])[0]
            if tag != 1 or bits != 16:
                return None, "nicht_pcm"
        elif cid == b"data":
            data = b[i + 8:i + 8 + n]
        i += 8 + n + (n & 1)
    if data is None:
        return None, "ohne_data"
    a = array.array("h")
    a.frombytes(data[:len(data) // 2 * 2])
    if ch == 2:
        a = a[::2]
    return a, sr


def wav_bytes(a, sr):
    f = io.BytesIO()
    w = wave.open(f, "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes(a.tobytes())
    w.close()
    return f.getvalue()


def kennung(nr):
    return hashlib.sha256(("t1-mitlauf:" + str(nr)).encode()).hexdigest()[:16]


class Fehler(Exception):
    def __init__(self, code):
        super().__init__(str(code))
        self.code = code


def t1_senden(url, token, audio, vokabel):
    """→ (Text, Sekunden, usageMetadata). Wirft Fehler(code) bei endgültigem HTTP-Fehler."""
    cfg = {"languageCodes": ["de-DE"], "mode": "VERBATIM"}
    if vokabel:
        cfg["customVocabulary"] = vokabel
    body = json.dumps({"contents": [{"role": "user", "parts": [{"inlineData": {"mimeType": "audio/wav",
                       "data": base64.b64encode(audio).decode()}}]}],
                       "generationConfig": {"audioTranscriptionConfig": cfg}}).encode()
    for versuch in range(5):
        req = urllib.request.Request(url, data=body, method="POST",
                                     headers={"Content-Type": "application/json", "Authorization": "Bearer " + token})
        t0 = time.time()
        try:
            with urllib.request.urlopen(req, timeout=240) as r:
                d = json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 503) and versuch < 4:
                time.sleep(10 * (versuch + 1))
                continue
            raise Fehler(e.code)
        except (urllib.error.URLError, TimeoutError, OSError):
            if versuch < 4:
                time.sleep(10 * (versuch + 1))
                continue
            raise Fehler("netz")
        parts = ((d.get("candidates") or [{}])[0].get("content") or {}).get("parts") or []
        txt = "".join(x.get("text", "") for x in parts if not x.get("thought")).strip()
        return txt, round(time.time() - t0, 2), d.get("usageMetadata") or {}
    raise Fehler("versuche")


def speicher_lesen(p):
    out = {}
    if os.path.exists(p):
        for z in open(p, encoding="utf-8"):
            try:
                d = json.loads(z)
            except ValueError:
                continue
            out[(d["k"], d["v"])] = d
    return out


def speicher_aufraeumen(p, jetzt):
    """Texte älter als 30 Tage löschen; die Merke „gesendet“ (ohne Text) bleibt, damit nichts zweimal hinausgeht."""
    if not os.path.exists(p):
        return 0
    zeilen, n = [], 0
    for d in speicher_lesen(p).values():
        if d.get("hyp") is not None and jetzt - float(d.get("zeit") or jetzt) > AUFBEWAHREN_S:
            d = {"k": d["k"], "v": d["v"], "zeit": d.get("zeit"), "min": d.get("min"), "abgelaufen": True}
            n += 1
        zeilen.append(json.dumps(d, ensure_ascii=False))
    tmp = p + ".neu"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write("\n".join(zeilen) + ("\n" if zeilen else ""))
    os.replace(tmp, p)
    return n


def faelle_lesen(ab):
    seit = time.mktime(time.strptime(ab, "%Y%m%d"))
    db = sqlite3.connect("file:" + DB + "?mode=ro", uri=True)
    try:
        return [dict(zip(("nr", "ben", "stt", "final", "laeufe", "ez"), r)) for r in db.execute(
            "SELECT nr, benutzer, stt, final, laeufe, erst_zeit FROM faelle WHERE status='final' AND erst_zeit >= ? "
            "ORDER BY erst_zeit", (seit,))]
    finally:
        db.close()


def echt_ab_lesen(text):
    """„kp=20261215,rg=20261215“ → {"kp": epoch, …}"""
    out = {}
    for teil in (text or "").split(","):
        if "=" in teil:
            k, d = teil.split("=", 1)
            try:
                out[k.strip().lower()[:3]] = time.mktime(time.strptime(d.strip(), "%Y%m%d"))
            except ValueError:
                continue
    return out


def _fehl_dazu(w, final, hyps, fehl):
    """transcribe1-umstellung-n1: je Hörung „fehlhoerer“ = [richtig, im Endtext] für die belegten Fehlhörer-Wörter."""
    if not fehl:
        return
    w2 = W.fall_werten(final, hyps, fehl) or {}
    for q in hyps:
        if q in w and q in w2:
            w[q]["fehlhoerer"] = w2[q]["fachwort"]


def main(argv=None, senden=t1_senden):
    ap = argparse.ArgumentParser()
    ap.add_argument("--ab", default="20261102")
    ap.add_argument("--max-min", type=float, default=0.0, help="höchstens so viele NEUE Audio-Minuten je Lauf (alle Varianten)")
    ap.add_argument("--varianten", default="t1,t1_sm")
    ap.add_argument("--nur-auswerten", action="store_true")
    ap.add_argument("--loeschen", action="store_true", help="Ende: Zwischenspeicher mit allen Texten löschen")
    ap.add_argument("--echt-ab", default="", help="kp=20261215,rg=20261215: ab da erkennt KaiScribe selbst mit "
                    "Transcribe 1 → nichts senden, Produktionstext als „t1_echt“ werten")
    a = ap.parse_args(argv)
    z = collections.Counter()
    os.makedirs(DATEN, exist_ok=True)
    sp = os.path.join(DATEN, "hyp.jsonl")
    if a.loeschen:
        n = 0
        for name in os.listdir(DATEN):
            os.remove(os.path.join(DATEN, name))
            n += 1
        print("T1_GELOESCHT %d" % n)
        print("T1_OK")
        return 0
    tokf = os.environ.get("T1_TOK", os.path.join(HIER, "tok.json"))
    tok = {}
    if os.path.exists(tokf):
        try:
            tok = json.load(open(tokf, encoding="utf-8"))
        finally:
            os.remove(tokf)
    ph = json.load(open(os.environ.get("T1_PHRASES", os.path.join(HIER, "phrases.json")), encoding="utf-8"))
    chirp_liste = list(dict.fromkeys(ph["chirp"]))
    t1_liste = list(dict.fromkeys(ph.get("transcribe1_gross") or ph.get("transcribe1") or chirp_liste))
    vokabel = {"t1": chirp_liste[:1000],
               "t1_sm": (chirp_liste + [p for p in ph.get("chirp_sm", []) if p not in chirp_liste])[:1000],
               # transcribe1-umstellung-n1: Spezialwortliste (Fehlhörer zuerst) – mittel = die ersten 300, groß = alle
               "t1_mittel": t1_liste[:300], "t1_gross": t1_liste[:1000]}
    fach = W.liste_norm(ph["chirp"] + ph.get("chirp_sm", []))
    fehl = W.liste_norm(ph.get("transcribe1_fehlhoerer") or [])
    echt = echt_ab_lesen(a.echt_ab)
    varianten = [v for v in a.varianten.split(",") if v in vokabel]
    jetzt = time.time()
    z["texte_abgelaufen"] = speicher_aufraeumen(sp, jetzt)
    speicher = speicher_lesen(sp)
    url = "%s/v1/projects/%s/locations/eu/publishers/google/models/%s:generateContent" % (
        HOST, tok.get("projekt", ""), MODELL)
    senden_ok = bool(tok.get("token")) and not a.nur_auswerten and a.max_min > 0
    d_ordner = diktate()
    gesendet_min = collections.Counter()
    usage = collections.defaultdict(collections.Counter)
    gestoppt = None
    paare = collections.Counter()
    for f in faelle_lesen(a.ab):
        z["faelle_final"] += 1
        if not (f["stt"] or "").strip() or not (f["final"] or "").strip():
            z["ohne_stt_oder_final"] += 1
            continue
        if TESTPAT in f["final"]:
            z["testpatient"] += 1
            continue
        if (f["laeufe"] or 1) > 1:
            z["mehrteilig"] += 1      # Chirp-Rohtext = nur der letzte Lauf, die WAV evtl. mehr → nicht vergleichbar
            continue
        k = kennung(f["nr"])
        ben = (f["ben"] or "?").lower()[:3]
        if ben in echt and f["ez"] >= echt[ben]:
            # transcribe1-umstellung-n1: Produktion lief schon mit Transcribe 1 (Rückfall auf Chirp möglich) → nicht
            # doppelt senden; stt = Produktionstext
            z["echt_t1"] += 1
            w = W.fall_werten(f["final"], {"t1_echt": f["stt"]}, fach)
            if w is None:
                z["kein_gemeinsames_stueck"] += 1
                continue
            _fehl_dazu(w, f["final"], {"t1_echt": f["stt"]}, fehl)
            z["gewertet"] += 1
            aus("T1_FALL", {"tag": time.strftime("%Y-%m-%d", time.localtime(f["ez"])), "ben": ben, "min": None, "w": w,
                            "dt": {}, "echt": True}, z)
            continue
        offen = [v for v in varianten if (k, v) not in speicher]
        audio, mi = None, None
        if offen and senden_ok and gestoppt is None:
            wp = os.path.join(d_ordner, f["nr"] + ".wav")
            if not os.path.exists(wp):
                z["ohne_wav"] += 1
            else:
                au, sr = wav_lesen(wp)
                if au is None:
                    z["wav_" + sr] += 1
                else:
                    mi = len(au) / float(sr) / 60.0
                    if mi * 60 < MIN_S:
                        z["wav_stille"] += 1
                    elif mi > MAX_MIN:
                        z["wav_zu_lang"] += 1
                    else:
                        audio = wav_bytes(au, sr)
                        if os.path.exists(os.path.join(d_ordner, f["nr"] + ".rakscribe.json")):
                            z["mit_merkdatei"] += 1
        for v in offen:
            if audio is None or gestoppt is not None:
                break
            if sum(gesendet_min.values()) + mi > a.max_min:
                z["deckel_naechste_nacht"] += 1
                break
            try:
                txt, dt, um = senden(url, tok["token"], audio, vokabel[v])
            except Fehler as e:
                z["fehler_%s_%s" % (v, e.code)] += 1
                if e.code in (400, 401, 403, 404):
                    gestoppt = e.code          # Zugang/Anfrage falsch → heute nichts weiter senden
                gesendet_min[v] += mi        # evtl. schon berechnet
                continue
            gesendet_min[v] += mi
            for kk in ("promptTokenCount", "candidatesTokenCount", "totalTokenCount"):
                usage[v][kk] += int(um.get(kk) or 0)
            d = {"k": k, "v": v, "hyp": txt, "dt": dt, "min": round(mi, 3), "zeit": jetzt}
            with open(sp, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(d, ensure_ascii=False) + "\n")
            speicher[(k, v)] = d
            z["neu_" + v] += 1
        # Wertung (aus dem Zwischenspeicher, jede Nacht neu – Spät-Vidierte kommen dazu)
        hyps = {"chirp": f["stt"]}
        dts, mins = {}, None
        for v in varianten:
            d = speicher.get((k, v))
            if d and d.get("hyp"):
                hyps[v] = d["hyp"]
                dts[v] = d.get("dt")
                mins = d.get("min")
        if len(hyps) < 2:
            continue
        w = W.fall_werten(f["final"], hyps, fach)
        if w is None:
            z["kein_gemeinsames_stueck"] += 1
            continue
        _fehl_dazu(w, f["final"], hyps, fehl)
        z["gewertet"] += 1
        tag = time.strftime("%Y-%m-%d", time.localtime(f["ez"]))
        aus("T1_FALL", {"tag": tag, "ben": (f["ben"] or "?").lower()[:3], "min": mins, "w": w, "dt": dts}, z)
        if "t1" in hyps:
            ref_w = W.stueck(f["final"], hyps)[0]
            for p, art in W.wortpaare(ref_w, hyps["chirp"], hyps["t1"], fach):
                paare[(re.sub(r"\d", "#", p), art)] += 1
    aus("T1_PAARE", [[p, art, n] for (p, art), n in paare.most_common(60)], z)
    print("T1_GESENDET " + json.dumps({"min": {v: round(m, 3) for v, m in gesendet_min.items()},
                                       "usage": {v: dict(u) for v, u in usage.items()}, "gestoppt": gestoppt}))
    print("T1_ZAEHLER " + json.dumps(dict(z), ensure_ascii=False))
    print("T1_OK")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:  # noqa: BLE001
        print("T1_FEHLER " + type(e).__name__ + " " + re.sub(r"\d{5,}", "#", str(e)[:200]))
        sys.exit(1)
