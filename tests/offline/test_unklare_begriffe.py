"""Gate kaiscribe-nummern-zeller-n1 Teil 2 (Georg 30.11.2026, LWS-Befund: „Neue Zeller-Ortens-Sklerose.“ – gibt es nicht;
das Unklar-Gate hätte eine rote Prüfzeile setzen müssen). Ein Namens-Begriff (Eponym) „Name-Name-Endung“, dessen
Namensteil weder in vorlagen_vorrang.json „unklare_begriffe.bekannt“ noch in einem Vorlagen-Wort vorkommt, wird nicht
übernommen: der Satz fällt aus dem Befund, eine rote Prüfzeile nennt ihn wörtlich (nichts still weg), das Ergebnis bleibt
lückenlos. Regel selbst (PY ≡ TS): Fixtures „unklare_begriffe“ in befund_regeln_test.py. Hier: Einbau in die EXE-Kette
(pipeline._pruefen), Web-Kette (pipeline.ts) und Anzeige; Restructure lässt Getipptes des Arztes in Ruhe; keine
Fehlalarme auf allen Vorlagen, Ordi-Bausteinen und Fixture-Texten im Repo. Synthetische Texte, keine Patientendaten.
Aufruf: python tests/offline/test_unklare_begriffe.py"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import befund_regeln as br  # noqa: E402
import pipeline as pl  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else detail)
    fails += (not ok)


TPL = json.loads((ROOT / "templates.json").read_text(encoding="utf-8"))
LOG = []
ctx = type("Ctx", (), {"templates": TPL, "log": staticmethod(LOG.append)})()
REPORT = ("## Lendenwirbelsäule in 2 Ebenen\n\n## Befund\nRegelrechte Stellung. Mineralgehalt regelrecht. Neue Zeller-Ortens-"
          "Sklerose. Spondylophytenbildung L2/L3, mäßig.\n\n## Ergebnis\n1. Spondylose L2/L3.\n2. Zeller-Ortens-Sklerose.\n"
          "3. Hyperlordose.")
erg = pl._pruefen(pl.Ergebnis(raw="LWS ... neue Zeller Ortens Sklerose ...", report=REPORT), ctx)
check("EXE-Kette: Satz mit „Zeller-Ortens-Sklerose“ nicht übernommen (Befund + Ergebnis), Ergebnis lückenlos",
      "Zeller" not in erg.report and "Mineralgehalt regelrecht. Spondylophytenbildung L2/L3, mäßig." in erg.report
      and erg.report.endswith("## Ergebnis\n1. Spondylose L2/L3.\n2. Hyperlordose."), erg.report)
check("… rote Prüfzeile mit dem Satz wörtlich (CAS-Hinweise, „bitte prüfen“ = rot)",
      any("„Neue Zeller-Ortens-Sklerose.“ nicht übernommen" in h and "bitte prüfen" in h for h in erg.cas_hinweise),
      erg.cas_hinweise)
check("… Protokoll nur mit Zahl (kein Diktat-Wortlaut)", any("[UNKLAR] 2 Satz" in x for x in LOG)
      and not any("Zeller" in x for x in LOG), LOG)
ok = pl._pruefen(pl.Ergebnis(raw="x", report="## Kniegelenk rechts\n\n## Befund\nBaker-Zyste 3 cm. Hoffa-Fettkörper "
                                               "unauffällig.\n\n## Ergebnis\nBaker-Zyste."), ctx)
check("bekannte Eponyme (Baker-Zyste) bleiben, keine Prüfzeile", "Baker-Zyste 3 cm." in ok.report and not ok.cas_hinweise,
      ok.cas_hinweise)

# keine Fehlalarme: jede Vorlage, jeder Ordi-Baustein, alle Fixture-Ausgaben im Repo
texte = [((t or {}).get("display_name") or "") + "\n" + ((t or {}).get("body") or "") for t in TPL.values()]
texte += [json.dumps(json.loads((ROOT / f).read_text(encoding="utf-8")), ensure_ascii=False)
          for f in ("ordi_bausteine.json", "taught_blocks.json", "befund_regeln_fixtures.json", "phrases.json")]
alarme = []
for t in texte:
    for z in br.unklare_begriffe("## X\n\n## Befund\n" + t.replace("\\n", "\n"), TPL)[1]:
        if "Zeller" not in z:
            alarme.append(z[:120])
check(f"keine Fehlalarme auf {len(TPL)} Vorlagen, Ordi-Bausteinen und Fixtures", not alarme, alarme[:5])

src = (ROOT / "source_code" / "pipeline.py").read_text(encoding="utf-8")
uml = src[src.index("def befund_umbauen("):] if "def befund_umbauen(" in src else ""
check("Restructure ruft die Prüfung nicht (Getipptes des Arztes hat Vorrang)", uml and "_unklar(" not in uml.split("\ndef ")[0])
ts = (ROOT / "web_app" / "src" / "pipeline.ts").read_text(encoding="utf-8")
app = (ROOT / "web_app" / "src" / "App.tsx").read_text(encoding="utf-8")
check("Web-Kette: unklareBegriffe nach den Platzhaltern, Prüfzeile an die Oberfläche (Statuszeile ⚠)",
      "const [ohneUnklar, unklar] = unklareBegriffe(ohnePh, ctx.templates);" in ts and "ctx.pruefzeilen?.(unklar)" in ts
      and "pruefzeilen: lauf.nurAktuell(" in app and "setStatusText('⚠ ' + u[0]" in app)
exe = (ROOT / "source_code" / "RaKScribe.py").read_text(encoding="utf-8")
check("EXE zeigt die Prüfzeile auch ohne CAS (Kurzhinweis 20 s) und protokolliert sie ohne Wortlaut",
      'self._kurzhinweis("⚠ " + u[0], 20000)' in exe and "Prüfzeile unbekannter Begriff (Satz nicht übernommen)" in exe)
print(f"\nFEHLER: {fails}")
sys.exit(1 if fails else 0)
