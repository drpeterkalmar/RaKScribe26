"""kaiscribe-knie-ganzbein-n1 (Georg 11.12.2026, Übung 09.12. RH57): Paritäts-Gate Ordi-Kette ↔ Übungs-Kette.

Georg: „Kaiscribe Rh 57 9.12. ich diktier das kniegelenk. Keine Überschrift anstattdessen ganzbeinaufnahme oben als
überschrift …“ – „ES MUSS SO EINE UMGEBUNG WIE IN DER ORDINATION SEIN!!“

SYNTHETISCH (öffentliches Repo, keine Praxisdaten; Nummern erfunden). Geprüft:
  - RH57-ähnlich (Knie rechts mit Patella axial + Ganzbein, IB Lab LAMA): Ordi-Kette (Brücke frisch, Auftrag über
    cas_auftrag.Kanal, Kontext wie RaKScribe._pipeline_kontext) == Übungs-Kette (Dienst.befund mit roh/kette/haus);
    Abschnitte „Kniegelenk rechts in 2 Ebenen mit Patella axial“ + „Ganzbeinaufnahme im Stand“, keine Lücke.
  - Alte Übungsdaten werden ROT: roh.json ohne Vorlage (stiller Rückfall des alten Spiegels), fehlende kette.json
    (IB Lab fehlt der Übung), roh.json ohne CAS-Rohdaten (vor diesem Gate gespiegelt).
  - Lücken-Prüfung: CAS-Leistung ohne Abschnitt und ohne Prüfzeile → Lücke.
  - diktat_aus_loesung: vidierter Befund → Text-Diktat „Region: Satz …“, ohne Gruß/Unterschrift.
  - Kommandozeile: rc 0 = GRÜN, rc 1 = ROT; Ausgabe ohne Befundtexte.
Aufruf: python3 tests/offline/test_uebung_paritaet.py
"""
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import types

ROOT = pathlib.Path(__file__).resolve().parents[2]
UE = ROOT / "tools" / "uebung"
sys.path.insert(0, str(UE))

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else f"\n   {str(detail)[:1500]}\n")
    fails += 0 if ok else 1


# ── Brücken-Attrappe (wie ris-mods bruecke/leistungen.aus_datenbank + kuerzel_vorlage.tsv; auf GitHub gibt es ris-mods
#    nicht). Zuordnung = die echten Zeilen aus ris-mods/katalog/kuerzel_vorlage.tsv für die verwendeten Kürzel. ──
ZUORDNUNG = {"kniepatr": "kniegelenk_in_2_ebenen", "uex1": "ganzbeinaufnahme_im_stand", "hws": "halswirbelsäule_in_2_ebenen",
             "lws": "lendenwirbelsäule_in_2_ebenen"}


def _bruecke_attrappe(td):
    d = pathlib.Path(td) / "bruecke"
    d.mkdir()
    (pathlib.Path(td) / "katalog").mkdir()
    m = types.ModuleType("leistungen")
    m.__file__ = str(d / "leistungen.py")
    m.KATALOG_LIVE, m.KATALOG_PAKET, m.ZUORDNUNG = str(pathlib.Path(td) / "fehlt.csv"), "k.tsv", "z.tsv"
    m.katalog_laden = lambda kand: None
    m.zuordnung_lesen = lambda p: dict(ZUORDNUNG)

    def aus_datenbank(db, kat, zu):
        out = []
        for l in [x for x in db if x.get("untersuchung")]:
            t = str(l.get("text") or "")
            seite = "rechts" if "rechts" in t else "links" if "links" in t else None
            out.append({"kurz": l["kurz"], "text": t, "appc": "", "modalitaet": l.get("modalitaet"), "seite": seite,
                        "vorlage": zu.get(l["kurz"]), "ohne_vorlage": False, "bekannt": True, "ziffer": l.get("ziffer"),
                        "accession": l.get("accession"), "mammo": l.get("mammo")})
        return out
    m.aus_datenbank = aus_datenbank
    return m


TAG = "20261209"
NR = "20261209057"
DB = [{"kurz": "kniepatr", "text": "Kniegelenk rechts mit axialer Patella", "modalitaet": "Röntgen", "untersuchung": True,
       "ziffer": 1, "accession": NR + "1"},
      {"kurz": "uex1", "text": "Untere Extremit.steh.Ganzaufn.1", "modalitaet": "Röntgen", "untersuchung": True,
       "ziffer": 2, "accession": NR + "2"}]
