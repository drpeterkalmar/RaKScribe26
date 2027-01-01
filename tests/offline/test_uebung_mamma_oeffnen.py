#!/usr/bin/env python3
"""Gate kaiscribe-uebung-mamma-geruest-oeffnen-n1 (Georg Riegler 29.12.2026): Brustfälle der Übung öffnen für rg mit Gerüst und
Knopf „BI-RADS ein/aus“, egal wessen Fall es war (rg, kp, andere). Vorher rechnete der Dienst mit dem Schalter des damaligen
Arztes: „kein Gerüst“ beim Öffnen, und nach dem ersten Satz waren Titel und Vorbefund weg.

A Öffnen = vorgerechnetes Gerüst = EXE (rg). B nach dem ersten Satz. C Gegenproben: kp, Röntgen, DEXA, /api/live, nichts vorgeschlagen.
Alle Texte und Merkmale erfunden. Aufruf: python3 tests/offline/test_uebung_mamma_oeffnen.py"""
import copy
import json
import pathlib
import re
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools" / "uebung")]
import befund_kette as BK  # noqa: E402
import soll_faelle as S  # noqa: E402
import uebung_dienst as D  # noqa: E402
import uebung_kern as K  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅ " if ok else "❌ ") + name + ("" if ok else f"  → {str(detail)[:900]}"))
    fails += (not ok)


HERD = {"name": "Herd", "merkmale": [
    {"id": "form", "name": "Form", "haupt": True, "werte": [{"id": "wolkig", "text": "wolkig", "adj": "wolkig"}]}]}
KAT = {"version": 1, "mammo": {"herd": HERD}, "sono": {"herd": HERD}}
SOLL = {f["id"]: f for f in S.faelle_lesen()}
BRUST = {"Screening mit Vorbefund": "NB-MAMMO-NUR-MAMMOGRAPHIE", "ohne Vorbefund": "NB-MAMMO-OHNE-VB-GRUND",
         "Vorbefund ab BI-RADS 3": "NB-MAMMO-VB-BIRADS3", "auffälliger Vorschlag": "NB-MAMMO-SENF-AUFFAELLIG",
         "Mammo + Sono gemeinsam": "NB-MAMMO-OEFFNEN", "Mamma-Sono allein": "NB-MAMMASONO-ALLEIN"}
KNIE = {"kurz": "knier", "text": "Knie re. 2 Ebenen", "appc": "", "modalitaet": "Röntgen", "seite": "rechts",
        "vorlage": "kniegelenk_in_2_ebenen", "ohne_vorlage": False, "bekannt": True}
DEXA = {"kurz": "dexa", "text": "Osteodensitometrie", "appc": "", "modalitaet": "DEXA", "seite": None, "vorlage": None,
        "ohne_vorlage": True, "bekannt": True}
SATZ = "Rechts bei 10 Uhr Herd, 6 mm."


def werte(text):
    return re.findall(r"BI-?RADS:?\s*[0-6]", text)


faelle = []
for name, sid in BRUST.items():
    for arzt in ("rg", "kp", "yy"):
        faelle.append(dict(copy.deepcopy(SOLL[sid]), id=f"{name}/{arzt}", kuerzel=arzt, ereignisse=[]))
# Mammographie schon befundet, Sono noch offen (nachbefund: Schalter je Kürzel, rg an, kp aus)
teil = dict(copy.deepcopy(SOLL["NB-MAMMO-OEFFNEN"]), id="teils befundet/kp", kuerzel="kp", ereignisse=[], befundstand={
    "pruefbar": True, "befunde": [{"titel": ["Mammographie beidseits"], "datum": "2026-12-15", "kuerzel": "yy", "text": True, "quelle": "cas"}]})
faelle.append(teil)
for name, leist in (("Röntgen", [KNIE]), ("DEXA", [DEXA])):
    for arzt in ("rg", "kp"):
        faelle.append({"id": f"{name}/{arzt}", "art": "nurbefund", "kuerzel": arzt, "leistungen": [leist[0]], "ereignisse": []})

