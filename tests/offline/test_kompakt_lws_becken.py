"""Gate kaiscribe-kompakt-lws-becken-n1 (Peter 15.12.2026, RH 137 kp Kompakt „Hier ging was schief“), maskiert.

Live 3.35.19 zeigte beim Öffnen von „LWS mit Funktionsaufnahmen + Becken“ (Log: „Gerüst 7, Senf 1, Prüfen 1“):
1.+2. zweimal „Röntgen der LWS in 2 Ebenen mit Funktionsaufnahmen“ (Funktions-Teilung kaiscribe-funktion-n1 = zwei
      Untersuchungen mit demselben CAS-Kürzel → beide bekamen den Senf-Titel),
3.    „Röntgen des Beckens“ mit dem GANZEN Senf-Satz (LWS + Becken + „(nur visuell, nicht gemessen)“) als Befund und
      „⚠ Prüfen: Senf ohne Ergebnis“ (die Senf-Zeile stand in einem Stück, die Titelwörter trafen nur „Becken“).
Soll: ein LWS-Abschnitt (2 Ebenen + Funktion, ein Ergebnis), Becken = Normaltext, Senf nie im Befund (→ Hinweisleiste),
keine „Senf ohne Ergebnis“-Zeile. Aufruf: python3 tests/offline/test_kompakt_lws_becken.py"""
import json
import pathlib
import sys

HIER = pathlib.Path(__file__).resolve().parent
ROOT = HIER.parents[1]
sys.path.insert(0, str(HIER))
import exe_stubs as S  # noqa: E402,F401
sys.path.insert(0, str(ROOT / "source_code"))
import cas_vorlagen as cv  # noqa: E402
import config as cfg  # noqa: E402
import kompakt as K  # noqa: E402
import normalgeruest as NG  # noqa: E402
import pipeline as pl  # noqa: E402

T = json.loads((ROOT / "templates.json").read_text(encoding="utf-8"))
D = [v.get("display_name", "") for v in T.values()]
fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else f"\n{detail}\n")
    fails += 0 if ok else 1


def L(kurz, text, vorlage, z):
    return {"kurz": kurz, "text": text, "appc": "", "modalitaet": "Röntgen", "seite": None, "vorlage": vorlage,
            "ohne_vorlage": False, "bekannt": True, "ziffer": z}


def ctx(ls):
    return pl.Kontext(templates=T, display_names=D, prompt="", llm=lambda p: "", log=lambda *a: None,
                      cas=cv.CasHinweis(ls, T))


LWSMF = L("lwsmf", "LWS mit Funktionaufnahmen", "funktionsaufnahmen_der_lendenwirbelsäule", 1)
BUE = L("bü", "Beckenübersicht", "beckenübersicht_stehend", 2)
ZEILE = ("RH 137 · lwsmf,bü · unauffällig: LWS in 2 Ebenen und in Inklination/Reklination ohne Instabilitätszeichen, "
         "unverändert seit 30 Monaten. Becken im Stehen ohne wesentlichen Beckenschiefstand, Beckenkämme und Hüftköpfe "
         "etwa auf gleicher Höhe (nur visuell, nicht gemessen). (Vergleich: Voraufnahme vor 2,5 J)")
SENF = {"v": 1, "nr": "20991215137", "status": "fertig", "befund": "auffaellig", "zeit": "2099-12-15T14:28:04",
        "weitere_laufen": False, "zeilen": [ZEILE],
        "eintraege": [{"id": "f_1", "status": "fertig", "zeit": "2099-12-15T14:28:04", "art": "Röntgen",
                       "untersuchung": "lwsmf,bü", "befund": "auffaellig", "zeilen": [ZEILE],
                       "titel": {"lwsmf": "Röntgen der LWS in 2 Ebenen mit Funktionsaufnahmen",
                                 "bü": "Röntgen des Beckens"}}]}
LWS_BODY = T["lendenwirbelsäule_in_2_ebenen"]["body"].split("\n", 2)[2].strip().split("\n")[0]
FKT_BODY = T["funktionsaufnahmen_der_lendenwirbelsäule"]["body"].split("\n", 2)[2].strip().split("\n")[0]
BK_BODY = T["beckenübersicht_stehend"]["body"].split("\n", 2)[2].strip().split("\n")[0]
ERG = "Regelrechte Darstellung der LWS. Kein Hinweis auf eine segmentale Instabilität."


def titel(t):
    return [x[3:] for x in t.split("\n") if x.startswith("## ") and x[3:] not in ("Befund", "Ergebnis")]


def abschnitt(t, name):
    return t.split(f"## {name}\n")[1].split("\n## ", 1)[0] if f"## {name}\n" in t else ""