LOESUNG = ("Kniegelenk rechts in 2 Ebenen mit Patella axial\n\nBefund:\nGeringgradige laterale und mäßige mediale "
           "Gonarthrose. Zentrierte Lage der Patella, Sulcusneigungswinkel im Normbereich.\n\nGanzbeinaufnahme im Stand\n"
           "Regelrechte Beinachse rechts.\n\nErgebnis:\n1. Mäßige mediale Gonarthrose rechts.\n\nMit freundlichen Grüßen\n"
           "Dr. Muster")
LAMA_ABLAGE = {"format": "ibl-abholer/1", "programm": "ibl-abholer 1.3.24", "accession_number": NR + "2", "modul": "lama",
               "modul_name": "LAMA", "version": 1, "aktualisiert": "2026-12-09T10:00:00",
               "vorbefund": {"befundteil": ["HKA-Winkel rechts 179,2° (IB Lab LAMA)."],
                             "ergebnis_punkte": ["Regelrechte Beinachse rechts (HKA 0,8°, MAD 0,3 mm)."],
                             "hinweise_fuer_befunder": [], "nicht_zugeordnet": [], "befundtext": {"lama": ""}},
               "quellen": []}


def ks_ordner(ziel):
    ziel.mkdir(parents=True)
    for p in (ROOT / "source_code").iterdir():
        if p.suffix == ".py" and p.name != "RaKScribe.py":
            shutil.copy2(p, ziel / p.name)
    for p in ROOT.iterdir():
        if p.is_file() and (p.suffix == ".json" or p.name in ("config.ini", "radiology_prompt.txt")):
            shutil.copy2(p, ziel / p.name)
    return ziel


