"""Nachdiktieren aus der Vidierliste (kaiscribe-nachdiktat-vidierliste-n1, Georg Riegler 29.12.2026 „Ja so bauen“, nur rg).

Ein geschriebener, nicht vidierter Befund wird über „Diktieren“ wieder geöffnet:
  1. Der aktuelle Befundteil aus CAS steht schon im Feld (Brücke, Feld „bestand“ in cas_leistungen_<id>.json).
  2. Diktiert wird nur die Änderung („Ersetze … durch …“, „Statt … …“, „Streiche …“, „Korrigiere Punkt n: …“, „Streiche
     Punkt n“, Markierung überdiktiert, neuer Satz). Alles nicht Angesprochene bleibt Zeichen für Zeichen stehen: hier läuft
     KEIN Schritt über den bestehenden Text (kein Gerüst, kein Normalsatz, keine KI, kein Titel).
  3. „Befund neu“: leeres Gerüst aus ALLEN Leistungen (nur_befund wie beim ersten Diktat); Rückgängig holt den alten Text.
  4. EOL: eol() → „nichts“ (keine Änderung) | „gesperrt“ | „nachbefund“ (nur die vergessene Untersuchung, Weg wie bisher) |
     „korrektur“ mit der Prüfsumme der gelesenen Fassung (die Brücke prüft unmittelbar vor dem Ablegen neu).
Nicht eindeutig oder nicht gefunden → nichts geändert, rote Prüfzeile. Einzige Folgeänderung: ein Normalsatz, der dem eben
Diktierten widerspricht, fällt weg bzw. wird „Ansonsten …“ (Zuordnung der Widerspruchssperre) – sichtbar markiert, mit
Rückgängig umkehrbar. Lückenlose Ergebnis-Nummern nach Einfügen/Streichen sind keine Textänderung.

Feld „bestand“: {"text": <Befundteil>, "pruefsumme": <16 Hex>, "quelle": "cas"|"kaiscribe", "stand": {"geschrieben",
"vidiert", "gedruckt", "gesperrt", "text"}, "datum", "kuerzel"}. Ohne Feld (ältere Brücke, Schalter aus) wie bisher.
Schalter: nur_befund_regeln.json → nachdiktat (Übung: rg, Ordi: niemand) bzw. config.ini NACHDIKTAT (Ordi).
Mammographie, Mamma-Sono und Knochendichte: eigener Schalter nachdiktat_mamma_dexa bzw. config.ini NACHDIKTAT_MAMMA_DEXA und eigene
Regeln (nd_spezial.py); ohne ihn sind sie ausgenommen (Verhalten wie bisher).
Ereignis „cursor“ (kaiscribe-nachdiktat-cursor-n1, Georg 01.01.2027; Schalter cursor_nachsatz): das Diktat kommt genau an die
Cursorstelle (nd_cursor.py), sonst ändert sich kein Zeichen; Befehle gelten weiter. Ohne Cursor wird ein einzelnes Wort ohne Ziel
nie ein eigener Satz.
Grad einer Diagnose im Ergebnis geändert → der Grad ihrer Beschreibung im Befund folgt (nd_grad.py, Schalter nachdiktat_grad, Georg
02.01.2027 „Ja so machen“) – die zweite gewollte Folgeänderung, derselbe Schritt für „Rückgängig“.
Tests: tests/offline/test_nachdiktat.py, Soll-Fälle ND-* (tests/regel_register/soll_faelle.json).
"""
from __future__ import annotations

import copy
import hashlib
import re
from dataclasses import dataclass, field

import befund_regeln as br
import cas_vorlagen as cv
import nachbefund as nbf
import nd_cursor as ndc
import nd_grad as ndg
import nd_spezial as nds
import normalgeruest as ng
import nur_befund as nb
import selbstkorrektur as skor
import steuersatz as stz
import widerspruchssperre as ws

AN_ORDI = []          # config.ini NACHDIKTAT (RaKScribe setzt es beim Start); „*“ = alle Kürzel. Standard: niemand

HINWEIS = "Bestehender Befund{vom} – nur die Änderung diktieren · „Befund neu“ = alles neu"
HINWEIS_VIDIERT = "Befund ist bereits {stand} – Nachdiktat kann nicht abgelegt werden"
HINWEIS_OFFEN = "{titel}: noch nicht diktiert – wird mit der Änderung allein nicht angehängt"
_AUSGENOMMEN = re.compile(r"mammo|mamma|tomosynth|dexa|osteodensito|knochendichte|densitometr|ganzkörperzusammensetzung", re.I)


def an(kuerzel, uebung=None):
    """Eingeschaltet? Übung: angemeldetes Kürzel (nur_befund_regeln.json → nachdiktat.uebung); Ordi: AN_ORDI."""
    u = (nb.gd.UEBUNG.get() if nb.gd is not None else False) if uebung is None else uebung
    if u:
        k = (u if isinstance(u, str) else str(kuerzel or "")).strip().lower()
        return bool(k) and k in [str(x).lower() for x in (nb.regeln().get("nachdiktat") or {}).get("uebung") or []]
    k = str(kuerzel or "").strip().lower()
    return bool(k) and (k in AN_ORDI or "*" in AN_ORDI)


# ───────────────────────────── Text der Brücke ─────────────────────────────
def norm(text):
    """Vergleichsform: Leerzeichen am Zeilenende, Leerzeilen am Rand und mehr als zwei Leerzeilen zählen nicht."""
    t = "\n".join(z.rstrip() for z in str(text or "").replace("\r\n", "\n").replace("\r", "\n").split("\n")).strip("\n")
    return re.sub(r"\n{4,}", "\n\n\n", t)


def pruefsumme(text):
    """Wie die Brücke (bruecke/bestand.py pruefsumme) – nur für die Übung, die Ordi nimmt die Prüfsumme der Brücke."""
    return hashlib.sha256(norm(text).encode("utf-8")).hexdigest()[:16]


_ERG_ZEILE = re.compile(r"^\s*(?:#{1,6}\s*)?(?:\*\*)?\s*(?:ergebnis(?:se)?|beurteilung|zusammenfassung)\s*(?:\*\*)?\s*(?P<dp>:?)\s*"
                        r"(?:\*\*)?\s*(?P<rest>.*)$", re.I)
_BEF_ZEILE = re.compile(r"^\s*##\s*befund\s*:?\s*$", re.I)


def _ueberschrift(zeilen, i):
    """Zeile i eines Klartext-Briefs = Überschrift einer Untersuchung? Am Anfang/nach Leerzeile, kurz, ohne Satzende, nennt
    Region oder Untersuchungsart (Bedingungen wie casdb.ueberschriften der Brücke + nachbefund)."""
    roh = " ".join(zeilen[i].replace(" ", " ").split()).strip("*_ #")
    if not roh or len(roh) > 120 or len(roh.split()) > 14 or roh.endswith((".", ",", ";", "!", "?")):
        return False
    if i > 0 and zeilen[i - 1].strip() or _ERG_ZEILE.match(roh) and not _ERG_ZEILE.match(roh).group("rest"):
        return False
    m = re.search(r":\s*(\S.*)$", roh)
    if m and len(m.group(1).split()) >= 3 or not nbf.ist_titel(roh) or re.match(r"\d+[.)]\s", roh):
        return False
    return bool(cv.regionen(roh) or cv.modalitaet_text(roh))


def zu_markdown(text):
    """Befundteil des Briefs (Klartext) → Befundfeld-Form („## Titel“, „## Befund“, „## Ergebnis“). Der Formatierer macht
    daraus wieder genau dieselben Zeilen (markdown_zu_zeilen: „## “ weg, „## Befund“ weg, „## Ergebnis“ → „Ergebnis:“) –
    deshalb ist auch eine falsch erkannte Überschrift folgenlos. Text mit „## “ (KaiScribe-Ablage) bleibt, wie er ist."""
    t = norm(text)
    z = t.split("\n")
    if any(x.startswith("## ") for x in z):
        return t
    out, kopf, dexa, brust = [], 0, False, False
    for i, x in enumerate(z):
        if kopf:                                       # weitere Titelzeile der Knochendichte
            kopf -= 1
            out.append(x)
            if not kopf:
                out += ["", "## Befund"]
            continue
        n = nds.dexa_kopf(z, i)
        if n:
            out.append("## " + x.strip())
            kopf, dexa, brust = n - 1, True, False
            out += [] if kopf else ["", "## Befund"]
            continue
        if dexa and not nds.dexa_ende(z, i) or brust and nds.brust_label(x):   # „LWS:“, „Sonographie:“ sind dort Absätze, keine Untersuchung
            titel = False
        else:
            titel = _ueberschrift(z, i)
        if titel:
            dexa, brust = False, nds.ist_brust_titel(x)
            out += ["## " + x.strip(), "", "## Befund"]
            continue
        if x.strip() == "" and out and out[-1] == "## Befund":
            continue                                   # Leerzeile nach der Überschrift steht schon vor „## Befund“
        out.append("## Ergebnis" if x.strip() == "Ergebnis:" else x)
    return norm("\n".join(out))


def ausgenommen(leistungen, text=""):
    """Mammographie, Mamma-Sono, Knochendichte im Eintrag oder im Brief → ohne eigenen Schalter Weg wie bisher."""
    for l in leistungen or []:
        if isinstance(l, dict) and (cv.ist_dexa(l, l.get("vorlage")) or _AUSGENOMMEN.search(
                f"{l.get('vorlage') or ''} {l.get('text') or ''}")):
            return True
    return any(z.startswith("## ") and _AUSGENOMMEN.search(z) and z[3:].strip() != br.RHO_TITEL
               for z in zu_markdown(text).split("\n"))


def aus_bruecke(d, leistungen, kuerzel, uebung=None):
    """Feld „bestand“ der Brücke → geprüfter Bestand (dict) oder None (Schalter aus, Feld fehlt/leer, ausgenommen)."""
    if not isinstance(d, dict) or not an(kuerzel, uebung) or not norm(d.get("text")) or not str(d.get("pruefsumme") or ""):
        return None
    zusatz = {}
    if ausgenommen(leistungen, d.get("text")):
        # Ordi: nur, wenn auch Brücke und Formatierer damit umgehen können (Feld mamma_dexa)
        u = (nb.gd.UEBUNG.get() if nb.gd is not None else False) if uebung is None else uebung
        if not nds.an(kuerzel, uebung) or not u and not d.get("mamma_dexa"):
            return None
        dx = [l for l in leistungen or [] if isinstance(l, dict) and cv.ist_dexa(l, l.get("vorlage"))]
        zusatz = {"mamma_dexa": True, "nur_dexa": bool(dx) and len(dx) == len(leistungen),
                  "birads_cas": dict(d["birads_cas"]) if isinstance(d.get("birads_cas"), dict) else {}}
    s = d.get("stand") if isinstance(d.get("stand"), dict) else {}
    zu = bool(s.get("vidiert") or s.get("gedruckt") or s.get("gesperrt"))
    return {"text": zu_markdown(d["text"]), "pruefsumme": str(d["pruefsumme"]), "quelle": str(d.get("quelle") or "cas"),
            "datum": str(d.get("datum") or ""), "gesperrt": zu, "stand_text": str(s.get("text") or ("vidiert" if zu else "")), **zusatz}


# ───────────────────────────── Aufbau eines Befunds (nur lesen, Zeilen bleiben) ─────────────────────────────
_NR = re.compile(r"^(\s*)(\d{1,2})([.)])(\s+)(?=\S)")


@dataclass
class Teil:
    titel: str = ""
    kopf: int = -1                                   # Zeile der Überschrift
    ende: int = 0                                    # erste Zeile nach dem Abschnitt
    befund: list = field(default_factory=list)       # Zeilen-Nummern mit Inhalt
    label: int = -1                                  # Zeile „## Ergebnis“ / „Ergebnis:“
    punkte: list = field(default_factory=list)       # Ergebnis-Punkte (Zeilen direkt nach dem Label, bis zur Leerzeile)
    rest: list = field(default_factory=list)         # was danach noch kommt (Empfehlung, Anmerkung …)


def _punkt_vorn(z, label=False):
    """Zeichen vor dem Inhalt einer Zeile (Nummer bzw. „Ergebnis: “)."""
    if label:
        m = _ERG_ZEILE.match(z)
        return len(z) - len(m.group("rest"))
    m = _NR.match(z)
    return m.end() if m else len(z) - len(z.lstrip())


