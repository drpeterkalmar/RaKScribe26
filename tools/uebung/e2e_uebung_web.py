#!/usr/bin/env python3
"""E2E KaiScribe-Übungsmodus im echten Browser (kaiscribe-uebung-n1, 25.11.2026). Playwright/Chromium, stumm.

  Probe (lokal, ohne Geld): Übungsdienst am Mac mit erfundenen Fällen + gebauter Web-App, Google/Claude abgefangen
     /usr/bin/python3 tools/uebung/e2e_uebung_web.py --probe
  Echt (VM): URL, Kürzel, Kennwort aus Vaultwarden, echter Praxis-Schlüssel (Claude maskiert), N Fälle per Text,
  optional 1 kurzer Live-STT-Fall (Chrome-Attrappen-Mikrofon mit einer vorhandenen .wav)
     PRAXIS_KEY=<datei> /usr/bin/python3 tools/uebung/e2e_uebung_web.py --url https://dexa…:8555/?uebung \
         --kuerzel kp --faelle 3 [--live <wav>] [--tag 20261123]

kaiscribe-uebung-n2 (30.11.2026): --handy = iPhone (390×844, Touch): Schlüssel über die Dateiauswahl, Fall-Auswahl oben,
Knöpfe ≥ 44 px, kein seitliches Scrollen, Knöpfe „Diktat“/„Abgabe“ unten. Nach der Abgabe: Korrigieren (CAS-Layout,
zweimal speichern, Verwerfen) → Lösung (damals vidiert, seit ordi-setting-n1 ohne Vergleich); Gerüst wie in der Ordi beim
Öffnen (Probe: RH12 mit HIPPO-Satz). --kennzeichnen hängt &probe an (Live-Probe = Testeintrag).

Prüft: roter Balken, Anmeldung, Fallliste nur eigenes Kürzel, Fallkarte, Befund wie live (Befund aus Text bzw. Diktat),
Abgabe (EOL-Knopf) → Ablage, Lösung erst danach (ohne Vergleich), Word-Download, Zwischenablage NIE beschrieben,
Sperrzähler der Seite, keine Anfrage an andere Ziele als STT/KI/Drive/Übungsdienst. Ausgabe ohne Fallinhalte.
"""
import argparse
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import threading
import time

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "uebung"))
SHOTS = pathlib.Path(os.environ.get("SHOTS", pathlib.Path.home() / "dev" / "RaKScribe26-work" / "shots_uebung"))
SHOTS.mkdir(parents=True, exist_ok=True)
ERLAUBT = re.compile(r"^https://(oauth2\.googleapis\.com|eu-speech\.googleapis\.com|aiplatform\.eu\.rep\.googleapis\.com|"
                     r"api\.anthropic\.com|www\.googleapis\.com)/")
DIKTATE = ["Kniegelenk rechts in zwei Ebenen. Kein Gelenkerguss. Gelenkspalt medial gering verschmälert. "
           "Ergebnis beginnende Gonarthrose medial.",
           "Hand links in zwei Ebenen. Keine Fraktur. Regelrechte Gelenkstellung. Ergebnis unauffällige Hand.",
           "Lendenwirbelsäule in zwei Ebenen. Osteochondrose L4 L5 und L5 S1. Keine Gefügestörung. "
           "Ergebnis degenerative Veränderungen der unteren Lendenwirbelsäule."]
fails = 0


def node_modules_sichern():
    """Queue-Arbeitskopien (~/dev/.wt/…) haben kein web_app/node_modules – fehlt es oder ist es nur ein leerer Ordner
    (z. B. Vite-Cache .tmp eines gescheiterten Baus), auf das des Hauptordners verlinken (ignoriert, harmlos)."""
    nm = ROOT / "web_app" / "node_modules"
    if (nm / ".bin" / "vite").exists():
        return
    haupt = pathlib.Path.home() / "dev" / "RaKScribe26" / "web_app" / "node_modules"
    if not (haupt / ".bin" / "vite").exists() or nm.resolve() == haupt.resolve():
        return
    if nm.is_dir() and not nm.is_symlink():
        import shutil  # noqa: PLC0415
        shutil.rmtree(nm)
    elif nm.is_symlink():
        nm.unlink()
    nm.symlink_to(haupt)


def check(name, ok, detail=""):
    global fails
    print(("✅ " if ok else "❌ ") + name + ("" if ok else f"  {detail}"))
    fails += (not ok)


IBL_SATZ = "Der LCE-Winkel beträgt rechts 23° und links 22°."
GERUEST_RH12 = ("## Beckenübersicht stehend\n\n## Befund\nGeringer Beckenschiefstand von 7 mm, rechts tieferstehend. " + IBL_SATZ
                + " Mineralgehalt und Knochenstruktur sind regelrecht.\n\n## Ergebnis\nCoxa valga beidseits.")


def probe_aufbauen(td):
    import uebung_kern as K
    import uebung_dienst as D
    basis = pathlib.Path(td) / "basis"
    (basis / "daten" / "20261123").mkdir(parents=True)
    web = basis / "web"
    node_modules_sichern()
    r = subprocess.run(["npm", "run", "build", "--", "--base=/", "--outDir", str(web), "--emptyOutDir"],
                       cwd=ROOT / "web_app", capture_output=True, text=True, timeout=600)
    if r.returncode:
        sys.exit("Web-Bau rot " + r.stderr[-500:])
    (basis / "konten.json").write_text(json.dumps({"kp": K.kennwort_hash("probe-kp"), "rg": K.kennwort_hash("probe-rg")}))
    faelle = []
    for i, (k, u) in enumerate([("kp", "Röntgen Kniegelenk re. 2 Ebenen"), ("kp", "Röntgen Hand li. 2 Ebenen"),
                                ("kp", "Röntgen LWS 2 Ebenen"), ("rg", "Röntgen Schulter re.")]):
        faelle.append({"id": f"RH{10 + i}", "kuerzel": k, "zeit": f"08:{10 + i}", "untersuchungen": [u], "alter": 60 + i,
                       "geschlecht": "w", "senf": f"RH {10 + i} · {u} · unauffällig", "ibl": [],
                       "vorbefund": {"datum": "2024-03-12", "kurz": "RK", "text": "Damals unauffällig."},
                       "loesung": "Kniegelenk rechts in 2 Ebenen\nBefund:\nKein Erguss. Mäßige Gonarthrose medial.\n"
                                  "Ergebnis:\n1. Mäßige Gonarthrose medial."})
    (basis / "daten" / "20261123" / "anonym.json").write_text(json.dumps({"tag": "20261123", "faelle": faelle}))
    # kaiscribe-uebung-ordi-setting-n1: Gerüst wie in der Ordi (sonst geruest.py) – auffälliger IB-Lab-Testfall RH12
    geruest = {f["id"]: {k: {"ansicht": "kompakt" if k == "kp" else "voll", "text": "", "senf": None, "ibl": {}, "hinweise": []}
                         for k in ("kp", "rg")} for f in faelle}
    for k in ("kp", "rg"):
        geruest["RH12"][k].update(text=GERUEST_RH12, ibl={"band": "IB Lab: HIPPO beidseits ✓", "module": ["HIPPO beidseits"],
                                                         "hinweise": []})
    (basis / "daten" / "20261123" / "geruest").mkdir()
    (basis / "daten" / "20261123" / "geruest" / "prog.json").write_text(json.dumps(
        {"tag": "20261123", "version": "prog", "faelle": geruest}, ensure_ascii=False), encoding="utf-8")
    ablage = pathlib.Path(td) / "ablage"
    dienst = D.Dienst(str(basis), ablage=str(ablage))
    dienst.ks_prog = str(ROOT / "source_code")      # Befund-Kette der EXE (am Mac: source_code des Repos)
    srv = D.server(dienst, "127.0.0.1", 0)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}/?uebung", ablage


def soll_aufbauen(td):
    """kaiscribe-uebung-geruest-fehlt-n1 (Georg 12.12.2026): Übungsdienst mit den Soll-Fällen je Regel
    (tests/regel_register/soll_faelle.json) – Gerüst/kette.json über geruest.py, Befund-Kette = source_code."""
    import uebung_kern as K
    import uebung_dienst as D
    import soll_faelle as S
    basis = pathlib.Path(td) / "basis"
    web = basis / "web"
    basis.mkdir(parents=True)
    node_modules_sichern()
    r = subprocess.run(["npm", "run", "build", "--", "--base=/", "--outDir", str(web), "--emptyOutDir"],
                       cwd=ROOT / "web_app", capture_output=True, text=True, timeout=600)
    if r.returncode:
        sys.exit("Web-Bau rot " + r.stderr[-500:])
    (basis / "konten.json").write_text(json.dumps({"kp": K.kennwort_hash("probe-kp"), "rg": K.kennwort_hash("probe-rg")}))
    ids = S.basis_bauen(str(basis))
    _alter_je_fall(basis, S, ids)
    ablage = pathlib.Path(td) / "ablage"
    dienst = D.Dienst(str(basis), ablage=str(ablage))
    dienst.ks_prog = str(ROOT / "source_code")
    # klassische rg-Fälle: beim Öffnen rechnet der echte Dienst „Nur Befund“ mit Kürzel rg (Dienst.fall_offen) – nicht strippen
    _ganz_je_fall(dienst, {ids[f["id"]] for f in S.faelle_lesen()
                           if (f.get("uebung") or (not f.get("art") and (f.get("kuerzel") or "rg") == "rg")) and f["id"] in ids},
                  {ids[f["id"]] for f in S.faelle_lesen() if f.get("kuerzel") == "kp" and not f.get("uebung") and f.get("art") == "nurbefund" and f["id"] in ids})
    srv = D.server(dienst, "127.0.0.1", 0)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}/?uebung", ids


def _alter_je_fall(basis, S, ids):
    """Nur-Befund-Fälle: Alter wie im Soll-Fall (ohne Angabe unbekannt, wie soll_faelle.exe_ist) – basis_bauen setzt für das
    Gerüst überall 60, damit rechnete der Dienst z. B. Meyerding aus mm auch bei „Alter 12“ (3.35.100, KE-MEYERDING-GEGEN)."""
    p = pathlib.Path(basis) / "daten" / S.SOLL_TAG / "roh.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    alter = {ids[f["id"]]: f.get("alter") for f in S.faelle_lesen() if f.get("art") == "nurbefund" and f["id"] in ids}
    for r in d["faelle"]:
        if r["id"] in alter:
            r["alter"] = alter[r["id"]]
    p.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")


def _ganz_je_fall(dienst, mit_ganz, kp_faelle=frozenset()):
    """Wie die EXE-Kette (soll_faelle.exe_ist): „ganzes Diktat“ nur bei Soll-Fällen mit Feld „uebung“, sonst gilt der
    Ordi-Weg, für den ihr Soll geschrieben ist.
    kp_faelle: die Seite ist als rg angemeldet (kp hat im Test-Aufbau kein Nur Befund), gerechnet wird mit den kp-Regeln."""
    import befund_kette as BK
    echt_dienst = dienst.nur_befund

    def je_fall(tag, fid, ereignisse, version=None, *a, **k):
        fassung = BK.fassung(dienst.ks_quelle(version)[0])
        fassung.__dict__.pop("nur_befund", None)
        if fid not in mit_ganz:
            echt = fassung.nur_befund

            # „texte“ muss in der Signatur stehen, sonst reicht der Dienst die bestätigten Texte nicht durch
            def ohne_ganz(ereignisse, leistungen, ibl=None, senf=None, uebung=None, texte=None, **kw):
                return echt(ereignisse, leistungen, ibl, senf=senf, texte=texte, **kw)
            # der Dienst reicht „uebung“ nur weiter, wenn die Funktion den Namen kennt
            ohne_ganz.__code__ = ohne_ganz.__code__.replace(co_varnames=tuple(
                "_aus" if v == "uebung" else v for v in ohne_ganz.__code__.co_varnames))
            fassung.nur_befund = ohne_ganz
        if fid in kp_faelle:
            k["kuerzel"] = "kp"
        return echt_dienst(tag, fid, ereignisse, version, *a, **k)
    dienst.nur_befund = je_fall


