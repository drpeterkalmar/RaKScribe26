"""Gate kaiscribe-sm-becken-n1 (Peter 15.12.2026, SpeechMagic-Fenster kp): Soll-Fälle aus vier echten Diktaten, maskiert
(Diktatnummern synthetisch, keine Namen; die medizinischen Sätze wörtlich aus Senf-Ablage bzw. IB-Lab-Baustein).

 A  RH 65 Becken (bü): HIPPO-Sätze standen überschriftslos VOR dem Senf-Rahmen; „IB Lab: (Senf zu HIPPO: unauffällig)“
    unverständlich; Leerzeile im Block → IB Lab mit Überschrift IM Rahmen, „⚠ Prüfen: Senf unauffällig – HIPPO …“,
    keine Leerzeile.
 B  RH 115 Fuß (fussl): FROG-Sätze ohne Überschrift/ohne Punkt vor dem Rahmen; Vergleichs-Meta mit fremder Region im
    Befund; Leerzeile vor dem Vergleich; FROG-Fehlstellungen, die der Senf nicht nennt, still → Überschrift + Punkt,
    EINE Vergleichszeile „(nur seitlich, nicht direkt vergleichbar)“, kein „LWS“, „⚠ Prüfen: FROG meldet …“.
 C  RH 107 Ganzbein Kind: LAMA mit Hersteller-Hinweis „außerhalb der Altersgrenze“ → kein Ergebnissatz, nur Hinweis;
    Seite bleibt immer erhalten („rechts“); MAD-Norm unverändert (Abholer/lama.toml, hier nicht berührt).
 D  RH 164 Mammo: v2-Nachtrag (Vara 84/100) scheiterte 9× „Text weicht ab“ still → eigener Block
    „————Senf (Nachtrag)————“ am Ende mit „⚠ Vara suspekt 84/100 re. – Senf-Nachtrag“; Text geändert / Rahmen weg →
    Nachtrag am Ende; geht gar nichts → Warnung (warnen) + Log, nie still.
Aufruf: python3 tests/offline/test_sm_becken.py"""
import json, os, pathlib, sys, tempfile, types

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source_code"))
import ibl_bausteine as I  # noqa: E402
import senf_anzeige as S  # noqa: E402
import sm_einfuegen as M  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("✅" if ok else "❌"), name, "" if ok else f"\n{detail}\n")
    fails += (not ok)


R0, R1 = M.rahmen()
RN = M.RAHMEN_NACHTRAG["strich"]
tmp = tempfile.mkdtemp()
ABL = os.path.join(tmp, "IBL-Vorbefunde")
os.makedirs(ABL)


def ibl_ablegen(nr, modul, befundteil, ergebnis, hinweise=(), befundtext=None, seiten=("rechts",)):
    acc = nr + "1"
    v = {"befundteil": list(befundteil), "ergebnis_punkte": list(ergebnis), "hinweise_fuer_befunder": list(hinweise),
         "nicht_zugeordnet": []}
    if befundtext:
        v["befundtext"] = {modul: befundtext}
    d = {"format": "ibl-abholer/1", "programm": "ibl-abholer 1.3.26", "accession_number": acc, "modul": modul,
         "modul_name": f"IB Lab {modul.upper()}", "version": 1, "aktualisiert": "2026-12-15T13:00:00", "vorbefund": v,
         "quellen": [{"seiten": list(seiten)}]}
    with open(os.path.join(ABL, f"{acc}_{modul}.json"), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)
    return acc


# ───────────────────────── A: RH 65 Becken ─────────────────────────
NR_A = "20991215065"
HIPPO_SAETZE = ["Geringer Beckenschiefstand von 9 mm, rechts tieferstehend.", "Beinlängendifferenz von 4 mm, rechts länger.",
                "Der LCE-Winkel beträgt rechts 24°."]
ibl_ablegen(NR_A, "hippo", ["Becken a.p.:", "LCE-Winkel rechts 24° (IB Lab HIPPO)."],
            ["Grenzwertige Überdachung des rechten Hüftkopfes."], seiten=("rechts", "links"),
            befundtext={"format": 1, "saetze": HIPPO_SAETZE, "ergebnis": "Grenzwertige Überdachung des rechten Hüftkopfes"})
