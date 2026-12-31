"""befund-gliederung-mehrere-regionen-n1 (Peter 22.12.2026, RH 64 „bitte solche Befunde besser strukturieren“): Aufbau des
Vorschlagstexts bei MEHREREN Untersuchungen – für SpeechMagic (sm_einfuegen.senf_zeilen) und das Vorschlags-Feld
(senf_anzeige.anzeige) dieselbe Stufe hinter senf_anzeige.gliederung. Rein mechanisch, ohne Modell, ohne Tk/Windows.

  ⚠ Prüfen: …                        alle ⚠-Zeilen wörtlich, oben
  <Leerzeile>
  Röntgen der LWS in 2 Ebenen:       je Untersuchung: Titel, Befund, (Nebenbefund), Ergebnis – keine Leerzeile darin
  Befund: …                          IB-Lab-Befundsätze der Untersuchung wörtlich vorn
  Ergebnis:                          ein Punkt je Aussage, nummeriert; nur ein Punkt → „Ergebnis: …“
  1. …
  <Leerzeile>
  Röntgen des Beckens:
  …
  Vergleich: …                       nur mit Voraufnahme

Regeln: nie ein Satz verloren; nie schärfer als der Befund (Teile mit „Verdacht/fraglich/DD/kein …“ werden nie zerlegt,
„geringe X, Y“ bleibt zusammen); eine im Befund genannte Diagnose, die im Ergebnis fehlt, kommt wörtlich dazu; Rho nur
einmal im LWS-/BWS-Ergebnis, ohne Prozentwerte; „ohne Voraufnahme“ entfällt. Ein-Untersuchungs-Fälle laufen NICHT hier durch.
"""
import re

import senf_anzeige as _senf
from befund_regeln import RHO_TITEL

ERGEBNIS_KOPF = "Ergebnis:"
_LABEL = re.compile(r"^(Befund|Ergebnis|Nebenbefund)\s*:\s*", re.I)
NUMMER = re.compile(r"^\s*\d{1,2}\.\s+(?=\S)")
_OHNE_VORAUFNAHME = re.compile(r"^Vergleich\s*:\s*(?:ohne|keine)\s+Vor(?:aufnahme|untersuchung)\w*\.?$", re.I)
_RHO_ZEILE = re.compile(r"^Rho\s*:\s*Score\s*(\d{1,2})\s*/\s*10(?:\s+an\s+der\s+(LWS|BWS)\b)?", re.I)
_RHO_SATZ = re.compile(r"\bRho-Score\s*\d{1,2}\s*/\s*10\b", re.I)
_RHO_EMPFEHLUNG = re.compile(r"\bDEXA\)?\s+empfohlen", re.I)
_RHO_REGION = {"lws": re.compile(r"\blws\b|lenden", re.I), "bws": re.compile(r"\bbws\b|brustwirbel", re.I)}
_MODUL_ZEILE = re.compile(r"^IB\s*Lab\s*:\s*(FROG|LAMA|SQUIRREL|PANDA|HIPPO|KOALA)\s+(?=\S)")
# Hinweis zur Messung statt Befund („Patientenalter außerhalb der Herstellergrenze – Messwert…“) → nie in Befund/Ergebnis
_NUR_HINWEIS = re.compile(r"Herstellergrenze|Patientenalter|\bMesswert|\bIB\s*Lab\b|nicht (?:auswertbar|messbar)", re.I)
_OHNE_VOR_KLAMMER = re.compile(r"\s*\((?:Vergleich:\s*)?ohne Voraufnahme\)", re.I)
_SONST = re.compile(r"^sonst(?:ige[srn]?)?\b", re.I)

# ── Ergebnis zerlegen ──
# Unsicheres/Verneintes nie zerlegen: „Verdacht auf X, Y“ → „Y“ allein wäre schärfer als der Befund
_VORBEHALT = re.compile(r"\bVerdacht|\bV\.\s?a\.|\bDD\b|differen[tz]ial|\bfraglich|\bmöglich|am ehesten|vermutlich|wahrscheinlich|"
                        r"\bkein\w*\b|\bohne\b|\bnicht\b|ausschlu(?:ss|ß)|suspekt|verdächtig|\bZ\.\s?n\.|Zustand nach|\bStatus nach|"
                        r"\bHinweis|\bZeichen\b|\bunverändert|vergleich|\bbzw\b|\boder\b|\bprogredient|\bstationär|\bneu\b", re.I)
