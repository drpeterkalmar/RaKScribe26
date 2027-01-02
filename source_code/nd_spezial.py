"""Nachdiktat aus der Vidierliste für Mammographie, Brust-Ultraschall und Knochendichte (kaiscribe-nachdiktat-mamma-dexa-n1, Georg
Riegler 01.01.2027 19:41 „ja unbedingt alles einbauen“). Zusatz zu nachdiktat.py, nur rg, eigener Schalter nachdiktat_mamma_dexa.

Brust: Georgs acht Regeln (brust_regeln.py) gelten auch für Nachdiktiertes, aber Zeile für Zeile am bestehenden Text – was nicht
angesprochen ist, bleibt Zeichen für Zeichen. Größe in den Satz der Läsion, Wertung und Empfehlung nur ins Ergebnis, ACR/BI-RADS unter
dem letzten Punkt, Abschnitt Sonographie samt Überschrift streichbar. BI-RADS/ACR ändert nur das Diktat; ein neuer verdächtiger Befund
leert den alten BI-RADS (Hinweis, nie ein Vorschlag). Weicht der BI-RADS im CAS ab: nur Hinweis. Zweitbefund/Zweitbefunder gesperrt.
Knochendichte: alles außer Beurteilung und Zusatz ist gesperrt (Überschrift, Werte, TBS, FRAX, Trend, Tabellen, Bilder). Passt ein
Diktat nicht zu den Messwerten: nichts geändert, Hinweis. „Befund neu“ leert dort nur den Text.
Test: tests/offline/test_nachdiktat_mamma_dexa.py, Soll-Fälle ND-MAMMO-*, ND-MASO-*, ND-DEXA-*."""
from __future__ import annotations

import contextlib
import re

import befund_regeln as br
import birads_auswahl as ba
import brust_regeln as bre
import brust_sprache as sp
import cas_vorlagen as cv
import maske as mk
import normalgeruest as ng
import nur_befund as nb

AN_ORDI = []          # config.ini NACHDIKTAT_MAMMA_DEXA (RaKScribe setzt es beim Start); „*“ = alle. Standard: niemand
MESSWERT_ZU = "Messwerte der Knochendichte sind gesperrt"
ZWEIT_ZU = "Zweitbefund ist gesperrt"
H_DEXA = "Knochendichte: Messwerte, Tabelle und Bilder sind gesperrt – nur Beurteilung und Zusatz lassen sich ändern"

_K = re.I
_L, _R = r"(?<![\wäöüÄÖÜß])", r"(?![\wäöüÄÖÜß])"


def an(kuerzel, uebung=None):
    """Eigener Schalter für Brust und Knochendichte. Übung: nur_befund_regeln.json, Ordi: AN_ORDI."""
    u = (nb.gd.UEBUNG.get() if nb.gd is not None else False) if uebung is None else uebung
    k = (u if isinstance(u, str) else str(kuerzel or "")).strip().lower() if u else str(kuerzel or "").strip().lower()
    if u:
        return bool(k) and k in [str(x).lower() for x in (nb.regeln().get("nachdiktat_mamma_dexa") or {}).get("uebung") or []]
    return bool(k) and (k in AN_ORDI or "*" in AN_ORDI)


# ───────────── Aufbau der Briefe ─────────────
_DEXA_TITEL = re.compile(r"dexa|(?<!\w)dxa|osteodensito|knochendichte|densitometr|(?:ganz)?körper(?:zusammensetzung|analyse)|core\s?scan", _K)
_DEXA_KOPF = re.compile(r"^(?:osteodensito|knochendichte|densitometr|dexa|dxa|ganzkörperzusammensetzung|körper(?:zusammensetzung|analyse))", _K)
_DEXA_TEIL = re.compile(r"^(?:ODM\s*[-–]?\s*)?(?:L|B|H)WS|FEMUR|HÜFT|SCHENKELHALS|UNTERARM|RADIUS|TBS|FRAX|ODM", _K)
_BRUST_TITEL = re.compile(r"mamma|mammogra|tomosynth|brust", _K)
_WERT_ZEILE = re.compile(r"^\s*(?:\d+[.)]\s*)?(?:(?:mammo|sono)\w*-\s?)?(?:ACR|BI-?\s?RADS)(?![\wäöüß])", _K)
_ZWEIT = re.compile(r"(?:zweit|erst|doppel)befund", _K)


def laesion(s):
    """Auffälligkeiten eines Satzes; „Kein Nachweis einer Herdläsion, einer Architekturstörung oder …“ nennt keine."""
    return [] if bre.VERNEINT.match(s or "") else sp.funde(s)


def _zyste(s):
    return bool(re.search(r"(?<![\wäöüß])(?:\w*zyste\w*|zystisch\w*)", s, _K)) and not bre.VERNEINT.match(s)


def ist_dexa_titel(t):
    return bool(_DEXA_TITEL.search(t or "")) and (t or "").strip() != br.RHO_TITEL


_CAS_ZEILE = re.compile(r"^\s*[*_]*(?:Osteo|Knochen)?densitometrie\s*\([^()]*\)[*_]*\s*$", _K)


def cas_zeile(z):
    """Leistungszeile „Densitometrie(Knochendichtemessung)“, die CAS vor den DEXA-Teil stellt: gehört zu keinem Ergebnis (Abnahme 02.01.2027)."""
    return bool(_CAS_ZEILE.match(z or ""))


def ort_genannt(s):
    """Nennt der Satz selbst eine Körpergegend (Ansage oder Inhalt)? Sonst gehört er zur zuletzt genannten Untersuchung."""
    return bool(cv.regionen(s.split(":", 1)[0] if ":" in s[:60] else cv.kopf(s)) or cv.inhalt_regionen(s)[0])


def ist_brust_titel(t):
    return bool(_BRUST_TITEL.search(t or "")) and not ba._TITEL_NIE.search(t or "")


def dexa_kopf(zeilen, i):
    """Beginnt in Zeile i ein DEXA-Teil (erste Titelzeile am Anfang oder nach einer Leerzeile)? → Zeilen des Titels, sonst 0."""
    t = zeilen[i].strip("*_ #")
    if not _DEXA_KOPF.match(t) or len(t) > 100 or t.endswith((".", ";")) or t == br.RHO_TITEL or i > 0 and zeilen[i - 1].strip():
        return 0
    m = re.search(r":\s*(\S.*)$", t)
    if m and len(m.group(1).split()) >= 3:
        return 0
    n = 1
    while i + n < len(zeilen) and zeilen[i + n].strip() and len(zeilen[i + n]) <= 80 and re.match(r"(?:TBS|FRAX|GE\s|LUNAR|DXA|DEXA|nach\s)", zeilen[i + n].strip("*_ #"), _K) \
            and not re.search(r"[.:;]\s*$|\d[.,]\d|[<>]", zeilen[i + n]):
        n += 1
    return n


def dexa_ende(zeilen, i):
    """Beginnt nach dem DEXA-Teil in Zeile i eine andere Untersuchung? Nur mit ausdrücklich genannter Art („Röntgen …“)."""
    t = zeilen[i].strip("*_ #")
    return not _DEXA_TEIL.match(t) and bool(cv.modalitaet_text(t) and cv.regionen(t) - {"dexa"})


def brust_label(z):
    """„Sonographie:“ allein in einer Zeile eines Brustbefunds = Überschrift eines Absatzes, keine eigene Untersuchung."""
    m = bre._LABEL_RX.match(z + " ")
    return bool(m) and not z[m.end():].strip()


