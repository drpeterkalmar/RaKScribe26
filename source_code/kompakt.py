"""KaiScribe Kompakt (kaiscribe-kompakt-n1, Peter 04.12.2026) — reine Funktionen, ohne Tk/Windows testbar.

Peter: „Von Kaiscribe hätte ich gern eine alternative stripped-back Version: soll ähnlich aussehen wie speechmagic, mit
einzelnem, kleinerem Fenster, kleinerer Schrift und weniger Optionen. Ich stelle mir ein einzelnes Fenster vor, das beim
Öffnen bereits mit Senf/Vara/IBL befüllt wurde und perfekt strukturiert ist, sodass ich idealerweise lediglich
Kleinigkeiten ändern muss.“
Nachtrag 1: „3 doch. Ich übernehme mittlerweile viele Senfsachen wie Titel und Messungen. Nur ein einziges Fenster bitte.“
Nachtrag 2: „Lediglich ein kleines Lämpchen im Eck, das anzeigt, ob Senf und Ibl und Vara schon vorliegen und eingebaut
werden.“

Hier steht nur Logik (die Oberfläche baut RaKScribe.py):
- ansicht(): Kompakt oder Voll je Kürzel (config.ini KOMPAKT, Standard kp) und Peters Menü-Wahl (gemerkt je Kürzel).
- vorschlag(): Befundvorschlag beim Öffnen eines CAS-Diktats, DETERMINISTISCH aus vorhandenen Bausteinen – nie ein
  Modellaufruf (Kostenregel). Senf ist die Basis (NUR im Kompaktmodus: Peters Freigabe hebt dort „Senf nie in Befund“
  auf): Titel, Befund-, Nebenbefund- und Ergebnissätze wörtlich („ohne Befund“ → „ohne Besonderheiten“, keine
  Empfehlungssätze). Das Normalgerüst der CAS-Untersuchung (Vorlage wie der Normalbefund-Weg, wortgleich) füllt nur die
  Untersuchungen, die der Senf nicht abdeckt (bzw. „unauffällig“ meldet). IB Lab setzt danach die bestehende Kette ein
  (ibl_bausteine.einsetzen, Regel-Register-Wortlaut, nur pathologisch), dann Rho-Regel, Grundregeln, Schluss – genau wie
  nach einem Diktat. Widerspruch/Unsicheres → rote Zeile „⚠ Prüfen: …“ an der Stelle, nie still gelöscht.
  Unauffällige Mammo: die Vorbefund-Übernahme der VM (Senf-Ablage) bleibt unverändert, dazu „⚠ Prüfen: Vorbefund …“.
- senf_nachtrag(): Senf kommt erst, nachdem Peter schon editiert/diktiert hat → sein Text bleibt; neue Senf-Punkte nur
  als „⚠ Prüfen: Senf …“-Zeilen am passenden Abschnitt, nie doppelt.
- erwartet()/lampe()/lampe_text(): das Lämpchen oben rechts (grau / gelb / grün / rot) + Text beim Drüberfahren.
- wert_setzen(): BI-RADS-/ACR-Leiste (nur Mammo) setzt den Wert im Ergebnis.
- kette_an()/kette_sitzung()/kette_rechnen()/kette_anzeige() (kaiscribe-kp-evolution-kompakt-n1, Peter 18.12.2026 „kp bitte
  auch an der kaiscribe evolution teilhaben lassen“): Diktat in der Kompakt-Ansicht über DIESELBE Kette wie Nur Befund (rg)
  – Grundlage ist der Vorschlag beim Öffnen; Schalter nur_befund_regeln.json → kompakt_kette.
Tests: tests/offline/test_kompakt.py (Logik), tests/offline/test_kompakt_ui.py (EXE-Ablauf mit Attrappen).
"""
import re
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

import befund_regeln as br
import befundfeld as _bf
import cas_vorlagen as cv
import nervensono as _ns
import normalgeruest as _ng
import rho_auto as _ra
import seitenregel as _sr
import senf_anzeige as _senf

KOMPAKT_STANDARD = ("kp",)
VOLL, KOMPAKT = "voll", "kompakt"

PRUEF = "⚠ Prüfen: "
PRUEF_RX = re.compile(r"^\s*⚠")

# Lämpchen (Nachtrag 2)
GRAU, GELB, GRUEN, ROT = "grau", "gelb", "gruen", "rot"
FARBEN = {GRAU: "#9AA0A6", GELB: "#E8B10C", GRUEN: "#2EAD5B", ROT: "#D93025"}
NICHT, WARTET, DA, EINGEBAUT, FEHLER = "nicht", "wartet", "da", "eingebaut", "fehler"
QUELLEN = ("senf", "ibl", "vara")
NAMEN = {"senf": "Vorschlag", "ibl": "IB Lab", "vara": "Vara"}   # senf-rahmen-ohne-wort-n1: nie „Senf“
IBL_FRIST_S = 600          # IB-Lab-Bausteine erwartet, aber nach 10 min noch keine → „kein Ergebnis“ (rot)
VARA_FRIST_S = 900         # Vara kommt über den Senf-Abgleich (VM wartet bis 10 min), danach 15 min → rot

# kaiscribe-kompakt-lws-becken-n1 (Peter 15.12.2026, RH 137 kp „Hier ging was schief“: Senf-Satz „LWS … Becken … (nur
# visuell, nicht gemessen)“ stand als Befund im Becken-Abschnitt; Entscheid 10.12.2026 „kein Senf im Befund“):
# Senf-SÄTZE kommen nie mehr in Befund/Ergebnis. Jede CAS-Untersuchung bekommt den Normaltext (Gerüst-Regeln, Titel weiter
# vom Senf), der Senf-Text steht in der Hinweisleiste (Vorschlag.senf_hinweise); auffälliger Senf → rote Prüfzeile
# „Senf auffällig – Befund bitte diktieren“ (nie still ein Normaltext über einem auffälligen Senf). Ausnahmen bleiben:
# Mammo-Vorbefund der VM (3.35.27), Vara-Zeile und die ⚠-Prüfzeilen des Abgleichs.
# Rückweg ohne neue Version: config.ini KOMPAKT_SENF = befund (alter Weg: Senf als Basis).
SENF_IM_BEFUND = False
SENF_AUFFAELLIG = "Vorschlag auffällig – Befund bitte diktieren"

# kaiscribe-senf-vorschlag-wie-sm-n1 (Peter 16.12.2026, RH 79 clavl: „Warum machst du es nicht so wie im SpeechMagic-Senf?“
# – ersetzt „kein Senf im Befund“ vom 10.12. für den Kompakt-Vorschlag): Ist der Senf einer Untersuchung AUFFÄLLIG, steht in
# DIESEM Abschnitt statt des Normaltexts der Senf-Befund als Befund und der Senf-Ergebnissatz als Ergebnis (wie im
# SM-Fenster), sichtbar als Vorschlag (eigene Farbe im Feld, Vorschlag.senf_zeilen) + Fußleiste „Senf übernommen – bitte
# prüfen“ (nie im Text). Kein Senf-Ergebnis → Ergebnis leer + rote Prüfzeile (nie aus dem Befund erfunden). Unauffälliger
# Senf → Normalgerüst wie bisher. Nie in den Befund: ⚠-/Abgleich-Zeilen (IB Lab/Rho/RBfracture/Vara), „(Vergleich: …)“,
# Status-Präfix, Senf-Metasätze („(nur visuell, nicht gemessen)“), 🔴, Senf anderer Untersuchungen. Mammo/DEXA unverändert.
SENF_VORSCHLAG = True
SENF_UEBERNOMMEN = "Vorschlag übernommen – bitte prüfen"
SENF_OHNE_ERGEBNIS = "Vorschlag ohne Ergebnis – Ergebnis bitte ergänzen"

# kaiscribe-kompakt-ibl-auffaellig-n1 (Peter 17.12.2026, RH 34 knier+patdef1: Senf „unauffällig“, IB Lab KOALA KL 2 → Kompakt
# zeigte nur „sonst unauffällig“ + 3 rote Zeilen „(Senf zu KOALA: unauffällig)“, „IB Lab: KL 2“, „Senf ohne Ergebnis“):
# Auffälliges IB Lab zählt wie auffälliger Senf – der Abschnitt bekommt einen vollständigen Vorschlag (Farbe wie der
# Senf-Vorschlag, Vorschlag.senf_zeilen): Normaltext, Widerspruch-Normalsätze weg, Beschreibung + Ergebnis nach dem
# Register (KOALA: K&L-Tabelle/KL_ADJEKTIV + K&L-Klammer, Seite aus der Leistung; nie schärfer als IB Lab). Module mit
# eigenem Baustein (FROG/HIPPO/LAMA/SQUIRREL/PANDA) setzt die IB-Lab-Kette ein wie bisher; ohne Baustein der Vorrang-Satz der
# VM wörtlich; RBfracture positiv → „Verdacht auf Fraktur …“. Gilt nur, wenn der Senf dieses Abschnitts unauffällig ist
# oder fehlt; auffälliger Senf bleibt Basis, IB Lab kommt nur dazu, wenn der Senf das Thema nicht nennt (keine Doppelung).
# Senf-Reste ohne Bezug („sonst unauffällig“, „Rest unauffällig“ – bleiben übrig, wenn die VM den Satz zur Region an IB Lab
# abgibt) sind kein auffälliger Senf. Abgleich-Zeilen „(Senf zu …)“ nie; höchstens EINE „bitte prüfen“-Zeile je Fall, nur
# in der Hinweisleiste; echte Widersprüche Senf ↔ IB Lab der VM bleiben rote Prüfzeile (halten „Übernehmen“ an).
# Rückweg ohne neue Version: config.ini KOMPAKT_IBL_VORSCHLAG = aus.
IBL_VORSCHLAG = True
IBL_UEBERNOMMEN = "IB Lab übernommen – bitte prüfen"
SENF_IBL_UEBERNOMMEN = "Vorschlag und IB Lab übernommen – bitte prüfen"
_FRAGMENT = re.compile(r"^\s*(?:sonst|ansonsten|im\s+übrigen|übrige[snr]?|rest(?:liche[snr]?)?|der\s+rest|im\s+rest)"
                       r"(?:\s+\w+)?\s+(?:unauffällig\w*|regelrecht\w*|ohne\s+(?:befund|besonderheiten)|o\.\s?b\.)\s*\.?\s*$",
                       re.I)
_SENF_ZU = re.compile(r"^\s*\(\s*(?:Senf|Vorschlag)\s+zu\b", re.I)


# ───────────────────────────── Ansicht je Kürzel ─────────────────────────────
def ansicht(benutzer, liste, gemerkt=None):
    """→ "kompakt" | "voll". gemerkt = {kürzel (klein): ansicht} aus Peters Menü-Wahl (gilt vor config.ini KOMPAKT);
    ohne Wahl: Kürzel in KOMPAKT → kompakt. Ohne Kürzel (kein CAS-Auftrag) zählt der Schlüssel ""."""
    k = str(benutzer or "").strip().lower()
    g = (gemerkt or {}).get(k) if isinstance(gemerkt, dict) else None
    if g in (VOLL, KOMPAKT):
        return g
    return KOMPAKT if (k and _senf.aktiv(k, liste)) else VOLL


def rh_text(nr):
    """Diktatnummer „20261123044“ → „RH 44“ (laufende Nummer des Tages, wie Peter die Fälle nennt); sonst die Nummer."""
    n = str(nr or "").strip()
    if re.fullmatch(r"20\d{6}\d{1,5}", n):
        return f"RH {int(n[8:])}"
    return n


def kopf_text(nr, labels):
    """Schmale Kopfzeile: „RH 44 · LWS · Becken“ (RH-Nr. + Untersuchungen laut CAS-Auftrag)."""
    teile = [t for t in [rh_text(nr)] + list(labels or [])[:4] if t]
    if len(labels or []) > 4:
        teile.append("…")
    return " · ".join(teile)


# ───────────── Fragestellung „laut Schein“ in der Kopfzeile (ris-mods kanban-technik-rest-n4, Kanban #712) ─────────────
# Der Zuweisungsschein-Leser auf der VM legt je Diktat X:\\KaiScribe\\Daten\\schein\\<Diktatnummer>.json ab: {format: 1, nr,
# frage, zeit} – nur bei sicher gelesener Frage. KaiScribe liest nur und zeigt nur: nie in Diktat, Befund, Zwischenablage
# oder an CAS, im Log nur die Zeichenzahl. Kein Laufwerk/keine Datei → Kopfzeile wie bisher.
SCHEIN_ORDNER_STANDARD = _senf.SENF_ORDNER_STANDARD[:-len("senf")] + "schein"
SCHEIN_KOPF_ZEICHEN = 74        # Kopf + Frage zusammen (Fenster ≈ 560 px, 9 pt, rechts Version + Lämpchen)
SCHEIN_MIN_ZEICHEN = 12         # bleibt weniger Platz: Frage weglassen statt Bruchstück
SCHEIN_NOCHMAL_S = 60           # Schein kann nach dem Öffnen gelesen werden
SCHEIN_VERSUCHE = 10


def schein_frage(d):
    """Inhalt der Schein-Datei → Fragestellung (einzeilig) oder „“."""
    if not isinstance(d, dict) or d.get("format") != 1 or not isinstance(d.get("frage"), str):
        return ""
    return " ".join(d["frage"].split())


def frage_kurz(frage, kopf):
    """„laut Schein: …“ für den Rest der Kopfzeile, zu Langes mit „…“ gekürzt; kein Platz → „“."""
    frage = " ".join(str(frage or "").split())
    platz = SCHEIN_KOPF_ZEICHEN - len(kopf or "") - len("laut Schein: ")
    if not frage or platz < SCHEIN_MIN_ZEICHEN:
        return ""
    return "laut Schein: " + (frage if len(frage) <= platz else frage[:platz - 1].rstrip(" ,;:-–") + "…")


# ───────────────────────────── Senf → Blöcke je Untersuchung ─────────────────────────────
_LABEL = re.compile(r"^\s*(Befund|Nebenbefunde?|Ergebnis|Beurteilung)\s*:\s*", re.I)
_OHNE_BEFUND = re.compile(r"\b([Oo])hne Befund\b")
_INHALT = re.compile(r"^\s*RH\s*\d*\s*·\s*[^·]*?\s*·\s*")
_RH_VORN = re.compile(r"^\s*RH\s*\d*\s*·\s*")
_VB_ERGEBNIS = re.compile(r"^\s*(?:Ergebnis|Beurteilung)\b\s*:?\s*", re.I)


@dataclass
class SenfBlock:
    name: str = ""
    kuerzel: List[str] = field(default_factory=list)
    status: str = ""                       # „unauffällig“ / „nicht beurteilbar“ (Block ohne eigene Zeilen)
    befund: List[str] = field(default_factory=list)
    neben: List[str] = field(default_factory=list)
    ergebnis: List[str] = field(default_factory=list)
    pruef: List[str] = field(default_factory=list)      # „⚠ Prüfen: …“ (Abgleich IB Lab/Vara der VM)
    zusatz: List[str] = field(default_factory=list)     # „IB Lab: …“, „Rho: …“, „RBfracture …“ (Abgleich)
    vara: List[str] = field(default_factory=list)       # „Vara: …“
    vorbefund: List[str] = field(default_factory=list)  # unauffällige Mammo: Text des Vorbefunds (VM senf_vorbefund)
    kurz_je_zeile: dict = field(default_factory=dict)   # n3: Zeile → CAS-Kürzel aus der VM-Marke „[hüop] Befund: …“

    @property
    def inhalt(self):
        return bool(self.befund or self.neben or self.ergebnis or self.vorbefund)


