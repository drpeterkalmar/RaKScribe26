"""Gate kaiscribe-uebung-versionen-n1 (Georg 07.12.2026): Übung – Versionen umschalten + automatisch aktuell.

Teil 1: Kern – Versionsplan (Heute live = Release Latest, Morgen = neuere Fassung, 5 ältere), Wahl auflösen, Liste,
        Versionsleiste einhängen, Einmal-Code für den Wechsel, Spiegel-Plan (≥1×/Woche junger Tag, alte Tage ≥4 Wochen).
Teil 2: auffrischen.py mit Attrappen-Spiegel (CAS nicht berührt): voller Tag ≥ 30 Fälle, sonst nächster Kandidat.
Teil 3: Dienst über HTTP: „/“ = gewählte Version (Hinweis-Cookie, Wahl auf dem Server), /v/<tag>/, Versionsliste,
        Wechsel live↔älter, Einmal-Code, Abgabe/Korrektur speichern die Version, korrekturen.py zeigt sie,
        „Neue Version“ (Status nennt die neue Live-Version), ohne Versions-Bauten weiter die alte Einzel-App.
Synthetische Daten.  Aufruf: python3 tests/offline/test_uebung_versionen.py"""
import datetime as dt
import http.client
import json
import os
import pathlib
import sys
import tempfile
import threading
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
UE = ROOT / "tools" / "uebung"
sys.path.insert(0, str(UE))
import uebung_kern as K  # noqa: E402
import uebung_dienst as D  # noqa: E402
import auffrischen as AU  # noqa: E402
import korrekturen as KO  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else detail)
    fails += (not ok)


# ── Teil 1: Kern ──
TAGS = ["3.20.0", "3.33.15", "3.33.16", "3.33.17", "3.33.18", "3.33.19", "3.35.0", "test-47512735868", "v2.10.9"]
p = K.versionen_plan(TAGS, "3.35.0", "3.35.0")
check("Plan: live = Latest, keine Morgen-Fassung (main = live)", p["live"] == "3.35.0" and p["morgen"] is None, p)
check("Plan: 5 ältere, neueste zuerst, ohne test-/v2-/vor-Übung-Tags",
      p["aelter"] == ["3.33.19", "3.33.18", "3.33.17", "3.33.16", "3.33.15"], p)
p = K.versionen_plan(TAGS, "3.35.0", "3.36.0")
check("Plan: Morgen = main (zusammengeführt, noch nicht eingespielt)", p["morgen"] == "3.36.0" and p["morgen_quelle"] == "main", p)
p = K.versionen_plan(TAGS + ["3.36.0"], "3.35.0", "3.36.0")
check("Plan: Morgen = Tag, wenn main gleich", p["morgen"] == "3.36.0" and p["morgen_quelle"] == "tag", p)
p = K.versionen_plan(TAGS + ["3.36.0"], "3.35.0", "3.36.2")
check("Plan: neuere main vor Tag", p["morgen"] == "3.36.2" and p["morgen_quelle"] == "main", p)
p = K.versionen_plan(TAGS, "3.33.17", "3.35.0")
check("Plan: live älter als neuester Tag → Morgen = main 3.35.0, ältere nur unter live",
      p["morgen"] == "3.35.0" and p["aelter"] == ["3.33.16", "3.33.15"], p)
try:
    K.versionen_plan(TAGS, "", "3.35.0")
    check("Plan: ohne Live-Version Fehler", False)
except ValueError:
    check("Plan: ohne Live-Version Fehler", True)
check("Versionsvergleich numerisch (3.33.19 < 3.35.0 < 3.100.0)",
      K.version_schluessel("3.33.19") < K.version_schluessel("3.35.0") < K.version_schluessel("3.100.0"))

h = K.index_mit_versionsleiste(b'<!doctype html><html><head><meta charset="UTF-8"><script>alt()</script></head>'
                               b'<body><script type="module" src="/v/3.35.0/assets/a.js"></script></body></html>', "3.35.0", "live")
s = h.decode()
check("Versionsleiste: vor allen anderen Skripten eingehängt, Version + Art",
      s.index('/uebung-version.js') < s.index('alt()') and 'data-version="3.35.0"' in s and 'data-art="live"' in s, s)
