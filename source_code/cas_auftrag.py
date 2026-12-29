"""CAS-Auftrag von der RaKScribe-Brücke (ris-mods/bruecke, Protokoll 1) — Gegenstelle der EXE, ohne Windows testbar.

Peter 12.10.2026: RaKScribe soll im CAS ohne SpeechMagic laufen. CAS startet über das Dropdown („Digitales Diktat“)
die Brücke; sie legt %LOCALAPPDATA%\\RaKScribe\\cas_auftrag.json ab. RaKScribe holt ihn ab, zeigt oben ein Band
„CAS-Diktat <Nr> (<Benutzer>)“, und EOL schickt den sichtbaren Befund NICHT per Strg+V ins Vordergrundfenster, sondern
als Datei an die Brücke. Ohne Auftrag arbeitet RaKScribe exakt wie bisher.

Dateien (gleiche Namen/Felder wie ris-mods bruecke/auftrag.py — Änderungen immer in BEIDEN Repos):
  cas_auftrag.json            Brücke → RaKScribe {protokoll, auftrag_id, nr, benutzer, bruecke_pid, zeit, testbefund}
  cas_antwort_<id>.json       RaKScribe → Brücke {status: angenommen|fertig|abgebrochen|abgelehnt|ersetzt, …}
  cas_ergebnis_<nr>.txt/.wav  Befund-Markdown (UTF-8) und Aufnahme (PCM 16 bit mono), vor „fertig“ geschrieben
  cas_widerruf_<id>.json      Brücke → RaKScribe: Auftrag zurückgezogen (Zeitgrenze) → Band weg
  cas_leistungen_<id>.json    v3.12.0 (Brücke 1.1.0): CAS-Leistungen des Eintrags, Sekunden NACH dem Auftrag
                              {protokoll, auftrag_id, nr, roh, leistungen:[{kurz, text, appc, modalitaet, seite,
                              vorlage|null, ohne_vorlage, bekannt}], quelle, katalog, ms, zeit, befundstand, bestand} — optional: ohne Datei
                              (ältere Brücke, Abfrage gescheitert) arbeitet RaKScribe wie bisher. Vorrang-Hinweis für die
                              Vorlagenwahl: cas_vorlagen.py.
  cas_ibl_<id>.json           v3.13.0 (Brücke 1.2.0): IB-Lab-Vorbefund-Bausteine des Eintrags, beim Start oder später,
                              bei jeder neuen/aktualisierten Fassung neu geschrieben {protokoll, auftrag_id, nr, quelle,
                              bausteine:[{accno, ziffer, modul, name, modul_name, version, aktualisiert, seiten,
                              befundteil, ergebnis, hinweise, nicht_zugeordnet}], zeit} — optional; Einsetzen nach der KI:
                              ibl_bausteine.py.
  cas_kontext_<id>.json       v3.14.0 (Brücke 2.0.0, RaK-Befund, aus der Datenbank des RIS): {protokoll, auftrag_id, nr,
                              quelle, zuweiser, info, befunder, vorbefund: {nr, datum, untersuchung, text, zeichen, gekuerzt}
                              | null, zeit} — optional. NUR Anzeige: Kopfzeile im Band (Zuweiser, Info) und Fenster
                              „Vorbefund“. Geht nie an die KI und nie ins Protokoll (dort nur Längen).
                              v3.15.0 (Brücke 2.1.0): bei Mammographie ist vorbefund der letzte fertige Mammo-Befund
                              (jedes Mammo-Kürzel) mit werte {acr, birads} der Doppelbefundung → Vorschläge der Mammo-Maske.
                              cas_leistungen kann dann je Leistung „ziffer“ (Accession = Diktatnummer + Ziffer) und
                              „accession“ tragen → exakte Zuordnung der IB-Lab-Bausteine.
kaiscribe-nachbefund-n1 (Georg 17.12.2026, Konzept §16): cas_leistungen trägt optional „befundstand“ (Brücke prüft beim Öffnen
in der CAS-Datenbank, welche Untersuchungen schon einen Befund haben) → nur die offenen Leistungen gehen weiter
(leistungen_aufbereiten/nachbefund.py); „fertig“ trägt dann „nachbefund“ {befundet, offen}.
kaiscribe-nachdiktat-vidierliste-n1 (Georg 29.12.2026): optional „bestand“ = Text des vorhandenen Befunds + Prüfsumme + Stand
(nachdiktat.py); „fertig“ trägt dann bei einer Änderung „korrektur“ {pruefsumme, quelle, art}, nie ins Protokoll.
v3.18.4 (Peter 12.11.2026, RH 38 – Fall ohne Rohtext nicht nachvollziehbar): „fertig“ trägt den Block „nachvollzug“
{stt_roh, diktat, modell, prompt_version, prompt_quelle, vorlagen_stand, vorlagen, ibl_baustein, ibl_module,
ibl_zeilen, kaiscribe, zeit} (nachvollzug()); die Brücke legt ihn in die Merkdatei <Nr>.rakscribe.json auf X: (bleibt in
der Praxis, nie ins Protokoll). Ältere Brücken ignorieren das Feld.
Durch die Dateien wandern nur Diktatnummer und Benutzerkürzel, Leistungskürzel, KI-Messwerte der Untersuchung, ab v3.14.0
Zuweiser/Info/Vorbefund zur Anzeige (und am Ende der Befund selbst) — alles nur lokal.
"""
import io
import json
import os
import re
import time
import wave

