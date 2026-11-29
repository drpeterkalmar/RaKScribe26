"""Gate v3.11.0 (Bereitschaft, Peter 13.10.2026: „als Symbol in der Taskleiste warten, bis der nächste Befund diktiert
werden soll“; Nachtrag 1: X: gibt es erst nach dem CAS-Login → lokaler Starter).
Teil 1: source_code/bereitschaft.py — Starter-Skript (wartet auf die EXE, startet --minimiert, Frist), Verknüpfung
anlegen/entfernen/nachziehen mit Attrappe statt Windows Script Host, Signal „nach vorne“, Argumente.
Teil 2: echter Ablauf aus RaKScribe.py mit Attrappen (exe_stubs): nach EOL im CAS-Modus (v3.12.0: nach der Bestätigung) minimieren (nur wenn
nichts Neues begonnen hat, Menü-Option), ohne CAS-Auftrag nichts; zweiter Start → nach vorne; ohne Schlüssel gewartet →
Hinweis beim Auftrag; Menü-Haken Autostart; main(): Einzelinstanz, --minimiert → Taskleisten-Symbol; Prompt-Hinweis
nicht aus dem minimierten Fenster. Den echten Starter auf Windows prüft tests/windows/exe_ui_test.py (Fall G).
Synthetische Texte, keine Patientendaten.  Aufruf: /usr/bin/python3 tests/offline/test_bereitschaft.py"""
import json, os, pathlib, re, subprocess, sys, tempfile, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import exe_stubs as S  # noqa: E402

mod = S.lade_rakscribe()
mod.keys_ready = lambda: True
mod._get_stt_access_token = lambda: "token"
mod._fokus_ist_eigenes_fenster = lambda: False
mod._chirp3_worker = lambda pcm, sr, loc, token: "Kniegelenk rechts in 2 Ebenen unauffällig."
mod._llm_aufruf = lambda p: "## Kniegelenk rechts\n\n## Befund\nKleiner Gelenkerguss.\n\n## Ergebnis\nKleiner Gelenkerguss."
bs, cas, js = mod._bs, mod._cas, mod._js
fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else detail)
    fails += (not ok)


TMP = pathlib.Path(tempfile.mkdtemp(prefix="rks_bereit_"))
X_EXE = "X:\\RaKScribe\\rakscribe26.exe"

# ───────────────────────────── Teil 1: Modul ─────────────────────────────
check("--minimiert erkannt (auch groß/mit Leerzeichen), sonst nicht",
      bs.minimiert_gewuenscht(["--minimiert"]) and bs.minimiert_gewuenscht(["x", " --MINIMIERT "])
      and not bs.minimiert_gewuenscht([]) and not bs.minimiert_gewuenscht(["--minimiert-nicht"]))

st = bs.starter_vbs(X_EXE)
check("Starter: wartet auf genau diese EXE (Const EXE)", 'Const EXE = "X:\\RaKScribe\\rakscribe26.exe"' in st)
check("Starter: Takt 10 s, Frist 4 h", "Const TAKT_S = 10\r\n" in st and "Const FRIST_S = 14400\r\n" in st
      and "WScript.Sleep TAKT_S * 1000" in st and 'DateDiff("s", runde, Now) >= FRIST_S' in st)
check("Starter: startet minimiert ohne Fokus (--minimiert, Fensterstil 7, nicht warten)",
      'sh.Run """" & EXE & """ --minimiert", 7, False' in st)
check("Starter: prüft vor dem Start, ob KaiScribe schon läuft (KaiScribe.exe + Übergang rakscribe26, nur eigener Benutzer)",
      "If KaiScribeLaeuft() Then" in st and ("WHERE Name LIKE 'KaiScribe.exe' OR Name LIKE 'KaiScribe (%' "
                                             "OR Name LIKE 'rakscribe26%' OR Name = 'rakscribe26.exe'") in st
      and "p.GetOwner(benutzer, domaene)" in st and 'CreateObject("WScript.Network").UserName' in st)
_kl = st[st.index("Function KaiScribeLaeuft()"):]
_kl = _kl[:_kl.index("End Function")]
check("Starter (waechter-zaehlt-nicht-n1, CASWS10 24.11.): der SpeechMagic-Wächter (--sm-waechter) zählt NICHT als "
      "„KaiScribe läuft“ – Befehlszeile klein, InStr, erst danach GetOwner; Null-Befehlszeile = kein Wächter",
      'zeile = LCase(p.CommandLine & "")' in _kl and 'If InStr(zeile, "--sm-waechter") = 0 Then' in _kl
      and _kl.index('InStr(zeile, "--sm-waechter")') < _kl.index("p.GetOwner(benutzer, domaene)")
      and "Dim wmi, p, rc, benutzer, domaene, ich, zeile" in _kl and bs.WAECHTER_ARG == "--sm-waechter"
      and _kl.count("If ") == _kl.count("End If") + _kl.count(" Then KaiScribeLaeuft = True")
      + _kl.count("Then Exit Function"), _kl)
check("Starter: endet, wenn der Haken aus ist (Skript gelöscht)", "If Not fso.FileExists(WScript.ScriptFullName) Then" in st)
check("Starter: keine Kopie der EXE, außer der EXE nur die CAS-Abfrage (PowerShell, unsichtbar, wartet)",
      "CopyFile" not in st and st.count("sh.Run") == 2 and "rc = sh.Run(CAS_PS, 0, True)" in st
      and 'Const CAS_PS = "powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -WindowStyle Hidden' in st)
