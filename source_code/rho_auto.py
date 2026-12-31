"""kaiscribe-rho-immer-automatisch-n1 (Georg Riegler 31.12.2026: „Ändere meine Regel Rho muss immer überall automatisch in
die Diktate rein. Bis auf Widerruf“; hebt seine Regel vom 18.11.2026, RH 57, auf: KaiScribe setzte Rho nur ein, wenn der Arzt
es diktierte).

Geändert ist nur das WIE: der Rho-Schlussbefund kommt von selbst. WANN bleibt die EINE Rho-Regel (befund_regeln.rho_regel =
ris-mods ibl/rho_regel.py): Score ≥ 7 UND LWS/BWS UND sicher keine Knochendichte (DEXA) in den letzten 2 Jahren.
Beleg dafür ist die Zeile „Rho: Score 8/10 an der LWS …“ der Ablage X:\\KaiScribe\\Daten\\senf\\<nr>.json – sie wird nur
geschrieben, wenn die ganze Regel laut CAS erfüllt ist (rho_sc.sc_entscheid). Fehlt sie (kein Rho, DEXA < 2 Jahre, DEXA-Stand
unbekannt, Bericht noch nicht da) → kein Text; ein späterer Bericht kommt über den Formatierer am Schreibplatz.
Wortlaut: der von Georg freigegebene Schlussbefund (befund_regeln.RHO_BEFUND/RHO_ERGEBNIS), nie der Entwurf des Abholers.

Nie doppelt: selbst diktiertes Rho gewinnt. Gestrichen (von Hand oder „kein Rho“) → kommt nicht wieder; die Merkdatei
X:\\KaiScribe\\Daten\\rho_satz\\<nr>.txt hält auch den Formatierer davon ab (befund_format.rho_merk_da).
Widerruf ohne neue Version: X:\\KaiScribe\\Daten\\rho_automatisch.json mit {"modus": "aus"} → Stand wie bis 30.12.2026."""
import json
import os
import re
import threading
import time

import befund_regeln as br

DATEI_STANDARD = "X:\\KaiScribe\\Daten\\rho_automatisch.json"
MERK_ORDNER_STANDARD = "X:\\KaiScribe\\Daten\\rho_satz"
AN = True                       # Georg 31.12.2026, bis auf Widerruf
_zentral_aus = False
_erledigt = False               # EXE: offener Fall hat schon eine Merkdatei (Text war da oder wurde gestrichen)
_AUS = ("aus", "nein", "0", "false")

_ZEILE = re.compile(r"^(?:RH\s*\d*\s*·\s*)?Rho\s*:\s*Score\s*(\d{1,2})\s*/\s*10(?:\s+an\s+der\s+(LWS|BWS)\b)?", re.I)
_KOPF = f"## {br.RHO_TITEL}"


def schalter_lesen(pfad, oeffnen=open):
    """Zentrale Datei lesen (beim Öffnen eines Falls). Nur ein lesbares „aus“ schaltet ab; fehlend/kaputt → an."""
    global _zentral_aus
    aus = False
    p = str(pfad or "").strip()
    if p and p.lower() not in ("aus", "-", "0", "nein"):
        try:
            with oeffnen(p, encoding="utf-8-sig") as f:
                d = json.load(f)
            w = d.get("modus") if isinstance(d, dict) else None
            aus = w is False or str(w).strip().lower() in _AUS
        except (OSError, ValueError):
            aus = False
    _zentral_aus = aus
    return not aus


def an():
    return AN and not _zentral_aus


def merk_da(nr, ordner=MERK_ORDNER_STANDARD):
    n = str(nr or "").strip()
    try:
        return bool(re.fullmatch(r"\d{3,12}", n) and ordner and str(ordner).lower() != "aus"
                    and os.path.exists(os.path.join(ordner, n + ".txt")))
    except OSError:
        return False


def fall_oeffnen(nr, datei=DATEI_STANDARD, ordner=MERK_ORDNER_STANDARD):
    """EXE, beim Öffnen eines Falls: zentraler Schalter und Merkdatei (gestrichen bleibt gestrichen). → eingeschaltet?"""
    global _erledigt
    _erledigt = merk_da(nr, ordner)
    return schalter_lesen(datei)


