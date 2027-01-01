"""Gate kaiscribe-nachdiktat-vidierliste-n1 (Georg Riegler 29.12.2026 „Ja so bauen“, nur rg): Befund aus der Vidierliste ändern.
Die Wortlaute stehen als Soll-Fälle ND-…; hier: Wortgleichheit über viele Formen, Schalter, kp unverändert, EXE-Sitzung =
Übung, Übungsdienst (Öffnen, EOL, inzwischen geändert, doppelt, vidiert) und die Beispielfälle. Erfundene Texte, kein Modell.
Aufruf: python3 tests/offline/test_nachdiktat.py"""
import ast
import copy
import itertools
import json
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools" / "uebung")]
import befund_kette as BK  # noqa: E402
import nachdiktat_beispiele as NB  # noqa: E402
import soll_faelle as S  # noqa: E402
import uebung_dienst as D  # noqa: E402
import uebung_kern as K  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅ " if ok else "❌ ") + name + ("" if ok else f"  → {str(detail)[:1200]}"))
    fails += (not ok)


F = BK.fassung(str(ROOT / "source_code"))
SOLL = {f["id"]: f for f in S.faelle_lesen()}
KNIE, SCHULTER = SOLL["ND-OEFFNEN"], SOLL["ND-OEFFNEN-SCHREIBKRAFT"]
dik = lambda *t: [{"art": "diktat", "text": x} for x in t]  # noqa: E731


def lauf(fall, ev, text=None, kz="rg", ue="rg", basis="", stand=None):
    b = dict(S.bestand_feld(dict(fall, bestand=dict(fall["bestand"], **({"text": text} if text else {})))))
    if stand:
        b["stand"] = stand
    return F.nur_befund(ev, [dict(x) for x in fall["leistungen"]], None, kuerzel=kz, uebung=ue, bestand=b, basis=basis)


# ── A Wortgleichheit: viele Formen, je ein Satz ersetzt/gestrichen – alles andere Zeichen für Zeichen gleich ──
TITEL = ("Röntgen des Kniegelenks rechts in 2 Ebenen", "Kniegelenk rechts:", "KNIE RECHTS a.-p. und seitlich", "## Kniegelenk rechts in 2 Ebenen")
KOERPER = ("Regelrechte Stellung.  Doppelte Leerzeichen , Komma falsch. Zielwort Alpha hier.",
           "Regelrechte Stellung.\n- Zielwort Alpha hier.\n- zweiter Punkt ohne Satzende\n\nWeitere Zeile;  mit Strichpunkt",
           "Knochen: regelrecht\nWeichteile: Zielwort Alpha hier.\n\n\nNachsatz der Schreibkraft (z. B. 3,5 x 2 mm).")
ERG = ("Ergebnis:\n1. Geringe Chondropathie.\n2. Kleine Bakerzyste.", "Ergebnis: Geringe Chondropathie.", "Beurteilung:\nGeringe Chondropathie\nKontrolle in 6 Wochen",
       "ERGEBNIS:\n1) Geringe Chondropathie.\n2) Kleine Bakerzyste.", "")
n = 0
for t, k, e in itertools.product(TITEL, KOERPER, ERG):
    text = f"{t}\n\n{k}" + (f"\n\n{e}" if e else "")
    st0 = lauf(KNIE, [], text)
    st1 = lauf(KNIE, dik("Ersetze Alpha durch Beta."), text)
    st2 = lauf(KNIE, dik("Ersetze Alpha durch Beta.", "Rückgängig."), text)
    ok = (st1["text"] == st0["text"].replace("Alpha", "Beta") != st0["text"] and st2["text"] == st0["text"]
          and [z for z in text.replace("## ", "").split("\n") if z.strip() and z.strip(" :") != "Ergebnis"]
          == [z for z in st0["text"].replace("## ", "").split("\n") if z.strip() and z.strip(" :") not in ("Befund", "Ergebnis")]
          and F.nachdiktat_eol(st0["nachdiktat"], st0["text"])["aktion"] == "nichts"
          and F.nachdiktat_eol(st1["nachdiktat"], st1["text"])["aktion"] == "korrektur")
    n += ok
    if not ok:
        check(f"A Form {t!r}/{k[:20]!r}/{e[:20]!r}", False, (st0["text"], st1["text"]))
