"""KaiScribe STT-Risikoprüfung (kaiscribe-stt-risiko-pruefung-n1, Go Georg 20.12.2026).

Anlass: RadAIBench – Diktat mit Pausen/Selbstkorrektur → Seitenverwechslung, umgedrehte Verneinung, falscher Messwert.
Georg: „Es darf uns beim Diktieren nicht erschweren. Die rote Prüfzeile wäre etwas für die Damen im Schreibraum oder für
die Vidierung. Im Diktat würde ich es nicht machen.“

Deshalb: reine Rechenprüfung (ohne KI, ohne Netz, ohne Ton an einen Dritten), die NUR die Schreibraum-/Vidier-Ansicht
(schreibplatz.ansicht → „risiko“) speist – nie das Diktierfenster, nie ein Pop-up, nie der Befundtext, nie CAS.

Drei Fehlerarten, je Fund {art, nr, satz, grund, ton, zeile}:
  seite      Seite im Satz ≠ Seite der CAS-Leistung/des Titels, oder Seite im Satz ≠ Seite im diktierten Satz (Rohtext)
  verneinung kein/ohne/nicht im Rohtext, im Befund umgedreht (oder umgekehrt)
  zahl       Wert/Einheit im Befund nicht im Rohtext (mm↔cm, Komma, Ziffer)
  hoerfehler Wortfolge, die kein Arzt so sagt (kleine Liste _HOERFEHLER) – Vorschlag statt stiller Korrektur
  einheit    Vermerk „Einheit umgerechnet“ (Regel rh9-einheit-mm: diktiert cm, im Befund exakt ×10 mm) – kein Fehler
Zusätzlich (nur wenn vorhanden): zweite Erkennung (Ereignis-Feld „zweit“) uneinig bei Seite/Verneinung/Zahl.

Nur diktierte Zeilen werden gegen den Rohtext geprüft (Standard/Senf/IB Lab/Vorbefund stammen nicht aus dem Ton).
Schalter: nur_befund_regeln.json → stt_risiko (kuerzel: ["rg"], kp aus bis Peters Wort).
"""
import re

try:
    import misheard as _mh       # kaiscribe-hoerfehler-rg-n1: persönliche Hörfehler
except ImportError:              # pragma: no cover
    _mh = None

_SEITE_RE = re.compile(r"(?<![\wäöüß])(rechts|rechte[nmrs]?|links|linke[nmrs]?|beidseits|beidseitig\w*|bds|re|li)(?![\wäöüß])\.?", re.I)
# nur eindeutige Verneinungswörter zählen für den Umkehr-Vergleich (unauffällig/regelrecht sind Wertungen, keine Verneinung)
_NEG_WORT = re.compile(r"(?<![\wäöüß])(kein\w*|ohne|nicht|nie|nirgend\w*|fehlt\w*|negativ\w*)(?![\wäöüß])", re.I)
_ZAHL = re.compile(r"(?<![\w.,])(\d+(?:[.,]\d+)?)\s*(mm²|cm²|cm³|mm|cm|ml|%|°|grad|mg|kg|hu|g)?(?![\wäöüß])", re.I)
_WORTZAHL = {"null": 0, "eins": 1, "ein": 1, "eine": 1, "zwei": 2, "drei": 3, "vier": 4, "fünf": 5, "sechs": 6, "sieben": 7,
             "acht": 8, "neun": 9, "zehn": 10, "elf": 11, "zwölf": 12}


# kaiscribe-ws-regionswort-ergebnis-n1 (Übung 23.12.2026, RH23): am Ton nicht eindeutig → Text bleibt wie erkannt, der
# Schreibraum bekommt den Vorschlag. Nur Wortfolgen, die sicher falsch sind.
_HOERFEHLER = [
    (re.compile(r"(?<![\wäöüß])und (?P<w>(?:unteren|oberen|mittleren|gesamten) (?:HWS|BWS|LWS))(?![\wäöüß])", re.I), "der {w}"),
    (re.compile(r"(?<![\wäöüß])Interartikulation(?![\wäöüß])", re.I), "Interartikularportion"),
]


