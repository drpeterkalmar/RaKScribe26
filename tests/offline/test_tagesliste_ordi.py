"""Gate kaiscribe-besprochenes-bauen-n3 – §9 Tagesliste „alter Wortlaut → Standard“ auch aus der Ordi (Georg 12.12.2026).

 A  Schalter tagesliste_ordi: rg und kp an, ohne Kürzel aus
 B  Maske: Namen/Nummern/Datum/E-Mail raus, Normalwortlaut bleibt; Unsicheres wird gar nicht geschrieben
 C  EXE-Sammeln: Tagesdatei je PC auf dem Lauf-Laufwerk, Fall-Kennung ohne Nr, je Fall einmal, kp/aus/leer → nichts
 D  Format-Parität: Übungsdienst (teil_b_sammeln) und EXE (tagesliste_ordi.eintragen) legen dasselbe ab
 E  Abendliste: EINE Liste aus Übung + Ordi (gleicher Wortlaut = eine Zeile, „davon Ordi n“), Restprüfung, --still
 F  EXE-Einhänger + Bau-Liste + VM-Aufruf (vm_uebung.py tagesliste, Programm im Übungspaket)
Aufruf: python3 tests/offline/test_tagesliste_ordi.py"""
import contextlib
import io
import json
import pathlib
import sys
import tempfile
import threading
import types
import datetime as dt

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
sys.path.insert(0, str(ROOT / "tools" / "uebung"))
import tagesliste_ordi as T  # noqa: E402
import tagesliste_vorbefund as TL  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅ " if ok else "❌ ") + name + ("" if ok else f"  → {detail}"))
    fails += 0 if ok else 1


# A – Schalter
check("A1 rg sammelt", T.an("rg") and T.an(" RG "))
check("A2 kp sammelt (seit kp-evolution), ohne Kürzel nicht", T.an("kp") and not T.an("") and not T.an(None))

# B – Maske
check("B1 Normalwortlaut bleibt", T.maskieren("Patella o.B.") == "Patella o.B.", T.maskieren("Patella o.B."))
m = T.maskieren("Kontrolle laut Dr. Huber empfohlen.", namen=["Huber"])
check("B2 bekannter Name → [Name]", m is not None and "Huber" not in m and "[Name]" in m, m)
m = T.maskieren("Verglichen mit der Voruntersuchung vom 01.01.2020 keine Änderung.")
check("B3 Datum → [Datum]", m is not None and "2020" not in m and "[Datum]" in m, m)
m = T.maskieren("SVNR 1234 010180 Befund o.B.")
check("B4 lange Nummer nie im Klartext", m is None or not any(ch.isdigit() for ch in m.replace("[Nr.]", "")), m)
check("B5 E-Mail nie im Klartext", (T.maskieren("Rückfragen an kai@example.org") or "").find("@") < 0)
check("B6 zu lang/leer → nicht aufnehmen", T.maskieren("x" * 500) is None and T.maskieren("  ") is None)
check("B7 Restprüfung: Ziffernfolge/Datum/@/Name → unsicher",
      T.unsicher("Nr 123456") and T.unsicher("am 3.4.2021") and T.unsicher("a@b") and T.unsicher("Herr Huber", ["Huber"])
      and not T.unsicher("Gonarthrose Grad 2, BIRADS 2"))

# C – EXE-Sammeln
TAG = dt.date(2026, 12, 18)
PAARE = [["Patella o.B.", "Patella ohne Besonderheiten."], ["Gelenkspalt re. verschmälert", "Gelenkspalt rechts verschmälert"]]
with tempfile.TemporaryDirectory() as t:
    o = str(pathlib.Path(t) / "tagesliste")
    p = T.sammeln(o, "rg", "4711234567", PAARE, heute=TAG, rechner="BEFUND-3")
    d = json.loads(pathlib.Path(p).read_text(encoding="utf-8")) if p else {}
    check("C1 Datei je Tag und PC", p and pathlib.Path(p).name == "2026-12-18_BEFUND-3.json" and d.get("quelle") == "ordi", p)
    fall = (list(d.get("standard", {}).values()) or [{}])[0].get("faelle") or []
    check("C2 Fall-Kennung ordi/<kürzel>/<Prüfsumme>, Nr nirgends in der Datei",
          fall and fall[0].startswith("ordi/rg/") and len(fall[0]) == len("ordi/rg/") + 8
          and "4711234567" not in pathlib.Path(p).read_text(encoding="utf-8"), fall)
    check("C3 beide Paare, alt → neu wie die Übung", sorted(e["alt"] for e in d["standard"].values())
          == ["Gelenkspalt re. verschmälert", "Patella o.B."], d)
    T.sammeln(o, "rg", "4711234567", PAARE, heute=TAG, rechner="BEFUND-3")       # derselbe Fall noch einmal (Schließen)
    T.sammeln(o, "rg", "4711234999", PAARE[:1], heute=TAG, rechner="BEFUND-3")    # zweiter Fall
    d = json.loads(pathlib.Path(p).read_text(encoding="utf-8"))
    check("C4 je Fall einmal, zweiter Fall zählt", len(d["standard"]["Patella o.B. → Patella ohne Besonderheiten."]["faelle"]) == 2
          and len(d["standard"]["Gelenkspalt re. verschmälert → Gelenkspalt rechts verschmälert"]["faelle"]) == 1, d)
    check("C5 Ordner aus / leer / Kürzel unbekannt → nichts", T.sammeln(o, "xx", "1", PAARE, heute=TAG) is None
          and T.sammeln("aus", "rg", "1", PAARE, heute=TAG) is None and T.sammeln(o, "rg", "1", [], heute=TAG) is None)
    T.sammeln(o, "rg", "4711235000", [["Befund von Herrn Huber o.B.", "Befund ohne Besonderheiten."],
                                      ["Kontrolle 123456789", "Kontrolle"]], namen=["Huber"], heute=TAG, rechner="BEFUND-3")
    txt = pathlib.Path(p).read_text(encoding="utf-8")
    check("C6 Name/Nummer erreichen die Datei nie", "Huber" not in txt and "123456789" not in txt, txt)