PROTOKOLL = 1
AUFTRAG = "cas_auftrag.json"
MAX_ALTER_S = 10 * 60   # älterer, nie abgeholter Auftrag (Brücke abgestürzt) wird ignoriert
# Gleicher Text wie ris-mods bruecke/bruecke.py TESTBEFUND — sichtbar als TEST markiert (Fern-Test ohne Mikrofon).
TESTBEFUND = ("## TEST RaKScribe-Brücke – bitte nicht vidieren\n\n"
              "## Befund\n"
              "TESTBEFUND ohne Diktat und ohne Patientenbezug. Dieser Text prüft nur die Übergabe von RaKScribe an CAS.\n\n"
              "## Ergebnis\n"
              "TEST – bitte nicht vidieren.")


def ordner_standard(umgebung=None):
    umgebung = os.environ if umgebung is None else umgebung
    basis = umgebung.get("LOCALAPPDATA") or os.path.join(os.path.expanduser("~"), "AppData", "Local")
    # bleibt %LOCALAPPDATA%\RaKScribe (kaiscribe-umzug-n1-exe): Austausch mit der Brücke je PC — die gemeinsame EXE auf X:
    # und alte wie neue Brücken müssen denselben Ordner benutzen, bis jede Brücke umgestellt ist.
    return os.path.join(basis, "RaKScribe")


def _json_schreiben(pfad, daten):
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    tmp = f"{pfad}.{os.getpid()}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(daten, f, ensure_ascii=False)
    for i in range(20):
        try:
            os.replace(tmp, pfad)
            return
        except PermissionError:   # Brücke/Virenschutz liest gerade
            if i == 19:
                raise
            time.sleep(0.05)


def _json_lesen(pfad):
    try:
        with open(pfad, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else None
    except (OSError, ValueError):
        return None


def wav_aus_pcm(pcm_bytes, rate=16000):
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm_bytes)
    return buf.getvalue()


def prozess_lebt(pid):
    """Windows: läuft die Brücke noch? Außerhalb von Windows (Mac-Tests) nicht prüfbar → True."""
    try:
        import ctypes
        from ctypes import wintypes
        k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    except (ImportError, AttributeError, OSError):
        return True
    k32.OpenProcess.restype = wintypes.HANDLE
    k32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    k32.GetExitCodeProcess.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
    k32.CloseHandle.argtypes = [wintypes.HANDLE]
    h = k32.OpenProcess(0x1000, False, int(pid))   # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return False
    try:
        code = wintypes.DWORD(0)
        return bool(k32.GetExitCodeProcess(h, ctypes.byref(code))) and code.value == 259   # STILL_ACTIVE
    finally:
        k32.CloseHandle(h)


