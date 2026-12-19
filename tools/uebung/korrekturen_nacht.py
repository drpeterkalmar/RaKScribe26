#!/usr/bin/env python3
r"""KaiScribe-Übung: Nachtlauf „Korrekturen einsammeln“ (kaiscribe-uebung-korrekturen-1912-n1, Georg 19.12.2026: „Fixiere
deine Regeln, sodass wir immer besser werden!“ – Georg drückt nur „Korrektur speichern“, Hermes wertet abends aus).

Läuft jeden Abend NACH dem Übungs-Auffrischen (Cron dca0d148f07b 20:45, ~40 min) – am Hetzner oder am Mac, nur lesen:
  1. `vm_uebung.py korrekturen --seit <JJJJMMTT> --json` (VM, als rakauto; am Hetzner ohne Vaultwarden über die interaktive
     Aufgabe) – je gespeicherter Korrektur Tag, RH, Kürzel, Version, Quelle (browser | word | markiert), Wort-Diff.
  2. Schon gemeldete Korrekturen (Schlüssel Tag:RH:Kürzel:Quelle:Zeit) merkt sich <aus-dir>/.kaiscribe_korrekturen_gesehen.json.
  3. Je neuer Korrektur: Soll-Fall-Kandidat (korrigierter Wortlaut = Georgs Wortlaut, NIE erfunden), Regel-Vorschläge:
     gelöschter Normalsatz (Satz aus templates.json → „Normalsatz raus bei Diagnose …“), Wort-Ersatz (alt → neu, Fehlhör-/
     Wortlaut-Kandidat), neuer Satz/Punkt, „markiert“ (Text unverändert gespeichert → Hinweis kommt per Sprachnachricht).
     Steht der Fall schon im Regel-Register (soll_faelle.json „herkunft“ nennt Tag/RH), wird das dazugeschrieben.
  4. Ausgabe: Markdown <aus-dir>/kaiscribe_korrekturen_<JJJJMMTT>.md (Standard ~/.hermes/cache/scratch) + eine Zeile
     `KORREKTUREN_NACHT neu=<n> markiert=<m> geaendert=<g> datei=<pfad>` auf stdout. Keine neuen → Datei mit „keine neuen“.

  python3 tools/uebung/korrekturen_nacht.py [--seit JJJJMMTT] [--aus-dir DIR] [--json-datei korr.json] [--datum JJJJMMTT]
Ohne --seit: die letzten 3 Tage. --json-datei: statt der VM eine gespeicherte Ausgabe von `korrekturen --json` (Test).
Exit 0 = Datei geschrieben (auch ohne neue), 1 = VM-Abruf fehlgeschlagen (Datei nennt den Fehler).
Wortlaute gehen NIE automatisch live – nur über Auftrag → Regel-Register + Soll-Fall + Gates.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
SOLL = os.path.join(REPO, "tests", "regel_register", "soll_faelle.json")
TEMPLATES = os.path.join(REPO, "templates.json")
GESEHEN = ".kaiscribe_korrekturen_gesehen.json"


def _lies(p, standard):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return standard


def vm_abrufen(seit):
    """→ (liste | None, fehlertext)."""
    env = dict(os.environ)
    if sys.platform != "darwin":
        env.setdefault("VM_SSH_HOST", "dexa-vm-admin")      # Hetzner: VM über den Admin-Schlüssel
    try:
        r = subprocess.run([sys.executable, os.path.join(HIER, "vm_uebung.py"), "korrekturen", "--seit", seit, "--json"],
                           capture_output=True, text=True, timeout=900, env=env, cwd=REPO)
    except subprocess.TimeoutExpired:
        return None, "Zeitüberschreitung beim VM-Abruf"
    for z in reversed(r.stdout.splitlines()):
        if z.lstrip().startswith("["):
            try:
                return json.loads(z), ""
            except ValueError:
                break
    return None, ("VM-Abruf ohne Ergebnis (rc=%s): " % r.returncode) + (r.stdout + r.stderr).strip()[-300:]


def _norm(t):
    return re.sub(r"\s+", " ", re.sub(r"[^\wäöüßÄÖÜ ]", " ", t or "")).strip().lower()


def normalsaetze(templates=None):
    """Alle Normalsätze der Vorlagen (normalisiert) – für „gelöschter Normalsatz“."""
    t = templates if templates is not None else _lies(TEMPLATES, {})
    out = set()
    for v in (t or {}).values():
        body = v.get("body", "") if isinstance(v, dict) else str(v)
        for s in re.split(r"(?<=[.!?])\s+|\n", body):
            n = _norm(s)
            if len(n.split()) >= 4:
                out.add(n)
    return out


def bloecke(diff):
    """Wort-Diff [[op, text]…] → [(entfernt, neu)] je zusammenhängender Änderung."""
    out, ent, neu = [], [], []
    for op, t in diff or []:
        if op == "=":
            if ent or neu:
                out.append((" ".join(ent).strip(), " ".join(neu).strip()))
                ent, neu = [], []
            continue
        (ent if op == "-" else neu).append(t.replace("\n", " ⏎ "))
    if ent or neu:
        out.append((" ".join(ent).strip(), " ".join(neu).strip()))
    return out


def korrigiert_text(diff):
    """Korrigierter Wortlaut aus dem Wort-Diff (gleich + neu) – Georgs Wortlaut für den Soll-Fall-Kandidaten."""
    return " ".join(t for op, t in diff or [] if op in ("=", "+")).replace(" \n ", "\n").replace("\n ", "\n").strip()


def vorschlaege(x, normal):
    """Regel-Vorschläge einer Korrektur → [(art, text)]."""
    out = []
    for ent, neu in bloecke(x.get("diff")):
        n = _norm(ent)
        if ent and not neu and n and any(n in s or s in n for s in normal if len(s) > 15):
            out.append(("normalsatz_geloescht", f"Normalsatz gelöscht: „{ent}“ → Regel „Normalsatz raus bei …“ prüfen "
                                                f"(welche Diagnose steht im Fall?)"))
        elif ent and neu and len(ent.split()) <= 4 and len(neu.split()) <= 4:
            out.append(("wort_ersetzt", f"Wort ersetzt: „{ent}“ → „{neu}“ (Fehlhör-/Wortlaut-Kandidat)"))
        elif ent and neu:
            out.append(("umformuliert", f"Umformuliert: „{ent[:200]}“ → „{neu[:200]}“"))
        elif ent:
            out.append(("entfernt", f"Entfernt: „{ent[:200]}“"))
        else:
            out.append(("neu", f"Neu geschrieben: „{neu[:200]}“"))
    return out


def soll_treffer(x, faelle=None):
    """Soll-Fälle, deren Herkunft diesen Übungsfall nennt (RH + Tag als TT.MM. oder JJJJMMTT)."""
    faelle = faelle if faelle is not None else _lies(SOLL, {}).get("faelle", [])
    tag = str(x.get("tag") or "")
    tt = f"{tag[6:8]}.{tag[4:6]}." if len(tag) == 8 else tag
    rh = re.escape(str(x.get("rh") or ""))
    rx = re.compile(rf"(?<![A-Za-z]){rh}(?!\d)")
    return [f["id"] for f in faelle if rx.search(f.get("herkunft") or "") and (tt in (f.get("herkunft") or "") or
                                                                              tag in (f.get("herkunft") or "") or
                                                                              f.get("kuerzel") == x.get("kuerzel"))]


def schluessel(x):
    return ":".join(str(x.get(k) or "") for k in ("tag", "rh", "kuerzel", "quelle", "zeit"))


def bericht(neu, datum, fehler="", normal=None, faelle=None):
    normal = normal if normal is not None else normalsaetze()
    mark = [x for x in neu if x.get("quelle") == "markiert"]
    geae = [x for x in neu if x.get("quelle") != "markiert"]
    z = [f"# KaiScribe-Übung – neue Korrekturen {datum[6:8]}.{datum[4:6]}.{datum[:4]}", "",
         "Quelle: `tools/uebung/korrekturen_nacht.py` (Nachtlauf nach dem Übungs-Auffrischen). Nur lesen; Wortlaute gehen nie "
         "automatisch live – je Punkt Auftrag → Regel-Register (wörtlich, Datum) + Soll-Fall (rg UND kp, Regel "
         "kp-mitverbessern-1912) + Gates.", "",
         f"**Neu: {len(neu)}** (geändert {len(geae)}, nur markiert {len(mark)})", ""]
    if fehler:
        z += [f"**FEHLER beim Abruf:** {fehler}", ""]
    if not neu and not fehler:
        z += ["Keine neuen Korrekturen – kein Auftrag nötig.", ""]
    for x in geae + mark:
        kopf = f"## {x.get('tag')} {x.get('rh')} {x.get('kuerzel')} (v{x.get('version', '?')}, {x.get('quelle')}, {x.get('zeit', '')})"
        z += [kopf, ""]
        treffer = soll_treffer(x, faelle)
        if treffer:
            z.append(f"- Schon im Regel-Register (Soll-Fälle): {', '.join(treffer[:8])}")
        if x.get("quelle") == "markiert":
            z += ["- Text unverändert gespeichert = Fall markiert. Georgs Hinweis kommt per Sprachnachricht → mit diesem Fall "
                  "zusammen beauftragen (Diktat/Abgabe: VM `schreibplatz\\<Tag>\\<kürzel>\\<RH>.json`, Ablage `X:\\KaiScribe-Übung`).", ""]
            continue
        zz = x.get("zahlen") or {}
        z.append(f"- Wörter entfernt {zz.get('fehlt', 0)}, neu {zz.get('neu', 0)}, gleich {zz.get('gleich', 0)}")
        for art, t in vorschlaege(x, normal):
            z.append(f"- [{art}] {t}")
        z += ["- Soll-Fall-Kandidat (korrigierter Wortlaut, wörtlich übernehmen – nicht glätten):", "", "```",
              korrigiert_text(x.get("diff")), "```", ""]
    z += ["## Vorschlag für Hermes", "",
          ("Ein Auftrag „kaiscribe-uebung-korrekturen-<Datum>“: je geänderter Korrektur Regel bauen (eindeutig, ohne neuen "
           "Wortlaut) oder Rückfrage an Georg sammeln; markierte Fälle mit der passenden Sprachnachricht zusammenführen."
           if neu else "Nichts zu tun."), ""]
    return "\n".join(z)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--seit", default=None)
    ap.add_argument("--aus-dir", default=os.path.expanduser("~/.hermes/cache/scratch"))
    ap.add_argument("--json-datei", default=None)
    ap.add_argument("--datum", default=None)
    a = ap.parse_args(argv)
    heute = dt.date.today()
    datum = a.datum or heute.strftime("%Y%m%d")
    seit = a.seit or (heute - dt.timedelta(days=3)).strftime("%Y%m%d")
    if not re.fullmatch(r"\d{8}", seit) or not re.fullmatch(r"\d{8}", datum):
        sys.exit("--seit/--datum JJJJMMTT")
    if a.json_datei:
        liste, fehler = _lies(a.json_datei, None), ""
        if liste is None:
            fehler = "JSON-Datei nicht lesbar"
    else:
        liste, fehler = vm_abrufen(seit)
    os.makedirs(a.aus_dir, exist_ok=True)
    gp = os.path.join(a.aus_dir, GESEHEN)
    gesehen = set(_lies(gp, []))
    neu = [x for x in (liste or []) if schluessel(x) not in gesehen]
    pfad = os.path.join(a.aus_dir, f"kaiscribe_korrekturen_{datum}.md")
    with open(pfad, "w", encoding="utf-8") as f:
        f.write(bericht(neu, datum, fehler))
    if liste is not None:
        with open(gp, "w", encoding="utf-8") as f:
            json.dump(sorted(gesehen | {schluessel(x) for x in liste}), f, ensure_ascii=False, indent=0)
    mark = sum(1 for x in neu if x.get("quelle") == "markiert")
    print(f"KORREKTUREN_NACHT neu={len(neu)} markiert={mark} geaendert={len(neu) - mark} datei={pfad}"
          + (f" FEHLER={fehler[:120]}" if fehler else ""), flush=True)
    return 1 if liste is None else 0


if __name__ == "__main__":
    sys.exit(main())