@dataclass
class SenfStand:
    bloecke: List[SenfBlock]
    vergleich: List[str]
    v: int = 0
    befund: str = ""                       # Gesamturteil der Ablage (auffaellig/unauffaellig/…)
    vorbefund_datum: str = ""
    empfehlungen_weg: int = 0


def _rein(satz):
    return _OHNE_BEFUND.sub(lambda m: f"{m.group(1)}hne Besonderheiten", " ".join(str(satz or "").split()))


def _ohne_empfehlung(text):
    """Empfehlungssätze („… empfohlen“, „Kontrolle in …“) fallen weg – im Kompaktvorschlag nie eine erfundene Empfehlung.
    → (Text, Zahl entfernter Sätze)."""
    t = " ".join(str(text or "").split())
    if not t:
        return "", 0
    teile, weg = [], 0
    for a, b in br.saetze_mit_lage(t):
        s = t[a:b].strip()
        if s and cv._empfehlung(s):
            weg += 1
            continue
        if s:
            teile.append(s)
    if not br.saetze_mit_lage(t):
        return t, 0
    return " ".join(teile).strip(), weg


# ── kaiscribe-kompakt-mammo-n1 (Peter 15.12.2026, RH 60 kp: „Mammo ist noch etwas durcheinander“) ─────────────────────
# Die VM (ris-mods opus_senf/senf_vorbefund.anwenden) legt den Vorbefund im Abgleich-Eintrag a_… ab (eintraege[i].vorbefund),
# nicht oben in der Ablage – der Kompakt-Weg las nur d["vorbefund"] und hielt den Vorbefund für Senf-Befundzeilen. Außerdem
# packt die VM die Absätze für das SpeechMagic-Feld auf höchstens 6 Zeilen (Titel + erster Absatz in einer Zeile:
# „Mammographie beidseits – Screening und Mammasonographie beidseits Inspektion und Palpation: …“) und setzt eine eigene
# Kopfzeile „Vorbefund vom … übernommen – bitte prüfen“ (ohne ⚠, also nicht rot).
_VB_KOPF = re.compile(r"^\s*Vorbefund\s+vom\s+(\S+?)\s+übernommen\b", re.I)
_VB_TITELWORT = re.compile(r"mammogra|sonogra|mamma|screening", re.I)
_VB_VERBINDER = {"und", "oder", "&", "/", "der", "die", "des", "beider", "von", "zur", "zum"}
_VB_KEIN_KOPF = re.compile(r"^(?:ACR|BI[\s-]?RADS|Dichte|Kategorie|Score)\b", re.I)
_VB_ABSATZ = re.compile(r"(?<=[.!?:])\s+(?=[A-ZÄÖÜ][\wäöüß\-]*(?:\s+(?:und|oder|&|[A-ZÄÖÜ][\wäöüß\-]*)){0,3}\s*:(?:\s|$))")


# VM-Titel vorn an einem Absatz ohne Trenner: „Mammographie beidseits und Mammasonographie beidseits Die Patientin …“
_VB_TITEL_VORN = re.compile(r"^((?:Mammogra|Mammasonogra|Sonogra|Mamma)[^.:!?]*?\b(?:beidseits|bds\.?|rechts|links|Screening))"
                            r"\s+(?=[A-ZÄÖÜ])")


def _vb_titelzeile(z):
    """Erste Zeile nach der VM-Kopfzeile ohne Doppelpunkt und ohne Satzende = Titel der VM (heute_titel)."""
    return ":" not in z and not re.search(r"[.!?]$", z) and len(z) <= 140


def vorbefund_ablage(d):
    """Vorbefund-Feld der Senf-Ablage: oben (ältere Ablage/Test) oder im Abgleich-Eintrag a_… (VM senf_vorbefund 1.0.x).
    → dict ({} = keiner)."""
    if not isinstance(d, dict):
        return {}
    if isinstance(d.get("vorbefund"), dict) and d["vorbefund"].get("zeilen"):
        return d["vorbefund"]
    for e in d.get("eintraege") or []:
        if isinstance(e, dict) and isinstance(e.get("vorbefund"), dict) and e["vorbefund"].get("zeilen"):
            return e["vorbefund"]
    return {}


def _vb_kopf_heraus(z):
    """„<Titel der VM> Inspektion und Palpation: …“ → „Inspektion und Palpation: …“. Nur wenn vor der Überschrift ein
    Untersuchungstitel (Mammo-/Sono-Wort, kein Satzende) steht; sonst unverändert."""
    i = z.find(":")
    if i <= 0:
        return z
    vor = z[:i]
    if re.search(r"[.!?]", vor):
        return z
    w = vor.split()
    j = len(w)
    while j > 0 and (w[j - 1][:1].isupper() or w[j - 1].lower() in _VB_VERBINDER):
        j -= 1
    while j < len(w) and w[j].lower() in _VB_VERBINDER:
        j += 1
    if j == 0 or j >= len(w) or not _VB_TITELWORT.search(" ".join(w[:j])):
        return z
    return " ".join(w[j:]) + z[i:]


def vorbefund_titel(zeilen):
    """Titel, den die VM vor den Vorbefund gesetzt hat (heute_titel aus den CAS-Kürzeln, Langform) – nur als Ersatz, solange
    KaiScribe die CAS-Leistungen noch nicht kennt. → "" (keiner)."""
    for z in zeilen or []:
        z = " ".join(str(z).split())
        if not z or _VB_KOPF.match(z):
            continue
        if _vb_titelzeile(z):
            return z
        m = _VB_TITEL_VORN.match(z)
        if m:
            return m.group(1).strip()
        rest = _vb_kopf_heraus(z)
        return z[:len(z) - len(rest)].strip() if rest != z else ""
    return ""


def vorbefund_absaetze(zeilen):
    """Vorbefund-Zeilen der VM → (Absätze wörtlich wie im Vorbefund, Datum aus der VM-Kopfzeile). Die VM-Kopfzeile
    „Vorbefund vom … übernommen – bitte prüfen“ und eine reine Titelzeile fallen weg (Titel/Prüfzeile setzt der Kompakt-
    Weg selbst), zusammengelegte Absätze werden an „. Überschrift:“ wieder getrennt (ACR/BI-RADS bleiben im Satz)."""
    out, datum = [], ""
    for z in zeilen or []:
        z = " ".join(str(z).split())
        if not z:
            continue
        m = _VB_KOPF.match(z)
        if m:
            datum = datum or m.group(1).rstrip(".,;")
            continue
        if not out and _vb_titelzeile(z):
            continue                                   # reine Titelzeile der VM (heute_titel, auch „Röntgen des Thorax …“)
        if not out:
            m = _VB_TITEL_VORN.match(z)
            z = z[m.end():] if m else _vb_kopf_heraus(z)
        teile, pos = [], 0
        for m2 in _VB_ABSATZ.finditer(z):
            kopf = z[m2.end():]
            if _VB_KEIN_KOPF.match(kopf):
                continue
            teile.append(z[pos:m2.start()].strip())
            pos = m2.end()
        teile.append(z[pos:].strip())
        out += [t for t in teile if t]
    return out, datum


def senf_stand(d, leistungen=None):
    """Fertige Senf-Ablage → SenfStand (je Untersuchung Titel, Befund, Nebenbefund, Ergebnis, Prüf-/Zusatzzeilen) oder
    None (noch nicht fertig / keine Datei / Fehler). Gleiche Gliederung wie das Senf-Feld und der SpeechMagic-Rahmen
    (senf_anzeige.gliederung) – nur hier als Bausteine für den Befund."""
    if not isinstance(d, dict) or str(d.get("status") or "").strip().lower() != _senf.FERTIG:
        return None
    bef = str(d.get("befund") or "").strip().lower()
    zeilen = _senf._zeilen(d)
    az, zus = _senf.abgleich_extras(d)
    basis = [] if bef == "unauffaellig" else zeilen
    extra = [z for z in az + zus if z not in basis]
    teile = _senf.gliederung(d, basis + extra, leistungen, bef if bef in _senf.STATUS_WORT else None)
    vb = vorbefund_ablage(d)
    vb_zeilen = {" ".join(str(z).split()) for z in (vb.get("zeilen") or []) if str(z).strip()}
    stand = SenfStand(bloecke=[], vergleich=[], v=_senf.datei_v(d), befund=bef,
                      vorbefund_datum=str(vb.get("datum") or ""))
    akt, sammel = None, []

    def neu(name="", status=""):
        b = SenfBlock(name=name or "", status=status or "")
        stand.bloecke.append(b)
        return b

    for art, x in teile:
        if art == "status":
            akt = neu(x[0], x[1])
        elif art == "titel":
            akt = neu(x)
        elif art == "sammel":
            akt = akt                        # Sammelzeilen werden unten je Modul verteilt
        elif art == "warnung":               # senf-sm-ibl-block-doppelt-n1: ⚠ kommt jetzt getrennt (SM/Feld: ganz oben) –
            sammel.append(" ".join(str(x).split()))     # im Kompakt-Befund wie bisher je Modul verteilt
        elif art == "vergleich":
            stand.vergleich.append(_RH_VORN.sub("", " ".join(str(x).split()), count=1))
        elif art == "zeile":
            z = " ".join(str(x).split())
            if _senf.ist_zusatz(z):
                sammel.append(z)
                continue
            if akt is None:
                akt = neu()
            rh, kopf = _senf.zeile_kopf(z)
            if kopf:
                for k in _senf._kuerzel(kopf):
                    if k.lower() not in [x.lower() for x in akt.kuerzel]:
                        akt.kuerzel.append(k)
            inhalt = _INHALT.sub("", z, count=1) if kopf else _RH_VORN.sub("", z, count=1)
            if z in vb_zeilen or inhalt in vb_zeilen:
                akt.vorbefund.append(inhalt)
                continue
            if kopf and _senf.block_status(z):           # „RH 1 · bü · unauffällig“ als einzige Zeile
                akt.status = akt.status or "unauffällig"
                continue
            ms = _STATUS_PRAEFIX.match(inhalt)            # lws-becken-n1: „unauffällig: <Sätze>“ (RH 137) = Status
            if ms:
                wort = ms.group(1).lower()
                if not wort.startswith("unauff"):
                    akt.status = "auffällig" if wort.startswith("auff") else "nicht beurteilbar"
                elif not akt.status:
                    akt.status = "unauffällig"
            for kurz_seg, seg in _segmente(inhalt):
                m = _LABEL.match(seg)
                art_z = (m.group(1).lower() if m else "befund")
                text = seg[m.end():] if m else seg
                text = senf_meta_weg(text)
                text, weg = _ohne_empfehlung(_rein(text))
                stand.empfehlungen_weg += weg
                if not text:
                    continue
                if art_z.startswith("neben"):
                    akt.neben.append(text)
                elif art_z in ("ergebnis", "beurteilung"):
                    akt.ergebnis.append(text)
                else:
                    akt.befund.append(text)
                if kurz_seg:
                    akt.kurz_je_zeile[text] = kurz_seg
    alle_k = [k for b in stand.bloecke for k in b.kuerzel]
    for z in sammel:
        inhalt = _RH_VORN.sub("", z, count=1)
        k = _senf.modul_kuerzel(inhalt, alle_k)
        ziel = next((b for b in stand.bloecke if k and k.lower() in [x.lower() for x in b.kuerzel]), None)
        if ziel is None:
            ziel = stand.bloecke[0] if stand.bloecke else neu()
        if inhalt.startswith("⚠"):
            ziel.pruef.append(inhalt)
        elif re.match(r"^Vara\s*:", inhalt, re.I):
            ziel.vara.append(inhalt)
        else:
            ziel.zusatz.append(inhalt)
    for b in stand.bloecke:                # ibl-auffaellig-n1: nur Senf-Rest („sonst unauffällig“) = unauffällig
        if nur_fragment(b):
            b.befund, b.status = [], "unauffällig"
    return stand


def nur_fragment(b):
    """ibl-auffaellig-n1 (RH 34): Senf-Block, dessen Befund nur aus Resten ohne Bezug besteht („sonst unauffällig“, „Rest
    unauffällig“ – die VM hat den Satz zur Region an IB Lab abgegeben), ohne Nebenbefund/Ergebnis?"""
    return bool(b.befund) and all(_FRAGMENT.match(z) for z in b.befund) and not b.neben and not b.ergebnis \
        and not b.vorbefund


# ── kaiscribe-uebung-geruest-fehlt-n3 (RH57 kp, Übung 09.12.2026): Senf-Vermerke gehören nicht in den Befund ─────────
# Der Senf ist im Kompaktmodus die Basis (oben), aber seine Arbeitsvermerke sind kein Befundtext: Status-Präfix
# („unauffällig:“, „Nachaufnahme: unauffällig:“), Sätze über die gezeigten Bilder („Die Ganzbeinaufnahme [uex1] ist unter
# den gezeigten Bildern nicht enthalten.“ – mit CAS-Kürzel als Platzhalter), „Einschränkung: …“ und „(Vergleich: …)“ am
# Satzende, „(ohne Voraufnahme)“/„(Voraufnahme vorhanden, …)“ (der Vergleich steht als eigene Senf-Zeile bzw. im Satz).
_PRAEFIX = re.compile(r"^\s*(?:(?:Nachaufnahme|Nachtrag|Ergänzung|Zusatzaufnahme)\s*:\s*)?"
                      r"(?:(?:unauffällig|auffällig|unauffaellig|auffaellig|nicht beurteilbar)\s*:\s*)", re.I)
_PRAEFIX_NUR = re.compile(r"^\s*(?:Nachaufnahme|Nachtrag|Ergänzung|Zusatzaufnahme)\s*:\s*", re.I)
_STATUS_PRAEFIX = re.compile(r"^\s*(?:(?:Nachaufnahme|Nachtrag|Ergänzung|Zusatzaufnahme)\s*:\s*)?"
                             r"(unauffällig|auffällig|unauffaellig|auffaellig|nicht beurteilbar)\s*:", re.I)
_VERGLEICH_KLAMMER = re.compile(r"\s*\(\s*(?:Vergleich\s*:|ohne\s+Voraufnahme|Voraufnahme\s+vorhanden)[^()]*\)", re.I)
_META_SATZ = re.compile(r"\b(?:gezeigten|vorliegenden|übermittelten|übertragenen)\s+Bilder|\bnicht\s+(?:mit\s+)?enthalten\b"
                        r"|\[[a-zäöüß0-9]{2,12}\]|^\s*Einschränkung\s*:", re.I)
# senf-vorschlag-wie-sm-n1: Klammern, die kein Befundtext sind – Senf-Arbeitsvermerk („(nur visuell, nicht gemessen)“) und
# Abgleich-Einschub der VM („(RBfracture: keine Fraktur)“, „(IB Lab: …)“, „(Rho …)“, „(Vara …)“, „(Senf zu FROG: …)“)
_META_KLAMMER = re.compile(r"\s*\(\s*(?:nur\s+visuell|visuell\s+(?:geschätzt|beurteilt)|nicht\s+gemessen|ohne\s+Messung"
                           r"|geschätzt\b|IB\s*-?\s*Lab\b|RB\s*-?\s*fracture\b|Rho\b|Vara\b|(?:Senf|Vorschlag)\s+zu\b"
                           r"|(?:FROG|LAMA|HIPPO|KOALA|SQUIRREL|PANDA)\s*:)[^()]*\)", re.I)
