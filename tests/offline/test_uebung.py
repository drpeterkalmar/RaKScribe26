"""Gate kaiscribe-uebung-n1 (Peter/Georg 25.11.2026): KaiScribe-Übungsmodus – Übungsdienst der VM (tools/uebung).

Teil 1: Kern – Anzeige-Maske (anonym), Wort-Vergleich, Word im CAS-Layout, Konten, STT-Deckel der Übung, Varianten.
Teil 2: Dienst über HTTP (echter Server auf 127.0.0.1, Zufallsport): Anmeldung kp/rg, alle Fälle für beide, Lösung erst
        nach der Abgabe, Ablage .docx + .html, Variante „haus“ von außen nie, Pfad-Ausbruch, STT-Buchung.
Teil 3: HARTE SPERRE – der Dienst öffnet keine ausgehende Verbindung und startet keinen Unterprozess (0 Aufrufe,
        abgefangen), importiert keinen Ausgang (CAS/Brücke/Roboter/Plaza/ELGA/SpeechMagic); der Spiegel lässt nur
        lesendes SQL zu.
Teil 4 (kaiscribe-uebung-n2, 30.11.2026): Korrektur im Browser – POST /api/korrektur (nur eigene Abgabe, alle Fassungen,
        .korrektur.json + .korrektur.html), Lösung mit drei Stufen, in Word geänderte docx wird weiter erkannt,
        korrekturen.py sammelt anonym (Probe-Einträge zählen nicht). Sperre: /api/korrektur ist der einzige neue Weg.
Synthetische Daten, keine Patientendaten.  Aufruf: python3 tests/offline/test_uebung.py"""
import ast
import http.client
import json
import os
import pathlib
import socket
import subprocess
import sys
import tempfile
import threading
import datetime as dt

ROOT = pathlib.Path(__file__).resolve().parents[2]
UE = ROOT / "tools" / "uebung"
sys.path.insert(0, str(UE))
import uebung_kern as K  # noqa: E402
import uebung_dienst as D  # noqa: E402
import spiegel as SP  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else detail)
    fails += (not ok)


# ── Teil 1: Kern ──
t = ("Vorbefund vom 12.03.2024: Patientin Huber Maria, geb. 03.04.1958, SVNR 1234 030458, Hauptstraße 12, 8010 Graz.\n"
     "Dr. Gruber bittet um Kontrolle. Kein Erguss.")
m = K.anzeige_maske(t, ["Huber", "Maria", "Gruber"], "03.04.1958")
check("Maske: Namen raus", "Huber" not in m and "Maria" not in m and "Gruber" not in m, m)
check("Maske: Geburtsdatum raus", "03.04.1958" not in m and "[Geb.-Datum]" in m, m)
check("Maske: SVNR/Nummern raus", "030458" not in m and "1234 0304" not in m, m)
check("Maske: Adresse raus", "Hauptstraße 12" not in m and "8010" not in m, m)
check("Maske: Vorbefund-Datum bleibt", "12.03.2024" in m, m)
check("Maske: Befundtext bleibt", "Kein Erguss." in m, m)
# freigabe-3-35-66 (19.12.2026, NB-N10-SCHULTER-VORLAGE): Messwert nach Satzende ist keine Adresse („…g. 11“)
for satz in ("ohne Nachweis einer Rissbildung. 11 mm messende Kalzifikation.", "Zustand nach Teilresektion. 2,5 cm Defekt.",
             "Kalkablagerung. 8 x 6 mm.", "Verlauf. 3 Wochen nach Trauma."):
    check(f"Maske: Messwert bleibt ({satz[:30]}…)", K.anzeige_maske(satz) == satz, K.anzeige_maske(satz))
for adr in ("Hauptstraße 12", "Lerchenfelderg. 5", "Zielweg 3a", "Am Kahlenberg 5/2", "Hauptstraße 12, 8010 Graz"):
    check(f"Maske: Adresse raus ({adr})", "[Adresse]" in K.anzeige_maske(adr) and not any(
        c.isdigit() for c in K.anzeige_maske(adr)), K.anzeige_maske(adr))
check("Restprüfung: sauber",K.rest_unsicher(m, ["Huber", "Maria", "Gruber"], "03.04.1958") is None,
      K.rest_unsicher(m, ["Huber", "Maria", "Gruber"], "03.04.1958"))
check("Restprüfung: Name erkannt", K.rest_unsicher("Frau Huber", ["Huber"], None) == "name")
check("Restprüfung: Nummer erkannt", K.rest_unsicher("Nr 1234567", [], None) == "nummer")

ops = K.wort_diff("## Knie rechts\n\n## Befund\nKein Erguss. Leichte Arthrose.",
                  "Knie rechts\nBefund:\nKein Erguss. Mäßige Arthrose.")
txt = {op: " ".join(x for o, x in ops if o == op) for op in "=-+"}
check("Vergleich: gleiche Wörter", "Erguss." in txt["="] and "Arthrose." in txt["="], ops)
check("Vergleich: nur echt / nur Übung", "Mäßige" in txt["-"] and "Leichte" in txt["+"], ops)
z = K.diff_zahlen(ops)
check("Vergleich: Zahlen", z["fehlt"] >= 1 and z["neu"] >= 1 and 0 < z["aehnlich_prozent"] < 100, z)
h = K.diff_html([["=", "a <b>"], ["-", "x"], ["+", "y"]], "RH1 <script>", "## T", "echt", "diktat")
check("Vergleich-HTML: maskiert HTML, markiert", "<script>" not in h and "&lt;b&gt;" in h and "<del" in h and "<ins" in h
      and "ÜBUNG – nichts wurde gesendet" in h)

fall = {"id": "RH12", "alter": 64, "geschlecht": "w", "untersuchungen": ["Röntgen Kniegelenk re. 2 Ebenen"]}
doc = K.docx_cas(fall, "## Kniegelenk rechts in 2 Ebenen\n\n## Befund:\nKein **Erguss**.\n\n## Ergebnis:\n1. Unauffällig.",
                 "kp", "20261123")
import zipfile, io  # noqa: E402,E401
zf = zipfile.ZipFile(io.BytesIO(doc))
check("Word: gültiges docx", {"[Content_Types].xml", "word/document.xml", "_rels/.rels"} <= set(zf.namelist()))
dt_ = K.docx_text(doc)
check("Word: CAS-Layout (Kopf, Fallzeile, QR, Titel, Text, ÜBUNG)",
      all(x in dt_ for x in ("Röntgen am Kai", "RH12 · 64 J. · w", "QR", "Kniegelenk rechts in 2 Ebenen", "Kein Erguss.",
                             "1. Unauffällig.", "ÜBUNG – nichts wurde gesendet")), dt_)
# Word speichert anders: Absatz-Attribute, geteilte Runs, Tab, Änderungsverfolgung (gelöscht zählt nicht)
xml = zf.read("word/document.xml").decode()
xml_word = xml.replace("<w:p>", '<w:p w:rsidR="00A1" w14:paraId="1">').replace(
    "Kein </w:t>", 'Kein </w:t></w:r><w:del w:id="1"><w:r><w:delText>kleiner </w:delText></w:r></w:del><w:r><w:t></w:t>')
puf = io.BytesIO()
with zipfile.ZipFile(puf, "w") as zw:
    for n in zf.namelist():
        zw.writestr(n, xml_word if n == "word/document.xml" else zf.read(n))
