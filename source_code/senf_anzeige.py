"""Opus-Senf als schreibgeschützter Hinweis im KaiScribe-Fenster (kaiscribe-senf-anzeige-n1, Peter 20.11.2026) — ohne
Tk/Windows importierbar und testbar.

Peter (Kürzel kp) sieht beim Öffnen eines CAS-Diktats, was der Opus-Senf zur Untersuchung gefunden hat. Die Ablage
schreibt die VM (ris-mods opus_senf 1.7.0, Job opus-senf-n8-ablage): X:\\RaKScribe\\Daten\\senf\\<Diktatnummer>.json
{v, nr, status: laeuft|fertig|fehler|uebersprungen, zeit, befund: auffaellig|unauffaellig|nicht_beurteilbar,
 zeilen: ["RH xx · Untersuchung · Pathologie", …], weitere_laufen, eintraege: […]}.

Harte Regeln (Peter 19./20.11.):
- KaiScribe liest die Ablage NUR (kein Schreiben, kein Löschen).
- Der Senf landet NIE von selbst in Befund, Diktat, EOL-Datei oder Zwischenablage. Das Feld ist ein eigenes Widget;
  kopiert wird nur auf Peters Aktion (Markieren + Strg+C bzw. Knopf „Kopieren“).
- Nur Kürzel aus SENF_ANZEIGE (Standard kp). rg und andere sehen nichts.
- Lesen im Hintergrund-Thread, Frist ≤ 1 s; kein Netz/keine Ablage → Feld aus, Diktieren wird nie verzögert.
"""
import json
import os
import re
import threading

import umzug as _umzug

# Die VM schreibt in den alten Ordner auf X: (ris-mods opus_senf 1.7.0); Name aus umzug (ALT), damit es eine Quelle gibt
SENF_ORDNER_STANDARD = "X:\\" + _umzug.ALT + "\\Daten\\senf"
SENF_ANZEIGE_STANDARD = ("kp",)
LESE_FRIST_S = 1.0          # länger → wie „keine Ablage“ (Feld aus), der Thread darf im Hintergrund weiterhängen
NACHLADEN_S = 5             # solange „läuft“ bzw. noch keine Datei: alle 5 s (kaiscribe-sm-waechter-bleibt-n1, vorher
                            # 15 s: RH 20 am 23.11. kam der Senf 8 s vor EOL und wurde knapp verpasst)
NACHLADEN_MAX_S = 600       # … höchstens 10 min nach dem Öffnen
NACH_FERTIG_S = 15          # opus-senf-abgleich-ibl-vara-n1-einspielen: auch nach „fertig“ weiterlesen (IB Lab/Vara kommt später,
NACH_FERTIG_MAX_S = 900     # Datei-Feld „v“ zählt hoch) – alle 15 s, höchstens 15 min nach dem Öffnen
PRUEF_MS = 100              # wie oft der UI-Takt auf den Lese-Thread schaut (nur Abfrage, kein Warten)
MAX_ZEICHEN = 2000          # Schutz gegen eine kaputte/riesige Datei

LAEUFT = "laeuft"
FERTIG = "fertig"
KEIN = "kein"               # Fehler, übersprungen oder nach 10 min immer noch nichts

TEXT_LAEUFT = "Senf läuft…"
TEXT_UNAUFFAELLIG = "Senf: unauffällig"
TEXT_KEIN = "Senf: kein Ergebnis"
TEXT_NICHT_BEURTEILBAR = "Senf: nicht beurteilbar"
TEXT_WEITERE = "(weitere Serie läuft…)"

_AUS = ("", "aus", "0", "nein", "off", "-")
_NR = re.compile(r"^[0-9]{8,14}$")
_X = re.compile(r"^([A-Za-z]:\\)(" + "|".join((_umzug.ALT, _umzug.NAME)) + r")(\\.*)$", re.I)


def kuerzel_liste(roh, standard=SENF_ANZEIGE_STANDARD):
    """'kp' / 'kp, mh' / '[kp]' → ['kp', 'mh']; leer/aus → []. None → Standard."""
    if roh is None:
        return list(standard)
    t = str(roh).strip().strip("[]").strip()
    if t.lower() in _AUS:
        return []
    return [k for k in (s.strip().strip("'\"").lower() for s in re.split(r"[,;\s]+", t)) if k and k not in _AUS]


def aktiv(benutzer, liste):
    """Nur Kürzel aus der Liste (Groß/Klein egal). Leeres Kürzel → nie."""
    b = str(benutzer or "").strip().lower()
    return bool(b) and b in [str(k).strip().lower() for k in (liste or [])]