_MARKEN = re.compile(r"[🔴🟠🟡🟢⚠️]\s*|❗\s*")


_SEGMENT = re.compile(r"\[([^\[\]\s]{1,12})\]\s*(?=(?:Befund|Nebenbefunde?|Ergebnis|Beurteilung)\s*:)", re.I)


def _segmente(inhalt):
    """„[hüop] Befund: … [hüop] Nebenbefund: … [hül] Ergebnis: …“ (VM-Marke je CAS-Untersuchung, RH80 03.12.) →
    [(kürzel, „Befund: …“), …]; ohne Marke [(None, inhalt)]. Die Marke ist kein Platzhalter (sonst „… Befund:“)."""
    out, pos, akt = [], 0, None
    for m in _SEGMENT.finditer(inhalt):
        vor = inhalt[pos:m.start()].strip()
        if vor:
            out.append((akt, vor))
        akt, pos = m.group(1), m.end()
    rest = inhalt[pos:].strip()
    if rest:
        out.append((akt, rest))
    return out or [(None, inhalt)]


def senf_meta_weg(text):
    """Senf-Zeile (ohne „RH · Kürzel ·“-Kopf) → Text ohne Status-Präfix, ohne „(Vergleich: …)“ und ohne Meta-Sätze."""
    t = " ".join(str(text or "").split())
    for _ in range(3):
        n = _PRAEFIX.sub("", t, count=1)
        n = _PRAEFIX_NUR.sub("", n, count=1)
        if n == t:
            break
        t = n
    t = _VERGLEICH_KLAMMER.sub("", t).strip()
    t = " ".join(_MARKEN.sub("", _META_KLAMMER.sub("", t)).split())     # senf-vorschlag-wie-sm-n1
    t = re.sub(r"\s+([.,;:])", r"\1", t)
    lagen = br.saetze_mit_lage(t)
    if not lagen:
        return "" if _META_SATZ.search(t) else t
    for a, b_ in reversed(lagen):          # nur die Meta-Sätze herausschneiden – alles andere bleibt Zeichen für Zeichen
        if _META_SATZ.search(t[a:b_]):
            t = t[:a].rstrip() + (" " if t[:a].strip() and t[b_:].strip() else "") + t[b_:].lstrip()
    return " ".join(t.split()).strip()


_TITEL_WORT = re.compile(r"[a-zäöüß]{4,}|(?<![a-zäöüß])(?:hws|bws|lws|gws|osg|isg)(?![a-zäöüß])")   # + WS-Kürzel
_TITEL_FUELL = {"röntgen", "roentgen", "ebenen", "ebene", "rechts", "links", "beidseits", "rechten", "linken", "rechte",
                "linke", "beider", "aufnahme", "aufnahmen", "untersuchung", "stand", "liegend", "stehend", "seitlich"}


def _woerter(t):
    return {w for w in _TITEL_WORT.findall(str(t or "").lower()) if w not in _TITEL_FUELL}


def _bloecke_aufteilen(bloecke, unters, leistungen, titel_map, templates):
    """Ein Senf-Block für mehrere CAS-Untersuchungen (Kopf „kniepatr,uex1“, ein Kombi-Titel) → je Untersuchung ein Block
    mit eigenem Senf-Titel (titel_map) in CAS-Reihenfolge – sonst stand die Ganzbeinaufnahme doppelt (Kombi-Titel +
    eigener Normal-Abschnitt). Jede Senf-Zeile geht zu der Untersuchung, deren Titelwörter sie nennt („Ganzbein rechts
    stehend …“ → Ganzbeinaufnahme), sonst zur ersten. Mammo/Vorbefund/Vara-Blöcke bleiben unverändert."""
    out = []
    for b in bloecke:
        ls = [l for l in unters if any(k.lower() == (l.kurz or "").lower() for k in b.kuerzel)]
        if len(ls) < 2 or b.vorbefund or b.vara or any("mamma" in (l.regionen or set()) for l in ls):
            out.append(b)
            continue
        woerter = []
        for l in ls:
            w = _woerter(" ".join([titel_map.get((l.kurz or "").lower(), ""), (templates.get(l.vorlage) or {})
                                   .get("display_name", ""), l.label or "", l.vorlage or ""]).replace("_", " "))
            woerter.append(w)
        eigen = [w - set().union(*(x for j, x in enumerate(woerter) if j != i)) for i, w in enumerate(woerter)]

        def ziel(z):
            k = b.kurz_je_zeile.get(z)
            if k and k.lower() in [x.lower() for x in (l.kurz or "" for l in ls)]:
                return [x.lower() for x in (l.kurz or "" for l in ls)].index(k.lower())
            tok = _woerter(z)
            punkte = [sum(1 for t in tok if any(w.startswith(t) or t.startswith(w) for w in e)) for e in eigen]
            return punkte.index(max(punkte)) if max(punkte) > 0 else 0

        neu = [SenfBlock(name=titel_map.get((l.kurz or "").lower(), ""), kuerzel=[l.kurz], status=b.status) for l in ls]

        def verteilen(z, feld):
            """lws-becken-n1 (RH 137: „LWS … . Becken im Stehen …“ in EINER Zeile stand ganz beim Becken): je Satz
            zuordnen; ein Satz ohne eigene Titelwörter bleibt bei der Untersuchung des Satzes davor."""
            k = b.kurz_je_zeile.get(z)
            lagen = br.saetze_mit_lage(z) if not k else []
            if len(lagen) < 2:
                getattr(neu[ziel(z)], feld).append(z)
                return
            stuecke, vorher = [], ziel(z)
            for a, e in lagen:
                s = z[a:e].strip()
                tok = _woerter(s)
                treffer = max(sum(1 for t in tok if any(w.startswith(t) or t.startswith(w) for w in x)) for x in eigen)
                j = ziel(s) if treffer > 0 else vorher
                if stuecke and stuecke[-1][0] == j:
                    stuecke[-1][1].append(s)
                else:
                    stuecke.append((j, [s]))
                vorher = j
            for j, saetze in stuecke:
                getattr(neu[j], feld).append(" ".join(saetze))

        for z in b.befund:
            verteilen(z, "befund")
        for z in b.neben:
            verteilen(z, "neben")
        for z in b.ergebnis:
            verteilen(z, "ergebnis")
        kurz = [l.kurz for l in ls]

        def ziel_modul(z):                  # „(Senf zu FROG: …)“, „IB Lab: FROG …“ → Untersuchung des Moduls (Fuß)
            k = _senf.modul_kuerzel(z, kurz)
            return kurz.index(k) if k in kurz else ziel(z)

        for z in b.pruef:
            neu[ziel_modul(z)].pruef.append(z)
        for z in b.zusatz:
            neu[ziel_modul(z)].zusatz.append(z)
        out += neu
    return out


# ───────────────────────────── Normalgerüst aus der CAS-Untersuchung ─────────────────────────────
def _untersuchungen(leistungen, templates):
    """CAS-Leistungen mit eigener Vorlage (ohne Abrechnungsposten, ohne DEXA) in CAS-Reihenfolge, je Vorlage+Seite einmal."""
    if not leistungen:
        return []
    h = cv.CasHinweis(leistungen, templates)
    out, gesehen = [], set()
    for l in h.alle:
        if not l.spezifisch or l.vorlage not in templates:
            continue
        key = (l.vorlage, l.seite or "")
        if key in gesehen:
            continue
        gesehen.add(key)
        out.append(l)
    return out


def normal_teil(l, templates):
    """Normalbefund einer CAS-Untersuchung wie der Normalbefund-Weg (pipeline.bypass_befund): Titel der Vorlage mit Seite,
    Befund = Vorlage wörtlich, Ergebnis = Normal-Ergebnis der Vorlage. Kein Modell."""
    import pipeline as _pl
    t = templates.get(l.vorlage) or {}
    if not t.get("body"):
        return ""
    seite = l.seite if l.seite in ("rechts", "links", "beidseits") else ""
    raw = (t.get("display_name") or l.label or "") + (f" {seite}" if seite else "")
    n = _pl.bypass_befund(raw, t, seite=seite or None, erzwingen=seite == "beidseits")
    return re.sub(r"(## Befund\n)\n+", r"\1", n, count=1)      # keine Leerzeile direkt unter „Befund“


def _titel(report):
    m = re.search(r"^## (.+)$", report or "", re.M)
    return m.group(1).strip() if m else ""


# ── kaiscribe-kompakt-lws-becken-n1: LWS/HWS mit Funktionsaufnahmen = EIN Abschnitt ──────────────────────────────────
# cas_vorlagen teilt „LWS mit Funktionaufnahmen“ (kaiscribe-funktion-n1) in zwei Untersuchungen mit demselben CAS-Kürzel
# (Grund- + Funktions-Vorlage). Im Kompakt-Vorschlag bekamen beide den Senf-Titel „Röntgen der LWS in 2 Ebenen mit
# Funktionsaufnahmen“ → zwei Abschnitte mit gleichem Titel (RH 137). Jetzt: ein Abschnitt, Befund = Normaltext 2 Ebenen
# + Normaltext Funktion, EIN Ergebnis (Sätze beider Normal-Ergebnisse ohne Doppelung).
def _funktion_paare(unters):
    """{id(Grund-Untersuchung): Funktions-Untersuchung} für Paare aus derselben CAS-Leistung (gleiches Kürzel)."""
    paare = {}
    for a, b in zip(unters, unters[1:]):
        if (a.kurz or "") and (a.kurz or "").lower() == (b.kurz or "").lower() and any(
                (a.vorlage, b.vorlage) == p for p in cv.FUNKTION_VORLAGEN.values()):
            paare[id(a)] = b
    return paare


_NT = re.compile(r"^## (?P<titel>.+?)\n\s*## Befund\n(?P<befund>.*?)(?:\n\s*## Ergebnis\n(?P<ergebnis>.*))?$", re.S)


def funktion_titel(l, templates):
    """„Lendenwirbelsäule in 2 Ebenen mit Funktionsaufnahmen“ (Langform aus der Grund-Vorlage)."""
    t = _titel(normal_teil(l, templates)) or (templates.get(l.vorlage) or {}).get("display_name") or l.label or ""
    return t.strip().rstrip(":").strip() + " mit Funktionsaufnahmen"


def funktion_normal(grund, funk, templates):
    """Normaltext Grund + Funktion als EIN Abschnitt (Titel funktion_titel), ein Ergebnis."""
    a, b = (_NT.match(normal_teil(x, templates).strip()) for x in (grund, funk))
    if not a or not b:
        return normal_teil(grund, templates)
    befund = [z for m in (a, b) for z in m.group("befund").strip().split("\n") if z.strip()]
    erg, gesehen = [], set()
    for m in (a, b):
        t = " ".join((m.group("ergebnis") or "").split())
        for x, e in br.saetze_mit_lage(t):
            s = t[x:e].strip()
            k = br.vorlage_normalisieren(s)
            if s and k not in gesehen:
                gesehen.add(k)
                erg.append(s)
    return _block_text(funktion_titel(grund, templates), befund, [" ".join(erg)] if erg else [])


def senf_auffaellig(b, st):
    """Senf-Block auffällig? Status „unauffällig“ (Zeile „unauffällig: …“ bzw. nur Status) → nein; „auffällig“/„nicht
    beurteilbar“ → ja; sonst das Gesamturteil der Ablage."""
    s = (b.status or "").lower()
    if s.startswith("unauff"):
        return False
    if s.startswith(("auff", "nicht")):
        return True
    return bool(b.inhalt) and (st is None or st.befund != "unauffaellig")


def senf_hinweis(b, titel, vergleich=()):
    """Senf-Text eines Blocks für die Hinweisleiste: „Senf <Titel> (auffällig): Befund … Ergebnis: … (Vergleich …)“."""
    teile = list(b.befund) + [f"Nebenbefund: {z}" for z in b.neben] + [f"Ergebnis: {z}" for z in b.ergebnis]
    if not teile:
        return ""
    wort = (b.status or "").strip()
    kopf = "Vorschlag" + (f" {titel}" if titel else "") + (f" ({wort})" if wort else "")
    return f"{kopf}: " + " ".join(teile) + "".join(f" ({z})" for z in vergleich if z)


def _passt(block, l, leistungen, titel_map):
    if any(k.lower() == (l.kurz or "").lower() for k in block.kuerzel):
        return True
    if not block.kuerzel and block.name and l.kurz:
        return _senf.untersuchung_name(l.kurz, leistungen, titel_map) == block.name
    return False


# ───────────────────────────── Vorschlag ─────────────────────────────
@dataclass
class Vorschlag:
    text: str = ""
    herkunft: List[Tuple[str, str]] = field(default_factory=list)   # (Zeile, Quelle) – nur intern / Protokoll (Zahlen)
    hinweise: List[str] = field(default_factory=list)               # Anzeige (Statuszeile), nicht im Text
    ibl: Optional[object] = None                                    # ibl_bausteine.Einsatz (behandelt/eingesetzt)
    senf_v: Optional[int] = None                                    # eingebaute Senf-Fassung (None = ohne Senf)
    vara: bool = False                                              # Vara-Zeile eingebaut
    teile: int = 0
    senf_hinweise: List[str] = field(default_factory=list)          # lws-becken-n1: Senf-Text für die Hinweisleiste
    senf_zeilen: List[str] = field(default_factory=list)            # senf-vorschlag-wie-sm-n1: Zeilen aus dem Senf (Farbe)
    senf_texte: List[str] = field(default_factory=list)             # … Senf-Text je Abschnitt für die Fußleiste, wenn
    #                                                                 Peter schon geändert hat (dann nichts „übernommen“)

    def zaehlen(self):
        z = {}
        for _t, q in self.herkunft:
            z[q] = z.get(q, 0) + 1
        return z


def _block_text(titel, befund, ergebnis):
    out = [f"## {titel}" if titel else ""]
    if befund:
        out += ["", "## Befund"] + befund
    if ergebnis:
        out += ["", "## Ergebnis"] + ergebnis
    return br.ergebnis_nummerieren("\n".join(z for i, z in enumerate(out) if z or i)).strip()


_SIEHE_IBL = re.compile(r"^\s*siehe\s+IB\s*-?\s*Lab\b\.?\s*$", re.I)


def _senf_teil(b, titel, vergleich, vb_datum, ibl_da=False):
    """Senf-Block → (Befundtext-Abschnitt, Herkunft). Ergebnis „siehe IB Lab.“ (VM-Abgleich): mit IB-Lab-Baustein setzt
    die IB-Lab-Kette das Ergebnis selbst ein (Satz fällt weg), ohne Baustein → Prüfzeile."""
    herkunft, befund, ergebnis = [], [], []
    for z in vergleich:
        befund.append(z)
        herkunft.append((z, "senf"))
    if b.vorbefund:
        vb_bef, vb_erg, im_erg = [], [], False
        absaetze, kopf_datum = vorbefund_absaetze(b.vorbefund)
        vb_datum = vb_datum or kopf_datum
        p = PRUEF + "Vorbefund" + (f" vom {vb_datum}" if vb_datum else "") + " übernommen"
        befund.append(p)                                # n1 (RH 60): rote Prüfzeile oben, statt der VM-Zeile ohne ⚠
        herkunft.append((p, "pruefen"))
        for z in absaetze:
            if _VB_ERGEBNIS.match(z):
                im_erg = True
                rest = _VB_ERGEBNIS.sub("", z, count=1).strip()
                if rest:
                    vb_erg.append(rest)
                continue
            (vb_erg if im_erg else vb_bef).append(z)
        befund += vb_bef
        ergebnis += vb_erg
        herkunft += [(z, "vorbefund") for z in vb_bef + vb_erg]
    for z in b.befund:
        befund.append(z)
        herkunft.append((z, "senf"))
    for z in b.neben:
        s = "Nebenbefund: " + z
        befund.append(s)
        herkunft.append((s, "senf"))
    for z in b.vara:
        befund.append(z)
        herkunft.append((z, "vara"))
    for z in b.pruef:
        s = z if z.startswith("⚠") else PRUEF + z
        befund.append(s)
        herkunft.append((s, "pruefen"))
    for z in b.ergebnis:
        if _SIEHE_IBL.match(z):
            if not ibl_da:
                p = PRUEF + "Ergebnis des Vorschlags „siehe IB Lab“, IB-Lab-Werte fehlen noch"
                befund.append(p)
                herkunft.append((p, "pruefen"))
            continue
        ergebnis.append(z)
        herkunft.append((z, "senf"))
    return _block_text(titel, befund, ergebnis), herkunft