def lesen(zeilen):
    """Zeilen → [Teil] je Untersuchung (Text vor der ersten Überschrift = Teil ohne Titel)."""
    teile, t, sek = [], None, "b"
    for i, z in enumerate(zeilen):
        s = z.strip()
        if ng._ist_titel(z):
            t = Teil(titel=s[3:].strip(), kopf=i, ende=i + 1)
            teile.append(t)
            sek = "b"
            continue
        if t is None:
            if not s:
                continue
            t = Teil(ende=i + 1)
            teile.append(t)
        t.ende = i + 1
        m = _ERG_ZEILE.match(z)
        if m and (m.group("dp") or not m.group("rest")) and t.label < 0:
            t.label, sek = i, "e"
            if m.group("rest"):
                t.punkte.append(i)
            continue
        if _BEF_ZEILE.match(z):
            continue
        if not s:
            if sek == "e" and t.punkte:
                sek = "r"
            continue
        if nds.cas_zeile(z):                         # Zeile von CAS: kein Ergebnispunkt, nie nummerieren oder streichen
            continue
        if sek == "e" and nds._WERT_ZEILE.match(z) and nds.ist_brust_titel(t.titel):     # „ACR: 2“, „BIRADS: 1“ sind keine Punkte
            t.rest.append(i)
            continue
        {"b": t.befund, "e": t.punkte, "r": t.rest}[sek].append(i)
    return teile


def _saetze(z, ab):
    """[(a, e)] der Sätze einer Zeile ab Zeichen ab."""
    out = []
    for a, e in br.saetze_mit_lage(z[ab:]):
        s = z[ab + a:ab + e]
        if s.strip():
            v = len(s) - len(s.lstrip())
            out.append((ab + a + v, ab + e - (len(s) - len(s.rstrip()))))
    return out


@dataclass
class Ort:
    teil: int
    art: str                     # t(itel) | b(efund) | e(rgebnis) | r(est)
    zeile: int
    a: int
    e: int
    sa: int = 0                  # Satz, in dem die Stelle liegt
    se: int = 0


def _stellen(zeilen, teile):
    """(Teil-Nr, Art, Zeile, Inhalt ab) aller Inhaltszeilen."""
    for k, t in enumerate(teile):
        if t.kopf >= 0:
            yield k, "t", t.kopf, len(zeilen[t.kopf]) - len(zeilen[t.kopf].lstrip("# "))
        for art, liste in (("b", t.befund), ("e", t.punkte), ("r", t.rest)):
            for i in liste:
                yield k, art, i, _punkt_vorn(zeilen[i], i == t.label)


# ───────────────────────────── Finden: Wort für Wort, nie unscharf ─────────────────────────────
_TOKEN = re.compile(r"[A-Za-zÄÖÜäöüß]+|\d+")
_ENDUNG = re.compile(r"(?:en|er|es|em|e|n|s)$")


def _stamm(w):
    w = nb._falten(w)
    k = _ENDUNG.sub("", w)
    return k if len(k) >= 4 else w


def _gleich(a, b, streng):
    if nb._falten(a) == nb._falten(b):
        return True
    if streng:
        return False
    ga, gb = nb.grad_wort(a), nb.grad_wort(b)
    if ga or gb:
        return bool(ga and gb and ga[0] == gb[0])
    return _stamm(a) == _stamm(b)


def finden(zeilen, teile, such, nur=None):
    """Alle Stellen von such: erst wörtlich (ohne Groß/klein), sonst mit anderer Endung bzw. gleichem Grad-Wort – nie ähnlich
    klingend („medial“ trifft nie „lateral“)."""
    ziel = [m.group(0) for m in _TOKEN.finditer(such or "")]
    if not ziel:
        return []
    for streng in (True, False):
        out = []
        for k, art, i, ab in _stellen(zeilen, teile):
            if nur is not None and k != nur:
                continue
            z = zeilen[i]
            tk = [(m.start(), m.end(), m.group(0)) for m in _TOKEN.finditer(z, ab)]
            j = 0
            while j + len(ziel) <= len(tk):
                if all(_gleich(tk[j + x][2], ziel[x], streng) for x in range(len(ziel))):
                    a, e = tk[j][0], tk[j + len(ziel) - 1][1]
                    sa, se = next(((x, y) for x, y in _saetze(z, ab) if x <= a < y), (ab, len(z)))
                    out.append(Ort(k, art, i, a, e, sa, max(se, e)))
                    j += len(ziel)
                else:
                    j += 1
        if out:
            return out
    return []


def _wortgruppe(such):
    """Enthält die Wortgruppe ein Hauptwort (dann ist Befund + Ergebnis derselben Untersuchung dieselbe Aussage)?"""
    w = [x for x in _TOKEN.findall(such or "") if not nb.grad_wort(x) and not nb._seiten_wort(x) and len(x) >= 4]
    return any(x[:1].isupper() for x in w)


def eindeutig(zeilen, orte, such):
    """Orte, an denen geändert wird → (Orte, ""); mehrdeutig → ([], Grund). Eine Stelle, oder dieselbe Aussage je einmal in
    Befund und Ergebnis EINER Untersuchung („geringe Gonarthrose“ in Beschreibung und Diagnose)."""
    if not orte:
        return [], "nicht gefunden"
    if len(orte) == 1:
        return orte, ""
    if len(orte) == 2 and orte[0].teil == orte[1].teil and sorted(o.art for o in orte) == ["b", "e"]:
        danach = [_TOKEN.search(zeilen[o.zeile], o.e) for o in orte]
        gleich = all(danach) and _gleich(danach[0].group(0), danach[1].group(0), False) and danach[0].group(0)[:1].isupper()
        if _wortgruppe(such) or gleich:
            return orte, ""
    return [], f"steht {len(orte)}× im Befund, nicht eindeutig"


# ───────────────────────────── Änderungen ─────────────────────────────
class Lage:
    """Stand nach n Schritten: Zeilen + Marken. Jeder Schritt arbeitet auf einer Kopie (Rückgängig = voriger Stand)."""

    def __init__(self, text):
        self.zeilen = text.split("\n")
        self.rot, self.diktiert, self.folge = [], [], []
        self.notizen, self.ziel = [], None
        self.hinweise = []                           # nd_spezial: Hinweise neben dem Befund
        self.geleert, self.birads_neu = "", False    # nd_spezial: gelöschter alter BI-RADS, BI-RADS neu diktiert
        self.nur_dexa = False                        # Text ohne Überschrift gehört zur Knochendichte
        self.reibung = []                            # [(Satz, Diktiertes)]: passt nicht mehr zusammen (nur Hinweis, nie geändert)

    def kopie(self):
        return copy.deepcopy(self)

    @property
    def text(self):
        return "\n".join(self.zeilen)

    def teile(self):
        return lesen(self.zeilen)


def _satz_form(s):
    s = " ".join((s or "").split()).strip()
    if not s:
        return ""
    s = s[:1].upper() + s[1:]
    return s if s[-1:] in ".!?:" else s + "."


def _pz(text):
    return nb.PRUEF + text


def _nummern(l, k):
    """Ergebnis-Punkte der Untersuchung k lückenlos (nur wenn nummeriert bzw. aus einem Punkt mehrere wurden)."""
    t = l.teile()[k]
    p = [i for i in t.punkte if i != t.label]
    if len(p) != len(t.punkte) or not p:
        return
    mit = [i for i in p if _NR.match(l.zeilen[i])]
    if not mit:
        return
    for n, i in enumerate(mit, 1):
        m = _NR.match(l.zeilen[i])
        l.zeilen[i] = (l.zeilen[i][m.end():] if len(p) == 1
                       else f"{m.group(1)}{n}{m.group(3)}{m.group(4)}{l.zeilen[i][m.end():]}")


def _zeile_weg(l, i):
    """Leere Zeile entfernen, ohne Überschriften zusammenzuschieben."""
    del l.zeilen[i]


def _satz_setzen(l, i, a, e, neu):
    """Satz [a:e] der Zeile i durch neu ersetzen ("" = weg). Leere Zeile verschwindet → True."""
    z = l.zeilen[i]
    if neu:
        l.zeilen[i] = z[:a] + neu + z[e:]
        return False
    vor, nach = z[:a], z[e:].lstrip()
    if nach:
        l.zeilen[i] = vor + nach
        return False
    vor = vor.rstrip()
    rumpf = _NR.sub("", vor + " x") if _NR.match(vor + " x") else vor
    if rumpf.strip() in ("", "x"):
        _zeile_weg(l, i)
        return True
    l.zeilen[i] = vor
    return False


def _teil_ws(titel, neu, satz, vorlage):
    """Was macht die Widerspruchssperre aus dem Normalsatz satz, wenn neu im Befund steht? → satz (unverändert) | anderer | """""
    t = {"titel": titel, "befund": [neu, satz], "nl": {0, 1}, "ergebnis": []}
    z, _n, h, _o = ws._teil_pruefen(t, set(), False, vorlage)
    if z is None or any("noch keinem Normalsatz" in x for x in h):
        return satz
    r = [s for _n0, s in z if s != neu]
    return r[0] if r else ""


_VERNEINT = re.compile(r"^(?:derzeit\s+)?(?:kein\w*|ohne)\s", re.I)


def _dx(satz):
    """Diagnose-Stämme, „Gelenkserguss“ = „Gelenkerguss“."""
    return {re.sub(r"(?<=gelenk)s(?=ergus)", "", x) for x in nb._diagnosen(satz) if not x.startswith("kein")}


def _gegenteil(verneint, positiv):
    """„Kein Gelenkserguss.“ ↔ „Geringer Gelenkserguss.“: "" = kein Widerspruch, "ganz" = der ganze Satz stimmt nicht mehr,
    "teil" = nur ein Teil der Aufzählung („Kein Erguss und keine Verkalkungen.“)."""
    if not _VERNEINT.match(verneint) or _VERNEINT.match(positiv) or ws._UNSICHER.search(positiv) or not nb._gleiche_stelle(verneint, positiv):
        return ""
    a, b = _dx(verneint), _dx(positiv)
    if not any(x == y or len(y) >= 5 and x.endswith(y) or len(x) >= 5 and y.endswith(x) for x in a for y in b):
        return ""
    return "ganz" if len(a) == 1 and not re.search(r",|(?<![\wäöüß])(?:und|oder|sowie)(?![\wäöüß])", verneint) else "teil"


def _folgen(l, k, neu, alt, vorlage):
    """Normalsätze der Untersuchung k, denen neu widerspricht (und alt noch nicht) → fallen weg / „Ansonsten …“.
    → Stelle (Zeile, Zeichen) des ersten betroffenen Satzes oder None; unsichere Fälle nur Prüfzeile."""
    stelle = None
    t = l.teile()[k]
    if nds.ist_dexa_titel(t.titel) or not t.titel and l.nur_dexa:      # Knochendichte: nie eine Folgeänderung
        return None
    kennt = ws.gruppe(t.titel)[1] is not None
    for i in reversed(t.befund):
        for a, e in reversed(_saetze(l.zeilen[i], _punkt_vorn(l.zeilen[i]))):
            s = l.zeilen[i][a:e]
            if s in l.diktiert or s in neu:
                continue
            wird = s
            g = {_gegenteil(s, n) for n in neu} - {_gegenteil(s, o) for o in alt}
            if "ganz" in g:
                wird = ""
            for n in neu if kennt else ():
                x = _teil_ws(t.titel, n, wird, vorlage) if wird else ""
                if x != wird and not any(_teil_ws(t.titel, o, wird, vorlage) == x for o in alt):
                    wird = x
            if wird == s:
                # kein Vorlagensatz (von der Schreibkraft formuliert) → nicht anfassen, nur zeigen
                if "teil" in g or kennt and any(_teil_ws(t.titel, n, s, ()) != s and not any(_teil_ws(t.titel, o, s, ()) != s for o in alt) for n in neu):
                    l.rot.append(_pz(f"„{s}“ passt nicht mehr zu „{neu[0]}“"))
                continue
            weg = _satz_setzen(l, i, a, e, wird)
            if wird:
                l.folge.append(wird)
            stelle = (i, a, bool(wird), weg)
    return stelle


_NORMAL_ERGEBNIS = re.compile(r"unauffällig|regelrecht|altersentsprechend|kein(?:e|en)? (?:pathologisch|auffällig)|ohne (?:path|auffäll)|"
                              r"o\. ?B\.|normalbefund|normale[rsn]? (?:darstellung|befund)", re.I)


def _ist_normal_ergebnis(s):
    return bool(_NORMAL_ERGEBNIS.search(s)) and not br.has_pathology(s) and not nb._diagnosen(s)


def _erg_teil(teile, k):
    """Wo steht das Ergebnis der Untersuchung k? Eigenes, sonst das gemeinsame am Schluss → (Teil-Nr, gemeinsam)."""
    if teile[k].label >= 0 or not any(t.label >= 0 for t in teile[k:]):
        return k, False
    return next(i for i in range(k, len(teile)) if teile[i].label >= 0), True