# v3.18.12 Starter 2 (Büro-PC-Neustart 14.11.: X: wurde 1 s nach dem Start neu verbunden, KaiScribe war weg)
check("Starter 2: Kennung, CAS höchstens 120 s, 15 s Ruhe, Prüfung nach 90 s, bis 3 Nachstarts",
      st.startswith("' KaiScribe-Starter 3 ") and "Const CAS_MAX_S = 120\r\n" in st and "Const RUHE_S = 15\r\n" in st
      and "Const PRUEF_S = 90\r\n" in st and "Const NACHSTARTS = 3\r\n" in st)
ps = bs._cas_ps()
check("CAS-Abfrage: nur eigene Sitzung, CasMed/Cas, Hauptfenster „CAS - *“, Rückgabe 0/1/2, ohne doppelte Anführungszeichen",
      '"' not in ps and "Get-Process -Name CasMed,Cas" in ps and "$_.SessionId -eq $s" in ps
      and "-like 'CAS - *'" in ps and "{exit 0}" in ps and "{exit 2}" in ps and ps.endswith("exit 1")
      and 'Const CAS_PS = "' + bs._vbs("powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -WindowStyle Hidden "
                                        '-Command "' + ps + '"') + '"' in st)
check("Starter 2: Ablauf EXE da → läuft schon? → CAS abwarten → Ruhe → EXE noch da? → Start → Prüfung",
      re.search(r"Do\r\n  WarteAufExe\r\n  If KaiScribeLaeuft\(\) Then\r\n.*?  WarteAufCas\r\n  WScript\.Sleep RUHE_S \* 1000\r\n"
                r"  WarteAufExe\r\n  If KaiScribeLaeuft\(\) Then\r\n.*?sh\.Run .*?WScript\.Sleep PRUEF_S \* 1000\r\n"
                r"  If KaiScribeLaeuft\(\) Then\r\n.*?versuch = versuch \+ 1\r\n  If versuch > NACHSTARTS Then", st, re.S)
      is not None)
check("Starter 2: Protokollzeilen für CAS-Warten, Prüfung, Nachstart, Aufgeben",
      all(t in st for t in ('"CAS meldet sich gerade an – warte auf das Hauptfenster (höchstens " & CAS_MAX_S & " s)"',
                            '"CAS-Hauptfenster nach " & CAS_MAX_S & " s nicht da – starte trotzdem"',
                            '"CAS angemeldet nach "', '"läuft " & PRUEF_S & " s nach dem Start" & Versuchstext()',
                            '" s nach dem Start nicht – Nachstart " & versuch & "/" & NACHSTARTS',
                            '"aufgegeben: läuft auch nach " & NACHSTARTS & " Nachstarts nicht"',
                            '"KaiScribe läuft schon – nichts zu tun"', '"KaiScribe läuft inzwischen – nichts zu tun"')))
check("Starter: eine künftige KaiScribe-Bruecke.exe zählt NICHT als laufende KaiScribe (kein „KaiScribe%“)",
      "LIKE 'KaiScribe%'" not in st and not bs._umzug.ist_kaiscribe_prozess("KaiScribe-Bruecke.exe")
      and all(bs._umzug.ist_kaiscribe_prozess(n) for n in ("KaiScribe.exe", "kaiscribe (1).exe", "rakscribe26.exe",
                                                           "RaKScribe26 (2).exe")))
check("Starter 2: Frist je Runde (X: kann nach dem Start wieder fehlen), Haken-aus-Prüfung in der Warterunde",
      "Sub WarteAufExe()" in st and 'If DateDiff("s", runde, Now) >= FRIST_S Then' in st
      and st.count("If Not fso.FileExists(WScript.ScriptFullName) Then") == 1
      and st.index("If Not fso.FileExists(WScript.ScriptFullName) Then") > st.index("Sub WarteAufExe()"))
check("Starter 2: PowerShell fehlt/gesperrt → CAS gilt als nicht da (kein Blockieren)",
      re.search(r"Function CasZustand\(\)\r\n.*?CasZustand = 0\r\n  On Error Resume Next\r\n  rc = sh\.Run\(CAS_PS, 0, True\)"
                r"\r\n  If Err\.Number = 0 Then\r\n    If rc = 1 Or rc = 2 Then CasZustand = rc", st, re.S) is not None)
check("Starter 2: Zeiten für Tests einstellbar",
      all(f"Const {k} = {v}\r\n" in bs.starter_vbs(X_EXE, cas_max_s=10, ruhe_s=1, pruef_s=45, nachstarts=2)
          for k, v in (("CAS_MAX_S", 10), ("RUHE_S", 1), ("PRUEF_S", 45), ("NACHSTARTS", 2))))
check("Starter: nur Windows-Zeilenenden", "\n" not in st.replace("\r\n", ""))
check("Starter: gleicher Pfad = gleicher Text, anderer Pfad = anderer Text",
      bs.starter_vbs(X_EXE) == st and bs.starter_vbs("C:\\RaKScribe\\rakscribe26.exe") != st)


def bloecke_ok(text):
    """grobe VBScript-Prüfung: Blöcke If/Do/Function/Sub sind geschlossen (einzeilige If … Then x zählen nicht)."""
    stapel = []
    for z in text.splitlines():
        z = z.strip()
        if not z or z.startswith("'"):
            continue
        if re.match(r"^If .* Then$", z):
            stapel.append("If")
        elif z in ("Else",) or z.startswith("ElseIf "):
            if not stapel or stapel[-1] != "If":
                return False
        elif z == "End If":
            if not stapel or stapel.pop() != "If":
                return False
        elif z == "Do":
            stapel.append("Do")
        elif z == "Loop":
            if not stapel or stapel.pop() != "Do":
                return False
        elif z.startswith("For Each "):
            stapel.append("For")
        elif z == "Next":
            if not stapel or stapel.pop() != "For":
                return False
        elif z.startswith("Function "):
            stapel.append("Function")
        elif z == "End Function":
            if not stapel or stapel.pop() != "Function":
                return False
        elif z.startswith("Sub "):
            stapel.append("Sub")
        elif z == "End Sub":
            if not stapel or stapel.pop() != "Sub":
                return False
    return not stapel