_WIDERSPRUCH = re.compile(r"widerspricht|laut IB Lab|verneint|nicht ins Ergebnis übernommen|nennt schon", re.I)


def _hinweis_modul(h, bausteine):
    kopf = h.split(":", 1)[0].strip()
    for b in bausteine or []:
        if kopf in (b.name, b.label) or kopf.startswith(b.label or "\0"):
            return b.modul
    return None


def _pruef_einsetzen(text, zeilen_je_titel):
    """{titel|None: [Prüfzeilen]} → jeweils am Ende des Befundteils dieses Abschnitts (None/unbekannt: erster Abschnitt)."""
    if not zeilen_je_titel:
        return text
    zeilen = text.split("\n")
    bl = [b for b in _bf.bloecke(text) if b["befund"] or b["ergebnis"]]
    einfuegen = {}
    for titel, neu in zeilen_je_titel.items():
        ziel = next((b for b in bl if titel and (b["titel"] or "").strip() == titel.strip()), None) or (bl[0] if bl else None)
        if ziel is None:
            pos = len(zeilen)
        elif ziel["befund"]:
            a, e = ziel["befund"]
            j = _bf._letzte_inhaltszeile(zeilen, a, e)
            pos = (j if j is not None else a - 1) + 1
        else:
            pos = ziel["ergebnis"][0] - 1
        einfuegen.setdefault(pos, []).extend(neu)
    for pos in sorted(einfuegen, reverse=True):
        zeilen[pos:pos] = einfuegen[pos]
    return "\n".join(zeilen)


_ABSCHNITTE = {"befund", "nebenbefund", "ergebnis"}


def _pruef_heraus(text):
    """„⚠“-Zeilen vor der IB-Lab-Kette herausnehmen (eine Senf-Prüfzeile mit „Calcaneusneigungswinkel 12,4°“ ließ die
    Kette sonst den IB-Lab-Satz als „schon im Befund“ weglassen). → (Text ohne ⚠-Zeilen, [(Titel, Zeile davor, Zeile)])"""
    rest, weg, titel = [], [], None
    for z in text.split("\n"):
        s = z.strip()
        if s.startswith("## ") and s[3:].strip().rstrip(":").lower() not in _ABSCHNITTE:
            titel = s[3:].strip()
        if s.startswith("⚠"):
            weg.append((titel, next((r for r in reversed(rest) if r.strip()), None), z))
            continue
        rest.append(z)
    return "\n".join(rest), weg


def _pruef_zurueck(text, weg):
    """Herausgenommene ⚠-Zeilen wieder hinter dieselbe Zeile im selben Abschnitt (sonst ans Ende des Befundteils)."""
    zeilen = text.split("\n")
    rest = {}
    for titel, vor, z in weg:
        if z in zeilen:
            continue
        start = next((i for i, x in enumerate(zeilen) if titel and x.strip() == f"## {titel}"), 0)
        i = next((i for i in range(start, len(zeilen)) if vor is not None and zeilen[i] == vor), None)
        if i is None:
            rest.setdefault(titel, []).append(z)
            continue
        j = i + 1
        while j < len(zeilen) and zeilen[j].startswith("⚠"):
            j += 1
        zeilen.insert(j, z)
    return _pruef_einsetzen("\n".join(zeilen), rest)


_MAMMO_BLOCK = re.compile(r"mam|^uso|brust", re.I)


def _ist_mammo_block(b, mammo_l, leistungen, titel_map):
    if b.vorbefund or b.vara:
        return True
    if any(_passt(b, l, leistungen, titel_map) for l in mammo_l):
        return True
    return any(_MAMMO_BLOCK.search(k) for k in b.kuerzel) or bool(re.search(r"mammo|mamma", b.name or "", re.I))


def mammo_titel(mammo_l, templates):
    """Langform aus den CAS-Leistungen: „Mammographie beidseits und Mammasonographie beidseits“ (Vorlagen-Titel mit Seite
    wie der Normalbefund-Weg, je Titel einmal) – nie der Plaza-Kurzname „Mammo“."""
    namen = []
    for l in mammo_l:
        t = _titel(normal_teil(l, templates)) or (templates.get(l.vorlage) or {}).get("display_name") or l.label or ""
        t = t.strip().rstrip(":").strip()
        if t and t not in namen:
            namen.append(t)
    return " und ".join(namen)


def _mammo_teil(mammo_l, st, templates, leistungen, titel_map, vergleich, ibl_da, benutzt):
    """kaiscribe-kompakt-mammo-n1 (Peter 15.12.2026, RH 60): Mammographie + Mamma-Sono im Kompakt-Weg.
    - nie ein Normalgerüst (normalgeruest.ist_mammo: eigene Vorbefund-Regel, Zweitlesung) – auch nicht, wenn der Senf die
      Studie nur „Mammo“ nennt (Plaza-Name statt CAS-Kürzel → passte zu keiner Leistung → Gerüst für beide + dritter Block);
    - EIN Abschnitt, Titel in Langform aus den CAS-Leistungen;
    - unauffällige Mammo mit Vorbefund der VM: rote Prüfzeile „⚠ Prüfen: Vorbefund vom … übernommen“, Vorbefund wörtlich
      (Absätze/Überschriften wie im Vorbefund), Vara-Zeile, Ergebnis = Vorbefund-Ergebnis (ACR/BI-RADS wie dort);
    - kein Vorbefund (BI-RADS ≥ 3, auffälliger Senf, Vara ≥ 76, VM wartet noch auf Vara): Senf-Zeilen, sonst nur
      Titel + Prüfzeile „kein Vorbefund übernommen – Befund bitte diktieren“ (Arzt diktiert selbst). Ohne Senf: nichts.
    → (Abschnitt, Herkunft); ("", []) = kein Abschnitt."""
    if st is None:
        return "", []
    titel = mammo_titel(mammo_l, templates)
    bl = [(i, b) for i, b in enumerate(st.bloecke) if i not in benutzt
          and _ist_mammo_block(b, mammo_l, leistungen, titel_map)]
    if not bl and len(st.bloecke) == 1 and not st.bloecke[0].kuerzel and 0 not in benutzt:
        bl = [(0, st.bloecke[0])]                     # Senf ohne Untersuchungs-Kopf, Auftrag nur Mammo
    if not bl:
        return "", []
    m = SenfBlock(name=titel)
    for i, b in bl:
        benutzt.add(i)
        b.name = titel                                # Zusatz-Prüfzeilen dieses Blocks landen im Mammo-Abschnitt
        for f in ("kuerzel", "befund", "neben", "ergebnis", "pruef", "zusatz", "vara", "vorbefund"):
            for z in getattr(b, f):
                if z not in getattr(m, f):
                    getattr(m, f).append(z)
        m.status = m.status or b.status
    if m.inhalt:
        return _senf_teil(m, titel, vergleich, st.vorbefund_datum, ibl_da)
    p = PRUEF + "kein Vorbefund übernommen – Befund bitte diktieren"
    m.pruef = [p] + m.pruef
    t, h = _senf_teil(m, titel, vergleich, st.vorbefund_datum, ibl_da)
    return t, h


def _kein_modell(_prompt):
    raise RuntimeError("KaiScribe Kompakt: beim Öffnen kein Modellaufruf")


def nachbearbeiten(report, ctx):
    """Die deterministische Kette nach einem Diktat – IB Lab einsetzen, Rho-Regel, Grundregeln, Schluss, Prüfzeilen
    (pipeline.ibl_anwenden/_osteopen/_schluss/_pruefen) – ohne Diktat und ohne Modell (ctx.llm wirft)."""
    import pipeline as _pl
    ctx.llm = _kein_modell
    ctx.korrektur = None
    erg = _pl.Ergebnis(raw="", report=report)
    erg = _pl.ibl_anwenden(erg, ctx)
    erg = _pl._osteopen(erg, ctx, diktat="")
    erg = _pl._schluss(erg, ctx)
    erg = _pl._pruefen(erg, ctx)
    return erg


def _senf_vorschlag_block(b):
    """senf-vorschlag-wie-sm-n1: nur Befund-, Nebenbefund- und Ergebnissätze + Abgleich-⚠ (bleiben rote Prüfzeilen) des
    Senf-Blocks; Vara/Zusatz/Vorbefund nicht (Zusatz → Prüfzeile bzw. IB-Lab-Kette, Vara → Fußleiste)."""
    return SenfBlock(name=b.name, kuerzel=list(b.kuerzel), status=b.status, befund=list(b.befund), neben=list(b.neben),
                     ergebnis=list(b.ergebnis), pruef=list(b.pruef), kurz_je_zeile=dict(b.kurz_je_zeile))


def _hat_ergebnis(b):
    return any(z.strip() and not _SIEHE_IBL.match(z) for z in b.ergebnis)


# ───────────────────────────── IB Lab auffällig → Vorschlag (kaiscribe-kompakt-ibl-auffaellig-n1) ─────────────────────────
_KL_LANG = re.compile(r"Kellgren[\s-]*(?:&|und)?[\s-]*Lawrence[\s-]*(?:Grad|Score)?(?:\s+(rechts|links))?\s*:?\s*([0-4])\b",
                      re.I)
_KL_KURZ = re.compile(r"(?<![A-Za-z])KL\s*([0-4])(?:\s+(re|li|rechts|links|bds|beidseits)\b\.?)?", re.I)
_SEITE_SATZ = re.compile(r"(?<![a-zäöüß])(rechts|links|beidseits|beidseitig)(?![a-zäöüß])", re.I)
_SEITE_KURZ = {"re": "rechts", "rechts": "rechts", "li": "links", "links": "links", "bds": "beidseits",
               "beidseits": "beidseits", "beidseitig": "beidseits"}
_IBL_ABGLEICH = re.compile(r"\b(?:IB\s*-?\s*Lab|KOALA|HIPPO|FROG|LAMA|SQUIRREL|PANDA|RBfracture)\b|\bKL\s*\d", re.I)
_UNKLAR = re.compile(r"Seite\s+unklar|widersprüchlich|Seite\s+fehlt", re.I)
_RBF = re.compile(r"RBfracture\s+meldet\s+(?:eine\s+)?Fraktur\s*(.*?)\s*(?:[–-]\s*bitte\s+prüfen)?\s*\.?\s*$", re.I)
_VORRANG_SATZ = re.compile(r"^\s*IB\s*Lab\s*:\s*(HIPPO|FROG|LAMA|SQUIRREL|PANDA|KOALA)\s+(.+)$", re.I)
_KLAMMER_SENF = re.compile(r"\s*\(\s*(?:Senf|Vorschlag)\s*:[^()]*\)")
# Thema, das ein auffälliger Senf schon nennt → IB Lab kommt nicht dazu (wie ris-mods senf_abgleich.REGION_SACH)
_IBL_THEMA = {"koala": re.compile(r"gonarthr|femorotibial|tibiofemoral|kellgren|osteophyt|gelenks?spalt", re.I),
              "hippo": re.compile(r"cox\w*|dysplas|\blce\b|\bccd\b|überdach|pfannendach|beckenschiefst|beinlängendiff", re.I),
              "lama": re.compile(r"beinachs|genu\s+va|valgisch|varisch|\bhka\b|\bmad\b|beinlängendiff", re.I),
              "frog": re.compile(r"hallux|gewölb|plattfu|senkfu|hohlfu|spreizfu|knickfu|\bpes\s|metatarsus|digitus", re.I),
              "squirrel": re.compile(r"skolio|cobb|seitverbieg|lordos|kyphos", re.I),
              "panda": re.compile(r"knochenalter|skelettalter", re.I),
              "rbfracture": re.compile(r"fraktur|frakturlinie", re.I)}


# Normalsätze der Vorlage zum Thema eines IB-Lab-Moduls (ohne eigenen Baustein, Vorrang-Satz als Ergebnis) → weg
_IBL_THEMA_NORMAL = {"hippo": re.compile(r"pfannendach|pfannendächer|überdach|deckung\s+der\s+hüftk", re.I),
                     "lama": re.compile(r"achse|beinlänge", re.I),
                     "frog": re.compile(r"fu(?:ß|ss)gewölbe|stellung\s+der\s+phalangen|fu(?:ß|ss)skelett", re.I),
                     "squirrel": re.compile(r"lot\b|skoli|seitverbieg|schwingung|achs", re.I),
                     "panda": re.compile(r"skelettalter|knochenalter", re.I)}
_NORMALSATZ = re.compile(r"regelrecht|regulär|\bnorm|ordnungsgemäß|unauffällig|\bgute?\b|gleichhoch|kongruent|symmetrisch",
                         re.I)
_KETTE_WIDERSPRUCH = re.compile(r"^\s*⚠\s*Prüfen:\s*([A-Z]+):\s*Befundtext\s*„(.+?)“\s*widerspricht\s+IB\s*Lab", re.I)


@dataclass
class IblFund:
    modul: str
    grade: dict = field(default_factory=dict)      # KOALA: Seite („rechts“/„links“/"" = ohne Seite) → K&L-Grad
    satz: str = ""                                 # Ergebnissatz (Vorrang-Satz der VM wörtlich bzw. RBfracture)
    unklar: str = ""                               # IB Lab pathologisch, aber Seite/Grad unklar → nur Hinweis
    quelle: List[str] = field(default_factory=list)   # Abgleich-Zeilen, die dieser Vorschlag ersetzt


def _kl_aus(texte):
    """Texte (IB-Lab-Baustein, Senf-Abgleich) → {seite: K&L-Grad} (höchster je Seite; "" = ohne Seite)."""
    out = {}

    def setzen(s, g):
        s = _SEITE_KURZ.get((s or "").lower().rstrip("."), "")
        s = "" if s == "beidseits" else s              # „KL 3 bds.“ = höchster Grad beider Seiten, nie je Seite
        out[s] = max(out.get(s, 0), int(g))

    for t in texte or []:
        for satz in re.split(r"(?<=[.;])\s+", " ".join(str(t or "").split())):
            seite_satz = {m.lower() for m in _SEITE_SATZ.findall(satz)}
            for m in _KL_LANG.finditer(satz):
                setzen(m.group(1) or (next(iter(seite_satz)) if len(seite_satz) == 1 else ""), m.group(2))
            for m in _KL_KURZ.finditer(satz):
                setzen(m.group(2) or (next(iter(seite_satz)) if len(seite_satz) == 1 else ""), m.group(1))
    return out


