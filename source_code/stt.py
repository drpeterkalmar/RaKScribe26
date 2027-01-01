"""Spracherkennung der EXE (Umbau Schritt 13) — ohne Tk/Windows/Google-Bibliotheken importierbar.

- medical_phrases(): Phrasen für das Streaming (Live-Anzeige, latest_long) — aus phrases.json (medical_exe).
- chirp_phrases(): kuratiertes chirp_3-PhraseSet (identisch zur Web-App) — aus phrases.json (chirp).
- chirp_sm_phrases(): chirp-fachwortliste-n1 (24.11.2026) – aus SpeechMagic-Briefen gewonnene Fachwortliste
  (phrases.json → chirp_sm), ZUSÄTZLICH zu den 85 kuratierten, mit niedrigerem Boost CHIRP_SM_BOOST; nur wenn der
  Schalter (config.ini CHIRP_SM = Kürzel-Liste) für den Befunder des Diktats an ist (SM_AKTIV, von der EXE gesetzt).
- chirp3_request / chirp3_worker: komplettes Diktat an chirp_3 (STT v2, Location eu); > 50 s in Segmenten
  50 s + 4 s Rückhören, Überlappung per Wortvergleich zusammengefügt (stitch_overlaps).
- kaiscribe-stt-tagesdeckel-n1 (24.11.2026): DECKEL (stt_deckel.Deckel, von der EXE gesetzt) – vor dem ganzen Diktat
  die Schleifenbremse, vor jedem 50-s-Stück die Tagesgrenze; gesperrt → None (kein Google-Aufruf) und letzte_sperre()
  liefert im selben Thread „grenze“/„schleife“ (die EXE behält dann das Audio und zeigt die rote Zeile).
- kaiscribe-live-anzeige-eu-n1 (24.11.2026): LIVE_API_ENDPOINT – die Live-Anzeige (Speech v1, latest_long, Streaming)
  läuft über den EU-Endpunkt eu-speech.googleapis.com (Daten bleiben in der EU), nie über den globalen Host.
  live_client_options() → client_options für speech.SpeechClient. Rückfall-Schutz: tests/offline/test_live_eu.py.
Der Streaming-Teil (Mikrofon → Live-Anzeige) liegt in aufnahme.py (Umbau Schritt 6).
Tests: tests/offline/test_stt.py, sync_fixtures.json (gleiche Fälle für die Web-App).
"""
import base64
import io
import json
import os
import sys
import threading
import time
import urllib.error
import urllib.request
import wave

# Phrasenlisten (Umbau Schritt 20, Gutachten P2-2): EINE Datei phrases.json für EXE + Web (im EXE-Bundle per
# --add-data). medical_exe = Streaming-Boost der EXE, chirp = kuratiertes chirp_3-PhraseSet (identisch zur Web-App).
_PHRASEN = None


def _phrasen():
    global _PHRASEN
    if _PHRASEN is None:
        hier = os.path.dirname(os.path.abspath(__file__))
        for d in (getattr(sys, "_MEIPASS", None), hier, os.path.dirname(hier)):
            if d and os.path.exists(os.path.join(d, "phrases.json")):
                with open(os.path.join(d, "phrases.json"), encoding="utf-8") as f:
                    _PHRASEN = json.load(f)
                break
        else:
            raise FileNotFoundError("phrases.json nicht gefunden (EXE-Bundle: --add-data phrases.json)")
    return _PHRASEN


def medical_phrases():
    """Streaming (Live-Anzeige, latest_long, Boost 10): medizinische Fachbegriffe der EXE (292)."""
    return _phrasen()["medical_exe"]


def chirp_phrases():
    """v2.10.15: kuratiertes chirp_3-PhraseSet (Speech Adaptation), identisch zur Web-App (68)."""
    return _phrasen()["chirp"]


# chirp-fachwortliste-n1: Boost der SpeechMagic-Fachwortliste (die 85 kuratierten bleiben bei 10). Gemessen am
# 24.11.2026 im Testprojekt (tools/vm/chirp_fachwort/cfw_messen.py, Bericht BERICHT-CHIRP-FACHWORTLISTE-N1.md).
# kaiscribe-live-anzeige-eu-n1: Live-Anzeige (Speech v1) nur über den EU-Endpunkt. Laut Google-Doku (speech-to-text/
# docs/v1/endpoints) bleiben die Daten nur beim regionalen Endpunkt in Europa, ohne Funktionsänderung der API.
# Web-App: web_app/src/stt.ts (gleicher Host). Nie auf den globalen Host zurück (Patientendaten nur EU).
LIVE_API_ENDPOINT = "eu-speech.googleapis.com"


