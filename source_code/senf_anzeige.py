"""Opus-Senf als schreibgeschützter Hinweis im KaiScribe-Fenster (kaiscribe-senf-anzeige-n1, Peter 20.11.2026) — ohne
Tk/Windows importierbar und testbar.

Peter (Kürzel kp) sieht beim Öffnen eines CAS-Diktats, was der Opus-Senf zur Untersuchung gefunden hat. Die Ablage
schreibt die VM (ris-mods opus_senf 1.7.0, Job opus-senf-n8-ablage): X:\\KaiScribe\\Daten\\senf\\<Diktatnummer>.json
(bis 03.12.2026 per Übergangs-Spiegel auch X:\\RaKScribe\\…, seit kaiscribe-umzug-n3 archiviert)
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
SENF_ORDNER_STANDARD = "X:\\" + _umzug.NAME + "\\Daten\\senf"   # umzug-n3 (03.12.2026): X:\\RaKScribe archiviert
SENF_ANZEIGE_STANDARD = ("kp",)
LESE_FRIST_S = 1.0          # länger → wie „keine Ablage“ (Feld aus), der Thread darf im Hintergrund weiterhängen
NACHLADEN_S = 5             # solange „läuft“ bzw. noch keine Datei: alle 5 s (kaiscribe-sm-waechter-bleibt-n1, vorher
                            # 15 s: RH 20 am 23.11. kam der Senf 8 s vor EOL und wurde knapp verpasst)
NACHLADEN_MAX_S = 600       # … höchstens 10 min nach dem Öffnen
NACH_FERTIG_S = 15          # opus-senf-abgleich-ibl-vara-n1-einspielen: auch nach „fertig“ weiterlesen (IB Lab/Vara kommt später,
NACH_FERTIG_MAX_S = 900     # Datei-Feld „v“ zählt hoch) – alle 15 s, höchstens 15 min nach dem Öffnen
PRUEF_MS = 100              # wie oft der UI-Takt auf den Lese-Thread schaut (nur Abfrage, kein Warten)
MAX_ZEICHEN = 4000          # Schutz gegen eine kaputte/riesige Datei (senf-je-untersuchung-n1: war 2000, je Untersuchung
                            # jetzt Befund + Ergebnis)

LAEUFT = "laeuft"
FERTIG = "fertig"
KEIN = "kein"               # Fehler, übersprungen oder nach 10 min immer noch nichts

# senf-rahmen-ohne-wort-n1 (Peter 17.12.2026): das Wort „Senf“ nirgends mehr, wo Text in SpeechMagic/KaiScribe
# übernommen werden kann (Befund, Senf-Feld, Hinweis-/Fußleiste, Prüfzeilen) – neutral „Vorschlag“
TEXT_LAEUFT = "Vorschlag läuft…"
TEXT_UNAUFFAELLIG = "Vorschlag: unauffällig"
TEXT_KEIN = "Vorschlag: kein Ergebnis"
TEXT_NICHT_BEURTEILBAR = "Vorschlag: nicht beurteilbar"
TEXT_WEITERE = "(weitere Serie läuft…)"

_AUS = ("", "aus", "0", "nein", "off", "-")
_NR = re.compile(r"^[0-9]{8,14}$")
_SENF_WORT = re.compile(r"senf(?!korn)", re.I)     # „senfkorngroß“ ist Befundsprache, kein Senf


def ohne_senf_wort(t):
    """senf-rahmen-ohne-wort-n1: sichtbarer Text ohne das Wort „Senf“ (auch in Texten der VM wie „(Senf zu HIPPO: …)“,
    „⚠ Senf unauffällig – …“, „Vara: … (Senf: unauffällig)“, „im Senf nicht genannt“) → „Vorschlag“ (gleiches Geschlecht,
    Groß-/Kleinschreibung bleibt). Nur für Text, den KaiScribe selbst erzeugt bzw. von der VM weiterreicht."""
    if not t:
        return t

    def wort(m):
        w = m.group(0)
        return "VORSCHLAG" if w.isupper() else ("Vorschlag" if w[:1].isupper() else "vorschlag")
    return _SENF_WORT.sub(wort, str(t))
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
    X:\\KaiScribe\\Daten\\senf (Standard seit umzug-n3); ein alter Eintrag X:\\RaKScribe\\… in config.ini findet sie über den Zwilling."""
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


# senf-ibl-bestaetigung-n1 (#889, Peter 22.12.2026, RH 125): die VM legt im Eintrag a_… zusätzlich art „hinweis“ ab –
# „IB Lab unauffällig: KOALA KL 1, RBfracture keine Fraktur“ bzw. „IB Lab: noch kein Ergebnis“. Nur Anzeige, nie Befund:
# abgleich_extras (Bausteine für Vorschlag/Kompaktbefund) liefert ihn bewusst NICHT.
_HINWEIS_OFFEN = re.compile(r"noch kein Ergebnis|noch offen", re.I)


def ibl_hinweis(d, nur_endgueltig=False):
    """Hinweiszeile „IB Lab …“ der Ablage oder "". nur_endgueltig: "" solange noch Ergebnisse fehlen."""
    out = ""
    for e in (d.get("eintraege") if isinstance(d, dict) else None) or []:
        if not isinstance(e, dict) or not str(e.get("id") or "").startswith("a_"):
            continue
        for a in e.get("abgleich") or []:
            if isinstance(a, dict) and str(a.get("art") or "").lower() == "hinweis":
                out = " ".join(str(a.get("text") or "").split()) or out
    return "" if nur_endgueltig and _HINWEIS_OFFEN.search(out) else out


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


