"""Befund-Vorschau („Druckansicht“) vor EOL – Georg 17.12.2026: „Ja“ zur Druckansicht (kaiscribe-besprochenes-bauen-n1).

Fertiger Befund mit Briefkopf wie Word/Befund-PDF: gleiche Vorlage wie das KaiRIS-Befund-PDF (ris-mods befund_pdf/pdf_bau.py:
Logo, Ärzte, Adressblock, „BEFUND“, Name/geb., „Graz, am …/<Kürzel>/“, Fuß mit Archiv-Satz, Praxiszeile, Web, „Seite x von n“),
Untersuchungstitel fett + unterstrichen, „Ergebnis:“ fett (Formatierer-Regeln befund_format.py 1–4), Gruß, Unterschrift,
QR-Code rechts UNTER der Unterschrift (Regel Georg 19.11.: „immer unter der Unterschrift … rechtsbündig“), mehrseitig
„---bitte wenden---“ fett, mittig, am Ende von Seite 1 (Ursulas Konvention, Formatierer 2.5.44).

NUR ANSICHT: reine Funktion Text → Seiten (Zeichenliste); speichert, sendet und ändert nichts (kein CAS, kein Feld).
Gleiche Rechnung im Web (Übung): web_app/src/druckansicht.ts – Gate tests/offline/test_druckansicht.py vergleicht beide
wörtlich (Parität EXE ≡ Übung). Schalter je Arzt: nur_befund_regeln.json → „vorschau“ (rg an, kp aus).

Ausgabe seiten(text, kopf) → [{"nr": n, "ops": [op, …]}], Koordinaten in pt von links oben (A4 595,28 × 841,89):
  {"a": "text", "x", "y" (Grundlinie), "s", "b" (fett), "g" (Größe), "c" (Farbe #rrggbb), "u" (unterstrichen)}
  {"a": "linie", "x1", "y1", "x2", "y2", "d", "c"} · {"a": "ellipse", "cx", "cy", "rx", "ry", "d", "c", "f" (gefüllt)}
  {"a": "rechteck", "x", "y", "w", "h", "d", "c"}
"""
import math
import re

try:
    import druck_schrift as _schrift
except ImportError:  # pragma: no cover – als Paket geladen
    from . import druck_schrift as _schrift

W, H = 595.28, 841.89
CM = 72 / 2.54
LINKS = 2.2 * CM
RECHTS = W - 2.0 * CM
BREITE = RECHTS - LINKS
GROESSE = 11.0
ZEILE = 14.0
TAB = 1.25 * CM
UNTEN = H - 2.6 * CM               # Unterkante des Textbereichs (von oben gemessen)
OBEN_FOLGE = 2.4 * CM
QR_CM = 2.0                         # QR-Code 2,0 cm (Formatierer 2.5.24)
WENDEN = "---bitte wenden---"
SCHWARZ, ROT, GRAU, HELLGRAU = "#000000", "#9e1721", "#616166", "#b3b3b3"
PRAXIS_ZEILEN = ("Priv. Doz. Dr. Peter Kalmar", "Priv. Doz. Dr. Georg Riegler", "Fachärzte für Radiologie OG")
ADRESSE = (("Körösistraße 9", False), ("8010 Graz", False), ("Telefon 0316 8409050", False), ("", False),
           ("Öffnungszeiten", True), ("Mo–Do 8.00–17.00", False), ("Fr 8.00–13.00", False))
FUSS_KLEIN = "Röntgen am Kai · Kalmar & Riegler OG · Körösistraße 9, 8010 Graz · Telefon 0316 8409050"
FUSS_WEB = "www.röntgen-am-kai.at"
FUSS_ARCHIV = ("Die Bilddaten sind in unserem PACS (Archiv) gespeichert und können digital über Teleimage an "
               "angeschlossene Ärzte und über MARC an sämtliche Steiermärkische Krankenanstalten übermittelt werden. "
               "Der Befund wurde elektronisch signiert.")
GRUSS = ("Mit bestem Dank für die Überweisung", "und herzlichem Gruß")
ARZT_NAME = {"rg": "Priv.-Doz. Dr. Georg Riegler", "kp": "Priv.-Doz. Dr. Peter Kalmar"}
VORSCHAU_HINWEIS = "Vorschau – nur Ansicht, nichts gespeichert oder gesendet"

