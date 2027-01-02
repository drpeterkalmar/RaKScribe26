r"""Abnahme „Nachdiktat aus der Vidierliste“ am Büro-PC: echter CAS-Brief, echtes Word, Testpatient 451898, Kürzel rg.

Läuft mit eigener Testkopie (KaiScribe, Brücke aus dem Quelltext, Formatierer-EXE mit eigenem LOCALAPPDATA); die Ordner auf
X: und die laufenden Dienste bleiben unberührt. Nie vidieren. Jeder schreibende Schritt prüft vorher per SELECT: genau eine
aktive Zeile, Testpatient, nicht vidiert.

Aufruf: py -3.12 -X utf8 nachdiktat_abnahme.py <cfg.json> <plan.json>
cfg:  e2e (diktat_e2e.py), word (befund_oeffnen.ps1, wird mit Rahmen-Prüfsumme kopiert), rakscribe, bruecke, schluessel,
      formatierer, arbeit, briefkasten, q (q.py)
plan: Liste von Schritten, der Reihe nach:
  {"art": "tts", "texte": {"medial.wav": "medial"}}                       Sprachproben (Windows-Stimme)
  {"art": "diktat", "name", "nr", "ablauf": [WAV-Schritte ohne Start/Ende], "eol": true, "nachdiktat": "rg"|"",
   "waehrend": {"nach": "<merke>", "word": [ps1-Argumente] | "tasten": "0.712"}, "mamma_dexa": "rg"|"", "zeigen": ["<merke>", …]}
  {"art": "datei", "nr", "endung": ".rakscribe.txt"|".dexa.txt", "text", "frei": "ersetzen"|"anhaengen"}
                                                 erfundener Text für unseren Eintrag; bei .dexa.txt samt Merkdatei wie vom DEXA-Automaten
  {"art": "datei_weg", "nr", "endungen": [".dexa.txt", ".dexa.json"]}
  {"art": "word", "name", "nr", "args": [ps1-Argumente], "formatierer": true}
  {"art": "dienst", "nr"}                                                 Lese-Dienst gegen direkte Abfrage
  {"art": "stand", "nr"}                                                  CAS-Zeile + Diktat-Dateien
Ausgabe je Schritt „### <name>“ mit Text, Unterschieden und Protokollzeilen; Schlusszeile PLAN=fertig."""
import ctypes
import difflib
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import threading
import time

TP = "451898"
RAHMEN = r"""    $rah = New-Object System.Collections.ArrayList
    for ($ri = 0; $ri -lt $abs.Count; $ri++) { if ($ri -lt $auf -or $ri -gt $zu) { [void]$rah.Add(('{0}|{1}|{2}|{3}' -f $abs[$ri].t, $abs[$ri].f, $abs[$ri].u, $abs[$ri].g)) } }
    foreach ($rs in $doc.Sections) { foreach ($ra in 1..3) { try { [void]$rah.Add('K|' + [string]$rs.Headers.Item($ra).Range.Text) } catch { }; try { [void]$rah.Add('F|' + [string]$rs.Footers.Item($ra).Range.Text) } catch { } } }
    try { foreach ($rs in $doc.Shapes) { [void]$rah.Add(('S|{0}|{1}|{2:0}|{3:0}' -f $rs.Name, $rs.Type, $rs.Width, $rs.Height)) } } catch { }
    try { foreach ($rs in $doc.InlineShapes) { [void]$rah.Add(('I|{0}|{1:0}|{2:0}' -f $rs.Type, $rs.Width, $rs.Height)) } } catch { }
    $rahS = [BitConverter]::ToString((New-Object Security.Cryptography.SHA256Managed).ComputeHash([Text.Encoding]::UTF8.GetBytes((@($rah) -join "`n")))).Replace('-', '').Substring(0, 12)
"""
# -Tippen '^^Zeile|Zeile': Paar-Block der Brust-Briefe (Erst-/Zweitbefunder) wie in den echten Briefen hinter </bf0>:
# '^^' ersetzt Gruß + Unterschrift (häufigster Fall), '^~' steht hinter dem Gruß. Nie im Befundteil, nie vor dem Gruß.
# Dieselben Zeilen anderswo werden vorher entfernt.
TIPP_ANKER = "            } elseif ($ende) {"
TIPP_BLOCK = r"""            } elseif ($Tippen.StartsWith('^^') -or $Tippen.StartsWith('^~')) {
                $bl = $Tippen.Substring(2).Split('|'); $ende = $true
                for ($bi = [int]$doc.Paragraphs.Count; $bi -gt $abs0.auf + 1; $bi--) {
                    $bp = $doc.Paragraphs.Item($bi).Range
                    if ($bl -contains ([string]$bp.Text).Trim()) { [void]$bp.Delete() }
                }
                $g1 = 0; $g2 = 0; $nach = $false
                for ($bi = $abs0.auf + 1; $bi -le [int]$doc.Paragraphs.Count; $bi++) {
                    $bp = $doc.Paragraphs.Item($bi).Range; $bp.TextRetrievalMode.IncludeHiddenText = $true
                    $bt = ([string]$bp.Text).Trim()
                    if ($bt.Contains('</bf0>')) { $nach = $true; continue }
                    if (-not $nach) { continue }
                    if ($bt -match '^(Mit bestem Dank|[Uu]nd .*Gr)') { if (-not $g1) { $g1 = $bi }; $g2 = $bi }
                    elseif ($g2 -and $bt -match 'Dr\.|Prof') { $g2 = $bi; break }
                }
                if (-not $g1) { throw 'kein Gruss gefunden' }
                $pos = [int]$doc.Paragraphs.Item($g2).Range.End
                $txt = ($bl -join "`r")
                $doc.Range($pos, $pos).InsertBefore($txt + "`r")
                if ($Tippen.StartsWith('^^')) {
                    $ps0 = [int]$doc.Paragraphs.Item($g1).Range.Start
                    [void]$doc.Range($ps0, $pos).Delete(); $pos = $ps0
                }
"""
ANKER = "    return [ordered]@{ absaetze_n = $abs.Count;"


