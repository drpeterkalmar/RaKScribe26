#!/usr/bin/env python3
r"""Qualitäts-Regressionsgate (kaiscribe-diagnose-beschreibung-n2, Stufe 2b, Georg 16.12.2026: „Das darf auch nie wieder
raus!!! … Wir wollen dich besser machen. Nicht schlechter.“).

Fester Referenzsatz (tests/regel_register/qualitaet_referenz.json): jeder Fall des Nur-Befund-Wegs aus
  - fp:<id>  Fähigkeiten-Parität (tests/regel_register/faehigkeiten_paritaet.json – Diktate des klassischen Wegs Okt/Nov),
  - bs:<id>  Diagnose → Beschreibung mit aufgezeichneter KI-Antwort (tests/offline/beschreibung_faelle.json, RH-Fälle),
  - nb:<id>  Soll-Fälle art „nurbefund“ (tests/regel_register/soll_faelle.json, Übungsfälle rg/kp),
  - ub:<id>  Übungsdienst-Ablagen Okt/Nov (tests/regel_register/uebung_ablagen.json: Diktat der Übung maskiert, rg/kp;
             vm_uebung.py ablage-referenz),
mit dem Ergebnis der festen Prüfungen PRUEF (unten) für die damals freigegebene Fassung. Gate: jede Prüfung, die ein Fall
in der Referenz bestand, muss er weiter bestehen („mindestens gleich gut“) – sonst rot, keine Freigabe.
Gutachter (optional, --gutachter): Fälle, deren Text sich gegenüber der Referenz geändert hat, beurteilt Claude (Konto A,
nur diese synthetischen Übungsdiktate, keine Patientendaten): „schlechter“ = rot.

  python3 tools/uebung/qualitaet_gate.py [--quelle source_code] [--gutachter]           → rc 0 = grün
  python3 tools/uebung/qualitaet_gate.py --referenz-schreiben --quelle <freigegebene Fassung>/source_code
      (Referenz nur bewusst neu schreiben – z. B. nach einer von Georg/Peter gewollten Änderung –, Grund im Commit)
Eingehängt in tools/uebung/freigabe.py; Test tests/offline/test_qualitaet_gate.py.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys

# rh9-n2 (Georg 20.12.2026, Nachtrag 5, RH14): Vergleichssatz steht unnummeriert vor den Punkten (Sync befund_regeln._UNNUM_RE)
_VERGLEICHSSATZ = re.compile(r"^(?:im\s+übrigen\s+)?unveränderter\s+befund\s+im\s+vergleich\s+zu[rm]?\s+vor"
                             r"|^im\s+vergleich\s+zu[rm]?\s+(?:voruntersuchung|voraufnahme|vorbefund)(?:\s+vom\s+[\d.]+)?\s*,?\s+"
                             r"(?:befundkonstanz|befund\s+konstan|konstanter\s+befund|unverändert|keine\s+(?:wesentliche\s+)?"
                             r"(?:befund)?änderung|im\s+wesentlichen\s+unverändert|gleichbleibend|stationär|stabil)[^\n]{0,40}$"
                             # kaiscribe-wortlaut-durchsicht-n1 (Georg 28.12.2026): auch Progredienz/Regredienz und eingeschränkte Beurteilbarkeit
                             r"|^im\s+vergleich\s+zur\s+voruntersuchung(?:\s+vom\s+[\d.]+)?\s+(?:[a-zäöüß]+e\s+)?befund(?:progredienz|regredienz)\.?$"
                             r"|^(?:[a-zäöüß]+\s+)?eingeschränkte\s+beurteilbarkeit\b[^.;:]{0,90}\.?$|^soweit\s+bei\s+eingeschränkter\s+beurteilbarkeit\b", re.I)

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, HIER)
sys.path.insert(0, os.path.join(REPO, "tools"))
REFERENZ = os.path.join(REPO, "tests", "regel_register", "qualitaet_referenz.json")
FP = os.path.join(REPO, "tests", "regel_register", "faehigkeiten_paritaet.json")
BS = os.path.join(REPO, "tests", "offline", "beschreibung_faelle.json")
UB = os.path.join(REPO, "tests", "regel_register", "uebung_ablagen.json")

_STEUER = re.compile(r"(?<![\wäöüß])(?:neue\s+zeile|neuzeile|absatz|punkt|komma|doppelpunkt)(?![\wäöüß])", re.I)
_PLATZ = re.compile(r"\[[^\]\n]{1,40}\]")
_NORMAL_ERG = re.compile(r"^(?:\d+\.\s*)?(?:regelrechte darstellung|unauffälliger befund|altersentsprechend|normalbefund)", re.I)
_WORT = re.compile(r"[A-Za-zÄÖÜäöüß]{5,}")
_GRAD = re.compile(r"^(?:gering|mäßig|mässig|mittel|hochgradig|deutlich|leicht|kleine?r?s?|große?r?s?|beginnend|"
                   r"(?:zweit|dritt|viert|fünft|sechst|siebt|acht|neunt|zehnt)ens)", re.I)
_NUR_NORMAL = re.compile(r"^(?:(?:ansonsten|im übrigen|sonst|übrigens)\s+)?(?:alles\s+)?(?:(?:unauffällig|regelrecht|normal|altersentsprechend)\w*(?:\s+[\wäöüß-]*befund)?"
                         r"|keine\s+(?:weiteren\s+)?auffälligkeiten)\.?$", re.I)   # n7 (RH114): „Sonst keine Auffälligkeiten.“


def _lies(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def abschnitte(text):
    """→ [(titel, befund, ergebnis_zeilen)]"""
    out, titel, sek, bef, erg = [], "", None, [], []
    for z in (text or "").split("\n"):
        s = z.strip()
        if s.startswith("## "):
            k = s[3:].strip().lower().rstrip(":")
            if k == "befund":
                sek = "b"
                continue
            if k == "ergebnis":
                sek = "e"
                continue
            if titel or bef or erg:
                out.append((titel, " ".join(bef), erg))
            titel, sek, bef, erg = s[3:], None, [], []
            continue
        if not s:
            continue
        (erg if sek == "e" else bef).append(s)
    if titel or bef or erg:
        out.append((titel, " ".join(bef), erg))
    return out


def _saetze(t):
    return [x.strip() for x in re.split(r"(?<=[.!?])\s+(?=[A-ZÄÖÜ])", t or "") if x.strip()]


def pruefungen(text, diktat, relevant):
    """Feste Prüfungen → {name: bestanden}. diktat = diktierte Befundsätze (ohne Befehle), relevant(satz) → bool."""
    a = abschnitte(text)
    tl = (text or "").lower()
    r = {}
    r["kein_steuerwort"] = not _STEUER.search(text or "")
    r["kein_platzhalter"] = not _PLATZ.search(text or "")
    r["befund_nie_im_uebrigen_am_anfang"] = all(not re.match(r"(?:im übrigen|ansonsten)", b.strip(), re.I) for _t, b, _e in a)
    # nichts Diktiertes verloren: ≥ 70 % der Inhaltswörter (ohne Grad-Adjektive) jedes Satzes stehen im Text
    verloren = []
    for s in diktat:
        if _NUR_NORMAL.match(s.strip()):          # „Unauffällig.“/„Unauffälliger Befund.“ bestätigt nur das Gerüst
            continue
        w = [x.lower() for x in _WORT.findall(s) if not _GRAD.match(x)]
        if w and sum(1 for x in w if x in tl) < 0.7 * len(w):
            verloren.append(s)
    r["diktat_erhalten"] = not verloren
    # Ergebnis widerspricht keiner diktierten Pathologie (nicht nur „Regelrechte Darstellung/Unauffälliger Befund“)
    patho = [s for s in diktat if relevant(s)]
    if patho:
        erg = [z for _t, _b, e in a for z in e]
        r["ergebnis_nicht_unauffaellig_bei_pathologie"] = bool(erg) and not all(_NORMAL_ERG.match(z) for z in erg)
    else:
        r["ergebnis_nicht_unauffaellig_bei_pathologie"] = True
    ok_nr = True
    for _t, _b, e in a:
        e = [z for z in e if not z.lower().startswith(("vergleich zur", "anmerkung"))
             and not _VERGLEICHSSATZ.match(z)
             and not re.match(r"(?:ACR|BI-?RADS)\s*:", z, re.I)]      # Mammo-Wertzeilen sind keine Punkte
        if len(e) >= 2 and any(not z.startswith(f"{i}. ") for i, z in enumerate(e, 1)):
            ok_nr = False
        if len(e) == 1 and re.match(r"\d+\.\s", e[0]):
            ok_nr = False
    r["ergebnis_nummeriert"] = ok_nr
    wt_ok, doppelt = True, False
    for _t, b, _e in a:
        ss = _saetze(b)
        idx = [i for i, s in enumerate(ss) if re.search(r"weichteil", s, re.I) and not s.lower().startswith("anmerkung")
               and re.search(r"unauffällig|normal|regelrecht|o\.\s?b\.|\bkein", s, re.I)]   # n5: nur der Normalsatz
        #   (diktierte „Weichteilverkalkungen …“ sind ein Befund, danach darf weiter diktiert werden)
        if idx:
            for s in ss[idx[-1] + 1:]:
                if not re.match(r"(?:anmerkung|ansonsten unauffällige weichteile|die mitabgebildeten|\(?ib lab)", s, re.I):
                    wt_ok = False
        n = [s.lower() for s in ss if len(s) > 12]
        doppelt = doppelt or len(n) != len(set(n))
    r["weichteil_satz_am_ende"] = wt_ok
    r["keine_doppelten_saetze"] = not doppelt
    return r


def faelle_rechnen(quelle):
    import befund_kette as BK  # noqa: PLC0415
    import beschreibung_probe as P  # noqa: PLC0415
    import soll_faelle as S  # noqa: PLC0415
    F = BK.fassung(quelle)
    with F._eingesetzt():
        import normalgeruest as ng  # noqa: PLC0415
        import nur_befund as nb  # noqa: PLC0415
        rel = getattr(ng, "ergebnisrelevant_nb", ng.ergebnisrelevant)

        def befehl(s):
            try:
                return nb.befehl(s)
            except Exception:  # noqa: BLE001
                return None
        aus = {}

        def dikt(texte):
            return [s for t in texte for s in nb.saetze(t) if befehl(s) is None]
        fp = _lies(FP)
        for f in fp["faehigkeiten"]:
            st = F.nur_befund([{"art": "diktat", "text": d} for d in f["diktat"]], fp["untersuchungen"][f["untersuchung"]],
                              None, None, "rg") or {}
            aus["fp:" + f["id"]] = (st.get("text", ""), dikt(f["diktat"]), f["diktat"])
        for f in _lies(BS)["faelle"]:
            roh = f["antworten"]
            _v, st, _g = P.rechnen(F, f, lambda p, i, roh=roh: roh[i] if i < len(roh) else "{}")
            aus["bs:" + f["id"]] = (st.text, dikt(f["diktat"]), f["diktat"])
        for f in S.faelle_lesen():
            if f.get("art") != "nurbefund":
                continue
            try:
                ist = S.exe_ist(F, f)
            except Exception as ex:  # noqa: BLE001
                ist = {"text": f"FEHLER {type(ex).__name__}"}
            ev = [e.get("text", "") for e in f.get("ereignisse") or [] if e.get("art") == "diktat"]
            aus["nb:" + f["id"]] = (ist.get("text") or "", dikt(ev), ev)
        # n2-übung (17.12.2026): Übungsdienst-Ablagen Okt/Nov – Diktat der Übung (maskiert) durch den Nur-Befund-Weg (rg)
        for f in (_lies(UB)["faelle"] if os.path.isfile(UB) else []):
            ev = [z.strip() for z in (f.get("diktat") or "").split("\n") if z.strip()]
            try:      # KI-Schritte (Diagnose → Beschreibung) mit der festen Attrappe der Soll-Fälle, wie soll_faelle.exe_ist
                ant = {}
                evs = [{"art": "diktat", "text": d} for d in ev]
                st = F.nur_befund(evs, f["leistungen"], None, None, "rg", antworten=ant) or {}
                for _r in range(2):
                    offen = [p for p in st.get("prompts") or [] if p["id"] not in ant]
                    if not offen:
                        break
                    for p in offen:
                        ant[p["id"]] = S.attrappe(p["prompt"])
                    st = F.nur_befund(evs, f["leistungen"], None, None, "rg", antworten=ant) or {}
            except Exception as ex:  # noqa: BLE001
                st = {"text": f"FEHLER {type(ex).__name__}"}
            aus["ub:" + f["id"]] = (st.get("text", ""), dikt(ev), ev)
        return {k: {"text": t, "diktat": roh, "pruef": pruefungen(t, d, rel)} for k, (t, d, roh) in aus.items()}


def _hash(t):
    return hashlib.sha1((t or "").encode("utf-8")).hexdigest()[:12]


GUTACHTER = """Du bist Radiologe (Röntgen am Kai, Österreich) und vergleichst zwei Fassungen desselben Befunds aus dem
Befund-Assistenten KaiScribe (gleiches Diktat). Regeln der Praxis: Diktat wörtlich, nie schärfer, Seite/Grad nur wie
diktiert, Ergebnis nummeriert ab 2 Punkten, keine Widersprüche zwischen Normalsätzen und Pathologie, Weichteil-Satz am
Ende, K&L-Klammer bei Arthrose-Grad, Verlaufsvergleich zuerst (oben im Befund, 1. Ergebnispunkt), nichts Diktiertes
verloren; Schreibweisen: MTP an Zehen/Fuß, MCP an Fingern/Hand, Venen „TVT“ nie „DVT“; „Geringer Gelenkerguss. Ansonsten
unauffällige Weichteile.“
Das Diktat enthält auch Sprachbefehle, die NIE im Text stehen: „Korrigiere X durch/statt Y“ (Korrektur ausführen),
„Zweitens …“ (Ergebnispunkt 2), „neue Zeile“, „Fertig“, „Notiz: …“, „Unauffällig(er Befund).“ (bestätigt nur den
Normaltext, muss nicht als Satz im Befund stehen).
Antworte NUR mit JSON {"urteil": "besser"|"gleich"|"schlechter", "warum": "≤ 20 Wörter"} – „schlechter“ nur, wenn B
gegenüber A eine Regel verletzt oder Inhalt verliert/erfindet."""


def gutachter(alt, neu, diktat):
    import wortlaut.ki as ki  # noqa: PLC0415  (tools/wortlaut/ki.py, Claude Konto A, kein Gemini)
    t = f"Diktat: {' / '.join(diktat)}\n\n### A (freigegebene Fassung)\n{alt}\n\n### B (neue Fassung)\n{neu}"
    antwort = ki.llm(GUTACHTER, t, modell=ki.SONNET, stufe="qualitaet-gate", max_tokens=400)
    m = re.search(r"\{.*\}", antwort or "", re.S)
    if not m:
        raise ValueError("keine JSON-Antwort")
    return json.loads(m.group(0))


def _ref_eintrag(v):
    return {"bestanden": sorted(n for n, ok in v["pruef"].items() if ok),
            "nicht": sorted(n for n, ok in v["pruef"].items() if not ok), "hash": _hash(v["text"]), "text": v["text"]}


def urteil(alt, neu, diktat, g=None):
    """Gutachter-Urteil alt → neu, „schlechter“ nur bestätigt. Gutachter streut und hat eine Reihenfolge-Neigung (n2-übung
    17.12.2026, fp:beckenschiefstand: „B schlechter“ in BEIDEN Reihenfolgen, obwohl die feste Prüfung weichteil_satz_am_ende
    die neue Fassung besser zeigt) → 2. Lauf mit vertauschten Fassungen (neu als A, alt als B). Bestätigt nur, wenn die alte
    Fassung dort NICHT ebenfalls „schlechter“ ist (sonst widerspricht sich der Gutachter → uneinig, nicht rot)."""
    g = g or gutachter
    try:
        u = g(alt, neu, diktat)
    except Exception as ex:  # noqa: BLE001
        return {"urteil": "?", "warum": f"Gutachter nicht erreichbar: {type(ex).__name__}"}
    if (u or {}).get("urteil") != "schlechter":
        return u
    try:
        u2 = g(neu, alt, diktat)
    except Exception:  # noqa: BLE001
        return u                                    # 2. Lauf nicht erreichbar → 1. Urteil gilt (lieber rot)
    if (u2 or {}).get("urteil") == "schlechter":
        return dict(u, urteil="uneinig", warum=f"1. Lauf schlechter ({u.get('warum')}), vertauscht ebenfalls schlechter "
                                               f"für die alte Fassung – Widerspruch")
    return u


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quelle", default=os.path.join(REPO, "source_code"))
    ap.add_argument("--referenz-schreiben", action="store_true")
    ap.add_argument("--referenz-ergaenzen", action="store_true",
                    help="nur Fälle, die noch nicht in der Referenz stehen, mit --quelle (freigegebene Fassung) hinzufügen")
    ap.add_argument("--nur", default="", help="mit --referenz-ergaenzen: nur Fälle dieser Art, z. B. ub")
    ap.add_argument("--gutachter", action="store_true")
    ap.add_argument("--json")
    a = ap.parse_args()
    ist = faelle_rechnen(os.path.abspath(a.quelle))
    if a.referenz_schreiben:
        ref = {"_doc": __doc__.split("\n\n")[0] + " Referenz = Prüf-Ergebnis + Text-Hash je Fall der freigegebenen Fassung.",
               "faelle": {k: _ref_eintrag(v) for k, v in sorted(ist.items())}}
        with open(REFERENZ, "w", encoding="utf-8") as f:
            json.dump(ref, f, ensure_ascii=False, indent=1)
            f.write("\n")
        print(f"Referenz geschrieben: {len(ist)} Fälle")
        return 0
    if a.referenz_ergaenzen:      # n2-übung 17.12.2026: neue Fälle (ub:) dazu, bestehende Einträge bleiben unberührt
        voll = _lies(REFERENZ)
        dazu = {k: _ref_eintrag(v) for k, v in sorted(ist.items())
                if k not in voll["faelle"] and (not a.nur or k.split(":")[0] == a.nur)}
        voll["faelle"] = dict(sorted({**voll["faelle"], **dazu}.items()))
        with open(REFERENZ, "w", encoding="utf-8") as f:
            json.dump(voll, f, ensure_ascii=False, indent=1)
            f.write("\n")
        print(f"Referenz ergänzt: {len(dazu)} neue Fälle ({', '.join(sorted({k.split(':')[0] for k in dazu})) or '-'}), "
              f"{len(voll['faelle'])} gesamt")
        return 0
    ref = _lies(REFERENZ)["faelle"]
    rot, besser, geaendert = [], [], []
    for k, r in ref.items():
        v = ist.get(k)
        if v is None:
            rot.append((k, "Fall fehlt im Referenzsatz-Lauf (Fall gelöscht?)"))
            continue
        schlechter = [n for n in r["bestanden"] if not v["pruef"].get(n)]
        if schlechter:
            rot.append((k, "schlechter: " + ", ".join(schlechter)))
        gb = [n for n in r["nicht"] if v["pruef"].get(n)]
        if gb:
            besser.append((k, ", ".join(gb)))
        if _hash(v["text"]) != r["hash"]:
            geaendert.append(k)
    neu = [k for k in ist if k not in ref]
    neu_rot = [(k, [n for n, ok in ist[k]["pruef"].items() if not ok]) for k in neu]
    neu_rot = [(k, n) for k, n in neu_rot if n]
    urteile = {}
    if a.gutachter and geaendert:
        for k in geaendert:
            u = urteil(ref[k]["text"], ist[k]["text"], ist[k].get("diktat") or [])
            urteile[k] = u
            if (u or {}).get("urteil") == "schlechter":
                rot.append((k, "Gutachter: schlechter – " + str(u.get("warum"))))
    for k, g in rot:
        print(f"❌ {k}: {g}")
    for k, g in besser:
        print(f"⬆️  {k}: jetzt bestanden {g}")
    for k, n in neu_rot:
        print(f"ℹ️  neuer Fall {k} (nicht in der Referenz) besteht nicht: {', '.join(n)}")
    for k, u in urteile.items():
        print(f"🩺 {k}: {u.get('urteil')} – {u.get('warum')}")
    print(f"\nQualitäts-Gate: {len(ref)} Referenzfälle, {len(rot)} rot, {len(besser)} besser, {len(geaendert)} Texte geändert, "
          f"{len(neu)} neue Fälle")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump({"rot": rot, "besser": besser, "geaendert": geaendert, "neu": neu, "urteile": urteile}, f,
                      ensure_ascii=False, indent=1)
    return 1 if rot else 0


if __name__ == "__main__":
    sys.exit(main())