def untersuchung_name(roh, leistungen=None, titel=None):
    """„lws,hü2“ → „LWS und hü2“; „mams, uso“ mit CAS-Leistungen → „Mammographie bds. und Mamma (Sono)“.
    senf-titel-langform-n1: titel = {kürzel: Titel} der VM (Ablage-Eintrag „titel“) geht vor → „Röntgen der LWS in
    2 Ebenen und Röntgen des Beckens“. Nie leer, solange roh nicht leer ist; nicht Auflösbares bleibt als Kürzel."""
    t = " ".join(str(roh or "").split()).rstrip("…").strip(" ,;+")
    if not t:
        return ""
    try:
        import cas_vorlagen as _cv
        namen = [_cv.kuerzel_name(x, leistungen, titel) for x in _TEILE.split(t) if x.strip()]
    except Exception:
        namen = [x for x in _TEILE.split(t) if x.strip()]
    namen = list(dict.fromkeys(n.strip() for n in namen if n and n.strip(" .")))
    if not namen:
        return t
    name = namen[0] if len(namen) == 1 else ", ".join(namen[:-1]) + " und " + namen[-1]
    if _ABK_ENDE.search(name):                       # „Röntgen des Thorax p.-a.“ bleibt („p.-a.:“)
        return name
    return name.rstrip(".").strip() or name          # steht vor „:“ – „ap/ax.:“ → „ap/ax:“


_ABK_ENDE = re.compile(r"(?<![\w.])[a-z]\.-?[a-z]\.$")


def senf_titel(faelle):
    """senf-titel-langform-n1: {kürzel (klein): Titel} aus allen Einträgen (VM ab opus_senf 1.17 schreibt „titel“)."""
    out = {}
    for e in faelle:
        t = e.get("titel") if isinstance(e, dict) else None
        if isinstance(t, dict):
            for k, v in t.items():
                v = " ".join(str(v or "").split())
                if str(k).strip() and v:
                    out.setdefault(str(k).strip().lower(), v)
    return out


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


def _eintrag_name(e, leistungen, titel=None):
    return untersuchung_name(e.get("untersuchung"), leistungen, titel) or " ".join(str(e.get("art") or "").split())


def gliederung(d, zeilen, leistungen=None, status=None, ibl_module=None):
    """Gemeinsame Hilfsfunktion beider Wege → [(art, text)], art = "warnung" | "status" | "titel" | "titel_leer" |
    "zeile" | "sammel" | "vergleich".
    senf-sm-ibl-block-doppelt-n1 (Peter 16.12.2026, RH 41/RH 87): „⚠ …“-Zeilen ganz oben ("warnung", nie unter einer
    Überschrift); Sammelblock-Überschrift nur, wenn darunter noch etwas steht. ibl_module = Module, deren IB-Lab-Sätze
    SM_IBL in den Block der Untersuchung setzt → deren Untersuchung bekommt immer ihre Titelzeile ("titel_leer", wenn
    vom Senf selbst nichts darunter bleibt).
    status („unauffaellig“/„nicht_beurteilbar“): zuerst je Untersuchung ("status", (name, wort)) – name "" = unbekannt.
    Dann die Zeilen (Reihenfolge bleibt) unter genau EINEM ("titel", name) je Untersuchung; Zeilen ohne eigenen Kopf
    (Abgleich „Vara: …“, „RH 31 · IB Lab: …“) gehören zur Untersuchung ihres Moduls (senf-je-untersuchung-n1), sonst
    zur Untersuchung mit derselben RH-Nummer bzw. der davor. Block nur „unauffällig“ → ("status", (name, wort)) an
    seiner Stelle; alles unauffällig (Röntgen, mehrere Kürzel) → je Kürzel ein Status.
    Wirft nie: unerwartete Daten → Senf wie vor 3.33.6 (ohne Titel)."""
    try:
        return _gliederung(d, zeilen, leistungen, status, ibl_module)
    except Exception:
        return ([("status", ("", STATUS_WORT[status]))] if status in STATUS_WORT else []) + [("zeile", z) for z in zeilen]


# ── senf-je-untersuchung-n1 (Peter 30.11.2026): „Bitte beim Senf die Untersuchungen voneinander trennen und nicht
# zusammen mischen.“ Die VM (ris-mods opus_senf, senf-je-untersuchung-n1) schreibt bei mehreren CAS-Kürzeln je Untersuchung eine eigene
# Zeile mit eigenem Kopf („RH 102 · lws · …“, „RH 102 · bü · unauffällig“, „RH 102 · Sonstiges · …“). Daraus wird je
# Untersuchung ein Block: Titel + Zeilen, ein Block nur „unauffällig“ als EINE Zeile „Becken: unauffällig“. Abgleich-
# Zeilen ohne Kopf (IB Lab/Vara/Rho) kommen in den Block der Untersuchung, zu der ihr Modul gehört (KOALA → Knie,
# HIPPO → Becken/Hüfte …), sonst wie bisher. Alte Ablagen (ein Kopf „lws,bü“) bleiben ein Block wie in 3.33.6.
_INHALT = re.compile(r"^\s*RH\s*\d*\s*·\s*[^·]*?\s*·\s*")
_STATUS_INHALT = {"unauffällig": "unauffaellig", "ohne besonderheiten": "unauffaellig",
                  "nicht beurteilbar": "nicht_beurteilbar"}
