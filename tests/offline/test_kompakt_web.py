"""Gate kaiscribe-kompakt-handy-n1 (Peter 05.12.2026) – KaiScribe Kompakt in der Web-App (Handy-Testumgebung).

1. Testfälle (web_app/src/kompakt_faelle.json) und gemeinsame Fälle (kompakt_gemeinsam.json) = aktueller Stand von
   source_code/kompakt.py (tools/kompakt_testfaelle.py --pruefen) → Web-Vorbefüllung = EXE-Vorbefüllung.
2. web_app/kompakt_test.mjs: TS-Funktionen (Senf-Nachtrag, BI-RADS/ACR, Lämpchen, Kopf, Prüfzeilen) ≡ Python.
3. Oberfläche (Quelltext): Link ?ansicht=kompakt, Standard-Ansicht unverändert, „Übernehmen“ schreibt nirgendwohin
   (Zwischenablage + Testmodus-Hinweis), Rückmeldung per mailto, keine Popups/alert in der Kompaktansicht.
Aufruf: python3 tests/offline/test_kompakt_web.py"""
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else f"\n{detail}\n")
    fails += 0 if ok else 1


r = subprocess.run([sys.executable, str(ROOT / "tools" / "kompakt_testfaelle.py"), "--pruefen"], capture_output=True,
                   text=True, timeout=300)
check("Testfälle + gemeinsame Fälle = Stand von kompakt.py (sonst: python3 tools/kompakt_testfaelle.py)",
      r.returncode == 0, r.stdout + r.stderr[-2000:])

r = subprocess.run(["node", "--experimental-strip-types", "--no-warnings", "kompakt_test.mjs"], cwd=ROOT / "web_app",
                   capture_output=True, text=True, timeout=300)
check("kompakt_test.mjs: TS ≡ Python (gemeinsame Fälle) + Testfälle/Schalter", r.returncode == 0,
      r.stdout[-3000:] + r.stderr[-2000:])

ui = (ROOT / "web_app" / "src" / "Kompakt.tsx").read_text(encoding="utf-8")
app = (ROOT / "web_app" / "src" / "App.tsx").read_text(encoding="utf-8")
check("App: Ansicht aus Link/gemerkt (ansichtWaehlen), Kompakt nur dann – Standard bleibt Vollansicht",
      "ansichtWaehlen(" in app and "<Kompakt" in app and "ansicht === 'kompakt'" in app)
check("Kompakt: Testmodus – Übernehmen kopiert nur (Zwischenablage), Hinweis in der Fußleiste",
      "Testmodus – würde jetzt ins CAS übernommen" in ui and "kopieren(" in ui)
check("Kompakt: Rückmeldung per mailto an hermes@roentgen-am-kai.at mit Betreff „KaiScribe Kompakt Handy-Test“",
      "mailto:${RUECKMELDUNG_AN}" in ui and "RUECKMELDUNG_AN = 'hermes@roentgen-am-kai.at'" in ui and "KaiScribe Kompakt Handy-Test" in ui)
check("Kompakt: keine Popups (kein alert/confirm/prompt/window.open)",
      not re.search(r"\b(?:alert|confirm|prompt)\s*\(|window\.open", ui))
check("Kompakt: vier Knöpfe Übernehmen · Neu strukturieren · Zurück · ⋯ + runder Aufnahme-Knopf",
      all(t in ui for t in (">Übernehmen<", ">Neu strukturieren<", ">Zurück<", "kp-mehr", "kp-aufnahme")))
check("Kompakt: Menü deutsch „Feld leeren“, Testfall-Auswahl, Schalter Senf später / Vara fällt aus, Rückgängig",
      all(t in ui for t in ("Feld leeren", "Testfall", "Senf kommt später", "Vara fällt aus", "Rückgängig")))
check("Kompakt: Lämpchen-Detail beim Antippen (unter dem Kopf, verdeckt den Titel nicht)",
      "kp-lampe-detail" in ui and "onClick" in ui)

print("\n" + ("✅ alle Prüfungen bestanden" if not fails else f"❌ {fails} FAIL"))
sys.exit(1 if fails else 0)