def live_client_options():
    """client_options für speech.SpeechClient (Live-Anzeige) → EU-Endpunkt. ClientOptions aus google.api_core (kommt
    mit google-cloud-speech); ohne die Bibliothek (Tests) das gleichwertige dict, das der Client ebenso annimmt."""
    try:
        from google.api_core.client_options import ClientOptions
        return ClientOptions(api_endpoint=LIVE_API_ENDPOINT)
    except Exception:
        return {"api_endpoint": LIVE_API_ENDPOINT}


def client_host(client):
    """Host, den ein Google-Client tatsächlich anspricht (für die [INIT]-Zeile als Beleg); None, wenn unbekannt."""
    for weg in (lambda c: c.api_endpoint, lambda c: c.transport._host, lambda c: c._transport._host):
        try:
            h = weg(client)
            if h:
                return str(h)
        except Exception:
            pass
    return None


CHIRP_BOOST = 10
CHIRP_SM_BOOST = 5


def chirp_sm_phrases():
    """chirp-fachwortliste-n1: Fachwortliste aus den SpeechMagic-Briefen (phrases.json → chirp_sm), ohne die schon
    kuratierten (Groß/Klein egal). chirp_3 nimmt bis 1.000 Phrasen (Google-Doku 24.11.2026)."""
    schon = set(p.lower() for p in chirp_phrases())
    return [p for p in _phrasen().get("chirp_sm", []) if p.lower() not in schon]


def chirp_phrase_sets(sm=False):
    """PhraseSets für chirp_3: kuratiert (Boost 10), mit sm=True zusätzlich die SpeechMagic-Liste (eigener Boost)."""
    sets = [{"inlinePhraseSet": {"phrases": [{"value": p, "boost": CHIRP_BOOST} for p in chirp_phrases()]}}]
    if sm:
        sets.append({"inlinePhraseSet": {"phrases": [{"value": p, "boost": CHIRP_SM_BOOST} for p in chirp_sm_phrases()]}})
    fall = fall_begriffe()
    if fall:
        sets.append({"inlinePhraseSet": {"phrases": [{"value": p, "boost": CHIRP_BOOST} for p in fall]}})
    return sets


def chirp3_request(token, loc, wav_b64, timeout=60, urlopen=None, sm=False):
    """Ein chirp_3-Request (≤ 60 s Audio). urlopen ist für Tests austauschbar. sm=True: + SpeechMagic-Fachwortliste."""
    urlopen = urlopen or urllib.request.urlopen
    host = 'speech' if loc == 'global' else loc + '-speech'
    url = (f"https://{host}.googleapis.com/v2/projects/rakscribe/"
           f"locations/{loc}/recognizers/_:recognize")
    cfg = {"languageCodes": ["de-DE"], "model": "chirp_3",
           "autoDecodingConfig": {},
           "features": {"enableAutomaticPunctuation": True},
           "adaptation": {"phraseSets": chirp_phrase_sets(sm)}}
    body = json.dumps({"config": cfg, "content": wav_b64}).encode()
    req = urllib.request.Request(url, data=body, headers={
        "Authorization": "Bearer " + token,
        "Content-Type": "application/json"})
    with urlopen(req, timeout=timeout) as resp:
        j = json.loads(resp.read())
    return transkript_aus(j)


def transkript_aus(j):
    """v3.16.8 (Peter 19.10., Diktat 20261019019, Mammo-Maske): chirp_3 liefert für stille oder unverständliche Stücke
    Ergebnisse OHNE „transcript“ (nur languageCode/resultEndOffset) bzw. ohne „alternatives“ — das warf KeyError
    'transcript' und die Feld-Erkennung fiel aus. Solche Stücke zählen als leer; nur echte Texte werden verbunden."""
    teile = []
    for res in (j or {}).get("results") or []:
        alts = (res or {}).get("alternatives") or []
        t = (alts[0] or {}).get("transcript") if alts and isinstance(alts[0], dict) else None
        if isinstance(t, str) and t.strip():
            teile.append(t.strip())
    return " ".join(teile)


