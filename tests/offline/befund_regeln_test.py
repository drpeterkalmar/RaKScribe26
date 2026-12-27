#!/usr/bin/env python3
"""tests/offline/befund_regeln_test.py — v3.2-Gate: deterministische Befund-Regeln, EXE- UND Web-Engine.

Prüft source_code/befund_regeln.py (EXE) und web_app/src/befundRegeln.ts (Web, per Node)
gegen dieselbe Tabelle befund_regeln_fixtures.json: Regionen-Trenner, Ergebnis-Nummerierung,
Normalbefund-Erkennung, Seite in der Bypass-Überschrift, Prompt-Versionsmarker. Dazu die
EXE-Prompt-Auswahl (alte radiology_prompt_v4.txt darf nicht mehr still gewinnen) und die
Sync-Checks Prompt-Datei ↔ App.tsx/RaKScribe.py.

  /usr/bin/python3 tests/offline/befund_regeln_test.py
"""
import json, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]  # Umbau Schritt 24: Gate liegt in tests/offline/
sys.path.insert(0, str(ROOT / "source_code"))
import befund_regeln as br  # noqa: E402

F = json.loads((ROOT / "befund_regeln_fixtures.json").read_text())
fail = 0


def check(ok, label, detail=""):
    global fail
    fail += not ok
    print(("PASS" if ok else "FAIL"), "|", label, "" if ok else f"\n      {detail}")


print("── PY: Regionen-Trenner")
for c in F["split"]:
    got = br.split_regionen(c["in"])
    check(got == c["out"], c["name"], f"got {got!r}")
print("── PY: Ergebnis-Nummerierung")
for c in F["nummerieren"]:
    got = br.ergebnis_nummerieren(c["in"])
    check(got == c["out"], c["name"], f"got {got!r}")
print("── PY: Ergebnis sofort lückenlos (kaiscribe-nummern-zeller-n1, Georg 30.11.2026)")
for c in F["lueckenlos"]["faelle"]:
    got = br.ergebnis_lueckenlos(c["in"], c.get("vorher"))
    check(got == c["out"], f"lückenlos: {c['name']}", f"got {got!r}")
    check(br.ergebnis_lueckenlos(got) == got, f"lückenlos zweimal gleich: {c['name'][:50]}", "nicht idempotent")
    vor, nach = c["in"].split("## Ergebnis")[0], got.split("## Ergebnis")[0]
    check(vor == nach, f"lückenlos: Text vor dem Ergebnis unverändert: {c['name'][:40]}", nach)
for c in F["lueckenlos"]["cursor"]:
    e = br.nummern_edits(c["in"], c.get("vorher"))
    got = [br.cursor_nach_edits(p, e) for p in c["pos"]]
    check(got == c["out"], f"lückenlos Cursor: {c['name']}", got)
print("── PY: CSA-Regel (Skill 3ac)")
for c in F["csa"]:
    got = br.csa_bereinigen(c["in"])
    check(got == c["out"], c["name"], f"got {got!r}")
print("── PY: '## Befund' sichern")
for c in F["befund_sichern"]:
    got = br.befund_ueberschrift_sichern(c["in"])
    check(got == c["out"], c["name"], f"got {got!r}")
print("── PY: Bypass-Ergebnis mit Seite")
for c in F["ergebnis_seite"]:
    got = br.ergebnis_mit_seite(c["ergebnis"], c["raw"])
    check(got == c["out"], f"{c['ergebnis'][:40]} + '{c['raw']}'", f"got {got!r}")
print("── PY: Seite in der Bypass-Überschrift")
for c in F["titel_seite"]:
    got = br.titel_mit_seite(c["titel"], c["raw"])
    check(got == c["out"], f"{c['titel']} + '{c['raw']}'", f"got {got!r}")
print("── PY: Rho-Textbaustein (v3.9.0, Georg 13.10.)")
for c in F["rho"]["erkennen"]:
    g = list(br.rho_erkennen(c["in"]))
    check(g == c["out"], f"rho erkennen: {c['in'][:45]!r}", g)
for c in F["rho"]["einfuegen"]:
    g = br.rho_einfuegen(c["report"], c["score"])
    check(g == c["out"], f"rho einfügen: {c['report'][:30]!r}", g)
