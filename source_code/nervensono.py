"""KaiScribe Nervensonographie – Nervendiktat im ganzen System (kaiscribe-nervensono-n1, Georg Riegler 17.12.2026).

Georg 17.12.2026: „Du sollst die Möglichkeit eines Nervendiktates für das gesamte System bauen“ (Konzept §15).
Vorher: usnerv/hnus/usnervkoch öffneten mit dem Allgemein-Normaltext, jeder diktierte Nerv landete als Satz am Ende dieses
einen Abschnitts, das Ergebnis blieb „Unauffälliger Befund.“ – auch bei einer Blockade (Georgs Foto 16.12.).

Jetzt (reine Funktionen, ohne Tk/Modell – gemeinsam für Nur-Befund (EXE + Übung), klassischen Weg (pipeline.py) und Tests):
- leer_beim_oeffnen(): allgemeine Nervensono-Leistung (Vorlage sonografie_nerv_allgemein/sonografie_nerven) → beim Öffnen
  KEIN Text (keine Überschrift, kein Normaltext, kein Ergebnis). Blockade-Leistung (usnervbl) → Blockade-Gerüst wie bisher.
- planen(): Diktat → Abschnitte in Diktat-Reihenfolge. Ein Satz, dessen Kopf einen Nerv nennt („Nervus ulnaris rechts …“,
  „N. medianus links“, „Ulnaris rechts“, „Plexus brachialis“, Verhörer/Kurzformen) oder eine Nerven-Diagnose
  („Karpaltunnelsyndrom rechts“, „Sulcus-ulnaris-Syndrom“, „Tarsaltunnelsyndrom“ …), beginnt (bzw. wählt) den Abschnitt
  dieses Nervs und dieser Seite; die folgenden Sätze gehören dazu. „Blockade <Nerv> <Seite>, <Medikamente>“ = eigener
  Blockade-Abschnitt. Beidseits → je Seite ein eigener Abschnitt (Sätze mit nur einer Seite nur dort).
- Nerv mit eigener Vorlage → deren Titel + Normaltext; bekannter Nerv ohne eigene Vorlage (N. suralis, saphenus …) →
  Normaltext der Allgemein-Vorlage mit „Hochauflösende Sonographie des N. <Name>“; unbekannter Nerv → rote Prüfzeile
  „Nerv nicht erkannt – bitte prüfen“, das Diktat bleibt wörtlich, KEIN Normaltext (nie raten, nie erfinden).
- Ergebnis je Abschnitt nur aus dem Diktat: Befund (Pathologie/Diagnose) → Punkt; „unauffällig“ bzw. „Rest unauffällig“ →
  „Unauffälliger Befund am N. <Name> <Seite>.“ (Regel 53b); sonst kein Punkt + Prüfzeile. Blockade → „Ultraschall-gezielte
  Blockade des N. <Name> <Seite> mit <Medikamente laut Diktat> durchgeführt.“ (Regel 3ae), nie „Unauffälliger Befund“.
- Diagnose → Beschreibung (deterministisch, Wortlaut der Vorlage verneint): KTS → Normalsätze am Karpaltunnel weg, SUS →
  Normalsatz am Sulcus weg usw.; der diktierte Satz steht an ihrer Stelle. Grad/Seite nur laut Diktat.
- Für rg und kp gleich (kein Arzt-Sonderweg). Schalter AN (config.ini NERVENSONO = aus → alter Weg).
Tests: tests/offline/test_nervensono.py, Soll-Fälle NS-* (tests/regel_register/soll_faelle.json), Regel „nervensono-system“.
"""
from __future__ import annotations

import contextvars
import re
from dataclasses import dataclass, field
from typing import List, Optional

AN = True                                   # Schalter gesamt (config.ini NERVENSONO = aus → alter Weg)
# Arzt-Schalter (Georg 17.12.2026 Nachtrag 14:00: „jeder Teil hinter Schalter, rg an/kp aus“): config.ini NERVENSONO =
# rg (Standard) | rg, kp | alle | aus. Unbekanntes/leeres Kürzel (Tests, Übung ohne Arzt) = an (identische Logik für alle).
KUERZEL = {"rg"}


def einstellen(roh):
    """config.ini NERVENSONO → Schalter. None/leer = Standard (rg)."""
    global AN, KUERZEL
    t = str(roh or "").strip().strip("[]").strip().lower()
    if not t:
        AN, KUERZEL = True, {"rg"}
        return
    if t in ("aus", "nein", "0", "false", "off", "-"):
        AN, KUERZEL = False, set()
        return
    AN = True
    KUERZEL = {"*"} if t in ("alle", "*", "an", "ja") else {k for k in re.split(r"[,;\s]+", t) if k}


def an(kuerzel=None):
    """Nerven-Weg für diesen Arzt? None/"" = unbekannt → an (sofern nicht gesamt aus)."""
    if not AN:
        return False
    k = str(kuerzel or "").strip().lower()
    return not k or "*" in KUERZEL or k in KUERZEL

ALLGEMEIN = "sonografie_nerv_allgemein"
NERVEN_ALT = "sonografie_nerven"            # zweite Allgemein-Vorlage („Hochauflösende Nervensonographie“)
BLOCKADE = "ultraschall_gezielte_blockade"
# kaiscribe-nervensono-n1-vm (Georg 17.12.2026: „klare Zuordnungen in den Standarddiktaten“): usbot50/usbot100 und usinter
# bekommen den Standardtext der Praxis (CAS-Befunde 2026: „Es erfolgt nach mündlicher Aufklärung … eine Ultraschall-gezielte
# Injektion mit 50 IE Botulinumtoxin in den Musculus piriformis links. Kein Nachweis von Komplikationen.“) – Abschnitt wie die
# Blockade, Ergebnis „Ultraschall-gezielte Botulinumtoxin-Injektion des … durchgeführt.“, nie „Unauffälliger Befund“
BOTOX = "ultraschall_gezielte_botulinumtoxin_injektion"
INTERVENTION = "ultraschall_gezielte_intervention"
EINGRIFF_VORLAGE = {"blockade": BLOCKADE, "botox": BOTOX, "intervention": INTERVENTION}
EINGRIFF_VORLAGEN = set(EINGRIFF_VORLAGE.values())
ALLGEMEIN_VORLAGEN = {ALLGEMEIN, NERVEN_ALT}

# ── Nerven: (id, Name im Titel/Ergebnis, Vorlage, Muster) – Reihenfolge = Vorrang (cutaneus femoris vor femoralis) ──
# Muster tolerant gegen STT-Varianten (Lunaris, Ulnares, Medianos, Peronäus, Ischiatikus …) und Kurzformen ohne „Nervus“.
_N = r"(?:nervus|nervi|nerv|n\.|n)\s*"
NERVEN = [
    ("cfl", "N. cutaneus femoris lateralis", "sonografie_nerv_femoralis_cutaneus_lateralis",
     r"cutane?us\s+femoris(?:\s+lat\w*)?|femoris\s+cutane?us(?:\s+lat\w*)?|femoralis\s+cutane?us(?:\s+lat\w*)?|"
     r"cutane?us\s+femoralis(?:\s+lat\w*)?|cutane?us\s+lat\w*\s+femoris|meralgi\w*(?:\s+par\w*)?|\bnfcl\b|\bcfl\b"),
    ("plexus_brachialis", "Plexus brachialis", "sonografie_plexus_brachialis",
     r"plexus\s+brach\w*|armplexus|thoracic[\s-]+outlet(?:[\s-]+syndrom\w*)?|\btos\b"),
    ("plexus_cervicalis", "Plexus cervicalis", "sonografie_plexus_cervicalis",
     r"plexus\s+(?:cervi|zervi|zervik|cervik)\w*|halsplexus"),
    ("iliohypogastricus", "N. iliohypogastricus und N. ilioinguinalis", "sonografie_nervus_iliohypogastricus_ilioinguinalis",
     r"ilio\s?hypogastri\w*(?:\s+und\s+(?:nervus\s+|n\.\s*)?ilio\s?inguinal\w*)?|ilio\s?inguinal\w*"),
    ("medianus", "N. medianus", "sonografie_nerv_medianus",
     r"median(?:us|os|is|as|ius)\b|karpal\s?tunnel[\s-]*syndrom\w*|carpal\s?tunnel[\s-]*syndrom\w*|\bkts\b|\bcts\b|"
     r"pronator[\s-]*teres[\s-]*syndrom\w*"),
    ("ulnaris", "N. ulnaris", "sonografie_nerv_ulnaris",
     r"(?:u|l)?ulnar(?:is|es|us|ys)\b|lunaris|sulcus[\s-]+(?:nervi[\s-]+)?ulnaris[\s-]*syndrom\w*|"
     r"kubital\s?tunnel[\s-]*syndrom\w*|cubital\s?tunnel[\s-]*syndrom\w*|\bsus\b|guyon[\s-]*(?:logen[\s-]*)?syndrom\w*"),
    ("radialis", "N. radialis", "sonografie_nerv_radialis",
     r"radial(?:is|es|us)\b|supinator[\s-]*(?:logen)?[\s-]*syndrom\w*|wartenberg\w*(?:[\s-]*syndrom\w*)?|"
     r"interosse?us\s+posterior"),
    ("ischiadicus", "N. ischiadicus", "sonografie_nerv_ischiadicus",
     r"isch(?:i|j)?(?:a|i)(?:d|t)(?:i|e)?(?:c|k)us\b|ischias[\s-]*nerv\w*|piriformis[\s-]*syndrom\w*"),
    ("peroneus", "N. peroneus", "sonografie_nerv_peroneus",
     r"peron(?:e|ä|ae|a)us\b|fibularis\b|peroneus[\s-]*(?:kompressions)?syndrom\w*"),
    ("tibialis", "N. tibialis", "sonografie_nerv_tibialis",
     r"(?<![a-zäöüß])tibialis\b(?!\s+(?:anterior|posterior|ant\.|post\.)\s*(?:sehne|muskel|-sehne))|tarsal\s?tunnel[\s-]*syndrom\w*"),
    ("femoralis", "N. femoralis", "sonografie_nerv_femoralis", r"femoral(?:is|es)\b"),
    ("pudendus", "N. pudendus", "sonografie_nervus_pudendus", r"pudend(?:us|os|is)\b"),
]
# bekannte Nerven ohne eigene Vorlage → Allgemein-Normaltext mit eigenem Titel (Name wie diktiert, normiert)
OHNE_VORLAGE = [
    ("suralis", "N. suralis", r"sural(?:is|es)\b"),
    ("saphenus", "N. saphenus", r"saphen(?:us|os)\b"),
    ("axillaris", "N. axillaris", r"axillaris\b"),
    ("musculocutaneus", "N. musculocutaneus", r"mus(?:c|k)ulo\s?(?:c|k)utane?us\b"),
    ("suprascapularis", "N. suprascapularis", r"supra\s?s(?:c|k)apularis\b"),
    ("obturatorius", "N. obturatorius", r"obturatori(?:us|os)\b"),
    ("occipitalis_major", "N. occipitalis major", r"o(?:c|k)zipitalis\s+major|occipitalis\s+major"),
    ("occipitalis_minor", "N. occipitalis minor", r"o(?:c|k)zipitalis\s+minor|occipitalis\s+minor"),
    ("accessorius", "N. accessorius", r"a(?:c|k)(?:c|z)essorius\b"),
    ("genitofemoralis", "N. genitofemoralis", r"genito\s?femoralis\b"),
    ("cutaneus_antebrachii", "N. cutaneus antebrachii lateralis", r"cutane?us\s+antebrachii(?:\s+lat\w*)?"),
    ("thoracicus_longus", "N. thoracicus longus", r"thora(?:c|k|z)icus\s+longus"),
    ("plantaris", "N. plantaris", r"plantaris\s+(?:medialis|lateralis)|plantaris\b"),
    ("digitalis", "N. digitalis", r"digitalis\b|interdigital\w*|morton\w*"),
    ("phrenicus", "N. phrenicus", r"phreni(?:c|k)us\b"),
    ("auricularis", "N. auricularis magnus", r"auri(?:c|k)ularis\s+magnus"),
    ("gluteus", "N. gluteus", r"glut(?:a|ä|e)(?:e)?us\s+(?:superior|inferior)"),
]
_DIAGNOSE_WORT = re.compile(r"syndrom|meralgi|\bkts\b|\bcts\b|\bsus\b|\btos\b|wartenberg|piriformis|guyon|"
                            r"tarsal|karpal|carpal|kubital|cubital|supinator|outlet|morton", re.I)
_DIAGNOSE_NAME = re.compile(r"syndrom|meralgi|\b(?:kts|cts|sus|tos)\b", re.I)   # Diagnose (nicht Ortsangabe)
_NERV_RE = [(i, name, v, re.compile(m, re.I)) for i, name, v, m in NERVEN]
_BEFUND_AM = re.compile(r"^\s*(?:[\wäöüß-]+\s+){0,2}(?:befund|bild|darstellung|zustand)\s+(?:am|an\s+der|an\s+den|des|der|"
                        r"entlang\s+des|im\s+bereich\s+des|im\s+verlauf\s+des|vom)\s+", re.I)
# Ergebnis-Punkt ohne Nerv bekommt Nerv + Seite davor nur, wenn er kein eigenes Subjekt hat („Im Sulcus deutlich
# aufgetrieben.“), nicht bei „Zusätzliche deutliche narbige Veränderungen …“ / „Bild eines … am Ellbogen rechts“
_OHNE_SUBJEKT = re.compile(r"^(?:im|am|in|an|auf|entlang|proximal|distal|oberhalb|unterhalb|knapp|mit|ohne|zentral|"
                           r"(?:deutlich|gering\w*|mäßig\w*|mässig\w*|leicht\w*|stark|ausgeprägt\w*|hochgradig\w*|"
                           r"diskret\w*|minimal\w*)\s+(?-i:[a-zäöüß])|verdickt|aufgetrieben|geschwollen|ödematös)", re.I)
_BOTOX_KOPF = re.compile(r"(?<![a-zäöüß])(?:(?:ultraschall|us|sono)[\s-]*(?:gezielte?|gesteuerte?)?[\s-]*)?(?:perineurale?\s+)?"
                         r"(?:blockade\s+)?(?:botul\w*|botol\w*|botox\w*)(?:[\s-]*(?:injektion|infiltration)\w*)?", re.I)
_INTER_KOPF = re.compile(r"(?<![a-zäöüß])(?:(?:ultraschall|us|sono)[\s-]*(?:gezielte?|gesteuerte?)?[\s-]*)?"
                         r"(intervention\w*|hydrodissektion\w*|(?:cortison|kortison|steroid)[\s-]*injektion\w*)", re.I)
_MUSKEL = re.compile(r"(?<![a-zäöüß])(?:musculus|muskulus|m\.)\s*([a-zäöüß]{3,}(?:\s+(?!links|rechts|beidseits|mit|und)[a-zäöüß]{4,})?)|"
                     r"(?<![a-zäöüß])(piriformis|semispinalis\s+capitis|splenius\s+capitis|trapezius|levator\s+scapulae|"
                     r"scalenus\s+anterior|quadratus\s+lumborum|iliopsoas)(?![a-zäöüß])", re.I)
_IE = re.compile(r"(\d+)\s*(?:ie|i\.\s?e\.|internationale\w*\s+einheit\w*|einheit\w*)(?![a-zäöüß])", re.I)
IE_FEHLT = "{titel}: Menge Botulinumtoxin (IE) nicht diktiert – bitte prüfen"
ZIEL_FEHLT = "{titel}: Ziel der Injektion nicht diktiert – bitte prüfen"
_KOPFZEILE = re.compile(r"^\s*(?:hochauflösende[rns]?\s+|hochaufloesende[rns]?\s+)?(?:ultraschall|sonogra(?:ph|f)ie|"
                        r"nervensonogra(?:ph|f)ie|nervenultraschall)\b", re.I)
_EINGRIFF = re.compile(r"blockade|injektion|infiltration|\d\s*(?:ml|mg)\b|xylo|carbo|volon|komplikation", re.I)
# kaiscribe-nervensono-n1-vm (echte Ordi-Befunde 2026): „Unauffälliger (sonographischer) Befund am/entlang des Nervus medianus
# rechts.“ = „Nervus medianus rechts unauffällig.“ (vorher: „Nerv nicht erkannt“, kein Ergebnis)
_NERV_PAAR = re.compile(r"\b((?:nervus|n\.)\s*[a-zäöüß]{4,}(?:\s+(?:cutaneus\s+)?(?:superficialis|profundus|communis|"
                        r"medialis|lateralis|surae))?)\s+((?:nervus|n\.)\s*[a-zäöüß]{4,})", re.I)
_UNAUF_KOPF = re.compile(r"^\s*(?:sonogra(?:ph|f)isch\s+)?(?:un[\s-]?auffällige[rsn]?|regelrechte[rsn]?|normale[rsn]?)\s+"
                         r"(?:sonogra(?:ph|f)ische[rsn]?\s+)?(?:befund|darstellung)\s+(?:am|an\s+der|an\s+den|des|der|"
                         r"entlang\s+des|im\s+bereich\s+des|im\s+verlauf\s+des|vom)\s+", re.I)
_OHNE_RE = [(i, name, None, re.compile(m, re.I)) for i, name, m in OHNE_VORLAGE]
# „Nervus <Wort>“/„N. <Wort>“ – irgendein Nerv (unbekannt, wenn keines der Muster oben passt)
# (kaiscribe-gelerntes-einbauen-n2: „Verdickter Nerv vor dem …“ und „Nervendehiszenz …“ nennen keinen Nerv beim Namen)
_IRGENDEIN = re.compile(r"(?<![a-zäöüß])(?:(?:nervus|nervi)\s+|n\.\s*|nerv\s+(?=[a-zäöüß]{3,}(?:us|is|or|os)(?![a-zäöüß])))"
                        r"([a-zäöüß]{3,}(?:\s+[a-zäöüß]{4,})?)", re.I)
_RAMUS_SUP = re.compile(r"r(?:amus|\.)\s*superficialis", re.I)
_BLOCKADE = re.compile(r"(?<![a-zäöüß])(?:(?:ultraschall|us|sono)[\s-]*(?:gezielte?|gesteuerte?)?[\s-]*)?(?:nerven)?"
                       r"blockade\w*|(?<![a-zäöüß])infiltration\w*\s+(?:des|der|am)\s+(?:n\.|nervus)", re.I)