check("Word gespeichert: Text robust gelesen (Attribute, gelöscht zählt nicht)",
      "Kein Erguss." in K.docx_text(puf.getvalue()) and "kleiner" not in K.docx_text(puf.getvalue()), K.docx_text(puf.getvalue()))
bef = K.docx_befund(doc)
check("Word: Befundteil ohne Kopf/Fuß", bef.startswith("Kniegelenk rechts in 2 Ebenen") and "Röntgen am Kai" not in bef
      and "ÜBUNG" not in bef and "1. Unauffällig." in bef, bef)
check("Word: unveränderte docx = abgegebener Befund (keine Korrektur)",
      K.text_gleich(bef, "## Kniegelenk rechts in 2 Ebenen\n\n## Befund:\nKein **Erguss**.\n\n## Ergebnis:\n1. Unauffällig."))
check("Word: Titel fett+unterstrichen", '<w:b/><w:u w:val="single"/>' in zf.read("word/document.xml").decode())

e = K.kennwort_hash("geheim-123")
check("Konto: Kennwort ok / falsch", K.kennwort_ok(e, "geheim-123") and not K.kennwort_ok(e, "x"))
uhr = [1000.0]
s = K.Sitzungen({"kp": e, "zz": e}, uhr=lambda: uhr[0])
check("Konto: nur kp/rg zugelassen", list(s.konten) == ["kp"])
tok, f = s.anmelden("KP", "geheim-123")
check("Anmeldung kp", tok and s.wer(tok) == "kp", f)
for _ in range(5):
    s.anmelden("kp", "falsch")
check("Sperre nach 5 Fehlversuchen", s.anmelden("kp", "geheim-123") == (None, "gesperrt"))
uhr[0] += K.SPERRE_MIN * 60 + 1
check("Sperre läuft ab", s.anmelden("kp", "geheim-123")[0] is not None)
uhr[0] += K.TOKEN_STUNDEN * 3600 + 1
check("Token läuft ab", s.wer(tok) is None)

with tempfile.TemporaryDirectory() as td:
    abend = dt.datetime(2026, 11, 25, 20, 0)
    zl = K.Zaehler(os.path.join(td, "z.json"), uhr=lambda: abend)
    check("Deckel: 60 min je Kürzel", zl.stt_rest_s("kp") == 3600)
    zl.zaehlen("kp", "stt_s", 3000)
    check("Deckel: Rest nach Buchung", zl.stt_rest_s("kp") == 600 and zl.stt_rest_s("rg") == 3600)
    frueh = dt.datetime(2026, 11, 25, 10, 0)
    zl2 = K.Zaehler(os.path.join(td, "z2.json"), uhr=lambda: frueh)
    zl2.zaehlen("rg", "stt_s", 1000)
    check("Deckel: Ordi-Tag vor 17:00 gemeinsam 20 min", zl2.stt_rest_s("kp") == 200, zl2.stt_rest_s("kp"))
    sa = dt.datetime(2026, 11, 28, 10, 0)
    zl3 = K.Zaehler(os.path.join(td, "z2.json"), uhr=lambda: sa)
    check("Deckel: Samstag ohne Ordi-Grenze", zl3.stt_rest_s("kp") == 3600)

check("Variante: Tailscale → immer anonym", K.variante_fuer("tailscale", "haus") == "anonym")
check("Variante: LAN + Wunsch haus → haus", K.variante_fuer("lan", "haus") == "haus")
check("Variante: unbekannt → anonym", K.variante_fuer("?", "haus") == "anonym")
check("Fallkarte ohne Lösung/Nr", "loesung" not in K.fall_ohne_loesung({"id": "RH1", "loesung": "x", "nr": "1"})
      and "nr" not in K.fall_ohne_loesung({"id": "RH1", "nr": "1"}))

# Senf-Text des Spiegels = KaiScribe-Senf-Anzeige (source_code/senf_anzeige.anzeige)
sys.path.insert(0, str(ROOT / "source_code"))
import senf_anzeige as SA  # noqa: E402
for d in ({"status": "fertig", "befund": "auffaellig", "zeilen": ["RH 7 · Knie · Erguss"]},
          {"status": "fertig", "befund": "unauffaellig", "zeilen": [],
           "eintraege": [{"id": "a_1", "zeilen": ["Vara: auffällig (Score 82)"], "abgleich": [{"art": "zusatz", "text": "IB Lab: KL 3 re."}]}]},
          {"status": "fertig", "befund": "nicht_beurteilbar", "zeilen": ["RH 9 · Hand"]},
          {"status": "laeuft"}, {"status": "fehler"}):
    zu, tx = SA.anzeige(d)
    # kaiscribe-senf-titel-n1: das Feld trägt jetzt je Untersuchung einen Titel („Knie:“); der Spiegel der Übung (läuft
    # auf der VM, eigener Nachbau) bleibt ohne Titel – verglichen wird der Senf-Inhalt
    # senf-struktur-aufraeumen-n1: Leerzeilen zwischen den Blöcken sind nur Layout – ebenfalls nicht verglichen
    tx = "\n".join(z for z in tx.split("\n") if z and not (z.endswith(":") and "·" not in z))
    check(f"Spiegel-Senf = KaiScribe-Anzeige ({d.get('befund') or d['status']})",
          SP.senf_text(d) == (tx if zu == SA.FERTIG else None), (SP.senf_text(d), tx))

# ── Teil 2 + 3: Dienst über HTTP, mit abgefangenen Ausgängen ──
ausgaenge = []
_orig_connect = socket.socket.connect
_orig_cc = socket.create_connection
_orig_popen = subprocess.Popen
_orig_system = os.system


def _im_server():
    return threading.current_thread() is not threading.main_thread()


def connect_fang(self, adr):
    if _im_server():
        ausgaenge.append(("connect", str(adr)))
        raise OSError("Übung: ausgehende Verbindung gesperrt")
    return _orig_connect(self, adr)


def cc_fang(*a, **k):
    if _im_server():
        ausgaenge.append(("create_connection", str(a[:1])))
        raise OSError("gesperrt")
    return _orig_cc(*a, **k)


class PopenFang:
    def __init__(self, *a, **k):
        ausgaenge.append(("popen", str(a[:1])[:60]))
        raise OSError("gesperrt")


socket.socket.connect = connect_fang
socket.create_connection = cc_fang
subprocess.Popen = PopenFang
os.system = lambda *a: ausgaenge.append(("system", "")) or 1

