"""Nervensonographie: Diagnose aus der Beschreibung (kaiscribe-nerven-diagnose-n1, Georg Riegler 28.12.2026 14:01).

Georg mischt beim Nerv Beschreibung und Ergebnis. Dieses Modul sortiert als Schlussregel je Nerv-Abschnitt:
  Einengung/Kompression am Karpaltunnel (N. medianus) → „<Grad> Karpaltunnelsyndrom <Seite>.“
  … im Sulcus / an der Osborne-Faszie (N. ulnaris)    → „<Grad> Sulcus-nervi-ulnaris-Syndrom <Seite>.“
  … in der Loge de Guyon (N. ulnaris)                 → „<Grad> Loge-de-Guyon-Syndrom <Seite>.“
- Verdickung (mm²) steht im Befund an derselben Stelle wie die Einengung; allein ergibt sie keine Diagnose.
- Grad und Seite nur aus dem Diktat. Diktierte Diagnose geht vor und steht genau einmal, im Ergebnis.
- Verneinung, Verdacht, fraglich, Zustand nach Operation: nichts abgeleitet, das Diktierte bleibt.
- „Der Nerv“ gehört zum Nerv des Abschnitts; passt der Ort nicht dazu, wird nichts abgeleitet (Prüfhinweis neben dem Befund).
- Thenarast nicht erwähnt → Normalsatz weg; erwähnt → wie diktiert.
Bestätigte Texte der Wortlautliste (befund_texte.QUELLE) gehen den Texten hier vor. In der Ordi geschieht nichts; kp (Übung, ohne QUELLE) bekommt die Sortierung mit den Texten hier.
Tests: tests/offline/test_nerv_diagnose.py, Soll-Fälle ND-*."""
from __future__ import annotations

import re

import befund_texte as bt
import nerv_aussagen as na
import nervensono as ns

_K = re.I
_KOMPR = re.compile(r"eingeengt\w*|einengung\w*|einengend\w*|(?<![a-zäöüß])(?:druck)?kompression(?:ssyndrom\w*)?(?![a-zäöüß])|komprimier\w*|einklemmung\w*|"
                    r"eingeklemmt\w*|druckläsion\w*|eingeschnürt\w*|einschnürung\w*|engpass\w*|(?<!band)(?<!band-)(?<!band )stenose\w*", _K)
_VERDICK = ns.Muster(r"verdick\w*|auftreib\w*|aufgetrieben\w*|geschwollen\w*|schwellung\w*|kaliberver\w*|"
                     r"(?:querschnitt\w*|\bCSA\b)[^.;]*?\d+(?:,\d+)?\s*(?:mm|quadratmillimeter)", r"verbreiter\w*")
_FLACH = re.compile(r"abflachung\w*|abgeflacht\w*", _K)
_MASS = re.compile(r"\d+(?:,\d+)?\s*(?:mm²|mm2|quadratmillimeter)", _K)
_ORT = {"karpal": re.compile(r"[kc]arpal\s?-?(?:kanal|tunnel)\w*|(?:ligament\w*|lig\.)\s*carpi|retinaculum\s+(?:mm\.\s*)?flexorum", _K),
        "osborne": re.compile(r"osborne?\b", _K),
        "sulcus": re.compile(r"sul[ck]us(?!\s+(?:nervi\s+|n\.\s*)?(?:radialis|bicip|calc|tali|malleol|intertub))|[kc]ubital\s?-?tunnel", _K),
        "guyon": re.compile(r"guyon", _K)}
_NERV_ZU = {"karpal": "medianus", "sulcus": "ulnaris", "osborne": "ulnaris", "guyon": "ulnaris"}
_DIAG = {"karpal": re.compile(r"[kc]arpal\s?-?tunnel[\s-]*syndrom\w*|\b[CK]TS\b", _K),
         "sulcus": re.compile(r"sul[ck]us[\s-]*(?:(?:nervi?|nervus|n\.)[\s-]*)?(?:ulnaris[\s-]*)?syndrom\w*|[kc]ubital\s?-?tunnel[\s-]*syndrom\w*|\bSUS\b", _K),
         "guyon": re.compile(r"guyon[\s-]*(?:logen?[\s-]*)?syndrom\w*", _K)}
# Schlüssel der Wortlautliste (öffentlich, siehe tools/uebung/wortlaut_texte.json) und Ersatz ohne bestätigten Text
_ZEILE = {"karpal": "nerven-sono|n. medianus karpaltunnel|nervenkompression", "osborne": "nerven-sono|n. ulnaris|nervenkompression",
          "sulcus": "nerven-sono|n. ulnaris sulcus nervi ulnaris|sulcus-nervi-ulnaris-syndrom"}
_ZEILE_DIAG = {"karpal": "nerven-sono|n. medianus karpaltunnel|karpaltunnelsyndrom",
               "sulcus": "nerven-sono|n. ulnaris sulcus nervi ulnaris|sulcus-nervi-ulnaris-syndrom"}
_ERG = {"karpal": "<Grad> Karpaltunnelsyndrom <Seite>.", "sulcus": "<Grad> Sulcus-nervi-ulnaris-Syndrom <Seite>.",
        "osborne": "<Grad> Sulcus-nervi-ulnaris-Syndrom <Seite>.", "guyon": "<Grad> Loge-de-Guyon-Syndrom <Seite>."}
_BESCHR = {"karpal": "<Grad> Druckläsion des N. medianus im Karpaltunnel.", "sulcus": "<Grad> Druckläsion des N. ulnaris im Sulcus nervi ulnaris.",
           "guyon": "<Grad> Druckläsion des N. ulnaris in der Loge de Guyon."}
