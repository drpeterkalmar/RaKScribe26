#!/usr/bin/env python3
r"""Fehlhör-Liste lernt nachts (kaiscribe-fehlhoer-lernen-n1, Peter 06.12.2026) – Nachtlauf am Hetzner, Cron 04:00.

  python3 nacht.py lauf [--seit JJJJMMTT] [--trocken] [--ohne-push] [--ohne-x] [--x-immer]
  python3 nacht.py stand            X:-Liste + letzter Lauf (nur lesen)
  python3 nacht.py zurueck          Rückweg: X:-Liste auf die Sicherung davor (bzw. weg → EXE nimmt die gebündelte)

Ablauf „lauf“:
  1. eigene Arbeitskopie (W/repo, nur für diesen Lauf) auf origin/main.
  2. VM (rakauto, nur lesen): tools/fehlhoer/vm_sammeln.py mit der aktuellen Liste → Kandidaten (Wortpaare, Zähler,
     maskierte Kurz-Kontexte) + Rückfall gelernter Regeln. Texte/Audio bleiben auf der VM.
  3. Urteil je Kandidat per Claude Sonnet 5.6 medium, Konto A (claude_llm, Abo), nur maskierte Kurz-Kontexte –
     „Fehlhörer / inhaltlich / Schreibweise / unklar“. Ohne Urteil keine neue Regel (nächste Nacht wieder).
     Dazu je Arzt im Zweig "person" (nur rg) die persönlichen Hörfehler aus Wortlautliste, Übung und Ordi (person_lernen.py);
     schon beurteilte Paare werden gemerkt (W/person_urteile.json) und nicht jede Nacht neu gefragt.
  4. kern.einordnen (auto nur eindeutig, sonst hint) + Rückfall → misheard_words.json (version hoch, source „auto-lernen
     JJJJ-MM-TT (n×, kp/rg)“), misheard_tests.json (Testfall je neuer auto-Regel), misheard_aenderungen.md.
  5. Gates (misheard_test.py PY+TS, test_fehlhoer_lernen.py) – rot → nichts übernehmen, Kanban „tun“.
  6. Commit + Push nach main (Push-Sperre push-RaKScribe26) → GitHub Tests → Pages (Web-Bundle) von selbst.
  7. X:\KaiScribe\Programm\misheard_words.json (neben KaiScribe.exe; die EXE nimmt beim nächsten Start die höchste
     version) – nur außerhalb der Ordi-Zeit (Sa/So, Mo–Fr 20:30–06:15; Mo 06:30–09:30 nie). hint-Regeln erst, wenn
     die EXE an den PCs sie kennt (Logzeile „… hint-Regeln aus …“), sonst ohne sie.
Notschalter: W/aus.txt → nichts tun. Protokoll: W/nacht.log, Stand: W/stand.json.
"""
import argparse
import datetime as dt
import fcntl
import json
import os
import re
import shutil
import subprocess
import sys
import time

W = os.environ.get("FH_WORK") or os.path.expanduser("~/cj/work/kaiscribe-fehlhoer-nacht")
REPO_URL = "https://github.com/drpeterkalmar/RaKScribe26.git"
VM_DIR = r"C:\RaK\einrichtung\fehlhoer"
VM_SCP = "dexa-rakauto:C:/RaK/einrichtung/fehlhoer/"
X_ZIEL = r"X:\KaiScribe\Programm\misheard_words.json"
NODE = os.path.expanduser("~/.local/node/bin")
KANBAN = os.path.expanduser("~/.hermes/scripts/kanban.py")
LLM = os.path.expanduser("~/.hermes/scripts")
URTEIL_MODELL = "claude-sonnet-5-6"
SEIT_ERSTLAUF = "20261110"
MAX_URTEILE = 40


def log(text):
    z = time.strftime("%Y-%m-%d %H:%M:%S ") + text
    print(z, flush=True)
    os.makedirs(W, exist_ok=True)
    with open(os.path.join(W, "nacht.log"), "a", encoding="utf-8") as f:
        f.write(z + "\n")


