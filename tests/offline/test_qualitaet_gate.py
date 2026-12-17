"""Qualitäts-Regressionsgate (kaiscribe-diagnose-beschreibung-n2, Stufe 2b, Georg 16.12.2026 „Nicht schlechter“).
A  feste Prüfungen erkennen die typischen Rückschritte (Steuerwort, verlorener Text, „unauffällig“ trotz Pathologie,
   Nummerierung, Weichteil-Satz nicht am Ende, doppelte Sätze, „Im Übrigen“ am Anfang, Platzhalter)
B  das Gate selbst (ohne Gutachter) ist mit dem aktuellen Code grün: jeder Referenzfall mindestens gleich gut.
Aufruf: python3 tests/offline/test_qualitaet_gate.py"""
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "uebung"))
import qualitaet_gate as Q  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅ " if ok else "❌ ") + name + ("" if ok else f"  → {str(detail)[:600]}"))
    fails += 0 if ok else 1


def rel(s):
    return "fibrom" in s.lower() or "erguss" in s.lower()


GUT = ("## Kniegelenk rechts in 2 Ebenen\n\n## Befund\nNormale Form. Kleiner Gelenkerguss. Ansonsten unauffällige Weichteile."
       "\n\n## Ergebnis\nKleiner Gelenkerguss.")
p = Q.pruefungen(GUT, ["Kleiner Gelenkerguss."], rel)
check("A1 guter Befund besteht alle Prüfungen", all(p.values()), p)
p = Q.pruefungen(GUT.replace("Normale Form.", "Normale Form neue Zeile."), [], rel)
check("A2 Steuerwort „neue Zeile“ erkannt", not p["kein_steuerwort"])
p = Q.pruefungen(GUT.replace("Ergebnis\nKleiner Gelenkerguss.", "Ergebnis\nRegelrechte Darstellung des Kniegelenkes."),
                 ["Kleiner Gelenkerguss."], rel)
check("A3 „Regelrechte Darstellung“ trotz Pathologie erkannt", not p["ergebnis_nicht_unauffaellig_bei_pathologie"])
p = Q.pruefungen(GUT, ["Arthrose im DIP-Gelenk des 3. Fingers."], rel)
check("A4 verlorener Diktattext erkannt", not p["diktat_erhalten"])
p = Q.pruefungen(GUT.replace("Ansonsten unauffällige Weichteile.", "Unauffällige Weichteile. Os trigonum."), [], rel)
check("A5 Satz nach dem Weichteil-Satz erkannt", not p["weichteil_satz_am_ende"])
p = Q.pruefungen(GUT.replace("Ergebnis\nKleiner Gelenkerguss.", "Ergebnis\nKleiner Gelenkerguss.\nChondrokalzinose."), [], rel)
check("A6 fehlende Nummerierung ab 2 Punkten erkannt", not p["ergebnis_nummeriert"])
p = Q.pruefungen(GUT.replace("## Befund\nNormale Form.", "## Befund\nIm Übrigen normale Form."), [], rel)
check("A7 „Im Übrigen“ am Befundanfang erkannt", not p["befund_nie_im_uebrigen_am_anfang"])
p = Q.pruefungen(GUT.replace("Normale Form.", "Normale Form. Normale Form."), [], rel)
check("A8 doppelter Satz erkannt", not p["keine_doppelten_saetze"])
check("A9 Platzhalter erkannt", not Q.pruefungen(GUT + " [Wert_LWS]", [], rel)["kein_platzhalter"])

# C Gutachter-Bestätigung (n2-übung 17.12.2026): 2. Lauf mit vertauschten Fassungen; „schlechter“ in beiden Reihenfolgen =
#   Widerspruch → uneinig (nicht rot); echtes „schlechter“ (vertauscht „besser“) bleibt rot; nicht erreichbar → lieber rot
def attrappe(antworten):
    it = iter(antworten)
    return lambda a, b, d: {"urteil": next(it), "warum": "x"}


check("C1 Gutachter schlechter in beiden Reihenfolgen → uneinig",
      Q.urteil("A", "B", [], attrappe(["schlechter", "schlechter"]))["urteil"] == "uneinig")
check("C2 Gutachter schlechter, vertauscht besser → schlechter (rot)",
      Q.urteil("A", "B", [], attrappe(["schlechter", "besser"]))["urteil"] == "schlechter")
check("C3 Gutachter schlechter, vertauscht gleich → schlechter (rot)",
      Q.urteil("A", "B", [], attrappe(["schlechter", "gleich"]))["urteil"] == "schlechter")
check("C4 Gutachter gleich → nur ein Lauf", Q.urteil("A", "B", [], attrappe(["gleich"]))["urteil"] == "gleich")


def _faellt(a, b, d):
    if a == "neu":
        raise OSError("weg")
    return {"urteil": "schlechter", "warum": "x"}


check("C5 2. Lauf nicht erreichbar → 1. Urteil (rot)", Q.urteil("alt", "neu", [], _faellt)["urteil"] == "schlechter")

r = subprocess.run([sys.executable, str(ROOT / "tools" / "uebung" / "qualitaet_gate.py")], cwd=ROOT, capture_output=True,
                   text=True, timeout=900)
check("B Qualitäts-Gate grün (jeder Referenzfall mindestens gleich gut)", r.returncode == 0,
      "\n".join(z for z in r.stdout.splitlines() if z.startswith("❌")) or r.stderr[-600:])
print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "")
print(f"FEHLER: {fails}")
sys.exit(1 if fails else 0)
