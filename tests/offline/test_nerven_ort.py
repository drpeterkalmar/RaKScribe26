"""Gate kaiscribe-nerven-diagnose-n3 (Georg Riegler 31.12.2026: „Du mischt alles durcheinander“): in jeder Nervenvorlage steht der Befund im
Absatz seiner anatomischen Stelle. Je Station der Nervenkarte mindestens ein erfundener Fall; geprüft wird der ganze Weg der Übung: richtiger
Absatz, kein Widerspruch daneben, alle anderen Absätze Zeichen für Zeichen unverändert, Befund im Ergebnis, nichts verloren. Kein Modell.
Aufruf: python3 tests/offline/test_nerven_ort.py"""
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/uebung"))
import befund_kette as BK  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else str(detail)[:1800])
    fails += (not ok)


F = BK.fassung(str(ROOT / "source_code"))
LEER = {"arzt": "rg", "texte": [], "regeln": [], "hoerfehler": []}


def roh(t, vorlage, seite="rechts", q=LEER, k="rg", uebung="rg"):
    return F.nur_befund([{"art": "diktat", "text": t}], [{"kurz": "x", "text": vorlage.replace("_", " "), "appc": "", "modalitaet": "Sono", "seite": seite, "vorlage": vorlage,
                                                          "ohne_vorlage": False, "bekannt": True}], None, kuerzel=k, texte=q, uebung=uebung)


roh("N. medianus rechts.", "sonografie_nerv_medianus")
nb = F.module["nur_befund"]
ns = nb.ns
roh("N. radialis rechts. Verdickung des Nervs am Oberarm.", "sonografie_nerv_radialis")
no, nk = F.module.get("nerven_ort"), F.module.get("nerven_karte")
check("Module geladen (nichts still abgeschaltet)", no is not None and nk is not None and nb.stz is not None and nb.skor is not None)
V = {n[0]: n[2] for n in ns.NERVEN}
NAME = {n[0]: n[1] for n in ns.NERVEN}