_NAME = {"karpal": "Karpaltunnel", "sulcus": "Sulcus nervi ulnaris", "osborne": "Osborne-Faszie", "guyon": "Loge de Guyon"}
# Normalsätze am Ort (in Vorlagenreihenfolge): der erste gibt die Stelle vor. k = widerspricht der Einengung, v = auch der Verdickung
_NORMAL = {
    "karpal": [(r"unauffällige darstellung des karpaltunnels", "v"), (r"die querschnittsfläche \(CSA\) des n\. medianus an seiner dicksten stelle", "v"),
               (r"der nervus medianus wird (?:ansonsten )?nicht durch das ligamentum carpi", "k"), (r"kein nachweis einer tendovaginitis/bursitis der flexorensehne", ""),
               (r"der motorische thenarast entspringt", ""), (r"entlang der endäste, inklusive des ramus palmaris", "")],
    "sulcus": [(r"anatomisch regelrechter verlauf des nervs am sulcus", "v"), (r"kein nachweis einer nervenkompression am medialen septum", ""),
               (r"die osborne faszie/das retinaculum", ""), (r"kein nachweis eines schnappens", ""), (r"keine kompression des nervs durch die osborne", "")],
    "osborne": [(r"kein nachweis einer nervenkompression am medialen septum", "k"), (r"die osborne faszie/das retinaculum unauffällig", "v"),
                (r"keine kompression des nervs durch die osborne", "k"), (r"kein nachweis eines schnappens", "")],
    "guyon": [(r"in der loge de guyon (?:ansonsten )?unauffällige darstellung", "v"), (r"kein nachweis einer sekundären affektion", ""),
              (r"regelrechte aufteilung in einen ramus superficialis", "")],
}
_ERZEUGT = re.compile(r"der nervus medianus wird durch das ligamentum carpi transversum eingeengt\.", _K)
_VORN = r"^(?:ansonsten |im übrigen )?"
_GRAD = (r"(?:(?:gering|mäßig|mässig|mittel|hoch|leicht|schwer|höher)-?\s+bis\s+)?"
         r"(?:geringst|gering|mäßig|mässig|mittel|hoch|leicht|schwer|höher|stark|deutlich|diskret|minimal|marginal|ausgeprägt|beginnend|moderat|erheblich|massiv)(?:gradig)?")
_GRAD_RX = re.compile(r"(?<![a-zäöüß-])(" + _GRAD + r")(?:st)?(?:e[nrsm]?)?(?![a-zäöüß])", _K)
_NEIN = re.compile(r"(?<![a-zäöüß])(?:kein\w*|ohne|nicht|weder|noch|frei\s+von|ausschluss|ausgeschlossen|statt|anstelle)(?![a-zäöüß])", _K)
_NACH_NEIN = re.compile(r"^[^,;]*?(?<![a-zäöüß])(?:nicht|ausgeschlossen|auszuschließen)(?![a-zäöüß])", _K)
_UNSICHER = re.compile(r"\bv\.\s?a\.|verdacht|verdächtig|\bdd\b|differen[zt]ialdiagn|fraglich|möglich|eventuell|evtl|vermutlich|wahrscheinlich|"
                       r"nicht\s+sicher|unklar|suspekt|vereinbar|empfohlen|empfehl|kontrolle|voruntersuchung|voraufnahme|klinisch\w*\s+(?:angegeben|bekannt)", _K)
_NACH_OP = re.compile(r"zustand\s+nach|z\.\s?n\.|status\s+post|st\.\s?p\.|\bnach\s+(?:cts|kts|operation|op\b|spaltung|dekompression|release)|release|"
                      r"(?:suffizient|vollständig|operativ|komplett)\w*\s+gespalten|operier|voroperiert|postoperativ|vorverlager|neurolyse|stattgehabt", _K)
_OP_ORT = {"karpal": re.compile(r"\b[ck]ts\b|[kc]arpal|carpi|medianus|retinakul|retinacul|spaltung|gespalten|dekompress|neurolys|operat|operier|\bop\b", _K),
           "ulnar": re.compile(r"\bsus\b|sul[ck]us|ulnaris|guyon|osborne|[kc]ubital|vorverlager|spaltung|dekompress|neurolys|operat|operier|\bop\b", _K)}
_ANDERER = re.compile(r"tendovag|tenosynov|bursitis|atroph|denervat|faszikulat|motilit|neurom|variante|ganglion|zyste|narb|ruptur|lipom|"
                      r"raumforder|tumor|thenarast|erguss|epitrochl|zusatzmuskel|anconaeus|gespalten|zweigeteilt|bifid|hämatom|dehiszenz|instabil", _K)
_WOANDERS = re.compile(r"oberarm|unterarm|axilla|ellenbeuge|ellbogen|ellenbogen|pronator|epicondyl|handgelenk|hohlhand|finger|daumen|septum|"
                       r"muskul|musculus|\bm\.|sehne|sekundär", _K)
_FREMD_SUBJEKT = re.compile(r"^\s*(?:der|des|einer|eines)\s+(?:\w+\s+)?(?:arteri|a\.|vene|vena|v\.|gefäß|sehne|\w*sehnen|\w*muskel|musculus|m\.)", _K)
_THENAR = re.compile(r"thenar\s?-?ast|(?:motorische\w*|thenare\w*)\s+ast\b|ramus\s+(?:thenaris|recurrens)", _K)
_THENAR_NORMAL = re.compile(_VORN + r"der motorische thenarast entspringt infraligamentär vom medianen anteil", _K)
_KOPF = re.compile(r"^(?:nervus|n\.)\s+(medianus|ulnaris)(?:\s+(?:rechts|links|beidseits))?\s*[,:]?\s+(?=(?:" + _GRAD + r"(?:e[rs]?)?\s+)?"
                   r"(?:verdickung|auftreibung|schwellung|kompression|einengung|einklemmung|druckläsion)\b)", _K)
_ANGABE = re.compile(r"(?:flexor|extensor)\s+carpi\s+(?:ulnaris|radialis)|(?:arteria|a\.|vena|v\.)\s*(?:ulnaris|radialis)|sul[ck]us\s+(?:nervi\s+|n\.\s*)?(?:ulnaris|radialis)", _K)
_DARAUF = re.compile(r"^(?:hier|dort|dabei|an\s+dieser\s+stelle|auf\s+dieser\s+höhe|in\s+diesem\s+bereich)\b", _K)
SEITE_UNKLAR = "Seite nicht eindeutig: „{s}“ – keine Diagnose abgeleitet, bitte prüfen"
UNKLAR = "Nerv nicht eindeutig: „{s}“ – keine Diagnose abgeleitet, bitte prüfen"
GRAD_UNKLAR = "{o}: mehrere Schweregrade diktiert – Grad im Ergebnis bitte prüfen"
NACH_OP = "{o}: Einengung nach Operation diktiert – keine Diagnose abgeleitet, bitte prüfen"
GEGENTEIL = "{o}: Einengung diktiert, Diagnose aber verneint – bitte prüfen"


