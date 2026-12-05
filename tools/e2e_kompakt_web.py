#!/usr/bin/env python3
"""tools/e2e_kompakt_web.py — Playwright-E2E kaiscribe-kompakt-handy-n1 (Peter 05.12.2026): Kompaktansicht am iPhone.

iPhone-Viewport 390×844 (WebKit, sonst Chromium), lokaler vite preview, ALLES Netz gespielt (Google-Kosten hart 0 $):
Schlüssel = Wegwerf-RSA-Schlüssel, OAuth/chirp_3/Gemini/Drive/Anthropic per page.route, Mikrofon = Ton-Generator.
Jeder nicht gespielte Aufruf nach außen wird abgebrochen und gezählt (muss 0 sein).
  /usr/bin/python3 tools/e2e_kompakt_web.py [--chromium]   (vorher: cd web_app && npm run build)
Screenshots: ~/Documents/KaiScribe-Kompakt/Handy/ (SHOTS=… überschreibt)
"""
import json, os, pathlib, subprocess, sys, tempfile, time
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[1]
SHOTS = pathlib.Path(os.environ.get("SHOTS", pathlib.Path.home() / "Documents" / "KaiScribe-Kompakt" / "Handy"))
SHOTS.mkdir(parents=True, exist_ok=True)
FAELLE = {f["id"]: f for f in json.loads((ROOT / "web_app" / "src" / "kompakt_faelle.json").read_text())["faelle"]}
PORT = 4183
URL = f"http://localhost:{PORT}/RaKScribe26/?ansicht=kompakt"
DIKTAT = "Zusätzlich Weichteilschwellung am Vorfuß."
UMBAU_MARKE = "Weichteile im Umbau geprüft."
fails = 0
echt = []          # nicht gespielte Aufrufe nach außen
ki = {"stt": 0, "gemini": 0}


def check(name, ok, detail=""):
    global fails
    print(("✅ " if ok else "❌ ") + name + ("" if ok else f"  {str(detail)[:500]}"))
    fails += (not ok)


def wegwerf_schluessel():
    d = tempfile.mkdtemp(prefix="kp_e2e_")
    pem = pathlib.Path(d) / "k.pem"
    subprocess.run(["openssl", "genpkey", "-algorithm", "RSA", "-pkeyopt", "rsa_keygen_bits:2048", "-out", str(pem)],
                   check=True, capture_output=True, timeout=60)
    return json.dumps({"vertex_api_key": "AIzaTEST-nur-attrappe", "stt": {
        "type": "service_account", "client_email": "test@attrappe.invalid", "private_key": pem.read_text(),
        "token_uri": "https://oauth2.googleapis.com/token"}})


def gemini_antwort(body):
    """Call 0 (Korrektur) → Diktat unverändert; Befund-/Umbau-Aufruf → Befund mit Umbau-Marke; Schlüsselprüfung → OK."""
    t = body or ""
    if DIKTAT in t and "## Befund" not in t:
        txt = DIKTAT
    elif "## Befund" in t or "Befund" in t and "Ergebnis" in t:
        txt = ("## Röntgen des linken Fußes in 2 Ebenen\n\n## Befund\nLängsgewölbe abgeflacht. " + DIKTAT + " "
               + UMBAU_MARKE + "\n\n## Ergebnis\n1. Pes planus links.")
    else:
        txt = "OK"
    return {"candidates": [{"content": {"parts": [{"text": txt}]}, "finishReason": "STOP"}],
            "usageMetadata": {"promptTokenCount": 1, "candidatesTokenCount": 1}}


def netz(route):
    u = route.request.url
    if u.startswith(f"http://localhost:{PORT}"):
        return route.continue_()
    if "oauth2.googleapis.com/token" in u:
        return route.fulfill(json={"access_token": "tok-attrappe", "expires_in": 3600})
    if "speech.googleapis.com" in u:
        ki["stt"] += 1
        return route.fulfill(json={"results": [{"alternatives": [{"transcript": DIKTAT, "confidence": 0.98}]}]})
    if "aiplatform" in u or "generativelanguage" in u:
        ki["gemini"] += 1
        return route.fulfill(json=gemini_antwort(route.request.post_data))
    if "googleapis.com/drive" in u:
        return route.fulfill(status=404, json={"error": {"code": 404, "message": "nicht da (Attrappe)"}})
    echt.append(u)
    return route.abort()


