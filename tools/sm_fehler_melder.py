#!/usr/bin/env python3
"""SM-Fehler-Melder (sm-runtimeerror-rg-n1, 17.12.2026: RAKCLIENT04 ab 13:08 jedes rg-Einfügen „Fehler RuntimeError“, Georg
bekam den ganzen Nachmittag keinen Senf, gemerkt hat es erst Hermes am Abend). No-agent-Skript am Hetzner (crontab Mo–Fr
alle 20 min 07:00–18:40), kein Agent, kein Büro-PC.

  python3 tools/sm_fehler_melder.py [--senden] [--jetzt 2026-12-17T13:20] [--vm-datei aus.txt]

Ablauf:
  1. Nur 06:30–23:00 und nur an Ordi-Tagen (Sa/So und ZU=-Tage aus dem Ordi-Kalender → still), wie der Morgen-Check.
  2. Leseteil auf der Automaten-VM (tools/vm/sm_fehler_melder_vm.py über tools/vm/x_lauf_hetzner.py, nur lesen): die
     Kopfzeilen der Fehler-Dateien X:\\KaiScribe\\Programm\\fehler\\<PC>.log von heute (seit EXE 3.35.40).
  3. Ein PC mit „Fehler in Folge“ ≥ AB_FOLGE heute → EINE Zeile in „RaK Senf“ (SENF_GRUPPE wie der Morgen-Check):
     „Senf-Wächter <PC>: <n> Fehler in Folge seit <hh:mm> (<Typ>) – Senf kommt dort gerade nicht ins Diktat“.
     Je PC und Tag höchstens einmal (Zustand in ZUSTAND). Sonst still.
Exit: 0 = gelaufen (auch still), 3 = VM nicht lesbar (keine Meldung), 4 = Meldung nicht zugestellt.
Ausgabe/Log: nur PC-Namen, Zähler, Uhrzeiten, Fehlertyp – nie Namen, Nummern oder Texte.
"""
import argparse
import datetime as dt
import json
import os
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import waechter_morgencheck as _mc  # noqa: E402  (ordi_tag, ordifreie_tage, senf_ziel, senden, zustand_*)

WORK = os.environ.get("SMFEHLER_WORK", os.path.join(os.path.expanduser("~"), "cj", "work", "kaiscribe-fehlermelder"))
ZUSTAND = os.path.join(WORK, "zustand.json")
LOG = os.path.join(WORK, "lauf.log")
VM_SKRIPT = r"C:\RaK\einrichtung\frogdiag\sm_fehler_melder_vm.py"
AB_FOLGE = 3
RUHE_VON, RUHE_BIS = dt.time(23, 0), dt.time(6, 30)     # nie zwischen 23:00 und 06:30


def log(text, jetzt=None):
    os.makedirs(WORK, exist_ok=True)
    t = (jetzt or dt.datetime.now()).strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"{t} {text}\n")
    print(text)


def ruhezeit(jetzt):
    z = jetzt.time()
    return z >= RUHE_VON or z < RUHE_BIS


def vm_json(text):
    for z in (text or "").splitlines():
        if z.startswith("SMFEHLER_JSON "):
            try:
                return json.loads(z[len("SMFEHLER_JSON "):])
            except ValueError:
                return None
    return None


def vm_lesen(tag, timeout=420):
    r = subprocess.run([sys.executable, os.path.join(HIER, "vm", "x_lauf_hetzner.py"), VM_SKRIPT,
                        "--tag", tag.strftime("%Y%m%d")], capture_output=True, text=True, timeout=timeout)
    return vm_json(r.stdout), r.returncode


def auswerten(koepfe, ab=AB_FOLGE):
    """Kopfzeilen (eines Tages) → {PC: {"folge", "seit", "zuletzt", "art"}} für PCs mit Folge ≥ ab. „seit“ = Uhrzeit des
    ersten Fehlers der längsten Folge (letzter Kopf mit Folge 1 davor bzw. der erste des Tages)."""
    je = {}
    for k in sorted(koepfe or [], key=lambda k: (str(k.get("host")), str(k.get("zeit")))):
        h = str(k.get("host") or "").upper()
        if not _mc.NAME.match(h):
            continue
        je.setdefault(h, []).append(k)
    aus = {}
    for h, ks in je.items():
        bester, start = None, None
        for k in ks:
            f = int(k.get("folge") or 0)
            if f <= 1 or start is None:
                start = k
            if f >= ab and (bester is None or f > int(bester["folge"])):
                bester = dict(k, seit=start["zeit"])
        if bester:
            aus[h] = {"folge": int(bester["folge"]), "seit": str(bester["seit"])[:5], "zuletzt": str(bester["zeit"])[:5],
                      "art": str(bester.get("art") or "Fehler")}
    return aus