def stitch_overlaps(a, b, window=14):
    """Segment-Texte zusammenfügen: gleiche Wörter am Ende von a / Anfang von b (≥ 80 %) nur einmal."""
    aw, bw = a.split(), b.split()
    best = 0
    for L in range(min(window, len(aw), len(bw)), 0, -1):
        tail = [w.lower().strip('.,:;') for w in aw[-L:]]
        head = [w.lower().strip('.,:;') for w in bw[:L]]
        if sum(1 for x, y in zip(tail, head) if x == y) >= max(1, int(L * 0.8)):  # v3.3.2: ohne max(1,…) galt L=1 immer als Treffer
            best = L
            break
    return (a + " " + " ".join(bw[best:])) if best else (a + " " + b)


def wav_b64(pcm_int16, samplerate):
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(samplerate)
        wf.writeframes(pcm_int16.tobytes())
    return base64.b64encode(buf.getvalue()).decode()


# kaiscribe-sonnet-n2: Zähler für die an Chirp geschickten Audiosekunden (nutzung.Zaehler.stt), von der EXE gesetzt
ZAEHLER = None
# chirp-fachwortliste-n1: von der EXE gesetzt – () → True, wenn für den Befunder dieses Diktats die SpeechMagic-
# Fachwortliste an ist (config.ini CHIRP_SM). None/Fehler → aus (nur die 85 kuratierten Phrasen, wie bisher).
SM_AKTIV = None
# kaiscribe-nerven-regeln-0101-n1: von der EXE gesetzt – () → Begriffe nur für den offenen Fall (Nervensonographie bei rg); None/Fehler → keine
FALL_BEGRIFFE = None
# kaiscribe-stt-tagesdeckel-n1: harter Tagesdeckel + Schleifenbremse (stt_deckel.Deckel), von der EXE gesetzt
DECKEL = None
# kaiscribe-transcribe1-umstellung-n1: von der EXE gesetzt – DAUER(art, dauer_s, audio_s, ok) → nutzung.stt_aufruf;
# T1_WAHL() → (art, info) für das Diktat („chirp“ | „transcribe1“, Befunder + Ort aus der Schalter-Datei);
# T1_TOKEN() → Bearer des eigenen Dienstkontos (nur Vertex-AI-Nutzer, Praxis-Projekt) oder None; LOG(text) → Protokoll.
DAUER = None
LETZTE_ART = None     # „chirp“ | „transcribe1“ | „rueckfall“ des letzten Endtext-Aufrufs (Lauf-Datei „stt_art“)
T1_WAHL = None
T1_TOKEN = None
LOG = None
_SPERRE = threading.local()


def letzte_sperre():
    """„grenze“ | „schleife“, wenn der letzte chirp3_worker-Aufruf in DIESEM Thread vom Deckel gestoppt wurde, sonst None."""
    return getattr(_SPERRE, "grund", None)


def _deckel_vorher(pcm=None):
    if DECKEL is None:
        return None
    try:
        return DECKEL.vorher(pcm)
    except Exception:
        return None


def fall_begriffe():
    try:
        return [str(x) for x in FALL_BEGRIFFE() or []][:20] if FALL_BEGRIFFE is not None else []
    except Exception:
        return []


def sm_aktiv():
    try:
        return bool(SM_AKTIV()) if SM_AKTIV is not None else False
    except Exception:
        return False


def _buchen(sekunden, art="chirp"):
    if ZAEHLER is not None:
        try:
            if art == "chirp":
                ZAEHLER(sekunden)               # alte Zähler/Attrappen mit einem Argument bleiben gültig
            else:
                ZAEHLER(sekunden, art)
        except Exception:
            pass
    if DECKEL is not None:          # tagesdeckel-n1: auch Fehlversuche/Wiederholungen zählen
        try:
            DECKEL.buchen(sekunden, art)
        except Exception:
            pass


def _dauer_buchen(art, dauer_s, audio_s, ok):
    """transcribe1-umstellung-n1: Wartezeit je Endtext-Aufruf (Sekunden Wanduhr) je Art → nutzung.stt_aufruf."""
    if DAUER is not None:
        try:
            DAUER(art, dauer_s, audio_s, ok)
        except Exception:
            pass