MIKRO = """
(() => {
  // WebKit headless: AudioContext startet sonst evtl. angehalten → keine Samples (sofort fortsetzen)
  const C0 = window.AudioContext || window.webkitAudioContext;
  if (C0) { const C1 = class extends C0 { constructor(...a) { super(...a); this.resume().catch(() => {}); } };
    window.AudioContext = C1; window.webkitAudioContext = C1; }
  // WebKit: navigator.mediaDevices ist ein Getter (Zuweisung wirkt nicht) → Prototyp bzw. eigener Getter
  const md = navigator.mediaDevices || {};
  if (!navigator.mediaDevices) Object.defineProperty(navigator, 'mediaDevices', { get: () => md, configurable: true });
  const ziel = window.MediaDevices ? window.MediaDevices.prototype : md;
  ziel.enumerateDevices = md.enumerateDevices = async () => [{ deviceId: 'ton', kind: 'audioinput', label: 'Ton-Generator', groupId: 'g' }];
  ziel.getUserMedia = md.getUserMedia = async () => {
    const C = window.AudioContext || window.webkitAudioContext;
    const ctx = new C();
    const osc = ctx.createOscillator(); osc.frequency.value = 220;
    const g = ctx.createGain(); g.gain.value = 0.3;
    const dest = ctx.createMediaStreamDestination();
    osc.connect(g); g.connect(dest); osc.start();
    window.__tonCtx = ctx; ctx.resume().catch(() => {});
    return dest.stream;
  };
  localStorage.setItem('llm_anbieter', 'gemini');
})();
"""


def feld(pg):
    return pg.input_value(".kp-text")


def warte_bereit(pg, timeout=60000):
    pg.wait_for_function("() => !document.querySelector('.kp-aufnahme.laeuft') && !document.querySelector('.kp-aufnahme:disabled')",
                         timeout=timeout)
    time.sleep(0.4)


def diktieren(pg, sek=2.5):
    pg.click(".kp-aufnahme")
    pg.wait_for_selector(".kp-aufnahme.laeuft", timeout=10000)
    time.sleep(sek)
    pg.click(".kp-aufnahme")
    warte_bereit(pg)


def menue(pg, eintrag):
    pg.click(".kp-mehr")
    pg.wait_for_selector(".kp-menue")
    pg.locator(".kp-menue").get_by_text(eintrag, exact=False).first.click()
    time.sleep(0.3)
    if pg.locator(".kp-menue[role=menu]").count():          # Schalter (Häkchen) lassen das Menü offen → oben antippen schließt
        pg.mouse.click(195, 12)
        time.sleep(0.3)


def fall_waehlen(pg, nr):
    pg.click(".kp-mehr")
    pg.locator(".kp-faelle button").nth(nr - 1).click()
    time.sleep(0.5)


def lampe(pg):
    return pg.get_attribute(".kp-lampe", "class").split("kp-lampe-")[-1].split()[0]


