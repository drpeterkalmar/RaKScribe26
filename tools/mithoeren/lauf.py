#!/usr/bin/env python3
"""Stiller KI-Mitlauf §13 – Läufer am MAC (kaiscribe-grundgeruest-bau-c-mitlauf, 12.12.2026, Georg „Passt“).

  python3 tools/mithoeren/lauf.py                 (Mitlauf ab START, täglich per Cron nach der Lern-Nacht 21:30)
  python3 tools/mithoeren/lauf.py --ab 20261101   (Vorlauf mit älteren rg-Diktaten, eigene Tage im Buch)
  python3 tools/mithoeren/lauf.py --nur-bericht   (nur Tageszeilen + Summe aus dem Buch, kein VM-/KI-Aufruf)

Ablauf: 1-h-Token des Produktionsprojekts rakscribe (Praxisbetrieb, Speech EU) → VM-Teil lauf_vm.py als rakauto
(2. Hören chirp_3 + Vergleich, siehe dort) → je neuem Fall die Abweichungen (nur maskierter Kontext) an den Lektor
(Claude Sonnet 5.5, Testkonto B „KaiTest“, Kostenbuch tools/testkosten.py) → Buch ~/.hermes/work/kaiscribe-mithoeren/
(nur anonyme Kennung, Tag, Zahlen, Arten, Urteile – kein Text) → Tageszeilen + Summe kern.kennzahl.
Ändert NICHTS am Befund. Kein Ton an Anthropic, kein Gemini.
Deckel: neue Audio-Minuten je Lauf ≤ --max-min (30), Mitlauf-chirp gesamt ≤ CHIRP_GESAMT_USD, Mitlauf-Lektor je
Kalendermonat ≤ LEKTOR_MONAT_USD (40 $, wie der Lektor-Deckel der EXE).
"""
import argparse
import collections
import datetime
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

HIER = pathlib.Path(__file__).resolve().parent
ROOT = HIER.parents[1]
sys.path.insert(0, str(HIER))
import kern  # noqa: E402

START = "20261212"                      # Mitlauf-Beginn (Georg-Go 12.12.2026), 14 Tage
TAGE = 14
BUCH = pathlib.Path(os.environ.get("MITHOEREN_BUCH", str(pathlib.Path.home() / ".hermes" / "work" / "kaiscribe-mithoeren")))
LEKTOR_MODELL = "claude-sonnet-5-5"
LEKTOR_MONAT_USD = 40.0
CHIRP_GESAMT_USD = 8.0                  # ≈ 500 Audio-Minuten – weit über dem erwarteten rg-Volumen
MAX_STELLEN = 40                        # Stellen je Lektor-Aufruf
# Praxis-Schlüssel (wie EXE/Web: {"stt": Dienstkonto rakscribe-stt}), nur in den Speicher gelesen, nie als Datei abgelegt
DRIVE_KEY = "gdrive:Röntgen am Kai/Projekte/RIS-Mods/RaKScribe + Brücke/rakscribe-praxis-key.json"
RCLONE_CONF = pathlib.Path.home() / ".hermes" / "secrets" / "rclone.conf"
VM_BASIS = "C:\\RaK\\mithoeren"
VM_PROG = VM_BASIS + "\\prog"
RIS = pathlib.Path.home() / "dev" / "ris-mods"


# ───────────────────────────── reine Funktionen (tests/offline/test_mithoeren.py) ─────────────────────────────
def vm_zeilen(aus):
    """VM-Ausgabe → (Fälle, Zähler, gesendete Minuten)."""
    faelle, zaehler, minuten = [], {}, 0.0
    for z in (aus or "").splitlines():
        z = z.strip()
        if z.startswith("MITLAUF_FALL "):
            try:
                faelle.append(json.loads(z[len("MITLAUF_FALL "):]))
            except ValueError:
                continue
        elif z.startswith("MITLAUF_ZAEHLER "):
            try:
                zaehler = json.loads(z[len("MITLAUF_ZAEHLER "):])
            except ValueError:
                pass
        elif z.startswith("MINUTEN_GESENDET "):
            try:
                minuten = float(z.split()[1])
            except (IndexError, ValueError):
                pass
    return faelle, zaehler, minuten