_TEIL = re.compile(r"^(befund|ergebnis|ergebnisse|beurteilung|zusammenfassung)\s*:?\s*$", re.I)
_ERGEBNIS = re.compile(r"^(ergebnis|ergebnisse|beurteilung|zusammenfassung)\s*:?\s*$", re.I)
_MAMMO = re.compile(r"mammograph", re.I)
_AUFZAEHLUNG = re.compile(r"^(\s*(?:\d{1,2}[.)]|[a-z][.)]|[-–•*])[ \t]+)")
_TOKEN = re.compile(r"\t|[ \u00a0]+|[^ \t\u00a0]+")


def r2(x):
    """Auf 2 Nachkommastellen (gleich in JS: Math.floor(x * 100 + 0.5) / 100)."""
    return math.floor(x * 100 + 0.5) / 100


def breite(text, fett=False, groesse=GROESSE):
    t = _schrift.FETT if fett else _schrift.NORMAL
    s = 0
    for ch in str(text or ""):
        s += t.get(ch, 556)
    return s * groesse / 1000.0


# ───────────────────────────────────────────── Text → Absätze ───────────────────────────────────────────────────────
def _inline(zeile, fett=False, unter=False):
    """„**fett**“ → Läufe [(text, fett, unter)]."""
    out = []
    for i, teil in enumerate(zeile.split("**")):
        if teil:
            out.append((teil, fett or i % 2 == 1, unter))
    return out


def absaetze(text):
    """KaiScribe-Befund (## Titel / ## Befund / ## Ergebnis) → (Absätze, mammo). Absatz = [(text, fett, unter)], [] = Leerzeile.
    Wie der Formatierer: Titel fett + unterstrichen, 1 Leerzeile danach; „## Befund“ ohne eigene Zeile; „Ergebnis:“ fett mit
    1 Leerzeile davor; zwischen Untersuchungen 2 Leerzeilen; höchstens 1 Leerzeile im Text."""
    out, mammo = [], False

    def leer(n):
        k = 0
        for a in reversed(out):
            if a:
                break
            k += 1
        for _ in range(max(0, n - k)):
            out.append([])

    for roh in str(text or "").replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        z = roh.rstrip()
        m = re.match(r"^#{1,6}\s*(.*)$", z)
        if m:
            t = m.group(1).replace("**", "").strip()
            if not t:
                continue
            if _TEIL.match(t):
                if _ERGEBNIS.match(t):
                    if out:
                        leer(1)
                    out.append([("Ergebnis:", True, False)])
                continue
            if _MAMMO.search(t):
                mammo = True
            if any(out):
                while out and not out[-1]:
                    out.pop()
                leer(2)
            out.append([(t, True, True)])
            out.append([])
            continue
        if not z.strip():
            if out and out[-1]:
                out.append([])
            continue
        if _ERGEBNIS.match(z.strip()):
            if out:
                leer(1)
            out.append([("Ergebnis:", True, False)])
            continue
        out.append(_inline(z))
    while out and not out[-1]:
        out.pop()
    return out, mammo


# ───────────────────────────────────────────── Umbruch (wie pdf_bau) ────────────────────────────────────────────────
def zeilen_umbrechen(absatz, breite_max=BREITE, groesse=GROESSE):
    """Absatz [(text, fett, unter)] → Zeilen; Zeile = [(x, text, fett, unter)]. Aufzählungen mit hängendem Einzug."""
    if not absatz:
        return [[]]
    text = "".join(t for t, _f, _u in absatz)
    einzug = 0.0
    m = _AUFZAEHLUNG.match(text)
    if m:
        x = 0.0
        for ch in m.group(1):
            x = (int(x / TAB) + 1) * TAB if ch == "\t" else x + breite(ch, absatz[0][1], groesse)
        einzug = x if x < breite_max / 2 else 0.0
    zeilen, akt, x, erste = [], [], 0.0, True

    def neue_zeile():
        nonlocal akt, x, erste
        while akt and akt[-1][4] in ("leer", "tab"):
            akt.pop()
        zeilen.append(akt)
        akt, x, erste = [], einzug, False

    for lt, fett, unter in absatz:
        for t in _TOKEN.findall(lt):
            art = "tab" if t == "\t" else ("leer" if t.strip(" \u00a0") == "" else "wort")
            if art == "tab":
                nx = (int(x / TAB + 1e-6) + 1) * TAB
                if nx > breite_max:
                    neue_zeile()
                    continue
                akt.append((x, "", fett, unter, "tab"))
                x = nx
                continue
            w = breite(t, fett, groesse)
            if art == "leer":
                if not akt and not erste:
                    continue
                akt.append((x, t, fett, unter, "leer"))
                x += w
                continue
            if x + w > breite_max + 0.01 and any(a[4] == "wort" for a in akt):
                neue_zeile()
            if x + w > breite_max + 0.01:          # Wort länger als eine Zeile → zeichenweise
                stueck = ""
                for ch in t:
                    if x + breite(stueck + ch, fett, groesse) > breite_max and stueck:
                        akt.append((x, stueck, fett, unter, "wort"))
                        neue_zeile()
                        stueck = ""
                    stueck += ch
                t, w = stueck, breite(stueck, fett, groesse)
            akt.append((x, t, fett, unter, "wort"))
            x += w
    neue_zeile()
    out = []
    for z in zeilen:
        neu = []
        for x0, t, fett, unter, art in z:
            if art == "tab" or not t:
                continue
            if neu and neu[-1][2] == fett and neu[-1][3] == unter and \
                    abs(neu[-1][0] + breite(neu[-1][1], fett, groesse) - x0) < 0.05:
                neu[-1] = (neu[-1][0], neu[-1][1] + t, fett, unter)
            else:
                neu.append((x0, t, fett, unter))
        out.append(neu)
    return out