# ───────────────────────────── ein Satz ─────────────────────────────
def _klauseln(s):
    """[(Anfang, Ende)] – Trennung an Komma, Strichpunkt, „und“, „sowie“, „aber“, „jedoch“ (nicht in Zahlen)."""
    out, pos = [], 0
    for m in re.finditer(r"[,;:](?!\d)|\s(?:und|sowie|aber|jedoch|sondern)(?=\s)", s):
        out.append((pos, m.end()))
        pos = m.end()
    return [(a, e) for a, e in out + [(pos, len(s))] if s[a:e].strip()]


def _verneint(s, m):
    """Steht der Treffer unter einer Verneinung? „und/oder/noch“ führen sie weiter, Komma und „aber“ beenden sie."""
    vor = re.split(r"[;:]|,(?!\d)|\s(?:aber|jedoch|sondern|bei|mit)\s", s[:m.start()])[-1]
    kon = re.split(r"\s(?:und|sowie)\s", vor)
    if _NEIN.search(kon[-1]):
        return True
    # „nicht verdickt und eingeengt“, „kein Nachweis einer Verdickung und Einengung“; eine eigene Gradangabe hebt sie auf
    if len(kon) > 1 and _NEIN.search(vor) and not _GRAD_RX.search(kon[-1]) and not re.search(r"\b(?:wird|ist|zeigt|besteht)\b", kon[-1], _K):
        return True
    return bool(_NACH_NEIN.search(re.split(r"\s(?:mit|bei|und|sowie|aber)\s", s[m.end():])[0]))


def _grade_in(s, ziel):
    """Grad, der zu diesem Treffer gehört: unmittelbar davor (kein anderes Befundwort dazwischen) oder „…, hochgradig.“ dahinter."""
    vor = s[:ziel.start()]
    g = list(_GRAD_RX.finditer(vor))
    if g and not (_VERDICK.search(vor[g[-1].end():]) or _ANDERER.search(vor[g[-1].end():]) or _KOMPR.search(vor[g[-1].end():])):
        return " ".join(g[-1].group(1).lower().split())
    m = re.match(r"^[^,;]*,?\s*(" + _GRAD + r")\W*$", s[ziel.end():], _K)
    return " ".join(m.group(1).lower().split()) if m and not _VERDICK.search(s[ziel.end():]) and not _ANDERER.search(s[ziel.end():]) else ""


def _orte(s):
    o = [k for k, r in _ORT.items() if r.search(s)]
    return [k for k in o if k != "sulcus"] if "osborne" in o and "sulcus" in o else o


def einengungen(s):
    """[(Ort oder "", Grad)] der bejahten, sicheren Einengungen eines Satzes."""
    s = " ".join((s or "").split())
    if _UNSICHER.search(s) or _NACH_OP.search(s):
        return []
    kl, aus = _klauseln(s), []
    alle, offen = _orte(s), None
    for k, (a, e) in enumerate(kl):
        t = s[a:e]
        m = next((x for x in _KOMPR.finditer(t)), None)
        ohne_diag = m and not any(r.search(t) and r.search(t).start() <= m.start() < r.search(t).end() for r in _DIAG.values())
        if m and ohne_diag:
            ganz = next(x for x in _KOMPR.finditer(s) if x.start() == a + m.start())
            if _verneint(s, ganz) or _FREMD_SUBJEKT.match(t[m.end():]):
                offen = None
                continue
            o = _orte(t) or (alle if len(alle) == 1 else [])
            g = _grade_in(t, m)
            solo = re.fullmatch(r"\s*(" + _GRAD + r")\W*", s[slice(*kl[k + 1])], _K) if not g and k + 1 < len(kl) else None
            g = " ".join(solo.group(1).lower().split()) if solo else g            # „Engpass im Karpalkanal, hochgradig.“
            aus += [(x, g) for x in o] or [("", g)]
            offen = g
        elif offen is not None and _orte(t) and not (_VERDICK.search(t) or _ANDERER.search(t) or _NEIN.search(t) or re.search(r"unauffäll|regelrecht|normal", t, _K)):
            g = _GRAD_RX.search(t)                            # „… im Sulcus und in der Loge de Guyon“
            aus += [(x, " ".join(g.group(1).lower().split()) if g else offen) for x in _orte(t)]
        elif not re.match(r"\s*(?:proximal|distal)", t, _K):
            offen = None
    aus = list(dict.fromkeys(aus))
    return [x for x in aus if x[0]] or aus


def diagnosen(s):
    """{Ort: "ja" | "nein" | "unsicher"} der im Satz genannten Diagnosen (KTS, SUS, Guyon)."""
    aus = {}
    for o, r in _DIAG.items():
        m = r.search(s or "")
        if m:
            aus[o] = "nein" if _verneint(s, m) else "unsicher" if _UNSICHER.search(s) or _NACH_OP.search(s) else "ja"
    return aus


def nachdiktierbar(s):
    """Einengung oder Diagnose des Nervs: nochmals mit anderem Grad diktiert ersetzt sie die frühere (Nachdiktat gewinnt)."""
    return any(o for o, _g in einengungen(s)) or "ja" in diagnosen(s).values()


def _breit():
    return "|verbreiterung" if ns.regeln_0101() else ""


def _wort_verdickung(w):
    return bool(re.match(r"verdickung|auftreibung|schwellung" + _breit(), w, _K))


def _verdickt(s):
    m = _VERDICK.search(s)
    return bool(m) and not _verneint(s, m) and not re.search(r"sehne|bursa|muskel|muskulatur|retina[ck]ul|normal|regelrecht", s, _K)


def _nerven_im(s):
    t = _ANGABE.sub(" ", s or "")
    return {i for i, _n, _v, rx in ns._NERV_RE if rx.search(t)}


def _nerv_im(s):
    n = ns.nerv_finden(_ANGABE.sub(" ", s or ""))
    return n.id if n else ""


# ───────────────────────────── Texte ─────────────────────────────
def _hinterlegt(key, was):
    """Bestätigter Text der Wortlautliste (b oder e) oder ""."""
    for z in (bt.QUELLE.get() or {}).get("texte") or []:
        if z.get("key") == key and z.get("aktiv"):
            return " ".join(z.get(was) or [])
    return ""


def _ohne_nr(z):
    return re.sub(r"^\s*\d+\.\s+", "", z)


def _gross(t):
    return t[:1].upper() + t[1:]


