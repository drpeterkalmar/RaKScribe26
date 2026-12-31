#!/usr/bin/env python3
"""Browser-Probe BI-RADS-Auswahl (kaiscribe-birads-auswahl-n1): PC + Handy, stumm, ein Browser nach dem anderen, ohne Geld.

Merkmale ERFUNDEN (tests/offline/test_birads_auswahl.py KAT) – die echten Listen sind geschützt und liegen nur am Übungsserver.
Im Repo-Wurzelordner: /usr/bin/python3 tools/uebung/e2e_birads.py [--bilder DIR]"""
import argparse
import json
import os
import pathlib
import re
import sys
import tempfile
import time

sys.dont_write_bytecode = True
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HIER, os.path.dirname(HIER)]
import e2e_uebung_web as E  # noqa: E402
import soll_faelle as S  # noqa: E402
from e2e_wortlaut_web import MIKRO  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

FALL = "MO-FREMDER-FALL-SONO"          # Fall eines anderen Arztes: vor 3.35.120 „kein Gerüst“, Knopf erst nach dem ersten Satz
OEFFNEN = "MO-FREMDER-FALL-OEFFNEN"   # Mammographie + Sono mit Vorbefund BI-RADS 2 (erfunden)
KAT = {"version": 1, "sono": {"herd": {"name": "Herd", "merkmale": [
    {"id": "verlauf", "name": "Verlauf", "haupt": True, "vorn": True, "werte": [      # birads-auswahl-n2: kein Katalog-Merkmal
        {"id": "neu", "text": "neu aufgetreten", "adj": "neu aufgetreten"}, {"id": "progredient", "text": "größenprogredient", "adj": "größenprogredient"}]},
    {"id": "form", "name": "Form", "haupt": True, "werte": [{"id": "wolkig", "text": "wolkig", "adj": "wolkig"}, {"id": "kantig", "text": "kantig", "adj": "kantig"}]},
    {"id": "farbe", "name": "Farbe", "haupt": True, "werte": [{"id": "blau", "text": "blau", "adj": "blau"}, {"id": "gruen", "text": "grün", "adj": "grün"}]},
    {"id": "dazu", "name": "Dazu", "mehrfach": True, "werte": [{"id": "punkte", "text": "Pünktchen", "mit": "Pünktchen"}]}]}}}
D1, D2 = "Herd links, 2 Uhr, 8 mm, blau.", "Herd rechts, 5 Uhr, 6 mm."
RH19 = "Sonographie Doppelpunkt neu aufgetretene Herdlesion mit 12 mm x 5 mm im oberen äußeren Quadranten rechts"
SOLL = "Links auf 2 Uhr wolkiger, blauer Herd, 8 mm."
fehler = []


def check(n, ok, d=""):
    print("OK " if ok else "ROT", n, "" if ok else str(d)[:900], flush=True)
    if not ok:
        fehler.append(n)