# Füllwörter am Satzanfang (vor dem Nerv)
_KOPF_FUELL = {"hochauflösende", "hochaufloesende", "nervensonographie", "nervensonografie", "nervenultraschall",
               "sonographie", "sonografie", "sono", "ultraschall", "befund", "des", "der", "die", "das", "dem", "den",
               "vom", "am", "im", "beim", "bei", "untersuchung", "darstellung", "und", "sowie", "dann", "jetzt", "nun",
               "weiter", "weiters", "zum", "zur", "rechter", "rechten", "rechte", "rechtes", "linker", "linken",
               "linke", "linkes", "rechts", "links", "beidseits", "bds", "beidseitig", "us", "gezielte", "gezielt",
               "ultraschallgezielte", "ultraschall-gezielte", "nervus", "nerv", "n", "n.", "nervi", "plexus", "ramus",
               "r.", "superficialis", "neu", "neuer", "neue", "abschnitt", "dann", "noch", "erfolgt", "erfolgte",
               "es", "eine", "einer", "ein",
               # kaiscribe-nervensono-n1-vm (echte Ordi-Befunde 2026): „Hochauflösender Ultraschall N. ulnaris rechts“
               "hochauflösender", "hochauflösenden", "hochaufloesender", "hochaufloesenden", "ultraschalls",
               "infrapatellaris"}
_LOGE = {"loge", "de", "loge-de-", "loge-de"}    # „Loge-de-Guyon-Syndrom“ (nerven-diagnose-n1, nur Übung)
_SEITE_RE = re.compile(r"(?<![a-zäöüß])(rechts|rechte[nrsm]?|re\.|links|linke[nrsm]?|li\.|beidseits|beidseitig\w*|bds\.?|"
                       r"beide[nr]?\s+seiten)(?![a-zäöüß])", re.I)
_UNAUF = re.compile(r"(?<![a-zäöüß])(?:un[\s-]?auf+[\s-]?f?(?:ä|ae|a|e)l+i?e?g\w*|o\.?\s?b\.|ohne\s+(?:path\w*\s+)?befund|"
                    r"normal(?:befund)?|regelrecht\w*|unauffällig)(?![a-zäöüß])", re.I)
_REST = re.compile(r"^(?:und\s+)?(?:(?:der|die|das)\s+)?(?:rest(?:e|liche[nrs]?)?|übrige[nrs]?|uebrige[nrs]?|"
                   r"alles\s+(?:andere|übrige|uebrige|weitere)|alle\s+(?:anderen|übrigen|weiteren)(?:\s+nerven)?|"
                   r"(?:sonst|ansonsten)\s+alles|alles|alle\s+nerven|beide(?:\s+nerven)?)"
                   r"(?:\s+(?:nerven|untersuchungen|abschnitte|befunde))?(?:\s+(?:ist|sind|jeweils|ebenfalls|auch))*\s+"
                   r"(?:un[\s-]?auf+[\s-]?f?(?:ä|ae|a|e)l+i?e?g\w*|o\.?\s?b\.?|ohne\s+befund|normal|regelrecht)\W*$", re.I)
# kaiscribe-diagnose-beschreibung-n3: Ergebnispunkt mit eigener Struktur („Hochgradige Ringband-Stenose A1 I links“) bekommt
# keinen Nerv davor (vorher „N. medianus links hochgradige Ringband-Stenose …“)
_EIGENE_STRUKTUR = re.compile(r"sehne|ringband|muskel|muscul|\bmm?\.\s+(?=[a-z])|gelenk|bursa|bursitis|ganglion|zyste|tendo|ligament|"
                              r"faszie|fascie|lymphknoten|gefäß|arteri|vene|thromb|hämatom|ruptur|kapsel|erguss|injektion|"
                              r"infiltration|tractus|traktus|kapsul|aponeuro", re.I)
_GRAD_VOR = re.compile(r"^(?:gering|mäßig|mässig|mittel|hoch|leicht|deutlich|beginnend|ausgeprägt|diskret|fortgeschritten|"
                       r"schwer|klinisch|sonographisch|sonografisch|bekannte?s?|chronisch|akut)\w*$", re.I)


def _nerv_vor_struktur(s):
    """„Kompression des N. medianus am Musculus pronator teres.“ – der Nerv steht zuerst, der Muskel ist nur die Ortsangabe."""
    n = re.search(r"(?<![a-zäöüß])des\s+(?:nervus|n\.)\s*[a-zäöüß]", s, re.I)
    m = _EIGENE_STRUKTUR.search(s)
    return n is not None and m is not None and n.start() < m.start()


NERV_UNKLAR = "Nerv nicht erkannt – bitte prüfen: „{satz}“"
SEITE_UNKLAR = "{titel}: Seite nicht diktiert – bitte prüfen (wird nicht geraten)"
ERGEBNIS_FEHLT = "{titel}: Ergebnis nicht diktiert – bitte prüfen (unauffällig nur, wenn diktiert)"
BLOCKADE_NICHT_DIKTIERT = "Ultraschall-gezielte Blockade laut CAS, aber nicht diktiert – bitte prüfen"
MENGE_FEHLT = "{titel}: Menge des Lokalanästhetikums nicht diktiert – bitte prüfen"
UNAUFFAELLIG = "Unauffälliger Befund am {name}{seite}."
BLOCKADE_ERGEBNIS = "Ultraschall-gezielte Blockade{des}{seite}{mit} durchgeführt."
BLOCKADE_TITEL = "Ultraschall-gezielte Blockade"
_SENTINEL = "⁣ERGEBNIS⁣"


# ───────────────────────────── Nerv / Seite erkennen ─────────────────────────────
@dataclass
class Nerv:
    id: str
    name: str                  # „N. ulnaris“, „Plexus brachialis“
    vorlage: Optional[str]     # eigene Vorlage oder None (→ Allgemein-Normaltext)
    start: int = 0
    ende: int = 0


def nerv_finden(text):
    """Erster genannter Nerv im Text (frühester Treffer; bei gleicher Stelle Vorrang laut NERVEN) oder None."""
    best = None
    for i, name, v, rx in _NERV_RE + _OHNE_RE:
        m = rx.search(text or "")
        if m and (best is None or m.start() < best.start):
            best = Nerv(i, name, v, m.start(), m.end())
    if best is not None and best.id == "radialis" and _RAMUS_SUP.search(text or ""):
        best.name = "N. radialis"          # R. superficialis n. radialis → Vorlage N. radialis (Endast steht im Diktat)
    return best


def unbekannter_nerv(text):
    """„Nervus xyz“ ohne bekannten Namen → das Wort (für die Prüfzeile), sonst ""."""
    m = _IRGENDEIN.search(text or "")
    if not m:
        return ""
    if nerv_finden(m.group(0) + " " + (text or "")[m.end():m.end() + 30]) is not None:
        return ""
    return m.group(1)


# Äste, die im Text der Vorlage selbst stehen (kaiscribe-nerven-diagnose-n3)
_AESTE = {"plexus_brachialis": r"supra\s?(?:c|k)la(?:v|w)i(?:c|k)ular|supra\s?s(?:c|k)apular|thora(?:c|k|z)icus\s+longus",
          "plexus_cervicalis": r"auri(?:c|k)ular|o(?:c|k)(?:c|z)ipitalis\s+minor|transversus\s+colli|supra\s?(?:c|k)la(?:v|w)i(?:c|k)ular|phreni(?:c|k)us",
          "tibialis": r"plantar|digital|interdigital|morton|(?:c|k)al(?:c|k)ane", "iliohypogastricus": r"ilio\s?inguinal|genito\s?femoral",
          "medianus": r"inteross\w*\s+ant|palmaris|digital", "ulnaris": r"dorsalis|digital",
          "peroneus": r"(?:c|k)utane?us\s+(?:dorsal|surae)|surae\s+lat", "ischiadicus": r"(?:c|k)utane?us\s+femoris\s+post|femoris\s+post",
          "radialis": r"inteross\w*\s+post|(?:c|k)utane?us\s+(?:ante)?brachii(?!\s+(?:lat|med))"}
_AESTE = {k: re.compile(r"(?:(?:nerv(?:us|i|en)?|n\.|nn\.|r\.|rr\.|ram(?:us|i))\s*|(?=morton|\w*digital))(?:" + v + ")", re.I) for k, v in _AESTE.items()}


def _ast_von(s, akt):
    """Der Satz beschreibt einen Ast des laufenden Nervs auf derselben Seite (nicht nur „N. phrenicus rechts.“ = eigene Untersuchung)."""
    rx = _AESTE.get(akt.nerv.id) if akt.nerv is not None else None
    m = rx.search(s) if rx is not None else None
    if m is None or not (patho(s) or _UNAUF.search(s) or len(s.split()) > 6) or _EINGRIFF.search(s):
        return False
    sd = {seite_norm(x.group(1)) for x in _SEITE_RE.finditer(s)}
    n = nerv_finden(s)
    return (not sd or not akt.seite or sd == {akt.seite}) and (n is None or n.id == akt.nerv.id or n.vorlage is None or rx.search(s[max(0, n.start - 9):n.ende + 12]) is not None)


_NUR_NERV = re.compile(r"^\s*(?:(?:nervus|nerv|n\.|plexus)\s*)[^.,;:]*$", re.I)
_ALLERWELT = re.compile(r"^(?:und|der|die|das|des|am|im|ist|sind|sich|stellt|stellen|zeigt|zeigen|ebenso|ebenfalls|auch|jeweils|sowie|ansonsten|sonst|übrigen?|insgesamt|sonographisch\w*|"
                        r"sonografisch\w*|befunde?|darstellung|nerv\w*|nervus|n|un[\s-]?auf\w*|regelrecht\w*|normal\w*|ob|o|b|ohne|sowohl|alles|seite|gesamte?[nr]?|verlauf|bild|"
                        r"rechts|links|beidseits|re|li|bds|linke[nr]?|rechte[nr]?|seine\w*|endäste\w*|abgehend\w*|kein\w*|auffälligkeit\w*|gegenseite)$", re.I)


def _nur_unauffaellig(s, nerv=None):
    """„Unauffälliger Befund.“, „Der Nerv unauffällig.“ – sagt nicht mehr als das Ergebnis. „Regelrechte Motilität.“, „Postoperativ
    unauffälliger Befund.“ sagen mehr und bleiben im Befund (kaiscribe-nerven-anatomie-n2: keine Aussage geht verloren)."""
    name = {w for w in re.findall(r"[a-zäöüß]{4,}", ((nerv.name + " " + str(nerv.id)) if nerv else "").lower())}
    return all(_ALLERWELT.match(w) or w.lower() in name for w in re.findall(r"[A-Za-zÄÖÜäöüß]+", s or ""))


def _im_abschnitt(s, akt, cas_v):
    """Ein nur erwähnter anderer Nerv („Unauffällige Darstellung des Plexus brachialis supraclaviculär.“ im Befund des gebuchten N. ulnaris)
    eröffnet keine leere zweite Untersuchung; der Satz steht am Schluss des Befunds (nerven_ort). Eigene Untersuchung bleibt: gebucht,
    Überschrift („N. ulnaris rechts:“), „N. ulnaris rechts unauffällig.“ und ein krankhafter Befund an einem Nerv mit eigener Vorlage."""
    v = akt.nerv.vorlage if akt.nerv is not None else None
    if akt.nerv is not None and v not in cas_v and antworten():     # allgemein gebucht: „Der Plexus brachialis unauffällig.“ ohne eigene Seite
        n = nerv_finden(s)
        return n is not None and (n.id != akt.nerv.id or not v) and n.vorlage not in cas_v and bool(re.match(r"\s*(?:der|die|am)\s", s, re.I)) \
            and not seite_finden(s) and not _EINGRIFF.search(s) and not _DIAGNOSE_NAME.search(s) and bool(akt.saetze or akt.unauffaellig)
    if not v or v not in cas_v or _EINGRIFF.search(s) or ":" in re.sub(r"^\s*NB\s*:", "", s)[:70]:
        return False
    n = nerv_finden(s)
    if n is None:
        return bool(unbekannter_nerv(s)) and len(s.split()) > 4
    if n.id == akt.nerv.id or n.vorlage in cas_v:
        return False
    if _NUR_NERV.match(s) and _nur_unauffaellig(s, n):
        return False
    if antworten() and patho(s):                 # zweiter Nerv mit Befund: letzter Satz, keine neue Untersuchung; eigene Untersuchung nur
        k = _kopf_nerv(s)                        # mit Überschrift („N. ulnaris rechts im Sulcus verdickt.“) oder Diagnose („Karpaltunnelsyndrom“)
        return not _DIAGNOSE_NAME.search(s) and not (k is not None and _rest_nach_kopf(s, k)[1] and not re.match(r"\s*(?:der|die|am|im|des)\s", s, re.I))
    return not (n.vorlage and patho(s)) and (patho(s) or bool(_UNAUF.search(s)) or len(s.split()) > 5)


def geordnet(titel):
    """Abschnitt eines Nervs, dessen Normalsätze nerven_ort je Absatz selbst anpasst: spätere Abgleiche ändern dort nichts mehr
    (Verdickung am Oberarm ändert den Satz zur Frohse-Arkade nicht). Prüfung: tests/offline/test_nerven_ort.py."""
    n = nerv_finden(titel) if _uebung() else None
    return n is not None and bool(n.vorlage or eigene_texte())


def seite_norm(w):
    w = (w or "").lower().strip().rstrip(".")
    if w.startswith(("re", "rechte")):
        return "rechts"
    if w.startswith(("li", "linke")):
        return "links"
    if w.startswith(("beid", "bds", "beide")):
        return "beidseits"
    return ""


def seite_finden(text):
    m = _SEITE_RE.search(text or "")
    return seite_norm(m.group(1)) if m else ""


def _woerter(s):
    return [w for w in re.split(r"[\s,;:]+", (s or "").strip()) if w]


def kopf(satz, n_max=7):
    """Satzkopf = Text bis zum Doppelpunkt (wenn früh) bzw. die ersten Wörter (Füllwörter zählen nicht)."""
    s = (satz or "").strip()
    if ":" in s[:70]:
        return s.split(":", 1)[0]
    worte, n, out = _woerter(s), 0, []
    for w in worte:
        out.append(w)
        if w.lower().rstrip(".") not in _KOPF_FUELL:
            n += 1
        if n >= n_max:
            break
    return " ".join(out)


# weitere Nerven ohne Vorlage, nur mit Georgs Antworten (kaiscribe-nerven-antworten-n1) und nur ausgeschrieben im Satzkopf
_WEITERE = re.compile(r"(?<![a-zäöüß])(?P<v>nervus|nervi|n\.|nn\.)\s*(?P<n>dorsalis\s+scapulae|thora[ck]odorsalis|subscapularis|pe[ck]toralis(?:\s+(?:medialis|lateralis))?|"
                      r"inter[ck]ostal(?:is|es)|sub[ck]ostalis|facialis|vagus|supraorbitalis|infraorbitalis|supratrochlearis|mentalis|lar[yi]ngeus\s+recurrens|"
                      r"clunium(?:\s+(?:superiores|medii|inferiores))?|[ck]utaneus\s+(?:brachii\s+(?:medialis|lateralis)|surae\s+(?:medialis|lateralis)|"
                      r"femoris\s+posterior|dorsalis\s+(?:medialis|lateralis|intermedius)))\b", re.I)
_ZUNAME = re.compile(r"(?:\s+(?:palmar(?:is|es)|plantar(?:is|es)|dorsal(?:is|es)|propri(?:us|i)|commun(?:is|es)|medialis|lateralis|magnus|major|minor|superior|inferior))*"
                     r"(?:\s+(?:radial|ulnar|medial|lateral|tibial|fibular)(?:seitig|is))?"
                     r"(?:\s+(?:am|an\s+der|des|der)\s+(?:(?:\d\.?|[IV]+\.?|[a-zäöüß]+(?:en|er))\s+)?(?:fingers?|daumens?|zehe|großzehe|kleinfingers?|zeigefingers?|mittelfingers?|ringfingers?|strahls?|interdigitalraum\w*)"
                     r"(?:\s+(?:dig(?:itus)?\.?\s*)?(?:[IV]+|\d)(?![\w²]))?)?", re.I)


def _voller_name(s, n):
    """„Nervus digitalis palmaris proprius radialseitig am zweiten Finger“: Titel nennt den Nerv so, wie er diktiert ist."""
    if n is None:
        m = _WEITERE.search(s[:120])
        if m is None:
            return None
        w = re.sub(r"^kutan", "cutan", " ".join(m.group("n").lower().split()))
        w = re.sub(r"^(?:cluni)", "cluni", w)
        return Nerv(w.replace(" ", "_"), ("Nn. " if re.match(r"nervi|nn", m.group("v"), re.I) else "N. ") + w, None, m.start("n"), m.end("n"))
    if n.vorlage or n.id == "saphenus" or not re.search(r"(?:nerv(?:us|i)|nn?\.)\s*$", s[:n.start], re.I):
        return n
    m = _ZUNAME.match(s, n.ende)
    ende = m.end() if m else n.ende
    worte = re.sub(r"^[kc]utane?us", "cutaneus", re.sub(r"^o[kc][cz]ip", "occip", " ".join(s[n.start:ende].split()), flags=re.I), flags=re.I)
    if len(worte.split()) < len(n.name.split()) and n.id != "cutaneus_antebrachii" or worte.lower() == n.name[3:].lower():
        return n
    worte = worte[:1].lower() + worte[1:]
    return Nerv(f"{n.id}_{worte.lower().replace(' ', '_')}", f"N. {worte}", n.vorlage, n.start, ende)


def _kopf_nerv(satz):
    """Nerv im Satzkopf: steht er unter den ersten Inhaltswörtern (vor dem ersten Verb/Befundwort)? → Nerv oder None."""
    s = (satz or "").strip()
    n = nerv_finden(s[:120])
    if antworten():
        n = _voller_name(s, n)
    if n is None or n.start > 70:
        return None
    # Nerv muss am Anfang stehen (nur Füllwörter davor), z. B. nicht „Kompression des N. ulnaris im Sulcus“
    vor = s[:n.start]
    # kaiscribe-diagnose-beschreibung-n3 (Stufe 5): Grad vor der Diagnose („Mäßiggradiges Karpaltunnelsyndrom links …“)
    # zählt wie ein Füllwort – vorher „Nerv nicht erkannt“, kein Ergebnis
    diag = bool(_DIAGNOSE_NAME.search(s[n.start:n.ende + 12]))
    fuell = _KOPF_FUELL | _LOGE if diag and _uebung() else _KOPF_FUELL
    if any(w.lower().rstrip(".") not in fuell and not (diag and _GRAD_VOR.match(w)) for w in _woerter(vor)):
        return None
    return n


def _rest_nach_kopf(satz, n):
    """Text nach Nerv + Seite (+ Doppelpunkt/Komma). → (rest, seite)."""
    s = (satz or "").strip()
    rest = s[n.ende:]
    seite = ""
    m = re.match(r"\s*(?:,\s*)?(?:(?:ramus|r\.)\s*superficialis\s*)?", rest, re.I)
    rest2 = rest[m.end():] if m else rest
    ms = re.match(r"\s*(?:auf\s+der\s+)?" + _SEITE_RE.pattern, rest2, re.I)
    if ms:
        seite = seite_norm(ms.group(1))
        rest2 = rest2[ms.end():]
    else:   # Seite VOR dem Nerv („rechter N. ulnaris“, „Rechts Nervus medianus“)
        seite = seite_finden(s[:n.start])
    rest2 = re.sub(r"^\s*(?:seite\b)?\s*[:,;.\-–]?\s*", "", rest2)
    return rest2.strip(), seite


