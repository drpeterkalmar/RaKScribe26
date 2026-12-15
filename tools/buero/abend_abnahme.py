r"""Pflicht-Abnahme am Büro-PC, Testpatient 451898 (kaiscribe-schulter-ergebnis-n1-abnahme, 24.11.2026).

Deckt in EINER Runde ab: Georgs Punkte 48–70 (3.23.0, Fälle A–K), Ursula 3.25.0 (G1/H1/K1 wie ursula_abnahme.py) und
die Rho-Regel/HIPPO ≥ 10 mm (3.26.0, Fälle R1–R3, M13/M9). Weg wie rho_osteopen_abnahme.py / ursula_abnahme.py:
ris-mods e2e/diktat_e2e.py, KaiScribe-KOPIE als Gast mit echtem CAS-Auftrag, getipptes Diktat (text_ins), echte KI,
EOL → <Nr>.rakscribe.txt (Brieftext), JobFinished. Mit --formatierer <RaKScribe-Format.ps1> macht diktat_e2e zusätzlich
eine Formatierer-Kopie (Word-Brief als RTF) – daraus prüft dieses Skript den Fettdruck der Überschriften.

Aufruf (py -3.12, nur Standardbibliothek; alle weiteren Argumente gehen unverändert an diktat_e2e.py fall):
  py -3.12 abend_abnahme.py --e2e <...\e2e\diktat_e2e.py> <FALL> --nr <Nr> --arbeit <A> --rakscribe <Kopie\KaiScribe.exe>
         --bruecke <...> --schluessel <Schlüssel.json> [--formatierer <RaKScribe-Format.ps1>] [--wiederholung]
  py -3.12 abend_abnahme.py liste      → Fälle mit CAS-Kürzel-Vorschlag und Diktat
Schlusszeile: ABENDABN=<ok|rot> FALL=.. NR=.. PRUEFUNGEN=k=ja|nein,... ABLAGE=<ja|nein> FETT=<ja|nein|-> E2E_EXIT=..
Schreibt nichts außer über den normalen Brücken-Weg (diktat_e2e: Sicherung nur 451898, nie vidieren)."""
import importlib.util
import json
import os
import re
import sys

