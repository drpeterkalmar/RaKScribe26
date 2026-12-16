"""Gate kaiscribe-diagnose-beschreibung-n1 – „Diagnose diktiert → Beschreibung“ (Georg Riegler 16.12.2026, Regel-Register
„diagnose-beschreibt“: „Wir sagen diagnose und du beschreibst. Bei jeder Untersuchung“ – „Das darf auch nie wieder raus!!!“).

 A  Soll-Fälle (tests/offline/beschreibung_faelle.json, aufgezeichnet mit tools/beschreibung_probe.py gegen Claude):
    jede Antwort wird ohne Netz abgespielt, das Soll (Wortlaut drin / nicht drin, Ergebnis unverändert) muss halten
 B  Deterministische Prüfung: Grad schärfer/anders, Seite/Zahl unbelegt, nicht diktierter Befund, diktierter/fester
    Satz geändert, Diagnose ohne Beschreibung gestrichen, Diagnose-Name im Befundtext → verworfen + Hinweis
 C  Ablauf: ohne Antwort → prompts (Text ohne KI), ohne KI → Hinweisleiste, antworten=None → Schritt aus (alte Aufrufer)
 D  llm_anbieter: fester Anfang bis vor <abschnitt> (Cache, keine Patientendaten), keine Pflicht-Platzhalter, maskiert
 E  Kurze Diagnosen gehen nicht mehr verloren (Hallux valgus, Fersensporn) und kommen ins Ergebnis
Aufruf: python3 tests/offline/test_diagnose_beschreibung.py"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "uebung"))
sys.path.insert(0, str(ROOT / "tools"))
import befund_kette as BK  # noqa: E402
import beschreibung_probe as P  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅ " if ok else "❌ ") + name + ("" if ok else f"  → {str(detail)[:900]}"))
    fails += 0 if ok else 1


F = BK.fassung(str(ROOT / "source_code"))
daten = json.loads((ROOT / "tests" / "offline" / "beschreibung_faelle.json").read_text(encoding="utf-8"))

# ── A Soll-Fälle abspielen ──
ids = {f["id"] for f in daten["faelle"]}
check("A0 alle Soll-Fälle des Briefs aufgezeichnet", {f["id"] for f in P.FAELLE} <= ids, {f["id"] for f in P.FAELLE} - ids)
for fall in daten["faelle"]:
    roh = fall["antworten"]
    v, st, gespielt = P.rechnen(F, fall, lambda p, i, roh=roh: roh[i] if i < len(roh) else "{}")
    fehler = P.bewerten(fall, v, st, gespielt)
    check(f"A {fall['id']}", not fehler and len(gespielt) == len(roh), fehler or f"{len(gespielt)} ≠ {len(roh)} Aufrufe")

# ── B/C/D mit dem Modul der Fassung ──
with F._eingesetzt():
    import beschreibung as bs  # noqa: E402
    import llm_anbieter as la  # noqa: E402
    import nur_befund as nb  # noqa: E402

    S = [{"nr": 1, "art": "NORMAL", "text": "Der Gelenkspalt ist allseits normal weit."},
         {"nr": 2, "art": "DIAGNOSE", "text": "Geringe Gonarthrose."},
         {"nr": 3, "art": "DIKTIERT", "text": "Medial Osteophyten."},
         {"nr": 4, "art": "FEST", "text": "Kellgren-Lawrence Grad 2 (IB Lab)."}]
    D = ["Geringe Gonarthrose.", "Medial Osteophyten."]
    T = "Kniegelenk rechts in 2 Ebenen"

    def pr(ers=(), erg=()):
        return bs.pruefen({"ersetzen": [{"nr": n, "neu": t} for n, t in ers],
                           "ergaenzen": [{"nach": n, "neu": t} for n, t in erg]}, S, ["Geringe Gonarthrose."], D, T)

    ok_text = "Geringe Osteophytenbildung mit geringer Gelenksspaltverschmälerung und geringer Randzuschärfung."
    check("B1 K&L-Deskriptor des diktierten Grades ok", pr([(2, ok_text)])[0], pr([(2, ok_text)]))
    check("B2 Grad schärfer → verworfen", pr([(2, "Mäßiggradige Gelenksspaltverschmälerung mit multiplen Osteophyten.")])
          == (False, "Grad nicht wie diktiert"))
    check("B3 Seite nicht diktiert (links bei rechts) → verworfen", pr([(2, "Geringe Gelenksspaltverschmälerung links.")])
          == (False, "Seite nicht belegt"))
    check("B4 Zahl nicht diktiert → verworfen", pr([(2, "Geringe Gelenksspaltverschmälerung auf 3 mm.")])
          == (False, "Zahl nicht belegt"))
    check("B5 Erguss/Fraktur/Verkalkung nicht diktiert → verworfen", all(
        pr([(2, t)]) == (False, "Befund nicht diktiert") for t in (
            "Geringe Gelenksspaltverschmälerung mit Gelenkerguss.", "Geringe Osteophyten, Fissur am Tibiakopf.",
            "Geringe Osteophyten mit periartikulärer Verkalkung.")))
    check("B6 diktierter bzw. fester Satz geändert → verworfen", pr([(3, "Medial Osteophyten und Sklerose.")])[0] is False
          and pr([(4, "")])[0] is False)
    check("B7 Diagnose ohne Beschreibung gestrichen → verworfen (ohne eigene Beschreibung)",
          bs.pruefen({"ersetzen": [{"nr": 2, "neu": ""}], "ergaenzen": []}, S[:2], [], ["Geringe Gonarthrose."], T)
          == (False, "Diagnose gestrichen ohne Beschreibung"))
    check("B7b … mit eigener diktierter Beschreibung erlaubt (nichts doppelt)", pr([(2, "")])[0])
    check("B8 Diagnose-Name im Befundtext → verworfen", pr([(2, "Geringe Gonarthrose mit Osteophyten.")])
          == (False, "Diagnose-Name im Befundtext"))
    check("B9 Normalsatz streichen/einschränken ok", pr([(1, ""), (2, ok_text)])[0])
    check("B10 unlesbar / Form → verworfen", bs.pruefen(bs.antwort_lesen("Gerne! Hier"), S, [], D, T)[0] is False
          and pr([(2, "## Titel\nneu.")])[0] is False and pr([(2, "ohne Punkt")])[0] is False)
    check("B11 Antwort mit ```json-Zaun lesbar", bs.antwort_lesen('```json\n{"ersetzen": [], "ergaenzen": []}\n```')
          == {"ersetzen": [], "ergaenzen": []})

    # C0 feste K&L-Regel des klassischen Wegs (Fähigkeiten-Parität) – ohne KI, deterministisch
    leist = P.KNIE_R
    n = F._normal(leist, None, None, "rg")
    ctx = F.kontext(leist, None, lambda _p: "", None, "rg")
    kl = nb.fall_rendern(n[1].intern, [{"art": "diktat", "text": "Mäßiggradige Gonarthrose."}], F.templates, ctx.cas, [])
    check("C0 K&L ohne KI: Standardsatz Grad 3 im Befund, Diagnose-Name raus, Ergebnis mit Seite + K&L-Klammer",
          "Mäßiggradige Gelenksspaltverschmälerung mit multiplen Osteophyten und subchondraler Sklerosierung." in P._bef(kl.text)
          and "Gonarthrose" not in P._bef(kl.text)
          and P._erg(kl.text) == "Mäßiggradige Gonarthrose rechts (Arthrose Grad 3 nach Kellgren & Lawrence).", kl.text)
    kl2 = nb.fall_rendern(n[1].intern, [{"art": "diktat", "text": "Medial Gelenkspaltverschmälerung mit Osteophyten."},
                                        {"art": "diktat", "text": "Mäßige Gonarthrose medial."}], F.templates, ctx.cas, [])
    check("C0b eigene Beschreibung diktiert → kein K&L-Satz dazu (nichts doppelt), K&L-Klammer im Ergebnis",
          "Osteophytenbildung" not in P._bef(kl2.text) and "multiplen Osteophyten" not in P._bef(kl2.text)
          and "Medial Gelenkspaltverschmälerung mit Osteophyten." in P._bef(kl2.text)
          and "(Arthrose Grad 3 nach Kellgren & Lawrence)" in P._erg(kl2.text), kl2.text)

    leist = P.CALC_R
    n = F._normal(leist, None, None, "rg")
    ctx = F.kontext(leist, None, lambda _p: "", None, "rg")
    evs = [{"art": "diktat", "text": "Plantarer Fersensporn."}]
    alt = nb.fall_rendern(n[1].intern, evs, F.templates, ctx.cas, [])
    check("C1 antworten=None → Schritt aus (wie vorher, keine prompts)", alt.prompts == [] and alt.beschrieben == [])
    st = nb.fall_rendern(n[1].intern, evs, F.templates, ctx.cas, [], antworten={})
    check("C2 ohne Antwort: Text wie vorher + 1 Prompt", st.text == alt.text and len(st.prompts) == 1, st.prompts)
    k = st.prompts[0]["id"]
    st2 = nb.fall_rendern(n[1].intern, evs, F.templates, ctx.cas, [], antworten={k: {"ohne_ki": "Frist"}})
    check("C3 ohne KI → Text wie vorher + Hinweisleiste, kein Rot", st2.text == alt.text and bs.HINWEIS_OHNE_KI in
          st2.hinweise and not st2.rot and not st2.prompts)
    st3 = nb.fall_rendern(n[1].intern, evs, F.templates, ctx.cas, [], antworten={k: '{"ersetzen": [{"nr": 99, "neu": "x."}]}'})
    check("C4 Prüfung rot → verworfen + Hinweis", st3.text == alt.text and any("nicht automatisch" in h for h in st3.hinweise))
    import re  # noqa: E402
    nr_d = int(re.search(r"\[(\d+)\] \(DIAGNOSE\)", st.prompts[0]["prompt"]).group(1))
    gut = json.dumps({"ersetzen": [{"nr": nr_d, "neu": "Plantare spornartige Ausziehung am Tuber calcanei."}],
                      "ergaenzen": []})
    st4 = nb.fall_rendern(n[1].intern, evs, F.templates, ctx.cas, [], antworten={k: gut})
    check("C5 gute Antwort: Beschreibung drin, farbig (gekoppelt), Ergebnis gleich, Hinweis",
          "Plantare spornartige Ausziehung am Tuber calcanei." in st4.text and P._erg(st4.text) == P._erg(alt.text)
          and st4.beschrieben and any(st4.text[a:e] in st4.beschrieben[0] or st4.beschrieben[0] in st4.text[a:e]
                                      for a, e in st4.gekoppelt) and bs.HINWEIS_OK in st4.hinweise
          and st4.beschreibungen and st4.beschreibungen[0]["neu"], st4.text)
    st5 = nb.fall_rendern(n[1].intern, evs + [{"art": "diktat", "text": "Kein Erguss."}], F.templates, ctx.cas, [],
                          antworten={k: gut})
    check("C6 gleicher Abschnitt + weiteres Diktat → neuer Prompt (Antwort je Inhalt, kein veralteter Treffer)",
          len(st5.prompts) == 1 and st5.prompts[0]["id"] != k)
    check("C7 Prompt: fester Anfang mit Regeln des klassischen Wegs (K&L-Tabelle, Konflikt-Regeln)",
          st.prompts[0]["prompt"].startswith(bs.ANFANG) and "K&L-TABELLE" in st.prompts[0]["prompt"]
          and "KONFLIKT-REGELN" in st.prompts[0]["prompt"] and "<diktierte_saetze>" in st.prompts[0]["prompt"])

    p = st.prompts[0]["prompt"]
    fest = la.fester_anfang(p)
    check("D1 fester Anfang endet vor <abschnitt>, enthält kein Diktat", fest and p[len(fest):].startswith("<abschnitt>")
          and "Fersensporn." not in fest.split("## REGELN DES KLASSISCHEN")[0][-200:], len(fest))
    p_d = p.replace("<diktierte_saetze>\n", "<diktierte_saetze>\nVergleich zur Voruntersuchung vom 03.05.2025.\n")
    f2, rest, m, pflicht = la.maskieren(p_d)
    check("D2 maskiert (Datum → Platzhalter), aber keine Pflicht-Platzhalter (Antwort = JSON)",
          "03.05.2025" not in rest and pflicht == [], (pflicht, rest[-300:]))
    check("D3 Satznummern [1] … bleiben lesbar (nicht maskiert)", "[1] (" in rest)

    # ── E kurze Diagnosen ──
    for fid, wort in (("hallux-valgus", "Hallux valgus"), ("fersensporn", "Fersensporn")):
        fall = next(f for f in P.FAELLE if f["id"] == fid)
        v, _s, _r = P.rechnen(F, fall, lambda p_, i: "{}")
        check(f"E {wort}: steht im Ergebnis (vorher ganz verloren)", wort in P._erg(v.text), v.text)
    import normalgeruest as ng  # noqa: E402
    check("E3 Regionsname allein bleibt Auswahl („Kniegelenk rechts.“), Verneinung nicht relevant",
          ng._nur_region("Kniegelenk rechts.") and not ng._nur_region("Hallux valgus.")
          and not ng.ergebnisrelevant("Ohne Hinweis auf Fehlstellung.") and ng.ergebnisrelevant("Plantarer Fersensporn."))

print(f"\n{'ALLE GRÜN' if not fails else f'{fails} ROT'}")
sys.exit(1 if fails else 0)