check("Starter: VBScript-Blöcke vollständig (If/Do/For/Function/Sub)", bloecke_ok(st))
for pfad in ("C:\\Users\\Jürgen Groß\\Downloads\\rakscribe26 (1).exe", "\\\\casmed\\casmed$\\RaKScribe\\rakscribe26.exe",
             "D:\\O'Brien\\RaKScribe.exe"):
    check(f"Starter merkt sich den Pfad: {pfad}", bs.starter_exe_lesen(bs.starter_vbs(pfad)) == pfad)
check("Apostroph im Dateinamen: WQL maskiert", "Name = 'RaKScribe.exe'" in bs.starter_vbs("D:\\O'Brien\\RaKScribe.exe")
      and "Name = 'Rak\\'s.exe'" in bs.starter_vbs("D:\\x\\Rak's.exe"))
kurz = bs.starter_vbs("/tmp/nie_da/rakscribe26.exe", takt_s=2, frist_s=12)
check("Starter für den Frist-Test: Takt 2 s, Frist 12 s", "Const TAKT_S = 2\r\n" in kurz and "Const FRIST_S = 12\r\n" in kurz
      and "Gibt nach 12 s" in kurz and "Gibt nach 4 h" in st)

vk = bs.verknuepfung_vbs("C:\\Users\\Jürgen\\Startup\\RaKScribe.lnk", "C:\\Windows\\System32\\wscript.exe",
                         '//B //Nologo "C:\\Users\\Jürgen\\AppData\\Roaming\\RaKScribe\\warte_auf_x.vbs"',
                         "C:\\Users\\Jürgen\\AppData\\Roaming\\RaKScribe", symbol=X_EXE)
check("Verknüpfung: wscript.exe mit dem Starter (Anführungszeichen verdoppelt), Symbol der EXE, Rückgabe 0/1",
      'sh.CreateShortcut("C:\\Users\\Jürgen\\Startup\\RaKScribe.lnk")' in vk
      and 'v.TargetPath = "C:\\Windows\\System32\\wscript.exe"' in vk
      and 'v.Arguments = "//B //Nologo ""C:\\Users\\Jürgen\\AppData\\Roaming\\RaKScribe\\warte_auf_x.vbs"""' in vk
      and 'v.IconLocation = "X:\\RaKScribe\\rakscribe26.exe,0"' in vk and "v.Save" in vk
      and "WScript.Quit 1" in vk and vk.rstrip().endswith("WScript.Quit 0") and bloecke_ok(vk))
check("wscript.exe aus %SystemRoot%", bs.wscript_pfad({"SystemRoot": "C:\\WINDOWS"}) == "C:\\WINDOWS\\System32\\wscript.exe"
      and bs.wscript_pfad({}) == "C:\\Windows\\System32\\wscript.exe")
check("Autostart-Ordner ohne Windows-API: %APPDATA%\\…\\Startup",
      bs.autostart_ordner({"APPDATA": "/a"}) == os.path.join("/a", "Microsoft", "Windows", "Start Menu", "Programs", "Startup"))

p = TMP / "umlaut.vbs"
bs.vbs_schreiben(str(p), "' Grüße\nZeile 2\r\n")
roh = p.read_bytes()
check("Skripte als UTF-16 mit BOM und CRLF (Windows Script Host liest Umlaute)", roh[:2] == b"\xff\xfe"
      and roh[2:].decode("utf-16-le") == "' Grüße\r\nZeile 2\r\n" and bs.vbs_lesen(str(p)) == "' Grüße\r\nZeile 2\r\n")


class WshAttrappe:
    """Statt wscript.exe: liest das Einmal-Skript wie der Windows Script Host und „speichert“ die Verknüpfung als JSON."""
    def __init__(self, code=0, anlegen=True, fehler=None):
        self.code, self.anlegen, self.fehler, self.aufrufe = code, anlegen, fehler, []

    def __call__(self, skript):
        text = bs.vbs_lesen(skript)
        self.aufrufe.append(text)
        if self.fehler:
            raise self.fehler

        def wert(feld):
            m = re.search(r'^' + feld + r' = "((?:[^"]|"")*)"', text, re.M)
            return m.group(1).replace('""', '"') if m else None
        lnk = re.search(r'CreateShortcut\("((?:[^"]|"")*)"\)', text).group(1).replace('""', '"')
        if self.anlegen:
            pathlib.Path(lnk).write_text(json.dumps({f: wert("v." + f) for f in (
                "TargetPath", "Arguments", "WorkingDirectory", "IconLocation", "Description")}), encoding="utf-8")
        return self.code


DATEN, STARTUP = TMP / "appdata" / "KaiScribe", TMP / "Startup"
wsh = WshAttrappe()
au = bs.Autostart(str(DATEN), startup_ordner=str(STARTUP), ausfuehren=wsh, wscript="C:\\Windows\\System32\\wscript.exe")
check("Autostart anfangs aus", not au.an() and au.ziel() is None)
ok, text = au.einrichten(None)
check("Start aus dem Quelltext (kein EXE-Pfad): kein Autostart, nichts geschrieben", not ok and "nur in der EXE" in text
      and not DATEN.exists() and wsh.aufrufe == [])
