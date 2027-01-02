"""kaiscribe-brust-regeln-0101-n1 (Georg Riegler 01.01.2027): Regeln für Mammographie und Mammasonographie, Schalter brust_regeln.

Hülle um nur_befund.fall_rendern (Übung und EXE rechnen dasselbe):
vorbereiten  – liest das Diktat Satz für Satz: Beschreibung bleibt Befund; Wertung, Empfehlung und Werte werden gemerkt; Maße kommen in
               den Satz ihrer Läsion; Abschnitte streichen, Titelansage, Standardbefund.
abschliessen – Ergebnis je Läsion ein Punkt (Beschreibung, Wertung, Empfehlung), ACR/BIRADS darunter, Titel passend zum Inhalt,
               Hinweise neben statt im Befund.
Außerdem für alle Untersuchungen: Empfehlungen stehen nur im Ergebnis (empfehlungen_ins_ergebnis)."""
import re

import befund_regeln as br
import birads_auswahl as ba
import brust_sprache as sp
import cas_vorlagen as cv
import normalgeruest as ng
import nur_befund as nb
import voruntersuchung as vu

_K = re.I
LABEL = {"inspektion": "Inspektion und Palpation", "mammographie": "Mammographie", "sonographie": "Sonographie"}
_LABEL_RX = re.compile(r"^\s*(Inspektion(?:\s+und\s+Palpation)?|Palpation|Mammogra(?:ph|f)ie|(?:Mamma)?-?[Ss]onogra(?:ph|f)ie|Ultraschall)\s*:\s*", _K)
_WERT = re.compile(r"^\s*(?P<k>ACR|BI-?RADS)\s*:\s*(?P<v>.*?)\s*$", _K)
_BENIGN = re.compile(r"insuspekt|nicht\s+suspekt|benign|gutartig|fibroadenom|lipom|(?<![\wäöüß])zyste|narbe|typisch\s+benigne|größenkonstant|unverändert", _K)
_ODER = re.compile(r"(Kein Nachweis einer [^,.;]+), (einer [A-ZÄÖÜ][\wäöüß]+\.)")      # gekürzter Standardsatz
_NEU = re.compile(r"(?<![\wäöüß])neu(?:\s|e[rnsm]?\s|aufgetr)", _K)
_TITEL_TEIL = re.compile(r"(?P<m>Mammogra(?:ph|f)ie\s+(?:beidseits|rechts|links))(?P<u>\s+und\s+(?P<s>Mammasonogra(?:ph|f)ie\s+(?:beidseits|rechts|links)))?(?P<z>\s*(?:[–-]\s*Screening|,\s*kurativ))?", _K)
ZUSATZ = {"screening": " – Screening", "kurativ": ", kurativ"}
H_BIRADS, H_ACR = nb.BIRADS_FEHLT, "ACR bitte diktieren"
H_WAHL = "Auswahl geändert – Ergebnis bitte prüfen"
H_SONO_CAS = "Ultraschall im CAS nicht eingetragen"
H_SONO_FEHLT = "Sonographie bitte diktieren"
H_ZUSATZ = "Titel: Screening oder kurativ? Bitte diktieren"


def _norm(s):
    return re.sub(r"[^\wäöüß]+", " ", str(s or "").lower()).strip()


def _saetze(t):
    return [t[a:e].strip() for a, e in br.saetze_mit_lage(t or "") if t[a:e].strip()]


# ───────────── CAS ─────────────
def _seite_cas(leistungen, sono):
    """Seite der Mammographie- bzw. Ultraschall-Leistung, wenn alle dieselbe eine Seite nennen, sonst ""."""
    s = {str(l.get("seite") or "").strip().lower() for l in map(_d, leistungen or []) if (sono_im_cas if sono else mammo_im_cas)([l])}
    return s.pop() if len(s) == 1 and s <= {"rechts", "links"} else ""


def _brust_leistung(l):
    return ba.ist_brust("", [l]) or str((l or {}).get("vorlage") or "").startswith(("mammographie", "mammasono"))


def _d(l):
    return l if isinstance(l, dict) else vars(l) if hasattr(l, "__dict__") else {}


def sono_im_cas(leistungen):
    return any(str(l.get("vorlage") or "").startswith("mammasono") or re.search(r"(?:sono|ultraschall)[^\n]*(?:mamma|brust)|(?:mamma|brust)[^\n]*(?:sono|ultraschall)", str(l.get("text") or ""), _K)
               for l in map(_d, leistungen or []))


def mammo_im_cas(leistungen):
    return any(str(l.get("vorlage") or "").startswith("mammographie") or re.search(r"mammogra|tomosynth", str(l.get("text") or ""), _K) for l in map(_d, leistungen or []))


def zusatz_aus_cas(leistungen):
    """CAS-Leistung → "screening" | "kurativ" | "" (unbekannt: nie raten)."""
    art = set()
    for l in map(_d, leistungen or []):
        t, k = str(l.get("text") or ""), str(l.get("kurz") or "").strip().lower()
        if not (str(l.get("vorlage") or "").startswith("mammographie") or re.search(r"mammogra|tomosynth", t, _K)):
            continue
        if l.get("mammo") in ("screening", "kurativ"):
            art.add(l["mammo"])
        elif re.search(r"screening|rescreen", t, _K) or k in ("mams", "mamsre"):
            art.add("screening")
        elif re.search(r"kontrolle|kurativ|diagnostisch", t, _K) or k in ("mam2", "mam4"):
            art.add("kurativ")
    return art.pop() if len(art) == 1 else ""


def titel_mit_zusatz(titel, zusatz):
    """„Mammographie beidseits und Mammasonographie beidseits“ → „… – Screening“ bzw. „…, kurativ“; ohne Mammographie unverändert."""
    m = _TITEL_TEIL.search(titel or "")
    if not m or not zusatz:
        return titel
    return titel[:m.start()] + m.group("m") + (m.group("u") or "") + ZUSATZ[zusatz] + titel[m.end():]


def geruest_abschnitt(text, leistungen):
    """Brust-Abschnitt des Grundgerüsts: Titelzusatz aus dem CAS, „O.B..“ → „O.B.“."""
    teile, i = _teilen(text)
    if i is None:
        return text
    alt = "\n".join(teile[i]["zeilen"]).strip()
    z = alt.split("\n")
    if z[0].startswith("## "):
        z[0] = "## " + titel_mit_zusatz(z[0][3:], zusatz_aus_cas(leistungen))
        for wort, seite in (("Mammogra(?:ph|f)ie", _seite_cas(leistungen, False)), ("Mammasonogra(?:ph|f)ie", _seite_cas(leistungen, True))):
            if seite:                                  # einseitige Leistung: Titel mit dieser Seite
                z[0] = re.sub(rf"({wort}\s+)beidseits", rf"\g<1>{seite}", z[0], flags=_K)
    return text.replace(alt, re.sub(r"(?<![\wäöüß])(o\.\s?B)\.\s*\.+", r"\1.", "\n".join(z), flags=_K), 1)


