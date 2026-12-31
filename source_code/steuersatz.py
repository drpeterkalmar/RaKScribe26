"""Sätze, die sich an KaiScribe richten (kaiscribe-nerven-diagnose-n3, Georg Riegler 31.12.2026): ausführen, nie in Befund oder Ergebnis
schreiben. Alle Untersuchungen, nur Übung (Schalter in nur_befund).

Erkannt wird nach dem Satzbau, nicht nach einzelnen Sätzen:
- Angabe: Fürwort oder die Untersuchung selbst als Subjekt („es“, „das Ganze“, „die Aufnahme“) + Zuordnungs-Verb (betrifft, ist, gilt …)
  + ausschließlich Seite und untersuchte Region. Bleibt irgendein anderes Wort übrig („das mediale Kompartiment“) oder ist das Subjekt
  ein Befund („Die Fraktur betrifft …“), ist es ein Befundsatz und bleibt stehen.
- Ergebnis: „Ins Ergebnis kommt …“ → nur der Inhalt, als „Ergebnis: …“.
- Streichen: „Die Kennmuskulatur bitte vollständig aus dem Befund streichen“, „Nimm … heraus“ → „Streiche …“ (Befehl in nur_befund).
Unsicher (andere Region, beide Seiten im Titel): Satz bleibt, Prüfhinweis neben dem Befund. rest(text) ist das Schluss-Gate.
Tests: tests/offline/test_steuersatz.py, Soll-Fälle NC-*."""
from __future__ import annotations

import re

import cas_vorlagen as cv

_K = re.I
UNSICHER = "„{s}“ klingt wie eine Anweisung, ist aber nicht eindeutig – steht noch im Befund, bitte prüfen"
WIDERSPRUCH = "Diktiert ist „{s}“, im Titel steht {t} – Seite bitte prüfen"

_UNTERS = r"(?:untersuchung|aufnahmen?|bilder|sonogra(?:ph|f)ie|sono|ultraschall|röntgen|mrt?|ct|befund|text|beschreibung|diktat|angaben?|seite)"
_SUBJ = (r"(?:es|dies(?:es)?|das(?:\s+(?:ganze|alles|gesamte))?|(?:das\s+)?alles|(?:der|die|das)\s+(?:ganze\s+|gesamte\s+)?" + _UNTERS +
         r"|untersucht(?:e\s+(?:seite|region))?|gemeint|betroffen|wir)")
_VERB = (r"(?:betrifft|betreffen|ist|sind|war|waren|wäre|gilt|gelten|bezieht|beziehen|handelt|geht|wurden?|wird|werden|gehört|gehören|haben|untersuchen)")
_ANGABE = re.compile(rf"^(?:(?:also|und|bitte|achtung|übrigens|noch)\s+)*(?P<s>{_SUBJ})\s+{_VERB}\s+(?P<r>.+)$", _K)
_KURZ = re.compile(r"^(?:also\s+|bitte\s+)?(?:(?:das\s+(?:ganze|alles|gesamte)|alles)\s+(?P<r>.+)|(?P<n>(?:die\s+|auf\s+der\s+)?(?:rechte[nr]?|linke[nr]?|beide[nr]?)\s+seiten?|"
                   r"(?:seite\s+)?(?:rechts|links|beidseits)))$", _K)
_FUELL = set("sich um auf für zu zur zum den die das der dem des hier bitte nur alles natürlich jeweils immer auch nochmals nochmal gesamt gesamte gesamten alle an am im in "
             "ganze ganzen seite seiten seitig jetzt eine einen ein einer untersucht untersuchte untersuchten gemeint also wohl aber dabei eigentlich heute und von vom "
             "region untersuchung aufnahme aufnahmen sonographie sonografie ultraschall röntgen darstellung hochauflösende".split())
_SEITE = {"rechts": "rechts", "links": "links", "beidseits": "beidseits", "bds": "beidseits", "beide": "beidseits", "beiden": "beidseits", "beider": "beidseits",
          "beidseitig": "beidseits", "rechtsseitig": "rechts", "linksseitig": "links"}