s = K.index_mit_versionsleiste(b"<html><head>", '"><script>boese', "x").decode()
check("Versionsleiste: Version/Art nur gültige Werte", "boese" not in s and 'data-version=""' in s, s)

uhr = [1000.0]
si = K.Sitzungen({"kp": K.kennwort_hash("a")}, uhr=lambda: uhr[0])
t, _f = si.anmelden("kp", "a")
c = si.wechsel_code(t)
check("Wechsel-Code nur mit gültiger Sitzung", si.wechsel_code("falsch") is None and c)
t2 = si.wechsel_einloesen(c)
check("Wechsel-Code → neues Token desselben Kürzels", t2 and t2 != t and si.wer(t2) == "kp")
check("Wechsel-Code nur einmal", si.wechsel_einloesen(c) is None)
c = si.wechsel_code(t)
uhr[0] += K.WECHSEL_S + 1
check("Wechsel-Code läuft ab (120 s)", si.wechsel_einloesen(c) is None)

heute = dt.date(2026, 12, 8)   # Dienstag
check("Spiegel fällig: kein Tag", K.spiegel_faellig([], heute))
check("Spiegel fällig: jüngster 7 Tage alt", K.spiegel_faellig(["20261201", "20261126"], heute))
check("Spiegel nicht fällig: jüngster 6 Tage alt", not K.spiegel_faellig(["20261202"], heute))
kand = K.spiegel_kandidaten(["20261204"], heute)
check("Kandidaten (ferien-viele-tage-n1): alle Werktage von gestern bis 1.10., ohne WE/schon gespiegelte, jüngster zuerst",
      kand[:5] == ["20261207", "20261203", "20261202", "20261201", "20261130"] and kand[-1] == "20261001"
      and "20261204" not in kand and "20261205" not in kand and len(kand) == 47, kand[:6])
check("Kandidaten: heute dabei (Abend), ausgelassene nicht",
      K.spiegel_kandidaten([], heute, mit_heute=True, ausgelassen={"20261207"})[:2] == ["20261208", "20261204"])
check("Kandidaten: höchstens rueck Tage zurück", K.spiegel_kandidaten([], dt.date(2027, 6, 1))[-1] >= "20270302")
alt = ["20261208", "20261020", "20261013", "20261012", "20261001"]
check("Ferien: vor dem 01.02.2027 wird nichts gelöscht", K.tage_veraltet(alt, heute) == []
      and K.tage_veraltet(alt, dt.date(2027, 1, 31)) == [])
weg = K.tage_veraltet(["20270201", "20270130", "20270129", "20261020", "20261001"], dt.date(2027, 2, 15))
check("Ab Februar: > 120 Tage weg, die neuesten 3 bleiben immer", weg == ["20261001"], weg)
check("Nachspiegeln: am Ordi-Tag gespiegelt + 2 Tage alt → einmal neu; später gespiegelt → nicht",
      K.nachspiegeln({"20261204": "2026-12-04T20:40:00", "20261203": "2026-12-07T05:40:00",
                      "20261207": "2026-12-07T20:40:00"}, heute) == ["20261204"])
w = dt.datetime
check("Ordi-Zeit: Mo–Do erst ab 20:15, Fr ab 13:30, WE + Nacht frei",
      not K.ordifrei(w(2026, 12, 21, 19, 30)) and K.ordifrei(w(2026, 12, 21, 20, 15)) and not K.ordifrei(w(2026, 12, 18, 13, 0))
      and K.ordifrei(w(2026, 12, 18, 13, 30)) and K.ordifrei(w(2026, 12, 19, 11, 0)) and K.ordifrei(w(2026, 12, 22, 5, 45))
      and not K.ordifrei(w(2026, 12, 22, 7, 0)))
gt = K.gate_tage([f"202612{d:02d}" for d in range(1, 21)], heute)
check("Gate: jüngste 10 + 2 ältere reihum", len(gt) == 12 and gt[:10] == [f"202612{d:02d}" for d in range(20, 10, -1)]
      and all(x < "20261211" for x in gt[10:]), gt)
