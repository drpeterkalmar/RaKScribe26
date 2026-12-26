"""Gate kaiscribe-fehlhoer-lernen-n1 (Peter 06.12.2026: Fehlhör-Liste lernt nachts selbst).

Prüft (synthetisch, keine Patientendaten):
  A. Fehlhör-Liste mode 'hint' – nie ersetzen, rote Prüfzeile, eigener Prompt-Abschnitt; ohne hint-Regeln bleiben
     Gen-Prompt-Block und Call-0-Block byte-gleich (Prompt-Cache); Python ≡ TypeScript; Pipeline hängt die Prüfzeile an.
  B. Lern-Kern tools/fehlhoer/kern.py – Ausrichtung (gesprochene Satzzeichen, Flexion, Schreibvariante, Erweiterung,
     Getrenntschreibung), Kandidat erst ab 2 verschiedenen Diktaten, Regel 3 (auto nur eindeutig, sonst hint),
     Rückfall (Regel 5), Einbau (source/version/Testfälle), X:-Fassung ohne hint für alte EXE.
  C. Nachtlauf tools/fehlhoer/nacht.py – Ordi-Zeitfenster, Urteil-Parser, Sperre bei Ziffernresten.
  D. Echte misheard_words.json: gültige Modi, gelernte Regeln mit source/lernen.
Aufruf: python3 tests/offline/test_fehlhoer_lernen.py  (node für den TS-Teil im PATH)
"""
import datetime as dt
import json
import os
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
sys.path.insert(0, str(ROOT / "tools" / "fehlhoer"))
import misheard  # noqa: E402
import pipeline as pl  # noqa: E402
import kern  # noqa: E402
import nacht  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else f"\n   {detail}")
    fails += 0 if ok else 1


ECHT = json.loads((ROOT / "misheard_words.json").read_text(encoding="utf-8"))
LISTE = {"version": "2026-12-06a", "rules": [
    {"hear": ["Szene Partie"], "mean": "Tendinopathie", "mode": "auto"},
    {"hear": ["Hypostose"], "mean": "Hyperstose", "mode": "hint", "source": "auto-lernen 2026-12-06 (2×, rg)"},
    {"hear": ["linkes Knie"], "mean": "rechtes Knie", "mode": "hint", "mean_show": "rechtes Knie oder linkes Knie"},
    {"hear": ["Hörspiel"], "mean": "Hörbeispiel", "mode": "llm"},
]}
TEXTE = ["Eine 12 mm messende Hypostose kranial.", "Szene Partie der Sehne, HYPOSTOSE  und linkes   Knie.",
         "Nichts Besonderes.", "Hypostosen sind mehrere."]

# ── A. mode 'hint' ───────────────────────────────────────────────────────────────────────────────────────────────────
comp = misheard.compile_rules(LISTE)
check("A1 hint ersetzt nie (nur auto kompiliert)", len(comp) == 1 and misheard.apply(TEXTE[0], comp) == TEXTE[0])
z = [misheard.hint_pruefzeilen(t, LISTE) for t in TEXTE]
check("A2 Prüfzeile bei gehörtem hint-Text", z[0] == ["Möglicher Hörfehler: „Hypostose“ – gemeint vielleicht „Hyperstose“? "
                                                     "Bitte prüfen (nicht automatisch ersetzt)"], z[0])
check("A3 mehrere hint-Regeln, Groß/Klein + Leerzeichen egal, mean_show", len(z[1]) == 2 and "„HYPOSTOSE“" in z[1][0]
      and "„linkes Knie“" in z[1][1] and "rechtes Knie oder linkes Knie" in z[1][1], z[1])
check("A4 keine Zeile ohne Treffer / Wortgrenze (Hypostosen ≠ Hypostose)", z[2] == [] and z[3] == [], (z[2], z[3]))
blk = misheard.prompt_block(LISTE)
check("A5 Gen-Prompt: hint-Abschnitt „NICHT ersetzen“, llm-Hinweis bleibt",
      misheard.HINT_KOPF in blk and "Hörbeispiel" in blk and "Hyperstose" in blk and "Tendinopathie" not in blk, blk)
