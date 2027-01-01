"""Hilfen zu test_ganzes_diktat_ordi.py: ein Soll-Fall der Übung (angemeldet rg) durch die EXE-Sitzung (nb_sitzung) mit
ganzem Diktat, Ereignis für Ereignis wie nach jeder Pause; Modell = Attrappe der Soll-Fälle. Keine Patientendaten."""
import contextvars
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "uebung"))
import befund_kette as BK  # noqa: E402
import soll_faelle as S  # noqa: E402

F = BK.fassung(str(ROOT / "source_code"))
with F._eingesetzt():
    import nb_sitzung as NBS  # noqa: E402
    import nur_befund as NB  # noqa: E402
    import nachdiktat as ND  # noqa: E402
    import cas_auftrag as CA  # noqa: E402
    import befund_regeln as BR  # noqa: E402
    import seitenregel as SR  # noqa: E402


def modell(prompt, _system="", _p=None):
    return S.attrappe(prompt)


def sitzung(leist, ibl=None, vb=None, senf=None, texte=None, bestand=None, kz="rg", ziel=None, **kw):
    """Wie RaKScribe._nb_geruest. None = kein Normalgerüst (EXE: alte Ansicht, kp)."""
    import befund_texte as bt  # noqa: PLC0415
    assert not NB.gd.UEBUNG.get() and bt.QUELLE.get() is None, "EXE-Sitzung darf nie als Übung rechnen"
    b, neu, alle = None, None, leist
    if bestand:
        ND.AN_ORDI = ND.nds.AN_ORDI = [kz]          # Brücke mit nachdiktat_mamma_dexa = Kürzel (Feld mamma_dexa)
        try:
            leist, b = CA.mit_bestand(leist, dict(S.bestand_feld({"bestand": bestand}), mamma_dexa=True), kz, False)
        finally:
            ND.AN_ORDI = ND.nds.AN_ORDI = []

    def grund(ls):
        n = F._normal(ls, ibl, vb, kz, nur_befund=True)
        ctx = F.kontext(ls, ibl, lambda _p: "", vb, kz)
        g = n[1] if n else None
        return g, ctx.cas, [z for zs in (g.ibl.eingesetzt.values() if g is not None and g.ibl is not None else []) for z in zs]
    g, cas, ibs = grund(leist)
    if g is None and b is None and not NBS.ohne_vorlage_an(kz):
        return None
    if b is not None:
        ga, ca, ia = grund(b.get("alle") or alle)
        neu = {"intern": ga.intern if ga else "", "cas": ca, "ibl_saetze": ia, "leistungen": b.get("alle") or alle}
    s = NBS.Sitzung(g.intern if g else "", F.templates, cas, ibs, ziel=ziel, senf=senf, vorbefund=vb, leistungen=leist,
                    kuerzel=kz, bestand=b, neu=neu, texte=texte, **kw)
    s.start()
    return s


def feld(s):
    """Was im Befundfeld steht (RaKScribe._nummern_jetzt)."""
    nd = getattr(s.stand, "nachdiktat", None) or {}
    with s.ort():
        return s.stand.text if nd and not nd.get("neu") else BR.ergebnis_nummerieren(s.stand.text)


def einarbeiten(s, ki=modell):
    st = s._beschreiben_ganz(s.stand, ki, ()) if s.ganz else s.beschreiben(s.stand, ki)
    if st is not None:
        s.stand, s.letzter = st, st.text


def uebung(fall, birads=None, ki=modell):
    """Eigener Kontext: der Dienst setzt UEBUNG und QUELLE je Auftrag – stehen geblieben, rechnete die nächste EXE-Sitzung als Übung."""
    return contextvars.copy_context().run(_uebung, fall, birads, ki)


