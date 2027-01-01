r"""KaiScribe-Übung: Gerüst wie in der Ordi (kaiscribe-uebung-ordi-setting-n1, Georg 08.12.2026) – Automaten-VM.

Georg: „Die Fälle sollen genauso aufbereitet sein wie wir sie in der Ordination bekommen. Z. B. ein Becken – dann müssen
im Befund die relevanten Winkel stehen … Das Setting muss gleich sein wie in der Arbeit.“

Je Übungsfall rechnet dieses Skript den Befund-Vorschlag, den der Arzt am Diktier-PC beim Öffnen sieht – mit DENSELBEN
Funktionen wie die Live-EXE (source_code der gewählten KaiScribe-Version, kein Nachbau):
  - Ansicht je Kürzel nach config.ini (KOMPAKT, Standard kp): kompakt.ansicht
  - Kompakt (kp): kompakt.vorschlag – Senf-Basis, Normalgerüst je CAS-Leistung (Titel je Untersuchung), IB-Lab-Kette
    (HIPPO/LAMA/FROG/SQUIRREL/PANDA … nach dem Regel-Register, nur Auffälliges), Rho-Regel, Vorbefund-Vergleich,
    Mammo-Vorbefund-Übernahme, ⚠-Prüfzeilen – ohne Modell
  - Vollansicht (rg): ibl_bausteine.geruest + anmerkung_absetzen (IB-Lab-Gerüst vor dem ersten Wort), Senf-Feld nur für
    Kürzel in SENF_ANZEIGE (senf_anzeige.anzeige)
  - IB-Lab-Daten: Abholer-Ablage X:\IBL-Vorbefunde\<AccNo>_<modul>.json (sm_einfuegen.ibl_bausteine_lesen), der Vorbefund
    NEU gerechnet mit den aktuellen Regeln des Abholers auf der VM (ris-mods ibl/vorbefund.erstelle_vorbefund aus den
    gespeicherten SR-Eingaben, nur im Speicher – die Ablage bleibt unberührt). Geht das nicht, gilt die Datei; ein
    Altfall vor Regeländerung bringt dann wie live nichts in den Befund.
Vara-Ergebnisse kommen nie in die Übung (Zeilen mit „Vara“ fallen weg). Alles wird wie Vorbefund/Senf maskiert
(uebung_kern.anzeige_maske + Restprüfung; unsicher → ausgeblendet).

Eingabe (bleibt auf der VM): <basis>\daten\<tag>\roh.json (spiegel.py; Leistungen im Brücken-Format, Senf-Ablage, Nummer,
Namen/Geburtsdatum nur für die Maske). Ausgabe: <basis>\daten\<tag>\geruest\<version>.json (bzw. prog.json) – je Fall
und Kürzel {ansicht, text, senf, ibl, hinweise}. Konsole: nur Zähler.

  py -3.12 -X utf8 geruest.py --tag 20261204 [--basis C:\RaK\kaiscribe_uebung] [--quelle <source_code-Ordner>]
                              [--version 3.35.2] [--config X:\KaiScribe\config.ini] [--ablage X:\IBL-Vorbefunde]
"""
from __future__ import annotations

import argparse
import datetime as dt
import io
import json
import os
import re
import sys
from decimal import Decimal

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import uebung_kern as K  # noqa: E402

KS_STANDARD = os.path.join(HIER, "ks")                 # source_code + Daten der eingespielten Fassung (vm_uebung paket)
IBL_PROG = [r"C:\RaK\ibl\prog\ibl"]                   # Abholer auf der VM (ris-mods ibl, abholer_vm.py)
IBL_ABLAGE = r"X:\IBL-Vorbefunde"
CONFIG_KANDIDATEN = [r"X:\KaiScribe\config.ini", r"X:\RaKScribe\config.ini"]
VARA = re.compile(r"(?<!coxa )(?<!coxa-)(?<!tibia )(?<!tibia-)\bvara\b", re.I)   # Mammo-KI „Vara“, NICHT der Fachbegriff „Coxa vara“/„Tibia vara“ (n2-übung 17.12.2026: RH102 14.12. Ergebnis „Coxa vara links.“ fehlte in der Übung)
_IBL_DATEI = re.compile(r"^(\d{12})_([a-z0-9]+)\.json$", re.I)
_ABHOLER_VERSION = re.compile(r'^VERSION\s*=\s*"(\d+\.\d+\.\d+)"', re.M)