def soll_abfangen(ctx):
    """Modell im Browser = Attrappe der Soll-Fälle (gleiche Antwort wie in der EXE-Kette, soll_faelle.attrappe)."""
    import soll_faelle as S

    def text_aus(route):
        try:
            j = json.loads(route.request.post_data or "{}")
        except ValueError:
            return ""
        teile = []

        def sammeln(o):
            if isinstance(o, str):
                teile.append(o)
            elif isinstance(o, dict):
                for v in o.values():
                    sammeln(v)
            elif isinstance(o, list):
                for v in o:
                    sammeln(v)
        # rh43-einspielen: Anthropic-Körper = Modellname + max_tokens … + messages + system; nur die Nachricht ist der Prompt
        # (sonst beginnt der Text mit dem Modellnamen und die Beschreibungs-Attrappe erkennt ihn nicht)
        if isinstance(j, dict) and isinstance(j.get("messages"), list):
            for m in j["messages"]:
                c = m.get("content") if isinstance(m, dict) else None
                if isinstance(c, str):
                    teile.append(c)
                for blk in c if isinstance(c, list) else []:
                    if isinstance(blk, dict) and isinstance(blk.get("text"), str):
                        teile.append(blk["text"])
            return "".join(teile)       # fest + rest = der Prompt (maskiertAnthropic teilt ihn nur in zwei Blöcke)
        sammeln(j)
        return "\n".join(teile)

    def gem(route):
        route.fulfill(status=200, content_type="application/json", body=json.dumps(
            {"candidates": [{"content": {"parts": [{"text": S.attrappe(text_aus(route))}]}, "finishReason": "STOP"}]}))

    def anth(route):
        route.fulfill(status=200, content_type="application/json", body=json.dumps(
            {"stop_reason": "end_turn", "content": [{"type": "text", "text": S.attrappe(text_aus(route))}],
             "usage": {"input_tokens": 1, "output_tokens": 1}}))
    ctx.route("https://oauth2.googleapis.com/**", lambda r: r.fulfill(status=200, content_type="application/json",
                                                                     body='{"access_token":"t","expires_in":3600}'))
    ctx.route("https://aiplatform.eu.rep.googleapis.com/**", gem)
    ctx.route("https://api.anthropic.com/**", anth)
    ctx.route("https://www.googleapis.com/**", lambda r: r.fulfill(status=200, content_type="application/json", body='{"files":[]}'))

    # rh43-einspielen: die KI-Beschreibung zur Diagnose (nbBeschreiben) läuft nur mit Anthropic-Schlüssel im Browser; die
    # Soll-Fälle mit Beschreibung (soll_mit_ki) brauchen ihn, das Modell ist die Attrappe oben (kein echter Aufruf)
    ctx.add_init_script("try { localStorage.setItem('anthropic_api_key', 'sk-ant-soll-attrappe'); } catch (e) {}")


def feld_lesen(pg):
    """Befundfeld so, wie es dasteht: Text (Bearbeiten) + Zahl der fett gesetzten Titel (Formatiert)."""
    pg.click(".seg button:text-is('Bearbeiten')")
    text = pg.input_value(".editor-report")
    pg.click(".seg button:text-is('Formatiert')")
    time.sleep(0.3)
    fett = pg.evaluate("() => { const r = document.querySelector('.report-view'); return r ? r.querySelectorAll('h1,h2,h3,h4,strong,b').length : 0; }")
    return text, fett


def _nb_warten(pg):
    """Nur Befund: warten, bis alles eingearbeitet ist (Statuszeile nicht mehr „läuft“)."""
    time.sleep(0.4)
    pg.wait_for_function("() => { const z = document.querySelector('.nb-zustand'); return z && !z.classList.contains('laeuft'); }",
                         timeout=60000)
    time.sleep(0.3)


def _nb_markieren(pg, alt, nr=0):
    """Nur Befund §5: Text im Befund markieren (Bearbeiten-Ansicht, wie mit der Maus), danach wird der Satz überdiktiert."""
    pg.click(".seg button:text-is('Bearbeiten')")
    ok = pg.evaluate("""([alt, nr]) => { const t = document.querySelector('.editor-report'); let i = -1;
        for (let k = 0; k <= nr; k++) { i = t.value.indexOf(alt, i + 1); if (i < 0) return false; }
        t.focus(); t.setSelectionRange(i, i + alt.length); t.dispatchEvent(new Event('select', { bubbles: true }));
        document.dispatchEvent(new Event('selectionchange')); return true; }""", [alt, nr])
    time.sleep(0.3)
    return ok


def _nb_cursor(pg, e):
    """kaiscribe-nachdiktat-cursor-n1: echter Klick in den Befund hinter bzw. vor e["wo"] – in der formatierten Ansicht auf das Zeichen, in
    der Bearbeiten-Ansicht ins Feld + Cursor dorthin. Ohne „wo“ steht der Cursor noch vom letzten Diktat. → Grund ("" = gut)"""
    if not e.get("wo"):
        return ""
    if e.get("ansicht") == "text":
        pg.click(".seg button:text-is('Bearbeiten')")
        pg.click(".editor-report")
        pg.evaluate("""p => { const t = document.querySelector('.editor-report'); t.focus(); t.setSelectionRange(p, p);
            t.dispatchEvent(new Event('select', { bubbles: true })); document.dispatchEvent(new Event('selectionchange')); }""", e["pos"])
    else:
        pg.click(".seg button:text-is('Formatiert')")
        ort = pg.evaluate("""([wo, vorne]) => { const w = document.createTreeWalker(document.querySelector('.report-view'), NodeFilter.SHOW_TEXT);
            const x = wo.replace(/^\\d+\\.\\s+/, '');
            for (let n = w.nextNode(); n; n = w.nextNode()) { const i = n.data.indexOf(x); if (i < 0) continue;
                const r = document.createRange(), k = vorne ? i : i + x.length - 1; r.setStart(n, k); r.setEnd(n, k + 1);
                n.parentElement.scrollIntoView({ block: 'center' }); const b = r.getBoundingClientRect();
                return [vorne ? b.left + 0.5 : b.right - 0.5, b.top + b.height / 2]; } return null; }""", [e["wo"], bool(e.get("vorne"))])
        if not ort:
            return f"Klickstelle nicht gefunden: {e['wo'][:40]}"
        pg.mouse.click(*ort)
    time.sleep(0.3)
    ist = pg.evaluate("() => { const t = document.querySelector('.editor-report'); return t ? [t.selectionStart, t.selectionEnd, t.value] : null; }")
    if ist != [e["pos"], e["pos"], e["gesehen"]]:
        return f"Cursor steht nach dem Klick hinter „{e['wo'][:40]}“ bei {(ist or ['?'])[:2]} statt {e['pos']}"
    return ""


MIKRO = {"text": "", "s": 0.0}          # --soll mit --live: Cursor-Diktate über Aufnahme (F10) + abgefangene Spracherkennung statt getippt


def _nb_sprechen(pg, text):
    MIKRO["text"] = text
    pg.keyboard.press("F10")
    pg.wait_for_selector(".nb-aufnahme.is-recording", timeout=15000)
    time.sleep(MIKRO["s"] + 2.5)
    pg.keyboard.press("F10")
    _nb_bereit(pg)
    time.sleep(0.5)


def _klass_klick(pg, e, antworten):
    """Klick auf die Vorschlagszeile (klassifikation-erkennen-n1): Zeile über die Kennung der letzten Dienst-Antwort finden
    (Reihenfolge der Knöpfe = klass_vorschlag), klicken, Zustand prüfen → "" oder Grund."""
    liste = (antworten[-1].json() if antworten else {}).get("klass_vorschlag") or []
    i = next((n for n, k in enumerate(liste) if k.get("id") == e["id"]), None)
    knoepfe = pg.locator(".nb-klass")
    if i is None or knoepfe.count() != len(liste):
        return f"Vorschlagszeile nicht da: {e['id']} ({knoepfe.count()} Knöpfe)"
    if (knoepfe.nth(i).get_attribute("aria-pressed") == "true") == bool(e.get("an")):
        return f"Vorschlagszeile schon im Zielzustand: {e['id']}"
    knoepfe.nth(i).click(timeout=10000)
    _nb_warten(pg)
    liste = antworten[-1].json().get("klass_vorschlag") or []
    if not any(k.get("id") == e["id"] and bool(k.get("aktiv")) == bool(e.get("an")) for k in liste):
        return f"Klick ohne Wirkung: {e['id']}"
    return ""


def _klass_lesen(pg):
    """Vorschlagszeilen, wie sie dastehen → [(übernommen?, Text)]."""
    k = pg.locator(".nb-klass")
    return [(k.nth(i).get_attribute("aria-pressed") == "true", " ".join(k.nth(i).inner_text().split())) for i in range(k.count())]


def _klass_gleich(ist, soll):
    """Soll-Zeilen („✓ “ = übernommen) = angezeigte Zeilen (davor „Vorschlag …: “ bzw. „✓ Übernommen …: “)."""
    return len(ist) == len(soll) and all(
        an == s.startswith("✓ ") and t.startswith("✓ Übernommen" if an else "Vorschlag")
        and t.endswith(": " + " ".join(s.removeprefix("✓ ").split())) for (an, t), s in zip(ist, soll))


def nb_soll_fall(pg, fa):
    """Soll-Fall Nur Befund; schreibt dabei die Antworten des Dienstes mit (Kennungen der Vorschlagszeile)."""
    antworten = []

    def merken(r):
        if r.url.endswith("/api/nurbefund") and r.request.method == "POST" and r.status == 200:
            antworten.append(r)
    pg.on("response", merken)
    try:
        return _nb_soll_fall(pg, fa, antworten)
    finally:
        pg.remove_listener("response", merken)


def _nb_soll_fall(pg, fa, antworten):
    """kaiscribe-grundgeruest-bau-a: Ereignisse wie diktiert in die Nur-Befund-Zeile tippen (Markierung im Befund +
    Satz), dann Befundfeld/Notizen/Ziel/EOL lesen. „Fertig“ (EOL) als letztes Ereignis: Befundfeld davor lesen, danach
    muss die Abgabe erfolgt sein."""
    try:
        pg.wait_for_selector(".nb-tippen", timeout=15000)
    except Exception:  # noqa: BLE001
        pg.screenshot(path=str(SHOTS / f"nb_fehler_{fa['id']}.png"), full_page=True)
        print("NB-Fehler", fa["id"], pg.evaluate("() => document.body.innerText.slice(0, 1500)"))
        raise
    _nb_warten(pg)
    evs = list(fa.get("ereignisse") or [])
    eol = bool(evs) and evs[-1].get("art", "diktat") == "diktat" and re.fullmatch(r"\s*fertig[.!]?\s*", evs[-1]["text"], re.I)
    if eol:
        evs = evs[:-1]
    if fa.get("basis"):     # Ausgangstext des Soll-Falls = von Hand ins Feld geschrieben
        pg.click(".seg button:text-is('Bearbeiten')")
        pg.fill(".editor-report", fa["basis"])
        time.sleep(0.5)
        pg.click(".seg button:text-is('Formatiert')")
    for e in evs:
        if e.get("art") == "klass":
            grund = _klass_klick(pg, e, antworten)
            if grund:
                return feld_lesen(pg)[0], 0, {"grund": grund}
            continue
        if e.get("art") == "ersetzen" and not _nb_markieren(pg, e["alt"], e.get("nr", 0)):
            return "", 0, {"grund": f"Markierung nicht gefunden: {e['alt'][:40]}"}
        grund = _nb_cursor(pg, e) if e.get("art") == "cursor" and fa.get("bestand") else ""
        if grund:
            return feld_lesen(pg)[0], 0, {"grund": grund}
        if MIKRO["s"] and e.get("art") == "cursor" and fa.get("bestand"):
            _nb_sprechen(pg, e["text"])
            continue
        pg.fill(".nb-tippen", e["text"])
        pg.press(".nb-tippen", "Enter")
        _nb_warten(pg)
    text, fett = feld_lesen(pg)
    if "nachdiktat-grad" in (fa.get("regeln") or []):      # kaiscribe-nachdiktat-grad-n1: Zeilen unter dem Befund (beim Tippen etwas später)
        for _i in range(20):
            unten = " | ".join(pg.locator(".nb-unten .nb-hinweis").all_inner_texts())
            fehlt = [h for h in fa.get("soll_hinweise") or [] if h not in unten]
            if not fehlt:
                break
            time.sleep(0.25)
        zuviel = [h for h in fa.get("nicht_hinweise") or [] if h in unten]
        if fehlt or zuviel:
            return text, fett, {"grund": f"unter dem Befund fehlt {fehlt}, zu viel {zuviel}: {unten[:400]}"}
    vorschlag = _klass_lesen(pg)
    notizen = [x.replace("📝 Notiz fürs Sekretariat:", "").strip() for x in pg.locator(".nb-notiz").all_inner_texts()]
    senf_nr = [int(t) for t in pg.locator(".nb-senf-punkt .nb-senf-nr").all_inner_texts() if t.strip().isdigit()]   # Teil B §8
    senf_falsch = [int(t) for t in pg.locator(".nb-senf-punkt.falsch .nb-senf-nr").all_inner_texts() if t.strip().isdigit()]
    zk = pg.get_attribute(".nb-ziel", "class") or ""
    ziel = "schreibraum" if "schreibraum" in zk else "vidierliste" if "vidierliste" in zk else None
    abgegeben = False
    if eol:
        pg.fill(".nb-tippen", fa["ereignisse"][-1]["text"])
        pg.press(".nb-tippen", "Enter")
        try:
            pg.wait_for_function("() => /Übung abgelegt/.test(document.body.innerText)", timeout=30000)
            abgegeben = True
        except Exception:  # noqa: BLE001
            abgegeben = False
    if fa.get("bestand") and fa.get("soll_eol") not in (None, "wie_bisher"):   # kaiscribe-nachdiktat-vidierliste-n1
        grund = _nd_eol_probe(pg, fa["soll_eol"])
        if grund:
            return text, fett, {"grund": grund}
    return text, fett, {"notizen": notizen, "ziel": ziel, "abgegeben": abgegeben, "senf_nr": senf_nr, "senf_falsch": senf_falsch,
                        "vorschlag": vorschlag}


