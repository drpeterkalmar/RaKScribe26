#!/usr/bin/env python3
r"""Stiller Mitlauf Gemini Transcribe 1 neben Chirp – Läufer am Hetzner (kaiscribe-transcribe1-mitlauf-n1, Peter 14.12.2026 „Ja“).

  python3 tools/transcribe1/mitlauf.py lauf [--ab 20261102]   Nachtlauf (Cron 22:00, nach der Lern-Nacht 21:30)
  python3 tools/transcribe1/mitlauf.py bericht                Bericht aus den Tageszahlen (Einmal-Cron 22.12. abends)
  python3 tools/transcribe1/mitlauf.py loeschen               VM-Zwischenspeicher (Texte) löschen (30 Tage nach Ende)
  python3 tools/transcribe1/mitlauf.py tabelle                nur die Tabelle aus dem Buch

Nur Messung, KaiScribe bleibt bei Chirp. Gerechnet und an Google geschickt wird NUR auf der Automaten-VM
(tools/vm/transcribe1/t1_mitlauf.py als rakauto, über tools/vm/x_lauf_hetzner.py). Google: Praxis-Projekt rakscribe,
Vertex Multi-Region eu, eigenes Dienstkonto kaiscribe-t1-mitlauf (nur Vertex-AI-Nutzerrolle), Schlüssel nur hier in
~/cj/secrets, zur VM geht ein 1-h-Token (Datei dort sofort gelöscht). Nie das Testprojekt rakscribe-test.
Harte Kostengrenze GRENZE_USD (3 $) für den ganzen Mitlauf: Buch kosten.jsonl, gerechnet je gesendeter Audio-Minute
und Variante mit USD_JE_MIN (Listenpreis 0,0032 $/min + Puffer). Erreicht → Stopp + Kanban-Karte.
Buch (nur Zahlen, keine Texte, keine Diktatnummern): ~/cj/work/kaiscribe-transcribe1-mitlauf/ (faelle.json, paare.json,
laeufe.jsonl, kosten.jsonl, tage.md, BERICHT-transcribe1-mitlauf.md).
Ende: nach dem 22.12.2026 tut „lauf“ nichts mehr (schaltet sich selbst ab).
"""
import argparse
import datetime as dt
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request

HIER = pathlib.Path(__file__).resolve().parent
ROOT = HIER.parents[1]
sys.path.insert(0, str(HIER))
import t1_wertung as W  # noqa: E402

BUCH = pathlib.Path(os.environ.get("T1_BUCH", str(pathlib.Path.home() / "cj" / "work" / "kaiscribe-transcribe1-mitlauf")))
SCHLUESSEL = pathlib.Path(os.environ.get("T1_SCHLUESSEL", str(pathlib.Path.home() / "cj" / "secrets" /
                                                                "kaiscribe-t1-mitlauf-key.json")))
PROJEKT = "rakscribe"                 # Praxis-Projekt (Chirp-Vertrag), NIE rakscribe-test
GRENZE_USD = float(os.environ.get("T1_GRENZE_USD", "3.0"))   # Vergleich der Wortlisten (umstellung-n1): eigenes Buch, 1 $
USD_JE_MIN = 0.004                    # je gesendeter Audio-Minute und Variante (Listenpreis ~0,0032 $/min)
MAX_MIN_NACHT = 120.0
START = "2026-12-14"                  # Mitlauf-Woche ab hier, davor = Altbestand (ab --ab)
ENDE = dt.date(2026, 12, 22)          # letzter Ordi-Tag des Mitlaufs
AB = "20261102"
# kaiscribe-transcribe1-umstellung-n1: ab diesem Tag erkennt KaiScribe selbst mit Transcribe 1 (Schalter-Datei
# X:\KaiScribe\Daten\spracherkennung.json; kp sofort, rg nach Georgs Ok in RaK Senf 14.12. 20:41) → für diese Fälle
# nichts mehr senden, der Produktionstext wird als „t1_echt“ gewertet. Zurück auf Chirp: Eintrag hier entfernen.
ECHT_AB = {"kp": "20261215", "rg": "20261215"}
VM_PROG = "C:\\RaK\\t1_mitlauf\\prog"
VM_SCP = "dexa-rakauto:C:/RaK/t1_mitlauf/prog/"
VM_NUTZUNG = VM_PROG + "\\kaiscribe_nutzung_lesen.py"