def sh(cmd, cwd=None, timeout=600, check=True, env=None, inp=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=env, input=inp)
    if check and r.returncode:
        raise RuntimeError(f"{' '.join(cmd[:4])} rc={r.returncode}: {(r.stderr or r.stdout)[-400:]}")
    return r


def zeit_erlaubt(jetzt=None):
    """X: nur außerhalb der Ordi-Zeit umstellen: Sa/So ganztags, Mo–Fr 20:30–06:15 (Mo 06:30–09:30 sowieso nie)."""
    t = jetzt or dt.datetime.now()
    if t.weekday() >= 5:
        return True
    m = t.hour * 60 + t.minute
    return m >= 20 * 60 + 30 or m < 6 * 60 + 15


# ── Arbeitskopie ─────────────────────────────────────────────────────────────────────────────────────────────────────
def repo():
    if os.environ.get("FH_REPO"):   # Probe aus einer Arbeitskopie (kein fetch/reset, kein Push ohne --ohne-push prüfen!)
        return os.environ["FH_REPO"]
    r = os.path.join(W, "repo")
    if not os.path.isdir(os.path.join(r, ".git")):
        sh(["git", "clone", "-q", REPO_URL, r], timeout=900)
    sh(["git", "fetch", "-q", "origin", "main"], cwd=r, timeout=300)
    sh(["git", "checkout", "-q", "-B", "nacht", "origin/main"], cwd=r)
    sh(["git", "reset", "-q", "--hard", "origin/main"], cwd=r)
    sh(["git", "clean", "-fdq"], cwd=r)
    return r


# ── VM ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
def vm_lauf(r, skript, args=(), frist=600):
    env = dict(os.environ, VM_TIMEOUT=str(frist))
    out = sh([sys.executable, os.path.join(r, "tools", "vm", "x_lauf_hetzner.py"), VM_DIR + "\\" + skript, *args],
             timeout=frist + 120, check=False, env=env)
    t = out.stdout
    if "FH_JSON_BEGIN" not in t:
        raise RuntimeError(f"VM {skript}: keine Antwort (rc={out.returncode}) {(out.stderr or t)[-300:]}")
    return json.loads(t.split("FH_JSON_BEGIN", 1)[1].split("FH_JSON_END", 1)[0])


def vm_hochladen(r, extra=()):
    sh(["ssh", "-o", "BatchMode=yes", "dexa-rakauto", f"if not exist {VM_DIR} mkdir {VM_DIR}"], timeout=60, check=False)
    dateien = [os.path.join(r, "tools", "fehlhoer", x) for x in ("kern.py", "person_lernen.py", "vm_sammeln.py", "vm_verteilen.py")]
    dateien += [os.path.join(r, "source_code", "misheard.py"), os.path.join(r, "misheard_words.json"),
                os.path.join(r, "tools", "vm", "x_lauf_huelle.ps1")]
    sh(["scp", "-q", "-o", "BatchMode=yes", *dateien, *extra, VM_SCP], timeout=300)
    # x_lauf_hetzner ruft die Hülle unter frogdiag auf (dort liegt sie seit 20.11.) – gleiche Fassung sicherstellen
    sh(["scp", "-q", "-o", "BatchMode=yes", os.path.join(r, "tools", "vm", "x_lauf_huelle.ps1"),
        "dexa-rakauto:C:/RaK/einrichtung/frogdiag/"], timeout=120, check=False)


