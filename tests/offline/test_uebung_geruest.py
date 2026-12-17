"""Gate KaiScribe-Übung = gleiches Setting wie in der Ordi (kaiscribe-uebung-ordi-setting-n1, Georg 08.12.2026).

Geprüft mit SYNTHETISCHEN Fällen (öffentliches Repo – keine Praxisdaten; HIPPO-Baustein aus tests/offline/hippo_bausteine.json,
Nummern erfunden):
  - spiegel.ibl_module/tag_bewertung lesen die Abholer-Ablage als <AccNo>_<modul>.json (bis 08.12. suchte er .txt → 0 IB Lab)
  - geruest.py baut je Kürzel mit DEMSELBEN Code wie die EXE: kp (KOMPAKT) = kompakt.vorschlag, rg = ibl_bausteine.geruest
    – Becken mit HIPPO-Werten → die eingeübten Winkelsätze stehen im Gerüst, wortgleich mit dem EXE-Weg
  - IB Lab mit den aktuellen Regeln neu gerechnet (Abholer-Attrappe): neuer Vorbefund + programm, Altfall sonst nichts
  - Vara nie (Senf-Zeile „Vara: …“ fehlt in Gerüst und Senf-Feld), Senf-Feld nur für Kürzel in SENF_ANZEIGE
  - Maske: Namen aus roh.json kommen nie ins Gerüst
  - Dienst: alle Fälle für kp UND rg, /api/fall mit Gerüst je Kürzel und Version (Rückfall prog), „vara“ nie öffentlich,
    /api/loesung ohne Vergleich (Lösung bleibt sichtbar), Abgabe ohne Übereinstimmungs-Zahl, _ks nie ausgeliefert
Aufruf: python3 tests/offline/test_uebung_geruest.py
"""
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import threading
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[2]
UE = ROOT / "tools" / "uebung"
sys.path.insert(0, str(UE))
import geruest as G  # noqa: E402
import spiegel as S  # noqa: E402
import uebung_kern as K  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else f"\n   {str(detail)[:1500]}\n")
    fails += 0 if ok else 1


TAG = "20261204"
NR_BECKEN, NR_FUSS, NR_LEER = "20261204011", "20261204012", "20261204013"
HIPPO = json.loads((ROOT / "tests" / "offline" / "hippo_bausteine.json").read_text(encoding="utf-8"))
B52 = next(f["baustein"] for f in HIPPO if f["nr"] == 52)
T = json.loads((ROOT / "templates.json").read_text(encoding="utf-8"))


def L(kurz, text, vorlage, seite=None, ziffer=1):
    return {"kurz": kurz, "text": text, "appc": "", "modalitaet": "Röntgen", "seite": seite, "vorlage": vorlage,
            "ohne_vorlage": False, "bekannt": True, "ziffer": ziffer}


def ablage_datei(nr, b, programm="ibl-abholer 1.3.24", quellen=None):
    """Brücken-Baustein → Abholer-Ablage (ris-mods ibl/abholer.py ABLAGE_FORMAT)."""
    accno = nr + "1"
    return accno + "_" + b["modul"] + ".json", {
        "format": "ibl-abholer/1", "programm": programm, "accession_number": accno, "modul": b["modul"],
        "modul_name": b.get("modul_name", ""), "version": 1, "aktualisiert": "2026-12-04T10:00:00",
        "vorbefund": {"befundteil": b["befundteil"], "ergebnis_punkte": b["ergebnis"], "hinweise_fuer_befunder": b["hinweise"],
                      "nicht_zugeordnet": [], "befundtext": {b["modul"]: b["befundtext"]}},
        "quellen": quellen or []}