# (Nerv, Station der Karte, Diktat, Wort im Befund, Normalsatz, der weichen muss)
FAELLE = [
    ("medianus", 1, "Deutliche Verdickung des Nervs am Oberarm.", "Verdickung", "Am gesamten Oberarm regelrechtes"),
    ("medianus", 1, "Kompression des Nervs am Musculus pronator teres.", "Kompression", "ohne Nachweis einer Kompression oder Verlagerung"),
    ("medianus", 2, "Narbige Einengung des Nervs am mittleren Unterarm.", "Einengung", "Am gesamten Unterarm ebenso"),
    ("medianus", 3, "Tendovaginitis der Flexorensehnen im Karpalkanal.", "Tendovaginitis der", "Kein Nachweis einer Tendovaginitis"),
    ("medianus", 4, "Geringe Atrophie der Thenarmuskulatur.", "Atrophie der Thenar", "Die Thenarmuskulatur sowie"),
    ("ulnaris", 1, "Deutliche Verdickung des Nervs am Oberarm.", "Verdickung", "Am gesamten Oberarm regelrechtes"),
    ("ulnaris", 2, "Neurom des Ramus dorsalis.", "Neurom", "Der Ramus dorsalis entspringt"),
    ("ulnaris", 3, "Kompression des Nervs in der Loge de Guyon durch ein Ganglion.", "Ganglion", "In der Loge de Guyon unauffällige"),
    ("ulnaris", 4, "Geringe Atrophie des Musculus adductor pollicis.", "Atrophie des", "sowie der M. adductor pollicis"),
    ("radialis", 1, "Geringe Verdickung des Nervs am Oberarm.", "Verdickung", "ohne Nachweis einer faszikulären"),
    ("radialis", 2, "Kleines Neurom an der Aufteilung in den Ramus profundus und superficialis.", "Neurom", "Regelrechte Aufteilung"),
    ("radialis", 3, "Deutliche Kompression an der Frohse-Arkade mit einer Querschnittsfläche von 9 mm².", "Kompression", "Kein Nachweis einer höhergradigen Auftreibung"),
    ("radialis", 4, "Mäßige Verdickung des Ramus superficialis am distalen Unterarm.", "Verdickung", "über seinen gesamten Verlauf keine"),
    ("radialis", 5, "Geringgradige Atrophie des Musculus brachioradialis.", "Atrophie des", "M. supinator, M. brachioradialis"),
    ("ischiadicus", 1, "Kompression des Nervs durch den Musculus piriformis.", "Kompression", "ein seitensymmetrisches Kaliber"),
    ("ischiadicus", 2, "Deutliche Verdickung des Nervs am mittleren Oberschenkel mit verwaschener Faszikelstruktur.", "Verdickung", "Am gesamten Oberschenkel"),
    ("ischiadicus", 3, "Geringe Atrophie der Hamstringmuskulatur.", "Geringe Atrophie", "Hamstring-Muskulatur seitensymm"),
    ("peroneus", 1, "Verdickung des Nervs am Fibulaköpfchen mit einer Querschnittsfläche von 18 mm².", "Verdickung des N", "ohne Nachweis einer faszikulären oder nervalen Auftreibung."),
    ("peroneus", 2, "Neurom des Ramus superficialis am Durchtritt durch die Faszie.", "Neurom", "Der Durchtritt durch die tiefe Faszie"),
    ("peroneus", 3, "Kompression des Ramus profundus am Sprunggelenk durch ein Ganglion.", "Ganglion", "Kein Nachweis einer sekundären Affektion"),
    ("peroneus", 4, "Deutliche Atrophie des Musculus tibialis anterior.", "Atrophie des", "Unterschenkelmuskulatur seitensymmetrisch"),
    ("tibialis", 1, "Verdickung des Nervs in der Kniekehle.", "Verdickung", "zeigt einen unauffälligen Verlauf"),
    ("tibialis", 2, "Kompression des Nervs am Unterschenkel durch die Soleusarkade.", "Kompression", "Kein Nachweis eines Nerven-Muskel"),
    ("tibialis", 3, "Einengung des Nervs im posterioren Tarsaltunnel durch eine Tendovaginitis der Flexorensehnen.", "Einengung", "Kein Nachweis einer Tendovaginitis an den Sehnen"),
    ("tibialis", 4, "Schnappen des Nervs am Sustentaculum tali bei Extension.", "Schnappen des N", "Im Flexions- und Extensionsversuch"),
    ("tibialis", 5, "Morton-Neurom im dritten Interdigitalraum.", "dritten", "Kein Nachweis eines Morton"),
    ("tibialis", 6, "Geringe Verfettung der kleinen Fußmuskeln.", "Verfettung", "sowie die kleinen Fußmuskeln"),
    ("femoralis", 1, "Verdickung des Nervs auf Höhe des Leistenbandes.", "Verdickung", "femoralis seitensymmetrisch"),
    ("femoralis", 2, "Kontinuitätsunterbrechung des Nervs infraligamentär.", "unterbrechung", "in der Kontinuität erhalten"),
    ("femoralis", 3, "Mäßige Atrophie des Musculus quadriceps femoris.", "Mäßige Atrophie", "Oberschenkelmuskulatur seitensymmetrisch"),
    ("cfl", 1, "Deutliche Einengung des Nervs an der Spina iliaca anterior superior.", "Einengung", "ein seitensymmetrisches Kaliber"),
    ("plexus_brachialis", 1, "Verdickung der Nervenwurzel C6 supraklavikulär.", "Verdickung der", "Kein Nachweis einer nervalen Verdickung"),
    ("plexus_brachialis", 2, "Narbige Ummantelung der Faszikel infraklavikulär.", "Ummantelung", "Kein Nachweis einer suspekten perineuralen"),
    ("plexus_brachialis", 3, "Kleines Neurom der Nervi supraclaviculares.", "Kleines Neurom", "Kein Nachweis eines Neuroms"),
    ("plexus_cervicalis", 1, "Narbe am Punctum nervosum.", "Narbe", "Am Punctum nervosum"),
    ("plexus_cervicalis", 2, "Facettengelenkarthrose C3/C4 mit Osteophyten.", "Facettengelenkarthrose", "Kein Nachweis höhergradiger"),
    ("plexus_cervicalis", 3, "Verdickung des Nervus auricularis magnus.", "Verdickung des", "über den gesamten verfolgbaren"),
    ("plexus_cervicalis", 4, "Neurom der Nervi supraclaviculares.", "Neurom der", "über den gesamten verfolgbaren"),
    ("plexus_cervicalis", 5, "Der Nervus phrenicus deutlich verdickt.", "deutlich verdickt", "ebenso ohne Nachweis"),
    ("plexus_cervicalis", 6, "Positives Hoffmann-Tinel-Zeichen.", "Positives", "Entlang der gesamten"),
    ("pudendus", 1, "Verdickung des Nervs im Alcock-Kanal.", "Verdickung des N", "kein Nachweis einer nervalen Verdickung"),
    ("iliohypogastricus", 1, "Narbe in der Leiste.", "Narbe in", "Kein Nachweis einer Narbenbildung"),
    ("iliohypogastricus", 2, "Verdickung des Nervs an der seitlichen Bauchmuskulatur.", "Verdickung", "Entlang des Nervus iliohypogastricus und"),
]


