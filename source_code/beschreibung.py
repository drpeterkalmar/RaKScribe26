"""Diagnose diktiert → Beschreibung im Befundtext (kaiscribe-diagnose-beschreibung-n1, Georg Riegler 16.12.2026).

Georg: „Ich sage mäßiggradige Omarthrose. Warum schreibst du dann oben keine Beschreibung hin? … Wir sagen diagnose und du
beschreibst. Bei jeder Untersuchung“ – „Wie ich im Oktober und November mit dir geübt habe hat das schon gut geklappt …
Das darf auch nie wieder raus!!!“

Ursache: Der klassische Weg (RaKScribe.process_dictation → llm_anbieter, maskiertes Claude) schrieb aus der Diagnose die
Beschreibung (radiology_prompt.txt: KONFLIKT-REGELN, K&L-TABELLE …). Die Nur-Befund-Ansicht (nur_befund.py) rechnet rein
regelbasiert – dabei ging das verloren. Dieser Schritt bringt den bewährten KI-Schritt zurück, NACH dem Einarbeiten:

1. Je Untersuchung (Abschnitt) mit diktierter Pathologie: Titel, nummerierte Befund-Sätze (Art: Normalsatz / diktierte
   Diagnose / diktiert / fest), Ergebnis, diktierte Sätze und die Ordi-Wortlaute der Region (Satz-Bibliothek) → EIN
   maskierter Claude-Aufruf (gleicher Anbieter/Weg wie der klassische Weg: llm_anbieter.Weiche bzw. im Browser
   versucheAnthropic; zweiter Versuch, sonst ohne KI + Hinweisleiste). Fester Anfang (Regeln aus radiology_prompt.txt der
   Fassung) geht ohne Patientendaten und gecacht hinaus.
2. Antwort = JSON mit Satznummern (ersetzen / streichen / ergänzen). Damit bleibt der Rest wörtlich unverändert.
3. Deterministische Prüfung (sonst verworfen + Hinweis): nur Normalsätze bzw. die diktierte Diagnose im Befundtext werden
   ersetzt, diktierte Beschreibungen und feste Texte (IB Lab, Senf, Vorbefund) nie; Grad nie schärfer/anders als diktiert;
   Seite und Zahlen nur, wenn belegt; kein neuer Befund (Fraktur, Erguss, Verkalkung …), der nicht diktiert ist; Ergebnis,
   Titel und Abschnitte (Gerüst) unverändert.

Rein (ohne Netz): Der Aufrufer reicht die Antworten herein (antworten = {sha256(prompt): Text | {"ohne_ki": Grund}});
fehlende Antworten kommen als „prompts“ zurück (EXE: nb_sitzung ruft die Weiche; Übung: Browser ruft Claude, wie bei
/api/befund) → EXE ≡ Übung von selbst. Tests: tests/offline/test_diagnose_beschreibung.py.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys

import befund_regeln as br
import normalgeruest as ng

try:
    import satz_bibliothek as sb
except ImportError:                    # pragma: no cover
    sb = None

ANFANG = "Du beschreibst diktierte Diagnosen im Befundtext einer österreichischen Röntgenordination"
MARKE = "\n<abschnitt>\n"              # bis hier: fester Anfang (Cache, keine Patientendaten)
SYSTEM = "Du bist ein radiologischer Schreibassistent. Antworte nur mit JSON."
HINWEIS_OK = "Beschreibung aus der Diagnose ergänzt (KI, farbig) – bitte prüfen"
HINWEIS_OHNE_KI = "KI nicht verfügbar – Beschreibung zur Diagnose nicht ergänzt, bitte selbst beschreiben"
HINWEIS_VERWORFEN = "Beschreibung zur Diagnose nicht automatisch ergänzt ({grund}) – bitte prüfen"
MAX_NEU = 400

_HIER = os.path.dirname(os.path.abspath(__file__))
_KOPF = {}

# Regel-Blöcke des klassischen Prompts, die die Beschreibung steuern (gleicher Wortlaut wie der Okt/Nov-Weg)
_BLOECKE = (("## KONFLIKT-REGELN", "## ERGEBNIS-REGELN"), ("## GRUNDREGELN DR. RIEGLER", "## VERBOTENE MUSTER"))

_FUSS = ("Fuß (Georg, RH59): bei Arthrodese oder Fehlstellung entfallen „Stellung“ im Form-Satz und „bei ordnungsgemäßen "
         "Gelenkwinkeln“ („Das Fußgewölbe ist regulär ausgebildet.“).")
# kaiscribe-fuss-gelenkwinkel-n1 (Georg 27.12.2026 15:35): nur bei ihm, der Auftrag der anderen bleibt Zeichen für Zeichen gleich
_FUSS_WINKEL_BLEIBT = ("Fuß (Georg, 27.12.2026): bei Arthrodese oder Osteosynthesematerial entfällt nur „Stellung“ im Form-Satz, der "
                       "Gewölbesatz „… bei ordnungsgemäßen Gelenkwinkeln.“ bleibt vollständig; bei Fehlstellung oder Luxation "
                       "entfällt beides („Das Fußgewölbe ist regulär ausgebildet.“).")
AUFTRAG = ANFANG + """ (Dr. Riegler). Der Arzt diktiert nur Diagnosen bzw. Befundsätze; \
KaiScribe hat sie schon in den Befund eingearbeitet (Titel, Normaltext der Vorlage, Ergebnis). Deine EINZIGE Aufgabe: \
Wo eine diktierte Diagnose im Befundtext nur als Diagnose-Name steht oder ein Normalsatz der Vorlage ihr widerspricht, \
schreibst du die Beschreibung (Morphologie) im Wortlaut der Ordination – genau so wie der klassische KaiScribe-Weg \
(Regeln unten, K&L-TABELLE, Ordi-Wortlaute aus <ordi_wortlaute>).