_MODUL_ZEILE = (("hippo", re.compile(r"\bHIPPO\b")), ("frog", re.compile(r"\bFROG\b")),
                ("lama", re.compile(r"\bLAMA\b")), ("squirrel", re.compile(r"\bSQUIRREL\b")),
                ("panda", re.compile(r"\bPANDA\b")), ("koala", re.compile(r"\bKOALA\b|\bKL\s*\d")),
                ("rho", re.compile(r"\bRho\b")), ("vara", re.compile(r"\bVara\b")))
# Kürzel-Muster wie ris-mods opus_senf/senf_abgleich._UNTERS (+ Rho = LWS-Regel, PANDA = Hand)
_MODUL_KUERZEL = {"hippo": re.compile(r"h[üu]|beck|cox|^bü"), "koala": re.compile(r"knie"),
                  "frog": re.compile(r"fu(?:ß|ss)|vorf|vofu"), "lama": re.compile(r"ganzbein|beinachs|gba|^uex"),
                  "squirrel": re.compile(r"gws|wirbels|skol"), "panda": re.compile(r"hand"),
                  "rho": re.compile(r"lws"), "vara": re.compile(r"mam")}


def block_status(z):
    """„RH 102 · bü · bü: unauffällig“ (VM schreibt den Teil davor, damit ältere KaiScribe nicht nur „unauffällig“ zeigen) /
    „RH 102 · bü · unauffällig“ / „… · unauffällig (ohne Voraufnahme)“ → "unauffaellig"; anderes → None."""
    z = " ".join(str(z or "").split())
    kopf = zeile_kopf(z)[1]
    if not kopf:
        return None
    t = re.sub(r"\s*\([^()]*\)\s*$", "", _INHALT.sub("", z, count=1)).strip().rstrip(".").strip().lower()
    if t.startswith(kopf.lower() + ":"):
        t = t[len(kopf) + 1:].strip()
    return _STATUS_INHALT.get(t)


_ERGEBNIS = re.compile(r"^Ergebnis\s*:", re.I)


def ist_ergebnis(z):
    """Nachtrag 1 (Peter 30.11.2026 13:25, „je Untersuchung Befund und Ergebnis untereinander“): Ergebniszeile eines
    Blocks („RH 102 · lws · Ergebnis: Osteochondrosis L5/S1.“)? Nur mit Kopf (Abgleich-Zeilen nie)."""
    z = " ".join(str(z or "").split())
    return bool(zeile_kopf(z)[1]) and bool(_ERGEBNIS.match(_INHALT.sub("", z, count=1)))


def modul_kuerzel(z, kuerzel):
    """Abgleich-Zeile („IB Lab: HIPPO …“, „(Senf zu KOALA: gering)“, „Rho: …“) → das Kürzel aus kuerzel, zu dem ihr Modul
    gehört (erstes in CAS-Reihenfolge), sonst None."""
    for m, rx in _MODUL_ZEILE:
        if rx.search(str(z or "")):
            return next((k for k in kuerzel if _MODUL_KUERZEL[m].search(k.lower())), None)
    return None


# ── senf-struktur-aufraeumen-n1 (Peter 01.12.2026, RH 109): Soll-Bild in SpeechMagic UND Senf-Feld
#   ————Senf————                       (nur SpeechMagic)
#   Röntgen der LWS in 2 Ebenen:       je Untersuchung Titel, Befund, (Nebenbefund), Ergebnis
#   …
#   <Leerzeile zwischen den Blöcken>
#   IB Lab / Rho:                      Sammelblock: JEDE Abgleich-Zeile (⚠ Prüfen, IB Lab, RBfracture, Rho, Vara, Senf zu …)
#   Vergleich: Voraufnahme vor ca. 4,5 J   EINMAL ganz am Ende (VM opus_senf ≥ server_senf 1.12.0: „RH n · Vergleich: …“)
#   ————Senf Ende————
_ZUSATZ = re.compile(r"^(?:⚠|Hinweis\s*:|IB\s*Lab\b|RBfracture\b|Rho\s*:|Vara\s*:|\((?:Senf|Vorschlag)\b)", re.I)
_VERGLEICH = re.compile(r"^\s*(?:RH\s*\d*\s*·\s*)?Vergleich\s*:", re.I)
_RH_VORN = re.compile(r"^\s*RH\s*\d*\s*·\s*")
SAMMEL_QUELLEN = (("IB Lab", re.compile(r"⚠|Hinweis|IB\s*Lab|RBfracture|HIPPO|KOALA|FROG|LAMA|SQUIRREL|PANDA|Senf zu|Vorschlag zu", re.I)),
                  ("Rho", re.compile(r"\bRho\b")), ("Vara", re.compile(r"\bVara\b")))
SAMMEL_TITEL = re.compile(r"^(?:IB Lab|Rho|Vara|Zusätze)(?: / (?:IB Lab|Rho|Vara))*:$")


def ist_zusatz(z):
    """Abgleich-Zeile ohne Untersuchungs-Kopf („⚠ Prüfen: …“, „IB Lab: …“, „Rho: …“, „RH 31 · IB Lab: …“)?"""
    z = " ".join(str(z or "").split())
    return not zeile_kopf(z)[1] and bool(_ZUSATZ.match(_RH_VORN.sub("", z, count=1)))