def ps1_mit_rahmen(quelle, ziel):
    with open(quelle, "rb") as f:
        t = f.read().decode("utf-8-sig")
    if t.count(ANKER) != 1:
        raise SystemExit("befund_oeffnen.ps1: Ankerzeile nicht gefunden")
    if t.count(TIPP_ANKER) != 1:
        raise SystemExit("befund_oeffnen.ps1: Tipp-Anker nicht gefunden")
    t = t.replace(TIPP_ANKER, TIPP_BLOCK + TIPP_ANKER)
    t = t.replace(ANKER, RAHMEN + ANKER + " rahmen = $rahS; rahmen_n = $rah.Count;")
    with open(ziel, "wb") as f:
        f.write(b"\xef\xbb\xbf" + t.encode("utf-8"))


def text_kennung(text):
    """Wie befund_format._text_kennung (Kennung des DEXA-Texts in der Merkdatei)."""
    z = (text or "").lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    return hashlib.sha256("\n".join(x.rstrip() for x in z).strip("\n").encode("utf-8")).hexdigest()[:16]


def tasten(exe, zeichen):
    """Echte Tasten (Ziffern, Punkt) in das sichtbare Hauptfenster DIESER exe; nur wenn es vorne ist. → Meldung"""
    u, k = ctypes.windll.user32, ctypes.windll.kernel32
    k.OpenProcess.restype = ctypes.c_void_p
    funde = []

    def eins(h, _):
        pid = ctypes.c_ulong()
        u.GetWindowThreadProcessId(ctypes.c_void_p(h), ctypes.byref(pid))
        ph = k.OpenProcess(0x1000, False, pid.value)
        if ph and u.IsWindowVisible(ctypes.c_void_p(h)):
            b, n = ctypes.create_unicode_buffer(600), ctypes.c_ulong(600)
            k.QueryFullProcessImageNameW(ctypes.c_void_p(ph), 0, b, ctypes.byref(n))
            re_ = (ctypes.c_long * 4)()
            u.GetWindowRect(ctypes.c_void_p(h), re_)
            if os.path.normcase(b.value) == os.path.normcase(exe):
                funde.append(((re_[2] - re_[0]) * (re_[3] - re_[1]), h))
        if ph:
            k.CloseHandle(ctypes.c_void_p(ph))
        return True
    u.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)(eins), 0)
    if not funde:
        return "kein Fenster"
    h = max(funde)[1]
    u.GetForegroundWindow.restype = ctypes.c_void_p
    u.keybd_event(0x12, 0, 0, 0)          # Alt: erlaubt SetForegroundWindow
    u.SetForegroundWindow(ctypes.c_void_p(h))
    u.keybd_event(0x12, 0, 2, 0)
    time.sleep(1.0)
    if u.GetForegroundWindow() != h:
        return "Fenster nicht vorne – nichts getippt"
    for z in zeichen:
        vk = u.VkKeyScanW(ctypes.c_wchar(z)) & 0xFF
        u.keybd_event(vk, 0, 0, 0)
        u.keybd_event(vk, 0, 2, 0)
        time.sleep(0.15)
    return f"{len(zeichen)} Tasten"