# Fall → (CAS-Kürzel-Vorschlag, [Diktat 1, Nachdiktat …], Nur Text an?)
FAELLE = {
    "A": ("schultr", ["Schulter rechts in zwei Ebenen. Omarthrose Kellgren Lawrence 2. Enthesiopathiezeichen Tuberculum "
                      "majus. AC-Gelenksarthrose."], False),
    "B": ("schultr", ["Schulter rechts in zwei Ebenen. Kalkdepot mit Enkapsulation am Ansatz der Supraspinatussehne. "
                      "Ergebnis Doppelpunkt Tendinosis calcarea der Supraspinatussehne."], False),
    "C": ("usschul", ["Sonographie der Schulter rechts. Geringgradige Bursitiszeichen perifokal im Bereich der "
                    "Supraspinatussehne."], False),
    "D": ("fussr", ["Fuß rechts in zwei Ebenen. Knöcherner Bandausriss am Malleolus lateralis, 9 mm Fragment."], False),
    "E": ("usweich", ["Sonographie der Weichteile Oberschenkel rechts:\nKein Hämatom, keine Raumforderung.\n"
                       "Ergebnis:\nUnauffälliger Weichteilbefund."], True),
    "F1": ("bü+hür", ["Beckenübersicht und Hüfte rechts in zwei Ebenen. Beginnende Coxarthrose rechts."], False),
    "F2": ("bü+hür", ["Beckenübersicht: unauffällig. Hüfte rechts in zwei Ebenen: beginnende Coxarthrose."], False),
    "G": ("kniel", ["Knie links unauffällig."], False),
    "H": ("bühü", ["Beckenübersicht und Hüften beidseits. Coxarthrose links hochgradig, rechts gering."], False),
    "I": ("vofur", ["Vorfuß rechts in zwei Ebenen. Geringe Arthrose im MTP-I-Gelenk."], False),
    "J": ("knier", ["Kniegelenk rechts in zwei Ebenen. Geringe mediale Gonarthrose. Retropatellararthrose.",
                    "wav:j2.wav"], False),     # Nachdiktat gesprochen: „Zweitens Chondrokalzinose.“
    "K": ("gws+flws", ["Ganzaufnahme der Wirbelsäule a.p. und seitlich. Flachbogige skoliotische Asymmetrie. "
                       "Altersentsprechende Degeneration.",
                       "wav:k2.wav"], False),   # Nachdiktat gesprochen: „Funktionsaufnahmen der Lendenwirbelsäule. Keine Instabilität.“
    "G1": ("uex", ["Ganzbeinaufnahme im Stand. Beinachse varisch, Gonarthrose medial Grad zwei. "
                            "Hüftgelenk altersentsprechend."], False),
    "H1": ("hws", ["Halswirbelsäule in zwei Ebenen. 50-prozentige Höhenminderung C5/6, Unkovertebralarthrose beidseits. "
                   "Im Übrigen unauffällige Wirbelkörper. Im Übrigen keine Fehlstellung."], False),
    "K1": ("knier", ["Kniegelenk in zwei Ebenen. Beginnende Gonarthrose. Kein Erguss."], False),
    # 3.33.x-Abnahme (kai-sonntag-kaiscribe-n1-einspielen): HWS-Titel (#437; W47-Kurzform am 10.12.2026 zurückgenommen →
    # Titel immer „Halswirbelsäule in 2 Ebenen“, kaiscribe-hws-titel-langform-n1), HIPPO Fall 52 ohne BLD-Prüfzeile (#527)
    "W0": ("hws", ["HWS in zwei Ebenen. Unauffällig."], False),
    "W1": ("hws", ["HWS in zwei Ebenen. Osteochondrose C5/6."], False),
    "W2": ("hws", ["Halswirbelsäule in zwei Ebenen. Osteochondrose C5/6."], False),
    # 3.35.8 (kaiscribe-uebung-cas-leistungen-n1-einspielen): „Schulter … Humeruskopf …“ → Schultergelenk, nicht Oberarm
    "S1": ("schultr", ["Rechte Schulter: Humeruskopf zentriert, AC-Gelenk unauffällig."], False),
    # 3.35.9 (kaiscribe-vorbefund-datum-mammo-n1): „unverändert zur Voruntersuchung“ → Datum der Voruntersuchung (HWS-
    # Vorbefund des Testpatienten laut --test-db) bzw. ohne passenden Vorbefund KEIN Datum (Prüfzeile in der EXE)
    "V1": ("hws", ["Halswirbelsäule in zwei Ebenen. Unverändert zur Voruntersuchung Osteochondrose C5/6."], False),
    # 3.35.10 (kaiscribe-phlebo-vorlage-n1, Georg 11.12.2026, Übung RH46): CAS-Leistung Phlebographie → Pressphlebographie
    # mit Normalvorlage je Seite, KM-Standard 50 + 50 ml (je Bein), diktierte Menge/Präparat ersetzt ihn
    "P1": ("phlebo2", ["Phlebographie unauffällig."], False),
    "P2": ("phlebor", ["Phlebographie rechts, 80 ml Iomeron und nach Öffnen der Staubinde 20 ml. Beim Pressen retrograder "
                       "Blutstrom in die V. saphena magna, komplette Insuffizienz im Stadium III. Sonst unauffällig."], False),
    # kaiscribe-phlebo-bibliothek-an-n1 (Georg 14.12.2026 „Passt“): Satz-Bibliothek an – 3 Pathologien links, rechts normal;
    # links bleibt der Femoralis-Teil von N2 (nur der Poplitea-Teil wird ersetzt), Ergebnis nummeriert
    "P3": ("phlebo2", ["Rechts unauffällig. Links Thrombose der V. poplitea. Links komplette Insuffizienz der V. saphena "
                       "magna im Stadium III. Zusätzlich links Cockett-Perforansinsuffizienz 12 cm proximal der "
                       "Innenknöchelspitze."], False),
    # 3.35.11 (kaiscribe-knie-ganzbein-n1, Georg 11.12.2026, Übung RH57): Knie diktiert, Ganzbein nur CAS-Leistung → Knie-Titel
    # VOR „Ganzbeinaufnahme im Stand“ (CAS-Reihenfolge); ohne IB-Lab-LAMA-Baustein nur Titel/Reihenfolge/Ergebnis prüfbar
    "KG1": ("kniepatr+uex1", ["Kniegelenk: Geringgradige laterale und mäßige mediale Gonarthrose. Zentrierte Lage der "
                              "Patella, Sulcusneigungswinkel im Normbereich."], False),
    # kaiscribe-geruest-n2 (Georg 11.12.2026, Gerüst vor dem Diktat): Diktierender NICHT kp (Vollansicht, z. B. rg) – beim
    # Öffnen steht das Normal-Gerüst aller drei Untersuchungen im Feld, das getippte Diktat ist nur der Sprachbefehl
    "GA": ("kniepatr+uex1+schultr", ["Alles unauffällig."], False),
    "GR": ("kniepatr+uex1+schultr", ["Schulter: geringgradige Omarthrose. Rest unauffällig."], False),
    "GN": ("kniepatr+uex1+schultr", ["Schulter nicht durchgeführt. Alles unauffällig."], False),
    # 3.35.14 (kaiscribe-uebung-geruest-fehlt-n2, Georg 12.12.2026 Übung RH57 „rechts wieder nur Ganzbein“): Diktierender rg
    # (Vollansicht, Gerüst), IB-Lab-LAMA-Baustein auf <Nr>2 (uex1: ibl_abnahme_bausteine.py --lama) – nach dem Diktat behält die
    # Ganzbeinaufnahme ihren Normaltext (ibl_teile_aus_normal), Knie davor, Ergebnis 1./2.
    "KL": ("kniepatr+uex1", ["Kniegelenk: Geringgradige laterale und mäßige mediale Gonarthrose. Zentrierte Lage der "
                             "Patella, Sulcusneigungswinkel im Normbereich."], False),
    "GL": ("kniepatr+uex1", ["Alles unauffällig."], False),
    # kaiscribe-transcribe1-umstellung-n1 (14.12.2026): ganz GESPROCHENE Diktate (synthetische Stimme, edge-tts) für die
    # Endtext-Erkennung per Schalter (Gast-Kopie mit eigener STT_DATEI) – Wirbelhöhen/Zahlen müssen wörtlich ankommen
    "T1W": ("hws", ["wav:t1_wirbel.wav"], False),   # „HWS in zwei Ebenen. Osteochondrose C5 C6 und C6 C7 mit 30 prozentiger
                                                    # Höhenminderung … Spondylose Th12 L1. Cobb-Winkel 12 Grad.“
    "T1L": ("lws", ["wav:t1_lws.wav"], False),      # „LWS in zwei Ebenen. Mäßiggradige Osteochondrose L4 L5 und L5 S1.
                                                    # Antelisthese L4 Meyerding Grad eins. Fibroostosen.“
    "H52": ("bü", ["Beckenübersicht."], False),      # + ibl_abnahme_bausteine --hippo <AccNo> (Fall 52, BLD 1 mm, Seite = längeres Bein)
    "R1": ("handgell", ["Handgelenk links unauffällig. Rho 9."], False),
    "R2": ("lws", ["LWS: geringe Osteochondrose L5/S1. Rho 8."], False),
    "R3": ("lws", ["LWS: geringe Osteochondrose L5/S1. Rho 6."], False),
    "M13": ("bü", ["Beckenübersicht."], False),      # + HIPPO-Baustein 13 mm / BLD 20 mm (ibl_abnahme_bausteine --hippo-becken)
    "M9": ("bü", ["Beckenübersicht."], False),       # + HIPPO-Baustein 9 mm (Fall 61)
}
OSTEOPEN = "osteopenischer knochenaspekt"
RHO_TEIL = "opportunistisches knochendichtescreening"
MINERAL = re.compile(r"(?:mineralgehalt|knochenmineralisation|kalksalzgehalt|mineralisation)[^.]{0,80}?"
                     r"(?:regelrecht|unauffällig|normal|altersentsprechend)", re.I)


