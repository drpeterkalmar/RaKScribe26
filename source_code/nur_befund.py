"""KaiScribe „Nur Befund“ (kaiscribe-grundgeruest-bau-a, Georg Riegler 12.12.2026).

Georg: „unsere Aufgabe ist es Bilder korrekt zu befunden. Wir wollen uns nicht mit dem Befund/der Befundstruktur
beschäftigen. Am liebsten würde ich nie auf das Diktat schauen …“ – Bau-Go 12.12.2026: „Und hiermit gibts das Go zum
Bauen für die Punkte von Kaiscribe.“ Konzept: ~/.hermes/claude-jobs/briefs/kaiscribe-nur-befund-KONZEPT.md §1–6, 7, 11.

Reine Funktionen (ohne Tk/Browser, ohne Modell), gemeinsam für EXE (RaKScribe.py, Folgejob) und Übung (Übungsdienst
/api/nurbefund mit DEM source_code der Fassung → Paritaet EXE ≡ Übung von selbst). Kosten je Befund: 0 $ (lokal).

Grundidee „Ereignisse“: Der Befund rechts ist eine reine Funktion aus (Gerüst beim Öffnen, Ereignisliste). Ein Ereignis
ist ein eingearbeiteter Diktat-Abschnitt (nach Satzende/Pause), ein Leisten-Klick (als derselbe Sprachbefehl) oder
„markierten Text überdiktieren“. rendern() spielt alle Ereignisse der Reihe nach ab:
- Befundsatz → Liste D der diktierten Sätze → normalgeruest.live_stand (Abschnitt finden, Normalsatz ersetzen,
  Ergebnis: jeder ergebnisrelevante Satz ein Punkt) – derselbe Weg wie der Live-Check (georg-live-check).
- Sprachbefehl (nur als eigener Satz, nie Befundtext): korrigiere/ersetze/statt, streiche, rückgängig, Seite,
  Notiz (Hinweisleiste), zur Korrektur / direkt vidieren (Ziel des Befunds), fertig (EOL).
- danach Kopplung Beschreibung↔Ergebnis (Grad zuletzt diktiert gewinnt; im selben Diktat widersprüchlich → rote Zeile).
Weil alles aus D folgt, ziehen Korrekturen in Beschreibung UND Ergebnis mit; Rückgängig nimmt das letzte Ereignis-Stück
zurück. Regeln (Muster, Leiste, Grad-Stufen, Kopplungs-Familien): nur_befund_regeln.json (Repo-Wurzel) – eine Stelle, leicht änderbar.
Tests: tests/offline/test_nur_befund.py, Soll-Fälle NB-* (tests/regel_register/soll_faelle.json).
"""
from __future__ import annotations

import contextvars
import dataclasses
import difflib
import json
import os
import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional

import befund_regeln as br
import rho_auto as ra
import cas_vorlagen as cv
import normalgeruest as ng
import seitenregel

try:                                   # Satz-Bibliothek (wortlaut-auto-uebernahme-n1); ältere Fassungen ohne → wie vorher
    import satz_bibliothek as sb
except ImportError:                    # pragma: no cover
    sb = None
try:                                   # Nervensono (kaiscribe-nervensono-n1)
    import nervensono as ns
except ImportError:                    # pragma: no cover
    ns = None
try:                                   # Nerv: Diagnose aus der Beschreibung (kaiscribe-nerven-diagnose-n1, nur Übung)
    import nerv_diagnose as nvd
except ImportError:                    # alte Fassung ohne Modul
    nvd = None
try:                                   # Form der Diagnose im Ergebnis (kaiscribe-unsichere-diagnosen-n1, nur Übung rg)
    import diagnose_form as df
except ImportError:                    # alte Fassung ohne Modul
    df = None
try:                                   # bestätigte Wahl „bleibt/fällt weg“ (kaiscribe-wortlaut-antippen-n1)
    import wortlaut_regeln as wr
except ImportError:                    # pragma: no cover
    wr = None
try:                                   # Diagnose → Beschreibung (kaiscribe-diagnose-beschreibung-n1)
    import beschreibung as bs
except ImportError:                    # pragma: no cover
    bs = None
try:                                   # ganzes Diktat → Befund (kaiscribe-ganzes-diktat-n1)
    import ganzes_diktat as gd
except ImportError:                    # pragma: no cover
    gd = None
try:                                   # Merkmal-Auswahl bei der Brust-Auffälligkeit (kaiscribe-birads-auswahl-n1, nur Übung)
    import birads_auswahl as ba
except ImportError:                    # alte Fassung ohne Modul
    ba = None
try:                                   # Grad aus der Beschreibung + Vorschlagszeile (kaiscribe-klassifikation-erkennen-n1)
    import klassifikation_erkennen as ke
except ImportError:                    # pragma: no cover
    ke = None
try:                                   # Widerspruchssperre (kaiscribe-widerspruchssperre-n1)
    import widerspruchssperre as ws
except ImportError:                    # pragma: no cover
    ws = None
try:                                   # Satz-Bibliothek Schluckakt (kaiscribe-schluckakt-frei-n1, Georg 29.12.2026)
    import schluckakt as sk
except ImportError:                    # alte Fassung ohne Modul
    sk = None
try:                                   # „Korrigiere …“, „nein, links“ (kaiscribe-nerven-diagnose-n2, nur Übung)
    import selbstkorrektur as skor
except ImportError:                    # alte Fassung ohne Modul
    skor = None
try:                                   # „Es betrifft … rechts“, „Ins Ergebnis kommt …“ (kaiscribe-nerven-diagnose-n3, nur Übung)
    import steuersatz as stz
except ImportError:                    # alte Fassung ohne Modul
    stz = None
try:                                   # Ansage nie im Befund, Hörfehler im Nervendiktat (kaiscribe-nerven-regeln-0101-n1)
    import diktat_ansage as da_
except ImportError:                    # alte Fassung ohne Modul
    da_ = None
try:                                   # Empfehlung nur ins Ergebnis, diktiertes Ergebnis nie doppelt (kaiscribe-nerven-regeln-0101-n1)
    import ergebnis_ort as eo
except ImportError:                    # alte Fassung ohne Modul
    eo = None
try:
    import misheard as mh              # kaiscribe-hoerfehler-rg-n1: persönliche Hörfehler (nur person_*)
except ImportError:                    # pragma: no cover
    mh = None

# Regel 3q im Nur-Befund-Weg (Georg 18.12.2026, Rückfrage C3): „Bild wie bei …“ und „vereinbar mit …“ WIE DIKTIERT – kein
# Austausch in beide Richtungen (der Nur-Befund-Weg übernimmt den diktierten Satz wörtlich, georg-diktat-woertlich).
_HIER = os.path.dirname(os.path.abspath(__file__))
_REGELN: Dict = {}


_VORLAGENSAETZE = {}


def _vorlagensaetze(templates):
    """Sätze aller Vorlagen für die Widerspruchssperre – je Vorlagen-Datei nur einmal berechnet."""
    k = (id(templates), len(templates or {}))
    if k not in _VORLAGENSAETZE:
        _VORLAGENSAETZE.clear()
        roh = {z.strip() for t in (templates or {}).values() if isinstance(t, dict) for q in ("body", "ergebnis") for z in (t.get(q) or "").split("\n") if z.strip()}
        _VORLAGENSAETZE[k] = (templates, frozenset(ng.normal_saetze(templates)) | roh)     # templates festhalten: id bleibt eindeutig
    return _VORLAGENSAETZE[k][1]


def geruest_sperre(intern, templates, kuerzel):
    """Gerüst beim Öffnen der Übung durch dieselbe Schlussprüfung wie „Nur Befund“ → Anzeigetext oder None (unverändert)."""
    if ws is None or not (intern or "").strip() or not ws.an(kuerzel):
        return None
    neu = ws.pruefen(intern, gd._teile, gd.text_aus, vorlage=_vorlagensaetze(templates))[0]
    return None if neu == intern else br.ergebnis_nummerieren(ng.ergebnis_anzeige(neu, kuerzel))


def _regeln_datei():
    """nur_befund_regeln.json: neben dem Code (Übungs-Fassung prog/ks), eine Ebene höher (Repo-Wurzel wie templates.json)
    oder im EXE-Bündel (PyInstaller --add-data)."""
    import sys as _sys   # noqa: PLC0415
    for d in (_HIER, os.path.dirname(_HIER), getattr(_sys, "_MEIPASS", "")):
        p = os.path.join(d, "nur_befund_regeln.json") if d else ""
        if p and os.path.isfile(p):
            return p
    raise FileNotFoundError("nur_befund_regeln.json")

ZIEL_VIDIERLISTE = "vidierliste"
ZIEL_SCHREIBRAUM = "schreibraum"
ZIELE = (ZIEL_VIDIERLISTE, ZIEL_SCHREIBRAUM)
ZIEL_NAME = {ZIEL_VIDIERLISTE: "→ Vidierliste", ZIEL_SCHREIBRAUM: "→ Schreibraum"}
PRUEF = "⚠ Prüfen: "


def regeln():
    if not _REGELN:
        with open(_regeln_datei(), encoding="utf-8") as f:
            _REGELN.update(json.load(f))
    return _REGELN


def aktiv(kuerzel, schalter=None):
    """Nur-Befund für dieses Kürzel? schalter = config.ini NUR_BEFUND („rg“, „rg,kp“, „aus“); None = Standard (rg)."""
    k = (kuerzel or "").strip().lower()
    if not k:
        return False
    if schalter is None:
        liste = regeln().get("kuerzel_standard") or []
    else:
        s = str(schalter).strip().lower()
        if s in ("aus", "nein", "0", "niemand", ""):
            return False
        liste = [x.strip() for x in re.split(r"[,;\s]+", s) if x.strip()]
    return k in liste


# ───────────────────────────── Satz-Zerlegung + Sprachbefehle ─────────────────────────────
_BEFEHL_ANFANG = (r"notiz|notitz|korrigier|ersetz|streich|lösch|loesch|entferne|rückgängig|rueckgaengig|seite\s|"
                  r"seitenwechsel|zur\s+korrektur|direkt\s+vid|fertig|statt\s|anstatt\s|ergebnis\s*:|senf+(?:in)?\s|semp?f(?:in)?\s|"
                  r"vorschlag\s|arbeite\s+(?:bitte\s+)?(?:den|die|alle)\s+(?:vorschl|senf|semf)|"
                  r"beim\s+(?:senf|semf|vorschl|punkt)|passt\s+so|prüfzeile|pruefzeile|prüfung\s+erledigt|"
                  r"unverändert\s+zur|unveraendert\s+zur")
_TRENN = re.compile(r"(?<=[.!?])\s+(?=(?:" + _BEFEHL_ANFANG + r"))", re.I)
_PUNKT_WORT = re.compile(r"\s+(?:punkt)(?=\s|$)", re.I)
_DOPPELPUNKT = re.compile(r"\s+doppelpunkt(?=\s|$)", re.I)
_KOMMA_WORT = re.compile(r"\s+komma(?=\s|$)", re.I)
# kaiscribe-diagnose-beschreibung-n2 (Regel 3x Steuerbefehle): gesprochenes „neue Zeile“/„Neuzeile“/„Absatz“ ist ein
# Satzende, nie Befundtext („Osteochondrose L4/L5 neue Zeile Diskopathie L5/S1“)
_ZEILE_WORT = re.compile(r"[\s,]+(?:neue\s+zeile|neuzeile|absatz)(?=\s|$)[\s.,]*", re.I)


# kaiscribe-senf-befehl-varianten-n1 (Georg 18.12.2026, RH21): ein Senf-Befehl am ENDE eines Abschnitts ohne Satzpunkt davor
# („… kein Erguss Senf in den Text übernehmen“) wird als eigener Satz abgetrennt – nie Befundtext
_SENF_ANFANG = re.compile(r"(?<![\wÄÖÜäöüß])(?:den\s+|die\s+)?(?:ganzen\s+|gesamten\s+)?(?:senf|semp?f|vorschl)", re.I)


_SENF_ARTEN = ("senf_alle", "senf_nr", "senf_ausser", "senf_ohne_teil")


def _senf_am_ende(s):
    """Satz → [Befundteil, Senf-Befehl], wenn der Satz mit einem ganzen Senf-Befehl endet; sonst [s]."""
    for m in _SENF_ANFANG.finditer(s):
        if m.start() == 0:
            continue
        b = befehl(s[m.start():])
        if b and b.art in _SENF_ARTEN:
            vor = s[:m.start()].rstrip(" ,;:-")
            if not vor:
                break
            return [vor if vor[-1] in ".!?" else vor + ".", s[m.start():]]
    return [s]


# ── kaiscribe-uebung-korrekturen-20261220-rh9 (Georg 20.12.2026, Übung RH10/RH16/RH17) ──────────────────────────────
# Nachtrag 1.2 (RH10): Sprachbefehle „Klammer auf“ / „Klammer zu“ (auch „in Klammer …“) → „(“ / „)“, nie als Wort im Text.
# Fehlt „Klammer zu“, schließt die Klammer am Satzende. STT hört „Klammer zu“ nach einem offenen „Klammer auf“ auch als
# „kann man zu“ (RH10) – nur DANN gilt es als „Klammer zu“.
_KLAMMER_AUF = re.compile(r"[\s,;]*(?<![\wäöüß])(?:klammer\s+auf|in\s+klammer(?:n)?)(?![\wäöüß])[\s,;:]*", re.I)
_KLAMMER_ZU = re.compile(r"[\s,;]*(?<![\wäöüß])(?:klammer\s+zu|kann\s+man\s+zu|klammer\s+schließen|klammer\s+schliessen)"
                         r"(?![\wäöüß])[\s,;]*", re.I)
_KLAMMER_ENDE = re.compile(r"[.!?](?=\s|$)")


def klammer_befehle(t):
    """„… Hilus, Klammer auf, sogenanntes Golden S, kann man zu hochverdächtig …“ → „… Hilus (sogenanntes Golden S),
    hochverdächtig …“."""
    if not t or not re.search(r"klammer", t, re.I):
        return t
    out, pos = [], 0
    while True:
        m = _KLAMMER_AUF.search(t, pos)
        if not m:
            out.append(t[pos:])
            break
        out.append(t[pos:m.start()])
        z = _KLAMMER_ZU.search(t, m.end())
        e = _KLAMMER_ENDE.search(t, m.end())
        if z and (not e or z.start() <= e.start()):
            innen, pos = t[m.end():z.start()], z.end()
            rest = t[pos:]
            nach = "" if (not rest or rest[:1] in ".!?;:,") else (", " if rest[:1].islower() else " ")
        else:
            ende = e.start() if e else len(t)
            innen, pos, nach = t[m.end():ende], ende, ""
        innen = innen.strip(" ,;")
        out.append((" (" + innen + ")" + nach) if innen else (" " if nach else ""))
    return re.sub(r"\s+([.,;:!?])", r"\1", re.sub(r"[ \t]{2,}", " ", "".join(out))).strip()


# Nachtrag 8.2 (RH17) + Nachtrag 7.2 (RH16): STT-Schreibweisen im Nur-Befund-Weg (die Fehlhör-Liste greift hier nicht)
_STT_NB = [
    (re.compile(r"(?<![\wäöüß])echo\s*-?\s*(arm|reich|frei|gleich|dicht|arm|normal)(e[nrms]?|er|es|en|em)?(?![\wäöüß])", re.I),
     lambda m: "echo" + m.group(1).lower() + (m.group(2) or "").lower()),
    (re.compile(r"(?<![\wäöüß])echo(arm|reich|frei|gleich|dicht)\s+(e[nrms]?)(?![\wäöüß])", re.I),
     lambda m: "echo" + m.group(1).lower() + m.group(2).lower()),
    (re.compile(r"(?<![\wäöüß])vaskulär\s+ist\s+(?:das|ein|die)\s+zeichen(?![\wäöüß])", re.I), lambda m: "Vaskularisationszeichen"),
    (re.compile(r"\s+sono(?:graphie|grafie)?\s+(?=(?:bi-?rads|birads|pirads)\b)", re.I), lambda m: ". "),
    # Brief RH9/Nachtrag 2 (RH12): „Emphysem-Aspekt, geringgradige …“ – Emphysem ist ein eigener Satz/Punkt
    (re.compile(r"(?<![\wäöüß])((?:[a-zäöüß]+\s+)?emphysem(?:[\s-]*aspekt)?)\s*,\s+(?=[a-zäöüß])", re.I),
     lambda m: m.group(1) + ". "),
    (re.compile(r"(?<![\wäöüß])fibro\s*-?\s*(?:s?dose|stose|sostose|ostose|sedose|se\s+dose)(n?)(?![\wäöüß])", re.I),
     lambda m: "Fibroostose" + (m.group(1) or "")),
    # kaiscribe-ursula-1812-rh23-rh30-text-n1 (Ursula 18.12., RH 23 „Keine Nachweis einer periprothetischen Fraktur“):
    # Grammatik – „Nachweis/Hinweis/Anhalt(spunkt)“ ist männlich (Einzahl) → „Kein …“; „keine Hinweise“ (Mehrzahl) bleibt
    (re.compile(r"(?<![\wäöüß])([Kk])eine\s+(Nachweis|Hinweis|Anhaltspunkt|Anhalt)(?![\wäöüß])"),
     lambda m: m.group(1) + "ein " + m.group(2)),
    # RH 23: STT „Lockerungszeichen und als Materialbruch“ (im Transcribe, Hörfehler) → „und eines Materialbruchs“ (so hat
    # die Schreibkraft den Brief von Hand korrigiert); nur hinter „Lockerungszeichen“, sonst nie
    (re.compile(r"(?<=lockerungszeichen\s)(und|oder)\s+als\s+materialbruch(?:e?s)?(?![\wäöüß])", re.I),
     lambda m: m.group(1) + " eines Materialbruchs"),
    # kaiscribe-ws-regionswort-ergebnis-n1 (Georg 25.12.2026, RH11): „geringgradig gesamte aufgehämmerte Bewegungsausmaß in
    # Anteflexion“ – Aufnahme nachgehört („gesamthaft gehemmtes“) + Georgs Satz-Bibliothek („Gesamthaft … gehemmtes
    # Bewegungsausmaß in Anteflexion“); nur direkt vor „Bewegungsausmaß“
    (re.compile(r"(?<![\wäöüß])(gesamt)(?:e[nrms]?|haft)?\s+(?:auf\s*)?ge(?:hämm|hemm|heim)\w*\s+(?=bewegungsausma)", re.I),
     lambda m: m.group(1) + "haft gehemmtes "),
    # Wortlaut-Training Georg 25.12.2026: „keiner dorsaler Fersensporn“ (2× gleich verhört) → „kleiner …“
    (re.compile(r"(?<![\wäöüß])([Kk])einer\s+(?=(?:dorsaler|plantarer)\s+fersensporn)", re.I),
     lambda m: m.group(1) + "leiner "),
]


def stt_nb(t):
    for rx, f in _STT_NB:
        t = rx.sub(f, t)
    return t


# kaiscribe-hoerfehler-rg-n1 (Georg 26.12.2026 „Wichtig ist dass du dir mein diktieren lernst … nicht 1:1 der verstandene
# Satz … sondern genau die richtige Beschreibung“): persönliche Hörfehler-Liste (misheard_words.json → person.<kürzel>)
_PERSON_NICHT = re.compile(r"mamma|mammogra|tomosynth", re.I)
_PERSON_DEXA = re.compile(r"dexa|osteodensito|knochendichte|densitometr", re.I)


def hoerfehler_kuerzel(kuerzel=None, titel=None):
    """Wessen Hörfehler gelten in diesem Lauf? → Kürzel oder "" (Schalter hoerfehler_person; nie Mammo/DEXA). In der
    Übung zählt, wer angemeldet ist, nicht der Arzt des Falls."""
    u = gd.UEBUNG.get() if gd is not None else False
    k = str((u if isinstance(u, str) and u else None) or kuerzel or _LAUF_KUERZEL.get() or "").strip().lower()
    titel = _AN_TITEL.get() if titel is None else titel
    if not k or mh is None or any(_PERSON_NICHT.search(t) for t in titel) or (titel and all(_PERSON_DEXA.search(t) for t in titel)):
        return ""
    return k if k in [str(x).strip().lower() for x in (regeln().get("hoerfehler_person") or {}).get("kuerzel") or []] else ""


def klassifikation_an(kuerzel=None):
    """kaiscribe-gelerntes-einbauen-n1: gelten Georgs Lehrbuch-Beschreibungen (Klassifikationen, Krankheitsbilder) in diesem
    Lauf? Schalter klassifikation_wortlaut (rg; kp nur mit Peters Wort). In der Übung zählt, wer angemeldet ist."""
    u = gd.UEBUNG.get() if gd is not None else False
    k = str((u if isinstance(u, str) and u else None) or kuerzel or _LAUF_KUERZEL.get() or "").strip().lower()
    return bool(k) and k in [str(x).strip().lower() for x in (regeln().get("klassifikation_wortlaut") or {}).get("kuerzel") or []]


def funktion_an(name, kuerzel=None, uebung=None):
    """Schalter name = {"uebung": [...], "ordi": [...]} (nur_befund_regeln.json) für diesen Lauf? Übung: wer angemeldet ist.
    Ordi (kaiscribe-ordi-gleichstand-n1, Georg Riegler 01.01.2027 „immer alles für die Übung und für die Ordi“): nur in der
    EXE-Sitzung mit denselben Regeln (gd.ORDI) und nur, solange die Rückweg-Datei die Funktion nicht ausschaltet."""
    if gd is None:
        return False
    e, u = regeln().get(name) or {}, gd.UEBUNG.get() if uebung is None else uebung
    if u:
        k = str((u if isinstance(u, str) else None) or kuerzel or _LAUF_KUERZEL.get() or "").strip().lower()
        return bool(k) and k in [str(x).strip().lower() for x in e.get("uebung") or []]
    k = gd.ORDI.get()
    return bool(k) and not gd.funktion_aus(k, name) and k in [str(x).strip().lower() for x in e.get("ordi") or []]


def regel_an(name, kuerzel=None):
    """Georgs Regeln vom 01.01.2027 (kaiscribe-nerven-regeln-0101-n1): in der Übung mit seiner Textquelle (rg), in der Ordi der Schalter
    bzw. die Rückweg-Datei. kp nie."""
    if gd is None or not ng._uebungstexte_an():
        return False
    if gd.ORDI.get():
        return funktion_an(name, kuerzel)
    u = gd.UEBUNG.get()
    k = str((u if isinstance(u, str) else None) or kuerzel or _LAUF_KUERZEL.get() or "").strip().lower()
    return not k or k in [str(x).strip().lower() for x in (regeln().get(name) or {}).get("uebung") or []]


def klassifikation_erkennen_an(kuerzel=None):
    """kaiscribe-klassifikation-erkennen-n1 (Georg Riegler 26.12.2026 17:31): Grad aus der Beschreibung + Vorschlagszeile?
    Schalter klassifikation_erkennen: „uebung“ und „ordi“ getrennt, wie ganzes_diktat."""
    return ke is not None and funktion_an("klassifikation_erkennen", kuerzel)


HANDSAETZE = contextvars.ContextVar("nb_handsaetze", default=())   # nur Übung: vom Arzt ins Feld eingefügte Sätze (Browser)


def handsatz_an(kuerzel=None):
    """kaiscribe-handsatz-wortlaut-n1 (Georg Riegler, #969): Schalter handsatz_bleibt („uebung“ rg, „ordi“ rg – dort nur
    zusammen mit dem ganzen Diktat, damit dessen Rückweg auch das zurückstellt)."""
    return funktion_an("handsatz_bleibt", kuerzel)


def _aehnlich(a, b):
    wa, wb = ({w for w in re.findall(r"[a-zäöüß]{4,}", x.lower()) if not w.startswith("ansonst")} for x in (a, b))
    return len(wa & wb) / max(1, min(len(wa), len(wb))) if len(wa & wb) >= 3 else 0.0


def handsaetze(intern, ops, kuerzel, streichen):
    """Von Hand in den Befund eingefügte NORMALsätze der Grundlage, die kein Befehl entfernt → [(Abschnitt, Satz)].
    Auffälliges bleibt bei den bisherigen Regeln (die KI darf es mit dem neuen Diktat zusammenführen)."""
    merk = {ng._norm(x) for h in HANDSAETZE.get() or () for y in str(h).split("\n") for a, e in br.saetze_mit_lage(y) for x in gd.ob_saetze(y[a:e])} \
        if _hand_stand() and handsatz_an(kuerzel) and ws is not None else set()
    if not merk or any(op[0] == "nur_text" for op in ops):
        return []
    out = [(i, s) for i, t in enumerate(gd._teile(intern)) for s in t["befund"]
           if ng._norm(s) in merk and ws._NORMAL.search(s) and not ba_teil(t["titel"])]
    if out and ops:
        rest = {ng._norm(s) for t in gd._teile(streichen()) for s in t["befund"]}
        out = [(i, s) for i, s in out if ng._norm(s) in rest]
    return out


def ba_teil(titel):
    return bool(gd.NICHT.search(titel or ""))      # Mammo/Mamma-Sono/DEXA: eigene Regeln


def handsaetze_halten(text, intern, hand, form=lambda s: s):
    """Schlussschritt: ein Handsatz, den eine Normalsatz-Regel oder die KI herausgenommen hat, steht wieder da – an seinem Platz
    zwischen den Nachbarsätzen; eine daraus gekürzte Fassung („Ansonsten …“) macht ihm Platz. → (Text, eingesetzte Sätze)"""
    if not hand or not text.strip():
        return text, []
    alt, neu, dazu = gd._teile(intern), gd._teile(text), []
    zu = {k: j for j, k in enumerate(gd._zuordnen([t["titel"] for t in neu], alt)) if k is not None}
    for i, satz in hand:
        if i not in zu:
            continue
        t, quelle, n = neu[zu[i]], alt[i]["befund"], ng._norm
        bef, s = t["befund"], form(satz)
        if n(satz) in map(n, bef) or n(s) in map(n, bef):
            continue
        fremd = {n(x) for x in quelle if n(x) != n(satz)}
        k = next((k for k, x in enumerate(bef) if n(x) not in fremd and ws._NORMAL.search(x) and _aehnlich(x, s) >= 0.8), None)
        if k is not None:
            bef[k] = s
        else:
            q = [n(x) for x in quelle]
            m, da = q.index(n(satz)), [n(form(x)) for x in bef]
            da_roh = [n(x) for x in bef]
            ort = lambda x: next((k for k, (u, v) in enumerate(zip(da, da_roh)) if x in (u, v)), None)  # noqa: E731
            stelle = None
            for d in range(1, len(q) + 1):
                if m - d >= 0 and ort(q[m - d]) is not None:
                    stelle = ort(q[m - d]) + 1
                    break
                if m + d < len(q) and ort(q[m + d]) is not None:
                    stelle = ort(q[m + d])
                    break
            stelle = len(bef) if stelle is None else stelle
            vorn = stelle in (t["nl"] or ()) and m in (alt[i]["nl"] or ()) or not stelle
            t["nl"] = {x if x < stelle or x == stelle and vorn else x + 1 for x in t["nl"] or ()}
            bef.insert(stelle, s)
        dazu.append(s)
    if not dazu:
        return text, []
    rot = [z for z in text.split("\n") if z.strip().startswith("⚠")]
    out = gd.text_aus(neu)
    return (_rot_einsetzen(out, rot) if rot else out), dazu


def birads_auswahl_an(kuerzel=None):
    """kaiscribe-birads-auswahl-n1 (Georg Riegler 28.12.2026 09:47): Auswahlzeile bei der Brust-Auffälligkeit? Schalter
    birads_auswahl. Zusätzlich braucht es die Merkmal-Datei (Übungsserver bzw. X:\\KaiScribe\\Daten, nie im Repo)."""
    return ba is not None and funktion_an("birads_auswahl", kuerzel)


def mammo_herd_an(kuerzel=None):
    """kaiscribe-mammo-herd-normalsatz-n1 (Georg Riegler 01.01.2027): weichen Normalsätze und übernommener BI-RADS-Wert einem diktierten
    Herd? Schalter mammo_herd."""
    return ba is not None and funktion_an("mammo_herd", kuerzel)


BIRADS_FEHLT = "BI-RADS bitte diktieren"


def mammo_herd_stand(st, intern, D, ops, um, leistungen):
    """Schlussschritt Brust (Schalter mammo_herd): → (intern, neue Zeilen, BI-RADS fehlt). Der Hinweis steht neben dem Befund, nie darin."""
    import voruntersuchung as vu  # noqa: PLC0415
    mk = vu.mk
    eigene = [s for s in D if s.herkunft not in _VORSCHLAG]
    ers = [op[2] for op in ops if op[0] == "ersetzen" and op[2]]
    dikt = [x for s in eigene for x in dict.fromkeys((s.text, _um(s.text, um)))] + ers
    dikt += [mk.werte_aus_text(x)[0] for x in dikt if mk.werte_aus_text(x)[1]]
    neu, zeilen, aus, fehlt = ba.herd_abgleich(
        intern, br.saetze_mit_lage, dikt, [s.text for s in eigene if s.nur_ergebnis],
        grund=(GERUEST.get() or None) if _hand_stand() else None, hand=HANDSAETZE.get() or (),
        wert=any(mk.werte_aus_text(x)[1].get("birads") for x in dikt),
        ergaenzen=not any(op[0] in ("streiche", "wort_weg", "erg_zeile", "nur_text") for op in ops), titel=ba.titel_ohne(leistungen))
    if aus:
        alt = (vu.MAMMO_PRUEF_BIRADS, vu.MAMMO_PRUEF_BIRADS_VB) + ((vu.MAMMO_PRUEF_ERG_FEHLT,) if zeilen and "## Ergebnis" in neu else ())
        neu = "\n".join(z for z in neu.split("\n") if z.strip() not in alt)
        st.rot = [r for r in st.rot if r.strip() not in alt]
    return neu, zeilen, fehlt


def mammo_konstanz_an(kuerzel=None, uebung=None):
    """kaiscribe-mammo-befundkonstanz-n1 (Georg Riegler 29.12.2026): Vergleichssatz mit Datum bei der Mammographie, Prüfzeile
    „Vorbefund vom … übernommen“ nie im Befund? Schalter mammo_befundkonstanz."""
    if uebung is None and gd is not None and not gd.UEBUNG.get() and not gd.ORDI.get() and ng._uebungstexte_an():
        uebung = True                                 # Übung ohne angemeldetes Kürzel (Gerüst vorrechnen)
    return funktion_an("mammo_befundkonstanz", kuerzel, uebung)


def mammo_anzeige(text, kuerzel=None, uebung=None):
    """Befundtext für jeden Weg nach außen (Anzeige, Abgabe, Korrigieren, Kopie, Druck): ohne die Zeile „Vorbefund vom …
    übernommen“ (Schalter aus → unverändert)."""
    import voruntersuchung as vu  # noqa: PLC0415
    return vu.ohne_marke(text) if text and mammo_konstanz_an(kuerzel, uebung) else text


_HF_KLEIN = re.compile(r"⟨([^⟩]*)⟩")


def hausform(text, diktat="", kuerzel=None, teil=None):
    """kaiscribe-gelerntes-einbauen-n2 (Georg Riegler 26.12.2026): Georgs Hausform als LETZTER Schritt – Schalter
    nur_befund_regeln.json „hausform“ (rg). regeln = [{id, wo: befund|ergebnis|beide, muster, ersatz, titel, nicht_wenn}];
    nicht_wenn (im Diktat) = der Arzt hat es selbst so gesagt, der Satz bleibt; wenn = nur, wenn das im Diktat steht;
    text_ohne = nur, wenn dieser Normalsatz im fertigen Text schon weggefallen ist. „⟨1. Gruppe⟩“ im Ersatz = klein geschrieben.
    Vorlagen, K&L-Tabelle und KI-Prompt bleiben für alle anderen Ärzte unverändert. teil: einzelner Satz ohne Überschriften."""
    h = regeln().get("hausform") or {}
    if not text or not _schalter_kuerzel(h, kuerzel):
        return text
    diktat = "\n".join(diktat) if not isinstance(diktat, str) else diktat
    zeilen, titel, wo = text.split("\n"), "", teil or "befund"
    uebung = nvd is not None and ng._uebungstexte_an()
    for i, z in enumerate(zeilen):
        st = z.strip()
        if st.startswith("## "):
            x = st[3:].strip().lower().rstrip(":")
            if x in ("befund", "ergebnis"):
                wo = x
            else:
                titel = st[3:]
            continue
        if not st or st.startswith("⚠"):
            continue
        for r in h.get("regeln") or []:
            if r.get("nicht_uebung") and uebung:   # nerven-diagnose-n1: in der Übung entscheidet nerv_diagnose
                continue
            if r.get("aktiv", True) is False or r.get("wo", "beide") not in ("beide", wo) \
                    or (r.get("titel") and titel and not re.search(r["titel"], titel, re.I)) \
                    or (r.get("nicht_wenn") and re.search(r["nicht_wenn"], diktat, re.I)) \
                    or (r.get("wenn") and not re.search(r["wenn"], diktat, re.I)) \
                    or (r.get("text_ohne") and r["text_ohne"] in text):
                continue
            z = re.sub(r["muster"], lambda m, e=r["ersatz"]: _HF_KLEIN.sub(
                lambda k: k.group(1).lower(), re.sub(r"\\(\d)", lambda n: m.group(int(n.group(1))) or "", e)), z)
        zeilen[i] = z
    return "\n".join(_segmente_zusammen(zeilen, (h.get("segmente") or {}).get("diagnosen"), teil))


_SEG = r"(C|Th|L|S)(\d{1,2})/(C|Th|L|S)(\d{1,2})"
_SEG_PUNKT = re.compile(r"^(\s*(?:\d+\.\s+)?)(\S.*?)\s+" + _SEG + r"((?:(?:,|\s+und|\s+sowie)\s+" + _SEG.replace("(", "(?:") + r")*)\s*\.?\s*$")


def _segmente_zusammen(zeilen, diagnosen, teil=None):
    """Georg (Regel 10601): gleiche Diagnose mit gleichem Grad in angrenzenden Segmenten = EIN Ergebnis-Punkt („Mäßige
    Osteochondrose L4/L5.“ + „… L5/S1.“ → „Mäßige Osteochondrose L4 bis S1.“). Nur Ergebnis, nur ohne Lücke."""
    if not diagnosen or teil:
        return zeilen
    aus, block, im = [], [], False

    def fertig():
        punkte = []                                          # [Zeile, Diagnose, Segmente, geändert]
        for z in block:
            m = _SEG_PUNKT.match(z)
            segs = [(m.group(3), int(m.group(4)), m.group(5), int(m.group(6)))] if m else []
            segs += [(a, int(b), c, int(d)) for a, b, c, d in re.findall(_SEG, m.group(7))] if m else []
            name = m.group(2) if m and re.search(diagnosen, m.group(2), re.I) and not re.match(r"kein|ohne", m.group(2), re.I) else None
            vor = next((p for p in punkte if name and p[1] and p[1].lower() == name.lower()), None)
            kette = (vor[2] if vor else []) + segs
            if name and len(kette) > 1:
                if any(x[2:] != y[:2] for x, y in zip(kette, kette[1:])):
                    kette = None
                elif vor:
                    vor[2], vor[3] = kette, True
                    continue
            punkte.append([z, name, segs, bool(name and kette and len(segs) > 1)])
        neu = []
        for z, name, segs, anders in punkte:
            if anders:
                nr = _SEG_PUNKT.match(z).group(1)
                z = f"{nr}{name} {segs[0][0]}{segs[0][1]} bis {segs[-1][2]}{segs[-1][3]}."
            neu.append(z)
        if len(neu) != len(block):
            voll = [z for z in neu if z.strip()]
            n = 0
            for i, z in enumerate(neu):
                if re.match(r"\s*\d+\.\s+\S", z):
                    n += 1
                    neu[i] = re.sub(r"^(\s*)\d+\.\s+", (lambda m, k=n: m.group(1) + (f"{k}. " if len(voll) > 1 else "")), z)
        aus.extend(neu)
        block.clear()

    for z in zeilen:
        if z.strip().startswith("## "):
            fertig()
            im = z.strip()[3:].strip().lower().rstrip(":") == "ergebnis"
            aus.append(z)
        elif im:
            block.append(z)
        else:
            aus.append(z)
    fertig()
    return aus


def hausform_diktat(t, kuerzel=None):
    """Georgs feste Schreibweisen schon im diktierten Satz (Schalter hausform.diktat, rg), damit Befund UND Ergebnis sie
    bekommen: „Stauungsgrad 2“ → „Stauung Grad II“, „Distalfragment“ → „distales Fragment“. Großer Anfang bleibt groß."""
    h = regeln().get("hausform") or {}
    if not t or not h.get("diktat") or not _schalter_kuerzel(h, kuerzel) \
            or any(_PERSON_NICHT.search(x) or _PERSON_DEXA.search(x) for x in _AN_TITEL.get() or ()):
        return t
    for r in h["diktat"]:
        def neu(m, e=r["ersatz"]):
            x = re.sub(r"\\(\d)", lambda n: m.group(int(n.group(1))) or "", e)
            vorn = re.search(r"(?:^|[.!?:\n])\s*$", m.string[:m.start()])     # nur am Satzanfang groß („mit dorsaler …“)
            return x[:1].upper() + x[1:] if vorn and m.group(0)[:1].isupper() else x
        if r.get("aktiv", True) is not False:
            t = re.sub(r["muster"], neu, t, flags=re.I)
    return t


def _schalter_kuerzel(eintrag, kuerzel=None):
    """Gilt ein Schalter {kuerzel: […]} in diesem Lauf? In der Übung zählt, wer angemeldet ist, nicht der Arzt des Falls."""
    u = gd.UEBUNG.get() if gd is not None else False
    k = str((u if isinstance(u, str) and u else None) or kuerzel or _LAUF_KUERZEL.get() or "").strip().lower()
    return bool(k) and k in [str(x).strip().lower() for x in (eintrag or {}).get("kuerzel") or []]


def fuss_gelenkwinkel_an(kuerzel=None):
    """kaiscribe-fuss-gelenkwinkel-n1 (Georg 27.12.2026): „bei ordnungsgemäßen Gelenkwinkeln“ bleibt bei Arthrodese/Material."""
    return _schalter_kuerzel(regeln().get("fuss_gelenkwinkel"), kuerzel)


def hoerfehler(t):
    """Sichere Hörfehler des diktierenden Arztes ersetzen (ohne Lauf-Kürzel, bei anderen Ärzten: unverändert)."""
    k = hoerfehler_kuerzel()
    return hausform_diktat(mh.person_anwenden(t, k)) if k else hausform_diktat(t)


# Nachtrag 10/11 (RH20): ein Diktat ganz ohne Satzzeichen („Zwerchfellhochstand rechts … Phrenikusparese mäßiggradig
# degenerative Veränderungen … Randzackenbildungen Kardiomegalie … keine Stauungszeichen“) war EIN Satz → ein Ergebnis-
# Punkt ohne Nummer. Lange Sätze ohne Satzzeichen werden an klaren Grenzen geteilt: Hauptwort → Grad-Wort / „kein…“ /
# Diagnose-Hauptwort (…ose, …itis, …megalie, …hochstand …).
_LAUF_GRAD = re.compile(r"^(?:gering|geringgradig|geringe[rsn]?|leicht\w*|mäßig\w*|maessig\w*|mittelgradig\w*|deutlich\w*|"
                        r"ausgeprägt\w*|hochgradig\w*|diskret\w*|minimal\w*|kein|keine|keinen|keiner|keines|einzelne|multiple|mehrere|vereinzelte)$", re.I)
_LAUF_DIAG = re.compile(r"^[A-ZÄÖÜ][a-zäöüß-]+(?:ose|osen|itis|megalie|hochstand|fraktur|frakturen|erguss|ergüsse|ektasie|"
                        r"sklerose|stenose|parese|atelektase|infiltrat|emphysem|lipomatose|zyste|zysten|steatosis|"
                        r"arthrose|arthrosen|spondylose|elongation|kinking|aneurysma)$")
_LAUF_SEITE = re.compile(r"^(?:rechts|links|beidseits|bds\.?|beidseitig)$", re.I)   # RH22: „… rechts geringe …“
_LAUF_NICHT = {"grad", "typ", "stadium", "morbus", "zustand", "verdacht", "status", "dd", "bi-rads", "birads", "acr"}


# kaiscribe-uebung-korrekturen-20261220-rh9-n2 (Nachtrag 11 „Es muss immer klappen“): an für die Kürzel der Ergebnis-
# Aufzählung (nur_befund_regeln.json ergebnis_aufzaehlung.kuerzel, rg + kp seit Peter 19.12. „Kompaktmodus mitverbessern“).
# Gilt im Befund UND im Ergebnis (RH78: die Fibroostosen stehen dadurch auch im Befund – Nachtrag 13.3).
_LAUF_KUERZEL = contextvars.ContextVar("nb_lauf_kuerzel", default=None)
_LAUF_RHO = contextvars.ContextVar("nb_lauf_rho", default=None)         # rho_auto.Lauf (Rho-Schlussbefund von selbst)
_LAUF_HAND = contextvars.ContextVar("nb_lauf_hand", default=False)     # Grundlage = von Hand geänderter Stand (ganzes_diktat)
_LAUF_KLASS = contextvars.ContextVar("nb_lauf_klass", default=None)   # klassifikation_erkennen.Lauf (Klicks, „ohne Genant“) oder None = aus
_LAUF_BIRADS = contextvars.ContextVar("nb_lauf_birads", default=None)   # birads_auswahl.Lauf oder None = aus
_LAUF_BRUST = contextvars.ContextVar("nb_lauf_brust", default=None)     # brust_regeln.Lauf oder None = aus
_LAUF_BILD = contextvars.ContextVar("nb_lauf_bild", default=None)   # Senf-Ablage (Seitenmarker) dieses Laufs


def _lauf_an():
    k = _LAUF_KUERZEL.get()
    return bool(k) and ng.aufzaehlung_an(k)


# ───────────── Ansage überall (kaiscribe-ws-regionswort-ergebnis-n1, Georg 25.12.2026, RH23/RH3/RH11) ─────────────
# Schalter nur_befund_regeln.json → ansage_ueberall.kuerzel. Ein Regions-/Untersuchungswort als ANSAGE teilt das Diktat an
# jeder Stelle: am Anfang, vor/nach Komma, mitten im Satz ohne Satzzeichen, am Ende. Ausgabe je Ansage ein eigener Satz
# „BWS.“ (ng.ansage setzt damit den Abschnitt und schreibt ihn nie), danach die Befunde. ORTSANGABEN bleiben: nach
# Artikel/Präposition/„und“/gebeugtem Eigenschaftswort („der unteren BWS“, „Skoliose der BWS und LWS“) wird nie geteilt.
_AN_TITEL = contextvars.ContextVar("nb_ansage_titel", default=())   # Untersuchungstitel + Gerüst-Marken dieses Laufs
_AN_EINHEIT = contextvars.ContextVar("nb_ansage_einheit", default=frozenset())   # Teile einer Ergebnis-Kette (dieser Lauf)
_AN_WORT = (r"(?:knöcherne[rns]?\s+)?hemithorax|thorax|becken(?:übersicht)?|hws|bws|lws|halswirbelsäule|brustwirbelsäule|"
            r"lendenwirbelsäule|abdomen")
_AN_FUNKTION = r"(?:\s*,)?\s+(?:mit|incl\.?|inkl\.?|inklusive|und|plus)\s+(?:den\s+)?f[iu]nktions?-?\s*aufnahmen?"
_AN_PHRASE = re.compile(r"(?<![\wäöüß/-])(?P<wort>" + _AN_WORT + r")(?P<fkt>" + _AN_FUNKTION + r")?"
                        r"(?:\s+in\s+(?:2|zwei)\s+ebenen|\s+stehend|\s+liegend|\s+im\s+(?:stehen|liegen))*"
                        r"(?P<fkt2>" + _AN_FUNKTION + r")?(?P<seite>\s+(?:rechts|links|beidseits|bds\.?))?(?![\wäöüß/-])", re.I)
_AN_LINKS_NIE = re.compile(r"(?:^|\s)(?:der|die|das|des|dem|den|am|im|an|in|zur|zum|vom|von|bei|beim|auf|über|unter|mit|ohne|und|sowie|"
                           r"oder|bis|kein|keine|gesamte[nrs]?|ganze[nrs]?|restliche[nrs]?|übrige[nrs]?|untere[nrs]?|obere[nrs]?|"
                           r"mittlere[nrs]?|kleine[nrsm]?|distale[nrs]?|proximale[nrs]?|cervikale[nrs]?|"
                           r"(?:bereich|region|höhe|übergang|niveau|untersuchung|röntgen|aufnahme|sonographie))$", re.I)
_AN_NOMEN_LINKS = re.compile(r"(?:[A-ZÄÖÜ][\wäöüß-]*|\d+|mm|cm|°|%|\)|rechts|links|beidseits|bds\.?|lateral|medial|ventral|dorsal|"
                             r"proximal|distal|basal|apikal)$")
_AN_ADJ = re.compile(r"^(?:nach\s+(?:links|rechts)|links|rechts)\S*\s|^(?:gering|geringgradig|leicht|mäßig|mäßiggradig|mittelgradig|"
                     r"deutlich|hochgradig|höhergradig|beginnend|diskret|minimal|ausgeprägt)\s|"
                     r"^kein\w*\s|^[a-zäöüß-]{3,}(?:e|er|es|en)\s+(?:[a-zäöüß0-9/-]+\s+){0,3}[A-ZÄÖÜ]", re.I)
_AN_RECHTS_NIE = re.compile(r"^(?:und|sowie|oder|bis|mit|ohne|in|im|am|an|von|vom|der|die|das|des|dem|den|bei|zeigt|zeigen|ist|sind|war|"
                            r"wurde|wurden|aufnahmen?|übersicht\w*|syndrom|beschwerden|schmerz\w*|drainage|ct|mrt|mr|röntgen)\b", re.I)
_AN_NORMAL = re.compile(r"^(?:ansonsten\s+|sonst\s+)?(?:unauffällig\w*|o\.?\s?b\.?|normal|regelrecht|unverändert|ohne\s+befund|"
                        r"ohne\s+auffälligkeiten)(?=\s*(?:[.,;!?]|$))", re.I)
# Thorax-Organe als Ansage mitten im Satz: nur vor einem Lungen-/Herz-Befund und nur, wenn der Titel Thorax ist
_AN_ORGAN = re.compile(r"(?:^|(?<=[,.;]\s))(?:lunge|lungenfelder|herz)\s*[,:]?\s+(?=(?:[a-zäöüß-]+\s+){0,3}(?:kardiomegalie|emphysem|"
                       r"infiltrat|pneumoni|stauung|rundherd|atelektase|herzvergrößerung))", re.I)
# Gelenke mit Seite nach Komma („…, Knie links geringe Gonarthrose“): Satzgrenze, das Wort bleibt (regionswort_weg streicht es)
_AN_GELENK = re.compile(r",\s+(?=(?:schulter|hüfte|knie|ellbogen|hand|handgelenk|sprunggelenk|fuß|vorfuß|schultergelenk|hüftgelenk|"
                        r"kniegelenk)\s+(?:rechts|links|beidseits|bds\.?)\s*[,:]?\s+(?:gering|leicht|mäßig|mittel|deutlich|hochgrad|"
                        r"ausgeprägt|beginnend|[A-ZÄÖÜ][a-zäöüß-]+(?:ose|itis|fraktur|erguss)))", re.I)


def _ansage_an(kuerzel):
    return ng.ansage_ueberall_an(kuerzel)


def _an_passt(wort):
    """Ansagewort gehört zu einer Untersuchung/Teilregion dieses Auftrags? (fremde Region → kein Teilen, nie raten)"""
    reg = cv.regionen(wort)
    return bool(reg) and any(reg & cv.regionen(t) for t in _AN_TITEL.get())


def _an_titel_setzen(intern):
    titel = [z[3:].strip() for z in str(intern or "").split("\n") if z.startswith("## ")]
    return tuple(t for t in titel if t.lower().rstrip(":") not in ("befund", "ergebnis"))


def _an_mehrteilig():
    """Mehr als eine Untersuchung oder Gesamt-Wirbelsäule (HWS/BWS/LWS in einem Abschnitt)?"""
    t = _AN_TITEL.get()
    return len(t) > 1 or any(len(cv.regionen(x) & {"hws", "bws", "lws"}) > 1 for x in t)


def _an_schneiden(s):
    """Ein Satz → [(„ansage“|„funktion“|„text“, Text)] (siehe oben)."""
    out, pos = [], 0
    ende_vor = -1                                      # Ende der vorigen Ansage (Aufzählung „HWS, BWS, LWS“)
    for m in _AN_PHRASE.finditer(s):
        if m.start() < pos or not _an_passt(m.group("wort")):
            continue
        links, rechts = s[:m.start()].rstrip(), s[m.end():]
        wort = m.group("wort")
        haupt = bool(re.search(r"hemithorax|übersicht", wort, re.I))
        fkt = bool(m.group("fkt") or m.group("fkt2"))
        l_zeichen = not links or links[-1] in ",;:.–-" or (ende_vor >= 0 and not s[ende_vor:m.start()].strip(" ,;:."))
        if not l_zeichen and (_AN_LINKS_NIE.search(links) or not _AN_NOMEN_LINKS.search(links.split()[-1])):
            continue
        r_zeichen = re.match(r"\s*[,:;.](?=\s|$)[\s,:;.]*", rechts)
        rest = rechts[r_zeichen.end():] if r_zeichen else rechts.lstrip()
        n = _AN_PHRASE.match(rest)
        if n is not None and not n.group("fkt") and (not r_zeichen or re.match(r"\s*(?:,|und\b|sowie\b|$)", rest[n.end():])):
            continue                                   # Aufzählung „HWS, BWS und LWS unauffällig“ – keine Ansage
        if not r_zeichen and rest and _AN_NORMAL.match(rest) and (not links or (l_zeichen and ende_vor != m.start())):
            if links:                                  # „…, Beckenübersicht unauffällig“ → eigener Satz, Wort bleibt
                out.append(("text", s[pos:m.start()]))
                pos = m.start()
            if fkt:
                out.append(("funktion", wort))
                out.append(("text", wort + " " + rest))
                return out
            continue
        if not rest.strip(" .,;:"):                    # am Satzende: „…, knöcherner Hemithorax.“
            if links and not (haupt and not m.group("seite")):
                continue
        elif r_zeichen:
            if not l_zeichen and not haupt:
                continue                               # „Osteochondrose LWS, geringe …“ = Ortsangabe
            if re.match(r"(?:und|sowie|oder)\b", rest, re.I):
                continue
        else:
            if _AN_RECHTS_NIE.match(rest) or not (_AN_ADJ.match(rest) or re.match(r"[A-ZÄÖÜ][a-zäöüß]|\d", rest)):
                continue
        if s[pos:m.start()].strip(" ,;:."):
            out.append(("text", s[pos:m.start()]))
        if fkt:
            out.append(("funktion", wort))
        out.append(("ansage", wort + (m.group("seite") or "")))
        pos = len(s) - len(rest)
        ende_vor = pos
    if s[pos:].strip(" ,;:."):
        out.append(("text", s[pos:]))
    return out


_AN_FKT_REST = re.compile(r"^\s*(?:mit|incl\.?|inkl\.?|inklusive|und|plus)\s+(?:den\s+)?f[iu]nktions?-?\s*aufnahmen?\s*[,:;.]\s*(?=\S)", re.I)


def _an_gross(x):
    x = re.sub(r"[\s,;:]+$", "", x.strip(" ,;:")).strip()
    return x[:1].upper() + x[1:] + ("" if x[-1:] in ".!?" else ".") if x else ""


def _an_satz(wort):
    w = re.sub(r"übersicht", "", wort, flags=re.I).strip()
    w = w.upper() if len(w) == 3 else w[:1].upper() + w[1:]
    return w.rstrip(".") + "."


_AN_REST_NORMAL = re.compile(r",\s+(?=(?:(?:" + _AN_WORT + r")(?:,\s+|\s+(?:und|sowie)\s+|\s+)){1,4}(?:ansonsten\s+|sonst\s+)?"
                             r"(?:unauffällig\w*|o\.?\s?b\.?|regelrecht|normal)\.?\s*$)", re.I)


def _an_kette(s):
    """Komma-Kette mehrerer Diagnosen → je Aussage ein Satz (auch im Befund), Wortlaut wie diktiert."""
    s = re.sub(r",\s+(?=(?:sowie|und)\s)", " ", s)
    ganz = ng.ergebnisrelevant_nb(s)
    m = _AN_REST_NORMAL.search(s)                      # „…, BWS und LWS unauffällig“ = eigener Satz (sonst nähme die
    if m and s[:m.start()].strip(" ,"):                # Normal-Bestätigung den Befund davor mit)
        return _an_kette(s[:m.start()]) + [_an_gross(s[m.end():])]
    out = [_an_gross(y) for x in ng.ergebnis_einheiten(s, listhesis=True)
           for y in (ng.diagnose_grenzen(x.rstrip()) if "(" not in x else [x])]
    if ganz and len(out) > 1:
        _AN_EINHEIT.set(_AN_EINHEIT.get() | {ng._norm(x) for x in out if not re.match(r"(?:kein\w*|ohne|nicht)\b", x, re.I)})
    return out


def ansage_teilen(s):
    """Befundsatz → Sätze mit eigenen Ansage-Sätzen („BWS.“). Ohne Ansage bleibt der Satz Zeichen für Zeichen gleich;
    bei mehreren Untersuchungen/Gesamt-Wirbelsäule wird eine Komma-Kette mit verschiedenen Zielen auch ohne Ansage geteilt."""
    funktion = _AN_FKT_REST.match(s)
    if funktion:                                       # „Mit Funktionsaufnahmen, geringe …“ = Rest einer Ansage
        s = s[funktion.end():]
        s = s[:1].upper() + s[1:]
    s = _AN_ORGAN.sub("", s) if any(re.search(r"thorax", t, re.I) for t in _AN_TITEL.get()) else s
    s = s[:1].upper() + s[1:]
    teile = _an_schneiden(s)
    kette = any(art == "funktion" or (art == "ansage" and _an_mehrteilig()) for art, _x in teile)
    out = ["Mit Funktionsaufnahmen."] if funktion else []
    for art, x in teile:
        if art == "funktion":
            out.append(_an_gross(x + " mit Funktionsaufnahmen"))
        elif art == "ansage":
            if _an_mehrteilig():
                out.append(_an_satz(x))
        elif len(teile) == 1 and not kette and not funktion:
            y = [_an_gross(z) for z in _AN_GELENK.split(s)] if len(_AN_TITEL.get()) > 1 else [s]
            y = y if len(y) > 1 else [s]
            if len(y) == 1 and (_an_mehrteilig() or ng.funktion_auffaellig(s)):       # ohne Ansage: Kette mit Zielen in verschiedenen Regionen
                k = _an_kette(s)
                if len(k) > 1 and any(ng.funktion_auffaellig(z) for z in k):
                    out += k
                    continue
                ziele = {frozenset(ng.wirbel_region(z) or ng.thorax_organ(z)) for z in k} - {frozenset()}
                y = k if len(k) > 1 and len(ziele) > 1 else [s]
            out += y
        else:
            out += _an_kette(_an_gross(x)) if kette or funktion else [_an_gross(x)]
    return out


def _lauf_teilen(s):
    ohne_abk = re.sub(r"(?<![\wäöüß])(?:ca|bzw|re|li|bds|max|z\.\s?B|z\.\s?n|v\.\s?a|o\.\s?B|Pat|Dr|Abb|vs|ggf|evtl)\.", "", s, flags=re.I)
    if re.search(r"[.,;:!?]\s", ohne_abk.rstrip(".!? ")) or len(s.split()) < 14:
        return [s]
    w = s.rstrip(".!? ").split()
    teile, akt = [], [w[0]]
    for i in range(1, len(w)):
        vor, x = w[i - 1], w[i]
        grenze = ((vor[:1].isupper() and vor.lower() not in _LAUF_NICHT and not vor[-1:].isdigit())
                  or (_LAUF_SEITE.match(vor) and any(w[:1].isupper() for w in akt[1:]))) \
            and len(akt) >= 3 and (_LAUF_GRAD.match(x) or _LAUF_DIAG.match(x))
        if grenze:
            teile.append(akt)
            akt = []
        akt.append(x)
    teile.append(akt)
    if len(teile) < 2:
        return [s]
    out = []
    for t in teile:
        x = " ".join(t)
        out.append(x[0].upper() + x[1:] + ".")
    return out


def saetze(text, teilen=True):
    """Diktat-Abschnitt → Sätze (STT-Wörter „Punkt“/„Doppelpunkt“/„Komma“ als Zeichen; Befehle beginnen nach einer
    Abkürzung wie „li.“ trotzdem einen eigenen Satz)."""
    # kaiscribe-t1-punkt-n1: Transcribe 1 VERBATIM schreibt auch „Skoliose Punkt.“ – das ließ _PUNKT_WORT stehen
    t = br.stt_woerter(" ".join((text or "").split()))
    t = _DOPPELPUNKT.sub(":", _PUNKT_WORT.sub(".", _KOMMA_WORT.sub(",", t)))
    t = klammer_befehle(stt_nb(hoerfehler(t)))                  # kaiscribe-uebung-korrekturen-20261220-rh9
    t = _ZEILE_WORT.sub(lambda m: ". " if m.end() < len(t) else ".", t).replace(".. ", ". ")
    t = _nr_fugen(t)                    # kaiscribe-senf-korrigieren-pruefzeile-n1: „Senf.2“, „korrigiere.3“, „Senf Punkt 2“
    out = []
    for a, e in br.saetze_mit_lage(t, ordinal=True):
        for teil in _TRENN.split(t[a:e]):
            s = teil.strip()
            if s:
                # kaiscribe-ergebnis-aufzaehlung-n1: nach gesprochenem „Punkt“/„neue Zeile“ beginnt der Satz groß
                # („… Patella. etwas aufgeklappter …“ stand sonst klein im Befund)
                s = s[0].upper() + s[1:] if s[0].islower() else s
                for s0 in _eigener_punkt(s):    # kaiscribe-rh76-n1: Ulna-Variante eigener Satz
                    for s1 in _befehle_trennen(s0):   # „korrigiere 2 … korrigiere 3 …“ → je Befehl ein Satz
                        b1 = befehl(s1)
                        an_ = teilen and _AN_TITEL.get() and _ansage_an(_LAUF_KUERZEL.get())
                        if an_ and b1 is not None and b1.art == "funktion" and b1.wort and _an_mehrteilig():
                            out += [s1, _an_satz(b1.wort)]     # „LWS mit Funktionsaufnahmen.“ sagt auch die LWS an
                            continue
                        vor = ansage_teilen(s1) if an_ and b1 is None and ergebnis_kopf(s1) is None else [s1]
                        for s2 in vor:
                            for s in (_lauf_teilen(s2) if befehl(s2) is None and _lauf_an() else [s2]):   # RH20
                                out.extend(_senf_am_ende(s))
    return out


# kaiscribe-senf-korrigieren-pruefzeile-n1 (Georg 20.12.2026, Übung 18.12. Hand: „Korrigiere Senf 2: …“ → STT „beim Senf.2 …“,
# „korrigiere.3 …“): Nummer nach Senf/Punkt/korrigiere über einen STT-Punkt hinweg zusammenziehen; „korrigiere Senf 2. Text“
# → „korrigiere Senf 2: Text“; mehrere Nummern-Befehle in EINEM Satz trennen.
_NR = r"(?:\d{1,2}|eins|ein|einen|zwei|zwo|drei|vier|fünf|fuenf|sechs|sieben|acht|neun|zehn|elf|zwölf|zwoelf)"
_NR_FUGE = re.compile(r"(?<![\wÄÖÜäöüß])(korrigier\w*|ersetz\w*|streich\w*|lösch\w*|loesch\w*|entfern\w*|beim|senf+|semp?f|"
                      r"vorschlag|punkt)\s*[.,]\s*(?=" + _NR + r"(?![\wÄÖÜäöüß]))",
                      re.I)
_NR_DOPPEL = re.compile(r"(?<![\wÄÖÜäöüß])((?:korrigier\w*|ersetz\w*|beim)\s+(?:(?:den\s+)?(?:senf+|semp?f|vorschlag|punkt)\s*)?"
                        + _NR + r")\s*\.\s+(?=\S)", re.I)
_NR_INNEN = re.compile(r"(?<=[\wÄÖÜäöüß).,;])\s+(?=(?:korrigier\w*|beim\s+(?:senf+|semp?f|vorschlag|punkt))\s+"
                       r"(?:(?:den\s+)?(?:senf+|semp?f|vorschlag|punkt)\s*)?" + _NR + r"(?![\wÄÖÜäöüß]))", re.I)


def _nr_fugen(t):
    t = _NR_FUGE.sub(lambda m: m.group(1) + " ", t)
    return _NR_DOPPEL.sub(lambda m: m.group(1) + ": ", t)


def _befehle_trennen(s):
    roh = [x.strip() for x in _NR_INNEN.split(s) if x.strip()]
    teile = []
    for x in roh:                             # „Korrigiere | beim Senf 2 …“ → ein Befehl (nur das Verb davor)
        if teile and re.fullmatch(r"(?:bitte\s+)?(?:korrigier\w*|ersetz\w*|ändere|aendere|korrektur)", teile[-1].strip(" ,.;:"), re.I):
            teile[-1] = teile[-1].strip(" ,.;:") + " " + x
        else:
            teile.append(x)
    if len(teile) < 2:
        return [teile[0]] if teile else [s]
    out = []
    for i, x in enumerate(teile):
        if i < len(teile) - 1:                # „… mit Zysten und korrigiere 3 …“ → Bindewort gehört zu keinem Befehl
            x = re.sub(r"[\s,;]+(?:und|sowie|dann|danach|bitte)$", "", x, flags=re.I).rstrip(",; ")
        x = x[0].upper() + x[1:]
        out.append(x if (x[-1] in ".!?" or i == len(teile) - 1) else x + ".")
    return out


# kaiscribe-rh76-n1 (Georg 19.12.2026, Übung RH76 + Nachtrag 1 „Ulna-Minus-Variante = EIGENER nummerierter Punkt“): eine
# ohne Satzpunkt angehängte Ulna-Minus/Plus-Variante („… Rissbildung des skapholunären Ligaments Ulna minus Variante mit
# -5 mm“) ist ein eigener Satz – damit eigener Befundsatz und eigener Ergebnis-Punkt.
_EIGENER_PUNKT = re.compile(r"(?<=[\wäöüß)])[\s,;]+(?:und\s+|sowie\s+)?(?=[Uu]lna[\s-]+(?:[Mm]inus|[Pp]lus)[\s-]*[Vv]ariante)|"
                            # Nachtrag 3 (RH85): „Tendinosezeichen der Supraspinatussehne, geringgradige Kalzifikationen …“
                            r"(?<=[Ss]ehne),\s*(?:und\s+|sowie\s+)?(?=(?:\w+(?:gradige?|e)\s+)?(?:[Kk]alzifikation|[Vv]erkalkung))")


def _eigener_punkt(s):
    teile = [x.strip() for x in _EIGENER_PUNKT.split(s) if x.strip()]
    if len(teile) < 2:
        return [s]
    out = []
    for i, x in enumerate(teile):
        x = x[0].upper() + x[1:]
        out.append(x if (x[-1] in ".!?" or i == len(teile) - 1) else x + ".")
    return out


@dataclass
class Befehl:
    art: str
    alt: str = ""
    neu: str = ""
    wort: str = ""
    seite: str = ""
    text: str = ""
    roh: str = ""
    nummern: tuple = ()
    regionen: frozenset = frozenset()
    einarbeiten: bool = False      # „Vorschlag … einarbeiten“ (Art wie beim Übernehmen: senf_nr/senf_alle/senf_ausser/…)


def _zahl(w):
    w = (w or "").strip().lower()
    if w.isdigit():
        return int(w)
    return (regeln().get("zahlwoerter") or {}).get(w)


def _ohne_schluss(s):
    return re.sub(r"[\s.!?;,]+$", "", " ".join((s or "").split()))


# kaiscribe-vorschlag-einarbeiten-n1 (Georg 25.12.2026 „Ich hätte gerne eine option wo du den text auch mitänderst“):
# „Vorschlag (2) einarbeiten“ = dieselben Sprachmuster wie „… übernehmen“ (Nummern, „außer“, „ohne …“, „in den Befund“,
# STT-Schreibweisen „Senf“/„Semf“), nur mit anderem Verb – deshalb hier EINMAL auf „übernehmen“ zurückgeführt.
def _einarbeiten_als_uebernehmen(s):
    """„Vorschlag 2 einarbeiten“ / „Arbeite den Vorschlag 2 ein“ → „Vorschlag 2 übernehmen“ (sonst "")."""
    c = regeln().get("senf_einarbeiten") or {}
    if not c.get("verb"):
        return ""
    m = re.match(c["vorne"], s, re.I)
    if m:
        kern = " ".join(m.group("was").split()) + " übernehmen"
    else:
        if not re.match(c["anfang"], s, re.I):
            return ""
        kern, n = re.subn(c["verb"], " übernehmen", s, count=1, flags=re.I)
        if not n:
            return ""
    return re.sub(r"^(?:bitte\s+)?(?:alle[nr]?\s+)?(?=(?:den|die|das|ganz|gesamt|senf|semp?f|vorschl))|\balle\s+(?=übernehmen)", "",
                  kern, flags=re.I)


_NERV_TITEL = re.compile(r"(?m)^##.*(?:nerv|plexus)", re.I)


def befehl(satz) -> Optional[Befehl]:
    """Ein Satz → Befehl oder None (dann ist es ein Befundsatz). Nur der GANZE Satz ist ein Befehl."""
    s = _ohne_schluss(satz)
    if not s:
        return None
    ein = _einarbeiten_als_uebernehmen(s)
    if ein:
        b = befehl(ein)
        if b is not None and b.art in _SENF_ARTEN:
            b.einarbeiten = True
            return b
    m_ = regeln()["befehle"]
    for art in ("notiz", "titel", "nur_text", "pruef_weg", "punkt_streichen", "punkt_weg", "senf_ohne_teil", "senf_ohne_teil2",
                "senf_ausser", "senf_ausser2", "punkt_korrigieren", "punkt_korrigieren_bei", "punkt_korrigieren_kurz",
                "streiche_ersetze", "streiche_letzten", "streiche_wort", "streiche_text", "rueckgaengig", "seite_wechseln", "seite",
                "zur_korrektur", "direkt_vidieren", "neu_ordnen", "fertig", "senf_nr", "senf_alle", "senf_falsch", "satz_falsch",
                "unveraendert", "funktion",
                "korrigiere", "ersetze", "statt"):
        if art not in m_:
            continue
        m = re.match(m_[art], s, re.I)
        if not m:
            continue
        g = m.groupdict()
        b_neu = _befehl_senf_punkt(art, g)          # kaiscribe-senf-korrigieren-pruefzeile-n1
        if b_neu is not None:
            if b_neu is _KEIN:
                continue
            return b_neu
        if art in ("senf_nr", "senf_falsch", "satz_falsch"):   # Teil B §8 / Satz-Bibliothek „Satz N falsch“
            n = tuple(x for x in (_zahl(g.get("nr")), _zahl(g.get("nr2"))) if x)
            return Befehl(art, nummern=n) if n else None
        if art == "unveraendert":                         # Teil B §9: „Unverändert zur Voruntersuchung“ / „Knie unverändert“
            r = (g.get("region") or "").strip()
            if re.search(r"vergleich|vorunters|voraufn|vorbefund", r, re.I):
                r = re.sub(r"^.*?(?:vergleich\s+(?:zur|zu\s+der)\s+\S+)\s*", "", r, flags=re.I).strip()
            if not r or r.lower() in ("im", "befund", "der befund", "alles", "sonst", "im übrigen", "im uebrigen", "rest",
                                    "im wesentlichen", "insgesamt", "der befund im wesentlichen", "befund im wesentlichen"):
                return Befehl(art)
            if len(r.split()) > 4:
                return None
            reg = cv.regionen(r)
            if not reg:                                    # „Gelenkspalt unverändert“ ist ein Befundsatz
                return None
            return Befehl(art, regionen=frozenset(reg), wort=r)
        if art == "notiz":
            t = (g.get("text") or "").strip(" :,")
            return Befehl("notiz", text=t[:1].upper() + t[1:]) if t else None
        if art == "streiche_wort":
            w = (g.get("wort1") or g.get("wort2") or "").strip(" -")
            if not w or w.lower() in ("letzten", "letzte", "den letzten"):
                continue
            return Befehl("streiche_wort", wort=w)
        if art == "seite":
            return Befehl("seite", seite=g["seite"].lower())
        if art == "funktion":                             # Nachtrag 1 (Georg 18.12.2026): Titel-Zusatz, kein Befundsatz
            return Befehl("funktion", wort=(g.get("region") or g.get("region2") or "").lower())
        if art == "titel":                                # kaiscribe-rh76-n2 Nachtrag 5.3 (Georg 19.12.2026, RH36)
            t = (g.get("text") or "").strip(" :,.")
            return Befehl("titel", text=t) if t else None
        if art in ("korrigiere", "ersetze", "streiche_ersetze"):
            return Befehl("ersetzen", alt=g["alt"].strip(), neu=g["neu"].strip())
        if art == "statt":
            return Befehl("statt", roh=g["roh"].strip())
        return Befehl(art)
    return None


_KEIN = object()
_EINHEIT_VORN = re.compile(r"^(?:mm|cm|ml|%|°|grad|prozent|mal|x|ebenen?|jahre?n?|wochen|monate?n?)(?![\wäöüß])", re.I)
_SCHREIBE = re.compile(r"(?:^|\s)(?:und\s+)?(?:schreibe|schreib|schreiben|stattdessen|statt\s+dessen)\s*:?\s+", re.I)


def _neu_text(t):
    """Diktierter Ersatztext: „… und schreibe gering arthrotische …“ → was nach „schreibe“ kommt (Georg 18.12. Hand)."""
    t = " ".join((t or "").split()).strip(" :,;-")
    teile = _SCHREIBE.split(t)
    if len(teile) > 1 and teile[-1].strip():
        t = teile[-1].strip(" :,;-")
    return (t[:1].upper() + t[1:]) if t else ""


def _befehl_senf_punkt(art, g):
    """Neue Befehle (Georg 20.12.2026) → Befehl | _KEIN (Muster passt, ist aber kein Befehl) | None (andere Art)."""
    if art == "pruef_weg":
        return Befehl("pruef_weg")
    if art in ("punkt_streichen", "punkt_weg"):
        n = tuple(x for x in (_zahl(g.get("nr")), _zahl(g.get("nr2"))) if x)
        return Befehl("punkt_streichen", nummern=n, wort="senf" if g.get("senf") else "punkt") if n else _KEIN
    if art in ("senf_ausser", "senf_ausser2"):
        n = tuple(x for x in (_zahl(g.get("nr")), _zahl(g.get("nr2"))) if x)
        return Befehl("senf_ausser", nummern=n) if n else _KEIN
    if art in ("senf_ohne_teil", "senf_ohne_teil2"):
        n, teil = _zahl(g.get("nr")), (g.get("teil") or "").strip(" ,.:;")
        if not n or not teil or _zahl(re.sub(r"^(?:punkt|nummer|nr\.?)\s*", "", teil, flags=re.I)):
            return _KEIN                   # „Senf ohne 2 übernehmen“ → senf_ausser
        return Befehl("senf_ohne_teil", nummern=(n,), wort=teil)
    if art in ("punkt_korrigieren", "punkt_korrigieren_bei", "punkt_korrigieren_kurz"):
        n = _zahl(g.get("nr"))
        neu = _neu_text(g.get("neu"))
        if not n or not neu:
            return _KEIN
        senf = bool(g.get("senf"))
        if not senf and not g.get("punkt"):            # bare Zahl („korrigiere 3 pankarpale …“): nur „korrigiere“, kein Maß
            verb = (g.get("verb") or "").lower()
            if not (verb.startswith("korrig") or g.get("sep") or g.get("sep2")) or _EINHEIT_VORN.match(neu) \
                    or re.search(r"(?<![\wäöüß])(?:statt|anstatt|anstelle)(?![\wäöüß])", neu, re.I):
                return _KEIN
        return Befehl("punkt_korrigieren", nummern=(n,), neu=neu, wort="senf" if senf else "punkt")
    if art == "streiche_text":
        w = (g.get("alt") or "").strip(" -,.:;")
        if not w or re.search(r"(?:^|\s)(?:letzte[nr]?)(?:\s|$)|satz$", w, re.I):
            return _KEIN
        return Befehl("streiche_text", alt=w)
    return None


def ergebnis_kopf(satz):
    """„Ergebnis: Mäßige Gonarthrose.“ → „Mäßige Gonarthrose.“ (sonst None)."""
    m = re.match(regeln()["befehle"]["ergebnis_kopf"], " ".join((satz or "").split()), re.I)
    if not m:
        return None
    r = m.group("rest").strip()
    return (r[:1].upper() + r[1:]) if r else None


# ───────────────────────────── Grad-Wörter ─────────────────────────────
_SUFFIX = r"(e|er|en|es|em)?"


def _grad_tabelle():
    t = []
    for stufe, g in sorted(regeln()["grade"].items()):
        for f in g["formen"]:
            t.append((f.lower(), int(stufe)))
    return sorted(t, key=lambda x: -len(x[0]))


def grad_wort(token):
    """Token → (Stufe 1–3, Grundform, Endung) oder None. „Geringgradige“ → (1, 'geringgradig', 'e')."""
    w = (token or "").lower()
    for form, stufe in _grad_tabelle():
        m = re.fullmatch(re.escape(form) + _SUFFIX, w)
        if m:
            return stufe, form, m.group(1) or ""
    return None


def grad_form(stufe, alt_token):
    """Grad-Wort in der Form des alten Tokens: „geringgradige“ + 2 → „mäßiggradige“, „geringe“ + 3 → „hochgradige“."""
    g = grad_wort(alt_token)
    endung = g[2] if g else ""
    gradig = bool(g) and g[1].endswith("gradig")
    stamm = regeln()["grade"][str(stufe)]["stamm"]
    if stufe == 3:
        neu = "hochgradig"
    elif gradig:
        neu = stamm + "gradig"
    else:
        neu = stamm
    neu += endung
    return neu[:1].upper() + neu[1:] if alt_token[:1].isupper() else neu


_WORT = re.compile(r"[A-Za-zÄÖÜäöüß][\wÄÖÜäöüß-]*")


def grade_in(text):
    """[(start, ende, stufe)] der Grad-Wörter im Text."""
    return [(m.start(), m.end(), g[0]) for m in _WORT.finditer(text or "") for g in [grad_wort(m.group(0))] if g]


# ───────────────────────────── Finden (STT-tolerant) ─────────────────────────────
def _falten(s):
    s = (s or "").lower()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def finden(text, such, nr=None):
    """Stellen von such im Text → [(a, e)]. Erst wörtlich (ohne Groß/klein), dann ein einzelnes Wort über den Stamm
    („geringe“ trifft „geringgradige“, Grad-Wörter über die Stufe), dann unscharf über Wortfenster (≥ 0,82).
    nr = gewünschte Fundstelle (Markierung) – wird nur beim wörtlichen Treffer genutzt."""
    such = " ".join((such or "").split()).strip(" .,:;")
    if not such or not text:
        return []
    if nr is not None:                     # Markierung: genau dieser Text, die nr-te Fundstelle (wie die Oberfläche zählt)
        wo = [(m.start(), m.end()) for m in re.finditer(re.escape(such), text)]
        if 0 <= nr < len(wo):
            return [wo[nr]]
    wo = [(m.start(), m.end()) for m in re.finditer(re.escape(such), text, re.I)]
    if wo:
        if nr is not None and 0 <= nr < len(wo):
            return [wo[nr]]
        return wo
    worte = [(m.start(), m.end(), m.group(0)) for m in _WORT.finditer(text)]
    if " " not in such:
        g = grad_wort(such)
        if g:
            return [(a, e) for a, e, w in worte if (grad_wort(w) or (0,))[0] == g[0]]
        stamm = re.sub(_SUFFIX + "$", "", such.lower())
        if len(stamm) >= 4:
            k = [(a, e) for a, e, w in worte if w.lower().startswith(stamm)]
            if k:
                return k
    ziel = _falten(such)
    n = max(1, len(ziel.split()))
    beste, liste = 0.0, []
    for laenge in {max(1, n - 1), n, n + 1}:
        for i in range(0, max(0, len(worte) - laenge + 1)):
            a, e = worte[i][0], worte[i + laenge - 1][1]
            q = difflib.SequenceMatcher(None, _falten(text[a:e]), ziel).ratio()
            if q >= 0.82:
                liste.append((q, a, e))
                beste = max(beste, q)
    liste = [(a, e) for q, a, e in sorted(liste, reverse=True) if q >= beste - 1e-9]
    # überlappende Fenster derselben Stelle zusammenfassen
    out = []
    for a, e in liste:
        if not any(a < e2 and a2 < e for a2, e2 in out):
            out.append((a, e))
    return out


def _ersetzen_text(text, a, e, neu):
    alt = text[a:e]
    if neu.endswith(".") and text[e:e + 1] == ".":
        neu = neu[:-1]
    if grad_wort(alt) and grad_wort(neu.split()[0] if neu.split() else ""):
        g_neu = grad_wort(neu.split()[0])
        rest = " ".join(neu.split()[1:])
        neu = grad_form(g_neu[0], alt) + (" " + rest if rest else "")
    elif alt[:1].isupper() and neu[:1].islower() and (a == 0 or text[:a].rstrip()[-1:] in ("", ".", ":", "\n")):
        neu = neu[:1].upper() + neu[1:]
    elif alt[:1].islower() and neu[:1].isupper() and a > 0 and text[:a].rstrip()[-1:] not in (".", ":", "\n"):
        if not (len(neu) > 1 and neu[1:2].isupper()):
            neu = neu[:1].lower() + neu[1:]
    return text[:a] + neu + text[e:]


# ───────────────────────────── Seite ─────────────────────────────
_SEITE_WORT = re.compile(r"(?<![\wÄÖÜäöüß])(rechts|links|re\.|li\.|rechte|linke|rechten|linken|rechter|linker|rechtes|linkes|"
                         r"rechtsseitig\w*|linksseitig\w*)(?![\wÄÖÜäöüß])", re.I)


def _seite_tausch(wort, ziel=None):
    w = wort.lower()
    ist_r = w.startswith("re")
    if ziel == "rechts" and ist_r or ziel == "links" and not ist_r:
        return wort
    if w.startswith("rechts"):
        neu = "links" + wort[6:]
    elif w.startswith("links"):
        neu = "rechts" + wort[5:]
    elif w == "re.":
        neu = "li."
    elif w == "li.":
        neu = "re."
    elif w.startswith("recht"):
        neu = "link" + wort[5:]
    else:
        neu = "recht" + wort[4:]
    return neu[:1].upper() + neu[1:] if wort[:1].isupper() else neu


def seite_setzen(intern, ziel=None):
    """Seite in allen Abschnitten mit paariger Region (Titel, Befund, Ergebnis des Abschnitts) auf ziel („rechts“/„links“)
    bzw. tauschen (ziel None). Abschnitte ohne Seite (Becken, WS …) bleiben – „rechts tieferstehend“ ist dort Befund."""
    teile = ng._abschnitte(intern)
    for t in teile:
        if not (cv.regionen(t["titel"]) & cv.PAARIG):
            continue
        t["zeilen"] = [_SEITE_WORT.sub(lambda m: _seite_tausch(m.group(0), ziel), z) for z in t["zeilen"]]
        if ziel in ("rechts", "links") and t["zeilen"] and t["zeilen"][0].strip().startswith("## "):
            # Georg 18.12.2026: „Seite links“ setzt die Seite auch in einen Titel ohne Seite (CAS ohne Seite)
            t["zeilen"][0] = ng.titel_seite_aus_diktat(t["zeilen"][0], [f"{t['titel']} {ziel}"])[0]
    return "\n\n\n".join("\n".join(t["zeilen"]).strip() for t in teile).strip()


# ───────────────────────────── Kopplung Beschreibung ↔ Ergebnis ─────────────────────────────
def _familien(titel):
    reg = cv.regionen(titel or "")
    for f in regeln()["kopplung"]:
        if not f.get("region") or f["region"] in reg:
            yield f


@dataclass
class _Glied:
    zeile: int
    a: int
    e: int
    stufe: int
    ergebnis: bool
    ordnung: tuple            # (Ereignis, Satz) des diktierten Ursprungs; (-1, -1) = eingesetzt (Normaltext/IB Lab)
    abschnitt: int
    seite: str = ""           # kp-evolution-kompakt-n1: „rechts“/„links“ (genau eine Seite im Satz), sonst ""
    hoehe: str = ""           # n6: Wirbelhöhen im Satz („T11 bis L1“), sonst ""


# n6 (Gutachter g1 RH59): „Geringgradige Osteochondrose T11 bis L1. Zweitens mäßiggradige Osteochondrose L2/L3.“ – Grade
# verschiedener Höhen sind keine Widersprüche (vorher wurde T11 bis L1 auf „mäßiggradig“ angeglichen)
_HOEHE = re.compile(r"(?<![A-Za-z])(?:[CTLS]|Th|HWK|BWK|LWK)\s?\d{1,2}(?!\d)")


def _satz_hoehe(satz):
    return " ".join(sorted({re.sub(r"\s", "", m.group(0)).upper() for m in _HOEHE.finditer(satz or "")}))


def _satz_seite(satz):
    """kaiscribe-kp-evolution-kompakt-n1 (KOALA bds., KL 2 rechts / KL 3 links): Seite eines Satzes – nur wenn genau EINE
    Seite genannt ist („Links mäßiggradige …“, „… Gonarthrose rechts …“), sonst ""."""
    s = {("rechts" if m.group(0).lower().startswith("re") else "links") for m in _SEITE_WORT.finditer(satz or "")}
    return next(iter(s)) if len(s) == 1 else ""


def _nach_seite(glieder):
    """Glieder einer Familie → Gruppen, die gekoppelt werden. Nennen die Sätze verschiedene Seiten (bds.-Abschnitt mit
    Grad je Seite), wird je Seite für sich gekoppelt und Sätze ohne Seite bleiben unangetastet – nie ein Grad über die
    Seiten hinweg angleichen. Sonst wie bisher eine Gruppe."""
    seiten = {g.seite for g in glieder if g.seite}
    if len(seiten) < 2:
        return [glieder]
    return [[g for g in glieder if g.seite == s] for s in sorted(seiten)]


# kaiscribe-uebung-korrekturen-1912-n1 (Übung kp RH26 15.12.: „Mäßige STT-Arthrose, beginnende Rhizarthrose.“ → Aufzählung):
# verschiedene Gelenke derselben Familie sind keine Grad-Widersprüche (vorher rote Zeile „Beginnende“ / „Mäßige“)
_GELENK = (("stt", r"\bSTT|skaphotrapez|scaphotrapez"), ("cmc1", r"rhiz|daumensattel|\bCMC\s?1?\b|carpometacarpal"),
           ("rk", r"radiokarpal|radiocarpal"), ("drug", r"\bDRUG\b|radioulnar"),
           ("fp", r"femoropatellar|patellofemoral|retropatellar"), ("pip", r"\bPIP"), ("dip", r"\bDIP"),
           ("mcp", r"\bMCP|metakarpophalang"), ("isg", r"\bISG|iliosakral|sakroiliakal|SI-Gelenk"),
           ("ac", r"\bAC-|akromioklavikular|acromioclavicular"))


def _satz_gelenk(z, g):
    """Gelenk des Satzteils ab dem Grad-Wort bis zum nächsten Komma/Punkt (ein diktierter Satz kann mehrere Gelenke
    nennen: „Mäßige STT-Arthrose, beginnende Rhizarthrose.“); nennt der Teil keins, der ganze Satz."""
    for teil in (re.split(r"[,.;]", z[g.a:])[0],
                 z[max(0, z.rfind(".", 0, g.a) + 1):(z.find(".", g.e) + 1 or len(z))]):
        ks = {k for k, rx in _GELENK if re.search(rx, teil, re.I)}
        if ks:
            return next(iter(ks)) if len(ks) == 1 else ""
    return ""


def _nach_gelenk(t, glieder):
    """Wie _nach_seite, je benanntem Gelenk (STT, Rhizarthrose, DRUG …): nennen die Sätze verschiedene Gelenke, wird je
    Gelenk gekoppelt; Sätze ohne Gelenk bleiben unangetastet. Sonst eine Gruppe wie bisher."""
    gel = {id(g): _satz_gelenk(t["zeilen"][g.zeile], g) for g in glieder}
    ks = {v for v in gel.values() if v}
    if len(ks) < 2:
        return [glieder]
    return [[g for g in glieder if gel[id(g)] == k] for k in sorted(ks)]


def koppeln(intern, herkunft):
    """Kopplung je Abschnitt und Familie (z. B. Gonarthrose ↔ Gelenkspalt-/Osteophyten-Satz): Grad-Wörter angleichen.
    herkunft(satz) → (Ereignis-Nr, Satz-Nr) des diktierten Ursprungs oder None. Gewinner = zuletzt diktiert; im selben
    Diktat-Abschnitt widersprüchlich diktiert → rote Zeile (nichts angleichen). → (intern, gekoppelt_saetze, rot_zeilen)."""
    teile = ng._abschnitte(intern)
    gekoppelt, rot = [], []
    for ti, t in enumerate(teile):
        _ergebnis_aufraeumen(t)
        for f in _familien(t["titel"]):
            glieder, sek = [], None
            for zi, z in enumerate(t["zeilen"]):
                s = z.strip().lower().rstrip(":")
                if s == "## befund":
                    sek = "b"
                    continue
                if s == "## ergebnis":
                    sek = "e"
                    continue
                if zi == 0 or not z.strip() or z.strip().startswith(("## ", "⚠")):
                    continue
                for a, e in br.saetze_mit_lage(z):
                    satz = z[a:e]
                    erg_m = re.search(f["ergebnis"], satz, re.I)
                    if sek == "e" and not erg_m:
                        continue
                    if sek != "e" and not (erg_m or re.search(f["beschreibung"], satz, re.I)):
                        continue
                    gr = grade_in(satz)
                    if not gr:
                        continue
                    h = herkunft(satz)
                    for ga, ge, stufe in gr[:1]:
                        glieder.append(_Glied(zi, a + ga, a + ge, stufe, sek == "e", tuple(h) if h else (-1, -1), ti,
                                              _satz_seite(satz), _satz_hoehe(satz)))
            if len({g.hoehe for g in glieder if g.hoehe}) >= 2:
                continue                        # n6: verschiedene Wirbelhöhen – jeder Grad bleibt wie diktiert
            for gruppe in _nach_seite(glieder):
                for g2 in _nach_gelenk(t, gruppe):
                    _gruppe_koppeln(t, ti, g2, gekoppelt, rot)
    if rot:
        for ti, zeile in rot:
            t = teile[ti]
            erg = next((i for i, z in enumerate(t["zeilen"]) if z.strip().lower().rstrip(":") == "## ergebnis"), None)
            pos = erg if erg is not None else len(t["zeilen"])
            while pos > 1 and not t["zeilen"][pos - 1].strip():
                pos -= 1
            t["zeilen"].insert(pos, zeile)
    out = "\n\n\n".join("\n".join(t["zeilen"]).strip() for t in teile).strip()
    return out, gekoppelt, [z for _ti, z in rot]


def _gruppe_koppeln(t, ti, glieder, gekoppelt, rot):
    """Eine Gruppe Glieder (Familie, ggf. je Seite) angleichen: Gewinner = zuletzt diktiert; im selben Diktat-Abschnitt
    widersprüchlich → rote Zeile (rot), sonst Grad-Wörter angleichen (gekoppelt)."""
    if len({g.stufe for g in glieder}) < 2:
        return
    sieger = max(glieder, key=lambda g: (g.ordnung, g.ergebnis))
    gegen = [g for g in glieder if g.stufe != sieger.stufe and g.ordnung[0] == sieger.ordnung[0]
             and g.ordnung[0] >= 0]
    if gegen:
        z_s, z_g = t["zeilen"][sieger.zeile], t["zeilen"][gegen[0].zeile]
        rot.append((ti, f"{PRUEF}Ergebnis und Beschreibung widersprechen sich im Grad "
                        f"(„{z_s[sieger.a:sieger.e]}“ / „{z_g[gegen[0].a:gegen[0].e]}“) – bitte klären"))
        return
    for g in sorted(glieder, key=lambda g: (g.zeile, -g.a)):
        if g.stufe == sieger.stufe:
            continue
        z = t["zeilen"][g.zeile]
        neu = grad_form(sieger.stufe, z[g.a:g.e])
        t["zeilen"][g.zeile] = z[:g.a] + neu + z[g.e:]
        satz_neu = next((t["zeilen"][g.zeile][a:e] for a, e in br.saetze_mit_lage(t["zeilen"][g.zeile])
                         if a <= g.a < e), "")
        if satz_neu:
            gekoppelt.append(satz_neu.strip())


# kaiscribe-diagnose-beschreibung-n3 (Stufe 5): ein Ergebnispunkt mit EIGENER Diagnose ist keine reine Beschreibung der
# Familie – „Status post Wirbelkörperfraktur LWK 3 mit 40%iger Höhenminderung“ flog neben „Osteochondrose“ (Familie
# Höhenminderung) aus dem Ergebnis.
_EIGENE_DIAGNOSE = re.compile(r"fraktur|impression|status post|zustand nach|\bz\.\s?n\.|prothes|\btep\b|luxation|ruptur|"
                              r"sinter|keilwirbel|spondylolisth|metasta|tumor|zyste|skolio|osteopor|osteopen|blockwirbel|"
                              r"hämangiom|haemangiom|osteonekro|nekrose", re.I)


def _ergebnis_aufraeumen(t):
    """Steht im Ergebnis eines Abschnitts der Ergebnis-Begriff einer Familie (Gonarthrose), fliegen reine
    Beschreibungssätze derselben Familie (Gelenkspalt verschmälert) aus dem Ergebnis – sie bleiben im Befund."""
    ei = next((i for i, z in enumerate(t["zeilen"]) if z.strip().lower().rstrip(":") == "## ergebnis"), None)
    if ei is None:
        return
    erg = [i for i in range(ei + 1, len(t["zeilen"])) if t["zeilen"][i].strip()]
    weg = set()
    for f in _familien(t["titel"]):
        if not any(re.search(f["ergebnis"], t["zeilen"][i], re.I) for i in erg):
            continue
        for i in erg:
            z = t["zeilen"][i]
            if re.search(f["beschreibung"], z, re.I) and not re.search(f["ergebnis"], z, re.I) \
                    and not any(re.search(g["ergebnis"], z, re.I) for g in regeln()["kopplung"]) \
                    and not _EIGENE_DIAGNOSE.search(z):
                weg.add(i)
    if weg and len(weg) < len(erg):
        t["zeilen"] = [z for i, z in enumerate(t["zeilen"]) if i not in weg]


_STOPP = {"darstellung", "skelettabschnitte", "skelettanteile", "abschnitte", "befund", "ergebnis", "stellung"}
_NORMAL_WORT = re.compile(r"\b(?:normal\w*|regelrecht\w*|unauffällig\w*|kein\w*|altersentsprechend\w*|"
                          r"allseits|glatt\w*|regulär\w*|ordnungsgemäß\w*)\b", re.I)


def _nomen(satz):
    return [w for w in re.findall(r"\b[A-ZÄÖÜ][a-zäöüß]{5,}\w*", satz or "") if w.lower() not in _STOPP]


def normalsatz_ersetzen(intern, diktiert):
    """Diktierter Satz ohne Treffer im Widerspruchs-Katalog (steht am Ende des Befunds): teilt er ein Hauptwort mit
    GENAU EINEM Normalsatz desselben Abschnitts („Gelenkspalt medial gering verschmälert.“ ↔ „Der Gelenkspalt ist
    allseits normal weit.“), ersetzt er diesen Normalsatz an seiner Stelle (Georg: „ersetzt Normalsatz“)."""
    teile = ng._abschnitte(intern)
    # kaiscribe-ursula-1812-rh23-rh30-text-n1 (Ursula 18.12., RH 23): ein ANDERER diktierter Satz ist nie „Normalsatz“ –
    # „Keine Nachweis einer periprothetischen Fraktur.“ ersetzte den vorher diktierten „Kein Nachweis von Lockerungszeichen
    # und … Materialbruch.“ (gemeinsames Hauptwort „Nachweis“), der Satz ging verloren (Georg: nichts Diktiertes verloren)
    alle_d = {x.strip() for x in diktiert if x and x.strip()}
    leer = {"bereich"} if ng._uebungstexte_an() else set()      # „im Bereich des …“ ist kein gemeinsames Thema (nur Übung)
    for t in teile:
        bef = []
        sek = None
        for zi, z in enumerate(t["zeilen"]):
            s = z.strip().lower().rstrip(":")
            if s in ("## befund", "## ergebnis"):
                sek = s
                continue
            if zi and z.strip() and sek != "## ergebnis" and not z.strip().startswith(("## ", "⚠")):
                bef.append(zi)
        for d in diktiert:
            d = d.strip()
            if not d or not br.has_pathology(d):
                continue
            wo = next(((zi, z.find(d)) for zi in bef for z in [t["zeilen"][zi]] if d in z), None)
            if wo is None:
                continue
            n_d = [w.lower() for w in _nomen(d) if w.lower() not in leer]
            treffer = []
            for zi in bef:
                z = t["zeilen"][zi]
                for a, e in br.saetze_mit_lage(z):
                    x = z[a:e]
                    if x.strip() == d or x.strip() in alle_d or not _NORMAL_WORT.search(x) or br.has_pathology(x):
                        continue
                    n_x = [w.lower() for w in _nomen(x)]
                    if any(a_ == b_ or (len(b_) >= 8 and a_.startswith(b_)) for a_ in n_d for b_ in n_x):
                        treffer.append((zi, a, e))
            if len(treffer) != 1:
                continue
            zi_n, a, e = treffer[0]
            # erst den diktierten Satz an seiner alten Stelle weg, dann an die Stelle des Normalsatzes
            zi_d, i_d = wo
            if zi_d == zi_n and i_d < a:
                continue                         # steht schon vor dem Normalsatz (ersetzt) – nichts tun
            z = t["zeilen"][zi_n]
            t["zeilen"][zi_n] = z[:a] + d + z[e:]
            z2 = t["zeilen"][zi_d]
            i2 = z2.rfind(d)
            if i2 >= 0 and not (zi_d == zi_n and z2.find(d) == i2):
                t["zeilen"][zi_d] = re.sub(r"[ \t]{2,}", " ", z2[:i2] + z2[i2 + len(d):]).rstrip()
    return "\n\n\n".join("\n".join(x["zeilen"]).strip() for x in teile).strip()


# ───────────────────────────── Befund (b) → intern ─────────────────────────────
def intern_aus_text(text):
    """Angezeigter Befund (ggf. Ergebnis (b) am Schluss) → intern (je Abschnitt ein Ergebnis), z. B. nach Änderung von
    Hand. Punkte → Abschnitte: gleiche Zahl 1:1, sonst über die Region des Punkts, sonst der letzte Abschnitt."""
    if not ng.ist_b(text or ""):
        return (text or "").strip()
    zeilen = text.split("\n")
    ei = max(i for i, z in enumerate(zeilen) if z.strip().lower().rstrip(":") == "## ergebnis")
    punkte, rest = [], []
    for z in zeilen[ei + 1:]:
        if not z.strip():
            continue
        if ng._NUM.match(z) or not punkte:
            punkte.append(ng._NUM.sub("", z.strip()))
        else:
            rest.append(z.strip())
    teile = ng._abschnitte("\n".join(zeilen[:ei]).rstrip())
    zuordnung = [[] for _ in teile]
    for k, p in enumerate(punkte):
        if len(punkte) == len(teile):
            zuordnung[k].append(p)
            continue
        reg = cv.regionen(p) | cv.inhalt_regionen(p)[0]
        ziel = next((i for i, t in enumerate(teile) if reg & cv.regionen(t["titel"])), None)
        zuordnung[ziel if ziel is not None else len(teile) - 1].append(p)
    out = []
    for t, pk in zip(teile, zuordnung):
        z = "\n".join(t["zeilen"]).rstrip()
        if pk:
            z += "\n\n## Ergebnis\n" + "\n".join(pk)
        out.append(z)
    if rest and out:
        out[-1] += "\n" + "\n".join(rest)
    return "\n\n\n".join(out).strip()


# ───────────────────────────── Ordi-Wortlaut (Teil B §8/§9) ─────────────────────────────
def standardisieren(satz, teil=None, region=None, seite=None, bib=None):
    """Satz → (Ordi-Wortlaut, [(alt, neu)]) über vorbefund_standard.ersetzen (o.B. → ohne Besonderheiten, re. → rechts …).
    Jede Änderung wird zurückgegeben (Tagesliste „alter Wortlaut → Standard“). teil "B"/"E" (ganzer Satz der
    Beschreibung/des Ergebnisses): danach Satz-Bibliothek (wortlaut-auto-uebernahme-n1) – sagt ein Eintrag GENAU dasselbe,
    gilt sein Standard-Wortlaut (Seite/Grad/Höhe/Wert aus dem Satz). bib (Liste) sammelt die Treffer (nr, alt, text,
    ergebnis) für die Ergebnis-Kopplung und „Satz N falsch“."""
    s = " ".join(str(satz or "").split())
    geaendert = []
    for muster, neu in (regeln().get("vorbefund_standard") or {}).get("ersetzen") or []:
        def _rep(m, neu=neu):
            alt = m.group(0)
            n = neu[:1].upper() + neu[1:] if alt[:1].isupper() and m.start() == 0 else neu
            geaendert.append((alt, n))
            rest = m.string[m.end():]
            if alt.endswith(".") and (not rest.strip() or re.match(r"\s+[A-ZÄÖÜ]", rest)) and not n.endswith(".") \
                    and not (rest.strip() and re.search(r"(?:nach|auf)$", n)):
                n += "."                                   # „Patella o.B. Mineralgehalt …“: der Punkt war auch Satzende
                # n3: „Z.n. Meniskusnaht“/„V.a. Fraktur“ – „Zustand nach“/„Verdacht auf“ endet nie einen Satz
            return n
        s = re.sub(muster, _rep, s, flags=re.I)
    s = re.sub(r"\s{2,}", " ", s).strip()
    if teil and sb is not None:
        t = sb.treffer(s, teil, region, seite)
        if t:
            if bib is not None:
                bib.append(t)
            if t["text"] != s:
                geaendert.append((s, t["text"]))
                s = t["text"]
    return s, geaendert


def _nomen_klein(satz):
    return [w.lower() for w in _nomen(satz)]


def _teilt_nomen(a, b):
    na, nb_ = _nomen_klein(a), _nomen_klein(b)
    return any(x == y or (len(y) >= 8 and x.startswith(y)) or (len(x) >= 8 and y.startswith(x)) for x in na for y in nb_)


def _familie_paar(befund, ergebnis):
    return any(re.search(f["ergebnis"], ergebnis, re.I) and (re.search(f["beschreibung"], befund, re.I)
                                                             or re.search(f["ergebnis"], befund, re.I))
               for f in regeln()["kopplung"])


# ───────────────────────────── §8 Senf per Sprache ─────────────────────────────
@dataclass
class SenfPunkt:
    nr: int
    untersuchung: str
    befund: str = ""
    ergebnis: str = ""
    sperre: str = ""          # "" | "warnung" | "trauma" | "tumor" – „Senf übernehmen“ (ohne Nummer) lässt sie aus
    satz_nr: int = 0          # Nummer in der Satz-Bibliothek (Wortlaut daher), 0 = keine

    def als_dict(self):
        return dict(self.__dict__)


def _sperre(text):
    for art, muster in (regeln().get("senf_sperre") or {}).items():
        if not art.startswith("_") and re.search(muster, text or "", re.I):
            return art
    return ""


def senf_punkte(senf, leistungen=None):
    """Senf-Ablage (fertig) → nummerierte Punkte, gruppiert je Untersuchung (Nummern laufen über alle Untersuchungen,
    damit „Senf 3 übernehmen“ eindeutig ist). Je Befundzeile ein Punkt; die Ergebniszeile des Senf-Blocks hängt am
    passenden Befund-Punkt (gleiches Hauptwort bzw. Kopplungs-Familie), sonst eigener Punkt (nur Ergebnis). Prüf-/
    Abgleich-/Vara-Zeilen sind keine Punkte. Wortlaut schon standardisiert (Ordi-Wortlaut, ohne Empfehlungen)."""
    if not isinstance(senf, dict):
        return []
    import kompakt as kp  # noqa: PLC0415
    st = kp.senf_stand(senf, leistungen)
    if st is None:
        return []
    out = []
    for b in st.bloecke:
        reg = sb.region_von(b.name) if sb is not None else None
        punkte = []
        for x in list(b.befund) + list(b.neben):
            if not str(x).strip():
                continue
            bb = []
            punkte.append([standardisieren(x, "B", reg, bib=bb)[0], "", bb[0] if bb else None])
        for e in b.ergebnis:
            if kp._SIEHE_IBL.match(e):
                continue
            e = standardisieren(e, "E", reg)[0]
            frei = [i for i, p in enumerate(punkte) if p[0] and not p[1]]
            k = next((i for i in frei if _familie_paar(punkte[i][0], e)), None)
            if k is None:
                k = next((i for i in frei if _teilt_nomen(punkte[i][0], e)), None)
            if k is None:
                punkte.append(["", e, None])     # senf-rahmen-ohne-wort-n1: war 2-teilig → Absturz beim Entpacken
            else:
                punkte[k][1] = e
        for bef, e, tr in punkte:
            if not (bef or e):
                continue
            if bef and not e and tr is not None and tr.get("ergebnis"):
                e = tr["ergebnis"]                        # Satz-Bibliothek: gekoppelter Ergebnis-Wortlaut
            out.append(SenfPunkt(len(out) + 1, b.name, bef, e, _sperre(bef + " " + e), int(tr["nr"]) if tr else 0))
    return out


def uebernommene_saetze(text, punkte):
    """Sätze der Vorschläge, die ein Diktat-Abschnitt übernimmt oder einarbeitet (senf-ansage-prueffaelle-n1: Seite und Höhe für
    „Standardbeschreibung übernehmen“)."""
    aus = []
    for s in saetze(text, teilen=False) if punkte and text else []:
        b = befehl(s)
        if b is None or b.art not in _SENF_ARTEN:
            continue
        for p in punkte:
            if p.nr in b.nummern if b.art in ("senf_nr", "senf_ohne_teil") else p.nr not in b.nummern and not p.sperre:
                aus += [z[a:e].strip() for z in (p.ergebnis, p.befund) if z for a, e in br.saetze_mit_lage(z)]
    return aus


def ansagen(ereignisse, titel, senf=None, leistungen=None):
    """befund_texte.ansagen mit den Vorschlägen des Falls (senf-ansage-prueffaelle-n1, nur Übung) → (Ereignisse, Prüfhinweise)."""
    import befund_texte as bt    # noqa: PLC0415
    punkte = senf_punkte(senf, leistungen) if senf else []
    return bt.ansagen(ereignisse, titel, lambda t: uebernommene_saetze(t, punkte),
                      lambda t: [(s, b.art if b is not None else "") for s in saetze(t, teilen=False) for b in [befehl(s)]])


def texte_vorarbeit(ereignisse, leistungen, senf):
    """Vorarbeit mit den bestätigten Texten → (Ereignisse, Ansage-Hinweise). EIN Weg für Übung (befund_kette) und EXE
    (nb_sitzung, kaiscribe-ganzes-diktat-ordi-n1); befund_texte.QUELLE ist gesetzt."""
    import befund_texte as bt    # noqa: PLC0415
    lt = " ".join(str((x or {}).get("text") or "") for x in leistungen or [])
    ereignisse, ansage_h = ansagen(ereignisse, lt, senf, list(leistungen or []))   # senf-ansage-prueffaelle-n1
    ereignisse = bt.befehl_ausfuehren(ereignisse, lt)
    tx = "Thorax in 2 Ebenen" if re.search("thorax", lt, re.I) else ""                 # wortlaut-zusammenfassen-n1: je Diagnose einzeln
    ereignisse = bt.auflisten(ereignisse, lt, lambda x: sb.klassifikation(x, lt) or tx and (
        sb.klassifikation(x, tx) or ng.emphysem_wortlaut(x, tx) and {"id": "emphysem"}))
    return ereignisse, ansage_h


def senf_stt_hinweise(senf, leistungen=None, max_n=60):
    """STT-Hinweisliste aus den Senf-Fachwörtern (Phrasen für die Spracherkennung): Hauptwörter ≥ 6 Zeichen und
    Fachbegriffe der Senf-Punkte, je einmal, höchstens max_n. Ohne Befundinhalt außerhalb dieses Falls."""
    out = []
    for p in senf_punkte(senf, leistungen):
        for w in re.findall(r"[A-Za-zÄÖÜäöüß][\wÄÖÜäöüß-]{5,}", p.befund + " " + p.ergebnis):
            if w.lower() in _STOPP or w.lower() in _STT_WEG or grad_wort(w):
                continue
            if not (w[:1].isupper() or re.search(r"(?:ose|itis|ie|om)$", w)):
                continue
            if w not in out:
                out.append(w)
    return out[:max_n]


_STT_WEG = {"kleiner", "kleine", "kleines", "großer", "große", "großes", "deutlicher", "deutliche", "neuer", "neue",
            "regelrechte", "regelrechter", "normale", "normaler", "unauffällige", "unauffälliger", "kein", "keine",
            "rechts", "links", "beidseits", "medial", "lateral", "ventral", "dorsal", "fraglich", "fragliche"}


def _senf_kopf(name):
    """Untersuchungsname als Satzkopf für die Zuordnung zum Abschnitt („Röntgen des Kniegelenks rechts: …“)."""
    k = re.sub(r"[.:;]", " ", name or "")
    k = " ".join(k.split())
    return k if k and cv.regionen(k) else ""


def _senf_kopf_kurz(name):
    """Satzkopf für eingearbeitete Punkte: höchstens 58 Zeichen (die Abschnitts-Zuordnung in normalgeruest erkennt Köpfe nur
    bis 60 Zeichen – „Röntgen des linken Kniegelenks in 2 Ebenen mit Patella axial:“ blieb sonst im Befundtext stehen)."""
    k = _senf_kopf(name)
    if len(k) <= 58:
        return k
    kurz = k[:59].rsplit(" ", 1)[0]
    return kurz if cv.regionen(kurz) == cv.regionen(k) else k


def _senf_kopf_satz(kopf, satz):
    """Sammelname („HWS in 2 Ebenen, Röntgen des rechten Kniegelenks …, Defileeaufnahmen der Patella …“) → nur der Teil, zu dem
    der Satz gehört (gleiches Hauptwort vor gleicher Region); passt keiner: ohne Kopf, wie diktiert. Nie der ganze Name im Befund."""
    if len(kopf) <= 60 and len(cv.regionen(kopf)) < 2:
        return kopf
    reg = cv.regionen(satz)
    teile = [t.strip() for t in re.split(r",\s+|\s+und\s+(?=[A-ZÄÖÜ])", kopf) if cv.regionen(t) & reg]
    worte = set(re.findall(r"[A-ZÄÖÜ][a-zäöüß]{4,}", satz))
    teile.sort(key=lambda t: not worte & set(re.findall(r"[A-ZÄÖÜ][a-zäöüß]{4,}", t)))
    kurz = _senf_kopf_kurz(teile[0]) if teile else ""
    if not kurz and len(kopf) <= 60:
        return kopf
    return kurz if len(kurz) <= 60 else ""


def _senf_ergebnis(intern, befund_satz, erg_satz):
    """Senf-Punkt mit eigenem Ergebnis-Satz: im Abschnitt, in dessen Befund der Senf-Satz steht, wird der aus dem Satz
    entstandene Ergebnis-Punkt durch den Senf-Ergebnis-Satz ersetzt (sonst: Normal-Ergebnis ersetzt bzw. neuer Punkt)."""
    erg_satz = " ".join((erg_satz or "").split()).strip()
    if not erg_satz:
        return intern
    if not erg_satz.endswith((".", "!", "?")):
        erg_satz += "."
    if _norm_satz(erg_satz) == _norm_satz(befund_satz):
        return intern               # Ergebnis = Beschreibungssatz (Satz-Bibliothek): der Live-Punkt ist schon richtig
    teile = ng._abschnitte(intern)
    schluessel = befund_satz.rstrip(".").strip()
    for t in teile:
        ei = next((i for i, z in enumerate(t["zeilen"]) if z.strip().lower().rstrip(":") == "## ergebnis"), None)
        if ei is None or (schluessel and not any(schluessel in z for z in t["zeilen"][1:ei])):
            continue
        erg = [i for i in range(ei + 1, len(t["zeilen"])) if t["zeilen"][i].strip()]
        if any(_norm_satz(erg_satz) == _norm_satz(t["zeilen"][i]) for i in erg):
            weg = [i for i in erg if schluessel and _norm_satz(befund_satz) == _norm_satz(t["zeilen"][i])]
            for i in weg:
                t["zeilen"][i] = ""
        else:
            gleich = [i for i in erg if schluessel and _norm_satz(befund_satz) == _norm_satz(t["zeilen"][i])]
            if gleich:
                t["zeilen"][gleich[0]] = erg_satz
            elif erg and not any(br.has_pathology(t["zeilen"][i]) for i in erg):
                t["zeilen"][erg[0]] = erg_satz
                for i in erg[1:]:
                    t["zeilen"][i] = ""
            else:
                t["zeilen"].insert((erg[-1] + 1) if erg else ei + 1, erg_satz)
        break
    return "\n\n\n".join("\n".join(z for k, z in enumerate(x["zeilen"]) if z or k == 0 or x["zeilen"][k - 1].strip()).strip()
                         for x in teile).strip()


# ───────────────────────────── §9 „Unverändert zur Voruntersuchung“ ─────────────────────────────
_VB_TITEL_WORT = re.compile(r"^(?:röntgen|rö\.?|rx|mrt|mr|ct|sonograph|sonografie|ultraschall|us\b|dexa|osteodensit|"
                            r"knochendichte|mammo|durchleucht)", re.I)
_VB_ERGEBNIS = re.compile(r"^\s*(?:ergebnis|beurteilung|zusammenfassung|befundergebnis|diagnose)\s*:?\s*", re.I)
_VB_BEFUND = re.compile(r"^\s*(?:befund|befundbeschreibung|beschreibung)\s*:\s*", re.I)
_VB_VERGLEICH = re.compile(r"voruntersuchung|voraufnahme|vorbefund|verglichen|im\s+vergleich|vergleich\s+zu|"
                           r"unverändert|unveraendert|befundkonstan|keine\s+befundänderung|(?<![\wäöüß])stationär", re.I)   # rh9-n2: „Größenstationär“ ist Befund
_VB_WERT = re.compile(r"^\s*(?:ACR|BI-?RADS|T-?Score|Z-?Score)\s*:", re.I)
_MESS = re.compile(r"\d+(?:[,.]\d+)?\s*(?:mm|cm|°|%|ml|grad)(?![\wäöüß])|\b(?:HKA|MAD|KL)\s*[−-]?\d", re.I)
_ZAHL = re.compile(r"[−-]?\d+(?:[,.]\d+)?")
BRIEF_GROSS = "brief sehr groß"


@dataclass
class VbBlock:
    titel: str = ""
    befund: List[str] = field(default_factory=list)
    ergebnis: List[str] = field(default_factory=list)
    standard: List[tuple] = field(default_factory=list)      # (alt, neu) beim Zerlegen (Abkürzungen vor dem Satz-Teilen)


def vorbefund_zerlegen(text):
    """Vorbefund-Brief (Klartext der Brücke) → [VbBlock] je Untersuchung (Titelzeile ohne Schlusspunkt mit Region bzw.
    „Röntgen …“), Befund- und Ergebnis-Sätze getrennt. Gruß, Unterschrift, Patienten-Sprachzeilen, Anamnese/Zuweisung
    fallen weg (vorbefund_standard.weg)."""
    weg = re.compile((regeln().get("vorbefund_standard") or {}).get("weg") or r"^$", re.I)
    bloecke, akt, im_erg = [], None, False
    for roh in str(text or "").replace("\r", "").split("\n"):
        z = " ".join(roh.replace("\t", " ").split())
        if not z:
            continue
        if weg.match(z):
            continue
        kurz = len(z.split()) <= 12 and not re.search(r"[.!?]$", z.rstrip(":")) and not _VB_ERGEBNIS.match(z) \
            and not _VB_BEFUND.match(z)
        if kurz and (cv.regionen(z.rstrip(":")) or _VB_TITEL_WORT.match(z)) and (z.endswith(":") is False or len(z.split()) <= 8):
            akt = VbBlock(titel=z.rstrip(":").strip())
            bloecke.append(akt)
            im_erg = False
            continue
        if akt is None:
            akt = VbBlock()
            bloecke.append(akt)
        m = _VB_ERGEBNIS.match(z)
        if m and (z[:m.end()].rstrip().endswith(":") or len(z[m.end():].split()) == 0 or m.end() == len(z)
                  or re.match(r"^\s*(?:ergebnis|beurteilung|zusammenfassung)\s*:", z, re.I)):
            im_erg = True
            z = z[m.end():].strip()
            if not z:
                continue
        b = _VB_BEFUND.match(z)
        if b:
            z = z[b.end():].strip()
            im_erg = False
            if not z:
                continue
        if _VB_WERT.match(z):
            (akt.ergebnis if im_erg else akt.befund).append(z)
            continue
        z = re.sub(r"(?<=\d)(?=(?:mm|cm)(?![\wäöüß]))", " ", z)   # rh9-n2: „10mm“ → „10 mm“ (Hausform)
        z, gd = standardisieren(ng._NUM.sub("", z).strip())   # erst Ordi-Wortlaut („ggr.“, „o.B.“), dann Sätze
        akt.standard += gd
        for a, e in br.saetze_mit_lage(z) or [(0, len(z))]:
            for s in re.split(r"(?:(?<=\bmm\.)|(?<=\bcm\.)|(?<=\bml\.)|(?<=°\.))\s+(?=[A-ZÄÖÜ])", z[a:e]):
                s = s.strip()
                if s:
                    (akt.ergebnis if im_erg else akt.befund).append(s)
    bloecke = [b for b in bloecke if b.befund or b.ergebnis]
    # Ein Ergebnis am Briefende für mehrere Untersuchungen (Variante b): Punkte je Region auf die Blöcke verteilen
    mit_titel = [b for b in bloecke if b.titel and cv.regionen(b.titel)]
    if len(mit_titel) >= 2 and bloecke[-1].ergebnis and not any(b.ergebnis for b in bloecke[:-1]):
        punkte, bloecke[-1].ergebnis = bloecke[-1].ergebnis, []
        for pk in punkte:
            reg = cv.regionen(pk) | cv.inhalt_regionen(pk)[0]
            ziel = [b for b in mit_titel if cv.regionen(b.titel) & reg]
            if not ziel and _MESS.search(pk):
                ziel = [b for b in mit_titel if any(set(_mess_label(pk)) & set(_mess_label(x)) for x in b.befund)]
            (ziel[0] if ziel else bloecke[-1]).ergebnis.append(pk)
    return bloecke


def _mess_label(s):
    """Beschriftung der Messwerte („HKA 3,5°“, „MAD 12 mm“, „KL 3“) → {"hka", "mad", "kl"}."""
    return {m.lower() for m in re.findall(r"\b([A-Za-zÄÖÜäöüß][\wÄÖÜäöüß-]{1,})\s*[=:]?\s*[−-]?\d", s or "")
            if m.lower() not in ("von", "bis", "ca", "etwa", "um", "auf", "mit", "und", "seit", "vor", "nach", "in")}


def _mess_partner(s, kandidaten):
    """Heutige Messwert-Sätze (IB Lab), die denselben Messwert beschreiben (gleiche Beschriftung bzw. Hauptwort)."""
    lab = _mess_label(s)
    return [x for x in kandidaten if (lab & _mess_label(x)) or _teilt_nomen(x, s)]


def _vb_block(bloecke, titel, n_abschnitte):
    """Vorbefund-Block zum heutigen Abschnitt: gleiche Region (Seite passt), sonst der einzige Block ohne Region im
    Titel (die Brücke sucht den Vorbefund über dieselbe CAS-Leistung) bzw. der einzige Block bei einem Abschnitt.
    → (Block oder None, Grund)."""
    reg = cv.regionen(titel)
    seite = br.wid_seite(titel)
    k = [b for b in bloecke if b.titel and cv.regionen(b.titel) & reg]
    gleich = [b for b in k if br.wid_seite(b.titel) in ("", seite, "beidseits") or seite in ("", "beidseits")]
    if len(gleich) >= 1:
        return gleich[0], ""
    if k:
        return None, "andere Seite"
    ohne = [b for b in bloecke if not (b.titel and cv.regionen(b.titel))]
    if len(ohne) == 1 and (len(bloecke) == 1 or n_abschnitte == 1):
        return ohne[0], ""
    return None, "kein passender Teil"


def _zahlen(s):
    return [x.replace(",", ".").replace("−", "-") for x in _ZAHL.findall(s or "")]


# rh9-n2 (Nachtrag 5/9A/10A): Vergleichsformeln außer „unverändert“ – Wortlaut für den Vergleichssatz
_VGL_WORT = re.compile(r"befundkonstanz|befund\s+konstan[tz]|konstanter\s+befund|keine\s+(?:wesentliche\s+)?(?:befund)?änderung|"
                       r"im\s+wesentlichen\s+unverändert|gleichbleibend(?:er\s+befund)?|(?<![\wäöüß])stationär(?:er\s+befund)?|"
                       r"(?<![\wäöüß])stabil(?:er\s+befund)?|wie\s+vorbefundet|(?<![\wäöüß])idem(?![\wäöüß])", re.I)
_VGL_NORM = {"befund konstanz": "Befundkonstanz", "befund konstant": "Befundkonstanz", "befundkonstanz": "Befundkonstanz",
             "konstanter befund": "Befundkonstanz", "idem": "Befundkonstanz", "wie vorbefundet": "Befundkonstanz",
             "keine befundänderung": "keine Befundänderung", "keine wesentliche befundänderung": "keine wesentliche Befundänderung",
             "keine änderung": "keine Änderung", "keine wesentliche änderung": "keine wesentliche Änderung",
             "stabiler befund": "stabiler Befund", "stationärer befund": "stationärer Befund",
             "gleichbleibender befund": "gleichbleibender Befund"}


def _vb_relevant(s):
    """rh9-n2 (RH14): Befund fürs Ergebnis – Pathologie-Wort oder Diagnose-/Befund-Hauptwort (Hämangiom, Konkrement …)."""
    return br.has_pathology(s) or ng.ergebnisrelevant(s)


def unveraendert_anwenden(intern, vb, regionen=None, diktiert=(), ibl_saetze=(), templates=None, leistungen=None,
                          je=False, satz=None, mk=None):
    """§9 „Unverändert zur Voruntersuchung“ (Georg 12.12.: „alles standardisiert“) auf die Abschnitte (alle bzw. nur die
    mit diesen Regionen, „Knie unverändert“): Vorbefund nach Region zerlegt, Sätze im Ordi-Wortlaut (vorbefund_standard,
    fast gleich einem Normalsatz der heutigen Vorlage → Vorlagen-Satz), Titel von heute, Messwerte von heute (IB Lab;
    Abweichung → EINE Prüfzeile), Diktat gewinnt (diktierter Satz ersetzt den Vorbefund-Satz mit demselben Hauptwort),
    Ergebnis = 1. Punkt „Unveränderter Befund im Vergleich zur Voruntersuchung vom …“ + Ergebnis des Vorbefunds (fehlt
    es: aus dem Text abgeleitet) mit Konsistenzprüfung. Mammographie: eigene Regel (voruntersuchung.mammo_uebernehmen).
    → (intern, info) info = {pruef: [Zeilen], standard: [(alt, neu)], abschnitte: n, nachladen: bool}."""
    info = {"pruef": [], "standard": [], "abschnitte": 0, "nachladen": False}
    if mk and not (isinstance(vb, dict) and (vb.get("brief_gross") or BRIEF_GROSS in str(vb.get("text") or "").lower())):   # kaiscribe-mammo-befundkonstanz-n1: Mammo-Abschnitte zuerst, eigene Regel
        intern, info["mammo"] = mammo_vergleich(intern, vb, mk, satz, regionen, diktiert, templates, leistungen)
        if not [t for t in ng._abschnitte(intern) if t["titel"] and t["titel"] != br.RHO_TITEL and not _ist_mammo_teil(t)
                and (not regionen or cv.regionen(t["titel"]) & set(regionen))]:
            info["pruef"] += info["mammo"]["pruef"]
            return intern, info
    text = str((vb or {}).get("text") or "") if isinstance(vb, dict) else ""
    if not text.strip():
        info["pruef"].append(PRUEF + "Keine Voruntersuchung vorhanden – „unverändert“ nicht übernommen")
        return intern, info
    if (vb or {}).get("brief_gross") or BRIEF_GROSS in text.lower():
        info["nachladen"] = True
        info["pruef"].append(PRUEF + "Vorbefund-Brief sehr groß – wird nachgeladen; „unverändert“ noch nicht übernommen")
        return intern, info
    import voruntersuchung as vu  # noqa: PLC0415
    datum = vu.datum_kurz((vb or {}).get("datum")) or ""
    vom = f" vom {datum}" if datum else ""
    bloecke = vorbefund_zerlegen(text)
    teile = ng._abschnitte(intern)
    n_abschn = len([t for t in teile if t["titel"] and t["titel"] != br.RHO_TITEL])
    diktiert = [" ".join(d.split()).strip() for d in diktiert or () if d and d.strip()]
    vgl_schon = set()
    for t in teile:
        if not t["titel"] or t["titel"] == br.RHO_TITEL:
            continue
        reg = cv.regionen(t["titel"])
        if regionen and not (reg & set(regionen)):
            continue
        if mk and "mamma" in reg:
            info["abschnitte"] += 1
            continue
        sek_text = "\n".join(t["zeilen"])
        if "mamma" in reg and any(vu.ist_geruest_pruefzeile(z) for z in t["zeilen"]):
            # Georg 18.12.2026 (Rückfrage C4): Vorbefund gesperrt (Vorschlag auffällig / Vara ≥ 76), Befund aber
            # unauffällig → das diktierte „Unverändert“ reicht als eigener Satz (statt der roten Zeile; vorher verschluckt)
            kein = vu.GERUEST_KEIN_VB.split("{grund}")[0]
            s_u = " ".join(str(satz or "").split()).strip()
            if s_u and any(z.strip().startswith(kein) and vu.GRUND_KEIN_VB not in z for z in t["zeilen"]):
                s_u = s_u[0].upper() + s_u[1:] + ("" if s_u.endswith((".", "!", "?")) else ".")
                t["zeilen"] = [s_u if z.strip().startswith(kein) else z for z in t["zeilen"]]
            info["abschnitte"] += 1   # §14 Mammo-Gerüst: Vorbefund steht schon da (bzw. bewusst nicht übernommen, rote Zeile)
            continue
        if "mamma" in reg:                                   # Mammo: eigene Regel (Felder, BI-RADS, Prüfzeile)
            try:
                neu, h = vu.mammo_uebernehmen(sek_text, " ".join(diktiert), vb, leistungen or [], None, templates or {})
            except Exception as e:   # noqa: BLE001 – nie ein Befund verloren
                neu, h = sek_text, [f"Mammographie: Vorbefund nicht übernommen ({type(e).__name__})"]
            t["zeilen"] = neu.split("\n")
            info["pruef"] += [PRUEF + x if not x.startswith("⚠") else x for x in h]
            info["abschnitte"] += 1
            continue
        blk, grund = _vb_block(bloecke, t["titel"], n_abschn)
        if blk is None:
            info["pruef"].append(f"{PRUEF}{t['titel']}: Voruntersuchung{vom} hat {grund or 'keinen passenden Teil'} "
                                 f"– nicht übernommen")
            continue
        bef_i, erg_i = ng._rest_abschnitt(t)
        bef_i = [i for i in bef_i if t["zeilen"][i].strip().lower().rstrip(":") not in ("## befund",)]
        heute_saetze = [(i, t["zeilen"][i][a:e].strip()) for i in bef_i for a, e in br.saetze_mit_lage(t["zeilen"][i])]
        ibl_zeilen = [t["zeilen"][i] for i in bef_i if ibl_saetze and ng.iblb_zeile(t["zeilen"][i], ibl_saetze)]
        ibl_s = [s for _i, s in heute_saetze if any(s and s in z for z in ibl_zeilen) or s in (ibl_saetze or ())]
        ibl_erg = [t["zeilen"][i].strip() for i in erg_i if ibl_saetze and ng.iblb_zeile(t["zeilen"][i], ibl_saetze)]
        ibl_mess = [x for x in ibl_s + ibl_erg if _MESS.search(x)]
        pruef_alt = [t["zeilen"][i] for i in bef_i if t["zeilen"][i].strip().startswith("⚠")]
        dikt_hier = [d for d in diktiert if any(d.rstrip(".") in t["zeilen"][i] for i in bef_i)]
        normal_heute = [s for _i, s in heute_saetze if s not in dikt_hier and s not in ibl_s and not s.startswith("⚠")
                        and not br.has_pathology(s)]
        # ── Befund: Vorbefund-Sätze im Ordi-Wortlaut (+ Satz-Bibliothek: Region/Seite des heutigen Abschnitts) ──
        saetze, mess_abw, mess_alt = [], [], []
        info["standard"] += blk.standard
        b_reg = sb.region_von(t["titel"]) if sb is not None else None
        m_seite = re.search(r"\b(rechts|links|beidseits)\b", t["titel"] or "", re.I)
        b_seite = m_seite.group(1).lower() if m_seite else None
        bib_hier, bib_erg = [], set()       # bib_erg: gekoppelte Ergebnis-Punkte = ergebnisrelevant (kein Normal-Ergebnis dazu)
        vb_bef, vb_erg = blk.befund, blk.ergebnis
        if not vb_bef and vb_erg:           # rh9-n2 (RH14, Nachtrag 5): Brief nur mit „Ergebnis:“ → Beschreibung = seine
            vb_bef = list(vb_erg)           # Sätze, Ergebnis = die Befunde davon (Normalsätze nicht als Punkt)
            vb_erg = [x for x in vb_erg if br.has_pathology(x) or ng.ergebnisrelevant(x)]
        for s in vb_bef:
            if _VB_VERGLEICH.search(s) or cv._empfehlung(s) or _VB_WERT.match(s):
                continue
            s2, gd = standardisieren(s, "B", b_reg, b_seite, bib_hier)
            info["standard"] += gd
            bester = max(((difflib.SequenceMatcher(None, _falten(s2), _falten(n)).ratio(), n) for n in normal_heute),
                         default=(0.0, ""))
            if 0.86 <= bester[0] < 1.0 and _falten(s2) != _falten(bester[1]):
                info["standard"].append((s2, bester[1]))
                s2 = bester[1]
            if _MESS.search(s2):
                heute = _mess_partner(s2, ibl_mess)
                if heute:
                    if sorted(_zahlen(s2)) != sorted(_zahlen(" ".join(heute))):
                        mess_abw.append(s2)
                    continue                                 # Messwerte von heute (IB Lab) stehen schon drin
                mess_alt.append(s2)
            if not s2.endswith((".", "!", "?", ":")):
                s2 += "."
            saetze.append(s2)
        vb_saetze = list(saetze)                             # Stand des Vorbefunds (für die Konsistenzprüfung)
        # Diktat gewinnt: diktierter Satz ersetzt den Vorbefund-Satz mit demselben Hauptwort (bzw. Widerspruch)
        for d in dikt_hier:
            d2 = d if d.endswith((".", "!", "?")) else d + "."
            wid = br.widerspruch_befunde(d2)
            treffer = [k for k, s in enumerate(saetze) if _teilt_nomen(s, d2) or (wid and br.widerspruch_saetze(s, wid))]
            if treffer:
                saetze[treffer[0]] = d2
                for k in reversed(treffer[1:]):
                    saetze.pop(k)
            elif d2 not in saetze:
                saetze.append(d2)
        # Bestätigte Texte (nur Übung): Beschreibung und Diagnose haben kein gemeinsames Wort („Verschattung des Recessus …“ /
        # „Kleiner Gelenkerguss“) → die Diagnose im heutigen Ergebnis zählt selbst als diktiert
        erg_text_heute = []
        if ng._uebungstexte_an():
            for i in erg_i:
                z = t["zeilen"][i].strip()
                if z and not z.startswith("⚠") and z not in ibl_erg and _vb_relevant(z) and not ng._norm(z) in {ng._norm(x) for x in dikt_hier}:
                    erg_text_heute.append(z)
            for z in erg_text_heute:
                wid = br.widerspruch_befunde(z)
                if wid:
                    saetze = [s for s in saetze if s in dikt_hier or not br.widerspruch_saetze(s, wid)]
        mess_alt = [x for x in mess_alt if x in saetze]     # rh9-n2: vom Diktat ersetzt → heute diktiert, kein Altwert
        bef_neu = [" ".join(saetze).strip()] if saetze else []
        bef_neu += [z for z in ibl_zeilen if z.strip() and z not in bef_neu]
        pz = []
        # ── Ergebnis: Vorbefund-Ergebnis (bzw. aus dem Text abgeleitet) + Konsistenz ──
        erg_vb = []
        for s in vb_erg:
            if _VB_VERGLEICH.search(s) or cv._empfehlung(s) or _VB_WERT.match(s):
                continue
            s2, gd = standardisieren(s, "E", b_reg, b_seite, info.setdefault("bibliothek", []))
            info["standard"] += gd
            if _MESS.search(s2) and _mess_partner(s2, ibl_mess):          # Messwerte von heute (IB Lab) gelten
                if sorted(_zahlen(s2)) != sorted(_zahlen(" ".join(_mess_partner(s2, ibl_mess)))):
                    mess_abw.append(s2)
                continue
            erg_vb.append(s2 if s2.endswith((".", "!", "?")) else s2 + ".")
        bef_vb_text = " ".join(vb_saetze)
        if erg_vb:
            erg_text = " ".join(erg_vb)
            for f in _familien(t["titel"]):
                if re.search(f["ergebnis"], erg_text, re.I) and not (re.search(f["beschreibung"], bef_vb_text, re.I)
                                                                     or re.search(f["ergebnis"], bef_vb_text, re.I)):
                    pz.append(f"Ergebnis der Voruntersuchung nennt „{re.search(f['ergebnis'], erg_text, re.I).group(0)}“, "
                              f"die Beschreibung nicht")
                    break
            if any(br.has_pathology(x) for x in vb_saetze) and not any(br.has_pathology(x) for x in erg_vb):
                pz.append("Beschreibung der Voruntersuchung hat Befunde, ihr Ergebnis nicht")
        else:
            # aus dem Text abgeleitet: Satz der Satz-Bibliothek → sein gekoppelter Ergebnis-Wortlaut ("" = kein
            # Ergebnispunkt); sonst wie bisher jeder pathologische Satz
            gekoppelt = {}
            for tr in bib_hier:
                gekoppelt.setdefault(_norm_satz(tr["text"]), tr)
            erg_vb = []
            for x in saetze:
                if x in dikt_hier:
                    continue
                tr = gekoppelt.get(_norm_satz(x))
                if tr is not None and tr.get("ergebnis") is not None:
                    if tr["ergebnis"]:
                        erg_vb.append(tr["ergebnis"])
                        bib_erg.add(_norm_satz(tr["ergebnis"]))
                elif br.has_pathology(x):
                    erg_vb.append(x)
        info.setdefault("bibliothek", []).extend(bib_hier)
        if mess_abw:
            pz.insert(0, f"Messwerte heute anders als in der Voruntersuchung{vom}, heutige Werte übernommen")
        if mess_alt:
            pz.insert(len(pz) and 1 if mess_abw else 0,
                      f"Messwert aus der Voruntersuchung{vom} übernommen, heute nicht gemessen")
        dikt_path = [d for d in dikt_hier if _vb_relevant(d) or br.widerspruch_befunde(d)]
        erg_vb = [x for x in erg_vb if not any(_teilt_nomen(x, d) for d in dikt_path)]   # Grad: Kopplung gleicht an
        erg_heute = [t["zeilen"][i].strip() for i in erg_i if t["zeilen"][i].strip()]
        erg_dikt = [z for z in erg_heute if any(_norm_satz(z) == _norm_satz(d) or _norm_satz(d) in _norm_satz(z)
                                                for d in dikt_hier) or z in erg_text_heute]
        erg_ibl = [z for z in erg_heute if ibl_saetze and ng.iblb_zeile(z, ibl_saetze) and z not in erg_dikt]
        punkte = erg_vb + [z for z in erg_dikt + erg_ibl if z not in erg_vb]
        if not any(_vb_relevant(p) or _norm_satz(p) in bib_erg for p in punkte):
            normal = [z for z in erg_heute if z not in erg_dikt and z not in erg_ibl and not br.has_pathology(z)
                      and not z.startswith("⚠")]
            punkte = [p for p in punkte if br.has_pathology(p)] + normal[:1] + [p for p in punkte if not br.has_pathology(p)
                                                                                 and p not in normal[:1]]
        vgl = ("Im Übrigen unveränderter" if dikt_path else "Unveränderter") + f" Befund im Vergleich zur Voruntersuchung{vom}."
        m_k = _VGL_WORT.search(str(satz or ""))
        if m_k:                              # rh9-n2 (Georg 20.12.2026, RH14): diktierte Vergleichsformel bleibt im Wortlaut
            w_k = _VGL_NORM.get(" ".join(m_k.group(0).lower().split()), m_k.group(0).lower())
            vgl = f"Im Vergleich zur Voruntersuchung{vom} {w_k}."
        if je:                                               # RH43: Ergebnis je Untersuchung – Vergleich im eigenen
            pass                                             # Abschnitt, ohne Titel davor (steht schon darüber)
        elif regionen and n_abschn >= 2:                     # nur ein Teil unverändert („Knie unverändert“)
            vgl = f"{t['titel']}: " + vgl[:1].lower() + vgl[1:]
        elif vgl in vgl_schon:                               # alle Teile: der Vergleich steht EINMAL (1. Punkt)
            vgl = ""
        vgl_schon.add(vgl)
        punkte = ([vgl] if vgl else []) + [p for p in dict.fromkeys(punkte) if p and _norm_satz(p) != _norm_satz(vgl)]
        pruef_z = [PRUEF + "; ".join(pz) + " – bitte prüfen"] if pz else []
        info["pruef"] += pruef_z
        t["zeilen"] = [t["zeilen"][0], "", "## Befund"] + bef_neu + pruef_alt + pruef_z + ["", "## Ergebnis"] + punkte
        info["abschnitte"] += 1
    if regionen and not info["abschnitte"] and not info["pruef"]:
        info["pruef"].append(PRUEF + "„unverändert“: kein Abschnitt dieser Region – nicht übernommen")
    out = "\n\n\n".join("\n".join(t["zeilen"]).strip() for t in teile).strip()
    return out, info


def braucht_vorbefund_voll(ereignisse, vb):
    """True, wenn ein „unverändert“-Befehl diktiert ist, der Vorbefund-Brief aber zu groß war (Brücke: brief_gross) –
    dann holt der Aufrufer (EXE: Brücke, Übung: Spiegel) den ganzen Text nach und rechnet neu („DEXA: Brief sehr groß“)."""
    if not isinstance(vb, dict) or not (vb.get("brief_gross") or BRIEF_GROSS in str(vb.get("text") or "").lower()):
        return False
    for ev in ereignisse or []:
        for s in saetze(str((ev or {}).get("text") or "")):
            b = befehl(s)
            if b is not None and b.art == "unveraendert":
                return True
    return False


# kaiscribe-uebung-korrekturen-20261220-rh9-n2 (Georg 20.12.2026, Nachtrag 7, RH16): „Du musst erkennen, wenn wir Senf
# übernehmen und etwas dazu diktieren, dass diese Sätze verschmolzen werden.“ Diktat-Satz mit derselben Diagnose (Kernwort
# Fibroostose, Arthrose, Erguss …) und ohne andere Struktur als der übernommene Senf-Satz → ersetzt ihn (Diktat gilt: Größe,
# Grad, Seite), kein zweiter Punkt. Andere Diagnose/Struktur → eigener Satz (Wechsel zur Coxarthrose bleibt).
_VS_DIAG = re.compile(r"^[\wäöüßÄÖÜ/-]*(?:ose|osen|itis|erguss|ergüsse|fraktur|frakturen|zyste|zysten|ruptur|läsion|läsionen|"
                      r"ödem|osteophyt|osteophyten|sporn|verkalkung|verkalkungen|tendinose|bursitis)$", re.I)
_VS_NICHT = {"Grad", "Kellgren", "Lawrence", "Arthrose"}


def _vs_stamm(w):
    w = w.lower().strip(".,;:()")
    for e in ("en", "n", "e"):
        if w.endswith(e) and len(w) > 5:
            return w[:-len(e)]
    return w


def _vs_nomen(satz):
    return [w.strip(".,;:()") for w in (satz or "").split()[1:] + (satz or "").split()[:1]
            if w[:1].isupper() and len(w.strip(".,;:()")) > 3 and w.strip(".,;:()") not in _VS_NICHT]


# Nachtrag 15 (Georg 20.12.2026 10:02, RH25): verneinte/einschränkende Zusatzaussage → an den Bezugssatz (gleicher Begriff)
_ZUSATZ_BEZUG = (
    (re.compile(r"^\s*(?:kein\w*|ohne)\s+(?:wesentliche\w*\s+|relevante\w*\s+|sichere\w*\s+|eindeutige\w*\s+)?(?:hinweis\w*\s+auf\s+"
                r"(?:eine\w*\s+)?)?(?:pseudarthrose|dislokation|fragmentdislokation|fragmentverschiebung|stufenbildung|"
                r"konsolidierung|sekundäre\w*\s+dislokation|achsabweichung|refraktur)", re.I),
     re.compile(r"fraktur|frakturen", re.I)),
    (re.compile(r"^\s*(?:kein\w*|ohne)\s+(?:wesentliche\w*\s+)?(?:hinweis\w*\s+auf\s+(?:eine\w*\s+)?)?(?:lockerung|"
                r"protheselockerung|prothesenlockerung|implantatlockerung|materiallockerung|materialbruch)", re.I),
     re.compile(r"prothese|\btep\b|endoprothese|osteosynthese|implantat|schraube|platte", re.I)),
)


def _zusatz_an_bezug(D, satz):
    """Index des letzten Satzes, an den diese Zusatzaussage gehört (Fraktur ↔ Pseudarthrose …), sonst None."""
    if len((satz or "").split()) > 10:
        return None
    for zusatz, bezug in _ZUSATZ_BEZUG:
        if zusatz.match(satz or ""):
            for k in range(len(D) - 1, max(-1, len(D) - 4), -1):
                if not D[k].nur_ergebnis and bezug.search(D[k].text) and not re.match(r"^\s*(?:kein|keine|ohne)\b",
                                                                                         D[k].text, re.I):
                    return k
            return None
    return None


def _verschmelzen_an(kuerzel):
    k = str(kuerzel or "").strip().lower()
    return bool(k) and k in [str(x).lower() for x in (regeln().get("senf_verschmelzen") or {}).get("kuerzel") or []]


_VORSCHLAG = ("senf", "einarb")      # Sätze aus dem Vorschlag: übernommen (1:1) bzw. eingearbeitet (wie diktiert behandelt)


def einarbeiten_an(kuerzel):
    """Schalter nur_befund_regeln.json → senf_einarbeiten.kuerzel. Ohne Kürzel (alte Aufrufer) aus."""
    k = str(kuerzel or "").strip().lower()
    return bool(k) and k in [str(x).lower() for x in (regeln().get("senf_einarbeiten") or {}).get("kuerzel") or []]


_EIN_NICHT = re.compile(r"mammogra|^\s*mammo\b|tomosynth|dexa|osteodensito|knochendichte", re.I)   # eigene Regeln: nur übernehmen
_DIAG_NOMEN = re.compile(r"(?:ose|osis|ie|itis|om|erguss|fraktur|zyste|ruptur|läsion|ödem|osteophyt|sporn|verkalkung|listhesis|"
                         r"rigidus|valgus|varus|calcarea|pubis|deformans|penie|hochstand|tiefstand|schiefstand|tep|endoprothese|"
                         r"infarkt|körper|emphysem|blähung|rundherd|verschattung|verdichtung|infiltrat|ossifikation|fehlstellung|haltung)$", re.I)


def _diag_stamm(w):
    """Diagnose-Wort vergleichbar („Osteochondrosis“ = „Osteochondrosen“ = „Osteochondrose“)."""
    w = w.lower().strip(".,;:()")
    w = re.sub(r"(?<=os)(?:is|es|en|e)$", "", w)
    w = re.sub(r"(?<=thes)(?:is|es|en|e)$", "", w)
    w = w.replace("discopath", "diskopath")
    return re.sub(r"(?<=\w{4})(?:ungen|ung|en|n|e|s)$", "", w)


def _diagnosen(satz):
    """Diagnose-Hauptwörter eines Satzes (Stämme)."""
    out = set()
    for w in re.findall(r"[A-Za-zÄÖÜäöüß][\wÄÖÜäöüß-]{2,}", satz or ""):
        kurz = re.sub(r"(?<=\w{3})(?:en|n|e|s)$", "", w)
        if w[:1].isupper() and (_DIAG_NOMEN.search(w) or _DIAG_NOMEN.search(kurz) or _DIAG_NOMEN.search(kurz + "e")
                                or _VS_DIAG.match(w)):
            out.add(_diag_stamm(w))
    return out


_HOEHE = re.compile(r"(?<![A-Za-z])(?:(?:C|Th|L|S|D)\s?\d{1,2}(?:\s*[/–-]\s*(?:C|Th|L|S|D)?\s?\d{1,2})?)(?!\w)")


def _grade(satz):
    """Grad-Stufen eines Satzes in Reihenfolge („geringe … mäßige …“ → (1, 2))."""
    return tuple(g[0] for g in map(grad_wort, re.findall(r"[\wäöüßÄÖÜ-]+", satz or "")) if g)


def _seiten_wort(satz):
    s = set()
    for m in re.finditer(r"(?<![a-zäöüß])(rechts|links|recht|link|beidseit|beid)(?:e[nrsm]?|s)?(?![a-zäöüß])|\bbds\b", satz or "", re.I):
        w = (m.group(1) or "beid").lower()
        s |= {"rechts", "links"} if w.startswith("beid") else {"rechts" if w.startswith("recht") else "links"}
    return s


def _gleiche_stelle(a, b):
    """Seite und Höhe von a und b widersprechen sich nicht (fehlende Angabe zählt als passend)."""
    sa, sb_ = _seiten_wort(a), _seiten_wort(b)
    if sa and sb_ and not sa & sb_:
        return False
    ha, hb = ({re.sub(r"\s", "", x).upper().replace("–", "-") for x in _HOEHE.findall(komposita(x_ or ""))} for x_ in (a, b))
    kurz = lambda h: {re.sub(r"[/-](?:C|TH|L|S|D)(?=\d)", "/", x) for x in h}   # noqa: E731 – „L4/L5“ = „L4/5“
    return not (ha and hb) or bool(kurz(ha) & kurz(hb))


def _struktur(satz):
    """Übrige Hauptwörter eines Satzes (Struktur/Ort) ohne Diagnosen, Grade, Seiten und Höhen."""
    return {_vs_stamm(w) for w in _vs_nomen(satz) if not _diagnosen(w) and not grad_wort(w) and not _seiten_wort(w)
            and not _HOEHE.match(w) and w.lower() not in ("kein", "keine", "keinen", "ohne")}


def _teil_ohne_diagnose(satz, weg):
    """Aufzählungs-Satz ohne die Diagnosen „weg“ („Geringe Osteochondrose und ventrale Spondylose, betont L3/4.“ ohne
    osteochondros → „Geringe ventrale Spondylose, betont L3/4.“). Geht das nicht sicher → None."""
    kern, komma, rest = satz.rstrip(". ").partition(",")
    teile = re.split(r"\s+und\s+", kern)
    if len(teile) < 2 or any(len(_diagnosen(x)) != 1 for x in teile) or _diagnosen(rest):
        return None
    bleibt = [x for x in teile if not _diagnosen(x) & weg]
    if not bleibt or len(bleibt) == len(teile):
        return None
    if teile[0] not in bleibt:                    # Grad vorne gilt für alle Teile
        g = teile[0].split()[0]
        if grad_wort(g) and not grad_wort(bleibt[0].split()[0]):
            bleibt[0] = g + " " + bleibt[0]
    neu = " und ".join(bleibt) + (komma + rest if komma else "")
    return neu[:1].upper() + neu[1:] + "."


def _steht_in(stamm, text):
    """Diagnosestamm im (kleingeschriebenen) Befundtext: wörtlich, als Eigenschaftswort („Osteopenie“ ↔ „osteopene“) oder
    zerlegt („Sesambeinarthrose“ ↔ „arthrotische Veränderungen der Sesambeingelenke“, „IP-Arthrose“ ↔ „Arthrose im IP…“)."""
    if stamm in text or (stamm.endswith("i") and stamm[:-1] in text):
        return True
    if "-" in stamm and stamm.rsplit("-", 1)[1][:7] in text and stamm.split("-", 1)[0][:6] in text:
        return True                                       # „BWS-Kyphose“ ↔ „Kyphose der BWS“
    for a, b in re.findall(r"(\w{4,})-\s*(?:/|und|oder|bzw\.?)\s*(\w{6,})", text):    # „Krallen-/Hammerzehenfehlstellung“
        if stamm.startswith(a) and b[:-1].endswith(stamm[-8:]) or stamm.startswith(a) and stamm[-8:] in b:
            return True
    m = re.match(r"(.+?)-?(arthro|spondylo|osteochondro|fibroosto|verkalkung|verkalk|erguss|fraktur|ruptur)$", stamm)
    if not m or not (m.group(2) in text or (m.group(2) == "fraktur" and "frakt" in text)):
        return False
    vorne = m.group(1).rstrip("-s")
    return len(vorne) < 4 or vorne[:6] in text


def _nomen_da(teil, text):
    """Alle Hauptwörter eines Ergebnis-Teils kommen (als Wortstamm) schon im Befundtext vor („Elongatio aortae“ ↔ „elongierte Aorta“)."""
    n = re.findall(r"(?<![\wäöüß])[A-ZÄÖÜ][\wäöüß]{3,}", teil)
    n = [w for w in n if not grad_wort(w) and not _seiten_wort(w)]
    return bool(n) and all(w.lower()[:5] in text for w in n)


def _angehaengt_teilen(satz):
    """„Lateralisation der Patella …, geringe Retropatellararthrose.“ → zwei Sätze: hängt an einem Befund ohne eigenen
    Diagnosenamen eine kurze Diagnose, ersetzte deren feste Beschreibung sonst den ganzen Satz (Befund ging verloren)."""
    m = re.match(r"^(.{15,}),\s+((?:geringe|mäßige|leichte|deutliche|beginnende|hochgradige|ausgeprägte)[rsn]?"
                 r"(?:\s+[\wäöüßÄÖÜ/-]+){1,3})\s*\.?\s*$", satz)
    if not m or _diagnosen(m[1]) or not _diagnosen(m[2]) or not br.has_pathology(m[1]):
        return [satz]
    return [m[1] + ".", m[2][:1].upper() + m[2][1:] + "."]


def _einarb_saetze(bef, erg):
    """Vorschlag-Punkt → [(Satz, Ergebnis-Teil | "")] + [Ergebnis-Teile ohne Befundsatz]: jeder Befundsatz einzeln (wie
    diktiert); vom Ergebnis des Vorschlags nur, was der Befund nicht schon nennt – angehängt an den passenden Satz."""
    ss = [x for s in saetze(bef) for x in _angehaengt_teilen(komposita(s))] if bef else []
    ss = [s if s.rstrip().endswith((".", "!", "?")) else s.rstrip() + "." for s in ss]
    ergs, frei, rest = [""] * len(ss), [], [()] * len(ss)

    def gemerkt(e):
        k = next((i for i, s in enumerate(ss) if any(_steht_in(x, s.lower()) for x in _diagnosen(e))), 0)
        rest[k] += (e[:1].upper() + e[1:] + ".",)
    alle = set().union(*[_diagnosen(s) for s in ss]) if ss else set()
    voll = " ".join(ss).lower()
    # Aufzählung im Ergebnis nur trennen, wenn jeder Teil seine eigene Diagnose hat (sonst gehört der Rest dazu)
    teile = []
    for e in saetze(komposita(erg)) if erg else []:
        stueck = [x.strip(" .") for x in re.split(r"[;,]\s+", e) if x.strip(" .")]
        teile += stueck if len(stueck) > 1 and all(_diagnosen(x) or _nomen_da(x, voll) for x in stueck) else [e.strip(" .")]
    for e in teile:
        d = _diagnosen(e)
        if ss and not d and _nomen_da(e, voll):
            gemerkt(e)
            continue
        if ss and (d <= alle or all(_steht_in(x, voll) for x in d)) and (d or not br.has_pathology(e)
                                                               or _norm_satz(e) in _norm_satz(voll)):
            gemerkt(e)
            continue                                       # steht schon im Befund → Ergebnis-Punkt kommt wie beim Diktat daraus
        e = e[:1].upper() + e[1:] + "."
        k = next((i for i, s in enumerate(ss) if not ergs[i] and _gleiche_stelle(s, e) and _familie_paar(s, e)), None)
        if k is None:
            k = next((i for i, s in enumerate(ss) if not ergs[i] and _gleiche_stelle(s, e) and _teilt_nomen(s, e)), None)
        if k is None and len(ss) == 1 and not ergs[0]:
            k = 0
        if k is None:
            frei.append(e)
        else:
            ergs[k] = e
    return list(zip(ss, ergs, rest)), frei


def _ergebnis_rest(intern, D):
    """Diagnose aus dem Ergebnis des eingearbeiteten Vorschlags, die im Befund steht, aber in keinem Ergebnis-Punkt des
    Abschnitts („Fingerpolyarthrose … (Heberden-Arthrose)“): Ergebnis-Teil des Vorschlags als eigener Punkt (nichts verlieren)."""
    teile = ng._abschnitte(intern)
    neu = False
    for s in D:
        for e in s.rest if s.herkunft == "einarb" else ():
            if re.match(r"^\s*(?:kein|ohne|unauffällig|regelrecht|altersentspr)", e, re.I):
                continue
            for t in teile:
                ei = next((i for i, z in enumerate(t["zeilen"]) if z.strip().lower().rstrip(":") == "## ergebnis"), None)
                if ei is None or not any(s.text.rstrip(". ")[:40] in z for z in t["zeilen"][1:ei]):
                    continue
                bef = " ".join(t["zeilen"][1:ei]).lower()
                erg = [i for i in range(ei + 1, len(t["zeilen"])) if t["zeilen"][i].strip()]
                e_t = " ".join(t["zeilen"][i] for i in erg).lower()
                d = _diagnosen(e)
                fehlt = [x for x in d if not _steht_in(x, e_t)]
                if not fehlt or not all(_steht_in(x, bef) for x in d):
                    break
                neu = True
                if erg and not any(br.has_pathology(t["zeilen"][i]) for i in erg):
                    t["zeilen"][erg[0]:erg[-1] + 1] = [e]
                else:
                    t["zeilen"].insert((erg[-1] + 1) if erg else ei + 1, e)
                break
    return _teile_text(teile) if neu else intern


def _verschmelzen_mit(D, satz):
    """Index des übernommenen Senf-Satzes, den dieser Diktat-Satz ergänzt (gleiche Diagnose, keine andere Struktur), sonst None."""
    d_e, s_e = _diagnosen(satz), _struktur(satz)       # eingearbeitete Sätze: Grad/Seite/Verneinung im Diktat gilt
    ein = [k for k, x in enumerate(D) if x.herkunft == "einarb" and not x.nur_ergebnis and len(d_e) == 1
           and d_e <= _diagnosen(x.text) and s_e <= _struktur(x.text) and _gleiche_stelle(satz, x.text)]
    if ein:
        return ein[0] if len(ein) == 1 else None
    n_d = _vs_nomen(satz)
    diag = {_vs_stamm(w) for w in n_d if _VS_DIAG.match(w)}
    if len(diag) != 1 or re.match(r"^\s*(?:kein|keine|ohne)\b", satz, re.I):
        return None
    rest = {_vs_stamm(w) for w in n_d} - diag
    treffer = []
    for k, x in enumerate(D):
        if x.herkunft != "senf" or x.nur_ergebnis:
            continue
        n_s = {_vs_stamm(w) for w in _vs_nomen(x.text)}
        if diag <= n_s and rest <= n_s:
            treffer.append(k)
    return treffer[0] if len(treffer) == 1 else None


# kaiscribe-ws-regionswort-ergebnis-n1 (Georg 25.12.2026, RH3 „Thorax + Rippen“ zweimal diktiert → alles doppelt): NACHDIKTAT
# GEWINNT. Dieselbe Diagnose in einem späteren Diktat (gleiche Struktur, gleiche Höhe/Zahl, gleiche Seite, gleiche Region)
# ersetzt den früheren Satz an seiner Stelle; im selben Diktat wird nur die wörtliche Dopplung weggelassen. Andere Höhe,
# Seite, Lage oder Struktur = eigener Befund, nie zusammenlegen. Zählbare Läsionen nur bei lauter gleichen Zahlen.
_ND_KOPF_ENDE = re.compile(r"\s+(?:mit|ohne|bei|sowie|nach\s+Kellgren)\s|,\s|\s\(", re.I)
_ND_SEITE = re.compile(r"(?<![\wäöüß])(rechts|links|beidseits|bds|beiderseits|recht\w{0,2}|link\w{0,2})(?![\wäöüß])", re.I)
_ND_LAGE = re.compile(r"(?<![\wäöüß])(lateral|medial|ventral|dorsal|proximal|distal|basal|apikal|kranial|kaudal|zentral|ober|unter|"
                      r"mittler|hinter|vorder)\w{0,3}(?![\wäöüß])", re.I)
_ND_HOEHE = re.compile(r"(?<![\wäöüß])(?:(?:[CTLS]|Th|HWK|BWK|LWK|SWK)\s?\d{1,2}|\d{1,2}\.(?=\s))", re.I)
_ND_ZAEHLBAR = re.compile(r"zyste|herd|knoten|fraktur|läsion|raumforderung|verkalkung|kalzifikation|lymphknoten|konkrement|stein|"
                          r"metastase|polyp|lipom|hämangiom|adenom|granulom|osteophyt|sporn|fissur|ruptur|erguss|thromb", re.I)
_ND_FUELL = {"zeichen", "aspekt", "veränderung", "veränderungen", "bereich", "höhe", "grad", "beidseits", "rechts", "links"}


def _nd_schluessel(satz):
    s = " ".join((satz or "").split()).rstrip(".!? ")
    if not s or re.match(r"(?:kein\w*|ohne|nicht|sonst|ansonsten|im\s+übrigen|unauffällig\w*|regelrecht\w*|normal\w*)\b", s, re.I) \
            or br._VERLAUF.search(s) or not (ng.ergebnisrelevant_nb(s) or nvd is not None and ns._uebung() and nvd.nachdiktierbar(s)):
        return None
    kopf = _ND_KOPF_ENDE.split(s, maxsplit=1)[0]
    worte = re.findall(r"[A-Za-zÄÖÜäöüß][\wäöüß-]*", re.sub(r"-\s*(?=(?:zeichen|aspekt)\b)", "", kopf, flags=re.I))
    nomen, adj = set(), set()
    for i, w in enumerate(worte):
        if _ND_SEITE.fullmatch(w) or _ND_LAGE.fullmatch(w) or grad_wort(w) or re.fullmatch(r"(?:[CTLS]|Th|HWK|BWK|LWK)\d*", w):
            continue
        beiwort = i == 0 and len(worte) > 1 and re.search(r"(?:e|er|es|en|ig|ale)$", w) and not _VS_DIAG.match(w) \
            and any(x[:1].isupper() for x in worte[1:] if not _ND_HOEHE.match(x))
        if w[:1].isupper() and not beiwort:
            x = re.sub(r"(?:zeichen|aspekt)$", "", w.lower().replace("-", ""))
            if x and x not in _ND_FUELL:
                nomen.add(re.sub(r"(?:en|n|e|s)$", "", x) if len(x) > 5 else x)
        elif len(w) > 3 and w.lower() not in ("nach", "oder", "eine", "einer", "eines", "bereich"):
            adj.add(re.sub(r"(?:e[nrsm]?)$", "", w.lower()))
    if not nomen:
        return None
    seite = {("rechts" if x.lower().startswith("recht") else "links" if x.lower().startswith("link") else "beidseits")
             for x in _ND_SEITE.findall(s)}
    return {"nomen": nomen, "adj": adj, "seite": seite, "lage": {x.lower() for x in _ND_LAGE.findall(s)},
            "hoehe": tuple(sorted(re.sub(r"\s", "", x).upper() for x in _ND_HOEHE.findall(s))),
            "zahlen": tuple(sorted(re.findall(r"\d+(?:[.,]\d+)?", s))), "zaehlbar": bool(_ND_ZAEHLBAR.search(kopf))}


def _nd_ort(D, k):
    """Region (+ Seite), unter der Satz k diktiert wurde: eigene Region im Satz, sonst die letzte Ansage davor."""
    if k < len(D):
        r = cv.regionen(cv.kopf(D[k].text))
        if r:
            return frozenset(r)
    for x in reversed(D[:k]):
        w = x.text.strip().rstrip(".")
        if ng.ist_ansage(w):
            return frozenset(cv.regionen(w)) | frozenset(["knochen"] if re.search(r"hemithorax", w, re.I) else [])
    return frozenset()


def _nd_seite(D, k):
    """Seite, die für Satz k ANGESAGT ist („Rechts: …“, „Pressphlebographie des linken Beins.“): letzte Seiten-Ansage bis k."""
    for i in range(min(k, len(D) - 1), -1, -1):
        t = D[i].text.strip()
        m = re.match(r"(rechts|links|beidseits)\s*(?:[:.,]|$)|(rechte|linke)[srn]?\s+[A-ZÄÖÜ][\wäöüß]*\s*[:.,]", t, re.I)
        if m is None and i < k and not ng.ergebnisrelevant_nb(t) and not re.match(r"kein|ohne|nicht|unauff|regelrecht|normal", t, re.I):
            m = _ND_SEITE.search(t)
        if m:
            w = next(g for g in m.groups() if g).lower()
            return "rechts" if w.startswith("recht") else "links" if w.startswith("link") else "beidseits"
    return ""


def _nd_nerv(D, k):
    """Nerv und Seite, bei denen Satz k diktiert wurde (nerven-diagnose-n1, nur Übung) – „Verdickung im Karpaltunnel.“ rechts und
    links sind zwei Befunde, keine Dopplung."""
    if ns is None or not ns._uebung():
        return "", ""
    nerv = ""
    for x in reversed(D[:k + 1]):
        n = ns.nerv_finden(x.text)
        if n is not None and nerv and n.id != nerv:
            break
        nerv = n.id if n is not None else nerv
        if nerv and ns.seite_finden(x.text):
            return nerv, ns.seite_finden(x.text)
    return nerv, ""


def _nachdiktat(D, satz, ordnung):
    """→ (Index des früheren Satzes, Hinweis oder "") oder None (neuer Befund)."""
    n = _nd_schluessel(satz)
    if n is None:
        return None
    D2 = D + [_Satz(satz, ordnung)]
    ort = _nd_ort(D2, len(D))
    treffer = []
    for k, x in enumerate(D):
        if x.herkunft != "diktat" or x.nur_ergebnis:
            continue
        if any(a and b and a != b for a, b in zip(_nd_nerv(D2, k), _nd_nerv(D2, len(D)))):
            continue
        if x.ordnung[0] == ordnung[0]:                 # dasselbe Diktat: nur die wörtliche Dopplung an derselben Stelle
            if _norm_satz(x.text) == _norm_satz(satz) and (_nd_ort(D2, k) == ort or not _an_mehrteilig()):
                return k, ""
            continue
        a = _nd_schluessel(x.text)
        if a is None or a["nomen"] != n["nomen"] or a["adj"] != n["adj"] or a["hoehe"] != n["hoehe"]:
            continue
        if (a["seite"] and n["seite"] and a["seite"] != n["seite"]) or (a["lage"] and n["lage"] and a["lage"] != n["lage"]):
            continue
        if (_nd_seite(D2, k) or "".join(sorted(a["seite"]))) != (_nd_seite(D2, len(D)) or "".join(sorted(n["seite"]))) and (
                _nd_seite(D2, k) or _nd_seite(D2, len(D))):
            continue                                   # andere angesagte Seite (Beinvenen rechts/links) = eigener Befund
        if (a["zaehlbar"] or n["zaehlbar"]) and (a["zahlen"] != n["zahlen"] or a["seite"] != n["seite"]):
            continue
        if _an_mehrteilig() and not n["hoehe"] and not (ng.thorax_organ(satz) and any(
                re.search(r"thorax", t, re.I) for t in _AN_TITEL.get())) and _nd_ort(D2, k) != ort:
            continue
        treffer.append(k)
    if len(treffer) != 1:
        return None
    alt = D[treffer[0]].text.rstrip(". ")
    m = re.search(r"\s((?:ohne|mit)\s.+)$", alt)
    zusatz = m.group(1) if m else ""
    fehlt = zusatz and _norm_satz(zusatz) not in _norm_satz(satz)
    return treffer[0], (f"„{zusatz}“ aus dem früheren Diktat steht nicht mehr im Befund (neu: „{satz.rstrip('.')}“)" if fehlt else "")


# kaiscribe-uebung-korrekturen-20261220-rh9-n2 (Georg 20.12.2026 09:55, Nachtrag 13.4, Übung RH23, STEHENDE REGEL rg): „eine
# geringe Aufhellungszone um eine Hüft-Totalendoprothese ist immer ein Lockerungszeichen“. Diktierte Aufhellungszone/
# Lysesaum um TEP/Prothese/Schaft/Pfanne → Ergebnis-Punkt „… im Sinne von Lockerungszeichen“, Befund behält die Beschreibung
# wie diktiert; Normalsatz „Kein Nachweis von Lockerungszeichen …“ / „fest sitzend“ fällt weg. Nur rg (kp aus bis Peters Wort).
_TEP_AUFH = re.compile(r"(?:aufhellungs(?:zone|saum|säume|zonen|linie)|lysesaum|lysesäume|osteolyse)\w*[^.]{0,80}?"
                       r"(?:tep\b|totalendoprothese|endoprothese|prothese|prothesenschaft|schaft|pfanne)", re.I)
_TEP_NORMAL = re.compile(r"(?:kein\w*\s+(?:nachweis\s+von\s+|hinweis\s+auf\s+|anhalt\w*\s+für\s+)?lockerung\w*|fest\s+sitzend|"
                         r"festsitzend)", re.I)


_MARKE_ZWEI = re.compile(r"^\s*([A-ZÄÖÜ][\wäöüß-]+)\s+und\s+([A-ZÄÖÜ][\wäöüß-]+):\s*(\S.*)$")


def marke_rest(geruest, neu):
    """rh9-n2 (Georg 20.12.2026, RH22): Gerüst-Zeile „Iliosakralgelenke und Symphysenspalt: Normal weit …“ – ersetzt ein
    diktierter Satz zum ersten Teil (ISG-Arthrose) die ganze Zeile, fehlte der Normalsatz des zweiten Teils (Symphysenspalt)
    ganz. Kommt der zweite Teil im Befund nirgends mehr vor, steht „Symphysenspalt: Normal weit …“ wieder an der alten
    Stelle (vor der nächsten erhaltenen Gerüst-Zeile)."""
    g_z = str(geruest or "").split("\n")
    n_z = str(neu or "").split("\n")
    for gi, g in enumerate(g_z):
        m = _MARKE_ZWEI.match(g)
        if not m or g in n_z:
            continue
        zweit = m.group(2)
        if any(zweit.lower() in z.lower() for z in n_z):
            continue
        if not any(m.group(1).lower()[:6] in z.lower() or "si-gelenk" in z.lower() or "isg" in z.lower() for z in n_z):
            continue                                   # erster Teil nicht diktiert → Zeile bewusst weg, nichts tun
        nach = next((z for z in g_z[gi + 1:] if z.strip() and z in n_z), None)
        if nach is None or nach.startswith("## "):
            continue
        k = n_z.index(nach)
        n_z.insert(k, f"{zweit}: {m.group(3)}")
    return "\n".join(n_z)


def _tep_lockerung_an(kuerzel):
    k = str(kuerzel or "").strip().lower()
    return bool(k) and k in [str(x).lower() for x in (regeln().get("tep_lockerung") or {}).get("kuerzel") or []]


def _tep_normalsatz(x):
    """„Kein Nachweis von Lockerungszeichen (kein periprothetischer Aufhellungssaum …)“ / „… fest sitzend“ = Normalsatz."""
    x = (x or "").strip()
    return bool(_TEP_NORMAL.search(x)) and (bool(re.match(r"(?:kein|keine|ohne)\b", x, re.I))
                                           or bool(re.search(r"fest\s?sitzend", x, re.I)))


def tep_lockerung(intern):
    teile = ng._abschnitte(intern)
    # kaiscribe-handsatz-wortlaut-n1 (nur Übung rg): der Normalsatz „(kein periprothetischer Aufhellungssaum …)“ löschte sich selbst
    selbst = gd is not None and gd.wie_uebung("rg")
    auff = lambda z: _TEP_AUFH.search(z) if not selbst else any(_TEP_AUFH.search(z[a:e]) and not _tep_normalsatz(z[a:e])  # noqa: E731
                                                                for a, e in br.saetze_mit_lage(z))
    for t in teile:
        bef_i, erg_i = ng._rest_abschnitt(t)
        if not any(auff(t["zeilen"][i]) for i in bef_i + erg_i):
            continue
        for i in bef_i:
            z = t["zeilen"][i]
            neu = [z[a:e] for a, e in br.saetze_mit_lage(z) if not _tep_normalsatz(z[a:e])]
            if len(neu) != len(br.saetze_mit_lage(z)):
                t["zeilen"][i] = " ".join(x.strip() for x in neu).strip()
        for i in erg_i:
            z = t["zeilen"][i]
            if _TEP_AUFH.search(z) and not re.search(r"locker", z, re.I):
                t["zeilen"][i] = z.rstrip().rstrip(".") + " im Sinne von Lockerungszeichen."
    return "\n\n\n".join("\n".join(x["zeilen"]).strip() for x in teile).strip()


# ───────────────────────────── Rendern ─────────────────────────────
_OFFEN = re.compile(r"nichts geändert|bitte markieren")      # Gründe in st.nicht, die der Arzt noch klären muss


@dataclass
class Stand:
    text: str = ""
    intern: str = ""
    diktiert: List[list] = field(default_factory=list)
    grau: List[list] = field(default_factory=list)
    gekoppelt: List[list] = field(default_factory=list)
    rot: List[list] = field(default_factory=list)
    hinweise: List[str] = field(default_factory=list)
    notizen: List[str] = field(default_factory=list)
    meldungen: List[str] = field(default_factory=list)
    ziel: Optional[str] = None
    fertig: bool = False
    saetze: int = 0
    befehle: int = 0
    standard: List[list] = field(default_factory=list)       # Teil B: übernommene Senf-/Vorbefund-Stellen (Herkunft „Standard“)
    senf: List[dict] = field(default_factory=list)           # §8 nummerierte Senf-Punkte {nr, untersuchung, befund, ergebnis,
                                                             #    sperre, uebernommen, falsch}
    senf_falsch: List[dict] = field(default_factory=list)    # §8 „Senf n falsch“ (gesammelt, nie im Befund)
    einarbeiten: bool = False      # Knopf „einarbeiten“ zeigen (Vorschlag da + Schalter senf_einarbeiten)
    stt_hinweise: List[str] = field(default_factory=list)    # §8 Fachwörter aus dem Senf für die Spracherkennung
    standardisiert: List[list] = field(default_factory=list)  # §9 [alt, neu] (Tagesliste „alter Wortlaut → Standard“)
    vorbefund_nachladen: bool = False                        # §9 Brief zu groß → Aufrufer lädt nach und rechnet neu
    bibliothek: List[dict] = field(default_factory=list)     # Satz-Bibliothek: genutzte Einträge {nr, alt, neu}
    satz_falsch: List[dict] = field(default_factory=list)    # „Satz N falsch“ → Aufrufer schaltet Eintrag N aus (Schalter)
    prompts: List[dict] = field(default_factory=list)        # diagnose-beschreibung-n1: fehlende KI-Antworten [{id, prompt}]
    beschrieben: List[str] = field(default_factory=list)     # … von der KI ergänzte Beschreibungssätze (farbig wie gekoppelt)
    beschreibungen: List[dict] = field(default_factory=list)  # … {titel, diktat, alt, neu} → Tagesliste (Wortlaut → Tabelle)
    hinweise_beschreibung: List[str] = field(default_factory=list)
    ganzes_diktat: dict = field(default_factory=dict)        # {weg, pruefen, fehler} (ganzes_diktat.py) → Prüfzeilen Schreibraum
    klass_vorschlag: List[dict] = field(default_factory=list)  # Vorschlagszeile [{id, text, grund, aktiv, gruppe, titel, rueck}] – nie im Befund
    birads: dict = field(default_factory=dict)      # {zeilen, pruef} Auswahlzeilen (birads_auswahl.py) – nie im Befund; {} = aus
    leistung_pruefen: List[str] = field(default_factory=list)  # Stufe „bild“: nur die CAS-Leistung widerspricht → Schreibraum
    nachdiktat: dict = field(default_factory=dict)  # nachdiktat.py: bestehender Befund aus der Vidierliste (fehlt in als_dict = nicht aktiv)

    klaeren: List[str] = field(default_factory=list)  # offene Punkte, die neben dem Befund stehen → gelb + Rückfrage im Schreibraum (fehlt = keine)
    nicht: list = field(default_factory=list)       # zusatzdiktat-n1: diktiert, aber nicht im Befund [{text, grund, inhalt}]
    cursor: dict = field(default_factory=dict)      # nachsatz.py: {an, pos} – Oberfläche darf „cursor“-Ereignisse schicken

    def als_dict(self):
        return {k: v for k, v in self.__dict__.items() if k not in ("nachdiktat", "nicht", "cursor", "klaeren") or v}


HANDTEXT = contextvars.ContextVar("nb_handtext", default="")   # von Hand geänderter Stand wörtlich (nachsatz.py, Übung reicht nur intern herein)
GERUEST = contextvars.ContextVar("nb_geruest", default="")     # Gerüst ohne Handänderung („Das Knie noch einmal“ nach einer Handänderung)


class _Stapel(list):
    """Rückgängig-Stapel; mit = Rücknahme, die zum nächsten Schritt gehört („Das Knie noch einmal: X“)."""
    mit = None

    def append(self, f):
        g, self.mit = self.mit, None
        super().append(f if g is None else lambda: (f(), g()))


def _ordnungszahl(s, D):
    """„Korrigiere 6. Rippe“ nach „Fraktur der 5. Rippe“: gemeint ist die Rippe, nicht Ergebnis-Punkt 6."""
    m = re.match(r"^\s*(?:bitte\s+)?korrigiere?n?\s+(?:auf\s+)?(?:die\s+)?\d+[.:]\s+([A-ZÄÖÜ][\wäöüß]+)", s, re.I)
    return bool(m and D and D[-1].herkunft == "diktat" and re.search(r"\d+\.\s+" + re.escape(m.group(1)) + r"\b", D[-1].text, re.I))


_ORT_GLEICH = (re.compile(r"^(?:im\s+|am\s+)?(?:karpalkanal|karpaltunnel|carpalkanal|carpaltunnel)$", re.I), re.compile(r"[ck]arpal(?:kanal|tunnel)", re.I))


def _ort_da(text, ort):
    return bool(finden(text, ort)) or bool(_ORT_GLEICH[0].match(ort.strip()) and _ORT_GLEICH[1].search(text))


def ohne_punktrest(text):
    """Von Hand gelöschter Satz: ein übrig gebliebener einzelner „.“ verschwindet (auch „2. .“ im Ergebnis)."""
    zeilen = [z for z in str(text or "").split("\n") if not re.match(r"^\s*(?:\d+\.\s*)?[.,;]\s*$", z) or re.match(r"^\s*\d+\.\s*$", z)]
    return "\n".join(re.sub(r"(?<=[.!?:])[ \t]+[.,;](?=\s|$)|^[ \t]*[.,;][ \t]+(?=\S)", "", z) for z in zeilen)


def _punktsatz(s):
    s = " ".join(str(s or "").split())
    return s if s.endswith((".", "!", "?")) else s + "."


def _ergebnis_saetze(text):
    out, im = [], False
    for z in (text or "").split("\n"):
        if z.strip().startswith("#"):
            im = "ergebnis" in z.lower()
        elif im and z.strip():
            z = re.sub(r"^\s*\d+\.\s+", "", z)
            out += [z[a:e].strip() for a, e in br.saetze_mit_lage(z)]
    return out


@dataclass
class _Satz:
    text: str
    ordnung: tuple
    nur_ergebnis: bool = False
    herkunft: str = "diktat"      # "diktat" | "senf" | "einarb" (Teil B: Herkunft „Standard“, nicht als diktiert markiert)
    kopf: str = ""                # Satzkopf nur für die Zuordnung zum Abschnitt (Senf: Untersuchung)
    erg: str = ""                 # Senf: eigener Ergebnis-Satz (gekoppelt)
    nr: int = 0                   # Senf-Nummer
    rest: tuple = ()              # einarb: Ergebnis-Teile des Vorschlags, die der Befundsatz schon nennt (→ _ergebnis_rest)
    block: bool = False           # „Ergebnis: …“ wörtlich diktiert: im Nervenabschnitt gehören die folgenden Sätze dazu


def _bereiche(text, stuecke):
    out = []
    for s in stuecke:
        s = (s or "").strip()
        if not s:
            continue
        i = text.find(s)
        if i >= 0 and not any(a <= i < e for a, e in out):
            out.append([i, i + len(s)])
    return out


def _satz_falsch_nummern(ereignisse):
    """„Satz N falsch“ irgendwo in den Ereignissen → Nummern (gelten schon für diesen Befund)."""
    out = []
    for ev in ereignisse or []:
        for s in saetze(str((ev or {}).get("text") or "")):
            b = befehl(s)
            if b is not None and b.art == "satz_falsch":
                out += list(b.nummern)
    return out


def rendern(intern, ereignisse, templates, cas=None, ibl_saetze=(), ziel_start=None, senf=None, vorbefund=None,
            leistungen=None, antworten=None, kuerzel=None):
    """Wie _rendern; „Satz N falsch“ (Satz-Bibliothek) gilt sofort für den ganzen Befund (Senf/Vorbefund-Wortlaut).
    antworten (kaiscribe-diagnose-beschreibung-n1): KI-Antworten des Beschreibungs-Schritts {schluessel: Text}; None =
    Schritt aus (alte Aufrufer), {} = Schritt an, fehlende Antworten stehen in Stand.prompts."""
    if sb is None:
        return _rendern(intern, ereignisse, templates, cas, ibl_saetze, ziel_start, senf, vorbefund, leistungen,
                        antworten, kuerzel)
    sb.lokal_aus(_satz_falsch_nummern(ereignisse))
    try:
        return _rendern(intern, ereignisse, templates, cas, ibl_saetze, ziel_start, senf, vorbefund, leistungen,
                        antworten, kuerzel)
    finally:
        sb.lokal_aus(())


def fall_rendern(intern, ereignisse, templates, cas=None, ibl_saetze=(), basis="", ziel_start=None, senf=None,
                 vorbefund=None, leistungen=None, antworten=None, kuerzel=None, bild=None, alter=None, hand=False, geschlecht=None,
                 birads=None):
    """EIN Weg für EXE (nb_sitzung.Sitzung) und Übung (befund_kette._nb_fassung, kaiscribe-nur-befund-exe-n1):
    basis = von Hand geänderter Stand (dann ist er die Grundlage, ohne IB-Lab-Sätze), sonst das Gerüst intern.
    birads = Merkmal-Katalog (kaiscribe-birads-auswahl-n1: Übungsdienst bzw. X:\\KaiScribe\\Daten; None = Auswahl aus).
    bild = Senf-Ablage im Rohzustand (Seitenmarker, auch solange der Senf läuft; None = senf) – nur Stufe „bild“."""
    ns_an, am_cursor, br_lauf = False, None, None
    if funktion_an("brust_regeln", kuerzel) and (ba.ist_brust(intern, leistungen) or ba.ist_brust(basis, [])):
        import brust_regeln as bre  # noqa: PLC0415 – baut auf diesem Modul auf
        intern = bre.geruest_abschnitt(intern, leistungen)      # „… – Screening“ / „…, kurativ“ schon im Grundgerüst
        if ereignisse:
            intern, basis, ereignisse, br_lauf = bre.vorbereiten(intern, basis, ereignisse, leistungen)
    unt_weg = []
    if ereignisse and funktion_an("brust_regeln", kuerzel):     # „das Hüftgelenk bitte rauslöschen“ bei mehreren Untersuchungen
        import brust_regeln as bre  # noqa: PLC0415
        intern, basis, ereignisse, unt_weg = bre.untersuchung_weg(intern, basis, ereignisse)
    an_h, nerv, n_wahl = [], False, ""
    if da_ is not None and regel_an("ansage_nie_im_befund", kuerzel):
        nerv = ns is not None and regel_an("nerven_regeln", kuerzel) and ns.regeln_0101() and nerv_fall(basis or intern, ereignisse, cas, kuerzel)
        if nerv:
            ereignisse, n_wahl = da_.wahl_lesen(ereignisse)
        ereignisse, an_h = da_.vorbereiten(ereignisse, intern or basis, nerv, cv.regionen)
    if eo is not None and br_lauf is None and regel_an("empfehlung_ergebnis", kuerzel):
        ereignisse = [dict(e, text=eo.trennen(str(e.get("text") or ""), lambda s: befehl(s) is not None or stz is not None and stz.befehlssatz(s))) if (e or {}).get("art", "diktat") == "diktat" else e for e in ereignisse or []]
    if eo is not None and br_lauf is None and regel_an("ergebnis_diktiert", kuerzel):
        ereignisse = [dict(e, text=eo.teilen(str(e.get("text") or ""))) if (e or {}).get("art", "diktat") == "diktat" else e for e in ereignisse or []]
    if _nachsatz_ort(kuerzel) or any((e or {}).get("art") == "cursor" for e in ereignisse or []):
        import nachsatz as nas  # noqa: PLC0415 – baut auf diesem Modul auf
        ns_an = _nachsatz_ort(kuerzel)
        am_cursor = nas.rechnen(ereignisse, templates, GERUEST.get() or intern, kuerzel, basis or HANDTEXT.get()) if ns_an else None
        if am_cursor is not None:
            basis, ereignisse = am_cursor["basis"], am_cursor["ereignisse"]
        else:                      # Schalter aus: wie bisher ein gewöhnliches Diktat
            ereignisse = [dict(e, art="diktat") if (e or {}).get("art") == "cursor" else e for e in ereignisse or []]
    vt = ""
    if (basis or "").strip():
        intern, ibl_saetze = intern_aus_text(basis), []
    elif leistungen:   # n12 (RH73): gesprochener Titel „Hüftgelenk beidseits in 2 Ebenen.“ bei CAS „Becken“ → Hüft-Vorlage
        intern, vt = ng.vorlage_nach_titel(intern, ereignisse, templates, leistungen, ibl_saetze)
    # kaiscribe-rho-immer-automatisch-n1 (Georg 31.12.2026): Rho-Schlussbefund von selbst; KI und Regeln sehen ihn nie
    intern, ereignisse, r_lauf = ra.vorbereiten(intern, ereignisse, bool(hand or (basis or "").strip()), senf, cas)
    b_lauf, marke_w = None, ba.MEHR.set(funktion_an("brust_regeln", kuerzel)) if ba is not None else None
    if birads_auswahl_an(kuerzel) and ba.ist_brust(intern, leistungen):     # birads-auswahl-n2: „Herdlesion“ → „Herdläsion“, nur Brust
        ereignisse = ba.hoerfehler(ereignisse)
    if birads and birads_auswahl_an(kuerzel):
        ereignisse, intern, b_lauf = ba.vorbereiten(ereignisse, intern, birads)
    elif any((e or {}).get("art") == "birads" for e in ereignisse or []):
        ereignisse = [e for e in ereignisse if (e or {}).get("art") != "birads"]
    marke_b = _LAUF_BIRADS.set(b_lauf)
    marke_br = _LAUF_BRUST.set(br_lauf)
    marke = _LAUF_BILD.set(bild if isinstance(bild, dict) else senf)
    marke_h = _LAUF_HAND.set(bool((basis or "").strip()))
    marke_r = _LAUF_RHO.set(r_lauf)
    marke_g = ke.HAND.set(bool(hand or (basis or "").strip())) if ke is not None else None
    marke_a = ke.ALTER.set(alter) if ke is not None else None      # Meyerding aus mm nur bei Erwachsenen
    marke_s = ke.GESCHLECHT.set(geschlecht) if ke is not None else None      # … über die Wirbeltiefe von Frauen/Männern
    try:
        st = rendern(intern, ereignisse or [], templates, cas, ibl_saetze, ziel_start=ziel_start, senf=senf,
                     vorbefund=vorbefund, leistungen=list(leistungen or []), antworten=antworten, kuerzel=kuerzel)
    finally:
        _LAUF_BIRADS.reset(marke_b)
        _LAUF_BRUST.reset(marke_br)
        if marke_w is not None:
            ba.MEHR.reset(marke_w)
        _LAUF_BILD.reset(marke)
        _LAUF_HAND.reset(marke_h)
        _LAUF_RHO.reset(marke_r)
        if ke is not None:
            ke.ALTER.reset(marke_a)
            ke.GESCHLECHT.reset(marke_s)
            ke.HAND.reset(marke_g)
    if vt and vt not in st.hinweise:
        st.hinweise.append(vt)
    if eo is not None and regel_an("empfehlung_ergebnis", kuerzel):
        st.hinweise = eo.ohne_empfehlung(st.hinweise, cv.regionen)
    if nerv:                                   # kaiscribe-nerven-regeln-0101-n1: nie still Rohdiktat ohne Ergebnis, Seite fehlt → Hinweis
        zeilen_n = da_.wahl_zeilen(n_wahl, st.hinweise, st.text)
        st.klass_vorschlag = list(st.klass_vorschlag or []) + zeilen_n
        if zeilen_n and not n_wahl:
            st.hinweise = list(dict.fromkeys(da_.NERV_WAEHLEN.format(s=h.split("„", 1)[-1].rstrip("“")) if h.startswith(ns.NERV_UNKLAR[:18]) else h for h in st.hinweise))
        st.klaeren = list(dict.fromkeys(list(st.klaeren or []) + da_.offene_punkte(st.hinweise)))
        st.stt_hinweise = list(dict.fromkeys(list(da_.STT_BEGRIFFE) + list(st.stt_hinweise or [])))
    if an_h:                                   # Ansage nur am Nerv erkannt: nichts verschwindet still
        st.hinweise += [h for h in an_h if h not in st.hinweise]
        st.klaeren = list(dict.fromkeys(list(st.klaeren or []) + an_h))
    # Nachtrag 9/10: Diktat ohne Vorlage → Hinweis je Leistung ohne Vorlage; Sammelposten wie „24/30“ bleiben still
    ohne = [(x.get("text") or x.get("kurz") or "").strip() for x in (leistungen or []) if isinstance(x, dict)
            and not x.get("vorlage") and not re.match(r"^\s*\d+\s*[/x×]\s*\d+\s*$", x.get("text") or "")]
    if not (intern or "").strip():     # ohne Gerüst gibt es keinen Abschnitt zuzuordnen (24/30 allein: keine Zeile)
        st.hinweise = [h for h in st.hinweise if "Abschnitt noch nicht klar" not in h]
    if ohne and not (intern or "").strip() and any((e or {}).get("text", "").strip() for e in (ereignisse or [])):
        h = f"Keine Vorlage für Leistung {', '.join(ohne)} – Titel bitte diktieren („Titel …“)"
        if h not in st.hinweise:
            st.hinweise.append(h)
    st.meldungen += [x for x in unt_weg if x not in st.meldungen]
    if br_lauf is not None:
        st.meldungen += [x for x in br_lauf.meldungen if x not in st.meldungen]
    if am_cursor is not None:
        st = nas.abschliessen(st, am_cursor)
        if br_lauf is not None and am_cursor["woertlich"]:     # Text gilt wörtlich: nur die Hinweise
            _t, _n, h_br, k_br = bre.abschliessen(st.intern, br_lauf)
            st.hinweise += [h for h in h_br if h not in st.hinweise]
            st.klaeren = list(dict.fromkeys(list(st.klaeren or []) + k_br)) or None
    if ns_an:
        st.cursor = {"an": True, **({"pos": am_cursor["pos"]} if am_cursor and am_cursor["woertlich"] and am_cursor["pos"] is not None else {})}
    return st


def nerv_fall(text, ereignisse, cas, kuerzel):
    """Nervensonographie? Gebucht, im Titel oder (ohne Gerüst) im Diktat."""
    if ns.aktiv_im_fall(cas, kuerzel) or any(_NERV_TITEL.search(z) for z in str(text or "").split("\n") if z.startswith("## ")):
        return True
    return not str(text or "").strip() and ns.diktat_ist_nerv(" ".join(str((e or {}).get("text") or "") for e in ereignisse or []), kuerzel)


def _nachsatz_ort(kuerzel):
    """Diktat am Cursor für diesen Arzt an diesem Ort eingeschaltet? (nachsatz.an, ohne das Modul zu laden)"""
    return funktion_an("cursor_nachsatz", kuerzel)


def _rendern(intern, ereignisse, templates, cas=None, ibl_saetze=(), ziel_start=None, senf=None, vorbefund=None,
             leistungen=None, antworten=None, kuerzel=None):
    lauf = None
    if klassifikation_erkennen_an(kuerzel):    # Hörvarianten, „ohne Genant“, Klicks der Vorschlagszeile
        ereignisse, lauf = ke.vorbereiten(ereignisse)
    else:
        ereignisse = [e for e in ereignisse or [] if (e or {}).get("art") != "klass"]
    marke_k = _LAUF_KLASS.set(lauf)
    marke_e = sb.ERKENNEN.set(lauf is not None) if sb is not None else None
    intern, ereignisse = ng.isg_ansage(intern, ereignisse)       # „Iliosakralgelenk rechts a.-p.“ = Titel (Georg 27.12.2026)
    intern, ereignisse = ng.aufnahmen_ansage(intern, ereignisse, templates, kuerzel)   # „mit Schrägaufnahmen“, „Tunnelaufnahme“
    marke = _LAUF_KUERZEL.set(kuerzel)
    marke_an = _AN_TITEL.set(_an_titel_setzen(intern))
    marke_eh = _AN_EINHEIT.set(frozenset())
    try:
        return _rendern_kern(intern, ereignisse, templates, cas, ibl_saetze, ziel_start, senf, vorbefund, leistungen,
                             antworten, kuerzel)
    finally:
        _AN_EINHEIT.reset(marke_eh)
        _AN_TITEL.reset(marke_an)
        _LAUF_KUERZEL.reset(marke)
        _LAUF_KLASS.reset(marke_k)
        if sb is not None:
            sb.ERKENNEN.reset(marke_e)


_VGL_DATUM = re.compile(r"^im\s+vergleich\s+zu[rm]?\s+(?:voruntersuchung|voraufnahme|vorbefund)\s+vom\s+\d[\d.\s]*\d\s*,?\s+befund\s?konstanz\.?$", re.I)


def _befehl_mit_vorbefund(vorbefund, mk=None):
    """„Im Vergleich zur Voruntersuchung vom 03.05.2025 Befundkonstanz.“ ohne vorhandenen Vorbefund ist ein diktierter Satz, kein Befehl:
    er stünde sonst nirgends (kaiscribe-wortlaut-durchsicht-n1, nur Übung)."""
    fehlt = ng._uebungstexte_an() and not (isinstance(vorbefund, dict) and str(vorbefund.get("text") or "").strip())
    alt = lambda s: None if fehlt and _VGL_DATUM.match(" ".join((s or "").split())) else globals()["befehl"](s)  # noqa: E731
    if not mk:
        return alt
    import voruntersuchung as vu  # noqa: PLC0415

    def neu(s):
        b = alt(s)
        if b is None:
            v = vu.vergleich_diktat(s)
            if v and not v["rest"] and (mk["nur"] or v["label"]):
                return Befehl("unveraendert", regionen=frozenset({"mamma"}) if v["label"] else frozenset())
        return b
    return neu


_SKOR_MASS = re.compile(r"^\s*(?:korrigiere|korrigier|korrigieren|korrektur)\s*:?\s+(?:auf\s+)?\d+(?:[.,]\d+)?\s*(?:mm|cm|ml|ccm|grad|°|%)[²³23]?\W*$", re.I)


def _vu_hinweis(datum):
    import voruntersuchung as vu  # noqa: PLC0415
    return vu.marke_hinweis(datum)


def _vergleich_teilen(liste, mk):
    """„Im Vergleich zur Voruntersuchung Befundkonstanz, BI-RADS 2.“ → Vergleich + übriges Diktat (nur Mammographie)."""
    if not mk:
        return liste
    import voruntersuchung as vu  # noqa: PLC0415
    out = []
    for s in liste:
        v = vu.vergleich_diktat(s)
        if v and v["rest"] and (mk["nur"] or v["label"]):
            i = s.rstrip(" .!?").lower().rfind(v["rest"].rstrip(".").lower())
            out += [re.sub(r"[\s,;]+(?:und|sowie|bei)?[\s,;]*$", "", s[:i], flags=re.I) + ".", v["rest"]]
        else:
            out.append(s)
    return out


def _wie_text(text, vorlage):
    """Karte #1010: „Titel …“ hat den Abschnitt umbenannt – die Vorlage bekommt für die Schlussschritte dieselbe Überschrift."""
    return wr.vorlage_angleichen(text, vorlage) if wr is not None else vorlage


def _rendern_kern(intern, ereignisse, templates, cas=None, ibl_saetze=(), ziel_start=None, senf=None, vorbefund=None,
                  leistungen=None, antworten=None, kuerzel=None):
    """Gerüst intern + Ereignisse → Stand. ereignisse: [{"art": "diktat", "text": …}] (eingearbeiteter Abschnitt,
    auch Leisten-Klicks als Befehlstext) bzw. {"art": "ersetzen", "alt": <markierter Text>, "text": <Diktat>, "nr": k}
    (Markierung überdiktiert). ziel_start = gemerkte Einstellung des Arztes (Vidierliste/Schreibraum).
    Teil B: senf = Senf-Ablage des Falls (§8 „Senf n übernehmen“), vorbefund = Vorbefund der Brücke (§9 „unverändert“),
    leistungen = CAS-Leistungen (Senf-Titel, Mammo)."""
    st = Stand(ziel=ziel_start if ziel_start in ZIELE else None)
    mk_an = bool(mammo_teile(intern)[1]) and mammo_konstanz_an(kuerzel)      # kaiscribe-mammo-befundkonstanz-n1
    if mk_an and _hand_stand():
        intern = mammo_marke_zurueck(intern, vorbefund, leistungen, templates)
    intern = mammo_sperre_anwenden(intern, senf)   # §14: Vorschlag auffällig / Vara ≥ 76 → kein Mammo-Vorbefund
    mk = mammo_konstanz_stand(intern, vorbefund, senf, leistungen, templates) if mk_an else None
    befehl = _befehl_mit_vorbefund(vorbefund, mk)
    punkte = senf_punkte(senf, leistungen) if senf else []
    st.stt_hinweise = senf_stt_hinweise(senf, leistungen) if senf else []
    vb_ctx = {"vb": vorbefund, "leistungen": leistungen, "mk": mk}
    D: List[_Satz] = []
    ops = []                                   # Overlays auf intern: ("ersetzen", alt, neu, nr) / ("streiche", wort) / ("seite", ziel)
    nd_h: List[str] = []                       # Nachdiktat: Zusatz aus dem früheren Satz, der jetzt fehlt
    rueck = _Stapel()                          # Rückgängig-Stapel: Funktionen, die den letzten Schritt zurücknehmen

    def aktuell():
        return _intern_stand(intern, D, ops, templates, cas, ibl_saetze, vb_ctx=vb_ctx, kuerzel=kuerzel)

    st_h: List[str] = []                       # beim Streichen mit weggefallene Satzteile (nur Übung)
    # kaiscribe-nerven-diagnose-n3 (Georg 31.12.2026): Sätze an KaiScribe („Es betrifft das rechte Knie“) ausführen, nie schreiben
    # Ordi (gd.ORDI): Schalter saetze_einordnen.ordi bzw. Rückweg-Datei – die EXE zeigt „Nicht im Befund“ unter dem Befund (ordi-gleichstand-n1)
    # die Textquelle hat nur rg; wer sonst in der Übung angemeldet ist, steht in saetze_einordnen.uebung
    u = gd.UEBUNG.get() if gd is not None else False
    stz_an = stz is not None and (ng._uebungstexte_an() or str(u or "") in ((regeln().get("saetze_einordnen") or {}).get("uebung") or [])) \
        and (gd is None or not gd.ORDI.get() or funktion_an("saetze_einordnen"))
    nerv_an = stz_an and ns is not None and (ns.aktiv_im_fall(cas, kuerzel) or bool(_NERV_TITEL.search(intern or "")))
    if stz_an:
        befehl_alt = befehl

        def befehl(s):                         # noqa: F811 – dieselbe Erkennung, dazu die Angaben zur Untersuchung
            if isinstance(s, stz.Steuer):
                return Befehl(s.art, text=s.ort)
            b0 = befehl_alt(s)
            if b0 is not None:                 # „Korrigiere beim Thenarast: … mit …“ nennt einen Ort, nicht „alt mit neu“
                return None if b0.art == "ersetzen" and stz.korrektur_bei(s) else b0
            a = stz.angabe(s)
            return Befehl("angabe", seite=a[0], text=a[1]) if a is not None and angabe_ziel(a[0], a[1]) is not None else None

    def angabe_ziel(seite, region):
        """Titel, für den die Angabe gilt (Text), sonst None: Satz bleibt mit Prüfhinweis stehen (nie raten)."""
        titel = [x["titel"] for x in ng._abschnitte(intern) if x["titel"]] or [x["titel"] for x in ng._abschnitte(aktuell()) if x["titel"]]
        if nerv_an:
            n = [x for x in titel if stz.passt(region, x)] if region else titel
            return (n[0] if n else region) if seite or n and region else (region if seite else None)
        t_p = [x for x in titel if stz.passt(region, x)] if region else [x for x in titel if cv.regionen(x) & cv.PAARIG or ng.titel_seite(x)]
        if len(t_p) != 1 or seite and not (cv.regionen(t_p[0]) & cv.PAARIG or ng.titel_seite(t_p[0])):
            return None
        return None if seite and ng.titel_seite(t_p[0]) == "beidseits" != seite or seite == "beidseits" and ng.titel_seite(t_p[0]) in ("rechts", "links") else t_p[0]
    # kaiscribe-zusatzdiktat-n1 (Georg 31.12.2026): Ergänzung, Neudiktat, Korrektur mit Ort; was nicht in den Befund kommt, steht in st.nicht
    folge: List[str] = []                      # „Das Knie noch einmal.“ → der nächste Satz gehört dorthin

    def ort_titel(ort, titel=None):
        """Nennt ort genau eine Untersuchung? → Titel, sonst ""."""
        titel = titel if titel is not None else [x["titel"] for x in ng._abschnitte(intern) if x["titel"]]
        k = gd._ansage_ziel(ort + ".", titel) if gd is not None else None
        if k is not None:
            return titel[k]
        if all(stz._REGION.match(w) for w in ort.split() if not re.match(r"recht|link", w, re.I)):
            t = [x for x in titel if cv.regionen(ort) & cv.regionen(x)] if not stz._NERVWORT.search(ort) else [x for x in titel if stz.passt(ort, x)]
            t = [x for x in t if ng.titel_seite(x) in ("", None, "beidseits") or not re.search(r"recht|link", ort, re.I)
                 or ng.titel_seite(x)[:4] in ort.lower()] if len(t) > 1 else t
            return t[0] if len(t) == 1 else ""
        return ""

    def nicht_da(satz, grund, inhalt=None):
        """Aussage steht nicht im Befund: kurz neben dem Befund zeigen, mit einem Klick zurückholbar (nie der Befehl selbst)."""
        x = {"text": " ".join(str(satz).split()), "grund": grund, "inhalt": stz.inhalt(satz) if inhalt is None else inhalt}
        vorher = list(st.nicht)
        if x not in st.nicht:
            st.nicht.append(x)
        if len(rueck) == rueck_vor[0]:
            rueck.append(lambda v=vorher: st.nicht.__setitem__(slice(None), v))
        else:
            letzte = rueck.pop()
            rueck.append(lambda f=letzte, v=vorher: (f(), st.nicht.__setitem__(slice(None), v)))

    rueck_vor = [0]

    def neu_teil(ort, satz, ordnung):
        """„Das Knie noch einmal“: nur was zu diesem Teil diktiert ist, fällt weg; alles andere bleibt."""
        nonlocal intern
        raus, alt_ops, alt_intern = [], list(ops), intern
        if ort == "-1":
            raus = [len(D) - 1] if D and D[-1].herkunft == "diktat" else []
        elif ort == "*":
            raus = [k for k, x in enumerate(D) if x.herkunft == "diktat"]
            ops[:] = [o_ for o_ in ops if o_[0] not in ("ersetzen", "saetze", "streiche", "wort_weg", "erg_zeile")]
        else:
            def stand(liste):
                return {x["titel"]: "\n".join(x["zeilen"]).strip() for x in ng._abschnitte(
                    _intern_stand(intern, liste, ops, templates, cas, ibl_saetze, vb_ctx=vb_ctx, kuerzel=kuerzel))}
            t = ort_titel(ort)
            if t:
                voll = stand(D)
                for k, x in enumerate(D):
                    if x.herkunft != "diktat":
                        continue
                    ohne = stand(D[:k] + D[k + 1:])
                    anders = [y for y in voll if ohne.get(y) != voll[y]]
                    if anders and any(ort_titel(ort, [y]) for y in anders) and (len(anders) == 1 or ort_titel(ort, [x.text])):
                        raus.append(k)
                g_teile = {ort_titel(ort, [y["titel"]]): y["zeilen"] for y in ng._abschnitte(GERUEST.get()) if y["titel"]} if _hand_stand() else {}
                if g_teile.get(t) or len(g_teile) == 1 and "" not in g_teile:
                    neu_z = next(v for k_, v in g_teile.items() if k_)
                    intern = _teile_text(["\n".join(neu_z if y["titel"] == t else y["zeilen"]).strip() for y in ng._abschnitte(intern)])
            else:
                raus = [k for k, x in enumerate(D) if x.herkunft == "diktat" and finden(x.text, ort)]
        if ort == "*" and _hand_stand() and GERUEST.get().strip():
            intern = GERUEST.get()
        if not raus and ops == alt_ops and intern == alt_intern:
            if _hand_stand() and ort != "-1":
                return nicht_da(satz, "von Hand geänderter Text bleibt – zum Ersetzen bitte markieren", "")
            st.meldungen.append("Dazu ist noch nichts diktiert")
            return None
        alt_d = list(D)

        def zurueck():
            nonlocal intern
            D[:], ops[:], intern = alt_d, alt_ops, alt_intern
        if getattr(satz, "mit", False):        # „Das Knie noch einmal: X“ ist EIN Schritt
            rueck.mit = zurueck
        else:
            rueck.append(zurueck)
        weg = [D[k] for k in raus]
        D[:] = [x for k, x in enumerate(D) if k not in raus]
        if prot is not None:
            prot.entfernt = [x.text for x in weg]
        st.meldungen.append("✓ Neu diktiert: " + ({"*": "ganzer Befund", "-1": "letzter Satz"}.get(ort) or ort) + " – das frühere Diktat dazu ist weg")
        return None

    def korrigieren(s, letzte_op):
        """Gesprochene Korrektur: Ort genannt → Satz mit diesem Ort; sonst letzter diktierter Satz. → True = ausgeführt."""
        def setze(k, neu_k):
            alt_k = D[k]
            D[k] = _Satz(neu_k, alt_k.ordnung, alt_k.nur_ergebnis, "diktat", alt_k.kopf)
            rueck.append(lambda k=k, w=alt_k: D.__setitem__(k, w))
            st.meldungen.append(f"✓ Korrigiert: „{neu_k}“")
            if prot is not None:
                prot.korrigiert(neu_k, alt_k.text)
            return True

        def eindeutig(neu, ort):
            """Genau EIN diktierter Satz mit ort, in den neu passt; None = mehrere."""
            t = [(k, y) for k, x in enumerate(D) if x.herkunft == "diktat" and _ort_da(x.text, ort) and (y := skor._versuch(x.text, neu, False))]
            return t[0] if len(t) == 1 else (None if t else ())

        r = skor.korrektur(s)
        orte = stz.ort_korrektur(s) if stz_an else []
        if not stz_an or not stz.korrektur_bei(s):
            if letzte_op and r and re.fullmatch(r"(?:doch\s+)?(?:die\s+)?(?:rechts|links|beidseits|(?:rechte|linke)(?:\s+seite)?)", r.strip(" ."), re.I):
                sd = "beidseits" if re.search("beid", r) else "rechts" if re.search("recht", r, re.I) else "links"
                alt_o = ops[-1]                # „Es betrifft rechts. Nein, links.“
                neu_o = ("angabe", sd) + alt_o[2:] if alt_o[0] == "angabe" else (alt_o[0], re.sub(r"\b(?:rechts|links|beidseits)\b", sd, alt_o[1])) + alt_o[2:]
                ops[-1] = neu_o
                rueck.append(lambda w=alt_o: ops.__setitem__(-1, w))
                st.meldungen.append(f"✓ Korrigiert: Seite {sd}")
                if prot is not None:
                    prot.korrigiert(None)
                return True
            alt_k = D[-1] if D and D[-1].herkunft == "diktat" else None
            neu_k = skor.anwenden(alt_k.text, s) if alt_k is not None else None
            if neu_k:
                return setze(len(D) - 1, neu_k)
            if not stz_an:
                return False
        if stz_an and orte:
            for ort, neu in orte:
                e = eindeutig(neu, ort)
                if e:
                    return setze(*e)
                if e is None:
                    return False
            for ort, neu in orte:              # im sichtbaren Text (Vorschlag, von Hand geändert)
                jetzt = aktuell()
                paare = [(y, z) for y in dict.fromkeys(_befund_saetze(jetzt)) if _ort_da(y, ort) and (z := skor._versuch(y, neu, False))]
                b_paare = [x for x in paare if x[0] in _ergebnis_saetze(jetzt)]
                paare = [x for x in paare if x not in b_paare] or b_paare
                if len(paare) == 1:
                    paare += [x for x in b_paare if x not in paare] if len(b_paare) == 1 else []
                    ops.append(("saetze", tuple(paare), "", None, ordnung))
                    rueck.append(lambda: ops.pop())
                    st.meldungen.append(f"✓ Korrigiert: „{paare[0][1]}“")
                    if prot is not None:
                        prot.korrigiert(None)
                        prot.dazu_anweisung = f"Ersetze „{paare[0][0]}“ durch „{paare[0][1]}“."
                    return True
                if paare:
                    return False
        w = [x for x in re.findall(r"[A-ZÄÖÜ][a-zäöüß-]{3,}", r) if x.lower() not in ("grad", "höhe")] if stz_an and not orte else []
        if w:                                  # „Korrigiere Gonarthrose Grad 3“: gemeint ist der Satz mit der Gonarthrose
            t = [(k, y) for k, x in enumerate(D) if x.herkunft == "diktat" and all(finden(x.text, o_) for o_ in w)
                 and (y := skor._versuch(x.text, r, False))]
            if len(t) == 1:
                return setze(*t[0])
        return False
    ws_weg = []                                # „Streiche harmonische Kyphose“: kommt dann auch nicht als „Ansonsten …“ zurück

    def ws_schon_weg(wort):
        if ws is None or not (ng._uebungstexte_an() and ws.an(kuerzel)) or not ws.zurueck_moeglich(intern, wort, gd._teile):
            return False
        ws_weg.append(wort)
        rueck.append(lambda: ws_weg.pop())
        st.meldungen.append(f"✓ Gestrichen: „{wort}“")
        return True

    def senf_rein(nummern, ordnung, alle=False, ausser=(), ein=False):
        if not punkte:
            st.meldungen.append("⚠ Vorschlag ist (noch) nicht da – nichts übernommen")
            return
        if ein and einarbeiten_an(kuerzel):
            return senf_einarbeiten(nummern, ordnung, alle, ausser)
        if ein:
            st.meldungen.append("⚠ „Vorschlag einarbeiten“ ist hier nicht eingeschaltet – nichts geändert")
            return
        schon = {x.nr for x in D if x.herkunft in _VORSCHLAG}
        # kaiscribe-kp-evolution-kompakt-n1: steht der Vorschlag-Satz schon im Befund (Kompakt-Vorschlag beim Öffnen,
        # von Hand übernommen), gilt er als übernommen – nie doppelt
        basis_n = _norm_satz(intern)
        schon |= {p.nr for p in punkte if (p.befund or p.ergebnis)
                  and _norm_satz(p.befund or p.ergebnis) and _norm_satz(p.befund or p.ergebnis) in basis_n}
        if alle:
            wahl = [p for p in punkte if not p.sperre and p.nr not in schon and p.nr not in ausser]
            aus = [p.nr for p in punkte if p.sperre and p.nr not in schon and p.nr not in ausser]
            fehlt = [n for n in ausser if not any(p.nr == n for p in punkte)]
            if fehlt:
                st.meldungen.append(f"⚠ Vorschlag {', '.join(map(str, fehlt))} gibt es nicht (1–{len(punkte)})")
        else:
            fehlt = [n for n in nummern if not any(p.nr == n for p in punkte)]
            if fehlt:
                st.meldungen.append(f"⚠ Vorschlag {', '.join(map(str, fehlt))} gibt es nicht (1–{len(punkte)})")
            wahl = [p for p in punkte if p.nr in nummern and p.nr not in schon]
            aus = []
        n_vor = len(D)
        for p in wahl:
            kopf = _senf_kopf(p.untersuchung)
            if p.befund:
                D.append(_Satz(p.befund, ordnung, False, "senf", kopf, p.ergebnis, p.nr))
            else:
                D.append(_Satz(p.ergebnis, ordnung, True, "senf", kopf, "", p.nr))
        dazu = len(D) - n_vor
        if dazu:
            rueck.append(lambda n=dazu: [D.pop() for _ in range(n)])
            st.meldungen.append(f"✓ Vorschlag {', '.join(str(p.nr) for p in wahl)} übernommen"
                                + (f" (nicht dabei: {', '.join(map(str, aus))} – ⚠/Trauma/Tumor, nur einzeln)" if aus else ""))
        elif not st.meldungen or not st.meldungen[-1].startswith("⚠ Vorschlag"):
            st.meldungen.append("Vorschlag: nichts (mehr) zu übernehmen"
                                + (f" – {', '.join(map(str, aus))} nur einzeln (⚠/Trauma/Tumor)" if aus else ""))

    basis_ein = {"nr": set(), "saetze": []}    # eingearbeitete Punkte, deren Sätze schon in der Grundlage (Feld) standen

    def in_basis(satz):
        """Satz steht schon im Befundfeld (Vorschlag beim Öffnen, von Hand geändertes Feld): → Wortlaut dort oder None."""
        n = _norm_satz(satz)
        d = _diagnosen(satz)
        for z in (intern or "").split("\n"):
            if not z.strip() or z.strip().startswith(("##", "⚠")):
                continue
            for a, e in br.saetze_mit_lage(z):
                x = z[a:e].strip()
                xn = _norm_satz(x)
                if n and xn and (n == xn or (len(n) > 12 and n in xn)):
                    return x
                if d and d == _diagnosen(x) and _gleiche_stelle(satz, x) and _grade(satz) == _grade(x) \
                        and _struktur(satz) <= _struktur(x):
                    return x
        return None

    def senf_einarbeiten(nummern, ordnung, alle, ausser):
        """kaiscribe-vorschlag-einarbeiten-n1 (Georg 25.12.2026): Punkte wie ein Diktat derselben Diagnosen – jeder Satz
        einzeln, läuft durch feste Regeln + Beschreibungs-Schritt (Endstand). Schon übernommene Sätze werden ersetzt (nie
        doppelt), das Diktat gewinnt, Seite/Titel/„diktiert“ bleiben unberührt wie beim Übernehmen."""
        fertig = {x.nr for x in D if x.herkunft == "einarb"} | basis_ein["nr"]
        fehlt = [n for n in (ausser if alle else nummern) if not any(p.nr == n for p in punkte)]
        if fehlt:
            st.meldungen.append(f"⚠ Vorschlag {', '.join(map(str, fehlt))} gibt es nicht (1–{len(punkte)})")
        drin = {x.nr for x in D if x.herkunft == "senf"}      # schon einzeln übernommen → darf „alle“ mit einarbeiten
        wahl = [p for p in punkte if p.nr not in fertig and
                (p.nr not in ausser and (not p.sperre or p.nr in drin) if alle else p.nr in nummern)]
        aus = [p.nr for p in punkte if alle and p.sperre and p.nr not in fertig and p.nr not in ausser and p.nr not in drin]
        if not wahl:
            if not fehlt:
                st.meldungen.append("Vorschlag: nichts (mehr) einzuarbeiten"
                                    + (f" – {', '.join(map(str, aus))} nur einzeln (⚠/Trauma/Tumor)" if aus else ""))
            return
        alt_d, alt_nr, alt_s = list(D), set(basis_ein["nr"]), list(basis_ein["saetze"])

        def zurueck():
            D[:] = alt_d
            basis_ein["nr"], basis_ein["saetze"] = set(alt_nr), list(alt_s)
        rueck.append(zurueck)
        nur_ueb = []
        for p in wahl:
            kopf = _senf_kopf_kurz(p.untersuchung)
            stelle = [k for k, x in enumerate(D) if x.herkunft == "senf" and x.nr == p.nr]
            zusatz = re.match(r"\s*za\s?\d", p.untersuchung or "", re.I)    # Zusatzaufnahme: gleicher Satz schon im Hauptpunkt
            if _EIN_NICHT.search(p.untersuchung or ""):       # Mammographie/DEXA: eigene Regeln – bleibt 1:1
                nur_ueb.append(p.nr)
                if not stelle:
                    D.append(_Satz(p.befund or p.ergebnis, ordnung, not p.befund, "senf", kopf, p.ergebnis if p.befund else "", p.nr))
                continue
            if stelle:                      # schon übernommen (evtl. mit „ohne …“/„Streiche …“ gekürzt): genau diesen Stand
                x = D[stelle[0]]
                bef, erg = ("", x.text) if x.nur_ergebnis else (x.text, x.erg)
            else:
                bef, erg = p.befund, p.ergebnis
            paare, frei = _einarb_saetze(bef, erg)
            neu = []
            for s, e, rest in paare:
                if zusatz and any(x.herkunft == "einarb" and _norm_satz(x.text) == _norm_satz(s) for x in D):
                    basis_ein["nr"].add(p.nr)
                    continue
                steht = in_basis(s) if not stelle else None
                if steht:
                    basis_ein["saetze"].append(steht)
                    basis_ein["nr"].add(p.nr)
                    continue
                s2 = diktat_gewinnt(s, p.nr)
                if s2:
                    neu.append(_Satz(s2, ordnung, False, "einarb", _senf_kopf_satz(kopf, s2), e, p.nr, rest))
                else:
                    basis_ein["nr"].add(p.nr)      # schon diktiert
            for e in frei:
                if not (in_basis(e) if not stelle else None):
                    neu.append(_Satz(e, ordnung, False, "einarb", _senf_kopf_satz(kopf, e), "", p.nr))   # neue Diagnose nur im Ergebnis: wie diktiert
            if stelle:
                D[stelle[0]:stelle[0] + 1] = neu
            else:
                D.extend(neu)
        ok = [str(p.nr) for p in wahl if p.nr not in nur_ueb]
        if ok:
            st.meldungen.append(f"✓ Vorschlag {', '.join(ok)} eingearbeitet"
                                + (f" (nicht dabei: {', '.join(map(str, aus))} – ⚠/Trauma/Tumor, nur einzeln)" if aus else ""))
        if nur_ueb:
            st.meldungen.append(f"✓ Vorschlag {', '.join(map(str, nur_ueb))} übernommen (Mammographie/DEXA: Wortlaut bleibt)")

    def diktat_gewinnt(satz, nr):
        """Zum Vorschlag-Satz schon Diktiertes derselben Diagnose/Stelle: → "" (Diktat gilt), gekürzter oder ganzer Satz."""
        d = _diagnosen(satz)
        weg = set()
        for x in D:
            if x.herkunft != "diktat":
                continue
            g = _diagnosen(x.text) & d
            # andere Struktur im Diktat (z. B. Retropatellararthrose ↔ Gonarthrose) ist schon über den Diagnosestamm getrennt;
            # übrige Hauptwörter („der LWS“, „Trochanter“) müssen im Vorschlag-Satz vorkommen
            if g and _struktur(x.text) <= _struktur(satz) and _gleiche_stelle(x.text, satz):
                weg |= g
        if not weg:
            return satz
        if d <= weg:
            return ""
        kurz = _teil_ohne_diagnose(satz, weg)
        if kurz:
            return kurz
        st.rot.append(f"{PRUEF}Vorschlag {nr} neben dem Diktat – bitte prüfen: „{satz}“")
        return satz

    def ersetzen(alt, neu, ordnung, nr=None, quelle="Korrigiert"):
        neu = " ".join((neu or "").split()).strip()
        exakt = nr is not None
        kand = [(i, s) for i, s in enumerate(D) if (alt.strip() in s.text if exakt else finden(s.text, alt))]
        if len(kand) > 1 and not exakt and grad_wort(alt.split()[0] if alt.split() else ""):
            kand = kand[-1:]       # Grad: im zuletzt diktierten Satz ändern – die Kopplung zieht die anderen nach
        if len(kand) == 1:
            i, s = kand[0]
            wo = finden(s.text, alt, 0 if exakt else None)
            if len(wo) == 1:
                alt_satz = D[i]
                D[i] = _Satz(_ersetzen_text(s.text, wo[0][0], wo[0][1], neu), ordnung, s.nur_ergebnis)
                rueck.append(lambda i=i, a=alt_satz: D.__setitem__(i, a))
                st.meldungen.append(f"✓ {quelle}: „{s.text[wo[0][0]:wo[0][1]]}“ → „{neu}“")
                return True
        jetzt = aktuell()
        if not exakt and ng.titel_wort_ersetzen(jetzt, alt, neu)[1]:
            # kaiscribe-rh76-n2 Nachtrag 5.3 (Georg RH36): „Ersetze/Streiche Weichteile … durch X“, „statt Weichteile X“
            # wirken auch auf den Titel (Wort steht in genau einem Titel → dort ersetzt, Befundtext bleibt)
            ops.append(("titel_ersetzen", alt, neu, None, ordnung))
            rueck.append(lambda: ops.pop())
            st.meldungen.append(f"✓ {quelle} im Titel: „{alt}“ → „{neu}“")
            return True
        wo = finden(jetzt, alt, nr)
        if len(wo) == 1:
            ops.append(("ersetzen", jetzt[wo[0][0]:wo[0][1]], neu, nr if exakt else None, ordnung))
            rueck.append(lambda: ops.pop())
            st.meldungen.append(f"✓ {quelle}: „{jetzt[wo[0][0]:wo[0][1]]}“ → „{neu}“")
            return True
        grund = "nicht gefunden" if not wo else f"{len(wo)}× gefunden – nicht eindeutig"
        st.rot.append(f"{PRUEF}{quelle} „{alt}“ → „{neu}“ {grund} – bitte klären")
        st.meldungen.append(f"⚠ {quelle}: „{alt}“ {grund}")
        return False

    quitt = {"alle": False, "bis": 0, "zeilen": set(), "neben": (0, 0)}   # Prüfzeilen weg (Sprache „Prüfzeile weg“ / Klick ×)

    def punkt_ziel(n, senf):
        """kaiscribe-senf-korrigieren-pruefzeile-n1: „Senf n“ = übernommener Senf-Punkt n, sonst wie „Punkt n“ = Ergebnis-Punkt n
        im aktuellen Befund (so nummeriert, wie der Arzt ihn sieht). → ("D", i) | ("zeile", Ergebnis-Zeile) | (None, grund)."""
        if senf:
            i = next((k for k in range(len(D)) if D[k].herkunft in _VORSCHLAG and D[k].nr == n), None)
            if i is not None:
                return "D", i
            if punkte and not any(p.nr == n for p in punkte):
                return None, f"nicht gefunden (Vorschlag hat nur 1–{len(punkte)})"
            if any(p.nr == n for p in punkte):
                return "neu", None           # nicht übernommen → das Diktierte kommt als neuer Satz
        jetzt = br.ergebnis_nummerieren(aktuell())
        pts = _ergebnis_punkte(jetzt)
        treffer = [z for k, z in pts if k == n]
        if not treffer:
            return None, (f"nicht gefunden (Ergebnis hat nur 1–{len(pts)})" if pts else "nicht gefunden – noch kein Ergebnis-Punkt")
        if len(treffer) > 1:
            return None, f"{len(treffer)}× vorhanden – nicht eindeutig"
        zeile = treffer[0]
        z_n = _norm_satz(zeile)
        for k in range(len(D) - 1, -1, -1):          # wem gehört der Punkt? (ohne diesen Satz fehlt er)
            if _norm_satz(D[k].erg or "") == z_n or _norm_satz(D[k].text) == z_n:
                return "D", k
        for k in range(len(D) - 1, -1, -1):
            ohne = br.ergebnis_nummerieren(_intern_stand(intern, D[:k] + D[k + 1:], ops, templates, cas, ibl_saetze,
                                                         vb_ctx=vb_ctx, kuerzel=kuerzel))
            if z_n not in {_norm_satz(z) for _, z in _ergebnis_punkte(ohne)}:
                return "D", k
        return "zeile", zeile

    # kaiscribe-ganzes-diktat-n1 (Georg 25.12.2026): Protokoll dessen, was der Arzt der Reihe nach gesagt hat – daraus liest
    # die KI das GANZE Diktat (ganzes_diktat.py); der regelbasierte Weg hier bleibt Live-Anzeige und Rückfall
    prot = gd.Protokoll(D, rueck, punkte) if gd is not None and antworten is not None and gd.an(kuerzel) else None

    def d_merken():
        alt_d = list(D)
        rueck.append(lambda a=alt_d: D.__setitem__(slice(None), a))

    def im_vorschlag_ersetzen(von, satz, ordnung):
        """senf-ansage-prueffaelle-n1 (nur Übung): Diagnose des Vorschlags wird zum Diktat, der übrige Vorschlag bleibt unberührt."""
        import befund_texte as bt    # noqa: PLC0415
        k = next((k for k, x in enumerate(D) if x.herkunft in _VORSCHLAG and bt.ohne_satz(x.text, von) != " ".join(x.text.split())), None)
        if k is None:
            return False
        d_merken()
        x = D[k]
        t2, e2 = bt.ohne_satz(x.text, von), bt.ohne_satz(x.erg, von) if x.erg else ""
        D[k:k + 1] = ([_Satz(t2 or e2, x.ordnung, x.nur_ergebnis or not t2, x.herkunft, x.kopf, e2 if t2 else "", x.nr)] if t2 or e2 else [])
        D.append(_Satz(satz, ordnung))            # wie diktiert: Ansage und Anatomie bestimmen die Untersuchung
        if prot is not None:
            prot.kuerzen = (x.nr, lambda t: bt.ohne_satz(t, von))
        return True

    for ei, ev in enumerate(ereignisse or []):
        art = (ev or {}).get("art") or "diktat"
        text = str((ev or {}).get("text") or "")
        if art == "pruef_weg":                 # Klick × an einer roten Prüfzeile (EXE/Übung)
            z = str(ev.get("zeile") or text or "")
            if z.strip():
                vorher = set(quitt["zeilen"])
                quitt["zeilen"].add(_pz_norm(z))
                rueck.append(lambda v=vorher: quitt.__setitem__("zeilen", v))
                st.meldungen.append("✓ Prüfzeile erledigt – entfernt")
            continue
        if art == "doch":                      # Klick „doch in den Befund“ an einer Zeile „Nicht im Befund“
            rueck_vor[0] = len(rueck)
            vorher = list(st.nicht)
            st.nicht[:] = [x for x in st.nicht if _norm_satz(text) not in (_norm_satz(x["inhalt"]), _norm_satz(x["text"]))]
            if text.strip() and not (stz_an and stz.befehlssatz(text)):
                for s in ([text] if prot is None else prot.saetze([text], lambda _s: None, ev)):
                    D.append(_Satz(_punktsatz(s), (ei, 0)))
                    rueck.append(lambda v=vorher: (D.pop(), st.nicht.__setitem__(slice(None), v)))
                    st.meldungen.append("✓ Doch in den Befund übernommen")
            continue
        if art == "ersetzen":
            alt = str(ev.get("alt") or "")
            befund_teil, dazu, weg = [], [], False
            for si, s in enumerate(saetze(text, teilen=False)):
                b = befehl(s)
                if stz_an and stz.befehlssatz(s):          # zusatzdiktat-n1: der Befehl selbst wird nie geschrieben
                    x_i = stz.inhalt(s)
                    if stz.STREICHT_MARKE.match(s):
                        weg = True
                        continue
                    if x_i and re.match(r"\s*(?:bitte\s+)?(?:korrigier|ersetz|änder)", s, re.I):
                        befund_teil.append(re.sub(r"^(?:in|auf|zu|durch)\s+", "", x_i, flags=re.I))
                        continue
                    if x_i or b is None:
                        dazu.append(s)
                        continue
                if b is None and stz_an and stz.fragment(s) and not re.match(r"\s*(?:links|rechts|beidseits)\b", s, re.I):
                    nicht_da(s, "abgebrochen")
                    continue
                if b is None:
                    befund_teil.append(s)
            neu = " ".join(befund_teil).strip()
            if alt.strip() and neu:
                if prot is not None:
                    prot.markierung(alt, neu)
                if not ersetzen(alt, neu.rstrip(".") if not alt.rstrip().endswith(".") else neu, (ei, 0),
                                ev.get("nr"), "Ersetzt markierten Text"):
                    pass
                if prot is not None:
                    prot.abschliessen()
            elif weg and alt.strip():
                if prot is not None:
                    prot.markierung(alt, "")
                ersetzen(alt, "", (ei, 0), ev.get("nr"), "Markierten Text gestrichen")
                if prot is not None:
                    prot.abschliessen()
            # Befehle im selben Abschnitt wie ein normales Diktat
            text = " ".join(s for s in saetze(text, teilen=False) if s in dazu or befehl(s) is not None and not (stz_an and stz.befehlssatz(s)
                            and (stz.STREICHT_MARKE.match(s) or s not in dazu and stz.inhalt(s))))
            if not text:
                continue
        liste_s, skor_an = _vergleich_teilen(saetze(text), mk), skor is not None and (ng._uebungstexte_an() or stz_an)
        if skor_an:                              # kaiscribe-nerven-diagnose-n2 (Georg 31.12.2026): „… rechts, nein links“
            for k_s, (x_s, h_s) in enumerate([skor.im_satz(x) if befehl(x) is None else (x, []) for x in liste_s]):
                liste_s[k_s] = x_s
                st_h.extend(h for h in h_s if h not in st_h)
        if stz_an:
            liste_s = stz.umschreiben(liste_s, befehl_alt, nerv_an, ort_titel, folge)
            for x_s in liste_s:                  # klingt wie eine Angabe, passt aber zu keinem Titel: Satz bleibt
                if befehl(x_s) is None and stz.angabe(x_s) is not None and (h := stz.UNSICHER.format(s=x_s.strip().rstrip("."))) not in st_h:
                    st_h.append(h)
        op_neu = False
        for si, s in enumerate(liste_s if prot is None else prot.saetze(liste_s, befehl, ev)):
            ordnung = (ei, si)
            b = befehl(s)
            rueck_vor[0], angabe_vor, op_neu = len(rueck), op_neu, False
            if stz_an and b is None and (stz.fragment(s) or stz.befehlssatz(s) and not skor.korrektur(s)):
                nicht_da(s, "abgebrochen" if stz.fragment(s) else "nicht verstanden – nichts geändert", "" if stz.fragment(s) else None)
                if prot is not None:
                    prot.korrigiert(None)
                continue
            if stz_an and b is not None and b.art == "punkt_korrigieren" and _ordnungszahl(s, D):
                s = re.sub(r"(\d+):\s", r"\1. ", s, count=1)
            if skor_an and (b is None or b.art == "punkt_korrigieren" and (_SKOR_MASS.match(s) or stz_an and _ordnungszahl(s, D))) and skor.korrektur(s):    # „… Korrigiere im Karpalkanal.“
                if not korrigieren(s, angabe_vor):
                    if prot is not None:
                        prot.korrigiert(None)
                    if stz_an:
                        nicht_da(s, "Korrektur passt nicht eindeutig – nichts geändert")
                    else:
                        h_k = skor.HINWEIS.format(k=s.strip().rstrip("."))
                        vor_h = list(st_h)
                        st_h.extend([h_k] if h_k not in st_h else [])
                        rueck.append(lambda h=vor_h: st_h.__setitem__(slice(None), h))
                st.saetze += 1
                continue
            if b is None:
                nur_e = ergebnis_kopf(s)
                von = next((v for n_, v in ev.get("statt") or [] if _norm_satz(n_) == _norm_satz(s)), "")
                if von and im_vorschlag_ersetzen(von, s, ordnung):      # „Standardbeschreibung übernehmen“ zu einem Vorschlag
                    st.saetze += 1
                    continue
                k_z = _zusatz_an_bezug(D, s) if not nur_e and _verschmelzen_an(kuerzel) else None
                if k_z is not None:        # rh9-n2 (Georg 20.12.2026, Nachtrag 15, RH25): „keine wesentliche Pseudarthrose“
                    alt_z = D[k_z]         # gehört an den Fraktur-Satz (Befund + Ergebnis), kein eigener Punkt
                    z_neu = s.strip().rstrip(".")
                    D[k_z] = _Satz(alt_z.text.rstrip().rstrip(".") + ", " + z_neu[:1].lower() + z_neu[1:] + ".", alt_z.ordnung,
                                   alt_z.nur_ergebnis, alt_z.herkunft if alt_z.herkunft not in _VORSCHLAG else "diktat", alt_z.kopf)
                    rueck.append(lambda k=k_z, w=alt_z: D.__setitem__(k, w))
                    st.saetze += 1
                    continue
                k_v = _verschmelzen_mit(D, s) if not nur_e and _verschmelzen_an(kuerzel) else None
                if k_v is not None:        # rh9-n2 (Georg 20.12.2026, RH16): Nachdiktat zum übernommenen Senf-Punkt
                    alt_v = D[k_v]
                    rest_v = _diagnosen(alt_v.text) - _diagnosen(s) if alt_v.herkunft == "einarb" else set()
                    kurz_v = _teil_ohne_diagnose(alt_v.text, _diagnosen(s)) if rest_v else None
                    if rest_v and not kurz_v:       # nicht trennbar: beide Sätze bleiben, Prüfzeile
                        st.rot.append(f"{PRUEF}Vorschlag {alt_v.nr} neben dem Diktat – bitte prüfen: „{alt_v.text}“")
                        D.append(_Satz(s, ordnung))
                        rueck.append(lambda: (D.pop(), st.rot.pop()))
                    else:
                        d_merken()
                        D[k_v] = _Satz(s, alt_v.ordnung, False, "diktat", alt_v.kopf)
                        if kurz_v:
                            D.insert(k_v + 1, _Satz(kurz_v, alt_v.ordnung, False, "einarb", alt_v.kopf, "", alt_v.nr))
                    st.saetze += 1
                    continue
                nd = _nachdiktat(D, s, ordnung) if not nur_e and _ansage_an(kuerzel) else None
                if nd is not None:         # RH3 (Georg 25.12.2026): dieselbe Diagnose nochmals diktiert → ersetzt die frühere
                    k_n, h_n = nd
                    alt_n = D[k_n]
                    if alt_n.ordnung[0] != ei:
                        D[k_n] = _Satz(s, ordnung, False, "diktat", alt_n.kopf)
                    if h_n:
                        nd_h.append(h_n)
                    rueck.append(lambda k=k_n, w=alt_n, h=h_n: (D.__setitem__(k, w), nd_h.remove(h) if h else None))
                    st.saetze += 1
                    continue
                D.append(_Satz(nur_e or s, ordnung, bool(nur_e)))
                if nur_e and re.search(r"(?:^|[.!?\n])\s*(?:Ergebnis|Beurteilung)\s*:?\s", text):
                    D[-1].block = True      # nerven-anatomie-n2: „Ergebnis: 1. … 2. …“ – was danach diktiert ist, gehört dazu
                rueck.append(lambda: D.pop())
                st.saetze += 1
                continue
            st.befehle += 1
            if stz_an:
                op_neu, rot_vor = b.art in ("angabe", "titel"), len(st.rot)
            if b.art == "neu_teil":
                neu_teil(b.text, s, ordnung)
            elif b.art == "notiz":
                st.notizen.append(b.text)
                rueck.append(lambda: st.notizen.pop())
                st.meldungen.append(f"✓ Notiz fürs Sekretariat: „{b.text}“")
            elif b.art == "ersetzen":
                ersetzen(b.alt, b.neu, ordnung)
            elif b.art == "statt":
                teile = b.roh.split()
                if "," in b.roh:
                    alt, neu = [x.strip() for x in b.roh.split(",", 1)]
                    ersetzen(alt, neu, ordnung)
                else:
                    # „statt geringe mäßige“: Trennstelle = kürzeste Wortfolge vorne, die im Diktat bzw. Befund steht
                    jetzt = aktuell()
                    wahl = None
                    for k in range(1, len(teile)):
                        alt = " ".join(teile[:k])
                        if any(finden(x.text, alt) for x in D) or len(finden(jetzt, alt)) == 1 \
                                or ng.titel_wort_ersetzen(jetzt, alt, " ".join(teile[k:]))[1]:   # rh76-n2: Titel
                            wahl = (alt, " ".join(teile[k:]))
                            break
                    if wahl:
                        ersetzen(wahl[0], wahl[1], ordnung)
                    else:
                        st.rot.append(f"{PRUEF}Korrektur „statt {b.roh}“ nicht eindeutig – bitte klären")
                        st.meldungen.append(f"⚠ Korrektur „statt {b.roh}“ nicht eindeutig")
            elif b.art == "streiche_letzten":
                if D:
                    weg = D.pop()
                    rueck.append(lambda w=weg: D.append(w))
                    st.meldungen.append(f"✓ Gestrichen: „{weg.text}“")
                else:
                    st.meldungen.append("Nichts zu streichen – noch kein Satz diktiert")
            elif b.art == "streiche_wort":
                kand = [i for i, x in enumerate(D) if finden(x.text, b.wort)]
                if len(kand) >= 1:
                    i = kand[-1]
                    weg = D.pop(i)
                    rueck.append(lambda i=i, w=weg: D.insert(i, w))
                    st.meldungen.append(f"✓ Gestrichen: „{weg.text}“")
                else:
                    jetzt = aktuell()
                    treffer = [z for z in _befund_saetze(jetzt) if finden(z, b.wort)]
                    if len(treffer) == 1:
                        ops.append(("streiche", treffer[0], None, None, ordnung))
                        rueck.append(lambda: ops.pop())
                        st.meldungen.append(f"✓ Gestrichen: „{treffer[0]}“")
                    elif not treffer and ws_schon_weg(b.wort):
                        pass
                    else:
                        g = "nicht gefunden" if not treffer else f"{len(treffer)} Sätze passen"
                        st.rot.append(f"{PRUEF}„Streiche {b.wort}-Satz“: {g} – bitte klären")
                        st.meldungen.append(f"⚠ Streichen „{b.wort}“: {g}")
            elif b.art == "rueckgaengig":
                if rueck:
                    rueck.pop()()
                    st.meldungen.append("✓ Rückgängig")
                else:
                    st.meldungen.append("Nichts rückgängig zu machen")
            elif b.art in ("seite", "seite_wechseln"):
                ziel = b.seite or None
                ops.append(("seite", ziel, None, None, ordnung))
                rueck.append(lambda: ops.pop())
                st.meldungen.append(f"✓ Seite {ziel or 'gewechselt'} – überall angepasst")
            elif b.art == "angabe":
                ops.append(("angabe", b.seite, b.text, angabe_ziel(b.seite, b.text) or "", ordnung))
                rueck.append(lambda: ops.pop())
                st.meldungen.append(f"✓ Angabe zur Untersuchung – nicht im Befund: „{s.strip().rstrip('.')}“")
            elif b.art in ("titel", "nur_text"):         # kaiscribe-rh76-n2 Nachtrag 5.3: Titel-Sprachbefehle
                anker = (D[-1].text if D else None)
                ops.append((b.art, b.text, anker, len(D), ordnung))
                rueck.append(lambda: ops.pop())
                st.meldungen.append(f"✓ Titel: „{b.text}“" if b.art == "titel" else "✓ Nur Text – Abschnitt ohne Gerüst")
            elif b.art == "funktion":                    # Nachtrag 1 (Georg 18.12.2026, RH63): „Funktionsaufnahmen“
                ops.append(("funktion", b.wort, None, None, ordnung))
                rueck.append(lambda: ops.pop())
                st.meldungen.append("✓ Funktionsaufnahmen – im Titel ergänzt")
            elif b.art in ("zur_korrektur", "direkt_vidieren"):
                alt_ziel = st.ziel
                st.ziel = ZIEL_SCHREIBRAUM if b.art == "zur_korrektur" else ZIEL_VIDIERLISTE
                rueck.append(lambda a=alt_ziel: setattr(st, "ziel", a))
                st.meldungen.append(f"✓ Dieser Befund {ZIEL_NAME[st.ziel]}")
            elif b.art == "neu_ordnen":                  # kaiscribe-ganzes-diktat-n1 (ohne Schalter: nichts zu tun)
                rueck.append(lambda: None)
                st.meldungen.append("✓ Befund wird neu geordnet" if prot is not None else "Neu ordnen ist hier nicht eingeschaltet")
            elif b.art == "fertig":
                st.fertig = True
                st.meldungen.append("✓ Fertig – EOL")
            elif b.art == "pruef_weg":
                vorher = dict(quitt, zeilen=set(quitt["zeilen"]))
                quitt.update(alle=True, bis=len(st.rot), neben=(len(st_h), len(st.nicht)))
                rueck.append(lambda v=vorher: quitt.update(v))
                st.meldungen.append("✓ Prüfzeilen erledigt – entfernt")
            elif b.art == "punkt_korrigieren":
                n = b.nummern[0]
                name = "Vorschlag" if b.wort == "senf" else "Punkt"
                wo_, ziel_ = punkt_ziel(n, b.wort == "senf")
                if wo_ == "D":
                    d_merken()
                    if b.wort == "senf":        # eingearbeiteter Punkt = mehrere Sätze: alle ersetzt
                        D[:] = [x for k, x in enumerate(D) if k == ziel_ or not (x.herkunft in _VORSCHLAG and x.nr == n)]
                    D[ziel_] = _Satz(b.neu, ordnung)
                    st.meldungen.append(f"✓ {name} {n} ersetzt: „{b.neu}“")
                elif wo_ == "zeile":
                    ops.append(("erg_zeile", ziel_, b.neu, None, ordnung))
                    rueck.append(lambda: ops.pop())
                    st.meldungen.append(f"✓ {name} {n} ersetzt: „{b.neu}“")
                elif wo_ == "neu":
                    D.append(_Satz(b.neu, ordnung))
                    rueck.append(lambda: D.pop())
                    st.meldungen.append(f"✓ {name} {n} war nicht übernommen – „{b.neu}“ eingesetzt")
                else:
                    st.rot.append(f"{PRUEF}{name} {n} {ziel_} – „{b.neu}“ bitte einsetzen")
                    st.meldungen.append(f"⚠ {name} {n} {ziel_}")
            elif b.art == "punkt_streichen":
                name = "Vorschlag" if b.wort == "senf" else "Punkt"
                ziele = [(n,) + tuple(punkt_ziel(n, b.wort == "senf")) for n in b.nummern]   # erst alle bestimmen
                weg_d = sorted({z for _, w, z in ziele if w == "D"} | {
                    k for n, w, _z in ziele if w == "D" and b.wort == "senf"
                    for k, x in enumerate(D) if x.herkunft in _VORSCHLAG and x.nr == n}, reverse=True)
                if weg_d:
                    d_merken()
                    for i in weg_d:
                        D.pop(i)
                for n, w, z in ziele:
                    if w == "neu":
                        st.meldungen.append(f"{name} {n} war nicht übernommen – nichts zu streichen")
                    elif w == "zeile":
                        ops.append(("erg_zeile", z, "", None, ordnung))
                        rueck.append(lambda: ops.pop())
                    elif w is None:
                        st.rot.append(f"{PRUEF}{name} {n} {z} – nichts gestrichen, bitte klären")
                        st.meldungen.append(f"⚠ {name} {n} {z}")
                ok = [str(n) for n, w, _ in ziele if w in ("D", "zeile")]
                if ok:
                    st.meldungen.append(f"✓ {name} {', '.join(ok)} gestrichen (Befund + Ergebnis, neu nummeriert)")
            elif b.art == "senf_ausser":
                senf_rein((), ordnung, alle=True, ausser=set(b.nummern), ein=b.einarbeiten)
            elif b.art == "senf_ohne_teil":
                n_vor = len(D)
                senf_rein(b.nummern, ordnung)
                if len(D) > n_vor:
                    x = D[-1]
                    t2, e2 = _teil_weg(x.text, b.wort), (_teil_weg(x.erg, b.wort) if x.erg else "")
                    if t2 == x.text and e2 == x.erg:
                        st.rot.append(f"{PRUEF}Vorschlag {b.nummern[0]}: „{b.wort}“ nicht gefunden – ganz übernommen, bitte prüfen")
                        st.meldungen.append(f"⚠ Vorschlag {b.nummern[0]}: „{b.wort}“ nicht gefunden")
                    elif t2 or e2:
                        D[-1] = _Satz(t2 or e2, x.ordnung, x.nur_ergebnis or not t2, x.herkunft, x.kopf,
                                      e2 if t2 else "", x.nr)
                        st.meldungen.append(f"✓ ohne „{b.wort}“")
                    else:
                        D.pop()
                        st.meldungen.append(f"✓ ohne „{b.wort}“ – vom Vorschlag {b.nummern[0]} bleibt nichts")
                if b.einarbeiten and any(x.herkunft == "senf" and x.nr == b.nummern[0] for x in D):
                    k_r = len(rueck)                       # „Vorschlag 2 ohne Zysten einarbeiten“: gekürzt übernommen → einarbeiten
                    senf_rein(b.nummern, ordnung, ein=True)
                    if len(D) >= n_vor and len(rueck) > k_r:       # EIN Rückgängig für beides
                        beide = rueck[-2:]
                        del rueck[-2:]
                        rueck.append(lambda f=beide: (f[1](), f[0]()))
            elif b.art == "streiche_text" and (ng._uebungstexte_an() or stz_an) and (st_neu := streichen_in(D, b.alt)):
                d_merken()                         # senf-ansage-prueffaelle-n1: genau das Genannte, der Satz bleibt ganz
                D[:] = st_neu[0]
                vor_h = list(st_h)
                st_h.extend(f"„{x}“ stand beim Gestrichenen („{b.alt}“) und ist mit weggefallen – bitte prüfen" for x in st_neu[1])
                letzte = rueck.pop()
                rueck.append(lambda f=letzte, h=vor_h: (f(), st_h.__setitem__(slice(None), h)))
                st.meldungen.append(f"✓ Gestrichen: „{b.alt}“ (Befund + Ergebnis)")
            elif b.art == "streiche_text":
                kand = [i for i, x in enumerate(D) if finden(x.text, b.alt) or (x.erg and finden(x.erg, b.alt))]
                if kand:
                    d_merken()
                    for i in reversed(kand):
                        x = D[i]
                        weg_ = _wort_weg_satz if ng.wortlaut_an(kuerzel) else _wort_weg
                        t2, e2 = weg_(x.text, b.alt), (weg_(x.erg, b.alt) if x.erg else "")
                        if not t2 and not e2:
                            D.pop(i)
                        else:
                            D[i] = _Satz(t2 or e2, x.ordnung, x.nur_ergebnis or not t2, x.herkunft, x.kopf,
                                         e2 if t2 else "", x.nr)
                    st.meldungen.append(f"✓ Gestrichen: „{b.alt}“ (Befund + Ergebnis)")
                elif finden(aktuell(), b.alt):
                    ops.append(("wort_weg", b.alt, None, None, ordnung))
                    rueck.append(lambda: ops.pop())
                    st.meldungen.append(f"✓ Gestrichen: „{b.alt}“ (Befund + Ergebnis)")
                elif ws_schon_weg(b.alt):
                    pass
                elif nerv_an and stz.kennmuskel(b.alt, True).startswith("Kennmusk"):
                    ops.append(("kenn_weg", None, None, None, ordnung))
                    rueck.append(lambda: ops.pop())
                    st.meldungen.append("✓ Kennmuskulatur: Normalsatz nicht im Befund")
                else:
                    st.rot.append(f"{PRUEF}Streichen „{b.alt}“: nicht gefunden – bitte klären")
                    st.meldungen.append(f"⚠ Streichen „{b.alt}“: nicht gefunden")
            elif b.art == "senf_nr":
                senf_rein(b.nummern, ordnung, ein=b.einarbeiten)
            elif b.art == "senf_alle":
                senf_rein((), ordnung, alle=True, ein=b.einarbeiten)
            elif b.art == "senf_falsch":
                for n in b.nummern:
                    p = next((x for x in punkte if x.nr == n), None)
                    if p is None:
                        st.meldungen.append(f"⚠ Vorschlag {n} gibt es nicht")
                        continue
                    if not any(x["nr"] == n for x in st.senf_falsch):
                        st.senf_falsch.append({"nr": n, "untersuchung": p.untersuchung, "befund": p.befund,
                                               "ergebnis": p.ergebnis})
                        rueck.append(lambda: st.senf_falsch.pop())
                    st.meldungen.append(f"✓ Vorschlag {n} als falsch gemerkt (gesammelt, nicht im Befund)")
            elif b.art == "satz_falsch":                  # Satz-Bibliothek (wortlaut-auto-uebernahme-n1, Regel E)
                for n in b.nummern:
                    e = sb.eintrag(n) if sb is not None else None
                    if e is None:
                        st.meldungen.append(f"⚠ Satz {n} gibt es in der Satz-Bibliothek nicht")
                        continue
                    if not any(x["nr"] == n for x in st.satz_falsch):
                        st.satz_falsch.append({"nr": n, "region": e.get("region", ""), "beschreibung": e["beschreibung"],
                                               "ergebnis": e.get("ergebnis", "")})
                    kurz = re.sub(r"\s{2,}", " ", re.sub(r"<[^>]+>", "", e["beschreibung"])).strip()
                    st.meldungen.append(f"✓ Satz {n} als falsch gemeldet – „{kurz}“ kommt nicht mehr "
                                        f"aus der Satz-Bibliothek (ausgeschaltet, nicht gelöscht)")
            elif b.art == "unveraendert":
                ops.append(("unveraendert", b.regionen or None, s, None, ordnung))
                rueck.append(lambda: ops.pop())
                st.meldungen.append("✓ Vergleich notiert – kein Vorbefund übernommen" if mk and mk["nur"] and mk["art"] == "kein" else
                                    "✓ Unverändert zur Voruntersuchung" + (f" ({b.wort})" if b.wort else "")
                                    + " – Vorbefund übernommen, Titel und Messwerte von heute")
            if stz_an and b.art == "angabe":
                nicht_da(s, "Angabe zur Untersuchung", _punktsatz(s))
            elif stz_an and len(st.rot) > rot_vor and b.art in ("ersetzen", "statt", "streiche_text", "streiche_wort", "punkt_korrigieren", "punkt_streichen"):
                grund = re.search(r"nicht gefunden|\d+× (?:gefunden|vorhanden)|\d+ Sätze passen|nicht eindeutig", st.rot[-1])
                del st.rot[rot_vor:]           # Befehl nicht ausführbar: eine Zeile neben dem Befund reicht
                nicht_da(s, (grund.group(0) if grund else "nicht eindeutig") + " – nichts geändert", _punktsatz(b.neu) if b.art == "punkt_korrigieren" and b.neu else "")

    # ── Endstand ──
    intern_neu, lv = _intern_stand(intern, D, ops, templates, cas, ibl_saetze, mit_live=True, vb_ctx=vb_ctx,
                                    kuerzel=kuerzel)
    vb_info = getattr(lv, "vb_info", None) or {"pruef": [], "standard": [], "nachladen": False}
    # kaiscribe-titel-seite-becken-hueft-kombi-n1 (Georg 18.12.2026): Titel ohne Seite (CAS ohne Seite) → Seite aus den
    # diktierten Sätzen dieser Region (genau eine, nie raten); Titel nie „Hüftprothese“
    intern_neu, _aend = ng.titel_normieren(intern_neu)
    dikt_s = [s.text for s in D if s.herkunft not in _VORSCHLAG] + [
        op[2] for op in ops if op[0] == "ersetzen" and op[2]]
    ang = [(op[1], op[3]) for op in ops if op[0] == "angabe" and op[1]]
    ang_s = [f"{re.sub(r'(?<![a-zäöüß])(?:rechts|links|beidseits)(?![a-zäöüß])', '', re.split(r' in (?:[0-9]|zwei)', z)[0]).strip()} {sd}." for sd, z in ang if z and not nerv_an]
    if ang_s:
        intern_neu, _aend = ng.titel_seite_aus_diktat(intern_neu, ang_s)
    intern_neu, _aend = ng.titel_seite_aus_diktat(intern_neu, dikt_s)
    intern_neu = ng.tep_becken_ergebnis(ng.tep_satz_ort(ng.tep_seite_aus_diktat(intern_neu, dikt_s + ng.nur_seite(ereignisse)),
                                                       dikt_s))
    sk_saetze = list(lv.nachgezogen) if getattr(lv, "schluck", None) is not None else []    # freigegebene Schluckakt-Sätze
    um = getattr(lv, "umgeschrieben", None) or {}      # RH43: diktierter Satz → ohne Regionswort (so steht er im Befund)
    # kaiscribe-seitenregel-n1 (Georg 21.12.2026): Seiten-Regel je Kürzel (Schalter seitenregel.modus, rg + kp „aus“ =
    # unverändert); „diktat“ = nur die diktierte Seite zählt, „voll“ = harte Regel 1–4 (Prüfzeilen nur im Schreibraum)
    intern_neu, _aend = seitenregel.titel_angleichen(
        intern_neu, [(s.text, _um(s.text, um)) for s in D if s.herkunft not in _VORSCHLAG]
        + [(op[2], op[2]) for op in ops if op[0] == "ersetzen" and op[2]] + [(x, x) for x in ang_s], kuerzel)
    # kaiscribe-seite-aus-plaza-bild-n1 (Peter + Georg 22.12.2026), Stufe „bild“: Mehrheit aus Plaza-Marker, Diktat, Leistung
    intern_neu, _aend, b_rot = seitenregel.bild_anwenden(
        intern_neu, [(s.text, _um(s.text, um)) for s in D if s.herkunft not in _VORSCHLAG]
        + [(op[2], op[2]) for op in ops if op[0] == "ersetzen" and op[2]] + [(x, x) for x in ang_s], kuerzel, _LAUF_BILD.get(), leistungen)
    for sd, z in ang:                          # Angabe gegen den Titel (Leistung, Bild): nicht still übergehen
        t_a = [x["titel"] for x in ng._abschnitte(intern_neu) if x["titel"] and (nerv_an or cv.regionen(x["titel"]) & cv.regionen(z))]
        if t_a and not any(ng.titel_seite(x) in (sd, "beidseits") or sd == "beidseits" for x in t_a):
            st_h.append(stz.WIDERSPRUCH.format(s=sd, t=f"„{t_a[0]}“"))
    intern_neu = _seite_doppelt_weg(intern_neu, um)

    def herkunft(satz):
        n = _norm_satz(satz)
        best = None
        for s in D:
            x = _norm_satz(_um(s.text, um))
            if x and (x in n or n in x):
                best = max(best, s.ordnung) if best else s.ordnung
        for op in ops:
            if op[0] == "ersetzen" and op[2] and _norm_satz(op[2]) in n:
                best = max(best, op[4]) if best else op[4]
        return best

    intern_neu, gek, rot_k = koppeln(intern_neu, herkunft)
    gek = list(getattr(lv, "nachgezogen", []) or []) + gek
    m_rot = [z for z in mammo_rot_zeilen(intern_neu) if z not in rot_k]   # §14: Mammo-Prüfzeilen stehen schon im Abschnitt
    if stz_an:                        # „… nicht gefunden – bitte klären“ gehört neben den Befund, nie hinein (Georg 31.12.2026)
        del st_h[:quitt["neben"][0]]  # „Prüfzeile weg“ gilt auch für die Hinweise neben dem Befund
        st_h.extend(h for h in (re.sub("^" + re.escape(PRUEF), "", x) for x in st.rot[quitt["bis"] if quitt["alle"] else 0:]) if h not in st_h)
        st.rot, quitt["bis"] = [], 0
    if quitt["alle"]:                 # „Prüfzeile weg“: alle bis dahin entstandenen Prüfzeilen erledigt (spätere bleiben)
        rot_k, m_rot, b_rot, vb_info["pruef"], st.rot = [], [], [], [], st.rot[quitt["bis"]:]
    st.rot = rot_k + m_rot + b_rot + [p for p in vb_info["pruef"] if p not in m_rot] + st.rot
    st.rot = [r for r in st.rot if _pz_norm(r) not in quitt["zeilen"]]
    if quitt["alle"] or quitt["zeilen"]:
        intern_neu = _pruefzeilen_raus(intern_neu, None if quitt["alle"] else quitt["zeilen"], behalten=st.rot)
    if st.rot:
        intern_neu = _rot_einsetzen(intern_neu, [r for r in st.rot if r not in rot_k and r not in intern_neu])
    st.standardisiert = [list(x) for x in dict.fromkeys(tuple(x) for x in vb_info["standard"])]
    bib_alle = list(vb_info.get("bibliothek") or [])
    senf_nr = {s.nr for s in D if s.herkunft in _VORSCHLAG}
    bib = {}
    for tr in bib_alle:
        bib.setdefault(tr["nr"], {"nr": tr["nr"], "alt": tr["alt"], "neu": tr["text"]})
    for p in punkte:
        if p.satz_nr and p.nr in senf_nr:
            bib.setdefault(p.satz_nr, {"nr": p.satz_nr, "alt": "", "neu": p.befund})
    st.bibliothek = [bib[k] for k in sorted(bib)]
    # kaiscribe-diagnose-beschreibung-n1 (Georg 16.12.2026): diktierte Diagnose → Beschreibung (KI-Schritt wie der
    # klassische Weg, deterministisch geprüft); Ergebnis/Titel bleiben, neue Sätze farbig wie „gekoppelt“ (§6)
    # §14: Mammo hat ihre eigene Regel – Diagnose→Beschreibung (Grundregeln, KI) nie im Mammo-Abschnitt
    m_teile, m_idx = mammo_teile(intern_neu)
    sk_weg = getattr(lv, "schluck", None)
    if sk_weg is not None:                     # Schluckakt mit Bibliothekssätzen: fertig, keine KI (Georgs Wortlaut 29.12.2026)
        m_idx = sorted(set(m_idx) | set(schluck_teile(intern_neu)[1]))
    if m_idx:
        intern_neu = _teile_text([t for i, t in enumerate(m_teile) if i not in m_idx])
    if bs is not None and m_idx and not intern_neu.strip():
        pass
    elif bs is not None:
        dikt = [_um(s.text, um) for s in D if s.herkunft != "senf" and _norm_satz(s.text) not in (sk_weg or ())] + [op[2] for op in ops if op[0] == "ersetzen" and op[2]]
        dikt += [x for x in basis_ein["saetze"] if x not in dikt]   # Vorschlag stand schon im Befundtext → dort einarbeiten
        # Fähigkeiten-Parität (Georg 16.12.2026 „Das darf auch nie wieder raus“): die festen Regeln des klassischen Wegs
        # (br.grundregeln: K&L-Klammer + K&L-Standardsatz je Diagnose, Schulter-Reihenfolge, Verlauf zuerst …) auch hier –
        # deterministisch VOR dem KI-Schritt, damit der Ordi-Wortlaut der Tabelle nie von der KI abhängt
        vor_gr = intern_neu
        normal_menge = ng.normal_saetze(templates, intern)
        # n3: die eingesetzte Wirbelsäulen-Beschreibung ist keine „eigene“ – sonst flog „Verdacht auf Spondylose …“ daneben raus
        normal_gr = set(normal_menge) | {bs._n(x) for z in (getattr(lv, "platziert", None) or ()) for x in bs._saetze(z)}
        intern_neu = bs.grundregeln_nb(intern_neu, " ".join(dikt), templates, normal_gr, fuss_gelenkwinkel_an(kuerzel))
        gek = gek + bs.neue_saetze(vor_gr, intern_neu)
    g_erg = None
    if prot is not None and intern_neu.strip():
        g_erg = _ganzes_diktat(st, prot, intern, intern_neu, ops, templates, cas, ibl_saetze, vb_ctx, kuerzel, normal_menge,
                               dikt, antworten, [m_teile[i] for i in sorted(m_idx)] if m_idx else [], normal_gr=normal_gr, ohne=sk_weg)
    if g_erg is not None and g_erg.intern:
        intern_neu = g_erg.intern
        gek = gek + g_erg.neu
        st.beschrieben = list(g_erg.neu)
        st.hinweise = [h for h in st.hinweise if not h.startswith(PRUEF)]
        st.rot = []
    elif g_erg is not None and g_erg.weg == "wartet":
        pass                                   # Live-Anzeige bleibt der regelbasierte Stand, bis das Modell geantwortet hat
    elif antworten is not None and bs is not None and intern_neu.strip():
        b = bs.schritt(intern_neu, dikt, normal_menge, antworten, kuerzel=kuerzel)
        if fuss_gelenkwinkel_an(kuerzel) and not _LAUF_HAND.get():
            b.intern = br.fuss_winkel_zurueck(b.intern, intern_neu, " ".join(dikt))
        intern_neu = b.intern
        gek = gek + b.neu
        st.beschrieben = list(b.neu)
        st.beschreibungen = list(b.beschreibungen)
        st.prompts = list(b.prompts)
        st.hinweise_beschreibung = list(b.hinweise)
    entschieden, trotz = [], []
    if wr is not None and bs is not None and intern_neu.strip() and wr.an(kuerzel):
        # kaiscribe-wortlaut-antippen-n1 (Georg 25.12.2026 „fällt weg ändern“): bestätigte Wahl je Untersuchung + Diagnose
        intern_neu, entschieden, n_ = wr.anwenden(intern_neu, intern, dikt, kuerzel, trotz=trotz, ursprung={v: k for k, v in um.items()},
                                                    vorlage=(GERUEST.get() or None) if _hand_stand() else None)
        entschieden = list(entschieden) + [wr.norm(x) for x in trotz]      # kaiscribe-wortlaut-frei-n1: „trotzdem behalten“
        gek = gek + n_
    if m_idx:                                   # Mammo-Abschnitte wieder an ihre Stelle
        rest_t, k, zus = ng._abschnitte(intern_neu), 0, []
        for i, t in enumerate(m_teile):
            if i in m_idx:
                zus.append(t)
            elif k < len(rest_t):
                zus.append(rest_t[k])
                k += 1
        intern_neu = _teile_text(zus + rest_t[k:])
    intern_neu = schreibweisen_nb(intern_neu)
    if _tep_lockerung_an(kuerzel):
        intern_neu = tep_lockerung(intern_neu)       # rh9-n2 (Georg 20.12.2026, RH23)
    intern_neu = marke_rest(intern, intern_neu)       # rh9-n2 (RH22): „Symphysenspalt: …“ geht nie verloren
    # kaiscribe-normalsatz-endgueltig-n1 (Georg 20.12.2026): EIN Schlussschritt für jeden Befundtext dieses Wegs (Diktat,
    # Kombi, Senf, Vorbefund, Nachdiktat, Live, Kompakt-Kette) – Diagnose in Befund ODER Ergebnis → Normalsatz derselben
    # Struktur/Seite raus bzw. gekürzt; diktierte Sätze bleiben (Widerspruch dort → Prüfzeile)
    intern_neu, ns_h = ng.normalsatz_abgleich(intern_neu, kuerzel,
                                              geschuetzt=[_um(s.text, um) for s in D if s.herkunft != "senf"]
                                              + [op[2] for op in ops if op[0] == "ersetzen" and op[2]] + trotz + sk_saetze,
                                              entschieden=entschieden)
    dik_an = [schreibweisen_nb(_um(s.text, um)) for s in D]
    if not _ansage_an(kuerzel):                # kaiscribe-normalsaetze-weg-n1: „Bewegungsdiagramm: Normal.“ bleibt, Listhese in den Text
        intern_neu = ng.funktionsaufnahmen_abgleich(intern_neu, dik_an, nur_lage=True)
    else:                                      # RH11 (Georg 25.12.2026): auffällige Funktionsaufnahmen ↔ Normalsätze
        intern_neu = ng.herz_abgleich(ng.funktionsaufnahmen_abgleich(intern_neu, dik_an), dik_an)
    st.vorbefund_nachladen = bool(vb_info.get("nachladen"))
    if st.vorbefund_nachladen:
        st.meldungen.append("⟳ Vorbefund-Brief sehr groß – wird nachgeladen")
    hf_dikt = [s.text for s in D if s.herkunft not in _VORSCHLAG] + [op[2] for op in ops if op[0] == "ersetzen" and op[2]]
    intern_neu = ng.aufnahmen_abgleich(intern_neu, [schreibweisen_nb(_um(s.text, um)) for s in D], kuerzel)   # Schräg-/Tunnelaufnahme
    nd_pz = []
    vor_hf = intern_neu                        # kaiscribe-gelerntes-einbauen-n2: Hausform (rg) als letzter Schritt
    intern_neu = hausform(intern_neu, hf_dikt, kuerzel)
    if intern_neu != vor_hf:
        alt_z = set(vor_hf.split("\n"))
        gek = gek + [hausform(x, hf_dikt, kuerzel, teil=t) for x in gek + [_um(s.text, um) for s in D]
                     for t in ("befund", "ergebnis")] + [re.sub(r"^\s*\d+\.\s+", "", z) for z in intern_neu.split("\n")
                                                        if z not in alt_z and re.search(r" bis (?:C|Th|L|S)\d+\.$", z)]
        st.beschrieben = [hausform(x, hf_dikt, kuerzel, teil="befund") for x in st.beschrieben or []]
    if intern_neu.strip() and not _LAUF_HAND.get() and ng._uebungstexte_an():      # kaiscribe-wortlaut-zusammenfassen-n1 (RH31, nur Übung)
        intern_neu, p_neu = ng.platten_rest(intern_neu, _wie_text(intern_neu, intern), hf_dikt, gd._teile, gd.text_aus)
        gek = gek + p_neu
        ns_h = [h for h in ns_h if not re.search(r"„(.+?)“ neben", h) or re.search(r"„(.+?)“ neben", h).group(1) in intern_neu]
    if intern_neu.strip() and nvd is not None and ns._uebung():       # Nerv (Georg 28.12.2026): Beschreibung und Ergebnis sortieren
        merk_e = ns.NUR_ERGEBNIS.set(_nerv_ergebnis(D)) if ns is not None else None
        try:
            intern_neu, nd_neu, nd_pz = nvd.anwenden(intern_neu, hf_dikt, cas, hand=_hand_stand())
        finally:
            if merk_e is not None:
                ns.NUR_ERGEBNIS.reset(merk_e)
        if nd_neu or nd_pz:
            gek = gek + nd_neu
            if lv is not None:                 # „Ergebnis nicht diktiert“ gilt nicht mehr, wenn dort jetzt die Diagnose steht
                fertig = {t.split("\n", 1)[0] for t in re.split(r"(?m)^## (?!Befund|Ergebnis)", intern_neu) if "## Ergebnis" in t}
                lv.hinweise = [h for h in lv.hinweise if not any(h.startswith(f"{t}: Ergebnis nicht diktiert") for t in fertig)]
    lauf_k = _LAUF_KLASS.get()
    if lauf_k is not None and intern_neu.strip():   # kaiscribe-klassifikation-erkennen-n1: eindeutiger Grad ins Ergebnis, Rest nur Vorschlag
        n_quelle = "" if ke.HAND.get() else intern      # von Hand Geschriebenes ist kein Normalsatz (nur nie automatisch)
        nm_a = ng.normal_saetze(templates, n_quelle)
        nm = nm_a | (ng.normal_saetze({}, hausform("\n".join(vor_hf[u:o] for u, o in ng.graue_stellen(vor_hf, nm_a)), hf_dikt, kuerzel))
                     if intern_neu != vor_hf else set())
        intern_neu, k_neu, st.klass_vorschlag = ke.anwenden(
            intern_neu, hf_dikt, lauf_k, nm, alter=ke.ALTER.get(), hand=ke.HAND.get(), teile_fn=gd._teile, text_fn=gd.text_aus,
            abgleich=lambda t, g: ng.normalsatz_abgleich(t, kuerzel, geschuetzt=hf_dikt + g)[0], norm=ng._norm)
        gek = gek + k_neu
    hand_s = handsaetze(intern, ops, kuerzel, lambda: _intern_stand(intern, [], ops, templates, cas, ibl_saetze, vb_ctx=vb_ctx, kuerzel=kuerzel))
    if hand_s:                                 # kaiscribe-handsatz-wortlaut-n1 (#969): von Hand Eingefügtes bleibt
        intern_neu, h_neu = handsaetze_halten(intern_neu, intern, hand_s, lambda x: hausform(x, hf_dikt, kuerzel))
        trotz = trotz + [s for _i, s in hand_s] + h_neu
    if ws is not None and intern_neu.strip() and ng._uebungstexte_an() and ws.an(kuerzel):   # kaiscribe-widerspruchssperre-n1: ganz am Schluss
        intern_neu, w_neu, w_h = ws.pruefen(intern_neu, gd._teile, gd.text_aus, geschuetzt=hf_dikt + trotz + sk_saetze, hand=bool(_LAUF_HAND.get()),
                                           vorlage=_vorlagensaetze(templates),
                                           grundlage="" if any(op[0] in ("nur_text", "unveraendert") for op in ops) else _wie_text(intern_neu, intern),
                                           weg=[op[1] for op in ops if op[0] in ("streiche", "ersetzen", "wort_weg") and isinstance(op[1], str)] + ws_weg)
        gek = gek + w_neu
        ns_h = [h for h in ns_h if not re.search(r"„(.+?)“ neben", h) or re.search(r"„(.+?)“ neben", h).group(1) in intern_neu] or w_h
    if g_erg is not None and g_erg.intern:     # erst hier: die Sperre holt Normalsätze zurück, die die KI schon umschrieben hat
        intern_neu = gd.doppelt_raus(intern_neu, list(dikt) + trotz)
    if df is not None and intern_neu.strip() and ng._uebungstexte_an():      # Georg 28.12.2026: „Bild wie bei“, „Suspekt auf …“, „Kompatibel mit“, direkt
        intern_neu, f_neu, f_pz = df.anwenden(intern_neu, hf_dikt, intern, ergaenzen=not any(op[0] in ("streiche", "wort_weg", "erg_zeile") for op in ops))
        gek, nd_pz = gek + f_neu, nd_pz + f_pz
    if eo is not None and intern_neu.strip():  # kaiscribe-nerven-regeln-0101-n1 (Georg 01.01.2027): gilt für jeden Weg, auch nach der KI
        nerv = ns is not None and ns.regeln_0101() and nerv_an
        brust = _LAUF_BRUST.get() is not None        # Brust: ein Punkt je Läsion, das rechnet brust_regeln
        if not brust and regel_an("ergebnis_diktiert", kuerzel) and not _hand_stand():
            intern_neu, e_neu, e_h = eo.diktiertes_ergebnis(intern_neu, [schreibweisen_nb(s.text) for s in D if s.nur_ergebnis], nerv)
            gek, nd_pz = gek + e_neu, nd_pz + e_h
        if not brust and regel_an("empfehlung_ergebnis", kuerzel):
            intern_neu, e_neu = eo.empfehlung(intern_neu, hf_dikt)
            gek = gek + e_neu
        if regel_an("ansage_nie_im_befund", kuerzel):
            intern_neu = eo.ansage_weg(intern_neu, hf_dikt, cv.regionen)
    br_fehlt = False
    if intern_neu.strip() and mammo_herd_an(kuerzel) and ba.ist_brust(intern_neu, leistungen):    # kaiscribe-mammo-herd-normalsatz-n1
        intern_neu, h_neu, br_fehlt = mammo_herd_stand(st, intern_neu, D, ops, um, leistungen)
        gek = gek + h_neu
        br_fehlt = br_fehlt and not quitt["alle"]
    b_ohne = intern_neu
    lauf_b = _LAUF_BIRADS.get()
    b_titel = ba.titel_ohne(leistungen) if lauf_b is not None else ""
    if lauf_b is not None and intern_neu.strip() and (mammo_teile(intern_neu)[1] or b_titel):   # kaiscribe-birads-auswahl-n1: ganz am Schluss
        try:
            b_dikt = [x for s in D if s.herkunft not in _VORSCHLAG for x in (s.text, _um(s.text, um))] + [
                op[2] for op in ops if op[0] == "ersetzen" and op[2]]
            b_text, b_neu, st.birads = ba.anwenden(intern_neu, b_dikt, lauf_b, br.saetze_mit_lage, b_titel)
            intern_neu, gek = b_text, gek + [n for _a, n in b_neu]
        except Exception:   # noqa: BLE001 – die Auswahl ist Zusatz, der Befund gilt immer
            st.birads = {}
    br_h, br_k = [], []
    if _LAUF_BRUST.get() is not None and intern_neu.strip():     # kaiscribe-brust-regeln-0101-n1: ein Ergebnispunkt je Läsion, Titel, Hinweise daneben
        import brust_regeln as bre  # noqa: PLC0415
        intern_neu, n_w, w_hin = bre.auswahl_im_ergebnis(intern_neu, lauf_b.klicks if lauf_b is not None else [], (st.birads or {}).get("zeilen") or [])
        intern_neu, n_br, br_h, br_k = bre.abschliessen(intern_neu, _LAUF_BRUST.get(), [(z["anker"]["satz"], z["satz"]) for z in (st.birads or {}).get("zeilen") or []])
        gek, br_h, br_k = gek + n_w + n_br, br_h + w_hin, br_k + w_hin
        st.rot = [r for r in st.rot if not r.strip().startswith("⚠") or r.strip() in intern_neu]
    if intern_neu.strip() and funktion_an("brust_regeln", kuerzel) and (_LAUF_BRUST.get() is not None or funktion_an("empfehlung_ergebnis", kuerzel)):     # Georg 01.01.2027: Empfehlungen nur im Ergebnis, alle Untersuchungen
        import brust_regeln as bre  # noqa: PLC0415
        intern_neu, n_br = bre.empfehlungen_ins_ergebnis(intern_neu, [x for s in D if s.herkunft not in _VORSCHLAG for x in (s.text, _um(s.text, um))],
                                                          _LAUF_BRUST.get() is not None)
        gek = gek + n_br
    if _LAUF_RHO.get() is not None:            # kaiscribe-rho-immer-automatisch-n1: ganz am Ende, einmal
        intern_neu = _LAUF_RHO.get().anwenden(intern_neu, "\n".join(s.text for s in D if s.herkunft not in _VORSCHLAG))
    st.intern = intern_neu
    # Befundfeld wie EXE/Web: Ergebnis ab 2 Punkten nummeriert (grundgeruest-bau-b: die Übung nummerierte nur nach, wenn
    # vorher schon nummeriert war – aus EINEM Normal-Punkt wurden zwei Befund-Punkte ohne „1./2.“)
    # RH43 (Georg 18.12.2026): rg → Ergebnis je Untersuchung (Schalter ergebnis_je_untersuchung), sonst Variante (b)
    st.text = br.ergebnis_nummerieren(ng.ergebnis_anzeige(intern_neu, kuerzel))
    st.text = mammo_anzeige(st.text, kuerzel) if mk_an else st.text       # „Vorbefund vom … übernommen“ nur innen
    if _LAUF_BRUST.get() is not None:
        st.text = re.sub(r"(?m)^(## Befund)\n\n+(?=[^#\s])", r"\1\n", st.text)       # erster Absatz gestrichen: keine Leerzeile stehen lassen
    if st.birads:
        st.birads["zeilen"] = ba.lage(st.birads["zeilen"], st.text)
    st.hinweise = (list(lv.hinweise) if lv is not None else []) + list(st.hinweise_beschreibung) + nd_h
    st.hinweise += [h for h in nd_pz if h not in st.hinweise]
    st.leistung_pruefen = seitenregel.leistung_pruefen(intern_neu, kuerzel, _LAUF_BILD.get(), leistungen)
    if g_erg is not None:                      # Prüfzeilen nur für Schreibraum/Vidierung, nie im Befundtext
        st.ganzes_diktat = {"weg": g_erg.weg, "pruefen": list(g_erg.pruefen), "fehler": [list(x) for x in g_erg.fehler]}
        if g_erg.intern:                       # „Satz passt zu keinem Abschnitt“ u. Ä. des alten Wegs ist damit erledigt
            st.hinweise = [h for h in list(vb_info["pruef"]) + list(b_rot) if _pz_norm(h) not in quitt["zeilen"]]
    st.hinweise += [h for h in ng.seite_fehlt(intern_neu) if h not in st.hinweise]   # Georg 18.12.: Seite fehlt → rot
    if ns_h and not any(h.startswith("Normalsatz „") for h in st.hinweise):     # höchstens EINE Normalsatz-Prüfzeile
        st.hinweise += ns_h
    if stz_an:                                 # Schluss-Gate: was an KaiScribe gerichtet war, steht nirgends unbemerkt im Befund (auch nach der KI)
        st_h.extend(h for h in (stz.UNSICHER.format(s=x.rstrip(". ")) for x in stz.rest(st.text)) if h not in st_h)
    st.hinweise += [h for h in st_h if h not in st.hinweise]
    if stz_an:                                 # nicht ausführbar ≠ erledigt: der Schreibraum zeigt es gelb (abgebrochen/Angabe = gewollt)
        st.klaeren = list(dict.fromkeys(st_h + [f"„{x['text'].rstrip('. ')}“: {x['grund']}" for x in st.nicht[quitt["neben"][1]:] if _OFFEN.search(x["grund"])]))
    if br_fehlt:                               # Georg 01.01.2027: nie ein übernommener Wert neben einem Herd, nie einer als Vorschlag
        st.hinweise += [BIRADS_FEHLT] if BIRADS_FEHLT not in st.hinweise else []
        st.klaeren = list(dict.fromkeys(list(st.klaeren or []) + [BIRADS_FEHLT]))
    if br_h:
        st.hinweise += [h for h in br_h if h not in st.hinweise]
        st.klaeren = list(dict.fromkeys(list(st.klaeren or []) + br_k)) or None
    nh = ng.nbf_hinweise(cas)           # kaiscribe-nachbefund-n1: „… bereits befundet am …“ bleibt in der Leiste
    if nh:
        st.hinweise = nh + [h for h in st.hinweise if h not in nh]
    if ng.diagnose_bleibt_an() and g_erg is None:     # kaiscribe-gelerntes-einbauen-n3: Diktiertes geht nie still verloren
        fehlt = diktat_fehlt([s.text for s in D if s.herkunft == "diktat"], um,
                             st.text if b_ohne == intern_neu else br.ergebnis_nummerieren(ng.ergebnis_anzeige(b_ohne, kuerzel)))
        st.hinweise += [h for h in fehlt if h not in st.hinweise]
    if lv is not None and not lv.text and not lv.hinweise:
        lv = None
    m_vgl = vb_info.get("mammo") or {}         # kaiscribe-mammo-befundkonstanz-n1: Herkunft klein neben dem Befund
    if mk and (mk["marke"] or m_vgl.get("marke")):
        st.hinweise.append(_vu_hinweis(mk["datum"]))
    if m_vgl.get("hinweis"):
        st.hinweise.append(m_vgl["hinweis"])
    st.diktiert = _bereiche(st.text, [_um(s.text, um) for s in D if s.herkunft not in _VORSCHLAG]
                            + [op[2] for op in ops if op[0] == "ersetzen"] + [m_vgl.get("satz") or ""])
    st.standard = _bereiche(st.text, [_um(s.text, um) if s.herkunft == "einarb" else s.text for s in D if s.herkunft in _VORSCHLAG] + [s.erg for s in D if s.erg])
    uebernommen = {s.nr for s in D if s.herkunft in _VORSCHLAG}
    falsch = {x["nr"] for x in st.senf_falsch}
    eingearb = {s.nr for s in D if s.herkunft == "einarb"} | set(basis_ein["nr"])
    st.senf = [dict(p.als_dict(), uebernommen=p.nr in uebernommen or p.nr in eingearb, falsch=p.nr in falsch,
                    eingearbeitet=p.nr in eingearb) for p in punkte]
    st.einarbeiten = bool(punkte) and einarbeiten_an(kuerzel)
    st.gekoppelt = _bereiche(st.text, gek)
    st.rot = _bereiche(st.text, st.rot)
    menge = ng.normal_saetze(templates, intern)
    if intern_neu != vor_hf:                   # Normalsatz in Hausform bleibt grau
        menge |= ng.normal_saetze({}, hausform("\n".join(x for x in vor_hf.split("\n") if ng.graue_stellen(x, menge)),
                                               hf_dikt, kuerzel))
    st.grau = [[a, e] for a, e in ng.graue_stellen(st.text, menge)
               if not any(a < d2 and d1 < e for d1, d2 in st.diktiert + st.gekoppelt + st.standard)]
    if lv is not None and lv.befehl in ("alles", "rest"):
        st.grau = []
    return st


def _ganzes_diktat(st, prot, intern, alt, ops, templates, cas, ibl_saetze, vb_ctx, kuerzel, normal_menge, dikt, antworten,
                   mammo=(), normal_gr=(), ohne=None):
    """kaiscribe-ganzes-diktat-n1: ganzes Diktat → Befund (ganzes_diktat.schritt) auf dem regelbasierten Stand alt (Titel,
    Reihenfolge, Rückfall). None = nicht zuständig (nichts diktiert, Mammo/DEXA/Nervensono, „Nur Text“, ohne Gerüst)."""
    log = prot.log()
    if ohne:                                   # Schluckakt-Bibliothek (kaiscribe-schluckakt-frei-n1): schon fertig, die KI sieht diese Sätze nicht
        log = [dict(x, text=" ".join(z for z in sk.saetze(x["text"]) if _norm_satz(z) not in ohne)) if x.get("art") == "diktat" else x for x in log]
        log = [x for x in log if x.get("art") != "diktat" or x["text"].strip()]
    if not log or not (intern or "").strip() or any(op[0] == "nur_text" for op in ops):
        return None
    # Mammo/Mamma-Sono/DEXA behalten ihre eigenen Regeln: ihre Abschnitte sieht die KI nicht (fremd = nur für die Prüfung)
    fremd = _teile_text(list(mammo)) if mammo else ""
    if ns is not None and ns.aktiv_im_fall(cas, kuerzel) or any(gd.NICHT.search(t["titel"] or "") for t in ng._abschnitte(alt)):
        return None
    basis = _intern_stand(intern, [], [op for op in ops if op[0] == "unveraendert"], templates, cas, ibl_saetze, vb_ctx=vb_ctx,
                          kuerzel=kuerzel)
    b_teile, b_idx = mammo_teile(basis)
    if ohne is not None:
        b_idx = sorted(set(b_idx) | set(schluck_teile(basis)[1]))
    if b_idx:
        basis = _teile_text([t for i, t in enumerate(b_teile) if i not in b_idx])

    def nachlauf(t, neu=()):
        # IB-Lab-Sätze bleiben wörtlich: „skoliotische Fehlhaltung“ (HWS diktiert) macht aus der gemessenen Skoliose der BWS nichts anderes
        fest = [s for s in ibl_saetze or () if isinstance(s, str) and "Skoliose" in s]
        for s in fest:
            t = t.replace(s, s.replace("Skoliose", "Sko\u200bliose"))
        t = bs.grundregeln_nb(t, " ".join(dikt), templates, normal_gr or normal_menge, fuss_gelenkwinkel_an(kuerzel)).replace("Sko\u200bliose", "Skoliose")
        if fuss_gelenkwinkel_an(kuerzel) and not _LAUF_HAND.get():      # auch die KI kürzt den Gewölbesatz nicht
            t = br.fuss_winkel_zurueck(t, alt, " ".join(dikt))
        t = marke_rest(intern, schreibweisen_nb(t))
        t = tep_lockerung(t) if _tep_lockerung_an(kuerzel) else t
        t = ng.normalsatz_abgleich(t, kuerzel, geschuetzt=dikt + list(neu))[0]
        if _ansage_an(kuerzel):                # standardbefunde-ruecklauf-n3 (Georg 27.12.2026, Punkt 7): auch die KI darf neben einer
            t = ng.funktionsaufnahmen_abgleich(t, [schreibweisen_nb(x) for x in neu])   # auffälligen Funktionsaufnahme keinen Normalsatz lassen
        if ws is not None and ng._uebungstexte_an() and ws.an(kuerzel) and not _LAUF_HAND.get():     # kaiscribe-widerspruchssperre-n1
            t = ws.pruefen(t, gd._teile, gd.text_aus, geschuetzt=dikt)[0]
        return t
    if ng.ist_b(alt):
        return None
    normal_menge = set(normal_menge) | {ng._norm(x) for z in intern.split("\n") for a, e in br.saetze_mit_lage(z) for x in gd.ob_saetze(z[a:e])}
    lage = gd.Lage(basis, alt, normal_menge, ibl_saetze, log, hand=_hand_stand(), fremd=fremd,
                   klang=mh.person_regeln(hoerfehler_kuerzel(kuerzel))["paare"] if hoerfehler_kuerzel(kuerzel) else ())
    lage.klass_an = klassifikation_an(kuerzel)
    g = gd.schritt(lage, antworten, nachlauf, alt)
    st.prompts = list(g.prompts)
    return g


# kaiscribe-diagnose-beschreibung-n2 (Stufe 3, Regeln 3h + 3af aus dem Prompt des klassischen Wegs – im Nur-Befund-Weg
# schreibt keine KI um): MCP (Finger) vs. MTP (Zehe) je Abschnitt; Venen „TVT“, nie „DVT“ (nur Venen-Abschnitte – DVT
# heißt sonst Digitale Volumentomographie).
_FUSS_TITEL = re.compile(r"fuß|fuss|zehe|vorfuß|mittelfuß|großzeh|hallux|calcaneus|sprunggelenk", re.I)
_HAND_TITEL = re.compile(r"hand|finger|daumen|mittelhand", re.I)
_VENEN_TITEL = re.compile(r"vene|phlebo|thrombos", re.I)


# kaiscribe-rh76-n1 (Georg 19.12.2026, Übung RH83: „Unterschenkel Drittel kann man entweder zusammenschreiben oder einen
# Verbindungsstrich …“): getrennt erkannte Komposita zusammenschreiben (Standard: zusammen, kein Bindestrich). Liste aus
# RH83/RH85/RH76 + STT-Rohtext der Ordi-Läufe ab 01.10.2026 (365 Läufe: Klavikula Fraktur, Bursitis/Chondrokalzinose
# Zeichen, Jones Fraktur …). Nur eindeutige Paare (erstes Wort aus fester Liste), nie über Satzzeichen hinweg.
_KOMP_REGION = (r"Unterschenkel|Oberschenkel|Unterarm|Oberarm|Femur|Tibia|Fibula|Humerus|Radius|Ulna|Klavikula|Clavicula|"
                r"Metakarpale|Metatarsale|Mittelfuß|Mittelhand")
_KOMP_KNOCHEN = (r"Klavikula|Clavicula|Radius|Humerus|Femur|Tibia|Fibula|Patella|Skaphoid|Scaphoid|Kalkaneus|Calcaneus|"
                 r"Rippen|Wirbelkörper|Olekranon|Akromion|Acromion|Sternum|Skapula|Scapula|Metakarpale|Metatarsale")
_KOMP_SEHNE = (r"Supraspinatus|Infraspinatus|Subscapularis|Subskapularis|Teres-minor|Achilles|Bizeps|Trizeps|Quadrizeps|"
               r"Quadriceps|Patellar|Peroneus|Peronaeus|Tibialis-posterior|Tibialis-anterior|Glutaeus-medius|Gluteus-medius")
def _segment_nachbar(m):
    """Nur benachbarte Wirbel bilden ein Segment (L4/L5, C7/Th1, Th12/L1, L5/S1) – „C5 - Th1“ ist ein Bereich."""
    a, n, b, k = m.group(1), int(m.group(2)), m.group(3), int(m.group(4))
    return (a == b and k == n + 1) or (a, n, b, k) in {("C", 7, "Th", 1), ("Th", 12, "L", 1), ("L", 5, "S", 1),
                                                       ("L", 6, "S", 1), ("Th", 11, "L", 1), ("L", 4, "S", 1)}


_KOMPOSITA = (
    (re.compile(r"\b(" + _KOMP_REGION + r")\s+(Drittels?|Hälfte|Schaftes|Schaft|Kopfes|Kopf|Köpfchens|Köpfchen|Hals(?:es)?)\b"),
     lambda m: m.group(1) + m.group(2).lower()),
    (re.compile(r"\b(" + _KOMP_KNOCHEN + r")\s+(Fraktur(?:en)?)\b"), lambda m: m.group(1) + m.group(2).lower()),
    (re.compile(r"\b(" + _KOMP_SEHNE + r")\s+(Sehnen?)\b"), lambda m: m.group(1) + m.group(2).lower()),
    (re.compile(r"\b([A-ZÄÖÜ][a-zäöüß]{3,}(?:ose|itis))\s+(Zeichen)\b"), lambda m: m.group(1) + "zeichen"),
    (re.compile(r"\b(Jones|Monteggia|Galeazzi|Colles|Smith|Bennett|Rolando|Maisonneuve|Weber)\s+(Fraktur(?:en)?)\b"),
     lambda m: m.group(1) + "-" + m.group(2)),
    (re.compile(r"\b[Uu]lna[\s-]+([Mm]inus|[Pp]lus)[\s-]*[Vv]ariante\b"), lambda m: "Ulna-" + m.group(1).capitalize() + "-Variante"),
    # Nachtrag 3 (RH85): STT-Verhörer „Tendiosezeichen“, „Superspinatussehne“
    (re.compile(r"\b([Tt])endiose"), lambda m: m.group(1) + "endinose"),
    # kaiscribe-rh76-n2 (Georg RH36): „Lymphknoten Stationen“ → „Lymphknotenstationen“
    (re.compile(r"\b(Lymphknoten)\s+(Stationen|Station)\b", re.I), lambda m: m.group(1) + m.group(2).lower()),
    (re.compile(r"\b([Ss])uperspinatus"), lambda m: m.group(1) + "upraspinatus"),
    # Nachtrag 11 (Georg 19.12. RH8, STEHENDE REGEL): Bewegungssegment immer „L4/L5“ – gesprochen „L4 L5“, „L4 auf/zu/
    # versus/gegenüber L5“, „L4-L5“; Einzelwirbel bleiben, Bereiche („L1 bis L5“) bleiben
    (re.compile(r"\b(C|Th|L|S)\s?(\d{1,2})(?:\s*[-–/]\s*|\s+(?:auf|zu|versus|vs\.?|gegenüber)\s+|\s+)(C|Th|L|S)\s?(\d{1,2})\b"),
     lambda m: f"{m.group(1)}{m.group(2)}/{m.group(3)}{m.group(4)}" if _segment_nachbar(m) else m.group(0)),
    # Nachtrag 8 (RH25): STT-Verhörer „oberer/oval er/ovaler konfiguriert“ → „ovalär konfiguriert“
    (re.compile(r"\b(?:[Oo]berer|[Oo]val er|[Oo]valer|[Oo]valär)\s+(konfiguriert\w*)"),
     lambda m: ("O" if m.group(0)[0].isupper() else "o") + "valär " + m.group(1)),
)


def komposita(text):
    """„am mittleren Unterschenkel Drittel“ → „am mittleren Unterschenkeldrittel“, „Femur Schaft“ → „Femurschaft“,
    „Ulna minus Variante“ → „Ulna-Minus-Variante“ (kaiscribe-rh76-n1)."""
    t = text or ""
    for rx, ers in _KOMPOSITA:
        t = rx.sub(ers, t)
    return t


# kaiscribe-rh76-n1 Nachtrag 8 (Georg 19.12. RH25 Mamma-Sono): diktierte Zysten/Fibroadenom/Herd widersprechen dem
# Normalsatz „ohne Nachweis solider oder zystischer Läsionen“ – nur der betroffene Teil fällt weg.
_ZYSTE_DIKT = re.compile(r"zyste|zystisch|zysten", re.I)
_SOLIDE_DIKT = re.compile(r"fibroadenom|\bherd|herdbefund|solide|\bläsion|raumforderung|(?<!lymph)knoten|tumor|karzinom|lipom|papillom", re.I)
_VERNEINT_DIKT = re.compile(r"^\s*(?:kein|keine|ohne)\b|kein\w*\s+(?:nachweis|hinweis|anhalt)", re.I)
# kaiscribe-normalsaetze-weg-n1 (#985): verneint auch mitten im Satz/hinter „Sonographie:“ („Keine sonographische Korrelation zu
# den … Herdbefunden“); Vorgeschichte („Zustand nach Mammakarzinom“, „Mutter an … erkrankt“) ist kein Herd von heute
_SONO_NEG_VOR = re.compile(r"(?<![\wäöüß])(?:kein\w*|ohne|nicht|ausschluss)(?![\wäöüß])[^.;]*$", re.I)
_SONO_NEG_ENDE = re.compile(r"(?:^|\W)(?:,|jedoch|aber|sondern|allerdings|hingegen|sowie\s+(?:ein|mehrere))\s", re.I)
_SONO_NEG_NACH = re.compile(r"^[^.;,]{0,60}\bnicht\s+(?:nachzuweisen|nachweisbar|abgrenzbar|erkennbar|darstellbar)", re.I)
_SONO_VORGESCHICHTE = re.compile(r"(?:zustand nach|z\.?\s?n\.?|\bnach|status post|anamnes\w*|familiär\w*|mutter|schwester|tante|großmutter)"
                                 r"\s[^.;,]{0,50}$", re.I)


def _sono_bejaht(rx, satz):
    """Trifft rx im Satz einen Befund von heute (weder verneint noch Vorgeschichte)?"""
    s = satz or ""
    for m in rx.finditer(s):
        vor = s[:m.start()]
        neg = _SONO_NEG_VOR.search(vor)
        if neg and not _SONO_NEG_ENDE.search(neg.group(0)) or _SONO_NEG_NACH.search(s[m.end():]):
            continue
        if re.match(r"karzinom|tumor", m.group(0), re.I) and _SONO_VORGESCHICHTE.search(vor):
            continue
        return True
    return False


_SOL_ZYS = re.compile(r"(solide[rn]?) (?:oder|und|bzw\.?) (zystische[rn]?) (Läsionen|Raumforderung(?:en)?)", re.I)


def _sono_widerspruch(zeilen):
    """Zeilen eines Befund-Abschnitts → Zeilen; Normalsatz-Teil „solider oder zystischer …“ passend zum Diktat kürzen."""
    rest = [s for z in zeilen for s in re.split(r"(?<=[.!?])\s+", z)
            if not _SOL_ZYS.search(s)]
    zys = any(_sono_bejaht(_ZYSTE_DIKT, s) for s in rest)
    sol = any(_sono_bejaht(_SOLIDE_DIKT, s) for s in rest)
    if not (zys or sol):
        return zeilen
    aus = []
    for z in zeilen:
        teile = []
        for s in re.split(r"(?<=[.!?])\s+", z):
            m = _SOL_ZYS.search(s)
            if m and re.search(r"(?<![\wäöüß])weitere\w*(?![\wäöüß])", s[:m.start()], re.I):
                m = None               # „kein Nachweis weiterer solider oder zystischer Läsionen“ nimmt den Herd schon aus
            if m and zys and sol:
                s = re.sub(r"\s*(?:ohne Nachweis|kein Nachweis einer?) " + re.escape(m.group(0)) + r"(?: oder (\w+))?",
                           lambda n: (" ohne Nachweis von " + n.group(1)) if n.group(1) else "", s)
                if re.match(r"\s*(?:Kein Nachweis|\.)?\s*\.?\s*$", s) or re.match(r"Beidseits regelrechter echographischer Befund\.?$", s.strip()):
                    continue
            elif m:
                s = s.replace(m.group(0), (m.group(1) if zys else m.group(2)) + " " + m.group(3))
            teile.append(s)
        aus.append(" ".join(t for t in teile if t.strip()))
    return aus


def _sono_rest_weg(z):
    """Nachtrag 8: Kurzwort „Sono“/„Sonographie“ als eigener Satz/Rest am Zeilenende nie als Text stehen lassen."""
    z2 = re.sub(r"(^|(?<=[.!?]))\s*(?:\d+\.\s*)?Sono(?:graphie)?\.?\s*$", "", z)
    return z2.rstrip() if z2 != z else z


def schreibweisen_nb(intern):
    zeilen, titel = (intern or "").split("\n"), ""
    # Nachtrag 8: Befund-Abschnitt je Titel sammeln → Widerspruch „solider oder zystischer Läsionen“
    abschnitt, im_befund = [], False
    for i, z in enumerate(zeilen + ["## ende"]):
        st = z.strip()
        if st.startswith("## "):
            if abschnitt:
                neu = _sono_widerspruch([zeilen[k] for k in abschnitt])
                for k, n in zip(abschnitt, neu):
                    zeilen[k] = n
            abschnitt, im_befund = [], st[3:].strip().lower().rstrip(":") == "befund"
        elif im_befund and st and not st.startswith("⚠"):
            abschnitt.append(i)
    zeilen = [_sono_rest_weg(z) if z.strip() and not z.strip().startswith("##") else z for z in zeilen]
    for i, z in enumerate(zeilen):
        st = z.strip()
        if st.startswith("## ") and st[3:].strip().lower().rstrip(":") not in ("befund", "ergebnis"):
            titel = st[3:]
            continue
        if _FUSS_TITEL.search(titel) and not _HAND_TITEL.search(titel):
            z = re.sub(r"(?<![\wäöüß])MCP(?=[\s-]|$)", "MTP", z)
        elif _HAND_TITEL.search(titel) and not _FUSS_TITEL.search(titel):
            z = re.sub(r"(?<![\wäöüß])MTP(?=[\s-]|$)", "MCP", z)
        if _VENEN_TITEL.search(titel):
            z = re.sub(r"(?<![\wäöüß])DVT(?![\wäöüß])", "TVT", z)
        zeilen[i] = komposita(z)          # kaiscribe-rh76-n1: Komposita (rg + kp, gleiche Kette)
    return "\n".join(zeilen)


_SEITE_VORN = re.compile(r"^(Rechts|Links|Beidseits)\s+(?=\S)")


def _seite_doppelt_weg(intern, um):
    """kaiscribe-ursula-1812-rh23-rh30-text-n1 (Ursula 18.12., RH 23 „Hüfte rechts Status post Hüfttotalendoprothese.“):
    das Regionswort fällt beim Einarbeiten weg (RH43), die Seite blieb als „Rechts Status post …“ stehen, weil der Titel
    (CAS-Leistung ohne Seite) sie da noch nicht hatte – titel_seite_aus_diktat setzt sie erst danach in den Titel. Nennt
    der Abschnittstitel jetzt genau diese Seite, fällt das vorangestellte Seitenwort in Befund UND Ergebnis weg (wie RH43
    bei einem Titel mit Seite). um wird mitgezogen (Herkunft/Kopplung finden den Satz so, wie er im Befund steht)."""
    if not um or not intern:
        return intern
    zeilen = intern.split("\n")
    titel_i = [i for i, z in enumerate(zeilen) if ng._ist_titel(z)]
    for k, v in list(um.items()):
        m = _SEITE_VORN.match(v or "")
        if not m:
            continue
        rest = v[m.end():]
        rest = rest[:1].upper() + rest[1:]
        alt_k, neu_k = v.rstrip("."), rest.rstrip(".")
        if len(re.findall(r"[A-Za-zÄÖÜäöüß]{3,}", rest)) < 1:
            continue
        geaendert = False
        for n, ti in enumerate(titel_i):
            ende = titel_i[n + 1] if n + 1 < len(titel_i) else len(zeilen)
            if ng.titel_seite(zeilen[ti].strip()[3:]) != m.group(1).lower():
                continue
            for zi in range(ti + 1, ende):
                z = zeilen[zi]
                if alt_k in z:
                    zeilen[zi] = re.sub(r"(?:(?<=^)|(?<=[.!?:]\s)|(?<=^\d\.\s)|(?<=^\d\d\.\s))" + re.escape(alt_k),
                                        lambda _m: neu_k, z)
                    geaendert = geaendert or zeilen[zi] != z
        if geaendert:
            um[k] = rest
    return "\n".join(zeilen)


def _um(text, um):
    """RH43: diktierter Satz so, wie er nach dem Einarbeiten im Befund steht (ohne Regionswort am Anfang)."""
    if not um:
        return text
    k = " ".join((text or "").split())
    for key in (k, k + ".", k.rstrip(".")):
        if key in um:
            neu = um[key]
            return neu if k.endswith((".", "!", "?")) else neu.rstrip(".")
    return text


_FEHLT_HINWEIS = "Diktiert, steht aber nicht im Befund: „{}“"
_NORMAL_ERG = re.compile(r"^(?:\d+\.\s*)?(?:Unauffällig|Regelrecht|Altersentsprechend|Kein(?:e|en)? (?:pathologisch|auffällig))", re.M)
_FEHLT_FUELL = frozenset("rechts links beidseits rechte rechten linke linken beide beider unauffällig unauffällige "
                         "unauffälliger befund ergebnis kein keine keinen nachweis hinweis regelrecht regelrechte normal "
                         "normale normaler sonst keinerlei auffälligkeiten pathologische".split())


def diktat_fehlt(saetze, um, text):
    """kaiscribe-gelerntes-einbauen-n3 (Sicherung): Steht ein Normal-Ergebnis im Befund und ist von einem diktierten Satz
    KEIN Inhaltswort irgendwo im Text, → [Prüf-Hinweis]. Reine Ansagen und Normal-Diktat zählen nicht."""
    teile = re.split(r"^## Ergebnis\s*:?\s*$", text or "", flags=re.M)
    if len(teile) < 2 or not any(_NORMAL_ERG.search(t.strip().split("\n## ")[0]) for t in teile[1:]):
        return []
    voll, aus = _falten(text), []
    for s in saetze:
        t = _um(s, um) or ""
        w = [x for x in re.findall(r"[A-Za-zÄÖÜäöüß]{4,}", s) if x.lower() not in _FEHLT_FUELL]
        if not w or ng._nur_region(s) or ng._nur_normal(s) or _VERNEINT_DIKT.search(s):
            continue
        if any(_falten(x)[:max(4, len(x) - 3)] in voll for x in w + re.findall(r"[A-Za-zÄÖÜäöüß]{5,}", t)):
            continue
        aus.append(_FEHLT_HINWEIS.format(s.strip().rstrip(".")))
    return aus


def _norm_satz(s):
    return _falten(ng._NUM.sub("", s or ""))


def _befund_saetze(intern):
    out, sek = [], None
    for z in (intern or "").split("\n"):
        s = z.strip().lower().rstrip(":")
        if s in ("## befund", "## ergebnis"):
            sek = s
            continue
        if not z.strip() or z.strip().startswith("## ") or z.strip().startswith("⚠"):
            continue
        for a, e in br.saetze_mit_lage(z):
            out.append(z[a:e].strip())
    return out


def _rot_einsetzen(intern, zeilen):
    """Rote Prüfzeilen ans Ende des Befundteils des letzten Abschnitts (gehen mit an die Schreibkraft, blockieren EOL nicht)."""
    if not zeilen:
        return intern
    teile = ng._abschnitte(intern)
    if not teile:
        return (intern + "\n" + "\n".join(zeilen)).strip()
    t = teile[-1]
    erg = next((i for i, z in enumerate(t["zeilen"]) if z.strip().lower().rstrip(":") == "## ergebnis"), None)
    pos = erg if erg is not None else len(t["zeilen"])
    while pos > 1 and not t["zeilen"][pos - 1].strip():
        pos -= 1
    for k, z in enumerate(zeilen):
        t["zeilen"].insert(pos + k, z)
    return "\n\n\n".join("\n".join(x["zeilen"]).strip() for x in teile).strip()


# ── §14 Mammo / Mamma-Sono im Nur-Befund-Gerüst (kaiscribe-besprochenes-bauen-n2, Georg 17.12.2026 Bau-Go) ──
_MAMMO_STARK = re.compile(r"mamma|mammo|brust|bi-?rads|\bacr\b|mamille", re.I)
_MAMMO_SATZ = re.compile(r"mamma|mammo|brust|bi-?rads|\bacr\b|axill|mamille|sonogra|zyste|mikrokalk|drüsen|"
                         # kaiscribe-uebung-korrekturen-20261220-rh9 (RH17 Thorax + Mamma-Sono): Fibroadenom/Quadrant
                         r"quadrant|fibroadenom|echoarm|echoreich|echofrei|\d{1,2}\s*uhr\b", re.I)


def _ist_mammo_teil(t):
    return bool(t.get("titel")) and "mamma" in cv.regionen(t["titel"])


def mammo_teile(intern):
    """→ (Abschnitte, Indizes der Mammo-/Mamma-Sono-Abschnitte)."""
    teile = ng._abschnitte(intern)
    return teile, [i for i, t in enumerate(teile) if _ist_mammo_teil(t)]


def _teile_text(teile):
    return "\n\n\n".join("\n".join(t["zeilen"]).strip() for t in teile if "\n".join(t["zeilen"]).strip()).strip()


def _mammo_stand(intern, D, templates, cas, ibl_saetze, leistungen, normalsatz=False):
    """§14: Diktat in einem Auftrag mit Mammo-Abschnitt. Mammo-Sätze → voruntersuchung.mammo_live (Vorbefund-Felder,
    ACR/BI-RADS, Ergebnis-Regeln, ohne KI); andere Untersuchungen (selten) wie immer über live_stand. → (intern, Live)."""
    import voruntersuchung as vu  # noqa: PLC0415
    teile, idx = mammo_teile(intern)
    nur_mammo = len(idx) == len([t for t in teile if t.get("titel")])
    m_saetze, rest, erledigt = [], [], set()
    modus = None        # n5 (RH49): gesprochener Abschnittstitel wählt Mammo oder die anderen Untersuchungen (klebend)
    for x in D:
        t = x.text if x.text.rstrip().endswith((".", "!", "?")) else x.text.rstrip() + "."
        if not nur_mammo and not x.kopf and ng._nur_region(t):
            if "mamma" in cv.regionen(t):
                modus = "mammo"
                erledigt.add(id(x))
            else:
                modus = "rest"
                rest.append(t)
            continue
        if modus == "rest" and not _MAMMO_STARK.search(t) and not (x.kopf and "mamma" in cv.regionen(x.kopf)):
            rest.append(((x.kopf + ": ") if x.kopf else "") + t)
            continue
        if nur_mammo or modus == "mammo" or _MAMMO_SATZ.search(t) or (x.kopf and "mamma" in cv.regionen(x.kopf)):
            m_saetze.append((t, bool(x.nur_ergebnis)))
            erledigt.add(id(x))
        else:
            rest.append(((x.kopf + ": ") if x.kopf else "") + t)
    lv = ng.Live()
    lv_ns = []
    m_neu, rot = {}, []
    ziel = idx[0]
    for i in idx:
        alt = "\n".join(teile[i]["zeilen"])
        neu, _dikt, r = vu.mammo_live(alt, m_saetze if i == ziel else [], leistungen)
        if normalsatz and i == ziel and m_saetze:   # kaiscribe-normalsatz-raus-allgemein-n1: nur Widerspruchsregel
            neu, h_ns = ng.normalsatz_raus_text(neu, [t_ for t_, _e in m_saetze])
            lv_ns += [x for x in h_ns if x not in lv_ns]
        m_neu[i] = neu
        rot += r
    ohne = [t for k, t in enumerate(teile) if k not in idx]
    rest_intern = _teile_text(ohne)
    if rest and rest_intern:
        lv = ng.live_stand(rest_intern, " ".join(rest), templates, cas, ibl_saetze, alle_punkte=True, normalsatz=normalsatz)
        rest_intern = normalsatz_ersetzen(lv.intern or rest_intern, rest)
    lv.hinweise = list(lv.hinweise) + [x for x in lv_ns if x not in lv.hinweise]
    rest_teile = ng._abschnitte(rest_intern)
    out, k = [], 0
    for i, t in enumerate(teile):
        if i in m_neu:
            out.append({"titel": t["titel"], "zeilen": m_neu[i].split("\n")})
        elif k < len(rest_teile):
            out.append(rest_teile[k])
            k += 1
    out += rest_teile[k:]
    lv.mammo_rot = rot
    lv.mammo_erledigt = erledigt
    return _teile_text(out), lv


def mammo_rot_zeilen(intern):
    """Rote Zeilen der Mammo-Abschnitte (Gerüst-Prüfzeile + Prüfzeilen der Einarbeitung) – für die Markierung."""
    _t, idx = mammo_teile(intern)
    out = []
    for i in idx:
        out += [z.strip() for z in _t[i]["zeilen"] if z.strip().startswith("⚠")]
    return out


def mammo_sperre_anwenden(intern, senf):
    """Vorschlag auffällig / Vara ≥ 76 (Senf-Ablage der VM, kann nach dem Öffnen kommen) → Mammo-Abschnitt ohne
    Vorbefund (nur Titel + rote Zeile „kein Vorbefund übernommen (…) – Befund bitte diktieren“)."""
    import voruntersuchung as vu  # noqa: PLC0415
    grund = vu.senf_sperre(senf) if senf else ""
    if not grund:
        return intern
    teile, idx = mammo_teile(intern)
    if not idx:
        return intern
    for i in idx:
        teile[i]["zeilen"] = vu.mammo_ohne_vorbefund("\n".join(teile[i]["zeilen"]), grund).split("\n")
    return _teile_text(teile)


def mammo_marke_zurueck(intern, vb, leistungen, templates):
    """Von Hand geänderter Text trägt das (ausgeblendete) Kennzeichen „Vorbefund vom … übernommen“ nicht mehr: steht noch
    Text des Vorbefunds im Mammo-Abschnitt, kommt es zurück (Sperre und Einarbeitung wirken wie davor)."""
    import voruntersuchung as vu  # noqa: PLC0415
    teile, idx = mammo_teile(intern)
    if not idx or any(z.strip().startswith("⚠ Prüfen: ") and "Vorbefund" in z and "übernommen" in z for i in idx for z in teile[i]["zeilen"]):
        return intern
    befund, _erg, ok, _g = vu.mammo_geruest(vb, list(leistungen or []), templates)
    if not ok:
        return intern
    alt = [vu._norm(x) for z in befund[1:] for a, e in br.saetze_mit_lage(z) for x in [re.sub(r"^[^:.]{3,40}:\s*", "", z[a:e])]]
    for i in idx:
        z = teile[i]["zeilen"]
        n = vu._norm(" ".join(z))
        if any(len(x) > 11 and x in n for x in alt):
            k = next((j for j, x in enumerate(z) if x.strip().lower().rstrip(":") == "## befund"), 0)
            z.insert(k + 1, befund[0])
            return _teile_text(teile)
    return intern


def mammo_konstanz_stand(intern, vb, senf, leistungen, templates):
    """Ausgangslage für den Vergleichssatz (vor jedem Diktat) → {art: "vb" (Vorbefund gilt) | "kein" (keiner bzw. gesperrt),
    datum, marke: steht der Vorbefund im Text?} oder None (keine Mammographie heute, z. B. Mamma-Sono allein)."""
    import voruntersuchung as vu  # noqa: PLC0415
    teile, idx = mammo_teile(intern)
    if not idx or not any(str((x if isinstance(x, dict) else vars(x)).get("vorlage") or "").startswith("mammographie")
                          for x in leistungen or []):
        return None
    z = [x for i in idx for x in teile[i]["zeilen"]]
    marke = any(vu.ist_vb_marke(x) for x in z)
    ok = marke or (not any(vu.ist_kein_vb(x) for x in z) and not vu.senf_sperre(senf)
                   and vu.mammo_geruest(vb, list(leistungen or []), templates)[2])
    d = vu.datum_kurz((vb or {}).get("datum")) if ok and isinstance(vb, dict) else ""
    return {"art": "vb" if ok else "kein", "datum": d if re.fullmatch(r"\d{2}\.\d{2}\.\d{4}", d) else "", "marke": marke,
            "vb": bool(isinstance(vb, dict) and str(vb.get("text") or "").strip()), "nur": len(idx) == len([t for t in teile if t["titel"]])}


def mammo_vergleich(intern, vb, mk, satz, regionen=None, diktiert=(), templates=None, leistungen=None):
    """kaiscribe-mammo-befundkonstanz-n1 (Georg Riegler 29.12.2026): „Im Vergleich zum <Datum> Befundkonstanz.“ + Vorbefund.
    Ohne passenden Vorbefund bleibt „Befund bitte diktieren“ stehen, nichts wird übernommen. → (intern, info)."""
    import voruntersuchung as vu  # noqa: PLC0415
    info = {"pruef": [], "satz": "", "hinweis": "", "marke": False}
    teile, idx = mammo_teile(intern)
    if regionen and "mamma" not in regionen:
        return intern, info
    v = vu.vergleich_diktat(satz)
    if v is None:                                 # „Mammographie und Sonographie unverändert.“
        m = re.search(vu._K_FORMEL, str(satz or ""), re.I)
        v = {"wort": vu._k_wort(m.group(0)) if m else "unveränderter Befund", "datum": None}
    vgl, info["hinweis"] = vu.vergleich_satz(v, mk["datum"])
    for i in idx:
        z = teile[i]["zeilen"]
        kein = [k for k, x in enumerate(z) if vu.ist_kein_vb(x)]
        if mk["art"] == "kein":
            if not mk["vb"] and not v["datum"]:
                info["pruef"].append(PRUEF + "Keine Voruntersuchung vorhanden – „unverändert“ nicht übernommen")
                continue
            if kein and not re.search(r"konstan|vergleich", str(satz or ""), re.I):
                # Georg 18.12.2026 (Rückfrage C4): ein kurzes „Unverändert.“ reicht als eigener Satz statt der roten Zeile
                s_u = " ".join(str(satz or "").split()).strip()
                vgl = s_u[:1].upper() + s_u[1:] + ("" if s_u.endswith((".", "!", "?")) else ".")
                z[kein[0]] = vgl
            else:
                teile[i]["zeilen"] = vu.vergleich_einsetzen(z, vgl, diktiert)
            info["satz"] = vgl
            continue
        if not any(x.strip() and not x.strip().startswith(("#", "⚠")) for x in z):      # von Hand geleert → Vorbefund neu
            befund, erg, ok, _g = vu.mammo_geruest(vb, list(leistungen or []), templates)
            if ok:
                z = [z[0], "", "## Befund"] + "\n".join(befund).split("\n") + (["", "## Ergebnis"] + erg if erg else [])
                info["marke"] = True
        teile[i]["zeilen"] = vu.vergleich_einsetzen(z, vgl, diktiert)
        info["satz"] = vgl
    return _teile_text(teile), info


def _hand_stand():
    """Grundlage ist ein von Hand geänderter Text (EXE: basis, Übung: hand)."""
    return bool(_LAUF_HAND.get() or ke is not None and ke.HAND.get())


# ───────────── kaiscribe-schluckakt-frei-n1 (Georg 29.12.2026, Karte #767): Satz-Bibliothek Schluckakt/Ösophagus ─────────────
_SCHLUCK_BEZUG = re.compile(r"(?:oe|ö)soph|schluck|speiseröhre", re.I)
_SCHLUCK_ALLGEMEIN = frozenset(("hiatushernie", "stenose", "osteophyten", "divertikel", "web"))


def schluck_teile(intern):
    """→ (Abschnitte, Indizes der Schluckakt-/Breischluck-Abschnitte; Magen-Duodenum, CT, MR … zählen nicht)."""
    teile = ng._abschnitte(intern)
    return teile, [i for i, t in enumerate(teile) if sk.zustaendig(t["titel"])]


def _schluck_lesen(stand, D):
    """Diktierte Sätze → (D für den bisherigen Weg, Treffer, umgeschrieben, verbrauchte Sätze) oder None = Bibliothek nicht
    zuständig (kein eindeutiger Schluckakt-Abschnitt, nichts sicher verstanden). Vorschläge und „Ergebnis: …“ bleiben, wie sie sind."""
    if sk is None or not D or not sk.aktiv():
        return None
    teile, idx = schluck_teile(stand)
    if len(idx) != 1:
        return None
    kombi = len([t for t in teile if t["titel"]]) > 1

    def rein(s):
        return s.herkunft == "diktat" and not (s.nur_ergebnis or s.kopf or s.erg or s.rest)
    dran = [i for i, s in enumerate(D) if rein(s)]
    gelesen = sk.lesen([D[i].text for i in dran], fest=[s.text for s in D if not rein(s) and s.herkunft not in _VORSCHLAG],
                       nur=(lambda t: t["id"] not in _SCHLUCK_ALLGEMEIN or t.get("bezug") or bool(_SCHLUCK_BEZUG.search(t["satz"]))) if kombi else None)
    treffer = [t for g in gelesen for t in g["treffer"] if not t.get("doppelt")]
    if not treffer or _hand_stand() and not sk.passt(teile[idx[0]]["zeilen"], treffer):
        return None                            # von Hand geänderter Befund ohne den Normalsatz → wörtlich wie bisher
    neu, um, weg = list(D), {}, set()
    for i, g in zip(dran, gelesen):
        if g["rest"] == D[i].text:
            continue
        if g["rest"]:
            neu[i] = dataclasses.replace(D[i], text=g["rest"])
        else:
            neu[i] = None
            weg.add(_norm_satz(D[i].text))
        if g["treffer"]:
            k = " ".join(D[i].text.split())
            um[k if k.endswith((".", "!", "?")) else k + "."] = sk.befundsatz(g["treffer"][0])
    # derselbe Befund noch einmal als „Ergebnis: Kleine Hiatushernie.“ → steht schon in Befund und Ergebnis
    da = [(t["id"], t["werte"]) for t in treffer]
    for i, s in enumerate(D):
        if neu[i] is not None and i not in dran and s.herkunft == "diktat" and not (s.kopf or s.rest):
            g = sk.lesen([re.sub(r"^\s*ergebnis\s*:?\s*", "", s.text, flags=re.I)])[0]
            if g["treffer"] and not g["rest"] and all((t["id"], t["werte"]) in da for t in g["treffer"]):
                neu[i] = None
                weg.add(_norm_satz(s.text))
    return [s for s in neu if s is not None], treffer, um, weg


def _schluck_einsetzen(neu, treffer):
    """Bibliothekssätze in den Schluckakt-Abschnitt; Ergebnis: Bibliothekspunkte nach Rang, dann die übrigen, Normal-Ergebnis weg."""
    teile, idx = schluck_teile(neu)
    if len(idx) != 1:
        return None
    t = teile[idx[0]]
    t["zeilen"] = sk.in_abschnitt(t["zeilen"], treffer)
    return _teile_text(teile), [sk.befundsatz(x) for x in treffer] + sk.punkte(treffer)


def _intern_stand(intern, D, ops, templates, cas, ibl_saetze, mit_live=False, vb_ctx=None, kuerzel=None):
    """_intern_stand_kern; beim Schluckakt kommen sicher verstandene Pathologien als freigegebener Satz aus der Bibliothek."""
    k = dict(mit_live=mit_live, vb_ctx=vb_ctx, kuerzel=kuerzel)
    if sk is not None and D and sk.aktiv() and sk.kandidat([s.text for s in D if s.herkunft == "diktat"]):
        stand = intern
        if not (intern or "").strip():         # Vorlage kommt erst aus dem Diktat („Videoschluckakt. Kleine Hiatushernie.“)
            stand = _intern_stand_kern(intern, D, [], templates, cas, ibl_saetze, vb_ctx=vb_ctx, kuerzel=kuerzel)
        g = _schluck_lesen(stand, D)
        if g is not None:
            erg = _intern_stand_kern(intern, D, ops, templates, cas, ibl_saetze, schluck=g, **k)
            if erg is not None:
                return erg
    return _intern_stand_kern(intern, D, ops, templates, cas, ibl_saetze, **k)


def _nerv_ergebnis(D):
    """Sätze, die nur ins Ergebnis gehören: „Ergebnis: X“ und in der Übung alles, was dahinter im selben Diktat folgt."""
    aus, block, sonst = [], None, set()
    for s in D:
        if s.block and ns._uebung():
            block = s.ordnung[0]
        if s.nur_ergebnis:
            aus.append(s.text)
        elif block is not None and s.herkunft == "diktat" and s.ordnung[0] == block:
            if ns._satz_ende(s.text) not in sonst:            # wortgleich schon beschrieben: bleibt (auch) im Befund
                aus.append(s.text)
        else:
            sonst.add(ns._satz_ende(s.text))
    return tuple(aus)


def _intern_stand_kern(intern, D, ops, templates, cas, ibl_saetze, mit_live=False, vb_ctx=None, kuerzel=None, schluck=None):
    """intern + diktierte Sätze (live_stand) + Overlays → intern (bzw. (intern, Live) mit mit_live). schluck = _schluck_lesen:
    nur dessen Restsätze gehen den bisherigen Weg, die Treffer kommen danach aus der Bibliothek (None = kein Abschnitt dafür)."""
    D_alle, D = D, schluck[0] if schluck else D
    def _mit_punkt(s):
        return s.text if s.text.rstrip().endswith((".", "!", "?")) else s.text.rstrip() + "."
    # eingearbeitete Vorschlag-Sätze stehen einzeln: der Untersuchungsname nur vor dem ersten eines Punkts (wie beim Übernehmen)
    wdh = {id(b) for a, b in zip(D, D[1:]) if a.herkunft == b.herkunft == "einarb" and a.kopf == b.kopf and a.nr == b.nr}
    diktat = " ".join(((s.kopf + ": ") if s.kopf and id(s) not in wdh else "") + _mit_punkt(s) for s in D)
    lv = None
    um = {}
    if diktat.strip() and ns is not None and not (_hand_stand() and ns.nachdiktat_hand(intern, diktat, cas)) and (ns.aktiv_im_fall(cas, kuerzel, diktat) or (not (intern or "").strip()
                                                    and ns.diktat_ist_nerv(diktat, None if ns.ohne_textquelle() else kuerzel))):
        # kaiscribe-nervensono-n1 (Georg 17.12.2026, §15): Nervensono – je diktiertem Nerv ein eigener Abschnitt (Titel +
        # Normaltext der Einzel-Vorlage), Blockade eigener Abschnitt, Ergebnis nur aus dem Diktat
        merk = ns.NUR_ERGEBNIS.set(_nerv_ergebnis(D))
        merk_e = ns.EMPFEHLUNG.set(_nachsatz_ort(kuerzel))
        try:
            lv = ns.live(intern, diktat, templates, cas, [(o_[1], o_[2] or "") for o_ in ops if o_[0] == "angabe"])
        finally:
            ns.NUR_ERGEBNIS.reset(merk)
            ns.EMPFEHLUNG.reset(merk_e)
        neu = lv.intern
    elif diktat.strip() and mammo_teile(intern)[1]:
        neu, lv = _mammo_stand(intern, D, templates, cas, ibl_saetze, (vb_ctx or {}).get("leistungen"),
                               normalsatz=ng.normalsatz_raus_an(kuerzel))   # kaiscribe-normalsatz-raus-allgemein-n1
    elif diktat.strip():
        lv = ng.live_stand(intern, diktat, templates, cas, ibl_saetze, alle_punkte=True, nb_kuerzel=kuerzel,
                           aufzaehlen=ng.aufzaehlung_an(kuerzel),
                           normalsatz=ng.normalsatz_raus_an(kuerzel))   # kaiscribe-normalsatz-raus-allgemein-n1   # kaiscribe-ergebnis-aufzaehlung-n1
        um = getattr(lv, "umgeschrieben", None) or {}
        neu = normalsatz_ersetzen(lv.intern or intern, [x for x in (_um(_mit_punkt(s), um) for s in D) if x not in lv.platziert])
    else:
        neu = (intern or "").strip()
    nur_text_erg = set()
    if diktat.strip() and not (intern or "").strip() and not (neu or "").strip():
        # kaiscribe-rh76-n1 Nachtrag 9/10 (Georg 19.12.): Leistung ohne Vorlage (z. B. 24/30) – Diktat darf NIE
        # verschwinden → als „Nur Text“ in den Befund
        neu = "## Befund\n" + " ".join(_mit_punkt(s) for s in D if not s.nur_ergebnis)
        # kaiscribe-regeln-festschreiben-2012-n1 (Übung RH149 DEXA 16.12., rg + kp): „Beurteilung/Ergebnis: …“ ohne Vorlage
        # verschwand ganz (kein Ergebnis-Abschnitt zum Einfügen) → eigener Ergebnis-Abschnitt mit dem diktierten Satz
        erg_nt = [s for s in D if s.nur_ergebnis]
        if erg_nt:
            neu = ("" if neu.strip() == "## Befund" else neu.rstrip() + "\n\n") + "## Ergebnis\n" + \
                " ".join(_mit_punkt(s) for s in erg_nt)
            nur_text_erg = {id(s) for s in erg_nt}
    # „Ergebnis: …“ nur ins Ergebnis, wenn die Beschreibung schon einen Satz derselben Familie hat (sonst ergänzt)
    m_erl = getattr(lv, "mammo_erledigt", None) or set()
    for s in D:
        if id(s) in m_erl or id(s) in nur_text_erg:  # §14: im Mammo-Abschnitt / im Nur-Text-Ergebnis schon eingearbeitet
            continue
        if s.nur_ergebnis:
            neu = _ergebnis_nicht_doppelt(neu, s.text)
            if _nachsatz_ort(kuerzel):
                neu = _nur_ins_ergebnis(neu, _um(_mit_punkt(s), um))
        if s.erg:                                   # Senf-Punkt: Ergebnis-Satz des Senfs gekoppelt (§8)
            neu = _senf_ergebnis(neu, s.text, s.erg)
    if any(s.rest for s in D):
        neu = _ergebnis_rest(neu, D)
    nachgezogen = []
    vb_info = {"pruef": [], "standard": [], "nachladen": False}
    if schluck:
        fertig = _schluck_einsetzen(neu, schluck[1])
        if fertig is None:
            return None
        neu, nachgezogen = fertig
        um = dict(um, **schluck[2])
        lv = lv if lv is not None else ng.Live()
        lv.umgeschrieben, lv.schluck = um, schluck[3]
        lv.hinweise = [h for h in lv.hinweise if not re.match(r".{0,120}: Ergebnis nicht diktiert", h)]
        vb_info["pruef"] += [PRUEF + z for z in sk.pruefzeilen(schluck[1])]
    D = D_alle                                 # die Nummern der Befehle zählen über alle diktierten Sätze
    for art, a, b, nr, _o in ops:
        if art == "ersetzen":
            wo = finden(neu, a, nr)
            if len(wo) >= 1:
                neu = _ersetzen_text(neu, wo[0][0], wo[0][1], b)
                neu, nz = _ergebnis_nachziehen(neu, b)
                nachgezogen += nz
        elif art == "saetze":                       # Korrektur mit Ort: ganzer Satz gegen ganzen Satz, Befund + Ergebnis
            for x_, y_ in a:
                neu = "\n".join(z if z.strip().startswith("#") else z.replace(x_, y_) for z in neu.split("\n"))
        elif art == "streiche":
            neu = _satz_streichen(neu, a)
        elif art == "erg_zeile":                    # Ergebnis-Punkt (Gerüst/Vorbefund) ersetzen bzw. streichen (b == "")
            neu = _erg_zeile_setzen(neu, a, b)
        elif art == "wort_weg":                     # „Streiche <Wortgruppe>“ in Befund + Ergebnis (nie Titel)
            weg_ = _wort_weg_satz if ng.wortlaut_an(kuerzel) else _wort_weg
            if ng._uebungstexte_an():               # senf-ansage-prueffaelle-n1: auch im von Hand geänderten Befund bleibt der Satz ganz
                weg_ = lambda z, w, zeile, um_=neu: streichen_zeile(z, w, um_)  # noqa: E731
            neu = "\n".join(z if (z.strip().startswith("#") or z.strip().startswith("⚠")) else weg_(z, a, zeile=True)
                            for z in neu.split("\n"))
        elif art == "seite":
            neu = seite_setzen(neu, a)
        elif art == "kenn_weg":
            neu = ns.kennmuskeln_weg(neu)
        elif art == "titel_ersetzen":
            neu, _t = ng.titel_wort_ersetzen(neu, a, b)
        elif art in ("titel", "nur_text"):
            anker = D[nr].text if nr is not None and nr < len(D) else b
            anker = _um(anker if anker.rstrip().endswith((".", "!", "?")) else anker.rstrip() + ".", um) if anker else anker
            if art == "titel":
                neu, t_t = ng.titel_setzen(neu, a, anker)
            else:
                neu, t_t = ng.nur_text(neu, anker, [_um(_mit_punkt(s), um) for s in D], templates)
            if not t_t:
                vb_info["pruef"].append(("Titel" if art == "titel" else "Nur Text") + ": Abschnitt nicht eindeutig – bitte prüfen")
        elif art == "funktion":
            neu, t_f = ng.titel_funktion(neu, a)
            if not t_f:
                vb_info["pruef"].append("Funktionsaufnahmen: Wirbelsäule nicht eindeutig – Titel bitte prüfen")
        elif art == "unveraendert":
            ctx = vb_ctx or {}
            neu, inf = unveraendert_anwenden(neu, ctx.get("vb"), a, [_um(_mit_punkt(s), um) for s in D], ibl_saetze, templates,
                                             ctx.get("leistungen"), mk=ctx.get("mk"), je=ng.ergebnis_je_an(kuerzel), satz=b)
            if inf.get("mammo"):
                vb_info["mammo"] = inf["mammo"]
            vb_info["pruef"] += [p for p in inf["pruef"] if p not in vb_info["pruef"]]
            vb_info["standard"] += inf["standard"]
            vb_info["nachladen"] = vb_info["nachladen"] or inf["nachladen"]
            vb_info.setdefault("bibliothek", []).extend(inf.get("bibliothek") or [])
    if mit_live:
        if lv is None:
            lv = ng.Live()
        lv.nachgezogen = nachgezogen
        lv.vb_info = vb_info
        return neu, lv
    return ng.ergebnis_anzeige(neu, kuerzel)


def _ergebnis_nachziehen(intern, satz):
    """Überdiktierter/ersetzter Text im Befund ist ergebnisrelevant (Pathologie) → Ergebnis des Abschnitts zieht nach:
    Normal-Ergebnis wird ersetzt, sonst neuer Punkt (Georg 12.12.: „Neuer ergebnisrelevanter Befund → neuer Punkt“)."""
    satz = " ".join((satz or "").split()).strip()
    if not satz or not br.has_pathology(satz):
        return intern, []
    if not satz.endswith((".", "!", "?")):
        satz += "."
    teile = ng._abschnitte(intern)
    for t in teile:
        ei = next((i for i, z in enumerate(t["zeilen"]) if z.strip().lower().rstrip(":") == "## ergebnis"), None)
        if ei is None or not any(satz.rstrip(".") in z for z in t["zeilen"][1:ei]):
            continue
        erg = [i for i in range(ei + 1, len(t["zeilen"])) if t["zeilen"][i].strip()]
        if any(_norm_satz(satz) == _norm_satz(t["zeilen"][i]) for i in erg):
            return intern, []
        if erg and not any(br.has_pathology(t["zeilen"][i]) for i in erg):
            t["zeilen"][erg[0]] = satz
            for i in erg[1:]:
                t["zeilen"][i] = ""
        else:
            t["zeilen"].insert((erg[-1] + 1) if erg else ei + 1, satz)
        out = "\n\n\n".join("\n".join(z for k, z in enumerate(x["zeilen"]) if z or k == 0 or x["zeilen"][k - 1].strip()).strip()
                             for x in teile).strip()
        return out, [satz]
    return intern, []


def _nur_ins_ergebnis(intern, satz):
    """zusatzdiktat-n1: „Ergebnis: Kontrolle in 6 Wochen.“ ist eine Empfehlung, kein Bildbefund: steht sie nur in der Beschreibung,
    kommt sie ins Ergebnis. Diagnosen und Befunde gehen weiter den gewohnten Weg (Beschreibung zieht mit)."""
    if br.has_pathology(satz) or _diagnosen(satz):
        return intern
    da = any(_norm_satz(x) == _norm_satz(satz) for x in _ergebnis_saetze(intern))
    import nachdiktat as nd  # noqa: PLC0415 – baut auf diesem Modul auf
    l = nd.Lage(intern)
    for k, t in enumerate(l.teile()):
        for i in t.befund:
            for a, e in nd._saetze(l.zeilen[i], 0):
                if _norm_satz(l.zeilen[i][a:e]) == _norm_satz(satz) and t.label >= 0:
                    nd._satz_setzen(l, i, a, e, "")
                    if da:
                        return l.text
                    t = l.teile()[k]
                    p = t.punkte[0] if len(t.punkte) == 1 else None
                    if p is not None and nd._ist_normal_ergebnis(l.zeilen[p][nd._punkt_vorn(l.zeilen[p], p == t.label):]):
                        l.zeilen[p] = l.zeilen[p].rstrip() + " " + satz
                    else:
                        nd._punkt_dazu(l, k, satz)
                    return l.text
    return intern


def _ergebnis_nicht_doppelt(intern, satz):
    """Diktiertes „Ergebnis: X“: steht X auch im Befundteil, obwohl dort schon ein Satz derselben Familie steht
    (z. B. „Gelenkspalt medial gering verschmälert.“), dann X aus dem Befundteil nehmen (bleibt im Ergebnis)."""
    teile = ng._abschnitte(intern)
    for t in teile:
        fams = [f for f in _familien(t["titel"]) if re.search(f["ergebnis"], satz, re.I)]
        if not fams:
            continue
        sek, zeile_x, partner = None, None, None
        for zi, z in enumerate(t["zeilen"]):
            s = z.strip().lower().rstrip(":")
            if s in ("## befund", "## ergebnis"):
                sek = s
                continue
            if sek == "## ergebnis" or zi == 0:
                continue
            for a, e in br.saetze_mit_lage(z):
                x = z[a:e].strip()
                if _norm_satz(x) == _norm_satz(satz):
                    zeile_x = (zi, a, e)
                elif any(re.search(f["beschreibung"], x, re.I) and grade_in(x) for f in fams):
                    partner = (zi, a, e, x)
        if zeile_x and partner:
            zi, a, e = zeile_x
            pz, pa, pe, px = partner
            z = t["zeilen"][zi]
            if (pz, pa) > (zi, a):          # Beschreibung hing am Ende → an die Stelle des Ergebnis-Satzes (Normalsatz-Platz)
                zp = t["zeilen"][pz]
                t["zeilen"][pz] = re.sub(r"[ \t]{2,}", " ", zp[:pa] + zp[pe:]).rstrip()
                z = t["zeilen"][zi]
                t["zeilen"][zi] = re.sub(r"[ \t]{2,}", " ", (z[:a] + px + z[e:])).strip()
            else:
                t["zeilen"][zi] = re.sub(r"[ \t]{2,}", " ", (z[:a] + z[e:])).strip()
    return "\n\n\n".join("\n".join(x["zeilen"]).strip() for x in teile).strip()


# ───────────── kaiscribe-senf-korrigieren-pruefzeile-n1 (Georg 20.12.2026): Punkt/Teil/Wortgruppe, Prüfzeilen ─────────────
_NUMMER_VORN = re.compile(r"^\s*(\d{1,2})\.\s+")


def _ergebnis_punkte(text):
    """Angezeigter Befund → [(Nummer, Zeile ohne Nummer)] aller Ergebnis-Punkte (⚠-Zeilen zählen nicht). Ohne Nummer
    (einziger Punkt eines Abschnitts) zählt fortlaufend wie die Anzeige."""
    out, im_erg, k = [], False, 0
    for z in (text or "").split("\n"):
        s = z.strip()
        if s.startswith("## ") or s.startswith("# "):
            im_erg = s.lstrip("#").strip().lower().rstrip(":") == "ergebnis"
            continue
        if not im_erg or not s or s.startswith("⚠"):
            continue
        m = _NUMMER_VORN.match(s)
        k = int(m.group(1)) if m else k + 1
        out.append((k, _NUMMER_VORN.sub("", s)))
    return out


def _erg_zeile_setzen(intern, alt, neu):
    """Ergebnis-Zeile alt (ohne Nummer verglichen) → neu; neu == "" streicht sie. Nur in „## Ergebnis“-Teilen."""
    ziel, out, im_erg, fertig = _norm_satz(alt), [], False, False
    for z in (intern or "").split("\n"):
        s = z.strip()
        if s.startswith("#"):
            im_erg = s.lstrip("#").strip().lower().rstrip(":") == "ergebnis"
        elif im_erg and not fertig and s and _norm_satz(_NUMMER_VORN.sub("", s)) == ziel:
            fertig = True
            if not neu:
                continue
            m = _NUMMER_VORN.match(s)
            n2 = neu if neu.rstrip().endswith((".", "!", "?")) else neu.rstrip() + "."
            z = (m.group(0) if m else "") + n2
        out.append(z)
    return "\n".join(out)


def _aufraeumen(t):
    t = re.sub(r"[ \t]{2,}", " ", t).lstrip(" ,;")
    t = re.sub(r"\s+([.,;:])", r"\1", t)
    t = re.sub(r"(?<![\wäöüß])(?:mit|und|sowie|bei|im|am|an|in|von|der|des|die|das|den|ohne|einer?|eines?)\s*(?=[.;])", "", t,
               flags=re.I)
    t = re.sub(r"[,;]\s*(?=[.;])|(?<=[.;:])\s*[,;]", "", t)
    t = re.sub(r"\.\s*\.", ".", t)
    t = re.sub(r"[,;]\s*(?=(?:und|sowie|oder)(?![\wäöüß]))", " ", t, flags=re.I)
    t = re.sub(r"(^|[.!?:]\s+)(?:und|sowie|oder)\s+", r"\1", t, flags=re.I)
    t = re.sub(r"(?<![\wäöüß])(?:und|sowie|oder)\s+(?=(?:und|sowie|oder)(?![\wäöüß]))", "", t, flags=re.I)
    t = re.sub(r"[ \t]{2,}", " ", t)
    t = re.sub(r"^[\s,;.:]+", "", t)
    t = re.sub(r"(^|[.!?]\s+)([a-zäöü])", lambda m: m.group(1) + m.group(2).upper(), t)
    return t.strip() if re.search(r"[A-Za-zÄÖÜäöüß]", t) else ""


def _wort_weg(text, alt, zeile=False):
    """„Streiche <Wortgruppe>“: jede Fundstelle (STT-tolerant wie finden) heraus, Satzzeichen/Füllwörter aufgeräumt.
    zeile=True: eine Befundzeile mit Nummer („2. …“) – die Nummer bleibt, leere Punkte verschwinden."""
    if not text:
        return text
    nr = ""
    if zeile:
        m = _NUMMER_VORN.match(text)
        if m:
            nr, text = m.group(0), text[m.end():]
    wo = finden(text, alt)
    if not wo:
        return (nr + text) if zeile else text
    for a, e in sorted(wo, reverse=True):
        text = text[:a] + " " + text[e:]
    t = _aufraeumen(text)
    return (nr + t if t else "") if zeile else t


_REST_VERB = re.compile(r"^(?:ist|sind|war|waren|wird|werden|hat|haben|zeigt|zeigen|stellt|stellen|weist|weisen|liegt|liegen|"
                        r"erscheint|erscheinen|kommt|kommen|misst|messen|beträgt|betragen|steht|stehen)(?![\wäöüß])", re.I)


def _rest_ohne_sinn(rest):
    """Satzrest nach dem Streichen: beginnt mit dem Zeitwort („Ist im Normbereich.“) oder hat kein Hauptwort („Unauffällige.“)."""
    w = re.findall(r"[A-Za-zÄÖÜäöüß][\wÄÖÜäöüß-]*", rest or "")
    if not w or _REST_VERB.match(rest):
        return True
    if any(x[:1].isupper() for x in w[1:]):
        return False
    return bool(grad_wort(w[0]) or ng._VN_AUSSAGE.match(w[0]))


def _wort_weg_satz(text, alt, zeile=False):
    """kaiscribe-wortlaut-antippen-n1 (Übung Hüfte: „Streiche den CCD-Winkel“ ließ „Ist im Normbereich.“ stehen): _wort_weg je
    Satz; bleibt vom Satz nur ein Rest ohne Sinn (_rest_ohne_sinn), fällt der ganze Satz."""
    if not finden(text, alt):
        return text
    aus = []
    for a, e in ng._organ_lage(text):
        nr = _NUMMER_VORN.match(text[a:e]) if zeile else None
        vorn, rumpf = (nr.group(0), text[a:e][nr.end():]) if nr else ("", text[a:e].strip())
        if finden(rumpf, alt):
            rumpf = _wort_weg(rumpf, alt)
            if _rest_ohne_sinn(rumpf):
                continue
        aus.append((vorn + rumpf).strip())
    neu = " ".join(x for x in aus if x)
    return neu if neu != text.strip() else _wort_weg(text, alt, zeile=zeile)


_KEINE_ADJ = {"die", "der", "den", "dem", "des", "eine", "einer", "einen", "einem", "eines", "keine", "keiner", "keinen",
              "ohne", "mit", "unter", "über", "ueber", "hinter", "neben", "zwischen", "sowie", "oder", "aber", "wie", "ebene",
              "ebenen", "seite", "kante", "spalte"}
_TEIL_LINKS = re.compile(r",|;|:|(?<![\wäöüß])(?:und|sowie|mit|bei|ohne|samt)(?![\wäöüß])", re.I)
_TEIL_RECHTS = re.compile(r",|;|\.(?!\d)|(?<![\wäöüß])(?:und|sowie)(?![\wäöüß])", re.I)


def _teil_weg(text, teil):
    """„Senf 2 ohne Zysten übernehmen“: den Satzteil um <Teil> (bis zum nächsten Komma/„und“/„mit“) herausnehmen,
    höchstens 6 Wörter – sonst nur die Fundstelle. Nicht gefunden → Text unverändert."""
    if not text or not teil:
        return text
    wo = finden(text, teil)
    if not wo:
        return text
    a, e = wo[0]
    while True:                              # Eigenschaftswörter direkt davor gehören dazu („kleinen subchondralen Zysten“)
        m = re.search(r"([A-Za-zÄÖÜäöüß-]+(?:e|en|er|es|em))\s+$", text[:a])
        if not m or m.group(1).lower() in _KEINE_ADJ:
            break
        a = m.start(1)
    li = [m for m in _TEIL_LINKS.finditer(text, 0, a)]
    re_ = _TEIL_RECHTS.search(text, e)
    l0 = li[-1].start() if li else a
    r0 = re_.start() if re_ else len(text)
    if len(text[l0:a].split()) > 3:         # Bindewort weit weg → nur ab der Fundstelle („Erguss im Recessus …“)
        li, l0 = [], a
    if len(text[e:r0].split()) > 3:
        r0 = e
    if li:                                   # mit dem Bindewort davor heraus („… verschmälert mit kleinen Zysten.“)
        return _aufraeumen(text[:l0] + " " + text[r0:])
    if l0 == a and a > 0:
        return _aufraeumen(text[:a] + " " + text[r0:])
    rest = text[r0:]                         # am Satzanfang: das Bindewort danach mit heraus
    m = re.match(r"\s*(?:,|;|und|sowie)\s*", rest, re.I)
    return _aufraeumen(text[:l0] + (rest[m.end():] if m else rest))


# kaiscribe-senf-ansage-prueffaelle-n1 (Georg 28.12.2026, nur Übung): „Entferne die teilweise kantenverbindenden Spondylophyten“ ließ „… mit
# linksbetonten.“ stehen, „Streiche kantenverbindend“ „… en Spondylophyten“. Gestrichen wird jetzt genau das Genannte, der Satz bleibt ganz.
_ST_ARTIKEL = re.compile(r"^(?:(?:die|den|das|der|dem|des|eine[nrms]?|ein|alle|bitte|aber|noch)\s+)+", re.I)
_ST_ADVERB = (r"(?!(?:mit|ohne|und|sowie|oder|bei|in|im|am|an|auf|aus|von|vom|zu|zum|zur|nach|durch|bis|ist|sind|war|zeigt|nicht|kein|aber|betont|rechts|links|"
              r"beidseits|medial|lateral|ventral|dorsal|cm|mm|der|die|das|des|dem|den|ein|eine[nrms]?|keine[nrms]?)(?:\s|$))[a-zäöüß]{3,}(?<!en)(?<!er)(?<!em)(?<!e)")
_ST_BEIWORT = re.compile(r"(?<![\wäöüßÄÖÜ-])(?!(?:[Dd](?:ie|er|en|em|es)|[Ee]ine[nrms]?|[Kk]eine[nrms]?|mit|ohne|unter|über|hinter|neben|bei|sowie|oder|aber)\s)"
                         r"((?:" + _ST_ADVERB + r"\s+)?[a-zäöüß][\wäöüß-]*(?:e|en|er|es|em)|^[A-ZÄÖÜ][a-zäöüß-]+(?:e|en|er|es|em)(?=\s+$)|"
                         r"^(?:Klein|Groß|Gering|Mäßig|Deutlich|Multipl|Ausgeprägt|Zart|Grob)[a-zäöüß]*(?=\s*,))\s*,?\s*$")
_ST_BLEIBT = ((re.compile(r"spondylophyt", re.I), re.compile(r"spondylo(?:se|sis)", re.I)),)     # Beschreibung ↔ Diagnose: steht die Diagnose, bleibt sie beschrieben
_ST_PRAEP = re.compile(r"^(?:mit|bei|ohne|der|des|dem|den|die|das|in|im|am|an|auf|von|vom|zu|zum|zur|nach|sowie|und|durch|ist|sind|betont|rechts|links|beidseits|"
                       r"rechtsbetont|linksbetont|[LCST]\d|Th\d)(?![\wäöüß])", re.I)


def _st_beiwort(text, a, e):
    """Eigenschaftswort(e) [a:e] heraus, Komma und Großschreibung stimmen danach."""
    v, n = text[:a].rstrip(), text[e:].lstrip()
    m = re.search(r"(?:^|\s)" + _ST_ADVERB + r"$", v, re.I)
    v = v[:m.start()].rstrip() if m else v
    if n[:1] == ",":
        n = n[1:].lstrip()
    elif v[-1:] == "," and re.match(r"(?:[a-zäöüß-]+(?:e|en|er|es|em)\s+)*[A-ZÄÖÜ]", n):
        v = v[:-1]
    v = re.sub(r"\s+(?:und|sowie)$", "", v) if re.match(r"[A-ZÄÖÜ]", n) else v
    t = (v + " " + n).strip()
    return re.sub(r"\s+([.,;])", r"\1", t[:1].upper() + t[1:])


def streichen_satz(satz, was, umfeld=""):
    """EIN Satz ohne das Genannte → (Satz oder "", Rest, der mit wegfiel). umfeld = Text und Ergebnis desselben Punkts."""
    was = _ST_ARTIKEL.sub("", " ".join((was or "").split()).strip(" .,;:"))
    wo = finden(satz, was) if was else []
    if not wo:                                   # „die linksbetonten Spondylophyten“, dazwischen steht noch ein Eigenschaftswort
        w = was.split()
        if len(w) > 1 and w[-1][:1].isupper() and all(x[:1].islower() for x in w[:-1]) and all(finden(satz, x) for x in w):
            bleibt = any(b.search(w[-1]) and dx.search(satz + " " + umfeld) for b, dx in _ST_BLEIBT)
            return streichen_satz(satz, " ".join(w[:-1]) if bleibt else w[-1], umfeld)
        return satz, ""
    a, e = wo[0]
    while a > 0 and re.match(r"[\wäöüßÄÖÜ-]", satz[a - 1]):
        a -= 1
    while e < len(satz) and re.match(r"[\wäöüßÄÖÜ-]", satz[e]):
        e += 1
    st = satz[a:e]
    worte = list(re.finditer(r"[\wäöüßÄÖÜ-]+", st))
    nomen = [w for i, w in enumerate(worte) if w.group(0)[:1].isupper() and not (
        a == 0 and i == 0 and (len(worte) > 1 and any(x.group(0)[:1].isupper() for x in worte[1:]) or re.match(r"\s*,?\s*(?:[a-zäöüß-]{3,}(?:s|e|en|er|es)\s+)*[A-ZÄÖÜ][a-zäöüß]", satz[e:]))
        and re.search(r"(?:e|en|er|es)$", w.group(0)))]
    if not nomen:
        neu = _st_beiwort(satz, a, e) if re.match(r"\s*,?\s*(?:(?:und|sowie|" + _ST_ADVERB + r"|[a-zäöüß-]+(?:e|en|er|es|em))\s+)*[A-ZÄÖÜ]", satz[e:]) else _aufraeumen(satz[:a] + " " + satz[e:])
        return ("", "") if _st_leer(neu) else streichen_satz(neu, was, umfeld) if finden(neu, was) and len(neu) < len(satz) else (neu, "")
    for beschr, dx in _ST_BLEIBT:
        if beschr.search(st) and len(worte) > 1 and dx.search(satz + " " + umfeld):
            k = next(w for w in worte if beschr.search(w.group(0)))
            if k.start() > 0:
                return _st_beiwort(satz, a, a + k.start()), ""
    while m := _ST_BEIWORT.search(satz[:a]):     # Eigenschaftswörter davor gehören zum Hauptwort
        a = m.start(1)
    v, n = satz[:a].rstrip(), satz[e:]           # „… der Aorta“, „… links“ hängt am Gestrichenen
    ort = re.match(r"\s+(?:(?:de[rsmn]|im|in|am|an|rechts|links|beidseits|medial|lateral|ventral|dorsal|[LCST]\d\S*|Th\d\S*)(?![\wäöüß])[^,;.]*?)(?=\s+(?:mit|und|sowie|bei|ohne)\s|[,;.]|$)", n)
    if ort:
        n = n[ort.end():]
    v2 = re.sub(r"(?:\s*,)?\s*(?:mit|und|sowie|bei|samt|inklusive)?(?:\s+(?:de[rnms]|die|das|eine[rnms]?))?$", "", v)
    anfang = not v2.strip(" ,;")
    if re.fullmatch(r"(?:der|die|das|ein|eine)\s*", v2, re.I):        # „Der CCD-Winkel ist im Normbereich.“ – die Aussage geht mit
        m = re.search(r"(?:,|\s(?:und|sowie))\s+((?:(?!,|\s(?:und|sowie)\s).)*[A-ZÄÖÜ][a-zäöüß]{3,}.*)$", n)      # weitere Aussage im selben Satz bleibt
        rest = m.group(1).strip(" ,;.") if m else ""
        if not rest or re.match(r"\s*(?:und|sowie)\s", n) or _ST_PRAEP.match(rest) and not re.match(r"(?:der|die|das)\s", rest, re.I):
            return "", rest                       # nicht sicher trennbar → Prüfhinweis
        return rest[:1].upper() + rest[1:] + ".", ""
    if anfang:
        rest = n.strip(" ,;.")
        m = re.match(r"(?:mit|bei|ohne)\s+(.+)$", rest)
        if m or not rest:
            return "", rest
        rest = re.sub(r"^(?:und|sowie)\s+", "", rest)
        neu = rest[:1].upper() + rest[1:] + "."
        return ("", "") if _st_leer(neu) else ("", rest) if _ST_PRAEP.match(rest) and re.match(r"\s*(?:,|und\s|sowie\s)", n) else ("", "") if _ST_PRAEP.match(rest) else (neu, "")
    weg_, n = v[len(v2):].strip(" ,").lower(), n.strip()
    if re.match(r"(?:,|und\s|sowie\s)", n) and re.match(r"(?:mit|bei|samt)(?!\w)", weg_):
        v2, n = v2 + " " + weg_.split()[0], re.sub(r"^(?:,|und|sowie)\s*", "", n)        # „mit A, B und C“ ohne A → „mit B und C“
    elif re.match(r"(?:und|sowie)\s+de[rs]\s", n) and re.fullmatch(r"de[rs]", weg_):
        n = re.sub(r"^\S+\s+", "", n)            # „der A und der B“ ohne A → „der B“
    elif re.match(r"(?:und|sowie)(?!\w)", weg_) and n in (".", "") and "," in v2 and not re.search(r"\s(?:und|sowie)\s", v2[v2.rfind(","):]):
        v2 = v2[:v2.rfind(",")] + " und" + v2[v2.rfind(",") + 1:]                         # „A, B und C“ ohne C → „A und B“
    neu = _aufraeumen(v2 + " " + n)
    neu = re.sub(r"(?<=[\wäöüß])\s+(?=[,;.])", "", neu)
    return ("", "") if _st_leer(neu) else (neu if neu.endswith((".", "!", "?")) else neu + ".", "")


def _st_leer(t):
    w = re.findall(r"[A-Za-zÄÖÜäöüß][\wäöüß-]*", t or "")
    return not any(len(x) > 3 and x[:1].isupper() for x in w) or bool(_ST_PRAEP.match(t)) and not re.match(r"(?:im|in|am|an|bei|der|die|das)\s", t, re.I) \
        or bool(re.search(r"(?:^|\s)(?:ist|sind|zeigt|zeigen|war)\.?$", t)) or bool(re.fullmatch(r"\S+e[rs]?\s*\.?", t.strip()) and grad_wort(w[0]))


def streichen_text(text, was, umfeld=""):
    """streichen_satz über einen mehrsätzigen Text → (Text, mitgefallene Reste)."""
    aus, reste = [], []
    for a, e in br.saetze_mit_lage(text or "", ordinal=True):
        s = text[a:e].strip()
        neu, rest = (s, "") if re.match(r"(?:kein\w*|ohne)\s", s, re.I) else streichen_satz(s, was, umfeld or text)
        aus += [neu] if neu else []
        reste += [rest] if rest else []
    return " ".join(aus), reste


def streichen_zeile(zeile, was, umfeld):
    """streichen_text für eine Befundfeld-Zeile (Nummer bleibt, leere Punkte verschwinden)."""
    m = _NUMMER_VORN.match(zeile)
    nr, text = (m.group(0), zeile[m.end():]) if m else ("", zeile)
    if not finden(text, _ST_ARTIKEL.sub("", was)):
        return zeile
    t = streichen_text(text, was, umfeld)[0]
    return nr + t if t else ""


def streichen_in(D, was):
    """→ (neue Satzliste, mitgefallene Reste) oder None (das Genannte steht in keinem diktierten/übernommenen Satz)."""
    teile = [was]
    if not any(streichen_text(x.text + " " + (x.erg or ""), was)[0] != " ".join((x.text + " " + (x.erg or "")).split()) for x in D):
        teile = [t for t in re.split(r"\s*,\s*|\s+(?:und|sowie)\s+", was) if t.strip()]      # „Streiche A und B“
        if len(teile) < 2:
            return None
    neu, reste, da = list(D), [], False
    for w in teile:
        aus = []
        for x in neu:
            um = x.text + " " + (x.erg or "")
            (t2, r2), (e2, _r) = streichen_text(x.text, w, um), streichen_text(x.erg or "", w, um)
            if t2 == " ".join(x.text.split()) and e2 == " ".join((x.erg or "").split()):
                aus.append(x)
                continue
            da, reste = True, reste + [r for r in r2 if r not in reste]
            if t2 or e2:
                aus.append(_Satz(t2 or e2, x.ordnung, x.nur_ergebnis or not t2, x.herkunft, x.kopf, e2 if t2 else "", x.nr))
        neu = aus
    return (neu, reste) if da else None


def _pz_norm(z):
    return " ".join(re.sub(r"^\s*⚠\s*(?:Prüfen:\s*)?", "", str(z or "")).split()).strip().lower()


def pruefzeilen(text):
    """Alle roten Prüfzeilen („⚠ …“) eines Befundtexts (für EOL: Liste an Schreibraum/Vidier-Ansicht, nie nach CAS)."""
    return [z.strip() for z in (text or "").split("\n") if z.strip().startswith("⚠")]


def pruef_notiz(zeile):
    """„⚠ Prüfen: Korrigiert …“ → „Prüfen: Korrigiert …“ (Notiz der Ziel-Datei, für Schreibraum/Vidier-Ansicht)."""
    t = " ".join(re.sub(r"^\s*⚠\s*", "", str(zeile or "")).split())
    return t if t.lower().startswith("prüfen") else "Prüfen: " + t


def ohne_pruefzeilen(text):
    """Befundtext ohne „⚠ …“-Zeilen (EOL → CAS: Prüfzeilen nie im Befundtext; sie gehen als Liste an Schreibraum/Vidier-
    Ansicht). Leerzeilen-Häufung danach zusammengezogen."""
    out = []
    for z in (text or "").split("\n"):
        if z.strip().startswith("⚠"):
            continue
        if not z.strip() and out and not out[-1].strip() and len(out) > 1 and not out[-2].strip():
            continue
        out.append(z)
    return "\n".join(out).strip()


def _pruefzeilen_raus(intern, zeilen=None, behalten=()):
    """⚠-Zeilen aus dem Befund: zeilen None = alle (außer behalten), sonst nur diese (normiert)."""
    halt = {_pz_norm(b) for b in behalten or ()}
    out = []
    for z in (intern or "").split("\n"):
        s = z.strip()
        if s.startswith("⚠") and _pz_norm(s) not in halt and (zeilen is None or _pz_norm(s) in zeilen):
            continue
        out.append(z)
    return "\n".join(out)


def _satz_streichen(intern, satz):
    out = []
    for z in (intern or "").split("\n"):
        i = z.find(satz)
        if i >= 0:
            z = re.sub(r"[ \t]{2,}", " ", z[:i] + z[i + len(satz):]).rstrip()
            if not z.strip() and out and not out[-1].strip():
                continue
        out.append(z)
    return "\n".join(out).strip()


# ───────────────────────────── EOL vormerken ─────────────────────────────
class EolVormerkung:
    """§3: EOL während der Einarbeitung → vorgemerkt, automatisch ausgeführt, sobald alles drin ist. Nie EOL mit nicht
    eingearbeitetem Diktat. Rote Zeilen blockieren nicht (gehen an die Schreibkraft)."""

    def __init__(self):
        self.vorgemerkt = False

    def eol(self, offen):
        """EOL gedrückt; offen = Zahl noch nicht eingearbeiteter Abschnitte → 'jetzt' | 'vorgemerkt'."""
        if offen > 0:
            self.vorgemerkt = True
            return "vorgemerkt"
        self.vorgemerkt = False
        return "jetzt"

    def eingearbeitet(self, offen):
        """Nach jeder Einarbeitung: True = jetzt die vorgemerkte EOL ausführen."""
        if self.vorgemerkt and offen <= 0:
            self.vorgemerkt = False
            return True
        return False


# ───────────────────────────── Ziel je Arzt (zentral gemerkt) ─────────────────────────────
def ziel_lesen(datei, kuerzel, standard=ZIEL_VIDIERLISTE):
    """Zuletzt gewählte Einstellung „→ Vidierliste / → Schreibraum“ je Arzt (zentrale Datei, z. B.
    X:\\KaiScribe\\Daten\\nur_befund_ziel.json bzw. Übungsdienst basis/nur_befund_ziel.json). Fehlt sie: standard."""
    try:
        with open(datei, encoding="utf-8") as f:
            d = json.load(f)
        z = ((d.get(str(kuerzel or "").lower()) or {}).get("ziel"))
        return z if z in ZIELE else standard
    except (OSError, ValueError, AttributeError):
        return standard


def ziel_schreiben(datei, kuerzel, ziel, jetzt=None):
    """Einstellung merken (IMMER die letzte, Georg 12.12.) – atomar (tmp + replace), andere Kürzel bleiben."""
    import datetime as _dt   # noqa: PLC0415
    if ziel not in ZIELE or not kuerzel:
        raise ValueError("ziel")
    try:
        with open(datei, encoding="utf-8") as f:
            d = json.load(f)
        if not isinstance(d, dict):
            d = {}
    except (OSError, ValueError):
        d = {}
    d[str(kuerzel).lower()] = {"ziel": ziel, "zeit": (jetzt or _dt.datetime.now()).isoformat(timespec="seconds")}
    os.makedirs(os.path.dirname(os.path.abspath(datei)), exist_ok=True)
    tmp = datei + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    os.replace(tmp, datei)
    return d


def ziel_datei_befund(ordner, nr, ziel, notizen=()):
    """Je Befund neben <Nr>.rakscribe.txt: <Nr>.ziel.json {ziel, notizen} – der Roboter (ris-mods) lässt einen
    Schreibraum-Befund liegen (Status bleibt „diktiert“, Damen öffnen mit T). Nie DB-Schreiben."""
    if ziel not in ZIELE or not nr:
        raise ValueError("ziel/nr")
    p = os.path.join(ordner, f"{nr}.ziel.json")
    with open(p + ".tmp", "w", encoding="utf-8") as f:
        json.dump({"ziel": ziel, "notizen": list(notizen or [])}, f, ensure_ascii=False)
    os.replace(p + ".tmp", p)
    return p