class Auftrag:
    def __init__(self, d):
        self.auftrag_id = str(d.get("auftrag_id") or "")
        self.nr = str(d.get("nr") or "")
        self.benutzer = str(d.get("benutzer") or "")
        self.bruecke_pid = d.get("bruecke_pid")
        self.zeit = d.get("zeit") or 0
        self.testbefund = bool(d.get("testbefund"))
        self.leistungen = None   # v3.12.0: Liste aus cas_leistungen_<id>.json; None = (noch) keine Datei
        self.ibl = None          # v3.13.0: Bausteine aus cas_ibl_<id>.json (Liste von dicts); None = (noch) keine Datei
        self.ibl_signatur = None  # Größe + Änderungszeit der zuletzt gelesenen Datei (nur bei Änderung neu lesen)
        self.kontext = None      # v3.14.0: dict aus cas_kontext_<id>.json; None = (noch) keine Datei
        self.nachbefund = None   # kaiscribe-nachbefund-n1: nachbefund.Stand (befundete/offene Leistungen) oder None
        self.bestand = None      # kaiscribe-nachdiktat-vidierliste-n1: vorhandener Befund (nachdiktat.aus_bruecke) oder None
        self.ibl_alle = None     # … alle IB-Lab-Bausteine, auch der schon befundeten Untersuchungen („Befund neu“)
        # kaiscribe-georg-2011-n1 (Georg 20.11.2026, Punkt 3): von der Schreibkraft zur Befundung zurückgestellter Befund –
        # die Brücke legt ihn selbst ab (Merkdatei korrektur=True, Formatierer ersetzt den Befundteil); KaiScribe zeigt es nur
        self.zurueckgestellt = bool(d.get("zurueckgestellt"))

    def labels(self):
        """Kurznamen der Leistungen fürs Band (ohne Abrechnungsposten), z. B. ['HWS', 'Schulter re. (Sono)']."""
        import cas_vorlagen as cv
        return [cv.label(l.get("text"), l.get("kurz"), l.get("modalitaet")) for l in (self.leistungen or [])
                if not l.get("ohne_vorlage")]

    def kopfzeile(self, max_info=90):
        """v3.14.0: „Zuweiser: Dr. X · Info: …“ für das Band (nur Anzeige) — leer ohne Kontext."""
        k = self.kontext or {}
        teile = []
        if str(k.get("zuweiser") or "").strip():
            teile.append("Zuweiser: " + " ".join(str(k["zuweiser"]).split()))
        info = " ".join(str(k.get("info") or "").split())
        if info:
            teile.append("Info: " + (info if len(info) <= max_info else info[:max_info - 1].rstrip() + "…"))
        return "  ·  ".join(teile)

    def vorbefund(self):
        """v3.14.0: {nr, datum, untersuchung, text, …} oder None."""
        vb = (self.kontext or {}).get("vorbefund")
        return vb if isinstance(vb, dict) and str(vb.get("text") or "").strip() else None

    def band_text(self):
        t = f"CAS-Diktat {self.nr}" + (f" ({self.benutzer})" if self.benutzer else "")
        labels = self.labels()
        if labels:   # v3.12.0: „CAS-Diktat <Nr> (<Benutzer>) · HWS · Schulter re. (Sono)“
            t += " · " + " · ".join(labels[:4]) + (" · …" if len(labels) > 4 else "")
        if self.zurueckgestellt:
            t += " · " + ZURUECKGESTELLT
        return t


ZURUECKGESTELLT = "zurückgestellt – EOL ersetzt den Befundteil"


def titel_sichern(text):
    """kaiscribe-georg-2011-n1 (Georg 20.11.2026, Punkt 17, RH 67: Titel ging ohne „## “ an CAS → Formatierer ohne
    Überschrift): die Zeile direkt vor „## Befund“ ist der Titel der Untersuchung – steht sie ohne „## “ da (von Hand
    bearbeitet) bzw. als „# …“/„### …“, bekommt sie „## “. Sätze (Punkt am Ende) bleiben unberührt."""
    if not text or "## Befund" not in text:
        return text
    zeilen = text.split("\n")
    for i, z in enumerate(zeilen):
        if z.strip().lower().rstrip(":") != "## befund":
            continue
        j = i - 1
        while j >= 0 and not zeilen[j].strip():
            j -= 1
        if j < 0:
            continue
        t = zeilen[j].strip()
        if t.startswith("## ") or t.endswith((".", "!", "?", ":", ";")) or len(t) > 120:
            continue
        if j > 0 and zeilen[j - 1].strip() and not zeilen[j - 1].strip().startswith("## "):
            continue                     # mitten in einem Absatz – kein Titel
        zeilen[j] = "## " + t.lstrip("#").strip()
    return "\n".join(zeilen)


