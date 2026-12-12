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
# ── neue Spalten (Ähnliche Vorlage …) + Wortdiff + Übernahme der Einträge
import bauen as B  # noqa: E402
bl2 = {"Untersuchungen": [["Kürzel", "CAS-Text", "Vorlage(n)", "Normaltext (voll)", "Ähnliche Vorlage (Titel + Ähnlichkeit)",
                           "Ähnlicher Normaltext (voll)", "Status", K, F],
                          ["lws", "LWS", "Röntgen der LWS (%s)" % key, "alt", "Andere Vorlage (x) – 96 % ähnlich\nweitere: …", "anders",
                           "⚠ doppelt/ähnlich", "ändern", "Neuer Text."]]}
p2 = R.plan_aus_zeilen(bl2, T)
check("Rücklauf mit neuen Spalten", len(p2["aenderungen"]) == 1 and p2["aenderungen"][0]["normaltext"] == "Neuer Text."
      and p2["aenderungen"][0]["hinweis_aehnlich"].startswith("Andere Vorlage"), str(p2))
ra, rb, ident = B.wortdiff("Die Leber ist normal groß.", "Die Leber ist normal klein.")
check("Wortdiff markiert nur abweichendes Wort", not ident and ra == [(21, 26)] and rb == [(21, 27)], str((ra, rb)))
check("Wortdiff identisch", B.wortdiff("a  b\nc", "a b c")[2])
check("UTF-16-Versatz (Emoji)", B.u16("⚠😀x", 2) == 3)
rows = [["Kürzel", "Status", K, F], ["lws", "x", "", ""], ["bws", "x", "", ""]]
ok, rest = B.georg_uebernehmen(rows, {"lws": {K: "ändern", F: "Text"}, "weg": {K: "neu"}})
check("Georgs Einträge je Schlüssel übernommen, Rest bleibt erhalten",
      ok == 2 and rows[1][2] == "ändern" and rows[1][3] == "Text" and rest == {"weg": {K: "neu"}}, str((ok, rows, rest)))
nr, reihe = B.vorlagen_gruppen({"vorlagen": [
    {"key": "a", "aehnlich": [("c", .95)], "haeufig": 1}, {"key": "b", "aehnlich": [], "haeufig": 9},
    {"key": "c", "aehnlich": [("a", .95)], "haeufig": 5}]})
check("ähnliche Vorlagen stehen als Gruppe zusammen, Gruppen zuerst",
      nr == {"c": 1, "a": 1} and [v["key"] for v in reihe] == ["c", "a", "b"], str((nr, reihe)))
print("FEHLER" if fails else "ALLE GRÜN")
sys.exit(1 if fails else 0)