def _steht_anders(l, k, s):
    """Steht dieselbe Diagnose an derselben Stelle schon anders da (anderer Grad, oder das Diktierte verneint sie)? → Satz."""
    teile = l.teile()
    ke, _g = _erg_teil(teile, k)
    for liste, nur_gegenteil in ((teile[ke].punkte, False), (teile[k].befund, True)):
        for i in liste:
            z = l.zeilen[i]
            for a, e in _saetze(z, _punkt_vorn(z, i == teile[ke].label)):
                p = z[a:e]
                if nb._norm_satz(p) == nb._norm_satz(s):
                    continue
                if _gegenteil(s, p) or not nur_gegenteil and not _VERNEINT.match(p) and not _VERNEINT.match(s) \
                        and _dx(p) & _dx(s) and nb._gleiche_stelle(p, s):
                    return p
    return ""


def _punkt_dazu(l, k, satz, normal_weg=True):
    """Ergebnis-Punkt anfügen (Normal-Ergebnis fällt weg, außer normal_weg = False)."""
    teile = l.teile()
    ke, gemeinsam = _erg_teil(teile, k)
    t = teile[ke]
    for i in t.punkte:
        p = l.zeilen[i][_punkt_vorn(l.zeilen[i], i == t.label):]
        if nb._norm_satz(p) == nb._norm_satz(satz):
            return True
    if t.label < 0:
        ende = max([t.kopf] + t.befund + t.rest)
        l.zeilen[ende + 1:ende + 1] = ["", "## Ergebnis", satz]
        l.diktiert.append(satz)
        return True
    if t.label in t.punkte:                              # „Ergebnis: Unauffällig.“ in einer Zeile
        v = _punkt_vorn(l.zeilen[t.label], True)
        if normal_weg and len(t.punkte) == 1 and not gemeinsam and _ist_normal_ergebnis(l.zeilen[t.label][v:]):
            l.zeilen[t.label] = l.zeilen[t.label][:v] + satz
        else:
            l.zeilen.insert(t.punkte[-1] + 1, satz)
        l.diktiert.append(satz)
        return True
    if not gemeinsam:
        for i in reversed(t.punkte if normal_weg else []):
            if _ist_normal_ergebnis(l.zeilen[i][_punkt_vorn(l.zeilen[i]):]):
                _zeile_weg(l, i)
        t = l.teile()[ke]
    else:
        l.rot.append(_pz(f"Ergebnis „{satz}“ gilt für {teile[k].titel or 'eine Untersuchung'} – gemeinsames Ergebnis bitte prüfen"))
    if not t.punkte:
        l.zeilen.insert(t.label + 1, satz)
    else:
        i = t.punkte[-1]
        if len(t.punkte) == 1 and not _NR.match(l.zeilen[i]):
            l.zeilen[i] = "1. " + l.zeilen[i]
        n = _NR.match(l.zeilen[i])
        l.zeilen.insert(i + 1, (f"{int(n.group(2)) + 1}{n.group(3)}{n.group(4)}" if n else "") + satz)
    l.diktiert.append(satz)
    return True


def _befund_dazu(l, k, saetze, stelle):
    """Neue Beschreibungssätze: an die Stelle des weggefallenen bzw. vor den „Ansonsten“-Satz, sonst als Zeile ans Ende."""
    if not saetze:
        return
    text = " ".join(saetze)
    t = l.teile()[k]
    if stelle is not None:
        i, a, _bleibt, zeile_weg = stelle
        if zeile_weg:
            l.zeilen.insert(i, text)
        else:
            z = l.zeilen[i]
            hinten = z[a:].lstrip()
            l.zeilen[i] = (z[:a].rstrip() + " " if z[:a].strip() else z[:a]) + text + (" " + hinten if hinten else "")
    elif t.befund:
        i = t.befund[-1]
        if ws._REST.search(l.zeilen[i]) and len(t.befund) > 1:
            i -= 1
        l.zeilen.insert(i + 1, text)
    else:
        i = next((x for x in range(max(t.kopf, 0), t.ende) if _BEF_ZEILE.match(l.zeilen[x])), t.kopf)
        l.zeilen.insert(i + 1, text)
    l.diktiert += saetze


# ───────────────────────────── neuer Satz: Georgs Regeln über ein Hilfsgerüst ─────────────────────────────
class Helfer:
    """Rechnet einen neuen Satz mit dem gewohnten Weg (nur_befund) auf einem Hilfsgerüst DERSELBEN Untersuchung und nimmt
    davon nur das Neue: Beschreibung → Befund, Diagnose → Ergebnis. Der bestehende Text ist nie Teil dieser Rechnung."""

    def __init__(self, templates, neu, kuerzel, vorbereiten=None):
        self.templates, self.neu, self.kuerzel = templates or {}, neu or {}, kuerzel
        self.vorbereiten = vorbereiten or (lambda ev: ev)
        self.vorlage = nb._vorlagensaetze(self.templates)

    def geruest(self, titel):
        """Gerüst-Abschnitt dieser Untersuchung (gleiche Region, Art und Seite), sonst leer."""
        reg, mod, seite = cv.regionen(titel), cv.modalitaet_text(titel), br.wid_seite(titel)
        kand = [t for t in ng._abschnitte(self.neu.get("intern") or "")
                if cv.regionen(t["titel"]) & reg and (not mod or cv.modalitaet_text(t["titel"]) in (None, "", mod))
                and (not seite or br.wid_seite(t["titel"]) in ("", None, seite))]
        kand = [t for t in kand if nb._falten(t["titel"]) == nb._falten(titel)] or kand
        if kand:
            return "\n".join(kand[0]["zeilen"]).strip()
        return f"## {titel}\n\n## Befund\n\n## Ergebnis" if titel else ""

    def _rechnen(self, intern, ev):
        st = nb.fall_rendern(intern, ev, self.templates, None, (), kuerzel=self.kuerzel)
        z = st.text.split("\n")
        b, e = [], []
        for t in lesen(z):
            b += [z[i][a:x] for i in t.befund for a, x in _saetze(z[i], 0) if not z[i].startswith("⚠")]
            e += [z[i][_punkt_vorn(z[i], i == t.label):] for i in t.punkte if not z[i].startswith("⚠")]
        return b, e

    def zerlegen(self, titel, satz):
        """→ (Beschreibungssätze, Ergebnis-Punkte) für einen neuen Satz."""
        intern = self.geruest(titel)
        if not intern:
            return [satz], ([satz] if br.has_pathology(satz) else [])
        b0, e0 = self._rechnen(intern, [])
        b1, e1 = self._rechnen(intern, self.vorbereiten([{"art": "diktat", "text": satz}]))
        alt = {nb._norm_satz(x) for x in b0 + e0}
        b = [x for x in b1 if nb._norm_satz(x) not in alt and not ws._VORN_REST.match(x)]
        # aus einem Normalsatz nur Gekürztes ist nichts Diktiertes
        b = [x for x in b if not any(nb._norm_satz(x) in nb._norm_satz(y) for y in b0)]
        e = [x for x in e1 if nb._norm_satz(x) not in alt]
        b, e = b or ([] if e else [satz]), list(e)
        d = nb._diagnosen(satz)                      # eine diktierte Diagnose geht nie verloren (z. B. kein Gerüst zur Leistung)
        if d and not e and not d & nb._diagnosen(" ".join(b)):
            e.append(_satz_form(_KOPF.sub("", satz)))
        return b, e


# ───────────────────────────── Schritte ─────────────────────────────
_NEU = re.compile(r"^(?:bitte\s+)?(?:den\s+)?(?:ganzen\s+|gesamten\s+)?befund\s+(?:ganz\s+|komplett\s+)?neu(?:\s+(?:diktieren|erstellen|machen))?"
                  r"(?:\s*[:,]\s*(?P<rest>\S.*))?$|^(?:neuer|neuen)\s+befund$", re.I)
_VERB = re.compile(r"^(?:bitte\s+)?(?:ersetze|ersetz|ersetzen|korrigiere|korrigier|korrigieren|ändere|aendere)\s+", re.I)
_ARTIKEL = re.compile(r"^(?:(?:bitte|den|die|das|der|dem)\s+)*(?:(?:satz|text|teil|wort|wörter|begriff)\s+)?(?:(?:mit|über)\s+)?"
                      r"(?:(?:den|die|das|der|dem)\s+(?=\S))?", re.I)
_STATT = re.compile(r"(?<![\wäöüß])(?:statt|anstatt|anstelle(?:\s+von)?)(?![\wäöüß])", re.I)
_KOPF = re.compile(r"^[^:.,]{3,60}:\s+(?=\S)")
# Beschreibung, die zu einer Diagnose gehört, ohne sie zu nennen (nur für Prüfzeilen, geändert wird sie nie)
_GEHOERT_ZU = ((re.compile(r"arthrose|arthrot", re.I), re.compile(r"gelenk\w*spalt|osteophyt|sklerosierung|randzuschärfung", re.I)),
               (re.compile(r"osteochondro|chondrose", re.I), re.compile(r"intervertebral|bandscheiben(?:raum|räum|fach|fäch)", re.I)))
_KLAMMER = re.compile(r"\((?=[^)]*\bGrad\b)[^)]*\)")
_GEHT_NICHT = ("geht beim Nachdiktieren nicht – „Ersetze … durch …“, „Streiche …“ oder „Befund neu“")


_BEI = r"(?:nach|hinter|bei(?:m|\s+(?:der|dem|den))?|zu[mr]?)"
_FUEGE = re.compile(r"^(?:(?:bitte|und|dann)\s+)*(?:(?P<v>füge?n?)(?:\s+(?:bitte|noch|auch))*\s+(?P<x>\S.*?)\s+(?:an|hinzu|ein|dazu)|"
                    r"(?P<w>ergänzen?)(?:\s+(?:bitte|noch|auch))*\s*:?\s+(?P<y>\S.*))$", re.I)
_WORTREST = {"bei", "und", "im", "in", "der", "die", "das", "den", "dem", "des", "ein", "eine", "für", "als", "wie", "oder", "am", "an"}
OHNE_ZIEL = "Stelle unklar – in den Text klicken und noch einmal diktieren"
MESSWERT_ZU = nds.MESSWERT_ZU


def _diktat_saetze(text):
    """Sätze eines Abschnitts; „Füge bei Punkt 1 … an“ bleibt ein Satz (sonst läse nb.saetze „Punkt“ als Satzzeichen)."""
    t = re.sub(r"(?<!\w)(f(?:ü|ue)gen?\b[^.!?]*?\s)punkt(?=\s+\d)", r"\1Ergebnispunkt", str(text or ""), flags=re.I)
    return [re.sub(r"Ergebnispunkt(?=\s+\d)", "Punkt", s) for s in nb.saetze(t, teilen=False)]


def _grad_paar(alt, neu):
    """„mäßigen“ → „deutlich ausgeprägte“: das erste Wort steigert nur, gebeugt wird das zweite wie die alte Stelle („deutlich
    ausgeprägten“; sonst stand „hochgradigen ausgeprägte“ da, Abnahme 02.01.2027). → Text oder None."""
    m = re.fullmatch(r"(deutlich|stark|gering|mäßig|hochgradig)\s+([a-zäöüß]{3,}?t)(?:e[nrsm]?)?", neu.strip(), re.I)
    e = re.fullmatch(r"[A-Za-zÄÖÜäöüß]+?(e[nrsm]?)", alt.strip())
    if not m or not e or not nb.grad_wort(alt.strip()):
        return None
    erst = m.group(1).lower()
    return (erst[:1].upper() + erst[1:] if alt.strip()[:1].isupper() else erst) + " " + m.group(2).lower() + e.group(1)


def _zeile_von(text, pos):
    """Zeichen im Text → (Zeile, Zeichen darin)"""
    pos = max(0, min(len(text), pos))
    return text.count("\n", 0, pos), pos - (text.rfind("\n", 0, pos) + 1)


def _zeichen(zeilen, i, c):
    return sum(len(z) + 1 for z in zeilen[:i]) + c


def _ueber(z):
    """Überschrift einer Untersuchung oder eines Abschnitts (ohne eigenen Inhalt)?"""
    m = _ERG_ZEILE.match(z)
    return bool(ng._ist_titel(z) or _BEF_ZEILE.match(z) or m and not m.group("rest"))


def gesperrt(l, i, a, e):
    """Liegt die Stelle in Gesperrtem? Knochendichte: Überschrift, Zeilen mit Messwerten, Sätze mit Messwerten in der Beurteilung; Brust:
    Zweitbefund. → Grund oder "". Die ändert kein Diktat (dahinter geht es weiter)."""
    t = next((t for t in l.teile() if t.kopf <= i < t.ende), None)
    if t is None:
        return ""
    if nds.ist_brust_titel(t.titel):
        return nds.ZWEIT_ZU if i in nds.zweit_zeilen(l.zeilen, t) else ""
    if not (nds.ist_dexa_titel(t.titel) or not t.titel and l.nur_dexa):
        return ""
    z = l.zeilen[i]
    if i == t.kopf or (t.label < 0 or i < t.label) and nds.dexa_zeile_zu(z):
        return MESSWERT_ZU
    return MESSWERT_ZU if any(nds.dexa_satz_zu(z[x:y]) and x < max(e, a + 1) and a < y for x, y in _saetze(z, _punkt_vorn(z))) else ""