def ordner_kandidaten(ordner):
    """Konfigurierter Ordner + sein Zwilling (X:\\RaKScribe\\… ↔ X:\\KaiScribe\\…, Umzug 3.19.19). Die VM schreibt nach
    X:\\RaKScribe\\Daten\\senf; zieht die Ablage einmal um, findet KaiScribe sie ohne neue Version."""
    o = str(ordner or "").strip().strip('"')
    if o.lower() in _AUS:
        return []
    m = _X.match(o)
    if not m:
        return [o]
    lw, name, rest = m.groups()
    anders = _umzug.NAME if name.lower() == _umzug.ALT.lower() else _umzug.ALT
    return [o, lw + anders + rest]


def lesen(ordner, nr, ist_ordner=os.path.isdir, oeffnen=open):
    """Nur lesend. → ("aus", None) keine Ablage/kein Netz/keine Nummer | ("fehlt", None) Ablage da, Datei (noch) nicht
    | ("da", dict)."""
    nr = str(nr or "").strip()
    if not _NR.match(nr):
        return "aus", None
    gefunden = False
    treffer = []                          # alle lesbaren Dateien (Ordner + Zwilling), das jüngste Ergebnis gewinnt
    kaputt = False
    for o in ordner_kandidaten(ordner):
        try:
            if not ist_ordner(o):
                continue
        except OSError:
            continue
        gefunden = True
        p = os.path.join(o, nr + ".json")
        try:
            with oeffnen(p, "r", encoding="utf-8") as f:
                roh = f.read(64 * 1024)
        except FileNotFoundError:
            continue
        except OSError:
            continue
        try:
            d = json.loads(roh)
        except ValueError:
            kaputt = True                 # wird gerade geschrieben → beim nächsten Nachladen wieder
            continue
        if isinstance(d, dict) and str(d.get("nr") or nr) == nr:
            treffer.append(d)
    if treffer:
        # Die VM spiegelt in den Zwilling mit Verzögerung (kaiscribe-senf-anzeige-n1-einspielen, 21.11.: Zwilling stand
        # 1 min auf „laeuft“, der erste Ordner schon auf „fertig“) → nicht „erster Ordner gewinnt“, sondern jüngste
        # „zeit“ (ISO-Text, vergleichbar), bei Gleichstand „fertig“ vor „laeuft“.
        def rang(d):
            return (str(d.get("zeit") or ""), 1 if str(d.get("status") or "").strip().lower() == FERTIG else 0)
        return "da", max(treffer, key=rang)
    if kaputt:
        return "fehlt", None
    return ("fehlt" if gefunden else "aus"), None


def _zeilen(d):
    out = []
    for z in d.get("zeilen") or []:
        z = " ".join(str(z).split())
        if z:
            out.append(z)
    return out


def datei_v(d):
    try:
        return int(d.get("v") or 0) if isinstance(d, dict) else 0
    except (TypeError, ValueError):
        return 0


def abgleich_extras(d):
    """Eintrag(e) a_… (Abgleich mit IB Lab + Vara, ris-mods opus_senf 1.11.0) → (zeilen, zusaetze). zeilen = „⚠ Prüfen: …“,
    „Vara: …“; zusaetze = Texte aus `abgleich` mit art „zusatz“ („IB Lab: KL 3 re.“). Ohne Eintrag ([], [])."""
    zeilen, zus = [], []
    for e in (d.get("eintraege") if isinstance(d, dict) else None) or []:
        if not isinstance(e, dict) or not str(e.get("id") or "").startswith("a_"):
            continue
        for z in e.get("zeilen") or []:
            z = " ".join(str(z).split())
            if z and z not in zeilen:
                zeilen.append(z)
        for a in e.get("abgleich") or []:
            if isinstance(a, dict) and str(a.get("art") or "").lower() == "zusatz":
                t = " ".join(str(a.get("text") or "").split())
                if t and t not in zus:
                    zus.append(t)
    return zeilen, zus


