"""Gate kaiscribe-notiz-hermes-n1 (Georg Riegler 01.01.2027 „ja beides so bauen.“): „Notiz an Hermes: …“ beim Diktieren.

 E  Erkennung am Satzanfang samt verhörter Formen; Gegenproben: im Zweifel bleibt der Satz im Befund, mit Hinweis
 B  Befund mit Notiz = Befund ohne Notiz, Zeichen für Zeichen (ganze Kette, Übung und Ordi-Sitzung); kp wie vorher
 A  Ablage: Felder, Ort, atomar, lokal puffern, nachreichen, „doch in den Befund“ ersetzt dieselbe Datei
 D  Übungsdienst: trennen, ablegen, Live-Vorschau, kp aus
 W  Browser: Puffer und Nachreichen (web_app/src/notizHermes.ts, braucht node)
Erfundene Texte, keine Patientendaten.  Aufruf: python3 tests/offline/test_notiz_hermes.py"""
import datetime as dt
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import threading
import urllib.error
import urllib.request

import zd_hilfe as H

sys.path[:0] = [str(H.ROOT / "source_code"), str(H.ROOT / "tools/uebung")]
import nb_sitzung as NBS  # noqa: E402
import notiz_hermes as nh  # noqa: E402
import uebung_dienst as D  # noqa: E402

check = H.Pruefer()
ARTHROSE = "Mäßige Gonarthrose."

# ── E Erkennung: (Diktat, Befundteil, Notizen) ──
SICHER = [
    ("Notiz an Hermes: Bitte den Satz zum Meniskus kürzer.", "", ["Bitte den Satz zum Meniskus kürzer."]),
    ("Notiz an Hermes Doppelpunkt Bitte kürzer.", "", ["Bitte kürzer."]),
    ("Notiz an Hermes bitte kürzer.", "", ["bitte kürzer."]),
    ("Notiz an Hermi, bitte kürzer.", "", ["bitte kürzer."]),
    ("Notiz an Hermann: Bitte kürzer.", "", ["Bitte kürzer."]),
    ("Notiz an Herrmann: Bitte kürzer.", "", ["Bitte kürzer."]),
    ("notiz an hermes bitte kürzer", "", ["bitte kürzer"]),
    (ARTHROSE + " Notiz an Hermes: Das fehlt in der Liste. Es gehört dazu.", ARTHROSE, ["Das fehlt in der Liste. Es gehört dazu."]),
    (ARTHROSE + " Notiz an Hermes: Bitte kürzer. Notiz Ende. Kein Gelenkerguss.", ARTHROSE + " Kein Gelenkerguss.", ["Bitte kürzer."]),
    ("Notiz an Hermes: Eins. Notiz Ende. Kein Gelenkerguss. Notiz an Hermes: Zwei.", "Kein Gelenkerguss.", ["Eins.", "Zwei."]),
]
for t, rest, notizen in SICHER:
    e = nh.trennen(t)
    check(f"E sicher: {t}", e["rest"] == rest and e["notizen"] == notizen and not e["hinweise"], e)
e = nh.trennen(ARTHROSE + " Notiz an Hermes.")
check("E Auslöser ohne Text: nichts gespeichert, Befund bleibt", e["rest"] == ARTHROSE and e["leer"] and not e["notizen"], e)
UNSICHER = ["Notiz an Hermelin: Kein Gelenkerguss.", "Notiz an Hermine: Kein Gelenkerguss.", "An Hermes: Kein Gelenkerguss.",
            "Mäßige Gonarthrose Notiz an Hermes kein Gelenkerguss."]
for t in UNSICHER:
    e = nh.trennen(t)
    b = H.rechne("knie", [e["rest"]])["text"]
    check(f"E nicht sicher → bleibt im Befund mit Hinweis: {t}", not e["notizen"] and e["hinweise"] and "elenkerguss" in e["rest"]
          and "elenkerguss" in b, (e, b))
for t in ("Notiz: Bitte Voraufnahmen holen.", "Notiz an das Sekretariat: Bitte anrufen.", "Notiz an Herrn Huber: Bitte anrufen.",
          ARTHROSE + "  Kein Gelenkerguss.", "", "Hernie ohne Einklemmung.", "Korrigiere hochgradig."):
    e = nh.trennen(t)
    check(f"E unberührt, zeichengleich: {t!r}", e == {"rest": t, "notizen": [], "hinweise": [], "leer": False}, e)
