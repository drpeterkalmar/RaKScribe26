#!/usr/bin/env python3
"""tools/stt_corti/stt_drei_ab.py — Corti (EU) und ElevenLabs Scribe v2 Medical gegen chirp_3/Voxtral messen
(Peter 08.12.2026: „mach dich schlau und teste danach“). KEIN Umbau von KaiScribe.

Regeln
- Google-Kosten 0: chirp_3 nur aus Altwerten (docs/benchmarks/stt_mistral/chirp3_basis_20261004.json).
- NUR Material ohne Patientenbezug: web_app/public/*.ogg (Sprachnachricht-Diktate) + synthetische Befundtexte
  (SYN aus voxtral_ab.py, gesprochen von edge-tts de-AT/de-DE). Echte Praxisdiktate erst nach Peters Freigabe + AVV.
- Wertung (WER, Fachwort, Zahlen, Verneinung, Seite) = identisch voxtral_ab.bewerte.
- Schlüssel: ~/.hermes/secrets/corti_stt.env (CORTI_*), ElevenLabs ELEVENLABS_API_KEY bzw. ~/.hermes/secrets/elevenlabs_stt.env,
  Mistral über Vaultwarden (voxtral_ab.schluessel). Werte werden nie ausgegeben.

Aufruf (scratch-venv mit edge-tts + requests):
  python tools/stt_corti/stt_drei_ab.py --anbieter corti,voxtral [--laeufe 1] [--varianten ohne,chirp85]
"""
import argparse, asyncio, datetime, json, os, pathlib, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "stt_mistral"))
import voxtral_ab as V  # noqa: E402
import requests  # noqa: E402

OUT = ROOT / "docs" / "benchmarks" / "stt_corti"
SCR = pathlib.Path(os.environ.get("TMPDIR", str(pathlib.Path.home() / ".hermes/cache/scratch"))) / "stt_drei_ab"
STIMMEN = ["de-AT-IngridNeural", "de-AT-JonasNeural", "de-DE-KatjaNeural"]
PREIS_USD_MIN = {"corti": 0.0065, "elevenlabs": 0.25 / 60, "voxtral": 0.004, "transcribe1": 0.0032}
DECKEL_USD = {"corti": 0.90, "elevenlabs": 1.00, "voxtral": 1.00, "transcribe1": 1.00}  # Corti-Startguthaben 1 $, Rest Puffer


def env_datei(name):
    p = pathlib.Path.home() / ".hermes" / "secrets" / name
    d = {}
    if p.exists():
        for z in p.read_text().splitlines():
            if "=" in z and not z.strip().startswith("#"):
                k, v = z.split("=", 1)
                d[k.strip()] = v.strip().strip('"').strip("'")
    return d


# ─── Corti ────────────────────────────────────────────────────────────────────────────────────────────────────────────
class Corti:
    def __init__(self):
        e = env_datei("corti_stt.env")
        self.cid, self.sec = e["CORTI_CLIENT_ID"], e["CORTI_CLIENT_SECRET"]
        self.ten, self.reg = e.get("CORTI_TENANT_NAME", "base"), e.get("CORTI_ENVIRONMENT", "eu")
        self.api = f"https://api.{self.reg}.corti.app/v2"
        self._tok, self._bis = None, 0

    def token(self):
        if time.time() < self._bis - 30:
            return self._tok
        r = requests.post(f"https://auth.{self.reg}.corti.app/realms/{self.ten}/protocol/openid-connect/token",
                          data={"grant_type": "client_credentials", "client_id": self.cid,
                                "client_secret": self.sec, "scope": "openid"}, timeout=30)
        r.raise_for_status()
        d = r.json()
        self._tok, self._bis = d["access_token"], time.time() + d.get("expires_in", 300)
        return self._tok

    def h(self):
        return {"Authorization": f"Bearer {self.token()}", "Tenant-Name": self.ten}

    def __call__(self, pfad, bias):
        t0 = time.time()
        r = requests.post(f"{self.api}/interactions", headers=self.h(), timeout=30,
                          json={"encounter": {"identifier": f"stt-test-{int(t0)}", "status": "planned",
                                              "type": "first_consultation"}})
        r.raise_for_status()
        iid = r.json()["interactionId"]
        try:
            r = requests.post(f"{self.api}/interactions/{iid}/recordings/", data=pfad.read_bytes(), timeout=120,
                              headers={**self.h(), "Content-Type": "application/octet-stream"})
            r.raise_for_status()
            rec = r.json()["recordingId"]
            body = {"recordingId": rec, "primaryLanguage": "de", "spokenPunctuation": False}
            if bias:
                body["keyterms"] = {"terms": [{"term": b[:50]} for b in bias if len(b.split()) <= 5][:1000]}
            r = requests.post(f"{self.api}/interactions/{iid}/transcripts/", headers=self.h(), json=body, timeout=180)
            if r.status_code >= 400:
                raise RuntimeError(f"HTTP {r.status_code}: {r.text[:300]}")
            d = r.json()
            tid = d.get("id") or d.get("transcriptId")
            for _ in range(60):  # asynchron weiterlaufend → abfragen
                st = (d.get("metadata") or {}).get("status") or d.get("status")
                if d.get("transcripts") or st in ("completed", None):
                    break
                time.sleep(2)
                d = requests.get(f"{self.api}/interactions/{iid}/transcripts/{tid}", headers=self.h(), timeout=30).json()
            txt = " ".join(s.get("text", "") for s in d.get("transcripts") or []).strip()
            return txt, round(time.time() - t0, 2)
        finally:
            requests.delete(f"{self.api}/interactions/{iid}", headers=self.h(), timeout=30)  # nichts liegen lassen