def stapel(faelle, max_stellen=MAX_STELLEN):
    """Abweichungen mit Kontext über alle Fälle → Lektor-Stapel [[(nr, fall_i, abw_i), …]] (nr läuft je Stapel ab 1)."""
    alle = [(fi, ai) for fi, f in enumerate(faelle) for ai, a in enumerate(f.get("abw") or []) if a.get("ka") and a.get("kb")]
    out = []
    for s in range(0, len(alle), max_stellen):
        out.append([(i + 1, fi, ai) for i, (fi, ai) in enumerate(alle[s:s + max_stellen])])
    return out


def buch_satz(fall, urteile, lektor_usd, lauf):
    """VM-Fall + Lektor-Urteile {abw_i: {urteil, besser}} → Buchzeile ohne Text."""
    abw = []
    for i, a in enumerate(fall.get("abw") or []):
        u = urteile.get(i) or {}
        abw.append({"art": a.get("art"), "urteil": u.get("urteil") or ("nicht_geprueft" if not a.get("ka") else "?"),
                    "besser": u.get("besser") or "?"})
    return {"k": fall["k"], "tag": fall["tag"], "dauer_s": fall.get("dauer_s") or 0, "chirp_usd": fall.get("chirp_usd") or 0,
            "lektor_usd": round(lektor_usd, 6), "korr": fall.get("korr") or [], "zuordnung": fall.get("zu") or [],
            "abw": abw, "lauf": lauf}


def tag_text(t):
    return f"{t[6:8]}.{t[4:6]}.{t[:4]}"


def prozent(x):
    return "–" if x is None else f"{x:.0f} %"


def zeile_aus(s):
    ct = "–" if s["usd_je_diktat"] is None else f"{100 * s['usd_je_diktat']:.1f} ct"
    return (f"{s['diktate']} Diktate ({s['minuten']:.1f} min) · Damen-Korrekturen {s['korrekturen']} · KI gefunden "
            f"{s['gefunden']} ({prozent(s['anteil_gefunden'])}), davon vom Lektor als sinnrelevant markiert "
            f"{s['gefunden_sinn']} · richtig vorgeschlagen {s['richtig']} ({prozent(s['anteil_richtig'])}) · "
            f"Abweichungen {s['abweichungen']}, sinnrelevant {s['sinnrelevant']}, Fehlalarme {s['fehlalarm']} · "
            f"Kosten {s['chirp_usd'] + s['lektor_usd']:.2f} $ ({ct} je Diktat)")


def bericht(saetze, start=START):
    """Buch → Text: je Tag eine Zeile, dann Summe Mitlauf (ab start) und ggf. Vorlauf (vor start)."""
    je_tag = collections.defaultdict(list)
    for s in saetze:
        je_tag[s["tag"]].append(s)
    z = ["KaiScribe stiller Mitlauf (rg) – nur Zahlen, keine Patientendaten"]
    for t in sorted(je_tag):
        if t >= start:
            z.append(f"{tag_text(t)}: " + zeile_aus(kern.kennzahl(je_tag[t])))
    mit = [s for s in saetze if s["tag"] >= start]
    vor = [s for s in saetze if s["tag"] < start]
    z.append(f"SUMME Mitlauf ab {tag_text(start)}: " + zeile_aus(kern.kennzahl(mit)))
    if vor:
        z.append(f"Vorlauf (ältere rg-Diktate vor {tag_text(start)}): " + zeile_aus(kern.kennzahl(vor)))
    return "\n".join(z)


def buch_lesen(pfad):
    out, gesehen = [], set()
    if pfad.exists():
        for z in pfad.read_text(encoding="utf-8").splitlines():
            try:
                d = json.loads(z)
            except ValueError:
                continue
            if d.get("k") not in gesehen:
                gesehen.add(d.get("k"))
                out.append(d)
    return out


def monat_lektor_usd(laeufe, monat):
    return sum(float(x.get("lektor_usd") or 0) for x in laeufe if str(x.get("zeit", "")).startswith(monat))