def e2e_laden(pfad):
    sys.path.insert(0, os.path.dirname(os.path.abspath(pfad)))
    spec = importlib.util.spec_from_file_location("diktat_e2e", pfad)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def faelle_eintragen(m):
    for name, (_, texte, nur_text) in FAELLE.items():
        schritte = [{"trigger": "nur_text_an"}] if nur_text else []
        for i, text in enumerate(texte):
            merk = {"merke": "nach_ins" if i == len(texte) - 1 else f"nach_ins{i}"}
            if text.startswith("wav:"):   # echtes Nachdiktat: kein Cursor-Ziel, Aufnahme, gesprochene Datei, INS
                schritte += [{"trigger": "befund_fokus_weg"}, {"taste": "RECORD"}, {"sprich": text[4:]}, {"taste": "INS"},
                             {"warte_auf": "kontrolle", "timeout_s": 300}, {"warte_s": 3}, merk]
            else:
                schritte += [{"trigger": f"text_ins#{name.lower()}{i}|{text}"},
                             {"warte_auf": "kontrolle", "timeout_s": 300}, {"warte_s": 3}, merk]
        m.FAELLE[name] = {"titel": f"Abend-Abnahme {name}: getipptes Diktat → Befund → EOL → Ablage (Brieftext)",
                          "eol": True, "abschnitte": 1, "ablauf": m._START + schritte + m._EOL}


# ── Text-Hilfen (nur Struktur) ──
def teile(txt):
    """(Befundtext, Ergebnistext) – Ergebnis = alles nach der letzten Zeile „Ergebnis“."""
    m = list(re.finditer(r"(?mi)^(?:#+\s*)?Ergebnis\s*:?[ \t]*$", txt))
    if not m:
        m2 = list(re.finditer(r"(?mi)^(?:#+\s*)?Ergebnis\s*:", txt))
        if not m2:
            return txt, ""
        return txt[:m2[-1].start()], txt[m2[-1].start():]
    return txt[:m[-1].start()], txt[m[-1].end():]