_SEITE = r"(?:rechts|links|beidseits|bds|re|li)"
_SEITE_ENDE = re.compile(rf"\b{_SEITE}\.?\s*$", re.I)
_SEITE_DRIN = re.compile(rf"\b{_SEITE}\b|\b(?:recht|link)e[rsnm]?\b", re.I)
_EIGENSCHAFT_VORN = re.compile(r"^(?:[A-ZÄÖÜ]?[a-zäöüß-]+(?:e|er|es|en|em)|Gering|Mäßig|Leicht|Deutlich)\s", re.UNICODE)


def _punkt(s):
    s = " ".join(str(s or "").split())
    return s if not s or s[-1] in ".!?…:" else s + "."


_ABK_ENDE = re.compile(r"(?:^|[\s(])(?:[^\W\d_]|St|Dr|inkl|max|min|vgl|sog|Proc|Lig|Art|Gr|prox|dist|lat|med|ant|post)\.$", re.I)


# „… L2 versus L3. Flachbogig …“, „Rho-Score 8/10. Coxarthrose …“: Satzende nach einer Höhe/einem Grad (saetze_teilen trennt
# hinter einer Ziffer nie, wegen „5. Zehe“)
_NACH_ZAHL = re.compile(r"((?:\b(?:L|S|C|Th|BWK|LWK|HWK|SWK|KL|Grad|Typ|ACR)\s?|/)\d{1,2}\.)\s+(?=[A-ZÄÖÜ])")


def satz_liste(t):
    """senf_anzeige.saetze_teilen, aber „Z. n. Osteosynthese“, „V. a. Fraktur“, „St. p.“ bleiben ein Satz (im Zweifel
    zusammen)."""
    out = []
    for s in [y for x in _senf.saetze_teilen(t) for y in _NACH_ZAHL.sub(r"\1\n", x).split("\n")]:
        if out and _ABK_ENDE.search(out[-1]):
            out[-1] += " " + s
        else:
            out.append(s)
    return out


def _gross(s):
    return s[:1].upper() + s[1:]


def ergebnis_punkte(text):
    """Ergebnistext („Osteochondrosis L4/5 und L5/S1, Spondylarthrosen …“) → [Punkt, …], Wortlaut wörtlich. Getrennt wird
    an Sätzen und an Kommas, hinter denen sicher eine eigene Aussage steht (normalgeruest.ergebnis_einheiten, dieselbe
    Regel wie im KaiScribe-Befund) – unsicher → bleibt zusammen."""
    out = []
    for satz in satz_liste(text):
        satz = NUMMER.sub("", satz).strip()
        if not satz:
            continue
        teile = [satz]
        if "," in satz and not _VORBEHALT.search(satz) and not _RHO_SATZ.search(satz):
            try:
                from normalgeruest import ergebnis_einheiten
                teile = list(ergebnis_einheiten(satz)) or [satz]
            except Exception:                        # noqa: BLE001 – ohne Zerlegen bleibt der Satz ein Punkt
                teile = [satz]
        if len(teile) > 1:
            if _SEITE_ENDE.search(teile[-1].rstrip(" .")) and not all(_SEITE_DRIN.search(t) for t in teile[:-1]):
                teile = [satz]                       # „Coxarthrose, Fersensporn beidseits“: die Seite gilt evtl. für alle
            elif _EIGENSCHAFT_VORN.match(teile[0]) and any(not _EIGENSCHAFT_VORN.match(t) for t in _klein_vorn(satz, teile)):
                teile = [satz]                       # „Geringe Spondylose, Osteochondrose“: „geringe“ gilt evtl. für beide
        out += [_punkt(_gross(t.strip())) for t in teile if t.strip()]
    return out