web = misheard.prompt_block_web(LISTE)
check("A6 Call-0-Block: hint nicht unter „automatisch korrigieren“",
      web.index("Hyperstose") > web.index(misheard.HINT_KOPF_WEB) and "Tendinopathie" in web, web)


def alt_prompt_block(data):   # Fassung bis 3.35.0 (ohne hint) – muss für Listen ohne hint byte-gleich bleiben
    rules = [r for r in data.get("rules", []) if r.get("mode") == "llm"]
    if not rules:
        return ""
    return "\n".join(["<stt_hinweise>", "Bekannte Spracherkennungs-Verhörer (chirp_3). Korrigiere sie NUR, wenn der Kontext "
                      "passt; Zahlen, Seitenangaben und korrekt erkannte Fachbegriffe bleiben unverändert:"]
                     + [misheard._fmt(r) for r in rules] + ["</stt_hinweise>"])


def alt_block_web(data):
    stt = [r for r in data["rules"] if r.get("group", "stt") != "jargon"]
    jargon = [r for r in data["rules"] if r.get("group") == "jargon"]
    return "\n".join(["## BEKANNTE STT-FEHLER (automatisch korrigieren):", *map(misheard._fmt, stt), "",
                      "## PRAXIS-JARGON (Dr. Kalmar / Dr. Riegler Shortcut-Phrasen):", *map(misheard._fmt, jargon)])


ohne_hint = kern.fuer_x(ECHT, False)
check("A7 ohne hint-Regeln: Gen-Prompt-Block byte-gleich wie bisher (Prompt-Cache)",
      misheard.prompt_block(ohne_hint) == alt_prompt_block(ohne_hint))
check("A8 ohne hint-Regeln: Call-0-Block byte-gleich wie bisher", misheard.prompt_block_web(ohne_hint) == alt_block_web(ohne_hint))
with tempfile.TemporaryDirectory() as t:
    pl_, pt = pathlib.Path(t, "l.json"), pathlib.Path(t, "t.json")
    pl_.write_text(json.dumps(LISTE, ensure_ascii=False), encoding="utf-8")
    pt.write_text(json.dumps(TEXTE, ensure_ascii=False), encoding="utf-8")
    r = subprocess.run(["node", "--experimental-strip-types", "--no-warnings", "misheard_hint_test.mjs", str(pl_), str(pt)],
                       cwd=ROOT / "web_app", capture_output=True, text=True)
    try:
        ts = json.loads(r.stdout)
    except ValueError:
        ts = {}
    check("A9 TS ≡ PY: Prüfzeilen", ts.get("zeilen") == z, (ts.get("zeilen"), r.stderr[-300:]))
    check("A10 TS ≡ PY: Call-0-Block mit hint", ts.get("block") == web)
    check("A11 TS ≡ PY: Ersetzen (hint ersetzt auch im Web nie)", ts.get("ersetzt") == [misheard.apply(x, comp) for x in TEXTE])


class _Ctx:
    def __init__(self, f):
        self.hint_pruefung, self.log = f, lambda *a: None


e = pl.Ergebnis(raw="Hypostose kranial", report="Befund", cas_hinweise=["alt"])
pl._hoerfehler(e, _Ctx(lambda t: misheard.hint_pruefzeilen(t, LISTE)))
check("A12 Pipeline: Prüfzeile an cas_hinweise angehängt (Befundtext unverändert)",
      e.cas_hinweise[0] == "alt" and "Hypostose" in e.cas_hinweise[1] and e.report == "Befund", e.cas_hinweise)