## AUFTRAG (STRIKT)
- Du bekommst EINE Untersuchung: Titel, nummerierte Befund-Sätze mit Art, das Ergebnis und die diktierten Sätze.
  Arten: NORMAL = Normalsatz der Vorlage (darf ersetzt, eingeschränkt oder gestrichen werden, wenn er der Diagnose \
widerspricht); DIAGNOSE = diktierter Diagnose-Name im Befundtext (wird durch die Beschreibung ersetzt – Diagnose-Namen \
gehören ins Ergebnis, nicht in den Befundtext); DIKTIERT = diktierte Beschreibung (NIE ändern); BESCHRIEBEN = Standardsatz der K&L-TABELLE, den KaiScribe zur \
diktierten Arthrose schon eingesetzt hat (NIE ändern, nichts doppelt dazu – nur widersprechende Normalsätze streichen \
bzw. einschränken); FEST = fester Text (IB Lab, Senf, Vorbefund – NIE ändern).
- Ersetze den widersprechenden Normalsatz bzw. den Diagnose-Satz durch die Beschreibung an DERSELBEN Stelle (siehe \
KONFLIKT-REGELN: welche Normalsätze bei welcher Diagnose wegfallen bzw. eingeschränkt werden). Steht der Diagnose-Satz \
schon an der richtigen Stelle, ersetze ihn; zusätzlich widersprechende Normalsätze streichst oder schränkst du ein.
- Grad und Seite EXAKT laut Diktat, nie schärfer, nie schwächer. Arthrose mit Grad-Adjektiv → Deskriptor der K&L-TABELLE \
(gering = Grad 2, mäßig = Grad 3, hochgradig = Grad 4, beginnend = Grad 1). Wirbelsäule: feste Deskriptoren der \
KONFLIKT-REGELN, kein K&L.
- Nichts erfinden: keine Messwerte, keine Seite, keine Lokalisation, keinen weiteren Befund, der nicht diktiert ist. \
Nimm den Wortlaut aus der K&L-TABELLE bzw. den <ordi_wortlaute> (Platzhalter <Grad>/<Seite>/<Wert> nur mit Diktiertem \
füllen; ohne diktierten Wert den Satz ohne Wert bzw. ohne diesen Teil). Gibt es keinen passenden Wortlaut, EIN kurzer \
Beschreibungssatz im Ordi-Stil nur aus dem Diktat.
- Beschreibt das Diktat die Diagnose schon selbst (DIKTIERT-Satz), gewinnt die eigene Beschreibung: nichts doppelt \
schreiben, den DIKTIERT-Satz NICHT umformulieren (auch nicht in den Tabellen-Wortlaut), höchstens widersprechende \
Normalsätze streichen bzw. einschränken.
- Das Ergebnis änderst du NIE. Titel nie. Alle anderen Sätze bleiben wörtlich.
- Diagnose-Namen (…arthrose, Osteochondrose, Spondylose …) schreibst du NIE in den Befundtext – nur Deskriptoren \
(Ausnahme: der Ordi-Wortlaut aus <ordi_wortlaute> nennt ihn ausdrücklich, z. B. „SI-Gelenksarthrose“).
- Zustand nach Arthrodese/Versteifung, Endoprothese, Osteosynthese: widersprechende Normalsätze über Stellung, \
Gelenkwinkel bzw. normal weite Gelenkflächen des betroffenen Gelenks einschränken („Im Übrigen …“) oder streichen; \
die Beschreibung nennt nur Diktiertes (kein „knöchern durchbaut“, kein Material, wenn nicht diktiert). Fuß \
(Georg, RH59): bei Arthrodese oder Fehlstellung entfallen „Stellung“ im Form-Satz und „bei ordnungsgemäßen \
Gelenkwinkeln“ („Das Fußgewölbe ist regulär ausgebildet.“).
- Keine Diagnose ohne Pathologie (z. B. „Rest unauffällig“, Normalbefund) → keine Änderung.

## ANTWORT (NUR JSON, ohne Erklärung)
{"ersetzen": [{"nr": <Satznummer>, "neu": "<neuer Satz bzw. Sätze; leer = Satz streichen>"}],
 "ergaenzen": [{"nach": <Satznummer>, "neu": "<neuer Satz>"}]}
Leere Listen, wenn nichts zu tun ist.