# ── Urteil (Regel 6: Sonnet 5.5 medium, Konto A, maskiert) ──────────────────────────────────────────────────────────
URTEIL_SYSTEM = """Du prüfst Kandidaten für die Fehlhör-Liste einer medizinischen Spracherkennung (Radiologie-Diktate, Deutsch, Österreich).
Je Kandidat: was die Spracherkennung GEHÖRT hat und was im vom Arzt vidierten ENDTEXT an dieser Stelle steht, dazu
maskierte Satzstücke (⟦…⟧/# = entfernte Namen/Zahlen, [[…]] = die Stelle). Zwischen Spracherkennung und Endtext lag
eine KI-Formatierung mit Vorlagen – nicht jede Abweichung ist ein Hörfehler.
Urteile je Kandidat genau eines:
- "fehlhoerer": Die Spracherkennung hat ein gesprochenes Wort/Wortteil falsch verstanden (klingt ähnlich, z. B.
  "Szene Partie" statt "Tendinopathie", "Bandscheinfach" statt "Bandscheibenfach"); der Endtext hat das gemeinte Wort.
- "inhaltlich": Arzt oder KI haben Inhalt/Wortwahl geändert (Synonym, Vorlagentext, andere Seite/Zahl/Graduierung,
  Verneinung, Ergänzung, Umformulierung).
- "schreibweise": nur Schreibvariante (lateinisch/deutsch, Bindestrich, Beugung, Groß/Klein).
- "unklar": nicht sicher zu entscheiden.
Im Zweifel nie "fehlhoerer". Antworte NUR mit JSON: [{"id": 1, "urteil": "...", "grund": "≤ 12 Wörter"}]"""


def _sauber(text):
    """Letzte Sicherung vor dem Hinausgehen: keine Ziffernfolge ≥ 5, kein Datum, kein @."""
    return not re.search(r"\d{5,}|\b\d{1,2}\.\d{1,2}\.|@", text)


def urteilen(kand, llm=None):
    """→ {i: urteil} für die ersten MAX_URTEILE Kandidaten; Fehler → {} (dann keine neuen Regeln)."""
    if not kand:
        return {}
    teile = []
    for i, k in enumerate(kand[:MAX_URTEILE], 1):
        ks = "\n".join(f"   gehört: {c['gehoert']}\n   Endtext: {c['endtext']}" for c in k.get("kontexte", [])[:3])
        teile.append(f"{i}. GEHÖRT „{k['hear']}“ → ENDTEXT „{k['mean']}“ ({k['n']} Diktate)\n{ks}")
    prompt = "Kandidaten:\n\n" + "\n\n".join(teile)
    if not _sauber(prompt):
        log("URTEIL gesperrt: Ziffern-/Datumsrest im Prompt")
        return {}
    if llm is None:
        os.environ.update(CLAUDE_LLM_WEICHE="0", CLAUDE_CRON_EFFORT="medium",
                          CLAUDE_LLM_TOKEN_FILE=os.path.expanduser("~/cj/secrets/claude-a-token"))
        sys.path.insert(0, LLM)
        import claude_llm   # noqa: E402

        def llm(system, text):
            d = claude_llm.chat_completions({"model": URTEIL_MODELL, "max_tokens": 4000, "messages": [
                {"role": "system", "content": system}, {"role": "user", "content": text}]}, job="fehlhoer-lernen")
            return d["choices"][0]["message"]["content"]
    try:
        antwort = llm(URTEIL_SYSTEM, prompt)
        m = re.search(r"\[.*\]", antwort, re.S)
        liste = json.loads(m.group(0)) if m else []
    except Exception as e:   # noqa: BLE001
        log(f"URTEIL Fehler: {type(e).__name__}: {str(e)[:200]}")
        return {}
    out = {}
    for x in liste:
        try:
            i, u = int(x["id"]), str(x["urteil"]).strip().lower()
        except (KeyError, TypeError, ValueError):
            continue
        if u in ("fehlhoerer", "inhaltlich", "schreibweise", "unklar") and 1 <= i <= min(len(kand), MAX_URTEILE):
            out[i - 1] = (u, str(x.get("grund") or "")[:120])
    return out


# ── Einbau ───────────────────────────────────────────────────────────────────────────────────────────────────────────
def fachwoerter(r):
    try:
        ph = json.load(open(os.path.join(r, "phrases.json"), encoding="utf-8"))
    except Exception:
        return frozenset()
    s = set()
    for k in ("chirp", "medical_exe", "medical_web", "chirp_sm"):
        for p in ph.get(k) or []:
            if isinstance(p, str):
                s.add(p.lower())
    return frozenset(s)