SENF_A = {"v": 2, "nr": NR_A, "status": "fertig", "zeit": "2026-12-15T10:00:00", "befund": "auffaellig",
          "zeilen": ["(Senf zu HIPPO: unauffällig)", "RH 65 · bü · Nebenbefund: Zarte Fibroostose am Trochanter major links."],
          "senf_original": ["RH 65 · bü · unauffällig (Vergleich: Voraufnahme vor 12 M)",
                            "RH 65 · bü · Nebenbefund: Zarte Fibroostose am Trochanter major links."],
          "weitere_laufen": False,
          "eintraege": [{"id": "f_065", "status": "fertig", "art": "Röntgen", "untersuchung": "bü",
                         "titel": {"bü": "Röntgen des Beckens"}, "befund": "unauffaellig", "zeilen": []},
                        {"id": "a_065", "status": "fertig", "art": "Abgleich", "befund": "", "zeilen": [],
                         "abgleich": [{"art": "zusatz", "modul": "hippo",
                                       "text": "IB Lab: HIPPO Grenzwertige Überdachung des rechten Hüftkopfes"},
                                      {"art": "klammer", "modul": "hippo", "text": "Senf: unauffällig"}]}]}

ibl_a = M.ibl_zeilen(M.ibl_bausteine_lesen(ABL, NR_A))
check("A1 HIPPO-Sätze für SpeechMagic: Überschrift „IB Lab (HIPPO):“, jeder Satz mit Punkt",
      len(ibl_a) == 1 and ibl_a[0][1][0] == "IB Lab (HIPPO):" and all(z.endswith(".") for z in ibl_a[0][1][1:])
      and "Grenzwertige Überdachung des rechten Hüftkopfes." in ibl_a[0][1], ibl_a)
zst, za = M.senf_zeilen(SENF_A, True, ibl_module={"hippo"}, ibl_texte=M.ibl_texte_von(ibl_a))
# senf-sm-ibl-block-doppelt-n1 (Peter 16.12.2026): ⚠ ganz oben, keine Überschrift „IB Lab:“ über einer ⚠-Zeile
SOLL_A_SENF = [R0, "⚠ Prüfen: Vorschlag unauffällig – HIPPO grenzwertige Überdachung des rechten Hüftkopfes",
               "Röntgen des Beckens:", "Nebenbefund: Zarte Fibroostose am Trochanter major links.", R1]
check("A2 Senf-Rahmen: kein „(Senf zu HIPPO: …)“, eine klare ⚠-Prüfzeile, keine Leerzeile", za == SOLL_A_SENF, "\n".join(za))


class Uhr:
    def __init__(self):
        self.t = 1_000_000.0

    def __call__(self):
        return self.t


class Api:
    """SpeechMagic-Attrappe (wie test_sm_einfuegen): einfuegen hängt ans Ende; einfuegen_vor optional „Text weicht ab“;
    belegt = Zwischenablage immer belegt (nichts geht)."""

    def __init__(self, uhr, vor_weicht_ab=False, belegt=False):
        self.uhr, self.vor_weicht_ab, self.belegt = uhr, vor_weicht_ab, belegt
        self.procs, self.wins, self.texte, self.aufrufe = [], [], {}, []
        self.mikro = "frei"

    def sm_pids(self):
        return [p[0] for p in self.procs]

    def prozess_info(self, pid):
        return next(((p[1], p[2]) for p in self.procs if p[0] == pid), None)

    def fenster(self):
        return list(self.wins)

    def textfeld(self, hwnd):
        return f"E{hwnd}"

    def text(self, edit):
        return self.texte.get(edit)

    def mikrofon(self):
        return self.mikro

    def pegel(self):
        return 0.0, 1

    def marken_entfernen(self, edit, marken):
        t = self.texte.get(edit, "")
        self.texte[edit] = M.ohne_marken(t)
        return True, 2, ""

    def einfuegen_vor(self, edit, text, zeile):
        self.aufrufe.append(("vor", text))
        if self.belegt:
            return False, "Zwischenablage belegt"
        t = self.texte.get(edit, "")
        i = t.rfind(zeile)
        if i < 0:
            return False, "Rahmen-Ende nicht gefunden"
        if self.vor_weicht_ab:
            return False, "Text weicht ab"            # RH 164: SpeechMagic-Feld nach dem Diktat, Positionen passen nicht
        i = max(t.rfind("\r", 0, i), t.rfind("\n", 0, i)) + 1
        self.texte[edit] = t[:i] + text.replace("\r\n", "\n") + "\n" + t[i:]
        return True, ""

    def einfuegen(self, edit, text):
        self.aufrufe.append(("ende", text))
        if self.belegt:
            return False, "Zwischenablage belegt"
        self.texte[edit] = self.texte.get(edit, "") + text.replace("\r\n", "\n")
        return True, ""