def ist_vergleich(z):
    """„RH 109 · Vergleich: Voraufnahme vor ca. 4,5 J“ bzw. „Vergleich: …“ (ohne Untersuchungs-Kopf)?"""
    z = " ".join(str(z or "").split())
    return not zeile_kopf(z)[1] and bool(_VERGLEICH.match(z))


def sammel_titel(zeilen):
    """Titel des Sammelblocks aus den Quellen seiner Zeilen: „IB Lab / Rho“, „Vara“ …; nichts erkannt → „Zusätze“."""
    t = " ".join(str(z) for z in zeilen)
    return " / ".join(n for n, rx in SAMMEL_QUELLEN if rx.search(t)) or "Zusätze"


def _kuerzel(u):
    return [k.strip() for k in _TEILE.split(" ".join(str(u or "").split()).rstrip("…")) if k.strip()]


def ist_warnung(z):
    """„⚠ Prüfen: …“ / „RH 41 · ⚠ …“ (Abgleich-Zeile ohne Untersuchungs-Kopf) → gehört ganz oben in den Senf-Block."""
    z = " ".join(str(z or "").split())
    return not zeile_kopf(z)[1] and _RH_VORN.sub("", z, count=1).startswith("⚠")


def modul_kuerzel_von(mod, kuerzel):
    """IB-Lab-Modul („hippo“) → erstes passendes CAS-Kürzel aus kuerzel (CAS-Reihenfolge), sonst None."""
    rx = _MODUL_KUERZEL.get(str(mod or "").lower())
    return next((k for k in kuerzel if rx is not None and rx.search(k.lower())), None)


def ibl_orte(d, leistungen=None):
    """senf-sm-ibl-block-doppelt-n1: {modul: Titel der Untersuchung} – wohin SM_IBL den Block „IB Lab (HIPPO):“ setzt
    (unter „Röntgen des Beckens:“ bzw. „Röntgen des Beckens: unauffällig“). Wirft nie."""
    try:
        faelle = _faelle(d)
        tm = senf_titel(faelle)
        alle_k = list(dict.fromkeys(k for e in faelle for k in _kuerzel(e.get("untersuchung"))))
        out = {}
        for mod in _MODUL_KUERZEL:
            k = modul_kuerzel_von(mod, alle_k)
            if k:
                n = untersuchung_name(k, leistungen, tm)
                if n:
                    out[mod] = n
        return out
    except Exception:
        return {}


def _gliederung(d, zeilen, leistungen, status, ibl_module=None):
    faelle = _faelle(d)
    tm = senf_titel(faelle)                  # senf-titel-langform-n1: Titel der VM vor CAS-Leistung/Region/Kürzel
    bloecke = []                             # {key, name, wort, zeilen} in Anzeige-Reihenfolge

    def block(key, name):
        b = next((b for b in bloecke if b["key"] == key), None) or \
            next((b for b in bloecke if name and b["name"] == name), None)
        if b is None:
            b = {"key": key, "name": name, "wort": None, "zeilen": []}
            bloecke.append(b)
        return b

    if status in STATUS_WORT:
        st = []
        for e in faelle:
            b = str(e.get("befund") or "").strip().lower()
            if b not in STATUS_WORT:
                continue
            ks = _kuerzel(e.get("untersuchung"))
            if str(e.get("art") or "") == "Röntgen" and len(ks) > 1:      # senf-je-untersuchung-n1: je Untersuchung
                st += [(k.lower(), untersuchung_name(k, leistungen, tm), STATUS_WORT[b]) for k in ks]
            else:
                st.append((",".join(ks).lower() or None, _eintrag_name(e, leistungen, tm), STATUS_WORT[b]))
        if not st:                           # Datei ohne Einträge: Untersuchung aus den Zeilenköpfen
            st = [(k.lower(), untersuchung_name(_voll(k, faelle), leistungen, tm), STATUS_WORT[status])
                  for k in dict.fromkeys(zeile_kopf(z)[1] for z in _zeilen(d)) if k]
        st = [x for x in st if x[1]] or [(None, "", STATUS_WORT[status])]
        for key, name, wort in st:
            b = block(key, name)
            b["wort"] = b["wort"] or wort
    alle_k = list(dict.fromkeys(k for e in faelle for k in _kuerzel(e.get("untersuchung"))))
    nach_rh, letzter = {}, None
    sammel, vergleich, warnung = [], [], []   # senf-struktur-aufraeumen-n1
    for z in zeilen:
        if ist_vergleich(z):
            vergleich.append(z)
            continue
        if ist_warnung(z):                    # senf-sm-ibl-block-doppelt-n1: ⚠ ganz oben, nie unter „IB Lab:“
            if z not in warnung:
                warnung.append(z)
            continue
        if ist_zusatz(z):
            sammel.append(z)
            continue
        rh, kopf = zeile_kopf(z)
        if kopf:
            key = kopf.lower()
            b = next((b for b in bloecke if b["key"] == key), None) or block(
                key, untersuchung_name(_voll(kopf, faelle), leistungen, tm))
            if rh:
                nach_rh.setdefault(rh, b)
            w = block_status(z)
            if w and not b["zeilen"] and not b["wort"]:
                b["wort"] = STATUS_WORT[w]   # Block nur „unauffällig“ → eine Zeile „Becken: unauffällig“
                letzter = b
                continue
        else:
            k = modul_kuerzel(z, list(dict.fromkeys(
                [x for b in bloecke if b["key"] for x in b["key"].split(",")] + alle_k)))
            if k:
                b = next((b for b in bloecke if b["key"] and k.lower() in [x.strip() for x in b["key"].split(",")]),
                         None) or block(k.lower(), untersuchung_name(k, leistungen, tm))
            elif rh in nach_rh:
                b = nach_rh[rh]
            elif letzter is not None:
                b = letzter
            else:                            # Zeilen ohne Kopf ganz vorne: Titel nur, wenn es genau EINE Untersuchung gibt
                namen = list(dict.fromkeys(n for n in (_eintrag_name(e, leistungen, tm) for e in faelle) if n))
                b = block(None, namen[0] if len(namen) == 1 else "")
        erg = [i for i, x in enumerate(b["zeilen"]) if ist_ergebnis(x)]
        if erg and not ist_ergebnis(z):
            b["zeilen"].insert(erg[0], z)    # Nachtrag 1: Ergebniszeile bleibt die letzte Zeile des Blocks
        else:
            b["zeilen"].append(z)
        letzter = b
    # senf-sm-ibl-block-doppelt-n1 Nachtrag (Peter 16.12.2026, RH 87 bü: „der Titel fehlt im SpeechMagic“): kommen
    # IB-Lab-Sätze (SM_IBL) unter eine Untersuchung, steht ihr Titel immer da – auch wenn der Vorrang alle Senf-Sätze
    # der Region gestrichen hat
    for mod in ibl_module or ():
        k = modul_kuerzel_von(mod, list(dict.fromkeys(
            [x for b in bloecke if b["key"] for x in b["key"].split(",")] + alle_k)))
        if not k:
            continue
        b = next((b for b in bloecke if b["key"] and k.lower() in [x.strip() for x in b["key"].split(",")]), None) \
            or block(k.lower(), untersuchung_name(k, leistungen, tm))
        b["ibl"] = True
    out, gezeigt = [], set()
    out += [("warnung", z) for z in warnung]
    for b in bloecke:
        if b["wort"]:
            out.append(("status", (b["name"], b["wort"])))
            gezeigt.add(b["name"])
        elif b["name"] and b["zeilen"] and b["name"] not in gezeigt:
            out.append(("titel", b["name"]))
            gezeigt.add(b["name"])
        elif b["name"] and b.get("ibl") and b["name"] not in gezeigt:
            out.append(("titel_leer", b["name"]))
            gezeigt.add(b["name"])
        out += [("zeile", z) for z in b["zeilen"]]
    if sammel:
        out.append(("sammel", sammel_titel(sammel)))
        out += [("zeile", z) for z in sammel]
    out += [("vergleich", z) for z in vergleich]
    return out