# ───────────────────────────── Abschnitte planen ─────────────────────────────
@dataclass
class Abschnitt:
    art: str                       # "nerv" | "blockade" | "unbekannt" | "geruest"
    nerv: Optional[Nerv] = None
    seite: str = ""
    saetze: List[str] = field(default_factory=list)
    unauffaellig: bool = False     # „<Nerv> unauffällig“ diktiert
    medikamente: str = ""          # Blockade: Diktat nach dem Kopf („2 ml Xylonest 1 %, 1 ml Volon A“)
    roh: str = ""                  # unbekannt: Satz wie diktiert
    geruest: str = ""              # Gerüst-Abschnitt (Text) – usnervbl beim Öffnen
    seite_aus: str = ""            # "diktat" | "cas" | ""
    eingriff: str = "blockade"     # art "blockade": "blockade" | "botox" | "intervention" (kaiscribe-nervensono-n1-vm)
    ziel: str = ""                 # Botox/Intervention: „Musculus piriformis“, „am Ringband A1 IV“
    art_name: str = ""             # Intervention: „Intervention“ | „Cortison-Injektion“ | „Hydrodissektion“
    ie_cas: str = ""               # Botox: IE laut CAS-Kürzel (usbot50 → 50)
    vorab: List[str] = field(default_factory=list)   # Befund vor dem Eingriff (nur Botox/Intervention gebucht)
    unauff_satz: str = ""          # n5 (RH105): „Unauffälliger Befund am N. X sowie … N. Y“ – Ergebnis wörtlich
    struktur: bool = False         # n9: Befund an Sehne/Band/Gelenk ohne Nerv („Zerrung des Ligamentum collaterale …“)
    vor_nerv: bool = False         # n9: … diktiert, bevor ein Nerv genannt wurde

    @property
    def schluessel(self):
        return (self.art, self.nerv.id if self.nerv else "", self.seite)


@dataclass
class Plan:
    abschnitte: List[Abschnitt] = field(default_factory=list)
    hinweise: List[str] = field(default_factory=list)
    rest_unauffaellig: bool = False
    nummeriert: bool = False                             # Arzt hat mit „Zweitens …“ nummeriert (Ergebnis auch ohne Nerv)
    start_keys: set = field(default_factory=set)         # n6: Satz-Enden der Sätze, die einen Punkt beginnen
    diktiert: List[str] = field(default_factory=list)    # Sätze, wie sie im Befund stehen (für die Farbe)


def _blockade_kopf(s):
    """„Blockade …“/„Ultraschallgezielte Blockade …“/„US-gezielte Nervenblockade …“ am Satzanfang → Match oder None."""
    m = _BLOCKADE.search(s or "")
    if m is None or m.start() > 50 or not _nur_fuell(s[:m.start()]):
        return None
    return m


def _eingriff_kopf(s):
    """Eingriff am Satzanfang → (eingriff, Match) oder (None, None). Botulinumtoxin vor Intervention vor Blockade
    („Ultraschall-gezielte Blockade Botulinumtoxin-Injektion des M. semispinalis capitis“ = Botox)."""
    for art, rx in (("botox", _BOTOX_KOPF), ("intervention", _INTER_KOPF)):
        m = rx.search(s or "")
        if m is not None and m.start() <= 50 and _nur_fuell(s[:m.start()]):
            return art, m
    m = _blockade_kopf(s)
    return ("blockade", m) if m is not None else (None, None)


def _ziel_finden(art, nach):
    """Ziel der Botox-Injektion/Intervention aus dem Text nach dem Kopf → (ziel, nerv|None)."""
    kurz = (nach or "")[:90]
    m = _MUSKEL.search(kurz)
    n = nerv_finden(kurz)
    if m is not None and (n is None or m.start() <= n.start):
        name = " ".join((m.group(1) or m.group(2)).split()).lower()
        return "Musculus " + name, None
    if n is not None:
        return n.name, n
    if art == "intervention":
        z = re.match(r"\s*((?:am|an\s+der|an\s+den|in\s+den|in\s+die|im|des|der)\s+[^,.;:]+?)\s*(?=(?:" + _SEITE_RE.pattern
                     + r")|[,.;:]|$)", nach or "", re.I)
        if z:
            return " ".join(z.group(1).split()), None
    return "", None


_ORDINAL_ANFANG = re.compile(r"^\s*(?:erstens|zweitens|drittens|viertens|fünftens|fuenftens|sechstens|siebtens|achtens|"
                             r"neuntens|zehntens)\b[\s,:]*", re.I)


_BEGRIFFE = [(re.compile(a, re.I), b) for a, b in (      # Lehrbuch August 2026 (Georg 04./06.08.2026)
    (r"(?<![a-zäöüß])(?:druck- und )?traktions-?\s*(?:schaden|schädigung|läsion)(?:s|es)?(?![a-zäöüß])", "Druckläsion"),
    (r"(?<![a-zäöüß])nerven-?\s*(?:te|de)-?\s*(?:hist|chist|hisz|chisz|his)(?:enz|ens)(?![a-zäöüß])", "Nervendehiszenz"),
    (r"(?<![a-zäöüß])HATEP(?![a-zäöüß])", "HTEP"))]


def begriffe(s):
    """Georgs Begriffe im Nervendiktat: „Druckläsion“, nicht „Traktionsschaden“ (am Plexus bleibt die Traktion stehen);
    „Nerventechistenz“ → „Nervendehiszenz“; „HATEP“ → „HTEP“."""
    for k, (rx, neu) in enumerate(_BEGRIFFE):
        if k == 0 and re.search(r"plexus|wurzel|trunc|fas[cz]i[ck]ul", s or "", re.I):
            continue
        s = rx.sub(neu, s)
    return s


# Kennmuskeln mit eigenem Namen in der Vorlage (Nerv → [(Muster im Diktat, Wortlaut im Satz)])
KENNMUSKELN = {
    "radialis": [(r"tri[cz]eps", "der M. triceps brachii"), (r"supinator", "der M. supinator"),
                 (r"brachioradialis", "der M. brachioradialis"), (r"handgelenksextensor|handgelenksstrecker",
                                                                  "die Handgelenksextensoren")],
    "ulnaris": [(r"hypothen[ae]r", "die Hypothenarmuskulatur"),
                (r"lumbri[ck]al", "die vom N. ulnaris versorgte Lumbricalmuskulatur"),
                (r"add?u[ck]t[ou]r\s+pol+i[cz]is", "der M. adductor pollicis")],
    "medianus": [(r"(?<!hypo)thenar", "die Thenarmuskulatur"),
                 (r"lumbri[ck]al", "die vom N. medianus versorgte Lumbrikalmuskulatur")],
}
_MUSKEL_BEFUND = re.compile(r"atroph|denervation|echogenitätssteig|echogenitätserhöh|echoreich|hyperechogen|verfett|"
                            r"faszikulation", re.I)
_MUSKEL_NORMALSATZ = re.compile(r"(?:Der M\. triceps brachii|Die (?:Hypot|T)henarmuskulatur)[^\n]*?Atrophie\.")
_MUSKEL_NORMAL = " seitensymmetrisch ohne Nachweis einer Echogenitätssteigerung im Sinne einer Denervation oder einer Atrophie."


def _nur_kennmuskel(s, vorlagen):
    """Satz nennt nur Kennmuskeln des einen gebuchten Nervs („M. supinator echoreich.“)."""
    ids = [i for i, _n, v, _rx in _NERV_RE if v in vorlagen]
    return bool(_MUSKEL_BEFUND.search(s)) and any(re.search(rx, s, re.I) for i in ids for rx, _t in KENNMUSKELN.get(i, []))


def _muskel_kette(namen):
    """Lehrbuch-Wortlaut: „Der M. triceps brachii, M. supinator, M. brachioradialis sowie die Handgelenksextensoren“."""
    out = [namen[0][:1].upper() + namen[0][1:]]
    for k, x in enumerate(namen[1:]):
        letzter = k == len(namen) - 2
        out.append((" sowie " if letzter else ", ") + (x if letzter or not x.startswith("der M.") else x[4:]))
    return "".join(out)


def _kennmuskulatur(body, nerv_id, saetze):
    """Lehrbuch „Kennmuskulatur“ (Georg 04.08.2026): alle Kennmuskeln gleich betroffen → EIN Satz; nur einzelne → deren
    Sätze und die nicht betroffenen in einem eigenen Satz; nichts diktiert → Normalsatz bleibt.
    → (body, eingesetzte diktierte Sätze, Ergebnis-Sätze)."""
    liste = KENNMUSKELN.get(nerv_id)
    m = _MUSKEL_NORMALSATZ.search(body or "")
    if not liste or m is None:
        return body, [], []
    treffer = [(s, [k for k, (rx, _n) in enumerate(liste) if re.search(rx, s, re.I)]) for s in saetze]
    treffer = [(s, ks) for s, ks in treffer if ks and _MUSKEL_BEFUND.search(s) and patho(s)
               and not re.search(r"syndrom|supinator(?:loge|tunnel)|kompression|auftreib|nerv\b|nervus|(?<![a-zäöüß])n\.", s, re.I)]
    if not treffer:
        return body, [], []
    if len(treffer) == 1 and _uebung():     # vom Arzt bestätigter Wortlaut (nur Übung): er nennt die betroffenen Muskeln selbst
        import befund_texte as bt   # noqa: PLC0415
        k = bt.treffer(treffer[0][0], f"Sonographie des Nervus {seite_finden(treffer[0][0])}")
        betroffen = [x for rx, x in liste if k and re.search(rx, k["befund"], re.I)]
        if betroffen:
            frei = [x for _rx, x in liste if x not in betroffen]
            text = k["befund"] + (" " + _muskel_kette(frei) + _MUSKEL_NORMAL if frei else "")
            return body[:m.start()] + text + body[m.end():], [treffer[0][0]], [k["ergebnis"] or treffer[0][0]]
    # Aussage je Satz = alles hinter der Aufzählung der Muskeln („mit Atrophiezeichen“, „echoreich“)
    aussagen = []
    for s, ks in treffer:
        ende = max(x.end() for rx, _n in liste for x in re.finditer(r"(?:" + rx + r")\w*(?:\s+brachii)?", s, re.I))
        aussagen.append((s[ende:].strip(" .,") if ende else "", re.search(r"[a-zäöüß]", s[ende:], re.I) is not None))
    betroffen = sorted({k for _s, ks in treffer for k in ks})
    gleich = len({a.lower() for a, _o in aussagen}) == 1 and all(o for _a, o in aussagen)
    if len(betroffen) == len(liste) and gleich:
        text = [_muskel_kette([liste[k][1] for k in betroffen]) + " " + aussagen[0][0] + "."]
        erg = list(text)
    else:
        text = [s if s.rstrip().endswith(".") else s + "." for s, _k in treffer]
        erg = list(text)
        frei = [liste[k][1] for k in range(len(liste)) if k not in betroffen]
        if frei:
            text.append(_muskel_kette(frei) + _MUSKEL_NORMAL)
    hinten = body[m.end():]
    if any(re.search(r"faszikulation", s, re.I) for s, _k in treffer):
        hinten = re.sub(r"^\s*Kein Nachweis von Muskel-Faszikulationen\.", "", hinten)
    return body[:m.start()] + " ".join(text) + hinten, [s for s, _k in treffer], erg


_AM_OBERARM = re.compile(r"Am gesamten Oberarm (regelrechtes Kaliber des N\. \w+ ohne Nachweis einer faszikulären oder nervalen "
                         r"Auftreibung\.)")
_ANDERER_ORT = re.compile(r"unterarm|karpal|carpal|handgelenk|\bhand\b|sulcus|kubital|cubital|guyon|supinator|frohse|wartenberg|epicondyl|"
                          r"ramus|ellen|ellbogen|pronator|thenar|daumen|finger|musk|\bm\.|syndrom", re.I)


_LIG_CARPI = re.compile(r"(?:ligament\w*|lig\.)\s*carpi|osborne|retina[ck]ulum|septum", re.I)


def _uebung():
    """Nur Übung (kaiscribe-nerven-diagnose-n1, Georg 28.12.2026): angemeldeter Arzt mit bestätigten Texten; Ordi und kp unverändert."""
    try:
        import befund_texte as bt   # noqa: PLC0415
        return bt.an() or ohne_textquelle()
    except ImportError:             # pragma: no cover
        return False


def ohne_textquelle():
    """Übung, angemeldet ohne eigene bestätigte Texte (kp, kaiscribe-nerven-kp-ergebnis-n1, Karte #1008): Nervenkarte und Nervendiagnose gelten,
    alle Texte bleiben die der Vorlage. Kürzel: nur_befund_regeln.json → nerven_karte.uebung; in der Ordi (gd.UEBUNG leer) nie."""
    import befund_texte as bt    # noqa: PLC0415
    import ganzes_diktat as gd   # noqa: PLC0415
    k = gd.UEBUNG.get()
    if bt.an() or not isinstance(k, str) or not k or gd.ORDI.get():
        return False
    import nur_befund as nb      # noqa: PLC0415
    return k.strip().lower() in ((nb.regeln().get("nerven_karte") or {}).get("uebung") or [])


def eigene_texte():
    """Textänderungen nach Georgs Antworten (Vorlage N. saphenus, neue Normwerte, 7 bis 8 cm, freier Absatz, Thenarast-Normalsatz): nur mit seiner Textquelle."""
    return antworten() and not ohne_textquelle()


def aktiv_im_fall(cas, kuerzel=None, diktat=None):
    """Wie aktiv(), aber in der Übung auch für Angemeldete aus nerven_karte.uebung. Das Öffnen (Gerüst) fragt weiter aktiv(), und ein
    Diktat, das nur „unauffällig“ sagt, behält den Vorlagentext Zeichen für Zeichen."""
    if aktiv(cas, kuerzel) or not ohne_textquelle():
        return aktiv(cas, kuerzel)
    if not aktiv(cas) or diktat is None:
        return aktiv(cas)
    saetze = _satz_zerlegen(diktat)
    if all(_nur_unauffaellig(s, nerv_finden(s)) for s in saetze):
        return False
    gebucht = any(nerv_leistung(l) and l.vorlage not in ALLGEMEIN_VORLAGEN for l in cas.alle)
    return gebucht or any(nerv_finden(s) is not None or _EINGRIFF.search(s) for s in saetze)     # allgemein gebucht und kein Nerv genannt: wie bisher


def antworten():
    """Georgs Antworten zum Nervenblatt (kaiscribe-nerven-antworten-n1, 01.01.2027) gelten: Übung mit Textquelle (rg). Ordi (ganzes Diktat)
    erst, wenn das Kürzel in nur_befund_regeln.json → nerven_antworten.ordi steht."""
    if not _uebung():
        return False
    import ganzes_diktat as gd   # noqa: PLC0415
    if not gd.ORDI.get():
        return True
    import nur_befund as nb      # noqa: PLC0415
    return nb.funktion_an("nerven_antworten")


def regeln_0101():
    """Nervenregeln vom 01.01.2027 abends (kaiscribe-nerven-regeln-0101-n1, Georg Riegler 19:30 „bauen. als regel in der Übung und in der
    Ordi.“): nur mit seiner Textquelle (rg), kp nie. Ordi: Schalter nerven_regeln.ordi bzw. Rückweg-Datei."""
    if not eigene_texte():
        return False
    import nur_befund as nb      # noqa: PLC0415
    return nb.regel_an("nerven_regeln")


class Muster:
    """Regex mit Zusatz, der nur mit regeln_0101() gilt: alt allein bzw. alt|dazu. Verhält sich wie ein übersetztes Muster."""
    def __init__(self, alt, dazu):
        self.alt, self.neu = re.compile(alt, re.I), re.compile(f"(?:{alt})|(?:{dazu})", re.I)

    def __getattr__(self, name):
        return getattr(self.neu if regeln_0101() else self.alt, name)


def nachdiktat_hand(intern, diktat, cas=None):
    """Nachdiktat in einen von Hand geänderten Nervenbefund (nerven-diagnose-n1, nur Übung): Der Text bleibt, das Diktat kommt dazu –
    sofern es keinen neuen Nerv und keinen Eingriff bringt (dann wie bisher eigene Abschnitte)."""
    if not _uebung():
        return False
    da = [t for t, x in _geruest_teile(intern) if nerv_finden(t) is not None and _geruest_eingriff(t) is None and "## Befund" in x]
    if not da:
        return False
    wer = {(nerv_finden(t).id, seite_finden(t)) for t in da}
    for a in planen(diktat, None, ()).abschnitte:
        if a.art == "blockade" or a.art == "nerv" and not any(a.nerv.id == i and a.seite in ("", sd) for i, sd in wer) \
                or a.art == "unbekannt" and unbekannter_nerv(" ".join(a.saetze)):
            return False
    return True


def _ohne_oberarm(saetze):
    """„Der Nerv wird durch das Ligamentum carpi transversum eingeengt.“ nennt seinen Ort; eine Verdickung ohne Ortsangabe daneben gehört
    dorthin, nicht an den Oberarm (setzt nerv_diagnose ein)."""
    if not _uebung():
        return saetze
    ort = [s for s in saetze if _LIG_CARPI.search(s) or re.search(r"[kc]arpal|sulcus|guyon", s, re.I)]
    return [s for s in saetze if s not in ort and (not ort or re.search(r"oberarm", s, re.I))]


def _ansonsten_oberarm(body, nerv_id, saetze):
    """Lehrbuch „Ansonsten am Oberarm“ (Georg 04.08.2026): nach einer diktierten Auffälligkeit am Oberarm (oder ohne
    Ortsangabe) nie „Am gesamten Oberarm …“. Radialis: „Ansonsten am Oberarm und entlang …“. → (body, eingesetzte)."""
    m = _AM_OBERARM.search(body or "")
    treffer = [s for s in saetze if patho(s) and (re.search(r"oberarm|sulcus\s+(?:n(?:ervi|\.)\s+)?radialis", s, re.I)
                                                  or not _ANDERER_ORT.search(s))
               and not re.search(r"spiralfurche.*fraktur", s, re.I)]
    if m is None or not treffer:
        return body, []
    text = " ".join(s if s.rstrip().endswith(".") else s + "." for s in treffer)
    e = re.match(r"\s*Entlang (des N\. cutaneus brachii[^\n]*?Auffälligkeiten\.)", body[m.end():])
    if e:
        return body[:m.start()] + text + " Ansonsten am Oberarm und entlang " + e.group(1) + body[m.end() + e.end():], treffer
    return body[:m.start()] + text + " Ansonsten am Oberarm " + m.group(1) + body[m.end():], treffer