def _vorrang_feld(d):
    """„IB Lab: KOALA …“-Sätze der VM (Vorrang IB Lab vor Senf: zeilen_feld bzw. eintraege[a_…].vorrang.feld)."""
    out = []
    if not isinstance(d, dict):
        return out
    quellen = [d.get("zeilen_feld") or []] + [((e.get("vorrang") or {}).get("feld") or []) for e in d.get("eintraege") or []
                                              if isinstance(e, dict) and isinstance(e.get("vorrang"), dict)]
    for q in quellen:
        for z in q:
            z = _RH_VORN.sub("", " ".join(str(z).split()), count=1)
            if _VORRANG_SATZ.match(z) and z not in out:
                out.append(z)
    return out


_NIE = re.compile(r"(?!x)x")


def _kette_widerspruch_weg(report, titel):
    """IB-Lab-Vorschlag-Abschnitt: „⚠ Prüfen: HIPPO: Befundtext „…“ widerspricht IB Lab“ (Kette) → der genannte Normalsatz
    fällt weg (der Vorschlag folgt IB Lab), die Zeile geht als Info in die Hinweisleiste. → (Text, Infos)."""
    zeilen = report.split("\n")
    bl = next((b for b in _bf.bloecke(report) if (b["titel"] or "").strip() == (titel or "").strip()), None)
    if bl is None or not bl["befund"]:
        return report, []
    a, e = bl["befund"]
    infos, raus = [], []
    for i in range(a, e):
        m = _KETTE_WIDERSPRUCH.match(zeilen[i])
        if not m:
            continue
        satz = m.group(2).strip()
        treffer = False
        for j in range(a, e):
            if j != i and satz in zeilen[j]:
                zeilen[j] = " ".join(zeilen[j].replace(satz, " ").split())
                treffer = True
        if treffer:
            raus.append(i)
            infos.append(f"{m.group(1)}: „{satz}“ weggelassen – widerspricht IB Lab")
    for i in reversed(raus):
        del zeilen[i]
    return "\n".join(zeilen), infos


def _kette_auffaellig(report, titel, kette, normal_erg):
    """Hat die IB-Lab-Kette (FROG/HIPPO/LAMA/SQUIRREL/PANDA mit eigenem Baustein) in den Normaltext `titel` ein auffälliges
    Ergebnis gesetzt? (normale Werte wie „Regelrechte Beinachse …“ und der Schlusssatz zählen nicht)"""
    import ibl_bausteine as _ib
    bl = next((b for b in _bf.bloecke(report) if (b["titel"] or "").strip() == (titel or "").strip()), None)
    if bl is None or not bl["ergebnis"] or not kette:
        return False
    normal_n = {br.vorlage_normalisieren(re.sub(r"^\s*\d+\.\s*", "", z)) for z in normal_erg or [] if z.strip()}
    kette_n = [" ".join(str(k).split()) for k in kette if str(k).strip()]
    zeilen = report.split("\n")
    for z in zeilen[bl["ergebnis"][0]:bl["ergebnis"][1]]:
        s = re.sub(r"^\s*\d+\.\s*", "", z).strip()
        if not s or s.lower().startswith("anmerkung") or br.vorlage_normalisieren(s) in normal_n:
            continue
        if not any(k and (k in s or s in k) for k in kette_n):
            continue
        if _ib.ist_schluss(s) or _ib._NORMAL.search(s.lower()):
            continue
        return True
    return False


def ibl_funde(l, block, st, senf, ibl_roh, module_da, unters):
    """IB-Lab-Befunde (auffällig) für die CAS-Untersuchung l → [IblFund]. Quellen: rohe IB-Lab-Bausteine der Brücke
    (KOALA – ibl_bausteine.aus_liste lässt KOALA seit Punkt 61 weg), Senf-Abgleich der VM (Zusatz „IB Lab: KL 2“, Vorrang-
    Satz „IB Lab: KOALA …“, „⚠ Prüfen: RBfracture meldet Fraktur …“). Module mit eigenem Baustein (module_da) setzt die
    IB-Lab-Kette selbst ein → hier nicht."""
    kurz = [x.kurz for x in unters if x.kurz]
    eigen = (l.kurz or "")

    def gehoert(z):
        return _senf.modul_kuerzel(z, kurz) == eigen

    zusatz = [z for b in (st.bloecke if st is not None else []) for z in b.zusatz if not _SENF_ZU.match(z)]
    pruef = [z for b in (st.bloecke if st is not None else []) for z in b.pruef]
    feld = _vorrang_feld(senf)
    out = []
    # KOALA (Knie a.p., nicht neben Ganzbein/Prothese – wie die Weiche)
    if "knie" in (l.regionen or set()) and _knie_frontal(l, " ".join([l.label or "", l.vorlage or ""]).lower()):
        texte, quelle = [], []
        for d in ibl_roh or []:
            if isinstance(d, dict) and str(d.get("modul") or "").lower() == "koala":
                texte += [str(x) for x in (d.get("befundteil") or []) + (d.get("ergebnis") or [])]
                if any(_UNKLAR.search(str(h)) for h in d.get("hinweise") or []):
                    return [IblFund("koala", unklar="IB Lab KOALA: Seite/Grad unklar")]
        abgl_feld = [z for z in feld if re.search(r"\bKOALA\b", z) and gehoert(z)]
        abgl_zus = [z for z in zusatz if re.search(r"\bKOALA\b|\bKL\s*\d", z) and gehoert(z)]
        quelle = abgl_feld + abgl_zus
        unklar = [z for z in pruef + zusatz if re.search(r"KOALA|\bKL\s", z) and _UNKLAR.search(z)]
        if unklar:
            return [IblFund("koala", unklar=re.sub(r"^\s*⚠\s*(?:Prüfen:\s*)?", "", unklar[0]), quelle=unklar + quelle)]
        # Vorrang: Baustein (je Seite) > Vorrang-Satz der VM (Abholer-Wortlaut) > Kurzform „IB Lab: KL 2 re.“
        g = _kl_aus(texte) or _kl_aus(abgl_feld) or _kl_aus(abgl_zus)
        s = l.seite if l.seite in ("rechts", "links", "beidseits") else ""
        if s in ("rechts", "links"):
            g = {s: g[s]} if s in g else ({s: g[""]} if "" in g and not ({"rechts", "links"} & set(g)) else {})
        elif s == "beidseits":
            if "" in g and not ({"rechts", "links"} & set(g)):
                g = {}                                   # beide Knie, Grad ohne Seite → nie raten
            g = {k: v for k, v in g.items() if k in ("rechts", "links")}
        else:
            g = {"": max(g.values())} if g and len(set(g.values())) == 1 else {}
        if any(v >= 2 for v in g.values()):              # VM/Register: KL ≥ 2 auffällig, KL 0/1 Normaltext
            out.append(IblFund("koala", grade={k: v for k, v in g.items()}, quelle=quelle))
    # Module ohne eigenen Baustein: Vorrang-Satz der VM wörtlich als Ergebnis
    for z in feld:
        m = _VORRANG_SATZ.match(z)
        mod = m.group(1).lower()
        if mod == "koala" or mod in module_da or not gehoert(z):
            continue
        satz = _KLAMMER_SENF.sub("", m.group(2)).strip()
        satz = re.sub(r"\s*[–-]\s*bitte\s+(?:am\s+Bild\s+)?prüfen\.?", "", satz).strip()
        if satz:
            out.append(IblFund(mod, satz=satz if satz.endswith(".") else satz + ".",
                               quelle=[z] + [x for x in zusatz if _senf.modul_kuerzel(x, kurz) == eigen
                                             and re.search(rf"\b{mod}\b", x, re.I)]))
    # RBfracture positiv (VM: „⚠ Prüfen: RBfracture meldet Fraktur <Region>“) – nur im Block dieser Untersuchung
    for z in (block.pruef if block is not None else []):
        m = _RBF.search(z)
        if m:
            wo = m.group(1).strip(" .")
            out.append(IblFund("rbfracture", satz=f"Verdacht auf Fraktur{(' im Bereich ' + wo) if wo else ''}.", quelle=[z]))
    return out


def _kl_text(g, seite_titel):
    """KOALA-Grade → (Befundsätze K&L-Tabelle, Ergebniszeilen „Geringgradige Gonarthrose rechts (Arthrose Grad 2 …).“)."""
    teile = sorted(((s, v) for s, v in g.items() if v >= 2), key=lambda x: {"rechts": 0, "links": 1}.get(x[0], 2))
    if not teile:
        return [], []
    tab = br.KL_TABELLE
    if len(teile) == 2 and teile[0][1] == teile[1][1]:
        v = teile[0][1]
        return ([f"Beidseits {tab[v][0].lower()}{tab[v][1:]}"],
                [f"{br.KL_ADJEKTIV[v]} Gonarthrose beidseits {br.kl_klammer(v)}."])
    bef, erg = [], []
    for s, v in teile:
        s_txt = s or seite_titel
        if len(teile) == 1:
            bef.append(tab[v])
        else:
            bef.append(f"{s.capitalize()} {tab[v][0].lower()}{tab[v][1:]}")
        erg.append(f"{br.KL_ADJEKTIV[v]} Gonarthrose{(' ' + s_txt) if s_txt else ''} {br.kl_klammer(v)}.")
    return bef, erg


def fund_text(f, seite_titel=""):
    """IblFund → (Befundsätze, Ergebniszeilen)."""
    if f.modul == "koala":
        return _kl_text(f.grade, seite_titel)
    if f.modul == "rbfracture":
        return [f.satz], [f.satz]
    return [], [f.satz]


def _satz_teile(zeile):
    return [zeile[a:e].strip() for a, e in br.saetze_mit_lage(zeile) if zeile[a:e].strip()] or [zeile.strip()]


def ibl_einbauen(report, titel, funde, normal_erg=(), mit_senf=False):
    """Vorschlag in den Abschnitt `titel` des fertigen Texts (nach der IB-Lab-Kette): mit_senf=False (Normaltext) →
    Widerspruch-Normalsätze im Befund weg, Beschreibung an ihre Stelle (sonst ans Ende), Normal-Ergebnis → IB-Lab-Ergebnis;
    mit_senf=True (auffälliger Senf bleibt) → Beschreibung ans Ende des Befunds, Ergebnis dazu. → (Text, neue Zeilen)."""
    zeilen = report.split("\n")
    bl = next((b for b in _bf.bloecke(report) if (b["titel"] or "").strip() == titel.strip()), None)
    if bl is None or not funde:
        return report, []
    seite_titel = next(iter({m.lower() for m in _SEITE_SATZ.findall(titel)}), "")
    bef_neu, erg_neu = [], []
    for f in funde:
        b, e = fund_text(f, seite_titel if seite_titel in ("rechts", "links") else "")
        bef_neu += [x for x in b if x not in bef_neu]
        erg_neu += [x for x in e if x not in erg_neu]
    if not (bef_neu or erg_neu):
        return report, []
    neu_zeilen = []
    # Ergebnis zuerst (Zeilennummern des Befunds davor bleiben gültig)
    normal_n = {br.vorlage_normalisieren(re.sub(r"^\s*\d+\.\s*", "", z)) for z in normal_erg if z.strip()}
    if bl["ergebnis"] and any(zeilen[i].strip() for i in range(*bl["ergebnis"])):
        a, e = bl["ergebnis"]
        inhalt = [i for i in range(a, e) if zeilen[i].strip()]
        weg = [] if mit_senf else [i for i in inhalt if br.vorlage_normalisieren(re.sub(r"^\s*\d+\.\s*", "", zeilen[i]))
                                   in normal_n]
        bleiben = [re.sub(r"^\s*\d+\.\s*", "", zeilen[i]) for i in inhalt if i not in weg]
        anm = [z for z in bleiben if z.strip().lower().startswith("anmerkung")]
        bleiben = [z for z in bleiben if z not in anm]
        neu = (bleiben + erg_neu) if mit_senf else (erg_neu + bleiben)
        if anm:
            neu += [""] + anm
        zeilen[inhalt[0]:inhalt[-1] + 1] = neu
        neu_zeilen += erg_neu
    elif erg_neu and bl["ergebnis"]:
        zeilen[bl["ergebnis"][0]:bl["ergebnis"][0]] = erg_neu
        neu_zeilen += erg_neu
    elif erg_neu:
        ende = bl["ende"]
        while ende > bl["start"] and not zeilen[ende - 1].strip():
            ende -= 1
        zeilen[ende:ende] = ["", "## Ergebnis"] + erg_neu
        neu_zeilen += erg_neu
    if bl["befund"] and (bef_neu or not mit_senf):
        a, e = bl["befund"]
        inhalt = [i for i in range(a, e) if zeilen[i].strip() and not zeilen[i].strip().startswith("⚠")]
        stelle = None
        if not mit_senf:
            befunde = []
            for t in erg_neu:
                befunde += br.widerspruch_befunde(t)
            thema = [_IBL_THEMA_NORMAL[f.modul] for f in funde if f.modul in _IBL_THEMA_NORMAL
                     and _IBL_THEMA_NORMAL[f.modul].search(f.satz or "")]       # nur Normalsätze zum selben Thema
            for i in inhalt:
                z = zeilen[i]
                weg = {(x, y) for x, y, _ids in (br.widerspruch_saetze(z, befunde) if befunde else [])}
                weg |= {(x, y) for x, y in br.saetze_mit_lage(z) if any(rx.search(z[x:y]) for rx in thema)
                        and _NORMALSATZ.search(z[x:y])}
                if not weg:
                    continue
                saetze, ein = [], None
                for x, y in br.saetze_mit_lage(z):
                    if (x, y) in weg:
                        ein = len(saetze)               # Beschreibung an die Stelle des letzten Widerspruch-Satzes
                        continue
                    if z[x:y].strip():
                        saetze.append(z[x:y].strip())
                zeilen[i] = " ".join(saetze)
                stelle = (i, saetze, ein)
        if stelle is None and inhalt and bef_neu:
            j = inhalt[-1]
            stelle = (j, [zeilen[j].strip()], 1)
        if stelle is not None and bef_neu:
            i, saetze, ein = stelle
            saetze = saetze[:ein] + bef_neu + saetze[ein:]
            zeilen[i] = " ".join(x for x in saetze if x)
            neu_zeilen.append(zeilen[i])
    elif bef_neu:
        k = bl["titel_zeile"] if bl["titel_zeile"] is not None else bl["start"]
        zeilen[k + 1:k + 1] = ["", "## Befund"] + bef_neu
        neu_zeilen += bef_neu
    return br.ergebnis_nummerieren("\n".join(zeilen)), neu_zeilen


def senf_zeilen_im_text(text, titel, ibl_zeilen=()):
    """Zeilen der Abschnitte `titel` (Senf-Vorschlag), die aus dem Senf stammen: Befund-/Ergebniszeilen ohne Überschriften,
    ⚠-Zeilen, IB-Lab-Sätze und „Anmerkung:“ → für die Farbe im Feld (nur Anzeige)."""
    titel = {t.strip() for t in titel if t}
    ibl = {" ".join(str(z).split()) for z in ibl_zeilen or [] if str(z).strip()}
    zeilen, out = (text or "").split("\n"), []
    for bl in _bf.bloecke(text or ""):
        if (bl["titel"] or "").strip() not in titel:
            continue
        for teil in ("befund", "ergebnis"):
            if not bl[teil]:
                continue
            a, e = bl[teil]
            for z in zeilen[a:e]:
                s = z.strip()
                if (not s or s.startswith(("⚠", "#")) or s.lower().startswith("anmerkung:")
                        or any(x and x in s for x in ibl) or s in out):
                    continue
                out.append(s)
    return out