# ───────────── Gesperrtes ─────────────
_MESS = re.compile(r"(?<![A-Za-z])[TZ]-?\s?(?:Score|Wert)|g/cm|(?<![A-Z])BMD|FRAX|(?<![A-Za-z])TBS|Trabek|Vorwert|Calziumhydroxyl|Calciumhydroxyl|10-Jahres|Zentile|\d\s?%|kcal|kg/m|"
                   r"\bBMI\b|\bRSMI\b|\bRMR\b|\(VAT\)|\(SAT\)|A-G-Verh|(?:anteil|android|gynoid)\s*:|!!!|FEHLER|UNRESOLVED|\bQR\b|\t|[\x01\x07￼]", _K)
_STATUS = re.compile(r"nicht\s+(?:ermittelt|übermittelt|validiert|gemessen)|^\W*ausstehend|LUNAR|Prodigy|Hologic", _K)      # Zeilen des Geräts ohne Wert
_KOPFZEILE = re.compile(r"^\s*[*_]*[^.!?]{2,60}:\s*[*_]*\s*$")


def dexa_zeile_zu(z):
    """Gesperrte Zeile im Messwertteil (vor „Ergebnis:“)? Überschriften, Werte, Tabellen, Bilder ja; Textsätze nein."""
    return bool(z.strip()) and bool(_MESS.search(z) or _STATUS.search(z) or _KOPFZEILE.match(z) or _DEXA_TEIL.match(z.strip("*_ #")) and len(z) <= 60)


def dexa_satz_zu(s):
    """Gesperrter Satz in der Beurteilung (nennt einen Messwert)?"""
    return bool(_MESS.search(s))


def zweit_zeilen(zeilen, t):
    """Zeilen des Zweitbefunds/der Befunder in einem Brustbefund (mit der Namenszeile darunter)."""
    out, mit = set(), False
    for i in range(max(t.kopf + 1, 0), t.ende):
        z = zeilen[i]
        if _ZWEIT.search(z):
            out.add(i)
            mit = True
        elif not z.strip():
            mit = False
        elif mit:
            out.add(i)
    return out


# ───────────── Knochendichte: Messwerte lesen, Diktat dagegen prüfen ─────────────
_ZAHL = r"[-–−+]?\s?\d+(?:[.,]\d+)?"
_ORT = ((re.compile(r"(?<!\w)LWS|Lendenwirbel", _K), "lws"), (re.compile(r"femur|hüft|schenkelhals", _K), "femur"), (re.compile(r"unterarm|radius", _K), "unterarm"))
_TZ = re.compile(r"(?<![A-Za-z])(?P<a>[TZ])-?\s?(?:Score|Wert)\w*\s*(?:von|beträgt|ist|:|=|jetzt|\[|,|bei|der\s+\w+|an\s+der\s+\w+)*\s*(?P<v>(?:minus\s+|plus\s+)?" + _ZAHL + ")", _K)
_TBS_W = re.compile(r"(?:(?<![A-Za-z])TBS|Trabekel\w*)[^.<>\d]{0,60}?(?:LWK\s?\d\s+bis\s+LWK\s?\d[^.<>\d]{0,20}?)?(?<![\w.,])(?P<v>[01][.,]\d+)", _K)
_TREND = re.compile(r"(?:Veränderung|Zunahme|Abnahme)[^%]{0,80}?(?P<v>" + _ZAHL + r")\s?%", _K)
_ZAHLWORT = {"null": "0", "eins": "1", "zwei": "2", "drei": "3", "vier": "4", "fünf": "5"}


def _zahl(v):
    t = re.sub(r"\s", "", re.sub(r"minus\s+", "-", re.sub(r"plus\s+", "", str(v), flags=_K), flags=_K)).replace("–", "-").replace("−", "-").replace(",", ".")
    try:
        return float(t)
    except ValueError:
        return None


def _orte(s):
    return {n for rx, n in _ORT if rx.search(s)}


def messwerte(zeilen):
    """Messwertteil → {"T": [(Ort, Wert)], "Z": [...], "TBS": Wert | None, "trend": [(Ort, %)], "zahlen": {…}}."""
    out, ort = {"T": [], "Z": [], "TBS": None, "trend": [], "zahlen": set()}, ""
    for z in zeilen:
        o = _orte(z)
        if _KOPFZEILE.match(z) or _DEXA_TEIL.match(z.strip("*_ #")) and len(z) <= 60:
            ort = next(iter(o)) if len(o) == 1 else ""
        hier = next(iter(o)) if len(o) == 1 else ort
        for m in _TZ.finditer(z):
            w = _zahl(m.group("v"))
            if w is not None:
                out[m.group("a").upper()].append((hier, w))
        m = _TBS_W.search(z) if not re.search(r"[<>]", z) else None
        out["TBS"] = _zahl(m.group("v")) if m and out["TBS"] is None else out["TBS"]
        m = _TREND.search(z)
        if m and _zahl(m.group("v")) is not None:
            out["trend"].append((hier, _zahl(m.group("v"))))
        out["zahlen"] |= {abs(x) for x in (_zahl(n) for n in re.findall(r"\d+(?:[.,]\d+)?", z)) if x is not None}
    return out


_KAT = re.compile(r"(?P<n>" + _L + r"(?:kein\w*|ohne|nicht|Ausschluss)\s+(?:[\wäöüß]+\s+){0,3})?(?P<k>osteop(?:enie|enisch\w*)|osteopor(?:ose|otisch\w*)|"
                  + r"(?:normal\w*|unauffällig\w*|regelrecht\w*)\s+(?:[\wäöüß]+\s+)?(?:knochendichte\w*|knochenmineral\w*)|knochendichte\w*\s+(?:ist\s+)?(?:normal|unauffällig|regelrecht)|normalbefund|unauffälliger\s+befund)", _K)
_UNSICHER = re.compile(_L + r"(?:DD|Verdacht|V\.\s?a\.|fraglich\w*|möglich\w*|bekannte\w*|behandelte\w*|Zustand\s+nach|Therapie|antiresorptiv\w*|Prophylaxe|Anamnes\w*|Ausschluss)" + _R, _K)
_TBS_KAT = re.compile(r"(?P<a>normale\w*|intakte\w*|unauffällige\w*|beeinträchtigte\w*|teilweise\s+abgebaute\w*|zerstörte\w*|abgebaute\w*)\s+Mikroarchitektur", _K)


def _kategorie(s):
    """→ Menge aus normal | osteopenie | osteoporose, verneinte mit „-“ davor."""
    out = set()
    for m in _KAT.finditer(s):
        k = m.group("k").lower()
        name = "osteoporose" if k.startswith("osteopor") else "osteopenie" if k.startswith("osteope") else "normal"
        out.add(("-" if m.group("n") else "") + name)
    return out


def _wert_text(v):
    return f"{v:.1f}".replace(".", ",").replace("-", "−")