e2 = pl.Ergebnis(raw="Hypostose", report="Befund")
pl._hoerfehler(e2, _Ctx(lambda t: 1 / 0))
check("A13 Pipeline: kaputte Liste verhindert keinen Befund", e2.cas_hinweise == [] and e2.report == "Befund")
check("A14 Pipeline ohne hint_pruefung (Standard None) = wie bisher",
      pl._hoerfehler(pl.Ergebnis(raw="x", report="y"), _Ctx(None)).cas_hinweise == [])
src = (ROOT / "source_code" / "RaKScribe.py").read_text(encoding="utf-8")
check("A15 EXE: Kontext bekommt hint_pruefung, INIT-Zeile nennt „hint-Regeln aus“ (Merkmal für den Nachtlauf)",
      "hint_pruefung=misheard_hint_zeilen" in src and '{n_hint} hint-Regeln "' in src and 'f"aus {daten.get' in src)
ts_pl = (ROOT / "web_app" / "src" / "pipeline.ts").read_text(encoding="utf-8")
app = (ROOT / "web_app" / "src" / "App.tsx").read_text(encoding="utf-8")
check("A16 Web: pipeline.ts ruft misheardHinweise, App.tsx verdrahtet sie",
      "ctx.misheardHinweise?.(text)" in ts_pl and "misheardHinweisZeilen(text, MISHEARD)" in app)

# ── B. Lern-Kern ─────────────────────────────────────────────────────────────────────────────────────────────────────
check("B1 gesprochene Satzzeichen/Füllwörter raus, Druckpunkt bleibt",
      kern.bereinigen("Glutealsenen Punkt äh neue Zeile Druckpunkt Komma") == "Glutealsenen Druckpunkt")
e = kern.ersetzungen("im Verlauf der Glutealsenen Punkt und", "Im Verlauf der Glutealsehnen und")
check("B2 Fehlhörer erkannt", [(x["hear"], x["mean"]) for x in e] == [("Glutealsenen", "Glutealsehnen")], e)
check("B3 Flexion ist kein Fehlhörer", kern.ersetzungen("regelrechte Stellung", "regelrechter Stellung") == [])
check("B4 Schreibvariante (Klavikula/Clavicula, Ödem/Oedem) ist keiner",
      kern.ersetzungen("die Klavikula ist", "die Clavicula ist") == [] and kern.ersetzungen("ein Ödem", "ein Oedem") == [])
check("B5 Erweiterung durch Vorlage (Schulter → Schultergelenk) ist keiner",
      kern.ersetzungen("Schulter rechts", "Schultergelenk rechts") == [])
g = kern.ersetzungen("die Supra spinatus Sehne", "die Supraspinatus Sehne")
check("B6 Getrenntschreibung durch Chirp erkannt (art getrennt)", [(x["hear"], x["art"]) for x in g] == [("Supra spinatus", "getrennt")], g)
check("B7 Umformulierung (kaum ähnlich) ist keiner", kern.ersetzungen("zeigt sich eine", "stellt sich dar eine") == [])
P = [{"nr": "a", "kuerzel": "rg", "stt": "eine Hypostose kranial", "final": "eine Hyperstose kranial"},
     {"nr": "a", "kuerzel": "rg", "stt": "die Hypostose rechts", "final": "die Hyperstose rechts"},
     {"nr": "b", "kuerzel": "kp", "stt": "Glutealsenen links", "final": "Glutealsehnen links"}]
check("B8 gleiches Diktat zweimal zählt nicht als 2 Diktate", kern.kandidaten(P) == [])
P.append({"nr": "c", "kuerzel": "kp", "stt": "zarte Hypostose Punkt", "final": "zarte Hyperstose."})
k = kern.kandidaten(P)
check("B9 Kandidat ab 2 verschiedenen Diktaten, je Kürzel gezählt",
      len(k) == 1 and k[0]["hear"] == "hypostose" and k[0]["n"] == 2 and k[0]["kuerzel"] == {"kp": 1, "rg": 1}, k)