with tempfile.TemporaryDirectory() as td:
    basis = pathlib.Path(td) / "basis"
    basis.mkdir()
    (basis / "konten.json").write_text(json.dumps({"rg": K.kennwort_hash("x-1"), "kp": K.kennwort_hash("x-2")}))
    ids = S.basis_bauen(str(basis), faelle=faelle)
    (basis / "daten" / "birads_auswahl.json").write_text(json.dumps(KAT))
    d = D.Dienst(str(basis), ablage=str(pathlib.Path(td) / "a"))
    d.ks_prog = str(ROOT / "source_code")
    fa = BK.fassung(d.ks_prog)
    vor = d.geruest(S.SOLL_TAG)["faelle"]

    def nb(fid, *texte, k="rg"):
        return d.nur_befund(S.SOLL_TAG, ids[fid], [{"art": "diktat", "text": t} for t in texte], kuerzel=k, antworten={}) or {}

    # A
    for name, sid in BRUST.items():
        exe = S.exe_ist(fa, dict(copy.deepcopy(SOLL[sid]), kuerzel="rg", art=None, diktat="", ereignisse=[]))["text"]
        exe = fa.mammo_anzeige(exe, "rg")      # mammo-befundkonstanz-n1: in der Übung (rg) ohne die Zeile „Vorbefund vom … übernommen“
        exe = fa.brust_geruest(exe, SOLL[sid]["leistungen"], "rg")      # kaiscribe-brust-regeln-0101-n1: Titelzusatz der Sitzung
        for arzt in ("rg", "kp", "yy"):
            fid = f"{name}/{arzt}"
            g, st = vor[ids[fid]]["rg"], nb(fid)
            check(f"A {fid}: öffnet mit Gerüst = vorgerechnet = EXE", bool(g["text"]) and g.get("normal")
                  and st.get("text") == g["text"] and S.norm(exe) == S.norm(g["text"]), (st.get("text"), g["text"], exe))
            check(f"A {fid}: Knopf da, keine Auswahlzeile", st.get("birads") == {"zeilen": [], "pruef": [], "an": True}, st.get("birads"))
            # B
            s1 = nb(fid, SATZ)
            t0, t1 = st.get("text") or "", s1.get("text") or ""
            check(f"B {fid}: nach dem ersten Satz bleibt der Titel, Satz im Befund, eine Auswahlzeile",
                  t0 and t1.startswith(t0.split("\n")[0]) and "10 Uhr" in t1 and len(s1["birads"]["zeilen"]) == 1, t1)
            check(f"B {fid}: kein BI-RADS-Wert dazugekommen", set(werte(t1)) <= set(werte(t0)), t1)
            check(f"B {fid}: wie beim eigenen Fall", t1 == nb(f"{name}/rg", SATZ).get("text"), t1)
    for n in ("Screening mit Vorbefund", "Mammo + Sono gemeinsam"):
        st = nb(f"{n}/kp", SATZ)
        t = st.get("text", "")
        check(f"B {n}/kp: Vorbefund bleibt nach dem ersten Satz, seine Herkunft steht neben dem Befund", "Prüfen: Vorbefund vom" not in t
              and "Involutiver Drüsenkörper." in t and any(h.startswith("Text stammt vom Vorbefund vom") for h in st["hinweise"]), st)
    for n in ("ohne Vorbefund", "Vorbefund ab BI-RADS 3", "auffälliger Vorschlag"):
        t = nb(f"{n}/kp").get("text", "")
        check(f"A {n}/kp: nur „Befund bitte diktieren“, kein BI-RADS-Wert", "Befund bitte diktieren" in t and "## Ergebnis" not in t
              and not re.search(r"BIRADS: ", t), t)
    g = vor[ids["teils befundet/kp"]]["rg"]
    check("A teils befundet/kp: gleiche offene Leistungen wie vorgerechnet", nb("teils befundet/kp").get("text", "") == g["text"]
          and g["text"].startswith("## Mammasonographie beidseits"), (g, nb("teils befundet/kp").get("text")))
    d.birads_an_setzen("rg", False)
    check("A Knopf aus bleibt beim nächsten Öffnen gemerkt", nb("ohne Vorbefund/kp").get("birads", {}).get("an") is False)

    # C
    for name in BRUST:
        check(f"C {name}: kp angemeldet, kp-Fall → unverändert ohne Gerüst und Knopf", nb(f"{name}/kp", k="kp") == {})
        check(f"C {name}: kp angemeldet, Diktat → ohne Knopf", "birads" not in nb(f"{name}/kp", SATZ, k="kp"))
    neu, D_alt = {}, BK.Fassung.mammo_sicht
    for lauf in ("neu", "alt"):
        if lauf == "alt":
            BK.Fassung.mammo_sicht = lambda *_a: False      # Verhalten vor diesem Auftrag
        neu[lauf] = {(f, t, k): nb(f, *t, k=k) for f in ids if f.startswith(("Röntgen", "DEXA")) for t in ((), ("Alles unauffällig.",))
                     for k in ("rg", "kp")}
        neu[lauf].update({(f, t, "kp"): nb(f, *t, k="kp") for f in ids if "/" in f and not f.startswith(("Röntgen", "DEXA"))
                          for t in ((), (SATZ,))})
    BK.Fassung.mammo_sicht = D_alt
    check("C Röntgen, DEXA (rg, kp) und alle Brustfälle mit kp: bit-gleich wie vorher", neu["neu"] == neu["alt"]
          and any(x.get("text") for x in neu["neu"].values()))
    check("C klassische Ansicht (/api/live): Brustfall weiter ohne Gerüst", all(
        d.geruest_live(S.SOLL_TAG, ids[f"{n}/{a}"], "") is None for n in BRUST for a in ("rg", "kp")))
    fa.namen.discard("normalgeruest")
    check("C alte Fassung ohne normalgeruest: kein Fehler", fa.mammo_sicht(teil["leistungen"], "rg") is False)
    fa.namen.add("normalgeruest")

print(f"\n{'ALLE GRÜN' if not fails else f'{fails} ROT'}")
sys.exit(1 if fails else 0)
