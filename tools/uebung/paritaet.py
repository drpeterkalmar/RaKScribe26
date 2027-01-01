r"""KaiScribe-Übung: Paritäts-Gate Ordi-Kette ↔ Übungs-Kette (kaiscribe-knie-ganzbein-n1, Georg 11.12.2026).

Georg (Übung 09.12., RH57, Knie + Ganzbein): „Keine Überschrift … dann ist das üben sinnlos. ES MUSS SO EINE UMGEBUNG
WIE IN DER ORDINATION SEIN!! … Wir diktieren einzelne Sätze Ergebnisse und Kaiscribe baut alles drum herum auf.“

Pflicht vor jedem Einspielen (vm_uebung.py einspielen / auffrischen / paritaet): für ALLE Fälle aller Übungstage
dieselben Eingaben durch zwei Wege, Ergebnis muss gleich sein:

  Ordi   = wie die EXE am Diktier-PC mit der Brücke HEUTE: Leistungen frisch aus den CAS-Rohdaten (roh.json
           „db_leistungen“) mit dem Brücken-Code (leistungen.aus_datenbank + Katalog + Zuordnung), als
           cas_leistungen_/cas_kontext_-Datei geschrieben und mit cas_auftrag.Kanal der Fassung gelesen; IB Lab frisch aus
           der Ablage (wie geruest.py); Kontext wie RaKScribe._pipeline_kontext/_cas_hinweis_fuer_lauf/_ibl_fuer_lauf.
  Übung  = genau das, was der Übungsdienst für POST /api/befund nimmt (uebung_dienst.Dienst.befund: roh.json,
           kette.json, haus.json → befund_kette).

Diktat je Fall = Text-Diktat aus dem damals vidierten Befund (Befundsätze + Ergebnis, Titel als „Region: …“), Modell =
deterministische Attrappe (Titel + Normal-Ergebnis aus dem Prompt) – beide Wege bekommen dieselbe Antwort je Prompt.
Zusätzlich: jede CAS-Leistung (ohne Abrechnungsposten/DEXA) hat im Ordi-Befund ihren Abschnitt oder steht in einer
Prüfzeile („… bestellt, aber nicht diktiert – bitte prüfen“ u. a.). Abweichung oder Lücke = ROT (rc 1).

Ausgabe nur Zähler, Fall-Kennungen (RH…), Kürzel und Vorlagen-Namen – keine Patientendaten, keine Befundtexte.
Tests: tests/offline/test_uebung_paritaet.py
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import types
import tempfile
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
for _p in (r"C:\RaK\kaiscribe_lernen\prog\bruecke", r"C:\RaK\kaiscribe_lernen\prog", r"C:\RaKScribe-Py\ris-mods\bruecke"):
    if os.path.isdir(_p):
        sys.path.insert(0, _p)

# Zeilen des vidierten Befunds, die kein Diktat sind (Gruß, Unterschrift, Kopf)
_KEIN_DIKTAT = re.compile(r"^(?:mit\s+(?:freundlichen|kollegialen)|mfg|befund(?:er|et)?\s*:?$|ergebnis\s*:?$|dr\.|prim\.|"
                          r"univ\.|elektronisch|vidiert|diktiert|geschrieben|\(?befund\s+von|seite\s+\d)", re.I)
_UEBERSCHRIFT = re.compile(r"^#{1,6}\s*")


def diktat_aus_loesung(text):
    """Vidierter Befund → Text-Diktat, wie ein Arzt es spricht: „Kniegelenk: Satz. Satz. Ergebnis: …“ (ohne Gruß)."""
    teile, titel, ergebnis = [], None, False
    for roh in str(text or "").splitlines():
        z = _UEBERSCHRIFT.sub("", roh).strip().strip("*_").strip()
        if not z or _KEIN_DIKTAT.match(z):
            if re.match(r"^ergebnis\s*:?$", z, re.I):
                ergebnis = True
            continue
        if re.match(r"^befund\s*:", z, re.I):
            z = z.split(":", 1)[1].strip()
            if not z:
                continue
        if re.match(r"^ergebnis\s*:", z, re.I):
            ergebnis, z = True, z.split(":", 1)[1].strip()
            if not z:
                continue
        satz = z.endswith((".", "!", "?", ":"))
        kurz = len(z.split()) <= 9 and not satz and not re.match(r"^\d+[.)]", z)
        if kurz and not ergebnis:
            titel = z
            continue
        z = re.sub(r"^\d+[.)]\s*", "", z)
        if ergebnis:
            teile.append(("Ergebnis: " if not any(t.startswith("Ergebnis: ") for t in teile) else "") + z)
        elif titel:
            teile.append(f"{titel}: {z}")
            titel = None
        else:
            teile.append(z)
    return " ".join(t if t.endswith((".", "!", "?")) else t + "." for t in teile).strip()


def attrappe(prompt):
    """Modell-Attrappe (deterministisch): Titel aus <untersuchung>, Ergebnis = <normal_ergebnis> des Prompts."""
    titel = prompt.rsplit("<untersuchung>", 1)[1].split("</untersuchung>")[0] if "<untersuchung>" in prompt else "Befund"
    erg = prompt.rsplit("<normal_ergebnis>", 1)[1].split("</normal_ergebnis>")[0] if "<normal_ergebnis>" in prompt \
        else "Unauffälliger Befund."
    return f"## {titel}\n\n## Befund\nBefund laut Diktat zur Untersuchung {titel}.\n\n## Ergebnis\n{erg}"


def runden(rechne, max_runden=8, modell=None):
    """rechne(antworten) → Ergebnis wie befund_kette.Fassung.befund; Modell-Runden mit der Attrappe bis fertig
    (modell = eigene Attrappe, z. B. soll_faelle.attrappe)."""
    import befund_kette as BK  # noqa: PLC0415
    antworten = {}
    for _ in range(max_runden):
        r = rechne(antworten)
        if r is None or r.get("fertig"):
            return r
        for p in r["prompts"]:
            antworten[p["id"]] = (modell or attrappe)(p["prompt"])
            if BK.schluessel(p["prompt"]) != p["id"]:
                raise RuntimeError("Schlüssel")
    raise RuntimeError("zu viele Runden")


# ───────────────────────────── Ordi-Weg (wie EXE + Brücke) ─────────────────────────────
_SPIEGEL_ORDNER = [HIER]
_SPIEGEL_MOD = {}


def _spiegel_modul():
    """Übungs-spiegel.py per Dateipfad laden: auf der VM gibt es ein zweites `spiegel` (IB Lab, C:\\RaK\\ibl\\prog\\ibl), das
    nach geruest/sm_einfuegen schon unter dem Namen `spiegel` in sys.modules steht (→ AttributeError leistungen_bruecke)."""
    pfad = os.path.join(_SPIEGEL_ORDNER[0], "spiegel.py")
    if pfad not in _SPIEGEL_MOD:
        import importlib.util  # noqa: PLC0415
        sp = importlib.util.spec_from_file_location("uebung_spiegel_" + str(len(_SPIEGEL_MOD)), pfad)
        m = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(m)
        _SPIEGEL_MOD[pfad] = m
    return _SPIEGEL_MOD[pfad]


def bruecke_leistungen(db_leistungen):
    """CAS-Rohdaten → Leistungen wie die Brücke HEUTE (spiegel.leistungen_bruecke, ohne Rückfall)."""
    return _spiegel_modul().leistungen_bruecke(db_leistungen, streng=True)


def ordi_kontext(f, leistungen, ibl_liste, vorbefund, kuerzel, llm, ordner, befundstand=None):
    """pipeline.Kontext wie RaKScribe._pipeline_kontext(cas=_cas_hinweis_fuer_lauf(), ibl=_ibl_fuer_lauf(), auftrag=_cas)
    – der Auftrag kommt über die Dateien der Brücke (cas_leistungen_/cas_kontext_<id>.json) und cas_auftrag.Kanal."""
    import cas_auftrag as ca  # noqa: PLC0415 – Modul der Fassung (eingesetzt)
    aid, nr = "paritaet", "20990101001"
    with open(os.path.join(ordner, f"cas_leistungen_{aid}.json"), "w", encoding="utf-8") as fh:
        json.dump({"auftrag_id": aid, "nr": nr, "leistungen": leistungen,
                   **({"befundstand": befundstand} if befundstand is not None else {})}, fh, ensure_ascii=False)
    with open(os.path.join(ordner, f"cas_kontext_{aid}.json"), "w", encoding="utf-8") as fh:
        json.dump({"auftrag_id": aid, "nr": nr, "vorbefund": vorbefund}, fh, ensure_ascii=False)
    kanal = ca.Kanal(ordner=ordner, pid=0, version="paritaet", log=lambda *a: None)
    a = ca.Auftrag({"auftrag_id": aid, "nr": nr, "benutzer": kuerzel})
    a.leistungen = kanal.leistungen_lesen(a)
    a.kontext = kanal.kontext_lesen(a)
    a.ibl = list(ibl_liste or [])
    if hasattr(ca, "ibl_aufbereiten"):                         # kaiscribe-nachbefund-n1: wie Kanal.ibl_lesen
        a.ibl = ca.ibl_aufbereiten(a.ibl, getattr(a, "nachbefund", None))
    cas = None
    if a.leistungen:                                           # _cas_hinweis_fuer_lauf
        h = f.cv.CasHinweis(a.leistungen, f.templates)
        cas = h if (h or h.dexa) else None
    ik = None
    if a.ibl and f.ibl is not None:                            # _ibl_fuer_lauf (Menü-Schalter IB Lab an)
        k = f.ibl.IblKontext(f.ibl.aus_liste([dict(x) for x in a.ibl]), cas_leistungen=list(a.leistungen or []))
        ik = k if k else None
    felder = dict(templates=f.templates, display_names=f.display, prompt=f.prompt, llm=llm, misheard=f._misheard,
                  hinweise=f.mh_hinweise, log=lambda *x, **y: None, cas=cas, ibl=ik)
    fs = getattr(f.pl.Kontext, "__dataclass_fields__", {})
    if "hint_pruefung" in fs:
        felder["hint_pruefung"] = f._hint
    if "vorbefund" in fs:                                      # _pipeline_kontext(auftrag)
        felder.update(vorbefund=a.vorbefund(), leistungen=list(a.leistungen or []),
                      vorbefund_mammo=str(a.benutzer or "").strip().lower() != "kp")
    if "kuerzel" in fs:                                        # nervensono-n1: _pipeline_kontext(kuerzel=…)
        felder["kuerzel"] = str(a.benutzer or "").strip().lower()
    return f.pl.Kontext(**felder), a


def ordi_befund(f, diktat, leistungen, ibl_liste, vorbefund, kuerzel, geruest=False, modell=None, befundstand=None):
    """geruest (kaiscribe-geruest-n2): Diktat-Start mit unberührtem Normal-Gerüst im Feld (EXE-Modus GERUEST) →
    danach normalgeruest.abschluss wie RaKScribe (IB-Lab-Gerüst = ibl_bausteine.geruest + anmerkung_absetzen)."""
    import befund_kette as BK  # noqa: PLC0415

    def rechne(antworten):
        offen = {}

        def llm(prompt):
            k = BK.schluessel(prompt)
            if k in antworten:
                return getattr(f.gem, "strip_fences", lambda t: t)(str(antworten[k]))
            offen[k] = prompt
            raise BK.Ausstehend()
        with f._eingesetzt(), tempfile.TemporaryDirectory() as td:
            ctx, a = ordi_kontext(f, leistungen, ibl_liste, vorbefund, kuerzel, llm, td, befundstand=befundstand)
            try:
                erg = f.pl.befund_aus_diktat(diktat, ctx)
            except BK.Ausstehend:
                erg = None
            cas = ctx.cas
            if erg is not None and geruest and "normalgeruest" in f.namen and erg.report and not erg.fehler \
                    and not getattr(erg, "ohne_ki", ""):
                import normalgeruest as ng  # noqa: PLC0415
                bs = f.ibl.aus_liste([dict(x) for x in a.ibl]) if (a.ibl and f.ibl is not None) else []
                g = ng.geruest(list(a.leistungen or []), f.templates, ctx, bs if ctx.ibl is not None else None)
                if g is not None:
                    e = f.ibl.geruest(bs, list(a.leistungen or []), f.templates) if bs else None
                    ibl_text = f.ibl.anmerkung_absetzen(e.report) if e is not None else ""
                    kw = {"normal_intern": g.intern} if "normal_intern" in ng.abschluss.__code__.co_varnames else {}
                    if "kuerzel" in ng.abschluss.__code__.co_varnames:   # RH43: Ergebnis je Untersuchung (rg)
                        kw["kuerzel"] = str(kuerzel or "").strip().lower()
                    erg.report, gh = ng.abschluss(getattr(erg, "teile_report", "") or erg.report, ibl_text, diktat, **kw)
                    erg.cas_hinweise = list(erg.cas_hinweise or []) + list(gh)
        if offen:
            return {"fertig": False, "prompts": [{"id": k, "prompt": p} for k, p in offen.items()]}
        return {"fertig": True, "report": erg.report or "", "hinweise": list(erg.cas_hinweise or []),
                "vorlagen": list(erg.vorlagen or []), "cas": cas, "leistungen": a.leistungen}
    return runden(rechne, modell=modell)


def luecken(r, templates, cv):
    """Jede CAS-Leistung (ohne Abrechnungsposten/DEXA) hat ihren Abschnitt oder steht in einer Prüfzeile → [Lücken].
    Kanban #777: diktiert ist oft die Schwester-Vorlage derselben Region („Beckenübersicht“ statt „… stehend“, „Vorfuß“
    statt „Fuß“, „N. medianus“ statt „Nerv allgemein“). Ein Abschnitt, der zu keiner Leistung genau passt, deckt deshalb
    genau EINE offene Leistung mit gleicher Region und gleicher Art (Sono/Röntgen) – nie zwei."""
    cas = r.get("cas")
    if cas is None:
        return []
    vorl = [v for v in r.get("vorlagen") or [] if v]
    pruef = " ".join(r.get("hinweise") or [])
    genau = {l.vorlage for l in cas.alle if l.vorlage and l.vorlage in vorl}
    frei = [v for v in vorl if v not in genau]
    offen = []
    for l in cas.alle:
        if l.vorlage and l.vorlage in vorl:
            continue
        if l.label and l.label in pruef:
            continue
        if l.vorlage and "mammasonographie" in l.vorlage and any("mammographie" in v for v in vorl):
            continue                       # 3.35.9: diktierte Sono steht im Mammo-Abschnitt (cas_vorlagen._sono_im_befund); ohne Sono kommt die Prüfzeile
        if l.vorlage is None and any(cv.regionen(cv.vorlagen_text(v, templates)) & set(l.regionen) for v in vorl):
            continue                       # Leistung ohne Vorlage, Abschnitt mit passender Region steht
        if l.vorlage and any(l.vorlage == cv.erweitert_von(v, templates) for v in genau | set(frei)):
            continue                       # eine Vorlage, die diese Untersuchung enthält (Knie mit Patella axial ⊃ Knie)
        offen.append(l)
    out = []
    for l in offen:
        art = cv.modalitaet_key(l.vorlage, templates) if l.vorlage else getattr(l, "modalitaet", None)
        nerv = "nerv" in str(l.vorlage or "")
        treffer = next((v for v in frei if cv.modalitaet_key(v, templates) == art and
                        (cv.regionen(cv.vorlagen_text(v, templates)) & set(l.regionen) or (nerv and "nerv" in v))), None)
        if treffer is not None:
            frei.remove(treffer)
            continue
        out.append(f"{l.kurz}→{l.vorlage or 'ohne Vorlage'}")
    return out


def ohne_vorlage(leistungen, f):
    """Fehlerfälle der Zuordnung: Untersuchungs-Leistungen, denen die Brücke keine Vorlage gibt (nicht „ohne“)."""
    return [str(l.get("kurz") or "") for l in leistungen or []
            if not l.get("ohne_vorlage") and not l.get("vorlage") and not f.cv.ist_dexa(l, l.get("vorlage"))]


# ───────────────────────────── Prüfung ─────────────────────────────
def _lies(p):
    try:
        with open(p, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


# ───────────── Gerüst beim Öffnen (kaiscribe-uebung-geruest-fehlt-n1, Georg 12.12.2026: „rechts nur Ganzbein“) ─────────────
_TITEL = re.compile(r"^##\s+(.+?)\s*$")


def titel_liste(text):
    """Untersuchungs-Titel eines Befundfelds (ohne Befund/Ergebnis/Rho-Teil)."""
    out = []
    for z in str(text or "").split("\n"):
        m = _TITEL.match(z.strip())
        if m and m.group(1).strip().rstrip(":").lower() not in ("befund", "ergebnis", "opportunistisches knochendichtescreening"):
            out.append(m.group(1).strip())
    return out


def oeffnen_soll(f, ks, r, leist, ibl, kuerzel, ablage, rechner):
    """Befundfeld beim Öffnen wie die EXE mit der Brücke HEUTE → {ansicht, text (maskiert), unters (Zahl der CAS-
    Untersuchungen mit Vorlage, Normal-Gerüst aktiv)}. Vollansicht: soll_faelle.exe_ist (Auftrag über cas_auftrag.Kanal,
    RaKScribe._normalgeruest_pruefen, sonst IB-Lab-Gerüst); Kompakt: kompakt.vorschlag (= geruest.Ks.fall, wie
    RaKScribe._kp_vorschlag_bauen) – beide mit den frisch gerechneten Brücken-Leistungen."""
    import geruest as G  # noqa: PLC0415
    import soll_faelle as SF  # noqa: PLC0415
    ansicht = ks.ansicht(kuerzel)
    namen, geb = [x for x in r.get("namen") or [] if x], r.get("geb")
    unters = 0
    if ansicht == ks.kp.KOMPAKT:
        g, _n = ks.fall(dict(r, leistungen=leist, ibl_liste=ibl), [kuerzel], ablage, rechner)
        text = G.maskieren(g[kuerzel], namen, geb)["text"]
    else:
        ist = SF.exe_ist(f, {"leistungen": leist, "ibl": ibl, "kuerzel": kuerzel, "diktat": "",
                             "befundstand": r.get("befundstand"), "vorbefund": r.get("vorbefund_haus"),
                             "nur_befund_schalter": getattr(ks.cfg, "nur_befund", None),
                             # §14: Senf wie die EXE-Sitzung beim Öffnen (ohne Vara – Vara kommt nie in die Übung)
                             "senf": G.senf_ohne_vara(r.get("senf")) if isinstance(r.get("senf"), dict) else None}) \
            if ks.normal_an(kuerzel) \
            else {"text": ""}
        text = G.maskieren({"text": ist["text"]}, namen, geb)["text"]
        if not ks.normal_an(kuerzel) or not text:
            g, _n = ks.fall(dict(r, leistungen=leist, ibl_liste=ibl), [kuerzel], ablage, rechner)
            text = G.maskieren(g[kuerzel], namen, geb)["text"]
        with f._eingesetzt():
            if "normalgeruest" in f.namen and ks.normal_an(kuerzel):
                import normalgeruest as ng  # noqa: PLC0415
                cas = f.cv.CasHinweis(f.leistungen(leist, r.get("befundstand"), kuerzel=kuerzel), f.templates)
                if ng.aktiv(cas, f.templates):
                    leer = lambda _l: False  # noqa: E731
                    if "nervensono" in f.namen:   # nervensono-n1: allgemeine Nervensono öffnet absichtlich leer (§15)
                        import nervensono as ns  # noqa: PLC0415
                        leer = lambda l: ns.leer_beim_oeffnen(l, kuerzel)  # noqa: E731
                    ul = [l for l in ng.untersuchungen(cas, f.templates) if not leer(l)]
                    # kaiscribe-titel-seite-becken-hueft-kombi-n1: Becken + Hüfte bzw. WS + Funktion = EIN Abschnitt
                    unters = ng.abschnitte_zahl(ul) if hasattr(ng, "abschnitte_zahl") else len(ul)
    return {"ansicht": ansicht, "text": text, "unters": unters}


def oeffnen_pruefen(basis, tag, quelle, version, roh, ablage=None, rechner=None, nur=None, ks=None, zeigen=False):
    """Gerüst beim Öffnen: Übung (geruest/<version>.json, genau das, was /api/fall ausliefert und der Browser zeigt) ≡ EXE
    (oeffnen_soll) für JEDEN Fall × kp/rg; dazu Plausibilität „jede CAS-Leistung mit Vorlage hat ihren Abschnitt“.
    → {faelle, gleich, abweichend: [], luecken: [], fehlt: [], zeige: []} (zeige = Wort-Unterschiede, zählen nicht)."""
    import befund_kette as BK  # noqa: PLC0415
    import geruest as G  # noqa: PLC0415
    import uebung_kern as K  # noqa: PLC0415
    z = {"faelle": 0, "gleich": 0, "abweichend": [], "luecken": [], "fehlt": [], "zeige": []}
    datei = K.geruest_lesen(os.path.join(basis, "daten"), tag, version) if version else K.geruest_lesen(os.path.join(basis, "daten"), tag, None)
    if not datei or (version and datei.get("version") != version):
        z["fehlt"].append(f"geruest/{version or 'prog'}.json fehlt")
        return z
    f = BK.fassung(quelle)
    ks = ks or G.Ks(quelle)
    rechner = rechner or G.Neurechner(None)
    with f._eingesetzt():
        import sm_einfuegen as sm  # noqa: PLC0415
    haus = {}                       # §14 Mammo-Gerüst: Vorbefund wie geruest.tag_rechnen (haus.json, nur VM)
    try:
        with open(os.path.join(basis, "daten", tag, "haus.json"), encoding="utf-8") as fh:
            haus = {str(x.get("id") or ""): x.get("vorbefund") for x in (json.load(fh).get("faelle") or [])
                    if isinstance(x, dict) and isinstance(x.get("vorbefund"), dict)}
    except (OSError, ValueError, AttributeError):
        haus = {}
    for r in roh.get("faelle") or []:
        fid = str(r.get("id") or "")
        if (nur and fid not in nur) or "db_leistungen" not in r:
            continue
        if fid in haus:
            r = dict(r, vorbefund_haus=haus[fid])
        try:
            leist = bruecke_leistungen(r.get("db_leistungen"))
            ibl = [dict(x) for x in r["ibl_liste"]] if isinstance(r.get("ibl_liste"), list) else \
                G.ibl_liste(sm, ablage or G.IBL_ABLAGE, str(r.get("nr") or ""), rechner)
            for b in ibl:
                if r.get("alter") is not None and "alter" not in b:
                    b["alter"] = r.get("alter")
            ibl = json.loads(json.dumps(ibl, ensure_ascii=False, default=lambda o: float(o) if hasattr(o, "as_tuple") else str(o)))
        except Exception as ex:   # noqa: BLE001
            z["abweichend"].append(f"{fid}: Eingaben ({type(ex).__name__})")
            continue
        for k in K.KUERZEL:
            z["faelle"] += 1
            ist = (((datei.get("faelle") or {}).get(fid) or {}).get(k) or {}).get("text") or ""
            try:
                soll = oeffnen_soll(f, ks, r, leist, ibl, k, ablage, rechner)
            except Exception as ex:   # noqa: BLE001
                z["abweichend"].append(f"{fid}/{k}: EXE-Weg {type(ex).__name__}")
                continue
            if soll["text"].strip() != ist.strip() and soll["ansicht"] != "kompakt" and hasattr(ks, "sperre"):
                # Widerspruchssperre (Georg 27./28.12.2026) gilt nur in der Übung: gleich ist hier „EXE-Text durch dieselbe Schlussprüfung“
                with f._eingesetzt():
                    # wie beim Bau des Gerüsts: ohne die Textquelle, die ein früherer Lauf der Übungs-Kette stehen ließ
                    m = None
                    if "befund_texte" in f.namen:
                        import befund_texte as bt  # noqa: PLC0415
                        m = bt.QUELLE.set(None)
                    try:
                        soll["text"] = ks.sperre(types.SimpleNamespace(intern=soll["text"]), soll["text"], k)
                    finally:
                        if m is not None:
                            bt.QUELLE.reset(m)
            if soll["text"].strip() != ist.strip() and soll["ansicht"] != "kompakt" and hasattr(f, "mammo_anzeige"):
                # kaiscribe-mammo-befundkonstanz-n1: die Übung (rg) zeigt genau die Zeile „Vorbefund vom … übernommen“ nicht, der Rest ist gleich
                soll["text"] = f.mammo_anzeige(soll["text"], k)
            if soll["text"].strip() != ist.strip() and soll["ansicht"] != "kompakt" and hasattr(f, "brust_geruest"):
                soll["text"] = f.brust_geruest(soll["text"], leist, k)      # kaiscribe-brust-regeln-0101-n1: Titelzusatz der Sitzung
            if soll["text"].strip() != ist.strip() and soll["ansicht"] != "kompakt" and "rho_auto" in f.namen:
                # kaiscribe-rho-immer-automatisch-n1 (Georg 31.12.2026): die EXE zeigt das Gerüst über die Nur-Befund-Sitzung, dort
                # kommt der Rho-Schlussbefund von selbst dazu (RaKScribe._nb_anwenden → nur_befund, gleiche Funktion)
                with f._eingesetzt():
                    import rho_auto as ra  # noqa: PLC0415
                    senf = G.senf_ohne_vara(r.get("senf")) if isinstance(r.get("senf"), dict) else None
                    cas = f.cv.CasHinweis(f.leistungen(leist, r.get("befundstand"), kuerzel=k), f.templates)
                    soll["text"] = ra.einsetzen(soll["text"], ra.score_fuer(senf, cas))
            if soll["text"].strip() == ist.strip():
                z["gleich"] += 1
            else:
                ts, ti = titel_liste(soll["text"]), titel_liste(ist)
                z["abweichend"].append(f"{fid}/{k}: " + (f"Titel EXE {len(ts)} ≠ Übung {len(ti)}" if ts != ti else "Text"))
                if zeigen:      # --zeige (n2-übung 17.12.2026): Wort-Unterschied der MASKIERTEN Texte (beide anonym)
                    z["zeige"].append(f"{fid}/{k}: " + wort_unterschied(soll["text"], ist))
            if soll["ansicht"] != "kompakt" and soll["unters"] and len(titel_liste(ist)) < soll["unters"]:
                z["luecken"].append(f"{fid}/{k}: {soll['unters']} Untersuchung(en), Übung zeigt {len(titel_liste(ist))} Abschnitt(e)")
    return z


def tag_pruefen(basis, tag, quelle, version=None, ablage=None, rechner=None, nur=None):
    """→ dict mit Zählern + Listen (abweichend, luecken, ohne_vorlage, alt). Schreibt nichts."""
    import befund_kette as BK  # noqa: PLC0415
    import uebung_dienst as D  # noqa: PLC0415
    import geruest as G  # noqa: PLC0415
    d = os.path.join(basis, "daten", tag)
    roh, haus = _lies(os.path.join(d, "roh.json")), _lies(os.path.join(d, "haus.json"))
    z = {"tag": tag, "faelle": 0, "gleich": 0, "abweichend": [], "luecken": [], "ohne_vorlage": {}, "alt": [],
         "fehler": []}
    if not roh or not haus:
        z["alt"].append("roh.json/haus.json fehlt – Tag neu spiegeln")
        return z
    f = BK.fassung(quelle)
    dienst = D.Dienst(basis)                     # nur der Befund-Weg des Dienstes (kein Server)
    dienst.ks_quelle = lambda _v=None: (quelle, version or "prog")
    hfaelle = {str(h.get("id")): h for h in haus.get("faelle") or [] if isinstance(h, dict)}
    sm = None
    with f._eingesetzt():
        import sm_einfuegen as sm  # noqa: PLC0415,F811
    rechner = rechner or G.Neurechner(None)
    for r in roh.get("faelle") or []:
        fid = str(r.get("id") or "")
        if nur and fid not in nur:
            continue
        h = hfaelle.get(fid) or {}
        diktat = diktat_aus_loesung(h.get("loesung"))
        if not diktat:
            continue
        z["faelle"] += 1
        try:
            if "db_leistungen" not in r:
                z["alt"].append(fid)
                continue
            leist = bruecke_leistungen(r.get("db_leistungen"))
            for k in ohne_vorlage(leist, f):
                z["ohne_vorlage"][k] = z["ohne_vorlage"].get(k, 0) + 1
            ibl = G.ibl_liste(sm, ablage or G.IBL_ABLAGE, str(r.get("nr") or ""), rechner)
            for b in ibl:
                if r.get("alter") is not None and "alter" not in b:
                    b["alter"] = r.get("alter")
            ibl = json.loads(json.dumps(ibl, ensure_ascii=False, default=lambda o: float(o) if hasattr(o, "as_tuple") else str(o)))
            vb = h.get("vorbefund") if isinstance(h.get("vorbefund"), dict) else None
            kz = str(r.get("kuerzel") or h.get("kuerzel") or "")
            o = ordi_befund(f, diktat, leist, ibl, vb, kz, befundstand=r.get("befundstand"))
            u = runden(lambda ant: dienst.befund(tag, fid, diktat, ant, version))
        except Exception as ex:   # noqa: BLE001
            import traceback  # noqa: PLC0415
            fr = traceback.extract_tb(ex.__traceback__)[-1]
            z["fehler"].append(f"{fid}: {type(ex).__name__}: {str(ex)[:120]} @ {os.path.basename(fr.filename)}:{fr.lineno}")
            continue
        namen, geb = [x for x in r.get("namen") or [] if x], r.get("geb")
        import uebung_kern as K  # noqa: PLC0415
        o_rep = K.anzeige_maske(o["report"], namen, geb)
        o_hin = [K.anzeige_maske(str(x), namen, geb) for x in o["hinweise"]]
        if o_rep == u.get("report") and o_hin == u.get("hinweise") and o["vorlagen"] == u.get("vorlagen"):
            z["gleich"] += 1
        else:
            grund = ("Vorlagen " + "/".join(o["vorlagen"]) + " ≠ " + "/".join(u.get("vorlagen") or [])
                     if o["vorlagen"] != u.get("vorlagen") else
                     "Prüfzeilen nur EXE " + json.dumps([x[:90] for x in o_hin if x not in (u.get("hinweise") or [])], ensure_ascii=False)
                     + " nur Übung " + json.dumps([x[:90] for x in (u.get("hinweise") or []) if x not in o_hin], ensure_ascii=False)
                     if o_hin != u.get("hinweise") else "Text")
            z["abweichend"].append(f"{fid}: {grund}")
        for x in luecken(o, f.templates, f.cv):
            z["luecken"].append(f"{fid}: {x}")
    return z


# kaiscribe-geruest-n2 (Georg 11.12.2026): die drei Abnahmefälle des Gerüsts vor dem Diktat – Knie + Ganzbein + Schulter
def _l(kurz, text, vorlage, seite=None, ziffer=None):
    return {"kurz": kurz, "text": text, "appc": "", "modalitaet": "Röntgen", "seite": seite, "vorlage": vorlage,
            "ohne_vorlage": False, "bekannt": True, "ziffer": ziffer}


GERUEST_LEISTUNGEN = [_l("kniepatr", "Knie re. 2 Ebenen + Patella axial", "kniegelenk_in_2_ebenen_mit_patella_axial", "rechts", 1),
                      _l("uex1", "Untere Extremit.steh.Ganzaufn.1", "ganzbeinaufnahme_im_stand", None, 2),
                      _l("schultr", "Schultergelenk rechts", "schultergelenk_in_2_ebenen", "rechts", 3)]
GERUEST_FAELLE = {"GA": "Alles unauffällig.", "GR": "Schulter: geringgradige Omarthrose. Rest unauffällig.",
                  "GN": "Schulter nicht durchgeführt. Alles unauffällig."}


def geruest_pruefen(quelle):
    """Ordi (EXE-Kette + normalgeruest.abschluss) ↔ Übung (befund_kette mit Gerüst) für GA/GR/GN → Zähler-dict;
    None = Fassung ohne Normal-Gerüst (≤ 3.35.11)."""
    import befund_kette as BK  # noqa: PLC0415
    f = BK.fassung(quelle)
    if "normalgeruest" not in f.namen:
        return None
    g = f.geruest_live("", GERUEST_LEISTUNGEN)
    z = {"faelle": 0, "gleich": 0, "abweichend": [], "fehler": []}
    for name, diktat in GERUEST_FAELLE.items():
        z["faelle"] += 1
        try:
            o = ordi_befund(f, diktat, GERUEST_LEISTUNGEN, None, None, "rg", geruest=True)
            u = runden(lambda ant, d=diktat: f.befund(d, GERUEST_LEISTUNGEN, None, ant, kuerzel="rg",
                                                       geruest=(g or {}).get("text", "")))
        except Exception as ex:  # noqa: BLE001
            z["fehler"].append(f"{name} {type(ex).__name__}")
            continue
        if g and o["report"] == u["report"] and o["hinweise"] == u["hinweise"]:
            z["gleich"] += 1
        else:
            z["abweichend"].append(f"{name} " + ("ohne Gerüst" if not g else "report" if o["report"] != u["report"]
                                                 else "hinweise"))
    return z


def wort_unterschied(exe, uebung, n=400):
    """Kurzer Wort-Unterschied EXE → Übung („-EXE-Wörter +Übungs-Wörter“), Zeilenumbrüche als ⏎."""
    import difflib  # noqa: PLC0415
    a, b = exe.replace("\n", " ⏎ ").split(" "), uebung.replace("\n", " ⏎ ").split(" ")
    teile = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op != "equal":
            teile.append(f"[-{' '.join(a[i1:i2])}-|+{' '.join(b[j1:j2])}+] @{i1}")
    return " ".join(teile)[:n] or "(nur Leerraum)"


def grund_block(grund):
    """#834 (Cron dca0d148f07b 17.12.2026): alles, was das Gate ROT macht, VOLLSTÄNDIG direkt vor „PARITAET GESAMT“ – die
    Cron-Ausgabe zeigt nur das Ende, davor stehende Abweichungen gingen zwischen den Lücken-Hinweisen verloren."""
    if not grund:
        return "PARITAET GRUND keiner"
    return "\n".join([f"PARITAET GRUND {len(grund)} (Abweichung/fehlt/Fehler, ungekürzt):"]
                     + [f"PARITAET   grund: {x}" for x in grund])


def ks_aus_paket(paket, ziel):
    """paket.zip (vm_uebung.paket) → (prog-Ordner, ks-Ordner) zum Prüfen VOR dem Einspielen."""
    with zipfile.ZipFile(paket) as zf:
        for n in zf.namelist():
            if n.startswith("prog/") and ".." not in n:
                zf.extract(n, ziel)
    return os.path.join(ziel, "prog"), os.path.join(ziel, "prog", "ks")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--basis", default=r"C:\RaK\kaiscribe_uebung")
    ap.add_argument("--quelle", default=None, help="KaiScribe-Fassung (Standard prog\\ks)")
    ap.add_argument("--version", default=None)
    ap.add_argument("--tag", default=None)
    ap.add_argument("--paket", default=None, help="paket.zip: mit dessen prog + ks prüfen (vor dem Einspielen)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--zeige", action="store_true", help="bei Abweichung beim Öffnen Wort-Unterschied (maskiert) zeigen")
    ap.add_argument("--alle-tage", action="store_true", help="alle Übungstage statt jüngste 10 + 2 reihum")
    a = ap.parse_args()
    quelle = a.quelle or os.path.join(a.basis, "prog", "ks")
    if a.version and not a.quelle:
        quelle = os.path.join(a.basis, "versionen", a.version, "_ks")
    td = None
    if a.paket:
        td = tempfile.mkdtemp(prefix="paritaet_")
        prog, quelle = ks_aus_paket(a.paket, td)
        sys.path.insert(0, prog)
        _SPIEGEL_ORDNER[0] = prog
        for m in ("befund_kette", "uebung_dienst", "uebung_kern", "geruest", "spiegel", "soll_faelle"):
            sys.modules.pop(m, None)
    # erst NACH dem Einsetzen des Pakets importieren (vor dem Einspielen liegt uebung_kern nur im Paket, nicht neben dem Gate)
    import uebung_kern as K  # noqa: PLC0415
    tage = [a.tag] if a.tag else K.tage(os.path.join(a.basis, "daten"))
    # ferien-viele-tage-n1: bei ~50 Übungstagen sprengte „alle Tage“ die Cron-Frist → jüngste 10 voll + 2 ältere reihum
    if not a.tag and not a.alle_tage and hasattr(K, "gate_tage") and len(tage) > K.GATE_TAGE:
        alle_n = len(tage)
        tage = K.gate_tage(tage, K.jetzt().date())
        print(f"PARITAET TAGE {len(tage)} von {alle_n} (jüngste {K.GATE_TAGE} + reihum {','.join(tage[K.GATE_TAGE:])})")
    gesamt = {"tage": 0, "faelle": 0, "gleich": 0, "abweichend": 0, "luecken": 0, "alt": 0, "fehler": 0}
    ohne = {}
    rot = False
    grund = []                          # alles, was ROT macht – am Ende vollständig direkt vor GESAMT (#834)
    ks_oeffnen = None
    for tag in tage:
        roh_tag = _lies(os.path.join(a.basis, "daten", tag, "roh.json"))
        if roh_tag:                     # Gerüst beim Öffnen (Übung ≡ EXE) + jede Leistung mit Vorlage hat ihren Abschnitt
            import geruest as G  # noqa: PLC0415
            ks_oeffnen = ks_oeffnen or G.Ks(quelle)
            ob = a.basis
            if a.paket:                 # vor dem Einspielen: Übungs-Gerüst mit dem NEUEN Paket frisch rechnen (temp. Basis)
                import shutil  # noqa: PLC0415
                ob = tempfile.mkdtemp(prefix="paritaet_oeffnen_")
                os.makedirs(os.path.join(ob, "daten", tag))
                shutil.copy(os.path.join(a.basis, "daten", tag, "roh.json"), os.path.join(ob, "daten", tag, "roh.json"))
                G.tag_rechnen(tag, ob, quelle, a.version)
            zo = oeffnen_pruefen(ob, tag, quelle, a.version, roh_tag, ks=ks_oeffnen, zeigen=a.zeige)
            rot = rot or bool(zo["abweichend"] or zo["luecken"] or zo["fehlt"])
            gesamt["oeffnen_faelle"] = gesamt.get("oeffnen_faelle", 0) + zo["faelle"]
            gesamt["oeffnen_gleich"] = gesamt.get("oeffnen_gleich", 0) + zo["gleich"]
            gesamt["oeffnen_abweichend"] = gesamt.get("oeffnen_abweichend", 0) + len(zo["abweichend"]) + len(zo["fehlt"])
            gesamt["oeffnen_luecken"] = gesamt.get("oeffnen_luecken", 0) + len(zo["luecken"])
            print(f"PARITAET OEFFNEN {tag} faelle={zo['faelle']} gleich={zo['gleich']} abweichend={len(zo['abweichend'])} "
                  f"luecken={len(zo['luecken'])} fehlt={len(zo['fehlt'])}")
            # Cron dca0d148f07b (17.12.2026, #834): die Cron-Ausgabe behält nur das Ende, 40er-Schnitt + Lücken-Zeilen
            # verdrängten die Ursache → Abweichung/fehlt immer ZUERST und UNGEKÜRZT, Lücken danach (nur 40)
            for x in zo["fehlt"] + zo["abweichend"]:
                print(f"PARITAET   oeffnen: {x}")
                grund.append(f"oeffnen {tag} {x}")
            for x in zo["zeige"]:
                print(f"PARITAET   oeffnen-zeige: {x}")
            for x in zo["luecken"][:40]:
                print(f"PARITAET   oeffnen-luecke: {x}")
            grund += [f"oeffnen-luecke {tag} {x}" for x in zo["luecken"]]   # macht ROT → im GRUND-Block ungekürzt
        z = tag_pruefen(a.basis, tag, quelle, a.version)
        gesamt["tage"] += 1
        for k in ("faelle", "gleich"):
            gesamt[k] += z[k]
        for k in ("abweichend", "luecken", "alt", "fehler"):
            gesamt[k] += len(z[k])
        for k, n in z["ohne_vorlage"].items():
            ohne[k] = ohne.get(k, 0) + n
        # Lücken (Leistung ohne Abschnitt/Prüfzeile) sind Befund der Ordi-Kette selbst, keine Abweichung Übung ↔ Ordi:
        # nur melden (11.12.2026, Einspielen 3.35.9: 69 Lücken in älteren Tagen blockierten sonst jedes Einspielen)
        rot = rot or bool(z["abweichend"] or z["alt"] or z["fehler"])
        print(f"PARITAET {tag} faelle={z['faelle']} gleich={z['gleich']} abweichend={len(z['abweichend'])} "
              f"luecken={len(z['luecken'])} alt={len(z['alt'])} fehler={len(z['fehler'])}")
        for k in ("abweichend", "alt", "fehler"):      # #834: Ursache zuerst und ungekürzt
            for x in z[k]:
                print(f"PARITAET   {k}: {x}")
                grund.append(f"{k} {tag} {x}")
        for x in z["luecken"][:40]:                     # Lücken = nur Hinweis, danach
            print(f"PARITAET   luecken: {x}")
    zg = geruest_pruefen(quelle)
    if zg is not None:
        rot = rot or bool(zg["abweichend"] or zg["fehler"])
        gesamt["faelle"] += zg["faelle"]
        gesamt["gleich"] += zg["gleich"]
        gesamt["abweichend"] += len(zg["abweichend"])
        gesamt["fehler"] += len(zg["fehler"])
        print(f"PARITAET GERUEST faelle={zg['faelle']} gleich={zg['gleich']} abweichend={len(zg['abweichend'])} "
              f"fehler={len(zg['fehler'])}")
        for x in zg["abweichend"] + zg["fehler"]:
            print(f"PARITAET   geruest: {x}")
            grund.append(f"geruest {x}")
    try:                                # Soll-Fälle je Regel (Georg 12.12.2026) mit der geprüften Fassung
        import soll_faelle as SF  # noqa: PLC0415
        if os.path.isfile(SF.SOLL):
            es = SF.alle(quelle)
            rot_s = [e["id"] for e in es if not e["ok"]]
            rot = rot or bool(rot_s)
            print(f"PARITAET SOLL faelle={len(es)} gruen={len(es) - len(rot_s)} rot={rot_s}")
            grund += [f"soll {x}" for x in rot_s]
    except Exception as ex:   # noqa: BLE001
        rot = True
        print(f"PARITAET SOLL FEHLER {type(ex).__name__}: {str(ex)[:120]}")
        grund.append(f"soll FEHLER {type(ex).__name__}")
    print("PARITAET OHNE_VORLAGE " + json.dumps(dict(sorted(ohne.items(), key=lambda kv: -kv[1])), ensure_ascii=False))
    print(grund_block(grund))
    print("PARITAET GESAMT " + json.dumps(gesamt) + (" ROT" if rot else " GRUEN") + (" (Lücken nur Hinweis)" if gesamt["luecken"] and not rot else ""))
    if a.json:
        print(json.dumps(gesamt))
    sys.exit(1 if rot else 0)


if __name__ == "__main__":
    main()