check("B10 Kontexte maskiert (Maske wird angewandt)",
      all("#" not in c["gehoert"] for c in kern.kandidaten(P, maske=lambda t: t.replace("Hypostose", "X"))[0]["kontexte"])
      and "X" in kern.kandidaten(P, maske=lambda t: t.replace("Hypostose", "X"))[0]["kontexte"][0]["gehoert"])
P.append({"nr": "d", "kuerzel": "rg", "stt": "Hypostose bleibt", "final": "Hypostose bleibt"})
check("B11 Gegenbeleg: gehörtes Wort blieb anderswo stehen", kern.kandidaten(P)[0]["gegen"] == 1)


def kand(h, m, **kw):
    d = {"hear": h, "mean": m, "n": 2, "kuerzel": {"rg": 2}, "ziele": {m: 2}, "gegen": 0}
    d.update(kw)
    return d


R = ECHT["rules"]
KEEP = [c for c in json.loads((ROOT / "misheard_tests.json").read_text(encoding="utf-8"))["cases"] if c["in"] == c["out"]]
for name, k1, grund in (
        ("Seite", kand("linksseitig", "rechtsseitig"), None), ("Seite", kand("Knie links", "Knie rechts"), "seite"),
        ("Zahl", kand("L vier", "L4"), "zahl"), ("Wirbelhöhe", kand("Brustwirbel", "BWK 7"), "zahl"),
        ("Grad", kand("Krad zwei", "Grad II"), "zahl"), ("Verneinung", kand("eine Luxation", "keine Luxation"), "verneinung"),
        ("un-Wechsel", kand("auffällige", "unauffällige"), "verneinung"), ("Einheit", kand("Millimeterweise", "12 mm"), "einheit"),
        ("schärfer", kand("Faktur", "Fraktur"), "schaerfer"), ("mehrdeutig", kand("Sehnsucht", "Sehne", ziele={"sehne": 2, "sehnen": 1}), "mehrdeutig"),
        ("Gegenbeleg", kand("Sehnsucht", "Sehne", gegen=1), "gegenbeleg"),
        ("Konflikt: Ziel einer Regel", kand("tendinopathie", "Tendinose"), "konflikt"),
        ("Fachwort", kand("hyperostose", "Hyperstose"), None)):
    g = kern.gruende(k1, R, frozenset({"hyperostose"}), KEEP)
    ok = (grund in g) if grund else bool(g)
    check(f"B12 Regel 3 → nicht auto: {name} {g}", ok, g)
check("B13 eindeutiger Fehlhörer hat keine Gründe", kern.gruende(kand("Glutealsenen", "Glutealsehnen"), R, frozenset(), KEEP) == [])
check("B14 Konflikt mit keep-Testfall", kern.konflikt(kand("Kopfwinkel", "Kopf-Hals-Winkel"), [], [{"in": "Kopfwinkel der Hüfte"}]))
E = kern.einordnen
check("B15 einordnen: Fehlhörer + eindeutig → auto", E(kand("Glutealsenen", "Glutealsehnen"), "fehlhoerer", R)[0] == "auto")
check("B16 einordnen: Fehlhörer mit Seite → hint", E(kand("Knie links Schmerzen", "Knie rechts Schmerzen"), "fehlhoerer", R)[0] == "hint")
check("B17 einordnen: unklar → hint", E(kand("Glutealsenen", "Glutealsehnen"), "unklar", R) == ("hint", ["urteil"]))
check("B18 einordnen: inhaltlich/Schreibweise/kein Urteil → nicht aufnehmen",
      [E(kand("Glutealsenen", "Glutealsehnen"), u, R)[0] for u in ("inhaltlich", "schreibweise", None)] == [None, None, None])
check("B19 einordnen: meist richtig (gegen ≥ n) → nicht aufnehmen",
      E(kand("Glutealsenen", "Glutealsehnen", gegen=2), "fehlhoerer", R) == (None, ["meist_richtig"]))