def punkte(erg):
    return [z.strip() for z in erg.splitlines() if re.match(r"\s*\d+\.\s", z)]


def pos(txt, *muster):
    low = txt.lower()
    for mu in muster:
        i = low.find(mu.lower())
        if i >= 0:
            return i
    return -1


def ueberschriften(txt):
    return [z for z in txt.splitlines() if z.startswith("#")]


def titel(txt):
    """Untersuchungstitel = Überschriften außer Befund/Ergebnis/Beurteilung/Anmerkung."""
    return [t for t in ueberschriften(txt)
            if not re.match(r"#+\s*(Befund|Ergebnis|Beurteilung|Anmerkung|Fragestellung|Klinik)\b", t, re.I)]


def pruefen(fall, txt):
    low = txt.lower()
    bef, erg = teile(txt)
    bl, el = bef.lower(), erg.lower()
    p = {"keine_leere_ueberschrift": not re.search(r"(?m)^#+\s*$", txt),
         "im_uebrigen_nie_doppelt": not re.search(r"(?i)im übrigen[^.\n]*\.\s*im übrigen", txt)}
    if fall == "A":
        i_ac = pos(bef, "akromioklavikular", "ac-gelenk")
        i_ans = pos(bef, "ansonsten die gelenkflächen")
        i_ent = pos(bef, "kortikale unregelmäßigkeiten und vermehrte sklerosierung am tuberculum majus")
        p["befund_ac_vor_ansonsten"] = 0 <= i_ac < i_ans
        p["befund_ansonsten_vor_enthesiopathie"] = 0 <= i_ans < i_ent
        p["befund_satz_kortikal_tuberculum"] = i_ent >= 0
        e_om, e_ac, e_en = pos(erg, "omarthrose"), pos(erg, "akromioklavikular", "ac-gelenk"), pos(erg, "enthesiopath")
        p["ergebnis_reihe_omarthrose_ac_enthesiopathie"] = 0 <= e_om < e_ac < e_en
        p["ergebnis_omarthrose_grad_2"] = bool(re.search(r"omarthrose[^\n]{0,80}grad\s*2|grad\s*2\)?[^\n]{0,20}omarthrose", el))
    elif fall == "B":
        p["enkapsulation"] = "enkapsulation" in low
        p["keine_einkapselung"] = "einkapselung" not in low
        p["ergebnis_abschnitt"] = bool(re.search(r"(?mi)^(?:#+\s*)?Ergebnis\s*:?\s*$", txt))
        p["kein_wort_doppelpunkt"] = "doppelpunkt" not in low
        p["ergebnis_tendinosis"] = "tendinosis calcarea" in el or "kalk" in el
    elif fall == "C":
        p["bursitis_satz"] = "bursitis" in bl
        normal = [s for s in re.split(r"(?<=\.)\s+", bef) if "bursa" in s.lower() and "step-sign" not in s.lower()
                  and re.search(r"(?i)\bkein|unauffällig|regelrecht|nicht verdickt|ohne", s)]
        p["bursa_normalsatz_weg"] = not normal
    elif fall == "D":
        i_f = pos(bef, "bandausriss", "ausriss")
        i_u = pos(bef, "im übrigen glatte")
        p["fraktur_satz"] = i_f >= 0
        p["im_uebrigen_glatte_danach"] = 0 <= i_f < i_u
        letzter = [a for a in re.split(r"\n\s*\n", bef.strip()) if a.strip()][-1:] or [""]
        p["kein_eigener_absatz_am_ende"] = not re.match(r"(?i)\s*knöcherne[rn]? bandausriss", letzter[0])
        p["keine_warnung_kein_eigener_befund"] = "kein eigener befund" not in low
    elif fall == "E":
        p["titel_da"] = bool(titel(txt)) or bool(re.search(r"(?mi)^sonographie", txt))
        p["ergebnis_abschnitt"] = bool(re.search(r"(?mi)^(?:#+\s*)?Ergebnis\s*:?", txt))
        p["kein_wort_doppelpunkt"] = "doppelpunkt" not in low
    elif fall == "F1":
        t = titel(txt)
        p["ein_kombititel"] = len(t) == 1 and "becken" in t[0].lower() and "hüft" in t[0].lower()
    elif fall in ("W0", "W1", "W2"):
        t = titel(txt)
        p["ein_titel"] = len(t) == 1
        # W47 zurückgenommen (Peter 10.12.2026): auch bei diktiertem „HWS“ (W0/W1) Langform im Titel
        p["titel_ausgeschrieben"] = bool(t) and re.sub(r"^#+\s*", "", t[0]).lower().startswith("halswirbelsäule in 2 ebenen")
    elif fall == "T1W":
        p["c5_c6"] = bool(re.search(r"c5\s*/\s*c?6", low))
        p["c6_c7"] = bool(re.search(r"c6\s*/\s*c?7", low))
        p["th12_l1"] = bool(re.search(r"th\s?12\s*/\s*l?1", low))
        p["dreissig_prozent"] = bool(re.search(r"30\s*(%|prozent)", low))
        p["osteochondrose"] = "osteochondrose" in low
        p["kein_dh"] = not re.search(r"\bdh\s?\d", low)
    elif fall == "T1L":
        p["l4_l5"] = bool(re.search(r"l4\s*/\s*l?5", low))
        p["l5_s1"] = bool(re.search(r"l5\s*/\s*s1", low))
        p["antelisthese"] = "antelisthese" in low
        p["fibroostose"] = "fibroostose" in low
        p["mäßiggradig"] = "mäßiggradig" in low
    elif fall == "S1":
        t = titel(txt)
        p["ein_titel"] = len(t) == 1
        p["titel_schultergelenk_rechts"] = bool(t) and re.sub(r"^#+\s*", "", t[0]).lower().startswith("schultergelenk rechts in 2 ebenen")
        p["kein_oberarm"] = "oberarm" not in low
        p["kein_kortikalis_normaltext"] = "kortikalis: glatte und scharfe kontur" not in low
    elif fall == "V1":
        t = titel(txt)
        p["ein_titel"] = len(t) == 1
        p["voruntersuchung_genannt"] = "voruntersuchung" in low
        daten = re.findall(r"voruntersuchung vom (\d{2})\.(\d{2})\.(\d{4})", low)
        # nie ein Platzhalter, nie ein erfundenes Datum: entweder echtes Datum (vor heute) oder gar keins
        p["kein_platzhalter"] = "[" not in txt and "tt.mm" not in low
        p["datum_plausibel_oder_keins"] = all(2000 <= int(j) <= 2026 and 1 <= int(m) <= 12 and 1 <= int(d) <= 31
                                              for d, m, j in daten)
    elif fall == "P1":
        t = titel(txt)
        p["titel_beider_beine"] = len(t) == 1 and "aszendierende pressphlebographie beider beine" in t[0].lower()
        p["km_standard_je_bein"] = "50 ml kontrastmittel je bein" in bl and "neuerliche applikation von 50 ml je bein" in bl
        p["rechts_und_links"] = bool(re.search(r"(?m)^\s*rechts:", bef, re.I)) and bool(re.search(r"(?m)^\s*links:", bef, re.I))
        p["kein_praeparat"] = not re.search(r"iomeron|optiray", low)
        p["ergebnis_je_seite"] = "unauffälliger befund rechts" in el and "unauffälliger befund links" in el
    elif fall == "P2":
        t = titel(txt)
        p["titel_rechtes_bein"] = len(t) == 1 and "aszendierende pressphlebographie des rechten beins" in t[0].lower()
        p["km_laut_diktat"] = "80 ml iomeron" in bl and "neuerliche applikation von 20 ml" in bl
        p["normalsaetze_da"] = "freier abstrom über die beckenvenen" in bl
        p["magna_im_ergebnis"] = "saphena magna" in el and "iii" in el
    elif fall == "P3":
        t = titel(txt)
        re_z = next((z.lower() for z in bef.splitlines() if re.match(r"\s*\**rechts\**\s*:", z, re.I)), "")
        li_z = next((z.lower() for z in bef.splitlines() if re.match(r"\s*\**links\**\s*:", z, re.I)), "")
        p["titel_beider_beine"] = len(t) == 1 and "aszendierende pressphlebographie beider beine" in t[0].lower()
        p["rechts_normal"] = "zeigen unauffälligen klappenapparat" in re_z and "kein retrograder blutstrom" in re_z \
            and "thromb" not in re_z and "cockett" not in re_z
        p["links_thrombose_poplitea"] = "poplitea" in li_z and "thromb" in li_z
        p["links_femoralis_bleibt"] = "v. femoralis superficialis regelrecht verlaufend" in li_z
        p["links_magna_und_cockett"] = "saphena magna" in li_z and "cockett" in li_z
        p["links_unterschenkel_becken_normal"] = "die tiefen unterschenkelvenen paarig angelegt" in li_z \
            and "freier abstrom über die beckenvenen" in li_z
        p["ergebnis_nummeriert"] = len(re.findall(r"(?m)^\s*\d\.\s", erg)) >= 3 and "unauffälliger befund rechts" in el
        p["keine_platzhalter"] = "{" not in txt and "}" not in txt
    elif fall == "KG1":
        t = [re.sub(r"^#+\s*", "", x).lower() for x in titel(txt)]
        p["titel_knie_zuerst"] = bool(t) and t[0].startswith("kniegelenk rechts in 2 ebenen mit patella axial")
        # ohne IB-Lab-LAMA-Baustein (Gerüst) baut die EXE nur den diktierten Knie-Abschnitt; Ganzbein steht dann nicht im Text
        # (Abnahme 3.35.11 am 12.12.: so gemessen). Mit Gerüst: Ganzbein folgt dem Knie – die Reihenfolge wird nur geprüft, wenn es da ist.
        p["ganzbein_nie_vor_knie"] = "ganzbeinaufnahme im stand" not in low or \
            0 <= low.find("kniegelenk rechts in 2 ebenen") < low.find("ganzbeinaufnahme im stand")
        p["gonarthrose_im_ergebnis"] = "gonarthrose" in el
        p["keine_seite_weder_zeile"] = "seite weder" not in low
    elif fall in ("GA", "GR", "GN"):
        t = [re.sub(r"^#+\s*", "", x).lower() for x in titel(txt)]
        punkte_b = re.findall(r"(?m)^\s*(\d)\.\s", erg)
        p["titel_knie_zuerst"] = bool(t) and t[0].startswith("kniegelenk rechts in 2 ebenen mit patella axial")
        p["ganzbein_zweites"] = len(t) > 1 and t[1].startswith("ganzbeinaufnahme im stand")
        p["ein_ergebnis"] = low.count("ergebnis") >= 1 and len(re.findall(r"(?mi)^#*\s*\**ergebnis", txt)) == 1
        p["normaltext_knie"] = "patella in regelrechter position" in bl
        p["kein_befehlswort"] = "unauffällig." not in bl.replace("weitgehend unauffällig.", "") or "alles" not in bl
        p["keine_pruefzeile_im_text"] = "bitte prüfen" not in low and "nicht diktiert" not in low
        if fall == "GN":
            p["schulter_weg"] = len(t) == 2 and "schulter" not in " ".join(t)
            p["ergebnis_2_punkte"] = punkte_b == ["1", "2"]
        else:
            p["schulter_drittes"] = len(t) == 3 and t[2].startswith("schultergelenk rechts")
            p["ergebnis_3_punkte"] = punkte_b == ["1", "2", "3"]
            p["normaltext_schulter"] = "humeruskopf steht in regelrechter artikulation" in bl or fall == "GR"
        if fall == "GR":
            p["omarthrose_im_ergebnis"] = "omarthrose" in el
    elif fall in ("KL", "GL"):
        t = [re.sub(r"^#+\s*", "", x).lower() for x in titel(txt)]
        p["titel_knie_zuerst"] = bool(t) and t[0].startswith("kniegelenk rechts in 2 ebenen mit patella axial")
        p["ganzbein_zweites"] = len(t) == 2 and t[1].startswith("ganzbeinaufnahme im stand")
        gb = low[low.find("ganzbeinaufnahme im stand"):] if "ganzbeinaufnahme im stand" in low else ""
        gb = gb[:gb.find("## ergebnis")] if "## ergebnis" in gb else gb
        # Kern des Fixes: der Ganzbein-Teil trägt den Normaltext der Vorlage, nicht nur Titel + IB-Lab-Ergebnis
        p["ganzbein_normaltext"] = "regelrechte artikulation in articulatio coxae" in gb and "weichteilmantel" in gb
        p["ein_ergebnis"] = len(re.findall(r"(?mi)^#*\s*\**ergebnis", txt)) == 1
        p["ergebnis_1_2"] = [re.match(r"\s*(\d)", z).group(1) for z in punkte(erg)][:2] == ["1", "2"]
        p["lama_beinachse_im_ergebnis"] = "beinachse" in el and "hka" in el
        p["keine_seite_weder_zeile"] = "seite weder" not in low
        p["keine_pruefzeile_im_text"] = "bitte prüfen" not in low and "nicht diktiert" not in low
        if fall == "KL":
            p["gonarthrose_im_ergebnis"] = "gonarthrose" in el
        else:
            p["normaltext_knie"] = "patella in regelrechter position" in bl
            p["kein_befehlswort"] = "alles unauffällig" not in bl
    elif fall == "H52":
        # Abholer 1.3.25 (ibl-lama-bld-plus-seite-n1, Georg 10.12.2026 „+ heißt länger“, bld_seite = hippo): BLD nennt das
        # LÄNGERE Bein („…, rechts länger.“), nie mehr „kürzer“ (vorher: ohne Seite, Prüfung „kürzer“ fehlt)
        p["bld_seite_laenger"] = bool(re.search(r"beinlängendifferenz von 1 mm, (rechts|links) länger\.", low)) \
            and "kürzer" not in low
    elif fall == "F2":
        p["zwei_teile"] = len(titel(txt)) == 2
    elif fall == "G":
        p["kein_koala"] = "koala" not in low
        p["kein_kl_grad"] = not re.search(r"kellgren|grad\s*\d", low)
    elif fall == "H":
        p["coxarthrose_li_grad_4"] = bool(re.search(r"(grad\s*4[^\n]{0,60}links|links[^\n]{0,60}grad\s*4)", el))
        p["coxarthrose_re_grad_2"] = bool(re.search(r"(grad\s*2[^\n]{0,60}rechts|rechts[^\n]{0,60}grad\s*2)", el))
    elif fall == "I":
        p["mtp_grad_2"] = bool(re.search(r"grad\s*(2|ii)\b", el)) and not re.search(r"grad\s*(1|3|4|i|iii|iv)\b", el)
    elif fall == "J":
        pu = punkte(erg)
        p["punkt2_chondrokalzinose"] = len(pu) >= 2 and "chondrokalz" in pu[1].lower()
        p["mind_3_punkte"] = len(pu) >= 3
    elif fall == "K":
        t = titel(txt)
        p["vier_teile"] = len(t) == 4
        p["funktion_teil"] = any("funktion" in x.lower() for x in t)
        p["skoliotisch_bleibt"] = "skoliot" in low
    elif fall == "G1":
        p["titel_ganzbein_rechts"] = "ganzbeinaufnahme im stand rechts" in low
        p["keine_leerzeile_nach_ergebnis"] = not re.search(r"(?mi)^(?:#+\s*)?Ergebnis:?[ \t]*\n[ \t]*\n", txt)
    elif fall == "H1":
        p["prozent_ige"] = "50%ige" in txt or "50 %ige" in txt or "50 %" in txt or "50%" in txt   # KI darf umformulieren
        p["kein_prozentig_wort"] = "prozentig" not in low
        p["titel_ohne_beidseits"] = not any("beidseits" in t.lower() for t in ueberschriften(txt))
        p["keine_leerzeile_nach_ergebnis"] = not re.search(r"(?mi)^(?:#+\s*)?Ergebnis:?[ \t]*\n[ \t]*\n", txt)
    elif fall == "K1":
        p["titel_knie"] = any("knie" in t.lower() for t in ueberschriften(txt))
    elif fall == "R1":
        p["kein_rho_teil"] = RHO_TEIL not in low
        p["kein_osteopen"] = OSTEOPEN not in low
    elif fall == "R2":
        p["rho_teil"] = RHO_TEIL in low
        p["osteopen"] = OSTEOPEN in low
    elif fall == "R3":
        p["kein_rho_teil"] = RHO_TEIL not in low
        p["kein_osteopen"] = OSTEOPEN not in low
        p["mineral_normalsatz"] = bool(MINERAL.search(txt))
    elif fall == "M13":
        pu = punkte(erg)
        p["punkt_beckenschiefstand_13"] = any("beckenschiefstand von 13 mm" in x.lower() for x in pu) \
            or "beckenschiefstand von 13 mm" in el
        p["punkt_bld_20"] = "beinlängendifferenz von 20 mm" in el
        p["kein_regelrecht_becken"] = "regelrechte darstellung des beckens" not in el
        p["anmerkung_da"] = "weitere winkelmessungen" in el
    elif fall == "M9":
        p["beschreibung_9mm"] = "9 mm" in bl
        p["kein_ergebnispunkt_9mm"] = "beckenschiefstand" not in el
    return p