def vorschlag(*args, **kwargs):
    """senf-rahmen-ohne-wort-n1 (Peter 17.12.2026): der Vorschlag (Feld, Hinweis-/Fußleiste, Farbzeilen) enthält nie das
    Wort „Senf“ – auch nicht aus Texten der VM. Sonst wie _vorschlag_roh."""
    bild = kwargs.pop("bild", None)      # seite-aus-plaza-bild-n1: Senf-Ablage im Rohzustand (None = senf)
    bild_kz = kwargs.pop("kuerzel", None)   # Kürzel nur für die Seiten-Regel (EXE: Kontext ohne Auftrag)
    v = _vorschlag_roh(*args, **kwargs)
    # kaiscribe-nervensono-n1 (Georg 17.12.2026): Blockade-Gerüst nie mit „Unauffälliger Befund.“ (Regel 3ae, Foto 16.12.)
    leist = args[0] if args else kwargs.get("leistungen")
    templ = args[1] if len(args) > 1 else kwargs.get("templates")
    kz = getattr(kwargs.get("ctx"), "kuerzel", None)
    if v.text and _ns.an(kz) and leist and any((l if isinstance(l, dict) else vars(l)).get("vorlage") == _ns.BLOCKADE
                                           for l in leist):
        cas = cv.CasHinweis(leist, templ or {})
        if _ns.aktiv(cas, kz):
            v.text = _ns.geruest_anpassen(v.text, cas)
    w = _senf.ohne_senf_wort
    v.text = w(v.text) or ""
    # kaiscribe-normalsatz-endgueltig-n1 (Georg 20.12.2026): Normalsatz-Abgleich auch auf den Vorschlag beim Öffnen
    # (Senf/IB Lab/Vorbefund-Diagnose → Normalsatz derselben Struktur/Seite raus; Mammographie unberührt)
    v.text, ns_h = _ng.normalsatz_abgleich(v.text, kz)
    v.hinweise = list(v.hinweise) + [h for h in ns_h if h not in v.hinweise]
    # kaiscribe-seite-aus-plaza-bild-n1, Stufe „bild“: seitenlose Leistung → Seite aus dem Plaza-Marker; Widerspruch → rot
    v.text, seite_da = _sr.vorschlag_anpassen(v.text, bild_kz or kz, bild if isinstance(bild, dict) else kwargs.get("senf"), leist)
    for t in seite_da:
        v.hinweise = [h for h in v.hinweise if h != _ng.SEITE_FEHLT.format(name=t)]
    # kaiscribe-rho-immer-automatisch-n1 (Georg 31.12.2026): Rho-Schlussbefund steht schon im Vorschlag
    v.text = _ra.einsetzen(v.text, _ra.score_fuer(kwargs.get("senf"), getattr(kwargs.get("ctx"), "cas", None)))
    v.hinweise = [w(h) for h in v.hinweise]
    v.senf_hinweise = [w(h) for h in v.senf_hinweise]
    v.senf_zeilen = [w(z) for z in v.senf_zeilen]
    v.senf_texte = [w(z) for z in v.senf_texte]
    return v


def _vorschlag_roh(leistungen, templates, senf=None, ctx=None, ibl_bausteine=None, funktion_ein=True,
                   senf_im_befund=None, senf_vorschlag=None, ibl_roh=None, ibl_vorschlag=None):
    """Befundvorschlag beim Öffnen (Kompakt). leistungen = CAS-Leistungen (dicts der Brücke), senf = Senf-Ablage (dict,
    nur „fertig“ zählt), ctx = pipeline.Kontext mit cas/ibl (llm wird gesperrt), ibl_bausteine = Bausteine (für die
    Zuordnung der Prüfzeilen). funktion_ein = Grund + Funktionsaufnahmen derselben CAS-Leistung als EIN Abschnitt
    (Kompakt; das Gerüst von rg bleibt bei zwei Abschnitten wie nach dem Diktat), senf_im_befund = None → SENF_IM_BEFUND,
    senf_vorschlag = None → SENF_VORSCHLAG (auffälliger Senf = Befund-Vorschlag des Abschnitts, wie im SM-Fenster).
    ibl_roh = IB-Lab-Bausteine wie von der Brücke (dicts, auch KOALA), ibl_vorschlag = None → IBL_VORSCHLAG (auffälliges IB
    Lab = Vorschlag wie auffälliger Senf, kaiscribe-kompakt-ibl-auffaellig-n1).
    → Vorschlag (text "" = nichts zu zeigen)."""
    templates = templates or {}
    unters = _untersuchungen(leistungen, templates)
    # kaiscribe-nervensono-n1 (Georg 17.12.2026, §15): allgemeine Nervensono (usnerv/hnus/usnervkoch) öffnet GANZ leer –
    # Titel/Normaltext/Ergebnis entstehen erst je diktiertem Nerv (nervensono.py); Blockade (usnervbl) wie bisher
    unters = [l for l in unters if not _ns.leer_beim_oeffnen(l, getattr(ctx, "kuerzel", None))]
    st = senf_stand(senf, leistungen) if senf is not None else None
    tm = _senf.senf_titel(_senf._faelle(senf)) if isinstance(senf, dict) else {}
    v = Vorschlag(senf_v=st.v if st is not None else None)
    teile, herkunft = [], []
    benutzt = set()
    titel_tausch = []                                   # (Titel für die IB-Lab-Zuordnung, Senf-Titel) – am Ende getauscht
    ohne_ergebnis = []                                  # n3 (RH57): Senf-Abschnitte ohne Ergebnis-Zeile (Titel intern)
    ibl_da = bool(ibl_bausteine)
    vergleich = list(st.vergleich) if st is not None else []
    paare = _funktion_paare(unters) if funktion_ein else {}     # lws-becken-n1: Grund + Funktion = EIN Abschnitt
    zweite = {id(x) for x in paare.values()}
    unters = [l for l in unters if id(l) not in zweite]
    senf_text = SENF_IM_BEFUND if senf_im_befund is None else senf_im_befund
    senf_vs = SENF_VORSCHLAG if senf_vorschlag is None else senf_vorschlag
    senf_abschnitte = []                                # senf-vorschlag-wie-sm-n1: (interner Titel, Senf-Titel)
    if st is not None:                                 # n3 (RH57): Kombi-Block je CAS-Untersuchung aufteilen
        st.bloecke = _bloecke_aufteilen(st.bloecke, unters, leistungen, tm, templates)
    ibl_vs = IBL_VORSCHLAG if ibl_vorschlag is None else ibl_vorschlag
    module_da = {getattr(b, "modul", "") for b in ibl_bausteine or []}
    ibl_aktionen = []                                   # ibl-auffaellig-n1: (interner Titel, Funde, Normal-Ergebnis, mit Senf)
    ibl_normal = []                                     # … Abschnitte mit Normaltext (IB-Lab-Kette kann auffällig einsetzen)
    verbraucht = set()                                  # Abgleich-Zeilen, die ein IB-Lab-Vorschlag ersetzt
    ibl_info = []                                       # IB-Lab-Abgleich für die Hinweisleiste (nie ins Befundfeld)
    uebernommen = []                                    # (Kopf, Titel) – EINE „bitte prüfen“-Zeile am Ende

    def ibl_pruef_weg(zeilen):
        """ibl-auffaellig-n1: Abgleich-⚠, die ein IB-Lab-Vorschlag ersetzt (RBfracture, KOALA unklar → Hinweisleiste),
        nie ins Befundfeld. Echte Widersprüche Senf ↔ IB Lab („⚠ Prüfen: Senf Pes planus – FROG …“) bleiben rote
        Prüfzeilen (halten „Übernehmen“ an, Register kp-senf-nie-im-befund)."""
        return [z for z in zeilen if not (ibl_vs and z in verbraucht)]

    def senf_block_fuer(l):
        if st is None:
            return None
        for i, b in enumerate(st.bloecke):
            if i not in benutzt and _passt(b, l, leistungen, tm):
                return i, b
        return None

    mammo_l = [l for l in unters if _ng.ist_mammo(l)]
    for l in unters:
        if l in mammo_l:                                # n1 (RH 60): alle Mammo-/Mamma-Sono-Leistungen = EIN Abschnitt
            if l is mammo_l[0]:
                t, h = _mammo_teil(mammo_l, st, templates, leistungen, tm, vergleich, ibl_da, benutzt)
                if t:
                    vergleich = []
                    teile.append(t)
                    herkunft += h
            continue
        treffer = senf_block_fuer(l)
        if senf_text and treffer is not None and treffer[1].inhalt:      # alter Weg (KOMPAKT_SENF = befund)
            i, b = treffer
            benutzt.add(i)
            intern = funktion_titel(l, templates) if id(l) in paare else (
                _titel(normal_teil(l, templates)) or (templates.get(l.vorlage) or {}).get("display_name") or l.label)
            titel = b.name or intern
            if titel != intern:
                titel_tausch.append((intern, titel))
            t, h = _senf_teil(b, intern, vergleich, st.vorbefund_datum, ibl_da)
            vergleich = []
            teile.append(t)
            herkunft += h
            if not b.ergebnis:
                ohne_ergebnis.append(intern)
            continue
        if (senf_vs and treffer is not None and senf_auffaellig(treffer[1], st)
                and (treffer[1].befund or treffer[1].neben or treffer[1].ergebnis)):
            # senf-vorschlag-wie-sm-n1: auffälliger Senf = Vorschlag dieses Abschnitts (wie im SpeechMagic-Fenster)
            i, b = treffer
            benutzt.add(i)
            intern = funktion_titel(l, templates) if id(l) in paare else (
                _titel(normal_teil(l, templates)) or (templates.get(l.vorlage) or {}).get("display_name") or l.label)
            titel = b.name or intern
            if titel != intern:
                titel_tausch.append((intern, titel))
            funde = ibl_funde(l, b, st, senf, ibl_roh, module_da, unters) if ibl_vs else []
            senf_satz = " ".join(b.befund + b.neben + b.ergebnis)
            for f in funde:
                verbraucht.update(f.quelle)
                if f.unklar:
                    ibl_info.append(f.unklar)
            funde = [f for f in funde if not f.unklar and not _IBL_THEMA.get(f.modul, _NIE).search(senf_satz)]
            sb = _senf_vorschlag_block(b)
            sb.pruef = ibl_pruef_weg(sb.pruef)
            t, h = _senf_teil(sb, intern, [], st.vorbefund_datum, ibl_da)
            teile.append(t)
            herkunft += h
            senf_abschnitte.append((intern, titel))
            if funde:                                   # ibl-auffaellig-n1: Senf + IB Lab gemischt, keine Doppelung
                ibl_aktionen.append((intern, funde, [], True))
                uebernommen.append((SENF_IBL_UEBERNOMMEN, titel))
            else:
                uebernommen.append((SENF_UEBERNOMMEN, titel))
            v.senf_hinweise += [f"Vorschlag {z}" for z in vergleich if z] + list(b.vara)
            v.senf_texte += [x for x in [senf_hinweis(b, titel, vergleich)] + list(b.vara) if x]
            vergleich = []
            if not _hat_ergebnis(b):
                ohne_ergebnis.append(intern)
            continue
        n = funktion_normal(l, paare[id(l)], templates) if id(l) in paare else normal_teil(l, templates)
        if not n:
            continue
        funde = ibl_funde(l, treffer[1] if treffer else None, st, senf, ibl_roh, module_da, unters) if ibl_vs else []
        for f in funde:
            verbraucht.update(f.quelle)
            if f.unklar:
                ibl_info.append(f.unklar)
        funde = [f for f in funde if not f.unklar]
        m_nt = _NT.match(n.strip())
        normal_erg = (m_nt.group("ergebnis") or "").strip().split("\n") if m_nt else []
        titel_n = _titel(n)
        if funde:                                     # ibl-auffaellig-n1: auffälliges IB Lab = Vorschlag dieses Abschnitts
            ibl_aktionen.append((titel_n, funde, normal_erg, False))
        elif ibl_vs:
            ibl_normal.append((titel_n, normal_erg, treffer[1].name if treffer is not None else ""))
        if treffer is not None:                       # Senf: „unauffällig“ → Normalgerüst, Titel wie der Senf
            i, b = treffer
            benutzt.add(i)
            if b.name and b.name != _titel(n):
                titel_tausch.append((_titel(n), b.name))
            if funde:
                uebernommen.append((IBL_UEBERNOMMEN, b.name or titel_n))
            extra = [z if z.startswith("⚠") else z for z in b.vara] + \
                    [z if z.startswith("⚠") else PRUEF + z for z in ibl_pruef_weg(b.pruef)]
            if b.inhalt:                              # lws-becken-n1: Senf-Text nie in den Befund → Hinweisleiste
                h = senf_hinweis(b, b.name or _titel(n), vergleich)
                vergleich = []
                if h:
                    v.senf_hinweise.append(h)
                    v.senf_texte.append(h)
                if senf_auffaellig(b, st):
                    extra.append(PRUEF + SENF_AUFFAELLIG)
            if extra:
                n = _pruef_einsetzen(n, {None: extra})
                herkunft += [(z, "vara" if z in b.vara else "pruefen") for z in extra]
        elif funde:
            uebernommen.append((IBL_UEBERNOMMEN, titel_n))
        teile.append(n)
        herkunft += [(z, "geruest") for z in n.split("\n") if z.strip() and not z.startswith("## ")
                     and not any(z == h for h, _q in herkunft)]
    if st is not None:                                 # Senf-Blöcke ohne passende CAS-Leistung: hinten, in Senf-Reihenfolge
        for i, b in enumerate(st.bloecke):
            if i in benutzt or not (b.inhalt or b.pruef or b.vara):
                continue
            name = b.name
            mammo = bool(b.vorbefund or b.vara or re.fullmatch(r"\s*mammo\w*\s*", name or "", re.I))
            if not senf_text and not mammo:           # lws-becken-n1: kein eigener Senf-Abschnitt → Hinweisleiste
                h = senf_hinweis(b, name)
                v.senf_hinweise += [x for x in [h] + [re.sub(r"^\s*⚠\s*(?:Prüfen:\s*)?", "", z) for z in b.pruef] if x]
                v.senf_texte += [x for x in [h] + [re.sub(r"^\s*⚠\s*(?:Prüfen:\s*)?", "", z) for z in b.pruef] if x]
                continue
            if b.vorbefund or re.fullmatch(r"\s*mammo\w*\s*", name or "", re.I):
                vt = vorbefund_titel(b.vorbefund)                     # n1: CAS-Leistungen fehlen noch – nie „Mammo“
                name = vt if _VB_TITELWORT.search(vt or "") else "Mammographie"
            t, h = _senf_teil(b, name, vergleich, st.vorbefund_datum, ibl_da)
            vergleich = []
            teile.append(t)
            herkunft += h
    report = "\n\n".join(t for t in teile if t.strip()).strip()
    if not report:
        return _nachbefund(v, leistungen, ctx)
    # Zusatz-Zeilen des Abgleichs („IB Lab: …“, „Rho: …“) ohne eigenen Baustein → Prüfzeile; mit Baustein setzt die
    # IB-Lab-Kette selbst den Regel-Register-Wortlaut ein (nie doppelt)
    if st is not None:
        offen = {}
        for b in st.bloecke:
            for z in b.zusatz:
                m = next((m for m, rx in _senf._MODUL_ZEILE if rx.search(z)), None)
                if m and m in module_da:
                    continue
                neu_weg = ibl_vs and not senf_text     # alter Weg (KOMPAKT_SENF = befund) bleibt wie er war
                if neu_weg and (_SENF_ZU.match(z) or z in verbraucht):   # ibl-auffaellig-n1: nie „(Senf zu …)“
                    continue
                if neu_weg and _IBL_ABGLEICH.search(z):  # IB-Lab-Abgleich ohne Vorschlag → Hinweisleiste, nie ins Feld
                    if z not in ibl_info:
                        ibl_info.append(z)
                    continue
                s = PRUEF + z
                offen.setdefault(b.name or None, []).append(s)
                herkunft.append((s, "pruefen"))
        report = _pruef_einsetzen(report, offen)
    if ctx is not None:
        ohne, weg = _pruef_heraus(report)
        erg = nachbearbeiten(ohne, ctx)
        report = _pruef_zurueck(erg.report or ohne, weg)
        v.ibl = erg.ibl
        if erg.ibl is not None:
            herkunft += [(z, "ibl") for z in erg.ibl.zeilen]
            je = {}
            for h in erg.ibl.hinweise:
                if _WIDERSPRUCH.search(h):
                    m = _hinweis_modul(h, ibl_bausteine)
                    titel = erg.ibl.zuordnung.get(m) if m else None
                    s = PRUEF + re.sub(r"^\s*⚠\s*", "", h).replace(" – bitte prüfen", "").replace(", bitte prüfen", "")
                    if s not in report:
                        je.setdefault(titel, []).append(s)
                        herkunft.append((s, "pruefen"))
                else:
                    v.hinweise.append(h)
            report = _pruef_einsetzen(report, je)
        v.hinweise += [h for h in (erg.cas_hinweise or []) if h not in v.hinweise]
    ibl_titel = []                                    # ibl-auffaellig-n1: Abschnitte mit IB-Lab-Vorschlag (Farbe)
    ibl_zeilen = []
    for titel_i, funde, normal_erg, mit_senf in ibl_aktionen:
        report, neu = ibl_einbauen(report, titel_i, funde, normal_erg, mit_senf)
        if neu:
            ibl_titel.append(titel_i)
            ibl_zeilen += neu
            herkunft += [(z, "ibl") for z in neu]
    kette = getattr(v.ibl, "zeilen", None) or []
    for titel_i, normal_erg, senf_name in ibl_normal:  # IB-Lab-Kette hat Auffälliges in einen Normaltext gesetzt
        if _kette_auffaellig(report, titel_i, kette, normal_erg):
            ibl_titel.append(titel_i)
            uebernommen.append((IBL_UEBERNOMMEN, senf_name or titel_i))
    for titel_i in ibl_titel:                         # Vorschlag folgt IB Lab: widersprechender Normalsatz raus, nie ⚠ im Feld
        report, weg = _kette_widerspruch_weg(report, titel_i)
        ibl_info += [x for x in weg if x not in ibl_info]
    if ohne_ergebnis:   # n3 (RH57 kp: Knie fehlte im Ergebnis): nie ein erfundenes Ergebnis – rote Prüfzeile am Abschnitt
        fehlt = {}
        for bl in _bf.bloecke(report):
            if bl["titel"] in ohne_ergebnis and bl["befund"] and not bl["ergebnis"]:
                s = PRUEF + SENF_OHNE_ERGEBNIS
                fehlt.setdefault(bl["titel"], []).append(s)
                herkunft.append((s, "pruefen"))
        report = _pruef_einsetzen(report, fehlt)
    zeilen = report.split("\n")                       # Senf-Titel (Peter übernimmt sie) erst nach der IB-Lab-Kette
    for intern, titel in titel_tausch:
        i = next((i for i, z in enumerate(zeilen) if z.strip() == f"## {intern}"), None)
        if i is not None and f"## {titel}" not in (z.strip() for z in zeilen):   # lws-becken-n1: nie zwei gleiche Titel
            zeilen[i] = f"## {titel}"
    report = befund_buendig("\n".join(zeilen))
    v.text = report.strip()
    if senf_abschnitte:
        v.senf_zeilen = senf_zeilen_im_text(v.text, [t for p in senf_abschnitte for t in p],
                                            getattr(v.ibl, "zeilen", None) or [])
    if ibl_titel:                                     # ibl-auffaellig-n1: ganzer IB-Lab-Vorschlag in Vorschlagsfarbe
        namen = set(ibl_titel) | {b for a, b in titel_tausch if a in ibl_titel}
        v.senf_zeilen += [z for z in senf_zeilen_im_text(v.text, namen) if z not in v.senf_zeilen]
    if uebernommen:                                   # höchstens EINE „bitte prüfen“-Zeile
        koepfe = {k for k, _t in uebernommen}
        kopf = (SENF_IBL_UEBERNOMMEN if SENF_IBL_UEBERNOMMEN in koepfe or len(koepfe) > 1 else next(iter(koepfe)))
        titel_l = list(dict.fromkeys(t for _k, t in uebernommen if t))
        v.senf_hinweise.insert(0, f"{kopf} ({'; '.join(titel_l)})" if titel_l else kopf)
    for z in ibl_info:                                # IB-Lab-Abgleich ohne Vorschlag: Info in der Hinweisleiste
        t = re.sub(r"\s*[–-]\s*bitte\s+(?:am\s+Bild\s+)?prüfen\.?$", "", z).strip()
        t = t if uebernommen else (t + " – bitte prüfen" if not any("bitte prüfen" in h for h in v.hinweise
                                                                     + v.senf_hinweise) else t)
        if t and t not in v.hinweise:
            v.hinweise.append(t)
    hin = _senf.ibl_hinweis(senf)                     # senf-ibl-bestaetigung-n1: „IB Lab unauffällig: …“ nur in der Leiste
    if hin:
        v.senf_hinweise.append(hin)
        if v.senf_texte:
            v.senf_texte.append(hin)
    v.vara = any(q == "vara" for _z, q in herkunft)
    v.herkunft = herkunft
    v.teile = len(teile)
    return _nachbefund(v, leistungen, ctx)