def heute_diktiert(ordner, nr, jetzt=time.time):
    """kaiscribe-georg-2011-n1 (Georg 20.11.2026, Punkt 23: Doppel-Diktat-Gefahr): Lauf-Dateien <Nr>_<heute>-*.json im
    Lauf-Ordner → Liste der Dateinamen (leer: noch nicht diktiert, Ordner aus/fehlt). Wirft nie."""
    try:
        nr = re.sub(r"[^\w-]", "", str(nr or ""))
        if not nr or not ordner or str(ordner).strip().lower() in ("aus", "0", "nein", "off") or not os.path.isdir(ordner):
            return []
        tag = time.strftime("%Y%m%d", time.localtime(jetzt()))
        return sorted(n for n in os.listdir(ordner) if n.startswith(f"{nr}_{tag}-") and n.endswith(".json"))
    except OSError:
        return []


def heute_diktiert_hinweis(nr, frueher):
    """kaiscribe-senf-korrigieren-pruefzeile-n1 (Georg 20.12.2026: „Diktieren“ in der Vidierliste ging bei KaiScribe-Befunden
    nicht): statt einer Ja/Nein-Frage (hielt den Auftrag auf, Brücke „keine Antwort“) nur ein Hinweis-Text; leer = keiner.
    frueher = heute_diktiert(...)-Liste <Nr>_<JJJJMMTT>-<hhmmss>.json."""
    if not frueher:
        return ""
    m = re.search(r"_\d{8}-(\d{2})(\d{2})", str(frueher[-1]))
    uhr = f" – zuletzt {m.group(1)}:{m.group(2)} Uhr" if m else ""
    return (f"⚠ Fall {nr} heute schon diktiert ({len(frueher)}×{uhr}) – Nachdiktat: EOL gibt den neuen Befund an CAS "
            "(Abbrechen im Band = zurückgeben)")


def leistungen_aufbereiten(liste, befundstand=None, kuerzel=None):
    """kaiscribe-nachbefund-n1 (Konzept §16, Georg 17.12.2026): Leistungen der Brücken-Datei → nur die OFFENEN Leistungen
    (nachbefund.Offene mit .nachbefund). Die eine Stelle für EXE (Kanal), Übung und Paritäts-Gate. Ohne Feld
    „befundstand“ (ältere Brücke) bzw. NACHBEFUND = aus: alle Leistungen, bit-gleich wie bisher."""
    import nachbefund as nbf
    roh = [l for l in liste or [] if isinstance(l, dict) and (l.get("kurz") or l.get("text"))]
    return nbf.offene(roh, befundstand, kuerzel=kuerzel)   # Schalter je Kürzel (NACHBEFUND, Standard rg)


def mit_bestand(leistungen, bestand, kuerzel=None, uebung=None):
    """kaiscribe-nachdiktat-vidierliste-n1 (Georg 29.12.2026): leistungen = leistungen_aufbereiten(…), bestand = Feld „bestand“
    der Brücke (Text des vorhandenen Befunds + Prüfsumme). → (Leistungen fürs Gerüst, Bestand | None). Ohne Bestand (ältere
    Brücke, Schalter aus, Mammo/DEXA) unverändert. Ist alles befundet, gelten wieder alle Leistungen („Befund neu“ und
    Zuordnung), sonst bleiben die offenen (Nachbefund wie bisher) – bestand["offen"]. Eine Stelle für EXE und Übung."""
    import nachbefund as nbf
    import nachdiktat as nd
    st = getattr(leistungen, "nachbefund", None)
    alle = list(st.alle) if st is not None else list(leistungen or [])
    b = nd.aus_bruecke(bestand, alle, kuerzel, uebung)
    if b is None:
        return leistungen, None
    b["alle"], b["vorher"] = alle, leistungen
    b["offen"] = bool(st is not None and st.aktiv and not st.alle_befundet)
    b["unklar"] = bool(st is not None and (st.unklar or st.pruefbar is False))
    return (leistungen if b["offen"] else nbf.Offene(alle)), b