# ───────────── Abschnitt lesen und schreiben ─────────────
class Abschnitt:
    """Brust-Abschnitt: Titel, Befundzeilen (so wie sie dastehen), Ergebnispunkte ohne Nummer, Werte."""

    def __init__(self, zeilen):
        self.titel, self.befund, self.punkte, self.werte, wo = "", [], [], {}, "kopf"
        self.kopf = []
        for z in zeilen:
            k = z.strip().lower().rstrip(":")
            if k in ("## befund", "## ergebnis"):
                wo = k[3:]
            elif wo == "kopf":
                if z.startswith("## "):
                    self.titel = z[3:].strip()
                elif z.strip():
                    self.kopf.append(z)
            elif wo == "befund":
                self.befund.append(z)
            elif z.strip():
                m = _WERT.match(z)
                if m:
                    self.werte["acr" if m.group("k").upper() == "ACR" else "birads"] = m.group("v")
                else:
                    self.punkte.append(re.sub(r"^\s*\d+\.\s+", "", z).strip())

    def feld_zeilen(self):
        """→ [(Zeilennummer, Feld)] – Feld gilt bis zur nächsten Überschrift."""
        f, out = "", []
        for i, z in enumerate(self.befund):
            m = _LABEL_RX.match(z)
            f = sp.feld(m.group(1)) if m else f if z.strip() else ""
            if z.strip() and not z.strip().startswith("⚠"):
                out.append((i, f))
        return out

    def befund_saetze(self):
        """→ [(Satz ohne Überschrift, Feld, Zeile)]"""
        return [(s, f, i) for i, f in self.feld_zeilen() for s in _saetze(_LABEL_RX.sub("", self.befund[i], count=1))]

    def hat(self, feld):
        return any(f == feld for _i, f in self.feld_zeilen())

    def satz_weg(self, satz, zeile):
        z = self.befund[zeile]
        a = z.find(satz)
        if a < 0:
            return
        neu = re.sub(r"[ \t]{2,}", " ", z[:a] + z[a + len(satz):]).rstrip()
        self.befund[zeile] = "" if not _LABEL_RX.sub("", neu, count=1).strip() else neu

    def dazu(self, feld, satz):
        """Satz ans Ende des Absatzes; fehlt der Absatz, an seiner Stelle neu."""
        idx = [i for i, f in self.feld_zeilen() if f == feld]
        if idx:
            self.befund[idx[-1]] = self.befund[idx[-1]].rstrip() + " " + satz
            return
        folge = list(LABEL)
        nach = [i for i, f in self.feld_zeilen() if f in folge and folge.index(f) > folge.index(feld)]
        zeile = f"{LABEL[feld]}: {satz}"
        if nach:
            self.befund[nach[0]:nach[0]] = [zeile, ""]
        else:
            while self.befund and not self.befund[-1].strip():
                self.befund.pop()
            self.befund += ([""] if self.befund else []) + [zeile]

    def feld_weg(self, feld):
        """Überschrift und alle Sätze des Abschnitts → entfernte Sätze."""
        weg = [s for s, f, _i in self.befund_saetze() if f == feld]
        raus = {i for i, f in self.feld_zeilen() if f == feld}
        self.befund = [z for i, z in enumerate(self.befund) if i not in raus]
        return weg

    def text(self):
        b = re.sub(r"\n{3,}", "\n\n", "\n".join(self.befund)).strip("\n")
        t = ([f"## {self.titel}"] if self.titel else []) + self.kopf + ["", "## Befund"] + ([b] if b else [])
        erg = [p for p in self.punkte if p] + [f"{n}: {self.werte[k]}" for k, n in (("acr", "ACR"), ("birads", "BIRADS")) if str(self.werte.get(k) or "").strip()]
        return "\n".join(t + (["", "## Ergebnis"] + erg if erg else [])).strip()


def _teilen(text):
    """→ (Abschnitte, Index des Brust-Abschnitts oder None)."""
    teile, idx = nb.mammo_teile(text or "")
    return teile, idx[0] if idx else None


def _mit_abschnitt(text, fn):
    """Brust-Abschnitt im Text durch fn(Abschnitt) ändern; alles andere bleibt Zeichen für Zeichen."""
    teile, i = _teilen(text)
    if i is None:
        return text
    a = Abschnitt(teile[i]["zeilen"])
    fn(a)
    alt = "\n".join(teile[i]["zeilen"]).strip()
    return text.replace(alt, a.text(), 1)


# ───────────── Standardbefund (Text von Georg Riegler freigegeben 01.01.2027) ─────────────
_N_INSP = "Unauffällig. Keine palpablen Resistenzen."
_N_MAMMO = ("Symmetrisches Drüsenparenchym beidseits. ", "Kein Nachweis einer suspekten Herdläsion, einer Architekturstörung oder suspekter Verkalkungen. Subcutis und Cutis unauffällig.")
_N_SONO = "Kein Nachweis einer soliden oder zystischen Herdläsion. Unauffällige Lymphknoten {seite} axillär."
_N_ERG = "Unauffälliger Befund."


def standardbefund(a, felder):
    """Normaltext in den leeren Abschnitt a; einseitig ohne den Satz zur Symmetrie (ein Vergleich beider Seiten wäre nicht belegt)."""
    seite = ng.titel_seite(a.titel) or "beidseits"
    a.befund = [f"{LABEL['inspektion']}: {_N_INSP}"]
    if "mammographie" in felder:
        a.befund += ["", f"{LABEL['mammographie']}: " + ("" if seite in ("rechts", "links") else _N_MAMMO[0]) + _N_MAMMO[1]]
    if "sonographie" in felder:
        a.befund += ["", f"{LABEL['sonographie']}: " + _N_SONO.format(seite=seite)]
    a.punkte = [_N_ERG]


# ───────────── Vorbereiten ─────────────
_BRUST_WORT = re.compile(r"quadrant|mamma|brust|mammo|BI-?\s?RADS|(?<![\w])ACR|palpab|mastopath|mikrokalk|inspektion|drüsen|parenchym", _K)
_TRENN = re.compile(r"[,;]\s*(?=(?:bitte\s+)?(?:korrigier|ergänz|schreib)\w*\s+(?:bei|beim|unter|in|im|zu|zur)\s)", _K)
_VB_DATUM = re.compile(re.escape(vu.GERUEST_VB_PRUEF.split("{d}")[0]) + r"(\d{1,2}\.\d{1,2}\.\d{4})")
_KEIN_VB = vu.GERUEST_KEIN_VB.split("{grund}")[0]
_NUR_SONO = re.compile(r"sonogra|ultraschall|echo(?:arm|reich|leer|gen)|schall", _K)
_VIELL_SONO = re.compile(r"zyst|lymphknot", _K)
_TAST = re.compile(r"tastbar|palpab|resistenz|einziehung|narbe|tastbefund|rötung|schwellung|sekretion", _K)
_KEIN = re.compile(r"^\s*(?:kein\w*|ohne|nicht)(?![\wäöüß])", _K)
_ERG_KOPF = re.compile(r"^\s*(?:(?:im\s+)?Ergebnis|Zusammenfassung)\s*[:,]?\s+(?=\S)", _K)