# D – Format-Parität Übung ≡ EXE
import uebung_dienst as UD  # noqa: E402
with tempfile.TemporaryDirectory() as t:
    fake = types.SimpleNamespace(basis_teil_b=str(pathlib.Path(t) / "teil_b"), lock=threading.Lock())
    UD.Dienst.teil_b_sammeln(fake, "20261218", "RH7", "rg", {"standardisiert": PAARE})
    ue = json.loads(next(pathlib.Path(fake.basis_teil_b).glob("*.json")).read_text(encoding="utf-8"))
    exe = {}
    T.eintragen(exe, "20261218/RH7/rg", PAARE)
    check("D1 gleiches Format (standard: alt/neu/faelle) in Übung und EXE", ue.get("standard") == exe.get("standard"),
          (ue, exe))

# E – Abendliste aus Übung + Ordi
UE = {"standard": {"Patella o.B. → Patella ohne Besonderheiten.": {"alt": "Patella o.B.", "neu": "Patella ohne Besonderheiten.",
                                                                    "faelle": ["20261218/RH1/rg"]},
                   "Weichteile o.B. → Weichteile ohne Besonderheiten.": {"alt": "Weichteile o.B.",
                                                                          "neu": "Weichteile ohne Besonderheiten.",
                                                                          "faelle": ["20261218/RH2/rg"]}},
      "senf_falsch": {"20261218/RH3/rg#2": {"nr": 2, "untersuchung": "Knie", "befund": "Erguss"}}}
OR1 = {"quelle": "ordi", "standard": {"Patella o.B. → Patella ohne Besonderheiten.": {"alt": "Patella o.B.",
                                                                                    "neu": "Patella ohne Besonderheiten.",
                                                                                    "faelle": ["ordi/rg/aaaaaaaa"]}}}
OR2 = {"quelle": "ordi", "standard": {"Patella o.B. → Patella ohne Besonderheiten.": {"alt": "Patella o.B.",
                                                                                    "neu": "Patella ohne Besonderheiten.",
                                                                                    "faelle": ["ordi/rg/bbbbbbbb"]},
                                      "Sinus re. frei → Sinus rechts frei": {"alt": "Sinus re. frei", "neu": "Sinus rechts frei",
                                                                            "faelle": ["ordi/rg/cccccccc"]},
                                      "Kontrolle 12345678 → Kontrolle": {"alt": "Kontrolle 12345678", "neu": "Kontrolle",
                                                                        "faelle": ["ordi/rg/dddddddd"]}}}
with tempfile.TemporaryDirectory() as t:
    b = pathlib.Path(t) / "basis"
    (b / "teil_b").mkdir(parents=True)
    (b / "teil_b" / "2026-12-18.json").write_text(json.dumps(UE, ensure_ascii=False), encoding="utf-8")
    od = pathlib.Path(t) / "ordi"
    od.mkdir()
    (od / "2026-12-18_BEFUND-1.json").write_text(json.dumps(OR1, ensure_ascii=False), encoding="utf-8")
    (od / "2026-12-18_BEFUND-2.json").write_text(json.dumps(OR2, ensure_ascii=False), encoding="utf-8")
    (od / "2026-12-17_BEFUND-1.json").write_text(json.dumps(OR2, ensure_ascii=False), encoding="utf-8")   # anderer Tag
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = TL.main([str(b), "--datum", "2026-12-18", "--ordi", str(od)])
    s = out.getvalue()
    check("E1 EINE Liste: gleicher Wortlaut eine Zeile, Häufigkeit über Übung + Ordi",
          rc == 0 and s.count("„Patella o.B.“") == 1 and "1. ☐ „Patella o.B.“ → „Patella ohne Besonderheiten.“ (3×, davon Ordi 2)" in s, s)
    check("E2 nur Ordi / nur Übung gekennzeichnet", "„Sinus re. frei“ → „Sinus rechts frei“ (1×, Ordi)" in s
          and "„Weichteile o.B.“ → „Weichteile ohne Besonderheiten.“ (1×)" in s, s)
    check("E3 Restprüfung: Zeile mit Ziffernfolge fällt weg, anderer Tag nicht dabei", "12345678" not in s
          and s.count("☐") == 3, s)
    check("E4 Senf falsch der Übung bleibt dabei", "Senf als falsch markiert: 1" in s, s)
    check("E5 Datei der Liste liegt in teil_b", (b / "teil_b" / "2026-12-18_tagesliste.txt").is_file())
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        TL.main([str(b), "--datum", "2026-12-19", "--ordi", str(od), "--still"])
    check("E6 --still ohne Einträge: keine Ausgabe (Abend-Cron schweigt)", out.getvalue() == "", out.getvalue())
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        TL.main([str(b), "--datum", "2026-12-19"])
    check("E7 ohne --still wie bisher eine Zeile „keine …“", "Heute keine Vorbefund-Standardisierung." in out.getvalue())