check("B20 einordnen: Allerweltswort/Zahl als Auslöser → nicht aufnehmen (keine Prüfzeilen-Flut)",
      E(kand("zweite", "3 weitere"), "fehlhoerer", R)[0] is None and E(kand("bis 1", "S1"), "fehlhoerer", R)[0] is None)

D0 = {"version": "2026-11-23a", "rules": [{"hear": ["Szene Partie"], "mean": "Tendinopathie", "mode": "auto"}]}
neu = [{"kand": kand("glutealsenen", "glutealsehnen", formen_hear="Glutealsenen", formen_mean="Glutealsehnen",
                     kuerzel={"kp": 1, "rg": 2}, n=3), "mode": "auto", "gruende": [], "urteil": "fehlhoerer"},
       {"kand": kand("knie links", "knie rechts", ziele={"knie rechts": 2, "knie beidseits": 1}), "mode": "hint",
        "gruende": ["seite", "mehrdeutig"], "urteil": "fehlhoerer"}]
d1, prot, zahl = kern.einbauen(D0, neu, {}, datum="2026-12-06")
r1 = d1["rules"][1]
check("B21 Einbau: source „auto-lernen JJJJ-MM-TT (n×, kp/rg)“, lernen-Block, ans Ende",
      r1["source"] == "auto-lernen 2026-12-06 (3×, kp/rg)" and r1["lernen"]["n"] == 3 and r1["mode"] == "auto"
      and r1["hear"] == ["Glutealsenen"] and r1["mean"] == "Glutealsehnen", r1)
check("B22 Einbau: hint mit mehreren Zielen zeigt beide", d1["rules"][2].get("mean_show") == "knie rechts oder knie beidseits",
      d1["rules"][2])
check("B23 Version hochgezählt, Original unverändert", d1["version"] == "2026-12-06a" and D0["version"] == "2026-11-23a"
      and len(D0["rules"]) == 1 and zahl == {"neu_auto": 1, "neu_hint": 1, "auf_hint": 0, "entfernt": 0}, (d1["version"], zahl))
check("B24 Version am selben Tag: a → b", kern.naechste_version("2026-12-06a", "2026-12-06") == "2026-12-06b"
      and kern.naechste_version("2026-11-23a", "2026-12-06") == "2026-12-06a")
d1b, _p, z1b = kern.einbauen(d1, neu, {}, datum="2026-12-06")
check("B25 schon vorhandene Regel nicht doppelt, ohne Änderung keine neue Version",
      len(d1b["rules"]) == 3 and d1b["version"] == d1["version"] and not any(z1b.values()))
viele = [{"kand": kand(f"wort{i}xx", f"wort{i}yy"), "mode": "auto", "gruende": [], "urteil": "fehlhoerer"} for i in range(15)]
check("B26 höchstens MAX_NEU_AUTO neue auto-Regeln je Nacht",
      kern.einbauen(D0, viele, {}, datum="2026-12-06")[2]["neu_auto"] == kern.MAX_NEU_AUTO)
t1 = kern.testfaelle_ergaenzen({"cases": []}, d1, D0)
check("B27 Testfall je neuer auto-Regel (PY+TS prüfen sie jede Nacht)",
      t1["cases"] == [{"in": "Befund: Glutealsenen .", "out": "Befund: Glutealsehnen .", "quelle": r1["source"]}], t1)

# Rückfall (Regel 5)
def anwenden(t, regeln):
    return misheard.apply(t, misheard.compile_rules({"rules": regeln}))


RP = [{"nr": "x", "erst_datum": "2026-12-05", "stt_roh": "Glutealsenen links", "final": "Glutealmuskeln links"},   # vor Lerntag
      {"nr": "y", "erst_datum": "2026-12-07", "stt_roh": "Glutealsenen links", "final": "Glutealmuskeln links"},
      {"nr": "z", "erst_datum": "2026-12-08", "stt_roh": "die Glutealsenen", "final": "die Glutealmuskeln"},
      {"nr": "w", "erst_datum": "2026-12-08", "stt_roh": "die Glutealsenen", "final": "die Glutealsehnen"}]