def dexa_widerspruch(satz, w):
    """Passt ein diktierter Satz nicht zu den Messwerten w? → Grund oder "". Nie geraten: nur, was die Werte selbst sagen (T ab −1,0
    normal, bis −2,5 Osteopenie). Osteoporose bei T zwischen −1,0 und −2,5 (Fraktur, TBS) ist kein Widerspruch."""
    s = " ".join((satz or "").split())
    orte = _orte(s)
    im_ort = lambda liste: [v for o, v in liste if not orte or o in orte]      # noqa: E731
    for m in _TZ.finditer(s):
        a, v = m.group("a").upper(), _zahl(m.group("v"))
        if v is not None and not any(abs(v - x) < 0.05 for x in im_ort(w[a])):
            return f"{a}-Wert {_wert_text(v)} steht nicht in den Messwerten"
    m = _TBS_W.search(s)
    if m and (w["TBS"] is None or abs(_zahl(m.group("v")) - w["TBS"]) > 0.0005):
        return "TBS-Wert steht nicht in den Messwerten"
    if _MESS.search(s) and not _TZ.search(s) and not m or re.search(r"\d\s?%|g/cm", s):
        fremd = [x for x in re.findall(r"(?<![\w.,])\d+(?:[.,]\d+)?", s) if _zahl(x) not in w["zahlen"]]
        if fremd:
            return f"Wert {fremd[0]} steht nicht in den Messwerten"
    t = im_ort(w["T"])
    if t and not _UNSICHER.search(s):
        tief, kat = min(t), _kategorie(s)
        # eine Region genannt, die es mehrfach gibt (beide Femora): es reicht, wenn eine davon passt
        if "normal" in kat and tief < -1.0 and "osteopenie" not in kat and "osteoporose" not in kat:
            return f"T-Wert {_wert_text(tief)}"
        if "osteopenie" in kat and "osteoporose" not in kat and (tief <= -2.5 and not any(-2.5 < x < -1.0 for x in t if orte) or tief >= -1.0):
            return f"T-Wert {_wert_text(tief)}"
        if "osteoporose" in kat and tief >= -1.0 or "-osteoporose" in kat and tief <= -2.5 or "-osteopenie" in kat and -2.5 < tief < -1.0:
            return f"T-Wert {_wert_text(tief)}"
    m = _TBS_KAT.search(s)
    if m and w["TBS"] is not None:
        a = m.group("a").lower()
        ist = "normal" if w["TBS"] > 1.310 else "teil" if w["TBS"] >= 1.230 else "zerstört"
        soll = "normal" if a.startswith(("normal", "intakt", "unauff")) else "teil" if a.startswith(("beein", "teil")) else "zerstört"
        if ist != soll:
            return f"TBS {w['TBS']:.3f}".replace(".", ",")
    tr = im_ort(w["trend"])
    if tr and re.search(r"Knochendichte|Vorwert|Voruntersuchung|BMD|LWS|Femur|Hüft|Unterarm", s, _K):
        if re.search(_L + r"(?:Zunahme|zugenommen|Besserung|gebessert|Anstieg|angestiegen)" + _R, s, _K) and max(tr) < 0 \
                or re.search(_L + r"(?:Abnahme|abgenommen|Verschlechterung|verschlechtert|Verlust|gesunken)" + _R, s, _K) and min(tr) > 0:
            return f"Veränderung zum Vorwert {_wert_text(tr[0])} %"
    return ""


_DEXA_SICHER = re.compile(r"Knochendichte|DEXA|(?<!\w)DXA|Osteodensito|Densitometr|(?<![A-Za-z])[TZ]-?\s?(?:Score|Wert)|(?<![A-Za-z])TBS|FRAX|Mikroarchitektur|antiresorptiv|Manitoba|Risikogruppe", _K)
_DEXA_VIELL = re.compile(r"osteop(?:or|en)", _K)
_DEXA_VORN = re.compile(r"^\s*(?:(?:die|der|zur)\s+)?(?:Knochendichte(?:messung)?|DEXA|DXA|Osteodensitometrie|Densitometrie|Ergebnis|Beurteilung|Zusatz|Zusammenfassung|Empfehlung)\s*[:,]\s*(?=\S)", _K)
_ERG_VORN = re.compile(r"^\s*(?:(?:im\s+)?Ergebnis|Beurteilung|Zusammenfassung)\s*[:,]\s*(?=\S)", _K)


# ───────────── BI-RADS / ACR im bestehenden Text ─────────────
_BIRADS_NIE = re.compile(r"Vorbefund|Voruntersuchung|Voraufnahme|(?:vom|am)\s+\d{1,2}\.\d{1,2}\.|früher|zuletzt", _K)
_NUR_SEITE = re.compile(r"^[\s.,;:()–-]*(?:(?:mammo|sono)\w*-?)?\s*(?:beidseits|beidseitig|bds\.?|rechts|links|Kategorie|Dichte)?[\s.,;:()–-]*$", _K)
_RX = {"birads": mk._BIRADS, "acr": mk._ACR}
_NAME = {"birads": "BIRADS", "acr": "ACR"}


def _wertstellen(zeilen, idx, art):
    """[(Zeile, Anfang, Ende der Angabe, Anfang, Ende des Werts)] der heutigen Werte im Ergebnis."""
    out = []
    for i in idx:
        z = zeilen[i]
        if art == "acr":
            z = re.sub(r"(?i)dichte", lambda m: "dichte" if _WERT_ZEILE.match(zeilen[i]) else "xxxxxx", z)     # „Dichte“ im Satz ist kein ACR-Wert
        for m in _RX[art].finditer(z):
            a = max(zeilen[i].rfind(". ", 0, m.start()), -1) + 1
            e = zeilen[i].find(". ", m.end())
            if not _BIRADS_NIE.search(zeilen[i][a:e if e >= 0 else len(zeilen[i])]):
                out.append((i, m.start(), m.end(), m.start("v"), m.end("v")))
    return out


def _stufe(v):
    m = re.match(r"\s*([0-6])", str(v or ""))
    return m.group(1) if m else ""


class Hin:
    """Nimmt die Hinweise von brust_regeln._an_text auf."""

    def __init__(self):
        self.liste = []

    def hinweis(self, h):
        if h not in self.liste:
            self.liste.append(h)