def fuellen(vorlage, grad, seite):
    """<Grad>/<Seite> aus dem Diktat; ohne Angabe fallen sie weg. Die Beugung richtet sich nach dem Wort dahinter."""
    def g(m):
        wort = m.group(1) or ""
        if not grad:
            return wort
        ende = "es" if re.match(r"[\w-]*syndrom", wort, _K) else "e" if re.match(r"[A-ZÄÖÜ]", wort) else ""
        return grad + ende + " " + wort
    t = re.sub(r"<Grad>\s*([\w-]*)", g, vorlage)
    if "<Seite>" not in t and seite:
        t = t.rstrip(". ") + " <Seite>."
    t = re.sub(r"\s*<Seite>", (" " + seite) if seite else "", t)
    return _gross(re.sub(r"\s+([.,])", r"\1", " ".join(t.split())))


def ergebnis(ort, grad, seite):
    return fuellen(_hinterlegt(_ZEILE.get(ort, ""), "e") or _ERG[ort], grad, seite)


def _ohne_kopf(s, im_ergebnis=False):
    """„Nervus medianus Verdickung des Nervs …“ → „Verdickung des Nervs …“ (Ergebnis: „Verdickung des N. medianus …“)."""
    m = _KOPF.match(s)
    if not m:
        return s
    r, sd = s[m.end():], ns.seite_finden(m.group(0))
    if im_ergebnis:
        wer = f"des N. {m.group(1).lower()}" + (" " + sd if sd and not ns.seite_finden(r) else "")
        r = re.sub(r"\bdes\s+nervs\b", wer, r, count=1, flags=_K)
        return _gross(r) if wer in r or re.search(r"\bdes\s+n\.", r, _K) else s
    if not re.search(r"\bdes\s+(?:nerv|n\.)", r, _K):
        r = re.sub(r"^((?:" + _GRAD + r"(?:e[rs]?)?\s+)?\w+)", lambda x: x.group(1) + f" des N. {m.group(1).lower()}", r, count=1, flags=_K)
    return _gross(r)


def _rest(s):
    """Andere Befunde im Satz mit der Einengung → (Zusatz an der Diagnose „mit …“, eigene Punkte, ganz_lassen)."""
    if not _ANDERER.search(s):
        return "", [], False
    k = next((x for x in _KOMPR.finditer(s)), None)
    s0 = s.rstrip(". ")
    if k is None:
        return "", [], True
    m = re.match(r"^(.*?)(\s+(?:mit|bei)\s+|,?\s+(?:und|sowie)\s+|,\s+)(.*)$", s0[k.end():], _K)
    while m and not _ANDERER.search(m.group(3)):
        m = None
    if m and not _ANDERER.search(s0[:k.end()] + m.group(1)):
        t = m.group(3)
        if re.search(r"mit|bei", m.group(2), _K):
            return " " + " ".join(m.group(2).split()) + " " + t, [], False
        if not re.match(r"(?:ist|wird|zeigt|mit|bei|durch|in|im|am)\b", t, _K) and not _ORT["karpal"].match(t):
            return "", [_gross(t) + "."], False
    v = re.match(r"^(.*?)\s+(?:mit|und|sowie)\s+[^,;]*$", s0[:k.end()], _K)
    if v and _ANDERER.search(v.group(1)) and not _ANDERER.search(s0[v.end(1):]):
        return "", [_gross(v.group(1)) + "."], False
    return "", [], True


# ───────────────────────────── ein Abschnitt ─────────────────────────────
def _worte(s):
    return set(re.findall(r"[a-zäöüß]{3,}|\d+(?:,\d+)?", re.sub(r"\(Normwert[^)]*\)", "", s or "").lower())) - {
        "nervus", "nerv", "nervs", "der", "die", "das", "des", "rechts", "links", "beidseits", "medianus", "ulnaris"}


def _plan(dikt, cas, nerv, seite):
    """Diktierte Sätze dieses Abschnitts und ob die Seite diktiert ist (Zuordnung wie nervensono.planen)."""
    try:
        p = ns.planen(" ".join(x if x.rstrip().endswith((".", "!", "?")) else x + "." for x in dikt), cas, ())
    except Exception:  # noqa: BLE001 – ohne Zuordnung gilt das ganze Diktat
        return list(dikt), "", False
    a = [x for x in p.abschnitte if x.art == "nerv" and x.nerv and x.nerv.id == nerv and (not seite or x.seite in ("", seite))]
    if not a:
        return list(dikt), "", False
    sd = {x.seite for x in a if x.seite and x.seite_aus != "cas"}
    return [s for x in a for s in x.saetze], sd.pop() if len(sd) == 1 else "", True


