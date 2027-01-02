"""Gate kaiscribe-nachdiktat-mamma-dexa-n1 (Georg Riegler 01.01.2027 19:41 „ja unbedingt alles einbauen“): Nachdiktat aus der Vidierliste bei
Mammographie, Brust-Ultraschall und Knochendichte. Die Wortlaute stehen als Soll-Fälle ND-MAMMO-*, ND-MASO-*, ND-DEXA-*; hier: Wortgleichheit
über viele Briefformen, Sperren an jeder Cursorstelle, EOL-Sperre, Schalter, kp, EXE-Sitzung = Übung, Übungsdienst mit Beispielfällen.
Erfundene Texte, kein Modell. Aufruf: python3 tests/offline/test_nachdiktat_mamma_dexa.py"""
import contextvars
import itertools
import json
import pathlib
import re
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools" / "uebung"), str(ROOT / "tests" / "offline")]
import nachdiktat_beispiele as NB  # noqa: E402
import ordi_ganz as O  # noqa: E402
import soll_faelle as S  # noqa: E402
import uebung_dienst as D  # noqa: E402
import uebung_kern as K  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅ " if ok else "❌ ") + name + ("" if ok else f"  → {str(detail)[:1500]}"))
    fails += (not ok)


F, ND = O.F, O.ND
SOLL = {f["id"]: f for f in S.faelle_lesen()}
MAMMO, MASO, DEXA, KOMBI = (SOLL[i] for i in ("ND-MAMMO-OEFFNEN", "ND-MASO-BIRADS", "ND-DEXA-OEFFNEN", "ND-DEXA-KOMBI"))
dik = lambda *t: [{"art": "diktat", "text": x} for x in t]  # noqa: E731


def lauf(fall, ev, text=None, kz="rg", ue="rg", basis="", **feld):
    b = S.bestand_feld(dict(fall, bestand=dict(fall["bestand"], **({"text": text} if text else {}), **feld)))
    return contextvars.copy_context().run(F.nur_befund, ev, [dict(x) for x in fall["leistungen"]], None, kuerzel=kz, uebung=ue, bestand=b, basis=basis)


def ohne_pruef(t):
    return re.split(r"\n\n⚠", t)[0]


# ── A Brust: nur das Angesprochene ändert sich, sonst Zeichen für Zeichen gleich ──
TITEL = ("Mammographie beidseits und Mammasonographie beidseits, kurativ", "Mammographie beidseits – Screening", "MAMMOGRAPHIE BEIDSEITS:", "## Mammographie rechts")
KOERPER = ("Inspektion und Palpation:\nUnauffällig.\n\nMammographie: Dichtes  Parenchym , Komma falsch. Zielwort Alpha hier.\n\nSonographie:\nKleine Zyste rechts",
           "Inspektion: o. B.\nMammographie: Zielwort Alpha hier; Strichpunkt\n- Aufzählung der Schreibkraft\n\n\nAxillen beidseits frei",
           "Freier Text ohne Absätze. Zielwort Alpha hier. Maß 3,5 x 2 mm (siehe Skizze).")
ERG = ("Ergebnis:\n1. Mastopathie beidseits.\n2. Kleine Zyste rechts.\nACR: B\nBIRADS: 2", "Ergebnis:\nUnauffälliger Befund, ACR 2, BI-RADS 1.\n\nKontrolle in 24 Monaten",
       "Ergebnis: Mastopathie. BI-RADS 2 beidseits.", "Beurteilung:\nMastopathie\nBI-RADS 2\n\nErstbefunder:\tZweitbefunder:\nMuster\tBeispiel")