# ───────────────────────────── Netz/VM ─────────────────────────────
def google_token():
    """1-h-Token des STT-Dienstkontos der Praxis (Projekt rakscribe) – Schlüssel aus Drive nur im Speicher."""
    from google.oauth2 import service_account
    import google.auth.transport.requests as tr
    r = subprocess.run(["rclone", "--config", str(RCLONE_CONF), "cat", DRIVE_KEY], capture_output=True, timeout=120)
    if r.returncode:
        raise SystemExit("Praxis-Schlüssel aus Drive nicht lesbar")
    stt_info = json.loads(r.stdout.decode("utf-8-sig"))["stt"]
    if stt_info.get("project_id") != "rakscribe":
        raise SystemExit("Schlüssel gehört nicht zum Projekt rakscribe")
    c = service_account.Credentials.from_service_account_info(
        stt_info, scopes=["https://www.googleapis.com/auth/cloud-platform"])
    c.refresh(tr.Request())
    return c.token


def vm_lauf(ab, max_min, frist):
    sys.path.insert(0, str(RIS / "automaten_vm" / "mac"))
    import kaiscribe_lernen_vm as kl  # noqa: PLC0415  (hoch, ps, kennwort)
    q = str(RIS)
    with tempfile.TemporaryDirectory() as t:
        tokf = os.path.join(t, "tok.json")
        with open(tokf, "w") as f:
            json.dump({"token": google_token()}, f)
        os.chmod(tokf, 0o600)
        for d in (HIER / "lauf_vm.py", HIER / "kern.py", ROOT / "source_code" / "stt.py", ROOT / "phrases.json", tokf):
            kl.hoch(q, str(d), VM_PROG + "\\" + os.path.basename(str(d)))
        acl = os.path.join(t, "acl.ps1")
        with open(acl, "w", encoding="utf-8-sig") as f:
            f.write("icacls '%s' /grant 'rakauto:(OI)(CI)M' | Out-Null; 'ACL ok'\n" % VM_BASIS)
        kl.ps(q, acl, "", "", 120)
        huelle = ("$ErrorActionPreference = 'Continue'\n[Console]::OutputEncoding = [Text.Encoding]::UTF8\n"
                  "$env:PYTHONIOENCODING = 'utf-8'\n"
                  "$a = @('/c', 'C:\\RaK\\laufwerke.cmd', 'C:\\Windows\\py.exe', '-3.12', '-u', '-X', 'utf8', "
                  "'%s\\lauf_vm.py', '--ab', '%s', '--max-min', '%s')\n"
                  "& cmd.exe @a 2>&1 | ForEach-Object { \"$_\" }\n'PY_RC=' + $LASTEXITCODE\n" % (VM_PROG, ab, max_min))
        p = os.path.join(t, "mitlauf.ps1")
        with open(p, "w", encoding="utf-8-sig") as f:
            f.write(huelle)
        kl.hoch(q, p, VM_BASIS + "\\mitlauf.ps1")
        a = "-Skript '%s' -Frist %d" % (VM_BASIS + "\\mitlauf.ps1", frist)
        _rc, aus = kl.ps(q, str(RIS / "automaten_vm" / "vm_als_konto.ps1"), a, kl.kennwort() + "\n", frist + 120)
    return aus