def mit_leerzeilen(teile, text_fn, status_fn, leer=True):
    """gliederung → Zeilen mit EINER Leerzeile vor jedem Block (Titel, Status, Sammelblock) außer dem ersten; der
    Vergleich steht direkt unter dem letzten Block, nie mit Leerzeile davor (kaiscribe-sm-becken-n1, Peter 15.12.2026
    RH 115: „keine Leerzeile im Block“). leer=False (SpeechMagic-Rahmen): gar keine Leerzeilen.
    text_fn(zeile), status_fn(name, wort)."""
    out = []
    for art, x in teile:
        if leer and art in ("status", "titel", "titel_leer", "sammel"):
            if out and out[-1] != "":
                out.append("")
        if art == "status":
            out.append(status_fn(*x))
        elif art in ("titel", "titel_leer", "sammel"):
            out.append(f"{x}:")
        else:
            out.append(text_fn(x))
    return out


def _feld_text(teile):
    """gliederung → Zeilen fürs Senf-Feld (ohne Marken): „LWS:“ / „LWS: unauffällig“ / Zeile wie in der Ablage,
    Leerzeile zwischen den Blöcken (senf-struktur-aufraeumen-n1)."""
    return mit_leerzeilen(teile, lambda z: z, lambda n, w: f"{n}: {w}" if n else f"Vorschlag: {w}")


# ── kaiscribe-sm-becken-n1 (Peter 15.12.2026, RH 65 Becken + RH 115 Fuß, SM-Fenster kp) ──
# 1. Vergleichs-Meta gehört nie in den Befundtext („Vorfuß-AP nicht mit Voraufnahme vergleichbar (dort nur seitlich bzw.
#    LWS).“): der Satz fliegt aus dem Block (fremde Regionen damit auch), die Vergleichszeile bekommt „(nur seitlich, nicht
#    direkt vergleichbar)“ – genau EINE Vergleichszeile, widerspruchsfrei.
# 2. „(Senf zu HIPPO: unauffällig)“ war für den Arzt unverständlich, wenn IB Lab gleichzeitig etwas meldet → eine klare
#    Zeile „⚠ Prüfen: Senf unauffällig – HIPPO grenzwertige Überdachung des rechten Hüftkopfes“ (Wortwahl wie der
#    FROG-Widerspruch der VM, senf_abgleich 1.7.0).
# 3. Meldet IB Lab eine Fehlstellung, die der Senf nicht nennt (RH 115: Metatarsus primus varus, Digitus quintus varus),
#    nie still: „⚠ Prüfen: FROG meldet … – im Senf nicht genannt“. Kein inhaltlicher Abgleich, nur der Hinweis.
_VGL_META = re.compile(r"(?:nicht|kaum|eingeschränkt|bedingt|schlecht)\s+(?:direkt\s+|sicher\s+|gut\s+|sinnvoll\s+)?"
                       r"(?:mit\s+(?:der\s+|den\s+|einer\s+)?Vor(?:aufnahme|untersuchung)\w*\s+)?vergleichbar", re.I)