n = rot = 0
for t, k, e in itertools.product(TITEL, KOERPER, ERG):
    text = f"{t}\n\n{k}\n\n{e}"
    st0 = lauf(MAMMO, [], text)["text"]
    inhalt = lambda x: [z for z in x.replace("## ", "").split("\n") if z.strip() and z.strip(" :") not in ("Ergebnis", "Befund")]  # noqa: E731
    proben = [(inhalt(text) == inhalt(st0), "öffnen", st0)]
    x = lauf(MAMMO, dik("Ersetze Alpha durch Beta."), text)
    proben.append((x["text"] == st0.replace("Alpha", "Beta") != st0 and F.nachdiktat_eol(x["nachdiktat"], x["text"])["aktion"] == "korrektur", "ersetzen", x["text"]))
    x = lauf(MAMMO, dik("Ersetze Alpha durch Beta.", "Rückgängig."), text)
    proben.append((x["text"] == st0 and F.nachdiktat_eol(x["nachdiktat"], x["text"])["aktion"] == "nichts", "Rückgängig", x["text"]))
    x = lauf(MAMMO, dik("BI-RADS 3."), text)["text"]
    gleich = [z for z in st0.split("\n") if not re.search("RADS", z)]
    werte = re.findall(r"BI-?RADS\D{0,3}(\d)", x)
    proben.append(([z for z in x.split("\n") if z in gleich] == gleich and werte == ["3"] and "ACR" in x if "ACR" in st0 else werte == ["3"], "BI-RADS", x))
    x = lauf(MAMMO, dik("Neue spikulierte Herdläsion links bei 2 Uhr, als suspekt zu werten, Biopsie empfohlen."), text)
    y, teile = x["text"], x["text"].split("Ergebnis", 1)
    satz = "Neue spikulierte Herdläsion links bei 2 Uhr."
    vorn = y[:y.find("Ergebnis")] if "Ergebnis" in y else y[:y.find("Beurteilung")]
    proben.append((y.count(satz[:-1]) == 2 and satz in vorn and "suspekt" not in vorn and "Biopsie" not in vorn and "Die Veränderung als suspekt zu werten. Biopsie empfohlen." in y
                   and not re.search(r"BI-?RADS", y) and any("entfernt" in h for h in x["hinweise"])
                   and all(w in y for w in re.findall(r"Muster\tBeispiel|Erstbefunder:\tZweitbefunder:|Aufzählung der Schreibkraft|siehe Skizze|Kontrolle in 24 Monaten", text)), "neue Läsion", y))
    for ok, was, ist in proben:
        n += 1
        rot += not ok
        if not ok and rot <= 6:
            check(f"A {was}: {t!r} / {k[:18]!r} / {e[:30]!r}", False, ist)
check(f"A Brust: nur das Angesprochene ändert sich ({n} Proben an {len(TITEL) * len(KOERPER) * len(ERG)} Briefformen)", rot == 0, rot)
for s in ("Kein Nachweis einer Herdläsion oder Architekturstörung links.", "Haut und Mamillen zart.", "Kontrolle in 12 Monaten empfohlen.", "Mastopathie beidseits."):
    x = lauf(MAMMO, dik(s))["text"]
    check(f"A „{s}“: ACR und BI-RADS bleiben", "ACR: 2\nBIRADS: 1" in x and "⚠" not in x, x)
x = lauf(MAMMO, dik("Neue Herdläsion rechts bei 3 Uhr."), birads_cas={"birads": "1"})
check("A BI-RADS geleert: nie ein Vorschlag, CAS-Wert nur als Hinweis", "BIRADS" not in x["text"] and any("BI-RADS bitte diktieren" in h for h in x["hinweise"])
      and any("BI-RADS im CAS: 1" in h for h in x["hinweise"]), (x["text"], x["hinweise"]))
