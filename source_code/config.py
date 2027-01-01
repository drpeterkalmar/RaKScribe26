"""config.ini der EXE robust laden (Umbau Schritt 10, Gutachten P2-4) — ohne Tk/Windows importierbar.

- Jede Einstellung hat einen Standardwert; eine fehlende Zeile ist kein Fehler.
- Unbrauchbarer Wert (z. B. RAG_BEISPIELE = 7s) → Standardwert + Warnung im Log.
- Fehlende Datei → Standardwerte, Datei wird mit den Standardwerten angelegt.
- Nur ein echter Lesefehler (configparser.Error, z. B. fehlender [SETTINGS]-Kopf, doppelte Schlüssel) ist fatal:
  KonfigFehler mit Klartext — RaKScribe.py zeigt ihn als Dialog und beendet sich.
- Nicht mehr ausgewertet (still ignoriert, falls noch in alten Dateien): CHUNK_DURATION, STT_ENGINE,
  GOOGLE_JSON_FILENAME. Schlüssel kommen seit v3.2.3 nur aus dem Praxis-Schlüssel (kaiscribe-praxis-key.json, keys.py).
"""
import configparser
import hashlib
import json
import os
from dataclasses import dataclass, field
from typing import Dict, List, Optional

import senf_anzeige as _senf
from llm_anbieter import ANTHROPIC_MODELL as _STANDARD_MODELL

PEGEL_STILL_STANDARD = 0.02     # sm-pause-pegel-rg-n1: Stille-Schwelle der SM-Pausenerkennung (Peak 0…1)
PEGEL_STILL_DECKEL = 0.06       # … höher nie (Sprache am SpeechMike 0,1–0,8 bleibt sicher darüber)

STANDARD_INHALT = (
    "[SETTINGS]\n"
    "# Befund-KI: gemini (Vertex AI, gemini-3.5-flash am EU-Endpoint — Schlüssel aus kaiscribe-praxis-key.json)\n"
    "LLM_PROVIDER = gemini\n"
    "LLM_MODEL = gemini-3.5-flash\n"
    "# Anbieter: anthropic (Standard seit 16.11.2026: Claude Sonnet, Text maskiert; Schlüssel anthropic_api_key in\n"
    "# kaiscribe-praxis-key.json) | gemini (Handschalter)\n"
    "LLM_ANBIETER = anthropic\n"
    "# Modell: ohne Zeile = Standard der eingebauten Version (llm_anbieter.ANTHROPIC_MODELL). Rückweg auf das vorige Modell:\n"
    "# ANTHROPIC_MODELL = claude-sonnet-5-5\n"
    "ANTHROPIC_FRIST = 45\n"
    "# KI_RUECKFALL = aus (Standard seit 24.11.2026): kein automatischer Gemini-Aufruf; Claude ein zweites Mal, dann\n"
    "# ohne KI (Diktat unformatiert + rote Prüfzeile). an = alter Weg (Problem → Gemini)\n"
    "KI_RUECKFALL = aus\n"
)


class KonfigFehler(Exception):
    """config.ini ist nicht lesbar (Syntaxfehler) — Klartext für den Dialog."""