_NUR_PROJ = re.compile(r"\bnur\s+(seitlich|a\.\s?p\.|ap|p\.-?a\.|d\.\s?p\.|dp|schräg|axial|tangential|in einer Ebene)",
                       re.I)
_ABK = re.compile(r"(?:\b(?:ca|bzw|re|li|ggf|evtl|vs|Nr|bds|z\.\s?B|u\.\s?a|d\.\s?h|a\.\s?p|d\.\s?p|p\.-?a)|\d)\.$", re.I)
_LABEL_VORN = re.compile(r"(?:Befund|Ergebnis|Nebenbefund)\s*:\s*", re.I)


def saetze_teilen(t):
    """Text → Sätze (Klammern und Abkürzungen „ca.“, „bzw.“, „re.“ trennen nie)."""
    out, cur, tiefe = [], "", 0
    t = str(t or "")
    for i, c in enumerate(t):
        cur += c
        tiefe += (c == "(") - (c == ")")
        tiefe = max(tiefe, 0)
        if c in ".!?" and tiefe == 0 and (i + 1 == len(t) or t[i + 1] == " ") and not _ABK.search(cur.strip()):
            out.append(cur.strip())
            cur = ""
    if cur.strip():
        out.append(cur.strip())
    return out


def vergleich_meta(zeilen):
    """Ablage-Zeilen → Zeilen ohne Vergleichs-Meta-Sätze im Befund; die Aussage wandert in die (eine) Vergleichszeile."""
    out, meta = [], []
    for z in zeilen:
        z = str(z)
        m = _INHALT.match(z)
        if not zeile_kopf(z)[1] or not m or not _VGL_META.search(z):
            out.append(z)
            continue
        vorn, inhalt = z[:m.end()], z[m.end():]
        ml = _LABEL_VORN.match(inhalt)
        label = ml.group(0) if ml else ""
        bleiben = []
        for s in saetze_teilen(inhalt[len(label):]):
            (meta if _VGL_META.search(s) else bleiben).append(s)
        if bleiben:
            out.append(vorn + label + " ".join(bleiben))
    if not meta:
        return out
    proj = next((m.group(0) for s in meta for m in [_NUR_PROJ.search(s)] if m), "")
    klammer = f"({proj}, nicht direkt vergleichbar)" if proj else "(nicht direkt vergleichbar)"
    i = next((i for i, z in enumerate(out) if ist_vergleich(z)), None)
    if i is None:
        out.append("Vergleich: Voraufnahme " + klammer[1:-1].replace(", nicht", " – nicht"))
    elif "vergleichbar" not in out[i]:
        out[i] = out[i].rstrip(" .") + " " + klammer
    return out


_SENF_ZU = re.compile(r"^\(Senf zu ([A-Za-z]+): (.+)\)$")
_NORMAL_SENF = re.compile(r"^(?:unauffällig|o\.\s?B\.|ohne Befund|ohne Besonderheiten|regelrecht\w*|normal\w*|kein\w*\b.*)$",
                          re.I)
_IBL_KOPF = re.compile(r"^\s*IB\s*Lab\s*:\s*([A-Za-z]+)\s+", re.I)
# Fehlstellungen, die IB Lab meldet: (Muster im IB-Lab-Satz, Muster, das im Senf als „genannt“ gilt)
FEHLSTELLUNGEN = (
    (r"hallux[- ]valgus|valgusstellung der gro(?:ß|ss)zehe",
     r"hallux[- ]valgus|valgus\w*\s+(?:\w+\s+){0,3}gro(?:ß|ss)zeh|gro(?:ß|ss)zeh\w*\s+(?:\w+\s+){0,4}valgus"),
    (r"metatarsus primus varus", r"metatarsus primus varus|spreizfu|intermetatarsal"),
    (r"digitus quintus varus|varusstellung der kleinzehe", r"digitus quintus|kleinzeh|schneiderballen|tailor"),
    (r"pes planus|plattfu|senkfu|abgeflacht", r"pes planus|plattfu|senkfu|abgeflacht|längsgewölbe"),
    (r"pes cavus|hohlfu|überhöht", r"pes cavus|hohlfu|überhöht"),
    (r"pes (?:valgus|varus)|knickfu|rückfu(?:ß|ss)\w* (?:valgus|varus)", r"pes (?:valgus|varus)|knickfu|rückfu"),
    (r"überdachung|dysplasie|pfannendach", r"überdach|dysplas|pfannendach|lce"),
    (r"beckenschiefstand", r"beckenschief|beckentief|beckenhoch"),
    (r"beinlängendifferenz", r"beinlänge|beinverkürz"),
    (r"skoliose", r"skolio"),
    (r"genu (?:varum|valgum)|varus|valgus|beinachse", r"genu|varus|valgus|beinachse|varis|valgis"),
)
_FEHL = tuple((re.compile(a, re.I), re.compile(b, re.I)) for a, b in FEHLSTELLUNGEN)
FEHL_MODULE = ("frog", "hippo", "lama", "squirrel")
_NORMALAUSSAGE = re.compile(r"regelrecht|unauffällig|\bnormal|\bkeine?\b|ohne\b|herstellergrenze|nur orientierend", re.I)
_MODUL_NAME = {"frog": "FROG", "hippo": "HIPPO", "lama": "LAMA", "squirrel": "SQUIRREL"}