x = lauf(MAMMO, dik("BI-RADS 4.", "Neue Herdläsion rechts bei 3 Uhr."))["text"]
check("A eben diktierter BI-RADS bleibt", x.endswith("ACR: 2\nBIRADS: 4"), x)
x = lauf(MAMMO, dik("Herdläsion rechts bei 3 Uhr.", "Sonographisch echoarme Herdläsion rechts bei 3 Uhr."))["text"]
check("A dieselbe Läsion aus beiden Untersuchungen = ein Punkt", len(re.findall(r"Herdläsion rechts bei 3 Uhr", x.split("## Ergebnis")[1])) == 1 and "sonographisch echoarm" in x, x)
ZWEI = SOLL["ND-MAMMO-ZWEITBEFUND"]
for ev in (dik("Streiche Muster."), [{"art": "ersetzen", "alt": "BIRADS: 1\n\nErstbefunder", "nr": 0, "text": "Nichts"}], dik("Befund neu.", "Unauffälliger Befund."), dik("Die Sonographie bitte rauslöschen.")):
    check(f"A Zweitbefund bleibt: {ev[-1]['text']}", lauf(ZWEI, ev)["text"].count("Erstbefunder:\tZweitbefunder:\nMuster\tBeispiel") == 1, lauf(ZWEI, ev)["text"])

# ── B Knochendichte: Messwerte bleiben, egal was diktiert wird ──
KOPF = ("Osteodensitometrie,\nTBS und FRAX - GE LUNAR Prodigy", "Knochendichtemessung (DEXA)", "## Osteodensitometrie")
MESS = ("LWS:\nDie gemittelte Knochendichte beträgt 0.912 g/cm² Calziumhydroxylapatit, entsprechend 78 % bei einem T-Wert von -2.1.\nDie Veränderung zum Vorwert vom 02.10.2024 beträgt -4.0 %.\n\n"
        "RECHTER FEMUR:\nDie gemittelte Knochendichte beträgt 0.801 g/cm² Calziumhydroxylapatit, entsprechend 71 % bei einem T-Wert von -1.8.\n\n"
        "TBS:\nDer Trabekelscore LWK1 bis LWK4 beträgt 1.254.\nTBS > 1,310 entsprechend einer normalen Mikroarchitektur\n\nFRAX:\nTypische Osteoporosefraktur 16.5 %, Hüftfraktur 3.9 %.",
        "ODM - LWS:\nDie Knochendichtewerte gemittelt über L1 bis L4 betragen 0,912 g/cm² Calziumhydroxylapatit (entspricht einem T-Wert von -2,1).\n\n"
        "ODM - Hüftgelenksregion links:\nDie Knochendichtewerte der Hüftgelenksregion links betragen gesamt 0,801 g/cm² Calziumhydroxylapatit (entspricht einem T-Wert von -1,8).",
        "Region\tBMD\tT-Score\tZ-Score\nLWS\t0,912\t-2,1\t-0,4\nFemur\t0,801\t-1,8\t-0,2",
        "LWS:\nDie gemittelte Knochendichte beträgt 0.912 g/cm² Calziumhydroxylapatit, entsprechend 96 % des altersentsprechenden Normwerts bei einem Z-Wert von -0.4.\n\n"
        "FRAX:\nDie FRAX-Bestimmung ist für das Patientenalter (17 J.) nicht validiert.")
TEXT = ("Ergebnis:\nOsteopenie bei beeinträchtigter Mikroarchitektur. In Anlehnung an die Manitoba-Studie entspricht dies einer Risikogruppe B1.",
        "Ergebnis:\nBeurteilung anhand des Z-Werts (Vergleich mit Gleichaltrigen), da unter 50 Jahren der T-Wert nicht aussagekräftig ist (ISCD).\nAltersentsprechende Knochendichtewerte.",
        "Ergebnis: Osteopenie.", "Beurteilung:\n1. Osteopenie der LWS.\n2. Erhöhtes Frakturrisiko.\n\nKontrolle in 2 Jahren")
SAGEN = ("Ersetze 0.912 durch 0.5.", "Ersetze T-Wert durch Z-Wert.", "Streiche LWS.", "Streiche 78 %.", "Streiche den Satz mit Hüftfraktur.", "T-Wert minus 4.", "Der T-Wert der LWS beträgt minus 3,5.",
         "BMD 0,5 g/cm².", "FRAX 30 %.", "TBS 1,4.", "Ersetze Die durch Keine.", "Ersetze Knochendichte durch Dichte.", "Normale Knochendichte.", "Korrigiere Punkt 1: T-Wert minus 4.", "Streiche Punkt 1.",
         "Füge bei Trabekelscore normal an.", "Statt Femur Hüfte.", "Kontrolle in einem Jahr.", "Zusätzlich Spondylose der LWS.", "Ersetze Osteopenie durch Osteoporose.", "Befund neu.", "Befund neu. Osteopenie.")