def frei(l, orte):
    """Gesperrte Fundstellen zählen nicht → (freie Orte, Grund, wenn nur Gesperrtes übrig ist)."""
    zu = [gesperrt(l, o.zeile, o.a, o.e) for o in orte]
    gut = [o for o, g in zip(orte, zu) if not g]
    return gut, "" if gut else next((g for g in zu if g), "")


def _geruest_befehl(s):
    """„Rest unauffällig“, „Alles o. B.“, „BWS nicht durchgeführt“: Befehle ans Gerüst, hier gibt es keines."""
    k = nb._ohne_schluss(s)
    m = ng._NICHT.match(k)
    return bool(ng._ALLES.match(k) or ng._REST.match(k) or m and any(cv.regionen(x or "") for x in m.groupdict().values()))


class Nachdiktat:
    def __init__(self, bestand, helfer):
        self.b, self.h = bestand, helfer
        self.stapel = [Lage(bestand["text"])]
        self.meldungen, self.fertig = [], False
        self.saetze = self.befehle = 0
        self.aktuell = None                          # zuletzt genannte Untersuchung (nur innerhalb eines Abschnitts)
        self.pos = None                              # Cursor im Text (Zeichen), solange am Cursor diktiert wird
        self.unten, self.nicht = [], []              # Zeilen unter dem Befund zum letzten Diktat („Eingefügt: …“, „Nicht im Befund: …“)
        self.schatz = ndc.wortschatz(helfer.templates)
        self.lage.nur_dexa = bool(bestand.get("nur_dexa"))
        self.grad = ndg.an(helfer.kuerzel)           # Grad der Beschreibung folgt dem Ergebnis
        self.ausgang = bestand["text"]               # gelesene Fassung (rendern), auch wenn von Hand weitergeschrieben wurde
        self._bleibt, self._schub = None, []         # rote Zeile des laufenden Schritts; Verschiebungen durch das Mitziehen
        self.spezial = nds.Spezial(self, _modul(), bestand, helfer.neu.get("leistungen")) if bestand.get("mamma_dexa") else None

    def _bewacht(self, fn, was):
        return self._mit_grad((lambda: self.spezial.bewacht(fn, was)) if self.spezial is not None else fn)

    def _mit_grad(self, fn):
        """Ein Diktatschritt; hat er den Grad einer Diagnose im Ergebnis geändert, folgt ihre Beschreibung im selben Schritt."""
        vorher, n, pos = self.lage, len(self.stapel), self.pos
        self._bleibt, self._schub = None, []
        erg = fn()
        l, bleibt = self.lage, self._bleibt
        if len(self.stapel) <= n:
            return erg
        erledigt, self._vor_grad = [], l.text
        if self.grad and l.zeilen != vorher.zeilen:
            schub, saetze, erledigt = ndg.mitziehen(_modul(), l, vorher.zeilen)
            if schub:
                self.stapel[n:] = [l]                # ein Diktat = ein Schritt zurück
                if pos != self.pos and self.pos is not None:
                    self.pos = ndg.schieben(schub, self.pos)
                else:
                    self._schub = schub
            kurz = lambda x: x.rstrip(".") if len(x) <= 120 else x[:117] + "…"   # noqa: E731
            self.unten += [f"Im Befund mitgeändert: „{kurz(a)}“ → „{kurz(b)}“" for a, b in saetze]
        if bleibt and not (erledigt and all(erledigt)):
            l.rot.append(bleibt)
        return erg

    def grad_hinweise(self):
        """Grad nur auf einer Seite geändert (unklar, von Hand, nur im Befund): Hinweis, außer die rote Zeile sagt es schon."""
        l = self.lage
        if not self.grad:
            return []
        return [h for h in ndg.hinweise(_modul(), self.ausgang, l.text, l.nur_dexa)
                if not any(h.split("„", 1)[1].split("“", 1)[0] in r for r in l.rot)]

    @property
    def lage(self):
        return self.stapel[-1]

    def _neu(self):
        self.stapel.append(self.lage.kopie())
        return self.lage

    def _pruef(self, text):
        l = self._neu()
        z = _pz(text)
        if z not in l.rot:
            l.rot.append(z)
        self.meldungen.append("⚠ " + text)

    def rueckgaengig(self):
        if len(self.stapel) > 1:
            self.stapel.pop()
            self.meldungen.append("✓ Rückgängig")
            return True
        self.meldungen.append("Nichts rückgängig zu machen")
        return False

    # ── ein Ereignis ──
    def ereignis(self, ev):
        art = str(ev.get("art") or "diktat")
        self.unten, self.nicht = [], []
        if art != "cursor":
            self.pos = None
        if art == "cursor":
            self.cursor_diktat(ev)
        elif art == "pruef_weg":
            self.pruef_weg(ev.get("zeile"))
        elif art == "ersetzen":
            self._bewacht(lambda: self.markiert(str(ev.get("alt") or ""), ev.get("nr"), str(ev.get("text") or "")), str(ev.get("text") or ""))
        elif art == "diktat":
            self.aktuell = None
            for s in _diktat_saetze(ev.get("text")):
                self._bewacht(lambda s=s: self.satz(s), s)

    def satz(self, s):
        if self.spezial is not None and self.spezial.satz(s):
            return None
        b = nb.befehl(s)
        if b is None:
            return self.neuer_satz(s)
        self.befehle += 1
        if b.art == "rueckgaengig":
            self.rueckgaengig()
        elif b.art == "notiz":
            self._neu().notizen.append(b.text)
            self.meldungen.append(f"✓ Notiz fürs Sekretariat: „{b.text}“")
        elif b.art in ("zur_korrektur", "direkt_vidieren"):
            self._neu().ziel = nb.ZIEL_SCHREIBRAUM if b.art == "zur_korrektur" else nb.ZIEL_VIDIERLISTE
            self.meldungen.append(f"✓ Dieser Befund {nb.ZIEL_NAME[self.lage.ziel]}")
        elif b.art == "fertig":
            self.fertig = True
            self.meldungen.append("✓ Fertig – EOL")
        elif b.art == "pruef_weg":
            self.pruef_weg(None)
        elif b.art in ("ersetzen", "statt"):
            alt, neu = self.teilen(s, b)
            self.ersetzen(alt, neu)
        elif b.art == "punkt_korrigieren" and b.wort != "senf":
            self.punkt(b.nummern[0], b.neu)
        elif b.art == "punkt_streichen" and b.wort != "senf":
            self.punkte_weg(b.nummern)
        elif b.art == "streiche_text":
            self.streichen(b.alt)
        elif b.art == "streiche_wort":
            self.satz_weg(b.wort)
        else:
            self._pruef(f"„{s.rstrip('.')}“ {_GEHT_NICHT}")

    def pruef_weg(self, zeile):
        l = self._neu()
        weg = None if not zeile else nb._pz_norm(zeile)
        l.rot = [r for r in l.rot if weg is not None and nb._pz_norm(r) != weg]
        self.meldungen.append("✓ Prüfzeile erledigt – entfernt")

    # ── Ersetzen ──
    def teilen(self, s, b):
        """„Ersetze A durch B“: Trennstelle, bei der A im Befund steht („… Arthrose mit Erguss durch …“)."""
        roh = nb._ohne_schluss(s)
        l = self.lage
        da = lambda x: bool(finden(l.zeilen, l.teile(), _ARTIKEL.sub("", x)))   # noqa: E731
        if b.art == "statt":
            if "," in b.roh:
                x, y = b.roh.split(",", 1)
                return x.strip(), y.strip()
            w = b.roh.split()
            for k in range(len(w) - 1, 0, -1):
                if da(" ".join(w[:k])):
                    return " ".join(w[:k]), " ".join(w[k:])
            return b.roh, ""
        if _STATT.search(roh):                       # „Korrigiere B statt A“
            return b.alt, b.neu
        rumpf = _VERB.sub("", roh)
        for wort in ("durch", "mit|zu|in|auf"):
            for m in re.finditer(r"\s+(?:" + wort + r")\s+", rumpf, re.I):
                if da(rumpf[:m.start()]):
                    return rumpf[:m.start()], rumpf[m.end():]
        return b.alt, b.neu

    def ersetzen(self, alt, neu):
        neu = (neu or "").strip().rstrip(".").strip()
        alt = (alt or "").strip(" .,:;„“\"")
        if not alt or not neu:
            return self._pruef(f"Ersetzen „{alt or '…'}“: nicht verstanden – bitte „Ersetze … durch …“ sagen")
        teile = self.lage.teile()
        orte = finden(self.lage.zeilen, teile, alt)
        kurz = _ARTIKEL.sub("", alt)
        if not orte and kurz and kurz != alt:
            alt, orte = kurz, finden(self.lage.zeilen, teile, kurz)
        if len(orte) > 1 and self.aktuell is not None:
            orte = [o for o in orte if o.teil == self.aktuell] or orte
        orte, zu = frei(self.lage, orte)
        wo, grund = eindeutig(self.lage.zeilen, orte, alt)
        grund = zu or grund
        if grund:
            return self._pruef(f"Ersetzen „{alt}“ durch „{neu}“: {grund} – nichts geändert")
        alt_e = self.lage.zeilen[wo[0].zeile][wo[0].sa:wo[0].se] if len(wo) == 1 and wo[0].art == "e" else ""
        self.aendern(wo, neu)
        s = self._beschreibung_bleibt(wo[0], alt_e) if alt_e else ""
        if s and nb._grade(alt_e) and nb.grade_in(neu):
            self._bleibt = _pz(ndg.HINWEIS_E.format(s))
        self.meldungen.append(f"✓ Ersetzt: „{alt}“ → „{neu}“")
        return None

    def aendern(self, orte, neu, woertlich=False, allein=False):
        """Stellen ersetzen; danach nur die Folgen für Normalsätze derselben Untersuchung. allein (Markierung überdiktiert, Georg
        31.12.2026 „alles andere vom text bleibt unberührt“): keine Folgen, nur ein Hinweis unten."""
        l = self._neu()
        paare = []
        for o in sorted(orte, key=lambda x: (-x.zeile, -x.a)):
            z = l.zeilen[o.zeile]
            alt_s = z[o.sa:o.se]
            paar = None if woertlich else _grad_paar(z[o.a:o.e], neu)
            n = z[:o.a] + (paar or neu) + z[o.e:] if woertlich or paar else nb._ersetzen_text(z, o.a, o.e, neu)
            l.zeilen[o.zeile] = n
            neu_s = n[o.sa:o.se + len(n) - len(z)]
            if not woertlich:
                neu_s, k_ok = self.grad_klammer(l.teile()[o.teil].titel, alt_s, neu_s)
                l.zeilen[o.zeile] = n[:o.sa] + neu_s + n[o.se + len(n) - len(z):]
                if not k_ok:
                    l.rot.append(_pz(f"„{neu_s}“: Grad in der Klammer bitte prüfen"))
            l.diktiert.append(neu_s.strip())
            paare.append((o, alt_s, neu_s.strip()))
        for o, alt_s, neu_s in paare:
            if o.art == "t":
                continue
            if allein:
                self._reibung(l, o.teil, neu_s, alt_s)
                continue
            stelle = _folgen(l, o.teil, [neu_s], [alt_s], self.h.vorlage)
            if stelle is None and o.art != "b" or len(paare) > 1:
                continue
            self.ergebnis_folgt(l, o, alt_s, neu_s)
        self.befehle_ohne_wirkung(l)
        return l

    def grad_klammer(self, titel, alt_s, neu_s):
        """„Geringe Gonarthrose (Arthrose Grad 2 …)“ → „Mäßige …“: die Klammer gehört zum geänderten Satz und wird nach der
        gewohnten Tabelle neu bestimmt. → (Satz, sicher?)"""
        m = _KLAMMER.search(neu_s)
        if not m or _KLAMMER.search(alt_s) is None or _KLAMMER.search(alt_s).group(0) != m.group(0) \
                or nb._grade(_KLAMMER.sub("", alt_s)) == nb._grade(_KLAMMER.sub("", neu_s)):
            return neu_s, True
        ohne = " ".join(_KLAMMER.sub("", neu_s).split())
        ohne = re.sub(r"\s+(?=[.,;])", "", ohne)
        _b, e = self.h.zerlegen(titel, ohne)
        for x in e:
            n = _KLAMMER.search(x)
            if n and nb._norm_satz(_KLAMMER.sub("", x)) == nb._norm_satz(ohne):
                return neu_s[:m.start()] + n.group(0) + neu_s[m.end():], True
        return neu_s, False

    def ergebnis_folgt(self, l, o, alt_s, neu_s):
        """Aus einem Normalsatz wurde ein Befund: „Unauffällig“ im Ergebnis stimmt dann nicht mehr → das Diktierte steht dort."""
        if o.art != "b" or br.has_pathology(alt_s) or not br.has_pathology(neu_s):
            return
        teile = l.teile()
        ke, gemeinsam = _erg_teil(teile, o.teil)
        t = teile[ke]
        if gemeinsam or t.label < 0 or not t.punkte or not all(
                _ist_normal_ergebnis(l.zeilen[i][_punkt_vorn(l.zeilen[i], i == t.label):]) for i in t.punkte):
            return
        _b, e = self.h.zerlegen(t.titel, neu_s)
        for x in e or [neu_s]:
            _punkt_dazu(l, o.teil, x)

    def befehle_ohne_wirkung(self, l):
        if l.zeilen == self.stapel[-2].zeilen:
            self.meldungen.append("Steht schon so im Befund")

    def markiert(self, alt, nr, text):
        """Markierung im Befund überdiktiert: genau diese Stelle (die nr-te gleiche)."""
        s = [x for x in nb.saetze(text, teilen=False)]
        if len(s) == 1 and nb.befehl(s[0]) is not None:
            return self.satz(s[0])
        neu = " ".join(s).strip()
        voll = self.lage.text
        i, k = voll.find(alt), 0
        while i >= 0 and k < int(nr or 0):
            i, k = voll.find(alt, i + 1), k + 1
        if i < 0 or not alt.strip() or not neu:
            return self._pruef(f"Markierter Text „{alt.strip()[:60]}“ nicht gefunden – „{neu}“ bitte einsetzen")
        v, h = len(alt) - len(alt.lstrip()), len(alt) - len(alt.rstrip())
        a, e = i + v, i + len(alt) - h
        za, ze = voll.count("\n", 0, a), voll.count("\n", 0, e)
        ab = a - (voll.rfind("\n", 0, a) + 1)
        if za == ze:
            z = self.lage.zeilen[za]
            ende = ab + (e - a)
            for t, art, i2, vorn in _stellen(self.lage.zeilen, self.lage.teile()):
                if i2 == za:
                    ab2 = max(ab, vorn)
                    sa, se = next(((x, y) for x, y in _saetze(z, vorn) if x <= ab2 < y), (vorn, len(z)))
                    if not alt.rstrip().endswith((".", "!", "?")) and neu.endswith("."):
                        neu = neu[:-1]
                    zu = gesperrt(self.lage, za, ab2, ende)
                    if zu:
                        return self._pruef(f"„{neu}“ nicht eingesetzt – {zu}")
                    self.aendern([Ort(t, art, za, ab2, ende, sa, max(se, ende))], neu, allein=nb._nachsatz_ort(self.h.kuerzel))
                    self.meldungen.append(f"✓ Markierung ersetzt: „{neu}“")
                    return None
        l = self._neu()                              # über mehrere Zeilen markiert
        l.zeilen = (voll[:a] + neu + voll[e:]).split("\n")
        l.diktiert.append(neu)
        self.meldungen.append(f"✓ Markierung ersetzt: „{neu}“")
        return None

    # ── Ergebnis-Punkte ──
    def _punkt_ort(self, n):
        teile, out = self.lage.teile(), []
        for k, t in enumerate(teile):
            if self.aktuell is not None and k != self.aktuell:
                continue
            j = 0
            for i in t.punkte:
                m = _NR.match(self.lage.zeilen[i])
                j = int(m.group(2)) if m else j + 1
                if j == n:
                    z = self.lage.zeilen[i]
                    v = _punkt_vorn(z, i == t.label)
                    out.append(Ort(k, "e", i, v, len(z.rstrip()), v, len(z.rstrip())))
        if len(out) == 1:
            zu = gesperrt(self.lage, out[0].zeile, out[0].a, out[0].e)
            return (None, zu) if zu else (out[0], "")
        return None, ("nicht gefunden" if not out else f"gibt es {len(out)}× (mehrere Untersuchungen), nicht eindeutig")

    def _im_befund(self, o):
        """Steht der Punkt wortgleich genau einmal als Satz im Befund derselben Untersuchung? → Ort."""
        z = self.lage.zeilen
        p = nb._norm_satz(z[o.zeile][o.a:o.e])
        out = [Ort(o.teil, "b", i, a, e, a, e) for i in self.lage.teile()[o.teil].befund
               for a, e in _saetze(z[i], _punkt_vorn(z[i])) if nb._norm_satz(z[i][a:e]) == p]
        return out if len(out) == 1 else []

    def _beschreibung_bleibt(self, o, alt):
        z = self.lage.zeilen
        t = self.lage.teile()[o.teil]
        d = nb._diagnosen(alt)
        for i in t.befund:
            for a, e in _saetze(z[i], 0):
                s = z[i][a:e]
                if s not in self.lage.diktiert and br.has_pathology(s) and (d & nb._diagnosen(s) or nb._familie_paar(s, alt)
                                                                               or any(x.search(alt) and y.search(s) for x, y in _GEHOERT_ZU)):
                    return s
        return ""

    def punkt(self, n, neu):
        o, grund = self._punkt_ort(n)
        if o is None:
            return self._pruef(f"Punkt {n} {grund} – „{neu}“ bitte einsetzen")
        alt = self.lage.zeilen[o.zeile][o.a:o.e]
        im_b = self._im_befund(o)
        self.aendern([o] + im_b, _satz_form(neu), woertlich=True)
        self.meldungen.append(f"✓ Punkt {n} ersetzt: „{neu}“")
        s = "" if im_b else self._beschreibung_bleibt(o, alt)
        if s:
            self._bleibt = _pz(f"Punkt {n} geändert – Beschreibung „{s}“ steht unverändert im Befund")
        return None

    def _rest_beschreibung(self, o, text):
        """Nur im Ergebnis gestrichen: die Beschreibung bleibt stehen (nicht angesprochen) → Prüfzeile."""
        s = self._beschreibung_bleibt(o, text) if text else ""
        if s:
            self.lage.rot.append(_pz(f"„{text}“ im Ergebnis gestrichen – Beschreibung „{s}“ steht noch im Befund"))

    def punkte_weg(self, nummern):
        orte = []
        for n in nummern:
            o, grund = self._punkt_ort(n)
            if o is None:
                return self._pruef(f"Punkt {n} {grund} – nichts gestrichen")
            orte.append((n, o))
        alle = [o for _n, o in orte] + [x for _n, o in orte for x in self._im_befund(o)]
        alt = [(o, self.lage.zeilen[o.zeile][o.a:o.e], bool(self._im_befund(o))) for _n, o in orte]
        self._saetze_weg(alle)
        for o, text, mit in alt:
            self._rest_beschreibung(o, "" if mit else text)
        self.meldungen.append(f"✓ Punkt {', '.join(str(n) for n in nummern)} gestrichen")
        return None

    def _saetze_weg(self, orte, neu=None):
        """Ganze Sätze heraus (bzw. neu = {(Zeile, Satzanfang): gekürzter Satz})."""
        l = self._neu()
        for o in sorted(orte, key=lambda x: (-x.zeile, -x.sa)):
            n = (neu or {}).get((o.zeile, o.sa), "")
            _satz_setzen(l, o.zeile, o.sa, o.se, n)
            if n:
                l.diktiert.append(n)
        for k in sorted({o.teil for o in orte}):
            _nummern(l, k)
            t = l.teile()[k] if k < len(l.teile()) else None
            if t is not None and t.label >= 0 and not t.punkte and any(o.teil == k and o.art == "e" for o in orte):
                l.rot.append(_pz(f"{t.titel.rstrip(',: ') or 'Befund'}: Ergebnis ist jetzt leer – bitte diktieren"))
        return l

    # ── Streichen ──
    def streichen(self, was):
        was = _ARTIKEL.sub("", " ".join((was or "").split()).strip(" .,:;„“\""))
        teile = self.lage.teile()
        orte = [o for o in finden(self.lage.zeilen, teile, was) if o.art != "t"]
        if len(orte) > 1 and self.aktuell is not None:
            orte = [o for o in orte if o.teil == self.aktuell] or orte
        orte, zu = frei(self.lage, orte)
        wo, grund = eindeutig(self.lage.zeilen, orte, was)
        grund = zu or grund
        if grund:
            return self._pruef(f"Streichen „{was}“: {grund} – nichts gestrichen")
        neu, umfeld = {}, " ".join(self.lage.zeilen[o.zeile][o.sa:o.se] for o in wo)
        for o in wo:
            s = self.lage.zeilen[o.zeile][o.sa:o.se]
            if nb._norm_satz(s) == nb._norm_satz(was) or re.match(r"(?:kein\w*|ohne)\s", s, re.I):
                continue                             # der ganze (bzw. verneinte) Satz fällt
            kurz, rest = nb.streichen_satz(s, self.lage.zeilen[o.zeile][o.a:o.e], umfeld)
            if rest:
                return self._pruef(f"Streichen „{was}“: „{rest}“ hängt im selben Satz – nichts gestrichen, bitte Satz neu diktieren")
            neu[(o.zeile, o.sa)] = kurz
        alt_e = self.lage.zeilen[wo[0].zeile][wo[0].sa:wo[0].se] if len(wo) == 1 and wo[0].art == "e" else ""
        self._saetze_weg(wo, neu)
        self._rest_beschreibung(wo[0], alt_e)
        self.meldungen.append(f"✓ Gestrichen: „{was}“")
        return None

    def satz_weg(self, wort):
        orte = [o for o in finden(self.lage.zeilen, self.lage.teile(), _ARTIKEL.sub("", wort)) if o.art != "t"]
        orte, zu = frei(self.lage, orte)
        je_satz = list({(o.zeile, o.sa): o for o in orte}.values())
        wo, grund = eindeutig(self.lage.zeilen, je_satz, wort)
        grund = zu or grund
        if grund:
            return self._pruef(f"„Streiche {wort}-Satz“: {grund} – nichts gestrichen")
        self._saetze_weg(wo)
        self.meldungen.append(f"✓ Satz mit „{wort}“ gestrichen")
        return None

    # ── Cursor im Text (kaiscribe-nachdiktat-cursor-n1) ──
    def _aussage(self, t):
        return bool(br.has_pathology(t) or nb._diagnosen(t) or _VERNEINT.match(t))

    def cursor_diktat(self, ev):
        """Diktat bei gesetztem Cursor: Befehle wie immer, alles andere genau an die Stelle."""
        self.aktuell = None
        self.pos = ndc.stelle(str(ev.get("gesehen") or self.lage.text), ev.get("pos"), self.lage.text)
        offen = []

        def los():
            if offen:
                x = " ".join(offen)
                offen.clear()
                self._bewacht(lambda: self.am_cursor(x), x)
        for s in _diktat_saetze(ev.get("text")):
            if stz.fragment(s) and not ndc.bruchstueck(s, self._aussage, self.schatz) or stz.fragment(s) and nb._falten(s.strip(" .")) in _WORTREST:
                self.nicht.append({"text": s, "grund": "abgebrochen", "inhalt": ""})
            elif self.pos is not None and not self._befehl(s):
                if self.spezial is None:
                    offen.append(s)
                    continue
                los()
                if not self._bewacht(lambda s=s: self.spezial.cursor_satz(s), s):
                    offen.append(s)
            else:
                los()
                vorher, pos = self.lage.text, self.pos
                if pos is None or not self._mit_grad(lambda s=s: self._korrigiert(s)):
                    self._bewacht(lambda s=s: self.satz(s), s)
                    if pos is not None and self.pos == pos:
                        self.pos = ndg.schieben(self._schub, ndc.mitnehmen(vorher, self._vor_grad, pos)) if self._schub \
                            else ndc.mitnehmen(vorher, self.lage.text, pos)
                elif self._schub:
                    self.pos = ndg.schieben(self._schub, self.pos)
        los()

    def _befehl(self, s):
        """Befehl (Ersetze, Streiche, Füge … an, Rückgängig …) oder ausdrücklich genannte andere Stelle („Hüftgelenk: …“, „Ergebnis: …“)?"""
        if nb.befehl(s) is not None or _FUEGE.match(nb._ohne_schluss(s)) or _geruest_befehl(s) or nb.ergebnis_kopf(s) \
                or stz.befehlssatz(s) or skor.korrektur(s):
            return True
        teile, (i, _c) = self.lage.teile(), _zeile_von(self.lage.text, self.pos)
        reg = cv.regionen(s.split(":", 1)[0]) if ":" in s[:60] else set()
        hier = next((t for t in teile if i < t.ende), None)
        return bool(reg and hier is not None and not reg & cv.regionen(hier.titel) and any(reg & cv.regionen(t.titel) for t in teile))

    def _korrigiert(self, s):
        """„Korrigiere hochgradig“, „Nein, links“ mit dem Cursor im gemeinten Satz."""
        r = None if nb.befehl(s) is not None else skor.korrektur(s)
        if not r:
            return False
        i, c = _zeile_von(self.lage.text, self.pos)
        z = self.lage.zeilen[i]
        a, e = next(((a, e) for a, e in _saetze(z, _punkt_vorn(z)) if a <= c <= e), (0, 0))
        neu = skor._versuch(z[a:e], r, False) if e else None
        if not neu or neu == z[a:e] or gesperrt(self.lage, i, a, e):
            return False
        l = self._neu()
        l.zeilen[i] = z[:a] + neu + z[e:]
        l.diktiert.append(neu)
        self.pos = _zeichen(l.zeilen, i, a + len(neu))
        self.meldungen.append(f"✓ Korrigiert: „{neu}“")
        self.unten.append(f"Korrigiert: „{neu}“")
        return True

    def am_cursor(self, text):
        """text genau an self.pos einsetzen; der Cursor steht danach dahinter."""
        self.saetze += 1
        i, c = _zeile_von(self.lage.text, self.pos)
        zu = gesperrt(self.lage, i, c, c)
        if zu and c >= len(self.lage.zeilen[i].rstrip()) and not ndc.bruchstueck(text, self._aussage, self.schatz) and not nds._KOPFZEILE.match(self.lage.zeilen[i]) \
                and not any(t.kopf == i for t in self.lage.teile()):
            l = self._neu()                          # hinter einer gesperrten Zeile: eigene Zeile darunter, die Werte bleiben unberührt
            l.zeilen.insert(i + 1, _satz_form(text))
            l.diktiert.append(l.zeilen[i + 1])
            self.pos = _zeichen(l.zeilen, i + 1, len(l.zeilen[i + 1]))
            self._eingefuegt(l.zeilen[i + 1])
            return None
        if zu:
            return self._pruef(f"„{text.rstrip('.')}“ nicht eingefügt – {zu}")
        l = self._neu()
        i, c, t = self._einsetzen(l, i, c, text)
        self.pos = _zeichen(l.zeilen, i, c)
        self._eingefuegt(t)
        return None

    def _eingefuegt(self, t, wo=""):
        kurz = t if len(t) <= 80 else t[:77] + "…"
        self.meldungen.append(f"✓ Eingefügt: „{kurz}“{wo}")
        self.unten.append(f"Eingefügt: „{kurz}“{wo}")

    def _einsetzen(self, l, i, c, text):
        """→ (Zeile, Zeichen dahinter, eingesetzter Text)"""
        if _ueber(l.zeilen[i]) and not ng._ist_titel(l.zeilen[i]):     # Cursor auf „Befund“/„Ergebnis“: Anfang des Abschnitts
            j = next((x for x in range(i + 1, len(l.zeilen)) if l.zeilen[x].strip()), None)
            if j is None or _ueber(l.zeilen[j]):
                l.zeilen.insert(i + 1, "")
                j = i + 1
            i, c = j, 0
        z, teile = l.zeilen[i], l.teile()
        kopf, label = any(t.kopf == i for t in teile), any(t.label == i for t in teile)
        ab = len(z) - len(z.lstrip("# ")) if kopf else _punkt_vorn(z, label)
        strich = None if kopf or label else re.match(r"\s*[-–•]\s+", z)
        ab = strich.end() if strich else ab
        sz = _saetze(z, ab)
        alt = next((z[a:e] for a, e in sz if a <= c <= e), "")
        neu, n, t = ndc.einsetzen(z, c, text, ab, sz, self._aussage, self.schatz, titel=kopf)
        if z.strip():
            l.zeilen[i] = neu
        else:                                        # eigene Zeile: Absätze und Überschriften rücken nicht zusammen
            vor, nach = l.zeilen[i - 1] if i else "", l.zeilen[i + 1] if i + 1 < len(l.zeilen) else ""
            nr = _NR.match(vor)
            if nr and any(i - 1 in x.punkte for x in teile):       # neue Zeile unter „1. … 2. …“: nächste Nummer
                v = f"{nr.group(1)}{int(nr.group(2)) + 1}{nr.group(3)}{nr.group(4)}"
                neu, n = v + neu, n + len(v)
            oben = [""] if vor.strip() and nach.strip() and not _ueber(vor) and not _ueber(nach) else []
            l.zeilen[i:i + 1] = oben + [neu] + ([""] if nach.strip() and not _ueber(vor) else [])
            i += len(oben)
        l.diktiert.append(t)
        k = next((k for k, x in enumerate(l.teile()) if i in x.befund + x.punkte + x.rest), None)
        if k is not None:
            z, ab = l.zeilen[i], _punkt_vorn(l.zeilen[i], any(x.label == i for x in l.teile()))
            self._reibung(l, k, next((z[a:e] for a, e in _saetze(z, ab) if a < n <= e), t), alt)
        return i, n, t

    def _reibung(self, l, k, neu, alt):
        """Was neu im Befund widerspricht, bleibt stehen (nur die eine Stelle ändert sich) – der Hinweis steht darunter."""
        p = l.kopie()
        p.rot = []
        _folgen(p, k, [neu], [alt] if alt else [], self.h.vorlage)
        for i in l.teile()[k].befund:
            for a, e in _saetze(l.zeilen[i], _punkt_vorn(l.zeilen[i])):
                s = l.zeilen[i][a:e]
                if s != neu and (s not in p.text or any(f"„{s}“ passt nicht mehr" in r for r in p.rot)):
                    l.reibung.append((s, neu))

    def reibung_hinweise(self):
        t = self.lage.text
        return list(dict.fromkeys(f"„{s}“ passt nicht mehr zu „{n}“ – bitte prüfen" for s, n in self.lage.reibung if s in t and n in t))

    def fuege(self, m):
        """„Füge nach Gonarthrose medial an“, „Füge medial bei Gonarthrose an“, „Füge bei Punkt 1 medial an“, „Füge medial an“ (am
        Cursor). → erledigt?"""
        x = (m.group("x") or m.group("y")).strip(" ,:„“\"")
        p = re.match(_BEI + r"\s+punkt\s+(?P<n>\d{1,2})\s*[,:]?\s+(?P<t>\S.*)$", x, re.I) \
            or re.match(r"(?P<t>\S.*?)\s+" + _BEI + r"\s+punkt\s+(?P<n>\d{1,2})$", x, re.I)
        if p:
            o, grund = self._punkt_ort(int(p.group("n")))
            wo = f"Punkt {p.group('n')}"
            if o is None:
                self._pruef(f"„{p.group('t')}“ bei {wo}: {grund} – nichts geändert")
            else:
                self._fuege_bei([o], p.group("t"), wo)
            return True
        v = re.match(_BEI + r"\s+(?P<r>\S.*)$", x, re.I)
        w = v.group("r").split() if v else []
        kand = [(" ".join(w[:n]), " ".join(w[n:])) for n in range(len(w) - 1, 0, -1)]
        h = re.match(r"(?P<t>\S.*?)\s+" + _BEI + r"\s+(?P<y>\S.*)$", x, re.I)
        kand += [(h.group("y"), h.group("t"))] if h else []
        for y, t in kand:
            y = _ARTIKEL.sub("", y).strip(" ,:")
            orte = [o for o in finden(self.lage.zeilen, self.lage.teile(), y) if o.art != "t"]
            orte = frei(self.lage, orte)[0] or orte
            if self.aktuell is not None and len(orte) > 1:
                orte = [o for o in orte if o.teil == self.aktuell] or orte
            if not orte:
                continue
            wo, grund = eindeutig(self.lage.zeilen, orte, y)
            if wo:
                self._fuege_bei(wo, t, f"„{y}“")
            else:
                self._pruef(f"„{t}“ bei „{y}“: {grund} – nichts geändert")
            return True
        if m.group("v") and kand:
            self._pruef(f"„{x}“: Stelle nicht gefunden – nichts geändert")
            return True
        if self.pos is not None and not kand:
            self.am_cursor(x)
            return True
        return False

    def _fuege_bei(self, orte, t, wo):
        orte, zu = frei(self.lage, orte)
        if zu:
            return self._pruef(f"„{t}“ nicht eingefügt – {zu}")
        l, pos, x = self._neu(), None, t
        for o in sorted(orte, key=lambda q: (-q.zeile, -q.a)):
            i, c, x = self._einsetzen(l, o.zeile, o.e, t)
            pos = (i, c)
        if self.pos is not None:
            self.pos = _zeichen(l.zeilen, *pos)
        self._eingefuegt(x, f" bei {wo}")
        return None

    def ohne_ziel(self, s):
        """Einzelnes Wort bzw. Wortrest ohne eigenen Inhalt („medial“, „medial betont“) – wohin, weiß nur der Cursor."""
        t = nb._ohne_schluss(s)
        if ng._nur_region(s) or self._aussage(t) or _ist_normal_ergebnis(t):
            return False
        return stz.fragment(s) or ndc.bruchstueck(t, self._aussage, self.schatz)

    # ── neuer Satz ──
    def ziel_teil(self, s):
        """Zu welcher Untersuchung gehört der Satz? → (Nr, "") oder (None, Grund) – nie raten."""
        z = self.spezial.ziel(s, self.aktuell) if self.spezial is not None else None
        if z is not None:
            return z
        teile = self.lage.teile()
        kopf = s.split(":", 1)[0] if ":" in s[:60] else cv.kopf(s)
        reg, seite = cv.regionen(kopf), nb._seiten_wort(s)
        if len(teile) == 1:
            t = teile[0]
            ts = nb._seiten_wort(t.titel)
            if len(seite) == 1 and len(ts) == 1 and seite != ts and cv.regionen(t.titel) & cv.PAARIG:
                return None, f"andere Seite als „{t.titel}“"
            if reg and cv.regionen(t.titel) and not reg & cv.regionen(t.titel) and (":" in s[:60] or ng._nur_region(s)):
                return None, f"gehört nicht zu „{t.titel}“"
            return 0, ""
        for quelle in (reg, cv.inhalt_regionen(s)[0]):
            k = [i for i, t in enumerate(teile) if cv.regionen(t.titel) & quelle]
            if len(k) > 1 and len(seite) == 1:
                k = [i for i in k if nb._seiten_wort(teile[i].titel) == seite] or k
            if len(k) > 1 and cv.modalitaet_text(kopf):
                k = [i for i in k if cv.modalitaet_text(teile[i].titel) == cv.modalitaet_text(kopf)] or k
            if len(k) > 1 and self.aktuell in k:
                k = [self.aktuell]
            if len(k) == 1:
                ts = nb._seiten_wort(teile[k[0]].titel)
                if len(seite) == 1 and len(ts) == 1 and seite != ts and cv.regionen(teile[k[0]].titel) & cv.PAARIG:
                    return None, f"andere Seite als „{teile[k[0]].titel}“"
                return k[0], ""
            if len(k) > 1:
                return None, "passt zu mehreren Untersuchungen – bitte die Untersuchung dazusagen"
            if quelle is reg and reg:
                return None, "passt zu keiner Untersuchung dieses Befunds"
        if self.aktuell is not None:
            return self.aktuell, ""
        return None, "Untersuchung nicht erkennbar – bitte dazusagen"

    def neuer_satz(self, s):
        self.saetze += 1
        m = _FUEGE.match(nb._ohne_schluss(s))
        if m and self.fuege(m):
            return None
        if m:
            s = _satz_form(m.group("x") or m.group("y"))
        elif skor.korrektur(s) or stz.befehlssatz(s):
            return self._pruef(f"„{s.rstrip('.')}“ nicht eindeutig – bitte „Ersetze … durch …“ sagen")
        if self.ohne_ziel(s):
            self.nicht.append({"text": s, "grund": OHNE_ZIEL, "inhalt": ""})
            self.meldungen.append(f"⚠ „{nb._ohne_schluss(s)}“ nicht eingefügt: {OHNE_ZIEL}")
            return None
        m = re.match(r"^(.+?)\s+(?:statt|anstatt)\s+(.+)$", nb._ohne_schluss(s), re.I)
        if m and finden(self.lage.zeilen, self.lage.teile(), m.group(2)):
            return self._pruef(f"„{s.rstrip('.')}“ nicht eindeutig – bitte „Ersetze … durch …“ sagen")
        k, grund = self.ziel_teil(s)
        if k is None:
            return self._pruef(f"„{s.rstrip('.')}“ nicht eingefügt: {grund}")
        if ng._nur_region(s):                        # „Kniegelenk rechts.“ = nur Ansage
            self.aktuell = k
            self._neu()
            return None
        if _geruest_befehl(s):
            return self._pruef(f"„{s.rstrip('.')}“ {_GEHT_NICHT}")          # „Rest unauffällig“, „… nicht durchgeführt“
        if cv.regionen(cv.kopf(s)):
            self.aktuell = k
        teile = self.lage.teile()
        titel = teile[k].titel
        nur_e = nb.ergebnis_kopf(s)
        b, e = ([], [_satz_form(nur_e)]) if nur_e else self.h.zerlegen(titel, s)
        da = {nb._norm_satz(self.lage.zeilen[i][a:x]) for i in teile[k].befund for a, x in _saetze(self.lage.zeilen[i], 0)}
        b = [x for x in b if nb._norm_satz(x) not in da]
        for x in e or b:                             # dieselbe Diagnose steht anders da: gar nichts einfügen
            p = _steht_anders(self.lage, k, x)
            if p:
                return self._pruef(f"„{s.rstrip('.')}“ nicht eingefügt – im Befund steht „{p}“. Zum Ändern „Ersetze … durch …“ sagen")
        l = self._neu()
        for x in e:
            _punkt_dazu(l, k, x)
        stelle = _folgen(l, k, b + e, [], self.h.vorlage) if b or e else None
        _befund_dazu(l, k, b, stelle)
        self.meldungen.append("✓ Eingefügt" if l.zeilen != self.stapel[-2].zeilen else "Steht schon im Befund")
        return None