@dataclass
class Config:
    llm_provider: str = "gemini"
    llm_model: str = "gemini-3.5-flash"
    api_key: str = ""           # nur für LLM_PROVIDER = openai/ollama (Gemini: Praxis-Schlüssel)
    # kaiscribe-haiku-ab-n1 (13.11.2026): Befund-KI-Anbieter gemini (Standard) | anthropic (maskiert, Rückfall Gemini);
    # LLM_ANBIETER_KORREKTUR nur für Call 0 (leer = wie LLM_ANBIETER), ANTHROPIC_MODELL, ANTHROPIC_FRIST (s).
    # kaiscribe-sonnet-n2 (Peter 14.11.2026 „go“): Standard anthropic + Claude Sonnet 5.5, Gemini nur noch Rückfall.
    llm_anbieter: str = "anthropic"
    llm_anbieter_korrektur: str = ""
    anthropic_modell: str = _STANDARD_MODELL   # kaiscribe-sonnet56-n1: Sonnet 5.6
    anthropic_frist: int = 45   # kaiscribe-ohne-gemini-n1 (24.11.2026): 45 s statt 20 s (kein Gemini mehr dahinter)
    # kaiscribe-ohne-gemini-n1 (Peter 23.11.2026 „no gemini please derzeit“): KI_RUECKFALL = aus (Standard) → nie Gemini
    # automatisch; an = alter Weg (Anthropic-Problem → derselbe Aufruf über Gemini)
    ki_rueckfall: bool = False
    rag_beispiele: int = 0      # v3.2: Praxis-Beispiele aus practice_reports.db, Standard AUS
    # v3.18.5 (Nachtrag RH 99): Lauf-Protokoll je Befund (STT-Text, Vorschlag, Modell, Prompt-Stand), auch ohne EOL;
    # LAUF_ORDNER = aus → nie. Fehlt das Laufwerk, schreibt KaiScribe nichts. kaiscribe-umzug-n1-exe: X:\KaiScribe, solange
    # es den Ordner auf X: noch nicht gibt X:\RaKScribe (umzug.x_pfad beim Schreiben, gilt auch für einen Eintrag in config.ini).
    lauf_ordner: str = "X:\\KaiScribe\\Daten\\laeufe"
    # kaiscribe-frog-einsetzen-n1 (Georg 19.11.2026, RH 127): Ablage des IB-Lab-Abholers – daraus holt KaiScribe den
    # FROG-/HIPPO-Text selbst, wenn eine ältere Brücke (< 2.5.20 bzw. < 2.5.22) ihn nicht mitgibt. IBL_ABLAGE = aus → nie.
    ibl_ablage: str = "X:\\IBL-Vorbefunde"
    # kaiscribe-senf-anzeige-n1 (Peter 20.11.2026): Opus-Senf als schreibgeschützter Hinweis beim Öffnen eines CAS-Diktats,
    # nur für Kürzel in SENF_ANZEIGE (Standard kp; „aus“ = niemand). SENF_ORDNER = Ablage der VM (nur lesend).
    senf_anzeige: List[str] = field(default_factory=lambda: ["kp"])
    senf_ordner: str = _senf.SENF_ORDNER_STANDARD
    # Kanban #712: Fragestellung „laut Schein“ in der Kompakt-Kopfzeile; Ablage der VM (nur lesend), „aus“ = nie zeigen
    schein_ordner: str = _senf.SENF_ORDNER_STANDARD[:-len("senf")] + "schein"
    # senf-ibl-speechmagic-paste-n1 (Peter 21.11.2026): Senf / auffällige IB-Lab-Sätze automatisch ins SpeechMagic-Fenster,
    # nur für diese Kürzel (Standard kp, „aus“ = niemand); zusätzlich zentrale Freigabe-Datei (sm_einfuegen.py).
    sm_senf: List[str] = field(default_factory=lambda: ["kp"])
    sm_ibl: List[str] = field(default_factory=lambda: ["kp"])
    # birads-letzter-text-beim-schliessen-n1 (Peter 23.12.2026: BI-RADS-Knöpfe „für alle Ärzte aktivieren“): Mammo-Diktate
    # der ÜBRIGEN Kürzel nur mitlesen (nie einfügen). „alle“ (Standard) | Kürzel | „aus“.
    sm_birads: List[str] = field(default_factory=lambda: ["alle"])
    # chirp-fachwortliste-n1 (Peter 24.11.2026): zusätzliche Fachwortliste aus SpeechMagic-Briefen für chirp_3
    # (phrases.json chirp_sm, stt.CHIRP_SM_BOOST), nur für diese Kürzel. Standard aus (Messung 24.11.: bei kp nicht besser).
    chirp_sm: List[str] = field(default_factory=list)
    # kaiscribe-live-anzeige-aus-kp-n1 (Peter 24.11.2026 „Ja“ auf Vorschlag 1): für diese Kürzel KEINE Live-Anzeige
    # (kein Google-Streaming, keine Abschnitts-Reparatur je SpeechMike-Pause) – der Text kommt erst nach Stopp/INS aus
    # chirp_3. Standard kp; „aus“ = niemand (alle wieder mit Live-Anzeige = Rollback-Schalter). Ohne CAS-Auftrag → Live an.
    live_anzeige_aus: List[str] = field(default_factory=lambda: ["kp"])
    # kaiscribe-kompakt-n1 (Peter 04.12.2026): KaiScribe Kompakt – ein kleines Fenster, beim Öffnen vorbefüllt (Senf/IB Lab/
    # Vara), Lämpchen statt Statusanzeigen. Nur für diese Kürzel (Standard kp; aus = niemand = überall Vollansicht).
    kompakt: List[str] = field(default_factory=lambda: ["kp"])
    # kaiscribe-geruest-unauffaellig-plaza-n1 (Georg 11.12.2026): Normal-Gerüst beim Öffnen + Live-Check rechts für ALLE
    # Kürzel (Standard: niemand ausgenommen); Kürzel hier → altes Verhalten (nur IB-Lab-Gerüst); „alle“ = Rollback für alle.
    geruest_aus: List[str] = field(default_factory=list)
    kompakt_senf_befund: bool = False    # lws-becken-n1: KOMPAKT_SENF = befund → Senf wieder als Basis im Befund (Rückweg)
    # senf-vorschlag-wie-sm-n1 (Peter 16.12.2026): Standard = auffälliger Senf als Befund-Vorschlag des Abschnitts;
    # KOMPAKT_SENF = hinweis → Rückweg auf 3.35.30 (Normaltext + „Senf auffällig“-Prüfzeile, Senf nur in der Fußleiste)
    kompakt_senf_vorschlag: bool = True
    # kaiscribe-kompakt-ibl-auffaellig-n1 (Peter 17.12.2026, RH 34): auffälliges IB Lab = Vorschlag wie auffälliger Senf;
    # KOMPAKT_IBL_VORSCHLAG = aus → Rückweg (IB Lab nur über die Kette/Abgleich-Zeilen wie 3.35.37)
    kompakt_ibl_vorschlag: bool = True
    # kaiscribe-nachbefund-n1 (Georg 17.12.2026, Konzept §16): Gerüst nur aus den noch nicht befundeten Leistungen (Befundstand
    # der Brücke aus der CAS-Datenbank), Hinweis „… bereits befundet am …“. Je Kürzel (Georg 17.12. 14:00: rg an, kp aus):
    # NACHBEFUND = rg (Standard) | kp, rg | alle | aus (→ wie bisher, alle Leistungen).
    nachbefund: List[str] = field(default_factory=lambda: ["rg"])   # Kürzel; „alle“ = ["*"]; aus = []
    # kaiscribe-nachdiktat-vidierliste-n1 (Georg 29.12.2026): bestehenden Befund aus der Vidierliste per Diktat ändern
    # (nachdiktat.py; braucht die Brücke mit Schalter „nachdiktat“). NACHDIKTAT = aus (Standard) | rg | alle.
    nachdiktat: List[str] = field(default_factory=list)
    # kaiscribe-nachdiktat-mamma-dexa-n1 (Georg 01.01.2027): dasselbe für Mammographie, Brust-Ultraschall und Knochendichte
    # (nd_spezial.py), eigener Schalter; braucht NACHDIKTAT und in der Brücke nachdiktat_mamma_dexa. aus (Standard) | rg | alle.
    nachdiktat_mamma_dexa: List[str] = field(default_factory=list)
    # Phase 2 (Plaza-Mitlauf, 1 Woche nur protokollieren): Pfad der Serienliste des Tages (VM-Export, nur lesen); leer = aus
    plaza_mitlauf: str = r"X:\KaiScribe\Daten\plaza"
    # kaiscribe-stt-tagesdeckel-n1 (Peter 24.11.2026): harter Tagesdeckel Google-Spracherkennung je PC in Minuten Audio
    # (chirp_3 + Live-Anzeige, Wiederholungen mitgezählt; Tageswechsel 00:00 Wien). Normal 15–30 min/Tag → greift nie.
    stt_tagesdeckel_min: int = 240
    # kaiscribe-lektor-einbau-n1 (Peter 26.11.2026 „Go: a“, scharf erst nach geklärten Kosten): zentrale Schalter-Datei
    # des Lektors je Befunder (lektor.py). Fehlt sie → AUS. „aus“ = nie. Für den Testlauf an 451898 kann eine Gast-Kopie
    # auf eine eigene Datei zeigen, ohne den Schalter der Ordi anzufassen.
    lektor_datei: str = "X:\\KaiScribe\\Daten\\lektor.json"
    # kaiscribe-transcribe1-umstellung-n1 (Peter 14.12.2026): Schalter-Datei der Endtext-Spracherkennung je Befunder
    # ({"befunder": {"kp": "transcribe1", "rg": "chirp"}}), alle 30 s neu gelesen; fehlt sie → chirp. „aus“ = immer chirp.
    # Eine Gast-Kopie an 451898 kann auf eine eigene Datei zeigen (Abnahme: Ort/Token gestört), ohne die Ordi anzufassen.
    stt_datei: str = "X:\\KaiScribe\\Daten\\spracherkennung.json"
    # kaiscribe-nur-befund-exe-n1 (Georg 15.12.2026): Nur-Befund-Ansicht wie die Übung „Heute live“ für diese Kürzel
    # (None = Standard aus nur_befund_regeln.json „kuerzel_standard“ = rg; „aus“ = niemand). Notausgang je Arzt zentral:
    # NUR_BEFUND_DATEI ({"rg": "aus"} = alte Ansicht, gelesen beim Fall-Öffnen), Ziel Vidierliste/Schreibraum je Arzt:
    # NUR_BEFUND_ZIEL_DATEI (immer die letzte Einstellung, Georg 12.12.).
    nur_befund: Optional[str] = None
    # kaiscribe-nervensono-n1 (Georg 17.12.2026): Nervendiktat je Arzt – rg (Standard) | rg, kp | alle | aus
    nervensono: Optional[str] = None
    nur_befund_datei: str = "X:\\KaiScribe\\Daten\\nur_befund.json"
    nur_befund_ziel_datei: str = "X:\\KaiScribe\\Daten\\nur_befund_ziel.json"
    # kaiscribe-ganzes-diktat-ordi-n1 (Georg 26.12.2026): Rückweg ohne neue EXE – {"rg": "aus"} → ab dem nächsten Fall wieder
    # wie vor dem ganzen Diktat (schaltet nie ein: das macht nur nur_befund_regeln.json → ganzes_diktat.ordi).
    ganzes_diktat_datei: str = "X:\\KaiScribe\\Daten\\ganzes_diktat.json"
    # kaiscribe-ordi-gleichstand-n1 (Georg 01.01.2027): Rückweg je Funktion – {"rg": {"cursor_nachsatz": "aus"}} → ab dem
    # nächsten Fall ohne diese Funktion (schaltet nie ein). Dazu Merkmal-Datei und Knopfstand der BI-RADS-Auswahl.
    ordi_funktionen_datei: str = "X:\\KaiScribe\\Daten\\ordi_funktionen.json"
    birads_datei: str = "X:\\KaiScribe\\Daten\\birads_merkmale.json"
    birads_an_datei: str = "X:\\KaiScribe\\Daten\\birads_auswahl_an.json"
    # Wortlautliste + gelernte Hörfehler je Arzt ({k} = Kürzel), Auszug des Übungsdienstes; „aus“ = ohne
    befund_texte_datei: str = "X:\\KaiScribe\\Daten\\befund_texte_{k}.json"
    # kaiscribe-schreibraum-umschalter-n1 (Georg 15.12.2026): Umschalter „→ Vidierliste / → Schreibraum“ nur sichtbar und
    # wirksam, wenn die Brücke/der Roboter ihn kann (ris-mods 2.5.46+). SCHREIBRAUM = an | aus (Standard aus: kein Knopf,
    # „zur Korrektur“ wirkungslos, Ziel immer Vidierliste – wie vor dem Umschalter).
    schreibraum: str = "aus"
    # kaiscribe-autostart-ueberall-n1 (Georg 02.12.2026): Lebenszeichen des SM-Wächters je PC/Benutzer (jede Minute
    # <HOST>-<benutzer>.json) + Anmeldung des Starters – liest der Morgen-Check. WAECHTER_ORDNER = aus → nichts schreiben.
    waechter_ordner: str = "X:\\KaiScribe\\Daten\\waechter"
    sm_uebernehmen_taste: str = "ctrl+alt+s"   # Nachtrag 21.11. 21:13: „Übernehmen“ = Senf-Rahmen/[SENF]-Marken weg (aus = keine Taste)
    sm_senf_rahmen: str = "strich"   # senf-je-untersuchung-n1 Nachtrag 2: „strich“ (————Senf————) | „minus“ (----- Senf -----, Rückfall)
    # sm-pause-pegel-rg-n1 (15.12.2026, Georg RH 39): Stille-Schwelle der SM-Pausenerkennung (Peak 0…1), Standard und je
    # Kürzel (PEGEL_STILL_rg = 0.035); der Wächter liest sie alle 30 s neu (wirkt ohne EXE-Tausch/Neustart)
    sm_pegel_still: float = PEGEL_STILL_STANDARD
    sm_pegel_still_kuerzel: Dict[str, float] = field(default_factory=dict)
    maske_tasten: Dict[str, str] = field(default_factory=dict)  # v3.15.0: [MASKE] NAECHSTES_FELD = FF … (überschreibt masken.json)
    maske_tasten_ambient: Dict[str, str] = field(default_factory=dict)  # v3.15.4: [MASKE] AMBIENT_UEBERNEHMEN = PLAY …
    angelegt: bool = False      # Datei fehlte und wurde mit Standardwerten angelegt
    warnungen: List[str] = field(default_factory=list)