class Lauf:
    def __init__(self):
        self.saetze = []           # {ev, text, orig, lae, feld, grad, empf, datum}
        self.lose = []             # Wertung/Empfehlung ohne erkennbare Läsion: [([Grade], [Empfehlungen])]
        self.hinweise, self.meldungen = [], []
        self.sono_weg = False
        self.titel = None          # Titelansage
        self.hand = False
        self.feld = False          # Grundlage ist der von Hand geänderte Text im Feld
        self.vb_werte = {}         # ACR/BI-RADS des Gerüsts dazu (nur diese sind übernommen)
        self.diktat = False        # wurde überhaupt etwas diktiert?
        self.werte = False         # BI-RADS diktiert
        self.grund = ""
        self.leistungen = []
        self.datum = ""

    def hinweis(self, h):
        if h not in self.hinweise:
            self.hinweise.append(h)


def _werte(t):
    return vu.mk.werte_aus_text(t or "")


def _satz(t):
    t = (t or "").strip()
    return "" if not re.search(r"[\wäöüß]", t) else (t[:1].upper() + t[1:]).rstrip() + ("" if t.rstrip()[-1:] in ".!?" else ".")


def _gleiche_laesion(a, b):
    """Dieselbe Seite und derselbe Ort (Quadrant/Uhrzeit)? None = Ort fehlt oder ist anders angegeben."""
    (s1, o1), (s2, o2) = sp.ort(a), sp.ort(b)
    if s1 and s2 and s1 != s2:
        return False
    return True if s1 and s1 == s2 and o1 and o1 == o2 else None


def _ist_rueck(s):
    b = nb.befehl(s)
    return b is not None and b.art == "rueckgaengig"


# Nachtrag an einem schon gezeigten Text (Cursor oder von Hand geänderter Befund)
VERNEINT = re.compile(r"\s*(?:(?:derzeit|weiterhin|aktuell|beidseits|rechts|links)\s+)?(?:kein\w*|ohne|weder)(?![\wäöüß])", _K)     # „Kein Nachweis einer Herdläsion, einer Architekturstörung oder …“


def _text_laesionen(text):
    """→ [{von, bis, satz, erg}] der Auffälligkeiten im Brust-Abschnitt des gezeigten Texts."""
    out, pos, erg, brust = [], 0, False, "## " not in text
    for z in text.split("\n"):
        if z.startswith("## "):
            k = z[3:].strip().lower().rstrip(":")
            if k in ("befund", "ergebnis"):
                erg = k == "ergebnis"
            else:
                brust, erg = ba.ist_brust(z, []), False
        elif brust and not z.strip().startswith("⚠"):
            kopf = (_LABEL_RX.match(z) or re.match(r"\s*\d+\.\s+", z) or re.match("", z)).end()
            for a, e in br.saetze_mit_lage(z):
                a = max(a, kopf)
                if e > a and sp.funde(z[a:e]) and not VERNEINT.match(z[a:e]):
                    out.append({"von": pos + a, "bis": pos + e, "satz": z[a:e], "erg": erg, "zeile": (pos, pos + len(z))})
        pos += len(z) + 1
    return out


def _tausch(text, pos, a, e, neu):
    if pos is not None:
        pos = pos + len(neu) - (e - a) if pos >= e else min(pos, a + len(neu)) if pos > a else pos
    return text[:a] + neu + text[e:], pos


def _ziel(text, pos, alt=()):
    """Gemeinte Läsion: am Cursor (ihr Satz, derselbe Absatz davor), sonst die einzige. alt = Gerüstsätze (übernommen: nie gemeint)."""
    l = _text_laesionen(text)
    if pos is not None:
        nah = [x for x in l if x["von"] <= pos <= x["bis"] + 1] or [x for x in l if x["zeile"][0] <= pos <= x["zeile"][1] and x["bis"] <= pos][-1:]
        if nah:
            return nah[-1]
    l = [x for x in l if _norm(x["satz"]) not in alt] or l
    return l[0] if l and all(x is l[0] or _gleiche_laesion(l[0]["satz"], x["satz"]) for x in l) else None


def _partner(text, x):
    """Alle Stellen derselben Läsion: wortgleich, sonst gleiche Seite und gleicher Ort (nur wenn eindeutig)."""
    l = _text_laesionen(text)
    gleich = [y for y in l if _norm(y["satz"]) == _norm(x["satz"])]
    for erg in (False, True):
        if not any(y["erg"] == erg for y in gleich):
            da = [y for y in l if y["erg"] == erg and _gleiche_laesion(x["satz"], y["satz"])]
            gleich += da if len(da) == 1 else []
    return sorted(gleich, key=lambda y: -y["von"])


_W_DA = re.compile(r"\s*Die Veränderung als [\wäöüß ]+? zu werten\.")


def _wert_zeile(text, pos, name, wert):
    """„ACR: 3“ / „BIRADS: 4“ unter den letzten Ergebnispunkt des Brust-Abschnitts, je eigene Zeile."""
    zeilen = text.split("\n")
    kopf = next((i for i, z in enumerate(zeilen) if z.startswith("## ") and ba.ist_brust(z, [])), 0)
    ende = next((i for i in range(kopf + 1, len(zeilen)) if zeilen[i].startswith("## ") and zeilen[i][3:].strip().lower().rstrip(":") not in ("befund", "ergebnis")), len(zeilen))
    erg = next((i for i in range(kopf, ende) if zeilen[i].strip().lower().rstrip(":") == "## ergebnis"), None)
    ab = lambda i: sum(len(z) + 1 for z in zeilen[:i])     # noqa: E731
    neu = f"{name}: {wert}"
    if erg is None:
        letzte = max((i for i in range(kopf, ende) if zeilen[i].strip()), default=ende - 1)
        e = ab(letzte) + len(zeilen[letzte])
        return _tausch(text, pos, e, e, "\n\n## Ergebnis\n" + neu)
    da = {("ACR" if m.group("k").upper() == "ACR" else "BIRADS"): i for i in range(erg, ende) if (m := _WERT.match(zeilen[i]))}
    if name in da:
        i = da[name]
        return _tausch(text, pos, ab(i), ab(i) + len(zeilen[i]), neu)
    if name == "ACR" and "BIRADS" in da:
        i = da["BIRADS"]
        return _tausch(text, pos, ab(i), ab(i), neu + "\n")
    letzte = max((i for i in range(erg, ende) if zeilen[i].strip()), default=erg)
    e = ab(letzte) + len(zeilen[letzte])
    t, _p = _tausch(text, None, e, e, "\n" + neu)
    return t, pos