with tempfile.TemporaryDirectory() as td:
    basis = pathlib.Path(td) / "basis"
    (basis / "daten" / "20261123").mkdir(parents=True)
    (basis / "web").mkdir()
    (basis / "web" / "index.html").write_text("<!doctype html><title>KaiScribe</title>", encoding="utf-8")
    (pathlib.Path(td) / "geheim.txt").write_text("GEHEIM", encoding="utf-8")
    konten = {"kp": K.kennwort_hash("kp-pass-1"), "rg": K.kennwort_hash("rg-pass-1")}
    (basis / "konten.json").write_text(json.dumps(konten), encoding="utf-8")
    f_kp = {"id": "RH12", "kuerzel": "kp", "zeit": "08:10", "untersuchungen": ["Röntgen Knie re."], "alter": 64,
            "geschlecht": "w", "senf": "RH 12 · Knie · Erguss", "ibl": [{"modul": "KOALA", "text": "KL 2"}],
            "vorbefund": {"datum": "2024-03-12", "kurz": "RK", "text": "Damals unauffällig."},
            "loesung": "Kniegelenk rechts\nBefund:\nKleiner Erguss.\nErgebnis:\n1. Kleiner Gelenkerguss."}
    f_rg = dict(f_kp, id="RH13", kuerzel="rg", loesung="Anderer Befund.",
                leistungen=[{"kurz": "usschult", "text": "Sonographie der Schulter", "modalitaet": None}])
    f_kp["leistungen"] = [{"kurz": "knier", "text": "Kniegelenk rechts", "modalitaet": "Röntgen"}]
    (basis / "daten" / "20261123" / "anonym.json").write_text(json.dumps({"tag": "20261123", "faelle": [f_kp, f_rg]}),
                                                              encoding="utf-8")
    haus = dict(f_kp, patient="Huber Maria", nr="20261123012")
    (basis / "daten" / "20261123" / "haus.json").write_text(json.dumps({"tag": "20261123", "faelle": [haus]}),
                                                            encoding="utf-8")
    ablage = pathlib.Path(td) / "X_KaiScribe-Uebung"
    # feste Uhr (Abend nach Ordi-Schluss): sonst greift Mo–Fr vor 17:00 der gemeinsame 20-min-Deckel und
    # „STT buchen“ wird tagsüber rot (CI 26.11.2026 10:01)
    dienst = D.Dienst(str(basis), ablage=str(ablage), lan=False, uhr=lambda: dt.datetime(2026, 11, 25, 20, 0))
    srv = D.server(dienst, "127.0.0.1", 0)
    port = srv.server_address[1]
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()

    def req(meth, pfad, body=None, token=None, kopf=None):
        c = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
        hd = dict(kopf or {})
        if token:
            hd["Authorization"] = "Bearer " + token
        b = json.dumps(body).encode() if body is not None else None
        if b is not None:
            hd["Content-Type"] = "application/json"
        c.request(meth, pfad, body=b, headers=hd)
        r = c.getresponse()
        daten = r.read()
        c.close()
        try:
            return r.status, json.loads(daten.decode()), dict(r.getheaders())
        except ValueError:
            return r.status, daten, dict(r.getheaders())

    st, j, _h = req("GET", "/api/status")
    check("Dienst: Status anonym, Kürzel kp/rg", st == 200 and j["variante"] == "anonym" and j["kuerzel"] == ["kp", "rg"], j)
    st, j, _h = req("GET", "/api/faelle?tag=20261123")
    check("Dienst: ohne Anmeldung 401", st == 401)
    st, j, _h = req("POST", "/api/anmelden", {"kuerzel": "kp", "kennwort": "falsch"})
    check("Dienst: falsches Kennwort 403", st == 403)
    st, j, _h = req("POST", "/api/anmelden", {"kuerzel": "kp", "kennwort": "kp-pass-1"})
    tk = j.get("token")
    check("Dienst: Anmeldung kp", st == 200 and tk and j["kuerzel"] == "kp" and j["stt_rest_s"] > 0, j)
    st, j, _h = req("GET", "/api/tage", token=tk)
    check("Dienst: Übungstage", st == 200 and j["tage"] == ["20261123"], j)
    # ferien-viele-tage-n1: Tagesauswahl mit Zahlen je Arzt und Art (nur Zahlen, keine Fallinhalte)
    check("Dienst: Tag-Info (Fälle, kp/rg, Röntgen/Sono)", j["info"]["20261123"]["faelle"] == 2
          and j["info"]["20261123"]["kp"] == 1 and j["info"]["20261123"]["rg"] == 1
          and j["info"]["20261123"]["roentgen"] == 1 and j["info"]["20261123"]["sono"] == 1
          and j["info"]["20261123"]["wochentag"] == "Mo", j)
    st, j, _h = req("GET", "/api/faelle?tag=20261123&art=sono", token=tk)
    check("Dienst: Filter nur Sono", st == 200 and [f["id"] for f in j["faelle"]] == ["RH13"] and j["art"] == "sono", j)
    st, j, _h = req("GET", "/api/faelle?tag=20261123&art=roentgen", token=tk)
    check("Dienst: Filter nur Röntgen", st == 200 and [(f["id"], f["art"]) for f in j["faelle"]] == [("RH12", ["roentgen"])], j)
    st, j, _h = req("GET", "/api/faelle?tag=20261123&art=boese", token=tk)
    check("Dienst: unbekannte Art → 400", st == 400, j)
    st, j, _h = req("GET", "/api/faelle?tag=20261123", token=tk)
    check("Dienst: ohne Filter alle Fälle", st == 200 and len(j["faelle"]) == 2 and "kuerzel" not in j["faelle"][0], j)
    st, j, _h = req("GET", "/api/faelle?tag=20261123&variante=haus", token=tk,
                    kopf={"Tailscale-User-Login": "peter@example"})
    # kaiscribe-uebung-ordi-setting-n1 (Georg 08.12.): alle Fälle eines Tags für kp UND rg (wer damals diktiert hat, ist egal)
    check("Dienst: alle Fälle des Tags (kp und rg), Tailscale → anonym", st == 200
          and [f["id"] for f in j["faelle"]] == ["RH12", "RH13"] and j["variante"] == "anonym", j)
    st, j, _h = req("GET", "/api/fall?tag=20261123&id=RH12&variante=haus", token=tk)
    roh = json.dumps(j, ensure_ascii=False)
    check("Dienst: Fallkarte mit Senf/IB Lab/Vorbefund", st == 200 and j["fall"]["senf"].startswith("RH 12")
          and j["fall"]["ibl"][0]["modul"] == "KOALA" and j["fall"]["vorbefund"]["text"], j)
    check("Dienst: Fallkarte ohne Lösung, ohne Name/Nr (auch bei Wunsch haus)",
          "Kleiner Erguss" not in roh and "Huber" not in roh and "20261123012" not in roh, roh)
    st, j, _h = req("GET", "/api/fall?tag=20261123&id=RH13", token=tk)
    check("Dienst: Fall, den damals rg diktiert hat, steht auch kp offen (ordi-setting-n1)", st == 200
          and j["fall"]["id"] == "RH13" and "kuerzel" not in j["fall"], j)
    st, j, _h = req("GET", "/api/fall?tag=20261123&id=RH99", token=tk)
    check("Dienst: unbekannter Fall 404", st == 404)
    st, j, _h = req("GET", "/api/loesung?tag=20261123&id=RH12", token=tk)
    check("Dienst: Lösung vor Abgabe gesperrt (403)", st == 403)
    st, j, _h = req("POST", "/api/stt", {"sekunden": 30}, token=tk)
    check("Dienst: STT buchen (×2 Live+chirp)", st == 200 and j["stt_rest_s"] == 3600 - 60, j)
    befund = "## Kniegelenk rechts\n\n## Befund:\nKein Erguss.\n\n## Ergebnis:\n1. Unauffällig."
    st, j, _h = req("POST", "/api/abgabe", {"tag": "20261123", "id": "RH12", "befund": befund, "diktat": "kein erguss"},
                    token=tk)
    check("Dienst: Abgabe", st == 200 and j["ablage"] == "RH12_kp.docx" and j["versuch"] == 1, j)
    dx = ablage / "20261123" / "kp" / "RH12_kp.docx"
    hx = ablage / "20261123" / "kp" / "RH12_kp.html"
    check("Ablage: <tag>\\<kürzel>\\<RH>_<kürzel>.docx + .html", dx.is_file() and hx.is_file())
    check("Ablage: Word enthält Übungsbefund", dx.is_file() and "Kein Erguss." in K.docx_text(dx.read_bytes()))
    # ordi-setting-n1 (Georg 08./09.12.): kein Vergleich mit dem damals vidierten Befund – Lösung bleibt sichtbar
    check("Ablage: HTML ohne Vergleich (kein del, kein echter Befund), mit Abgabe + Diktat", hx.is_file()
          and "<del" not in hx.read_text(encoding="utf-8") and "Kleiner" not in hx.read_text(encoding="utf-8")
          and "Kein Erguss." in hx.read_text(encoding="utf-8") and "kein erguss" in hx.read_text(encoding="utf-8"))
    st, j, _h = req("GET", "/api/loesung?tag=20261123&id=RH12", token=tk)
    check("Dienst: Lösung nach Abgabe sichtbar, ohne Vergleich", st == 200 and "Kleiner Erguss." in j["loesung"]
          and j["vergleich"] is False and all(o == "=" for o, _x in j["diff"]), j)
    st, b, hd = req("GET", "/api/word?tag=20261123&id=RH12", token=tk)
    check("Dienst: Word-Download", st == 200 and isinstance(b, bytes) and b[:2] == b"PK"
          and "RH12_kp.docx" in hd.get("Content-Disposition", ""), (st, hd))
    st, j, _h = req("POST", "/api/abgabe", {"tag": "20261123", "id": "RH12", "befund": befund}, token=tk)
    check("Ablage: zweiter Versuch überschreibt nicht (_2)", st == 200 and j["ablage"] == "RH12_kp_2.docx", j)
    st, j, _h = req("GET", "/api/faelle?tag=20261123", token=tk)
    check("Dienst: Fall als abgegeben markiert", st == 200 and j["faelle"][0]["abgegeben"] is True, j)
    # ── Teil 4: Korrektur im Browser ──
    st, j, _h = req("POST", "/api/korrektur", {"tag": "20261123", "id": "RH12", "text": "x"})
    check("Korrektur: ohne Anmeldung 401", st == 401)
    korr1 = befund.replace("Kein Erguss.", "Kleiner Erguss.")
    st, j, _h = req("POST", "/api/korrektur", {"tag": "20261123", "id": "RH12", "text": korr1}, token=tk)
    kjp = ablage / "20261123" / "kp" / "RH12_kp_2.korrektur.json"
    khp = ablage / "20261123" / "kp" / "RH12_kp_2.korrektur.html"
    check("Korrektur: gespeichert neben der (letzten) Abgabe", st == 200 and j["fassung"] == 1 and kjp.is_file()
          and khp.is_file() and j["ablage"] == "RH12_kp_2.korrektur.json", (j, sorted(x.name for x in kjp.parent.iterdir())))
    korr2 = korr1 + "\n2. Gonarthrose."
    st, j, _h = req("POST", "/api/korrektur", {"tag": "20261123", "id": "RH12", "text": korr2}, token=tk)
    kj = json.loads(kjp.read_text(encoding="utf-8"))
    check("Korrektur: mehrfach speichern, letzte gilt, alle Fassungen bleiben",
          st == 200 and j["fassung"] == 2 and kj["korrigiert"] == korr2 and [x["text"] for x in kj["fassungen"]] == [korr1, korr2]
          and kj["abgegeben"] == befund and kj["rh"] == "RH12" and kj["kuerzel"] == "kp" and kj["versuch"] == 2
          and all(x["zeit"] for x in kj["fassungen"]), kj)
    kh = khp.read_text(encoding="utf-8")
    check("Korrektur-HTML: Diff abgegeben → korrigiert", "<del" in kh and "<ins" in kh and "Kleiner" in kh
          and "ÜBUNG – nichts wurde gesendet" in kh)
    st, j, _h = req("GET", "/api/korrektur?tag=20261123&id=RH12", token=tk)
    check("Korrektur: wieder abrufbar (Heim-PC/Handy später)", st == 200 and j["korrigiert"] == korr2
          and j["abgegeben"] == befund and j["fassungen"] == 2, j)
    st, j, _h = req("GET", "/api/loesung?tag=20261123&id=RH12", token=tk)
    check("Lösung: damals vidierter Befund + eigene Korrektur, ohne Markierung/Prozent (ordi-setting-n1)",
          st == 200 and j["abgabe"] == befund and j["korrektur"] == korr2 and "Kleiner Erguss." in j["loesung"]
          and all(o == "=" for o, _x in j["diff"] + j["diff_korrektur"]) and j["zahlen"]["aehnlich_prozent"] == "–", j)
    st, j, _h = req("GET", "/api/faelle?tag=20261123", token=tk)
    check("Fallliste: korrigiert markiert", st == 200 and j["faelle"][0]["korrigiert"] is True, j)
    st, j, _h = req("POST", "/api/korrektur", {"tag": "20261123", "id": "RH13", "text": "fremd"}, token=tk)
    check("Korrektur: fremder/nicht abgegebener Fall → 403", st == 403, (st, j))
    st, j, _h = req("POST", "/api/korrektur", {"tag": "20261123", "id": "RH12", "text": "  "}, token=tk)
    st2, j2, _h = req("POST", "/api/korrektur", {"tag": "2026", "id": "../x", "text": "a"}, token=tk)
    check("Korrektur: leer/ungültig → 400", st == 400 and st2 == 400)
    # Word bleibt optional – eine nachträglich in Word geänderte docx wird weiter als Korrektur erkannt
    dx2 = ablage / "20261123" / "kp" / "RH12_kp.docx"
    zalt = zipfile.ZipFile(io.BytesIO(dx2.read_bytes()))
    neu_xml = zalt.read("word/document.xml").decode().replace("<w:p>", '<w:p w:rsidR="1">').replace("Unauffällig.", "Leichte Arthrose.")
    puf = io.BytesIO()
    with zipfile.ZipFile(puf, "w") as zw:
        for n in zalt.namelist():
            zw.writestr(n, neu_xml if n == "word/document.xml" else zalt.read(n))
    dx2.write_bytes(puf.getvalue())
    abg = [{"k": "kp", "tag": "20261123", "id": "RH12", "befund": befund, "datei": str(dx2)},   # 1. Versuch, Word geändert
           *json.loads((basis / "abgaben.json").read_text(encoding="utf-8"))]
    liste = K.korrekturen_sammeln(abg)
    quellen = sorted((x["rh"], x["quelle"]) for x in liste)
    check("Korrekturen: Browser + Word erkannt, unveränderte docx nicht", quellen == [("RH12", "browser"), ("RH12", "word")], liste)
    w = next(x for x in liste if x["quelle"] == "word")
    check("Korrekturen: Word-Diff abgegeben → korrigiert", any(o == "+" and "Leichte" in t for o, t in w["diff"])
          and any(o == "-" and "Unauffällig." in t for o, t in w["diff"]), w)
    check("Korrekturen: anonym (nur Tag/RH/Kürzel/Version/Quelle/Diff)", set(w) == {"tag", "rh", "kuerzel", "quelle", "zeit",
                                                                                "fassungen", "version", "zahlen", "diff"})
    check("Korrekturen: --seit filtert", K.korrekturen_sammeln(abg, seit="20991231") == [])
    # kaiscribe-rh76-n1: „Korrektur speichern“ ohne Textänderung = Fall markiert (Hinweis per Sprachnachricht) → zählt mit
    mk = ablage / "20261123" / "kp" / "RH99_kp"
    K.korrektur_dazu(str(mk) + ".korrektur.json", befund, befund, "RH99", "kp", "20261123", 1)
    lm = K.korrekturen_sammeln([{"k": "kp", "tag": "20261123", "id": "RH99", "befund": befund, "datei": str(mk) + ".docx"}])
    check("Korrekturen: unverändert gespeichert → „markiert“", [(x["rh"], x["quelle"], x["diff"]) for x in lm]
          == [("RH99", "markiert", [])], lm)
    os.remove(str(mk) + ".korrektur.json")
    import korrekturen as KO  # noqa: E402
    import contextlib  # noqa: E402
    aus = io.StringIO()
    with contextlib.redirect_stdout(aus):
        KO.main(["--basis", str(basis)])
    check("korrekturen.py: Textliste", "KORREKTUREN 1" in aus.getvalue() and "KORREKTUR 20261123 RH12 kp v? browser Fassungen=2"
          in aus.getvalue() and "+ Kleiner" in aus.getvalue(), aus.getvalue())
    # Probe (Live-Beleg des Jobs) zählt nie als Regel-Vorschlag
    st, j, _h = req("POST", "/api/abgabe", {"tag": "20261123", "id": "RH12", "befund": befund, "probe": True}, token=tk)
    st, j, _h = req("POST", "/api/korrektur", {"tag": "20261123", "id": "RH12", "text": korr1}, token=tk)
    kj3 = json.loads((ablage / "20261123" / "kp" / "RH12_kp_3.korrektur.json").read_text(encoding="utf-8"))
    aus = io.StringIO()
    with contextlib.redirect_stdout(aus):
        KO.main(["--basis", str(basis)])
    check("Probe: als Testeintrag gekennzeichnet, zählt nicht", kj3.get("probe") is True and "KORREKTUREN 0" in aus.getvalue(),
          aus.getvalue())
    aus = io.StringIO()
    with contextlib.redirect_stdout(aus):
        KO.main(["--basis", str(basis), "--mit-probe", "--json"])
    check("Probe: mit --mit-probe sichtbar", len(json.loads(aus.getvalue())) == 1)
    st, b, _h = req("GET", "/index.html")
    check("Dienst: Web-App ausgeliefert", st == 200 and b"KaiScribe" in b)
    st, b, _h = req("GET", "/../geheim.txt")
    st2, b2, _h = req("GET", "/%2e%2e/geheim.txt")
    check("Dienst: kein Pfad-Ausbruch", b"GEHEIM" not in (b if isinstance(b, bytes) else b"")
          and b"GEHEIM" not in (b2 if isinstance(b2, bytes) else b""))
    st, j, hd = req("OPTIONS", "/api/fall", kopf={"Origin": "https://drpeterkalmar.github.io"})
    check("Dienst: CORS/Private-Network nur für die Pages-Herkunft",
          hd.get("Access-Control-Allow-Origin") == "https://drpeterkalmar.github.io"
          and hd.get("Access-Control-Allow-Private-Network") == "true")
    st, j, hd = req("OPTIONS", "/api/fall", kopf={"Origin": "https://boese.example"})
    check("Dienst: fremde Herkunft ohne CORS", "Access-Control-Allow-Origin" not in hd)
    zz = json.loads((basis / "zaehler.json").read_text(encoding="utf-8"))
    roh_z = json.dumps(zz)
    check("Zähler: nur Zahlen, keine Inhalte", "Erguss" not in roh_z and "RH12" not in roh_z
          and list(zz.values())[0]["kp"]["abgabe"] == 3 and list(zz.values())[0]["kp"]["korrektur"] == 3, zz)
    # rg sieht nur seinen Fall, Lösung von kp nicht
    st, j, _h = req("POST", "/api/anmelden", {"kuerzel": "rg", "kennwort": "rg-pass-1"})
    tr = j.get("token")
    st, j, _h = req("GET", "/api/loesung?tag=20261123&id=RH13", token=tr)
    check("Dienst: rg – Lösung erst nach eigener Abgabe", st == 403)
    # neuer Dienst (Neustart) kennt die Abgaben noch
    d2 = D.Dienst(str(basis), ablage=str(ablage))
    check("Dienst: Abgaben überstehen Neustart", ("kp", "20261123", "RH12") in d2.abgaben)
    srv.shutdown()
    srv.server_close()