"""


def schluessel(prompt):
    """= tools/uebung/befund_kette.schluessel (Antworten je Prompt)."""
    return hashlib.sha256(prompt.encode("utf-8")).hexdigest()


# ───────────────────────────── Bestätigte Wortlaute (kaiscribe-wortlaut-training-n1) ─────────────────────────────
# Georg 20.12.2026: „ein kleines Übungsprogramm, wo man unsere Wortlautliste mittels Diktat übt, damit du dir diese merken
# kannst“. Im Reiter „Wortlautliste“ der Übung bestätigte Zeilen (Diktat → Beschreibung + Ergebnis der Kette) landen über
# tools/wortlaut/training.py regeln in georg_wortlaute.json (Repo-Wurzel, EXE-Bündel, Übungs-Fassung). Kommt derselbe
# Abschnitt mit demselben Diktat wieder (gleiche Untersuchung, gleiche Sätze), gilt die bestätigte Antwort – OHNE KI,
# geprüft wie jede KI-Antwort (pruefen). Andere Grade/Formulierungen: die Wortlaute stehen der KI als Ordi-Wortlaute zur
# Verfügung. Datei fehlt/leer → KaiScribe wie vorher. Rücknahme: "aktiv": false.
GEORG_DATEI = "georg_wortlaute.json"
HINWEIS_GEORG = "Beschreibung nach bestätigtem Wortlaut (Wortlaut-Training)"
_GEORG = {}


def abschnitt_schluessel(prompt):
    """Schlüssel eines Beschreibungs-Prompts NUR aus <abschnitt> (Titel, Sätze mit Art, Ergebnis) + <diktierte_saetze> –
    unabhängig vom festen Kopf und den Ordi-Wortlauten (die sich mit jeder neuen Regel ändern). "" = kein solcher Prompt."""
    t = prompt or ""
    a, e = t.find("<abschnitt>"), t.find("</abschnitt>")
    d1, d2 = t.find("<diktierte_saetze>"), t.find("</diktierte_saetze>")
    if a < 0 or e < a or d1 < 0 or d2 < d1:
        return ""
    return hashlib.sha256((t[a:e] + "\n" + t[d1:d2]).encode("utf-8")).hexdigest()


def _georg_datei():
    p = os.environ.get("KAISCRIBE_GEORG_WORTLAUTE")
    if p:
        return p
    for d in (_HIER, os.path.dirname(_HIER), getattr(sys, "_MEIPASS", "")):
        q = os.path.join(d, GEORG_DATEI) if d else ""
        if q and os.path.isfile(q):
            return q
    return ""


def georg_eintraege():
    """Aktive bestätigte Wortlaute (einmal je Dateistand geladen; fehlt die Datei → [])."""
    p = _georg_datei()
    try:
        stand = (p, os.path.getmtime(p)) if p else ("", 0)
    except OSError:
        stand = (p, 0)
    if _GEORG.get("stand") != stand:
        ee = []
        if p:
            try:
                with open(p, encoding="utf-8") as f:
                    ee = [e for e in (json.load(f).get("eintraege") or []) if isinstance(e, dict) and e.get("aktiv", True)]
            except (OSError, ValueError, AttributeError):
                ee = []
        idx = {}
        for e in ee:
            for x in e.get("abschnitte") or []:
                if isinstance(x, dict) and x.get("schluessel") and isinstance(x.get("antwort"), str):
                    idx.setdefault(str(x["schluessel"]), x["antwort"])
        _GEORG.clear()
        _GEORG.update(stand=stand, eintraege=ee, index=idx)
    return _GEORG["eintraege"]


def georg_an(kuerzel):
    """Bestätigte Wortlaute für dieses Kürzel? (kaiscribe-wortlaut-antippen-n1: Schalter wortlaut_antippen, rg; kp aus.
    Ohne Kürzel – alte Aufrufer/Tests – wie bisher.)"""
    return kuerzel is None or ng.wortlaut_an(kuerzel)


def _winkel_bleibt(kuerzel):
    import nur_befund as nb  # noqa: PLC0415
    return nb.fuss_gelenkwinkel_an(kuerzel)


def georg_antwort(prompt):
    """Bestätigte Antwort für genau diesen Abschnitt + dieses Diktat, sonst None."""
    georg_eintraege()
    k = abschnitt_schluessel(prompt)
    return _GEORG.get("index", {}).get(k) if k else None


def _prompt_datei():
    for d in (_HIER, os.path.dirname(_HIER), getattr(sys, "_MEIPASS", "")):
        p = os.path.join(d, "radiology_prompt.txt") if d else ""
        if p and os.path.isfile(p):
            return p
    return ""


def regeln_aus_prompt(roh):
    """Die Beschreibungs-Regeln des klassischen Prompts (KONFLIKT-REGELN + ARTHROSE/K&L, GRUNDREGELN + SCHREIBKONVENTIONEN)."""
    t = (roh or "").replace("\r\n", "\n")
    out = []
    for von, bis in _BLOECKE:
        a = t.find(von)
        if a < 0:
            continue
        e = t.find(bis, a)
        out.append(t[a:e if e > a else len(t)].strip())
    return "\n\n".join(out)


def kopf(roh=None):
    """Fester Prompt-Anfang (ohne Patientendaten): Auftrag + Regeln der Fassung. Endet direkt vor MARKE."""
    if roh is None:
        if "kopf" not in _KOPF:
            p = _prompt_datei()
            r = ""
            if p:
                with open(p, encoding="utf-8") as f:
                    r = f.read()
            _KOPF["kopf"] = AUFTRAG + "## REGELN DES KLASSISCHEN KAISCRIBE-WEGS\n" + regeln_aus_prompt(r) + "\n"
        return _KOPF["kopf"]
    return AUFTRAG + "## REGELN DES KLASSISCHEN KAISCRIBE-WEGS\n" + regeln_aus_prompt(roh) + "\n"


# ───────────────────────────── Abschnitte + Sätze ─────────────────────────────
_NUM = re.compile(r"^\s*\d+\.\s+")


def _n(s):
    return br.vorlage_normalisieren(_NUM.sub("", s or "")).strip()


_SEITE_RE = re.compile(r"\b(rechts|links|beidseits|beiderseits|re\.|li\.|bds\.|rechte[nrms]?|linke[nrms]?|"
                       r"rechtsseitig\w*|linksseitig\w*|rechtskonvex\w*|linkskonvex\w*)", re.I)


def _ohne_seite(s):
    return _n(_SEITE_RE.sub(" ", s or ""))


def _ist_titel(z):
    s = z.strip()
    return s.startswith("## ") and s[3:].strip().lower().rstrip(":") not in ("befund", "ergebnis")


def _abschnitte(intern):
    """intern → [(start_zeile, ende_zeile, titel)] (Zeilen-Indizes, ende exklusiv)."""
    zeilen = (intern or "").split("\n")
    starts = [i for i, z in enumerate(zeilen) if _ist_titel(z)]
    if not starts:
        return [(0, len(zeilen), "")]
    out = []
    if any(z.strip() for z in zeilen[:starts[0]]):
        out.append((0, starts[0], ""))
    for k, a in enumerate(starts):
        e = starts[k + 1] if k + 1 < len(starts) else len(zeilen)
        out.append((a, e, zeilen[a].strip()[3:].strip()))
    return out


def _saetze_abschnitt(zeilen, a, e, normal, diktiert_n):
    """→ (befund_saetze [{nr, zeile, a, e, text, art}], ergebnis_zeilen [text])."""
    bef, erg, sek = [], [], None
    erg_n = set()
    for i in range(a, e):
        z = zeilen[i]
        s = z.strip().lower().rstrip(":")
        if s == "## befund":
            sek = "b"
            continue
        if s == "## ergebnis":
            sek = "e"
            continue
        if not z.strip() or z.strip().startswith("## ") or z.strip().startswith("⚠"):
            continue
        if sek == "e":
            erg.append(_NUM.sub("", z).strip())
            erg_n.add(_ohne_seite(z))
    sek = None
    for i in range(a, e):
        z = zeilen[i]
        s = z.strip().lower().rstrip(":")
        if s == "## befund":
            sek = "b"
            continue
        if s == "## ergebnis":
            sek = "e"
            continue
        if sek != "b" or not z.strip() or z.strip().startswith("## ") or z.strip().startswith("⚠"):
            continue
        for sa, se in br.saetze_mit_lage(z):
            t = z[sa:se]
            lead = len(t) - len(t.lstrip())
            t = t.strip()
            if not t:
                continue
            n = _n(t)
            if any(n and d and (n == d or (len(d) > 12 and d in n)) for d in diktiert_n):
                art = "DIAGNOSE" if _im_ergebnis(t, erg_n) else "DIKTIERT"
                if art == "DIAGNOSE" and ng._uebungstexte_an() and _wie_gesagt(t):
                    art = "DIKTIERT"                       # senf-ansage-prueffaelle-n1: ohne bestätigten Satz keine erfundene Beschreibung
                if art == "DIAGNOSE" and hasattr(ng, "ws_wortlaut_satz") and ng.ws_wortlaut_satz(t):
                    art = "BESCHRIEBEN"     # kaiscribe-rh76-n2 (RH8): Wirbelsäulen-Diagnose mit Höhe = Ordi-Wortlaut
            elif n in normal:
                art = "NORMAL"
            elif _kl_satz(t):
                art = "BESCHRIEBEN"
            else:
                art = "FEST"
            bef.append({"nr": len(bef) + 1, "zeile": i, "a": sa + lead, "e": se, "text": t, "art": art})
    return bef, erg


def _wie_gesagt(t):
    import befund_texte as bt    # noqa: PLC0415
    return bt.wie_gesagt(t)


def _im_ergebnis(t, erg_n):
    """Befundsatz steht (ohne Seite) im Ergebnis – auch zerlegt in mehrere Punkte (kaiscribe-ergebnis-aufzaehlung-n1:
    „A, b, c.“ im Befund = Punkte „A.“ „B.“ „C.“ im Ergebnis)."""
    if _ohne_seite(t) in erg_n:
        return True
    teile = ng.ergebnis_einheiten(t) if hasattr(ng, "ergebnis_einheiten") else [t]
    return len(teile) > 1 and all(_ohne_seite(x) in erg_n for x in teile)


def _kl_satz(s):
    """Standardsatz der K&L-TABELLE (auch mit Seite/Kompartiment davor) – schon die Beschreibung der Arthrose."""
    sl = (s or "").lower()
    return any(v.rstrip(".").lower()[1:] in sl for g, v in br.KL_TABELLE.items() if g)


def _diktat_im_abschnitt(zeilen, a, e, diktiert):
    """Diktierte Sätze, die in diesem Abschnitt stehen (auch mit Seite/K&L-Klammer, die die festen Regeln ergänzt haben)."""
    roh = " ".join(zeilen[a:e])
    text_n = _n(roh)
    text_o = _ohne_seite(re.sub(r"\s*\(Arthrose Grad [^)]*\)", "", roh))
    return [d for d in diktiert if _n(d) and (_n(d) in text_n or (_ohne_seite(d) and _ohne_seite(d) in text_o))]


def _patho(s):
    return ng.ergebnisrelevant(s) and not ng._nur_normal(s)


def _ordi_wortlaute(titel, max_n=60, georg=True):
    if sb is None:
        return []
    try:
        reg = sb.region_von(titel)
        aus = set(sb.aus_nummern() or ())
    except Exception:            # noqa: BLE001 – ohne Bibliothek wie vorher
        return []
    out = []
    import befund_texte as bt    # noqa: PLC0415 – „Alle Befunde“ (nur Übung): bestätigte Texte zuerst, ältere derselben Diagnose weg
    neu = bt.wortlaute(titel) if georg else {}
    out += list(dict.fromkeys(neu.values()))[:max_n]
    alt = lambda e: bool(neu) and bt.diagnose_kern(e.get("befund")) in neu  # noqa: E731
    for e in (georg_eintraege() if georg else []):   # wortlaut-training-n1: bestätigte Wortlaute der Region zuerst
        if reg and e.get("region") == reg and str(e.get("beschreibung") or "").strip() and not alt(e):
            erg = str(e.get("ergebnis") or "").strip()
            out.append(f"- {e.get('befund')} (bestätigt, Diktat „{e.get('diktat')}“): Befundtext „{e['beschreibung'].strip()}“"
                       + (f" · Ergebnis „{erg}“" if erg else ""))
    for e in (sb.daten().get("eintraege") or []):
        if not e.get("aktiv", True) or e.get("nr") in aus or e.get("art") not in ("patho", "neben"):
            continue
        if reg and e.get("region") != reg:
            continue
        if not reg:
            continue
        b = str(e.get("beschreibung") or "").strip()
        if not b or alt(e):
            continue
        erg = str(e.get("ergebnis") or "").strip()
        out.append(f"- {e.get('befund')}: Befundtext „{b}“" + (f" · Ergebnis „{erg}“" if erg else ""))
        if len(out) >= max_n:
            break
    return out


def prompt_bauen(titel, saetze, ergebnis, diktat, roh=None, georg=True, winkel_bleibt=False):
    k = kopf(roh).rstrip("\n")
    z = [k.replace(_FUSS, _FUSS_WINKEL_BLEIBT) if winkel_bleibt else k, "<abschnitt>", f"Titel: {titel or '(ohne Titel)'}", "Befund-Sätze:"]
    for s in saetze:
        z.append(f"[{s['nr']}] ({s['art']}) {s['text']}")
    z.append("Ergebnis:")
    z += [f"- {x}" for x in ergebnis] or ["- (leer)"]
    z.append("</abschnitt>")
    w = _ordi_wortlaute(titel, georg=georg)
    if w:
        z += ["<ordi_wortlaute>"] + w + ["</ordi_wortlaute>"]
    z += ["<diktierte_saetze>"] + list(diktat) + ["</diktierte_saetze>"]
    return "\n".join(z) + "\n"


# ───────────────────────────── Antwort lesen + prüfen ─────────────────────────────
def antwort_lesen(text):
    t = (text or "").strip()
    t = re.sub(r"^```[a-zA-Z]*\s*\n?", "", t)
    t = re.sub(r"\n?```\s*$", "", t).strip()
    i, j = t.find("{"), t.rfind("}")
    if i < 0 or j < i:
        return None
    try:
        d = json.loads(t[i:j + 1])
    except ValueError:
        return None
    if not isinstance(d, dict):
        return None
    out = {"ersetzen": [], "ergaenzen": []}
    for x in d.get("ersetzen") or []:
        if isinstance(x, dict) and isinstance(x.get("nr"), int) and isinstance(x.get("neu", ""), str):
            out["ersetzen"].append({"nr": x["nr"], "neu": " ".join(str(x.get("neu") or "").split())})
        else:
            return None
    for x in d.get("ergaenzen") or []:
        if isinstance(x, dict) and isinstance(x.get("nach"), int) and isinstance(x.get("neu"), str):
            out["ergaenzen"].append({"nach": x["nach"], "neu": " ".join(x["neu"].split())})
        else:
            return None
    return out


# Befunde, die die Beschreibung nie von selbst mitbringen darf: Stamm im neuen Text → muss im Diktat stehen (Auslöser)
_NEUER_BEFUND = (
    (r"fraktur|kontinuitätsunterbrech|fissur|frakturlini", r"fraktur|fissur|kontinuität|bruch"),
    (r"luxation|luxiert", r"luxation|luxiert"),
    (r"erguss|ergüsse", r"erguss|ergüsse"),
    (r"verkalk|\bkalk|kalzifi|calcarea|calcific", r"kalk|calcarea|calcific|kalzif"),
    (r"lyse|lytisch", r"lyse|lytisch"),
    (r"tumor|metasta|raumforderung|neoplas", r"tumor|metasta|raumforderung|neoplas"),
    (r"prothes|\btep\b|endoprothe", r"prothes|\btep\b|endoprothe"),
    (r"osteosynth|\bplatte|schraube|\bdraht|\bnagel|cerclage|metall", r"osteosynth|platte|schraube|draht|nagel|cerclage|metall"),
    (r"erosion|usur", r"erosi|usur|rheum|gicht"),
    (r"osteopen|osteopor|demineral|kalksalz|entkalk", r"osteopen|osteopor|demineral|kalksalz|entkalk"),
    (r"listhes|ventralversatz|dorsalversatz|wirbelgleiten", r"listhes|gleit|versatz"),
    (r"skolio|seitausbieg|konvex", r"skolio|seitausbieg|konvex|flachprofil"),
    (r"gelenkkörper|gelenkmaus", r"gelenkkörper|gelenkmaus|corpus liberum"),
    (r"arthrodes|ankylos|versteif|fusion", r"arthrodes|ankylos|versteif|fusion|blockwirbel"),
    (r"infiltrat|pneumoni|atelektas|stauung|pleuraerguss", r"infiltrat|pneumoni|atelektas|stauung|pleura"),
    (r"zyst", r"zyst|hochgradig|ausgeprägt|fortgeschritten|schwer|grad\s*(iv|4)"),
    (r"nekros", r"nekros"),
    (r"hämatom|blutung", r"hämatom|blutung"),
    (r"ruptur|riss", r"ruptur|riss"),
    (r"stenos", r"stenos"),
    (r"thromb", r"thromb"),
    (r"diskopath|discopath", r"diskopath|discopath"),
    (r"überbrück|durchbau|konsolidier|knöchern\w* (?:durchbau|überbrück|konsolid|fusion|verschmolz)",
     r"überbrück|durchbau|konsolidier|knöchern"),
    (r"verdacht|fraglich|\bdd\b|differentialdiagnos", r"verdacht|fraglich|\bdd\b|differentialdiagnos|vereinbar|möglich"),
)
_DIAGNOSE_NAME = re.compile(r"\b\w*(?:arthrose|chondrose|spondylose|spondylarthrose)\b")


def _bib_passend(titel, dikt_l):
    """Ordi-Wortlaute (Befundtext) der Region, deren Befund-Name im Diktat steht – was dort fest zur Diagnose gehört
    (z. B. „Osteochondrose und Discopathie“), gilt als belegt."""
    if sb is None:
        return ""
    try:
        reg = sb.region_von(titel)
        eintraege = sb.daten().get("eintraege") or []
    except Exception:            # noqa: BLE001
        return ""
    out = []
    for e in eintraege:
        if reg and e.get("region") != reg:
            continue
        name = str(e.get("befund") or "").lower()
        if any(len(w) > 5 and w[:8] in dikt_l for w in re.findall(r"[\wäöüß]+", name)):
            out.append(str(e.get("beschreibung") or "").lower())
    return " ".join(out)


def _bib_namen():
    """Diagnose-Namen, die laut Ordi-Wortlaut (Satz-Bibliothek, Befundtext) im Befundtext stehen dürfen."""
    if "bib" not in _KOPF:
        out = set()
        try:
            for e in (sb.daten().get("eintraege") or []) if sb is not None else []:
                out |= set(_DIAGNOSE_NAME.findall(str(e.get("beschreibung") or "").lower()))
        except Exception:        # noqa: BLE001
            pass
        _KOPF["bib"] = out
    return _KOPF["bib"]


_ZAHL = re.compile(r"\d+(?:[.,]\d+)?")


def _stufen(text):
    try:
        import nur_befund as nb  # noqa: PLC0415 – Grad-Tabelle aus nur_befund_regeln.json (eine Stelle)
    except ImportError:          # pragma: no cover
        return set()
    return {g[2] for g in nb.grade_in(text)}


def _seiten(text):
    out = set()
    for m in _SEITE_RE.finditer(text or ""):
        w = m.group(1).lower()
        out.add("rechts" if w.startswith("re") else "links" if w.startswith("li") else "beidseits")
    return out


def grad_wie_diktiert(alt, neu):
    """kaiscribe-ursula-1812-rh23-rh30-text-n1 (Ursula 18.12., RH 23): die KI schrieb aus „Mittelgradige SI-Gelenksarthrose.“
    im Befund „Mäßiggradige SI-Gelenksarthrose.“, das Ergebnis blieb „Mittelgradige …“ (Wortlaut laut Diktat). Tauscht
    die Antwort nur das Grad-Wort gegen eines DERSELBEN Stufe vor demselben Hauptwort, gilt das diktierte Wort. Eine echte
    Beschreibung (K&L-Deskriptor „Mäßiggradige Gelenksspaltverschmälerung …“ zu „Mittelgradige Coxarthrose“) bleibt."""
    try:
        import nur_befund as nb  # noqa: PLC0415
    except ImportError:          # pragma: no cover
        return neu
    ga, gn = nb.grade_in(alt or ""), nb.grade_in(neu or "")
    if not ga or not gn:
        return neu
    out, verschub = neu, 0
    for a2, e2, st2 in gn:
        w_neu = neu[a2:e2]
        nach_neu = (re.match(r"\s+([\wÄÖÜäöüß-]+)", neu[e2:]) or [None, ""])[1]
        for a1, e1, st1 in ga:
            w_alt = alt[a1:e1]
            nach_alt = (re.match(r"\s+([\wÄÖÜäöüß-]+)", alt[e1:]) or [None, ""])[1]
            if st1 == st2 and w_alt.lower() != w_neu.lower() and nach_alt and nach_alt.lower() == nach_neu.lower():
                w = w_alt[:1].upper() + w_alt[1:] if w_neu[:1].isupper() else w_alt[:1].lower() + w_alt[1:]
                out = out[:a2 + verschub] + w + out[e2 + verschub:]
                verschub += len(w) - len(w_neu)
                break
    return out


def pruefen(antwort, saetze, ergebnis, diktat, titel):
    """Deterministische Prüfung einer gelesenen Antwort → (ok, grund). Grund = kurze Kategorie ohne Inhalt."""
    if antwort is None:
        return False, "Antwort unlesbar"
    nach_nr = {s["nr"]: s for s in saetze}
    dikt = " ".join(diktat)
    dikt_l = dikt.lower()
    st_ok = _stufen(dikt)
    seite_ok = _seiten(dikt) | _seiten(titel)
    nr_ersetzt = set()
    for x in antwort["ersetzen"]:
        s = nach_nr.get(x["nr"])
        if s is None:
            return False, "unbekannte Satznummer"
        if s["art"] not in ("NORMAL", "DIAGNOSE"):
            return False, "diktierter/fester Satz geändert"
        if x["nr"] in nr_ersetzt:
            return False, "Satz doppelt geändert"
        nr_ersetzt.add(x["nr"])
        if s["art"] == "DIAGNOSE" and not x["neu"] and not any(t["art"] == "DIKTIERT" for t in saetze):
            return False, "Diagnose gestrichen ohne Beschreibung"
    for x in antwort["ergaenzen"]:
        if x["nach"] not in nach_nr:
            return False, "unbekannte Satznummer"
        if not x["neu"]:
            return False, "leere Ergänzung"
    for x in antwort["ersetzen"] + antwort["ergaenzen"]:
        neu = x["neu"]
        if not neu:
            continue
        alt = nach_nr[x["nr"]]["text"] if "nr" in x else ""
        if len(neu) > MAX_NEU or "\n" in neu or "#" in neu or "⚠" in neu or "⟦" in neu or "<" in neu:
            return False, "Form"
        if not neu.rstrip().endswith((".", "!", "?")):
            return False, "Form"
        st = _stufen(neu) - _stufen(alt)
        if st and (not st_ok or not st <= st_ok):
            return False, "Grad nicht wie diktiert"
        sw = _seiten(neu) - _seiten(alt)
        if sw and not sw <= seite_ok:
            return False, "Seite nicht belegt"
        quelle_zahlen = set(_ZAHL.findall(dikt)) | set(_ZAHL.findall(alt))
        if set(_ZAHL.findall(neu)) - quelle_zahlen:
            return False, "Zahl nicht belegt"
        nl, al = neu.lower(), alt.lower() + " " + _bib_passend(titel, dikt_l)
        for w in _DIAGNOSE_NAME.findall(dikt_l):      # Diagnose-Namen gehören ins Ergebnis, nicht in den Befundtext
            if w in nl and w not in _bib_namen() and not (w in al and nach_nr.get(x.get("nr"), {}).get("art") == "NORMAL"):
                return False, "Diagnose-Name im Befundtext"
        for muster, ausloeser in _NEUER_BEFUND:
            if re.search(muster, nl) and not re.search(muster, al) and not re.search(ausloeser, dikt_l):
                return False, "Befund nicht diktiert"
    return True, ""


def _anwenden_abschnitt(zeilen, saetze, antwort):
    """Änderungen in die Zeilen (Kopie) → (zeilen_neu, neue Sätze)."""
    zeilen = list(zeilen)
    neu_saetze = []
    ers = {x["nr"]: x["neu"] for x in antwort["ersetzen"]}
    erg = {}
    for x in antwort["ergaenzen"]:
        erg.setdefault(x["nach"], []).append(x["neu"])
    # n2-übung 17.12.2026 (Qualitäts-Gate ub:RH9): zwei Diagnosen (Halswirbelarthrose + unkovertebrale Arthrose) bekamen
    # denselben K&L-Satz → stand doppelt im Befund. Ein Satz, der im Abschnitt schon steht oder schon dazukam, kommt nicht
    # noch einmal (ersetzter Normalsatz fällt dann weg).
    def _k(x):
        return re.sub(r"\s+", " ", (x or "").strip().rstrip(".")).lower()
    da = {_k(s["text"]) for s in saetze if s["nr"] not in ers}
    for nr in sorted(ers):
        if ers[nr] and _k(ers[nr]) in da:
            ers[nr] = ""
        elif ers[nr]:
            da.add(_k(ers[nr]))
    for nr in sorted(erg):
        rest = []
        for x in erg[nr]:
            if x and _k(x) not in da:
                da.add(_k(x))
                rest.append(x)
        erg[nr] = rest
    je_zeile = {}
    for s in saetze:
        je_zeile.setdefault(s["zeile"], []).append(s)
    for zi, liste in je_zeile.items():
        z = zeilen[zi]
        for s in sorted(liste, key=lambda s: -s["a"]):
            t = ers.get(s["nr"], s["text"])
            dazu = erg.get(s["nr"], [])
            if dazu:
                t = " ".join(([t] if t else []) + dazu)
                neu_saetze += dazu
            if s["nr"] in ers and ers[s["nr"]]:
                neu_saetze.append(ers[s["nr"]])
            z = z[:s["a"]] + t + z[s["e"]:]
        z = re.sub(r"[ \t]{2,}", " ", z).strip() if z.strip() else ""
        zeilen[zi] = z
    return zeilen, [x for x in neu_saetze if x]


def _gerust(intern):
    """Titel + Ergebnis-Zeilen (dürfen sich nie ändern)."""
    zeilen = (intern or "").split("\n")
    titel = [z.strip() for z in zeilen if z.strip().startswith("## ")]
    erg, sek = [], None
    for z in zeilen:
        s = z.strip().lower().rstrip(":")
        if s == "## ergebnis":
            sek = "e"
        elif s == "## befund" or _ist_titel(z):
            sek = None
        elif sek == "e" and z.strip():
            erg.append(z.strip())
    return titel, erg


class Ergebnis:
    def __init__(self, intern):
        self.intern = intern
        self.prompts = []         # [{id, prompt}] fehlende Antworten
        self.neu = []             # neue Beschreibungssätze (farbig markieren)
        self.hinweise = []
        self.beschreibungen = []  # [{titel, diktat, alt, neu}] → Tagesliste an Georg (Wortlaut → Tabelle)
        self.verworfen = []       # [Grund]


def schritt(intern, diktiert, normal, antworten=None, roh=None, kuerzel=None):
    """intern (nach dem Einarbeiten) + diktierte Sätze + Menge der normalisierten Normalsätze → Ergebnis.
    antworten: {schluessel(prompt): Antworttext | {"ohne_ki": Grund}}."""
    antworten = antworten or {}
    res = Ergebnis(intern)
    diktiert = [d.strip() for d in diktiert or [] if (d or "").strip()]
    if not diktiert or not (intern or "").strip():
        return res
    diktiert_n = [_n(d) for d in diktiert]
    zeilen = intern.split("\n")
    ohne_ki = verworfen = False
    je = {}                               # RH43: Titel → Hinweis (je Abschnitt höchstens EINE Zeile)
    georg = set()                         # wortlaut-training-n1: Abschnitte mit bestätigtem Wortlaut (ohne KI)
    for a, e, titel in _abschnitte(intern):
        dikt = _diktat_im_abschnitt(zeilen, a, e, diktiert)
        if not dikt or not any(_patho(d) for d in dikt):
            continue
        saetze, ergebnis = _saetze_abschnitt(zeilen, a, e, normal, diktiert_n)
        if not saetze or not any(s["art"] in ("NORMAL", "DIAGNOSE") for s in saetze):
            continue
        if not any(s["art"] == "DIAGNOSE" for s in saetze) and not any(_patho(x) for x in ergebnis):
            continue
        p = prompt_bauen(titel, saetze, ergebnis, dikt, roh, georg=georg_an(kuerzel), winkel_bleibt=bool(kuerzel) and _winkel_bleibt(kuerzel))
        k = schluessel(p)
        if k not in antworten:
            g = georg_antwort(p) if georg_an(kuerzel) else None   # wortlaut-training-n1: bestätigter Wortlaut für genau diesen Abschnitt → ohne KI
            if g is None:
                res.prompts.append({"id": k, "prompt": p})
                continue
            antworten = dict(antworten)
            antworten[k] = g
            georg.add(titel)
        a_roh = antworten[k]
        if isinstance(a_roh, dict):
            ohne_ki = True
            je[titel] = HINWEIS_OHNE_KI
            continue
        ant = antwort_lesen(str(a_roh))
        if ant is not None:              # diktierte/feste Sätze bleiben immer (eigene Beschreibung gewinnt): solche
            arten = {s["nr"]: s["art"] for s in saetze}   # Änderungswünsche fallen still weg, der Rest wird geprüft
            ant["ersetzen"] = [x for x in ant["ersetzen"] if arten.get(x["nr"]) in ("NORMAL", "DIAGNOSE", None)]
        ok, grund = pruefen(ant, saetze, ergebnis, dikt, titel)
        if not ok:
            res.verworfen.append(grund)
            verworfen = grund
            je[titel] = HINWEIS_VERWORFEN.format(grund=grund)
            continue
        if not ant["ersetzen"] and not ant["ergaenzen"]:
            continue
        _txt = {s["nr"]: s["text"] for s in saetze}
        for x in ant["ersetzen"]:            # RH 23 (Ursula 18.12.): Grad-Wort wie diktiert, nie ein Synonym derselben Stufe
            if x.get("neu"):
                x["neu"] = grad_wie_diktiert(_txt.get(x["nr"], ""), x["neu"])
        neu_zeilen, neu = _anwenden_abschnitt(zeilen, saetze, ant)
        kand = "\n".join(neu_zeilen)
        if _gerust(kand) != _gerust("\n".join(zeilen)):
            res.verworfen.append("Gerüst geändert")
            verworfen = "Gerüst geändert"
            je[titel] = HINWEIS_VERWORFEN.format(grund="Gerüst geändert")
            continue
        zeilen = neu_zeilen
        res.neu += neu
        je[titel] = HINWEIS_GEORG if titel in georg else HINWEIS_OK
        alt = [s["text"] for s in saetze if s["nr"] in {x["nr"] for x in ant["ersetzen"]}]
        res.beschreibungen.append({"titel": titel, "diktat": " ".join(dikt), "alt": " ".join(alt),
                                   "neu": " ".join(neu)})
    # leere Zeilen, die durch Streichen entstanden sind, entfernen (nur Inhaltszeilen; Absatz-Leerzeilen bleiben)
    alt_zeilen = intern.split("\n")
    if len(alt_zeilen) == len(zeilen):
        zeilen = [z for z, v in zip(zeilen, alt_zeilen) if z or not v.strip()]
    res.intern = "\n".join(zeilen)
    if len(_abschnitte(intern)) >= 2 and je:
        # kaiscribe-rh43-ergebnis-je-untersuchung-n1 (Georg 18.12.2026, RH43): bei mehreren Untersuchungen standen
        # „… ergänzt (KI)“ und „… nicht automatisch ergänzt“ ohne Bezug nebeneinander (widersprüchlich) – jetzt je
        # Abschnitt höchstens EINE Zeile mit dem Titel davor
        res.hinweise = [f"{t}: {h}" if t else h for t, h in je.items()]
        return res
    if res.neu:
        res.hinweise.append(HINWEIS_GEORG if je and all(h == HINWEIS_GEORG for h in je.values()) else HINWEIS_OK)
    if ohne_ki:
        res.hinweise.append(HINWEIS_OHNE_KI)
    if verworfen:
        res.hinweise.append(HINWEIS_VERWORFEN.format(grund=verworfen))
    return res


# ───────────────────────────── Fähigkeiten-Parität (feste Regeln des klassischen Wegs) ─────────────────────────────
def grundregeln_nb(intern, diktat, templates=None, normal=(), winkel_bleibt=False):
    """br.grundregeln (klassischer Weg nach der KI: K&L-Klammer im Ergebnis + K&L-Standardsatz im Befund je Diagnose,
    Schulter-Reihenfolge, Verlauf zuerst, HIPPO ≥ 10 mm, Nerv unauffällig …) auf den Nur-Befund-Stand. Titel bleiben
    (Gerüst), Ergebnis-Nummern macht der Aufrufer (br.ergebnis_nummerieren). Fehler → Stand unverändert."""
    if not (diktat or "").strip() or not (intern or "").strip():
        return intern
    try:
        neu, _aend = br.fuss_winkel_streichen(intern, diktat, winkel_bleibt)      # Georg 15.12.2026: Fuß-Winkel → Stellung/Gewölbe weg
        neu, _aend = br.grundregeln(neu, diktat, templates, ws_kurz=False)
    except Exception:                     # noqa: BLE001 – feste Regeln dürfen den Befund nie kaputt machen
        return intern
    alt_t = [z.strip() for z in intern.split("\n") if _ist_titel(z)]
    neu_t = [z.strip() for z in neu.split("\n") if _ist_titel(z)]
    if alt_t != neu_t:                    # Gerüst (Titel/Abschnitte) bleibt im Nur-Befund-Weg wie gerendert
        return intern
    return _kl_seite(_eigene_beschreibung_gewinnt(intern, neu, normal))


_EIGEN = re.compile(r"gelenks?spalt|osteophyt|sklerosi|randzack|randzuschärf|verschmäler|zystenbild|geröllzyst", re.I)
# kaiscribe-rh76-n1 (Übung RH76): „Erweiterung des skapholunären Gelenkspaltes …“ beschreibt eine Bandläsion, keine
# Arthrose – zählt nicht als eigene Arthrose-Beschreibung (sonst fiel die radiokarpale Arthrose-Beschreibung weg)
_NICHT_EIGEN = re.compile(r"erweiter|diastase|klaff|skapholun|scapholun|lunotriquetr|weite[nrs]?\b|\bweit\b", re.I)


def _eigen_satz(s):
    return bool(_EIGEN.search(s or "")) and not _NICHT_EIGEN.search(s or "")


def _eigene_beschreibung_gewinnt(alt, neu, normal=()):
    """Brief Punkt 5: „Diagnose + eigene Beschreibung diktiert (dann eigene gewinnt, nichts doppelt)“ – steht im Abschnitt
    ein diktierter Beschreibungssatz (Gelenkspalt, Osteophyten …, ohne Diagnose-Namen), bleibt sein Befundteil wie vorher
    (kein K&L-Standardsatz dazu); die K&L-Klammer im Ergebnis gilt trotzdem."""
    za, zn = alt.split("\n"), neu.split("\n")
    aa, an = _abschnitte(alt), _abschnitte(neu)
    if len(aa) != len(an):
        return neu
    out = []
    for (a1, e1, _t1), (a2, e2, _t2) in zip(aa, an):
        teil_alt, teil_neu = za[a1:e1], zn[a2:e2]
        bef_alt = _befund_zeilen(teil_alt)
        bef_neu = _befund_zeilen(teil_neu)
        if bef_alt is not None and bef_neu is not None and _eigen_beschrieben(teil_alt[bef_alt[0]:bef_alt[1]], normal):
            # nur den dazugekommenen K&L-Standardsatz wieder weg (übrige feste Regeln – Schreibweisen, Widersprüche –
            # bleiben), der Diagnose-Satz neben der eigenen Beschreibung fällt weg (steht im Ergebnis)
            alt_s = [s for z in teil_alt[bef_alt[0]:bef_alt[1]] for s in _saetze(z)]
            neu_s = {s for z in teil_neu[bef_neu[0]:bef_neu[1]] for s in _saetze(z)}
            # eigene Beschreibung, die der K&L-Standardsatz ersetzt hat → kommt an seine Stelle zurück
            fehlt = [s for s in alt_s if s not in neu_s and _eigen_satz(s) and "arthros" not in s.lower()
                     and _n(s) not in normal]
            bef = [_ohne_diagnose_satz(_ohne_neue_kl(z, set(alt_s), fehlt), normal)
                   for z in teil_neu[bef_neu[0]:bef_neu[1]]]
            teil_neu = teil_neu[:bef_neu[0]] + bef + teil_neu[bef_neu[1]:]
        out += teil_neu
    return "\n".join(out)


def _eigen_beschrieben(zeilen, normal):
    """Befundteil enthält einen eigenen (nicht aus der Vorlage stammenden) Beschreibungssatz zu Gelenkspalt/Osteophyten …"""
    for z in zeilen:
        for a, e in br.saetze_mit_lage(z):
            s = z[a:e].strip()
            if s and _eigen_satz(s) and "arthros" not in s.lower() and _n(s) not in normal:
                return True
    return False


def _saetze(z):
    return [z[a:e].strip() for a, e in br.saetze_mit_lage(z) if z[a:e].strip()]


def _ohne_neue_kl(z, vorher, fehlt):
    """Neue K&L-Standardsätze weg; an der ersten Stelle kommt die ersetzte eigene Beschreibung zurück (fehlt wird geleert)."""
    if not z.strip():
        return z
    out = []
    for s in _saetze(z):
        if _kl_satz(s) and s not in vorher:
            out += fehlt
            fehlt.clear()
            continue
        out.append(s)
    return " ".join(out)


def _ohne_diagnose_satz(z, normal):
    """Diagnose-Satz („Mäßige Gonarthrose.“) neben der eigenen Beschreibung aus dem Befundteil – er steht im Ergebnis."""
    teile = []
    for a, e in br.saetze_mit_lage(z):
        s = z[a:e].strip()
        if s and _DIAGNOSE_NAME.search(s.lower()) and _n(s) not in normal and len(s.split()) <= 6 \
                and not _EIGEN.search(s):
            continue
        teile.append(s)
    return " ".join(x for x in teile if x) if z.strip() else z


def _befund_zeilen(zeilen):
    """→ (start, ende) der Inhaltszeilen unter „## Befund“ (ende exklusiv) oder None."""
    a = next((i for i, z in enumerate(zeilen) if z.strip().lower().rstrip(":") == "## befund"), None)
    if a is None:
        return None
    e = next((i for i in range(a + 1, len(zeilen)) if zeilen[i].strip().startswith("## ")), len(zeilen))
    return a + 1, e