def _pegel_wert(roh, name, warnungen):
    """„0.035“ / „0,035“ → float in (0, PEGEL_STILL_DECKEL]; darüber gedeckelt, sonst None (Warnung)."""
    roh = str(roh or "").strip().replace(",", ".")
    if not roh:
        return None
    try:
        x = float(roh)
    except ValueError:
        x = None
    if x is None or not x > 0:
        warnungen.append(f"config.ini: {name} = {roh!r} ist keine Schwelle > 0 — wird ignoriert.")
        return None
    if x > PEGEL_STILL_DECKEL:
        warnungen.append(f"config.ini: {name} = {roh} über {PEGEL_STILL_DECKEL} (Sprache) — gedeckelt.")
        x = PEGEL_STILL_DECKEL
    return x


def pegel_still_aus(sek, warnungen):
    """[SETTINGS] PEGEL_STILL (Standard) und PEGEL_STILL_<kürzel> → (Standard, {kürzel: Schwelle})."""
    standard = _pegel_wert(sek.get("PEGEL_STILL", ""), "PEGEL_STILL", warnungen) or PEGEL_STILL_STANDARD
    je = {}
    for k in sek:
        kl = str(k).lower()
        if kl.startswith("pegel_still_") and len(kl) > len("pegel_still_"):
            x = _pegel_wert(sek.get(k, ""), k.upper(), warnungen)
            if x is not None:
                je[kl[len("pegel_still_"):]] = x
    return standard, je