# ───────────────────────────── Rechnen (ein Weg für EXE und Übung) ─────────────────────────────
def _neu_rest(s):
    """„Befund neu“ → (ja, Rest des Satzes)."""
    m = _NEU.match(nb._ohne_schluss(s))
    return bool(m), (m.group("rest") or "") if m else ""


def _modul():
    import sys  # noqa: PLC0415 – dieses Modul selbst, unter welchem Namen es auch geladen ist
    return sys.modules[__name__]


def _schritte(ereignisse):
    """Ereignisse einzeln je Satz (Reihenfolge, Ton und Markierung bleiben): [(Ereignis, Satz | None)]."""
    for nr, ev in enumerate(ereignisse or []):
        art = str((ev or {}).get("art") or "diktat")
        if art == "cursor" and any(_neu_rest(s)[0] for s in _diktat_saetze(ev.get("text"))):     # „Befund neu“ gilt auch mit Cursor im Text
            ev = dict(ev, art="diktat")
        elif art != "diktat":
            yield ev, None
            continue
        ev = dict(ev, _von=nr)
        for s in _diktat_saetze(ev.get("text")):
            yield ev, s


def _teile_ereignisse(ereignisse):
    """→ (Ereignisse vor „Befund neu“, Ereignisse danach | None). „Rückgängig“ direkt nach „Befund neu“ hebt es auf."""
    vorher, danach = [], None
    for ev, s in _schritte(ereignisse):
        if ev.get("art") == "nd_neu":                # von Hand weitergeschrieben, nachdem „Befund neu“ galt
            danach = []
            continue
        neu, rest = _neu_rest(s) if s is not None else (False, "")
        if neu:
            danach = [] if danach is None else danach
            if rest:
                danach.append({"art": "diktat", "text": _satz_form(rest)})
            continue
        b = nb.befehl(s) if s is not None else None
        if danach is not None and b is not None and b.art == "rueckgaengig":
            if danach:
                danach.pop()
            else:
                danach = None
            continue
        teil = dict(ev, text=s) if s is not None else dict(ev)
        (vorher if danach is None else danach).append(teil)
    return vorher, danach