def _leer(zeile):
    return zeile["art"] == "text" and not any(t.strip() for _x, t, _f, _u in zeile["r"])


def _ueberschrift(zeile):
    r = zeile["r"]
    return zeile["art"] == "text" and bool(r) and all(f for _x, _t, f, _u in r) and sum(len(t) for _x, t, _f, _u in r) <= 90


def seiten_aufteilen(zeilen, schluss_ab, hoehe_erste, hoehe_folge, zeile_h=ZEILE):
    """Wie pdf_bau.seiten_aufteilen: Leerzeilen nie oben; Schluss (Gruß, Unterschrift, QR) + letzte zwei Befundzeilen
    zusammen; fette Überschrift nie allein am Seitenende; nie eine einzelne Absatzzeile oben/unten."""
    n = len(zeilen)
    absatz = [z["abs"] for z in zeilen]
    g = schluss_ab if schluss_ab < n else n
    noetig = 2 if schluss_ab < n else 3
    k = g
    while k > 0 and noetig > 0:
        k -= 1
        if not _leer(zeilen[k]):
            noetig -= 1
    gruppe_ab = k if g > 0 else 0
    while 0 < gruppe_ab < n and absatz[gruppe_ab - 1] == absatz[gruppe_ab]:
        gruppe_ab -= 1
    gruppe_h = (n - gruppe_ab) * zeile_h
    seiten, akt, frei, i = [], [], hoehe_erste, 0
    while i < n:
        z = zeilen[i]
        if not akt and _leer(z) and seiten:
            i += 1
            continue
        if i == gruppe_ab and akt and gruppe_h > frei and gruppe_h <= hoehe_folge:
            seiten.append(akt)
            akt, frei = [], hoehe_folge
            continue
        if _ueberschrift(z) and akt and i + 1 < n and frei < 2 * zeile_h and not _leer(zeilen[i + 1]):
            seiten.append(akt)
            akt, frei = [], hoehe_folge
            continue
        if frei < zeile_h and akt:
            a = absatz[i]
            if len(akt) > 2 and i > 0 and absatz[i - 1] == a and \
                    (i + 1 >= n or absatz[i + 1] != a or i < 2 or absatz[i - 2] != a):
                akt.pop()
                i -= 1
            seiten.append(akt)
            akt, frei = [], hoehe_folge
            continue
        akt.append(z)
        frei -= zeile_h
        i += 1
    if akt or not seiten:
        seiten.append(akt)
    return seiten