def aenderungen_md(r, version, alt, prot, zahl, ergebnis):
    p = os.path.join(r, "misheard_aenderungen.md")
    kopf = ("# Fehlhör-Liste – Änderungsprotokoll (misheard_words.json)\n\nNeueste oben. Nachtlauf `tools/fehlhoer/nacht.py` "
            "(kaiscribe-fehlhoer-lernen-n1): auto = wird ersetzt, hint = nur rote Prüfzeile.\n")
    alt_text = open(p, encoding="utf-8").read() if os.path.exists(p) else kopf
    rest = alt_text[len(kopf):] if alt_text.startswith(kopf) else "\n" + alt_text
    block = (f"\n## {version} ({time.strftime('%Y-%m-%d %H:%M')}, vorher {alt})\n"
             f"Grundlage: {ergebnis.get('paare')} Diktate mit Chirp-Text ({ergebnis.get('paare_kuerzel')}), "
             f"{ergebnis.get('von')} bis {ergebnis.get('bis')}; {len(ergebnis.get('kandidaten') or [])} Kandidaten. "
             f"Neu auto {zahl['neu_auto']}, neu hint {zahl['neu_hint']}, auf hint {zahl['auf_hint']}, "
             f"entfernt {zahl['entfernt']}.\n" + "\n".join(prot) + "\n")
    open(p, "w", encoding="utf-8").write(kopf + block + rest)


def gates(r):
    env = dict(os.environ, PATH=NODE + ":" + os.environ.get("PATH", ""))
    for t in ("tests/offline/misheard_test.py", "tests/offline/test_fehlhoer_lernen.py", "tests/offline/test_hoerfehler_person.py"):
        x = sh([sys.executable, t], cwd=r, timeout=300, check=False, env=env)
        if x.returncode:
            return f"{t} rot: {(x.stdout + x.stderr)[-300:]}"
    return None


def pushen(r, nachricht):
    sh(["git", "add", "misheard_words.json", "misheard_tests.json", "misheard_aenderungen.md"], cwd=r)
    sh(["git", "-c", "user.name=KaiScribe Fehlhör-Nachtlauf", "-c", "user.email=dr.peter.kalmar@gmail.com", "commit", "-q",
        "-m", nachricht], cwd=r)
    env = dict(os.environ, CLAUDE_JOB_HOME=os.path.expanduser("~/cj/state"), CLAUDE_JOB_SPERRE_SSH="mac-werkbank",
               CLAUDE_JOB_SPERRE_FALLBACK="1", CLAUDE_JOB_STANDBY="1", CLAUDE_JOB_NAME="fehlhoer-nachtlauf")
    for versuch in range(3):
        sh(["git", "fetch", "-q", "origin", "main"], cwd=r, timeout=300)
        sh(["git", "rebase", "-q", "origin/main"], cwd=r, timeout=300)
        x = sh(["python3", os.path.expanduser("~/cj/bin/claude_job.py"), "sperre", "push-RaKScribe26", "--warte", "15",
                "--", "git", "push", "-q", "origin", "HEAD:main"], cwd=r, timeout=1200, check=False, env=env)
        if x.returncode == 0:
            return sh(["git", "rev-parse", "--short", "HEAD"], cwd=r).stdout.strip()
        log(f"PUSH Versuch {versuch + 1} rc={x.returncode}: {(x.stderr or x.stdout)[-200:]}")
        time.sleep(30)
    raise RuntimeError("Push nach 3 Versuchen nicht möglich")


def x_verteilen(r, daten, hint_erlaubt):
    sys.path.insert(0, os.path.join(r, "tools", "fehlhoer"))
    import kern
    xd = kern.fuer_x(daten, hint_erlaubt)
    p = os.path.join(W, "x_liste.json")
    kern.schreiben_json(p, xd)
    sh(["scp", "-q", "-o", "BatchMode=yes", p, VM_SCP], timeout=120)
    return vm_lauf(r, "vm_verteilen.py", ["verteilen", VM_DIR + "\\x_liste.json"], 300)