print("── PY: Prompt-Versionsmarker")
for c in F["mammasono_beidseits"]:  # v3.7.2 Peter: Mammasono immer beidseits
    g = br.mammasono_beidseits(c["in"])
    check(g == c["out"], f"mammasono: {c['in'][:40]!r}", g)
for c in F["prompt_version"]:
    check(br.prompt_version(c["in"]) == c["version"] and br.strip_prompt_marker(c["in"]) == c["stripped"], c["in"][:50])
W = F["widerspruch"]  # v3.15.5: umschriebene Skelettbefunde vs. Normalsätze der Vorlage
TPL = json.loads((ROOT / "templates.json").read_text(encoding="utf-8"))
for c in W["bereinigen"]:
    g = br.widersprueche_bereinigen(c["in"], c["diktat"])[0]
    check(g == c["out"], f"widerspruch: {c['name']}", g)
for c in W["einschraenken"]:
    g = br.satz_einschraenken(c["in"])
    check(g == c["out"], f"einschränken: {c['in'][:40]!r}", g)
for c in W["befunde"]:
    g = [[b["id"], b["phrase"], b["global"]] for b in br.widerspruch_befunde(c["in"])]
    check(g == c["out"], f"befunde: {c['in']!r}", g)
for c in W["prompt"]:
    g = br.widerspruch_prompt(br.widerspruch_befunde(c["diktat"]), TPL[c["vorlage"]]["body"])
    check(g == c["out"], f"wid-prompt: {c['diktat']!r}", g)
for c in F["georg_2011"]["faelle"]:   # kaiscribe-georg-2011-n1 (Georg 20.11.2026): Grundregeln
    g = br.grundregeln(c["in"], c["diktat"], TPL)[0]
    check(g == c["out"], f"georg_2011: {c['name']}", g)
    check(br.grundregeln(g, c["diktat"], TPL)[0] == g, f"georg_2011 zweimal gleich: {c['name'][:50]}", "nicht idempotent")
for c in F["georg_2311"]["faelle"]:   # kaiscribe-schulter-ergebnis-n1 (Georg 22./23.11.2026, Punkte 48–70)
    g = br.grundregeln(c["in"], c["diktat"], TPL)[0]
    check(g == c["out"], f"georg_2311: {c['name']}", g)
    check(br.grundregeln(g, c["diktat"], TPL)[0] == g, f"georg_2311 zweimal gleich: {c['name'][:50]}", "nicht idempotent")
for c in F["lernen_w47"]["faelle"]:   # W47 zurückgenommen (Peter 10.12.2026): Wirbelsäulen-Titel immer Langform
    g = br.grundregeln(c["in"], c["diktat"], TPL)[0]
    check(g == c["out"], f"lernen_w47: {c['name']}", g)
    check(br.grundregeln(g, c["diktat"], TPL)[0] == g, f"lernen_w47 zweimal gleich: {c['name'][:50]}", "nicht idempotent")
for c in F["ursula_2011"]["faelle"]:   # kaiscribe-ursula-2011-text-n1 (Ursula 20.11.2026, Punkte 3/4/7/10)
    g = br.grundregeln(c["in"], c["diktat"], TPL)[0]
    check(g == c["out"], f"ursula_2011: {c['name']}", g)
    check(br.grundregeln(g, c["diktat"], TPL)[0] == g, f"ursula_2011 zweimal gleich: {c['name'][:50]}", "nicht idempotent")
for c in F["ursula_2011"]["nachbearbeiten"]:   # Punkt 1: Ergebnistext nie als Überschrift
    g = br.nachbearbeiten(c["in"])
    check(g == c["out"], f"ursula_2011 nachbearbeiten: {c['name']}", g)
for c in F["ursula_2011"]["schluss"]:   # Punkte 5/8: Schluss der Kette
    g = br.befund_schluss(c["in"])[0]
    check(g == c["out"], f"ursula_2011 Schluss: {c['name']}", g)
    check(br.befund_schluss(g)[0] == g, f"ursula_2011 Schluss zweimal gleich: {c['name'][:50]}", "nicht idempotent")