ok, text = au.einrichten(X_EXE)
lnk = json.loads((STARTUP / "KaiScribe.lnk").read_text(encoding="utf-8"))
check("Haken an: Verknüpfung im Autostart → wscript.exe → lokaler Starter", ok and au.an()
      and lnk["TargetPath"] == "C:\\Windows\\System32\\wscript.exe"
      and lnk["Arguments"] == f'//B //Nologo "{DATEN / "warte_auf_x.vbs"}"' and lnk["WorkingDirectory"] == str(DATEN)
      and lnk["IconLocation"] == X_EXE + ",0", str(lnk))
check("… Starter merkt sich die EXE, aus der der Haken gesetzt wurde; Einmal-Skript wieder gelöscht",
      au.ziel() == X_EXE and bs.vbs_lesen(str(DATEN / "warte_auf_x.vbs")) == bs.starter_vbs(X_EXE)
      and not (DATEN / "verknuepfung_anlegen.vbs").exists() and "Autostart an" in text, text)
check("… keine Kopie der EXE im Profil", sorted(f.name for f in DATEN.iterdir()) == ["warte_auf_x.vbs"],
      str(sorted(f.name for f in DATEN.iterdir())))

for name, attrappe in (("Windows Script Host gesperrt (Rückgabe 1, keine Verknüpfung)", WshAttrappe(code=1, anlegen=False)),
                       ("wscript hängt (Zeitüberschreitung)", WshAttrappe(fehler=subprocess.TimeoutExpired("wscript", 30)))):
    au2 = bs.Autostart(str(DATEN), startup_ordner=str(STARTUP), ausfuehren=attrappe, wscript="w.exe")
    ok, text = au2.einrichten("C:\\Neu\\rakscribe26.exe")
    check(f"Fehlschlag: {name} → gemeldet, alte Verknüpfung + Starter weg (kein halber Autostart)",
          not ok and "nicht eingerichtet" in text and not au2.an() and not (DATEN / "warte_auf_x.vbs").exists()
          and not (DATEN / "verknuepfung_anlegen.vbs").exists(), text)

au.einrichten(X_EXE)
ok, text = au.entfernen()
check("Haken aus: Verknüpfung und Starter weg", ok and not au.an() and not (DATEN / "warte_auf_x.vbs").exists()
      and "Autostart aus" in text, text)
check("… zweimal aus ist kein Fehler", au.entfernen()[0])

# Nachziehen beim Start (gemerkte EXE bleibt Ziel — außer sie ist umgezogen)
DA = set()
au3 = bs.Autostart(str(DATEN), startup_ordner=str(STARTUP), ausfuehren=WshAttrappe(), wscript="w.exe",
                   existiert=lambda p: p in DA, ordner_da=lambda o: any(x.startswith(o + "\\") for x in DA) or o in DA)
DL = "C:\\Users\\kp\\Downloads\\rakscribe26.exe"
check("Nachziehen ohne Autostart: nichts", au3.nachziehen(DL) is None and not (DATEN / "warte_auf_x.vbs").exists())
au3.einrichten(X_EXE)
check("Nachziehen ohne EXE-Pfad (Quelltext): nichts", au3.nachziehen(None) is None and au3.ziel() == X_EXE)
DA.update({X_EXE})
check("gemerkte EXE erreichbar, RaKScribe läuft aus Downloads → Ziel bleibt X:", au3.nachziehen(DL) is None and au3.ziel() == X_EXE)
DA.clear()
check("X: noch nicht verbunden (Ordner nicht erreichbar) → Ziel bleibt X:", au3.nachziehen(DL) is None and au3.ziel() == X_EXE)
check("gleiche EXE (andere Schreibweise) → nichts", au3.nachziehen("x:\\raKScribe\\RAKSCRIBE26.EXE") is None)
au3.einrichten(DL)
DA.update({"C:\\Users\\kp\\Downloads\\anderes.txt", X_EXE})
m = au3.nachziehen(X_EXE)
check("EXE umgezogen (Downloads-Datei weg, Ordner da) → Starter wartet jetzt auf die laufende EXE",
      au3.ziel() == X_EXE and m and "nachgezogen" in m, str(m))
bs.vbs_schreiben(str(DATEN / "warte_auf_x.vbs"), bs.starter_vbs(X_EXE, takt_s=30))
m = au3.nachziehen(X_EXE)
check("älterer Starter (andere Vorlage) → auf die aktuelle Vorlage gebracht, Ziel gleich",
      m and "Vorlage" in m and bs.vbs_lesen(str(DATEN / "warte_auf_x.vbs")) == bs.starter_vbs(X_EXE), str(m))
os.remove(DATEN / "warte_auf_x.vbs")
m = au3.nachziehen(X_EXE)
check("Starter fehlt, Verknüpfung da → neu angelegt", au3.ziel() == X_EXE and m and "fehlte" in m, str(m))
au3.entfernen()

# kaiscribe-umzug-n1-exe: bis 3.19 hieß die Verknüpfung RaKScribe.lnk (Starter im alten Ordner %APPDATA%\RaKScribe).
# umzug.py hat den Ordner samt warte_auf_x.vbs nach %APPDATA%\KaiScribe kopiert → nachziehen() stellt auf KaiScribe.lnk um.
ALT_LNK = STARTUP / "RaKScribe.lnk"
DA = {X_EXE}
au4 = bs.Autostart(str(DATEN), startup_ordner=str(STARTUP), ausfuehren=WshAttrappe(), wscript="w.exe",
                   existiert=lambda p: p in DA, ordner_da=lambda o: True)