n = rot = 0
for j, (t, k, e) in enumerate(itertools.product(KOPF, MESS, TEXT)):
    text = f"{t}\n\n{k}\n\n{e}"
    st0 = lauf(DEXA, [], text)
    mess = [z for z in k.split("\n") if z.strip()]
    for s in SAGEN[j % 3::3]:                          # jede Form mit einem Drittel der Diktate, jedes Diktat an 16 Formen
        x = lauf(DEXA, dik(s), text)
        v = ohne_pruef(x["text"]).replace("## ", "").split("\n")
        i = [v.index(z) if z in v else -1 for z in dict.fromkeys(mess)]
        ok = -1 not in i and i == sorted(i) and t.replace("## ", "").split("\n")[0] in v and "Trabekelscore normal" not in ohne_pruef(x["text"])
        if s.startswith(("T-Wert", "Der T-Wert", "BMD", "FRAX", "TBS", "Streiche 78", "Ersetze 0.912", "Füge")):
            ok = ok and ohne_pruef(x["text"]) == st0["text"] and F.nachdiktat_eol(x["nachdiktat"], x["text"])["aktion"] == "nichts"
        n, rot = n + 1, rot + (not ok)
        if not ok and rot <= 6:
            check(f"B „{s}“ bei {k[:20]!r} / {e[:30]!r}", False, x["text"])
check(f"B Knochendichte: Messwerte bleiben ({n} Diktate, {len(KOPF) * len(MESS) * len(TEXT)} Briefformen)", rot == 0, rot)

T = lauf(DEXA, [])["text"]
fest = T.split("## Ergebnis")[0].rstrip().split("\n")
n = rot = 0
for pos, s in zip(range(0, len(T) + 1, 3), itertools.cycle(("minus 3", "Regelrechte Lagerung.", "Links", "Normal"))):
    x = ohne_pruef(lauf(DEXA, [{"art": "cursor", "text": s, "pos": pos, "gesehen": T}])["text"]).split("\n")
    it = iter(x)
    ok = all(z in it for z in fest)
    n, rot = n + 1, rot + (not ok)
    if not ok and rot <= 4:
        check(f"B Cursor {pos} „{s}“", False, x)
check(f"B Cursorstellen ({n}): keine gesperrte Zeile ändert sich", rot == 0, rot)
marken = [z for z in fest if z.strip() and not z.startswith("## Befund")] + ["T-Wert von -2.1.\nDie Veränderung", "3.9 %.\n\n## Ergebnis\nOsteopenie"]
ist = [ohne_pruef(lauf(DEXA, [{"art": "ersetzen", "alt": z.replace("## ", ""), "nr": 0, "text": "Anders"}])["text"]) for z in marken]
check(f"B Markierung über Gesperrtes ({len(marken)}): nichts geändert", all(x == T for x in ist), [m for m, x in zip(marken, ist) if x != T])