def _an_text(lauf, text, pos, s, alt=()):
    """Nachdiktat an gezeigtem Text: Maß, Wertung, Empfehlung, ACR/BI-RADS an ihre Stelle. → (Text, Cursor, Rest des Satzes) oder None."""
    masz = sp.nachmasz(s)
    if masz:
        x = _ziel(text, pos, alt)
        if x is None or sp.hat_masz(x["satz"]):
            if _text_laesionen(text):
                lauf.hinweis(f"Größe „{masz}“: Läsion nicht eindeutig – bitte prüfen")
            return None
        neu = sp.masz_einbauen(x["satz"], masz)
        for y in _partner(text, x) if neu else ():
            z = neu if y["satz"] == x["satz"] else sp.masz_einbauen(y["satz"], masz) if not sp.hat_masz(y["satz"]) else None
            if z:
                text, pos = _tausch(text, pos, y["von"], y["bis"], z)
        return (text, pos, "") if neu else None
    rest, grade, empf = sp.zerlegen(s)
    if sp.funde(rest):
        return None                                    # neue Läsion: gewohnter Weg
    r2, w = _werte(rest) if rest else ("", {})
    w = {k: v for k, v in w.items() if v}
    if not (grade or empf or w):
        return None
    if grade or empf:
        x = _ziel(text, pos, alt)
        p = next((y for y in _partner(text, x) if y["erg"]), None) if x else None
        if p is None:
            return None if not w or pos is None else (*_werte_setzen(text, pos, w), _satz(re.sub(r"\s+", " ", " ".join([_satz(sp.wertung_satz(g)) for g in grade] + empf + ([r2] if r2.strip(" .") else [])))))
        a, e = p["zeile"]
        z = text[a:e]
        if grade:
            z = _W_DA.sub("", z)
            j = p["bis"] - a
            z = z[:j].rstrip() + " " + sp.wertung_satz(grade[-1]) + z[j:]
        for x in empf:
            if _norm(x) not in _norm(z):
                z = z.rstrip() + " " + x
        text, pos = _tausch(text, pos, a, e, z)
    if w:
        text, pos = _werte_setzen(text, pos, w)
    return text, pos, _satz(r2) if r2.strip(" .,") else ""


def _werte_setzen(text, pos, w):
    for k, n in (("birads", "BIRADS"), ("acr", "ACR")):
        if w.get(k):
            text, pos = _wert_zeile(text, pos, n, w[k])
    return text, pos


def _abschnitt_weg(lauf, text, feld, hand):
    """Abschnitt samt Überschrift, Titelteil und dem, was im Ergebnis allein daraus stammt."""
    def tun(a):
        a.feld_weg(feld)
        if feld == "sonographie":
            m = _TITEL_TEIL.search(a.titel)
            if m and m.group("s"):
                a.titel = a.titel[:m.start()] + m.group("m") + (m.group("z") or "") + a.titel[m.end():]
            neu = []
            for p in a.punkte:
                s = _saetze(p)
                behalten = [x for x in s if not _NUR_SONO.search(x)]
                if len(behalten) < len(s):
                    lauf.hinweis("Ergebnis: Satz aus der Sonographie gestrichen")
                for x in behalten:
                    if _VIELL_SONO.search(x):
                        lauf.hinweis(f"Ergebnis „{x}“ – stammt das aus der Sonographie? Bitte prüfen")
                neu.append(" ".join(behalten))
            a.punkte = [p for p in neu if p]
        elif feld == "mammographie":
            m = _TITEL_TEIL.search(a.titel)
            if m and m.group("s"):
                a.titel = a.titel[:m.start()] + m.group("s") + a.titel[m.end():]
            if a.punkte:
                lauf.hinweis("Mammographie gestrichen – Ergebnis bitte prüfen")
    neu = _mit_abschnitt(text, tun)
    return br.ergebnis_nummerieren(neu) if hand else neu


# die Erkennung liefert oft kein Satzzeichen vor dem Befehl: „unauffälliger Befund korrigiere bei der Inspektion …“
_ZUSATZ_MITTEN = re.compile(r"(?<=[a-zäöüß0-9)])\s+(?=(?:korrigiere|ergänze)\s+(?:bitte\s+)?(?:bei|beim|unter|in)\s+(?:de[rmn]\s+)?(?:Inspektion|Palpation))", re.I)


def _stuecke(text):
    for s in nb.saetze(text, teilen=False):
        for y in _TRENN.split(s):
            for x in _ZUSATZ_MITTEN.split(y):
                if x.strip():
                    yield x.strip()


def vorbereiten(intern, basis, ereignisse, leistungen):
    """→ (intern, basis, Ereignisse, Lauf). Rückgängig nimmt auch zurück, was hier eingearbeitet wurde."""
    marke = ba.MEHR.set(True)
    try:
        return _vorbereiten(intern, basis, ereignisse, leistungen)
    finally:
        ba.MEHR.reset(marke)


def _vorbereiten(intern, basis, ereignisse, leistungen):
    evs = ba.hoerfehler([dict(e) if isinstance(e, dict) else e for e in ereignisse or []])
    for e in evs:
        if isinstance(e, dict) and e.get("art") in (None, "", "diktat", "cursor", "ersetzen") and isinstance(e.get("text"), str):
            neu = sp.hoerfehler(e["text"] if e.get("art") != "cursor" else ba.hoerfehler([{"art": "diktat", "text": e["text"]}])[0]["text"])
            if neu != e["text"]:
                e["text"] = neu
    teile = [[i, s] for i, e in enumerate(evs) if (e or {}).get("art") in (None, "", "diktat", "cursor") for s in _stuecke(str(e.get("text") or ""))]
    for _ in range(len(teile) + 1):
        erg = _rechnen(intern, basis, evs, teile, leistungen)
        geaendert = erg[4]
        weg = None
        for n, (i, s) in enumerate(teile):
            if n and s is not None and _ist_rueck(s):
                v = next((m for m in range(n - 1, -1, -1) if teile[m][1] is not None), None)
                if v is not None and v in geaendert:
                    weg = (v, n)
                    break
        if weg is None:
            break
        for n in weg:
            teile[n][1] = None
        if (evs[teile[weg[0]][0]] or {}).get("art") == "cursor":        # ein Diktat am Cursor = ein Schritt
            for t in teile:
                if t[0] == teile[weg[0]][0]:
                    t[1] = None
    intern, basis, evs, lauf, _g = erg
    if any(t[1] is None for t in teile):
        lauf.meldungen.append("✓ Rückgängig")
    return intern, basis, evs, lauf