def _klein_vorn(satz, teile):
    """Teile ab dem zweiten so, wie sie im Satz stehen (ergebnis_einheiten schreibt den Anfang groß) – nur mit
    Eigenschaftswort vorn („geringe …“, klein geschrieben) sind sie sicher eigenständig neben „Geringe …“."""
    out = []
    for t in teile[1:]:
        kern = t.rstrip(". ")
        out.append(kern if kern in satz else kern[:1].lower() + kern[1:])
    return [k if k[:1].islower() else "" for k in out]


# ── Diagnosen, die im Befund stehen und im Ergebnis fehlen ──
_DIAGNOSE = re.compile(r"[\wäöüßÄÖÜ-]*(?:arthros(?:en?|is)|arthrosezeichen|chondros(?:en?|is)|spondylos(?:en?|is)|listhes(?:en?|is)|skolios(?:en?|is)|"
                       r"frakturen?|infraktion|luxation(?:en)?|spornbildung|sporn|sporne|schiefstand|fehlstellung(?:en)?|"
                       r"dysplasien?|nekrosen?|ergu(?:ss|ß)|ergüsse|kyphos(?:en?|is)|osteoporos(?:en?|is)|osteopenien?|arthritis|"
                       r"tendinos(?:en?|is)|kalkschulter|sinterung|valgus|varus|planus|cavus|plattfuß|senkfuß|spreizfuß|"
                       r"infiltrate?|pneumothorax|kardiomegalie|raumforderung(?:en)?|metastasen?)(?![\wäöüß])", re.I)
_VERNEINT = re.compile(r"\bkein\w*\b|\bohne\b|\bnicht\b|unauffällig|regelrecht|\bnormal|altersentsprechend|ausgeschlossen", re.I)
_MESSWERT = re.compile(r"\d\s*(?:°|mm\b)")


def _stamm(w):
    w = w.lower().replace("ß", "ss").strip("-")
    w = re.sub(r"zeichen$", "", w)
    w = re.sub(r"ergüsse$", "erguss", w)
    return re.sub(r"(?:en|is|es|e|n|s)$", "", w) if not w.endswith("ss") else w


def _diagnosen(t):
    return {_stamm(m.group(0)) for m in _DIAGNOSE.finditer(t)}


def _gruppen(t):
    return {i for i, (a, b) in enumerate(_senf._FEHL) if a.search(t) or b.search(t)}


def _gedeckt(satz, punkte):
    """Nennt das Ergebnis schon eine Diagnose dieses Befundsatzes (Wortstamm oder gleiche Fehlstellungs-Gruppe)?"""
    erg = " ".join(punkte)
    da, neu = _diagnosen(erg), _diagnosen(satz)
    if any(a == b or a.endswith(b) or b.endswith(a) for a in da for b in neu):
        return True
    return bool(_gruppen(satz) & _gruppen(erg)) or _norm(satz) in {_norm(p) for p in punkte}


def _norm(t):
    return re.sub(r"\s*\([^()]*\)", "", " ".join(str(t or "").split())).strip().rstrip(" .").lower()


def fehlende_diagnosen(befund, punkte, gemischt=False):
    """Befundsätze mit einer Diagnose, die im Ergebnis fehlt → wörtlich als Punkte (nie schärfer). Verneintes, Fragen und
    – bei von der VM gemischten HIPPO/KOALA-Messwerten – Sätze mit Messwert (Bagatellen) nie."""
    out = []
    for s in satz_liste(befund):
        if not _diagnosen(s) or _VERNEINT.search(s) or s.endswith("?") or "fragestellung" in s.lower() or _senf.ibl_bagatelle("hippo", s) \
                or _SONST.match(s) or (gemischt and _MESSWERT.search(s)):
            continue
        if not _gedeckt(s, punkte + out):
            out.append(_punkt(s))
    return out


