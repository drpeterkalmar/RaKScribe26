#!/usr/bin/env python3
"""Morgen-Check SM-Wächter (kaiscribe-autostart-ueberall-n1, Georg 02.12.2026: „es soll immer überall alles laufen, wenn
wir in der Früh starten“). No-agent-Skript am Hetzner (crontab Mo–Fr 07:45 + 08:15), kein Agent, kein Büro-PC.

  python3 tools/waechter_morgencheck.py [--senden] [--jetzt 2026-12-03T07:45] [--vm-datei aus.txt]

Ablauf:
  1. Ordi-Tag? Sa/So und Tage aus dem Ordi-Kalender (ORDIFREI … ZU=… in ~/.hermes/work/ordifreie_tage/*/ergebnis.md)
     → still, Exit 0.
  2. Leseteil auf der Automaten-VM (tools/vm/waechter_morgencheck_vm.py über tools/vm/x_lauf_hetzner.py, nur lesen).
  3. Jeder PC mit Anmeldung/Nutzung seit 06:00 (Wächter-Starter, Brücke, KaiScribe-Befund, rakscribe.log) braucht ein
     frisches Lebenszeichen (≤ FRISCH_S, Zustand „laeuft“) irgendeines Benutzers an diesem PC.
  4. Fehlt es → EINE kurze Meldung in „RaK Senf“ (Ziel = SENF_GRUPPE aus ~/cj/work/opus-senf/einstellungen.conf, wie die
     übrigen Senf-Meldungen): „Senf-Programm läuft nicht auf <PC> – bitte KaiScribe.exe einmal starten“. Je PC und Tag
     höchstens einmal (Zustand in ZUSTAND). Alles grün = still.
  Solange es noch gar kein Lebenszeichen gibt (EXE ohne Lebenszeichen noch live) → still („noch nicht live“).
Selbstheilung: keine – ein Prozess in der Sitzung eines anderen PCs lässt sich ohne Admin-Fernzugriff nicht sicher
starten (Admin-Freigaben der Befund-PCs sind zu). Darum nur die Meldung; der Wächter-Starter selbst startet bis zu 3× neu.
Exit: 0 = gelaufen (auch mit Meldung/still), 3 = VM nicht lesbar (keine Meldung), 4 = Meldung nicht zugestellt.
Ausgabe/Log: nur PC-Namen, Zähler, Uhrzeiten – nie Namen, Nummern oder Senf-Inhalte.
"""
import argparse
import datetime as dt
import glob
import json
import os
import re
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.expanduser("~")
WORK = os.environ.get("MORGENCHECK_WORK", os.path.join(HOME, "cj", "work", "kaiscribe-morgencheck"))
ZUSTAND = os.path.join(WORK, "zustand.json")
LOG = os.path.join(WORK, "lauf.log")
ORDIFREI_GLOB = os.path.join(HOME, ".hermes", "work", "ordifreie_tage", "*", "ergebnis.md")
SENF_EINSTELLUNGEN = os.path.join(HOME, "cj", "work", "opus-senf", "einstellungen.conf")
HERMES = os.path.join(HOME, ".local", "bin", "hermes")
VM_SKRIPT = r"C:\RaK\einrichtung\frogdiag\waechter_morgencheck_vm.py"
FRISCH_S = 10 * 60          # Lebenszeichen jede Minute → 10 min Spielraum (Uhren, X: kurz weg)
LIVE_TAGE = 7               # irgendein Lebenszeichen in den letzten 7 Tagen = Funktion ist live
AB = "06:00"
NAME = re.compile(r"^[A-Za-z0-9_-]{1,40}$")
ZU_ZEILE = re.compile(r"ORDIFREI=\S*\s+ZU=([0-9,\- ]+)")


def log(text, jetzt=None):
    os.makedirs(WORK, exist_ok=True)
    t = (jetzt or dt.datetime.now()).strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"{t} {text}\n")
    print(text)