# ───────────────────────────────────────────── Zeichnen ─────────────────────────────────────────────────────────────
class _Seite:
    def __init__(self):
        self.ops = []

    def text(self, x, y, s, fett=False, groesse=GROESSE, farbe=SCHWARZ, unter=False):
        if not s:
            return
        op = {"a": "text", "x": r2(x), "y": r2(y), "s": s, "b": bool(fett), "g": groesse, "c": farbe}
        if unter:
            op["u"] = True
        self.ops.append(op)

    def text_rechts(self, x_rechts, y, s, fett=False, groesse=GROESSE, farbe=SCHWARZ):
        self.text(x_rechts - breite(s, fett, groesse), y, s, fett, groesse, farbe)

    def text_mitte(self, y, s, fett=False, groesse=GROESSE, farbe=SCHWARZ):
        self.text((W - breite(s, fett, groesse)) / 2, y, s, fett, groesse, farbe)

    def linie(self, x1, y1, x2, y2, dicke=0.6, farbe=SCHWARZ):
        self.ops.append({"a": "linie", "x1": r2(x1), "y1": r2(y1), "x2": r2(x2), "y2": r2(y2), "d": dicke, "c": farbe})

    def ellipse(self, cx, cy, rx, ry, farbe, fuellen=False, dicke=1.0):
        self.ops.append({"a": "ellipse", "cx": r2(cx), "cy": r2(cy), "rx": r2(rx), "ry": r2(ry), "d": dicke, "c": farbe,
                         "f": bool(fuellen)})

    def rechteck(self, x, y, w, h, farbe=GRAU, dicke=0.8):
        self.ops.append({"a": "rechteck", "x": r2(x), "y": r2(y), "w": r2(w), "h": r2(h), "d": dicke, "c": farbe})


def datum_de(d):
    """„2026-12-17“ / „17.12.2026“ / „20261217“ → „17.12.2026“ (sonst wie gegeben)."""
    s = str(d or "").strip()
    m = re.match(r"^(\d{4})-?(\d{2})-?(\d{2})", s)
    if m:
        return f"{m.group(3)}.{m.group(2)}.{m.group(1)}"
    return s


def _kopf_erste(s, kopf):
    s.ellipse(2.45 * CM, 1.95 * CM, 0.5 * CM, 0.5 * CM, ROT, dicke=2.6)
    s.ellipse(2.33 * CM, 1.88 * CM, 0.17 * CM, 0.27 * CM, "#9e9ea3", fuellen=True)
    s.ellipse(2.62 * CM, 2.05 * CM, 0.13 * CM, 0.21 * CM, "#bfbfc4", fuellen=True)
    s.text(3.15 * CM, 2.15 * CM, "röntgen am kai", True, 17, GRAU)
    for k, z in enumerate(PRAXIS_ZEILEN):
        s.text(1.9 * CM, 3.05 * CM + k * 0.38 * CM, z, False, 8, GRAU)
    for k, (z, rot) in enumerate(ADRESSE):
        s.text(16.0 * CM, 1.75 * CM + k * 0.36 * CM, z, rot, 8, ROT if rot else GRAU)
    s.text_mitte(5.55 * CM, "BEFUND", True, 16)
    y = 6.5 * CM
    name = str(kopf.get("name") or "").strip() or "–"
    geb = datum_de(kopf.get("geb")) or "–"
    s.text(LINKS, y, f"Name: {name}, geb.: {geb}")
    s.text_rechts(RECHTS, y, f"Graz, am {datum_de(kopf.get('datum')) or '–'}/{kopf.get('kuerzel') or ''}/")
    y += ZEILE
    if kopf.get("zuweiser"):
        s.text(LINKS, y, f"ZW: {kopf['zuweiser']}")
        y += ZEILE
    if kopf.get("datum"):
        s.text(LINKS, y, f"Untersuchung vom {datum_de(kopf.get('datum'))}", False, 9.5, GRAU)
        y += ZEILE
    s.ellipse(-3.2 * CM, H + 2.2 * CM, 5.0 * CM, 5.0 * CM, ROT, dicke=7)
    return y + 0.6 * ZEILE


def _kopf_folge(s, kopf, nr):
    name = str(kopf.get("name") or "").strip() or "–"
    s.text(LINKS, 1.5 * CM, f"Name: {name}, geb.: {datum_de(kopf.get('geb')) or '–'}", False, 8.5, GRAU)
    s.text_rechts(RECHTS, 1.5 * CM, f"Fortsetzung von Seite {nr - 1}", False, 8.5, GRAU)
    s.linie(LINKS, 1.65 * CM, RECHTS, 1.65 * CM, 0.4, HELLGRAU)
    return OBEN_FOLGE


def _archiv_zeilen(groesse=6.5):
    zeilen, akt = [], ""
    for w in FUSS_ARCHIV.split():
        neu = (akt + " " + w).strip()
        if akt and breite(neu, False, groesse) > BREITE:
            zeilen.append(akt)
            akt = w
        else:
            akt = neu
    return zeilen + [akt]


