"""Regel-Wächter (kaiscribe-kl-tabelle-zurueck-n1, Georg Riegler 18.11.2026: „Wir haben Regeln definiert beim KaiScribe. Die
müssen sitzen!!“). Anlass: 80a36ae (12.11.) hat die freigegebene K&L-Tabelle still aus radiology_prompt.txt gestrichen.
tests/regel_register/regeln.json führt jede freigegebene Befundregel mit Prüfwortlaut je Datei. Rot, wenn
  - ein Prüfwort in seiner Datei fehlt (Prompt EXE + Web, Web-Validator, Regel-Module, IB-Lab-Bausteine, Fehlhör-Liste),
  - eine Pflicht-Regel aus dem Register verschwindet (Skill-Regeln 1–13 und 3a–3af, K&L-Tabelle 0–4, Ergebnisformate,
    IB-Lab-Sätze) oder ein Eintrag ohne Quelle/Datum/Status ist,
  - die Web-App den Gen-Prompt nicht mehr aus radiology_prompt.txt lädt (dann gälte der Wächter fürs Web nicht).
Ein Commit, der einen Register-Wortlaut entfernt, geht damit nur zusammen mit einer Register-Änderung (Datum + Quelle).
Aufruf: python3 tests/offline/test_regel_register.py"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
REG = json.loads((ROOT / "tests" / "regel_register" / "regeln.json").read_text(encoding="utf-8"))
fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else detail)
    fails += 0 if ok else 1


# Skill radiology-shoulder-dictation, „Diktat-Verarbeitungsregeln“ (Stand 18.11.2026, Z. 66–101) + Erstbefüllung laut Brief
SKILL = ["1", "2", "3"] + [f"3{c}" for c in "abcdefghijklmnopqrstuvwxyz"] + ["3aa", "3ab", "3ac", "3ad", "3ae", "3af"] \
    + ["4", "5", "5a", "5b", "6", "7", "8", "9", "10", "11", "12", "13"]
PFLICHT = SKILL + ["kl-0", "kl-1", "kl-2", "kl-3", "kl-4", "kl-wann", "kl-rh38", "kl-ergebnis", "kl-knie-fp", "kl-knie-betont",
                   "kl-bsp-schulter", "kl-bsp-ellbogen", "kl-bsp-knie", "kl-koala", "ergebnis-format", "ibl-frog", "ibl-text-immer", "ibl-lama",
                   "ibl-panda", "ibl-rho", "ibl-squirrel", "ibl-squirrel-diktat", "ibl-squirrel-achse", "wid-erguss", "wid-ki-pathologie", "val-kl",
                   "mehrfach-untersuchung", "gws-ap-normaltext", "rho-osteopen", "rho-titel-nummer",
                   # kaiscribe-schulter-ergebnis-n1 (Georg 22./23.11.2026, Punkte 48–70)
                   "georg-schulter-reihenfolge", "georg-enthesiopathie", "georg-ueberschriften-fett", "georg-stt-2311", "georg-sono-bursa", "georg-fraktur-kortikalis", "georg-im-uebrigen-nur-nach-patho", "georg-nerv-unauffaellig", "georg-hueft-op-seite", "georg-dunn", "georg-doppelte-teile", "georg-hippo-10mm", "georg-kombi-diktat", "georg-nie-unter-normalvorlage", "georg-koala-aus", "georg-ergebnis-einfuegen", "georg-geruest-bleibt", "georg-unterarm", "georg-verlauf-zuerst", "georg-hippo-stellung", "georg-kl-adjektiv-zeile",
                   # kaiscribe-ws-regionswort-ergebnis-n1 (Georg 25.12.2026)
                   "rh23-ansage-ueberall", "rh3-nachdiktat-gewinnt", "rh11-funktion-auffaellig", "rh11-ibl-ergebnis-bleibt",
                   # kaiscribe-ohne-gemini-n1 (Peter 23.11.2026): kein Gemini-Rückfall, rote Prüfzeile ohne KI
                   "ohne-ki-pruefzeile",
                   # kaiscribe-ursula-2011-text-n1 (Ursula 20.11.2026; Th: Peter 23.11.2026)
                   "ursula-prozent", "ursula-ws-ohne-seite", "ursula-im-uebrigen-folge", "ursula-schreibweisen", "ursula-th-wirbel",
                   "ursula-ergebnis-kein-titel", "ursula-schluss", "ursula-seite-laut-cas",
                   # kaiscribe-rho-regel-becken-n1 (Kanban #533, Georg 23.11.2026 „Die Regel muss sitzen!“)
                   "rho-eine-regel", "hippo-ergebnis-becken",
                   # kaiscribe-dexa-doppelt-rh60-n1 (Ursula 23.11.2026, RH 60)
                   "nie-dexa-vorlage", "kein-platzhalter",
                   # kaiscribe-phlebo-vorlage-n1 (Georg 11.12.2026)
                   "phlebo-vorlage-cas", "phlebo-km-standard",
                   # kaiscribe-phlebo-bibliothek-an-n1 (Georg 14.12.2026 „Passt“)
                   "phlebo-satzbibliothek",
                   # kaiscribe-schluckakt-frei-n1 (Georg 29.12.2026 „a) passt, freischalten“)
                   "schluckakt-satzbibliothek",
                   # kaiscribe-nicht-diktiert-streichen-n1 (Georg 26.11.2026 „1b“, Karte #542; ersetzt georg-nicht-diktiert-normal)
                   "georg-nicht-diktiert-streichen",
                   # kaiscribe-lektor-einbau-n1 (Peter 26.11.2026 „Go: a“): Lektor nur mit Schalter, nur über den Wächter
                   "lektor-schalter-aus",
                   # kaiscribe-nummern-zeller-n1 (Georg 30.11.2026): Ergebnis beim Bearbeiten sofort lückenlos
                   "ergebnis-lueckenlos", "unklar-eponym",
                   # kaiscribe-bld-laenger-register-n1 (Georg 10.12.2026 „+ heißt länger“, Salzer/IB Lab 30.11.2026)
                   "ibl-bld-laenger",
                   # kaiscribe-hws-titel-langform-n1 (Peter 10.12.2026): Wirbelsäulen-Titel immer Langform (W47 zurückgenommen)
                   "lernen-w47-hws-titel",
                   # kaiscribe-knie-ganzbein-n1 (Georg 11.12.2026 „ES MUSS SO EINE UMGEBUNG WIE IN DER ORDINATION SEIN!!“)
                   "leitsatz-arzt-diktiert-nur-saetze", "uebung-geruest-neuer-befund", "geruest-neuer-teil-cas-reihenfolge",
                   "uebung-ueberschriften-fett", "uebung-paritaet-gate", "ibl-seite-beleg",
                   # kaiscribe-uebung-geruest-fehlt-n1 (Georg 12.12.2026): erst testen, dann freigeben; jede Regel mit Soll-Fall
                   "freigabe-erst-nach-soll",
                   # kaiscribe-rh43-ergebnis-je-untersuchung-n1 (Georg 18.12.2026, stehende Regel): Ergebnis je Untersuchung
                   "georg-ergebnis-je-untersuchung", "nb-regionswort-weg", "nb-hinweis-je-abschnitt",
                   # kaiscribe-kp-evolution-kompakt-n1 (Peter 18.12.2026, stehende Regel): EINE Kette für kp + rg
                   "kp-gemeinsame-kette", "nb-stehender-befund-bleibt", "nb-kopplung-je-seite",
                   # kaiscribe-diagnose-beschreibung-n1 (Georg 16.12.2026 „Wir sagen diagnose und du beschreibst“ – „Das darf
                   # auch nie wieder raus!!!“)
                   "diagnose-beschreibt", "faehigkeiten-paritaet",
                   # kaiscribe-titel-seite-becken-hueft-kombi-n1 (Georg 18.12.2026, stehende Regeln)
                   "georg-titel-seite-becken-hueft-kombi", "georg-funktion-titel",
                   # kaiscribe-ergebnis-aufzaehlung-n1 (Georg 19.12.2026 RH72/RH78): Ergebnis als Aufzählung auch bei „Wurst“-Diktat
                   "nb-ergebnis-aufzaehlung",
                   # kaiscribe-normalsatz-raus-allgemein-n1 (Georg 19.12.2026 „Normalsatz raus … In jedem Befund.“)
                   "normalsatz-raus-allgemein", "normalsatz-wortlaut-tabelle",
                   # kaiscribe-normalsatz-endgueltig-n1 (Georg 20.12.2026 „Fixiere das endgültig!“)
                   "normalsatz-endgueltig"]

regeln = REG["regeln"]
ids = [r["id"] for r in regeln]
check("Register: keine doppelten IDs", len(ids) == len(set(ids)), [i for i in ids if ids.count(i) > 1])
fehlt = [i for i in PFLICHT if i not in ids]
check(f"Register: alle {len(PFLICHT)} Pflicht-Regeln da (Skill 1–13, 3a–3af, K&L 0–4, Formate, IB Lab)", not fehlt, fehlt)
for r in regeln:
    ok = all(str(r.get(k) or "").strip() for k in ("titel", "quelle", "datum", "status")) \
        and r["status"] in ("vorhanden", "ergänzt", "unklar", "ersetzt") and re.fullmatch(r"\d{4}-\d{2}-\d{2}", r["datum"]) \
        and isinstance(r.get("pruefwort"), dict) and r["pruefwort"]
    if not ok:
        check(f"Regel {r.get('id')}: Titel, Quelle, Datum (JJJJ-MM-TT), Status und Prüfwort", False, r)
    # Status „ersetzt“ (26.11.2026): alte Regel bleibt sichtbar, nennt die neue (ersetzt_durch) – nie still gelöscht
    if r.get("status") == "ersetzt" and r.get("ersetzt_durch") not in ids:
        check(f"Regel {r.get('id')}: „ersetzt“ nennt die gültige Regel (ersetzt_durch)", False, r)

texte = {}
for r in regeln:
    for datei, woerter in (r.get("pruefwort") or {}).items():
        if datei not in texte:
            pfad = ROOT / datei
            texte[datei] = pfad.read_text(encoding="utf-8") if pfad.exists() else None
        if texte[datei] is None:
            check(f"Regel {r['id']}: Datei {datei} vorhanden", False)
            continue
        for w in woerter:
            if w not in texte[datei]:
                check(f"Regel {r['id']} ({r['titel'][:50]}): Wortlaut in {datei}", False, f"fehlt: {w[:160]}")
print(f"   {sum(len(w) for r in regeln for w in r['pruefwort'].values())} Prüfwörter in "
      f"{len({d for r in regeln for d in r['pruefwort']})} Dateien geprüft")

# kp-mitverbessern-1912 (Peter 19.12.2026 19:53 „Bitte Kompaktmodus mitverbessern.“): jede Regel ab 19.12.2026 gilt auch für
# kp in der Kompakt-Kette → mind. ein Soll-Fall mit kuerzel „kp“, sonst „nur_rg“ mit Grund (persönlicher Wortlaut Georgs oder
# Peters Kompakt-Entscheidung geht vor). Rot, sobald eine neue Regel nur für rg geprüft wird.
_soll = json.loads((ROOT / "tests" / "regel_register" / "soll_faelle.json").read_text(encoding="utf-8"))["faelle"]
_kp_regeln = {x for f in _soll if f.get("kuerzel") == "kp" for x in f.get("regeln") or []}
_ohne_kp = [r["id"] for r in regeln if r.get("datum", "") >= "2026-12-19" and r.get("status") != "ersetzt"
            and r["id"] not in _kp_regeln and not str(r.get("nur_rg") or "").strip()]
check("Regel kp-mitverbessern-1912: jede Regel ab 19.12.2026 hat einen kp-Soll-Fall (oder nur_rg mit Grund)", not _ohne_kp, _ohne_kp)

# Die Web-App lädt denselben Gen-Prompt (Vite ?raw) – sonst gälte der Wächter fürs Web nicht
web = "\n".join(p.read_text(encoding="utf-8") for p in (ROOT / "web_app" / "src").glob("*.ts*"))
check("Web-App lädt den Gen-Prompt aus radiology_prompt.txt (?raw)", re.search(r"radiology_prompt\.txt\?raw", web) is not None)

# lernen-w47-hws-titel (Peter 10.12.2026 „Ja“): diktiertes „HWS“/„LWS“/„BWS“ lässt den Titel in Langform – rot, sobald ein
# Wirbelsäulen-Titel wieder zur Kurzform wird (Schalter WS_KURZ oder neue Kürzung an anderer Stelle der Grundregeln)
sys.path.insert(0, str(ROOT / "source_code"))
import befund_regeln as br  # noqa: E402
for lang, kurz in (("Halswirbelsäule", "HWS"), ("Lendenwirbelsäule", "LWS"), ("Brustwirbelsäule", "BWS")):
    vor = f"## {lang} in 2 Ebenen\n\n## Befund\nRegelrechte Stellung.\n\n## Ergebnis\nUnauffällig."
    raus = br.grundregeln(vor, f"{kurz} in zwei Ebenen. Unauffällig.")[0]
    check(f"Regel lernen-w47-hws-titel: „{kurz}“ diktiert → Titel „{lang} in 2 Ebenen“",
          raus.split("\n")[0] == f"## {lang} in 2 Ebenen", raus.split("\n")[0])
check("Regel lernen-w47-hws-titel: WS_KURZ alle aus", not any(v["aktiv"] for v in br.WS_KURZ.values()), br.WS_KURZ)

print(f"\nFEHLER: {fails}")
sys.exit(1 if fails else 0)