# ── kaiscribe-senf-titel-n1 (Peter 30.11.2026): „vor dem Befund-Senf die Art der Untersuchung als kleiner Titel“ ──
# EINE Gliederung für beide Wege (SpeechMagic-Einfügen sm_einfuegen.senf_zeilen und dieses Feld): je Untersuchung genau
# eine Titelzeile vor ihren Senf-Zeilen, bei „unauffällig“/„nicht beurteilbar“ „<Untersuchung>: unauffällig“. Die
# Untersuchung steht im Kopf jeder Senf-Zeile („RH 31 · lws,hü2 · …“, VM kürzt auf 60 Zeichen) bzw. im Eintrag
# („untersuchung“ = CAS-Kürzel). Lesbar über cas_vorlagen.kuerzel_name (CAS-Leistung → label, sonst Region, sonst roh).
STATUS_WORT = {"unauffaellig": "unauffällig", "nicht_beurteilbar": "nicht beurteilbar"}
_KOPF = re.compile(r"^\s*RH\s*(\d*)\s*·\s*([^·]*?)\s*·")
_RH_NR = re.compile(r"^\s*RH\s*(\d+)\s*·")
_TEILE = re.compile(r"\s*[,;+]\s*")


def zeile_kopf(z):
    """„RH 31 · lws,hü2 · Erguss“ → ("31", "lws,hü2"); „RH 31 · IB Lab: KL 3“ / „Vara: …“ → ("31" bzw. "", "")."""
    z = " ".join(str(z or "").split())
    m = _KOPF.match(z)
    if m and m.group(2) and ":" not in m.group(2):
        return m.group(1), m.group(2)
    m = _RH_NR.match(z)
    return (m.group(1) if m else ""), ""


def untersuchung_name(roh, leistungen=None):
    """„lws,hü2“ → „LWS und hü2“; „mams, uso“ mit CAS-Leistungen → „Mammographie bds. und Mamma (Sono)“.
    Nie leer, solange roh nicht leer ist; nicht Auflösbares bleibt als Kürzel stehen."""
    t = " ".join(str(roh or "").split()).rstrip("…").strip(" ,;+")
    if not t:
        return ""
    try:
        import cas_vorlagen as _cv
        namen = [_cv.kuerzel_name(x, leistungen) for x in _TEILE.split(t) if x.strip()]
    except Exception:
        namen = [x for x in _TEILE.split(t) if x.strip()]
    namen = list(dict.fromkeys(n.strip() for n in namen if n and n.strip(" .")))
    if not namen:
        return t
    name = namen[0] if len(namen) == 1 else ", ".join(namen[:-1]) + " und " + namen[-1]
    return name.rstrip(".").strip() or name          # steht vor „:“ – „ap/ax.:“ → „ap/ax:“


def _faelle(d):
    """Fertige Senf-Einträge (keine a_…-Abgleiche) in Ablage-Reihenfolge."""
    return [e for e in (d.get("eintraege") if isinstance(d, dict) else None) or []
            if isinstance(e, dict) and str(e.get("status") or FERTIG).strip().lower() == FERTIG
            and not str(e.get("id") or "").startswith("a_")]


def _voll(kopf, faelle):
    """Kopf der Zeile von der VM auf 60 Zeichen gekürzt (endet mit „…“) → volle „untersuchung“ des passenden Eintrags."""
    k = kopf.rstrip("…").strip()
    for e in faelle:
        u = " ".join(str(e.get("untersuchung") or "").split())
        if u and kopf.endswith("…") and u.startswith(k):
            return u
    return kopf


def _eintrag_name(e, leistungen):
    return untersuchung_name(e.get("untersuchung"), leistungen) or " ".join(str(e.get("art") or "").split())


def gliederung(d, zeilen, leistungen=None, status=None):
    """Gemeinsame Hilfsfunktion beider Wege → [(art, text)], art = "status" | "titel" | "zeile".
    status („unauffaellig“/„nicht_beurteilbar“): zuerst je Untersuchung ("status", (name, wort)) – name "" = unbekannt.
    Dann die Zeilen (Reihenfolge bleibt) unter genau EINEM ("titel", name) je Untersuchung; Zeilen ohne eigenen Kopf
    (Abgleich „Vara: …“, „RH 31 · IB Lab: …“) gehören zur Untersuchung mit derselben RH-Nummer bzw. der davor.
    Wirft nie: unerwartete Daten → Senf wie vor 3.33.6 (ohne Titel)."""
    try:
        return _gliederung(d, zeilen, leistungen, status)
    except Exception:
        return ([("status", ("", STATUS_WORT[status]))] if status in STATUS_WORT else []) + [("zeile", z) for z in zeilen]