def absaetze(r):
    b, _x, e = r["text"].partition("## Ergebnis")
    return [a.strip() for a in b.split("## Befund", 1)[-1].split("\n\n") if a.strip()], e.strip()


BASIS = {}
for nerv in nk.KARTE:
    BASIS[nerv] = absaetze(roh(f"{NAME[nerv]} rechts.", V[nerv]))[0]
soll = {(n, s[0]) for n, l in nk.KARTE.items() for s in l}
check("jede Station jeder Nervenvorlage hat einen Fall", soll == {(n, s) for n, s, *_ in FAELLE}, soll ^ {(n, s) for n, s, *_ in FAELLE})
for nerv, st, t, wort, weg in FAELLE:
    r = roh(f"{NAME[nerv]} rechts. {t}", V[nerv])
    a, e = absaetze(r)
    b = BASIS[nerv]
    k = st - (1 if nerv == "plexus_cervicalis" else 0)
    name = f"{nerv} {st}: {t}"
    if len(a) != len(b):
        check(name, False, r["text"])
        continue
    anders = [i for i in range(len(a)) if a[i] != b[i]]
    wo = [i for i in range(len(a)) if wort in a[i]]
    check(name, anders == [k] and wo == [k] and weg in b[k] and weg not in a[k] and re.search("Meralgia" if nerv == "cfl" else re.escape(wort[:7]), e, re.I) and "rechts" in e and "nauffälliger Befund" not in e
          and r["text"].count("## Befund") == 1, (k, anders, wo, r["text"]))

# ── mehrere Stellen, Muskel und Diagnose in einem Satz: jede Aussage an ihren Ort, keine verloren ──
r = roh("N. peroneus rechts. Mäßiggradige Verdickung des Nervs am Fibulaköpfchen mit einer Querschnittsfläche von 18 mm², wie bei mäßiggradiger Axonotmesis, "
        "deutliche Atrophie des Musculus tibialis anterior. Kleines Ganglion am Sprunggelenk.", V["peroneus"])
a, e = absaetze(r)
check("Sammelsatz: Nerv, Muskel und Diagnose getrennt", "18 mm²" in a[1] and "Ganglion" in a[3] and "Atrophie des M. tibialis anterior" in a[4] and "Axonotmesis" not in " ".join(a)
      and re.match(r"1\. Bild wie bei mäßiggradiger Axonotmesis des N\. peroneus", e) and "Verdickung" not in e, r["text"])
