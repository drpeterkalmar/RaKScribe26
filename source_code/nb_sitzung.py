"""KaiScribe „Nur Befund“ in der EXE (kaiscribe-nur-befund-exe-n1, Georg Riegler 15.12.2026).

Georg 15.12.2026: „Ich will in der Ordi aber auch jene Version sehen die ich bei mir zuhause in der Übung habe“ – und
„Schau bitte dass es morgen bei mir sicher funktioniert.“

Tk-freier Ablauf der Nur-Befund-Ansicht (Port von web_app/src/App.tsx nb… + nurBefund.ts), den RaKScribe.py nur noch
anzeigt. Gerechnet wird ausschließlich mit nur_befund.fall_rendern – DERSELBE Aufruf wie der Übungsdienst
(tools/uebung/befund_kette._nb_fassung) → Parität EXE ≡ Übung (Gate tests/offline/test_nur_befund_exe.py).

- Sitzung je Fall: Gerüst intern + Ereignisliste; von Hand geändertes Feld wird die neue Grundlage (basis), wie die Übung.
- Leisten-Klick = derselbe Sprachbefehl (leisten_text), Markierung beim Record festhalten (marke_aus), Statuszeile.
- Notausgang „Alte Ansicht“ (Nachtrag Georg 15.12.): zentraler Schalter je Arzt X:\\KaiScribe\\Daten\\nur_befund.json
  ({"rg": "aus"} = alte Ansicht), gelesen beim Fall-Öffnen; Menü ⋯ → „Alte Ansicht“ bzw. Sprachbefehl „alte Ansicht“
  schreibt ihn und schaltet sofort um. Fehlt/kaputt → Standard (config.ini NUR_BEFUND bzw. nur_befund_regeln.json).
"""
from __future__ import annotations

import datetime as _dt
import json
import os
import re

import nur_befund as nb

SCHALTER_DATEI_STANDARD = "X:\\KaiScribe\\Daten\\nur_befund.json"
ZIEL_DATEI_STANDARD = "X:\\KaiScribe\\Daten\\nur_befund_ziel.json"
AN, AUS = "an", "aus"
_AN_WORTE = ("an", "ein", "ja", "1", "true", "neu", "nur befund", "nurbefund")
_AUS_WORTE = ("aus", "nein", "0", "false", "alt", "alte ansicht")

FALLS_ES_KLEMMT = "Falls etwas klemmt: ⋯ → Alte Ansicht (oder „alte Ansicht“ sagen), diktieren geht sofort weiter."


# ───────────────────────────── Schalter „Ansicht alt“ je Arzt (zentral) ─────────────────────────────
def schalter_lesen(pfad):
    """Zentrale Schalter-Datei → dict (jeder Fehler, fehlende Datei, „aus“ als Pfad → {})."""
    p = str(pfad or "").strip().strip('"')
    if not p or p.lower() in ("aus", "-", "0", "nein"):
        return {}
    try:
        with open(p, encoding="utf-8-sig") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def schalter_wert(d, kuerzel):
    """{"rg": "aus"} bzw. {"befunder": {"rg": "aus"}} bzw. {"rg": {"ansicht": "aus"}} → "an" | "aus" | "" (kein Eintrag)."""
    k = str(kuerzel or "").strip().lower()
    if not k or not isinstance(d, dict):
        return ""
    quelle = d.get("befunder") if isinstance(d.get("befunder"), dict) else d
    v = {str(x).strip().lower(): y for x, y in quelle.items()}.get(k)
    if isinstance(v, dict):
        v = v.get("ansicht", v.get("nur_befund"))
    if isinstance(v, bool):
        return AN if v else AUS
    v = str(v if v is not None else "").strip().lower()
    if v in _AN_WORTE:
        return AN
    if v in _AUS_WORTE:
        return AUS
    return ""


def ansicht_an(kuerzel, config_schalter=None, schalter=None):
    """Nur-Befund-Ansicht für dieses Kürzel? config_schalter = config.ini NUR_BEFUND (None = Standard rg), schalter =
    Inhalt der zentralen Datei: „aus“ gewinnt immer (Notausgang), „an“ schaltet auch ein Kürzel außerhalb der Liste ein."""
    w = schalter_wert(schalter or {}, kuerzel)
    if w == AUS:
        return False
    if w == AN and str(kuerzel or "").strip():
        return True
    return nb.aktiv(kuerzel, config_schalter)


