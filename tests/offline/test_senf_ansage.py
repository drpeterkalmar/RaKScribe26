"""Gate kaiscribe-senf-ansage-prueffaelle-n1 (Auftrag Georg Riegler 28.12.2026): Vorschlag per Diktat kürzen und „Standardbeschreibung
übernehmen“. Wortlaute stehen als Soll-Fälle SA-…; hier: Sprechvarianten, Gegenproben, absichtlich falsche KI-Antworten, von Hand
geänderter Befund, Rückgängig, Ordi/kp unverändert. Erfundene Diktate, kein Modell.
Aufruf: python3 tests/offline/test_senf_ansage.py"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/uebung"))
import befund_kette as BK  # noqa: E402
import soll_faelle as SF  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else str(detail)[:900])
    fails += (not ok)


F = BK.fassung(str(ROOT / "source_code"))
FAELLE = {f["id"]: f for f in SF.faelle_lesen() if f["id"].startswith("SA-")}
KNIE, BECKEN, THORAX, LWS = (FAELLE["SA-" + i] for i in ("EIN-WEGLASSEN", "STD-SENF-SEITE", "EIN-HALBSATZ", "STD-HOEHE"))
BECKEN = dict(BECKEN, leistungen=FAELLE["SA-STD-OHNE-SEITE"]["leistungen"])
teil1 = lambda t: t.split("## Ergebnis")[0]  # noqa: E731
erg = lambda t: t.split("## Ergebnis", 1)[1] if "## Ergebnis" in t else ""  # noqa: E731


def lauf(fall, texte, uebung=False, antwort=None, q="fall", kz="rg", basis="", senf="fall"):
    """→ Stand; uebung=False: regelbasierter Weg, „rg“: ganzes Diktat mit antwort(prompt) als KI."""
    ant = {}
    for _ in range(6):
        st = F.nur_befund([{"art": "diktat", "text": t} for t in texte], [dict(x) for x in fall["leistungen"]], None, kuerzel=kz,
                          senf=fall.get("senf") if senf == "fall" else senf, antworten=ant, uebung=uebung, basis=basis, texte=fall["texte"] if q == "fall" else q)
        offen = [p for p in st["prompts"] if p["id"] not in ant]
        if not offen:
            return st
        for p in offen:
            ant[p["id"]] = antwort(p["prompt"]) if antwort and p.get("ganz") else SF.attrappe(p["prompt"])
    return st


def alles(st):
    return st["text"] + " | " + " | ".join(st["hinweise"])


ANSAGE = re.compile(r"standard-?\s?beschreib|standardtext|weglass|lass\s|streich|entfern|übernehm|übernimm|verwende|einsetzen|einarbeit", re.I)

# ── A Sprechvarianten: Vorschlag kürzen ──
for verb in ("einarbeiten", "übernehmen"):
    for t in ("Entferne den Gelenkerguss.", "Streiche Gelenkerguss.", "Lösche den Erguss.", "Den Gelenkerguss weglassen.", "Gelenkerguss bitte streichen.",
              "Lass den Gelenkerguss weg.", "Bitte entferne den Gelenkerguss.", "Den kleinen Gelenkerguss entfernen.", "Nimm den Gelenkerguss raus."):
        st = lauf(KNIE, [f"Vorschlag 1 {verb}.", t])
        check(f"A1 {verb}: {t}", "erguss" not in st["text"].lower() and "Recessus" not in st["text"] and "onarthrose" in st["text"] and "Zysten" in st["text"]
              and not ANSAGE.search(st["text"]), st["text"])
    for t in ("Streiche subchondral.", "Das Wort subchondral weglassen.", "Entferne das Wort subchondral."):
        st = lauf(KNIE, [f"Vorschlag 1 {verb}.", t])
        check(f"A2 {verb}, einzelnes Wort: {t}", "subchondralen" not in erg(st["text"]) and "mit kleinen Zysten" in st["text"] and "erguss" in st["text"].lower(), st["text"])
    for t in ("Streiche Vorschlag 2.", "Vorschlag 2 weglassen.", "Vorschlag 2 streichen.", "Lass Vorschlag 2 weg."):
        st = lauf(KNIE, [f"Vorschlag 1 und 2 {verb}.", t])
        check(f"A3 {verb}, ganzer Punkt: {t}", "poplitea" not in st["text"] and "onarthrose" in st["text"] and "erguss" in st["text"].lower()
              and not ANSAGE.search(st["text"]), st["text"])
st = lauf(KNIE, ["Vorschlag 1 einarbeiten.", "Streiche Zysten und Gelenkerguss."])
check("A4 zwei auf einmal", "Zysten" not in st["text"] and "erguss" not in st["text"].lower() and "onarthrose" in st["text"], st["text"])
st = lauf(KNIE, ["Vorschlag 1 einarbeiten.", "Streiche Gonarthrose."])
check("A5 Diagnose mit Anhang: beides weg, Prüfhinweis neben dem Befund", "onarthrose" not in st["text"] and "Zysten" not in st["text"]
      and any("Zysten" in h and "bitte prüfen" in h for h in st["hinweise"]), alles(st))
a = lauf(KNIE, ["Vorschlag 1 einarbeiten."])
check("A6 Rückgängig holt das Gestrichene und den Hinweis zurück", lauf(KNIE, ["Vorschlag 1 einarbeiten.", "Streiche Gonarthrose.", "Rückgängig."])["text"] == a["text"]
      and not lauf(KNIE, ["Vorschlag 1 einarbeiten.", "Streiche Gonarthrose.", "Rückgängig."])["hinweise"])
st = lauf(KNIE, ["Vorschlag 1 einarbeiten.", "Hydrozele weglassen."])
check("A7 nicht vorhanden: Befund bleibt, Prüfhinweis neben dem Befund", "onarthrose" in st["text"] and "nicht gefunden" not in st["text"]
      and any("nicht gefunden" in h for h in st["hinweise"] + [x["grund"] for x in st.get("nicht") or []]), alles(st))

with F._eingesetzt():
    import befund_texte as bt
    import nur_befund as nb
    for t in ("Zustand nach Entfernen des Osteosynthesematerials.", "Osteosynthesematerial wurde entfernt.", "Die Zyste ist nicht mehr abgrenzbar.", "Prüfzeile löschen.",
              "Streiche Punkt 2.", "Flaches Gewölbe, streifige Zeichnung.", "Der Weg des Katheters regelrecht.", "Herausnehmbarer Zahnersatz.", "Raumforderung heraus nicht beurteilbar."):
        check(f"A8 bleibt Diktat: {t}", bt.weglassen(t) == t, bt.weglassen(t))
    S = "Geringe Osteochondrose L4/L5 mit Verschmälerung des Zwischenwirbelraums, kleinen Randzacken und Vakuumphänomen."
    K = "Mäßige Spondylosis deformans der BWS mit linksbetonten, grob verkalkten Spondylophyten."
    for satz, was, soll in (
            (S, "Randzacken", "Geringe Osteochondrose L4/L5 mit Verschmälerung des Zwischenwirbelraums und Vakuumphänomen."),
            (S, "Vakuumphänomen", "Geringe Osteochondrose L4/L5 mit Verschmälerung des Zwischenwirbelraums und kleinen Randzacken."),
            (S, "Verschmälerung des Zwischenwirbelraums", "Geringe Osteochondrose L4/L5 mit kleinen Randzacken und Vakuumphänomen."),
            (K, "die verkalkten Spondylophyten", "Mäßige Spondylosis deformans der BWS mit linksbetonten Spondylophyten."),
            (K, "linksbetont", "Mäßige Spondylosis deformans der BWS mit grob verkalkten Spondylophyten."),
            (K, "die Spondylophyten", "Mäßige Spondylosis deformans der BWS."),
            ("Verkalkte Spondylophyten L3.", "verkalkte Spondylophyten", ""),
            ("Gefäßverkalkungen der Aorta abdominalis und der Iliacalgefäße.", "Iliacalgefäße", "Gefäßverkalkungen der Aorta abdominalis."),
            ("Gefäßverkalkungen der Aorta abdominalis und der Iliacalgefäße.", "Aorta abdominalis", "Gefäßverkalkungen der Iliacalgefäße."),
            ("Aortensklerose, geringe Kardiomegalie und Zwerchfellhochstand rechts.", "Kardiomegalie", "Aortensklerose und Zwerchfellhochstand rechts."),
            ("Kleiner Gelenkerguss und geringe Gonarthrose.", "Erguss", "Geringe Gonarthrose."),
            ("Das Herz ist linksbetont vergrößert.", "linksbetont", "Das Herz ist vergrößert."),
            ("Fraktur der 10. Rippe links mit geringer Stufenbildung.", "Stufenbildung", "Fraktur der 10. Rippe links."),
            ("Kleiner Gelenkerguss.", "Zyste", "Kleiner Gelenkerguss.")):
        ist = nb.streichen_satz(satz, was, satz)[0]
        check(f"A9 „{was}“ aus „{satz[:45]}…“", ist == soll, ist)

    # ── B Ansage „Standardbeschreibung“ verstehen ──
    for t, x in (("Für die geringe Spondylose bitte die Standardbeschreibung übernehmen.", "die geringe Spondylose"), ("Bei der Spondylose Standardtext nehmen.", "der Spondylose"),
                 ("Standardbeschreibung für die Spondylose L3/L4 einsetzen.", "die Spondylose L3/L4"), ("Verwende für die Spondylose die Standard Beschreibung.", "die Spondylose"),
                 ("Setze die Standardbeschreibung für die Spondylose ein.", "die Spondylose"), ("Übernimm bitte die Standardbeschreibung für die Spondylose.", "die Spondylose"),
                 ("Für die Spondylose bitte die Beschreibung übernehmen.", "die Spondylose"), ("Geringe Spondylose, Standardbeschreibung.", ""), ("Bitte die Standardbeschreibung verwenden.", "")):
        m = bt._std_finden(t)
        check(f"B1 {t}", m is not None and m[2] == x, m)
    check("B2 Beugung nach dem Hauptwort", [bt._nominativ(x) for x in ("den kleinen Gelenkerguss", "die geringen SI-Gelenksarthrosezeichen", "der mäßigen Spondylose L3/L4", "Spondylose")]
          == ["Kleiner Gelenkerguss", "Geringe SI-Gelenksarthrosezeichen", "Mäßige Spondylose L3/L4", "Spondylose"])
    bt.QUELLE.set(None)
    ev = [{"art": "diktat", "text": "Für die Spondylose die Standardbeschreibung übernehmen. Erguss weglassen."}]
    check("B3 ohne bestätigte Texte (Ordi, kp) wird nichts umgeschrieben", bt.ansagen(ev, "LWS") == (ev, []))

BESCHR = "Randunregelmäßigkeiten der Gelenkflächen mit angrenzender Sklerosezone an den SI-Gelenken"
for t, grad, seite in (("Für die geringe SI-Gelenksarthrose bitte die Standardbeschreibung übernehmen.", "Geringe", ""), ("Standardbeschreibung für die mäßige SI-Gelenksarthrose rechts einsetzen.", "Mäßige", " rechts"),
                       ("Für die SI-Gelenksarthrose Standardbeschreibung verwenden.", "", "")):
    st = lauf(BECKEN, [t], senf=None)
    check(f"B4 {t}", f"{(grad + ' ' + BESCHR) if grad else BESCHR}{seite}." in st["text"] and f"SI-Gelenksarthrose{seite}." in erg(st["text"]) and not ANSAGE.search(st["text"])
          and (seite or not re.search(r"SI-Gelenk\S*\s(?:rechts|links|beidseits)", st["text"])), st["text"])
for t, soll in (("Für die SI-Gelenksarthrosezeichen bitte die Standardbeschreibung übernehmen.", f"Geringe {BESCHR} beidseits."), ("Für die mäßigen SI-Gelenksarthrosezeichen bitte die Standardbeschreibung übernehmen.", f"Mäßige {BESCHR} beidseits."),
                ("Für die SI-Gelenksarthrosezeichen links bitte die Standardbeschreibung übernehmen.", f"Geringe {BESCHR} links.")):
    st = lauf(BECKEN, ["Vorschlag 2 übernehmen.", "Becken. " + t])
    check(f"B5 Angaben der Ansage vor denen des Vorschlags: {t}", soll in st["text"] and st["text"].count("SI-Gelenk") == 2, st["text"])
st = lauf(KNIE, ["Vorschlag 1 übernehmen.", "Für den Gelenkerguss die Standardbeschreibung übernehmen."])
check("B6 der übrige Vorschlag bleibt", "Kleine Weichteilverdichtung im Recessus suprapatellaris." in st["text"] and "Geringe mediale Gonarthrose mit kleinen subchondralen Zysten." in st["text"], st["text"])
a = lauf(BECKEN, ["Vorschlag 2 übernehmen."])["text"]
check("B7 Rückgängig: wieder der Vorschlag 1:1", lauf(BECKEN, ["Vorschlag 2 übernehmen.", "Für die SI-Gelenksarthrose die Standardbeschreibung übernehmen.", "Rückgängig."])["text"] == a, a)
st = lauf(LWS, ["Mäßige Osteochondrose L4/L5. Für die Osteochondrose die Standardbeschreibung übernehmen."])
check("B8 schon diktiert: nichts doppelt", erg(st["text"]).count("steochondrose") == 1 and not st["hinweise"], alles(st))

# ── C ohne bestätigten Satz ──
offen = json.loads(json.dumps(BECKEN["texte"]))
for z in offen["texte"]:
    z["aktiv"] = False
st = lauf(BECKEN, ["Für die geringe SI-Gelenksarthrose bitte die Standardbeschreibung übernehmen."], senf=None, q=offen)
check("C1 Satz in der Liste, aber nicht bestätigt: Name wie gesagt, Prüfhinweis", "Geringe SI-Gelenksarthrose." in teil1(st["text"]) and "Randunregel" not in st["text"]
      and any("keine bestätigte Standardbeschreibung" in h for h in st["hinweise"]) and "bestätigte" not in st["text"], alles(st))
st = lauf(KNIE, ["Für die Gonarthrose bitte die Standardbeschreibung übernehmen."], senf=None)
check("C2 Arthrose ohne Grad: Prüfhinweis statt geratenem Text", any("braucht den Grad" in h for h in st["hinweise"]) and "Osteophyt" not in st["text"], alles(st))
st = lauf(KNIE, ["Für die geringe Gonarthrose bitte die Standardbeschreibung übernehmen."], senf=None)
check("C3 Arthrose mit Grad: Text der Kellgren-Tabelle, kein Hinweis", "Osteophytenbildung" in teil1(st["text"]) and not st["hinweise"], alles(st))
st = lauf(KNIE, ["Bitte die Standardbeschreibung übernehmen."], senf=None)
check("C4 Ansage ohne Diagnose: nichts im Befund, Prüfhinweis", not ANSAGE.search(st["text"]) and any("nicht verstanden" in h for h in st["hinweise"]), alles(st))

# ── D KI antwortet absichtlich falsch (beide Male) ──
def ki(befund, ergebnis):
    a = json.dumps({"abschnitte": {"A": {"befund": befund, "ergebnis": ergebnis}}, "gehoert": [], "pruefen": []}, ensure_ascii=False)
    return lambda p: a


V, W = "Entferne die grob verkalkten Spondylophyten.", "Grenzwertig breiter Herzschatten."
TH = dict(THORAX, senf=json.loads(json.dumps(THORAX["senf"], ensure_ascii=False).replace("teilweise kantenverbindend", "grob verkalkt")))
st = lauf(TH, ["Vorschlag 1 einarbeiten.", V], "rg", ki([1, 2, 3, 4, W, "Mäßige, grob verkalkte Spondylophyten der mittleren BWS.", 6], [W, "Spondylosis deformans der BWS mit grob verkalkten Spondylophyten."]))
check("D1 Gestrichenes nimmt das Programm heraus", "verkalkt" not in st["text"] and "Spondylosis deformans der BWS" in erg(st["text"]) and "Spondylophyten" in teil1(st["text"]), st["text"])
for verb in ("einarbeiten", "übernehmen"):
    st = lauf(TH, [f"Vorschlag 1 {verb}.", V], "rg", ki([1, 2, 3, 4, 5, "Mäßige Spondylosis deformans der mittleren BWS mit linksbetonten Spondylophyten.", 6], ["Spondylosis deformans der BWS."]))
    check(f"D2 {verb}: vergessener Rest → Prüfhinweis, nie still", W in erg(st["text"]) or any("Herzschatten" in x for x in st["ganzes_diktat"]["pruefen"]), (st["text"], st["ganzes_diktat"]))
st = lauf(KNIE, ["Vorschlag 1 einarbeiten.", "Den Gelenkerguss weglassen."], "rg", ki([1, 2, 3, "Geringe Osteophytenbildung medial mit Gelenksspaltverschmälerung und kleinen subchondralen Zysten.", "Kleiner Gelenkerguss."],
                                                                                     ["Geringe mediale Gonarthrose.", "Kleiner Gelenkerguss."]))
check("D3 KI lässt den ganzen Befund stehen → Programm streicht", "erguss" not in st["text"].lower() and "Recessus" not in st["text"] and "onarthrose" in st["text"], st["text"])
st = lauf(BECKEN, ["Für die geringe SI-Gelenksarthrose bitte die Standardbeschreibung übernehmen."], "rg",
          ki([1, 2, 3, "Geringe SI-Gelenksarthrose beidseits mit Erosionen."], ["Geringe SI-Gelenksarthrose beidseits."]), senf=None)
check("D4 erfundene Seite und Beschreibung → bestätigter Satz ohne Seite", f"Geringe {BESCHR}." in st["text"] and "beidseits" not in st["text"].split("SI-Gelenken")[1] and "Erosion" not in st["text"], st["text"])
st = lauf(KNIE, ["Für die Hoffasche Impingementzone bitte die Standardbeschreibung übernehmen."], "rg", ki([1, 2, 3, "Unschärfe des Hoffaschen Fettkörpers mit Verdichtung."], ["Hoffasche Impingementzone."]), senf=None)
check("D5 ohne bestätigten Satz: Beschreibung der KI kommt nicht hinein", "Fettkörper" not in st["text"] and "Hoffasche Impingementzone." in teil1(st["text"]), st["text"])
st = lauf(KNIE, ["Vorschlag 1 einarbeiten.", "Streiche Gelenkerguss.", "Mäßiger Gelenkerguss."], "rg",
          ki([1, 2, 3, "Geringe Osteophytenbildung medial mit kleinen subchondralen Zysten.", "Mäßiger Gelenkerguss."], ["Geringe mediale Gonarthrose.", "Mäßiger Gelenkerguss."]))
check("D6 später neu diktiert gilt", "Mäßiger Gelenkerguss" in erg(st["text"]), st["text"])

# ── E von Hand geänderter Befund ──
B = ("## Thorax in 2 Ebenen\n\n## Befund\nDas Zwerchfell in normaler Lage. Mäßige Spondylosis deformans der BWS mit linksbetonten, grob verkalkten Spondylophyten. "
     "Kleine Zysten links.\n\n## Ergebnis\n1. Mäßige Spondylosis deformans der BWS.\n2. Kleine Zysten links.")
for name, ue, a in (("Regelweg", False, None), ("KI lässt es stehen", "rg", ki([1, 2, 3], [4, 5])), ("KI streicht zu viel", "rg", ki([1, 3], [4, 5]))):
    st = lauf(THORAX, [V], ue, a, basis=B, senf=None)
    check(f"E1 {name}", "BWS mit linksbetonten Spondylophyten." in st["text"] and "Kleine Zysten links." in erg(st["text"]) and "verkalkt" not in st["text"], st["text"])

# ── E2 „Der/Die … ist …“: die Aussage zum Gestrichenen geht mit, eine weitere Aussage bleibt oder wird gemeldet ──
for satz, was, soll in (("Der CCD-Winkel ist im Normbereich.", "CCD-Winkel", ("", "")),
                        ("Der CCD-Winkel ist im Normbereich, deutliche Coxarthrose links.", "CCD-Winkel", ("Deutliche Coxarthrose links.", "")),
                        ("Der Erguss ist gering und die Bursa ist verdickt.", "Erguss", ("Die Bursa ist verdickt.", "")),
                        ("Die Zysten sowie die Osteochondrose sind unverändert.", "Zysten", ("", "die Osteochondrose sind unverändert"))):
    check(f"E2 {satz}", nb.streichen_satz(satz, was) == soll, nb.streichen_satz(satz, was))

# ── F Ordi (ohne bestätigte Texte) und kp: heutiger Weg ──
for kz in ("rg", "kp"):
    x = lauf(KNIE, ["Vorschlag 1 übernehmen.", "Den Gelenkerguss weglassen."], q=None, kz=kz)["text"]
    check(f"F1 {kz} ohne bestätigte Texte: Ansage wird nicht umgedeutet", "Den Gelenkerguss weglassen." in x, x)

print("\nFEHLER:", fails)
sys.exit(1 if fails else 0)
