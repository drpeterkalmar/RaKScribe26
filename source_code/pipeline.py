"""Befund-Pipeline der EXE ohne Oberfläche (Umbau Schritte 5 + 15) — ohne Windows/Tk importierbar und testbar.

befund_aus_diktat(diktat, ctx): Fehlhör-Liste → Regionen-Trenner → je Region Normalbefund-Bypass ODER LLM
(Gen-Prompt aus radiology_prompt.txt + Vorlage) → Nachbearbeitung (## Befund sichern, Ergebnis nummerieren)
→ Regionen zusammenfügen. Die Oberfläche (RaKScribe.py) und die Test-/Messkette (prod_pipeline.exe_kette)
rufen DIESELBE Funktion; nur der LLM-Aufruf wird übergeben (ctx.llm).
Tests: tests/offline/test_pipeline_exe.py, tests/offline/test_regionen.py.
v3.13.0: mit IB-Lab-Bausteinen (ctx.ibl) danach ibl_anwenden() — Messwerte wörtlich, ohne KI (ibl_bausteine.py).
"""
import dataclasses
import re
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import Any, Callable, List, Optional

import bausteine as bs
import befund_regeln as br
import befundfeld as bf
import cas_vorlagen as cv
import detect
import gemini
import ibl_bausteine as iblb
import llm_anbieter as la
import nervensono as ns
import normalbypass as nb
import normalgeruest as ng
import phlebo
import protokoll
import rho_auto as ra
import schluckakt as sk
import voruntersuchung as vbf

ORDI_BAUSTEINE = bs.laden()  # v3.3 (Peter 06.10.): gebündelt, keine Extradatei

FEHLTEXT = "Befund für Region {region} konnte nicht erstellt werden — bitte erneut diktieren."


def region_name(segment):
    """Kurzname eines Diktat-Segments für Hinweise: erster Satz (z. B. „Ellbogen rechts“), höchstens 40 Zeichen.
    Satzende auch gesprochen („Punkt“, „neue Zeile“, „Absatz“) — so kommt es aus chirp_3."""
    erster = re.split(r"[.:;,\n]|(?<!\w)(?:punkt|neue\s+zeile|neuzeile|absatz)(?!\w)", (segment or "").strip(),
                      maxsplit=1, flags=re.I)[0].strip()
    return erster[:40].strip() or "?"


def assemble_regions(segmente, teile, ist_vollstaendig):
    """Mehr-Regionen-Befund zusammensetzen (Gutachten P2-6). teile[i] = Befundtext oder Exception (bzw. None).
    Gescheiterte/unvollständige Regionen stehen als Hinweistext an ihrer Stelle, fertige Befunde bleiben sichtbar.
    Rückgabe: (report, [Namen der gescheiterten Regionen]) — report wird bei Fehlern NIE eingefügt."""
    bloecke, fehler = [], []
    for seg, teil in zip(segmente, teile):
        if isinstance(teil, str) and ist_vollstaendig(teil):
            bloecke.append(teil)
        else:
            name = region_name(seg)
            fehler.append(name)
            bloecke.append(FEHLTEXT.format(region=name))
    return br.befunde_zusammenfuegen(bloecke), fehler


@dataclass
class Kontext:
    templates: dict                              # templates.json
    display_names: list                          # für den Normalbefund-Bypass
    prompt: str                                  # Gen-Prompt (radiology_prompt.txt, mit Versionsmarker)
    llm: Callable[[str], str]                    # Gen-Prompt → Rohbefund (Gemini/OpenAI); wirft bei Fehler
    misheard: Optional[Callable[[str], str]] = None   # deterministische Fehlhör-Korrektur (mode 'auto')
    hinweise: str = ""                           # <stt_hinweise> (Fehlhör-Liste, mode 'llm')
    hint_pruefung: Optional[Callable[[str], list]] = None  # kaiscribe-fehlhoer-lernen-n1: mode 'hint' → rote Prüfzeilen
    beispiele: Optional[Callable[[str], str]] = None  # RAG-Beispiele je Segment (Standard aus)
    log: Callable[..., Any] = print
    ausnahme_log: Optional[Callable[[str], Any]] = None  # wird IM except-Block gerufen (Traceback)
    protokoll: Optional[list] = None             # Mess-Harness: je Segment {segment, template, roh}
    bausteine: Optional[dict] = None             # v3.3: Ordi-Textbausteine (Standard: gebündelte ordi_bausteine.json)
    korrektur: Optional[Callable[[str], str]] = None  # v3.4: Call 0 (korrektur.py) — nur im Nur-Text-Modus
    cas: Optional[cv.CasHinweis] = None          # v3.12.0: CAS-Leistungen des Auftrags (Vorrang-Hinweis); None = wie bisher
    ibl: Optional[iblb.IblKontext] = None         # v3.13.0: IB-Lab-Bausteine des Auftrags (nach der KI einsetzen); None = wie bisher
    umbau: str = ""                               # 3.19.16 Restructure: <umbau>-Hinweis (befundfeld.umbau_block); "" = wie bisher
    umbau_weg: tuple = ()                         # 3.19.16 Restructure: vorher gestrichene Normalsätze (vor den Wächtern raus)
    # kaiscribe-vorbefund-datum-mammo-n1 (Georg 11.12.2026): Vorbefund der Brücke {nr, datum, untersuchung, text, …} und
    # die CAS-Leistungen im Brücken-Format → Datum der Voruntersuchung / Mammo aus dem Vorbefund (nach der KI, nie an sie)
    vorbefund: Optional[dict] = None
    leistungen: Optional[list] = None
    vorbefund_mammo: bool = True                  # Mammo-Übernahme (Teil 2) – aus für kp (Peters Mammo-Maske)
    # kaiscribe-geruest-unauffaellig-plaza-n1 (Georg 11.12.2026): „Rest unauffällig“ → nicht diktierte CAS-Untersuchungen
    # bekommen ihren Normalbefund statt Streichen + Prüfzeile (normalgeruest.rest_ergaenzen); gesetzt nur vom Befehl
    rest_normal: bool = False
    # kaiscribe-rho-immer-automatisch-n1: Rho-Score mit erfüllter Rho-Regel (rho_auto.score_fuer); None = kein Text von selbst
    rho_auto: Optional[int] = None
    # kaiscribe-nervensono-n1: Arzt-Kürzel des Auftrags (Schalter NERVENSONO je Arzt); "" = unbekannt
    kuerzel: str = ""


@dataclass
class Ergebnis:
    raw: str = ""                                # Diktat nach Fehlhör-Korrektur
    report: str = ""
    fehler: List[str] = field(default_factory=list)       # gescheiterte Regionen (Mehr-Regionen-Diktat)
    ausnahmen: List[Exception] = field(default_factory=list)
    segmente: List[str] = field(default_factory=list)
    leer: bool = False                           # kein Text diktiert
    cas_hinweise: List[str] = field(default_factory=list)  # v3.12.0: „LWS laut CAS, nicht diktiert“ usw. (nur Anzeige)
    vorlagen: List[str] = field(default_factory=list)      # v3.12.0: gewählte Vorlage je Abschnitt (nur mit CAS)
    ibl: Optional[iblb.Einsatz] = None            # v3.13.0: eingesetzte IB-Lab-Zeilen + Hinweise (nur mit Bausteinen)
    ohne_ki: str = ""                            # ohne-gemini-n1: KI zweimal nicht verfügbar → Grund-Kategorie (report = Diktat)
    # kaiscribe-geruest-unauffaellig-plaza-n1: Sprachbefehl (alles | rest | nicht_durchgefuehrt), Team-Hinweise (Tagesliste,
    # z. B. „Leistung bitte stornieren“) und der Befund VOR Ergebnis (b) (je Untersuchung ein Ergebnis – für Merge-Schritte)
    befehl: str = ""
    team: List[str] = field(default_factory=list)
    teile_report: str = ""

    @property
    def vollstaendig(self):
        return not self.fehler and gemini.report_complete(self.report)


def ist_normalbefund(raw, template_key, display_names):
    """Bypass ohne LLM nur bei REINEM Normalbefund (nur Untersuchung + Normal-Worte, v3.2 Peter 05.10.)
    UND erkannter Region — jedes weitere Wort ("sonst", Pathologie, Beschreibung) → LLM."""
    return nb.is_pure_normal_finding(raw, display_names) and template_key != "allgemein"


def bypass_befund(raw, template_data, seite=None, erzwingen=False):
    """Normalbefund direkt aus der Vorlage. v3.2 (Peter 05.10.): Ergebnis = Normal-Ergebnis der Untersuchung
    (+ Seite) — NIE das Diktat abschreiben; v3.2.2: CSA-Platzhalter raus (nachbearbeiten).
    v3.12.0: seite = Seite der passenden CAS-Leistung — nur, wenn das Diktat selbst keine nennt.
    v3.15.4: erzwingen = CAS-Leistung beidseits → „beidseits“, auch wenn das Diktat eine Seite nennt."""
    if erzwingen and seite:
        raw_ohne = " ".join(re.sub(r"(?<!\w)(?:rechts|links|re\.|li\.)(?!\w)", " ", raw, flags=re.I).split())
        mit_seite = f"{raw_ohne} {seite}"
    else:
        mit_seite = raw if (not seite or br.diktierte_seite(raw)) else f"{raw} {seite}"
    ergebnis = br.ergebnis_mit_seite(template_data.get('ergebnis', ''), mit_seite)
    tpl_lines = template_data['body'].split('\n')
    tpl_title = br.titel_mit_seite(detect.derive_untersuchungs_titel(raw, tpl_lines[0].strip().rstrip(':')), mit_seite)
    tpl_body = '\n'.join(tpl_lines[1:])
    return br.isg_zahl(f"## {tpl_title}\n\n## Befund\n{tpl_body}\n\n## Ergebnis\n{ergebnis}")