def chirp3_worker(pcm_int16, samplerate, loc, token, request=None, sm=None):
    """Komplettes Diktat (int16-Array) → Text. 50-s-Segmente mit 4 s Rückhören (chirp_3: max. 60 s je Request).
    sm=None → Schalter SM_AKTIV der EXE; nur bei an bekommt request das Argument sm=True (alte Attrappen bleiben gültig)."""
    request = request or chirp3_request
    _SPERRE.grund = _deckel_vorher(pcm_int16)        # tagesdeckel-n1: Schleifenbremse + Tagesgrenze vor dem Diktat
    if _SPERRE.grund:
        return None
    return _chirp_lauf(pcm_int16, samplerate, loc, token, request, sm)


def _chirp_lauf(pcm_int16, samplerate, loc, token, request, sm):
    sm = sm_aktiv() if sm is None else bool(sm)
    t0 = time.monotonic()
    if sm:
        txt = _segmentiert(pcm_int16, samplerate, 50, 4, lambda b64: request(token, loc, b64, sm=True), "chirp")
    else:
        txt = _segmentiert(pcm_int16, samplerate, 50, 4, lambda b64: request(token, loc, b64), "chirp")
    _dauer_buchen("chirp", time.monotonic() - t0, len(pcm_int16) / float(samplerate), txt is not None)
    return txt


def _segmentiert(pcm_int16, samplerate, seg_s, ov_s, senden, art):
    """Segment-Schleife (chirp_3: 50 s + 4 s Rückhören; transcribe1: ganz bis T1_GANZ_S, sonst T1_SEG_S + 4 s),
    Überlappung per stitch_overlaps. senden(b64) → Text | None. Deckel je weiterem Stück wie bisher."""
    SEG = int(seg_s * samplerate)
    OV = int(ov_s * samplerate)
    texts = []
    start = 0
    while start < len(pcm_int16):
        end = min(start + SEG, len(pcm_int16))
        if start > 0:
            _SPERRE.grund = _deckel_vorher()          # tagesdeckel-n1: Grenze auch mitten in einem langen Diktat
            if _SPERRE.grund:
                return None
        b64 = wav_b64(pcm_int16[start:end], samplerate)
        try:
            txt = senden(b64)
        finally:
            _buchen((end - start) / float(samplerate), art)   # auch ein leeres/fehlgeschlagenes Stück hat Google bekommen
        if txt is None:
            return None
        texts.append(txt)
        if end >= len(pcm_int16):
            break
        start = end - OV
    full = texts[0]
    for nxt in texts[1:]:
        full = stitch_overlaps(full, nxt)
    return full


# ───────────────── kaiscribe-transcribe1-umstellung-n1 (Peter 14.12.2026): Endtext per Schalter mit Transcribe 1 ─────────────────
# Peters ausdrücklicher Wunsch hebt „Google Cloud nur Chirp“ NUR für die Endtext-Spracherkennung auf. Live-Anzeige
# (Streaming v1) bleibt unverändert. Modell gemini-transcribe-1, Vertex Multi-Region eu, Praxis-Projekt rakscribe (nie
# das Testprojekt), Modus VERBATIM (nie SMART), de-DE, customVocabulary = phrases.json „transcribe1“ (max. 1000).
# Fehler, Frist > T1_FRIST_S oder leerer Text → sofort chirp_3 für dieses Diktat (Zeile „[STT] transcribe1→chirp Grund …“).
# Schalter: Datei X:\KaiScribe\Daten\spracherkennung.json (config.ini STT_DATEI), je Befunder „chirp“ | „transcribe1“,
# fehlt/unlesbar → chirp. Gelesen höchstens alle 30 s → „Chirp zurück“ wirkt ohne neue EXE beim nächsten Diktat.
T1_MODELL = "gemini-transcribe-1"
T1_PROJEKT = "rakscribe"          # Praxis-Projekt (Chirp-Vertrag); Patientenaudio nie ins Testprojekt rakscribe-test
T1_ORT = "eu"
T1_FRIST_S = 20                   # je Anfrage; länger → Rückfall auf chirp_3
T1_WARTEN_S = 2                   # 5xx/Netz: EIN kurzer zweiter Versuch
T1_WARTEN_429_S = 10              # 429: Quote im Praxis-Projekt gemessen ≈ 4 Aufrufe/min (14.12.2026) → länger warten;
                                  # Gesamt-Wartezeit bleibt ≤ 15 s (ein zweiter Versuch, keine weiteren)