def ohne_vara(text):
    """Vara-Ergebnisse nie in der Übung: jede Zeile mit „Vara“ fällt weg (auch ⚠-Prüfzeilen des Abgleichs)."""
    if not text:
        return text
    return "\n".join(z for z in str(text).split("\n") if not VARA.search(z)).strip("\n")


def senf_ohne_vara(d):
    """Senf-Ablage ohne Vara-Zeilen/-Abgleich (Kopie) – damit auch kein Gerüst-Teil auf Vara beruht."""
    if not isinstance(d, dict):
        return d
    d = json.loads(json.dumps(d))
    d["zeilen"] = [z for z in d.get("zeilen") or [] if not VARA.search(str(z))]
    for e in d.get("eintraege") or []:
        if not isinstance(e, dict):
            continue
        e["zeilen"] = [z for z in e.get("zeilen") or [] if not VARA.search(str(z))]
        if isinstance(e.get("abgleich"), list):
            e["abgleich"] = [a for a in e["abgleich"] if not VARA.search(json.dumps(a, ensure_ascii=False))]
    return d


# ───────────────────────────── IB Lab: Ablage lesen, mit aktuellen Regeln neu rechnen ─────────────────────────────
class Neurechner:
    """ris-mods ibl/vorbefund.erstelle_vorbefund aus den SR-Eingaben der Ablage-Datei (nur im Speicher). Ohne Abholer
    auf dem Rechner (Mac-Tests) → aus; dann gilt die Datei wie gespeichert."""

    def __init__(self, ordner=None):
        self.fn, self.programm, self.ok, self.fehler = None, "", 0, 0
        for o in ([ordner] if ordner else IBL_PROG):
            if o and os.path.isfile(os.path.join(o, "vorbefund.py")):
                try:
                    sys.path.insert(0, o)
                    import vorbefund as vb  # noqa: PLC0415
                    with open(os.path.join(o, "abholer.py"), encoding="utf-8") as f:
                        m = _ABHOLER_VERSION.search(f.read())
                    self.fn = vb.erstelle_vorbefund
                    self.programm = f"ibl-abholer {m.group(1)}" if m else ""
                except Exception:   # noqa: BLE001 – ohne Abholer: Datei wie gespeichert
                    self.fn = None
                break

    def neu(self, d):
        """Ablage-dict → dict mit neu gerechnetem „vorbefund“ + „programm“ (aktueller Abholer) oder unverändert."""
        if self.fn is None or not self.programm or not isinstance(d, dict):
            return d
        try:
            eingaben = [e for q in d.get("quellen") or [] for e in (q.get("eingaben") or [])]
            if not eingaben:
                return d
            v = self.fn(eingaben, None, None, d.get("kontext") or None, None)
            if not isinstance(v, dict):
                return d
            self.ok += 1
            return dict(d, vorbefund=v, programm=self.programm, neu_gerechnet=True)
        except Exception:   # noqa: BLE001 – ein kaputter Baustein darf den Tag nicht kippen
            self.fehler += 1
            return d


def _json_text(o):
    if isinstance(o, Decimal):
        return float(o)
    raise TypeError(type(o).__name__)


def ibl_liste(sm, ablage, nr, rechner, listdir=os.listdir):
    """Bausteine zur Diktatnummer im Brücken-Format (sm_einfuegen.ibl_bausteine_lesen), Vorbefund neu gerechnet."""
    def oeffnen(pfad, *_a, **_k):
        with open(pfad, encoding="utf-8-sig") as f:
            d = json.load(f, parse_float=Decimal)
        return io.StringIO(json.dumps(rechner.neu(d), default=_json_text, ensure_ascii=False))
    try:
        return sm.ibl_bausteine_lesen(ablage, nr, listdir=listdir, oeffnen=oeffnen)
    except Exception:   # noqa: BLE001
        return []