# ── RTF (Word-Brief der Formatierer-Kopie): Fettdruck der Überschriften ──
def rtf_laeufe(rtf):
    """[(text, fett)] – kleiner RTF-Leser: Gruppen, \\b/\\b0, \\par, \\uN?, \\'xx; versteckter Text (\\v) zählt nicht."""
    out, stapel, fett, versteckt, i, n = [], [], False, False, 0, len(rtf)
    skip_ziel = 0
    while i < n:
        c = rtf[i]
        if c == "{":
            stapel.append((fett, versteckt, skip_ziel))
            i += 1
            if rtf.startswith("\\*", i):
                skip_ziel = len(stapel)
        elif c == "}":
            fett, versteckt, skip_ziel = stapel.pop() if stapel else (False, False, 0)
            i += 1
        elif c == "\\":
            m = re.match(r"\\([a-zA-Z]+)(-?\d+)? ?|\\'([0-9a-fA-F]{2})|\\(.)", rtf[i:])
            if not m:
                i += 1
                continue
            i += m.end()
            wort, zahl, hexz, sym = m.group(1), m.group(2), m.group(3), m.group(4)
            aktiv = not skip_ziel and not versteckt
            if wort in ("fonttbl", "colortbl", "stylesheet", "info"):
                skip_ziel = len(stapel)
            elif wort == "b":
                fett = zahl != "0"
            elif wort == "plain":
                fett, versteckt = False, False
            elif wort == "v":
                versteckt = zahl != "0"
            elif wort in ("par", "line") and aktiv:
                out.append(("\n", fett))
            elif wort == "u" and aktiv:
                out.append((chr(int(zahl) % 65536), fett))
                if i < n and rtf[i] == "?":
                    i += 1
            elif hexz and aktiv:
                out.append((bytes([int(hexz, 16)]).decode("cp1252", "replace"), fett))
            elif sym and sym in "\\{}" and aktiv:
                out.append((sym, fett))
        elif c in "\r\n":
            i += 1
        else:
            if not skip_ziel and not versteckt:
                out.append((c, fett))
            i += 1
    return out