def waechter(senf, api_kw=None, ibl=True):
    uhr = Uhr()
    api = Api(uhr, **(api_kw or {}))
    cfg = types.SimpleNamespace(sm_senf=["kp"], sm_ibl=["kp"] if ibl else [], senf_ordner="S", ibl_ablage=ABL,
                                sm_schalter_ordner=os.path.join(tmp, "Bruecke"))
    logs, warn, box = [], [], {"d": senf}
    lese = lambda o, nr: ("da", box["d"]) if box["d"] is not None else ("fehlt", None)  # noqa: E731
    ex = lambda p: p.endswith(M.SM_FREIGABE_DATEI)  # noqa: E731
    w = M.Waechter(api, cfg, M.Merker(tempfile.mkdtemp(dir=tmp), None, jetzt=uhr), log=logs.append,
                   warnen=lambda nr, t: warn.append((nr, t)), jetzt=uhr, lese_senf=lese, existiert=ex)
    return w, api, uhr, logs, warn, box


def oeffnen(api, uhr, nr, text="", hwnd=100, pid=7):
    cmd = (rf'"C:\casmed\SpeechExec4\CASSpeechMagic.exe" -p 451898 -d {nr[:8]} -n {nr[8:]} -u kp '
           r'-h wnd_cas1frmtWarteListe_port_9201 -nodevexpress -a i')
    api.procs.append((pid, uhr.t - 1, cmd))
    api.wins.append((hwnd, pid, "CASOnline Diktat - Testpatient *** User: kp"))
    api.texte[f"E{hwnd}"] = text


def takte(w, uhr, n=3, s=0.5):
    for _ in range(n):
        uhr.t += s
        w.takt()


w, api, uhr, logs, warn, box = waechter(SENF_A)
takte(w, uhr, 1)
oeffnen(api, uhr, NR_A, "Röntgen Becken.\n")
takte(w, uhr, 10)
t = api.texte["E100"].split("\n")
# senf-sm-ibl-block-doppelt-n1: ⚠ oben; HIPPO-Block unter „Röntgen des Beckens:“; Beckenschiefstand 9 mm und
# Beinlängendifferenz 4 mm liegen unter der Ergebnis-Schwelle 10 mm → nicht im Senf-Block
SOLL_A = (["Röntgen Becken.", R0, "⚠ Prüfen: Vorschlag unauffällig – HIPPO grenzwertige Überdachung des rechten Hüftkopfes",
           "Röntgen des Beckens:", "Nebenbefund: Zarte Fibroostose am Trochanter major links.",
           "IB Lab (HIPPO):", HIPPO_SAETZE[2], "Grenzwertige Überdachung des rechten Hüftkopfes.", R1])
check("A3 SpeechMagic-Fenster = Soll RH 65: nichts vor dem Rahmen, HIPPO mit Überschrift im Rahmen, ⚠-Zeile, "
      "keine Leerzeile", t == SOLL_A, "\n".join(t))
check("A4 … in EINEM Einfügen, nie doppelt", len(api.aufrufe) == 1 and api.texte["E100"].count("LCE-Winkel") == 1,
      api.aufrufe)

# ───────────────────────── B: RH 115 Fuß ─────────────────────────
NR_B = "20991215115"
FROG_BT = {"format": 1, "stellung": ["Valgusstellung der Großzehe mit einem Hallux-valgus-Winkel von 20° bei vergrößertem "
                                     "Intermetatarsalwinkel I/II von 13°.",
                                     "Varusstellung der Kleinzehe mit einem Metatarsophalangealwinkel V von 13°."],
           "gewoelbe": [], "begriffe": [{"text": "Geringgradiger Hallux valgus", "seite": "links"},
                                        {"text": "Metatarsus primus varus", "seite": "links"},
                                        {"text": "Digitus quintus varus", "seite": "links"}]}