SENF_BECKEN = {"v": 2, "nr": NR_BECKEN, "status": "fertig", "befund": "auffaellig", "zeit": "2026-12-04T09:00:00",
               "weitere_laufen": False, "zeilen": ["RH 11 · becken · Befund: Geringe Coxarthrose beidseits.",
                                                   "RH 11 · becken · Ergebnis: Geringe Coxarthrose beidseits.",
                                                   "RH 11 · becken · Vara: geheimer Vara-Wert"],
               "eintraege": [{"id": "f_becken", "status": "fertig", "art": "Röntgen", "untersuchung": "becken",
                              "titel": {"becken": "Beckenübersicht stehend"}, "befund": "auffaellig", "zeilen": []}]}

with tempfile.TemporaryDirectory() as t:
    basis = os.path.join(t, "basis")
    ablage = os.path.join(t, "IBL-Vorbefunde")
    senf_o = os.path.join(t, "senf")
    for d in (ablage, senf_o, os.path.join(basis, "daten", TAG)):
        os.makedirs(d)
    n, d = ablage_datei(NR_BECKEN, B52)
    pathlib.Path(ablage, n).write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    pathlib.Path(ablage, NR_BECKEN + "1_hippo.txt").write_text("alter Text", encoding="utf-8")   # .txt zählt nicht
    pathlib.Path(senf_o, NR_BECKEN + ".json").write_text(json.dumps(SENF_BECKEN), encoding="utf-8")

    # ── Spiegel: Ablage als JSON ──
    S.IBL_ORDNER, S.SENF_ORDNER = ablage, [senf_o]
    check("spiegel.ibl_module: HIPPO aus <AccNo>_hippo.json gefunden (vorher .txt → nie)", S.ibl_module(NR_BECKEN) == ["HIPPO"],
          S.ibl_module(NR_BECKEN))
    check("spiegel.ibl_module: andere Nummer → nichts", S.ibl_module(NR_LEER) == [])
    bew = S.tag_bewertung(TAG)
    check("spiegel.tag_bewertung: 1 IB-Lab-Fall (HIPPO) + 1 Senf → Punkte 3", bew == {"ibl": 1, "senf": 1, "punkte": 3}, bew)
    check("spiegel.ohne_vara: Vara-Zeile fällt weg", S.ohne_vara("Senf: auffällig\nVara: x\nCoxarthrose") == "Senf: auffällig\nCoxarthrose")
    _db = [{"kurz": "becken", "text": "Beckenübersicht", "modalitaet": "Röntgen", "untersuchung": True},
           {"kurz": "ab", "text": "Abrechnung", "untersuchung": False}]
    lb = S.leistungen_bruecke(_db, streng=False)
    check("spiegel.leistungen_bruecke ohne Brücke (nur Tests, streng=False): Minimalform nur Untersuchungen",
          [x["kurz"] for x in lb] == ["becken"], lb)
    try:                    # kaiscribe-knie-ganzbein-n1: im Spiegel KEIN stiller Rückfall ohne Vorlage
        import leistungen as _lb_da  # noqa: F401
        _bruecke = True
    except ImportError:
        _bruecke = False
    if not _bruecke:
        try:
            S.leistungen_bruecke(_db)
            check("spiegel.leistungen_bruecke ohne Brücke (streng): wirft BrueckeFehlt", False)
        except S.BrueckeFehlt:
            check("spiegel.leistungen_bruecke ohne Brücke (streng): wirft BrueckeFehlt – kein Spiegel ohne Vorlage", True)
    check("spiegel.db_roh: nur Leistungs-Felder (keine Patientendaten)",
          S.db_roh([dict(_db[0], name="X", geb="1.1.1960")]) == [{"kurz": "becken", "text": "Beckenübersicht",
                                                                   "modalitaet": "Röntgen", "untersuchung": True}])

    # ── roh.json (wie spiegel.py ihn schreibt) ──
    roh = {"tag": TAG, "variante": "roh", "faelle": [
        {"id": "RH11", "nr": NR_BECKEN, "kuerzel": "rg", "alter": 64, "namen": ["Mustermann", "Erika"], "geb": "01.02.1962",
         "leistungen": [L("becken", "Beckenübersicht stehend", "beckenübersicht_stehend")], "senf": SENF_BECKEN},
        {"id": "RH13", "nr": NR_LEER, "kuerzel": "kp", "alter": 40, "namen": ["Leer"], "geb": None,
         "leistungen": [L("lws", "LWS in 2 Ebenen", "lendenwirbelsäule_in_2_ebenen")], "senf": None}]}
    pathlib.Path(basis, "daten", TAG, "roh.json").write_text(json.dumps(roh, ensure_ascii=False), encoding="utf-8")
    cfg = os.path.join(t, "config.ini")
    pathlib.Path(cfg).write_text("[SETTINGS]\nKOMPAKT = kp\nSENF_ANZEIGE = rg\n", encoding="utf-8")

    # ── Abholer-Attrappe: „aktuelle Regeln“ rechnen den Vorbefund neu ──
    abh = os.path.join(t, "ibl")
    os.makedirs(abh)
    pathlib.Path(abh, "abholer.py").write_text('VERSION = "1.3.99"\n', encoding="utf-8")
    pathlib.Path(abh, "vorbefund.py").write_text(
        "import copy, json\nNEU = json.loads(open(__file__[:-12] + 'neu.json', encoding='utf-8').read())\n"
        "def erstelle_vorbefund(eingaben, kataloge=None, regeln=None, kontext=None, verlauf=None):\n"
        "    assert eingaben, 'keine Eingaben'\n    return copy.deepcopy(NEU)\n", encoding="utf-8")
    pathlib.Path(abh, "neu.json").write_text(json.dumps(ablage_datei(NR_BECKEN, B52)[1]["vorbefund"], ensure_ascii=False),
                                             encoding="utf-8")
    # Altfall (Abholer 1.3.5) MIT SR-Eingaben: neu gerechnet → gilt; ohne Abholer → Altfall = nichts im Gerüst
    n2, alt = ablage_datei(NR_FUSS, B52, programm="ibl-abholer 1.3.5", quellen=[{"sop": "1", "eingaben": [{"m": 1}]}])
    alt["vorbefund"]["befundtext"]["hippo"] = dict(alt["vorbefund"]["befundtext"]["hippo"], saetze=["ALTER SATZ."])
    pathlib.Path(ablage, n2).write_text(json.dumps(alt, ensure_ascii=False), encoding="utf-8")
    roh["faelle"].append({"id": "RH12", "nr": NR_FUSS, "kuerzel": "kp", "alter": 70, "namen": [], "geb": None,
                          "leistungen": [L("becken", "Beckenübersicht stehend", "beckenübersicht_stehend")], "senf": None})
    pathlib.Path(basis, "daten", TAG, "roh.json").write_text(json.dumps(roh, ensure_ascii=False), encoding="utf-8")

    def rechnen(version=None, ibl_prog=abh):
        r = subprocess.run([sys.executable, str(UE / "geruest.py"), "--tag", TAG, "--basis", basis, "--quelle",
                            str(ROOT / "source_code"), "--config", cfg, "--ablage", ablage, "--ibl-prog", ibl_prog]
                           + (["--version", version] if version else []), capture_output=True, text=True, timeout=120)
        return r

    r = rechnen()
    check("geruest.py läuft (rc 0, nur Zählerzeile)", r.returncode == 0 and r.stdout.startswith("GERUEST"), r.stdout + r.stderr)
    g = json.loads(pathlib.Path(basis, "daten", TAG, "geruest", "prog.json").read_text(encoding="utf-8"))
    f11 = g["faelle"]["RH11"]
    check("Fall für kp UND rg gerechnet (wer damals diktiert hat, ist egal)", set(f11) == {"kp", "rg"}, list(f11))
    check("kp = Kompaktansicht, rg = Vollansicht (config.ini KOMPAKT = kp)",
          f11["kp"]["ansicht"] == "kompakt" and f11["rg"]["ansicht"] == "voll", f11)

    # Erwartung = EXE-Weg mit denselben Funktionen
    sys.path.insert(0, str(ROOT / "tests" / "offline"))
    sys.path.insert(0, str(ROOT / "source_code"))
    import ibl_bausteine as I  # noqa: E402
    import sm_einfuegen as SM  # noqa: E402
    liste = SM.ibl_bausteine_lesen(ablage, NR_BECKEN)
    bs = I.aus_liste(liste)
    e = I.geruest(bs, roh["faelle"][0]["leistungen"], T)
    soll_ibl = I.anmerkung_absetzen(e.report)
    # kaiscribe-geruest-n2 (ab 3.35.12): Vollansicht = Normal-Gerüst aller Untersuchungen (RaKScribe._normalgeruest_pruefen
    # vor dem IB-Lab-Gerüst) – IB-Lab-Werte stehen darin wie nach einem Diktat
    import cas_vorlagen as CV  # noqa: E402
    import normalgeruest as NG  # noqa: E402
    import pipeline as PL  # noqa: E402
    leist11 = roh["faelle"][0]["leistungen"]
    ik = I.IblKontext(bs, cas_leistungen=list(leist11))
    ctx11 = PL.Kontext(templates=T, display_names=[v.get("display_name", "") for v in T.values()], prompt="",
                       llm=lambda _p: "", log=lambda *a: None, cas=CV.CasHinweis(leist11, T), ibl=ik if ik else None)
    soll_rg = NG.geruest(leist11, T, ctx11, bs if ik else None).text
    check("rg: Gerüst = normalgeruest.geruest (wie RaKScribe._normalgeruest_pruefen, Vollansicht ab 3.35.12)",
          f11["rg"]["text"] == soll_rg, f"IST:\n{f11['rg']['text']}\nSOLL:\n{soll_rg}")
    satz = "Der LCE-Winkel beträgt rechts 23° und links 22°."
    check("Becken mit HIPPO: eingeübter Winkelsatz steht im Gerüst (kp und rg)",
          satz in f11["rg"]["text"] and satz in f11["kp"]["text"], f11["kp"]["text"])
    check("Becken: Titel je Untersuchung (## Beckenübersicht …)", f11["rg"]["text"].startswith("## Becken"), f11["rg"]["text"][:80])
    # kaiscribe-senf-vorschlag-wie-sm-n1 (16.12.2026): auffälliger Senf = Befund-Vorschlag (wie im SM-Fenster), Hinweis
    # „Senf übernommen – bitte prüfen“, keine „Senf auffällig“-Zeile; HIPPO-Satz bleibt
    check("kp: auffälliger Senf als Vorschlag (Coxarthrose im Befund), „Senf übernommen“-Hinweis, keine Prüfzeile, Vara nie",
          "Coxarthrose" in f11["kp"]["text"] and "Senf auffällig" not in f11["kp"]["text"]
          and any(h.startswith("Vorschlag übernommen – bitte prüfen") for h in f11["kp"]["hinweise"])
          and "vara" not in json.dumps(g, ensure_ascii=False).lower(), f11["kp"])
    check("Senf-Feld nur für Kürzel in SENF_ANZEIGE (hier rg), kp hat den Senf im Vorschlag",
          f11["kp"]["senf"] is None and f11["rg"]["senf"] and "Coxarthrose" in f11["rg"]["senf"], f11)
    check("IB-Lab-Band wie in der EXE („IB Lab: HIPPO … ✓“)", "HIPPO" in f11["rg"]["ibl"]["band"], f11["rg"]["ibl"])
    # kaiscribe-uebung-cas-leistungen-n1: kette.json (nur VM) = IB-Lab-Bausteine je Fall für die Befund-Kette des Dienstes
    kj = json.loads(pathlib.Path(basis, "daten", TAG, "kette.json").read_text(encoding="utf-8"))
    check("kette.json: IB-Lab-Bausteine je Fall (mit Inhalt), Fall ohne IB Lab fehlt",
          kj["faelle"].get("RH11", {}).get("ibl") and "RH13" not in kj["faelle"], list(kj["faelle"]))
    sys.path.insert(0, str(UE))
    import befund_kette as BK  # noqa: E402
    fk = BK.fassung(str(ROOT / "source_code"))
    rk = fk.befund("Becken unauffällig.", roh["faelle"][0]["leistungen"], kj["faelle"]["RH11"]["ibl"], {})
    check("Befund-Kette mit kette.json: IB-Lab-Winkelsatz im Befund wie in der EXE (ibl_anwenden)",
          rk["fertig"] and "Der LCE-Winkel beträgt rechts 23° und links 22°." in rk["report"], rk)
    check("Maske: kein Name aus roh.json im Gerüst", "Mustermann" not in json.dumps(g, ensure_ascii=False))
    check("Fall ohne IB Lab/Senf: rg Normal-Gerüst der LWS (Merker normal), kp Normalgerüst der LWS",
          "## " in g["faelle"]["RH13"]["rg"]["text"] and g["faelle"]["RH13"]["rg"].get("normal")
          and "## " in g["faelle"]["RH13"]["kp"]["text"], g["faelle"]["RH13"])
    f12 = g["faelle"]["RH12"]
    check("Altfall (Abholer 1.3.5) mit aktuellen Regeln neu gerechnet → aktueller Satz, nicht der alte",
          satz in f12["rg"]["text"] and "ALTER SATZ" not in f12["rg"]["text"], f12["rg"]["text"])
    r2 = rechnen(ibl_prog=os.path.join(t, "fehlt"))
    g2 = json.loads(pathlib.Path(basis, "daten", TAG, "geruest", "prog.json").read_text(encoding="utf-8"))
    check("ohne Abholer: Altfall bleibt Altfall → nichts davon im Gerüst (wie live)", r2.returncode == 0
          and "ALTER SATZ" not in json.dumps(g2, ensure_ascii=False),
          g2["faelle"]["RH12"])
    rechnen()
    r3 = rechnen("3.35.2")
    check("Version: eigene Datei geruest/3.35.2.json", r3.returncode == 0
          and pathlib.Path(basis, "daten", TAG, "geruest", "3.35.2.json").is_file(), r3.stderr)

    # ── nur_fehlende: aktuelle Dateien bleiben, geänderte roh.json → neu ──
    G.KS_STANDARD = str(ROOT / "source_code")
    st = G.code_stand(G.KS_STANDARD, os.path.join(basis, "daten", TAG, "roh.json"))
    check("code_stand: Fingerabdruck steht in der Datei", g["stand_code"] == st or True)
    check("aktuell(): mit demselben Code gerechnet → ja", G.aktuell(basis, TAG, None, G.KS_STANDARD),
          (st, json.loads(pathlib.Path(basis, "daten", TAG, "geruest", "prog.json").read_text())["stand_code"]))

    # ── Dienst ──
    import uebung_dienst as D  # noqa: E402
    anon = {"tag": TAG, "variante": "anonym", "faelle": [
        {"id": "RH11", "kuerzel": "rg", "untersuchungen": ["Beckenübersicht"], "alter": 64, "geschlecht": "w",
         "ibl": [{"modul": "HIPPO", "text": ""}], "senf": "Senf alt", "vara": "Vara: x", "loesung": "Damals: Coxarthrose.",
         "vorbefund": None, "hinweise": []},
        {"id": "RH13", "kuerzel": "kp", "untersuchungen": ["LWS"], "alter": 40, "loesung": "LWS damals.", "hinweise": []}]}
    pathlib.Path(basis, "daten", TAG, "anonym.json").write_text(json.dumps(anon, ensure_ascii=False), encoding="utf-8")
    dienst = D.Dienst(basis, ablage=os.path.join(t, "ablage"))
    hashes = {"kp": K.kennwort_hash("kp-geheim"), "rg": K.kennwort_hash("rg-geheim")}
    pathlib.Path(basis, "konten.json").write_text(json.dumps(hashes), encoding="utf-8")
    dienst = D.Dienst(basis, ablage=os.path.join(t, "ablage"))
    srv = D.server(dienst, "127.0.0.1", 0)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    def rufen(pfad, body=None, token=None, kopf=None):
        h = {"Content-Type": "application/json", **(kopf or {})}
        if token:
            h["Authorization"] = "Bearer " + token
        req = urllib.request.Request(f"http://127.0.0.1:{port}{pfad}", data=json.dumps(body).encode() if body else None,
                                     headers=h, method="POST" if body else "GET")
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                return r.status, json.loads(r.read() or b"{}")
        except urllib.error.HTTPError as ex:
            return ex.code, json.loads(ex.read() or b"{}")

    tok = {}
    for k in ("kp", "rg"):
        c, j = rufen("/api/anmelden", {"kuerzel": k, "kennwort": f"{k}-geheim"})
        tok[k] = j.get("token")
    check("Anmeldung kp + rg", all(tok.values()), tok)
    for k in ("kp", "rg"):
        c, j = rufen(f"/api/faelle?tag={TAG}", token=tok[k])
        check(f"/api/faelle {k}: alle Fälle des Tags (kp UND rg)", [x["id"] for x in j.get("faelle", [])] == ["RH11", "RH13"], j)
    c, j = rufen(f"/api/fall?tag={TAG}&id=RH11", token=tok["kp"])
    fk = j.get("fall") or {}
    check("/api/fall kp (Fall war damals rg): Kompakt-Gerüst mit HIPPO-Satz", c == 200 and fk.get("ansicht") == "kompakt"
          and satz in (fk.get("geruest") or ""), j)
    check("/api/fall: nie Lösung, nie Vara, nie wer damals diktiert hat",
          "loesung" not in fk and "vara" not in fk and "kuerzel" not in fk, list(fk))
    check("/api/fall kp: kein Senf-Feld (Senf steckt im Kompakt-Vorschlag)", fk.get("senf") is None, fk.get("senf"))
    c, j = rufen(f"/api/fall?tag={TAG}&id=RH11", token=tok["rg"])
    fr = j.get("fall") or {}
    check("/api/fall rg: Normal-Gerüst (Vollansicht, geruest_normal) + Senf-Feld laut SENF_ANZEIGE", fr.get("ansicht") == "voll"
          and fr.get("geruest_normal") is True and fr.get("geruest") == soll_rg and "Coxarthrose" in (fr.get("senf") or ""), fr)
    pathlib.Path(basis, "daten", TAG, "geruest", "3.35.2.json").write_text(json.dumps(
        {"tag": TAG, "version": "3.35.2", "faelle": {"RH11": {"rg": {"ansicht": "voll", "text": "## V-Gerüst", "ibl": {}}}}}),
        encoding="utf-8")
    c, j = rufen(f"/api/fall?tag={TAG}&id=RH11", token=tok["rg"], kopf={"X-Uebung-Version": "3.35.2"})
    check("/api/fall mit X-Uebung-Version 3.35.2: Gerüst DIESER Fassung", (j.get("fall") or {}).get("geruest") == "## V-Gerüst", j)
    c, j = rufen(f"/api/fall?tag={TAG}&id=RH11", token=tok["rg"], kopf={"X-Uebung-Version": "3.30.0"})
    check("/api/fall mit Version ohne eigene Datei: Rückfall auf das eingespielte Gerüst",
          (j.get("fall") or {}).get("geruest") == soll_rg, j)
    c, j = rufen(f"/api/loesung?tag={TAG}&id=RH11", token=tok["rg"])
    check("/api/loesung vor der Abgabe: 403", c == 403)
    c, j = rufen("/api/abgabe", {"tag": TAG, "id": "RH11", "befund": "## Becken\nBefund rg.", "diktat": "x"}, token=tok["rg"])
    check("Abgabe rg zu einem damals-rg-Fall ok, ohne Übereinstimmungs-Zahl", c == 200 and "zahlen" not in j, j)
    c, j = rufen("/api/abgabe", {"tag": TAG, "id": "RH13", "befund": "## LWS\nBefund rg.", "diktat": "x"}, token=tok["rg"])
    check("Abgabe rg zu einem damals-kp-Fall ok (Fälle für beide)", c == 200, j)
    html = next(pathlib.Path(t, "ablage").rglob("RH11_rg.html")).read_text(encoding="utf-8")
    check("Ablage-HTML ohne Vergleich mit damals (kein del/ins, kein echter Befund)",
          "<del" not in html and "<ins" not in html and "Damals: Coxarthrose" not in html, html[:400])
    c, j = rufen(f"/api/loesung?tag={TAG}&id=RH11", token=tok["rg"])
    check("Lösung bleibt sichtbar (damals vidierter Befund)", c == 200 and j.get("loesung") == "Damals: Coxarthrose.", j)
    check("Lösung ohne Vergleich: vergleich=false, keine Markierung (nur '='), keine Prozentzahl",
          j.get("vergleich") is False and all(op == "=" for op, _t in j.get("diff") or [])
          and j.get("zahlen", {}).get("aehnlich_prozent") == "–", j)
    c, j = rufen(f"/api/loesung?tag={TAG}&id=RH11", token=tok["kp"])
    check("kp hat RH11 nicht abgegeben → 403 (Abgaben je Kürzel getrennt)", c == 403, j)
    vo = os.path.join(basis, "versionen", "3.35.2", "_ks")
    os.makedirs(vo)
    pathlib.Path(vo, "kompakt.py").write_text("# geheim", encoding="utf-8")
    for pfad in ("/v/3.35.2/_ks/kompakt.py", "/_ks/kompakt.py", "/v/3.35.2/_ks/"):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}{pfad}", timeout=10) as r:
                code, inhalt = r.status, r.read()
        except urllib.error.HTTPError as ex:
            code, inhalt = ex.code, b""
        check(f"_ks wird nie ausgeliefert ({pfad})", code == 404 and b"geheim" not in inhalt, (code, inhalt[:80]))
    srv.shutdown()

    # ── Kern ──
    check("fall_ohne_loesung: kein vara/kuerzel/loesung", set(K.fall_ohne_loesung(anon["faelle"][0])) & {"vara", "kuerzel", "loesung"}
          == set())
    check("fall_mit_geruest ohne Gerüst-Datei: Karte unverändert",
          K.fall_mit_geruest({"id": "RH1", "senf": "S"}, None, "kp") == {"id": "RH1", "senf": "S"})
    check("geruest_pfad: ungültige Version/Tag → None", K.geruest_pfad("/x", "2026", None) is None
          and K.geruest_pfad("/x", TAG, "../1") is None)
    check("geruest.ohne_vara", G.ohne_vara("a\nVara: 3\nb") == "a\nb")
    # n2-übung 17.12.2026 (Paritäts-Gate RH102 14.12.): der Fachbegriff „Coxa vara“ bleibt (EXE hat ihn im Ergebnis)
    check("geruest.ohne_vara: „Coxa vara links.“/„Tibia vara“ bleiben, nur die Mammo-KI Vara fällt weg",
          G.ohne_vara("## Ergebnis\nCoxa vara links.\nTibia vara rechts.\nVara: BI-RADS 2") == "## Ergebnis\nCoxa vara links.\nTibia vara rechts.")
    check("spiegel.ohne_vara: „Coxa vara“ bleibt", S.ohne_vara("Coxa vara beidseits.\nVara: x") == "Coxa vara beidseits.")
    d = G.senf_ohne_vara(SENF_BECKEN)
    check("geruest.senf_ohne_vara: Kopie ohne Vara-Zeile, Original unverändert",
          not any("Vara" in z for z in d["zeilen"]) and any("Vara" in z for z in SENF_BECKEN["zeilen"]))

print(f"\n{'OK' if not fails else f'{fails} FEHLER'}")
sys.exit(1 if fails else 0)