def gen_prompt(raw, template_data, prompt, hinweise="", beispiele="", cas_block="", ibl_block=""):
    """Gen-Prompt für EIN Segment (wie bisher in RaKScribe.py _befund_fuer_segment). v3.12.0: cas_block =
    <cas_untersuchungen> (nur mit CAS-Leistungen; leer = Prompt bit-gleich wie bisher). v3.13.0: ibl_block =
    <ibl_messwerte> (nur mit IB-Lab-Bausteinen zur Region des Abschnitts; leer = bit-gleich)."""
    p_full = br.strip_prompt_marker(prompt)
    p_full = p_full.replace('{roh_text}', raw)
    p_full = p_full.replace('{template_body}', template_data['body'])
    p_full = p_full.replace('{region_name}', template_data['display_name'])
    # v2.10.13 (K3-Review Befund 2/3): Der LLM-Pfad bekommt die KANONISCHE Bezeichnung (display_name, inkl.
    # "(Allgemein)"), damit die "(Allgemein)"-Ausnahme im Gen-Prompt ECHT feuern kann — bei pathologischen
    # (Allgemein)-Diktaten leitet das LLM die Überschrift aus dem Diktat ab. Der Bypass-Pfad bleibt bei derive.
    p_full = p_full + "\n<untersuchung>" + template_data['display_name'] + "</untersuchung>\n"
    # v3.2 (Peter 05.10.): Normal-Ergebnis der Untersuchung — fürs Ergebnis, wenn das Diktat keine Pathologie nennt
    p_full = p_full + "<normal_ergebnis>" + (template_data.get('ergebnis') or "Unauffälliger Befund.") + "</normal_ergebnis>\n"
    if cas_block:
        p_full = p_full + cas_block + "\n"
    if ibl_block:
        p_full = p_full + ibl_block + "\n"
    if hinweise:  # v3.1: kontextabhängige Verhörer (mode 'llm') als Hinweis für Gemini
        p_full = p_full + hinweise + "\n"
    if "{examples}" in p_full:
        return p_full.replace("{examples}", beispiele)
    return p_full + "\n\n" + beispiele


def befund_fuer_segment(seg, ctx, wahl=None):
    """Ein Befund für EIN Segment; v3.9.0 (Georg 13.10.): Rho-Auslöser raus aus dem Diktat, Rho-Baustein danach rein.
    v3.12.0: wahl = Vorlagenwahl mit CAS-Hinweis (cas_vorlagen.Wahl) oder None (= Erkennung wie bisher)."""
    seg_ohne, score, rho = br.rho_erkennen(seg)
    if not rho:
        return _befund_fuer_segment(seg, ctx, wahl)
    ctx.log(f"[RHO] Textbaustein (Score {score or '–'})")
    return br.rho_einfuegen(_befund_fuer_segment(seg_ohne, ctx, wahl), score)


def _befund_fuer_segment(seg, ctx, wahl=None):
    """Ein Befund (## Titel / ## Befund / ## Ergebnis) für EIN Diktat-Segment = eine Region.
    Schluckakt/Breischluck (kaiscribe-schluckakt-frei-n1, Georg 29.12.2026): sicher verstandene Pathologien stehen als
    freigegebener Satz der Bibliothek da; die KI bekommt nur den Rest (bleibt nichts übrig: Vorlage ohne KI)."""
    if ctx.umbau or not sk.aktiv() or not sk.kandidat([seg]):
        return _befund_kern(seg, ctx, wahl)
    if bs.befund_baustein(seg, ORDI_BAUSTEINE if ctx.bausteine is None else ctx.bausteine)[0]:
        return _befund_kern(seg, ctx, wahl)
    key = wahl.vorlage if wahl is not None else detect.detect_template(seg, ctx.templates)
    vorlage = ctx.templates.get(key)
    if not vorlage or not sk.zustaendig(vorlage["body"].split("\n")[0]):
        return _befund_kern(seg, ctx, wahl)
    g = sk.lesen([seg])[0]
    treffer = [t for t in g["treffer"] if not t.get("doppelt")]
    if not treffer:
        return _befund_kern(seg, ctx, wahl)
    # nur noch der Untersuchungsname (oder „sonst unauffällig“) übrig → Vorlage ohne KI
    name = set(re.findall(r"\w+", (vorlage["display_name"] + " schluckakt schluckaktes videoschluckakt videokinematographie videokinematografie "
                                   "breischluck ösophagusbreischluck ösophagus oesophagus röntgen durchleuchtung des der befund punkt").lower()))
    leer = set(re.findall(r"\w+", g["rest"].lower())) <= name or ist_normalbefund(g["rest"], key, ctx.display_names)
    out = _befund_kern(g["rest"], ctx, wahl, key=key, nur_vorlage=leer)
    ctx.log(f"[SCHLUCKAKT] {len(treffer)} Satz/Sätze aus der Bibliothek: " + ", ".join(t["id"] for t in treffer)
            + (" (ohne KI)" if leer else "") + "".join(" · " + z for z in sk.pruefzeilen(treffer)))
    return br.ergebnis_nummerieren("\n".join(sk.in_abschnitt(out.split("\n"), treffer)))