# Regel 3ac/38633: diktierte Querschnittsfläche bekommt den Normwert der Vorlage – nur an der Stelle, für die er gilt
_CSA_NORM = [("medianus", r"karpal|carpal|\b[kc]ts\b", "< 12 mm²"), ("ulnaris", r"sulcus|kubital|cubital|\bsus\b", "< 8 bis 9 mm²"),
             ("ulnaris", r"guyon", "< 6 mm²"), ("radialis", r"sulcus|oberarm", "< 6 mm²"),
             ("peroneus", r"fibula", "< 13 mm²"), ("tibialis", r"tarsal", "< 14 mm²"), ("tibialis", r"poplitea|kniekehle", "< 24 mm²")]
# Georg 01.01.2027 (kaiscribe-nerven-normwerte-n1), nur hinter antworten(): Ulnaris im Sulcus und Tibialis am Tarsaltunnel neu, Kniekehle ohne Normwert
_CSA_NORM_NEU = {("ulnaris", "< 8 bis 9 mm²"): "< 10 mm²", ("tibialis", "< 14 mm²"): "< 16 mm²", ("tibialis", "< 24 mm²"): None}
TARSAL_NORM = 16
_CSA_WERT = re.compile(r"(?:Querschnittsfläche|Querschnitt|CSA)[^.;\n]*?\d+(?:,\d+)?\s*mm²", re.I)


_ORT_WORT = re.compile(r"sul[ck]us|oberarm|unterarm|axill|ellen|ellbogen|handgelenk|hohlhand|finger|[kc]arpal|guyon|[kc]ubital|ramus|\br\.\s|frohse|supinator|wartenberg|fibula|poplitea|kniekehle|tarsal|"
                       r"unterschenkel|oberschenkel|septum|epicond|pronator|leiste|fuß|narbe|ebene|asis|spina|clavic|klavik|foramen", re.I)


def _csa_normwert(body, nerv_id, saetze):
    neu, ort_s = regeln_0101(), ""
    for s in saetze:
        ohne_ort = neu and not _ORT_WORT.search(s)
        ort_s = s if not ohne_ort else ort_s      # „… auf Höhe des Sulcus. Kein Nachweis einer Verdickung mit 6 mm².“: gemeint ist dieselbe Stelle
        m = _CSA_WERT.search(re.sub(r"(?<=\bca)\.", "\u200b", s) if neu else s)      # „von ca. 5 bis 6 mm²“
        if m is None or s not in body or re.search(r"norm", s, re.I):
            continue
        ort = [n for i, rx, n in _CSA_NORM if i == nerv_id and re.search(rx, ort_s if ohne_ort else s, re.I)]
        if eigene_texte():
            ort = [_CSA_NORM_NEU.get((nerv_id, n), n) for n in ort]
        if len(ort) == 1 and ort[0]:
            body = body.replace(s, s[:m.end()] + f" (Normwert {ort[0]})" + s[m.end():], 1)
    return body


def tarsal_ueber_norm(s):
    """Diktiertes Maß am Tarsaltunnel ab dem Normwert (auch ohne „verdickt“): der Normalsatz „regelrecht“ passt nicht mehr daneben.
    Ein mitdiktierter Normwert geht vor."""
    if not eigene_texte() or not re.search(r"tarsal", s, re.I):
        return False
    zahl = r"(\d+(?:,\d+)?)"
    eigen = re.search(r"norm(?:al)?(?:wert)?\w*\s*(?:[:=]|bis|unter|kleiner(?:\s+als)?|von)?\s*<?\s*" + zahl, s, re.I)
    grenze = float(eigen.group(1).replace(",", ".")) if eigen else TARSAL_NORM
    rest = s[:eigen.start()] + s[eigen.end():] if eigen else s
    return any(float(x.replace(",", ".")) >= grenze for x in re.findall(r"(?<![\d,])" + zahl + r"\s*mm²", rest))


def _satz_zerlegen(text):
    import befund_regeln as br   # noqa: PLC0415
    return [" ".join(text[a:e].split()) for a, e in br.saetze_mit_lage(text or "", ordinal=_uebung()) if text[a:e].strip()]


def _nur_fuell(s):
    return all(w.lower().strip(".,:;") in _KOPF_FUELL or not w.strip(".,:;") for w in _woerter(s))


def _ist_unauffaellig(rest):
    r = " ".join((rest or "").lower().split()).strip(" .")
    if not r:
        return False
    if re.search(r"(?<![a-zäöüß])(?:auffällig|patholog|verdick|auftreib|kompression|syndrom)", r.replace("unauffällig", "")):
        return False
    return bool(_UNAUF.search(r)) and len(r.split()) <= 6


def _cas_seiten(cas):
    out = []
    for l in getattr(cas, "alle", []) or []:
        if nerv_leistung(l) and getattr(l, "seite", None):
            out.append(l.seite)
    return out


_MEHR_ALS = re.compile(r"(?<=\()(rechts|links)((?:\s+(?:deutlich|etwas|gering|betont|geringgradig))?\s+(?:mehr|stärker|ausgeprägter)\s+als\s+)(rechts|links)\b", re.I)


def planen(diktat, cas=None, geruest_teile=(), angaben=()):
    """→ _planen. „beidseits (links mehr als rechts)“ ist ein Vergleich, keine Seite: verdeckt, bis die Sätze verteilt sind (nur antworten(); nur in Klammern –
    „beidseits, links stärker als rechts“ verteilt der bisherige Weg schon richtig)."""
    if not antworten() or not _MEHR_ALS.search(diktat or ""):
        return _planen(diktat, cas, geruest_teile, angaben)
    zu = lambda m: "".join(x.replace("i", "ı").replace("I", "ı").replace("ch", "çh") if k != 2 else x for k, x in enumerate(("",) + m.groups()))   # noqa: E731
    auf = lambda t: re.sub(r"(?i)lınks", "links", t or "").replace("reçhts", "rechts").replace("Reçhts", "Rechts")   # noqa: E731
    p = _planen(_MEHR_ALS.sub(zu, diktat), cas, geruest_teile, angaben)
    for a in p.abschnitte:
        a.saetze, a.roh = [auf(x) for x in a.saetze], auf(a.roh)
    p.hinweise, p.start_keys = [auf(x) for x in p.hinweise], {_satz_ende(auf(x)) for x in p.start_keys}
    return p


def _planen(diktat, cas=None, geruest_teile=(), angaben=()):
    """Diktat → Plan (Abschnitte in Diktat-Reihenfolge, Prüfzeilen). geruest_teile = [(titel, text)] des Gerüsts
    (usnervbl: Blockade-Gerüst) – ein diktierter Blockade-Abschnitt ersetzt das Blockade-Gerüst."""
    p = Plan()
    akt: Optional[Abschnitt] = None
    cas_seite = (_cas_seiten(cas) or [""])[0] if cas is not None else ""
    cas_v = {getattr(l, "vorlage", None) for l in getattr(cas, "alle", []) or []} if cas is not None else set()
    cas_ie = next((m.group(1) for l in getattr(cas, "alle", []) or [] if getattr(l, "vorlage", None) == BOTOX
                   for m in [re.search(r"bot\D*(\d+)", str(getattr(l, "kurz", "") or ""), re.I)] if m), "") \
        if cas is not None else ""
    # nur Botox/Intervention gebucht: ein Befund vor dem Eingriff („Ringband-Stenose A1 IV links.“) gehört zum Eingriff
    # (Ergebnis), kein Abschnitt „Hochauflösende Nervensonographie“ mit „Nerv nicht erkannt“
    nur_eingriff = bool(cas_v - {None}) and (cas_v - {None}) <= {BOTOX, INTERVENTION}
    vorab: List[str] = []

    def finde_oder_neu(art, nerv, seite):
        nonlocal akt
        for a in p.abschnitte:
            if a.art == art and ((a.nerv.id if a.nerv else "") == (nerv.id if nerv else "")) \
                    and (a.seite == seite or not seite or not a.seite or a.seite == "beidseits"):
                if seite and not a.seite:
                    a.seite = seite
                akt = a
                return a
        a = Abschnitt(art=art, nerv=nerv, seite=seite, seite_aus="diktat" if seite else "")
        p.abschnitte.append(a)
        akt = a
        return a

    saetze = _satz_zerlegen(diktat)
    if antworten():
        saetze = _seiten_klar(saetze)
    if _uebung():                                # kaiscribe-nerven-diagnose-n2: erst Einzelaussagen mit Seite, dann je Seite bauen
        import nerv_aussagen as na   # noqa: PLC0415
        gebucht = {str(x or "").removeprefix("sonografie_nerv_") for x in cas_v}
        saetze, h_na = na.zerlegen(saetze, next(iter(gebucht)) if len(gebucht) == 1 and gebucht <= {"medianus", "ulnaris"} else "")
        p.hinweise += h_na
    for k_s, s in enumerate(saetze):
        s = begriffe(s)
        if _uebung():
            if len(re.findall(r"(?<![a-zäöüß])" + _GRAD_WORT + r"(?![a-zäöüß])", s, re.I)) < 2:
                s = _BEIDE.sub("beidseits", s)   # „rechts und links geringgradig eingeengt“ (nerven-diagnose-n1)
            s = re.sub(r"\bLoge[\s-]+de[\s-]+Guyon[\s-]+(?:Kompressions)?syndrom", "Loge-de-Guyon-Syndrom", s, flags=re.I)
        # kaiscribe-diagnose-beschreibung-n4 (selbst üben RH82/RH84): „Zweitens …“ ist ein Steuerwort (eigener Punkt), nie
        # Befundtext – vorher stand „Zweitens hochgradige Ringband-Stenose …“ wörtlich als 3. Ergebnispunkt
        mo = _ORDINAL_ANFANG.match(s)
        if mo is not None and s[mo.end():].strip():
            s = s[mo.end():].strip()
            s = s[:1].upper() + s[1:]
            p.nummeriert = True
            p.start_keys.add(_satz_ende(s))
        elif k_s == 0:
            p.start_keys.add(_satz_ende(s))
        # n10 (Gutachter g6 RH67 03.12.): „Unauffälliger Befund am Nervus tibialis Nervus suralis links.“ – zwei Nerven
        # ohne „und“ (Diktat-Lücke) = „… am Nervus tibialis und Nervus suralis …“ (vorher fiel der N. suralis weg)
        s = _NERV_PAAR.sub(r"\1 und \2", s)
        s_orig = s
        mu = _UNAUF_KOPF.match(s)
        if mu is not None and _kopf_nerv(s[mu.end():]) is not None:
            s = s[mu.end():].rstrip(" .") + " unauffällig."
        if _REST.match(s.strip()):
            p.rest_unauffaellig = True
            continue
        mb2 = _BEFUND_AM.match(s) if s == s_orig else None   # n6 (RH18): „Unauffälliger Befund am Plexus brachialis
        n_am = _kopf_nerv(s[mb2.end():]) if mb2 is not None and _blockade_kopf(s) is None else None
        if n_am is not None:
            # kaiscribe-nervensono-n1-vm (echte Ordi-Befunde 2026): „Unveränderter Befund am Plexus brachialis links mit …“
            # gehört zum Plexus (vorher an den vorigen Abschnitt, z. B. N. peroneus, angehängt)
            _r, sd = _rest_nach_kopf(s[mb2.end():], n_am)
            if not sd and akt is not None and akt.nerv is not None and akt.nerv.id == n_am.id:
                sd = akt.seite
            finde_oder_neu("nerv", n_am, sd).saetze.append(s)
            continue
        eingriff, mb = _eingriff_kopf(s)
        if eingriff in ("botox", "intervention") or (eingriff == "blockade" and INTERVENTION in cas_v
                                                     and BLOCKADE not in cas_v and nerv_finden(s[mb.end():][:80]) is None):
            if eingriff == "blockade":
                eingriff = "intervention"        # usinter gebucht: „Ultraschall-gezielte Blockade am Ringband A1 IV links“
            nach = s[mb.end():]
            ziel, n = _ziel_finden(eingriff, nach)
            seite = seite_finden(nach[:120]) or seite_finden(s[:mb.start()])
            if not seite and akt is not None and n is not None and akt.nerv is not None and akt.nerv.id == n.id:
                seite = akt.seite
            gleich = next((x for x in p.abschnitte if x.art == "blockade" and x.eingriff == eingriff
                           and (not ziel or not x.ziel or x.ziel == ziel) and (not seite or not x.seite or x.seite == seite)),
                          None)
            if gleich is not None:                # „… Botulinumtoxin-Injektion des M. piriformis links durchgeführt.“
                gleich.ziel = gleich.ziel or ziel
                if seite and not gleich.seite:
                    gleich.seite, gleich.seite_aus = seite, "diktat"
                if _IE.search(nach) or re.search(r"\d\s*(?:ml|mg)\b|xylo|carbo|volon", nach, re.I):
                    gleich.medikamente = (gleich.medikamente + " " + nach).strip()
                akt = gleich
                continue
            a = Abschnitt(art="blockade", nerv=n, seite=seite, seite_aus="diktat" if seite else "", eingriff=eingriff,
                          ziel=ziel, ie_cas=cas_ie if eingriff == "botox" else "")
            if eingriff == "intervention":
                w = (mb.group(1) if mb.lastindex else "") or ""
                a.art_name = ("Hydrodissektion" if w.lower().startswith("hydro") else
                              "Cortison-Injektion" if re.match(r"(?:cortison|kortison|steroid)", w, re.I) else "Intervention")
            a.medikamente = nach.strip()
            a.saetze.append(s)
            a.vorab, vorab = vorab, []
            p.abschnitte.append(a)
            akt = a
            continue
        if mb is not None:
            nach = s[mb.end():]
            n = nerv_finden(nach[:80])
            vom_abschnitt = None
            if n is None and akt is not None and akt.nerv is not None and akt.art == "nerv":
                vom_abschnitt = akt              # „Blockade rechts, 2 ml …“ nach dem Diagnostik-Abschnitt des Nervs
            if vom_abschnitt is not None:
                n = vom_abschnitt.nerv
                rest = re.sub(r"^\s*(?:des|der|am)?\s*", "", nach)
                ms = re.match(r"\s*[,:;]?\s*" + _SEITE_RE.pattern + r"\s*[,:;]?\s*", rest, re.I)
                seite = seite_norm(ms.group(1)) if ms else vom_abschnitt.seite
                rest = rest[ms.end():] if ms else rest
            elif n is not None:
                n = Nerv(n.id, n.name, n.vorlage, n.start + mb.end(), n.ende + mb.end())
                rest, seite = _rest_nach_kopf(s, n)
                if not seite:
                    seite = seite_finden(s[:n.start])
            else:
                rest = re.sub(r"^\s*(?:des|der|am)?\s*", "", nach)
                ms = re.match(r"\s*" + _SEITE_RE.pattern + r"\s*[,:;]?\s*", rest, re.I)
                seite = seite_norm(ms.group(1)) if ms else ""
                rest = rest[ms.end():] if ms else rest
                if unbekannter_nerv(nach):
                    p.hinweise.append(NERV_UNKLAR.format(satz=s[:80]))
            if not seite and akt is not None and n is not None and akt.nerv is not None and akt.nerv.id == n.id:
                seite = akt.seite
            # kaiscribe-nervensono-n1-vm: dieselbe Blockade nochmals genannt („… Blockade des N. saphenus links
            # durchgeführt.“) = derselbe Abschnitt (vorher zwei gleiche Blockade-Abschnitte)
            gleich = next((x for x in p.abschnitte if x.art == "blockade" and x.eingriff == "blockade" and n is not None
                           and x.nerv is not None and x.nerv.id == n.id and (x.seite == seite or not seite or not x.seite)),
                          None)
            if gleich is None and n is None and not unbekannter_nerv(nach):
                bl = [x for x in p.abschnitte if x.art == "blockade" and x.eingriff == "blockade"]     # „Ultraschall-gezielte Blockade durchgeführt.“
                gleich = bl[-1] if len(bl) == 1 and (not seite or bl[-1].seite in ("", seite)) else None
            if gleich is not None:
                if seite and not gleich.seite:
                    gleich.seite, gleich.seite_aus = seite, "diktat"
                if re.search(r"\d\s*(?:ml|mg)\b|xylo|carbo|volon", rest, re.I):
                    gleich.medikamente = (gleich.medikamente + " " + rest).strip()
                akt = gleich
                continue
            a = Abschnitt(art="blockade", nerv=n, seite=seite, seite_aus="diktat" if seite else "")
            p.abschnitte.append(a)
            akt = a
            a.medikamente = (a.medikamente + " " + rest).strip()
            a.saetze.append(s)
            continue
        if _uebung() and akt is not None and akt.art == "nerv" and (_ast_von(s, akt) or _im_abschnitt(s_orig, akt, cas_v)):
            s = s_orig
            akt.saetze.append(s)                 # „Neurom der Nervi supraclaviculares.“ nach dem Plexus: Ast = dessen Absatz, kein neuer Nerv
            continue
        n = _kopf_nerv(s)
        if n is not None:
            rest, seite = _rest_nach_kopf(s, n)
            if not seite and akt is not None and akt.nerv is not None and akt.nerv.id == n.id and akt.art == "nerv":
                seite = akt.seite
            a = finde_oder_neu("nerv", n, seite)
            if _DIAGNOSE_WORT.search(s[n.start:n.ende]):
                a.saetze.append(s)               # Diagnose im Kopf („Karpaltunnelsyndrom rechts.“) = Befund-Satz
                continue
            _nw = set(re.findall(r"[a-zäöüß]{4,}", (n.name or "").lower()))
            while rest and rest.split()[0].lower().strip(",.") in _nw:   # n6 (RH18): „Plexus brachialis sowie …“ – der
                rest = rest.split(None, 1)[1] if len(rest.split()) > 1 else ""   # Rest des Nervennamens ist kein Befund
            if not rest:
                continue                         # nur „Nervus ulnaris rechts.“ – wählt den Abschnitt
            if not a.seite:                      # „Nervus ulnaris sowie seine Endäste rechts unauffällig.“
                sds = {seite_norm(m.group(1)) for m in _SEITE_RE.finditer(rest)}
                if len(sds) == 1:
                    a.seite, a.seite_aus = sds.pop(), "diktat"
            if _ist_unauffaellig(rest) or (re.match(r"(?:sowie|und)\b", rest, re.I) and re.search(
                    r"un[\s-]?auffällig\W*$", rest, re.I) and (not patho(rest) or s != s_orig)):
                # n6 (RH18): „Unauffälliger Befund am Plexus brachialis sowie am N. radialis, … links.“ – auch wenn ein
                # Nervenname ein Stichwort trägt, ist der Satz ein Unauffällig-Satz (vorher kaputt „Brachialis sowie …“)
                a.unauffaellig = True
                if _uebung() and n.vorlage and _ist_unauffaellig(rest) and not _nur_unauffaellig(rest, n):
                    a.saetze.append(s_orig)      # „N. medianus im Operationsgebiet unauffällig.“
                if re.match(r"(?:sowie|und)\b", rest, re.I) and re.search(r"\b(?:nerv\w*|n\.|rami|ramus|plexus)(?!\w)",
                                                                         rest, re.I):
                    a.unauff_satz = s_orig.strip()   # n5 (RH105): zweiter Nerv/Ast bleibt im Ergebnis (wörtlich)
                continue
            if _KOPFZEILE.match(s) and not patho(s) and not _UNAUF.search(rest):
                continue                         # Untersuchungs-Kopf (kein Befund) – kein Satz, kein Ergebnispunkt
            # „Nervus ulnaris rechts: im Sulcus verdickt“ → Rest; „Nervus ulnaris rechts im Sulcus verdickt“ → ganzer Satz
            if re.match(r"\s*(?:(?:rechts|links|re\.|li\.|beidseits|bds\.?)\s*)?[:,;–-]",
                        s[n.ende:], re.I):
                a.saetze.append(rest[0].upper() + rest[1:])
            elif n.start == 0 and n.vorlage != "" and not s.lower().startswith(("plexus", "n.", "nerv")):
                a.saetze.append(n.name + s[n.ende:])     # „Peronäus links …“ → „N. peroneus links …“
            else:
                a.saetze.append(s)
            continue
        if akt is None and geruest_teile is not None and patho(s) and len(cas_v) == 1 \
                and (not _EIGENE_STRUKTUR.search(s) or _nur_kennmuskel(s, cas_v) or _nerv_vor_struktur(s)):
            # kaiscribe-gelerntes-einbauen-n2: erster Satz ohne Nerv im Kopf („Druckläsion des N. radialis am Oberarm …“,
            # „Druckläsion am Oberarm.“) – der ausgeschriebene Nerv bzw. der eine gebuchte Nerv ist gemeint
            n3 = nerv_finden(s) if re.search(r"(?<![a-zäöüß])(?:nervus|n\.)\s*[a-zäöüß]", s, re.I) else None
            if n3 is None and nerv_finden(s) is None and not unbekannter_nerv(s):
                n3 = next((Nerv(i, name, v) for i, name, v, _rx in _NERV_RE if v in cas_v), None)
            if n3 is not None:
                finde_oder_neu("nerv", n3, seite_finden(s)).saetze.append(s)
                continue
        if akt is None and not _nur_fuell(s.rstrip(".")) and not nur_eingriff and regeln_0101():
            # Georg 01.01.2027 (11a): der am Anfang genannte bzw. der eine gebuchte Nerv gilt, auch wenn die Ansage davor nicht verstanden ist
            n3 = nerv_finden(s) if re.search(r"(?<![a-zäöüß])(?:nervus|nervi|n\.|plexus)\s*[a-zäöüß]", s, re.I) else None
            if n3 is None and nerv_finden(s) is None and not unbekannter_nerv(s) and len(cas_v) == 1 and not _EIGENE_STRUKTUR.search(s) and not _ist_unauffaellig(s):
                n3 = next((Nerv(i, name, v) for i, name, v, _rx in _NERV_RE if v in cas_v), None)
            if n3 is not None:
                finde_oder_neu("nerv", n3, seite_finden(s)).saetze.append(s)
                continue
        wort = unbekannter_nerv(kopf(s, 4))
        if wort and not nerv_finden(kopf(s, 4)):
            a = Abschnitt(art="unbekannt", roh=s)
            a.saetze.append(s)
            p.abschnitte.append(a)
            p.hinweise.append(NERV_UNKLAR.format(satz=s[:80]))
            akt = a
            continue
        if akt is None:
            if _nur_fuell(s.rstrip(".")):
                continue                         # „Hochauflösende Nervensonographie.“
            if nur_eingriff:
                vorab.append(s)
                continue
            if geruest_teile and _ist_unauffaellig(s):
                continue                         # „Unauffälliger Befund.“ bestätigt nur das Gerüst (n2-übung 17.12.2026:
                #                                  vorher eigener Abschnitt „Hochauflösende Nervensonographie“ = doppelter Kopf)
            a = Abschnitt(art="unbekannt", roh=s)
            a.saetze.append(s)
            p.abschnitte.append(a)
            if _EIGENE_STRUKTUR.search(s) and nerv_finden(s) is None:
                a.struktur = a.vor_nerv = True   # n9 (Gutachter g5 RH82/RH98): kein Nerv – keine Nerv-Prüfzeile
            else:
                p.hinweise.append(NERV_UNKLAR.format(satz=s[:80]))
            akt = a
            continue
        if mo is not None and akt.art == "nerv" and _EIGENE_STRUKTUR.search(s) and nerv_finden(s) is None \
                and not _ist_unauffaellig(s) and patho(s) and not _EINGRIFF.search(s):
            # n9 (Gutachter g5 RH84): „Zweitens hochgradige Ringband-Stenose A1 I links.“ nach dem Medianus ist eine eigene
            # Untersuchung (Sehne/Ringband), nicht Teil der Nerv-Beschreibung
            a = Abschnitt(art="unbekannt", roh=s, struktur=True)
            a.saetze.append(s)
            p.abschnitte.append(a)
            akt = a
            continue
        if akt.art == "blockade" and not akt.saetze[1:] and (re.search(r"\d\s*(?:ml|milliliter|mg)\b|xylo|carbo|volon|"
                                                                         r"lidocain|ropivacain|triam|dexa", s, re.I)
                                                               or (akt.eingriff == "botox" and _IE.search(s))):
            akt.medikamente = (akt.medikamente + " " + s).strip()
            akt.saetze.append(s)
            continue
        if akt.art == "blockade" and akt.nerv is not None and patho(s) and not _EINGRIFF.search(s):
            # kaiscribe-nervensono-n1-vm (echte Ordi-Befunde 2026: „Blockade des N. suralis links. Kleines Endneurom …“):
            # ein Befund-Satz nach dem Blockade-Satz ist Diagnostik des Nervs → Nerv-Abschnitt (Ergebnis), vorher stand er
            # im Blockade-Text und das Ergebnis des Nervs fehlte
            n2 = nerv_finden(s) or akt.nerv
            sd2 = seite_finden(s) or akt.seite
            bl = akt
            ziel = finde_oder_neu("nerv", n2, sd2 if sd2 != "beidseits" else akt.seite)
            if p.abschnitte.index(ziel) > p.abschnitte.index(bl):          # Diagnostik vor die Blockade
                p.abschnitte.remove(ziel)
                p.abschnitte.insert(p.abschnitte.index(bl), ziel)
            ziel.saetze.append(s)
            akt = bl
            continue
        if akt.art == "nerv" and _ist_unauffaellig(s):
            akt.unauffaellig = True
            if _uebung() and akt.nerv.vorlage and not _nur_unauffaellig(s, akt.nerv):
                akt.saetze.append(s)
            continue
        if akt.art == "nerv" and _uebung():
            # kaiscribe-nerven-diagnose-n1: „Kompression des N. ulnaris im Sulcus.“ nach dem N. medianus = Abschnitt des N. ulnaris;
            # „Links wird der Nerv …“ nach dem rechten Nerv = Abschnitt links
            mg = _BEFUND_DES_NERVS.match(s)
            n4 = nerv_finden(s[mg.end(1):]) if mg is not None else None
            sd4 = {seite_norm(m.group(1)) for m in _SEITE_RE.finditer(s)}
            sd4 = sd4.pop() if len(sd4) == 1 else ""
            if n4 is not None and n4.id != akt.nerv.id:
                finde_oder_neu("nerv", n4, sd4)
            elif sd4 in ("rechts", "links") and akt.seite in ("rechts", "links") and sd4 != akt.seite and akt.seite_aus != "cas" \
                    and not _EIGENE_STRUKTUR.search(re.sub(r"(?:ligament\w*|lig\.)\s*carpi", "", s, flags=re.I)):
                finde_oder_neu("nerv", akt.nerv, sd4)
        akt.saetze.append(s)
    nerven = [a for a in p.abschnitte if a.art == "nerv"]
    if _uebung():
        for a in nerven:                         # „… rechts geringgradig, links hochgradig eingeengt“ = beide Seiten diktiert
            if a.seite != "beidseits" and any(_grad_je_seite(s) or antworten() and _mass_je_seite(s) for s in a.saetze) \
                    and not any(b is not a and b.nerv.id == a.nerv.id for b in nerven):
                a.seite, a.seite_aus = "beidseits", "diktat"
    if len(nerven) == 1:
        # n9 (Gutachter g5 RH82): Befund ohne Nerv VOR dem einzigen Nerv („Deutliche Verdickung des Tractus iliotibialis …
        # Zweitens unauffälliger Befund am N. peroneus links.“) gehört in dessen Abschnitt (Georg) – kein eigener
        # Abschnitt „Hochauflösende Nervensonographie“
        for a in [x for x in p.abschnitte if x.vor_nerv and p.abschnitte.index(x) < p.abschnitte.index(nerven[0])]:
            nerven[0].saetze = a.saetze + nerven[0].saetze
            p.abschnitte.remove(a)
    for x in vorab:                              # kein Eingriff diktiert: wie bisher (Diktat wörtlich + Prüfzeile)
        a = Abschnitt(art="unbekannt", roh=x)
        a.saetze.append(x)
        p.abschnitte.append(a)
        p.hinweise.append(NERV_UNKLAR.format(satz=x[:80]))
    for sd, reg in angaben or ():                # „Es betrifft den Plexus brachialis rechts“ (nerven-diagnose-n3): Seite der Untersuchung
        n5 = nerv_finden(reg) if reg else None
        for a in p.abschnitte:
            if sd and a.art in ("nerv", "blockade") and not a.seite and (n5 is None or a.nerv is not None and a.nerv.id == n5.id):
                a.seite, a.seite_aus = sd, "diktat"
    # Seite: CAS, wenn nicht diktiert (nur bei EINER Seite im CAS); sonst Prüfzeile
    for a in p.abschnitte:
        if a.art in ("nerv", "blockade") and not a.seite and cas_seite in ("rechts", "links", "beidseits"):
            a.seite, a.seite_aus = cas_seite, "cas"
    # beidseits → je Seite ein Abschnitt (Sätze mit nur einer Seite nur dort)
    neu = []
    for a in p.abschnitte:
        if a.art == "nerv" and a.seite == "beidseits":
            for sd in ("rechts", "links"):
                b = Abschnitt(art="nerv", nerv=a.nerv, seite=sd, unauffaellig=a.unauffaellig, seite_aus=a.seite_aus)
                for s in a.saetze:
                    je = (antworten() and _mass_je_seite(s) or _grad_je_seite(s)) if _uebung() else None
                    if je:
                        b.saetze.append(je[sd])
                        continue
                    for teil in _seiten_teile(s):
                        ts = seite_finden(teil)
                        if ts in ("", "beidseits", sd):
                            # „Karpaltunnelsyndrom beidseits.“ → je Seite „… rechts.“/„… links.“ (vorher zweimal „beidseits“
                            # im Ergebnis; kaiscribe-nervensono-n1-vm, echte Ordi-Befunde)
                            b.saetze.append(_ohne_seite(teil, sd) if ts == sd else
                                            _SEITE_RE.sub(sd, teil, count=1) if ts == "beidseits" else teil)
                if any(seite_finden(t) == sd and _ist_unauffaellig(_ohne_seite(t, sd)) for s in a.saetze
                       for t in _seiten_teile(s)):
                    b.unauffaellig = True
                    b.saetze = [x for x in b.saetze if not _ist_unauffaellig(x)]
                neu.append(b)
        else:
            neu.append(a)
    p.abschnitte = neu
    return p


