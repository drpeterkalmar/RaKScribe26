r"""vm_sammeln.py (kaiscribe-fehlhoer-lernen-n1) – läuft auf der Automaten-VM als rakauto, NUR LESEN.

Quelle: lernen.db der KaiScribe-Lernschleife (C:\RaK\kaiscribe_lernen\daten, ris-mods kaiscribe_lernen, täglich 21:30):
je KaiScribe-Diktat stt = Chirp-Rohtext aus der Lauf-Datei (X:\KaiScribe\Daten\laeufe, vor der Fehlhör-Liste) und final =
vidierter/gedruckter Brief aus CAS (nur SELECT). Testpatient-Fälle sind dort schon „test“ und zählen nicht.
Dazu: die aktuelle Fehlhör-Liste (hochgeladen, misheard.py wie in der EXE) und der CAS-Namens-Zwischenspeicher
(%LOCALAPPDATA%\chirp_fw\namen_cache.json, chirp-fachwortliste-n1) als Namensfilter.

Ausgabe zwischen FH_JSON_BEGIN/FH_JSON_END: nur Wortpaare (namensgefiltert), Zähler, maskierte Kurz-Kontexte (Namen,
Ziffern, Daten → Platzhalter) – keine Diktatnummer, kein Datum eines Falls, kein Befundtext. Audio wird nie gelesen.

  py -3.12 vm_sammeln.py [--seit JJJJMMTT] [--liste misheard_words.json]
"""
import json
import os
import re
import sqlite3
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
for _p in (r"C:\RaK\kaiscribe_lernen\prog\bruecke", r"C:\RaK\kaiscribe_lernen\prog"):
    if os.path.isdir(_p):
        sys.path.insert(0, _p)
import kern  # noqa: E402
import misheard  # noqa: E402
import person_lernen  # noqa: E402

DB = r"C:\RaK\kaiscribe_lernen\daten\lernen.db"
NAMEN = os.path.expandvars(r"%LOCALAPPDATA%\chirp_fw\namen_cache.json")
DE50K = [r"C:\RaK\chirp_fw\prog\de_50k.txt", os.path.join(HIER, "de_50k.txt")]
LOG = r"X:\KaiScribe\Programm\rakscribe.log"
UEBUNG = r"C:\RaK\kaiscribe_uebung"
A = sys.argv[1:]
SEIT = A[A.index("--seit") + 1] if "--seit" in A else "20261110"
LISTE = A[A.index("--liste") + 1] if "--liste" in A else os.path.join(HIER, "misheard_words.json")


def ausgabe(d):
    t = json.dumps({k: v for k, v in d.items() if k != "version"}, ensure_ascii=False)   # „1.0.0“ ist kein Datum
    funde = re.findall(r"\d{5,}", t) + re.findall(r"\b\d{1,2}\.\d{1,2}\.(?:\d{2,4})?", t)
    if funde:   # letzte Sicherung: nie Nummern/Daten hinaus (nur die betroffenen Schlüssel werden genannt)
        wo = sorted(k for k, v in d.items() if k != "version" and re.search(r"\d{5,}|\b\d{1,2}\.\d{1,2}\.", json.dumps(v, ensure_ascii=False)))
        d = {k: d[k] for k in ("version", "paare", "fehler") if k in d}
        d["fund_in"] = wo
        d["fehler"] = (d.get("fehler") or "") + f" Ausgabe gesperrt ({len(funde)} Ziffern-/Datumsfunde)"
        t = json.dumps(d, ensure_ascii=False)
    print("FH_JSON_BEGIN")
    print(t)
    print("FH_JSON_END")


def namen_laden():
    try:
        c = json.load(open(NAMEN, encoding="utf-8"))
        return set(c["namen"]), int(c.get("n_werte") or 0)
    except Exception:
        return None, 0


def woerterbuch():
    for p in DE50K:
        if os.path.exists(p):
            return {z.split()[0].lower() for z in open(p, encoding="utf-8") if z.split()}
    return set()


def hint_exe():
    """Kennt die EXE an den PCs mode 'hint'? (Logzeile „… auto-Regeln, N hint-Regeln aus …“ seit dem letzten Start)"""
    try:
        with open(LOG, "rb") as f:
            f.seek(max(0, os.path.getsize(LOG) - 3_000_000))
            t = f.read().decode("utf-8", "replace")
        return "hint-Regeln aus" in t
    except OSError:
        return None