def fett_zeilen(rtf):
    """{Zeile: ganz fett?} je Absatz des Briefs."""
    zeilen, akt = {}, []
    for ch, f in rtf_laeufe(rtf) + [("\n", False)]:
        if ch == "\n":
            t = "".join(c for c, _ in akt).strip()
            if t:
                zeilen[t] = all(ff for c, ff in akt if c.strip())
            akt = []
        else:
            akt.append((ch, f))
    return zeilen


def fett_pruefen(fall, arbeit, txt):
    """Fettdruck im Word-Brief: Ergebnis-Zeile und Untersuchungstitel fett (nur wenn eine Formatierer-Kopie da ist)."""
    for name in ("kopie-formatiert.rtf",):
        p = os.path.join(arbeit, fall, "format", name)
        if os.path.exists(p):
            break
    else:
        return None, {}
    with open(p, encoding="latin-1") as f:
        z = fett_zeilen(f.read())
    erwartet = [re.sub(r"^#+\s*", "", t).strip() for t in titel(txt)]
    erwartet += [k for k in z if re.match(r"(?i)^Ergebnis\s*:?$", k)]
    befund = {}
    for e in erwartet:
        treffer = [k for k in z if k.rstrip(":").strip().lower() == e.rstrip(":").strip().lower()]
        befund[e[:60]] = bool(treffer) and all(z[k] for k in treffer)
    return (all(befund.values()) if befund else None), befund