# ───────────────────────────── reine Funktionen (tests/offline/test_transcribe1_mitlauf.py) ─────────────────────────────
def ordi_zeit(t):
    """Ordi-Zeit (dann nie laufen): Mo–Do 07:00–17:30, Fr 07:00–13:30."""
    m = t.hour * 60 + t.minute
    if t.weekday() <= 3:
        return 7 * 60 <= m < 17 * 60 + 30
    if t.weekday() == 4:
        return 7 * 60 <= m < 13 * 60 + 30
    return False


def kosten_summe(pfad):
    s = 0.0
    if pfad.exists():
        for z in pfad.read_text(encoding="utf-8").splitlines():
            try:
                s += float(json.loads(z).get("usd") or 0)
            except ValueError:
                continue
    return round(s, 4)


def max_minuten(rest_usd):
    """Rest-Budget → höchstens so viele Audio-Minuten (über alle Varianten) heute Nacht."""
    if rest_usd <= 0.02:
        return 0.0
    return round(min(MAX_MIN_NACHT, (rest_usd - 0.01) / USD_JE_MIN), 1)


def vm_zeilen(text):
    """VM-Ausgabe → dict mit faelle, paare, gesendet, zaehler, ok, fehler."""
    out = {"faelle": [], "paare": [], "gesendet": {}, "zaehler": {}, "ok": False, "fehler": None}
    for z in (text or "").splitlines():
        z = z.strip()
        try:
            if z.startswith("T1_FALL "):
                out["faelle"].append(json.loads(z[8:]))
            elif z.startswith("T1_PAARE "):
                out["paare"] = json.loads(z[9:])
            elif z.startswith("T1_GESENDET "):
                out["gesendet"] = json.loads(z[12:])
            elif z.startswith("T1_ZAEHLER "):
                out["zaehler"] = json.loads(z[11:])
            elif z == "T1_OK":
                out["ok"] = True
            elif z.startswith("T1_FEHLER"):
                out["fehler"] = z[:200]
        except ValueError:
            continue
    return out


def kosten_aus(gesendet):
    m = sum(float(x) for x in (gesendet.get("min") or {}).values())
    return round(m, 3), round(m * USD_JE_MIN, 4)


def gruppen(faelle):
    woche = [f for f in faelle if f.get("tag", "") >= START]
    alt = [f for f in faelle if f.get("tag", "") < START]
    return [("Alle Fälle", faelle), (f"Mitlauf-Woche ab {START[8:10]}.{START[5:7]}.", woche),
            ("Altbestand (02.11.–13.12.)", alt)] + \
           [(f"nur {k}", [f for f in faelle if f.get("ben") == k]) for k in ("kp", "rg")]


def tage_text(faelle):
    z = ["| Tag | Fälle | Audio-min | WER Chirp | WER T1 | T1 je Fall besser/schlechter/gleich |", "|---|---|---|---|---|---|"]
    for t in sorted({f["tag"] for f in faelle if f.get("tag", "") >= START}):
        teil = [f for f in faelle if f["tag"] == t and "t1" in (f.get("w") or {})]
        c, s, j = W.summe(teil, "chirp"), W.summe(teil, "t1"), W.je_fall(teil)
        z.append(f"| {t[8:10]}.{t[5:7]}. | {len(teil)} | {s['min']:.1f} | {c['wer']} | {s['wer']} | "
                 f"{j['besser']}/{j['schlechter']}/{j['gleich']} |")
    return "\n".join(z)