def _befund_kern(seg, ctx, wahl=None, key=None, nur_vorlage=False):
    """key/nur_vorlage nur vom Schluckakt: Vorlage steht schon fest bzw. Normalbefund ohne KI."""
    bausteine = ORDI_BAUSTEINE if ctx.bausteine is None else ctx.bausteine
    b_key, b_rest = bs.befund_baustein(seg, bausteine)
    if b_key:  # v3.3 (Peter 06.10.): „Baustein Mammo 1“ → Ordi-Textbaustein statt Vorlage
        template_key = "baustein:" + b_key
        woertlich = bs.nur_baustein(b_rest)
        if woertlich:
            ctx.log(f"[BAUSTEIN] '{b_key}' wörtlich (ohne KI).")
            roh = bs.bericht(b_key, bausteine, seg)
        else:
            template_data = bs.vorlage(b_key, bausteine, seg)
            beispiele = ctx.beispiele(seg) if ctx.beispiele else ""
            hinweise = (ctx.hinweise + "\n" if ctx.hinweise else "") + bs.KI_HINWEIS.format(key=b_key)
            wid_block = br.widerspruch_prompt(br.widerspruch_befunde(seg), template_data["body"])   # v3.15.5
            if wid_block:
                beispiele = wid_block + ("\n" + beispiele if beispiele else "")
            roh = ctx.llm(gen_prompt(seg, template_data, ctx.prompt, hinweise, beispiele, _cas_block(ctx)))
        if ctx.protokoll is not None:
            ctx.protokoll.append({"segment": seg, "template": template_key, "roh": roh})
        out = br.nachbearbeiten(roh, nummerieren=not woertlich)  # v3.7.2: wörtlich = Layout der Ordi unverändert
        if woertlich:
            return out
        out = br.widersprueche_bereinigen(out, seg)[0]                                    # v3.15.5
        out = br.kurzsaetze_sichern(br.abschnitte_bereinigen(out, seg, ctx.templates)[0], seg)[0]   # v3.18.13, v3.16.6
        return _grundregeln(_kl_waechter(out, seg, template_key, ctx), seg, ctx)
    template_key = key or (wahl.vorlage if wahl is not None else detect.detect_template(seg, ctx.templates))
    template_data = ctx.templates.get(template_key) or ctx.templates["allgemein"]  # templates.json enthält „allgemein“
    bds = cv.beidseits(wahl)   # v3.15.4 (Peter 15.10.): CAS-Leistung beidseits → Befund IMMER beidseitig
    # kaiscribe-geruest-unauffaellig-plaza-n1: Abschnitt per Befehl „Alles/Rest unauffällig“ = Normalbefund ohne KI
    normal = (nur_vorlage or ist_normalbefund(seg, template_key, ctx.display_names) or (wahl is not None and wahl.art == ng.NORMAL_ART)) \
        and not ctx.umbau   # Restructure: immer KI
    if normal:
        ctx.log(f"[BYPASS] Normalbefund erkannt: {protokoll.diktat(seg)}. Generiere direkt aus Template '{template_key}'.")
        # v3.15.4: Seite aus CAS nur für paarige Regionen (Wirbelsäule/Becken/Thorax/Schädel nie „beidseits“)
        seite = (wahl.leistung.seite if (wahl is not None and wahl.leistung is not None
                                         and wahl.leistung.regionen & cv.PAARIG) else None)
        roh = bypass_befund(seg, template_data, seite, erzwingen=bds)
    else:
        beispiele = ctx.beispiele(seg) if ctx.beispiele else ""
        cas_block = _cas_block(ctx) + ("\n" + cv.beidseits_block(wahl) if bds else "")
        if template_key in cv.PHLEBO.values():   # kaiscribe-phlebo-vorlage-n1: Seiten-Abschnitte + KM laut Diktat
            cas_block = (cas_block + "\n" if cas_block else "") + cv.phlebo_block(template_key, seg)
        # v3.15.5 (Peter 15.10.): diktierte umschriebene Befunde + die widersprechenden Normalsätze der Vorlage — an der
        # Stelle {examples} wie in der Web-App (pipeline.ts)
        wid_block = br.widerspruch_prompt(br.widerspruch_befunde(seg), template_data["body"])
        if wid_block:
            beispiele = wid_block + ("\n" + beispiele if beispiele else "")
        if ctx.umbau:   # 3.19.16 Restructure: Vorrang-Hinweis an derselben Stelle wie <widersprueche> (Web gleich)
            beispiele = ctx.umbau + ("\n" + beispiele if beispiele else "")
        roh = ctx.llm(gen_prompt(seg, template_data, ctx.prompt, ctx.hinweise, beispiele, cas_block,
                                 _ibl_block(seg, template_key, ctx)))
    if ctx.protokoll is not None:
        ctx.protokoll.append({"segment": seg, "template": template_key, "roh": roh})
    # v3.2: '## Befund' sichern + Ergebnis deterministisch nummerieren (einzelner Normalbefund-Satz unnummeriert)
    out = br.nachbearbeiten(roh)
    if ctx.umbau_weg:   # 3.19.16: gestrichene Normalsätze nicht wörtlich zurück (sonst machte der Wächter „Im Übrigen …“)
        out = bf.streichen(out, ctx.umbau_weg)
    if template_key in (KOMBI_BECKEN_HUEFTE, KOMBI_PROTHESE):   # Kanban #566: KI liefert trotz Kombi zwei Titel →
        out = _kombi_ein_titel(out, seg, template_key, wahl, ctx)  # vor allen Wächtern zu EINEM Teil
    out, koala = _koala_frueh(out, seg, template_key, ctx)   # 18.11.2026: KOALA-Kniebefund vor den Wächtern
    # standardbefunde-ruecklauf-n2 (Georg 15.12.2026): auffällige Fuß-Winkelmessung diktiert → Stellungs-/Gewölbesatz weg
    out, fw = br.fuss_winkel_streichen(out, seg, ng.fuss_gelenkwinkel_an(getattr(ctx, "kuerzel", None)))
    if fw:
        ctx.log(f"[FUSS-WINKEL] {len(fw)} Vorlagensatz/-sätze gestrichen (Diktat: {br.fuss_winkel_befund(seg)})")
    # v3.15.5: übrig gebliebene widersprechende Normalsätze → „Im Übrigen …“, Befund/Ergebnis nennen den Befund
    out, aend = br.widersprueche_bereinigen(out, seg)
    if aend:
        ctx.log(f"[WIDERSPRUCH] {len(aend)} Korrektur(en) nach der KI: " + " · ".join(a[:50] for a in aend))
    # v3.18.13 (Peter 14.11.2026, #314): Abschnitt nennt selbst einen Befund ↔ Normalsatz daneben, fremder Vorlagensatz weg
    # (nicht beim Bypass: der ist die Vorlage selbst; Web gleich)
    if not normal:
        out, abschn = br.abschnitte_bereinigen(out, seg, ctx.templates)
        if abschn:
            ctx.log(f"[ABSCHNITT] {len(abschn)} Korrektur(en): " + " · ".join(a[:50] for a in abschn))
    # v3.16.6 (Peter 18.10.): diktierte Empfehlungs-/Einschränkungssätze, die der KI verloren gingen, wörtlich zurück
    out, kurz = br.kurzsaetze_sichern(out, seg)
    if kurz:
        ctx.log(f"[KURZSATZ] {len(kurz)} diktierte(r) Satz/Sätze ergänzt: " + " · ".join(k[:60] for k in kurz))
    if bds:
        ctx.log(f"[CAS] beidseits laut CAS ({wahl.leistung.kurz}): Überschrift „beidseits“")
        out = cv.report_beidseits(out)
    elif wahl is not None and wahl.leistung is not None and wahl.leistung.seite in ("rechts", "links") \
            and wahl.leistung.regionen & cv.PAARIG:
        # kaiscribe-ursula-2011-text-n1 (Ursula 20.11.2026, Punkt 6, RH 120): Seite der CAS-Leistung in die Überschrift,
        # wenn die KI sie weggelassen hat (eine diktierte bzw. vorhandene Seite bleibt; fehlt sie auch im CAS → Prüfzeile)
        neu = cv.report_seite(out, wahl.leistung.seite)
        if neu != out:
            ctx.log(f"[CAS] Seite laut CAS ({wahl.leistung.kurz}) in die Überschrift")
            out = neu
    out = br.isg_zahl(out)   # Georg 27.12.2026: Iliosakralgelenke (beide) bzw. Iliosakralgelenk <Seite> a.-p.
    if not normal:   # v3.18.4: Bypass (Vorlage ohne KI) braucht keinen K&L-Wächter
        seite = wahl.leistung.seite if (wahl is not None and wahl.leistung is not None) else ""
        out = _kl_waechter(out, seg, template_key, ctx, seite, behalten=koala)
    if template_key == KOMBI_BECKEN_HUEFTE and wahl is not None and wahl.leistung is not None \
            and wahl.leistung.seite in ("rechts", "links"):   # RH 49: Seite der Hüfte laut CAS in die Überschrift
        out = re.sub(r"(?m)^## Beckenübersicht und Hüfte(?: in 2 Ebenen)?[ \t]*$",
                     f"## Beckenübersicht und Hüfte {wahl.leistung.seite}", out)
    if template_key == KOMBI_PROTHESE and ((wahl is not None and wahl.art == "kombi") or _KOMBI_SIGNAL.search(seg[:140])):
        # Punkt 59: Kombi mit Prothese → „Becken sowie Hüftgelenk in 2 Ebenen <Seite> nach Hüft-TEP“ (Seite aus dem Diktat
        # am TEP-Wort, sonst CAS; nie geraten)
        m = _PROTHESE_DIKTAT.search(seg)
        seite = br.wid_seite(seg[max(0, m.start() - 50):m.end() + 30]) if m else ""
        seite = seite or (wahl.leistung.seite if wahl is not None and wahl.leistung is not None
                          and wahl.leistung.seite in ("rechts", "links") else "")
        out = re.sub(r"(?m)^## (?:Beckenübersicht|Becken a\.-p\. \(im Stand\)) mit einseitiger Hüftprothese[^\n]*$",
                     "## Becken sowie Hüftgelenk in 2 Ebenen" + (f" {seite}" if seite else "") + " nach Hüft-TEP", out, count=1)
    if template_key in cv.PHLEBO.values() and not normal:
        # kaiscribe-phlebo-bibliothek-an-n1 (Georg 14.12.2026 „Passt“): Wächter der Satz-Bibliothek nach der KI –
        # nicht betroffene Normalsätze je Seite (N2 getrennt in Poplitea/Femoralis), Pathologie nur auf ihrer Seite,
        # keine {…}-Reste, Stadium/Grad/Höhe/Größe nur wenn diktiert
        out, pw = phlebo.waechter(out, seg, beidseits=template_key == cv.PHLEBO["beidseits"])
        if pw:
            out = br.ergebnis_nummerieren(out)
            ctx.log(f"[PHLEBO] Wächter {len(pw)} Korrektur(en): " + " · ".join(a[:70] for a in pw))
    if template_key in cv.PHLEBO.values():
        # kaiscribe-phlebo-vorlage-n1 (Georg 11.12.2026): KM-Menge/Präparat laut Diktat, sonst Standard 50 + 50 ml
        out, km = br.phlebo_km(out, seg)
        if km:
            ctx.log("[PHLEBO] " + " · ".join(km))
    return _grundregeln(out, seg, ctx, ws_kurz=not normal)   # W47-Titel nur im KI-Weg (Bypass = Web)


def _grundregeln(out, diktat, ctx, ws_kurz=True):
    """kaiscribe-georg-2011-n1 (Georg 20.11.2026): Befund nie mit „Im Übrigen/Ansonsten“, widersprechende Normalsätze zu
    diktierter/KI-Pathologie weg, KI-Hinweise nie im Ergebnis, SI-Gelenksarthrose, Wirbelsäule ohne K&L (Sync: pipeline.ts)."""
    out, aend = br.grundregeln(out, diktat, ctx.templates, ws_kurz=ws_kurz)
    if aend:
        ctx.log(f"[GRUNDREGEL] {len(aend)} Korrektur(en): " + " · ".join(a[:50] for a in aend))
    return out


def _koala_frueh(out, seg, template_key, ctx):
    """18.11.2026 (Georg, kaiscribe-kl-tabelle-zurueck-n1): den KOALA-Kniebefund schon VOR den Wächtern einsetzen – sie
    würden sonst die Vorlagensätze, die KOALA ersetzt („Der Gelenkspalt ist allseits normal weit.“), mit „Im Übrigen …“
    angleichen. ibl_anwenden setzt danach nichts doppelt ein. → (report, eingesetzte Zeilen)."""
    if not ctx.ibl:
        return out, []
    reg = cv.regionen(cv.vorlagen_text(template_key, ctx.templates) + " " + region_name(seg))
    ko = [b for b in iblb.fuer_abschnitt(ctx.ibl.bausteine, reg) if b.modul == "koala"]
    if not ko:
        return out, []
    e = iblb.einsetzen(out, ko, diktat=seg, cas_leistungen=ctx.ibl.cas_leistungen, templates=ctx.templates)
    return e.report, [z for zs in e.eingesetzt.values() for z in zs]


def _kl_waechter(out, seg, template_key, ctx, seite="", behalten=()):
    """v3.18.4 (Peter 12.11.2026, RH 38): K&L-Grad nur aus Diktat oder IB-Lab-Baustein (passende Region + Seite) —
    nicht gedeckte Grade der KI weg bzw. auf den einzigen erlaubten Grad. Sync: pipeline.ts (ohne IB Lab)."""
    erlaubt = []
    if ctx.ibl:
        reg = cv.regionen(cv.vorlagen_text(template_key, ctx.templates) + " " + region_name(seg))
        erlaubt = iblb.kl_grade(iblb.fuer_abschnitt(ctx.ibl.bausteine, reg), seite or br.diktierte_seite(seg))
    out, aend = br.kl_bereinigen(out, seg, erlaubt)
    if aend:
        ctx.log("[K&L] " + " · ".join(aend))
    # v3.18.5 (Nachtrag RH 99): ohne diktierte Arthrose keine Arthrose-Diagnose im Ergebnis (HIPPO-Messwerte ≠ Arthrose)
    out, aend = br.arthrose_bereinigen(out, seg, behalten=behalten)   # behalten: KOALA-Punkte (IB Lab, nicht die KI)
    if aend:
        ctx.log("[ARTHROSE] " + " · ".join(a[:60] for a in aend))
    return out


def _cas_block(ctx):
    return cv.prompt_block(ctx.cas, ctx.templates) if ctx.cas else ""


def _ibl_block(seg, template_key, ctx):
    """v3.13.0: <ibl_messwerte> nur mit Bausteinen, deren Modul zur Region dieses Abschnitts passt."""
    if not ctx.ibl:
        return ""
    reg = cv.regionen(cv.vorlagen_text(template_key, ctx.templates) + " " + region_name(seg))
    return iblb.prompt_block(iblb.fuer_abschnitt(ctx.ibl.bausteine, reg),
                             (ctx.templates.get(template_key) or {}).get("body"), seg)