def main():
    d = {"version": kern.VERSION, "seit": SEIT[:4] + "-" + SEIT[4:6] + "-" + SEIT[6:]}
    liste = json.load(open(LISTE, encoding="utf-8"))
    d["liste"] = liste.get("version")
    comp = misheard.compile_rules(liste)
    namen, n_werte = namen_laden()
    d["namen_tsd"] = n_werte // 1000
    if not namen or n_werte < 10000:
        d["fehler"] = "CAS-Namensliste fehlt – im Zweifel nichts"
        return ausgabe(d)
    wb = woerterbuch()
    kuratiert = set()
    for r in liste.get("rules", []):
        for w in kern.woerter(r.get("mean", "")):
            kuratiert.add(w.lower())
    d["woerterbuch_tsd"] = len(wb) // 1000
    seit = time.mktime(time.strptime(SEIT, "%Y%m%d"))
    db = sqlite3.connect("file:" + DB + "?mode=ro", uri=True)
    paare, rpaare = [], []
    for nr, ben, kc, ez, stt, fin in db.execute(
            "SELECT nr, benutzer, kuerzel_cas, erst_zeit, stt, final FROM faelle WHERE status='final' AND stt IS NOT NULL "
            "AND stt<>'' AND final IS NOT NULL AND final<>'' AND erst_zeit >= ?", (seit,)):
        kz = (ben or kc or "?").strip().lower()
        paare.append({"nr": nr, "kuerzel": kz, "stt": misheard.person_anwenden(misheard.apply(stt, comp), kz, liste),
                      "final": fin})
        rpaare.append({"nr": nr, "erst_datum": time.strftime("%Y-%m-%d", time.localtime(ez)), "stt_roh": stt,
                       "final": fin, "kuerzel": kz})
    d["paare"] = len(paare)
    d["paare_kuerzel"] = {k: sum(1 for p in paare if p["kuerzel"] == k) for k in sorted({p["kuerzel"] for p in paare})}
    if paare:
        d["von"] = min(r["erst_datum"] for r in rpaare)
        d["bis"] = max(r["erst_datum"] for r in rpaare)

    def ist_name(w):
        w = w.lower()
        teile = [t for t in w.split("-") if len(t) >= 3]
        return any(t in namen and t not in wb and t not in kuratiert for t in teile)

    try:
        import ki_maske
    except Exception:
        ki_maske = None

    def maske(text):
        t = " ".join("⟦P⟧" if ist_name(w) else w for w in text.split())
        t = re.sub(r"\d", "#", t)
        if ki_maske is not None:
            try:
                t = ki_maske.Maske().maskieren(t)
            except Exception:
                return ""
        return t

    if "--erkunden" in A:   # Schwellen-Prüfung: alle Ersetzungen ab 1 Diktat, ohne Kontext (nur Wortpaare)
        kern.MIN_AEHNLICH = float(A[A.index("--erkunden") + 1])
        roh = kern.kandidaten(paare, min_diktate=1)
        for k in roh:
            k["kontexte"] = []
            k["aehnlich"] = round(kern.aehnlich(k["hear"].replace(" ", ""), k["mean"].replace(" ", "")), 2)
    else:
        roh = kern.kandidaten(paare, maske=maske,
                              min_diktate=int(A[A.index("--min") + 1]) if "--min" in A else kern.MIN_DIKTATE)
    n_name = 0

    def ohne_namen(roh):
        nonlocal n_name
        kand = []
        for k in roh:
            if any(ist_name(w) for w in kern.woerter(k["hear"] + " " + k["mean"])):
                n_name += 1
                continue
            k["kontexte"] = [c for c in k["kontexte"] if c.get("gehoert") and c.get("endtext")]
            kand.append(k)
        return kand
    d["kandidaten"] = ohne_namen(roh)
    # Rückfall gelernter Regeln (Regel 5): Schlüssel = gehört + Ziel (Index kann sich zwischen den Läufen verschieben)
    def anwenden(text, regeln):
        return misheard.apply(text, misheard.compile_rules({"rules": regeln}))
    rf = kern.rueckfall(rpaare, liste, anwenden)
    d["rueckfall"] = [dict(z, hear=liste["rules"][i]["hear"], mean=liste["rules"][i]["mean"]) for i, z in rf.items()]
    # kaiscribe-hoerfehler-rg-n1: persönliche Hörfehler (Wortlautliste, Übung, Ordi) – nur Kürzel im Zweig "person"
    d["person"] = {}
    ziffern = re.compile(r"\d{5,}|\b\d{1,2}\.\d{1,2}\.")
    for kz in [k for k, v in (liste.get("person") or {}).items() if isinstance(v, dict)]:
        try:
            ph = misheard_person(kz, liste, comp, wb, [p for p in paare if p["kuerzel"] == kz], maske)
            regeln = liste["person"][kz].get("rules") or []
            rp = kern.rueckfall([dict(p, stt_roh=misheard.apply(p["stt_roh"], comp)) for p in rpaare if p["kuerzel"] == kz],
                                {"rules": regeln}, anwenden)
            d["person"][kz] = {"kandidaten": [k for k in ohne_namen(ph) if not ziffern.search(json.dumps(k, ensure_ascii=False))],
                               "rueckfall": [dict(z, hear=regeln[i]["hear"], mean=regeln[i]["mean"]) for i, z in rp.items()]}
        except Exception as e:   # noqa: BLE001 – die gemeinsame Liste lernt trotzdem weiter
            d["person"][kz] = {"kandidaten": [], "rueckfall": [], "fehler": f"{type(e).__name__}: {str(e)[:120]}"}
    d["verworfen_name"] = n_name
    d["hint_exe"] = hint_exe()
    ausgabe(d)


def misheard_person(kz, liste, comp, wb, ordi, maske):
    sys.path.insert(0, os.path.join(UEBUNG, "prog"))
    import wortlaut_hoeren as wh   # Wortschatz der Vorlagen/Satz-Bibliothek
    lex = wh.lexikon(os.path.join(UEBUNG, "prog", "ks"))
    if len(lex) < 2000 or len(wb) < 10000:
        raise RuntimeError("Wortschatz fehlt")
    return person_lernen.sammeln(kz, ordi, UEBUNG, lambda t: misheard.person_anwenden(misheard.apply(t, comp), kz, liste),
                                 lambda w: w.lower() in wb or wh.bekannt(w, lex), maske)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:   # noqa: BLE001
        ausgabe({"version": kern.VERSION, "fehler": f"{type(e).__name__}: {str(e)[:200]}"})