for c in F["georg_2311"]["teile"]:
    g = br.teile_zusammenlegen(c["in"], c["diktat"])[0]
    check(g == c["out"], f"georg_2311 Teile: {c['name']}", g)
for c in F["georg_2311"]["nur_text"]:
    g = br.nur_text_ueberschriften(c["in"])
    check(g == c["out"], f"georg_2311 Nur Text: {c['name']}", g)
for c in F["rho"]["osteopen"]:   # kaiscribe-rho-osteopen-n1 (Georg 22.11.2026): Rho ≥ 7 → Osteopenischer Knochenaspekt
    g = br.osteopen_ersetzen(c["report"], c["diktat"])[0]
    check(g == c["out"], f"rho osteopen: {c['name'][:50]}", g)
    check(br.osteopen_ersetzen(g, c["diktat"])[0] == g, f"rho osteopen zweimal gleich: {c['name'][:40]}", "nicht idempotent")
for c in F["rho"]["regel"]:   # kaiscribe-rho-regel-becken-n1 (Kanban #533): EINE Rho-Regel (Score ≥ 7, LWS, keine DEXA)
    g = list(br.rho_regel_anwenden(c["report"], c["dexa"]))
    check(g == [c["out"], c["grund"]], f"rho regel: {c['name'][:50]}", g)
    check(br.osteopen_ersetzen(g[0], "")[0] == g[0] or br.RHO_TITEL in g[0], f"rho regel ohne Rho-Teil kein Osteopen: {c['name'][:30]}", g)
for c in F["rho"]["regel_score"]:
    g = list(br.rho_regel(c["score"], c["lws"], c["dexa"]))
    check(g == c["out"], f"rho regel score: {c['score']!r}/{c['lws']}/{c['dexa']}", g)
check(all(("Score 6" not in c["name"]) or br.RHO_TITEL not in c["out"] for c in F["rho"]["regel"])
      and any("Score 6" in c["name"] for c in F["rho"]["regel"]), "rho regel: Score 6 erzeugt nichts (Register Rho-Ausgänge)")
for c in F["rho"]["ans_ende"]:   # kaiscribe-georg-2011-n1 (Punkt 19): Rho-Befund am Schluss
    g = br.rho_ans_ende(c["in"])
    check(g == c["out"], f"rho ans Ende: {c['in'][:30]!r}", g)
for c in F["abschnitte"]["faelle"]:   # v3.18.13 (Peter 14.11.2026, #314): Abschnittsprüfung
    g = br.abschnitte_bereinigen(c["in"], c["diktat"], TPL)[0]
    check(g == c["out"], f"abschnitte: {c['name']}", g)
print("── PY: unklare Namens-Begriffe (kaiscribe-nummern-zeller-n1 Teil 2, „Zeller-Ortens-Sklerose“)")
for c in F["unklare_begriffe"]["faelle"]:
    g = list(br.unklare_begriffe(c["in"], TPL))
    check(g == [c["out"], c["zeilen"]], f"unklar: {c['name']}", g)
    check(br.unklare_begriffe(g[0], TPL) == (g[0], []), f"unklar zweimal: nichts mehr: {c['name'][:40]}", "nicht idempotent")
print("── PY: Kurzsätze (v3.16.6: Empfehlungen wählen keine Vorlage, diktierte Kurzsätze bleiben erhalten)")
for c in F["kurzsaetze"]["ohne"]:
    g = br.ohne_empfehlungen(c["in"])
    check(g == c["out"], f"ohne Empfehlung: {c['in'][:45]!r}", g)
for c in F["kurzsaetze"]["sichern"]:
    g = br.kurzsaetze_sichern(c["in"], c["diktat"])[0]
    check(g == c["out"], f"kurzsatz: {c['name']}", g)

print("── PY: K&L-Wächter (v3.18.4, RH 38: Grad nur aus Diktat oder IB Lab)")
for c in F["kl"]["grade"]:
    g = br.kl_grade(c["in"])
    check(g == c["out"], f"kl-grade: {c['in'][:45]!r}", g)