_GRAD_WORT = (r"(?:(?:gering|mäßig|mittel|hoch|leicht)-?\s+bis\s+)?(?:gering|mäßig|mässig|mittel|hoch|leicht|schwer|stark|deutlich|diskret|minimal|"
              r"marginal|ausgeprägt|beginnend)(?:gradig)?(?:e[nrsm]?)?")
_BEFUND_DES_NERVS = re.compile(r"^((?:" + _GRAD_WORT + r"\s+)?(?:druckläsion|kompression|einengung|einklemmung|verdickung|auftreibung|schwellung)\s+"
                               r"(?:des|vom)\s+(?:(?:rechten|linken)\s+)?)(?:nervus|n\.)\s", re.I)
_JE_SEITE = re.compile(r"\b(rechts|links)\s+(" + _GRAD_WORT + r")\s*,?\s*(?:und\s+|sowie\s+|,\s*)?\s*(rechts|links)\s+(" + _GRAD_WORT + r")(?![a-zäöüß])", re.I)
_JE_SEITE_LANG = re.compile(r"\b(rechts|links)\b((?:(?!\b(?:rechts|links)\b)[^.;])*?)\s+(" + _GRAD_WORT + r")\s*,?\s*(?:und\s+|sowie\s+)?\s*"
                            r"(rechts|links)\s+(" + _GRAD_WORT + r")(?=\s+[a-zäöüß])", re.I)
_BEIDE = re.compile(r"\b(?:rechts\s+(?:und|sowie|wie)\s+links|links\s+(?:und|sowie|wie)\s+rechts)\b", re.I)
_JE_SEITE_DIAG = re.compile(r"^\W*(" + _GRAD_WORT + r")\s+(.+?)\s+(rechts|links)\s*,?\s*(?:und\s+|sowie\s+)?(" + _GRAD_WORT + r")(?:\s+(.+?))?\s+(rechts|links)\W*$", re.I)


_MASS = r"\d+(?:[.,]\d+)?\s*(?:mm²|cm²|mm|cm)(?:\s*\((?:Normwert|Norm)[^)]*\))?"
_MASS_JE_SEITE = (re.compile(r"(?P<a>" + _MASS + r")\s+(?P<sa>rechts|links)\s*,?\s*(?:und|sowie|bzw\.)?\s*(?:mit\s+)?(?P<b>" + _MASS + r")\s+(?P<sb>rechts|links)\b", re.I),
                  re.compile(r"\b(?P<sa>rechts|links)\s+(?:mit\s+)?(?P<a>" + _MASS + r")\s*,?\s*(?:und|sowie|bzw\.)?\s*(?P<sb>rechts|links)\s+(?:mit\s+)?(?P<b>" + _MASS + r")", re.I))


def _seiten_klar(saetze):
    """kaiscribe-nerven-antworten-n1: „Rechtsseitig zeigt sich …“ = „Rechts …“ (stand vorher auch im linken Nerv); „(Normwert < 24 mm²).“ gehört
    zum Satz davor."""
    aus = []
    for s in saetze:
        s = re.sub(r"(?<![a-zäöüß])(rechts|links)seitig(?![a-zäöüß])", r"\1", s, flags=re.I)
        if aus and re.fullmatch(r"\((?:Normwert|Norm)[^)]*\)\.?", s.strip(), re.I):
            if not re.search(r"norm", aus[-1], re.I):
                aus[-1] = f"{aus[-1].rstrip(' .')} {s.strip().rstrip('.')}."
            continue
        aus.append(s)
    return aus


def _mass_je_seite(satz):
    """„… mit 32 mm² links und 25 mm² rechts.“ → je Seite der Satz mit ihrem Maß (vorher stand der Satz nur links, rechts fehlte er)."""
    for rx in _MASS_JE_SEITE:
        m = rx.search(satz)
        if m is not None and m.group("sa").lower() != m.group("sb").lower() and not _SEITE_RE.search(satz[:m.start()] + " " + satz[m.end():]):
            mit = "mit " if re.match(r"(?:rechts|links)\s+mit\b", m.group(0), re.I) else ""
            return {m.group(x).lower(): satz[:m.start()] + mit + m.group(w) + satz[m.end():] for x, w in (("sa", "a"), ("sb", "b"))}
    return None


def _grad_je_seite(satz):
    """Je Seite ein eigener Grad in einem Satz → {„rechts“: Satz, „links“: Satz} (ohne Seite, die steht im Titel) oder None."""
    m = _JE_SEITE.search(satz or "")
    if m is not None and m.group(1).lower() != m.group(3).lower():
        aus = {}
        for k in (1, 3):
            t = " ".join((re.sub(r"\s*\bbeidseits\b", "", satz[:m.start()]) + m.group(k + 1).lower() + satz[m.end():]).split())
            aus[m.group(k).lower()] = t[:1].upper() + t[1:]
        return aus
    m = _JE_SEITE_LANG.search(satz or "")        # „N. medianus rechts wird … geringgradig, links hochgradig eingeengt.“
    if m is not None and m.group(1).lower() != m.group(4).lower():
        vor, nach = satz[:m.start()], satz[m.end():]
        aus = {m.group(k).lower(): " ".join(f"{vor}{m.group(2)} {m.group(g).lower()}{nach}".split()) for k, g in ((1, 3), (4, 5))}
        return {k: re.sub(r"^[,:\s]+", "", t)[:1].upper() + re.sub(r"^[,:\s]+", "", t)[1:] for k, t in aus.items()}
    m = _JE_SEITE_DIAG.match(satz or "")
    if m is not None and m.group(3).lower() != m.group(6).lower() and (not m.group(5) or m.group(5).lower() in m.group(2).lower()
                                                                       or m.group(2).lower() in m.group(5).lower()):
        return {m.group(3).lower(): f"{m.group(1)[:1].upper() + m.group(1)[1:]} {m.group(2)}.",
                m.group(6).lower(): f"{m.group(4)[:1].upper() + m.group(4)[1:]} {m.group(2)}."}
    return None


def _seiten_teile(satz):
    """„Rechts verdickt, links unauffällig.“ → [„Rechts verdickt.“, „Links unauffällig.“] (nur, wenn jede Hälfte eine
    eigene Seite nennt), sonst [satz]."""
    teile = re.split(r",\s*(?:und\s+)?|\s+und\s+(?=(?:rechts|links|re\.|li\.)\b)|;\s*", satz)
    if len(teile) > 1 and sum(1 for t in teile if seite_finden(t) in ("rechts", "links")) >= 2:
        out = []
        for t in teile:
            t = t.strip().rstrip(".")
            if t:
                out.append(t[0].upper() + t[1:] + ".")
        return out
    return [satz]


def _ohne_seite(teil, sd):
    if antworten():                              # „Links zeigt sich im Bereich …“ → „Es zeigt sich im Bereich …“
        teil = re.sub(r"^\s*(?:rechts|links)\s+(?=(?:zeig|find|stell)\w*\s+sich\b|besteht\b)", "Es ", teil, flags=re.I)
    t = re.sub(r"^\s*(?:auf\s+der\s+)?(?:rechts|links|re\.|li\.)\s*[:,]?\s*", "", teil, flags=re.I).strip()
    return (t[0].upper() + t[1:]) if t else teil


# ───────────────────────────── CAS ─────────────────────────────
def nerv_leistung(l):
    v = (getattr(l, "vorlage", None) if not isinstance(l, dict) else l.get("vorlage")) or ""
    return v in ALLGEMEIN_VORLAGEN or v in EINGRIFF_VORLAGEN or v in {x[2] for x in NERVEN}