def pegel_still_lesen(path):
    """Für den Wächter (alle 30 s): config.ini neu lesen → (Standard, {kürzel: Schwelle}) bzw. None (fehlt/fehlerhaft)."""
    parser = configparser.ConfigParser()
    try:
        with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
            parser.read_file(f)
    except (OSError, configparser.Error):
        return None
    if not parser.has_section("SETTINGS"):
        return None
    return pegel_still_aus(parser["SETTINGS"], [])


def _int(sek, name, standard, warnungen):
    roh = sek.get(name, "").strip()
    if not roh:
        return standard
    try:
        return int(roh)
    except ValueError:
        warnungen.append(f"config.ini: {name} = {roh!r} ist keine Zahl — Standardwert {standard} wird verwendet.")
        return standard


ALT_FRIST = 20   # bis 3.23.x mitgelieferter Standard (darunter lief Gemini) — steht in den config.ini der Ordi-PCs


def _an_aus(sek, name, standard, warnungen):
    roh = sek.get(name, "").strip().lower()
    if not roh:
        return standard
    if roh in ("an", "ein", "ja", "1", "true", "gemini"):
        return True
    if roh in ("aus", "nein", "0", "false"):
        return False
    warnungen.append(f"config.ini: {name} = {roh!r} unbekannt (an|aus) — {'an' if standard else 'aus'} wird verwendet.")
    return standard