T1_QUOTE_PAUSE_S = 30             # nach einem endgültigen 429: so lange gleich chirp_3 (kein Warten ohne Aussicht)
T1_GANZ_S = 300                   # bis 5 min am Stück (16 kHz PCM ≈ 9,6 MB → base64 ≈ 12,8 MB < 20 MB Inline-Grenze)
T1_SEG_S = 240                    # längere Diktate: vorhandene Segmentierung mit 4-min-Stücken + 4 s Rückhören
T1_MAX_BEGRIFFE = 1000
WAHL_CHIRP, WAHL_T1 = "chirp", "transcribe1"
_QUOTE = {"bis": -1.0}


def t1_vokabel():
    """Spezialwortliste für Transcribe 1 (phrases.json → transcribe1; fehlt sie: die chirp-Liste), dedupliziert, ≤ 1000."""
    ph = _phrasen()
    liste = fall_begriffe() + list(ph.get("transcribe1") or ph["chirp"])
    return list(dict.fromkeys(p for p in liste if isinstance(p, str) and p.strip()))[:T1_MAX_BEGRIFFE]


def t1_url(ort=None, projekt=None):
    ort = (ort or T1_ORT).strip()
    host = "aiplatform.googleapis.com" if ort == "global" else f"aiplatform.{ort}.rep.googleapis.com"
    return (f"https://{host}/v1/projects/{projekt or T1_PROJEKT}/locations/{ort}/publishers/google/models/"
            f"{T1_MODELL}:generateContent")


class T1Fehler(Exception):
    """Grund ohne Text/Zahlen aus dem Diktat (geht ins Protokoll)."""


def t1_request(token, ort, wav_b64_text, timeout=None, urlopen=None, vokabel=None, warten=None):
    """Ein Transcribe-1-Aufruf → Text. 429/5xx/Netz: genau ein zweiter Versuch nach T1_WARTEN_S, wenn danach noch Zeit
    bis 15 s ist. Jeder andere Fehler → T1Fehler(Grund)."""
    urlopen = urlopen or urllib.request.urlopen
    warten = warten or time.sleep
    timeout = T1_FRIST_S if timeout is None else timeout
    cfg = {"languageCodes": ["de-DE"], "mode": "VERBATIM"}
    vok = t1_vokabel() if vokabel is None else vokabel
    if vok:
        cfg["customVocabulary"] = list(vok)[:T1_MAX_BEGRIFFE]
    body = json.dumps({"contents": [{"role": "user", "parts": [{"inlineData": {"mimeType": "audio/wav",
                       "data": wav_b64_text}}]}],
                       "generationConfig": {"audioTranscriptionConfig": cfg}}).encode()
    for versuch in (1, 2):
        req = urllib.request.Request(t1_url(ort), data=body, method="POST", headers={
            "Authorization": "Bearer " + token, "Content-Type": "application/json"})
        try:
            with urlopen(req, timeout=timeout) as resp:
                d = json.loads(resp.read())
        except urllib.error.HTTPError as e:
            if versuch == 1 and (e.code == 429 or e.code >= 500):
                warten(T1_WARTEN_429_S if e.code == 429 else T1_WARTEN_S)
                continue
            raise T1Fehler(f"HTTP {e.code}")
        except (TimeoutError, OSError) as e:      # URLError ist ein OSError; socket.timeout = TimeoutError
            grund = "Frist" if "timed out" in str(e).lower() or isinstance(e, TimeoutError) else "Netz"
            if grund == "Netz" and versuch == 1:
                warten(T1_WARTEN_S)
                continue
            raise T1Fehler(grund)
        except ValueError:
            raise T1Fehler("Antwort unlesbar")
        cands = (d or {}).get("candidates") or []
        parts = ((cands[0] or {}).get("content") or {}).get("parts") or [] if cands else []
        return "".join(x.get("text", "") for x in parts if isinstance(x, dict) and not x.get("thought")).strip()
    raise T1Fehler("Versuche")


def _log(text):
    if LOG is not None:
        try:
            LOG(text)
        except Exception:
            pass