# ─── ElevenLabs ───────────────────────────────────────────────────────────────────────────────────────────────────────
class Eleven:
    def __init__(self, modell="scribe_v2_medical"):
        self.key = os.environ.get("ELEVENLABS_API_KEY") or env_datei("elevenlabs_stt.env")["ELEVENLABS_API_KEY"]
        self.modell = modell

    def __call__(self, pfad, bias):
        felder = [("model_id", self.modell), ("language_code", "de"), ("tag_audio_events", "false"),
                  ("timestamps_granularity", "none")]
        if bias:
            felder.append(("keyterms", json.dumps([b for b in bias if len(b.split()) <= 5][:1000], ensure_ascii=False)))
        t0 = time.time()
        r = requests.post("https://api.elevenlabs.io/v1/speech-to-text", headers={"xi-api-key": self.key},
                          data=felder, files={"file": (pfad.name, pfad.read_bytes(), "audio/wav")}, timeout=180)
        if r.status_code >= 400:
            raise RuntimeError(f"HTTP {r.status_code}: {r.text[:300]}")
        return r.json().get("text", "").strip(), round(time.time() - t0, 2)


class Voxtral:
    def __init__(self):
        self.key = V.schluessel()

    def __call__(self, pfad, bias):
        # Mistral context_bias: nur Einzelwörter ohne Leer-/Kommazeichen (HTTP 400 Code 3051) → Phrasen zerlegen
        woerter = list(dict.fromkeys(w.strip(".,;:()") for p in bias for w in p.split() if len(w.strip(".,;:()")) > 3))
        txt, dt, _ = V.voxtral(pfad, woerter[:V.BIAS_MAX], self.key)
        return txt, dt


# ─── Gemini Transcribe 1 (Vertex, Multi-Region eu, Testprojekt rakscribe-test) — Peter 13.12.2026: „ja“ ─────────────
class Transcribe1:
    """gemini-transcribe-1, VERBATIM (wörtlich, kein SMART), de-DE, custom_vocabulary ≤ 1000 Begriffe.
    Läuft nur über tools/testkosten.py (Testprojekt-Dienstkonto, Kostenbuch, Grenze je Job)."""
    def __init__(self, modell="gemini-transcribe-1", ort="eu"):
        sys.path.insert(0, str(ROOT / "tools"))
        import testkosten
        self.tk, self.modell, self.ort = testkosten, modell, ort

    def __call__(self, pfad, bias):
        import base64
        cfg = {"languageCodes": ["de-DE"], "mode": "VERBATIM"}
        if bias:
            cfg["customVocabulary"] = list(dict.fromkeys(bias))[:1000]
        body = {"contents": [{"role": "user", "parts": [{"inlineData": {"mimeType": "audio/wav",
                 "data": base64.b64encode(pfad.read_bytes()).decode()}}]}],
                "generationConfig": {"audioTranscriptionConfig": cfg}}
        for versuch in range(6):   # 429 (Quote des neuen Modells im Testprojekt) → warten, nicht auslassen
            self.tk.vorab(0.02)
            t0 = time.time()
            r = requests.post(self.tk.modell_url(self.modell, self.ort), json=body, timeout=180,
                              headers={"Authorization": "Bearer " + self.tk.bearer()})
            if r.status_code != 429:
                break
            time.sleep(15 * (versuch + 1))
        if r.status_code >= 400:
            raise RuntimeError(f"HTTP {r.status_code}: {r.text[:300]}")
        d = r.json()
        self.tk.buche_vertex(self.modell, self.ort, d)
        parts = d["candidates"][0]["content"]["parts"]
        return "".join(x.get("text", "") for x in parts if not x.get("thought")).strip(), round(time.time() - t0, 2)