# ── C Knochendichte: passt das Diktat zu den Werten? (T −2,1 und −1,7, TBS 1,254, Veränderung −4,0 %) ──
for s, ok in (("Osteoporose der LWS.", None), ("Normale Knochendichte.", False), ("Keine Osteoporose.", None), ("Keine Osteopenie.", False), ("Zunahme der Knochendichte der LWS.", False),
              ("Abnahme der Knochendichte der LWS.", True), ("T-Wert der LWS minus 2,1.", True), ("T-Wert der LWS minus 1,7.", False), ("T-Wert des Femur minus 1,7.", True),
              ("Normale Mikroarchitektur.", False), ("Beeinträchtigte Mikroarchitektur.", True), ("Veränderung zum Vorwert minus 4,0 %.", True), ("Veränderung zum Vorwert minus 9 %.", False),
              ("Antiresorptive Therapie empfohlen.", True), ("Erhöhtes Frakturrisiko.", True)):
    x = lauf(DEXA, dik(s), DEXA["bestand"]["text"].split("\n\nErgebnis:")[0] + "\n\nErgebnis:\nBeurteilung folgt.")["text"]
    with F._eingesetzt():
        w = ND.nds.messwerte(DEXA["bestand"]["text"].split("\n"))
        g = ND.nds.dexa_widerspruch(s, w)
    if ok is not None:
        check(f"C „{s}“: {'eingefügt' if ok else 'nichts geändert, Hinweis'}", (s in x.split("Beurteilung folgt.")[1].split("⚠")[0] and not g) if ok else ("nicht eingefügt" in x and bool(g)), (x, g))
    else:
        check(f"C „{s}“: kein Widerspruch zu den Werten", not g, g)
x = lauf(DEXA, dik("Ersetze Osteopenie durch Osteoporose."))
check("C Osteoporose bei T −2,1: gilt, mit Hinweis", "Osteoporose bei beein" in x["text"] and any("bitte prüfen" in h for h in x["hinweise"]), x["hinweise"])

# ── D EOL: auch von Hand ist Gesperrtes zu ──
st = lauf(DEXA, [])
eol = lambda st, t: F.nachdiktat_eol(st["nachdiktat"], t)  # noqa: E731
for was, t in (("Wert geändert", T.replace("-2.1", "-3.1")), ("Zeile gelöscht", T.replace("TBS:\n", "")), ("Ziffer angehängt", T.replace("1.254.", "1.2549."))):
    e = eol(st, t)
    check(f"D Knochendichte von Hand, {was}: EOL legt nichts ab", e["aktion"] == "gesperrt" and "Messwerte" in e["hinweis"], e)
check("D Beurteilung von Hand: geht", eol(st, T.replace("Osteopenie", "Geringe Osteopenie"))["aktion"] == "korrektur")
st = lauf(ZWEI, [])
check("D Zweitbefunder von Hand geändert: EOL legt nichts ab", eol(st, st["text"].replace("Beispiel", "Anders"))["aktion"] == "gesperrt")
check("D übriger Brustbefund von Hand: geht", eol(st, st["text"].replace("Symmetrisches", "Dichtes"))["aktion"] == "korrektur")
x = lauf(DEXA, dik("Befund neu. Osteopenie."))
e = eol(x, x["text"])
check("D „Befund neu“ bei der Knochendichte: EOL meldet „neu“", e["aktion"] == "korrektur" and e["korrektur"]["art"] == "neu", e)
hand = T.replace("Osteopenie", "Geringe Osteopenie")
x = lauf(DEXA, dik("Kontrolle in 2 Jahren."), basis=hand)["text"]
check("D von Hand geändert, dann diktiert", x == hand + "\nKontrolle in 2 Jahren.", x)

x = ohne_pruef(lauf(DEXA, dik("Befund neu. Osteopenie der LWS."), T.replace("## ", "").replace("\n\nBefund\n", "\n\n").split("Ergebnis")[0] + "Ergebnis: Osteoporose.")["text"])
check("D „Befund neu“, Ergebnis stand in einer Zeile", x.split("Ergebnis")[1].split() == [":", "Osteopenie", "der", "LWS."], x[-200:])

# ── E Schalter, Brücke, kp ──
for fall in (MAMMO, MASO, DEXA, KOMBI):
    for ev in ([], dik("BI-RADS 2."), dik("Osteopenie.")):
        check(f"E kp unverändert: {fall['id']} ({len(ev)})", lauf(fall, ev, kz="kp", ue="kp") == contextvars.copy_context().run(F.nur_befund, ev, [dict(x) for x in fall["leistungen"]], None, kuerzel="kp", uebung="kp"))