def _fuss(s, nr, gesamt):
    if nr == 1:
        for k, z in enumerate(_archiv_zeilen()):
            s.text_mitte(H - 1.95 * CM + k * 0.27 * CM, z, False, 6.5, GRAU)
    s.text_mitte(H - 1.2 * CM, FUSS_KLEIN, False, 7, GRAU)
    s.text_mitte(H - 0.8 * CM, FUSS_WEB, False, 9, ROT)
    s.text_rechts(RECHTS, H - 0.8 * CM, f"Seite {nr} von {gesamt}", False, 8, GRAU)


def _schluss(kopf, mammo):
    """Gruß, Unterschrift(en), QR-Zeile → Zeilen (art text/sig/qr). Mammo: Erst- und Zweitbefunder nebeneinander."""
    arzt = str(kopf.get("arzt") or kopf.get("kuerzel") or "").strip().lower()
    name = str(kopf.get("arzt_name") or ARZT_NAME.get(arzt) or "").strip() or "Unterschrift"
    z = [{"art": "text", "r": [], "gruppe": 0}, {"art": "text", "r": [], "gruppe": 1}]
    for g in GRUSS:
        z.append({"art": "text", "r": [(0.0, g, False, False)], "gruppe": 2})
    if mammo:
        z.append({"art": "text", "r": [], "gruppe": 3})
        z.append({"art": "text", "r": [(0.0, "Erstbefunder:", False, False), (BREITE / 2, "Zweitbefunder:", False, False)],
                  "gruppe": 4})
        z.append({"art": "sig", "r": [], "spalten": 2, "gruppe": 4})
        z.append({"art": "text", "r": [(0.0, name, False, False), (BREITE / 2, "(nach der Zweitlesung)", False, False)],
                  "gruppe": 4})
    else:
        z.append({"art": "sig", "r": [], "spalten": 1, "gruppe": 4})
        z.append({"art": "text", "r": [(0.0, name, False, False)], "gruppe": 4})
    n = int(math.ceil(QR_CM * CM / ZEILE))
    for k in range(n):
        z.append({"art": "qr", "r": [], "k": k, "gruppe": 5})
    return z


def seiten(text, kopf=None):
    """Befund-Text (wie im Befundfeld) + Kopf {name, geb, datum, zuweiser, kuerzel, arzt, arzt_name} → Seiten (s. oben)."""
    kopf = dict(kopf or {})
    abs_, mammo = absaetze(text)
    if kopf.get("mammo") is not None:
        mammo = bool(kopf.get("mammo"))
    if not abs_:
        abs_ = [[("(Noch kein Befundtext.)", False, False)]]
    zeilen = []
    for k, a in enumerate(abs_):
        for r in zeilen_umbrechen(a):
            zeilen.append({"art": "text", "r": r, "abs": k})
    schluss_ab = len(zeilen)
    for j, z in enumerate(_schluss(kopf, mammo)):
        z["abs"] = len(abs_) + z.pop("gruppe", j)   # Gruß / Unterschrift+Name / QR je ein Block (nie getrennt)
        zeilen.append(z)
    probe = _Seite()
    y1 = _kopf_erste(probe, kopf)
    hoehe_folge = UNTEN - OBEN_FOLGE
    teile = seiten_aufteilen(zeilen, schluss_ab, UNTEN - y1, hoehe_folge)
    if len(teile) > 1:      # Platz für „---bitte wenden---“ am Ende von Seite 1
        teile = seiten_aufteilen(zeilen, schluss_ab, UNTEN - y1 - 1.5 * ZEILE, hoehe_folge)
    gesamt = len(teile)
    out = []
    for nr, inhalt in enumerate(teile, 1):
        s = _Seite()
        y = _kopf_erste(s, kopf) if nr == 1 else _kopf_folge(s, kopf, nr)
        for z in inhalt:
            if z["art"] == "text":
                for x, t, fett, unter in z["r"]:
                    s.text(LINKS + x, y, t, fett, GROESSE, SCHWARZ, unter and bool(t.strip()))
                    if unter and t.strip():
                        s.linie(LINKS + x, y + 1.6, LINKS + x + breite(t.rstrip(), fett), y + 1.6, 0.6)
            elif z["art"] == "sig":
                for sp in range(z.get("spalten", 1)):
                    s.text(LINKS + sp * BREITE / 2, y, "(Unterschrift)", False, 8, HELLGRAU)
            elif z["art"] == "qr" and z.get("k") == 0:
                q = QR_CM * CM
                x0, y0 = RECHTS - q, y - ZEILE + 3.5
                s.rechteck(x0, y0, q, q, GRAU, 0.8)
                s.text(x0 + (q - breite("QR", True, 14)) / 2, y0 + q / 2 + 2, "QR", True, 14, GRAU)
                s.text(x0 + (q - breite("Link zu den Bildern", False, 6)) / 2, y0 + q - 5, "Link zu den Bildern", False, 6, GRAU)
            y += ZEILE
        if nr == 1 and gesamt > 1:
            s.text_mitte(y + 0.5 * ZEILE, WENDEN, True, GROESSE)
        _fuss(s, nr, gesamt)
        out.append({"nr": nr, "ops": s.ops})
    return out


