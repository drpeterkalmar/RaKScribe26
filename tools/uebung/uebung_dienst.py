r"""KaiScribe-Übungsdienst (kaiscribe-uebung-n1, 25.11.2026) – läuft NUR auf der Automaten-VM (Konto rakauto).

Web-Server (Stdlib) auf 127.0.0.1:<port>; von außen nur über `tailscale serve` (HTTPS im Tailnet). Liefert
  /            die KaiScribe-Web-App (gebaut mit Basis /, Ordner web\)  → gleiche Herkunft, kein CORS nötig
  /api/…       Übungsdaten aus den gespiegelten Tagesdateien (spiegel.py), Anmeldung je Kürzel (kp/rg)
Ablage: X:\KaiScribe-Übung\<JJJJMMTT>\<kürzel>\<RH>_<kürzel>.docx + .html (Abgabe + Diktat, seit ordi-setting-n1 ohne
Vergleich mit damals); ohne X: → <basis>\ablage\….
Gerüst wie in der Ordi (kaiscribe-uebung-ordi-setting-n1, Georg 08.12.2026): /api/fall liefert zusätzlich den Befund-
Vorschlag, den der angemeldete Arzt am Diktier-PC sähe (<basis>\daten\<tag>\geruest\<version>.json, gerechnet von
geruest.py mit dem KaiScribe-Code der Fassung). Alle Fälle eines Tags stehen kp UND rg zur Verfügung.
Korrektur im Browser (kaiscribe-uebung-n2, 30.11.2026): POST /api/korrektur → daneben <RH>_<kürzel>.korrektur.json (alle
Fassungen, die letzte gilt) + .korrektur.html (abgegeben → korrigiert). Word/X: sind optional, nichts setzt sie voraus.
Versionen (kaiscribe-uebung-versionen-n1, 08.12.2026, Georg „Versionen switchen“): jede KaiScribe-Version als eigener
Web-Bau unter <basis>\versionen\<tag>\ (URL /v/<tag>/), versionen.json sagt live/morgen/ältere. „/“ liefert die
gewählte Version des Kürzels (Hinweis-Cookie uebung_k = nur das Kürzel; Wahl selbst auf dem Server in
versionen_wahl.json), sonst „Heute live“. Jede index.html bekommt die Versionsleiste /uebung-version.js eingehängt.
Abgaben/Korrekturen speichern die Version mit (Kopf X-Uebung-Version, sonst die gewählte).

Befund wie in der Ordi (kaiscribe-uebung-cas-leistungen-n1, Georg 11.12.2026 „das muss so funktionieren wie in echt“):
POST /api/befund rechnet den Befund mit pipeline.befund_aus_diktat der gewählten KaiScribe-Fassung (befund_kette.py,
Leistungen im Brücken-Format aus roh.json, IB-Lab aus kette.json) – im eigenen Prozess, ohne Unterprozess. Die Modell-
Aufrufe macht der Browser: Antwort {fertig: false, prompts} → Browser ruft das Modell, schickt die Antworten mit → bis
{fertig: true, report, hinweise}. Der Befund wird wie Vorbefund/Senf maskiert.
HARTE SPERRE: kein CAS, keine Brücke, kein Roboter, keine Plaza/ELGA/marc/Teleimage, kein SpeechMagic – dieser Prozess
öffnet keine einzige ausgehende Verbindung und startet keinen Unterprozess (Test: tests/offline/test_uebung.py).
Variante: über Tailscale immer „anonym“ (erzwungen); „haus“ nur über einen ausdrücklich eingeschalteten LAN-Zugang.
Protokoll: nur Zähler (zaehler.json), nie Inhalte.

  py -3.12 -X utf8 uebung_dienst.py [--basis C:\RaK\kaiscribe_uebung] [--port 8555]
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import mimetypes
import os
import re
import sys
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import uebung_kern as K  # noqa: E402
import befund_kette as BK  # noqa: E402 – lädt KaiScribe-Code der Fassung im eigenen Prozess, ohne Ausgang
try:                                    # kaiscribe-wortlaut-training-n1: eigenständiges Modul (Reiter „Wortlautliste“) –
    import wortlaut_modul as WM  # noqa: E402   fehlt die Datei, gibt es den Reiter einfach nicht (spurlos entfernbar)
except ImportError:  # pragma: no cover
    WM = None


_VARA = re.compile(r"(?<!coxa )(?<!coxa-)(?<!tibia )(?<!tibia-)\bvara\b", re.I)   # Mammo-KI „Vara“, NICHT der Fachbegriff „Coxa vara“/„Tibia vara“ (n2-übung 17.12.2026: RH102 14.12. Ergebnis „Coxa vara links.“ fehlte in der Übung)


def _senf_ohne_vara(d):
    """Senf der Übung ohne Vara-Zeilen/-Abgleich (wie geruest.senf_ohne_vara – Vara kommt nie in die Übung)."""
    if not isinstance(d, dict):
        return d
    d = json.loads(json.dumps(d))
    d["zeilen"] = [z for z in d.get("zeilen") or [] if not _VARA.search(str(z))]
    for e in d.get("eintraege") or []:
        if not isinstance(e, dict):
            continue
        e["zeilen"] = [z for z in e.get("zeilen") or [] if not _VARA.search(str(z))]
        if isinstance(e.get("abgleich"), list):
            e["abgleich"] = [a for a in e["abgleich"] if not _VARA.search(json.dumps(a, ensure_ascii=False))]
    return d

PORT_STANDARD = 8555
X_ABLAGE = "X:\\KaiScribe-Übung"
MAX_KOERPER = 400_000
MAX_ANTWORTEN = 24                                     # Modell-Antworten je /api/befund (Regionen eines Diktats)
_SCHLUESSEL_RE = re.compile(r"^[0-9a-f]{64}$")
KS_PROG = os.path.join(HIER, "ks")                     # KaiScribe-Code der eingespielten Fassung (vm_uebung paket)
PAGES_HERKUNFT = "https://drpeterkalmar.github.io"     # Web-App auf GitHub Pages darf (mit Anmeldung) auch fragen


class Dienst:
    def __init__(self, basis, ablage=None, uhr=None, lan=False):
        self.basis = basis
        self.daten = os.path.join(basis, "daten")
        self.web = os.path.join(basis, "web")
        self.ablage_wurzel = ablage
        self.lan = lan
        try:
            with open(os.path.join(basis, "konten.json"), encoding="utf-8") as f:
                konten = json.load(f)
        except (OSError, ValueError):
            konten = {}
        self.sitzungen = K.Sitzungen(konten)
        self.zaehler = K.Zaehler(os.path.join(basis, "zaehler.json"), **({"uhr": uhr} if uhr else {}))
        self.abgaben_pfad = os.path.join(basis, "abgaben.json")   # (kürzel, tag, id) → {"befund", "datei"} (nur VM)
        self.abgaben = {}
        try:
            with open(self.abgaben_pfad, encoding="utf-8") as f:
                for z in json.load(f):
                    self.abgaben[(z["k"], z["tag"], z["id"])] = {x: z[x] for x in ("befund", "datei", "versuch", "probe", "version",
                                                                                       "ziel", "notizen")
                                                                 if x in z}
        except (OSError, ValueError, KeyError, TypeError):
            pass
        self.lock = threading.Lock()
        self._cache = {}
        self.versionen = os.path.join(basis, "versionen")
        self.wahl = K.WahlSpeicher(os.path.join(basis, "versionen_wahl.json"))
        self.basis_teil_b = os.path.join(basis, "teil_b")    # grundgeruest-bau-b: Senf falsch + Tagesliste Vorbefund
        self.nb_ziel_pfad = os.path.join(basis, "nur_befund_ziel.json")   # Nur-Befund: → Vidierliste/Schreibraum je Kürzel
        self.basis_sp = os.path.join(basis, "schreibplatz")   # grundgeruest-bau-c §12: Schreibarbeitsplatz (Ton + Fassungen)
        # Satz-Bibliothek (wortlaut-auto-uebernahme-n1): „Satz N falsch“ schaltet Eintrag N für die Übung aus (Schalter-Datei)
        self.satz_aus_pfad = os.path.join(basis, "satz_bibliothek_aus.json")
        os.environ["KAISCRIBE_SATZ_AUS"] = self.satz_aus_pfad
        self._manifest = (None, None)
        # kaiscribe-birads-auswahl-n1 (Georg 28.12.2026): Merkmal-Datei (nur hier, nie im Repo – Rechte) + Knopf ein/aus je Kürzel
        self.birads_pfad = os.path.join(self.daten, "birads_auswahl.json")
        self.birads_an_pfad = os.path.join(basis, "birads_auswahl_an.json")
        self._birads = (None, None)

    def manifest(self):
        p = os.path.join(self.versionen, "versionen.json")
        try:
            mt = os.path.getmtime(p)
        except OSError:
            return None
        if self._manifest[0] != mt:
            self._manifest = (mt, K.manifest_lesen(self.versionen))
        return self._manifest[1]

    def aktiv(self, kuerzel):
        """Konkrete Version, die das Kürzel gewählt hat (None ohne Versions-Bauten)."""
        return K.wahl_aufloesen(self.wahl.holen(kuerzel), self.manifest(), self.versionen)

    def versions_info(self, kuerzel=None):
        m = self.manifest()
        if not m:
            return None
        aus = {"live": m["live"], "morgen": m.get("morgen"), "liste": K.versionen_liste(m, self.versionen)}
        if kuerzel:
            aus["wahl"] = self.wahl.holen(kuerzel)
            aus["aktiv"] = self.aktiv(kuerzel)
        return aus

    def abgaben_sichern(self):
        tmp = self.abgaben_pfad + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump([{"k": k, "tag": t, "id": i, **v} for (k, t, i), v in self.abgaben.items()], f, ensure_ascii=False)
        os.replace(tmp, self.abgaben_pfad)

    # ── Ablage ──
    def ablage_ordner(self, tag, kuerzel):
        for w in ([self.ablage_wurzel] if self.ablage_wurzel else [X_ABLAGE, os.path.join(self.basis, "ablage")]):
            p = os.path.join(w, tag, kuerzel)
            try:
                os.makedirs(p, exist_ok=True)
                return p
            except OSError:
                continue
        raise OSError("keine Ablage")

    def spiegel(self, tag, variante):
        k = (tag, variante)
        p = os.path.join(self.daten, tag, variante + ".json")
        try:
            mt = os.path.getmtime(p)
        except OSError:
            return None
        if k not in self._cache or self._cache[k][0] != mt:
            d = K.spiegel_lesen(self.daten, tag, variante)
            if d is None:
                return None
            self._cache[k] = (mt, d)
        return self._cache[k][1]

    def tag_info(self, tag):
        """ferien-viele-tage-n1: Zahlen eines Tags (K.tag_info) aus anonym.json, gepuffert nach Änderungszeit."""
        s = self.spiegel(tag, "anonym")
        if not s:
            return {"faelle": 0}
        k = ("info", tag)
        if k not in self._cache or self._cache[k][0] is not s:
            self._cache[k] = (s, K.tag_info(tag, s))
        return self._cache[k][1]

    def fall(self, tag, variante, fid, kuerzel=None):
        """kaiscribe-uebung-ordi-setting-n1 (Georg 08.12.): jeder Fall steht kp UND rg zur Verfügung – wer damals diktiert
        hat, ist egal (Abgaben/Korrekturen bleiben je angemeldetem Kürzel getrennt)."""
        s = self.spiegel(tag, variante)
        if not s:
            return None
        for f in s.get("faelle") or []:
            if f.get("id") == fid:
                return f
        return None

    # ── Befund wie in der Ordi (kaiscribe-uebung-cas-leistungen-n1) ──
    def _json_tag(self, tag, name):
        """<daten>/<tag>/<name> (roh.json, kette.json – nur VM, nie ausgeliefert), nach Änderungszeit gepuffert."""
        p = os.path.join(self.daten, tag, name)
        try:
            mt = os.path.getmtime(p)
        except OSError:
            return None
        k = ("tagdatei", tag, name)
        if k not in self._cache or self._cache[k][0] != mt:
            try:
                with open(p, encoding="utf-8") as f:
                    self._cache[k] = (mt, json.load(f))
            except (OSError, ValueError):
                return None
        return self._cache[k][1]

    def ks_quelle(self, version=None):
        """KaiScribe-Code der Fassung: versionen/<tag>/_ks (vm_uebung baut ihn mit), sonst prog/ks (eingespielt)."""
        if version and K.VERSION_RE.match(str(version)):
            q = os.path.join(self.versionen, str(version), "_ks")
            if os.path.isfile(os.path.join(q, "pipeline.py")):
                return q, str(version)
        q = getattr(self, "ks_prog", None) or KS_PROG
        return (q, "prog") if os.path.isfile(os.path.join(q, "pipeline.py")) else (None, None)

    def befund(self, tag, fid, diktat, antworten, version=None, geruest=""):
        """Befund-Kette der EXE für einen Übungsfall (befund_kette) → dict für /api/befund (Befund maskiert).
        geruest = unberührtes IB-Lab-Gerüst im Befundfeld (EXE-Modus GERUEST, kaiscribe-knie-ganzbein-n1)."""
        quelle, fassung = self.ks_quelle(version)
        if not quelle:
            return None
        roh = next((r for r in ((self._json_tag(tag, "roh.json") or {}).get("faelle") or [])
                    if isinstance(r, dict) and str(r.get("id") or "") == fid), {})
        kette = ((self._json_tag(tag, "kette.json") or {}).get("faelle") or {}).get(fid) or {}
        # kaiscribe-nachbefund-n1: nur die offenen Leistungen (Befundstand des Falls, wie die EXE über die Brücke)
        leist = BK.fassung(quelle).leistungen(roh.get("leistungen"), roh.get("befundstand"),
                                              kuerzel=str(roh.get("kuerzel") or ""))
        # kaiscribe-vorbefund-datum-mammo-n1: Vorbefund des Falls (haus.json, nur VM) → Datum der Voruntersuchung / Mammo
        haus = next((r for r in ((self._json_tag(tag, "haus.json") or {}).get("faelle") or [])
                     if isinstance(r, dict) and str(r.get("id") or "") == fid), {})
        vb = haus.get("vorbefund") if isinstance(haus.get("vorbefund"), dict) else None
        erg = BK.fassung(quelle).befund(diktat, leist, BK.fassung(quelle).ibl_aufbereiten(kette.get("ibl"), leist) or None, antworten, vorbefund=vb,
                                        kuerzel=str(roh.get("kuerzel") or haus.get("kuerzel") or ""), geruest=geruest)
        erg["fassung"] = fassung
        if erg.get("fertig"):
            namen, geb = [x for x in roh.get("namen") or [] if x], roh.get("geb")
            erg["report"] = K.anzeige_maske(erg.get("report") or "", namen, geb)
            erg["hinweise"] = [K.anzeige_maske(str(h), namen, geb) for h in erg.get("hinweise") or []]
            erg["cas"] = len(leist)
        return erg

    def geruest_live(self, tag, fid, diktat, version=None):
        """kaiscribe-geruest-n2: Live-Ansicht rechts wie die EXE (normalgeruest der Fassung, ohne Modell) → dict (maskiert)
        oder None (keine Fassung / kein Normal-Gerüst). Grau/farbig als Zeichen-Bereiche im Text."""
        quelle, fassung = self.ks_quelle(version)
        if not quelle:
            return None
        roh = next((r for r in ((self._json_tag(tag, "roh.json") or {}).get("faelle") or [])
                    if isinstance(r, dict) and str(r.get("id") or "") == fid), {})
        kette = ((self._json_tag(tag, "kette.json") or {}).get("faelle") or {}).get(fid) or {}
        haus = next((r for r in ((self._json_tag(tag, "haus.json") or {}).get("faelle") or [])
                     if isinstance(r, dict) and str(r.get("id") or "") == fid), {})
        vb = haus.get("vorbefund") if isinstance(haus.get("vorbefund"), dict) else None
        # kaiscribe-nachbefund-n1: nur die offenen Leistungen (Befundstand des Falls, wie die EXE über die Brücke)
        leist = BK.fassung(quelle).leistungen(roh.get("leistungen"), roh.get("befundstand"),
                                              kuerzel=str(roh.get("kuerzel") or ""))
        erg = BK.fassung(quelle).geruest_live(diktat, leist, BK.fassung(quelle).ibl_aufbereiten(kette.get("ibl"), leist) or None, vorbefund=vb,
                                              kuerzel=str(roh.get("kuerzel") or haus.get("kuerzel") or ""))
        if erg is None:
            return None
        namen, geb = [x for x in roh.get("namen") or [] if x], roh.get("geb")
        t = K.anzeige_maske(erg["text"], namen, geb)
        if t != erg["text"]:            # Maske hat etwas ersetzt → Bereiche passen nicht mehr: ohne Markierung
            erg["grau"], erg["diktiert"] = [], []
        erg["text"] = t
        erg["hinweise"] = [K.anzeige_maske(str(h), namen, geb) for h in erg.get("hinweise") or []]
        erg["fassung"] = fassung
        return erg

    # ── kaiscribe-nachdiktat-vidierliste-n1 (Georg 29.12.2026 „Ja so bauen“): Fall „kommt aus der Vidierliste“ ──
    def _roh(self, tag, fid):
        return next((r for r in ((self._json_tag(tag, "roh.json") or {}).get("faelle") or [])
                     if isinstance(r, dict) and str(r.get("id") or "") == fid), {})

    def bestand(self, tag, fid, kuerzel):
        """Geschriebener Befund dieses Falls → {text, pruefsumme, stand, datum, quelle, beispiel} oder None: Beispielfall mit
        eigenem Text (roh.json „bestand“, bleibt immer gleich – beliebig oft übbar), sonst die eigene letzte Abgabe."""
        b = self._roh(tag, fid).get("bestand")
        if isinstance(b, dict) and str(b.get("text") or "").strip():
            text, stand, datum, beispiel = str(b["text"]), dict(b.get("stand") or {}), str(b.get("datum") or ""), True
        else:
            ab = self.abgaben.get((kuerzel, tag, fid))
            if not ab or not str(ab.get("befund") or "").strip():
                return None
            kj = K.korrektur_lesen(ab["datei"].removesuffix(".docx") + ".korrektur.json") if ab.get("datei") else None
            text = str((kj or {}).get("korrigiert") or ab["befund"])      # von Hand korrigiert = aktueller Text (wie Schreibkraft)
            stand, datum, beispiel = {"geschrieben": True}, "", False
        return {"text": text, "pruefsumme": hashlib.sha256(text.strip().encode("utf-8")).hexdigest()[:16], "stand": stand,
                "datum": datum, "quelle": "cas" if beispiel else "kaiscribe", "beispiel": beispiel,
                **({"birads_cas": dict(b["birads_cas"])} if beispiel and isinstance(b.get("birads_cas"), dict) else {})}

    def fall_offen(self, tag, fall, kuerzel, version=None):
        """Karte beim Öffnen. rg: das Gerüst ist derselbe Text wie „Nur Befund“ ohne Diktat (Seite aus dem Bild, Prüfzeile,
        TEP-Satz, Widerspruchssperre) – sonst hält der Browser es für von Hand geändert (kaiscribe-handsatz-wortlaut-n1, #969)."""
        karte = K.fall_mit_geruest(K.fall_ohne_loesung(fall), self.geruest(tag, version), kuerzel, version)
        if kuerzel in GERUEST_WIE_NB and karte.get("geruest_normal") and karte.get("geruest"):
            try:
                st = self.nur_befund(tag, str(fall.get("id") or ""), [], version, kuerzel=kuerzel) or {}
                karte["geruest"] = str(st.get("text") or "") or karte["geruest"]
            except Exception as ex:   # noqa: BLE001 – dann das vorgerechnete Gerüst wie bisher
                print(f"Gerüst wie Nur Befund: {type(ex).__name__}", file=sys.stderr)
        return karte

    def bestand_an(self, kuerzel, version=None):
        """Schalter der gewählten Fassung (nachdiktat.an): Knopf „Aus Vidierliste öffnen“ zeigen?"""
        quelle, _f = self.ks_quelle(version)
        return bool(quelle) and BK.fassung(quelle).nachdiktat_an(kuerzel)

    def nachdiktat_abgabe(self, tag, fid, kuerzel, befund, ereignisse, basis, version, antworten, gelesen):
        """EOL mit bestehendem Befund (nachdiktat.eol der Fassung + Prüfung der Brücke unmittelbar vor dem Ablegen) →
        (Text | None, Fehlertext, HTTP-Code). None + 200 = nichts geändert."""
        st = self.nur_befund(tag, fid, ereignisse, version, basis=basis, kuerzel=kuerzel, antworten=antworten, bestand=gelesen)
        info = (st or {}).get("nachdiktat")
        if not info:
            return befund, "", 200                  # Fassung ohne Nachdiktat / ausgenommen → Abgabe wie bisher
        quelle, _f = self.ks_quelle(version)
        e = BK.fassung(quelle).nachdiktat_eol(info, befund)
        if e["aktion"] == "nichts":
            return None, e["hinweis"], 200
        if e["aktion"] == "gesperrt":
            return None, e["hinweis"], 409
        jetzt = self.bestand(tag, fid, kuerzel) or {}
        if str(jetzt.get("text") or "").strip() != str(gelesen).strip():
            if str(jetzt.get("text") or "").strip() == e["text"].strip():
                return None, "Dieser Befund liegt schon so da", 200
            return None, "Der Befund wurde inzwischen geändert – nichts abgelegt, bitte den Fall neu öffnen", 409
        text = e["text"]
        if e["aktion"] == "nachbefund":              # die Brücke hängt den Nachtrag unten an den vorhandenen Befund
            text = info["alt"] + "\n\n\n" + text
        return text, e.get("hinweis") or "", 200

    def hermes_vorschau(self, ereignisse, version, kuerzel):
        """Live-Vorschau: „Notiz an Hermes: …“ auch im laufenden Abschnitt (letztes Ereignis) nie im Befund zeigen."""
        quelle, _f = self.ks_quelle(version)
        if not quelle or not ereignisse or ereignisse[-1].get("art") not in ("diktat", "ersetzen", "cursor"):
            return ereignisse
        e = BK.fassung(quelle).hermes(lambda nh: nh.trennen(ereignisse[-1]["text"], vorlaeufig=True), kuerzel)
        if e is None:
            return ereignisse
        return ereignisse[:-1] + ([dict(ereignisse[-1], text=e["rest"])] if e["rest"].strip() else [])

    def hermes(self, tag, fall, kuerzel, body, version):
        """kaiscribe-notiz-hermes-n1 (Georg Riegler 01.01.2027). aktion „trennen“: Abschnitt → Befundteil + Notizen (Rechnung der
        Fassung, wie die EXE); „ablegen“: eine Notiz nach <basis>/notizen_hermes (Format: source_code/notiz_hermes.py)."""
        quelle, fassung = self.ks_quelle(version)
        if not quelle:
            return None
        text = str(body.get("text") or "")[:20000]
        if body.get("aktion") == "trennen":
            def trennen(nh):
                e = nh.trennen(text)
                zeit = datetime.datetime.now().isoformat(timespec="seconds")
                return dict(e, an=True, notizen=[{"id": nh.kennung(), "zeit": zeit, "text": n} for n in e["notizen"]])
            return BK.fassung(quelle).hermes(trennen, kuerzel) or {"an": False, "rest": text, "notizen": [], "hinweise": [], "leer": False}
        jetzt = datetime.datetime.now()
        try:
            zeit = datetime.datetime.fromisoformat(str(body.get("zeit") or ""))
            if zeit.tzinfo is not None or abs(zeit - jetzt) > datetime.timedelta(days=30):
                zeit = jetzt
        except ValueError:
            zeit = jetzt

        def ablegen(nh):
            e = nh.eintrag(text, kuerzel, "uebung", str(fall.get("id") or ""), str(body.get("befund") or "")[:60000],
                           fall.get("untersuchungen") or [x.get("text") or x.get("kurz") for x in fall.get("leistungen") or []],
                           fassung, falltag=tag, jetzt=zeit, id_=str(body.get("notiz_id") or ""))
            if body.get("zurueckgeholt"):
                e["zurueckgeholt"] = jetzt.isoformat(timespec="seconds")
            nh.schreiben(os.path.join(self.basis, "notizen_hermes"), e)
            return {"ok": True}
        return BK.fassung(quelle).hermes(ablegen, kuerzel)

    def nur_befund(self, tag, fid, ereignisse, version=None, basis="", kuerzel="", antworten=None, bestand=None):
        """kaiscribe-grundgeruest-bau-a: Befund rechts in der Nur-Befund-Ansicht (rg) mit nur_befund der Fassung (wie die
        EXE, ohne Modell) → dict (maskiert) oder None. ziel_start = zuletzt gemerkte Einstellung des Kürzels."""
        quelle, fassung = self.ks_quelle(version)
        if not quelle:
            return None
        roh = next((r for r in ((self._json_tag(tag, "roh.json") or {}).get("faelle") or [])
                    if isinstance(r, dict) and str(r.get("id") or "") == fid), {})
        kette = ((self._json_tag(tag, "kette.json") or {}).get("faelle") or {}).get(fid) or {}
        haus = next((r for r in ((self._json_tag(tag, "haus.json") or {}).get("faelle") or [])
                     if isinstance(r, dict) and str(r.get("id") or "") == fid), {})
        vb = haus.get("vorbefund") if isinstance(haus.get("vorbefund"), dict) else None
        # kaiscribe-uebung-mamma-geruest-oeffnen-n1: Brustfall eines anderen Arztes → Schalter des Angemeldeten wie beim
        # vorgerechneten Gerüst (geruest.py); sonst „kein Gerüst“ beim Öffnen und nach dem ersten Satz fehlten Titel + Vorbefund
        mk = kuerzel if BK.fassung(quelle).mammo_sicht(roh.get("leistungen"), kuerzel) else ""
        # kaiscribe-nachbefund-n1: nur die offenen Leistungen (Befundstand des Falls, wie die EXE über die Brücke)
        leist = BK.fassung(quelle).leistungen(roh.get("leistungen"), roh.get("befundstand"),
                                              kuerzel=mk or str(roh.get("kuerzel") or ""))
        senf = _senf_ohne_vara(roh.get("senf")) if isinstance(roh.get("senf"), dict) else None   # grundgeruest-bau-b §8
        kw = {"senf": senf} if "senf" in BK.fassung(quelle).nur_befund.__code__.co_varnames else {}
        if antworten is not None:          # diagnose-beschreibung-n1 (Fassung entscheidet, ob sie den Schritt kennt)
            kw["antworten"] = antworten
        if kuerzel and "uebung" in BK.fassung(quelle).nur_befund.__code__.co_varnames:   # ganzes-diktat-n1: Schalter je Kürzel
            kw["uebung"] = kuerzel
        if kuerzel and WM is not None and "texte" in BK.fassung(quelle).nur_befund.__code__.co_varnames:   # „Alle Befunde“ (rg)
            kw["texte"] = WM.befund_quelle(self.basis, kuerzel)
        if isinstance(roh.get("alter"), (int, float)) and "alter" in BK.fassung(quelle).nur_befund.__code__.co_varnames:
            kw["alter"] = roh["alter"]     # klassifikation-erkennen-n1: Meyerding aus mm nur bei Erwachsenen
        if roh.get("geschlecht") and "geschlecht" in BK.fassung(quelle).nur_befund.__code__.co_varnames:
            kw["geschlecht"] = str(roh["geschlecht"])
        if kuerzel and "birads" in BK.fassung(quelle).nur_befund.__code__.co_varnames:   # birads-auswahl-n1 (Fassung entscheidet)
            kw["birads"] = self.birads_katalog()
        if bestand and "bestand" in BK.fassung(quelle).nur_befund.__code__.co_varnames:   # nachdiktat-vidierliste-n1
            da = self.bestand(tag, fid, kuerzel) or {}
            kw["bestand"] = {"text": str(bestand), "pruefsumme": hashlib.sha256(str(bestand).strip().encode("utf-8")).hexdigest()[:16],
                             "stand": da.get("stand") or {}, "datum": da.get("datum") or "", "quelle": da.get("quelle") or "cas",
                             "ibl": kette.get("ibl"), **({"birads_cas": da["birads_cas"]} if da.get("birads_cas") else {})}
        erg = BK.fassung(quelle).nur_befund(ereignisse, leist, BK.fassung(quelle).ibl_aufbereiten(kette.get("ibl"), leist) or None, vorbefund=vb,
                                            kuerzel=mk or str(roh.get("kuerzel") or haus.get("kuerzel") or ""), basis=basis,
                                            ziel=self.nb_ziel(kuerzel), **kw)
        if erg is None:
            return None
        namen, geb = [x for x in roh.get("namen") or [] if x], roh.get("geb")
        t = K.anzeige_maske(erg["text"], namen, geb)
        if t != erg["text"]:
            for x in ("grau", "diktiert", "gekoppelt", "rot", "standard"):
                erg[x] = []
        erg["text"] = t
        if isinstance(erg.get("nachdiktat"), dict):
            erg["nachdiktat"] = dict(erg["nachdiktat"], offen=K.anzeige_maske(str(erg["nachdiktat"].get("offen") or ""), namen, geb))
        erg.pop("intern", None)
        for x in ("hinweise", "notizen", "meldungen", "stt_hinweise"):
            erg[x] = [K.anzeige_maske(str(h), namen, geb) for h in erg.get(x) or []]
        for x in ("senf", "senf_falsch"):
            erg[x] = [{k2: (K.anzeige_maske(v, namen, geb) if isinstance(v, str) else v) for k2, v in p.items()}
                      for p in erg.get(x) or [] if isinstance(p, dict)]
        erg["standardisiert"] = [[K.anzeige_maske(str(a), namen, geb), K.anzeige_maske(str(n), namen, geb)]
                                 for a, n in erg.get("standardisiert") or []]
        # diagnose-beschreibung-n1: Prompts gehen maskiert an den Browser (id = Schlüssel des ungemaskten Prompts, damit
        # die Antwort beim nächsten Aufruf passt); Beschreibungen wie die übrigen Texte maskiert
        erg["prompts"] = [{"id": str(p.get("id") or ""), "prompt": K.anzeige_maske(str(p.get("prompt") or ""), namen, geb),
                           **{x: p[x] for x in ("modell", "effort", "ganz") if p.get(x)}}
                          for p in erg.get("prompts") or [] if isinstance(p, dict)]
        for x in ("beschrieben", "hinweise_beschreibung"):
            erg[x] = [K.anzeige_maske(str(h), namen, geb) for h in erg.get(x) or []]
        erg["beschreibungen"] = [{k2: (K.anzeige_maske(v, namen, geb) if isinstance(v, str) else v) for k2, v in b.items()}
                                 for b in erg.get("beschreibungen") or [] if isinstance(b, dict)]
        g = erg.get("ganzes_diktat")
        if isinstance(g, dict) and g:                  # kaiscribe-ganzes-diktat-n1: Prüfpunkte (nur Schreibraum)
            erg["ganzes_diktat"] = {"weg": str(g.get("weg") or ""), "fehler": len(g.get("fehler") or []),
                                    "pruefen": [K.anzeige_maske(str(h), namen, geb) for h in g.get("pruefen") or []]}
        erg["klass_vorschlag"] = _maske_tief(erg.get("klass_vorschlag") or [], lambda x: K.anzeige_maske(x, namen, geb))
        b = erg.pop("birads", None)
        if b:                                          # fehlt = kein Knopf (kp, keine Mammo, keine Merkmal-Datei)
            erg["birads"] = dict(_maske_tief(b, lambda x: K.anzeige_maske(x, namen, geb)), an=self.birads_an(kuerzel))
        if erg.get("prompts"):
            erg["system_beschreibung"] = "Du bist ein radiologischer Schreibassistent. Antworte nur mit JSON."
        try:
            self.teil_b_sammeln(tag, fid, kuerzel, erg)
        except OSError:
            pass
        try:
            self.satz_falsch_schalten(tag, fid, kuerzel, erg)
        except OSError:
            pass
        erg["fassung"] = fassung
        return erg

    def anzeige_text(self, text, kuerzel):
        """kaiscribe-mammo-befundkonstanz-n1: ältere Abgaben im Korrigieren-Fenster ohne die Prüfzeile (Datei bleibt, wie sie ist)."""
        quelle, _f = self.ks_quelle(None)
        return BK.fassung(quelle).mammo_anzeige(text, kuerzel) if quelle and text and "Vorbefund vom" in text else text

    def teil_b_sammeln(self, tag, fid, kuerzel, erg):
        """grundgeruest-bau-b: „Senf n falsch“ (§8) und „alter Wortlaut → Standard“ (§9) je Tag sammeln – ohne
        Patientendaten (nur Fall-Kennung RHn, Kürzel, Senf-/Vorbefund-Wortlaut maskiert). Tagesliste: tagesliste_vorbefund.py."""
        import datetime as _dt  # noqa: PLC0415
        if not (erg.get("senf_falsch") or erg.get("standardisiert")):
            return
        heute = _dt.date.today().isoformat()
        p = os.path.join(self.basis_teil_b, heute + ".json")
        with self.lock:
            os.makedirs(self.basis_teil_b, exist_ok=True)
            try:
                with open(p, encoding="utf-8") as f:
                    d = json.load(f)
                d = d if isinstance(d, dict) else {}
            except (OSError, ValueError):
                d = {}
            fall = f"{tag}/{fid}/{kuerzel}"
            sf = d.setdefault("senf_falsch", {})
            for x in erg.get("senf_falsch") or []:
                sf[f"{fall}#{x.get('nr')}"] = {k2: x.get(k2) for k2 in ("nr", "untersuchung", "befund", "ergebnis")}
            st = d.setdefault("standard", {})
            for a, n in erg.get("standardisiert") or []:
                e = st.setdefault(f"{a} → {n}", {"alt": a, "neu": n, "faelle": []})
                if fall not in e["faelle"]:
                    e["faelle"].append(fall)
            tmp = p + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(d, f, ensure_ascii=False, indent=1)
            os.replace(tmp, p)

    def satz_falsch_schalten(self, tag, fid, kuerzel, erg):
        """„Satz N falsch“ (Satz-Bibliothek, Regel E): Eintrag N in der Schalter-Datei der Übung aus – nie gelöscht.
        Ohne Patientendaten (Nummer, Standard-Wortlaut, Fall-Kennung RHn, Kürzel). Liste: tools/wortlaut/bibliothek_schalter.py."""
        import datetime as _dt  # noqa: PLC0415
        neu = [x for x in erg.get("satz_falsch") or [] if isinstance(x, dict) and x.get("nr")]
        if not neu:
            return
        with self.lock:
            try:
                with open(self.satz_aus_pfad, encoding="utf-8") as f:
                    d = json.load(f)
                d = d if isinstance(d, dict) else {}
            except (OSError, ValueError):
                d = {}
            aus = d.setdefault("aus", {})
            for x in neu:
                aus.setdefault(str(int(x["nr"])), {"grund": "Satz falsch (Sprachbefehl)", "wer": kuerzel,
                                                   "fall": f"{tag}/{fid}", "beschreibung": x.get("beschreibung", ""),
                                                   "zeit": _dt.datetime.now().isoformat(timespec="seconds")})
            os.makedirs(os.path.dirname(self.satz_aus_pfad), exist_ok=True)
            tmp = self.satz_aus_pfad + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(d, f, ensure_ascii=False, indent=1)
            os.replace(tmp, self.satz_aus_pfad)

    def nb_ziel(self, kuerzel):
        """Zuletzt gewählte Einstellung → Vidierliste/→ Schreibraum des Kürzels (zentral, an jedem Gerät gleich)."""
        if not kuerzel:
            return None
        try:
            with open(self.nb_ziel_pfad, encoding="utf-8") as f:
                z = ((json.load(f).get(kuerzel) or {}).get("ziel"))
            return z if z in ("vidierliste", "schreibraum") else None
        except (OSError, ValueError, AttributeError):
            return None

    def nb_ziel_setzen(self, kuerzel, ziel):
        import datetime as _dt  # noqa: PLC0415
        with self.lock:
            try:
                with open(self.nb_ziel_pfad, encoding="utf-8") as f:
                    d = json.load(f)
                d = d if isinstance(d, dict) else {}
            except (OSError, ValueError):
                d = {}
            d[kuerzel] = {"ziel": ziel, "zeit": _dt.datetime.now().isoformat(timespec="seconds")}
            tmp = self.nb_ziel_pfad + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(d, f, ensure_ascii=False, indent=1)
            os.replace(tmp, self.nb_ziel_pfad)

    # ── kaiscribe-birads-auswahl-n1 ──
    def birads_katalog(self):
        """Merkmal-Datei (gemerkt, neu gelesen bei Änderung) oder None = Funktion aus."""
        try:
            mt = os.path.getmtime(self.birads_pfad)
            if self._birads[0] != mt:
                with open(self.birads_pfad, encoding="utf-8-sig") as f:
                    self._birads = (mt, json.load(f))
        except (OSError, ValueError):
            return None
        return self._birads[1] if isinstance(self._birads[1], dict) else None

    def birads_an(self, kuerzel):
        """Knopf „BI-RADS ein/aus“ des Kürzels (an jedem Gerät gleich); nie geschaltet = ein."""
        try:
            with open(self.birads_an_pfad, encoding="utf-8") as f:
                return bool((json.load(f).get(kuerzel) or {}).get("an", True))
        except (OSError, ValueError, AttributeError):
            return True

    def birads_an_setzen(self, kuerzel, an):
        import datetime as _dt  # noqa: PLC0415
        with self.lock:
            try:
                with open(self.birads_an_pfad, encoding="utf-8") as f:
                    d = json.load(f)
                d = d if isinstance(d, dict) else {}
            except (OSError, ValueError):
                d = {}
            d[kuerzel] = {"an": bool(an), "zeit": _dt.datetime.now().isoformat(timespec="seconds")}
            tmp = self.birads_an_pfad + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(d, f, ensure_ascii=False, indent=1)
            os.replace(tmp, self.birads_an_pfad)

    def birads_pruefen(self, tag, fid, kuerzel, befund, st, version):
        """Abgabe: Prüfzeilen „Normalsatz neben Auffälligkeit“ für den Schreibraum – nur, wenn der Knopf ein ist."""
        b = (st or {}).get("birads") or {}
        if not b or not self.birads_an(kuerzel):
            return []
        if st.get("text", "").strip() != befund.strip():      # von Hand geändert → der abgegebene Text zählt
            ev = [{"art": "birads", "id": z["id"], "an": True, "fest": True, "text": "", "anker": z["anker"], "satz_neu": z["satz"],
                   "mod": z["mod"], "wahl": z["wahl"]} for z in b.get("zeilen") or []]
            b = (self.nur_befund(tag, fid, ev, version, basis=befund, kuerzel=kuerzel) or {}).get("birads") or {}
        return list(b.get("pruef") or [])

    # ── kaiscribe-grundgeruest-bau-c §12: Schreibarbeitsplatz (Übung zuerst; Damen-PCs erst nach Georgs Freigabe) ──
    def sp_pfad(self, tag, kuerzel, fid, endung=".json"):
        if not (K.TAG_RE.match(tag) and K.FALL_RE.match(fid) and re.fullmatch(r"[a-z]{1,6}", kuerzel or "")):
            raise ValueError("eingabe")
        return os.path.join(self.basis_sp, tag, kuerzel, re.sub(r"[^\w-]", "_", fid) + endung)

    def sp_modul(self, version=None):
        quelle, _f = self.ks_quelle(version)
        return BK.fassung(quelle).schreibplatz() if quelle else None

    def sp_lesen(self, tag, kuerzel, fid, version=None):
        sp = self.sp_modul(version)
        return (sp, sp.laden(self.sp_pfad(tag, kuerzel, fid))) if sp else (None, None)

    def sp_schreiben(self, sp, tag, kuerzel, fid, d):
        p = self.sp_pfad(tag, kuerzel, fid)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        sp.speichern(p, d)

    def sp_abgabe(self, tag, fid, kuerzel, befund, ereignisse, basis="", version=None, antworten=None, bestand=None):
        """Nur-Befund-Abgabe → neue Fassung im Schreibarbeitsplatz (Bereiche aus nur_befund, wenn das Feld = Rechenstand,
        sonst Herkunft über den Satz-Vergleich). → Version oder None."""
        sp = self.sp_modul(version)
        if sp is None:
            return None
        stand = None
        try:
            st = self.nur_befund(tag, fid, ereignisse, version, basis=basis, kuerzel=kuerzel, antworten=antworten, bestand=bestand)
            if st and st.get("text", "").strip() == befund.strip():
                stand = {k: st.get(k) for k in ("diktiert", "standard", "gekoppelt", "rot", "notizen", "ganzes_diktat", "klaeren")
                         if k not in ("ganzes_diktat", "klaeren") or st.get(k)}
                g = stand.get("ganzes_diktat") or {}
                if g.get("weg") == "wartet":     # gross-schnell-n1: trotz fehlender KI abgegeben → Prüfzeile im Schreibraum
                    stand["ganzes_diktat"] = dict(g, weg="ohne_ki", pruefen=[
                        "KI nicht erreichbar – Befund nach dem bisherigen Weg, Schreibraum bitte ganz prüfen"])
            elif st:
                stand = {"notizen": st.get("notizen") or []}
            quelle, _f = self.ks_quelle(version)
            ws_h = BK.fassung(quelle).widerspruch_abgabe(befund, kuerzel) if quelle else []   # kaiscribe-widerspruchssperre-n1
            ws_h = list(ws_h or []) + self.birads_pruefen(tag, fid, kuerzel, befund, st, version)     # kaiscribe-birads-auswahl-n1
            if ws_h:
                stand = dict(stand or {}, notizen=list((stand or {}).get("notizen") or []) + ws_h)
        except Exception:   # noqa: BLE001 – Schreibplatz ist Zusatz, die Abgabe gilt trotzdem
            stand = None
        with self.lock:
            d = sp.laden(self.sp_pfad(tag, kuerzel, fid))
            kw = {}
            if "leistungen" in sp.abgabe.__code__.co_varnames:    # stt-risiko-pruefung-n1: Seite laut CAS-Leistung für die rote Prüfzeile
                roh = next((r for r in ((self._json_tag(tag, "roh.json") or {}).get("faelle") or [])
                            if isinstance(r, dict) and str(r.get("id") or "") == fid), {})
                kw["leistungen"] = [x for x in roh.get("leistungen") or [] if isinstance(x, dict)]
            d = sp.abgabe(d, befund, ereignisse, stand, **kw)
            self.sp_schreiben(sp, tag, kuerzel, fid, d)
        return d["version"]

    def sp_liste(self, kuerzel):
        out = []
        wurzel = self.basis_sp
        try:
            tage = sorted(os.listdir(wurzel), reverse=True)
        except OSError:
            return out
        for tag in tage[:14]:
            ordner = os.path.join(wurzel, tag, kuerzel)
            try:
                namen = sorted(n for n in os.listdir(ordner) if n.endswith(".json"))
            except OSError:
                continue
            for n in namen:
                try:
                    with open(os.path.join(ordner, n), encoding="utf-8") as f:
                        d = json.load(f)
                except (OSError, ValueError):
                    continue
                f_neu = (d.get("fassungen") or [{}])[-1]
                pz = [z.strip() for z in str(f_neu.get("text") or "").split("\n") if z.strip().startswith("⚠")] + \
                    [str(n2) for n2 in ((f_neu.get("stand") or {}).get("notizen") or []) if str(n2).lower().startswith("prüfen")] + \
                    [str(x) for x in (f_neu.get("stand") or {}).get("klaeren") or []]
                out.append({"tag": tag, "id": n[:-5], "version": d.get("version"), "zustand": d.get("zustand"),
                            "pruef": pz[:5],   # kaiscribe-senf-korrigieren-pruefzeile-n1: offene Prüfzeilen (Übungsliste)
                            "rueckfragen": sum(1 for r in d.get("rueckfragen") or [] if r.get("offen")),
                            "ton": any(os.path.isfile(os.path.join(ordner, f"{n[:-5]}.v{x.get('v')}.wav"))
                                       for x in d.get("fassungen") or [])})
        out.sort(key=lambda x: not x["pruef"])   # Fälle mit offener Prüfzeile zuerst (stabile Reihenfolge sonst)
        return out

    def geruest(self, tag, version=None):
        """Gerüst wie in der Ordi (geruest.py) für die KaiScribe-Fassung der Anfrage, sonst das der eingespielten."""
        for v in ([version] if version else []) + [None]:
            p = K.geruest_pfad(self.daten, tag, v)
            try:
                mt = os.path.getmtime(p) if p else None
            except OSError:
                continue
            k = ("geruest", tag, v)
            if k not in self._cache or self._cache[k][0] != mt:
                g = K.geruest_lesen(self.daten, tag, v)
                if g is None or (v and g.get("version") != v):
                    continue
                self._cache[k] = (mt, g)
            return self._cache[k][1]
        return None


def herkunft(handler, lan_an):
    """tailscale serve leitet über 127.0.0.1 weiter und setzt Tailscale-User-Login → 'tailscale'. LAN nur, wenn der
    LAN-Zugang ausdrücklich an ist UND die Gegenstelle im Ordi-Netz liegt. Alles andere zählt wie Tailscale (anonym)."""
    ip = handler.client_address[0]
    if lan_an and ip.startswith("10.168.110.") and not handler.headers.get("Tailscale-User-Login"):
        return "lan"
    return "tailscale"


GERUEST_WIE_NB = ("rg", "kp")     # kaiscribe-handsatz-wortlaut-n1: Gerüst beim Öffnen = „Nur Befund“ ohne Diktat; kp seit kaiscribe-zusatzdiktat-n1
MAX_TON = 9_000_000          # grundgeruest-bau-c: Ton einer Abgabe (16 kHz mono, ≈ 4,5 min)


def _zahl_s(x):
    try:
        v = float(x)
        return round(v, 3) if 0 <= v < 7200 else None
    except (TypeError, ValueError):
        return None


def _nb_antworten(roh):
    """diagnose-beschreibung-n1: {id(64 hex): Text | {"ohne_ki": Grund}} → dict, None (Schritt aus: alter Browser) bzw.
    False (kaputt)."""
    if roh is None:
        return None
    if not isinstance(roh, dict) or len(roh) > 200:
        return False
    out = {}
    for k_, v in roh.items():
        if not _SCHLUESSEL_RE.match(str(k_)):
            return False
        if isinstance(v, dict):
            out[str(k_)] = {"ohne_ki": str(v.get("ohne_ki") or "ki_fehler")[:40]}
        elif isinstance(v, str) and len(v) <= 8000:
            out[str(k_)] = v
        else:
            return False
    return out


def _maske_tief(x, f):
    """Alle Texte einer verschachtelten Liste maskieren (Vorschlagszeile, klassifikation-erkennen-n1); Schlüssel bleiben."""
    if isinstance(x, str):
        return f(x)
    if isinstance(x, dict):
        return {k: (v if k in ("id", "gruppe", "wahl") else _maske_tief(v, f)) for k, v in x.items()}
    return [_maske_tief(v, f) for v in x] if isinstance(x, (list, tuple)) else x


def _birads_ereignis(e):
    """Klick auf die Merkmal-Auswahl (birads-auswahl-n1): nur bekannte Felder, gekürzt → Ereignis oder None."""
    kid, wort = str(e.get("id") or ""), r"[\w-]{1,40}"
    a = e.get("anker") if isinstance(e.get("anker"), dict) else {}
    if not re.fullmatch(r"[0-9a-f]{16}", kid):
        return None
    x = {"art": "birads", "id": kid, "an": bool(e.get("an")), "text": "",
         "anker": {**{k: str(a.get(k) or "")[:n] for k, n in (("satz", 2000), ("art", 20), ("seite", 12), ("uhr", 4))},
                   "k": a["k"] if type(a.get("k")) is int and 0 <= a["k"] < 50 else 0,
                   **({"mod": a["mod"]} if a.get("mod") in ("mammo", "sono") else {})}}
    if e.get("fest"):
        w = e.get("wahl") if isinstance(e.get("wahl"), dict) else {}
        x.update(fest=True, satz_neu=str(e.get("satz_neu") or "")[:4000], mod=str(e.get("mod") or "")[:8],
                 wahl={k: [str(y)[:40] for y in v[:30]] for k, v in list(w.items())[:30] if re.fullmatch(wort, str(k)) and isinstance(v, list)})
        return x
    if not re.fullmatch(wort, str(e.get("merkmal") or "")) or not re.fullmatch(wort, str(e.get("wert") or "")):
        return None
    x.update(merkmal=str(e["merkmal"]), wert=str(e["wert"]))
    return x


def _klass_ereignis(e):
    """Klick auf die Vorschlagszeile (klassifikation-erkennen-n1): nur bekannte Felder, gekürzt → Ereignis oder None."""
    kid = str(e.get("id") or "")
    if not re.fullmatch(r"\d{1,3}:[\wäöüß-]{1,40}:[\wäöüß-]{0,80}(?::[A-Z]{3}\d{1,2})?|nerv:[a-z_]{1,40}", kid):
        return None
    x = {"art": "klass", "id": kid, "an": bool(e.get("an")), "text": ""}
    if e.get("fest"):
        r, v = (e.get(k) if isinstance(e.get(k), dict) else {} for k in ("rueck", "v"))
        zeilen = lambda k: [str(y)[:1000] for y in (r.get(k) if isinstance(r.get(k), list) else [])[:40]]  # noqa: E731
        x.update(fest=True, rueck={"titel": str(r.get("titel") or "")[:300], "e_alt": zeilen("e_alt"), "e_neu": zeilen("e_neu"), "b_neu": zeilen("b_neu"),
                                   "b_weg": [[str(y[0])[:1000], str(y[1])[:1000]] for y in (r.get("b_weg") if isinstance(r.get("b_weg"), list) else [])[:40]
                                             if isinstance(y, list) and len(y) == 2]},
                 v={k: str(v.get(k) or "")[:600] for k in ("text", "grund", "gruppe", "titel")})
    return x


def _ereignisse(ev):
    """Nur-Befund-Ereignisse prüfen (art/text/alt/nr; grundgeruest-bau-c: ton [von, bis] s + Wortzeitstempel) → Liste
    oder None (Eingabefehler)."""
    if not isinstance(ev, list) or len(ev) > 400:
        return None
    out = []
    for e in ev:
        if isinstance(e, dict) and e.get("art") in ("klass", "birads"):
            k = _klass_ereignis(e) if e["art"] == "klass" else _birads_ereignis(e)
            if k is None:
                return None
            out.append(k)
            continue
        if isinstance(e, dict) and e.get("art") == "handsatz":     # kaiscribe-handsatz-wortlaut-n1: von Hand eingefügte Sätze
            l_ = e.get("saetze")
            if not isinstance(l_, list) or len(l_) > 200:
                return None
            out.append({"art": "handsatz", "text": "", "saetze": [str(x)[:2000] for x in l_]})
            continue
        if not isinstance(e, dict) or str(e.get("art") or "diktat") not in ("diktat", "ersetzen", "pruef_weg", "nd_neu", "doch", "cursor"):
            return None
        x = {"art": str(e.get("art") or "diktat"), "text": str(e.get("text") or "")[:4000]}
        if x["art"] == "pruef_weg":            # kaiscribe-senf-korrigieren-pruefzeile-n1: × an einer roten Prüfzeile
            x["zeile"] = str(e.get("zeile") or "")[:1000]
        if e.get("gesehen"):                   # ganzes-diktat-n1: rechte Seite beim Diktat („Streiche Punkt 3“)
            x["gesehen"] = str(e["gesehen"])[:8000]
        if x["art"] == "cursor":               # zusatzdiktat-n1: Nachdiktat an der Cursorstelle – braucht den ganzen Text
            x["gesehen"] = str(e.get("gesehen") or "")[:40000]
            x["pos"] = e["pos"] if isinstance(e.get("pos"), int) and 0 <= e["pos"] <= 40000 else 0
        if x["art"] == "ersetzen":
            x["alt"] = str(e.get("alt") or "")[:4000]
            x["nr"] = int(e["nr"]) if isinstance(e.get("nr"), int) and 0 <= e["nr"] < 1000 else None
        t = e.get("ton")
        if isinstance(t, list) and len(t) == 2 and None not in (_zahl_s(t[0]), _zahl_s(t[1])):
            x["ton"] = [_zahl_s(t[0]), _zahl_s(t[1])]
        w = e.get("woerter")
        if isinstance(w, list):
            ww = [{"w": str(y.get("w") or "")[:60], "von": _zahl_s(y.get("von")), "bis": _zahl_s(y.get("bis"))}
                  for y in w[:600] if isinstance(y, dict)]
            ww = [y for y in ww if y["von"] is not None and y["bis"] is not None]
            if ww:
                x["woerter"] = ww
        out.append(x)
    return out


class Handler(BaseHTTPRequestHandler):
    server_version = "KaiScribeUebung/" + K.VERSION
    dienst: Dienst = None  # type: ignore[assignment]

    def log_message(self, *a):        # kein Zugriffsprotokoll mit Inhalten/Pfaden
        return

    # ── Antworten ──
    def _kopf_sicher(self):
        o = self.headers.get("Origin") or ""
        if o == PAGES_HERKUNFT:
            self.send_header("Access-Control-Allow-Origin", o)
            self.send_header("Vary", "Origin")
            self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization, X-Uebung-Version")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Private-Network", "true")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cache-Control", "no-store")

    def _json(self, code, obj, extra=None):
        b = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self._kopf_sicher()
        self.end_headers()
        self.wfile.write(b)

    def _bytes(self, code, b, typ, name=None):
        self.send_response(code)
        self.send_header("Content-Type", typ)
        self.send_header("Content-Length", str(len(b)))
        if name:
            self.send_header("Content-Disposition", f'attachment; filename="{name}"')
        self._kopf_sicher()
        self.end_headers()
        self.wfile.write(b)

    def do_OPTIONS(self):  # noqa: N802
        self.send_response(204)
        self._kopf_sicher()
        self.send_header("Content-Length", "0")
        self.end_headers()

    def _koerper(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n <= 0 or n > MAX_KOERPER:
            return {}
        try:
            d = json.loads(self.rfile.read(n).decode("utf-8"))
            return d if isinstance(d, dict) else {}
        except (ValueError, UnicodeDecodeError):
            return {}

    def _wer(self):
        a = self.headers.get("Authorization") or ""
        return self.dienst.sitzungen.wer(a[7:] if a.startswith("Bearer ") else "")

    def _variante(self, q):
        return K.variante_fuer(herkunft(self, self.dienst.lan), (q.get("variante") or ["anonym"])[0])

    # ── GET ──
    def do_GET(self):  # noqa: N802
        u = urllib.parse.urlsplit(self.path)
        q = urllib.parse.parse_qs(u.query)
        if WM is not None and WM.zustaendig(u.path):        # Reiter „Wortlautliste“ (eigenes Modul)
            return WM.get(self, u.path, q)
        if u.path.startswith("/api/"):
            return self._api_get(u.path, q)
        return self._statisch(u.path)

    def _kuerzel_hinweis(self):
        """Nur ein Hinweis, welches Kürzel diesen Browser zuletzt benutzt hat (kein Zugang!) → dessen Versionswahl für „/“."""
        m = re.search(r"(?:^|;\s*)uebung_k=([a-z]{2})(?:;|$)", self.headers.get("Cookie") or "")
        return m.group(1) if m and m.group(1) in K.KUERZEL else None

    def _statisch(self, pfad):
        d = self.dienst
        rel = urllib.parse.unquote(pfad).lstrip("/") or "index.html"
        if any(t.startswith("_ks") for t in re.split(r"[\\/]", rel)):
            return self._json(404, {"fehler": "nicht da"})       # ordi-setting-n1: source_code der Versionen nie ausliefern
        if rel == "uebung-version.js":          # Versionsleiste (liegt beim Programm, nicht im Web-Bau)
            try:
                with open(os.path.join(HIER, "uebung_version.js"), "rb") as f:
                    return self._bytes(200, f.read(), "application/javascript; charset=utf-8")
            except OSError:
                return self._json(404, {"fehler": "nicht da"})
        m = d.manifest()
        tag, wurzel = None, os.path.realpath(d.web)
        mv = re.match(r"^v/([0-9.]+)(?:/(.*))?$", rel)
        if mv and m and K.version_art(m, mv.group(1)) and K.version_da(d.versionen, mv.group(1)):
            tag, rel = mv.group(1), (mv.group(2) or "index.html")
        elif m and (mv or rel == "index.html" or not os.path.isfile(os.path.join(wurzel, rel))):
            # „/“, unbekannte Seiten und nicht (mehr) angebotene Versionen: gewählte Version des Kürzels, sonst Heute live
            k = self._kuerzel_hinweis()
            tag = d.aktiv(k) if k else K.wahl_aufloesen("live", m, d.versionen)
            if K.version_da(d.versionen, tag):
                rel = "index.html"
            else:
                tag = None                      # Versions-Bau fehlt → alte Einzel-App unter web/
        if tag:
            wurzel = os.path.realpath(os.path.join(d.versionen, tag))
        voll = os.path.realpath(os.path.join(wurzel, rel))
        if not voll.startswith(wurzel + os.sep) and voll != wurzel:
            return self._json(404, {"fehler": "nicht da"})
        if not os.path.isfile(voll):
            voll = os.path.join(wurzel, "index.html")
        try:
            with open(voll, "rb") as f:
                b = f.read()
        except OSError:
            return self._json(404, {"fehler": "nicht da"})
        typ = mimetypes.guess_type(voll)[0] or "application/octet-stream"
        if typ.startswith("text/") or typ in ("application/javascript", "application/json"):
            typ += "; charset=utf-8"
        if tag and os.path.basename(voll) == "index.html":
            b = K.index_mit_versionsleiste(b, tag, K.version_art(m, tag))
        if WM is not None and os.path.basename(voll) == "index.html":
            b = WM.index_einhaengen(d, b)          # Knopf „Wortlautliste“ (nur wenn das Modul an ist)
        self._bytes(200, b, typ)

    def _version_der_anfrage(self, k, body=None):
        """KaiScribe-Version, aus der eine Abgabe/Korrektur kommt: Kopf der Versionsleiste, sonst Angabe im Körper,
        sonst die gewählte Version des Kürzels."""
        for v in (self.headers.get("X-Uebung-Version"), (body or {}).get("version")):
            if v and K.VERSION_RE.match(str(v)):
                return str(v)
        return self.dienst.aktiv(k)

    def _api_get(self, pfad, q):
        d = self.dienst
        if pfad == "/api/status":
            return self._json(200, {"dienst": "kaiscribe-uebung", "version": K.VERSION, "variante": self._variante(q),
                                    "kuerzel": list(K.KUERZEL), "versionen": d.versions_info()})
        k = self._wer()
        if not k:
            return self._json(401, {"fehler": "anmelden"})
        tag = (q.get("tag") or [""])[0]
        var = self._variante(q)
        if pfad == "/api/version":
            vi = d.versions_info(k)
            return self._json(200, vi or {"liste": [], "wahl": "live", "aktiv": None})
        if pfad == "/api/nbziel":
            return self._json(200, {"ziel": d.nb_ziel(k) or "vidierliste"})
        if pfad == "/api/tage":
            # ferien-viele-tage-n1: je Tag Fälle gesamt/je Arzt/je Art (nur Zahlen) für die Tagesauswahl
            tg = K.tage(d.daten)
            return self._json(200, {"tage": tg, "variante": var, "kuerzel": k, "stt_rest_s": d.zaehler.stt_rest_s(k),
                                    "info": {t: d.tag_info(t) for t in tg}, "arten": K.ART_NAMEN})
        if pfad == "/api/schreibplatz/liste":     # grundgeruest-bau-c §12: Nur-Befund-Abgaben mit Schreibplatz-Daten
            return self._json(200, {"faelle": d.sp_liste(k)})
        if not K.TAG_RE.match(tag):
            return self._json(400, {"fehler": "tag"})
        if pfad == "/api/faelle":
            s = d.spiegel(tag, var)
            if not s:
                return self._json(404, {"fehler": "tag nicht gespiegelt"})
            art = (q.get("art") or [""])[0]                # ferien-viele-tage-n1: Filter „nur Röntgen“/„nur Sono“ …
            if art and art not in K.ARTEN:
                return self._json(400, {"fehler": "art"})
            faelle = [{"id": f["id"], "zeit": f.get("zeit"), "untersuchungen": f.get("untersuchungen"),
                       "alter": f.get("alter"), "geschlecht": f.get("geschlecht"), "art": K.fall_arten(f),
                       "abgegeben": (k, tag, f["id"]) in d.abgaben or self._abgabe_datei(tag, k, f["id"]) is not None,
                       "korrigiert": (k, tag, f["id"]) in d.abgaben
                       and os.path.isfile(self._korrektur_pfad(d.abgaben[(k, tag, f["id"])])),
                       **({"vidierliste": str(f["vidierliste"])} if f.get("vidierliste") else {})}   # nachdiktat: Beispielfall
                      for f in s.get("faelle") or [] if not art or art in K.fall_arten(f)]   # ordi-setting-n1: kp UND rg
            return self._json(200, {"tag": tag, "variante": var, "faelle": faelle, "senf_fehlt": s.get("senf_fehlt", 0),
                                    "art": art or None})
        fid = (q.get("id") or [""])[0]
        if not K.FALL_RE.match(fid):
            return self._json(400, {"fehler": "id"})
        f = d.fall(tag, var, fid, k)
        if not f:
            return self._json(404, {"fehler": "fall"})
        if pfad == "/api/fall":
            d.zaehler.zaehlen(k, "fall")
            # kaiscribe-uebung-ordi-setting-n1: Gerüst wie in der Ordi – Fassung der Seite (Versionsleiste), Konfiguration
            # des angemeldeten Kürzels (kp Kompakt-Vorschlag, rg IB-Lab-Gerüst)
            v = self._version_der_anfrage(k)
            return self._json(200, {"tag": tag, "variante": var,
                                    "fall": d.fall_offen(tag, f, k, v)})
        if pfad == "/api/bestand":                    # nachdiktat-vidierliste-n1: geschriebener Befund zum Ändern
            if not d.bestand_an(k, self._version_der_anfrage(k)):
                return self._json(409, {"fehler": "in dieser Version nicht eingeschaltet"})
            b = d.bestand(tag, fid, k)
            return self._json(200, b) if b else self._json(404, {"fehler": "noch kein geschriebener Befund"})
        if pfad == "/api/loesung":
            ab = d.abgaben.get((k, tag, fid))
            if not ab:
                return self._json(403, {"fehler": "erst abgeben"})
            d.zaehler.zaehlen(k, "loesung")
            echt = f.get("loesung") or ""
            kj = K.korrektur_lesen(self._korrektur_pfad(ab))
            korr = kj.get("korrigiert") if kj else None
            ab, korr = dict(ab, befund=d.anzeige_text(ab["befund"], k)), d.anzeige_text(korr, k)
            # NACHTRAG Georg 09.12.: die Lösung (damals vidierter Befund) weiter zeigen, aber NICHT vergleichen – keine
            # Unterschieds-Markierung, keine Gegenüberstellung. Für ältere Bauten (Versionswahl) kommen Abgabe/Korrektur
            # als unmarkierter Text, ohne Prozentzahl.
            ohne = {"gleich": 0, "fehlt": 0, "neu": 0, "aehnlich_prozent": "–"}
            return self._json(200, {"loesung": echt, "vergleich": False, "diff": [["=", ab["befund"]]], "zahlen": ohne,
                                    "abgabe": ab["befund"], "korrektur": korr,
                                    "diff_korrektur": [["=", korr]] if korr is not None else None,
                                    "zahlen_korrektur": ohne if korr is not None else None})
        if pfad == "/api/korrektur":
            ab = d.abgaben.get((k, tag, fid))
            if not ab:
                return self._json(403, {"fehler": "erst abgeben"})
            kj = K.korrektur_lesen(self._korrektur_pfad(ab))
            return self._json(200, {"abgegeben": d.anzeige_text(ab["befund"], k),
                                    "korrigiert": d.anzeige_text(kj.get("korrigiert"), k) if kj else None,
                                    "fassungen": len(kj["fassungen"]) if kj else 0, "zeit": kj.get("zeit") if kj else None,
                                    "ablage": os.path.basename(ab["datei"]), "versuch": ab.get("versuch", 1)})
        if pfad in ("/api/schreibplatz", "/api/schreibplatz/ton"):
            try:
                sp, sd = d.sp_lesen(tag, k, fid, self._version_der_anfrage(k))
            except ValueError:
                return self._json(400, {"fehler": "eingabe"})
            if sp is None or not sd or not sd.get("fassungen"):
                return self._json(404, {"fehler": "kein schreibplatz"})
            try:
                v = int((q.get("v") or ["0"])[0]) or sd["version"]
            except ValueError:
                return self._json(400, {"fehler": "eingabe"})
            if pfad == "/api/schreibplatz/ton":
                p = d.sp_pfad(tag, k, fid, f".v{v}.wav")
                if not os.path.isfile(p):
                    return self._json(404, {"fehler": "kein ton"})
                with open(p, "rb") as fh:
                    return self._bytes(200, fh.read(), "audio/wav")
            a = sp.ansicht(sd, v)
            a["ton"] = os.path.isfile(d.sp_pfad(tag, k, fid, f".v{a['v']}.wav"))
            a["regeln"] = {x: sp.regeln().get(x) for x in ("tempo", "tempo_start", "ruecksprung_s", "spulen_s", "tasten",
                                                         "fusschalter", "rueckfrage_knopf", "herkunft")}
            return self._json(200, a)
        if pfad == "/api/word":
            p = self._abgabe_datei(tag, k, fid)
            if not p:
                return self._json(404, {"fehler": "keine abgabe"})
            with open(p, "rb") as fh:
                b = fh.read()
            d.zaehler.zaehlen(k, "word")
            return self._bytes(200, b, "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                               os.path.basename(p))
        return self._json(404, {"fehler": "pfad"})

    def _sp_ton(self, q):
        """grundgeruest-bau-c §12: Ton (WAV, 16 kHz) zur Fassung v einer eigenen Nur-Befund-Abgabe ablegen. Die Datei
        bleibt vollständig (auch die Sprachbefehle) – übersprungen wird erst beim Abspielen."""
        d = self.dienst
        k = self._wer()
        n = int(self.headers.get("Content-Length") or 0)
        if not k:
            return self._json(401, {"fehler": "anmelden"})
        if n <= 44 or n > MAX_TON:
            return self._json(413 if n > MAX_TON else 400, {"fehler": "ton"})
        b = self.rfile.read(n)
        tag, fid = (q.get("tag") or [""])[0], (q.get("id") or [""])[0]
        try:
            v = int((q.get("v") or ["0"])[0])
            p = d.sp_pfad(tag, k, fid, f".v{v}.wav")
        except ValueError:
            return self._json(400, {"fehler": "eingabe"})
        if not b.startswith(b"RIFF") or b[8:12] != b"WAVE":
            return self._json(400, {"fehler": "ton"})
        sp, sd = d.sp_lesen(tag, k, fid, self._version_der_anfrage(k))
        if sp is None or not any(x.get("v") == v for x in (sd or {}).get("fassungen") or []):
            return self._json(404, {"fehler": "kein schreibplatz"})
        with d.lock:
            with open(p + ".tmp", "wb") as fh:
                fh.write(b)
            os.replace(p + ".tmp", p)
            sd = sp.laden(d.sp_pfad(tag, k, fid))
            for x in sd.get("fassungen") or []:
                if x.get("v") == v:
                    x["ton"] = {"datei": os.path.basename(p), "dauer": round(max(0, n - 44) / 32000.0, 2)}
            d.sp_schreiben(sp, tag, k, fid, sd)
        return self._json(200, {"ok": True, "v": v})

    @staticmethod
    def _korrektur_pfad(ab):
        d = ab["datei"]
        return (d[:-5] if d.endswith(".docx") else d) + ".korrektur.json"

    def _abgabe_datei(self, tag, k, fid):
        ab = self.dienst.abgaben.get((k, tag, fid))
        if ab and os.path.isfile(ab["datei"]):
            return ab["datei"]
        return None

    # ── POST ──
    def do_POST(self):  # noqa: N802
        d = self.dienst
        u = urllib.parse.urlsplit(self.path)
        q = urllib.parse.parse_qs(u.query)
        if u.path == "/api/schreibplatz/ton":
            return self._sp_ton(q)
        body = self._koerper()
        if WM is not None and WM.zustaendig(u.path):        # Reiter „Wortlautliste“ (eigenes Modul)
            return WM.post(self, u.path, body)
        if u.path == "/api/anmelden":
            if body.get("wechsel"):            # Versionswechsel: Einmal-Code der vorigen Seite statt Kennwort
                t = d.sitzungen.wechsel_einloesen(body.get("wechsel"))
                if not t:
                    return self._json(403, {"fehler": "wechsel abgelaufen"})
            else:
                t, fehler = d.sitzungen.anmelden(body.get("kuerzel"), body.get("kennwort") or "")
                if not t:
                    return self._json(403 if fehler == "falsch" else 429, {"fehler": fehler})
            k = d.sitzungen.wer(t)
            d.zaehler.zaehlen(k, "anmeldung")
            return self._json(200, {"token": t, "kuerzel": k, "variante": self._variante(q),
                                    "stt_rest_s": d.zaehler.stt_rest_s(k), "versionen": d.versions_info(k)},
                              {"Set-Cookie": f"uebung_k={k}; Path=/; Max-Age=31536000; SameSite=Strict; Secure; HttpOnly"})
        k = self._wer()
        if not k:
            return self._json(401, {"fehler": "anmelden"})
        if u.path == "/api/abmelden":
            a = self.headers.get("Authorization") or ""
            d.sitzungen.abmelden(a[7:])
            return self._json(200, {"ok": True})
        if u.path == "/api/version":
            # Versionswahl je Kürzel speichern (Server, gilt an jedem Gerät) → Einmal-Code fürs Neuladen ohne Kennwort
            m = d.manifest()
            wahl = str(body.get("wahl") or "")
            if not m or not K.wahl_gueltig(wahl, m):
                return self._json(400, {"fehler": "version"})
            if wahl == "morgen" and not (m.get("morgen") and K.version_da(d.versionen, m["morgen"])):
                return self._json(409, {"fehler": "keine Morgen-Version"})
            if wahl not in K.WAHL_SYMBOLE and not K.version_da(d.versionen, wahl):
                return self._json(409, {"fehler": "version nicht gebaut"})
            d.wahl.setzen(k, wahl)
            d.zaehler.zaehlen(k, "version")
            a = self.headers.get("Authorization") or ""
            return self._json(200, {"ok": True, "wahl": wahl, "aktiv": d.aktiv(k), "wechsel": d.sitzungen.wechsel_code(a[7:]),
                                    "ziel": f"/v/{d.aktiv(k)}/?uebung"})
        if u.path == "/api/stt":
            # Vor jeder Aufnahme: Rest abfragen ("sekunden": 0) bzw. nach der Aufnahme buchen ("sekunden": Audio-s)
            s = body.get("sekunden")
            try:
                s = max(0, min(3600, int(float(s or 0))))
            except (TypeError, ValueError):
                s = 0
            if s:
                d.zaehler.zaehlen(k, "stt_s", s * K.STT_FAKTOR)
            return self._json(200, {"stt_rest_s": d.zaehler.stt_rest_s(k), "faktor": K.STT_FAKTOR})
        if u.path == "/api/befund":
            # Befund wie in der Ordi: EXE-Kette der Fassung, Modell-Antworten vom Browser (Runden bis fertig)
            tag, fid = str(body.get("tag") or ""), str(body.get("id") or "")
            diktat = str(body.get("diktat") or "")[:20000]
            # kaiscribe-knie-ganzbein-n1: unberührtes IB-Lab-Gerüst (Vollansicht) = EXE-Modus GERUEST → neuer Befund,
            # nicht diktierte Gerüst-Teile bleiben (befundfeld.geruest_erhalten der Fassung)
            geruest = str(body.get("geruest") or "")[:20000]
            ant = body.get("antworten") or {}
            if not K.TAG_RE.match(tag) or not K.FALL_RE.match(fid) or not isinstance(ant, dict) or len(ant) > MAX_ANTWORTEN:
                return self._json(400, {"fehler": "eingabe"})
            antworten = {}
            for kk, vv in ant.items():
                if not _SCHLUESSEL_RE.match(str(kk)):
                    return self._json(400, {"fehler": "eingabe"})
                if isinstance(vv, dict):
                    antworten[kk] = {"ohne_ki": str(vv.get("ohne_ki") or "ki_fehler")[:40]}
                elif isinstance(vv, str):
                    antworten[kk] = vv[:60000]
                else:
                    return self._json(400, {"fehler": "eingabe"})
            if not d.fall(tag, self._variante(q), fid, k):
                return self._json(404, {"fehler": "fall"})
            try:
                erg = d.befund(tag, fid, diktat, antworten, self._version_der_anfrage(k, body), geruest=geruest)
            except Exception as ex:   # noqa: BLE001 – nie Inhalte ins Protokoll/an den Browser, nur die Art
                d.zaehler.zaehlen(k, "befund_fehler")
                return self._json(500, {"fehler": "kette", "art": type(ex).__name__})
            if erg is None:
                return self._json(409, {"fehler": "keine Fassung"})
            if erg.get("fertig"):
                d.zaehler.zaehlen(k, "befund")
            return self._json(200, erg)
        if u.path == "/api/live":
            # kaiscribe-geruest-n2: Gerüst beim Öffnen + Live-Check rechts (grau/farbig) wie die EXE, ohne Modell
            tag, fid = str(body.get("tag") or ""), str(body.get("id") or "")
            diktat = str(body.get("diktat") or "")[:20000]
            if not K.TAG_RE.match(tag) or not K.FALL_RE.match(fid):
                return self._json(400, {"fehler": "eingabe"})
            if not d.fall(tag, self._variante(q), fid, k):
                return self._json(404, {"fehler": "fall"})
            try:
                erg = d.geruest_live(tag, fid, diktat, self._version_der_anfrage(k, body))
            except Exception as ex:   # noqa: BLE001
                return self._json(500, {"fehler": "geruest", "art": type(ex).__name__})
            if erg is None:
                return self._json(409, {"fehler": "kein Gerüst"})
            return self._json(200, erg)
        if u.path == "/api/nurbefund":
            # kaiscribe-grundgeruest-bau-a: Nur-Befund (rg) – Befund aus Gerüst + Ereignissen mit nur_befund der Fassung
            tag, fid = str(body.get("tag") or ""), str(body.get("id") or "")
            ev = body.get("ereignisse") or []
            basis = str(body.get("basis") or "")[:60000]
            if not K.TAG_RE.match(tag) or not K.FALL_RE.match(fid) or not isinstance(ev, list) or len(ev) > 400:
                return self._json(400, {"fehler": "eingabe"})
            antworten = _nb_antworten(body.get("antworten"))   # diagnose-beschreibung-n1: KI-Antworten des Browsers
            if antworten is False:
                return self._json(400, {"fehler": "eingabe"})
            ereignisse = _ereignisse(ev)
            if ereignisse is None:
                return self._json(400, {"fehler": "eingabe"})
            if not d.fall(tag, self._variante(q), fid, k):
                return self._json(404, {"fehler": "fall"})
            try:
                if body.get("vorschau"):
                    ereignisse = d.hermes_vorschau(ereignisse, self._version_der_anfrage(k, body), k)
                erg = d.nur_befund(tag, fid, ereignisse, self._version_der_anfrage(k, body), basis=basis, kuerzel=k,
                                   antworten=antworten, bestand=str(body.get("bestand") or "")[:60000])
            except Exception as ex:   # noqa: BLE001
                return self._json(500, {"fehler": "nurbefund", "art": type(ex).__name__})
            if erg is None:
                return self._json(409, {"fehler": "kein Gerüst"})
            if erg.get("nachdiktat"):               # der Browser braucht nur die Schalter, den Text hat er schon
                erg["nachdiktat"] = {x: erg["nachdiktat"].get(x) for x in ("aktiv", "neu", "gesperrt")}
            return self._json(200, erg)
        if u.path == "/api/notiz":          # kaiscribe-notiz-hermes-n1: „Notiz an Hermes: …“ trennen bzw. ablegen
            tag, fid = str(body.get("tag") or ""), str(body.get("id") or "")
            if not K.TAG_RE.match(tag) or not K.FALL_RE.match(fid) or body.get("aktion") not in ("trennen", "ablegen") \
                    or body["aktion"] == "ablegen" and (not str(body.get("text") or "").strip()
                                                        or not re.fullmatch(r"[0-9a-z]{6,32}", str(body.get("notiz_id") or ""))):
                return self._json(400, {"fehler": "eingabe"})
            fall = d.fall(tag, self._variante(q), fid, k)
            if not fall:
                return self._json(404, {"fehler": "fall"})
            try:
                erg = d.hermes(tag, fall, k, body, self._version_der_anfrage(k, body))
            except Exception as ex:   # noqa: BLE001 – nie Inhalte
                return self._json(500, {"fehler": "notiz", "art": type(ex).__name__})
            return self._json(200, erg) if erg else self._json(409, {"fehler": "aus"})
        if u.path == "/api/birads":                # kaiscribe-birads-auswahl-n1: Knopf „BI-RADS ein/aus“, je Kürzel gemerkt
            if not isinstance(body.get("an"), bool):
                return self._json(400, {"fehler": "eingabe"})
            d.birads_an_setzen(k, body["an"])
            return self._json(200, {"an": body["an"]})
        if u.path == "/api/nbziel":
            # Einstellung → Vidierliste/→ Schreibraum: IMMER die letzte merken (Georg 12.12.), je Kürzel zentral
            z = str(body.get("ziel") or "")
            if z not in ("vidierliste", "schreibraum"):
                return self._json(400, {"fehler": "eingabe"})
            d.nb_ziel_setzen(k, z)
            return self._json(200, {"ziel": z})
        if u.path == "/api/abgabe":
            tag, fid = str(body.get("tag") or ""), str(body.get("id") or "")
            befund, diktat = str(body.get("befund") or "")[:60000], str(body.get("diktat") or "")[:60000]
            if not K.TAG_RE.match(tag) or not K.FALL_RE.match(fid) or not befund.strip():
                return self._json(400, {"fehler": "eingabe"})
            var = self._variante(q)
            f = d.fall(tag, var, fid, k)
            if not f:
                return self._json(404, {"fehler": "fall"})
            gelesen, nd_hinweis = str(body.get("bestand") or "")[:60000], ""
            if gelesen.strip():                      # nachdiktat-vidierliste-n1: bestehenden Befund ändern (Prüfung wie die Brücke)
                ev = _ereignisse(body.get("ereignisse") or [])
                if ev is None:
                    return self._json(400, {"fehler": "eingabe"})
                try:
                    neu, nd_hinweis, code = d.nachdiktat_abgabe(tag, fid, k, befund, ev, str(body.get("basis") or "")[:60000],
                                                                self._version_der_anfrage(k, body),
                                                                _nb_antworten(body.get("antworten")) or None, gelesen)
                except Exception as ex:   # noqa: BLE001
                    return self._json(500, {"fehler": "nachdiktat", "art": type(ex).__name__})
                if neu is None:
                    return self._json(code, {"fehler": nd_hinweis} if code != 200 else {"ok": False, "nichts": True, "hinweis": nd_hinweis})
                befund = neu
            try:
                ordner = d.ablage_ordner(tag, k)
            except OSError:
                return self._json(500, {"fehler": "ablage"})
            name = K.ablage_name(fid, k)
            with d.lock:
                n = 1
                while os.path.exists(os.path.join(ordner, name + ("" if n == 1 else f"_{n}") + ".docx")):
                    n += 1
                stamm = os.path.join(ordner, name + ("" if n == 1 else f"_{n}"))
                docx = K.docx_cas(f, befund, k, tag)
                with open(stamm + ".docx", "xb") as fh:
                    fh.write(docx)
                version = self._version_der_anfrage(k, body)
                kopf = (f"{fid} · {'; '.join(f.get('untersuchungen') or [])} · Übung {k} · Tag {tag}"
                        + (f" · KaiScribe {version}" if version else ""))
                with open(stamm + ".html", "x", encoding="utf-8") as fh:
                    fh.write(K.abgabe_html(kopf, befund, diktat))     # ordi-setting-n1: ohne Vergleich mit damals
                nb = {}
                if str(body.get("ziel") or "") in ("vidierliste", "schreibraum"):   # Nur-Befund: Ziel + Notizen je Befund
                    nb["ziel"] = str(body["ziel"])
                if isinstance(body.get("notizen"), list) and body["notizen"]:
                    nb["notizen"] = [str(x)[:500] for x in body["notizen"][:20]]
                if nb:
                    with open(stamm + ".ziel.json", "x", encoding="utf-8") as fh:
                        json.dump(nb, fh, ensure_ascii=False)
                d.abgaben[(k, tag, fid)] = {"befund": befund, "datei": stamm + ".docx", "versuch": n, **nb,
                                            **({"version": version} if version else {}),
                                            **({"probe": True} if body.get("probe") else {})}
                d.abgaben_sichern()
            d.zaehler.zaehlen(k, "abgabe")
            sp_v = None
            if isinstance(body.get("ereignisse"), list):     # grundgeruest-bau-c §12: Nur-Befund → Schreibarbeitsplatz
                ev = _ereignisse(body["ereignisse"])
                if ev is not None:
                    try:
                        sp_v = d.sp_abgabe(tag, fid, k, befund, ev, str(body.get("basis") or "")[:60000], version,
                                           antworten=_nb_antworten(body.get("antworten")) or None, bestand=gelesen)
                    except (OSError, ValueError):
                        sp_v = None
            return self._json(200, {"ok": True, "ablage": os.path.basename(stamm) + ".docx", "versuch": n,
                                    "version": version, **({"sp_version": sp_v} if sp_v else {}),
                                    **({"befund": befund, "hinweis": nd_hinweis} if gelesen.strip() else {})})
        if u.path == "/api/schreibplatz/aktion":
            # grundgeruest-bau-c §12: öffnen (Schreibkraft) / erledigt / Rückfrage an Arzt / Nachdiktat nach EOL (Sperre)
            tag, fid, art = str(body.get("tag") or ""), str(body.get("id") or ""), str(body.get("aktion") or "")
            try:
                sp, sd = d.sp_lesen(tag, k, fid, self._version_der_anfrage(k, body))
            except ValueError:
                return self._json(400, {"fehler": "eingabe"})
            if sp is None:
                return self._json(409, {"fehler": "keine Fassung"})
            ok, meldung = True, ""
            with d.lock:
                sd = sp.laden(d.sp_pfad(tag, k, fid))
                if art == "oeffnen":
                    sd, ok, meldung = sp.oeffnen(sd, k)
                elif art == "erledigt":
                    sd, ok = sp.erledigt(sd, k)
                    meldung = "" if ok else "Gesperrt – Arzt diktiert nach"
                elif art == "rueckfrage":
                    if not sd.get("fassungen"):
                        return self._json(404, {"fehler": "kein schreibplatz"})
                    z = body.get("zeile")
                    if not isinstance(z, int) or not 0 <= z < 2000:
                        return self._json(400, {"fehler": "eingabe"})
                    sd = sp.rueckfrage(sd, z, str(body.get("text") or "")[:500], str(body.get("frage") or "")[:500], k)
                    meldung = "Rückfrage an den Arzt gestellt"
                elif art == "nachdiktat":
                    sd = sp.nachdiktat(sd)
                    meldung = sd.get("hinweis") or ""
                else:
                    return self._json(400, {"fehler": "eingabe"})
                if sd.get("fassungen"):
                    d.sp_schreiben(sp, tag, k, fid, sd)
            return self._json(200, {"ok": ok, "meldung": meldung, "zustand": sd.get("zustand"), "version": sd.get("version")})
        if u.path == "/api/korrektur":
            # Korrektur im Browser: nur zur eigenen Abgabe (Kürzel aus der Anmeldung), schreibt nur in die Übungsablage
            tag, fid = str(body.get("tag") or ""), str(body.get("id") or "")
            text = str(body.get("text") or "")[:60000]
            if not K.TAG_RE.match(tag) or not K.FALL_RE.match(fid) or not text.strip():
                return self._json(400, {"fehler": "eingabe"})
            ab = d.abgaben.get((k, tag, fid))
            if not ab:
                return self._json(403, {"fehler": "erst abgeben"})
            pfad = self._korrektur_pfad(ab)
            if not os.path.isdir(os.path.dirname(pfad)):
                return self._json(500, {"fehler": "ablage"})
            with d.lock:
                kj = K.korrektur_dazu(pfad, ab["befund"], text, fid, k, tag, ab.get("versuch", 1),
                                      probe=bool(body.get("probe") or ab.get("probe")),
                                      version=ab.get("version") or self._version_der_anfrage(k, body))
                kopf = f"{fid} · Übung {k} · Tag {tag}"
                tmp = pfad[:-5] + ".html.tmp"
                with open(tmp, "w", encoding="utf-8") as fh:
                    fh.write(K.korrektur_html(ab["befund"], text, kopf, len(kj["fassungen"])))
                os.replace(tmp, pfad[:-5] + ".html")
            d.zaehler.zaehlen(k, "korrektur")
            ops = K.wort_diff(text, ab["befund"])
            return self._json(200, {"ok": True, "fassung": len(kj["fassungen"]), "zeit": kj["zeit"],
                                    "ablage": os.path.basename(pfad), "zahlen": K.diff_zahlen(ops)})
        return self._json(404, {"fehler": "pfad"})


def server(dienst, host, port):
    h = type("H", (Handler,), {"dienst": dienst})
    return ThreadingHTTPServer((host, port), h)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--basis", default=r"C:\RaK\kaiscribe_uebung")
    ap.add_argument("--port", type=int, default=PORT_STANDARD)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--ablage", default=None)
    ap.add_argument("--lan", action="store_true", help="Variante haus für Anfragen aus 10.168.110.x zulassen")
    a = ap.parse_args()
    if not re.fullmatch(r"127\.0\.0\.1|10\.168\.110\.\d{1,3}|100\.\d{1,3}\.\d{1,3}\.\d{1,3}", a.host):
        sys.exit("nur 127.0.0.1, Ordi-LAN oder Tailnet")
    d = Dienst(a.basis, a.ablage, lan=a.lan)
    s = server(d, a.host, a.port)
    print(f"UEBUNG {K.VERSION} {a.host}:{a.port} konten={len(d.sitzungen.konten)} tage={len(K.tage(d.daten))}", flush=True)
    s.serve_forever()


if __name__ == "__main__":
    main()