def _gliederung(d, zeilen, leistungen, status):
    faelle = _faelle(d)
    out, gezeigt = [], set()
    if status in STATUS_WORT:
        st = []
        for e in faelle:
            b = str(e.get("befund") or "").strip().lower()
            if b in STATUS_WORT:
                st.append((_eintrag_name(e, leistungen), STATUS_WORT[b]))
        if not st:                           # Datei ohne Einträge: Untersuchung aus den Zeilenköpfen
            st = [(untersuchung_name(_voll(k, faelle), leistungen), STATUS_WORT[status])
                  for k in dict.fromkeys(zeile_kopf(z)[1] for z in _zeilen(d)) if k]
        st = list(dict.fromkeys(x for x in st if x[0])) or [("", STATUS_WORT[status])]
        for name, wort in st:
            out.append(("status", (name, wort)))
            gezeigt.add(name)
    gruppen, nach_rh = [], {}                # [schlüssel, name, [zeilen]]
    for z in zeilen:
        rh, kopf = zeile_kopf(z)
        if kopf:
            g = next((g for g in gruppen if g[0] == kopf.lower()), None)
            if g is None:
                g = [kopf.lower(), untersuchung_name(_voll(kopf, faelle), leistungen), []]
                gruppen.append(g)
            if rh:
                nach_rh.setdefault(rh, g)
        elif rh in nach_rh:
            g = nach_rh[rh]
        elif gruppen:
            g = gruppen[-1]
        else:                                # Zeilen ohne Kopf ganz vorne: Titel nur, wenn es genau EINE Untersuchung gibt
            namen = list(dict.fromkeys(n for n in (_eintrag_name(e, leistungen) for e in faelle) if n))
            g = [None, namen[0] if len(namen) == 1 else "", []]
            gruppen.append(g)
        g[2].append(z)
    for _, name, zs in gruppen:
        if name and name not in gezeigt:
            out.append(("titel", name))
            gezeigt.add(name)
        out += [("zeile", z) for z in zs]
    return out


def _feld_text(teile):
    """gliederung → Zeilen fürs Senf-Feld (ohne Marken): „LWS:“ / „LWS: unauffällig“ / Zeile wie in der Ablage."""
    out = []
    for art, x in teile:
        if art == "status":
            out.append(f"{x[0]}: {x[1]}" if x[0] else f"Senf: {x[1]}")
        elif art == "titel":
            out.append(f"{x}:")
        else:
            out.append(x)
    return out


def anzeige(d, leistungen=None):
    """Ablage-Inhalt → (zustand, text). zustand: laeuft | fertig | kein. leistungen: CAS-Leistungen des Auftrags (für
    lesbare Untersuchungs-Titel, optional)."""
    if not isinstance(d, dict):
        return LAEUFT, TEXT_LAEUFT
    st = str(d.get("status") or "").strip().lower()
    if st == LAEUFT:
        return LAEUFT, TEXT_LAEUFT
    if st != FERTIG:
        return KEIN, TEXT_KEIN            # fehler, uebersprungen, unbekannt
    bef = str(d.get("befund") or "").strip().lower()
    zeilen = _zeilen(d)
    az, zus = abgleich_extras(d)            # Abgleich mit IB Lab/Vara: auch bei „unauffällig“ zeigen (z. B. die Vara-Zeile)
    basis = [] if bef == "unauffaellig" else zeilen
    extra = [z for z in az + zus if z not in basis]
    teile = gliederung(d, basis + extra, leistungen, bef if bef in STATUS_WORT else None)
    if not basis and bef not in STATUS_WORT:
        # wie bisher: ohne Senf-Zeilen „Senf: auffällig“ bzw. „Senf: kein Ergebnis“, Abgleich-Zeilen dahinter
        kopf = "Senf: auffällig" if bef == "auffaellig" else TEXT_KEIN
        text = "\n".join([kopf] + [z for a, z in teile if a == "zeile"])
    else:
        text = "\n".join(_feld_text(teile))
    if d.get("weitere_laufen"):
        text += "\n" + TEXT_WEITERE
    return FERTIG, text[:MAX_ZEICHEN]


def _thread_starten(ziel):
    t = threading.Thread(target=ziel, name="senf-lesen", daemon=True)
    t.start()
    return t