with F._eingesetzt():
    import cas_auftrag as ca
    import config
    feld = S.bestand_feld(MAMMO)
    check("E Ordi: Standard aus", ND.nds.AN_ORDI == [] and config.Config().nachdiktat_mamma_dexa == [] and not ND.nds.an("rg", False))
    with tempfile.TemporaryDirectory() as td:
        for wert, soll in (("", []), ("aus", []), ("rg", ["rg"]), ("alle", ["*"])):
            p = pathlib.Path(td) / "c.ini"
            p.write_text(f"[SETTINGS]\nNACHDIKTAT = rg\nNACHDIKTAT_MAMMA_DEXA = {wert}\n", encoding="utf-8")
            c = config.load_config(str(p))
            check(f"E config.ini NACHDIKTAT_MAMMA_DEXA = {wert or '(leer)'}", list(c.nachdiktat_mamma_dexa) == soll and list(c.nachdiktat) == ["rg"], c.nachdiktat_mamma_dexa)
    for name, a, b, zusage, soll in (("nur NACHDIKTAT (04.01.)", ["rg"], [], True, False), ("beide, Brücke ohne Zusage", ["rg"], ["rg"], False, False),
                                     ("nur der neue Schalter", [], ["rg"], True, False), ("beide mit Zusage", ["rg"], ["rg"], True, True)):
        ND.AN_ORDI, ND.nds.AN_ORDI = a, b
        try:
            x = ca.mit_bestand([dict(y) for y in MAMMO["leistungen"]], dict(feld, mamma_dexa=zusage), "rg", False)[1]
            knie = SOLL["ND-OEFFNEN"]
            y = ca.mit_bestand([dict(y) for y in knie["leistungen"]], S.bestand_feld(knie), "rg", False)[1]
        finally:
            ND.AN_ORDI, ND.nds.AN_ORDI = [], []
        check(f"E Ordi, {name}: Brust {'an' if soll else 'wie bisher'}, übriges Nachdiktat unabhängig", bool(x) is soll and bool(y) is bool(a), (bool(x), bool(y)))

# ── F EXE-Sitzung = Übung ──
alle = [f for i, f in SOLL.items() if i.startswith(("ND-MAMMO", "ND-MASO", "ND-DEXA", "ND-CURSOR-MA", "ND-CURSOR-DEXA"))]
rot = []
with F._eingesetzt():
    for fa in alle:
        s = O.sitzung([dict(x) for x in fa["leistungen"]], bestand=fa["bestand"])
        for ev in fa["ereignisse"]:
            if ev["art"] == "cursor":
                s.cursor_festhalten(ev["pos"], s.stand.text)
                s.ereignis({"art": "diktat", "text": ev["text"]}, s.stand.text)
            else:
                s.ereignis(dict(ev), s.stand.text)
        i = getattr(s.stand, "nachdiktat", None) or {}
        if S.norm(O.feld(s)) != S.norm(fa["soll"]) or F.nachdiktat_eol(i, O.feld(s))["aktion"] != fa["soll_eol"]:
            rot.append((fa["id"], O.feld(s)))
check(f"F EXE-Sitzung = Übung: {len(alle)} Fälle", len(alle) >= 30 and not rot, rot)

# ── H Abnahme am echten Brief 02.01.2027 (kaiscribe-nachdiktat-mamma-dexa-n2-ordi) ──
CAS = "Densitometrie(Knochendichtemessung)"
_k = KOMBI["bestand"]["text"]
_i = re.search(r"\n\s*\n(?:## )?Osteodens", _k).start()
MIT_CAS = _k[:_i] + "\n" + CAS + _k[_i:]                       # so steht es im Brief: CAS stellt die Leistungszeile vor den DEXA-Teil
for ev, da in ((("LWS: Geringe Spondylose.",), "Geringe Spondylose."), (("LWS: Kontrolle in 1 Jahr.",), "Kontrolle in 1 Jahr."), (("Befund neu.", "Geringe Spondylose."), "Geringe Spondylose.")):
    x = ohne_pruef(lauf(KOMBI, dik(*ev), MIT_CAS)["text"]).split("\n")
    vor = x[x.index(CAS) - 1] if CAS in x else None
    check(f"H Zeile von CAS bleibt wörtlich, ohne Nummer: {ev[-1]}", x.count(CAS) == 1 and vor == da and not any(re.match(r"\d+\. Densito", z) for z in x), x)