def leer_beim_oeffnen(l, kuerzel=None):
    """Allgemeine Nervensono-Leistung (usnerv/hnus/usnervkoch) → beim Öffnen kein Text."""
    if not an(kuerzel):
        return False
    v = (getattr(l, "vorlage", None) if not isinstance(l, dict) else l.get("vorlage")) or ""
    return v in ALLGEMEIN_VORLAGEN


def aktiv(cas, kuerzel=None):
    """Nerven-Weg: CAS-Auftrag, dessen Untersuchungen alle Nervensono/Blockade sind (mindestens eine)."""
    if not an(kuerzel) or cas is None:
        return False
    alle = [l for l in getattr(cas, "alle", []) or [] if getattr(l, "vorlage", None)]
    return bool(alle) and all(nerv_leistung(l) for l in alle)


def diktat_ist_nerv(diktat, kuerzel=None):
    """Ohne CAS: Diktat beginnt mit einem Nerv/einer Blockade und hat ≥ 2 Abschnitte oder eine Blockade (ein einzelner
    Nerv ohne CAS bleibt beim bisherigen Weg)."""
    if not an(kuerzel):
        return False
    s = _satz_zerlegen(diktat)
    if not s:
        return False
    erster = s[0]
    if _kopf_nerv(erster) is None and _blockade_kopf(erster) is None:
        return False
    p = planen(diktat)
    return len([a for a in p.abschnitte if a.art != "unbekannt"]) >= 2 or any(a.art == "blockade" for a in p.abschnitte)


# ───────────────────────────── Abschnitt-Texte ─────────────────────────────
def _vorlage_body(templates, key):
    t = (templates or {}).get(key) or {}
    body = t.get("body") or ""
    zeilen = body.split("\n")
    if zeilen and zeilen[0].strip() == (t.get("display_name") or "").strip().rstrip(":"):
        zeilen = zeilen[1:]
    return "\n".join(zeilen).strip()


def titel(a, templates):
    sd = (" " + a.seite) if a.seite else ""
    if a.art == "blockade" and a.eingriff == "botox":
        if a.nerv is not None:
            return f"Ultraschall-gezielte perineurale Botulinumtoxin-Injektion um den {a.nerv.name}" + sd
        return "Ultraschall-gezielte Botulinumtoxin-Injektion" + (f" des {a.ziel}" if a.ziel else "") + sd
    if a.art == "blockade" and a.eingriff == "intervention":
        z = a.ziel or (a.nerv.name if a.nerv else "")
        if z and not re.match(r"(?:am|an|in|im|des|der|um)\b", z, re.I):
            z = ("am " if a.nerv is None else "des ") + z
        return f"Ultraschall-gezielte {a.art_name or 'Intervention'}" + (f" {z}" if z else "") + sd
    if a.art == "blockade":
        return BLOCKADE_TITEL + (f" des {a.nerv.name}" if a.nerv else "") + sd
    if a.art == "unbekannt" and a.struktur:
        sds = {seite_finden(x) for x in a.saetze} - {""}
        sd_ = sds.pop() if len(sds) == 1 else ""          # RH103: rechts UND links → Titel ohne Seite
        return "Hochauflösende Sonographie" + ((" " + sd_) if sd_ in ("rechts", "links", "beidseits") else "")
    if a.art == "unbekannt":
        return "Hochauflösende Nervensonographie"
    if a.nerv.vorlage:
        dn = ((templates or {}).get(a.nerv.vorlage) or {}).get("display_name") or ""
        dn = dn.strip().rstrip(":")
        return (dn or f"Hochauflösende Sonographie des {a.nerv.name}") + sd
    return f"Hochauflösende Sonographie des {a.nerv.name}" + sd


def _name_ergebnis(a):
    return a.nerv.name if a.nerv else "Nerv"


# Diagnose → Beschreibung (Vorlagen-Wortlaut verneint; der diktierte Satz kommt an die Stelle des ersten Normalsatzes)
# (Diagnose-Muster, Nerv-Id, Normalsätze der Vorlage, die ihr widersprechen)
DIAGNOSEN = [
    (r"karpal\s?tunnel|carpal\s?tunnel|\bkts\b|\bcts\b(?![\s-]*release)", "medianus",
     [r"Unauffällige Darstellung des Karpaltunnels\.", r"Der Nervus medianus wird nicht durch das Ligamentum carpi "
      r"transversum eingeengt\.", r"Die Querschnittsfläche \(CSA\) des N\. medianus an seiner dicksten Stelle[^.]*?"
      r"(?:\([^)]*\))?\."],
     "Der Nervus medianus wird durch das Ligamentum carpi transversum eingeengt."),
    (r"pronator[\s-]*teres", "medianus",
     [r"Anatomisch regelrechter Verlauf des Nervs am Musculus pronator teres[^.]*\."], ""),
    (r"sulcus[\s-]+(?:nervi[\s-]+)?ulnaris[\s-]*syndrom|kubital\s?tunnel|cubital\s?tunnel|\bsus\b|"
     r"(?:im|am)\s+sulcus|sulcus\s+(?:nervi\s+)?ulnaris", "ulnaris",
     [r"Anatomisch regelrechter Verlauf des Nervs am Sulcus nervi ulnaris[^.]*?(?:\([^)]*\))?\.",
      r"Kein Nachweis einer Nervenkompression am medialen Septum intermusculare oder am Osborne Ligament[^.]*?(?:\([^)]*\))?\.",
      r"Die Osborne Faszie/das Retinaculum unauffällig\."], ""),
    (r"luxation|subluxation|schnapp", "ulnaris",
     [r"Kein Nachweis eines Schnappens des Nervs über den Epicondylus medialis humeri bei Ellbogenflexion\.",
      r"Anatomisch regelrechter Verlauf des Nervs am Sulcus nervi ulnaris[^.]*?(?:\([^)]*\))?\."], ""),
    (r"guyon", "ulnaris",
     [r"In der Loge de Guyon unauffällige Darstellung des Nervs[^.]*?(?:\([^)]*\))?\.",
      r"Kein Nachweis einer sekundären Affektion des Nervs\."], ""),
    (r"supinator|frohse", "radialis",
     [r"Kein Nachweis einer höhergradigen Auftreibung des Nervs an der Frohse-Arkade\.",
      r"Beim Verlauf durch den M\. supinator keine Auffälligkeiten\."], ""),
    (r"wartenberg|r(?:amus|\.)\s*superficialis", "radialis",
     [r"Der Ramus superficialis lässt sich bis nach distal verfolgen\. Dieser zeigt über seinen gesamten Verlauf keine "
      r"Auffälligkeiten\.", r"Kein Nachweis eines Wartenberg-Syndroms\."], ""),
    (r"sulcus\s+(?:n(?:ervi|\.)\s+)?radialis|oberarm", "radialis",
     [r"Am gesamten Oberarm regelrechtes Kaliber des N\. radialis[^.]*?(?:\([^)]*\))?\."], ""),
    # kaiscribe-gelerntes-einbauen-n2: Auffälligkeit des Nervs selbst am Unterarm widerspricht dem Unterarm-Normalsatz
    *[(r"^(?=.*unterarm)(?=.*(?:auftreib|verdick|läsion|dehiszenz|neurom|kalib|kompression)).*", _i,
       [r"Am gesamten Unterarm ebenso regelrechtes Kaliber des N\. " + _i + r"[^.]*\."], "") for _i in ("medianus", "ulnaris")],
    (r"tarsal\s?tunnel", "tibialis",
     [r"Am posterioren Tarsaltunnel stellt sich der N\. tibialis regelrecht dar\.", r"Der Nerv misst hier [^.]*?"
      r"(?:\([^)]*\))? und ist demzufolge normbreit\.", r"Kein Nachweis einer sekundären Nervenaffektion\."], ""),
    (r"fibula(?:kopf|köpfchen)?|collum\s+fibulae|fibulaköpfchen|fibulahals", "peroneus",
     [r"Der Nervus peroneus zeigt einen unauffälligen Verlauf vom Abgang aus dem N\. ischiadicus bis distal des Collum "
      r"fibulae[^.]*?(?:\([^)]*\))?\."], ""),
    (r"piriformis", "ischiadicus",
     [r"Der N\. ischiadicus zeigt am Foramen infrapiriforme ein seitensymmetrisches Kaliber\.",
      r"Kein Nachweis einer Muskelhypertrophie\."], ""),
    # n9 (Gutachter g5 RH80 14.12.): diktierter VERLAUF über/an der Spina/ASIS widerspricht auch dem Verlaufs-Normalsatz
    (r"(?:verlauf|verläuft)[^.]*(?:asis|spina\s+iliaca)", "cfl",
     [r"Der (?:Nervus|N\.) (?:femoris cutaneus|cutaneus femoris) lateralis verläuft [^.]*?(?:medial|lateral) der ASIS\.",
      r"Kein Nachweis eines Nerven-Knochenkontaktes\.", r"Der Nerv zeigt auf Höhe der ASIS ein seitensymmetrisches "
      r"Kaliber und ist nicht verdickt\."], ""),
    (r"meralgi|asis|spina\s+iliaca", "cfl",
     [r"Kein Nachweis eines Nerven-Knochenkontaktes\.", r"Der Nerv zeigt auf Höhe der ASIS ein seitensymmetrisches "
      r"Kaliber und ist nicht verdickt\."], ""),
    (r"atroph|denervation|faszikulation", "*",
     [r"Die (?:Thenar|Hypothenar)muskulatur[^.]*?(?:ohne Nachweis einer Echogenitätssteigerung|seitensymmetrisch)[^.]*\.",
      r"Die [^.]*?muskulatur seitensymmetrisch ohne Nachweis einer Echogenitätssteigerung[^.]*\.",
      r"Der M\. [^.]*?seitensymmetrisch[^.]*Atrophie\."], ""),
    (r"neurom", "*", [r"Kein Nachweis eines Neuroms[^.]*\."], ""),
]
_PATHO_NERV = re.compile(r"verdick|auftreib|aufgetrieben|schwell|kompression|komprimiert|eingeengt|einengung|engpass|"
                         r"neurom|ödem|vergrößer|erhöht|hypoechogen|hyperäm|läsion|neuritis|irritation|luxation|instabil|"
                         r"kaliberschwank|kalibersprung|neuropath|syndrom|atroph|denervation|faszikulation|narbe|"
                         r"verwachs|verlagert|schnapp|zyste|ganglion|raumforder|tumor|schwannom|sanduhr|meralgi|"
                         r"status post|zustand nach|release|tinel|pathologisch|auffällig|affektion|\b(?:cts|kts|sus|tos)\b|"
                         r"stenose|tendovaginitis|tendinose|bursitis|erguss|ruptur|narbig|verzug|dehiszenz|echoreich|hyperechogen|"
                         r"echogenitätssteig|verfett", re.I)
_PATHO_UEBUNG = re.compile(r"kontinuitätsunterbrech|unterbrochen|durchtrenn|abriss|abgerissen|ausriss|axonotmes|neur[ao]prax|neurotmes|hämatom|ummantel|"
                           r"abgeflacht|abflachung|konflikt|motilitätsstör|druckläsion|kontakt\w*\s+zum\s+knochen|(?<!kein )knochenkontakt|direkt\s+über\s+(?:die|der)\s+(?:asis|spina)|"
                           r"(?:(?:in)?direkte\w*\s+(?:(?:oder|und|sowie|bzw\.)\s+(?:in)?direkte\w*\s+)?)?(?:leisten|schenkel|femoral|inguinal)?-?hernie", re.I)       # nerven-diagnose-n3, nur Übung
_VERNEINT = re.compile(r"(?:\bkein\w*|\bohne|\bnicht|frei von|ausschluss)\b[^.;]{0,40}$", re.I)


def krank(satz):
    """Nur die Nerven-Stichwörter, nicht verneint („Der N. ulnaris im Sulcus regelrecht.“ → False)."""
    s = (satz or "").replace("unauffällig", "").replace("Unauffällig", "")
    return any(not _VERNEINT.search(s[:m.start()]) for rx in (_PATHO_NERV, _PATHO_UEBUNG) for m in rx.finditer(s))


def patho(satz):
    """Diktierter Satz ist ein Befund fürs Ergebnis (Nerven-Pathologie oder Diagnose, nicht verneint)."""
    s = (satz or "").replace("unauffällig", "").replace("Unauffällig", "")
    for m in _PATHO_NERV.finditer(s):
        if not _VERNEINT.search(s[:m.start()]):
            return True
    if _uebung() and any(not _VERNEINT.search(s[:m.start()]) for m in _PATHO_UEBUNG.finditer(s)):
        return True
    if _uebung() and re.search(r"musk\w*\s+(?:beidseits\s+)?seitensymmetrisch[\s.]*$", s, re.I):
        return False                      # „Die Hypothenarmuskulatur seitensymmetrisch.“ sagt nichts Krankhaftes
    try:
        import normalgeruest as ng   # noqa: PLC0415
        return ng.ergebnisrelevant(satz)
    except Exception:                 # noqa: BLE001
        return False


def _diagnose_einsetzen(body, nerv_id, saetze):
    """Diagnose → Beschreibung: widersprechende Normalsätze der Vorlage weg, der diktierte Satz an die Stelle des ersten
    (ein reiner Diagnose-Satz bekommt davor den verneinten Vorlagen-Satz, z. B. KTS). → (body, eingesetzte Sätze)."""
    rest = list(saetze)
    eingesetzt = []
    for muster, nid, normal, beschreibung in DIAGNOSEN:
        if nid not in ("*", nerv_id):
            continue
        treffer = [s for s in rest if re.search(muster, s, re.I) and patho(s)]
        if not treffer:
            continue
        stellen = []
        for n in normal:
            m = re.search(n, body)
            if m:
                stellen.append((m.start(), m.end()))
        if not stellen:
            continue
        stellen.sort()
        neu_text = " ".join(treffer)
        if beschreibung and not any(re.search(r"ligamentum carpi|eingeengt|komprim|kompression", s, re.I)
                                    for s in treffer) \
                and not all(re.search(r"(?:vor|proximal|distal)\s+(?:dem|des|vom)\s+(?:k|c)arpal", s, re.I) for s in treffer):
            neu_text = beschreibung + " " + neu_text
        out, pos = [], 0
        for k, (a, e) in enumerate(stellen):
            out.append(body[pos:a])
            if k == 0:
                out.append(neu_text)
            pos = e
        out.append(body[pos:])
        body = re.sub(r"[ \t]{2,}", " ", "".join(out))
        body = re.sub(r" +\n", "\n", body)
        eingesetzt += treffer
        rest = [s for s in rest if s not in treffer]
    return body, eingesetzt


# Vorlage N. saphenus (kaiscribe-nerven-antworten-n1, Georg 01.01.2027: „kannst du gerne bauen“) – ENTWURF, von Georg noch nicht bestätigt.
# Im Code statt in templates.json, weil die Ordi dieselbe Datei liest. Satzbau aus Georgs Saphenus-Befunden; Hautnerv: kein Muskelabsatz, kein Normwert.
SAPHENUS = (
    "Darstellung des N. saphenus vom Abgang aus dem N. femoralis bis zum Innenknöchel inklusive des Ramus infrapatellaris.\n\n"
    "Im Adduktorenkanal zwischen M. sartorius und M. vastus medialis stellt sich der N. saphenus regelrecht dar.\n\n"
    "Der Ramus infrapatellaris verläuft vom distalen Oberschenkel zum medialen Knie und stellt sich unauffällig dar. Kein Nachweis eines Neuroms des Ramus infrapatellaris.\n\n"
    "Am Unterschenkel ist der N. saphenus entlang der V. saphena magna bis zum Innenknöchel in unauffälliger Weise darstellbar. Entlang der Endäste keine Auffälligkeiten.")


def _vorlage_antworten(a, body):
    """Textänderungen nach Georgs Antworten, hinter dem Schalter: R. dorsalis n. ulnaris ca. 7 bis 8 cm (Botte: 8,3 cm; Kim 2018, mus.25959:
    7,0 ± 1,0 cm), N. saphenus mit eigener Vorlage, übrige Nerven ohne Vorlage ein freier Absatz (nur das Diktat)."""
    if a.nerv is None or not eigene_texte():
        return body
    if a.nerv.vorlage:
        return body.replace("ca. 5 cm oberhalb des Os pisiforme", "ca. 7 bis 8 cm oberhalb des Os pisiforme") if a.nerv.id == "ulnaris" else body
    if a.nerv.id == "saphenus":
        return SAPHENUS
    return f"Der {a.nerv.name} unauffällig." if a.unauffaellig and not a.saetze else ""


def karte_id(nerv):
    """Nerv → Schlüssel der Nervenkarte; Nerven ohne Vorlage: „frei“ (ein Absatz)."""
    return nerv.id if nerv.vorlage or nerv.id == "saphenus" or not eigene_texte() else "frei"


def _blockade_medikamente(text):
    """„2 ml Xylonest 1 %, 1 ml Carbostezin und 1 ml Volum A“ → ["2 ml Xylonest (1%)", "1 ml Carbostesin (0,5%)",
    "1 ml Volon A"] – nur Diktiertes, STT-Schreibweisen korrigiert (Regel 3ae)."""
    t = " " + (text or "") + " "
    t = re.sub(r"carbo\s?st(?:e|ä)(?:z|s)in", "Carbostesin", t, flags=re.I)
    t = re.sub(r"xylo\s?n(?:e|ä)st", "Xylonest", t, flags=re.I)
    t = re.sub(r"volum\s*a\b|volon\s*a\b", "Volon A", t, flags=re.I)
    t = re.sub(r"milliliter", "ml", t, flags=re.I)
    t = re.sub(r"(\d)\s*,\s*(\d)", r"\1,\2", t)
    out = []
    zahl = r"(\d+(?:[.,]\d+)?|ein(?:en)?|zwei|drei|vier|fünf|einem|halben)"
    for name, zusatz in (("Xylonest", " (1%)"), ("Carbostesin", " (0,5%)")):
        m = re.search(zahl + r"\s*ml\s+(?:\w+\s+)?" + name + r"(?:\s*\(?\d+(?:[.,]\d+)?\s*%\)?|\s+(?:ein|1|0,5|null\s+komma\s+fünf)\s*prozent)?",
                      t, re.I)
        m2 = None if m else re.search(name + r"(?:\s*\(?\d+(?:[.,]\d+)?\s*%\)?)?\s*(?:,\s*)?" + zahl + r"\s*ml", t, re.I)
        if m or m2:
            menge = (m or m2).group(1)
            out.append((t.find((m or m2).group(0)), f"{_zahl(menge)} ml {name}{zusatz}"))
            t = t.replace((m or m2).group(0), " " * len((m or m2).group(0)), 1)
        elif re.search(name, t, re.I):
            out.append((t.lower().find(name.lower()), f"[X] ml {name}{zusatz}"))
            t = re.sub(name + r"(?:\s*\(?\d+(?:[.,]\d+)?\s*%\)?)?", " ", t, count=1, flags=re.I)
    # weitere Medikamente (Kortison u. ä.) wörtlich mit Menge
    for m in re.finditer(r"(\d+(?:[.,]\d+)?\s*(?:ml|mg))\s+([A-ZÄÖÜa-zäöü][\wäöüß-]*(?:\s+(?:A|\d+\s*mg))?)", t):
        if m.group(2).lower() in ("xylonest", "carbostesin", "und", "sowie", "mit"):
            continue
        out.append((m.start(), f"{m.group(1)} {m.group(2)[0].upper() + m.group(2)[1:]}"))
    out.sort()
    return [x for _p, x in out]