# ── Aufbau ──
def _bloecke(teile, text_fn):
    warn, vergl, sammel, bl, cur, im_sammel = [], [], [], [], None, False
    for art, x in teile:
        if art == "warnung":
            warn.append(text_fn(x))
        elif art == "vergleich":
            vergl.append(text_fn(x))
        elif art == "sammel":
            im_sammel = True
        elif art == "status":
            cur, im_sammel = {"name": x[0], "wort": x[1], "zeilen": []}, False
            bl.append(cur)
        elif art in ("titel", "titel_leer"):
            cur, im_sammel = {"name": x, "wort": None, "zeilen": []}, False
            bl.append(cur)
        elif im_sammel:
            sammel.append(text_fn(x))
        else:
            if cur is None:
                cur = {"name": "", "wort": None, "zeilen": []}
                bl.append(cur)
            cur["zeilen"].append(text_fn(x))
    return warn, bl, sammel, vergl


def mehrere(teile):
    """Mehr als eine benannte Untersuchung in der Gliederung? Nur dann gilt der neue Aufbau."""
    namen = [x[0] if art == "status" else x for art, x in teile if art in ("status", "titel", "titel_leer")]
    return len({n for n in namen if n}) >= 2


def gilt(teile, d):
    """Neuer Aufbau? Mehrere Untersuchungs-Blöcke – oder ein gemeinsamer Block für mehrere Röntgen-Untersuchungen
    („Röntgen der LWS … und Röntgen des Beckens:“, die VM hat nur einen Text dafür geschrieben)."""
    return mehrere(teile) or gemeinsam(d) and any(art in ("status", "titel", "titel_leer") for art, _ in teile)


def gemeinsam(d):
    """Mehrere CAS-Untersuchungen in einem Röntgen-Eintrag der Ablage."""
    try:
        return any(str(e.get("art") or "") == "Röntgen" and len({k.lower() for k in _senf._kuerzel(e.get("untersuchung"))}) >= 2
                   for e in _senf._faelle(d))
    except Exception:                               # noqa: BLE001
        return False


def _befund_vorn(zeilen, saetze):
    """IB-Lab-Befundsätze wörtlich vorn in die Befundzeile; was dort schon wörtlich steht, nicht noch einmal."""
    da = {_norm(s) for z in zeilen for s in satz_liste(_LABEL.sub("", z))}
    neu = [_punkt(s) for s in saetze if s and _norm(s) not in da]
    if not neu:
        return zeilen
    vorn = " ".join(neu)
    i = next((i for i, z in enumerate(zeilen) if re.match(r"Befund\s*:", z, re.I)), None)
    if i is not None:
        return zeilen[:i] + ["Befund: " + vorn + " " + _LABEL.sub("", zeilen[i])] + zeilen[i + 1:]
    i = next((i for i, z in enumerate(zeilen) if not _LABEL.match(z)), None)
    if i is not None and re.match(r"(?:sonst\s+)?unauffällig\b", zeilen[i], re.I):     # „unauffällig: Hände …“ → „Sonst …“
        z = re.sub(r"^sonst\s+", "", zeilen[i], flags=re.I)
        return zeilen[:i] + ["Befund: " + vorn + " Sonst " + _punkt(z[:1].lower() + z[1:])] + zeilen[i + 1:]
    if i is not None:                               # eine Zeile ohne „Befund:“ davor (z. B. „unauffällig: keine Fraktur“)
        return zeilen[:i] + ["Befund: " + vorn + " " + zeilen[i]] + zeilen[i + 1:]
    return ["Befund: " + vorn] + zeilen