def zusammenfassung(sts):
    """Kurzbeschreibung für Tests/Protokoll: Seitenzahl, „bitte wenden“ (Seite), Titel, Unterschrift, QR-Lage."""
    titel, wenden, qr, sig = [], [], None, []
    for p in sts:
        for op in p["ops"]:
            if op["a"] == "text" and op.get("u"):
                titel.append(op["s"])
            if op["a"] == "text" and op["s"] == WENDEN:
                wenden.append(p["nr"])
            if op["a"] == "text" and op["s"] in ARZT_NAME.values():
                sig.append((p["nr"], op["y"]))
            if op["a"] == "rechteck":
                qr = (p["nr"], op["x"], op["y"])
    return {"seiten": len(sts), "wenden": wenden, "titel": titel, "unterschrift": sig, "qr": qr}


# ───────────────────────────────────────────── EXE: auf eine Tk-Leinwand zeichnen ───────────────────────────────────
ABSTAND_SEITEN = 18.0      # pt zwischen zwei Seiten in der Vorschau
SCHRIFT_TK = "Arial"       # Helvetica-Maße ≈ Arial (Word-Vorlage Arial)


def tk_zeichnen(leinwand, sts, massstab=1.2, rand=12):
    """Seiten auf eine tkinter-Leinwand zeichnen (nur create_* – keine Datei, kein Netz). → Gesamthöhe in Pixel.
    Grundlinie: Tk setzt Text mit anchor „sw“ auf die Unterkante inkl. Unterlänge → y + 0,21 em."""
    m, oben = float(massstab), float(rand)
    for p in sts:
        x0 = rand
        leinwand.create_rectangle(x0 + 3, oben + 3, x0 + W * m + 3, oben + H * m + 3, fill="#9a9a9a", outline="")
        leinwand.create_rectangle(x0, oben, x0 + W * m, oben + H * m, fill="#ffffff", outline="#cfcfcf")
        for op in p["ops"]:
            a = op["a"]
            if a == "text":
                g = max(1, int(round(op["g"] * m)))
                leinwand.create_text(x0 + op["x"] * m, oben + (op["y"] + 0.21 * op["g"]) * m, text=op["s"], anchor="sw",
                                     fill=op["c"], font=(SCHRIFT_TK, -g, "bold" if op["b"] else "normal"))
            elif a == "linie":
                leinwand.create_line(x0 + op["x1"] * m, oben + op["y1"] * m, x0 + op["x2"] * m, oben + op["y2"] * m,
                                     fill=op["c"], width=max(1, op["d"] * m))
            elif a == "ellipse":
                if op["cy"] - op["ry"] > H:      # liegt ganz unter dem Blatt
                    continue
                leinwand.create_oval(x0 + (op["cx"] - op["rx"]) * m, oben + (op["cy"] - op["ry"]) * m,
                                     x0 + (op["cx"] + op["rx"]) * m, oben + (op["cy"] + op["ry"]) * m,
                                     outline=op["c"], width=max(1, op["d"] * m), fill=op["c"] if op["f"] else "")
            elif a == "rechteck":
                leinwand.create_rectangle(x0 + op["x"] * m, oben + op["y"] * m, x0 + (op["x"] + op["w"]) * m,
                                          oben + (op["y"] + op["h"]) * m, outline=op["c"], width=max(1, op["d"] * m))
        oben += (H + ABSTAND_SEITEN) * m
    return oben


def text_aus_befund(feld, ergebnis_lueckenlos=None, stt_woerter_befund=None):
    """Befundfeld → Text der Vorschau wie bei EOL (lückenlos nummeriert, gesprochene Satzzeichen ersetzt) – ohne das
    Feld zu ändern. Die zwei Helfer kommen von befund_regeln (Aufrufer), damit dieses Modul ohne Abhängigkeiten bleibt."""
    t = str(feld or "")
    if ergebnis_lueckenlos is not None:
        t = ergebnis_lueckenlos(t, None)
    if stt_woerter_befund is not None:
        t = stt_woerter_befund(t)
    return t.strip()
