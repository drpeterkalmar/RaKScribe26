#!/usr/bin/env python3
"""Browser-Probe „Alle Befunde“ + Aussprache-Reiter (kaiscribe-wortlaut-alle-befunde-n1, nur rg) – lokal, ohne Geld, ohne Patientendaten.

Aufbau wie e2e_wortlaut_web.py (Übungsdienst im Prozess, Kunst-Mikrofon, Spracherkennung abgefangen). Geprüft: erster Reiter
ist „Alle Befunde“, „Passt“/Satz schreiben/„Zurück“ gespeichert, andere Reiter: Falsch Gehörtes sofort gelernt, Text gleich,
anderer Satz lernt nichts, „stimmt nicht? antippen“ nimmt es zurück.

  /usr/bin/python3 tools/uebung/e2e_alle_befunde_web.py [--handy] [--bilder DIR]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import subprocess
import sys
import tempfile
import threading

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, HIER)
from playwright.sync_api import sync_playwright  # noqa: E402
from e2e_wortlaut_web import MIKRO, schluessel  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--handy", action="store_true")
    ap.add_argument("--bilder", default=None)
    a = ap.parse_args()
    import uebung_kern as K  # noqa: PLC0415
    import uebung_dienst as D  # noqa: PLC0415
    import wortlaut_modul as WM  # noqa: PLC0415
    fehler = []

    def check(was, ok, mehr=""):
        print(("✅ " if ok else "❌ ") + was + ("" if ok else f"  {str(mehr)[:300]}"))
        if not ok:
            fehler.append(was)
    blatt, sp = next((i, z["key"]) for i, b in enumerate(WM.liste()["blaetter"]) if b["name"] == "LWS"
                     for z in b["zeilen"] if z["key"].endswith("|spondylose"))
    with tempfile.TemporaryDirectory() as td:
        bau, basis = os.path.join(td, "wl"), os.path.join(td, "basis")
        r = subprocess.run(["npx", "vite", "build", "--config", "wortlaut/vite.config.ts", "--outDir", bau, "--emptyOutDir"],
                           cwd=os.path.join(REPO, "web_app"), capture_output=True, text=True, timeout=600)
        if r.returncode:
            print("E2E_ALLE_BEFUNDE FEHLER Bau", (r.stdout + r.stderr)[-600:])
            return 1
        os.makedirs(os.path.join(basis, "daten", "20991212"))
        os.makedirs(os.path.join(basis, "web"))
        with open(os.path.join(basis, "web", "index.html"), "w", encoding="utf-8") as f:
            f.write("<!doctype html><title>Übung</title>")
        with open(os.path.join(basis, "daten", "20991212", "anonym.json"), "w", encoding="utf-8") as f:
            json.dump({"tag": "20991212", "faelle": []}, f)
        with open(os.path.join(basis, "konten.json"), "w", encoding="utf-8") as f:
            json.dump({"rg": K.kennwort_hash("probe-rg")}, f)
        WM.WEB = bau
        d = D.Dienst(basis, uhr=lambda: dt.datetime(2026, 12, 26, 20, 0))
        d.ks_prog = os.path.join(REPO, "source_code")
        srv = D.server(d, "127.0.0.1", 0)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        gehoert = {"t": ""}

        def ablage():
            p = os.path.join(basis, "wortlaut", "rg.json")
            return json.load(open(p, encoding="utf-8")) if os.path.isfile(p) else {}
        with sync_playwright() as p:
            b = p.chromium.launch(args=["--mute-audio", "--autoplay-policy=no-user-gesture-required"])
            geraet = dict(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True) \
                if a.handy else dict(viewport={"width": 1400, "height": 900})
            ctx = b.new_context(**geraet, permissions=["microphone"])
            ctx.add_init_script(MIKRO)
            ctx.add_init_script("try { localStorage.setItem('key_version','2'); localStorage.setItem('praxis_stt_key', %s);"
                                " localStorage.setItem('anthropic_api_key','sk-ant-probe'); } catch (e) {}" % json.dumps(json.dumps(schluessel())))
            ctx.route("https://oauth2.googleapis.com/**", lambda r: r.fulfill(
                status=200, content_type="application/json", body='{"access_token":"t","expires_in":3600}'))
            ctx.route("https://eu-speech.googleapis.com/**", lambda r: r.fulfill(
                status=200, content_type="application/json", body=json.dumps({"results": [{"alternatives": [{"transcript": gehoert["t"]}]}]})))
            ctx.route("https://api.anthropic.com/**", lambda r: r.abort())
            ctx.route("https://www.googleapis.com/**", lambda r: r.fulfill(status=404, body="{}"))
            pg = ctx.new_page()

            def warte(bed):
                for _ in range(150):
                    if bed():
                        return True
                    pg.wait_for_timeout(100)
                return False

            def bild(n):
                if a.bilder:
                    os.makedirs(a.bilder, exist_ok=True)
                    pg.screenshot(path=os.path.join(a.bilder, f"alle_{'handy' if a.handy else 'pc'}_{n}.png"))
            pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/wortlaut/")
            pg.click(".wl-kuerzel button:text-is('rg')")
            pg.fill("input[type=password]", "probe-rg")
            pg.click(".wl-gross")
            pg.wait_for_selector(".wl-tz", timeout=20000)
            # ── erster Reiter: Text ──
            check("erster Reiter heißt „Alle Befunde“ und ist offen", "Alle Befunde" in pg.inner_text(".wl-reiter button.an"))
            bild("1_text")
            z = f'.wl-z[data-key="{pg.get_attribute(".wl-tz", "data-key")}"]'
            key = pg.get_attribute(z, "data-key")
            alt = pg.locator(z + " .wl-satz[data-teil=B] .wl-text").first.inner_text()
            pg.locator(z + " .wl-satz[data-teil=B] .wl-schreiben").first.click()
            pg.fill(z + " .wl-feld textarea", "Mein eigener Satz.")
            pg.press(z + " .wl-feld textarea", "Enter")
            check("Satz geschrieben → in der Zeile", warte(lambda: "Mein eigener Satz." in pg.inner_text(z)), pg.inner_text(z))
            pg.click(z + " .wl-zurueck")
            check("„Zurück“ stellt den Satz her", warte(lambda: alt in pg.inner_text(z) and "Mein eigener" not in pg.inner_text(z)), pg.inner_text(z))
            pg.click(z + " [data-testid=passt]")
            check("„Passt“ → gilt, gespeichert", warte(lambda: "gilt im Diktat" in pg.inner_text(z)) and key in (ablage().get("texte") or {}))
            pg.reload()
            pg.wait_for_selector(z)
            check("nach dem Neuladen noch bestätigt", "gilt im Diktat" in pg.inner_text(z))
            # ── übrige Reiter: nur Aussprache ──
            pg.locator(".wl-reiter button").nth(blatt + 1).click()
            s = f'.wl-z[data-key="{sp}"]'
            pg.wait_for_selector(s)
            text = pg.inner_text(s + " [data-testid=nurtext]")
            vor = json.dumps(ablage().get("texte"), sort_keys=True)

            def sprich(t):
                gehoert["t"] = t
                pg.click(s + " .wl-vorschlag")
                pg.wait_for_selector(s + "[data-art=aufnahme]", timeout=5000)
                pg.wait_for_function("k => { const e = document.querySelector(`[data-key=\"${k}\"]`); return e && !['aufnahme', 'rechnet'].includes(e.dataset.art); }",
                                     arg=sp, timeout=25000)
            sprich("Coxarthrose rechts.")
            check("anderer Satz: Hinweis, nichts gelernt", not ablage().get("hoerfehler") and not pg.query_selector(s + " [data-testid=gelernt]"), ablage().get("hoerfehler"))
            sprich("Mäßiggradige Spondilohse L4/L5.")
            check("falsch Gehörtes sofort gelernt", bool(pg.query_selector(s + " [data-testid=gelernt]")) and "Spondilohse" in json.dumps(ablage().get("hoerfehler")),
                  pg.inner_text(s))
            check("Text bleibt beim Sprechen gleich", pg.inner_text(s + " [data-testid=nurtext]") == text
                  and json.dumps(ablage().get("texte"), sort_keys=True) == vor)
            bild("2_aussprache")
            pg.click(s + " [data-testid=gelernt]")
            check("„stimmt nicht? antippen“ nimmt es zurück", warte(lambda: not pg.query_selector(s + " [data-testid=gelernt]")))
            sperre = pg.evaluate("() => (window.__uebungSperre || []).length")
            check("Sperre 0 Versuche", not sperre, sperre)
            b.close()
        srv.shutdown()
        srv.server_close()
    print("E2E_ALLE_BEFUNDE", "GRUEN" if not fehler else "ROT")
    return 0 if not fehler else 1


if __name__ == "__main__":
    sys.exit(main())