def _nachbefund(v, leistungen, ctx):
    """kaiscribe-nachbefund-n1 (Georg 17.12.2026): Abschnitte schon befundeter Untersuchungen (über Senf/IB Lab
    hereingekommen) fallen weg; Hinweisleiste „<Leistung> bereits befundet am …“ zuerst. Ohne Befundstand: v unverändert."""
    import nachbefund as nbf  # noqa: PLC0415
    st = nbf.stand_von(leistungen) or nbf.stand_von(getattr(ctx, "cas", None) if ctx is not None else None)
    if st is None:
        return v
    if v.text:
        v.text = "" if st.alle_befundet else nbf.abschnitte_filtern(v.text, st)   # alles befundet: kein Gerüst
    nh = st.hinweise()
    v.hinweise = nh + [h for h in v.hinweise if h not in nh]
    return v


def befund_buendig(text):
    """Leerzeilen im Befundteil weg (kompakt-handy-n1, Peter-Screenshot 05.12.2026: der IB-Lab-Satz stand als eigener
    Absatz zwischen Befund und Ergebnis) – der IB-Lab-Satz gehört in den Befund. Eine Leerzeile vor der nächsten
    Überschrift bleibt; Titel- und Ergebnisteil unverändert."""
    zeilen = (text or "").split("\n")
    out, im_befund = [], False
    for i, z in enumerate(zeilen):
        s = z.strip()
        if s.startswith("## "):
            im_befund = s[3:].strip().rstrip(":").lower() == "befund"
            out.append(z)
            continue
        if im_befund and not s:
            nxt = next((x.strip() for x in zeilen[i + 1:] if x.strip()), "")
            if nxt and not nxt.startswith("## "):
                continue
            if out and not out[-1].strip():
                continue
        out.append(z)
    return "\n".join(out)


def herkunft_text(v):
    """Protokoll ohne Befundinhalt: „Senf 5, Gerüst 3, IB Lab 2, Prüfen 1“."""
    namen = {"senf": "Senf", "geruest": "Gerüst", "ibl": "IB Lab", "pruefen": "Prüfen", "vara": "Vara",
             "vorbefund": "Vorbefund"}
    z = v.zaehlen()
    return ", ".join(f"{namen.get(k, k)} {n}" for k, n in sorted(z.items(), key=lambda x: -x[1])) or "leer"


# ───────────────────────────── Senf nach Peters Änderungen: nur Prüfzeilen ─────────────────────────────
def _norm(t):
    return br.vorlage_normalisieren(_PRUEF_WEG.sub("", str(t or "")))


_PRUEF_WEG = re.compile(r"^\s*⚠\s*Prüfen:\s*(?:(?:Senf|Vorschlag)\s*)?", re.I)


def _schon_da(satz, text_n, text):
    n = _norm(satz)
    return bool(n) and (n in text_n or _bf.inhalt_da(satz, text, 0.85))


def _auffaellig_key(b):
    return "senf-auffaellig|" + _norm(b.name or "")


def senf_auffaellig_schluessel(senf, leistungen=None):
    """lws-becken-n1: Schlüssel der „Senf auffällig“-Prüfzeilen, die der Vorschlag schon gesetzt hat (EXE: gesehen)."""
    st = senf_stand(senf, leistungen)
    return {_auffaellig_key(b) for b in (st.bloecke if st else []) if b.inhalt and senf_auffaellig(b, st)}


def senf_nachtrag(text, senf, leistungen=None, gesehen=None, nur_pruef=False):
    """Peter hat schon editiert/diktiert: sein Text bleibt Zeichen für Zeichen. Neue Senf-Punkte (Befund, Nebenbefund,
    Ergebnis, Prüf-/Vara-Zeilen), die noch nicht (sinngemäß) dastehen und noch nie nachgetragen wurden, kommen als
    „⚠ Prüfen: Senf …“-Zeilen ans Ende des Befundteils des passenden Abschnitts. nur_pruef (Standard der EXE seit
    lws-becken-n1, Senf nie im Befund): nur Abgleich-/Vara-Zeilen und je auffälligem Senf-Block einmal „⚠ Prüfen: Senf
    auffällig – Befund bitte diktieren“; der Senf-Text selbst geht in die Hinweisleiste. → (Einfügungen [(Zeilenindex,
    Zeile)] – Index im ORIGINALTEXT, vor dem eingefügt wird –, neue Schlüssel für gesehen)."""
    st = senf_stand(senf, leistungen)
    if st is None:
        return [], set()
    gesehen = set(gesehen or ())
    text = text or ""
    text_n = _norm(text)
    zeilen = text.split("\n")
    bl = [b for b in _bf.bloecke(text) if b["befund"] or b["ergebnis"]]
    neu_keys, je_pos = set(), {}

    def ziel_pos(name):
        ziel = None
        if name:
            nn = _norm(name)
            ziel = next((b for b in bl if _norm(b["titel"] or "") == nn), None)
            if ziel is None:
                reg = _bf._regionen(name)
                ziel = next((b for b in bl if reg and _bf._regionen(b["titel"] or "") & reg), None)
        ziel = ziel or (bl[0] if bl else None)
        if ziel is None:
            return len(zeilen)
        if ziel["befund"]:
            a, e = ziel["befund"]
            j = _bf._letzte_inhaltszeile(zeilen, a, e)
            return (j if j is not None else a - 1) + 1
        return ziel["ergebnis"][0] - 1

    for b in st.bloecke:
        punkte = [("", z) for z in b.befund] + [("Nebenbefund: ", z) for z in b.neben] + \
                 [("Ergebnis: ", z) for z in b.ergebnis] + [("", z) for z in b.vara] + [("", z) for z in b.pruef]
        if nur_pruef:          # lws-becken-n1: Senf-Sätze nie in den Text – nur Abgleich-/Vara-Zeilen + „Senf auffällig“
            punkte = [("", z) for z in b.vara] + [("", z) for z in b.pruef]
            k = _auffaellig_key(b)
            if b.inhalt and senf_auffaellig(b, st) and k not in gesehen and k not in neu_keys:
                neu_keys.add(k)
                je_pos.setdefault(ziel_pos(b.name), []).append(PRUEF + SENF_AUFFAELLIG)
        for vor, z in punkte:
            key = _norm(z)
            if not key or key in gesehen or key in neu_keys or _schon_da(z, text_n, text):
                continue
            neu_keys.add(key)
            zeile = z if z.startswith("⚠") else f"{PRUEF}Vorschlag {vor}{z}".replace("Vorschlag Nebenbefund",
                                                                                     "Vorschlag – Nebenbefund")
            je_pos.setdefault(ziel_pos(b.name), []).append(_senf.ohne_senf_wort(zeile))   # senf-rahmen-ohne-wort-n1
    einf = [(pos, z) for pos in sorted(je_pos) for z in je_pos[pos]]
    return einf, neu_keys


def senf_schluessel(senf, leistungen=None):
    """Alle Senf-Punkte einer Ablage (normalisiert) – was im Vorschlag schon steht bzw. schon gezeigt wurde."""
    st = senf_stand(senf, leistungen)
    if st is None:
        return set()
    return {_norm(z) for b in st.bloecke for z in b.befund + b.neben + b.ergebnis + b.vara + b.pruef if _norm(z)}


def einfuegungen_anwenden(text, einf):
    zeilen = (text or "").split("\n")
    for pos, z in sorted(einf, key=lambda x: x[0], reverse=True):
        zeilen[pos:pos] = [z]
    # gleiche Position: Reihenfolge wie geliefert
    return "\n".join(zeilen)


def pruefzeilen(text):
    """Zeilen „⚠ …“ im Befund (Übernehmen warnt, solange eine dasteht)."""
    return [z for z in (text or "").split("\n") if PRUEF_RX.match(z)]


# ───────────────────────────── Lämpchen ─────────────────────────────
_IBL_REGELN = (   # Weichen-Regeln (ris-mods weiche/regeln/module.toml, Stand 02.12.2026) – Röntgen, Region → Modul
    ("HIPPO", lambda l, t: bool(l.regionen & {"becken", "huefte"})),
    ("KOALA", lambda l, t: "knie" in l.regionen and _knie_frontal(l, t)),
    ("FROG", lambda l, t: "fuss" in l.regionen and not (re.search(r"zehe|calcaneus|kalkaneus|ferse", t)
                                                       and not re.search(r"fu(?:ß|ss)", t))),
    ("LAMA", lambda l, t: _ganzbein(l, t)),
    ("SQUIRREL", lambda l, t: l.vorlage in (cv.GWS_AP, cv.GWS_GESAMT) or bool(re.search(r"gesamte wirbels|ganz\w* (?:ws|wirbels)", t))),
)


# kp-lampe-ibl-n1 (Peter 09.12.2026, RH057): KOALA nur, wo die Weiche ihn wirklich schickt (ris-mods weiche/knie.py
# struktur + senden.knie_gruppenregel/PROTHESE_WORT): nur Knie a.p. – nie reine Patella-/Defilee-/Seit-Aufnahmen, nie Knie
# mit Prothese (ganze Studie), und nicht neben einer Ganzbein-Aufnahme im selben Auftrag (Bildzahl/Gruppenregel passt
# dort nicht sicher). KOALA bleibt trotzdem nur „vermutet“ (Modellschwelle, Metall) → hält das Lämpchen nie auf (ibl_zustand).
_KNIE_KUERZEL = {"kniel", "knier", "knie2", "kniepat", "kniepatl", "kniepatr", "kniepat2"}
_NUR_PATELLA = {"pa", "pa1", "pa2", "ptl", "ptr", "patdef", "patdef1", "patdef2"}
_PATELLA_ZUSATZ = re.compile(r"(?:mit\s+|\+\s*)?patella\w*\.?\s*(?:ax|tang|defil)\w*\.?|(?:axial|tangential)\w*\s+patella\w*", re.I)
_PROTHESE_WORT = re.compile(r"(?<![a-zäöüß])(k-?tep|knie-?tep|tep|tka|uka|hemi(-?tep|schlitten)?|schlitten\w*|"
                            r"\w*prothe(s|t)\w*|oberflächenersatz)(?![a-zäöüß])", re.I)