def kanban(text):
    try:
        sh(["python3", KANBAN, "neu", text, "--tun"], timeout=60, check=False)
    except Exception:   # noqa: BLE001
        pass


def stand_schreiben(d):
    with open(os.path.join(W, "stand.json"), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


def person_lauf(r, e, daten, fw, keep, merken=True):
    """Persönliche Hörfehler einbauen → (daten, protokoll, zahl). Fehler hier halten den übrigen Nachtlauf nicht auf."""
    import kern
    import person_lernen as PL
    datei = os.path.join(W, "person_urteile.json")
    try:
        gemerkt = json.load(open(datei, encoding="utf-8"))
    except (OSError, ValueError):
        gemerkt = {}
    prot, summe = [], {"neu_auto": 0, "neu_hint": 0, "auf_hint": 0, "entfernt": 0}
    for kz, x in (e.get("person") or {}).items():
        if x.get("fehler"):
            log(f"PERSON {kz}: {x['fehler']}")
        if not isinstance((daten.get("person") or {}).get(kz), dict):
            continue
        schl = lambda k: f"{kz}|{k['hear']}|{k['mean']}|{k['n']}"  # noqa: E731
        kand = [k for k in x.get("kandidaten") or [] if schl(k) not in gemerkt][:PL.MAX_JE_ARZT]
        regeln, neu = daten["person"][kz].get("rules") or [], []
        for i, (urteil, grund) in (urteilen(kand) if kand else {}).items():
            k = kand[i]
            mode, gr = PL.einordnen(k, urteil, regeln + daten["rules"], fw, keep)
            gemerkt[schl(k)] = [urteil, mode, time.strftime("%Y-%m-%d")]
            log(f"PERSON {kz} {k['quelle']} {k['n']}× „{k['hear']}“ → „{k['mean']}“: {urteil} ({grund}) → {mode or '-'} {gr}")
            if mode:
                neu.append({"kand": k, "mode": mode, "gruende": gr, "urteil": urteil})
        rueck = {i: z for z in x.get("rueckfall") or [] for i, rr in enumerate(regeln)
                 if rr.get("hear") == z.get("hear") and rr.get("mean") == z.get("mean")}
        daten, p1, z1 = PL.einbauen(daten, kz, neu, rueck)
        prot += p1
        for k in summe:
            summe[k] += z1[k]
    if merken:
        with open(datei, "w", encoding="utf-8") as f:
            json.dump(gemerkt, f, ensure_ascii=False, indent=1)
    return daten, prot, summe


def lauf(a):
    if os.path.exists(os.path.join(W, "aus.txt")):
        log("Notschalter aus.txt – nichts getan")
        return 0
    if a.nur_wenn_offen:   # Wiederholung (05:15): nur, wenn der 04:00-Lauf heute nicht ok war
        try:
            s0 = json.load(open(os.path.join(W, "stand.json"), encoding="utf-8"))
            if s0.get("ok") and str(s0.get("start", "")).startswith(time.strftime("%Y-%m-%d")):
                return 0
        except Exception:   # noqa: BLE001
            pass
    st = {"start": time.strftime("%Y-%m-%d %H:%M:%S"), "ok": False}
    r = repo()
    sys.path.insert(0, os.path.join(r, "tools", "fehlhoer"))
    import kern
    alt = json.load(open(os.path.join(r, "misheard_words.json"), encoding="utf-8"))
    st["liste_vorher"] = alt.get("version")
    erst = not os.path.exists(os.path.join(W, "erstlauf_ok"))
    seit = a.seit or (SEIT_ERSTLAUF if erst else (dt.date.today() - dt.timedelta(days=89)).strftime("%Y%m%d"))
    vm_hochladen(r)
    e = vm_lauf(r, "vm_sammeln.py", ["--seit", seit], 900)
    if e.get("fehler"):
        raise RuntimeError("VM: " + e["fehler"])
    kand = e.get("kandidaten") or []
    st.update({k: e.get(k) for k in ("paare", "paare_kuerzel", "von", "bis", "hint_exe", "verworfen_name")})
    st["kandidaten"] = len(kand)
    log(f"VM: {e.get('paare')} Diktate {e.get('paare_kuerzel')} {e.get('von')}–{e.get('bis')}, {len(kand)} Kandidaten, "
        f"Rückfall-Regeln {len(e.get('rueckfall') or [])}, EXE kennt hint: {e.get('hint_exe')}")
    urteile = urteilen(kand) if kand else {}
    st["urteile"] = {k: v[0] for k, v in urteile.items()}
    keep = [c for c in json.load(open(os.path.join(r, "misheard_tests.json"), encoding="utf-8"))["cases"]
            if c.get("in") == c.get("out")]
    fw = fachwoerter(r)
    neu, beispiele = [], []
    for i, k in enumerate(kand):
        u = urteile.get(i, (None, ""))
        mode, gr = kern.einordnen(k, u[0], alt["rules"], fw, keep)
        log(f"KANDIDAT {k['n']}× {k['kuerzel']} „{k['hear']}“ → „{k['mean']}“: Urteil {u[0]} ({u[1]}) → {mode or '-'} {gr}")
        if mode:
            neu.append({"kand": k, "mode": mode, "gruende": gr, "urteil": u[0]})
    # Rückfall: Schlüssel gehört+Ziel → Index in der aktuellen Liste
    rueck = {}
    for z in e.get("rueckfall") or []:
        for idx, rr in enumerate(alt["rules"]):
            if rr.get("hear") == z.get("hear") and rr.get("mean") == z.get("mean"):
                rueck[idx] = z
    neu_d, prot, zahl = kern.einbauen(alt, neu, rueck)
    try:
        neu_d, p1, z1 = person_lauf(r, e, neu_d, fw, keep, merken=not a.trocken)
        prot, st["person"] = prot + p1, z1
        zahl = {k: v + z1[k] for k, v in zahl.items()}
    except Exception as f1:   # noqa: BLE001
        log(f"PERSON Fehler: {type(f1).__name__}: {str(f1)[:200]}")
    st["aenderungen"] = zahl
    st["protokoll"] = prot
    for z in prot:
        log("EINBAU " + z)
    geaendert = neu_d.get("version") != alt.get("version")
    if geaendert and not a.trocken:
        kern.schreiben_json(os.path.join(r, "misheard_words.json"), neu_d)
        tests = json.load(open(os.path.join(r, "misheard_tests.json"), encoding="utf-8"))
        kern.schreiben_json(os.path.join(r, "misheard_tests.json"), kern.testfaelle_ergaenzen(tests, neu_d, alt))
        aenderungen_md(r, neu_d["version"], alt.get("version"), prot, zahl, e)
        rot = gates(r)
        if rot:
            log("GATES rot – nichts übernommen: " + rot)
            kanban(f"Fehlhör-Nachtlauf: Gates rot, Liste {neu_d['version']} nicht übernommen – Log {W}/nacht.log")
            sh(["git", "checkout", "--", "."], cwd=r)
            st["fehler"] = "gates rot"
            stand_schreiben(st)
            return 1
        if not a.ohne_push:
            n = (f"Fehlhör-Liste {neu_d['version']}: auto-lernen {zahl['neu_auto']} auto, {zahl['neu_hint']} hint neu, "
                 f"{zahl['auf_hint']} auf hint, {zahl['entfernt']} entfernt ({e.get('paare')} Diktate)")
            st["commit"] = pushen(r, n + "\n\nNachtlauf tools/fehlhoer/nacht.py (kaiscribe-fehlhoer-lernen-n1)")
            log(f"PUSH {st['commit']} {n}")
    elif not geaendert:
        log("Keine Änderung an der Liste")
    daten = neu_d if (geaendert and not a.trocken) else alt
    st["liste"] = daten.get("version")
    if a.ohne_x or a.trocken:
        log("X: übersprungen (Schalter)")
    elif not (zeit_erlaubt() or a.x_immer):
        log("X: nicht in der Ordi-Zeit – nächste Nacht")
    else:
        x = x_verteilen(r, daten, bool(e.get("hint_exe")))
        st["x"] = x
        log(f"X: {x}")
        if x.get("fehler"):
            raise RuntimeError("X: " + x["fehler"])
    if not (a.trocken or a.ohne_x):     # Übung: gleiche Liste, wirkt dort sofort (misheard.person_regeln liest bei Änderung neu)
        kern.schreiben_json(os.path.join(W, "uebung_liste.json"), daten)
        sh(["scp", "-q", "-o", "BatchMode=yes", os.path.join(W, "uebung_liste.json"), VM_SCP], timeout=120)
        st["uebung"] = vm_lauf(r, "vm_verteilen.py", ["uebung", VM_DIR + "\\uebung_liste.json"], 300)
        log(f"ÜBUNG: {st['uebung']}")
    st["ok"] = True
    st["ende"] = time.strftime("%Y-%m-%d %H:%M:%S")
    stand_schreiben(st)
    if erst and not a.trocken:
        open(os.path.join(W, "erstlauf_ok"), "w").write(st["ende"] + "\n")
    return 0


def main():
    p = argparse.ArgumentParser()
    p.add_argument("befehl", choices=("lauf", "stand", "zurueck"))
    p.add_argument("--seit")
    p.add_argument("--trocken", action="store_true")
    p.add_argument("--ohne-push", action="store_true")
    p.add_argument("--ohne-x", action="store_true")
    p.add_argument("--nur-wenn-offen", action="store_true", help="nur, wenn heute noch kein Lauf ok war")
    p.add_argument("--x-immer", action="store_true", help="X: auch in der Ordi-Zeit (nur von Hand, nie im Cron)")
    a = p.parse_args()
    os.makedirs(W, exist_ok=True)
    sperre = open(os.path.join(W, "lauf.lock"), "a+")
    try:
        fcntl.flock(sperre, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        log("läuft schon – Ende")
        return 0
    try:
        if a.befehl == "stand":
            r = repo()
            vm_hochladen(r)
            print(json.dumps(vm_lauf(r, "vm_verteilen.py", ["stand"], 300), ensure_ascii=False))
            print(open(os.path.join(W, "stand.json"), encoding="utf-8").read() if os.path.exists(
                os.path.join(W, "stand.json")) else "kein Stand")
            return 0
        if a.befehl == "zurueck":
            r = repo()
            vm_hochladen(r)
            x = vm_lauf(r, "vm_verteilen.py", ["zurueck"], 300)
            log(f"ZURÜCK X: {x}")
            print(json.dumps(x, ensure_ascii=False))
            return 0 if not x.get("fehler") else 1
        return lauf(a)
    except Exception as e:   # noqa: BLE001
        log(f"FEHLER {type(e).__name__}: {str(e)[:400]}")
        fehl = os.path.join(W, "fehler_in_folge")
        n = int(open(fehl).read().strip() or 0) + 1 if os.path.exists(fehl) else 1
        open(fehl, "w").write(str(n))
        if n == 2:   # einmal ist Netz/VM, zweimal in Folge braucht einen Blick
            kanban(f"Fehlhör-Nachtlauf 2× in Folge fehlgeschlagen: {type(e).__name__} – Log {W}/nacht.log")
        stand_schreiben({"start": time.strftime("%Y-%m-%d %H:%M:%S"), "ok": False, "fehler": str(e)[:300]})
        return 1
    finally:
        if a.befehl == "lauf" and os.path.exists(os.path.join(W, "stand.json")):
            try:
                if json.load(open(os.path.join(W, "stand.json"))).get("ok"):
                    f = os.path.join(W, "fehler_in_folge")
                    if os.path.exists(f):
                        os.remove(f)
            except Exception:   # noqa: BLE001
                pass


if __name__ == "__main__":
    sys.exit(main())
