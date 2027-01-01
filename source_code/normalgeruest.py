"""KaiScribe: Normal-Gerüst vor dem Diktat + Sprachbefehle „Alles/Rest unauffällig“ (kaiscribe-geruest-unauffaellig-plaza-n1).

Georg 11.12.2026 (Leitsatz): „Wir diktieren einzelne Sätze Ergebnisse und Kaiscribe baut alles drum herum auf. Es muss alles
automatisiert sein und eine Arbeitserleichterung für uns!!“ – Rot nur, wenn der Arzt wirklich entscheiden muss.
Nachtrag 18:21: „Am besten ist es vermutlich wenn alle regionen rechts bereits mit Normalbefund beim öffnen stehen und durch
diktieren links live geändert werden – dann hat man sowas wie einen check, oder?“

Reine Funktionen (ohne Tk/Windows, ohne Modell), gemeinsam für EXE (RaKScribe.py), Übung (tools/uebung, Python-Kette der
Version) und Tests:
- geruest():        Befund beim Öffnen = je CAS-Untersuchung Titel (Langform) + Normaltext + IB Lab (kompakt.vorschlag ohne
                    Senf, also dieselbe Normalbefund- und IB-Lab-Kette wie nach einem Diktat). Mammo ausgenommen, DEXA nie.
                    Prüf-/KI-Zeilen nie im Text (Hinweisleiste), Ergebnis Variante (b).
- befehle():        „Alles unauffällig [rechts]“, „<Region>: <Sätze>. Rest unauffällig.“, „<Region> nicht durchgeführt“ –
                    STT-tolerant; der Befehl selbst kommt nie in den Befund.
- ergebnis_b():     Georg „b.“: EIN Ergebnis am Schluss, nummeriert je Untersuchung (1. Unauffälliges Kniegelenk rechts.
                    2. Regelrechte Beinachse … 3. …); eine Untersuchung → ohne Nummer.
- ki_pruefzeilen(): KI (IB Lab) widerspricht „unauffällig“ → GENAU EINE Zeile je Modul „<Modul>: <Wert> – bitte prüfen“.
- graue_stellen():  eingesetzter (nicht diktierter) Text → Stellen für die graue Hinterlegung (nur Anzeige).
- live_stand():     Live-Stand rechts während des Diktats (lokal, regelbasiert, ohne Modell): Abschnitt finden,
                    widersprechenden Normalsatz ersetzen; diktierte Sätze farbig, Unverändertes grau.
- abschluss():      Gerüst-Modus nach dem Diktat (EXE und Übung gleich): IB-Lab-Teile wie bisher erhalten
                    (befundfeld.geruest_erhalten mit dem IB-Lab-Gerüst), dann Ergebnis (b).
Tests: tests/offline/test_geruest_unauffaellig.py (Fixtures aus dem Brief), Regel-Register „georg-geruest-unauffaellig“.
"""
import dataclasses
import difflib
import re
from dataclasses import dataclass, field
from typing import List

import befund_regeln as br
import befundfeld as bf
import nachbefund as nbf
import cas_vorlagen as cv
import nervensono as ns

# ───────────────────────────── Schalter / Ausnahmen ─────────────────────────────
AN = True                       # Phase 1 scharf (Georg 11.12.2026); config.ini GERUEST = aus schaltet die Anzeige ab


def nbf_hinweise(cas):
    """kaiscribe-nachbefund-n1: Hinweisleiste „<Leistung> bereits befundet am …“ / „Befundstand nicht prüfbar …“ des
    Auftrags (aus CasHinweis.nachbefund) – [] ohne Befundstand (ältere Brücke)."""
    st = nbf.stand_von(cas)
    return st.hinweise() if st is not None else []


def ist_mammo(l):
    """Mammographie/Mamma-Sono: eigene Vorbefund-Regel (Zweitlesung) – kein Gerüst, keine Befehle."""
    v = (getattr(l, "vorlage", None) or "").lower()
    return "mamma" in (getattr(l, "regionen", None) or set()) or v.startswith(("mammo", "mamma"))


def mammo_auftrag(cas):
    return cas is not None and any(ist_mammo(l) for l in getattr(cas, "alle", []) or [])


def _cas(leistungen, templates):
    if isinstance(leistungen, cv.CasHinweis):
        return leistungen
    return cv.CasHinweis(leistungen or [], templates or {})


def untersuchungen(cas, templates):
    """CAS-Untersuchungen mit eigener Vorlage (ohne Abrechnung/DEXA/Mammo), CAS-Reihenfolge, je Vorlage+Seite einmal."""
    out, gesehen = [], set()
    for l in getattr(cas, "alle", []) or []:
        if not l.spezifisch or l.vorlage not in (templates or {}) or ist_mammo(l):
            continue
        key = (l.vorlage, l.seite or "")
        if key in gesehen:
            continue
        gesehen.add(key)
        out.append(l)
    return out


def aktiv(cas, templates, mammo=False):
    """Gerüst/Befehle gelten: CAS-Auftrag mit mindestens einer Untersuchung, keine Mammo. mammo=True (§14, nur die
    Nur-Befund-Ansicht eines Arztes mit Schalter mammo_geruest, siehe mammo_an): Mammo-Aufträge bekommen ein Gerüst."""
    if not AN or cas is None:
        return False
    if mammo_auftrag(cas):
        return bool(mammo) and bool(mammo_leistungen(cas, templates))
    return bool(untersuchungen(cas, templates))


# ── §14 Mammo / Mamma-Sono im Nur-Befund-Gerüst (kaiscribe-besprochenes-bauen-n2, Georg 17.12.2026 Bau-Go) ──
def mammo_an(kuerzel):
    """Mammo-Gerüst für dieses Kürzel? nur_befund_regeln.json → mammo_geruest.kuerzel (rg an, kp aus – kp behält die
    Kompakt-Mammo 3.35.27). Gilt nur zusammen mit der Nur-Befund-Ansicht (Aufrufer prüft sie)."""
    k = str(kuerzel or "").strip().lower()
    if not k:
        return False
    try:
        import nur_befund as _nb   # noqa: PLC0415 (nur_befund importiert dieses Modul)
        liste = (_nb.regeln().get("mammo_geruest") or {}).get("kuerzel") or []
    except Exception:              # noqa: BLE001 — ältere Fassung/ohne Regeldatei: aus
        return False
    return k in [str(x).strip().lower() for x in liste]


def mammo_maske_aus(kuerzel):
    """kaiscribe-rh58-mammo-vb-fehlt-n1 (Georg 18.12.2026, RH58: alte Mammo-Maske links „Das brauch ich nicht.“): Kürzel
    ohne Mammo-Maske (nur_befund_regeln.json → mammo_maske_aus.kuerzel: rg; kp nicht – Peters Maske bleibt)."""
    k = str(kuerzel or "").strip().lower()
    if not k:
        return False
    try:
        import nur_befund as _nb   # noqa: PLC0415
        liste = (_nb.regeln().get("mammo_maske_aus") or {}).get("kuerzel") or []
    except Exception:              # noqa: BLE001 — ältere Fassung/ohne Regeldatei: Maske wie bisher
        return False
    return k in [str(x).strip().lower() for x in liste]


def ergebnis_je_an(kuerzel):
    """kaiscribe-rh43-ergebnis-je-untersuchung-n1 (Georg 18.12.2026 „Das Ergebnis immer nach jeder einzelnen Untersuchung
    und nicht gesammelt“): nur_befund_regeln.json → ergebnis_je_untersuchung.kuerzel (rg an, kp aus). An: jede
    Untersuchung behält ihr eigenes Ergebnis direkt unter ihrem Befund (je Abschnitt eigene Nummerierung) – ersetzt für
    diese Kürzel die Variante (b) vom 11.12. (EIN Ergebnis am Schluss)."""
    k = str(kuerzel or "").strip().lower()
    if not k:
        return False
    try:
        import nur_befund as _nb   # noqa: PLC0415 (nur_befund importiert dieses Modul)
        liste = (_nb.regeln().get("ergebnis_je_untersuchung") or {}).get("kuerzel") or []
    except Exception:              # noqa: BLE001 — ältere Fassung/ohne Regeldatei: Variante (b) wie bisher
        return False
    return k in [str(x).strip().lower() for x in liste]


def ergebnis_anzeige(intern, kuerzel=None):
    """Befund zur Anzeige: Ergebnis je Untersuchung (Schalter ergebnis_je_untersuchung) bzw. Variante (b); ab 2 Punkten
    nummeriert (je Abschnitt eigene Zählung)."""
    if ergebnis_je_an(kuerzel):
        teile = ["\n".join(t["zeilen"]).strip() for t in _abschnitte(intern)]
        return br.ergebnis_nummerieren("\n\n\n".join(x for x in teile if x))   # zwischen Untersuchungen 2 Leerzeilen
    return ergebnis_b(intern)


def mammo_leistungen(cas, templates):
    """Mammo-/Mamma-Sono-Leistungen des Auftrags mit Vorlage, CAS-Reihenfolge, je Vorlage+Seite einmal."""
    out, gesehen = [], set()
    for l in getattr(cas, "alle", []) or []:
        if not ist_mammo(l) or not l.vorlage or l.vorlage not in (templates or {}):
            continue
        key = (l.vorlage, l.seite or "")
        if key not in gesehen:
            gesehen.add(key)
            out.append(l)
    return out


def mammo_abschnitt(mammo_l, templates, vorbefund=None, leistungen=None):
    """EIN Abschnitt für alle Mammo-/Mamma-Sono-Leistungen (wie Kompakt-Mammo 3.35.27): Titel in Langform aus den
    CAS-Leistungen. Mit Mammographie: Vorbefund wörtlich bis ACR/BI-RADS + rote Prüfzeile bzw. nur die rote Zeile „kein
    Vorbefund übernommen – Befund bitte diktieren“ (voruntersuchung.mammo_geruest). Mamma-Sono allein (keine
    Zweitlesung): Titel + Normaltext der Vorlage wie jede Sono. → (intern-Text, Hinweise)."""
    import kompakt as kp           # noqa: PLC0415
    import voruntersuchung as vu   # noqa: PLC0415
    titel = kp.mammo_titel(mammo_l, templates)
    if not any((l.vorlage or "").startswith("mammographie") for l in mammo_l):
        t = (templates or {}).get(mammo_l[0].vorlage) or {}
        body = "\n".join((t.get("body") or "").split("\n")[1:]).strip()
        erg = (t.get("ergebnis") or "").strip()
        return (f"## {titel}\n\n## Befund\n{body}" + (f"\n\n## Ergebnis\n{erg}" if erg else "")), []
    befund, erg, _ok, _grund = vu.mammo_geruest(vorbefund, list(leistungen or []), templates)
    text = f"## {titel}\n\n## Befund\n" + "\n".join(befund)
    if erg:
        text += "\n\n## Ergebnis\n" + "\n".join(erg)
    return text, []                # die rote Zeile steht im Befund (wie Kompakt-Mammo), nicht doppelt in der Leiste


# ───────────────────────────── Sprachbefehle ─────────────────────────────
# STT-tolerant: „unauffällig“ auch als „unauffälig“, „unaufällig“, „un auffällig“, „unauffaellig“; „o. B.“, „ohne Befund“,
# „normal“, „regelrecht“. NIE „auffällig“ ohne „un“ (Gegenteil!).
_UNAUF = (r"(?:un[\s-]?auf+[\s-]?f?(?:ä|ae|a|e)l+i?e?g\w*|o\.?\s?b\.?(?![a-zäöüß])|ohne\s+(?:path\w*\s+)?befund|"
          r"normal(?:befund)?|regelrecht)")
_SEITE = r"(?:rechts|links|beidseits|beidseitig|bds\.?)"
_VERB = r"(?:\s+(?:ist|sind|war|waren|jeweils|ebenfalls|auch|komplett|ganz|völlig|soweit))*"
_ALLES = re.compile(r"^(?:und\s+)?(?:alles|ales|alle\s+(?:untersuchungen|regionen|aufnahmen|abschnitte)|"
                    r"sämtliche(?:s|\s+untersuchungen)?|insgesamt(?:\s+alles)?|beides|beide\s+untersuchungen)"
                    rf"{_VERB}(?:\s+(?P<s1>{_SEITE}))?{_VERB}\s+{_UNAUF}(?:\s+(?P<s2>{_SEITE}))?$", re.I)
_REST = re.compile(r"^(?:und\s+)?(?:(?:der|die|das)\s+)?(?:rest(?:e|liche[nrs]?)?|übrige[nrs]?|uebrige[nrs]?|"
                   r"alles\s+(?:andere|übrige|uebrige|weitere)|alle\s+(?:anderen|übrigen|uebrigen|weiteren)|"
                   r"(?:sonst|ansonsten)\s+alles)"
                   r"(?:\s+(?:untersuchungen|regionen|aufnahmen|abschnitte|befunde))?"
                   rf"{_VERB}\s+{_UNAUF}$", re.I)
# „<Region> nicht durchgeführt/gemacht/angefertigt“, „<Region> entfällt“, „keine <Region>“ (ganzer Satz)
_NICHT = re.compile(r"^(?P<reg>.{2,60}?)\s+(?:wurde\s+|wird\s+|ist\s+|wurden\s+|sind\s+)?(?:doch\s+)?(?:nicht|nich|net)\s+"
                    r"(?:durch\s?ge?f(?:ü|ue|u)hrt|gemacht|angefertigt|erfolgt|aufgenommen|geröntgt|geschallt)$|"
                    r"^(?P<reg2>.{2,60}?)\s+entf(?:ä|ae)llt$", re.I)
_OB = re.compile(r"(?<![a-zäöüß])o\.\s?b\.", re.I)
_OB_PLATZ = "\u2024"            # „one dot leader“ – kommt im Diktat nicht vor
_SATZ = re.compile(r"[.!?;\n]+|(?<!\w)(?:punkt|neue\s+zeile|neuzeile|absatz)(?!\w)", re.I)
_KOMMA_REST = re.compile(r",\s*(?=(?:und\s+)?(?:(?:der|die|das)\s+)?(?:rest|übrig|uebrig|alles\s+andere|alle\s+anderen))", re.I)


@dataclass
class Befehle:
    alles: bool = False
    rest: bool = False
    seite: str = ""                                          # „Alles unauffällig rechts“
    weg: List[object] = field(default_factory=list)          # CAS-Leistungen „nicht durchgeführt“
    weg_text: List[str] = field(default_factory=list)        # „Schulter“ (wie diktiert, nur Anzeige/Team)
    text: str = ""                                           # Diktat ohne die Befehle
    # kaiscribe-nachbefund-n1: „<Region> nicht durchgeführt“ auf eine schon befundete Leistung → gesperrt (kein Storno),
    # Hinweis „<Leistung>: bereits befundet – nicht storniert“; der Satz kommt nicht in den Befund
    gesperrt: List[str] = field(default_factory=list)

    @property
    def aktiv(self):
        return self.alles or self.rest or bool(self.weg)

    @property
    def name(self):
        return "alles" if self.alles else ("rest" if self.rest else ("nicht_durchgefuehrt" if self.weg else ""))


def _seite_norm(s):
    s = (s or "").lower().rstrip(".")
    return "beidseits" if s in ("beidseitig", "bds") else s


def _leistung_zu(text, cas, templates, schon=()):
    """„Schulter“ / „Schulter-Sono“ / „die rechte Schulter“ → CAS-Leistung (eindeutig) oder None."""
    reg = cv.regionen(text)
    if not reg:
        return None
    seite = cv.seite_aus_text(text) or ""
    mod = cv.modalitaet_text(text)
    k = [l for l in untersuchungen(cas, templates) if (l.regionen & reg) and l not in schon
         and (not seite or not l.seite or l.seite == seite) and (not mod or not l.modalitaet or l.modalitaet == mod)]
    return k[0] if len(k) == 1 else None


def befehle(diktat, cas=None, templates=None):
    """Diktat → Befehle (Text ohne Befehls-Sätze). Ohne CAS bzw. Mammo-Auftrag: keine Befehle (Text unverändert)."""
    roh = (diktat or "").strip()
    b = Befehle(text=roh)
    if not roh or cas is None or not aktiv(cas, templates):
        return b
    # „o. B.“ / „o.B.“ ist kein Satzende (sonst zerfiele „Alles o. B.“) – vor dem Zerlegen geschützt, danach zurück
    t = _OB.sub(lambda m: m.group(0).replace(".", _OB_PLATZ), _KOMMA_REST.sub(". ", roh))
    teile, start, rest_text = [], 0, []
    for m in _SATZ.finditer(t):
        teile.append((t[start:m.start()], t[start:m.end()]))
        start = m.end()
    if t[start:].strip():
        teile.append((t[start:], t[start:]))
    alles_saetze = 0
    for satz, mit_ende in teile:
        s = " ".join(satz.replace(_OB_PLATZ, ".").split()).strip(" ,:")
        if not s:
            if rest_text and mit_ende.strip():
                rest_text[-1] += mit_ende[len(satz):]
            continue
        m = _ALLES.match(s)
        if m:
            alles_saetze += 1
            b.seite = _seite_norm(m.group("s1") or m.group("s2"))
            continue
        if _REST.match(s):
            b.rest = True
            continue
        m = _NICHT.match(s)
        if m:
            reg_text = m.group("reg") or m.group("reg2") or ""
            l = _leistung_zu(reg_text, cas, templates, b.weg)
            if l is not None:
                b.weg.append(l)
                b.weg_text.append(reg_text.strip())
                continue
            sperre = nbf.gesperrt(reg_text, cas)
            if sperre:
                if sperre not in b.gesperrt:
                    b.gesperrt.append(sperre)
                continue
        rest_text.append(mit_ende)
    b.text = "".join(rest_text).replace(_OB_PLATZ, ".").strip()
    if alles_saetze:
        if b.text:
            b.rest = True                     # „Knie: … . Alles unauffällig“ mit eigenem Text = Rest
        else:
            b.alles = True
    if b.alles:
        b.rest = False
    return b


def cas_ohne(cas, weg):
    """CasHinweis ohne die „nicht durchgeführten“ Leistungen (Kopie; dexa bleibt)."""
    if not weg or cas is None:
        return cas
    neu = object.__new__(cv.CasHinweis)
    neu.alle = [l for l in cas.alle if not any(l is w or (l.kurz == w.kurz and l.vorlage == w.vorlage) for w in weg)]
    neu.dexa = list(getattr(cas, "dexa", []) or [])
    neu.nachbefund = getattr(cas, "nachbefund", None)        # kaiscribe-nachbefund-n1
    return neu


STORNO = "{name}: nicht durchgeführt – Abschnitt entfällt · Team: Leistung bitte stornieren"


def team_zeilen(b):
    return [STORNO.format(name=l.label) for l in b.weg]


NORMAL_ART = "normal"        # cv.Wahl.art: Normalbefund per Befehl → pipeline nimmt immer den Bypass (Vorlage wörtlich)


def normal_segment(l, templates, seite=""):
    """Segment, das der Normalbefund-Weg (pipeline.bypass_befund) wörtlich aus der Vorlage baut."""
    name = cv._anzeige(l.vorlage, templates) or l.vorlage
    s = l.seite if (l.seite and l.regionen & cv.PAARIG) else (seite if (seite and l.regionen & cv.PAARIG) else "")
    return f"{name}{' ' + s if s else ''} unauffällig."


def alles_segmente(cas, templates, seite=""):
    """„Alles unauffällig“: je Untersuchung ein Normal-Segment + Wahl (CAS-Reihenfolge) – ohne Modell."""
    segmente, wahlen = [], []
    for l in untersuchungen(cas, templates):
        segmente.append(normal_segment(l, templates, seite))
        wahlen.append(cv.Wahl(l.vorlage, NORMAL_ART, l, l.vorlage))
    return segmente, wahlen


def _cas_index(cas, l):
    for i, x in enumerate(getattr(cas, "alle", []) or []):
        if x is l:
            return i
    return None


def rest_ergaenzen(segmente, wahlen, hinweise, cas, templates):
    """„Rest unauffällig“: jede nicht diktierte CAS-Untersuchung (Hinweis „<label> laut CAS, nicht diktiert“) bekommt ihren
    Normalbefund (ohne Modell, ohne Prüfzeile) an ihrer Stelle der CAS-Reihenfolge. Mammo bleibt bei der bisherigen Regel."""
    segmente, wahlen, hinweise, log = list(segmente), list(wahlen), list(hinweise), []
    for l in untersuchungen(cas, templates):
        alt = f"{l.label} laut CAS, nicht diktiert"
        if alt not in hinweise:
            continue
        hinweise.remove(alt)
        i_l = _cas_index(cas, l)
        pos = len(segmente)
        for j, w in enumerate(wahlen):
            i_w = _cas_index(cas, w.leistung) if (w is not None and w.leistung is not None) else None
            if i_l is not None and i_w is not None and i_w > i_l:
                pos = j
                break
        segmente.insert(pos, normal_segment(l, templates))
        wahlen.insert(pos, cv.Wahl(l.vorlage, NORMAL_ART, l, l.vorlage))
        log.append(f"{l.label}: Rest unauffällig → Normalbefund der Vorlage {l.vorlage}")
    return segmente, wahlen, hinweise, log


# ───────────────────────────── Ergebnis Variante (b) ─────────────────────────────
_NUM = re.compile(r"^\s*(?:\d+[.)]|[-•*])\s+")


def _ist_titel(z):
    s = (z or "").strip()
    return s.startswith("## ") and s[3:].strip().rstrip(":").lower() not in ("befund", "ergebnis", "nebenbefund",
                                                                             "nebenbefunde")


def ist_b(report):
    """Steht der Befund schon in Variante (b) (mehrere Untersuchungen, genau ein Ergebnis ganz unten)?"""
    zeilen = (report or "").split("\n")
    titel = [i for i, z in enumerate(zeilen) if _ist_titel(z) and z.strip()[3:].strip() != br.RHO_TITEL]
    erg = [i for i, z in enumerate(zeilen) if z.strip().lower().rstrip(":") == "## ergebnis"]
    return len(titel) >= 2 and len(erg) == 1 and erg[0] > titel[-1]


_WERT_ZEILE = re.compile(r"^(?:ACR|BI-?RADS)\s*:", re.I)


def ergebnis_b(report):
    """Georg 11.12.2026 „b.“: EIN Ergebnis am Schluss, nummeriert je Untersuchung (in Befund-Reihenfolge); die
    Abschnitte behalten Titel + Befund. Schlussanmerkungen („Anmerkung: …“, LAMA/HIPPO) bleiben unter den Punkten.
    Rho-Teil (Opportunistisches Knochendichtescreening) bleibt eigener Schluss-Teil. Eine Untersuchung → unverändert."""
    if not report or "## Ergebnis" not in report or ist_b(report):
        return report
    zeilen = report.split("\n")
    bl = [b for b in bf.bloecke(report) if b["titel"] or b["befund"] or b["ergebnis"]]
    unters = [b for b in bl if b["titel"] and b["titel"] != br.RHO_TITEL]
    if len(unters) < 2:
        return report
    punkte, anmerkungen, weg, werte = [], [], set(), []
    rho = next((b for b in bl if b["titel"] == br.RHO_TITEL), None)
    for b in bl:
        if b is rho or not b["ergebnis"]:
            continue
        a, e = b["ergebnis"]
        kopf = a - 1
        while kopf > b["start"] and zeilen[kopf].strip().lower().rstrip(":") != "## ergebnis":
            kopf -= 1
        weg.update(range(kopf, e))
        for z in zeilen[a:e]:
            s = z.strip()
            if not s:
                continue
            if s.lower().startswith("anmerkung:") or (anmerkungen and not _NUM.match(z) and z[:1] in (" ", "\t")):
                anmerkungen.append(s)
            elif s.startswith("⚠"):
                anmerkungen.append(s)
            elif _WERT_ZEILE.match(s):         # §14 Mammo (Kombi): „ACR: B“/„BIRADS: 2“ unter die Punkte, nie nummeriert
                werte.append(s)
            elif z[:1] in (" ", "\t") and punkte:
                punkte[-1] += " " + s          # eingerückte Fortsetzung
            else:
                punkte.append(_NUM.sub("", s))
    if not punkte:
        return report
    rho_von = rho["start"] if rho is not None else None
    vorne = [z for i, z in enumerate(zeilen) if i not in weg and (rho_von is None or i < rho_von)]
    hinten = [z for i, z in enumerate(zeilen) if i not in weg and rho_von is not None and i >= rho_von]
    while vorne and not vorne[-1].strip():
        vorne.pop()
    # Leerzeilen-Reste zwischen den Teilen (vorher „…\n\n## Ergebnis …\n\n\n## Titel“) auf das übliche Maß
    text = re.sub(r"\n{4,}", "\n\n\n", "\n".join(vorne))
    erg = br.ergebnis_nummerieren("## Ergebnis\n" + "\n".join(punkte + werte))
    if anmerkungen:
        erg += "\n\n" + "\n".join(anmerkungen)
    out = text + "\n\n## Ergebnis\n" + erg.split("\n", 1)[1]
    if hinten:
        out += "\n\n\n" + "\n".join(hinten).strip()
    return out.strip()


def ergebnis_teile(report):
    """Variante (b) zurück in je Abschnitt ein Ergebnis ist nicht eindeutig – für Merge-Schritte wird der Befund darum
    VOR ergebnis_b gehalten (pipeline.Ergebnis.teile_report). Hilfsfunktion: die Punkte des Schluss-Ergebnisses."""
    if not ist_b(report):
        return []
    zeilen = report.split("\n")
    i = max(i for i, z in enumerate(zeilen) if z.strip().lower().rstrip(":") == "## ergebnis")
    out = []
    for z in zeilen[i + 1:]:
        if z.strip().startswith("## "):
            break
        if z.strip():
            out.append(_NUM.sub("", z.strip()))
    return out


# ───────────────────────────── KI widerspricht „unauffällig“ ─────────────────────────────
PRUEF_KI = "{modul}: {wert} – bitte prüfen"
_NORMAL_SATZ = re.compile(r"^\s*(?:\d+\.\s*)?(?:regelrecht|normal|unauffällig|kein|keine|beidseits regelrecht|"
                          r"altersentsprechend|ohne\b|hka\s*=|anmerkung)", re.I)
_MAD = re.compile(r"MAD\s+(?:rechts\s+|links\s+)?([−-]?\d+(?:,\d+)?)\s*mm", re.I)
_BLD = re.compile(r"Beinlängendifferenz\s+von\s+(\d+(?:,\d+)?)\s*mm", re.I)
_FEHLSTELLUNG = re.compile(r"(varus|valgus)\w*", re.I)


def _zahl(s):
    try:
        return abs(float(str(s).replace("−", "-").replace(",", ".")))
    except ValueError:
        return 0.0


def _lama_wert(b):
    """LAMA: Varus/Valgus mit MAD ≥ 5 mm bzw. Beinlängendifferenz ≥ 10 mm (Georg 11.12.2026) → Wert-Text, sonst ""."""
    for p in b.ergebnis:
        for teil in re.split(r"(?<=\))\.\s+|(?<=\.)\s+(?=[A-ZÄÖÜ])", p):
            if _FEHLSTELLUNG.search(teil) and not teil.lower().startswith(("regelrecht", "beidseits regelrecht")):
                mads = [_zahl(x) for x in _MAD.findall(teil)]
                if not mads or max(mads) >= 5:
                    return teil.strip().rstrip(".")
        m = _BLD.search(p)
        if m and _zahl(m.group(1)) >= 10:
            return p.strip().rstrip(".")
    return ""


def ki_wert(b):
    """Auffälliger KI-Wert eines IB-Lab-Bausteins (Text) oder "" (unauffällig/kein Inhalt)."""
    import ibl_bausteine as iblb   # noqa: PLC0415 (schwer; nur mit Bausteinen)
    if b.modul == "lama":
        return _lama_wert(b)
    if b.modul in getattr(iblb, "NUR_HINWEIS", set()):      # RBfracture: „KI: Verdacht auf Fraktur …“
        for z in list(b.befundteil) + list(b.ergebnis) + list(b.hinweise):
            if re.search(r"verdacht|fraktur", z, re.I) and not re.search(r"\bkein\w*\b", z, re.I):
                return re.sub(r"^\s*KI:\s*", "", z).strip().rstrip(".")
        return ""
    try:
        zeilen = iblb.auffaellige_zeilen([b])
    except Exception:   # noqa: BLE001 – ein kaputter Baustein darf nichts verhindern
        zeilen = []
    for z in zeilen:
        if z and not _NORMAL_SATZ.match(z) and not iblb.ist_schluss(z):
            return z.strip().rstrip(".")
    return ""


def ki_pruefzeilen(bausteine, normal_regionen):
    """Nicht diktierte (per Befehl normal gesetzte) Untersuchungen, deren KI-Modul auffällig misst → je Modul GENAU EINE
    Zeile „<Modul>: <Wert> – bitte prüfen“. normal_regionen = Regionen der normal gesetzten Abschnitte (None = alle)."""
    out, module = [], []
    for b in bausteine or []:
        reg = b.regionen
        if normal_regionen is not None and reg is not None and not (reg & normal_regionen):
            continue
        w = ki_wert(b)
        if not w or b.modul in module:
            continue
        module.append(b.modul)
        if len(w) > 110:
            w = w[:108].rstrip() + "…"
        out.append(PRUEF_KI.format(modul=b.name or b.modul.upper(), wert=w))
    return out, module


def ki_hinweise_buendeln(hinweise, module, bausteine):
    """Weitere „widerspricht/bitte prüfen“-Hinweise derselben Module fallen weg (genau eine Zeile je Modul)."""
    namen = {(b.name or "").lower() for b in bausteine or [] if b.modul in module} | {m.lower() for m in module}
    out = []
    for h in hinweise or []:
        kopf = re.sub(r"^\s*⚠\s*", "", h).split(":", 1)[0].strip().lower()
        if kopf in namen and re.search(r"prüfen|widerspr|ersetzt", h, re.I):
            continue
        out.append(h)
    return out


# ───────────────────────────── Gerüst beim Öffnen ─────────────────────────────
@dataclass
class Geruest:
    text: str = ""                    # Anzeige (Variante b)
    intern: str = ""                  # je Untersuchung mit eigenem Ergebnis (für Live-Stand/Abgleich)
    hinweise: List[str] = field(default_factory=list)   # Hinweisleiste (nie im Text)
    titel: List[str] = field(default_factory=list)
    leistungen: List[object] = field(default_factory=list)
    ibl: object = None                # ibl_bausteine.Einsatz (behandelt/eingesetzt) – EXE: Stand der IB-Lab-Werte


# ── kaiscribe-titel-seite-becken-hueft-kombi-n1 (Georg 18.12.2026, stehende Regeln, Gerüst = Nur-Befund-Weg + Übung) ──
# „Die Seite muss auch in der Überschrift stehen. Eine Überschrift Hüftprothese gibt es nicht! Nur ein Hüftgelenk.
#  Kombinationsbefund Beckenübersicht mit Hüfte fehlt auch noch. Wenn Becken und Hüfte kommt mach immer einen
#  Kombinationsbefund.“
# 1. Seite im Titel (CAS-Leistung, sonst Diktat – nur_befund.titel_seite_aus_diktat); fehlt sie überall → Hinweisleiste
#    SEITE_FEHLT (rot, nie raten).
# 2. Titel nie „Hüftprothese …“ → „Hüftgelenk <Seite> in 2 Ebenen“; die Prothese steht im Befund/Ergebnis (Vorlage).
# 3. Beckenübersicht + Hüfte (auch Hüft-OP/Endoprothese) im selben Auftrag → EIN Abschnitt mit der Kombi-Vorlage
#    (Beckenübersicht inkl. ISG + Symphyse, Hüftgelenk, HIPPO wie bisher), Titel im Wortlaut der rg-Befunde Nov 2026
#    (casdb, Wortlaut-Jahresauswertung): „Beckenübersicht und Hüftgelenk rechts in 2 Ebenen“, beidseits „Beckenübersicht
#    und Hüftgelenke beidseits in 2 Ebenen“. Der klassische Weg (pipeline/KOMBI_TITEL, kp) bleibt unverändert.
# Regel-Register „georg-titel-seite-becken-hueft-kombi“, Test tests/offline/test_titel_seite_kombi.py.
BECKEN_VORLAGE = "beckenübersicht_stehend"
HUEFT_VORLAGEN = ("hüftgelenk_in_2_ebenen", "hüftprothese")
KOMBI_VORLAGE = "beckenübersicht_und_hüfte"
KOMBI_TEP = "beckenübersicht_mit_einseitiger_hüftprothese"
KOMBI_TEP_BDS = "beckenübersicht_mit_beidseitiger_hüftprothese"
KOMBI_TITEL_NB = "Beckenübersicht und Hüftgelenk{seite} in 2 Ebenen"
KOMBI_TITEL_NB_BDS = "Beckenübersicht und Hüftgelenke beidseits in 2 Ebenen"
HUEFT_TITEL = "Hüftgelenk{seite} in 2 Ebenen"
SEITE_FEHLT = "{name}: Seite weder in der CAS-Leistung noch im Diktat – bitte prüfen (wird nicht geraten)"
_SEITE = r"(?:\s+(?P<seite>rechts|links|beidseits))?"
_KOMBI_ALT = re.compile(r"^(?:Beckenübersicht und Hüfte|Beckenübersicht und Hüftgelenke?|Beckenübersicht mit einseitiger "
                        r"Hüftprothese|Becken a\.-p\. \(im Stand\) mit (?:einseitiger|beidseitiger) Hüftprothese|Beckenübersicht mit "
                        r"beidseitiger Hüftprothese)" + _SEITE + r"(?:\s+in 2 Ebenen)?$"
                        # klassischer Weg (br.KOMBI_TITEL, Grundregel in der IB-Lab-Kette des Gerüsts) bzw. Prothesen-Kombi
                        r"|^Becken sowie Hüftgelenke? in 2 Ebenen" + _SEITE.replace("seite", "seite2")
                        + r"(?:\s+nach\s+Hüft-TEP)?$", re.I)
_PROTHESE_TITEL = re.compile(r"^Hüft(?:gelenk)?(?:prothese|-?TEP|endoprothese|totalendoprothese)" + _SEITE
                             + r"(?:\s+in 2 Ebenen)?$", re.I)
_SEITE_IM_TITEL = re.compile(r"(?<![a-zäöüß])(?:rechts|links|beidseits|beidseitig\w*|re\.|li\.|bds\.?|beide[rn]?|"
                             r"rechte[nrs]?|linke[nrs]?)(?![a-zäöüß])", re.I)
# ohne Seiten-Hinweis: Ganzbein (Seite nur mit IB-Lab-Beleg, Regel ibl-seite-beleg/RH57), Nervensono (§15 eigene Regel)
_SEITE_NIE_PRUEFEN = re.compile(r"ganzbein|nerv|plexus", re.I)


def kombi_titel(seite=""):
    """Titel des Kombi-Abschnitts Beckenübersicht + Hüfte (Georg 18.12.2026; Wortlaut rg Nov 2026)."""
    if seite == "beidseits":
        return KOMBI_TITEL_NB_BDS
    return KOMBI_TITEL_NB.format(seite=f" {seite}" if seite in ("rechts", "links") else "")


def titel_normieren(intern):
    """Titel nie „Hüftprothese …“ (→ „Hüftgelenk <Seite> in 2 Ebenen“), Kombi-Vorlagen → Kombi-Titel mit Seite.
    → (intern, [Änderung …])."""
    zeilen, aend = br.isg_zahl(intern or "").split("\n"), []     # Georg 27.12.2026: ISG Mehrzahl bzw. Einzahl mit Seite
    for i, z in enumerate(zeilen):
        if not _ist_titel(z) or z.strip()[3:].strip() == br.RHO_TITEL:
            continue
        t = z.strip()[3:].strip().rstrip(":").strip()
        m = _KOMBI_ALT.match(t)
        if m:
            neu = kombi_titel((m.group("seite") or m.group("seite2") or "").lower() or (
                "beidseits" if re.search(r"beidseitiger|Hüftgelenke", t) else ""))
        else:
            m = _PROTHESE_TITEL.match(t)
            if not m:
                continue
            s = (m.group("seite") or "").lower()
            neu = HUEFT_TITEL.format(seite=f" {s}" if s else "")
        if neu != t:
            zeilen[i] = "## " + neu
            aend.append(f"{t} → {neu}")
    return "\n".join(zeilen), aend


def seite_fehlt(intern):
    """Titel einer paarigen Region ohne Seite → Hinweis SEITE_FEHLT je Titel (nie raten)."""
    out = []
    for z in (intern or "").split("\n"):
        if not _ist_titel(z):
            continue
        t = z.strip()[3:].strip()
        if t == br.RHO_TITEL or _SEITE_IM_TITEL.search(t) or _SEITE_NIE_PRUEFEN.search(t) \
                or not (cv.regionen(t) & cv.PAARIG):
            continue
        h = SEITE_FEHLT.format(name=t)
        if h not in out:
            out.append(h)
    return out


_PROTHESE_WORT = re.compile(r"(?<![a-zäöüß])(?:h-?tep|tep|\w*prothes\w*|\w*endoprothes\w*)(?![a-zäöüß])", re.I)
_BEIDSEITS_WORT = re.compile(r"(?<![a-zäöüß])(?:beidseits|beidseitig\w*|bds\.?)(?![a-zäöüß])", re.I)


def _satz_seite(s):
    """„rechts“/„links“/„beidseits“ eines diktierten Satzes; nennt er rechts UND links → beide (mehrdeutig)."""
    if _BEIDSEITS_WORT.search(s):
        return {"beidseits"}
    out = set()
    if re.search(r"(?<![a-zäöüß])rechts(?![a-zäöüß])", s, re.I):
        out.add("rechts")
    if re.search(r"(?<![a-zäöüß])links(?![a-zäöüß])", s, re.I):
        out.add("links")
    return out


def titel_seite_aus_diktat(intern, saetze):
    """Titel einer paarigen Region ohne Seite (CAS ohne Seite, z. B. Hüft-OP): nennen die diktierten Sätze DIESER Region
    (Hüfte auch „TEP/Prothese“ ohne andere Region) genau EINE Seite → Seite in den Titel; mehrdeutig/keine → bleibt (der
    Hinweis seite_fehlt bleibt stehen, nie raten). → (intern, [Änderung …])."""
    zeilen, aend = (intern or "").split("\n"), []
    for i, z in enumerate(zeilen):
        if not _ist_titel(z):
            continue
        t = z.strip()[3:].strip()
        reg = cv.regionen(t) & cv.PAARIG
        if t == br.RHO_TITEL or _SEITE_IM_TITEL.search(t) or not reg:
            continue
        seiten = set()
        for s in saetze or []:
            r = cv.regionen(s)
            if (r & reg) or ("huefte" in reg and not (r - {"becken"}) and _PROTHESE_WORT.search(s)):
                seiten |= _satz_seite(s)
        if len(seiten) != 1:
            continue
        seite = seiten.pop()
        if _KOMBI_ALT.match(t):
            neu = kombi_titel(seite)
        else:
            m = re.search(r"\s+in\s+(?:\d|zwei|einer|drei)\b", t, re.I)
            neu = (t[:m.start()] + " " + seite + t[m.start():]) if m else f"{t} {seite}"
        zeilen[i] = "## " + neu
        aend.append(f"{t} → {neu}")
    return "\n".join(zeilen), aend


# standardbefunde-ruecklauf-n3 (Georg 27.12.2026 08:24, Becken mit einseitiger Hüftprothese): Georgs Satz „Zustand nach
# beidseitiger Hüft-Totalendoprothese“ → mit der belegten Seite der Prothese (Leistung/Diktat), sonst „einseitiger“
_TEP_EIN = "Zustand nach einseitiger Hüft-Totalendoprothese"
_TEP_ERG = re.compile(r"Unauffällige HTEP\.")
_TEP_ZUSTAND = re.compile(r"Zustand nach (?:ein|rechts|links)seitiger Hüft-Totalendoprothese \(Hüft-TEP\)\.")
_TEP_ANDERE = "Hüftgelenk (nicht prothetisch versorgt):"
_TEP_ANDERE_SATZ = "Glatte Gelenkflächen mit normal weitem Gelenkspalt."
_TEP_NUR_NENNUNG = re.compile(r"(?:(?:zustand nach|z\.\s?n\.)\s+)?(?:\w+seitiger\s+)?(?:hüft-?\s?)?(?:totalendo)?(?:tep|prothese)\s*(?:rechts|links)?\s*"
                              r"(?:regelrecht|unauffällig|o\.\s?b)?\.?", re.I)


def tep_seite_setzen(intern, seite):
    """Seite der einseitigen Hüftprothese (rechts/links) in Normalsatz und Normal-Ergebnis; ohne Seite unverändert."""
    if seite not in ("rechts", "links") or _TEP_EIN not in (intern or ""):
        return intern
    teile = _abschnitte(intern)
    for t in teile:
        if any(_TEP_EIN in z for z in t["zeilen"]):
            t["zeilen"] = [_TEP_ERG.sub(f"Unauffällige HTEP {seite}.", z.replace(
                _TEP_EIN, f"Zustand nach {seite}seitiger Hüft-Totalendoprothese")) for z in t["zeilen"]]
    return "\n\n\n".join("\n".join(t["zeilen"]).strip() for t in teile).strip()


def tep_becken_ergebnis(intern):
    """Die Seite gehört zu Hüfte/Prothese, nie zum Becken: „Regelrechte Darstellung des Beckens rechts. Unauffällige HTEP“."""
    return re.sub(r"(Regelrechte Darstellung des Beckens) (?:rechts|links|beidseits)(\. Unauffällige HTEP)", r"\1\2", intern or "")


def tep_satz_ort(intern, saetze):
    """Diktierter Satz zur Prothese ersetzt nicht den Normalsatz der NICHT operierten Hüfte, er steht beim Prothesen-Text
    (bloße Nennung „TEP rechts.“ statt „Zustand nach …“, sonst dahinter)."""
    if not _TEP_ZUSTAND.search(intern or ""):
        return intern
    zeilen = intern.split("\n")
    for d in [x.strip() for x in saetze or [] if x.strip() and _PROTHESE_WORT.search(x)]:
        j = next((j for j, z in enumerate(zeilen) if _TEP_ZUSTAND.search(z)), None)
        i = next((i for i, z in enumerate(zeilen) if j is not None and i > j and z.strip().startswith(d)), None)
        if i is None or any(re.match(r"##\s", z) for z in zeilen[j:i]):
            continue
        rest = zeilen[i].strip()[len(d):].strip()
        zeilen[i] = rest if rest and "Keine Coxarthrosezeichen" not in rest else (
            f"{_TEP_ANDERE} {_TEP_ANDERE_SATZ} {rest or 'Keine Coxarthrosezeichen.'}")
        m = _TEP_ZUSTAND.search(zeilen[j])
        neu = d if _TEP_NUR_NENNUNG.fullmatch(d) else m.group(0) + " " + d
        zeilen[j] = zeilen[j][:m.start()] + neu + zeilen[j][m.end():]
    return "\n".join(zeilen)


def tep_seite_leistung(leistungen, templates):
    """Seite der Prothesen-Leistung(en) laut CAS: genau eine Seite, sonst "" (nie raten)."""
    s = set()
    for d in leistungen or []:
        l = _leistung_von(d if isinstance(d, dict) else vars(d), templates or {})
        if l is not None and l.vorlage == "hüftprothese":
            s.add(l.seite if l.seite in ("rechts", "links") else "")
    return s.pop() if len(s) == 1 else ""


_NUR_SEITE = re.compile(r"\s*(?:seite\s*:?\s+)?(?:rechts|links)\s*\.?\s*$", re.I)      # „Seite links.“ zur Prothesen-Aufnahme


def nur_seite(ereignisse):
    """Gesprochene Seiten-Ansagen („Seite links.“) – sie sind kein Befundsatz, belegen aber die Seite der Prothese."""
    return [s for ev in ereignisse or [] if (ev or {}).get("art", "diktat") == "diktat"
            for s in re.split(r"(?<=[.!?])\s+|\n", ev.get("text") or "") if _NUR_SEITE.match(s)]


def tep_seite_aus_diktat(intern, saetze):
    """Seite der Prothese aus dem Diktat: nur, wenn Sätze mit „TEP/Prothese“ genau eine Seite nennen („Coxarthrose links“ sagt
    nichts über die Prothese – nie raten)."""
    if _TEP_EIN not in (intern or ""):
        return intern
    seiten = set().union(*[_satz_seite(s) for s in saetze or [] if _PROTHESE_WORT.search(s) or _NUR_SEITE.match(s)] or [set()])
    return tep_seite_setzen(intern, seiten.pop()) if len(seiten) == 1 else intern


# „Iliosakralgelenk rechts a.-p.“ als eigener Satz = gesprochener Titel (eine Seite belegt), kein Befundsatz. Ein bloßer
# einseitiger Befund („Arthrose des ISG rechts“) macht den Titel nicht einseitig – meist sind beide aufgenommen (Georg).
_ISG_ANSAGE = re.compile(r"(?:^|(?<=[.!?\n])\s*)(?:röntgen\s+(?:de[sr]\s+)?)?(?:iliosa[kc]ralgelenke?s?|sa[kc]roiliakalgelenke?s?|isg)\s+"
                         r"(?P<seite>rechts|links)(?:\s+(?:a\.?\s?-?\s?p\b\.?|ap\b))?(?:\s+(?:unauffällig|regelrecht|normal))?\s*(?:[.:,\n]|$)\s*", re.I)
_ISG_SEITEN = re.compile(r"(?<![a-zäöü])(rechts|links|beid(?:seit|e)|bds)", re.I)


def isg_ansage(intern, ereignisse):
    """→ (intern, ereignisse): Titel nach der gesprochenen Untersuchung, die Ansage wird kein Befundsatz."""
    if not re.search(r"(?m)^## Iliosakralgelenke a\.-p\.\s*$", intern or ""):
        return intern, ereignisse
    if len({m.lower() for ev in ereignisse or [] for m in _ISG_SEITEN.findall((ev or {}).get("text") or "")}) > 1:
        return intern, ereignisse                 # beide Seiten genannt → Mehrzahl (Georg 27.12.2026: „meist sind es beide“)
    out = []
    for ev in ereignisse or []:
        text = (ev or {}).get("text") or ""
        m = _ISG_ANSAGE.search(text) if (ev or {}).get("art", "diktat") == "diktat" and text else None
        if m:
            intern = br.isg_zahl(re.sub(r"(?m)^## Iliosakralgelenke a\.-p\.\s*$", f"## Iliosakralgelenk {m.group('seite').lower()} a.-p.", intern))
            rest = text[m.end():]
            ev = dict(ev, text=text[:m.start()] + (" " if text[:m.start()].strip() else "") + rest[:1].upper() + rest[1:])
        out.append(ev)
    return intern, out


def _leistung_von(d, templates):
    """Leistung (cv) eines Brücken-dicts – Seite/Vorlage wie CasHinweis."""
    alle = cv.CasHinweis([d], templates).alle
    return alle[0] if len(alle) == 1 else None


def becken_huefte_kombi(roh, templates, unters=None):
    """Beckenübersicht + Hüfte (Hüftgelenk/Endoprothese) im Auftrag → EIN Brücken-dict mit der Kombi-Vorlage an der Stelle
    der ersten der beiden (Kürzel/Ziffer der Hüfte bleiben → IB Lab/HIPPO wie bisher). unters = Untersuchungen des Gerüsts
    (befundete/stornierte Leistungen zählen nicht). → (roh_neu, Beschreibung) bzw. (roh, None)."""
    roh = list(roh or [])
    templates = templates or {}
    kurz_offen = {str(l.kurz) for l in unters} if unters is not None else None
    becken, hueften = [], []
    for i, d in enumerate(roh):
        dd = d if isinstance(d, dict) else vars(d)
        if kurz_offen is not None and str(dd.get("kurz") or "") not in kurz_offen:
            continue
        l = _leistung_von(dd, templates)
        if l is None:
            continue
        if l.vorlage == BECKEN_VORLAGE:
            becken.append(i)
        elif l.vorlage in HUEFT_VORLAGEN:
            hueften.append((i, l))
    if not becken or not hueften:
        return roh, None
    seiten = {l.seite for _i, l in hueften if l.seite in ("rechts", "links", "beidseits")}
    seite = "beidseits" if ("beidseits" in seiten or {"rechts", "links"} <= seiten) else (seiten.pop() if seiten else "")
    tep = [l for _i, l in hueften if l.vorlage == "hüftprothese"]
    if tep and seite == "beidseits" and len(tep) == len(hueften) and KOMBI_TEP_BDS in templates:
        vorlage = KOMBI_TEP_BDS
    elif tep and KOMBI_TEP in templates:
        vorlage = KOMBI_TEP
    else:
        vorlage = KOMBI_VORLAGE
    if vorlage not in templates:
        return roh, None
    i0, _l0 = hueften[0]
    d0 = roh[i0] if isinstance(roh[i0], dict) else dict(vars(roh[i0]))
    neu = dict(d0, vorlage=vorlage, seite=seite or None)
    weg = set(becken) | {i for i, _l in hueften}
    ziel = min(weg)
    out = []
    for i, d in enumerate(roh):
        if i == ziel:
            out.append(neu)
        elif i not in weg:
            out.append(d)
    kurz = [str((roh[i] if isinstance(roh[i], dict) else vars(roh[i])).get("kurz") or "") for i in sorted(weg)]
    return out, f"Becken + Hüfte ({', '.join(kurz)}) → EIN Kombibefund {vorlage}{' ' + seite if seite else ''}"


# ── kaiscribe-diagnose-beschreibung-n12 (Gutachter g8 RH73 23.11.): Diktat beginnt mit „Hüftgelenk beidseits in 2 Ebenen.“,
# die CAS-Leistung ist „Becken“ → Georgs vidierter Befund nimmt die Hüft-Vorlage (Titel wie gesprochen). Der gesprochene
# Titel wählt die Vorlage, wenn er eine ANDERE Region der gleichen Gegend nennt (nur Becken ↔ Hüftgelenk, je EINE
# Untersuchung, ohne IB-Lab-Sätze, Prothese/Kombi bleiben). Nur-Befund-Weg (nur_befund.fall_rendern = EXE + Übung).
_TITEL_GEGEND = (
    (re.compile(r"^\s*(?:röntgen\s+(?:de[rs]\s+)?)?hüft(?:gelenk|e)", re.I), "hüftgelenk_in_2_ebenen"),
    (re.compile(r"^\s*(?:röntgen\s+(?:de[rs]\s+)?)?becken(?:übersicht)?\b", re.I), BECKEN_VORLAGE),
)
_TITEL_GEGEND_NICHT = re.compile(r"prothes|\btep\b|endo|becken.*hüft|hüft.*becken|axial|faux|lauenstein", re.I)


def vorlage_nach_titel(intern, ereignisse, templates, leistungen, ibl_saetze=()):
    """→ (intern, hinweis) – intern mit der Vorlage des gesprochenen Titels (erster Diktat-Satz) statt der CAS-Vorlage,
    sonst unverändert (hinweis "")."""
    templates = templates or {}
    erst = next((str(e.get("text") or "") for e in ereignisse or []
                 if isinstance(e, dict) and e.get("art") == "diktat" and str(e.get("text") or "").strip()), "")
    s = re.split(r"(?<=[.!?])\s+", erst.strip(), maxsplit=1)[0] if erst else ""
    if not s or ibl_saetze or not _nb_nur_titel(s) or _TITEL_GEGEND_NICHT.search(s):
        return intern, ""
    ziel = next((v for rx, v in _TITEL_GEGEND if rx.search(s)), None)
    if ziel is None or ziel not in templates:
        return intern, ""
    if len([z for z in (intern or "").split("\n") if _ist_titel(z)]) != 1:
        return intern, ""
    roh = [d if isinstance(d, dict) else dict(vars(d)) for d in leistungen or []]
    mit = [(i, _leistung_von(d, templates)) for i, d in enumerate(roh)]
    mit = [(i, l) for i, l in mit if l is not None and getattr(l, "vorlage", None)]
    paar = {"hüftgelenk_in_2_ebenen", BECKEN_VORLAGE}
    if len(mit) != 1 or mit[0][1].vorlage not in paar or mit[0][1].vorlage == ziel:
        return intern, ""
    i0, l0 = mit[0]
    t = s.lower()
    seite = "beidseits" if re.search(r"beid|bds|\bhüftgelenke\b|\bhüften\b", t) else \
        ("rechts" if re.search(r"\brechts?\b", t) else ("links" if re.search(r"\blinks?\b", t) else None))
    text = s.strip().rstrip(",.; ")
    if ziel == BECKEN_VORLAGE:
        seite, text = None, "Becken"
    neu = list(roh)
    neu[i0] = dict(roh[i0], vorlage=ziel, seite=seite, text=text)   # Seite nie aus dem alten CAS-Text („Hüften bds.“)
    try:
        g = geruest(neu, templates, None)
    except Exception:   # noqa: BLE001 – im Zweifel die CAS-Vorlage
        return intern, ""
    if g is None or not g.intern.strip() or len(g.titel) != 1:
        return intern, ""
    alt = templates.get(l0.vorlage, {}).get("display_name") or l0.vorlage
    return g.intern.strip(), (f"Vorlage nach gesprochenem Titel: „{g.titel[0]}“ statt „{alt}“ "
                              f"(CAS: {roh[i0].get('text') or roh[i0].get('kurz')})")


# ── Nachtrag 1 (Georg 18.12.2026 12:05, RH63 LWS mit Funktionsaufnahmen, rg Nur Befund): „Ich sag Funktionsaufnahmen und
# du schreibst es oben bei der LWS hin.“ Funktionsaufnahmen = Titel-Zusatz, kein Befundsatz: „Lendenwirbelsäule in 2 Ebenen
# mit Funktionsaufnahmen“ (Wortlaut kompakt.funktion_titel), gleich HWS/BWS. Kommt sie aus der CAS-Leistung (eigene oder
# geteilte Funktions-Leistung), wird der Funktions-Abschnitt EIN Abschnitt mit der Wirbelsäule (Befund beider Vorlagen, EIN
# Ergebnis ohne Doppel); diktiert → nur_befund-Befehl „funktion“ (titel_funktion). Test test_titel_seite_kombi.py.
FUNKTION_ZUSATZ = " mit Funktionsaufnahmen"
_WS_TITEL = re.compile(r"^(Halswirbelsäule|Lendenwirbelsäule|Brustwirbelsäule) in 2 Ebenen$", re.I)
_FUNKTION_TITEL = re.compile(r"^Funktionsaufnahmen der (Halswirbelsäule|Lendenwirbelsäule|Brustwirbelsäule)$", re.I)
_WS_REGION = {"hws": "Halswirbelsäule", "halswirbelsäule": "Halswirbelsäule", "lws": "Lendenwirbelsäule",
              "lendenwirbelsäule": "Lendenwirbelsäule", "bws": "Brustwirbelsäule", "brustwirbelsäule": "Brustwirbelsäule"}


def _teil_befund_ergebnis(t):
    """Abschnitt → (Befundzeilen, Ergebniszeilen) ohne Kopfzeilen."""
    bef, erg, sek = [], [], None
    for z in t["zeilen"][1:]:
        s = z.strip().lower().rstrip(":")
        if s in ("## befund", "## ergebnis"):
            sek = s
            continue
        if not z.strip():
            continue
        (erg if sek == "## ergebnis" else bef).append(z)
    return bef, erg


def funktion_zusammen(intern):
    """Abschnitt „<WS> in 2 Ebenen“ + „Funktionsaufnahmen der <WS>“ → EIN Abschnitt „<WS> in 2 Ebenen mit
    Funktionsaufnahmen“ (an der Stelle des ersten). → (intern, [Änderung …])."""
    teile = _abschnitte(intern)
    aend = []
    for ws in ("Halswirbelsäule", "Lendenwirbelsäule", "Brustwirbelsäule"):
        a = next((t for t in teile if (m := _WS_TITEL.match(t["titel"])) and m.group(1).lower() == ws.lower()), None)
        b = next((t for t in teile if (m := _FUNKTION_TITEL.match(t["titel"])) and m.group(1).lower() == ws.lower()), None)
        if a is None or b is None:
            continue
        ba, ea = _teil_befund_ergebnis(a)
        bb, eb = _teil_befund_ergebnis(b)
        erg, gesehen = [], set()
        for z in ea + eb:
            for x, e in br.saetze_mit_lage(z.strip()):
                s = z.strip()[x:e].strip()
                k = br.vorlage_normalisieren(s)
                if s and k not in gesehen:
                    gesehen.add(k)
                    erg.append(s)
        titel = a["titel"] + FUNKTION_ZUSATZ
        wt = [z for z in ba if re.match(r"\s*(?:die\s+)?\w*\s*weichteil", z, re.I)]   # Weichteil-Satz bleibt am Ende
        ba = [z for z in ba if z not in wt]
        neu = {"titel": titel, "zeilen": [f"## {titel}", "", "## Befund"] + ba + bb + wt
               + (["", "## Ergebnis", " ".join(erg)] if erg else [])}
        i = min(teile.index(a), teile.index(b))
        teile = [t for t in teile if t is not a and t is not b]
        teile.insert(i, neu)
        aend.append(f"{a['titel']} + {b['titel']} → {titel}")
    if not aend:
        return intern, []
    return "\n\n\n".join("\n".join(t["zeilen"]).strip() for t in teile).strip(), aend


# standardbefunde-ruecklauf-n3 (Georg Sheet Z18/Z32, 27.12.2026 08:24 „7. Ja“): zwei Untersuchungen im selben Auftrag, für die
# Georg EINEN Kombinationsbefund will – zusammengesetzt aus seinen Einzeltexten, jeder Satz nur einmal, nichts neu formuliert.
# grund/zusatz = Muster der Titel, dazu = Anfänge der Zusatz-Sätze, die es im Grund-Text nicht gibt, davor = vor diesem Satz.
KOMBI_ZWEI = (
    {"grund": re.compile(r"^Halswirbelsäule in 2 Ebenen(?P<funktion> mit Funktionsaufnahmen)?$", re.I),
     "zusatz": re.compile(r"^Schrägaufnahme/Neuroforaminaaufnahmen der Halswirbelsäule$", re.I),
     "titel": lambda m, _s: "Halswirbelsäule in 2 Ebenen" + (" mit Funktionsaufnahmen und Neuroforaminaaufnahmen" if m.group("funktion")
                                                             else " mit Neuroforaminaaufnahmen"),
     "dazu": re.compile(r"^(?:Pars interarticularis und Processus articulares:|Foramina intervertebralia:)", re.I)},
    {"grund": re.compile(r"^Handgelenk(?: (?P<seite>rechts|links|beidseits))? in 2 Ebenen$", re.I),
     "zusatz": re.compile(r"^Kahnbeinserie(?: (?P<seite>rechts|links|beidseits))?$", re.I),
     "titel": lambda _m, s: f"Handgelenk{' ' + s if s else ''} in 2 Ebenen und Kahnbeinserie",
     "dazu": re.compile(r"^Form, Größe und Stellung des Os scaphoideum", re.I),
     "nach": re.compile(r"^Die Stellung der einzelnen Handwurzelknochen", re.I)},
)
_KOMBI_VORLAGEN = (("halswirbelsäule_in_2_ebenen", "schrägaufnahme_der_halswirbelsäule"), ("handgelenk_in_2_ebenen", "naviculareserie"))


def _seite_paar(a, b):
    """Gemeinsame Seite zweier Untersuchungen: gleich bzw. eine ohne Seite → (True, Seite), sonst (False, "")."""
    a, b = (a or "").lower(), (b or "").lower()
    return (True, a or b) if not a or not b or a == b else (False, "")


def kombi_zusammen(intern, templates):
    """HWS (mit Funktion) + Neuroforamina bzw. Handgelenk + Kahnbeinserie → EIN Abschnitt. → (intern, [Änderung …])."""
    teile, aend = _abschnitte(intern), []
    norm = {_norm(z[a:e]) for g in _KOMBI_VORLAGEN for z in ((templates or {}).get(g[1]) or {}).get("body", "").split("\n")[1:]
            for a, e in br.saetze_mit_lage(z)}
    for r in KOMBI_ZWEI:
        a = [(t, m) for t in teile for m in [r["grund"].match(t["titel"])] if m]
        b = [(t, m) for t in teile for m in [r["zusatz"].match(t["titel"])] if m]
        if len(a) != 1 or len(b) != 1:
            continue
        (ta, ma), (tb, mb) = a[0], b[0]
        ok, seite = _seite_paar(ma.groupdict().get("seite"), mb.groupdict().get("seite"))
        if not ok:
            continue
        ba, ea = _teil_befund_ergebnis(ta)
        bb, eb = _teil_befund_ergebnis(tb)
        dazu = []                                      # Zusatz-Sätze bzw. Eigenes (IB Lab, Vorbefund); Gleiches nur einmal
        for z in bb:
            if r["dazu"].match(z.strip()) and not r.get("nach"):
                dazu.append(z)
                continue
            x = " ".join(z[p:e].strip() for p, e in br.saetze_mit_lage(z)
                         if r["dazu"].match(z[p:e].strip()) or _norm(z[p:e]) not in norm)
            if x and not re.fullmatch(r"[\wäöüß-]+:", x):
                dazu.append(x)
        if r.get("nach"):
            for i, z in enumerate(ba):
                st = [z[p:e].strip() for p, e in br.saetze_mit_lage(z)]
                j = next((j for j, x in enumerate(st) if r["nach"].match(x)), None)
                if j is not None:
                    ba[i], dazu = " ".join(st[:j + 1] + dazu + st[j + 1:]), []
                    break
        wt = [z for z in ba if re.match(r"\s*(?:die\s+)?\w*\s*weichteil", z, re.I)]
        ba = [z for z in ba if z not in wt]
        erg, gesehen = [], set()
        for z in ea + eb:
            for x, e in br.saetze_mit_lage(z.strip()):
                s = z.strip()[x:e].strip()
                k = br.vorlage_normalisieren(s)
                if s and k not in gesehen:
                    gesehen.add(k)
                    erg.append(s)
        titel = r["titel"](ma, seite)
        if seite and ma.groupdict().get("seite") is None:
            erg = [re.sub(r"^(Regelrechte Darstellung des Handgelenkes)\.$", rf"\1 {seite}.", x) for x in erg]
        if r.get("nach"):                              # Seite steht im Titel und beim Handgelenk
            erg = [re.sub(r"^(Regelrechte Darstellung des Os scaphoideum) (?:rechts|links|beidseits)\.$", r"\1.", x) for x in erg]
        neu = {"titel": titel, "zeilen": [f"## {titel}", "", "## Befund"] + ba + dazu + wt
               + (["", "## Ergebnis", " ".join(erg)] if erg else [])}
        i = min(teile.index(ta), teile.index(tb))
        teile = [t for t in teile if t is not ta and t is not tb]
        teile.insert(i, neu)
        aend.append(f"{ta['titel']} + {tb['titel']} → {titel}")
    if not aend:
        return intern, []
    return "\n\n\n".join("\n".join(t["zeilen"]).strip() for t in teile).strip(), aend


def fuss_gelenkwinkel_an(kuerzel=None):
    """Klassischer Weg: Schalter fuss_gelenkwinkel (nur_befund.fuss_gelenkwinkel_an)."""
    try:
        import nur_befund as _nb   # noqa: PLC0415 (nur_befund importiert dieses Modul)
        return _nb.fuss_gelenkwinkel_an(kuerzel)
    except Exception:              # noqa: BLE001 — ohne Regeldatei: wie bisher
        return False


def _aufnahmen_regeln(kuerzel=None, alle=False):
    """nur_befund_regeln.json → aufnahmen_vorlagen.vorlagen (nur Kürzel mit Schalter; alle=True: unabhängig davon)."""
    try:
        import nur_befund as _nb   # noqa: PLC0415 (nur_befund importiert dieses Modul)
        e = _nb.regeln().get("aufnahmen_vorlagen") or {}
        return e.get("vorlagen") or [] if alle or _nb._schalter_kuerzel(e, kuerzel) else []
    except Exception:              # noqa: BLE001 — ältere Fassung/ohne Regeldatei: wie bisher
        return []


def _aufnahme_tauschen(intern, r, templates, allein=False):
    """Abschnitt der Grund-Untersuchung bekommt Titel + Normaltext der zusätzlichen Aufnahme (Regel r, Wortlaut Georg).
    Ist der Abschnitt schon verändert, kommen nur die Sätze „dazu“ hinzu – nichts wird überschrieben. → (intern, ok)"""
    teile = _abschnitte(intern)
    kand = [t for t in teile if re.search(r["titel_grund"], t["titel"], re.I)]
    if len(kand) != 1:
        return intern, False
    t = kand[0]
    if re.search(r["titel_wort"], t["titel"], re.I):
        return intern, True                                     # steht schon im Titel
    v = r["allein"] if allein else r["kombi"]
    seite = re.search(r"\b(rechts|links|beidseits)\b", t["titel"], re.I)
    titel = t["titel"] + v["titel_dazu"] if v.get("titel_dazu") else v["titel"] + (" " + seite.group(1) if seite else "")
    bef, erg = _teil_befund_ergebnis(t)
    grund = (templates or {}).get(r["grund"]) or {}
    norm = {_norm(z[a:e]) for z in (grund.get("body") or "").split("\n")[1:] for a, e in br.saetze_mit_lage(z)}
    hat = [_norm(z[a:e]) for z in bef for a, e in br.saetze_mit_lage(z)]
    rein = norm - {""} <= set(hat)
    if rein and v.get("befund"):
        rest = []
        for z in bef:                                           # eigene Zeilen (IB Lab, Vorbefund) bleiben stehen
            x = " ".join(z[a:e].strip() for a, e in br.saetze_mit_lage(z) if _norm(z[a:e]) not in norm)
            if x.strip():
                rest.append(x)
        bef = [v["befund"]] + rest
    elif "\n" in v.get("dazu", ""):                              # eigene Zeilen („Foramina intervertebralia: …“)
        i = next((i for i, z in enumerate(bef) if re.match(r"\s*(?:die\s+)?\w*\s*weichteil", z, re.I)), len(bef))
        bef = bef[:i] + v["dazu"].split("\n") + bef[i:]
    elif v.get("dazu"):
        i = next((i for i, z in enumerate(bef) if re.search(r"weichteil", z, re.I)), None)
        if i is None:
            bef = bef + [v["dazu"]]
        else:
            z = bef[i]
            a = next(a for a, e in br.saetze_mit_lage(z) if re.search(r"weichteil", z[a:e], re.I))
            bef[i] = (z[:a].rstrip() + " " + v["dazu"] + " " + z[a:].lstrip()).strip()
    else:
        return intern, False
    s_ = " " + seite.group(1).lower() if seite else ""
    if v.get("titel_funktion") and FUNKTION_ZUSATZ.strip().lower() in t["titel"].lower():
        # Georg Sheet Z47 (27.12.2026 „7. Ja“): LWS + Funktion + Schrägaufnahmen = EIN Befund, Weichteilsatz zuletzt
        titel = v["titel_funktion"]
        w = [z[a:e].strip() for z in bef[:1] for a, e in br.saetze_mit_lage(z) if re.search(r"weichteil", z[a:e], re.I)]
        if w and rein and len(bef) > 1:
            bef = [bef[0].replace(w[0], "").strip()] + bef[1:] + w[:1]
        satz = re.findall(r"[^.]+\.", v["ergebnis"])
        hat_e = {_norm(x) for x in satz}
        eig = [z[a:e].strip() for z in erg for a, e in br.saetze_mit_lage(z)]
        if any(_norm(x) in hat_e for x in eig):
            erg = [" ".join([x.strip() for x in satz] + [x for x in eig if _norm(x) not in hat_e])]
    if _norm(re.sub(r"\s+(?:rechts|links|beidseits)(?=\.)", "", " ".join(erg))) in ("", _norm(grund.get("ergebnis") or "")):
        erg = [v["ergebnis"].replace("{s}", s_)]
    t["zeilen"] = [f"## {titel}", "", "## Befund"] + bef + ["", "## Ergebnis"] + erg
    return "\n\n\n".join("\n".join(x["zeilen"]).strip() for x in teile).strip(), True


_AUF_NEG = re.compile(r"(?<![a-zäöüß])(?:kein\w*|ohne|nicht|unauffällig\w*|regelrecht\w*|normal\w*|empfohlen)(?![a-zäöüß])", re.I)
_AUF_NICHT_DISLOZIERT = re.compile(r"\bnicht[- ](?:dislozierte?|verschobene?)\w*|\bohne\s+(?:\w+\s+)?(?:dislokation|verschiebung)\b", re.I)


def aufnahmen_abgleich(intern, diktiert, kuerzel=None):
    """Normalsätze der zusätzlichen Aufnahme, denen ein diktierter Befund widerspricht, fallen weg (bzw. „ersatz“);
    der Befund rückt an die Stelle des Normalsatzes, wenn er hinter dem Weichteil-Satz stünde."""
    regeln_ = _aufnahmen_regeln(kuerzel)
    regeln_ = regeln_ + [r for r in _aufnahmen_regeln(alle=True) if r.get("abgleich_alle") and r not in regeln_]
    if not regeln_:
        return intern
    dik = [z[a:e].strip() for d in diktiert or () for z in (d or "").split("\n") for a, e in br.saetze_mit_lage(z)]
    # „Nicht dislozierte Fraktur“, „Fraktur ohne Dislokation“ ist ein Befund, keine Verneinung (Georg 27.12.2026, Punkt 7)
    dik = [d for d in dik if d and not _AUF_NEG.search(_AUF_NICHT_DISLOZIERT.sub("", d))]
    teile, neu = _abschnitte(intern), False
    for t in teile:
        r = next((r for r in regeln_ if r.get("titel_abgleich") and re.search(r["titel_abgleich"], t["titel"], re.I)
                  or t["titel"].lower().startswith(tuple(
            (r[k].get("titel") or "\0").lower() for k in ("kombi", "allein"))) or (r["kombi"].get("titel_dazu")
            and t["titel"].lower().endswith(r["kombi"]["titel_dazu"].lower()))), None)
        if r is None:
            continue
        ende = next((i for i, z in enumerate(t["zeilen"]) if z.strip().lower().startswith("## ergebnis")), len(t["zeilen"]))
        for w in r.get("weg") or []:
            bef = next((d for d in dik if re.search(w["wenn"], d, re.I)), None)
            if not bef:
                continue
            for i in range(1, ende):
                z = t["zeilen"][i]
                teil = [z[a:e].strip() for a, e in br.saetze_mit_lage(z)]
                j = next((j for j, x in enumerate(teil) if re.search(w["satz"], x)), None)
                if j is None:
                    continue
                teil[j] = w.get("ersatz") or ""
                b = bef if bef.endswith((".", "!", "?")) else bef + "."
                if b in teil[j + 1:] and any(re.search(r"weichteil", x, re.I) for x in teil[j + 1:teil.index(b, j + 1)]):
                    teil.pop(teil.index(b, j + 1))
                    teil.insert(j + (1 if teil[j] else 0), b)
                t["zeilen"][i], neu = " ".join(x for x in teil if x), True
    return "\n\n\n".join("\n".join(x["zeilen"]).strip() for x in teile).strip() if neu else intern


def aufnahmen_leistung(intern, leistungen, templates, kuerzel=None):
    """Zusätzliche Aufnahme laut Leistungstext („LWS mit Schrägaufnahmen“, „Brustwirbelsäule + Funktion“)."""
    for r in _aufnahmen_regeln(kuerzel):
        for l in leistungen or []:
            t = str((l if isinstance(l, dict) else vars(l)).get("text") or getattr(l, "label", "") or "")
            if re.search(r["leistung"], t, re.I) and re.search(r"(?<![a-zäöüß])(?:" + r["region_wort"] + r")", t, re.I):
                intern, _ok = _aufnahme_tauschen(intern, r, templates,
                                                 allein=bool(re.match(r"\W*(?:" + r["leistung"] + ")", t, re.I)))
    return intern


_FUNKTION_WORT = r"f[iu]nktions?-?\s*aufnahmen?"


def _zwei_ansagen(text, wort):
    """„LWS mit Funktionsaufnahmen und Schrägaufnahmen.“ → „LWS mit Funktionsaufnahmen. Schrägaufnahmen.“ (beide Reihenfolgen,
    auch „Funktions- und Schrägaufnahmen“); nur eine Aufzählung von Aufnahmen, nie ein Befundsatz."""
    ende = r"(?=\s*(?:$|[.,:!\n]))"
    und = r"\s*(?:,|,?\s*(?:und|sowie|plus))\s+(?:mit\s+)?"
    text = re.sub(rf"(?i)(mit\s+)f[iu]nktions?-?{und}({wort}){ende}", r"\1Funktionsaufnahmen. \2", text)
    text = re.sub(rf"(?i)(mit\s+{_FUNKTION_WORT}){und}({wort}){ende}", r"\1. \2", text)
    m = re.search(rf"(?i)(mit\s+{wort}){und}({_FUNKTION_WORT}){ende}", text)
    return text[:m.end(1)] + ". " + text[m.start(m.lastindex):] if m else text


def aufnahmen_ansage(intern, ereignisse, templates, kuerzel=None):
    """Angesagte zusätzliche Aufnahme im Diktat („LWS in 2 Ebenen mit Schrägaufnahmen.“, „Tunnelaufnahme rechts
    unauffällig.“) → Gerüst mit dem passenden Normalbefund, die Ansage selbst wird nie ein Befundsatz. Nur eine Ansage:
    „Schrägaufnahmen empfohlen“ oder „In den Schrägaufnahmen Spondylolyse …“ bleibt wörtlich. → (intern, ereignisse)"""
    regeln_ = _aufnahmen_regeln(kuerzel)
    if not regeln_ or not (intern or "").strip():
        return intern, ereignisse
    out = []
    for ev in ereignisse or []:
        text = (ev or {}).get("text") or ""
        if (ev or {}).get("art", "diktat") == "diktat" and text:
            for r in regeln_:                                   # „mit Funktions- und Schrägaufnahmen“ = zwei Ansagen
                if any(re.search(r["titel_grund"], t["titel"], re.I) for t in _abschnitte(intern)):
                    text = _zwei_ansagen(text, r["wort"])
            for r in regeln_:
                if not any(re.search(r["titel_grund"], t["titel"], re.I) for t in _abschnitte(intern)):
                    continue
                m = re.compile(
                    r"(?P<vor>^|(?<=[.!?\n])\s*)(?P<nur>nur\s+)?(?:röntgen\s+)?"
                    r"(?P<kopf>(?:der\s+|des\s+)?(?:" + r["region_wort"] + r")(?:\s+(?:rechts|links|beidseits))?(?:\s+in\s+(?:2|zwei)\s+ebenen)?"
                    r"(?:\s+(?:rechts|links|beidseits))?\s*,?\s*)?"
                    r"(?:(?:mit|und|sowie|plus|inklusive|inkl\.)\s+)?(?:einer\s+)?" + r["wort"] +
                    r"(?:\s+(?:der|des|vom)\s+(?:(?:rechten|linken)\s+)?(?:" + r["region_wort"] + r"))?"
                    r"(?P<seite>\s+(?:rechts|links|beidseits))?"
                    r"(?=\s*(?:$|[.,:!\n]|(?:ist\s+|sind\s+)?(?:unauffällig|o\.\s?b|regelrecht|normal)))(?P<ende>\s*[.,:]\s*)?", re.I).search(text)
                if not m:
                    continue
                neu, ok = _aufnahme_tauschen(intern, r, templates, allein=bool(m.group("nur")))
                if not ok:
                    continue
                intern = neu
                kopf = (m.group("kopf") or "").strip(" ,")
                seite = (m.group("seite") or "").strip()
                rest = text[m.end():]
                ende = m.group("ende") or ""
                if re.match(r"\s*(?:ist\s+|sind\s+)?(?:unauffällig|o\.\s?b|regelrecht|normal)", rest, re.I) or seite or kopf:
                    ansage = " ".join(x for x in (kopf or r["region"], seite) if x)
                    if not ende and rest.strip():
                        ansage += " "
                    text = text[:m.start()] + m.group("vor") + ansage + ende + rest
                else:
                    text = text[:m.start()] + m.group("vor") + (rest[:1].upper() + rest[1:])
                ev = dict(ev, text=text)
        out.append(ev)
    return intern, out


def titel_funktion(intern, region=""):
    """Diktiertes „Funktionsaufnahmen“ (Befehl): Titel der Wirbelsäule (region „hws“/„lws“/… bzw. die einzige
    Wirbelsäule im Befund) bekommt „ mit Funktionsaufnahmen“. → (intern, Titel oder "" wenn nicht eindeutig)."""
    zeilen = (intern or "").split("\n")
    ws = _WS_REGION.get((region or "").lower(), "")
    kand = [i for i, z in enumerate(zeilen) if _ist_titel(z) and (m := re.match(
        r"^(Halswirbelsäule|Lendenwirbelsäule|Brustwirbelsäule) in 2 Ebenen", z.strip()[3:].strip(), re.I))
        and (not ws or m.group(1).lower() == ws.lower())]
    if len(kand) != 1:
        return intern, ""
    t = zeilen[kand[0]].strip()[3:].strip()
    if "funktion" not in t.lower():
        m = re.match(r"^(\w+ in 2 Ebenen) mit (?:zusätzlichen )?((?:Schräg|Neuroforamina)aufnahmen)$", t, re.I)
        t = f"{m.group(1)}{FUNKTION_ZUSATZ} und {m.group(2)}" if m else t + FUNKTION_ZUSATZ
        zeilen[kand[0]] = "## " + t
    return "\n".join(zeilen), t


def abschnitte_zahl(unters):
    """Erwartete Zahl der Gerüst-Abschnitte zu den Untersuchungen (untersuchungen()): Becken + Hüfte(n) = EIN Kombibefund,
    Wirbelsäule + ihre Funktionsaufnahmen = EIN Abschnitt (Übungs-Parität, Lücken-Prüfung)."""
    v = [getattr(l, "vorlage", None) for l in unters or []]
    n = len(v)
    if BECKEN_VORLAGE in v and any(x in HUEFT_VORLAGEN for x in v):
        n -= sum(1 for x in v if x == BECKEN_VORLAGE or x in HUEFT_VORLAGEN) - 1
    for grund, funk in cv.FUNKTION_VORLAGEN.values():
        if grund in v and funk in v:
            n -= 1
    for grund, zusatz in _KOMBI_VORLAGEN:              # HWS + Neuroforamina, Handgelenk + Kahnbeinserie = EIN Abschnitt
        a, b = ([l for l in unters or [] if getattr(l, "vorlage", None) == x] for x in (grund, zusatz))
        if len(a) == len(b) == 1 and _seite_paar(getattr(a[0], "seite", ""), getattr(b[0], "seite", ""))[0]:
            n -= 1
    return n


def geruest(leistungen, templates, ctx=None, ibl_bausteine=None, weg=(), mammo=False):
    """Befund beim Öffnen (Phase 1, Quelle CAS-Leistung): je Untersuchung Langform-Titel + Normaltext + IB Lab. Ohne
    Modell. Mammo-Auftrag → None (mammo=True, §14 Nur-Befund: EIN Mammo-Abschnitt, mammo_abschnitt). ctx =
    pipeline.Kontext (cas/ibl/vorbefund); er wird nicht verändert."""
    import kompakt as kp   # noqa: PLC0415 (kompakt importiert pipeline)
    templates = templates or {}
    cas = _cas(leistungen, templates)
    if not aktiv(cas, templates, mammo=mammo):
        return None
    if mammo and mammo_auftrag(cas):
        return _mammo_geruest(leistungen, templates, cas, ctx, ibl_bausteine, weg)
    unters = [l for l in untersuchungen(cas, templates) if l not in weg]
    if not unters:
        return None
    roh = [] if isinstance(leistungen, cv.CasHinweis) else [
        d for d in leistungen or [] if not any(str((d if isinstance(d, dict) else vars(d)).get("kurz") or "") == w.kurz
                                               for w in weg)]
    k2 = dataclasses.replace(ctx) if ctx is not None else None
    if k2 is not None and weg:
        k2.cas = cas_ohne(k2.cas, weg)
    roh, kombi = becken_huefte_kombi(roh, templates, unters) if roh else (roh, None)
    if kombi:                     # Georg 18.12.2026: Becken + Hüfte = IMMER EIN Kombibefund (Kombi-Vorlage)
        if k2 is not None:
            alt = k2.cas
            k2.cas = cv.CasHinweis(roh, templates)
            k2.cas.nachbefund = getattr(alt, "nachbefund", None)
            k2.cas.dexa = list(getattr(alt, "dexa", []) or [])
            if getattr(k2, "leistungen", None):
                k2.leistungen = list(roh)
            k2.log(f"[GERÜST] {kombi}")
    v = kp.vorschlag(roh, templates, senf=None, ctx=k2, ibl_bausteine=ibl_bausteine, funktion_ein=False)
    if not v.text.strip():
        if ns.aktiv(cas, getattr(ctx, "kuerzel", None)):
            # kaiscribe-nervensono-n1 (Georg 17.12.2026, §15): Nervensono öffnet GANZ leer (kein Titel, kein Normaltext,
            # kein Ergebnis) – trotzdem ein Gerüst (leer), damit Nur-Befund/Live wie gewohnt laufen
            nh = nbf_hinweise(cas) or nbf_hinweise(ctx.cas if ctx is not None else None)   # §16 „bereits befundet“
            return Geruest(text="", intern="", hinweise=list(nh), titel=[], leistungen=unters, ibl=v.ibl)
        return None
    text, pruef = kp._pruef_heraus(v.text)
    hinweise = [re.sub(r"^\s*⚠\s*(?:Prüfen:\s*)?", "", z).strip() for _t, _v, z in pruef]
    hinweise = [h if "prüfen" in h.lower() else h + " – bitte prüfen" for h in hinweise]
    hinweise += [h for h in v.hinweise if h not in hinweise]
    nh = nbf_hinweise(cas) or nbf_hinweise(ctx.cas if ctx is not None else None)   # kaiscribe-nachbefund-n1
    hinweise = nh + [h for h in hinweise if h not in nh]
    intern = text.strip()
    if ns.aktiv(cas, getattr(ctx, "kuerzel", None)):   # kaiscribe-nervensono-n1: Blockade-Gerüst nie mit „Unauffälliger Befund.“
        intern = ns.geruest_anpassen(intern, cas)
    intern, _t_aend = titel_normieren(intern)     # Georg 18.12.2026: nie „Hüftprothese“, Kombi-Titel mit Seite
    intern, _f_aend = funktion_zusammen(intern)   # Nachtrag 1: Funktionsaufnahmen = Titel-Zusatz der Wirbelsäule
    intern, _z_aend = kombi_zusammen(intern, templates)      # Georg 27.12.2026: HWS + Neuroforamina, Handgelenk + Kahnbein
    if kombi and _TEP_EIN in intern:                         # Georg 27.12.2026: Seite der Hüftprothese laut Leistung
        intern = tep_becken_ergebnis(tep_seite_setzen(intern, tep_seite_leistung(leistungen, templates)))
    intern = aufnahmen_leistung(intern, roh or unters, templates, getattr(ctx, "kuerzel", None))   # Georg 26.12.2026
    hinweise += [h for h in seite_fehlt(intern) if h not in hinweise]
    # kaiscribe-normalsatz-endgueltig-n1: Gerüst beim Öffnen (IB-Lab-/Vorbefund-Befunde) → Normalsatz-Abgleich
    intern, ns_h = normalsatz_abgleich(intern, getattr(ctx, "kuerzel", None))
    hinweise += [h for h in ns_h if h not in hinweise]
    titel = [z.strip()[3:].strip() for z in intern.split("\n") if _ist_titel(z)]
    text_b = ergebnis_anzeige(intern, getattr(ctx, "kuerzel", None))   # RH43: rg je Untersuchung, sonst (b)
    if text_b == intern and len(unters) == 1:
        # kaiscribe-uebung-geruest-fehlt-n1 (Soll-Fall Phlebo bds.): eine Untersuchung mit mehreren Ergebnis-Zeilen
        # (Phlebographie beider Beine: je Seite) → nummeriert wie nach dem Diktat („Alles unauffällig“), Regel phlebo-vorlage-cas
        text_b = br.ergebnis_nummerieren(intern)
    return Geruest(text=text_b, intern=intern, hinweise=hinweise, titel=titel, leistungen=unters, ibl=v.ibl)


def _mammo_geruest(leistungen, templates, cas, ctx, ibl_bausteine, weg):
    """§14: Mammo-Auftrag im Nur-Befund-Gerüst – Mammo-Abschnitt an der CAS-Stelle der ersten Mammo-Leistung, übrige
    Untersuchungen (selten, z. B. Mammo + Thorax) wie immer über geruest()."""
    mammo_l = [l for l in mammo_leistungen(cas, templates) if l not in weg]
    if not mammo_l:
        return None
    vb = getattr(ctx, "vorbefund", None) if ctx is not None else None
    roh = list(getattr(ctx, "leistungen", None) or []) if ctx is not None else []
    if not roh and not isinstance(leistungen, cv.CasHinweis):
        roh = [d if isinstance(d, dict) else vars(d) for d in leistungen or []]
    m_text, m_hin = mammo_abschnitt(mammo_l, templates, vb, roh)
    andere = [l for l in untersuchungen(cas, templates) if l not in weg]
    g = None
    if andere and not isinstance(leistungen, cv.CasHinweis):
        mk_kurz = {str(l.kurz or "") for l in mammo_l}
        ohne = [d for d in leistungen or []
                if str((d if isinstance(d, dict) else vars(d)).get("kurz") or "") not in mk_kurz]
        k2 = dataclasses.replace(ctx) if ctx is not None else None
        if k2 is not None:
            k2.cas = cas_ohne(k2.cas, mammo_l)
        g = geruest(ohne, templates, k2, ibl_bausteine, weg)
    teile = [m_text]
    hinweise = list(m_hin)
    titel_andere, ibl = [], None
    if g is not None and g.intern.strip():
        pos = {id(l): i for i, l in enumerate(getattr(cas, "alle", []) or [])}
        vor = pos.get(id(mammo_l[0]), 0) <= min(pos.get(id(l), 0) for l in andere)
        teile = [m_text, g.intern] if vor else [g.intern, m_text]
        hinweise += [h for h in g.hinweise if h not in hinweise]
        titel_andere, ibl = list(g.titel), g.ibl
    nh = nbf_hinweise(cas) or nbf_hinweise(ctx.cas if ctx is not None else None)   # §16 „bereits befundet“
    hinweise = nh + [h for h in hinweise if h not in nh]
    intern = "\n\n\n".join(t.strip() for t in teile if t.strip())
    titel = [z.strip()[3:].strip() for z in intern.split("\n") if _ist_titel(z)]
    return Geruest(text=ergebnis_anzeige(intern, getattr(ctx, "kuerzel", None)), intern=intern, hinweise=hinweise,
                   titel=titel or titel_andere,
                   leistungen=mammo_l + andere, ibl=ibl)


def ibl_teile_aus_normal(ibl_geruest, normal_intern):
    """kaiscribe-uebung-geruest-fehlt-n1 (Soll-Fall RH57, 12.12.2026): Die IB-Lab-Teile, die nach dem Diktat wörtlich
    bleiben, sind die Teile, die rechts STEHEN – seit 3.35.12 die des Normal-Gerüsts (Normaltext + IB-Lab-Werte), nicht
    mehr das nackte IB-Lab-Gerüst (Titel + Ergebnis). Sonst verlor z. B. die Ganzbeinaufnahme bei „Alles unauffällig“
    bzw. „Kniegelenk: …“ ihren ganzen Normaltext. Je IB-Lab-Teil der passende Teil des Normal-Gerüsts (intern, Ergebnis
    je Teil), ohne Gegenstück bleibt der IB-Lab-Teil."""
    g_text, n_text = (ibl_geruest or "").strip(), (normal_intern or "").strip()
    if not g_text or not n_text:
        return ibl_geruest
    gb = [b for b in bf.bloecke(g_text) if b["titel"] and (b["befund"] or b["ergebnis"])]
    nb = [b for b in bf.bloecke(n_text) if b["titel"] and (b["befund"] or b["ergebnis"])]
    if not gb or not nb:
        return ibl_geruest
    teile, benutzt = [], set()
    for g in gb:
        k = next((j for j, n in enumerate(nb) if j not in benutzt and bf._passt(g, n)), None)
        if k is None:
            teile.append(bf._teil_text(g_text, g).strip())
            continue
        benutzt.add(k)
        teile.append(bf._teil_text(n_text, nb[k]).strip())
    return "\n\n\n".join(teile)


def abschluss(report_teile, ibl_geruest, diktat, b_form=True, normal_intern=None, kuerzel=None):
    """Gerüst-Modus nach dem Diktat (EXE + Übung): IB-Lab-Teile bleiben wie bisher wörtlich (geruest_erhalten NUR mit den
    IB-Lab-Teilen – Normalteile nicht diktierter Untersuchungen folgen der Regel „nicht diktiert“ bzw. „Rest
    unauffällig“), danach Ergebnis (b). normal_intern = Geruest.intern: die IB-Lab-Teile so, wie sie im Normal-Gerüst
    stehen (mit Normaltext, ibl_teile_aus_normal). kuerzel: RH43 – Ergebnis je Untersuchung (Schalter) statt (b).
    → (report, hinweise)."""
    if normal_intern and (ibl_geruest or "").strip():
        ibl_geruest = ibl_teile_aus_normal(ibl_geruest, normal_intern)
    report, gh = (bf.geruest_erhalten(ibl_geruest, report_teile, diktat) if (ibl_geruest or "").strip()
                  else (report_teile, []))
    # kaiscribe-normalsatz-endgueltig-n1: Schlussschritt Normalsatz-Abgleich (IB-Lab-Teile + KI-Teile)
    report, ns_h = normalsatz_abgleich(report, kuerzel)
    gh = list(gh) + [h for h in ns_h if h not in gh]
    return (ergebnis_anzeige(report, kuerzel) if b_form else report), gh


# ───────────────────────────── Grau = eingesetzt (nur Anzeige) ─────────────────────────────
def _norm(s):
    return br.vorlage_normalisieren(_NUM.sub("", s or "")).strip()


def normal_saetze(templates, extra=""):
    """Normalisierte Sätze aller Vorlagen (Befund + Normal-Ergebnis) + der Sätze aus extra (Gerüst)."""
    menge = set()
    for t in (templates or {}).values():
        if not isinstance(t, dict):
            continue
        for quelle in (t.get("body") or "", t.get("ergebnis") or ""):
            for a, e in br.saetze_mit_lage(quelle):
                n = _norm(quelle[a:e])
                if n:
                    menge.add(n)
    dazu = "\n".join(v.get(k) or "" for r in _aufnahmen_regeln(alle=True) for v in (r["kombi"], r["allein"])
                     for k in ("befund", "dazu", "ergebnis"))
    for z in ((extra or "") + "\n" + dazu).split("\n"):
        if _ist_titel(z) or z.strip().startswith("## "):
            continue
        for a, e in br.saetze_mit_lage(z):
            n = _norm(z[a:e])
            if n:
                menge.add(n)
    return menge


def graue_stellen(text, saetze_menge):
    """[(start, ende)] (Zeichen-Offsets in text) der Sätze, die eingesetzt und nicht diktiert sind (normalisiert in
    saetze_menge). Überschriften nie. Nur Anzeige – nach CAS geht der Text ohne Markierung."""
    out, pos = [], 0
    for z in (text or "").split("\n"):
        if not z.strip().startswith("## "):
            m = _NUM.match(z)
            off = m.end() if m else 0
            rumpf = z[off:]
            for a, e in br.saetze_mit_lage(rumpf):
                n = _norm(rumpf[a:e])
                if n and n in saetze_menge:
                    s = a + len(rumpf[a:e]) - len(rumpf[a:e].lstrip())
                    out.append((pos + off + s, pos + off + e))
        pos += len(z) + 1
    return out


def tk_index(text, offset):
    """Zeichen-Offset → Tk-Index „Zeile.Spalte“ (Zeilen ab 1)."""
    vor = (text or "")[:offset]
    return f"{vor.count(chr(10)) + 1}.{len(vor) - (vor.rfind(chr(10)) + 1)}"


# ───────────────────────────── Live-Stand während des Diktats ─────────────────────────────
@dataclass
class Live:
    text: str = ""                          # Anzeige (Variante b)
    diktiert: List[tuple] = field(default_factory=list)   # [(start, ende)] farbig
    grau: List[tuple] = field(default_factory=list)       # [(start, ende)] grau (unverändert eingesetzt)
    hinweise: List[str] = field(default_factory=list)     # Hinweisleiste („nicht zugeordnet“, „nicht durchgeführt“)
    befehl: str = ""
    intern: str = ""                                      # Stand vor ergebnis_b (je Abschnitt ein Ergebnis; nur_befund)
    umgeschrieben: dict = field(default_factory=dict)     # RH43: diktierter Satz → ohne Regionswort (nur_befund)
    platziert: set = field(default_factory=set)           # n3: Wirbelsäulen-Beschreibung steht schon richtig (nicht verschieben)


def _abschnitte(intern):
    """intern → [{titel, zeilen}] je Untersuchung (Zeilen inkl. Titel)."""
    teile, akt = [], None
    for z in (intern or "").split("\n"):
        if _ist_titel(z):
            akt = {"titel": z.strip()[3:].strip(), "zeilen": [z]}
            teile.append(akt)
        elif akt is not None:
            akt["zeilen"].append(z)
        elif z.strip():
            akt = {"titel": "", "zeilen": [z]}
            teile.append(akt)
    return teile


def _ziel_abschnitt(satz, teile, aktuell, genau=False):
    """Satz → (Index des Abschnitts, Satzkopf nennt die Region): Region im Satzkopf („Schulter: …“), sonst Befund-Begriff
    (Coxarthrose → Hüfte), sonst der zuletzt genannte Abschnitt, sonst der einzige. Index None = nicht zuzuordnen."""
    if genau and _nur_region(satz):   # n5 (RH49): ganzer gesprochener Titel („Farbcodierte Duplexsonographie der
        reg = cv.regionen(satz)        # Halsgefäße, Kontrolle.“) – Region steht nicht in den ersten Wörtern
        k = [i for i, t in enumerate(teile) if cv.regionen(t["titel"]) & reg]
        if len(k) == 1:
            return k[0], True
    kopf_text = satz.split(":", 1)[0] if ":" in satz[:60] else cv.kopf(satz)
    kopf_reg = cv.regionen(kopf_text)
    for quelle in (kopf_reg, cv.inhalt_regionen(satz)[0]):
        if not quelle:
            continue
        seite = br.wid_seite(kopf_text)
        k = [i for i, t in enumerate(teile) if cv.regionen(t["titel"]) & quelle
             and (seite not in ("rechts", "links") or br.wid_seite(t["titel"]) in ("", seite, "beidseits"))]
        if len(k) == 1:
            return k[0], quelle is kopf_reg
        if len(k) > 1 and genau and seite in ("rechts", "links"):
            # n9 (Gutachter g5 kp RH80 03.12.): „Links Coxarthrose …“ bei Hüft-TEP (Titel ohne Seite) + „Hüftgelenk links“
            # → der Abschnitt mit DIESER Seite im Titel (vorher nahm der TEP-Abschnitt die Befunde der anderen Hüfte)
            gs = [i for i in k if br.wid_seite(teile[i]["titel"]) == seite]
            if len(gs) == 1:
                return gs[0], quelle is kopf_reg
        if len(k) > 1 and quelle is kopf_reg and genau:
            # kaiscribe-diagnose-beschreibung-n3 (Stufe 5): „Handgelenk rechts …“ bei Hand + Handgelenk (beide Region
            # hand) → der Abschnitt, dessen Titel das erste Wort des Kopfes trägt
            w1 = (re.findall(r"[a-zäöüß]{3,}", kopf_text.lower()) or [""])[0]
            gl = [i for i in k if w1 and re.match(rf"{w1}\b", teile[i]["titel"].lower())]
            if len(gl) == 1:
                return gl[0], True
        if len(k) > 1 and aktuell in k:
            return aktuell, quelle is kopf_reg
    if aktuell is not None:
        return aktuell, False
    return (0, False) if len(teile) == 1 else (None, False)


def _ohne_kopf(satz):
    if ":" in satz[:60]:
        kopf, rest = satz.split(":", 1)
        if cv.regionen(kopf) and rest.strip():
            r = rest.strip()
            return r[0].upper() + r[1:]
    return satz.strip()


# kaiscribe-rh43-ergebnis-je-untersuchung-n1 (Georg 18.12.2026, RH43 „Bei RH 43 steht dann im Ergebnis Schulter bds und
# Kniegelenk bds. Das soll dort nicht so hin.“): das Regionswort am Satzanfang („Schulter beidseits …“, „Kniegelenk
# beidseits …“, „Knie rechts …“) steuert nur die Zuordnung zum Abschnitt und wird in Befund UND Ergebnis gestrichen, wenn
# der Abschnittstitel Region + Seite schon nennt. Die Seite bleibt nur, wenn sie vom Titel abweicht bzw. beim
# beidseitigen Titel nur eine Seite gemeint ist („Rechts …“). Satz danach groß. Nur Wörter, deren Stamm ein Titelwort
# beginnt („Schulter“ ↔ „Schultergelenk“, „Knie“ ↔ „Kniegelenk“) – „AC-Gelenk …“, „Handgelenk …“ im Hand-Titel,
# „Patella …“ bleiben (eigene Struktur).
_SEITE_WORT = {"rechts": "rechts", "re.": "rechts", "re": "rechts", "rechtsseitig": "rechts", "rechtsseits": "rechts",
               "links": "links", "li.": "links", "li": "links", "linksseitig": "links", "linksseits": "links",
               "beidseits": "beidseits", "bds.": "beidseits", "bds": "beidseits", "beiderseits": "beidseits",
               "beidseitig": "beidseits"}
_SEITE_VOR = {"rechte": "rechts", "rechtes": "rechts", "rechter": "rechts", "rechten": "rechts", "linke": "links",
              "linkes": "links", "linker": "links", "linken": "links", "beide": "beidseits", "beiden": "beidseits"}


def titel_seite(titel):
    """Seite eines Abschnittstitels: „rechts“ | „links“ | „beidseits“ | "" (ohne Seite)."""
    t = (titel or "").lower()
    if re.search(r"(?<![a-zäöüß])(?:beidseits|beiderseits|bds\.?|beider|beide)(?![a-zäöüß])", t):
        return "beidseits"
    r = bool(re.search(r"(?<![a-zäöüß])(?:rechts|rechte[nrs]?)(?![a-zäöüß])", t))
    li = bool(re.search(r"(?<![a-zäöüß])(?:links|linke[nrs]?)(?![a-zäöüß])", t))
    return "beidseits" if r and li else "rechts" if r else "links" if li else ""


def _region_wort_passt(wort, titel_worte, titel_reg):
    w = wort.lower().strip(",:;()")
    reg = cv.regionen(w)
    if not reg or not (reg & titel_reg):
        return False
    if wort.strip(",:;()").isupper() and 2 <= len(w) <= 4:      # LWS/HWS/ISG im Titel „Lendenwirbelsäule …“
        return reg <= titel_reg
    stamm = re.sub(r"(?:es|e|s|n)$", "", w)
    return len(stamm) >= 3 and any(tw.startswith(stamm) for tw in titel_worte)


_MODALITAET_VOR = re.compile(r"(?:sonographie|sonografie|sono|ultraschall|röntgen)$", re.I)


def regionswort_weg(satz, titel):
    """„Schulter beidseits geringe … .“ im Abschnitt „Schultergelenk beidseits in 2 Ebenen“ → „Geringe … .“;
    „Knie rechts kleiner Erguss.“ im Abschnitt „Kniegelenk beidseits …“ → „Rechts kleiner Erguss.“ (Seite bleibt)."""
    s = (satz or "").strip()
    worte = s.split()
    if len(worte) < 3 or ":" in s[:60]:
        return s
    titel_worte = [w.lower() for w in re.findall(r"[\wäöüß-]+", titel or "")]
    titel_reg = cv.regionen(titel or "")
    if not titel_reg:
        return s
    i, seite = 0, ""
    if worte[0].lower() in _SEITE_VOR:                       # „Rechtes Kniegelenk …“
        seite, i = _SEITE_VOR[worte[0].lower()], 1
    # kaiscribe-rh76-n2 (Georg 19.12.2026 Nachtrag 4.1/5.2, RH36): „Sonographie Abdomen mäßiggradige Steatosis hepatis“ –
    # Modalität + Regionswort am Satzanfang ist nur Zuordnung (RH43 auch für Sono), nie Befund-/Ergebnistext
    if i == 0 and len(worte) >= 4 and _MODALITAET_VOR.match(worte[0]):
        j = 2 if worte[1].lower() in ("des", "der", "vom", "von") else 1
        if _region_wort_passt(worte[j], titel_worte, titel_reg):
            i = j
    if i >= len(worte) or not _region_wort_passt(worte[i], titel_worte, titel_reg):
        return s
    i += 1
    while i < len(worte) and worte[i].lower().strip(",:;") in _SEITE_WORT:
        seite = _SEITE_WORT[worte[i].lower().strip(",:;")]
        i += 1
    rest = " ".join(worte[i:]).lstrip(",;: ").strip()
    if not re.search(r"[A-Za-zÄÖÜäöüß]{3,}", rest) or _nur_region(rest):
        return s
    if re.match(r"typ\b", rest, re.I) and diagnose_zusatz_an():   # „Patella Typ Wiberg III.“: ohne „Patella“ fehlt, was Typ III ist
        return s
    ts = titel_seite(titel)
    if seite and seite != ts:
        rest = seite.capitalize() + " " + rest
    return rest[0].upper() + rest[1:]


# kaiscribe-rh76-n1 (Georg 19.12.2026, Übung RH76 „im Ergebnis geringe radiokarpale linke Arthrose, linke gehört heraus“):
# gebeugtes Seiten-Adjektiv MITTEN im diktierten Satz („radiokarpale linke Arthrose“, „am rechten Tuberculum“) fällt weg,
# wenn der Abschnittstitel genau eine Seite nennt – die Seite steht im Titel (und setzt KaiScribe selbst ins Ergebnis).
# Weicht das Adjektiv vom Titel ab, fällt es ebenso weg (STT-Rest wie bei RH76), dazu ein Prüf-Hinweis. Mit Artikel davor
# („der linken Vena anonyma“, Soll NB-N9-ARMVENEN-KP) ist es eine anatomische Angabe und bleibt. Satzanfang
# („Linke Hüfte …“, Zuordnung) und „beide/beiden“ bleiben; „links/rechts“ als Adverb bleibt (Ordi-Standard „… rechts“).
_SEITE_ADJ_MITTE = re.compile(r"(?<=\S)(?<!\bder)(?<!\bdie)(?<!\bdas)(?<!\bdes)(?<!\bdem)(?<!\bden)(?<!\bam)(?<!\bim)"
                              r"(?<!\bzum)(?<!\bzur)(?<!\bvom)(?<!\bbeim)(?<!\bein)(?<!\beine)(?<!\beiner)(?<!\beines)"
                              r"(?<!\beinem)(?<!\beinen)(?<!\bdieser)\s+(rechte[nrs]?|linke[nrs]?)(?=\s+[A-Za-zÄÖÜäöüß])", re.I)


# kaiscribe-rh76-n1 Nachtrag 3 (Georg 19.12.2026, Übung RH85 Schulter – STEHENDE REGEL): „Im Röntgen sind Tendinosezeichen
# immer Veränderung am Knochen. … wenn wir Tendinosezeichen diktieren, brauchen wir dazu einen guten Befundtext. …
# kortikale Unregelmäßigkeiten mit vermehrter Sklerosierung des Tuberculum majus und dann unten im Ergebnis die
# Tendinosezeichen der Supraspinatus-Sehne … Wenn wir geringgradige Kalzifikationen bei der Schulter oder im Verlauf von
# Sehnen erwähnen, schreibe im Ergebnistext Tendinosis calcarea.“
# Ansatz je Sehne NUR aus Georgs Befunden (casdb, Briefe 09–12/2026: Supraspinatus ↔ Tuberculum majus mehrfach) bzw. seinem
# Auftrag (Subscapularis ↔ Tuberculum minus); andere Sehnen: kein Muster → diktierter Satz bleibt + Prüf-Hinweis.
_TENDINOSE = re.compile(r"\btendi?n?ose(?:zeichen)?\b|\btendinopathie\b", re.I)
_TEND_ANSATZ = (
    (re.compile(r"s[uü]praspinatus|superspinatus", re.I), "Tuberculum majus"),
    (re.compile(r"subscapularis|subskapularis", re.I), "Tuberculum minus"),
)
_TEND_SKLEROSE = re.compile(r"Kortikale Unregelmäßigkeiten mit vermehrter Sklerosierung des Tuberculum")
_TEND_SEHNE = re.compile(r"\b([A-ZÄÖÜ][a-zäöüß]+(?:-[A-Za-zäöüß]+)?)[-\s]?[Ss]ehne\b")
_KALK = re.compile(r"kalzifikat|verkalkung|kalkdepot|kalkeinlager|calcific", re.I)
_KALK_NICHT = re.compile(r"glenoid|gefäß|arteri|aorta|fragment|luxation|wie bei|chondrokal|meniskus|knorpel|kein|ohne|"
                         r"calcarea|arterioskl|lymphknoten|phlebolith", re.I)
_TEND_NICHT_RO = re.compile(r"sonogra|ultraschall|duplex|hochauflösend|\bmr\b|\bct\b|magnetreson|computertomo", re.I)


def tendinose_roentgen(satz, titel):
    """Diktierter Satz im Röntgen-Abschnitt → (Befund-Satz, Ergebnis-Satz, Hinweis) oder None (Regel greift nicht).
    „Tendinosezeichen der Supraspinatussehne.“ → („Kortikale Unregelmäßigkeiten mit vermehrter Sklerosierung des
    Tuberculum majus.“, „Tendinosezeichen der Supraspinatussehne.“, "");
    „Geringgradige Kalzifikationen im Verlauf der Infraspinatussehne mit 13 mm.“ → (Satz wörtlich,
    „Tendinosis calcarea der Infraspinatussehne.“, "")."""
    st = " ".join((satz or "").split()).strip()
    if not st or _TEND_NICHT_RO.search(titel or "") or re.match(r"(?:kein|keine|ohne)\b", st, re.I):
        return None
    st = re.sub(r"\b([Tt])endiose", r"\1endinose", st)
    st = re.sub(r"\b[Ss]uperspinatus", "Supraspinatus", st)
    ms = _TEND_SEHNE.search(st)
    sehne = (ms.group(1) + "sehne") if ms else ""
    sehne = sehne[:1].upper() + sehne[1:]
    if _TENDINOSE.search(st) and "calcarea" not in st.lower() and not _KALK.search(st):
        erg = st if st.endswith(".") else st + "."
        for rx, ort in _TEND_ANSATZ:
            if sehne and rx.search(sehne):
                return (f"Kortikale Unregelmäßigkeiten mit vermehrter Sklerosierung des {ort}.", erg, "")
        return (erg, erg, f"„{st[:50]}“ – Tendinose im Röntgen: knöcherne Beschreibung am Sehnenansatz fehlt "
                          f"(kein Ordi-Muster{(' für die ' + sehne) if sehne else ''}) – bitte beschreiben")
    troch = re.search(r"\b(?:am|des|über dem|im bereich des)\s+(trochanter\s+(?:major|minor))", st, re.I)
    if _KALK.search(st) and not _KALK_NICHT.search(st) and (sehne or troch or re.search(
            r"rotatorenmanschette|tuberculum|subacromial|subakromial", st, re.I) or re.search(r"schulter", titel or "", re.I)):
        bef = st[0].upper() + st[1:]
        bef = bef if bef.endswith(".") else bef + "."
        ort = f" der {sehne}" if sehne else (f" am {troch.group(1)[0].upper()}{troch.group(1)[1:].lower()}" if troch else "")
        return (bef, "Tendinosis calcarea" + ort + ".", "")
    return None


# kaiscribe-rh76-n2 (Georg 19.12.2026 Nachtrag 5.1/6/7, RH2/RH36): Steatosis hepatis im Sono-Abdomen – Befund = Beschreibung
# je Grad aus der Wortlautliste (Jahresauswertung, Gruppe „Abdomen|leber|steatosis hepatis“: „Gering/Deutlich erhöhte
# Echogenität des Leberparenchyms.“), sie ersetzt NUR den Echogenitäts-/Struktur-Teil des Leber-Normalsatzes (Form, Größe …
# bleiben: „Die Leber ansonsten von normaler Form und Größe.“). Ergebnis = die Diagnose wie diktiert („Mäßiggradige
# Steatosis hepatis.“). Grad-Wort kommt nur aus dem Diktat (nie schärfer); Satz mit weiterem Inhalt bleibt wörtlich.
_STEATOSE = re.compile(r"(?:(?P<grad>[a-zäöüß]+?)e?[nrs]?\s+)?(?:steatosis|steatose)\s+hepatis(?:\s+grad\s+(?P<roem>i{1,3}|[1-3]))?\.?",
                       re.I)
_STEATOSE_GRAD = {"gering": "Gering", "geringgradig": "Geringgradig", "leicht": "Leicht", "beginnend": "Beginnend",
                  "minimal": "Minimal", "mäßig": "Mäßig", "mäßiggradig": "Mäßiggradig", "mittelgradig": "Mittelgradig",
                  "deutlich": "Deutlich", "hochgradig": "Hochgradig", "ausgeprägt": "Ausgeprägt", "stark": "Stark",
                  "diffus": "Diffus"}


def steatose_wortlaut(satz, titel):
    """„Mäßiggradige Steatosis hepatis.“ im Sono-Abdomen → („Mäßiggradig erhöhte Echogenität des Leberparenchyms.“,
    „Mäßiggradige Steatosis hepatis.“) oder None."""
    st = " ".join((satz or "").split()).strip()
    if not re.search(r"abdomen|oberbauch|leber", titel or "", re.I) or not re.search(r"sono|ultraschall", titel or "", re.I):
        return None
    m = _STEATOSE.fullmatch(st)
    if not m:
        return None
    g = (m.group("grad") or "").lower()
    adv = _STEATOSE_GRAD.get(g) if g else ""
    if g and adv is None:
        return None
    if not g and m.group("roem"):
        adv = {"i": "Gering", "1": "Gering", "ii": "Mäßiggradig", "2": "Mäßiggradig"}.get(m.group("roem").lower(), "Deutlich")
    bef = (adv + " erhöhte" if adv else "Erhöhte") + " Echogenität des Leberparenchyms."
    erg = st[0].upper() + st[1:]
    return bef, (erg if erg.endswith(".") else erg + ".")


_LEBER_STRUKTUR = re.compile(r"(?:,\s*|\s+und\s+)(?:binnen)?(?:struktur|echogenität|echostruktur)\b|\b(?:homogen|echonormal)\w*,?\s*",
                             re.I)


def _leber_echo_ersetzen(t, bef, rumpf):
    """Steatose-Beschreibung an die Stelle des Leber-Normalsatzes; dessen Rest ohne Struktur-/Echogenitäts-Teil bleibt
    („Die Leber von normaler Form, Größe und Struktur.“ → „… Die Leber ansonsten von normaler Form und Größe.“)."""
    for zi in bef:
        z = t["zeilen"][zi]
        for a, e in _organ_lage(z):
            satz = z[a:e].strip()
            if _organe(satz) != {"leber"} or not _ORGAN_NORMAL.search(satz) or ergebnisrelevant(_normal_pruef(satz)):
                continue
            rest = _LEBER_STRUKTUR.sub("", satz)
            rest = re.sub(r"\bvon normaler form,\s*größe\b", "von normaler Form und Größe", rest, flags=re.I)
            rest = re.sub(r"^(Die Leber)\s+(?!ansonsten)", r"\1 ansonsten ", rest)
            if not re.search(r"form|größe|kontur|läsion|rand|herd", rest, re.I):
                rest = ""
            neu = rumpf + (" " + rest if rest else "")
            t["zeilen"][zi] = re.sub(r"[ \t]{2,}", " ", z[:a] + neu + z[e:]).strip()
            return True
    return False


# kaiscribe-rh76-n2 (Georg 19.12.2026 Nachtrag 11a, RH8 LWS): Wirbelsäulen-Diagnosen mit Höhe – Befund = Beschreibung aus der
# Wortlautliste (Gruppen „LWS|facettengelenke|facettengelenksarthrose“: „<Grad> Facettengelenksarthrosen <Höhe>.“,
# „LWS|bandscheibenfach|osteochondrose“: „<Grad> Osteochondrose und Discopathie <Höhe>.“, „LWS|wirbelkörper|anterolisthese“:
# „Degenerative Anterolisthese <Höhe> …“). In Georgs eigenen Befunden IST der Befundsatz die Diagnose mit Grad + Höhe –
# deshalb kein K&L/keine KI-Deskriptoren (der Beschreibungs-Schritt sieht ihn als BESCHRIEBEN, nie umformuliert). Grad, Höhe
# und Wortwahl (Diskopathie/Discopathie) nur aus dem Diktat, nichts dazu; mehrere Höhen → Plural wie im Ordi-Wortlaut.
_WS_WL_TITEL = re.compile(r"wirbelsäule|\b[hbl]ws\b", re.I)
_WS_TITEL_NICHT = re.compile(r"\bmr\b|\bct\b|magnetreson|computertomo|sono", re.I)
_WS_SEGMENT = re.compile(r"\b(?:C|Th|T|L|S)\d{1,2}\s*/\s*(?:C|Th|T|L|S)\d{1,2}\b|\b(?:C|Th|T|L|S)\d{1,2}\s*(?:-|–|bis)\s*"
                         r"(?:C|Th|T|L|S)\d{1,2}\b")
_WS_GRAD = r"(?:(?:geringgradig|mäßiggradig|mittelgradig|hochgradig|gering|mäßig|leicht|beginnend|minimal|diskret|deutlich|" \
           r"ausgeprägt|inzipient)e?[nrs]?\s+)?"
_WS_DIAGNOSE = re.compile(rf"^{_WS_GRAD}(?:degenerative?[nrs]?\s+)?(?P<name>facettengelenk?sarthrosen?|spondylarthrosen?|"
                          r"osteochondrosen?(?:\s+und\s+dis[ck]opathien?)?|dis[ck]opathien?|(?:antero|retro)listhesen?)"
                          r"(?P<rest>\s+[^.]*)?\.?$", re.I)


# gesprochenes Segment „L4 L5“/„L4 versus L5“ → „L4/L5“ (wie nur_befund.komposita, Nachtrag 11b – dort erst nach dem Einsetzen)
_WS_SEG_GESPROCHEN = re.compile(r"\b(C|Th|L|S)\s?(\d{1,2})(?:\s*[-–/]\s*|\s+(?:auf|zu|versus|vs\.?|gegenüber)\s+|\s+)"
                                r"(C|Th|L|S)\s?(\d{1,2})\b")


def _ws_nachbar(m):
    a, n, b, k = m.group(1), int(m.group(2)), m.group(3), int(m.group(4))
    return (a == b and k == n + 1) or (a, n, b, k) in {("C", 7, "Th", 1), ("Th", 12, "L", 1), ("L", 5, "S", 1),
                                                       ("L", 6, "S", 1), ("Th", 11, "L", 1), ("L", 4, "S", 1)}


def ws_wortlaut_satz(satz):
    """Diagnose-Satz der Wirbelsäule mit Höhe im Ordi-Wortlaut („Mäßiggradige Osteochondrose und Diskopathie L5/S1.“)."""
    st = " ".join((satz or "").split()).strip()
    m = _WS_DIAGNOSE.match(st)
    return bool(m and _WS_SEGMENT.search(m.group("rest") or "")
                and not re.search(r"\b(?:mit|bei|ohne|und\s+(?!L|S|C|Th))\b", re.sub(r"\bund\s+dis[ck]opathie", "", m.group("rest") or ""), re.I))


def wirbelsaeule_wortlaut(satz, titel):
    """„Mäßiggradige Facettengelenksarthrose L4/L5 und L5/S1.“ im LWS-Röntgen → (Befund, Ergebnis) im Ordi-Wortlaut
    („Mäßiggradige Facettengelenksarthrosen L4/L5 und L5/S1.“ beide) oder None (Satz mit weiterem Inhalt bleibt wie er ist)."""
    satz = _WS_SEG_GESPROCHEN.sub(lambda m: f"{m.group(1)}{m.group(2)}/{m.group(3)}{m.group(4)}" if _ws_nachbar(m)
                                  else m.group(0), " ".join((satz or "").split()))
    if not _WS_WL_TITEL.search(titel or "") or _WS_TITEL_NICHT.search(titel or "") or not ws_wortlaut_satz(satz):
        return None
    st = satz.strip().rstrip(".") + "."
    st = st[0].upper() + st[1:]
    if len(_WS_SEGMENT.findall(st)) >= 2 or re.search(r"\b(?:bis|–)\b|\d\s*-\s*[CLST]", st):
        st = re.sub(r"\b(Facettengelenk?sarthrose|Spondylarthrose)\b(?!n)", r"\1n", st, flags=re.I)
    return st, st


_STELLUNG_TEIL = [(re.compile(r"\bnach Anzahl, Form, Größe und Stellung zueinander regelrecht"), "nach Anzahl, Form und Größe regelrecht"),
                  (re.compile(r"\bAnzahl, Form, Größe und Stellung zueinander regelrecht"), "Anzahl, Form und Größe regelrecht"),
                  (re.compile(r"\bregulär nach Anzahl, Form und Stellung zueinander"), "regulär nach Anzahl und Form")]
# kaiscribe-vorschlag-einarbeiten-n1 (Georg 25.12.2026, RH1 LWS): auch die Ordi-Schreibweise „Retrolisthesis“/„Spondylolisthesis“
# (vorher nur „…listhese“ → „Stellung zueinander regelrecht“ blieb bei Diktat und Vorschlag stehen)
_LISTHESE = re.compile(r"listhes(?:is|e)|wirbelgleiten|gleitwirbel|ventralversatz|dorsalversatz|(?:ventral|dorsal)er\s+versatz", re.I)


def _listhese_stellung(t, bef, rumpf):
    """kaiscribe-rh76-n2 (Georg RH8 Nachtrag 11a): diktierte Antero-/Retrolisthese widerspricht „… und Stellung zueinander
    regelrecht“ – nur der Stellungs-Teil fällt weg („Die LWK sind nach Anzahl, Form und Größe regelrecht.“). → True."""
    if not _LISTHESE.search(rumpf or "") or re.match(r"(?:kein|keine|ohne)\b", rumpf or "", re.I):
        return False
    for zi in bef:
        z = t["zeilen"][zi]
        for rx, neu in _STELLUNG_TEIL:
            if rx.search(z):
                t["zeilen"][zi] = rx.sub(neu, z, count=1)
                return True
    return False


def seitenadjektiv_weg(satz, titel):
    """„Geringgradige radiokarpale linke Arthrose.“ im Abschnitt „Hand rechts in 2 Ebenen“ → („Geringgradige
    radiokarpale Arthrose.“, "links") – zweiter Wert = abweichende Seite (sonst "")."""
    ts = titel_seite(titel)
    s = satz or ""
    if ts not in ("rechts", "links"):
        return s, ""
    abw = ""
    for m in list(_SEITE_ADJ_MITTE.finditer(s)):
        sd = _SEITE_VOR.get(m.group(1).lower(), "")
        if sd and sd != ts:
            abw = sd
    neu = _SEITE_ADJ_MITTE.sub("", s)
    return (neu if neu != s else s), abw


# kaiscribe-diagnose-beschreibung-n1 (Georg 16.12.2026 „Wir sagen diagnose und du beschreibst“): diktierte Diagnosen, die
# br.has_pathology nicht kennt (Fersensporn, Hallux valgus, Zustand nach Arthrodese …), sind trotzdem ergebnisrelevant –
# vorher blieben sie als „Regionsname“ ganz weg bzw. das Ergebnis blieb „Regelrechte Darstellung …“ (Widerspruch).
_RELEVANT_ZUSATZ = re.compile(
    r"sporn|hallux|valgus|varus|valgum|varum|valga|vara\b|arthrodes|zustand nach|status post|\bz\.\s?n\.|fibroost|"
    r"enthesi|exostos|akzessori|os (?:tibiale|trigonum|peroneum|naviculare|vesalianum)|prothes|\btep\b|"
    r"osteosynth|zyste|enostos|ganglion|\bpes\b|plattfu|spreizfu|senkfu|knickfu|hohlfu|fehlstellung|fehlhaltung|"
    r"hochstand|tiefstand|asymmetr|steilstell|streckhaltung|wiberg|dysplas|ankylos|blockwirbel|lyse|usur|erosion|"
    r"hepatitis|konkrement|kongrement|lithiasis|"   # n6 (Gutachter g1 RH7)
    r"listhes|nearthros|baastrup|"                   # kaiscribe-uebung-korrekturen-1912-n1 (kp RH91, Georg RH8): Ante-/
    #                                                  Retrolisthese, Nearthrosis interspinosa = Diagnose (Ergebnis)
    r"höhenminder|höhengemindert|"                   # kaiscribe-regeln-festschreiben-2012-n1 (Übung kp RH54 15.12.: „Degenerative
    #                                                  Bandscheibenfachhöhenminderung L3/L4“ fehlte im Ergebnis – Georg „keine
    #                                                  diktierte Diagnose darf verloren gehen“)
    r"ulna[\s-]*(?:minus|plus)",                     # kaiscribe-rh76-n1 (RH76): Ulna-Minus/Plus-Variante = eigener Punkt
    re.I)
_RELEVANT_NEG = re.compile(r"(?:\bkein\w*|\bohne|\bnicht|frei von|ausschluss)\b[^.;]{0,30}$", re.I)


# kaiscribe-gelerntes-einbauen-n3 (rg): einfacher verneinter Satz ohne Gegensatz; Ortswörter aus br._PATHO sind kein Befund
_NEG_NUR_ORT = re.compile(r"\s*(?:kein(?:e|en|er|em)?|ohne)\b(?![^.]*\b(?:aber|jedoch|sondern|außer|mehr)\b)[^,;:]*$", re.I)
_ORT_STICHWORT = re.compile(r"n\. ulnaris|(?:loge\s+(?:de\s+)?)?guyon\w*|anconeus|epitrochlear\w*|axill[aä]r\w*|\bvenen?\b", re.I)


def verneint_nur_ort(satz):
    """„Keine Verdickung des N. ulnaris in der Loge de Guyon.“: nur der Ort steht in den Stichwortlisten → nie ein
    Ergebnispunkt (rg). Zuordnung/Austausch des Normalsatzes im Befund bleiben unverändert."""
    return bool(_NEG_NUR_ORT.match(satz or "")) and diagnose_zusatz_an() \
        and not ergebnisrelevant(_ORT_STICHWORT.sub(" ", satz))


def ergebnisrelevant(satz):
    """Diktierter Satz ist ein Befund fürs Ergebnis: br.has_pathology oder eine Diagnose aus _RELEVANT_ZUSATZ (nicht
    verneint)."""
    if br.has_pathology(satz):
        return True
    for m in _RELEVANT_ZUSATZ.finditer(satz or ""):
        if not _RELEVANT_NEG.search((satz or "")[:m.start()]):
            return True
    return False


# kaiscribe-diagnose-beschreibung-n2 (Georg 16.12.2026 „Werden die definierten Regeln eingehalten“, Stufe 3): im
# Nur-Befund-Weg schreibt keine KI das Ergebnis – ein diktierter Befundsatz, den die Stichwortlisten nicht kennen
# („Kongrement in der rechten Niere“, „Aerobilie“, „Plaque in der ACI“, „Nicht ossifizierendes Fibrom“, Verlaufsvergleich),
# ließ das Ergebnis „Unauffälliger Befund.“/„Regelrechte Darstellung …“ stehen (Widerspruch, Regel 11). Hier gilt: jeder
# diktierte Satz ist ergebnisrelevant, außer er ist eine Normal-/Verneinungsaussage, nur Technik/Anmerkung oder ein
# CSA-Messwert (3ac: CSA nie ins Ergebnis).
_NB_NICHT_ERG = re.compile(r"^(?:kein\w*|ohne\b|nicht\b|frei\b|normal\w*|regelrecht\w*|unauffällig\w*|ordnungsgemäß\w*|"
                           r"altersentsprechend\w*|altersgemäß\w*|physiologisch\w*|intakt\w*|glatt\w*|bitte\s+wenden|"
                           r"anmerkung\b|hinweis\b|technik\b|aufnahme\w*\s+in\b|darstellung\s+(?:in|von)\b)", re.I)
_NB_NORMAL_WORT = re.compile(r"(?<![\wäöüß])(?:normal\w*|regelrecht\w*|unauffällig\w*|ordnungsgemäß\w*|altersentsprechend\w*|"
                             r"intakt\w*|o\.\s?b\.|im\s+normbereich|normweit\w*)(?![\wäöüß])", re.I)
_NB_CSA = re.compile(r"(?<![\wäöüß])(?:CSA|Querschnittsfläche)(?![\wäöüß])", re.I)
_NB_NORMAL_SATZ = re.compile(r"^(?:(?:ansonsten|im übrigen|sonst|übrigens)\s+)?(?:alles\s+)?(?:unauffällig\w*|regelrecht\w*|normal\w*|altersentsprechend\w*)"
                             r"(?:\s+[\wäöüß-]*befund)?\.?$", re.I)


_NB_BESTAETIGUNG = re.compile(r"^(?:(?:im übrigen|ansonsten|sonst)\s+)?(?:regelrechte|unauffällige|normale)\s+"
                              r"(?:darstellung|abbildung|verhältnisse)\b(.*)$", re.I)


def _nb_bestaetigung(satz):
    """kaiscribe-diagnose-beschreibung-n3: „Regelrechte Darstellung des Handgelenkes links.“ = Normal-Ergebnis bestätigt –
    nicht zusätzlich als Satz hinter den Weichteil-Satz im Befund (vorher doppelt: Befund-Ende + Ergebnis)."""
    m = _NB_BESTAETIGUNG.match(" ".join((satz or "").split()).rstrip("."))
    if not m:
        return False
    rest = m.group(1).strip()
    return not rest or _nur_region(rest) or bool(re.fullmatch(r"(?:des|der|beider|beide[rn]?)?\s*[\wäöüß-]+(?:\s+(?:rechts|"
                                                                r"links|beidseits))?", rest, re.I) and cv.regionen(rest))


_NB_ZUSATZ = re.compile(r"ossifizierend|ossifying|\bNOF\b|fibrom|lipom|osteom|chondrom|hämangiom|haemangiom|neurom|sarkom|"
                        r"karzinom|metasta|schwellung|ödem|verdick|tendinose|tendinitis|tendinopath|bursitis|ruptur|\briss|"
                        r"kalkdepot|konkrement|thromb|\btvt\b|plaque|stenose|aerobilie|"
                        # kaiscribe-diagnose-beschreibung-n3 (Stufe 5, Gutachter „Diagnose fehlt im Ergebnis“): Sono-/
                        # Organ-/Gefäß-/Schluckakt-Diagnosen, die die Stichwortlisten nicht kannten
                        r"splenomegal|hepatomegal|steatos|fettleber|hamartom|ossifikation|divertik|hernie|reflux|"
                        r"pharyngozele|zenker|raumforderung|"                    # n10 (Gutachter g6 kp RH2 03.12./14.12.)
                        r"insuffizien|vergrößert|vergroessert|überdachung|hypervaskular|neoangiogen|lymphadenopath|"
                        r"lymphom|polyp|struma|knoten|atrophie|aneurysma|ektas|erosi|tophus|tophi|gicht|axonotmes|"
                        r"neurotmes|vernarb|narbenbild|fibros|okklusion|verschluss|dilatat|aufgetrieben|hydrops|schwiele|"
                        r"cholezystolith|cholecystolith|nephrolith|urolith|harnstau|hydroneph|myom|adenom|hypertroph|"
                        r"hyperplas|varik|varize|perforans|knochendichte\w*\s+auffällig|densitometrie|osteopen|"
                        r"osteopor|regressiv|kinking|coiling|verzögert|aspiration|penetration|retention|"
                        # n8 (Gutachter g3 RH22 kp): Weichteil-Diagnosen
                        r"hämatom|haematom|serom|abszess|einblutung|"
                        # kaiscribe-normalsatz-endgueltig-n1 (RH12 20.12.: Pneumothorax fehlte im Ergebnis)
                        r"pneumothora|seropneumothora|hämatothora|haematothora|"
                        # kaiscribe-uebung-korrekturen-20261220-rh9 (Nachtrag 3b/11, RH12/RH20/RH17): Thorax-/Mamma-
                        # Diagnosen fehlten im Ergebnis („keine diktierte Diagnose verloren“)
                        r"kardiomegal|herzverbreiter|atelektas|rundherd|zeichnungsvermehr|strukturvermehr|"
                        r"verbreiterung|fibroadenom|läsion|infiltrat|erguss|ergüsse|verschattung|verdichtung|"
                        r"lymphadenopath|karzinomatose|phrenikusparese|parese", re.I)


def _nb_zusatz(satz):
    if re.search(r"nicht[\s-]ossifizierend|non[\s-]ossifying|\bNOF\b", satz or "", re.I):
        return True
    for m in _NB_ZUSATZ.finditer(satz or ""):
        if m.group(0).lower() == "knoten" and re.search(r"lymphknoten", satz or "", re.I) and _nur_normal(satz) \
                and re.match(r"\s*(?:ansonsten|im übrigen|sonst)\b", satz or "", re.I):
            continue                            # n8 (RH31): „Ansonsten unauffällige Lymphknotenstationen.“ ist normal
        if m.group(0).lower() == "raumforderung" and re.search(r"(?<![\wäöüß])(?:kein\w*|ohne|nicht)(?![\wäöüß])",
                                                               (satz or "")[:m.start()], re.I):
            continue                            # n10: „Kein Nachweis einer soliden oder zystischen Raumforderung.“
        if not _RELEVANT_NEG.search((satz or "")[:m.start()]):
            return True
    return False


def ergebnisrelevant_nb(satz):
    """Nur-Befund, sicher ergebnisrelevant: Stichwortlisten, Tumor-/NOF-Namen, Verlaufsvergleich (georg-verlauf-zuerst)."""
    return ergebnisrelevant(satz) or _nb_zusatz(satz) or bool(br._VERLAUF.search(satz or ""))


def ergebnisrelevant_nb_schwach(satz):
    """Nur-Befund, „schwach“: ein Befundsatz ohne bekanntes Stichwort (keine Normal-/Verneinungsaussage). Kommt nur ins
    Ergebnis, wenn der Abschnitt sonst „Regelrechte Darstellung …/Unauffälliger Befund.“ behielte (Widerspruch) – steht
    schon eine Diagnose im Ergebnis, bleibt die reine Beschreibung im Befund (RH59: „Knöchern durchbauter Gelenkspalt“)."""
    if ergebnisrelevant_nb(satz):
        return True
    s = " ".join((satz or "").split()).strip(" .")
    if not re.search(r"[A-Za-zÄÖÜäöüß]{4,}", s) or _NB_NICHT_ERG.match(s) or _nur_normal(s) or _NB_CSA.search(s):
        return False
    return not _NB_NORMAL_WORT.search(s)


def aufzaehlung_an(kuerzel):
    """kaiscribe-ergebnis-aufzaehlung-n1 (Georg 19.12.2026, RH72 „Warum machst du keine Aufzählungen im Ergebnis?“):
    nur_befund_regeln.json → ergebnis_aufzaehlung.kuerzel. An: ein in einem Stück diktierter Ergebnis-Satz (Komma-Kette)
    wird im Ergebnis in eigenständige Aussagen zerlegt (ergebnis_einheiten), je Aussage ein Punkt."""
    k = str(kuerzel or "").strip().lower()
    if not k:
        return False
    try:
        import nur_befund as _nb   # noqa: PLC0415
        liste = (_nb.regeln().get("ergebnis_aufzaehlung") or {}).get("kuerzel") or []
    except Exception:              # noqa: BLE001 — ältere Fassung/ohne Regeldatei: wie bisher (ein Satz = ein Punkt)
        return False
    return k in [str(x).strip().lower() for x in liste]


# kaiscribe-ergebnis-aufzaehlung-n1: Georg diktiert „in einer Wurst“ („Zentrale Lage der Patella, etwas aufgeklappter …
# Gelenkspalt, der Patellatilt-Winkel beträgt 13°, beginnende Lateralisation der Patella, …“). Ein neuer Punkt beginnt nur
# an einem Komma, hinter dem sicher eine eigene Aussage steht – sonst bleibt der Teil am Punkt davor („unsicher → lieber
# nicht trennen“):
#   a) Adjektiv/Partizip mit Endung (ggf. nach „etwas/gering/deutlich …“), dahinter ein Nomen: „beginnende Lateralisation …“
#   b) Nomen am Anfang: „Osteochondrose L5/S1“, „Erguss“ (nicht: Verdacht/DD/Z. n./Grad/Typ/Messwort, Seitenwort)
#   c) Aussage „der/die/das <Nomen> beträgt/ist/misst/zeigt …“: „der Patellatilt-Winkel beträgt 13°“
# Bleibt dran: „verdächtig auf …“, „vereinbar mit …“, „am ehesten …“, „sowie …“, „mit/ohne/bei …“, „kein …“, Seite,
# Messwert, Relativsatz. Nie getrennt: Satz mit Doppelpunkt oder diktierter Ordnungszahl; Komma in Klammern/Zahlen.
_EINH_ADV = r"(?:etwas|leicht|deutlich|gering|geringst|mäßig|stark|sehr|diskret|minimal|fraglich|kaum|bereits|ebenfalls|zusätzlich|zudem|auch|noch)"
_EINH_KEIN_ADJ = (r"(?:eine|einer|einem|einen|eines|keine|keiner|keinem|keinen|keines|diese|dieser|diesem|diesen|dieses|"
                  r"welche|welcher|welchem|welchen|welches|seine|seiner|ihre|ihrer|jene|jener|beide|beiden|alle|aller|"
                  r"rechte|rechter|rechten|rechtem|rechtes|linke|linker|linken|linkem|linkes|andere|anderer|anderen|"
                  r"sowie|ohne|ehe|bitte|siehe|vereinbar\w*|verdächtig\w*|suspekt\w*)")
_EINH_ADJ = re.compile(rf"^(?:{_EINH_ADV}\s+)*(?!{_EINH_KEIN_ADJ}\b)[a-zäöüß][a-zäöüß-]*(?:e|er|es|en|em)\s+"
                       r"(?:(?:[a-zäöüß]|\d)[\wäöüß,.°/-]*\s+){0,5}[A-ZÄÖÜ][\wäöüßÄÖÜ-]*[a-zäöüß]")
_EINH_NOMEN = re.compile(r"^[A-ZÄÖÜ][\wäöüßÄÖÜ/-]*[a-zäöüß][\wäöüßÄÖÜ/-]*(?=[\s.,;]|$)")
_EINH_NOMEN_NICHT = re.compile(r"^(?:Verdacht|Differen[tz]ialdiagnos\w*|Zustand|Status|Grad|Typ|Stadium|Klasse|Score|"
                               r"Kategorie|Länge|Breite|Größe|Durchmesser|Ausdehnung|Abstand|Weite|Höhe|Tiefe|Dicke|Winkel|"
                               r"Wert|Messung|Rechts|Links|Beidseits|Bds|Re|Li|Am|Im|An|In|Bei|Mit|Ohne|Kein\w*|Nach|Vor|"
                               r"Zum|Zur|Von|Vom|Und|Oder|Sowie|Aber|Jedoch|Wobei|Dabei|Hier|Dort|Ansonsten|Sonst|Insbesondere|"
                               r"Jeweils|Teils|Teilweise|Vereinbar\w*|Verdächtig\w*|Wahrscheinlich|Vermutlich|Am\s+ehesten|"
                               r"Bild|Aktuell|Derzeit|Gering\w*|Mäßig\w*|Leicht\w*|Deutlich\w*)\b")
_EINH_AUSSAGE = re.compile(r"^(?:der|die|das)\s+[A-ZÄÖÜ][\wäöüßÄÖÜ-]*\s+(?:beträgt|betragen|ist|sind|misst|messen|zeigt|"
                           r"zeigen|liegt|liegen|besteht|bestehen|findet|finden|erscheint|erscheinen)\b")


# Teil davor endet mit Adjektiv/Partizip ohne Nomen („11 mm messende, nicht vollständig kalzifizierte, wolkige
# Kalzifikation“, „Ausgeprägte, … progrediente Raumforderung“) → Aufzählung von Eigenschaften, nie trennen
_EINH_OFFEN = re.compile(r"(?:\s[a-zäöüß][a-zäöüß-]*|^[A-ZÄÖÜa-zäöüß][a-zäöüß-]*)(?:e|er|es|en|em)$")


# kaiscribe-uebung-korrekturen-1912-n1 (Übung kp RH133 16.12.): „Coxarthrose mit Gelenkspaltverschmälerung kranial,
# subchondraler Sklerosierung des Pfannendachs sowie osteophytären Randanbauten …“ – der Teil nach dem Komma setzt die
# Aufzählung nach „mit“ fort (Dativ-Endung -er/-en/-em), ist keine eigene Aussage → nie trennen (vorher fiel er aus dem Ergebnis).
_EINH_PRAEP = re.compile(r"(?:^|\s)(?:mit|ohne|bei|samt|nebst|inklusive|inkl\.|einschließlich|bzw\.)\s", re.I)
_EINH_DATIV = re.compile(rf"^(?:{_EINH_ADV}\s+)*[a-zäöüß][a-zäöüß-]*(?:er|en|em)\s")


_EINH_DIAGNOSE = re.compile(r"^[\wäöüßÄÖÜ/-]*(?:arthrose|arthrosen|ose|osen|itis|fraktur|frakturen|ruptur|luxation|stenose|"
                            r"listhese|skoliose|lyse|pathie|zyste|zysten|om|ome|ödem|erguss|hernie|prolaps|protrusion|"
                            r"variante|anomalie|dysplasie|nekrose|infarkt|thrombose|aneurysma)$", re.I)


def _praep_liste_weiter(davor, teil, listhesis=False):
    """Komma-Teil hinter „… mit/ohne/bei X“, der mit Dativ-Adjektiv oder Hauptwort beginnt (RH71 kp 17.12.: „… mit
    partiell aufgebrauchtem Gelenkspalt, subchondraler Sklerosierung, Osteophyten sowie beginnender Hüftkopfentrundung“)
    = Fortsetzung der Präpositions-Aufzählung (sonst fiel der Rest aus dem Ergebnis). Aussage „der … beträgt“ trennt weiter."""
    t = teil.strip()
    if not _EINH_PRAEP.search(davor) or _EINH_AUSSAGE.match(t):
        return False
    if _EINH_DATIV.match(t):
        return True
    m = _EINH_NOMEN.match(t)               # Hauptwort: nur Beschreibungswort setzt fort („Osteophyten …“); eine eigene
    if m and listhesis and re.search(r"listhesis$", m.group(0), re.I):   # RH23 (rg): „…, Spondylolisthesis vera mit …“
        return False
    return bool(m) and not _EINH_DIAGNOSE.match(m.group(0))   # Diagnose („Spondylarthrose …“) bleibt eigener Punkt


# kaiscribe-uebung-korrekturen-1912-n1 (Übung kp RH109/RH115): „…, geringer des Trochanter minor“ (Vergleich mit Artikel)
# und „…, maximale Tiefe 9 mm“ (Messwort) sind keine eigenen Aussagen → bleiben am Punkt davor
_EINH_VERGLEICH = re.compile(r"^(?:[a-zäöüß]+er|weniger|mehr|ebenso|ebenfalls|auch)\s+(?:des|der|dem|den|als|am|im)\b", re.I)
_EINH_MESS = re.compile(rf"^(?:{_EINH_ADV}\s+)*[a-zäöüß][a-zäöüß-]*(?:e|er|es|en|em)\s+(?:Länge|Breite|Größe|Durchmesser|"
                        r"Längsdurchmesser|Querdurchmesser|Ausdehnung|Abstand|Weite|Höhe|Tiefe|Dicke|Winkel|Wert|Messung|"
                        r"Fläche|Volumen|Distanz)\b")


def _einheit_neu(teil):
    """Komma-Teil = eigenständige Aussage (neuer Ergebnispunkt)?"""
    t = teil.strip()
    if _EINH_VERGLEICH.match(t) or _EINH_MESS.match(t):
        return False
    if _EINH_AUSSAGE.match(t) or _EINH_ADJ.match(t):
        return True
    return bool(_EINH_NOMEN.match(t)) and not _EINH_NOMEN_NICHT.match(t)


# Nachtrag Georg 19.12.2026 18:11 (Übung RH78, Hüfte): „Hier gehört im Ergebnis das Os acetabuli als eigener Punkt sowie die
# geringen Fibroostosen am Trochanter major ebenso als eigener Punkt“ – diktiert OHNE Komma („geringgradige Coxarthrose
# kleines 2 mm messendes Os acetabuli als anatomische Variante geringe Fibroostosen am Trochanter major“). Ohne Komma
# beginnt ein neuer Punkt nur an einem Grad-/Größenwort mit Endung (geringe, kleines, mäßiger …), das direkt hinter einem
# Nomen oder Seitenwort steht und selbst vor einem Nomen steht (Nebenbefund nie an den Hauptpunkt anhängen). Nicht hinter
# „Zeichen/Nachweis/Hinweis …“ (Genitiv: „Zeichen geringer Arthrose“) und nie nach Präposition/Artikel.
_EINH_GRAD = re.compile(r"^(?:gering|geringgradig|geringst|klein|groß|gross|mäßig|mäßiggradig|mittelgradig|mittelgroß|"
                        r"hochgradig|höhergradig|ausgeprägt|deutlich|beginnend|initial|leicht|leichtgradig|diskret|minimal|"
                        r"fortgeschritten|multipl|einzeln|vereinzelt|degenerativ|endgradig|kräftig|zart)(?:e|es|er)$")
_EINH_VOR_NOMEN = re.compile(r"^[A-ZÄÖÜ][\wäöüßÄÖÜ-]*[a-zäöüß][\wäöüßÄÖÜ-]*$")
_EINH_VOR_NICHT = re.compile(r"^(?:Zeichen|Nachweis|Hinweis|Hinweise|Anhalt|Anhaltspunkt|Bild|Verdacht|Ausdruck|Sinne|Folge|"
                             r"Rahmen|Bereich|Höhe|Grad|Ausmaß|Form|Art|Typ)$")
_EINH_SEGMENT = re.compile(r"^(?:[CTLS]|Th|HWK|BWK|LWK)\d{1,2}(?:/(?:[CTLS]|Th)?\d{1,2})?$")
_EINH_SEITE = re.compile(r"^(?:rechts|links|beidseits|bds\.?|medial|lateral|ventral|dorsal|proximal|distal)$", re.I)


def _ohne_komma_trennen(teil):
    """Ein Komma-Teil → Teile an sicheren Grenzen ohne Komma (siehe _EINH_GRAD)."""
    w = teil.split(" ")
    out, a = [], 0
    for k in range(1, len(w) - 1):
        vor, wort = w[k - 1], w[k]
        if not _EINH_GRAD.match(wort):
            continue
        if not ((_EINH_VOR_NOMEN.match(vor) and not _EINH_VOR_NICHT.match(vor)) or _EINH_SEGMENT.match(vor) or
                (_EINH_SEITE.match(vor) and k >= 2 and _EINH_VOR_NOMEN.match(w[k - 2].rstrip(".")))):
            continue
        links, rechts = " ".join(w[a:k]), " ".join(w[k:])
        if k - a < 2 or not re.search(r"(?:^|\s)[A-ZÄÖÜ][\wäöüß-]*[a-zäöüß]", links) or not _EINH_ADJ.match(rechts) \
                or not (_EINH_ADJ.match(links) or ergebnisrelevant(links)):     # „Hüftkopf rechts geringe …“ bleibt
            continue
        out.append(links)
        a = k
    out.append(" ".join(w[a:]))
    return out


def ergebnis_einheiten(satz, listhesis=False):
    """Ein diktierter Ergebnis-Satz → Liste eigenständiger Aussagen (Wortlaut wörtlich, nur Satzanfang groß, Punkt am Ende).
    Ein Teil, der nicht sicher eine eigene Aussage ist, bleibt am Teil davor (siehe oben). Ein einziger Teil → [satz]."""
    s = (satz or "").strip()
    if ":" in s or _NB_ORDINAL.match(s):
        return [satz]
    stellen, tiefe = [], 0
    for k, c in enumerate(s):
        if c in "([":
            tiefe += 1
        elif c in ")]":
            tiefe = max(0, tiefe - 1)
        elif c == "," and not tiefe and s[k + 1:k + 2] == " ":
            stellen.append(k)
    teile, a = [], 0
    for k in stellen:
        teile.append(s[a:k])
        a = k + 1
    teile.append(s[a:])
    out = [teile[0].strip()]
    for t in teile[1:]:
        if _einheit_neu(t) and out[-1].strip() and not _EINH_OFFEN.search(out[-1]) \
                and not _praep_liste_weiter(out[-1], t, listhesis):
            out.append(t.strip())
        else:
            out[-1] = out[-1] + "," + t
    if "(" not in s:                     # Klammer-Inhalt nie zerreißen
        out = [y for x in out for y in _ohne_komma_trennen(x)]
    if len(out) == 1:
        return [satz]
    fertig = []
    for x in out:
        x = x.strip().rstrip(" ,;")
        x = x[:1].upper() + x[1:]
        fertig.append(x if x.endswith((".", "!", "?")) else x + ".")
    return fertig


def _erg_satz(satz):
    """Ergebnis-Wortlaut eines diktierten Satzes (Nur-Befund): 3ac – CSA-Messwert nie ins Ergebnis."""
    if not _NB_CSA.search(satz or ""):
        return satz
    neu = re.sub(r"\s*,?\s*(?:mit|bei)\s+(?:einer\s+)?(?:CSA|Querschnittsfläche)\b[^.;]*", "", satz, flags=re.I).strip()
    return (neu.rstrip(" ,.") + ".") if neu.rstrip(" .,") else satz


# georg-zusammengehoerig (Georg 18.12.2026 bestätigt): Fraktur + Dislokation/Abkippung/Gelenkbeteiligung derselben Struktur
# = EIN Ergebnispunkt („Distale Radiusfraktur mit geringer Dislokation des distalen Fragments nach dorsal.“).
_ZUGEHOERIG = re.compile(r"^(?:[A-ZÄÖÜ][a-zäöüß]+e\s+)?(?:Dislokation|Abkippung|Gelenkbeteiligung|Verschiebung|"
                         r"Fragmentdislokation|Stufenbildung)\b", re.I)


def _zugehoerig_anhaengen(t, rumpf):
    """Diktierter Zusatz zur Fraktur („Geringe Dislokation des distalen Fragments.“) → an den Fraktur-Ergebnispunkt des
    Abschnitts „… mit geringer Dislokation …“ (Dativ). → True, wenn angehängt."""
    if not _ZUGEHOERIG.match(rumpf.strip()) or re.match(r"(?:kein|keine|ohne)\b", rumpf, re.I):
        return False
    _bef, erg = _rest_abschnitt(t)
    for zi in reversed(erg):
        z = t["zeilen"][zi]
        if re.search(r"fraktur", z, re.I) and not re.search(r"\bmit\b.*(?:dislok|abkipp|gelenkbeteil|verschieb|stufe)",
                                                             z, re.I):
            zus = rumpf.strip().rstrip(".")
            m = re.match(r"([A-ZÄÖÜ][a-zäöüß]+e)(\s+)(?=[A-ZÄÖÜ])", zus)
            zus = (m.group(1).lower() + "r" + m.group(2) + zus[m.end():]) if m else zus
            t["zeilen"][zi] = z.rstrip().rstrip(".") + " mit " + zus + "."
            _hinter_fraktur(t, _bef, z.strip(), rumpf.strip())
            return True
    return False


def _hinter_fraktur(t, bef, fraktur, zusatz):
    """Befund: der Zusatz („Geringe Dislokation …“) steht direkt hinter dem Fraktur-Satz (nicht irgendwo weiter hinten)."""
    zf = next((zi for zi in bef if fraktur in t["zeilen"][zi]), None)
    zz = next((zi for zi in bef if zusatz in t["zeilen"][zi]), None)
    if zf is None or zz is None:
        return
    z = t["zeilen"][zz]
    i = z.find(zusatz)
    t["zeilen"][zz] = re.sub(r"[ \t]{2,}", " ", z[:i] + z[i + len(zusatz):]).strip()
    z = t["zeilen"][zf]
    i = z.find(fraktur) + len(fraktur)
    t["zeilen"][zf] = re.sub(r"[ \t]{2,}", " ", z[:i] + " " + zusatz + " " + z[i:]).strip()


# Georg 18.12.2026 (Rückfrage C2, Beinvenen-Duplex): diktierte Thrombose/TVT → der Normalsatz für die übrigen Venen bleibt
# im bestehenden Wortlaut, nur mit „Ansonsten“ davor; der diktierte Satz steht an seiner Stelle davor. (Phlebographie-
# Satzbibliothek bleibt unberührt – eigener Weg.)
_VENEN_THROMB = re.compile(r"thrombose|thrombus|thrombos|\btvt\b|\bdvt\b", re.I)
_VENEN_NORMAL = re.compile(r"(?:ohne|kein\w*)\s+(?:\w+\s+)?hinweis\s+auf\s+(?:eine\s+)?thrombose", re.I)


def _venen_ansonsten(t, bef, rumpf):
    if not re.search(r"vene|phlebo|duplex", t.get("titel") or "", re.I) or not _VENEN_THROMB.search(rumpf) \
            or re.match(r"(?:kein|keine|ohne)\b", rumpf, re.I) or _RELEVANT_NEG.search(
                rumpf[:_VENEN_THROMB.search(rumpf).start()]) or re.search(r"muskelvene", rumpf, re.I):
        return False
    for zi in bef:
        z = t["zeilen"][zi]
        for a, e in br.saetze_mit_lage(z, ordinal=True):
            x = z[a:e].strip()
            if not _VENEN_NORMAL.search(x) or rumpf.strip() in x:
                continue
            neu = x if re.match(r"(?:ansonsten|im übrigen)\b", x, re.I) else "Ansonsten " + x[0].lower() + x[1:]
            t["zeilen"][zi] = re.sub(r"[ \t]{2,}", " ", z[:a] + rumpf.strip() + " " + neu + z[e:]).strip()
            return True
    return False


def _weichteil_satz(s):
    # kaiscribe-diagnose-beschreibung-n3: „Regelrechte Weichteilverhältnisse ohne röntgenschattengebende Fremdkörper oder
    # Verkalkungen.“ ist ein Weichteil-NORMALsatz (has_pathology sah „Verkalkungen“ trotz „ohne“)
    if not re.search(r"weichteil", s or "", re.I):
        return False
    return not br.has_pathology(s) or bool(re.match(r"\s*(?:regelrechte|unauffällige|normale)\s+weichteil\w*\s+ohne\b", s or "",
                                                    re.I)) \
        or bool(re.match(r"\s*weichteil\w*\s*:\s*unauffällig\w*,?\s+ohne\b", s or "", re.I)) \
        or bool(re.match(r"\s*(?:im bereich der weichteile|in den abgebildeten weichteilen) kein\w*\b", s or "", re.I))       # Georg 27.12.2026: Beckentext


_WT_BEFUND = re.compile(r"tendinosis\s+calcarea|kalkdepot|verkalk|kalzifi|gef[äa]ß-?sklerose|gefässsklerose|arteriosklerose|"
                        r"mediasklerose|weichteil\w*(?:schwellung|verdickung|emphysem)|hämatom|haematom|fremdkörper|"
                        r"\btophus|\btophi|\blipom|weichteilödem|serom|abszess|weichteilemphysem|hautemphysem", re.I)
_WT_ORGAN = re.compile(r"knoten|schilddrüs|lunge|pulmo|niere|leber|gallen|milz|pankrea|aorta|mamma|brust|prostata|uterus|"
                       r"ovar|plaque|stenose|carotis|karotis", re.I)


def _weichteil_ansonsten(t, bef, rumpf):
    """n8 (Gutachter g3 RH140/RH88 kp): diktierter Weichteilbefund (Gefäßsklerose, Tendinosis calcarea, Hämatom …) –
    der Weichteil-Normalsatz der Vorlage bekommt „Ansonsten“ („Gefäßsklerose. Ansonsten regelrechte Weichteilverhältnisse
    …“), sonst widerspricht „Normale Weichteile.“ dem Befund. → True, wenn geändert."""
    if re.match(r"(?:kein\w*|ohne|nicht|im übrigen|ansonsten)\b", rumpf or "", re.I):
        return False
    if not _ERGUSS_KNIE.match(rumpf or "") and not any(not _RELEVANT_NEG.search(rumpf[:m.start()]) for m in _WT_BEFUND.finditer(rumpf or "")) \
            or _WT_ORGAN.search(rumpf or ""):
        return False
    for zi in bef:
        z = t["zeilen"][zi]
        for a, e in br.saetze_mit_lage(z, ordinal=True):
            x = z[a:e].strip()
            if x == rumpf.strip() or re.match(r"(?:ansonsten|im übrigen|sonst)\b", x, re.I) or not _weichteil_satz(x) \
                    or re.match(r"(?:kein|keine|ohne)\b", x, re.I) or re.search(r"übrig|ansonsten", x, re.I):
                continue
            if re.match(r"(?:die|der|das)\s", x, re.I):
                # „Die prävertebralen Weichteile unauffällig.“ → „Die prävertebralen Weichteile ansonsten unauffällig.“
                m_ = list(re.finditer(r"(?<![\wäöüß])(?:unauffällig|regelrecht|normal|altersentsprechend)\w*", x, re.I))
                if not m_:
                    continue
                neu = x[:m_[-1].start()] + "ansonsten " + x[m_[-1].start():]
            else:
                neu = "Ansonsten " + x[0].lower() + x[1:]
            t["zeilen"][zi] = z[:a] + z[a:e].replace(x, neu, 1) + z[e:]
            return True
    return False


# n8 (Gutachter g3 RH132/RH114): diktierter Befund ↔ verneinender Normalsatz desselben Themas („Kein Nachweis einer soliden
# oder zystischen Raumforderung.“ neben „suspekter Lymphknoten“) → „Ansonsten …“; freie Flüssigkeit neben Gelenkerguss fällt weg
_NB_NEG_THEMA = [
    (re.compile(r"lymphknoten\w*|lymphom|lymphadenopath", re.I),
     re.compile(r"suspekt|vergrößer|vergroesser|progredien|patholog|lymphom|lymphadenopath|malign|metasta", re.I),
     re.compile(r"raumforderung|lymphknoten|lymphadenopath", re.I), False),
    (re.compile(r"lymphknoten\w*", re.I), re.compile(r"reaktiv|entzündlich|kontroll|typ\s*(?:ii|iii|2|3)\b", re.I),
     re.compile(r"lymphknoten", re.I), False),
    # n8 (g4 kp RH48): Tendinosis calcarea – „Keine Kalzifikationen im Bereich der Rotatorenmanschette.“ fällt weg
    (re.compile(r"tendinosis\s+calcarea|kalkdepot|(?:kalzifikation|verkalkung)\w*[^.]{0,40}(?:sehne|rotatorenmanschette)", re.I),
     None, re.compile(r"^keine\s+kalzifikation\w*\s+im\s+bereich\s+der\s+rotatorenmanschette", re.I), True),
    # n8 (g4 kp RH111): Arteriosklerose/Gefäßsklerose ist auch eine Verkalkung
    (re.compile(r"tendinosis\s+calcarea|kalkdepot|kalzifikation|verkalkung|gef[äa]ß-?sklerose|gefässsklerose|"
                r"arteriosklerose|mediasklerose", re.I), None,
     re.compile(r"kalzifikation|verkalkung|kalkdepot", re.I), False),
    (re.compile(r"intima\S*\s*(?:-?media\S*\s*)?(?:hyperplas|verdick|verbreiter)|imt\s+(?:erhöht|verbreitert)", re.I), None,
     re.compile(r"intima-media-komplex[^.]*normbereich", re.I), True),
    (re.compile(r"hämatom|haematom|serom|abszess", re.I), None, re.compile(r"hämatom|haematom|flüssigkeits?(?:ansammlung|verhalt)|"
                                                                           r"flüssige", re.I), False),
    (re.compile(r"raumforderung|tumor|lipom|ganglion|\bzyste", re.I), None, re.compile(r"raumforderung", re.I), False),
    (re.compile(r"gelenks?erguss|kniegelenks?erguss|erguss im rezessus|\berguss\b", re.I), None,
     re.compile(r"freie[rn]?\s+flüssigkeit", re.I), True),
]


def _nb_neg_thema(t, bef, rumpf):
    """→ True, wenn ein verneinender Normalsatz eingeschränkt („Ansonsten …“) oder gestrichen wurde."""
    if re.match(r"(?:im übrigen|ansonsten|sonst)\s", rumpf or "", re.I) and _nur_normal(rumpf) \
            and re.search(r"lymphknoten", rumpf, re.I):
        # n8 (Gutachter g3 RH31): diktiertes „Ansonsten unauffällige Lymphknotenstationen.“ sagt dasselbe wie der
        # Vorlagen-Satz „(Ansonsten) kein Anhalt für pathologische Lymphknotenschwellungen.“ → der fällt weg
        weg_ = False
        for zi in bef:
            z = t["zeilen"][zi]
            for a, e in reversed(br.saetze_mit_lage(z, ordinal=True)):
                x = z[a:e].strip()
                if x != rumpf.strip() and re.match(r"(?:ansonsten\s+)?kein\w*\b[^.]*lymphknoten", x, re.I):
                    z = re.sub(r"[ \t]{2,}", " ", z[:a] + z[e:]).strip()
                    weg_ = True
            t["zeilen"][zi] = z
        return weg_
    if re.match(r"(?:kein\w*|ohne|nicht|im übrigen|ansonsten|sonst)\b", rumpf or "", re.I) or _nur_normal(rumpf):
        return False
    geaendert = False
    for rx_b, rx_zus, rx_n, weg in _NB_NEG_THEMA:
        m = rx_b.search(rumpf or "")
        if not m or _RELEVANT_NEG.search(rumpf[:m.start()]) or (rx_zus is not None and not rx_zus.search(rumpf)):
            continue
        if re.search(r"pleura|perikard|aszites|ascites", rumpf or "", re.I):
            continue
        for zi in bef:
            z = t["zeilen"][zi]
            for a, e in reversed(br.saetze_mit_lage(z, ordinal=True)):
                x = z[a:e].strip()
                mk_ = _MARKE.match(x)
                rest = x[mk_.end():].strip() if mk_ else x
                if not (re.match(r"(?:ansonsten\s+|im übrigen\s+)?(?:kein\w*|ohne)\b", rest, re.I) or weg) \
                        or not rx_n.search(rest) or rest == rumpf.strip():
                    continue
                if weg:
                    neu = ""
                elif re.match(r"(?:ansonsten|im übrigen)\b", rest, re.I):
                    continue
                else:
                    neu = (mk_.group(0).strip() + " " if mk_ else "") + "Ansonsten " + rest[0].lower() + rest[1:]
                z = re.sub(r"[ \t]{2,}", " ", z[:a] + neu + z[e:]).strip()
                geaendert = True
            t["zeilen"][zi] = z
    for rx_b, rx_satz, neu_satz in _NB_NORMAL_UMSCHREIBEN:
        m = rx_b.search(rumpf or "")
        if not m or _RELEVANT_NEG.search(rumpf[:m.start()]):
            continue
        for zi in bef:
            z = t["zeilen"][zi]
            for a, e in br.saetze_mit_lage(z, ordinal=True):
                x = z[a:e].strip()
                if rx_satz.match(x):
                    t["zeilen"][zi] = re.sub(r"[ \t]{2,}", " ", z[:a] + rx_satz.sub(neu_satz, x, 1) + z[e:]).strip()
                    geaendert = True
                    break
    return geaendert


# n8 (Gutachter g3 RH48/RH59 kp, RH61/RH123/RH40 kp): Normalsatz derselben Struktur umschreiben statt stehen lassen
_NB_NORMAL_UMSCHREIBEN = [
    (re.compile(r"\bac-?g?\w*-?arthrose|arthrose\s+(?:im|des)\s+ac|akromioklavikular\w*arthrose|ac-gelenks?arthrose", re.I),
     re.compile(r"^Das AC-Gelenk ist altersentsprechend,\s*keine Luxation\.$"), "Keine Luxation im AC-Gelenk."),
    # n8 (g4 kp RH123/RH40): diffuse Lungengerüstveränderung – der Lungenfelder-Normalsatz fällt ganz weg
    (re.compile(r"fibro\w*|emphysem\w*|lungengerüst|stauung", re.I),
     re.compile(r"^Die Lungenfelder und Gefäßzeichnung von unauffälliger Struktur und Helligkeit\.$"), ""),
    (re.compile(r"rundherd|herdbefund|granulom|infiltrat|narbe|atelektas|dystelektas|"
                r"pleuraschwiele|verschattung|verdichtung", re.I),
     re.compile(r"^Die Lungenfelder und (?=Gefäßzeichnung)"), "Die übrigen Lungenfelder und "),
]


def _wid_treffer_nb(z, treffer, wid, diktiert):
    """Nur-Befund: widersprechende Normalsätze ohne schon diktierte Sätze. n8 (Gutachter g3 RH66): die Satzgrenze der
    Widerspruchsprüfung kennt „mm.“ als Abkürzung – „Zarte Erosion … mit 2 mm. Die Gelenkspalten …“ war EIN Satz und der
    diktierte Erosions-Satz verschwand mit dem Normalsatz. Hier fein (ordinal) nachgeteilt; nur die widersprechenden Teile."""
    out = []
    for a, e, ids in treffer:
        fein = br.saetze_mit_lage(z[a:e], ordinal=True)
        if len(fein) <= 1:
            if z[a:e].strip() not in diktiert:
                out.append((a, e, ids))
            continue
        for a2, e2 in fein:
            sub = z[a + a2:a + e2]
            if sub.strip() not in diktiert and br.widerspruch_saetze(sub, wid):
                out.append((a + a2, a + e2, ids))
    return out


# Georg 27.12.2026 19:22: Beschreibung des Kniegelenksergusses – „weichteildicht“ ist hier die Dichte, kein Weichteilbefund
_ERGUSS_KNIE = re.compile(r"Vermehrte weichteildichte Verschattung des Recessus suprapatellaris", re.I)


def _vor_weichteil_einfuegen(zeile, satz):
    """Regel 6 (Weichteil-Satz ans Textende): steht am Ende der Zeile ein Weichteil-Normalsatz, kommt der neue Satz davor."""
    lage = br.saetze_mit_lage(zeile, ordinal=True)
    if lage and re.search(r"weichteil", satz, re.I) and _weichteil_satz(zeile[lage[-1][0]:lage[-1][1]]) \
            and ergebnisrelevant_nb_schwach(re.sub(r"^\s*[\wäöüß ]{2,30}:\s*", "", zeile[lage[-1][0]:lage[-1][1]])):
        # kaiscribe-kp-diagnose-bleibt-n1: der letzte Satz ist selbst ein Weichteil-BEFUND (diktiert/von Hand), kein
        # Normalsatz – nie ersetzen, der neue Satz kommt dahinter
        return zeile.rstrip() + " " + satz
    if lage and _weichteil_satz(zeile[lage[-1][0]:lage[-1][1]]) and re.search(r"weichteil", satz, re.I) and not _ERGUSS_KNIE.match(satz) \
            and ergebnisrelevant_nb_schwach(satz) \
            and not re.search(r"hilus|hili\b|lappen|lunge|mediastin", satz, re.I):   # rh9 RH10: „Weichteilverdichtung am Hilus“
        # pathologischer Weichteil-Befund („Weichteilschwellung“) ersetzt den Weichteil-Normalsatz (kein Widerspruch)
        a, e = lage[-1]
        return (zeile[:a].rstrip() + " " + satz + " " + zeile[e:].strip()).strip()
    if len(lage) >= 2 and _weichteil_satz(zeile[lage[-1][0]:lage[-1][1]]):
        a = lage[-1][0]
        return zeile[:a].rstrip() + " " + satz + " " + zeile[a:].strip()
    return zeile.rstrip() + " " + satz


# kaiscribe-gelerntes-einbauen-n3: umgekehrt geprüft. Abschnittswahl ist ein Wort nur, wenn es GANZ aus Körper- und
# Untersuchungsteilen besteht („Kniegelenk“, „Beckenübersicht“, „Patella-Defilee-Aufnahmen“). Bleibt ein Rest
# („Magengeschwür“, „Rippenprellung“, „Handgelenksdistorsion“), ist es ein Befund – keine Endungsliste mehr, die ein
# neues Diagnose-Wort vergessen kann. Neue Vorlage mit neuem Titelwort: tests/offline/test_diagnose_bleibt.py wird rot.
_REGION_TEIL = (
    r"hws|bws|lws|ws|hw|osg|usg|isg|nnh|opg|dvt|cct|mdp|mrcp|dexa|hals|brust|lenden|wirbel|säule|körper|cervi[ck]al|zervi[ck]al|"
    r"[ck]ervi[ck]o|zerviko|thora[ck]o|thora[ck]al|lumbo|lumbal|sa[ck]ral|sa[ck]rum|kreuz|steiß|steiss|bein|becken|ilio|ilia[ck]al?|"
    r"sa[ck]roiliakal|sa[ck]roilia[ck]al?|hüft|hueft|coxa|femur|femoral|femoro|tibio|kopf|köpfchen|schenkel|ober|unter|vorder|"
    r"mittel|rück|vor|knie|patellar?|patello|patellae|kehle|scheibe|tibia|fibula|ganz|sprung|gelenk|gelenkes|malleolus|malleolen|malleolar|"
    r"fuß|fuss|füß|füss|zehe|groß|klein|calcaneus|kalkaneus|calcaneo|ferse|achilles|sehne|hallux|metatars(?:ale|alia|al|us|o)?|"
    r"wurzel|schulter|a[ck]romio|clavi[ck]ular?|klavi[ck]ular?|clavi[ck]ulo|schlüssel|s[ck]apula|supraspinatus|rotatoren|"
    r"manschette|bizeps|kanal|oberarm|arm|humerus|el(?:l|le)n?bogen|olecranon|radius|ulna|radio|ulnar|hand|hände|rücken|finger|"
    r"daumen|sattel|karpal|[ck]arpal|tunnel|s[ck]aphoid|navi[ck]ulare?|kahn|thorax|lungen?|pulmo|rippe|sternum|sterno|"
    r"stern(?:oklavikular|oclavicular)|hemi|abdomen|abdominal|bauch|decke|leber|gallen?|blase|wege|pankreas|bauchspeichel|drüse|"
    r"milz|niere|harn|retroperitoneum|retroperitoneal|raum|organ|mamma|mammae|mammo|schädel|schaedel|basis|gesicht|orbita|"
    r"nase|neben|höhle|joch|bogen|sella|felsen|schläfen|gehirn|hirn|kiefer|zahn|zähne|schild|weich|teil|gewebe|gefäß|gefäss|gefaess|"
    r"arterien?|venen?|carotis|karotis|carotiden|karotiden|vertebral(?:is|en)?|extremität|poplitea|nerv|nervus|nervi|plexus|"
    r"medianus|ulnaris|radialis|ischiadi[ck]us|peroneus|tibialis|femoralis|pudendus|muskel|muskulatur|gastro[ck]nemius|"
    r"gastro[ck]nemii|lymph|knoten|station|region|knochen|dichte|ösophagus|oesophagus|speiseröhre|video|schluck|akt|brei|magen|"
    r"duodenum|darm|dünn|dick|kolon|colon|waden?|kubital|cubital|"
    # Untersuchung/Technik
    r"aufnahme|übersicht|serie|untersuchung|kontrolle|röntgen|roentgen|fern|sono|sonographie|sonografie|sonograph?isch|"
    r"ultraschall|duplex|farb|doppler|phlebographie|phlebografie|phlebo|press|urogramm|pyelogramm|pyelographie|tomogramm|"
    r"orthopan(?:to)?|panorama|volumen|tomographie|tomografie|mammographie|mammografie|densitometrie|messung|passage|"
    r"kontrast|doppel|irrigo(?:s[ck]opie|graphie|grafie)|defilee|axial|tangential|kontur|funktion|schräg|spezial|belastung|"
    r"steh|stand|ebene|seitlich|varizen(?=-?(?:sono|duplex|ultraschall))")
_REGION_WORT = re.compile(rf"(?:(?:{_REGION_TEIL})(?:es|en|er|s|n|e)?[-/]?)+", re.I)
_REGION_WORTE_VOLL = (                       # Hörfehler/Tippfehler der Ansage („Kniegelnk rechts.“) bleiben Abschnittswahl
    "kniegelenk", "kniegelenke", "hüftgelenk", "hüftgelenke", "handgelenk", "handgelenke", "schultergelenk",
    "schultergelenke", "sprunggelenk", "sprunggelenke", "ellbogengelenk", "ellenbogengelenk", "beckenübersicht",
    "halswirbelsäule", "brustwirbelsäule", "lendenwirbelsäule", "ganzbeinaufnahme", "ganzbeinaufnahmen",
    "kiefergelenk", "schilddrüse", "unterschenkel", "oberschenkel", "mittelfuß", "iliosakralgelenke", "halsgefäße",
    "halsweichteile", "beinvenen", "nasennebenhöhlen", "akromioklavikulargelenk")


def _region_wort(w):
    """Wort besteht nur aus Körper-/Untersuchungsteilen (oder ist eines davon mit einem Schreibfehler)."""
    if _REGION_WORT.fullmatch(w):
        return True
    return len(w) >= 9 and any(abs(len(w) - len(x)) <= 1 and w[:3] == x[:3]
                               and difflib.SequenceMatcher(None, w, x).ratio() >= 0.9 for x in _REGION_WORTE_VOLL)


def _nb_schalter(name):
    try:
        import nur_befund as _nb   # noqa: PLC0415 (nur_befund importiert dieses Modul)
        return bool(_nb._schalter_kuerzel(_nb.regeln().get(name) or {}, None))
    except Exception:              # noqa: BLE001 — ältere Fassung/ohne Regeldatei: wie bisher
        return False


def diagnose_bleibt_an():
    """Schalter nur_befund_regeln.json diagnose_bleibt (rg; kp seit kaiscribe-kp-diagnose-bleibt-n1, Karte 955)."""
    return _nb_schalter("diagnose_bleibt")


def diagnose_zusatz_an():
    """Schalter diagnose_bleibt_zusatz: Georgs Lehrbuch-Reste aus gelerntes-einbauen-n3 (Mortise/seitliche Aufnahme als
    Ansage, „Patella Typ …“, verneinter Ort nie im Ergebnis) – nur rg."""
    return _nb_schalter("diagnose_bleibt_zusatz")


_MIT_MORTISE = re.compile(r",?\s*\b(?:mit|in|inklusive)?\s*\bmortise[-\s]*(?:view|aufnahme|projektion)?\b", re.I)


# „Seitliche Aufnahme des Kniegelenkes rechts.“ / „Knie rechts a.-p. und seitlich.“ = Aufnahme, kein Befund (rg)
_AUFNAHME_ANSAGE = re.compile(r"\b(?:streng\s+)?(?:seitliche|laterale)[rn]?\s+(?:rechte\s+|linke\s+)?aufnahmen?\b"
                              r"|\ba\.?\s?-?\s?p\.?\s*(?:und|/|\+)\s*(?:streng\s+)?seitlich\b(?=\s*[.,]?\s*$)", re.I)


def _nur_region(satz):
    """Satz nennt nur die Region (+ Füllwörter/Seite), z. B. „Kniegelenk rechts.“ – kein Befund."""
    if _MIT_MORTISE.search(satz or "") and diagnose_zusatz_an():  # „Sprunggelenk rechts mit Mortise View.“ = Aufnahme, kein Befund
        satz = _MIT_MORTISE.sub(" ", satz)
    if _AUFNAHME_ANSAGE.search(satz or "") and diagnose_zusatz_an():
        satz = _AUFNAHME_ANSAGE.sub(" ", satz)
    worte = [w.strip(",.;:()").lower() for w in (satz or "").split()]
    worte = [w for w in worte if w]
    # n6 (Gutachter g1 RH7): „Gallenblasenkonkrement.“ ist ein Befund, keine Abschnittswahl (Region steckt nur im Wort)
    if re.search(r"konkrement|kongrement|\w+steine?\b|lithiasis|polyp", satz or "", re.I):
        return False
    # kaiscribe-normalsatz-raus-allgemein-n1 (Regel 1 „jeder diktierte Satz ist Befund“): „Pankreaslipomatose.“ /
    # „Nierenzyste rechts.“ – Organwort im Kompositum mit Diagnose-Endung ist ein Befund, keine Abschnittswahl
    if any(re.search(r"\w{3}(?:osen?|itis|omen?|omatose|megalie|zysten?|ektomie|plasie|trophie|pathie|ektasie|stenose|"
                     r"ruptur|fraktur|luxation)$", w) for w in worte):
        return False
    # kaiscribe-gelerntes-einbauen-n2/n3: „Pneumothorax.“ / „Jersey-Finger.“ / „Magengeschwür.“ – das Regionswort steckt
    # nur im Namen der Diagnose; vorher verschwand der Satz ganz und im Ergebnis stand „Unauffälliger Befund.“
    if any(w not in cv._FUELL and w not in _NUR_REGION_FUELL and not _region_wort(w) for w in worte) \
            and diagnose_bleibt_an():
        return False
    return bool(worte) and all(w in cv._FUELL or w in _NUR_REGION_FUELL or cv.regionen(w) for w in worte)


# kaiscribe-diagnose-beschreibung-n3: „Beckenübersicht stehend.“ / „Ganzbeinaufnahme im Stand.“ wählen nur den Abschnitt
_NUR_REGION_FUELL = {"stehend", "liegend", "stand", "stehen", "liegen", "belastet", "unbelastet", "übersicht", "axial",
                     "tangential", "p.-a.", "pa", "a.p.", "ap.", "s", "ebenen.", "nativ",
                     "aszendierende", "aszendierend", "bein", "beine", "beins", "beinen",   # n5: Phlebo-Titel
                     "kontrolle", "verlaufskontrolle", "kurativ", "screening", "pa/seitlich", "p.a./seitlich",   # n5: RH49
                     "farbcodierte", "farbcodierter", "duplexsonographie", "duplexsonografie", "duplex-sonographie",
                     "duplex-sonografie", "duplex", "farbduplex", "hochauflösende"}


_ZEILEN_MARKE = re.compile(r"^\s*([A-ZÄÖÜ][\wäöüß -]{1,40}?):\s*(.*)$")


def _marke_bef(t, bef, rumpf, block=None):
    """n6 (Gutachter g1 RH47/RH130): Vorlage mit Marken-Zeilen („Hüftgelenke: …“, „HWS:“ + Folgezeilen) – ein Satz, der
    nur Regionen bestimmter Marken nennt („Überdachung des Hüftkopfes“, „Skoliose der BWS und LWS“), gehört in diese
    Zeilen (vorher: erste passende Zeile bzw. vor die Weichteile, z. B. unter „Iliosakralgelenke“/„HWS“)."""
    reg = cv.regionen(rumpf) - {"weichteile"}
    if block is not None:      # kaiscribe-ws-regionswort-ergebnis-n1: Wirbelhöhe > Region im Satz > angesagte Region
        reg = wirbel_region(rumpf) or reg or set(block)
    if not reg or not bef:
        return bef
    marke, zu = None, {}
    for zi in bef:
        m = _ZEILEN_MARKE.match(t["zeilen"][zi])
        if m and len(m.group(1).split()) <= 5:
            marke = cv.regionen(m.group(1))
        zu[zi] = marke
    # nur Vorlagen, die ganz aus Marken-Zeilen bestehen und mindestens zwei verschiedene Regionen gliedern (Becken/Hüfte,
    # HWS/BWS/LWS) – nicht Schilddrüse („Parenchym:“) oder HWS + „HWS:“-Funktionszeile
    if (zu.get(bef[0]) is None and not (block or (block is not None and wirbel_region(rumpf)))) or len({frozenset(r) for r in zu.values() if r}) < 2:
        return bef
    treffer = [zi for zi in bef if zu[zi] and zu[zi] & reg]
    return treffer or bef


def _nb_titel_beidseits(teile, s):
    """n8 (Gutachter g3 RH60): gesprochener Titel „Hüftgelenke beidseits in 2 Ebenen.“, das Gerüst hat aber zwei Röntgen-
    Abschnitte derselben Region – einer mit Seite („Hüftgelenk rechts“), einer ohne (Prothesen-Vorlage „Hüftgelenk in 2
    Ebenen“). Georg schreibt EINEN Abschnitt mit dem gesprochenen Titel: der Seiten-Abschnitt bekommt den Titel, der
    seitenlose fällt weg (die TEP steht im Diktat). → True, wenn zusammengelegt."""
    reg = cv.regionen(s)
    if not reg:
        return False
    k = [j for j, t in enumerate(teile) if cv.regionen(t["titel"]) & reg and not _SONO_TITEL.search(t["titel"])
         and not t.get("dexa_teil")]
    if len(k) != 2:
        return False
    seiten = [br.wid_seite(teile[j]["titel"]) for j in k]
    if sorted(bool(x) for x in seiten) != [False, True] or any(re.search(r"beidseit", teile[j]["titel"], re.I) for j in k):
        return False
    mit, ohne = (k[0], k[1]) if seiten[0] else (k[1], k[0])
    neu_t = s.strip().rstrip(",.; ")
    teile[mit]["titel"] = neu_t
    teile[mit]["zeilen"][0] = "## " + neu_t
    del teile[ohne]
    return True


def _nb_nur_titel(s):
    """Nur-Befund: Satz ist ein gesprochener Untersuchungstitel (nur Region/Technik/Seite, kein Befund, kein Doppelpunkt)."""
    if re.fullmatch(r"\s*(?:osteo)?densitometrie\w*|dexa(?:-messung)?\s*", s.strip().rstrip(",.;"), re.I):
        return True                             # n6 (RH60): „Osteodensitometrie,.“ – Titel der DEXA-Untersuchung
    if not _NB_TITEL_WORT.search(s):            # „Weichteilschwellung.“ ist kein Titel (Region steckt nur im Wort)
        return False
    return ":" not in s and not ergebnisrelevant(s) and not _nur_normal(s) and _nur_region(s.rstrip(",.") + ".")


_NB_TITEL_WORT = re.compile(r"röntgen|\bebenen?\b|aufnahme|sonogra|duplex|übersicht|stehend|liegend|\bin\s+(?:2|zwei)\b",
                            re.I)


def _nur_normal(satz):
    s = " ".join((satz or "").lower().split())
    return bool(re.fullmatch(rf"[\wäöüß .,/-]*?{_UNAUF}[\wäöüß .,]*", s)) and not br.has_pathology(s)


def _rest_abschnitt(t):
    """Befund-/Ergebnis-Zeilen eines Abschnitts → (befund_idx, ergebnis_idx) Listen der Inhaltszeilen. „⚠ …“-Zeilen des
    Befundteils zählen nicht (kaiscribe-kp-diagnose-bleibt-n1): ein dort angehängter Satz ginge bei EOL mit ihnen weg."""
    bef, erg, sek = [], [], None
    for i, z in enumerate(t["zeilen"]):
        s = z.strip().lower().rstrip(":")
        if s == "## befund":
            sek = "b"
        elif s == "## ergebnis":
            sek = "e"
        elif z.strip() and i and (sek == "e" or not z.strip().startswith("⚠")):
            (erg if sek == "e" else bef).append(i)
    return bef, erg


def teiles_mit_ord(teile):
    return [t for t in teile if t.get("ord")]


_NB_ZUORDNEN = True   # Schalter für Tests (kaiscribe-diagnose-beschreibung-n3)
# kaiscribe-diagnose-beschreibung-n3: Befund-Begriffe, die nur zu einer bestimmten Untersuchung gehören (Satz → Titel)
_NB_INHALT_TITEL = [(re.compile(r"beinachse|\bhka\b|\bmad\b|mikulicz|genu (?:varum|valgum)|beinlängen|beinlaengen", re.I),
                     re.compile(r"ganzbein|beinachse|beinlänge", re.I)),
                    # n7 (Gutachter g2 RH92): Neuroforamen-Aussage → Schräg-/Neuroforamenaufnahmen (nicht Funktionsaufnahmen)
                    (re.compile(r"neuroforam|foramenstenose|foramina intervertebral", re.I),
                     re.compile(r"neuroforam|schrägaufnahme", re.I)),
                    # n8 (Gutachter g3 RH66): Fingergelenk-/Phalanx-Befund → Hand (nicht Handgelenk), wenn beide da sind
                    (re.compile(r"phalan|\b[dp]ip\b|\bdip-|\bpip-|\bmcp\b|\bmcp-|interphalang|fingergelenk|fingerpolyarthros|"
                                r"heberden|bouchard", re.I),
                     re.compile(r"^(?:röntgen\s+(?:der\s+)?)?(?:hand|hände)\b(?!gelenk)", re.I)),
                    # n10 (Gutachter g6 kp RH35): „Keine knöchernen Auffälligkeiten.“ bei Thorax + knöchernem Hemithorax/Rippen
                    # → Hemithorax (nicht Thorax)
                    (re.compile(r"knöchern\w*\s+(?:auffälligkeit|läsion|verletzung|befund)|rippenfraktur|rippe", re.I),
                     re.compile(r"knöchern|rippe|hemithorax", re.I))]
# kaiscribe-normalsatz-endgueltig-n1 (RH12 20.12.2026): Lungen-/Pleura-Befund bei Thorax + knöchernem Hemithorax/Rippen →
# Thorax-Abschnitt (auch mit Regionswort: „Pneumothorax“ nennt beide Abschnitte), nicht der zuletzt genannte Rippen-Teil
_NB_LUNGE_SATZ = re.compile(r"pneumothora|pleura visceralis|hämatothora|haematothora|infiltrat|pneumoni|atelektas|lungenrundherd|"
                            r"pleuraerguss|lungenemphysem|emphysem", re.I)
_NB_THORAX_TITEL = re.compile(r"^(?:röntgen\s+(?:des\s+)?)?thorax", re.I)
_NB_ORGAN = True      # Organ-Normalsatz ersetzen (Nur-Befund, kaiscribe-diagnose-beschreibung-n3)
_NB_WEITER = True     # n7: Blockgrenzen ohne gesprochenen Titel (Schalter für Tests)
_NB_ORDINAL = re.compile(r"^(?:zweitens|drittens|viertens|fünftens|sechstens|siebtens|achtens|neuntens|zehntens)\b", re.I)
_NB_SCHLUSS = re.compile(r"^(?:(?:ansonsten|im übrigen|sonst)\s+)?(?:(?:unauffällig|regelrecht|altersentsprechend)\w*\s+befund"
                         r"|keine\s+(?:weiteren\s+)?auffälligkeiten)\.?$", re.I)
_NB_SONO_BEFUND = re.compile(r"bursitis|synovitis|tendovaginitis|gelenk(?:s)?erguss|\btophi|echoarm|echoreich|echofrei|"
                             r"[hy]p[oe]r?echogen|anechogen|hypervaskulari|dopplersignal|rezessus|recessus", re.I)
_NB_VERNEINT = re.compile(r"^(?:kein\w*|ohne|nicht)\b|\bkein\w*\s+(?:anhalt\w*|hinweis\w*|nachweis\w*)\s*[.!]?$", re.I)

_NB_LK_REGION = re.compile(r"\b(?:cervical|zervikal|cervikal|axill|inguinal|supraclavicul|supraklavikul|nuchal|submandibul)",
                           re.I)
_NB_LK_TITEL = re.compile(r"weichteil|lymphknoten", re.I)
_NB_RETRO = re.compile(r"retroperitone|paraaortal|para-aortal|mesenterial|hydroneph", re.I)
_NB_ABDOMEN_TITEL = re.compile(r"abdomen|oberbauch", re.I)

_ARMVENE = re.compile(r"\bv(?:ena|v\.|\.)?\s*(?:axillaris|subclavia|brachialis|brachiales|basilica|cephalica)|armvene|"
                      r"unterarmvene|oberarmvene|brachialvene", re.I)
_BEINVENE_DIKTAT = re.compile(r"femoral|poplit|saphena|tibial|fibular|beinvene|unterschenkel|leiste|crosse|krosse|"
                              r"muskelvene|soleal|gastrocnem", re.I)
_BEINVENE_VORLAGE = re.compile(r"femoral|poplit|saphena|tibial|fibular|beinvene|unterschenkel|leiste|crosse|krosse|"
                               r"muskelvene", re.I)

_KEIN = object()


_WS_DEG = {"osteochondrose", "unkovertebralarthrose", "spondylose", "spondylarthrose"}


def _nb_geschwister_weg(teile, i, wid, diktiert):
    """n7 (Gutachter g2 RH92): zwei Röntgen-Abschnitte derselben Region und Seite (HWS mit Funktionsaufnahmen + HWS
    Schrägaufnahmen) – ein diktierter Befund (Osteochondrose C5/C6) gilt für beide: widersprechende Normalsätze
    („Spatien intervertebralia normal weit.“) fallen auch im Schwester-Abschnitt weg (nie Diktiertes, nie Sono)."""
    def ws(titel):                          # nur derselbe Wirbelsäulen-Abschnitt (nicht Hand + Handgelenk, NB-N3-…)
        m = re.search(r"(hals|brust|lenden)wirbelsäule", titel or "", re.I)
        return m.group(1).lower() if m else None
    ti = teile[i]["titel"]
    if ws(ti) is None or _SONO_TITEL.search(ti):
        return
    for j, t in enumerate(teile):
        if j == i or _SONO_TITEL.search(t["titel"]) or ws(t["titel"]) != ws(ti):
            continue
        bef, _erg = _rest_abschnitt(t)
        if any(w.get("id") in _WS_DEG for w in wid):
            for zi in bef:
                # n8 (Gutachter g3 RH92): „HWK: Anzahl, Form, Struktur und Kontur unauffällig.“ der Schrägaufnahmen neben
                # Osteochondrose/Unkovertebralarthrose → „HWK: Ansonsten …“
                m_ = re.match(r"^(\s*[HBL]WK:\s+)(?!ansonsten|im übrigen)([A-ZÄÖÜ])(.*(?:unauffällig|regelrecht).*)$",
                              t["zeilen"][zi], re.I)
                if m_:
                    t["zeilen"][zi] = m_.group(1) + "Ansonsten " + m_.group(2) + m_.group(3)   # Hauptwort bleibt groß
        for zi in bef:
            z = t["zeilen"][zi]
            treffer = [x for x in br.widerspruch_saetze(z, wid) if z[x[0]:x[1]].strip() not in diktiert]
            if not treffer:
                continue
            mk_ = re.match(r"^\s*[A-ZÄÖÜ][\wäöüß /-]{1,60}:\s+", z)
            stuecke, pos = [], 0
            for a_, e_, _ids in treffer:
                stuecke.append(z[pos:a_])
                pos = e_
            stuecke.append(z[pos:])
            neu_z = re.sub(r"[ \t]{2,}", " ", "".join(stuecke)).strip()
            if mk_ and not neu_z.startswith(mk_.group(0).strip()):
                neu_z = (mk_.group(0).strip() + " " + neu_z).strip()
            t["zeilen"][zi] = neu_z


_DENS_ARTHROSE = re.compile(r"(?<!kein )(?<!keine )(?<!ohne )atlanto-?dental\w*\s*arthros|"
                            r"arthros\w*\s+(?:des|im)\s+atlantodental", re.I)
_DENS_NORMAL = re.compile(r"^\s*Regelrechte\s+Darstellung\s+des\s+Dens\s+axis(?:\s+mit\s+unauffälligen\s+"
                          r"Atlantoaxialgelenken)?\.\s*$", re.I)


def _dens_weg(t, bef, rumpf):
    """n11 (Gutachter g7 kp RH34 14.12.): diktierte Atlantodentalarthrose – „Regelrechte Darstellung des Dens axis.“ fällt
    weg (auch wenn der Satz schon an anderer Stelle eingesetzt wurde), samt „… mit unauffälligen Atlantoaxialgelenken“
    (das Atlantodentalgelenk ist das mediane Atlantoaxialgelenk)."""
    if not _DENS_ARTHROSE.search(rumpf) or _RELEVANT_NEG.search(rumpf[:_DENS_ARTHROSE.search(rumpf).start()]):
        return
    for zi in bef:
        z = t["zeilen"][zi]
        teile_ = [(a, e) for a, e in br.saetze_mit_lage(z, ordinal=True) if _DENS_NORMAL.match(z[a:e])]
        for a, e in reversed(teile_):
            z = z[:a] + z[e:]
        if teile_:
            t["zeilen"][zi] = re.sub(r"[ \t]{2,}", " ", z).strip()


_FREMDKOERPER = re.compile(r"\s*(?:röntgenschattengebende|röntgendichte)\s+Fremdkörper\s+oder\s+", re.I)


def _prothese_fremdkoerper(t, bef, rumpf):
    """n11 (Gutachter g7 kp RH98 14.12.): diktierte (Endo-)Prothese ist röntgendichtes Fremdmaterial – „Regelrechte
    Weichteilverhältnisse ohne röntgenschattengebende Fremdkörper oder Verkalkungen.“ → „… ohne Verkalkungen.“"""
    if not _PROTHESE.search(rumpf) or re.match(r"(?:kein|keine|ohne)\b", rumpf, re.I):
        return
    for zi in bef:
        z = t["zeilen"][zi]
        if _FREMDKOERPER.search(z) and re.search(r"weichteil", z, re.I):
            t["zeilen"][zi] = _FREMDKOERPER.sub(" ", z)


_GB_COX = re.compile(r"(?<!kein )(?<!keine )(?<!ohne )coxarthros", re.I)
_GB_GON = re.compile(r"(?<!kein )(?<!keine )(?<!ohne )gonarthros", re.I)


def _ganzbein_arthrose(teile, diktiert):
    """n11 (Gutachter g7 RH120): Ganzbeinaufnahme neben eigenem Hüft-/Knie-Abschnitt mit diktierter Cox-/Gonarthrose –
    „Hüftgelenk: Unauffällige Darstellung, gute Überdachung …“ und „Gelenkspalten: Allseits regelrechte Weiten.“ der
    Ganzbein-Vorlage widersprechen der Arthrose → fallen weg (nur Ganzbein, nur Normalsätze, Seite passend)."""
    gb = [t for t in teile if re.search(r"ganzbein", t["titel"], re.I)]
    if not gb:
        return
    for t in gb:
        ts = br.wid_seite(t["titel"])
        dk = [x for x in diktiert if not ts or br.wid_seite(x) in ("", ts)]
        cox = any(_GB_COX.search(x) for x in dk)
        gon = any(_GB_GON.search(x) for x in dk)
        if not (cox or gon):
            continue
        bef, _erg = _rest_abschnitt(t)
        weg = set()
        for zi in bef:
            z = t["zeilen"][zi]
            if cox and re.match(r"^\s*Hüftgelenk:\s*Unauffällige\s+Darstellung", z, re.I):
                weg.add(zi)
                continue
            m_ = re.match(r"^(\s*Gelenkspalten:\s*)Allseits\s+regelrechte\s+Weiten\.\s*(.*)$", z, re.I)
            if m_:
                if m_.group(2).strip():
                    t["zeilen"][zi] = (m_.group(1) + m_.group(2)).strip()
                else:
                    weg.add(zi)
        if weg:
            t["zeilen"] = [z for k, z in enumerate(t["zeilen"]) if k not in weg]


def _nb_weiter_satz(s):
    """n7: Satz, der nach „Unauffälliger Befund.“ die nächste Untersuchung beginnt – ein Befund, keine Verneinung/Normal."""
    return not _NB_VERNEINT.search(s) and not _nur_normal(s) and not _NB_NORMAL_SATZ.match(s.strip()) \
        and not _nb_bestaetigung(s) and not _NB_SCHLUSS.match(s.strip())


_NB_BEINARTERIE = re.compile(r"(?:femoral|krural|poplite|tibial|profunda|becken|bein|unterschenkel)\w*arterie|"
                             r"arteria\s+(?:femoralis|poplitea|tibialis|profunda|dorsalis\s+pedis|fibularis)", re.I)
_NB_DEXA = re.compile(r"osteopor|osteopen|manitoba|risikogruppe|mikroarchitektur|\bt-?(?:wert|score)\b|\btbs\b|\bfrax\b|"
                      r"knochendichte(?!screening)", re.I)
_SONO_TITEL = re.compile(r"sonogra|ultraschall|duplex", re.I)

# kaiscribe-diagnose-beschreibung-n3 (Stufe 5, Gutachter „Widerspruch Normaltext ↔ Diagnose“): Sono-/Organ-Vorlagen haben
# je Organ einen Normalsatz („Die Leber von normaler Form, Größe und Struktur.“). Ein diktierter Befund zu diesem Organ
# („Mäßige Steatosis hepatis.“) stand bisher am Ende des Befunds – neben dem Normalsatz (Widerspruch). Jetzt ersetzt er den
# Normalsatz genau dieses Organs (nur wenn der Normalsatz kein anderes Organ nennt), sonst wie bisher ans Ende.
_ORGANE = [
    ("leber", r"leber|hepat|steatos"),
    ("gallenblase", r"gallenblase|chole[cz]yst|gallenstein|cholelith|gallenblasen"),
    ("gallenwege", r"gallenweg|choledoch|ductus hepaticus|aerobilie"),
    ("milz", r"\bmilz|splen"),
    ("pankreas", r"pankrea|pancrea"),
    ("nieren", r"niere|nephr|nierenbecken|harnstau|reflexband|\bnbks?\b"),
    ("aorta", r"\baorta|aorten|\baaa\b"),
    ("harnblase", r"harnblase|\bblase\b|blasenwand"),
    ("uterus", r"uterus|myom|hysterektom|endometri"),
    ("ovarien", r"ovar|adnex"),
    ("prostata", r"prostat"),
    ("schilddruese", r"schilddrüs|thyre|schilddrüsenlappen|isthmus"),
    ("speicheldruesen", r"parotis|submandibular|speicheldrüs|sialo"),
    # n7 (Gutachter g2 RH18/RH58/RH28): Schluckakt – diktierte Epiglottis-/Peristaltik-/Reflux-Befunde ersetzen den Normalsatz
    ("epiglottis", r"epiglottis"),
    ("peristaltik", r"peristaltik|tertiäre\s+kontraktion|(?:o|oe|ö)sophag\w*\s+kontraktion|kontraktionen\s+des\s+\w*\s*(?:o|oe|ö)sophag"),
    ("reflux", r"gastro-?(?:o|oe|ö)e?sophageal\w*\s+reflux|siphon"),
]
_ORGAN_RE = [(n, re.compile(m, re.I)) for n, m in _ORGANE]
_ORGAN_NORMAL = re.compile(r"normal|unauffällig|o\.\s?b\.|regelrecht|glatt|konkrementfrei|homogen|nicht (?:ausgeweitet|erweitert"
                           r"|vergrößert)|keine auffälligkeiten|altersentsprechend"
                           r"|kippung der epiglottis unter die horizontale|kein\w* gastro\w* reflux", re.I)   # n7 Schluckakt


_PROTHESE = re.compile(r"\btep\b|[a-zäöüß-]*prothes|gelenkersatz|gelenksersatz|\bhtep\b|\bktep\b", re.I)
_NATIV_GELENK = re.compile(r"gelenkspalt|gelenksspalt|gelenkfläche|gelenksfläche|gelenkkörper|gelenkskörper|kongruen|"
                           r"artikulierend|knorpel|femoropatellar|retropatellar|pfannendach|pfannendächer|hüftkopf|"
                           r"hüftköpfe|meniskus|menisken|ccd-winkel|freie gelenk|"
                           # n10 (Gutachter g6 kp RH98 14.12.): Handgelenks-Endoprothese ↔ Nativ-Handgelenk-Normaltext
                           r"handwurzelknochen\s+zueinander|scapholun|neutralstellung\s+der\s+ulna|"
                           r"mitabgebildeten\s+anteile\s+von\s+radius", re.I)


def _prothese_normalsaetze(t, bef, rumpf):
    """kaiscribe-diagnose-beschreibung-n3 (Gutachter: „Nativ-Gelenk-Normaltext neben Knie-TEP“): diktierte Prothese ersetzt
    die Normalsätze des natürlichen Gelenks (Gelenkspalt, Gelenkflächen, Knorpel, Hüftkopf …) im selben Abschnitt; der
    diktierte Satz kommt an die Stelle des ersten. Einseitige Prothese lässt Sätze über beide Seiten stehen. → True/False"""
    if not _PROTHESE.search(rumpf) or re.match(r"(?:kein|keine|ohne)\b", rumpf, re.I):
        return False
    einseitig = br.wid_seite(rumpf) in ("rechts", "links") or not re.search(r"beid|bds", rumpf, re.I)
    # kaiscribe-wortlaut-durchsicht-n1 (Georg 28.12.2026, Antwort 2, nur Übung): eine Hüft-TEP ändert am mituntersuchten Knie nichts
    huefte = _uebungstexte_an() and re.search(r"hüft|(?<!\w)h-?tep", rumpf, re.I) and not re.search(r"knie|(?<!\w)k-?tep", rumpf, re.I)
    if huefte and re.search(r"knie", t["titel"] or "", re.I) and not re.search(r"hüft|becken|bein", t["titel"] or "", re.I):
        return False
    gesetzt = False
    for zi in bef:
        z = t["zeilen"][zi]
        neu, pos = [], 0
        for a, e in br.saetze_mit_lage(z, ordinal=True):
            x = z[a:e]
            if huefte and re.match(r"\s*knie", z, re.I):
                continue
            if _NATIV_GELENK.search(x) and _ORGAN_NORMAL.search(x + " regelrecht" if re.search(r"kongruen|normal|normbereich|regelrecht|"
                                                                                                r"glatt|ordnungsgem|neutralstellung",
                                                                                                x, re.I)
                                                                 else x) \
                    and not ergebnisrelevant(x) and not (einseitig and re.search(r"\bbeide|\bbeider|beidseits", x, re.I)):
                neu.append(z[pos:a])
                if not gesetzt:
                    neu.append(rumpf + " ")
                    gesetzt = True
                pos = e
        if pos:
            neu.append(z[pos:])
            t["zeilen"][zi] = re.sub(r"[ \t]{2,}", " ", "".join(neu)).strip()
    return gesetzt


# kaiscribe-diagnose-beschreibung-n3 (Stufe 5, Gutachter „Normalsatz widerspricht Diagnose“): Nur-Befund-Ergänzung zum
# Widerspruchs-Katalog (vorlagen_vorrang.json bleibt für den klassischen Weg unverändert). (Diktat-Muster, Normalsatz-Muster):
# der ERSTE passende Normalsatz des Abschnitts wird durch den diktierten Satz ersetzt.
_NB_WID_TABELLE = [(re.compile(d, re.I), re.compile(n, re.I)) for d, n in (
    (r"knochendichte\w*\s+auffällig|osteopen|osteopor|kalksalz\w*\s*(?:minderung|gemindert|vermindert)|demineralis|"
     r"kalksalzarm", r"mineralgehalt|kalksalzgehalt"),
    (r"(?<!kein )(?<!keine )(?<!ohne )(?:gastro-?\s?o?e?ösophageal\w*|gastrooesophageal\w*)?\s*reflux",
     r"kein\w*\s+(?:gastro-?\s?o?e?ösophageal\w*\s+|gastrooesophageal\w*\s+)?reflux"),
    (r"(?<!kein )(?<!keine )lymphknoten\w*\s+(?:\w+\s+){0,3}(?:pathologisch|suspekt|vergrößert|semisuspekt)|"
     r"pathologisch\w*\s+lymphknoten|lymphadenopath|lymphom|"
     # n6 (Gutachter g1 RH31/RH157/RH132): „Vergrößerte/Semisuspekter Lymphknoten …“, „Lymphknoten ohne Fetthilus …,
     # als semisuspekt zu werten“ (Adjektiv vorne bzw. weiter hinten im selben Satz)
     r"(?:vergrößert|vergroessert|(?<!in)suspekt|entrundet|pathologisch)\w*\s+(?:\w+\s+){0,2}lymphknoten|"
     r"lymphknoten\w*\b[^.;]{0,90}\b(?:semi|hoch)?suspekt",
     r"kein\w*\s+(?:anhalt|nachweis|hinweis)\s+(?:für|auf)?\s*pathologisch\w*\s+lymphknoten|"
     r"keine?\s+(?:pathologisch\w*\s+)?lymphknoten"),
    (r"(?<!kein )(?<!keinen )erguss|ergüsse|freie\s+flüssigkeit\b(?!.*kein)", r"kein\w*\s+(?:nachweis\s+)?(?:freier\s+flüssigkeit|"
     r"\w*erguss)"),
    (r"ac-?gelenk\w*\s*arthros|acromioclavicular\w*\s*arthros|ac-arthros|arthrose\s+(?:im|des)\s+ac-gelenk|"
     r"\bacg-?\s*(?:gelenk\w*)?\s*arthros",
     r"ac-gelenk\w*\s+(?:ist\s+)?(?:altersentsprechend|unauffällig|regelrecht|normal)"),
    (r"ulna[- ]?(?:plus|minus)", r"neutralstellung\s+der\s+ulna"),
    # n10 (Gutachter g6/g7 RH10 04.12.): retroperitoneale Raumforderung ↔ „Die Aorta und Vena cava von normalem Verlauf …“
    (r"retroperitone\w*\s+(?:\w+\s+){0,2}raumforderung|raumforderung\s+(?:\w+\s+){0,3}retroperitone",
     r"^\s*die\s+aorta\s+und\s+vena\s+cava\s+von\s+normalem"),
    (r"hallux|metatarsus\s+primus|krallenzeh|hammerzeh|digitus\s+\w+\s+(?:varus|valgus)",
     r"stellung\s+der\s+phalangen"),
    (r"überdachung|pfannendach\w*\s+(?:steil|dysplas|flach)|hüftdysplas", r"pfannendäch|pfannendach"),
    (r"spondylarthros|facettengelenk\w*\s*arthros|baastrup|nearthros\w*\s+interspin",
     r"gelenkfortsätze\s+sind\s+ordnungsgemäß|kleinen\s+wirbelgelenke\s+sind\s+ohne"),
    (r"intima-media\w*\s+(?:\w+\s+){0,3}(?:verdick|hyperplas|verbreiter)|imt-?\s*verdick|intima-media-hyperplas",
     r"intima-media-komplex\s+.*normbereich"),
    (r"(?<!z\.n\. )(?<!zustand nach )divertik(?!ulose)", r"glatt\s+begrenzt|gut\s+entfaltbar"),
    (r"chole[cz]ystektom|\bche\b", r"gallenblase"),
    (r"hysterektom", r"\buterus\b"),
    (r"plaque|intima\w*\s*hyperplas|intima-media-hyperplas|stenos|verkalk|"
     r"(?:verbreitert|verdickt)\w*\s+(?:\w+\s+){0,2}intima|intima-media\w*\s+(?:\w+\s+){0,3}(?:verdick|verbreiter)",
     r"arteri\w*\s+carotis\b.*unauffällig\s+zur\s+darstellung"),
    # kaiscribe-diagnose-beschreibung-n4 (Gutachter r10 „widerspruch“): Skoliose ↔ Lordose/Kyphose + „Stellung regelrecht“,
    # Finger-/Handwurzel-Arthrose ↔ „Gelenkspalten allseits normal weit“, Erosion ↔ „glatte und scharfe Kortikalis“
    (r"skolio|skoliotisch|rotationsfehlstell", r"^\s*(?:normale|harmonische)\s+(?:lordose|kyphose)\b"),
    (r"skolio|skoliotisch|rotationsfehlstell", r"nach\s+anzahl,\s+form,\s+größe\s+und\s+stellung\s+zueinander\s+regelrecht"),
    (r"(?:\bdip|\bpip|\bmcp|\bcmc|\bstt|\bip|interphalangeal\w*|finger\w*|daumensattel\w*)[\s-]*(?:gelenk\w*)?[\s-]*arthros|"
     r"rhizarthros|heberden|bouchard|polyarthros", r"gelenkspalten\s+sind\s+allseits\s+normal\s+weit"),
    (r"(?<!kein )(?<!keine )erosi(?:on|v)", r"^\s*glatte\s+und\s+scharfe\s+(?:kontur|begrenzung)\s+der\s+kortikalis"),
    (r"intima\w*\s*hyperplas|intima-media\w*\s+(?:\w+\s+){0,3}(?:verdick|verbreiter)|\bimt\b|intima-media-hyperplas|"
     r"(?:verbreitert|verdickt|hyperplastisch)\w*\s+(?:\w+\s+){0,2}intima",
     r"intima-media-komplex\s+.*normbereich"),
    (r"hämatom|haematom", r"ohne\s+hinweis\s+auf\s+muskelfaserrisse,\s+hämatome"),
    # n6 (Gutachter g1 RH88): diktierte Coxarthrose ↔ Vorlagen-Satz „Keine Coxarthrosezeichen.“ (Becken+Hüfte)
    (r"(?<!kein )(?<!keine )(?<!ohne )coxarthros", r"^\s*keine\s+coxarthrose\w*\.?\s*$"),
    # kaiscribe-diagnose-beschreibung-n5 (Übung RH123/RH158, Schilddrüse): Größe ↔ „Beide Lappen normal groß“, Knoten/Zyste
    # ↔ „Keine fokalen Läsionen (Knoten oder Zysten)“
    (r"(?:verkleinert|vergrößert|vergroessert)\w*\s+(?:\w+\s+){0,2}(?:organ|schilddrüse|lappen)|"
     r"(?:organ|schilddrüse|lappen)\w*\s+(?:\w+\s+){0,2}(?:verkleinert|vergrößert)|struma|hypoplas",
     r"beide\s+lappen\s+normal\s+groß"),
    (r"(?<!kein )(?<!keine )(?<!ohne )(?:knoten|adenom|(?<!nieren)(?<!leber)(?<!chole)zyste(?!ktom)|kolloidzyst|läsion|herdbefund)",
     r"keine\s+fokalen\s+läsionen"),
    # kaiscribe-diagnose-beschreibung-n5 (Übung RH46/RH38, Phlebographie): Stammvenen-Insuffizienz ↔ „Beim Pressen kein
    # retrograder Blutstrom …“, regressive tiefe Unterschenkelvenen ↔ „… paarig angelegt, unauffällig kontrastiert“
    (r"(?:insuffizien\w*\s+(?:\w+\s+){0,3}(?:v\.|vena)\s*saphena|saphena\s+(?:magna|parva)\w*\s+(?:\w+\s+){0,2}insuffizien|"
     r"(?:stammvenen|magna|parva)\w*\s*insuffizien|(?:leisten|krossen)rezidiv|retrograd\w*\s+(?:blut)?strom|"
     r"insuffizien\w*\s+(?:\w+\s+){0,2}magnarest)",
     r"beim\s+pressen\s+kein\s+retrograder\s+blutstrom"),
    (r"(?:regressiv\w*\s+(?:\w+\s+){0,2}(?:tiefe\w*\s+)?unterschenkelvenen|tiefe\w*\s+unterschenkelvenen\s+(?:\w+\s+){0,3}"
     r"regressiv|postthrombotisch)",
     r"tiefen\s+unterschenkelvenen\s+paarig\s+angelegt,\s+unauffällig\s+kontrastiert"),
    (r"(?<!kein )(?<!keine )(?<!ohne )(?:lipom|raumforderung|tumor|ganglion|fibrom|hämangiom|haemangiom|neurom|"
     r"(?<!nieren)(?<!leber)(?<!chole)zyste(?!ktom))", r"kein\w*\s+(?:nachweis|hinweis|anhalt)\s+(?:einer|auf|für)?\s*(?:\w+\s+){0,3}raumforderung"),
)]


# n5: Vorlagen-Marke am Satzanfang („Schilddrüse: “, „Parenchym: “, „Rechts: “) – bleibt, wenn der Satz ersetzt wird
_MARKE = re.compile(r"^\s*[A-ZÄÖÜ][a-zäöüß-]{2,20}:\s+")
# n5: Normalsätze mit Pathologie-Stichwort: Phlebo „Die tiefen Unterschenkelvenen paarig angelegt, unauffällig
# kontrastiert.“ („vene“ steht in der Stichwortliste), Schilddrüse „Keine fokalen Läsionen (Knoten oder Zysten).“
_UNTERSCHENKELVENEN_NORMAL = re.compile(r"tiefen\s+unterschenkelvenen\s+paarig\s+angelegt,\s+unauffällig\s+kontrastiert|"
                                        r"^\s*(?:[A-ZÄÖÜ]\w+:\s*)?keine\s+fokalen\s+läsionen\s+\(knoten\s+oder\s+zysten\)",
                                        re.I)   # + Schilddrüse (RH123): Verneinung reicht über die Klammer


def _normal_pruef(x):
    """Normalsatz-Prüfung ohne „…frei“-Wörter („konkrementfrei“ ist kein Konkrement)."""
    return re.sub(r"[\wäöüß]+frei\b", "", x or "")


def _nb_tabelle_ersetzen(t, bef, rumpf, ansonsten=False, nur_weg=False):
    """Jeder passende Tabellen-Eintrag: der erste Normalsatz wird durch den diktierten Satz ersetzt, Normalsätze weiterer
    Einträge (z. B. „Intimahyperplasie mit Plaques“: IMT-Normalsatz UND „Carotiden unauffällig“) fallen weg.
    ansonsten=True (der Satz steht schon an Stelle des Sono-Allgemeinsatzes): Normalsatz → „Ansonsten kein …“.
    nur_weg=True (n5: Verlaufssatz steht schon oben): widersprechender Normalsatz fällt nur weg."""
    if re.match(r"(?:kein|keine|ohne)\b", rumpf, re.I):
        return False
    gesetzt = False
    for rd, rn in _NB_WID_TABELLE:
        m = rd.search(rumpf)
        if not m or _RELEVANT_NEG.search(rumpf[:m.start()]):
            continue
        if m.group(0).lower() == "divertik" and re.search(r"(?:magen|blasen)-?$", rumpf[:m.start()], re.I) \
                and diagnose_bleibt_an():       # kaiscribe-gelerntes-einbauen-n3: „Magendivertikel“ ist nicht der Oesophagus
            continue
        fertig = False
        for zi in bef:
            z = t["zeilen"][zi]
            for a, e in br.saetze_mit_lage(z, ordinal=True):
                x = z[a:e]
                xp = _normal_pruef(x)
                if rn.search(x) and x.strip() != rumpf.strip() and rumpf not in x and x.strip() not in t.get("_dikt", ()) \
                        and (not ergebnisrelevant(xp) or _UNTERSCHENKELVENEN_NORMAL.search(x)) \
                        and not (_NB_ZUSATZ.search(xp) and not re.search(r"\bkein|\bohne", x, re.I)):
                    if ansonsten and re.match(r"\s*(?:kein|keine|unauffällig)", x, re.I) \
                            and not re.match(r"\s*(?:ansonsten|im übrigen)", x, re.I):
                        neu = "Ansonsten " + x.strip()[0].lower() + x.strip()[1:]
                    else:
                        neu = "" if (gesetzt or ansonsten) else rumpf
                    if nur_weg:
                        neu = ""
                    ms = _MARKE.match(x)              # n5: „Rechts:“/„Schilddrüse:“-Marke der Zeile bleibt
                    if ms and not _MARKE.match(neu):
                        neu = ms.group(0).strip() + (" " + neu if neu else "")
                    t["zeilen"][zi] = re.sub(r"[ \t]{2,}", " ", z[:a] + neu + z[e:]).strip()
                    gesetzt = fertig = True
                    break
            if fertig:
                break
    return gesetzt


_SYSTEMISCH = re.compile(r"knochendichte\w*\s+auffällig|osteopen|osteopor|kalksalz\w*\s*(?:minderung|gemindert|vermindert)|"
                         r"demineralis|kalksalzarm", re.I)
_MINERAL_NORMAL = re.compile(r"^(?:der\s+)?mineralgehalt\s+und\s+(?:die\s+)?knochenstruktur\s+(?:sind\s+)?(?:unauffällig|"
                             r"regelrecht|normal)\w*\.?$", re.I)
_UMGEBUNG_NORMAL = re.compile(r"^(?:Umgebung:\s*)?Unauffällige\s+Darstellung\s+der\s+umgebenden\s+Gewebestrukturen")


def _nb_systemisch(teile, diktiert):
    """kaiscribe-diagnose-beschreibung-n3 (Gutachter): (1) Osteopenie/auffälliges Knochendichtescreening gilt für das ganze
    Skelett – „Mineralgehalt und Knochenstruktur sind unauffällig.“ fällt in ALLEN Abschnitten weg (der Befund steht im
    diktierten Abschnitt). (2) Sono-Allgemeinvorlage mit diktiertem Befund: „Unauffällige Darstellung der umgebenden
    Gewebestrukturen …“ → „Ansonsten unauffällige Darstellung …“ (Ordi-Wortlaut, kein Widerspruch)."""
    sys_ = any(_SYSTEMISCH.search(d) and not re.match(r"(?:kein|keine|ohne)\b", d, re.I) for d in diktiert)
    for t in teile:
        bef, _erg = _rest_abschnitt(t)
        for zi in bef:
            z = t["zeilen"][zi]
            neu, pos = [], 0
            for a, e in br.saetze_mit_lage(z, ordinal=True):
                x = z[a:e].strip()
                if sys_ and _MINERAL_NORMAL.match(x):
                    neu.append(z[pos:a])
                    pos = e
                elif t.get("erg_ersetzt") and _UMGEBUNG_NORMAL.match(x):
                    k = z.find("Unauffällige Darstellung der umgebenden", a)
                    neu.append(z[pos:k] + "Ansonsten unauffällige")
                    pos = k + len("Unauffällige")
            if pos:
                neu.append(z[pos:])
                t["zeilen"][zi] = re.sub(r"[ \t]{2,}", " ", "".join(neu)).strip()


_SONO_ALLGEMEIN = re.compile(r"^sonomorphologisch\s+unauffällige\s+verhältnisse\b", re.I)


def _sono_allgemein_ersetzen(t, bef, rumpf, relevant):
    """Sono-Allgemeinvorlage: „Sonomorphologisch unauffällige Verhältnisse der (Weichteile im Bereich der) untersuchten
    Region.“ widerspricht jedem diktierten Befund → der erste pathologische Satz ersetzt ihn (Gutachter n3)."""
    if not (relevant(rumpf) or (_NB_WEITER and relevant is not ergebnisrelevant and ergebnisrelevant_nb_schwach(rumpf)
                                 and not re.search(r"untersuch|aufnahme|lagerung|beurteilbar|eingeschränkt|darstellung|"
                                                   r"(?<![\wäöüß])(?:kein\w*|ohne|nicht)(?![\wäöüß])", rumpf, re.I))) \
            or re.match(r"(?:kein|keine|ohne)\b", rumpf, re.I):
        return False
    for zi in bef:
        z = t["zeilen"][zi]
        for a, e in br.saetze_mit_lage(z, ordinal=True):
            if _SONO_ALLGEMEIN.match(z[a:e].strip()):
                t["zeilen"][zi] = re.sub(r"[ \t]{2,}", " ", z[:a] + rumpf + z[e:]).strip()
                return True
    return False


def _organe(satz):
    return {n for n, r in _ORGAN_RE if r.search(satz or "")}


def _organ_lage(z):
    """Satzlagen einer Zeile; „Die Milz o. B. Das Pancreas …“ = zwei Sätze."""
    lage = []
    for a, e in br.saetze_mit_lage(z, ordinal=True):
        k = a
        for m in re.finditer(r"o\.\s?B\.\s+(?=[A-ZÄÖÜ])", z[a:e]):
            lage.append((k, a + m.start() + len(m.group(0).rstrip())))
            k = a + m.end()
        lage.append((k, e))
    return lage


_KLEINE_NIERENZYSTE = re.compile(r"\bklein\w*|parapelvin|\b\d{1,2}(?:[,.]\d)?\s*mm\b", re.I)
_NIERENZYSTE_GROSS = re.compile(r"komplizier|bosniak|septier|solide|verkalk|\d+(?:[,.]\d+)?\s*cm\b|multipl|zystenniere|"
                                r"empfohlen|empfehlen|abklärung", re.I)


def _organ_normalsatz_ersetzen(t, bef, rumpf):
    """Diktierter Organ-Befund ersetzt den Normalsatz desselben Organs im Befund (→ True), sonst False."""
    org = _organe(rumpf)
    if len(org) != 1 or _nur_normal(rumpf) or re.match(r"(?:kein|keine|ohne|im übrigen|ansonsten)\b", rumpf, re.I):
        return False
    for zi in bef:
        z = t["zeilen"][zi]
        for a, e in _organ_lage(z):
            satz = z[a:e]
            if _organe(satz) == org and _ORGAN_NORMAL.search(satz) and not ergebnisrelevant(_normal_pruef(satz)):
                mk_ = _MARKE.match(satz)          # n5 (RH158): „Schilddrüse: …“-Marke der Vorlage bleibt
                neu = (mk_.group(0).strip() + " " + rumpf) if mk_ and not _MARKE.match(rumpf) else rumpf
                if org == {"nieren"} and re.search(r"zyst", rumpf, re.I) and _organ_ganz_normal(satz) \
                        and _KLEINE_NIERENZYSTE.search(rumpf) and not _NIERENZYSTE_GROSS.search(rumpf):
                    # kaiscribe-rh76-n2 (Georg RH2, Nachtrag 7): Nierenzyste widerspricht „Beide Nieren von normaler Form,
                    # Größe und Struktur.“ nicht (Georgs Korrektur 18.12. ließ ihn stehen) → im Nieren-Teil, der Normalsatz
                    # eingeschränkt („Beide Nieren ansonsten von …“, Gutachter-Lauf 14.–18.12. RH104/RH24 kp)
                    eing = re.sub(r"^((?:Beide|Die)\s+(?:rechte\s+|linke\s+)?Nieren?)\s+(?!ansonsten)", r"\1 ansonsten ", satz.strip())
                    neu = (rumpf + " " + eing) if eing != satz.strip() else (satz.strip() + " " + rumpf)
                t["zeilen"][zi] = re.sub(r"[ \t]{2,}", " ", (z[:a] + neu + z[e:])).strip()
                return True
    return False


_ORGAN_REST = {"reflux", "peristaltik", "epiglottis"}


def _organ_rest_weg(t, bef, rumpf, ersetzt, diktiert):
    """n7 (Gutachter g2 RH28/RH58/RH18): Schluckakt – ein diktierter Reflux-/Peristaltik-/Epiglottis-Befund lässt keinen
    Normalsatz desselben Organs stehen („Auch im Rahmen des Wasser-Siphon-Tests kein … Reflux“ – die Vorlage hat zwei).
    Der erste kommt an die Stelle (wenn noch nicht ersetzt), die übrigen fallen weg. → True, wenn eingesetzt."""
    org = _organe(rumpf)
    if len(org) != 1 or not (org & _ORGAN_REST) or _nur_normal(rumpf) \
            or re.match(r"(?:kein|keine|ohne|im übrigen|ansonsten)\b", rumpf, re.I):
        return False
    gesetzt = ersetzt
    for zi in bef:
        z = t["zeilen"][zi]
        stuecke, pos = [], 0
        for a, e in br.saetze_mit_lage(z, ordinal=True):
            satz = z[a:e].strip()
            if satz in diktiert or satz == rumpf.strip() or _organe(satz) != org or not _ORGAN_NORMAL.search(satz) \
                    or ergebnisrelevant(_normal_pruef(satz)):
                continue
            stuecke.append(z[pos:a])
            if not gesetzt:
                stuecke.append(rumpf)
                gesetzt = True
            pos = e
        if stuecke:
            stuecke.append(z[pos:])
            t["zeilen"][zi] = re.sub(r"[ \t]{2,}", " ", "".join(stuecke)).strip()
    return gesetzt and not ersetzt


def _organ_normal_wortlaut(t, rumpf):
    """n5: ganzer diktierter Organ-Normalsatz ersetzt den Vorlagen-Normalsatz desselben Organs (→ True)."""
    org = _organe(rumpf)
    if len(org) != 1:
        return False
    bef, _erg = _rest_abschnitt(t)
    for zi in bef:
        z = t["zeilen"][zi]
        for a, e in _organ_lage(z):
            satz = z[a:e]
            if satz.strip() in t.get("_dikt", ()) or _organe(satz) != org or not _ORGAN_NORMAL.search(satz) \
                    or ergebnisrelevant(_normal_pruef(satz)) or len(_organe(satz)) != 1:
                continue
            mk_ = _MARKE.match(satz)
            neu = (mk_.group(0).strip() + " " + rumpf) if mk_ and not _MARKE.match(rumpf) else rumpf
            t["zeilen"][zi] = re.sub(r"[ \t]{2,}", " ", z[:a] + neu + z[e:]).strip()
            return True
    return False


# n9 (Gutachter g5 kp RH80/RH6): diktierter NORMAL-Satz (ohne Organwort aus _ORGANE) ersetzt den inhaltsgleichen
# Vorlagensatz statt ihn zu doppeln: (Diktat-Muster, Vorlagen-Muster)
_NB_NORMAL_ERSATZ = [
    (re.compile(r"vertebralis.*(?:flow|fluss|strömung)|(?:flow|fluss|strömung).*vertebralis", re.I),
     re.compile(r"vertebralis.*(?:flow|fluss|strömung)", re.I)),
    (re.compile(r"(?:flow|fluss|strömung).*\b[ck]arotis|\b[ck]arotis.*(?:flow|fluss|strömung)", re.I),
     re.compile(r"in\s+allen\s+gefäßabschnitten\s+(?:\w+\s+)?(?:flow|fluss)", re.I)),
    (re.compile(r"^(?:kein|keine)\b.*\blymphknoten", re.I),
     re.compile(r"^(?:kein|keine)\b.*\blymphknoten", re.I)),
]


# n9 (Gutachter g5 kp RH34): diktierter Befund → widersprechender Normal(teil)satz der Vorlage (Funktions-HWS u. a.):
# (Diktat-Muster, Vorlagen-Muster, Ersatz) – Ersatz None = ganzer Satz weg, sonst re.sub des Vorlagen-Musters im Satz
_NB_FOLGE_WEG = [
    (re.compile(r"atlantodental\w*|atlantoaxial\w*\s*arthros", re.I),
     re.compile(r"\s+mit\s+unauffälligen\s+atlantoaxialgelenken", re.I), ""),
    (re.compile(r"bewegungseinschränk|eingeschränkte\s+(?:ante|retro|inklin|reklin|beweg|seg)|hypomobil", re.I),
     re.compile(r"normale\s+winkelverhältnisse", re.I), None),
    (re.compile(r"osteochondros|höhenminder\w*\s+(?:der|des)\s+bandscheib|bandscheibenfach\w*\s+verschmäl", re.I),
     re.compile(r"bandscheibenfächer:?\s*reguläre\s+form", re.I), None),
    # n9 (Gutachter g5 kp RH123 23.11.): Schilddrüsenknoten ↔ „Parenchym: Homogen, echonormal.“ → „Ansonsten homogen …“
    (re.compile(r"knoten|adenom|zyst|nodul|herdbefund|läsion", re.I),
     re.compile(r"(?<=Parenchym: )Homogen(?=, echonormal)"), "Ansonsten homogen"),
]


def _nb_folge_weg(teile, diktiert):
    """n9: Tabelle _NB_FOLGE_WEG auf alle Abschnitte, deren Text einen passenden (nicht verneinten) diktierten Satz hat."""
    for t in teile:
        bef, _erg = _rest_abschnitt(t)
        text = " ".join(t["zeilen"][zi] for zi in bef)
        dik = [d for d in diktiert if d in text]
        leer = []
        for rd, rn, ersatz in _NB_FOLGE_WEG:
            if not any((m := rd.search(d)) and not re.search(r"\b(?:kein\w*|ohne|nicht)\b", d[:m.start()], re.I)
                       for d in dik):
                continue
            for zi in bef:
                z = t["zeilen"][zi]
                stuecke, pos = [], 0
                for a, e in br.saetze_mit_lage(z, ordinal=True):
                    x = z[a:e]
                    if x.strip() in dik or not rn.search(x):
                        continue
                    stuecke.append(z[pos:a])
                    if ersatz is not None:
                        stuecke.append(rn.sub(ersatz, x))
                    elif re.match(r"\s*[A-ZÄÖÜ][\wäöüß -]{2,30}:\s*\S", x) and _MARKE.match(x):
                        stuecke.append(_MARKE.match(x).group(0))   # „Bewegungsdiagramm:“-Marke bleibt, falls mehr folgt
                    pos = e
                if stuecke:
                    stuecke.append(z[pos:])
                    neu = re.sub(r"[ \t]{2,}", " ", "".join(stuecke)).strip()
                    if _MARKE.fullmatch(neu + " ") or re.fullmatch(r"[\wäöüß -]+:", neu):
                        neu = ""
                    t["zeilen"][zi] = neu
                    if not neu:
                        leer.append(zi)
        for zi in sorted(set(leer), reverse=True):     # geleerte Zeile ganz weg (keine Leerzeile im Befund)
            del t["zeilen"][zi]


def _organ_normal_aussage(satz):
    """n9 (kp RH81): „Die Milz normgroß und homogen.“ – Normal-Aussage über GENAU ein Organ (ohne Pathologie)."""
    return len(_organe(satz)) == 1 and bool(_ORGAN_NORMAL.search(satz)) and not br.has_pathology(satz) \
        and not ergebnisrelevant(_normal_pruef(satz))


def _nb_normal_ersatz(t, rumpf):
    """n9: diktierter Normalsatz ersetzt den inhaltsgleichen Vorlagensatz (Tabelle _NB_NORMAL_ERSATZ) → True."""
    if br.has_pathology(rumpf):
        return False
    bef, _erg = _rest_abschnitt(t)
    for rd, rn in _NB_NORMAL_ERSATZ:
        if not rd.search(rumpf):
            continue
        for zi in bef:
            z = t["zeilen"][zi]
            for a, e in br.saetze_mit_lage(z, ordinal=True):
                satz = z[a:e]
                if satz.strip() in t.get("_dikt", ()) or not rn.search(satz.strip()) \
                        or (not re.match(r"\s*(?:kein|keine)\b", satz, re.I)        # verneinter Vorlagensatz ist normal
                            and (br.has_pathology(satz) or ergebnisrelevant(_normal_pruef(satz)))):
                    continue
                t["zeilen"][zi] = re.sub(r"[ \t]{2,}", " ", z[:a] + rumpf + z[e:]).strip()
                return True
    return False


def _erg_schon_befund(teile, templates, ibl_saetze=()):
    """kaiscribe-kp-evolution-kompakt-n1 (Nur-Befund-Weg): steht im Ergebnis eines Abschnitts schon ein BEFUND (Vorschlag
    im Kompakt-Vorschlag, von Hand getippt, vorher diktiert = Grundlage nach Handänderung) und nicht nur das Normal-
    Ergebnis, ersetzt ein neuer ergebnisrelevanter Satz es nicht mehr – er kommt als weiterer Punkt dazu (vorher ging
    der stehende Befund still verloren). Markiert den Abschnitt wie „Ergebnis schon ersetzt“."""
    menge = None
    for t in teile:
        _, erg = _rest_abschnitt(t)
        inhalt = [k for k in erg if t["zeilen"][k].strip() and not t["zeilen"][k].strip().startswith("⚠")
                  and "\u2063" not in t["zeilen"][k]          # Platzhalter (Nervensono „⁣ERGEBNIS⁣“)
                  and not iblb_zeile(t["zeilen"][k], ibl_saetze)]
        if not inhalt:
            continue
        if menge is None:
            menge = normal_saetze(templates)
        patho = False
        for k in inhalt:
            z = _NUM.sub("", t["zeilen"][k].strip())
            for a, e in br.saetze_mit_lage(z):
                satz = z[a:e].strip()
                if satz and not (_nur_normal(satz) or _norm(satz) in menge or _normal_ohne_seite(satz, menge)):
                    patho = True
        if patho:
            t["erg_ersetzt"] = True
            t["erg_letzt"] = inhalt[-1]


_SEITE_RX = re.compile(r"\s+(?:beidseits|bds\.|rechts|links|re\.|li\.)(?=[\s.,;]|$)", re.I)


def _normal_ohne_seite(satz, menge):
    """Normal-Ergebnis mit Seite aus dem Titel („Regelrechte Darstellung des Kniegelenkes rechts.“) = Vorlagensatz."""
    n = _norm(_SEITE_RX.sub("", satz))
    return bool(n) and n in menge


_SEITEN_ZEILE = re.compile(r"^\s*(Rechts|Links)\s*:", re.I)
_SEITE_VORN = re.compile(r"^\s*(rechts|links)\b\s*[:,]?\s*", re.I)


def _bein_seite(t, rumpf):
    """n5 (Übung RH38/RH46/RH40, Phlebographie beider Beine): Gerüst mit „Rechts: …“- und „Links: …“-Zeile. Diktat
    „Rechts: …“/„Links …“ (oder nur „Rechts.“) wählt die Zeile; Folgesätze ohne Seite bleiben auf dieser Seite.
    → (Präfix fürs Ergebnis „Rechts: “, Rumpf ohne Seitenwort, nur_seite)."""
    seiten = {m.group(1).lower() for z in t["zeilen"] for m in [_SEITEN_ZEILE.match(z)] if m}
    if seiten != {"rechts", "links"}:
        return "", rumpf, False
    mt = re.search(r"\b(rechten|linken)\s+beins?\b", rumpf, re.I)
    if mt and _nur_region(rumpf):              # „Aszendierende Pressphlebographie des linken Beins.“ wählt die Seite
        t["seite_akt"] = "rechts" if mt.group(1).lower() == "rechten" else "links"
        return "", rumpf, True
    m = _SEITE_VORN.match(rumpf)
    if m:
        t["seite_akt"] = m.group(1).lower()
        rumpf = rumpf[m.end():].strip()
        if not rumpf.strip(" ."):
            return "", rumpf, True
        rumpf = rumpf[:1].upper() + rumpf[1:]
    akt = t.get("seite_akt")
    if not akt or re.search(r"\b(?:recht|link)\w*\b|beidseit", rumpf, re.I):
        return "", rumpf, False
    return akt.capitalize() + ": ", rumpf, False


_SCHULTER_SONO = re.compile(r"supraspinatus|infraspinatus|subscapularis|rotatorenmanschette|bursa\s+subacromial|"
                            r"bursitis\s+subacromial|subacromial\w*[- ]subdeltoid", re.I)


def _schulter_vorlage(teile, text, templates):
    """n10 (Gutachter g6 RH71): CAS „Sono Bewegungsapparat“ öffnet die Sono-Allgemeinvorlage („Echotextur: Parenchym
    homogen …“) – diktiert ist ein Schulter-Befund (Supraspinatussehne, Bursa subacromialis …) → der Abschnitt bekommt die
    Schulter-Sonographie-Vorlage (Titel mit Seite), wie Georgs vidierter Befund."""
    tp = (templates or {}).get("sonografie_schultergelenk")
    if not isinstance(tp, dict) or any(re.search(r"schulter", t["titel"], re.I) for t in teile):
        return
    k = [t for t in teile if re.fullmatch(r"sonographie", t["titel"].strip(), re.I)]
    if len(k) != 1:
        return
    t = k[0]
    ms = re.search(r"\b(links|linken|rechts|rechten)\b", text, re.I)
    sd = "" if not ms else " links" if ms.group(1).lower().startswith("l") else " rechts"
    titel = (tp.get("display_name") or "Sonographie des Schultergelenkes").strip() + sd
    body = [z.strip() for z in (tp.get("body") or "").split("\n")[1:] if z.strip()]
    if not body:
        return
    t["titel"] = titel
    t["zeilen"] = ["## " + titel, "", "## Befund"] + body + ["", "## Ergebnis", (tp.get("ergebnis") or "").strip()]


_SCHULTER_PATH = r"(?:tendinop|tendinos|tendinitis|tenosynov|tendovagin|ruptur|riss|kalzifi|kalk|verkalk|degenerat|luxation)"
_SCHULTER_SEHNE = re.compile(r"(supraspinatus|infraspinatus|subscapularis)", re.I)


def _schulter_normal(t, bef, rumpf):
    """n10 (Gutachter g6 kp RH45/RH71): Schulter-Sonographie – diktierte Sehnen-/Bursa-Befunde gegen die Normalsätze der
    Vorlage: Tendinopathie/Ruptur/Kalzifikation der Supra-/Infraspinatus-/Subscapularissehne nimmt diese Sehne aus „Die
    Subscapularissehne, Supraspinatussehne und die Infraspinatussehne intakt …“; Befund der langen Bizepssehne streicht
    „Regelrechte Darstellung des Caput longum …“; Bursitis subacromialis → „Ansonsten, soweit sonomorphologisch fassbar,
    regelrechte Darstellung des subacromialen Raums.“ und „Die Bursa … ohne Wandverdickung …“ fällt weg."""
    if not re.search(r"schulter", t.get("titel") or "", re.I):
        return False
    mn = re.match(r"\s*(?:unauffällige|regelrechte)\s+darstellung\s+der\s+(supraspinatus|infraspinatus|subscapularis)sehne\.?\s*$",
                  rumpf or "", re.I)
    if mn:      # n10 (Gutachter g7 kp RH45): „Unauffällige Darstellung der Infraspinatussehne.“ ersetzt den Rest-Satz
        r_ = rumpf.strip()  # „Die Infraspinatussehne intakt …“ (nur noch diese Sehne) statt zusätzlich am Ende zu stehen
        for zi in bef:
            z = t["zeilen"][zi]
            for a, e in br.saetze_mit_lage(z, ordinal=True):
                x = z[a:e].strip()
                if re.match(r"die\s+" + mn.group(1) + r"sehne\s+intakt\b", x, re.I) and r_ in t["zeilen"][bef[-1]] + z:
                    z2 = z[:a] + "\x00" + z[e:]
                    z2 = z2.replace(r_, "", 1)
                    t["zeilen"][zi] = re.sub(r"[ \t]{2,}", " ", z2.replace("\x00", r_)).strip()
                    for zj in bef:
                        if zj != zi and r_ in t["zeilen"][zj]:
                            t["zeilen"][zj] = re.sub(r"[ \t]{2,}", " ", t["zeilen"][zj].replace(r_, "", 1)).strip()
                    return True
        return False
    if re.match(r"(?:kein|keine|ohne|unauffällig|regelrecht)\w*\b", rumpf or "", re.I):
        return False
    path = [m for m in re.finditer(_SCHULTER_PATH, rumpf, re.I) if not _RELEVANT_NEG.search(rumpf[max(0, m.start() - 25):m.start()])]
    if not path and not re.search(r"bursitis|wandverdick", rumpf, re.I):
        return False
    sehnen = {m.group(1).lower() for m in _SCHULTER_SEHNE.finditer(rumpf)} if path else set()
    bizeps = bool(path) and bool(re.search(r"bizeps|biceps|caput\s+longum", rumpf, re.I))
    bursa = bool(re.search(r"bursitis|bursa\w*[^.]{0,60}(?:verdick|flüssigkeit|erguss)|wandverdick", rumpf, re.I))
    r_ = rumpf.strip()
    zeilen = {zi: [t["zeilen"][zi][a:e].strip() for a, e in br.saetze_mit_lage(t["zeilen"][zi], ordinal=True)]
              for zi in bef}
    stelle = next(((zi, j) for zi in bef for j, x in enumerate(zeilen[zi]) if x == r_ or r_ in x), None)
    mitnehmen = stelle is not None          # der diktierte Satz rückt an die Stelle des ersten geänderten Normalsatzes
    geaendert = set()
    for zi in bef:
        for j, x in enumerate(zeilen[zi]):
            if (zi, j) == stelle:
                continue
            ersatz = None
            if sehnen and re.match(r"die\s+subscapularissehne,", x, re.I):
                m = re.match(r"die\s+(.*?)\s+(intakt\b.*)$", x, re.I | re.S)
                if m:
                    teile_ = [s_ for s_ in re.split(r",\s*|\s+und\s+(?:die\s+)?", m.group(1)) if s_.strip()]
                    bleib = [s_ for s_ in teile_ if not any(w in s_.lower() for w in sehnen)]
                    if len(bleib) < len(teile_):
                        ersatz = "" if not bleib else ("Die " + (bleib[0] if len(bleib) == 1 else
                                                                  ", ".join(bleib[:-1]) + " und die " + bleib[-1])
                                                       + " " + m.group(2))
            elif bizeps and re.match(r"regelrechte\s+darstellung\s+des\s+caput\s+longum", x, re.I):
                ersatz = ""
            elif bursa and re.match(r"soweit\s+sonomorphologisch\s+fassbar\s+regelrechte\s+darstellung\s+des\s+"
                                    r"subacromialen", x, re.I):
                ersatz = "Ansonsten, soweit sonomorphologisch fassbar, regelrechte Darstellung des subacromialen Raums."
            elif bursa and re.match(r"die\s+bursa\s+subacromialis-subdeltoidea\s+ohne\s+wandverdickung", x, re.I):
                ersatz = ""
            if ersatz is None:
                continue
            if mitnehmen:
                mitnehmen = False
                ersatz = (ersatz + " " + r_) if ersatz.startswith("Die ") else (r_ + " " + ersatz)
                zeilen[stelle[0]][stelle[1]] = ""
                geaendert.add(stelle[0])
            zeilen[zi][j] = ersatz.strip()
            geaendert.add(zi)
    for zi in geaendert:
        t["zeilen"][zi] = " ".join(x for x in zeilen[zi] if x)
    return bool(geaendert)


_TEP_REGELN = [(re.compile(d, re.I), re.compile(n, re.I), a) for d, n, a in (
    (r"lockerung", r"^kein\s+nachweis\s+von\s+lockerungszeichen", ""),
    (r"lockerung", r"^regelrechte\s+knöcherne\s+integration", ""),
    (r"luxation|periprothetisch\w*\s+fraktur", r"^kein\s+anhaltspunkt\s+für\s+eine\s+periprothetische\s+fraktur", ""),
    (r"ossifikation|alttraumat|osteolys|fraktur|zyste|sklero", r"^knochenstrukturen\s+des\s+beckens\s+und\s+des\s+femurs,"
     r"\s+soweit\s+erfasst,\s+unauffällig", "positiv"),
)]


def _tep_vorlage(t, bef, rumpf):
    """n10 (Gutachter g6 kp RH80 03.12.): TEP-Vorlage („Kein Nachweis von Lockerungszeichen …“, „Kein Anhaltspunkt für eine
    periprothetische Fraktur oder Luxation.“, „Knochenstrukturen … unauffällig.“) neben diktierter eigener Aussage dazu
    („Kein sicherer Lockerungssaum, keine frische periprothetische Fraktur“, heterotope Ossifikationen) – der Vorlagensatz
    fällt weg (die diktierte Aussage gilt; „Knochenstrukturen …“ nur bei nicht verneintem Knochenbefund). → True, wenn
    geändert."""
    if not any(re.search(r"totalendoprothese|prothesenkomponenten", t["zeilen"][zi], re.I) for zi in bef):
        return False
    geaendert = False
    for rd, rn, art in _TEP_REGELN:
        m = rd.search(rumpf or "")
        if not m:
            continue
        # RH 23 (Ursula 18.12.): „Kein Nachweis einer periprothetischen Fraktur.“ ist verneint – das Fenster von 30 Zeichen
        # reichte über das lange Adjektiv nicht bis „Kein“, die Vorlage „Knochenstrukturen … unauffällig.“ fiel weg
        if art and (_RELEVANT_NEG.search(rumpf[max(0, m.start() - 30):m.start()])
                    or re.search(r"(?:\bkein\w*|\bohne)\b[^.;]{0,60}$", rumpf[:m.start()], re.I)):
            continue
        for zi in bef:
            z = t["zeilen"][zi]
            for a, e in br.saetze_mit_lage(z, ordinal=True):
                x = z[a:e].strip()
                mx = _MARKE.match(x)
                kern = x[mx.end():] if mx else x
                if not rn.search(kern):
                    continue
                neu = mx.group(0).strip() if mx else ""
                t["zeilen"][zi] = re.sub(r"[ \t]{2,}", " ", z[:a] + (" " + neu + " " if neu else " ") + z[e:]).strip()
                geaendert = True
                break
    return geaendert


# kaiscribe-ursula-1812-rh23-rh30-text-n1 (Ursula 18.12., RH 23): „Hüfte rechts Status post Hüfttotalendoprothese.“ stand am
# Ende des Befunds NEBEN dem Vorlagensatz „Hüftgelenk: Zustand nach Hüft-Totalendoprothese (Hüft-TEP).“ (doppelt, Regel
# normalsatz-endgueltig). Der diktierte Status ersetzt den Vorlagensatz an seiner Stelle (Marke „Hüftgelenk:“ bleibt wie
# n6/RH88 – die Vorlage ist Georgs). Nur bei nicht verneintem Status derselben Prothesenart.
_TEP_STATUS_D = re.compile(r"(?:status\s+post|zustand\s+nach|z\.\s?n\.|st\.\s?p\.)\s+(?:(?:einer|eines|einem)\s+)?"
                           r"(?:hüft|knie|schulter)?[\s-]*(?:total)?[\s-]*endoprothese|"
                           r"(?:status\s+post|zustand\s+nach|z\.\s?n\.|st\.\s?p\.)\s+(?:(?:hüft|knie|schulter)[\s-]*)?(?:tep|h-?tep|k-?tep)\b",
                           re.I)
_TEP_STATUS_N = re.compile(r"^zustand\s+nach\s+(?:hüft|knie|schulter)?[\s-]*(?:total)?[\s-]*endoprothese\b", re.I)


def _tep_status(t, bef, rumpf, diktiert=()):
    """RH 23: diktierter TEP-Status ersetzt den Vorlagen-Status-Satz (sonst doppelt). → True, wenn geändert."""
    if not _TEP_STATUS_D.search(rumpf or "") or re.match(r"(?:kein|keine|ohne)\b", rumpf or "", re.I):
        return False
    r = rumpf.strip()
    dikt = {x.strip() for x in diktiert or ()} | {r}
    for zi in bef:
        z = t["zeilen"][zi]
        for a, e in br.saetze_mit_lage(z, ordinal=True):
            x = z[a:e].strip()
            mx = _MARKE.match(x)
            kern = x[mx.end():] if mx else x
            if kern.strip() in dikt or not _TEP_STATUS_N.search(kern):
                continue
            # den diktierten Satz an seiner bisherigen Stelle (letztes Vorkommen, nie im Vorlagensatz selbst) entfernen
            wo = None
            for zj in reversed(bef):
                p = t["zeilen"][zj].rfind(r)
                if p >= 0 and not (zj == zi and a <= p < e):
                    wo = (zj, p)
                    break
            if wo is None:
                return False
            zj, p = wo
            zz = t["zeilen"][zj]
            t["zeilen"][zj] = re.sub(r"[ \t]{2,}", " ", zz[:p] + zz[p + len(r):]).strip()
            z = t["zeilen"][zi]                        # neu lesen (zj kann zi sein; der Vorlagensatz steht davor)
            a2 = z.find(x)
            if a2 < 0:
                return False
            # Ursula (RH 23 b): „Hüftgelenk:“ vor dem diktierten Satz ist doppelt zum Titel „Hüftgelenk rechts …“ → weg;
            # eine andere Marke (z. B. „Hüftgelenke:“ im Becken-Titel) bleibt
            marke = mx.group(0).strip().rstrip(":").lower() if mx else ""
            if marke and marke in [w.lower() for w in re.findall(r"[\wäöüß-]+", t.get("titel") or "")]:
                mx = None
            neu = (mx.group(0).strip() + " " if mx else "") + r
            t["zeilen"][zi] = re.sub(r"[ \t]{2,}", " ", z[:a2] + neu + z[a2 + len(x):]).strip()
            return True
    return False


_FORM_NORMAL = re.compile(r"^normale\s+form\s+der\s+am\s+[\wäöüß-]+\s+beteiligten\s+skelettabschnitte\.?$", re.I)


def _fraktur_form_weg(t, bef, rumpf):
    """n10 (Gutachter g6 kp RH123 09.12.): diktierte Fraktur ↔ „Normale Form der am Schultergelenk beteiligten
    Skelettabschnitte.“ – der Form-Normalsatz fällt weg. → True, wenn geändert."""
    m = re.search(r"fraktur", rumpf or "", re.I)
    if not m or _RELEVANT_NEG.search(rumpf[:m.start()]) or re.match(r"(?:kein|keine|ohne|z\.\s*n\.|zustand)", rumpf, re.I):
        return False
    for zi in bef:
        z = t["zeilen"][zi]
        for a, e in br.saetze_mit_lage(z, ordinal=True):
            if _FORM_NORMAL.match(z[a:e].strip()):
                t["zeilen"][zi] = re.sub(r"[ \t]{2,}", " ", z[:a] + " " + z[e:]).strip()
                return True
    return False


_PARAILIACAL_LK = re.compile(r"(?:lymph\w*|\blk)\b[^.;]{0,120}parailia[ck]\w*|parailia[ck]\w*\s+(?:\w+\s+){0,3}"
                             r"(?:lymph\w*|bis\s+\d)", re.I)


def _parailiacal_weg(t, bef, rumpf):
    """n10 (Gutachter g6 kp RH11): diktierte parailiacale Lymphknoten ↔ „Parailiacal beidseits keine Auffälligkeiten.“ – der
    Normalsatz fällt weg. → True, wenn geändert."""
    if not _PARAILIACAL_LK.search(rumpf or "") or re.match(r"(?:kein|keine|ohne)\b", rumpf, re.I):
        return False
    for zi in bef:
        z = t["zeilen"][zi]
        for a, e in br.saetze_mit_lage(z, ordinal=True):
            if re.match(r"parailia[ck]\w*\s+(?:beidseits\s+)?keine\s+auffälligkeiten", z[a:e].strip(), re.I):
                t["zeilen"][zi] = re.sub(r"[ \t]{2,}", " ", z[:a] + " " + z[e:]).strip()
                return True
    return False


_ZN_FRAGMENT = re.compile(r"((?:(?:rechts|links)\s*:\s*)?bei\s+(?:z\.\s*n\.|zustand\s+nach)\s+[^.,;:]{2,40}?)\.$", re.I)


_MASS_SATZGRENZE = re.compile(r"(?<=\b(?:mm|cm|ml))\.\s+(?=\d+(?:[,.]\d+)?\s*(?:x\s*\d+(?:[,.]\d+)?\s*)?(?:mm|cm|ml)\b)")


def _nb_saetze(text, alle_punkte):
    """Sätze des Diktats. n10 (Gutachter g6 kp RH40): „Links: Bei Z. n. Krossektomie. Leistenrezidiv …“ – das Bruchstück
    „Bei Z. n. Krossektomie.“ (vidierter Befund mit Punkt) ist kein eigener Satz/Ergebnispunkt, sondern gehört vor den
    nächsten Satz („Bei Z. n. Krossektomie Leistenrezidiv …“)."""
    out = [" ".join(text[a:e].split()) for a, e in br.saetze_mit_lage(text, ordinal=alle_punkte)]
    if not (alle_punkte and _NB_WEITER):
        return out
    # kaiscribe-rh76-n2 (Georg RH2 Nachtrag 7): „… mit maximal 11 mm. 3 mm messende parapelvine Nierenzyste rechts.“ – ein
    # Satz, der mit einer Maßzahl beginnt, ist nach „mm.“/„cm.“ ein neuer Satz (vorher ein Satz mit zwei Organen → ans Ende)
    out = [x.strip() for s in out for x in _MASS_SATZGRENZE.sub(".\x00", s).split("\x00") if x.strip()]
    neu = []
    for s in out:
        if neu and _ZN_FRAGMENT.fullmatch(neu[-1]) and s and not _NB_ORDINAL.match(s) \
                and not re.match(r"(?:rechts|links)\s*:", s, re.I):
            neu[-1] = _ZN_FRAGMENT.fullmatch(neu[-1]).group(1) + " " + s
            continue
        neu.append(s)
    return neu


_NB_RHO = re.compile(r"opportunistische\w*\s+knochen(?:dichte)?[\s-]*screening\b", re.I)
_NB_RHO_FOLGE = re.compile(r"^(?:eine\s+)?(?:weitere\w*\s+|weiterführende\s+)?abklärung\s+mittels\s+(?:dexa|dxa)"
                           r"(?:-messung)?\s+(?:wird\s+)?empfohlen\.?$", re.I)
_LK_ZWEI = re.compile(r"^(?P<kopf>.*?lymphknoten\w*)\s+(?P<a>cervical|zervikal|cervikal)\s+(?:oder|und|sowie)\s+"
                      r"(?P<b>inguinal|axillär|axillar)(?P<rest>(?![\wäöüß]).*)$", re.I)
_LK_REGION_TITEL = {"inguinal": "Sonographie der Inguinalregion", "axillär": "Sonographie der Axilla",
                    "axillar": "Sonographie der Axilla"}


def _lk_zwei_regionen(saetze, teile):
    """n11 (Gutachter g7 kp RH32 10.12.): CAS Halsweichteile + allgemeine Sonographie (z. B. „Sono Bewegungsapparat“ =
    Inguinal-Sono), diktiert „Keine pathologischen Lymphknoten cervical oder inguinal.“ – die inguinale Aussage stand nur
    bei den Halsweichteilen, die zweite Sonographie blieb Allgemeinvorlage. Jetzt: der Satz wird je Region geteilt
    („… cervical.“ → Halsweichteile, „… inguinal.“ → zweite Sonographie mit Titel „Sonographie der Inguinalregion“)."""
    hals = [j for j, t in enumerate(teile) if re.search(r"halsweichteil", t["titel"], re.I)]
    allg = [j for j, t in enumerate(teile) if re.fullmatch(r"sonographie", t["titel"].strip(), re.I)]
    if len(hals) != 1 or len(allg) != 1:
        return saetze
    out, ziel = [], None
    for s in saetze:
        m = _LK_ZWEI.match(s or "")
        if not m or ziel not in (None, m.group("b").lower()):
            out.append(s)
            continue
        ziel = m.group("b").lower()
        rest = m.group("rest").strip()
        rest = rest if rest else "."
        out += [f"{m.group('kopf')} {m.group('a')}{rest if rest.startswith(('.', '!', '?')) else ' ' + rest}",
                f"{m.group('kopf')} {m.group('b')}{rest if rest.startswith(('.', '!', '?')) else ' ' + rest}"]
    if ziel:
        t = teile[allg[0]]
        t["titel"] = _LK_REGION_TITEL[ziel]
        t["zeilen"][0] = "## " + t["titel"]
        t["lk_region"] = ziel
    return out


# ── kaiscribe-normalsatz-raus-allgemein-n1 (Georg 19.12.2026, stehende Regel: „Wenn eine Läsion beschrieben wird, kommt
# der Normalsatz raus. Das muss immer so sein. In jedem Befund.“ + Nachtrag „aus der Wortlautliste lernen“; Peter 19.12.:
# Kompakt mitverbessern) ─────────────────────────────────────────────────────────────────────────────────────────────
# Logik umgedreht: JEDER diktierte Satz, der keine Normal-/Verneinungsaussage ist, gilt als Befund seines Abschnitts. Nach
# dem Einsetzen aller Sätze (die bisherigen Tabellen/Kataloge laufen wie gehabt) räumt normalsatz_raus() auf:
#  1. Verneinte Aufzählung im Normalsatz („ohne Nachweis solider oder zystischer Läsionen“): genau das Glied, das ein
#     diktierter Befund bejaht (Zyste → „zystischer“), fällt weg; der Rest bleibt mit „Ansonsten …“. Alle Glieder bejaht →
#     die Verneinung fällt ganz weg.
#  2. Organ-Normalsatz über das Organ als Ganzes („Die Gallenblase normal weit, konkrementfrei.“) neben einem Befund
#     GENAU dieses Organs fällt weg (nicht betroffene Organe bleiben).
#  3. Datentabelle aus der Wortlaut-Jahresauswertung (nur_befund_regeln.json → normalsatz_widerspruch.regeln): Normalsatz
#     fehlt in ≥ 90 % der echten Befunde mit dieser Pathologie → fällt weg.
#  4. Sicherheitsnetz: bleibt danach ein möglicher Widerspruch (unsichere Tabellen-Paare „pruefen“, Organ-Normalsatz über
#     mehrere Organe), GENAU EINE „bitte prüfen“-Zeile in der Hinweisleiste. Nie Befundtext verschärfen/erfinden.
# Schalter: nur_befund_regeln.json → normalsatz_widerspruch.kuerzel (rg Nur Befund + kp Kompakt-Kette).
_NSW = {}


def normalsatz_raus_an(kuerzel):
    k = str(kuerzel or "").strip().lower()
    if not k:
        return False
    try:
        return k in [str(x).strip().lower() for x in (_nsw_daten().get("kuerzel") or [])]
    except Exception:              # noqa: BLE001 — ältere Fassung/ohne Regeldatei: wie bisher
        return False


def _nsw_daten():
    if not _NSW:
        try:
            import nur_befund as _nb   # noqa: PLC0415
            d = dict(_nb.regeln().get("normalsatz_widerspruch") or {})
        except Exception:          # noqa: BLE001
            d = {}
        regeln, pruefen = {}, {}
        for r in d.get("regeln") or []:
            regeln.setdefault(r["normal_sch"], set()).add(r["gruppe"])
        for r in d.get("pruefen") or []:
            pruefen.setdefault(r["normal_sch"], set()).add(r["gruppe"])
        muster = {g: [re.compile(m, re.I) for m in (v.get("muster") or [])] for g, v in (d.get("gruppen") or {}).items()}
        _NSW.update({"kuerzel": d.get("kuerzel") or [], "regeln": regeln, "pruefen": pruefen, "muster": muster,
                     "etiketten": d.get("etiketten") or {}})
    return _NSW


# Satz → Schablone wie tools/wortlaut/zerlegen.schablone (die Datentabelle ist in dieser Form gespeichert)
_SCH_SEITE = (r"(?:rechts|links|beidseits|beidseitig|bds\.?|re\.|li\.|rechtsseitig|linksseitig|dext(?:ra|er)?\.?|"
              r"sin(?:istra|ister)?\.?|beider(?:seits)?|rechte[nrms]?|linke[nrms]?|beide[nrms]?)")
_SCH_GRAD = (r"(?:gering(?:st)?(?:gradig)?(?:e[nrms]?)?|leicht(?:gradig)?(?:e[nrms]?)?|minimal(?:e[nrms]?)?|diskret(?:e[nrms]?)?|"
             r"beginnend(?:e[nrms]?)?|mäßig(?:gradig)?(?:e[nrms]?)?|mittel(?:gradig)?(?:e[nrms]?)?|mäßiggradig(?:e[nrms]?)?|"
             r"deutlich(?:e[nrms]?)?|hochgradig(?:e[nrms]?)?|ausgeprägt(?:e[nrms]?)?|fortgeschritten(?:e[nrms]?)?|"
             r"schwer(?:e[nrms]?)?|massiv(?:e[nrms]?)?|stark(?:e[nrms]?)?)")
_SCH_HOEHE = r"(?:\b(?:C|Th|TH|L|S|BWK|LWK|HWK|HW|BW|LW)\s?\d{1,2}(?:\s?[/-]\s?(?:C|Th|L|S)?\s?\d{1,2})?\b)"
_SCH_STRAHL = (r"(?:\b(?:Dig(?:itus)?\.?\s?|D\s?|MCP\s?|MTP\s?|PIP\s?|DIP\s?|Strahl\s?|Zehe\s?|Finger\s?|MT\s?|MC\s?)"
               r"(?:[IVX]{1,4}|\d)\b)")
_SCH_ZAHL = r"(?:\d+(?:[.,]\d+)?(?:\s?[-–x×]\s?\d+(?:[.,]\d+)?)*\s?(?:mm|cm|ml|°|%|grad\b|mmhg|cm/s|m/s)?)"


def schablone(s):
    import unicodedata  # noqa: PLC0415
    t = unicodedata.normalize("NFKC", s or "")
    t = re.sub(_SCH_HOEHE, " <Höhe> ", t)
    t = re.sub(_SCH_STRAHL, " <Strahl> ", t, flags=re.I)
    t = re.sub(r"⟦[^⟧]*⟧", " <X> ", t)
    t = re.sub(_SCH_ZAHL, " <Zahl> ", t, flags=re.I)
    t = re.sub(r"\b" + _SCH_SEITE + r"(?=\W|$)", " <Seite> ", t, flags=re.I)
    t = re.sub(r"\b" + _SCH_GRAD + r"\b", " <Grad> ", t, flags=re.I)
    t = t.lower()
    t = re.sub(r"[^\wäöüß<> ]+", " ", t)
    t = re.sub(r"(<seite>\s*)+", "<seite> ", t)
    return re.sub(r"\s+", " ", t).strip()


_NSR_NICHT_BEFUND = re.compile(r"^(?:kein\w*|ohne|nicht|im übrigen|ansonsten|sonst|übrig\w*|frei)\b", re.I)


def befund_satz(satz):
    """Regel 1: diktierter Satz = Befund, wenn er keine Normal-/Verneinungsaussage (und kein Technik-/CSA-Satz) ist."""
    s = " ".join((satz or "").split()).strip()
    if not s or _NSR_NICHT_BEFUND.match(s) or _MARKE.match(s) and _NSR_NICHT_BEFUND.match(_MARKE.sub("", s)):
        return False
    if re.search(r"(?<![\wäöüß])(?:kein\w*|ohne)(?![\wäöüß])", s, re.I):
        return ergebnisrelevant_nb(s)      # „Beidseits cervical kein Nachweis …“: nur mit bejahtem Stichwort ein Befund
    return ergebnisrelevant_nb_schwach(s)


def _bejaht(rx, satz):
    """rx kommt im Satz vor und ist dort nicht verneint („kein Hinweis auf Zysten“ bejaht nichts)."""
    for m in rx.finditer(satz or ""):
        if not _RELEVANT_NEG.search((satz or "")[:m.start()]) and \
                not re.search(r"(?<![\wäöüß])(?:kein\w*|ohne)(?![\wäöüß])[^.;]{0,40}$", (satz or "")[:m.start()], re.I):
            return True
    return False


def _gruppen_von(satz):
    d = _nsw_daten()
    g = set()
    e = d["etiketten"].get(schablone(satz))
    if e:
        g.add(e)
    for gr, rxs in d["muster"].items():
        if any(_bejaht(rx, satz) for rx in rxs):
            g.add(gr)
    return g


# Regel 2a: Glied einer verneinten Aufzählung ↔ Diktat, das es bejaht
_NSR_KONZEPT = [(re.compile(a, re.I), re.compile(b, re.I)) for a, b in (
    (r"zyst", r"zyst(?!ektom|oskop|itis)"),
    (r"solid|herd|raumforderung|tumor|(?<!lymph)knoten",
     r"fibroadenom|\bsolide|herdbefund\w*(?!\s+kein)|\bherd\b|(?<!lymph)knoten|raumforderung|karzinom|tumor|lipom|hamartom|"
     r"papillom|adenom|myom|hämangiom|metasta"),
    (r"architektur", r"architekturst"),
    (r"mikrokalk|verkalk", r"verkalk|mikrokalk|kalzifi|calcarea|kalkdepot|kalkeinlager"),
    (r"erguss|ergüsse|freie\w*\s+flüssigkeit", r"erguss|ergüsse|freie\s+flüssigkeit"),
    (r"lymphknoten", r"lymphknoten\w*\b[^.]{0,60}(?:vergrößert|(?<!in)suspekt|pathologisch|entrundet)|"
                     r"(?:vergrößert|(?<!in)suspekt|pathologisch|entrundet)\w*\s+(?:\w+\s+){0,3}lymphknoten|"
                     r"lymphadenopath|lymphom"),
    (r"konkrement|stein", r"konkrement|kongrement|lithiasis|\w*stein\b"),
    (r"harnstau|stauung", r"harnstau|hydroneph|nierenbecken\w*\s+(?:\w+\s+){0,2}(?:erweitert|dilat|ektas)"),
    (r"thromb", r"thromb"),
    (r"stenos", r"stenos"),
    (r"plaque", r"plaque"),
    (r"fraktur", r"fraktur"),
    (r"luxation", r"luxation"),
    (r"osteolys|lyse", r"osteolys|\blyse"),
)]
_NSR_NEG = re.compile(r"(?<![\wäöüß])(?:ohne|kein\w*)\s+(?:(?:sicheren?|sonstige[nr]?|weitere[nr]?)\s+)?"
                      r"(?:(?:nachweis|hinweis\w*|anhalt\w*)\s+(?:auf\s+|für\s+|von\s+)?(?:eine[nrs]?\s+)?)?", re.I)
_NSR_TRENN = re.compile(r"(,\s*|\s+oder\s+|\s+und\s+|\s+bzw\.?\s+|\s+sowie\s+)")
_NSR_ALLG = re.compile(r"(?<![\wäöüß])(?:regelrecht\w*|unauffällig\w*|normal\w*|altersentsprechend\w*)(?![\wäöüß])", re.I)


def _glied_bejaht(glied, befunde):
    for rg_, rd in _NSR_KONZEPT:
        if rg_.search(glied) and any(_bejaht(rd, b) for b in befunde):
            return True
    return False


def _negliste_kuerzen(x, befunde):
    """Regel 2a → neuer Satz (""= ganz weg) oder None (unverändert)."""
    if "(" in x or re.search(r"(?<![\wäöüß])(?:ansonsten|im übrigen|sonst|übrige[nrsm]?|restliche[nrsm]?|weitere[nrsm]?)"
                             r"(?![\wäöüß])", x, re.I):     # „der übrigen Halsweichteile“: andere Struktur
        return None
    m = _NSR_NEG.search(x)
    if not m:
        return None
    ende = len(x.rstrip().rstrip("."))
    ms = re.search(r"[;:]|,\s*(?=(?:kein\w*|ohne|die|der|das|mit|bei)\b)", x[m.end():ende], re.I)
    if ms:
        ende = m.end() + ms.start()
    klausel = x[m.end():ende]
    teile = _NSR_TRENN.split(klausel)
    glieder = teile[0::2]
    trenner = [""] + teile[1::2]
    k = 0
    while k < len(glieder) - 1:             # „intra- oder periartikulären Verkalkungen“: Ergänzungsstrich gehört zum nächsten
        if glieder[k].rstrip().endswith("-"):
            glieder[k:k + 2] = [glieder[k] + trenner[k + 1] + glieder[k + 1]]
            del trenner[k + 1]
            continue
        k += 1
    # „pathologisch vergrößerte oder suspekt konfigurierte Lymphknoten“: das Nomen am Ende gilt für beide Glieder
    voll = list(glieder)
    for k in range(len(voll) - 2, -1, -1):
        nm = re.search(r"\s([A-ZÄÖÜ][\wäöüß-]+)$", voll[k + 1].strip())
        if nm and re.fullmatch(r"(?:[a-zäöüß-]+\s+)*[a-zäöüß-]+(?:er|en|es|e)", voll[k].strip()):
            voll[k] = voll[k].strip() + " " + nm.group(1)
    weg = [_glied_bejaht(g, befunde) for g in voll]
    if not any(weg):
        return None
    # „solider oder zystischer Läsionen“: Nomen des weggefallenen letzten Glieds bleibt beim davor stehenden Adjektiv
    neu = []
    for k, (g, tr, w) in enumerate(zip(glieder, trenner, weg)):
        if w:
            nomen = re.search(r"\s([A-ZÄÖÜ][\wäöüß-]+(?:\s+[\wäöüß-]+)*)$", g.strip())
            if nomen and neu and re.fullmatch(r"(?:[a-zäöüß-]+\s+)?[a-zäöüß-]+(?:er|en|es|e)", neu[-1][1].strip()):
                neu[-1] = (neu[-1][0], neu[-1][1].rstrip() + " " + nomen.group(1))
            continue
        neu.append((tr if neu else "", g))
    vorn, hinten = x[:m.start()].rstrip(), x[ende:]
    if not neu:                             # alle Glieder bejaht → Verneinung ganz weg
        rest = (vorn.rstrip(" ,") + hinten).strip()
        if not rest or not re.search(r"[A-Za-zÄÖÜäöüß]{3,}\s+[A-Za-zÄÖÜäöüß]{3,}", _MARKE.sub("", rest)):
            return ""
        if not rest.endswith((".", "!", "?")):
            rest += "."
        neu_x = rest
    else:
        k_neu = "".join(tr + g for tr, g in neu).strip()
        kopf = x[m.start():m.end()]
        if re.search(r"nachweis\s*$", kopf, re.I) and re.match(r"[A-ZÄÖÜ]", k_neu):
            kopf = kopf.rstrip() + " von "
        neu_x = x[:m.start()] + kopf + k_neu + hinten
    # Rest bleibt ohne „Ansonsten“ (Georg RH25 19.12.2026, Soll RH25-MAMMA-*: Normalsatz nur gekürzt)
    return neu_x.strip()


_MED_FREMD = r"\bnicht|\bkein|\bohne\b|\bnormal|regelrecht|unauffällig|schlank|mittelständ|altersentsprech|herz|kardi|hilus|hil[iä]|lunge"
_MED_ENDE = r"(?!\w*\s+(?:\w+\s+){0,3}?(?:nicht|ausgeschlossen|rückgebildet|auszuschließen)\b)"


# Regel 2c: Normalsatz-THEMA ↔ Befund-Art (allgemein, alle Untersuchungsarten; aus dem Gutachter-Lauf 19.12. über 1.240
# Übungsfälle + Wortlaut-Liste). (Normalsatz-Muster, Befund-Muster): Normalsatz des Themas fällt weg, wenn ein diktierter
# Befund desselben Abschnitts die Befund-Art bejaht. Venen-Kompressionssätze bleiben (Georg-Regel tvt-ansonsten).
_NSR_THEMEN = [(re.compile(n, re.I), re.compile(b, re.I)) for n, b in (
    (r"weichteil(?!.*(?:röntgendicht|fremdkörper))",
     r"weichteil\w*\s*(?:schwellung|verdick|ödem|verkalk|emphysem)|schwellung|ödem(?!at)|hämatom|serom|abszess|imbibier|"
     r"phlegmon|lipom|ganglion|raumforderung|hernie|tophus|tophi|fremdkörper"),
    (r"verkalkung|kalkdepot", r"verkalk|kalzifi|calcarea|kalkdepot|kalkeinlager"),
    (r"zwischenwirbelr|bandscheibenf(?![^.]*gleichgerichtet)|spatien|intervertebral",   # kaiscribe-normalsaetze-weg-n1: „Bandscheibenfächer:
     #  Physiologische, gleichgerichtete Form bei beiden Beugeaufnahmen.“ beschreibt die Bewegung, nicht die Höhe
     r"osteochondros|höhenminder|bandscheibenfach\w*\s+(?:\w+\s+){0,2}(?:verschmäl|erniedrig|vermindert)|diskopath|"
     r"discopath|chondrose|vakuumphänomen"),
    (r"bewegungsdiagramm:?\s*normal|regelrechte\s+ausbiegung|normale\s+winkelverhältnisse|"
     r"regelrechte\s+stellung\s+in\s+maximaler",
     r"bewegungseinschränk|funktionseinschränk|eingeschränkt\w*\s+(?:\w+\s+){0,2}(?:beweg|funktion|ante|retro|inklin|reklin|"
     r"seitneig)|hypomobil|hypermobil|instabil|blockierung|gleitwirbel|olisthes"),
    (r"(?:kontur|randkontur|kortikal|corticalis|grund-\s*und\s+deckplatte|abschlussplatt)[^.]*(?:glatt|scharf|regelrecht)",
     r"spondylo|osteophyt|randzusch|randausz|sporn|erosi|usur|enthesio|fibroost|exostos|randwulst"),
    (r"ac-gelenk|akromioklavikul|akromio-?\s*bzw|sternoklavikul",
     r"ac-?\s*gelenk\w*\s*(?:arthros|hypertroph|sprengung|luxation|erweit)|acg-?\s*arthros|ac-arthros|"
     r"akromioklavikul\w*\s*arthros|arthros\w*\s+(?:des|im)\s+ac|cla?vi[ck]ula\w*\s*hochstand|klavikulahochstand"),
    (r"herz-?\s*gefäßschatten|herzschatten|herz\s+(?:normal|nicht|regelrecht)",
     r"herz\w*\s*(?:verbreiter|vergrößer|grenzwertig|konfigur)|kardiomegal|aorten\w*\s*(?:elong|sklero|ektas)|"
     r"elongiert\w*\s+aorta|blutumverteil|stauung|herzschatten\s+(?:\w+\s+){0,2}(?:verbreitert|grenzwertig)"),
    # kaiscribe-normalsaetze-weg-n1: „Zwerchfell in normaler Lage“ fällt nur bei einem Befund AM Zwerchfell (vorher zufällig über Knochenbefunde)
    (r"zwerchfell\w*\s+in\s+normaler\s+lage", r"zwerchfell\w*[-\s]*(?:\w+\s+){0,3}?(?:hochstand|tiefstand|hoch-?stehend|tief-?stehend|höher|tiefer|"
     r"abgeflacht|abflach|buckel|parese|lähmung|hernie|ruptur|adhäs|unscharf|verschatt|verkalk|ausziehung|zipfel)|"
     r"(?:höher|tiefer|hoch-?|tief-?)\s*stehend\w*\s+(?:\w+\s+)?(?:hemidiaphragma|zwerchfell)|phrenikusparese|relaxatio\w*\s+diaphrag"),
    # kaiscribe-mediastinum-1000 (#1000): „Das Mediastinum normweit.“ fällt bei Verbreiterung, Raumforderung oder Verlagerung des
    # Mediastinums; nicht bei „nicht verbreitert“, „normal breit“ oder wenn nur Herz/Hilus daneben verbreitert ist
    (r"mediastinum:?\s+(?:ist\s+)?(?:normweit|normal\s+(?:weit|breit))",
     r"mediastin(?:(?!" + _MED_FREMD + r")[^.;:,])*(?:verbreiter|erweiter|\bbreit|raumford|verlager|verschieb|verschob|shift)" + _MED_ENDE + r"|"
     r"(?:verbreiter|erweiter|\bbreite|raumford|verlager|verschieb|verschob)(?:(?!" + _MED_FREMD + r"|\bmit\b)[^.;:,])*mediastin" + _MED_ENDE),
    (r"deckung\s+der\s+hüftk|deckung\s+des\s+hüftk|pfannendäch|pfannendach",
     r"überdach|dysplas|pfannendach\w*\s+(?:steil|flach)|\btep\b|prothes|coxa\s+(?:valga|vara|profunda)|pincer|protrusio"),
    (r"ccd-?\s*winkel", r"coxa\s+(?:valga|vara)|ccd-?\s*winkel\w*\s+(?:\w+\s+){0,2}(?:vergrößert|vermindert|erhöht|erniedrigt)"),
    (r"lymphknoten", r"lymphknoten\w*\b[^.]{0,60}(?:vergrößert|(?<!in)suspekt|pathologisch|entrundet)|"
                    r"(?:vergrößert|(?<!in)suspekt|pathologisch|entrundet)\w*\s+(?:\w+\s+){0,3}lymphknoten|"
                    r"lymphadenopath|lymphom"),
    (r"muskulatur|faszie", r"diastase|hernie|muskel\w*\s*(?:atrophie|riss|ödem|hämatom|verfett)|atrophie|denervation|"
                           r"faszi\w*\s*(?:lücke|defekt|riss)|fasziitis"),
    (r"^sonomorphologisch\s+unauffällige\s+verhältnisse|^unauffällige\s+darstellung\s+der\s+untersuchten\s+region", r"."),
    (r"normale\s+form\s+und\s+stellung\s+der\s+dargestellten|nach\s+form,\s+anzahl\s+und\s+stellung|"
     r"regelrechte\s+form\s+und\s+stellung|anatomisch\s+regelrechte\s+form\s+und\s+stellung",
     r"luxation|fehlstell|hochstand|tiefstand|skolio|hallux|valgus|varus|hohlfu|plattfu|senkfu|knickfu|spreizfu|"
     r"längsgewölbe|deformit|disloz|dislok|verschob|subluxation|achsabweich|abkippung"),
    (r"parailia", r"iliaca|iliakal|parailia"),
    (r"patellarückfläche|femoropatellar|retropatellar|patella\s+(?:regelrecht|unauffällig)",
     r"femoropatellar\w*\s*arthros|retropatellar\w*\s*arthros|patella\w*\s*(?:arthros|sporn|osteophyt|dysplas|lateralis|"
     r"tilt|hochstand|tiefstand)|chondropathia\s+patellae|patella\s+(?:alta|baja)|lateralisation\s+der\s+patella"),
)]
_NSR_THEMA_NICHT = re.compile(r"komprimierbar|thrombos|(?<![\wäöüß])(?:ansonsten|im übrigen|sonst|übrige[nrsm]?|"
                              r"restliche[nrsm]?)(?![\wäöüß])", re.I)
_NSR_MARKE_KEIN = re.compile(r"^\s*([A-ZÄÖÜ][\wäöüß-]{3,30}):\s*(?:kein|keine|keiner|keines|nein|normal|regelrecht|"
                             r"unauffällig)\s*\.?\s*$", re.I)


# kaiscribe-normalsaetze-weg-n1 (#985): eine Listhese allein sagt nichts über die Bewegung – „Regelrechte Ausbiegung …“ und
# „Bewegungsdiagramm: Normal.“ widersprechen ihr nur, wenn sie IN der Funktionsaufnahme gemessen ist oder dort zunimmt (so
# auch in den Originalen: Versatz bzw. Anterolisthese ohne Aggravation neben „Bewegungsdiagramm normal“)
_NSR_BEWEGUNG_N = re.compile(r"^\s*(?:LWS:\s*)?Regelrechte\s+Ausbiegung|Bewegungsdiagramm:?\s*normal\s*\.?\s*$", re.I)
_NSR_GLEITEN = re.compile(r"\w*(?:gleitwirbel|olisthes)\w*", re.I)
_NSR_IN_BEWEGUNG = re.compile(r"flexion|klination|aggrav|\bzunahme|zunehmend|verstärk|dynamisch|beugeaufnahm", re.I)
_NSR_KEINE_ZUNAHME = re.compile(r"(?:\bkein\w*|\bohne|\bnicht)\s+(?:\w+\s+){0,3}?(?:aggrav|zunahme|zunehm|verstärk|änderung|dynami)|"
                                r"\b(?:unverändert|konstant|gleichbleibend|stabil)\w*", re.I)


def _listhese_ohne_bewegung(x, b):
    """Normalsatz x zur Beweglichkeit neben einer Listhese b, die nicht in der Bewegung zunimmt → kein Widerspruch."""
    return bool(_NSR_BEWEGUNG_N.search(x) and _NSR_GLEITEN.search(b)
                and (not _NSR_IN_BEWEGUNG.search(b) or _NSR_KEINE_ZUNAHME.search(b)))


def _thema_weg(x, befunde):
    """Regel 2c → True, wenn der Normalsatz x einem Befund im Abschnitt thematisch widerspricht."""
    if _NSR_THEMA_NICHT.search(x):
        return False
    m = _NSR_MARKE_KEIN.match(x)            # „Beckenschiefstand: Keiner.“ ↔ „Geringer Beckenschiefstand …“
    if m:
        w = re.escape(m.group(1).lower()[:max(5, len(m.group(1)) - 2)])
        if any(_bejaht(re.compile(w, re.I), b) for b in befunde):
            return True
    # nur POSITIVE Normalaussagen („regelrecht“, „glatt und scharf“, „normal weit“); eine Verneinung („Keine Luxation im
    # AC-Gelenk.“) widerspricht einem anderen Befund derselben Struktur nicht (verneinte Aufzählungen: Regel 2a)
    if re.match(r"\s*(?:[A-ZÄÖÜ][\wäöüß-]{1,30}:\s*)?(?:kein\w*|ohne)\b", x, re.I) or not (
            _NSR_ALLG.search(x) or re.search(r"ordnungsgemäß|glatt|scharf|physiologisch|guter\s+deckung|im\s+normbereich|"
                                             r"intakt|symmetrisch|normweit|normal\s+weit", x, re.I)):
        return False
    if ergebnisrelevant(_normal_pruef(re.sub(r"(?<![\wäöüß])(?:kein\w*|ohne)\s+[^.,;]*", "", x, flags=re.I))):
        return False                        # Satz enthält selbst eine (bejahte) Pathologie – nicht anfassen
    xs = br.wid_seite(x)
    for rn, rb in _NSR_THEMEN:
        if not rn.search(_MARKE.sub("", x).strip() if rn.pattern.startswith("^") else x):
            continue
        for b in befunde:
            if _listhese_ohne_bewegung(x, b) and not _bejaht(rb, _NSR_GLEITEN.sub("", b)):
                continue
            if rb.pattern == "." or _bejaht(rb, b):
                sb = br.wid_seite(b)
                if xs and sb and xs != sb:
                    continue                # Normalsatz nennt ausdrücklich die andere Seite
                return True
    return False


_NSR_ORGAN_GANZ = re.compile(r"von\s+normaler\s+form|normal\s+(?:groß|weit|breit)|normgroß|sonomorphologisch\s+unauffällig|"
                             r"o\.\s?b\.|unauffällig\w*\s*(?:dargestellt|darstellbar|zur\s+darstellung)?\.?\s*$|"
                             r"regelrecht\w*\s*(?:dargestellt|darstellbar)?\.?\s*$|keine\s+auffälligkeiten|konkrementfrei", re.I)


def _organ_ganz_normal(x):
    """Regel 2b: Normalsatz über ein Organ als Ganzes (nicht nur ein Teilaspekt wie „Reflexband“, „nicht erweitert“)."""
    s = _MARKE.sub("", x or "").strip()
    return bool(_NSR_ORGAN_GANZ.search(s)) and not re.search(r"reflexband|isthmus|nicht\s+(?:ausgeweitet|erweitert)|"
                                                              r"(?<![\wäöüß])(?:ansonsten|im übrigen|sonst)(?![\wäöüß])", s, re.I) \
        and not ergebnisrelevant(_normal_pruef(s))


def _nsr_satz(xs, befunde, gruppen, organe_b):
    """Ein Normalsatz xs gegen die Befunde seines Abschnitts (Regeln 3, 2a, 2c, 2b) → (neu | None, Prüf-Paar | None).
    neu: "" = weg, Text = gekürzt, None = bleibt."""
    d = _nsw_daten()
    neu, pruef = None, None
    sch = schablone(_MARKE.sub("", xs))
    if gruppen & d["regeln"].get(sch, set()):
        neu = ""                                    # Regel 3 (Datentabelle)
    if neu is None:
        neu = _negliste_kuerzen(xs, befunde)        # Regel 2a
    if neu is None and _thema_weg(xs, befunde):
        neu = ""                                    # Regel 2c
    if neu is None:
        og = _organe(xs)
        if og and _organ_ganz_normal(xs):
            # Georg RH2 18.12. (Übungs-Korrektur) + Wortlaut-Jahresdaten: kleine (parapelvine) Nierenzyste lässt
            # „Beide Nieren von normaler Form, Größe und Struktur.“ stehen (Zyste kommt dazu, kein Widerspruch)
            treffer = [b for b, ob in organe_b if ob & og
                       and not (og == {"nieren"} and re.search(r"zyst", b, re.I))]
            if treffer and len(og) == 1:
                neu = ""                            # Regel 2b
            elif treffer:
                pruef = (xs, treffer[0])
    if neu is None and pruef is None:
        g_ = gruppen & d["pruefen"].get(sch, set())
        if g_:
            b_ = next((b for b in befunde if _gruppen_von(b) & g_), befunde[0])
            pruef = (xs, b_)
    return neu, pruef


def normalsatz_raus(teile, diktiert_saetze):
    """Nach dem Einsetzen: widersprechende Normalsätze je Abschnitt raus/kürzen (Regeln 2a, 2b, 3) → Hinweis-Zeile(n)
    für das Sicherheitsnetz (höchstens eine)."""
    d = _nsw_daten()
    dikt = {x.strip() for x in diktiert_saetze}
    pruef = []
    for t in teile:
        bef, _erg = _rest_abschnitt(t)
        if not bef:
            continue
        text = " ".join(t["zeilen"][zi] for zi in bef)
        befunde = [x for x in diktiert_saetze if x.strip() in text and befund_satz(x)]
        if not befunde:
            continue
        gruppen = set().union(*[_gruppen_von(b) for b in befunde])
        organe_b = [(b, _organe(b)) for b in befunde]
        leer = []
        for zi in bef:
            z = t["zeilen"][zi]
            stuecke, pos = [], 0
            for a, e in _organ_lage(z):
                x = z[a:e]
                xs = x.strip()
                if not xs or xs in dikt or any(xs in b or b.strip() in xs for b in befunde):
                    continue
                neu, p_ = _nsr_satz(xs, befunde, gruppen, organe_b)
                if p_:
                    pruef.append(p_)
                if neu is None:
                    continue
                stuecke.append(z[pos:a])
                mk = re.match(r"^\s*[A-ZÄÖÜ][\wäöüß-]{1,30}:\s+", xs)
                if neu:
                    stuecke.append(neu)
                elif mk:
                    stuecke.append(mk.group(0))     # „LWS:“-Marke bleibt für die folgenden Sätze der Zeile
                pos = e
            if pos:
                stuecke.append(z[pos:])
                nz = re.sub(r"[ \t]{2,}", " ", "".join(stuecke)).strip()
                if _MARKE.fullmatch(nz + " ") or re.fullmatch(r"[\wäöüß -]+:", nz):
                    nz = ""
                t["zeilen"][zi] = nz
                if not nz:
                    leer.append(zi)
        for zi in sorted(set(leer), reverse=True):     # geleerte Zeile ganz weg (keine Leerzeile im Befund)
            del t["zeilen"][zi]
    if not pruef:
        return []
    x, b = pruef[0]
    x = x if len(x) <= 70 else x[:67].rstrip() + "…"
    b = b if len(b) <= 50 else b[:47].rstrip() + "…"
    return [f"Normalsatz „{x}“ neben „{b}“ – bitte prüfen"]


def normalsatz_raus_text(text, saetze):
    """Mammo/Mamma-Sono (§14 voruntersuchung.mammo_live): nur die Normalsatz-Widerspruchsregel (keine Wortlaut-Übernahme,
    Regel „Wortlaut-Auto nie Mammo/DEXA“) auf einen fertigen Abschnitt → (text, hinweise)."""
    teile = _abschnitte(text)
    s_ = [x if x.rstrip().endswith((".", "!", "?")) else x.rstrip() + "." for x in saetze or []]
    h = normalsatz_raus(teile, s_)
    return "\n\n\n".join("\n".join(t["zeilen"]) for t in teile), h


# ── kaiscribe-normalsatz-endgueltig-n1 (Georg 20.12.2026 09:54: „Die Normalsatzprüfung muss immer greifen. Bei jedem
# Befund. Fixiere das endgültig!“) ─────────────────────────────────────────────────────────────────────────────────────
# EIN Schlussschritt „Normalsatz-Abgleich“ auf den FERTIGEN Befundtext, gleich welcher Herkunft (Diktat, Kombi, Senf,
# Vorbefund, Nachdiktat, Live, Kompakt-Vorschlag, klassischer Weg). Alle Ausgänge rufen normalsatz_abgleich() (Liste
# AUSGAENGE, Test tests/offline/test_normalsatz_endgueltig.py scheitert, wenn ein Ausgang sie nicht ruft).
#  1. Befund je Abschnitt = jeder Satz im Befundteil, der keine Normal-/Verneinungsaussage ist, UND jeder Ergebnis-Punkt
#     („eine Diagnose im Ergebnis zählt immer auch für den Befund“). Befunde anderer Abschnitte (Kombi Becken + Hüfte) zählen
#     nur mit genau bestimmter Struktur (Coxarthrose → „Hüftgelenke: …“ im Becken-Abschnitt).
#  2. Je Normalsatz: die Regeln von normalsatz_raus (Wortlautliste, verneinte Aufzählung, Thema, Organ) + der Struktur-
#     Katalog des Widerspruchs-Wächters (vorlagen_vorrang.json „widersprueche“: Kategorie ↔ Normalsatz-Merkmal ↔ Struktur
#     ↔ Seite). Widerspruch → Satz raus; Marke über mehrere Strukturen („Iliosakralgelenke und Symphysenspalt:“) bzw. beide
#     Seiten („Hüftgelenke:“ bei Coxarthrose links) → auf den nicht betroffenen Teil/die nicht betroffene Seite gekürzt.
#  3. Was nicht sicher aufzulösen ist → GENAU EINE Prüfzeile (Hinweisleiste = Schreibraum/Vidierung, nie im Diktat).
# Mammographie-Abschnitte bleiben unberührt (eigene Regeln §14), Mamma-Sono wird abgeglichen. Nie Text verschärfen/erfinden.
AUSGAENGE = (
    ("nur_befund", "_rendern_kern"),     # (_rendern = Hülle mit Kürzel-Merker, rh9-n2) Nur Befund rg (EXE nb_sitzung + Übung), Kompakt-Kette kp, Kombi, Senf, Vorbefund,
    #                                      Nachdiktat/Nachbefund, Live-Einarbeitung, Mammo-Kombi (Sono-Teil)
    ("kompakt", "vorschlag"),            # Kompakt-Vorschlag beim Öffnen (Senf/IB Lab/Vorbefund)
    ("normalgeruest", "geruest"),        # Gerüst beim Öffnen (IB Lab/Vorbefund), EXE + Übung
    ("normalgeruest", "live_stand"),     # Live-Anzeige rechts (klassischer Weg)
    ("normalgeruest", "abschluss"),      # Gerüst-Modus nach dem Diktat (klassischer Weg)
    ("pipeline", "befund_aus_diktat"),   # klassischer Weg (KI)
    ("pipeline", "befund_umbauen"),      # Restructure (klassischer Weg)
)
_NSA_MAMMO = re.compile(r"mammogra|tomosynth", re.I)
_NSA_ERG_NUM = re.compile(r"^\s*\d+\.\s+")
# Übersichts-Abschnitte bilden Strukturen anderer Abschnitte mit ab (Kombi Becken + Hüfte, Ganzbein + Knie)
_NSA_TITEL_ENTHAELT = [(re.compile(r"becken", re.I), {"huefte", "isg", "symphyse", "sakrum"}),
                       (re.compile(r"ganzbein|untere\s+extremit|beinachse", re.I), {"huefte", "knie", "osg"})]
_NSA_KONTUR = re.compile(r"kontur|kortikal|corticalis|randkontur", re.I)
_NSA_ARTHROSE = re.compile(r"arthros|gelenks?spalt|kellgren|subchondral", re.I)
_NSA_KOPF = re.compile(r"^(\s*)([A-ZÄÖÜ][^:.\n]{1,60}?):(\s+)")


_NSA_VORLAGE = {}


def _nsa_vorlagen_saetze():
    """Alle Normalsätze der Vorlagen (templates.json neben dem Code, eine Ebene höher oder im EXE-Bündel), normalisiert –
    ein Vorlagen-Satz ist nie ein Befund (z. B. „…, ohne Hinweis auf Muskelfaserrisse, Hämatome …“)."""
    if "m" not in _NSA_VORLAGE:
        import json as _js   # noqa: PLC0415
        import os as _os     # noqa: PLC0415
        import sys as _sys   # noqa: PLC0415
        menge = set()
        hier = _os.path.dirname(_os.path.abspath(__file__))
        for d in (hier, _os.path.dirname(hier), getattr(_sys, "_MEIPASS", "")):
            p = _os.path.join(d, "templates.json") if d else ""
            if p and _os.path.isfile(p):
                try:
                    with open(p, encoding="utf-8") as f:
                        tp = _js.load(f)
                except Exception:      # noqa: BLE001
                    continue
                for t in (tp.values() if isinstance(tp, dict) else []):
                    if not isinstance(t, dict):
                        continue
                    for q in (t.get("body") or "", t.get("ergebnis") or ""):
                        for z in q.split("\n"):
                            for a, e in br.saetze_mit_lage(z):
                                x = z[a:e].strip()
                                menge.add(br.vorlage_normalisieren(x))
                                if _MARKE.match(x):
                                    menge.add(br.vorlage_normalisieren(_MARKE.sub("", x)))
                break
        _NSA_VORLAGE["m"] = menge
    return _NSA_VORLAGE["m"]


def _nsa_befund(x):
    """Pathologie-Satz im fertigen Text: kein Vorlagen-Normalsatz und keine Normal-/Verneinungsaussage."""
    x = (x or "").strip()
    rumpf = _MARKE.sub("", x) if _MARKE.match(x) else x
    m = _nsa_vorlagen_saetze()
    if br.vorlage_normalisieren(x) in m or br.vorlage_normalisieren(rumpf) in m:
        return False
    return befund_satz(rumpf)


def _nsa_teil_saetze(t, bef, erg):
    """→ (befund-sätze [str], ergebnis-punkte [str]) eines Abschnitts (Pathologie, ohne Normal-/Verneinungsaussagen)."""
    bs, ep = [], []
    for zi in bef:
        z = t["zeilen"][zi]
        if z.strip().startswith("⚠"):
            continue
        for a, e in _organ_lage(z):
            x = z[a:e].strip()
            if x and _nsa_befund(x):
                bs.append(x)
    for zi in erg:
        z = _NSA_ERG_NUM.sub("", t["zeilen"][zi]).strip()
        if not z or z.startswith("⚠") or re.match(r"(?:anmerkung|notiz|empfehlung|vergleich)\b", z, re.I):
            continue
        for a, e in br.saetze_mit_lage(z, ordinal=True):
            x = z[a:e].strip()
            if x and _nsa_befund(x):
                ep.append(x)
    return bs, ep


# Katalog-Paare Kategorie → Normalsatz-Merkmal, die im Schlussschritt einen Normalsatz streichen (harte Widersprüche an
# Gelenk/Struktur; Wortlaut-Jahresauswertung + Georgs 24 Paare: Arthrose ↔ Gelenkspalt/Gelenkflächen/Gelenkränder).
# Form/Struktur/Achse/Ansätze bleiben (Georg-Soll: „Mineralgehalt … regelrecht“ und „Kortikalis glatt“ neben Arthrose),
# ebenso „Gelenkflächen … kongruent“ allein (Georgs RH72-Soll: neben medialer Gonarthrose); „Gelenkspalt normal weit“ fällt.
_NSA_PAARE = {
    "arthrose": ["gelenkspalt", "knorpel", "subchondral", "gelenk_unauffaellig", "osteophyten"],
    "osteophyt": ["osteophyten", "gelenk_unauffaellig"],
    "spondylarthrose": ["facetten"], "unkovertebralarthrose": ["unkovertebral"], "osteochondrose": ["bandscheiben"],
    "chondrokalzinose": ["verkalkung", "gelenk_unauffaellig"], "verkalkung": ["verkalkung"],
    "gelenkstufe": ["gelenkflaechen"], "fraktur": ["kontur"], "erosion": ["kontur"],
    "fehlstellung": ["stellung", "luxation_verneint"], "osteopenie": ["mineral"], "erguss": ["erguss_verneint"],
}
_NSA_DATEN = {}


def _nsa_daten():
    """Katalog (vorlagen_vorrang.json „widersprueche“) nur mit den Paaren _NSA_PAARE (fest je Lauf, für den Cache)."""
    if not _NSA_DATEN:
        d = dict(br._wid()["d"])
        d["kategorien"] = [dict(k, merkmale=[m for m in k.get("merkmale") or [] if m in _NSA_PAARE.get(k["id"], [])])
                           for k in d.get("kategorien") or []]
        _NSA_DATEN["w"] = {"widersprueche": d}
    return _NSA_DATEN["w"]


def _nsa_wid(texte):
    """Struktur-Katalog: Befunde (mit Gruppen/Seite) aus Pathologie-Sätzen."""
    out = []
    for x in texte:
        for b in br.widerspruch_befunde(x, _nsa_daten()):
            if b not in out:
                out.append(b)
    return out


# Organ quer über Abschnitte (Thorax + knöcherner Hemithorax/Rippen): Lungen-Befund irgendwo im Auftrag → Lunge aus dem
# Normalsatz (Aufzählung gekürzt: „Anteile von Lunge, Herz und Mediastinum“ → „Anteile von Herz und Mediastinum“)
_NSA_LUNGE_B = re.compile(r"pneumothora|pleura visceralis|hämatothora|haematothora|infiltrat|pneumoni|atelektas|lungenrundherd|"
                          r"lungen\w*\s*(?:herd|metasta|fibros)|lungenemphysem|emphysem", re.I)
_NSA_LUNGE_N = re.compile(r"(?<![\wäöüß])lunge(?:nfelder|n)?(?![\wäöüß])", re.I)


def _nsa_aufzaehlung_ohne(xs, rx):
    """Glied rx aus einer Aufzählung „A, B und C“ streichen → neuer Satz, "" (kein Rest) oder None (keine Aufzählung)."""
    m = rx.search(xs)
    if not m:
        return None
    a, e = m.start(), m.end()
    nach, vor = xs[e:], xs[:a]
    if re.match(r",\s+", nach):
        return xs[:a] + xs[e + len(re.match(r",\s+", nach).group(0)):]
    if re.match(r"\s+(?:und|sowie)\s+", nach):
        neu = xs[:a] + xs[e + len(re.match(r"\s+(?:und|sowie)\s+", nach).group(0)):]
        return neu
    mv = re.search(r"(,\s+|\s+(?:und|sowie)\s+)$", vor)
    if mv:
        rest = vor[:mv.start()]
        if mv.group(1).strip() in ("und", "sowie"):
            k = rest.rfind(", ")
            if k >= 0:
                rest = rest[:k] + " und " + rest[k + 2:]
        return rest + xs[e:]
    return None


def _nsa_quer(xs, alle_befunde):
    """Lungen-Befund irgendwo im Auftrag ↔ Lungen-Normalsatz → neuer Satz / "" / None."""
    if not _NSA_LUNGE_N.search(xs) or not any(_bejaht(_NSA_LUNGE_B, b) for b in alle_befunde):
        return None
    if not (_NSR_ALLG.search(xs) or re.search(r"unauffällig|frei\b|regelrecht", xs, re.I)) or _NSR_THEMA_NICHT.search(xs):
        return None
    m = _NSA_LUNGE_N.search(xs)
    if len(xs[:m.start()].split()) <= 3:
        return ""                      # „Die Lungenfelder und Gefäßzeichnung …“: Lunge ist Satzsubjekt → Satz raus (wie RH9)
    neu = _nsa_aufzaehlung_ohne(xs, _NSA_LUNGE_N)
    return "" if neu is None else neu


def _nsa_kopf_kuerzen(xs, befunde_w):
    """Marke über mehrere Strukturen/beide Seiten → gekürzte Marke (neuer Satz) oder None (ganz weg)."""
    m = _NSA_KOPF.match(xs)
    if not m:
        return None
    c = br._wid()
    kopf = m.group(2)
    teile = [p.strip() for p in re.split(r"\s+und\s+|\s*,\s*|\s+sowie\s+", kopf) if p.strip()]
    rest = xs[m.end():]
    def _andere_seite(p, bw):
        """Teil p (ohne Seite) ist nur auf EINER Seite betroffen → „<p> <andere Seite>“, sonst None."""
        if br.wid_seite(p) or not bw:
            return None
        seiten = {b.get("seite") or "" for b in bw}
        if len(seiten) != 1 or "" in seiten:
            return None
        andere = "links" if seiten == {"rechts"} else "rechts"
        return re.sub(r"gelenke$", "gelenk", p.strip()) + " " + andere

    if not (br._wid_gruppen(kopf.lower(), c) - br._WID_GENERISCH):
        return None                    # „Gelenke:“/„Weichteile:“ – keine bestimmte Struktur: ganzer Satz
    frei, gekuerzt = [], False
    for p in teile:
        g = br._wid_gruppen(p.lower(), c)
        if not g and len(teile) >= 2:
            gekuerzt = True
            continue
        bw = [b for b in befunde_w if br._wid_betrifft(g, b)
              and not (b.get("seite") and br.wid_seite(p) not in ("", b["seite"]))]
        if not bw:
            frei.append(p)
            continue
        gekuerzt = True
        a_ = _andere_seite(p, bw)
        if a_:
            frei.append(a_)
    if not frei or not gekuerzt:
        return None
    k = " und ".join(frei)
    k = k[:1].upper() + k[1:]
    if re.search(r"\b(?:rechts|links)$", k) and len(frei) == 1:
        rest = re.sub(r"\bGelenkspalten\b", "Gelenkspalt", rest)
    return f"{m.group(1)}{k}:{m.group(3)}{rest}"


def normalsatz_abgleich(text, kuerzel=None, geschuetzt=(), immer=False, entschieden=()):
    """Schlussschritt (siehe oben) → (text, hinweise). Ohne Widerspruch bleibt der Text Zeichen für Zeichen gleich.
    geschuetzt: diktierte Sätze (bleiben immer stehen; Widerspruch dort → Prüfzeile).
    entschieden: Normalsätze, die der Arzt für diese Diagnose ausdrücklich behält (wortlaut_regeln) – ein harter Widerspruch
    nimmt sie trotzdem heraus, nur die „bitte prüfen“-Zeile dazu entfällt.
    Danach Regel rh9-einheit-mm (einheit_mm_an): mm und cm gemischt → alles mm (br.einheiten_angleichen)."""
    if not (text or "").strip():
        return text, []
    h = []
    if immer or normalsatz_raus_an(kuerzel):
        try:
            text, h = _normalsatz_abgleich(text, geschuetzt, entschieden)
        except Exception:          # noqa: BLE001 — der Abgleich darf den Befund nie verlieren
            h = []
    return _einheit_mm(text, kuerzel, h)


def einheit_mm_an(kuerzel):
    """Schalter nur_befund_regeln.json → einheit_mm.kuerzel (Regel rh9-einheit-mm, rg + kp)."""
    k = str(kuerzel or "").strip().lower()
    if not k:
        return False
    try:
        import nur_befund as _nb   # noqa: PLC0415
        return k in [str(x).strip().lower() for x in ((_nb.regeln().get("einheit_mm") or {}).get("kuerzel") or [])]
    except Exception:              # noqa: BLE001 — ältere Fassung/ohne Regeldatei: wie bisher
        return False


def wortlaut_an(kuerzel):
    """Schalter nur_befund_regeln.json → wortlaut_antippen.kuerzel (kaiscribe-wortlaut-antippen-n1: rg; kp entscheidet Peter)."""
    k = str(kuerzel or "").strip().lower()
    if not k:
        return False
    try:
        import nur_befund as _nb   # noqa: PLC0415
        return k in [str(x).strip().lower() for x in ((_nb.regeln().get("wortlaut_antippen") or {}).get("kuerzel") or [])]
    except Exception:              # noqa: BLE001 — ältere Fassung/ohne Regeldatei: wie bisher
        return False


_VN_AUSSAGE = re.compile(r"(?<![\wäöüß])(?:normal\w*|regelrecht\w*|regulär\w*|unauffällig\w*|ordnungsgemäß\w*|harmonisch\w*|glatt\w*|"
                         r"intakt\w*|gut\w*|frei\w*|kein\w*|ohne|nicht|altersentsprechend\w*|konkrementfrei\w*)(?![\wäöüß])", re.I)
_VN_NIE = re.compile(r"prothes|\btep\b|zustand\s+nach|status\s+post|punktion|applikation|injektion", re.I)
_VN_ACHSE = re.compile(r"^(?:harmonische?|normale|regelrechte|physiologische)\s+(?:[\wäöüß]*kyphose|[\wäöüß]*lordose)"
                       r"(?:\s+(?:der|des)\s+[\wäöüß]+)?$", re.I)


def vorlagen_normalsatz(satz):
    """kaiscribe-wortlaut-antippen-n1: diktierter Satz ist wörtlich ein Normalsatz der Vorlagen („Harmonische Kyphose der
    Brustwirbelsäule.“ – „kyphose“ steht in der Stichwortliste) → bleibt im Befund, ist aber nie ein Ergebnispunkt."""
    s = " ".join((satz or "").split()).strip().rstrip(".")
    if not s or _VN_NIE.search(s) or not _VN_AUSSAGE.search(s):
        return False
    return bool(_VN_ACHSE.match(s)) or br.vorlage_normalisieren(s) in _nsa_vorlagen_saetze()


def _einheit_mm(text, kuerzel, h):
    """kaiscribe-regeln-festschreiben-2012-n1 (Georg 20.12.2026 17:57 „immer entweder mm oder cm“): Längenmaße in einer
    Einheit; gemischt → alles mm. Bleibt trotzdem gemischt (Schreibweise unerkannt) → rote Prüfzeile."""
    if not einheit_mm_an(kuerzel):
        return text, h
    try:
        text, _n = br.einheiten_angleichen(text)
        if br.einheiten_gemischt(text) and br.EINHEIT_GEMISCHT_ZEILE not in h:
            h = list(h) + [br.EINHEIT_GEMISCHT_ZEILE]
    except Exception:              # noqa: BLE001 — nie ein Befund verloren wegen der Einheit
        pass
    return text, h


# Georg 27.12.2026 (HWS + Neuroforamina als EIN Befund): die Zeilen der Neuroforaminaaufnahme widerlegt nur, was die Foramina,
# die Gelenkfortsätze oder die Bogenwurzel betrifft – nicht eine Osteochondrose („Intervertebralraum“ ≠ „intervertebralia“)
_NSA_FORAMEN = (
    (re.compile(r"Pars interarticularis und Processus articulares:", re.I),
     re.compile(r"facett|spond\w*arthr|artik|wirbelgelenk|gelenkfortsatz|lyse|listhes|pars\b|fraktur|spaltform|spaltbildung", re.I)),
    (re.compile(r"Foramina intervertebralia:", re.I), re.compile(r"foram", re.I)))


def _nsa_foramen_bleibt(zeile, eigen):
    return any(kopf.match(zeile) and not any(rx.search(b) for b in eigen) for kopf, rx in _NSA_FORAMEN)


def _nerv_geordnet(titel):
    if not re.search(r"nerv|\bN\.|plexus", titel, re.I):
        return False
    try:
        import nervensono as ns   # noqa: PLC0415
        return ns.geordnet(titel)
    except Exception:              # noqa: BLE001 — ältere Fassung: wie bisher
        return False


def _normalsatz_abgleich(text, geschuetzt, entschieden=()):
    teile = _abschnitte(text)
    if not teile:
        return text, []
    schutz = {" ".join((x or "").split()).strip().rstrip(".") for x in geschuetzt or () if (x or "").strip()}
    b_form = ist_b(text)
    info = []
    for t in teile:
        bef, erg = _rest_abschnitt(t)
        bs, ep = _nsa_teil_saetze(t, bef, erg)
        info.append((bef, bs, ep))
    alle_ep = [x for _b, _bs, ep in info for x in ep]
    geaendert, pruef = False, []
    for k, t in enumerate(teile):
        bef, bs, ep = info[k]
        if not bef or _NSA_MAMMO.search(t["titel"] or "") or _nerv_geordnet(t["titel"] or ""):
            continue
        eigen = bs + (ep if not b_form else [])
        fremd = [x for j, (_b, bs_j, ep_j) in enumerate(info) if j != k for x in bs_j + ([] if b_form else ep_j)]
        fremd += alle_ep if b_form else []
        if not eigen and not fremd:
            continue
        w_eigen = _nsa_wid(eigen)
        w_fremd = [b for b in _nsa_wid(fremd) if not b["global"] and set(b["gruppen"]) - br._WID_GENERISCH]
        titel_enthaelt = set().union(*[g for rx, g in _NSA_TITEL_ENTHAELT if rx.search(t["titel"] or "")])
        gruppen = set().union(*[_gruppen_von(b) for b in eigen]) if eigen else set()
        organe_b = [(b, _organe(b)) for b in eigen]
        leer = []
        for zi in bef:
            z = t["zeilen"][zi]
            if z.strip().startswith("⚠"):
                continue
            stuecke, pos = [], 0
            for a, e in _organ_lage(z):
                x = z[a:e]
                xs = x.strip()
                rumpf = _MARKE.sub("", xs) if _MARKE.match(xs) else xs
                if not xs or _nsa_befund(xs) or any(xs in b or b in xs for b in eigen):
                    continue
                if _nsa_foramen_bleibt(z.strip(), eigen):
                    continue                   # Georg 27.12.2026: Neuroforamina-Zeilen bleiben neben Osteochondrose & Co.
                neu, p_ = (None, None)
                e_ = eigen
                if _NSA_KONTUR.search(xs):     # Kortikalis glatt bleibt neben Arthrose-/K&L-Beschreibung (Georg-Soll)
                    e_ = [b for b in eigen if not _NSA_ARTHROSE.search(b)]
                if e_:
                    neu, p_ = _nsr_satz(xs, e_, gruppen, [(b, ob) for b, ob in organe_b if b in e_])
                wid = []
                if neu is None:
                    mk_ = _NSA_KOPF.match(xs)
                    kg = br._wid_gruppen(mk_.group(2).lower(), br._wid()) if mk_ else set()
                    sg_ = br._wid_gruppen(xs.lower(), br._wid()) - br._WID_GENERISCH
                    for b in w_eigen + w_fremd:
                        if b in w_fremd and not (kg - br._WID_GENERISCH) and not (
                                (not sg_ or sg_ & set(b["gruppen"])) and set(b["gruppen"]) & titel_enthaelt):
                            continue           # fremder Abschnitt: nur Zeilen mit Struktur-Marke („Hüftgelenke: …“)
                            #                    oder in einem Übersichts-Abschnitt (Becken) Sätze ohne eigene bzw.
                            #                    mit derselben Struktur („… normal geformten Hüftköpfe“, kp-Fließtext)
                        if re.search(r"artikulation", xs, re.I) and not re.search(r"luxation|disloz|dislok|stufe",
                                                                                   b.get("phrase") or "", re.I):
                            continue           # „Regelrechte Artikulation in …“: nur Luxation/Stufe widerspricht
                            #                    (nicht Arthrose, nicht Achs-/Valgusfehlstellung)
                        if _NSA_KONTUR.search(xs) and _NSA_ARTHROSE.search(b.get("phrase") or ""):
                            continue           # Kortikalis glatt bleibt neben Arthrose-/K&L-Beschreibung (Georg-Soll)
                        voll = b in w_fremd and not (kg - br._WID_GENERISCH) and bool(sg_ & set(b["gruppen"]))
                        #  Übersichts-Satz, der die betroffene Struktur selbst nennt („… Hüftköpfe“): voller Katalog
                        #  (Form/Gelenkflächen) wie das Gate normalsatz_widersprueche
                        if br.widerspruch_saetze(xs, [b], None if voll else _nsa_daten()):
                            wid.append(b)
                    if wid:
                        neu = _nsa_kopf_kuerzen(xs, wid)
                        neu = "" if neu is None else neu
                if neu is None:
                    neu = _nsa_quer(xs, eigen + fremd)
                if neu is not None and " ".join(xs.split()).rstrip(".") in schutz:
                    p_ = p_ or (xs, (wid[0]["phrase"] if wid else (eigen or fremd)[0]))
                    neu = None                 # diktierter Satz bleibt – Widerspruch nur melden
                if p_ and neu is None:
                    pruef.append(p_)
                if neu is None:
                    continue
                stuecke.append(z[pos:a])
                mk = re.match(r"^\s*[A-ZÄÖÜ][\wäöüß-]{1,30}:\s+", xs)
                if neu:
                    stuecke.append(neu)
                elif mk:
                    stuecke.append(mk.group(0))
                pos = e
            if pos:
                stuecke.append(z[pos:])
                nz = re.sub(r"[ \t]{2,}", " ", "".join(stuecke)).strip()
                if _MARKE.fullmatch(nz + " ") or re.fullmatch(r"[\wäöüß ,-]+:", nz):
                    nz = ""
                if nz != z.strip():
                    geaendert = True
                    t["zeilen"][zi] = nz
                    if not nz:
                        leer.append(zi)
        for zi in sorted(set(leer), reverse=True):
            del t["zeilen"][zi]
    neu_text = text
    if geaendert:
        neu_text = "\n".join("\n".join(t["zeilen"]) for t in teile)
        neu_text = neu_text + "\n" if text.endswith("\n") and not neu_text.endswith("\n") else neu_text
    if entschieden:
        ent = {" ".join((x or "").split()).rstrip(".").lower() for x in entschieden}
        pruef = [p for p in pruef if " ".join(p[0].split()).rstrip(".").lower() not in ent]
    if not pruef:
        # kaiscribe-regeln-festschreiben-2012-n1 (Übung kp RH59 16.12.: „Das Fußskelett ist nach Form … normal“ neben
        # „Plantarer Fersensporn“): meldet das harte Gate (voller Katalog) nach dem Abgleich noch einen Widerspruch, den die
        # Wortlaut-Tabelle stehen lässt, kommt wenigstens die Prüfzeile (Regel: Rest-Widerspruch → genau eine Prüfzeile)
        try:
            pruef = [p for p in normalsatz_widersprueche(neu_text) if not entschieden
                     or " ".join(p[0].split()).rstrip(".").lower() not in ent][:1]
        except Exception:  # noqa: BLE001 — die Prüfzeile darf den Befund nie kosten
            pruef = []
    hinweise = []
    if pruef:
        x, b = pruef[0]
        x = x if len(x) <= 70 else x[:67].rstrip() + "…"
        b = b if len(b) <= 50 else b[:47].rstrip() + "…"
        hinweise = [f"Normalsatz „{x}“ neben „{b}“ – bitte prüfen"]
    return neu_text, hinweise


def normalsatz_widersprueche(text):
    """Deterministische Gate-Prüfung (Regel normalsatz-endgueltig), unabhängig vom Abgleich: Diagnose im Ergebnis (voller
    Struktur-Katalog des Widerspruchs-Wächters bzw. Organ) ↔ Normalsatz im Befund, der DIESELBE bestimmte Struktur nennt
    (Marke oder Satz, gleiche Seite bzw. ohne Seite), nicht eingeschränkt („ansonsten“, „übrige“) → [(normalsatz, diagnose)].
    Mammographie-Abschnitte nicht. Ändert nichts."""
    out = []
    teile = _abschnitte(text or "")
    c = br._wid()
    b_form = ist_b(text or "")
    alle_ep = []
    info = []
    for t in teile:
        bef, erg = _rest_abschnitt(t)
        _bs, ep = _nsa_teil_saetze(t, bef, erg)
        info.append((bef, ep))
        alle_ep += ep
    for k, t in enumerate(teile):
        bef, ep = info[k]
        if not bef or _NSA_MAMMO.search(t["titel"] or ""):
            continue
        quelle = alle_ep if b_form else ep
        enth = set().union(*[g for rx, g in _NSA_TITEL_ENTHAELT if rx.search(t["titel"] or "")])
        fremd = [] if b_form else [x for j, (_b, ep_j) in enumerate(info) if j != k for x in ep_j]
        diag = [(b, x) for x in quelle for b in br.widerspruch_befunde(x)]
        diag += [(b, x) for x in fremd for b in br.widerspruch_befunde(x) if set(b["gruppen"]) & enth]
        org = [(x, _organe(x)) for x in quelle]
        for zi in bef:
            z = t["zeilen"][zi]
            if z.strip().startswith("⚠"):
                continue
            for a, e in _organ_lage(z):
                xs = z[a:e].strip()
                if not xs or _nsa_befund(xs) or (c["einschraenkung"] is not None and c["einschraenkung"].search(xs.lower())):
                    continue
                sg = br._wid_gruppen(xs.lower(), c) - br._WID_GENERISCH
                for b, x in diag:
                    bg = set(b["gruppen"]) - br._WID_GENERISCH
                    if not sg or not (bg & sg):
                        continue
                    if b.get("seite") and br.wid_seite(xs) not in ("", b["seite"]):
                        continue
                    if re.search(r"artikulation", xs, re.I) and not re.search(r"luxation|stufe", x, re.I):
                        continue
                    if _NSA_KONTUR.search(xs) and _NSA_ARTHROSE.search(x):
                        continue
                    if br.widerspruch_saetze(xs, [b]):
                        out.append((xs, x))
                        break
                else:
                    og = _organe(xs)
                    if og and _organ_ganz_normal(xs):
                        for x, ox in org:
                            if ox == og and not (og == {"nieren"} and re.search(r"zyst", x, re.I)) \
                                    and not re.search(r"(?<![\wäöüß])(?:ansonsten|übrig)", xs, re.I):
                                out.append((xs, x))
                                break
    return out


# ── kaiscribe-uebung-korrekturen-20261220-rh9 (Georg Riegler 20.12.2026, Übung RH9/RH10/RH12/RH17, rg + kp) ────────────
# Brief RH9 „Emphysem“: „<Grad> Emphysem/Emphysemaspekt“ im Thorax-Röntgen → Befund nach Georgs Muster „<Grad>
# Emphysemaspekt mit abgeflachtem Zwerchfell und erweitertem Retrosternalraum sowie vermehrter Lungentransparenz.“ –
# „erweiterter Retrosternalraum“ NUR mit Seitaufnahme (Titel „in 2 Ebenen“/„seitlich“, Peters Regel „Emphysem nur mit
# Seitbild“), sonst „… mit abgeflachtem Zwerchfell sowie vermehrter Lungentransparenz.“; Ergebnis „<Grad> Lungenemphysem.“
# bzw. „<Grad> Emphysemaspekt.“ wie diktiert. Der Zwerchfell-Normalsatz fällt weg (abgeflacht), der Lungen-Normalsatz
# wird zum Rest-Satz (_thorax_lunge_ordnen).
_THORAX_TITEL = re.compile(r"^(?:röntgen\s+(?:des\s+)?)?thorax\b|lungen?\b", re.I)
_THORAX_NICHT = re.compile(r"hemithorax|rippe|\bct\b|\bmr\b|sonogra", re.I)
_SEITBILD = re.compile(r"\b(?:2|zwei)\s+ebenen\b|seitlich|seitaufnahme|seitbild|p\.?\s?a\.?\s*(?:/|und)\s*seitl", re.I)
_EMPH_GRAD = {"gering": "Gering", "geringe": "Gering", "geringgradig": "Geringgradig", "leicht": "Leicht",
              "leichtgradig": "Leichtgradig", "beginnend": "Beginnend", "diskret": "Diskret", "mäßig": "Mäßig",
              "mäßiggradig": "Mäßiggradig", "mittelgradig": "Mittelgradig", "deutlich": "Deutlich", "ausgeprägt": "Ausgeprägt",
              "hochgradig": "Hochgradig", "stark": "Stark", "massiv": "Massiv"}
_EMPHYSEM = re.compile(r"^(?:(?P<grad>[a-zäöüß]+?)(?:e[nrs]?|er|es)?\s+)?(?:lungen)?emphysem(?:[\s-]*aspekt)?\.?$", re.I)


def ist_thorax(titel):
    return bool(_THORAX_TITEL.search(titel or "")) and not _THORAX_NICHT.search(titel or "")


def _uebungstexte_an():
    import befund_texte as bt    # noqa: PLC0415
    return bt.an()


def platten_rest(*a):
    import befund_texte as bt    # noqa: PLC0415
    text, neu = bt.platten_rest(*a)
    text, neu2 = bt.dorn_rest(text, a[2], a[3], a[4])
    text, neu3 = bt.haltung_rest(text, a[2], a[3], a[4])
    text, neu4 = bt.listhese_rest(text, a[2], a[3], a[4])
    text, neu5 = bt.durchsicht(text, a[2], a[1])
    if not re.search(r"(?m)^## Befund\n+## Ergebnis", a[0]):   # Abschnitt nur mit Ergebnis (Osteodensitometrie): kein leerer Befund-Kopf dazu
        text = re.sub(r"(?m)^## Befund\n+(?=## Ergebnis)", "", text)
    return text, neu + neu2 + neu3 + neu4 + neu5


def _emphysem_jeder_grad(s, titel):
    """Georg 27.12.2026 19:26: dieselbe Beschreibung bei jeder Gradangabe („mäßig ausgeprägter“, „gering bis mäßiggradiger“) – nur Übung
    (befund_texte.QUELLE), Ordi und kp unverändert."""
    if not _uebungstexte_an():
        return None
    m = re.match(r"^(?P<g>[a-zäöüß]+-?(?:\s+bis\s+[a-zäöüß]+)?(?:\s+ausgeprägt\w*)?)\s+(?P<l>lungen)?emphysem(?P<a>[\s-]*aspekt)?\.?$", s, re.I)
    if not m:
        return None
    w = [re.sub(r"(?<=[a-zäöüß]{4})(?:e[nrsm]?)$", "", x) for x in m.group("g").lower().replace("-", " ").split()]
    if any(x != "bis" and x not in _EMPH_GRAD for x in w):
        return None
    g = " ".join(w)
    g = g[:1].upper() + g[1:]
    retro = " und erweitertem Retrosternalraum" if _SEITBILD.search(titel or "") else ""
    return (f"{g}er Emphysemaspekt mit abgeflachtem Zwerchfell{retro} sowie vermehrter Lungentransparenz.",
            f"{g}er Emphysemaspekt." if m.group("a") else f"{g}es Lungenemphysem.")


def emphysem_wortlaut(satz, titel):
    """→ (Befund-Satz, Ergebnis-Satz) oder None."""
    if not ist_thorax(titel):
        return None
    s = " ".join((satz or "").split()).strip()
    m = _EMPHYSEM.match(s)
    if not m:
        return _emphysem_jeder_grad(s, titel)
    g = (m.group("grad") or "").lower()
    if g and g not in _EMPH_GRAD:
        g2 = re.sub(r"(?:e[nrs]?|er|es)$", "", g)
        if g2 not in _EMPH_GRAD:
            return None
        g = g2
    grad = _EMPH_GRAD.get(g, "")
    aspekt = bool(re.search(r"aspekt", s, re.I))
    retro = " und erweitertem Retrosternalraum" if _SEITBILD.search(titel or "") else ""
    bef = (f"{grad}er Emphysemaspekt" if grad else "Emphysemaspekt") + f" mit abgeflachtem Zwerchfell{retro} sowie " \
        "vermehrter Lungentransparenz."
    if aspekt:
        erg = f"{grad}er Emphysemaspekt." if grad else "Emphysemaspekt."
    else:
        erg = f"{grad}es Lungenemphysem." if grad else "Lungenemphysem."
    return bef, erg


# Nachtrag 1.3 (RH10) „Befund vs. Ergebnis“: ein beschreibender Satz mit Bewertung („… im Sinne eines Infiltrats“,
# „… kompatibel mit einer Karzinomatose“, „… hochverdächtig auf …“, „… als hoch suspekt zu werten“) → Befund = nur die
# Beschreibung, Ergebnis = Kurzform der Beschreibung + Bewertung (RH9-Muster, von Georg gelobt). Kurzform: ohne Klammer-
# Zusatz, ohne „pleuraseitig/pleuranah“, „retikuläre Strukturvermehrung“ → „interstitielle Zeichnungsvermehrung“ (Georgs
# Beispiel 20.12.); nie verschärft, nie der ganze Befundsatz. „vereinbar mit“ bleibt wie diktiert (Regel 3q).
# „verdächtig/suspekt auf“ bleibt im Befundsatz (Soll RH72 Malleolengabel) – nur Bewertungen wie „im Sinne“ teilen
_BEWERTUNG = re.compile(r",?\s+(?=(?:im\s+sinne\s+(?:einer?|eines|von)|kompatibel\s+mit|"
                        r"am\s+ehesten\s+(?:im\s+sinne|passend|bei|einer?|eines)|passend\s+zu)\b)", re.I)
_BEW_ZUSATZ = re.compile(r"empfohlen|empfehl|kontrolle|abklärung|\bct\b|\bmrt?\b|weiterführend|ergänzend|dd\b|"
                         r"differenzialdiagnos|differentialdiagnos", re.I)
_BEW_NICHT_TITEL = re.compile(r"mamm|brust|nerv|dexa|osteodensit", re.I)
_LAPPEN_AM = re.compile(r"\bam\s+((?:rechten\s+|linken\s+)?(?:ober|mittel|unter)lappen)\b", re.I)


def ergebnis_kurzform(b):
    k = re.sub(r"\s*\([^)]*\)", "", b)
    k = re.sub(r",?\s+(?:pleuraseitig|pleuranah|pleuraständig)(?![\wäöüß])", "", k, flags=re.I)
    k = re.sub(r"retikuläre[nrs]?\s+strukturvermehrung(?:en)?", "interstitielle Zeichnungsvermehrung", k, flags=re.I)
    return " ".join(k.split()).strip(" ,")


def befund_bewertung(satz, titel):
    """→ (Befund-Satz, Ergebnis-Satz) oder None."""
    if _BEW_NICHT_TITEL.search(titel or ""):
        return None
    s = " ".join((satz or "").split()).strip()
    s = _LAPPEN_AM.sub(lambda m: "im " + m.group(1), s)
    m = _BEWERTUNG.search(s)
    if not m or m.start() < 12:
        return None
    b = s[:m.start()].strip(" ,;")
    w = s[m.end():].strip()
    if len(b.split()) < 2 or re.match(r"(?:kein\w*|ohne|nicht)\b", b, re.I) or not re.search(r"[A-Za-zÄÖÜäöüß]{3}", w):
        return None
    if any(not _BEW_ZUSATZ.search(x) for x in re.split(r",\s+", w)[1:]):
        return None                    # Komma-Kette mit weiteren Befunden (RH72) – bleibt bei der Aufzählung
    sep = s[m.start():m.end()]
    bef = b[0].upper() + b[1:] + "."
    kurz = ergebnis_kurzform(b)
    erg = kurz[0].upper() + kurz[1:] + ("," if "," in sep else "") + " " + w
    erg = erg if erg.endswith((".", "!", "?")) else erg + "."
    return bef, erg


# Nachtrag 2 + 3 + 4 (Georg 20.12.2026, RH12, „Regel passt“) STEHENDE REGEL „Teilregion ansagen“: ein Satz, der NUR aus
# einem Teilregion-/Organ-/Untersuchungswort besteht („Knöcherner Hemithorax.“, „Lunge.“, „Leber.“, „Niere rechts.“) oder
# den Satz damit + Komma/Doppelpunkt einleitet („Knöcherner Hemithorax, Rippenfraktur …“), ist eine ANSAGE: setzt den
# Abschnitt für die folgenden Sätze und steht NIE in Befund oder Ergebnis.
_ANSAGE_WORT = re.compile(
    r"^(?:(?:der|die|das)\s+)?(?:knöcherne[rns]?\s+hemithorax|hemithorax|rippen|lunge[n]?|lungenfelder|herz|hili|hilus|pleura|"
    r"mediastinum|zwerchfell|weichteile|weichteil|skelett|knochen|leber|gallenblase|gallenwege|milz|pankreas|pancreas|"
    r"niere[n]?|harnblase|aorta|prostata|uterus|ovarien|schilddrüse|lymphknoten|mittelhand|handwurzel|finger|daumen|"
    r"patella|kniescheibe|mittelfuß|vorfuß|rückfuß|fußwurzel|zehen|sprunggelenk|ellbogen|schulter|hüfte|becken|"
    r"halswirbelsäule|brustwirbelsäule|lendenwirbelsäule|hws|bws|lws|thorax|abdomen)"
    r"(?:\s+(?:rechts|links|beidseits|bds\.?))?$", re.I)


def ansage_ueberall_an(kuerzel):
    """kaiscribe-ws-regionswort-ergebnis-n1 (Georg 25.12.2026): nur_befund_regeln.json → ansage_ueberall.kuerzel (rg; kp aus)."""
    k = str(kuerzel or "").strip().lower()
    if not k:
        return False
    try:
        import nur_befund as _nb   # noqa: PLC0415
        return k in [str(x).strip().lower() for x in (_nb.regeln().get("ansage_ueberall") or {}).get("kuerzel") or []]
    except Exception:              # noqa: BLE001 — ältere Fassung/ohne Regeldatei: wie bisher
        return False


def klassifikation_wortlaut(satz, titel, andere=(), kuerzel=None):
    """kaiscribe-gelerntes-einbauen-n1 (Georg 26.12.2026): „Pipkin 2 rechts.“ → satz_bibliothek.klassifikation (nur wenn der
    Schalter für den angemeldeten Arzt an ist) oder None."""
    try:
        import nur_befund as _nb       # noqa: PLC0415
        import satz_bibliothek as _sb  # noqa: PLC0415
        return _sb.kl_mit_ansage(satz, titel, andere) if _nb.klassifikation_an(kuerzel) else None
    except Exception:              # noqa: BLE001 — ältere Fassung/ohne Regeldatei: Satz bleibt wörtlich
        return None


def _klass_normal_weg(t, bef, rumpf, muster, geschuetzt, vorn=False):
    """Normalsätze, die der eingesetzten Beschreibung laut Eintrag widersprechen, fallen weg; steht die Beschreibung noch
    nicht im Text, kommt sie an die Stelle des letzten davon. → True, wenn sie im Text steht."""
    schon = any(rumpf in t["zeilen"][zi] for zi in bef)
    stellen = []
    for zi in bef:
        z = t["zeilen"][zi]
        for a, e in br.saetze_mit_lage(z, ordinal=True):
            x = z[a:e].strip()
            if x and x != rumpf and x not in geschuetzt and any(re.search(rx, x, re.I) for rx in muster):
                stellen.append((zi, a, e))
    for n, (zi, a, e) in reversed(list(enumerate(stellen))):
        z = t["zeilen"][zi]
        mk = _MARKE.match(z[a:e])
        neu = rumpf if n == (0 if vorn else len(stellen) - 1) and not schon else ""
        t["zeilen"][zi] = re.sub(r"[ \t]{2,}", " ", z[:a] + (mk.group(0) if mk and neu else "") + neu + " " + z[e:]).strip()
    return schon or bool(stellen)


def _ansage_einheit(satz):
    """Teil einer Komma-Kette, die als Ganzes ins Ergebnis gehörte („Geringe Inspirationstiefe, grenzwertiger Herzschatten
    …“)? Beim Teilen am Ansagewort geht kein Punkt verloren."""
    try:
        import nur_befund as _nb   # noqa: PLC0415
        return _norm(satz) in _nb._AN_EINHEIT.get() and not _nur_normal(satz)
    except Exception:              # noqa: BLE001
        return False


def ist_ansage(satz):
    return bool(_ANSAGE_WORT.match(" ".join((satz or "").split()).rstrip(".!? ")))


_WIRBEL_HOEHE = re.compile(r"(?<![\wäöüß])(C|HWK|Th|T|BWK|D|L|LWK|S)\s?\d{1,2}(?![\wäöüß])")


def wirbel_region(satz):
    """Wirbelhöhe im Satz → {hws|bws|lws} (C = HWS, Th = BWS, L/S = LWS; gemischt → alle genannten)."""
    z = {"C": "hws", "HWK": "hws", "Th": "bws", "T": "bws", "BWK": "bws", "D": "bws"}
    return {z.get(x, "lws") for x in _WIRBEL_HOEHE.findall(satz or "")}


def thorax_organ(satz):
    """{„knochen“} / {„lunge“} für einen Befund, der eindeutig zu Rippen/Skelett bzw. Herz/Lunge gehört, sonst leer."""
    return {"knochen"} if _TX_KNOCHEN.search(satz or "") else {"lunge"} if _TX_LUNGE.search(satz or "") else set()


# RH11 (Georg 25.12.2026 „Die funktionsaufnahmen sind auffällig und du schreibst bewegungsdiagramm normal“)
_FA_BEWEGUNG = re.compile(r"(?:(?:eingeschränkt|vermindert|reduziert|gehemmt|aufgehoben|verringert)\w*\s+(?:[a-zäöüß]+\s+)?"
                          r"(?:bewegungsausma|beweglichkeit|beweglichkeits|ausbiegung|flexion|anteflexion|retroflexion|reklination|"
                          r"inklination)|(?:bewegungsausma\w*|beweglichkeit)\b[^.]{0,60}(?:eingeschränkt|vermindert|reduziert|"
                          r"gehemmt|aufgehoben|verringert)|(?:eingeschränkt|vermindert|reduziert|aufgehoben)\w*\s+(?:beugefähigkeit|bewegungsumfang|"
                          r"funktion)|(?:in|bei|unter)\s+(?:inklination|reklination|anteflexion|retroflexion|flexion|extension)\b[^.]{0,40}"
                          r"(?:zunehm|zunahme|verstärk)|(?:zunehmend|zunahme|verstärkt)\w*\s+(?:in|bei|unter)\s+(?:maximaler\s+)?"
                          r"(?:inklination|reklination|anteflexion|retroflexion|flexion|extension)|bewegungseinschränkung|hypomobil|blockierung)", re.I)
_FA_INSTABIL = re.compile(r"instabil|gefügelockerung|hypermobil", re.I)
_FA_GLEITEN = re.compile(r"listhes|gleiten|wirbelgleit|versatz|ventralverschieb|dorsalverschieb|ventralverlager|dorsalverlager|"
                         r"instabil|gefügelockerung|ventralversatz|retroposition", re.I)
_FA_NEG = re.compile(r"(?:^|\s)(?:kein\w*|ohne|nicht)\s", re.I)
_FA_NORMAL = re.compile(r"^(?:Regelrechte Ausbiegung\b|Das Bewegungsdiagramm ist normal|Regelrechte Stellung in maximaler\b)", re.I)
# Georg 27.12.2026 (standardbefunde-ruecklauf-n3): auffällige Funktionsaufnahme → KEIN Normalsatz dazu bleibt stehen, auch
# Treppenphänomen und Bandscheibenfächer nicht (bisher nur bei Instabilität)
_FA_NORMAL_INSTABIL = re.compile(r"^(?:Physiologische, gleichgerichtete Form|Physiologisches Treppenphänomen|Reguläre Form bei beiden "
                                 r"Beugeaufnahmen)\b", re.I)
_FA_KEIN_GLEITEN = re.compile(r"^Keine pathologischen? Ventral-?\s*(?:oder|und|bzw\.)\s*Dorsal", re.I)


def diagnose_grenzen(teil):
    """Diktat ganz ohne Satzzeichen (RH23): „… skoliotische Fehlhaltung Osteochondrose C2 bis C7“ → zwei Aussagen. Grenze
    nur vor einer eigenen Diagnose, direkt hinter Hauptwort/Höhe/Seite/Grad-Zeichen – nie hinter „mit/bei/Zeichen …“."""
    w, out, a = teil.split(" "), [], 0
    for k in range(1, len(w)):
        vor, wort = w[k - 1], w[k].rstrip(".,;")
        if not (_EINH_DIAGNOSE.match(wort) or re.search(r"listhesis$", wort, re.I)) or not wort[:1].isupper() or len(wort) < 7:
            continue
        if (_EINH_VOR_NOMEN.match(vor) and not _EINH_VOR_NICHT.match(vor)) or _EINH_SEGMENT.match(vor) or vor[-1:] in "°)" \
                or _EINH_SEITE.match(vor):
            if k - a == 1 and not _EINH_DIAGNOSE.match(vor):
                continue                               # „Geringe Osteochondrose“ – Eigenschaftswort am Satzanfang
            if re.search(r"[A-ZÄÖÜ][\wäöüß-]*[a-zäöüß]{3}", " ".join(w[a:k])):
                out.append(" ".join(w[a:k]))
                a = k
    out.append(" ".join(w[a:]))
    return out


def funktion_auffaellig(satz):
    """Diktierte auffällige Funktionsaufnahme (Bewegungsausmaß eingeschränkt/aufgehoben, Instabilität, Gefügelockerung)?"""
    s = satz or ""
    m = _FA_BEWEGUNG.search(s) or _FA_INSTABIL.search(s)
    return bool(m) and not _FA_NEG.search(" " + s[:m.start() + 1])


def funktionsaufnahmen_abgleich(text, diktiert, nur_lage=False):
    """HWS/LWS mit Funktionsaufnahmen: auffällig diktiert → „Bewegungsdiagramm: Normal.“ + „Regelrechte Ausbiegung …“ (HWS:
    „Regelrechte Stellung in maximaler …“; bei Instabilität auch Treppenphänomen/Bandscheibenfächer) weg, der diktierte Satz steht in der Zeile
    „Bewegungsdiagramm:“. „Keine pathologischen Ventral-/Dorsalverlagerungen …“ bleibt, solange kein Gleiten diktiert ist.
    nur_lage (Kürzel ohne diese Regel, z. B. kp): kein Normalsatz fällt, nur die Listhese im Stand rückt aus der Zeile."""
    dik = [d.strip() if d.strip().endswith((".", "!", "?")) else d.strip() + "." for d in diktiert or () if (d or "").strip()]
    teile = _abschnitte(text)
    neu = False
    for t in teile:
        if not cv.regionen(t["titel"]) & {"hws", "lws", "bws"}:
            continue
        bef, _erg = _rest_abschnitt(t)
        hier = [d for d in dik if any(d in t["zeilen"][zi] for zi in range(1, len(t["zeilen"])))]
        auff = [d for d in hier if funktion_auffaellig(d)]
        gleit = [d for d in hier if _FA_GLEITEN.search(d) and not _FA_NEG.search(" " + d[:_FA_GLEITEN.search(d).start() + 1])]
        if nur_lage:
            auff = []
        # Gleiten IN Ante-/Retroflexion diktiert (nicht „ohne Aggravation …“) → auch kein „Physiologisches Treppenphänomen“
        gleit_bew = any(re.search(r"(?<![a-zäöü])(?:ante|retro|re)?(?:flexion|klination)|inklination", d, re.I)
                        and not re.search(r"(?:kein\w*|ohne)\s+(?:\w+\s+)?(?:aggravat|zunahme|verstärk|änderung)", d, re.I) for d in gleit)
        if not bef or not (auff or gleit):
            continue
        zeile = None
        for zi in bef:
            z = t["zeilen"][zi]
            m = re.match(r"\s*[A-Za-zÄÖÜäöüß][\wäöüß-]*:\s*", z)
            kopf, rest = (m.group(0), z[m.end():]) if m else ("", z)
            if re.match(r"\s*Bewegungsdiagramm:", z, re.I):
                zeile = zi
                n_ = re.match(r"\s*(?:normal|Normale Winkelverhältnisse im Bereich HWK 2 bis HWK 7)(?:\.\s*|\s*$)", rest, re.I)
                if auff and n_:
                    t["zeilen"][zi], neu = (kopf.rstrip() + " " + rest[n_.end():]).rstrip(), True
                continue
            if nur_lage:
                continue
            aus, pos = [], 0
            for a, e in br.saetze_mit_lage(rest, ordinal=True):
                x = rest[a:e].strip()
                weg = (auff and (_FA_NORMAL.match(x) or _FA_NORMAL_INSTABIL.match(x))) \
                    or (gleit and (_FA_KEIN_GLEITEN.match(x) or gleit_bew and re.match(r"Physiologisches Treppenphänomen", x)))
                if weg:
                    aus.append(rest[pos:a])
                    pos = e
            if pos:
                r_ = re.sub(r"[ \t]{2,}", " ", "".join(aus) + rest[pos:]).strip()
                t["zeilen"][zi], neu = ((kopf.rstrip() + " " + r_).strip() if r_ else ""), True
        bew = [x for x in auff if not re.search(r"(?:ose|itis|listhes\w*|fraktur)\b", x, re.I)]
        if zeile is None:                          # „Verschmälerung … sowie Bewegungseinschränkung …“ bleibt bei den Bandscheiben
            bew = [x for x in bew if not re.search(r"verschmäler|sklerosier|osteophyt|zwischenwirbelr|intervertebralr", x, re.I)]
        if zeile is None and bew and "funktionsaufnahmen" in t["titel"].lower() and not cv.regionen(t["titel"]) & {"bws"}:
            # die ganze Zeile „Bewegungsdiagramm: …“ ist schon weg (Kombination mit Schrägaufnahmen/Neuroforamina): wieder
            # anlegen, hinter der letzten Zeile der Funktionsaufnahmen (Georg 27.12.2026, Punkt 7)
            nach = [zi for zi in bef if re.match(r"\s*(?:HWS|LWS|Bandscheibenfächer):", t["zeilen"][zi])]
            wt = [zi for zi in bef if re.search(r"weichteil", t["zeilen"][zi], re.I)]
            if nach or wt and any(not t["zeilen"][zi].strip() for zi in bef):   # nur wo eben Zeilen weggefallen sind
                zeile = nach[-1] + 1 if nach else wt[-1]
                t["zeilen"].insert(zeile, "Bewegungsdiagramm:")
                bef = [zi + (zi >= zeile) for zi in bef] + [zeile]
                bef.sort()
        if zeile is not None and not auff and "lws" in cv.regionen(t["titel"]) and re.match(    # kaiscribe-normalsaetze-weg-n1:
                r"\s*Bewegungsdiagramm:\s*normal\b", t["zeilen"][zeile], re.I):       # Listhese im Stand gehört nicht hinter
            fest = next((zi for zi in bef if zi != zeile and t["zeilen"][zi].strip()     # „Bewegungsdiagramm: Normal.“
                         and not re.match(r"\s*[A-Za-zÄÖÜäöüß][\wäöüß-]*:", t["zeilen"][zi])), None)
            for d in [x for x in dict.fromkeys(gleit) if fest is not None and x in t["zeilen"][zeile] and not _NSR_IN_BEWEGUNG.search(x)]:
                t["zeilen"][zeile] = re.sub(r"[ \t]{2,}", " ", t["zeilen"][zeile].replace(d, "", 1)).strip()
                t["zeilen"][fest], neu = t["zeilen"][fest].rstrip() + " " + d, True
        if zeile is not None and auff:             # diktierte Bewegung in die Zeile „Bewegungsdiagramm:“
            fest = next((zi for zi in bef if zi != zeile and not re.match(r"\s*[A-Za-zÄÖÜäöüß][\wäöüß-]*:", t["zeilen"][zi])), None)
            for d in [x for x in dict.fromkeys(gleit) if x not in auff and x in t["zeilen"][zeile] and fest is not None]:
                t["zeilen"][zeile] = re.sub(r"[ \t]{2,}", " ", t["zeilen"][zeile].replace(d, "", 1)).strip()   # nur die
                t["zeilen"][fest], neu = t["zeilen"][fest].rstrip() + " " + d, True      # Bewegung gehört ins Diagramm
            for d in bew:
                for zi in bef:
                    if zi != zeile and d in t["zeilen"][zi]:
                        t["zeilen"][zi] = re.sub(r"[ \t]{2,}", " ", t["zeilen"][zi].replace(d, "", 1)).strip()
                        t["zeilen"][zeile], neu = (t["zeilen"][zeile].rstrip() + " " + d), True
        if neu:
            for zi in sorted(bef, reverse=True):
                if not t["zeilen"][zi].strip() or re.fullmatch(r"\s*[\wäöüß-]+:\s*", t["zeilen"][zi]) and (
                        zi == zeile or t["zeilen"][zi].strip() == "Bandscheibenfächer:" or cv.regionen(t["zeilen"][zi])) and len(bef) > 1 and not (
                        zi + 1 in bef and cv.regionen(t["zeilen"][zi]) and "mit funktionsaufnahmen" not in t["titel"].lower()):
                    del t["zeilen"][zi]
    return "\n".join("\n".join(t["zeilen"]) for t in teile) if neu else text


_HERZ_BEFUND = re.compile(r"kardiomegalie|herzvergrößerung|herzinsuffizienz|linksherzverbreiter|(?:herz\w*|herzschatten)\b[^.]*\b"
                          r"(?:vergrößert|verbreitert|plump)|(?:vergrößerte\w*|verbreiterte\w*)\s+(?:\w+\s+)?herz", re.I)
_HERZ_MIT = re.compile(r"(mitdargestellten Anteile) (?:von (Lunge), Herz und Mediastinum|von Herz und Mediastinum)")


def herz_abgleich(text, diktiert):
    """RH3 (Georg 25.12.2026): auffälliges Herz diktiert → der Hemithorax-Normalsatz „… mitdargestellten Anteile von Herz und
    Mediastinum“ nennt das Herz nicht mehr als normal."""
    if not any(_HERZ_BEFUND.search(d or "") and not _FA_NEG.search(" " + (d or "")[:_HERZ_BEFUND.search(d).start() + 1])
               for d in diktiert or ()):
        return text
    return _HERZ_MIT.sub(lambda m: m.group(1) + (" von Lunge und Mediastinum" if m.group(2) else " des Mediastinums"), text)


def _ansage_ort(wort, teile, aktuell):
    w = wort.lower()
    stamm = re.sub(r"(?:er|e|n|s)$", "", re.sub(r"\s+(?:rechts|links|beidseits|bds\.?)$", "", w).split()[-1])[:7]
    if len(stamm) < 3:
        return None
    # 1. Titel einer Untersuchung (Kombi: „Knöcherner Hemithorax“ → Abschnitt „Knöcherner Hemithorax rechts“)
    k = [j for j, t in enumerate(teile) if re.search(rf"\b{re.escape(stamm)}", t["titel"].lower())
         and not (stamm.startswith("thorax") and _THORAX_NICHT.search(t["titel"]))]
    if len(k) == 1:
        return k[0]
    # 2. Organ in genau einem Abschnitt (Normalsätze), sonst der aktuelle
    k = [j for j, t in enumerate(teile) if re.search(rf"\b{re.escape(stamm)}", " ".join(t["zeilen"][1:]).lower())]
    if aktuell in k:
        return aktuell
    return k[0] if len(k) == 1 else aktuell


def ansage(satz, teile, aktuell):
    """→ (Abschnitt-Index oder None, Rest-Satz ohne Ansage) oder None (keine Ansage)."""
    s = " ".join((satz or "").split()).strip()
    roh = s.rstrip(".!? ")
    if _ANSAGE_WORT.match(roh):
        return _ansage_ort(roh, teile, aktuell), ""
    m = re.match(r"^([^,:;]{3,40}?)\s*[,:;]\s*(\S.*)$", s)
    if not m or not _ANSAGE_WORT.match(m.group(1).strip()):
        return None
    rest = m.group(2).strip()
    erstes = rest.split()[0].strip(",.;:").lower() if rest.split() else ""
    if _ANSAGE_WORT.match(erstes) or erstes in ("und", "sowie", "oder") or \
            any(_ANSAGE_WORT.match(x.strip(",.;:")) for x in rest.split()[:3]):
        return None                    # Aufzählung „Leber, Gallenblase und Milz unauffällig“ – keine Ansage
    return _ansage_ort(m.group(1).strip(), teile, aktuell), rest[0].upper() + rest[1:]


# Nachtrag 3b (RH12 Kombi Thorax + knöcherner Hemithorax): Lunge/Pleura/Herz/Mediastinum-Befunde gehören in den
# Thorax-Abschnitt, Rippen-/Knochenbefunde in den Hemithorax – beide Titel tragen die Region „thorax“, deshalb blieb der
# Satz im zuletzt genannten Abschnitt (Pneumothorax im Hemithorax, nicht im Ergebnis).
_TX_LUNGE = re.compile(r"pneumothorax|pleura visceralis|lunge|lappen|lingula|infiltrat|rundherd|stauung|emphysem|atelektas|kerley|"
                       r"mediastin|kardio|herz|hilus|hili\b|zwerchfell|retikul|interstiti|strukturvermehr|"
                       r"zeichnungsvermehr|pleuraerguss|verschattung|verdichtung|granulom|sinus|thoraxübersicht", re.I)
_TX_KNOCHEN = re.compile(r"rippe|fraktur|kortikal|knöchern|kallus|frakt|fissur|osteolys|sternum|klavikul|clavicul|skapul", re.I)


def _thorax_kombi_ziel(s, teile, i):
    if len(teile) < 2:
        return i
    tx = [j for j, t in enumerate(teile) if ist_thorax(t["titel"])]
    kn = [j for j, t in enumerate(teile) if re.search(r"hemithorax|rippe", t["titel"], re.I)]
    if len(tx) != 1 or len(kn) != 1:
        return i
    if _TX_KNOCHEN.search(s):
        return kn[0]
    if _TX_LUNGE.search(s):
        return tx[0]
    return i


# Nachtrag 1.1 + 2.1 (RH10/RH12): diktierter Lungenbefund steht im Lungen-Absatz VOR dem Rest-Normalsatz „Die übrigen
# Lungenfelder und Gefäßzeichnung von unauffälliger Struktur und Helligkeit.“ (nicht doppelt, nicht am Ende des Befunds).
# Nur diffuse Veränderung (Emphysem/Stauung/Fibrose ohne Herd) → kein Rest-Satz (n8 g4); Emphysem + Herd → Rest-Satz ohne
# „Helligkeit“ (sonst Widerspruch zur vermehrten Transparenz); Stauung → ohne Rest-Satz (Gefäßzeichnung).
_LUNGE_NORMAL = re.compile(r"Die\s+(?:übrigen\s+)?Lungenfelder\s+und\s+Gefäßzeichnung\s+von\s+unauffälliger\s+Struktur"
                           r"(?:\s+und\s+Helligkeit)?\.")
_LUNGE_BEFUND = re.compile(r"lunge|lappen|lingula|infiltrat|rundherd|herd\b|stauung|emphysem|atelektas|kerley|hilus|hili\b|"
                           r"retikul|interstiti|strukturvermehr|zeichnungsvermehr|verschattung|verdichtung|granulom|"
                           r"pneumothorax|pleura visceralis|fibros|narbe|überbläh|transparenz", re.I)
_LUNGE_DIFFUS = re.compile(r"emphysem|stauung|fibros|lungengerüst|überbläh", re.I)
_ZWERCHFELL_NORMAL = re.compile(r"Das\s+Zwerchfell\s+in\s+normaler\s+Lage\s+und\s+scharf\s+begrenzt\.\s*")
_SINUS_NORMAL = re.compile(r"Die\s+Sinus\s+beidseits\s+frei\.")


def _thorax_lunge_ordnen(teile, diktiert):
    dk = [d for d in diktiert if d]
    for t in teile:
        if not ist_thorax(t["titel"]):
            continue
        bef, _erg = _rest_abschnitt(t)
        if not bef:
            continue
        befunde = []
        for d in dk:
            if _LUNGE_BEFUND.search(d) and not re.match(r"(?:kein\w*|ohne|nicht)\b", d, re.I) \
                    and any(d in t["zeilen"][zi] for zi in bef) and d not in befunde:
                befunde.append(d)
        if not befunde:
            continue
        zi0 = next((zi for zi in bef if _LUNGE_NORMAL.search(t["zeilen"][zi])), None)
        for zi in bef:                                  # Befundsätze an der alten Stelle heraus
            z = t["zeilen"][zi]
            for d in befunde:
                z = z.replace(d, "", 1)
            t["zeilen"][zi] = re.sub(r"[ \t]{2,}", " ", z).strip()
        emph = any(re.search(r"emphysemaspekt\s+mit\s+abgeflacht", d, re.I) for d in befunde)
        diffus_nur = all(_LUNGE_DIFFUS.search(re.sub(r"\([^)]*\)", "", d)) for d in befunde)   # „(DD Fibrose)“ zählt nicht
        stau = any(re.search(r"stauung", d, re.I) for d in befunde)
        if diffus_nur or stau:
            rest = ""
        elif emph:
            rest = "Die übrigen Lungenfelder und Gefäßzeichnung von unauffälliger Struktur."
        else:
            rest = "Die übrigen Lungenfelder und Gefäßzeichnung von unauffälliger Struktur und Helligkeit."
        block = " ".join(befunde + ([rest] if rest else []))
        if zi0 is not None:
            z = t["zeilen"][zi0]
            m = _LUNGE_NORMAL.search(z)
            t["zeilen"][zi0] = re.sub(r"[ \t]{2,}", " ", z[:m.start()] + block + z[m.end():]).strip()
        else:                                           # Lungen-Normalsatz schon weg → hinter „Die Sinus beidseits frei.“
            zs = next((zi for zi in bef if _SINUS_NORMAL.search(t["zeilen"][zi])), None)
            if zs is not None:
                z = t["zeilen"][zs]
                m = _SINUS_NORMAL.search(z)
                t["zeilen"][zs] = (z[:m.end()] + " " + block + " " + z[m.end():].strip()).strip()
            else:
                t["zeilen"][bef[0]] = (block + " " + t["zeilen"][bef[0]]).strip()
        if emph:                                        # abgeflachtes Zwerchfell ↔ „Zwerchfell in normaler Lage“
            for zi in bef:
                t["zeilen"][zi] = _ZWERCHFELL_NORMAL.sub("", t["zeilen"][zi]).strip()


def live_stand(intern, diktat, templates, cas=None, ibl_saetze=(), alle_punkte=False, kuerzel=None, aufzaehlen=False,
               normalsatz=False, nb_kuerzel=None):
    """Live-Stand rechts (ohne Modell): Gerüst intern + bisher Diktiertes. Befehle wirken sofort („nicht durchgeführt“ →
    Abschnitt weg, Nummern laufen mit). Je Satz: Abschnitt finden, widersprechende Normalsätze ersetzen (sonst ans Ende
    des Befunds), Pathologie ersetzt das Normal-Ergebnis des Abschnitts. Der fertige Befund kommt wie bisher aus der
    Kette (INS/Pause-Ende); dies ist nur die Anzeige.
    alle_punkte (Nur-Befund, kaiscribe-grundgeruest-bau-a): jeder weitere pathologische Satz = eigener Ergebnis-Punkt
    (Georg 12.12.: „Neuer ergebnisrelevanter Befund → neuer Punkt“); ohne: nur der erste ersetzt das Ergebnis."""
    b = befehle(diktat, cas, templates) if cas is not None else Befehle(text=(diktat or "").strip())
    teile = _abschnitte(intern)
    hinweise = []
    if b.weg:
        weg_reg = [(set(l.regionen), l.seite or "") for l in b.weg]
        neu = []
        for t in teile:
            tr, ts = cv.regionen(t["titel"]), br.wid_seite(t["titel"])
            if any(r & tr and (not s or not ts or s == ts) for r, s in weg_reg):
                continue
            neu.append(t)
        teile = neu
        hinweise += team_zeilen(b)
    hinweise += [h for h in b.gesperrt if h not in hinweise]   # kaiscribe-nachbefund-n1
    if alle_punkte and _NB_WEITER and _ARMVENE.search(b.text) and not _BEINVENE_DIKTAT.search(b.text):
        # n9 (Gutachter g5 kp RH98 10.12.): CAS „Farbduplex Extremitäten Venen“ hat nur das Beinvenen-Gerüst – diktiert
        # sind Armvenen → Titel „… der Armvenen <Seite>“, Beinvenen-Normalsätze fallen am Ende weg
        for t in teile:
            if re.search(r"beinvenen", t["titel"], re.I):
                ms = re.search(r"\b(sinistra|links|linken|dextra|rechts|rechten)\b", b.text, re.I)
                sd = ("" if not ms else " links" if ms.group(1).lower() in ("sinistra", "links", "linken") else " rechts")
                t["titel"] = re.sub(r"beinvenen", "Armvenen", t["titel"], flags=re.I) + sd
                t["zeilen"][0] = "## " + t["titel"]
                t["armvenen"] = True
    if alle_punkte and _NB_WEITER and _SCHULTER_SONO.search(b.text):
        _schulter_vorlage(teile, b.text, templates)
    diktiert_saetze = []                        # (abschnitt-idx, zeilen-idx, satz)
    platziert = set()
    umgeschrieben = {}                          # RH43: diktierter Satz → Satz ohne Regionswort
    aktuell = None
    relevant = ergebnisrelevant_nb if alle_punkte else ergebnisrelevant
    an_neu = alle_punkte and ansage_ueberall_an(nb_kuerzel)   # kaiscribe-ws-regionswort-ergebnis-n1 (rg; kp aus)
    block = frozenset()                         # zuletzt angesagte Wirbelsäulen-Region (Gesamt-Wirbelsäule)
    vn_an = alle_punkte and wortlaut_an(nb_kuerzel)   # kaiscribe-wortlaut-antippen-n1
    if vn_an or an_neu:
        def relevant(x):
            if vn_an and vorlagen_normalsatz(x):
                return False
            return ergebnisrelevant_nb(x) or (an_neu and (funktion_auffaellig(x) or _ansage_einheit(x)))
    if alle_punkte and b.text.strip():
        _erg_schon_befund(teile, templates, ibl_saetze)
    rho = None                                  # n11 (RH73): diktiertes Rho-Ergebnis → Score (Rho-Regel am Ende)
    rho_folge = False
    weiter = None                               # n7: Abschnitt, den „Unauffälliger Befund.“ abgeschlossen hat
    benutzt = set()                             # n7: Abschnitte mit diktiertem Satz
    nb_saetze = _nb_saetze(b.text, alle_punkte)
    if alle_punkte and _NB_WEITER and _NB_ZUORDNEN:
        nb_saetze = _lk_zwei_regionen(nb_saetze, teile)
    alias = {}                                  # rh9 Ansage: Rest-Satz → diktierter Satz (für „umgeschrieben“)
    for s in nb_saetze:
        if not s:
            continue
        if alle_punkte and _NB_WEITER and teile:
            # kaiscribe-uebung-korrekturen-20261220-rh9 Nachtrag 2/3c/4 (RH12): Teilregion/Untersuchung ansagen
            an_ = ansage(s, teile, aktuell)
            if an_ is not None and an_neu:
                w_ = re.split(r"[.,:;]", s, maxsplit=1)[0]
                reg_ = cv.regionen(w_)
                k_ = [j for j, tt in enumerate(teile) if cv.regionen(tt["titel"]) & reg_]
                if len(k_) == 1:                # „LWS.“ → Lendenwirbelsäule (Kurzwort steht nicht im Titel)
                    an_ = (k_[0], an_[1])
                block = frozenset(reg_ & {"hws", "bws", "lws"})
            if an_ is not None:
                if an_[0] is not None:
                    aktuell, weiter = an_[0], None
                    benutzt.add(an_[0])
                if not an_[1]:
                    continue
                umgeschrieben[s] = an_[1]
                alias[an_[1]] = alias.get(s, s)
                s = an_[1]
        lk_rest = lk_kurzform(s) if alle_punkte and _NB_WEITER else None
        if lk_rest is not None:                 # kaiscribe-rh76-n2 Nachtrag 5.3: Kurzform → Lymphknoten-Titel + Gerüst
            k_ = [j for j, tt in enumerate(teile) if tt.get("lk_kurz") or _WEICHTEIL_SONO_TITEL.match(tt["titel"])]
            if len(k_) == 1:
                if not teile[k_[0]].get("lk_kurz"):
                    lk_geruest(teile[k_[0]])
                aktuell, weiter = k_[0], None
                benutzt.add(k_[0])
                if not lk_rest:
                    teile[k_[0]]["bestaetigt"] = True
                    continue
                umgeschrieben[s] = lk_rest
                s = lk_rest
        if alle_punkte and _NB_WEITER and _NB_RHO.match(_NB_ORDINAL.sub("", s).strip(" ,")):
            # n11 (Gutachter g7 RH73): „Opportunistisches Knochendichtescreening auffällig. Abklärung mittels DEXA
            # empfohlen.“ ist der Rho-Schlussbefund – nie im Becken-/Hüft-Befund. Wie im normalen Weg (rho_einfuegen +
            # rho_regel_anwenden, Regel rho-eine-regel): eigener Schluss-Teil nur bei LWS, sonst kein Rho-Text + Hinweis
            rho = br.rho_erkennen(s)[1] or rho or ""
            rho_folge = True
            continue
        if rho_folge and _NB_RHO_FOLGE.match(s.strip()):
            continue                            # „Abklärung mittels DEXA empfohlen.“ gehört zum Rho-Ergebnis
        rho_folge = False
        if alle_punkte and _NB_WEITER and weiter is not None and len(teile) > 1 and not _NB_ORDINAL.match(s) \
                and _nb_weiter_satz(s):
            # nur ein Befund (Pathologie) springt weiter – „Sonst unauffälliger Befund. Für … Stenosierung kein
            # Anhaltspunkt.“ gehört noch zur selben Untersuchung (RH49)
            # n7 (Gutachter g2 RH127/RH114/RH132): Diktat über mehrere Untersuchungen ohne Regionswort – „(Ansonsten)
            # unauffälliger Befund.“ schließt die Untersuchung ab; der nächste Satz ohne Region/„Zweitens“ gehört zur
            # nächsten noch nicht diktierten Untersuchung (vorher blieb alles in der ersten)
            frei = [j for j in range(len(teile)) if j not in benutzt]
            nxt = next((j for j in frei if j > weiter), frei[0] if frei else None)
            if nxt is not None:
                aktuell = nxt
        if alle_punkte and _NB_WEITER and not benutzt and re.search(r"beidseit", s, re.I) and _nb_nur_titel(s):
            _nb_titel_beidseits(teile, s)
        i, hat_kopf = _ziel_abschnitt(s, teile, aktuell, genau=alle_punkte)
        zurueck = _KEIN                         # n7: Inhalts-Sprung gilt nur für diesen Satz (aktuell bleibt)
        if alle_punkte and _NB_WEITER:          # rh9 Nachtrag 3b: Kombi Thorax + knöcherner Hemithorax
            i_tx = _thorax_kombi_ziel(s, teile, i)
            if i_tx != i:
                i, zurueck = i_tx, (aktuell if aktuell is not None else _KEIN)
        nf_punkt = False
        if alle_punkte and not hat_kopf and _NB_ZUORDNEN and _NB_WEITER:
            # n7 (Gutachter g2 RH90/RH66): rein sonographische Befunde (Bursitis, Gelenkerguss, Tophi, echoarm …) ohne
            # Regionswort gehören bei Röntgen + EINER Sonographie in die Sonographie
            if _NB_SONO_BEFUND.search(s) and (i is None or not _SONO_TITEL.search(teile[i]["titel"])):
                k = [j for j, tt in enumerate(teile) if _SONO_TITEL.search(tt["titel"])]
                if len(k) == 1 and k[0] != i:
                    i, zurueck = k[0], aktuell
        if alle_punkte and not hat_kopf and _NB_ZUORDNEN:
            for n_, (rx_s, rx_t) in enumerate(_NB_INHALT_TITEL):   # „Regelrechte Beinachse (HKA …)“ → Ganzbein
                if n_ >= 2 and (_NB_SONO_BEFUND.search(s) or (i is not None and _SONO_TITEL.search(teile[i]["titel"]))):
                    continue        # n8: Sono-Befund am MCP-Gelenk (Tophi) bleibt in der Sonographie
                if rx_s.search(s):
                    k = [j for j, tt in enumerate(teile) if rx_t.search(tt["titel"])]
                    if len(k) == 1:
                        if n_ and _NB_WEITER and k[0] != i:
                            zurueck = aktuell   # n7: Neuroforamen-Satz – der nächste Satz gehört wieder zu aktuell
                            nf_punkt = n_ == 1  # n8 (RH92): „Drittens kein Nachweis einer Neuroforamenstenose.“
                        i = k[0]
                    break
        if alle_punkte and _NB_ZUORDNEN and _NB_WEITER and _NB_LUNGE_SATZ.search(s) and not _NB_VERNEINT.search(s) \
                and any(re.search(r"hemithorax|rippe", tt["titel"], re.I) for tt in teile):
            k = [j for j, tt in enumerate(teile) if _NB_THORAX_TITEL.search(tt["titel"])]
            if len(k) == 1 and k[0] != i:
                i, zurueck = k[0], aktuell
        lk_k = [j for j, tt in enumerate(teile) if tt.get("lk_region") and re.search(tt["lk_region"][:5], s, re.I)]
        if alle_punkte and _NB_ZUORDNEN and _NB_WEITER and len(lk_k) == 1 and _NB_LK_REGION.search(s) \
                and not re.search(r"cervi|zervi", s, re.I):
            i, zurueck = lk_k[0], aktuell       # n11 (kp RH32): „… Lymphknoten inguinal.“ → Inguinal-Sonographie
        elif alle_punkte and not hat_kopf and _NB_ZUORDNEN and _NB_WEITER and i is not None and _NB_LK_REGION.search(s) \
                and _SONO_TITEL.search(teile[i]["titel"]) and not _NB_LK_TITEL.search(teile[i]["titel"]):
            # n9 (Gutachter g5 kp RH11): cervicale/axilläre/inguinale Lymphknoten gehören bei Abdomen + Weichteil-/
            # Lymphknoten-Sonographie in die Weichteil-Sonographie (nicht ins Abdomen)
            k = [j for j, tt in enumerate(teile) if _NB_LK_TITEL.search(tt["titel"])]
            if len(k) == 1:
                i, zurueck = k[0], aktuell
        if alle_punkte and not hat_kopf and _NB_ZUORDNEN and _NB_WEITER and _NB_RETRO.search(s) \
                and (i is None or not _NB_ABDOMEN_TITEL.search(teile[i]["titel"])):
            # n10 (Gutachter g6 RH10 04.12.): retroperitoneale/paraaortale/mesenteriale Befunde gehören bei Weichteil-/
            # Lymphknoten- + Abdomen-Sonographie ins Abdomen (der folgende Satz – Empfehlung – folgt dorthin)
            k = [j for j, tt in enumerate(teile) if _NB_ABDOMEN_TITEL.search(tt["titel"])]
            if len(k) == 1:
                i, zurueck = k[0], _KEIN
        if alle_punkte and not hat_kopf and _NB_WEITER and teile and getattr(cas, "dexa", None) and _NB_DEXA.search(s) \
                and not _NB_VERNEINT.search(s):
            # n7 (Gutachter g2 RH60): Kombi Röntgen + DEXA – das diktierte DEXA-Ergebnis („Osteoporose bei abgebauter
            # Mikroarchitektur. In Anlehnung an die Manitoba-Studie …“) gehört nicht in den Hüftbefund. Eigener Schluss-Teil
            # NUR mit Titel + Ergebnis (nie die DEXA-Vorlage mit [Wert_LWS], Ursula 23.11.2026 – die Messwerte fügt das Office ein)
            k = next((j for j, tt in enumerate(teile) if tt.get("dexa_teil")), None)
            if k is None:
                teile.append({"titel": "Osteodensitometrie", "zeilen": ["## Osteodensitometrie", "", "## Ergebnis"],
                              "dexa_teil": True})
                k = len(teile) - 1
            zz = teile[k]["zeilen"]
            r_ = s.strip() if s.strip().endswith((".", "!", "?")) else s.strip() + "."
            if zz[-1].startswith("## "):
                zz.append(r_)
            else:
                zz[-1] = zz[-1].rstrip() + " " + r_
            benutzt.add(k)
            diktiert_saetze.append(r_)
            continue
        if alle_punkte and not hat_kopf and _NB_WEITER and teile and _NB_BEINARTERIE.search(s) \
                and not any(re.search(r"arterie", tt["titel"], re.I) for tt in teile if not tt.get("arterien_teil")):
            # n10 (Gutachter g6 kp RH39): CAS „FD-Sono der Extremitätenarterien“ ohne Vorlage – der Beinarterien-Befund
            # landete in der Abdomen-Sonographie. Eigener Teil NUR mit Titel + Ergebnis (wie Georgs vidierter Befund)
            l_a = next((l for l in getattr(cas, "alle", []) or [] if not getattr(l, "vorlage", None)
                        and re.search(r"extremitätenarteri|beinarteri", getattr(l, "label", "") or "", re.I)), None)
            if l_a is not None:
                k = next((j for j, tt in enumerate(teile) if tt.get("arterien_teil")), None)
                if k is None:
                    sd = " beidseits" if re.search(r"beid|bds", (getattr(l_a, "seite", "") or "") + " "
                                                   + (getattr(l_a, "label", "") or ""), re.I) else \
                        (" " + l_a.seite if getattr(l_a, "seite", None) in ("rechts", "links") else "")
                    ti = "Farbcodierte Duplexsonographie der Beinarterien" + sd
                    teile.append({"titel": ti, "zeilen": ["## " + ti, "", "## Ergebnis"], "arterien_teil": True})
                    k = len(teile) - 1
                zz = teile[k]["zeilen"]
                r_ = _ohne_kopf(s).strip()
                r_ = r_ if r_.endswith((".", "!", "?")) else r_ + "."
                if zz[-1].startswith("## "):
                    zz.append(r_)
                else:
                    zz[-1] = zz[-1].rstrip() + " " + r_
                benutzt.add(k)
                diktiert_saetze.append(r_)
                continue
        if alle_punkte and not hat_kopf and _NB_WEITER and _nb_nur_titel(s) and _SONO_TITEL.search(s) \
                and cv.regionen(s):
            # n8 (Gutachter g3 RH114): „Sonographie der Kniegelenke beidseits.“ ohne eigene Vorlage – der allgemeine
            # Sonographie-Abschnitt bekommt den gesprochenen Titel (statt nur „Sonographie“), die Befunde folgen dort
            k = [j for j, tt in enumerate(teile) if re.fullmatch(r"sonographie", tt["titel"].strip(), re.I)]
            if len(k) == 1:
                neu_t = s.strip().rstrip(",.; ")
                teile[k[0]]["titel"] = neu_t
                teile[k[0]]["zeilen"][0] = "## " + neu_t
                aktuell, weiter = k[0], None
                continue
        if alle_punkte and not hat_kopf and _nb_nur_titel(s):
            # n6 (Gutachter g1 RH16/RH27/RH73): gesprochener Untersuchungstitel ohne eigenen Abschnitt („Röntgen des
            # Daumens beidseits in zwei Ebenen.“ – Gerüst hat „Hand“/„Finger“) ist kein Befundsatz → nicht in den Text
            hinweise.append(f"„{s[:50]}“ – gesprochener Titel ohne eigenen Abschnitt, nicht in den Befund übernommen")
            continue
        if i is None and alle_punkte and teile and _NB_ZUORDNEN:
            # kaiscribe-diagnose-beschreibung-n3 (Stufe 5, Georg „nichts Diktiertes verloren“): im Nur-Befund-Weg ordnet
            # am Ende keine KI zu – der Satz ging bisher ganz verloren. Jetzt: erster Abschnitt + Prüf-Hinweis.
            i = 0
            hinweise.append(f"„{s[:50]}“ – Abschnitt nicht klar, in „{teile[0]['titel'][:40]}“ eingefügt (bitte prüfen)")
        if i is None:
            if s not in hinweise:
                hinweise.append(f"„{s[:50]}“ – Abschnitt noch nicht klar (ordnet die KI am Ende zu)")
            continue
        aktuell = i if zurueck is _KEIN else zurueck
        benutzt.add(i)
        if alle_punkte and _NB_SCHLUSS.match(_NB_ORDINAL.sub("", _ohne_kopf(s)).strip(" ,")):
            weiter = i
        elif hat_kopf or _nb_weiter_satz(s):
            weiter = None
        rumpf = _ohne_kopf(s)
        if alle_punkte and hat_kopf and rumpf == s.strip():    # RH43: Regionswort steuert nur die Zuordnung
            rumpf = regionswort_weg(rumpf, teile[i]["titel"])
            if rumpf != s.strip():
                umgeschrieben[s] = rumpf
        if alle_punkte and _NB_WEITER:          # kaiscribe-rh76-n1: „radiokarpale linke Arthrose“ → ohne Seiten-Adjektiv
            r2, abw = seitenadjektiv_weg(rumpf, teile[i]["titel"])
            if r2 != rumpf:
                rumpf = r2
                umgeschrieben[s] = rumpf
                if abw:
                    hinweise.append(f"„{s[:50]}“ – Seite „{abw}“ weicht vom Titel ab, im Text weggelassen (bitte prüfen)")
        tausch = ""
        klass, text_wl = None, False            # text_wl: Georgs bestätigter Text aus „Alle Befunde“ (nur Übung) – immer ein Befund
        erg_wl = ""                             # kaiscribe-rh76-n1: eigener Ergebnis-Wortlaut (Tendinose/Kalk Röntgen)
        if alle_punkte and _NB_WEITER:
            tr = tendinose_roentgen(rumpf, teile[i]["titel"])
            if tr:
                rumpf, erg_wl, h_ = tr
                umgeschrieben[s] = rumpf
                if h_ and h_ not in hinweise:
                    hinweise.append(h_)
        if alle_punkte and _NB_WEITER and not erg_wl:   # rh9: Emphysem-Wortlaut / Beschreibung + Bewertung trennen
            klass = klassifikation_wortlaut(rumpf, teile[i]["titel"], [x for x in nb_saetze if x != s], nb_kuerzel)
            if klass:                           # kaiscribe-gelerntes-einbauen-n1: Typ → Beschreibung, Diagnose ins Ergebnis
                # kaiscribe-gelerntes-einbauen-n3: Wirbelsäule – das diktierte Wort sucht die Stelle (Höhe, HWS/LWS-Zeile,
                # Normalsätze), die Beschreibung ersetzt es erst am Ende des Schritts („Wirbelkörperkanten“ träfe sonst alles)
                tausch = klass["befund"] if klass.get("tausch") else ""
                rumpf, erg_wl = (rumpf if rumpf.endswith(".") else rumpf.rstrip(" ,;") + ".") if tausch else klass["befund"], klass["ergebnis"]
                umgeschrieben[s] = tausch or rumpf
                text_wl = klass["id"].startswith("text:")
        if alle_punkte and _NB_WEITER and not erg_wl and not text_wl:
            ew = emphysem_wortlaut(rumpf, teile[i]["titel"]) or befund_bewertung(rumpf, teile[i]["titel"])
            if ew:
                rumpf, erg_wl = ew
                umgeschrieben[s] = rumpf
        leber_echo = False
        if alle_punkte and _NB_WEITER and not erg_wl and not text_wl:   # kaiscribe-rh76-n2: Steatosis hepatis → Wortlaut-Beschreibung
            sw = steatose_wortlaut(rumpf, teile[i]["titel"])
            ww = None if sw else wirbelsaeule_wortlaut(rumpf, teile[i]["titel"])
            if ww:
                rumpf, erg_wl = ww
                if rumpf != (s.strip() if s.strip().endswith(".") else s.strip() + "."):
                    umgeschrieben[s] = rumpf
            if sw:
                rumpf, erg_wl = sw
                umgeschrieben[s] = rumpf
                leber_echo = True
        seite_erg = ""
        if alle_punkte:                         # n5: Phlebo „beider Beine“ – „Rechts …“/„Links …“ wählt die Seiten-Zeile
            seite_erg, rumpf, nur_seite = _bein_seite(teile[i], rumpf)
            if nur_seite:
                continue
            if hat_kopf and _nb_nur_titel(s):
                aktuell = i                     # n6 (RH120): langer gesprochener Titel („Kniegelenk links in 2 Ebenen
                continue                        # mit Patella-Defilee-Aufnahmen.“) wählt nur den Abschnitt
        if hat_kopf and len(s.rstrip(".").split()) <= 5 and not ergebnisrelevant(s) and not _nur_normal(s) \
                and ":" not in s and _nur_region(s):
            continue                            # nur der Regionsname („Kniegelenk.“) – wählt den Abschnitt
        # kaiscribe-diagnose-beschreibung-n3: „Intakte Knie-TEP in regelrechter Stellung.“ ist kein „Knie unauffällig“
        # (TEP/Prothese/Zustand nach … sind Befunde) – vorher verschwand der Satz ganz
        if alle_punkte and _NB_ORGAN and hat_kopf and not text_wl and _nur_normal(rumpf) and not relevant(rumpf) \
                and len(re.findall(r"[A-Za-zÄÖÜäöüß]{2,}", rumpf)) >= 4 and _organ_normal_wortlaut(teile[i], rumpf):
            diktiert_saetze.append(rumpf)       # n5 (RH83): „Das einschallbare Pankreas ist unauffällig.“ wörtlich statt
            teile[i]["bestaetigt"] = True       # „Das Pancreas sonomorphologisch unauffällig.“ (Georg: diktiert = wörtlich)
            continue
        if not text_wl and (hat_kopf and _nur_normal(rumpf) and not (alle_punkte and relevant(rumpf))) \
                or (alle_punkte and not text_wl and (_NB_NORMAL_SATZ.match(rumpf.strip()) or _nb_bestaetigung(rumpf))):
            teile[i]["bestaetigt"] = True       # „Knie unauffällig“: Normaltext bestätigt (nicht mehr grau)
            continue
        ord_n = None
        if alle_punkte:                         # georg-ergebnis-einfuegen auch im Nur-Befund-Weg: „Zweitens …“ → Punkt 2
            try:
                import befundfeld as _bf  # noqa: PLC0415
                ord_n, rest = _bf.ergebnis_ordinal(rumpf)
            except Exception:                   # noqa: BLE001
                ord_n = None
            if ord_n:
                rumpf = rest.strip()[:1].upper() + rest.strip()[1:]
                # n5 (RH123): „Zweitens im Übrigen unauffälliger Befund.“ bestätigt nur – kein Satz im Befund
                if _NB_NORMAL_SATZ.match(rumpf.strip()) or _nb_bestaetigung(rumpf) \
                        or (_NB_WEITER and _NB_SCHLUSS.match(rumpf.strip())):   # n7 (RH114): „Zweitens sonst keine
                    teile[i]["bestaetigt"] = True                                  # Auffälligkeiten.“
                    continue
        if alle_punkte and _NB_ORGAN and _NB_WEITER and not text_wl and not relevant(rumpf) and (
                not br.has_pathology(rumpf) or (vn_an and vorlagen_normalsatz(rumpf))):
            # n9 (Gutachter g5 kp RH81/RH80/RH6): diktierter Normalsatz – auch mit „Zweitens“ und ohne Regionswort –
            # ersetzt den Normalsatz desselben Organs/Gefäßes wörtlich (vorher standen beide nebeneinander)
            r_ = rumpf if rumpf.endswith((".", "!", "?")) else rumpf + "."
            teile[i]["_dikt"] = set(diktiert_saetze)
            if _nb_normal_ersatz(teile[i], r_) or ((_nur_normal(r_) or _organ_normal_aussage(r_))
                                                   and len(re.findall(r"[A-Za-zÄÖÜäöüß]{2,}", r_)) >= 3
                                                   and _organ_normal_wortlaut(teile[i], r_)):
                diktiert_saetze.append(r_)
                teile[i]["bestaetigt"] = True
                continue
        if alle_punkte and not relevant(rumpf):
            # n5 (RH56): wörtlich nachdiktierter Normalsatz, der schon im Abschnitt steht → nur bestätigt, nicht doppelt
            _vorh = {_norm(z[a_:e_]) for z in teile[i]["zeilen"][1:] for a_, e_ in br.saetze_mit_lage(z, ordinal=True)}
            if _norm(rumpf) in _vorh and _norm(rumpf) not in {_norm(x) for x in diktiert_saetze}:
                teile[i]["bestaetigt"] = True
                continue
        if not rumpf.endswith((".", "!", "?")):
            rumpf += "."
        t = teile[i]
        t["_dikt"] = set(diktiert_saetze)       # n5 (RH67): diktierte Sätze ersetzt keine Tabelle
        bef, erg = _rest_abschnitt(t)
        if alle_punkte and t.get("seite_akt"):
            bef = [zi for zi in bef if _SEITEN_ZEILE.match(t["zeilen"][zi]) and
                   _SEITEN_ZEILE.match(t["zeilen"][zi]).group(1).lower() == t["seite_akt"]] or bef
        if alle_punkte:
            bef = _marke_bef(t, bef, rumpf, block if an_neu else None)
        wid = [] if vn_an and vorlagen_normalsatz(rumpf) else br.widerspruch_befunde(rumpf)
        if erg_wl and _TEND_SKLEROSE.match(rumpf):  # kaiscribe-rh76-n1: Sklerose am Sehnenansatz ist örtlich – Mineralgehalt/
            wid = [w_ for w_ in wid if w_.get("id") != "sklerose"]   # Knochenstruktur-Normalsatz bleibt (Kortikalis fällt)
        ersetzt = bool(leber_echo and bef and _leber_echo_ersetzen(t, bef, rumpf))
        if klass and _uebungstexte_an() and any(rumpf in t["zeilen"][zi] for zi in bef):
            ersetzt = True                      # Erguss + Lipohämarthros: dieselbe Beschreibung steht schon da, nur das Ergebnis kommt dazu
        for zi in ([] if ersetzt else bef):
            z = t["zeilen"][zi]
            treffer = br.widerspruch_saetze(z, wid) if wid else []
            if alle_punkte and treffer:         # n5 (RH67): schon diktierte Sätze sind nie „Normalsatz“ zum Ersetzen
                treffer = _wid_treffer_nb(z, treffer, wid, diktiert_saetze)
            if treffer:
                weg_text = " ".join(z[a:e] for a, e, _ids in treffer)
                stuecke, pos = [], 0
                for n, (a, e, _ids) in enumerate(treffer):
                    stuecke.append(z[pos:a])
                    if n == len(treffer) - 1:   # an der Stelle des spezifischsten (letzten) Normalsatzes
                        stuecke.append(rumpf)
                        # wid-erguss (Skill, Georg): „Geringer Gelenkerguss. Ansonsten unauffällige Weichteile.“
                        # „Vermehrte weichteildichte Verschattung des Recessus suprapatellaris …“ (Georg 27.12.2026) = Erguss, kein Weichteil-Satz
                        if alle_punkte and re.search(r"weichteil", weg_text, re.I) and (
                                re.search(r"erguss", rumpf, re.I) and not re.search(r"weichteil", rumpf, re.I)
                                or _ERGUSS_KNIE.match(rumpf)):
                            stuecke.append(" Ansonsten unauffällige Weichteile.")
                    pos = e
                stuecke.append(z[pos:])
                neu_z = re.sub(r"[ \t]{2,}", " ", "".join(stuecke)).strip()
                mk_ = _MARKE.match(z) if alle_punkte else None
                if mk_ and not neu_z.startswith(mk_.group(0).strip()):
                    neu_z = mk_.group(0).strip() + " " + neu_z   # n6 (RH88): „Hüftgelenke:“-Marke bleibt
                t["zeilen"][zi] = neu_z
                ersetzt = True
                break
        if klass and klass["weg"] and bef:
            if klass.get("vorn") and any(re.search(klass["weg"][0], t["zeilen"][zi], re.I) for zi in bef):
                for zi in bef:                                   # Beschreibung an die Stelle des ERSTEN Normalsatzes
                    if rumpf in t["zeilen"][zi]:
                        t["zeilen"][zi] = re.sub(r"[ \t]{2,}", " ", t["zeilen"][zi].replace(rumpf, "", 1)).strip()
            ersetzt = _klass_normal_weg(t, bef, rumpf, klass["weg"], set(diktiert_saetze), bool(klass.get("vorn"))) or ersetzt
        if alle_punkte and wid and _NB_WEITER:
            _nb_geschwister_weg(teile, i, wid, diktiert_saetze + [rumpf])
        if ersetzt and alle_punkte and _NB_ORGAN and not br._VERLAUF.search(rumpf) \
                and re.search(r",|\bund\b", rumpf) and any(rumpf.strip() in t["zeilen"][zi] for zi in bef):
            # nur bei Aufzählungen („Omarthrose, …, und ACG-Arthrose“); Einzelsatz „Geringe AC-Gelenksarthrose.“ regelt
            # der Katalog/Regelsatz selbst (Soll RH43-ERGEBNIS-JE-UNTERSUCHUNG)
            # n6 (Gutachter g1 RH40): Katalog ersetzt „Gelenkspalt normal weit“ (Omarthrose) – weitere widersprechende
            # Normalsätze desselben Diktatsatzes („Das AC-Gelenk ist altersentsprechend“ neben ACG-Arthrose) fallen weg
            _nb_tabelle_ersetzen(t, bef, rumpf, nur_weg=True)
        if not ersetzt and alle_punkte and bef:
            ersetzt = _venen_ansonsten(t, bef, rumpf)
        if not ersetzt and alle_punkte and bef and _NB_ORGAN and not br._VERLAUF.search(rumpf):
            ersetzt = _prothese_normalsaetze(t, bef, rumpf)
            if not ersetzt:
                allg = _sono_allgemein_ersetzen(t, bef, rumpf, relevant)
                ersetzt = (_nb_tabelle_ersetzen(t, bef, rumpf, ansonsten=allg) or allg
                           or _organ_normalsatz_ersetzen(t, bef, rumpf))
        if alle_punkte and _NB_ORGAN and _NB_WEITER and bef:
            ersetzt = _organ_rest_weg(t, bef, rumpf, ersetzt, diktiert_saetze) or ersetzt
        if not ersetzt and alle_punkte and bef and br._VERLAUF.search(rumpf):
            # Regel 9: Voruntersuchungsvergleich OBEN im Befundtext (Ergebnis: 1. Punkt macht georg_2311)
            t["zeilen"][bef[0]] = rumpf + " " + t["zeilen"][bef[0]].lstrip()
            ersetzt = True
            if _NB_ORGAN:                       # n5 (RH123): „Verglichen … Adenomknoten“ – „Keine fokalen Läsionen“ fällt weg
                _nb_tabelle_ersetzen(t, bef, rumpf, nur_weg=True)
        if not ersetzt:
            if bef:
                letzte = bef[-1]
                if alle_punkte and len(bef) >= 2 and all(_weichteil_satz(t["zeilen"][letzte][x:y]) for x, y in
                                                         br.saetze_mit_lage(t["zeilen"][letzte], ordinal=True)) \
                        and not re.search(r"weichteil", rumpf, re.I):
                    letzte = bef[-2]            # Regel 6: Weichteil-Zeile bleibt die letzte
                t["zeilen"][letzte] = (_vor_weichteil_einfuegen(t["zeilen"][letzte], rumpf) if alle_punkte
                                       else t["zeilen"][letzte].rstrip() + " " + rumpf)
            else:
                nur_pz = next((k for k, z in enumerate(t["zeilen"]) if k and z.strip().startswith("⚠") and k not in erg), None)
                t["zeilen"].insert(1 if nur_pz is None else nur_pz, rumpf)
                if nur_pz is not None:          # Befundteil besteht nur aus Prüfzeilen: Satz davor, Zeilennummern neu
                    bef, erg = _rest_abschnitt(t)
        if alle_punkte and _NB_WEITER and bef:
            _weichteil_ansonsten(t, bef, rumpf)
            _schulter_normal(t, bef, rumpf)
            _tep_vorlage(t, bef, rumpf)
            _tep_status(t, bef, rumpf, diktiert_saetze)
            _fraktur_form_weg(t, bef, rumpf)
            _parailiacal_weg(t, bef, rumpf)
            _listhese_stellung(t, bef, rumpf)
            _dens_weg(t, bef, rumpf)
            _prothese_fremdkoerper(t, bef, rumpf)
            _nb_neg_thema(t, bef, rumpf)
        if alle_punkte and erg and not (relevant(rumpf) or wid) and ergebnisrelevant_nb_schwach(rumpf) \
                and not (klass and klass.get("normal_erg")) and not (vn_an and vorlagen_normalsatz(rumpf)):
            t.setdefault("schwach", []).append(rumpf)
        # kaiscribe-diagnose-beschreibung-n3: „Zweitens …“ ist ein ausdrücklicher Ergebnispunkt – auch ohne Stichwort
        # (z. B. „erosive Knochenveränderung“, „Gefäßsklerose“); vorher stand er nur im Befund
        ist_punkt = bool(erg_wl) or relevant(rumpf) or wid or (alle_punkte and ord_n and not _nur_normal(rumpf)
                                               and not re.match(r"(?:kein|keine|ohne|im übrigen|ansonsten)\b", rumpf, re.I))
        if ist_punkt and not erg_wl and not ord_n and verneint_nur_ort(rumpf):
            ist_punkt = False
        if alle_punkte and ord_n and nf_punkt and not t.get("erg_ersetzt"):
            ist_punkt = True                    # n8 (Gutachter g3 RH92): diktierter Neuroforamen-Punkt ist das Ergebnis
                                                # der Schräg-/Neuroforamenaufnahmen (statt „Regelrechte Darstellung der HWS.“)
        if alle_punkte and erg and t.get("erg_ersetzt") and _zugehoerig_anhaengen(t, rumpf):
            ist_punkt = False                   # georg-zusammengehoerig: Teil des Fraktur-Punkts, kein eigener
        if klass and klass.get("normal_erg"):   # kaiscribe-wortlaut-zehn-saetze-n1 (Georg 27.12.2026): „Pankreas … nicht
            ist_punkt = False                   # einsehbar.“ → „Unauffällig.“, solange sonst nichts Auffälliges diktiert ist
            if erg and not t.get("erg_ersetzt"):
                t["zeilen"][erg[0]] = erg_wl
        if text_wl and not erg_wl and klass.get("eigen"):
            ist_punkt = False                   # Ergebnis in „Alle Befunde“ selbst gelöscht: nur Beschreibung
        # kaiscribe-ergebnis-aufzaehlung-n1: Komma-Kette „in einer Wurst“ → je eigenständige Aussage ein Ergebnispunkt
        einh = [seite_erg + erg_wl] if erg_wl else (   # kaiscribe-rh76-n1: Tendinose/Kalk-Wortlaut fürs Ergebnis
            ergebnis_einheiten(seite_erg + _erg_satz(rumpf), listhesis=an_neu) if (aufzaehlen and alle_punkte and not ord_n)
            else [seite_erg + _erg_satz(rumpf)])
        if ist_punkt and erg and alle_punkte:   # n9 (kp RH11): Ergebnis-Sätze dieses Diktats je Abschnitt
            t.setdefault("pkt", []).extend((x, ord_n) for x in einh)
        if an_neu and ist_punkt and erg and not t.get("erg_ersetzt") and iblb_zeile(t["zeilen"][erg[0]], ibl_saetze) \
                and not _ibl_im_diktat(t["zeilen"][erg[0]], b.text):
            t["zeilen"].insert(erg[0], "")      # RH11: „Grenzwertige Überdachung …“ (HIPPO) steht zusätzlich zum Diktat
            erg = [erg[0]] + [x + 1 for x in erg]
        if ist_punkt and erg and not t.get("erg_ersetzt"):
            t["zeilen"][erg[0]] = einh[0] if alle_punkte else rumpf
            for zi in erg[1:]:
                if not iblb_zeile(t["zeilen"][zi], ibl_saetze):
                    t["zeilen"][zi] = ""
            t["erg_ersetzt"] = True
            t["erg_letzt"] = erg[0]
            for x in (einh[1:] if alle_punkte else []):
                t["erg_letzt"] += 1
                t["zeilen"].insert(t["erg_letzt"], x)
        elif alle_punkte and ist_punkt and erg and t.get("erg_ersetzt"):
            for x in einh:
                t["erg_letzt"] = t.get("erg_letzt", erg[0]) + 1
                t["zeilen"].insert(t["erg_letzt"], x)
        if tausch:
            for zi in _rest_abschnitt(t)[0]:
                if rumpf in t["zeilen"][zi]:
                    t["zeilen"][zi] = t["zeilen"][zi].replace(rumpf, tausch, 1)
                    rumpf = tausch
                    platziert.add(tausch)
                    break
        if ord_n and erg:
            t.setdefault("ord", []).append((rumpf, ord_n))
        diktiert_saetze.append(rumpf)
    for t in teile:                             # schwache Befundsätze nur, wenn sonst das Normal-Ergebnis bliebe
        if t.get("schwach") and not t.get("erg_ersetzt"):
            _, erg = _rest_abschnitt(t)
            if erg:
                schwach = [x for s_ in t["schwach"] for x in (ergebnis_einheiten(s_) if aufzaehlen else [s_])]
                t["zeilen"][erg[0]] = schwach[0]
                for zi in erg[1:]:
                    if not iblb_zeile(t["zeilen"][zi], ibl_saetze):
                        t["zeilen"][zi] = ""
                for k, satz in enumerate(schwach[1:], 1):
                    t["zeilen"].insert(erg[0] + k, satz)
                t["erg_ersetzt"] = True
    if alle_punkte and _NB_ORGAN and normalsatz:            # kaiscribe-normalsatz-raus-allgemein-n1 (rg + kp)
        hinweise += [h for h in normalsatz_raus(teile, diktiert_saetze) if h not in hinweise]
    if alle_punkte and _NB_ORGAN:
        _nb_systemisch(teile, diktiert_saetze)
    if alle_punkte and _NB_ORGAN and _NB_WEITER:
        _nb_folge_weg(teile, diktiert_saetze)
        _ganzbein_arthrose(teile, diktiert_saetze)
        if str(nb_kuerzel or "").strip().lower() != "kp":   # rh9 Nachtrag 1: rg (kp-Kompakt unverändert)
            _thorax_lunge_ordnen(teile, diktiert_saetze)   # kaiscribe-uebung-korrekturen-20261220-rh9
    for k_, v_ in list(alias.items()):          # rh9: Ansage-Rest → ursprünglicher diktierter Satz
        if k_ in umgeschrieben:
            umgeschrieben[v_] = umgeschrieben.pop(k_)
    for t in teile:
        if t.get("armvenen"):
            bef, _erg = _rest_abschnitt(t)
            dk = {_norm(x) for x in diktiert_saetze}
            for zi in bef:
                z = t["zeilen"][zi]
                t["zeilen"][zi] = " ".join(z[a:e].strip() for a, e in _organ_lage(z)     # „… o. B. Freie …“ = 2 Sätze
                                           if _norm(z[a:e]) in dk or not _BEINVENE_VORLAGE.search(z[a:e]))
    for t in teiles_mit_ord(teile):
        _, erg = _rest_abschnitt(t)
        erg = [k for k in erg if t["zeilen"][k].strip()]
        pkt = [x for x, _p in t.get("pkt", [])]
        for satz, n in t["ord"]:
            werte = [t["zeilen"][k] for k in erg]
            if satz not in werte:
                continue
            if pkt and pkt[0] == satz and all(w in pkt for w in werte):
                continue    # n9 (Gutachter g5 kp RH11): „Viertens …“ ist der ERSTE Punkt dieser Untersuchung (Zählung lief
                            # in einer anderen Untersuchung) – bleibt vorn statt hinter die Folgesätze zu rutschen
            werte.remove(satz)
            werte.insert(min(max(n, 1), len(werte) + 1) - 1, satz)
            for k, w in zip(erg, werte):
                t["zeilen"][k] = w
    intern_neu = "\n\n\n".join("\n".join(z for k, z in enumerate(t["zeilen"])
                                         if z or k == 0 or (k and t["zeilen"][k - 1].strip())).strip()
                               for t in teile).strip()
    intern_neu = re.sub(r"\n{4,}", "\n\n\n", intern_neu)
    if rho is not None and intern_neu:
        dexa = "gesperrt" if getattr(cas, "dexa", None) else "frei"
        intern_neu, grund = br.rho_regel_anwenden(br.rho_einfuegen(intern_neu, rho), dexa)
        if grund:
            hinweise.append(f"Rho: kein Rho-Text – {grund} (Rho-Regel)")
        else:                                   # kaiscribe-rho-osteopen-n1: „Osteopenischer Knochenaspekt“ dazu
            intern_neu = br.osteopen_ersetzen(intern_neu, b.text)[0]
    # kaiscribe-normalsatz-endgueltig-n1: Schlussschritt Normalsatz-Abgleich (auch die Live-Anzeige)
    # (Nur-Befund-Weg, alle_punkte: der Schritt läuft am Ende von nur_befund._rendern, nach dem Normalsatz-Ersetzen)
    if not alle_punkte:
        intern_neu, ns_h = normalsatz_abgleich(intern_neu, kuerzel, geschuetzt=diktiert_saetze, immer=bool(normalsatz))
        hinweise += [h for h in ns_h if h not in hinweise and not any(x.startswith("Normalsatz „") for x in hinweise)]
    text = ergebnis_anzeige(intern_neu, kuerzel)          # RH43: rg je Untersuchung, sonst (b)
    diktiert = []
    for s in diktiert_saetze:
        i = text.find(s)
        if i >= 0:
            diktiert.append((i, i + len(s)))
    bestaetigt_titel = {t["titel"] for t in teile if t.get("bestaetigt")}
    menge = normal_saetze(templates, intern)
    grau = [(a, e) for a, e in graue_stellen(text, menge) if not any(a < d2 and d1 < e for d1, d2 in diktiert)
            and _titel_an(text, a) not in bestaetigt_titel]
    if b.alles or b.rest:
        grau = []                               # alles bestätigt: nichts mehr „nur eingesetzt“
    return Live(text=text, diktiert=diktiert, grau=grau, hinweise=hinweise, befehl=b.name, intern=intern_neu,
                umgeschrieben=umgeschrieben, platziert=platziert)


def _ibl_im_diktat(zeile, diktat):
    """IB-Lab-Ergebnis („Geringgradige linkskonvexe Skoliose der BWS.“) mit dem Diktat schon gesagt („… skoliotische
    Fehlhaltung“)? Dann gewinnt der Arzt (kein zweiter Punkt)."""
    for rx in (r"skolio", r"coxarthros|koxarthros", r"gonarthros", r"überdachung|dysplas|pincer", r"fraktur", r"beinachse|varus|valgus",
               r"hallux"):
        if re.search(rx, zeile, re.I) and re.search(rx, diktat, re.I):
            return True
    return False


def iblb_zeile(z, ibl_saetze):
    return any(s and s in z for s in ibl_saetze or ())


def _titel_an(text, offset):
    """Titel des Abschnitts, in dem offset liegt (im Schluss-Ergebnis: "")."""
    vor = (text or "")[:offset].split("\n")
    for z in reversed(vor):
        s = z.strip()
        if s.lower().rstrip(":") == "## ergebnis":
            return ""
        if _ist_titel(s):
            return s[3:].strip()
    return ""


# ───────────────────────────── Team-Tagesliste (nie an Peter/Gruppe) ─────────────────────────────
TEAM_ORDNER_STANDARD = "X:\\KaiScribe\\Daten\\team"


def team_zeile(nr, text, rechner="", benutzer="", jetzt=None):
    """Eine Zeile der Team-Tagesliste (JSON) – ohne Patientendaten: Diktatnummer, Hinweis, PC, Kürzel, Zeit."""
    import datetime as _dt   # noqa: PLC0415
    import json as _json     # noqa: PLC0415
    t = jetzt or _dt.datetime.now()
    return _json.dumps({"zeit": t.strftime("%Y-%m-%d %H:%M:%S"), "nr": str(nr or ""), "hinweis": text,
                        "rechner": rechner, "kuerzel": benutzer, "quelle": "kaiscribe"}, ensure_ascii=False)


def team_schreiben(ordner, nr, zeilen, rechner="", benutzer="", jetzt=None):
    """Team-Hinweise (z. B. „Leistung bitte stornieren“) an team_<JJJJMMTT>.jsonl im Ordner anhängen. → Pfad oder None
    (Ordner fehlt → nichts; die Tagesliste liest das Team bzw. der Abend-Bericht)."""
    import datetime as _dt   # noqa: PLC0415
    import os as _os         # noqa: PLC0415
    if not zeilen or not ordner or not _os.path.isdir(ordner):
        return None
    t = jetzt or _dt.datetime.now()
    pfad = _os.path.join(ordner, f"team_{t.strftime('%Y%m%d')}.jsonl")
    with open(pfad, "a", encoding="utf-8") as f:
        for z in zeilen:
            f.write(team_zeile(nr, z, rechner, benutzer, t) + "\n")
    return pfad


# ───────────────────────────── Titel-Sprachbefehle (kaiscribe-rh76-n2, Georg 19.12.2026 Nachtrag 5.3, RH36) ─────────────────────────────
# „Titel: <Text>“ / „Überschrift <Text>“ setzt den Titel; „Ersetze/Streiche Weichteile [und ersetze] durch X“ und „statt
# Weichteile X“ wirken auch auf den Titel; „Nur Text“ = Abschnitt ohne Gerüst (nur Diktiertes); Kurzform „(Sonographie der)
# periphere(n) Lymphknotenstationen“ am Anfang eines Weichteil-Sono-Diktats → Titel „Sonographie der peripheren
# Lymphknotenstationen“ + Lymphknoten-Gerüst. KEINE Auto-Erkennung aus der Leistung – nur, was diktiert ist.
LK_TITEL = "Sonographie der peripheren Lymphknotenstationen"
# Gerüst = häufigster Ordi-Wortlaut der Jahresauswertung (133 echte Befunde mit diesem Titel, 12/2025–12/2026)
LK_BEFUND = ("Es zeigen sich mehrere normgroße, längsovalär konfigurierte Lymphknoten mit regelrechtem Fetthilus. "
             "Kein Hinweis auf das Vorliegen von pathologisch vermehrten oder suspekt konfigurierten Lymphknoten.")
LK_ERGEBNIS = "Unauffällige Sonographie der peripheren Lymphknotenstationen."
_LK_KURZ = re.compile(r"^(?:(?:die\s+)?sono(?:graphie|grafie)?\s+(?:der\s+)?)?periphere[nr]?\s+lymphknoten[\s-]*stationen?\b"
                      r"\s*(?:[:,.;]|doppelpunkt)?\s*", re.I)
_WEICHTEIL_SONO_TITEL = re.compile(r"^sonographie der weichteile\b", re.I)


def lk_kurzform(satz):
    """→ Rest des Satzes nach der Kurzform („Sonographie der peripheren Lymphknoten Stationen einzelne …“ → „Einzelne …“;
    "" = nur die Kurzform) oder None (keine Kurzform)."""
    s = " ".join((satz or "").split()).strip()
    m = _LK_KURZ.match(s)
    if not m:
        return None
    rest = s[m.end():].strip(" ,;:")
    if rest in (".", ""):
        return ""
    return rest[:1].upper() + rest[1:]


def lk_geruest(teil):
    """Abschnitt (aus _abschnitte) → Lymphknoten-Gerüst (Titel, Befund, Ergebnis), Rest des Abschnitts fällt weg."""
    teil["titel"] = LK_TITEL
    teil["zeilen"] = ["## " + LK_TITEL, "", "## Befund", LK_BEFUND, "", "## Ergebnis", LK_ERGEBNIS]
    teil["lk_kurz"] = True


def _teile_text(teile):
    return re.sub(r"\n{4,}", "\n\n\n", "\n\n\n".join("\n".join(t["zeilen"]).strip("\n") for t in teile)).strip()


def _anker_abschnitt(teile, anker):
    """Index des Abschnitts, in dessen Text der Anker-Satz steht (sonst None)."""
    if not anker:
        return None
    a = _norm(anker)
    k = [i for i, t in enumerate(teile) if a and a in _norm(" ".join(t["zeilen"][1:]))]
    return k[0] if len(k) == 1 else None


def titel_setzen(intern, text, anker=None):
    """„Titel: Sonographie der Halsweichteile“ → (intern, gesetzter Titel oder "" wenn kein Abschnitt eindeutig)."""
    t = " ".join((text or "").split()).strip(" .:,;")
    if not t:
        return intern, ""
    t = t[:1].upper() + t[1:]
    teile = _abschnitte(intern)
    teile_t = [i for i, x in enumerate(teile) if x["titel"]]
    if not teile_t:
        return intern, ""
    reg = cv.regionen(t)
    k = [i for i in teile_t if reg and cv.regionen(teile[i]["titel"]) & reg]
    i = k[0] if len(k) == 1 else _anker_abschnitt(teile, anker)
    if i is None and len(teile_t) == 1:
        i = teile_t[0]
    if i is None:
        return intern, ""
    teile[i]["zeilen"][0] = "## " + t
    return _teile_text(teile), t


def titel_wort_ersetzen(intern, alt, neu):
    """„Ersetze Weichteile durch periphere Lymphknotenstationen“: steht das Wort in GENAU einem Titel → dort ersetzt
    („Sonographie der Weichteile“ → „Sonographie der peripheren Lymphknotenstationen“). → (intern, neuer Titel oder "")."""
    alt = " ".join((alt or "").split()).strip(" .,:;")
    neu = " ".join((neu or "").split()).strip(" .,:;")
    if not alt or not neu:
        return intern, ""
    zeilen = (intern or "").split("\n")
    rx = re.compile(r"(?<![\wäöüß])" + re.escape(alt) + r"(?![\wäöüß])", re.I)
    k = [i for i, z in enumerate(zeilen) if _ist_titel(z) and rx.search(z)]
    if len(k) != 1:
        return intern, ""
    z = zeilen[k[0]]
    m = rx.search(z)
    vor = z[:m.start()]
    if re.search(r"\b(?:der|des)\s+$", vor):              # Genitiv: „der periphere Lymphknotenstationen“ → „peripheren“
        neu = re.sub(r"^([a-zäöüß]+)e\b(?=\s)", r"\1en", neu)
    if neu[:1].isupper() and vor.strip() and not vor.rstrip().endswith("##") and re.match(r"[a-zäöüß]+en\b", neu.lower()):
        neu = neu[:1].lower() + neu[1:]                     # Adjektiv mitten im Titel klein
    zeilen[k[0]] = z[:m.start()] + neu + z[m.end():]
    return "\n".join(zeilen), zeilen[k[0]].strip()[3:].strip()


def nur_text(intern, anker, diktiert, templates):
    """„Nur Text“: Abschnitt (der des Anker-Satzes, sonst der einzige) ohne Gerüst – Befund nur noch Diktiertes, Ergebnis
    ohne Normal-Ergebnis der Vorlage (leer → ohne „## Ergebnis“). → (intern, Titel oder "")."""
    teile = _abschnitte(intern)
    i = _anker_abschnitt(teile, anker)
    if i is None and len(teile) == 1:
        i = 0
    if i is None:
        return intern, ""
    normal = set(normal_saetze(templates))
    for q in (LK_BEFUND, LK_ERGEBNIS):
        normal |= {_norm(q[a:e]) for a, e in br.saetze_mit_lage(q)}
    dikt = {_norm(d) for d in diktiert or () if _norm(d)}
    t = teile[i]
    neu, sek = [t["zeilen"][0]], None
    for z in t["zeilen"][1:]:
        s = z.strip().lower().rstrip(":")
        if s in ("## befund", "## ergebnis"):
            sek = s
            neu.append(z)
            continue
        if not z.strip() or z.strip().startswith("## ") or z.strip().startswith("⚠"):
            neu.append(z)
            continue
        behalten = []
        for a, e in br.saetze_mit_lage(z, ordinal=True):
            x = z[a:e].strip()
            n = _norm(re.sub(r"^\d+\.\s+", "", x))
            if n in dikt or any(n and (n in d or d in n) for d in dikt) or (sek == "## ergebnis" and n not in normal):
                behalten.append(x)
        if behalten:
            neu.append(" ".join(behalten))
    # leere Ergebnis-Überschrift weg
    while neu and not neu[-1].strip():
        neu.pop()
    if neu and neu[-1].strip().lower().rstrip(":") == "## ergebnis":
        neu.pop()
        while neu and not neu[-1].strip():
            neu.pop()
    t["zeilen"] = neu
    return _teile_text(teile), t["titel"]