for c in F["kl"]["bereinigen"]:
    g = br.kl_bereinigen(c["in"], c["diktat"], c["erlaubt"])[0]
    check(g == c["out"], f"kl: {c['name']}", g)
for c in F["kl"]["adjektiv"]:   # v3.18.5 (Nachtrag RH 99): Grad zum Adjektiv nur bei diktierter Arthrose
    g = br.kl_adjektiv_grade(c["in"])
    check(g == c["out"], f"kl-adjektiv: {c['in'][:45]!r}", g)
print("── PY: Arthrose-Wächter (v3.18.5, Nachtrag RH 99: keine Arthrose ohne Diktat)")
for c in F["arthrose"]["bereinigen"]:
    g = br.arthrose_bereinigen(c["in"], c["diktat"])[0]
    check(g == c["out"], f"arthrose: {c['name']}", g)
print("── PY: Chirp-Satzzeichen-Marken (v3.18.11, Echttest 14.11.)")
for c in F["stt_satzzeichen"]["faelle"]:
    g = br.stt_satzzeichen(c["in"])
    check(g == c["out"], f"stt-marken: {c['in'][:45]!r}", g)
print("── PY: Satzzeichen-Wort im fertigen Befund (kaiscribe-t1-punkt-n1)")
for c in F["stt_woerter_befund"]["faelle"]:
    g = br.stt_woerter_befund(c["in"])
    check(g == c["out"], f"stt-befund: {c['name']}", g)
    g = br.nachbearbeiten(c["in"])
    check(c["out"].split("## Befund")[1].split("## Ergebnis")[0] in g, f"stt-befund über nachbearbeiten: {c['name']}", g)
    e = br.stt_woerter_edits(c["in"])   # kaiscribe-punkt-satzende-n1: Edits fürs Befundfeld ≡ stt_woerter_befund
    check(br.edits_anwenden(c["in"], e) == c["out"], f"stt-befund als Edits: {c['name']}", e)
print("── PY: Satzzeichen-Wort am Anfang einer Ergänzung (kaiscribe-punkt-satzende-n1)")
for c in F["stt_woerter_anschluss"]["faelle"]:
    g = br.stt_woerter_anschluss(c["vor"], c["in"])
    check(g == c["out"], f"stt-anschluss: {c['vor'][-20:]!r} + {c['in']!r}", g)

print("── PY: Fuß-Winkel – Stellungs-/Gewölbesatz weg (standardbefunde-ruecklauf-n2, Georg 15.12.2026)")
for c in F["fuss_winkel"]["faelle"]:
    g = br.fuss_winkel_streichen(c["in"], c["diktat"], c.get("winkel_bleibt", False))[0]
    check(g == c["out"], f"fuß-winkel: {c['name']}", g)
    check(br.fuss_winkel_streichen(g, c["diktat"], c.get("winkel_bleibt", False))[0] == g, f"fuß-winkel zweimal gleich: {c['name'][:40]}", "nicht idempotent")

# kaiscribe-fuss-gelenkwinkel-n1: auch nach dem Modell steht der Satzteil wieder da – nie bei Hallux valgus/Fehlstellung
_VOR = "## Fuß\n\n## Befund\nDas Fußgewölbe ist regulär ausgebildet bei ordnungsgemäßen Gelenkwinkeln. {0}\n\n## Ergebnis\n{0}"
_KI = _VOR.replace(" bei ordnungsgemäßen Gelenkwinkeln", "")
for _d, _zurueck in (("Arthrodese im Großzehengrundgelenk.", True), ("Eine Schraube im Os metatarsale I.", True), ("Hallux valgus. Arthrodese.", False),
                     ("Arthrodese. Luxation der Kleinzehe.", False), ("Arthrodese. Keine Luxation.", True), ("Plantarer Fersensporn.", False)):
    g = br.fuss_winkel_zurueck(_KI.format(_d), _VOR.format(_d), _d)
    check(g == (_VOR if _zurueck else _KI).format(_d), f"gelenkwinkel nach dem Modell: {_d}", g)