# Weiche regionen.toml [Ganzbein]: Kürzel uex/uex1/uex2/bld/bld1/bld2, Organprogramm ganzbein/beinachse/beinlänge
_GANZBEIN_KUERZEL = {"uex", "uex1", "uex2", "bld", "bld1", "bld2"}


def _ganzbein(l, t):
    return (str(l.kurz or "").strip().casefold() in _GANZBEIN_KUERZEL
            or bool(re.search(r"ganzbein|beinachse|beinl(?:ä|ae)nge", t)))


def _knie_frontal(l, t):
    kurz = str(l.kurz or "").strip().casefold()
    if kurz in _NUR_PATELLA:
        return False
    if kurz in _KNIE_KUERZEL:
        return True
    rest = _PATELLA_ZUSATZ.sub(" ", t)
    if not re.search(r"knie|gonarthr", rest):
        return False                                   # nur Patella
    if re.search(r"seitl|lateral|\blat\b|axial|tangential|defil", rest) and not re.search(
            r"ebene|a\.?\s?p\b|a\.\s?p\.|p\.\s?a\.|frontal|stehend|belast", rest):
        return False                                   # nur seitlich/axial
    return True


def ibl_erwartet(leistungen, templates, alter=None):
    """IB-Lab-Module, die für diese CAS-Leistungen nach den Weichen-Regeln kommen sollten (nur Röntgen). PANDA nur,
    wenn alle Kürzel „handl“ sind (Knochenalter-Auftrag); Rho nur ab 50 J. (Alter bekannt), LWS/BWS, ohne DEXA im Auftrag."""
    if not leistungen:
        return set()
    h = cv.CasHinweis(leistungen, templates or {})
    out = set()
    for l in h.alle:
        if (l.modalitaet or "Röntgen") != "Röntgen" or "mamma" in l.regionen:
            continue
        t = " ".join(str(x.get("text") or "") for x in leistungen if isinstance(x, dict)
                     and str(x.get("kurz") or "") == l.kurz).lower() + " " + (l.label or "").lower()
        for modul, regel in _IBL_REGELN:
            if regel(l, t):
                out.add(modul)
    if "KOALA" in out:
        alle_t = " ".join(f"{x.get('kurz') or ''} {x.get('text') or ''}" for x in leistungen if isinstance(x, dict))
        if "LAMA" in out or _PROTHESE_WORT.search(alle_t):
            out.discard("KOALA")
    kurz = [str(x.get("kurz") or "").strip().lower() for x in leistungen if isinstance(x, dict) and not x.get("ohne_vorlage")]
    if kurz and all(k == "handl" for k in kurz):
        out.add("PANDA")
    if alter is not None and alter >= 50 and not h.dexa and any(l.regionen & {"lws", "bws"} for l in h.alle):
        out.add("RHO")
    return out


def vara_erwartet(leistungen):
    """Mammographie (Röntgen) im Auftrag → Vara-Zeile erwartet (kommt über den Senf-Abgleich der VM)."""
    for x in leistungen or []:
        if not isinstance(x, dict) or x.get("ohne_vorlage"):
            continue
        t = f"{x.get('kurz') or ''} {x.get('text') or ''} {x.get('vorlage') or ''}".lower()
        if (re.search(r"mammogra|^mam|\bmam", t) and "sono" not in str(x.get("modalitaet") or "").lower()
                and not re.search(r"sonogra|ultraschall", t)):
            return True
    return False


def senf_hat_vara(d):
    if not isinstance(d, dict):
        return False
    zeilen = list(_senf._zeilen(d)) + list(_senf.abgleich_extras(d)[0])
    return any(re.match(r"^\s*(?:RH\s*\d*\s*·\s*)?Vara\s*:", z, re.I) for z in zeilen)


def ibl_zustand(erwartet, da, fertig, alt_s):
    """kp-lampe-ibl-n1 (Peter 09.12.2026, RH057): IB-Lab-Anteil des Lämpchens → (zustand, grund).
    erwartet = vermutete Module (ibl_erwartet), da = Module der vorliegenden Bausteine, fertig = alle vorliegenden
    (mit Inhalt) stehen im Befund, alt_s = Sekunden seit Auftragsbeginn.
    Liegen Bausteine vor und sind alle eingebaut → EINGEBAUT (grün); nicht gekommene, nur vermutete Module halten das
    Lämpchen nie auf gelb, sie stehen nur als Info im Text („KOALA nicht gekommen“). Gelb nur, solange gar kein Baustein
    da ist und einer erwartet wird (bis IBL_FRIST_S, danach rot) oder ein vorhandener noch nicht eingebaut ist."""
    erwartet = {str(m).upper() for m in erwartet or ()}
    da = {str(m).upper() for m in da or ()}
    if da:
        if not fertig:
            return DA, ""
        fehlt = sorted(erwartet - da)
        return EINGEBAUT, (", ".join(fehlt) + " nicht gekommen") if fehlt else ""
    if erwartet:
        if alt_s < IBL_FRIST_S:
            return WARTET, ""
        return FEHLER, "nach 10 min noch nichts"
    return NICHT, ""


def lampe(zustaende):
    """{quelle: zustand} → Farbe. grau: nichts zu erwarten · rot: ein erwartetes Ergebnis mit Fehler/Zeitüberschreitung ·
    gelb: etwas fehlt noch bzw. wird gerade eingebaut · grün: alles Erwartete liegt vor und ist eingebaut."""
    werte = [zustaende.get(q, NICHT) for q in QUELLEN]
    if all(w == NICHT for w in werte):
        return GRAU
    if any(w == FEHLER for w in werte):
        return ROT
    if any(w in (WARTET, DA) for w in werte):
        return GELB
    return GRUEN


def lampe_text(zustaende, zeiten=None, gruende=None):
    """Eine Zeile je Quelle: „Senf ✓ eingebaut 08:12 · IB Lab – nicht zuständig · Vara … wartet“."""
    zeiten, gruende = zeiten or {}, gruende or {}
    out = []
    for q in QUELLEN:
        z = zustaende.get(q, NICHT)
        n = NAMEN[q]
        if z == EINGEBAUT:
            out.append(f"{n} ✓ eingebaut" + (f" {zeiten[q]}" if zeiten.get(q) else "")
                       + (f" ({gruende[q]})" if gruende.get(q) else ""))
        elif z == DA:
            out.append(f"{n} ✓ liegt vor – wird eingebaut")
        elif z == WARTET:
            out.append(f"{n} … wartet")
        elif z == FEHLER:
            out.append(f"{n} ✗ kein Ergebnis" + (f" ({gruende[q]})" if gruende.get(q) else ""))
        else:
            out.append(f"{n} – nicht zuständig" + (f" ({gruende[q]})" if gruende.get(q) else ""))
    return " · ".join(out)


# ───────────────────────────── BI-RADS-/ACR-Leiste (nur Mammo) ─────────────────────────────
_ACR_RX = re.compile(r"\b(ACR)([\s:]*)([A-Da-d1-4])(?:(?<=[1-4])\3)?(?![\wäöü])")   # „ACR: 22“ = re/li gleich
_BIRADS_RX = re.compile(r"\b(BI[\s-]?RADS)([\s:]*)([0-6](?:\s?[a-c](?![\wäöü]))?)(?:(?<=\d)\3)?(?![\wäöü])", re.I)


_ACR_ZIFFER = {"1": "A", "2": "B", "3": "C", "4": "D"}


def werte_lesen(text):
    """Stehender ACR-/BI-RADS-Wert (für die hervorgehobene Taste der Leiste): letzte Stelle im letzten Ergebnis, sonst
    letzte Stelle im Text. → {"acr": "B", "birads": "2"} (fehlend = "")."""
    text = text or ""
    zeilen = text.split("\n")
    bl = [b for b in _bf.bloecke(text) if b["ergebnis"]]
    bereich = "\n".join(zeilen[bl[-1]["ergebnis"][0]:bl[-1]["ergebnis"][1]]) if bl else ""
    out = {}
    for art, rx in (("acr", _ACR_RX), ("birads", _BIRADS_RX)):
        t = rx.findall(bereich) or rx.findall(text)
        out[art] = t[-1][2].replace(" ", "").upper() if t else ""
    out["acr"] = _ACR_ZIFFER.get(out["acr"], out["acr"])   # n1 (RH 60): „ACR: 3“ (Hausform alter Briefe) = Taste C
    return out


def wert_setzen(text, art, wert):
    """Leiste „ACR A–D“ / „BI-RADS 0–6“: steht der Wert schon im Ergebnis (bzw. im Text), wird er ersetzt (alle Stellen
    im letzten Ergebnis, sonst die letzte Stelle im Text); sonst kommt „ACR B.“ / „BI-RADS 2.“ als eigene Zeile ans Ende
    des letzten Ergebnisses (ohne Ergebnis: ans Ende). → neuer Text."""
    rx = _ACR_RX if art == "acr" else _BIRADS_RX
    label = "ACR" if art == "acr" else "BI-RADS"
    text = text or ""
    zeilen = text.split("\n")
    bl = [b for b in _bf.bloecke(text) if b["ergebnis"]]
    bereich = bl[-1]["ergebnis"] if bl else None
    if bereich:
        a, e = bereich
        treffer = [i for i in range(a, min(e, len(zeilen))) if rx.search(zeilen[i])]
        if treffer:
            for i in treffer:
                zeilen[i] = rx.sub(lambda m: f"{m.group(1)}{m.group(2) or ' '}{wert}", zeilen[i])
            return "\n".join(zeilen)
        j = _bf._letzte_inhaltszeile(zeilen, a, e)
        pos = (j if j is not None else a - 1) + 1
        zeilen[pos:pos] = [f"{label} {wert}."]
        return br.ergebnis_nummerieren("\n".join(zeilen))
    alle = [i for i, z in enumerate(zeilen) if rx.search(z)]
    if alle:
        i = alle[-1]
        zeilen[i] = rx.sub(lambda m: f"{m.group(1)}{m.group(2) or ' '}{wert}", zeilen[i])
        return "\n".join(zeilen)
    return (text.rstrip() + "\n" if text.strip() else "") + f"{label} {wert}."


# ───────────────────────────── Gemeinsame Kette (kaiscribe-kp-evolution-kompakt-n1) ─────────────────────────────
# Peter 18.12.2026 (Antwort auf „… kp bleibt wie bisher“): „kp bitte auch an der kaiscribe evolution teilhaben lassen und
# damit den kompaktmodus verbessern“. Die Kompakt-OBERFLÄCHE bleibt (kleines Fenster, Vorschlag beim Öffnen ohne Modell,
# Lämpchen, Fußleiste); jedes Diktat danach rechnet DIESELBE Kette wie Nur Befund (nur_befund.fall_rendern über
# nb_sitzung.Sitzung): Regionswort-Zuordnung, Normalsatz ersetzen, Kopplung, Ergebnis je Untersuchung, Sprachbefehle,
# „Vorschlag N übernehmen“, „Unverändert zur Voruntersuchung“. Grundlage = der Vorschlag (Senf-/IB-Lab-Vorschlag, Mammo-
# Vorbefund, Prüfzeilen – Peters Entscheidungen bleiben), nicht das Normalgerüst. Schalter je Kürzel:
# nur_befund_regeln.json → kompakt_kette.kuerzel (kp an; [] = Rückweg auf Ergänzung + KI-Umbau).
_LEER_ZWISCHEN = re.compile(r"\n{3,}")


def kette_an(kuerzel):
    """Kompakt-Diktat über die gemeinsame Kette für dieses Kürzel? (nur_befund_regeln.json → kompakt_kette.kuerzel)."""
    k = str(kuerzel or "").strip().lower()
    if not k:
        return False
    try:
        import nur_befund as _nbm   # noqa: PLC0415 (nur_befund → normalgeruest → kompakt)
        liste = (_nbm.regeln().get("kompakt_kette") or {}).get("kuerzel") or []
    except Exception:              # noqa: BLE001 — ältere Fassung/ohne Regeldatei: alter Kompakt-Weg
        return False
    return k in [str(x).strip().lower() for x in liste]


def kette_fall(cas, templates):
    """Passt der Fall zur Kette? Nur CAS-Untersuchungen mit Vorlage (wie das Nur-Befund-Gerüst). Mammo/Mamma-Sono und
    DEXA bleiben im Kompakt-Weg wie bisher (Peter 16./17.12.: Mammo über Kompakt = Vorbefund der VM wörtlich + rote
    Prüfzeile – dessen Format kennt die Kette nicht; DEXA hat kein Gerüst). → bool."""
    if cas is None or _ng.mammo_auftrag(cas) or getattr(cas, "dexa", None):
        return False
    return bool(_ng.untersuchungen(cas, templates or {}))


def kette_intern(vorschlag_text):
    """Vorschlag (Feld) → intern der Kette (je Untersuchung ein Abschnitt mit eigenem Ergebnis)."""
    import nur_befund as _nbm   # noqa: PLC0415
    return _nbm.intern_aus_text(vorschlag_text or "")


def kette_anzeige(text):
    """Stand der Kette → Kompakt-Feld: Ergebnis ab 2 Punkten nummeriert, EINE Leerzeile zwischen den Untersuchungen
    (Kompakt wie bisher; die Nur-Befund-Ansicht hat zwei)."""
    return _LEER_ZWISCHEN.sub("\n\n", br.ergebnis_nummerieren(text or "")).strip()


def kette_sitzung(vorschlag_text, templates, cas=None, senf=None, vorbefund=None, leistungen=None, kuerzel="", nr="",
                  ziel=None, bild=None):
    """Sitzung der gemeinsamen Kette für einen Kompakt-Fall: intern = Vorschlag, Feld = Vorschlag (nicht neu gerechnet –
    beim Öffnen sieht Peter genau kompakt.vorschlag). Erst das erste Ereignis rechnet."""
    import nb_sitzung as _nbs   # noqa: PLC0415
    s = _nbs.Sitzung(kette_intern(vorschlag_text), templates, cas, (), ziel=ziel, senf=senf, vorbefund=vorbefund,
                     leistungen=list(leistungen or []), kuerzel=kuerzel, nr=nr, bild=bild)
    s.letzter = vorschlag_text
    return s


def kette_rechnen(vorschlag_text, ereignisse, templates, cas=None, senf=None, vorbefund=None, leistungen=None,
                  kuerzel="kp", antworten=None, bild=None):
    """Vorschlag + Ereignisse → Stand (≡ kette_sitzung + Sitzung.ereignis je Ereignis; Soll-Fälle/Übung)."""
    import nur_befund as _nbm   # noqa: PLC0415
    return _nbm.fall_rendern(kette_intern(vorschlag_text), list(ereignisse or []), templates, cas, (), senf=senf,
                             vorbefund=vorbefund, leistungen=list(leistungen or []), antworten=antworten,
                             kuerzel=kuerzel, bild=bild)