ibl_ablegen(NR_B, "frog", ["Fuß links (Aufnahme 2):", "Hallux-valgus-Winkel links 20° (IB Lab FROG)."],
            ["Geringgradiger Hallux valgus links. Metatarsus primus varus links. Digitus quintus varus links.",
             "Weitere Winkelmessungen sind den KI-Auswertungsbildern im PACS zu entnehmen."],
            hinweise=["IB Lab FROG: Hinweis des Herstellers – Abbildung nicht für diagnostische Zwecke."],
            befundtext=FROG_BT, seiten=("links",))
BEF_B = ("Befund: Mäßiggradige Arthrose des Großzehengrundgelenks links mit kräftigen Osteophyten, vor allem medial am "
         "Metatarsale-I-Köpfchen, und subchondralen Zysten. Lateralisiertes Sesambein und geringe Valgusstellung der "
         "Großzehe.")
ERG_B = "Ergebnis: Mäßiggradige Arthrose des Großzehengrundgelenks links (Hallux rigidus) mit geringer Valgusstellung."
SENF_B = {"v": 2, "nr": NR_B, "status": "fertig", "zeit": "2026-12-15T13:22:03", "befund": "auffaellig",
          "zeilen": ["RH 115 · fussl · " + BEF_B + " Vorfuß-AP nicht mit Voraufnahme vergleichbar (dort nur seitlich bzw. LWS).",
                     "RH 115 · fussl · " + ERG_B, "RH 115 · Vergleich: Voraufnahme vor ca. 6,5 J"],
          "weitere_laufen": False,
          "eintraege": [{"id": "f_115", "status": "fertig", "art": "Röntgen", "untersuchung": "fussl",
                         "titel": {"fussl": "Röntgen des linken Fußes in 2 Ebenen"}, "befund": "auffaellig", "zeilen": []},
                        {"id": "a_115", "status": "fertig", "art": "Abgleich", "befund": "", "zeilen": [],
                         "abgleich": [{"art": "zusatz", "modul": "frog", "text": "IB Lab: FROG Geringgradiger Hallux "
                                       "valgus links. Metatarsus primus varus links. Di."}]}]}
w, api, uhr, logs, warn, box = waechter(SENF_B)
takte(w, uhr, 1)
oeffnen(api, uhr, NR_B)
takte(w, uhr, 10)
t = api.texte["E100"].split("\n")
SOLL_B = [R0, "Röntgen des linken Fußes in 2 Ebenen:", BEF_B, ERG_B, "IB Lab (FROG):"] + FROG_BT["stellung"] + [
    "Geringgradiger Hallux valgus links.", "Metatarsus primus varus links.", "Digitus quintus varus links.",
    # senf-sm-ibl-block-doppelt-n1 (Peter 16.12.2026, RH 41): die Sätze stehen schon im Block „IB Lab (FROG):“ → keine
    # zusätzliche „⚠ Prüfen: FROG meldet … – im Senf nicht genannt“-Zeile mehr
    "Vergleich: Voraufnahme vor ca. 6,5 J (nur seitlich, nicht direkt vergleichbar)", R1]
check("B1 SpeechMagic-Fenster = Soll RH 115: FROG mit Überschrift + Punkt im Rahmen, Vergleich nur in EINER Zeile, "
      "⚠ für die nicht genannten Fehlstellungen, keine Leerzeile", t == SOLL_B, "\n".join(t))
check("B2 … fremde Region (LWS) und „nicht vergleichbar“ nie im Befundtext",
      "LWS" not in api.texte["E100"] and sum("vergleichbar" in z for z in t) == 1
      and sum(z.startswith("Vergleich") for z in t) == 1)
fz, ft = S.anzeige(SENF_B)
check("B3 Senf-Feld (KaiScribe): dieselbe Vergleichszeile, kein Meta-Satz im Befund, die FROG-Zeile steht da → keine "
      "doppelte ⚠-Zeile, keine Leerzeile vor dem Vergleich", "(nur seitlich, nicht direkt vergleichbar)" in ft
      and "LWS" not in ft and "Metatarsus primus varus links" in ft and "FROG meldet" not in ft
      and "nicht genannt" not in ft and "\n\nRH 115 · Vergleich" not in ft, ft)