class Spezial:
    """Brust- und Knochendichte-Teile eines Nachdiktats; nd = nachdiktat.Nachdiktat, m = Modul nachdiktat."""

    def __init__(self, nd, m, bestand, leistungen=()):
        self.nd, self.m, self.b = nd, m, bestand
        self.leistungen = [bre._d(x) for x in leistungen or []]
        self.alt = {bre._norm(s) for z in bestand["text"].split("\n") for s in bre._saetze(bre._LABEL_RX.sub("", re.sub(r"^\s*\d+[.)]\s+", "", z), count=1))}

    # ── welcher Teil? ──
    def brust_teile(self, teile):
        return [i for i, t in enumerate(teile) if ist_brust_titel(t.titel)]

    def dexa_teile(self, teile):
        return [i for i, t in enumerate(teile) if ist_dexa_titel(t.titel) or not t.titel and self.b.get("nur_dexa")]

    def ziel(self, s, aktuell):
        """→ (Teil, "") | (None, Grund) | None = keine Aussage (allgemeine Regel gilt)."""
        teile = self.nd.lage.teile()
        bt, dt = self.brust_teile(teile), self.dexa_teile(teile)
        rest = [i for i in range(len(teile)) if i not in bt + dt]
        reg = cv.regionen(s.split(":", 1)[0] if ":" in s[:60] else cv.kopf(s))
        anders = [i for i in rest if reg & cv.regionen(teile[i].titel)]
        if dt:
            dt = [i for i in dt if teile[i].label >= 0] + [i for i in dt if teile[i].label < 0]      # Körperzusammensetzung hat keine Beurteilung
            if _DEXA_SICHER.search(s) or not rest and not bt:
                return dt[0], ""
            if _DEXA_VIELL.search(s):
                return (None, "passt zu Knochendichte und Röntgen – bitte die Untersuchung dazusagen") if anders or aktuell not in dt else (dt[0], "")
            if aktuell in dt and not ort_genannt(s):         # „Knochendichte: Osteopenie. Kontrolle in 1 Jahr.“ → Beurteilung, nicht unter die Messwerte
                return aktuell, ""
        if bt:
            wort = sp.streichbefehl(s) or bre._BRUST_WORT.search(s) or _WERT_ZEILE.match(s) or sp.zerlegen(s)[0] != s and sp.nachmasz(s) is None
            if not anders and (not rest and not dt or wort or aktuell in bt):
                sono = [i for i in bt if re.search(r"sono|ultraschall", teile[i].titel, _K) and not re.search(r"mammogra|tomosynth", teile[i].titel, _K)]
                if len(bt) > 1 and sono and len(sono) < len(bt):       # zwei Überschriften: Mammographie / Mammasonographie
                    k = bre._LABEL_RX.match(s)
                    if sp.SONO_WORT.search(s) or k and sp.feld(k.group(1)) == "sonographie":
                        return sono[0], ""
                    return next(i for i in bt if i not in sono), ""
                return (bt[0], "") if len(bt) == 1 or aktuell is None else (aktuell if aktuell in bt else bt[0], "")
        return None

    # ── Sperre und Wächter ──
    def fest(self, l):
        """Alles Gesperrte in Textreihenfolge."""
        out, teile = [], l.teile()
        for k in self.dexa_teile(teile):
            t = teile[k]
            out += [("z", l.zeilen[t.kopf].rstrip())] if t.kopf >= 0 else []
            for i in sorted(t.befund + t.punkte + t.rest):
                z = l.zeilen[i]
                if i in t.befund:
                    out += [("z", z.rstrip())] if dexa_zeile_zu(z) else []
                else:
                    out += [("s", z[a:e]) for a, e in self.m._saetze(z, self.m._punkt_vorn(z, i == t.label)) if dexa_satz_zu(z[a:e])]
        for k in self.brust_teile(teile):
            out += [("z", l.zeilen[i].rstrip()) for i in sorted(zweit_zeilen(l.zeilen, teile[k]))]
        return out

    def dexa_saetze(self, l):
        teile = l.teile()
        return [l.zeilen[i][a:e] for k in self.dexa_teile(teile) for i in teile[k].befund + teile[k].punkte + teile[k].rest
                for a, e in self.m._saetze(l.zeilen[i], self.m._punkt_vorn(l.zeilen[i], i == teile[k].label))]

    def werte(self, l):
        teile = l.teile()
        return messwerte([l.zeilen[i] for k in self.dexa_teile(teile) for i in sorted(teile[k].befund)])

    def pruefen(self, vorher, nachher):
        """Darf aus vorher nachher werden? → Grund oder ""."""
        g = fehlt_gesperrt(self.fest(vorher), nachher.text)
        if g:
            return ZWEIT_ZU if _ZWEIT.search(g) else MESSWERT_ZU
        if self.dexa_teile(vorher.teile()):
            alt, w = set(self.dexa_saetze(vorher)), self.werte(vorher)
            for s in self.dexa_saetze(nachher):
                g = dexa_widerspruch(s, w) if s not in alt else ""
                if g:
                    return f"passt nicht zu den Messwerten ({g})"
        return ""

    def bewacht(self, fn, was):
        """fn() ausführen; berührt es Gesperrtes oder widerspricht es einem Messwert, gilt es nicht (Hinweis). Ein Satz = ein Schritt zurück."""
        nd = self.nd
        n, alt, pos = len(nd.stapel), nd.lage, nd.pos
        merk = len(nd.meldungen), len(nd.unten), len(nd.nicht)
        erg = fn()
        if len(nd.stapel) <= n:
            return erg
        if nd.lage.zeilen != alt.zeilen:
            g = self.pruefen(alt, nd.lage)
            if g:
                del nd.stapel[n:]
                nd.pos = pos
                del nd.meldungen[merk[0]:], nd.unten[merk[1]:], nd.nicht[merk[2]:]
                nd._pruef(f"„{' '.join(was.split()).rstrip('.')[:120]}“ nicht übernommen – {g}")
                return True
        if len(nd.stapel) > n + 1:
            nd.stapel[n:] = [nd.lage]
        return erg

    # ── ein Satz ──
    def hoeren(self, s):
        return sp.hoerfehler(ba.hoerfehler([{"art": "diktat", "text": s}])[0]["text"])

    def satz(self, s):
        """Brust-/Knochendichte-Satz ohne Cursor. → erledigt?"""
        b = nb.befehl(s)
        if b is not None and b.art not in ("ersetzen", "statt", "streiche_text", "streiche_wort", "punkt_korrigieren", "punkt_streichen"):
            return False
        z = self.ziel(s, self.nd.aktuell)
        if z is None:
            return False
        k, grund = z
        if k is None:
            if b is None:
                self.nd.saetze += 1
                self.nd._pruef(f"„{s.rstrip('.')}“ nicht eingefügt: {grund}")
            return b is None
        brust = k in self.brust_teile(self.nd.lage.teile())
        if b is None and not self.m._FUEGE.match(nb._ohne_schluss(s)):
            if not brust:
                return self.dexa_satz(k, s)
            with _mehr():
                return self.brust_satz(k, self.hoeren(s))
        return brust and self.brust_befehl(k, s, b)

    # ── Knochendichte ──
    def dexa_satz(self, k, s):
        nd, l0 = self.nd, self.nd.lage
        inhalt = _DEXA_VORN.sub("", s)               # „Knochendichte: Geringe Besserung.“ ist ein Satz, keine Ansage (verschwand ohne Meldung)
        if not _kategorie(s) and (inhalt == s or cv.regionen(inhalt) and ng._nur_region(inhalt)) and (ng._nur_region(s) or ist_dexa_titel(nb._ohne_schluss(s)) and len(s.split()) <= 3):      # „Knochendichte.“ = nur Ansage
            nd.aktuell = k
            nd._neu()
            return True
        if self.m.skor.korrektur(s) or self.m.stz.befehlssatz(s) or self.m._geruest_befehl(s) or nd.ohne_ziel(s):
            return False
        nd.saetze += 1
        nd.aktuell = k
        satz = self.m._satz_form(_DEXA_VORN.sub("", _DEXA_VORN.sub("", s)))
        t = l0.teile()[k]
        g = dexa_widerspruch(satz, self.werte(l0)) or dexa_widerspruch(s, self.werte(l0))
        if g:
            nd._pruef(f"„{satz.rstrip('.')}“ nicht eingefügt – passt nicht zu den Messwerten ({g})")
            return True
        kat = _kategorie(satz)
        for i in t.punkte + t.rest:
            for a, e in self.m._saetze(l0.zeilen[i], self.m._punkt_vorn(l0.zeilen[i], i == t.label)):
                p = l0.zeilen[i][a:e]
                da = _kategorie(p)
                if nb._norm_satz(p) == nb._norm_satz(satz):
                    nd._neu()
                    nd.meldungen.append("Steht schon im Befund")
                    return True
                if kat and da and kat != da and not _UNSICHER.search(satz) and not (_orte(p) and _orte(satz) and _orte(p) != _orte(satz)):
                    nd._pruef(f"„{satz.rstrip('.')}“ nicht eingefügt – im Befund steht „{p}“. Zum Ändern „Ersetze … durch …“ sagen")
                    return True
        l = nd._neu()
        erg_dazu(self.m, l, k, satz)
        nd._eingefuegt(satz.rstrip("."))
        return True

    # ── Brust ──
    def felder(self, l, k):
        """[(Zeile, Feld)] der Befundzeilen; Feld gilt bis zur nächsten Leerzeile oder Überschrift."""
        t, out, f = l.teile()[k], [], ""
        for i in range(max(t.kopf + 1, 0), t.label if t.label >= 0 else t.ende):
            z = l.zeilen[i]
            m = bre._LABEL_RX.match(z + " ")
            f = sp.feld(m.group(1)) if m else f if z.strip() else ""
            if i in t.befund:
                out.append((i, f))
        return out

    def erg_idx(self, l, k):
        t = l.teile()[k]
        zu = zweit_zeilen(l.zeilen, t)
        return [i for i in t.punkte + t.rest if i not in zu]

    def brust_befehl(self, k, s, b):
        """„Streiche die Sonographie“, „Ersetze BI-RADS 1 durch 2“, „Streiche BI-RADS“. → erledigt?"""
        sb = sp.streichbefehl(s)
        if sb and not sb[0]:
            return self.abschnitt_weg(k, sb[1])
        if b is None or b.art not in ("ersetzen", "statt", "streiche_text"):
            return False
        alt = b.alt if b.art != "statt" else b.roh
        m = re.match(r"^\s*(?:den\s+|die\s+|das\s+)?(ACR|BI-?\s?RADS)(?![\wäöüß])(?:\s+(?:Wert|Kategorie))?\s*[0-6]?\s?[a-d]?\s*$", alt or "", _K)
        if not m:
            return False
        art = "acr" if m.group(1).upper() == "ACR" else "birads"
        if b.art == "streiche_text":
            l = self.nd._neu()
            weg = self.wert_weg(l, k, art)
            self.nd.meldungen.append(f"✓ {_NAME[art]} {weg} gestrichen" if weg else "Steht nicht im Ergebnis")
            return True
        w = bre._werte(f"{'ACR' if art == 'acr' else 'BI-RADS'} {re.sub(r'^.*?(?:ACR|RADS)', '', b.neu or '', flags=_K)}")[1].get(art)
        if not w:
            return False
        self.werte_setzen(self.nd._neu(), k, {art: w})
        return True

    def abschnitt_weg(self, k, feld):
        """Absatz samt Überschrift, Titelteil und was im Ergebnis nur daraus stammt."""
        nd, l = self.nd, self.nd._neu()
        name = bre.LABEL[feld]
        idx = [i for i, f in self.felder(l, k) if f == feld]
        teile = l.teile()
        bt = self.brust_teile(teile)
        eigen = next((i for i in bt if feld == "sonographie" and re.search(r"sono|ultraschall", teile[i].titel, _K) and not re.search(r"mammogra|tomosynth", teile[i].titel, _K)), None)
        if not idx and eigen is not None and len(teile) > 1:            # eigene Überschrift „Mammasonographie“
            t = teile[eigen]
            a, e = t.kopf, t.ende
            while e < len(l.zeilen) and not l.zeilen[e].strip():
                e += 1
            del l.zeilen[a:e]
            while l.zeilen and not l.zeilen[-1].strip():
                l.zeilen.pop()
            nd.meldungen.append(f"✓ {name} gestrichen")
            return True
        if not idx:
            nd.stapel.pop()
            nd._pruef(f"{name}: kein eigener Absatz gefunden – nichts gestrichen")
            return True
        for i in reversed(idx):
            del l.zeilen[i]
            if i < len(l.zeilen) and not l.zeilen[i].strip() and (i == 0 or not l.zeilen[i - 1].strip() or self.m._BEF_ZEILE.match(l.zeilen[i - 1])):
                del l.zeilen[i]                              # die Leerzeile davor bleibt, die dahinter geht mit
        t = l.teile()[k]
        m = bre._TITEL_TEIL.search(l.zeilen[t.kopf]) if t.kopf >= 0 else None
        if m and m.group("s") and feld in ("sonographie", "mammographie"):
            z = l.zeilen[t.kopf]
            l.zeilen[t.kopf] = z[:m.start()] + (m.group("m") + (m.group("z") or "") if feld == "sonographie" else m.group("s")) + z[m.end():]
        if feld == "sonographie":
            for i in reversed(self.erg_idx(l, k)):
                for a, e in reversed(self.m._saetze(l.zeilen[i], self.m._punkt_vorn(l.zeilen[i], i == l.teile()[k].label))):
                    x = l.zeilen[i][a:e]
                    if bre._NUR_SONO.search(x):
                        self.m._satz_setzen(l, i, a, e, "")
                        l.hinweise.append("Ergebnis: Satz aus der Sonographie gestrichen")
                        break
                    if bre._VIELL_SONO.search(x):
                        l.hinweise.append(f"Ergebnis „{x}“ – stammt das aus der Sonographie? Bitte prüfen")
            self.m._nummern(l, k)
        elif feld == "mammographie":
            l.hinweise.append("Mammographie gestrichen – Ergebnis bitte prüfen")
        nd.meldungen.append(f"✓ {name} gestrichen")
        return True

    def wert_weg(self, l, k, art):
        """ACR- bzw. BI-RADS-Angabe aus dem Ergebnis nehmen → alter Wert oder ""."""
        alt = ""
        for i, a, e, va, ve in reversed(_wertstellen(l.zeilen, self.erg_idx(l, k), art)):
            z = l.zeilen[i]
            alt = z[va:ve]
            sa, se = next(((x, y) for x, y in self.m._saetze(z, self.m._punkt_vorn(z, i == l.teile()[k].label)) if x <= a < y), (0, len(z)))
            se = max(se, e)
            satz = z[sa:a] + z[e:se]
            if _NUR_SEITE.match(satz):
                self.m._satz_setzen(l, i, sa, se, "")
                continue
            m = re.match(r"\s*(?:beidseits|beidseitig|bds\.?)(?![\wäöüß])", z[e:se], _K)
            neu = z[sa:a] + z[e + (m.end() if m else 0):se]
            neu = re.sub(r"(?:\s*[,;/]\s*|\s+(?:und|sowie|entsprechend)\s*)(?=[.,;]|$)|^\s*[,;/]\s*", "", re.sub(r"\s{2,}", " ", neu)).strip()
            l.zeilen[i] = z[:sa] + neu + z[se:]
        return alt

    def werte_setzen(self, l, k, w):
        """Diktierten Wert eintragen: an der Stelle des alten, sonst in eigener Zeile unter dem letzten Punkt."""
        for art in ("acr", "birads"):
            v = str(w.get(art) or "").strip()
            if not v:
                continue
            da = _wertstellen(l.zeilen, self.erg_idx(l, k), art)
            if art == "birads":
                l.birads_neu, l.geleert = True, ""
            if len(da) > 1:
                l.rot.append(nb.PRUEF + f"{_NAME[art]} {v}: im Befund stehen mehrere Werte – bitte „Ersetze … durch …“ sagen")
                continue
            if da and _WERT_ZEILE.match(l.zeilen[da[0][0]]) and "." not in l.zeilen[da[0][0]].rstrip(" ."):
                i, _a, _e, va, ve = da[0]
                l.zeilen[i] = l.zeilen[i][:va] + v + l.zeilen[i][ve:]
                l.diktiert.append(l.zeilen[i].strip())
                continue
            self.wert_weg(l, k, art)
            self.wert_zeile(l, k, art, v)

    def wert_zeile(self, l, k, art, v):
        t, zu = l.teile()[k], zweit_zeilen(l.zeilen, l.teile()[k])
        neu = f"{_NAME[art]}: {v}"
        l.diktiert.append(neu)
        idx = [i for i in t.punkte + t.rest if i not in zu]
        werte = [i for i in idx if _WERT_ZEILE.match(l.zeilen[i])]
        if t.label < 0:
            ende = max([t.kopf] + [i for i in t.befund + t.rest if i not in zu])
            l.zeilen[ende + 1:ende + 1] = ["", "## Ergebnis", neu]
        elif art == "acr" and werte:
            l.zeilen.insert(werte[0], neu)
        else:
            l.zeilen.insert(max([t.label] + (werte or [i for i in t.punkte if i not in zu])) + 1, neu)

    def brust_satz(self, k, s):
        nd, m = self.nd, self.m
        sb = sp.streichbefehl(s)
        if sb:
            if sb[0]:
                nd._pruef(f"„{s.rstrip('.')}“: bitte Titel und „streichen“ getrennt sagen – nichts geändert")
                return True
            return self.abschnitt_weg(k, sb[1])
        ti = sp.titelansage(s)
        if ti:
            nd.aktuell = k
            l = nd._neu()
            t = l.teile()[k]
            if ti["zusatz"] and t.kopf >= 0:
                l.zeilen[t.kopf] = "## " + bre.titel_mit_zusatz(l.zeilen[t.kopf][3:], ti["zusatz"])
            return True
        e = sp.ergaenze_bei(s)
        s = e or s
        if not e and (m._FUEGE.match(nb._ohne_schluss(s)) or m.skor.korrektur(s) or m.stz.befehlssatz(s) or m._geruest_befehl(s)):
            return False
        if ng._nur_region(s):
            return False
        nd.saetze += 1
        nd.aktuell = k
        if self.an_text(k, s, None):
            return True
        if not sp.nachmasz(s) and not bre._werte(s)[1] and not sp.zerlegen(s)[1] and nd.ohne_ziel(s):
            nd.saetze -= 1
            return False
        self.neu_einfuegen(nd._neu(), k, s)
        return True

    def an_text(self, k, s, pos):
        """Maß, Wertung, Empfehlung, ACR/BI-RADS an ihre Stelle (ohne neue Läsion im Satz). → erledigt?"""
        nd, hin = self.nd, Hin()
        masz = sp.nachmasz(s)
        rest, grade, empf = (s, [], []) if masz else sp.zerlegen(s)
        kopf = bre._ERG_KOPF.match(rest)
        r2, w = ("", {}) if masz else bre._werte(rest)
        w = {a: v for a, v in w.items() if v}
        if not masz and (laesion(r2) or not (grade or empf or w)):
            return False
        if re.search(r"BI-?\s?RADS|(?<!\w)ACR(?!\w)", r2, _K):
            nd._pruef(f"„{s.rstrip('.')}“: mehrere Werte in einem Satz – bitte einzeln diktieren")
            return True
        l, ziel = nd.lage, ""
        if masz or grade or empf:
            txt = f"Mit {masz}." if masz else " ".join([bre._satz(sp.wertung_satz(g)) for g in grade] + empf)
            erg = None
            if masz:
                erg = bre._an_text(hin, l.text, pos, s, self.alt)
            else:
                x = bre._ziel(l.text, pos, self.alt)
                if x is not None and not any(y["erg"] for y in bre._partner(l.text, x)):      # Läsion steht noch nicht im Ergebnis
                    l2 = nd._neu()
                    self.punkt_dazu(l2, k, sp.kommas(bre._satz(x["satz"])), grade, empf)
                    ziel = "punkt"
                elif x is not None:
                    erg = bre._an_text(hin, l.text, pos, txt, self.alt)
            if ziel:
                pass
            elif erg is None:
                if empf and not grade and not masz and not bre._text_laesionen(l.text):       # Empfehlung zum ganzen Befund
                    l2 = nd._neu()
                    for x in empf:
                        empfehlung_dazu(self.m, l2, k, x)
                else:
                    wo = "Läsion nicht eindeutig" if bre._text_laesionen(l.text) else "keine Läsion im Befund"
                    nd._pruef(f"„{s.rstrip('.')}“ nicht eingefügt: {wo} – bitte mit der Läsion zusammen diktieren oder in ihren Satz klicken")
                    return True
            else:
                l2 = nd._neu()
                l2.zeilen = erg[0].split("\n")
                l2.diktiert += [x for z in l2.zeilen if z not in l.zeilen for x in bre._saetze(re.sub(r"^\s*\d+\.\s+", "", z)) if x not in l.text]
                if erg[1] is not None and pos is not None:
                    nd.pos = erg[1]
            nd._eingefuegt(txt.rstrip("."))
        else:
            l2 = nd._neu()
        if grade:
            self.birads_leeren(l2, k)
        if w:
            vor = l2.text
            self.werte_setzen(l2, k, w)
            if nd.pos is not None:
                nd.pos = self.m.ndc.mitnehmen(vor, l2.text, nd.pos)
            nd._eingefuegt(", ".join(f"{_NAME[a]}: {w[a]}" for a in ("acr", "birads") if w.get(a)))
        r2 = "" if _NUR_SEITE.match(re.sub(r"^\s*(?:Ergebnis|Zusammenfassung)\s*[:,]?", "", r2, flags=_K)) else bre._satz(r2)
        if r2:
            if pos is not None:
                nd.am_cursor(r2)
            elif kopf:
                self.m._punkt_dazu(l2, k, bre._satz(bre._ERG_KOPF.sub("", r2)))
            else:
                self.neu_einfuegen(l2, k, r2)
        return True

    def birads_leeren(self, l, k):
        """Neuer verdächtiger Befund: der alte BI-RADS gilt nicht mehr. Nie ein Vorschlag."""
        if l.birads_neu:
            return
        alt = self.wert_weg(l, k, "birads")
        if alt:
            l.geleert = alt

    def punkt_dazu(self, l, k, text, grade, empf):
        """Läsion als Ergebnispunkt; fällt ein Normal-Ergebnis weg, bleiben ACR und BI-RADS daraus stehen."""
        teile = l.teile()
        vorher = {}
        for a in ("acr", "birads"):
            da = _wertstellen(l.zeilen, self.erg_idx(l, k), a)
            if da:
                vorher[a] = l.zeilen[da[0][0]][da[0][3]:da[0][4]]
        text = " ".join([text] + [sp.wertung_satz(g) for g in grade[-1:]] + [e for e in empf if bre._norm(e) not in bre._norm(text)])
        da = None
        for i in teile[k].punkte:                            # dieselbe Läsion steht schon als Punkt: ein Punkt, kein zweiter
            z = l.zeilen[i]
            sz = self.m._saetze(z, self.m._punkt_vorn(z, i == teile[k].label))
            if sz and laesion(z[sz[0][0]:sz[0][1]]) and laesion(text) and bre._gleiche_laesion(z[sz[0][0]:sz[0][1]], text):
                da = None if da else (i, *sz[0])
        if da:
            i, a, e = da
            z = l.zeilen[i]
            erst = bre._saetze(text)
            neu = sp.zusammenfassen(z[a:e], re.sub(r"^\s*(?:sonogra(?:ph|f)isch\w*|im\s+ultraschall)\s+", "", erst[0], flags=_K))
            l.zeilen[i] = z[:a] + " ".join([neu] + [x for x in erst[1:] if bre._norm(x) not in bre._norm(z)]) + z[e:]
            l.diktiert.append(neu)
            w = sp.widerspruch(z[a:e], erst[0])
            if w:
                l.hinweise.append(w)
        else:
            self.m._punkt_dazu(l, k, text, normal_weg=bool(laesion(text)) or not _zyste(text))
        for a, v in vorher.items():
            if not _wertstellen(l.zeilen, self.erg_idx(l, k), a):
                self.wert_zeile(l, k, a, v)
                l.diktiert.pop()

    def neu_einfuegen(self, l, k, s):
        """Neuer Satz: Beschreibung in ihren Absatz, Läsion dazu als Ergebnispunkt mit Wertung und Empfehlung."""
        nd = self.nd
        kopf = bre._ERG_KOPF.match(s)
        rest, grade, empf = sp.zerlegen(s[kopf.end():] if kopf else s)
        r0, w = bre._werte(rest) if rest else ("", {})
        w = {a: v for a, v in w.items() if v}
        label = bre._LABEL_RX.match(r0)
        text = bre._satz(bre._LABEL_RX.sub("", r0, count=1) if label else r0)
        teil_s = [x for x in bre._saetze(text)]
        lae = [x for x in teil_s if laesion(x)]
        zyste = [x for x in teil_s if _zyste(x) and x not in lae]
        boese = bool(grade) or any(not bre._BENIGN.search(x) for x in lae)
        if w.get("birads"):
            l.birads_neu = True
        if kopf:
            if boese:
                self.birads_leeren(l, k)
            self.punkt_dazu(l, k, text, grade, empf)
        else:
            if text:
                self.ins_feld(l, k, text, sp.feld(label.group(1)) if label else "")
            if lae:
                if boese:
                    self.birads_leeren(l, k)
                self.punkt_dazu(l, k, sp.kommas(text), grade, empf)
                self.normal_folgen(l, k, lae, text)
            elif zyste:
                self.punkt_dazu(l, k, text, grade, empf)
                self.normal_folgen(l, k, zyste, text)
            elif grade or empf:
                for x in [sp.wertung_satz(g) for g in grade] + empf:
                    empfehlung_dazu(self.m, l, k, x)
            elif text:
                self.m._folgen(l, k, teil_s, [], self.nd.h.vorlage)
                self.tast_folgen(l, k, teil_s)
        if w:
            self.werte_setzen(l, k, w)
        nd._eingefuegt(s.rstrip("."))

    def ins_feld(self, l, k, text, feld):
        """Beschreibung ans Ende ihres Absatzes (Inspektion / Mammographie / Sonographie)."""
        m, f = self.m, self.felder(l, k)
        titel = l.teile()[k].titel
        hat = {x for _i, x in f}
        nur_sono = "ammogra" not in titel and "mammographie" not in hat
        if not feld:
            feld = ("inspektion" if sp.INSP_IMMER.search(text) and not sp.funde(text.replace("Resistenz", "")) else
                    "sonographie" if nur_sono or sp.SONO_WORT.search(text) or "sonographie" in hat and re.search(r"zyst|solide|lymphknot", text, _K) else "mammographie")
        if text in " ".join(l.zeilen[i] for i, _f in f):
            return
        l.diktiert += [x for x in bre._saetze(text)]
        idx = [i for i, x in f if x == feld]
        if idx:
            z = l.zeilen[idx[-1]]
            if z.rstrip()[-1:] in ".!?:":
                l.zeilen[idx[-1]] = z.rstrip() + " " + text
            else:
                l.zeilen.insert(idx[-1] + 1, text)
            return
        if not any(x for _i, x in f):                        # freier Text ohne Absatz-Überschriften
            m._befund_dazu(l, k, [text], None)
            return
        folge = list(bre.LABEL)
        name = f"{bre.LABEL[feld]}: {text}"
        nach = [i for i, x in f if x in folge and folge.index(x) > folge.index(feld)]
        if nach:
            l.zeilen[nach[0]:nach[0]] = [name, ""]
        else:
            l.zeilen[f[-1][0] + 1:f[-1][0] + 1] = ["", name]
        if feld == "sonographie" and not re.search(r"sono|ultraschall", titel, _K):
            l.hinweise.append("Titel nennt keinen Ultraschall – bitte prüfen")

    def tast_folgen(self, l, k, saetze):
        """Neuer Tastbefund: „Keine palpablen Resistenzen.“ und „Unauffällig.“ im selben Absatz stimmen nicht mehr."""
        tast = [s for s in saetze if re.search(r"palpab|tastbar|resistenz|tastbefund|einziehung|rötung|schwellung|sekretion", s, _K) and not bre._KEIN.match(s)
                and not re.search(r"unauffällig|o\.\s?B", s, _K)]
        if not tast:
            return
        knoten = any(re.search(r"palpab|tastbar|resistenz|tastbefund", s, _K) for s in tast)
        standard = {bre._norm(x) for x in bre._saetze(bre._N_INSP)}
        for i, f in reversed(self.felder(l, k)):
            if f != "inspektion":
                continue
            kopf = bre._LABEL_RX.match(l.zeilen[i])
            for a, e in reversed(self.m._saetze(l.zeilen[i], kopf.end() if kopf else 0)):
                x = l.zeilen[i][a:e]
                if x in l.diktiert or not (re.match(r"\s*(?:unauffällig|o\.\s?B)", x, _K) or knoten and bre._KEIN.match(x) and re.search(r"palpab|tastbar|resistenz", x, _K)):
                    continue
                if bre._norm(x) in standard:
                    l.zeilen[i] = (l.zeilen[i][:a] + l.zeilen[i][e:].lstrip()).rstrip()
                else:
                    l.reibung.append((x, tast[0]))

    def normal_folgen(self, l, k, lae, text):
        """Normalsätze desselben Absatzes, denen die neue Läsion widerspricht: freigegebene Standardsätze werden gekürzt, andere bleiben stehen (Hinweis)."""
        standard = {bre._norm(x) for t in (bre._N_INSP, *bre._N_MAMMO, *(bre._N_SONO.format(seite=s) for s in ("beidseits", "rechts", "links"))) for x in bre._saetze(t)}
        standard |= {bre._norm(x) for name, v in self.nd.h.templates.items() if "mamm" in name for z in str(v.get("body") or "").split("\n")
                     for x in bre._saetze(bre._LABEL_RX.sub("", z, count=1))}
        felder = self.felder(l, k)
        hier = {f for i, f in felder if text in l.zeilen[i]}
        for i, f in reversed(felder):
            if f not in hier:
                continue
            kopf = bre._LABEL_RX.match(l.zeilen[i])
            for a, e in reversed(self.m._saetze(l.zeilen[i], kopf.end() if kopf else 0)):
                x = l.zeilen[i][a:e]
                if x in l.diktiert:
                    continue
                neu = x
                for s in lae:
                    for f in sp.funde(s):
                        neu = ba.normal_kuerzen(neu, [f[2]], {ba._seite(s)} - {""}, "") if neu else neu
                    if _zyste(s) and re.search(_L + r"(?:kein\w*|ohne)" + _R, neu, _K):
                        neu = re.sub(r"(?:\s+oder)?\s+zystische[rnsm]?(?=\s)|zystische[rnsm]?\s+oder\s+", "", neu, flags=_K)
                if neu == x:
                    continue
                if bre._norm(x) in standard:
                    neu = bre._ODER.sub(r"\1 oder \2", neu)
                    z = l.zeilen[i]
                    l.zeilen[i] = z[:a] + neu + (z[e:] if neu else z[e:].lstrip())
                    l.zeilen[i] = l.zeilen[i].rstrip() if not z[e:].strip() else l.zeilen[i]
                    if neu:
                        l.folge.append(neu)
                else:
                    l.reibung.append((x, lae[0]))
        for i in self.erg_idx(l, k):
            for a, e in self.m._saetze(l.zeilen[i], self.m._punkt_vorn(l.zeilen[i], i == l.teile()[k].label)):
                x = l.zeilen[i][a:e]
                if x not in l.diktiert and re.match(r"\s*(?:kein\w*|ohne)\s.*(?:maligni|suspekt|auffällig)", x, _K) and any(laesion(s) and not bre._BENIGN.search(s) for s in lae):
                    l.reibung.append((x, lae[0]))

    # ── am Cursor ──
    def cursor_satz(self, s):
        """Satz bei gesetztem Cursor: Maß, Wertung, Empfehlung, ACR/BI-RADS gehen an ihre Stelle, die Beschreibung an den Cursor. → erledigt?"""
        nd = self.nd
        i, _c = self.m._zeile_von(nd.lage.text, nd.pos)
        teile = nd.lage.teile()
        k = next((k for k, t in enumerate(teile) if t.kopf <= i < t.ende or i < t.ende), None)
        if k is None or k not in self.brust_teile(teile):
            return False
        with _mehr():
            s = self.hoeren(s)
            if self.an_text(k, s, nd.pos):
                return True
            t = teile[k]
            rest, grade, empf = sp.zerlegen(s)
            r0, w = bre._werte(rest) if rest else ("", {})
            w = {a: v for a, v in w.items() if v}
            lae = [x for x in bre._saetze(r0) if laesion(x)]
            if not lae:
                return False
            im_erg = t.label >= 0 and i >= t.label
            nd.am_cursor(bre._satz(r0) if not im_erg and (grade or empf or w) else bre._satz(r0) if w else s)
            l, vor = nd.lage, nd.lage.text
            if w.get("birads"):
                l.birads_neu = True
            if grade or any(not bre._BENIGN.search(x) for x in lae):
                self.birads_leeren(l, k)
            if (grade or empf) and not im_erg:
                self.punkt_dazu(l, k, sp.kommas(bre._satz(r0)), grade, empf)
            if w:
                self.werte_setzen(l, k, w)
            nd.pos = self.m.ndc.mitnehmen(vor, l.text, nd.pos) if l.text != vor else nd.pos
        return True

    # ── Hinweise neben dem Befund ──
    def hinweise(self, l):
        out, teile = list(dict.fromkeys(l.hinweise)), l.teile()
        if self.dexa_teile(teile):
            out.append(H_DEXA)
            w, alt = self.werte(l), set(self.b["text"].split("\n"))
            for s in self.dexa_saetze(l):
                t = [v for o, v in w["T"] if not _orte(s) or o in _orte(s)]
                if t and "osteoporose" in _kategorie(s) and -2.5 < min(t) and not any(s in z for z in alt) and not _UNSICHER.search(s):
                    out.append(f"Osteoporose bei T-Wert {_wert_text(min(t))} – bitte prüfen")
        for k in self.brust_teile(teile):
            idx = self.erg_idx(l, k)
            da = _wertstellen(l.zeilen, idx, "birads")
            if not da and l.geleert:
                out.append(f"Neuer verdächtiger Befund – BI-RADS {l.geleert} entfernt, BI-RADS bitte diktieren")
            cas = _stufe((self.b.get("birads_cas") or {}).get("birads"))
            hier = {_stufe(l.zeilen[i][va:ve]) for i, _a, _e, va, ve in da} - {""}
            if cas and hier and hier != {cas}:
                out.append(f"BI-RADS im CAS: {cas}, im Befund: {', '.join(sorted(hier))} – bitte im CAS prüfen")
            elif cas and l.geleert and not da:
                out.append(f"BI-RADS im CAS: {cas} – bitte im CAS prüfen")
            if l.text != self.b["text"] and any(_ZWEIT.search(l.zeilen[i]) for i in zweit_zeilen(l.zeilen, teile[k])):
                out.append("Zweitbefund ist schon eingetragen – bleibt unverändert")
        return list(dict.fromkeys(out))


