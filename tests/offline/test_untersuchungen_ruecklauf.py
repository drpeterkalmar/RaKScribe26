"""Rücklauf der Übersichtsliste (untersuchungen-vorlagen-regeln-liste-n2): Trockentest an 2 Beispielzeilen + 1 Regel.
Aufruf: python3 tests/offline/test_untersuchungen_ruecklauf.py"""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "untersuchungen_liste"))
import ruecklauf as R  # noqa: E402

T = json.loads((ROOT / "templates.json").read_text(encoding="utf-8"))
fails = 0


def check(n, ok, d=""):
    global fails
    print(("✅" if ok else "❌"), n, "" if ok else d)
    fails += 0 if ok else 1


K = "Georg: ok / ändern / neu"
F = "Georg: Korrektur (Freitext)"
key = "lendenwirbelsäule_in_2_ebenen"
blaetter = {
    "Untersuchungen": [
        ["Kürzel", "CAS-Text", "Vorlage(n)", K, F],
        ["lws", "LWS", "Röntgen der LWS (%s)" % key, "ändern",
         "Titel: LWS in 2 Ebenen\nNeuer Normaltext Zeile 1.\n\nZeile 2.\nErgebnis: Regelrechte LWS."],
        ["xyz", "Sono Beispiel", "(keine)", "neu", "Titel: Sonographie Beispiel\nBeispielnormaltext."],
        ["bws", "BWS", "Röntgen der BWS (brustwirbelsäule_in_2_ebenen)", "ok", ""],
        ["hws", "HWS", "(halswirbelsäule_in_2_ebenen)", "ändern", ""],
    ],
    "Regeln": [["Regel-ID", "Wortlaut / Titel", K, F], ["rh-1", "alt", "ändern", "neu formuliert"]],
}
p = R.plan_aus_zeilen(blaetter, T)
arten = [x["art"] for x in p["aenderungen"]]
check("3 Änderungen (ändern, neu, Regel)", arten == ["vorlage_aendern", "vorlage_neu", "regel_aendern"], str(arten))
check("ok und leere Korrektur übersprungen", len(p["ignoriert"]) == 1 and p["ignoriert"][0]["kuerzel"] == "hws", str(p["ignoriert"]))
a = p["aenderungen"][0]
check("Titel/Normaltext/Ergebnis zerlegt",
      a["titel"] == "LWS in 2 Ebenen" and a["normaltext"].endswith("Zeile 2.") and a["ergebnis"] == "Regelrechte LWS.", str(a))
check("neue Vorlage mit freiem Schlüssel + Zuordnung",
      p["aenderungen"][1]["vorlage"] == "sonographie_beispiel" and p["aenderungen"][1]["zuordnung"]["kuerzel"] == "xyz")
check("Soll-Fall-Gerüst je Änderung", all("soll_fall_geruest" in x for x in p["aenderungen"]))
neu, fehler = R.anwenden_kopie(p, T)
check("Kopie angewandt, Prüfung grün",
      not fehler and neu[key]["body"].startswith("Neuer Normaltext") and neu["sonographie_beispiel"]["body"] == "Beispielnormaltext.",
      str(fehler))
check("Original-templates unverändert", T[key]["body"] != neu[key]["body"] and "sonographie_beispiel" not in T)
check("andere Vorlagen unverändert", all(neu[k] == T[k] for k in T if k != key))
print("FEHLER" if fails else "ALLE GRÜN")
sys.exit(1 if fails else 0)