check("B4 Vergleich-Meta ohne Vergleichszeile → neue Zeile „Vergleich: Voraufnahme nicht direkt vergleichbar“",
      S.vergleich_meta(["RH 1 · fuss · Befund: Arthrose. Nicht mit der Voraufnahme vergleichbar."])
      == ["RH 1 · fuss · Befund: Arthrose.", "Vergleich: Voraufnahme nicht direkt vergleichbar"]
      and S.vergleich_meta(["RH 1 · fuss · Befund: Im Vergleich zur Voraufnahme progrediente Arthrose."])
      == ["RH 1 · fuss · Befund: Im Vergleich zur Voraufnahme progrediente Arthrose."])
check("B5 Satz-Trennung: Klammern und „bzw.“/„ca.“ trennen nie",
      S.saetze_teilen("A ist da (dort nur seitlich bzw. LWS). B ca. 5 mm. C.")
      == ["A ist da (dort nur seitlich bzw. LWS).", "B ca. 5 mm.", "C."])
check("B6 Senf nennt die Region gar nicht (Knie-Senf, FROG-Ablage) → keine FROG-⚠-Zeile",
      not any("FROG meldet" in z for z in S.abgleich_klar(["RH 1 · knie · Erguss"], {"eintraege": [
          {"id": "f_1", "untersuchung": "knie", "status": "fertig"}]}, {"frog": ["Pes cavus links"]})))

# ───────────────────────── C: RH 107 Ganzbein Kind ─────────────────────────
NR_C = "20991215107"
ALTER = "IB Lab LAMA: Hinweis des Herstellers – Vorsicht: Das Patientenalter liegt außerhalb der vorgesehenen Altersgrenze."
ibl_ablegen(NR_C, "lama", ["Mechanische Achsabweichung (MAD, varisch laut IB Lab) rechts 12,2 mm (IB Lab LAMA)."],
            ["Regelrechte Beinachse rechts (MAD 12,2 mm).",
             "HKA = Hüft-Knie-Sprunggelenk-Winkel, MAD = mechanische Achsabweichung (Mikulicz-Linie/Traglinie des "
             "Ganzbeines). Weitere Winkelmessungen sind den KI-Auswertungsbildern im PACS zu entnehmen."],
            hinweise=["IB Lab LAMA: Hinweis des Herstellers – Hinweis: Diese Analyse wurde unter Verwendung von künstlicher "
                      "Intelligenz durchgeführt.", ALTER])
zc = M.ibl_zeilen(M.ibl_bausteine_lesen(ABL, NR_C))
check("C1 LAMA außerhalb der Altersgrenze → kein Ergebnissatz, nur „IB Lab LAMA: Patientenalter außerhalb der "
      "Herstellergrenze – Messwerte nur orientierend.“",
      zc and zc[0][1] == ["IB Lab (LAMA):", "IB Lab LAMA: Patientenalter außerhalb der Herstellergrenze – Messwerte nur "
                                            "orientierend."], zc)
b = I.aus_liste([{"accno": NR_C + "1", "modul": "lama", "name": "LAMA", "seiten": ["rechts"], "befundteil": [],
                  "ergebnis": ["Regelrechte Beinachse rechts (MAD 12,2 mm)."], "hinweise": [ALTER]}])[0]
check("C2 … auch im KaiScribe-Gerüst (ibl_bausteine): Ergebnis = nur der Hinweis, Messwerte bleiben",
      b.ergebnis == ["IB Lab LAMA: Patientenalter außerhalb der Herstellergrenze – Messwerte nur orientierend."], b.ergebnis)
b2 = I.aus_liste([{"accno": NR_C + "1", "modul": "frog", "name": "FROG", "seiten": ["links"], "befundteil": [],
                   "ergebnis": ["Pes planus links."],
                   "hinweise": ["IB Lab FROG: Hinweis des Herstellers – Abbildung nicht für diagnostische Zwecke.",
                                "IB Lab FROG: Hinweis des Herstellers – Hinweis: Diese Analyse wurde unter Verwendung von "
                                "künstlicher Intelligenz durchgeführt."]}])[0]
