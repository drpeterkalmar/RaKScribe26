#!/usr/bin/env python3
"""Durchsicht aller Funktionen der Übung im Browser (kaiscribe-gross-schnell-n1): lokale Testbasis mit den Untersuchungen vom
23.12. (Soll-Fälle GANZ-…, Kürzel rg nur in der Testbasis), aber mit ECHTER KI. Der Browser ruft die KI über einen kleinen
Zwischendienst auf 127.0.0.1 (Testschlüssel, Kostenbuch tools/testkosten.py) – so lassen sich auch langsame/kaputte Antworten
nachstellen. Keine Berührung der echten Übung.   durchsicht.py [--nur zeit,karpfen,…] [--bilder ORDNER] [--handy]
Mit --echt: dieselben Zeitmessungen in der echten Übung (Tag 23.12.2026, nur lesen: Abgabe/Korrektur sind gesperrt)."""
import argparse, difflib, hashlib, http.server, json, os, pathlib, re, sys, tempfile, threading, time, urllib.error, urllib.request
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "tools" / "uebung"), str(ROOT / "tools")]
os.environ.setdefault("KAISCRIBE_TEST_JOB", "kaiscribe-gross-schnell-n1")
import e2e_uebung_web as E  # noqa: E402
import soll_faelle as S  # noqa: E402
import testkosten as TK  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--nur", default="")
ap.add_argument("--bilder", default="/tmp/grossschnell_bilder")
ap.add_argument("--handy", action="store_true")
ap.add_argument("--echt", action="store_true")
ap.add_argument("--attrappe", action="store_true", help="feste KI-Antworten der Soll-Fälle, keine Kosten")
ap.add_argument("--antworten", default="", help="JSON {SHA-256 der Frage ab <abschnitt>: aufgezeichnete KI-Antwort}, keine Kosten")
ap.add_argument("--laeufe", type=int, default=2)
a = ap.parse_args()
a.attrappe = a.attrappe or bool(a.antworten)
nur = set(filter(None, a.nur.split(",")))
BILD = pathlib.Path(a.bilder)
BILD.mkdir(parents=True, exist_ok=True)
F = {f["id"]: f for f in S.faelle_lesen()}
URL = "https://dexa.taild969f0.ts.net:8555/?uebung&nurbefund=1&probe=1"
rot, KI = [], {"warten": 0.0, "kaputt": 0, "rufe": []}


def check(name, ok, info=""):
    print(("OK  " if ok else "ROT ") + name + ("" if ok else "\n      " + str(info)[:1500]), flush=True)
    if not ok:
        rot.append(name)


class Zwischen(http.server.BaseHTTPRequestHandler):
    """POST = Aufruf des Browsers → api.anthropic.com mit Testschlüssel, Kosten gebucht."""
    def log_message(self, *x):
        pass

    def _kopf(self, code):
        self.send_response(code)
        for k, v in (("Access-Control-Allow-Origin", "*"), ("Access-Control-Allow-Headers", "*"),
                     ("Access-Control-Allow-Private-Network", "true"), ("Content-Type", "application/json")):
            self.send_header(k, v)
        self.end_headers()

    def do_OPTIONS(self):
        self._kopf(200)

    def do_POST(self):
        roh = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        t0 = time.time()
        try:
            if KI["warten"]:
                time.sleep(KI["warten"])
            if KI["kaputt"] > 0:
                KI["kaputt"] -= 1
                self._kopf(529)
                self.wfile.write(b'{"type":"error"}')
                return
            body = json.loads(roh)
            TK.BUCH.pruefen(0.15, konto=TK.KONTO_ANTHROPIC_B)
            r = urllib.request.Request("https://api.anthropic.com/v1/messages", data=roh, method="POST", headers={
                "x-api-key": TK._anthropic_key(), "anthropic-version": "2023-06-01", "content-type": "application/json"})
            code = 200
            try:
                aus = urllib.request.urlopen(r, timeout=100).read()
                d = json.loads(aus)
                usd, tin, tc, tout = TK.kosten_anthropic(body["model"], d.get("usage", {}))
                TK.BUCH.buchen("anthropic", body["model"], usd, tin, tc, tout, rolle="durchsicht", s=round(time.time() - t0, 2))
            except urllib.error.HTTPError as e:
                code, aus = e.code, e.read()
            KI["rufe"].append((round(time.time() - t0, 1), code))
            self._kopf(code)
            self.wfile.write(aus)
        except (BrokenPipeError, ConnectionResetError):   # Browser hat den Aufruf abgebrochen
            pass