for t, rest in (("Notiz an", ""), (ARTHROSE + " Notiz an Her", ARTHROSE), (ARTHROSE + " Notiz an Hermes: bitte", ARTHROSE)):
    check(f"E Live-Vorschau zeigt die angefangene Notiz nicht: {t}", nh.trennen(t, vorlaeufig=True)["rest"].strip() == rest, nh.trennen(t, vorlaeufig=True))

# ── B Befund gleich ──
FAELLE = [("knie", ARTHROSE), ("thorax", "Kleiner Pleuraerguss links."), ("schulter", "Geringe Omarthrose."), ("abdomen", "Cholezystolithiasis."),
          ("medianus", "Karpaltunnelsyndrom.")]
NOTIZ = " Notiz an Hermes: Bitte hochgradige Arthrose mit Erguss rechts nie so schreiben."


def sitzung(fall, k):
    return NBS.Sitzung("", H.F.templates, leistungen=[dict(x) for x in H.FALL[fall]], kuerzel=k)


for fall, t in FAELLE:
    ohne, mit = H.rechne(fall, [t])["text"], H.rechne(fall, [nh.trennen(t + NOTIZ)["rest"]])["text"]
    check(f"B {fall}: mit Notiz = ohne Notiz", ohne == mit and "Hermes" not in mit, mit)
    s = sitzung(fall, "rg")
    e = s.hermes_trennen(t + NOTIZ)
    check(f"B {fall}: Ordi-Sitzung rg trennt gleich wie die Übung", e == nh.trennen(t + NOTIZ), e)
    k = sitzung(fall, "kp")
    check(f"B {fall}: kp – Diktat kommt zeichengleich durch", k.hermes_trennen(t + NOTIZ)["rest"] == t + NOTIZ and not k.hermes_trennen(t + NOTIZ)["notizen"])
check("B Schalter: rg Übung + Ordi, kp nirgends", nh.an("rg", uebung="rg") and not nh.an("kp", uebung="kp") and not nh.an("kp"))
check("B Rückweg-Datei je Funktion kennt die Notiz", nh.SCHALTER in NBS.FUNKTIONEN)
z = NBS.unten(None, hermes=[{"id": "a1", "text": "Bitte kürzer."}], hermes_hinweise=["Hinweis"])
check("B Anzeige neben dem Befund, mit Knopf", z[0]["typ"] == "hermes" and z[0]["teile"][0] == "Notiz gespeichert: Bitte kürzer."
      and z[0]["teile"][1]["text"] == "doch in den Befund" and z[1]["teile"] == ["Hinweis"], z)
check("B ohne Notiz ist die Leiste wie vorher", NBS.unten(None) == [])