ALT_LNK.write_text("{}", encoding="utf-8")
bs.vbs_schreiben(str(DATEN / "warte_auf_x.vbs"), bs.starter_vbs(X_EXE, takt_s=30))   # kopierter alter Starter
check("Umzug: nur alte RaKScribe.lnk → Autostart gilt als an (Haken bleibt gesetzt)", au4.an()
      and not (STARTUP / "KaiScribe.lnk").exists())
m = au4.nachziehen("X:\KaiScribe\KaiScribe.exe")
check("… nachziehen: KaiScribe.lnk + aktueller Starter, gemerkte EXE (erreichbar) bleibt Ziel, alte Verknüpfung weg",
      m and "umgestellt" in m and (STARTUP / "KaiScribe.lnk").exists() and not ALT_LNK.exists() and au4.an()
      and au4.ziel() == X_EXE and bs.vbs_lesen(str(DATEN / "warte_auf_x.vbs")) == bs.starter_vbs(X_EXE), str(m))
check("… danach nichts mehr zu tun", au4.nachziehen("X:\KaiScribe\KaiScribe.exe") is None)
au4.entfernen()
ALT_LNK.write_text("{}", encoding="utf-8")
DA.clear()
bs.vbs_schreiben(str(DATEN / "warte_auf_x.vbs"), bs.starter_vbs(X_EXE))
m = au4.nachziehen("X:\KaiScribe\KaiScribe.exe")
check("… gemerkte EXE weg (Ordner erreichbar) → Ziel ist die laufende EXE", m and "umgestellt" in m
      and au4.ziel() == "X:\KaiScribe\KaiScribe.exe" and not ALT_LNK.exists(), str(m))
au4.entfernen()
ALT_LNK.write_text("{}", encoding="utf-8")
bs.vbs_schreiben(str(DATEN / "warte_auf_x.vbs"), bs.starter_vbs(X_EXE))
au5 = bs.Autostart(str(DATEN), startup_ordner=str(STARTUP), ausfuehren=WshAttrappe(code=1, anlegen=False), wscript="w.exe",
                   existiert=lambda p: True, ordner_da=lambda o: True)
m = au5.nachziehen(X_EXE)
check("… Umstellung scheitert (Script Host gesperrt) → gemeldet, alte Verknüpfung + Starter bleiben (Autostart weiter an)",
      m and "gescheitert" in m and ALT_LNK.exists() and (DATEN / "warte_auf_x.vbs").exists() and au5.an(), str(m))
ok, text = au5.entfernen()
check("… Haken aus entfernt auch die alte RaKScribe.lnk", ok and not ALT_LNK.exists() and not au5.an(), text)

# kai-sonntag-kaiscribe-n1 (#541, waechter-zaehlt-nicht-n2): nur der Wächter läuft (kein Fenster-Start seit dem Fix), der
# alte Starter zählt den Wächter als „KaiScribe läuft“ → nach dem Wächter-Start steht der neue Starter da.
DA = {X_EXE}
au6 = bs.Autostart(str(DATEN), startup_ordner=str(STARTUP), ausfuehren=WshAttrappe(), wscript="w.exe",
                   existiert=lambda p: p in DA, ordner_da=lambda o: True)
check("Wächter allein, Fenster-Autostart aus → nichts nachgezogen, nichts angelegt",
      bs.waechter_starter_nachziehen(au6, X_EXE) is None and not (DATEN / "warte_auf_x.vbs").exists()
      and not au6.an())
au6.einrichten(X_EXE)
alt_starter = bs.starter_vbs(X_EXE).replace('If InStr(zeile, "--sm-waechter") = 0 Then', "If True Then")
check("(Attrappe alter Starter zählt den Wächter mit)", alt_starter != bs.starter_vbs(X_EXE))
bs.vbs_schreiben(str(DATEN / "warte_auf_x.vbs"), alt_starter)
m = bs.waechter_starter_nachziehen(au6, X_EXE)
check("Wächter allein, alter Starter → nach dem Wächter-Start steht der neue Starter da (Protokoll „(Wächter)“)",
      m and "Vorlage" in m and m.endswith("(Wächter)")
      and bs.vbs_lesen(str(DATEN / "warte_auf_x.vbs")) == bs.starter_vbs(X_EXE), str(m))
check("… zweiter Wächter-Start: nichts mehr zu tun", bs.waechter_starter_nachziehen(au6, X_EXE) is None)
check("… ohne EXE-Pfad (Quelltext): nichts", bs.waechter_starter_nachziehen(au6, None) is None)

starts = []
def _popen(befehl, **kw):
    starts.append((befehl, kw))
check("Fenster-Start nach dem Wächter: Fenster läuft schon (Mutex da) → nichts",
      bs.waechter_fenster_starten(au6, X_EXE, laeuft=lambda: True, popen=_popen) is None and starts == [])
check("… unbekannt (kein Windows) → nichts",
      bs.waechter_fenster_starten(au6, X_EXE, laeuft=lambda: None, popen=_popen) is None and starts == [])
m = bs.waechter_fenster_starten(au6, X_EXE, laeuft=lambda: False, popen=_popen, umgebung={"A": "1"})
check("… kein Fenster, Autostart an → EXE --minimiert gestartet (Ziel des Starters, losgelöst, Umgebung übergeben)",
      m and "minimiert gestartet" in m and len(starts) == 1 and starts[0][0] == [X_EXE, "--minimiert"]
      and starts[0][1]["env"] == {"A": "1"} and starts[0][1]["stdin"] == subprocess.DEVNULL, str((m, starts)))
