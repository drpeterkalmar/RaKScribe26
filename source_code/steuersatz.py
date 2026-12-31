"""Sätze, die sich an KaiScribe richten (kaiscribe-nerven-diagnose-n3, Georg Riegler 31.12.2026): ausführen, nie in Befund oder Ergebnis
schreiben. Alle Untersuchungen, nur Übung (Schalter in nur_befund).

Erkannt wird nach dem Satzbau, nicht nach einzelnen Sätzen:
- Angabe: Fürwort oder die Untersuchung selbst als Subjekt („es“, „das Ganze“, „die Aufnahme“) + Zuordnungs-Verb (betrifft, ist, gilt …)
  + ausschließlich Seite und untersuchte Region. Bleibt irgendein anderes Wort übrig („das mediale Kompartiment“) oder ist das Subjekt
  ein Befund („Die Fraktur betrifft …“), ist es ein Befundsatz und bleibt stehen.
- Ergebnis: „Ins Ergebnis kommt …“ → nur der Inhalt, als „Ergebnis: …“.
- Streichen: „Die Kennmuskulatur bitte vollständig aus dem Befund streichen“, „Nimm … heraus“ → „Streiche …“ (Befehl in nur_befund).
- Ergänzung, Neudiktat, Korrektur mit Ort (kaiscribe-zusatzdiktat-n1, Georg 31.12.2026: „wir müssen etwas ergänzen, neu machen etc.“):
  „Beim Thorax noch X“ → „Thorax: X“; „Das Knie noch einmal“ → nur der diktierte Teil Knie fällt weg (Steuer „neu_teil“);
  „Korrigiere beim Thenarast: medialer Anteil“ → ort_korrektur(). Ein Satz, der mit Korrigiere/Streiche/Ergänze/Titel/Rückgängig
  beginnt, wird nie geschrieben (BEFEHLSWORT); nicht verstanden → Zeile „Nicht im Befund“.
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


# ───────────── kaiscribe-zusatzdiktat-n1 (Georg Riegler 31.12.2026): Ergänzung, Neudiktat, Korrektur mit Ort ─────────────
BEFEHLSWORT = re.compile(r"^\s*(?:(?:und|dann|bitte|ich)\s+)*(?:korrigiere?n?|streichen?|streich|ergänzen?|ergänz|ergänzung\s*:|titel|überschrift|rückgängig)(?![a-zäöüß])", _K)
_FRAGMENT = set("bei beim im in am an auf aus mit ohne und oder sowie der die das den dem des ein eine einen einer eines von vom zu zum zur nach vor über unter für als wie "
                "ist sind wird werden dass weil aber auch noch dann also äh ähm hm mhm ja so".split())
_WEITERHIN = re.compile(r"^(?:immer|nicht|kein\w*|sichtbar\w*|nachweisbar\w*|erkennbar\w*|abgrenzbar\w*|vorhanden\w*|erhalten\w*|normal\w*|regelrecht\w*|unauffällig\w*|"
                        r"etwas|deutlich|gering|mäßig|im\s+norm\w*|in\s+der\s+norm|altersentsprechend\w*|zart\w*)\s*(?:sichtbar\w*|erkennbar\w*|abgrenzbar\w*|nachweisbar\w*|vorhanden\w*|erhalten\w*)?$", _K)
_ORT = r"(?:[A-ZÄÖÜ][\wäöüß.-]*|(?:rechten?|linken?|N\.|M\.|Nervus|Musculus|de|obere[nrs]?|untere[nrs]?)\s+)"
_DAZU = r"(?:noch|zusätzlich|außerdem|ausserdem|auch\s+noch|noch\s+zusätzlich|weiters|ergänzend|nachträglich)"
_VORN = r"^(?:(?:und|ach\s+ja|ach|ja|moment|halt|so|also|bitte|dann)\s*,?\s+)*"
_ERG_VORN = re.compile(_VORN + r"(?:ich\s+)?(?:(?:ergänzen?|ergänz)(?![a-zäöüß])|ergänzung(?=\s*:|\s+(?:zu[mr]?|beim?|für|in|im|am)\s)|nachtrag(?=\s*:|\s+(?:zu[mr]?|beim?)\s)|(?:füge?|fügen)(?=.*\s(?:hinzu|ein|dazu)$))"
                       r"(?:\s*:)?(?:\s+(?:noch|bitte|auch|zusätzlich|folgendes))*\s*:?\s*(?P<x>.*)$", _K)
_VERGESSEN = re.compile(_VORN + r"(?:ich\s+habe?\s+(?:noch\s+)?(?:etwas\s+)?vergessen|(?:noch\s+)?(?:etwas\s+)?vergessen(?:\s+habe?\s+ich)?(?:\s+noch)?)\s*(?P<k>[:,.]|(?=\s+(?:beim|bei|zum|zur|noch)\s))\s*(?P<x>\S.*)$", _K)
_BEI_ORT = re.compile(r"^(?:noch\s+)?(?P<p>beim|bei\s+der|bei\s+den|zum|zur|am|im|an\s+der|in\s+der|in\s+den|auf|für\s+(?:das|die|den))\s+(?P<o>(?:(?:rechten?|linken?)\s+)?[A-ZÄÖÜ][\wäöüß.-]*(?:\s+(?:rechts|links))?)"
                      r"(?P<z>\s*[:,]|\s+(?=\S)|$)\s*(?P<x>.*)$")
_ZUSATZ_ORT = re.compile(_VORN + r"(?:noch\s+(?:etwas\s+)?|zusätzlich\s+|außerdem\s+)?(?:beim|bei\s+der|bei\s+den|zum|zur)\s+(?P<o>(?:(?:rechten?|linken?)\s+)?[A-Za-zÄÖÜäöüß-]+)"
                         r"(?P<m>(?:\s*[:,]\s*|\s+)(?:" + _DAZU + r"|gibt\s+es(?:\s+(?:noch|auch|zusätzlich))+|(?:haben\s+wir|sehe?\s+ich|findet\s+sich|zeigt\s+sich|besteht|kommt)(?:\s+(?:noch|auch|zusätzlich|dazu))+)"
                         r"(?:\s+(?:dazu|bitte|etwas))*\s*[:,]?|\s*:)\s*(?P<x>\S.*)$", _K)
_NOCHMAL = r"(?:noch\s?ein\s?mal|noch\s?mals?|nochmals|von\s+vorne?|von\s+neuem|neu)"
_DIKT = r"(?:diktieren|diktiert|diktiere(?:\s+ich)?|machen|beginnen|anfangen|ansagen|befunden|sagen|schreiben)"
_NEU = re.compile(_VORN + r"(?:(?:ich\s+(?:diktiere?|mache?|sage?|befunde)|wir\s+(?:diktieren|machen|befunden))\s+)?(?:den|die|das|dem|der|beim|zum|am|gesamten|ganzen)?\s*(?P<o>(?:(?:ganze[nr]?|gesamte[nr]?|letzten?|rechte[ns]?|linke[ns]?)\s+)?"
                  r"[A-Za-zÄÖÜäöüß-]+(?:\s+(?:rechts|links))?)\s*,?\s+(?:bitte\s+|jetzt\s+)?(?P<n>" + _NOCHMAL + r")(?:\s+(?:bitte|ganz|komplett))*(?P<v>\s+" + _DIKT + r")?(?P<z>\s*[:,.]\s*|\s+|$)(?P<x>.*)$", _K)
_NEU2 = re.compile(_VORN + r"(?:noch\s?ein\s?mal|nochmals?|von\s+vorne)\s*(?:,|bitte)?\s*(?:zum|zur|das|die|den|der|beim)\s+(?P<o>[A-Za-zÄÖÜäöüß-]+(?:\s+(?:rechts|links))?)(?P<v>\s+" + _DIKT + r")?(?P<z>\s*[:,.]\s*|$)(?P<x>.*)$", _K)
_KEIN_NEU = re.compile(r"(?:empfohlen|empfehl|kontroll|indiziert|untersuch|röntgen|durchführ|verlauf|wochen?|monat|tage|aufgetret|abgrenzbar|sichtbar|nachweis|gegenüber|zur\s+vor)", _K)
_ALLES = re.compile(r"^(?:alles|(?:(?:ganze[nr]?|gesamte[nr]?)\s+)?(?:befund|diktat|text)|(?:das\s+)?ganze)$", _K)
_LETZT = re.compile(r"^letzten?\s+(?:satz|sätze)$", _K)
_KORR_ORT = re.compile(r"^\s*(?:(?:und|bitte|ich)\s+)*korrigiere?n?(?:\s+(?:bitte|mich|noch))*\s*[:,]?\s+(?P<p>beim|bei\s+der|bei\s+den|bei|am|an\s+der|im|in\s+der|in\s+den|auf|zum|zur)\s+(?P<r>\S.*)$", _K)
_KEIN_ORT = re.compile(r"^(?:punkt|vorschlag|senf|nummer|nr|ergebnis|satz|\d)", _K)
_BEF_INNEN = re.compile(r"\s*(?:[,;]\s*(?:und\s+|dann\s+|bitte\s+)*|\s(?:und|sowie|dann|bitte)\s+(?:(?:dann|bitte)\s+)*|\s)(?=(?:korrigiere|streiche|ergänze)\s+\S)", _K)
_REGION_BEF = re.compile(r"^(?:(?:beim|zum|im|am)\s+)?(?P<o>[A-ZÄÖÜ][\wäöüß-]*)\s*[:,.]?\s+(?P<b>(?:bitte\s+)?(?:streiche|entferne|lösche|korrigiere|ergänze)\s+\S.*)$")


class Steuer(str):
    """Satz, der nur ausgeführt wird: art „neu_teil“ (ort) – steht nie im Befund."""
    art = ort = ""
    mit = False                                  # der Inhalt folgt im selben Satz (ein gemeinsamer Rückgängig-Schritt)

    @classmethod
    def neu(cls, satz, art, ort, mit=False):
        x = cls(satz)
        x.art, x.ort, x.mit = art, ort, mit
        return x


def fragment(satz):
    """Abgebrochen („Bei.“, „und der“): nur Füllwörter, kein Inhalt."""
    w = re.findall(r"[a-zäöüß]+", (satz or "").lower())
    return bool(w) and len(w) <= 3 and not re.search(r"\d", satz) and all(x in _FRAGMENT for x in w)


STREICHT_MARKE = re.compile(r"^\s*(?:bitte\s+)?(?:streichen?|löschen?|entfernen?)(?:\s+(?:das|dies(?:en|es|e)?|den|die))?(?:\s+(?:markierte[ns]?|text|satz|stelle|markierung|bitte))*\s*[.!]?\s*$", _K)


def befehlssatz(satz):
    return bool(BEFEHLSWORT.match(satz or "")) and not re.match(r"\s*titelsatz", satz, _K)


def inhalt(satz):
    """Befehlssatz ohne Befehlswort – das wird beim Zurückholen geschrieben, nie der Befehl selbst."""
    s = _norm(satz)
    if re.match(r"(?:bitte\s+)?(?:streich|titel|überschrift|rückgängig)", s, _K):
        return ""
    s = re.sub(BEFEHLSWORT.pattern + r"(?:\s+(?:bitte|mich|noch))*\s*[:,]?\s*", "", s, flags=_K)
    return _punkt(s) if re.search(r"\w\w", s) else ""


def _nominativ(x):
    """„gibt es noch einen geringen Erguss“ → „geringer Erguss“."""
    m = re.match(r"einen\s+((?:[a-zäöüß-]+en\s+)*)(?=[A-ZÄÖÜ])", x)
    if m:
        return re.sub(r"en\s", "er ", m.group(1)) + x[m.end():]
    return re.sub(r"^eine?\s+(?=\S)", "", x)


def ergaenzung(satz, titel):
    """„Ergänze beim Thorax: X“, „Beim Thorax noch X“ → „Thorax: X.“ bzw. „X.“; None = keine Ergänzung, "" = unverständlich.
    titel(ort) → True, wenn ort genau eine Untersuchung dieses Falls nennt."""
    s = " ".join((satz or "").split()).strip(" .")
    m = _VERGESSEN.match(s)
    if m:
        s = m.group("x").strip()
        z = _ZUSATZ_ORT.match(s)
        if not z:
            return _mit_ort(re.sub(rf"^{_DAZU}\s+", "", s, flags=_K), titel)
    m = _ERG_VORN.match(s)
    if m:
        x = re.sub(r"\s+(?:hinzu|ein|dazu)$", "", m.group("x"), flags=_K) if re.match(r".*?\bfüge", s, _K) else m.group("x")
        x = x.strip(" ,:")
        return _mit_ort(x, titel) if re.search(r"\w\w", x) else ""
    m = _ZUSATZ_ORT.match(s)
    if m and titel(m.group("o")) and not _WEITERHIN.match(m.group("x")):
        x = m.group("x")
        return f"{_ort(m.group('o'))}: {_punkt(_nominativ(x) if re.search('gibt|haben|seh|find|zeigt|besteht', m.group('m'), _K) else x)}"
    return None


def _ort(o):
    o = re.sub(r"^(?:rechte[nrsm]?|linke[nrsm]?)\s+", "", o.strip(), flags=_K)
    return o[:1].upper() + o[1:]


def _mit_ort(x, titel):
    m = _BEI_ORT.match(x)
    if m and re.match(r"ergebnis$", m.group("o"), _K):
        return "Ergebnis: " + _punkt(m.group("x")) if m.group("x") else ""
    if m and m.group("x") and titel(m.group("o")):
        y = re.sub(rf"^{_DAZU}\s*[:,]?\s+", "", m.group("x"), flags=_K)
        return f"{_ort(m.group('o'))}: {_punkt(y)}"
    if m and m.group("x") and ":" in m.group("z"):         # Ort im Körper („beim Thenarast: Narbe“): bleibt im Satz
        return _punkt(re.sub(r"\s*:\s*", " ", x, count=1))
    return _punkt(re.sub(rf"^{_DAZU}\s*[:,]?\s+", "", x, flags=_K))


def neudiktat(satz, titel):
    """„Das Knie noch einmal: X“ → (Ort, "X." oder ""), sonst None. Ort "*" = ganzer Befund, "-1" = letzter Satz."""
    s = " ".join((satz or "").split()).strip(" .")
    m = _NEU.match(s) or _NEU2.match(s)
    if not m:
        return None
    o, x, v = m.group("o"), m.group("x").strip(), m.group("v")
    alles, letzt = _ALLES.match(o), _LETZT.match(o)
    if not (alles or letzt or titel(o)):
        if not (o[:1].isupper() and (v or not x or ":" in m.group("z")) and not re.match(r"neu$", m.groupdict().get("n") or "", _K)):
            return None
    if x and not v and not re.search(r"[:,.]", m.group("z")) and _KEIN_NEU.search(x):
        return None                                    # „Das Knie nochmals in 6 Wochen kontrollieren“
    if re.match(r"neu$", m.groupdict().get("n") or "", _K) and x and not v and not re.search(r"[:.]", m.group("z")):
        return None                                    # „Der Erguss neu aufgetreten“, „Knie neu dislozierte Fraktur“
    if re.match(r"ordnen\b", x, _K):
        return None
    return ("*" if alles else "-1" if letzt else re.sub(r"\s+(?:rechts|links)$", "", _ort(o))), _punkt(x)


def ort_korrektur(satz):
    """„Korrigiere beim Thenarast: medialer Anteil“ → [(Ort, Neues)], wahrscheinlichste zuerst; [] = keine."""
    m = _KORR_ORT.match(_norm(satz))
    if not m or _KEIN_ORT.match(m.group("r")) or re.search(r"\s(?:durch|statt|anstatt|anstelle)\s", m.group("r"), _K):
        return []
    r = m.group("r")
    k = re.match(r"^([^:,]{3,60}?)\s*[:,]\s*(\S.*)$", r)
    if k:
        return [(k.group(1), k.group(2))]
    w = r.split()
    return [(" ".join(w[:n]), " ".join(w[n:])) for n in range(min(3, len(w) - 1), 0, -1) if re.search(r"[A-ZÄÖÜ]", " ".join(w[:n]))]


def korrektur_bei(satz):
    """„Korrigiere beim/bei …“ nennt immer einen Ort; bei „im/am …“ kann es auch der neue Ort sein („im Karpalkanal“)."""
    m = _KORR_ORT.match(_norm(satz))
    return bool(m and re.match(r"bei", m.group("p"), _K) and ort_korrektur(satz))


def _einzeln(s, befehl):
    """Mehrere Befehle in einem Satz bzw. „Thorax entferne die …“ → je Befehl ein Satz."""
    m = _REGION_BEF.match(s)
    if m and (befehl(m.group("b")) is not None or streichen(m.group("b"))) and not befehlssatz(m.group("o")):
        s = m.group("b")
    teile = [x for x in _BEF_INNEN.split(s) if x and x.strip()]
    if len(teile) < 2 or re.match(r"\s*(?:notiz|titel|überschrift)\b", s, _K):
        return [s]
    return [_punkt(x) for x in teile]


def umschreiben(liste, befehl, nerv=False, titel=None, folge=None):
    """Diktierte Sätze → Sätze, in denen Anweisungen in der Form stehen, die nur_befund ausführt; Angaben stehen als eigener Satz.
    befehl: vorhandene Befehlserkennung (was sie kennt, bleibt). titel(ort): nennt ort genau eine Untersuchung des Falls?
    folge: Merkliste [Ort] – nach „Das Knie noch einmal.“ gehört der nächste Satz dorthin."""
    titel = titel or (lambda _o: False)
    folge = folge if folge is not None else []
    vor = []
    for s in liste:
        vor += _einzeln(s, befehl)
    out = []
    for s in vor:
        b = befehl(s)
        n = neudiktat(s, titel) if b is None else None
        if n is not None:
            out.append(Steuer.neu(s, "neu_teil", n[0], bool(n[1])))
            folge[:] = [n[0]] if titel(n[0]) else []
            if not n[1]:
                continue
            s, b = n[1], None
        elif (b is None or b.art in ("ersetzen", "statt")) and not korrektur_bei(s):
            e = ergaenzung(s, titel) if b is None else None
            if e:
                folge[:] = []
                s = e
        if folge and b is None and not befehlssatz(s) and not fragment(s):
            s = s if re.match(r"[^:.]{2,40}:\s", s) else f"{folge[0]}: {s}"
            folge[:] = []
        out += _anweisungen([s], befehl, nerv)
    return out


def _anweisungen(liste, befehl, nerv=False):
    """Angaben, „ins Ergebnis kommt …“, „bitte streichen“ (kaiscribe-nerven-diagnose-n3)."""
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
            if s and (befehlssatz(s) or angabe(s) is not None or any(_NICHT.match(_norm(x)) for x in _teile(s)) or ergebnis(s) or streichen(s) or re.search(r"(?:^|\s)(?:ins|im)\s+ergebnis\s+(?:kommt|kommen|schreib)", s, _K)):
                out.append(s)
    return list(dict.fromkeys(out))