def beleg(senf):
    """Senf-Ablage (dict) → höchster Rho-Score mit erfüllter Regel (int) oder None."""
    if not isinstance(senf, dict):
        return None
    zeilen = [str(z) for z in senf.get("zeilen") or []]
    e = senf.get("eintraege")
    for x in (e.values() if isinstance(e, dict) else e if isinstance(e, list) else []):
        if isinstance(x, dict):
            zeilen += [str(a.get("text") or "") for a in x.get("abgleich") or [] if isinstance(a, dict)]
            zeilen += [str(z) for z in x.get("zeilen") or [] if isinstance(z, str)]
    n = [int(m.group(1)) for m in (_ZEILE.match(" ".join(z.split())) for z in zeilen) if m]
    n = [x for x in n if br.RHO_AB <= x <= 10]
    return max(n) if n else None


def dexa(cas):
    """DEXA-Leistung im selben Auftrag sperrt (wie beim diktierten Rho)."""
    return "gesperrt" if cas is not None and (
        getattr(cas, "dexa", None) or any("dexa" in (getattr(x, "regionen", None) or ()) for x in getattr(cas, "alle", None) or [])
    ) else "frei"


def score_fuer(senf, cas=None):
    """Score, wenn KaiScribe den Text von selbst einsetzen darf, sonst None."""
    return beleg(senf) if an() and not _erledigt and dexa(cas) == "frei" else None


def _grenzen(zeilen):
    a = next((i for i, z in enumerate(zeilen) if z.strip() == _KOPF), None)
    if a is None:
        return None
    e = a + 1
    while e < len(zeilen) and not (zeilen[e].strip().startswith("## ")
                                   and zeilen[e].strip()[3:].strip().lower().rstrip(":") not in ("befund", "ergebnis")):
        e += 1
    return a, e


def abtrennen(report):
    """→ (Befund ohne Rho-Schlussbefund, der Schlussbefund wörtlich oder '')."""
    zeilen = (report or "").split("\n")
    g = _grenzen(zeilen)
    if g is None:
        return report, ""
    a, e = g
    rest = re.sub(r"\n{4,}", "\n\n\n", "\n".join(zeilen[:a] + zeilen[e:]).strip())
    return rest, "\n".join(zeilen[a:e]).strip()


def einsetzen(report, score, diktat=""):
    """Schlussbefund ans Ende + „Osteopenischer Knochenaspekt.“ statt des Normalsatzes; Regel nicht erfüllt (keine LWS/BWS im
    Befund) oder schon ein Rho-Teil da → unverändert."""
    if not score or not (report or "").strip() or _KOPF in report or br.RHO_ERGEBNIS in report:
        return report
    neu, grund = br.rho_regel_anwenden(br.rho_einfuegen(report, str(score)), "frei")
    return report if grund else br.osteopen_ersetzen(neu, diktat)[0]


# ── gesprochen: „kein Rho“, „Rho streichen“, „ohne Knochendichtescreening“ ──
_NAME = (r"(?:rho|ro|roh|row|(?:knochendichte|knochen|rho)[\s-]?screening|dexa[\s-]?empfehlung)(?![\w])"
         r"(?:[\s-]*(?:score|text|satz|absatz|baustein|befund|teil)(?!\w))*")
_FUELL = (r"(?:(?:bitte|den|das|die|der|dem|mit|zum|zur|vom|von|opportunistische[sn]?|automatische[sn]?|text|satz|absatz|"
          r"baustein|befund|teil)\s+)*")
_WEG = r"(?:streichen|löschen|entfernen|weglassen|weg|raus|herausnehmen|rausnehmen|nicht\s+(?:einsetzen|einfügen|dazu))"
_STREICH = re.compile(rf"(?<![\w-])(?:{_FUELL}(?:streich\w*|lösch\w*|entfern\w*|kein\w*|ohne|weg\s+mit)\s+{_FUELL}{_NAME}"
                      rf"(?:\s+(?:bitte\s+)?{_WEG}(?!\w))?|{_FUELL}{_NAME}\s+(?:bitte\s+)?{_WEG}(?!\w))\s*[.,;]?", re.I)
_ZURUECK = re.compile(r"^\s*(?:(?:das\s+)?(?:bitte\s+)?(?:mach\w*\s+)?(?:das\s+)?rückgängig(?:\s+machen)?|zurück)\s*[.!]?\s*$", re.I)