DA.clear()
m = bs.waechter_fenster_starten(au6, X_EXE, laeuft=lambda: False, popen=_popen)
check("… EXE nicht erreichbar (X: weg) → nichts gestartet, gemeldet", m and "nicht erreichbar" in m and len(starts) == 1,
      str(m))
DA.add(X_EXE)
def _popen_kaputt(befehl, **kw):
    raise OSError("verweigert")
m = bs.waechter_fenster_starten(au6, X_EXE, laeuft=lambda: False, popen=_popen_kaputt)
check("… Start scheitert → gemeldet, kein Absturz", m and "gescheitert" in m, str(m))
au6.entfernen()
check("… Fenster-Autostart aus → nie ein Fenster vom Wächter",
      bs.waechter_fenster_starten(au6, X_EXE, laeuft=lambda: False, popen=_popen) is None and len(starts) == 1)
check("Fenster-Mutex abfragen außerhalb von Windows: unbekannt (None), legt nichts an", bs.fenster_laeuft() is None)
_wm = (ROOT_SRC := pathlib.Path(__file__).resolve().parents[2] / "source_code" / "RaKScribe.py").read_text(encoding="utf-8")
_wm = _wm[_wm.index("def sm_waechter_main("):_wm.index("def main():")]
check("sm_waechter_main: nach WaechterAutostart.sichern auch Fenster-Starter nachziehen, dann nach 120 s Fenster sichern",
      _wm.index("WaechterAutostart(USER_KEY_DIR") < _wm.index("_bs.waechter_starter_nachziehen(fenster, exe)")
      < _wm.index("time.sleep(_bs.FENSTER_NACH_WAECHTER_S)") < _wm.index("_bs.waechter_fenster_starten(fenster, exe")
      and "[AUTOSTART] Nachziehen (Wächter)" in _wm and bs.FENSTER_NACH_WAECHTER_S == 120)

check("Einzelinstanz außerhalb von Windows: immer erste Instanz", bs.einzelinstanz_sichern() is True)
SIG = TMP / "localappdata" / "RaKScribe"
uhr = [1000.0]
bs.nach_vorne_bitten(str(SIG), exe=DL, version="3.11.0", pid=4711, jetzt=lambda: uhr[0])
d = bs.nach_vorne_abholen(str(SIG), jetzt=lambda: uhr[0] + 0.4)
check("Zweiter Start: Bitte „nach vorne“ (PID, EXE, Version) abgeholt und gelöscht",
      d == {"pid": 4711, "exe": DL, "version": "3.11.0", "zeit": 1000.0} and not (SIG / "nach_vorne.json").exists()
      and bs.nach_vorne_abholen(str(SIG)) is None, str(d))
bs.nach_vorne_bitten(str(SIG), exe=DL, jetzt=lambda: uhr[0])
check("… veraltete Bitte (> 60 s) wird verworfen und gelöscht",
      bs.nach_vorne_abholen(str(SIG), jetzt=lambda: uhr[0] + 61) is None and not (SIG / "nach_vorne.json").exists())
(SIG / "nach_vorne.json").write_text("kaputt", encoding="utf-8")
check("… unlesbare Datei wird verworfen", bs.nach_vorne_abholen(str(SIG)) is None and not (SIG / "nach_vorne.json").exists())


# ───────────────────────────── Teil 2: EXE-Ablauf ─────────────────────────────
class Var:
    def __init__(self, v=False):
        self.v = v

    def get(self):
        return self.v

    def set(self, v):
        self.v = v


ORDNER = str(TMP / "cas")
os.makedirs(ORDNER, exist_ok=True)


def ablegen(nr, aid):
    with open(os.path.join(ORDNER, cas.AUFTRAG), "w", encoding="utf-8") as f:
        json.dump({"protokoll": 1, "auftrag_id": aid, "nr": nr, "benutzer": "kp", "bruecke_pid": 4242,
                   "zeit": time.time(), "testbefund": False}, f)


def antwort(aid):
    try:
        with open(os.path.join(ORDNER, f"cas_antwort_{aid}.json"), encoding="utf-8") as f:
            return json.load(f)
    except OSError:
        return {}


def neue_app(minimieren=True, exe=X_EXE):
    S.AUFZ.tasten.clear(); S.AUFZ.dialoge.clear()
    S.CLIPBOARD.gesperrt = False
    mod.speech_client = S.FakeSpeechClient(S.streaming_stub(antworten=[("Knie", False), ("Knie rechts", True)] * 3))
    app = S.baue_app(mod)
    app.verzoegert = []  # (ms, Funktion) — welche after()-Aufrufe mit welcher Wartezeit kamen
    app.after = lambda ms, fn=None, *a: (app.verzoegert.append((ms, getattr(fn, "__name__", ""))), app._queue.append((fn, a)))
    app._cas, app._cas_aufnahmen, app._cas_test = None, [], False
    app._cas_kanal = cas.Kanal(ORDNER, pid=777, version="3.11.0", prozess_lebt=lambda pid: True)
    app._fensterziel = mod._fz.Fensterziel(None)
    app.destroy = lambda: None
    app._minimiert_gestartet, app._zweitstarts, app._exe_pfad = False, 0, exe
    app._autostart = bs.Autostart(str(DATEN), startup_ordner=str(STARTUP), ausfuehren=WshAttrappe(), wscript="w.exe")
    app.autostart_var, app.nach_cas_minimieren_var = Var(False), Var(minimieren)
    app.fenster = []  # Fenster-Aufrufe (iconify, deiconify …)
    app.zustand_fenster = "normal"

    def iconify():
        app.fenster.append("iconify")
        app.zustand_fenster = "iconic"

    def deiconify():
        app.fenster.append("deiconify")
        app.zustand_fenster = "normal"
    app.iconify, app.deiconify = iconify, deiconify
    app.lift = app.focus_force = lambda *a: None
    app.attributes = lambda *a: None
    app.state = lambda *a: app.zustand_fenster
    return app