def bericht_text(faelle, paare, kosten_usd, laeufe):
    kurz, grund = W.empfehlung(faelle)
    letzte = laeufe[-1] if laeufe else {}
    t = ["# KaiScribe: stiller Mitlauf Gemini Transcribe 1 neben Chirp – Bericht",
         "",
         f"Stand {dt.datetime.now():%d.%m.%Y %H:%M}. Nur Zahlen, keine Patientendaten. KaiScribe lief bis 14.12. mit Chirp, "
         "ab 15.12. bei kp und rg mit Transcribe 1 (Abschnitt Echtbetrieb unten).",
         "",
         "Methode: echte KaiScribe-Diktate (kp/rg) mit vidiertem/gedrucktem Brief und KaiScribe-Ton (PCM) – Chirp = der "
         "Rohtext, den die Produktion damals bekam (keine neuen Chirp-Kosten); Transcribe 1 (eu, VERBATIM, de-DE) hört "
         "denselben Ton einmal mit der Chirp-Fachwortliste der Produktion (85) und einmal mit Liste inkl. SM. "
         "Gewertet gegen dasselbe Stück des Endtexts (erster bis letzter Treffer-Block irgendeiner Hörung), weil der Brief "
         "redigiert ist (Gerüst, KaiScribe-Formulierung): maßgeblich ist der Abstand Chirp ↔ Transcribe 1, nicht die absolute WER.",
         "Chirp-Tempo ist in der Produktion nicht je Diktat protokolliert (Labor 13.12.: 5,6 s je Audio-min).",
         "Gesprochene Diktier-Befehle („Punkt“, {Punkt}, „neue Zeile“) zählen bei keiner Hörung (Chirp liefert sie als Wörter).",
         "Messbar ist nur der KaiScribe-Weg (Ton als PCM-WAV). Seit Anfang Dezember diktieren kp/rg fast nur noch über "
         "SpeechMagic; dessen Ton (Philips-CELP) lässt sich auf der VM nicht lesen (kein Codec) und es gibt dazu keinen "
         "Chirp-Text. Darum stützt sich der Vergleich vor allem auf den Altbestand.",
         ""]
    for name, teil in gruppen(faelle):
        if not teil:
            continue
        jf = W.je_fall(teil)
        t += [f"## {name}", "", W.tabelle(teil), "",
              f"Je Fall (Transcribe 1 + Liste gegen Chirp): besser {jf['besser']}, schlechter {jf['schlechter']}, "
              f"gleich {jf['gleich']}.", ""]
    t += ["## Tage der Mitlauf-Woche", "", tage_text(faelle), ""]
    if paare:
        t += ["## Fachwörter, die nur eine Hörung traf (Endtext-Fachwort, Liste)", ""]
        t += [f"- {p} – {'nur Transcribe 1' if art == 't1_besser' else 'nur Chirp'} ({n}×)" for p, art, n in paare[:25]]
        t.append("")
    t += [f"Kosten Transcribe 1 gesamt: {kosten_usd:.2f} $ (Grenze {GRENZE_USD:.0f} $). Zähler letzter Lauf: "
          f"{json.dumps(letzte.get('zaehler') or {}, ensure_ascii=False)}", "",
          f"**Empfehlung (Faustregel, Peter entscheidet): {kurz}** – {grund}.", ""]
    return "\n".join(t)


def echt_zahlen(text):
    """ENDTEXT-Zeilen des Nutzungs-Lesers (VM) → {art: {n, dauer_s, max_s, audio_s, fehl}} über alle PCs/Tage."""
    aus = {}
    for z in (text or "").splitlines():
        if not z.startswith("ENDTEXT "):
            continue
        d = dict(x.split("=", 1) for x in z.split()[4:] if "=" in x)
        e = aus.setdefault(d.get("art", "?"), {"n": 0, "dauer_s": 0.0, "max_s": 0.0, "audio_s": 0.0, "fehl": 0})
        try:
            e["n"] += int(d.get("n", 0))
            e["dauer_s"] += float(d.get("dauer_s", 0))
            e["max_s"] = max(e["max_s"], float(d.get("max_s", 0)))
            e["audio_s"] += float(d.get("audio_s", 0))
            e["fehl"] += int(d.get("fehl", 0))
        except ValueError:
            continue
    return aus