def schalter_schreiben(pfad, kuerzel, wert, jetzt=None, wer=""):
    """„an“ / „aus“ für ein Kürzel merken – atomar (tmp + replace), andere Kürzel bleiben."""
    if wert not in (AN, AUS) or not str(kuerzel or "").strip():
        raise ValueError("wert/kuerzel")
    p = str(pfad or "").strip().strip('"')
    d = schalter_lesen(p)
    d[str(kuerzel).strip().lower()] = wert
    d.setdefault("_protokoll", [])
    if isinstance(d["_protokoll"], list):
        d["_protokoll"] = (d["_protokoll"] + [{"kuerzel": str(kuerzel).lower(), "wert": wert, "wer": str(wer or ""),
                                               "zeit": (jetzt or _dt.datetime.now()).isoformat(timespec="seconds")}])[-50:]
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    os.replace(tmp, p)
    return d


_ALTE_ANSICHT = re.compile(r"^\s*(?:zur(?:ück\s+zur)?\s+|zurueck\s+zur\s+)?alten?\s+ansicht\s*[.!]?\s*$", re.I)


def alte_ansicht_heraus(text):
    """Sprachbefehl „alte Ansicht“ (nur als eigener Satz) aus einem Abschnitt nehmen → (Rest, gefunden)."""
    rest, gefunden = [], False
    for s in nb.saetze(text or ""):
        if _ALTE_ANSICHT.match(s):
            gefunden = True
        else:
            rest.append(s)
    return (" ".join(rest) if gefunden else (text or "")), gefunden


def _vorschau_muster():
    m = str((nb.regeln().get("vorschau") or {}).get("muster") or "")
    return re.compile(m, re.I) if m else None


def vorschau_heraus(text):
    """Sprachbefehl „Vorschau“ / „Druckansicht“ (nur als eigener Satz, Georg 17.12.2026) aus einem Abschnitt nehmen →
    (Rest, gefunden). ≡ web_app/src/nurBefund.ts vorschauHeraus."""
    mu = _vorschau_muster()
    if mu is None:
        return text or "", False
    rest, gefunden = [], False
    for s in nb.saetze(text or ""):
        if mu.match(s.strip().rstrip(".!?").strip()):
            gefunden = True
        else:
            rest.append(s)
    return (" ".join(rest) if gefunden else (text or "")), gefunden


def vorschau_an(kuerzel):
    """Befund-Vorschau für dieses Kürzel? (nur_befund_regeln.json → vorschau.kuerzel; rg an, kp aus)"""
    return str(kuerzel or "").strip().lower() in [str(k).lower() for k in (nb.regeln().get("vorschau") or {}).get("kuerzel") or []]


# ───────────────────────────── Oberfläche (≡ web_app/src/nurBefund.ts) ─────────────────────────────
def leiste(kuerzel=""):
    """Zeichen mit „schalter“ (⟲ Neu ordnen) nur, wo der Schalter in der Ordi an ist (ganzes_diktat.ordi)."""
    an = nb.gd is not None and nb.gd.an(kuerzel, uebung=False)
    return [z for z in nb.regeln().get("leiste") or [] if not z.get("schalter") or an]


def spickzettel():
    return [tuple(x) for x in nb.regeln().get("spickzettel_sprache") or []]


def tooltip(z):
    """Name, Wirkung, Sprachbefehl, SpeechMike-Taste (Georg: jedes Zeichen mit sichtbarer Beschreibung)."""
    return (f"{z.get('name', '')}\n{z.get('wirkung', '')}\nSprache: {z.get('sprache', '')}\nTaste: {z.get('taste', '')}"
            + (f"\n(folgt mit {z['folgt']})" if z.get("folgt") else ""))


def leisten_text(ereignis, saetze=0, titel_cursor=""):
    """Leisten-Klick = derselbe Sprachbefehl als Ereignis-Text (ein Weg für Klick und Sprache). None = nicht anwendbar."""
    return {"unauffaellig": "Rest unauffällig." if saetze > 0 else "Alles unauffällig.",
            "nicht_durchgefuehrt": f"{titel_cursor} nicht durchgeführt." if titel_cursor else None,
            "seite_wechseln": "Seite wechseln.",
            "rueckgaengig": "Rückgängig.",
            "senf_alle": "Vorschlag übernehmen.",
            "neu_ordnen": "Befund neu ordnen.",             # kaiscribe-ganzes-diktat-n1
            "senf_einarbeiten": "Vorschlag einarbeiten.",  # kaiscribe-vorschlag-einarbeiten-n1 (Georg 25.12.2026)
            "pruef_weg": "Prüfzeile weg.",                 # kaiscribe-senf-korrigieren-pruefzeile-n1
            "unveraendert": "Unverändert zur Voruntersuchung."}.get(ereignis)