def _nd_eol_probe(pg, soll):
    """Befund aus der Vidierliste: EOL im Browser → Meldung je nach Soll (nichts/gesperrt/abgelegt), nach dem Ablegen lässt sich
    der Fall über „Aus Vidierliste öffnen“ wieder öffnen. → Grund ("" = gut)."""
    muster = {"nichts": "Nichts geändert", "gesperrt": "bereits vidiert bzw. gedruckt"}.get(soll, "bisherige Fassung ersetzt")
    pg.fill(".nb-tippen", "Fertig.")
    pg.press(".nb-tippen", "Enter")
    if soll == "korrektur":            # „Befund neu“: die Attrappe ordnet das ganze Diktat nicht → gewohnte Warnung, zweite EOL
        pg.wait_for_timeout(1500)
        if pg.locator("text=EOL noch einmal = trotzdem abgeben").count():
            pg.keyboard.press("F12")
    try:
        pg.wait_for_function("m => document.body.innerText.includes(m)", arg=muster, timeout=30000)
    except Exception:  # noqa: BLE001
        z = [x for x in pg.evaluate("() => document.body.innerText").split("\n") if re.search(r"abgelegt|Abgabe|EOL|vidiert|Übung:", x)]
        return f"EOL: Meldung „{muster}“ fehlt ({' | '.join(z)[:400]})"
    if soll not in ("nichts", "gesperrt"):
        try:
            for x in (".uebung-korr-gate .gate-close",):       # „Ergebnis der Übung“ liegt darüber
                if pg.locator(x).count():
                    pg.click(x, timeout=5000)
        except Exception as e:  # noqa: BLE001
            return f"Fenster nach EOL nicht schließbar ({type(e).__name__})"
    return ""


def schreibraum_lesen(pg, rh):
    """grundgeruest-bau-c §12: ☰ → „Schreibraum (Übung)“ → Fall wählen → Stellen je Klasse lesen (diktiert/ersetzt/
    umformuliert/gelb) + Ton-Hinweis; danach schließen. → dict oder {"grund": …}."""
    schritt = "Korrigieren-Fenster schließen"
    try:
        if pg.locator(".uebung-korr-gate .gate-close").count():      # nach der Abgabe öffnet „Korrigieren“
            pg.click(".uebung-korr-gate .gate-close", timeout=5000)
        schritt = "Menü"
        pg.click("button[aria-label='Menü']", timeout=10000)
        schritt = "Menüpunkt"
        pg.click("button.uebung-schreibraum", timeout=10000)
        schritt = "Ansicht"
        pg.wait_for_selector(".sp-overlay", timeout=10000)
        schritt = "Fall in der Liste"
        pg.locator(".sp-fall", has_text=re.compile(r"^\s*(?:⚠\s*)?" + re.escape(rh) + r"\b")).first.click(timeout=15000)   # ⚠ vor Fällen mit offener Prüfzeile (3.35.71)
        schritt = "Text"
        pg.wait_for_selector(".sp-text", timeout=15000)
        time.sleep(0.5)
        lies = lambda k: [t.strip() for t in pg.locator(f".sp-text .sp-st.{k}").all_inner_texts()]  # noqa: E731
        aus = {"diktiert": lies("diktiert"), "ersetzt": lies("ersetzt"), "umformuliert": lies("umformuliert"),
               "gelb": [t.replace("Rückfrage an Arzt", "").strip() for t in lies("gelb")],
               "standard": len(lies("standard")), "tooltip": pg.locator(".sp-text .sp-st.diktiert").first.get_attribute("title") or "",
               "rueckfrage_knopf": pg.locator(".sp-rueckfrage").count()}
        pg.screenshot(path=str(SHOTS / f"schreibraum_{rh}.png"), full_page=True)
        pg.click(".sp-zu")
        return aus
    except Exception as e:  # noqa: BLE001
        pg.screenshot(path=str(SHOTS / f"schreibraum_{rh}_fehler.png"), full_page=True)
        try:
            pg.click(".sp-zu", timeout=2000)
        except Exception:  # noqa: BLE001
            pass
        return {"grund": f"Schreibraum nicht lesbar ({schritt}): {type(e).__name__}"}


# rg öffnet seit 3.35.124 mit dem „Nur Befund“-Text (#969): ohne Seitenvergleich entfällt der Zusatz (Lehrbuch 2)
OEFFNEN_WIE_NB = {"STB-RO-KARPALTUNNELAUFNAHME": (" ohne Nachweis einer Seitendifferenz", "")}


def soll_lauf(pg, ids, ergebnis_datei, nur="", nb_seite=None, kp_seite=None):
    """Je Soll-Fall: Fall öffnen → Befundfeld beim Öffnen bzw. nach „Befund aus Text“ wörtlich = Soll? → Liste.
    Nur-Befund-Fälle (art nurbefund) danach auf der Seite mit Nur Befund (nb_seite() lädt sie neu und meldet an).
    kp-Fälle (kuerzel kp, z. B. NBF-RH53-KP-SCHALTER-AUS) zuletzt, angemeldet als kp (kp_seite(); n2-übung 17.12.2026 –
    vorher als rg geprüft = falsches Gerüst)."""
    import soll_faelle as S
    aus = []
    pg.select_option("select[aria-label='Übungstag']", S.SOLL_TAG)
    pg.wait_for_selector(".uebung-fall", state="attached", timeout=20000)
    alle = [fa for fa in S.faelle_lesen() if fa.get("browser") is not False and not (nur and fa["id"] not in nur.split(","))]
    nbf = [fa for fa in alle if fa.get("art") == "nurbefund"]
    for fa in nbf if nb_seite else []:
        alle.remove(fa)
    kpf = [fa for fa in alle if fa.get("kuerzel") == "kp"] if kp_seite else []
    for fa in kpf:
        alle.remove(fa)

    def klassisch(fa):
        rh = ids[fa["id"]]
        pg.locator(".uebung-fall", has_text=re.compile(r"^\s*" + re.escape(rh) + r"\b")).first.click()
        pg.wait_for_selector(".uebung-karte", timeout=15000)
        time.sleep(0.8)
        if fa.get("diktat"):
            pg.locator("textarea.editor").first.fill(fa["diktat"])
            pg.click("button:has-text('Befund aus Text')")
            pg.wait_for_function("() => { const b = [...document.querySelectorAll('button')].find(x => x.textContent.includes('Abgeben'));"
                                 " return b && !b.disabled; }", timeout=180000)
        text, fett = feld_lesen(pg)
        soll = S.soll_uebung(fa).replace(*OEFFNEN_WIE_NB.get(fa["id"], ("", "")))
        ok = S.norm(text) == S.norm(soll)
        titel = len([z for z in S.norm(S.soll_uebung(fa)).split("\n") if z.startswith("## ")])
        check(f"S {fa['id']} ({rh}): gerendertes Befundfeld wörtlich = Soll", ok,
              "\n--- IST ---\n" + S.norm(text) + "\n--- SOLL ---\n" + S.norm(soll))
        check(f"S {fa['id']}: Titel fett (Formatiert)", fett >= 1 or titel == 0, fett)
        aus.append({"id": fa["id"], "rh": rh, "ok": ok, "grund": "" if ok else "Befundfeld ≠ Soll", "text": text, "fett": fett})
        pg.screenshot(path=str(SHOTS / f"soll_{fa['id']}.png"), full_page=True)

    for fa in alle:
        klassisch(fa)
    if nbf and nb_seite:
        nb_seite()
        pg.select_option("select[aria-label='Übungstag']", S.SOLL_TAG)
        pg.wait_for_selector(".uebung-fall", state="attached", timeout=20000)
        for fa in nbf:
            rh = ids[fa["id"]]
            pg.locator(".uebung-fall", has_text=re.compile(r"^\s*" + re.escape(rh) + r"\b")).first.click()
            pg.wait_for_selector(".uebung-karte", timeout=15000)
            time.sleep(0.8)
            try:
                text, fett, x = nb_soll_fall(pg, fa)
            except Exception as e:  # noqa: BLE001 – ein Fall ohne Nur-Befund-Ansicht darf die übrigen nicht abbrechen (21.12.2026)
                text, fett, x = "", 0, {"grund": f"Nur-Befund-Ansicht nicht lesbar: {type(e).__name__}"}
                nb_seite()
                pg.select_option("select[aria-label='Übungstag']", S.SOLL_TAG)
                pg.wait_for_selector(".uebung-fall", state="attached", timeout=20000)
            gruende = []
            if S.norm(text) != S.norm(S.soll_uebung(fa)):
                gruende.append("Befundfeld ≠ Soll")
            if "soll_notizen" in fa and x.get("notizen") != list(fa["soll_notizen"]):
                gruende.append(f"Notizen ≠ Soll: {x.get('notizen')}")
            if "soll_vorschlag" in fa and not x.get("grund") and not _klass_gleich(x.get("vorschlag") or [], fa["soll_vorschlag"]):
                gruende.append(f"Vorschlagszeile ≠ Soll: {x.get('vorschlag')}")
            if fa.get("soll_ziel") and x.get("ziel") != fa["soll_ziel"]:
                gruende.append(f"Ziel ≠ Soll: {x.get('ziel')}")
            if isinstance(fa.get("senf"), dict) and not x.get("senf_nr"):
                gruende.append("Senf-Liste (nummeriert) nicht sichtbar")
            if "soll_senf_falsch" in fa and x.get("senf_falsch") != list(fa["soll_senf_falsch"]):
                gruende.append(f"Senf falsch ≠ Soll: {x.get('senf_falsch')}")
            if fa.get("soll_fertig") and not x.get("abgegeben"):
                gruende.append("„Fertig“ hat nicht abgegeben")
            if x.get("grund"):
                gruende.append(x["grund"])
            if fa.get("soll_schreibplatz") and x.get("abgegeben"):      # grundgeruest-bau-c §12: Schreibraum der Übung
                sr = schreibraum_lesen(pg, rh)
                if sr.get("grund"):
                    gruende.append(sr["grund"])
                soll_sp = {**fa["soll_schreibplatz"], **fa.get("soll_schreibplatz_texte", {})}   # mit bestätigten Texten
                for k in ("diktiert", "ersetzt", "umformuliert", "gelb"):
                    if k in soll_sp and sr.get(k) != soll_sp[k]:
                        gruende.append(f"Schreibraum {k} ≠ Soll: {sr.get(k)}")
                if not sr.get("grund") and not sr.get("standard"):
                    gruende.append("Schreibraum: keine Standard-Stellen")
                if fa["soll_schreibplatz"].get("gelb") and not sr.get("rueckfrage_knopf"):
                    gruende.append("Schreibraum: Knopf „Rückfrage an Arzt“ fehlt")
            ok = not gruende
            check(f"S {fa['id']} ({rh}, Nur Befund): Befundfeld/Notiz/Ziel/EOL = Soll", ok,
                  "; ".join(gruende) + "\n--- IST ---\n" + S.norm(text) + "\n--- SOLL ---\n" + S.norm(S.soll_uebung(fa)))
            aus.append({"id": fa["id"], "rh": rh, "ok": ok, "grund": "; ".join(gruende), "text": text, "fett": fett})
            pg.screenshot(path=str(SHOTS / f"soll_{fa['id']}.png"), full_page=True)
            if fa.get("soll_fertig"):      # nach der Abgabe (EOL) frisch laden, damit der nächste Fall frei wählbar ist
                nb_seite()
                pg.select_option("select[aria-label='Übungstag']", S.SOLL_TAG)
                pg.wait_for_selector(".uebung-fall", state="attached", timeout=20000)
    if kpf:
        kp_seite()
        pg.select_option("select[aria-label='Übungstag']", S.SOLL_TAG)
        pg.wait_for_selector(".uebung-fall", state="attached", timeout=20000)
        for fa in kpf:
            klassisch(fa)
    if ergebnis_datei:
        pathlib.Path(ergebnis_datei).write_text(json.dumps(aus, ensure_ascii=False, indent=1), encoding="utf-8")
    return aus