def _mit_rot(text, rot):
    return text + ("\n\n" + "\n".join(rot) if rot else "")


def _hinweis(b):
    d = nbf.datum_text(b.get("datum"))
    h = [HINWEIS.format(vom=f" vom {d}" if d else "")]
    return [HINWEIS_VIDIERT.format(stand=b.get("stand_text") or "vidiert")] + h if b.get("gesperrt") else h


def _auf_bestand(ev, s, nd, offen_text):
    """Teilweise befundet: gehört dieser Schritt zum bestehenden Befund? (Sonst zur offenen Untersuchung, wie bisher.)"""
    l = nd.lage
    offen_z = offen_text.split("\n")
    offen_t = lesen(offen_z)
    if ev.get("art") == "ersetzen":
        return str(ev.get("alt") or "") in l.text and str(ev.get("alt") or "") not in offen_text
    if s is None:
        return ev.get("art") == "pruef_weg" and nb._pz_norm(ev.get("zeile")) in [nb._pz_norm(r) for r in l.rot]
    b = nb.befehl(s)
    if b is None and nd.spezial is not None and not any(nds.ist_dexa_titel(t.titel) or nds.ist_brust_titel(t.titel) for t in offen_t) \
            and not any(cv.regionen(t.titel) & cv.regionen(s.split(":", 1)[0] if ":" in s[:60] else cv.kopf(s)) for t in offen_t) \
            and (nds._DEXA_SICHER.search(s) and nd.spezial.dexa_teile(l.teile()) or nds.bre._BRUST_WORT.search(s) and nd.spezial.brust_teile(l.teile())):
        return True
    if b is None:
        reg = cv.regionen(s.split(":", 1)[0] if ":" in s[:60] else cv.kopf(s))
        da = [t for t in l.teile() if cv.regionen(t.titel) & reg]
        return bool(da) and not any(cv.regionen(t.titel) & reg for t in offen_t)
    if b.art in ("ersetzen", "statt"):
        alt, _n = nd.teilen(s, b)
        return bool(finden(l.zeilen, l.teile(), _ARTIKEL.sub("", alt))) and not finden(offen_z, offen_t, _ARTIKEL.sub("", alt))
    if b.art in ("streiche_text", "streiche_wort"):
        w = _ARTIKEL.sub("", b.alt or b.wort)
        return bool(finden(l.zeilen, l.teile(), w)) and not finden(offen_z, offen_t, w)
    if b.art == "pruef_weg":
        return bool(l.rot)
    if b.art in ("punkt_streichen", "punkt_korrigieren") and b.wort != "senf":
        return not any(len(t.punkte) >= min(b.nummern) for t in offen_t)
    return False