class Verfolgung:
    """Ein CAS-Auftrag: liest die Ablage im Hintergrund, nie blockierend. takt(jetzt) gibt zurück
    (anzeige, weiter_ms): anzeige = None (unverändert) | ("aus", "") Feld ausblenden | (zustand, text);
    weiter_ms = None → fertig, sonst nächster Takt in ms."""

    def __init__(self, auftrag_id, nr, ordner, jetzt, lese=lesen, starte=_thread_starten,
                 frist=LESE_FRIST_S, nachladen=NACHLADEN_S, max_s=NACHLADEN_MAX_S, leistungen=None):
        self.auftrag_id, self.nr, self.ordner = auftrag_id, str(nr or ""), ordner
        self.leistungen = leistungen   # kaiscribe-senf-titel-n1: () → CAS-Leistungen des Auftrags (kommen Sekunden später)
        self.t0, self.lese, self.starte = jetzt, lese, starte
        self.frist, self.nachladen, self.max_s = frist, nachladen, max_s
        self._lauf = None          # [start, ergebnis|None, fertig?]
        self._haengt = None        # verworfener Lese-Thread, der noch nicht zurück ist
        self.zustand = None
        self.text = ""
        self.lesungen = 0
        self.zeitueberschreitungen = 0
        self.fertig_v = None       # Datei-Feld „v“ der zuletzt angezeigten fertigen Fassung (None = noch keine)

    def _anzeige(self, d):
        try:
            l = self.leistungen() if callable(self.leistungen) else self.leistungen
        except Exception:
            l = None
        return anzeige(d, l)

    def _lesen_starten(self, jetzt):
        lauf = {"start": jetzt, "ergebnis": None, "fertig": False}

        def arbeit():
            try:
                lauf["ergebnis"] = self.lese(self.ordner, self.nr)
            except Exception:
                lauf["ergebnis"] = ("aus", None)
            lauf["fertig"] = True
        self._lauf = lauf
        self.lesungen += 1
        self.starte(arbeit)

    def takt(self, jetzt):
        lauf = self._lauf
        if lauf is None:
            if self._haengt is not None and not self._haengt["fertig"]:
                return self._weiter(jetzt, ("aus", ""))     # voriger Versuch hängt noch → keinen zweiten starten
            self._haengt = None
            self._lesen_starten(jetzt)
            lauf = self._lauf
        if not lauf["fertig"]:
            if jetzt - lauf["start"] <= self.frist:
                return None, PRUEF_MS
            self.zeitueberschreitungen += 1          # Netz zäh → Feld aus, in NACHLADEN_S noch einmal (max. 10 min)
            self._haengt, self._lauf = lauf, None
            return self._weiter(jetzt, ("aus", ""))
        self._lauf = None
        art, d = lauf["ergebnis"] or ("aus", None)
        if self.fertig_v is not None:                 # schon fertig angezeigt → nur noch auf höheres „v“ achten
            return self._nach_fertig(jetzt, art, d)
        if art == "aus":
            return self._setzen(("aus", "")), None     # keine Ablage/kein Laufwerk → Feld aus, nicht weiter nachfragen
        if art == "fehlt":
            return self._weiter(jetzt, (LAEUFT, TEXT_LAEUFT))
        zustand, text = self._anzeige(d)
        if zustand == FERTIG and isinstance(d, dict) and d.get("weitere_laufen"):
            return self._weiter(jetzt, (zustand, text))
        if zustand == LAEUFT:
            return self._weiter(jetzt, (zustand, text))
        if zustand == FERTIG:
            self.fertig_v = datei_v(d)
            return self._nach_fertig(jetzt, None, None, (zustand, text))
        return self._setzen((zustand, text)), None

    def _nach_fertig(self, jetzt, art, d, neu=None):
        """Nach „fertig“: bis NACH_FERTIG_MAX_S nach dem Öffnen alle NACH_FERTIG_S weiterlesen; bei höherem „v“ neu zeigen."""
        anz = None
        if neu is not None:
            anz = self._setzen(neu)
        elif art == "da" and isinstance(d, dict) and datei_v(d) > self.fertig_v:
            zustand, text = self._anzeige(d)
            if zustand == FERTIG:
                self.fertig_v = datei_v(d)
                anz = self._setzen((zustand, text))
        if jetzt - self.t0 + NACH_FERTIG_S > NACH_FERTIG_MAX_S:
            return anz, None
        return anz, int(NACH_FERTIG_S * 1000)

    def _weiter(self, jetzt, a):
        """Noch nicht endgültig: in NACHLADEN_S wieder — außer die 10 min sind um."""
        if jetzt - self.t0 + self.nachladen > self.max_s:
            if a[0] == LAEUFT:
                a = (KEIN, TEXT_KEIN)       # nach 10 min immer noch nichts → klar sagen statt ewig „läuft“
            return self._setzen(a), None
        return self._setzen(a), int(self.nachladen * 1000)

    def _setzen(self, a):
        if a == (self.zustand, self.text):
            return None
        self.zustand, self.text = a
        return a