def _zahl(w):
    return {"ein": "1", "einen": "1", "einem": "1", "zwei": "2", "drei": "3", "vier": "4", "fünf": "5",
            "halben": "0,5"}.get(str(w).lower(), str(w).replace(".", ","))


def _eingriff_text(a, templates, geruest_body=""):
    """Botox/Intervention (kaiscribe-nervensono-n1-vm): Standardtext der Praxis, nur Diktiertes (IE bzw. Medikamente),
    Ergebnis „Ultraschall-gezielte … durchgeführt.“ (nie „Unauffälliger Befund“). → (body, ergebnis, hinweise)."""
    key = EINGRIFF_VORLAGE[a.eingriff]
    body = geruest_body or _vorlage_body(templates, key)
    t = titel(a, templates)
    hinweise = []
    sd = (" " + a.seite) if a.seite else ""
    if a.eingriff == "botox":
        m = _IE.search(a.medikamente or "")
        ie = m.group(1) if m else a.ie_cas
        if not ie:
            hinweise.append(IE_FEHLT.format(titel=t))
        wohin = (f" um den {a.nerv.name}{sd}" if a.nerv is not None else f" in den {a.ziel}{sd}" if a.ziel else "")
        body = re.sub(r"Injektion mit (?:\[X\]|…|\d+) IE Botulinumtoxin[^.]*", f"Injektion mit {ie or '[X]'} IE Botulinumtoxin"
                      + wohin, body, count=1)
        erg = (f"Ultraschall-gezielte perineurale Botulinumtoxin-Injektion um den {a.nerv.name}{sd} durchgeführt."
               if a.nerv is not None else
               "Ultraschall-gezielte Botulinumtoxin-Injektion" + (f" des {a.ziel}" if a.ziel else "") + sd + " durchgeführt.")
    else:
        med = _blockade_medikamente(a.medikamente)
        if med:
            body = re.sub(r"Injektion mit (?:\[X\]|…)", "Injektion mit " + "/".join(med), body, count=1)
        else:
            hinweise.append(MENGE_FEHLT.format(titel=t).replace("des Lokalanästhetikums", "der Medikamente"))
        mit = [x for x in med if not x.startswith("[X]")]
        erg = t + (" mit " + " und ".join(mit) if mit else "") + " durchgeführt."
    if not (a.ziel or a.nerv):
        hinweise.append(ZIEL_FEHLT.format(titel=t))
    zusatz = [x for x in a.saetze[1:] if not re.search(r"\d\s*(?:ml|mg)\b", x, re.I) and not _IE.search(x)]
    if zusatz:
        body = body.rstrip() + " " + " ".join(zusatz)
    if a.vorab:                                  # Befund vor dem Eingriff steht vor dem Eingriffs-Text
        body = " ".join(a.vorab) + "\n\n" + body
    befunde = [_erg_ohne_csa(x) for x in a.vorab + zusatz if patho(x) and not _EINGRIFF.search(x)]
    if befunde:
        erg = "\n".join(befunde + [erg])
    return body, erg, hinweise


def _blockade_text(a, templates, geruest_body=""):
    if a.eingriff != "blockade":
        return _eingriff_text(a, templates, geruest_body)
    body = geruest_body or _vorlage_body(templates, BLOCKADE)
    med = _blockade_medikamente(a.medikamente)
    hinweise = []
    if med:
        body = re.sub(r"Injektion mit [^.]*?(?:\(0,5%\)|\(1%\))(?=\.)", "Injektion mit " + "/".join(med), body, count=1)
        if any(x.startswith("[X]") for x in med):
            hinweise.append(MENGE_FEHLT.format(titel=titel(a, templates)))
    else:
        hinweise.append(MENGE_FEHLT.format(titel=titel(a, templates)))
    zusatz = [s for s in a.saetze[1:] if not re.search(r"\d\s*(?:ml|mg)\b", s, re.I)]
    if zusatz:
        body = body.rstrip() + " " + " ".join(zusatz)
    # kaiscribe-nervensono-n1-vm (echte Ordi-Befunde: „Blockade. Hochgradige Ringband-Stenose A1 am Daumen rechts.“):
    # ein Befund im Blockade-Abschnitt ohne Nerv gehört ins Ergebnis (vorher nur im Text, Ergebnis = nur die Blockade)
    befunde = [_erg_ohne_csa(s) for s in zusatz if patho(s) and not _EINGRIFF.search(s)]
    erg = BLOCKADE_ERGEBNIS.format(des=f" des {a.nerv.name}" if a.nerv else "",
                                   seite=(" " + a.seite) if a.seite else "",
                                   mit=(" mit " + " und ".join(x for x in med if not x.startswith("[X]")))
                                   if any(not x.startswith("[X]") for x in med) else "")
    if befunde:
        erg = "\n".join(befunde + [erg])
    return body, erg, hinweise


# ───────────────────────────── Befund bauen ─────────────────────────────
@dataclass
class Stand:
    intern: str = ""                       # je Abschnitt Titel/Befund/Ergebnis (wie normalgeruest intern)
    hinweise: List[str] = field(default_factory=list)
    diktiert: List[str] = field(default_factory=list)
    plan: Optional[Plan] = None


def _geruest_teile(intern):
    import normalgeruest as ng   # noqa: PLC0415
    return [(t["titel"], "\n".join(t["zeilen"]).strip()) for t in ng._abschnitte(intern or "")]


_OSBORNE_NORMAL = re.compile(r"(?<=\s)Keine (Kompression des Nervs durch die Osborne Faszie oder)")


def _abschnitt_intern(a, templates, sentinel=True, live=None):
    """Abschnitt bauen; N. ulnaris mit Befund im Sulcus (Übung): „Ansonsten keine Kompression … Osborne Faszie …“ im selben Absatz."""
    intern, diktiert = _abschnitt_bauen(a, templates, sentinel, live)
    if _uebung() and a.nerv is not None and a.nerv.id == "ulnaris":
        teile = intern.split("\n\n")
        for i, t in enumerate(teile):
            m = _OSBORNE_NORMAL.search(t)
            if m and any(re.search(r"sul[ck]us", x, re.I) and re.search(r"kompress|komprim|eingeengt|einengung|druckläsion|syndrom", x, re.I) and patho(x)
                         for x in _satz_zerlegen(t[:m.start()]) + list(a.saetze)):
                teile[i] = f"{t[:m.start()]}Ansonsten keine {m.group(1)}{t[m.end():]}"
        intern = "\n\n".join(teile)
    return intern, diktiert


_SYNDROM = re.compile(r"syndrom|\b[kc]ts\b(?![\s-]*release)|\bsus\b", re.I)


def _abschnitt_bauen(a, templates, sentinel=True, live=None):
    """Ein Nerv-Abschnitt: Titel + Normaltext + diktierte Sätze (Diagnose → Beschreibung, sonst live_stand: widersprechende
    Normalsätze ersetzen, sonst ans Ende) + Ergebnis (Sentinel, wenn noch keiner). → (intern, diktierte Sätze)."""
    import befund_regeln as br   # noqa: PLC0415
    import normalgeruest as ng   # noqa: PLC0415
    t = titel(a, templates)
    key = a.nerv.vorlage if (a.nerv and a.nerv.vorlage) else ALLGEMEIN
    body = _vorlage_antworten(a, br.csa_bereinigen(_vorlage_body(templates, key)))
    nid = a.nerv.id if a.nerv else ""
    if nid and (a.nerv.vorlage or eigene_texte()) and a.saetze and nid not in ("medianus", "ulnaris") and _uebung():
        e = _eingeordnet(a, t, body, a.saetze, a.saetze)
        if e is not None:
            return e
    body, muskel, muskel_erg = _kennmuskulatur(body, nid, a.saetze)
    if nid in ("medianus", "ulnaris") and _uebung():     # nerven-anatomie-n2: die Stelle bestimmt die Nervenkarte
        oberarm = []
        body, eingesetzt = _diagnose_einsetzen(body, nid, [s for s in a.saetze if s not in muskel and _SYNDROM.search(s)])
    else:
        body, oberarm = _ansonsten_oberarm(body, nid, _ohne_oberarm([s for s in a.saetze if s not in muskel]))
        body, eingesetzt = _diagnose_einsetzen(body, nid, [s for s in a.saetze if s not in muskel and s not in oberarm])
    eingesetzt = oberarm + eingesetzt + muskel
    rest = [s for s in a.saetze if s not in eingesetzt]
    intern = f"## {t}\n\n## Befund\n{body}\n\n## Ergebnis\n{_SENTINEL}"
    erg_punkte = [s for s in eingesetzt if patho(s) and not ng.verneint_nur_ort(s) and s not in muskel] + muskel_erg
    if rest and nid in ("medianus", "ulnaris") and _uebung():     # nerven-diagnose-n3: der Rest nach der Nervenkarte
        e = _eingeordnet(a, t, body, a.saetze, a.saetze, [s for s in erg_punkte if s not in muskel_erg], muskel_erg, eingesetzt)
        if e is not None:
            return e
    if rest:
        lv = ng.live_stand(intern, " ".join(s if s.rstrip().endswith((".", "!", "?")) else s + "." for s in rest),
                           templates, None, (), alle_punkte=True)
        intern = lv.intern or intern
    # Ergebnis: Diagnose-Sätze zuerst (live_stand nahm die übrigen pathologischen Sätze schon auf)
    # kaiscribe-nervensono-n1-vm (Gutachter-Check echte Ordi-Befunde 2026): diktierte Pathologie, die live_stand nicht ins
    # Ergebnis nahm („Geringgradige faszikuläre Auftreibungen entlang des N. medianus am Oberarm“), kommt dazu
    erg_jetzt = re.sub(r"\W+", " ", intern.split("## Ergebnis", 1)[-1].lower())
    nach = []
    for x in rest:
        kern = re.sub(r"\W+", " ", x.lower()).split()[:4]
        if patho(x) and not ng.verneint_nur_ort(x) and not _EINGRIFF.search(x) and not all(w in erg_jetzt for w in kern):
            nach.append(_erg_ohne_csa(x))
    if erg_punkte or nach:
        erg_punkte = [_erg_ohne_csa(x) for x in erg_punkte]
        zeilen = intern.split("\n")
        k = next(i for i, z in enumerate(zeilen) if z.strip() == "## Ergebnis")
        vorhanden = [z for z in zeilen[k + 1:] if z.strip() and z.strip() != _SENTINEL]
        zeilen[k + 1:] = [p if p.rstrip().endswith(".") else p + "." for p in erg_punkte] + vorhanden + nach
        intern = "\n".join(zeilen)
    kopf_i, sep_i, erg_i = intern.partition("## Ergebnis")
    intern = _csa_normwert(kopf_i, nid, a.saetze) + sep_i + erg_i
    return intern, list(a.saetze)


NUR_ERGEBNIS = contextvars.ContextVar("nerv_nur_ergebnis", default=())     # „Ergebnis: …“ diktiert (nur_befund, nur Übung)


def _eingeordnet(a, t, body, saetze, alle, vorne=(), muskel_erg=(), steht=()):
    """Nerven-diagnose-n3 (nur Übung): jede Aussage in den Absatz ihrer Stelle (nerven_ort). → (intern, diktierte Sätze) oder None."""
    import nerven_ort as no   # noqa: PLC0415
    nk_id = karte_id(a.nerv)
    e = no.einordnen(body, nk_id, saetze, a.seite, NUR_ERGEBNIS.get(), steht, a.nerv.name)
    if e is None:
        return None
    body, punkte, muskeln, hinw, ein = e
    a.hinweise = hinw
    kopf_i = _csa_normwert(f"## {t}\n\n## Befund\n{body}\n\n", a.nerv.id, list(alle) + ein)
    erg = [_erg_ohne_csa(x) for x in vorne] + punkte + [no.kurz(no.glaetten(x), a.seite, nk_id) for x in muskel_erg] + muskeln
    return kopf_i + "## Ergebnis\n" + ("\n".join(dict.fromkeys(erg)) or _SENTINEL), [s for s in alle if s not in saetze] + ein


def _satz_ende(satz):
    """n6: Schlüssel eines diktierten Satzes über seine letzten Wörter (der Satzanfang wird beim Planen umgeschrieben)."""
    return " ".join(re.findall(r"[\wäöüß]+", (satz or "").lower())[-5:])


def _punkt_satz(x):
    return not re.match(r"(?:kein|keine|ohne|im übrigen|ansonsten)\b", x, re.I) and not _UNAUF.match(x) \
        and not _ist_unauffaellig(x)


def _nummerierte_punkte(a, intern):
    """n6 (Gutachter g1 RH6/RH100/RH103): der Arzt hat nummeriert („Zweitens …“) – ein Ergebnispunkt = alle Sätze bis zum
    nächsten Ordinalwort (er diktiert nur das Ergebnis), nicht jeder pathologische Satz ein eigener Punkt, und Begleitsätze
    („Deutliche Aufspannung … an einer Drahtcerclage“, „DD: …“) fehlen nicht mehr."""
    start = getattr(a, "_start", None)
    if not start or "## Ergebnis" not in intern:
        return intern
    gruppen = []
    for k, x in enumerate(a.saetze):
        if k == 0 or _satz_ende(x) in start:
            gruppen.append([])
        gruppen[-1].append(x)
    # ein mit „Zweitens …“ diktierter Punkt zählt immer (außer Verneinung/unauffällig), auch ohne Stichwort
    # („Marginales Karpaltunnelsyndrom rechts.“, „Ebenso deutlicher Verzug des N. medianus …“)
    punkte = [" ".join(_erg_ohne_csa(x) for x in g) for i, g in enumerate(gruppen)
              if any(patho(x) for x in g) or (i and _punkt_satz(g[0]))]
    if not punkte or len(gruppen) < 2 and len(gruppen[0]) < 2:
        return intern
    kopf_t, erg_t = intern.split("## Ergebnis", 1)
    if _SENTINEL not in erg_t and len([z for z in erg_t.split("\n") if z.strip()]) == 0:
        return intern
    return kopf_t + "## Ergebnis\n" + "\n".join(punkte)


_ZAHL_MM = r"(?:(?:ca\.|circa|etwa|bis\s+zu|von|mit)\s+)*\d+(?:[.,]\d+)?(?:\s*(?:bis|-|–|auf)\s*\d+(?:[.,]\d+)?)?(?:\s*(?:mm²|mm2|quadratmillimeter))?(?:\s*\([^()]*\))?"
_MASS_ORT = (r"(?:\s+(?:(?P<o{n}>(?:(?:weiter|knapp|unmittelbar)\s+)?(?:im|am|an\s+der|in\s+der|auf\s+höhe|proximal\s+(?:des|der|vom)|distal\s+(?:des|der|vom))\s+(?:(?!und\b|sowie\b)[^\s,;]+)(?:\s+(?!und\b|sowie\b|bzw|mit\b|ohne\b|bei\b|\d)[^\s,;]+){{0,3}})|"
             r"(?:weiter\s+)?(?:proximal|distal|zentral|mittig|präoperativ|prästenotisch|poststenotisch|rechts|links)))?")
_MASSE = re.compile(r",?\s*(?:(?:mit|bei|und)\s+(?:einer\s+)?)?(?:einer\s+)?(?:(?:Querschnittsflächen?|CSA|Querschnitt)(?:\s+des\s+Nervs)?\s+)" + _ZAHL_MM + _MASS_ORT.format(n=1)
                    + r"(?:\s*(?:,\s*(?:und\s+|sowie\s+)?|und\s+|sowie\s+|bzw\.?\s+|/\s*)" + _ZAHL_MM + _MASS_ORT.format(n=2) + r")+(?=\s*(?:[.,;]|mit\b|bei\b|ohne\b|und\b|sowie\b|wie\b|kompatibel|$))", re.I)


_MASS_EINZEL = re.compile(r",?\s*(?:(?:mit|bei)\s+(?:einer\s+)?)?(?:Querschnittsfläche|CSA|Querschnitt)(?:\s+des\s+Nervs)?\s+(?:(?:von|mit|ca\.|circa|etwa|bis\s+zu)\s+)*\d+(?:[.,]\d+)?(?:\s*(?:bis|-|–)\s*\d+(?:[.,]\d+)?)?"
                          r"\s*(?:mm²|mm2|quadratmillimeter)(?:\s*\([^()]*\))?", re.I)


def masse_weg(satz):
    """Mehrere Werte in einer Maßangabe („mit einer Querschnittsfläche von 30 mm² proximal und 20 mm² distal“): die ganze Angabe fällt weg, nie ein
    Rest wie „proximal und 20 mm² distal“. Ausgeschriebene Orte bleiben („… am Sulcus und am Oberarm“)."""
    def f(m):
        if not re.search(r"mm|quadratm", m.group(0), re.I):
            return m.group(0)
        o = [x for x in (m.group("o1"), m.group("o2")) if x]
        return " " + " und ".join(o) if len(o) == 2 else ""
    return re.sub(r"\s+([.,;])", r"\1", " ".join(_MASS_EINZEL.sub("", _MASSE.sub(f, satz or "")).split()))


def _erg_ohne_csa(satz):
    """Ergebnis = Diagnose, kein Messwert (Regel 3ac): „…, CSA 12 mm²“ / „mit einer Querschnittsfläche von 12 mm²“ raus."""
    if regeln_0101():
        satz = masse_weg(satz)
    t = re.sub(r",?\s*(?:mit\s+(?:einer\s+)?)?(?:Querschnittsfläche|CSA)[^.,;\n]*?\d+(?:[.,]\d+)?\s*(?:mm²|mm2|"
               r"quadratmillimeter)(?:\s*\([^()]*\))?", "", satz or "", flags=re.I).strip()
    return t if t.endswith(".") else t + "."


EMPFEHLUNG = contextvars.ContextVar("nerv_empfehlung", default=False)      # zusatzdiktat-n1: „Kontrolle in 3 Monaten“ bekommt keine Seite
_EMPF = Muster(r"^(?:\d+\.\s*)?(?:Kontroll|Verlaufskontroll|Empfehl|(?:Ergänzend|Weiterführend|Zusätzlich)\w*\s.*(?:empf|MRT|CT\b)|.*\bempfohlen\b)",
               r"^.*\b(?:indiziert|empfehlenswert|angeraten|anzuraten|ratsam)\b")