def _seiten(s):
    """Seiten-Schlüssel (rechts/links/beidseits) in einem Text."""
    out = set()
    for m in _SEITE_RE.finditer(s or ""):
        w = m.group(1).lower()
        if w.startswith("beid") or w == "bds":
            out.add("beidseits")
        elif w.startswith("rechts") or w.startswith("rechte") or w == "re":
            out.add("rechts")
        else:
            out.add("links")
    return out


def _verneinungen(s):
    return len(_NEG_WORT.findall(s or ""))


def _wortzahlen(s):
    """„zwei Komma fünf“ → „2,5“; „zwei“ allein bleibt Wort (keine Zahlenprüfung)."""
    def r(m):
        a, b = _WORTZAHL.get(m.group(1).lower()), _WORTZAHL.get(m.group(2).lower())
        return f"{a},{b}" if a is not None and b is not None else m.group(0)
    return re.sub(r"(?<![\wäöüß])(\w+)\s*(?:komma|,)\s*(\w+)(?![\wäöüß])", r, s or "", flags=re.I)


def _zahlen(s):
    """{(wert mit Komma normalisiert, einheit klein)} aller Zahlen in s."""
    out = set()
    for m in _ZAHL.finditer(_wortzahlen(s)):
        wert = m.group(1).replace(".", ",")
        out.add((wert, (m.group(2) or "").lower().replace("grad", "°")))
    return out


def _cm_zu_mm(cm, mm):
    """(„1,1“, „cm“) und („11“, „mm“) → True (exakt ×10, Regel rh9-einheit-mm)."""
    if cm[1] != "cm" or mm[1] != "mm":
        return False
    try:
        return abs(float(cm[0].replace(",", ".")) * 10 - float(mm[0].replace(",", "."))) < 1e-9
    except ValueError:
        return False


def _mit_einheit(z):
    return {x for x in z if x[1]}


def _gleicher_satz(orig, text):
    """Ist der Rohtext wirklich zu DIESER Stelle gehörig? ≥ 3 Wörter und ≥ 40 % gemeinsame Wörter (bezogen auf den kürzeren Satz) (nur dann ist ein
    Vergleich Verneinung/Zahl/Seite belastbar – sonst wären es Fehlalarme für die Damen)."""
    a = set(re.findall(r"[\wäöüß]+", (orig or "").lower()))
    b = set(re.findall(r"[\wäöüß]+", (text or "").lower()))
    return len(b) >= 3 and len(a) >= 2 and len(a & b) >= 0.4 * min(len(a), len(b))


def _saetze(text):
    return [x.strip() for x in re.split(r"(?<=[.!?])\s+", text or "") if x.strip()]


def seite_aus_leistungen(leistungen, titel=()):
    """Seiten laut CAS-Leistungen (Feld „seite“) und Titelzeilen (## … rechts) → Menge {rechts, links, beidseits}."""
    s = set()
    for x in leistungen or []:
        v = (x.get("seite") if isinstance(x, dict) else x) or ""
        s |= _seiten(str(v))
        if isinstance(x, dict):
            s |= _seiten(str(x.get("text") or ""))
    for t in titel or []:
        s |= _seiten(t)
    return s