ANBIETER = ("gemini", "anthropic")   # später: lokales Modell (VM) als dritter Anbieter


def _anbieter(sek, name, standard, warnungen):
    roh = sek.get(name, "").strip().lower()
    if not roh:
        return standard
    if roh not in ANBIETER:
        warnungen.append(f"config.ini: {name} = {roh!r} unbekannt (gemini|anthropic) — gemini wird verwendet.")
        return "gemini"
    return roh


def load_config(path):
    """Liest config.ini; legt sie an, wenn sie fehlt. Wirft nur KonfigFehler (Syntaxfehler)."""
    cfg = Config()
    if not os.path.exists(path):
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(STANDARD_INHALT)
            cfg.angelegt = True
        except OSError as e:
            cfg.warnungen.append(f"config.ini fehlte und konnte nicht angelegt werden ({e}) — Standardwerte aktiv.")
        return cfg

    parser = configparser.ConfigParser()
    try:
        with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
            parser.read_file(f)
    except configparser.Error as e:
        raise KonfigFehler(
            "Die Datei 'config.ini' ist fehlerhaft und kann nicht gelesen werden.\n\n"
            f"Pfad: {path}\n\nDetails: {e}\n\n"
            "Bitte die Datei korrigieren oder löschen — beim nächsten Start wird sie neu angelegt.") from e

    if not parser.has_section("SETTINGS"):
        cfg.warnungen.append("config.ini enthält keinen Abschnitt [SETTINGS] — Standardwerte aktiv.")
        return cfg
    sek = parser["SETTINGS"]
    cfg.llm_provider = (sek.get("LLM_PROVIDER", "") or cfg.llm_provider).strip().lower()
    cfg.llm_model = (sek.get("LLM_MODEL", "") or cfg.llm_model).strip()
    cfg.api_key = sek.get("API_KEY", "").strip().replace('"', '')
    cfg.rag_beispiele = _int(sek, "RAG_BEISPIELE", 0, cfg.warnungen)
    cfg.llm_anbieter = _anbieter(sek, "LLM_ANBIETER", "anthropic", cfg.warnungen)
    cfg.llm_anbieter_korrektur = _anbieter(sek, "LLM_ANBIETER_KORREKTUR", "", cfg.warnungen)
    cfg.anthropic_modell = (sek.get("ANTHROPIC_MODELL", "") or cfg.anthropic_modell).strip()
    cfg.anthropic_frist = max(3, _int(sek, "ANTHROPIC_FRIST", 45, cfg.warnungen))
    if cfg.anthropic_frist == ALT_FRIST:   # ohne-gemini-n1: alte Standardzeile „ANTHROPIC_FRIST = 20“ der PCs → neuer Standard
        cfg.anthropic_frist = 45
    cfg.ki_rueckfall = _an_aus(sek, "KI_RUECKFALL", False, cfg.warnungen)
    cfg.lauf_ordner = (sek.get("LAUF_ORDNER", "") or cfg.lauf_ordner).strip().strip('"')
    cfg.ibl_ablage = (sek.get("IBL_ABLAGE", "") or cfg.ibl_ablage).strip().strip('"')
    if "SENF_ANZEIGE" in sek:
        cfg.senf_anzeige = _senf.kuerzel_liste(sek.get("SENF_ANZEIGE", ""))  # kp | kp, mh | [kp] | aus
    cfg.senf_ordner = (sek.get("SENF_ORDNER", "") or cfg.senf_ordner).strip().strip('"')
    cfg.schein_ordner = (sek.get("SCHEIN_ORDNER", "") or cfg.schein_ordner).strip().strip('"')
    if "SM_SENF" in sek:
        cfg.sm_senf = _senf.kuerzel_liste(sek.get("SM_SENF", ""))      # kp | kp, mh | aus
    if "SM_IBL" in sek:
        cfg.sm_ibl = _senf.kuerzel_liste(sek.get("SM_IBL", ""))
    if "SM_BIRADS" in sek:
        cfg.sm_birads = _senf.kuerzel_liste(sek.get("SM_BIRADS", ""))  # alle | kp, ben13 | aus
    if "CHIRP_SM" in sek:
        cfg.chirp_sm = _senf.kuerzel_liste(sek.get("CHIRP_SM", ""), standard=())   # kp | kp, rg | aus
    if "LIVE_ANZEIGE_AUS" in sek:
        cfg.live_anzeige_aus = _senf.kuerzel_liste(sek.get("LIVE_ANZEIGE_AUS", ""), standard=())  # kp | kp, rg | aus
    if "KOMPAKT" in sek:                 # kaiscribe-kompakt-n1: kp | kp, rg | aus
        cfg.kompakt = _senf.kuerzel_liste(sek.get("KOMPAKT", ""), standard=())
    if "KOMPAKT_SENF" in sek:            # kaiscribe-kompakt-lws-becken-n1: hinweis (Standard) | befund (alter Weg)
        cfg.kompakt_senf_befund = str(sek.get("KOMPAKT_SENF", "") or "").strip().lower() == "befund"
        cfg.kompakt_senf_vorschlag = str(sek.get("KOMPAKT_SENF", "") or "").strip().lower() != "hinweis"
    if "KOMPAKT_IBL_VORSCHLAG" in sek:   # kaiscribe-kompakt-ibl-auffaellig-n1: an (Standard) | aus (Rückweg)
        cfg.kompakt_ibl_vorschlag = str(sek.get("KOMPAKT_IBL_VORSCHLAG", "") or "").strip().lower() not in (
            "aus", "nein", "0", "false", "off")
    if "NACHBEFUND" in sek:              # kaiscribe-nachbefund-n1: an (Standard) | aus (Rückweg: Gerüst aus allen Leistungen)
        roh = str(sek.get("NACHBEFUND", "") or "").strip().lower()
        cfg.nachbefund = ["*"] if roh in ("alle", "*", "an", "ja") else _senf.kuerzel_liste(roh, standard=())
    if "NACHDIKTAT" in sek:              # kaiscribe-nachdiktat-vidierliste-n1: aus (Standard) | rg | alle
        roh = str(sek.get("NACHDIKTAT", "") or "").strip().lower()
        cfg.nachdiktat = ["*"] if roh in ("alle", "*") else _senf.kuerzel_liste(roh, standard=())
    if "NACHDIKTAT_MAMMA_DEXA" in sek:   # kaiscribe-nachdiktat-mamma-dexa-n1: aus (Standard) | rg | alle
        roh = str(sek.get("NACHDIKTAT_MAMMA_DEXA", "") or "").strip().lower()
        cfg.nachdiktat_mamma_dexa = ["*"] if roh in ("alle", "*") else _senf.kuerzel_liste(roh, standard=())
    if "GERUEST_AUS" in sek:             # kaiscribe-geruest-unauffaellig-plaza-n1: rg | alle | (leer = niemand)
        roh = str(sek.get("GERUEST_AUS", "") or "").strip().lower()
        cfg.geruest_aus = ["*"] if roh in ("alle", "*") else _senf.kuerzel_liste(roh, standard=())
    if "PLAZA_MITLAUF" in sek:           # Phase 2 Mitlauf: Ordner der Serienliste (leer/aus = aus)
        roh = str(sek.get("PLAZA_MITLAUF", "") or "").strip()
        cfg.plaza_mitlauf = "" if roh.lower() in ("", "aus", "0") else roh
    cfg.stt_tagesdeckel_min = _int(sek, "STT_TAGESDECKEL_MIN", 240, cfg.warnungen)
    if cfg.stt_tagesdeckel_min <= 0:      # tagesdeckel-n1: kein „aus“ – ohne Deckel gäbe es bei chirp_3 keine Grenze
        cfg.warnungen.append(f"config.ini: STT_TAGESDECKEL_MIN = {cfg.stt_tagesdeckel_min} — muss > 0 sein, "
                             "Standardwert 240 wird verwendet.")
        cfg.stt_tagesdeckel_min = 240
    cfg.lektor_datei = (sek.get("LEKTOR_DATEI", "") or cfg.lektor_datei).strip().strip('"')
    cfg.stt_datei = (sek.get("STT_DATEI", "") or cfg.stt_datei).strip().strip('"')
    cfg.waechter_ordner = (sek.get("WAECHTER_ORDNER", "") or cfg.waechter_ordner).strip().strip('"')
    if "NUR_BEFUND" in sek:              # kaiscribe-nur-befund-exe-n1: rg | rg, kp | aus
        cfg.nur_befund = str(sek.get("NUR_BEFUND", "") or "").strip() or None
    if "NERVENSONO" in sek:              # kaiscribe-nervensono-n1: rg | rg, kp | alle | aus (leer = Standard rg)
        cfg.nervensono = str(sek.get("NERVENSONO", "") or "").strip() or None
    cfg.nur_befund_datei = (sek.get("NUR_BEFUND_DATEI", "") or cfg.nur_befund_datei).strip().strip('"')
    cfg.ganzes_diktat_datei = (sek.get("GANZES_DIKTAT_DATEI", "") or cfg.ganzes_diktat_datei).strip().strip('"')
    cfg.ordi_funktionen_datei = (sek.get("ORDI_FUNKTIONEN_DATEI", "") or cfg.ordi_funktionen_datei).strip().strip('"')
    cfg.birads_datei = (sek.get("BIRADS_DATEI", "") or cfg.birads_datei).strip().strip('"')
    cfg.birads_an_datei = (sek.get("BIRADS_AN_DATEI", "") or cfg.birads_an_datei).strip().strip('"')
    cfg.befund_texte_datei = (sek.get("BEFUND_TEXTE_DATEI", "") or cfg.befund_texte_datei).strip().strip('"')
    cfg.nur_befund_ziel_datei = (sek.get("NUR_BEFUND_ZIEL_DATEI", "") or cfg.nur_befund_ziel_datei).strip().strip('"')
    r = str(sek.get("SCHREIBRAUM", "") or cfg.schreibraum).strip().lower()
    cfg.schreibraum = "an" if r in ("an", "ja", "1", "ein", "true") else "aus"
    cfg.sm_uebernehmen_taste = (sek.get("SM_UEBERNEHMEN_TASTE", "") or cfg.sm_uebernehmen_taste).strip().lower()
    r = (sek.get("SM_SENF_RAHMEN", "") or cfg.sm_senf_rahmen).strip().lower()
    cfg.sm_senf_rahmen = r if r in ("strich", "minus") else "strich"
    cfg.sm_pegel_still, cfg.sm_pegel_still_kuerzel = pegel_still_aus(sek, cfg.warnungen)
    # v3.15.0 (Peter 14.10., Mammo-Maske): Tastenbelegung der Maske, z. B. [MASKE] NAECHSTES_FELD = FF INSTR
    if parser.has_section("MASKE"):
        for name in ("NAECHSTES_FELD", "VORIGES_FELD", "UEBERNEHMEN", "MASKE_UMSCHALTEN"):
            wert = parser["MASKE"].get(name, "").strip()
            if wert:
                cfg.maske_tasten[name.lower()] = wert
            wert = parser["MASKE"].get("AMBIENT_" + name, "").strip()   # v3.15.4: SpeechMike Ambient (ohne F1–F4)
            if wert:
                cfg.maske_tasten_ambient[name.lower()] = wert
    return cfg


def einmalig(merker_pfad, text):
    """Merker für einmalige Hinweise (Umbau Schritt 24, Gutachten P3-4): True genau beim ersten Mal je Hinweistext.
    Der Merker liegt in %APPDATA%\\KaiScribe (überlebt EXE-Updates). Lesefehler → Hinweis zeigen;
    Schreibfehler → trotzdem zeigen (lieber einmal zu oft als nie)."""
    schluessel = hashlib.sha1((text or "").encode("utf-8")).hexdigest()
    try:
        with open(merker_pfad, encoding="utf-8") as f:
            gesehen = set(json.load(f))
    except (OSError, ValueError, TypeError):
        gesehen = set()
    if schluessel in gesehen:
        return False
    gesehen.add(schluessel)
    try:
        os.makedirs(os.path.dirname(merker_pfad) or ".", exist_ok=True)
        with open(merker_pfad, "w", encoding="utf-8") as f:
            json.dump(sorted(gesehen), f)
    except OSError:
        pass
    return True
