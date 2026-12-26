"""Gate Nervensonographie im ganzen System (kaiscribe-nervensono-n1, Georg Riegler 17.12.2026, Konzept §15).

Georg: „Du sollst die Möglichkeit eines Nervendiktates für das gesamte System bauen“. Geprüft über DENSELBEN Weg wie EXE
und Übung (tools/uebung/befund_kette: Nur-Befund = nur_befund.fall_rendern, klassischer Weg = pipeline.befund_aus_diktat
mit Modell-Attrappe), für rg UND kp:
  usnerv öffnet leer · 1 Nerv · 3 Nerven · Nerv bds. · Blockade allein · Diagnostik + Blockade · Kurzform/Verhörer ·
  unbekannter Nerv · Diagnose KTS/SUS · usnervbl-Öffnung · Georgs Foto-Fall 16.12. (Blockade → kam „Unauffälliger Befund“) ·
  Ergebnis nicht diktiert · Rest unauffällig · Schalter aus = alter Weg · Regel 53b nie bei Blockade.
Aufruf: python3 tests/offline/test_nervensono.py"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "uebung"))
sys.path.insert(0, str(ROOT / "source_code"))
import befund_kette as BK  # noqa: E402

F = BK.fassung(str(ROOT / "source_code"))
fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅ " if ok else "❌ ") + name + ("" if ok else f"  → {str(detail)[:900]}"))
    fails += 0 if ok else 1


def L(kurz, text, vorlage, seite=""):
    return {"kurz": kurz, "text": text, "appc": "", "modalitaet": "Sono", "seite": seite, "vorlage": vorlage,
            "ohne_vorlage": False, "bekannt": True}


USNERV = L("usnerv", "Hochaufl. Nervenultraschall", "sonografie_nerv_allgemein")
HNUS = L("hnus", "Hochaufl. Nervenultraschall", "sonografie_nerv_allgemein")
KOCH = L("usnervkoch", "Hochaufl. Nervenultraschall", "sonografie_nerv_allgemein")
BL = L("usnervbl", "ultraschallgez. Nervenblockade", "ultraschall_gezielte_blockade")


def nb(diktat, leist, kz="rg"):
    st = F.nur_befund([{"art": "diktat", "text": d} for d in ([diktat] if isinstance(diktat, str) else diktat)],
                      leist, None, None, kz)
    return st or {}


def klassisch(diktat, leist, kz="rg"):
    """Klassischer Weg (alte Ansicht/kp) mit Attrappe: KI liefert Vorlagen-Titel + „KI-TEXT.“ + „Unauffälliger Befund.“"""
    def attrappe(prompt):
        unt = re.search(r"<untersuchung>(.*?)</untersuchung>", prompt).group(1)
        return f"## {unt}\n\n## Befund\nKI-TEXT.\n\n## Ergebnis\nUnauffälliger Befund."
    ant = {}
    r = F.befund(diktat, leist, kuerzel=kz)
    for _ in range(6):
        if r.get("fertig"):
            break
        for p in r["prompts"]:
            ant[p["id"]] = attrappe(p["prompt"])
        r = F.befund(diktat, leist, antworten=ant, kuerzel=kz)
    return r


def titel(text):
    return [z[3:].strip() for z in text.split("\n") if z.startswith("## ") and z[3:].strip() not in ("Befund", "Ergebnis")]


def ergebnis(text):
    """Ergebnis aller Abschnitte. Seit RH43 („Ergebnis je Untersuchung“, rg) steht es je Abschnitt – hier wie im
    gemeinsamen Ordi-Format zusammengefasst (mehrere Punkte nummeriert), damit die Erwartungen unverändert gelten."""
    if "## Ergebnis" not in text:
        return ""
    punkte = []
    for teil in text.split("## Ergebnis")[1:]:
        for z in teil.split("\n## ")[0].strip().split("\n"):
            if z.strip():
                punkte.append(re.sub(r"^\d+\.\s*", "", z.strip()))
    return punkte[0] if len(punkte) == 1 else "\n".join(f"{i}. {p}" for i, p in enumerate(punkte, 1))


# ── 1 Öffnen ──
for lst, name in (([USNERV], "usnerv"), ([HNUS], "hnus"), ([KOCH], "usnervkoch")):
    n = F._normal(lst)
    check(f"{name} öffnet GANZ leer (kein Titel, kein Normaltext, kein Ergebnis)", n is not None and n[1].text == ""
          and n[1].intern == "", None if n is None else repr(n[1].text[:200]))
    st = nb([], lst)
    check(f"{name}: Nur-Befund-Ansicht startet (leer)", st.get("text", None) == "", st)
n = F._normal([BL])
g = n[1].text if n else ""
check("usnervbl öffnet mit dem Blockade-Gerüst (Standardtext)", g.startswith("## Ultraschall-gezielte Blockade")
      and "Ultraschall-gezielte Injektion mit" in g, g[:300])
check("usnervbl-Gerüst: Ergebnis nie „Unauffälliger Befund.“", "Unauffälliger Befund" not in g
      and ergebnis(g) == "Ultraschall-gezielte Blockade durchgeführt.", ergebnis(g))
n = F._normal([USNERV, BL])
check("usnerv + usnervbl öffnet nur mit dem Blockade-Gerüst", n is not None and titel(n[1].text) == ["Ultraschall-gezielte Blockade"],
      n and n[1].text[:200])

# ── 2 ein Nerv ──
st = nb("Nervus ulnaris rechts im Sulcus verdickt mit CSA 12 mm².", [USNERV])
t = st.get("text", "")
check("1 Nerv: eigener Abschnitt mit Titel der Einzel-Vorlage + Seite",
      titel(t) == ["Hochauflösende Sonographie des N. ulnaris rechts"], titel(t))
check("1 Nerv: Normaltext der Einzel-Vorlage", "Loge de Guyon" in t and "Hypothenarmuskulatur" in t, t[:400])
check("1 Nerv: Diktat steht an der Stelle des Sulcus-Normalsatzes (der fällt weg)",
      "Nervus ulnaris rechts im Sulcus verdickt mit CSA 12 mm² (Normwert < 8 bis 9 mm²)." in t
      and "Anatomisch regelrechter Verlauf des Nervs am Sulcus" not in t, t)
check("1 Nerv: Ergebnis aus dem Diktat ohne Messwert, ohne Nummer", ergebnis(t) == "Nervus ulnaris rechts im Sulcus verdickt.",
      ergebnis(t))
check("1 Nerv: kein CSA-Platzhalter", "[CSA" not in t and "…" not in t, t)

# ── 3 drei Nerven ──
st = nb("Nervus medianus rechts unauffällig. Ulnaris rechts: im Sulcus deutlich aufgetrieben. N. radialis rechts unauffällig.",
        [USNERV])
t = st.get("text", "")
check("3 Nerven: drei Abschnitte in Diktat-Reihenfolge", titel(t) == [
    "Hochauflösende Sonographie des N. medianus rechts", "Hochauflösende Sonographie des N. ulnaris rechts",
    "Hochauflösende Sonographie des N. radialis rechts"], titel(t))
check("3 Nerven: Ergebnis nummeriert je Abschnitt, unauffällig nur wie diktiert", ergebnis(t) == (
    "1. Unauffälliger Befund am N. medianus rechts.\n2. N. ulnaris rechts im Sulcus deutlich aufgetrieben.\n"
    "3. Unauffälliger Befund am N. radialis rechts."), ergebnis(t))
check("3 Nerven: keine Prüfzeile", not st.get("hinweise"), st.get("hinweise"))

# ── 4 beidseits ──
st = nb("Nervus medianus beidseits. Rechts Karpaltunnelsyndrom mit CSA 15 mm², links unauffällig.", [USNERV])
t = st.get("text", "")
check("bds.: je Seite ein eigener Abschnitt", titel(t) == ["Hochauflösende Sonographie des N. medianus rechts",
                                                            "Hochauflösende Sonographie des N. medianus links"], titel(t))
check("bds.: Ergebnis je Seite (Seite nur laut Diktat)", ergebnis(t) == "1. Karpaltunnelsyndrom rechts.\n"
      "2. Unauffälliger Befund am N. medianus links.", ergebnis(t))
links = t.split("## Hochauflösende Sonographie des N. medianus links", 1)[1]
check("bds.: links bleibt der Karpaltunnel-Normaltext", "Unauffällige Darstellung des Karpaltunnels." in links
      and "Karpaltunnelsyndrom" not in links.split("## Ergebnis")[0], links[:600])

# ── 5 Blockade allein / Georgs Foto-Fall ──
for lst, name in (([BL], "usnervbl (Georgs Foto-Fall 16.12.)"), ([USNERV], "usnerv")):
    st = nb("Blockade Nervus suralis links, 2 ml Xylonest 1 % und 1 ml Carbostezin.", lst)
    t = st.get("text", "")
    check(f"Blockade allein [{name}]: ein Abschnitt „Ultraschall-gezielte Blockade des N. suralis links“",
          titel(t) == ["Ultraschall-gezielte Blockade des N. suralis links"], t[:300])
    check(f"Blockade allein [{name}]: nur die diktierten LA, STT-Schreibweise korrigiert",
          "Injektion mit 2 ml Xylonest (1%)/1 ml Carbostesin (0,5%)." in t, t)
    check(f"Blockade allein [{name}]: Ergebnis Blockade statt „Unauffälliger Befund“",
          ergebnis(t) == "Ultraschall-gezielte Blockade des N. suralis links mit 2 ml Xylonest (1%) und 1 ml Carbostesin "
          "(0,5%) durchgeführt." and "Unauffälliger Befund" not in t, ergebnis(t))
st = nb("Blockade N. medianus rechts mit 3 ml Carbostesin.", [BL])
t = st.get("text", "")
check("Blockade: nur Carbostesin diktiert → Xylonest aus dem Standardtext", "Injektion mit 3 ml Carbostesin (0,5%)." in t
      and "Xylonest" not in t, t)
st = nb("Blockade N. medianus rechts.", [BL])
check("Blockade ohne Menge → Prüfzeile, kein erfundener Wert", any("Menge" in h for h in st.get("hinweise", [])),
      st.get("hinweise"))

# ── 6 Diagnostik + Blockade ──
st = nb(["Nervus medianus rechts: Karpaltunnelsyndrom.", "Blockade, 2 ml Carbostesin und 1 ml Volum A."], [USNERV, BL])
t = st.get("text", "")
check("Diagnostik + Blockade = zwei Abschnitte (Blockade übernimmt Nerv/Seite)", titel(t) == [
    "Hochauflösende Sonographie des N. medianus rechts", "Ultraschall-gezielte Blockade des N. medianus rechts"], titel(t))
check("Diagnostik + Blockade: Ergebnis 1. Diagnose 2. Blockade mit Medikamenten", ergebnis(t) == (
    "1. Karpaltunnelsyndrom rechts.\n2. Ultraschall-gezielte Blockade des N. medianus rechts mit 2 ml Carbostesin (0,5%) "
    "und 1 ml Volon A durchgeführt."), ergebnis(t))
check("KTS: Diagnose → Beschreibung (Vorlage verneint, Karpaltunnel-Normalsätze weg)",
      "Der Nervus medianus wird durch das Ligamentum carpi transversum eingeengt." in t
      and "Unauffällige Darstellung des Karpaltunnels" not in t and "nicht durch das Ligamentum" not in t, t)

# ── 7 Kurzformen / Verhörer ──
st = nb("Lunaris links unauffällig. Medianos rechts unauffällig. Peronäus links am Fibulaköpfchen aufgetrieben. "
        "Plexus brachialis rechts unauffällig. Cutaneus femoris lateralis rechts unauffällig.", [USNERV])
t = st.get("text", "")
check("Kurzformen/Verhörer: alle fünf Nerven erkannt", titel(t) == [
    "Hochauflösende Sonographie des N. ulnaris links", "Hochauflösende Sonographie des N. medianus rechts",
    "Hochauflösende Sonographie des N. peroneus links", "Hochauflösende Sonographie des Plexus brachialis rechts",
    "Hochauflösende Sonographie des Nervus femoris cutaneus lateralis rechts"], titel(t))
check("Verhörer im Befund normiert („Peronäus“ → „N. peroneus“), Fibula-Normalsatz ersetzt",
      "N. peroneus links am Fibulaköpfchen aufgetrieben." in t and "bis distal des Collum fibulae" not in t, t)
st = nb("Nervus suralis rechts unauffällig.", [USNERV])
t = st.get("text", "")
check("Nerv ohne eigene Vorlage (N. suralis): Allgemein-Normaltext, eigener Titel",
      titel(t) == ["Hochauflösende Sonographie des N. suralis rechts"] and "faszikuläres Muster" in t
      and ergebnis(t) == "Unauffälliger Befund am N. suralis rechts.", t)

# ── 8 unbekannter Nerv ──
st = nb("Nervus xylophonicus rechts verdickt.", [USNERV])
t = st.get("text", "")
check("unbekannter Nerv: rote Prüfzeile „Nerv nicht erkannt – bitte prüfen“",
      any(h.startswith("Nerv nicht erkannt – bitte prüfen") for h in st.get("hinweise", [])), st.get("hinweise"))
check("unbekannter Nerv: kein Normaltext erfunden, Diktat bleibt wörtlich",
      "Nervus xylophonicus rechts verdickt." in t and "Epineuriums" not in t and "Kaliber" not in t, t)

# ── 9 SUS ──
st = nb("Nervus ulnaris links. Sulcus-ulnaris-Syndrom.", [USNERV])
t = st.get("text", "")
check("SUS: Sulcus-Normalsätze weg, Diagnose an ihrer Stelle, Ergebnis mit Seite",
      "Anatomisch regelrechter Verlauf des Nervs am Sulcus" not in t and "Sulcus-ulnaris-Syndrom." in t
      and ergebnis(t) == "Sulcus-ulnaris-Syndrom links.", t)

# ── 10 Ergebnis nicht diktiert / Rest unauffällig ──
st = nb("Nervus ulnaris rechts. CSA 7 mm².", [USNERV])
t = st.get("text", "")
check("nichts Ergebnisrelevantes diktiert → kein „unauffällig“ erfunden, Prüfzeile",
      "Unauffälliger Befund" not in ergebnis(t) and any("Ergebnis nicht diktiert" in h for h in st.get("hinweise", [])),
      (ergebnis(t), st.get("hinweise")))
st = nb("Nervus ulnaris rechts im Sulcus verdickt. Nervus medianus rechts. Rest unauffällig.", [USNERV])
check("„Rest unauffällig“ → nicht befundeter Nerv unauffällig",
      ergebnis(st.get("text", "")).endswith("2. Unauffälliger Befund am N. medianus rechts."), ergebnis(st.get("text", "")))

# ── 11 Arzt-Schalter (Georg Nachtrag 17.12. 14:00: „jeder Teil hinter Schalter, rg an/kp aus“) – Logik für alle gleich ──
d = ["Nervus medianus rechts unauffällig.", "Blockade N. ulnaris links, 2 ml Xylonest."]
a, b = nb(d, [USNERV, BL], "rg"), nb(d, [USNERV, BL], "kp")
check("Schalter Standard: rg an", titel(a.get("text", "")) == ["Hochauflösende Sonographie des N. medianus rechts",
                                                               "Ultraschall-gezielte Blockade des N. ulnaris links"], a)
check("Schalter Standard: kp aus (alter Weg: Allgemein-Gerüst, kein Nerv-Abschnitt)",
      "Hochauflösende Sonographie des N. medianus" not in b.get("text", ""), b.get("text", "")[:300])
n_kp = F._normal([USNERV], kuerzel="kp")
check("Schalter Standard: kp öffnet wie bisher (Allgemein-Normaltext)", n_kp is not None
      and "Hochauflösende Nervensonographie" in n_kp[1].text, n_kp and n_kp[1].text[:100])
with F._eingesetzt():
    import nervensono as ns_s  # noqa: PLC0415
    ns_s.einstellen("rg, kp")
try:
    b2 = nb(d, [USNERV, BL], "kp")
    n_kp2 = F._normal([USNERV], kuerzel="kp")
finally:
    with F._eingesetzt():
        ns_s.einstellen(None)
check("NERVENSONO = rg, kp → kp identisch mit rg (kein Arzt-Sonderweg)", a.get("text") == b2.get("text") and a.get("text"),
      (a.get("text", "")[:200], b2.get("text", "")[:200]))
check("NERVENSONO = rg, kp → kp öffnet leer", n_kp2 is not None and n_kp2[1].text == "", n_kp2 and n_kp2[1].text[:80])
with F._eingesetzt():
    ns_s.einstellen("aus")
try:
    c = nb(d, [USNERV, BL], "rg")
finally:
    with F._eingesetzt():
        ns_s.einstellen(None)
check("NERVENSONO = aus → auch rg alter Weg", "Hochauflösende Sonographie des N. medianus" not in c.get("text", ""),
      c.get("text", "")[:200])
import config as cfg_mod  # noqa: E402
import tempfile, os  # noqa: E402,E401
with tempfile.TemporaryDirectory() as td:
    pf = os.path.join(td, "config.ini")
    open(pf, "w", encoding="utf-8").write("[SETTINGS]\nNERVENSONO = rg, kp\n")
    try:
        cw = cfg_mod.load_config(pf).nervensono
    except Exception as ex:   # noqa: BLE001
        cw = repr(ex)
check("config.ini NERVENSONO wird gelesen", cw == "rg, kp", cw)

# ── 12 klassischer Weg (alte Ansicht / kp mit KI) ──
r = klassisch("Nervus ulnaris rechts im Sulcus verdickt mit CSA 12 mm². Nervus medianus links unauffällig. "
              "Blockade N. ulnaris rechts, 2 ml Xylonest.", [USNERV, BL])
t = r.get("report", "")
check("klassisch: drei Abschnitte (2 Nerven + Blockade), Titel laut Plan", titel(t) == [
    "Hochauflösende Sonographie des N. ulnaris rechts", "Hochauflösende Sonographie des N. medianus links",
    "Ultraschall-gezielte Blockade des N. ulnaris rechts"], titel(t))
check("klassisch: Ergebnis wie Nur-Befund (KI-„Unauffälliger Befund“ ersetzt)", ergebnis(t) == (
    "1. Nervus ulnaris rechts im Sulcus verdickt.\n2. Unauffälliger Befund am N. medianus links.\n"
    "3. Ultraschall-gezielte Blockade des N. ulnaris rechts mit 2 ml Xylonest (1%) durchgeführt."), ergebnis(t))
check("klassisch: unauffälliger Nerv = Vorlage ohne KI", "Unauffällige Darstellung des Karpaltunnels" in t, t[:500])
r = klassisch("Blockade N. ulnaris rechts, 2 ml Xylonest.", [BL])
check("klassisch: Blockade allein ohne KI, Ergebnis Blockade", ergebnis(r.get("report", "")) ==
      "Ultraschall-gezielte Blockade des N. ulnaris rechts mit 2 ml Xylonest (1%) durchgeführt.", r)
r = klassisch("Nervus ulnaris rechts verdickt. Nervus medianus rechts unauffällig.", [])
check("klassisch ohne CAS: zwei Nerven → zwei Abschnitte", len(titel(r.get("report", ""))) == 2, r.get("report", "")[:300])
r = klassisch("Nervus xylophonicus rechts verdickt.", [USNERV])
check("klassisch: unbekannter Nerv → Prüfzeile, Diktat wörtlich",
      any("Nerv nicht erkannt" in h for h in r.get("hinweise", [])) and "Nervus xylophonicus rechts verdickt." in r.get(
          "report", ""), r)

# ── 13 Regel 53b nie bei Blockade / Schalter ──
import befund_regeln as br  # noqa: E402
rep = "## Ultraschall-gezielte Blockade des N. ulnaris rechts\n\n## Befund\nText.\n\n## Ergebnis\nUltraschall-gezielte " \
      "Blockade des N. ulnaris rechts durchgeführt."
out, _a = br.georg_2311(rep, "Blockade N. ulnaris rechts 2 ml Xylonest", F.templates)
check("Regel 53b: bei Blockade kein „Unauffälliger Befund am N. …“", "Unauffälliger Befund" not in out, out)
# n2-übung 17.12.2026 (Qualitäts-Gate fp:nerv-unauffaellig): Einzel-Nerv-Gerüst + nur „Unauffälliger Befund.“ diktiert
# → kein zusätzlicher Abschnitt „Hochauflösende Nervensonographie“ (doppelter Kopf), das Gerüst bleibt allein stehen
st = nb("Unauffälliger Befund.", [L("nerv_med_r", "Hochauflösende Sonographie des N. medianus", "sonografie_nerv_medianus",
                                    "rechts")])
t = st.get("text", "")
check("Einzel-Nerv-Gerüst + „Unauffälliger Befund.“: ein Abschnitt, kein Kopf „Hochauflösende Nervensonographie“",
      titel(t) == ["Hochauflösende Sonographie des N. medianus rechts"] and not st.get("hinweise"), t[:400])

# ── kaiscribe-nervensono-n1-vm: usbot50/usbot100/usinter (Georg 17.12.: „klare Zuordnungen in den Standarddiktaten“) ──
# Standardtext = CAS-Befunde 2026 (casdb, maskiert): „… eine Ultraschall-gezielte Injektion mit 50 IE Botulinumtoxin in den
# Musculus piriformis links. Kein Nachweis von Komplikationen.“ / Ergebnis „… des Musculus piriformis links durchgeführt.“
BOT50 = L("usbot50", "ultraschallgez.Botolinumtoxin-Inj.50 IE", "ultraschall_gezielte_botulinumtoxin_injektion")
BOT100 = L("usbot100", "ultraschallgez. Botolinumtoxin-Inj. 100 IE", "ultraschall_gezielte_botulinumtoxin_injektion")
INTER = L("usinter", "ultraschallgezielte Intervention", "ultraschall_gezielte_intervention")
import detect as _det  # noqa: E402
for txt, key in (("ultraschallgez.Botolinumtoxin-Inj.50 IE", "ultraschall_gezielte_botulinumtoxin_injektion"),
                 ("ultraschallgez. Botolinumtoxin-Inj. 100 IE", "ultraschall_gezielte_botulinumtoxin_injektion"),
                 ("ultraschallgezielte Intervention", "ultraschall_gezielte_intervention"),
                 ("Ultraschall-gezielte Blockade rechts", "ultraschall_gezielte_blockade")):
    check(f"Leistungstext „{txt}“ → {key}", _det.detect_template(txt, F.templates) == key,
          _det.detect_template(txt, F.templates))
import cas_vorlagen as _cv  # noqa: E402
check("Brücke „?“ (keine Vorlage) + Leistungstext usbot50 → Botox-Vorlage",
      _cv.neue_vorlage(None, "ultraschallgez.Botolinumtoxin-Inj.50 IE", F.templates)
      == "ultraschall_gezielte_botulinumtoxin_injektion")
for lst, ie in (([BOT50], "50"), ([BOT100], "100")):
    st = nb([], lst)
    t = st.get("text", "")
    check(f"{lst[0]['kurz']} öffnet mit dem Standardtext, {ie} IE laut Kürzel, Ergebnis „… durchgeführt“",
          f"Injektion mit {ie} IE Botulinumtoxin. Kein Nachweis von Komplikationen." in t
          and "Ultraschall-gezielte Botulinumtoxin-Injektion durchgeführt." in t and "Unauffälliger Befund" not in t, t)
st = nb("Ultraschall-gezielte Botulinumtoxin-Injektion des Musculus piriformis links.", [BOT50])
t = st.get("text", "")
check("Botox piriformis = CAS-Standardtext wörtlich (Titel, Befund, Ergebnis)",
      titel(t) == ["Ultraschall-gezielte Botulinumtoxin-Injektion des Musculus piriformis links"]
      and "Ultraschall-gezielte Injektion mit 50 IE Botulinumtoxin in den Musculus piriformis links. Kein Nachweis von "
          "Komplikationen." in t
      and ergebnis(t) == "Ultraschall-gezielte Botulinumtoxin-Injektion des Musculus piriformis links durchgeführt.", t)
st = nb("Nervus ischiadicus links unauffällig. Botox Musculus piriformis links, 50 IE. "
        "Ultraschall-gezielte Botulinumtoxin-Injektion des Musculus piriformis links durchgeführt.", [USNERV, BOT50])
t = st.get("text", "")
check("Diagnostik + Botox = zwei Abschnitte (kein doppelter Botox-Abschnitt), Ergebnis 1. Nerv 2. Injektion",
      len(titel(t)) == 2 and ergebnis(t) == "1. Unauffälliger Befund am N. ischiadicus links.\n"
      "2. Ultraschall-gezielte Botulinumtoxin-Injektion des Musculus piriformis links durchgeführt.", t)
st = nb("Perineurale Botulinumtoxin-Injektion um den Nervus suralis links mit 30 IE.", [BOT50])
t = st.get("text", "")
check("Botox perineural: diktierte IE (30) gelten vor dem Kürzel, kein „Unauffälliger Befund am N. suralis“",
      "mit 30 IE Botulinumtoxin um den N. suralis links" in t and "Unauffälliger Befund" not in t
      and ergebnis(t) == "Ultraschall-gezielte perineurale Botulinumtoxin-Injektion um den N. suralis links durchgeführt.", t)
st = nb("Botox rechts.", [L("usbot", "Botox", "ultraschall_gezielte_botulinumtoxin_injektion")])
check("Botox ohne Ziel/IE → Prüfzeilen, nichts geraten",
      any("Ziel der Injektion nicht diktiert" in h for h in st.get("hinweise", []))
      and any("IE) nicht diktiert" in h for h in st.get("hinweise", [])), st.get("hinweise"))
st = nb("Ringband-Stenose A1 IV links. Ultraschall-gezielte Cortison-Injektion am Ringband A1 IV links, 1 ml Xylonest "
        "und 40 mg Volon A.", [INTER])
t = st.get("text", "")
check("usinter: Befund + Cortison-Injektion → ein Abschnitt, Medikamente laut Diktat, Ergebnis Befund + Eingriff",
      titel(t) == ["Ultraschall-gezielte Cortison-Injektion am Ringband A1 IV links"]
      and "Injektion mit 1 ml Xylonest (1%)/40 mg Volon A." in t
      and ergebnis(t) == "1. Ringband-Stenose A1 IV links.\n2. Ultraschall-gezielte Cortison-Injektion am Ringband A1 IV "
                         "links mit 1 ml Xylonest (1%) und 40 mg Volon A durchgeführt."
      and not st.get("hinweise"), t)
st = nb([], [INTER])
t = st.get("text", "")
check("usinter öffnet mit dem Interventions-Standardtext, nie „Unauffälliger Befund“",
      "Ultraschall-gezielte Intervention durchgeführt." in t and "Unauffälliger Befund" not in t, t)
r = klassisch("Ultraschall-gezielte Botulinumtoxin-Injektion des Musculus piriformis links, 50 IE.", [BOT50])
t = r.get("text") or r.get("report") or ""
check("klassischer Weg: Botox ohne KI, Ergebnis „… durchgeführt“",
      "Ultraschall-gezielte Botulinumtoxin-Injektion des Musculus piriformis links durchgeführt." in t
      and "Unauffälliger Befund" not in t, str(r)[:600])

import nervensono as ns  # noqa: E402
with F._eingesetzt():
    import nervensono as ns_f  # noqa: PLC0415
    ns_f.AN = False
    try:
        n = F._normal([USNERV])
        alt = n is not None and "Hochauflösende Nervensonographie" in n[1].text
    finally:
        ns_f.AN = True
check("Schalter NERVENSONO aus → alter Weg (Allgemein-Gerüst)", alt)

print("\n" + ("ALLE GRÜN" if not fails else f"{fails} ROT"))
sys.exit(1 if fails else 0)