# senf-sm-ibl-block-doppelt-n1 (Peter 16.12.2026, RH 41: „Geringer Beckenschiefstand von 1 mm“, „Beinlängendifferenz von
# 3 mm“ im SM-Senf-Block und als ⚠): Bagatellen. Bestehende Schwelle, keine neue: ris-mods ibl/hippo_ergebnis.py
# ERGEBNIS_AB_MM = 10 (Georg FINAL 20.11.2026) – erst ab 10 mm wird Beckenschiefstand/Beinlängendifferenz ein
# Ergebnispunkt, darunter nur Beschreibung („Geringer …“). Im Senf-Block (SM_IBL-Block, ⚠-Zeilen) nur ab dieser Schwelle;
# der Befund selbst (KaiScribe-Vorlage) bleibt unverändert.
HIPPO_BECKEN_AB_MM = 10
_BECKEN_MM = re.compile(r"^(?:Geringer\s+)?(?:Beckenschiefstand|Beinlängendifferenz)\s+von\s+(\d+)\s*mm\b", re.I)


def ibl_bagatelle(modul, satz):
    """HIPPO-Satz „Geringer Beckenschiefstand von 1 mm, …“ / „Beinlängendifferenz von 3 mm, …“ unter 10 mm → True."""
    if str(modul or "").lower() != "hippo":
        return False
    m = _BECKEN_MM.match(" ".join(str(satz or "").split()))
    return bool(m) and int(m.group(1)) < HIPPO_BECKEN_AB_MM


def _norm(t):
    return " ".join(str(t or "").split()).rstrip(" .").lower()


def _ibl_saetze(text):
    """„IB Lab: HIPPO Hüftdysplasie rechts bei steilem Pfannendach. Grenzwertige Überdachun.“ (VM kürzt auf ~80 Zeichen)
    → vollständige Sätze ohne „IB Lab: MODUL“; der abgeschnittene letzte fällt weg."""
    t = _IBL_KOPF.sub("", " ".join(str(text or "").split()), count=1)
    s = saetze_teilen(t)
    if len(str(text or "")) >= 78 and len(s) > 1:
        s = s[:-1]
    return [x.rstrip(" .") for x in s if len(x.rstrip(" .")) > 3]


_LATEIN = re.compile(r"^(?:Coxa|Hallux|Pes|Genu|Metatarsus|Digitus|Os|Coxarthrose|Gonarthrose|Skoliose|Hyperkyphose)\b")


def _klein(t):
    """Satzanfang klein für „– HIPPO grenzwertige Überdachung …“; Fachbegriffe (Coxa valga, Hallux valgus) bleiben."""
    t = str(t or "").strip()
    if _LATEIN.match(t):
        return t
    return t[:1].lower() + t[1:] if t[:1].isupper() and t[1:2].islower() else t


# senf-becken-ibl-mischen-n1 (Peter 16./17.12.2026, RH 104 Becken/RH 34 Knie: „Senf und IBL-Befund zusammen mischen“): die
# VM (ris-mods opus_senf senf_abgleich ≥ 1.16.0, IBL_MISCHEN) schreibt HIPPO/KOALA schon in den Senf-Text und meldet die
# Module im Ablage-Feld „ibl_gemischt“. Für diese Module: kein eigener „IB Lab (X):“-Block (SM_IBL), keine „⚠ … im Senf
# nicht genannt“-Zeile – der Widerspruch steht als EINE „⚠ Senf … – bitte prüfen“-Zeile in den VM-Zeilen.
def ibl_gemischt(d):
    """Ablage-Inhalt → Module, die die VM in den Senf-Text gemischt hat ({"koala", "hippo"} …)."""
    g = d.get("ibl_gemischt") if isinstance(d, dict) else None
    return {str(x).strip().lower() for x in g if str(x).strip()} if isinstance(g, list) else set()