x = lauf(KOMBI, dik("Streiche Densitometrie."), MIT_CAS)["text"]
check("H Zeile von CAS lässt sich nicht streichen", CAS in x and "nicht gefunden" in x, x[-200:])
for vorn in ((), ("Befund neu.",)):
    for s in ("Kontrolle in 1 Jahr.", "Erhöhtes Frakturrisiko."):
        x = ohne_pruef(lauf(KOMBI, dik(*vorn, f"Knochendichte: Osteopenie. {s}"), MIT_CAS)["text"])
        check(f"H im selben Zug gehört der nächste Satz zur Knochendichte ({'neu' if vorn else 'Änderung'}): {s}",
              x.count(s) == 1 and x.rstrip().endswith("Osteopenie.\n" + s), x[-160:])
x = ohne_pruef(lauf(KOMBI, dik("Befund neu.", "Knochendichte: Osteopenie. Geringe Spondylose."), MIT_CAS)["text"])
check("H … eine Diagnose der Wirbelsäule nicht", x.index("Geringe Spondylose.") < x.index(CAS) and x.rstrip().endswith("Osteopenie."), x[-160:])
for s in ("Zusätzlich Kyphose.", "Geringe Verschlechterung.", "Keine Änderung."):
    for fall, t in ((KOMBI, MIT_CAS), (DEXA, None)):
        x = ohne_pruef(lauf(fall, dik(f"Knochendichte: {s}"), t)["text"])
        check(f"H „Knochendichte: {s}“ verschwindet nicht ({fall['id']})", x.rstrip().endswith(s), x[-160:])
x = lauf(DEXA, dik("Knochendichte: Geringe Besserung."))["text"]
check("H … gegen den Messwert nur ein Hinweis", "Geringe Besserung." not in ohne_pruef(x) and "passt nicht zu den Messwerten" in x, x[-200:])

# ── G Übungsdienst: Beispieltag, vorhandene Tage unberührt ──
with tempfile.TemporaryDirectory() as td:
    basis = pathlib.Path(td) / "basis"
    basis.mkdir()
    (basis / "konten.json").write_text(json.dumps({"rg": K.kennwort_hash("x-1")}))
    TAG = "20991213"
    ids = NB.bauen(str(basis), TAG, satz="mamma-dexa")
    check("G Beispieltag: je Untersuchung mindestens zwei Fälle", len(ids) >= 6 and all(sum(w in t for t in ids.values()) >= 2 for w in ("Mammographie", "Brust-Ultraschall", "Knochendichte")), ids)
    d = D.Dienst(str(basis), ablage=str(pathlib.Path(td) / "a"))
    d.ks_prog = str(ROOT / "source_code")
    for rh, (sid, titel) in zip(ids, NB.SAETZE["mamma-dexa"]):
        fa, b = SOLL[sid], d.bestand(TAG, rh, "rg")
        st = d.nur_befund(TAG, rh, [dict(e) for e in fa["ereignisse"]], kuerzel="rg", bestand=b["text"])
        hin = " | ".join(st["hinweise"])
        check(f"G Dienst = Soll: {titel}", st["nachdiktat"]["aktiv"] and S.norm(st["text"]) == S.norm(fa["soll"]) and all(h in hin for h in fa.get("soll_hinweise") or []), (st["text"], hin))
        neu, hin, code = d.nachdiktat_abgabe(TAG, rh, "rg", st["text"], [dict(e) for e in fa["ereignisse"]], "", None, None, b["text"])
        check(f"G EOL {titel}", (bool(neu), code) == (fa["soll_eol"] == "korrektur", 200), (neu, hin, code))

print("\nALLE GRÜN" if not fails else f"\n{fails} ROT")
sys.exit(1 if fails else 0)