def ibl_aufbereiten(liste, nachbefund_stand=None):
    """kaiscribe-nachbefund-n1: IB-Lab-Bausteine schon befundeter Leistungen fallen weg (sonst brächte das IB-Lab-Gerüst
    die befundete Untersuchung zurück). Ohne aktiven Befundstand: unverändert."""
    import nachbefund as nbf
    return nbf.ibl_filtern(liste, nachbefund_stand)


def entscheidung(aktiv, hat_inhalt):
    """Was mit einem neuen Auftrag passiert, wenn schon einer offen ist (Patientensicherheit: ein Diktat für Patient A
    darf nie still bei Patient B landen). annehmen | ersetzen (alter Auftrag ohne Inhalt) | ablehnen."""
    if aktiv is None:
        return "annehmen"
    return "ablehnen" if hat_inhalt else "ersetzen"


class Kanal:
    def __init__(self, ordner=None, pid=None, version="?", log=None, prozess_lebt=None, jetzt=time.time):
        self.ordner = ordner or ordner_standard()
        self.pid = os.getpid() if pid is None else pid
        self.version = version
        self.log = log or (lambda *a: None)
        self.prozess_lebt = prozess_lebt
        self.jetzt = jetzt

    def abholen(self):
        """Neuen Auftrag aus dem Eingang holen (Datei wird gelöscht). None, wenn keiner da/ungültig/veraltet."""
        pfad = os.path.join(self.ordner, AUFTRAG)
        if not os.path.exists(pfad):
            return None
        d = _json_lesen(pfad)
        if d is None:
            return None                       # halb geschrieben → nächster Takt
        try:
            os.remove(pfad)
        except OSError:
            return None
        a = Auftrag(d)
        if d.get("protokoll") != PROTOKOLL or not a.auftrag_id or not a.nr:
            self.log(f"[CAS] Auftrag verworfen (Protokoll {d.get('protokoll')}, unvollständig)")
            return None
        if self.jetzt() - float(a.zeit or 0) > MAX_ALTER_S:
            self.log(f"[CAS] Auftrag {a.nr} verworfen (älter als {MAX_ALTER_S // 60} min)")
            return None
        if self.prozess_lebt is not None and a.bruecke_pid and not self.prozess_lebt(a.bruecke_pid):
            self.log(f"[CAS] Auftrag {a.nr} verworfen (Brücke läuft nicht mehr)")
            return None
        return a

    def antworten(self, a, status, **mehr):
        d = {"protokoll": PROTOKOLL, "auftrag_id": a.auftrag_id, "nr": a.nr, "status": status,
             "rakscribe_pid": self.pid, "version": self.version, "zeit": self.jetzt()}
        d.update({k: v for k, v in mehr.items() if v is not None})
        _json_schreiben(os.path.join(self.ordner, f"cas_antwort_{a.auftrag_id}.json"), d)
        self.log(f"[CAS] {a.nr}: {status}" + (f" ({mehr.get('grund')})" if mehr.get("grund") else ""))

    def zurueckgezogen(self, a):
        """Grund, wenn die Brücke den Auftrag aufgegeben hat (Widerruf-Datei oder Brücke beendet), sonst None."""
        w = _json_lesen(os.path.join(self.ordner, f"cas_widerruf_{a.auftrag_id}.json"))
        if w is not None:
            return w.get("grund") or "widerrufen"
        if self.prozess_lebt is not None and a.bruecke_pid and not self.prozess_lebt(a.bruecke_pid):
            return "bruecke_beendet"
        return None

    def leistungen_lesen(self, a):
        """v3.12.0: CAS-Leistungen zum Auftrag a (Datei der Brücke). None = (noch) nicht da, halb geschrieben oder
        nicht zu diesem Auftrag; sonst die Liste (darf leer sein). Die Brücke räumt die Datei selbst auf."""
        d = _json_lesen(os.path.join(self.ordner, f"cas_leistungen_{a.auftrag_id}.json"))
        if d is None:
            return None
        if str(d.get("auftrag_id") or "") != a.auftrag_id or str(d.get("nr") or "") != a.nr:
            self.log(f"[CAS] Leistungen verworfen (gehören nicht zu Auftrag {a.nr})")
            return []
        liste = d.get("leistungen")
        if not isinstance(liste, list):
            return []
        out = leistungen_aufbereiten(liste, d.get("befundstand"), kuerzel=a.benutzer)
        st = getattr(out, "nachbefund", None)
        if st is not None and st.pruefbar is not None:
            self.log(f"[CAS] Befundstand {a.nr}: {st.protokoll()}")
        if d.get("bestand") is not None:
            out, a.bestand = mit_bestand(out, d.get("bestand"), a.benutzer)
            if a.bestand is not None:
                self.log(f"[CAS] Bestehender Befund {a.nr}: {len(a.bestand['text'])} Zeichen ({a.bestand['quelle']})"
                         + (", gesperrt" if a.bestand["gesperrt"] else "") + (", eine Untersuchung offen" if a.bestand["offen"] else ""))
                st = getattr(out, "nachbefund", None)
        a.nachbefund = st
        return out

    def kontext_lesen(self, a):
        """v3.14.0: Kontext (Zuweiser, Info, Vorbefund) zum Auftrag a. None = (noch) nicht da, halb geschrieben oder nicht
        zu diesem Auftrag; sonst dict mit den bekannten Feldern. Die Brücke räumt die Datei selbst auf."""
        d = _json_lesen(os.path.join(self.ordner, f"cas_kontext_{a.auftrag_id}.json"))
        if d is None:
            return None
        if str(d.get("auftrag_id") or "") != a.auftrag_id or str(d.get("nr") or "") != a.nr:
            self.log(f"[CAS] Kontext verworfen (gehört nicht zu Auftrag {a.nr})")
            return {}
        vb = d.get("vorbefund")
        if isinstance(vb, dict):
            roh_werte = vb.get("werte")
            je = [{k: str(z.get(k) or "") for k in ("kurz", "untersuchung", "datum", "nr")}   # Kanban #770 (Brücke ab 2.5.57)
                  for z in vb.get("je_leistung") or [] if isinstance(z, dict)][:20]
            vb = {k: vb.get(k) for k in ("nr", "datum", "untersuchung", "text", "zeichen", "gekuerzt", "kurz", "mammo")}
            vb["text"] = str(vb.get("text") or "")
            if je:
                vb["je_leistung"] = je
            # v3.15.0 (Brücke 2.1.0, Mammo-Maske): ACR/BI-RADS der Doppelbefundung des Vorbefunds (nur Anzeige/Vorschlag)
            if isinstance(roh_werte, dict):
                vb["werte"] = {k: str(roh_werte[k]).strip() for k in ("acr", "birads")
                               if roh_werte.get(k) is not None and str(roh_werte[k]).strip()}
        else:
            vb = None
        return {"zuweiser": str(d.get("zuweiser") or ""), "info": str(d.get("info") or ""),
                "befunder": str(d.get("befunder") or ""), "vorbefund": vb, "quelle": str(d.get("quelle") or "")}

    def ibl_lesen(self, a):
        """v3.13.0: IB-Lab-Bausteine zum Auftrag a, nur wenn sich die Datei der Brücke seit dem letzten Lesen geändert hat.
        → Liste (darf leer sein) oder None (keine Datei, unverändert, halb geschrieben, gehört nicht zu diesem Auftrag).
        Die Brücke schreibt die Datei bei jeder neuen Fassung neu und räumt sie selbst auf."""
        pfad = os.path.join(self.ordner, f"cas_ibl_{a.auftrag_id}.json")
        try:
            st = os.stat(pfad)
        except OSError:
            return None
        signatur = (st.st_size, st.st_mtime_ns)
        if signatur == a.ibl_signatur:
            return None
        d = _json_lesen(pfad)
        if d is None:
            return None                       # halb geschrieben → nächster Takt (Signatur bleibt alt)
        a.ibl_signatur = signatur
        if str(d.get("auftrag_id") or "") != a.auftrag_id or str(d.get("nr") or "") != a.nr:
            self.log(f"[CAS] IB-Lab-Bausteine verworfen (gehören nicht zu Auftrag {a.nr})")
            return None
        liste = d.get("bausteine")
        liste = [b for b in liste if isinstance(b, dict)] if isinstance(liste, list) else []
        a.ibl_alle = list(liste)
        return ibl_aufbereiten(liste, getattr(a, "nachbefund", None))

    def ergebnis_schreiben(self, a, text, pcm_bytes=None, rate=16000, test=False, nachvollzug=None, extra=None):
        """EOL: Befund (+ Aufnahme) ablegen, DANACH „fertig“ melden — die Brücke liest nie eine halbe Datei.
        v3.18.4: nachvollzug = Block aus nachvollzug() (oder None = ohne, z. B. Testbefund)."""
        os.makedirs(self.ordner, exist_ok=True)
        txt = os.path.join(self.ordner, f"cas_ergebnis_{a.nr}.txt")
        with open(txt, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        wav = None
        if pcm_bytes:
            wav = os.path.join(self.ordner, f"cas_ergebnis_{a.nr}.wav")
            with open(wav, "wb") as f:
                f.write(wav_aus_pcm(pcm_bytes, rate))
        # kaiscribe-nur-befund-exe-n1: extra = {"ziel": "vidierliste"|"schreibraum", "notizen": [...]} (Nur Befund) –
        # ältere Brücken übergehen unbekannte Felder
        self.antworten(a, "fertig", text_datei=txt, wav_datei=wav, zeichen=len(text), test=bool(test),
                       nachvollzug=nachvollzug or None,
                       **{k: v for k, v in (extra or {}).items() if k not in ("text_datei", "wav_datei", "status")})
        return txt, wav


NACHVOLLZUG_MAX = 20000   # Zeichen je Text (ein Diktat hat selten > 3000)


def nachvollzug(stt_roh, diktat="", modell="", prompt_version="", prompt_quelle="", vorlagen_stand="", vorlagen=None,
                ibl_module=None, ibl_zeilen=0, kaiscribe="", jetzt=time.time):
    """v3.18.4 (RH 38): womit ein Befund entstand — STT-Rohtext (vor der Fehlhör-Liste), Diktat nach der Fehlhör-Liste
    (nur wenn anders), Modell, Prompt-Stand (Marker + Quelle), Vorlagen-Stand (Prüfsumme templates.json) und gewählte
    Vorlagen, IB-Lab-Baustein ja/nein (+ Module, eingesetzte Zeilen), KaiScribe-Version, Zeit."""
    roh = str(stt_roh or "")
    d = str(diktat or "")
    out = {"stt_roh": roh[:NACHVOLLZUG_MAX], "modell": str(modell or ""), "prompt_version": str(prompt_version or ""),
           "prompt_quelle": str(prompt_quelle or ""), "vorlagen_stand": str(vorlagen_stand or ""),
           "vorlagen": [str(v) for v in (vorlagen or []) if v], "ibl_baustein": bool(ibl_module),
           "ibl_module": [str(m) for m in (ibl_module or []) if m], "ibl_zeilen": int(ibl_zeilen or 0),
           "kaiscribe": str(kaiscribe or ""), "zeit": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(jetzt()))}
    if d and d.strip() != roh.strip():
        out["diktat"] = d[:NACHVOLLZUG_MAX]
    if len(roh) > NACHVOLLZUG_MAX:
        out["stt_roh_gekuerzt"] = True
    return out