def ansagen(ereignisse):
    """→ (Ereignisse ohne Streich-Ansage, gestrichen?, danach selbst diktiert?)."""
    out, weg, dikt, nur = [], False, False, []
    for e in ereignisse or []:
        t = (e or {}).get("text")
        if not isinstance(t, str) or not t.strip():
            out.append(e)
            continue
        if nur and _ZURUECK.match(t):            # „kein Rho“ – „rückgängig“
            weg, dikt, vor = nur.pop()
            out[:] = vor
            continue
        rest = _STREICH.sub(" ", t)
        if rest != t:
            vor = (weg, dikt, list(out))
            weg, dikt = True, False
            out = ohne_diktiert(out)[0]
            rest = " ".join(rest.split()).strip(" ,;")
            if not re.search(r"\w", rest):
                nur.append(vor)
                continue
            e = dict(e, text=rest)
            t = rest
        nur = []
        if br.rho_erkennen(t)[2]:
            weg, dikt = False, True
        out.append(e)
    return out, weg, dikt


def ohne_diktiert(ereignisse):
    """„Rho 8“ aus den Diktat-Abschnitten nehmen (den ganzen Text setzt KaiScribe) → (Ereignisse, zuletzt diktierter Score)."""
    out, score, leer = [], "", False
    for e in ereignisse or []:
        t = (e or {}).get("text")
        if isinstance(t, str):
            if leer and _ZURUECK.match(t):       # „Rho 8“ – „rückgängig“: beide erledigt
                leer = False
                continue
            rest, z, da = br.rho_erkennen(t)
            leer = False
            if da:
                score = z or score
                if rest == t or not re.search(r"\w", rest):
                    leer = True
                    continue
                e = dict(e, text=rest)
        out.append(e)
    return out, score


class Lauf:
    """Was eine Berechnung über Rho weiß (None = nichts zu tun)."""

    def __init__(self, score, block, gestrichen, diktiert, hand):
        self.score, self.block, self.gestrichen, self.diktiert, self.hand = score, block, gestrichen, diktiert, hand

    def anwenden(self, report, diktat=""):
        if not (report or "").strip():
            return report
        if self.gestrichen:
            ohne, da = abtrennen(report)
            return ohne if da else report
        if _KOPF in report or self.diktiert:                 # selbst diktiert gewinnt (auch wenn seine Zahl keinen Text ergibt)
            return report
        if self.block:                                       # stand schon im Feld (evtl. vom Arzt geändert) → wörtlich zurück
            neu = br.befunde_zusammenfuegen([report, self.block])
            return neu if self.hand else br.osteopen_ersetzen(neu, diktat)[0]
        return report if self.hand else einsetzen(report, self.score, diktat)


_OSTEOPEN = re.compile(r"(?<![\w-])osteopenischer Knochenaspekt\.", re.I)
_NORMAL = "Mineralgehalt und Knochenstruktur sind regelrecht."


def vorbereiten(intern, ereignisse, hand=False, senf=None, cas=None):
    """Vor dem Rechnen → (intern ohne Rho-Teil, Ereignisse ohne Streich-Ansage, Lauf|None). KI und Regeln sehen den
    Schlussbefund nie. hand = intern ist der von Hand geänderte Stand: fehlt der Rho-Teil dort, hat ihn der Arzt gestrichen."""
    if not an():
        return intern, ereignisse, None
    evs, weg, dikt = ansagen(ereignisse)
    score = score_fuer(senf, cas)
    if not weg and score is None and not (_erledigt and beleg(senf)):
        return intern, ereignisse, None                      # kein Beleg: alles wie bisher
    ohne, block = abtrennen(intern)
    if dikt and score is not None:                           # selbst diktiert: seine Zahl gilt, ein Text am Ende statt „Rho 8.“
        rest, z = ohne_diktiert(evs)
        if not z or br.RHO_AB <= int(z) <= 10:
            evs, ereignisse, dikt, score = rest, rest, False, int(z) if z else score
    if weg and block:                                        # mit dem Rho-Teil geht auch sein Satz in der Beschreibung
        ohne = _OSTEOPEN.sub(lambda m: _NORMAL if m.group(0)[0] == "O" else _NORMAL[0].lower() + _NORMAL[1:], ohne)
    return ohne, (evs if weg else ereignisse), Lauf(score, block, weg, dikt, hand)


# ── SpeechMagic-Fenster ──
SM_TITEL = br.RHO_TITEL + ":"


def sm_block(score):
    s = f"Der Score von {score} (Skala 1–10) zeigt"
    return [SM_TITEL, br.RHO_BEFUND.format(score=s), f"Ergebnis: {br.RHO_ERGEBNIS}"]


_SM_DA = re.compile(r"Knochendichtescreening|(?<![\w-])(?:Rho|Roh)(?:[\s-]*Score)?(?:\s+von)?\s*:?\s*\d{1,2}(?!\d)", re.I)