check("C3 allgemeine Hersteller-Hinweise (KI-Hinweis, „nicht für diagnostische Zwecke“) sind KEIN Ausschluss",
      b2.ergebnis == ["Pes planus links."], b2.ergebnis)
NR_C2 = "20991215108"
ibl_ablegen(NR_C2, "lama", [], ["Varusfehlstellung rechts (MAD 21,4 mm)."])
zc2 = M.ibl_zeilen(M.ibl_bausteine_lesen(ABL, NR_C2))
check("C4 Seite geht beim Einfügen nie verloren („rechts“ bleibt wörtlich)",
      zc2 and "Varusfehlstellung rechts (MAD 21,4 mm)." in zc2[0][1], zc2)

# RH 107: SpeechMagic schreibt beim Erkennen das Feld neu (Senf weg, Diktat nur länger) → erneut einfügen
SENF_C = {"v": 1, "nr": NR_C2, "status": "fertig", "zeit": "2026-12-15T13:09:56", "befund": "unauffaellig",
          "zeilen": ["RH 107 · uex1 · unauffällig (ohne Voraufnahme)"], "weitere_laufen": False,
          "eintraege": [{"id": "f_107", "status": "fertig", "art": "Röntgen", "untersuchung": "uex1",
                         "titel": {"uex1": "Ganzbeinaufnahme im Stand"}, "befund": "unauffaellig", "zeilen": []}]}
w, api, uhr, logs, warn, box = waechter(SENF_C, ibl=False)
takte(w, uhr, 1)
oeffnen(api, uhr, NR_C2, "Ganzbein")
takte(w, uhr, 16)                                   # eingefügt, 3-s-Kontrolle bestanden
n1 = len(api.aufrufe)
api.texte["E100"] = "Ganzbeinaufnahme"             # SpeechMagic hat das Feld beim Erkennen neu geschrieben
takte(w, uhr, 40)
check("C5 RH 107: Senf von SpeechMagic überschrieben (Diktat nur weitergeschrieben) → erneut eingefügt, genau einmal",
      n1 == 1 and len(api.aufrufe) == 2 and api.texte["E100"].count("Ganzbeinaufnahme im Stand: unauffällig") == 1
      and any("SpeechMagic hat beim Erkennen überschrieben" in l for l in logs), (api.texte["E100"], logs[-5:]))

# ───────────────────────── D: RH 164 Mammo, Nachtrag v2 ─────────────────────────
NR_D = "20991215164"
V1 = {"v": 1, "nr": NR_D, "status": "fertig", "zeit": "2026-12-15T16:34:05", "befund": "unauffaellig",
      "zeilen": ["RH 164 · Mammo · unauffällig (Vergleich: Voraufnahme vor 2 J)"], "weitere_laufen": False,
      "eintraege": [{"id": "f_164", "status": "fertig", "art": "Mammo", "untersuchung": "Mammo", "befund": "unauffaellig",
                     "zeilen": ["RH 164 · Mammo · unauffällig (Vergleich: Voraufnahme vor 2 J)"]}]}
VARA = "Vara: suspekt (Score 84/100), Herd re., Dichte ACR c (Senf: unauffällig)"
V2 = dict(V1, v=2, befund="auffaellig", zeilen=[VARA], senf_befund="unauffaellig",
          eintraege=V1["eintraege"] + [{"id": "a_164", "status": "fertig", "art": "Abgleich", "befund": "", "zeilen": [VARA],
                                        "abgleich": [{"art": "vara", "modul": "vara", "text": VARA, "score": 84}]}])
WARN_D = "⚠ Vara suspekt 84/100 re. – Nachtrag"   # senf-rahmen-ohne-wort-n1: ohne „Senf“
VARA_SM = M._senf.ohne_senf_wort(VARA)
check("D1 Warnzeile: Vara ≥ 76 → „⚠ Vara suspekt 84/100 re. – Senf-Nachtrag“; Vara 50 → keine",
      M.nachtrag_warnung([VARA], "unauffaellig", V2) == WARN_D
      and M.nachtrag_warnung(["Vara: neutral (Score 50/100)"], "auffaellig", dict(V2, befund="auffaellig")) is None)