socket.socket.connect = _orig_connect
socket.create_connection = _orig_cc
subprocess.Popen = _orig_popen
os.system = _orig_system
check("SPERRE: 0 ausgehende Verbindungen/Unterprozesse aus dem Dienst", ausgaenge == [], ausgaenge)

# ── Teil 3: statische Sperre ──
ERLAUBT = {"__future__", "argparse", "json", "mimetypes", "os", "re", "sys", "threading", "urllib.parse", "http.server",
           "uebung_kern", "datetime", "difflib", "hashlib", "hmac", "html", "io", "secrets", "zipfile", "zoneinfo",
           "ki_maske", "befund_kette",   # cas-leistungen-n1: befund_kette = EXE-Kette im Prozess (eigene Prüfung unten)
           "wortlaut_modul"}   # wortlaut-training-n1: Reiter „Wortlautliste“ (optional, eigene Sperre: test_wortlaut_modul.py)
AUSGANG = ("casdb", "bruecke", "roboter", "cas_auftrag", "sm_einfuegen", "einfuegen", "plaza", "elga", "marc", "teleimage",
           "speechmagic", "clipboard", "pynetdicom", "pydicom", "smtplib", "urllib.request", "http.client", "requests",
           "subprocess", "socket", "ctypes", "win32", "pywinauto", "ftplib", "ssl")