_REGION = re.compile(r"^(?:knie(?:s|e|gelenk\w*)?|hüft(?:e|en|gelenk\w*)?|schulter(?:n|gelenk\w*)?|hand|hände|handgelenk\w*|fu(?:ß|ss)(?:es)?|füße|vorfu(?:ß|ss)\w*|rückfu(?:ß|ss)\w*|"
                     r"(?:oberes|oberen|obere)|sprunggelenk\w*|osg|ell(?:en)?bogen\w*|mamma\w*|brust|brüste|oberarm\w*|unterarm\w*|oberschenkel\w*|unterschenkel\w*|"
                     r"daumen\w*|ferse|zehen?|finger\w*|nerv\w*|n\.?|nervus|plexus|brachialis|cervicalis|medianus|ulnaris|radialis|ischiadicus|peroneus|fibularis|"
                     r"tibialis|femoralis|pudendus|cutaneus|femoris|lateralis|suralis|saphenus)$", _K)
_NERVWORT = re.compile(r"plexus|brachialis|cervicalis|medianus|ulnaris|radialis|ischiadicus|peroneus|fibularis|tibialis|femoralis|pudendus|suralis|saphenus|lateralis", _K)

_INS_ERG = re.compile(r"^(?:und\s+|bitte\s+|dann\s+)*(?:(?:ins|in\s+das|im|zum)\s+ergebnis\s+(?:kommt|kommen|gehört|gehören|schreib\w*|steht|stehen|soll\w*(?:\s+stehen)?|nimm\w*|bitte|dazu)"
                      r"|(?:schreib\w*|setz\w*|nimm|nehme?)\s+(?:bitte\s+|dann\s+|noch\s+|zusätzlich\s+|auch\s+)*(?:ins|in\s+das|im|zum)\s+ergebnis)"
                      r"(?P<f>(?:\s+(?:dann|zusätzlich|noch|bitte|auch|nur|dazu|hinein|rein|folgendes|weiters|außerdem|wir|ich))*)\s*[:,]?\s+(?P<x>\S.*)$", _K)
_ERG_HINTEN = re.compile(r"^(?P<x>.+?)\s*,?\s+(?:kommt|kommen|gehört|gehören|bitte|schreiben\s+wir)\s+(?:(?:dann|noch|auch|bitte|zusätzlich|nur)\s+)*(?:ins|in\s+das|zum)\s+ergebnis"
                         r"(?:\s+(?:dazu|hinein|rein|schreiben|aufnehmen))?$", _K)
_PRONOMEN = re.compile(r"^(?:und\s+)?(?:das|dies(?:es)?|es|sie|der\s+satz|der\s+befund|alles)$", _K)

_FUELL_STR = (r"(?:bitte|vollständig|komplett|ganz|gänzlich|vollkommen|wieder|auch|noch|hier|einfach|(?:heraus|raus)|weg|"
              r"aus\s+(?:dem|der|diesem)\s+(?:gesamten\s+)?(?:befund(?:text)?|text|ergebnis|beschreibung|bericht)|(?:im|in\s+der)\s+(?:befund(?:text)?|text|ergebnis|beschreibung|bericht))")
_STR_HINTEN = re.compile(rf"^(?P<vor>(?:bitte|und|dann|also)\s+)*(?P<x>.+?)(?P<f>(?:\s*,?\s+{_FUELL_STR})*)\s+(?P<v>(?:zu\s+)?(?:streichen|löschen|loeschen|weglassen|herausnehmen|rausnehmen|"
                         r"herausstreichen|rausstreichen|herauslöschen|rauslöschen|wegstreichen|wegnehmen|entfernen|rauslassen))$", _K)
_STR_VORN = re.compile(rf"^(?:bitte\s+|und\s+|dann\s+)*(?P<v>streiche?|streichen|lösche?|löschen|entferne?|entfernen)\s+(?P<x>.+?)(?P<f>(?:\s*,?\s+{_FUELL_STR})+)$", _K)
_STR_NIMM = re.compile(rf"^(?:bitte\s+|und\s+|dann\s+)*(?:nimm|nehme?|lass|lasse|tu|gib)\s+(?P<x>.+?)(?:\s+{_FUELL_STR})*\s+(?:heraus|raus|weg|aus\s+dem\s+(?:befund|text|ergebnis|bericht))$", _K)
_STR_FUELL_VORN = re.compile(r"^(?:bitte|auch|noch|hier|mir|einfach)\s+", _K)
_KENN = re.compile(r"\b(?:kenn|kinn|ken|kann|können|kern)-?\s?musk(?:ulatur|eln?|els?)\b", _K)