def ordifreie_tage(muster=ORDIFREI_GLOB):
    """Alle ZU=-Tage aus den monatlichen Ordi-Kalender-Antworten (letzte Zeile je Datei gewinnt nicht – alle zählen)."""
    tage = set()
    for p in sorted(glob.glob(muster)):
        try:
            text = open(p, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        for m in ZU_ZEILE.finditer(text):
            for t in m.group(1).replace(" ", "").split(","):
                try:
                    tage.add(dt.date.fromisoformat(t))
                except ValueError:
                    pass
    return tage


def ordi_tag(tag, frei):
    """→ (ja/nein, Grund)."""
    if tag.weekday() >= 5:
        return False, "Wochenende"
    if tag in frei:
        return False, "ordifrei laut Ordi-Kalender"
    return True, ""


def vm_json(text):
    for z in (text or "").splitlines():
        if z.startswith("MORGENCHECK_JSON "):
            try:
                return json.loads(z[len("MORGENCHECK_JSON "):])
            except ValueError:
                return None
    return None


def vm_lesen(tag, timeout=420):
    r = subprocess.run([sys.executable, os.path.join(HIER, "vm", "x_lauf_hetzner.py"), VM_SKRIPT, "--ab", AB,
                        "--tag", tag.strftime("%Y%m%d")], capture_output=True, text=True, timeout=timeout)
    return vm_json(r.stdout), r.returncode


def auswerten(d, jetzt_ts, frisch_s=FRISCH_S, live_tage=LIVE_TAGE, ignorieren=()):
    """VM-Daten → {"live": bool, "fehlt": [PC…], "gruen": [PC…], "aktiv": {PC: [Quellen]}}. Ein PC ist grün, wenn
    IRGENDEIN Benutzer an ihm ein frisches Lebenszeichen mit Zustand „laeuft“ hat (das Alter rechnet die VM selbst)."""
    lz = [x for x in d.get("lebenszeichen", []) if x.get("host")]
    live = any(jetzt_ts - float(x.get("zeit") or 0) <= live_tage * 86400 for x in lz)
    frisch = {x["host"].upper() for x in lz
              if x.get("zustand") == "laeuft" and 0 <= int(x.get("alter_s", 10 ** 9)) <= frisch_s}
    ign = {h.upper() for h in ignorieren}
    aktiv = {h.upper(): sorted(q) for h, q in (d.get("aktiv") or {}).items() if NAME.match(h) and h.upper() not in ign}
    fehlt = sorted(h for h in aktiv if h not in frisch)
    gruen = sorted(h for h in aktiv if h in frisch)
    return {"live": live, "fehlt": fehlt, "gruen": gruen, "aktiv": aktiv}


def meldung(pcs):
    return f"Senf-Programm läuft nicht auf {', '.join(pcs)} – bitte KaiScribe.exe einmal starten"


def zustand_lesen(pfad=ZUSTAND):
    try:
        return json.load(open(pfad, encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def zustand_schreiben(z, pfad=ZUSTAND):
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    tmp = pfad + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(z, f, ensure_ascii=False, indent=1)
    os.replace(tmp, pfad)


def neu_zu_melden(fehlt, z, tag_iso):
    schon = set(z.get(tag_iso, {}).get("gemeldet", [])) if isinstance(z.get(tag_iso), dict) else set()
    return [h for h in fehlt if h not in schon]


def senf_ziel(pfad=SENF_EINSTELLUNGEN):
    """SENF_GRUPPE (wie opus-senf server_senf.senf_gruppe) → „telegram:<id>[:<thread>]“ oder ''."""
    try:
        for z in open(pfad, encoding="utf-8").read().splitlines():
            z = z.split("#", 1)[0].strip()
            if z.upper().startswith("SENF_GRUPPE="):
                roh = z.split("=", 1)[1].strip().strip('"').strip("'")
                m = re.match(r"^(?:telegram:)?(-?\d{5,20})(?::(\d{1,12}))?$", roh)
                if m:
                    return f"telegram:{m.group(1)}" + (f":{m.group(2)}" if m.group(2) else "")
    except OSError:
        pass
    return ""


def senden(ziel, text):
    try:
        r = subprocess.run([HERMES, "send", "-t", ziel, "-q"], input=text, text=True, capture_output=True, timeout=90)
        return r.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def lauf(a, vm=vm_lesen, sender=senden, frei=None, zustand_pfad=ZUSTAND, ziel=None):
    jetzt = dt.datetime.fromisoformat(a.jetzt) if a.jetzt else dt.datetime.now()
    tag = jetzt.date()
    ja, grund = ordi_tag(tag, ordifreie_tage() if frei is None else frei)
    if not ja:
        log(f"still: {tag} {grund}", jetzt)
        return 0
    if a.vm_datei:
        d, rc = vm_json(open(a.vm_datei, encoding="utf-8").read()), 0
    else:
        try:
            d, rc = vm(tag)
        except (OSError, subprocess.SubprocessError) as e:
            d, rc = None, f"{type(e).__name__}"
    if not d:
        log(f"FEHLER: VM nicht lesbar (Rückgabe {rc}) – keine Meldung", jetzt)
        return 3
    jetzt_ts = float(d.get("jetzt") or jetzt.timestamp())
    e = auswerten(d, jetzt_ts, ignorieren=a.ignorieren or ())
    starts = ", ".join(f"{s['host']}/{s['benutzer']} {dt.datetime.fromtimestamp(s['zeit']).strftime('%H:%M')}"
                       for s in d.get("starts", [])[:12])
    quellen = ", ".join(h + ":" + "+".join(q) for h, q in e["aktiv"].items()) or "-"
    kurz = (f"aktiv {len(e['aktiv'])} ({quellen}), "
            f"grün {','.join(e['gruen']) or '-'}, fehlt {','.join(e['fehlt']) or '-'}, Starts heute: {starts or '-'}"
            + (f", VM-Fehler {d.get('fehler')}" if d.get("fehler") else ""))
    if not e["live"]:
        log(f"still: Lebenszeichen noch nicht live (kein Lebenszeichen seit {LIVE_TAGE} Tagen) – {kurz}", jetzt)
        return 0
    z = zustand_lesen(zustand_pfad)
    tag_iso = tag.isoformat()
    neu = neu_zu_melden(e["fehlt"], z, tag_iso)
    if not neu:
        log(f"still: {'alles grün' if not e['fehlt'] else 'schon gemeldet'} – {kurz}", jetzt)
        return 0
    text = meldung(neu)
    if not a.senden:
        log(f"PROBE (ohne --senden): würde melden „{text}“ – {kurz}", jetzt)
        return 0
    ziel = ziel if ziel is not None else senf_ziel()
    if not ziel or not sender(ziel, text):
        log(f"FEHLER: Meldung nicht zugestellt (Ziel {'fehlt' if not ziel else 'gesetzt'}): „{text}“ – {kurz}", jetzt)
        return 4
    eintrag = z.get(tag_iso) if isinstance(z.get(tag_iso), dict) else {}
    eintrag["gemeldet"] = sorted(set(eintrag.get("gemeldet", [])) | set(neu))
    z = {k: v for k, v in z.items() if k >= (tag - dt.timedelta(days=14)).isoformat()}
    z[tag_iso] = eintrag
    zustand_schreiben(z, zustand_pfad)
    log(f"GEMELDET: „{text}“ – {kurz}", jetzt)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--senden", action="store_true", help="Meldung wirklich in RaK Senf senden (Cron)")
    ap.add_argument("--jetzt", help="Uhrzeit für Proben, z. B. 2026-12-03T07:45")
    ap.add_argument("--vm-datei", help="VM-Ausgabe aus einer Datei statt live lesen (Probe)")
    ap.add_argument("--ignorieren", nargs="*", help="PC-Namen, die nie gemeldet werden (z. B. Test-VMs)")
    return lauf(ap.parse_args(argv))


if __name__ == "__main__":
    sys.exit(main())