class _Abschnitt:
    def __init__(self, t, z, dikt, cas, mehrere=False, hand=False):
        self.hand = hand
        self.t, self.z, self.neu, self.h = t, z, [], []
        n = _nerv_im(t.titel)
        alle = [y for x in dikt for y in bt._satzliste(x)]
        if not n and not ns.nerv_finden(t.titel):             # Titel ohne Namen: Nerv nur, wenn das Diktat genau einen nennt
            namen = {_nerv_im(x) for _i, x in t.saetze(z)} - {""}
            n = namen.pop() if len(namen) == 1 else ""
        self.nerv, self.seite = n, ns.seite_finden(t.titel)
        self.dikt, self.sd, klar = _plan(alle, cas, n, self.seite) if n else (alle, "", False)
        self.eigen = None if not mehrere else [_worte(x) for x in self.dikt] if klar else []     # mehrere Nerv-Abschnitte: nur eigene Sätze
        self.dw = [_worte(x) for x in self.dikt + alle]
        self.aussagen = na.aufteilen(self.dikt, n)[1] if n else []     # nerven-diagnose-n2: Thenarast, Motilität, Atrophie, Luxation …

    def diktiert(self, s):
        w = _worte(s)
        return bool(w) and any(w <= d for d in self.dw)

    def laufen(self):
        t, z = self.t, self.z
        self._kopf_weg()
        for i, s in t.saetze(z):                              # von der Kette zur Diagnose gestellter Satz: gilt nur, wenn er so diktiert ist
            if _ERZEUGT.match(s) and not self._selbst(s):
                self._raus(i, s)
        saetze = [(i, s) for i, s in t.saetze(z)]
        funde, diag, orte_da = {}, {}, []
        letzter, self.bleibt = "", []
        for i, s in saetze:
            if not self.diktiert(s):
                continue
            for o, g in einengungen(s):
                o = o or (letzter if _DARAUF.match(s) else "")
                n = _nerv_im(s) or self.nerv
                if not o:
                    continue
                if n != _NERV_ZU[o] and _NERV_ZU[o] not in _nerven_im(s) or self.eigen is not None and not any(_worte(s) <= d for d in self.eigen):
                    self.h.append(UNKLAR.format(s=s[:120]))
                    self.bleibt.append(_worte(s))
                    continue
                if {"rechts", "links"} <= {ns.seite_norm(m.group(1)) for m in ns._SEITE_RE.finditer(s)}:
                    self.h.append(SEITE_UNKLAR.format(s=s[:120]))
                    self.bleibt.append(_worte(s))
                    continue
                funde.setdefault(o, []).append((s, g))
            for o, wie in diagnosen(s).items():
                diag.setdefault(o, []).append((s, wie))
            o = _orte(s)
            letzter = o[0] if len(o) == 1 else letzter if not o else ""
            orte_da += o
        for o in list(funde):                                 # Einengung nach Operation am selben Ort: nichts ableiten
            rx = _OP_ORT["karpal" if o == "karpal" else "ulnar"]
            if any(_NACH_OP.search(s) and rx.search(s) for s in self.dikt):
                del funde[o]
                self.h.append(NACH_OP.format(o=_NAME[o]))
        if "osborne" in funde and "sulcus" in funde:          # beides dieselbe Diagnose: ein Punkt, der Grad vom Sulcus
            funde["sulcus"] += [(s, "") for s, _g in funde.pop("osborne")]
        for o in ("karpal", "sulcus", "osborne", "guyon"):
            d = diag.get("sulcus" if o == "osborne" else o, [])
            if o == "osborne" and o not in funde:
                continue
            if any(w == "nein" for _s, w in d):
                if o in funde:
                    self.h.append(GEGENTEIL.format(o=_NAME[o]))
                self._sammeln(o, funde.get(o, []))
                continue
            if o in funde or d:
                self._ergebnis(o, funde.get(o, []), d)
            self._sammeln(o, funde.get(o, []), d)
        self._verneintes_weg()
        for i in t.punkte(z):                                 # das Maß steht in der Beschreibung
            x = re.sub(r",?\s+(?:mit|auf|von|bis|bis\s+zu)\s+(?:(?:ca\.|circa|etwa|bis\s+zu)\s+)*\d+(?:,\d+)?(?:\s*(?:bis|-|–)\s*\d+(?:,\d+)?)?\s*mm²(?:\s*\([^()]*\))?", "", z[i])
            if x != z[i] and _VERDICK.search(x) and self.diktiert(x):
                z[i] = x
                self.neu.append(_ohne_nr(x))
        if self.nerv == "medianus":
            self._thenarast()

    def _verneintes_weg(self):
        """„Der Nerv wird nicht eingeengt.“ ist Beschreibung: bleibt im Befund (statt des gleichen Normalsatzes), ist kein Ergebnispunkt."""
        t, z = self.t, self.z
        sagt = [(i, s) for i, s in t.saetze(z) if self.nerv == "medianus" and re.search(r"carpi", s, _K) and self._nur_verneint(s)
                and not re.match(_VORN + _NORMAL["karpal"][2][0], s, _K)]
        vorl = [(i, s) for i, s in t.saetze(z) if re.match(_VORN + _NORMAL["karpal"][2][0], s, _K)]
        if sagt and vorl:
            self._raus(*sagt[0])
            z[vorl[0][0]] = z[vorl[0][0]].replace(vorl[0][1], sagt[0][1], 1)
        for i in list(t.punkte(z)):
            alle = bt._satzliste(re.sub(r"^\s*\d+\.\s+", "", z[i]))
            frei = [s for s in alle if not self._nur_verneint(s)]
            if len(frei) != len(alle):
                bt._erg_setzen(t, z, i, " ".join(frei))
        if not t.punkte(z) and not z[t.kopf].split("## Ergebnis")[-1].strip():
            z[t.kopf] = None
            self.h.append(ns.ERGEBNIS_FEHLT.format(titel=t.titel))

    def _nur_verneint(self, s):
        m = list(_KOMPR.finditer(s)) + list(_VERDICK.finditer(s))
        return bool(m) and all(_verneint(s, x) for x in m) and not diagnosen(s) and not _ANDERER.search(s) and not _UNSICHER.search(s) \
            and not _NACH_OP.search(s) and self.diktiert(s)

    def schluss(self):
        """nerven-diagnose-n2: Aussagen mit festem Platz einsetzen, „ansonsten“ ordnen, Endkontrolle."""
        if self.nerv not in ("medianus", "ulnaris"):
            return
        if self.nerv == "ulnaris" and not self.hand:
            self._osborne_rest()
        e = na.Einbau(self, self.aussagen)
        if self.hand:                                         # von Hand Geschriebenes bleibt; nur Beschreibung nie ins Ergebnis
            e.eigen = [x for x in self.aussagen if x[0] in ("T", "M", "F")]
            e._ergebnis()
            return
        if self.aussagen:
            e.laufen()
        na.ordnen(self)
        self.h += na.kontrolle(self, self.aussagen)

    def _osborne_rest(self):
        """Georg 01.01.2027: Kompression bzw. Abflachung an der Osborne Faszie diktiert → der Normalsatz nennt nur noch die Tricepsmuskulatur."""
        import nerven_ort as no   # noqa: PLC0415
        if not ns.regeln_0101() or not any(_ORT["osborne"].search(s) and any(not _verneint(s, m) for rx in (_KOMPR, _FLACH, _VERDICK) for m in rx.finditer(s)) for s in self.dikt):
            return
        for i, f in self.t.saetze(self.z):                     # die Abflachung steht direkt hinter dem Befund im Sulcus, kein Normalsatz dazwischen
            da = bt._satzliste(self.z[i])
            vor = [x for x in da[:da.index(f)] if self.diktiert(x) and not _NEIN.search(x)] if f in da and _FLACH.search(f) and self.diktiert(f) else []
            if vor and da[da.index(f) - 1] != vor[-1]:
                self._raus(i, f)
                self.z[i] = self.z[i].replace(vor[-1], f"{vor[-1]} {f}", 1)
        for i, s in self.t.saetze(self.z):
            if re.match(_VORN + r"keine kompression des nervs durch die osborne faszie oder die mediale tri[cz]epsmuskulatur", s, _K) and not self._selbst(s):
                if any(re.search(r"tri[cz]eps", x, _K) and not _NEIN.search(x) for x in self.dikt):
                    self._raus(i, s)
                else:
                    self.z[i] = self.z[i].replace(s, no.TRICEPS_REST, 1)
                    self.neu.append(no.TRICEPS_REST)
            elif re.match(_VORN + r"die osborne faszie/das retinaculum unauffällig", s, _K) and not self._selbst(s):
                self._raus(i, s)

    # ── Befund ──
    def _kopf_weg(self):
        for i in self.t.b + self.t.e:
            for s in bt._satzliste(self.z[i]) if self.z[i].strip() and not self.z[i].lstrip().startswith("⚠") else ():
                k = re.sub(r"^\d+\.\s+", "", s)
                x = _ohne_kopf(k, i in self.t.e)
                if x != k:
                    self.z[i] = self.z[i].replace(k, x, 1)
                    self.neu.append(x)

    def _stelle(self, o):
        """(Zeile, Satz) des ersten Normalsatzes am Ort – dort steht der diktierte Befund."""
        da = self.t.saetze(self.z)
        for r, _w in _NORMAL[o]:
            for i, s in da:
                if re.match(_VORN + r, s, _K) and not self._selbst(s):
                    return i, s
        return None

    def _selbst(self, s):
        w = _worte(s)
        return any(w == d for d in self.dw)

    def _rang(self, s):
        """Stelle im Diktat."""
        w = _worte(s)
        return next((k for k, d in enumerate(self.dw) if w and w <= d), 99)

    def _raus(self, i, s):
        self.z[i] = bt._satz_raus(self.z[i], s)

    def _hierher(self, s, o, einengung):
        """Gehört der diktierte Satz an diese Stelle? Einengung bzw. Verdickung am Ort; ohne Ortsangabe zur einzigen Einengung."""
        if not self.diktiert(s) or _NACH_OP.search(s) or self._woanders(s, o):
            return False
        if o in _orte(s) or o == "sulcus" and "osborne" in _orte(s) and "osborne" not in einengung:
            return self._dick(s) or any(x == o or o == "sulcus" for x, _g in einengungen(s))
        return bool(einengung) and self._dick(s) and not _orte(s) and not _WOANDERS.search(s) and _nerv_im(s) in ("", self.nerv)

    def _woanders(self, s, o):
        """nerven-anatomie-n2: „1 cm proximal der Loge de Guyon“ liegt laut Nervenkarte nicht in der Loge."""
        import nerven_karte as nk   # noqa: PLC0415
        hier = nk.station({"karpal": "Karpaltunnel", "guyon": "Loge de Guyon"}.get(o, "Sulcus nervi ulnaris"), self.nerv)[0]
        n, grund = nk.station(s, self.nerv)
        return grund == "ort" and n != hier

    @staticmethod
    def _wort_dick(s):
        return _VERDICK.search(re.sub(r"querschnitt\w*|\bCSA\b", "", s, flags=_K))

    def _dick(self, s):
        """Verdickung oder bloßes Maß („Querschnittsfläche 14 mm².“)."""
        return _verdickt(s) or bool(_MASS.search(s)) and not self._wort_dick(s) and not _ANDERER.search(s)

    def _sammeln(self, o, funde, d=()):
        """Verdickung und Einengung gemeinsam an die Stelle der Normalsätze; nur diktierte Diagnose → hinterlegte Beschreibung."""
        if _NERV_ZU[o] != self.nerv:
            return
        vorher = self.t.saetze(self.z)
        her = [(i, s) for i, s in self.t.saetze(self.z) if not self._woanders(s, o) and s in [x for x, _g in funde] or self._hierher(s, o, [o] if funde or d else [])]
        nur_diag = [s for s, w in d if w == "ja" and s not in [x for _i, x in her] and not _KOMPR.search(_DIAG[o if o != "osborne" else "sulcus"].sub("", s))]
        texte = list(dict.fromkeys(s for _i, s in her))
        texte.sort(key=self._rang)
        if nur_diag and o in _BESCHR:
            alle = self.t.saetze(self.z)
            for i, s in alle:                                 # die Diagnose steht im Ergebnis, der Befund beschreibt
                if s in nur_diag and not _ANDERER.search(s):
                    self._raus(i, s)
            if not texte:
                grade = {self._diag_grad(s, o) for s in nur_diag} - {""}
                b = _hinterlegt(_ZEILE_DIAG.get(o, ""), "b") or _BESCHR[o]
                x = fuellen(b.replace(" <Seite>", ""), grade.pop() if len(grade) == 1 else "", "")
                texte = [x]
                self.neu.append(x)
        if not texte:
            return
        st = self._stelle(o)
        if st is None:
            return
        for i, s in her:
            if s in texte:
                self._raus(i, s)
        ohne = [self._ohne_diagnose(s, o) if s in [x for x, w in d if w == "ja"] else s for s in texte]
        self.neu += [x for x in ohne if x not in texte]
        block = " ".join(ohne)
        texte += ohne
        self.z[st[0]] = self.z[st[0]].replace(self._vor(st, vorher), block + " " + self._vor(st, vorher), 1)
        weg = {"k", "v"} if funde or nur_diag else {"v"} if any(self._wort_dick(s) for s in texte) else set()   # bloßes Maß: nur der Maßsatz weicht
        if any(_KOMPR.search(s) for s in texte):
            weg.add("k")
        for r, w in _NORMAL[o]:
            for i, s in self.t.saetze(self.z):
                if "durch die osborne" in r and ns.regeln_0101() and not any(re.search(r"tri[cz]eps", x, _K) for x in texte):
                    continue                                  # der Teil zur Tricepsmuskulatur bleibt (osborne_rest)
                if (w in weg or "querschnittsfläche" in r) and re.match(_VORN + r, s, _K) and not self._selbst(s):
                    self._raus(i, s)

    def _vor(self, st, vorher):
        """Satz, vor den die Beschreibung kommt: wo die diktierte Stelle stand, wenn das vor dem Normalsatz im selben Absatz war."""
        alt, neu = [s for i, s in vorher if i == st[0]], [s for i, s in self.t.saetze(self.z) if i == st[0]]
        weg = next((k for k, s in enumerate(alt) if s not in neu), None)
        nach = next((s for s in alt[weg:] if s in neu), None) if weg is not None else None
        return nach if nach and neu.index(nach) < neu.index(st[1]) else st[1]

    def _ohne_diagnose(self, s, o):
        """„Karpaltunnelsyndrom links, Querschnittsfläche 16 mm².“ → im Befund die Beschreibung mit dem Maß; „… mit deutlicher Einengung
        des Nervs …“ → „Deutliche Einengung des Nervs …“ (die Diagnose steht im Ergebnis)."""
        if ns.regeln_0101():                                  # „Verdickung …, kompatibel mit einem geringen Karpaltunnelsyndrom“: die Diagnose steht im Ergebnis
            b = re.match(r"^(.*?)\s*,?\s*(?:und\s+damit\s+)?(?:kompatibel\s+mit|passend\s+zu|entsprechend|wie\s+bei|im\s+sinne)\s+(?:eine[rsm]?\s+)?(?:" + _GRAD + r"(?:e[rsnm]?)?\s+)?(?:"
                         + _DIAG[o if o != "osborne" else "sulcus"].pattern + r")(?:\s+(?:rechts|links|beidseits))?\W*$", s, _K)
            if b and (self._dick(b.group(1)) or _KOMPR.search(b.group(1))):
                return b.group(1).rstrip(" ,;.") + "."
        m = re.match(r"(?:" + _GRAD + r"(?:e[rsn]?)?\s+)?(?:" + _DIAG[o if o != "osborne" else "sulcus"].pattern + r")(?:\s+(?:rechts|links|beidseits))?\s*(,|mit|bei)\s+(.+)$", s, _K)
        if not m:
            return s
        rest = m.group(m.lastindex)
        if not _orte(rest) and _verdickt(rest) and self._wort_dick(rest):    # ohne eigenen Ort bliebe offen, wo der Nerv verdickt ist
            return s
        x = re.match(r"(" + _GRAD + r")er\s+(verdickung|auftreibung|schwellung|kompression|einengung|einklemmung|druckläsion" + _breit() + r")\b(.*)$", rest, _K)
        if x and _wort_verdickung(x.group(2)) and o in _BESCHR:    # nerven-diagnose-n2: Druckläsion am Ort „mit ausgeprägter Verdickung …“
            b = fuellen((_hinterlegt(_ZEILE_DIAG.get(o, ""), "b") or _BESCHR[o]).replace(" <Seite>", ""), self._diag_grad(s, o), "")
            return b.rstrip(".") + " mit " + rest
        if x:
            return _gross(f"{x.group(1)}e {_gross(x.group(2))}{x.group(3)}")
        if re.match(r"(?:verdickung|auftreibung|schwellung|kompression|einengung|einklemmung|druckläsion" + _breit() + r")\b", rest, _K):
            return _gross(rest)
        if o in _BESCHR and _MASS.search(rest) and not _verdickt(re.sub(r"querschnitt\w*|\bCSA\b", "", rest, flags=_K)):
            b = fuellen((_hinterlegt(_ZEILE_DIAG.get(o, ""), "b") or _BESCHR[o]).replace(" <Seite>", ""), self._diag_grad(s, o), "")
            return b.rstrip(".") + ("" if m.group(m.lastindex - 1) == "," else " ") + m.group(m.lastindex - 1) + " " + rest
        return s

    def _thenarast(self):
        """Nicht erwähnt → Normalsatz weg; erwähnt → der diktierte Satz an seiner Stelle. Von Hand Geschriebenes bleibt."""
        if self.hand or not ns.eigene_texte() and not bt.an():
            return
        da = [(i, s) for i, s in self.t.saetze(self.z) if _THENAR.search(s)]
        normal = [(i, s) for i, s in da if _THENAR_NORMAL.match(s)]
        wort = [x for x in self.dikt if _THENAR.search(x)]
        if not normal:
            return
        if any(_worte(normal[0][1]) - {"ansonsten"} <= _worte(x) for x in wort):
            return
        eigen = [(i, s) for i, s in da if (i, s) not in normal]
        i0, s0 = normal[0]
        if wort and not eigen:                                # erwähnt, steht aber nirgends im Befund
            x = _gross(wort[0].rstrip(". ")) + "."
            self.z[i0] = self.z[i0].replace(s0, x, 1)
            self.neu.append(x)
            return
        for i, s in eigen:
            self._raus(i, s)
        if eigen:
            self.z[i0] = self.z[i0].replace(s0, " ".join(s for _i, s in eigen), 1)
        else:
            self._raus(i0, s0)

    # ── Ergebnis ──
    def _diag_grad(self, s, o):
        m = _DIAG["sulcus" if o == "osborne" else o].search(s)
        return _grade_in(s, m) if m else ""

    def _seite_von(self, saetze):
        """Seite nur aus dem Diktat: im Satz genannt, sonst beim Nerv diktiert."""
        sd = {ns.seite_finden(s) for s in saetze} - {""}
        if len(sd) == 1:
            x = sd.pop()
            return self.seite if x == "beidseits" and self.seite else x
        return self.sd if not sd else ""

    def _ergebnis(self, o, funde, d):
        t, z = self.t, self.z
        do = "sulcus" if o == "osborne" else o
        ja, unsicher = [s for s, w in d if w == "ja"], [s for s, w in d if w == "unsicher"]
        if not funde and not ja:
            return                                            # „V. a. Karpaltunnelsyndrom.“ allein bleibt, wie es ist
        punkte = []
        if ja:                                                # diktierte Diagnose gilt, einmal (die mit Grad zuerst)
            s = next((x for x in ja if self._diag_grad(x, o)), ja[0])
            if len({self._diag_grad(x, o) for x in ja} - {""}) > 1:
                self.h.append(GRAD_UNKLAR.format(o=_NAME[o]))
            rein = _DIAG[do].sub(" ", s)
            if _KOMPR.search(rein) or _VERDICK.search(rein) or _orte(rein) or _nerv_im(rein):
                g = self._diag_grad(s, o) or next((g for x, g in funde if x == s and g), "")
                kopf = [fuellen(_ERG[do], g, self._seite_von([s]))]
                zus, eigene, ganz = _rest(s) if _KOMPR.search(rein) else ("", [], False)
                punkte = [kopf[0].rstrip(".") + zus + "."] + eigene + ([s] if ganz or not _KOMPR.search(rein) and _ANDERER.search(rein) else [])
            else:
                x, sd = s.rstrip(". "), self._seite_von([s])
                if not ns.seite_finden(x) and sd:
                    x += " " + sd
                elif ns.seite_finden(x) == "beidseits" and self.seite:
                    x = ns._SEITE_RE.sub(self.seite, x, count=1)
                punkte = [_gross(x) + "."]
        elif not unsicher:
            grade = list(dict.fromkeys(g for _s, g in funde if g))
            if len(grade) > 1:
                self.h.append(GRAD_UNKLAR.format(o=_NAME[o]))
            kopf = ergebnis(o, grade[0] if len(grade) == 1 else "", self._seite_von([s for s, _g in funde]))
            zusatz, eigene = "", []
            for s in dict.fromkeys(s for s, _g in funde):
                zus, eig, ganz = _rest(s)
                zusatz = zusatz or zus
                eigene += eig + ([s] if ganz or zus and zus != zusatz else [])
            punkte = [kopf.rstrip(".") + zusatz + "."] + eigene
        punkte = [ns._erg_ohne_csa(x) for x in punkte]
        behalten = {bt._norm(x) for x in punkte}
        stelle, reste = None, {}
        for i in list(t.punkte(z)):
            m = re.match(r"\s*\d+\.\s+", z[i])
            zeile = z[i][m.end():] if m else z[i]
            frei = [s for s in bt._satzliste(zeile) if not self._gehoert(s, o, do, [x for x, _g in funde], punkte, unsicher) and bt._norm(s) not in behalten]
            if len(frei) != len(bt._satzliste(zeile)) or bt._NORMAL_ERG.match(z[i]):
                stelle = i if stelle is None else stelle
                reste[i] = "" if bt._NORMAL_ERG.match(z[i]) else " ".join(frei)
        neu = "\n".join(punkte)
        erst = min([self._rang(s) for s, _g in funde] + [self._rang(s) for s in ja], default=99)
        davor = [i for i in t.punkte(z) if i not in reste and erst < self._rang(_ohne_nr(z[i])) < 99]
        for i, r in reste.items():
            bt._erg_setzen(t, z, i, r)
        if not punkte:
            return
        self.neu += punkte
        p = t.punkte(z)
        if davor and (stelle is None or davor[0] < stelle):   # Reihenfolge wie diktiert
            z[davor[0]] = neu + "\n" + z[davor[0]]
        elif stelle is None or z[stelle] is None:
            nach = [i for i in p if stelle is not None and i > stelle]
            if stelle is not None and p and not nach:
                z[p[-1]] += "\n" + neu
            elif p:
                k = nach[0] if nach else p[0]
                z[k] = neu + "\n" + z[k]
            else:
                z[t.kopf] += "\n" + neu
        else:
            z[stelle] = neu + "\n" + z[stelle]

    def _gehoert(self, s, o, do, saetze, punkte, unsicher):
        """Ergebnis-Satz, den die Diagnose am Ort ersetzt: Einengung, dieselbe Diagnose, Verdickung am Ort oder ohne Ortsangabe."""
        w = _worte(s)
        if _NACH_OP.search(s) or w and any(w <= x for x in self.bleibt):
            return False
        if ns.antworten() and na.fremder_nerv(s, self.nerv):   # Plexus neben dem N. ulnaris: eigener Punkt
            return False
        if w and any(w <= _worte(x) for x in saetze):
            return bool(punkte or unsicher)
        if punkte and ns.regeln_0101() and _FLACH.search(s) and not _ANDERER.search(s) and (not _orte(s) or {o, "osborne"} & set(_orte(s))) and _nerv_im(s) in ("", self.nerv):
            return True                                       # die Abflachung beschreibt die Druckläsion: Befund, kein eigener Punkt neben der Diagnose
        if diagnosen(s).get(do) == "ja":
            return bool(punkte)
        ein = einengungen(s)
        if any(x == o or o == "sulcus" and x == "osborne" for x, _g in ein) and _nerv_im(s) in ("", self.nerv):
            return bool(punkte or unsicher)
        if ein or _ANDERER.search(s) or not self._dick(s):
            return False
        return o in _orte(s) or not _orte(s) and not _WOANDERS.search(s) and self._nur_hier(s, o)

    def _nur_hier(self, s, o):
        """Verdickung ohne Ort im Ergebnis („Verdickung des Nervs.“): im Diktat ohne Ort oder am selben Ort."""
        w = _worte(s)
        q = [x for x in self.dikt if w and w <= _worte(x)]
        return not any(set(_orte(x)) - {o} or not _orte(x) and _WOANDERS.search(x) for x in q)