# ── kaiscribe-besprochenes-bauen-n1: Befund-Vorschau (Druckansicht, Georg 17.12.2026 „Ja“) im echten Browser ──
def _vorschau_lesen(pg):
    """Offene Vorschau → Seiten mit ihren Text-Ops (x, y, Text, fett) aus dem SVG."""
    return pg.evaluate("""() => [...document.querySelectorAll('.druck-gate svg.druck-seite')].map(svg =>
        [...svg.querySelectorAll('text')].map(t => [+t.getAttribute('x'), +t.getAttribute('y'), t.textContent,
                                                     t.getAttribute('font-weight') === '700']))""")


def _vorschau_soll(text, kopf):
    sys.path.insert(0, str(ROOT / "source_code"))
    import druckansicht as DR
    import befund_regeln as BR
    sts = DR.seiten(DR.text_aus_befund(text, BR.ergebnis_lueckenlos, BR.stt_woerter_befund), kopf)
    return [[[op["x"], op["y"], op["s"], op["b"]] for op in p["ops"] if op["a"] == "text"] for p in sts]


def vorschau_lauf(pg, ids):
    """⋯ → Vorschau und Sprachbefehl „Vorschau“ in einem Nur-Befund-Fall; dann die Soll-Fälle der Vorschau
    (tests/regel_register/vorschau_faelle.json: 1 Seite, mehrseitig, Mammo, mehrere Untersuchungen) im Befundfeld →
    Vorschau im Browser wörtlich = Rechnung der EXE (druckansicht.py). Befundfeld bleibt unverändert, nichts gesendet."""
    import soll_faelle as S
    rh = ids["NB-LIVE"]
    kopf = {"name": rh, "datum": S.SOLL_TAG, "kuerzel": "rg", "arzt": "rg"}
    pg.select_option("select[aria-label='Übungstag']", S.SOLL_TAG)
    pg.wait_for_selector(".uebung-fall", state="attached", timeout=20000)
    pg.locator(".uebung-fall", has_text=re.compile(r"^\s*" + re.escape(rh) + r"\b")).first.click()
    pg.wait_for_selector(".nb-tippen", timeout=15000)
    _nb_warten(pg)
    vorher, _f = feld_lesen(pg)
    pg.click("button[aria-label='Weitere']")
    pg.click("button[role=menuitem]:has-text('Vorschau')")
    pg.wait_for_selector(".druck-gate svg.druck-seite", timeout=10000)
    ist = _vorschau_lesen(pg)
    soll = _vorschau_soll(vorher, kopf)
    check("VS-B1 ⋯ → Vorschau öffnet die Druckansicht (Briefkopf, BEFUND, Unterschrift, QR)",
          any(t[2] == "BEFUND" for t in ist[0]) and any(t[2] == "Priv.-Doz. Dr. Georg Riegler" for p in ist for t in p)
          and any(t[2] == "QR" for p in ist for t in p), [t[2] for t in ist[0]][:20])
    check("VS-B1 Vorschau im Browser wörtlich = Rechnung der EXE (Gerüst des Falls)", ist == soll,
          next(((i, a, b) for i, (a, b) in enumerate(zip(ist[0], soll[0])) if a != b), (len(ist), len(soll))))
    pg.screenshot(path=str(SHOTS / "vorschau_nb_live.png"))
    pg.keyboard.press("Escape")
    time.sleep(0.3)
    check("VS-B1 Esc schließt, Befund unverändert", pg.locator(".druck-gate").count() == 0 and feld_lesen(pg)[0] == vorher)
    pg.fill(".nb-tippen", "Vorschau.")
    pg.press(".nb-tippen", "Enter")
    pg.wait_for_selector(".druck-gate svg.druck-seite", timeout=15000)
    check("VS-B2 Sprachbefehl „Vorschau“ (getippt wie diktiert) öffnet die Vorschau", pg.locator(".druck-gate").count() == 1)
    pg.click(".druck-gate button:has-text('Schließen')")
    time.sleep(0.3)
    nach, _f = feld_lesen(pg)
    check("VS-B2 „Vorschau“ kommt nicht in den Befund, Befund unverändert", nach == vorher and "Vorschau" not in nach,
          nach[-200:])
    faelle = json.loads((ROOT / "tests" / "regel_register" / "vorschau_faelle.json").read_text(encoding="utf-8"))["faelle"]
    for fa in faelle:
        if not fa["text"].strip():
            continue
        pg.click(".seg button:text-is('Bearbeiten')")
        pg.fill(".editor-report", fa["text"])
        pg.click(".seg button:text-is('Formatiert')")
        time.sleep(0.3)
        pg.click("button[aria-label='Weitere']")
        pg.click("button[role=menuitem]:has-text('Vorschau')")
        pg.wait_for_selector(".druck-gate svg.druck-seite", timeout=10000)
        ist = _vorschau_lesen(pg)
        soll = _vorschau_soll(fa["text"], kopf)
        check(f"VS-B {fa['id']}: {fa['soll']['seiten']} Seite(n), Browser wörtlich = EXE", ist == soll
              and len(ist) == fa["soll"]["seiten"],
              next(((n, i, a, b) for n, (pa, pb) in enumerate(zip(ist, soll)) for i, (a, b) in enumerate(zip(pa, pb)) if a != b),
                   (len(ist), len(soll))))
        if fa["soll"]["wenden"]:
            check(f"VS-B {fa['id']}: „---bitte wenden---“ fett am Ende von Seite 1",
                  any(t[2] == "---bitte wenden---" and t[3] for t in ist[0]) and not any(t[2] == "---bitte wenden---" for p in ist[1:] for t in p))
        pg.locator(".druck-seiten").evaluate("e => e.scrollTop = e.scrollHeight") if fa["soll"]["seiten"] > 1 else None
        pg.screenshot(path=str(SHOTS / f"vorschau_{fa['id']}.png"))
        pg.keyboard.press("Escape")
        time.sleep(0.2)
    return True


# ── kaiscribe-nb-aufnahme-fehlt-n1 (Georg 14.12.2026: „Es lässt sich nichts diktieren. Der Button fehlt auch mit Aufnahme
# starten.“) – Aufnahme im Nur-Befund-Modus: Knopf sichtbar, Knopf/F10/SpeechMike (simuliertes HID) → Abschnitt eingearbeitet ──
NB_TESTDIKTAT = "Mäßige medial betonte Femoropatellararthrose rechts. Rest unauffällig."
STT_TEXT = [NB_TESTDIKTAT]                       # was die abgefangene Spracherkennung gerade liefert
NB_WORT = "femoropatellararthrose"


def hat_diktat(text):
    """Testdiktat im Text? Echte Spracherkennung schreibt auch „femoropatellar Arthrose“ (getrennt) → ohne Leerzeichen/Bindestrich."""
    return NB_WORT in re.sub(r"[\s\-]+", "", text or "").lower()

# SpeechMike-Attrappe: navigator.hid mit einem Gerät 0911:0C1D (Tastenbericht 0x80, Bits wie speechmike.ts TASTEN);
# window.__smDruck('RECORD'|'STOP'|'EOL'|'INS') = Taste drücken + nach 120 ms loslassen (wie das echte Gerät).
HID_ATTRAPPE = """(() => {
  const dev = new EventTarget();
  Object.assign(dev, { vendorId: 0x0911, productId: 0x0c1d, productName: 'SpeechMike (Attrappe)', opened: false,
    collections: [{ usagePage: 0xffa0, usage: 1 }], open: async () => { dev.opened = true; }, close: async () => { dev.opened = false; },
    sendReport: async () => {} });
  const hid = new EventTarget();
  hid.getDevices = async () => [dev]; hid.requestDevice = async () => [dev];
  Object.defineProperty(Navigator.prototype, 'hid', { get() { return hid; }, configurable: true });
  const sende = (m) => { const d = new Uint8Array(9); d[0] = 0x80; d[7] = m & 255; d[8] = m >> 8;
    const e = new Event('inputreport'); e.reportId = 0; e.data = new DataView(d.buffer); dev.dispatchEvent(e); };
  const BIT = { RECORD: 1 << 8, STOP: 1 << 9, EOL: 1 << 13, INS: 1 << 14, F1: 1 << 1 };
  window.__smDruck = (n) => { sende(BIT[n]); setTimeout(() => sende(0), 120); };
})();"""


def testdiktat_wav(ziel):
    """Synthetisches Testdiktat (macOS-Stimme Anna, 16 kHz) – keine Patientendaten. → (Pfad, Sekunden)."""
    aiff = pathlib.Path(ziel).with_suffix(".aiff")
    subprocess.run(["say", "-v", "Anna", "-r", "165", "-o", str(aiff), NB_TESTDIKTAT], check=True, timeout=60)
    subprocess.run(["afconvert", "-f", "WAVE", "-d", "LEI16@16000", "-c", "1", str(aiff), str(ziel)], check=True, timeout=60)
    aiff.unlink()
    return str(ziel), wav_sekunden(ziel)


def wav_sekunden(p):
    import wave
    with wave.open(str(p)) as w:
        return w.getnframes() / float(w.getframerate())


def _fall_oeffnen(pg, rh):
    pg.locator(".uebung-fall", has_text=re.compile(r"^\s*" + re.escape(rh) + r"\b")).first.click()
    pg.wait_for_function("id => { const k = document.querySelector('.uebung-karte strong');"
                         " return !!k && k.textContent.trim() === id; }", arg=rh, timeout=20000)
    time.sleep(1.5)


def _nb_reset(pg, geruest):
    pg.click(".nb-knopf[aria-label='Weitere']")
    pg.click(".nb-menue button:has-text('Reset')")
    for _ in range(40):
        time.sleep(0.25)
        if feld_lesen(pg)[0] == geruest:
            return True
    return False


def _nb_bereit(pg):
    """Aufnahme zu (Knopf „Aufnahme starten“ wieder da) und alles eingearbeitet."""
    pg.wait_for_selector(".nb-aufnahme:not(.is-recording)", timeout=60000)
    _nb_warten(pg)