def _block_zeilen(b, ibl, rho, gemischt):
    """Ein Untersuchungs-Block → Zeilen (Titel zuerst, ohne Leerzeile)."""
    bef_ibl, erg_ibl = ibl
    zeilen, wort = list(b["zeilen"]), b["wort"]
    if wort and (bef_ibl or erg_ibl):                # IB Lab meldet etwas, der Vorschlag war unauffällig
        zeilen = ["Sonst " + wort + "."] + zeilen
        wort = None
    if wort:
        kopf = [f"{b['name']}: {wort}" if b["name"] else wort]
    else:
        kopf = [b["name"] + ":"] if b["name"] else []
    erg_txt = [_LABEL.sub("", z) for z in zeilen if re.match(r"Ergebnis\s*:", z, re.I)]
    rest = [z for z in zeilen if not re.match(r"Ergebnis\s*:", z, re.I)]
    rest = _befund_vorn(rest, bef_ibl)
    if not erg_txt and not erg_ibl and not rho and not bef_ibl:
        rest = [z for z in rest if z]
        if not wort and not rest:
            return []                                 # Untersuchung ohne jeden Inhalt: kein nackter Titel
        return kopf + rest                            # ohne Ergebnis vom Vorschlag: nichts erfinden
    punkte = []
    for p in [x for t in erg_txt for x in ergebnis_punkte(t)]:
        if _norm(p) not in {_norm(q) for q in punkte}:
            punkte.append(p)
    ibl_neu = []
    for e in erg_ibl:                                # IB-Lab-Punkte vorn; dieselbe Diagnose nie doppelt
        if _norm(e) in {_norm(q) for q in punkte + ibl_neu}:
            continue
        if _gruppen(e) and any(_gruppen(e) & _gruppen(p) and _gleiche_seite(e, p) and not _VERNEINT.search(p) for p in punkte):
            continue
        ibl_neu.append(_punkt(e))
    punkte = ibl_neu + punkte
    befund = " ".join(_LABEL.sub("", z) for z in rest if not re.match(r"Nebenbefund\s*:", z, re.I))
    punkte += fehlende_diagnosen(befund, punkte, gemischt)
    rho_p = [p for p in punkte if _RHO_SATZ.search(p)]
    punkte = [p for p in punkte if p not in rho_p] + (rho_p or ([rho] if rho else []))
    if erg_ibl and len(punkte) > 1:                  # „Unauffällig.“ neben einem IB-Lab-Punkt wäre widersprüchlich, „siehe IB Lab.“ leer
        punkte = [p for p in punkte if _norm(p) not in ("unauffällig", "o. b", "ohne befund", "siehe ib lab", "s. ib lab")] \
            or punkte
    return kopf + [z for z in rest if z] + ergebnis_zeilen(punkte)


def ergebnis_zeilen(punkte):
    if not punkte:
        return []
    if len(punkte) == 1:
        return [f"{ERGEBNIS_KOPF} {punkte[0]}"]
    return [ERGEBNIS_KOPF] + [f"{i}. {p}" for i, p in enumerate(punkte, 1)]


def _seiten(t):
    t = t.lower()
    if re.search(r"\b(?:beidseits|bds|beide[rnm]?)\b", t):
        return {"r", "l"}
    return ({"r"} if re.search(r"\brecht\w*|\bre\b", t) else set()) | ({"l"} if re.search(r"\blink\w*|\bli\b", t) else set())


def _gleiche_seite(e, p):
    a, b = _seiten(e), _seiten(p)
    return not a or not b or a <= b


def _rho(sammel, bl):
    """Rho-Zeilen aus dem Sammelblock: steht der Satz schon im Ergebnis, fällt die Zeile weg (Prozente bleiben in der
    Gruppe); sonst kurzer Satz fürs LWS-/BWS-Ergebnis. → (übrige Sammelzeilen, {Block-Index: Satz})."""
    rest, dazu = [], {}
    im_erg = any(_RHO_SATZ.search(z) for b in bl for z in b["zeilen"])
    for z in sammel:
        m = _RHO_ZEILE.match(z)
        if not m:
            rest.append(z)
            continue
        if im_erg:
            continue
        satz = f"Rho-Score {int(m.group(1))}/10" + (", Abklärung mittels DEXA empfohlen" if _RHO_EMPFEHLUNG.search(z) else "") + "."
        rx = [_RHO_REGION[m.group(2).lower()]] if m.group(2) else list(_RHO_REGION.values())
        i = next((i for i, b in enumerate(bl) for r in rx if r.search(b["name"])), None)
        if i is None:
            rest.append(satz)
        else:
            dazu[i] = satz
    return rest, dazu