def echt_text(faelle, zahlen):
    """Abschnitt „Echtbetrieb“ (umstellung-n1): Fehlerquote der Transcribe-1-Produktionstexte gegen den Endtext und die
    Protokoll-Zahlen (Aufrufe, Wartezeit, Rückfälle auf Chirp). Vergleich: Chirp-Produktion vor der Umstellung."""
    echt = [f for f in faelle if f.get("echt")]
    vorher = [f for f in faelle if not f.get("echt") and "chirp" in (f.get("w") or {})]
    t = [f"## Echtbetrieb mit Transcribe 1 (ab {min(ECHT_AB.values())[6:8]}.{min(ECHT_AB.values())[4:6]}., "
         f"{', '.join(sorted(ECHT_AB))})", ""]
    if echt:
        s, c = W.summe(echt, "t1_echt"), W.summe(vorher, "chirp")
        t.append(f"- {s['faelle']} Diktate mit Endtext: Fehlerquote Transcribe 1 {s['wer']} % (Chirp vor der Umstellung "
                 f"{c['wer']} % an {c['faelle']} Diktaten; andere Diktate, nur Richtwert), Fachwörter {W._q(s['fachwort'])}, "
                 f"Zahlen/Wirbelhöhen {W._q(s['zahlen'])}.")
    else:
        t.append("- Noch keine Diktate mit Endtext und KaiScribe-Ton (SpeechMagic-Diktate sind nicht messbar).")
    t1, rf, ch = zahlen.get("transcribe1"), zahlen.get("rueckfall", {}).get("n", 0), zahlen.get("chirp")
    if t1 and t1["n"]:
        t.append(f"- Protokoll: Transcribe 1 {t1['n']} Aufrufe ({t1['audio_s'] / 60:.1f} min Ton), Wartezeit Ø "
                 f"{t1['dauer_s'] / t1['n']:.1f} s (max {t1['max_s']:.1f} s), Rückfälle auf Chirp {rf} "
                 f"({rf / t1['n'] * 100:.0f} %).")
    if ch and ch["n"]:
        t.append(f"- Chirp im selben Zeitraum: {ch['n']} Aufrufe, Wartezeit Ø {ch['dauer_s'] / ch['n']:.1f} s "
                 f"(max {ch['max_s']:.1f} s).")
    if not (t1 and t1["n"]) and not (ch and ch["n"]):
        t.append("- Protokoll: keine Endtext-Zahlen gelesen.")
    return "\n".join(t + [""])


def abschluss_text(faelle, kosten_usd):
    kurz, grund = W.empfehlung(faelle)
    teil = [f for f in faelle if "t1" in (f.get("w") or {})]
    c, s = W.summe(teil, "chirp"), W.summe(teil, "t1")
    woche = [f for f in teil if f.get("tag", "") >= START]
    z = ["KaiScribe-Mitlauf Transcribe 1 ist zu Ende. Seit 15.12. erkennt KaiScribe bei kp und rg selbst mit Transcribe 1.",
         f"Verglichen: {len(teil)} echte KaiScribe-Diktate, {s['min']:.0f} Minuten Ton (davon {len(woche)} aus der Mitlauf-Woche).",
         f"Fehlerquote gegen den Endtext: Transcribe 1 {s['wer']} %, Chirp {c['wer']} %.",
         f"Fachwörter: Transcribe 1 {W._q(s['fachwort'])}, Chirp {W._q(c['fachwort'])}. "
         f"Zahlen/Wirbelhöhen: {W._q(s['zahlen'])} gegen {W._q(c['zahlen'])}.",
         f"Tempo Transcribe 1: {s['s_je_min'] or '–'} s je Minute Ton. Kosten gesamt {kosten_usd:.2f} $.",
         f"Empfehlung: {kurz} ({grund}).",
         "👉 Peter: Transcribe 1 behalten oder „Chirp zurück“ – Bericht ~/cj/work/kaiscribe-transcribe1-mitlauf/"
         "BERICHT-transcribe1-mitlauf.md"]
    return "\n".join(z)


# ───────────────────────────── Netz/VM ─────────────────────────────
def token():
    """1-h-Token des eigenen Dienstkontos (JWT-Grant, ohne google-auth)."""
    import jwt  # PyJWT + cryptography (Systempaket)
    k = json.loads(SCHLUESSEL.read_text())
    if k.get("project_id") != PROJEKT:
        raise SystemExit("Schlüssel gehört nicht zum Praxis-Projekt rakscribe")
    jetzt = int(time.time())
    a = jwt.encode({"iss": k["client_email"], "scope": "https://www.googleapis.com/auth/cloud-platform",
                    "aud": k["token_uri"], "iat": jetzt, "exp": jetzt + 3600}, k["private_key"], algorithm="RS256")
    r = urllib.request.urlopen(urllib.request.Request(k["token_uri"], data=urllib.parse.urlencode(
        {"grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer", "assertion": a}).encode()), timeout=30)
    return json.loads(r.read())["access_token"]