_TITEL = re.compile(r"^##\s+(.+)$")
_KEIN_TITEL = re.compile(r"^(befund|ergebnis|nebenbefunde?):?$", re.I)


def titel_am_cursor(text, pos):
    """Titel (## …) des Abschnitts, in dem pos liegt ("" = keiner / Ergebnis am Schluss)."""
    vor = (text or "")[:max(0, int(pos or 0))].split("\n")
    for z in reversed(vor):
        s = z.strip()
        if re.match(r"^##\s*ergebnis:?$", s, re.I):
            return ""
        m = _TITEL.match(s)
        if m and not _KEIN_TITEL.match(m.group(1).strip()):
            return m.group(1).strip()
    return ""


def marke_aus(text, von, bis):
    """Markierung beim Record festhalten (§5): {alt, nr, von, bis} – nr = die wievielte gleiche Stelle. None = keine."""
    text = text or ""
    if not (bis > von) or von < 0 or bis > len(text):
        return None
    alt = text[von:bis]
    if not alt.strip():
        return None
    nr, i = 0, text.find(alt)
    while 0 <= i < von:
        nr += 1
        i = text.find(alt, i + 1)
    return {"alt": alt, "nr": nr, "von": von, "bis": bis}


def ereignis_aus(text, marke=None, ton=None):
    """Diktat-Abschnitt (bzw. Leisten-Befehl) → Ereignis; mit Markierung → „ersetzen“ (überdiktieren)."""
    ev = ({"art": "ersetzen", "alt": marke["alt"], "nr": marke.get("nr", 0), "text": text} if marke
          else {"art": "diktat", "text": text})
    if ton:
        ev.update(ton)
    return ev


def status_text(aufnahme, pause, offen, eol_vorgemerkt):
    """Statuszeile §1: „● Aufnahme“ / „⟳ wird eingearbeitet (n)“ / „EOL vorgemerkt“ / „✓ fertig“."""
    if eol_vorgemerkt:
        return f"⟳ wird eingearbeitet ({max(1, offen)}) · EOL vorgemerkt"
    if offen > 0:
        return f"⟳ wird eingearbeitet ({offen})"
    if aufnahme:
        return "❚❚ Pause – alles eingearbeitet" if pause else "● Aufnahme"
    return "✓ fertig"


# ───────────────────────────── Sitzung je Fall ─────────────────────────────
BESCHREIBUNG_SYSTEM = "Du bist ein radiologischer Schreibassistent. Antworte nur mit JSON."   # ≡ nurBefund.ts


