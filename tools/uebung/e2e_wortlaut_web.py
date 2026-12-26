#!/usr/bin/env python3
"""Browser-Probe Reiter „Wortlautliste“ (kaiscribe-wortlaut-training-n1) – lokal, ohne Geld, ohne Patientendaten.

Übungsdienst im Prozess (Test-Basis, Konto kp – rg hat seit 26.12.2026 „Alle Befunde“, Probe dort: e2e_alle_befunde_web.py) + eigener Web-Bau des Reiters, Chromium mit Kunst-Mikrofon (Ton, dann
Stille → die Pause beendet die Aufnahme). Spracherkennung (chirp_3) und Claude werden abgefangen (feste Antworten), die
Befund-Kette ist echt (nur_befund der Repo-Fassung). Geprüft: Anmelden, Blatt wählen, Zeile antippen → Aufnahme läuft
sofort → Pause stoppt → Beschreibung + Ergebnis in der Zeile (Zeit Stopp → Anzeige ≤ 2 s), nächste Zeile antippen → vorige
grün + gespeichert, Fortschritt, Ändern (kaiscribe-wortlaut-antippen-n1): Normalsatz antippen schaltet um (keine Aufnahme, keine
Bestätigung), EIN Satz neu diktiert ersetzt nur diesen, neu laden → Stand bleibt, auch in der grünen Zeile änderbar, harte Sperre 0 Versuche.
Jeder Satz (kaiscribe-wortlaut-frei-n1): schreiben, Esc, leer speichern, „+ Satz“ geschrieben/gesprochen, „Zurück“, „trotzdem behalten“,
Normalsatz umschreiben, Neuladen behält alles, Hörfehler „HTB“ → H-TEP und zurück, Handy-Größe (Touch). Bildschirmfotos in --bilder.

  /usr/bin/python3 tools/uebung/e2e_wortlaut_web.py [--handy] [--bilder DIR]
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
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, HIER)
from playwright.sync_api import sync_playwright  # noqa: E402

DIKTAT = "Mäßiggradige Steatosis hepatis."
SATZ_NEU = "Mäßiggradig echoreiches Leberparenchym."
EIGEN = "Mein satz mit 1,5 cm genau so"


# Kunst-Mikrofon: 1,2 s Ton (Sprache), 2,6 s Stille, immer wieder. (Chromes Datei-Mikrofon setzt headless sekundenlang aus –
# die zweite Aufnahme derselben Seite blieb dann stumm.)
MIKRO = """navigator.mediaDevices.getUserMedia = async () => {
  const c = new AudioContext(), o = c.createOscillator(), g = c.createGain(), z = c.createMediaStreamDestination();
  o.frequency.value = 220; g.gain.value = 0;
  for (let i = 0; i < 100; i++) { g.gain.setValueAtTime(0.3, c.currentTime + i * 3.8); g.gain.setValueAtTime(0, c.currentTime + i * 3.8 + 1.2); }
  o.connect(g); g.connect(z); o.start();
  return z.stream;
};"""


def schluessel():
    from cryptography.hazmat.primitives.asymmetric import rsa  # noqa: PLC0415
    from cryptography.hazmat.primitives import serialization  # noqa: PLC0415
    k = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pem = k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()).decode()
    return {"type": "service_account", "client_email": "probe@probe.iam.gserviceaccount.com", "private_key": pem, "project_id": "probe"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--handy", action="store_true")
    ap.add_argument("--bilder", default=None)
    a = ap.parse_args()
    import uebung_kern as K  # noqa: PLC0415
    import uebung_dienst as D  # noqa: PLC0415
    import wortlaut_modul as WM  # noqa: PLC0415
    fehler = []
    with tempfile.TemporaryDirectory() as td:
        bau = os.path.join(td, "wl")
        r = subprocess.run(["npx", "vite", "build", "--config", "wortlaut/vite.config.ts", "--outDir", bau, "--emptyOutDir"],
                           cwd=os.path.join(REPO, "web_app"), capture_output=True, text=True, timeout=600)
        if r.returncode:
            print("E2E_WORTLAUT FEHLER Bau", (r.stdout + r.stderr)[-600:])
            return 1
        basis = os.path.join(td, "basis")
        os.makedirs(os.path.join(basis, "daten", "20991212"))
        os.makedirs(os.path.join(basis, "web"))
        with open(os.path.join(basis, "web", "index.html"), "w", encoding="utf-8") as f:
            f.write("<!doctype html><html><head><title>Übung</title></head><body>Übung</body></html>")
        with open(os.path.join(basis, "daten", "20991212", "anonym.json"), "w", encoding="utf-8") as f:
            json.dump({"tag": "20991212", "faelle": []}, f)
        with open(os.path.join(basis, "konten.json"), "w", encoding="utf-8") as f:
            json.dump({"kp": K.kennwort_hash("probe-kp")}, f)
        WM.WEB = bau
        d = D.Dienst(basis, uhr=lambda: dt.datetime(2026, 12, 21, 20, 0))
        d.ks_prog = os.path.join(REPO, "source_code")
        srv = D.server(d, "127.0.0.1", 0)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        WM.befund(d, "kp", "abdomen|leber|steatosis hepatis", DIKTAT, {})     # Kette einmal laden (im Dienst ist sie warm)
        url = f"http://127.0.0.1:{srv.server_address[1]}"
        sk = schluessel()
        stt_rufe, ki_rufe = [], []
        antwort = {"stt": DIKTAT}
        args = ["--mute-audio", "--use-angle=metal", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist",
                "--autoplay-policy=no-user-gesture-required"]
        with sync_playwright() as p:
            b = p.chromium.launch(args=args)
            geraet = dict(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True) \
                if a.handy else dict(viewport={"width": 1400, "height": 900})
            ctx = b.new_context(**geraet, permissions=["microphone"])
            ctx.add_init_script(MIKRO)
            ctx.add_init_script("try { localStorage.setItem('key_version','2'); localStorage.setItem('praxis_stt_key', %s);"
                                " localStorage.setItem('anthropic_api_key','sk-ant-probe'); } catch (e) {}"
                                % json.dumps(json.dumps(sk)))
            ctx.route("https://oauth2.googleapis.com/**", lambda r: r.fulfill(status=200, content_type="application/json",
                                                                             body='{"access_token":"t","expires_in":3600}'))

            def stt(route):
                stt_rufe.append(time.time())
                time.sleep(0.6)            # ungefähr die echte chirp_3-Zeit für ein kurzes Diktat
                route.fulfill(status=200, content_type="application/json",
                              body=json.dumps({"results": [{"alternatives": [{"transcript": antwort["stt"]}]}]}))
            ctx.route("https://eu-speech.googleapis.com/**", stt)

            def anth(route):
                ki_rufe.append(1)
                route.fulfill(status=200, content_type="application/json", body=json.dumps(
                    {"stop_reason": "end_turn", "content": [{"type": "text", "text": '{"ersetzen": [], "ergaenzen": []}'}],
                     "usage": {"input_tokens": 1, "output_tokens": 1}}))
            ctx.route("https://api.anthropic.com/**", anth)
            ctx.route("https://www.googleapis.com/**", lambda r: r.fulfill(status=404, body="{}"))
            pg = ctx.new_page()
            konsole = []
            pg.on("console", lambda m: konsole.append(m.text) if m.type == "error" else None)
            pg.goto(url + "/wortlaut/")
            pg.click(".wl-kuerzel button:text-is('kp')")
            pg.fill("input[type=password]", "probe-kp")
            pg.click(".wl-gross")
            pg.wait_for_selector("[data-testid=tabelle] .wl-z", timeout=20000)
            fp0 = pg.inner_text("[data-testid=fortschritt]")
            if " von " not in fp0:
                fehler.append("Fortschritt fehlt: " + fp0)
            pg.click(".wl-reiter button:has-text('Abdomen')")
            pg.wait_for_selector(".wl-z[data-key='abdomen|leber|steatosis hepatis']")
            if a.bilder:
                os.makedirs(a.bilder, exist_ok=True)
                pg.screenshot(path=os.path.join(a.bilder, f"wortlaut_{'handy' if a.handy else 'pc'}_1_liste.png"))
            z1 = ".wl-z[data-key='abdomen|leber|steatosis hepatis']"
            t0 = time.time()
            pg.click(z1)
            try:
                pg.wait_for_selector(z1 + "[data-art=aufnahme]", timeout=3000)
            except Exception:  # noqa: BLE001
                st = pg.query_selector("[data-testid=status]")
                print("E2E_WORTLAUT STATUS", st.inner_text() if st else "-", "KONSOLE", konsole[-5:])
                raise
            t_auf = time.time() - t0
            # Pause stoppt von selbst → rechnet → Ergebnis
            try:
                pg.wait_for_selector(z1 + " .wl-diktat", timeout=25000)
            except Exception:  # noqa: BLE001
                st = pg.query_selector("[data-testid=status]")
                print("E2E_WORTLAUT STATUS2", st.inner_text() if st else "-", "ART", pg.get_attribute(z1, "data-art"),
                      "STT", len(stt_rufe), "KONSOLE", konsole[-5:])
                raise
            t_stopp_anzeige = float(pg.inner_text(z1 + " .wl-zeit").replace(" s", "").replace(",", "."))
            inhalt = pg.inner_text(z1)
            if "Mäßiggradig erhöhte Echogenität des Leberparenchyms." not in inhalt or "Mäßiggradige Steatosis hepatis." not in inhalt:
                fehler.append("Ergebnis in der Zeile fehlt: " + inhalt[:300])
            if "Sag z. B.: Mäßiggradige Steatosis hepatis." not in inhalt or "<Grad>" in pg.inner_text("[data-testid=tabelle]"):
                fehler.append("Beispielsatz statt Platzhalter fehlt: " + inhalt[:200])
            if "fällt weg" not in inhalt.lower():
                fehler.append("weggefallener Normalsatz nicht gezeigt")
            pg.wait_for_function("() => !document.querySelector(\"[data-key='abdomen|leber|steatosis hepatis'][data-art=rechnet]\")",
                                 timeout=10000)
            time.sleep(0.5)
            if a.bilder:
                pg.screenshot(path=os.path.join(a.bilder, f"wortlaut_{'handy' if a.handy else 'pc'}_2_ergebnis.png"))
            # ── Ändern: Normalsatz umschalten (keine Aufnahme, nicht bestätigt) ──
            def ablage():
                return json.load(open(os.path.join(basis, "wortlaut", "kp.json"), encoding="utf-8"))["zeilen"]["abdomen|leber|steatosis hepatis"]

            def warte(bed, was):
                for _ in range(200):
                    if bed():
                        return True
                    pg.wait_for_timeout(100)
                fehler.append(was)
                return False
            def tipp(x):
                (x.tap if a.handy else x.click)()
            milz = pg.locator(z1 + " .wl-normal", has_text="Milz").first
            milz_t = milz.locator("span").inner_text()
            n_stt = len(stt_rufe)
            hoehe = min(x.bounding_box()[m] for x in [milz.locator(".wl-text")] + milz.locator(".wl-knopf").all() for m in ("height", "width"))
            if hoehe < 44:
                fehler.append(f"Touch-Ziel zu klein ({hoehe:.0f} px)")
            tipp(milz.locator(".wl-text"))
            warte(lambda: milz_t in ablage()["normal_weg"], "Umschalten nicht gespeichert")
            if milz.get_attribute("data-weg") != "1" or pg.get_attribute(z1, "data-art") != "neu" or pg.query_selector("[data-art=aufnahme], .wl-satz-an"):
                fehler.append("Umschalten: Anzeige/Aufnahme/Bestätigung falsch " + str(pg.get_attribute(z1, "data-art")))
            if ablage()["bestaetigt"] or milz_t in ablage()["text"]:
                fehler.append("Umschalten: bestätigt oder Satz noch im Text")
            # ── nur EINEN Satz neu diktieren ──
            antwort["stt"] = SATZ_NEU
            e_vor = ablage()
            satz = pg.locator(z1 + " .wl-satz[data-teil=B]").first
            alt_b = satz.locator("span").inner_text()
            tipp(satz.locator(".wl-sprechen"))
            pg.wait_for_selector(z1 + " .wl-satz-an", timeout=3000)
            if a.bilder:
                pg.screenshot(path=os.path.join(a.bilder, f"wortlaut_{'handy' if a.handy else 'pc'}_2b_satz.png"))
            warte(lambda: SATZ_NEU in ablage()["beschreibung"], "Satz neu diktiert: nicht gespeichert")
            e_neu = ablage()
            if alt_b in e_neu["text"] or e_neu["ergebnis"] != e_vor["ergebnis"] or e_neu["diktat"] != DIKTAT or e_neu["normal_weg"] != e_vor["normal_weg"] \
                    or e_neu["beschreibung"] != e_vor["beschreibung"].replace(alt_b, SATZ_NEU):
                fehler.append("Satz neu diktiert: mehr als dieser Satz geändert " + json.dumps(e_neu, ensure_ascii=False)[:400])
            if len(stt_rufe) != n_stt + 1:
                fehler.append(f"Umschalten darf keine Aufnahme starten (STT {len(stt_rufe) - n_stt})")
            # ── schreiben: Enter gilt genau so, Esc verwirft, + Satz, leer = weg, Zurück, trotzdem behalten, Normalsatz ersetzen ──
            def satz_mit(t, teil):
                return pg.locator(z1 + f" .wl-satz[data-teil={teil}]", has_text=t).first

            def tippe(knopf, text, taste="Enter"):
                tipp(knopf)
                f = pg.locator(z1 + " .wl-feld textarea")
                f.wait_for(timeout=3000)
                vor = f.input_value()
                f.fill(text)
                if a.bilder and text == EIGEN:
                    pg.screenshot(path=os.path.join(a.bilder, f"wortlaut_{'handy' if a.handy else 'pc'}_2d_schreiben.png"))
                if taste:
                    f.press(taste)
                else:
                    tipp(pg.locator(z1 + " .wl-fertig"))
                return vor
            n_stt = len(stt_rufe)
            vor = tippe(satz_mit(SATZ_NEU, "B").locator(".wl-schreiben"), "Verworfen.", "Escape")
            if vor != SATZ_NEU:
                fehler.append("Schreibfeld nicht mit dem Satz vorbelegt: " + vor)
            tippe(satz_mit(SATZ_NEU, "B").locator(".wl-schreiben"), EIGEN)
            warte(lambda: EIGEN + "." in ablage()["beschreibung"] and SATZ_NEU not in ablage()["text"], "Geschriebener Satz nicht gespeichert")
            if "Verworfen" in json.dumps(ablage(), ensure_ascii=False):
                fehler.append("Esc verwirft nicht")
            tippe(pg.locator(z1 + " [data-plus=E] .wl-schreiben"), "Zusatz im Ergebnis", None)
            warte(lambda: "Zusatz im Ergebnis." in ablage()["ergebnis"], "+ Satz (geschrieben) nicht gespeichert")
            tippe(satz_mit("Zusatz im Ergebnis.", "E").locator(".wl-schreiben"), "")
            warte(lambda: "Zusatz" not in ablage()["text"], "Leer speichern: Satz bleibt")
            pg.wait_for_timeout(300)
            tipp(pg.locator(z1 + " .wl-zurueck"))
            warte(lambda: "Zusatz im Ergebnis." in ablage()["ergebnis"], "Zurück stellt den Satz nicht her")
            weg = pg.locator(z1 + " .wl-normal[data-weg='1']", has_text="Leber").first
            weg_t = weg.locator("span").inner_text()
            tipp(weg.locator(".wl-text"))
            pg.wait_for_selector(z1 + " .wl-trotzdem", timeout=5000)
            if weg_t in ablage()["text"]:
                fehler.append("Vorschlag der Automatik fehlt: Satz ohne „trotzdem“ im Text")
            if a.bilder:
                pg.screenshot(path=os.path.join(a.bilder, f"wortlaut_{'handy' if a.handy else 'pc'}_2e_trotzdem.png"))
            tipp(pg.locator(z1 + " .wl-trotzdem"))
            warte(lambda: weg_t in ablage()["text"] and weg_t not in ablage()["normal_weg"], "trotzdem behalten nicht gespeichert")
            n3 = pg.locator(z1 + " .wl-normal[data-weg='0']").last
            n3_t = n3.locator("span").inner_text()
            tippe(n3.locator(".wl-schreiben"), "Mein eigener Normalsatz.")
            warte(lambda: "Mein eigener Normalsatz." in ablage()["text"] and n3_t not in ablage()["text"], "Normalsatz nicht ersetzt")
            if len(stt_rufe) != n_stt or ablage()["bestaetigt"]:
                fehler.append("Schreiben darf weder aufnehmen noch bestätigen")
            antwort["stt"] = "Gallenblase unauffällig."
            tipp(pg.locator(z1 + " [data-plus=B] .wl-sprechen"))
            pg.wait_for_selector(z1 + " .wl-satz-an", timeout=3000)
            warte(lambda: "Gallenblase unauffällig." in ablage()["beschreibung"], "+ Satz (gesprochen) nicht gespeichert")
            behalten = [EIGEN + ".", "Zusatz im Ergebnis.", weg_t, "Mein eigener Normalsatz.", "Gallenblase unauffällig."]
            antwort["stt"] = DIKTAT
            # neu laden → Stand bleibt
            pg.reload()
            pg.wait_for_selector(z1 + " .wl-normal", timeout=20000)
            if any(x not in pg.inner_text(z1) for x in behalten) or pg.locator(z1 + " .wl-normal", has_text=milz_t).first.get_attribute("data-weg") != "1":
                fehler.append("Nach dem Neuladen fehlt die Änderung")
            if a.bilder:
                pg.locator(z1).screenshot(path=os.path.join(a.bilder, f"wortlaut_{'handy' if a.handy else 'pc'}_2c_geaendert.png"))
            # nächste Zeile antippen → vorige bestätigt (grün)
            z2 = ".wl-z[data-key='abdomen|harnblase|füllungszustand']"
            pg.click(z2)
            pg.wait_for_selector(z1 + "[data-art=erledigt]", timeout=10000)
            pg.wait_for_selector(z2 + " .wl-diktat", timeout=25000)
            time.sleep(1.0)
            if a.bilder:
                pg.screenshot(path=os.path.join(a.bilder, f"wortlaut_{'handy' if a.handy else 'pc'}_3_gruen.png"))
            # grüne Zeile weiter änderbar, bleibt grün
            m2 = pg.locator(z1 + " .wl-normal", has_text=milz_t).first
            tipp(m2.locator(".wl-text"))
            warte(lambda: milz_t not in ablage()["normal_weg"] and ablage()["bestaetigt"], "Grüne Zeile: Änderung nicht gespeichert/nicht mehr bestätigt")
            sperre = pg.evaluate("() => (window.__uebungSperre || []).length")
            fp1 = pg.inner_text("[data-testid=fortschritt]")
            gesp = json.load(open(os.path.join(basis, "wortlaut", "kp.json"), encoding="utf-8"))["zeilen"]
            e1 = gesp.get("abdomen|leber|steatosis hepatis") or {}
            if not (e1.get("bestaetigt") and e1.get("diktat") == DIKTAT and e1.get("versuche")):
                fehler.append("Ablage/Bestätigung fehlt: " + json.dumps(e1, ensure_ascii=False)[:300])
            if sperre:
                fehler.append(f"Sperre hat {sperre} Versuche abgefangen")
            if not fp1.startswith(("1 von", "2 von")):       # die zweite Zeile gilt durch das Ändern der ersten als bestätigt
                fehler.append("Fortschritt nach Bestätigung: " + fp1)
            if t_auf > 1.5:
                fehler.append(f"Aufnahme startet nicht sofort ({t_auf:.1f} s)")
            if t_stopp_anzeige > 2.0:
                fehler.append(f"Stopp → Anzeige {t_stopp_anzeige:.1f} s > 2 s")
            if len(stt_rufe) < 2:
                fehler.append("Spracherkennung nicht aufgerufen")
            # ── Hörfehler: gehört HTB → verstanden H-TEP, ein Tipp nimmt es zurück ──
            blatt, zt = next((i, x["key"]) for i, bl in enumerate(WM.liste()["blaetter"]) for x in bl["zeilen"] if "hüft-tep" in x["key"].lower())
            z3 = f'.wl-z[data-key="{zt}"]'
            tipp(pg.locator(".wl-reiter button").nth(blatt))
            pg.wait_for_selector(z3)
            antwort["stt"] = "Status post HTB rechts."
            tipp(pg.locator(z3 + " .wl-was"))
            pg.wait_for_selector(z3 + " [data-testid=verstanden]", timeout=25000)
            t3 = pg.inner_text(z3)
            if "gehört: HTB → verstanden: H-TEP" not in t3 or "Status post H-TEP rechts" not in t3:
                fehler.append("Hörfehler nicht verstanden: " + t3[:300])
            hol = lambda: json.load(open(os.path.join(basis, "wortlaut", "kp.json"), encoding="utf-8"))["zeilen"].get(zt) or {}  # noqa: E731
            warte(lambda: "H-TEP" in hol().get("diktat", "") and hol().get("paare"), "Hörfehler-Paar nicht gespeichert")
            if a.bilder:
                pg.screenshot(path=os.path.join(a.bilder, f"wortlaut_{'handy' if a.handy else 'pc'}_4_gehoert.png"))
            pg.wait_for_selector(z3 + "[data-art=neu]", timeout=10000)
            tipp(pg.locator(z3 + " [data-testid=verstanden]").first)
            warte(lambda: "HTB" in hol().get("diktat", "") and not hol().get("paare"), "Verstandenes nicht zurückgenommen")
            sperre = pg.evaluate("() => (window.__uebungSperre || []).length")
            if sperre:
                fehler.append(f"Sperre hat {sperre} Versuche abgefangen (Hörfehler-Teil)")
            b.close()
        srv.shutdown()
        srv.server_close()
    print(f"E2E_WORTLAUT {'handy' if a.handy else 'pc'} aufnahme_start={t_auf:.2f}s stopp_bis_anzeige={t_stopp_anzeige:.2f}s "
          f"stt={len(stt_rufe)} ki={len(ki_rufe)} sperre={sperre} fortschritt='{fp1}' konsole_fehler={len(konsole)}")
    for x in fehler:
        print("E2E_WORTLAUT ROT", x)
    print("E2E_WORTLAUT", "GRUEN" if not fehler else "ROT")
    return 0 if not fehler else 1


if __name__ == "__main__":
    sys.exit(main())