def rendern(bestand, ereignisse, templates, basis="", kuerzel="", offen=None, neu=None, vorbereiten=None, **kw):
    """bestand = aus_bruecke(…); ereignisse wie nur_befund; basis = von Hand geändertes Feld (dann ist es der Text).
    neu = {intern, cas, ibl_saetze, leistungen}: Gerüst aus ALLEN Leistungen (für „Befund neu“ und als Hilfsgerüst).
    offen = {intern, cas, ibl_saetze, leistungen} der noch nicht befundeten Untersuchungen oder None.
    vorbereiten(ereignisse) = Vorarbeit des Übungsdienstes (bestätigte Texte), nur fürs Gerüst. kw → nur_befund.fall_rendern."""
    # Der Arzt gilt für den ganzen Lauf, nicht erst im Gerüst: in der Ordi (ohne Übungs-Anmeldung) waren sonst alle Schalter je
    # Kürzel aus, „Patellahochstand rechts.“ galt als Ansage und verschwand ohne Meldung (Abnahme am echten Brief 02.01.2027).
    marke = nb._LAUF_KUERZEL.set(kuerzel or None)
    try:
        return _rendern(bestand, ereignisse, templates, basis, kuerzel, offen, neu, vorbereiten, **kw)
    finally:
        nb._LAUF_KUERZEL.reset(marke)


def _rendern(bestand, ereignisse, templates, basis, kuerzel, offen, neu, vorbereiten, **kw):
    vb = vorbereiten or (lambda ev: ev)
    neu = dict(neu or {})
    alle_ev = list(ereignisse or [])
    hand = bool((basis or "").strip())
    vorher, danach = _teile_ereignisse(alle_ev)
    if danach is not None and bestand.get("mamma_dexa") and nds.ist_dexa_text(lesen, bestand):
        return _neu_mit_dexa(bestand, danach, templates, kuerzel, neu, vb, kw)
    if danach is not None:                           # „Befund neu“: wie beim ersten Diktat, der alte Text bleibt gemerkt
        war_hand = hand and any((e or {}).get("art") == "nd_neu" for e in alle_ev)
        st = nb.fall_rendern(neu.get("intern") or "", vb(_je_abschnitt(danach)), templates, neu.get("cas"), neu.get("ibl_saetze") or (),
                             basis=basis if war_hand else "", leistungen=neu.get("leistungen"), kuerzel=kuerzel, **kw)
        st.hinweise = ["Befund neu – der bisherige Befund wird erst mit EOL ersetzt („Rückgängig“ holt ihn zurück)"] + [
            h for h in st.hinweise if h not in nbf_texte(neu.get("cas"))]
        if bestand.get("gesperrt"):
            st.hinweise.insert(0, _hinweis(bestand)[0])
        st.nachdiktat = _info(bestand, neu=True)
        return _zweitbefund_bleibt(st, bestand) if bestand.get("mamma_dexa") else st
    halt = [z for z in (basis or "").split("\n") if z.strip().startswith("⚠")]
    text = norm(nb.ohne_pruefzeilen(basis)) if hand and not any((e or {}).get("art") == "nd_neu" for e in alle_ev) else bestand["text"]
    nd = Nachdiktat(dict(bestand, text=text), Helfer(templates, neu, kuerzel, vb))
    nd.lage.rot = [z.strip() for z in halt]
    nd.ausgang = bestand["text"]
    ohne = {k: v for k, v in kw.items() if k in ("ziel_start",)}
    if offen and not hand:
        return _mit_offenen(bestand, nd, alle_ev, vorher, templates, kuerzel, offen, vb, kw)
    an_cursor = nb._nachsatz_ort(kuerzel)
    for ev in _je_abschnitt(vorher):
        nd.ereignis(ev if an_cursor or ev.get("art") != "cursor" else dict(ev, art="diktat"))
    l = nd.lage
    st = nb.Stand(ziel=ohne.get("ziel_start") if ohne.get("ziel_start") in nb.ZIELE else None)
    _fuellen(st, nd, _hinweis(bestand))
    st.text = st.intern = _mit_rot(l.text, l.rot)
    _marken(st, l)
    st.nachdiktat = _info(bestand, **({"grad": True} if nd.grad else {}))
    if an_cursor:
        st.cursor = {"an": True, **({"pos": nd.pos} if nd.pos is not None else {})}
    return st


def nbf_texte(cas):
    st = nbf.stand_von(cas)
    return st.hinweise() if st is not None else []


def _je_abschnitt(schritte):
    """Sätze desselben Diktat-Abschnitts wieder zusammen (die zuletzt genannte Untersuchung gilt nur innerhalb)."""
    out = []
    for ev in schritte:
        k = ev.get("_von")
        if out and k is not None and out[-1].get("_von") == k and ev.get("art", "diktat") == "diktat" == out[-1].get("art", "diktat"):
            out[-1]["text"] += " " + ev["text"]
        else:
            out.append(dict(ev))
    return [{k: v for k, v in ev.items() if k != "_von"} for ev in out]


def _extra(nd):
    return nd.spezial.hinweise(nd.lage) if nd.spezial is not None else []


def _zweitbefund_bleibt(st, bestand):
    """„Befund neu“ bei der Brust: Zweitbefund und Befunderzeilen des alten Briefs bleiben wörtlich am Schluss stehen."""
    zeilen = bestand["text"].split("\n")
    zu = [zeilen[i] for t in lesen(zeilen) if nds.ist_brust_titel(t.titel) for i in sorted(nds.zweit_zeilen(zeilen, t))]
    if zu and "\n".join(zu) not in st.text:
        st.text = st.text.rstrip("\n") + "\n\n" + "\n".join(zu)
        st.intern = (st.intern or "").rstrip("\n") + "\n\n" + "\n".join(zu)
    return st