for datei in ("uebung_dienst.py", "uebung_kern.py", "korrekturen.py"):
    baum = ast.parse((UE / datei).read_text(encoding="utf-8"))
    importe = set()
    for n in ast.walk(baum):
        if isinstance(n, ast.Import):
            importe |= {a.name for a in n.names}
        elif isinstance(n, ast.ImportFrom):
            importe.add(n.module or "")
    fremd = sorted(i for i in importe if i not in ERLAUBT)
    check(f"SPERRE statisch: {datei} importiert nur Erlaubtes", not fremd, fremd)
    check(f"SPERRE statisch: {datei} ohne Ausgangs-Modul", not [i for i in importe if any(i == a or i.startswith(a + ".")
                                                                                       for a in AUSGANG)])
    roh = (UE / datei).read_text(encoding="utf-8")
    check(f"SPERRE statisch: {datei} ruft kein exec/eval/os.system/startfile",
          not any(x in roh for x in ("os.system(", "startfile(", "eval(", "exec(", "__import__(")))
roh_d = (UE / "uebung_dienst.py").read_text(encoding="utf-8")
import re as _re  # noqa: E402
api = sorted(set(_re.findall(r'(?:u\.path|pfad) == "(/api/[a-z]+)"', roh_d)))
check("SPERRE: Dienst kennt genau diese Endpunkte (n2: /api/korrektur, versionen-n1: /api/version, "
      "cas-leistungen-n1: /api/befund, grundgeruest-bau-a: /api/nurbefund + /api/nbziel, birads-auswahl-n1: /api/birads, nachdiktat-vidierliste-n1: /api/bestand, notiz-hermes-n1: /api/notiz)",
      api == ["/api/abgabe", "/api/abmelden", "/api/anmelden", "/api/befund", "/api/bestand", "/api/birads", "/api/faelle", "/api/fall", "/api/korrektur",
              "/api/live", "/api/loesung", "/api/nbziel", "/api/notiz", "/api/nurbefund", "/api/status", "/api/stt", "/api/tage",
              "/api/version", "/api/word"], api)
