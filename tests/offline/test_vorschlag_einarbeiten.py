#!/usr/bin/env python3
"""kaiscribe-vorschlag-einarbeiten-n1 (Georg 25.12.2026, Übung RH1: „Ich hätte gerne eine option wo du den text auch
mitänderst“): „Vorschlag einarbeiten“ wirkt wie ein Diktat derselben Diagnosen, „übernehmen“ bleibt 1:1.
Wortlaute stehen als Soll-Fälle (RH1-…, KNIE-ERGUSS-…); hier: Befehle, Sperren, Rückgängig, nie schärfer, Schnittstelle.
Aufruf: python3 tests/offline/test_vorschlag_einarbeiten.py"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools" / "uebung")]
import befund_kette as BK  # noqa: E402

F = BK.fassung(str(ROOT / "source_code"))
FEHLER = []


def check(name, ok, info=""):
    print(("OK  " if ok else "ROT ") + name + ("" if ok else f"\n     {info}"))
    if not ok:
        FEHLER.append(name)


def L(kurz, text, seite, vorlage, mod="Röntgen"):
    return {"kurz": kurz, "text": text, "appc": "", "modalitaet": mod, "seite": seite, "vorlage": vorlage,
            "ohne_vorlage": False, "bekannt": True}


def senf(zeilen, us, art="Röntgen"):
    return {"v": 3, "nr": "209912120001", "status": "fertig", "befund": "auffaellig", "zeilen": zeilen,
            "eintraege": [{"id": f"e{i}", "status": "fertig", "art": art, "untersuchung": u, "befund": "auffaellig"}
                          for i, u in enumerate(us)]}


LWS = L("lws", "LWS", None, "lendenwirbelsäule_in_2_ebenen")
KNIE = L("knie2r", "Kniegelenk re. 2 Ebenen", "rechts", "kniegelenk_in_2_ebenen")
Z = ["RH 1 · lws · Befund: Geringe Retrolisthesis L1 versus L2, L2 versus L3 und L3 versus L4. Geringe Osteochondrose und "
     "ventrale Spondylose, betont L3/4. Mäßige Spondylarthrosen der unteren LWS, betont L4/5 und L5/S1.",
     "RH 1 · lws · Ergebnis: Geringe degenerative Retrolisthesis L1 bis L4, geringe Osteochondrosis und Spondylosis, betont "
     "L3/4, mäßige Spondylarthrosen der unteren LWS.",
     "RH 1 · lws · Nebenbefund: Gefäßverkalkungen der Aorta abdominalis und der Iliacalgefäße."]
S1 = senf(Z, ["lws"])


def nb(texte, leist=None, s=S1, kz="rg", ant=None):
    return F.nur_befund([{"art": "diktat", "text": t} for t in texte], leist or [LWS], None, kuerzel=kz, senf=s,
                        antworten=ant if ant is not None else {}) or {}


with F._eingesetzt():
    import nb_sitzung as NBS  # noqa: E402
    import normalgeruest as NG  # noqa: E402
    import nur_befund as M  # noqa: E402

    # ── A Befehle ──
    soll = {"Vorschlag einarbeiten.": ("senf_alle", ()), "Senf einarbeiten": ("senf_alle", ()),
            "Senfeinarbeiten": ("senf_alle", ()), "Senfin einarbeiten.": ("senf_alle", ()),
            "Vorschlag ein arbeiten": ("senf_alle", ()), "Alle Vorschläge einarbeiten.": ("senf_alle", ()),
            "Vorschlag in den Text einarbeiten.": ("senf_alle", ()), "Arbeite den Vorschlag ein.": ("senf_alle", ()),
            "Vorschlag 2 einarbeiten.": ("senf_nr", (2,)), "Senf zwei einarbeiten": ("senf_nr", (2,)),
            "Vorschlag 1 und 2 einarbeiten.": ("senf_nr", (1, 2)), "Arbeite Vorschlag 2 ein.": ("senf_nr", (2,)),
            "Vorschlag außer 2 einarbeiten.": ("senf_ausser", (2,))}
    ist = {t: (lambda b: b and (b.art, b.nummern))(M.befehl(t)) for t in soll}
    check("A1 Sprachbefehle (auch „Senf“, zusammengeschrieben, Zahlwort)", ist == soll,
          {t: ist[t] for t in soll if ist[t] != soll[t]})
    check("A2 alle tragen einarbeiten=True, „übernehmen“ nicht", all(M.befehl(t).einarbeiten for t in soll)
          and not any(M.befehl(t).einarbeiten for t in ("Vorschlag übernehmen.", "Vorschlag 2 übernehmen.")))
    check("A3 Befundsätze bleiben Befundsätze", all(M.befehl(t) is None for t in (
        "Der Vorschlag wurde eingearbeitet.", "Mäßige Osteochondrose L3/L4.", "Einarbeitung des Transplantats.")))
    check("A4 Leiste: S✎ → „Vorschlag einarbeiten.“ wie Web", NBS.leisten_text("senf_einarbeiten") == "Vorschlag einarbeiten."
          and "'Vorschlag einarbeiten.'" in (ROOT / "web_app/src/nurBefund.ts").read_text(encoding="utf-8")
          and any(z["ereignis"] == "senf_einarbeiten" for z in NBS.leiste()))

    # ── B Wirkung ──
    dik = nb(["Geringe Retrolisthesis L1/L2, L2/L3 und L3/L4. Geringe Osteochondrose und ventrale Spondylose, betont L3/4. "
              "Mäßige Spondylarthrosen der unteren LWS, betont L4/5 und L5/S1. Gefäßverkalkungen der Aorta abdominalis und "
              "der Iliacalgefäße."], s=None)
    ein, ue = nb(["Vorschlag einarbeiten."]), nb(["Vorschlag übernehmen."])
    check("B1 eingearbeitet = diktiert, wörtlich", ein["text"] == dik["text"], (ein["text"], dik["text"]))
    check("B2 Beschreibungs-Schritt wie beim Diktat (1 Aufruf), „übernehmen“ ohne", len(ein["prompts"]) == len(dik["prompts"])
          == 1 and not ue["prompts"])
    beide = nb(["Vorschlag übernehmen.", "Vorschlag einarbeiten."])
    check("B3 erst übernommen, dann eingearbeitet: nichts doppelt", beide["text"] == ein["text"]
          and beide["text"].count("Retrolisthesis") == 2, beide["text"])
    check("B4 zweimal einarbeiten: nichts doppelt",
          nb(["Vorschlag einarbeiten.", "Vorschlag einarbeiten."])["text"] == ein["text"])
    zur = nb(["Vorschlag übernehmen.", "Vorschlag einarbeiten.", "Rückgängig."])
    check("B5 Rückgängig = Stand davor (übernommen, nicht eingearbeitet)", zur["text"] == ue["text"] and not zur["prompts"]
          and [x["eingearbeitet"] for x in zur["senf"]] == [False, False] and all(x["uebernommen"] for x in zur["senf"]))
    check("B6 Knöpfe: Stand sagt eingearbeitet je Punkt", [x["eingearbeitet"] for x in nb(["Vorschlag 2 einarbeiten."])["senf"]]
          == [False, True] and ein["einarbeiten"] is True)
    antw = {ein["prompts"][0]["id"]: json.dumps({"ersetzen": [], "ergaenzen": []})}
    check("B7 Antwort des Beschreibungs-Schritts erledigt den Aufruf", not nb(["Vorschlag einarbeiten."], ant=antw)["prompts"])

    # ── C nie schärfer, Diktat gewinnt ──
    for name, tt in (("danach", ["Vorschlag einarbeiten.", "Mäßige Osteochondrose L3/L4."]),
                     ("davor", ["Mäßige Osteochondrose L3/L4.", "Vorschlag einarbeiten."])):
        t = nb(tt)["text"]
        check(f"C1 anderer Grad {name} diktiert: Diktat gilt, Rest bleibt", "Mäßige Osteochondrose L3/L4." in t
              and "Geringe Osteochondrose" not in t and "Geringe ventrale Spondylose, betont L3/4." in t, t)
    zahlen = set(re.findall(r"[LSTC]\d+", " ".join(Z)))
    check("C2 keine neue Höhe", set(re.findall(r"[LSTC]\d+", ein["text"])) <= zahlen)
    SK = senf(["RH 5 · knie2r · Befund: Kleiner Gelenkerguss.", "RH 5 · knie2r · Befund: Fissur am Tibiaplateau lateral fraglich.",
               "RH 5 · knie2r · Befund: Suspekte Raumforderung im distalen Femur."], ["knie2r"])
    alle = nb(["Vorschlag einarbeiten."], [KNIE], SK)
    check("C3 Trauma/Tumor nie über „alle“", "Kleiner Gelenkerguss." in alle["text"] and "Fissur" not in alle["text"]
          and "Raumforderung" not in alle["text"], alle["text"])
    check("C4 … einzeln per Nummer schon", "Fissur am Tibiaplateau lateral fraglich." in
          nb(["Vorschlag 2 einarbeiten."], [KNIE], SK)["text"])
    check("C5 Nummer gibt es nicht: nichts geändert", nb(["Vorschlag 9 einarbeiten."])["text"] == nb([])["text"])
    check("C6 Wort „Senf“ nie im Stand", not re.search(r"\bsenf", ein["text"] + " ".join(ein["meldungen"]), re.I))

    # ── E Schnittstelle für den Lauf über das ganze Diktat (ganzes_diktat.Protokoll liest genau das) ──
    check("E1 Befehl: art/nummern/einarbeiten", {"art", "nummern", "einarbeiten"} <= set(M.Befehl.__dataclass_fields__))
    check("E2 Satz: herkunft/nr/kopf", {"herkunft", "nr", "kopf"} <= set(M._Satz.__dataclass_fields__
                                                                             if hasattr(M._Satz, "__dataclass_fields__")
                                                                             else M._Satz.__slots__))

    # ── F Listhese ↔ „Stellung zueinander“ (Diktat und beide Übernahme-Wege) ──
    check("F1 übernommen: „Stellung zueinander“ raus", "Stellung zueinander" not in ue["text"], ue["text"])
    REG = [("lws", "LWS", "lendenwirbelsäule_in_2_ebenen", "L4/L5"), ("hws", "HWS", "halswirbelsäule_in_2_ebenen", "C4/C5"),
           ("bws", "BWS", "brustwirbelsäule_in_2_ebenen", "Th8/Th9")]
    for kurz, name, vl, h in REG:
        leist = [L(kurz, name, None, vl)]
        leer = nb([], leist, None)["text"]
        for wort in ("Retrolisthesis", "Anterolisthesis", "Spondylolisthesis"):
            t = nb([f"Geringe {wort} {h}."], leist, None)["text"]
            check(f"F2 {name} {wort}: kein Normalsatz zur Stellung", "Stellung zueinander" in leer
                  and "Stellung zueinander" not in t and f"Geringe {wort} {h}." in t, t)
        t = nb([f"Keine Retrolisthesis {h}."], leist, None)["text"]
        check(f"F3 {name} verneint: Normalsatz bleibt ganz", "Stellung zueinander regelrecht" in t, t)

# ── D Schalter ──
# außerhalb von _eingesetzt: verschachtelt lädt die Fassung ein zweites Modul
block = M.regeln()["senf_einarbeiten"]
alt = block["kuerzel"]
try:
    block["kuerzel"] = []
    aus = nb(["Vorschlag einarbeiten."])
    check("D1 Schalter aus: keine Knöpfe, kein Beschreibungs-Schritt für den Vorschlag", not aus["einarbeiten"]
          and not aus["prompts"], (aus["einarbeiten"], len(aus["prompts"])))
    check("D2 Schalter aus: Befehl landet nie als Text im Befund", "einarbeiten" not in aus["text"], aus["text"])
finally:
    block["kuerzel"] = alt

print(f"\n{'ALLES GRÜN' if not FEHLER else str(len(FEHLER)) + ' ROT'}")
sys.exit(1 if FEHLER else 0)