# ── v3.18.5 Lauf-Protokoll (Peter 12.11.2026, Nachtrag RH 99: Fenster ohne EOL geschlossen → nichts gespeichert, „warum stand
# das im Ergebnis?“ war nicht beantwortbar) ─────────────────────────────────────────────────────────────────────────────
# Je Befund-Lauf eine Datei <Nr>_<JJJJMMTT-HHMMSS>.json im Lauf-Ordner (Standard X:\KaiScribe\Daten\laeufe – solange es
# den nicht gibt X:\RaKScribe\Daten\laeufe, umzug.x_pfad –, config.ini
# LAUF_ORDNER, „aus“ = nie), unabhängig von EOL: nachvollzug() + ergebnis_vorschlag (Befund, wie KaiScribe ihn vorschlug)
# + Nr/Benutzer/Rechner. Bleibt in der Praxis (Netzlaufwerk), nie ins Protokoll; Dateien älter als 30 Tage löscht
# KaiScribe selbst (höchstens einmal je Tag und Prozess). Fehlt das Laufwerk, wird nichts geschrieben (kein Ordner auf C:).
LAUF_ORDNER_STANDARD = "X:\\KaiScribe\\Daten\\laeufe"
LAUF_TAGE = 30
_LAUF_DATEI = re.compile(r"^[\w-]+_\d{8}-\d{6}(?:-\d+)?\.json$")
_aufgeraeumt = {}