# cas-leistungen-n1: befund_kette.py selbst importiert nur Stdlib + den KaiScribe-Code der Fassung (der kein Netz öffnet,
# weil der Modell-Aufruf übergeben wird – Laufzeit-Beleg: tests/offline/test_uebung_befund_kette.py)
bk = ast.parse((UE / "befund_kette.py").read_text(encoding="utf-8"))
bk_imp = {a.name for n in ast.walk(bk) if isinstance(n, ast.Import) for a in n.names} | \
         {n.module for n in ast.walk(bk) if isinstance(n, ast.ImportFrom)}
check("SPERRE statisch: befund_kette nur Stdlib + KaiScribe-Kette (ohne Ausgangs-Modul)",
      bk_imp <= {"__future__", "hashlib", "json", "os", "sys", "threading", "befund_regeln", "cas_vorlagen", "gemini",
                 "llm_anbieter", "pipeline", "ibl_bausteine", "misheard",
                 "befundfeld", "normalgeruest", "nur_befund",
                 "schreibplatz", "re", "satz_bibliothek", "befund_texte",   # wortlaut-zusammenfassen-n1: reine Textregeln (Sperre unten)
                 "notiz_hermes", "voruntersuchung",   # §14 besprochenes-bauen-n2: Mammo-Gerüst-Prüfzeile erkennen (ohne Netz)
                 "widerspruchssperre",   # kaiscribe-widerspruchssperre-n1: reine Textregeln (Stdlib, siehe unten)
                 "wortlaut_regeln",   # kaiscribe-wortlaut-antippen-n1: reine Textregeln
                 "befund_texte",   # kaiscribe-wortlaut-alle-befunde-n1: reine Textregeln (Stdlib, siehe unten)
                 "nachdiktat", "brust_regeln",   # kaiscribe-nachdiktat-vidierliste-n1: reine Textregeln (Sperre in test_nachdiktat.py)
                 "cas_auftrag"}, bk_imp)   # kaiscribe-nachbefund-n1: offene Leistungen wie die EXE (Prüfung unten)
# kaiscribe-nachbefund-n1: cas_auftrag + nachbefund der Fassung öffnen weder Netz noch Unterprozess
for _m in ("cas_auftrag.py", "nachbefund.py", "seitenregel.py", "misheard.py", "steuersatz.py", "nerven_ort.py", "nerven_karte.py", "nachsatz.py", "brust_regeln.py", "brust_sprache.py"):
    _t = ast.parse((ROOT / "source_code" / _m).read_text(encoding="utf-8"))
    _imp = {a.name.split(".")[0] for n in ast.walk(_t) if isinstance(n, ast.Import) for a in n.names} | \
        {n.module.split(".")[0] for n in ast.walk(_t) if isinstance(n, ast.ImportFrom) and n.module}
    check(f"SPERRE statisch: {_m} ohne Netz/Unterprozess",
          not (_imp & {"socket", "urllib", "http", "requests", "subprocess", "ssl", "ftplib", "smtplib"}), _imp)   # grundgeruest-bau-c §12: Schreibplatz der Fassung (reine Funktionen)   # knie-ganzbein-n1: Gerüst-Teile behalten wie die EXE (nur re + befund_regeln)
# grundgeruest-bau-a: nur_befund (Nur-Befund-Ansicht rg) = reine Funktionen ohne Netz/Unterprozess
nbm = ast.parse((ROOT / "source_code" / "nur_befund.py").read_text(encoding="utf-8"))
nb_imp = {a.name.split(".")[0] for n in ast.walk(nbm) if isinstance(n, ast.Import) for a in n.names} | \
    {n.module.split(".")[0] for n in ast.walk(nbm) if isinstance(n, ast.ImportFrom) and n.module}
check("SPERRE statisch: nur_befund nur Stdlib + Befund-Regeln (ohne Netz)",
      nb_imp <= {"__future__", "contextvars", "difflib", "json", "os", "re", "sys", "datetime", "dataclasses", "typing", "misheard", "befund_regeln",
                 "cas_vorlagen", "normalgeruest", "steuersatz", "nachsatz", "brust_regeln", "nachdiktat",      # nachsatz (kaiscribe-zusatzdiktat-n1): re + cas_vorlagen; steuersatz (kaiscribe-nerven-diagnose-n3): re + cas_vorlagen
                 # kaiscribe-seitenregel-n1: Seiten-Regel (re + cas_vorlagen/normalgeruest/nur_befund, reine Funktionen)
                 "seitenregel",
                 "widerspruchssperre",   # kaiscribe-widerspruchssperre-n1: reine Textregeln (Stdlib, siehe unten)
                 "wortlaut_regeln",   # kaiscribe-wortlaut-antippen-n1: bestätigte Wahl je Diagnose (reine Textregeln)
                 # grundgeruest-bau-b: Senf-Gliederung (kompakt.senf_stand, nur Lesen der übergebenen Ablage) und die
                 # Mammo-Regel (voruntersuchung.mammo_uebernehmen) – beide reine Funktionen ohne Netz/Unterprozess
                 "kompakt", "voruntersuchung",
                 "befund_texte",   # senf-ansage-prueffaelle-n1: Ansagen auflösen (nur Stdlib, siehe unten)
                 # wortlaut-auto-uebernahme-n1: Satz-Bibliothek (Lesen satz_bibliothek.json + Schalter-Datei, ohne Netz)
                 "satz_bibliothek",
                 # kaiscribe-ganzes-diktat-n1: ganzes Diktat → Befund (Prompt bauen, Antwort prüfen; das Netz macht der Aufrufer)
                 "ganzes_diktat",
                 # diagnose-beschreibung-n1: Beschreibungs-Schritt – rein (Prompt bauen, Antwort prüfen), das Netz macht der
                 # Aufrufer (EXE-Weiche bzw. Browser); eigene Sperre direkt darunter
                 "beschreibung",
                 # kaiscribe-nervensono-n1: Nervendiktat §15 – reine Funktionen (nur re/dataclasses/typing)
                 "nervensono",
                 # kaiscribe-nerven-diagnose-n1: Diagnose aus der Beschreibung – reine Textregeln, eigene Sperre unten
                 "nerv_diagnose",
                 # kaiscribe-nerven-diagnose-n2: Aussagen je Seite, gesprochene Selbstkorrektur – reine Textregeln, eigene Sperren unten
                 "nerv_aussagen", "selbstkorrektur",
                 # kaiscribe-nerven-regeln-0101-n1: Ansage nie im Befund, Empfehlung nur ins Ergebnis – reine Textregeln, eigene Sperre unten
                 "diktat_ansage", "ergebnis_ort",
                 # kaiscribe-unsichere-diagnosen-n1: Form der Diagnose im Ergebnis – reine Textregeln, eigene Sperre unten
                 "diagnose_form",
                 # kaiscribe-klassifikation-erkennen-n1: Grad aus der Beschreibung – reine Textregeln, eigene Sperre direkt darunter
                 "klassifikation_erkennen",
                 # kaiscribe-birads-auswahl-n1: Merkmal-Auswahl – reine Textregeln, der Katalog wird übergeben; eigene Sperre unten
                 "birads_auswahl",
                 # kaiscribe-widerspruchssperre-n1: Schlussprüfung – reine Textregeln, liest nur widerspruch_zuordnung.json
                 "widerspruchssperre",
                 # kaiscribe-schluckakt-frei-n1: Satz-Bibliothek Schluckakt – reine Textregeln, liest nur schluckakt_saetze.json
                 "schluckakt", "dataclasses",
                 # kaiscribe-rho-immer-automatisch-n1: Rho-Schlussbefund – Textregeln; Dateien nur in der EXE, eigene Sperre unten
                 "rho_auto"}, nb_imp)