def nb_aufnahme_lauf(pg, nb_fall, alt_fall, wav_s, tag="", vergleich=""):
    """Georgs Fall: RH57 (Nur Befund) → Aufnahme-Knopf sichtbar → Aufnahme (Testdiktat) → Befundfeld enthält das Diktat,
    wörtlich gleich wie derselbe Satz getippt; F10 ebenso; SpeechMike record → stop (Pause = eingearbeitet) → EOL = Abgabe.
    Regression alt_fall (z. B. RH56 Mammo, alte Ansicht): Diktatfenster + Aufnahme-Knopf da, F10 → Befund.
    vergleich = Text, den die Spracherkennung liefert (lokal abgefangen = NB_TESTDIKTAT); echte STT: der erkannte Text
    (links zeigt das Diktatfeld Live-Vorschau + Endtext, daher nur, wenn er eindeutig ist)."""
    sprech = wav_s + 2.5
    if tag:
        pg.select_option("select[aria-label='Übungstag']", tag)
    pg.wait_for_selector(".uebung-fall", state="attached", timeout=20000)
    beleg = {}
    if alt_fall:                                   # Regression: alte Ansicht diktierbar wie bisher
        _fall_oeffnen(pg, alt_fall)
        nb = pg.locator(".nb-status").count()
        knopf = pg.locator(".panel-foot button.btn-record")
        check(f"R1 {alt_fall}: alte Ansicht (kein Nur Befund), Diktatfenster + „Aufnahme starten“ sichtbar",
              nb == 0 and knopf.is_visible() and "Aufnahme starten" in knopf.inner_text(), (nb, knopf.count()))
        pg.keyboard.press("F10")
        pg.wait_for_selector(".panel-foot button.is-recording", timeout=15000)
        time.sleep(sprech)
        pg.keyboard.press("F10")
        try:
            pg.wait_for_function("() => { const b = [...document.querySelectorAll('button')].find(x => x.textContent.includes('Abgeben'));"
                                 " return b && !b.disabled; }", timeout=180000)
            ok = True
        except Exception:  # noqa: BLE001
            ok = False
        txt = feld_lesen(pg)[0]
        diktat = pg.locator("textarea.editor").first.input_value()
        check(f"R2 {alt_fall}: F10 → Diktat erkannt + Befund im Feld (alte Ansicht)", ok and bool(txt.strip())
              and hat_diktat(diktat), diktat[:160])
        beleg["alt"] = {"fall": alt_fall, "diktat": diktat, "befundfeld": txt}
        pg.screenshot(path=str(SHOTS / f"nb_aufnahme_alt_{alt_fall}.png"), full_page=True)
        pg.keyboard.press("F9")
        time.sleep(0.8)
    _fall_oeffnen(pg, nb_fall)
    pg.wait_for_selector(".nb-status", timeout=15000)
    _nb_warten(pg)
    geruest = feld_lesen(pg)[0]
    knopf = pg.locator(".nb-aufnahme")
    check(f"N1 {nb_fall}: Nur Befund – Aufnahme-Knopf sichtbar (Statuszeile über dem Befund)",
          knopf.count() == 1 and knopf.is_visible() and "Aufnahme starten" in knopf.inner_text() and knopf.is_enabled(),
          knopf.count())
    check(f"N1b {nb_fall}: Diktatfenster ausgeblendet (Nur Befund)", pg.locator("section.nb-versteckt").count() == 1)
    sm = pg.locator(".nb-sm, .nb-sm-verbinden")
    check(f"N1c {nb_fall}: SpeechMike-Status in der Statuszeile", sm.count() == 1 and sm.first.is_visible(),
          sm.all_inner_texts() if sm.count() else None)
    pg.screenshot(path=str(SHOTS / f"nb_aufnahme_{nb_fall}_offen.png"), full_page=True)
    erg = {}
    # 1) Knopf
    links = "section.nb-versteckt textarea.editor"       # Diktat links (ausgeblendet) – nur den NEUEN Teil vergleichen
    vor = pg.locator(links).input_value()
    knopf.click()
    pg.wait_for_selector(".nb-aufnahme.is-recording", timeout=15000)
    rot = pg.locator(".nb-aufnahme.is-recording").inner_text()
    check(f"N2 {nb_fall}: Knopf → Aufnahme läuft (rot)", "Aufnahme läuft" in rot and pg.locator(".nb-zustand.auf").count() == 1, rot)
    pg.screenshot(path=str(SHOTS / f"nb_aufnahme_{nb_fall}_laeuft.png"), full_page=True)
    time.sleep(sprech)
    pg.click(".nb-aufnahme.is-recording")
    _nb_bereit(pg)
    erg["knopf"] = feld_lesen(pg)[0]
    diktat = pg.locator(links).input_value()
    diktat = diktat[len(vor):] if diktat.startswith(vor) else diktat
    check(f"N3 {nb_fall}: Knopf-Diktat steht im Befund (Gerüst ergänzt, nicht ersetzt)", hat_diktat(erg["knopf"])
          and erg["knopf"] != geruest and erg["knopf"].split("\n")[0] == geruest.split("\n")[0], erg["knopf"][:300])
    pg.screenshot(path=str(SHOTS / f"nb_aufnahme_{nb_fall}_knopf.png"), full_page=True)
    # wörtlich: derselbe erkannte Satz getippt ergibt dasselbe Befundfeld (ein Weg für Sprache und Tippen)
    if vergleich:
        check(f"N3b {nb_fall}: Reset → Gerüst", _nb_reset(pg, geruest))
        pg.fill(".nb-tippen", vergleich)
        pg.press(".nb-tippen", "Enter")
        _nb_warten(pg)
        getippt = feld_lesen(pg)[0]
        check(f"N4 {nb_fall}: Befundfeld nach Aufnahme wörtlich = derselbe Text getippt", getippt == erg["knopf"],
              "\n--- AUFNAHME ---\n" + erg["knopf"] + "\n--- GETIPPT ---\n" + getippt)
    # 2) F10
    check(f"N5a {nb_fall}: Reset → Gerüst", _nb_reset(pg, geruest))
    pg.keyboard.press("F10")
    pg.wait_for_selector(".nb-aufnahme.is-recording", timeout=15000)
    time.sleep(sprech)
    pg.keyboard.press("F10")
    _nb_bereit(pg)
    erg["f10"] = feld_lesen(pg)[0]
    check(f"N5 {nb_fall}: F10 → Diktat steht im Befund", hat_diktat(erg["f10"]) and erg["f10"] != geruest, erg["f10"][:300])
    # 3) SpeechMike (simuliertes HID): Record → Stop (= Pause, Abschnitt eingearbeitet) → EOL (= Abgabe)
    check(f"N6a {nb_fall}: Reset → Gerüst", _nb_reset(pg, geruest))
    pg.evaluate("() => window.__smDruck('RECORD')")
    pg.wait_for_selector(".nb-aufnahme.is-recording", timeout=15000)
    check(f"N6 {nb_fall}: SpeechMike Record → Aufnahme läuft", True)
    time.sleep(sprech)
    pg.evaluate("() => window.__smDruck('STOP')")
    pg.wait_for_function("() => { const b = document.querySelector('.nb-aufnahme'); return b && /Pause/.test(b.textContent); }", timeout=15000)
    _nb_warten(pg)
    erg["sm"] = feld_lesen(pg)[0]
    check(f"N7 {nb_fall}: SpeechMike Stop → Pause, Abschnitt eingearbeitet (ohne INS)", hat_diktat(erg["sm"])
          and erg["sm"] != geruest, erg["sm"][:300])
    pg.evaluate("() => window.__smDruck('EOL')")
    try:
        pg.wait_for_function("() => /Übung abgelegt/.test(document.body.innerText)", timeout=60000)
        abg = True
    except Exception:  # noqa: BLE001
        abg = False
    check(f"N8 {nb_fall}: SpeechMike EOL → Aufnahme zu + abgegeben", abg)
    pg.screenshot(path=str(SHOTS / f"nb_aufnahme_{nb_fall}_eol.png"), full_page=True)
    beleg["nb"] = {"fall": nb_fall, "diktat": diktat, "befundfeld_knopf": erg["knopf"], "befundfeld_f10": erg["f10"],
                   "befundfeld_speechmike": erg["sm"], "abgegeben": abg}
    print("NB_AUFNAHME_BELEG>>>\n" + json.dumps(beleg, ensure_ascii=False, indent=1) + "\n<<<NB_AUFNAHME_BELEG")
    return beleg


# ── kaiscribe-startansicht-n1 (Georg 01.01.2027 „Warum schaut das Fenster am Anfang … eigentlich immer so aus?“): schon vor dem
# ersten Fall die Nur-Befund-Ansicht, leeres Feld „Bitte Fall wählen“, Aufnahme/EOL ohne Fall nur mit Hinweis ──
OHNE_FALL = "Bitte Fall wählen"
TAG_LEER, TAG_KP = "20991231", "20991230"          # jüngere Tage ohne Fälle bzw. nur mit kp-Fällen


def startansicht_tage(basis, tag):
    daten = pathlib.Path(basis) / "daten"
    d = json.loads((daten / tag / "anonym.json").read_text(encoding="utf-8"))
    for t, faelle in ((TAG_LEER, []), (TAG_KP, [dict(d["faelle"][0], kuerzel="kp")])):
        (daten / t).mkdir(parents=True)
        (daten / t / "anonym.json").write_text(json.dumps(dict(d, tag=t, faelle=faelle), ensure_ascii=False), encoding="utf-8")


def _start_zustand(pg):
    return pg.evaluate("""() => { const q = s => document.querySelector(s), v = e => !!e && e.offsetParent !== null;
      const r = q('.panel-report').getBoundingClientRect(), f = q('.nb-feld').getBoundingClientRect();
      return { nb: v(q('.nb-status')), leiste: v(q('.nb-leiste')), diktatfenster: v(q('textarea.editor:not(.editor-report)')),
        feld: q('.nb-feld').innerText.trim(), meldung: (q('.nb-meldung') || {}).innerText || '', nimmt_auf: !!q('.is-recording'),
        tag: (q("select[aria-label='Übungstag']") || {}).value, fall: !!q('.uebung-karte'),
        lage: [r.x, r.y, r.width, f.x, f.y].map(Math.round), breit: [document.documentElement.scrollWidth, window.innerWidth] }; }""")


def _start_ok(z):
    return z["nb"] and z["leiste"] and not z["diktatfenster"] and z["feld"] == OHNE_FALL and not z["fall"] and not z["nimmt_auf"]


def startansicht_lauf(pg, tag, nb_fall, alt_fall):
    pg.wait_for_selector(".uebung-fall", state="attached", timeout=20000)
    time.sleep(0.5)
    z = _start_zustand(pg)
    check("A1 Anmelden: jüngster Tag mit eigenen Fällen (nicht der leere, nicht der nur mit kp-Fällen)", z["tag"] == tag, z["tag"])
    check("A2 Anmelden ohne Fall: Nur-Befund-Ansicht, „Bitte Fall wählen“, kein Diktatfenster", _start_ok(z), z)
    pg.screenshot(path=str(SHOTS / "startansicht_anmelden.png"), full_page=True)
    lage = z["lage"]
    for name, tun in (("F10", lambda: pg.keyboard.press("F10")), ("Aufnahme-Knopf", lambda: pg.click(".nb-aufnahme")),
                      ("SpeechMike Record", lambda: pg.evaluate("() => window.__smDruck('RECORD')")),
                      ("SpeechMike EOL", lambda: pg.evaluate("() => window.__smDruck('EOL')")),
                      ("F12", lambda: pg.keyboard.press("F12")), ("Abgeben", lambda: pg.click("button:has-text('Abgeben')"))):
        pg.keyboard.press("F9")                       # alte Meldung weg („Bereit“)
        time.sleep(0.3)
        vor = _start_zustand(pg)["meldung"]
        tun()
        time.sleep(1)
        z = _start_zustand(pg)
        check(f"A3 ohne Fall {name}: nur der Hinweis, keine Aufnahme, keine Abgabe", vor != OHNE_FALL and z["meldung"] == OHNE_FALL
              and _start_ok(z) and not pg.locator("text=Abgelegt:").count(), z)
    pg.click(".nb-knopf[aria-label='Weitere']")
    pg.click(".nb-menue button:has-text('Diktatfenster zeigen')")
    auf = _start_zustand(pg)["diktatfenster"]
    pg.click(".panel-head button:has-text('ausblenden')")
    check("A4 Menü „Diktatfenster zeigen“ geht auch ohne Fall, wieder zu", auf and _start_ok(_start_zustand(pg)))
    _fall_oeffnen(pg, nb_fall)
    _nb_warten(pg)
    z = _start_zustand(pg)
    check(f"A5 {nb_fall} öffnen: Gerüst da, nichts springt", z["nb"] and z["fall"] and not z["diktatfenster"] and z["feld"] != OHNE_FALL
          and z["lage"][:3] == lage[:3] and abs(z["lage"][3] - lage[3]) <= 1, (lage, z))
    pg.fill(".nb-tippen", "Kleiner Gelenkerguss.")
    pg.press(".nb-tippen", "Enter")
    _nb_warten(pg)
    check(f"A6 {nb_fall}: diktierter Satz eingearbeitet", "elenkerguss" in feld_lesen(pg)[0], feld_lesen(pg)[0])
    pg.keyboard.press("F12")
    pg.wait_for_selector(".uebung-korr", timeout=60000)
    check(f"A7 {nb_fall}: EOL → abgelegt", pg.locator("text=Abgelegt:").count() == 1)
    pg.click(".uebung-korr .gate-close")
    pg.select_option("select[aria-label='Übungstag']", TAG_LEER)
    pg.wait_for_selector("text=Keine Fälle für rg", timeout=10000)
    z = _start_zustand(pg)
    check("A8 nach EOL anderer Tag ohne Fälle: wieder die leere Ansicht, kein alter Befund", _start_ok(z) and z["tag"] == TAG_LEER, z)
    pg.screenshot(path=str(SHOTS / "startansicht_tag_leer.png"), full_page=True)
    pg.select_option("select[aria-label='Übungstag']", tag)
    pg.wait_for_selector(".uebung-fall", state="attached", timeout=20000)
    if alt_fall:
        _fall_oeffnen(pg, alt_fall)
        z = _start_zustand(pg)
        check(f"A9 {alt_fall} ohne Gerüst: öffnet wie bisher (alte Ansicht mit Diktatfenster)", not z["nb"] and z["diktatfenster"] and z["fall"], z)
        pg.select_option("select[aria-label='Übungstag']", TAG_KP)
        time.sleep(1.5)
        check("A10 danach Tageswechsel: leere Nur-Befund-Ansicht", _start_ok(_start_zustand(pg)), _start_zustand(pg))
        pg.select_option("select[aria-label='Übungstag']", tag)
        pg.wait_for_selector(".uebung-fall", state="attached", timeout=20000)
        time.sleep(0.5)
    gross = pg.viewport_size
    pg.set_viewport_size({"width": 390, "height": 844})
    time.sleep(0.5)
    z = _start_zustand(pg)
    check("A11 Handy-Breite: „Bitte Fall wählen“, kein seitliches Scrollen", _start_ok(z) and z["breit"][0] <= z["breit"][1] + 1, z)
    pg.click(".uebung-handyleiste button:has-text('Diktat')")
    time.sleep(0.5)
    z = _start_zustand(pg)
    check("A12 Handy-Knopf Diktat ohne Fall: nur der Hinweis", z["meldung"] == OHNE_FALL and _start_ok(z), z)
    pg.screenshot(path=str(SHOTS / "startansicht_handy.png"), full_page=True)
    pg.set_viewport_size(gross)
    time.sleep(0.5)