def aufbauen(teile, text_fn, ibl=None, orte=None, gemischt=False):
    """gliederung-Teile → (Zeilen, {Module, deren IB-Lab-Sätze jetzt in Befund/Ergebnis stehen}).
    ibl = {modul: ([Befundsätze], [Ergebnispunkte])} wörtlich (nur SpeechMagic); orte = {modul: Titel der Untersuchung}
    (senf_anzeige.ibl_orte); gemischt = die VM hat HIPPO/KOALA schon eingemischt."""
    warn, bl, sammel, vergl = _bloecke(teile, lambda x: _OHNE_VOR_KLAMMER.sub("", text_fn(x)))
    orte = orte or {}
    je = {}                                          # Block-Index → ([Befund], [Ergebnis])
    drin = set()

    def ort(mod):
        n = orte.get(mod)
        i = next((i for i, b in enumerate(bl) if n and b["name"] == n), None)
        if i is None and n:                          # gemeinsamer Block „Röntgen des Beckens und Röntgen …“
            i = next((i for i, b in enumerate(bl) if n in b["name"]), None)
        return i
    for mod, (bef, erg) in (ibl or {}).items():
        i = ort(mod)
        if i is None:
            continue
        a = je.setdefault(i, ([], []))
        a[0].extend(bef)
        a[1].extend(erg)
        drin.add(mod)
    sammel, rho = _rho(sammel, bl)
    rest = []
    for z in sammel:                                 # „IB Lab: LAMA Varusfehlstellung rechts (HKA 7,5°)“ (Zusatz der VM)
        m = _MODUL_ZEILE.match(z)
        mod = m.group(1).lower() if m else ""
        i = ort(mod) if m else None
        saetze = [x.rstrip(" .") for x in satz_liste(_MODUL_ZEILE.sub("", z, count=1))] if i is not None else []
        if not saetze or any(_NUR_HINWEIS.search(x) for x in saetze):
            rest.append(z)
            continue
        if mod in drin:
            continue                                 # die vollen Sätze stehen schon im Block
        a = je.setdefault(i, ([], []))
        a[0].extend(saetze)
        for s in saetze:                             # Winkel in Klammern (auch abgeschnitten) nur im Befund
            s = re.sub(r"\s*\([^()]*(?:\d[^()]*\)|…)\s*$", "", s)
            if not _VERNEINT.search(s) and not (s.endswith("…") and len(s.split()) < 4):
                a[1].append(s)
    abschnitte = [warn] if warn else []
    for i, b in enumerate(bl):
        abschnitte.append(_block_zeilen(b, je.get(i, ([], [])), rho.get(i), gemischt))
    if rest:
        abschnitte.append(rest)
    abschnitte = [a for a in abschnitte if a]
    vergl = [v for v in dict.fromkeys(vergl) if not _OHNE_VORAUFNAHME.match(" ".join(v.split()))]
    out = []
    for a in abschnitte:
        out += ([""] if out else []) + a
    return out + vergl, drin


_RH_KOPF = re.compile(r"^\s*RH\s*\d*\s*·\s*(?:[^·]*?\s*·\s*)?")


def inhalt(z):
    """„RH 64 · lws · Befund: …“ → „Befund: …“; Zeile ohne RH-Kopf bleibt (für das Vorschlags-Feld)."""
    return _RH_KOPF.sub("", " ".join(str(z or "").split()), count=1)


# ── Nachzügler: spätere Fassung der VM bzw. späte IB-Lab-Sätze in einen Text, der schon im Fenster steht ──
# Nie etwas ersetzen: nur wirklich neue Sätze kommen dazu, in den Block ihrer Untersuchung (Befundsätze vor „Ergebnis“,
# Punkte mit der nächsten Nummer ans Blockende). Fehlt der Block, kommt er mit Titel ans Ende.
class Ziel(str):
    """Ein nachzufügender Satz mit Ziel: titel (Untersuchung), art = befund | nebenbefund | ergebnis | ibl_ergebnis |
    warnung | vergleich | zeile."""
    titel, art = "", "zeile"

    @classmethod
    def neu(cls, text, titel, art):
        z = cls(text)
        z.titel, z.art = titel or "", art
        return z


def ist_nackt(z):
    """„Ergebnis:“ allein (Kopf der nummerierten Liste) – zählt wie eine Leerzeile nie für sich."""
    return " ".join(str(z or "").split()) == ERGEBNIS_KOPF


def ist_kopf(z):
    z = " ".join(str(z or "").split())
    return bool(z) and z.endswith(":") and not ist_nackt(z)