def sm_art(senf, text="", bekannt=(), weg=False):
    """→ (Kurzangabe ersetzen?, Zeilen des Schlussbefunds). text = Diktat im Fenster: selbst diktiertes Rho gewinnt.
    bekannt = schon eingefügte Zeilen (dann ist der Text im Fenster unser eigener). weg = gestrichen/schon erledigt."""
    score = beleg(senf) if an() else None
    if score is None:
        return False, []
    if weg:
        return True, []
    t = str(text or "")
    if SM_TITEL not in bekannt and SM_TITEL not in t and _SM_DA.search(t):
        return False, []
    return True, sm_block(score)


_KURZSATZ = re.compile(r"(?:(?<=[.:·])\s+|^)Rho-Score\s*:?\s*\d{1,2}(?:\s*/\s*10)?[^.]*(?:\.|$)")


def ohne_kurzsatz(t):
    """Eigener Satz „Rho-Score 8/10, Abklärung mittels DEXA empfohlen.“ im Ergebnis des Vorschlags → weg (der
    Schlussbefund sagt es ganz)."""
    return _KURZSATZ.sub("", str(t or "")).rstrip() if "Rho-Score" in str(t or "") else str(t or "")


def sm_ohne_rho(d):
    """Kopie der Ablage ohne ihre Rho-Zeilen."""
    def rein(zs):
        aus = []
        for z in zs or []:
            t = str(z.get("text") if isinstance(z, dict) else z)
            if _ZEILE.match(" ".join(t.split())):
                continue
            neu = ohne_kurzsatz(t)
            if neu != t:
                if not neu or re.search(r"(?:Befund|Ergebnis)\s*:\s*$", neu):
                    continue                                 # Zeile bestand nur aus der Kurzangabe
                z = dict(z, text=neu) if isinstance(z, dict) else neu
            aus.append(z)
        return aus

    def eintrag(x):
        return dict(x, **{k: rein(x[k]) for k in ("zeilen", "abgleich") if isinstance(x.get(k), list)}) if isinstance(x, dict) else x
    d = eintrag(d)
    e = d.get("eintraege")
    if isinstance(e, dict):
        d["eintraege"] = {k: eintrag(x) for k, x in e.items()}
    elif isinstance(e, list):
        d["eintraege"] = [eintrag(x) for x in e]
    return d


def sm_anhaengen(zeilen, block):
    """Schlussbefund ganz ans Ende; Leerzeile davor nur im Aufbau mehrerer Untersuchungen (dort trennt sie die Blöcke)."""
    if not block:
        return zeilen
    return list(zeilen) + ([""] if any(not str(z).strip() for z in zeilen) else []) + block


def sm_gestrichen(text, bekannt):
    """Rho-Text fehlt im Fenster, der übrige Vorschlag steht noch → der Arzt hat ihn gestrichen."""
    da = {" ".join(z.split()) for z in str(text or "").replace("\r", "\n").split("\n") if z.strip()}
    if SM_TITEL in da or br.RHO_TITEL in str(text or "") or br.RHO_ERGEBNIS in str(text or ""):
        return False
    return any(" ".join(str(z).split()) in da for z in bekannt
               if len(str(z)) > 15 and not str(z).startswith("[") and "Knochendichte" not in str(z))


# ── Merkdatei: gestrichen bleibt gestrichen, auch am Schreibplatz ──
def merken(nr, ordner=MERK_ORDNER_STANDARD, log=None):
    """Merkdatei wie der Formatierer (rho_merk_schreiben): nur Diktatnummer, Zeit, PC. Wirft nie. → geschrieben?"""
    n = str(nr or "").strip()
    if not re.fullmatch(r"\d{3,12}", n) or not ordner or str(ordner).lower() == "aus":
        return False
    try:
        if not os.path.isdir(os.path.dirname(os.path.normpath(ordner))):
            return False                                     # Laufwerk nicht da (anderer PC, Test)
        os.makedirs(ordner, exist_ok=True)
        with open(os.path.join(ordner, n + ".txt"), "w", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + os.environ.get("COMPUTERNAME", "pc") + "\n")
        return True
    except OSError as e:
        if log:
            log(f"[RHO] {n}: Merkdatei nicht schreibbar ({type(e).__name__})")
        return False


def merken_hintergrund(nr, ordner=MERK_ORDNER_STANDARD, log=None):
    t = threading.Thread(target=merken, args=(nr, ordner, log), daemon=True)
    t.start()
    return t