def _mit_seite(z, seite, a=None, einzeln=False):
    """Ergebnis-Punkt ohne Seite im Abschnitt einer Seite → Seite ans Ende („Karpaltunnelsyndrom.“ → „… rechts.“); nennt
    der Punkt weder Nerv noch Diagnose („Im Sulcus deutlich aufgetrieben.“) → Nerv + Seite davor („N. ulnaris rechts im
    Sulcus deutlich aufgetrieben.“)."""
    t = z.strip()
    if not t or EMPFEHLUNG.get() and _EMPF.match(t):
        return z
    if a is not None and a.nerv is not None and nerv_finden(t) is None and not _DIAGNOSE_WORT.search(t) \
            and not t.lower().startswith(("unauffällig", "ultraschall")) and not _EIGENE_STRUKTUR.search(t) \
            and _OHNE_SUBJEKT.match(t) and not (antworten() and re.match(r"(?:im|am|in|an|auf|mit)[a-zäöüß]", t, re.I)) and seite_finden(t) in ("", seite):
        t = re.sub(rf"\s+{seite}\.$", ".", t) if seite else t      # die Seite steht gleich vorn
        return f"{a.nerv.name}{(' ' + seite) if seite else ''} {t[0].lower() + t[1:]}"
    if seite_finden(t) or not seite:
        return z
    if einzeln and nerv_finden(t) is not None and not _DIAGNOSE_NAME.search(t):   # ein Abschnitt, Seite steht im Titel, Punkt nennt den Nerv selbst
        return z                                 # („Der N. medianus im Karpaltunnel verdickt.“ – Parität csa-patho-ergebnis)
    return t.rstrip(". ") + " " + seite + "."


def _ergebnis_fertig(intern_teil, a, rest_unauffaellig, hinweise, templates, einzeln=False):
    """Sentinel weg: kein diktierter Befund → „Unauffälliger Befund am N. …“ (nur wenn diktiert) bzw. kein Ergebnis +
    Prüfzeile."""
    if "## Ergebnis" in intern_teil:
        kopf_t, erg_t = intern_teil.split("## Ergebnis", 1)
        erg_t = "\n".join(_erg_ohne_csa(z) if z.strip() and z.strip() != _SENTINEL else z for z in erg_t.split("\n"))
        intern_teil = kopf_t + "## Ergebnis" + erg_t
    if "## Ergebnis" in intern_teil:
        kopf_t, erg_t = intern_teil.split("## Ergebnis", 1)
        erg_t = "\n".join(_mit_seite(z, a.seite, a, einzeln) if z.strip() and z.strip() != _SENTINEL else z
                          for z in erg_t.split("\n"))
        intern_teil = kopf_t + "## Ergebnis" + erg_t
    if _SENTINEL not in intern_teil:
        return intern_teil
    if a.unauffaellig or rest_unauffaellig:
        satz = UNAUFFAELLIG.format(name=_name_ergebnis(a), seite=(" " + a.seite) if a.seite else "")
        if a.unauffaellig and a.unauff_satz:
            satz = a.unauff_satz if a.unauff_satz.endswith(".") else a.unauff_satz + "."
        return intern_teil.replace(_SENTINEL, satz)
    hinweise.append(ERGEBNIS_FEHLT.format(titel=titel(a, templates)))
    out = re.sub(r"\n*## Ergebnis\n" + re.escape(_SENTINEL) + r"[^\n]*", "", intern_teil)
    return out.replace(_SENTINEL, "").rstrip()


_ALLG_TITEL = re.compile(r"^(?:hochauflösende[rn]?\s+)?(?:nerven(?:ultraschall|sonogra(?:ph|f)ie)|ultraschall\s+der\s+nerven)(?:\s+(?:rechts|links|beidseits))?$", re.I)


def stand(intern, diktat, templates, cas=None, angaben=()):
    """Nur-Befund/klassischer Weg ohne KI: Gerüst intern (leer bzw. Blockade-Gerüst) + Diktat → Stand (intern, Prüfzeilen).
    Abschnitte in Diktat-Reihenfolge; ein nicht diktierter Gerüst-Abschnitt (Blockade-Gerüst ohne Blockade-Diktat) bleibt
    am Schluss stehen."""
    g_teile = _geruest_teile(intern)
    p = planen(diktat, cas, g_teile, angaben)
    st = Stand(plan=p, hinweise=list(p.hinweise))
    teile = []
    blockade_diktiert = {a.eingriff for a in p.abschnitte if a.art == "blockade"}
    for a in p.abschnitte:
        if a.art == "unbekannt":
            saetze, erg = _unbekannt_aufbereiten(a.saetze, p.nummeriert, p.start_keys if p.nummeriert else None)
            if a.struktur and not erg and any(not re.match(r"(?:kein|keine|ohne|im übrigen|ansonsten)\b", x, re.I)
                                              and not _UNAUF.match(x) for x in saetze):
                erg = [" ".join(_erg_ohne_csa(x) for x in saetze)]   # n9 (RH98): Sehnen-/Band-Befund = Ergebnis
            teile.append(f"## {titel(a, templates)}\n\n## Befund\n" + " ".join(saetze)
                         + (("\n\n## Ergebnis\n" + "\n".join(erg)) if erg else ""))
            st.diktiert += saetze
            continue
        if a.art == "blockade":
            g_body = ""
            for gt, gx in g_teile:
                if _geruest_eingriff(gt) == a.eingriff and "## Befund" in gx:
                    g_body = gx.split("## Befund", 1)[1].split("## Ergebnis")[0].strip()
                    g_body = re.sub(r"…(?= ml)", "[X]", g_body)
                    break
            body, erg, h = _blockade_text(a, templates, g_body)
            st.hinweise += h
            teile.append(f"## {titel(a, templates)}\n\n## Befund\n{body}\n\n## Ergebnis\n{erg}")
            st.diktiert += list(a.vorab) + [s for s in a.saetze[1:] if not re.search(r"\d\s*(?:ml|mg)\b", s, re.I)]
            if not a.seite:
                st.hinweise.append(SEITE_UNKLAR.format(titel=titel(a, templates)))
            if a.nerv is None and a.eingriff == "blockade" and not any(NERV_UNKLAR[:18] in h for h in st.hinweise):
                st.hinweise.append(NERV_UNKLAR.format(satz=(a.saetze[0] if a.saetze else "Blockade")[:80]))
            continue
        eigen = []
        if _uebung() and a.nerv is not None:     # nerven-diagnose-n2: Aussagen mit festem Platz setzt nerv_diagnose am Schluss ein
            import nerv_aussagen as na   # noqa: PLC0415
            a.saetze, eigen = na.aufteilen(a.saetze, a.nerv.id)
        teil, dikt = _abschnitt_intern(a, templates)
        dikt = list(dikt) + [s for x, s in eigen if x != "L+"]
        st.hinweise += getattr(a, "hinweise", [])
        if p.nummeriert:
            a._start = p.start_keys
            teil = _nummerierte_punkte(a, teil)
        teil = _ergebnis_fertig(teil, a, p.rest_unauffaellig, st.hinweise, templates, len(p.abschnitte) == 1)
        teile.append(teil)
        st.diktiert += dikt
        if not a.seite and a.nerv is not None and a.nerv.id not in ("plexus_cervicalis", "pudendus", "iliohypogastricus"):
            st.hinweise.append(SEITE_UNKLAR.format(titel=titel(a, templates)))
    # Gerüst-Abschnitte, die nicht diktiert wurden (Blockade-Gerüst ohne Blockade-Diktat), bleiben am Schluss
    for gt, gx in g_teile:
        if _geruest_eingriff(gt) in blockade_diktiert:
            continue
        if any(titel(a, templates) == gt for a in p.abschnitte):
            continue
        if _uebung() and gt.endswith(" beidseits") and {f"{gt[:-10]} rechts", f"{gt[:-10]} links"} & {titel(a, templates) for a in p.abschnitte}:
            continue                             # nerven-diagnose-n1: beidseits gebucht, je Seite diktiert – kein drittes „Unauffälliger Befund.“
        if _uebung() and not re.search(r" (?:rechts|links|beidseits)$", gt) and any(b.nerv is not None and titel(b, templates).startswith(gt.strip() + " ") for b in p.abschnitte):
            continue                             # nerven-diagnose-n3: ohne Seite gebucht, Seite diktiert – kein zweiter, leerer Abschnitt desselben Nervs
        if _uebung() and _ALLG_TITEL.match(gt.strip()) and any(b.nerv is not None for b in p.abschnitte):
            continue                             # nerven-diagnose-n3: allgemeine Buchung, der Nerv hat seinen Abschnitt – kein leerer dahinter
        teile.append(geruest_anpassen(gx, cas))
    st.intern = "\n\n\n".join(x.strip() for x in teile if x.strip()).strip()
    st.hinweise = list(dict.fromkeys(st.hinweise))
    return st


def _geruest_eingriff(gt):
    """Gerüst-Titel → Eingriff („blockade“/„botox“/„intervention“) oder None."""
    g = (gt or "").lower()
    if g.startswith("ultraschall-gezielte blockade"):
        return "blockade"
    if g.startswith("ultraschall-gezielte botulinumtoxin") or g.startswith("ultraschall-gezielte perineurale botulinumtoxin"):
        return "botox"
    if g.startswith("ultraschall-gezielte intervention"):
        return "intervention"
    return None


def _unbekannt_aufbereiten(saetze, nummeriert=False, start=None):
    """kaiscribe-diagnose-beschreibung-n3 (Stufe 5, Gutachter „Zweitens wörtlich übernommen, kein Ergebnis“): Abschnitt
    ohne erkannten Nerv – Sätze bleiben wörtlich (nie raten), aber „Zweitens …“ ist ein Sprachbefehl (Ergebnispunkt) und
    steht nie im Text; hat der Arzt nummeriert, ist das Ergebnis = die pathologischen bzw. nummerierten Sätze (ohne CSA).
    → (befund-sätze, ergebnis-zeilen)."""
    import normalgeruest as ng   # noqa: PLC0415
    bf = getattr(ng, "bf", None)
    out, erg, ordinal = [], [], False
    gruppen = []                                # n6: Sätze je diktiertem Punkt (bis zum nächsten „Zweitens …“)
    for k, x in enumerate(saetze):
        if start is not None and (k == 0 or _satz_ende(x) in start):
            gruppen.append([])
        n = None
        if bf is not None:
            try:
                n, rest = bf.ergebnis_ordinal(x)
            except Exception:  # noqa: BLE001
                n = None
            if n:
                x = rest.strip()[:1].upper() + rest.strip()[1:]
                ordinal = True
        out.append(x)
        rel = (ng.ergebnisrelevant_nb(x) or n) and not re.match(r"(?:kein|keine|ohne|im übrigen|ansonsten)\b", x, re.I) \
            and not _UNAUF.match(x)
        if gruppen:
            gruppen[-1].append((x, bool(rel)))
        if rel:
            erg.append(_erg_ohne_csa(x))
    if gruppen and len(gruppen) >= 2:
        # n6 (Gutachter g1 RH103/RH100): ein Ergebnispunkt = alle Sätze des diktierten Punkts, nicht jeder Satz einzeln
        erg = [" ".join(_erg_ohne_csa(x) for x, _r in g) for i, g in enumerate(gruppen)
               if any(r for _x, r in g) or (i and _punkt_satz(g[0][0]))]
    # ohne „Zweitens …“ bleibt es wie in §15 (Soll NS-UNBEKANNT): Diktat wörtlich, kein Ergebnis, Prüfzeile
    # (n4: „Zweitens“ irgendwo im Diktat – planen nimmt es schon weg – zählt genauso, RH82)
    return out, (erg if (ordinal or nummeriert) else [])


def geruest_anpassen(intern, cas=None):
    """Blockade-Gerüst (usnervbl beim Öffnen bzw. nicht diktiert): Ergebnis nie „Unauffälliger Befund.“, sondern
    „Ultraschall-gezielte Blockade <Seite laut CAS> durchgeführt.“ (Regel 3ae; Georgs Foto 16.12.)."""
    if not (intern or "").strip() or "## Ergebnis" not in (intern or ""):
        return intern
    seite = next((l.seite for l in getattr(cas, "alle", []) or []
                  if getattr(l, "vorlage", None) == BLOCKADE and getattr(l, "seite", None)), "") if cas is not None else ""
    ie = next((m.group(1) for l in getattr(cas, "alle", []) or [] if getattr(l, "vorlage", None) == BOTOX
               for m in [re.search(r"bot\D*(\d+)", str(getattr(l, "kurz", "") or ""), re.I)] if m), "") \
        if cas is not None else ""
    out = []
    for t_titel, t_text in _geruest_teile(intern):
        if ie and _geruest_eingriff(t_titel) == "botox":      # usbot50 → „mit 50 IE Botulinumtoxin“ (Standardtext)
            t_text = re.sub(r"mit (?:\[X\]|…) IE Botulinumtoxin", f"mit {ie} IE Botulinumtoxin", t_text)
        if t_titel.lower().startswith(BLOCKADE_TITEL.lower()) and "## Ergebnis" in t_text:
            kopf_t, erg_t = t_text.split("## Ergebnis", 1)
            if re.fullmatch(r"\s*(?:unauffälliger befund|regelrechte darstellung)\.?\s*", erg_t, re.I):
                sd = "" if re.search(r"\b(?:rechts|links|beidseits)\s*$", t_titel) else seite
                t_text = kopf_t + "## Ergebnis\n" + BLOCKADE_ERGEBNIS.format(
                    des="", seite=(" " + sd) if sd else "", mit="")
        out.append(t_text)
    return "\n\n\n".join(x.strip() for x in out).strip()


def live(intern, diktat, templates, cas=None, angaben=()):
    """normalgeruest.Live für den Nur-Befund-Weg (intern, Anzeige, Prüfzeilen)."""
    import normalgeruest as ng   # noqa: PLC0415
    s = stand(intern, diktat, templates, cas, angaben)
    text = ng.ergebnis_b(s.intern)
    diktiert = []
    for x in s.diktiert:
        i = text.find(x)
        if i >= 0:
            diktiert.append((i, i + len(x)))
    return ng.Live(text=text, diktiert=diktiert, grau=[], hinweise=list(s.hinweise), befehl="", intern=s.intern)


# ───────────────────────────── klassischer Weg (pipeline.py: KI je Nerv) ─────────────────────────────
def segment_text(a):
    """Diktat-Text eines Nerv-Abschnitts für die KI (nur die Sätze dieses Nervs; Nerv + Seite vorn, wenn kein Satz sie
    nennt – damit die KI weiß, welcher Nerv/welche Seite gemeint ist)."""
    saetze = [x if x.rstrip().endswith((".", "!", "?")) else x + "." for x in a.saetze]
    if a.unauffaellig:
        saetze.append("Unauffällig.")
    text = " ".join(saetze).strip()
    name = a.nerv.name if a.nerv else ""
    if name and (not a.nerv or not nerv_finden(text) or (a.seite and seite_finden(text) != a.seite)):
        text = f"{name}{(' ' + a.seite) if a.seite else ''}: {text}".strip()
    return text


def teil_angleichen(teil, a, rest_unauffaellig, templates, einzeln=False):
    """KI-Teil eines Nerv-Abschnitts → Titel laut Plan, Ergebnis nur aus dem Diktat (wie stand()). → (teil, hinweise)."""
    import befund_regeln as br   # noqa: PLC0415
    hinweise = []
    t = titel(a, templates)
    zeilen = (teil or "").strip().split("\n")
    if zeilen and zeilen[0].startswith("## ") and zeilen[0][3:].strip().lower() not in ("befund", "ergebnis"):
        zeilen[0] = "## " + t
    else:
        zeilen = ["## " + t, ""] + zeilen
    teil = "\n".join(zeilen)
    kopf_t, _sep, erg_t = teil.partition("## Ergebnis")
    punkte = [z.strip() for z in erg_t.split("\n") if z.strip()]
    punkte = [re.sub(r"^\d+\.\s*", "", p) for p in punkte]
    befund = any(patho(x) for x in a.saetze)
    if befund:
        punkte = [_erg_ohne_csa(p) for p in punkte
                  if not re.fullmatch(r"(?:unauffälliger befund|regelrechte darstellung)\.?", p.strip(), re.I)
                  and not (p.lower().startswith("unauffälliger befund am") and a.nerv and a.nerv.name.lower() in p.lower())]
        if not punkte:            # KI ließ nur „Unauffälliger Befund.“ stehen → die diktierten Befund-Sätze
            punkte = [_erg_ohne_csa(x) for x in a.saetze if patho(x)]
        punkte = [_mit_seite(p, a.seite if a.seite in ("rechts", "links") else "", a, einzeln) for p in punkte]
    elif a.unauffaellig or rest_unauffaellig:
        punkte = [UNAUFFAELLIG.format(name=_name_ergebnis(a), seite=(" " + a.seite) if a.seite else "")]
    else:
        punkte = []
        hinweise.append(ERGEBNIS_FEHLT.format(titel=t))
    teil = kopf_t.rstrip() + ("\n\n## Ergebnis\n" + "\n".join(punkte) if punkte else "")
    teil = br.ergebnis_nummerieren(teil) if len(punkte) > 1 else teil
    if not a.seite and a.nerv is not None and a.nerv.id not in ("plexus_cervicalis", "pudendus", "iliohypogastricus"):
        hinweise.append(SEITE_UNKLAR.format(titel=t))
    return teil.strip(), hinweise


def blockade_teil(a, templates):
    """Blockade-Abschnitt ohne KI (Standardtext, nur diktierte Medikamente, Ergebnis Regel 3ae). → (teil, hinweise)."""
    body, erg, h = _blockade_text(a, templates)
    if not a.seite:
        h.append(SEITE_UNKLAR.format(titel=titel(a, templates)))
    if a.nerv is None:
        h.append(NERV_UNKLAR.format(satz=(a.saetze[0] if a.saetze else "Blockade")[:80]))
    return f"## {titel(a, templates)}\n\n## Befund\n{body}\n\n## Ergebnis\n{erg}", h


def unbekannt_teil(a, templates):
    return f"## {titel(a, templates)}\n\n## Befund\n" + " ".join(a.saetze)


def kennmuskeln_weg(intern):
    """„Kennmuskulatur bitte streichen“ (Georg 31.12.2026, nur Übung): Normalsätze zur Kennmuskulatur weg, Diktiertes bleibt. Hat die
    Vorlage keinen Muskelabsatz (Plexus), ist nichts zu tun – ohne Prüfzeile."""
    t = _MUSKEL_NORMALSATZ.sub("", intern or "")
    if t != intern:
        t = re.sub(r"[ \t]*Kein Nachweis von Muskel-Faszikulationen\.", "", t)
    return re.sub(r"\n{3,}(?=## (?:Befund|Ergebnis))", "\n\n", re.sub(r"[ \t]+\n", "\n", t))