_NICHT = re.compile(r"^(?:(?:den|diesen|der|dieser)\s+satz|das|dies(?:es)?)\s+(?:bitte\s+)?(?:auch\s+)?nicht\s+(?:schreiben|hinschreiben|mitschreiben|(?:in\s+den\s+(?:befund|text)(?:\s+(?:schreiben|aufnehmen))?))$", _K)


def _norm(s):
    return " ".join((s or "").split()).strip(" .!?;:,")


def kennmuskel(s, nerv):
    """„Kinnmuskulatur“ gibt es in der Nervensonographie nicht: gemeint ist die Kennmuskulatur. Sonst nirgends."""
    return _KENN.sub(lambda m: "Kennmuskulatur" if re.search(r"ulatur", m.group(0), _K) else ("Kennmuskeln" if re.search(r"n$", m.group(0)) else "Kennmuskel"), s) if nerv else s


def _zerlegt(rest):
    """„das rechte Knie“ → (Seiten, Regionswörter, übrige Wörter)."""
    sd, reg, sonst = [], [], []
    for w in re.findall(r"[A-Za-zÄÖÜäöüß]+", rest):
        k = w.lower()
        if k in _SEITE:
            sd.append(_SEITE[k])
        elif re.fullmatch(r"rechte[nrsm]?", k):
            sd.append("rechts")
        elif re.fullmatch(r"linke[nrsm]?", k):
            sd.append("links")
        elif _REGION.match(k):
            reg.append(w)
        elif k not in _FUELL:
            sonst.append(w)
    if re.search(r"\d", rest):
        sonst.append("0")
    return list(dict.fromkeys(sd)), reg, sonst


def angabe(satz):
    """Satz nennt nur Seite/Region der Untersuchung → (Seite oder "", Region oder ""), sonst None."""
    s = _norm(satz)
    m = _ANGABE.match(s)
    if m is None:
        k = _KURZ.match(s)
        if k is None:
            return None
        rest = k.group("r") or k.group("n")
    else:
        rest = m.group("r")
        if re.fullmatch(r"untersucht|gemeint|betroffen|wir", m.group("s"), _K) and not re.search(r"recht|link|beid", rest, _K):
            return None
    if re.search(r"(?<![a-zäöüß])(?:kein\w*|nicht|ohne|mehr|stärker|weniger|als|vor\s+allem|überwiegend|vorwiegend|hauptsächlich|insbesondere)(?![a-zäöüß])", rest, _K):
        return None
    sd, reg, sonst = _zerlegt(rest)
    if sonst or len(sd) > 1 or not (sd or reg):
        return None
    return (sd[0] if sd else ""), " ".join(reg)


def _teile(s):
    return [x for x in re.split(r"\s*[,;]\s*", s.strip().rstrip(".")) if x.strip()]


def _punkt(s):
    s = s.strip(" ,;")
    return (s[:1].upper() + s[1:]).rstrip(".") + "." if s else ""


def ergebnis(satz):
    """„Ins Ergebnis kommt dann zusätzlich X“ → „X“, sonst ""."""
    s = " ".join((satz or "").split()).strip(" .")
    m = _INS_ERG.match(s) or _ERG_HINTEN.match(s)
    if not m or _PRONOMEN.match(_norm(m.group("x"))):
        return ""
    return _punkt(m.group("x"))