def notiz_hermes_lauf(pg, basis, fall, wav_s):
    """kaiscribe-notiz-hermes-n1 (Georg 01.01.2027): „Notiz an Hermes: …“ getippt und aufgenommen – nie im Befund, Zeile mit
    Knopf daneben, Datei im Übungsordner ohne Abgabe, Dienst weg → bleibt im Browser und wird nachgereicht."""
    ordner = pathlib.Path(basis) / "notizen_hermes"

    def dateien(n, sek=10):
        for _ in range(sek * 4):
            l = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(ordner.rglob("*.json"))]
            if len(l) >= n:
                break
            time.sleep(0.25)
        return l

    def tippen(t):
        pg.fill(".nb-tippen", t)
        pg.press(".nb-tippen", "Enter")
        time.sleep(0.5)
        _nb_warten(pg)
        return feld_lesen(pg)[0]
    zeilen = lambda: pg.locator(".nb-hermes").all_inner_texts()  # noqa: E731
    _fall_oeffnen(pg, fall)
    _nb_warten(pg)
    vor = tippen("Mäßige Gonarthrose.")
    nach = tippen("Notiz an Hermes: Bitte den Satz zum Meniskus kürzer.")
    l = dateien(1)
    check("H1 getippte Notiz: Befund wörtlich gleich, Zeile mit Knopf, Datei mit Befund dazu", nach == vor and len(zeilen()) == 1
          and "Notiz gespeichert: Bitte den Satz" in zeilen()[0] and "doch in den Befund" in zeilen()[0] and len(l) == 1
          and l[0]["fall"] == fall and "Gonarthrose" in l[0]["befund"], (zeilen(), len(l), nach))
    STT_TEXT[0] = "Notiz an Hermes: Kleiner Weichteilschatten medial."
    pg.click(".nb-aufnahme")
    pg.wait_for_selector(".nb-aufnahme.is-recording", timeout=15000)
    time.sleep(wav_s + 2.5)
    laufend = pg.inner_text(".nb-feld")
    pg.click(".nb-aufnahme.is-recording")
    _nb_bereit(pg)
    STT_TEXT[0] = NB_TESTDIKTAT
    nach = feld_lesen(pg)[0]
    l = dateien(2)
    check("H2 aufgenommene Notiz: nie im Befund (auch nicht während der Aufnahme), abgelegt", nach == vor and "Weichteilschatten" not in laufend and "Hermes" not in laufend
          and len(zeilen()) == 2 and len(l) == 2, (zeilen(), len(l), laufend, nach))
    pg.screenshot(path=str(SHOTS / "notiz_hermes.png"), full_page=True)
    t = tippen("Kein Gelenkerguss. Notiz an Hermes: Dritte Notiz. Notiz Ende. Patella alta.")
    check("H3 Befund vor und nach der Notiz eingearbeitet", "elenkerguss" in t and "Patella" in t and "Dritte" not in t and len(dateien(3)) == 3, t)
    t = tippen("Notiz an Hermelin: Kleine Bakerzyste.")
    check("H4 nicht sicher erkannt: Satz im Befund, Hinweis daneben", "akerzyste" in t and len(zeilen()) == 3
          and pg.locator(".nb-hinweis:has-text('als Notiz an Hermes gemeint')").count() == 1, t)
    sperre = lambda r: r.abort()  # noqa: E731
    pg.route("**/api/notiz*", sperre)
    t = tippen("Notiz an Hermes: Ohne Netz.")
    check("H5 Dienst weg: nichts geht verloren (Text im Befund, Notiz wartet im Browser)", len(dateien(4, 2)) == 3
          and "Ohne Netz" in (pg.evaluate("() => localStorage.getItem('uebung_notizen_hermes')") or ""), t)
    pg.unroute("**/api/notiz*", sperre)
    pg.locator(".nb-hermes", has_text="Weichteilschatten").locator("button").click()
    time.sleep(0.5)
    _nb_warten(pg)
    l = dateien(4)
    check("H6 „doch in den Befund“: Satz im Befund, Ablage vermerkt; die wartende Notiz ist nachgereicht", "Weichteilschatten" in feld_lesen(pg)[0]
          and [e["notiz"] for e in l if e["zurueckgeholt"]] == ["Kleiner Weichteilschatten medial."] and len(l) == 4, ([e["zurueckgeholt"] for e in l], feld_lesen(pg)[0]))
    pg.click(".nb-knopf[aria-label='Weitere']")
    pg.click(".nb-menue button:has-text('Reset')")
    time.sleep(1)
    _nb_warten(pg)


def startansicht_kp(pg, url, key):
    """Gegenprobe: kp sieht beim Anmelden dasselbe wie bisher (alte Ansicht, erster Tag der Liste)."""
    pg.goto(url.replace("&nurbefund=1", ""))
    pg.locator(".uebung-balken").wait_for(timeout=15000)
    time.sleep(1)
    if pg.locator("text=Schlüssel einfügen").count():
        pg.click("text=Schlüssel einfügen")
        pg.fill(".paste-area", key)
        pg.click("text=Übernehmen")
    pg.wait_for_selector("#ue-titel", timeout=20000)
    pg.select_option("select[aria-label='Kürzel']", "kp")
    pg.fill("input[aria-label='Kennwort']", "probe-kp")
    pg.click("button:has-text('Anmelden')")
    pg.wait_for_selector("#ue-titel", state="detached", timeout=20000)
    time.sleep(1.5)
    z = pg.evaluate("""() => ({ nb: document.querySelectorAll('.nb-status, .nb-leiste').length, leer: document.body.innerText.includes('Bitte Fall wählen'),
      diktat: document.querySelector('textarea.editor').offsetParent !== null, tag: document.querySelector("select[aria-label='Übungstag']").value })""")
    check("A13 kp unverändert: Diktatfenster + Befund, kein „Bitte Fall wählen“, erster Tag", z == {"nb": 0, "leer": False, "diktat": True, "tag": TAG_LEER}, z)
    pg.screenshot(path=str(SHOTS / "startansicht_kp.png"), full_page=True)


def oeffnen_lesen(pg, tag, fall, datei):
    """Echte Übung (VM): einen Fall öffnen und das Befundfeld beim Öffnen wörtlich ausgeben (Beleg für Georgs Fälle)."""
    pg.select_option("select[aria-label='Übungstag']", tag)
    pg.wait_for_selector(".uebung-fall", state="attached", timeout=20000)
    pg.locator(".uebung-fall", has_text=re.compile(r"^\s*" + re.escape(fall) + r"\b")).first.click()
    pg.wait_for_selector(".uebung-karte", timeout=15000)
    time.sleep(1.5)
    text, fett = feld_lesen(pg)
    print(f"OEFFNEN {tag} {fall} fett={fett}\nBEFUNDFELD>>>\n{text}\n<<<BEFUNDFELD")
    pg.screenshot(path=str(SHOTS / f"oeffnen_{tag}_{fall}.png"), full_page=True)
    if datei:
        pathlib.Path(datei).write_text(json.dumps({"tag": tag, "fall": fall, "text": text, "fett": fett}, ensure_ascii=False),
                                       encoding="utf-8")
    return text


def falscher_schluessel():
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cryptography.hazmat.primitives import serialization
    k = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pem = k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                          serialization.NoEncryption()).decode()
    return json.dumps({"vertex_api_key": "AQ.probe-nur-test", "anthropic_api_key": "sk-ant-probe-nur-test",
                       "stt": {"type": "service_account", "client_email": "probe@probe.iam.gserviceaccount.com",
                               "private_key": pem, "project_id": "probe"}})


BEFUND = ("## Kniegelenk rechts in 2 Ebenen\n\n## Befund:\nKein Gelenkerguss. Gelenkspalt medial gering verschmälert.\n\n"
          "## Ergebnis:\n1. Beginnende Gonarthrose medial.")


def abfangen(ctx):
    def gem(route):
        route.fulfill(status=200, content_type="application/json",
                      body=json.dumps({"candidates": [{"content": {"parts": [{"text": BEFUND}]}, "finishReason": "STOP"}]}))

    def anth(route):
        route.fulfill(status=200, content_type="application/json",
                      body=json.dumps({"stop_reason": "end_turn", "content": [{"type": "text", "text": BEFUND}],
                                       "usage": {"input_tokens": 1, "output_tokens": 1}}))
    ctx.route("https://oauth2.googleapis.com/**", lambda r: r.fulfill(status=200, content_type="application/json",
                                                                     body='{"access_token":"t","expires_in":3600}'))
    ctx.route("https://aiplatform.eu.rep.googleapis.com/**", gem)
    ctx.route("https://api.anthropic.com/**", anth)
    ctx.route("https://www.googleapis.com/**", lambda r: r.fulfill(status=200, content_type="application/json", body='{"files":[]}'))
    ctx.route("https://eu-speech.googleapis.com/**", lambda r: r.fulfill(
        status=200, content_type="application/json", body=json.dumps({"results": [{"alternatives": [{"transcript": DIKTATE[0]}]}]})))