def liste():
    for k, (kurz, texte, nt) in FAELLE.items():
        print(f"{k:<4} CAS={kurz:<14} {'NurText ' if nt else ''}" + " || ".join(texte))
    return 0


def main(argv):
    if argv[:1] == ["liste"]:
        return liste()
    if "--e2e" not in argv:
        print(__doc__)
        return 2
    i = argv.index("--e2e")
    m = e2e_laden(argv[i + 1])
    rest = argv[:i] + argv[i + 2:]
    fall = rest[0] if rest else ""
    if fall not in FAELLE:
        print(f"ABENDABN=rot GRUND=fall_unbekannt ({fall})")
        return 2
    faelle_eintragen(m)
    rc = m.main(["fall"] + rest)
    a = {rest[k]: rest[k + 1] for k in range(len(rest) - 1) if rest[k].startswith("--")}
    arbeit = os.path.abspath(a.get("--arbeit", "."))
    r = m.json_lesen(os.path.join(arbeit, fall, "ergebnis.json")) or {}
    txt = (r.get("ablage") or {}).get("txt") or ""
    print("\n--- abgelegter Text (<Nr>.rakscribe.txt, synthetisch) ---\n" + txt + "\n--- Ende ---")
    p = pruefen(fall, txt)
    fett, fb = fett_pruefen(fall, arbeit, txt)
    print("Titel/Überschriften:", " | ".join(ueberschriften(txt)))
    print("Fettdruck Word-Brief:", json.dumps(fb, ensure_ascii=False) if fb else "keine Formatierer-Kopie")
    hat = bool(txt.strip())
    ok = hat and all(p.values()) and fett is not False
    print(f"ABENDABN={'ok' if ok else 'rot'} FALL={fall} NR={a.get('--nr')} "
          f"PRUEFUNGEN={','.join(k + '=' + ('ja' if v else 'nein') for k, v in p.items())} "
          f"ABLAGE={'ja' if hat else 'nein'} FETT={'-' if fett is None else ('ja' if fett else 'nein')} E2E_EXIT={rc}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