def pruefen(zeilen, leistungen=None, zweit=None, seitenregel=False, person=""):
    """Stellen (schreibplatz.zeilen) + Leistungen [{text, seite}] (+ zweite Erkennung als Text) → Funde.
    seitenregel=True (kaiscribe-seitenregel-n1, nur Stufe „voll“): Titel-Seite ↔ Leistung (Punkte 1–3) als Prüfzeile.
    person (kaiscribe-hoerfehler-rg-n1) = Kürzel, dessen Hörfehler-Liste gilt: sichere Ersetzungen sind kein Fund (der Rohtext
    wird gleich gelesen), unsichere werden als „gehört ‹…› – gemeint ‹…›?“ gemeldet.
    Fund: {art, nr, zeile, satz, grund, ton: [[von, bis]…], original}"""
    funde = []
    titel = [z["text"] for z in zeilen if z.get("herkunft") == "titel"]
    sollseite = seite_aus_leistungen(leistungen, titel)
    eine_seite = sollseite - {"beidseits"}
    zweit_s = _saetze(zweit) if zweit else []

    def fund(art, z, satz, grund):
        funde.append({"art": art, "nr": z["nr"], "zeile": z["zeile"], "satz": satz.strip(), "grund": grund,
                      "ton": [list(t) for t in z.get("ton") or []], "original": z.get("vergleich") or z.get("original") or ""})

    for z in zeilen:
        if z.get("herkunft") not in ("diktiert", "standard"):
            continue
        text = z["text"]
        for satz in _saetze(text) or [text]:
            # (a) Seite gegen CAS-Leistung/Titel: nur wenn die Leistungen eindeutig EINE Seite tragen (kein „beidseits“)
            ss = _seiten(satz) - {"beidseits"}
            if z["herkunft"] == "diktiert" and ss and eine_seite and "beidseits" not in sollseite and not ss <= eine_seite:
                fund("seite", z, satz, f"Seite im Satz ({'/'.join(sorted(ss))}) passt zu keiner Leistung/keinem Titel "
                                       f"({'/'.join(sorted(eine_seite))})")
        if z["herkunft"] != "diktiert":
            continue
        for rx, vorschlag in _HOERFEHLER:
            m = rx.search(text)
            if m and not re.search(r"(?:der|den|im)\s(?:unteren|oberen|mittleren|gesamten)\s\S*\s?$", text[:m.start()], re.I):
                fund("hoerfehler", z, text, f"„{m.group(0)}“ – vermutlich „{vorschlag.format(**m.groupdict())}“, bitte nachhören")
        orig = z.get("vergleich") or z.get("original") or ""
        if person and _mh is not None:
            orig = _mh.person_anwenden(orig, person)
            for gehoert, gemeint in _mh.person_hinweise(text, person) or (
                    _mh.person_hinweise(orig, person) if _gleicher_satz(orig, text) else []):
                fund("hoerfehler", z, text, _mh.PERSON_ZEILE.format(gehoert=gehoert, mean=gemeint))
        if not orig or not _gleicher_satz(orig, text):
            continue            # kein verlässlich zugeordneter Rohtext (kurze Fragmente wie „1.“, Umformuliertes) → nicht raten
        # (a2) Seite gegen den diktierten Rohtext
        so, sb = _seiten(orig) - {"beidseits"}, _seiten(text) - {"beidseits"}
        if so and sb and not (sb <= so):
            fund("seite", z, text, f"Seite im Befund ({'/'.join(sorted(sb))}) ≠ Diktat ({'/'.join(sorted(so))})")
        # (b) Verneinung umgedreht: Zahl der Verneinungen im Rohtext ≠ im Befund
        no, nb_ = _verneinungen(orig), _verneinungen(text)
        if (no > 0) != (nb_ > 0) and not (z.get("umformuliert") and no == 0 and re.search(r"unauff|regelrecht|normal", text, re.I)):
            fund("verneinung", z, text, "Verneinung im Diktat „%s“ – im Befund %s" % (
                "vorhanden" if no else "fehlt", "fehlt" if no else "vorhanden"))
        # (c) Zahl/Einheit: jeder Messwert mit Einheit im Befund muss im Rohtext stehen
        zo, zb = _zahlen(orig), _zahlen(text)
        if not any(x[1] == "%" for x in zo) and not re.search(r"prozent", orig, re.I):
            zb = {x for x in zb if x[1] != "%"}     # Konzentrationen (Xylonest 1 %) kommen aus dem Standardtext, nicht aus dem Ton
        fehlt = sorted(x for x in _mit_einheit(zb) if x not in zo)
        um = [(w, c) for w in fehlt for c in zo if _cm_zu_mm(c, w)]
        if um:                  # rh9-n2 (Georg 20.12.2026, Nachtrag 6.1): mm/cm gemischt → mm umgerechnet = Vermerk, kein Fehler
            fund("einheit", z, text, "Einheit umgerechnet: " + ", ".join(f"„{c[0]} cm“ → „{w[0]} mm“" for w, c in um))
            fehlt = [x for x in fehlt if x not in {w for w, _c in um}]
        if fehlt and (zo or re.search(r"\d", orig)):
            w = fehlt[0]
            gleich_zahl = [x for x in zo if x[0] == w[0] and x[1] != w[1]]
            fund("zahl", z, text, (f"Einheit im Befund „{w[0]} {w[1]}“ ≠ Diktat „{gleich_zahl[0][0]} {gleich_zahl[0][1] or '–'}“"
                                   if gleich_zahl else f"Wert „{w[0]} {w[1]}“ steht nicht im Diktat"))
        # (d) zweite Erkennung (nur wenn vorhanden): dieselbe Stelle uneinig
        if zweit_s:
            best = max(zweit_s, key=lambda s: len(set(re.findall(r"\w+", s.lower())) & set(re.findall(r"\w+", orig.lower()))))
            s1, s2 = _seiten(orig) - {"beidseits"}, _seiten(best) - {"beidseits"}
            if s1 and s2 and s1 != s2:
                fund("seite", z, text, f"zweite Erkennung hört {'/'.join(sorted(s2))}, erste {'/'.join(sorted(s1))}")
            if (_verneinungen(orig) > 0) != (_verneinungen(best) > 0):
                fund("verneinung", z, text, "zweite Erkennung uneinig bei kein/ohne/nicht")
            if _mit_einheit(_zahlen(orig)) != _mit_einheit(_zahlen(best)) and _mit_einheit(_zahlen(best)):
                fund("zahl", z, text, "zweite Erkennung hört andere Zahl/Einheit")
    if seitenregel:
        import seitenregel as _sr   # noqa: PLC0415 — Seiten-Regel (Georg 21.12.2026): Diskrepanz nur im Schreibraum
        for z, grund in _sr.pruefzeilen(zeilen, leistungen):
            fund("seite", z, z["text"].strip().lstrip("#").strip(), grund)
    return funde