def main():
    webkit = "--chromium" not in sys.argv
    key = wegwerf_schluessel()
    srv = subprocess.Popen(["npx", "vite", "preview", "--port", str(PORT), "--strictPort"], cwd=ROOT / "web_app",
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    dialoge = []
    try:
        time.sleep(4)
        with sync_playwright() as p:
            if webkit:
                b = p.webkit.launch()
                dev = dict(p.devices["iPhone 13"])
                dev.update(viewport={"width": 390, "height": 844})
            else:
                b = p.chromium.launch(args=["--mute-audio", "--use-angle=metal", "--enable-unsafe-swiftshader",
                                            "--ignore-gpu-blocklist", "--autoplay-policy=no-user-gesture-required"])
                dev = {"viewport": {"width": 390, "height": 844}, "device_scale_factor": 3, "is_mobile": True, "has_touch": True}
            print("Browser:", "WebKit (iPhone 13, 390×844)" if webkit else "Chromium 390×844")
            ctx = b.new_context(**dev, locale="de-AT")
            ctx.add_init_script(MIKRO)
            pg = ctx.new_page()
            pg.route("**/*", netz)
            pg.on("dialog", lambda d: (dialoge.append(d.message), d.dismiss()))
            fehler = []
            pg.on("pageerror", lambda e: fehler.append(str(e)))

            # 1 Link ohne Schlüssel → Gate mit „ohne Schlüssel ansehen“ → Fall 1 vorbefüllt
            pg.goto(URL)
            pg.wait_for_selector(".gate")
            check("1 ?ansicht=kompakt ohne Schlüssel: bestehendes Gate (Schlüssel einfügen) erscheint",
                  pg.locator("text=Schlüssel einfügen").count() > 0)
            pg.click(".kp-ohne-schluessel")
            pg.wait_for_selector(".kp-text")
            fu = FAELLE["fuss-frog"]
            check("1 Kompaktansicht: Fall 1 (Fuß li.) vorbefüllt = EXE-Vorschlag, ohne Modellaufruf",
                  feld(pg) == fu["vorschlag"] and ki["gemini"] == 0, feld(pg)[:200])
            check("1 Kopfzeile „Test 1 · Fuß li.“", pg.inner_text(".kp-titel") == fu["kopf"], pg.inner_text(".kp-titel"))
            check("1 rote ⚠-Zeile(n) markiert", pg.locator(".kp-hinter .kp-pz").count() >= 1)
            check("1 Lämpchen grün (Senf + IB Lab eingebaut)", lampe(pg) == "gruen", lampe(pg))
            check("1 keine Mammo-Leiste beim Fuß", pg.locator(".kp-leiste").count() == 0)
            pg.screenshot(path=str(SHOTS / "1_fuss_vorbefuellt.png"))

            # 2 Lämpchen antippen → Detail unter dem Kopf, verdeckt den Titel nicht
            pg.click(".kp-lampe")
            pg.wait_for_selector(".kp-lampe-detail")
            kb, db = pg.locator(".kp-kopf").bounding_box(), pg.locator(".kp-lampe-detail").bounding_box()
            check("2 Lämpchen-Detail beim Antippen, unterhalb des Kopfs (Titel frei)", db["y"] >= kb["y"] + kb["height"] - 1,
                  (kb, db))
            check("2 Detailtext „Senf ✓ eingebaut … · IB Lab ✓ eingebaut … · Vara – nicht zuständig“",
                  "Senf ✓ eingebaut" in pg.inner_text(".kp-lampe-detail") and "Vara – nicht zuständig" in pg.inner_text(".kp-lampe-detail"),
                  pg.inner_text(".kp-lampe-detail"))
            pg.screenshot(path=str(SHOTS / "2_lampe_detail.png"))
            pg.click(".kp-lampe-detail")

            # 3 Diktat ohne Schlüssel → Gate; Schlüssel einfügen
            pg.click(".kp-aufnahme")
            pg.wait_for_selector(".gate")
            pg.click("text=Schlüssel einfügen")
            pg.fill(".paste-area", key)
            pg.locator(".gate-top").get_by_text("Übernehmen").click()
            pg.wait_for_selector(".gate", state="detached", timeout=20000)
            check("3 Schlüssel eingefügt → Gate weg, Kompaktansicht bleibt mit Fall 1", feld(pg) == fu["vorschlag"])

            # 4a Cursor gesetzt → Diktat genau dort
            menue(pg, "Nach Diktat neu strukturieren")         # erst ohne Umbau prüfen
            t0 = feld(pg)
            pos = t0.index("Nebenbefund:")
            pg.focus(".kp-text")
            pg.evaluate(f"() => document.querySelector('.kp-text').setSelectionRange({pos}, {pos})")
            diktieren(pg)
            t1 = feld(pg)
            check("4a Cursor im Feld → Diktat an der Cursor-Stelle, Rest unverändert",
                  DIKTAT[:-1] in t1 and t1.index(DIKTAT[:-1]) < t1.index("Nebenbefund:") and t1.replace(DIKTAT, "").replace(" \n", "\n").count("⚠") == t0.count("⚠")
                  and t1.endswith(t0.split("## Ergebnis")[1]), t1)
            check("4a echte Kette lief (chirp_3 + Korrektur gespielt)", ki["stt"] >= 1 and ki["gemini"] >= 1, ki)

            # 4b Markierung → wird ersetzt
            pg.click(".kp-mehr"); pg.locator(".kp-menue button", has_text="Rückgängig").click(); time.sleep(0.3)
            t0 = feld(pg)
            a = t0.index("Kleiner dorsaler Fersensporn.")
            pg.focus(".kp-text")
            pg.evaluate(f"() => document.querySelector('.kp-text').setSelectionRange({a}, {a + len('Kleiner dorsaler Fersensporn.')})")
            diktieren(pg)
            t2 = feld(pg)
            check("4b Markierung → durch das Diktat ersetzt (nie still woanders)", "Kleiner dorsaler Fersensporn." not in t2
                  and "Nebenbefund: " + DIKTAT[:10] in t2, t2)

            # 4c ohne Cursor → Ergänzung im Befundteil, dann (Schalter an) Neu strukturieren
            pg.locator(".kp-knoepfe button", has_text="Zurück").click()
            time.sleep(0.3)
            check("5 „Zurück“ → wieder der Vorschlag des Falls", feld(pg) == fu["vorschlag"], feld(pg)[:120])
            menue(pg, "Nach Diktat neu strukturieren")         # wieder an
            pg.evaluate("() => document.activeElement && document.activeElement.blur()")
            time.sleep(2.8)
            g0 = ki["gemini"]
            diktieren(pg)
            try:
                pg.wait_for_function(f"() => document.querySelector('.kp-text').value.includes({json.dumps(UMBAU_MARKE)})", timeout=30000)
            except Exception:
                print("   DIAG Meldung:", pg.inner_text(".kp-meldung"), "| KI:", ki, "| Feld:", repr(feld(pg)[:300]))
            warte_bereit(pg)
            t3 = feld(pg)
            check("4c ohne Cursor: Ergänzung + automatisch „Neu strukturieren“ (Befund-KI gespielt)",
                  UMBAU_MARKE in t3 and DIKTAT in t3 and ki["gemini"] >= g0 + 2, t3)
            pg.click(".kp-mehr"); pg.locator(".kp-menue button", has_text="Rückgängig").click(); time.sleep(0.3)
            t4 = feld(pg)
            check("4c Rückgängig → Stand mit Ergänzung im Befundteil (vor „Ergebnis“), Titel bleibt",
                  DIKTAT in t4.split("## Ergebnis")[0] and t4.startswith("## Röntgen des linken Fußes"), t4)

            # 6 Übernehmen mit ⚠ → erst Warnung, dann Testmodus
            pg.locator(".kp-knoepfe button", has_text="Zurück").click(); time.sleep(0.3)
            pg.locator(".kp-knoepfe button", has_text="Übernehmen").click(); time.sleep(0.3)
            m1 = pg.inner_text(".kp-meldung")
            pg.locator(".kp-knoepfe button", has_text="Übernehmen").click(); time.sleep(0.5)
            m2 = pg.inner_text(".kp-meldung")
            check("6 Übernehmen mit ⚠-Zeile: erst Warnung in der Fußleiste", "Prüfzeile" in m1, m1)
            check("6 zweites Übernehmen: „Testmodus – würde jetzt ins CAS übernommen“", "Testmodus – würde jetzt ins CAS übernommen" in m2, m2)
            check("6 Feld bleibt stehen (nichts gesendet)", feld(pg) == fu["vorschlag"], "\n".join(__import__("difflib").unified_diff(fu["vorschlag"].split("\n"), feld(pg).split("\n"), lineterm="")))

            # 7 Mammo: Leiste, markierte Taste, Menü überdeckt die Leiste nicht
            fall_waehlen(pg, 7)
            ma = FAELLE["mammo-unauffaellig"]
            check("7 Mammo unauffällig: Vorbefund + ⚠ + Vara vorbefüllt", feld(pg) == ma["vorschlag"], feld(pg)[:200])
            an = pg.locator(".kp-leiste button.an").all_inner_texts()
            check("7 ACR B und BI-RADS 2 als gewählt markiert", an == ["B", "2"], an)
            pg.locator(".kp-leiste button", has_text="1").last.click(); time.sleep(0.3)
            check("7 BI-RADS 1 antippen → im Ergebnis gesetzt, Taste 1 markiert", "BI-RADS 1." in feld(pg)
                  and pg.locator(".kp-leiste button.an").all_inner_texts() == ["B", "1"], feld(pg)[-80:])
            pg.locator(".kp-knoepfe button", has_text="Zurück").click(); time.sleep(0.3)
            pg.screenshot(path=str(SHOTS / "4_mammo_vorbefuellt.png"))
            pg.click(".kp-mehr"); pg.wait_for_selector(".kp-menue")
            lb, mb = pg.locator(".kp-leiste").bounding_box(), pg.locator(".kp-menue").bounding_box()
            check("7 ⋯-Menü überdeckt die BI-RADS-Leiste nicht", mb["y"] >= lb["y"] + lb["height"], (lb, mb))
            pg.screenshot(path=str(SHOTS / "5_menue.png"))
            pg.mouse.click(195, 20); time.sleep(0.3)

            # 8 Senf kommt später: gelb → nach ~20 s grün, Feld unberührt → neu aufgebaut
            menue(pg, "Senf kommt später")
            fall_waehlen(pg, 1)
            check("8 Senf später: Lämpchen gelb, Vorschlag ohne Senf (Gerüst + IB Lab)", lampe(pg) == "gelb"
                  and feld(pg) == fu["ohne_senf"], (lampe(pg), feld(pg)[:150]))
            pg.screenshot(path=str(SHOTS / "3_lampe_gelb_senf_spaeter.png"))
            pg.wait_for_function("() => document.querySelector('.kp-lampe').className.includes('gruen')", timeout=30000)
            time.sleep(0.3)
            check("8 nach ~20 s grün, Feld unberührt → still neu aufgebaut (mit Senf)", feld(pg) == fu["vorschlag"], feld(pg)[:150])

            # 9 Senf später + Peter ändert vorher → sein Text bleibt, nur ⚠-Zeilen
            fall_waehlen(pg, 1)
            pg.click(".kp-text")
            pg.evaluate("() => { const e = document.querySelector('.kp-text'); e.focus(); e.setSelectionRange(e.value.indexOf('## Ergebnis'), e.value.indexOf('## Ergebnis')); }")
            pg.keyboard.type("Eigene Zeile.\n")
            eigen = feld(pg)
            pg.evaluate("() => document.activeElement && document.activeElement.blur()")
            pg.wait_for_function("() => document.querySelector('.kp-lampe').className.includes('gruen')", timeout=30000)
            time.sleep(0.4)
            t9 = feld(pg)
            neu = [z for z in t9.split("\n") if z not in eigen.split("\n")]
            check("9 Feld geändert, dann Senf: eigener Text bleibt, nur „⚠ Prüfen: Senf …“-Zeilen dazu",
                  all(z in t9.split("\n") for z in eigen.split("\n")) and neu and all(z.startswith("⚠") for z in neu), neu)
            menue(pg, "Senf kommt später")      # aus

            # 10 Vara fällt aus → rot, keine Vara-Zeile
            menue(pg, "Vara fällt aus")
            fall_waehlen(pg, 7)
            check("10 Vara fällt aus: Lämpchen rot, keine Vara-Zeile", lampe(pg) == "rot" and "Vara:" not in feld(pg), lampe(pg))
            pg.screenshot(path=str(SHOTS / "6_mammo_vara_rot.png"))
            menue(pg, "Vara fällt aus")
            fall_waehlen(pg, 8)
            check("10 Mammo auffällig: BI-RADS 4 markiert, Vara 81, keine Vorbefund-Übernahme",
                  pg.locator(".kp-leiste button.an").all_inner_texts() == ["C", "4"] and "Vara: 81" in feld(pg)
                  and "Vorbefund" not in feld(pg))

            # 11 alle Fälle laden ohne Fehler, Mehrfach mit zwei Titeln
            for i, f in enumerate(FAELLE.values(), 1):
                fall_waehlen(pg, i)
                if feld(pg) != f["vorschlag"]:
                    check(f"11 Fall {i} {f['id']} lädt den EXE-Vorschlag", False, feld(pg)[:120])
            check("11 alle 9 Testfälle laden ihren Vorschlag", True)
            pg.screenshot(path=str(SHOTS / "7_mehrfach.png"))

            # 12 Rückmeldung per mailto
            menue(pg, "Rückmeldung")
            href = pg.get_attribute(".kp-rueck a", "href")
            check("12 Rückmeldung: mailto an hermes@roentgen-am-kai.at, Betreff „KaiScribe Kompakt Handy-Test“, Fall-ID im Text",
                  href.startswith("mailto:hermes@roentgen-am-kai.at?subject=KaiScribe%20Kompakt%20Handy-Test") and "mehrfach" in href, href[:160])
            pg.locator(".kp-rueck button", has_text="Schließen").click()

            # 13 Vollansicht ↔ Kompakt, gemerkt
            menue(pg, "Vollansicht")
            pg.wait_for_selector(".topbar")
            check("13 ⋯ → Vollansicht: Standard-Oberfläche", pg.locator(".kp-app").count() == 0)
            pg.goto(URL.replace("?ansicht=kompakt", ""))
            pg.wait_for_selector(".topbar")
            check("13 ohne Link: Standard-Ansicht (Wahl „voll“ gemerkt)", pg.locator(".kp-app").count() == 0)
            pg.click(".menu .icon-button")
            pg.click("text=Kompaktansicht (Handy-Test)")
            pg.wait_for_selector(".kp-app")
            pg.goto(URL.replace("?ansicht=kompakt", ""))
            pg.wait_for_selector(".kp-app")
            check("13 Menü → Kompaktansicht, nach Neuladen gemerkt", True)

            check("14 keine Popups (alert/confirm) in der Kompaktansicht", not dialoge, dialoge)
            check("14 kein ungespielter Aufruf nach außen (Google-Kosten 0 $)", not echt, echt[:5])
            check("14 keine Skriptfehler", not fehler, fehler[:3])
            b.close()
    finally:
        srv.terminate()
        try:
            srv.wait(timeout=10)
        except Exception:
            srv.kill()
    print(f"STT gespielt: {ki['stt']} · Befund-KI gespielt: {ki['gemini']} · Screenshots: {SHOTS}")
    print("FAILS:", fails)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