def ibl_anwenden(erg, ctx):
    """v3.13.0 (Peter 13.10.): IB-Lab-Bausteine NACH der KI deterministisch einsetzen (Messwerte 1:1) — nur mit
    Bausteinen und vollständigem Befund; Hinweise stehen in erg.ibl.hinweise (nur Anzeige)."""
    if not ctx.ibl or erg.fehler or not erg.report:
        return erg
    erg.ibl = iblb.einsetzen(erg.report, ctx.ibl.bausteine, segmente=erg.segmente, diktat=erg.raw,
                            cas_leistungen=ctx.ibl.cas_leistungen, templates=ctx.templates)
    # kaiscribe-georg-2011-n1: IB-Lab-Texte (HIPPO-Beckenschiefstand, SQUIRREL-Cobb) zählen wie diktierte Befunde
    # Punkt 9: „Anmerkung: …“-Block; Punkt 35: kein „Varisierung“ bei regelrechter LAMA-Achse
    erg.report = iblb.anmerkung_absetzen(iblb.lama_achsworte(_grundregeln(erg.ibl.report, "", ctx)))
    ctx.log("[IBL] eingesetzt: " + (", ".join(f"{m} → {t}" for m, t in erg.ibl.zuordnung.items()) or "nichts")
            + f" · {len(erg.ibl.zeilen)} Zeile(n) · {len(erg.ibl.hinweise)} Hinweis(e)")
    return erg


def cas_wahlen(segmente, ctx):
    """v3.12.0 (Peter 13.10.): mit CAS-Leistungen Abschnitte ggf. weiter teilen (gemischte Diktate) und je Abschnitt
    die Vorlage wählen (CAS = Vorrang-Hinweis). → (segmente, wahlen, hinweise). Ordi-Bausteine bleiben, wie sie sind."""
    erkennen = lambda t: detect.detect_template(t, ctx.templates)  # noqa: E731
    segmente = cv.aufteilen(segmente, ctx.cas, ctx.templates, erkennen)
    bausteine = ORDI_BAUSTEINE if ctx.bausteine is None else ctx.bausteine
    # kaiscribe-mehrfach-seitenlos-n1 (Georg 19.11.2026): mehrere CAS-Untersuchungen → Sätze nach Inhalt zuordnen
    # (Coxarthrose/Trochanter → Becken, Osteochondrose L5/S1 → LWS), Prüfzeilen bei unklaren/fremden Sätzen.
    # Ordi-Bausteine („Baustein Mammo 1“) bleiben unberührt.
    if any(bs.befund_baustein(br.rho_erkennen(s)[0], bausteine)[0] for s in segmente):
        leistungen, inhalt_hinweise = [None] * len(segmente), []
    else:
        segmente, leistungen, inhalt_hinweise = cv.inhalt_zuordnen(segmente, ctx.cas, ctx.templates, erkennen)
    wahlen = []
    for seg, ziel in zip(segmente, leistungen):
        ohne_rho = br.rho_erkennen(seg)[0]
        if bs.befund_baustein(ohne_rho, bausteine)[0]:
            wahlen.append(cv.Wahl("baustein", "baustein"))
            continue
        w = cv.wahl(ohne_rho, ctx.cas, ctx.templates, erkennen)
        # nach Inhalt gebildeter Abschnitt: Vorlage der CAS-Leistung – die des Diktats nur, wenn sein Satzanfang sie nennt
        # („Hüftgelenk links: …“), nicht wenn nur ein Befundwort (Coxarthrose) auf die Hüfte zeigt
        ss = cv.saetze(ohne_rho)
        if ziel is not None and (w.leistung is None or (w.leistung.vorlage or w.leistung.kurz) != (ziel.vorlage or ziel.kurz)
                                 or (w.vorlage != ziel.vorlage and not (ss and erkennen(cv.kopf(ss[0][1])) == w.vorlage
                                                                        and not br.has_pathology(cv.kopf(ss[0][1]))))):
            w = cv.Wahl(ziel.vorlage, "inhalt", ziel, w.erkannt)
        wahlen.append(w)
    segmente, wahlen, inhalt_hinweise = _becken_huefte_kombi(segmente, wahlen, inhalt_hinweise, ctx)
    segmente, wahlen, fo_log = cv.foramina_teilen(segmente, wahlen, ctx.cas)   # Kanban #938: „HWS-Foramina: …“
    hinweise = cv.hinweise(segmente, wahlen, ctx.cas, ctx.templates) + inhalt_hinweise + _strahl_hinweise(segmente, wahlen) \
        + _seite_hinweise(segmente, wahlen, ctx.ibl.bausteine if ctx.ibl else None)
    if inhalt_hinweise:   # Protokoll ohne Diktatinhalt (Umbau Schritt 23): nur die Zahl
        ctx.log(f"[CAS] {len(inhalt_hinweise)} Prüfzeile(n) zur Satz-Zuordnung")
    # kaiscribe-funktion-n1 (RH 97): Funktionsaufnahmen laut CAS → eigener Abschnitt nach HWS/LWS in 2 Ebenen
    segmente, wahlen, f_log = cv.funktion_ergaenzen(segmente, wahlen, ctx.cas, ctx.templates)
    if getattr(ctx, "rest_normal", False):   # kaiscribe-geruest-unauffaellig-plaza-n1: „Rest unauffällig“ → Normalbefund
        segmente, wahlen, hinweise, r_log = ng.rest_ergaenzen(segmente, wahlen, hinweise, ctx.cas, ctx.templates)
        f_log = f_log + r_log
    # kaiscribe-nicht-diktiert-streichen-n1 (Georg 26.11.2026, ersetzt die Regel vom 20.11.): nicht diktierte
    # CAS-Untersuchung → gestrichen + EINE rote Prüfzeile; nur ein reiner IB-Lab-Teil (Ganzbein/LAMA) behält seinen Befund
    segmente, wahlen, hinweise, n_log = cv.nicht_diktiert_ergaenzen(segmente, wahlen, hinweise, ctx.cas, ctx.templates,
                                                                    ctx.ibl.bausteine if ctx.ibl else None)
    # kaiscribe-ursula-2011-text-n1 (Punkt 6): auch ein nicht diktierter Teil ohne Seite (Ganzbein) → rote Prüfzeile
    hinweise += [h for h in _seite_hinweise(segmente, wahlen, ctx.ibl.bausteine if ctx.ibl else None) if h not in hinweise]
    for z in fo_log + f_log + n_log:
        ctx.log("[CAS] " + z)
    for i, w in enumerate(wahlen, 1):
        ctx.log(f"[CAS] Abschnitt {i}/{len(wahlen)}: Vorlage {w.vorlage} ({w.art}"
                + (f", Diktat allein: {w.erkannt}" if w.erkannt and w.erkannt != w.vorlage else "")
                + (f", CAS {w.leistung.kurz}" if w.leistung else "") + ")")
    return segmente, wahlen, hinweise


# kaiscribe-georg-2011-n1 (Georg 20.11.2026, Punkt 22, RH 93): CAS-Kürzel nur „Zehe“/„Finger“ ohne Nummer – fehlt die
# Nummer auch im Diktat, wird sie nie geraten: rote Prüfzeile
_STRAHL = re.compile(r"(?<![a-zäöüß])(?:dig(?:itus)?\.?\s*)?(?:i{1,3}|iv|v|[1-5])(?![a-zäöüß0-9])|daumen|großzeh|grosszeh|"
                     r"kleinzeh|zeigefinger|mittelfinger|ringfinger|kleinfinger|hallux|digitus", re.I)
STRAHL_FEHLT = "{name}: Nummer (I–V) nicht diktiert – bitte im Befund ergänzen (wird nicht geraten)"


SEITE_FEHLT = "{name}: Seite weder in der CAS-Leistung noch im Diktat – bitte prüfen (wird nicht geraten)"


def _ibl_eine_seite(l, bausteine):
    """kaiscribe-knie-ganzbein-n1 (Georg 11.12.2026, Übung RH57 „Untere Extrem.steh.Ganzaufn.1“ + LAMA rechts): ein
    IB-Lab-Baustein derselben Region mit Inhalt hat GENAU EINE Seite gemessen = Beleg aus dem Bild (nicht geraten)."""
    for b in bausteine or []:
        reg = b.regionen or set()
        seiten = {str(x).lower() for x in (b.seiten or [])}
        if reg & set(l.regionen) and len(seiten) == 1 and seiten <= {"rechts", "links"} and (b.befundteil or b.ergebnis):
            return True
    return False


def _seite_hinweise(segmente, wahlen, bausteine=None):
    """kaiscribe-schulter-ergebnis-n1 (Georg 23.11.2026, Punkt 55, RH 60): seitenlose CAS-Leistung einer paarigen Region
    (z. B. „Hüft-OP“) und keine Seite im Diktat → rote Prüfzeile (Bildkopf/Ausschluss nur mit Beleg, sonst nie raten).
    Beleg: IB Lab hat genau eine Seite gemessen (LAMA bei Ganzbein einseitig) → keine Zeile."""
    out = []
    for seg, w in zip(segmente, wahlen):
        l = w.leistung if w is not None else None
        if l is None or l.seite or not (l.regionen & cv.PAARIG) or br.diktierte_seite(seg) or w.art == "kombi":
            continue
        if _ibl_eine_seite(l, bausteine):
            continue
        h = SEITE_FEHLT.format(name=l.label)
        if h not in out:
            out.append(h)
    return out


def _strahl_hinweise(segmente, wahlen):
    out = []
    for seg, w in zip(segmente, wahlen):
        if w.vorlage in ("zehe_in_2_ebenen", "finger_in_2_ebenen") and not _STRAHL.search(br.rho_erkennen(seg)[0]):
            out.append(STRAHL_FEHLT.format(name="Zehe" if w.vorlage.startswith("zehe") else "Finger"))
    return out


KOMBI_BECKEN_HUEFTE = "beckenübersicht_und_hüfte"
KOMBI_PROTHESE = "beckenübersicht_mit_einseitiger_hüftprothese"
_BECKEN_FAMILIE = {"beckenübersicht_stehend", "hüftgelenk_in_2_ebenen", KOMBI_BECKEN_HUEFTE, "hüftprothese", KOMBI_PROTHESE,
                   "beckenübersicht_mit_beidseitiger_hüftprothese"}