_ram = ast.parse((ROOT / "source_code" / "rho_auto.py").read_text(encoding="utf-8"))
_ra_imp = {a.name.split(".")[0] for n in ast.walk(_ram) if isinstance(n, ast.Import) for a in n.names} | \
    {n.module.split(".")[0] for n in ast.walk(_ram) if isinstance(n, ast.ImportFrom) and n.module}
check("SPERRE statisch: rho_auto nur Stdlib + Befund-Regeln (ohne Netz/Unterprozess)",
      _ra_imp <= {"__future__", "json", "os", "re", "threading", "time", "befund_regeln"}, _ra_imp)
_nhm = ast.parse((ROOT / "source_code" / "notiz_hermes.py").read_text(encoding="utf-8"))
_nh_imp = {a.name.split(".")[0] for n in ast.walk(_nhm) if isinstance(n, ast.Import) for a in n.names} | \
    {n.module.split(".")[0] for n in ast.walk(_nhm) if isinstance(n, ast.ImportFrom) and n.module}
check("SPERRE statisch: notiz_hermes nur Stdlib + Schalter (ohne Netz/Unterprozess)",
      _nh_imp <= {"__future__", "datetime", "difflib", "json", "os", "re", "threading", "uuid", "nur_befund"}, _nh_imp)
_skm = ast.parse((ROOT / "source_code" / "schluckakt.py").read_text(encoding="utf-8"))
_sk_imp = {a.name.split(".")[0] for n in ast.walk(_skm) if isinstance(n, ast.Import) for a in n.names} | \
    {n.module.split(".")[0] for n in ast.walk(_skm) if isinstance(n, ast.ImportFrom) and n.module}
check("SPERRE statisch: schluckakt nur Stdlib (ohne Netz/Unterprozess)",
      _sk_imp <= {"__future__", "functools", "json", "os", "re", "sys"}, _sk_imp)
_wsm = ast.parse((ROOT / "source_code" / "widerspruchssperre.py").read_text(encoding="utf-8"))
_ws_imp = {a.name.split(".")[0] for n in ast.walk(_wsm) if isinstance(n, ast.Import) for a in n.names} | \
    {n.module.split(".")[0] for n in ast.walk(_wsm) if isinstance(n, ast.ImportFrom) and n.module}
check("SPERRE statisch: widerspruchssperre nur Stdlib (ohne Netz/Unterprozess)",
      _ws_imp <= {"__future__", "functools", "json", "os", "re", "sys", "nervensono"}, _ws_imp)
_kem = ast.parse((ROOT / "source_code" / "klassifikation_erkennen.py").read_text(encoding="utf-8"))
_ke_imp = {a.name.split(".")[0] for n in ast.walk(_kem) if isinstance(n, ast.Import) for a in n.names} | \
    {n.module.split(".")[0] for n in ast.walk(_kem) if isinstance(n, ast.ImportFrom) and n.module}
check("SPERRE statisch: klassifikation_erkennen nur Stdlib + Satz-Bibliothek (ohne Netz/Unterprozess/Dateien)",
      _ke_imp <= {"__future__", "contextvars", "re", "dataclasses", "typing", "satz_bibliothek"}, _ke_imp)
_bam = ast.parse((ROOT / "source_code" / "birads_auswahl.py").read_text(encoding="utf-8"))
_ba_imp = {a.name.split(".")[0] for n in ast.walk(_bam) if isinstance(n, ast.Import) for a in n.names} | \
    {n.module.split(".")[0] for n in ast.walk(_bam) if isinstance(n, ast.ImportFrom) and n.module}
check("SPERRE statisch: birads_auswahl nur Stdlib (ohne Netz/Unterprozess/Dateien)", _ba_imp <= {"hashlib", "re", "dataclasses", "contextvars", "brust_sprache"}, _ba_imp)
_nsm = ast.parse((ROOT / "source_code" / "nervensono.py").read_text(encoding="utf-8"))
_ns_imp = {a.name.split(".")[0] for n in ast.walk(_nsm) if isinstance(n, ast.Import) for a in n.names} | \
    {n.module.split(".")[0] for n in ast.walk(_nsm) if isinstance(n, ast.ImportFrom) and n.module}
check("SPERRE statisch: nervensono nur Stdlib (ohne Netz/Unterprozess)",
      _ns_imp <= {"__future__", "re", "contextvars", "dataclasses", "typing", "json", "os", "befund_regeln", "cas_vorlagen", "normalgeruest", "befund_texte", "nerv_aussagen", "nerven_ort", "ganzes_diktat", "nur_befund"}, _ns_imp)
_ndm = ast.parse((ROOT / "source_code" / "nerv_diagnose.py").read_text(encoding="utf-8"))
_nd_imp = {a.name.split(".")[0] for n in ast.walk(_ndm) if isinstance(n, ast.Import) for a in n.names} | \
    {n.module.split(".")[0] for n in ast.walk(_ndm) if isinstance(n, ast.ImportFrom) and n.module}
check("SPERRE statisch: nerv_diagnose nur Stdlib + Textregeln (ohne Netz/Dateien)", _nd_imp <= {"__future__", "re", "befund_texte", "nervensono", "nerv_aussagen", "nerven_karte", "nerven_ort"}, _nd_imp)
for _n2, _darf in (("nerv_aussagen", {"__future__", "re", "befund_texte", "nervensono", "nerv_diagnose", "nerven_karte", "nerven_ort"}), ("selbstkorrektur", {"__future__", "re"}),
                   ("diktat_ansage", {"__future__", "difflib", "re", "nervensono"}), ("ergebnis_ort", {"__future__", "re", "befund_regeln"})):
    _n2m = ast.parse((ROOT / "source_code" / f"{_n2}.py").read_text(encoding="utf-8"))
    _n2_imp = {a.name.split(".")[0] for n in ast.walk(_n2m) if isinstance(n, ast.Import) for a in n.names} | \
        {n.module.split(".")[0] for n in ast.walk(_n2m) if isinstance(n, ast.ImportFrom) and n.module}
    check(f"SPERRE statisch: {_n2} nur Stdlib + Textregeln (ohne Netz/Dateien)", _n2_imp <= _darf, _n2_imp)
_dfm = ast.parse((ROOT / "source_code" / "diagnose_form.py").read_text(encoding="utf-8"))
_df_imp = {a.name.split(".")[0] for n in ast.walk(_dfm) if isinstance(n, ast.Import) for a in n.names} | \
    {n.module.split(".")[0] for n in ast.walk(_dfm) if isinstance(n, ast.ImportFrom) and n.module}
check("SPERRE statisch: diagnose_form nur Stdlib + Textregeln (ohne Netz/Dateien)", _df_imp <= {"__future__", "re", "befund_texte"}, _df_imp)
bsm = ast.parse((ROOT / "source_code" / "beschreibung.py").read_text(encoding="utf-8"))
bs_imp = {a.name.split(".")[0] for n in ast.walk(bsm) if isinstance(n, ast.Import) for a in n.names} | \
    {n.module.split(".")[0] for n in ast.walk(bsm) if isinstance(n, ast.ImportFrom) and n.module}
check("SPERRE statisch: beschreibung ohne Netz (Stdlib + Befund-Regeln)",
      bs_imp <= {"__future__", "hashlib", "json", "os", "re", "sys", "befund_regeln", "normalgeruest", "satz_bibliothek",
                 "nur_befund", "befund_texte"}, bs_imp)