# ───────────────────────────── KaiScribe-Code der gewählten Fassung ─────────────────────────────
class Ks:
    """Module + Vorlagen + config.ini einer KaiScribe-Fassung (ein Prozess = eine Fassung)."""

    def __init__(self, quelle, config=None):
        if not os.path.isfile(os.path.join(quelle, "kompakt.py")):
            raise SystemExit("GERUEST FEHLER Quelle ohne kompakt.py: " + quelle)
        sys.path.insert(0, quelle)
        import cas_vorlagen as cv  # noqa: PLC0415
        import config as cfg_mod  # noqa: PLC0415
        import ibl_bausteine as ibl  # noqa: PLC0415
        import kompakt as kp  # noqa: PLC0415
        import pipeline as pl  # noqa: PLC0415
        import senf_anzeige as senf  # noqa: PLC0415
        import sm_einfuegen as sm  # noqa: PLC0415
        self.cv, self.ibl, self.kp, self.pl, self.senf, self.sm = cv, ibl, kp, pl, senf, sm
        try:     # kaiscribe-geruest-n2: Fassungen ab 3.35.12 – Normal-Gerüst aller Untersuchungen beim Öffnen (Vollansicht)
            import normalgeruest as ng  # noqa: PLC0415
        except ImportError:
            ng = None
        self.ng = ng
        tp = next((p for p in (os.path.join(quelle, "templates.json"), os.path.join(os.path.dirname(quelle), "templates.json"))
                   if os.path.isfile(p)), None)
        with open(tp, encoding="utf-8") as f:
            self.templates = json.load(f)
        self.display = [v.get("display_name", "") for v in self.templates.values()]
        kand = ([config] if config else []) + CONFIG_KANDIDATEN + [os.path.join(quelle, "config.ini"),
                                                                  os.path.join(os.path.dirname(quelle), "config.ini")]
        self.config_pfad = next((p for p in kand if p and os.path.isfile(p)), None)
        try:
            self.cfg = cfg_mod.load_config(self.config_pfad) if self.config_pfad else cfg_mod.Config()
        except Exception:   # noqa: BLE001 – kaputte config.ini: Standardwerte (kp = Kompakt/Senf) wie die EXE-Vorgabe
            self.cfg = cfg_mod.Config()
        if isinstance(self.cfg, tuple):                 # ältere Fassungen: (cfg, warnungen)
            self.cfg = self.cfg[0]
        import cas_auftrag as ca  # noqa: PLC0415
        self.ca = ca
        try:     # kaiscribe-nachbefund-n1: Schalter NACHBEFUND der config.ini wie die EXE (init_runtime)
            import nachbefund as nbf  # noqa: PLC0415
            nbf.AN = getattr(self.cfg, "nachbefund", nbf.AN)
        except ImportError:
            pass

    def leistungen(self, roh, kuerzel=None):
        """kaiscribe-nachbefund-n1: Leistungen wie die EXE nach der Brücken-Datei (nur offene, .nachbefund); ältere
        Fassungen ohne leistungen_aufbereiten: alle."""
        leist = [dict(x) for x in roh.get("leistungen") or [] if isinstance(x, dict)]
        if hasattr(self.ca, "leistungen_aufbereiten"):
            if "kuerzel" in self.ca.leistungen_aufbereiten.__code__.co_varnames:   # Schalter je Kürzel (rg an, kp aus)
                return self.ca.leistungen_aufbereiten(leist, roh.get("befundstand"), kuerzel=kuerzel)
            return self.ca.leistungen_aufbereiten(leist, roh.get("befundstand"))
        return leist

    def ansicht(self, kuerzel):
        return self.kp.ansicht(kuerzel, getattr(self.cfg, "kompakt", ["kp"]))

    def normal_an(self, kuerzel):
        """RaKScribe._normalgeruest_an: GERUEST_AUS = alle bzw. Kürzel → aus."""
        aus = getattr(self.cfg, "geruest_aus", []) or []
        return self.ng is not None and "*" not in aus and str(kuerzel or "").strip().lower() not in aus

    def senf_aktiv(self, kuerzel):
        return self.senf.aktiv(kuerzel, getattr(self.cfg, "senf_anzeige", ["kp"]))

    def mammo_an(self, kuerzel):
        """§14 = RaKScribe._normalgeruest_pruefen: Mammo-Gerüst nur mit Nur-Befund-Ansicht (config NUR_BEFUND, Standard
        rg) UND Schalter mammo_geruest der Fassung (ältere Fassungen ohne → aus)."""
        if self.ng is None or not hasattr(self.ng, "mammo_an") or not self.ng.mammo_an(kuerzel):
            return False
        try:
            import nur_befund as nbm  # noqa: PLC0415 (Fassung liegt schon im sys.path)
            return bool(nbm.aktiv(kuerzel, getattr(self.cfg, "nur_befund", None)))
        except Exception:   # noqa: BLE001
            return False

    def kontext(self, leistungen, bausteine, kuerzel=""):
        cas = None
        if leistungen:
            h = self.cv.CasHinweis(leistungen, self.templates)
            cas = h if (h or getattr(h, "dexa", None)) else None
        ik = self.ibl.IblKontext(bausteine, cas_leistungen=list(leistungen or [])) if bausteine else None
        kw = {"kuerzel": str(kuerzel or "").strip().lower()} \
            if "kuerzel" in getattr(self.pl.Kontext, "__dataclass_fields__", {}) else {}   # nervensono-n1: Arzt-Schalter
        return self.pl.Kontext(templates=self.templates, display_names=self.display, prompt="", llm=lambda _p: "",
                               log=lambda *a: None, cas=cas, ibl=ik if ik else None, **kw)

    def sperre(self, g, text, k):
        """Widerspruchssperre wie in „Nur Befund“ (rg), sonst hält der Browser das Gerüst für von Hand geändert."""
        try:
            import nur_befund as nbm  # noqa: PLC0415 (Fassung liegt schon im sys.path)
            if not hasattr(nbm, "geruest_sperre") or not nbm.aktiv(k, getattr(self.cfg, "nur_befund", None)):
                return text
            return nbm.geruest_sperre(g.intern, self.templates, k) or text
        except Exception:   # noqa: BLE001
            return text

    def fall(self, roh, kuerzel_liste, ablage, rechner):
        """roh (spiegel roh.json) → {kürzel: {ansicht, text, senf, ibl, hinweise}} (unmaskiert) + IB-Lab-Zähler."""
        senf_d = senf_ohne_vara(roh.get("senf")) if isinstance(roh.get("senf"), dict) else None
        fertig = senf_d if (senf_d and str(senf_d.get("status") or "").strip().lower() == "fertig") else None
        # roh["ibl_liste"]: Bausteine schon im Brücken-Format (Soll-Fälle/Gate) – der Spiegel schreibt das Feld nie
        liste = [dict(x) for x in roh["ibl_liste"]] if isinstance(roh.get("ibl_liste"), list) else \
            ibl_liste(self.sm, ablage, str(roh.get("nr") or ""), rechner)
        for d in liste:                                  # KOALA < 18 u. a.: Alter wie die Brücke
            if roh.get("alter") is not None and "alter" not in d:
                d["alter"] = roh.get("alter")
        self.letzte_ibl = liste                          # cas-leistungen-n1: für kette.json (Befund-Kette im Dienst)
        bausteine = self.ibl.aus_liste(liste)
        mit_inhalt = [b for b in bausteine if self.ibl.hat_inhalt(b)]
        ibl_info = {"band": self.ibl.band_text(bausteine) if bausteine else "",
                    "hinweise": list(self.ibl.anzeige_hinweise(bausteine)) if bausteine else [],
                    "module": [b.label for b in bausteine]}
        aus = {}
        for k in kuerzel_liste:
            a = self.ansicht(k)
            # kaiscribe-nachbefund-n1: je Kürzel wie die EXE (Auftrag des Befunders) – nur offene Leistungen, IB Lab
            # befundeter Leistungen weg (Kanal.ibl_lesen); Schalter aus / kein Befundstand → wie bisher
            leist = self.leistungen(roh, k)
            liste_k, bausteine_k = liste, bausteine
            st_k = getattr(leist, "nachbefund", None)
            if st_k is not None and st_k.aktiv and hasattr(self.ca, "ibl_aufbereiten"):
                liste_k = self.ca.ibl_aufbereiten(liste, st_k)
                bausteine_k = self.ibl.aus_liste(liste_k)
            mit_inhalt_k = [b for b in bausteine_k if self.ibl.hat_inhalt(b)]
            text, senf_text, hinweise, normal = "", None, [], False
            if a == self.kp.KOMPAKT:
                try:
                    kw = ({"ibl_roh": [dict(x) for x in liste_k or []]}          # ibl-auffaellig-n1 (KOALA roh)
                          if "ibl_roh" in self.kp.vorschlag.__code__.co_varnames else {})
                    v = self.kp.vorschlag(leist, self.templates, senf=fertig, ctx=self.kontext(leist, bausteine_k, k),
                                          ibl_bausteine=bausteine_k, **kw)
                    text, hinweise = v.text or "", list(v.hinweise or []) + list(getattr(v, "senf_hinweise", []) or [])  # lws-becken-n1
                except Exception as ex:   # noqa: BLE001
                    hinweise = [f"Gerüst nicht gebaut ({type(ex).__name__})"]
            else:
                g, kw = None, {}
                if self.normal_an(k):      # kaiscribe-geruest-n2 = RaKScribe._normalgeruest_pruefen (vor dem IB-Lab-Gerüst)
                    try:
                        ctx = self.kontext(leist, bausteine_k, k)   # = _ibl_fuer_lauf (IblKontext nur mit Inhalt)
                        kw = {}
                        if self.mammo_an(k):  # §14 (besprochenes-bauen-n2): Mammo im Nur-Befund-Gerüst wie die EXE
                            kw = {"mammo": True}
                            vb = roh.get("vorbefund_haus")
                            if hasattr(ctx, "vorbefund"):
                                ctx.vorbefund = dict(vb) if isinstance(vb, dict) and str(vb.get("text") or "").strip() else None
                                ctx.leistungen = [dict(x) for x in roh.get("leistungen") or [] if isinstance(x, dict)]
                        g = self.ng.geruest(leist, self.templates, ctx, bausteine_k if ctx.ibl is not None else None, **kw)
                    except Exception as ex:   # noqa: BLE001
                        hinweise = [f"Gerüst nicht gebaut ({type(ex).__name__})"]
                if g is not None:
                    text, hinweise, normal = g.text, list(g.hinweise), True
                    text = self.sperre(g, text, k)
                    if kw.get("mammo") and fertig:   # §14: Vorschlag auffällig → kein Vorbefund schon beim Öffnen (= EXE-Sitzung
                        try:                          # nur_befund._rendern; Browser übernimmt den Stand nur bei gleichem Text)
                            import nur_befund as nbm  # noqa: PLC0415
                            text = nbm.mammo_sperre_anwenden(text, fertig)
                        except Exception:   # noqa: BLE001
                            pass
                    if kw.get("mammo"):              # kaiscribe-mammo-befundkonstanz-n1: wie /api/nurbefund ohne die Prüfzeile
                        import nur_befund as nbm  # noqa: PLC0415
                        text = nbm.mammo_anzeige(text, k, uebung=True) if hasattr(nbm, "mammo_anzeige") else text
                        try:                         # kaiscribe-brust-regeln-0101-n1: „… – Screening“ / „…, kurativ“
                            import brust_regeln as bre  # noqa: PLC0415
                            text = bre.geruest_abschnitt(text, ctx.leistungen or leist) if nbm.funktion_an("brust_regeln", k, True) else text
                        except (ImportError, AttributeError):   # ältere Fassung
                            pass
                    try:                             # kaiscribe-rho-immer-automatisch-n1: Rho-Schlussbefund von selbst
                        import rho_auto as ra  # noqa: PLC0415
                        text = ra.einsetzen(text, ra.score_fuer(fertig, ctx.cas))
                    except ImportError:              # ältere Fassung
                        pass
                try:
                    e = self.ibl.geruest(bausteine_k, leist, self.templates) if (mit_inhalt_k and g is None) else None
                    if e is not None:
                        text = self.ibl.anmerkung_absetzen(e.report) if hasattr(self.ibl, "anmerkung_absetzen") else e.report
                except Exception as ex:   # noqa: BLE001
                    hinweise = [f"Gerüst nicht gebaut ({type(ex).__name__})"]
                if senf_d is not None and self.senf_aktiv(k):
                    try:
                        _z, senf_text = self.senf.anzeige(senf_d, leist)
                    except Exception:   # noqa: BLE001
                        senf_text = None
            nh = nbf_hinweise(leist)                    # kaiscribe-nachbefund-n1: wie RaKScribe._cas_leistungen_holen
            hinweise = nh + [h for h in hinweise if h not in nh]
            aus[k] = {"ansicht": a, "text": ohne_vara(text), "senf": ohne_vara(senf_text) if senf_text else None,
                      "ibl": ibl_info, "hinweise": [h for h in hinweise if not VARA.search(h)]}
            if normal:   # Normal-Gerüst: Browser holt Grau/Live-Stand per /api/live; auch LEER (Nervensono usnerv öffnet leer)
                aus[k]["normal"] = True     # = EXE RaKScribe._nb_geruest: g da → Nur-Befund-Sitzung (n2-übung 17.12.2026)
        return aus, len(mit_inhalt)