@contextlib.contextmanager
def _mehr():
    marke = ba.MEHR.set(True)
    try:
        yield
    finally:
        ba.MEHR.reset(marke)


def empfehlung_dazu(m, l, k, satz):
    """Empfehlung/Wertung ohne Läsion: hinter ein einzelnes Normal-Ergebnis („Unauffälliger Befund. Kontrolle …“), sonst eigener Punkt."""
    t = l.teile()[k]
    if len(t.punkte) == 1 and m._ist_normal_ergebnis(l.zeilen[t.punkte[0]][m._punkt_vorn(l.zeilen[t.punkte[0]], t.punkte[0] == t.label):]):
        z = l.zeilen[t.punkte[0]].rstrip()
        l.zeilen[t.punkte[0]] = z + ("" if z[-1:] in ".!?" else ".") + " " + satz
        l.diktiert.append(satz)
        return
    m._punkt_dazu(l, k, satz, normal_weg=False)


def erg_dazu(m, l, k, satz):
    """Satz in die Beurteilung der Knochendichte: fortlaufender Text, bestehende Nummern gehen weiter; nichts sonst ändert sich."""
    t = l.teile()[k]
    l.diktiert.append(satz)
    if t.label < 0:
        ende = max([t.kopf] + t.befund + t.rest)
        l.zeilen[ende + 1:ende + 1] = ["", "## Ergebnis", satz]
        return
    if not t.punkte:
        l.zeilen.insert(t.label + 1, satz)
        return
    i = t.punkte[-1]
    n = m._NR.match(l.zeilen[i])
    l.zeilen.insert(i + 1, (f"{int(n.group(2)) + 1}{n.group(3)}{n.group(4)}" if n else "") + satz)