def _rechnen(intern, basis, evs, teile, leistungen):
    lauf, evs = Lauf(), [dict(e) if isinstance(e, dict) else e for e in evs]
    lauf.leistungen = leistungen = [_d(l) for l in leistungen or []]
    hand = lauf.hand = bool((basis or "").strip()) or any((e or {}).get("art") == "cursor" for e in evs)
    # Übung und Ordi reichen den von Hand geänderten Stand (auch jeder Text nach einem Diktat am Cursor) als intern herein
    im_feld = not (basis or "").strip() and bool((nb.HANDTEXT.get() or "").strip()) and bool((intern or "").strip())
    geruest = (nb.GERUEST.get() or "") if im_feld else ""
    if im_feld:
        basis, hand, lauf.feld = intern, True, True
        lauf.vb_werte = dict(getattr(_abschnitt_von(geruest), "werte", None) or {})
    stand = (basis or "") if (basis or "").strip() else intern
    m = _VB_DATUM.search(intern or "") or _VB_DATUM.search(geruest)
    lauf.datum = m.group(1) if m else ""
    alt_a = _abschnitt_von(geruest or intern)
    alt = {_norm(s) for s, _f, _i in alt_a.befund_saetze()} | {_norm(x) for p in alt_a.punkte for x in _saetze(p)} if alt_a else set()
    brust = ba.ist_brust("", leistungen) or ba.ist_brust(stand, [])
    andere = len(_teilen(stand)[0]) > 1 or any(not _brust_leistung(l) for l in leistungen if l.get("vorlage"))
    im_bezug, geaendert, sono_gesagt, ergebnis_teil = not andere, set(), False, False
    S = lauf.saetze
    for n, (i, s) in enumerate(teile):
        if s is None:
            S.append({"ev": i, "text": "", "orig": "", "neu": True, "n": n})
            continue
        x = {"ev": i, "text": s, "orig": s, "neu": False, "n": n}
        S.append(x)
        if not brust or _ist_rueck(s):
            continue
        cursor = evs[i].get("art") == "cursor"
        if andere:
            if _BRUST_WORT.search(s) or sp.streichbefehl(s):
                im_bezug = True
            elif sp.zerlegen(s)[0] and not sp.nachmasz(s):
                im_bezug = False
            if not im_bezug:
                continue
        lauf.diktat = True
        befehl = nb.befehl(s)

        def setze(t):
            x["text"], x["neu"] = t, True
            geaendert.add(n)
        # Abschnitt streichen, davor allenfalls eine Titelansage
        sb = sp.streichbefehl(s)
        if sb and not (sb[1] == "mammographie" and "onogra" not in stand):
            vor, feld = sb
            if cursor:
                evs[i]["gesehen"] = _abschnitt_weg(lauf, str(evs[i].get("gesehen") or ""), feld, True)
                evs[i]["pos"] = min(int(evs[i].get("pos") or 0), len(evs[i]["gesehen"]))
            elif hand:
                basis = _abschnitt_weg(lauf, basis, feld, True)
            intern = _abschnitt_weg(lauf, intern, feld, False)
            f = ""
            for y in S[:-1]:                            # schon diktierte Sätze dieses Abschnitts
                k = _LABEL_RX.match(y["text"])
                f = sp.feld(k.group(1)) if k else f
                if y["text"] and (f == feld if k or f else feld == "sonographie" and _NUR_SONO.search(y["text"])):
                    y.update(text="", neu=True, lae=False, grad=[], empf=[])
            lauf.sono_weg = lauf.sono_weg or feld == "sonographie"
            lauf.meldungen.append(f"✓ {LABEL[feld]} gestrichen")
            t = sp.titelansage(vor) if vor else None
            if t:
                lauf.titel = t
            setze("" if t or not vor else _satz(vor))
            s = x["text"]
            if not s:
                continue
        t = sp.titelansage(s)
        if t and (t["zusatz"] or n == 0):
            lauf.titel = t
            sono_gesagt = sono_gesagt or t["sono"]
            setze("")
            continue
        e = sp.ergaenze_bei(s)
        if e:
            setze(e)
            s = e
            befehl = None
        if befehl is not None:
            continue
        # Standardbefund (nur ohne übernommenen Vorbefund und solange nichts Auffälliges diktiert ist)
        rest, w = _werte(s)
        sa = sp.standard_ansage(_satz(rest)) if not hand and not cursor and _KEIN_VB in intern and not any(y.get("lae") for y in S[:-1]) else None
        if sa and (not andere or "alles" not in sa or re.search(r"mammo|brust", s, _K)):
            felder = {f for f, da in (("mammographie", mammo_im_cas(leistungen)), ("sonographie", sono_im_cas(leistungen) and not lauf.sono_weg)) if da} if "alles" in sa else set(sa)
            if "mammographie" in felder:
                intern = _mit_abschnitt(intern, lambda a: standardbefund(a, felder))
                setze(_werte_satz(w))
                continue
            if sa == {"sonographie"}:
                seite = ng.titel_seite(_abschnitt_von(intern).titel) or "beidseits"
                setze("Sonographie: " + _N_SONO.format(seite=seite) + (" " + _werte_satz(w) if w else ""))
                sono_gesagt = True
                continue
        if cursor:
            r = _an_text(lauf, str(evs[i].get("gesehen") or ""), int(evs[i]["pos"]) if evs[i].get("pos") is not None else None, s, alt)
            if r:
                evs[i]["gesehen"], evs[i]["pos"] = r[0], r[1]
                setze(r[2])
            continue
        # Maß des vorigen Befunds
        masz = sp.nachmasz(s)
        if masz:
            lae = [y for y in S[:-1] if y.get("lae") and y["text"]]
            direkt = lae and lae[-1]["ev"] == i and all(not y["text"] for y in S[S.index(lae[-1]) + 1:-1])
            ziel = lae[-1] if direkt else None
            if lae and not direkt:
                frei = [y for y in lae if not sp.hat_masz(y["text"])]
                if all(_gleiche_laesion(lae[0]["text"], y["text"]) for y in lae[1:]) and frei:
                    ziel = frei[-1]
            if ziel is not None and not sp.hat_masz(ziel["text"]):
                neu = sp.masz_einbauen(ziel["text"], masz, max(0, len(sp.funde(ziel["text"])) - 1))
                if neu:
                    ziel.update(text=neu, neu=True)
                    setze("")
                    continue
            if lae:
                lauf.hinweis(f"Größe „{masz}“: Läsion nicht eindeutig – bitte prüfen")
            elif hand:
                r = _an_text(lauf, basis, None, s, alt)
                if r:
                    basis = r[0]
                    setze("")
            continue
        # Wertung und Empfehlung gehören ins Ergebnis
        kopf = _ERG_KOPF.match(s)
        rest, grade, empf = sp.zerlegen(s[kopf.end():] if kopf else s)
        if grade or empf:
            lae = [y for y in S[:-1] if y.get("lae") and y["text"]]
            r0 = _werte(rest)[0] if rest else ""
            if kopf and r0.strip(" ."):
                continue                                # ganzer Ergebnissatz wie diktiert
            if r0 and sp.funde(r0):
                ziel = x
            elif lae and (lae[-1]["ev"] == i or all(_gleiche_laesion(lae[0]["text"], y["text"]) for y in lae[1:])):
                ziel = lae[-1]
            else:
                ziel = None
            if ziel is None and hand and not lae:
                r = _an_text(lauf, basis, None, s, alt)
                if r:
                    basis = r[0]
                    setze(r[2])
                    continue
            setze(rest)
            s = rest
            if ziel is None:
                lauf.lose.append((n, grade, empf))
            else:
                ziel["grad"] = ziel.get("grad", []) + grade
                ziel["empf"] = ziel.get("empf", []) + [e for e in empf if e not in ziel.get("empf", [])]
        if not s:
            continue
        r0, w = _werte(s)
        lauf.werte = lauf.werte or bool(w.get("birads"))
        k = _LABEL_RX.match(s)
        sono_gesagt = sono_gesagt or bool(sp.SONO_WORT.search(s))
        if r0 and sp.funde(r0) and not kopf:
            x["lae"] = True
            d = sp.mit_datum(s, lauf.datum)
            if d != s:
                x["datum"] = True
                setze(d)
                s = d
        if k or kopf:
            continue
        if sp.INSP_IMMER.search(s) and not sp.funde(s.replace("Resistenz", "")):
            setze(f"{LABEL['inspektion']}: {s}")
        elif re.search(r"zyst|solide|lymphknot", s, _K) and not sono_gesagt and mammo_im_cas(leistungen) and not sono_im_cas(leistungen):
            setze(f"{LABEL['mammographie']}: {s}")
            if re.search(r"zyst|solide", s, _K):
                lauf.hinweis(f"„{s.rstrip('.')}“ steht bei der Mammographie – Ultraschall im CAS nicht eingetragen")
    for i, e in enumerate(evs):
        mein = [y for y in S if y["ev"] == i]
        if any(y["neu"] for y in mein) or any(y["text"] != y["orig"] for y in mein):
            e["text"] = " ".join(_satz(y["text"]) for y in mein if y["text"])
    lauf.grund = basis if (basis or "").strip() else intern
    if im_feld:
        intern, basis = basis, ""
    return intern, basis, evs, lauf, geaendert