reihum = set()
for n in range(5):
    reihum |= set(K.gate_tage([f"202612{d:02d}" for d in range(1, 21)], heute + dt.timedelta(days=n))[10:])
check("Gate: in 5 Tagen kommen alle 10 älteren dran", len(reihum) == 10, sorted(reihum))
check("Art: Röntgen/Sono/Mammo/DEXA/Nervensono", [K.leistung_art(x) for x in (
    {"kurz": "bühü", "text": "Becken + Hüften bds. axial", "modalitaet": "Röntgen"},
    {"kurz": "usschult", "text": "Sonographie der Schulter", "modalitaet": None},
    {"kurz": "mams", "text": "Mammographie bds. Screening", "modalitaet": "Röntgen"},
    {"kurz": "uso", "text": "Ultraschall der Mamma o.V.", "modalitaet": None},
    {"kurz": "dexaneu", "text": "Densitometrie(Knochendichtemessung)", "modalitaet": "sonstige"},
    {"kurz": "usnerv", "text": "Hochauflösender Nervenultraschall", "modalitaet": None},
    {"kurz": "fdcar", "text": "Farbduplex Sono Carotis", "modalitaet": None},
    {"kurz": "video", "text": "Video Ösophagus Halsorg. Larynx", "modalitaet": "Röntgen"})]
    == ["roentgen", "sono", "mammo", "mammo", "dexa", "sono", "sono", "roentgen"])
kombi = {"leistungen": [{"kurz": "lws", "text": "LWS", "modalitaet": "Röntgen"}, {"kurz": "usabdf", "text": "Sono Abdomen"}]}
check("Art: Kombi Röntgen + Sono zählt in beiden", K.fall_arten(kombi) == ["roentgen", "sono"])
ti = K.tag_info("20261218", {"faelle": [dict(kombi, kuerzel="kp"), {"kuerzel": "rg", "leistungen": []}],
                             "ohne_senf_ablage": True})
check("Tag-Info: Fälle, je Arzt, je Art, Wochentag, ohne Vorschlag",
      ti == {"faelle": 2, "wochentag": "Fr", "kp": 1, "rg": 1, "roentgen": 1, "sono": 1, "mammo": 0, "dexa": 0,
             "ohne_vorschlag": True}, ti)

# Latest ohne Freigabe → neueste freigegebene Version über dem bisherigen live (kaiscribe-rh43-uebung-3-35-60-mac)
T2 = ["3.35.55", "3.35.56", "3.35.57", "3.35.59", "3.35.60", "3.35.61"]
FREI = {"3.35.55", "3.35.56", "3.35.59", "3.35.60"}
check("Ersatz: 3.35.61 ohne Beleg → 3.35.60", K.live_ersatz(T2, "3.35.61", "3.35.56", FREI.__contains__) == "3.35.60")
check("Ersatz: überspringt nicht Freigegebenes", K.live_ersatz(T2, "3.35.61", "3.35.56", {"3.35.57"}.__contains__) == "3.35.57")
check("Ersatz: nie unter/gleich bisherigem live", K.live_ersatz(T2, "3.35.61", "3.35.60", FREI.__contains__) is None)
check("Ersatz: ohne bisheriges live", K.live_ersatz(T2, "3.35.61", None, FREI.__contains__) == "3.35.60")
p = K.versionen_plan(T2, "3.35.60", "3.35.61")
check("Ersatz-Plan: Morgen = Latest, älter ohne live", p["morgen"] == "3.35.61" and "3.35.60" not in p["aelter"], p)

# ── Teil 2: auffrischen.py mit Attrappen-Spiegel ──


class SpiegelAttrappe:
    def __init__(self, zahlen):
        self.zahlen, self.gespiegelt, self.gezaehlt = zahlen, [], []

    def verbinden(self):
        return ("cas", "e", "frage")

    def zaehlen(self, tag, v):
        self.gezaehlt.append(tag)
        return self.zahlen.get(tag, {"kp": 0, "rg": 0})

    def tag_spiegeln(self, tag, basis, max_n, v):
        self.gespiegelt.append((tag, max_n))
        ziel = pathlib.Path(basis) / "daten" / tag
        ziel.mkdir(parents=True, exist_ok=True)
        (ziel / "anonym.json").write_text('{"faelle": [], "stand": "2026-12-08T21:00:00"}', encoding="utf-8")
        return {"ok": 40, "fehler": 0}