def anwenden(text, dikt, cas=None, hand=False):
    """→ (Text, [neue Sätze], [Prüfhinweise]). Nur Übung (rg mit Textquelle, kp ohne); Ordi unverändert."""
    dikt = [x for x in dikt or () if (x or "").strip()]
    if not ns._uebung() or not dikt or not (text or "").strip():
        return text, [], []
    z, neu, h, abschnitte = text.split("\n"), [], [], []
    teile = bt._lesen(z)
    mehrere = sum(1 for t in teile if ns.nerv_finden(t.titel)) > 1
    for t in teile:
        if not re.search(r"nerv|\bN\. |plexus|^hochauflösende sonographie(?: rechts| links| beidseits)?$", t.titel, _K):
            continue
        if t.kopf is None:                                    # kein Ergebnis im Abschnitt: am Ende anlegen
            if not t.b or not any(einengungen(s) or "ja" in diagnosen(s).values() for _i, s in t.saetze(z)):
                a = _Abschnitt(t, z, dikt, cas, mehrere, hand)
                if a.nerv == "medianus":
                    a._thenarast()
                a.schluss()
                abschnitte.append(a)
                neu += a.neu
                h += a.h
                continue
            k = max(i for i in t.b if z[i].strip())
            z[k] += "\n\n## Ergebnis"
            t.kopf = k
        a = _Abschnitt(t, z, dikt, cas, mehrere, hand)
        a.laufen()
        a.schluss()
        abschnitte.append(a)
        neu += a.neu
        h += a.h
    neu += na.gegenseite(abschnitte, z)
    aus = "\n".join(x for x in z if x is not None)
    aus = re.sub(r"\n+## Ergebnis\n*(?=\n\n\n## |\Z)", "", aus) if "## Ergebnis" not in text else aus
    aus = re.sub(r"\n{4,}", "\n\n\n", aus)
    return aus, [x for x in dict.fromkeys(neu) if x], list(dict.fromkeys(h))
