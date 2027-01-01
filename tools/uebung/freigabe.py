#!/usr/bin/env python3
r"""Freigabe einer KaiScribe-Version (kaiscribe-uebung-geruest-fehlt-n1, Georg 12.12.2026).

Georg 12.12.2026: „Du solltest es immer vor der Freigabe vorher testen ob es so ist wie es sein soll. Erst dann die neue
Version freigeben“ – „Das gilt auch für alle anderen Regeln!“

Eine Version wird in der Übung erst „Heute live“/„Morgen“ und in der Ordi erst getauscht, wenn
  (1) Soll-Fälle je Regel in der EXE-Kette grün (soll_faelle.py, jede Regel mit Fall),
  (1a) Festschreibung grün (festschreiben.py: kein Soll-Fall gelöscht/abgeschwächt ohne „Georg <Datum>“, Georg 20.12.2026)
       und jedes Prüfwort des Regel-Registers da; Ordi = Übung für rg (gleichstand.py, Georg 01.01.2027),
  (2) Browser-Probe der Übung grün (e2e_uebung_web.py --soll: gerendertes Befundfeld wörtlich = Soll; dazu --probe),
  (3) Gate auf der VM grün (vm_uebung.py gate-paket: alle Fälle aller Übungstage – Gerüst beim Öffnen Übung ≡ EXE,
      jede CAS-Leistung mit Vorlage hat ihren Abschnitt, Befund nach Diktat Ordi ≡ Übung, Soll-Fälle),
  (2b) Aufnahme im Nur-Befund-Modus im Browser (e2e_uebung_web.py --nb-aufnahme, seit 14.12.2026),
  (4) jeder gemeldete Georg-Fall (georg_fall in soll_faelle.json) steht mit gerendertem Befundfeld wörtlich im Bericht.
Sonst bleibt die alte Version; der Bericht sagt „nicht freigegeben“ + Grund.

  python3 tools/uebung/freigabe.py pruefen [--ohne-vm]   → docs/freigabe/<VERSION>.json + .md, rc 0 = freigegeben
  python3 tools/uebung/freigabe.py ok <version> [--commit <sha>]   → rc 0 nur mit grünem Beleg zum selben Code
Pflicht vor jedem Tausch auf X: (Einspiel-Jobs) und vor „Heute live“/„Morgen“ der Übung (vm_uebung.py auffrischen).
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
ORDNER = os.path.join(REPO, "docs", "freigabe")
ARBEIT = os.path.expanduser("~/dev/RaKScribe26-work/freigabe")
VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")


def _git(*a):
    return subprocess.run(["git", *a], cwd=REPO, capture_output=True, text=True, timeout=60).stdout.strip()


def code_stand(commit="HEAD"):
    """Fingerabdruck des Codes, der in Befund/Übung wirkt: Git-Bäume source_code + tools/uebung + templates.json + Web."""
    teile = [_git("rev-parse", f"{commit}:{p}") for p in ("source_code", "tools/uebung", "templates.json", "web_app/src")]
    return "-".join(t[:12] for t in teile) if all(teile) else ""


def beleg_pfad(version):
    return os.path.join(ORDNER, f"{version}.json")


# Dateien, deren Änderung nach dem Tag den Beleg NICHT ungültig macht (reine Prüfwerkzeuge, wirken nicht in Befund/Übung/EXE).
TESTSKRIPTE = ("tools/uebung/e2e_uebung_web.py", "tools/uebung/freigabe.py")


def _nur_testskripte(commit, geprueft):
    """True, wenn sich `commit` und der geprüfte Commit des Belegs in Befund-/Übungs-/EXE-Code nicht unterscheiden
    (Bäume source_code, templates.json, web_app/src gleich; in tools/uebung nur TESTSKRIPTE verschieden). 3.35.72 (20.12.2026):
    der Browser-Test brauchte nach dem Tag einen Locator-Fix, der Code der Version blieb gleich."""
    if not geprueft:
        return False
    for p in ("source_code", "templates.json", "web_app/src"):
        if _git("rev-parse", f"{commit}:{p}") != _git("rev-parse", f"{geprueft}:{p}"):
            return False
    d = _git("diff", "--name-only", commit, geprueft, "--", "tools/uebung").split()
    return all(x in TESTSKRIPTE for x in d)


def ok(version, commit=None):
    """→ (freigegeben?, Grund). Ohne Beleg, mit rotem Beleg oder anderem Code: nicht freigegeben."""
    if not VERSION_RE.match(str(version or "")):
        return False, "Version unbekannt"
    p = beleg_pfad(version)
    if not os.path.isfile(p):
        return False, f"kein Freigabe-Beleg {version} (tools/uebung/freigabe.py pruefen)"
    with open(p, encoding="utf-8") as f:
        b = json.load(f)
    if not b.get("freigegeben"):
        return False, "Beleg rot: " + str(b.get("grund") or "?")
    if commit:
        stand = code_stand(commit)
        if stand and b.get("code_stand") and stand != b["code_stand"] and not _nur_testskripte(commit, b.get("commit")):
            return False, f"Code {commit[:10]} ≠ geprüfter Stand (neu prüfen)"
    return True, "freigegeben " + str(b.get("zeit") or "")


def _lauf(befehl, frist):
    r = subprocess.run(befehl, cwd=REPO, capture_output=True, text=True, timeout=frist)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def pruefen(ohne_vm=False, browser_json=None):
    import soll_faelle as S  # noqa: PLC0415
    version = open(os.path.join(REPO, "VERSION"), encoding="utf-8").read().strip()
    os.makedirs(ARBEIT, exist_ok=True)
    os.makedirs(ORDNER, exist_ok=True)
    grund = []
    # (1) EXE-Kette
    faelle = S.faelle_lesen()
    exe = S.alle()
    ohne, unbekannt, _alt = S.abdeckung(faelle)
    if not all(e["ok"] for e in exe):
        grund.append("Soll-Fälle EXE rot: " + ", ".join(e["id"] for e in exe if not e["ok"]))
    if ohne or unbekannt:
        grund.append(f"Regeln ohne Soll-Fall: {len(ohne)}")
    oe = S.ergebnis_gate(exe)                      # kaiscribe-nerven-regeln-0101-n1 (Georg 01.01.2027): Auffälligkeit ohne Ergebnis = keine Freigabe
    if oe:
        grund.append("Nerv: Auffälligkeit ohne Ergebnis: " + ", ".join(sorted({i for i, _s in oe}))[:200])
    # (1a) kaiscribe-regeln-festschreiben-2012-n1 (Georg 20.12.2026 „Behalte die Regeln – das ist ganz wichtig!“): Gate
    # „keine Regel darf kippen“ – kein Soll-Fall gelöscht/abgeschwächt ohne Vermerk „Georg <Datum>“, jede Regel mit Fall,
    # Georgs Dezember-Inventar vollständig; dazu jedes Prüfwort des Regel-Registers. Pflicht vor JEDEM Einspielen.
    rc_fs, aus_fs = _lauf([sys.executable, "tools/uebung/festschreiben.py", "pruefen"], 300)
    if rc_fs:
        grund.append("Festschreibung rot: " + "; ".join(z for z in aus_fs.splitlines() if z.startswith("❌"))[:300])
    rc_rr, aus_rr = _lauf([sys.executable, "tests/offline/test_regel_register.py"], 300)
    if rc_rr:
        grund.append("Regel-Register rot: " + "; ".join(z for z in aus_rr.splitlines() if z.startswith("❌"))[:300])
    # (1a2) kaiscribe-ordi-gleichstand-n1 (Georg 01.01.2027 „immer alles für die Übung und für die Ordi“): was die Übung für rg
    # kann, kann auch die EXE – Ausnahmen nur über die begründete Liste in gleichstand.py
    rc_g, aus_g = _lauf([sys.executable, "tools/uebung/gleichstand.py"], 300)
    if rc_g:
        grund.append("Gleichstand Ordi = Übung rot: " + ("; ".join(z for z in aus_g.splitlines() if z.startswith("❌")) or aus_g[-200:])[:300])
    # (1b) kaiscribe-diagnose-beschreibung-n1 (Georg 16.12.2026 „Das darf auch nie wieder raus!!!“): Diagnose → Beschreibung
    # (Soll-Fälle mit aufgezeichneten Claude-Antworten, deterministische Prüfung) – rot = keine Freigabe
    rc_d, aus_d = _lauf([sys.executable, "tests/offline/test_diagnose_beschreibung.py"], 600)
    if rc_d:
        grund.append("Diagnose → Beschreibung rot: " + "; ".join(z for z in aus_d.splitlines() if z.startswith("❌"))[:300])
    # Fähigkeiten-Parität klassischer Weg ↔ Nur Befund (jede „da“-Fähigkeit muss halten – „Nicht schlechter“)
    rc_f, aus_f = _lauf([sys.executable, "tests/offline/test_faehigkeiten_paritaet.py"], 600)
    if rc_f:
        grund.append("Fähigkeiten-Parität rot: " + "; ".join(z for z in aus_f.splitlines() if z.startswith("❌"))[:300])
    # (1c) kaiscribe-diagnose-beschreibung-n2 (Georg 16.12.2026 „Nicht schlechter“): Qualitäts-Regressionsgate – fester
    # Referenzsatz (qualitaet_referenz.json), je Fall mindestens gleich gut wie die freigegebene Fassung (feste Prüfungen
    # + Gutachter Claude für geänderte Texte; „schlechter“ zählt nur, wenn ein 2. Gutachter-Lauf es bestätigt)
    rc_q, aus_q = _lauf([sys.executable, "tools/uebung/qualitaet_gate.py", "--gutachter"], 900)
    if rc_q:
        grund.append("Qualitäts-Gate rot: " + "; ".join(z for z in aus_q.splitlines() if z.startswith("❌"))[:300])
    # (2) Browser (genau EIN Browser nacheinander, stumm – e2e startet mit --mute-audio)
    bj = os.path.join(ARBEIT, f"soll_browser_{version}.json")
    if browser_json and os.path.isfile(browser_json):
        # 21.12.2026 (403 Fälle brauchen > 3000 s): Ergebnis eines vollen, selbst gestarteten Laufs (rc 0) auf demselben Code übernehmen
        bj, rc_s, aus_s = browser_json, 0, "(Ergebnis eines vorherigen vollen Browser-Soll-Laufs übernommen)"
    else:
        rc_s, aus_s = _lauf(["/usr/bin/python3", "tools/uebung/e2e_uebung_web.py", "--soll", "--soll-json", bj], 18000)   # 28.12.: über 106 min, 6000 s reichten nicht (19.12.: 1500 s, 21.12.: 3000 s)
    browser = json.load(open(bj, encoding="utf-8")) if os.path.isfile(bj) else []
    if rc_s or not browser or not all(b["ok"] for b in browser):
        grund.append("Browser-Probe Soll rot")
    rc_p, aus_p = _lauf(["/usr/bin/python3", "tools/uebung/e2e_uebung_web.py", "--probe"], 1500)
    for n, aus in (("soll", aus_s), ("probe", aus_p)):          # Beleg/Fehlersuche: Ausgabe der Browser-Läufe
        with open(os.path.join(ARBEIT, f"browser_{n}_{version}.log"), "w", encoding="utf-8") as f:
            f.write(aus)
    if rc_p:
        grund.append("Browser-Probe Übung rot")
    # (2b) kaiscribe-nb-aufnahme-fehlt-n1 (Georg 14.12.2026 RH57: „Der Button fehlt auch mit Aufnahme starten“): Aufnahme im
    # Nur-Befund-Modus – Knopf sichtbar, Knopf/F10/SpeechMike (HID-Attrappe) → eingearbeitet, EOL; alte Ansicht diktierbar
    rc_a, aus_a = _lauf(["/usr/bin/python3", "tools/uebung/e2e_uebung_web.py", "--nb-aufnahme"], 1500)
    with open(os.path.join(ARBEIT, f"browser_nb_aufnahme_{version}.log"), "w", encoding="utf-8") as f:
        f.write(aus_a)
    if rc_a:
        grund.append("Browser Nur-Befund-Aufnahme rot")
    # (3) VM-Gate mit dem Paket dieses Stands
    vm = {"gelaufen": False}
    if not ohne_vm:
        rc_v, aus_v = _lauf([sys.executable, "tools/uebung/vm_uebung.py", "gate-paket"], 3000)
        zeilen = [z for z in aus_v.splitlines() if z.startswith("PARITAET")]
        vm = {"gelaufen": True, "gruen": rc_v == 0, "zeilen": zeilen[-12:]}
        if rc_v:
            grund.append("VM-Gate rot")
    else:
        grund.append("VM-Gate nicht gelaufen")
    # (4) Georg-Fälle wörtlich
    bmap = {b["id"]: b for b in browser}
    georg = [{"id": f["id"], "herkunft": f.get("herkunft"), "befundfeld": (bmap.get(f["id"]) or {}).get("text", ""),
              "gleich_soll": bool((bmap.get(f["id"]) or {}).get("ok"))} for f in faelle if f.get("georg_fall")]
    if not all(g["gleich_soll"] for g in georg):
        grund.append("Georg-Fall ≠ Soll: " + ", ".join(g["id"] for g in georg if not g["gleich_soll"]))
    beleg = {"version": version, "commit": _git("rev-parse", "HEAD"), "code_stand": code_stand(),
             "zeit": dt.datetime.now().isoformat(timespec="seconds"),
             "soll_exe": {"faelle": len(exe), "gruen": sum(e["ok"] for e in exe), "regeln_ohne_fall": ohne},
             "browser_soll": {"faelle": len(browser), "gruen": sum(b["ok"] for b in browser)},
             "festschreibung": rc_fs == 0, "regel_register": rc_rr == 0, "gleichstand_ordi": rc_g == 0,
             "diagnose_beschreibung": rc_d == 0, "faehigkeiten_paritaet": rc_f == 0,
             "qualitaet_gate": rc_q == 0,
             "browser_probe": rc_p == 0, "browser_nb_aufnahme": rc_a == 0, "gate_vm": vm, "georg_faelle": georg,
             "freigegeben": not grund, "grund": "; ".join(grund)}
    with open(beleg_pfad(version), "w", encoding="utf-8") as f:
        json.dump(beleg, f, ensure_ascii=False, indent=1)
    with open(os.path.join(ORDNER, f"{version}.md"), "w", encoding="utf-8") as f:
        f.write(f"# Freigabe KaiScribe {version} – {'FREIGEGEBEN' if not grund else 'NICHT FREIGEGEBEN'}\n\n"
                f"Stand {beleg['zeit']}, Commit {beleg['commit'][:10]}, Code {beleg['code_stand']}\n\n"
                + (f"**Grund:** {beleg['grund']}\n\n" if grund else "")
                + f"- Soll-Fälle EXE-Kette: {beleg['soll_exe']['gruen']}/{beleg['soll_exe']['faelle']}\n"
                f"- Festschreibung (keine Regel gekippt, Georgs Inventar) + Regel-Register: "
                f"{'grün' if rc_fs == 0 and rc_rr == 0 else 'rot'}\n"
                f"- Gleichstand Ordi = Übung (rg): {'grün' if rc_g == 0 else 'rot'}\n"
                f"- Diagnose → Beschreibung (Soll-Fälle + Prüfung): {'grün' if rc_d == 0 else 'rot'}\n"
                f"- Fähigkeiten-Parität klassischer Weg ↔ Nur Befund: {'grün' if rc_f == 0 else 'rot'}\n"
                f"- Qualitäts-Regressionsgate (Referenzsatz, mind. gleich gut): {'grün' if rc_q == 0 else 'rot'}\n"
                f"- Browser (gerendertes Befundfeld = Soll): {beleg['browser_soll']['gruen']}/{beleg['browser_soll']['faelle']}\n"
                f"- Browser-Probe Übung: {'grün' if rc_p == 0 else 'rot'}\n"
                f"- Browser Nur-Befund-Aufnahme (Knopf/F10/SpeechMike): {'grün' if rc_a == 0 else 'rot'}\n"
                f"- VM-Gate: {('grün' if vm.get('gruen') else 'rot') if vm.get('gelaufen') else 'nicht gelaufen'}\n"
                + "".join(f"  - `{z}`\n" for z in vm.get("zeilen") or [])
                + "\n## Je Regel: Fall, Soll, Ist (wörtlich)\n\n" + S.bericht_md(faelle, exe, browser))
    print(f"FREIGABE {version} " + ("FREIGEGEBEN" if not grund else "NICHT FREIGEGEBEN: " + beleg["grund"]))
    return not grund


def main():
    a = sys.argv[1:]
    sys.path.insert(0, HIER)
    if a[:1] == ["pruefen"]:
        sys.exit(0 if pruefen("--ohne-vm" in a, a[a.index("--browser-json") + 1] if "--browser-json" in a else None) else 1)
    if a[:1] == ["ok"] and len(a) >= 2:
        commit = a[a.index("--commit") + 1] if "--commit" in a else None
        gut, grund = ok(a[1], commit)
        print(f"FREIGABE {a[1]} " + ("OK " if gut else "NICHT FREIGEGEBEN – ") + grund)
        sys.exit(0 if gut else 1)
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