check("D2 Senf erst unauffällig, Nachtrag auffällig (IB Lab/Rho) → „⚠ Senf-Nachtrag: jetzt auffällig – …“",
      M.nachtrag_warnung(["Rho: Score 8/10"], "unauffaellig", {"befund": "auffaellig"})
      == "⚠ Nachtrag: jetzt auffällig – Rho: Score 8/10")

# D3: v1 eingefügt, Arzt diktiert weiter, v2 kommt – Einfügen in den Rahmen scheitert („Text weicht ab“) → Block am Ende
w, api, uhr, logs, warn, box = waechter(V1, {"vor_weicht_ab": True}, ibl=False)
takte(w, uhr, 1)
oeffnen(api, uhr, NR_D, "Mammographie beidseits.\n")
takte(w, uhr, 10)
api.texte["E100"] = api.texte["E100"].replace("Mammographie beidseits.\n", "Mammographie beidseits. Diktat weiter.\n")
box["d"] = V2
takte(w, uhr, 50, 1.0)
t = api.texte["E100"].split("\n")
check("D3 RH 164: Nachtrag passt nicht in den Rahmen (Text weicht ab) → eigener Block am Ende mit ⚠-Zeile, im selben "
      "Versuch, nie still",
      t[-5:] == [RN, WARN_D, "Vara:", VARA_SM, R1] and t.count(R0) == 1 + (RN == R0) and api.texte["E100"].count(VARA_SM) == 1
      and any("Nachtrag passt nicht in den Senf-Rahmen (Text weicht ab)" in l for l in logs)
      and not any("NICHT eingefügt" in l for l in logs) and warn == [], ("\n".join(t), logs[-6:]))
check("D4 … Log nennt die ⚠-Zeile beim Nachtrag", any("Senf Abgleich später (v2)" in l and WARN_D in l for l in logs),
      logs)

# D5: Text geändert, erster Rahmen weg (Übernehmen) → Nachtrag am Ende als eigener Block
w, api, uhr, logs, warn, box = waechter(V1, ibl=False)
takte(w, uhr, 1)
oeffnen(api, uhr, NR_D, "Mammographie beidseits.\n")
takte(w, uhr, 10)
w.uebernehmen_anfordern()
takte(w, uhr, 2)
api.texte["E100"] += "\nArzt diktiert weiter."
box["d"] = V2
takte(w, uhr, 50, 1.0)
t = api.texte["E100"].split("\n")
check("D5 Text geändert, Rahmen übernommen → Nachtrag als eigener Block „Senf (Nachtrag)“ ans Ende, nie ins Diktat",
      t[-5:] == [RN, WARN_D, "Vara:", VARA_SM, R1] and "Arzt diktiert weiter." in t and t.index("Arzt diktiert weiter.") < t.index(RN),
      "\n".join(t))
check("D6 Übernehmen erkennt auch den Nachtrag-Rahmen (nur Rahmenzeilen weg, Inhalt bleibt)",
      M.ohne_marken("\r\n".join([RN, WARN_D, VARA, R1])) == WARN_D + "\r\n" + VARA
      and M.ist_rahmen(RN) and M.hat_senf(RN))

# D7: Zwischenablage dauerhaft belegt → Diktat zu mit offenem auffälligem Nachtrag → Warnung + Log
w, api, uhr, logs, warn, box = waechter(V1, ibl=False)
takte(w, uhr, 1)
oeffnen(api, uhr, NR_D, "Mammographie beidseits.\n")
takte(w, uhr, 10)
api.belegt = True
box["d"] = V2
takte(w, uhr, 40, 1.0)
api.wins = []
takte(w, uhr, 10)
check("D7 Nachtrag geht gar nicht (Zwischenablage belegt), Diktat zu → Warnung mit der ⚠-Zeile + Log, nie still",
      len(warn) == 1 and WARN_D in warn[0][1] and warn[0][0] == NR_D
      and any("auffälliger Senf-Nachtrag NICHT eingefügt" in l for l in logs), (warn, logs[-4:]))

print(f"\n{'ALLE GRÜN' if not fails else f'{fails} FEHLER'}")
sys.exit(1 if fails else 0)