def aktiv(kuerzel, regeln):
    """Prüfung für dieses Kürzel an? (rg an, kp nur mit Schalter kp_an – aus bis Peters Wort)."""
    k = (kuerzel or "rg").strip().lower()
    if k == "kp":
        return regeln.get("kp_an") is True
    return k in [x.lower() for x in regeln.get("kuerzel") or ["rg"]]


def anzeige(fund):
    """Eine rote Zeile je Fund: Satz + Grund (+ Sprung zum Ton, wenn vorhanden)."""
    s = f"⚠ {fund['art'].capitalize()}: „{fund['satz']}“ – {fund['grund']}"
    return s + (" · Ton anhören" if fund.get("ton") else "")


def arten_aus_diff(alt, neu):
    """Korrektur-Zählung (Übungs-Korrekturen abgegeben → korrigiert): welche Fehlerarten hat der Arzt geändert?
    → Liste ['seite', 'verneinung', 'zahl'] (je Art höchstens einmal je Korrektur-Satzpaar)."""
    arten = []
    sa, sn = _seiten(alt) - {"beidseits"}, _seiten(neu) - {"beidseits"}
    if sa and sn and sa != sn:
        arten.append("seite")
    if (_verneinungen(alt) > 0) != (_verneinungen(neu) > 0):
        arten.append("verneinung")
    za, zn = _zahlen(alt), _zahlen(neu)
    if za and zn and za != zn:
        arten.append("zahl")
    return arten