def endtext_wahl():
    """(art, info) für das aktuelle Diktat – Schalter der EXE (T1_WAHL); jeder Fehler → chirp."""
    try:
        if T1_WAHL is None:
            return WAHL_CHIRP, {}
        art, info = T1_WAHL()
        return (WAHL_T1 if art == WAHL_T1 else WAHL_CHIRP), (info or {})
    except Exception:
        return WAHL_CHIRP, {}


def transcribe1_worker(pcm_int16, samplerate, ort=None, token=None, request=None):
    """Diktat → Text mit Transcribe 1 (bis T1_GANZ_S am Stück, sonst Segmente). Wirft T1Fehler, nie None-still."""
    request = request or t1_request
    sek = len(pcm_int16) / float(samplerate)
    if sek <= T1_GANZ_S:
        seg_s, ov_s = sek + 1, 0
    else:
        seg_s, ov_s = T1_SEG_S, 4
    fehler = []

    def senden(b64):
        try:
            return request(token, ort or T1_ORT, b64)
        except T1Fehler as e:
            fehler.append(str(e))
            return None
    txt = _segmentiert(pcm_int16, samplerate, seg_s, ov_s, senden, WAHL_T1)
    if txt is None:
        raise T1Fehler(fehler[0] if fehler else "kein Text")
    return txt


def satzzeichen_woerter(txt):
    """kaiscribe-t1-punkt-n1 (Peter 15.12.2026): EINE Stelle direkt nach der Spracherkennung – Transcribe 1 VERBATIM
    schreibt gesprochene Satzzeichen als nacktes Wort („… Skoliose Punkt“) → „.“, ebenso „Doppelpunkt“, „Semikolon“,
    „Fragezeichen“, „Komma“ (nie Teilwörter, nie „am Punkt“/„Punkt 3“, nie eine Zahl zerstören). Gilt für jeden Endtext
    (Transcribe 1, Rückfall chirp_3, chirp_3 per Schalter); Chirp-Marken „{Punkt}“ bleiben wie bisher (stt_satzzeichen)."""
    if not txt:
        return txt
    try:
        import befund_regeln as _br
        return _br.stt_woerter(txt)
    except Exception:  # noqa: BLE001 – nie ein Diktat an der Umwandlung scheitern lassen
        return txt


def endtext_worker(pcm_int16, samplerate, loc, token, request=None, sm=None, t1_request_fn=None):
    """kaiscribe-transcribe1-umstellung-n1: Endtext-Erkennung je Schalter. Gleiche Schnittstelle wie chirp3_worker
    (Text | None; token = chirp-Token). Bei „transcribe1“: eigener Token (T1_TOKEN), Rückfall auf chirp_3 bei Fehler,
    Frist oder leerem Text – mit Protokollzeile, ohne Meldung an den Arzt. Deckel (Tagesgrenze/Schleife) gilt für beide.
    kaiscribe-t1-punkt-n1: Ergebnis immer durch satzzeichen_woerter."""
    return satzzeichen_woerter(_endtext_roh(pcm_int16, samplerate, loc, token, request, sm, t1_request_fn))


