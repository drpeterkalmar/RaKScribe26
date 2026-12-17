"""Nachbefund / vergessene Leistung (Konzept §16, Georg 16./17.12.2026 „Unbedingt bauen“, Job kaiscribe-nachbefund-n1).

Anlass: RH53 (15.12.: HWS + Foramina fertig befundet, BWS vergessen) und RH75 (17.12.: Ellbogen-Sono schon diktiert,
Röntgen Ellbogen fehlt) – KaiScribe baute das Gerüst trotzdem aus ALLEN Leistungen des Auftrags (inkl. Normaltext der
schon befundeten), EOL schickte alles noch einmal.

Soll:
  1. Beim Öffnen prüft die Brücke in der CAS-Datenbank (NUR SELECT), welche Untersuchungen des Eintrags schon einen Befund
     haben (eigener Brief des Besuchs, auch von anderen Arzt-Kürzeln, auch SpeechMagic; dazu ein schon abgelegter, noch
     nicht geschriebener KaiScribe-Text). Sie schickt im cas_leistungen-File das Feld „befundstand“ (unten). Das Gerüst
     entsteht NUR aus den offenen Leistungen – an EINER Stelle: cas_auftrag.leistungen_aufbereiten (EXE über Kanal, Übung
     und Paritäts-Gate mit derselben Funktion der Fassung).
  2. Hinweisleiste (nie Befundtext): „<Leistung> bereits befundet am <Datum> (<Kürzel>)“ je befundeter Leistung.
  3. EOL schickt damit nur den Nachtrag; „fertig“ trägt zusätzlich {"nachbefund": {"befundet": [...], "offen": [...]}}
     (ältere Brücken übergehen das Feld). Die Brücke hängt den Nachtrag an den vorhandenen Befund (Brücke 2.3.0 /
     Formatierer rakscribe_nachtragen) – sie überschreibt und dupliziert nie.
  4. „<Region> nicht durchgeführt“ auf eine schon befundete Leistung → gesperrt (kein Team-Storno), Hinweis
     „<Leistung>: bereits befundet – nicht storniert“ (normalgeruest.befehle).
  5. Alle Leistungen schon befundet → Hinweis „Alle Leistungen bereits befundet“, kein Gerüst; „Befund kopieren“ bleibt.
  6. Befundstand nicht prüfbar (CAS-Datenbank nicht erreichbar, Zuordnung unklar) → volles Gerüst wie bisher + Hinweis
     „Befundstand nicht prüfbar – bereits Befundetes bitte löschen“.
Ältere Brücke (kein Feld „befundstand“) → alles bit-gleich wie bisher, ohne Hinweis. Schalter: config.ini NACHBEFUND = aus.

Feld „befundstand“ der Brücke (cas_leistungen_<id>.json; alle Teile optional, unbekannte Felder egal):
  {"pruefbar": true|false, "grund": "<warum nicht prüfbar>",
   "befunde": [{"titel": ["<Überschrift einer Untersuchung im vorhandenen Befund>", …], "text": true,
                "datum": "JJJJ-MM-TT", "kuerzel": "kp", "quelle": "cas"|"kaiscribe"}]}
  und/oder je Leistung direkt: leistungen[i]["befundet"] = {"datum": …, "kuerzel": …} (gewinnt immer).
Nur Überschriften (Titel) und Datum/Kürzel wandern – nie der Befundtext.

Zuordnung Titel → Leistung (ohne Modell, deterministisch): gleiche Region (cas_vorlagen.regionen), Modalität und Seite
dürfen sich nicht widersprechen (Ellbogen-Sono ≠ Ellbogen-Röntgen), Punkte für gleiche Modalität/Seite und gemeinsame
Wörter mit CAS-Text/Vorlage (Foramina ≠ HWS in 2 Ebenen); jede Leistung höchstens einmal, Gleichstand = unklar. Ein Titel
mit mehreren Regionen („Becken und Hüfte“) deckt alle seine Leistungen. Befund ohne Überschrift bei genau einer
Untersuchung = diese. Befund mit Text, aber keine Überschrift passt → unklar (Hinweis 6, volles Gerüst).
Tests: tests/offline/test_nachbefund.py, Soll-Fälle NBF-* (tests/regel_register/soll_faelle.json).
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import List, Optional

import cas_vorlagen as cv

# Schalter je Befunder-Kürzel (Georg 17.12.2026 14:00: „jeder Teil hinter Schalter, rg an / kp aus“): config.ini
# NACHBEFUND = rg (Standard) | kp, rg | alle | aus. RaKScribe/Übung setzen die Liste beim Start; „*“ = alle Kürzel.
AN = ["rg"]


def an_fuer(kuerzel, liste=None):
    """Nachbefund-Filter für dieses Befunder-Kürzel an? (liste None → Modul-Schalter AN; bool wie früher erlaubt)."""
    liste = AN if liste is None else liste
    if isinstance(liste, bool):
        return liste
    ks = [str(k).strip().lower() for k in liste or []]
    return "*" in ks or str(kuerzel or "").strip().lower() in ks

HINWEIS_BEFUNDET = "{label} bereits befundet am {datum} ({kuerzel})"
HINWEIS_ALLE = "Alle Leistungen bereits befundet"
HINWEIS_NICHT_PRUEFBAR = "Befundstand nicht prüfbar – bereits Befundetes bitte löschen"
HINWEIS_GESPERRT = "{label}: bereits befundet – nicht storniert"

# Überschriften, die keine Untersuchung sind (Gliederung, Zusätze)
_KEIN_TITEL = re.compile(r"^(?:befund|befunde|ergebnis|ergebnisse|beurteilung|anmerkung|nebenbefund\w*|empfehlung|"
                         r"anamnese|fragestellung|klinik|technik|vorbefund\w*|opportunistisch\w*.*|"
                         r"knochendichte\w*\s*\(opportunistisch\).*)$", re.I)
_WORT = re.compile(r"[a-zäöüß]{3,}|\d+", re.I)
_STOPP = {"der", "die", "das", "des", "dem", "den", "und", "mit", "von", "ohne", "bei", "zur", "zum", "ein", "eine",
          "rechts", "links", "beidseits", "beidseitig", "bds", "rechte", "linke", "rechten", "linken", "rechter",
          "linker", "re", "li", "seitl", "seitlich", "ebenen", "ebene", "aufnahme", "aufnahmen", "röntgen", "roentgen",
          "sonographie", "sonografie", "sono", "ultraschall", "gelenk", "gelenks", "gelenkes", "stand", "liegend"}
_SEITE_RE = re.compile(r"(?<![\wäöüß])(rechts|links|re\.|li\.|rechte[rsnm]?|linke[rsnm]?|bds\.?|beidseit\w*|"
                       r"bilateral\w*)(?![\wäöüß])", re.I)


@dataclass
class Befundet:
    leistung: dict
    label: str
    datum: str = ""
    kuerzel: str = ""
    titel: str = ""             # zugeordnete Überschrift (nur intern, Protokoll: nie)

    def hinweis(self):
        d = datum_text(self.datum)
        t = self.label + " bereits befundet" + (f" am {d}" if d else "")
        return t + (f" ({self.kuerzel})" if self.kuerzel else "")


@dataclass
class Stand:
    pruefbar: Optional[bool] = None          # None = ältere Brücke (kein Feld) → wie bisher, kein Hinweis
    alle: List[dict] = field(default_factory=list)
    offen: List[dict] = field(default_factory=list)
    befundet: List[Befundet] = field(default_factory=list)
    unklar: bool = False
    grund: str = ""

    @property
    def aktiv(self):
        """Gerüst wird gefiltert (mindestens eine Leistung sicher befundet)."""
        return bool(self.pruefbar) and not self.unklar and bool(self.befundet)

    @property
    def alle_befundet(self):
        return self.aktiv and not any(untersuchung(l) for l in self.offen)

    def hinweise(self):
        if self.pruefbar is None:
            return []
        if self.pruefbar is False or self.unklar:
            return [HINWEIS_NICHT_PRUEFBAR]
        out = [b.hinweis() for b in self.befundet]
        if self.alle_befundet:
            out.append(HINWEIS_ALLE)
        return out

    def eol_extra(self):
        """Block für die fertig-Antwort an die Brücke (nur wenn gefiltert wurde)."""
        if not self.aktiv:
            return None
        return {"befundet": [str(b.leistung.get("kurz") or "") for b in self.befundet],
                "offen": [str(l.get("kurz") or "") for l in self.offen if untersuchung(l)]}

    def protokoll(self):
        if self.pruefbar is None:
            return "kein Befundstand (ältere Brücke)"
        if self.pruefbar is False:
            return "nicht prüfbar" + (f" ({self.grund})" if self.grund else "")
        if self.unklar:
            return "unklar" + (f" ({self.grund})" if self.grund else "")
        return (f"{len(self.befundet)} befundet ({', '.join(str(b.leistung.get('kurz') or '?') for b in self.befundet)}), "
                f"{sum(1 for l in self.offen if untersuchung(l))} offen" if self.befundet else "nichts befundet")


class Offene(list):
    """Liste der offenen CAS-Leistungen (dicts der Brücke) mit dem Befundstand als Attribut .nachbefund – überall dort,
    wo bisher die Leistungsliste lief (a.leistungen); CasHinweis liest daraus die befundeten (Sperre, Hinweise)."""
    nachbefund: Optional[Stand] = None


def datum_text(d):
    """„2026-12-15“ / „2026-12-15 10:31:00“ → „15.12.2026“; sonst wie gegeben."""
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", str(d or "").strip())
    return f"{m.group(3)}.{m.group(2)}.{m.group(1)}" if m else str(d or "").strip()


def untersuchung(l):
    """Leistung, die eine Untersuchung ist (kein Abrechnungsposten, keine DEXA – die macht der Roboter)."""
    return isinstance(l, dict) and not l.get("ohne_vorlage") and not cv.ist_dexa(l, l.get("vorlage"))


def _label(l):
    return cv.label(l.get("text"), l.get("kurz"), _modalitaet(l))


def _modalitaet(l):
    m = str(l.get("modalitaet") or "").strip()
    if m:
        return m
    v = str(l.get("vorlage") or "").lower()
    if re.search(r"sono|ultraschall|duplex|varizen", v + " " + str(l.get("text") or "").lower()):
        return "Sono"
    return None


def _seite(text):
    m = _SEITE_RE.search(text or "")
    if not m:
        return ""
    s = m.group(1).lower()
    if s.startswith(("re", "rechte")):
        return "rechts"
    if s.startswith(("li", "linke")):
        return "links"
    return "beidseits"


def _norm(t):
    t = (t or "").replace("**", "").strip().rstrip(":").casefold()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss"), ("sonografie", "sonographie")):
        t = t.replace(a, b)
    return "".join(ch for ch in t if ch.isalnum())


def _worte(t):
    return {w.casefold() for w in _WORT.findall((t or "").replace("_", " ")) if w.casefold() not in _STOPP}


def ist_titel(t):
    t = " ".join(str(t or "").replace("**", "").split()).strip(" :#")
    return bool(t) and not _KEIN_TITEL.match(t) and len(t) <= 160


@dataclass
class _L:
    d: dict
    reg: set
    mod: Optional[str]
    seite: str
    worte: set
    normen: set


def _l_info(l):
    text = str(l.get("text") or "")
    v = str(l.get("vorlage") or "").replace("_", " ")
    reg = cv.regionen(text + " " + v)
    seite = str(l.get("seite") or "") or cv.seite_aus_text(text) or ""
    normen = {_norm(x) for x in (text, v, _label(l)) if _norm(x)}
    normen |= {_norm(_SEITE_RE.sub(" ", x)) for x in (text, v) if _norm(_SEITE_RE.sub(" ", x))}
    return _L(d=l, reg=reg, mod=_modalitaet(l), seite=seite, worte=_worte(text + " " + v), normen=normen)


def _punkte(titel, li):
    """Passung Überschrift ↔ Leistung: None = passt nicht, sonst Punkte (höher = genauer)."""
    t_reg = cv.regionen(titel)
    if not (t_reg & li.reg):
        return None
    t_mod = cv.modalitaet_text(titel)
    if t_mod and li.mod and t_mod != li.mod:
        return None
    if not t_mod and li.mod == "Sono" and not re.search(r"sono|ultraschall|duplex|doppler|echo", titel, re.I):
        # Überschrift ohne Modalitätswort: CAS-/SpeechMagic-Röntgentitel nennen sie oft nicht, Sono-Titel fast immer
        return None
    t_seite = _seite(titel)
    if t_seite and li.seite and t_seite != li.seite:
        return None
    p = 10
    if t_mod and li.mod == t_mod:
        p += 5
    if t_seite and li.seite == t_seite:
        p += 3
    n = _norm(titel)
    n_ohne = _norm(_SEITE_RE.sub(" ", titel))
    if n in li.normen or n_ohne in li.normen:
        p += 100
    tw = _worte(titel)
    if tw:
        gemeinsam = len(tw & li.worte)
        p += 40 * gemeinsam / max(len(tw | li.worte), 1)
        # Wörter des Titels, die die Leistung nicht kennt und die eine andere Untersuchung kennzeichnen (Foramina)
        p -= 4 * len({w for w in tw - li.worte if not cv.regionen(w)})
    return p


def zuordnen(leistungen, titel_liste):
    """[(titel, [Leistungs-dicts])] und unklare Titel. Jede Leistung höchstens einmal; Gleichstand → unklar."""
    infos = [_l_info(l) for l in leistungen if untersuchung(l)]
    titel = [t for t in titel_liste if ist_titel(t)]
    paare = []
    for i, t in enumerate(titel):
        for j, li in enumerate(infos):
            p = _punkte(t, li)
            if p is not None:
                paare.append((p, i, j))
    paare.sort(key=lambda x: (-x[0], x[1], x[2]))
    frei_l = set(range(len(infos)))
    zu = {}
    unklar, unklar_i = [], set()
    erledigt = set()
    for p, i, j in paare:
        if i in erledigt or j not in frei_l:
            continue
        gleich = [jj for pp, ii, jj in paare if ii == i and jj in frei_l and jj != j and abs(pp - p) < 1e-9]
        t_reg = cv.regionen(titel[i])
        if gleich and len(t_reg) >= 2 and all(infos[x].reg and infos[x].reg <= t_reg for x in [j] + gleich):
            zu[i] = [j] + gleich                 # „Becken und Hüften“: ein Titel, mehrere Untersuchungen
            frei_l -= set(zu[i])
            erledigt.add(i)
            continue
        if gleich:
            unklar.append(titel[i])
            unklar_i.add(i)
            erledigt.add(i)
            continue
        zu[i] = [j]
        frei_l.discard(j)
        erledigt.add(i)
    # Titel mit mehreren Regionen („Becken und Hüften“, „HWS und BWS“): alle ihre freien Leistungen dazu
    for i, t in enumerate(titel):
        t_reg = cv.regionen(t)
        if len(t_reg) < 2 or i in unklar_i:
            continue
        for j in sorted(frei_l):
            li = infos[j]
            if li.reg and li.reg <= t_reg and _punkte(t, li) is not None:
                zu.setdefault(i, []).append(j)
                frei_l.discard(j)
    return [(titel[i], [infos[j].d for j in js]) for i, js in sorted(zu.items())], unklar


def stand(leistungen, befundstand, an=None, kuerzel=None):
    """Leistungen (dicts der Brücke) + Feld „befundstand“ → Stand. an=None → Modul-Schalter AN für das Kürzel
    (Befunder des Auftrags); an=True/False erzwingt."""
    alle = [l for l in leistungen or [] if isinstance(l, dict)]
    s = Stand(alle=list(alle), offen=list(alle))
    if not (an_fuer(kuerzel) if an is None else an):
        return s
    direkt = [l for l in alle if isinstance(l.get("befundet"), dict)]
    if not isinstance(befundstand, dict) and not direkt:
        return s                                          # ältere Brücke: wie bisher
    bs = befundstand if isinstance(befundstand, dict) else {}
    if bs.get("pruefbar") is False and not direkt:
        s.pruefbar, s.grund = False, str(bs.get("grund") or "")
        return s
    s.pruefbar = True
    unters = [l for l in alle if untersuchung(l)]
    befundet = {}                                         # id(leistung) → Befundet
    for l in direkt:
        b = l["befundet"]
        befundet[id(l)] = Befundet(leistung=l, label=_label(l), datum=str(b.get("datum") or ""),
                                   kuerzel=str(b.get("kuerzel") or ""))
    offene_unters = [l for l in unters if id(l) not in befundet]
    for e in bs.get("befunde") or []:
        if not isinstance(e, dict):
            continue
        titel = [str(t) for t in e.get("titel") or [] if str(t or "").strip()]
        hat_text = bool(e.get("text", True))
        datum, kz = str(e.get("datum") or ""), str(e.get("kuerzel") or "")
        gueltig = [t for t in titel if ist_titel(t)]
        if not gueltig:
            if not hat_text:
                continue
            if len(unters) == 1 and offene_unters:        # ein Befund ohne Überschrift, eine Untersuchung → diese
                l = offene_unters[0]
                befundet[id(l)] = Befundet(leistung=l, label=_label(l), datum=datum, kuerzel=kz)
                offene_unters = []
                continue
            s.unklar, s.grund = True, "Befund ohne Überschrift bei mehreren Untersuchungen"
            continue
        zu, unklar = zuordnen(offene_unters, gueltig)
        if unklar:
            s.unklar, s.grund = True, f"{len(unklar)} Überschrift(en) mehrdeutig"
        if not zu:
            if len(unters) == 1 and offene_unters and hat_text:
                l = offene_unters[0]                     # eine Untersuchung, Titel anders formuliert → diese
                befundet[id(l)] = Befundet(leistung=l, label=_label(l), datum=datum, kuerzel=kz, titel=gueltig[0])
                offene_unters = []
                continue
            s.unklar, s.grund = True, "keine Überschrift passt zu einer Leistung"
            continue
        for t, ls in zu:
            for l in ls:
                befundet[id(l)] = Befundet(leistung=l, label=_label(l), datum=datum, kuerzel=kz, titel=t)
        offene_unters = [l for l in offene_unters if id(l) not in befundet]
    if s.unklar:
        s.befundet = []
        return s
    s.befundet = [befundet[id(l)] for l in alle if id(l) in befundet]
    if s.befundet:
        s.offen = [l for l in alle if id(l) not in befundet]
    return s


def offene(leistungen, befundstand, an=None, kuerzel=None):
    """→ Offene (Liste der offenen Leistungen mit .nachbefund); ohne Befundstand/ältere Brücke/Schalter aus: alle
    (bit-gleich)."""
    s = stand(leistungen, befundstand, an, kuerzel)
    out = Offene(s.offen if s.aktiv else s.alle)
    out.nachbefund = s
    return out


def stand_von(x):
    """Stand aus einer Offene-Liste oder einem CasHinweis (sonst None)."""
    return getattr(x, "nachbefund", None)


# ── IB Lab: Bausteine befundeter Leistungen fallen weg ─────────────────────────────────────────────────────────────
_MODUL_REGION = {"frog": {"fuss"}, "lama": {"unterschenkel", "knie", "huefte"}, "hippo": {"becken", "huefte"},
                 "koala": {"knie"}, "squirrel": {"hws", "bws", "lws"}, "panda": {"hand"}}


def _ziffer(x):
    try:
        z = x.get("ziffer")
        return int(z) if z is not None and str(z).strip() != "" else None
    except (TypeError, ValueError):
        return None


def ibl_filtern(liste, st):
    """IB-Lab-Bausteine (dicts der Brücke): Bausteine, die zu einer schon befundeten Leistung gehören, fallen weg (Ziffer
    bzw. Accession exakt; ohne Ziffer: Modul-Region nur bei befundeten, bei keiner offenen Leistung). Rho bleibt."""
    if liste is None or st is None or not st.aktiv:
        return liste
    bef = [b.leistung for b in st.befundet]
    offen = [l for l in st.offen if untersuchung(l)]
    bef_z = {_ziffer(l) for l in bef} - {None}
    bef_acc = {str(l.get("accession") or "") for l in bef} - {""}
    offen_z = {_ziffer(l) for l in offen} - {None}
    out = []
    for b in liste:
        if not isinstance(b, dict):
            out.append(b)
            continue
        z = _ziffer(b)
        acc = str(b.get("accno") or b.get("accession") or "")
        if (z is not None and z in bef_z and z not in offen_z) or (acc and acc in bef_acc):
            continue
        reg = _MODUL_REGION.get(str(b.get("modul") or "").lower())
        if z is None and not acc and reg:
            bei_bef = any(cv.regionen(str(l.get("text") or "") + " " + str(l.get("vorlage") or "").replace("_", " "))
                          & reg for l in bef)
            bei_offen = any(cv.regionen(str(l.get("text") or "") + " " + str(l.get("vorlage") or "").replace("_", " "))
                            & reg for l in offen)
            if bei_bef and not bei_offen:
                continue
        out.append(b)
    return out


# ── Abschnitte befundeter Untersuchungen aus einem Gerüst/Vorschlag (Senf/IB Lab bringen sie sonst zurück) ────────
def abschnitte_filtern(text, st):
    """Markdown mit „## <Titel>“-Abschnitten: Abschnitte, deren Überschrift eindeutig zu einer schon befundeten (und zu
    keiner offenen) Leistung passt, fallen weg. Ohne aktiven Befundstand: Text unverändert."""
    if not text or st is None or not st.aktiv:
        return text
    zeilen = text.split("\n")
    teile, akt = [], None
    for z in zeilen:
        k = z.strip()
        if k.startswith("## ") and ist_titel(k[3:]):
            akt = {"titel": k[3:].strip(), "zeilen": [z]}
            teile.append(akt)
        elif akt is not None:
            akt["zeilen"].append(z)
        else:
            teile.append({"titel": None, "zeilen": [z]})
    bef = [_l_info(b.leistung) for b in st.befundet]
    offen = [_l_info(l) for l in st.offen if untersuchung(l)]
    out = []
    weg = False
    for t in teile:
        if t["titel"]:
            pb = max((p for p in (_punkte(t["titel"], li) for li in bef) if p is not None), default=None)
            po = max((p for p in (_punkte(t["titel"], li) for li in offen) if p is not None), default=None)
            weg = pb is not None and (po is None or pb > po)
            if weg:
                continue
        elif weg:
            continue
        out.extend(t["zeilen"])
    neu = "\n".join(out)
    return re.sub(r"\n{3,}", "\n\n", neu).strip("\n") if neu != text else text


def gesperrt(region_text, cas):
    """„<Region> nicht durchgeführt“: passt die Region zu keiner offenen, aber zu einer befundeten Leistung → Hinweis
    „<Leistung>: bereits befundet – nicht storniert“, sonst None."""
    st = stand_von(cas)
    if st is None or not st.aktiv:
        return None
    reg = cv.regionen(region_text)
    if not reg:
        return None
    seite = cv.seite_aus_text(region_text) or _seite(region_text)
    mod = cv.modalitaet_text(region_text)
    for b in st.befundet:
        li = _l_info(b.leistung)
        if (li.reg & reg) and (not seite or not li.seite or li.seite == seite) and (not mod or not li.mod or li.mod == mod):
            return HINWEIS_GESPERRT.format(label=b.label)
    return None