check(f"A {n} Formen: nur die Änderung, sonst Zeichen für Zeichen gleich", n == len(TITEL) * len(KOERPER) * len(ERG))

# ── B Von Hand geändert, Prüfzeile, Diagnose nie verloren ──
hand = lauf(KNIE, [])["text"].replace("Weichteile unauffällig.", "Weichteile zart.")
st = lauf(KNIE, dik("Ersetze Quadrizepssehne durch Patellarsehne."), basis=hand)
check("B von Hand geändertes Feld bleibt, Diktat ändert nur seine Stelle", st["text"] == hand.replace("Quadrizepssehne", "Patellarsehne"), st["text"])
st = lauf(KNIE, dik("Geringe Osteochondrose im Kniegelenk."))
check("B diktierte Diagnose steht im Befundfeld", "steochondrose" in st["text"], st["text"])
st = lauf(KNIE, dik("Ersetze Meniskusriss durch Meniskopathie."))
check("B Prüfzeile geht nie mit EOL hinaus", "⚠" in st["text"] and "⚠" not in F.nachdiktat_eol(st["nachdiktat"], st["text"])["text"])

# ── C Schalter: Ordi aus, kp unverändert, Mammographie/Knochendichte ausgenommen ──
for name, kw in (("kp", {"kz": "kp", "ue": "kp"}), ("Ordi (Schalter aus)", {"ue": False})):
    for ev in ([], dik("Kleiner Gelenkserguss."), dik("Ersetze Quadrizepssehne durch Patellarsehne.")):
        ohne = F.nur_befund(ev, [dict(x) for x in KNIE["leistungen"]], None, kuerzel=kw.get("kz", "rg"), uebung=kw["ue"])
        check(f"C {name}: bit-gleich wie ohne Feld „bestand“ ({len(ev)} Diktat)", lauf(KNIE, ev, **kw) == ohne)
DEXA = {"kurz": "dexa", "text": "Osteodensitometrie", "appc": "", "modalitaet": "DEXA", "seite": None, "vorlage": None, "ohne_vorlage": True, "bekannt": True}
with F._eingesetzt():
    import cas_auftrag as ca
    import config
    import nachdiktat as nd
    import nb_sitzung as nbs
    bst = S.bestand_feld(KNIE)
    for wort, leist, text in (("Knochendichte", [DEXA], bst["text"]), ("Mammographie", SOLL["ND-MAMMO-WIE-BISHER"]["leistungen"], bst["text"]),
                              ("Mammographie im Brief", KNIE["leistungen"], "Mammographie beidseits\n\nUnauffällig.")):
        ohne = nd.nds.an
        nd.nds.an = lambda *_a, **_k: False            # eigener Schalter aus (nachdiktat_mamma_dexa) → ausgenommen
        try:
            l, b = ca.mit_bestand(copy.deepcopy(leist), dict(bst, text=text), "rg", "rg")
        finally:
            nd.nds.an = ohne
        check(f"C {wort}: Schalter aus → Weg wie bisher", b is None and l == leist)
    check("C Ordi: Standard aus", nd.AN_ORDI == [] and config.Config().nachdiktat == [] and not nd.an("rg") and not nd.an("kp"))
    with tempfile.TemporaryDirectory() as td:
        for wert, soll in (("", []), ("aus", []), ("rg", ["rg"]), ("alle", ["*"])):
            p = pathlib.Path(td) / "c.ini"
            p.write_text(f"[SETTINGS]\nNACHDIKTAT = {wert}\n", encoding="utf-8")
            check(f"C config.ini NACHDIKTAT = {wert or '(leer)'}", list(config.load_config(str(p)).nachdiktat) == soll, config.load_config(str(p)).nachdiktat)
    # Ordi mit Schalter (04.01.): EXE-Sitzung rechnet dasselbe wie die Übung
    nd.AN_ORDI = ["rg"]
    check("C Schalter rg gilt nicht für kp", nd.an("rg", False) and not nd.an("kp", False))
    try:
        for i in ("ND-ERSETZEN", "ND-SATZ-DAZU", "ND-STREICHEN", "ND-PUNKT-KORRIGIEREN", "ND-ERSETZEN-NICHT-DA", "ND-OEFFNEN-SCHREIBKRAFT"):
            fa = SOLL[i]
            leist, b = ca.mit_bestand(copy.deepcopy(fa["leistungen"]), S.bestand_feld(fa), "rg", False)
            g = F._normal(leist, None, None, "rg", nur_befund=True)[1]
            s = nbs.Sitzung(g.intern, F.templates, leistungen=leist, kuerzel="rg", bestand=b,
                            neu={"intern": g.intern, "cas": None, "ibl_saetze": [], "leistungen": leist})
            s.start()
            for ev in fa["ereignisse"]:
                s.ereignis(dict(ev), s.stand.text)
            check(f"C EXE-Sitzung = Übung: {i}", S.norm(s.stand.text) == S.norm(fa["soll"]), s.stand.text)
    finally:
        nd.AN_ORDI = []