check("E8 nur Übung wie bisher („(1×)“ ohne Ordi-Zusatz)", "(1×)" in TL.text(UE, "2026-12-18") and "Ordi" not in TL.text(UE, "2026-12-18"))

# F – EXE-Einhänger, Bau-Liste, VM-Aufruf
src = (ROOT / "source_code" / "RaKScribe.py").read_text(encoding="utf-8")
proto = src[src.index("def _nb_lauf_protokoll("):src.index("def _nb_lauf_beim_schliessen(")]
check("F1 EXE sammelt beim Lauf-Protokoll des Nur-Befund-Diktats (EOL/Stopp/Schließen)", "self._nb_tagesliste(" in proto)
fn = src[src.index("def _nb_tagesliste("):src.index("def _nb_lauf_beim_schliessen(")]
check("F2 im Hintergrund, Schalter + Maske, nie Wortlaut/Nr im Log", "threading.Thread" in fn and "_tlo.an(" in fn
      and "namen=namen" in fn and "log(f\"[TAGESLISTE] {len(paare)}" in fn and "nr}" not in fn and "paare}" not in fn)
check("F3 Bau-Liste: hidden-import tagesliste_ordi",
      "--hidden-import=tagesliste_ordi" in (ROOT / ".github/workflows/build-exe.yml").read_text(encoding="utf-8"))
regeln = json.loads((ROOT / "nur_befund_regeln.json").read_text(encoding="utf-8"))
check("F4 Schalter in nur_befund_regeln.json: rg und kp an", sorted(regeln["tagesliste_ordi"]["kuerzel"]) == ["kp", "rg"])
vm = (ROOT / "tools" / "uebung" / "vm_uebung.py").read_text(encoding="utf-8")
check("F5 VM: tagesliste_vorbefund.py im Übungspaket, Aufruf liest Übung + X:-Ordner still",
      "'tagesliste_vorbefund.py'" in vm[vm.index("PROG = "):vm.index("URL = ")] and "'--ordi', ORDI_TAGESLISTE, '--still'" in vm
      and T.ORDNER_STANDARD.replace("\\", "\\\\") in vm)
sys.path.insert(0, str(pathlib.Path.home() / ".hermes" / "scripts"))
try:
    import vm_uebung as VU  # noqa: E402
    z = VU.tagesliste_zeilen("\nKaiScribe – Tagesliste\n1. ☐ „a“ → „b“ (1×)\nPY_RC=0\n")
    check("F6 VM-Ausgabe: nur Listenzeilen, rot → None", z == ["KaiScribe – Tagesliste", "1. ☐ „a“ → „b“ (1×)"]
          and VU.tagesliste_zeilen("Traceback\nPY_RC=1") is None and VU.tagesliste_zeilen("PY_RC=0\n") == [], z)
    # F7 (n3-freigabe 18.12.): leerer Tag am Mac → stdout leer, obwohl hochladen/alskonto drucken (sonst Nachricht ohne Liste)
    import contextlib as _cl
    import io as _io
    _alt = VU.alskonto_py

    def _attrappe(t, q, skript, argumente, frist=None):
        print("hochladen lauf.ps1 rc=0 C:\\RaK\\einrichtung\\uebung\\lauf.ps1")
        print("ALSKONTO_RC=0 KONTO=rakauto")
        return True, "ALSKONTO_RC=0 KONTO=rakauto\nPY_RC=0\n"
    VU.alskonto_py = _attrappe
    try:
        _aus, _err = _io.StringIO(), _io.StringIO()
        with _cl.redirect_stdout(_aus), _cl.redirect_stderr(_err):
            _ok = VU.tagesliste(None, None, ["2026-12-18"])
    finally:
        VU.alskonto_py = _alt
    check("F7 leerer Tag: stdout leer (Hilfszeilen nur auf stderr) → keine Nachricht an Georg",
          _ok and _aus.getvalue() == "" and "hochladen" in _err.getvalue(), repr(_aus.getvalue()))
except ImportError as e:          # abholer_vm (ris-mods) fehlt in der CI – Quelltext-Prüfung F5 genügt dort
    print(f"ℹ️  F6 übersprungen ({e})")

print(f"\nFEHLER: {fails}")
sys.exit(1 if fails else 0)
