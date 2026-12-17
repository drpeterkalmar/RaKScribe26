"""Gate Befund-Vorschau / Druckansicht (Georg 17.12.2026: „Ja“ zur Druckansicht – kaiscribe-besprochenes-bauen-n1).

Prüft die Soll-Fälle tests/regel_register/vorschau_faelle.json (1 Seite, mehrseitig, Mammo, mehrere Untersuchungen):
  - Briefkopf wie das KaiRIS-Befund-PDF (Logo-Wortmarke, Ärzte, Adressblock, „BEFUND“, Name/geb., „Graz, am …/rg/“, Fuß),
  - Titel fett + unterstrichen, „Ergebnis:“ fett, Gruß, Unterschrift des Arztes, QR rechts UNTER der Unterschrift,
  - mehrseitig „---bitte wenden---“ fett, mittig, am Ende von Seite 1 (nur dort), Unterschrift + QR auf der letzten Seite,
  - Mammo: Erst- und Zweitbefunder,
  - Parität EXE ≡ Übung: web_app/src/druckansicht.ts liefert für alle Fälle wörtlich dieselben Seiten (node),
    gleiche Zeichenbreiten, gleicher Sprachbefehl „Vorschau“ (nur als eigener Satz), gleicher Schalter (rg an, kp aus),
  - NUR ANSICHT: druckansicht.py schreibt keine Datei, öffnet kein Netz, ruft nichts auf.
Aufruf: python3 tests/offline/test_druckansicht.py (node ≥ 22 für den Web-Teil)"""
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import druckansicht as D  # noqa: E402
import druck_schrift  # noqa: E402
import nb_sitzung as NBS  # noqa: E402

F = json.loads((ROOT / "tests" / "regel_register" / "vorschau_faelle.json").read_text(encoding="utf-8"))
fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else f"\n   {str(detail)[:1500]}")
    fails += 0 if ok else 1


def texte(seite):
    return [op for op in seite["ops"] if op["a"] == "text"]


PY = {}
for f in F["faelle"]:
    sts = D.seiten(f["text"], f["kopf"])
    PY[f["id"]] = sts
    z = D.zusammenfassung(sts)
    soll = f["soll"]
    alle = [op for p in sts for op in texte(p)]
    check(f"{f['id']}: {soll['seiten']} Seite(n)", z["seiten"] == soll["seiten"], z)
    check(f"{f['id']}: „---bitte wenden---“ nur am Ende von Seite 1 bei Mehrseitern", z["wenden"] == soll["wenden"], z)
    if soll["wenden"]:
        w = next(op for op in texte(sts[0]) if op["s"] == D.WENDEN)
        unten = max(op["y"] for op in texte(sts[0]) if op["y"] < D.UNTEN and op["s"] != D.WENDEN)
        mitte = abs(w["x"] + D.breite(D.WENDEN, True) / 2 - D.W / 2) < 1
        check(f"{f['id']}: „bitte wenden“ fett, mittig, unter dem letzten Text von Seite 1", w["b"] and mitte and w["y"] > unten,
              (w, unten))
    check(f"{f['id']}: Titel fett + unterstrichen", z["titel"] == soll["titel"]
          and all(op["b"] for op in alle if op.get("u")), z["titel"])
    seite1 = [op["s"] for op in texte(sts[0])]
    check(f"{f['id']}: Briefkopf wie Befund-PDF (Wortmarke, Ärzte, Adresse, BEFUND, Name, Datum/Kürzel, Fuß)",
          all(x in seite1 for x in ("röntgen am kai", "Priv. Doz. Dr. Georg Riegler", "Körösistraße 9", "BEFUND",
                                    "www.röntgen-am-kai.at", "Seite 1 von %d" % z["seiten"]))
          and any(s.startswith("Name: ") for s in seite1) and any(s.startswith("Graz, am ") for s in seite1), seite1[:20])
    letzte = sts[-1]
    lt = [op["s"] for op in texte(letzte)]
    arzt = D.ARZT_NAME.get(str(f["kopf"].get("arzt") or ""), "Unterschrift")
    if soll["unterschrift_seite"]:
        sig = [op for op in texte(letzte) if op["s"] == arzt]
        qr = [op for op in letzte["ops"] if op["a"] == "rechteck"]
        check(f"{f['id']}: Gruß + Unterschrift ({arzt}) + QR auf Seite {soll['unterschrift_seite']}",
              len(sts) == soll["unterschrift_seite"] and "Mit bestem Dank für die Überweisung" in lt and sig and qr, lt[-12:])
        if sig and qr:
            q, s0 = qr[0], sig[0]
            check(f"{f['id']}: QR rechts UNTER der Unterschrift, rechtsbündig (Regel Georg 19.11.)",
                  q["y"] > s0["y"] and abs(q["x"] + q["w"] - D.RECHTS) < 0.05 and q["x"] > D.W / 2, (q, s0))
    if any("Ergebnis" in t for t in [f["text"]]):
        erg = [op for op in alle if op["s"] == "Ergebnis:"]
        check(f"{f['id']}: „Ergebnis:“ fett, „## Befund“ ohne eigene Zeile", erg and all(op["b"] for op in erg)
              and not any(op["s"] in ("Befund", "Befund:", "## Befund") for op in alle), [op["s"] for op in alle][:30])
    check(f"{f['id']}: Mammo = Erst- und Zweitbefunder", (("Erstbefunder:" in lt and "Zweitbefunder:" in lt) == soll["mammo"]), lt)
    # nichts vom Befundtext verloren (alle Wörter der Vorlage kommen in der Vorschau vor)
    woerter = [w for w in f["text"].replace("##", " ").replace("**", " ").split() if w not in ("Befund", "Ergebnis")]
    vorschau = "".join(op["s"] for op in alle).replace(" ", "").replace("\u00a0", "")   # lange Wörter brechen zeichenweise um
    fehlt = [w for w in woerter if w not in vorschau]
    check(f"{f['id']}: jedes Wort des Befunds steht in der Vorschau", not fehlt, fehlt[:10])
    for p in sts:
        aus = [op for op in texte(p) if op["x"] < 0 or op["x"] + D.breite(op["s"], op["b"], op["g"]) > D.W
               or (op["y"] > D.UNTEN and op["g"] >= 11 and op["s"] != D.WENDEN)]
        check(f"{f['id']}: Seite {p['nr']}: Text innerhalb des Blatts/Textbereichs", not aus, aus[:3])