def _status_titel(z):
    z = " ".join(str(z or "").split())
    for w in _senf.STATUS_WORT.values():
        if z.endswith(": " + w) and not _LABEL.match(z):
            return z[:-len(w) - 2]
    return None


def saetze(zeile):
    """Zeile → verglichene Sätze (ohne Nummer, Label, Mess-Klammern, Satzpunkt)."""
    z = _LABEL.sub("", NUMMER.sub("", " ".join(str(zeile or "").split())))
    out = {_norm(z)} | {_norm(s) for s in satz_liste(z)}
    if re.match(r"\s*Ergebnis\s*:", str(zeile or ""), re.I):
        out |= {_norm(p) for p in ergebnis_punkte(z)}
    return out - {""}


def ziele(zeilen, bekannt=()):
    """Aufgebaute Zeilen (aufbauen) → [Ziel, …] der Sätze, die in bekannt (Zeilen) noch nicht vorkommen."""
    da = set()
    for z in bekannt:
        da |= saetze(z)
    out, titel, teil = [], "", "zeile"

    def dazu(texte, art):
        for t in texte:
            if t and _norm(t) not in da and not any(_norm(t) == _norm(o) and o.titel == titel and o.art == art for o in out):
                out.append(Ziel.neu(t, titel, art))
    for z in zeilen:
        z = " ".join(str(z or "").split())
        if not z:
            titel, teil = "", "zeile"
        elif z.startswith("⚠"):
            dazu([z], "warnung")
        elif _senf.ist_vergleich(z):
            dazu([z], "vergleich")
        elif ist_nackt(z):
            teil = "ergebnis"
        elif _status_titel(z) is not None:
            titel, teil = "", "zeile"                # Status nie ein zweites Mal
        elif ist_kopf(z):
            titel, teil = z[:-1], "zeile"
        elif NUMMER.match(z) and teil == "ergebnis":
            dazu([NUMMER.sub("", z)], "ergebnis")
        elif re.match(r"Ergebnis\s*:", z, re.I):
            dazu([_punkt(_LABEL.sub("", z))], "ergebnis")
        elif re.match(r"Nebenbefund\s*:", z, re.I):
            dazu(satz_liste(_LABEL.sub("", z)), "nebenbefund")
        elif titel:
            dazu(satz_liste(_LABEL.sub("", z)), "befund")
        else:
            dazu([z], "zeile")
    return out


def ibl_ziele(bef, erg, titel):
    return [Ziel.neu(_punkt(z), titel, "befund") for z in bef] + [Ziel.neu(_punkt(z), titel, "ibl_ergebnis") for z in erg]


def neuer_block(titel, zz):
    """Ziel-Sätze einer Untersuchung → eigener Block (Titel, Befund, Nebenbefund, Ergebnis)."""
    je = {a: [str(z) for z in zz if z.art == a] for a in ("befund", "nebenbefund")}
    punkte = [str(z) for z in zz if z.art in ("ergebnis", "ibl_ergebnis")]
    return ([titel + ":"] if titel else []) \
        + ([("" if titel == RHO_TITEL else "Befund: ") + " ".join(je["befund"])] if je["befund"] else []) \
        + ([f"Nebenbefund: {' '.join(je['nebenbefund'])}"] if je["nebenbefund"] else []) \
        + ergebnis_zeilen(punkte) + [str(z) for z in zz if z.art == "zeile"]


def _nach_titel(zz):
    out = {}
    for z in zz:
        if z.art not in ("warnung", "vergleich"):
            out.setdefault(z.titel, []).append(z)
    return out


def als_block(zz):
    """Alles als eigener Nachtrag (kein Rahmen mehr im Text): ⚠ oben, je Untersuchung ein Block, Vergleich zuletzt."""
    teile = [[str(z) for z in zz if z.art == "warnung"]] + [neuer_block(t, x) for t, x in _nach_titel(zz).items()]
    out = []
    for t in teile:
        if t:
            out += ([""] if out else []) + t
    return out + [str(z) for z in zz if z.art == "vergleich"]