def streichen(satz):
    """„Die Kennmuskulatur bitte vollständig aus dem Befund streichen“ → „Kennmuskulatur“, sonst ""."""
    s = _norm(satz)
    m = _STR_NIMM.match(s) or _STR_VORN.match(s)
    if m is None:
        m = _STR_HINTEN.match(s)
        # „Material entfernen“ kann Befundtext sein: nur mit „bitte“ oder „aus dem Befund“
        if m is None or not (m.group("vor") or m.group("f")) and re.search("entfern|zu ", m.group("v"), _K):
            return ""
        if re.search(r"(?<![a-zäöüß])(?:ist|sind|wird|werden|wurden?|kann|sollte)(?![a-zäöüß])", m.group("x"), _K):
            return ""
    x = m.group("x")
    while _STR_FUELL_VORN.match(x):
        x = _STR_FUELL_VORN.sub("", x)
    x = re.sub(rf"(?:\s*,?\s+{_FUELL_STR})+$", "", x, flags=_K)
    if re.match(r"(?:den|die|das|der)\s+(?:\w+\s+)?(?:satz|sätze|wort|punkt|vorschlag|senf|zeile)\b", x, _K) or re.match(r"(?:punkt|vorschlag|senf|nummer|nr|wort|satz|letzte)", x, _K):
        return ""                                   # dafür gibt es eigene Befehle
    return _norm(re.sub(r"^(?:den|die|das|der|dem)\s+", "", x, flags=_K))


def umschreiben(liste, befehl, nerv=False):
    """Diktierte Sätze → Sätze, in denen Anweisungen in der Form stehen, die nur_befund ausführt; Angaben stehen als eigener Satz.
    befehl: vorhandene Befehlserkennung (was sie kennt, bleibt)."""
    out = []
    for s in liste:
        s = kennmuskel(s, nerv)
        if _NICHT.match(_norm(s)):                  # „Den Satz bitte nicht schreiben“: eine Angabe steht ohnehin nie im Befund
            out += [] if out and (angabe(out[-1]) or befehl(out[-1]) is not None) else ["Streiche den letzten Satz."]
            continue
        b = befehl(s)
        if b is not None and b.art not in ("streiche_text", "streiche_wort"):
            out.append(s)
            continue
        x = streichen(s)
        if x:
            out.append(f"Streiche {x}.")
            continue
        if b is not None:
            out.append(s)
            continue
        e = ergebnis(s)
        if e:
            out.append("Ergebnis: " + e)
            continue
        t = _teile(s)
        if len(t) > 1 and _NICHT.match(_norm(t[-1])):   # „Das ist die rechte Seite, den Satz bitte nicht schreiben.“
            out += [_punkt(y) for y in t[:-1] if angabe(y)]
            continue
        if len(t) > 1 and angabe(s) is None:        # „Sonographie der Schulter, es betrifft die rechte Seite, …“
            weg = [y for y in t if _ANGABE.match(_norm(y)) and angabe(y)]
            if weg:
                rest = [y for y in t if y not in weg]
                out += [_punkt(", ".join(rest))] + [_punkt(y) for y in weg]
                continue
        out.append(s)
    return [x for x in out if x]


def passt(region, titel):
    """Nennt die Angabe die Region dieses Titels? Ohne Region: ja."""
    if not region:
        return True
    n = _NERVWORT.findall(region)
    if n:
        t = (titel or "").lower()
        return all(x.lower() in t or x.lower() == "fibularis" and "peroneus" in t for x in n)
    return bool(cv.regionen(region) & cv.regionen(titel or ""))


def rest(text):
    """Schluss-Gate: Sätze in Befund oder Ergebnis, die eigentlich an KaiScribe gerichtet sind."""
    import befund_regeln as br   # noqa: PLC0415
    out = []
    for z in (text or "").split("\n"):
        if z.strip().startswith(("#", "⚠")):
            continue
        z = re.sub(r"^\s*(?:\d+\.|[-•])\s+", "", z)
        for a, e in br.saetze_mit_lage(z):
            s = z[a:e].strip()
            if s and (angabe(s) is not None or any(_NICHT.match(_norm(x)) for x in _teile(s)) or ergebnis(s) or streichen(s) or re.search(r"(?:^|\s)(?:ins|im)\s+ergebnis\s+(?:kommt|kommen|schreib)", s, _K)):
                out.append(s)
    return list(dict.fromkeys(out))