def _uebung(fall, birads=None, ki=modell):
    """Derselbe Fall über den Weg des Übungsdienstes → ganzer Stand (befund_kette._nb_fassung + Attrappe)."""
    leist = [dict(x) for x in fall.get("leistungen") or []]
    if fall.get("befundstand") is not None:
        leist = F.leistungen(leist, fall.get("befundstand"), kuerzel="rg")
    S._seitenregel_modus(F, fall.get("seitenregel_modus"))
    kw = {k: fall[k] for k in ("texte", "alter", "geschlecht") if fall.get(k) is not None}
    if fall.get("bestand"):
        kw["bestand"] = S.bestand_feld(fall)
    ant, st = {}, {}
    try:
        for _r in range(6):
            st = F.nur_befund([dict(e) for e in fall.get("ereignisse") or []], leist, [dict(x) for x in fall.get("ibl") or []] or None,
                              vorbefund=fall.get("vorbefund"), kuerzel="rg", senf=fall.get("senf"), antworten=ant,
                              basis=fall.get("basis") or "", uebung="rg", birads=birads, **kw) or {}
            offen = [p for p in st.get("prompts") or [] if p["id"] not in ant]
            if not offen:
                break
            for p in offen:
                ant[p["id"]] = ki(p["prompt"])
    finally:
        S._seitenregel_modus(F, None)
    return st


# Was Georg sieht oder was weitergeht (Schreibraum, EOL) – alles aus dem Stand
FELDER = ("text", "hinweise", "nicht", "notizen", "meldungen", "klaeren", "ziel", "fertig", "klass_vorschlag", "birads", "cursor", "nachdiktat", "rot",
          "diktiert", "grau", "gekoppelt", "standard", "senf_falsch", "satz_falsch", "standardisiert", "ersetzt", "leistung_pruefen", "risiko")


def unterschied(s, ueb, felder=FELDER):
    """→ [(Feld, EXE, Übung)] – leer = zeichengleich."""
    d = s.stand.als_dict()
    return [(k, d.get(k), ueb.get(k)) for k in felder if (d.get(k) or None) != (ueb.get(k) or None)]


def durch(fall, ki=modell, ki_nach_jedem=False, birads=None):
    """→ (Sitzung, Ist wie soll_faelle.exe_ist) oder (None, None)."""
    leist = [dict(x) for x in fall.get("leistungen") or []]
    if fall.get("befundstand") is not None:
        leist = F.leistungen(leist, fall.get("befundstand"), kuerzel="rg")
    SR.TEST_MODUS = fall.get("seitenregel_modus")
    S._seitenregel_modus(F, fall.get("seitenregel_modus"))
    try:
        s = sitzung(leist, [dict(x) for x in fall.get("ibl") or []] or None, fall.get("vorbefund"), fall.get("senf"),
                    fall.get("texte"), fall.get("bestand"), alter=fall.get("alter"), geschlecht=fall.get("geschlecht"), birads=birads)
        if s is None:
            return None, None
        if fall.get("basis"):
            s.basis = s.letzter = fall["basis"]
        for ev in fall.get("ereignisse") or []:
            if ev.get("art") == "handsatz":              # im Browser ein Ereignis, in der EXE merkt sich die Sitzung die Sätze
                s.hand = list(ev.get("saetze") or [])
                continue
            ev = {k: v for k, v in ev.items() if k != "gesehen"} if ki_nach_jedem else dict(ev)
            s.ereignis(ev, s.letzter)
            if ki_nach_jedem:
                einarbeiten(s, ki)
        einarbeiten(s, ki)
        d = s.stand.als_dict()
        return s, {"text": feld(s), "hinweise": list(d.get("hinweise") or [])
                   + [f"Nicht im Befund: „{x['text']}“ ({x['grund']})" for x in d.get("nicht") or []], "vorschlag": S.vorschlag_ist(d), "notizen": d.get("notizen") or [], "ziel": d.get("ziel"),
                   "fertig": bool(d.get("fertig")), "ganz": dict(d.get("ganzes_diktat") or {}, fehler=None)}
    finally:
        SR.TEST_MODUS = None
        S._seitenregel_modus(F, None)
        os.environ.pop("KAISCRIBE_GEORG_WORTLAUTE", None)


def faelle():
    return [f for f in S.faelle_lesen() if f.get("art") == "nurbefund" and f.get("uebung") == "rg" and not f.get("wortlaut_regeln")]