# kaiscribe-schulter-ergebnis-n1 (Georg FINAL 23.11.2026, Punkt 59, RH 30): Kombibefund per DIKTAT – nennt der Arzt die
# Untersuchungen am Anfang in EINEM Titel verbunden („Beckenübersicht und Hüfte rechts“, „Becken und Hüftgelenk … nach
# Hüft-TEP“), wird es EIN Befund (Kombi-Vorlage, mit Prothese die Prothesen-Kombi), beide CAS-Leistungen gedeckt. Ohne das
# Signal bleiben getrennte Teile (nur CAS bü + Hüft-OP ist KEIN Signal). Weitere Kombis (HWS und BWS, Knie und Ganzbein)
# vorbereitet in KOMBI_LISTE, aktiv nur Becken + Hüfte.
KOMBI_LISTE = {"becken_huefte": {"aktiv": True,
                                 "signal": r"becken(?:übersicht)?(?:\s+[a-zäöüß]+){0,2}\s+(?:und|sowie|mit)\s+(?:der\s+|dem\s+|den\s+)?hüft"},
               "hws_bws": {"aktiv": False, "signal": r"(?:hws|halswirbelsäule)\s+(?:und|sowie)\s+(?:bws|brustwirbelsäule)"},
               "knie_ganzbein": {"aktiv": False, "signal": r"knie\w*\s+(?:und|sowie)\s+ganzbein"}}
_KOMBI_SIGNAL = re.compile(KOMBI_LISTE["becken_huefte"]["signal"], re.I)
_PROTHESE_DIKTAT = re.compile(r"(?<![a-zäöüß])tep(?![a-zäöüß])|prothes|endoprothes", re.I)


_KOMBI_KOPF = {KOMBI_BECKEN_HUEFTE: "## Beckenübersicht und Hüfte", KOMBI_PROTHESE: "## Becken a.-p. (im Stand) mit einseitiger Hüftprothese"}


def _untersuchungs_titel(z):
    s = z.strip()
    return s.startswith("## ") and s[3:].strip().lower().rstrip(":") not in ("befund", "ergebnis") \
        and s[3:].strip() != br.RHO_TITEL


def _kombi_ein_titel(out, seg, template_key, wahl, ctx):
    """kai-sonntag-kaiscribe-n1 (Kanban #566, Abend-Abnahme 24.11. F1, 1 von 5 Läufen): der Abschnitt ist schon EIN
    Kombi-Befund (Becken + Hüfte, ggf. mit Prothese), die KI schreibt trotzdem zwei Untersuchungs-Titel („Beckenübersicht
    stehend rechts“ + „Hüftgelenk rechts in 2 Ebenen“). Deterministischer Nachlauf: alle Titel → der Kombi-Titel (Seite
    laut CAS, sonst die eine Seite aus den KI-Titeln, nie geraten), danach legt teile_zusammenlegen die Teile zu EINEM
    zusammen (Befundsätze und Ergebnispunkte ohne Doppel, Normal-Ergebnis fällt neben einem Befund weg). Rho bleibt."""
    zeilen = (out or "").split("\n")
    idx = [i for i, z in enumerate(zeilen) if _untersuchungs_titel(z)]
    if not idx:
        return out
    alt = [zeilen[i].strip()[3:].strip() for i in idx]
    seite = wahl.leistung.seite if (wahl is not None and wahl.leistung is not None
                                    and wahl.leistung.seite in ("rechts", "links")) else ""
    if not seite:
        seiten = {br.wid_seite(t) for t in alt} - {""}
        seite = seiten.pop() if len(seiten) == 1 and next(iter(seiten), "") in ("rechts", "links") else ""
    titel = _KOMBI_KOPF[template_key] + (f" {seite}" if seite and template_key == KOMBI_BECKEN_HUEFTE else "")
    if len(idx) == 1:
        # kai-sonntag-kaiscribe-n2 (Abnahme 29.11. F1, 1 von 16 Läufen): EIN Titel, aber ohne „Becken“ („Hüftgelenk rechts
        # in 2 Ebenen“) → abschnitte_bereinigen hielt den ISG-/Symphysensatz der Kombi-Vorlage für fremd und strich ihn.
        # Titel hier (vor allen Wächtern) auf den Kombi-Titel setzen; ein Titel mit „Becken“ bleibt wie er ist.
        if "becken" in alt[0].lower():
            return out
        zeilen[idx[0]] = titel
        ctx.log(f"[CAS] Kombi {template_key}: KI-Titel ohne Becken → Kombi-Titel ({alt[0][:40]})")
        return "\n".join(zeilen)
    weg = set()
    for n, i in enumerate(idx):
        zeilen[i] = titel
        # Titel direkt hintereinander (nur Leerzeilen dazwischen) → der zweite fällt weg
        if n and all(not zeilen[k].strip() for k in range(idx[n - 1] + 1, i)):
            weg.add(i)
    neu = "\n".join(z for k, z in enumerate(zeilen) if k not in weg)
    # ab dem zweiten Teil nur die eigenen Sätze dazu – Normalsätze der Becken-/Hüft-Vorlagen (auch mit „Im Übrigen“,
    # umgestellt) stehen sinngemäß schon im ersten Teil
    normal = {br._worte(br.UEBRIGEN_ANFANG.sub("", t[a:b].strip()))
              for k in _BECKEN_FAMILIE for t in [((ctx.templates or {}).get(k) or {}).get("body") or ""]
              for a, b in br.saetze_mit_lage(t)}
    bloecke = re.split(r"\n{2,}(?=## (?!Befund\b|Ergebnis\b))", neu.strip())
    for n in range(1, len(bloecke)):
        bz, im_befund = [], False
        for z in bloecke[n].split("\n"):
            s = z.strip()
            if s.startswith("## "):
                im_befund = s[3:].strip().lower().rstrip(":") == "befund"
            elif im_befund and s:
                z = " ".join(x for x in (z[a:b].strip() for a, b in br.saetze_mit_lage(z))
                             if br._worte(br.UEBRIGEN_ANFANG.sub("", x)) not in normal)
            bz.append(z)
        bloecke[n] = "\n".join(bz)
    neu, zus = br.teile_zusammenlegen("\n\n\n".join(bloecke), seg)
    neu = re.sub(r"\n{4,}", "\n\n\n", neu)
    rest = sum(1 for z in neu.split("\n") if _untersuchungs_titel(z))
    ctx.log(f"[CAS] Kombi {template_key}: KI lieferte {len(idx)} Titel → {rest} Befund ("
            + " · ".join(a[:40] for a in alt) + ")")
    return neu


def _becken_huefte_kombi(segmente, wahlen, inhalt_hinweise, ctx):
    """kaiscribe-georg-2011-n1 (Georg 20.11.2026, Punkt 26, RH 49: „Beckenübersicht und Hüftgelenk rechts“ → zwei Befunde,
    Titel/Seite falsch): wählt ein Abschnitt die Kombi-Vorlage Becken + Hüfte (v3.18.7) und gehören alle Abschnitte zu
    Becken/Hüfte, bleibt es EIN Befund mit der Kombi-Vorlage; die Seite kommt von der Hüft-Leistung laut CAS."""
    gesamt = " ".join(s.strip() for s in segmente)
    signal = KOMBI_LISTE["becken_huefte"]["aktiv"] and _KOMBI_SIGNAL.search(gesamt[:140]) is not None
    if not all(w.vorlage in _BECKEN_FAMILIE for w in wahlen) or not (
            (len(segmente) >= 2 and signal) or (len(segmente) < 2 and any(w.vorlage == KOMBI_BECKEN_HUEFTE for w in wahlen))):
        return segmente, wahlen, inhalt_hinweise   # Punkt 59: mehrere Abschnitte nur mit Kombi-Signal im Diktat
    if len(segmente) < 2:            # ein Abschnitt mit der Kombi-Vorlage deckt beide CAS-Leistungen
        return segmente, wahlen, [h for h in inhalt_hinweise if "nicht eindeutig zuzuordnen" not in h]
    huefte = next((w.leistung for w in wahlen if w.leistung is not None and w.leistung.seite), None) or \
        next((l for l in ctx.cas.alle if l.vorlage == "hüftgelenk_in_2_ebenen"), None)
    vorlage = KOMBI_PROTHESE if (signal and _PROTHESE_DIKTAT.search(gesamt) and KOMBI_PROTHESE in ctx.templates
                                 and not re.search(r"beidseit\w*\s+(?:hüft-?)?(?:tep|totalendo|prothes)", gesamt, re.I)) \
        else KOMBI_BECKEN_HUEFTE
    ctx.log(f"[CAS] Becken + Hüfte: {len(segmente)} Abschnitte → ein Befund mit der Kombi-Vorlage {vorlage}"
            + (" (Diktat nennt die Kombi)" if signal else ""))
    return [gesamt], [cv.Wahl(vorlage, "kombi", huefte, vorlage)], \
        [h for h in inhalt_hinweise if "nicht eindeutig zuzuordnen" not in h]


def _pruefen(erg, ctx):
    """kaiscribe-schulter-ergebnis-n1 (Punkte 60/60b): rote Prüfzeilen statt stiller Normalvorlage – leeres Ergebnis,
    „Regelrechte Darstellung“ trotz Pathologie im Befund. Nur Anzeige.
    kaiscribe-dexa-doppelt-rh60-n1: vorher Sätze mit unbefülltem Platzhalter ([Wert_LWS] …) raus + rote Prüfzeile."""
    _platzhalter(erg, ctx)
    _unklar(erg, ctx)
    _hoerfehler(erg, ctx)
    _nachbefund(erg, ctx)
    if erg.report and not erg.fehler:
        neu = [h for h in br.pruefzeilen_2311(erg.report, erg.raw, ctx.templates) if h not in (erg.cas_hinweise or [])]
        if neu:
            erg.cas_hinweise = list(erg.cas_hinweise or []) + neu
    return erg


def _nachbefund(erg, ctx):
    """kaiscribe-nachbefund-n1 (Georg 17.12.2026): Hinweisleiste des Auftrags bleibt nach dem Diktat stehen („<Leistung>
    bereits befundet am …“, „nicht storniert“, „Befundstand nicht prüfbar …“). Ohne Befundstand: nichts."""
    st = ng.nbf.stand_von(getattr(ctx, "cas", None))
    zeilen = st.hinweise() if st is not None else []
    if zeilen:
        alt = list(erg.cas_hinweise or [])
        erg.cas_hinweise = [h for h in zeilen if h not in alt] + alt
    return erg