def nbf_hinweise(leist):
    """kaiscribe-nachbefund-n1: Hinweisleiste des Befundstands (auch ohne Gerüst, z. B. „Alle Leistungen bereits
    befundet“) – [] ohne Befundstand/ältere Fassung."""
    st = getattr(leist, "nachbefund", None)
    return list(st.hinweise()) if st is not None else []


def maskieren(g, namen, geb):
    """Gerüst eines Kürzels anonym machen (wie Vorbefund/Senf im Spiegel). Unsicher → Text weg + Hinweis."""
    hinweise = []

    def anon(text, was):
        if not text:
            return text
        t = K.anzeige_maske(text, namen, geb)
        if K.rest_unsicher(t, namen, geb):
            hinweise.append(f"{was} ausgeblendet (Maske unsicher)")
            return ""
        return t
    ib = g.get("ibl") or {}
    return {"ansicht": g.get("ansicht"), "text": anon(g.get("text"), "Gerüst"), **({"normal": True} if g.get("normal") else {}),
            "senf": anon(g.get("senf"), "Senf") or None,
            "ibl": {"band": anon(ib.get("band"), "IB Lab"), "module": list(ib.get("module") or []),
                    "hinweise": [x for x in (anon(h, "IB-Lab-Hinweis") for h in ib.get("hinweise") or []) if x]},
            "hinweise": [x for x in (anon(h, "Hinweis") for h in g.get("hinweise") or []) if x] + hinweise}