# ── RH 137 wie live ──
v = K.vorschlag([LWSMF, BUE], T, senf=SENF, ctx=ctx([LWSMF, BUE]), ibl_bausteine=[])
t = v.text
check("A: genau zwei Abschnitte – „Röntgen der LWS in 2 Ebenen mit Funktionsaufnahmen“ einmal, dann „Röntgen des Beckens“",
      titel(t) == ["Röntgen der LWS in 2 Ebenen mit Funktionsaufnahmen", "Röntgen des Beckens"], titel(t))
lws = t.split("## Röntgen des Beckens")[0]
check("A: LWS-Abschnitt = Normaltext 2 Ebenen + Funktion in EINEM Befund, ein Ergebnis",
      LWS_BODY in lws and FKT_BODY in lws and lws.index(LWS_BODY) < lws.index(FKT_BODY)
      and lws.count("## Befund") == 1 and lws.count("## Ergebnis") == 1
      and lws.split("## Ergebnis")[1].strip() == ERG, lws)
bk = t.split("## Röntgen des Beckens")[1]
check("B: Becken = Becken-Normaltext + Normal-Ergebnis, keine Senf-/LWS-Sätze, kein „(nur visuell, nicht gemessen)“",
      BK_BODY in bk and "Regelrechte Darstellung des Beckens." in bk and "LWS" not in bk and "Inklination" not in bk
      and "nur visuell" not in t and "Beckenkämme und Hüftköpfe etwa" not in t, bk)
check("B: kein Senf-Satz irgendwo im Befund/Ergebnis", "Instabilitätszeichen" not in t and "30 Monaten" not in t, t)
check("C: keine „Senf ohne Ergebnis“-Zeile, überhaupt keine Prüfzeile (Senf unauffällig)", K.pruefzeilen(t) == [], t)
check("B: Senf-Text steht in der Hinweisleiste, je Untersuchung getrennt (LWS-Satz bei LWS, Becken-Satz bei Becken)",
      len(v.senf_hinweise) == 2 and v.senf_hinweise[0].startswith("Vorschlag Röntgen der LWS in 2 Ebenen mit Funktionsaufnahmen")
      and "Inklination" in v.senf_hinweise[0] and "Becken" not in v.senf_hinweise[0].split(":", 1)[1]
      and v.senf_hinweise[1].startswith("Vorschlag Röntgen des Beckens") and "Beckenschiefstand" in v.senf_hinweise[1]
      and "nur visuell" not in v.senf_hinweise[1], v.senf_hinweise)   # senf-vorschlag-wie-sm-n1: Metasatz-Klammer weg
check("Herkunft = nur Gerüst (Log „Gerüst N“ ohne „Senf“)", K.herkunft_text(v).startswith("Gerüst")
      and "Senf" not in K.herkunft_text(v), K.herkunft_text(v))

# ── Senf zuerst ohne CAS-Leistungen (Log 17:01:22 „4 Zeilen – Senf 1“) ──
v0 = K.vorschlag([], T, senf=SENF, ctx=ctx([]), ibl_bausteine=[])
check("ohne CAS-Leistungen: kein Senf-Abschnitt (Feld leer bis die Leistungen da sind), Senf in der Hinweisleiste",
      v0.text == "" and v0.senf_hinweise, (v0.text, v0.senf_hinweise))

# ── LWS + Funktion allein ──
v1 = K.vorschlag([LWSMF], T, senf=None, ctx=ctx([LWSMF]), ibl_bausteine=[])
check("LWS + Funktion allein, ohne Senf: EIN Abschnitt „Lendenwirbelsäule in 2 Ebenen mit Funktionsaufnahmen“, ein Ergebnis",
      titel(v1.text) == ["Lendenwirbelsäule in 2 Ebenen mit Funktionsaufnahmen"]
      and v1.text.split("## Ergebnis")[1].strip() == ERG, v1.text)
SENF_A = {"v": 1, "status": "fertig", "befund": "auffaellig", "zeit": "2099-12-15T09:00:00", "weitere_laufen": False,
          "eintraege": [{"id": "f_2", "status": "fertig", "art": "Röntgen", "untersuchung": "lwsmf", "befund": "auffaellig",
                         "titel": {"lwsmf": "Röntgen der LWS in 2 Ebenen mit Funktionsaufnahmen"}, "zeilen": []}],
          "zeilen": ["RH 901 · lwsmf · Befund: Osteochondrose L4/5. In Inklination/Reklination keine Instabilität.",
                     "RH 901 · lwsmf · Ergebnis: Osteochondrose L4/5 ohne Instabilität."]}
v2 = K.vorschlag([LWSMF], T, senf=SENF_A, ctx=ctx([LWSMF]), ibl_bausteine=[])
check("LWS + Funktion, Senf auffällig (seit senf-vorschlag-wie-sm-n1): ein Abschnitt (Senf-Titel), Senf-Befund + Senf-Ergebnis",
      titel(v2.text) == ["Röntgen der LWS in 2 Ebenen mit Funktionsaufnahmen"] and K.pruefzeilen(v2.text) == []
      and v2.text.split("## Ergebnis")[1].strip() == "Osteochondrose L4/5 ohne Instabilität."
      and "Osteochondrose L4/5. In Inklination/Reklination keine Instabilität." in v2.text.split("## Ergebnis")[0]
      and "Normale Lordose" not in v2.text, v2.text)