def lauf(handy, bilder):
    g = "Handy" if handy else "PC"
    with tempfile.TemporaryDirectory() as td:
        srv, url, ids = E.soll_aufbauen(td)
        basis = pathlib.Path(td) / "basis"
        (basis / "daten" / "birads_auswahl.json").write_text(json.dumps(KAT, ensure_ascii=False), encoding="utf-8")
        rh, gehoert = ids[FALL], {"t": D2}
        with sync_playwright() as p:
            b = p.chromium.launch(args=["--mute-audio", "--autoplay-policy=no-user-gesture-required", "--use-angle=metal",
                                        "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
            ger = dict(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True) if handy else dict(viewport={"width": 1500, "height": 900})
            ctx = b.new_context(**ger, permissions=["microphone"])
            ctx.add_init_script(MIKRO)
            E.soll_abfangen(ctx)
            ctx.route("https://oauth2.googleapis.com/**", lambda r: r.fulfill(status=200, content_type="application/json", body='{"access_token":"t","expires_in":3600}'))
            ctx.route(re.compile(r"https://[\w-]*speech\.googleapis\.com/.*"), lambda r: r.fulfill(
                status=200, content_type="application/json", body=json.dumps({"results": [{"alternatives": [{"transcript": gehoert["t"]}]}]})))
            pg = ctx.new_page()
            pg.on("dialog", lambda d: d.dismiss())
            try:
                pg.goto(url + "&nurbefund=1")
                pg.locator(".uebung-balken").wait_for(timeout=20000)
                key = E.falscher_schluessel()
                if handy:
                    kd = os.path.join(td, "k.json")
                    pathlib.Path(kd).write_text(key)
                    pg.set_input_files(".gate-card input[type=file]", kd)
                else:
                    pg.click("text=Schlüssel einfügen")
                    pg.fill(".paste-area", key)
                    pg.click("text=Übernehmen")
                pg.wait_for_selector("#ue-titel", timeout=30000)

                def anmelden():
                    pg.select_option("select[aria-label='Kürzel']", "rg")
                    pg.fill("input[aria-label='Kennwort']", "probe-rg")
                    pg.click("button:has-text('Anmelden')")
                    pg.wait_for_selector("#ue-titel", state="detached", timeout=20000)

                def oeffnen(rh=rh):
                    pg.select_option("select[aria-label='Übungstag']", S.SOLL_TAG)
                    pg.wait_for_selector(".uebung-fall", state="attached", timeout=20000)
                    if handy:
                        pg.select_option("select[aria-label='Fall']", value=rh)
                    else:
                        pg.locator(".uebung-fall", has_text=re.compile(r"^\s*" + re.escape(rh) + r"\b")).first.click()
                    pg.wait_for_selector(".nb-tippen", timeout=15000)
                    E._nb_warten(pg)

                def tippen(t):
                    pg.fill(".nb-tippen", t)
                    pg.press(".nb-tippen", "Enter")
                    E._nb_warten(pg)
                    time.sleep(1)

                def klick(wert, nr=0):
                    pg.locator(f".br-w[data-w='{wert}']").nth(nr).click()
                    E._nb_warten(pg)
                    time.sleep(0.5)
                anmelden()
                # kaiscribe-uebung-mamma-geruest-oeffnen-n1: Gerüst, Vorbefund und Knopf sofort, vor jedem Diktat
                oeffnen(ids[OEFFNEN])
                sch = pg.locator(".br-schalter")
                try:
                    sch.wait_for(timeout=8000)
                except Exception:   # noqa: BLE001 – Prüfung O1 meldet es
                    pass
                t0 = E.feld_lesen(pg)[0]
                soll = next(S.soll_uebung(f) for f in S.faelle_lesen() if f["id"] == OEFFNEN)
                check(f"{g} O1 Öffnen: Text = Soll (Vorbefund ohne Prüfzeile), Knopf ein, keine Auswahlzeile", S.norm(t0) == S.norm(soll)
                      and sch.count() == 1 and "ein" in sch.inner_text() and not pg.locator(".br-zeile").count(), (t0, sch.count()))
                if bilder:
                    pg.screenshot(path=os.path.join(bilder, f"birads_{g}_oeffnen.png"), full_page=True)
                sch.click()
                aus = "aus" in sch.inner_text()
                sch.click()
                check(f"{g} O2 Knopf vor dem ersten Satz bedienbar, Text unverändert", aus and "ein" in sch.inner_text() and E.feld_lesen(pg)[0] == t0)
                tippen("Unauffällige Axillen beidseits.")
                check(f"{g} O3 erster Satz: Titel und Vorbefund bleiben, keine Auswahlzeile", "Involutiver Drüsenkörper." in E.feld_lesen(pg)[0]
                      and t0.split("\n")[0] in E.feld_lesen(pg)[0] and not pg.locator(".br-zeile").count(), E.feld_lesen(pg)[0])
                tippen("Sonographie: Herd rechts, 5 Uhr, 6 mm.")
                t1 = E.feld_lesen(pg)[0]
                check(f"{g} O4 Herd: Auswahlzeile da", "5 Uhr" in t1 and pg.locator(".br-zeile").count() == 1, t1)
                klick("wolkig")
                t2 = E.feld_lesen(pg)[0]
                klick("wolkig")
                check(f"{g} O5 Klick ergänzt, zweiter Klick nimmt wörtlich zurück", "wolkiger Herd" in t2 and E.feld_lesen(pg)[0] == t1, (t2, E.feld_lesen(pg)[0]))
                tippen("Im Vergleich zur Voruntersuchung Befundkonstanz.")      # kaiscribe-mammo-befundkonstanz-n1
                t3, unten = E.feld_lesen(pg)[0], pg.locator(".nb-unten").inner_text()
                check(f"{g} O6 Befundkonstanz: Vergleich mit Datum vorn, Herkunft nur unter dem Befund, keine Prüfzeile", "Mammographie: Im Vergleich zum 05.12.2024 Befundkonstanz. Beidseits" in t3
                      and "5 Uhr" in t3 and "Text stammt vom Vorbefund vom 05.12.2024" in unten and "Text stammt" not in t3 and not re.search(r"Vorbefund vom \S+ übernommen", t3 + unten), (t3, unten))
                if bilder:
                    pg.screenshot(path=os.path.join(bilder, f"birads_{g}_konstanz.png"), full_page=True)
                # kaiscribe-birads-auswahl-n2 (Georg 31.12.2026, RH19): Menü bei „Herdläsion“ samt Hörfehler und Verlauf
                oeffnen()
                tippen(RH19)
                t4 = E.feld_lesen(pg)[0]
                check(f"{g} H1 RH19: „Herdläsion“ geschrieben, Menü da, „neu aufgetreten“ markiert", "eu aufgetretene Herdläsion mit 12 mm x 5 mm" in t4 and "Herdlesion" not in t4
                      and pg.locator(".br-zeile").count() == 1 and pg.locator(".br-w.on").all_inner_texts() == ["neu aufgetreten"], (t4, pg.locator(".br-w.on").all_inner_texts()))
                klick("progredient")
                t5 = E.feld_lesen(pg)[0]
                if bilder:
                    pg.screenshot(path=os.path.join(bilder, f"birads_{g}_rh19.png"), full_page=True)
                klick("progredient")
                check(f"{g} H2 Verlauf angetippt und zurückgenommen", "rößenprogrediente Herdläsion mit 12 mm" in t5 and E.feld_lesen(pg)[0] == t4, (t5, E.feld_lesen(pg)[0]))
                oeffnen(ids[OEFFNEN])      # anderer Fall dazwischen: der nächste Schritt beginnt mit leerem Fall
                oeffnen()
                try:
                    sch.wait_for(timeout=8000)
                except Exception:   # noqa: BLE001 – Prüfung 1 meldet es
                    pass
                check(f"{g} 1 Knopf sichtbar, Startwert ein, noch keine Zeile", sch.count() == 1 and "ein" in sch.inner_text() and not pg.locator(".br-zeile").count(),
                      (sch.count(), sch.all_inner_texts(), pg.locator(".br-zeile").count()))
                tippen(D1)
                check(f"{g} 2 Zeile direkt unter dem Satz (im selben Absatz), Diktiertes markiert",
                      pg.locator(".report-view p .br-zeile").count() == 1 and pg.locator(".br-w.on").all_inner_texts() == ["blau"])
                klick("wolkig")
                t = E.feld_lesen(pg)[0]
                check(f"{g} 3 Klick ergänzt den Satz, Zeile nie im Text", SOLL in t and "Form" not in t, t)
                pg.click(".br-mehr")
                klick("punkte")
                check(f"{g} 4 „mehr“ zeigt Begleitbefunde", "Herd mit Pünktchen, 8 mm" in E.feld_lesen(pg)[0])
                klick("punkte")
                if bilder:
                    pg.screenshot(path=os.path.join(bilder, f"birads_{g}.png"), full_page=True)
                breite = pg.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
                check(f"{g} 5 nichts ragt seitlich hinaus", breite <= 1, breite)
                # Aufnahme: Knopf und Auswahl, ohne sie zu stören
                pg.click(".uebung-handyleiste button:has-text('Diktat')" if handy else ".nb-aufnahme")
                pg.wait_for_selector(".nb-aufnahme.is-recording", timeout=15000)
                sch.click()
                check(f"{g} 6 Aus während der Aufnahme: keine Zeile, Aufnahme läuft", not pg.locator(".br-zeile").count() and pg.locator(".nb-aufnahme.is-recording").count() == 1)
                sch.click()
                check(f"{g} 7 Ein während der Aufnahme: Zeile auch für schon Diktiertes", pg.locator(".br-zeile").count() >= 1 and pg.locator(".nb-aufnahme.is-recording").count() == 1)
                pg.locator(".br-w[data-w='kantig']").first.click()
                time.sleep(5)
                check(f"{g} 8 Klick während der Aufnahme: läuft weiter", pg.locator(".nb-aufnahme.is-recording").count() == 1)
                pg.click(".nb-aufnahme.is-recording")
                E._nb_warten(pg)
                time.sleep(2)
                t = E.feld_lesen(pg)[0]
                check(f"{g} 9 danach: Wahl und neues Diktat im Befund, je Herd eine Zeile", "kantiger, blauer Herd" in t and "5 Uhr" in t and pg.locator(".br-zeile").count() >= 2, t)
                # Handänderung, Aus = Gewähltes bleibt
                pg.click(".seg button:text-is('Bearbeiten')")
                ed = pg.locator(".editor-report")
                alt = ed.input_value()
                ed.fill(alt.replace("kantiger, blauer Herd", "kantiger, blauer Herd (Hand)", 1))
                check(f"{g} 10 beim Bearbeiten stehen die Zeilen unter dem Feld", pg.locator(".br-unten .br-zeile").count() >= 2)
                pg.click(".seg button:text-is('Formatiert')")
                tippen("Links ohne suspekte Herdbefunde.")
                t = E.feld_lesen(pg)[0]
                check(f"{g} 11 von Hand Geändertes bleibt, Prüfzeile nur außerhalb des Texts", "(Hand)" in t and "neben „Herd" not in t and pg.locator(".br-pruef").count() >= 1, t)
                sch.click()
                check(f"{g} 12 Aus: Zeilen und Prüfzeile weg, Befund gleich", not pg.locator(".br-zeile, .br-pruef").count() and E.feld_lesen(pg)[0] == t)
                time.sleep(1)
                gemerkt = json.loads((basis / "birads_auswahl_an.json").read_text(encoding="utf-8"))
                check(f"{g} 13 am Server gemerkt", gemerkt.get("rg", {}).get("an") is False, gemerkt)
                pg.reload()
                pg.wait_for_selector(".uebung-balken", timeout=20000)
                time.sleep(3)
                if pg.locator("#ue-titel").count():
                    anmelden()
                oeffnen()
                check(f"{g} 14 nach dem Neuladen noch aus", "aus" in pg.locator(".br-schalter").inner_text())
            except Exception as e:   # noqa: BLE001
                check(f"{g} Ablauf", False, f"{type(e).__name__}: {e}")
                pg.screenshot(path=os.path.join(bilder or tempfile.gettempdir(), f"birads_{g}_fehler.png"), full_page=True)
            b.close()
        srv.shutdown()
        srv.server_close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--bilder", default=None)
    a = ap.parse_args()
    if a.bilder:
        os.makedirs(a.bilder, exist_ok=True)
    for h in (False, True):
        lauf(h, a.bilder)
    print("E2E_BIRADS", "GRUEN" if not fehler else f"ROT {len(fehler)}")
    sys.exit(1 if fehler else 0)
