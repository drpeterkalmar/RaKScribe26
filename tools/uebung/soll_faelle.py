#!/usr/bin/env python3
r"""Soll-Fälle je KaiScribe-Regel (kaiscribe-uebung-geruest-fehlt-n1, Georg 12.12.2026).

Georg 12.12.2026: „Du solltest es immer vor der Freigabe vorher testen ob es so ist wie es sein soll. Erst dann die neue
Version freigeben“ – „Das gilt auch für alle anderen Regeln!“

tests/regel_register/soll_faelle.json: je Fall Eingabe (CAS-Leistungen im Brücken-Format, IB-Lab-Bausteine, Vorbefund,
Diktat) + erwartetes Befundfeld WÖRTLICH. Jeder Fall läuft
  - hier durch die EXE-Kette (wie RaKScribe.py mit Brücke: Auftrag über cas_auftrag.Kanal, Kontext wie
    _pipeline_kontext, Gerüst beim Öffnen wie _normalgeruest_pruefen, nach dem Diktat normalgeruest.abschluss)
  - und im Browser durch die Übung (tools/uebung/e2e_uebung_web.py --soll: Übungsdienst + Web-App, gerendertes Feld).
Modell = deterministische Attrappe (paritaet.attrappe), in beiden Wegen gleich; die meisten Fälle brauchen gar keins.
art „nurbefund“ (kaiscribe-grundgeruest-bau-a): Ereignisfolge (Diktat-Abschnitte/Sprachbefehle, Markierung überdiktiert) →
nur_befund.rendern; im Browser getippt in die Nur-Befund-Zeile (bzw. Markierung im Befund + Satz), dazu Notizen/Ziel/EOL.
art „senffenster“ (befund-gliederung-mehrere-regionen-n1): Senf-Ablage + IB-Lab-Sätze → Text, den der SpeechMagic-Wächter
einfügt (sm_einfuegen.senf_zeilen), wörtlich. Nur EXE-Kette (kein Befundfeld, darum nicht in Übung/Browser).

Regel ohne Soll-Fall = rot: jede Regel im Register braucht einen Fall, ausgenommen der eingefrorene Altbestand
(tests/regel_register/soll_altbestand.json – darf nur schrumpfen, nie wachsen; Nachrüsten = Folgejob).

  python3 tools/uebung/soll_faelle.py [--quelle source_code] [--bericht datei.md] [--json]
Exit 0 = alle Fälle gleich Soll und jede Regel abgedeckt.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import re
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, HIER)
SOLL = os.path.join(REPO, "tests", "regel_register", "soll_faelle.json")
if not os.path.isfile(SOLL):          # Übungs-VM: vm_uebung legt die Soll-Fälle neben prog (prog\soll_faelle.json)
    SOLL = os.path.join(HIER, "soll_faelle.json")
ALT = os.path.join(REPO, "tests", "regel_register", "soll_altbestand.json")
REGISTER = os.path.join(REPO, "tests", "regel_register", "regeln.json")


def _lies(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def faelle_lesen(pfad=SOLL):
    return _lies(pfad)["faelle"]


def norm(t):
    """Vergleich wörtlich bis auf Zeilenend-Leerzeichen und Leerzeilen am Rand."""
    return "\n".join(z.rstrip() for z in str(t or "").replace("\r\n", "\n").split("\n")).strip("\n")


# kaiscribe-diagnose-beschreibung-n1: Attrappe des Beschreibungs-Schritts (beschreibung.py) – Arthrose mit Grad-Adjektiv als
# Diagnose-Satz im Befundtext → Deskriptor der K&L-TABELLE (radiology_prompt.txt), sonst keine Änderung
_KL = (("beginnend|minimal", "Geringe Osteophytenbildung, fragliche Gelenksspaltverschmälerung."),
       ("geringgradig|gering|leicht", "Geringe Osteophytenbildung mit geringer Gelenksspaltverschmälerung und geringer "
                                     "Randzuschärfung."),
       ("mäßiggradig|mäßig|mittelgradig", "Mäßiggradige Gelenksspaltverschmälerung mit multiplen Osteophyten und "
                                          "subchondraler Sklerosierung."),
       ("hochgradig|ausgeprägt|schwer", "Aufgehobener Gelenksspalt mit ausgeprägter subchondraler Sklerosierung, "
                                        "Zystenbildung und ausgeprägten Osteophyten."))


def attrappe_beschreibung(prompt):
    ers = []
    for m in re.finditer(r"^\[(\d+)\] \(DIAGNOSE\) (.+)$", prompt.split("<abschnitt>", 1)[-1], re.M):
        s = m.group(2).lower()
        if "arthrose" not in s:
            continue
        for muster, text in _KL:
            if re.search(rf"\b(?:{muster})\w*", s):
                ers.append({"nr": int(m.group(1)), "neu": text})
                break
    return json.dumps({"ersetzen": ers, "ergaenzen": []}, ensure_ascii=False)


def _dikt_gleich(d):
    """Vergleichsform eines Diktats: Mit den bestätigten Texten (Übung) steht das Gleiten vereinheitlicht im Auftrag („um 3 mm“)."""
    d = re.sub(r"\b(?:mit|von|um)\s+(?=\d+(?:,\d+)?\s*mm\b)", "um ", d)
    d = re.sub(r"(?<=[CLTS]\d)\s*(?:/|gegenüber|\s)\s*(?=[CLTS]\d)", "/", d)
    d = re.sub(r"uncovertebrale Gelenksarthrose|Uncovertebral(?:gelenks)?arthrose", "Unkovertebralgelenksarthrose", d)
    return " ".join(re.sub(r"[,.\s]+", " ", d).split()).lower()


def attrappe_ganz(prompt):
    """kaiscribe-ganzes-diktat-n1: feste Antwort eines Falls mit Feld „ganz“ ([{diktat, antwort, reparatur}], diktat = Inhalt
    von <diktat> wörtlich). Ohne solchen Fall unbrauchbar → der regelbasierte Befund bleibt (Ordi-Wortlaut, Schalter aus)."""
    d = prompt.rsplit("<diktat>", 1)[1].split("</diktat>")[0].strip()
    for fall in faelle_lesen():
        for g in fall.get("ganz") or []:
            if _dikt_gleich(g["diktat"]) == _dikt_gleich(d):
                return json.dumps(g["reparatur"] if "<pruefung>" in prompt and g.get("reparatur") else g["antwort"],
                                  ensure_ascii=False)
    return "keine Antwort"


def attrappe(prompt):
    """Modell-Attrappe der Soll-Fälle (deterministisch, EXE und Browser gleich): Titel = <untersuchung>, Befund = die
    diktierten Sätze (ohne „Region:“), Ergebnis = erster diktierter Satz. Beschreibungs-Schritt: attrappe_beschreibung."""
    if prompt.lstrip().startswith("Du beschreibst diktierte Diagnosen"):
        return attrappe_beschreibung(prompt)
    if prompt.lstrip().startswith("Du schreibst aus dem ganzen Diktat"):
        return attrappe_ganz(prompt)
    u = prompt.rsplit("<untersuchung>", 1)[1].split("</untersuchung>")[0].strip() if "<untersuchung>" in prompt else "Befund"
    d = prompt.rsplit("<diktat>", 1)[1].split("</diktat>")[0] if "<diktat>" in prompt else ""
    d = " ".join(d.split())
    if ":" in d[:40]:
        d = d.split(":", 1)[1].strip()
    d = d or "Unauffälliger Befund."
    erg = d.split(". ")[0].rstrip(".") + "."
    return f"## {u}\n\n## Befund\n{d}\n\n## Ergebnis\n{erg}"


def exe_ist(f, fall):
    """Befundfeld der EXE-Kette für einen Soll-Fall → {text, hinweise}. f = befund_kette.Fassung (source_code)."""
    if fall.get("art") == "senffenster":
        return senffenster_ist(f, fall)
    if fall.get("wortlaut_regeln"):                 # kaiscribe-wortlaut-antippen-n1: Fall bringt seine bestätigte Wahl selbst mit
        alt = os.environ.get("KAISCRIBE_GEORG_WORTLAUTE")
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "georg_wortlaute.json")
            with open(p, "w", encoding="utf-8") as g:
                json.dump({"eintraege": fall["wortlaut_regeln"]}, g, ensure_ascii=False)
            os.environ["KAISCRIBE_GEORG_WORTLAUTE"] = p
            try:
                return exe_ist(f, dict(fall, wortlaut_regeln=None))
            finally:
                os.environ.pop("KAISCRIBE_GEORG_WORTLAUTE")
                if alt is not None:
                    os.environ["KAISCRIBE_GEORG_WORTLAUTE"] = alt
    import paritaet as P  # noqa: PLC0415
    leist = [dict(x) for x in fall.get("leistungen") or []]
    ibl = [dict(x) for x in fall.get("ibl") or []] or None
    vb = fall.get("vorbefund")
    kz = fall.get("kuerzel") or "rg"
    if fall.get("art") == "nurbefund" and fall.get("uebung") and f.mammo_sicht(leist, fall["uebung"]):
        kz = fall["uebung"]                         # mamma-geruest-oeffnen-n1: Brustfall eines anderen Arztes, wie Dienst
    diktat = fall.get("diktat") or ""
    if fall.get("befundstand") is not None and fall.get("art") in ("nurbefund", "live"):
        leist = f.leistungen(leist, fall.get("befundstand"), kuerzel=kz)   # kaiscribe-nachbefund-n1: wie Dienst
    if fall.get("art") != "nurbefund" and "ganzes_diktat" in getattr(f, "namen", ()):
        with f._eingesetzt():                  # Öffnen/klassischer Weg = EXE: angemeldetes Kürzel eines vorherigen Übungs-Falls nicht mitnehmen
            import ganzes_diktat as gd  # noqa: PLC0415
            gd.UEBUNG.set(False)
    _seitenregel_modus(f, fall.get("seitenregel_modus"))   # kaiscribe-seitenregel-n1: Stufe je Fall (sonst Regeldatei)
    if fall.get("art") == "nurbefund":              # kaiscribe-grundgeruest-bau-a: Nur Befund (rg) = nur_befund.rendern
        # diagnose-beschreibung-n1: Beschreibungs-Schritt an wie in EXE und Übung (Antworten von der Attrappe, ≡ Browser)
        ant = {}
        kw = {"uebung": fall["uebung"]} if fall.get("uebung") else {}     # ganzes-diktat-n1: angemeldetes Kürzel der Übung
        if fall.get("texte"):                       # wortlaut-alle-befunde-n1: bestätigte Texte des angemeldeten Arztes
            kw["texte"] = fall["texte"]
        if fall.get("bestand"):                     # nachdiktat-vidierliste-n1: Fall kommt aus der Vidierliste (Feld der Brücke)
            kw["bestand"] = bestand_feld(fall)
        runden = 6 if kw else 3
        if fall.get("alter") is not None:           # klassifikation-erkennen-n1: Alter aus den Leistungsdaten (Meyerding aus mm)
            kw["alter"] = fall["alter"]
        if fall.get("geschlecht"):
            kw["geschlecht"] = fall["geschlecht"]
        for _r in range(runden):
            st = f.nur_befund([dict(e) for e in fall.get("ereignisse") or []], leist, ibl, vorbefund=vb, kuerzel=kz,
                              senf=fall.get("senf"), antworten=ant, basis=fall.get("basis") or "", **kw) or {}
            offen = [p for p in st.get("prompts") or [] if p["id"] not in ant]
            if not offen:
                break
            for p in offen:
                ant[p["id"]] = attrappe(p["prompt"])
        with f._eingesetzt():                       # Befundfeld nummeriert das Ergebnis ab 2 Punkten (wie EXE/Web, nummern-zeller)
            import befund_regeln as br  # noqa: PLC0415
            nd = st.get("nachdiktat") or {}
            text = st.get("text", "") if nd and not nd.get("neu") else br.ergebnis_nummerieren(st.get("text", ""))
        aus = {"text": text, "hinweise": list(st.get("hinweise") or []) + [f"Nicht im Befund: „{x['text']}“ ({x['grund']})" for x in st.get("nicht") or []], "notizen": list(st.get("notizen") or []),
               "ziel": st.get("ziel"), "fertig": bool(st.get("fertig")),
               "senf_falsch": [x.get("nr") for x in st.get("senf_falsch") or []],          # grundgeruest-bau-b §8
               "satz_falsch": [x.get("nr") for x in st.get("satz_falsch") or []],          # Satz-Bibliothek „Satz N falsch“
               "standardisiert": [list(x) for x in st.get("standardisiert") or []]}       # §9 Tagesliste
        if "soll_eol" in fall:                      # nachdiktat-vidierliste-n1: was EOL schickt (≡ RaKScribe._nd_eol)
            aus["eol"] = f.nachdiktat_eol(nd, text)["aktion"] if nd else "wie_bisher"
        if "soll_ganz" in fall:                     # Weg + Prüfpunkte des ganzen Diktats
            aus["ganz"] = dict(st.get("ganzes_diktat") or {}, fehler=None)
        if "soll_vorschlag" in fall:                # klassifikation-erkennen-n1: Vorschlagszeile („✓ “ = übernommen)
            aus["vorschlag"] = vorschlag_ist(st)
        if "soll_risiko" in fall:                   # kaiscribe-seitenregel-n1: Prüfzeilen im Schreibraum (Gründe)
            aus["risiko"] = risiko_ist(f, st, [dict(e) for e in fall.get("ereignisse") or []], leist, kz)
        if "soll_schreibplatz" in fall:             # grundgeruest-bau-c §12: Schreibarbeitsplatz aus demselben Stand
            aus["schreibplatz"] = schreibplatz_ist(f, st, [dict(e) for e in fall.get("ereignisse") or []])
        return aus
    if fall.get("art") == "kompakt":                # kaiscribe-kp-evolution-kompakt-n1: Kompakt (kp) = Vorschlag beim Öffnen
        return kompakt_ist(f, fall, leist, ibl, vb, kz)  # + gemeinsame Kette (≡ RaKScribe._kp_kette_start/_nb_schritt)
    if fall.get("art") == "live":                   # RaKScribe._live_rechts = normalgeruest.live_stand (ohne Modell)
        g = f.geruest_live(diktat, leist, ibl, vorbefund=vb, kuerzel=kz)
        return {"text": (g or {}).get("text", ""), "hinweise": list((g or {}).get("hinweise") or [])}
    if not diktat and kz == "kp" and "kompakt" in f.namen:
        # kaiscribe-uebung-geruest-fehlt-n3 (RH57 kp): Kompakt beim Öffnen = RaKScribe._kp_vorschlag_bauen
        # (kompakt.vorschlag mit Senf-Ablage, Kontext wie _pipeline_kontext, Bausteine bei IB Lab an)
        with f._eingesetzt(), tempfile.TemporaryDirectory() as td:
            import kompakt as kp  # noqa: PLC0415
            ctx, a = P.ordi_kontext(f, leist, ibl, vb, kz, lambda _p: "", td, befundstand=fall.get("befundstand"))
            bs = f.ibl.aus_liste([dict(x) for x in a.ibl]) if (a.ibl and f.ibl is not None) else []
            senf = fall.get("senf")
            kw = {"ibl_roh": [dict(x) for x in a.ibl or []]} if "ibl_roh" in kp.vorschlag.__code__.co_varnames else {}
            v = kp.vorschlag(a.leistungen if a.leistungen is not None else [], f.templates, senf=dict(senf) if isinstance(senf, dict) else None,
                             ctx=ctx, ibl_bausteine=bs, **kw)
        return {"text": v.text, "hinweise": list(v.hinweise) + list(getattr(v, "senf_hinweise", []) or [])}
    if not diktat:                                  # beim Öffnen: RaKScribe._normalgeruest_pruefen (sonst IB-Lab-Gerüst)
        with f._eingesetzt(), tempfile.TemporaryDirectory() as td:
            ctx, a = P.ordi_kontext(f, leist, ibl, vb, kz, lambda _p: "", td, befundstand=fall.get("befundstand"))
            text, hinweise = "", []
            g = None
            if "normalgeruest" in f.namen and ctx.cas is not None:
                import normalgeruest as ng  # noqa: PLC0415
                kw = {}
                if hasattr(ng, "mammo_an") and ng.mammo_an(kz):   # §14 = RaKScribe._normalgeruest_pruefen (_nb_fall_an)
                    import nur_befund as nbm  # noqa: PLC0415
                    if nbm.aktiv(kz, fall.get("nur_befund_schalter")):
                        kw = {"mammo": True}
                if ng.aktiv(ctx.cas, f.templates, **kw):
                    bs = f.ibl.aus_liste([dict(x) for x in a.ibl]) if (a.ibl and f.ibl is not None) else []
                    g = ng.geruest(list(a.leistungen or []), f.templates, ctx, bs if ctx.ibl is not None else None, **kw)
            if g is not None:
                text, hinweise = g.text, list(g.hinweise)
                senf = fall.get("senf")
                if kw.get("mammo") and isinstance(senf, dict):   # §14: EXE-Sitzung beim Öffnen (nur_befund._rendern mit
                    import nur_befund as nbm  # noqa: PLC0415   # Senf) – Vorschlag auffällig → kein Vorbefund
                    if hasattr(nbm, "mammo_sperre_anwenden"):
                        text = nbm.mammo_sperre_anwenden(text, senf)
            elif a.ibl and f.ibl is not None:
                bs = f.ibl.aus_liste([dict(x) for x in a.ibl])
                e = f.ibl.geruest(bs, list(a.leistungen or []), f.templates) if any(f.ibl.hat_inhalt(b) for b in bs) else None
                if e is not None:
                    text = f.ibl.anmerkung_absetzen(e.report)
            st = getattr(a, "nachbefund", None)     # kaiscribe-nachbefund-n1: = RaKScribe._cas_leistungen_holen
            nh = list(st.hinweise()) if st is not None else []
            hinweise = nh + [h for h in hinweise if h not in nh]
        return {"text": text, "hinweise": hinweise}
    r = P.ordi_befund(f, diktat, leist, ibl, vb, kz, geruest=bool(fall.get("geruest_im_feld", True)),
                      modell=attrappe, befundstand=fall.get("befundstand"))
    return {"text": r["report"], "hinweise": list(r["hinweise"])}


def senffenster_ist(f, fall):
    teile = {m: (list(b), list(e)) for m, (b, e) in (fall.get("ibl_teile") or {}).items()}
    with f._eingesetzt():
        import sm_einfuegen as sm  # noqa: PLC0415
        zustand, zeilen = sm.senf_zeilen(dict(fall["senf"]), bool(teile), ibl_module=set(teile), ibl_teile=teile, drin=set())
        if fall.get("ibl_bausteine"):       # senf-frog-diagnose-winkel-ein-satz-n1: eigener Block „IB Lab (FROG):“
            block = [z for _k, zs in sm.ibl_zeilen(fall["ibl_bausteine"]) for z in zs]
            zeilen = sm.ibl_einordnen(zeilen[:-1], block, sm._senf.ibl_orte(fall["senf"])) + zeilen[-1:]
    return {"text": "\n".join(zeilen) if zustand == "fertig" else "", "hinweise": []}


def kompakt_ist(f, fall, leist, ibl, vb, kz):
    """kaiscribe-kp-evolution-kompakt-n1 (Peter 18.12.2026): Kompakt-Fall wie die EXE – kompakt.vorschlag beim Öffnen
    (RaKScribe._kp_vorschlag_bauen), danach jedes Ereignis über die gemeinsame Kette (kompakt.kette_rechnen ≡
    kette_sitzung + Sitzung.ereignis), Feld = kompakt.kette_anzeige. Beschreibungs-Schritt mit der Attrappe wie „nurbefund“.
    Ohne Ereignisse: genau der Vorschlag. Hinweise = Fußleiste (Vorschlag/IB Lab + Kette)."""
    import paritaet as P  # noqa: PLC0415
    with f._eingesetzt(), tempfile.TemporaryDirectory() as td:
        import kompakt as kp  # noqa: PLC0415
        try:   # Kompakt = nur Ordi: Übungs-Merker eines vorherigen Falls im selben Lauf nicht mitnehmen
            import ganzes_diktat as gd  # noqa: PLC0415
            gd.UEBUNG.set(False)
        except (ImportError, AttributeError):
            pass
        ctx, a = P.ordi_kontext(f, leist, ibl, vb, kz, lambda _p: "", td, befundstand=fall.get("befundstand"))
        bs = f.ibl.aus_liste([dict(x) for x in a.ibl]) if (a.ibl and f.ibl is not None) else []
        senf = fall.get("senf")
        senf = dict(senf) if isinstance(senf, dict) else None
        v = kp.vorschlag(a.leistungen if a.leistungen is not None else [], f.templates, senf=senf, ctx=ctx,
                         ibl_bausteine=bs, ibl_roh=[dict(x) for x in a.ibl or []])
        hinweise = list(v.hinweise) + list(getattr(v, "senf_hinweise", []) or [])
        evs = [dict(e) for e in fall.get("ereignisse") or []]
        if not evs or not v.text.strip() or not kp.kette_an(kz) or not kp.kette_fall(ctx.cas, f.templates):
            return {"text": v.text, "hinweise": hinweise, "notizen": [], "ziel": None, "fertig": False}
        ant = {}
        st = None
        for _r in range(3):
            st = kp.kette_rechnen(v.text, evs, f.templates, cas=ctx.cas, senf=senf, vorbefund=a.vorbefund(),
                                  leistungen=list(a.leistungen or []), kuerzel=kz, antworten=ant)
            offen = [p for p in st.prompts or [] if p["id"] not in ant]
            if not offen:
                break
            for p in offen:
                ant[p["id"]] = attrappe(p["prompt"])
        text = kp.kette_anzeige(st.text)
    risiko = {"risiko": risiko_ist(f, st.als_dict(), evs, leist, kz)} if "soll_risiko" in fall else {}
    return {**risiko, "text": text, "hinweise": hinweise + [h for h in st.hinweise or [] if h not in hinweise],
            "notizen": list(st.notizen or []), "ziel": st.ziel, "fertig": bool(st.fertig),
            "senf_falsch": [x.get("nr") for x in st.senf_falsch or []],
            "satz_falsch": [x.get("nr") for x in st.satz_falsch or []],
            "standardisiert": [list(x) for x in st.standardisiert or []]}


def _seitenregel_modus(f, m):
    """Stufe der Seiten-Regel für diesen Fall (seitenregel.TEST_MODUS der Fassung; None = Regeldatei). Ältere Fassung: nichts."""
    if "seitenregel" not in getattr(f, "namen", ()):
        return
    with f._eingesetzt():
        import seitenregel as sr  # noqa: PLC0415
        sr.TEST_MODUS = m


def vorschlag_ist(st):
    """Vorschlagszeile als Texte: „Garden III (Varuskippung)“, übernommen mit „✓ “ davor."""
    return [("✓ " if v.get("aktiv") else "") + f"{v['text']} ({v['grund']})" for v in st.get("klass_vorschlag") or []]


def risiko_ist(f, st, ereignisse, leistungen, kuerzel):
    """Gründe der Schreibraum-Prüfzeilen (schreibplatz.risiko der Fassung) für den Endstand."""
    sp = f.schreibplatz()
    with f._eingesetzt():
        d = sp.abgabe(sp.neu(), st.get("text", ""), ereignisse, st, jetzt=0, leistungen=leistungen)
        f1 = d["fassungen"][-1]
        # seite-aus-plaza-bild-n1: „Leistung ≠ Bild/Diktat“ steht im Schreibraum bei den Prüfzeilen
        return [x["grund"] for x in sp.risiko(f1, kuerzel)] + [z for z in sp.pruefzeilen(f1) if z.endswith("– Leistung prüfen")]


def schreibplatz_ist(f, st, ereignisse):
    """grundgeruest-bau-c §12: was die Schreibkraft sieht (schreibplatz.py der Fassung) → vergleichbare Zusammenfassung."""
    sp = f.schreibplatz()
    z = sp.zeilen(st.get("text", ""), st, ereignisse)
    if hasattr(sp, "mit_klaeren"):
        z = sp.mit_klaeren(z, st)
    t = lambda x: x["text"].strip()  # noqa: E731
    d = sp.abgabe(sp.neu(), st.get("text", ""), ereignisse, st, jetzt=0)
    d = sp.nachdiktat(sp.oeffnen(d, "sk", jetzt=1)[0], jetzt=2)
    gesperrt = not sp.oeffnen(d, "sk")[1]
    d2 = sp.abgabe(d, st.get("text", "") + "\n", ereignisse, st, jetzt=3)
    return {"diktiert": [t(x) for x in z if x["herkunft"] == sp.DIKTIERT],
            "ton": {t(x): x["ton"] for x in z if x["ton"]},
            "ersetzt": [t(x) for x in z if x["ersetzt"]], "umformuliert": [t(x) for x in z if x["umformuliert"]],
            "gelb": [t(x) for x in z if x["gelb"]], "befehle": sp.ton_plan(ereignisse)["befehle"],
            "cas_gleich": sp.cas_text(st.get("text", ""))[0] == "\n".join(
                y for y in st.get("text", "").split("\n") if not y.strip().startswith("⚠")).strip("\n").replace("\n\n\n", "\n\n"),
            "sperre_version": gesperrt and d2["version"] == 2 and "neue Fassung v2" in d2["hinweis"],
            "schalter_aus": not sp.aktiv("CASWS04", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gibt-es-nicht.json"))}


def soll_uebung(fall):
    """Soll-Befundfeld in der Übung: mit den bestätigten Texten der Wortlautliste (nur rg) – „soll_texte“, wenn sie den Fall ändern."""
    return fall.get("soll_texte") or fall.get("soll")


def bestand_feld(fall):
    """„bestand“ eines Soll-Falls → Feld, wie es die Brücke mitgibt (bruecke/bestand.py)."""
    b = fall["bestand"]
    return {"text": b["text"], "pruefsumme": hashlib.sha256(b["text"].strip().encode("utf-8")).hexdigest()[:16],
            "stand": dict(b.get("stand") or {"geschrieben": True}), "datum": b.get("datum") or "", "quelle": "cas",
            **{k: b[k] for k in ("birads_cas", "mamma_dexa") if b.get(k)}}


def vergleichen(fall, ist):
    """→ (grün?, Grund)."""
    if "soll_eol" in fall and ist.get("eol", fall["soll_eol"]) != fall["soll_eol"]:
        return False, f"EOL: {ist.get('eol')} statt {fall['soll_eol']}"
    if norm(ist.get("text")) != norm(fall.get("soll")):
        return False, "Befundfeld ≠ Soll"
    hin = " | ".join(ist.get("hinweise") or [])
    for h in fall.get("soll_hinweise") or []:
        if h not in hin:
            return False, f"Hinweis fehlt: {h}"
    for h in fall.get("nicht_hinweise") or []:
        if h in hin:
            return False, f"Hinweis darf nicht: {h}"
    if "soll_notizen" in fall and list(ist.get("notizen") or []) != list(fall["soll_notizen"]):
        return False, f"Notizen ≠ Soll: {ist.get('notizen')}"
    if fall.get("art") in ("nurbefund", "kompakt") and (ist.get("ziel") or None) != (fall.get("soll_ziel") or None):
        return False, f"Ziel ≠ Soll: {ist.get('ziel')}"
    if fall.get("art") in ("nurbefund", "kompakt") and bool(ist.get("fertig")) != bool(fall.get("soll_fertig")):
        return False, "EOL-Wunsch („Fertig“) ≠ Soll"
    if "soll_senf_falsch" in fall and list(ist.get("senf_falsch") or []) != list(fall["soll_senf_falsch"]):
        return False, f"Senf falsch ≠ Soll: {ist.get('senf_falsch')}"
    if "soll_satz_falsch" in fall and list(ist.get("satz_falsch") or []) != list(fall["soll_satz_falsch"]):
        return False, f"Satz falsch ≠ Soll: {ist.get('satz_falsch')}"
    if "soll_standardisiert" in fall and [list(x) for x in ist.get("standardisiert") or []] != \
            [list(x) for x in fall["soll_standardisiert"]]:
        return False, f"Tagesliste (alt → Standard) ≠ Soll: {ist.get('standardisiert')}"
    if "soll_vorschlag" in fall and list(ist.get("vorschlag") or []) != list(fall["soll_vorschlag"]):
        return False, f"Vorschlagszeile ≠ Soll: {ist.get('vorschlag')}"
    if "soll_risiko" in fall and list(ist.get("risiko") or []) != list(fall["soll_risiko"]):
        return False, f"Schreibraum-Prüfzeilen ≠ Soll: {ist.get('risiko')}"
    if "soll_ganz" in fall:                             # kaiscribe-ganzes-diktat-n1: {weg, pruefen}
        g = ist.get("ganz") or {}
        if any(g.get(k) != v for k, v in fall["soll_ganz"].items()):
            return False, f"Ganzes Diktat ≠ Soll: {g}"
    for k, v in (fall.get("soll_schreibplatz") or {}).items():          # grundgeruest-bau-c §12
        if (ist.get("schreibplatz") or {}).get(k) != v:
            return False, f"Schreibplatz {k} ≠ Soll: {(ist.get('schreibplatz') or {}).get(k)}"
    return True, ""


def abdeckung(faelle, register=REGISTER, alt=ALT):
    """→ (ohne_fall: Regeln ohne Soll-Fall außerhalb des Altbestands, unbekannt: Fall-Regeln, die es nicht gibt,
    altbestand: Zahl der Altbestand-Regeln weiterhin ohne Fall)."""
    ids = [r["id"] for r in _lies(register)["regeln"]]
    alt_ids = set(_lies(alt)["regeln"]) if os.path.isfile(alt) else set()
    gedeckt = {r for fa in faelle for r in fa.get("regeln") or []}
    ohne = [i for i in ids if i not in gedeckt and i not in alt_ids]
    unbekannt = sorted(gedeckt - set(ids))
    return ohne, unbekannt, sorted(i for i in alt_ids if i not in gedeckt and i in ids)


def aufnahmen_gleich(f, fall):
    """Regel notiz-an-hermes: aufnahmen (gesprochen) müssen nach dem Abtrennen genau die ereignisse des Falls ergeben, die Notizen
    soll_hermes; gerechnet wie Übung und Ordi vor dem Einarbeiten. → (grün?, Grund)"""
    rest, notizen, hinweise = [], [], []
    for a in fall["aufnahmen"]:
        e = f.hermes(lambda nh, t=a: nh.trennen(t), fall["kuerzel"])
        if not e:
            return False, "„Notiz an Hermes“ ist aus"
        rest += [e["rest"]] if e["rest"].strip() else []
        notizen += e["notizen"]
        hinweise += e["hinweise"]
    for was, ist, soll in (("Befundteil", rest, [x["text"] for x in fall.get("ereignisse") or []]),
                           ("Notiz an Hermes", notizen, fall["soll_hermes"]), ("Hinweis", hinweise, fall.get("soll_hermes_hinweise") or [])):
        if ist != soll:
            return False, f"{was} ≠ Soll: {ist}"
    return True, ""


def alle(quelle=None, pfad=SOLL):
    import befund_kette as BK  # noqa: PLC0415
    f = BK.fassung(quelle or os.path.join(REPO, "source_code"))
    aus = []
    for fall in faelle_lesen(pfad):
        try:
            ist = exe_ist(f, fall)
            ok, grund = vergleichen(fall, ist)
            if ok and "aufnahmen" in fall:
                ok, grund = aufnahmen_gleich(f, fall)
        except Exception as ex:   # noqa: BLE001
            ist, ok, grund = {"text": "", "hinweise": []}, False, f"{type(ex).__name__}: {ex}"[:200]
        aus.append({"id": fall["id"], "regeln": fall.get("regeln") or [], "ok": ok, "grund": grund, "ist": ist, "ereignisse": fall.get("ereignisse")})
    return aus


def normalsatz_gate(erg, quelle=None):
    """Regel normalsatz-endgueltig: [(id, normalsatz, diagnose)] über alle Ist-Texte (normalgeruest.normalsatz_widersprueche
    der geprüften Fassung); None = Fassung kennt die Prüfung noch nicht."""
    import befund_kette as BK  # noqa: PLC0415
    f = BK.fassung(quelle or os.path.join(REPO, "source_code"))
    with f._eingesetzt():
        import normalgeruest as ng  # noqa: PLC0415
        if not hasattr(ng, "normalsatz_widersprueche"):
            return None
        try:
            import wortlaut_regeln as wr  # noqa: PLC0415
        except ImportError:                       # ältere Fassung
            wr = None
        out = []
        for e in erg:
            hw = " ".join(str(h) for h in ((e.get("ist") or {}).get("hinweise") or []))
            for x, d in ng.normalsatz_widersprueche((e.get("ist") or {}).get("text") or ""):
                # Rest-Widerspruch, den der Abgleich als Prüfzeile meldet (a27f84b, Georg entscheidet das Paar), zählt nicht
                if wr is not None and wr.vom_arzt_behalten(x, d):    # bestätigte Wahl „bleibt“ (kaiscribe-wortlaut-antippen-n1)
                    continue
                if "Normalsatz „" in hw and d.strip()[:40] in hw and x.strip()[:30] in hw:
                    continue
                if "Normalsatz „" + x.strip()[:30] in hw and any(x.strip() in (y.get("saetze") or ()) for y in e.get("ereignisse") or []):
                    continue                          # #969: von Hand eingefügter Satz bleibt, die Prüfzeile nennt ihn
                out.append((e["id"], x, d))
        return out


def einheit_gate(erg, quelle=None):
    """Regel rh9-einheit-mm (Georg 20.12.2026 17:57 „immer entweder mm oder cm“): [id] aller Ist-Texte mit Längenmaßen in
    mm UND cm (befund_regeln.einheiten_gemischt der geprüften Fassung); None = Fassung kennt die Prüfung noch nicht."""
    import befund_kette as BK  # noqa: PLC0415
    f = BK.fassung(quelle or os.path.join(REPO, "source_code"))
    with f._eingesetzt():
        import befund_regeln as br  # noqa: PLC0415
        if not hasattr(br, "einheiten_gemischt"):
            return None
        return [e["id"] for e in erg if br.einheiten_gemischt((e.get("ist") or {}).get("text") or "")]


def ergebnis_gate(erg, quelle=None):
    """kaiscribe-nerven-regeln-0101-n1 (Georg Riegler 01.01.2027 zu RH63): [(id, Satz)] aller Nervenabschnitte mit auffälliger Beschreibung,
    aber ohne Ergebnis – außer der Hinweis „Nerv nicht erkannt, bitte wählen“ steht daneben. None = Fassung kennt die Regel nicht."""
    import befund_kette as BK  # noqa: PLC0415
    f = BK.fassung(quelle or os.path.join(REPO, "source_code"))
    with f._eingesetzt():
        import nervensono as ns  # noqa: PLC0415
        if not hasattr(ns, "regeln_0101"):
            return None
        out = []
        texte = {x["id"]: x.get("texte") for x in faelle_lesen()}
        for e in erg:
            if not texte.get(e["id"]) or not e["id"].startswith(("ND-", "NA-", "NA2-", "NC-", "NR-", "LB2-", "LB3-", "UD-")):
                continue                           # nur Fälle mit Georgs Textquelle (dort gelten die Regeln)
            if any(str(h).startswith("Nerv nicht erkannt, bitte wählen") for h in e["ist"].get("hinweise") or []):
                continue
            for ab in re.split(r"(?m)^## (?!Befund|Ergebnis)", e["ist"].get("text") or "")[1:]:
                titel, _x, rest = ab.partition("\n")
                bef, _x, er = rest.partition("## Ergebnis")
                if not re.search(r"nerv|\bN\. |plexus", titel, re.I) or er.strip():
                    continue
                s = next((s for s in re.split(r"(?<=\.)\s+(?=[A-ZÄÖÜ])", bef) if ns.krank(re.sub(r"(?i)\bohne (?:Nachweis|Hinweis)\b[^.;,]*", "", s)) and not re.match(r"\s*(?:kein|ansonsten|der m|die )", s, re.I)), "")
                if s:
                    out.append((e["id"], s[:120]))
        return out


def nummern_gate(erg, quelle=None):
    """rh9-n2 (Georg 20.12.2026 „Es muss immer klappen“): [(id, fehler)] aller Ist-Texte mit unnummeriertem Ergebnis-Punkt
    (≥ 2 Punkte) bzw. Laufsatz; None = Fassung kennt die Prüfung noch nicht."""
    import befund_kette as BK  # noqa: PLC0415
    f = BK.fassung(quelle or os.path.join(REPO, "source_code"))
    with f._eingesetzt():
        import befund_regeln as br  # noqa: PLC0415
        if not hasattr(br, "ergebnis_nummern_fehler"):
            return None
        return [(e["id"], x) for e in erg for x in br.ergebnis_nummern_fehler((e.get("ist") or {}).get("text") or "")]


def ansage_gate(erg, quelle=None):
    """kaiscribe-ws-regionswort-ergebnis-n1 (Georg 25.12.2026): [(id, fehler)] – Ansagewort/Rest einer Ansage als Text, doppelter
    Ergebnispunkt/Befundsatz; None = Fassung kennt die Prüfung noch nicht."""
    import befund_kette as BK  # noqa: PLC0415
    f = BK.fassung(quelle or os.path.join(REPO, "source_code"))
    with f._eingesetzt():
        import befund_regeln as br  # noqa: PLC0415
        if not hasattr(br, "ergebnis_ansage_fehler"):
            return None
        return [(e["id"], x) for e in erg for x in br.ergebnis_ansage_fehler((e.get("ist") or {}).get("text") or "")]


SOLL_TAG = "20991212"


def basis_bauen(ziel, quelle=None, faelle=None, tag=SOLL_TAG):
    """Übungs-Basis aus den Soll-Fällen (Browser-Probe): daten/<tag>/roh.json, anonym.json, haus.json + geruest/prog.json
    und kette.json über geruest.tag_rechnen (derselbe Weg wie auf der VM). → {Soll-id: RH-Kennung}."""
    import geruest as G  # noqa: PLC0415
    faelle = faelle if faelle is not None else faelle_lesen()
    faelle = [fa for fa in faelle if fa.get("art") != "senffenster"]
    d = os.path.join(ziel, "daten", tag)
    os.makedirs(d, exist_ok=True)
    roh, anon, haus, ids = [], [], [], {}
    for i, fa in enumerate(faelle, 1):
        fid = f"RH{i}"
        ids[fa["id"]] = fid
        leist = [dict(x) for x in fa.get("leistungen") or []]
        nr = f"{tag}{i:03d}"
        roh.append({"id": fid, "nr": nr, "kuerzel": fa.get("kuerzel") or "rg", "alter": 60, "namen": [], "geb": None,
                    "leistungen": leist, "ibl_liste": [dict(x) for x in fa.get("ibl") or []],
                    "senf": fa.get("senf") if isinstance(fa.get("senf"), dict) else None,
                    **({"befundstand": fa["befundstand"]} if fa.get("befundstand") is not None else {}),
                    **({"bestand": fa["bestand"]} if fa.get("bestand") else {})})
        karte = {"id": fid, "kuerzel": fa.get("kuerzel") or "rg", "zeit": f"08:{i:02d}",
                 "untersuchungen": [str(x.get("text") or "") for x in leist], "leistungen":
                 [{k: x.get(k) for k in ("kurz", "text", "modalitaet", "seite", "vorlage")} for x in leist],
                 "alter": 60, "geschlecht": "w", "ibl": [], "senf": None, "loesung": "Soll-Fall " + fa["id"],
                 "vorbefund": fa.get("vorbefund"), "hinweise": [],
                 **({"vidierliste": fa.get("vidierliste") or fa["id"]} if fa.get("bestand") else {})}
        anon.append(karte)
        haus.append(dict(karte, nr=nr, vorbefund=fa.get("vorbefund")))
    for name, liste in (("roh", roh), ("anonym", anon), ("haus", haus)):
        with open(os.path.join(d, name + ".json"), "w", encoding="utf-8") as fh:
            json.dump({"tag": tag, "variante": name, "faelle": liste}, fh, ensure_ascii=False)
    G.tag_rechnen(tag, ziel, quelle or os.path.join(REPO, "source_code"))
    return ids


def bericht_md(faelle, erg_exe, erg_browser=None):
    """Markdown je Regel: Fall, Soll, Ist EXE, Ist Übung (Browser) wörtlich, grün/rot."""
    br = {e["id"]: e for e in (erg_browser or [])}
    ex = {e["id"]: e for e in erg_exe}
    z = []
    for fa in faelle:
        e, b = ex.get(fa["id"]) or {}, br.get(fa["id"])
        gruen = e.get("ok") and (b is None or b.get("ok"))
        z.append(f"### {fa['id']} – {'🟢 grün' if gruen else '🔴 rot'}")
        ev = " → ".join((f"„{e.get('text')}“" if e.get("art", "diktat") == "diktat"
                         else f"markiert „{e.get('alt')}“ + diktiert „{e.get('text')}“") for e in fa.get("ereignisse") or [])
        z.append(f"Regeln: {', '.join(fa.get('regeln') or [])} · Herkunft: {fa.get('herkunft', '-')}"
                 + (f" · Nur Befund: {ev}" if ev else f" · Diktat: „{fa['diktat']}“" if fa.get("diktat") else " · beim Öffnen")
                 + (f" · Notiz: {fa['soll_notizen']}" if fa.get("soll_notizen") else "")
                 + (f" · Ziel: {fa['soll_ziel']}" if fa.get("soll_ziel") else "")
                 + (" · EOL vorgemerkt" if fa.get("soll_fertig") else ""))
        z.append("\nSoll:\n```\n" + norm(fa.get("soll")) + "\n```")
        if not e.get("ok"):
            z.append(f"Ist EXE-Kette ({e.get('grund')}):\n```\n" + norm((e.get("ist") or {}).get("text")) + "\n```")
        else:
            z.append("Ist EXE-Kette: = Soll")
        if b is not None:
            if b.get("ok"):
                z.append("Ist Übung (Browser, gerendert): = Soll")
            else:
                z.append(f"Ist Übung (Browser, {b.get('grund')}):\n```\n" + norm(b.get("text")) + "\n```")
        z.append("")
    return "\n".join(z)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quelle", default=None)
    ap.add_argument("--bericht", default=None)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    faelle = faelle_lesen()
    erg = alle(a.quelle)
    rot = False
    for e in erg:
        print(("✅ " if e["ok"] else "❌ ") + f"SOLL {e['id']} [{', '.join(e['regeln'])}]" + ("" if e["ok"] else f"  {e['grund']}"))
        if not e["ok"]:
            rot = True
            print("   IST>>>\n" + norm(e["ist"]["text"]) + "\n   <<<IST")
    ohne, unbekannt, alt = abdeckung(faelle)
    print(f"{'✅' if not ohne else '❌'} SOLL Abdeckung: Regeln ohne Soll-Fall (außer Altbestand) = {len(ohne)} {ohne[:20]}")
    print(f"{'✅' if not unbekannt else '❌'} SOLL Fälle nennen nur bekannte Regeln {unbekannt}")
    print(f"ℹ️  SOLL Altbestand ohne Soll-Fall (Nachrüsten = Folgejob): {len(alt)}")
    rot = rot or bool(ohne) or bool(unbekannt)
    nsw = normalsatz_gate(erg, a.quelle)
    if nsw is not None:
        # kaiscribe-normalsatz-endgueltig-n1 (Georg 20.12.2026, Regel normalsatz-endgueltig): HARTES GATE – kein Ist eines
        # Soll-Falls darf einen Normalsatz neben einer Diagnose derselben Struktur/Seite stehen haben
        print(f"{'✅' if not nsw else '❌'} SOLL Normalsatz widerspricht Diagnose = {len(nsw)}"
              + "".join(f"\n   {i}: „{x[:70]}“ ↔ „{d[:50]}“" for i, x, d in nsw[:20]))
        rot = rot or bool(nsw)
    eg = einheit_gate(erg, a.quelle)
    if eg is not None:
        # kaiscribe-regeln-festschreiben-2012-n1 (Regel rh9-einheit-mm): HARTES GATE – kein Ist eines Soll-Falls mit mm UND cm
        print(f"{'✅' if not eg else '❌'} SOLL Längenmaße mm und cm gemischt = {len(eg)} {eg[:20]}")
        rot = rot or bool(eg)
    ng_ = nummern_gate(erg, a.quelle)
    if ng_ is not None:
        # rh9-n2 (Regel rh9-nummer-wurzel): HARTES GATE – kein Ergebnis mit unnummeriertem Punkt / Laufsatz
        print(f"{'✅' if not ng_ else '❌'} SOLL Ergebnis-Punkt ohne Nummer/Laufsatz = {len(ng_)}"
              + "".join(f"\n   {i}: {x}" for i, x in ng_[:20]))
        rot = rot or bool(ng_)
    oe = ergebnis_gate(erg, a.quelle)
    if oe is not None:
        # kaiscribe-nerven-regeln-0101-n1 (Georg 01.01.2027, 11d): HARTES GATE – diktierte Auffälligkeit am Nerv ohne Ergebnis und ohne Auswahl
        print(f"{'✅' if not oe else '❌'} SOLL Nerv: Auffälligkeit diktiert, kein Ergebnis = {len(oe)}" + "".join(f"\n   {i}: {x}" for i, x in oe[:20]))
        rot = rot or bool(oe)
    ag = ansage_gate(erg, a.quelle)
    if ag is not None:
        # Regel rh23-ansage-ueberall: HARTES GATE – kein Ansagewort als Text, nichts doppelt
        print(f"{'✅' if not ag else '❌'} SOLL Ansage im Text/doppelt = {len(ag)}" + "".join(f"\n   {i}: {x}" for i, x in ag[:20]))
        rot = rot or bool(ag)
    if a.bericht:
        with open(a.bericht, "w", encoding="utf-8") as fh:
            fh.write(bericht_md(faelle, erg))
    if a.json:
        print(json.dumps({"faelle": len(erg), "gruen": sum(e["ok"] for e in erg), "ohne_fall": ohne}, ensure_ascii=False))
    print(f"SOLL GESAMT faelle={len(erg)} gruen={sum(e['ok'] for e in erg)} " + ("ROT" if rot else "GRUEN"))
    sys.exit(1 if rot else 0)


if __name__ == "__main__":
    main()