abend = dt.datetime(2026, 12, 8, 20, 45)      # Dienstag nach 20:15
with tempfile.TemporaryDirectory() as td:
    b = pathlib.Path(td)
    for tg in ("20261126", "20261127", "20261001", "20260920"):
        (b / "daten" / tg).mkdir(parents=True)
        (b / "daten" / tg / "anonym.json").write_text('{"stand": "2026-12-01T05:00:00"}', encoding="utf-8")
    sp = SpiegelAttrappe({"20261208": {"kp": 30, "rg": 40}, "20261207": {"kp": 6, "rg": 0},
                          "20261204": {"kp": 20, "rg": 15}, "20261203": {"kp": 50, "rg": 0}})
    rc = AU.main(["--basis", str(b), "--ohne-geruest"], spiegel_modul=sp, heute=heute, jetzt=abend)
    check("Auffrischen am Abend: heute (08.12.) zuerst, Vertretungstag (6) übersprungen, dann 04./03.12., max 3 Tage, --max 300",
          rc == 0 and sp.gespiegelt == [("20261208", 300), ("20261204", 300), ("20261203", 300)], sp.gespiegelt)
    check("Auffrischen: kleiner Tag ≥ 3 Tage alt wird vermerkt (nicht jedes Mal neu gezählt)",
          "20261207" not in AU._json_lesen(str(b / "daten" / "_ausgelassen.json"), {}))   # erst 1 Tag alt
    check("Auffrischen: in den Ferien nichts gelöscht (auch 20.09. bleibt)", "20260920" in K.tage(str(b / "daten")))
    check("Auffrischen: Sperre wieder frei", not (b / "daten" / "_spiegel.lock").exists())
    sp2 = SpiegelAttrappe({"20261202": {"kp": 40, "rg": 0}})
    AU.main(["--basis", str(b), "--ohne-geruest"], spiegel_modul=sp2, heute=heute, jetzt=dt.datetime(2026, 12, 8, 10, 0))
    check("Auffrischen während der Ordi-Zeit: kein CAS-Zugriff", sp2.gespiegelt == [] and sp2.gezaehlt == [])
    (b / "daten" / "_spiegel.lock").write_text("x", encoding="utf-8")
    AU.main(["--basis", str(b), "--ohne-geruest"], spiegel_modul=sp2, heute=heute, jetzt=abend)
    check("Auffrischen: Sperre belegt (Grundstock läuft) → Cron spiegelt nicht", sp2.gespiegelt == [] and sp2.gezaehlt == [])
    (b / "daten" / "_spiegel.lock").unlink()
    sp3 = SpiegelAttrappe({"20261214": {"kp": 50, "rg": 0}})
    n_vor = len(K.tage(str(b / "daten")))
    AU.main(["--basis", str(b), "--trocken"], spiegel_modul=sp3, heute=dt.date(2026, 12, 15), jetzt=dt.datetime(2026, 12, 15, 21))
    check("Auffrischen --trocken: nichts gespiegelt, nichts gelöscht",
          sp3.gespiegelt == [] and len(K.tage(str(b / "daten"))) == n_vor)
    sp4 = SpiegelAttrappe({})
    AU.main(["--basis", str(b), "--ohne-geruest", "--max-tage", "2"], spiegel_modul=sp4, heute=dt.date(2026, 12, 19),
            jetzt=dt.datetime(2026, 12, 19, 10))
    aus = AU._json_lesen(str(b / "daten" / "_ausgelassen.json"), {})
    check("Auffrischen: leere Tage vermerkt, Zählen je Lauf gedeckelt", len(sp4.gezaehlt) == 14 and len(aus) >= 10, (len(sp4.gezaehlt), len(aus)))

# ── Teil 3: Dienst über HTTP ──