with tempfile.TemporaryDirectory() as td:
    td = pathlib.Path(td)
    sys.modules["leistungen"] = _bruecke_attrappe(td)
    import paritaet as P  # noqa: E402
    import spiegel as S  # noqa: E402
    import geruest as G  # noqa: E402

    # ── diktat_aus_loesung ──
    dk = P.diktat_aus_loesung(LOESUNG)
    check("diktat_aus_loesung: Titel als „Region: …“, Ergebnis angehängt, ohne Gruß/Unterschrift",
          dk.startswith("Kniegelenk rechts in 2 Ebenen mit Patella axial: Geringgradige laterale")
          and "Ganzbeinaufnahme im Stand: Regelrechte Beinachse rechts." in dk and "Ergebnis: Mäßige mediale" in dk
          and "Grüßen" not in dk and "Muster" not in dk, dk)

    # ── Übungsdaten wie der NEUE Spiegel (Brücke + CAS-Rohdaten) ──
    basis = td / "basis"
    tagd = basis / "daten" / TAG
    tagd.mkdir(parents=True)
    ablage = td / "IBL-Vorbefunde"
    ablage.mkdir()
    (ablage / (NR + "2_lama.json")).write_text(json.dumps(LAMA_ABLAGE, ensure_ascii=False), encoding="utf-8")
    qa = ks_ordner(td / "ks")
    leist = S.leistungen_bruecke(DB)
    check("Spiegel: Leistungen mit Vorlage der Brücke (Knie → kniegelenk_in_2_ebenen, rechts; Ganzbein)",
          [(x["kurz"], x["vorlage"], x["seite"]) for x in leist]
          == [("kniepatr", "kniegelenk_in_2_ebenen", "rechts"), ("uex1", "ganzbeinaufnahme_im_stand", None)], leist)

    LOESUNG_KNIE = ("Kniegelenk rechts in 2 Ebenen mit Patella axial\n\nBefund:\nGeringgradige laterale und mäßige "
                    "mediale Gonarthrose. Zentrierte Lage der Patella.\n\nErgebnis:\n1. Mäßige mediale Gonarthrose rechts.")

    def schreiben(roh_faelle, kette=True, loesung=LOESUNG):
        roh = {"tag": TAG, "faelle": roh_faelle}
        haus = {"tag": TAG, "faelle": [{"id": "RH57", "nr": NR, "kuerzel": "rg", "loesung": loesung, "vorbefund": None}]}
        (tagd / "roh.json").write_text(json.dumps(roh, ensure_ascii=False), encoding="utf-8")
        (tagd / "haus.json").write_text(json.dumps(haus, ensure_ascii=False), encoding="utf-8")
        (tagd / "anonym.json").write_text(json.dumps({"tag": TAG, "faelle": []}), encoding="utf-8")
        if kette:   # wie geruest.py: IB-Lab-Bausteine je Fall
            sys.path.insert(0, str(qa))
            import sm_einfuegen as sm  # noqa: PLC0415
            sys.path.remove(str(qa))
            ibl = G.ibl_liste(sm, str(ablage), NR, G.Neurechner(str(td / "kein_abholer")))
            for b in ibl:
                b.setdefault("alter", 64)
            (tagd / "kette.json").write_text(json.dumps({"tag": TAG, "faelle": {"RH57": {"ibl": ibl}}}, ensure_ascii=False),
                                              encoding="utf-8")
        elif (tagd / "kette.json").exists():
            (tagd / "kette.json").unlink()
        for m in ("sm_einfuegen",):
            sys.modules.pop(m, None)

    RH57 = {"id": "RH57", "nr": NR, "kuerzel": "rg", "alter": 64, "namen": ["Mustermann"], "geb": "01.01.1962",
            "leistungen": leist, "db_leistungen": S.db_roh(DB), "senf": None}
    schreiben([RH57])
    z = P.tag_pruefen(str(basis), TAG, str(qa), ablage=str(ablage), rechner=G.Neurechner(str(td / "kein_abholer")))
    check("RH57-ähnlich: Ordi-Kette == Übungs-Kette (1 Fall gleich, nichts abweichend, keine Lücke, nichts alt)",
          z["faelle"] == 1 and z["gleich"] == 1 and not z["abweichend"] and not z["luecken"] and not z["alt"]
          and not z["fehler"], z)

    # Ergebnis der Übungs-Kette selbst (wie der Dienst es Georg zeigt): zwei Abschnitte in CAS-Reihenfolge
    import uebung_dienst as D  # noqa: E402
    dienst = D.Dienst(str(basis))
    dienst.ks_quelle = lambda _v=None: (str(qa), "prog")
    r = P.runden(lambda ant: dienst.befund(TAG, "RH57", "Kniegelenk: Geringgradige laterale und mäßige mediale Gonarthrose. "
                                           "Zentrierte Lage der Patella, Sulcusneigungswinkel im Normbereich.", ant))
    titel = [x[3:] for x in r["report"].splitlines() if x.startswith("## ") and x[3:] not in ("Befund", "Ergebnis")]
    check("RH57: Knie-Diktat → „Kniegelenk rechts in 2 Ebenen mit Patella axial“ + „Ganzbeinaufnahme im Stand“ (LAMA)",
          titel == ["Kniegelenk rechts in 2 Ebenen mit Patella axial", "Ganzbeinaufnahme im Stand"]
          and "Regelrechte Beinachse rechts (HKA 0,8°, MAD 0,3 mm)." in r["report"], (titel, r["report"]))
    check("RH57: Knie-Abschnitt hat die Vorlage mit Patella axial, Ganzbein die Ganzbein-Vorlage",
          r["vorlagen"] == ["kniegelenk_in_2_ebenen_mit_patella_axial", "ganzbeinaufnahme_im_stand"], r["vorlagen"])

    check("RH57: keine Zeile „Seite weder in der CAS-Leistung noch im Diktat“ – LAMA hat genau die rechte Seite gemessen "
          "(Regel ibl-seite-beleg)", not any("Seite weder" in h for h in r["hinweise"]), r["hinweise"])
    _k = json.loads((tagd / "kette.json").read_text(encoding="utf-8"))
    _k2 = json.loads(json.dumps(_k))
    for b in _k2["faelle"]["RH57"]["ibl"]:
        b["seiten"] = ["rechts", "links"]
    (tagd / "kette.json").write_text(json.dumps(_k2, ensure_ascii=False), encoding="utf-8")
    r2 = P.runden(lambda ant: dienst.befund(TAG, "RH57", "Kniegelenk: Mäßige mediale Gonarthrose.", ant))
    check("Gegenprobe: LAMA mit zwei Seiten → Seiten-Prüfzeile bleibt (nie raten)",
          any("Seite weder" in h for h in r2["hinweise"]), r2["hinweise"])
    (tagd / "kette.json").write_text(json.dumps(_k, ensure_ascii=False), encoding="utf-8")

    # Gerüst-Modus (EXE _nur_geruest): Ganzbein-Gerüst mit LAMA steht unberührt im Befundfeld, Georg diktiert das Knie
    import befund_kette as BK0  # noqa: E402
    f0 = BK0.fassung(str(qa))
    kette = json.loads((tagd / "kette.json").read_text(encoding="utf-8"))["faelle"]["RH57"]["ibl"]
    with f0._eingesetzt():
        e = f0.ibl.geruest(f0.ibl.aus_liste([dict(x) for x in kette]), leist, f0.templates)
        geruest_text = f0.ibl.anmerkung_absetzen(e.report)
    check("Gerüst (rg) = nur „Ganzbeinaufnahme im Stand“ mit LAMA (das sah Georg vor dem Diktat)",
          geruest_text.startswith("## Ganzbeinaufnahme im Stand") and "Kniegelenk rechts" not in geruest_text, geruest_text)
    rg = P.runden(lambda ant: dienst.befund(TAG, "RH57", "Kniegelenk: Geringgradige laterale und mäßige mediale Gonarthrose. "
                                            "Zentrierte Lage der Patella, Sulcusneigungswinkel im Normbereich.", ant,
                                            geruest=geruest_text))
    tg = [x[3:] for x in rg["report"].splitlines() if x.startswith("## ") and x[3:] not in ("Befund", "Ergebnis")]
    check("Gerüst-Modus: Knie-Diktat → eigener Knie-Abschnitt (Patella axial) VOR dem Ganzbein, Ganzbein-Teil mit LAMA bleibt",
          tg == ["Kniegelenk rechts in 2 Ebenen mit Patella axial", "Ganzbeinaufnahme im Stand"]
          and "Regelrechte Beinachse rechts (HKA 0,8°, MAD 0,3 mm)." in rg["report"], (tg, rg["report"]))

    # ── alte Übungsdaten → ROT ──
    alt = dict(RH57, leistungen=[dict(x, vorlage=None, seite=None) for x in leist])   # stiller Rückfall des alten Spiegels
    schreiben([alt])
    z = P.tag_pruefen(str(basis), TAG, str(qa), ablage=str(ablage), rechner=G.Neurechner(str(td / "kein_abholer")))
    check("roh.json ohne Vorlage (alter Spiegel-Rückfall) → abweichend (Gate rot)", z["gleich"] == 0 and z["abweichend"],
          z)
    schreiben([RH57], loesung=LOESUNG_KNIE)
    z = P.tag_pruefen(str(basis), TAG, str(qa), ablage=str(ablage), rechner=G.Neurechner(str(td / "kein_abholer")))
    check("Nur Knie diktiert (wie Georg), mit kette.json → gleich", z["gleich"] == 1 and not z["abweichend"]
          and not z["luecken"], z)
    schreiben([RH57], kette=False, loesung=LOESUNG_KNIE)
    z = P.tag_pruefen(str(basis), TAG, str(qa), ablage=str(ablage), rechner=G.Neurechner(str(td / "kein_abholer")))
    check("kette.json fehlt (IB Lab LAMA fehlt der Übung) → abweichend (Gate rot)", z["gleich"] == 0 and z["abweichend"], z)
    schreiben([{k: v for k, v in RH57.items() if k != "db_leistungen"}])
    z = P.tag_pruefen(str(basis), TAG, str(qa), ablage=str(ablage), rechner=G.Neurechner(str(td / "kein_abholer")))
    check("roh.json ohne CAS-Rohdaten (vor dem Gate gespiegelt) → „alt“ (neu spiegeln, Gate rot)", z["alt"] == ["RH57"], z)

    # ── Lücken-Prüfung ──
    import befund_kette as BK  # noqa: E402
    f = BK.fassung(str(qa))
    with f._eingesetzt():
        cas = f.cv.CasHinweis(leist, f.templates)
    ok_r = {"cas": cas, "vorlagen": ["kniegelenk_in_2_ebenen_mit_patella_axial"],
            "hinweise": ["Untere Extremit.steh.Ganzaufn.1 bestellt, aber nicht diktiert – bitte prüfen"]}
    check("Lücken: Abschnitt bzw. Prüfzeile je Leistung → keine Lücke", P.luecken(ok_r, f.templates, f.cv) == [],
          P.luecken(ok_r, f.templates, f.cv))
    rot_r = dict(ok_r, hinweise=[])
    check("Lücken: Ganzbein ohne Abschnitt und ohne Prüfzeile → Lücke „uex1→ganzbeinaufnahme_im_stand“",
          P.luecken(rot_r, f.templates, f.cv) == ["uex1→ganzbeinaufnahme_im_stand"], P.luecken(rot_r, f.templates, f.cv))

    ohne_zusatz = P.luecken(dict(rot_r, vorlagen=["halswirbelsaeule_in_2_ebenen"]), f.templates, f.cv)
    check("Lücken: Vorlage ohne „mit“-Zusatz → kein Absturz, Leistungen bleiben Lücke", len(ohne_zusatz) >= 1, ohne_zusatz)

    # ── Kommandozeile: rc + Ausgabe ohne Befundtexte ──
    schreiben([RH57])
    hilfs = td / "lauf.py"
    hilfs.write_text(
        "import sys, json, pathlib, runpy\n"
        f"sys.path.insert(0, {str(UE)!r}); sys.path.insert(0, {str(pathlib.Path(__file__).parent)!r})\n"
        "import test_uebung_paritaet_hilfe as H\nH.bruecke(sys.argv.pop(1))\n"
        "import geruest as G\nG.IBL_ABLAGE = sys.argv.pop(1)\n"
        # kaiscribe-uebung-geruest-fehlt-n1: das Gate prüft auch das Gerüst beim Öffnen → Gerüst-Datei wie auf der VM rechnen
        "import uebung_kern as K\na = sys.argv; b = a[a.index('--basis') + 1]; q = a[a.index('--quelle') + 1]\n"
        "[G.tag_rechnen(t, b, q, ablage=G.IBL_ABLAGE) for t in K.tage(b + '/daten')]\n"
        f"sys.argv = ['paritaet.py'] + sys.argv[1:]\nrunpy.run_path({str(UE / 'paritaet.py')!r}, run_name='__main__')\n",
        encoding="utf-8")
    hilfe = pathlib.Path(__file__).parent / "test_uebung_paritaet_hilfe.py"
    hilfe.write_text(
        "import sys, types, pathlib\n"
        f"Z = {ZUORDNUNG!r}\n"
        "def bruecke(td):\n"
        "    m = types.ModuleType('leistungen'); m.__file__ = str(pathlib.Path(td) / 'bruecke' / 'leistungen.py')\n"
        "    m.KATALOG_LIVE, m.KATALOG_PAKET, m.ZUORDNUNG = '', 'k.tsv', 'z.tsv'\n"
        "    m.katalog_laden = lambda k: None; m.zuordnung_lesen = lambda p: dict(Z)\n"
        "    def aus(db, kat, zu):\n"
        "        o = []\n"
        "        for l in [x for x in db if x.get('untersuchung')]:\n"
        "            t = str(l.get('text') or ''); s = 'rechts' if 'rechts' in t else 'links' if 'links' in t else None\n"
        "            o.append({'kurz': l['kurz'], 'text': t, 'appc': '', 'modalitaet': l.get('modalitaet'), 'seite': s,\n"
        "                      'vorlage': zu.get(l['kurz']), 'ohne_vorlage': False, 'bekannt': True, 'ziffer': l.get('ziffer'),\n"
        "                      'accession': l.get('accession'), 'mammo': l.get('mammo')})\n"
        "        return o\n"
        "    m.aus_datenbank = aus; sys.modules['leistungen'] = m\n", encoding="utf-8")
    try:
        p = subprocess.run([sys.executable, str(hilfs), str(td), str(ablage), "--basis", str(basis), "--quelle", str(qa)],
                           capture_output=True, text=True, timeout=300)
        check("Kommandozeile: GRÜN → rc 0, Zeile „PARITAET GESAMT … GRUEN“", p.returncode == 0 and "GRUEN" in p.stdout,
              p.stdout[-800:] + p.stderr[-1500:])
        check("Kommandozeile: keine Befundtexte/Namen in der Ausgabe",
              "Gonarthrose" not in p.stdout and "Mustermann" not in p.stdout and "Beinachse" not in p.stdout, p.stdout)
        schreiben([alt])
        p = subprocess.run([sys.executable, str(hilfs), str(td), str(ablage), "--basis", str(basis), "--quelle", str(qa)],
                           capture_output=True, text=True, timeout=300)
        check("Kommandozeile: alte Übungsdaten → rc 1, „ROT“, Fall-Kennung genannt",
              p.returncode == 1 and "ROT" in p.stdout and "RH57" in p.stdout, p.stdout[-800:] + p.stderr[-800:])
    finally:
        hilfe.unlink()

print("\nOK" if not fails else f"\n{fails} FEHLER")
sys.exit(1 if fails else 0)