def fehlt_gesperrt(fest, text):
    """Stehen alle gesperrten Stücke („z“ = ganze Zeile, „s“ = Satz) unverändert und in derselben Reihenfolge im Text? → erstes fehlendes
    Stück oder ""."""
    voll, pos = "\n" + "\n".join(z.rstrip() for z in text.split("\n")) + "\n", 0
    for art, s in fest:
        i = voll.find(f"\n{s}\n" if art == "z" else s, pos)
        if i < 0 or art == "s" and (voll[i - 1:i].isalnum() or not voll[i + len(s):i + len(s) + 1].isspace()):
            return s
        pos = i + len(s) + (1 if art == "z" else 0)
    return ""


def ist_dexa_text(lesen, bestand):
    return any(ist_dexa_titel(t.titel) or not t.titel and bestand.get("nur_dexa") for t in lesen(bestand["text"].split("\n")))


def eol_gesperrt(lage, lesen, info, text):
    """Letzte Sperre vor dem Ablegen (auch für von Hand Geändertes): Messwerte und Zweitbefund unverändert? → Hinweis oder ""."""
    import nachdiktat as m  # noqa: PLC0415
    l = lage(info["alt"])
    l.nur_dexa = bool(info.get("nur_dexa"))
    z = Spezial.__new__(Spezial)
    z.m, z.b = m, {"text": info["alt"], "nur_dexa": info.get("nur_dexa")}
    g = fehlt_gesperrt(z.fest(l), text)
    if not g:
        return ""
    return (f"{ZWEIT_ZU} und wurde verändert" if _ZWEIT.search(g) else f"{MESSWERT_ZU} und wurden verändert") + " – nichts abgelegt, der Text bleibt stehen („Reset“ holt den Befund zurück)"