if not a.attrappe:
    TK._anthropic_key()  # Schlüssel vorab holen (Vaultwarden braucht ~10 s, verfälscht sonst die erste Messung)
zw = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Zwischen)
threading.Thread(target=zw.serve_forever, daemon=True).start()
UMLEITEN = """(() => { const f = window.fetch.bind(window);
  window.fetch = (u, o) => f(String(u && u.url || u).startsWith('https://api.anthropic.com/') ? 'http://127.0.0.1:%d/' : u, o); 
  try { localStorage.setItem('anthropic_api_key', 'sk-ant-durchsicht'); } catch (e) {} })();""" % zw.server_address[1]
td = tempfile.mkdtemp(prefix="durchsicht_")
if a.echt:
    srv, url, ids = None, URL, {"GANZ-RH23": "RH23", "GANZ-RH11": "RH11", "GANZ-RH3": "RH3", "GANZ-RH1-EINARBEITEN": "RH1"}
    TAG, KENN = "20261223", E.vw_kennwort("rg")
else:
    srv, url, ids = E.soll_aufbauen(td)
    url, TAG, KENN = url + "&nurbefund=1", S.SOLL_TAG, "probe-rg"
KLUMPEN = ("Osteochondrose C2 bis C7, geringe uncovertebrale", "Funktionsaufnahmen, geringgradige gesamte")