def lektor(stellen_text, tk):
    """Ein Aufruf (Konto B, maskierter Text) → (Antworttext, usd)."""
    p_in, _pc, p_out, _ = tk.preis(LEKTOR_MODELL, "anthropic")
    tk.BUCH.pruefen((len(stellen_text) / 3.5 * p_in + 3000 * p_out) / 1e6, konto=tk.KONTO_ANTHROPIC_B)
    body = {"model": LEKTOR_MODELL, "max_tokens": 4000, "output_config": {"effort": "low"},
            "system": [{"type": "text", "text": kern.LEKTOR_SYSTEM, "cache_control": {"type": "ephemeral"}}],
            "messages": [{"role": "user", "content": stellen_text}]}
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=json.dumps(body).encode(), method="POST",
                                 headers={"x-api-key": tk._anthropic_key(), "anthropic-version": "2023-06-01",
                                          "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        data = json.loads(r.read())
    u = data.get("usage", {})
    usd, tin, tc, tout = tk.kosten_anthropic(LEKTOR_MODELL, u)
    tk.BUCH.buchen("anthropic", LEKTOR_MODELL, usd, tin, tc, tout, rolle="mithoeren-lektor")
    text = "".join(b.get("text", "") for b in data.get("content") or [] if b.get("type") == "text")
    return text, usd


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ab", default=START)
    ap.add_argument("--max-min", type=float, default=30.0)
    ap.add_argument("--nur-bericht", action="store_true")
    a = ap.parse_args()
    BUCH.mkdir(parents=True, exist_ok=True)
    fp, lp = BUCH / "faelle.jsonl", BUCH / "laeufe.jsonl"
    if a.nur_bericht:
        print(bericht(buch_lesen(fp)))
        return 0
    os.environ.setdefault("KAISCRIBE_TEST_JOB", "kaiscribe-mithoeren-mitlauf")
    sys.path.insert(0, str(ROOT / "tools"))
    import testkosten as tk  # noqa: PLC0415
    laeufe = buch_lesen_roh(lp)
    chirp_bisher = sum(float(x.get("chirp_usd") or 0) for x in laeufe)
    if chirp_bisher >= CHIRP_GESAMT_USD:
        print(f"MITLAUF ABBRUCH chirp-Deckel {chirp_bisher:.2f} $ ≥ {CHIRP_GESAMT_USD} $")
        return 2
    aus = vm_lauf(a.ab, a.max_min, int(os.environ.get("VM_FRIST", "1500")))
    faelle, zaehler, minuten = vm_zeilen(aus)
    if "PY_RC=0" not in aus:
        print("MITLAUF VM-FEHLER\n" + "\n".join(z for z in aus.splitlines()
                                                if re.match(r"^(Traceback|  File|[A-Za-z]+Error|PY_RC|ALSKONTO|MITLAUF)", z))[-3000:])
    chirp_usd = minuten * kern.CHIRP_USD_JE_MIN
    schon = {s["k"] for s in buch_lesen(fp)}
    neu = [f for f in faelle if f.get("k") not in schon]
    monat = datetime.date.today().strftime("%Y-%m")
    lektor_usd_lauf, fehler = 0.0, 0
    urteile = collections.defaultdict(dict)
    kosten_fall = collections.defaultdict(float)
    for st in stapel(neu):
        if monat_lektor_usd(laeufe, monat) + lektor_usd_lauf >= LEKTOR_MONAT_USD:
            print("MITLAUF Lektor-Monatsdeckel erreicht – Rest ohne Urteil")
            break
        text = kern.lektor_prompt([(nr, neu[fi]["abw"][ai]) for nr, fi, ai in st])
        try:
            antwort, usd = lektor(text, tk)
        except Exception as e:
            fehler += 1
            print("MITLAUF Lektor-Fehler", type(e).__name__, str(getattr(e, "code", "")))
            continue
        lektor_usd_lauf += usd
        gelesen = kern.lektor_lesen(antwort)
        for nr, fi, ai in st:
            if nr in gelesen:
                urteile[fi][ai] = gelesen[nr]
            kosten_fall[fi] += usd / len(st)
    lauf_id = time.strftime("%Y%m%d-%H%M")
    with open(fp, "a", encoding="utf-8") as f:
        for fi, fall in enumerate(neu):
            if fehler and any(x.get("ka") for x in fall.get("abw") or []) and not urteile.get(fi):
                continue          # Lektor ausgefallen → Fall beim nächsten Lauf noch einmal (chirp liegt im VM-Speicher)
            f.write(json.dumps(buch_satz(fall, urteile.get(fi, {}), kosten_fall.get(fi, 0.0), lauf_id), ensure_ascii=False) + "\n")
    lauf = {"zeit": datetime.datetime.now().isoformat(timespec="seconds"), "ab": a.ab, "vm_faelle": len(faelle), "neu": len(neu),
            "minuten": round(minuten, 2), "chirp_usd": round(chirp_usd, 4), "lektor_usd": round(lektor_usd_lauf, 4),
            "lektor_fehler": fehler, "vm": zaehler, "vm_ok": "PY_RC=0" in aus}
    with open(lp, "a", encoding="utf-8") as f:
        f.write(json.dumps(lauf, ensure_ascii=False) + "\n")
    text = bericht(buch_lesen(fp))
    (BUCH / "tage.txt").write_text(text + "\n", encoding="utf-8")
    print("MITLAUF LAUF " + json.dumps(lauf, ensure_ascii=False))
    print(text)
    return 0 if "PY_RC=0" in aus else 1


def buch_lesen_roh(pfad):
    out = []
    if pfad.exists():
        for z in pfad.read_text(encoding="utf-8").splitlines():
            try:
                out.append(json.loads(z))
            except ValueError:
                continue
    return out


if __name__ == "__main__":
    sys.exit(main())