def _werte_satz(w):
    return " ".join(f"{n} {w[k]}." for k, n in (("acr", "ACR"), ("birads", "BI-RADS")) if w.get(k))


def _abschnitt_von(text):
    teile, i = _teilen(text)
    return None if i is None else Abschnitt(teile[i]["zeilen"])


# ───────────── Abschließen ─────────────
def _finde(punkte, satz):
    """Punkt, der diesen Satz enthält (wortgleich, sonst der ähnlichste)."""
    n = _norm(satz)
    for i, p in enumerate(punkte):
        if n and n in _norm(p):
            return i
    w = set(n.split())
    wert = sorted(((len(w & set(_norm(p).split())) / (len(w | set(_norm(p).split())) or 1), -i) for i, p in enumerate(punkte)), reverse=True)
    return -wert[0][1] if wert and wert[0][0] >= .6 else None


def abschliessen(intern, lauf, auswahl=()):
    """Letzter Schritt auf dem fertigen Brust-Abschnitt. auswahl = [(diktierter Satz, Satz mit gewählten Merkmalen)].
    → (intern, [neue Textstücke], [Hinweise], [davon zu klären])"""
    if not lauf.diktat:
        return intern, [], [], []
    a, g = _abschnitt_von(intern), _abschnitt_von(lauf.grund)
    if a is None:
        return intern, [], list(lauf.hinweise), list(lauf.hinweise)
    g = g or Abschnitt([])
    hin, klaer, gek = [], list(lauf.hinweise), []
    hand, mammo = lauf.hand, "ammogra" in a.titel
    fehlt = False
    # Prüfzeilen stehen neben dem Befund, nie darin
    bleibt = []
    for z in a.befund:
        s = z.strip()
        if s in (vu.MAMMO_PRUEF_BIRADS, vu.MAMMO_PRUEF_BIRADS_VB):
            fehlt = True
        elif s in (vu.MAMMO_PRUEF_ERGEBNIS, vu.MAMMO_PRUEF_ERG_FEHLT):
            if not a.punkte:
                klaer.append("Ergebnis bitte diktieren")
        elif s.startswith(vu.MAMMO_PRUEF_HOCH.split("{b}")[0]) and "übernommene Teile" in s:
            hin.append(s[len("⚠ Prüfen: "):])
        else:
            bleibt.append(z)
    a.befund = bleibt
    alt_p = {_norm(p) for p in g.punkte}
    alt_s = {_norm(s) for s, _f, _i in g.befund_saetze()}
    neu = [p for p in a.punkte if _norm(p) not in alt_p]
    feld = {_norm(s): f for s, f, _i in a.befund_saetze()}
    tausch = {_norm(x): y for x, y in auswahl if x != y}
    for x, y in auswahl:                               # Satz mit gewählten Merkmalen steht im selben Absatz wie der diktierte
        erster = next((s for s in _saetze(y)), "")
        if _norm(x) not in feld and _norm(erster) in feld:
            feld[_norm(x)] = feld[_norm(erster)]
    punkte = []                                        # {text, neu, teile: [Satz im Befund], grad, empf}
    for p in a.punkte:
        punkte.append({"text": p, "neu": p in neu, "saetze": [p], "feld": feld.get(_norm(p), ""), "grad": [], "empf": [], "lae": p in neu and bool(sp.funde(p))})
    dat = {_norm(y["text"]) for y in lauf.saetze if y.get("datum")}
    # dieselbe Läsion aus Mammographie und Sonographie = ein Punkt
    mm = [p for p in punkte if p["lae"] and p["feld"] == "mammographie"]
    ss = [p for p in punkte if p["lae"] and p["feld"] == "sonographie"]
    wie = lambda p: tausch.get(_norm(p["saetze"][0]), p["saetze"][0])     # noqa: E731
    for p in mm + ss:
        p["text"] = wie(p)
    for s in ss:
        da = [m for m in mm if _gleiche_laesion(m["saetze"][0], s["saetze"][0])]
        gegen = [x for x in ss if da and _gleiche_laesion(da[0]["saetze"][0], x["saetze"][0])]
        if len(da) == 1 and len(gegen) == 1:
            m = da[0]
            w = sp.widerspruch(m["text"], s["text"])
            if w:
                klaer.append(w)
            m["text"] = sp.zusammenfassen(m["text"], s["text"])
            m["saetze"] += s["saetze"]
            s["weg"] = True
        elif mm and any(_gleiche_laesion(m["saetze"][0], s["saetze"][0]) is not False for m in mm):
            klaer.append("Mammographie und Sonographie: dieselbe Läsion? Ort nicht gleich angegeben – bitte prüfen")
    punkte = [p for p in punkte if not p.get("weg")]
    for p in punkte:
        if p["lae"]:
            for d in [lauf.datum] if any(_norm(x) in dat for x in p["saetze"]) else []:
                p["text"] = sp.ohne_datum(p["text"], d)
            if not p["text"].count(". ") or len(p["saetze"]) == 1:
                p["text"] = sp.kommas(p["text"])
            if p["text"] != p["saetze"][0]:
                gek.append(p["text"])
    # Wertung und Empfehlung
    lose = []
    for y in lauf.saetze:
        if not (y.get("grad") or y.get("empf")) or not y["text"]:
            continue
        r = _werte(y["text"])[0] or y["text"]
        r = _LABEL_RX.sub("", _ERG_KOPF.sub("", r), count=1)
        i = next((i for i, p in enumerate(punkte) if any(_norm(r) == _norm(x) for x in p["saetze"])), None)
        if i is None:
            i = _finde([" ".join(p["saetze"]) for p in punkte], r)
        if i is None:                                  # Läsion steht (noch) nicht im Ergebnis
            punkte.append({"text": sp.kommas(_satz(r)), "neu": True, "saetze": [_satz(r)], "feld": "", "grad": [], "empf": [], "lae": True})
            i = len(punkte) - 1
            gek.append(punkte[i]["text"])
        punkte[i]["grad"] += y.get("grad") or []
        punkte[i]["empf"] += [e for e in y.get("empf") or [] if e not in punkte[i]["empf"]]
    for _n, grad, empf in lauf.lose:
        neue = [p for p in punkte if p["lae"]]
        if not neue and (hand or lauf.feld):                          # Läsion steht schon im geänderten Feld: nur wenn es genau eine ist
            neue = [p for p in punkte if sp.funde(p["text"]) and not _BENIGN.search(p["text"])]
        if len(neue) == 1:
            neue[0]["grad"] += grad
            neue[0]["empf"] += [e for e in empf if e not in neue[0]["empf"]]
        else:
            lose.append((grad, empf))
    suspekt = False
    for p in punkte:
        gr = list(dict.fromkeys(p["grad"]))
        if len(gr) > 1:
            klaer.append("Wertung zweimal verschieden diktiert – die letzte gilt, bitte prüfen")
        dazu = [sp.wertung_satz(gr[-1])] if gr else []
        dazu += [e for e in p["empf"] if _norm(e) not in _norm(p["text"])]
        p["suspekt"] = bool(gr)
        suspekt = suspekt or bool(gr)
        if dazu:
            p["text"] = p["text"].rstrip() + " " + " ".join(dazu)
            gek += dazu
    if not hand:                                       # neuer verdächtiger Befund ist Punkt 1, Übernommenes danach
        vorn = [p for p in punkte if p["suspekt"] or p["lae"] and _NEU.search(p["saetze"][0]) and not _BENIGN.search(p["saetze"][0])]
        punkte = sorted(vorn, key=lambda p: not p["suspekt"]) + [p for p in punkte if p not in vorn]
    a.punkte = [p["text"] for p in punkte]
    for grad, empf in lose:
        t = " ".join([sp.wertung_satz(x) for x in dict.fromkeys(grad)] + [e for e in empf if _norm(e) not in _norm(" ".join(a.punkte))])
        if t:
            a.punkte.append(t)
            gek.append(t)
            if grad:
                suspekt = True
                klaer.append("Wertung ohne erkennbare Läsion – bitte prüfen")
    laes = [p for p in punkte if p["lae"]]
    # übernommener BI-RADS-Wert gilt nicht für einen neuen suspekten Befund
    if suspekt and not lauf.werte and a.werte.get("birads") and (not hand) and a.werte["birads"] == (lauf.vb_werte if lauf.feld else g.werte).get("birads"):
        a.werte.pop("birads")
    if not hand:
        # „Verglichen mit … keine Änderung.“ des Vorbefunds stimmt neben einer neuen Läsion nicht mehr
        if any(p["suspekt"] or _NEU.search(p["saetze"][0]) or not _BENIGN.search(p["saetze"][0]) for p in laes):
            for s, _f, i in reversed(a.befund_saetze()):
                v = vu.vergleich_diktat(s) if _norm(s) in alt_s else None
                if v and not v["rest"]:
                    a.satz_weg(s, i)
        insp = [(s, i) for s, f, i in a.befund_saetze() if f == "inspektion"]
        tast = [s for s, _i in insp if _norm(s) not in alt_s and _TAST.search(s) and not _KEIN.match(s)]
        for s, i in reversed(insp):
            if tast and _norm(s) in alt_s and (re.fullmatch(r"(?:unauffällig|o\.\s?b)\.*", s.strip(), _K) or _KEIN.match(s) and re.search(r"palpab|tastbar|resistenz", s, _K)
                                               and any(re.search(r"palpab|tastbar|resistenz|knoten", t, _K) for t in tast)):
                a.satz_weg(s, i)
        _titel(a, g, lauf, klaer)
    hat_text = any(f for _i, f in a.feld_zeilen()) or bool(a.punkte)
    if hat_text and mammo:
        if not str(a.werte.get("birads") or "").strip():
            klaer.append(H_BIRADS)
        elif fehlt and not hand and laes and not lauf.werte:
            hin.append("Neuer Befund, BI-RADS aus dem Vorbefund – bitte prüfen")
        if not str(a.werte.get("acr") or "").strip():
            klaer.append(H_ACR)
    a.befund = [_ODER.sub(r"\1 oder \2", z) for z in a.befund]
    teile, i = _teilen(intern)
    alt = "\n".join(teile[i]["zeilen"]).strip()
    klaer = list(dict.fromkeys(klaer))
    return intern.replace(alt, a.text(), 1), gek, klaer + [h for h in hin if h not in klaer], klaer