# ─── Material ─────────────────────────────────────────────────────────────────────────────────────────────────────────
async def _tts(text, stimme, ziel):
    import edge_tts
    await edge_tts.Communicate(text, stimme, rate="+5%").save(str(ziel))


def material():
    SCR.mkdir(parents=True, exist_ok=True)
    m = []
    for f in sorted(V.PUB.glob("*.ogg")):
        m.append((f.name, V.als_wav(f, SCR / (f.stem + ".wav")), V.REF.get(f.name), "public"))
    for i, (k, txt) in enumerate(sorted(V.SYN.items())):
        w = SCR / f"{k}.wav"
        if not w.exists():
            mp3 = SCR / f"{k}.mp3"
            asyncio.run(_tts(txt, STIMMEN[i % len(STIMMEN)], mp3))
            V.als_wav(mp3, w)
        m.append((k, w, txt, "synthetik"))
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--anbieter", default="corti")
    ap.add_argument("--varianten", default="ohne,chirp85,chirp+sm")
    ap.add_argument("--laeufe", type=int, default=1)
    ap.add_argument("--nur", help="Dateinamen-Teil")
    a = ap.parse_args()
    varianten_alle, fachliste = V.listen()
    varianten = {k: v for k, v in varianten_alle.items() if k in a.varianten.split(",")}
    # Fachwortliste: volle chirp+sm-Liste darf bei Corti/ElevenLabs bis 1000 lang sein
    if "chirp+sm" in varianten:
        ph = json.loads((ROOT / "phrases.json").read_text(encoding="utf-8"))
        varianten["chirp+sm"] = ph["chirp"] + [p for p in ph["chirp_sm"] if p not in ph["chirp"]]
    erkenner = {"corti": Corti, "elevenlabs": Eleven, "voxtral": Voxtral, "transcribe1": Transcribe1}
    OUT.mkdir(parents=True, exist_ok=True)
    stempel = datetime.datetime.now().strftime("%Y%m%d-%H%M")
    mat = [x for x in material() if not a.nur or a.nur in x[0]]
    zeilen, usd = [], {}
    for an in a.anbieter.split(","):
        er = erkenner[an]()
        for name, wav, ref, art in mat:
            mi = V.dauer_min(wav)
            for v, bias in varianten.items():
                if an == "voxtral" and v == "chirp+sm":
                    bias = bias[:V.BIAS_MAX]
                for lauf in range(a.laeufe):
                    kosten = mi * PREIS_USD_MIN[an]
                    if usd.get(an, 0) + kosten > DECKEL_USD[an]:
                        print(f"Deckel {an} erreicht", file=sys.stderr); break
                    try:
                        txt, dt = er(wav, bias)
                    except Exception as e:  # noqa: BLE001
                        print(f"FEHLER {an} {name} {v}: {str(e)[:300]}", file=sys.stderr)
                        txt, dt = None, None
                    usd[an] = usd.get(an, 0) + kosten
                    if txt is None:
                        continue
                    zeilen.append({"variante": f"{an} {v}", "anbieter": an, "art": art, "datei": name, "lauf": lauf,
                                   "dt": dt, "min": mi, "txt": txt, **V.bewerte(name, ref, txt, fachliste)})
    chirp = V.chirp_basis(fachliste)
    pub = {r["file"] for r in json.loads(V.BASIS.read_text(encoding="utf-8"))["laeufe"]}
    vgl = V.zusammenfassen(chirp + [z for z in zeilen if z["datei"] in pub])
    syn = V.zusammenfassen([z for z in zeilen if z["datei"] not in pub])
    ziel = OUT / f"drei_{a.anbieter.replace(',', '+')}_{stempel}.json"
    ziel.write_text(json.dumps({"zeilen": zeilen, "vergleich_public": vgl, "synthetik": syn, "usd": usd},
                               ensure_ascii=False, indent=1), encoding="utf-8")
    print("## 6 Sprachnachricht-Diktate (chirp_3 = Altwerte)\n" + V.tabelle(vgl))
    print("\n## Synthetik edge-tts (kein chirp-Altwert)\n" + V.tabelle(syn))
    print("usd", {k: round(v, 3) for k, v in usd.items()}, "→", ziel.relative_to(ROOT))


if __name__ == "__main__":
    main()