_F = "Ansonsten ist das Fußskelett nach Form, Größe, Anzahl und Stellung der Phalangen normal."
_L = "## Fuß\n\n## Befund\nAufgehobene Artikulation. Das Fußgewölbe ist regulär ausgebildet{}.\n\n## Ergebnis\nLuxation im Großzehengrundgelenk."
check(br.fuss_winkel_zurueck(_VOR.format("Arthrodese.") + "\n\n" , _VOR.format("Arthrodese."), "Arthrodese.").count("Gelenkwinkeln") == 1, "gelenkwinkel nicht doppelt")
g = br.fuss_winkel_zurueck(_VOR.format("Arthrodese. " + _F), _VOR.format("Arthrodese."), "Arthrodese.")
check("Ansonsten ist das Fußskelett nach Form, Größe und Anzahl der Phalangen normal." in g, "Stellung fällt aus dem umgestellten Form-Satz", g)
g = br.fuss_winkel_zurueck(_VOR.format("Hallux valgus. " + _F), _VOR.format("Hallux valgus."), "Hallux valgus.")
check(_F in g, "Hallux valgus: Form-Satz unverändert", g)
g = br.fuss_winkel_zurueck(_L.format(" bei ordnungsgemäßen Gelenkwinkeln"), _VOR.format("Luxation."), "Luxation im Großzehengrundgelenk.")
check(g == _L.format(""), "Luxation nur noch im Ergebnis: Gelenkwinkel fallen weg", g)

print("── PY: EXE-Prompt-Auswahl (waehle_prompt)")
NEU = "<!-- RAKSCRIBE_PROMPT_VERSION: 2026-10-05-a -->\nNEU"
ALT_V4 = "<role>alter v4-Prompt ohne Nummerierung</role>"
ALT_MARK = "<!-- RAKSCRIBE_PROMPT_VERSION: 2026-09-01-x -->\nALT"
GLEICH_EDIT = "<!-- RAKSCRIBE_PROMPT_VERSION: 2026-10-05-a -->\nNEU + lokale Ergänzung"
t, q, h = br.waehle_prompt(NEU, [("radiology_prompt_v4.txt", ALT_V4), ("radiology_prompt.txt", "")])
check(t == NEU and q == "eingebaut" and "radiology_prompt_v4.txt" in h, "alte v4 ohne Marker → eingebauter Prompt + Hinweis", (q, h))
t, q, h = br.waehle_prompt(NEU, [("radiology_prompt_v4.txt", ""), ("radiology_prompt.txt", ALT_MARK)])
check(t == NEU and "2026-09-01-x" in h, "gespeicherter alter Prompt (älterer Marker) → eingebaut", (q, h))
t, q, h = br.waehle_prompt(NEU, [("radiology_prompt_v4.txt", ""), ("radiology_prompt.txt", GLEICH_EDIT)])
check(t == GLEICH_EDIT and q == "radiology_prompt.txt" and not h, "lokal gespeichert mit aktuellem Marker → lokal", (q, h))
t, q, h = br.waehle_prompt("", [("radiology_prompt_v4.txt", ""), ("radiology_prompt.txt", ALT_V4)])
check(t == ALT_V4, "ohne Bundle (Entwicklung) → lokale Datei", (q, h))
# v3.3.2 (Gutachten P3-5): Zahlen im Marker numerisch vergleichen
V32 = "<!-- RAKSCRIBE_PROMPT_VERSION: 2026-10-05-v32 -->\nNEU32"
V4 = "<!-- RAKSCRIBE_PROMPT_VERSION: 2026-10-05-v4 -->\nALT4"
t, q, h = br.waehle_prompt(V32, [("radiology_prompt.txt", V4)])
check(t == V32 and "v4" in h, "Marker v4 ist älter als v32 (numerisch, nicht Text)", (q, h))
check(br.version_kleiner("2026-10-05", "2026-10-05-a") and not br.version_kleiner("2026-10-05-b", "2026-10-05-a")
      and br.version_kleiner("2026-9-30", "2026-10-01"), "version_kleiner: Datum + Buchstabe")

