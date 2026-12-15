"""Gate (kaiscribe-privat-n1, 05.11.2026): EXE-Bau am Büro-PC (tools/buero/kaiscribe_bauen.py) baut mit GENAU den
PyInstaller-Argumenten aus build-exe.yml, der Peer-Auftrag hat alle Platzhalter, und nichts unter tools/buero holt
anonym von GitHub (das Repo wird privat).
Aufruf: /usr/bin/python3 tests/offline/test_buero_bau.py"""
import importlib.util, pathlib, re, shlex, sys
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else detail)
    fails += (not ok)


sp = importlib.util.spec_from_file_location("kaiscribe_bauen", ROOT / "tools" / "buero" / "kaiscribe_bauen.py")
B = importlib.util.module_from_spec(sp)
sp.loader.exec_module(B)

wf = (ROOT / ".github" / "workflows" / "build-exe.yml").read_text(encoding="utf-8")
args = B.pyinstaller_args(wf)
zeile = next(z.strip() for z in wf.splitlines() if z.strip().startswith("pyinstaller --onefile"))
check("Argumente = Workflow-Zeile ohne 'pyinstaller'", args == shlex.split(zeile)[1:])
check("Name KaiScribe, eine Datei, ohne Konsole (kaiscribe-umzug-n1-exe)", "--name=KaiScribe" in args and "--onefile" in args
      and "--noconsole" in args)
check("Icon und Einstieg RaKScribe.py", "--icon=../kaiscribe.ico" in args and args[-1] == "RaKScribe.py"
      and (ROOT / "kaiscribe.ico").exists())
daten = [args[i + 1] for i, x in enumerate(args) if x == "--add-data"]
for d in ("../VERSION;.", "../templates.json;.", "../misheard_words.json;.", "../radiology_prompt.txt;.",
          "../masken.json;.", "../ordi_bausteine.json;.", "../phrases.json;.", "../vorlagen_vorrang.json;."):
    check(f"bündelt {d.split(';')[0]}", d in daten, str(daten))
imports = {x.split("=", 1)[1] for x in args if x.startswith("--hidden-import=")}
module = {p.stem for p in (ROOT / "source_code").glob("*.py") if p.stem != "RaKScribe"}
check("jedes EXE-Modul als hidden-import", module <= imports, str(sorted(module - imports)))
try:
    B.pyinstaller_args("steps:\n  - run: echo\n")
    check("ohne pyinstaller-Zeile → Fehler", False)
except ValueError:
    check("ohne pyinstaller-Zeile → Fehler", True)

check("UI-Test zählen", B.ui_zaehlen("PASS [A] a\nFAIL [B] b\nx PASS\nPASS [C] c\n") == (2, 3))
bsq = (ROOT / "source_code" / "bereitschaft.py").read_text(encoding="utf-8")
check("Autostart-Schutz: KaiScribe.lnk + alte RaKScribe.lnk (wie bereitschaft.VERKNUEPFUNG/ALT_VERKNUEPFUNG)",
      [p.name for p in B.autostart_lnks()] == ["KaiScribe.lnk", "RaKScribe.lnk"]
      and 'VERKNUEPFUNG = "KaiScribe.lnk"' in bsq and 'ALT_VERKNUEPFUNG = "RaKScribe.lnk"' in bsq)
bau = (ROOT / "tools" / "buero" / "kaiscribe_bauen.py").read_text(encoding="utf-8")
check("Büro-Bau: EXE dist\\KaiScribe.exe, läuft-Prüfung beide Namen, Ablage-Transportname rakscribe26.exe",
      'q / "source_code" / "dist" / "KaiScribe.exe"' in bau and B.EXE_NAMEN == ("KaiScribe.exe", "rakscribe26.exe")
      and 'a.tag, erg["SHA256"], "rakscribe26.exe")' in bau)
mac = (ROOT / "tools" / "buero" / "kaiscribe_bau_mac.py").read_text(encoding="utf-8")
check("Mac-Release: beide Assets (KaiScribe.exe + rakscribe26.exe), Digest je Asset geprüft",
      '"release", "create", tag, neu, exe,' in mac and 'for name in ("KaiScribe.exe", "rakscribe26.exe"):' in mac)
check("GitHub-Bau (build-exe.yml): beide Assets, identisch", "cp source_code/dist/KaiScribe.exe release/\n" in wf
      and "cp source_code/dist/KaiScribe.exe release/rakscribe26.exe" in wf and "cmp release/KaiScribe.exe release/rakscribe26.exe" in wf)

auf = (ROOT / "tools" / "buero" / "auftrag_exe_bauen.txt").read_text(encoding="utf-8")
platz = set(re.findall(r"\{([A-Z_]+)\}", auf))
check("Auftrag: Platzhalter vollständig", platz == {"COMMIT", "KURZ", "SHA_ZIP", "SHA_SKRIPT", "TAG", "PFAD", "UI"}, str(platz))
check("Auftrag ruft kaiscribe_bauen.py mit Abgabe", "tools\\buero\\kaiscribe_bauen.py" in auf and "--abgabe" in auf
      and "/kaiscribe/ablage" in auf)
check("Auftrag: letzte Zeile KSBAU=", "KSBAU=<fehler|belegt> COMMIT={COMMIT} TAG={TAG}" in auf)

# Release-Downloads (…/releases/download/<Tag>/KaiScribe.exe + SHA-Prüfung) sind der belegte Tauschweg seit 13.11.2026
# (Repo öffentlich, tausch_auftrag.py df7803c) – ausgenommen; alles andere bleibt verboten (kaiscribe-nur-befund-exe-n1)
anonym = re.compile(r"raw\.githubusercontent\.com|github\.com/drpeterkalmar(?!/RaKScribe26/releases/download/)|"
                    r"api\.github\.com|github\.io")
for p in sorted((ROOT / "tools" / "buero").iterdir()):
    if p.suffix in (".py", ".txt", ".ps1", ".cmd"):
        check(f"{p.name}: kein anonymer GitHub-Abruf", not anonym.search(p.read_text(encoding="utf-8")))

print("\n" + ("✅ BÜRO-BAU PASS" if not fails else f"❌ {fails} FAIL"))
sys.exit(1 if fails else 0)