def bau(ordner, tag):
    d = ordner / tag
    (d / "assets").mkdir(parents=True)
    (d / "index.html").write_text(f'<!doctype html><html><head><meta charset="UTF-8"></head><body>BAU {tag}'
                                  f'<script type="module" src="/v/{tag}/assets/a.js"></script></body></html>', encoding="utf-8")
    (d / "assets" / "a.js").write_text(f"console.log('{tag}')", encoding="utf-8")


def manifest_schreiben(ordner, m):
    p = ordner / "versionen.json"
    p.write_text(json.dumps(m), encoding="utf-8")
    t = time.time() + manifest_schreiben.n
    manifest_schreiben.n += 5
    os.utime(p, (t, t))     # mtime sicher anders (Dienst liest bei Änderung neu)


manifest_schreiben.n = 0

with tempfile.TemporaryDirectory() as td:
    basis = pathlib.Path(td) / "basis"
    (basis / "daten" / "20261123").mkdir(parents=True)
    (basis / "web").mkdir()
    (basis / "web" / "index.html").write_text("<!doctype html><title>ALT-EINZEL</title>", encoding="utf-8")
    (basis / "konten.json").write_text(json.dumps({"kp": K.kennwort_hash("kp-pass-1"), "rg": K.kennwort_hash("rg-pass-1")}),
                                       encoding="utf-8")
    f_kp = {"id": "RH12", "kuerzel": "kp", "zeit": "08:10", "untersuchungen": ["Röntgen Knie re."], "alter": 64,
            "geschlecht": "w", "loesung": "Kniegelenk rechts\nBefund:\nKleiner Erguss."}
    (basis / "daten" / "20261123" / "anonym.json").write_text(json.dumps({"tag": "20261123", "faelle": [f_kp]}),
                                                              encoding="utf-8")
    ablage = pathlib.Path(td) / "ablage"
    uhr = lambda: dt.datetime(2026, 12, 8, 20, 0)  # noqa: E731
    dienst = D.Dienst(str(basis), ablage=str(ablage), uhr=uhr)
    srv = D.server(dienst, "127.0.0.1", 0)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    def req(meth, pfad, body=None, token=None, kopf=None):
        c = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
        hd = dict(kopf or {})
        if token:
            hd["Authorization"] = "Bearer " + token
        bb = json.dumps(body).encode() if body is not None else None
        if bb is not None:
            hd["Content-Type"] = "application/json"
        c.request(meth, pfad, body=bb, headers=hd)
        r = c.getresponse()
        daten = r.read()
        c.close()
        try:
            return r.status, json.loads(daten.decode()), dict(r.getheaders())
        except ValueError:
            return r.status, daten.decode("utf-8", "replace"), dict(r.getheaders())

    # ohne Versions-Bauten: alte Einzel-App, Status ohne Versionen
    st, j, _h = req("GET", "/?uebung")
    check("Ohne versionen/: alte Einzel-App unter web/ (Rückweg bleibt)", st == 200 and "ALT-EINZEL" in j, j)
    st, j, _h = req("GET", "/api/status")
    check("Ohne versionen/: Status versionen = null", st == 200 and j["versionen"] is None, j)

    V = basis / "versionen"
    for tg in ("3.35.0", "3.36.0", "3.33.19", "3.33.18"):
        bau(V, tg)
    manifest_schreiben(V, {"live": "3.35.0", "morgen": "3.36.0", "aelter": ["3.33.19", "3.33.18", "3.33.17"],
                           "gebaut": {}})
    st, j, _h = req("GET", "/?uebung")
    check("„/“ ohne Kürzel-Hinweis = Heute live + Versionsleiste", st == 200 and "BAU 3.35.0" in j
          and 'src="/uebung-version.js" data-version="3.35.0" data-art="live"' in j, j[:300])
    st, j, _h = req("GET", "/v/3.33.19/?uebung")
    check("/v/3.33.19/ = älterer Bau, Leiste sagt „aelter“", st == 200 and "BAU 3.33.19" in j and 'data-art="aelter"' in j)
    st, j, hd = req("GET", "/v/3.33.19/assets/a.js")
    check("/v/<tag>/assets: Dateien des Baus", st == 200 and "3.33.19" in j and "javascript" in hd.get("Content-Type", ""), (st, j))
    st, j, _h = req("GET", "/v/3.36.0/")
    check("/v/3.36.0/ = Morgen-Bau", "BAU 3.36.0" in j and 'data-art="morgen"' in j)
    st, j, _h = req("GET", "/v/3.33.17/")
    check("angebotene, aber nicht gebaute Version → Heute live", st == 200 and "BAU 3.35.0" in j, j[:200])
    st, j, _h = req("GET", "/v/1.0.0/assets/a.js")
    check("unbekannte Version → Heute live (keine fremden Dateien)", "BAU 3.35.0" in j, j[:200])
    st, j, _h = req("GET", "/v/3.33.19/../../konten.json")
    st2, j2, _h = req("GET", "/v/3.33.19/%2e%2e/%2e%2e/konten.json")
    check("Pfad-Ausbruch aus /v/<tag>/ verhindert", "salz" not in str(j) and "salz" not in str(j2), (j, j2))
    st, j, hd = req("GET", "/uebung-version.js")
    check("/uebung-version.js vom Dienst (JavaScript)", st == 200 and "X-Uebung-Version" in j
          and "javascript" in hd.get("Content-Type", ""), st)
    st, j, _h = req("GET", "/api/status")
    vs = j.get("versionen") or {}
    check("Status: live/morgen + Liste (Heute live · Morgen · ältere, nicht gebaute ausgegraut)",
          vs.get("live") == "3.35.0" and vs.get("morgen") == "3.36.0"
          and [(x["wahl"], x["da"]) for x in vs["liste"]] == [("live", True), ("morgen", True), ("3.33.19", True),
                                                              ("3.33.18", True), ("3.33.17", False)], vs)
    st, j, hd = req("POST", "/api/anmelden", {"kuerzel": "kp", "kennwort": "kp-pass-1"})
    tk = j["token"]
    check("Anmeldung: Versionsinfo (Wahl live → aktiv 3.35.0) + Hinweis-Cookie nur Kürzel",
          j["versionen"]["wahl"] == "live" and j["versionen"]["aktiv"] == "3.35.0"
          and hd.get("Set-Cookie", "").startswith("uebung_k=kp;") and "HttpOnly" in hd.get("Set-Cookie", ""), (j, hd))
    st, j, _h = req("GET", "/api/version")
    check("/api/version ohne Anmeldung 401", st == 401)
    st, j, _h = req("POST", "/api/version", {"wahl": "3.33.19"})
    check("POST /api/version ohne Anmeldung 401", st == 401)
    st, j, _h = req("POST", "/api/version", {"wahl": "3.33.19"}, token=tk)
    code = j.get("wechsel")
    check("Wechsel live → älter: gespeichert, Ziel /v/3.33.19/, Einmal-Code",
          st == 200 and j["aktiv"] == "3.33.19" and j["ziel"] == "/v/3.33.19/?uebung" and code, j)
    st, j, _h = req("GET", "/api/version", token=tk)
    check("/api/version: Wahl 3.33.19 bleibt (Server)", j["wahl"] == "3.33.19" and j["aktiv"] == "3.33.19", j)
    st, j, _h = req("GET", "/?uebung", kopf={"Cookie": "uebung_k=kp"})
    check("„/“ mit Kürzel-Hinweis kp = gewählte ältere Version", "BAU 3.33.19" in j and 'data-art="aelter"' in j, j[:200])
    st, j, _h = req("GET", "/?uebung", kopf={"Cookie": "andere=1; uebung_k=rg"})
    check("„/“ für rg (andere Wahl) = Heute live", "BAU 3.35.0" in j)
    st, j, _h = req("GET", "/?uebung", kopf={"Cookie": "uebung_k=../x"})
    check("„/“ mit unsinnigem Hinweis = Heute live", "BAU 3.35.0" in j)
    st, j, _h = req("POST", "/api/anmelden", {"wechsel": code})
    tk2 = j.get("token")
    check("Wechsel-Code meldet an (ohne Kennwort), Versionsinfo dabei", st == 200 and tk2 and j["kuerzel"] == "kp"
          and j["versionen"]["aktiv"] == "3.33.19", j)
    st, j, _h = req("POST", "/api/anmelden", {"wechsel": code})
    check("Wechsel-Code nur einmal (403)", st == 403 and j.get("fehler") == "wechsel abgelaufen", (st, j))
    st, j, _h = req("POST", "/api/version", {"wahl": "1.2.3"}, token=tk)
    st2, j2, _h = req("POST", "/api/version", {"wahl": "3.33.17"}, token=tk)
    st3, j3, _h = req("POST", "/api/version", {"wahl": "../x"}, token=tk)
    check("Wahl: nicht angebotene 400, angeboten aber nicht gebaut 409, Unsinn 400", (st, st2, st3) == (400, 409, 400),
          (st, st2, st3))

    befund = "## Kniegelenk rechts\n\n## Befund:\nKein Erguss."
    st, j, _h = req("POST", "/api/abgabe", {"tag": "20261123", "id": "RH12", "befund": befund}, token=tk2)
    check("Abgabe ohne Kopf: Version = gewählte (3.33.19)", st == 200 and j.get("version") == "3.33.19", j)
    st, j, _h = req("POST", "/api/abgabe", {"tag": "20261123", "id": "RH12", "befund": befund}, token=tk2,
                    kopf={"X-Uebung-Version": "3.36.0"})
    check("Abgabe mit Kopf der Versionsleiste: Version 3.36.0", st == 200 and j.get("version") == "3.36.0"
          and j["ablage"] == "RH12_kp_2.docx", j)
    ab = json.loads((basis / "abgaben.json").read_text(encoding="utf-8"))
    check("abgaben.json: Version gespeichert", ab[0].get("version") == "3.36.0", ab)
    html_ = (ablage / "20261123" / "kp" / "RH12_kp_2.html").read_text(encoding="utf-8")
    check("Vergleich-HTML nennt die KaiScribe-Version", "KaiScribe 3.36.0" in html_)
    st, j, _h = req("POST", "/api/abgabe", {"tag": "20261123", "id": "RH12", "befund": befund}, token=tk2,
                    kopf={"X-Uebung-Version": "<b>"})
    check("Abgabe mit ungültigem Kopf → gewählte Version", j.get("version") == "3.33.19", j)
    req("POST", "/api/abgabe", {"tag": "20261123", "id": "RH12", "befund": befund}, token=tk2,
        kopf={"X-Uebung-Version": "3.36.0"})
    st, j, _h = req("POST", "/api/korrektur", {"tag": "20261123", "id": "RH12", "text": befund + " Unauffällig."}, token=tk2)
    kj = json.loads((ablage / "20261123" / "kp" / "RH12_kp_4.korrektur.json").read_text(encoding="utf-8"))
    check("Korrektur speichert die Version der Abgabe", st == 200 and kj.get("version") == "3.36.0", kj)
    liste = K.korrekturen_sammeln(KO.abgaben_lesen(str(basis)))
    check("korrekturen.py: Version je Fall", liste and liste[0]["version"] == "3.36.0", liste)
    check("korrekturen.py Text: „v3.36.0“", "v3.36.0" in KO.als_text(liste), KO.als_text(liste))

    st, j, _h = req("POST", "/api/version", {"wahl": "live"}, token=tk2)
    check("Wechsel älter → live", st == 200 and j["aktiv"] == "3.35.0" and j["ziel"] == "/v/3.35.0/?uebung", j)
    st, j, _h = req("POST", "/api/version", {"wahl": "morgen"}, token=tk2)
    check("Wahl Morgen → 3.36.0", st == 200 and j["aktiv"] == "3.36.0", j)

    d2 = D.Dienst(str(basis), ablage=str(ablage), uhr=uhr)
    check("Wahl überlebt den Neustart (versionen_wahl.json)", d2.wahl.holen("kp") == "morgen" and d2.aktiv("kp") == "3.36.0")

    # Update eingespielt: 3.36.0 ist live, keine Morgen-Fassung
    manifest_schreiben(V, {"live": "3.36.0", "morgen": None, "aelter": ["3.35.0", "3.33.19"], "gebaut": {}})
    st, j, _h = req("GET", "/api/status")
    check("Nach Update: Status nennt neue Live-Version (App zeigt „Neue Version verfügbar“)",
          j["versionen"]["live"] == "3.36.0" and j["versionen"]["morgen"] is None, j["versionen"])
    check("Nach Update: Morgen ausgegraut", [x for x in j["versionen"]["liste"] if x["wahl"] == "morgen"][0]["da"] is False)
    st, j, _h = req("GET", "/api/version", token=tk2)
    check("Wahl „morgen“ ohne Morgen-Fassung → Heute live", j["aktiv"] == "3.36.0", j)
    st, j, _h = req("POST", "/api/version", {"wahl": "morgen"}, token=tk2)
    check("Morgen wählen ohne Fassung → 409", st == 409, (st, j))
    st, j, _h = req("GET", "/v/3.33.18/")
    check("aus der Liste gefallene Version → Heute live", "BAU 3.36.0" in j)
    st, j, _h = req("GET", "/v/3.35.0/")
    check("Vorige Live-Version jetzt „aelter“", "BAU 3.35.0" in j and 'data-art="aelter"' in j)

    srv.shutdown()