def _unklar(erg, ctx):
    """kaiscribe-nummern-zeller-n1 (Georg 30.11.2026, „Neue Zeller-Ortens-Sklerose.“): Satz mit unbekanntem Namens-
    Begriff (Eponym, Hörfehler-Verdacht) wird nicht übernommen, rote Prüfzeile nennt ihn wörtlich (br.unklare_begriffe)."""
    if erg.report and not erg.fehler:
        erg.report, zeilen = br.unklare_begriffe(erg.report, ctx.templates)
        if zeilen:
            ctx.log(f"[UNKLAR] {len(zeilen)} Satz/Sätze mit unbekanntem Namens-Begriff nicht übernommen → rote Prüfzeile")
            erg.cas_hinweise = list(erg.cas_hinweise or []) + [h for h in zeilen if h not in (erg.cas_hinweise or [])]
    return erg


def _hoerfehler(erg, ctx):
    """kaiscribe-fehlhoer-lernen-n1 (Peter 06.12.2026): unsicherer, nachts gelernter Verhörer (Fehlhör-Liste mode 'hint')
    im Diktat → nichts ersetzen, rote Prüfzeile „Möglicher Hörfehler …“ statt Raten. Sync: pipeline.ts befundAusDiktat."""
    pruefung = getattr(ctx, "hint_pruefung", None)   # Test-Stubs/ältere Kontexte ohne das Feld = wie bisher
    if erg.raw and not erg.fehler and pruefung:
        try:
            zeilen = pruefung(erg.raw) or []
        except Exception:   # noqa: BLE001 — eine kaputte Liste darf keinen Befund verhindern
            zeilen = []
        if zeilen:
            ctx.log(f"[MISHEARD] {len(zeilen)} möglicher Hörfehler (hint) → rote Prüfzeile")
            erg.cas_hinweise = list(erg.cas_hinweise or []) + [h for h in zeilen if h not in (erg.cas_hinweise or [])]
    return erg


def _platzhalter(erg, ctx):
    """kaiscribe-dexa-doppelt-rh60-n1 (Ursula 23.11.2026, RH 60): nie ein unbefüllter Platzhalter im Brief."""
    if erg.report:
        erg.report, zeilen = br.platzhalter_entfernen(erg.report)
        if zeilen:
            ctx.log(f"[PLATZHALTER] {len(zeilen)} unbefüllte(r) Platzhalter → „…“, rote Prüfzeile")
            erg.cas_hinweise = list(erg.cas_hinweise or []) + [h for h in zeilen if h not in (erg.cas_hinweise or [])]
    return erg


def _vorbefund(erg, ctx, mammo=True):
    """kaiscribe-vorbefund-datum-mammo-n1 (Georg 11.12.2026): „im Vergleich zur Voruntersuchung …“ ohne Datum → Datum der
    passenden Voruntersuchung (sonst rote Prüfzeile); Mammographie (nicht kp): unauffälliger Vorbefund als Ausgangstext,
    nur Diktiertes ersetzt, immer „bitte prüfen“. Deterministisch nach der KI (voruntersuchung.py). Ohne Bezug bit-gleich."""
    if not erg.report or erg.fehler:
        return erg
    vb = getattr(ctx, "vorbefund", None)
    try:
        erg.report, zeilen = vbf.anwenden(erg.report, erg.raw, vb, getattr(ctx, "leistungen", None) or [], erg.vorlagen,
                                          ctx.templates, mammo=mammo and getattr(ctx, "vorbefund_mammo", True),
                                          log=ctx.log)
    except Exception:   # noqa: BLE001 — nie ein Befund verloren wegen des Datums
        if ctx.ausnahme_log:
            ctx.ausnahme_log("Vorbefund-Datum")
        return erg
    if zeilen:
        erg.cas_hinweise = list(erg.cas_hinweise or []) + [h for h in zeilen if h not in (erg.cas_hinweise or [])]
    return erg


def _rho_dexa(ctx):
    """kaiscribe-rho-regel-becken-n1: DEXA-Auskunft für die Rho-Regel. KaiScribe kennt die DEXA der letzten 2 Jahre nicht –
    seit 31.12.2026 (rho_auto) kommt der Text auch ohne Diktat, dort belegt die Senf-Ablage die 2 Jahre;
    eine DEXA-Leistung im selben CAS-Auftrag sperrt („gesperrt“), sonst gilt das diktierte „Rho“ als Arzt-Auskunft („frei“)."""
    cas = getattr(ctx, "cas", None)
    # kaiscribe-dexa-doppelt-rh60-n1: DEXA-Leistungen stehen nicht mehr in cas.alle (nie eine Vorlage), sondern in cas.dexa
    return "gesperrt" if cas is not None and (getattr(cas, "dexa", None)
                                              or any("dexa" in (l.regionen or set()) for l in cas.alle)) else "frei"


def _osteopen(erg, ctx, diktat=None):
    """kaiscribe-rho-osteopen-n1 (Georg 22.11.2026): Rho-Schlussbefund (Score ≥ 7) im Befund → Mineralisations-
    Normalsatz aller Untersuchungen durch „Osteopenischer Knochenaspekt.“ ersetzen (ganz am Schluss, nach den Wächtern
    und IB Lab). Diktat nennt die Knochendichte selbst → nichts. Restructure: „Diktat“ = Peters eigene Sätze (vor).
    Sync: pipeline.ts befundAusDiktat/befundUmbauen.
    kaiscribe-rho-regel-becken-n1 (Kanban #533): vorher die EINE Rho-Regel (Score ≥ 7, LWS, keine DEXA laut CAS) – nicht
    erfüllt → Rho-Teil raus, Hinweis in der Anzeige."""
    if erg.report:
        if diktat is None and ctx.rho_auto and not erg.fehler and _rho_dexa(ctx) == "frei":
            # kaiscribe-rho-immer-automatisch-n1 (Georg 31.12.2026, bis auf Widerruf): Rho-Text ohne Diktat „Rho“
            _e, weg, selbst = ra.ansagen([{"text": erg.raw}])
            if weg:
                erg.report = ra.abtrennen(erg.report)[0]
            elif not selbst:
                erg.report = ra.einsetzen(erg.report, ctx.rho_auto, erg.raw)
        erg.report, grund = br.rho_regel_anwenden(erg.report, _rho_dexa(ctx))
        if grund:
            ctx.log(f"[RHO] kein Rho-Text – {grund} (Rho-Regel)")
            hw = f"Rho: kein Rho-Text – {grund} (Rho-Regel: Score ≥ 7, LWS, keine DEXA in den letzten 2 Jahren)"
            if hw not in (erg.cas_hinweise or []):
                erg.cas_hinweise = list(erg.cas_hinweise or []) + [hw]
        erg.report, teile = br.osteopen_ersetzen(erg.report, erg.raw if diktat is None else diktat)
        if teile:
            ctx.log(f"[RHO] Osteopenischer Knochenaspekt statt Mineralisations-Normalsatz in {len(teile)} Untersuchung(en)")
    return erg


def _schluss(erg, ctx):
    """kaiscribe-ursula-2011-text-n1 (Ursula 20.11.2026, Punkte 5/8): ganz am Ende – keine Leerzeile nach „Ergebnis“, keine
    Überschrift ohne Inhalt, kein loses Regions-Wort (nach IB Lab: reine IB-Lab-Teile haben dann ihren Text).
    Nicht bei gescheiterten Regionen (Hinweistext bleibt). Sync: pipeline.ts befundAusDiktat."""
    if erg.report and not erg.fehler:
        erg.report, aend = br.befund_schluss(erg.report)
        if aend:
            ctx.log("[SCHLUSS] " + " · ".join(a[:50] for a in aend))
    return erg


def _ohne_ki(raw, e, segmente, cas_hinweise, vorlagen, ctx):
    """kaiscribe-ohne-gemini-n1 (Peter 23.11.2026, kein Gemini mehr): Befund-KI auch im zweiten Versuch nicht verfügbar →
    das (fehlhör-korrigierte) Diktat UNVERÄNDERT als Befundtext plus rote Prüfzeile (OHNE_KI_ZEILE). Nie ein Befund
    verloren, nie fremder Text; vollstaendig ist False → die EXE fügt nichts automatisch ins Zielprogramm ein."""
    ctx.log(f"[KI] Befund ohne KI: {e.grund} → Diktat unformatiert im Befundfeld (rote Prüfzeile)")
    return Ergebnis(raw=raw, report=raw, segmente=segmente, vorlagen=vorlagen, ohne_ki=e.grund,
                    cas_hinweise=[la.OHNE_KI_ZEILE] + [h for h in (cas_hinweise or []) if h != la.OHNE_KI_ZEILE])


def _normalsatz_abgleich(erg, ctx):
    """kaiscribe-normalsatz-endgueltig-n1 (Georg 20.12.2026): Schlussschritt Normalsatz-Abgleich auch im klassischen Weg
    (Schalter nur_befund_regeln.json → normalsatz_widerspruch.kuerzel; andere Kürzel: Zeichen für Zeichen wie bisher)."""
    if erg is None or getattr(erg, "leer", False) or not (getattr(erg, "report", "") or "").strip():
        return erg
    neu, h = ng.normalsatz_abgleich(erg.report, getattr(ctx, "kuerzel", None))
    if neu != erg.report:
        erg.report = neu
    if h:
        erg.cas_hinweise = list(erg.cas_hinweise or []) + [x for x in h if x not in (erg.cas_hinweise or [])]
    return erg


def befund_aus_diktat(diktat, ctx, beim_start=None):
    """Diktat → Ergebnis (_befund_aus_diktat_roh) + Normalsatz-Abgleich als Schlussschritt."""
    return _normalsatz_abgleich(_befund_aus_diktat_roh(diktat, ctx, beim_start=beim_start), ctx)


def befund_umbauen(aktuell, stand, ctx):
    """Restructure (_befund_umbauen_roh) + Normalsatz-Abgleich als Schlussschritt."""
    return _normalsatz_abgleich(_befund_umbauen_roh(aktuell, stand, ctx), ctx)