# ── A Ablage ──
with tempfile.TemporaryDirectory() as td:
    td = pathlib.Path(td)
    x, puffer = td / "x", td / "puffer"
    jetzt = dt.datetime(2099, 12, 13, 9, 8, 7)
    e = nh.eintrag("Bitte kürzer.", "RG", "ordi", "123", "## Knie\n\nBefund.", ["Knie re."], "9.9.9", "PC1", jetzt=jetzt, id_="abc123def456")
    check("A Felder", e == {"schema": 1, "id": "abc123def456", "zeit": "2099-12-13T09:08:07", "kuerzel": "rg", "ort": "ordi", "rechner": "PC1",
                            "version": "9.9.9", "fall": "123", "untersuchung": ["Knie re."], "notiz": "Bitte kürzer.",
                            "befund": "## Knie\n\nBefund.", "zurueckgeholt": None}, e)
    nh.puffern(str(puffer), e)
    check("A Netz weg: bleibt lokal", nh.nachreichen(str(puffer), str(x), lambda _o: False) == (0, 1) and nh.offen(str(puffer)) and not x.exists())
    check("A Netz da: nachgereicht, Puffer leer", nh.nachreichen(str(puffer), str(x), lambda _o: True) == (1, 0) and not nh.offen(str(puffer)))
    check("A Ort <Tag>/<HHMMSS>_<kürzel>_<id>.json", (x / "2099-12-13" / "090807_rg_abc123def456.json").is_file(), list(x.rglob("*")))
    nh.schreiben(str(x), dict(e, zurueckgeholt="2099-12-13T09:09:00"))
    l = nh.lesen(str(x), "2099-12-13")
    check("A „doch in den Befund“ ersetzt dieselbe Datei", len(l) == 1 and l[0]["zurueckgeholt"], l)
    (x / "2099-12-13" / "kaputt.json").write_text("{")
    check("A Lesen: kaputte Datei überspringen, leerer Tag", len(nh.lesen(str(x), "2099-12-13")) == 1 and nh.lesen(str(x), "2099-12-14") == [])
    check("A Kennung kann nicht aus dem Ordner führen", nh.datei(dict(e, id="../../weg", kuerzel="r/g")) == "2099-12-13/090807_rg_weg.json", nh.datei(dict(e, id="../../weg")))

    # ── D Übungsdienst ──
    import nachdiktat_beispiele as NB  # noqa: E402
    import uebung_kern as K  # noqa: E402
    basis = td / "basis"
    basis.mkdir()
    (basis / "konten.json").write_text(json.dumps({"rg": K.kennwort_hash("x-1"), "kp": K.kennwort_hash("x-2")}))
    TAG = "20991213"
    fid = list(NB.bauen(str(basis), TAG))[0]
    d = D.Dienst(str(basis), ablage=str(td / "a"))
    d.ks_prog = str(H.ROOT / "source_code")
    fall = d.fall(TAG, "echt", fid, "rg") or d.fall(TAG, "anonym", fid, "rg")
    r = d.hermes(TAG, fall, "rg", {"aktion": "trennen", "text": ARTHROSE + NOTIZ}, None)
    check("D trennen", r["an"] and r["rest"] == ARTHROSE and len(r["notizen"]) == 1 and r["notizen"][0]["id"], r)
    r2 = d.hermes(TAG, fall, "kp", {"aktion": "trennen", "text": ARTHROSE + NOTIZ}, None)
    check("D kp: nichts getrennt", r2 == {"an": False, "rest": ARTHROSE + NOTIZ, "notizen": [], "hinweise": [], "leer": False}, r2)
    n = r["notizen"][0]
    check("D ablegen", d.hermes(TAG, fall, "rg", {"aktion": "ablegen", "notiz_id": n["id"], "zeit": n["zeit"], "text": n["text"], "befund": "## Knie"}, None) == {"ok": True})
    l = nh.lesen(str(basis / "notizen_hermes"), n["zeit"][:10])
    check("D Datei im Übungsordner mit Fall, Falltag, Untersuchung, Befund", len(l) == 1 and l[0]["ort"] == "uebung" and l[0]["fall"] == fid
          and l[0]["falltag"] == TAG and l[0]["befund"] == "## Knie" and l[0]["untersuchung"] and l[0]["zeit"] == n["zeit"], l)
    d.hermes(TAG, fall, "rg", {"aktion": "ablegen", "notiz_id": n["id"], "zeit": n["zeit"], "text": n["text"], "befund": "## Knie", "zurueckgeholt": True}, None)
    l = nh.lesen(str(basis / "notizen_hermes"), n["zeit"][:10])
    check("D doch in den Befund: dieselbe Datei, vermerkt", len(l) == 1 and l[0]["zurueckgeholt"], l)
    check("D kp legt nichts ab", d.hermes(TAG, fall, "kp", {"aktion": "ablegen", "notiz_id": "abcdef123456", "text": "x"}, None) is None)
    ev = [{"art": "diktat", "text": "Kein Gelenkerguss."}, {"art": "diktat", "text": ARTHROSE + NOTIZ}]
    check("D Vorschau ohne Notiz", d.hermes_vorschau(ev, None, "rg") == [ev[0], dict(ev[1], text=ARTHROSE)], d.hermes_vorschau(ev, None, "rg"))
    check("D Vorschau: reine Notiz = kein Ereignis", d.hermes_vorschau([ev[0], {"art": "diktat", "text": NOTIZ}], None, "rg") == [ev[0]])
    check("D Vorschau kp unverändert", d.hermes_vorschau(ev, None, "kp") == ev)

    srv = D.server(d, "127.0.0.1", 0)
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    def post(pfad, body, token=""):
        r = urllib.request.Request(f"http://127.0.0.1:{srv.server_address[1]}{pfad}", data=json.dumps(body).encode(), method="POST",
                                   headers={"Content-Type": "application/json", **({"Authorization": "Bearer " + token} if token else {})})
        try:
            with urllib.request.urlopen(r, timeout=60) as h:
                return json.loads(h.read())
        except urllib.error.HTTPError as x:
            return {"_code": x.code}
    rg, kp = (post("/api/anmelden", {"kuerzel": k, "kennwort": w})["token"] for k, w in (("rg", "x-1"), ("kp", "x-2")))
    wo = {"tag": TAG, "id": fid}
    r = post("/api/notiz", dict(wo, aktion="trennen", text="Notiz an Hermes: Bitte kürzer."), rg)
    check("D Anfrage trennen: reine Notiz", r.get("rest") == "" and r["notizen"][0]["text"] == "Bitte kürzer.", r)
    n = r["notizen"][0]
    ab = dict(wo, aktion="ablegen", notiz_id=n["id"], zeit=n["zeit"], text=n["text"], befund="B")
    check("D Anfrage ablegen", post("/api/notiz", ab, rg) == {"ok": True})
    check("D Anfrage: ohne Anmeldung, falsche Kennung, kp abgelehnt", [post("/api/notiz", b, t).get("_code") for b, t in (
        (ab, ""), (dict(ab, notiz_id="../x"), rg), (dict(ab, text=" "), rg), (dict(ab, aktion="x"), rg), (ab, kp))] == [401, 400, 400, 400, 409])
    q = [post("/api/nurbefund", dict(wo, ereignisse=[{"art": "diktat", "text": "Kein Gelenkerguss." + x}], **v), rg).get("text")
         for x, v in (("", {}), (NOTIZ, {"vorschau": True}))]
    check("D Anfrage Live-Vorschau: Befund ohne die Notiz", q[0] and q[0] == q[1], q)
    srv.shutdown()