def abgleich_klar(zeilen, d, ibl_texte=None):
    """kaiscribe-sm-becken-n1: Abgleich-Zeilen für den Arzt eindeutig (siehe oben, Punkte 2 und 3). ibl_texte = {modul:
    [IB-Lab-Sätze wörtlich]} (Wächter: dieselben Sätze, die SM_IBL einfügt); fehlt es, gelten die Abgleich-Texte der VM."""
    zeilen = [str(z) for z in zeilen]
    _, zus = abgleich_extras(d)
    zus_mod = {}
    feld = [re.sub(r"\s*\(Senf:[^()]*\)\s*$", "", " ".join(str(x).split()))
            for x in ((d.get("zeilen_feld") if isinstance(d, dict) else None) or [])]
    for t in zus + feld:
        m = _IBL_KOPF.match(t)
        if m and not zus_mod.get(m.group(1).lower()):
            zus_mod[m.group(1).lower()] = _ibl_saetze(t)
    ibl_texte = {str(k).lower(): [" ".join(str(x).split()).rstrip(" .") for x in v if str(x).strip()]
                 for k, v in (ibl_texte or {}).items()}

    def texte(mod):
        return [x for x in ibl_texte.get(mod) or zus_mod.get(mod) or [] if not re.match(r"(?:Kein|Keine)\b", x)
                and not x.endswith(":") and not ibl_bagatelle(mod, x)]
    out, gewarnt = [], set()
    for z in zeilen:
        m = _SENF_ZU.match(" ".join(z.split()))
        if m and _NORMAL_SENF.match(m.group(2).strip()):
            mod = m.group(1).lower()
            t = texte(mod)
            kurz = (zus_mod.get(mod) or [""])[0] or (t[-1] if t else "")
            neu = f"⚠ Prüfen: Vorschlag {m.group(2).strip()} – {m.group(1)} " + (_klein(kurz) if kurz else "auffällig")
            gewarnt.add(mod)
            if neu not in out:
                out.append(neu)
            continue
        out.append(z)
    gewarnt |= {mod for z in out if z.startswith("⚠") for mod, n in _MODUL_NAME.items() if n in z}
    orig = (d.get("senf_original") if isinstance(d, dict) else None) or []
    senf_text = " ".join(x for x in out + [str(y) for y in orig] if zeile_kopf(x)[1])
    kuerzel = [k.lower() for e in _faelle(d) for k in _kuerzel(e.get("untersuchung"))] if isinstance(d, dict) else []
    # senf-sm-ibl-block-doppelt-n1 (Peter 16.12.2026, RH 41): steht der IB-Lab-Satz schon im Senf-Block (SM_IBL-Block
    # „IB Lab (HIPPO):“ = ibl_texte, oder eine „IB Lab: …“-Zeile), keine zweite „im Senf nicht genannt“-Zeile
    im_block = [_norm(x) for v in ibl_texte.values() for x in v] + [_norm(_RH_VORN.sub("", z, count=1)) for z in out
                                                                    if not z.startswith("⚠")]

    def gezeigt(s):
        n = _norm(s)
        return bool(n) and any(n == b or n in b for b in im_block)
    gemischt = ibl_gemischt(d)
    for mod in FEHL_MODULE:
        if mod in gewarnt or mod in gemischt or mod not in set(ibl_texte) | set(zus_mod):
            continue
        if not any(_MODUL_KUERZEL[mod].search(k) for k in kuerzel):
            continue                    # Senf hat die Region des Moduls gar nicht befundet → kein Vergleich
        je_gruppe = {}
        for s in texte(mod):
            if _NORMALAUSSAGE.search(s) or gezeigt(s):
                continue
            g = next((i for i, (rx, _) in enumerate(_FEHL) if rx.search(s)), None)
            if g is None or _FEHL[g][1].search(senf_text):
                continue
            if g not in je_gruppe or len(s) < len(je_gruppe[g]):
                je_gruppe[g] = s
        if je_gruppe:
            # Punkt 4: Originalsätze unverändert (kein „meldet geringer …“ mit falschem Kasus/kleinem Substantiv)
            saetze = " ".join(_satz_punkt(je_gruppe[g]) for g in sorted(je_gruppe))
            w = f"⚠ Prüfen: {_MODUL_NAME[mod]} – {saetze} – im Vorschlag nicht genannt"
            if w not in out:
                out.append(w)
    return out


def _satz_punkt(s):
    s = " ".join(str(s or "").split())
    return s if not s or s[-1] in ".!?…" else s + "."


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
    try:                                    # kaiscribe-sm-becken-n1: Vergleich nur in der Vergleichszeile, Abgleich klar
        alle = abgleich_klar(vergleich_meta(basis + extra), d)
    except Exception:
        alle = basis + extra
    teile = gliederung(d, alle, leistungen, bef if bef in STATUS_WORT else None)
    if not basis and bef not in STATUS_WORT:
        # wie bisher: ohne Senf-Zeilen „Senf: auffällig“ bzw. „Senf: kein Ergebnis“, Abgleich-Zeilen dahinter
        kopf = "Vorschlag: auffällig" if bef == "auffaellig" else TEXT_KEIN
        text = "\n".join([z for a, z in teile if a == "warnung"] + [kopf]
                         + [z for a, z in teile if a in ("zeile", "vergleich")])
    else:
        text = "\n".join(_feld_text(teile))
        try:                                # befund-gliederung-mehrere-regionen-n1: gleicher Aufbau wie im SpeechMagic
            import senf_aufbau as _aufbau
            if _aufbau.gilt(teile, d):
                text = "\n".join(_aufbau.aufbauen(teile, _aufbau.inhalt, None, ibl_orte(d, leistungen),
                                                  bool(ibl_gemischt(d)))[0])
        except Exception:
            pass
    # senf-je-untersuchung-n1 Nachtrag 2: der Rahmen „————Senf————“ ersetzt die SpeechMagic-Marke „[SENF] “; das Feld hatte
    # nie eine Marke (eigenes, schreibgeschütztes Widget) – gleiche Gliederung, ohne Rahmen
    hin = ibl_hinweis(d)                    # senf-ibl-bestaetigung-n1: letzte Zeile, nur Anzeige
    if hin:
        text += "\n" + hin
    if d.get("weitere_laufen"):
        text += "\n" + TEXT_WEITERE
    return FERTIG, ohne_senf_wort(text)[:MAX_ZEICHEN]       # senf-rahmen-ohne-wort-n1: auch Texte der VM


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
        self.daten = None          # kaiscribe-kompakt-n1: zuletzt gelesene Ablage (dict) – der Kompaktvorschlag baut daraus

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
        if art == "da" and isinstance(d, dict):
            self.daten = d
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