def _befund_aus_diktat_roh(diktat, ctx, beim_start=None):
    """Diktat → Ergebnis. Ein-Regionen-Diktat: Fehler werden geworfen (wie bisher); Mehr-Regionen-Diktat:
    gescheiterte Regionen stehen in Ergebnis.fehler, die übrigen im Report (Gutachten P2-6)."""
    raw = (diktat or "").strip()
    if ctx.misheard:
        raw = ctx.misheard(raw)  # v3.1: Fehlhör-Liste vor Bypass/LLM
    if not raw:
        return Ergebnis(leer=True)
    # v3.3: Satz-Bausteine („Baustein A1“, „Baustein Fraktur“) wörtlich an derselben Stelle einsetzen
    raw = bs.saetze_einsetzen(raw, ORDI_BAUSTEINE if ctx.bausteine is None else ctx.bausteine)
    if beim_start:
        beim_start()
    # kaiscribe-geruest-unauffaellig-plaza-n1 (Georg 11.12.2026): Sprachbefehle „Alles unauffällig“, „… Rest unauffällig“,
    # „<Region> nicht durchgeführt“ (nur mit CAS-Auftrag, nie Mammo). Ohne Befehl bleibt alles bit-gleich.
    # kaiscribe-nervensono-n1 (Georg 17.12.2026, §15): Nervensono-Auftrag (bzw. ohne CAS ein Diktat mit mehreren Nerven /
    # Blockade) → je diktiertem Nerv ein Abschnitt (KI mit der Einzel-Vorlage), Blockade ohne KI, Ergebnis nur aus dem Diktat
    kz = getattr(ctx, "kuerzel", "")
    if ns.aktiv(ctx.cas, kz) or (not ctx.cas and ns.diktat_ist_nerv(raw, kz)):
        return _befund_nerven(raw, ctx)
    befehl = ng.befehle(raw, ctx.cas, ctx.templates) if ctx.cas else None
    if befehl is not None and befehl.aktiv:
        return _befund_mit_befehl(raw, befehl, ctx)
    if befehl is not None and getattr(befehl, "gesperrt", None):
        # kaiscribe-nachbefund-n1: „<Region> nicht durchgeführt“ auf schon Befundetes – Satz raus, kein Storno, Hinweis
        ctx.log(f"[BEFEHL] nicht durchgeführt gesperrt (bereits befundet): {len(befehl.gesperrt)}")
        if not befehl.text.strip():
            return Ergebnis(raw=raw, leer=True, befehl="gesperrt", cas_hinweise=list(befehl.gesperrt))
        raw = befehl.text
    gesperrt = list(getattr(befehl, "gesperrt", None) or []) if befehl is not None else []
    # v3.2: Diktat mit mehreren Regionen ("Schulter rechts … Ellbogen rechts …") → je Region ein eigener Befund
    # (eigenes Template, eigenes Ergebnis), parallel erzeugt und untereinander ausgegeben.
    segmente = br.split_regionen(raw)
    wahlen, cas_hinweise = [None] * len(segmente), []
    if ctx.cas:  # v3.12.0: nur mit CAS-Leistungen — ohne bleibt alles wie bisher
        segmente, wahlen, cas_hinweise = cas_wahlen(segmente, ctx)
        wahlen = [None if w.art == "baustein" else w for w in wahlen]
    erg = _befund_aus_teilen(raw, segmente, wahlen, cas_hinweise, ctx)
    if gesperrt:                                                # kaiscribe-nachbefund-n1
        erg.cas_hinweise = [h for h in gesperrt if h not in (erg.cas_hinweise or [])] + list(erg.cas_hinweise or [])
    return erg


def _befund_nerven(raw, ctx):
    """kaiscribe-nervensono-n1: Nervendiktat im klassischen Weg (≡ nervensono.stand im Nur-Befund-Weg). Je Nerv EIN
    Abschnitt mit der Einzel-Vorlage (KI wie jede Region, unauffällig ohne Befund = Vorlage ohne KI), danach Titel und
    Ergebnis laut Plan (nervensono.teil_angleichen); Blockade und nicht erkannter Nerv ohne KI. Ein Ergebnis am Schluss."""
    plan = ns.planen(raw, ctx.cas)
    hinweise = list(plan.hinweise)
    if ctx.cas and any(getattr(l, "vorlage", None) == ns.BLOCKADE for l in ctx.cas.alle) \
            and not any(a.art == "blockade" for a in plan.abschnitte):
        hinweise.append(ns.BLOCKADE_NICHT_DIKTIERT)
    if not plan.abschnitte:
        return Ergebnis(raw=raw, leer=True, cas_hinweise=hinweise)
    ctx.log(f"[NERV] {len(plan.abschnitte)} Abschnitt(e): " + ", ".join(
        f"{a.art}:{a.nerv.id if a.nerv else '?'}:{a.seite or '-'}" for a in plan.abschnitte))
    segmente, jobs = [], []
    for a in plan.abschnitte:
        if a.art == "nerv":
            vorlage = a.nerv.vorlage or ns.ALLGEMEIN
            seg = ns.segment_text(a)
            art = ng.NORMAL_ART if not any(ns.patho(x) for x in a.saetze) and not [
                x for x in a.saetze if x.strip()] else "nerv"
            jobs.append((a, seg, cv.Wahl(vorlage, art, None, vorlage)))
        else:
            jobs.append((a, None, None))
        segmente.append(ns.segment_text(a) if a.art == "nerv" else " ".join(a.saetze))
    teile, ausnahmen = [None] * len(jobs), []
    ki = [(i, a, seg, w) for i, (a, seg, w) in enumerate(jobs) if seg is not None]
    try:
        if len(ki) > 1:
            with ThreadPoolExecutor(max_workers=len(ki)) as ex:
                fut = {i: ex.submit(befund_fuer_segment, seg, ctx, w) for i, _a, seg, w in ki}
            for i, f in fut.items():
                teile[i] = f.result()
        else:
            for i, _a, seg, w in ki:
                teile[i] = befund_fuer_segment(seg, ctx, w)
    except la.OhneKi as e:
        return _ohne_ki(raw, e, segmente, hinweise, [w.vorlage for _a, _s, w in jobs if w is not None], ctx)
    for i, (a, seg, w) in enumerate(jobs):
        if a.art == "nerv":
            teile[i], h = ns.teil_angleichen(teile[i], a, plan.rest_unauffaellig, ctx.templates,
                                                  len(plan.abschnitte) == 1)
        elif a.art == "blockade":
            teile[i], h = ns.blockade_teil(a, ctx.templates)
        else:
            teile[i], h = ns.unbekannt_teil(a, ctx.templates), []
        hinweise += [x for x in h if x not in hinweise]
    report = ng.ergebnis_anzeige(br.befunde_zusammenfuegen(teile), getattr(ctx, "kuerzel", None))   # RH43
    if len([a for a in plan.abschnitte if a.art != "unbekannt"]) <= 1:
        report = br.ergebnis_nummerieren(report)
    erg = Ergebnis(raw=raw, report=report, segmente=segmente, cas_hinweise=hinweise, ausnahmen=ausnahmen,
                   vorlagen=[w.vorlage if w is not None else ns.BLOCKADE for _a, _s, w in jobs])
    return _pruefen(_schluss(_vorbefund(erg, ctx, mammo=False), ctx), ctx)


def _befund_aus_teilen(raw, segmente, wahlen, cas_hinweise, ctx):
    """Abschnitte (Segmente + Vorlagenwahl) → Ergebnis: je Abschnitt Befund (Bypass oder KI), danach IB Lab, Vorbefund,
    Rho, Schluss, Prüfzeilen – für Diktat und Sprachbefehl derselbe Weg."""
    vorlagen = [w.vorlage for w in wahlen if w is not None]
    if len(segmente) <= 1:
        try:
            teil = befund_fuer_segment(segmente[0] if segmente else raw, ctx, wahlen[0] if wahlen else None)
        except la.OhneKi as e:
            return _ohne_ki(raw, e, segmente, cas_hinweise, vorlagen, ctx)
        return _pruefen(_schluss(_osteopen(_vorbefund(ibl_anwenden(Ergebnis(raw=raw,
            report=br.teile_zusammenlegen(teil, raw)[0], segmente=segmente, cas_hinweise=cas_hinweise,
            vorlagen=vorlagen), ctx), ctx), ctx), ctx), ctx)
    ctx.log(f"[MULTI] {len(segmente)} Regionen")
    with ThreadPoolExecutor(max_workers=len(segmente)) as ex:
        futures = [ex.submit(befund_fuer_segment, seg, ctx, w) for seg, w in zip(segmente, wahlen)]
    teile, ausnahmen = [], []
    for fut in futures:
        try:
            teile.append(fut.result())
        except Exception as e:  # eine Region scheitert → die anderen trotzdem zeigen
            if ctx.ausnahme_log:
                ctx.ausnahme_log("Befund-Generierung (Region)")
            ausnahmen.append(e)
            teile.append(e)
    ohne = next((e for e in ausnahmen if isinstance(e, la.OhneKi)), None)
    if ohne is not None:   # ohne-gemini-n1: eine Region ohne KI → ganzes Diktat unformatiert (nichts geht verloren)
        return _ohne_ki(raw, ohne, segmente, cas_hinweise, vorlagen, ctx)
    report, fehler = assemble_regions(segmente, teile, gemini.report_complete)
    if not fehler:   # kaiscribe-schulter-ergebnis-n1 (Punkte 58a/64): nie doppelte Teile, kein nicht diktierter Unterarm
        report, zus = br.teile_zusammenlegen(report, raw)
        if zus:
            ctx.log("[MULTI] " + " · ".join(zus))
    report = br.rho_ans_ende(report)   # kaiscribe-georg-2011-n1 (Georg 20.11., Punkt 19): Rho-Befund immer am Schluss
    return _pruefen(_schluss(_osteopen(_vorbefund(ibl_anwenden(Ergebnis(raw=raw, report=report, fehler=fehler,
                                                                        ausnahmen=ausnahmen, segmente=segmente,
                                                                        cas_hinweise=cas_hinweise, vorlagen=vorlagen),
                                                               ctx), ctx), ctx), ctx), ctx)