def _endtext_roh(pcm_int16, samplerate, loc, token, request=None, sm=None, t1_request_fn=None):
    global LETZTE_ART
    art, info = endtext_wahl()
    LETZTE_ART = art
    if art != WAHL_T1:
        return chirp3_worker(pcm_int16, samplerate, loc, token, request=request, sm=sm)
    if time.monotonic() < _QUOTE["bis"]:      # eben erst Quote erschöpft → nicht wieder 10 s warten
        LETZTE_ART = "rueckfall"
        _log("[STT] transcribe1→chirp Grund Quote (Pause nach 429)")
        _dauer_buchen("rueckfall", 0.0, len(pcm_int16) / float(samplerate), False)
        return chirp3_worker(pcm_int16, samplerate, loc, token, request=request, sm=sm)
    _SPERRE.grund = _deckel_vorher(pcm_int16)
    if _SPERRE.grund:
        return None
    t0 = time.monotonic()
    audio_s = len(pcm_int16) / float(samplerate)
    grund = None
    txt = None
    try:
        t1_tok = T1_TOKEN() if T1_TOKEN is not None else None
        if not t1_tok:
            grund = "kein Token"
        else:
            txt = transcribe1_worker(pcm_int16, samplerate, info.get("ort") or T1_ORT, t1_tok, request=t1_request_fn)
            if not (txt and txt.strip()):
                grund = "leerer Text"
    except T1Fehler as e:
        grund = str(e) or "Fehler"
        if grund == "HTTP 429":
            _QUOTE["bis"] = time.monotonic() + T1_QUOTE_PAUSE_S
    except Exception as e:  # noqa: BLE001 – nie ein Diktat hängen lassen
        grund = type(e).__name__
    dauer = time.monotonic() - t0
    _dauer_buchen(WAHL_T1, dauer, audio_s, grund is None)
    if grund is None:
        _log(f"[STT] transcribe1 ok ({audio_s:.0f} s Audio, {dauer:.1f} s, {len(txt.strip())} Zeichen"
             f"{', ' + info['befunder'] if info.get('befunder') else ''})")
        return txt.strip()
    LETZTE_ART = "rueckfall"
    _log(f"[STT] transcribe1→chirp Grund {grund} ({audio_s:.0f} s Audio, nach {dauer:.1f} s)")
    if DAUER is not None:
        try:
            DAUER("rueckfall", 0.0, audio_s, False)
        except Exception:
            pass
    # Rückfall: chirp_3 wie bisher; Deckel nur noch Tagesgrenze (die Schleifenbremse hat dieses Diktat schon gezählt).
    return _chirp_rueckfall(pcm_int16, samplerate, loc, token, request, sm)


def _chirp_rueckfall(pcm_int16, samplerate, loc, token, request, sm):
    request = request or chirp3_request
    _SPERRE.grund = _deckel_vorher()                 # nur Tagesgrenze (Schleife wurde für dieses Diktat schon gezählt)
    if _SPERRE.grund:
        return None
    if not token:
        return None
    return _chirp_lauf(pcm_int16, samplerate, loc, token, request, sm)


STT_DATEI_STANDARD = "X:\\KaiScribe\\Daten\\spracherkennung.json"
_WAHL_AUS = ("", "aus", "-", "0", "nein", "off")


def wahl_fuer(d, kuerzel):
    """{"befunder": {"kp": "transcribe1", "rg": "chirp"}} → „transcribe1“ nur bei ausdrücklichem Eintrag, sonst „chirp“.
    Auch „t1“ zählt; Groß/Klein egal. Ohne Kürzel (kein CAS-Auftrag) → chirp."""
    k = str(kuerzel or "").strip().lower()
    if not k or not isinstance(d, dict) or not isinstance(d.get("befunder"), dict):
        return WAHL_CHIRP
    b = {str(x).strip().lower(): v for x, v in d["befunder"].items()}
    v = str(b.get(k, "") or "").strip().lower()
    return WAHL_T1 if v in ("transcribe1", "t1", "transcribe-1", "gemini-transcribe-1") else WAHL_CHIRP


class WahlSchalter:
    """Schalter-Datei auf X: (wie lektor.json): gelesen höchstens alle LESE_S Sekunden, jeder Fehler → chirp."""
    LESE_S = 30

    def __init__(self, pfad, jetzt=time.monotonic, x_pfad=None):
        self.pfad, self.jetzt, self._x_pfad = pfad, jetzt, x_pfad
        self._stand, self._zeit = None, -1e9

    def _lesen(self):
        p = str(self.pfad or "").strip().strip('"')
        if p.lower() in _WAHL_AUS:
            return {}
        if self._x_pfad:
            p = self._x_pfad(p)
        try:
            with open(p, encoding="utf-8-sig") as f:
                d = json.load(f)
            return d if isinstance(d, dict) else {}
        except (OSError, ValueError):
            return {}

    def stand(self):
        t = self.jetzt()
        if self._stand is None or t - self._zeit >= self.LESE_S:
            self._stand, self._zeit = self._lesen(), t
        return self._stand

    def wahl(self, kuerzel):
        """→ (art, info) mit info = {"befunder", "ort"} (ort nur, wenn in der Datei gesetzt – für die Abnahme)."""
        d = self.stand()
        art = wahl_fuer(d, kuerzel)
        info = {"befunder": str(kuerzel or "").strip().lower()}
        ort = d.get("ort") if isinstance(d, dict) else None
        if isinstance(ort, str) and ort.strip():
            info["ort"] = ort.strip()
        return art, info