_bt_m = ast.parse((ROOT / "source_code" / "befund_texte.py").read_text(encoding="utf-8"))
_bt_imp = {a.name.split(".")[0] for n in ast.walk(_bt_m) if isinstance(n, ast.Import) for a in n.names} | \
    {n.module.split(".")[0] for n in ast.walk(_bt_m) if isinstance(n, ast.ImportFrom) and n.module}
check("SPERRE statisch: befund_texte nur Stdlib ohne Netz/Dateien", _bt_imp <= {"__future__", "contextvars", "difflib", "re"}, _bt_imp)
sbm = ast.parse((ROOT / "source_code" / "satz_bibliothek.py").read_text(encoding="utf-8"))
sb_imp = {a.name.split(".")[0] for n in ast.walk(sbm) if isinstance(n, ast.Import) for a in n.names} | \
    {n.module.split(".")[0] for n in ast.walk(sbm) if isinstance(n, ast.ImportFrom) and n.module}
check("SPERRE statisch: satz_bibliothek nur Stdlib (ohne Netz/Unterprozess)",
      sb_imp <= {"normalgeruest", "__future__", "json", "os", "re", "sys", "threading", "unicodedata", "datetime", "befund_texte",
                 "contextvars", "klassifikation_erkennen"}, sb_imp)   # Sperre siehe oben
btm = ast.parse((ROOT / "source_code" / "befund_texte.py").read_text(encoding="utf-8"))
bt_imp = {a.name.split(".")[0] for n in ast.walk(btm) if isinstance(n, ast.Import) for a in n.names} | \
    {n.module.split(".")[0] for n in ast.walk(btm) if isinstance(n, ast.ImportFrom) and n.module}
check("SPERRE statisch: befund_texte nur Stdlib (ohne Netz/Dateien)", bt_imp <= {"__future__", "contextvars", "difflib", "re"}, bt_imp)
km = ast.parse((ROOT / "source_code" / "ki_maske.py").read_text(encoding="utf-8"))
km_imp = {a.name for n in ast.walk(km) if isinstance(n, ast.Import) for a in n.names} | \
         {n.module for n in ast.walk(km) if isinstance(n, ast.ImportFrom)}
check("SPERRE statisch: ki_maske nur Stdlib ohne Netz", km_imp <= {"__future__", "re", "unicodedata"}, km_imp)


class CasStub:
    _KOPF = "SET PAGESIZE 0\nWHENEVER SQLERROR CONTINUE\nSET TRANSACTION READ ONLY;\nSELECT '###V###' FROM dual;\n"

    @staticmethod
    def _abschnitt(name, sql):
        return f"PROMPT ###Q {name}###\n{sql.strip()}\nPROMPT ###E {name}###\n"


cas = CasStub
try:
    sys.path.insert(0, os.path.expanduser("~/dev/ris-mods/bruecke"))
    import casdb as cas  # noqa: F811
except Exception:  # noqa: BLE001
    pass
for name, sql in (("Liste", SP.liste_sql(cas, "20261123")), ("Spalten", SP.spalten_sql(cas)),
                  ("Patient", SP.patient_sql(cas, ["12", "13"], "SEX"))):
    check(f"Spiegel: {name}-SQL nur lesend (READ ONLY + ROLLBACK, nur SELECT)",
          "SELECT" in sql and "ROLLBACK" in sql and not SP.VERBOTEN_SQL.search(sql.replace("'", "")), sql[-200:])
for boese in ("UPDATE sysadm.warterow SET status='x'", "DELETE FROM sysadm.letters", "INSERT INTO x VALUES (1)",
              "COMMIT", "MERGE INTO x"):
    try:
        SP.sql_sicher(cas._KOPF + boese + ";\nROLLBACK;\n")
        check(f"Spiegel: „{boese[:20]}…“ abgewiesen", False)
    except ValueError:
        check(f"Spiegel: „{boese[:20]}…“ abgewiesen", True)
check("Spiegel: Patient-SQL nimmt nur Ziffern-IDs", "1; DROP" not in SP.patient_sql(cas, ["1; DROP TABLE x", "7"], "SEX"))
check("Spiegel: Geschlecht-Spalte nur aus Liste", "a.BOESE" not in SP.patient_sql(cas, ["7"], "BOESE"))
with tempfile.TemporaryDirectory() as td_ibl:
    # ordi-setting-n1: die Abholer-Ablage ist JSON (<AccNo>_<modul>.json); .txt zählt nicht mehr
    for n in ("202611230121_frog.txt", "202611230121_frog.json", "202611230122_koala.json", "202611230131_rho.json"):
        pathlib.Path(td_ibl, n).write_text("{}", encoding="utf-8")
    alt_ibl, SP.IBL_ORDNER = SP.IBL_ORDNER, td_ibl
    ib = SP.ibl_module("20261123012")
    SP.IBL_ORDNER = alt_ibl
    check("Spiegel: IB Lab je Accession (<nr><z>_<modul>.json), fremde Nummer nicht", ib == ["FROG", "KOALA"], ib)
check("Spiegel: Alter am Untersuchungstag", SP.alter_am("24.11.1960", "20261123") == 65 and SP.alter_am("23.11.1960", "20261123") == 66)
try:      # CI ohne ris-mods (kein Brücken-Code): Leistungen ohne Brücke, sonst bricht der Lauf hier ab (seit 11.12.2026)
    import leistungen as _lb  # noqa: F401
except ImportError:
    _lb_streng = SP.leistungen_bruecke
    SP.leistungen_bruecke = lambda d, streng=True: _lb_streng(d, streng=False)
an_h, an_a, an_r = SP.fall_bauen({"nr": "20261123012", "rh": "12", "wer": "kp", "rt": "08:10"},
                           {"besuch": {"zuweiser": "Dr. Gruber Franz", "info": "Knieschmerz re. seit 2 Wo, Huber"},
                            "leistungen": [{"untersuchung": True, "text": "Röntgen Kniegelenk re.", "kurz": "RK"}],
                            "vorbefund": {"datum": "2024-03-12", "kurz": "RK", "text": "Frau Huber, Erguss 2024."},
                            "befundtext": "Kniegelenk rechts\nBefund: Erguss bei Frau Huber Maria."},
                           {"name": "Huber", "vorname": "Maria", "geb": "03.04.1958", "sex": "W"}, "20261123")
roh_a = json.dumps(an_a, ensure_ascii=False)
check("Spiegel anonym: kein Name/Zuweiser/Nr/Geburtsdatum", not any(x in roh_a for x in ("Huber", "Maria", "Gruber",
                                                                                         "20261123012", "1958")), roh_a)
check("Spiegel anonym: RH-Pseudonym, Alter, Geschlecht, Leistung", an_a["id"] == "RH12" and an_a["alter"] == 68
      and an_a["geschlecht"] == "w" and an_a["untersuchungen"] == ["Röntgen Kniegelenk re."], an_a)
check("Spiegel haus: Name + Diktatnummer (nur Haus)", an_h["patient"] == "Huber Maria" and an_h["nr"] == "20261123012")
check("Spiegel roh (nur VM, fürs Gerüst): Nummer, Leistungen, Namen nur für die Maske", an_r["nr"] == "20261123012"
      and an_r["leistungen"] and "Huber" in an_r["namen"] and an_r["id"] == "RH12", an_r)

print(f"\nFEHLER: {fails}")
sys.exit(1 if fails else 0)