def auswahl_im_ergebnis(intern, klicks, zeilen):
    """Von Hand geänderter Befund, danach ein Merkmal an- oder abgewählt: der Ergebnispunkt derselben Läsion geht mit.
    Nicht wiedergefunden → Hinweis. → (intern, [neue Sätze], [Hinweise])"""
    alt = {}
    for e in klicks:
        if e.get("fest") and e.get("_da", True) and e.get("satz_neu"):
            alt.setdefault(str(e.get("id")), (str(e["satz_neu"]), e.get("mod") or (e.get("anker") or {}).get("mod") or ""))
    paare = [(alt[str(z.get("id"))][0], z["satz"], alt[str(z.get("id"))][1] or z.get("mod") or "") for z in zeilen if str(z.get("id")) in alt]
    if all(x == y for x, y, _m in paare):
        return intern, [], []
    mm, ss = [p for p in paare if p[2] != "sono"], [p for p in paare if p[2] == "sono"]
    formen = [(sp.zusammenfassen(m[0], s[0]), sp.zusammenfassen(m[1], s[1])) for m in mm for s in ss] + [p[:2] for p in paare if p[0] != p[1]]
    teile, treffer, gek = re.split(r"(?m)(?=^## )", intern), 0, []
    for x, y in formen:
        for f in (str, sp.kommas):
            for d in ("", *re.findall(r"vom\s+(\d\d\.\d\d\.\d{4})", x)):
                von, zu = f(sp.ohne_datum(x, d)), f(sp.ohne_datum(y, d))
                if von == zu:
                    continue
                for i, t in enumerate(teile):
                    if t.startswith("## Ergebnis") and von in t:
                        teile[i] = t.replace(von, zu, 1)
                        treffer, gek = treffer + 1, gek + [zu]
    return "".join(teile), gek, [] if treffer else [H_WAHL]


def _titel(a, g, lauf, klaer):
    """Titel passt zum Inhalt: Sonographie nur, wenn im CAS eingetragen oder diktiert; Zusatz Diktat > CAS > weglassen + Hinweis."""
    if a.titel != g.titel:
        return                                         # „Titel …“ diktiert
    m = _TITEL_TEIL.search(a.titel)
    cas, hat = sono_im_cas(lauf.leistungen), a.hat("sonographie")
    if hat and lauf.leistungen and not cas:
        klaer.append(H_SONO_CAS)
    elif cas and not hat and not lauf.sono_weg and a.hat("mammographie"):
        klaer.append(H_SONO_FEHLT)
    if not m:
        return
    t = lauf.titel or {}
    seite = ng.titel_seite(m.group("m")) or "beidseits"
    if t.get("seite") and t["seite"] != seite:
        klaer.append(f"Titel: „{t['seite']}“ diktiert, im CAS {seite} – bitte prüfen")
    s = m.group("s") or (f"Mammasonographie {seite}" if hat else "")
    if not hat and not cas:
        s = ""
    z = t.get("zusatz") or zusatz_aus_cas(lauf.leistungen)
    if not z and not m.group("z"):
        klaer.append(H_ZUSATZ)
    a.titel = a.titel[:m.start()] + m.group("m") + (f" und {s}" if s else "") + (ZUSATZ[z] if z else m.group("z") or "") + a.titel[m.end():]