imp = {a.name for x in ast.walk(ast.parse((ROOT / "source_code" / "nachdiktat.py").read_text(encoding="utf-8")))
       if isinstance(x, (ast.Import, ast.ImportFrom)) for a in x.names}
check("C nachdiktat.py: reine Textregeln, kein Netz, kein Unterprozess, keine KI", not imp & {
    "requests", "urllib", "socket", "subprocess", "gemini", "llm_anbieter", "pipeline", "os"}, imp)

# ── D EOL ──
info = {"alt": "A.\nB.", "pruefsumme": "0" * 16, "quelle": "cas", "gesperrt": False}
eol = lambda i, t: F.nachdiktat_eol(i, t)  # noqa: E731
check("D nichts geändert (auch nur Leerzeichen) → nichts", eol(info, "A. \nB.\n")["aktion"] == "nichts")
check("D leer → nichts", eol(info, " \n")["aktion"] == "nichts")
check("D geändert → korrektur mit der gelesenen Prüfsumme", eol(info, "A.\nC.")["korrektur"] == {"pruefsumme": "0" * 16, "quelle": "cas", "art": "aenderung"})
check("D neu → art neu", eol(dict(info, neu=True), "A.\nC.")["korrektur"]["art"] == "neu")
check("D vidiert → gesperrt", eol(dict(info, gesperrt=True), "A.\nC.")["aktion"] == "gesperrt")

