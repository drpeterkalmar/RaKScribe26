#!/usr/bin/env python3
"""Browser-Check „einarbeiten“-Knöpfe (lokale Testbasis, Soll-Attrappe): knoepfe.py [--handy]"""
import pathlib, re, sys, tempfile, time
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tools" / "uebung"))
import e2e_uebung_web as E  # noqa: E402
import soll_faelle as S  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

handy = "--handy" in sys.argv
F = {f["id"]: f for f in S.faelle_lesen()}
td = tempfile.mkdtemp(prefix="knopf_")
srv, url, ids = E.soll_aufbauen(td)
key = E.falscher_schluessel()
rot = []


def check(name, ok, info=""):
    print(("OK  " if ok else "ROT ") + name, "" if ok else str(info)[:600])
    if not ok:
        rot.append(name)


with sync_playwright() as p:
    b = p.chromium.launch(args=["--mute-audio", "--use-angle=metal", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    ctx = b.new_context(**(dict(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True) if handy
                           else dict(viewport={"width": 1500, "height": 900})))
    E.soll_abfangen(ctx)
    pg = ctx.new_page()

    def oeffnen(fid):
        pg.goto(url + "&nurbefund=1")
        pg.locator(".uebung-balken").wait_for(timeout=15000)
        time.sleep(1)
        if pg.locator("text=Schlüssel einfügen").count():
            pg.click("text=Schlüssel einfügen")
            pg.fill(".paste-area", key)
            pg.click("text=Übernehmen")
        try:
            pg.wait_for_selector("#ue-titel", timeout=6000)
            pg.select_option("select[aria-label='Kürzel']", "rg")
            pg.fill("input[aria-label='Kennwort']", "probe-rg")
            pg.click("button:has-text('Anmelden')")
            pg.wait_for_selector("#ue-titel", state="detached", timeout=20000)
        except Exception:  # noqa: BLE001 – Sitzung blieb
            pass
        pg.select_option("select[aria-label='Übungstag']", S.SOLL_TAG)
        pg.wait_for_selector(".uebung-fall, select[aria-label='Fall'] option", state="attached", timeout=20000)
        if handy:
            werte = pg.eval_on_selector("select[aria-label='Fall']", "s => [...s.options].map(o => [o.value, o.textContent])")
            pg.select_option("select[aria-label='Fall']", next(v for v, t in werte if re.match(r"\s*" + ids[fid] + r"\b", t)))
        else:
            pg.locator(".uebung-fall", has_text=re.compile(r"^\s*" + re.escape(ids[fid]) + r"\b")).first.click()
        pg.wait_for_selector(".nb-senf-punkt", timeout=20000)
        time.sleep(1.5)

    def feld():
        E._nb_warten(pg)
        time.sleep(2)
        return S.norm(E.feld_lesen(pg)[0])

    einzeln = "button.nb-senf-knopf:text-is('einarbeiten')"
    oeffnen("RH1-VORSCHLAG-EINARBEITEN-ALLE")
    vorher = feld()
    n = pg.locator(".nb-senf-punkt").count()
    check("Knopf je Punkt", pg.locator(einzeln).count() == n and n > 0, (pg.locator(einzeln).count(), n))
    pg.locator(einzeln).first.click()
    time.sleep(2)
    check("Punkt 1 einarbeiten → ✓ eingearbeitet", pg.locator("button.nb-senf-knopf:text-is('✓ eingearbeitet')").count() == 1)
    check("Punkt 1 ändert den Befund", feld() != vorher)
    pg.fill(".nb-tippen", "Rückgängig.")
    pg.press(".nb-tippen", "Enter")
    check("Rückgängig stellt den Befund wieder her", feld() == vorher)
    pg.click("button:has-text('alle einarbeiten')")
    try:
        ist = feld()
    except Exception as e:  # noqa: BLE001
        pg.screenshot(path=str(pathlib.Path(td) / "fehler.png"))
        print("BILD", pathlib.Path(td) / "fehler.png", pg.locator(".nb-zustand").all_inner_texts())
        raise
    soll = S.norm(F["RH1-VORSCHLAG-EINARBEITEN-ALLE"]["soll"])
    check("alle einarbeiten = Soll", ist == soll, ist)
    pg.screenshot(path=str(pathlib.Path(td) / "alle.png"), full_page=True)
    b.close()
srv.shutdown()
print("BILD", pathlib.Path(td) / "alle.png")
print("KNOEPFE", "handy" if handy else "pc", "ROT" if rot else "GRUEN")
sys.exit(1 if rot else 0)