_KL_KLAMMER = " (Arthrose Grad "


def _kl_seite(intern):
    """K&L-Ergebnisformat „[Diagnose] [Seite] [Kompartiment] (Arthrose Grad X nach Kellgren & Lawrence).“ (kl-ergebnis):
    fehlt dem Ergebnis-Punkt die Seite und hat der Abschnittstitel genau eine Seite, kommt sie vor die Klammer."""
    zeilen = intern.split("\n")
    titel_seite, sek = "", None
    for i, z in enumerate(zeilen):
        s = z.strip()
        if _ist_titel(z):
            ts = _seiten(s[3:])
            titel_seite = next(iter(ts)) if len(ts) == 1 and ts != {"beidseits"} else ""
            sek = None
            continue
        if s.lower().rstrip(":") in ("## befund", "## ergebnis"):
            sek = s.lower()[3:4]
            continue
        if sek != "e" or not titel_seite or _KL_KLAMMER not in z:
            continue
        k = z.find(_KL_KLAMMER)
        kopf_ = z[:k]
        if _seiten(kopf_) or _seiten(z[k:]):
            continue
        m = re.search(r"\w*arthrose\b", kopf_, re.I)        # Seite direkt hinter die Diagnose, vor das Kompartiment
        if m and kopf_[m.end():].strip():
            zeilen[i] = kopf_[:m.end()] + " " + titel_seite + kopf_[m.end():].rstrip() + z[k:]
        else:
            zeilen[i] = kopf_.rstrip() + " " + titel_seite + z[k:]
    return "\n".join(zeilen)


def neue_saetze(alt, neu):
    """Sätze in neu, die in alt nicht standen (farbig wie „gekoppelt“)."""
    def saetze(t):
        out = []
        for z in (t or "").split("\n"):
            if z.strip().startswith("## "):
                continue
            out += [z[a:e].strip() for a, e in br.saetze_mit_lage(z) if z[a:e].strip()]
        return out
    vorher = set(saetze(alt))
    return [s for s in saetze(neu) if s not in vorher]