def bis_ruhe(app, timeout=8):
    return S.pump(app, lambda: app._job.zustand in ("READY", "ERROR") and app._status_raw != "PROCESSING", timeout)


# 1. CAS-Auftrag → Testbefund → EOL → Bestätigung → danach minimiert
app = neue_app()
ablegen("20261013101", "m1")
app._cas_einmal()
check("Auftrag angenommen, Fenster nach vorne geholt", app._cas is not None and "deiconify" in app.fenster
      and antwort("m1").get("status") == "angenommen")
app.cas_testbefund()
app.verzoegert.clear()
app.befund_fertig()
check("EOL im CAS-Modus: Befund an CAS, grüne Bestätigung, Minimieren erst danach vorgemerkt (v3.12.0: 4,6 s)",
      antwort("m1").get("status") == "fertig" and (mod.MINIMIEREN_NACH_EOL_MS, "_minimieren_wenn_ruhig") in app.verzoegert
      and mod.MINIMIEREN_NACH_EOL_MS > mod.BESTAETIGUNG_MS >= 4000 and (mod.BESTAETIGUNG_MS, "<lambda>") in app.verzoegert
      and "An CAS übergeben: 20261013101" in getattr(app, "_bestaetigung_text", "") and "iconify" not in app.fenster,
      str(app.verzoegert))
S.pump(app, lambda: False, 0.3)
check("… danach als Symbol in der Taskleiste (iconify), Felder leer", app.fenster.count("iconify") == 1
      and app.zustand_fenster == "iconic" and app.result_text.text == "", str(app.fenster))

# 2. Menü-Option aus → kein Minimieren
app = neue_app(minimieren=False)
ablegen("20261013102", "m2")
app._cas_einmal()
app.cas_testbefund()
app.befund_fertig()
S.pump(app, lambda: False, 0.3)
check("Option „Nach CAS-Befund minimieren“ aus → Fenster bleibt", antwort("m2").get("status") == "fertig"
      and "iconify" not in app.fenster, str(app.fenster))

# 3. bis zum Minimieren beginnt Neues → Fenster bleibt
for name, dazwischen in (
        ("neuer CAS-Auftrag", lambda a: (ablegen("20261013104", "m4"), a._cas_einmal())),
        ("F10-Aufnahme", lambda a: a.toggle_recording()),
        ("Text links eingetippt", lambda a: a.transcript_text.insert("end", "Schulter links"))):
    app = neue_app()
    ablegen("20261013103", "m3")
    app._cas_einmal()
    app.cas_testbefund()
    app.befund_fertig()
    dazwischen(app)
    S.pump(app, lambda: False, 0.3)
    check(f"EOL, dann {name} vor dem Minimieren → nicht minimieren", "iconify" not in app.fenster, str(app.fenster))
    if app.is_recording:
        app.reset_dictation()
        S.pump(app, lambda: False, 0.3)
    if app._cas is not None:
        app.cas_abbrechen()

# 4. ohne CAS-Auftrag ändert sich nichts
app = neue_app()
app.result_text.text = "## Knie\n\n## Befund\nX.\n\n## Ergebnis\nY."
app.befund_fertig()
S.pump(app, lambda: False, 0.3)
check("ohne CAS-Auftrag: EOL kopiert wie bisher, kein Minimieren", S.CLIPBOARD.data.get(13, "").startswith("## Knie")
      and "iconify" not in app.fenster and not any(f == "_minimieren_wenn_ruhig" for _, f in app.verzoegert))
app = neue_app()
app.toggle_recording()
S.pump(app, lambda: app._aufnahme is not None and len(app._aufnahme.puffer) >= 15)
app.toggle_recording()
bis_ruhe(app)
S.pump(app, lambda: False, 0.3)
check("ohne CAS-Auftrag: F10-Diktat fügt ein wie bisher, kein Minimieren", S.AUFZ.tasten == ["ctrl+v"]
      and "iconify" not in app.fenster, f"{S.AUFZ.tasten} {app.fenster}")

# 5. zweiter Start → dieses Fenster nach vorne
app = neue_app()
app.zustand_fenster = "iconic"
bs.nach_vorne_bitten(ORDNER, exe=X_EXE, version="3.11.0", pid=999)
app._cas_einmal()
check("zweiter Start derselben EXE → minimiertes Fenster nach vorne, kein Hinweis", app._zweitstarts == 1
      and app.fenster == ["deiconify"] and app.zustand_fenster == "normal" and not getattr(app, "_letzter_hinweis", ""))
app._cas_einmal()
check("… Bitte nur einmal ausgeführt", app._zweitstarts == 1 and app.fenster == ["deiconify"])
bs.nach_vorne_bitten(ORDNER, exe=DL, version="3.12.0", pid=999)
app._cas_einmal()
check("zweiter Start einer anderen EXE → nach vorne + Hinweis „erst dieses Fenster schließen“", app._zweitstarts == 2
      and "läuft schon" in getattr(app, "_letzter_hinweis", ""), getattr(app, "_letzter_hinweis", ""))

# 6. minimiert ohne Schlüssel gewartet → beim Auftrag Sperre + Hinweis
app = neue_app()
mod.keys_ready = lambda: False
app._show_gate = lambda: setattr(app, "gate", "SPERRE")
ablegen("20261013105", "m5")
app._cas_einmal()
check("ohne Schlüssel: Auftrag angenommen, Fenster vorne, Sperre + Hinweis „Praxis-Schlüssel laden“",
      antwort("m5").get("status") == "angenommen" and "deiconify" in app.fenster and app.gate == "SPERRE"
      and app._status_raw == "LOCKED" and "Praxis-Schlüssel" in getattr(app, "_letzter_hinweis", ""),
      f"{app._status_raw} {getattr(app, '_letzter_hinweis', '')}")