def meldung(host, d):
    return (f"Senf-Wächter {host}: {d['folge']} Fehler in Folge seit {d['seit']} ({d['art']}) – Senf kommt dort gerade "
            f"nicht ins Diktat")


def neu_zu_melden(treffer, z, tag_iso):
    schon = set(z.get(tag_iso, {}).get("gemeldet", [])) if isinstance(z.get(tag_iso), dict) else set()
    return [h for h in sorted(treffer) if h not in schon]


def lauf(jetzt, senden=False, vm_text=None, frei=None, zustand_pfad=ZUSTAND, ziel=None, sender=None):
    """→ Exit-Code. vm_text: Ausgabe des VM-Teils (Test), sonst wird die VM gelesen."""
    if ruhezeit(jetzt):
        log("Ruhezeit (23:00–06:30) – still", jetzt)
        return 0
    ok, grund = _mc.ordi_tag(jetzt.date(), _mc.ordifreie_tage() if frei is None else frei)
    if not ok:
        log(f"kein Ordi-Tag ({grund}) – still", jetzt)
        return 0
    if vm_text is None:
        try:
            d, rc = vm_lesen(jetzt.date())
        except (OSError, subprocess.SubprocessError) as e:
            log(f"VM nicht lesbar ({type(e).__name__}) – keine Meldung", jetzt)
            return 3
    else:
        d, rc = vm_json(vm_text), 0
    if d is None:
        log(f"VM nicht lesbar (rc {rc}) – keine Meldung", jetzt)
        return 3
    treffer = auswerten(d.get("koepfe"))
    if not treffer:
        log(f"keine Fehlerfolge ≥ {AB_FOLGE} ({len(d.get('koepfe') or [])} Fehler heute"
            + ("" if d.get("ordner_da") else ", Ordner fehler noch nicht da") + ") – still", jetzt)
        return 0
    tag_iso = jetzt.date().isoformat()
    z = _mc.zustand_lesen(zustand_pfad)
    neu = neu_zu_melden(treffer, z, tag_iso)
    if not neu:
        log(f"schon gemeldet heute: {', '.join(sorted(treffer))} – still", jetzt)
        return 0
    text = "\n".join(meldung(h, treffer[h]) for h in neu)
    if not senden:
        log(f"PROBE (ohne --senden): {text}", jetzt)
        return 0
    ziel = ziel if ziel is not None else _mc.senf_ziel()
    if not ziel:
        log("SENF_GRUPPE nicht gefunden – keine Meldung", jetzt)
        return 4
    if not (sender or _mc.senden)(ziel, text):
        log(f"Meldung NICHT zugestellt ({', '.join(neu)})", jetzt)
        return 4
    eintrag = z.get(tag_iso) if isinstance(z.get(tag_iso), dict) else {}
    eintrag["gemeldet"] = sorted(set(eintrag.get("gemeldet", [])) | set(neu))
    z = {k: v for k, v in z.items() if k >= (jetzt.date() - dt.timedelta(days=14)).isoformat()}
    z[tag_iso] = eintrag
    _mc.zustand_schreiben(z, zustand_pfad)
    log("gemeldet: " + ", ".join(f"{h} ({treffer[h]['folge']} in Folge)" for h in neu), jetzt)
    return 0


def main(argv=None):
    a = argparse.ArgumentParser()
    a.add_argument("--senden", action="store_true")
    a.add_argument("--jetzt", default=None)
    a.add_argument("--vm-datei", default=None)
    x = a.parse_args(argv)
    jetzt = dt.datetime.fromisoformat(x.jetzt) if x.jetzt else dt.datetime.now()
    vm_text = open(x.vm_datei, encoding="utf-8").read() if x.vm_datei else None
    return lauf(jetzt, senden=x.senden, vm_text=vm_text)


if __name__ == "__main__":
    sys.exit(main())