class Sitzung:
    """Nur-Befund-Stand eines Falls (≡ App.tsx nbFallStart/nbRechnen/nbZuruecksetzen). Keine Oberfläche, kein Modell."""

    def __init__(self, intern, templates, cas=None, ibl_saetze=(), ziel=None, senf=None, vorbefund=None,
                 leistungen=None, kuerzel="", nr="", bild=None, bestand=None, neu=None):
        self.intern, self.templates, self.cas = intern, templates, cas
        self.ibl_saetze = list(ibl_saetze or [])
        self.ziel_start = ziel if ziel in nb.ZIELE else None
        self.senf, self.vorbefund, self.leistungen = senf, vorbefund, list(leistungen or [])
        self.kuerzel, self.nr = str(kuerzel or "").lower(), str(nr or "")
        self.bild = bild             # seite-aus-plaza-bild-n1: Senf-Ablage mit Seitenmarkern (auch solange der Senf läuft)
        self.ereignisse, self.basis = [], ""
        self.letzter = None          # zuletzt von KaiScribe gesetzter Text (≠ Feld → von Hand geändert)
        self.stand = None
        self.offen = 0
        self.eol = nb.EolVormerkung()
        self.marke = None
        self.fertig_gemerkt = False
        self.ziel = self.ziel_start or nb.ZIEL_VIDIERLISTE
        self.ziel_dienst = self.ziel_start   # zuletzt vom Stand gemeldetes Ziel („zur Korrektur“ diktiert)
        self.antworten = {}          # diagnose-beschreibung-n1: KI-Antworten (Diagnose → Beschreibung) dieses Falls
        self.ki_offen = 0            # … laufende KI-Aufrufe (EOL wartet wie auf einen offenen Abschnitt)
        # kaiscribe-nachdiktat-vidierliste-n1: vorhandener Befund (cas_auftrag.mit_bestand) + Gerüst aus allen Leistungen
        # {intern, cas, ibl_saetze, leistungen}; None = Weg wie bisher
        self.bestand, self.neu = bestand, neu

    def rechnen(self, ereignisse, basis=None):
        if self.bestand is not None:
            import nachdiktat as nd   # noqa: PLC0415
            offen = {"intern": self.intern, "cas": self.cas, "ibl_saetze": self.ibl_saetze,
                     "leistungen": self.leistungen} if self.bestand.get("offen") else None
            return nd.rendern(self.bestand, list(ereignisse), self.templates, basis=self.basis if basis is None else basis,
                              kuerzel=self.kuerzel, offen=offen, neu=self.neu, ziel_start=self.ziel_start, senf=self.senf,
                              vorbefund=self.vorbefund, antworten=self.antworten, bild=self.bild)
        return nb.fall_rendern(self.intern, list(ereignisse), self.templates, self.cas, self.ibl_saetze,
                               basis=self.basis if basis is None else basis, ziel_start=self.ziel_start,
                               senf=self.senf, vorbefund=self.vorbefund, leistungen=self.leistungen,
                               antworten=self.antworten, kuerzel=self.kuerzel, bild=self.bild)

    def beschreiben(self, st, modell):
        """diagnose-beschreibung-n1 (≡ nurBefund.ts nbBeschreiben): fehlende Antworten holen (modell(prompt, system) →
        Text, wirft bei „ohne KI“) und neu rechnen. Läuft im Hintergrund-Faden; gibt den neuen Stand zurück (oder st)."""
        for _r in range(4 if any(p.get("ganz") for p in st.prompts or []) else 2):   # ganzes Diktat + eine Reparatur
            offen = [p for p in (st.prompts or []) if p["id"] not in self.antworten]
            if not offen:
                break
            for p in offen:
                try:
                    self.antworten[p["id"]] = (modell(p["prompt"], BESCHREIBUNG_SYSTEM, p) if p.get("ganz")
                                               else modell(p["prompt"], BESCHREIBUNG_SYSTEM))
                except Exception as e:   # noqa: BLE001 – ohne KI: Hinweisleiste, Befund bleibt wie eingearbeitet
                    self.antworten[p["id"]] = {"ohne_ki": type(e).__name__[:40], **({"ganz": True} if p.get("ganz") else {})}
            st = self.rechnen(self.ereignisse)
        return st

    def beschreibung_uebernehmen(self, st, ereignisse, feld):
        """Neuer Stand nach dem KI-Schritt nur, wenn inzwischen nichts passiert ist (gleiche Ereignisse, Feld unverändert)."""
        if ereignisse is not self.ereignisse or self.hand_geaendert(feld):
            return None
        self.stand, self.letzter = st, st.text
        return st

    def start(self):
        """Fall geöffnet: Gerüst gerendert (Marken grau), keine Ereignisse."""
        self.ereignisse, self.basis = [], ""
        st = self.rechnen([])
        self.stand, self.letzter = st, st.text
        return st

    def vorbefund_nachtragen(self, vb, intern_neu=None, feld=None):
        """kaiscribe-rh58-mammo-vb-fehlt-n1 (RH58/RH74 18.12.2026): Die Brücke schreibt den Kontext (Vorbefund) Sekunden
        NACH den Leistungen – die Sitzung startete dann ohne Vorbefund („kein Vorbefund übernommen“, „unverändert“ →
        „Keine Voruntersuchung vorhanden“). Vorbefund jetzt merken (gilt für alle Untersuchungsarten, jedes weitere
        Ereignis rechnet damit), intern_neu = mit Vorbefund neu gebautes Gerüst (Mammo §14) ersetzt das alte, solange
        nicht von Hand geändert. → neuer Stand fürs Feld, oder None (nichts zu zeigen / Feld von Hand geändert)."""
        if not isinstance(vb, dict) or not str(vb.get("text") or "").strip() or self.vorbefund:
            return None
        self.vorbefund = vb
        hand = feld is not None and self.hand_geaendert(feld)
        neu_intern = bool(intern_neu) and intern_neu != self.intern and not self.basis and not hand
        if neu_intern:
            self.intern = intern_neu
        if hand or (not neu_intern and not self.ereignisse):
            return None
        st = self.rechnen(self.ereignisse)
        self.stand, self.letzter = st, st.text
        return st

    def hand_geaendert(self, feld):
        return self.letzter is not None and feld != self.letzter

    def ereignis(self, ev, feld):
        """Ein Ereignis einarbeiten. feld = jetziger Text im Befundfeld (von Hand geändert → neue Grundlage)."""
        if self.hand_geaendert(feld):
            self.basis, self.ereignisse = feld, self.nach_hand()
        # kaiscribe-ganzes-diktat-n1: KI war nicht erreichbar → beim nächsten Diktat/„Neu ordnen“ wieder versuchen
        self.antworten = {k: a for k, a in self.antworten.items() if not (isinstance(a, dict) and a.get("ganz"))}
        if feld and "punkt" in str(ev.get("text") or "").lower():
            ev = dict(ev, gesehen=feld)         # „Streiche Punkt 3“: der Punkt, den der Arzt gerade sieht
        evs = self.ereignisse + [ev]
        st = self.rechnen(evs)
        self.ereignisse, self.stand, self.letzter = evs, st, st.text
        if ev.get("art") == "ersetzen":
            self.marke = None
        return st

    def nach_hand(self):
        """Feld von Hand geändert → neue Ereignisliste; galt „Befund neu“, bleibt es dabei (nachdiktat.rendern)."""
        nd = getattr(self.stand, "nachdiktat", None) or {}
        return [{"art": "nd_neu"}] if nd.get("neu") else []

    def vorschau(self, text, feld):
        """§2 laufender Abschnitt als Vorschau (nicht gemerkt). None = jetzt keine Vorschau (Feld von Hand geändert)."""
        if self.hand_geaendert(feld) or self.offen > 0 or not (text or "").strip():
            return None
        return self.rechnen(self.ereignisse + [ereignis_aus(text, self.marke)])

    def zuruecksetzen(self):
        """⋯ → Reset: Gerüst des Falls, alle Ereignisse weg."""
        self.letzter = None
        return self.start()

    def ziel_aus_stand(self, st):
        """„zur Korrektur“ / „direkt vidieren“ diktiert → neues Ziel (immer als Einstellung merken) bzw. None."""
        if st.ziel and st.ziel != self.ziel_dienst:
            self.ziel_dienst = st.ziel
            if st.ziel != self.ziel:
                self.ziel = st.ziel
                return st.ziel
        return None

    def ziel_umschalten(self):
        self.ziel = nb.ZIEL_SCHREIBRAUM if self.ziel == nb.ZIEL_VIDIERLISTE else nb.ZIEL_VIDIERLISTE
        self.ziel_start = self.ziel_dienst = self.ziel
        return self.ziel

    def fertig_neu(self, st):
        """„Fertig“ diktiert → EOL vormerken (einmal je Fall)."""
        if st.fertig and not self.fertig_gemerkt:
            self.fertig_gemerkt = True
            self.eol.vorgemerkt = True
            return True
        return False


def marken(st, text):
    """Tk-Bereiche je Marke (Vorrang wie nbMarken: rot > gekoppelt > diktiert > standard > grau) → {tag: [(a, e)]}.
    Bereiche, die nicht in text passen (Feld inzwischen anders), fallen weg."""
    out = {}
    belegt = []
    for tag, liste in (("nb_rot", st.rot), ("nb_gekoppelt", st.gekoppelt), ("nb_diktiert", st.diktiert),
                       ("nb_standard", getattr(st, "standard", []) or []), ("nb_grau", st.grau)):
        for x in liste or []:
            try:
                a, e = int(x[0]), int(x[1])
            except (TypeError, ValueError, IndexError):
                continue
            if not (0 <= a < e <= len(text)) or any(a < e2 and a2 < e for a2, e2 in belegt):
                continue
            belegt.append((a, e))
            out.setdefault(tag, []).append((a, e))
    return out