# ── W Browser-Puffer ──
if shutil.which("node"):
    js = """
import { puffern, pufferLesen, nachreichen, hermesAn, hermesVerdacht, notfall } from './web_app/src/notizHermes.ts';
const m = {}; const s = { getItem: k => m[k] ?? null, setItem: (k, v) => { m[k] = v; } };
const e = (id, k = 'rg') => ({ id, zeit: '', text: 't', tag: 'x', fall: 'f', befund: 'b', kuerzel: k });
const aus = [];
puffern(s, e('a')); puffern(s, e('b')); puffern(s, e('c', 'xx'));
aus.push(await nachreichen(s, 'rg', async () => { throw new Error('weg'); }) === 3);
const ges = [];
aus.push(await nachreichen(s, 'rg', async x => { ges.push(x.id); if (x.id === 'a' && !x.zurueckgeholt) puffern(s, { ...e('a'), zurueckgeholt: true }); }) === 2);
aus.push(ges.join() === 'a,b' && pufferLesen(s).some(x => x.id === 'a' && x.zurueckgeholt));
aus.push(await nachreichen(s, 'rg', async () => 0) === 1 && pufferLesen(s)[0].id === 'c');
aus.push(hermesAn('rg') && !hermesAn('kp') && !hermesAn(''));
aus.push(hermesVerdacht('Notiz an') && !hermesVerdacht('Mäßige Gonarthrose.'));
aus.push(/^[0-9a-z]{6,32}$/.test(notfall('x').id) && /^\\d{4}-\\d\\d-\\d\\dT\\d\\d:\\d\\d:\\d\\d$/.test(notfall('x').zeit));
console.log(JSON.stringify(aus));
"""
    p = subprocess.run(["node", "--input-type=module", "-e", js], cwd=H.ROOT, capture_output=True, text=True, timeout=60)
    check("W Puffer: Dienst weg → bleibt, nachreichen, Vermerk während des Sendens bleibt, fremdes Kürzel bleibt liegen", p.stdout.strip() == json.dumps([True] * 7).replace(" ", ""), p.stdout + p.stderr[-800:])
check.ende()