mod.keys_ready = lambda: True
app.cas_abbrechen()

# 7. Menü-Haken „Mit Windows starten (wartet minimiert)“
app = neue_app()
app.autostart_var.set(True)
app._autostart_umschalten()
check("Haken an → Verknüpfung + Starter für diese EXE, Einstellung gespeichert, Hinweis",
      app._autostart.an() and app._autostart.ziel() == X_EXE and mod.einstellung_lesen("autostart") is True
      and "Autostart an" in getattr(app, "_letzter_hinweis", "") and app.autostart_var.get() is True)
app2 = neue_app(exe=DL)
app2._autostart_umstellen()
check("„auf diese EXE umstellen“ → Starter wartet auf die laufende EXE", app2._autostart.ziel() == DL)
app.autostart_var.set(False)
app._autostart_umschalten()
check("Haken aus → Verknüpfung + Starter weg, Einstellung aus", not app._autostart.an()
      and mod.einstellung_lesen("autostart") is False and app.autostart_var.get() is False)
app._autostart.ausfuehren = WshAttrappe(code=1, anlegen=False)
app.autostart_var.set(True)
app._autostart_umschalten()
check("Haken an, aber Windows Script Host gesperrt → Fehlermeldung, Haken wieder aus",
      app.autostart_var.get() is False and S.AUFZ.dialoge and S.AUFZ.dialoge[-1][0] == "showerror"
      and "nicht eingerichtet" in S.AUFZ.dialoge[-1][2], str(S.AUFZ.dialoge))
app._exe_pfad = None
app._autostart_nachziehen()
check("Nachziehen im Hintergrund ohne EXE-Pfad: still", True)

# 8. Prompt-Hinweis nicht aus dem minimierten Fenster
mod.PROMPT_HINWEIS = "Alte Datei radiology_prompt_v4.txt ohne Versionsmarker (Test)"
app = neue_app()
app.zustand_fenster = "iconic"
app._prompt_hinweis()
check("Prompt-Hinweis bei minimiertem Fenster: kein Dialog, später erneut prüfen", S.AUFZ.dialoge == []
      and (3000, "_prompt_hinweis") in app.verzoegert, str(app.verzoegert))
app.zustand_fenster = "normal"
app._cas = cas.Auftrag({"auftrag_id": "x", "nr": "20261013106"})
app._prompt_hinweis()
check("… Fenster sichtbar, aber CAS-Diktat offen: kein Dialog mitten ins Diktat", S.AUFZ.dialoge == [])
app._cas = None
app._prompt_hinweis()
app._prompt_hinweis()
check("… Fenster sichtbar → Hinweis genau einmal", [d[0] for d in S.AUFZ.dialoge] == ["showinfo"], str(S.AUFZ.dialoge))
mod.PROMPT_HINWEIS = ""

# 9. main(): Einzelinstanz und --minimiert
os.environ["LOCALAPPDATA"] = str(TMP / "lad")
aufrufe = []


class FakeApp:
    def __init__(self, minimiert=False):
        aufrufe.append(("app", minimiert))

    def iconify(self):
        aufrufe.append("iconify")

    def after(self, ms, fn=None, *a):
        aufrufe.append(("after", ms, getattr(fn, "__name__", "")))

    def mainloop(self):
        aufrufe.append("mainloop")


orig = (mod._bs.einzelinstanz_sichern, mod.init_runtime, mod.RaKScribeApp, list(sys.argv))
mod.RaKScribeApp = FakeApp
mod.init_runtime = lambda: aufrufe.append("init")
signal = TMP / "lad" / "RaKScribe" / "nach_vorne.json"
try:
    mod._bs.einzelinstanz_sichern = lambda: False
    sys.argv[:] = ["rakscribe26.exe", "--minimiert"]
    mod.main()
    check("main(): läuft schon + --minimiert (Autostart) → still beenden, nichts geladen, keine Bitte",
          aufrufe == [] and not signal.exists(), str(aufrufe))
    sys.argv[:] = ["rakscribe26.exe"]
    mod.main()
    d = json.loads(signal.read_text(encoding="utf-8")) if signal.exists() else {}
    check("main(): läuft schon + normaler Start → Bitte „nach vorne“ an die laufende, nichts geladen",
          aufrufe == [] and d.get("version") == mod.app_version() and "zeit" in d, str(d))
    mod._bs.einzelinstanz_sichern = lambda: True
    sys.argv[:] = ["rakscribe26.exe", "--minimiert"]
    mod.main()
    check("main(): --minimiert → laden, Fenster minimiert anlegen, iconify vor und nach dem CTk-Verstecken",
          aufrufe == ["init", ("app", True), "iconify", ("after", 0, "iconify"), "mainloop"], str(aufrufe))
    aufrufe.clear()
    sys.argv[:] = ["rakscribe26.exe"]
    mod.main()
    check("main(): normaler Start → Fenster wie bisher (kein iconify)", aufrufe == ["init", ("app", False), "mainloop"],
          str(aufrufe))
finally:
    mod._bs.einzelinstanz_sichern, mod.init_runtime, mod.RaKScribeApp, sys.argv[:] = orig[0], orig[1], orig[2], orig[3]

print(f"\nFEHLER: {fails}")
sys.exit(1 if fails else 0)