# Mehrere Untersuchungen: 2 Leerzeilen zwischen den Untersuchungen (Formatierer-Regel 4)
mu = [op for op in texte(PY["VS-MEHRERE-UNTERSUCHUNGEN"][0])]
t2 = next(op for op in mu if op["s"] == "Schultergelenk links in 2 Ebenen")
vor = max(op["y"] for op in mu if op["y"] < t2["y"] and op["g"] == 11 and op["x"] < D.W / 2)
check("VS-MEHRERE: 2 Leerzeilen zwischen den Untersuchungen", abs(t2["y"] - vor - 3 * D.ZEILE) < 0.05, (vor, t2["y"]))
check("VS-MEHRERE: Zuweiser im Kopf", any(op["s"] == "ZW: Dr. Muster" for op in mu))

# Sprachbefehl + Schalter (EXE)
for satz, (rest, gef) in F["saetze"]:
    check(f"EXE: „{satz}“ → {gef}", NBS.vorschau_heraus(satz) == (rest, gef), NBS.vorschau_heraus(satz))
for k, an in F["kuerzel"]:
    check(f"EXE: Schalter {k or '(leer)'} → {an}", NBS.vorschau_an(k) == an)

# Nur Ansicht: keine Datei, kein Netz, kein Unterprozess, kein CAS
src = (ROOT / "source_code" / "druckansicht.py").read_text(encoding="utf-8")
check("druckansicht.py: nur Ansicht (kein open/Netz/Unterprozess/CAS)",
      not any(x in src for x in ("open(", "socket", "urllib", "requests", "subprocess", "os.system", "cas_auftrag",
                                 "clipboard", "ergebnis_schreiben")))
ts = (ROOT / "web_app" / "src" / "druckansicht.ts").read_text(encoding="utf-8")
check("druckansicht.ts: nur Ansicht (kein fetch/Speichern)", not any(x in ts for x in ("fetch(", "localStorage", "XMLHttpRequest",
                                                                                      "navigator.", "clipboard")))

# Web ≡ EXE
node = shutil.which("node")
if not node:
    print("ℹ️  node fehlt — Web-Parität nicht geprüft")
else:
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tf:
        json.dump({"faelle": [{"text": f["text"], "kopf": f["kopf"]} for f in F["faelle"]],
                   "saetze": [s for s, _ in F["saetze"]], "kuerzel": [k for k, _ in F["kuerzel"]]}, tf, ensure_ascii=False)
    r = subprocess.run([node, "--experimental-strip-types", "--no-warnings", "druckansicht_test.mjs", tf.name],
                       cwd=ROOT / "web_app", capture_output=True, text=True, timeout=120)
    check("Web: node läuft", r.returncode == 0, r.stderr[-1500:])
    if r.returncode == 0:
        web = json.loads(r.stdout)
        check("Web ≡ EXE: gleiche Zeichenbreiten", web["schrift"] == {"NORMAL": druck_schrift.NORMAL, "FETT": druck_schrift.FETT})
        for f, w in zip(F["faelle"], web["seiten"]):
            p = PY[f["id"]]
            gleich = json.loads(json.dumps(p)) == w
            if not gleich:
                diff = next(((i, a, b) for pa, pb in zip(p, w) for i, (a, b) in enumerate(zip(pa["ops"], pb["ops"])) if a != b),
                            (len(p), len(w)))
            check(f"Web ≡ EXE: {f['id']} wörtlich gleiche Seiten", gleich, None if gleich else diff)
        for (satz, soll), h in zip(F["saetze"], web["heraus"]):
            check(f"Web ≡ EXE: „{satz}“", h == soll, h)
        for (k, an), h in zip(F["kuerzel"], web["an"]):
            check(f"Web ≡ EXE: Schalter {k or '(leer)'}", h == an, h)

print(f"\n{'ALLES GRÜN' if not fails else f'FEHLER: {fails}'}")
sys.exit(1 if fails else 0)