# ── E Übungsdienst: Beispielfälle, eigener abgegebener Fall ──
with tempfile.TemporaryDirectory() as td:
    basis = pathlib.Path(td) / "basis"
    basis.mkdir()
    (basis / "konten.json").write_text(json.dumps({"rg": K.kennwort_hash("x-1"), "kp": K.kennwort_hash("x-2")}))
    TAG = "20991213"
    ids = NB.bauen(str(basis), TAG)
    check("E fünf Beispielfälle", len(ids) == 5, ids)
    fremd = basis / "daten" / "20991214"
    fremd.mkdir()
    (fremd / "roh.json").write_text("{}")
    try:
        NB.bauen(str(basis), "20991214")
        check("E vorhandener Tag wird nie angefasst", False)
    except FileExistsError:
        check("E vorhandener Tag wird nie angefasst", (fremd / "roh.json").read_text() == "{}")
    d = D.Dienst(str(basis), ablage=str(pathlib.Path(td) / "a"))
    d.ks_prog = str(ROOT / "source_code")
    check("E Knopf nur für rg", d.bestand_an("rg") and not d.bestand_an("kp"))
    for rh, (sid, _t) in zip(ids, NB.FAELLE):
        fa = SOLL[sid]
        b = d.bestand(TAG, rh, "rg")
        ant = {}                                     # Modell = Attrappe wie bei den Soll-Fällen
        for _ in range(6):
            st = d.nur_befund(TAG, rh, fa["ereignisse"], kuerzel="rg", antworten=ant, bestand=b["text"])
            offen = [p for p in st.get("prompts") or [] if p["id"] not in ant]
            if not offen:
                break
            ant.update({p["id"]: S.attrappe(p["prompt"]) for p in offen})
        check(f"E {sid}: Übungsdienst = Soll", S.norm(st["text"]) == S.norm(S.soll_uebung(fa)), st["text"])
        if sid == "ND-NEU":
            erst = d.nur_befund(TAG, rh, dik("Geringe Gonarthrose."), kuerzel="rg", antworten=ant)
            check("E „Befund neu“ = genau das Erstdiktat dieses Falls", erst["text"] == st["text"] and "Gonarthrose" in erst["text"], erst["text"])
        neu, hin, code = d.nachdiktat_abgabe(TAG, rh, "rg", st["text"], fa["ereignisse"], "", None, None, b["text"])
        check(f"E {sid}: EOL legt ab, Beispieltext bleibt für das nächste Mal", neu and code == 200
              and d.bestand(TAG, rh, "rg")["text"] == b["text"], (hin, code))
    rh, fa = list(ids)[0], SOLL["ND-ERSETZEN"]
    b = d.bestand(TAG, rh, "rg")
    auf = d.nur_befund(TAG, rh, [], kuerzel="rg", antworten={}, bestand=b["text"])["text"]
    check("E EOL ohne Änderung schreibt nichts", d.nachdiktat_abgabe(TAG, rh, "rg", auf, [], "", None, None, b["text"])[0::2] == (None, 200))
    weg = d.nachdiktat_abgabe(TAG, rh, "rg", fa["soll"], fa["ereignisse"], "", None, None, b["text"].replace("Regelrechte", "Normale"))
    check("E Befund inzwischen geändert → nichts abgelegt, Hinweis", weg[0] is None and weg[2] == 409 and "geändert" in weg[1], weg)
    d._roh(TAG, rh)["bestand"]["stand"] = {"geschrieben": True, "vidiert": True, "text": "vidiert"}
    st = d.nur_befund(TAG, rh, fa["ereignisse"], kuerzel="rg", antworten={}, bestand=b["text"])
    weg = d.nachdiktat_abgabe(TAG, rh, "rg", st["text"], fa["ereignisse"], "", None, None, b["text"])
    check("E vidiert → Hinweis beim Öffnen, nichts abgelegt", "bereits vidiert" in " ".join(st["hinweise"]) and weg[0] is None and weg[2] == 409, (st["hinweise"], weg))
    # eigener abgegebener Fall wieder geöffnet, doppeltes EOL
    d._roh(TAG, rh).pop("bestand")
    check("E noch nicht abgegeben → kein Befund aus der Vidierliste", d.bestand(TAG, rh, "rg") is None)
    d.abgaben[("rg", TAG, rh)] = {"befund": auf}
    neu = d.nachdiktat_abgabe(TAG, rh, "rg", fa["soll"], fa["ereignisse"], "", None, None, auf)
    check("E eigener Fall: Änderung ersetzt die Abgabe", neu[0] and "Patellarsehne" in neu[0], neu)
    d.abgaben[("rg", TAG, rh)] = {"befund": neu[0]}
    doppelt = d.nachdiktat_abgabe(TAG, rh, "rg", fa["soll"], fa["ereignisse"], "", None, None, auf)
    check("E doppeltes EOL schreibt nichts", doppelt[0] is None and doppelt[2] == 200, doppelt)

print(f"\n{'ALLE GRÜN' if not fails else f'{fails} ROT'}")
sys.exit(1 if fails else 0)