def sh(cmd, timeout=300, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, **kw)


def vm_lauf(args, mit_token):
    ssh = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=20", "dexa-rakauto"]
    sh(ssh + [f"if not exist {VM_PROG} mkdir {VM_PROG}"], timeout=60)
    dateien = [str(ROOT / "tools" / "vm" / "transcribe1" / "t1_mitlauf.py"), str(HIER / "t1_wertung.py"),
               str(ROOT / "phrases.json")]
    with tempfile.TemporaryDirectory() as t:
        if mit_token:
            tokf = os.path.join(t, "tok.json")
            with open(os.open(tokf, os.O_WRONLY | os.O_CREAT, 0o600), "w") as f:
                json.dump({"projekt": PROJEKT, "token": token()}, f)
            dateien.append(tokf)
        r = sh(["scp", "-q", "-o", "BatchMode=yes", *dateien, VM_SCP], timeout=300)
        if r.returncode:
            raise RuntimeError("scp zur VM: " + r.stderr[-300:])
    sh(["scp", "-q", "-o", "BatchMode=yes", str(ROOT / "tools" / "vm" / "x_lauf_huelle.ps1"),
        "dexa-rakauto:C:/RaK/einrichtung/frogdiag/"], timeout=120)
    frist = int(os.environ.get("T1_FRIST", "2400"))
    try:
        r = sh([sys.executable, str(ROOT / "tools" / "vm" / "x_lauf_hetzner.py"), VM_PROG + "\\t1_mitlauf.py", *args],
               timeout=frist + 120, env=dict(os.environ, VM_TIMEOUT=str(frist)))
        return r.stdout + "\n" + r.stderr
    finally:
        if mit_token:   # Token-Datei auf keinen Fall liegen lassen (liest das Skript sie nicht, löscht sie das hier)
            sh(ssh + [f"del /q {VM_PROG}\\tok.json 2>nul"], timeout=60)


def kanban_tun(text):
    k = pathlib.Path.home() / ".hermes" / "scripts" / "kanban.py"
    try:
        sh([sys.executable, str(k), "neu", text, "--tun"], timeout=60)
    except Exception:  # noqa: BLE001
        pass


def lesen_jsonl(p):
    out = []
    if p.exists():
        for z in p.read_text(encoding="utf-8").splitlines():
            try:
                out.append(json.loads(z))
            except ValueError:
                continue
    return out