# ───────────── Alle Untersuchungen: Empfehlungen stehen nur im Ergebnis ─────────────
_EMPF_NIE = re.compile(r"(?<![\wäöüß])Rho(?![\wäöüß])|DEXA|DXA|Knochendichte|Osteodensito|Osteoporose|antiresorptiv|T-Score", _K)


def empfehlungen_ins_ergebnis(intern, diktate, ohne_brust=False):
    """Georg Riegler 01.01.2027 (alle Untersuchungen): „weiterführende Abklärung empfohlen“, „Kontrolle in …“ steht im Ergebnis und
    nicht im Befund. Bewegt wird nur Diktiertes; fehlt es im Ergebnis, kommt es dort als eigener Punkt dazu. → (intern, [neue Stücke])"""
    dikt = " | ".join(_norm(x) for x in diktate)
    zeilen, neu_stuecke, teile = (intern or "").split("\n"), [], []
    for z in zeilen:
        if not teile or z.startswith("## ") and z[3:].strip().lower().rstrip(":") not in ("befund", "ergebnis"):
            teile.append([])
        teile[-1].append(z)
    for zs in teile:
        if _EMPF_NIE.search(zs[0]) or ohne_brust and ba.ist_brust(zs[0], []):
            continue
        sek, empf = "befund", []
        for i, z in enumerate(zs):
            if z.startswith("## "):
                sek = "ergebnis" if z[3:].strip().lower().startswith("ergebnis") else "befund"
                continue
            if sek != "befund" or not z.strip() or z.strip().startswith("⚠"):
                continue
            for s in reversed(_saetze(z)):
                stellen = [] if _EMPF_NIE.search(s) else sp.empfehlungen_in(s)
                if not stellen or not all(_norm(s[a:e]) in dikt for a, e in stellen):
                    continue
                rest, _g, e = sp.zerlegen(s, nur_empfehlung=True)
                empf[:0] = e
                zs[i] = re.sub(r"[ \t]{2,}", " ", zs[i].replace(s, rest, 1)).strip()
                if rest:
                    neu_stuecke.append(rest)
            if zs[i] != z and not re.sub(r"^\s*[A-ZÄÖÜ][\wäöüß /-]{2,40}:\s*$", "", zs[i]).strip():
                zs[i] = None
        zs[:] = [z for z in zs if z is not None]
        if not empf:
            continue
        erg = next((i for i, z in enumerate(zs) if z.strip().lower().rstrip(":") == "## ergebnis"), None)
        da = _norm(" ".join(zs[erg:])) if erg is not None else ""
        dazu = [e for e in dict.fromkeys(empf) if _norm(e) not in da]
        if dazu:
            neu_stuecke += dazu
            letzte = max(i for i, z in enumerate(zs) if z.strip())
            zs[letzte + 1:letzte + 1] = ([] if erg is not None else ["", "## Ergebnis"]) + dazu
    return "\n".join(z for zs in teile for z in zs), neu_stuecke


# ───────────── Alle Untersuchungen: ganze Untersuchung streichen ─────────────
_UNT_WEG = re.compile(r"^(?P<vor>.*?)[,.;\s]*(?<![\wäöüß])(?:(?i:bitte)\s+)?(?:(?i:die|das|den|der)\s+|(?<!.))(?:(?:Absatz|Abschnitt|Untersuchung|Aufnahme|Röntgen)\s+(?:(?:der|des|zum|zur|vom)\s+)?)?"
                      r"(?P<x>[A-ZÄÖÜ][\wäöüß-]+(?:\s+(?:rechts|links|beidseits))?)\s+" + sp._BITTE + sp._WEG_V + r"(?:\s+bitte)?\s*[.!]?\s*$")


def _unt_finden(text, x):
    """Die eine Untersuchung, die x meint („Hüftgelenk“, „LWS rechts“) → (Abschnitte, Index) oder None."""
    teile = ng._abschnitte(text or "")
    mit = [i for i, t in enumerate(teile) if t.get("titel") and not nb._ist_mammo_teil(t)]
    if len([t for t in teile if t.get("titel")]) < 2 or not ng._nur_region(x):
        return None
    wort, seite, reg = x.split()[0].lower(), ng.titel_seite(x), cv.regionen(x)
    da = []
    for i in mit:
        titel = str(teile[i]["titel"])
        erst = (re.search(r"[A-Za-zÄÖÜäöüß-]{3,}", titel) or [""])[0].lower()
        gleich = erst[:4] == wort[:4] or len(wort) <= 4 and bool(reg) and cv.regionen(erst) == reg
        if gleich and (not reg or reg & cv.regionen(titel)) and (not seite or ng.titel_seite(titel) in ("", seite)):
            da.append(i)
    return (teile, da[0]) if len(da) == 1 else None


def untersuchung_weg(intern, basis, ereignisse):
    """„[Titel] das Hüftgelenk bitte rauslöschen“ bei mehreren Untersuchungen: der ganze Abschnitt samt Titel ist weg (vorher verschwand
    nur das Wort). Ein „Rückgängig“ gleich danach holt ihn zurück. → (intern, basis, Ereignisse, [Meldungen])"""
    evs, meld, letzte = list(ereignisse or []), [], None      # letzte = (Ereignis-Index, Text davor, intern, basis)
    for i, e in enumerate(evs):
        if not isinstance(e, dict) or e.get("art") not in (None, "", "diktat") or not isinstance(e.get("text"), str):
            letzte = None
            continue
        neu, dabei = [], False
        for s in _stuecke(e["text"]):
            if letzte is not None and _ist_rueck(s):
                intern, basis, neu, letzte, dabei = letzte[0], letzte[1], neu + letzte[2], None, True
                meld.pop()
                continue
            letzte = None
            m = _UNT_WEG.match(s)
            f = _unt_finden(basis if (basis or "").strip() else intern, m.group("x")) if m else None
            if f is None:
                neu.append(s)
                continue
            vor = m.group("vor").strip(" ,.;")
            titel = [str(t.get("titel") or "") for j, t in enumerate(f[0]) if j != f[1]]
            rest = [] if not vor or any(vor.lower() in x.lower() or ng._nur_region(vor) and cv.regionen(vor) & cv.regionen(x) for x in titel) else [_satz(vor)]
            letzte, dabei = (intern, basis, [], f), True
            name = str(f[0][f[1]]["titel"])
            if (basis or "").strip():
                basis = nb._teile_text([t for j, t in enumerate(f[0]) if j != f[1]])
            g = _unt_finden(intern, m.group("x"))
            if g is not None:
                intern = nb._teile_text([t for j, t in enumerate(g[0]) if j != g[1]])
            meld.append(f"✓ {name} gestrichen")
            neu += rest
        if dabei:
            evs[i] = dict(e, text=" ".join(neu))
    return intern, basis, [e for e in evs if not (isinstance(e, dict) and e.get("art") in (None, "", "diktat") and e.get("text") == "")], meld


def an(kuerzel=None):
    return nb.funktion_an("brust_regeln", kuerzel)