print("── SYNC: Prompt-Datei ↔ Apps")
prompt = (ROOT / "radiology_prompt.txt").read_text()
pv = br.prompt_version(prompt)
check(bool(pv), "radiology_prompt.txt hat Versionsmarker", pv)
app = (ROOT / "web_app/src/App.tsx").read_text()
check("radiology_prompt.txt?raw" in app, "Web importiert radiology_prompt.txt (eine Quelle)")
check("const newDefaultPrompt =" not in app, "kein zweiter Gen-Prompt mehr in App.tsx")
exe = (ROOT / "source_code/RaKScribe.py").read_text()
pl = (ROOT / "source_code/pipeline.py").read_text()  # Umbau Schritt 15: Befund-Kette der EXE in pipeline.py
check("befund_regeln" in exe and "waehle_prompt" in exe and "_pl.befund_aus_diktat(" in exe
      and "br.split_regionen(raw)" in pl and "br.nachbearbeiten(roh)" in pl,
      "EXE nutzt befund_regeln (Prompt-Wahl, Trenner, Nummerierung über pipeline.py)")
wf = (ROOT / ".github/workflows/build-exe.yml").read_text()
check("radiology_prompt.txt;." in wf and "befund_regeln" in wf, "EXE-Build bündelt Prompt + befund_regeln")
import gemini  # noqa: E402  (Umbau Schritt 14: SYS_MSG der EXE liegt in gemini.py)
gem_ts = (ROOT / "web_app/src/gemini.ts").read_text()  # Umbau Schritt 18: SYS_MSG der Web-App liegt in gemini.ts
m_web = re.search(r'export const SYS_MSG =\s*((?:"[^"]*"\s*\+?\s*)+);', gem_ts)
sys_exe = gemini.SYS_MSG
sys_web = "".join(re.findall(r'"([^"]*)"', m_web.group(1))) if m_web else None
check(sys_exe is not None and sys_exe == sys_web, "systemInstruction EXE == Web", f"EXE={sys_exe!r}\n      WEB={sys_web!r}")

print("── SYNC: gemeinsame Daten (Umbau Schritt 20, Gutachten P2-2/P2-13)")
PH = json.loads((ROOT / "phrases.json").read_text())
check({"chirp", "medical_exe", "medical_web"} <= set(PH) and (len(PH["chirp"]), len(PH["medical_exe"]), len(PH["medical_web"])) == (85, 292, 565),
      "phrases.json: chirp 85, medical_exe 292, medical_web 565", {k: len(v) for k, v in PH.items() if k != "_doc"})
check(len(set(PH["medical_web"])) == len(PH["medical_web"]) and len(set(PH["chirp"])) == len(PH["chirp"]), "Phrasenlisten ohne Doppelte (Web/chirp)")
stt_py = (ROOT / "source_code/stt.py").read_text()
stt_ts = (ROOT / "web_app/src/stt.ts").read_text()
check("phrases.json" in stt_py and "MEDICAL_PHRASES = [" not in stt_py and "CHIRP_PHRASES = [" not in stt_py
      and '"medical_exe"' in stt_py and '"chirp"' in stt_py, "EXE liest Phrasen nur aus phrases.json (medical_exe, chirp)")
check("MEDICAL_PHRASES" not in stt_ts and "CHIRP_PHRASES" not in stt_ts and "../../phrases.json" in app
      and "phrasesData.medical_web" in app and "phrasesData.chirp" in app, "Web liest Phrasen nur aus phrases.json (medical_web, chirp)")
check('--add-data "../phrases.json;."' in wf, "EXE-Build bündelt phrases.json")
check(not (ROOT / "web_app/src/templates.json").exists() and "import templatesData from '../../templates.json'" in app,
      "Vorlagen nur einmal: templates.json im Root (Web importiert sie, keine Kopie)")

print("── TS: dieselben Fixtures durch web_app/src/befundRegeln.ts")
ts = subprocess.run(["node", "--experimental-strip-types", "befund_regeln_test.mjs"], cwd=ROOT / "web_app",
                    capture_output=True, text=True)
for ln in ts.stdout.strip().splitlines():
    if not ln.startswith("PASS"):
        print("  [TS]", ln)
if ts.returncode != 0:
    fail += 1
    print(ts.stderr[-2000:])
print(f"\n{'✅ ALLE GRÜN' if not fail else f'❌ {fail} FAIL'} (PY + TS)")
sys.exit(1 if fail else 0)