def _befund_mit_befehl(raw, befehl, ctx):
    """kaiscribe-geruest-unauffaellig-plaza-n1 (Georg 11.12.2026): Befund mit Sprachbefehl.
    - „<Region> nicht durchgeführt“: Abschnitt entfällt (Leistung aus dem CAS-Hinweis dieses Laufs), Team-Hinweis „Leistung
      bitte stornieren“ (erg.team, Tagesliste – nie an Peter/Gruppe).
    - „Alles unauffällig [Seite]“: je CAS-Untersuchung der Normalbefund (Vorlage wörtlich, kein Modell), IB Lab danach.
    - „<Sätze>. Rest unauffällig.“: diktierte Abschnitte wie immer, nicht diktierte → Normalbefund, keine Prüfzeile.
    - KI (IB Lab) misst in einem normal gesetzten Abschnitt Auffälliges → GENAU EINE Zeile „<Modul>: <Wert> – bitte prüfen“.
    - Ergebnis Variante (b): ein nummeriertes Ergebnis am Schluss (eine Untersuchung → ohne Nummer)."""
    k = dataclasses.replace(ctx, cas=ng.cas_ohne(ctx.cas, befehl.weg), rest_normal=befehl.rest)
    if befehl.weg and k.leistungen:
        k.leistungen = [d for d in k.leistungen if not any(
            str((d if isinstance(d, dict) else vars(d)).get("kurz") or "") == w.kurz for w in befehl.weg)]
    team = ng.team_zeilen(befehl)
    ctx.log(f"[BEFEHL] {befehl.name}" + (f" · nicht durchgeführt: {len(befehl.weg)}" if befehl.weg else "")
            + (f" · Seite {befehl.seite}" if befehl.seite else ""))
    if befehl.alles:
        segmente, wahlen = ng.alles_segmente(k.cas, k.templates, befehl.seite)
        cas_hinweise = _seite_hinweise(segmente, wahlen, k.ibl.bausteine if k.ibl else None)
        normal_reg = None                                       # alles normal gesetzt
    else:
        text = befehl.text
        if not text.strip():                                    # nur „X nicht durchgeführt“ → nichts zu befunden
            return Ergebnis(raw=raw, leer=True, befehl=befehl.name, team=team,
                            cas_hinweise=list(team) + list(getattr(befehl, "gesperrt", None) or []))
        segmente = br.split_regionen(text)
        segmente, wahlen, cas_hinweise = cas_wahlen(segmente, k)
        wahlen = [None if w.art == "baustein" else w for w in wahlen]
        normal_reg = set()
        for seg, w in zip(segmente, wahlen):
            if w is not None and w.leistung is not None and w.art == ng.NORMAL_ART:
                normal_reg |= set(w.leistung.regionen)
    erg = _befund_aus_teilen(raw, segmente, wahlen, cas_hinweise, k)
    erg.befehl, erg.team = befehl.name, team
    if erg.ohne_ki or erg.fehler or not erg.report:
        erg.cas_hinweise = list(erg.cas_hinweise or []) + [t for t in team if t not in (erg.cas_hinweise or [])]
        return erg
    if befehl.alles or befehl.rest:
        bst = k.ibl.bausteine if k.ibl else []
        zeilen, module = ng.ki_pruefzeilen(bst, normal_reg)
        if module:
            ctx.log(f"[BEFEHL] KI widerspricht „unauffällig“: {', '.join(module)} → je eine Prüfzeile")
            erg.cas_hinweise = ng.ki_hinweise_buendeln(erg.cas_hinweise, module, bst)
            if erg.ibl is not None:
                erg.ibl.hinweise = ng.ki_hinweise_buendeln(erg.ibl.hinweise, module, bst)
        # „nicht diktiert“-Normalteil (IB-Lab-Teil) ist per Befehl bestätigt → keine Prüfzeile dafür
        erg.cas_hinweise = [h for h in (erg.cas_hinweise or []) if cv.NICHT_DIKTIERT_NORMAL not in h] + \
            [z for z in zeilen if z not in (erg.cas_hinweise or [])]
    erg.cas_hinweise = list(erg.cas_hinweise or []) + [t for t in team if t not in (erg.cas_hinweise or [])]
    gesperrt = list(getattr(befehl, "gesperrt", None) or [])     # kaiscribe-nachbefund-n1
    erg.cas_hinweise = list(erg.cas_hinweise or []) + [t for t in gesperrt if t not in (erg.cas_hinweise or [])]
    erg.teile_report = erg.report
    erg.report = ng.ergebnis_anzeige(erg.report, getattr(ctx, "kuerzel", None))   # RH43: rg je Untersuchung
    return erg


def nur_text_aus_diktat(diktat, ctx):
    """v3.4.0 (Peter 07.10., „manchmal ist weniger mehr“): nur die korrigierte Spracherkennung, kein Befund.
    Fehlhör-Liste → Call-0-Korrektur (wie Web) → Satz-Bausteine. Sync: pipeline.ts nurTextAusDiktat."""
    raw = (diktat or "").strip()
    if ctx.misheard:
        raw = ctx.misheard(raw)
    if not raw:
        return Ergebnis(leer=True)
    if ctx.korrektur:
        raw = (ctx.korrektur(raw) or raw).strip()
    raw = bs.saetze_einsetzen(raw, ORDI_BAUSTEINE if ctx.bausteine is None else ctx.bausteine)
    # kaiscribe-schulter-ergebnis-n1 (Punkte 49a/52): Überschriften auch im Nur-Text-Weg als „## …“ (fett)
    return Ergebnis(raw=raw, report=br.nur_text_ueberschriften(raw), segmente=[raw])


def _befund_umbauen_roh(aktuell, stand, ctx):
    """3.19.16 Restructure (Peter 20.11.2026): den AKTUELLEN Text im Befundfeld (mit Peters diktierten oder getippten
    Änderungen) über die normale Befundkette neu aufbauen. Peters Änderungen = Sätze, die im letzten KaiScribe-Stand
    (stand) nicht standen, haben Vorrang; widersprechende Normalsätze fallen vorher heraus (befundfeld.umbau_segment),
    das Ergebnis wird angepasst, die Überschriften bleiben. Abschnitte ohne Änderung bleiben bei mehreren Untersuchungen
    Zeichen für Zeichen stehen. Danach: jede Vorrang-Angabe muss inhaltlich im Befund stehen (sonst wörtlich
    nachgetragen + Prüfzeile), jede eigene (nicht aus einer Vorlage stammende) Angabe ebenso (sonst Prüfzeile).
    → Ergebnis (report, cas_hinweise = Prüfzeilen, leer = nichts umzubauen). Sync: pipeline.ts befundUmbauen."""
    text = (aktuell or "").strip()
    if not text:
        return Ergebnis(leer=True)
    ohne_stand = not (stand or "").strip()
    vor = [] if ohne_stand else bf.vorrang(stand, text)
    if not vor and not ohne_stand:
        return Ergebnis(raw=text, report=text, leer=True)
    bloecke = [b for b in bf.bloecke(text) if b["befund"] or b["ergebnis"]] or bf.bloecke(text)
    teile, segmente, titel = [], [], []
    for b in bloecke:
        bt = bf.block_text(text, b)
        eigene = [s for s in vor if br.vorlage_normalisieren(s) in br.vorlage_normalisieren(bt)]
        if len(bloecke) > 1 and not eigene and not ohne_stand:
            teile.append(bt)          # unverändert (KL-/Kinder-/Mehrfachbefund der anderen Untersuchung bleibt)
            titel.append(b["titel"])
            continue
        seg, gestrichen = bf.umbau_segment(bt, eigene)
        if gestrichen:
            ctx.log(f"[UMBAU] {len(gestrichen)} widersprechende(r) Normalsatz/Normalsätze vorher entfernt")
        uctx = dataclasses.replace(ctx, umbau=bf.umbau_block(eigene, gestrichen, ohne_stand), umbau_weg=tuple(gestrichen))
        wahl = None
        if ctx.cas:
            erkennen = lambda t: detect.detect_template(t, ctx.templates)  # noqa: E731
            wahl = cv.wahl(br.rho_erkennen(seg)[0], ctx.cas, ctx.templates, erkennen)
        teile.append(bf.streichen(befund_fuer_segment(seg, uctx, wahl), gestrichen))
        segmente.append(seg)
        titel.append(b["titel"])
    report = br.befunde_zusammenfuegen(teile)
    if len(teile) == len(titel):
        report = bf.titel_uebernehmen(report, titel)
    erg = _osteopen(ibl_anwenden(Ergebnis(raw=text, report=report, segmente=segmente), ctx), ctx, " ".join(vor))
    # kaiscribe-vorbefund-datum-mammo-n1: auch im Restructure das Datum der Voruntersuchung (nur Teil 1, keine Übernahme)
    vb_zeilen = _vorbefund(Ergebnis(raw=" ".join(vor) if vor else text, report=erg.report, vorlagen=[]), ctx, mammo=False)
    erg.report = vb_zeilen.report
    hinweise = list(vb_zeilen.cas_hinweise or [])
    fehlt = bf.fehlende(vor, erg.report)
    for s in fehlt:               # Peters Angabe ging verloren → wörtlich zurück, rot zum Prüfen
        erg.report = bf.ergaenzen(erg.report, s)[0]
        hinweise.append(bf.pruefzeile(s))
    hinweise += [bf.pruefzeile(s, ergebnis=True) for s in bf.ergebnis_fehlt(vor, erg.report)]
    vorlagen = br._vorlagen_saetze(ctx.templates)[0]
    eigene_alt = [s for s, art in bf.saetze(text, mit_ergebnis=False)
                  if br.vorlage_normalisieren(s) not in vorlagen and s not in vor]
    hinweise += [bf.pruefzeile(s) for s in bf.fehlende(eigene_alt, erg.report) if not bf.verneint_vorrang(s, vor)]
    erg.cas_hinweise = hinweise
    _platzhalter(erg, ctx)       # kaiscribe-dexa-doppelt-rh60-n1: nie ein unbefüllter Platzhalter
    ctx.log(f"[UMBAU]{len(vor)} Änderung(en) mit Vorrang, {len(teile)} Abschnitt(e), {len(fehlt)} nachgetragen, "
            f"{len(hinweise)} Prüfzeile(n)")
    return erg