def vw_kennwort(kuerzel):
    sys.path.insert(0, os.path.expanduser("~/.hermes/scripts"))
    import vw_get
    _u, p = vw_get.get_login(f"KaiScribe-Übung {kuerzel}")
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--probe", action="store_true")
    ap.add_argument("--url")
    ap.add_argument("--kuerzel", default="kp")
    ap.add_argument("--faelle", type=int, default=3)
    ap.add_argument("--live", default="")
    ap.add_argument("--tag", default="")
    ap.add_argument("--start", type=int, default=0, help="ab dem N-ten Fall der Liste (0 = erster; -1 = letzter)")
    ap.add_argument("--diktat", default="", help="eigener Diktattext für alle Fälle dieses Laufs (statt der Standard-Diktate)")
    ap.add_argument("--fall", default="", help="nur dieser Fall (Name am Anfang der Fallkarte, z. B. RH1)")
    ap.add_argument("--version", default="", help="Version im ☰-Menü wählen (live|morgen|X.Y.Z); ohne --version-bleibt wird die vorige Wahl am Ende wiederhergestellt")
    ap.add_argument("--version-bleibt", action="store_true", help="gewählte Version nicht zurückstellen")
    ap.add_argument("--handy", action="store_true", help="iPhone 390×844, Touch")
    ap.add_argument("--kennzeichnen", action="store_true", help="&probe an die URL: Abgabe/Korrektur = Testeintrag")
    ap.add_argument("--resolve", default="", help="z. B. dexa.taild969f0.ts.net=100.76.169.124 (Mac löst ts.net nicht auf)")
    ap.add_argument("--soll", action="store_true", help="Soll-Fälle je Regel im Browser (lokal, rg): Befundfeld wörtlich = Soll")
    ap.add_argument("--soll-json", default="", help="Ergebnis der Soll-Probe als JSON (für freigabe.py)")
    ap.add_argument("--soll-fall", default="", help="nur dieser Soll-Fall")
    ap.add_argument("--vorschau", action="store_true", help="Befund-Vorschau (Druckansicht) im Browser, lokal rg (besprochenes-bauen-n1)")
    ap.add_argument("--oeffnen", default="", help="echte Übung: TAG:FALL öffnen, Befundfeld beim Öffnen ausgeben (z. B. 20261209:RH57)")
    ap.add_argument("--oeffnen-json", default="")
    ap.add_argument("--nb-aufnahme", action="store_true", help="Aufnahme im Nur-Befund-Modus (Knopf/F10/SpeechMike-HID); lokal "
                    "(Soll-Basis, STT abgefangen) oder mit --url + --tag + --nb-fall/--alt-fall gegen die echte Übung (echte STT)")
    ap.add_argument("--nb-fall", default="", help="Nur-Befund-Fall (echte Übung, z. B. RH57)")
    ap.add_argument("--alt-fall", default="", help="Regressionsfall alte Ansicht (echte Übung, z. B. RH56)")
    ap.add_argument("--beleg-json", default="", help="Befundfelder der Nur-Befund-Aufnahme als JSON")
    a = ap.parse_args()
    td = tempfile.mkdtemp(prefix="uebung_e2e_", dir=str(SHOTS))
    srv = ablage = None
    ids = {}
    nb_lokal = a.nb_aufnahme and not a.url
    if a.nb_aufnahme and not a.live:
        a.live, _s = testdiktat_wav(pathlib.Path(td) / "nb_testdiktat.wav")
    if nb_lokal:
        srv, url, ids = soll_aufbauen(td)
        url += "&nurbefund=1"
        a.kuerzel = "rg"
        key, kennwort = falscher_schluessel(), "probe-rg"
        import soll_faelle as S
        a.tag = S.SOLL_TAG
        a.nb_fall = a.nb_fall or ids["NB-LIVE"]
        prog = json.loads((pathlib.Path(td) / "basis" / "daten" / S.SOLL_TAG / "geruest" / "prog.json").read_text(encoding="utf-8"))
        a.alt_fall = a.alt_fall or next(fid for fid, e in sorted(prog["faelle"].items(), key=lambda x: int(x[0][2:]))
                                        if not (e.get("rg") or {}).get("normal"))
        startansicht_tage(pathlib.Path(td) / "basis", S.SOLL_TAG)
    elif a.soll or a.vorschau:
        srv, url, ids = soll_aufbauen(td)
        url += "&nurbefund=0"     # klassische Soll-Fälle ohne Nur Befund; NB-Fälle danach mit nurbefund=1
        a.kuerzel = "rg"
        key, kennwort = falscher_schluessel(), "probe-rg"
    elif a.probe:
        srv, url, ablage = probe_aufbauen(td)
        key, kennwort = falscher_schluessel(), f"probe-{a.kuerzel}"
    elif a.oeffnen:      # nur Öffnen (kein Modell): ein Probe-Schlüssel genügt
        url, key, kennwort = a.url, falscher_schluessel(), vw_kennwort(a.kuerzel)
    else:
        url, key, kennwort = a.url, pathlib.Path(os.environ["PRAXIS_KEY"]).read_text(), vw_kennwort(a.kuerzel)
    if a.kennzeichnen:
        url += ("&" if "?" in url else "?") + "probe=1"
    groesse = "handy" if a.handy else "pc"
    herkunft = re.match(r"^(https?://[^/]+)", url).group(1)
    anfragen, fremd = [], []
    args = ["--mute-audio", "--autoplay-policy=no-user-gesture-required", *(["--use-angle=metal"] if sys.platform == "darwin" else []), "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]
    if a.resolve:
        h, ip = a.resolve.split("=")
        args.append(f"--host-resolver-rules=MAP {h} {ip}")
    if a.live:
        args += ["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"]
    with sync_playwright() as p:
        b = p.chromium.launch(args=args)
        geraet = dict(viewport={"width": 390, "height": 844}, device_scale_factor=3, is_mobile=True, has_touch=True,
                      user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like "
                                 "Gecko) Version/18.0 Mobile/15E148 Safari/604.1") if a.handy else dict(viewport={"width": 1500, "height": 900})
        ctx = b.new_context(**geraet, accept_downloads=True, permissions=["clipboard-read", "clipboard-write", "microphone"])
        if a.nb_aufnahme:
            ctx.add_init_script(HID_ATTRAPPE)
        if nb_lokal:   # Modell = Soll-Attrappe, STT = das Testdiktat (ohne Geld); echte STT nur mit --url + PRAXIS_KEY
            soll_abfangen(ctx)
            ctx.route("https://eu-speech.googleapis.com/**", lambda r: r.fulfill(status=200, content_type="application/json",
                      body=json.dumps({"results": [{"alternatives": [{"transcript": STT_TEXT[0]}]}]})))
        elif a.soll or a.vorschau:
            soll_abfangen(ctx)
            if a.live:
                MIKRO["s"] = wav_sekunden(a.live)
                ctx.route("https://eu-speech.googleapis.com/**", lambda r: r.fulfill(status=200, content_type="application/json",
                          body=json.dumps({"results": [{"alternatives": [{"transcript": MIKRO["text"]}]}]})))
        elif a.probe:
            abfangen(ctx)
        if a.live:   # Mikrofon = WAV (Chromiums Datei-Attrappe greift headless nicht): getUserMedia liefert den WAV-Strom
            import base64
            b64 = base64.b64encode(pathlib.Path(a.live).read_bytes()).decode()
            ctx.add_init_script("""(() => { const b64 = '%s';
  const echt = navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);
  navigator.mediaDevices.getUserMedia = async (c) => { if (!c || !c.audio) return echt(c);
    const ctx = new AudioContext(); const bytes = Uint8Array.from(atob(b64), ch => ch.charCodeAt(0));
    const buf = await ctx.decodeAudioData(bytes.buffer); const src = ctx.createBufferSource(); src.buffer = buf;
    const ziel = ctx.createMediaStreamDestination(); src.connect(ziel); src.start(); return ziel.stream; };
})();""" % b64)
        pg = ctx.new_page()
        pg.on("dialog", lambda d: (print("DIALOG:", d.message[:120]), d.dismiss()))
        konsole = []    # kaiscribe-uebung-geruest-fehlt-n2: Diagnose „Befund aus Text“ gesperrt (Konsolenfehler mitschreiben)
        pg.on("console", lambda m: konsole.append(f"{m.type}: {m.text[:200]}") if m.type in ("error", "warning") else None)
        pg.on("pageerror", lambda e: konsole.append(f"pageerror: {str(e)[:200]}"))

        def anfrage(r):
            u = r.url
            anfragen.append(u)
            if not (u.startswith(herkunft) or ERLAUBT.match(u) or u.startswith("data:") or u.startswith("blob:")):
                fremd.append(u[:80])
        pg.on("request", anfrage)
        pg.goto(url)
        check("1 roter Balken „ÜBUNG – nichts wird gesendet“", pg.locator(".uebung-balken").inner_text(timeout=15000).startswith("ÜBUNG – nichts wird gesendet"))
        if a.handy:   # am Handy gibt es kein Drag-and-drop: Schlüssel über die Dateiauswahl
            kd = pathlib.Path(td) / "praxis-key.json"
            kd.write_text(key)
            pg.set_input_files(".gate-card input[type=file]", str(kd))
            kd.unlink()
        else:
            pg.click("text=Schlüssel einfügen")
            pg.fill(".paste-area", key)
            pg.click("text=Übernehmen")
        pg.wait_for_selector("#ue-titel", timeout=30000)
        pg.select_option("select[aria-label='Kürzel']", a.kuerzel)
        pg.fill("input[aria-label='Kennwort']", "falsch-falsch")
        pg.click("button:has-text('Anmelden')")
        pg.wait_for_selector(".gate-error", timeout=10000)
        check("2 falsches Kennwort abgewiesen", "falsch" in pg.locator(".gate-error").inner_text().lower())
        pg.fill("input[aria-label='Kennwort']", kennwort)
        pg.click("button:has-text('Anmelden')")
        pg.wait_for_selector("#ue-titel", state="detached", timeout=20000)
        balken = pg.locator(".uebung-balken").inner_text()
        check("2 angemeldet, Variante anonym im Balken", f"· {a.kuerzel} · anonym" in balken, balken)
        vorige = {"art": None}

        def version_waehlen(ziel):
            """☰/Versionsknopf → Eintrag, dessen Text mit ziel (live → „Heute live“, morgen → „Morgen“, sonst Nummer) passt."""
            pg.wait_for_selector("#uv-knopf", timeout=20000)
            pg.click("#uv-knopf")
            pg.wait_for_selector("#uv-panel button", timeout=10000)
            texte = pg.locator("#uv-panel button").all_inner_texts()
            on = pg.locator("#uv-panel button.on").all_inner_texts()
            vorige["art"] = vorige["art"] or (on[0] if on else None)
            such = {"live": "Heute live", "morgen": "Morgen"}.get(ziel, ziel)
            ziel_knopf = pg.locator("#uv-panel button", has_text=such).first
            check(f"V0 Version „{ziel}“ im Menü (Einträge: {len(texte)})", ziel_knopf.count() > 0, texte)
            with pg.expect_navigation(timeout=30000):
                ziel_knopf.click()
            pg.wait_for_load_state("domcontentloaded")
            time.sleep(1.5)
            return on

        if a.version:
            ein = pg.locator("#uv-knopf")
            ein.wait_for(timeout=20000)
            # Auto-Wechsel nach der Anmeldung (gewählte Version ≠ Seite) abwarten
            time.sleep(4)
            pg.wait_for_selector(".uebung-balken", timeout=20000)
            titel = pg.locator("#uv-knopf").inner_text() if pg.locator("#uv-knopf").count() else ""
            print("VERSIONSKNOPF:", titel)
            vorher_on = version_waehlen(a.version)
            print("VORIGE_WAHL:", vorher_on)
            pg.wait_for_selector(".uebung-balken", timeout=20000)
            print("VERSIONSKNOPF_NEU:", pg.locator("#uv-knopf").inner_text())
        if a.nb_aufnahme:
            if nb_lokal:
                startansicht_lauf(pg, a.tag, ids["NB-SCHREIB-GELB"], a.alt_fall)
                notiz_hermes_lauf(pg, pathlib.Path(td) / "basis", a.nb_fall, wav_sekunden(a.live))
            beleg = nb_aufnahme_lauf(pg, a.nb_fall, a.alt_fall, wav_sekunden(a.live), a.tag, NB_TESTDIKTAT if nb_lokal else "")
            if a.beleg_json:
                pathlib.Path(a.beleg_json).write_text(json.dumps(beleg, ensure_ascii=False, indent=1), encoding="utf-8")
            if nb_lokal:
                startansicht_kp(pg, url, key)
            check("9 keine Anfrage an fremde Ziele", not fremd, fremd[:5])
            if a.version and not a.version_bleibt and vorige["art"]:
                version_waehlen(vorige["art"].splitlines()[0].lstrip("● ").strip())
            b.close()
            if srv:
                srv.shutdown()
            print(f"\nFEHLER: {fails}")
            sys.exit(1 if fails else 0)
        if a.soll or a.oeffnen or a.vorschau:
            if a.soll or a.vorschau:
                def nb_seite():   # Nur-Befund-Fälle: Seite mit Nur Befund (rg) neu laden + anmelden
                    pg.goto(url.replace("nurbefund=0", "nurbefund=1"))
                    pg.locator(".uebung-balken").wait_for(timeout=15000)
                    time.sleep(1)
                    if pg.locator("text=Schlüssel einfügen").count():
                        pg.click("text=Schlüssel einfügen")
                        pg.fill(".paste-area", key)
                        pg.click("text=Übernehmen")
                    try:
                        pg.wait_for_selector("#ue-titel", timeout=6000)
                        anmelden = True
                    except Exception:  # noqa: BLE001 – Sitzung blieb bestehen
                        anmelden = False
                    if anmelden:
                        pg.select_option("select[aria-label='Kürzel']", a.kuerzel)
                        pg.fill("input[aria-label='Kennwort']", kennwort)
                        pg.click("button:has-text('Anmelden')")
                        pg.wait_for_selector("#ue-titel", state="detached", timeout=20000)

                def kp_seite():   # kp-Soll-Fälle: Seite neu laden (Sitzung nur im Speicher) + als kp anmelden
                    pg.goto(url)
                    pg.locator(".uebung-balken").wait_for(timeout=15000)
                    time.sleep(1)
                    if pg.locator("text=Schlüssel einfügen").count():
                        pg.click("text=Schlüssel einfügen")
                        pg.fill(".paste-area", key)
                        pg.click("text=Übernehmen")
                    pg.wait_for_selector("#ue-titel", timeout=20000)
                    pg.select_option("select[aria-label='Kürzel']", "kp")
                    pg.fill("input[aria-label='Kennwort']", "probe-kp" if kennwort.startswith("probe-") else vw_kennwort("kp"))
                    pg.click("button:has-text('Anmelden')")
                    pg.wait_for_selector("#ue-titel", state="detached", timeout=20000)
                    balken_kp = pg.locator(".uebung-balken").inner_text()
                    check("S kp angemeldet (kp-Soll-Fälle)", "· kp ·" in balken_kp, balken_kp)
                if a.vorschau:
                    nb_seite()
                    vorschau_lauf(pg, ids)
                else:
                    erg = soll_lauf(pg, ids, a.soll_json, a.soll_fall, nb_seite, kp_seite)
                    print("SOLL_BROWSER " + json.dumps({"faelle": len(erg), "gruen": sum(e["ok"] for e in erg)}))
                    if not all(e["ok"] for e in erg) and konsole:     # Fehlersuche: Konsole des Browsers (Fehler/Warnungen)
                        print("KONSOLE " + json.dumps(konsole[-15:], ensure_ascii=False))
            else:
                t, fall = a.oeffnen.split(":")
                oeffnen_lesen(pg, t, fall, a.oeffnen_json)
            check("9 keine Anfrage an fremde Ziele", not fremd, fremd[:5])
            b.close()
            if srv:
                srv.shutdown()
            print(f"\nFEHLER: {fails}")
            sys.exit(1 if fails else 0)
        if a.tag:
            pg.select_option("select[aria-label='Übungstag']", a.tag)
        pg.wait_for_selector(".uebung-fall", state="attached", timeout=20000)
        n_faelle = pg.locator(".uebung-fall").count()
        check("3 Fallliste da", n_faelle >= 1, n_faelle)
        if a.probe:
            check("3 alle Fälle des Tags für kp UND rg (4 von 4, ordi-setting-n1)", n_faelle == 4, n_faelle)
        pg.screenshot(path=str(SHOTS / f"uebung_{a.kuerzel}_{groesse}_liste.png"))
        if a.handy:
            check("H1 Handy: Fall-Auswahl oben statt Liste", pg.locator("select[aria-label='Fall']").is_visible()
                  and not pg.locator(".uebung-liste").is_visible())
        ergebnisse = []
        start = a.start if a.start >= 0 else max(0, n_faelle - a.faelle)
        for i in range(min(a.faelle, n_faelle - start)):
            if a.fall:
                el = pg.locator(".uebung-fall", has_text=re.compile(r"^\s*" + re.escape(a.fall) + r"\b")).first
                soll_id = el.locator("strong").inner_text().strip()
                el.click()
            elif a.handy:
                pg.select_option("select[aria-label='Fall']", index=start + i + 1)
                soll_id = pg.eval_on_selector("select[aria-label='Fall']", "s => s.value")
            else:
                el = pg.locator(".uebung-fall").nth(start + i)
                soll_id = el.locator("strong").inner_text().strip()
                el.click()
            # kaiscribe-uebung-geruest-fehlt-n2 (Freigabe 3.35.14 rot, 2 von 3 Läufen): die Karte des VORIGEN Falls steht noch,
            # bis der neue Fall geladen ist – erst dann tippen (das Gerüst leert beim Laden das Textfeld, Knopf wieder gesperrt)
            pg.wait_for_function("id => { const k = document.querySelector('.uebung-karte strong');"
                                 " return !!k && k.textContent.trim() === id; }", arg=soll_id, timeout=20000)
            if a.handy and i == 0:
                breit = pg.evaluate("() => [document.documentElement.scrollWidth, window.innerWidth]")
                check("H2 Handy: kein seitliches Scrollen", breit[0] <= breit[1] + 1, breit)
                klein = pg.evaluate("""() => [...document.querySelectorAll('.workspace button, .uebung-handyleiste button, .topbar button, .workspace select')]
                  .filter(b => b.offsetParent !== null).map(b => [b.textContent.trim().slice(0, 20) || b.getAttribute('aria-label'), Math.round(b.getBoundingClientRect().height)])
                  .filter(([, h]) => h < 44)""")
                check("H3 Handy: Knöpfe mindestens 44 px hoch", not klein, klein)
                leiste = pg.locator(".uebung-handyleiste").inner_text()
                check("H4 Handy: sichtbare Knöpfe Diktat + Abgabe", "Diktat" in leiste and "Abgabe" in leiste, leiste)
                check("H5 Handy: Befund aus Text sichtbar", pg.locator("button:has-text('Befund aus Text')").is_visible())
                pg.screenshot(path=str(SHOTS / f"uebung_{a.kuerzel}_{groesse}_fall.png"), full_page=True)
            karte = pg.locator(".uebung-karte").inner_text()
            check(f"4.{i} Fallkarte (Leistung, Alter)", "Leistung:" in karte and " J." in karte)
            check(f"4.{i} Fallkarte ohne Lösung/Nummer", not re.search(r"\b\d{11}\b", karte))
            if a.probe and karte.strip().startswith("RH12"):
                rv = pg.locator(".report-view").inner_text()
                check(f"G1.{i} Gerüst wie in der Ordi steht beim Öffnen im Befund (IB-Lab-Satz HIPPO)", IBL_SATZ in rv, rv[:200])
                check(f"G2.{i} Fallkarte nennt Ansicht + IB-Lab-Band", "Ansicht:" in karte and "HIPPO" in karte, karte[:300])
                pg.screenshot(path=str(SHOTS / f"uebung_{a.kuerzel}_{groesse}_geruest.png"), full_page=True)
            live = bool(a.live) and i == 0
            t0 = time.time()
            if live:
                pg.keyboard.press("F10")
                time.sleep(9)
                pg.keyboard.press("F10")
                pg.wait_for_function("() => document.querySelector('.editor-report, .report-view:not(.report-empty)') !== null"
                                     " && !document.querySelector('.panel-report .spin')", timeout=180000)
            else:
                # kaiscribe-uebung-geruest-fehlt-n1: der Fall lädt asynchron fertig (Gerüst, Status) und kann das eben
                # getippte Feld wieder leeren → Knopf gesperrt; dann erneut tippen, bis „Befund aus Text“ frei ist
                knopf = pg.locator("button:has-text('Befund aus Text')")
                frei = False
                for _v in range(4):
                    pg.locator("textarea.editor").first.fill(a.diktat or DIKTATE[i % len(DIKTATE)])
                    try:
                        pg.wait_for_function("() => { const b = [...document.querySelectorAll('button')].find(x =>"
                                             " x.textContent.includes('Befund aus Text')); return b && !b.disabled; }",
                                             timeout=15000)
                        frei = True
                        break
                    except Exception:  # noqa: BLE001
                        # kaiscribe-uebung-geruest-fehlt-n2 (Freigabe 3.35.14 rot: Knopf blieb gesperrt) – warum?
                        print(f"KNOPF_GESPERRT {i}.{_v} " + json.dumps(pg.evaluate(
                            "() => { const p = document.querySelector('.state-pill'); const t = document.querySelector('textarea.editor');"
                            " return {pill: p ? p.className : null, titel: p ? p.title : null, text: t ? t.value.length : null,"
                            " karte: (document.querySelector('.uebung-karte')||{}).innerText?.slice(0, 40)}; }"), ensure_ascii=False))
                        time.sleep(2)
                if not frei:
                    pg.screenshot(path=str(SHOTS / f"uebung_{a.kuerzel}_{groesse}_knopf_gesperrt_{i}.png"), full_page=True)
                    print("KONSOLE " + json.dumps(konsole[-15:], ensure_ascii=False))
                knopf.click()
            pg.wait_for_function("() => { const b = [...document.querySelectorAll('button')].find(x => x.textContent.includes('Abgeben'));"
                                 " return b && !b.disabled; }", timeout=180000)
            dauer = time.time() - t0
            pg.click(".seg button:text-is('Bearbeiten')")
            befund = pg.input_value(".editor-report")
            pg.click(".seg button:text-is('Formatiert')")
            if a.diktat:
                print("BEFUND_BEGINN>>>\n" + befund + "\n<<<BEFUND_ENDE")
                body = pg.locator("body").inner_text()
                print("PRUEFZEILEN>>>", [z.strip() for z in body.splitlines() if re.search(r"Vorbefund|Voruntersuchung|nicht diktiert|bitte prüfen|⚠", z)][:12])
            check(f"5.{i} Befund wie live ({'Diktat/STT' if live else 'Text'}): Titel + Befund + Ergebnis",
                  befund.startswith("## ") and "Ergebnis" in befund, befund[:120])
            if a.handy:
                pg.click(".uebung-handyleiste button:has-text('Abgabe')")
            else:
                pg.click("button:has-text('Abgeben')")
            pg.wait_for_selector("text=Abgelegt:", state="attached", timeout=20000)
            hint = pg.locator(".panel-report .hint").text_content()
            m = re.search(r"Abgelegt: (\S+\.docx)", hint)
            check(f"6.{i} Abgabe → Ablage, ohne Übereinstimmungs-Zahl (kein Vergleich mit damals)", bool(m)
                  and "Übereinstimmung" not in hint, hint)
            # ── Korrigieren im Browser (kaiscribe-uebung-n2) ──
            pg.wait_for_selector(".uebung-korr", timeout=10000)
            blatt = pg.locator(".cas-blatt").inner_text()
            check(f"K1.{i} Korrigieren öffnet nach der Abgabe (CAS-Layout: Kopf, QR, Titel, Unterschrift)",
                  all(x in blatt for x in ("Röntgen am Kai", "QR", "Untersuchungstag", "(Übung)"))
                  and pg.locator(".cas-titel").count() >= 1 and pg.locator(".cas-text").count() >= 1, blatt[:200])
            feld = pg.locator(".cas-text").first
            alt = feld.input_value()
            feld.fill(alt + "\nZusätzlich kleiner Gelenkerguss.")
            if i == 0:
                pg.screenshot(path=str(SHOTS / f"uebung_{a.kuerzel}_{groesse}_korrigieren.png"), full_page=True)
            pg.click("button:has-text('Korrektur speichern')")
            pg.wait_for_selector(".uebung-korr-stand:has-text('Fassung 1 gespeichert')", timeout=15000)
            feld.fill(feld.input_value() + " Retropatellar betont.")
            pg.click("button:has-text('Korrektur speichern')")
            pg.wait_for_selector(".uebung-korr-stand:has-text('Fassung 2 gespeichert')", timeout=15000)
            feld.fill("Weg damit")
            pg.click("button:has-text('Verwerfen')")
            check(f"K2.{i} zweimal gespeichert, Verwerfen holt die letzte Fassung", "Retropatellar betont." in feld.input_value()
                  and "Weg damit" not in feld.input_value(), feld.input_value()[-80:])
            pg.click(".uebung-korr button:has-text('Lösung zeigen')")
            pg.wait_for_selector(".uebung-loesung", timeout=15000)
            lz = pg.locator(".uebung-loesung").text_content()
            # NACHTRAG Georg 09.12.2026: Lösung weiter zeigen (auch Handy), aber NICHT vergleichen
            check(f"7.{i} Lösung = damals vidierter Befund, sichtbar", "Mäßige Gonarthrose" in lz
                  and pg.locator(".uebung-echt").is_visible(), lz[:200])
            check(f"7b.{i} Lösung ohne Vergleich (keine Markierung, keine Stufen)",
                  pg.locator(".uebung-loesung del").count() + pg.locator(".uebung-loesung ins").count() == 0
                  and "1 · KaiScribe-Abgabe" not in lz and pg.locator(".uebung-stufen-wahl").count() == 0, lz[:200])
            if i == 0:
                pg.screenshot(path=str(SHOTS / f"uebung_{a.kuerzel}_{groesse}_loesung.png"), full_page=bool(a.handy))
            pg.click(".uebung-loesung .gate-close")
            with pg.expect_download(timeout=20000) as dl:
                pg.click(".panel-report button:has-text('Word')")
            d = dl.value
            ziel = pathlib.Path(td) / d.suggested_filename
            d.save_as(str(ziel))
            check(f"8.{i} Word-Download (docx)", ziel.read_bytes()[:2] == b"PK" and ziel.suffix == ".docx", d.suggested_filename)
            ergebnisse.append({"fall": i + 1, "art": "live-STT" if live else "text", "s": round(dauer, 1),
                               "ablage": m.group(1) if m else None, "aehnlich": None})
            pg.keyboard.press("F9")
            time.sleep(0.5)
        sperre = pg.evaluate("() => (window.__uebungSperre || []).map(v => v.art)")
        try:
            clip = pg.evaluate("() => navigator.clipboard.readText()")
        except Exception:  # noqa: BLE001
            clip = ""
        check("9 Zwischenablage nie beschrieben (kein Befund drin)", "Ergebnis" not in (clip or "") and "Befund" not in (clip or ""))
        check("9 Sperre aktiv (window.__uebungSperre vorhanden)", isinstance(sperre, list), sperre)
        check("9 keine Anfrage an fremde Ziele (nur STT/KI/Drive/Übungsdienst)", not fremd, fremd[:5])
        pg.screenshot(path=str(SHOTS / f"uebung_{a.kuerzel}_{groesse}_ende.png"))
        if a.version and not a.version_bleibt and vorige["art"]:
            # Georgs/Peters gespeicherte Versionswahl (gilt je Kürzel an jedem Gerät) wiederherstellen
            version_waehlen(vorige["art"].splitlines()[0].lstrip("● ").strip())
            print("VERSION_ZURUECK:", pg.locator("#uv-knopf").inner_text())
        b.close()
    if ablage:
        dateien = sorted(str(x.relative_to(ablage)) for x in ablage.rglob("*") if x.is_file())
        check("10 Ablage <tag>/<kürzel>/<RH>_<kürzel>.docx + .html", any(x.endswith(f"_{a.kuerzel}.docx") for x in dateien)
              and any(x.endswith(".html") for x in dateien), dateien)
        kjs = sorted(ablage.rglob("*.korrektur.json"))
        kj = json.loads(kjs[0].read_text(encoding="utf-8")) if kjs else {}
        check("10 Korrektur neben der Abgabe (.korrektur.json + .html, 2 Fassungen)", kjs and len(kj.get("fassungen", [])) == 2
              and "Gelenkerguss" in kj.get("korrigiert", "") and kjs[0].with_suffix(".html").is_file()
              and bool(kj.get("probe")) == a.kennzeichnen, (dateien, kj.get("probe")))
    if srv:
        srv.shutdown()
    print("ERGEBNIS " + json.dumps({"kuerzel": a.kuerzel, "groesse": groesse, "faelle": ergebnisse, "sperre_versuche": len(sperre),
                                    "anfragen": len(anfragen), "fremd": len(fremd)}))
    print(f"\nFEHLER: {fails}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