rf = kern.rueckfall(RP, d1, anwenden)
check("B28 Rückfall: nur Diktate nach dem Lerntag, Endtext weicht wieder ab", rf.get(1, {}).get("rueckfall") == 2, rf)
d2, prot2, z2 = kern.einbauen(d1, [], rf, datum="2026-12-09")
check("B29 Rückfall ≥ 2 → auto wird hint (mit Vermerk)", d2["rules"][1]["mode"] == "hint" and "Rückfall 2026-12-09 (2×)"
      in d2["rules"][1]["source"] and z2["auf_hint"] == 1 and d2["version"] == "2026-12-09a", d2["rules"][1])
HP = [{"nr": n, "erst_datum": "2026-12-10", "stt_roh": "Glutealsenen links", "final": "Glutealsenen links"} for n in "uv"]
rf3 = kern.rueckfall(HP, d2, anwenden)
d3, _p3, z3 = kern.einbauen(d2, [], rf3, datum="2026-12-11")
check("B30 hint, der ≥ 2× unnötig war (Arzt ließ es stehen) → entfernt",
      z3["entfernt"] >= 1 and not any(r.get("hear") == ["Glutealsenen"] for r in d3["rules"]), (rf3, z3))
check("B31 X:-Fassung ohne hint, solange die EXE an den PCs mode 'hint' nicht kennt",
      all(r["mode"] != "hint" for r in kern.fuer_x(d1, False)["rules"]) and kern.fuer_x(d1, True) is d1)

# ── C. Nachtlauf ─────────────────────────────────────────────────────────────────────────────────────────────────────
Z = nacht.zeit_erlaubt
mo = dt.datetime(2026, 12, 7)
check("C1 X: nie in der Ordi-Zeit (Mo 06:30–09:30, werktags tagsüber)",
      not Z(mo.replace(hour=6, minute=30)) and not Z(mo.replace(hour=9)) and not Z(dt.datetime(2026, 12, 9, 19, 0)))
check("C2 X: nachts (04:00), werktags ab 20:30 und am Wochenende erlaubt",
      Z(mo.replace(hour=4)) and Z(dt.datetime(2026, 12, 11, 21, 0)) and Z(dt.datetime(2026, 12, 6, 19, 0)))
KD = [kand("glutealsenen", "glutealsehnen", kontexte=[{"gehoert": "der [[Glutealsenen]] und", "endtext": "der [[Glutealsehnen]] und"}]),
      kand("hüfte", "hüftgelenk")]
u = nacht.urteilen(KD, llm=lambda s, t: 'Hier: [{"id": 1, "urteil": "fehlhoerer", "grund": "klingt ähnlich"}, '
                                       '{"id": 2, "urteil": "Inhaltlich"}, {"id": 9, "urteil": "fehlhoerer"}]')
check("C3 Urteil-Parser (JSON in Text, Groß/Klein, fremde id verworfen)",
      u == {0: ("fehlhoerer", "klingt ähnlich"), 1: ("inhaltlich", "")}, u)
gesehen = []
nacht.log = lambda *a: None
u2 = nacht.urteilen([kand("glutealsenen", "glutealsehnen", kontexte=[{"gehoert": "Nr 1234567", "endtext": "x"}])],
                    llm=lambda s, t: gesehen.append(t) or "[]")
check("C4 Ziffernfolge ≥ 5 im Prompt → kein Aufruf", u2 == {} and gesehen == [])
check("C5 Urteil-Fehler → keine Urteile (dann keine neue Regel)", nacht.urteilen(KD, llm=lambda s, t: 1 / 0) == {})

