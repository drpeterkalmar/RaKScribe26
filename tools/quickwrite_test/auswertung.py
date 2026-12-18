#!/usr/bin/env python3
"""Quick-Write-Vergleich (Peter 18.12.2026: „Soll ich den Test vorbereiten?“ – „Ja“).

Eingabe: JSON aus quickwrite_test.html (20 ERFUNDENE Befundsätze, keine Patientendaten): je Satz Soll-Text,
Quick-Write-Text (Claude Desktop, Glättung aus) und die gleichzeitig im Browser mitgeschnittene Tonaufnahme.
Dieselbe Aufnahme geht hier an Transcribe 1 (KaiScribe-Endtext kp) und chirp_3 (Rückfall, beide Fachwortlisten)
im Praxis-Projekt rakscribe, Region EU – genau wie KaiScribe (source_code/stt.py, gleiche Funktionen).
Ausgabe: Fehlerquote (Wortfehler / Soll-Wörter), Fachwörter, Zahlen, Seite – je Erkenner, plus Abweichungsliste.

  python3 auswertung.py quickwrite_test_XXXX.json [--ohne-google]   (--ohne-google: nur Quick Write gegen Soll)
"""
import argparse
import base64
import json
import pathlib
import subprocess
import sys
import tempfile

HIER = pathlib.Path(__file__).resolve().parent
ROOT = HIER.parents[1]
sys.path.insert(0, str(ROOT / "source_code"))
sys.path.insert(0, str(ROOT / "tools" / "transcribe1"))
import stt                       # noqa: E402  (nur stdlib; dieselben Aufrufe wie die EXE)
import t1_wertung as W           # noqa: E402

FFMPEG = "/home/hermes/.hermes/tools/ffmpeg-9.0.1-linux-x64/bin/ffmpeg"
QUELLEN = ("quickwrite", "transcribe1", "chirp")


def wav16k(audio_b64, mime):
    """WebM/Opus (o. ä.) aus dem Browser → 16-kHz-Mono-WAV (base64), wie KaiScribe sendet."""
    endung = "webm" if "webm" in (mime or "webm") else "ogg" if "ogg" in mime else "mp4"
    with tempfile.TemporaryDirectory() as t:
        ein, aus = pathlib.Path(t, "ein." + endung), pathlib.Path(t, "aus.wav")
        ein.write_bytes(base64.b64decode(audio_b64))
        r = subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", str(ein), "-ac", "1", "-ar", "16000",
                            "-sample_fmt", "s16", str(aus)], capture_output=True, text=True, timeout=120)
        if r.returncode:
            raise RuntimeError("ffmpeg: " + r.stderr[-200:])
        return base64.b64encode(aus.read_bytes()).decode()


def token():
    import mitlauf                # Dienstkonto des Praxis-Projekts (prüft project_id == rakscribe)
    return mitlauf.token()


def erkennen(saetze, ohne_google):
    tok = None if ohne_google else token()
    for s in saetze:
        s["transcribe1"] = s["chirp"] = ""
        if ohne_google or not s.get("audio"):
            continue
        b64 = wav16k(s["audio"], s.get("mime", ""))
        try:
            s["transcribe1"] = stt.t1_request(tok, "eu", b64, timeout=60)
        except Exception as e:  # noqa: BLE001
            s["transcribe1_fehler"] = str(e)[:120]
        try:
            s["chirp"] = stt.chirp3_request(tok, "eu", b64, sm=True)
        except Exception as e:  # noqa: BLE001
            s["chirp_fehler"] = str(e)[:120]


def auswerten(saetze):
    ph = json.loads((ROOT / "phrases.json").read_text(encoding="utf-8"))
    fach = W.liste_norm(ph["chirp"] + ph.get("chirp_sm", []))
    summe = {q: {"n": 0, "fehler": 0, "fw": [0, 0], "zahl": [0, 0], "seite_falsch": 0, "saetze": 0, "fehlerfrei": 0}
             for q in QUELLEN}
    abweichungen = []
    for s in saetze:
        if not s.get("quickwrite"):
            continue                      # Satz nicht diktiert → für alle drei weglassen (fairer Vergleich)
        ref = W.norm(s["soll"])
        zeile = {"nr": s["nr"], "soll": s["soll"]}
        for q in QUELLEN:
            if not s.get(q):
                continue
            k = W.bewerte(ref, s[q], fach)
            z = summe[q]
            z["n"] += k["n_ref"]; z["fehler"] += k["fehler"]; z["saetze"] += 1
            z["fehlerfrei"] += int(k["fehler"] == 0); z["seite_falsch"] += k["seite_falsch"]
            for a, b in (("fw", "fachwort"), ("zahl", "zahlen")):
                z[a][0] += k[b][0]; z[a][1] += k[b][1]
            if k["fehler"]:
                zeile[q] = s[q]
        if len(zeile) > 2:
            abweichungen.append(zeile)
    return summe, abweichungen


def bericht(summe, abweichungen):
    namen = {"quickwrite": "Quick Write", "transcribe1": "Transcribe 1 (KaiScribe)", "chirp": "Chirp (Rückfall)"}
    out = []
    for q in QUELLEN:
        z = summe[q]
        if not z["saetze"]:
            out.append(f"{namen[q]}: keine Daten")
            continue
        out.append(f"{namen[q]}: Fehlerquote {100 * z['fehler'] / max(z['n'], 1):.1f} % · fehlerfrei {z['fehlerfrei']}/"
                   f"{z['saetze']} Sätze · Fachwörter {z['fw'][0]}/{z['fw'][1]} · Zahlen {z['zahl'][0]}/{z['zahl'][1]}"
                   f" · Seite falsch {z['seite_falsch']}")
    out.append("")
    for a in abweichungen:
        out.append(f"{a['nr']}. Soll: {a['soll']}")
        for q in QUELLEN:
            if q in a:
                out.append(f"   {namen[q]}: {a[q]}")
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("datei")
    ap.add_argument("--ohne-google", action="store_true")
    a = ap.parse_args(argv)
    d = json.loads(pathlib.Path(a.datei).read_text(encoding="utf-8"))
    if d.get("art") != "quickwrite-test":
        raise SystemExit("keine Quick-Write-Testdatei")
    erkennen(d["saetze"], a.ohne_google)
    summe, abw = auswerten(d["saetze"])
    txt = bericht(summe, abw)
    ziel = pathlib.Path(a.datei).with_suffix(".ergebnis.json")
    for s in d["saetze"]:
        s.pop("audio", None)
    ziel.write_text(json.dumps({"summe": summe, "abweichungen": abw, "saetze": d["saetze"]}, ensure_ascii=False,
                               indent=1), encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main()