check("… Fußleiste „Senf übernommen – bitte prüfen“",
      any(h.startswith(K.SENF_UEBERNOMMEN) for h in v2.senf_hinweise), v2.senf_hinweise)

# ── LWS + Funktion + Becken ohne Senf ──
v3 = K.vorschlag([LWSMF, BUE], T, senf=None, ctx=ctx([LWSMF, BUE]), ibl_bausteine=[])
check("LWS + Funktion + Becken ohne Senf: zwei Abschnitte (LWS mit Funktion, Becken), je ein Ergebnis",
      titel(v3.text) == ["Lendenwirbelsäule in 2 Ebenen mit Funktionsaufnahmen", "Beckenübersicht stehend"]
      and v3.text.count("## Ergebnis") == 2, v3.text)

# ── HWS mit Funktion: gleiche Regel ──
HWSMF = L("hwsmf", "HWS ap u. seitl. incl.Funktion", "funktionsaufnahmen_der_halswirbelsäule", 1)
v4 = K.vorschlag([HWSMF], T, senf=None, ctx=ctx([HWSMF]), ibl_bausteine=[])
check("HWS incl. Funktion: ebenfalls EIN Abschnitt „Halswirbelsäule in 2 Ebenen mit Funktionsaufnahmen“",
      titel(v4.text) == ["Halswirbelsäule in 2 Ebenen mit Funktionsaufnahmen"] and v4.text.count("## Ergebnis") == 1, v4.text)

# ── rg-Gerüst: seit Georg 18.12.2026 (RH63, Regel georg-funktion-titel) EIN LWS-Abschnitt „… mit Funktionsaufnahmen“ ──
g = NG.geruest([LWSMF, BUE], T, ctx([LWSMF, BUE]))
check("rg-Gerüst (normalgeruest.geruest): EIN LWS-Abschnitt mit Funktionsaufnahmen im Titel (Georg 18.12.2026)",
      g is not None and g.titel == ["Lendenwirbelsäule in 2 Ebenen mit Funktionsaufnahmen", "Beckenübersicht stehend"],
      g and g.titel)

# ── nie zwei gleiche Titel, auch wenn zwei Untersuchungen denselben Senf-Titel tragen ──
check("nie zwei Abschnitte mit gleichem Titel (alle Fälle oben)",
      all(len(titel(x.text)) == len(set(titel(x.text))) for x in (v, v1, v2, v3, v4)))

# ── Rückweg KOMPAKT_SENF = befund: alter Senf-Weg, aber Sätze je Untersuchung ──
va = K.vorschlag([LWSMF, BUE], T, senf=SENF, ctx=ctx([LWSMF, BUE]), ibl_bausteine=[], senf_im_befund=True)
check("Rückweg (befund): ein LWS-Abschnitt, LWS-Satz bei LWS, Becken-Satz beim Becken (nie LWS-Sätze im Becken)",
      titel(va.text) == ["Röntgen der LWS in 2 Ebenen mit Funktionsaufnahmen", "Röntgen des Beckens"]
      and "Inklination" in va.text.split("## Röntgen des Beckens")[0] and "LWS" not in va.text.split("## Röntgen des Beckens")[1],
      va.text)
c = cfg.Config()
check("config: Standard = Senf nicht im Befund", c.kompakt_senf_befund is False and K.SENF_IM_BEFUND is False)
ini = ROOT / "tests" / "offline" / "_tmp_kompakt_senf.ini"
try:
    ini.write_text("[SETTINGS]\nKOMPAKT_SENF = befund\n", encoding="utf-8")
    c2 = cfg.load_config(str(ini))
    check("config.ini KOMPAKT_SENF = befund → Rückweg an", c2.kompakt_senf_befund is True)
except Exception as ex:  # noqa: BLE001
    check("config.ini KOMPAKT_SENF = befund → Rückweg an", False, repr(ex))
finally:
    if ini.exists():
        ini.unlink()
src = (ROOT / "source_code" / "RaKScribe.py").read_text(encoding="utf-8")
check("EXE: Schalter an kompakt.vorschlag, Senf-Hinweise in die Fußleiste",
      'senf_im_befund=bool(getattr(CFG, "kompakt_senf_befund", False))' in src
      and 'senf_vorschlag=bool(getattr(CFG, "kompakt_senf_vorschlag", True))' in src
      and '_kp_warnung_setzen("senf"' in src and '("cas", "ibl", "senf")' in src)

print("\n" + ("✅ alle Prüfungen bestanden" if not fails else f"❌ {fails} FAIL"))
sys.exit(1 if fails else 0)