# Endpunkte: nur /api/version kommt dazu
import re as _re  # noqa: E402
api = sorted(set(_re.findall(r'(?:u\.path|pfad) == "(/api/[a-z]+)"', (UE / "uebung_dienst.py").read_text(encoding="utf-8"))))
check("SPERRE: neue Endpunkte nur /api/version (+ /api/befund, cas-leistungen-n1; /api/nurbefund + /api/nbziel, grundgeruest-bau-a; /api/birads, birads-auswahl-n1; /api/bestand, nachdiktat-vidierliste-n1; /api/notiz, notiz-hermes-n1)",
      api == ["/api/abgabe", "/api/abmelden", "/api/anmelden", "/api/befund", "/api/bestand", "/api/birads", "/api/faelle",
                                                              "/api/fall", "/api/korrektur", "/api/live", "/api/loesung", "/api/nbziel", "/api/notiz", "/api/nurbefund", "/api/status",
                                                              "/api/stt", "/api/tage", "/api/version", "/api/word"], api)
js = (UE / "uebung_version.js").read_text(encoding="utf-8")
fremd = sorted(set(_re.findall(r"https?://[^\s'\"]+", js)))
check("Versionsleiste: keine fremden Adressen", not fremd, fremd)
import shutil as _sh  # noqa: E402
import subprocess as _sp  # noqa: E402
if _sh.which("node"):                     # ferien-viele-tage-n1: Tagesauswahl-Beschriftung + Art-Filter der Leiste
    _r = _sp.run(["node", "-e", "const a=require(process.argv[1]);const i={faelle:150,kp:71,rg:79,roentgen:90,sono:30,"
                  "wochentag:'Mo',ohne_vorschlag:true};console.log(JSON.stringify([a.tagLabel('20261123',i,''),"
                  "a.tagLabel('20261123',i,'sono'),a.tagLabel('20261123',null,''),a.mitArt('/api/faelle?tag=20261123','roentgen'),"
                  "a.mitArt('/api/faelle?tag=20261123','boese'),a.ARTEN.map(x=>x[0])]))", str(UE / "uebung_version.js")],
                 capture_output=True, text=True, timeout=30)
    _j = json.loads(_r.stdout or "null")
    check("Versionsleiste: Tag mit Datum, Fällen, Arzt, Röntgen/Sono; Filter hängt art= an", _j == [
        "Mo 23.11.2026 · 150 Fälle · kp 71 · rg 79 · Rö 90 · Sono 30 · ohne Vorschlag",
        "Mo 23.11.2026 · 30 Sono (von 150) · kp 71 · rg 79 · ohne Vorschlag", "23.11.2026",
        "/api/faelle?tag=20261123&art=roentgen", "/api/faelle?tag=20261123", ["", "roentgen", "sono", "mammo", "dexa"]],
          _r.stdout + _r.stderr)
check("vm_uebung packt Versionsleiste + auffrischen.py ins Programm",
      "'uebung_version.js'" in (UE / "vm_uebung.py").read_text(encoding="utf-8")
      and "'auffrischen.py'" in (UE / "vm_uebung.py").read_text(encoding="utf-8"))

print(f"\nFEHLER: {fails}")
sys.exit(1 if fails else 0)