def _neu_mit_dexa(bestand, danach, templates, kuerzel, neu, vb, kw):
    """„Befund neu“ mit Knochendichte: dort wird nur der Text geleert, Messwerte bleiben; andere Untersuchungen wie beim ersten Diktat."""
    def teilen(text):
        """→ (übriger Text, DEXA-Text, DEXA steht vorne)"""
        z = text.split("\n")
        ts = lesen(z)
        dx = [t for t in ts if nds.ist_dexa_titel(t.titel) or not t.titel and bestand.get("nur_dexa")]
        if not dx:
            return text, "", False
        letzter = dx[0]
        for t in ts[ts.index(dx[0]) + 1:]:             # Körperzusammensetzung und Knochendichte hintereinander
            if t not in dx:
                break
            letzter = t
        a, e = max(dx[0].kopf, 0), letzter.ende
        return norm("\n".join(x for x in z[:a] + z[e:] if not nds.cas_zeile(x))), norm("\n".join(z[a:e])), a == 0 and len(ts) > 1

    def leeren(text):
        l = Lage(text)
        l.nur_dexa = bool(bestand.get("nur_dexa"))
        for t in l.teile():
            if t.label in t.punkte and not gesperrt(l, t.label, 0, len(l.zeilen[t.label])):      # „Ergebnis: Osteopenie.“ in einer Zeile
                l.zeilen[t.label] = l.zeilen[t.label][:_punkt_vorn(l.zeilen[t.label], True)].rstrip()
        weg = {i for t in l.teile() for i in t.befund + t.punkte + t.rest if i != t.label and not gesperrt(l, i, 0, len(l.zeilen[i]))}
        l.zeilen = [z for i, z in enumerate(l.zeilen) if i not in weg]
        return norm(l.text)
    andere, fest, vorn = teilen(bestand["text"])
    nd = Nachdiktat(dict(bestand, text=leeren(fest)), Helfer(templates, neu, kuerzel, vb))
    if not andere.strip():
        st = nb.Stand(ziel=kw.get("ziel_start") if kw.get("ziel_start") in nb.ZIELE else None)
        for ev in _je_abschnitt(danach):
            nd.ereignis(ev)
        st.text = st.intern = _mit_rot(nd.lage.text, nd.lage.rot)
        _fuellen(st, nd, [])
        _marken(st, nd.lage)
        pos = nd.pos
    else:
        mit, rest, letzte, pos, von = [], [], None, None, None
        cas = [] if vorn else [z.strip() for z in bestand["text"].split("\n") if nds.cas_zeile(z)][:1]
        trenn = "\n" + cas[0] + "\n\n\n" if cas else "\n\n\n"      # Zeile von CAS bleibt vor der Knochendichte stehen
        for ev in danach:                            # jeden Satz der Knochendichte oder den anderen Untersuchungen zuordnen
            art, s = ev.get("art", "diktat"), str(ev.get("text") or "")
            if art == "cursor":
                g = str(ev.get("gesehen") or "")
                ga, gd_, gv = teilen(g)
                a = g.find(gd_) if gd_ else -1
                p = int(ev.get("pos") or 0)
                if a >= 0 and a <= p <= a + len(gd_):
                    mit.append(dict(ev, gesehen=gd_, pos=p - a))
                    letzte = "d"
                    continue
                rest.append(dict(ev, gesehen=ga, pos=max(0, min(len(ga), p - (len(g) - len(ga) if gv else 0)))))
                letzte = "r"
                continue
            if art == "ersetzen":
                d = str(ev.get("alt") or "") in nd.lage.text and str(ev.get("alt") or "") not in andere
            else:
                b = nb.befehl(s)
                if b is not None and b.art in ("ersetzen", "statt", "streiche_text", "streiche_wort"):
                    w = _ARTIKEL.sub("", b.alt or b.wort or b.roh)
                    x = Lage("\n".join([nd.lage.text] + [str(e.get("text") or "") for e in mit]))
                    d = bool(finden(x.zeilen, x.teile(), w))
                elif b is not None:
                    d = letzte == "d" and b.art not in ("notiz", "zur_korrektur", "direkt_vidieren", "fertig")
                elif letzte == "d" and von is not None and ev.get("_von") == von and not nds.ort_genannt(s) and not nb._diagnosen(s):
                    d = True                         # „Knochendichte: Osteopenie. Kontrolle in 1 Jahr.“ in einem Zug
                else:
                    d = bool(nds._DEXA_SICHER.search(s) or nds._DEXA_VIELL.search(s) and not cv.regionen(s.split(":", 1)[0] if ":" in s[:60] else cv.kopf(s))
                             or letzte == "d" and not cv.regionen(s.split(":", 1)[0] if ":" in s[:60] else cv.kopf(s)) and nds._ERG_VORN.match(s))
            (mit if d else rest).append(ev)
            letzte, von = "d" if d else "r", ev.get("_von")
        for ev in _je_abschnitt(mit):
            nd.ereignis(ev)
        st = nb.fall_rendern(neu.get("intern") or "", vb(_je_abschnitt(rest)), templates, neu.get("cas"), neu.get("ibl_saetze") or (),
                             leistungen=neu.get("leistungen"), kuerzel=kuerzel, **kw)
        dtext = _mit_rot(nd.lage.text, nd.lage.rot)
        ab = len(dtext) + len(trenn) if vorn else 0
        for x in ("diktiert", "grau", "gekoppelt", "rot", "standard"):
            setattr(st, x, [[a + ab, e + ab] for a, e in getattr(st, x) or []])
        p = (st.cursor or {}).get("pos")
        pos = nd.pos + (0 if vorn else len(st.text) + len(trenn)) if letzte == "d" and nd.pos is not None else p + ab if p is not None else None
        st.text = dtext + trenn + st.text if vorn else st.text + trenn + dtext
        st.intern = st.text
        _marken(st, nd.lage)
        st.hinweise = [h for h in st.hinweise if h not in nbf_texte(neu.get("cas"))] + nd.unten + _extra(nd)
        st.nicht = list(st.nicht or []) + nd.nicht
        st.meldungen = list(st.meldungen) + list(nd.meldungen)
        st.saetze += nd.saetze
        st.befehle += nd.befehle
    st.hinweise = ["Befund neu – Messwerte der Knochendichte bleiben, der übrige Text wird erst mit EOL ersetzt („Rückgängig“ holt ihn zurück)"] + st.hinweise
    if bestand.get("gesperrt"):
        st.hinweise.insert(0, _hinweis(bestand)[0])
    # neu=False: Zeichen und Nummern der Messwerte ändert danach kein Automatismus; art_neu → EOL meldet „neu“
    st.nachdiktat = _info(bestand, art_neu=True)
    if nb._nachsatz_ort(kuerzel):
        st.cursor = {"an": True, **({"pos": pos} if pos is not None else {})}
    return st


def _fuellen(st, nd, hinweise):
    st.hinweise = list(hinweise) + nd.unten + nd.reibung_hinweise() + nd.grad_hinweise() + _extra(nd)
    st.nicht = list(nd.nicht)
    st.meldungen, st.notizen = list(nd.meldungen), list(nd.lage.notizen)
    st.ziel, st.fertig = nd.lage.ziel or st.ziel, nd.fertig
    st.saetze, st.befehle = nd.saetze, nd.befehle


def _marken(st, l, ab=0):
    st.diktiert = nb._bereiche(st.text, [x for x in l.diktiert if x]) + list(st.diktiert or [])
    st.gekoppelt = nb._bereiche(st.text, l.folge) + list(st.gekoppelt or [])
    st.rot = nb._bereiche(st.text, l.rot) + list(st.rot or [])


def _info(b, neu=False, **mehr):
    return {"aktiv": True, "neu": neu, "gesperrt": bool(b.get("gesperrt")), "pruefsumme": b.get("pruefsumme"),
            "quelle": b.get("quelle"), "alt": b["text"],
            **({"mamma_dexa": True, "nur_dexa": bool(b.get("nur_dexa"))} if b.get("mamma_dexa") else {}), **mehr}


def _mit_offenen(bestand, nd, alle_ev, vorher, templates, kuerzel, offen, vb, kw):
    """Eine Untersuchung fehlt noch: bestehender Befund oben (wörtlich), ihr Gerüst darunter (Weg wie bisher)."""
    def rechnen(ev):
        return nb.fall_rendern(offen.get("intern") or "", vb(_je_abschnitt(ev)), templates, offen.get("cas"), offen.get("ibl_saetze") or (),
                               leistungen=offen.get("leistungen"), kuerzel=kuerzel, **kw)
    an_cursor, pos_offen = nb._nachsatz_ort(kuerzel), False
    offen_ev, spur = [], []                          # spur: Reihenfolge der Schritte („b“ = bestehend, „o“ = offen)
    st = rechnen([])
    leer = st.text
    for ev in vorher:
        pos_offen = False
        if ev.get("art") == "cursor":                # Cursor im bestehenden Teil → dort; im Gerüst darunter → Weg des Erstdiktats
            gesehen = str(ev.get("gesehen") or "")
            p = ndc.stelle(gesehen, ev.get("pos"), nd.lage.text) if an_cursor else None
            b = nb.befehl(nb._punktsatz(ev.get("text")))
            if p is not None and b is None:
                nd.ereignis(ev)
                spur.append("b")
                continue
            da = rechnen(offen_ev).text if offen_ev else leer
            if b is None and an_cursor and offen_ev and gesehen.endswith(da):
                offen_ev.append(dict(ev, gesehen=da, pos=max(0, int(ev.get("pos") or 0) - len(gesehen) + len(da))))
                spur.append("o")
                pos_offen = True
                continue
            ev = {**{k: v for k, v in ev.items() if k not in ("pos", "gesehen")}, "art": "diktat"}
        s = ev.get("text") if ev.get("art", "diktat") == "diktat" else None
        b = nb.befehl(s) if s else None
        if b is not None and b.art == "rueckgaengig" and "b" in spur:
            if spur.pop() == "b":
                nd.rueckgaengig()
            else:
                offen_ev.pop()
            continue
        if _auf_bestand(ev, s, nd, rechnen(offen_ev).text if offen_ev else leer):
            nd.ereignis(ev)
            spur.append("b")
        else:
            offen_ev.append(ev)
            spur.append("o")
    if "b" not in spur:                              # nur die offene Untersuchung diktiert: Rechnung genau wie bisher
        offen_ev = alle_ev
    st = rechnen(offen_ev)
    l = nd.lage
    kopf = _mit_rot(l.text, l.rot) + "\n\n\n"
    offen_text = st.text
    for x in ("diktiert", "grau", "gekoppelt", "rot", "standard"):
        setattr(st, x, [[a + len(kopf), e + len(kopf)] for a, e in getattr(st, x) or []])
    st.text = kopf + offen_text
    st.hinweise = _hinweis(bestand) + list(st.hinweise) + nd.unten + nd.reibung_hinweise() + nd.grad_hinweise() + _extra(nd)
    st.nicht = list(st.nicht or []) + nd.nicht
    p = (st.cursor or {}).get("pos") if pos_offen else None
    p = nd.pos if p is None else p + len(kopf)
    st.cursor = {"an": True, **({"pos": p} if p is not None else {})} if an_cursor else {}
    st.meldungen = list(st.meldungen) + list(nd.meldungen)
    st.befehle += nd.befehle
    st.saetze += nd.saetze
    _marken(st, l)
    st.nachdiktat = _info(bestand, **({"grad": True} if nd.grad else {}), offen=offen_text, offen_leer=offen_text == leer,
                          offen_titel=[t["titel"] for t in ng._abschnitte(offen_text) if t["titel"]])
    return st


# ───────────────────────────── EOL ─────────────────────────────
def eol(info, feld):
    """Was schickt EOL? info = Stand.nachdiktat, feld = sichtbares Befundfeld. → {aktion, text, korrektur, hinweis}:
    nichts (unverändert) | gesperrt | nachbefund (nur der Text der offenen Untersuchung, Block „nachbefund“ wie bisher) |
    korrektur ({pruefsumme, quelle, art})."""
    alt, text, hinweis = norm(info["alt"]), norm(nb.ohne_pruefzeilen(feld)), ""
    offen = norm(nb.ohne_pruefzeilen(info.get("offen") or ""))
    g = nds.eol_gesperrt(Lage, lesen, info, text) if info.get("mamma_dexa") and text and text != alt else ""
    if g:
        return {"aktion": "gesperrt", "text": text, "hinweis": g}
    if text == alt or not text:
        return {"aktion": "nichts", "text": text, "hinweis": "Nichts geändert – der Befund bleibt, wie er ist"}
    if offen and not info.get("neu"):
        if text.startswith(alt + "\n"):              # bestehender Teil unberührt → nur der Nachtrag
            return {"aktion": "nachbefund", "text": text[len(alt):].strip("\n"), "hinweis": ""}
        if info.get("offen_leer") and text.endswith("\n" + offen):
            text = norm(text[:-len(offen)])
            hinweis = HINWEIS_OFFEN.format(titel=", ".join(info.get("offen_titel") or []) or "Offene Untersuchung")
            if text == alt:
                return {"aktion": "nichts", "text": text, "hinweis": "Nichts geändert – der Befund bleibt, wie er ist"}
    if info.get("gesperrt"):
        return {"aktion": "gesperrt", "text": text, "hinweis": "Befund ist bereits vidiert bzw. gedruckt – nichts abgelegt, "
                                                              "der Text bleibt stehen"}
    return {"aktion": "korrektur", "text": text, "hinweis": hinweis,
            "korrektur": {"pruefsumme": info.get("pruefsumme"), "quelle": info.get("quelle") or "cas",
                          "art": "neu" if info.get("neu") or info.get("art_neu") else "aenderung"}}