r = roh("N. radialis. Verdickung des Nervs im Sulcus nervi ulnaris.", V["radialis"], None)
check("fremde Stelle: Wort bleibt, Hinweis nur daneben", "Sulcus nervi ulnaris" in r["text"] and "liegt nicht am" not in r["text"] and any("liegt nicht am N. radialis" in h for h in r["hinweise"]), r)
check("Seite nie geraten", not re.search(r"rechts|links", r["text"]) and any("Seite nicht diktiert" in h for h in r["hinweise"]), r)
r = roh("Plexus brachialis rechts. Einengung im costoclaviculären Raum.", V["plexus_brachialis"])
check("kein Thoracic-Outlet-Syndrom abgeleitet", not re.search(r"outlet|TOS", r["text"].partition("## Ergebnis")[2]), r["text"])
r = roh("Plexus brachialis rechts. Einengung im costoclaviculären Raum. Bild eines Thoracic-Outlet-Syndroms.", V["plexus_brachialis"])
check("diktiertes Thoracic-Outlet-Syndrom steht im Ergebnis", re.search(r"outlet", r["text"].partition("## Ergebnis")[2], re.I), r["text"])

# ── ein diktierter Satz wird nie vom nächsten verdrängt (erfundene Sätze) ──
def teile(nerv, t, seite="rechts"):
    return absaetze(roh(f"{NAME[nerv]} {seite}. {t}", V[nerv], seite))


a, e = teile("ulnaris", "Hochgradige Druckläsion des Nervs im Sulcus nervi ulnaris mit einer Querschnittsfläche von 21 mm². In der Funktionsuntersuchung rechts keine Luxation des Nervs.")
check("Druckläsion bleibt neben dem Motilitätssatz mit Seitenwort", "21 mm²" in a[1] and "ruckläsion" in a[1] and "Hochgradig" in e, (a, e))
a, e = teile("ulnaris", "Deutliche Atrophie des Musculus adductor pollicis. Die Hypothenarmuskulatur seitensymmetrisch.")
check("Atrophie bleibt neben dem unauffälligen Nachbarmuskel", re.search(r"Deutliche Atrophie des (?:M\.|Musculus) adductor pollicis", a[4]) and "Hypothenar" in a[4]
      and "adductor pollicis ohne" not in a[4] and "seitensymm" not in e, (a, e))
a, e = teile("medianus", "Kein fettiger Umbau.")
check("„Kein fettiger Umbau“ löscht den Muskel-Normalsatz nicht", "Thenarmuskulatur" in a[4], a)
a, e = teile("radialis", "Verdickung des Nervs am Oberarm mit ca. 10 bis 11 mm².")
check("Maßspanne: ganz im Befund, ohne Rest im Ergebnis", "10 bis 11 mm²" in a[1] and "erdickung" in e and not re.search(r"\bca\b|\bmit\b|mm", e), (a, e))
a, e = teile("plexus_brachialis", "Mäßiggradige Atrophie des Musculus pectoralis major sowie geringe angedeutete Atrophiezeichen der Musculi rhomboidei.")
check("zwei Muskeln: beide im Befund und als eigene Punkte im Ergebnis", all(w in " ".join(a) and w in e for w in ("pectoralis major", "rhomboidei"))
      and "Plexus brachialis rechts geringe" not in e, (a, e))
a, e = teile("peroneus", "Verdickung des Nervs am Fibulaköpfchen. Kleine Zyste unklarer Lage. Deutliche Atrophie des Musculus tibialis anterior. Ödem der Subkutis.")
check("vier Aussagen: keine verloren", all(w in " ".join(a) for w in ("erdickung", "Zyste", "Atrophie des M. tibialis anterior", "Ödem")), (a, e))

# ── nur Übung ──
for k in ("rg", "kp"):
    t = roh("N. radialis rechts. Geringe Verdickung des Nervs am Oberarm.", V["radialis"], q=None, k=k, uebung="")["text"]
    check(f"Ordi ({k}): bisheriger Weg", "Geringe Verdickung des Nervs am Oberarm" in t, t)

p = subprocess.run([sys.executable, str(ROOT / "tools/nerven/produkt_karte.py"), "--pruefen"], capture_output=True, text=True, timeout=60)
check("Nervenkarte im Produkt = Quelle in tools/nerven", p.returncode == 0, p.stdout + p.stderr)
print(f"\nFEHLER {fails}")
sys.exit(1 if fails else 0)