def lauf_daten(nachvollzug_block, ergebnis_vorschlag, nr="", benutzer="", rechner=""):
    """Inhalt einer Lauf-Datei: nachvollzug() + Ergebnisvorschlag + Nr/Benutzer/Rechner."""
    d = dict(nachvollzug_block or {})
    d.update({"nr": str(nr or ""), "benutzer": str(benutzer or ""), "rechner": str(rechner or ""),
              "ergebnis_vorschlag": str(ergebnis_vorschlag or "")[:NACHVOLLZUG_MAX]})
    return d


def _laufwerk_da(ordner):
    """Laufwerk des Ordners vorhanden? „X:\\…“ wird auch außerhalb von Windows als Laufwerk erkannt (dort nie da)."""
    m = re.match(r"^([A-Za-z]:)[\\/]", str(ordner))
    if m:
        return os.name == "nt" and os.path.isdir(m.group(1) + "\\")
    lw = os.path.splitdrive(ordner)[0]
    return not lw or os.path.isdir(lw + os.sep)


def laeufe_aufraeumen(ordner, tage=LAUF_TAGE, jetzt=time.time):
    """Lauf-Dateien (nur eigenes Namensmuster) älter als tage löschen → Anzahl gelöscht."""
    grenze = jetzt() - tage * 86400
    n = 0
    try:
        namen = os.listdir(ordner)
    except OSError:
        return 0
    for name in namen:
        if not _LAUF_DATEI.match(name):
            continue
        pfad = os.path.join(ordner, name)
        try:
            if os.path.getmtime(pfad) < grenze:
                os.remove(pfad)
                n += 1
        except OSError:
            pass
    return n