def tag_rechnen(tag, basis, quelle=None, version=None, config=None, ablage=IBL_ABLAGE, ibl_prog=None):
    """Gerüst aller Fälle eines Tags → Zähler-dict (None ohne roh.json). Schreibt nur <basis>\\daten\\<tag>\\geruest\\."""
    if not K.TAG_RE.match(tag):
        raise ValueError("tag")
    if version and not K.VERSION_RE.match(version):
        raise ValueError("version")
    p = os.path.join(basis, "daten", tag, "roh.json")
    try:
        with open(p, encoding="utf-8") as f:
            roh = json.load(f)
    except (OSError, ValueError):
        print(f"GERUEST {tag} keine roh.json (Tag vor ordi-setting gespiegelt → neu spiegeln)")
        return None
    ks = Ks(quelle or KS_STANDARD, config)
    rechner = Neurechner(ibl_prog)
    kette = {}
    faelle, z = {}, {"faelle": 0, "mit_geruest": 0, "ibl": 0, "kompakt": 0, "voll": 0, "ausgeblendet": 0, "fehler": 0}
    haus = {}                       # §14: Vorbefund (haus.json, nur VM) für das Mammo-Gerüst – maskiert wird danach
    try:
        with open(os.path.join(basis, "daten", tag, "haus.json"), encoding="utf-8") as f:
            haus = {str(x.get("id") or ""): x.get("vorbefund") for x in (json.load(f).get("faelle") or [])
                    if isinstance(x, dict) and isinstance(x.get("vorbefund"), dict)}
    except (OSError, ValueError, AttributeError):
        haus = {}
    for r in roh.get("faelle") or []:
        fid = str(r.get("id") or "")
        if not K.FALL_RE.match(fid):
            continue
        if fid in haus:
            r = dict(r, vorbefund_haus=haus[fid])
        try:
            g, n_ibl = ks.fall(r, K.KUERZEL, ablage, rechner)
        except Exception:   # noqa: BLE001
            z["fehler"] += 1
            continue
        if getattr(ks, "letzte_ibl", None):
            kette[fid] = {"ibl": json.loads(json.dumps(ks.letzte_ibl, ensure_ascii=False,
                                                       default=lambda o: float(o) if isinstance(o, Decimal) else str(o)))}
        namen = [x for x in r.get("namen") or [] if x]
        m = {k: maskieren(v, namen, r.get("geb")) for k, v in g.items()}
        faelle[fid] = m
        z["faelle"] += 1
        z["ibl"] += bool(n_ibl)
        z["mit_geruest"] += any(v.get("text") for v in m.values())
        z["ausgeblendet"] += sum(sum(1 for h in v["hinweise"] if "ausgeblendet" in h) for v in m.values())
        for v in m.values():
            z["kompakt" if v["ansicht"] == "kompakt" else "voll"] += 1
    ziel = os.path.join(basis, "daten", tag, "geruest")
    os.makedirs(ziel, exist_ok=True)
    name = (version or "prog") + ".json"
    d = {"tag": tag, "version": version or "prog", "stand": dt.datetime.now().isoformat(timespec="seconds"),
         "config": os.path.basename(os.path.dirname(ks.config_pfad or "")) or "-", "ibl_neu": rechner.programm or "-",
         "stand_code": code_stand(quelle or KS_STANDARD, p),
         "faelle": faelle}
    tmp = os.path.join(ziel, name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)
    os.replace(tmp, os.path.join(ziel, name))
    # kaiscribe-uebung-cas-leistungen-n1: IB-Lab-Bausteine je Fall für die Befund-Kette des Dienstes (wie _ibl_fuer_lauf
    # der EXE; nur VM, nie ausgeliefert – der Befund wird im Dienst maskiert). Leistungen liest der Dienst aus roh.json.
    tmp = os.path.join(basis, "daten", tag, "kette.json.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"tag": tag, "stand": d["stand"], "faelle": kette}, f, ensure_ascii=False)
    os.replace(tmp, os.path.join(basis, "daten", tag, "kette.json"))
    z["ibl_neu_gerechnet"], z["ibl_neu_fehler"] = rechner.ok, rechner.fehler
    print(f"GERUEST {tag} {version or 'prog'} " + json.dumps(z))
    return z


def fassungen(basis):
    """[(version|None, quelle)] – None = prog\\ks (eingespielte Fassung), dazu jede angebotene Version mit eigenem
    source_code (versionen\\<tag>\\_ks, vm_uebung baut ihn mit; der Dienst liefert _ks nie aus)."""
    aus = [(None, KS_STANDARD)] if os.path.isfile(os.path.join(KS_STANDARD, "kompakt.py")) else []
    vo = os.path.join(basis, "versionen")
    m = K.manifest_lesen(vo) or {}
    for t in [m.get("live"), m.get("morgen")] + list(m.get("aelter") or []):
        q = os.path.join(vo, str(t or ""), "_ks")
        if t and K.VERSION_RE.match(str(t)) and os.path.isfile(os.path.join(q, "kompakt.py")):
            aus.append((t, q))
    return aus


def code_stand(quelle, roh_pfad=None):
    """Fingerabdruck: Code + Daten der Fassung, dieses Skript, roh.json (robocopy/zip behalten alte Zeitstempel)."""
    import hashlib  # noqa: PLC0415
    h = hashlib.sha1()
    for n in sorted(os.listdir(quelle)):
        if n.endswith((".py", ".json", ".ini")):
            with open(os.path.join(quelle, n), "rb") as f:
                h.update(n.encode() + b"\0" + f.read())
    for p in (os.path.abspath(__file__), os.path.join(HIER, "uebung_kern.py"), roh_pfad):
        if p and os.path.isfile(p):
            with open(p, "rb") as f:
                h.update(f.read())
    return h.hexdigest()[:16]


def aktuell(basis, tag, version, quelle):
    """Gerüst-Datei schon da und mit demselben Code/roh.json gerechnet?"""
    try:
        with open(os.path.join(basis, "daten", tag, "geruest", (version or "prog") + ".json"), encoding="utf-8") as f:
            alt = json.load(f).get("stand_code")
        return alt == code_stand(quelle, os.path.join(basis, "daten", tag, "roh.json"))
    except (OSError, ValueError, AttributeError):
        return False


def alle(basis, tage_liste=None, frist=900, nur_fehlende=False, bis=None):
    """Je Tag × Fassung ein eigener Prozess (Module einer Fassung je Prozess). nur_fehlende: aktuelle Dateien bleiben.
    bis (time.monotonic()-Zeitpunkt, ferien-viele-tage-n1): danach keinen neuen Prozess mehr starten – bei vielen Tagen
    rechnet der nächste Lauf weiter (jüngste Tage zuerst). → Zahl der Fehlschläge."""
    import subprocess  # noqa: PLC0415 – nur hier (Spiegel/Auffrischen, nie im Übungsdienst)
    import time  # noqa: PLC0415
    tage_liste = tage_liste or K.tage(os.path.join(basis, "daten"))
    fehler = 0
    for i, tag in enumerate(tage_liste):
        if bis is not None and time.monotonic() > bis:
            print(f"GERUEST Zeitbudget aus – {len(tage_liste) - i} Tage im nächsten Lauf")
            break
        if not os.path.isfile(os.path.join(basis, "daten", tag, "roh.json")):
            print(f"GERUEST {tag} keine roh.json (vor ordi-setting gespiegelt)")
            continue
        for version, quelle in fassungen(basis):
            if nur_fehlende and aktuell(basis, tag, version, quelle):
                continue
            arg = [sys.executable, "-X", "utf8", os.path.abspath(__file__), "--tag", tag, "--basis", basis, "--quelle", quelle]
            if version:
                arg += ["--version", version]
            try:
                r = subprocess.run(arg, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=frist)
                for z in (r.stdout or "").splitlines():
                    if z.startswith("GERUEST"):
                        print(z)
                if r.returncode:
                    fehler += 1
                    print(f"GERUEST FEHLER {tag} {version or 'prog'} rc={r.returncode} " +
                          " | ".join((r.stderr or "").strip().splitlines()[-3:])[:300])
            except subprocess.TimeoutExpired:
                fehler += 1
                print(f"GERUEST FEHLER {tag} {version or 'prog'} Zeitüberschreitung")
    return fehler


def main():
    if "--alle" in sys.argv:
        ap = argparse.ArgumentParser()
        ap.add_argument("--alle", action="store_true")
        ap.add_argument("--tag", default=None)
        ap.add_argument("--basis", default=r"C:\RaK\kaiscribe_uebung")
        a = ap.parse_args()
        if a.tag and not K.TAG_RE.match(a.tag):
            sys.exit("tag JJJJMMTT")
        sys.exit(1 if alle(a.basis, [a.tag] if a.tag else None) else 0)
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--basis", default=r"C:\RaK\kaiscribe_uebung")
    ap.add_argument("--quelle", default=None, help="source_code-Ordner der Fassung (Standard: prog\\ks)")
    ap.add_argument("--version", default=None)
    ap.add_argument("--config", default=None)
    ap.add_argument("--ablage", default=IBL_ABLAGE)
    ap.add_argument("--ibl-prog", default=None)
    a = ap.parse_args()
    z = tag_rechnen(a.tag, a.basis, a.quelle, a.version, a.config, a.ablage, a.ibl_prog)
    sys.exit(0 if z is not None else 1)


if __name__ == "__main__":
    main()