def lauf(a):
    BUCH.mkdir(parents=True, exist_ok=True)
    heute = dt.datetime.now()
    if heute.date() > ENDE and not a.erzwingen:
        print(f"Mitlauf beendet (letzter Tag {ENDE:%d.%m.%Y}) – nichts zu tun.")
        return 0
    if ordi_zeit(heute) and not a.erzwingen:
        print("Ordi-Zeit – kein Lauf.")
        return 0
    kp = BUCH / "kosten.jsonl"
    rest = GRENZE_USD - kosten_summe(kp)
    mm = max_minuten(rest) if not a.nur_auswerten else 0.0
    if mm <= 0 and not a.nur_auswerten:
        marke = BUCH / "grenze_gemeldet"
        if not marke.exists():
            marke.write_text(heute.isoformat())
            kanban_tun(f"KaiScribe-Mitlauf Transcribe 1: Kostengrenze {GRENZE_USD:.0f} $ erreicht – Mitlauf sendet nichts mehr "
                       f"(Buch {kp}). Bericht am 22.12. kommt trotzdem.")
        print(f"Kostengrenze erreicht ({GRENZE_USD - rest:.2f} $ von {GRENZE_USD:.0f} $) – nur Auswertung.")
    args = ["--ab", a.ab, "--max-min", str(mm), "--varianten", a.varianten,
            "--echt-ab", ",".join(f"{k}={v}" for k, v in ECHT_AB.items())]
    if mm <= 0:
        args.append("--nur-auswerten")
    text = vm_lauf(args, mit_token=mm > 0)
    v = vm_zeilen(text)
    minuten, usd = kosten_aus(v["gesendet"])
    if minuten:
        with open(kp, "a", encoding="utf-8") as f:
            f.write(json.dumps({"zeit": heute.isoformat(timespec="seconds"), "min": minuten, "usd": usd,
                                "usage": v["gesendet"].get("usage")}, ensure_ascii=False) + "\n")
    eintrag = {"zeit": heute.isoformat(timespec="seconds"), "ok": v["ok"], "fehler": v["fehler"], "faelle": len(v["faelle"]),
               "min_gesendet": minuten, "usd": usd, "zaehler": v["zaehler"], "gestoppt": v["gesendet"].get("gestoppt")}
    with open(BUCH / "laeufe.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(eintrag, ensure_ascii=False) + "\n")
    if v["ok"]:
        (BUCH / "faelle.json").write_text(json.dumps(v["faelle"], ensure_ascii=False), encoding="utf-8")
        (BUCH / "paare.json").write_text(json.dumps(v["paare"], ensure_ascii=False), encoding="utf-8")
        (BUCH / "tage.md").write_text(W.tabelle(v["faelle"]) + "\n\n" + tage_text(v["faelle"]) + "\n", encoding="utf-8")
    print("T1 LAUF " + json.dumps(eintrag, ensure_ascii=False))
    if not v["ok"]:
        print("VM-Ausgabe (Fehlerzeilen): " + "\n".join(z for z in text.splitlines()
                                                         if re.match(r"^(T1_FEHLER|Traceback|  File|[A-Za-z]+Error|x_)", z))[-1500:])
        return 1
    print(W.tabelle(v["faelle"]))
    print(f"Kosten bisher {kosten_summe(kp):.3f} $ von {GRENZE_USD:.0f} $")
    return 0


def nutzung_lesen(bis=None):
    """Nutzungs-Leser auf der VM (X: nur lesen) für die Tage ab ECHT_AB → Text (nur Zahlen). Fehler → ""."""
    try:
        ab = dt.datetime.strptime(min(ECHT_AB.values()), "%Y%m%d").date()
        bis = bis or dt.date.today()
        tage = ",".join(str(ab + dt.timedelta(days=i)) for i in range((bis - ab).days + 1))
        if not tage:
            return ""
        r = sh(["scp", "-q", "-o", "BatchMode=yes", str(ROOT / "tools" / "vm" / "kaiscribe_nutzung_lesen.py"), VM_SCP],
               timeout=120)
        if r.returncode:
            return ""
        r = sh([sys.executable, str(ROOT / "tools" / "vm" / "x_lauf_hetzner.py"), VM_NUTZUNG, "--tage", tage],
               timeout=600, env=dict(os.environ, VM_TIMEOUT="480"))
        return r.stdout
    except Exception:  # noqa: BLE001
        return ""


def bericht(a):
    faelle = json.loads((BUCH / "faelle.json").read_text(encoding="utf-8")) if (BUCH / "faelle.json").exists() else []
    paare = json.loads((BUCH / "paare.json").read_text(encoding="utf-8")) if (BUCH / "paare.json").exists() else []
    usd = kosten_summe(BUCH / "kosten.jsonl")
    echt = echt_text(faelle, echt_zahlen(nutzung_lesen()))
    (BUCH / "BERICHT-transcribe1-mitlauf.md").write_text(
        bericht_text(faelle, paare, usd, lesen_jsonl(BUCH / "laeufe.jsonl")) + "\n" + echt, encoding="utf-8")
    print(abschluss_text(faelle, usd))
    print("\n".join(z[2:] for z in echt.splitlines() if z.startswith("- ")))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["lauf", "bericht", "loeschen", "tabelle"])
    ap.add_argument("--ab", default=AB)
    ap.add_argument("--varianten", default="t1,t1_sm")
    ap.add_argument("--nur-auswerten", action="store_true")
    ap.add_argument("--erzwingen", action="store_true", help="auch nach dem Ende / in der Ordi-Zeit (nur Hand-Probe)")
    a = ap.parse_args(argv)
    if a.cmd == "lauf":
        return lauf(a)
    if a.cmd == "bericht":
        return bericht(a)
    if a.cmd == "tabelle":
        f = BUCH / "faelle.json"
        print(W.tabelle(json.loads(f.read_text(encoding="utf-8")) if f.exists() else []))
        return 0
    text = vm_lauf(["--loeschen"], mit_token=False)
    print("\n".join(z for z in text.splitlines() if z.startswith("T1_")))
    return 0 if "T1_OK" in text else 1


if __name__ == "__main__":
    sys.exit(main())
