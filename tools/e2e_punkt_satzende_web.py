#!/usr/bin/env python3
"""tools/e2e_punkt_satzende_web.py — Browser-Probe kaiscribe-punkt-satzende-n1 (Peter 16.12.2026, RH 22 „… Trauma Punkt“).

Kompaktansicht (Chromium, stumm), ALLES Netz gespielt wie tools/e2e_kompakt_web.py (Google-Kosten 0 $). Ablauf wie kp:
Cursor ans Zeilenende vor einem Absatz → „DD älteres Trauma“ diktieren → Pause → nächster Abschnitt nur „Punkt“ ⇒
im Feld „… DD älteres Trauma.“ (kein Wort „Punkt“, kein „..“), dann „Punkt Kleines Os acetabuli rechts“ ⇒ „Trauma. Kleines …“.
  cd web_app && npm run build && cd .. && /usr/bin/python3 tools/e2e_punkt_satzende_web.py
Screenshots: ~/Documents/KaiScribe-Kompakt/Punkt/ (SHOTS=… überschreibt)
"""
import os, pathlib, subprocess, sys, time
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import e2e_kompakt_web as K  # noqa: E402

SHOTS = pathlib.Path(os.environ.get("SHOTS", pathlib.Path.home() / "Documents" / "KaiScribe-Kompakt" / "Punkt"))
SHOTS.mkdir(parents=True, exist_ok=True)


def sag(pg, text, cursor=None):
    K.DIKTAT = text
    pg.focus(".kp-text")
    if cursor is not None:
        pg.evaluate(f"() => document.querySelector('.kp-text').setSelectionRange({cursor}, {cursor})")
    K.diktieren(pg)
    return K.feld(pg)


def main():
    key = K.wegwerf_schluessel()
    srv = subprocess.Popen(["npx", "vite", "preview", "--port", str(K.PORT), "--strictPort"], cwd=K.ROOT / "web_app",
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(4)
        with sync_playwright() as p:
            b = p.chromium.launch(args=["--mute-audio", "--use-angle=metal", "--enable-unsafe-swiftshader",
                                        "--ignore-gpu-blocklist", "--autoplay-policy=no-user-gesture-required"])
            ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="de-AT")
            ctx.add_init_script(K.MIKRO)
            pg = ctx.new_page()
            pg.route("**/*", K.netz)
            pg.on("dialog", lambda d: d.dismiss())
            fehler = []
            pg.on("pageerror", lambda e: fehler.append(str(e)))
            pg.goto(K.URL)
            pg.wait_for_selector(".gate")
            pg.click(".kp-ohne-schluessel")
            pg.wait_for_selector(".kp-text")
            pg.click(".kp-aufnahme")
            pg.wait_for_selector(".gate")
            pg.click("text=Schlüssel einfügen")
            pg.fill(".paste-area", key)
            pg.locator(".gate-top").get_by_text("Übernehmen").click()
            pg.wait_for_selector(".gate", state="detached", timeout=20000)
            K.menue(pg, "Nach Diktat neu strukturieren")      # Umbau aus: Ergänzung wörtlich an der Stelle (wie kp)
            t0 = K.feld(pg)
            stelle = t0.index("Die Weichteile sind unauffällig.") + len("Die Weichteile sind unauffällig.")
            t1 = sag(pg, "DD älteres Trauma", stelle)
            t2 = sag(pg, "Punkt")
            K.check("A Abschnitt „DD älteres Trauma“, Pause, Abschnitt „Punkt“ → „… DD älteres Trauma.“ vor der nächsten Zeile",
                    "unauffällig. DD älteres Trauma.\n" in t2 and "Punkt" not in t2 and ".." not in t2,
                    repr(t2[stelle - 20:stelle + 60]) + " | vorher " + repr(t1[stelle - 20:stelle + 60]))
            pg.screenshot(path=str(SHOTS / "A_trauma_punkt.png"))
            t3 = sag(pg, "Punkt Kleines Os acetabuli rechts.")
            K.check("B weiter „Punkt Kleines Os acetabuli rechts.“ hinter „Trauma.“ → kein „..“, kein „Punkt“",
                    "DD älteres Trauma. Kleines Os acetabuli rechts.\n" in t3 and "Punkt" not in t3 and ".." not in t3,
                    repr(t3[stelle - 20:stelle + 80]))
            pg.screenshot(path=str(SHOTS / "B_weiter.png"))
            K.check("C keine Seitenfehler, kein echter Netzaufruf", not fehler and not K.echt, (fehler, K.echt))
            b.close()
    finally:
        srv.terminate()
        srv.wait(10)
    print("FAILS:", K.fails)
    return 1 if K.fails else 0


if __name__ == "__main__":
    sys.exit(main())
