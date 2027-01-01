r"""KaiScribe-Übung: Befund mit DERSELBEN Python-Kette wie die Ordi-EXE (kaiscribe-uebung-cas-leistungen-n1, Georg 11.12.2026).

Georg (Übung Tag 04.12., RH9): „warum schreibst du bei der Überschrift nicht 2 Ebenen? Welchen Standardtext für die Schulter
verwendest du?“ – und 11.12.: „das muss so funktionieren wie in echt. Ansonst bringt das üben nichts.“
Ursache: Die Web-App rechnete den Befund mit ihrer eigenen TypeScript-Kette (pipeline.ts). Die kennt keine CAS-Leistungen
(cas_vorlagen.py: Vorlage je Leistung, Funktions-Teilung HWS/LWS, Seite laut CAS, „… bestellt, aber nicht diktiert“),
keine IB-Lab-Bausteine im Befund und macht Call 0/Call 2, die die EXE nicht macht. Die Leistungen wurden nur angezeigt.

Lösung = eine Quelle der Wahrheit: Der Übungsdienst ruft pipeline.befund_aus_diktat der GEWÄHLTEN KaiScribe-Fassung
(versionen\<tag>\_ks bzw. prog\ks – source_code + Daten, die vm_uebung mitliefert) mit den Leistungen im Brücken-Format
(roh.json des Spiegels) und den IB-Lab-Bausteinen (kette.json von geruest.py) – genau wie RaKScribe.py. Jede neue
Ordi-Version wirkt damit in der Übung 1:1, ohne Nachbau.

Das Modell ruft weiter der Browser (Praxis-Schlüssel nur dort; der Dienst öffnet keine einzige ausgehende Verbindung und
startet keinen Unterprozess): Die Kette läuft deterministisch bis zum ersten Modell-Aufruf (ctx.llm), der Dienst gibt die
fehlenden Prompts zurück, der Browser schickt die Antworten mit, die Kette läuft erneut (ohne Modell schnell, gleiche
Prompts → gleiche Schlüssel) – bis kein Prompt mehr fehlt. Mehrere Regionen = mehrere Prompts in einer Runde.

Fassungen nebeneinander in EINEM Prozess: Die Module einer Fassung werden einmal geladen und danach unter einer Sperre in
sys.modules eingesetzt (die Module halten ihre Nachbarn ohnehin direkt; nur späte „import x“ in Funktionen brauchen das).
Tests: tests/offline/test_uebung_befund_kette.py
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import threading

MAX_RUNDEN_PROMPTS = 24        # Schutz: so viele offene Modell-Aufrufe gibt es in keinem Diktat
_SPERRE = threading.RLock()
_FASSUNGEN = {}


class Ausstehend(BaseException):
    """Modell-Antwort fehlt noch (BaseException: kein „except Exception“ der Kette darf sie schlucken)."""


def schluessel(prompt):
    return hashlib.sha256(prompt.encode("utf-8")).hexdigest()


def _lies(pfad):
    with open(pfad, encoding="utf-8") as f:
        return f.read()


class Fassung:
    """source_code + Daten EINER KaiScribe-Fassung (Ordner wie vm_uebung.ks_dateien: *.py, *.json, radiology_prompt.txt)."""

    def __init__(self, quelle):
        if not os.path.isfile(os.path.join(quelle, "pipeline.py")):
            raise FileNotFoundError("pipeline.py")
        self.quelle = quelle
        self.namen = {n[:-3] for n in os.listdir(quelle) if n.endswith(".py")}
        self.module = {}
        with self._eingesetzt():
            import befund_regeln as br  # noqa: PLC0415
            import cas_vorlagen as cv  # noqa: PLC0415
            import gemini as gem  # noqa: PLC0415
            import llm_anbieter as la  # noqa: PLC0415
            import pipeline as pl  # noqa: PLC0415
            try:
                import ibl_bausteine as ibl  # noqa: PLC0415
            except ImportError:      # sehr alte Fassungen
                ibl = None
            try:
                import misheard as mh  # noqa: PLC0415
            except ImportError:
                mh = None
        self.br, self.cv, self.gem, self.la, self.pl, self.ibl, self.mh = br, cv, gem, la, pl, ibl, mh
        self.templates = json.loads(_lies(self._datei("templates.json")))
        self.display = [v.get("display_name", "") for v in self.templates.values()]
        roh = _lies(self._datei("radiology_prompt.txt"))
        # wie RaKScribe.load_prompt_template: eingebauter Prompt, LF-Zeilenenden (br.waehle_prompt ohne lokale Datei)
        self.prompt = br.waehle_prompt(roh, [])[0] if hasattr(br, "waehle_prompt") else roh
        self.system = getattr(gem, "SYS_MSG", "")
        self.mh_daten, self.mh_regeln, self.mh_hinweise = {}, [], ""
        if mh is not None:
            try:
                d = mh.load(quelle)
                self.mh_daten, self.mh_regeln, self.mh_hinweise = d, mh.compile_rules(d), mh.prompt_block(d)
            except Exception:   # noqa: BLE001 – ohne Liste wie die EXE („Fehlhör-Liste nicht geladen“)
                pass

    def _datei(self, name):
        for p in (os.path.join(self.quelle, name), os.path.join(os.path.dirname(self.quelle), name)):
            if os.path.isfile(p):
                return p
        raise FileNotFoundError(name)

    class _eingesetzt_cm:
        def __init__(self, fassung):
            self.f = fassung

        def __enter__(self):
            _SPERRE.acquire()
            f = self.f
            self.gesichert = {n: sys.modules.pop(n) for n in list(sys.modules) if n in f.namen}
            sys.modules.update(f.module)
            sys.path.insert(0, f.quelle)
            return f

        def __exit__(self, *_a):
            f = self.f
            try:
                sys.path.remove(f.quelle)
            except ValueError:
                pass
            for n in list(sys.modules):
                if n in f.namen:
                    f.module[n] = sys.modules.pop(n)
            sys.modules.update(self.gesichert)
            _SPERRE.release()
            return False

    def _eingesetzt(self):
        return Fassung._eingesetzt_cm(self)

    def wortlaut_regeln(self, fn):
        """fn(wortlaut_regeln dieser Fassung) unter der Sperre rufen (späte Importe treffen dieselbe Fassung); None = ältere
        Fassung ohne das Modul (kaiscribe-wortlaut-antippen-n1)."""
        if "wortlaut_regeln" not in self.namen:
            return None
        with self._eingesetzt():
            import wortlaut_regeln as wr  # noqa: PLC0415
            return fn(wr)

    def leistungen(self, roh_leistungen, befundstand=None, kuerzel=None):
        """kaiscribe-nachbefund-n1: Leistungen eines Falls wie die EXE sie nach der Brücken-Datei sieht – nur die offenen
        (cas_auftrag.leistungen_aufbereiten der Fassung, mit .nachbefund). Ältere Fassungen: Liste unverändert."""
        leist = [dict(x) for x in roh_leistungen or [] if isinstance(x, dict)]
        with self._eingesetzt():
            import cas_auftrag as ca  # noqa: PLC0415
            if hasattr(ca, "leistungen_aufbereiten"):
                return (ca.leistungen_aufbereiten(leist, befundstand, kuerzel=kuerzel)
                        if "kuerzel" in ca.leistungen_aufbereiten.__code__.co_varnames
                        else ca.leistungen_aufbereiten(leist, befundstand))
        return leist

    def mammo_sicht(self, roh_leistungen, kuerzel):
        """kaiscribe-uebung-mamma-geruest-oeffnen-n1: Brustfall und das ANGEMELDETE Kürzel hat das Mammo-Gerüst (Schalter
        mammo_geruest, rg)? Dann gelten in „Nur Befund“ seine Schalter, nicht die des damaligen Arztes (wie geruest.py)."""
        if "normalgeruest" not in self.namen or not kuerzel:
            return False
        with self._eingesetzt():
            import cas_vorlagen as cv  # noqa: PLC0415
            import normalgeruest as ng  # noqa: PLC0415
            return bool(hasattr(ng, "mammo_an") and ng.mammo_an(kuerzel) and ng.mammo_auftrag(
                cv.CasHinweis([dict(x) for x in roh_leistungen or [] if isinstance(x, dict)], self.templates)))

    def ibl_aufbereiten(self, liste, leistungen):
        """kaiscribe-nachbefund-n1: IB-Lab-Bausteine befundeter Leistungen weg (wie Kanal.ibl_lesen der EXE)."""
        st = getattr(leistungen, "nachbefund", None)
        if liste is None or st is None:
            return liste
        with self._eingesetzt():
            import cas_auftrag as ca  # noqa: PLC0415
            return ca.ibl_aufbereiten(list(liste), st) if hasattr(ca, "ibl_aufbereiten") else liste

    def _misheard(self, text):
        return self.mh.apply(text, self.mh_regeln) if (self.mh is not None and self.mh_regeln and text) else text

    def _hint(self, text):
        if not text or self.mh is None or not self.mh_daten or not hasattr(self.mh, "hint_pruefzeilen"):
            return []
        return self.mh.hint_pruefzeilen(text, self.mh_daten)

    def kontext(self, leistungen, ibl_liste, llm, vorbefund=None, kuerzel=""):
        """pipeline.Kontext wie RaKScribe._pipeline_kontext(cas=_cas_hinweis_fuer_lauf(), ibl=_ibl_fuer_lauf())."""
        cas = None
        if leistungen:
            h = self.cv.CasHinweis(leistungen, self.templates)
            cas = h if (h or getattr(h, "dexa", None)) else None
        ik = None
        if ibl_liste and self.ibl is not None:
            bausteine = self.ibl.aus_liste([dict(x) for x in ibl_liste])
            if bausteine:
                # rh43-einspielen: wie RaKScribe._ibl_fuer_lauf – nur IblKontext.__bool__ (befundteil/ergebnis roh) entscheidet;
                # die strengere hat_inhalt-Auswahl ließ Übung ≠ EXE (Hüft-TEP + HIPPO „rechts“: Seiten-Beleg ging verloren)
                k = self.ibl.IblKontext(bausteine, cas_leistungen=list(leistungen or []))
                ik = k if k else None
        felder = dict(templates=self.templates, display_names=self.display, prompt=self.prompt, llm=llm,
                      misheard=self._misheard, hinweise=self.mh_hinweise, log=lambda *a, **k: None, cas=cas, ibl=ik)
        if "hint_pruefung" in getattr(self.pl.Kontext, "__dataclass_fields__", {}):
            felder["hint_pruefung"] = self._hint
        if "kuerzel" in getattr(self.pl.Kontext, "__dataclass_fields__", {}):   # nervensono-n1: Arzt-Schalter
            felder["kuerzel"] = str(kuerzel or "").strip().lower()
        # kaiscribe-vorbefund-datum-mammo-n1: Vorbefund wie die Brücke (Datum, Kürzel, Text) – nur Fassungen, die ihn kennen
        if "vorbefund" in getattr(self.pl.Kontext, "__dataclass_fields__", {}):
            vb = dict(vorbefund) if isinstance(vorbefund, dict) and str(vorbefund.get("text") or "").strip() else None
            if vb is not None and not vb.get("untersuchung"):
                vb["untersuchung"] = next((str(l.get("text") or "") for l in leistungen or []
                                           if vb.get("kurz") and l.get("kurz") == vb.get("kurz")), "")
            felder.update(vorbefund=vb, leistungen=list(leistungen or []),
                          vorbefund_mammo=str(kuerzel or "").strip().lower() != "kp")
        return self.pl.Kontext(**felder)

    def befund(self, diktat, leistungen=None, ibl_liste=None, antworten=None, vorbefund=None, kuerzel="", geruest=""):
        """Diktat → {fertig: False, prompts: [{id, prompt}], system} (Modell-Antworten fehlen) bzw.
        {fertig: True, report, hinweise, vorlagen, ohne_ki, fehler} (Ergebnis der EXE-Kette).
        geruest (kaiscribe-knie-ganzbein-n1): stand beim Diktat-Start das unberührte IB-Lab-Gerüst im Befundfeld
        (EXE-Modus GERUEST), gilt danach wie in RaKScribe.py: nicht diktierte Gerüst-Teile bleiben wörtlich
        (befundfeld.geruest_erhalten der Fassung, kaiscribe-schulter-ergebnis-n1) – ohne KI-Ausfall/Fehler."""
        antworten = antworten or {}
        offen = {}
        strip = getattr(self.gem, "strip_fences", lambda t: t)

        def llm(prompt):
            k = schluessel(prompt)
            if k in antworten:
                a = antworten[k]
                if isinstance(a, dict):        # Browser: KI auch im zweiten Versuch nicht verfügbar (ohne-gemini-n1)
                    raise self.la.OhneKi(str(a.get("ohne_ki") or "ki_fehler")[:40])
                return strip(str(a))
            if len(offen) < MAX_RUNDEN_PROMPTS:
                offen[k] = prompt
            raise Ausstehend()

        with self._eingesetzt():
            ctx = self.kontext(leistungen, ibl_liste, llm, vorbefund, kuerzel)
            try:
                erg = self.pl.befund_aus_diktat(diktat, ctx)
            except Ausstehend:
                erg = None
        if offen:
            return {"fertig": False, "prompts": [{"id": k, "prompt": p} for k, p in offen.items()],
                    "system": self.system}
        if erg is None:
            raise RuntimeError("Kette ohne Ergebnis")
        ohne_ki = getattr(erg, "ohne_ki", "") or ""
        normal = None
        if geruest and geruest.strip() and erg.report and not erg.fehler and not ohne_ki:
            normal = self._normal(leistungen, ibl_liste, vorbefund, kuerzel)
        if normal is None and geruest and geruest.strip():
            # §14 (besprochenes-bauen-n2): das Mammo-Gerüst gibt es nur in der Nur-Befund-Ansicht (EXE klassisch: nie im
            # Feld) → „Befund aus Text“ im klassischen Weg ersetzt es wie ohne Gerüst, statt es zu erhalten (Georg-Fall RH1)
            with self._eingesetzt():
                try:
                    import voruntersuchung as vu  # noqa: PLC0415
                    if hasattr(vu, "ist_vb_marke"):      # mammo-befundkonstanz-n1: das Gerüst zeigt die Zeile nicht mehr
                        import nur_befund as nb  # noqa: PLC0415
                        geruest = nb.mammo_marke_zurueck(geruest, vorbefund, leistungen, self.templates)
                    if hasattr(vu, "ist_geruest_pruefzeile") and any(vu.ist_geruest_pruefzeile(z) or getattr(vu, "ist_vb_marke", bool)(z)
                                                                     for z in geruest.split("\n")):
                        geruest = ""
                except ImportError:
                    pass
        if normal is not None:
            # kaiscribe-geruest-n2 = RaKScribe (Gerüst-Modus mit Normal-Gerüst): IB-Lab-Teile bleiben wörtlich (nur das
            # IB-Lab-Gerüst), nicht diktierte Normalteile nach „nicht diktiert“/„Rest unauffällig“, Ergebnis (b)
            ng, _g, ibl_geruest = normal
            with self._eingesetzt():
                kw = {"normal_intern": _g.intern} if "normal_intern" in ng.abschluss.__code__.co_varnames else {}
                if "kuerzel" in ng.abschluss.__code__.co_varnames:     # RH43: Ergebnis je Untersuchung (rg)
                    kw["kuerzel"] = str(kuerzel or "").strip().lower()
                erg.report, gh = ng.abschluss(getattr(erg, "teile_report", "") or erg.report, ibl_geruest, diktat, **kw)
            if gh:
                erg.cas_hinweise = list(erg.cas_hinweise or []) + list(gh)
        elif geruest and geruest.strip() and erg.report and not erg.fehler and not ohne_ki:
            with self._eingesetzt():
                try:
                    import befundfeld as bf  # noqa: PLC0415
                except ImportError:          # sehr alte Fassungen ohne Gerüst-Erhalt
                    bf = None
                if bf is not None and hasattr(bf, "geruest_erhalten"):
                    erg.report, gh = bf.geruest_erhalten(geruest, erg.report, diktat)
                    if gh:
                        erg.cas_hinweise = list(erg.cas_hinweise or []) + list(gh)
        return {"fertig": True, "report": erg.report or "", "hinweise": list(erg.cas_hinweise or []),
                "vorlagen": list(erg.vorlagen or []), "ohne_ki": getattr(erg, "ohne_ki", "") or "",
                "fehler": [str(x) for x in (erg.fehler or [])], "leer": bool(getattr(erg, "leer", False))}


    # ── kaiscribe-geruest-n2: Normal-Gerüst (Fassungen ab 3.35.12) – dieselben Funktionen wie die EXE ──
    def _normal(self, leistungen, ibl_liste=None, vorbefund=None, kuerzel="", nur_befund=False):
        """(normalgeruest, Geruest, IB-Lab-Gerüsttext) wie RaKScribe._normalgeruest_pruefen/_ibl_geruest_fuer_abschluss,
        None ohne Normal-Gerüst (alte Fassung, Mammo, keine Untersuchung). nur_befund=True (Nur-Befund-Ansicht des
        Kürzels): Mammo-Auftrag mit Gerüst, wenn die Fassung es kann und der Schalter mammo_geruest das Kürzel nennt (§14)."""
        if "normalgeruest" not in self.namen or not leistungen:
            return None
        with self._eingesetzt():
            import normalgeruest as ng  # noqa: PLC0415
            ctx = self.kontext(leistungen, ibl_liste, lambda _p: "", vorbefund, kuerzel)
            mammo = bool(nur_befund and hasattr(ng, "mammo_an") and ng.mammo_an(kuerzel))
            kw = {"mammo": True} if mammo else {}
            if ctx.cas is None or not ng.aktiv(ctx.cas, self.templates, **kw):
                return None
            bausteine = self.ibl.aus_liste([dict(x) for x in ibl_liste]) if (ibl_liste and self.ibl is not None) else []
            g = ng.geruest(list(leistungen), self.templates, ctx, bausteine if ctx.ibl is not None else None, **kw)
            if g is None:
                return None
            ibl_text = ""
            if bausteine and self.ibl is not None:
                e = self.ibl.geruest(bausteine, list(leistungen), self.templates)
                if e is not None:
                    ibl_text = self.ibl.anmerkung_absetzen(e.report) if hasattr(self.ibl, "anmerkung_absetzen") else e.report
        return ng, g, ibl_text

    def geruest_live(self, diktat, leistungen=None, ibl_liste=None, vorbefund=None, kuerzel=""):
        """Browser-Ansicht wie RaKScribe._grau_markieren/_live_rechts: ohne Diktat das Gerüst mit Grau-Stellen, mit Diktat
        normalgeruest.live_stand (betroffener Abschnitt geändert, Diktiertes farbig, Rest grau). Kein Modell.
        → {text, grau: [[a, e]], diktiert: [[a, e]], hinweise, befehl} oder None (kein Normal-Gerüst)."""
        n = self._normal(leistungen, ibl_liste, vorbefund, kuerzel)
        if n is None:
            return None
        ng, g, _i = n
        with self._eingesetzt():
            if not (diktat or "").strip():
                text, diktiert, hinweise, befehl = g.text, [], list(g.hinweise), ""
                grau = ng.graue_stellen(text, ng.normal_saetze(self.templates, g.intern))
            else:
                ctx = self.kontext(leistungen, ibl_liste, lambda _p: "", vorbefund, kuerzel)
                ibl_saetze = [z for zs in (g.ibl.eingesetzt.values() if g.ibl is not None else []) for z in zs]
                kw = {"kuerzel": str(kuerzel or "").strip().lower()} \
                    if "kuerzel" in ng.live_stand.__code__.co_varnames else {}   # RH43: rg je Untersuchung
                lv = ng.live_stand(g.intern, diktat, self.templates, ctx.cas, ibl_saetze, **kw)
                text, grau, diktiert, befehl = lv.text, list(lv.grau), list(lv.diktiert), lv.befehl
                hinweise = list(g.hinweise) + [h for h in lv.hinweise if h not in g.hinweise]
        return {"text": text, "grau": [list(x) for x in grau], "diktiert": [list(x) for x in diktiert],
                "hinweise": hinweise, "befehl": befehl}


def _texte_vorarbeit(nb, ereignisse, leistungen, senf):
    """Vorarbeit mit den bestätigten Texten (Module der Fassung sind eingesetzt) → (Ereignisse, Ansage-Hinweise)."""
    import befund_texte as bt  # noqa: PLC0415
    if hasattr(nb, "texte_vorarbeit"):       # ab kaiscribe-ganzes-diktat-ordi-n1: dieselbe Funktion wie die EXE
        return nb.texte_vorarbeit(ereignisse, leistungen, senf)
    lt, ansage_h = " ".join(str((x or {}).get("text") or "") for x in leistungen or []), []
    if hasattr(nb, "ansagen"):         # senf-ansage-prueffaelle-n1: „Standardbeschreibung übernehmen“, „… weglassen“
        ereignisse, ansage_h = nb.ansagen(ereignisse, lt, senf, list(leistungen or []))
    ereignisse = bt.befehl_ausfuehren(ereignisse, lt)
    if hasattr(bt, "auflisten"):       # wortlaut-zusammenfassen-n1: mehrere Diagnosen in einem Satz einzeln
        import satz_bibliothek as sb  # noqa: PLC0415
        import normalgeruest as ng  # noqa: PLC0415
        tx = "Thorax in 2 Ebenen" if re.search("thorax", lt, re.I) else ""
        ereignisse = bt.auflisten(ereignisse, lt, lambda x: sb.klassifikation(x, lt) or tx and (
            sb.klassifikation(x, tx) or ng.emphysem_wortlaut(x, tx) and {"id": "emphysem"}))
    return ereignisse, ansage_h


def _nb_fassung(self, ereignisse, leistungen=None, ibl_liste=None, vorbefund=None, kuerzel="", basis="", ziel=None,
                senf=None, antworten=None, uebung=False, texte=None, alter=None, geschlecht=None, birads=None, bestand=None):
    """kaiscribe-grundgeruest-bau-a (Georg 12.12.2026): „Nur Befund“ wie die EXE – Befund rechts = nur_befund.rendern
    (Gerüst beim Öffnen bzw. basis = von Hand geänderter Stand + Ereignisse). Kein Modell, 0 $.
    → {text, intern, diktiert, grau, gekoppelt, rot, hinweise, notizen, meldungen, ziel, fertig, …} oder None."""
    if "nur_befund" not in self.namen:
        return None
    # kaiscribe-handsatz-wortlaut-n1 (#969): Liste der von Hand eingefügten Sätze – kein Diktat-Ereignis, die Kette bekommt sie extra
    hand_s = [str(x) for e in ereignisse or [] if (e or {}).get("art") == "handsatz" for x in e.get("saetze") or []]
    ereignisse = [e for e in ereignisse or [] if (e or {}).get("art") != "handsatz"]
    with self._eingesetzt():
        import nur_befund as nb  # noqa: PLC0415
        if hasattr(nb, "HANDSAETZE"):
            nb.HANDSAETZE.set(tuple(hand_s) if uebung else ())
    if bestand and "nachdiktat" in self.namen:      # kaiscribe-nachdiktat-vidierliste-n1: Fall kommt aus der Vidierliste
        with self._eingesetzt():
            import cas_auftrag as ca  # noqa: PLC0415
            leistungen, b = ca.mit_bestand(leistungen, bestand, kuerzel, uebung or False)
        if b is not None:
            return _nd_fassung(self, ereignisse, leistungen, b, bestand.get("ibl", ibl_liste), ibl_liste, vorbefund, kuerzel, basis,
                               ziel, senf, antworten, uebung, texte, alter, geschlecht)
    n = self._normal(leistungen, ibl_liste, vorbefund, kuerzel, nur_befund=True)
    ansage_h = []
    with self._eingesetzt():
        import nur_befund as nb  # noqa: PLC0415
        if "befund_texte" in self.namen:   # wortlaut-alle-befunde-n1: bestätigte Texte + sofort gelernte Hörfehler (nur Übung)
            import befund_texte as bt  # noqa: PLC0415
            bt.QUELLE.set(texte or None)
            if texte:
                ereignisse, ansage_h = _texte_vorarbeit(nb, ereignisse, leistungen, senf)
        ctx = self.kontext(leistungen, ibl_liste, lambda _p: "", vorbefund, kuerzel) if leistungen else None
        if hasattr(nb, "GERUEST"):    # zusatzdiktat-n1: „Das Knie noch einmal“ nach einer Handänderung braucht das leere Gerüst
            nb.GERUEST.set(n[1].intern if n is not None else "")
            basis = nb.ohne_punktrest(basis) if uebung and basis.strip() else basis
            nb.HANDTEXT.set(basis if basis.strip() else "")
        if basis.strip():
            intern, ibl_saetze = nb.intern_aus_text(basis), []
        elif n is not None:
            _ng, g, _i = n
            intern = g.intern
            ibl_saetze = [z for zs in (g.ibl.eingesetzt.values() if g.ibl is not None else []) for z in zs]
        elif any(str((e or {}).get("text") or "").strip() for e in ereignisse or []) and leistungen:
            # kaiscribe-rh76-n1 Nachtrag 9/10 (Georg 19.12.): Leistung ohne Vorlage (z. B. 24/30) – das Diktat darf
            # nie verschwinden → leeres Gerüst, nur_befund übernimmt es als „Nur Text“
            intern, ibl_saetze = "", []
        else:
            return None
        kw = {}
        if "senf" in nb.rendern.__code__.co_varnames:   # Teil B (grundgeruest-bau-b): Senf §8, Vorbefund §9 (ältere Fassung ohne)
            kw = {"senf": senf, "vorbefund": vorbefund, "leistungen": list(leistungen or [])}
        if antworten is not None and "antworten" in nb.fall_rendern.__code__.co_varnames:
            kw["antworten"] = antworten   # diagnose-beschreibung-n1: KI-Beschreibung (ältere Fassungen ohne)
        if "kuerzel" in nb.fall_rendern.__code__.co_varnames:   # nervensono-n1: Arzt-Schalter (ältere Fassungen ohne)
            kw["kuerzel"] = str(kuerzel or "").strip().lower()
        if alter is not None and "alter" in nb.fall_rendern.__code__.co_varnames:   # klassifikation-erkennen-n1: Meyerding aus mm ab 18
            kw["alter"] = alter
        if geschlecht and "geschlecht" in nb.fall_rendern.__code__.co_varnames:
            kw["geschlecht"] = geschlecht
        if birads and "birads" in nb.fall_rendern.__code__.co_varnames:   # birads-auswahl-n1: Merkmal-Datei des Übungsservers
            kw["birads"] = birads
        if basis.strip() and "hand" in nb.fall_rendern.__code__.co_varnames:   # Vorschlagszeile nach einer Handänderung
            kw["hand"] = True
        gd = getattr(nb, "gd", None)
        if gd is not None:        # kaiscribe-ganzes-diktat-n1: Schalter je Ort und angemeldetem Kürzel (Übung und Ordi: rg, sonst aus)
            gd.UEBUNG.set(uebung or False)
            # kaiscribe-gross-schnell-n1: diktiert Georg den Fall eines anderen Arztes (RH23/RH11 = kp-Fälle), gelten beim
            # Einarbeiten SEINE Schalter (Ansagen teilen, Hörfehler, …) – nur für Kürzel mit ganzem Diktat (rg; kp unverändert)
            if "kuerzel" in kw and isinstance(uebung, str) and uebung and gd.an("", uebung):
                kw["kuerzel"] = uebung.strip().lower()
        if hasattr(nb, "fall_rendern"):   # kaiscribe-nur-befund-exe-n1: derselbe Aufruf wie die EXE (nb_sitzung)
            st = nb.fall_rendern(intern, ereignisse or [], self.templates, ctx.cas if ctx is not None else None,
                                 ibl_saetze, ziel_start=ziel, **kw)
        else:
            st = nb.rendern(intern, ereignisse or [], self.templates, ctx.cas if ctx is not None else None, ibl_saetze,
                            ziel_start=ziel, **kw)
    d = st.als_dict()
    if uebung and hasattr(nb, "handsatz_an"):     # Browser schickt von Hand eingefügte Sätze nur, wenn die Fassung sie kennt
        with self._eingesetzt():
            if nb.handsatz_an(kw.get("kuerzel")):
                d["handsatz"] = True
    if ansage_h:                          # Prüfhinweis zur Ansage: neben dem Befund, nie darin
        d["hinweise"] = list(d.get("hinweise") or []) + [h for h in ansage_h if h not in (d.get("hinweise") or [])]
    return d


Fassung.nur_befund = _nb_fassung


def _hermes(self, fn, kuerzel):
    """kaiscribe-notiz-hermes-n1: fn(notiz_hermes der Fassung), wenn sie das Modul hat und der Schalter für das angemeldete Kürzel
    an ist – sonst None (Diktat wie bisher)."""
    if "notiz_hermes" not in self.namen or not kuerzel:
        return None
    with self._eingesetzt():
        import notiz_hermes as nh  # noqa: PLC0415
        return fn(nh) if nh.an(kuerzel, uebung=kuerzel) else None


Fassung.hermes = _hermes


def _mammo_anzeige(self, text, kuerzel):
    """kaiscribe-mammo-befundkonstanz-n1: früher abgegebener Text ohne die Zeile „Vorbefund vom … übernommen“ (nur Anzeige)."""
    if not text or "nur_befund" not in self.namen:
        return text
    with self._eingesetzt():
        import nur_befund as nb  # noqa: PLC0415
        return nb.mammo_anzeige(text, kuerzel, uebung=kuerzel) if kuerzel and hasattr(nb, "mammo_anzeige") else text


Fassung.mammo_anzeige = _mammo_anzeige


def _brust_geruest(self, text, leistungen, kuerzel):
    """kaiscribe-brust-regeln-0101-n1: Grundgerüst der Brust mit Titelzusatz (Screening/kurativ), wie es die Nur-Befund-Sitzung der
    EXE beim Öffnen zeigt (nur_befund.fall_rendern → brust_regeln.geruest_abschnitt)."""
    if not text or "brust_regeln" not in self.namen:
        return text
    with self._eingesetzt():
        import brust_regeln as bre  # noqa: PLC0415
        import nur_befund as nb  # noqa: PLC0415
        return bre.geruest_abschnitt(text, leistungen) if kuerzel and nb.funktion_an("brust_regeln", kuerzel, kuerzel) else text


Fassung.brust_geruest = _brust_geruest


def _nd_fassung(self, ereignisse, leistungen, b, ibl_alle, ibl_liste, vorbefund, kuerzel, basis, ziel, senf, antworten, uebung,
                texte, alter, geschlecht):
    """kaiscribe-nachdiktat-vidierliste-n1 (Georg 29.12.2026): bestehender Befund wie die EXE (nb_sitzung.Sitzung mit bestand
    → nachdiktat.rendern) – dieselben Gerüste, dieselbe Rechnung. b = cas_auftrag.mit_bestand."""
    kz = str(kuerzel or "").strip().lower()
    ansage_h = []

    def grund(leist, ibl):
        n = self._normal(leist, ibl, vorbefund, kuerzel, nur_befund=True)
        g = n[1] if n is not None else None
        with self._eingesetzt():
            ctx = self.kontext(leist, ibl, lambda _p: "", vorbefund, kuerzel)
        return {"intern": g.intern if g is not None else "", "cas": ctx.cas, "leistungen": list(leist),
                "ibl_saetze": [z for zs in (g.ibl.eingesetzt.values() if g is not None and g.ibl is not None else []) for z in zs]}
    neu = grund(b["alle"], ibl_alle)
    offen = grund(leistungen, ibl_liste) if b.get("offen") else None
    with self._eingesetzt():
        import nachdiktat as nd  # noqa: PLC0415
        import nur_befund as nb  # noqa: PLC0415
        if "befund_texte" in self.namen:
            import befund_texte as bt  # noqa: PLC0415
            bt.QUELLE.set(texte or None)

        def vorbereiten(ev):
            if not texte:
                return ev
            ev, h = _texte_vorarbeit(nb, ev, b["alle"], senf)
            ansage_h.extend(x for x in h if x not in ansage_h)
            return ev
        gd = getattr(nb, "gd", None)
        if gd is not None:
            gd.UEBUNG.set(uebung or False)
            if isinstance(uebung, str) and uebung and gd.an("", uebung):
                kz = uebung.strip().lower()
        st = nd.rendern(b, ereignisse or [], self.templates, basis=basis, kuerzel=kz, offen=offen, neu=neu, vorbereiten=vorbereiten,
                        ziel_start=ziel, senf=senf, vorbefund=vorbefund, antworten=antworten, alter=alter, geschlecht=geschlecht)
    d = st.als_dict()
    if ansage_h:
        d["hinweise"] = list(d.get("hinweise") or []) + [h for h in ansage_h if h not in (d.get("hinweise") or [])]
    return d


def _nd_eol(self, info, feld):
    """Was schickt EOL (nachdiktat.eol der Fassung)? – wie RaKScribe._nd_eol."""
    with self._eingesetzt():
        import nachdiktat as nd  # noqa: PLC0415
        return nd.eol(info, feld)


def _nd_an(self, kuerzel):
    """Nachdiktat für dieses angemeldete Kürzel eingeschaltet? (ältere Fassung ohne Modul: nein)"""
    if "nachdiktat" not in self.namen:
        return False
    with self._eingesetzt():
        import nachdiktat as nd  # noqa: PLC0415
        return nd.an(kuerzel, kuerzel)


Fassung.nachdiktat_eol = _nd_eol
Fassung.nachdiktat_an = _nd_an


def _ws_abgabe(self, befund, kuerzel):
    """kaiscribe-widerspruchssperre-n1: letzte Prüfung beim Abgeben → Prüfzeilen für den Schreibraum (ältere Fassungen: [])."""
    if "widerspruchssperre" not in self.namen:
        return []
    with self._eingesetzt():
        import nur_befund as nb  # noqa: PLC0415
        import widerspruchssperre as ws  # noqa: PLC0415
        return ws.abgabe_pruefen(nb.intern_aus_text(befund), nb.gd._teile) if ws.an(kuerzel) else []


Fassung.widerspruch_abgabe = _ws_abgabe


def _sp_modul(self):
    """kaiscribe-grundgeruest-bau-c (§12 Schreibarbeitsplatz): schreibplatz.py DER Fassung (wie nur_befund), ältere
    Fassungen ohne das Modul → die aus diesem Repo (reine Anzeige-Logik, ändert keinen Befund)."""
    if "schreibplatz" in self.namen:
        with self._eingesetzt():
            import schreibplatz as sp  # noqa: PLC0415
        return sp
    hier = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "source_code")
    eigen = fassung(hier) if os.path.isfile(os.path.join(hier, "pipeline.py")) else None
    if eigen is None or "schreibplatz" not in eigen.namen:
        return None
    with eigen._eingesetzt():
        import schreibplatz as sp  # noqa: PLC0415
    return sp


Fassung.schreibplatz = _sp_modul


def fassung(quelle):
    """Fassung je Ordner einmal laden (danach aus dem Speicher). Neu eingespielter Ordner → neu laden."""
    quelle = os.path.abspath(quelle)
    try:
        stand = os.path.getmtime(os.path.join(quelle, "pipeline.py"))
    except OSError as e:
        raise FileNotFoundError(quelle) from e
    with _SPERRE:
        alt = _FASSUNGEN.get(quelle)
        if alt is None or alt[0] != stand:
            _FASSUNGEN[quelle] = (stand, Fassung(quelle))
        return _FASSUNGEN[quelle][1]