def eol_ordner(lauf_ordner):
    """Kanban #824: Unterordner „eol“ des Lauf-Ordners (abgeschickter Text + Ergänzungs-Abschnitte); aus → None."""
    o = str(lauf_ordner or "").strip()
    if not o or o.lower() in ("aus", "0", "nein", "off"):
        return None
    return o.rstrip("\\/") + ("\\" if "\\" in o else os.sep) + "eol"


def lauf_schreiben(ordner, daten, jetzt=time.time):
    """Eine Lauf-Datei schreiben → Pfad, oder None (aus / Laufwerk fehlt). Wirft nur bei echten Schreibfehlern."""
    if not ordner or str(ordner).strip().lower() in ("aus", "0", "nein", "off"):
        return None
    if not _laufwerk_da(ordner):
        return None
    os.makedirs(ordner, exist_ok=True)
    t = jetzt()
    nr = re.sub(r"[^\w-]", "", str(daten.get("nr") or "")) or "ohne-nr"
    basis = f"{nr}_{time.strftime('%Y%m%d-%H%M%S', time.localtime(t))}"
    pfad = os.path.join(ordner, basis + ".json")
    i = 1
    while os.path.exists(pfad):
        i += 1
        pfad = os.path.join(ordner, f"{basis}-{i}.json")
    _json_schreiben(pfad, daten)
    tag = time.strftime("%Y%m%d", time.localtime(t))
    if _aufgeraeumt.get(ordner) != tag:
        _aufgeraeumt[ordner] = tag
        laeufe_aufraeumen(ordner, jetzt=jetzt)
    return pfad