def unterschied(a, b):
    """Nur die geänderten Stellen, je Zeile: −alt / +neu."""
    return [z for z in difflib.ndiff((a or "").split("\n"), (b or "").split("\n")) if z[:2] in ("- ", "+ ")]


def teil_text(teil):
    return "\n".join(str(z.get("t") if isinstance(z, dict) else z) for z in teil or [])


class Abnahme:
    def __init__(self, cfg):
        self.c = cfg
        sys.path.insert(0, os.path.dirname(cfg["e2e"]))
        spec = importlib.util.spec_from_file_location("diktat_e2e", cfg["e2e"])
        self.m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.m)
        self.m.BENUTZER = "rg"
        self.m.sicherung = self.sicherung
        self.db = self.m.Db(cfg["q"])
        os.makedirs(cfg["arbeit"], exist_ok=True)
        os.makedirs(cfg["briefkasten"], exist_ok=True)
        self.audio = os.path.join(cfg["arbeit"], "audio")
        os.makedirs(self.audio, exist_ok=True)
        self.ps1 = os.path.join(cfg["arbeit"], "oeffnen_rahmen.ps1")
        ps1_mit_rahmen(cfg["word"], self.ps1)
        self.flad = os.path.join(cfg["arbeit"], "fmt_lad")
        self.fmt = None

    # ── Sicherung ──
    def sicherung(self, db, nr, wiederholung=False, dateien_vorher=None):
        try:
            e = self.m.eintrag(db, nr)
        except Exception as ex:      # noqa: BLE001
            return False, f"Datenbank nicht lesbar: {ex}", None
        z = e["zeile"]
        if not z:
            return False, f"{e['zeilen']} aktive Zeilen", e
        if str(z.get("patientid", "")).strip() != TP:
            return False, "NICHT der Testpatient", e
        if str(z.get("obgelesen", "")).strip().upper() == "J":
            return False, "schon vidiert", e
        return True, "ok", e

    def pruefe(self, nr):
        ok, grund, e = self.sicherung(self.db, nr)
        if not ok:
            raise RuntimeError(f"SICHERUNG {nr}: {grund}")
        return e["zeile"]

    def dateien(self, nr):
        out = {}
        for d in self.m.dateien(self.m.DIKTAT_ORDNER, nr):
            p = os.path.join(self.m.DIKTAT_ORDNER, d["name"])
            try:
                with open(p, "rb") as f:
                    out[d["name"]] = hashlib.sha256(f.read()).hexdigest()[:10]
            except OSError as e:
                out[d["name"]] = str(e)[:40]
        return out

    def dateien_diff(self, a, b):
        return [("neu " if n not in a else "anders ") + n for n in b if a.get(n) != b[n]] + ["weg " + n for n in a if n not in b]

    # ── Schritte ──
    def tts(self, s):
        for name, text in s["texte"].items():
            p = os.path.join(self.audio, name)
            ps = ("Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                  "$s.SelectVoiceByHints('NotSet','NotSet',0,[Globalization.CultureInfo]'de-DE'); $s.Rate = -1; "
                  "$f = New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(16000,'Sixteen','Mono'); "
                  f"$s.SetOutputToWaveFile('{p}', $f); $s.Speak('{text}'); $s.Dispose(); $s = $null")
            r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, timeout=60)
            print(name, self.m.wav_sekunden(p), (r.stderr or "").strip()[:200])

    def word_lauf(self, name, nr, args):
        self.pruefe(nr)
        aus = os.path.join(self.c["arbeit"], f"word_{name}.json")
        if os.path.exists(aus):
            os.replace(aus, aus + ".alt")
        cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", self.ps1, "-Nr", nr, "-Kuerzel", "rg",
               "-DialogOk", "-CasspeechDarfLaufen", "-Aus", aus] + [str(x) for x in args]
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=420)
        d = self.m.json_lesen(aus) or {}
        if not d:
            print("  Ausgabe:", (r.stdout or "")[-1500:], (r.stderr or "")[-800:])
        return d

    def formatierer_an(self):
        if self.fmt is not None and self.fmt.poll() is None:
            return
        o = os.path.join(self.flad, "RaK-Befund")
        os.makedirs(o, exist_ok=True)
        with open(os.path.join(o, "RaKScribe-Format.ini"), "w", encoding="utf-8") as f:
            f.write(f"protokoll_spiegeln = nein\nkuerzel_fenster = nein\nki = aus\ndb_briefkasten = {self.c['briefkasten']}\n"
                    f"dexa_freigabe = {os.path.join(self.c['arbeit'], 'dexa_an.txt')}\n"
                    f"dexa_liste = {os.path.join(self.c['arbeit'], 'dexa_liste.txt')}\n")
        with open(os.path.join(self.c["arbeit"], "dexa_an.txt"), "w", encoding="utf-8") as f:
            f.write("Abnahme\n")
        self.fmt = subprocess.Popen([self.c["formatierer"], "--still", "--neustart"], cwd=self.c["arbeit"],
                                    env=dict(os.environ, LOCALAPPDATA=self.flad))
        time.sleep(15)
        print("  Formatierer an, Ende:", self.fmt.poll())

    def formatierer_aus(self):
        if self.fmt is not None and self.fmt.poll() is None:
            subprocess.run(["taskkill", "/PID", str(self.fmt.pid), "/T", "/F"], capture_output=True, timeout=30)
            time.sleep(2)
        self.fmt = None

    def format_log(self):
        try:
            with open(os.path.join(self.flad, "RaK-Befund", "format.log"), encoding="utf-8", errors="replace") as f:
                return f.read().splitlines()
        except OSError:
            return []

    def word_zeigen(self, d):
        e, a = d.get("ergebnis") or {}, d.get("absaetze") or {}
        if not isinstance(e, dict):
            e = d
        print("  Status:", e.get("status"), "|", e.get("grund") or e.get("text") or e.get("meldung"), "| getippt", e.get("getippt"),
              "| Automatik nach", e.get("automatik_s"), "s | gespeichert", e.get("gespeichert"))
        for w in ("vorher", "nachher", "zweiter"):
            k = e.get(w) or {}
            if k:
                print(f"  {w}: " + ", ".join(f"{x}={k.get(x)}" for x in ("kennung", "rahmen", "rahmen_n", "qr", "bilder", "inline",
                                                                      "cas_zeilen", "zeichen", "gruss")))
        v, n = teil_text(a.get("vorher")), teil_text(a.get("nachher"))
        print("  --- Befundteil nachher ---\n" + n + "\n  --- geändert ---\n" + "\n".join(unterschied(v, n)) + "\n  ---")

    def word(self, s):
        if s.get("formatierer", True):
            self.formatierer_an()
        else:
            self.formatierer_aus()
        vor, n0 = self.dateien(s["nr"]), len(self.format_log())
        d = self.word_lauf(s["name"], s["nr"], s.get("args") or ["-Modus", "lesen"])
        self.word_zeigen(d)
        print("  format.log:\n" + "\n".join("   " + z[:330] for z in self.format_log()[n0:][-25:]))
        print("  Dateien:", self.dateien_diff(vor, self.dateien(s["nr"])))

    def datei(self, s):
        self.pruefe(s["nr"])
        pfad = os.path.join(self.m.DIKTAT_ORDNER, s["nr"] + s["endung"])
        with open(pfad, "wb") as f:
            f.write(s["text"].encode("utf-8"))
        if s["endung"] == ".dexa.txt":
            md = text_kennung(s["text"])
            j = {"vollstaendig": {"ok": True, "md": md, "fehlt": []}}
            if s.get("frei"):
                j["dexa_frei"] = {"art": s["frei"], "md": md, "station": os.environ.get("COMPUTERNAME", ""), "bis": time.time() + 1800}
            with open(pfad[:-4] + ".json", "w", encoding="utf-8") as f:
                json.dump(j, f)
        print("  abgelegt:", sorted(self.dateien(s["nr"])))

    def datei_weg(self, s):
        self.pruefe(s["nr"])
        for e in s["endungen"]:
            p = os.path.join(self.m.DIKTAT_ORDNER, s["nr"] + e)
            if os.path.exists(p):
                os.remove(p)
        print("  noch da:", sorted(self.dateien(s["nr"])))

    def diktat(self, s):
        m, c, nr = self.m, self.c, s["nr"]
        self.formatierer_aus()
        ablauf = [{"warte_auf": "cas", "timeout_s": 120}, {"warte_auf": "leistungen", "timeout_s": 60}, {"warte_s": 6},
                  {"merke": "offen"}] + s["ablauf"]
        ablauf += ([{"taste": "EOL"}, {"warte_s": 3}, {"merke": "eol_gleich"}, {"warte_auf": "kein_cas", "timeout_s": 120},
                    {"merke": "nach_eol"}] if s.get("eol", True) else [])
        ablauf += [{"ende": True}]
        m.FAELLE[s["name"]] = {"titel": s["name"], "eol": bool(s.get("eol", True)), "abschnitte": 1, "ablauf": ablauf}
        nd, md = s.get("nachdiktat", "rg"), s.get("mamma_dexa", "")
        self.config(nd, md)
        zus = f"nachdiktat = {nd}; nachdiktat_mamma_dexa = {md}; autorun = nein; db_briefkasten = {c['briefkasten']}; protokoll_spiegeln = nein; eol_signal = nein; sm_waechter = aus"

        class A:
            arbeit, diktatordner, wiederholung, audio = c["arbeit"], m.DIKTAT_ORDNER, True, self.audio
            rakscribe, bruecke, schluessel, deskriptor, formatierer = c["rakscribe"], c["bruecke"], c["schluessel"], None, ""
            ini_zusatz, titel_enthaelt = zus, None
        A.nr = nr
        vor, erg = self.dateien(nr), {}

        def los():
            try:
                erg["r"] = m.lauf(s["name"], A, self.db)
            except Exception as e:      # noqa: BLE001
                erg["fehler"] = repr(e)
        t = threading.Thread(target=los)
        t.start()
        w = s.get("waehrend")
        if w:
            zust = os.path.join(c["arbeit"], s["name"], "zustand.json")
            t.join(15)          # der Lauf räumt zuerst seinen alten Ordner – gleichzeitiges Lesen gab „Zugriff verweigert“ (02.01.2027)
            da = m.warten_auf(lambda: not t.is_alive() or self.merke(m.json_lesen(zust), w["nach"]), 300, 1.0)
            print("  Während des Diktats, Zustand da:", da)
            if t.is_alive() and w.get("tasten"):
                print("  Tasten:", tasten(c["rakscribe"], w["tasten"]))
            elif t.is_alive():
                self.word_zeigen(self.word_lauf(s["name"] + "_w", nr, w["word"]))
        t.join(1100)
        r = erg.get("r") or {}
        with open(os.path.join(c["arbeit"], s["name"], "ergebnis.json"), "w", encoding="utf-8") as f:
            json.dump(r, f, ensure_ascii=False, indent=1)
        print("  Fehler:", erg.get("fehler") or r.get("fehler") or "-", "| Exit", r.get("exit"), "| beendet", r.get("beendet"))
        z, letzter = r.get("zustand") or {}, None
        for x in ablauf:
            if "merke" not in x:
                continue
            st = self.merke(z, x["merke"]) or {}
            text = st.get("result_voll")
            info = {k: st.get(k) for k in ("status_text", "hinweis", "job_zustand", "markiert", "transcript", "nachdiktat", "nur_befund", "cas_hinweise", "cursor") if st.get(k)}
            print(f"  [{x['merke']}] " + json.dumps(info, ensure_ascii=False)[:2500])
            if letzter is None:
                print("  --- Text in KaiScribe ---\n" + str(text) + "\n  ---")
            elif text != letzter and x["merke"] != "nach_eol":
                print("\n".join("     " + y for y in unterschied(letzter, text)))
            letzter = text if text is not None else letzter
        print("  bruecke.log:\n" + "\n".join("   " + y[:300] for y in r.get("bruecke_log") or [] if re.search(
            r"bestand|Nachdiktat|nachdiktat|Ablage|abgelegt|ÄNDER|Änderung|korrektur|abgebrochen|Fehler|FEHLER|rror|Exit|fertig|DB|JobFin", y)))
        log = m.log_zeilen(os.path.join(os.path.dirname(c["rakscribe"]), "rakscribe.log"), r.get("start"))
        print("  rakscribe.log:\n" + "\n".join("   " + y[:300] for y in log if re.search(
            r"\[(CAS|WAV|ERROR|STT|CHIRP3|CURSOR|ND|NB|EINFUEGEN|SELBSTTEST)\]|Nachdiktat|Traceback|Error", y))[-9000:])
        nach = self.dateien(nr)
        print("  Dateien:", self.dateien_diff(vor, nach), "| alle:", sorted(nach))
        if any(nr + ".rakscribe.txt" in d for d in self.dateien_diff(vor, nach)):
            print("  --- abgelegt ---\n" + str(m.text_lesen(os.path.join(m.DIKTAT_ORDNER, nr + ".rakscribe.txt"))) + "\n  ---")
            print("  Merkdatei:", json.dumps({k: v for k, v in (m.json_lesen(os.path.join(m.DIKTAT_ORDNER, nr + ".rakscribe.json")) or {}).items()
                                              if k in ("korrektur", "zurueckgestellt", "version")}, ensure_ascii=False))

    def config(self, nd, md=""):
        p = os.path.join(os.path.dirname(self.c["rakscribe"]), "config.ini")
        with open(p, encoding="utf-8-sig") as f:
            z = [x for x in f.read().splitlines() if not re.match(r"\s*(NACHDIKTAT|NUR_BEFUND_ZIEL_DATEI)\w*\s*=", x, re.I)]
        i = next(k for k, x in enumerate(z) if x.strip().upper() == "[SETTINGS]")
        z[i + 1:i + 1] = ([f"NACHDIKTAT = {nd}"] if nd else []) + (
            [f"NACHDIKTAT_MAMMA_DEXA = {md}"] if md else []) + [
            "NUR_BEFUND_ZIEL_DATEI = " + os.path.join(self.c["arbeit"], "nur_befund_ziel.json")]
        with open(p, "w", encoding="utf-8") as f:
            f.write("\n".join(z) + "\n")

    @staticmethod
    def merke(o, name):
        """Stand „merke:<name>“ irgendwo im Selbsttest-JSON."""
        if isinstance(o, dict):
            for k, v in o.items():
                if isinstance(v, dict) and (k == name or k.endswith((":" + name, "#" + name))):
                    return v
            for v in o.values():
                t = Abnahme.merke(v, name)
                if t:
                    return t
        return None

    def dienst(self, s):
        """Lese-Dienst (eigener Briefkasten, eigenes Protokoll) gegen die direkte Abfrage: gleicher Bestand?"""
        cas = os.path.join(os.path.dirname(self.c["bruecke"]), "casdb.py")
        log = os.path.join(self.c["arbeit"], "dienst.log")
        p = subprocess.Popen([sys.executable, "-X", "utf8", cas, "--dienst", "--briefkasten", self.c["briefkasten"], "--log", log,
                              "--sekunden", "90"], cwd=self.c["arbeit"])
        try:
            time.sleep(8)
            sys.path.insert(0, os.path.dirname(cas))
            import casdb
            import bestand
            a = casdb.Auskunft(casdb.Einstellungen({"db_briefkasten": self.c["briefkasten"], "db_frist_s": "30"}), wer="abnahme nachdiktat")
            aus = {}
            for weg, r in (("dienst", a.briefkasten.fragen(s["nr"], 30.0, ("besuch", "bestand"))),
                           ("direkt", a.direkt.fragen(s["nr"], ("besuch", "bestand")))):
                d, grund = bestand.bauen(r.daten, self.m.DIKTAT_ORDNER, s["nr"], **({"mamma_dexa": True} if s.get("mamma_dexa") else {})) if r.ok else (None, r.fehler)
                aus[weg] = d
                print(f"  {weg}: ok={r.ok} {grund or ''}", {k: v for k, v in (d or {}).items() if k != "text"}, len((d or {}).get("text") or ""))
            print("  gleich:", bool(aus["dienst"]) and aus["dienst"] == aus["direkt"])
        finally:
            p.wait(120)
            with open(log, encoding="utf-8", errors="replace") as f:
                print("  dienst.log:\n" + "\n".join("   " + z[:240] for z in f.read().splitlines()[-20:]))

    def stand(self, s):
        print("  ", json.dumps(self.m.eintrag(self.db, s["nr"]).get("zeile")), sorted(self.dateien(s["nr"])))

    def plan(self, schritte):
        try:
            for s in schritte:
                print(f"\n### {s.get('name') or s['art']} ({s['art']} {s.get('nr', '')}) {time.strftime('%H:%M:%S')}", flush=True)
                try:
                    getattr(self, s["art"])(s)
                except Exception as e:      # noqa: BLE001 — nächster Schritt trotzdem, außer die Sicherung schlägt an
                    print("  SCHRITT ROT:", repr(e))
                    if "SICHERUNG" in str(e):
                        raise
                sys.stdout.flush()
        finally:
            self.formatierer_aus()
        print("\nPLAN=fertig")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8-sig") as fh:
        CFG = json.load(fh)
    with open(sys.argv[2], encoding="utf-8-sig") as fh:
        PLAN = json.load(fh)
    Abnahme(CFG).plan(PLAN)