# ── P. persönliche Hörfehler (kaiscribe-hoerfehler-rg-n1) ────────────────────────────────────────────────────────────
import tempfile  # noqa: E402
import person_lernen as PL  # noqa: E402
with tempfile.TemporaryDirectory() as tmp:
    os.makedirs(os.path.join(tmp, "wortlaut"))
    os.makedirs(os.path.join(tmp, "schreibplatz", "20261225", "rg"))
    json.dump({"zeilen": [{"diktat": "Status post Hüft-TEP rechts", "bestaetigt": True, "paare": [{"gehoert": "Gonartose", "richtig": "Gonarthrose", "bestaetigt": True}, {"gehoert": "Coxartose", "richtig": "Coxarthrose"}],
                           "versuche": [{"roh": "Status post Hüfttip rechts"}, {"roh": "Status post Hüft-TEP rechts"}]},
                          {"diktat": "Quatschwort links", "versuche": [{"roh": "Quatschwart links"}]}]},
              open(os.path.join(tmp, "wortlaut", "rg.json"), "w", encoding="utf-8"))
    json.dump({"zustand": "abgegeben", "fassungen": [{"text": "Zarte Verkalkung der Glutealsehnen links.",
                                                       "ereignisse": [{"text": "zarte Verkalkung der Glutealsennen links"}]}]},
              open(os.path.join(tmp, "schreibplatz", "20261225", "rg", "1.json"), "w", encoding="utf-8"))
    FREMD = {"hüfttip", "gonartose", "glutealsennen", "chundrokalzinose", "hypostose"}
    pk = PL.sammeln("rg", [{"nr": "o1", "stt": "keine Chundrokalzinose rechts", "final": "keine Chondrokalzinose rechts"},
                           {"nr": "o2", "stt": "der linke Zeh unauffällig", "final": "der rechte Zeh unauffällig"}],
                    tmp, lambda t: t, lambda w: w.lower() not in FREMD)
pp = {k["hear"]: k for k in pk}
check("P1 Quellen: Paare + Versuche bestätigter Zeilen, Übungs-Abgabe, Ordi – unbestätigte Zeile nie",
      {k: v["quelle"] for k, v in pp.items()} == {"hüfttip": "wortlaut", "gonartose": "wortlaut", "glutealsennen": "übung",
                                                  "chundrokalzinose": "ordi"}, pp)
check("P2 ein Mal genügt, wenn das Gehörte kein Wort ist und das Urteil „Fehlhörer“ lautet",
      PL.einordnen(pp["glutealsennen"], "fehlhoerer", [])[0] == "auto" and PL.einordnen(pp["hüfttip"], "fehlhoerer", [])[0] == "auto"
      and PL.einordnen(pp["glutealsennen"], "unklar", [])[0] is None and PL.einordnen(pp["glutealsennen"], None, [])[0] is None)
pk1 = lambda h, m, **kw: dict(kand(h, m, n=1), **dict({"quelle": "wortlaut", "fremd": False, "im_final": 0}, **kw))  # noqa: E731
check("P3 Seite, Zahl, Verneinung, bekanntes Wort, Gegenteil-Vorsilbe → nie automatisch",
      all(PL.einordnen(pk1(h, m, **kw), "fehlhoerer", [])[0] in ("hint", None) for h, m, kw in (
          ("rechtszeitig", "rechtsseitig", {}), ("keiner fersensporn", "kleiner fersensporn", {}), ("loslösung", "auslösung", {}),
          ("hypostose", "hyperostose", {"fremd": True}), ("linkser", "rechter", {"fremd": True}), ("elfa", "elf", {"fremd": True}))))
check("P4 Gehörtes steht in einem Endtext → nicht automatisch; schon gelernt → nicht noch einmal",
      PL.einordnen(pk1("htb", "hüft-tep", fremd=True, im_final=1, quelle="ordi"), "fehlhoerer", [])[0] is None
      and PL.einordnen(pk1("glutealsennen", "glutealsehnen", fremd=True), "fehlhoerer", [{"hear": ["Glutealsennen"], "mean": "x"}])[0] is None
      and PL.einordnen(pk1("aaaaaab", "aaaaaac", fremd=True, ziel_fremd=True), "fehlhoerer", [])[0] is None)
