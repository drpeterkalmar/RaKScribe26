r"""vm_verteilen.py (kaiscribe-fehlhoer-lernen-n1) – Automaten-VM, rakauto mit X: (x_lauf_huelle): die Fehlhör-Liste
neben KaiScribe.exe legen. Die EXE lädt beim Start die Liste mit der höchsten „version“ (neben der EXE vor dem Bundle,
source_code/misheard.load) – ohne Datei auf X: gilt die gebündelte.

  py -3.12 vm_verteilen.py verteilen <quelle.json>   prüfen, alte Datei sichern (.vor-<version>), atomar ersetzen, zurücklesen
  py -3.12 vm_verteilen.py uebung <quelle.json>      dieselbe Liste in alle Fassungen der Übung (wird dort bei Änderung neu gelesen)
  py -3.12 vm_verteilen.py zurueck                   letzte Sicherung zurück (keine → Datei weg = gebündelte Liste)
  py -3.12 vm_verteilen.py stand                     Version auf X: + ob die EXE mode 'hint' kennt
Ausgabe: FH_JSON_BEGIN/END, nur Versionen/Zähler.
"""
import glob
import json
import os
import sys

ZIEL = r"X:\KaiScribe\Programm\misheard_words.json"
UEBUNG = r"C:\RaK\kaiscribe_uebung"
LOG = r"X:\KaiScribe\Programm\rakscribe.log"


def aus(d):
    print("FH_JSON_BEGIN")
    print(json.dumps(d, ensure_ascii=False))
    print("FH_JSON_END")


def lesen(p):
    with open(p, encoding="utf-8") as f:
        d = json.load(f)
    if not isinstance(d.get("rules"), list) or not d.get("version"):
        raise ValueError("keine Fehlhör-Liste")
    for r in d["rules"]:
        if not r.get("hear") or "mean" not in r or r.get("mode") not in ("auto", "llm", "hint"):
            raise ValueError("Regel unvollständig")
    for p in (d.get("person") or {}).values():     # kaiscribe-hoerfehler-rg-n1: persönliche Hörfehler
        for r in (p.get("rules") or []) if isinstance(p, dict) else []:
            if not r.get("hear") or "mean" not in r or r.get("mode") not in ("auto", "hint"):
                raise ValueError("persönliche Regel unvollständig")
    return d


def zaehlen(d):
    return {m: sum(1 for r in d["rules"] if r.get("mode") == m) for m in ("auto", "llm", "hint")}


def hint_exe():
    try:
        with open(LOG, "rb") as f:
            f.seek(max(0, os.path.getsize(LOG) - 3_000_000))
            return "hint-Regeln aus" in f.read().decode("utf-8", "replace")
    except OSError:
        return None


def stand():
    d = {"x_da": os.path.exists(ZIEL), "hint_exe": hint_exe(),
         "sicherungen": len(glob.glob(ZIEL + ".vor-*"))}
    if d["x_da"]:
        x = lesen(ZIEL)
        d.update(x_version=x["version"], x_regeln=zaehlen(x))
    return d


def verteilen(quelle):
    neu = lesen(quelle)
    if not os.path.isdir(os.path.dirname(ZIEL)):
        return {"fehler": "X:\\KaiScribe\\Programm fehlt"}
    alt_v = None
    if os.path.exists(ZIEL):
        try:
            alt = lesen(ZIEL)
            alt_v = alt["version"]
        except Exception:   # noqa: BLE001
            alt = None
        if alt is not None and json.dumps(alt, sort_keys=True) == json.dumps(neu, sort_keys=True):
            return dict(stand(), ergebnis="unveraendert")
        sich = ZIEL + ".vor-" + (alt_v or "kaputt")
        if not os.path.exists(sich):
            with open(ZIEL, "rb") as f, open(sich, "wb") as g:
                g.write(f.read())
    else:
        # Erstverteilung: Merker, dass vorher keine Datei da war (Rückweg = löschen)
        open(ZIEL + ".vor-keine", "w").close()
    tmp = ZIEL + ".neu"
    with open(quelle, "rb") as f, open(tmp, "wb") as g:
        g.write(f.read())
    lesen(tmp)
    os.replace(tmp, ZIEL)
    zurueck = lesen(ZIEL)
    if zurueck["version"] != neu["version"]:
        return {"fehler": "Zurücklesen ergab andere Version"}
    return dict(stand(), ergebnis="verteilt", vorher=alt_v)


def uebung(quelle):
    """In jede Fassung der Übung (prog\\ks und versionen\\<tag>\\_ks – „Heute live“ rechnet mit der eigenen Kopie). Nur
    vorwärts (höhere version) und nur, wo die Fassung den Zweig person schon kennt; ältere bleiben, wie sie waren."""
    neu, aus_ = lesen(quelle), {}
    ziele = [os.path.join(UEBUNG, "prog", "ks")] + sorted(glob.glob(os.path.join(UEBUNG, "versionen", "*", "_ks")))
    for o in ziele:
        p = os.path.join(o, "misheard_words.json")
        if not os.path.exists(p):
            continue
        name = os.path.relpath(o, UEBUNG).replace(os.sep, "/")
        try:
            alt = lesen(p)
            if "person" not in alt or str(alt["version"]) >= str(neu["version"]):
                continue
            with open(quelle, "rb") as f, open(p + ".neu", "wb") as g:
                g.write(f.read())
            os.replace(p + ".neu", p)
            aus_[name] = [alt["version"], lesen(p)["version"]]
        except (OSError, ValueError) as e:             # eine Fassung darf die anderen nicht aufhalten
            aus_[name] = "Fehler " + type(e).__name__
    return {"ergebnis": "verteilt" if aus_ else "unveraendert", "fassungen": aus_}


def zurueck_():
    sich = sorted(glob.glob(ZIEL + ".vor-*"), key=os.path.getmtime)
    if not sich:
        if os.path.exists(ZIEL):
            os.remove(ZIEL)
        return dict(stand(), ergebnis="entfernt (gebündelte Liste gilt)")
    letzte = sich[-1]
    if letzte.endswith(".vor-keine"):
        if os.path.exists(ZIEL):
            os.remove(ZIEL)
        os.remove(letzte)
        return dict(stand(), ergebnis="entfernt (vorher keine Datei, gebündelte Liste gilt)")
    with open(letzte, "rb") as f, open(ZIEL + ".neu", "wb") as g:
        g.write(f.read())
    lesen(ZIEL + ".neu")
    os.replace(ZIEL + ".neu", ZIEL)
    os.remove(letzte)
    return dict(stand(), ergebnis="zurück auf " + letzte.rsplit(".vor-", 1)[1])


def main():
    a = sys.argv[1:]
    try:
        if a and a[0] == "verteilen":
            aus(verteilen(a[1]))
        elif a and a[0] == "uebung":
            aus(uebung(a[1]))
        elif a and a[0] == "zurueck":
            aus(zurueck_())
        else:
            aus(stand())
    except Exception as e:   # noqa: BLE001
        aus({"fehler": f"{type(e).__name__}: {str(e)[:200]}"})


if __name__ == "__main__":
    main()