def plan(zz, zs, von, bis):
    """Ziel-Sätze → [(Zeilenindex, vor dem eingefügt wird, [Zeilen])] für den Text zs (Zeilen), dessen Vorschlag in
    zs[von:bis] steht (bis = Endzeile). Absteigend sortiert – von unten nach oben einfügen."""
    zs = [" ".join(str(z).split()) for z in zs]
    out = []
    ende = bis
    while ende > von and (_senf.ist_vergleich(zs[ende - 1]) or zs[ende - 1].startswith("[nur Hinweis: ")):
        ende -= 1                                    # neue Blöcke vor den Vergleich und den IB-Lab-Hinweis

    def dazu(i, z):
        out.append((i, len(out), z))
    warn = [str(z) for z in zz if z.art == "warnung"]
    if warn:
        w = von
        while w < bis and zs[w].startswith("⚠"):
            w += 1
        oben = von < bis and (von == 0 or not zs[von - 1] or _strich(zs[von - 1]))
        if not oben:
            dazu(ende, warn)                         # Anfang nicht sicher → unten anfügen, nie mitten hinein
        else:
            dazu(w, warn if w > von else warn + [""])
    for titel, x in _nach_titel(zz).items():
        i = next((i for i in range(von, bis) if titel and (zs[i] == titel + ":" or _status_titel(zs[i]) == titel)), None)
        if i is None:
            dazu(ende, ([""] if ende > 0 and zs[ende - 1] and titel else []) + neuer_block(titel, x))
            continue
        k = i + 1
        while k < ende and zs[k] and not ist_kopf(zs[k]) and _status_titel(zs[k]) is None:
            k += 1
        e = next((j for j in range(i + 1, k) if re.match(r"Ergebnis\s*:", zs[j], re.I)), None)
        bef = [str(z) for z in x if z.art in ("befund", "zeile")]
        if bef:
            hat = any(re.match(r"Befund\s*:", zs[j], re.I) for j in range(i + 1, k))
            dazu(k if e is None else e, [("" if hat else "Befund: ") + " ".join(bef)])
        nb = [str(z) for z in x if z.art == "nebenbefund"]
        if nb:
            dazu(k if e is None else e, ["Nebenbefund: " + " ".join(nb)])
        alt = [_LABEL.sub("", NUMMER.sub("", zs[j])) for j in range(e, k)] if e is not None else []
        punkte = [str(z) for z in x if z.art == "ergebnis"
                  or z.art == "ibl_ergebnis" and not any(_gruppen(z) & _gruppen(p) and _gleiche_seite(z, p) for p in alt if p)]
        if not punkte:
            continue
        nrn = [int(re.match(r"\d+", zs[j]).group(0)) for j in range(e + 1, k) if NUMMER.match(zs[j])] if e is not None else []
        if e is None:
            dazu(k, ergebnis_zeilen(punkte))
        elif nrn:
            dazu(k, [f"{max(nrn) + n}. {p}" for n, p in enumerate(punkte, 1)])
        else:
            dazu(k, punkte)                          # „Ergebnis: X.“ bleibt stehen, der neue Punkt darunter
    v = [str(z) for z in zz if z.art == "vergleich"]
    if v:
        dazu(bis, v)
    # gleiche Stelle (z. B. Punkt im letzten Block + neuer Block dahinter) → EIN Einfügen in der Reihenfolge oben: nach dem
    # ersten stünde dort eine andere Zeile, das zweite fände seine Stelle nicht mehr (kaiscribe-rho-immer-automatisch-n1)
    je = {}
    for i, _, z in sorted(out, key=lambda t: (t[0], t[1])):
        je.setdefault(i, []).extend(z)
    return sorted(je.items(), key=lambda t: -t[0])


def _strich(z):
    return bool(z) and not re.search(r"\w", z)


def noch_offen(zz, zeilen_da, kennt=lambda t: False):
    """Ziel-Sätze, die weder in zeilen_da (Text im Fenster) stehen noch früher schon eingefügt waren (kennt)."""
    da = set()
    for z in zeilen_da:
        da |= saetze(z)
    return [z for z in zz if _norm(z) not in da and not kennt(_norm(z))]
