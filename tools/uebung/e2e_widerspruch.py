"""Browser-Probe Widerspruchssperre (PC + Handy, stumm, ein Browser nach dem anderen). Im Repo-Wurzelordner mit /usr/bin/python3."""
import sys, os, re, time, tempfile
sys.dont_write_bytecode = True
sys.path[:0] = ['tools/uebung', 'tools']
import e2e_uebung_web as E
import soll_faelle as S
from playwright.sync_api import sync_playwright
ZUSATZ = "Zusatz von Hand: Halsrippe nicht nachweisbar."
HAND = "Die kortikalen Randkonturen einschließlich der Grund- und Deckplatten glatt und scharf abgrenzbar."
FERTIG = "() => { const b = [...document.querySelectorAll('button')].find(x => x.textContent.includes('Abgeben'));  return b && !b.disabled; }"
fehler = []
def check(n, ok, d=""):
    print("OK " if ok else "ROT", n, "" if ok else str(d)[:900], flush=True)
    if not ok: fehler.append(n)
key = E.falscher_schluessel()
for handy in (False, True):
    g = "Handy" if handy else "PC"
    with tempfile.TemporaryDirectory() as td:     # je Gerät frisch: nach der PC-Abgabe stünde am Handy „Korrigieren“
        srv, url, ids = E.soll_aufbauen(td)
        rh = ids['FK-HWS-DIKTAT-MIT-FUNKTION']
        with sync_playwright() as p:
            b = p.chromium.launch(args=["--mute-audio", "--use-angle=metal", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
            ger = dict(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True) if handy else dict(viewport={"width": 1500, "height": 900})
            ctx = b.new_context(**ger)
            E.soll_abfangen(ctx)
            pg = ctx.new_page()
            pg.on("dialog", lambda d: d.dismiss())
            try:
                pg.goto(url + "&nurbefund=1")
                pg.locator(".uebung-balken").wait_for(timeout=20000)
                if handy:
                    kd = os.path.join(td, "k.json"); open(kd, "w").write(key); pg.set_input_files(".gate-card input[type=file]", kd)
                else:
                    pg.click("text=Schlüssel einfügen"); pg.fill(".paste-area", key); pg.click("text=Übernehmen")
                pg.wait_for_selector("#ue-titel", timeout=30000)
                pg.select_option("select[aria-label='Kürzel']", "rg")
                pg.fill("input[aria-label='Kennwort']", "probe-rg"); pg.click("button:has-text('Anmelden')")
                pg.wait_for_selector("#ue-titel", state="detached", timeout=20000)
                pg.select_option("select[aria-label='Übungstag']", S.SOLL_TAG)
                pg.wait_for_selector(".uebung-fall", state="attached", timeout=20000)
                if handy: pg.select_option("select[aria-label='Fall']", value=rh)   # am Handy Auswahl statt Liste
                else: pg.locator(".uebung-fall", has_text=re.compile(r"^\s*" + re.escape(rh) + r"\b")).first.click()
                pg.wait_for_selector(".nb-tippen", timeout=15000); E._nb_warten(pg)
                def tippen(t):
                    pg.fill(".nb-tippen", t); pg.press(".nb-tippen", "Enter"); E._nb_warten(pg); time.sleep(1.5)
                tippen("Geringe Osteochondrose C3 bis C5.")
                t1 = E.feld_lesen(pg)[0]
                check(f"{g} 1 Diktat: kein uneingeschränkter Randkonturen-/Bandscheibensatz, keine Prüfzeile im Text",
                      "Osteochondrose" in t1 and "Prüfen" not in t1 and not re.search(r"(?m)(^|\. )Die kortikalen Randkonturen einschließlich", t1), t1)
                def von_hand(satz):
                    pg.click(".seg button:text-is('Bearbeiten')")
                    ed = pg.locator(".editor-report")
                    alt = ed.input_value()
                    neu = alt.replace("\n\n## Ergebnis", " " + satz + "\n\n## Ergebnis", 1)
                    assert neu != alt, "Handsatz nicht eingefügt: " + repr(alt)
                    ed.fill(neu); time.sleep(1)
                    t = ed.input_value()
                    pg.click(".seg button:text-is('Formatiert')"); time.sleep(1)
                    return t
                von_hand(ZUSATZ)
                tippen("Geringe Spondylarthrose C5 C6.")
                pg.click(".seg button:text-is('Bearbeiten')")
                t2 = pg.locator(".editor-report").input_value()
                check(f"{g} 2 Nachdiktat: Handsatz bleibt unverändert", ZUSATZ in t2 and "Spondylarthrose" in t2 and "Prüfen" not in t2, t2)
                pg.click(".seg button:text-is('Formatiert')")
                # nach dem letzten Diktat: der Abgleich beim Nachdiktat (schon vor der Sperre) nähme diesen Satz sonst heraus
                t3 = von_hand(HAND)
                check(f"{g} 2b Handsatz neben dem Befund steht im Feld", ". " + HAND in t3 or " " + HAND in t3, t3)
                pg.wait_for_function(FERTIG, timeout=60000)
                if handy: pg.click(".uebung-handyleiste button:has-text('Abgabe')")
                else: pg.click("button:has-text('Abgeben')")
                pg.wait_for_selector("text=Abgelegt:", state="attached", timeout=30000)
                pg.wait_for_selector(".uebung-korr", timeout=15000)
                korr = "\n".join(x.input_value() for x in pg.locator(".cas-text").all())
                check(f"{g} 3 Abgegeben + Korrigieren: Handsatz unverändert, keine Prüfzeile im Text", HAND in korr and ZUSATZ in korr and "Prüfen" not in korr, korr)
                if pg.locator(".uebung-korr-gate .gate-close").count(): pg.click(".uebung-korr-gate .gate-close")
                pg.click("button[aria-label='Menü']"); pg.click("button.uebung-schreibraum")
                pg.wait_for_selector(".sp-overlay", timeout=10000)
                pg.locator(".sp-fall", has_text=re.compile(r"^\s*(?:⚠\s*)?" + re.escape(rh) + r"\b")).first.click(timeout=15000)
                pg.wait_for_selector(".sp-text", timeout=15000); time.sleep(1)
                rot = pg.locator(".sp-risiko", has_text="Normalsatz")
                farbe = rot.first.evaluate("e => getComputedStyle(e).color") if rot.count() else ""
                check(f"{g} 4 Schreibraum: rote Prüfzeile sichtbar", rot.count() > 0 and rot.first.is_visible() and farbe == "rgb(176, 0, 32)",
                      (farbe, pg.locator(".sp-haupt").inner_text()[:600]))
                stext = pg.locator(".sp-text").inner_text()
                check(f"{g} 5 Schreibraum-Text ohne Prüfzeile, Handsatz da", "Prüfen:" not in stext and HAND in stext and ZUSATZ in stext, stext[:600])
                pg.screenshot(path=f"/tmp/ws_probe_{g}.png", full_page=True)
            except Exception as e:
                check(f"{g} Ablauf", False, f"{type(e).__name__}: {e}")
                pg.screenshot(path=f"/tmp/ws_probe_{g}_fehler.png", full_page=True)
            b.close()
        srv.shutdown()
print("FEHLER:", len(fehler))
sys.exit(1 if fehler else 0)