with sync_playwright() as p:
    b = p.chromium.launch(args=["--mute-audio", "--use-angle=metal", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist",
                                "--host-resolver-rules=MAP dexa.taild969f0.ts.net 100.76.169.124"])
    ctx = b.new_context(bypass_csp=True, **(dict(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True) if a.handy
                                            else dict(viewport={"width": 1500, "height": 950})))
    E.soll_abfangen(ctx)
    if not a.attrappe:
        ctx.unroute("https://api.anthropic.com/**")
        ctx.add_init_script(UMLEITEN)
    if a.antworten:   # aufgezeichnete echte KI-Antworten (nur bei wörtlich gleicher Frage)
        AUFN = json.load(open(a.antworten, encoding="utf-8"))

        def nachspiel(route):
            j = json.loads(route.request.post_data or "{}")
            c = j["messages"][0]["content"] if j.get("messages") else ""
            t = c if isinstance(c, str) else "".join(x.get("text", "") for x in c)
            rest = t[t.index("\n<abschnitt>\n"):] if "\n<abschnitt>\n" in t else t
            # Browser schickt festen Teil und Rest als eigene Blöcke: Vergleich ohne Rand-Leerraum
            ant = AUFN.get(hashlib.sha256(rest.strip().encode()).hexdigest())
            KI["rufe"].append("aufgezeichnet" if ant else "UNBEKANNTE FRAGE")
            if not ant:
                print("FRAGE", rest[:6000], flush=True)
            route.fulfill(status=200, headers={"access-control-allow-origin": "*"}, content_type="application/json", body=json.dumps(
                {"type": "message", "role": "assistant", "stop_reason": "end_turn", "usage": {"input_tokens": 1, "output_tokens": 1},
                 "content": [{"type": "text", "text": ant or "keine Antwort"}]}))
        ctx.unroute("https://api.anthropic.com/**")
        ctx.route("https://api.anthropic.com/**", nachspiel)
    if a.echt:   # Georgs Abgaben und Korrekturen nie verändern
        for pfad in ("**/api/abgabe*", "**/api/korrektur*", "**/api/sp/**", "**/api/nbziel*"):
            ctx.route(pfad, lambda r: r.abort() if r.request.method != "GET" else r.continue_())
    pg = ctx.new_page()
    fehler = []
    pg.on("pageerror", lambda e: fehler.append(str(e)[:200]))
    pg.on("dialog", lambda d: d.accept())

    def anmelden():
        pg.goto(url)
        pg.locator(".uebung-balken").wait_for(timeout=20000)
        time.sleep(1)
        if pg.locator("text=Schlüssel einfügen").count():
            pg.click("text=Schlüssel einfügen")
            pg.fill(".paste-area", E.falscher_schluessel())
            pg.click("text=Übernehmen")
        try:
            pg.wait_for_selector("#ue-titel", timeout=6000)
            pg.select_option("select[aria-label='Kürzel']", "rg")
            pg.fill("input[aria-label='Kennwort']", KENN)
            pg.click("button:has-text('Anmelden')")
            pg.wait_for_selector("#ue-titel", state="detached", timeout=20000)
        except Exception:  # noqa: BLE001 – Sitzung blieb
            pass
        time.sleep(3)
        pg.select_option("select[aria-label='Übungstag']", TAG)
        pg.wait_for_selector(".uebung-fall, select[aria-label='Fall'] option", state="attached", timeout=20000)

    def oeffnen(fid):
        """Fall frisch öffnen (Seite neu = kein Rest vom vorigen Schritt)."""
        KI.update(warten=0.0, kaputt=0, rufe=[])
        anmelden()
        rh = ids[fid]
        if a.handy:
            werte = pg.eval_on_selector("select[aria-label='Fall']", "s => [...s.options].map(o => [o.value, o.textContent])")
            pg.select_option("select[aria-label='Fall']", next(v for v, t in werte if re.match(r"\s*" + rh + r"\b", t)))
            time.sleep(2)
        else:
            E._fall_oeffnen(pg, rh)
        pg.wait_for_selector(".nb-tippen:not([disabled])", timeout=20000)
        time.sleep(1.5)

    def zustand():
        return pg.locator(".nb-zustand").inner_text()

    def meldung():
        return pg.locator(".nb-meldung").inner_text()

    def sagen(text):
        pg.fill(".nb-tippen", text)
        pg.press(".nb-tippen", "Enter")

    def fertig(frist=130):
        """Wartet auf Ruhe; → (Sekunden, gesehene Zustände)."""
        t0, gesehen, ruhig = time.time(), [], 0
        while time.time() - t0 < frist:
            z = pg.locator(".nb-zustand")
            t, lauft = z.inner_text(), "laeuft" in (z.get_attribute("class") or "")
            if not gesehen or gesehen[-1] != t:
                gesehen.append(t)
            ruhig = 0 if lauft else ruhig + 1
            if ruhig == 4:
                return round(time.time() - t0 - 0.6, 1), gesehen
            time.sleep(0.2)
        return None, gesehen

    def text():
        return E.feld_lesen(pg)[0]

    def bild(n):
        pg.screenshot(path=str(BILD / f"{n}{'_handy' if a.handy else ''}.png"), full_page=True)

    def diktat(fid, i=-1):
        return F[fid]["ereignisse"][i]["text"]

    def punkte(t):
        return re.findall(r"^\d+\. .*$", t, re.M)

    def lauf(name):
        def rahmen(fn):
            if nur and name not in nur:
                return
            print("── " + name, flush=True)
            try:
                fn()
            except Exception as e:  # noqa: BLE001
                bild("fehler_" + name)
                check(name + " ohne Absturz", False, f"{type(e).__name__} {str(e)[:400]} | {pg.locator('.nb-status').all_inner_texts()}")
        return rahmen

    @lauf("zeit")
    def _():
        for fid in ("GANZ-RH23", "GANZ-RH11"):
            for n in range(a.laeufe):
                oeffnen(fid)
                sagen(diktat(fid))
                s, z = fertig()
                t = text()
                print(f"ZEIT {fid} lauf={n + 1} s={s} ki={KI['rufe']} zustaende={z} meldung={meldung()!r}", flush=True)
                check(f"{fid} Lauf {n + 1}: geordnet, nichts Zusammengeklumptes", s is not None and "✓" in zustand() and
                      not any(k in t for k in KLUMPEN) and len(punkte(t)) >= 4, t)
                bild(f"zeit_{fid}_{n + 1}")
            print("TEXT", fid, "\n" + t, flush=True)

    @lauf("weiter")
    def _():
        oeffnen("GANZ-RH11")
        sagen(diktat("GANZ-RH11"))
        fertig()
        t0 = text()
        html = pg.locator(".report-view").inner_html()
        farbe = pg.evaluate("""() => [...new Set([...document.querySelectorAll('.report-view *')].map(e => e.className + ' ' +
            getComputedStyle(e).backgroundColor).filter(s => !/rgba\\(0, 0, 0, 0\\)/.test(s)))]""")
        print("FARBEN", farbe)
        check("Farbe der geänderten Stellen", len(farbe) > 0, html[:800])
        sagen("Streiche die Facettengelenksarthrose.")
        s, _z = fertig()
        t1 = text()
        print(f"ZEIT streiche s={s}")
        check("„Streiche …“: Punkt weg, Osteochondrose und Hüften bleiben", "Facettengelenksarthrose" not in " ".join(punkte(t1)) and
              "Osteochondrose" in t1 and "Coxarthrose" in t1, t1)
        # Handkorrektur
        alt = next(z for z in punkte(t1) if "Coxarthrose" in z)
        hand = alt + " Handzusatz XY."
        pg.click(".seg button:text-is('Bearbeiten')")
        pg.fill(".editor-report", t1.replace(alt, hand))
        pg.click(".seg button:text-is('Formatiert')")
        sagen("Beckenübersicht: Geringe Symphysenarthrose.")
        s, _z = fertig()
        t2 = text()
        print(f"ZEIT nach_handkorrektur s={s}")
        check("Handkorrektur bleibt beim Weiterdiktieren", "Handzusatz XY" in t2 and "ymphysen" in " ".join(punkte(t2)), t2)
        pg.click(".nb-knopf[aria-label='Neu ordnen']")
        s, _z = fertig()
        t3 = text()
        print(f"ZEIT neu_ordnen s={s} {meldung()!r}")
        check("⟲ Neu ordnen: wirkt, Handkorrektur bleibt", "Handzusatz XY" in t3 and "Osteochondrose" in t3 and "✓" in zustand(), t3)
        bild("weiter")
        if t0 == t1:
            check("Text hat sich geändert", False)

    @lauf("fertig")
    def _():
        if a.echt:
            print("(Abgabe in der echten Übung gesperrt – hier nicht geprüft)")
            return
        oeffnen("GANZ-RH3")
        sagen(diktat("GANZ-RH3"))
        sagen("Fertig.")
        fertig()
        pg.wait_for_selector("text=Abgelegt:", timeout=60000)
        time.sleep(2)
        bild("abgelegt")
        if pg.locator(".uebung-korr-gate .gate-close").count():   # nach der Abgabe geht „Korrigieren“ von selbst auf
            pg.click(".uebung-korr-gate .gate-close")
        t0 = text()
        check("„Fertig“ wartet auf den geordneten Befund und legt ab", len(punkte(t0)) >= 2 and "Emphysem" in t0, t0)
        sagen("Thorax: Zusätzlich geringe Aortensklerose.")
        s, _z = fertig()
        t1 = text()
        print(f"ZEIT nach_fertig s={s}")
        check("Weiterdiktieren nach „Fertig“", "sklerose" in t1.lower() and "Emphysem" in t1 and "10. Rippe" in t1, t1)
        bild("nach_fertig")
        sagen("Fertig.")
        fertig()
        time.sleep(3)
        if pg.locator(".uebung-korr-gate .gate-close").count():
            pg.click(".uebung-korr-gate .gate-close")
        pg.click(".panel-foot button:has-text('Lösung zeigen')")
        pg.wait_for_selector(".uebung-loesung .uebung-echt", timeout=20000)
        check("Lösung zeigen", "Soll-Fall" in pg.locator(".uebung-loesung").inner_text())
        bild("loesung")

    @lauf("vorschlag")
    def _():
        einzeln = "button.nb-senf-knopf:text-is('einarbeiten')"
        uebern = "button.nb-senf-knopf:text-is('übernehmen')"
        drin = "button.nb-senf-knopf:text-is('✓ eingearbeitet')"
        fid = "GANZ-RH1-EINARBEITEN"
        oeffnen(fid)
        v = text()
        n = pg.locator(".nb-senf-punkt").count()
        raus = pg.evaluate("""() => [...document.querySelectorAll('.nb-senf-knopf')].map(e => e.getBoundingClientRect())
            .filter(r => r.right > document.documentElement.clientWidth || r.left < 0).length""")
        check("Vorschlag-Knöpfe ganz sichtbar", raus == 0, raus)
        pg.locator(uebern).first.click()
        fertig()
        t = text()
        check(f"Knopf „übernehmen“ (1 von {n})", t != v, t)
        sagen("Rückgängig.")
        fertig()
        check("„Rückgängig“ nach übernehmen", S.norm(text()) == S.norm(v), text())
        pg.locator(einzeln).first.click()
        fertig()
        t = text()
        check("Knopf „einarbeiten“ einzeln → ✓ eingearbeitet", t != v and pg.locator(drin).count() == 1, t)
        sagen("Rückgängig.")
        fertig()
        check("„Rückgängig“ nach einarbeiten", S.norm(text()) == S.norm(v), text())
        nr = pg.locator(".nb-senf-nr").first.inner_text().strip()
        sagen(f"Vorschlag {nr} einarbeiten.")
        fertig()
        t = text()
        check("Sprache „Vorschlag n einarbeiten“", t != v and pg.locator(drin).count() == 1, (nr, t))
        pg.click("button:has-text('alle einarbeiten')")
        s, _z = fertig()
        t = text()
        print(f"ZEIT alle_einarbeiten s={s}")
        check("Knopf „alle einarbeiten“", len(punkte(t)) >= 4 and "Retrolisthes" in t, t)
        bild("vorschlag_alle")
        oeffnen(fid)
        sagen("Vorschlag einarbeiten.")
        fertig()
        ist = text()
        check("Sprache „Vorschlag einarbeiten“ (alle)", S.norm(ist) == S.norm(F[fid]["soll"]) or len(punkte(ist)) >= 4, ist)
        sagen("Mäßige Osteochondrose L3/L4.")
        s, _z = fertig()
        t = text()
        check("danach weiterdiktieren (anderer Grad ersetzt)", "Mäßige Osteochondros" in t and "Spondylarthros" in t, t)

    @lauf("langsam")
    def _():
        oeffnen("GANZ-RH23")
        KI["warten"] = 25.0
        sagen(diktat("GANZ-RH23"))
        time.sleep(22)
        z = zustand()
        check("nach 22 s: „wird noch geordnet …“ statt fertig", "wird noch geordnet" in z, (z, meldung()))
        bild("langsam_22s")
        sagen("LWS: Geringe Spondylarthrosen L4/L5.")     # Weiterdiktieren während des Ordnens
        time.sleep(3)
        KI["warten"] = 0.0
        s, zs = fertig()
        t = text()
        print(f"ZEIT langsam s={22 + 3 + (s or 0):.0f} {zs}")
        check("Ergebnis kommt von selbst nach, mit dem Nachdiktat", s is not None and not any(k in t for k in KLUMPEN) and
              len(punkte(t)) >= 5 and re.search(r"[Uu]n[ck]overtebral", t) and re.search(r"L4/L5", " ".join(punkte(t))), t)
        # von Hand geändert, während die KI rechnet → bleibt
        oeffnen("GANZ-RH11")
        KI["warten"] = 8.0
        sagen(diktat("GANZ-RH11"))
        time.sleep(4)
        h = text().replace("## Befund\n", "## Befund\nHandnotiz ABC. ", 1)
        pg.click(".seg button:text-is('Bearbeiten')")
        pg.fill(".editor-report", h)
        s, zs = fertig()
        KI["warten"] = 0.0
        t = pg.input_value(".editor-report")
        unterschied = [z for z in difflib.ndiff(h.splitlines(), t.splitlines()) if z[0] in "+-?"]
        check("Handänderung während des Ordnens bleibt stehen", not unterschied, unterschied)
        print("MELDUNG", meldung())
        pg.click(".nb-knopf[aria-label='Neu ordnen']")
        s, zs = fertig()
        t = text()
        check("danach ⟲ Neu ordnen: geordnet, Handtext noch da", "Handnotiz ABC" in t and len(punkte(t)) >= 3, t)
        # KI fällt aus und kommt wieder
        oeffnen("GANZ-RH11")
        KI["kaputt"] = 4
        sagen(diktat("GANZ-RH11"))
        s, zs = fertig()
        t = text()
        print(f"ZEIT ausfall s={s} {zs}")
        check("KI kurz weg: kommt trotzdem geordnet nach", s is not None and "✓" in zustand() and not any(k in t for k in KLUMPEN)
              and len(punkte(t)) >= 4, t)

    check("keine Fehler im Browser", not fehler, fehler)
    b.close()
if srv:
    srv.shutdown()
zw.shutdown()
print("DURCHSICHT", "handy" if a.handy else "pc", "ROT " + "; ".join(rot) if rot else "GRUEN")
sys.exit(1 if rot else 0)