PD = {"version": "2026-12-26a", "rules": [{"hear": ["a"], "mean": "b", "mode": "auto"}], "person": {"_doc": "x", "rg": {"rules": []}}}
E1 = {"person": {"rg": {"kandidaten": [pp["glutealsennen"], pp["chundrokalzinose"]], "rueckfall": []}, "kp": {"kandidaten": [pp["hüfttip"]]}}}
nacht_urteilen = nacht.urteilen
rufe = []
nacht.urteilen = lambda k, llm=None: rufe.append(len(k)) or {0: ("fehlhoerer", ""), 1: ("inhaltlich", "")}
with tempfile.TemporaryDirectory() as tmp:
    altw, nacht.W = nacht.W, tmp
    n1, prot1, zz1 = nacht.person_lauf(".", E1, PD, frozenset(), [])
    n2, _p, zz2 = nacht.person_lauf(".", E1, n1, frozenset(), [])
    nacht.W = altw
nacht.urteilen = nacht_urteilen
check("P5 Einbau nur im Zweig des Arztes, Version steigt, gemeinsame Liste bleibt; beurteilte Paare nicht noch einmal gefragt",
      [r["mean"] for r in n1["person"]["rg"]["rules"]] == ["Glutealsehnen"] and n1["rules"] == PD["rules"] and "kp" not in n1["person"]
      and n1["version"] > PD["version"] and zz1["neu_auto"] == 1 and rufe == [2] and not any(zz2.values()), (n1, rufe, prot1))
import vm_verteilen  # noqa: E402
with tempfile.TemporaryDirectory() as tmp:
    a_, b_ = [os.path.join(tmp, *x, "misheard_words.json") for x in
              (("prog", "ks"), ("versionen", "3.9.2", "_ks"), ("versionen", "3.9.1", "_ks"))], os.path.join(tmp, "b.json")
    for i_, z_ in enumerate(a_):
        os.makedirs(os.path.dirname(z_))
        kern.schreiben_json(z_, PD if i_ < 2 else {k: v for k, v in PD.items() if k != "person"})
    kern.schreiben_json(b_, n1)
    vm_verteilen.UEBUNG = tmp
    v1, v2 = vm_verteilen.uebung(b_), vm_verteilen.uebung(b_)
    kern.schreiben_json(b_, dict(n1, version="9", person={"rg": {"rules": [{"hear": ["x"], "mean": "y", "mode": "llm"}]}}))
    try:
        vm_verteilen.uebung(b_)
        kaputt = False
    except ValueError:
        kaputt = True
    f_ = [json.load(open(z_, encoding="utf-8"))["version"] for z_ in a_]
check("P6 Übung bekommt die Liste in jede Fassung mit persönlicher Liste (auch „Heute live“), nur vorwärts; unvollständige persönliche Regel wird abgelehnt",
      v1["ergebnis"] == "verteilt" and v2["ergebnis"] == "unveraendert" and kaputt
      and f_ == [n1["version"], n1["version"], PD["version"]], (v1, v2, f_))

# ── D. echte Liste ───────────────────────────────────────────────────────────────────────────────────────────────────
check("D1 echte Liste: nur Modi auto/llm/hint, jede Regel mit hear+mean",
      all(r.get("mode") in ("auto", "llm", "hint") and r.get("hear") and "mean" in r for r in ECHT["rules"]))
gel = [r for r in ECHT["rules"] if kern.gelernt_am(r)]
check(f"D2 echte Liste: {len(gel)} gelernte Regel(n) mit lernen-Block und Zähler im source",
      all(r.get("lernen") and "×" in r["source"] for r in gel))
print(f"\n{'OK' if not fails else f'{fails} FEHLER'} – test_fehlhoer_lernen")
sys.exit(1 if fails else 0)
