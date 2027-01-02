## KaiScribe (Windows-EXE, bis 3.19 „RaKScribe“) - (c) 2025-2026 Dr. Peter Kalmar - Licensed under GPLv3
# Diktat → strukturierter Befund. STT: Google Streaming (Live-Anzeige) + chirp_3 (Endtext); LLM: Gemini 3.5 Flash (EU).
# Diese Datei = Oberfläche + main() (Umbau 06.10.2026). Logik ohne UI in: config, keys, detect, stt, gemini, pipeline,
# aufnahme, jobstate, clipboard_win, befund_regeln, normalbypass, misheard. Beim Import passiert nichts (init_runtime).

import sys as _sys_start
if __name__ == "__main__" and "--sm-waechter-wachhund" in [str(_a).lower() for _a in _sys_start.argv[1:]]:
    # sm-waechter-eingefroren-n1: der Wachhund des SM-Wächters ist ein schlanker eigener Prozess – ohne Tk, Audio, KI
    import wachhund as _wh_start
    _sys_start.exit(_wh_start.main(_sys_start.argv[1:]) or 0)

import keyboard
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
import sounddevice as sd
import threading
from queue import Queue as _Queue   # ergaenzung-ohne-ins-n1: Abschnitte der Reihe nach einfügen
import os
import sys
import time
import markdown
import re
import win32clipboard
import json
import sqlite3
import traceback
import gemini as _gem  # Umbau Schritt 14: Gemini-Request, parts-Join, Vollständigkeit, Retry
import stt as _stt  # Umbau Schritt 13: chirp_3, Segmentierung 50 s/4 s, Overlap-Stitch, Phrasenlisten
import detect as _detect  # Umbau Schritt 12: Vorlagen-Erkennung + Befundtitel (reine Funktionen)
import keys as _keys  # Umbau Schritt 11: Praxis-Schlüssel, STT-Credentials, Token-Cache
import config as _cfg  # Umbau Schritt 10 (Gutachten P2-4): config.ini mit Standardwerten
import befund_regeln as br  # v3.2: Regionen-Trenner, Ergebnis-Nummerierung, Prompt-Versionswahl (Sync: befundRegeln.ts)
import normalbypass as _nb  # v3.2 (Peter 05.10.): strenger Normalbefund-Bypass (Sync: normalbypass.ts)
import jobstate as _js  # Umbau Schritt 4 (Gutachten P1-2/P2-5): Zustandsmaschine F10/F9 + Generationsnummer je Lauf
import aufnahme as _af  # Umbau Schritt 6 (Gutachten P1-4): Mikrofon getrennt von der Streaming-Live-Anzeige
import einfuegen as _einf  # v3.5: Diktat an der Cursor-Stelle in den Befund einfügen
import befundfeld as _bf  # 3.19.16: Befundfeld nie still überschreiben – Ergänzung, Clear all/Reset/Restructure
import korrektur as _korr  # v3.4: Nur-Text-Modus (Call 0 wie Web-App)
import llm_anbieter as _la  # kaiscribe-haiku-ab-n1: LLM_ANBIETER gemini | anthropic (maskiert, Rückfall Gemini)
import nutzung as _nutz  # kaiscribe-sonnet-n2: Zähler Claude/Rückfall/Chirp-Sekunden + Tagesbericht (ohne Patientendaten)
import pipeline as _pl  # Umbau Schritt 5: Mehr-Regionen-Befund zusammensetzen (Gutachten P2-6)
import protokoll as _prot  # Umbau Schritt 23: begrenztes Log, Diktatinhalt nur im Debug-Modus
import clipboard_win as _cb  # v3.2.3 (Gutachten P1-1): Zwischenablage mit Wiederholung + Gegenlesen
import speechmike as _sm  # v3.8.0: SpeechMike-Tasten + LEDs direkt (hidapi), ohne Konfiguration in SpeechControl
import segmente as _seg  # v3.8.0: Diktat-Anzeige mit reparierten Abschnitten nach SpeechMike-Pausen
import fensterziel as _fz  # v3.8.0: EOL fügt ins zuletzt aktive Fremdfenster (SpeechMagic/RIS) ein
import senf_anzeige as _senf  # kaiscribe-senf-anzeige-n1: Opus-Senf als schreibgeschützter Hinweis (nur kp, nur lesen)
import sm_einfuegen as _sme  # senf-ibl-speechmagic-paste-n1: Senf + auffällige IB-Lab-Sätze ins SpeechMagic-Fenster (nur kp)
import cas_auftrag as _cas  # v3.10.0: CAS-Auftrag der RaKScribe-Brücke — EOL schreibt eine Datei statt Strg+V
import cas_vorlagen as _cv  # v3.12.0: CAS-Leistungen als Vorrang-Hinweis für die Vorlagenwahl
import ibl_bausteine as _ibl  # v3.13.0: IB-Lab-Vorbefund-Bausteine der Brücke — nach der KI wörtlich einsetzen
import bereitschaft as _bs  # v3.11.0: wartet minimiert auf das nächste CAS-Diktat (Autostart, Einzelinstanz)
import maske as _mk  # v3.15.0: Mammo-Maske — Felder per SpeechMike-Taste, Vorbefund schon eingetragen (ohne KI)
import audiodatei as _ad  # v3.16.0: „Audio laden“ + WAV-Modus (Audio-Datei statt Mikrofon, echtes STT + Gemini)
import stt_deckel as _deckel  # kaiscribe-stt-tagesdeckel-n1: harter Tagesdeckel + Schleifenbremse Google-Spracherkennung
import lektor as _lk  # kaiscribe-lektor-einbau-n1: Lektor (Opus 5.6, Konto A) nach dem Befund, nur über den Wächter, Schalter AUS
import umzug as _umzug  # kaiscribe-umzug-n1-exe: %APPDATA%\\RaKScribe → KaiScribe, X:\\KaiScribe vor X:\\RaKScribe
import lebenszeichen as _lz  # kaiscribe-autostart-ueberall-n1: Wächter-Zeilen mit PC/Benutzer + Lebenszeichen je Minute auf X:
import nervensono as _ns  # kaiscribe-nervensono-n1: Nervendiktat im ganzen System (Arzt-Schalter NERVENSONO)
import normalgeruest as _ng  # kaiscribe-geruest-unauffaellig-plaza-n1: Normal-Gerüst, Sprachbefehle, Live-Check rechts
import notiz_hermes as _nh      # kaiscribe-notiz-hermes-n1: „Notiz an Hermes: …“ nie im Befund, je Notiz eine Datei auf X:
import tagesliste_ordi as _tlo  # kaiscribe-besprochenes-bauen-n3: §9 Tagesliste Wortlaute auch aus der Ordi (X:, maskiert)
import plaza_mitlauf as _plaza  # kaiscribe-geruest-n2: Plaza-Mitlauf (nur lesen/protokollieren)
import kompakt as _kp  # kaiscribe-kompakt-n1: KaiScribe Kompakt – ein Fenster, vorbefüllt (Senf/IB Lab/Vara), Lämpchen
import absturz as _abs  # sm-waechter-eingefroren-n1: faulthandler + Ausnahme-Haken im Wächter-Prozess (Beleg nach Absturz)
import nur_befund as _nbf  # kaiscribe-nur-befund-exe-n1: Nur-Befund-Rechnung (gemeinsam mit der Übung)
import seitenregel as _sr  # kaiscribe-seite-aus-plaza-bild-n1: Seite aus dem R/L-Marker der Plaza-Bilder (Stufe „bild“)
import rho_auto as _ra  # kaiscribe-rho-immer-automatisch-n1: Rho-Schlussbefund von selbst (Georg 31.12.2026)
import nb_sitzung as _nbs  # kaiscribe-nur-befund-exe-n1: Nur-Befund-Ablauf der EXE (Tk-frei)
import druckansicht as _druck  # kaiscribe-besprochenes-bauen-n1: Befund-Vorschau (Druckansicht) vor EOL, nur Ansicht
import nachdiktat as _nd  # kaiscribe-nachdiktat-vidierliste-n1: bestehenden Befund aus der Vidierliste per Diktat ändern
import nachbefund as _nachb  # kaiscribe-nachbefund-n1: Gerüst nur aus den noch nicht befundeten Leistungen (Konzept §16)
import contextlib as _contextlib
import types as _types
import wachhund as _wh  # sm-waechter-eingefroren-n1: Wachhund von außen (Lebenszeichen alt / pid weg → Wächter neu)

# =========================================================================
# === PFAD-LOGIK ===
# =========================================================================
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
    RESOURCES_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    # Wenn sich das Skript im Unterordner "source_code" befindet, verweisen wir auf das Hauptverzeichnis
    if os.path.basename(BASE_DIR) == "source_code":
        BASE_DIR = os.path.dirname(BASE_DIR)
    RESOURCES_DIR = BASE_DIR

# --- LOGGING SYSTEM ---
# kaiscribe-umzug-n1-exe: Dateiname bleibt rakscribe.log – die Abnahme-Werkzeuge (ris-mods Teststrecke, diktat_e2e,
# mammo_probe) lesen ihn neben der EXE; Umbenennen erst zusammen mit ihnen.
LOG_FILE_PATH = os.path.join(BASE_DIR, 'rakscribe.log')

def log(*args):
    # Umbau Schritt 23 (Gutachten P2-14): rakscribe.log begrenzt (5 × 1 MB, protokoll.py); Diktatinhalte nur mit
    # RAKSCRIBE_DEBUG=1 (Aufrufer nutzen _prot.diktat(text)).
    try:
        msg = " ".join(str(arg) for arg in args)
        try:
            sys.__stdout__.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")
            sys.__stdout__.flush()
        except Exception:
            pass
        _prot.datei_logger(LOG_FILE_PATH).info(msg)
    except Exception:
        pass

def log_exception(label):
    try:
        tb = traceback.format_exc()
        log(f"EXCEPTION - {label}:\n{tb}")
    except:
        pass

# Override built-in print to automatically write to our log file
print = log

# Umbau Schritt 16 (Gutachten P2-1): beim Import passiert nichts — Start-Initialisierung in init_runtime() (main).
# Bis dahin gelten diese Standardwerte (Tests/Selbsttest setzen sie über init_runtime()).
google_speech_available = False
speech = None                    # google.cloud.speech (in init_runtime geladen)


CONFIG_FILE_PATH = os.path.join(BASE_DIR, 'config.ini')


def app_version():
    """Versionsnummer aus der Datei VERSION (Umbau Schritt 21: EINE Quelle für EXE-Titel, Badge, Web, Release-Tag).
    In der EXE gebündelt (--add-data VERSION), in der Entwicklung im Repo-Root."""
    for d in (RESOURCES_DIR, BASE_DIR):
        try:
            with open(os.path.join(d, "VERSION"), encoding="utf-8") as f:
                v = f.read().strip()
            if v:
                return v
        except OSError:
            continue
    return "?"

# =========================================================================
# === CONFIG LOADING === (Umbau Schritt 10: config.py — Standardwerte, nur Syntaxfehler sind fatal)
# =========================================================================
CFG = _cfg.Config()  # Standardwerte; init_runtime() liest config.ini
LLM_PROVIDER = CFG.llm_provider
LLM_MODEL = CFG.llm_model
API_KEY = CFG.api_key

# --- STT Engines Initialisierungs-Logik ---
# Schlüssel: seit v3.2.3 ausschließlich der Praxis-Schlüssel (Gemini + STT in EINER Datei): kaiscribe-praxis-key.json,
# Rückfall rakscribe-praxis-key.json (keys.py). USER_KEY_DIR = %APPDATA%\\KaiScribe — init_runtime() setzt ihn nach dem
# einmaligen Kopieren aus %APPDATA%\\RaKScribe neu (umzug.py).
_read_text_robust = _keys.read_text_robust
USER_KEY_DIR, USER_KEY_PATH = _keys.user_key_paths()


def _schluessel_benutzerpfad():
    """v3.16.0: im WAV-Modus darf --schluessel auf eine vorhandene Schlüsseldatei zeigen (nur gelesen, nie kopiert
    oder gelöscht); sonst der per Menü geladene Schlüssel in %APPDATA%\\KaiScribe wie bisher."""
    extra = os.environ.get("RAKSCRIBE_WAV_SCHLUESSEL") if wav_modus() else None
    return extra if extra else USER_KEY_PATH


def _praxis_key_path():
    return _keys.praxis_key_path(BASE_DIR, _schluessel_benutzerpfad())


def _load_praxis_key():
    """(gemini_key, stt_dict) aus dem Praxis-Schlüssel (keys.py)."""
    return _keys.load_praxis_key(BASE_DIR, _schluessel_benutzerpfad(), log=print)


def _load_vertex_key():
    return _keys.load_vertex_key(BASE_DIR, _schluessel_benutzerpfad(), log=print)


speech_client = None
GOOGLE_CONFIG = None
STREAMING_CONFIG = None
_SA_CREDENTIALS = None
_STT_TOKEN_CACHE = _keys.SttTokenCache()

def init_google_speech():
    global speech_client, GOOGLE_CONFIG, STREAMING_CONFIG
    if speech_client is not None:
        return True
    if not google_speech_available:
        print("[INIT] Google Cloud Speech Bibliotheken nicht installiert.")
        return False
    # v3.2.3 (Peter 06.10.): STT-Schlüssel NUR aus dem Praxis-Schlüssel (keys.py). Die alten Einzeldateien
    # (rakscribe-stt-key.json/.b64, config.ini GOOGLE_JSON_FILENAME) sind rotiert und werden nicht mehr gelesen.
    global _SA_CREDENTIALS
    _gk, _pstt = _load_praxis_key()
    if not _pstt:
        print(f"[INIT] Keine STT-Credentials: {_keys.PRAXIS_KEY_NAME} fehlt (neben der EXE oder per Menü laden).")
        return False
    credentials = _keys.stt_credentials(_pstt)
    _SA_CREDENTIALS = credentials
    _STT_TOKEN_CACHE.leeren()  # neuer Schlüssel → kein Token des alten Service-Accounts weiterverwenden
    try:
        # kaiscribe-live-anzeige-eu-n1: Live-Anzeige nur über den EU-Endpunkt (eu-speech.googleapis.com), nie global
        speech_client = speech.SpeechClient(credentials=credentials, client_options=_stt.live_client_options())
        print(f"[INIT] Live-Anzeige (Speech v1) über {_stt.client_host(speech_client) or _stt.LIVE_API_ENDPOINT} (EU)")
        
        GOOGLE_CONFIG = speech.RecognitionConfig(
            encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
            sample_rate_hertz=16000, 
            language_code="de-DE",
            model="latest_long",
            use_enhanced=True,
            enable_automatic_punctuation=True,
            speech_contexts=[
                speech.SpeechContext(
                    phrases=_stt.medical_phrases(),
                    boost=10.0
                )
            ]
        )
        
        STREAMING_CONFIG = speech.StreamingRecognitionConfig(
            config=GOOGLE_CONFIG,
            interim_results=True 
        )
        
        print("[INIT] Google SpeechClient erfolgreich initialisiert. [OK]")
        return True
    except Exception as e:
        print(f"[INIT] Fehler bei Google SpeechClient Initialisierung: {e}")
        return False

# --- LLM Client Initialisierung ---
openai_client = None
VERTEX_ENDPOINT = _gem.VERTEX_ENDPOINT  # Umbau Schritt 14: Gemini-Aufruf in gemini.py


def _init_llm():
    global openai_client
    try:
        if LLM_PROVIDER == 'gemini':
            if _load_vertex_key():
                print(f"[INIT] Gemini-Client via Vertex AI API-Key konfiguriert (Modell: {LLM_MODEL}) [OK]")
            else:
                print(f"[WARN] Kein Gemini-Key — {_keys.PRAXIS_KEY_NAME} laden.")
        elif LLM_PROVIDER == 'openai':
            key = API_KEY if API_KEY else os.environ.get("OPENAI_API_KEY", "")
            if not key:
                print("[WARN] Kein OpenAI API-Key gefunden in config.ini oder OPENAI_API_KEY Umgebungsvariable.")
            from openai import OpenAI  # v3.3.2: nur laden, wenn LLM_PROVIDER = openai (Startzeit)
            openai_client = OpenAI(
                api_key=key if key else "dummy_key"
            )
            print(f"[INIT] OpenAI-Client konfiguriert (Modell: {LLM_MODEL}) [OK]")
        else:
            print("[WARN] Unbekannter oder nicht unterstützter LLM-Provider konfiguriert.")
    except Exception as e:
        messagebox.showerror("LLM Client Fehler", f"Fehler bei Initialisierung des LLM-Clients:\n{e}")

PROMPT_QUELLE = ""
PROMPT_HINWEIS = ""


def load_prompt_template(filename="radiology_prompt.txt"):
    """v3.2: versionierte Prompt-Wahl. Eingebaut = radiology_prompt.txt aus dem EXE-Bundle (Release-Stand).
    radiology_prompt_v4.txt / radiology_prompt.txt neben der EXE gewinnen nur noch, wenn ihr Versionsmarker
    (<!-- RAKSCRIBE_PROMPT_VERSION: … -->) mindestens so neu ist wie der eingebaute — eine alte Datei
    (z.B. früher im Prompt-Editor gespeichert) überlebt so kein Update mehr still."""
    global PROMPT_QUELLE, PROMPT_HINWEIS
    try:
        def _lies(pfad):
            return _read_text_robust(pfad) if os.path.exists(pfad) else ""
        builtin = _lies(os.path.join(RESOURCES_DIR, filename))
        lokale = [(name, _lies(os.path.join(BASE_DIR, name))) for name in ("radiology_prompt_v4.txt", filename)]
        # kosten-je-befund-n1: waehle_prompt liefert LF (der Windows-Bau bündelt CRLF → sonst kein Prompt-Cache)
        text, PROMPT_QUELLE, PROMPT_HINWEIS = br.waehle_prompt(builtin, lokale)
        print(f"[INIT] Befund-Prompt {br.prompt_version(text) or '(ohne Version)'} aus {PROMPT_QUELLE or '-'}")
        if PROMPT_HINWEIS:
            print(f"[INIT] {PROMPT_HINWEIS}")
        if not text:
            raise FileNotFoundError(filename)
        return text
    except FileNotFoundError:
        return (
            "<role>Radiologe-Assistent</role>\n"
            "<instructions>\n"
            "Du bist ein präziser radiologischer Befundungsassistent. Strukturiere das Diktat "
            "unter Verwendung des bereitgestellten Normalbefund-Templates und orientiere dich für "
            "den Schreibstil und die Formatierung strikt an den Praxisbeispielen.\n"
            "</instructions>\n"
            "<normalbefund_template>\n"
            "{template_body}\n"
            "</normalbefund_template>\n\n"
            "{examples}\n\n"
            "<diktat>\n"
            "{roh_text}\n"
            "</diktat>"
        )
    except Exception as e:
        messagebox.showerror("Fehler", f"Fehler beim Laden der Prompt-Datei: {e}")
        return ""

INITIAL_PROMPT_CONTENT = ""  # init_runtime(): load_prompt_template()

SYS_MSG = _gem.SYS_MSG  # wortgleich zur Web-App (tests/offline/befund_regeln_test.py prüft das)
# v3.2: RAG-Few-Shots aus practice_reports.db — Standard AUS (A/B 05.10.: alte Praxisbefunde ohne Nummerierung
# verschlechtern Format/Standardtext, Telegram-Referenz arbeitet ohne Beispiele). config.ini RAG_BEISPIELE = 1 schaltet ein.
RAG_BEISPIELE = 0  # init_runtime(): config.ini RAG_BEISPIELE

# v3.1: Fehlhör-Liste (misheard_words.json neben der EXE, sonst Bundle/Repo) — gleiche Datei und
# gleiche Semantik wie die Web-App (web_app/src/misheard.ts). auto-Regeln ersetzen deterministisch
# im chirp_3-Volltranskript, llm-Regeln gehen als <stt_hinweise> in den Gen-Prompt.
_misheard, MISHEARD_COMPILED, MISHEARD_HINTS = None, [], ""
MISHEARD_WEB_BLOCK = ""  # v3.4: Fehlhör-Block für Call 0 (Nur-Text-Modus), wortgleich zur Web-App
MISHEARD_DATEN = {}       # kaiscribe-fehlhoer-lernen-n1: ganze Liste (hint-Regeln → rote Prüfzeilen)


def _init_misheard():
    global _misheard, MISHEARD_COMPILED, MISHEARD_HINTS, MISHEARD_WEB_BLOCK, MISHEARD_DATEN
    try:
        import misheard as _mh
        daten = _mh.load(BASE_DIR)
        _misheard, MISHEARD_COMPILED, MISHEARD_HINTS = _mh, _mh.compile_rules(daten), _mh.prompt_block(daten)
        MISHEARD_WEB_BLOCK = _mh.prompt_block_web(daten)
        MISHEARD_DATEN = daten
        # kaiscribe-fehlhoer-lernen-n1: „hint-Regeln“ in dieser Zeile = EXE kennt mode 'hint' – daran erkennt der
        # Nachtlauf (tools/fehlhoer/nacht.py), dass er hint-Regeln nach X: verteilen darf (ältere EXE würden sie im
        # Nur-Text-Call-0 als „automatisch korrigieren“ lesen).
        n_hint = sum(1 for r in daten.get("rules", []) if r.get("mode") == "hint")
        print(f"[INIT] Fehlhör-Liste {daten.get('version')}: {len(MISHEARD_COMPILED)} auto-Regeln, {n_hint} hint-Regeln "
              f"aus {daten.get('_path')}")
    except Exception as _e_mh:
        print(f"[INIT] Fehlhör-Liste nicht geladen: {_e_mh}")
        _misheard, MISHEARD_COMPILED, MISHEARD_HINTS, MISHEARD_DATEN = None, [], "", {}


def misheard_hint_zeilen(text):
    """kaiscribe-fehlhoer-lernen-n1: rote Prüfzeilen für unsichere Verhörer (mode 'hint'); nie ersetzen."""
    if not text or _misheard is None or not MISHEARD_DATEN:
        return []
    return _misheard.hint_pruefzeilen(text, MISHEARD_DATEN)


def apply_misheard(text):
    """Deterministische Fehlhör-Korrektur (mode 'auto'); ohne Liste unverändert."""
    if not text or not MISHEARD_COMPILED:
        return text
    fixed = _misheard.apply(text, MISHEARD_COMPILED)
    if fixed != text:
        print(f"[MISHEARD] auto-korrigiert: {_prot.diktat(text)} -> {_prot.diktat(fixed)}")
    return fixed

def load_templates():
    """v3.2.2 (Peter 05.10.: keine Extradateien): templates.json ist IN der EXE gebündelt und gewinnt immer.
    Eine alte templates.json neben der EXE wird ignoriert (sie stammte aus früheren Releases und hätte
    neuere Standardbefunde überdeckt). Ohne Bundle (Entwicklung): Datei neben dem Skript bzw. Repo-Root."""
    cands = []
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        cands.append(os.path.join(meipass, "templates.json"))
    here = os.path.dirname(os.path.abspath(__file__))
    cands += [os.path.join(BASE_DIR, "templates.json"), os.path.join(here, "..", "templates.json")]
    for path in cands:
        if os.path.exists(path):
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                print(f"[INIT] Vorlagen: {len(data)} aus {path}")
                return data
            except Exception:
                continue
    return {}

RADIOLOGY_TEMPLATES = {}  # init_runtime(): load_templates()
DISPLAY_NAMES = []
# v3.15.0 (Peter 14.10.): Masken (masken.json, gebündelt) + Tastenbelegung (config.ini [MASKE] überschreibt)
MASKEN = {}  # init_runtime(): _mk.laden()
MASKE_TASTEN = {}  # Taste → Aktion, z. B. {"FF": "naechstes_feld"}
MASKE_TASTEN_AMBIENT = {}  # v3.15.4: SpeechMike Ambient (ohne F1–F4): Play = übernehmen, Command = Maske aus/an


def maske_def(name="mammographie"):
    return ((MASKEN or {}).get("masken") or {}).get(name) or {}
# Region nicht erkannt → Vorlage „allgemein“ aus templates.json (v3.2 Peter 05.10.: kein Skelett-Standardtext).
# Umbau Schritt 24 (Gutachten P3-1): die doppelt gepflegte Kopie ALLGEMEIN_FALLBACK entfällt.

def detect_template(text):
    """Vorlagen-Erkennung (detect.py) mit den gebündelten Vorlagen."""
    return _detect.detect_template(text, RADIOLOGY_TEMPLATES)


derive_untersuchungs_titel = _detect.derive_untersuchungs_titel


def classify_report(text):
    text_lower = text.lower()
    categories = {
        "Mammographie": ["mammographie", "mamma", "screening"],
        "LWS": ["lws", "lendenwirbel", "lumbal", "l4/5", "l5/s1"],
        "HWS": ["hws", "halswirbel", "cervical", "hwk"],
        "BWS": ["bws", "brustwirbel", "thorakal", "bwk"],
        "Thorax": ["thorax", "röntgen thorax", "lunge", "pulmo", "cor", "rö-th"],
        "Knie": ["knie", "gonarthrose", "meniskus", "patella"],
        "Schulter": ["schulter", "rotatorenmanschette", "humerus", "omarthrose"],
        "Sonographie Abdomen": ["sono abd", "sonografie abd", "ultraschall abd"],
        "Sonographie Schilddrüse": ["sono schild", "sonografie schilddrüse"],
        "Hüfte": ["hüft", "coxarthrose", "acetabulum"],
        "Sprunggelenk/Fuß": ["sprunggelenk", "calcaneus", "tarsus", "fuß", "zehe"],
        "Hand/Finger/Handgelenk": ["hand", "handgelenk", "karpaltunnel", "finger", "scaphoideum"],
        "CT": ["ct", "computertomographie", "cct"],
        "MRT": ["mrt", "mr des", "mr der", "mr des gehirns", "mr der lws"],
    }
    
    matched = []
    for cat, keywords in categories.items():
        for kw in keywords:
            if kw in text_lower:
                matched.append(cat)
                break
                
    if not matched:
        return "Andere"
    elif len(matched) == 1:
        return matched[0]
    else:
        if "MRT" in matched: return "MRT"
        if "CT" in matched: return "CT"
        return matched[0]

def get_few_shot_examples(dictation, category, db_path, limit=2):
    if not os.path.exists(db_path):
        return ""
    try:
        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        
        # Säubere und extrahiere Wörter aus dem Diktat
        words = re.findall(r"\b\w{3,}\b", dictation)
        if not words:
            conn.close()
            return ""
            
        clean_words = []
        for w in words:
            if w.upper() in ["AND", "OR", "NOT"]:
                continue
            clean_words.append(f'"{w}"')
            
        if not clean_words:
            conn.close()
            return ""
            
        match_query = " OR ".join(clean_words)
        
        # Abfrage der ähnlichsten Berichte
        if category == "allgemein" or not category or category == "Andere":
            c.execute("""
                SELECT content FROM reports_fts 
                WHERE reports_fts MATCH ? 
                ORDER BY rank 
                LIMIT ?
            """, (match_query, limit))
        else:
            c.execute("""
                SELECT content FROM reports_fts 
                WHERE category = ? AND reports_fts MATCH ? 
                ORDER BY rank 
                LIMIT ?
            """, (category, match_query, limit))
            
        rows = c.fetchall()
        conn.close()
        
        # Fallback auf kategorieunabhängige Suche
        if not rows and category != "allgemein":
            conn = sqlite3.connect(db_path)
            c = conn.cursor()
            c.execute("""
                SELECT content FROM reports_fts 
                WHERE reports_fts MATCH ? 
                ORDER BY rank 
                LIMIT ?
            """, (match_query, limit))
            rows = c.fetchall()
            conn.close()
            
        if not rows:
            return ""
            
        examples_text = "\n### BEISPIELE FÜR TYPISCHE BERICHTE DIESER PRAXIS:\n"
        for i, r in enumerate(rows):
            examples_text += f"\nBeispiel {i+1}:\n{r[0]}\n---\n"
        return examples_text
    except Exception as e:
        print(f"Error in RAG search: {e}")
        return ""

_report_complete = _gem.report_complete


def _get_stt_access_token():
    """Bearer-Token für chirp_3 (keys.SttTokenCache; Ablaufzeit als UTC, Gutachten P3-6)."""
    try:
        if GOOGLE_CONFIG is None:
            return None
        return _STT_TOKEN_CACHE.get(_SA_CREDENTIALS)
    except Exception:
        log_exception("[CHIRP3] Token-Fehler")
        return None

# Umbau Schritt 13: chirp_3-Aufruf, Segmentierung und Overlap-Stitch in stt.py (Namen hier für die Aufrufer)
# kaiscribe-transcribe1-umstellung-n1: _chirp3_worker = stt.endtext_worker – je Schalter chirp_3 oder Transcribe 1 (mit
# Rückfall auf chirp_3); alle Aufrufer (Endtext, Abschnitte, Maske, Kompakt, Wiederholung) bleiben unverändert.
_chirp3_request = _stt.chirp3_request
_stitch_overlaps = _stt.stitch_overlaps
_chirp3_worker = _stt.endtext_worker


def _anzeige_worker(pcm, sr, loc, token):
    """transcribe1-umstellung-n1: Abschnitts-Reparatur der Live-Anzeige (nur Anzeige, der Endtext kommt danach aus
    _chirp3_worker) bleibt bei chirp_3 – Live-Anzeige unverändert und die Transcribe-1-Quote (≈ 4/min) bleibt für den
    Endtext. In Selbsttest/WAV-Modus die dort gesetzte Attrappe."""
    w = _chirp3_worker
    if w is _stt.endtext_worker or getattr(w, "endtext_echt", None) is _stt.endtext_worker:
        if getattr(w, "endtext_echt", None) is not None and _WAV_FEHLER == "stt":
            raise ConnectionError("WAV-Modus: simulierter Netzausfall (chirp_3)")
        return _stt.chirp3_worker(pcm, sr, 'eu', token)     # live-anzeige-eu-n1: immer EU
    return w(pcm, sr, 'eu', token)
# kaiscribe-live-anzeige-aus-kp-n1: ohne Live-Anzeige gibt es keinen Streaming-Text als Rettung → chirp_3 einmal
# wiederholen (nach kurzer Wartezeit), sonst Audio behalten (WAV hier, Standard %APPDATA%\KaiScribe\nicht_erkannt) +
# rote Zeile. Nie still leer.
STT_NEUVERSUCH_S = 2.0
STT_FEHLER_TEXT = "Spracherkennung nicht verfügbar – bitte erneut diktieren/prüfen"
NICHT_ERKANNT_DIR = None
# kaiscribe-stt-tagesdeckel-n1: stt_deckel.Deckel (init_runtime), Zähler %APPDATA%\KaiScribe\stt_tagesdeckel_<PC>.json
DECKEL = None
DECKEL_TEXTE = {"grenze": _deckel.GRENZE_TEXT, "schleife": _deckel.SCHLEIFE_TEXT}


def _deckel_melden(art, info):
    """stt_deckel → Nutzungszähler (X:\KaiScribe\Daten\nutzung) → Tagesbericht-Zeile „STT-DECKEL …“ → Chirp-Warnung
    am Mac legt eine Karte für Hermes an. Nur Zahlen."""
    if NUTZUNG is not None:
        NUTZUNG.stt_deckel(art, info)


def _deckel_einrichten(ordner, limit_min):
    global DECKEL
    DECKEL = _deckel.Deckel(ordner, limit_min=limit_min, log=log, melden=_deckel_melden)
    _stt.DECKEL = _af.DECKEL = DECKEL
    return DECKEL


def _ki_weiche(anbieter):
    """kaiscribe-haiku-ab-n1: Anbieter-Weiche (llm_anbieter.py). gemini = wie bisher; anthropic = maskiert, Anthropic-
    Schlüssel aus dem Praxis-Schlüssel (anthropic_api_key). kaiscribe-ohne-gemini-n1: KI_RUECKFALL = aus (Standard) →
    Problem → ein zweiter Claude-Versuch, dann ohne KI (llm_anbieter.OhneKi); an = alter Weg über Gemini."""
    return _la.Weiche(anbieter, CFG.anthropic_modell, log=print, frist=CFG.anthropic_frist, rueckfall=CFG.ki_rueckfall,
                      beobachter=lambda info: NUTZUNG is not None and NUTZUNG.ki(info),
                      gemini_fn=lambda p, s: _gem.generate(p, s, _load_vertex_key(), log=print),
                      sender=_la.anthropic_sender(lambda: _keys.load_anthropic_key(BASE_DIR, _schluessel_benutzerpfad())))


KI_GEN = KI_KORR = None   # init_runtime() setzt die Weichen aus config.ini (LLM_ANBIETER, LLM_ANBIETER_KORREKTUR)
NUTZUNG = None            # kaiscribe-sonnet-n2: nutzung.Zaehler (X:\RaKScribe\Daten\nutzung), im Selbsttest aus
LEKTOR_SCHALTER = None    # kaiscribe-lektor-einbau-n1: lektor.Schalter (X:\KaiScribe\Daten\lektor.json, fehlt = AUS)
LEKTOR_REGISTER = ()      # Regel-Register-Wortlaute (gebündelte regeln.json) – der Wächter lässt sie nie ändern
LEKTOR_POOL = set()       # Vorlagen-/Bausteinsätze (Wächter + „reiner Normal-/Bausteinbefund → kein Lektor“)


STT_WAHL = None           # kaiscribe-transcribe1-umstellung-n1: stt.WahlSchalter (X:\KaiScribe\Daten\spracherkennung.json)
_T1_CREDS = None
_T1_TOKEN_CACHE = _keys.SttTokenCache()
_HERMES_LOCK = threading.Lock()
_T1_SPERRE = threading.Lock()


def _get_t1_access_token():
    """kaiscribe-transcribe1-umstellung-n1: Bearer für Transcribe 1 aus dem eigenen Dienstkonto (Feld „transcribe1“ im
    Praxis-Schlüssel), Cache wie chirp (erneuert 120 s vor Ablauf). Fehlt es → None (→ Rückfall chirp_3)."""
    global _T1_CREDS
    with _T1_SPERRE:
        try:
            if _T1_CREDS is None:
                sa = _keys.load_t1_key(BASE_DIR, _schluessel_benutzerpfad())
                if not sa:
                    return None
                _T1_CREDS = _keys.stt_credentials(sa)
            return _T1_TOKEN_CACHE.get(_T1_CREDS)
        except Exception:
            log_exception("[STT] transcribe1 Token-Fehler")
            return None


def _endtext_einrichten():
    """kaiscribe-transcribe1-umstellung-n1: Schalter-Datei je Befunder (erst je Diktat gelesen – X: fehlt beim Start oft
    noch), Token, Protokoll und Dauer-Zähler für stt.endtext_worker."""
    global STT_WAHL
    STT_WAHL = _stt.WahlSchalter(CFG.stt_datei, x_pfad=_umzug.x_pfad)
    _stt.T1_TOKEN = _get_t1_access_token
    _stt.LOG = log
    if NUTZUNG is not None:
        _stt.DAUER = NUTZUNG.stt_aufruf
    sa = _keys.load_t1_key(BASE_DIR, _schluessel_benutzerpfad())
    print(f"[INIT] Endtext-Spracherkennung: Schalter {CFG.stt_datei} (fehlt = chirp_3), Transcribe 1 "
          f"{_stt.T1_MODELL}/{_stt.T1_ORT}, Dienstkonto {'da' if sa else 'fehlt → nur chirp_3'}, "
          f"{len(_stt.t1_vokabel())} Begriffe")


def _lektor_einrichten():
    """kaiscribe-lektor-einbau-n1: Schalter + Wächter-Daten. Der Schalter wird erst je Befund gelesen (X: fehlt beim Start
    oft noch); ohne Datei bleibt der Lektor AUS."""
    global LEKTOR_SCHALTER, LEKTOR_REGISTER, LEKTOR_POOL
    LEKTOR_SCHALTER = _lk.Schalter(CFG.lektor_datei, x_pfad=_umzug.x_pfad)
    reg = os.path.join(RESOURCES_DIR, "regeln.json")
    if not os.path.exists(reg):
        reg = os.path.join(BASE_DIR, "tests", "regel_register", "regeln.json")
    LEKTOR_REGISTER = _lk.register_saetze_laden(reg)
    try:
        LEKTOR_POOL = _lk.vorlagen_pool(RADIOLOGY_TEMPLATES, _pl.ORDI_BAUSTEINE)
    except Exception:
        log_exception("[INIT] Lektor: Vorlagensätze")
        LEKTOR_POOL = set()
    print(f"[INIT] Lektor: {_lk.MODELL} ({_lk.PROMPT_VERSION}), Schalter {CFG.lektor_datei} (fehlt = aus), nur "
          f"{'/'.join(_lk.ERLAUBT)}, {len(LEKTOR_REGISTER)} Register-Wortlaute, {len(LEKTOR_POOL)} Vorlagensätze")


def _lektor_sender():
    return _la.anthropic_sender(lambda: _keys.load_anthropic_key(BASE_DIR, _schluessel_benutzerpfad()))


def _korrektur(text):
    """Call 0 (Nur-Text, Maske, Befund-Kette): Anbieter laut LLM_ANBIETER_KORREKTUR, Gemini-Weg wie bisher."""
    return _korr.korrigieren_ki(text, KI_KORR, _load_vertex_key(), MISHEARD_WEB_BLOCK, log=print)


def _llm_aufruf(prompt):
    """Gen-Prompt → Rohbefund. Gemini (Standard): gemini.py; openai/ollama: Chat-Completions (Streaming)."""
    if LLM_PROVIDER == 'gemini':
        # gemini.py: alle Text-parts, Vollständigkeit + finishReason STOP, bis zu 3 Versuche, Abbruch bei 401
        if KI_GEN is not None and KI_GEN.anbieter != "gemini":
            return KI_GEN(prompt, SYS_MSG, pruefen=_gem.report_complete, rolle="gen", strip=_gem.strip_fences)
        return _gem.generate(prompt, SYS_MSG, _load_vertex_key(), log=print)
    p_full = prompt
    report = ""
    kwargs = {
        "model": LLM_MODEL,
        "messages": [{"role": "system", "content": SYS_MSG}, {"role": "user", "content": p_full}],
        "temperature": 0.0,
        "stream": True
    }
    if LLM_PROVIDER == 'ollama':
        kwargs["extra_body"] = {"options": {"num_ctx": 2048}}
    resp = openai_client.chat.completions.create(**kwargs)
    for chunk in resp:
        delta = chunk.choices[0].delta.content
        if delta:
            report += delta
    return report


def _modell_name():
    """v3.18.4 (RH 38, Nachvollziehbarkeit): Anbieter/Modell, mit dem der Befund entsteht (Gemini: aus dem Endpunkt)."""
    if LLM_PROVIDER == 'gemini' and KI_GEN is not None and KI_GEN.anbieter != "gemini":
        return KI_GEN.zuletzt or KI_GEN.name()     # sonnet-n2: wer den Befund wirklich schrieb (Claude oder Rückfall)
    if LLM_PROVIDER == 'gemini':
        m = re.search(r"/models/([^:/]+):", getattr(_gem, "VERTEX_ENDPOINT", "") or "")
        return "gemini/" + (m.group(1) if m else LLM_MODEL)
    return f"{LLM_PROVIDER}/{LLM_MODEL}"


def _vorlagen_stand():
    """v3.18.4: Prüfsumme der geladenen Vorlagen (templates.json) — zeigt im Nachhinein, welcher Vorlagen-Stand galt."""
    import hashlib
    roh = json.dumps(RADIOLOGY_TEMPLATES, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return "sha1:" + hashlib.sha1(roh).hexdigest()[:12]


def _rag_beispiele(seg):
    """RAG Few-Shot Beispiele (practice_reports.db) — v3.2: Standard AUS (RAG_BEISPIELE in config.ini)."""
    if RAG_BEISPIELE > 0 and not _nb.is_pure_normal_finding(seg, DISPLAY_NAMES):
        db_path = os.path.join(BASE_DIR, "practice_reports.db")
        return get_few_shot_examples(seg, classify_report(seg), db_path, limit=RAG_BEISPIELE)
    return ""


def _datum_kurz(iso):
    """v3.14.0: „2024-03-12“ → „12.03.2024“ (sonst unverändert)."""
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", str(iso or "").strip())
    return f"{m.group(3)}.{m.group(2)}.{m.group(1)}" if m else str(iso or "")


def _pipeline_kontext(cas=None, ibl=None, auftrag=None):
    """Kontext für pipeline.befund_aus_diktat — bei jedem Lauf neu (Prompt kann im Editor geändert werden).
    v3.12.0: cas = CAS-Leistungen des offenen Auftrags (cas_vorlagen.CasHinweis) oder None (= wie bisher).
    v3.13.0: ibl = IB-Lab-Bausteine des offenen Auftrags (ibl_bausteine.IblKontext) oder None (= wie bisher).
    kaiscribe-vorbefund-datum-mammo-n1: auftrag = offener CAS-Auftrag → Vorbefund (Datum der Voruntersuchung, Mammo-
    Übernahme außer kp) und Leistungen; None = wie bisher. Der Vorbefund geht nie an die KI (voruntersuchung.py, nach der KI)."""
    vb = auftrag.vorbefund() if auftrag is not None and hasattr(auftrag, "vorbefund") else None
    kz = str(getattr(auftrag, "benutzer", "") or "").strip().lower()
    return _pl.Kontext(templates=RADIOLOGY_TEMPLATES, display_names=DISPLAY_NAMES, prompt=INITIAL_PROMPT_CONTENT,
                       llm=lambda p: _llm_aufruf(p), misheard=apply_misheard, hinweise=MISHEARD_HINTS,
                       hint_pruefung=misheard_hint_zeilen,
                       beispiele=_rag_beispiele, log=print, ausnahme_log=log_exception,
                       korrektur=_korrektur,
                       cas=cas, ibl=ibl, vorbefund=vb,
                       leistungen=list(getattr(auftrag, "leistungen", None) or []) if auftrag is not None else None,
                       vorbefund_mammo=kz != "kp", kuerzel=kz)


# v3.4.0 (Peter 07.10.): Schalter „Nur Text“ — Einstellung überlebt Neustart und Update (%APPDATA%\\KaiScribe)
def _einstellungen_pfad():
    return os.path.join(USER_KEY_DIR, "einstellungen.json")


def einstellung_lesen(name, standard=None):
    try:
        with open(_einstellungen_pfad(), encoding="utf-8") as f:
            return json.load(f).get(name, standard)
    except (OSError, ValueError, AttributeError):
        return standard


def einstellung_schreiben(name, wert):
    try:
        try:
            with open(_einstellungen_pfad(), encoding="utf-8") as f:
                daten = json.load(f)
            if not isinstance(daten, dict):
                daten = {}
        except (OSError, ValueError):
            daten = {}
        daten[name] = wert
        os.makedirs(USER_KEY_DIR, exist_ok=True)
        with open(_einstellungen_pfad(), "w", encoding="utf-8") as f:
            json.dump(daten, f)
    except OSError as e:
        print(f"[EINSTELLUNG] {name} nicht gespeichert: {e}")


# === v3.0 DESIGN-TOKENS (ruhig, kontrastreich, für abgedunkelte Befundräume) ===
BGC_MAIN = "#0D1016"
BGC_ELEV = "#141821"
BGC_CARD = "#171C26"
BGC_INPUT = "#10141C"
BORDER_COLOR = "#262D3B"
BORDER_STRONG = "#343D50"
ACCENT_PURPLE = "#4F8CFF"      # Name historisch — v3.0 Akzent ist Blau
ACCENT_HOVER = "#3F7AF0"
READY_GREEN = "#2FBF71"
WARN_AMBER = "#F2A93B"
RECORDING_RED = "#EF4444"
TEXT_PRIMARY = "#E8EBF1"
TEXT_MUTED = "#9AA3B5"
GERUEST_GRAU_BG = "#3A3F4B"      # kaiscribe-geruest-unauffaellig-plaza-n1: eingesetzter Normaltext grau hinterlegt
GERUEST_DIKTIERT = "#8AB4F8"     # … diktierte Sätze im Live-Check farbig
GERUEST_LIVE_MS = 1500           # Live-Check rechts: entprellt nach Satzende/Pause
NB_GEKOPPELT = "#7FD1C8"         # kaiscribe-nur-befund-exe-n1: automatisch nachgezogen (Kopplung, kein Rot)
NB_STANDARD = "#C9B6FF"          # … übernommen (Senf/Vorbefund = Herkunft „Standard“)
NB_EINBAU = "nur_befund"         # … _einbau einer Nur-Befund-Aufnahme
NB_WARTEN_MS = 12000             # … so lange wartet die Nur-Befund-Ansicht nach dem Öffnen auf das Gerüst
TEXT_FAINT = "#8791A6"
UI_FONT = "Segoe UI"
STATUS_STYLE = {  # Status → (Anzeigetext, Punktfarbe, Pill-Hintergrund)
    "READY": ("Bereit", READY_GREEN, "#15261F"),
    "RECORDING": ("Aufnahme läuft", RECORDING_RED, "#2E1618"),
    "PROCESSING": ("Befund wird erstellt…", WARN_AMBER, "#2D2413"),
    "COPIED": ("Kopiert & eingefügt", READY_GREEN, "#15261F"),
    "ERROR": ("Fehler", RECORDING_RED, "#2E1618"),
    "LOCKED": ("Gesperrt – Schlüssel fehlt", TEXT_FAINT, "#1B2030"),
    "PAUSED": ("Pause – Record: weiter · INS: Befund", RECORDING_RED, "#2A1A1D"),       # v3.8.0 SpeechMike
    "KONTROLLE": ("Befund prüfen – EOL schickt ihn weiter", READY_GREEN, "#15261F"),   # v3.8.0 nach INS
}
# v3.8.0 (Peter 11.10., Nachtrag 3/4): Hilfe-Zeilen im Menü — gleicher Text in der Web-App (App.tsx)
HILFE_SPEECHMIKE = ("SpeechMike: Record = Aufnahme/Pause · INS = Befund erstellen · EOL = fertig & weiter",
                    "F1 = Neu · F2 = Nur Text (dann zeigt INS den korrigierten Text)",
                    "In den Befund rechts klicken/markieren, Record, sprechen, Pause = steht sofort rechts (ohne INS, ohne Nur Text) · EOL = fertig",
                    # 3.19.16 (Peter 20.11.2026, kaiscribe-befundfeld-sicher-n1)
                    "Steht rechts schon ein Befund: Record = Ergänzung (Titel und Text bleiben) · neuer Befund nur bei leerem Feld oder F1",
                    "Befund-Kopf: Clear all = Feld leeren · Reset = erster Vorschlag · Restructure = neu aufbauen (deine "
                    "Änderungen haben Vorrang) · Strg+Z im Befund = Schritt zurück")
# v3.18.9 (Peter 12.11., kaiscribe-cursor-record-n1): Steht der Cursor beim Record im Befund rechts, wird das Diktat
# wörtlich dort eingefügt (seit v3.5.0, unabhängig von „Nur Text“) — die Statuszeile sagt das jetzt in jedem Schritt.
ERGAENZUNG = "Ergänzung an Cursor-Stelle"
# kaiscribe-ergaenzung-ohne-ins-n1 (Peter 26.11.2026, Diktat 20261126060): jede Pause fügt den eben diktierten Abschnitt
# SOFORT rechts ein (kein INS nötig) – die Statuszeile sagt dauerhaft, dass nur diese Stelle geändert wird
ERGAENZUNG_REST = "der übrige Befund bleibt"
ERGAENZUNG_STATUS = {"RECORDING": f"{ERGAENZUNG} · Aufnahme läuft · Pause = einfügen – {ERGAENZUNG_REST}",
                     "PAUSED": f"{ERGAENZUNG} · Pause – steht rechts · Record: weiter · EOL: abschließen",
                     "PROCESSING": f"{ERGAENZUNG} wird eingefügt… – {ERGAENZUNG_REST}"}
ERGAENZUNG_EOL = "Ergänzung wird eingefügt – danach EOL nochmals zum Abschließen"
# mammo-maske-cursor-rechts-n1 (Peter 03.12.2026, RH091): bei offener Mammo-Maske sagt die Statuszeile, wohin das Diktat
# geht – ins Maskenfeld oder (Cursor/Markierung im Befund rechts) wörtlich an die Stelle rechts („Ergänzung an Cursor“)
MASKE_STATUS = "Maske: {feld}"
MASKE_HANDAENDERUNG = ("Rechts stehen Ergänzungen von Hand – INS noch einmal baut den Befund neu aus der Maske "
                       "(Strg+Z holt die Ergänzungen zurück), EOL schickt ihn so weiter")
NUMMERN_ENTPRELLEN_MS = 300   # kaiscribe-nummern-zeller-n1: Ergebnis-Nummern ~300 ms nach der letzten Änderung
ERGAENZUNG_EOL_FERTIG = "Ergänzung eingefügt – EOL nochmals zum Abschließen"
# kaiscribe-sammel-2311 (Peter 23.11.2026, Videos RH 156/165: „funzt ned“): markierter Text im Befund wird durch das
# Diktat ERSETZT – auch wenn die Markierung (Tk-„sel“) in der Pause durch PLAY, Fokuswechsel o. ä. verschwindet. Die
# Markierung hält ein eigener Tag samt Text fest; nur ein echter Einzelklick ohne Auswahl im Befund hebt sie auf.
MARKIERUNG_TAG = "ks_markierung"
MARKIERUNG_FARBE = "#33406B"
MARKIERUNG = "Ersetzt markierten Text ({n} Zeichen)"
MARKIERUNG_STATUS = {"RECORDING": f"{MARKIERUNG} · Aufnahme läuft · Pause = ersetzen – {ERGAENZUNG_REST}",
                     "PAUSED": f"{MARKIERUNG} · Pause – Record: weiter · EOL: abschließen",
                     "PROCESSING": f"{MARKIERUNG} … – {ERGAENZUNG_REST}"}


def nummern_in_tk(tb, text, edits):
    """kaiscribe-nummern-zeller-n1: Nummern-Edits (br.nummern_edits) Zeichen für Zeichen in ein tk.Text – absteigend
    (frühere Positionen bleiben gültig), je Edit erst neu dahinter, dann alt weg: Cursor/Markierung/Tags bleiben stehen."""
    for a, b, neu in reversed(edits):
        zeile = text.count("\n", 0, a) + 1
        sp = a - (text.rfind("\n", 0, a) + 1)
        if neu:
            tb.insert(f"{zeile}.{sp + b - a}", neu)
        if b > a:
            tb.delete(f"{zeile}.{sp}", f"{zeile}.{sp + b - a}")


def _st_nummern_tk(master):
    """Selbsttest (Windows-UI-Test): echtes tk.Text – Georgs Foto 1, 2, 3, 6, 8, 9 → 1–6, Cursor bleibt im Wort."""
    try:
        t = tk.Text(master)
        roh = "## T\n\n## Befund\nL2/L3.\n\n## Ergebnis\n1. A.\n2. B.\n3. C.\n6. Skoliose.\n8. Hyperlordose.\n9. D."
        t.insert("1.0", roh)
        t.mark_set("insert", f"1.0+{roh.index('Hyperlordose') + 5}c")
        nummern_in_tk(t, roh, br.nummern_edits(roh))
        neu, pos = t.get("1.0", "end-1c"), len(t.get("1.0", "insert"))
        t.destroy()
        return neu.endswith("4. Skoliose.\n5. Hyperlordose.\n6. D.") and neu[pos - 5:pos + 7] == "Hyperlordose"
    except Exception:
        return False


def _st_markierung(app):
    """Selbsttest: gemerkte Markierung im Befund als [von, bis] (None = keine)."""
    try:
        return list(app._markierung() or []) or None
    except Exception:
        return None


def markierung_stelle(text, von, bis, gemerkt):
    """Wo steht der markierte Text (gemerkt) jetzt? → (von, bis, art). art: „gleich“ (an den Marken), „wiedergefunden“
    (Feld wurde neu geschrieben, z. B. IB-Lab – das nächstgelegene wörtliche Vorkommen), „veraendert“ (der Text selbst
    wurde inzwischen geändert – es bleibt die Stelle der Marken), „stelle“ (Cursor, keine Markierung)."""
    text = text or ""
    if not gemerkt:
        return von, bis, "stelle"
    if text[von:bis] == gemerkt:
        return von, bis, "gleich"
    treffer, i = [], text.find(gemerkt)
    while i >= 0:
        treffer.append(i)
        i = text.find(gemerkt, i + 1)
    if treffer:
        p = min(treffer, key=lambda x: abs(x - von))
        return p, p + len(gemerkt), "wiedergefunden"
    return von, bis, "veraendert"
# 3.19.16 (Peter 20.11.2026, kaiscribe-befundfeld-sicher-n1: „wird manchmal alles gelöscht oder der Titel ändert sich“):
# steht rechts schon Text, ist jedes Diktat eine Ergänzung (Titel und Text bleiben); neuer Befund nur bei leerem Feld.
EINBAU_STATUS = {
    _bf.ERGAENZUNG: {"RECORDING": "Ergänzung · Aufnahme läuft",
                     "PAUSED": "Ergänzung · Pause – Record: weiter · INS: einbauen",
                     "PROCESSING": "Ergänzung wird eingebaut…"},
    _bf.NEU: {"RECORDING": "Neuer Befund · Aufnahme läuft",
              "PAUSED": "Neuer Befund · Pause – Record: weiter · INS: Befund erstellen"},
    _bf.GERUEST: {"RECORDING": "Neuer Befund (IB-Lab-Gerüst) · Aufnahme läuft",
                  "PAUSED": "Neuer Befund (IB-Lab-Gerüst) · Pause – Record: weiter · INS: Befund erstellen"},
}
BESTAETIGUNG_MS = 4500  # v3.12.0 (Peter 13.10.): grünes Band „An CAS übergeben“ nach EOL, nicht zu übersehen
MINIMIEREN_NACH_EOL_MS = BESTAETIGUNG_MS + 100  # v3.11.0: danach wieder als Symbol in die Taskleiste (erst nach dem Band)
CAS_GRUEN = "#1E6B43"
MENU_HAKEN = "#FFFFFF"   # v3.15.4: Häkchen im ☰-Menü weiß statt schwarz (dunkles Menü)
# kaiscribe-kompakt-n1 (Peter 04.12.2026): Kompaktansicht im SpeechMagic-Stil – hell, ruhig, Segoe UI 9–10 pt.
# CTk rechnet Schriftgrößen der Widgets in Pixel (13 px ≈ 10 pt, 12 px ≈ 9 pt); Tk-Tags in Punkt.
KP_BG = "#F3F4F6"            # Fenster/Kopf/Fußleiste
KP_FELD = "#FFFFFF"          # Befundfeld
KP_TEXT = "#1F2328"
KP_LEISE = "#5F6368"
KP_RAND = "#C7CCD4"
KP_TITEL = "#1A4E9C"
KP_KNOPF = "#E4E7EC"
KP_KNOPF_HOVER = "#D5DAE2"
KP_AKZENT = "#1F6FD1"
KP_ROT = "#C5221F"
KP_GELB = "#9A6700"
KP_MARKIERUNG = "#CFE0FF"
KP_SCHRIFT_PX = 13           # Befundtext ≈ 10 pt
KP_KOPF_PX = 12              # Kopf/Fußleiste ≈ 9 pt
KP_SCHRIFT_PT = 10
KP_KOPF_PT = 9
KP_GEOMETRIE = "560x500"     # kompakt-handy-n1: Peter-Screenshot 05.12. – 720 war viel zu hoch für den Inhalt
KP_LAMPE_PX = 10
KP_PRUEF_TAG = "kp_pruef"
KP_SENF_TAG = "kp_senf"         # senf-vorschlag-wie-sm-n1: aus dem Senf übernommener Vorschlag (nur Anzeige)
KP_SENF_BG = "#FFF1C2"          # helles Senf-Gelb hinterlegt (wie das graue Gerüst, eigene Farbe)
KP_HINWEIS_MS = 8000
KP_BESTAETIGEN_S = 15.0      # zweites „Übernehmen“ trotz Prüfzeile innerhalb dieser Zeit
KOPF_BREIT_AB = 1150   # v3.12.0: darunter schmale Kopfzeile (Mikrofon-Auswahl + SpeechMike-Hinweis kürzer)


def befund_titel(text, n=70):
    """v3.12.0: Untersuchungs-Überschriften eines Befunds („## Halswirbelsäule …“, ohne Befund/Ergebnis) für die
    Bestätigung nach EOL, z. B. „Halswirbelsäule in 2 Ebenen · Sonographie des Schultergelenkes rechts“."""
    titel = [z.strip()[3:].strip() for z in (text or "").splitlines()
             if z.strip().startswith("## ") and z.strip()[3:].strip().rstrip(":").lower() not in ("befund", "ergebnis")]
    t = " · ".join(t for t in titel if t)
    return t if len(t) <= n else t[:n - 1].rstrip() + "…"


def _kurzpfad(pfad, n=64):
    return pfad if len(pfad) <= n else "…" + pfad[-(n - 1):]


GEMINI_401_TEXT = ("Gemini: HTTP 401 — der Praxis-Schlüssel ist ungültig oder veraltet.\n\n"
                   "Bitte den aktuellen Praxis-Schlüssel (kaiscribe-praxis-key.json, früher\n"
                   "rakscribe-praxis-key.json, Praxis-Drive) über Menü → „Schlüssel-Datei laden…“ neu laden.")
def _fokus_ist_eigenes_fenster():
    """True, wenn das Vordergrundfenster zu RaKScribe selbst gehört (v3.3.2, Gutachten P3-4: Strg+V landete dann
    als zweite Kopie in der eigenen Befund-Box statt im RIS). Außerhalb von Windows immer False."""
    try:
        import ctypes
        u32 = ctypes.windll.user32
        hwnd = u32.GetForegroundWindow()
        pid = ctypes.c_ulong(0)
        u32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        return bool(hwnd) and pid.value == os.getpid()
    except Exception:
        return False


ZWISCHENABLAGE_GESPERRT = ("Die Zwischenablage ist durch ein anderes Programm gesperrt — Befund bitte mit "
                           "„Befund kopieren“ erneut kopieren und selbst einfügen.")


def _selbsttest_phrasen():
    try:
        return [len(_stt.medical_phrases()), len(_stt.chirp_phrases())]
    except Exception as e:
        return str(e)


def _js_vorschau_processing():
    """Selbsttest: was F10 im Zustand „Befund wird erstellt" auslöst (None = ignoriert)."""
    js = _js.JobState()
    js.simuliere_verarbeitung()
    return js.vorschau("toggle")


def _hid_version():
    """Selbsttest: ist hidapi (Modul hid) im EXE-Bündel?"""
    try:
        import hid
        return "hidapi " + str(hid.version_str())
    except Exception as e:
        return f"FEHLT: {e}"


def _sm_selbsttest(app):
    """Selbsttest (senf-ibl-speechmagic-paste-n1): Win32-Teil des SpeechMagic-Wächters auf echtem Windows einmal
    durchlaufen (Prozesse, Fenster, Mikrofon-Anzeige, Sprachpegel (Peak, Sitzungen) der CASSpeechMagic-Aufnahme) –
    ohne etwas einzufügen."""
    try:
        api = _sme.win32_oder_none()
        if api is None:
            return "kein Win32"
        p = api.prozesse()
        f = api.fenster()
        return (f"ok thread={'ja' if getattr(app, '_sm_thread', None) is not None else 'nein'} prozesse={len(p)} "
                f"fenster={len(f)} mikrofon={api.mikrofon()} pegel={api.pegel()}")
    except Exception as e:
        return f"FEHLER: {type(e).__name__}: {e}"


def _zwischenablage_lesen():
    """Selbsttest: Text in der Zwischenablage (für die EOL-Prüfung auf echtem Windows)."""
    try:
        win32clipboard.OpenClipboard()
        try:
            return win32clipboard.GetClipboardData(win32clipboard.CF_UNICODETEXT) or ""
        finally:
            win32clipboard.CloseClipboard()
    except Exception as e:
        return f"(nicht lesbar: {e})"


_SELBSTTEST_CHIRP = []  # v3.15.0: Texte, die die chirp_3-Attrappe der Reihe nach liefert (nur Selbsttest FAKEAUDIO)


def _selbsttest_attrappen():
    """NUR Windows-UI-Test (RAKSCRIBE_SELFTEST + RAKSCRIBE_SELFTEST_FAKEAUDIO=1, Fall E): Mikrofon, Google-Streaming,
    chirp_3 und Gemini-Korrektur durch Attrappen ersetzen, damit Record → Pause → Weiter → INS → EOL auf dem
    GitHub-Windows-Rechner (ohne Mikrofon, mit Dummy-Schlüssel) durch DIESELBEN Handler läuft. Im Praxisbetrieb nie aktiv."""
    global sd, speech, speech_client, _chirp3_worker, _get_stt_access_token
    import types
    import numpy as np

    class Strom:
        def __init__(self, device=None, samplerate=16000, channels=1, dtype="int16", callback=None):
            self.cb, self.an = callback, False

        def __enter__(self):
            self.an = True

            def lauf():
                n = 0
                while self.an:
                    t = (np.arange(1600) + n) / 16000.0
                    self.cb((3000 * np.sin(2 * np.pi * 220 * t)).astype(np.int16).reshape(-1, 1), 1600, None, None)
                    n += 1600
                    time.sleep(0.1)
            threading.Thread(target=lauf, daemon=True).start()
            return self

        def __exit__(self, *a):
            self.an = False

    def antwort(text, final):
        alt = types.SimpleNamespace(transcript=text)
        return types.SimpleNamespace(results=[types.SimpleNamespace(alternatives=[alt], is_final=final)])

    class Client:
        def streaming_recognize(self, requests, config=None):
            for n, _ in enumerate(requests, 1):
                if n == 3:
                    yield antwort("Kniegelenk rechts", False)
                elif n == 6:
                    yield antwort("Kniegelenk rechts in 2 Ebenen", True)

    if _WAV is None:   # v3.16.0: im WAV-Modus bleibt die WavQuelle das Mikrofon (nur Google/KI sind Attrappen)
        sd = types.SimpleNamespace(InputStream=Strom, default=getattr(sd, "default", None))
    speech = types.SimpleNamespace(StreamingRecognizeRequest=lambda audio_content: audio_content)
    speech_client = Client()
    def _chirp_attrappe(pcm, sr, loc, token):  # v3.15.0: Fall M gibt je Feld-Abschnitt einen Text vor (Phase chirp#…)
        return _SELBSTTEST_CHIRP.pop(0) if _SELBSTTEST_CHIRP else "Kniegelenk rechts in 2 Ebenen unauffällig."
    _chirp3_worker = _chirp_attrappe
    _get_stt_access_token = lambda: "selbsttest"  # noqa: E731
    _korr.korrigieren = lambda text, key, block="", log=None: text
    log("[SELBSTTEST] Mikrofon, Google-Streaming, chirp_3 und Korrektur durch Attrappen ersetzt (FAKEAUDIO).")


def gast_selbsttest():
    """v3.15.0 (Ordi-Probelauf am Büro-PC): Selbsttest als „Gast“ neben einer laufenden RaKScribe — eigener Mutex, kein
    SpeechMike-Gerät (Tasten nur über den Selbsttest), keine globalen F9/F10, kein Autostart-Abgleich, nichts im
    Vordergrund erzwingen. Nur mit RAKSCRIBE_SELFTEST UND RAKSCRIBE_SELFTEST_GAST=1; im Praxisbetrieb wirkungslos."""
    # v3.16.0: der WAV-Modus läuft immer als Gast
    return bool(os.environ.get("RAKSCRIBE_SELFTEST")) and (os.environ.get("RAKSCRIBE_SELFTEST_GAST") == "1"
                                                           or bool(os.environ.get("RAKSCRIBE_WAV_ABLAUF")))


def types_ns(**k):
    import types
    return types.SimpleNamespace(**k)


def wav_modus():
    """v3.16.0: WAV-Modus (KaiScribe.exe --wav-ablauf <ablauf.json>): Audio-Dateien statt Mikrofon, Tasten aus dem
    Ablaufskript, echtes Google-STT + Gemini. Nur zusammen mit dem Selbsttest-Gerüst (RAKSCRIBE_SELFTEST) — immer Gast."""
    return bool(os.environ.get("RAKSCRIBE_WAV_ABLAUF")) and bool(os.environ.get("RAKSCRIBE_SELFTEST"))


_WAV = None            # v3.16.0: audiodatei.WavQuelle im WAV-Modus (statt sounddevice)
_WAV_FEHLER = "aus"    # v3.16.0: simulierter Ausfall im WAV-Modus: "stt" | "ki" | "aus"
_WAV_DIALOGE = []      # v3.16.0: Dialoge, die der WAV-Modus statt anzuzeigen nur protokolliert


def _streaming(reqs):
    """Google-Streaming (Live-Anzeige) — v3.16.0: im WAV-Modus kann der Ablauf einen Netzausfall simulieren."""
    if _WAV_FEHLER == "stt":
        raise ConnectionError("WAV-Modus: simulierter Netzausfall (Spracherkennung)")
    return speech_client.streaming_recognize(requests=reqs, config=STREAMING_CONFIG)


class _StilleDialoge:
    """v3.16.0: im WAV-Modus (unbeaufsichtigt) keine modalen Dialoge — nur Protokoll + Selbsttest-JSON."""
    def _merken(self, art, titel="", text="", **_k):
        _WAV_DIALOGE.append(f"{art}: {titel}: {text}"[:300])
        log(f"[WAV] Dialog ({art}) unterdrückt: {titel}: {str(text)[:200]!r}")

    def showinfo(self, titel="", text="", **k):
        self._merken("info", titel, text)

    def showwarning(self, titel="", text="", **k):
        self._merken("warnung", titel, text)

    def showerror(self, titel="", text="", **k):
        self._merken("fehler", titel, text)

    def askyesno(self, titel="", text="", **k):
        self._merken("frage", titel, text)
        return False


class _DialogWeiche:
    """kaiscribe-kompakt-n1 (Nachtrag 1, Peter 04.12.2026: „Nur ein einziges Fenster bitte“): im Kompaktmodus keine
    messagebox – Meldungen in der Statuszeile des Fensters, Ja/Nein als Leiste über der Fußleiste (wartet wie ein Dialog,
    aber im selben Fenster). In der Vollansicht wie bisher die echten Dialoge (bzw. die stillen im WAV-Modus)."""

    def __init__(self, echt, app=None):
        self.echt, self.app = echt, app

    def _kp(self):
        a = self.app
        return a is not None and getattr(a, "_kompakt", False) and getattr(a, "_kp_widgets", False)

    def showinfo(self, titel="", text="", **k):
        if self._kp():
            return self.app._kp_meldung(text or titel, "info")
        return self.echt.showinfo(titel, text, **k)

    def showwarning(self, titel="", text="", **k):
        if self._kp():
            return self.app._kp_meldung(text or titel, "warn")
        return self.echt.showwarning(titel, text, **k)

    def showerror(self, titel="", text="", **k):
        if self._kp():
            return self.app._kp_meldung(text or titel, "fehler")
        return self.echt.showerror(titel, text, **k)

    def askyesno(self, titel="", text="", **k):
        if self._kp():
            return self.app._kp_frage(text or titel)
        return self.echt.askyesno(titel, text, **k)

    def __getattr__(self, name):
        return getattr(self.echt, name)


def _wav_modus_einrichten():
    """v3.16.0: Mikrofon → WavQuelle (Echtzeit-Blöcke), Dialoge still, Ausfall-Schalter um chirp_3 und die KI.
    Google-Streaming, chirp_3 und Gemini bleiben die echten Aufrufe."""
    global sd, _WAV, messagebox, _chirp3_worker, _llm_aufruf
    if _WAV is not None:
        return _WAV
    _WAV = _ad.WavQuelle(log=log)
    sd = _WAV
    messagebox = _StilleDialoge()
    chirp_echt, llm_echt, korr_echt = _chirp3_worker, _llm_aufruf, _korr.korrigieren

    def chirp(*a, **k):
        if _WAV_FEHLER == "stt":
            raise ConnectionError("WAV-Modus: simulierter Netzausfall (chirp_3)")
        return chirp_echt(*a, **k)
    chirp.endtext_echt = chirp_echt     # transcribe1-umstellung-n1: Anzeige-Reparatur auch im WAV-Modus mit chirp_3

    def llm(p):
        if _WAV_FEHLER == "ki":
            raise ConnectionError("WAV-Modus: simulierter Ausfall der KI (Gemini)")
        return llm_echt(p)

    def korr(*a, **k):
        if _WAV_FEHLER == "ki":
            raise ConnectionError("WAV-Modus: simulierter Ausfall der KI (Korrektur)")
        return korr_echt(*a, **k)
    _chirp3_worker, _llm_aufruf, _korr.korrigieren = chirp, llm, korr
    log("[WAV] WAV-Modus: Audio-Dateien statt Mikrofon, Tasten aus dem Ablaufskript, echtes STT + Gemini, Gast.")
    return _WAV


def keys_ready():
    """v3.0: App ist nur bedienbar, wenn Gemini- UND STT-Schlüssel vorhanden sind."""
    return bool(_load_vertex_key()) and (_SA_CREDENTIALS is not None or speech_client is not None)


# ── v3.15.0 Mammo-Maske (Peter 14.10.2026): Felder untereinander im Diktat-Bereich — nur Anzeige, Klicks und Tippen.
# Zustand: maske.Maske; Steuerung (Tasten, Aufnahme je Feld, INS/EOL): RaKScribeApp, Abschnitt „v3.15.0 Mammo-Maske“.
MASKE_HOEHE = {"inspektion": 54, "mammographie": 118, "sonographie": 84, "ergebnis": 84}


class MaskePanel:
    def __init__(self, app, eltern):
        self.app = app
        self.rahmen = ctk.CTkFrame(eltern, fg_color="transparent")
        self.kopf = ctk.CTkLabel(self.rahmen, text="", font=(UI_FONT, 13, "bold"), text_color=TEXT_PRIMARY, anchor="w",
                                 justify="left")
        self.kopf.pack(fill="x", padx=12, pady=(6, 0))
        self.hilfe = ctk.CTkLabel(self.rahmen, text="", font=(UI_FONT, 11), text_color=TEXT_MUTED, anchor="w",
                                  justify="left", wraplength=560)
        self.hilfe.pack(fill="x", padx=12)
        self.warnung = ctk.CTkLabel(self.rahmen, text="", font=(UI_FONT, 12, "bold"), text_color=WARN_AMBER, anchor="w",
                                    justify="left", wraplength=560)
        self.felder_rahmen = ctk.CTkFrame(self.rahmen, fg_color="transparent")
        self.felder_rahmen.pack(fill="both", expand=True, padx=8, pady=(4, 6))
        self.zeilen, self._inhalt, self._maske_id = [], {}, None
        self.sichtbar = False
        self.rahmen.bind("<Configure>", self._breite)

    def _breite(self, e):
        """Hilfe/Warnung/Kopf umbrechen nach der Breite des Diktat-Bereichs (nicht nach festen 560 px)."""
        try:
            skal = max(1.0, float(self.hilfe._get_widget_scaling()))
        except Exception:
            skal = 1.0
        w = max(280, int((e.width - 36) / skal))
        for lbl in (self.kopf, self.hilfe, self.warnung):
            try:
                lbl.configure(wraplength=w)
            except Exception:
                pass

    def aufbauen(self, m):
        for z in self.zeilen:
            z["rahmen"].destroy()
        self.zeilen, self._inhalt, self._maske_id = [], {}, id(m)
        for i, f in enumerate(m.felder):
            fr = ctk.CTkFrame(self.felder_rahmen, fg_color=BGC_INPUT, corner_radius=10, border_width=1,
                              border_color=BORDER_COLOR)
            fr.pack(fill="both", expand=f.id != "inspektion", pady=3)
            kopf = ctk.CTkFrame(fr, fg_color="transparent", height=26)
            kopf.pack(fill="x", padx=10, pady=(5, 0))
            lbl = ctk.CTkLabel(kopf, text=f.label, font=(UI_FONT, 13, "bold"), text_color=TEXT_PRIMARY, height=22)
            lbl.pack(side="left")
            knopf = ctk.CTkButton(kopf, text="✓ übernehmen", width=118, height=22, corner_radius=7, font=(UI_FONT, 11, "bold"),
                                  fg_color="transparent", border_width=1, border_color=BORDER_STRONG, hover_color=BGC_CARD,
                                  text_color=TEXT_PRIMARY, command=lambda i=i: self.app._maske_knopf(i))
            chip = ctk.CTkLabel(kopf, text="", font=(UI_FONT, 11), text_color=TEXT_FAINT, height=22)
            chip.pack(side="right", padx=(0, 8))
            box = ctk.CTkTextbox(fr, height=MASKE_HOEHE.get(f.id, 70), font=(UI_FONT, 14), wrap="word",
                                 fg_color="transparent", text_color=TEXT_PRIMARY, border_width=0,
                                 scrollbar_button_color=BORDER_STRONG)
            box.pack(fill="both", expand=True, padx=6, pady=(0, 4))
            tb = box._textbox
            tb.tag_configure("vorschlag", foreground=TEXT_FAINT, font=(UI_FONT, 14, "italic"))
            tb.tag_configure("live", foreground=TEXT_MUTED)
            werte = None
            if f.typ == "ergebnis":
                werte = ctk.CTkLabel(fr, text="", font=(UI_FONT, 13, "bold"), text_color=TEXT_PRIMARY, anchor="w",
                                     height=20)
                werte.pack(fill="x", padx=12, pady=(0, 6))
            for w in (fr, kopf, lbl, chip):
                w.bind("<Button-1>", lambda e, i=i: self.app._maske_klick(i))
            tb.bind("<Button-1>", lambda e, i=i: self.app._maske_klick(i, tippen=True), add="+")
            tb.bind("<KeyRelease>", lambda e, i=i, b=box: self.app._maske_getippt(i, b.get("1.0", "end-1c")), add="+")
            for k in ("<Control-a>", "<Control-A>"):   # v3.15.4: Strg+A markiert den ganzen Feldtext (dann Record/Entf)
                tb.bind(k, lambda e, t=tb: (t.tag_add("sel", "1.0", "end-1c"), t.mark_set("insert", "end-1c"), "break")[-1])
            self.zeilen.append({"rahmen": fr, "label": lbl, "chip": chip, "knopf": knopf, "box": box, "werte": werte,
                                "box_da": True})

    def ziel(self, i):
        """v3.15.4: Markierung bzw. Cursor-Stelle im Feld i als Zeichen-Offsets (von, bis, markiert) — nur, wenn dieses
        Feld den Tastatur-Fokus hat (hineingeklickt); sonst None."""
        if not (0 <= i < len(self.zeilen)):
            return None
        tb = self.zeilen[i]["box"]._textbox
        if self.app.focus_get() is not tb and not getattr(self.app, "_st_ziel", False):   # Selbsttest: markieren()
            return None

        def off(index):
            r = tb.count("1.0", index, "chars")
            return int((r[0] if isinstance(r, tuple) else r) or 0)
        if tb.tag_ranges("sel"):
            return off("sel.first"), off("sel.last"), True
        a = off("insert")
        return a, a, False

    def markieren(self, i, von, bis):
        """Selbsttest: Feld i fokussieren und von…bis markieren (wie mit der Maus)."""
        tb = self.zeilen[i]["box"]._textbox
        tb.focus_set()
        tb.tag_remove("sel", "1.0", "end")
        if bis > von:
            tb.tag_add("sel", f"1.0+{von}c", f"1.0+{bis}c")
        tb.mark_set("insert", f"1.0+{bis}c")

    def zeigen(self):
        if not self.sichtbar:
            self.app.transcript_text.pack_forget()
            self.rahmen.pack(fill="both", expand=True, padx=4, pady=4)
            self.sichtbar = True

    def verstecken(self):
        if self.sichtbar:
            self.rahmen.pack_forget()
            self.app.transcript_text.pack(fill="both", expand=True, padx=10, pady=8)
            self.sichtbar = False

    def aktualisieren(self, m, live=None, kopf="", hilfe="", warnung="", gesperrt=False):
        if self._maske_id != id(m):
            self.aufbauen(m)
        live = live or {}
        self.kopf.configure(text=kopf)
        self.hilfe.configure(text=hilfe)
        self.warnung.configure(text=warnung)
        if warnung:
            self.warnung.pack(fill="x", padx=12, before=self.felder_rahmen)
        else:
            self.warnung.pack_forget()
        for i, (f, z) in enumerate(zip(m.felder, self.zeilen)):
            aktiv = i == m.aktiv
            z["rahmen"].configure(border_color=ACCENT_PURPLE if aktiv else BORDER_COLOR, border_width=2 if aktiv else 1)
            z["label"].configure(text=("●  " if aktiv else "") + f.label,
                                 text_color=ACCENT_PURPLE if aktiv else TEXT_PRIMARY)
            lt = (live.get(i) or "").strip()
            chip = _mk.anzeige_zustand(f, m.datum)
            z_lauf = _mk.laufend_ziel(f)            # v3.15.4: Diktat über eine Markierung bzw. an der Cursor-Stelle
            if lt and z_lauf is not None:
                chip = "diktiert … (ersetzt die Markierung)" if z_lauf.bis > z_lauf.von else "diktiert … (an der Cursor-Stelle)"
            elif lt and f.quelle != _mk.DIKTAT:
                chip = "diktiert … (ersetzt den Vorschlag)" if f.quelle in _mk.VORSCHLAG + (_mk.UEBERNOMMEN,) else "diktiert …"
            z["chip"].configure(text=chip, text_color=READY_GREEN if f.quelle == _mk.UEBERNOMMEN else
                                (WARN_AMBER if f.offen and i == m.aktiv else TEXT_FAINT))
            if not f.sichtbar:
                knopf_text = "＋ zuschalten"
            elif f.quelle in _mk.VORSCHLAG:
                knopf_text = "✓ übernehmen"
            elif f.quelle == _mk.UEBERNOMMEN:
                knopf_text = "↺ zurück"
            elif f.quelle in (_mk.DIKTAT, _mk.GETIPPT):
                knopf_text = "✕ verwerfen"
            else:
                knopf_text = ""
            if knopf_text and not gesperrt:
                z["knopf"].configure(text=knopf_text)
                z["knopf"].pack(side="right")
            else:
                z["knopf"].pack_forget()
            if not f.sichtbar and not lt:
                if z["box_da"]:            # eingeklappt: nur die Kopfzeile, nimmt keinen Platz
                    z["box"].pack_forget()
                    z["rahmen"].pack(fill="x", expand=False, pady=3)
                    z["box_da"] = False
            elif not z["box_da"]:
                z["rahmen"].pack(fill="both", expand=True, pady=3)
                z["box"].pack(fill="both", expand=True, padx=6, pady=(0, 4))
                z["box_da"] = True
            text = _mk.vorschau(f, m)
            vtag = "vorschlag" if f.quelle in _mk.VORSCHLAG else None
            if lt and z_lauf is not None:          # Live-Text an der markierten Stelle statt der Markierung
                teile = [(z_lauf.basis[:z_lauf.von], vtag), (lt, "live"), (z_lauf.basis[z_lauf.bis:], vtag)]
            elif lt and f.quelle != _mk.DIKTAT:
                teile = [("", None), (lt, "live")]
            else:
                teile = [(text, vtag)] + ([(" " + lt, "live")] if lt else [])
            zu = gesperrt or f.wartet               # v3.15.4: in der Pause tippbar, nur solange das Feld erkannt wird nicht
            soll = (tuple(teile), zu)
            if self._inhalt.get(i) != soll:
                box = z["box"]
                box.configure(state="normal")
                try:
                    cursor = box._textbox.index("insert")
                except Exception:
                    cursor = None
                if f.cursor is not None:            # nach dem Einfügen: Cursor hinter das Eingefügte
                    cursor, f.cursor = f"1.0+{f.cursor}c", None
                box.delete("1.0", "end")
                for t, tag in teile:
                    if t:
                        box.insert("end", t, tag) if tag else box.insert("end", t)
                if cursor is not None:
                    try:
                        box._textbox.mark_set("insert", cursor)   # beim Tippen bleibt der Cursor, wo er war
                    except Exception:
                        pass
                if zu:
                    box.configure(state="disabled")
                self._inhalt[i] = soll
            if z["werte"] is not None:
                w = _mk.werte_vorschau(f, m)
                z["werte"].configure(text=f"ACR: {w.get('acr') or '–'}   ·   BIRADS: {w.get('birads') or '–'}",
                                     text_color=TEXT_FAINT if f.quelle in _mk.VORSCHLAG else TEXT_PRIMARY)


class _Tipp:
    """kaiscribe-nur-befund-exe-n1: Tooltip (Georg 12.12.: „Jedes Zeichen muss mit einer sichtbaren Beschreibung – wenn
    man drüberfährt – belegt sein“). Kleines Fenster unter dem Zeiger, nur Anzeige."""

    def __init__(self, w, text):
        self.w, self.text, self.f = w, text, None
        try:
            w.bind("<Enter>", self.zeigen, add="+")
            w.bind("<Leave>", self.weg, add="+")
            w.bind("<ButtonPress>", self.weg, add="+")
        except Exception:
            pass

    def zeigen(self, _evt=None):
        self.weg()
        try:
            f = tk.Toplevel(self.w)
            f.wm_overrideredirect(True)
            f.attributes("-topmost", True)
            f.geometry(f"+{self.w.winfo_rootx() + self.w.winfo_width() + 6}+{self.w.winfo_rooty()}")
            tk.Label(f, text=self.text, justify="left", bg="#FFFBE6", fg="#1F2430", relief="solid", bd=1,
                     font=(UI_FONT, 10), padx=8, pady=5).pack()
            self.f = f
        except Exception:
            self.f = None

    def weg(self, _evt=None):
        f, self.f = self.f, None
        if f is not None:
            try:
                f.destroy()
            except Exception:
                pass


class RaKScribeApp(ctk.CTk):
    # kaiscribe-tausch-1812-frueh: Nur-Befund-Sitzung gibt es erst ab dem ersten CAS-Fall (_nb_fall_neu). Ohne Startwert
    # lief self._nb vorher über Tk.__getattr__ ins Leere (AttributeError '_tkinter.tkapp' … '_nb') – Selbsttest-Zustand
    # (Druckansicht _druck_an) und Notausgang „Alte Ansicht“ vor dem ersten Fall. Windows-UI-Test 3.35.55 rot.
    _nb = None

    def __init__(self, minimiert=False):
        super().__init__()

        self.title(f"KaiScribe {app_version()} – Röntgen am Kai")
        self.geometry("1240x820")
        self.minsize(900, 600)
        self.configure(fg_color=BGC_MAIN)
        self._status_raw = "READY"
        self.gate = None
        self._job = _js.JobState(log=log)  # veraltete Läufe schreiben/fügen nichts mehr ein (Gutachten P1-2/P2-5)

        # Audio settings
        self.samplerate = 16000
        self.is_recording = False
        self.final_transcript = ""   # Endtext für den Befund — NUR der Stopp-Pfad setzt ihn (chirp_3 oder Rettung)
        self.stream_transcript = ""  # Live-Anzeige: finale Streaming-Abschnitte (Gutachten P2-5: nie in final_transcript)
        self.stream_interim = ""     # Live-Anzeige: letzter Zwischenstand
        self._aufnahme = None        # aufnahme.Aufnahme der laufenden/letzten Aufnahme
        self._abgebrochen_text = None   # (Diktat, Befund) des zuletzt abgebrochenen Nur-Befund-Falls
        self._einfuegen_ziel = None  # v3.5: (start, ende) im Befund, wenn an der Cursor-Stelle diktiert wird
        # 3.19.16 Befundfeld: was das laufende Diktat mit dem Feld macht (befundfeld.modus), erster und letzter
        # KaiScribe-Stand des Falls (Reset / Restructure-Diff), ein Schritt zurück (Strg+Z im Befundfeld)
        self._einbau = None
        self._abgeschlossen = False  # Befund rechts ging per F10 schon hinaus (kopiert/eingefügt) = wie nach EOL
        self._stand_erst = self._stand_ks = self._transkript_ks = self._fehl_stand = None
        self._stand_erst_geruest = False
        self._rueck = None
        self._vor_lauf = None
        # mammo-maske-cursor-rechts-n1: wohin geht ein Record bei offener Mammo-Maske? "maske" (Klick/Springen in der
        # Maske, Standard) oder "rechts" (zuletzt in den Befund rechts geklickt/markiert); Befund, den die Maske zuletzt
        # gebaut hat (Vergleich: stehen rechts Handänderungen?), INS-Bestätigung für den Neubau trotz Handänderungen
        self._maske_seite = "maske"
        self._maske_befund_text = None
        self._maske_neubau_ok = None
        self._live_aus = False       # Live-Anzeige ausgefallen (Aufnahme läuft weiter)
        # v3.8.0 SpeechMike: Nachdiktat, reparierte Abschnitte, Kontrollschritt (INS → prüfen → EOL)
        self._basis = ""             # bisheriges Diktat, an das eine SpeechMike-Aufnahme anschließt
        self._abschnitte = []        # reparierter Text je geschlossenem Abschnitt (None = offen/gescheitert)
        self._live = {}              # Abschnitt → [finale Streaming-Texte, Zwischenstand]
        self._kontroll_gen = None    # Lauf, dessen Ergebnis NICHT eingefügt wird (INS)
        self._befund_wartet = False  # Befund aus INS steht rechts und wartet auf EOL (LED grün)
        self._gesendet = False       # sichtbarer Befund wurde schon per Strg+V eingefügt
        self._einfuege_zaehler = 0   # Strg+V gesendet (Selbsttest)

        # Audio-Eingabegeräte sammeln
        self.device_names = []
        self.device_mapping = {}
        self.selected_device_index = None
        self.default_device_name = ""

        try:
            default_idx = sd.default.device[0]
            self.selected_device_index = default_idx
            devices = sd.query_devices()
            for idx, dev in enumerate(devices):
                if dev['max_input_channels'] > 0:
                    # Manche Gerätenamen haben Sonderzeichen, säubern für Anzeige
                    clean_name = dev['name'].encode('utf-8', 'ignore').decode('utf-8')
                    name_str = f"{idx}: {clean_name}"
                    self.device_names.append(name_str)
                    self.device_mapping[name_str] = idx
                    if idx == default_idx:
                        self.default_device_name = name_str
        except Exception as e:
            print(f"[AUDIO] Fehler bei Gerätesuche: {e}")
            self.device_names = ["0: Standard Mikrofon"]
            self.device_mapping = {"0: Standard Mikrofon": 0}
            self.selected_device_index = 0
        if not self.device_names:
            self.device_names = ["Kein Mikrofon gefunden"]
            self.device_mapping = {"Kein Mikrofon gefunden": None}
        if not self.default_device_name:
            self.default_device_name = self.device_names[0]
            self.default_device_name = "0: Standard Mikrofon"

        self.create_widgets()
        self.register_hotkey()
        self._fensterziel = _fz.Fensterziel(_fz.win32_oder_none())
        self.after(500, self._fenster_merken)
        # v3.10.0 (Peter 12.10.): CAS-Auftrag der RaKScribe-Brücke („Digitales Diktat“ ohne SpeechMagic). Mit offenem
        # Auftrag schickt EOL den Befund als Datei an die Brücke statt per Strg+V; ohne Auftrag bleibt alles wie bisher.
        self._cas, self._cas_aufnahmen, self._cas_test = None, [], False
        self._cas_kanal = _cas.Kanal(version=app_version(), log=log, prozess_lebt=_cas.prozess_lebt)
        self.after(700, self._cas_takt)
        self._sm_start()                 # senf-ibl-speechmagic-paste-n1: Wächter fürs SpeechMagic-Fenster (eigener Thread)
        # v3.11.0 (Peter 13.10.): Bereitschaft — ab der Windows-Anmeldung minimiert warten (Autostart über einen lokalen
        # Starter, der auf X: wartet), nach EOL im CAS-Modus wieder minimieren; ein zweiter Start holt dieses Fenster vor.
        self._minimiert_gestartet, self._zweitstarts = bool(minimiert), 0
        self._exe_pfad = _bs.exe_pfad()
        self._symbol_gesetzt = False
        if self._exe_pfad:  # wartet als Symbol in der Taskleiste → dort das RaKScribe-Symbol der EXE statt des CTk-Symbols
            try:
                self.iconbitmap(self._exe_pfad)
                self._symbol_gesetzt = True
            except Exception:
                self._iconbitmap_method_called = False  # CTk setzt dann wie bisher sein eigenes Symbol
                log_exception("[START] Fenstersymbol aus der EXE")
        self._autostart = _bs.Autostart(USER_KEY_DIR, log=log)
        self.autostart_var = tk.BooleanVar(value=False)  # beim Öffnen des Menüs aus der Verknüpfung gelesen
        self.nach_cas_minimieren_var = tk.BooleanVar(value=bool(einstellung_lesen("cas_minimieren", True)))
        # v3.13.0 (Peter 13.10.): IB-Lab-Bausteine der Brücke in den Befund übernehmen (Menü, Standard an)
        self.ibl_var = tk.BooleanVar(value=bool(einstellung_lesen("ibl_uebernehmen", True)))
        # v3.15.0 (Peter 14.10.): Mammo-Maske bei CAS-Diktaten mit Mammographie-Leistung (Menü, Standard an)
        self.maske_var = tk.BooleanVar(value=bool(einstellung_lesen("maske", True)))
        self._maske_leeren()
        if not gast_selbsttest():   # v3.15.0: der Gast-Selbsttest fasst Peters Autostart nie an
            threading.Thread(target=self._autostart_nachziehen, daemon=True).start()
            self.after(3000, self._nb_texte_vorladen)
        # v3.8.2 (Peter 12.10.): SpeechMike-Steuerung im Menü abschaltbar (z. B. wenn SpeechMagic die Tasten braucht)
        self.speechmike_var = tk.BooleanVar(value=bool(einstellung_lesen("speechmike", True)))
        if self.speechmike_var.get():
            self._speechmike_starten()
        else:
            self._speechmike = None
            log("[SPEECHMIKE] Steuerung im Menü ausgeschaltet — Gerät wird nicht geöffnet.")
        self.protocol("WM_DELETE_WINDOW", self._schliessen)
        self.after(150, self.refresh_key_state)
        self.after(400, self._selftest_hook)
        # Umbau Schritt 24 (Gutachten P3-4): Hinweis auf die alte Prompt-Datei nur EINMAL je Datei/Version
        # (Merker in %APPDATA%\\KaiScribe), nicht bei jedem Start
        if PROMPT_HINWEIS and not os.environ.get("RAKSCRIBE_SELFTEST"):
            self.after(1200, self._prompt_hinweis)

    def _kopf_geometrie(self):
        """Selbsttest v3.12.0: [x, Breite] der Kopfzeilen-Elemente (Status-Pill darf nichts überdecken)."""
        out = {}
        for name in ("status_badge", "sm_chip", "key_chip", "device_dropdown", "menu_btn"):
            w = getattr(self, name, None)
            try:
                out[name] = [w.winfo_rootx(), w.winfo_width(), str(w.cget("text")).strip() if name.endswith(("badge", "chip")) else ""]
            except Exception:
                out[name] = None
        try:
            out["fenster"] = [self.winfo_rootx(), self.winfo_width()]
        except Exception:
            pass
        return out

    def _prompt_hinweis(self):
        """v3.11.0: erst zeigen, wenn das Fenster zu sehen ist und kein CAS-Diktat offen ist — minimiert wartend kein
        Dialog aus dem Nichts (z. B. mitten in die CAS-Anmeldung oder ins Diktat)."""
        if self.state() in ("iconic", "withdrawn") or getattr(self, "_cas", None) is not None:
            self.after(3000, self._prompt_hinweis)
            return
        if _cfg.einmalig(os.path.join(USER_KEY_DIR, "gezeigte_hinweise.json"), PROMPT_HINWEIS):
            messagebox.showinfo("Befund-Prompt aktualisiert",
                                PROMPT_HINWEIS + "\n\nDie alte Datei wird nicht mehr verwendet und kann gelöscht werden.")

    def create_widgets(self):
        # ── Kopfzeile ───────────────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color=BGC_ELEV, corner_radius=0, height=64,
                              border_width=0)
        header.pack(fill="x")
        header.pack_propagate(False)
        self._kopf_frame = header                     # kaiscribe-kompakt-n1: Kompaktansicht blendet die Kopfzeile aus
        self._kopf_linie = ctk.CTkFrame(self, fg_color=BORDER_COLOR, height=1, corner_radius=0)
        self._kopf_linie.pack(fill="x")

        brand = ctk.CTkFrame(header, fg_color="transparent")
        brand.pack(side="left", padx=(20, 0))
        ctk.CTkLabel(brand, text="≋", width=34, height=34, corner_radius=10, fg_color=ACCENT_PURPLE,
                     text_color="white", font=(UI_FONT, 18, "bold")).pack(side="left")
        names = ctk.CTkFrame(brand, fg_color="transparent")
        names.pack(side="left", padx=(10, 8))
        ctk.CTkLabel(names, text="KaiScribe", font=(UI_FONT, 16, "bold"), text_color=TEXT_PRIMARY,
                     height=18, anchor="w").pack(anchor="w")
        ctk.CTkLabel(names, text="Röntgen am Kai", font=(UI_FONT, 11), text_color=TEXT_FAINT,
                     height=14, anchor="w").pack(anchor="w")
        ctk.CTkLabel(brand, text=f" v{app_version()} ", font=(UI_FONT, 11, "bold"), text_color=ACCENT_PURPLE,
                     fg_color="#1A2640", corner_radius=9, height=20).pack(side="left")

        right = ctk.CTkFrame(header, fg_color="transparent")
        right.pack(side="right", padx=(0, 20))
        self.menu_btn = ctk.CTkButton(right, text="☰", width=38, height=36, corner_radius=9,
                                      fg_color="transparent", hover_color=BGC_CARD, border_width=1,
                                      border_color=BORDER_COLOR, text_color=TEXT_MUTED,
                                      font=(UI_FONT, 16), command=self.open_menu)
        self.menu_btn.pack(side="right")
        self.device_dropdown = ctk.CTkComboBox(right, values=self.device_names, command=self.on_device_changed,
                                               width=250, height=36, corner_radius=9, fg_color=BGC_INPUT,
                                               border_color=BORDER_COLOR, button_color=BORDER_STRONG,
                                               dropdown_fg_color=BGC_ELEV, font=(UI_FONT, 12),
                                               dropdown_font=(UI_FONT, 12))
        self.device_dropdown.set(self.default_device_name)
        self.device_dropdown.pack(side="right", padx=10)
        self.key_chip = ctk.CTkLabel(right, text="", font=(UI_FONT, 12, "bold"), corner_radius=12, height=26)
        self.key_chip.pack(side="right")
        # v3.8.0: kleine Anzeige, solange ein SpeechMike verbunden ist
        self.sm_chip = ctk.CTkLabel(right, text="", font=(UI_FONT, 12, "bold"), corner_radius=12, height=26,
                                    text_color=ACCENT_PURPLE)
        self.sm_chip.pack(side="right", padx=(0, 8))

        self.status_badge = ctk.CTkLabel(header, text="", font=(UI_FONT, 13, "bold"), corner_radius=15,
                                         height=30, text_color=TEXT_PRIMARY)
        # v3.12.0 (Peter 13.10.: „Bereit“ überdeckte „SpeechMike verbunden“): nicht mehr mittig über die ganze Kopfzeile
        # gelegt, sondern in den freien Platz zwischen Marke und rechter Gruppe gepackt — überdeckt nie etwas
        self.status_badge.pack(side="left", expand=True, padx=12)
        header.bind("<Configure>", self._kopf_anpassen)

        # ── Arbeitsbereich: Diktat | Befund ─────────────────────────
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.pack(fill="both", expand=True, padx=18, pady=16)
        self.main_container.grid_columnconfigure(0, weight=1, uniform="col")
        self.main_container.grid_columnconfigure(1, weight=1, uniform="col")
        self.main_container.grid_rowconfigure(0, weight=1)

        def card(col, title):
            c = ctk.CTkFrame(self.main_container, fg_color=BGC_CARD, corner_radius=14,
                             border_width=1, border_color=BORDER_COLOR)
            c.grid(row=0, column=col, padx=(0, 8) if col == 0 else (8, 0), sticky="nsew")
            head = ctk.CTkFrame(c, fg_color="transparent", height=44)
            head.pack(fill="x", padx=16, pady=(8, 0))
            head.pack_propagate(False)
            head.titel = ctk.CTkLabel(head, text=title, font=(UI_FONT, 12, "bold"), text_color=TEXT_MUTED)
            head.titel.pack(side="left")
            l1 = ctk.CTkFrame(c, fg_color=BORDER_COLOR, height=1, corner_radius=0)
            l1.pack(fill="x", padx=1)
            foot = ctk.CTkFrame(c, fg_color=BGC_ELEV, corner_radius=0, height=66)
            foot.pack(side="bottom", fill="x", padx=1, pady=(0, 1))
            foot.pack_propagate(False)
            l2 = ctk.CTkFrame(c, fg_color=BORDER_COLOR, height=1, corner_radius=0)
            l2.pack(side="bottom", fill="x", padx=1)
            c.linien = (l1, l2)                       # kaiscribe-kompakt-n1: zum Aus-/Einblenden
            return c, head, foot

        left_card, left_head, left_foot = card(0, "DIKTAT")
        self._maske_eltern, self.diktat_titel = left_card, left_head.titel   # v3.15.0: Mammo-Maske statt Diktat-Feld
        right_card, right_head, right_foot = card(1, "BEFUND")
        self._left_card, self._right_card, self._right_head, self._right_foot = left_card, right_card, right_head, right_foot

        # v3.4.0 (Peter 07.10.): „Nur Text“ — rechts nur die korrigierte Spracherkennung, kein strukturierter Befund
        self.nur_text_var = tk.BooleanVar(value=bool(einstellung_lesen("nur_text", False)))
        # v3.15.4 (Peter 15.10.: Häkchen/Schalter schlecht sichtbar): heller Knopf, sichtbarer Rahmen auch ausgeschaltet
        self.nur_text_switch = ctk.CTkSwitch(right_head, text="Nur Text", variable=self.nur_text_var,
                                             command=self._nur_text_umgeschaltet, font=(UI_FONT, 12),
                                             text_color=TEXT_PRIMARY, progress_color=ACCENT_PURPLE,
                                             fg_color=BORDER_STRONG, border_color=TEXT_FAINT, border_width=2,
                                             button_color=TEXT_PRIMARY, button_hover_color="#FFFFFF")
        self.nur_text_switch.pack(side="right", pady=10)
        # 3.19.16 (Peter 20.11.2026): drei Knöpfe im BEFUND-Kopf (per Maus; SpeechMike-Belegung unverändert)
        kopf_kw = dict(height=28, font=(UI_FONT, 12), fg_color="transparent", hover_color=BGC_ELEV, border_width=1,
                       border_color=BORDER_STRONG, text_color=TEXT_PRIMARY, corner_radius=8)
        self.clear_btn = ctk.CTkButton(right_head, text="Clear all", width=78, command=self.befund_leeren, **kopf_kw)
        self.clear_btn.pack(side="left", padx=(14, 0))
        self.resetbefund_btn = ctk.CTkButton(right_head, text="Reset", width=62, command=self.befund_zuruecksetzen,
                                             **kopf_kw)
        self.resetbefund_btn.pack(side="left", padx=(6, 0))
        self.restructure_btn = ctk.CTkButton(right_head, text="Restructure", width=98, command=self.befund_umbauen,
                                             **kopf_kw)
        self.restructure_btn.pack(side="left", padx=(6, 0))
        self._nur_text_anzeige()   # kaiscribe-georg-2011-n1 (Georg 20.11., RH 57): deutlich, solange an
        # kaiscribe-georg-2011-n1 (Georg 20.11., RH 7): letzter Stand vor dem Löschen (Aufnahme starten/Neu) zurückholen
        self._letzter_stand = None
        self.rueckgaengig_btn = ctk.CTkButton(right_head, text="↶ Rückgängig", width=110, height=26,
                                              command=self.rueckgaengig, font=(UI_FONT, 12), fg_color=BGC_ELEV,
                                              hover_color=BORDER_STRONG, text_color=TEXT_MUTED, state="disabled")
        self.rueckgaengig_btn.pack(side="right", padx=(0, 10), pady=10)
        # v3.7.0 (Peter 07.10.): Option im Menü — beim Diktat in den Befund am Satzanfang groß beginnen
        self.gross_satzanfang_var = tk.BooleanVar(value=bool(einstellung_lesen("gross_satzanfang", True)))

        # Pegel im Diktat-Kopf
        self.level_container = ctk.CTkFrame(left_head, width=200, height=6, fg_color=BGC_INPUT, corner_radius=3)
        self.level_container.pack(side="right", pady=19)
        self.level_indicator = ctk.CTkFrame(self.level_container, width=0, height=6, fg_color=READY_GREEN, corner_radius=3)
        self.level_indicator.place(x=0, y=0)
        # v3.16.0 (Peter 15.10.): Audio-Datei statt Aufnahme (wav/mp3/m4a/ogg/opus, auch Telegram-Sprachnachrichten)
        self.audio_btn = ctk.CTkButton(left_head, text="♪  Audio laden", width=118, height=28, font=(UI_FONT, 12),
                                       fg_color="transparent", hover_color=BGC_ELEV, border_width=1,
                                       border_color=BORDER_STRONG, text_color=TEXT_PRIMARY, corner_radius=8,
                                       command=self.audio_laden)
        self.audio_btn.pack(side="left", padx=(12, 0))
        # v3.8.0: nach einer SpeechMike-Pause ist das bisher Diktierte repariert (chirp_3 + Fehlhör-Liste)
        self.repariert_label = ctk.CTkLabel(left_head, text="", font=(UI_FONT, 11, "bold"), text_color=READY_GREEN)
        self.repariert_label.pack(side="right", padx=(0, 12))

        box_kw = dict(font=(UI_FONT, 15), fg_color="transparent", text_color=TEXT_PRIMARY, wrap="word",
                      border_width=0, scrollbar_button_color=BORDER_STRONG)
        self.transcript_text = ctk.CTkTextbox(left_card, **box_kw)
        self.transcript_text.pack(fill="both", expand=True, padx=10, pady=8)
        self.result_text = ctk.CTkTextbox(right_card, **box_kw)
        self.result_text.pack(fill="both", expand=True, padx=10, pady=8)
        self._setup_report_formatting()
        for k in ("<Control-z>", "<Control-Z>"):     # 3.19.16: ein Schritt zurück im Befundfeld
            self.result_text._textbox.bind(k, self._rueckgaengig)
        # kaiscribe-nummern-zeller-n1 (Georg 30.11.2026): Ergebnis-Punkte nach jeder Änderung (getippt, diktiert, Reset,
        # Restructure) entprellt lückenlos neu nummerieren; vor Kopieren/EOL zusätzlich sofort (_nummern_jetzt)
        self._nummern_after = self._nummern_stand = None
        for ev in ("<<Modified>>", "<KeyRelease>"):
            self.result_text._textbox.bind(ev, self._nummern_planen, add="+")
        try:   # kaiscribe-sammel-2311: Markierung als eigener Tag (sichtbar, auch wenn „sel“ weg ist)
            tb = self.result_text._textbox
            tb.tag_configure(MARKIERUNG_TAG, background=MARKIERUNG_FARBE)
            tb.tag_raise("sel")
            tb.bind("<<Selection>>", self._markierung_merken, add="+")
            tb.bind("<ButtonRelease-1>", self._befund_klick, add="+")
        except Exception:
            log_exception("[EINFÜGEN] Markierung: Tag nicht eingerichtet")

        # Diktat-Fußzeile
        self.record_btn = ctk.CTkButton(left_foot, text=" Aufnahme Starten (F10) ", height=44, width=230,
                                        font=(UI_FONT, 14, "bold"), fg_color=ACCENT_PURPLE,
                                        hover_color=ACCENT_HOVER, corner_radius=10, command=self.toggle_recording)
        self.record_btn.pack(side="left", padx=14, pady=11)
        ghost = dict(height=40, font=(UI_FONT, 13), fg_color="transparent", hover_color=BGC_CARD,
                     border_width=1, border_color=BORDER_STRONG, text_color=TEXT_PRIMARY, corner_radius=10)
        self.reset_btn = ctk.CTkButton(left_foot, text="↺  Neu (F9)", width=110, command=self.reset_dictation, **ghost)
        self.reset_btn.pack(side="right", padx=14)
        # v3.6.0 (Peter 07.10.): getippten/eingefügten Text strukturieren lassen (auch Strg+Enter im Diktat-Feld)
        self.text_btn = ctk.CTkButton(left_foot, text="✎  Befund aus Text", width=160, command=self.befund_aus_text, **ghost)
        self.text_btn.pack(side="right")
        self.transcript_text._textbox.bind("<Control-Return>", self.befund_aus_text)

        # Befund-Fußzeile
        ctk.CTkLabel(right_foot, text="Wird automatisch kopiert und eingefügt", font=(UI_FONT, 11),
                     text_color=TEXT_FAINT).pack(side="left", padx=16)
        self.copy_btn = ctk.CTkButton(right_foot, text="⧉  Befund kopieren", height=40, width=170,
                                      font=(UI_FONT, 13, "bold"), fg_color=ACCENT_PURPLE, hover_color=ACCENT_HOVER,
                                      corner_radius=10, command=self.befund_kopieren_knopf)
        self.copy_btn.pack(side="right", padx=14)
        self.prompt_window = None
        self.update_status("READY", "ready")

        # v3.10.0: Band für einen CAS-Auftrag der RaKScribe-Brücke — nur sichtbar, solange ein Auftrag offen ist.
        # Knöpfe + F11/F12 für den Fern-Test per Remotedesktop (kein SpeechMike); F11/F12 wirken nur mit Auftrag.
        self.cas_band = ctk.CTkFrame(self, fg_color="#1A2640", corner_radius=0, height=56)
        self.cas_band.pack_propagate(False)
        cas_text = ctk.CTkFrame(self.cas_band, fg_color="transparent")
        cas_text.pack(side="left", padx=18, fill="y")
        self.cas_label = ctk.CTkLabel(cas_text, text="", font=(UI_FONT, 14, "bold"), text_color="#FFFFFF", height=22,
                                      anchor="w")
        self.cas_label.pack(side="top", anchor="w", pady=(6, 0))
        # v3.14.0 (RaK-Befund): Kopfzeile aus der Datenbank des RIS — Zuweiser und Info zum Auftrag, NUR Anzeige
        self.cas_kopf_label = ctk.CTkLabel(cas_text, text="", font=(UI_FONT, 12), text_color="#C9D4E8", height=18,
                                           anchor="w")
        # v3.12.0: Hinweise zur Vorlagenwahl mit CAS-Leistungen („LWS laut CAS, nicht diktiert“) — nur Anzeige
        self.cas_hinweis_label = ctk.CTkLabel(cas_text, text="", font=(UI_FONT, 12, "bold"), text_color=WARN_AMBER,
                                              height=18, anchor="w")
        self.cas_hinweis_label.pack(side="top", anchor="w")
        # v3.13.0: IB-Lab-Bausteine („IB Lab: FROG rechts ✓“, grün; kommt etwas nach → kurz hervorgehoben) + Hinweise
        # (amber, nur Anzeige). Eigene Zeile, nur sichtbar, solange der Auftrag Bausteine hat; Klick zeigt alles.
        self.ibl_zeile = ctk.CTkFrame(cas_text, fg_color="transparent")
        self.ibl_label = ctk.CTkLabel(self.ibl_zeile, text="", font=(UI_FONT, 12, "bold"), text_color=READY_GREEN,
                                      height=18, anchor="w", corner_radius=6)
        self.ibl_label.pack(side="left")
        self.ibl_hinweis_label = ctk.CTkLabel(self.ibl_zeile, text="", font=(UI_FONT, 12), text_color=WARN_AMBER,
                                              height=18, anchor="w")
        self.ibl_hinweis_label.pack(side="left", padx=(12, 0))
        for w in (self.ibl_label, self.ibl_hinweis_label):
            w.bind("<Button-1>", lambda e: self._ibl_details())
        # v3.12.0 (Peter 13.10.): nach EOL im CAS-Modus eine Bestätigung, die man nicht übersieht — grünes Band,
        # erst danach geht RaKScribe in die Taskleiste
        self.bestaetigung_band = ctk.CTkFrame(self, fg_color=CAS_GRUEN, corner_radius=0, height=56)
        self.bestaetigung_band.pack_propagate(False)
        self.bestaetigung_label = ctk.CTkLabel(self.bestaetigung_band, text="", font=(UI_FONT, 16, "bold"),
                                               text_color="#FFFFFF")
        self.bestaetigung_label.pack(side="left", padx=18)
        band_kw = dict(height=34, corner_radius=9, font=(UI_FONT, 12, "bold"))
        rand_kw = dict(fg_color="transparent", border_width=1, border_color=BORDER_STRONG, hover_color=BGC_CARD,
                       text_color=TEXT_PRIMARY)
        ctk.CTkButton(self.cas_band, text="✕ Abbrechen", width=110, command=self.cas_abbrechen, **rand_kw,
                      **band_kw).pack(side="right", padx=(6, 14))
        ctk.CTkButton(self.cas_band, text="EOL: an CAS (F12)", width=150, command=self.befund_fertig,
                      fg_color=READY_GREEN, hover_color="#27A862", text_color="#08130D", **band_kw).pack(side="right", padx=6)
        ctk.CTkButton(self.cas_band, text="INS: Befund (F11)", width=145, command=self.sm_ins, fg_color=ACCENT_PURPLE,
                      hover_color=ACCENT_HOVER, **band_kw).pack(side="right", padx=6)
        ctk.CTkButton(self.cas_band, text="Testbefund", width=110, command=self.cas_testbefund, **rand_kw,
                      **band_kw).pack(side="right", padx=6)
        # v3.13.0: IB-Lab-Werte, die erst nach dem Befund kamen, auf Knopfdruck einsetzen (nie still in einen
        # schon geprüften Befund — Peter 11.10.: nie etwas Ungesehenes weiterschicken)
        self.ibl_knopf = ctk.CTkButton(self.cas_band, text="＋ IB Lab einfügen", width=150, command=self.ibl_einfuegen,
                                       fg_color="#1E6B43", hover_color="#27A862", **band_kw)
        # v3.14.0: letzter Vorbefund derselben Untersuchung (aus der Datenbank des RIS) — nur lesen, geht nie an die KI
        self.vorbefund_knopf = ctk.CTkButton(self.cas_band, text="Vorbefund", width=150, command=self._vorbefund_zeigen,
                                             **rand_kw, **band_kw)
        # kaiscribe-senf-anzeige-n1 (Peter 20.11.2026): Opus-Senf zur Untersuchung als HINWEIS unter dem Band, nur für
        # Kürzel aus SENF_ANZEIGE (kp). Eigenes, schreibgeschütztes Feld — kein Diktier-/Einfügeziel, geht nie in Befund,
        # EOL oder Zwischenablage; markieren + Strg+C bzw. „Kopieren“ nur auf Peters Aktion (Nachtrag 20.11.).
        self.senf_zeile = ctk.CTkFrame(self, fg_color="#2A2412", corner_radius=0, height=60)
        self.senf_zeile.pack_propagate(False)
        ctk.CTkLabel(self.senf_zeile, text="Vorschlag\nnur Hinweis", font=(UI_FONT, 11, "bold"), text_color=WARN_AMBER,
                     width=86, justify="left", anchor="w").pack(side="left", padx=(18, 8))
        self.senf_kopier_knopf = ctk.CTkButton(self.senf_zeile, text="⧉ Kopieren", width=100,
                                               command=lambda: self.senf_kopieren(aus_knopf=True), **rand_kw, **band_kw)
        self.senf_kopier_knopf.pack(side="right", padx=(8, 14))
        self.senf_box = ctk.CTkTextbox(self.senf_zeile, height=50, font=(UI_FONT, 13), wrap="word", fg_color="#1F1A0C",
                                       text_color="#F2E6C4", border_width=1, border_color="#6B5A2A", corner_radius=6)
        self.senf_box.pack(side="left", fill="both", expand=True, pady=5)
        self._senf_box_einrichten()
        self.bind_all("<F11>", lambda e: self._cas_taste("ins"))
        self.bind_all("<F12>", lambda e: self._cas_taste("eol"))
        # v3.15.0: Mammo-Maske auch ohne SpeechMike (Fern-Test): Bild↓/Bild↑ = nächstes/voriges Feld
        self.bind_all("<Next>", lambda e: self._maske_tastatur(+1))
        self.bind_all("<Prior>", lambda e: self._maske_tastatur(-1))
        # v3.15.4 (Peter 15.10.: „F3 reagiert nicht“ — es war die Tastatur): F3 = übernehmen/verwerfen, F4 = Maske aus/an
        self.bind_all("<F3>", lambda e: self._maske_tastatur_aktion("uebernehmen"))
        self.bind_all("<F4>", lambda e: self._maske_tastatur_aktion("maske_umschalten"))
        try:   # kaiscribe-kompakt-n1: Kompaktansicht (Kopf, Lämpchen, Fußleiste) – versteckt, bis sie gebraucht wird
            self._kp_widgets_bauen()
        except Exception:
            log_exception("[KOMPAKT] Oberfläche nicht gebaut – nur Vollansicht")
        try:   # kaiscribe-nur-befund-exe-n1: Nur-Befund-Ansicht (Kopf + Leiste) – versteckt, bis ein rg-Fall ein Gerüst hat
            self._nb_widgets_bauen()
        except Exception:
            self._nb_widgets = False
            log_exception("[NURBEFUND] Oberfläche nicht gebaut – alte Ansicht")

    # ── v3.0: Selbsttest-Modus für den automatischen Windows-UI-Test (tests/windows/exe_ui_test.py).
    # NUR aktiv, wenn die Umgebungsvariable RAKSCRIBE_SELFTEST gesetzt ist — im Praxisbetrieb wirkungslos.
    # Schreibt den UI-Zustand als JSON (Sperre, Aufnahme-Button, Status, Schlüssel) und füllt optional Demo-Text.
    def _selftest_hook(self):
        path = os.environ.get("RAKSCRIBE_SELFTEST")
        if not path:
            return
        if not getattr(self, "_minimiert_gestartet", False):  # v3.11.0 Fall G: --minimiert bleibt Taskleisten-Symbol
            geo = os.environ.get("RAKSCRIBE_SELFTEST_GEOMETRY")
            if geo == "zoomed":
                self.state("zoomed")
            elif geo:
                self.geometry(geo)
            self.lift()
            if not gast_selbsttest():   # v3.15.0: der Gast-Selbsttest drängt sich nicht vor
                self.attributes("-topmost", True)
                self.focus_force()
        if os.environ.get("RAKSCRIBE_SELFTEST_FAKEAUDIO") == "1":
            _selbsttest_attrappen()  # v3.8.0 Fall E: SpeechMike-Ablauf ohne Mikrofon/Google

        def dump(phase):
            try:
                data = {}
                if os.path.exists(path):
                    with open(path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                tb = self.result_text._textbox
                data[phase] = {
                    "title": self.title(),
                    "gate_visible": self.gate is not None,
                    "record_btn_state": str(self.record_btn.cget("state")),
                    "status": self._status_raw,
                    "keys_ready": bool(keys_ready()),
                    "key_chip": self.key_chip.cget("text").strip(),
                    "geometry": self.winfo_geometry(),
                    "screen": [self.winfo_screenwidth(), self.winfo_screenheight()],
                    "report_heading_tags": (len(tb.tag_ranges("md_title")) + len(tb.tag_ranges("md_title_n"))
                                            + len(tb.tag_ranges("md_head"))) // 2,
                    "report_title_tags": (len(tb.tag_ranges("md_title")) + len(tb.tag_ranges("md_title_n"))) // 2,
                    "report_hidden_hash_tags": len(tb.tag_ranges("md_hidden")) // 2,
                    "report_text_keeps_markdown": self.result_text.get("1.0", "end").lstrip().startswith("##"),
                    "toggle_calls": getattr(self, "_toggle_calls", 0),
                    "mic_dropdown": self.device_dropdown.get(),
                    # v3.2: gebündelter Prompt + Regel-Modul auf echtem Windows nachweisen
                    "prompt_version": br.prompt_version(INITIAL_PROMPT_CONTENT),
                    "prompt_quelle": PROMPT_QUELLE,
                    "multi_region_segmente": len(br.split_regionen(
                        "Schulter rechts Punkt Omarthrose Punkt Ellbogen rechts Punkt Ellbogengelenksarthrose")),
                    "ergebnis_nummeriert": br.ergebnis_nummerieren("## Ergebnis\nOmarthrose.\nKalkdepot.").endswith("2. Kalkdepot."),
                    "nummern_lueckenlos_tk": _st_nummern_tk(self),   # kaiscribe-nummern-zeller-n1: echtes tk.Text
                    # v3.2.3: gebündelte vorlagen_vorrang.json + Zustandsmodul auf echtem Windows nachweisen
                    "vorlage_vorfuss": detect_template("Vorfuß rechts in 2 Ebenen unauffällig"),
                    "vorlage_mrt_knie": detect_template("MRT Knie rechts unauffällig"),
                    "f10_waehrend_verarbeitung": "ignorieren" if _js_vorschau_processing() is None else "start",
                    # Umbau Schritt 20: gebündelte phrases.json (Streaming / chirp_3)
                    "phrasen": _selbsttest_phrasen(),
                    "is_recording": bool(self.is_recording),
                    "job_zustand": self._job.zustand,
                    # v3.8.0 SpeechMike: hidapi im Bündel, Lese-Thread läuft ohne Gerät, LED-Soll, Kontrollschritt, EOL
                    "hid": _hid_version(),
                    "sm_einfuegen": _sm_selbsttest(self),
                    "speechmike_thread": bool(getattr(self, "_speechmike", None) and self._speechmike._thread
                                              and self._speechmike._thread.is_alive()),
                    "speechmike_verbunden": getattr(getattr(self, "_speechmike", None), "verbunden", None),
                    "led": getattr(getattr(self, "_speechmike", None), "led_soll", None),
                    "transcript": self.transcript_text.get("1.0", "end-1c")[:400],
                    "result": self.result_text.get("1.0", "end-1c")[:600],
                    "result_ende": self.result_text.get("1.0", "end-1c")[-600:],  # v3.13.0: IB-Lab-Zeilen stehen hinten
                    "befund_wartet": bool(getattr(self, "_befund_wartet", False)),
                    "nur_text": bool(self.nur_text_aktiv()),
                    "einfuegungen": getattr(self, "_einfuege_zaehler", 0),
                    "einfuegen_ziel": list(self._einfuegen_ziel) if getattr(self, "_einfuegen_ziel", None) else None,
                    "ziel_text_n": len(getattr(self, "_ziel_text", "") or ""),   # kaiscribe-sammel-2311
                    "markierung": _st_markierung(self),
                    "hinweis": getattr(self, "_letzter_hinweis", ""),
                    "repariert": str(self.repariert_label.cget("text")),
                    "zwischenablage": _zwischenablage_lesen()[:600],
                    "status_text": str(self.status_badge.cget("text")).strip(),
                    # v3.10.0: CAS-Auftrag der Brücke (Nummer, Bandtext, Band sichtbar)
                    "cas": self._cas.nr if getattr(self, "_cas", None) is not None else None,
                    "cas_band": str(self.cas_label.cget("text")).strip() if getattr(self, "cas_label", None) else "",
                    "cas_band_sichtbar": bool(getattr(self, "cas_band", None) and self.cas_band.winfo_ismapped()),
                    # v3.12.0: CAS-Leistungen, Hinweise zur Vorlagenwahl, Bestätigung nach EOL, Kopfzeile
                    "cas_leistungen": (self._cas.labels() if getattr(self, "_cas", None) is not None else None),
                    "cas_hinweise": list(getattr(self, "_cas_hinweise", []) or []),
                    "cas_hinweis_label": str(self.cas_hinweis_label.cget("text")).strip()
                    if getattr(self, "cas_hinweis_label", None) else "",
                    "bestaetigung": str(self.bestaetigung_label.cget("text")).strip()
                    if getattr(self, "bestaetigung_label", None) else "",
                    "bestaetigung_sichtbar": bool(getattr(self, "bestaetigung_band", None)
                                                  and self.bestaetigung_band.winfo_ismapped()),
                    "kopf": self._kopf_geometrie(),
                    # v3.15.4: ☰-Knopf (Bildschirm-Lage) für den Screenshot des Menüs mit den Häkchen
                    "menu_btn_xy": [self.menu_btn.winfo_rootx(), self.menu_btn.winfo_rooty(), self.menu_btn.winfo_width(),
                                    self.menu_btn.winfo_height()] if getattr(self, "menu_btn", None) else None,
                    "menu_haken": MENU_HAKEN,
                    "nur_text_switch": {k: str(self.nur_text_switch.cget(k)) for k in ("button_color", "fg_color",
                                                                                      "border_width")}
                    if getattr(self, "nur_text_switch", None) else None,
                    # v3.13.0: IB-Lab-Bausteine (Band-Zeile, Hinweise, Knopf, Stand im Befund, Menü-Schalter)
                    "ibl_band": str(self.ibl_label.cget("text")).strip() if getattr(self, "ibl_label", None) else "",
                    "ibl_band_sichtbar": bool(getattr(self, "ibl_zeile", None) and self.ibl_zeile.winfo_ismapped()),
                    "ibl_hinweise": list(getattr(self, "_ibl_hinweise", []) or []),
                    "ibl_hinweis_label": str(self.ibl_hinweis_label.cget("text")).strip()
                    if getattr(self, "ibl_hinweis_label", None) else "",
                    "ibl_knopf_sichtbar": bool(getattr(self, "ibl_knopf", None) and self.ibl_knopf.winfo_ismapped()),
                    "ibl_im_befund": {f"{k[1]}": v for k, v in (getattr(self, "_ibl_im_befund", {}) or {}).items()},
                    "ibl_hervorgehoben": int(getattr(self, "_ibl_hervorgehoben", 0)),
                    "ibl_uebernehmen": bool(self._ibl_an()),
                    # v3.14.0: Kopfzeile/Vorbefund (nur Anzeige) und IB-Lab-Gerüst vor dem Diktat
                    "cas_kopfzeile": str(self.cas_kopf_label.cget("text")).strip()
                    if getattr(self, "cas_kopf_label", None) else "",
                    "cas_kopfzeile_sichtbar": bool(getattr(self, "cas_kopf_label", None)
                                                   and self.cas_kopf_label.winfo_ismapped()),
                    "vorbefund_knopf": str(self.vorbefund_knopf.cget("text")) if getattr(self, "vorbefund_knopf", None)
                    and self.vorbefund_knopf.winfo_ismapped() else "",
                    "vorbefund_gezeigt": int(getattr(self, "_vorbefund_gezeigt", 0)),
                    "ibl_geruest": bool(self._nur_geruest()),
                    "ibl_geruest_n": int(getattr(self, "_ibl_geruest_n", 0)),
                    "ibl_markiert": int(getattr(self, "_ibl_markiert", 0)),
                    "ibl_vorwerte_markiert": int(getattr(self, "_ibl_vorwerte_markiert", 0)),
                    "ibl_auto_n": int(getattr(self, "_ibl_auto_n", 0)),
                    "befund_titel": befund_titel(self.result_text.get("1.0", "end-1c"), 400),
                    "result_voll": self.result_text.get("1.0", "end-1c")[:3000],     # v3.15.0 Mammo-Maske
                    "maske": self._maske_selbsttest(),
                    # v3.11.0: Bereitschaft (Fensterzustand, Zweitstarts, Autostart, Minimieren nach CAS-EOL)
                    "fenster": self.state(),
                    "minimiert_gestartet": bool(getattr(self, "_minimiert_gestartet", False)),
                    "zweitstarts": getattr(self, "_zweitstarts", 0),
                    "autostart": bool(self._autostart.an()),
                    "autostart_ziel": self._autostart.ziel(),
                    "autostart_lnk": self._autostart.lnk,
                    "autostart_meldung": getattr(self, "_autostart_meldung", ""),
                    "exe": self._exe_pfad,
                    "symbol": bool(getattr(self, "_symbol_gesetzt", False)),
                    "cas_minimieren": bool(self.nach_cas_minimieren_var.get()),
                    "aufnahme_offen": getattr(self, "_aufnahme", None) is not None,
                    "pid": os.getpid(),
                    "time": time.strftime("%H:%M:%S"),
                    # v3.16.0: WAV-Modus (Ablauf je Schritt mit Zeiten, eingespielte Sekunden, unterdrückte Dialoge)
                    "wav_modus": wav_modus(),
                    "wav_ablauf": self._wav_stand(),
                    "dialoge": list(_WAV_DIALOGE),
                    "audio_datei": getattr(self, "_audio_datei_info", None),
                    "markiert": getattr(self, "_st_markiert", None),
                    # kaiscribe-nummern-zeller-n1-abnahme: Cursor im Befund, letzte Hand-Änderung, kopierter Text
                    "cursor": self._st_cursor(),
                    "ergebnis_edit": getattr(self, "_st_edit", None),
                    "kopiert": getattr(self, "_st_kopiert", None),
                    "kompakt": self._kp_selbsttest(),   # kaiscribe-kompakt-n1 (Fall K)
                    "nur_befund": self._nb_selbsttest(),   # kaiscribe-nur-befund-exe-n1 (Fall N)
                }
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False, indent=1)
            except Exception as e:
                with open(path + ".err", "a", encoding="utf-8") as f:
                    f.write(f"{phase}: {e}\n")

        def demo():
            if os.environ.get("RAKSCRIBE_SELFTEST_DEMO") == "1":
                self.transcript_text.insert("1.0", "Röntgen und Sonographie des linken Schultergelenkes: Tenosynovitis der langen "
                                                   "Bizepssehne, Tendinopathie und Tendinosis calcarea der Supraspinatussehne mit "
                                                   "Begleitbursitis, ansonsten unauffällig.")
                self.result_text.insert("1.0", "## Röntgen und Sonographie des Schultergelenkes links\n\n## Befund\n"
                                               "Flüssigkeitsansammlung in der Sehnenscheide des Caput longum des M. biceps brachii. "
                                               "Supraspinatussehne echoarm verdickt mit intratendinösen Verkalkungen. Bursa "
                                               "subacromialis-subdeltoidea verdickt. Übrige Sehnen der Rotatorenmanschette intakt.\n\n"
                                               "## Ergebnis\n1. Tenosynovitis der langen Bizepssehne links.\n"
                                               "2. Tendinopathie und Tendinosis calcarea der Supraspinatussehne.\n"
                                               "3. Begleitbursitis subacromialis-subdeltoidea.")
                self.update_level_bar(4500)
            self.after(800, lambda: dump("ready"))

        self.after(1200, lambda: (dump("start"), demo()))
        # Testskript legt <state>.trigger mit Phasen-Namen an → Zustand erneut festhalten
        def phase_ausfuehren(phase):
            """Eine Selbsttest-Phase ausführen (aus <state>.trigger bzw. v3.16.0 aus dem WAV-Ablauf).
            True = RaKScribe wurde geschlossen."""
            if phase == "simulate_processing":
                # Fall D (Umbau Schritt 4): „Befund wird erstellt" ohne Aufnahme — danach drückt der Test F10/F9
                self._job.simuliere_verarbeitung()
                self.update_status("PROCESSING", "busy")
                self.record_btn.configure(state="disabled", text=" Verarbeite... (Selbsttest) ")
            if phase in ("taste_f10", "taste_f9"):
                # gleicher Handler wie der F10/F9-Hotkey; Zustand erst nach dessen Ausführung festhalten
                self._hotkeys[phase[-3:].lstrip("_")]()
                self.after(800, lambda p=phase: dump(p))
            elif phase.startswith("sm_"):
                # v3.8.0: SpeechMike-Taste wie vom Gerät (Bericht → Dekodierer → derselbe Handler), z. B. sm_RECORD#1
                self._selbsttest_taste(phase[3:].split("#")[0])
                self.after(1500, lambda p=phase: dump(p))
            elif phase == "befund_aendern":
                self.result_text.insert("end", "\nVon Hand ergänzt.")
                dump(phase)
            elif phase.startswith("chirp#"):
                # v3.15.0 (FAKEAUDIO): nächste Erkennungen der Attrappe, je Abschnitt eine („A|B|C“)
                _SELBSTTEST_CHIRP[:] = phase[6:].split("|")
                dump(phase)
            elif phase.startswith(("maske_klick#", "maske_knopf#", "maske_tippen#", "maske_markieren#")):
                art, _, rest = phase.partition("#")
                nr, _, text = rest.partition("|")
                i = int(nr.split("#")[0])
                self._maske_seite = "maske"   # mammo-maske-cursor-rechts-n1: wie mit der Maus in der Maske
                if art == "maske_klick":
                    self._maske_klick(i)
                elif art == "maske_knopf":
                    self._maske_knopf(i)
                elif art == "maske_markieren":
                    # v3.15.4: Feld i fokussieren und von|bis markieren (wie mit der Maus), z. B. maske_markieren#0|0|7
                    von, _, bis = text.partition("|")
                    self._st_ziel = True
                    self._maske_ui.markieren(i, int(von or 0), int(bis or von or 0))
                else:
                    self._maske_getippt(i, text)
                self.after(800, lambda p=phase: dump(p))
            elif phase.startswith(("befund_markieren#", "befund_fokus_weg", "befund_klick#", "befund_sel_weg")):
                # v3.15.4: Cursor/Markierung im Befund rechts (wie mit der Maus), z. B. befund_markieren#12|20;
                # befund_fokus_weg = Fokus ins Diktat-Feld links (kein Ziel)
                # kaiscribe-sammel-2311: befund_klick#N = echter Einzelklick ohne Auswahl an Stelle N (hebt die
                # Markierung auf); befund_sel_weg = Auswahl verschwindet ohne Klick (wie PLAY/Fokuswechsel in RH 156)
                tb = self.result_text._textbox
                if phase.startswith("befund_markieren#"):
                    von, _, bis = phase.split("#")[1].partition("|")
                    von, bis = int(von or 0), int(bis or von or 0)
                    self._st_ziel = True
                    self._maske_seite = "rechts"   # wie ein Maus-Markieren im Befund (endet mit Loslassen)
                    tb.focus_set()
                    tb.tag_remove("sel", "1.0", "end")
                    if bis > von:
                        tb.tag_add("sel", f"1.0+{von}c", f"1.0+{bis}c")
                    tb.mark_set("insert", f"1.0+{bis}c")
                    self._markierung_merken()
                elif phase.startswith("befund_klick#"):
                    pos = int(phase.split("#")[1].split("|")[0] or 0)
                    self._st_ziel = True
                    tb.focus_set()
                    tb.tag_remove("sel", "1.0", "end")
                    tb.mark_set("insert", f"1.0+{pos}c")
                    self._befund_klick()
                elif phase.startswith("befund_sel_weg"):
                    tb.tag_remove("sel", "1.0", "end")
                    self.transcript_text._textbox.focus_set()
                else:
                    self._st_ziel = False
                    tb.tag_remove("sel", "1.0", "end")
                    tb.tag_remove(MARKIERUNG_TAG, "1.0", "end")   # „kein Ziel“ wie bisher (auch keine Markierung)
                    self.transcript_text._textbox.focus_set()
                dump(phase)
            elif phase.startswith(("ergebnis_loeschen#", "ergebnis_tippen#")):
                # kaiscribe-nummern-zeller-n1-abnahme: wie von Hand im Befund rechts – ganze Zeilen der Ergebnis-Punkte
                # löschen (ergebnis_loeschen#2,4) bzw. am Ende des Ergebnisses eine Zeile tippen (ergebnis_tippen#Text)
                self._st_ergebnis_edit(phase)
                dump(phase)
            elif phase == "befund_kopieren":   # Knopf „Befund kopieren“ (WAV-Modus: Text nur gemerkt, nicht in die Ablage)
                self.copy_formatted_report(aus_knopf=True)
                dump(phase)
            elif phase.startswith("diktat_setzen#"):
                # v3.15.4: bisheriges Diktat links (wie nach einem früheren Diktat) — ohne INS
                self.transcript_text.delete("1.0", "end")
                self.transcript_text.insert("1.0", phase.partition("#")[2])
                dump(phase)
            elif phase.startswith(("nur_text_an", "nur_text_aus")):
                self.nur_text_var.set(phase.startswith("nur_text_an"))   # wie der Schalter „Nur Text“
                self._nur_text_umgeschaltet()
                dump(phase)
            elif phase.startswith("geraet#"):
                # v3.15.4: erkanntes SpeechMike-Modell vorgeben (ambient | premium | keins | auto)
                art = phase.split("#")[1]
                self._st_modell = {"ambient": {"name": "SpeechMike Ambient (PSM5000)", "tasten": _sm.AMBIENT_TASTEN},
                                   "premium": {"name": "SpeechMike Premium (Selbsttest)", "tasten": None},
                                   "keins": {}}.get(art)
                self._maske_anzeigen()
                dump(phase)
            elif phase.startswith("kb_"):
                # v3.15.4: F3/F4 auf der Tastatur (derselbe Handler wie bind_all), z. B. kb_F3#1
                self._maske_tastatur_aktion({"F3": "uebernehmen", "F4": "maske_umschalten"}[phase[3:].split("#")[0]])
                self.after(800, lambda p=phase: dump(p))
            elif phase.startswith("cas_"):
                # v3.10.0: Knöpfe im CAS-Band (cas_testbefund, cas_eol, cas_ins, cas_abbrechen) bzw. nur Zustand
                aktion = {"cas_testbefund": self.cas_testbefund, "cas_eol": self.befund_fertig,
                          "cas_ins": self.sm_ins, "cas_abbrechen": self.cas_abbrechen,
                          "cas_ibl_einfuegen": self.ibl_einfuegen,                 # v3.13.0 Knopf
                          "cas_vorbefund": self._vorbefund_zeigen}.get(phase.split("#")[0])   # v3.14.0
                if aktion:
                    aktion()
                self.after(1500, lambda p=phase: dump(p))
            elif phase.startswith("kopfzeile#"):
                # v3.12.0: Kopfzeile bei Fensterbreite <n> mit „SpeechMike verbunden“ und langem Status
                breite = int(phase.split("#", 1)[1])
                self.state("normal")
                self.geometry(f"{breite}x760")
                self._speechmike_status("Selbsttest")
                self.update_status("KONTROLLE", "ready")
                self.after(1200, lambda p=phase: dump(p))
            elif phase.startswith("text_ins#"):
                # v3.12.0: getippter Text → INS (wie SpeechMike-INS aus dem Diktat-Feld), z. B. mit CAS-Leistungen
                text = phase.partition("|")[2]
                self.transcript_text.delete("1.0", "end")
                self.transcript_text.insert("1.0", text)
                self.befund_aus_text(kontrolle=True)
                self.after(2500, lambda p=phase: dump(p))
            elif phase.startswith(("autostart_an", "autostart_aus")):
                # v3.11.0: derselbe Handler wie der Menü-Haken „Mit Windows starten (wartet minimiert)“
                self.autostart_var.set(phase.startswith("autostart_an"))
                self._autostart_umschalten()
                self.after(800, lambda p=phase: dump(p))
            elif phase.startswith("minimieren"):
                self.iconify()
                self.after(800, lambda p=phase: dump(p))
            elif phase.startswith(("befund_suchen#", "maske_suchen#", "befund_klick_vor#")):
                # v3.16.0 (WAV-Ablauf, Korrektur-Diktat): erste Fundstelle eines Suchtexts markieren (Alternativen mit |,
                # Groß/klein egal) — befund_suchen#Gonarthrose|Erguss bzw. maske_suchen#<Feld>|<Text>|<Text>
                # mammo-maske-cursor-rechts-n1: befund_klick_vor#<Text>|<Text> = Einzelklick (ohne Auswahl) vor die
                # Fundstelle im Befund rechts (Abnahme „Diktat an der Cursor-Stelle“ mit offener Mammo-Maske)
                self._st_suchen_markieren(phase)
                dump(phase)
            elif phase.startswith("audio_laden#"):
                # v3.16.0: Knopf „Audio laden“ mit dieser Datei (ohne Dateidialog): audio_laden#<Pfad>
                self.audio_laden(phase.partition("#")[2])
                self.after(1500, lambda p=phase: dump(p))
            elif phase.startswith("nb_"):
                # kaiscribe-nur-befund-exe-n1 (Fall N): nb_leiste#<ereignis> (Klick auf ✓ ≡ ⊘ S ⇄ ↶ ⏎), nb_alte_ansicht
                # (⋯ → Alte Ansicht), nb_wieder_an (☰ → Nur-Befund-Ansicht), nb_ziel (Umschalter), nb_diktat (einblenden),
                # nb_reset (⋯ → Reset), nb_strg_z
                art = phase.split("#")[0].split("@")[0]
                if art == "nb_leiste":
                    self._nb_leiste(phase.partition("#")[2].split("#")[0])
                elif art == "nb_alte_ansicht":
                    self._nb_alte_ansicht("Selbsttest")
                elif art == "nb_wieder_an":
                    self._nb_wieder_an()
                elif art == "nb_ohne_patient":    # kaiscribe-startansicht-n1: ⋯ → Diktieren ohne Patient
                    self._nb_ohne_patient()
                elif art == "nb_ziel":
                    self._nb_ziel_umschalten()
                elif art == "nb_diktat":
                    self._nb_diktat_umschalten()
                elif art == "nb_reset":
                    self._nb_zuruecksetzen()
                elif art == "nb_strg_z":
                    self._rueckgaengig()
                elif art == "nb_tippen":          # kaiscribe-ordi-gleichstand-n1: Tippzeile + Enter, nb_tippen#<Text>
                    self.nb_tippen.delete(0, "end")
                    self.nb_tippen.insert(0, phase.partition("#")[2].split("#")[0])
                    self.nb_tippen.event_generate("<Return>")
                    if self.nb_tippen.get().strip():       # Fenster ohne Fokus: Enter direkt
                        self._nb_tippen_senden()
                elif art == "nb_knopf":           # echter Mausklick auf die Stelle mit diesem Text in der unteren Leiste
                    self._nb_unten_selbsttest_klick(phase.partition("#")[2].split("#")[0])
                elif art == "nb_birads":
                    self.nb_birads_btn.invoke()
                elif art == "nb_spickzettel":
                    self._nb_spickzettel()
                elif art == "nb_druck":           # kaiscribe-besprochenes-bauen-n1: ⋯ → Vorschau (Druckansicht)
                    self._druck_vorschau("Selbsttest")
                elif art == "nb_druck_zu":
                    self._druck_schliessen()
                self.after(1200, lambda p=phase: dump(p))
            elif phase.startswith("kp_"):
                # kaiscribe-kompakt-n1 (Fall K): kp_kompakt / kp_voll (Menü-Wahl), kp_uebernehmen, kp_struktur, kp_zurueck,
                # kp_birads#2, kp_acr#B, kp_tippen#Text (von Hand am Ende), kp_tipp (Lämpchen-Text zeigen), kp_tipp_weg,
                # kp_frage_ja / kp_frage_nein (Ja/Nein-Leiste beantworten), kp_menue (⋯ öffnen, nach 2,5 s zu)
                art, _, rest = phase.partition("#")
                art = art.split("@")[0]
                if art == "kp_kompakt":
                    self._kp_wahl(_kp.KOMPAKT)
                elif art == "kp_voll":
                    self._kp_wahl(_kp.VOLL)
                elif art == "kp_uebernehmen":
                    self._kp_uebernehmen()
                elif art == "kp_struktur":
                    self.befund_umbauen()
                elif art == "kp_zurueck":
                    self.befund_zuruecksetzen()
                elif art in ("kp_birads", "kp_acr"):
                    self._kp_wert(art[3:], rest.split("|")[0])
                elif art == "kp_tippen":
                    self.result_text.insert("end", "\n" + rest)
                elif art == "kp_tipp":
                    self._kp_tipp(True)
                elif art == "kp_tipp_weg":
                    self._kp_tipp(False)
                elif art in ("kp_frage_ja", "kp_frage_nein"):
                    self._kp_antwort(1 if art == "kp_frage_ja" else 0)
                elif art == "kp_menue":
                    self.after(50, self.kp_menue)
                    self.after(2500, lambda: getattr(self, "_kp_menue_offen", None) is not None
                               and self._kp_menue_offen.unpost())
                self.after(1200, lambda p=phase: dump(p))
            elif phase == "ende":  # v3.13.0: Selbsttest beendet sich selbst (wie Fenster schließen)
                dump(phase)
                self._schliessen()
                return True
            else:
                dump(phase)
            return False

        def poll_trigger():
            trig = path + ".trigger"
            if os.path.exists(trig):
                try:
                    with open(trig, "r", encoding="utf-8") as f:
                        phase = f.read().strip() or "trigger"
                    os.remove(trig)
                    if phase_ausfuehren(phase):
                        return
                except Exception:
                    pass
            self.after(300, poll_trigger)
        self.after(1500, poll_trigger)
        if wav_modus():   # v3.16.0: Ablaufskript (Tasten, Audio-Dateien) im eigenen Thread
            self._st_dump, self._st_phase = dump, phase_ausfuehren
            self.after(1500, self._wav_ablauf_starten)
        # v3.13.0 (Ordi-Probelauf am Büro-PC: nur Läufe, die von selbst enden): RAKSCRIBE_SELFTEST_ENDE=<Sekunden> →
        # Zustand „ende“ festhalten und RaKScribe schließen wie mit X (offener CAS-Auftrag → „abgebrochen“)
        try:
            ende_ms = int(float(os.environ.get("RAKSCRIBE_SELFTEST_ENDE") or 0) * 1000)
        except ValueError:
            ende_ms = 0
        if ende_ms > 0:
            self.after(ende_ms, lambda: (dump("ende"), self._schliessen()))

    def _selbsttest_taste(self, taste):
        """Selbsttest: Druck- und Loslass-Bericht einer SpeechMike-Taste durch den echten Dekodierer schicken."""
        smk = getattr(self, "_speechmike", None)
        if smk is None:
            return
        bit = dict(_sm.TASTEN)[taste]
        self._st_zeit = getattr(self, "_st_zeit", 1000.0) + 1.0
        smk.einspeisen([0x80, 0, 0, 0, 0, 0, 0, bit & 0xFF, bit >> 8], self._st_zeit)
        smk.einspeisen([0x80, 0, 0, 0, 0, 0, 0, 0, 0], self._st_zeit + 0.1)

    # ── v3.16.0: WAV-Modus (Ablaufskript) und „Audio laden“ ──────────────────────────────────────────────────────────
    def _wav_stand(self):
        lf = getattr(self, "_wav_laeufer", None)
        if lf is None:
            return None
        return {"protokoll": list(lf.protokoll), "fehler": lf.fehler, "fertig": lf.fertig,
                "gespielt_s": round(_WAV.gespielt_s, 1) if _WAV is not None else 0.0, "stt_fehler": _WAV_FEHLER}

    def _im_ui(self, fn, timeout=20.0):
        """Aus dem Ablauf-Thread: fn im Tk-Thread ausführen und auf das Ergebnis warten (Tk ist nicht threadsicher)."""
        fertig, erg = threading.Event(), {}

        def lauf():
            try:
                erg["wert"] = fn()
            except Exception as e:
                erg["fehler"] = e
            finally:
                fertig.set()
        self.after(0, lauf)
        if not fertig.wait(timeout):
            raise TimeoutError("Oberfläche antwortet nicht")
        if "fehler" in erg:
            raise erg["fehler"]
        return erg.get("wert")

    def _wav_bedingung(self, name):
        z = self._job.zustand
        cas = getattr(self, "_cas", None)
        return {"cas": cas is not None,
                "leistungen": cas is not None and cas.leistungen is not None,
                "kontext": cas is not None and cas.kontext is not None,
                "maske": bool(self._maske_aktiv()),
                "aufnahme": z == _js.RECORDING,
                "bereit": z in (_js.READY, _js.ERROR),
                "kontrolle": z == _js.READY and bool(getattr(self, "_befund_wartet", False)),
                "kein_cas": cas is None,
                "fertig": z not in (_js.RECORDING, _js.PAUSED, _js.PROCESSING)}[name]

    def _st_suchen_markieren(self, phase):
        art, _, rest = phase.partition("#")
        teile = rest.split("|")
        if art == "maske_suchen":
            i = int(teile.pop(0) or 0)
            ui = getattr(self, "_maske_ui", None)
            try:
                text = ui.zeilen[i]["box"].get("1.0", "end-1c")
            except Exception:
                m = getattr(self, "_maske", None)
                text = _mk.vorschau(m.felder[i], m) if m is not None else ""
        else:
            i, text = None, self.result_text.get("1.0", "end-1c")
        for such in [t for t in teile if t]:
            von = text.lower().find(such.lower())
            if von >= 0:
                bis = von + len(such)
                self._st_ziel = True
                self._maske_seite = "maske" if art == "maske_suchen" else "rechts"   # mammo-maske-cursor-rechts-n1
                if art == "befund_klick_vor":
                    bis = von
                    tb = self.result_text._textbox
                    tb.focus_set()
                    tb.tag_remove("sel", "1.0", "end")
                    tb.mark_set("insert", f"1.0+{von}c")
                    self._befund_klick()
                elif art == "maske_suchen":
                    self._maske_ui.markieren(i, von, bis)
                else:
                    tb = self.result_text._textbox
                    tb.focus_set()
                    tb.tag_remove("sel", "1.0", "end")
                    tb.tag_add("sel", f"1.0+{von}c", f"1.0+{bis}c")
                    tb.mark_set("insert", f"1.0+{bis}c")
                    self._markierung_merken()
                self._st_markiert = {"wo": art, "feld": i, "von": von, "bis": bis, "text": text[von:bis],
                                     "vorher": text[:von], "nachher": text[bis:]}
                log(f"[SELBSTTEST] {art}: markiert {von}–{bis}")
                return
        self._st_markiert = {"wo": art, "feld": i, "fehlt": teile}
        log(f"[SELBSTTEST] {art}: nichts gefunden")

    def _st_cursor(self):
        """Selbsttest: Cursor im Befund rechts (Index + Zeile), None ohne echtes Textfeld."""
        try:
            tb = self.result_text._textbox
            return {"index": tb.index("insert"), "zeile": tb.get("insert linestart", "insert lineend")}
        except Exception:
            return None

    def _st_ergebnis_edit(self, phase):
        """kaiscribe-nummern-zeller-n1-abnahme: Hand-Änderung im Ergebnis wie mit Maus+Entf bzw. Tippen (echte Tk-
        Löschungen/Einfügungen → <<Modified>> → entprellte Neunummerierung). ergebnis_loeschen#2,4 löscht die ganzen
        Zeilen der Punkte 2 und 4 (mit Fortsetzungszeilen), Cursor danach an der ersten Löschstelle;
        ergebnis_tippen#Text hängt eine Zeile ans Ende des Ergebnisses, Cursor dahinter."""
        art, _, wert = phase.partition("#")
        tb = self.result_text._textbox
        zeilen = tb.get("1.0", "end-1c").split("\n")
        kopf = [i for i, z in enumerate(zeilen) if z.lstrip().startswith("#")
                and z.strip().lstrip("#").strip().rstrip(":").strip().lower() == "ergebnis"]
        if not kopf:
            self._st_edit = {"art": art, "fehlt": "Ergebnis"}
            log("[SELBSTTEST] Ergebnis-Änderung: kein Ergebnis-Abschnitt")
            return
        start = kopf[-1] + 1
        ende = next((i for i in range(start, len(zeilen)) if zeilen[i].lstrip().startswith("#")), len(zeilen))
        tb.focus_set()
        tb.tag_remove("sel", "1.0", "end")
        if art == "ergebnis_tippen":
            letzte = max((i for i in range(start, ende) if zeilen[i].strip()), default=start - 1)
            tb.mark_set("insert", f"{letzte + 1}.end")
            tb.insert("insert", "\n" + wert)
            self._st_edit = {"art": art, "text": wert}
            log(f"[SELBSTTEST] Ergebnis: Zeile getippt ({len(wert)} Zeichen)")
            return
        nummern = {int(n) for n in wert.replace(" ", "").split(",") if n.isdigit()}
        bereiche, i = [], start
        while i < ende:
            m = re.match(r"\s*(\d+)\.\s", zeilen[i])
            j = i + 1
            while j < ende and zeilen[j].strip() and not re.match(r"\s*\d+\.\s", zeilen[j]):
                j += 1                                 # Fortsetzungszeilen gehören zum Punkt
            if m and int(m.group(1)) in nummern:
                if bereiche and bereiche[-1][1] == i:   # direkt aufeinanderfolgende Punkte = ein Block
                    bereiche[-1] = (bereiche[-1][0], j)
                else:
                    bereiche.append((i, j))
            i = j if m else i + 1
        for a, b in reversed(bereiche):
            if b < len(zeilen):
                tb.delete(f"{a + 1}.0", f"{b + 1}.0")     # ganze Zeilen samt Zeilenumbruch
            else:
                tb.delete(f"{a}.end", f"{b}.end")        # letzte Zeile: Umbruch davor mit weg
        if bereiche:
            a = bereiche[0][0]
            tb.mark_set("insert", f"{a + 1}.0" if bereiche[0][1] < len(zeilen) else f"{a}.end")
        self._st_edit = {"art": art, "nummern": sorted(nummern), "geloescht": [[a + 1, b] for a, b in bereiche],
                         "cursor_nach": tb.get("insert linestart", "insert lineend")}
        log(f"[SELBSTTEST] Ergebnis: {len(bereiche)} Punkt(e) gelöscht")

    def _wav_fehler_setzen(self, art):
        global _WAV_FEHLER
        _WAV_FEHLER = art
        log(f"[WAV] Ausfall simuliert: {art}")

    def _wav_ablauf_starten(self):
        """v3.16.0: Ablaufskript laden und im eigenen Thread abarbeiten; am Ende Zustand „ende“ festhalten und schließen."""
        dump, phase = self._st_dump, self._st_phase

        def ende():
            def zu():
                dump("ende")
                self._schliessen()
            try:
                self._im_ui(zu, timeout=30)
            except Exception:
                log_exception("[WAV] Schließen")
        try:
            ablauf = _ad.ablauf_laden(os.environ["RAKSCRIBE_WAV_ABLAUF"])
        except _ad.AblaufFehler as e:
            log(f"[WAV] {e}")
            self._wav_laeufer = types_ns(protokoll=[], fehler=str(e), fertig=True)
            threading.Thread(target=ende, daemon=True).start()
            return
        quelle = _WAV or _wav_modus_einrichten()
        self._wav_laeufer = _ad.AblaufLaeufer(ablauf, quelle, {
            "taste": lambda t: self._im_ui(lambda: self._selbsttest_taste(t)),
            "trigger": lambda ph: self._im_ui(lambda: phase(ph)),
            "merke": lambda name: self._im_ui(lambda: dump(name)),
            "bedingung": lambda name: self._im_ui(lambda: self._wav_bedingung(name)),
            "fehler": lambda art: self._im_ui(lambda: self._wav_fehler_setzen(art)),
            "ende": ende}, log=log)
        log(f"[WAV] Ablauf mit {len(ablauf['schritte'])} Schritten gestartet (max. {ablauf['max_s']:g} s).")
        threading.Thread(target=self._wav_laeufer.lauf, daemon=True).start()

    def audio_laden(self, pfad=None):
        """v3.16.0 (Peter 15.10.): Knopf „Audio laden“ — Audio-Datei (wav/mp3/m4a/ogg/opus, Telegram-Sprachnachricht)
        statt Aufnahme. Gleiche Kette wie nach einer Aufnahme (chirp_3 → Befund), Ergebnis rechts zur Kontrolle (nichts
        eingefügt); mit CAS-Auftrag schickt EOL Befund + Datei-Audio als <Nr>.wav an die Brücke."""
        if self._job.vorschau("text") is None:
            self._kurzhinweis("Audio laden: erst Aufnahme bzw. Verarbeitung abwarten")
            return
        if self._nb_ohne_fall_gemeldet():     # kaiscribe-startansicht-n1
            return
        if self._maske_aktiv():
            self._kurzhinweis("Mammo-Maske offen: Audio laden geht im freien Diktat (F4 bzw. Command)", 6000)
            return
        if not keys_ready():
            self.refresh_key_state()
            return
        if not pfad:
            from tkinter import filedialog
            pfad = filedialog.askopenfilename(title="Audio-Datei laden (Diktat)", filetypes=_ad.DATEI_TYPEN)
            if not pfad:
                return
        if self._job.ereignis("text") is None:
            return
        gen = self._job.gen
        self._kontroll_gen = gen             # wie SpeechMike-INS: Befund nur anzeigen, EOL schickt ihn weiter
        self._befund_wartet = self._gesendet = False
        self._einfuegen_ziel, self._basis, self._abschnitte, self._live = None, "", [], {}
        self._audio_datei_info = {"name": os.path.basename(pfad), "sekunden": None, "fehler": ""}
        log(f"[AUDIO] Datei laden: {os.path.splitext(pfad)[1].lower() or '-'}")
        self.transcript_text.delete("1.0", "end")
        self.transcript_text.insert("1.0", f"… Audio-Datei wird erkannt: {os.path.basename(pfad)}")
        self.result_text.delete("1.0", "end")
        self.update_status("PROCESSING", "busy")
        self.record_btn.configure(state="disabled", text=" Verarbeite... ")
        threading.Thread(target=self._audio_datei_verarbeiten, args=(gen, pfad), daemon=True).start()

    def _audio_datei_verarbeiten(self, gen, pfad):
        try:
            pcm = _ad.lesen(pfad, self.samplerate)
        except _ad.AudioFehler as e:
            self._audio_datei_info["fehler"] = str(e)
            log(f"[AUDIO] {e}")
            self._ui(gen, lambda: self.transcript_text.delete("1.0", "end"))
            self.after(0, lambda m=str(e): self._ende_fehler(gen, m, "Audio-Datei"))
            return
        self._audio_datei_info["sekunden"] = round(len(pcm) / float(self.samplerate), 1)
        log(f"[AUDIO] Datei geladen: {len(pcm) / float(self.samplerate):.1f} s")
        if getattr(self, "_cas", None) is not None:
            self._cas_aufnahmen = [_ad.DateiAufnahme(pcm)]   # EOL legt dieses Audio als <Nr>.wav ab
        chirp_text = None
        self._deckel_kuerzel()
        try:
            token = _get_stt_access_token()
            chirp_text = _chirp3_worker(pcm, self.samplerate, 'eu', token) if token else None
        except Exception:
            log_exception("[AUDIO] chirp_3 fehlgeschlagen")
        if not self._job.aktuell(gen):
            log("[AUDIO] Lauf abgebrochen — Ergebnis verworfen.")
            return
        if not (chirp_text and chirp_text.strip()) and _stt.letzte_sperre():   # tagesdeckel-n1
            self._stt_ausfall_merken(gen, pcm, "[AUDIO]")
            self._ui(gen, lambda: self.transcript_text.delete("1.0", "end"))
            self.after(0, lambda: self._ende_fehler(gen, ""))
            return
        if not (chirp_text and chirp_text.strip()):
            self._ui(gen, lambda: self.transcript_text.delete("1.0", "end"))
            self.after(0, lambda: self._ende_kein_text(gen))
            return
        self.final_transcript = self._neuer_text = chirp_text.strip()
        text = self.final_transcript
        self._ui(gen, lambda: (self.transcript_text.delete("1.0", "end"), self.transcript_text.insert("1.0", text)))
        self.process_dictation(gen)

    # ── v3.0: Befund-Formatierung (## versteckt, Überschriften fett) — Text bleibt Markdown für Kopieren ──
    def _setup_report_formatting(self):
        tb = self.result_text._textbox
        tb.tag_configure("md_hidden", elide=True)
        tb.tag_configure("md_title", font=(UI_FONT, 17, "bold"), foreground=ACCENT_PURPLE, spacing1=2, spacing3=6)
        tb.tag_configure("md_head", font=(UI_FONT, 15, "bold"), foreground="#FFFFFF", spacing1=12, spacing3=4)
        # v3.13.2 (Peter 14.10.: „die Titel BWS und LWS sind unterschiedlich eingefärbt“): JEDER Untersuchungstitel wie der
        # erste – nur „Befund“/„Ergebnis“ sind Zwischenüberschriften; ab dem zweiten Titel mit Abstand nach oben
        tb.tag_configure("md_title_n", font=(UI_FONT, 17, "bold"), foreground=ACCENT_PURPLE, spacing1=22, spacing3=6)
        tb.configure(spacing2=3, padx=10, pady=8)
        tb.tag_configure(KP_PRUEF_TAG, foreground=RECORDING_RED)   # kaiscribe-kompakt-n1: „⚠ Prüfen …“-Zeilen rot
        self.transcript_text._textbox.configure(spacing2=3, padx=10, pady=8)

        def on_modified(_evt=None):
            try:
                if not tb.edit_modified():
                    return
                for tag in ("md_hidden", "md_title", "md_title_n", "md_head", KP_PRUEF_TAG):
                    tb.tag_remove(tag, "1.0", "end")
                first = True
                last = int(tb.index("end-1c").split(".")[0])
                for ln in range(1, last + 1):
                    line = tb.get(f"{ln}.0", f"{ln}.end")
                    stripped = line.lstrip()
                    if stripped.startswith("#"):
                        lead = len(line) - len(stripped)
                        hashes = len(stripped) - len(stripped.lstrip("#"))
                        pre = lead + hashes + (1 if stripped[hashes:hashes + 1] == " " else 0)
                        tb.tag_add("md_hidden", f"{ln}.0", f"{ln}.{pre}")
                        kopf = line[pre:].strip().rstrip(":").strip().lower()
                        if kopf in ("befund", "ergebnis"):
                            tag = "md_head"
                        else:
                            tag = "md_title" if first else "md_title_n"
                        tb.tag_add(tag, f"{ln}.{pre}", f"{ln}.end")
                        first = False
                    elif stripped:
                        first = False
                        if stripped.startswith("⚠"):
                            tb.tag_add(KP_PRUEF_TAG, f"{ln}.0", f"{ln}.end")
                self._kp_senf_markieren()
                self._nb_leer_zeigen()
                tb.edit_modified(False)
            except Exception:
                pass

        tb.bind("<<Modified>>", on_modified)

    # ── v3.0: Menü ──
    def open_menu(self):
        # v3.15.4 (Peter 15.10.: Häkchen schwarz auf dunkelblau): selectcolor = Farbe des Häkchens (Windows-Menü)
        m = tk.Menu(self, tearoff=0, bg=BGC_ELEV, fg=TEXT_PRIMARY, activebackground=BGC_CARD,
                    activeforeground="#FFFFFF", selectcolor=MENU_HAKEN, bd=0, font=(UI_FONT, 11))
        if getattr(self, "_kp_bereit", False):   # kaiscribe-kompakt-n1: schlanke Zweitoberfläche (gemerkt je Kürzel)
            m.add_command(label="Kompaktansicht (ein kleines Fenster)", command=lambda: self._kp_wahl(_kp.KOMPAKT))
            m.add_separator()
        if getattr(self, "_nb_widgets", False) and not getattr(self, "_nb_ansicht", False):
            # kaiscribe-nur-befund-exe-n1: Rückweg aus dem Notausgang „Alte Ansicht“ (gilt ab dem nächsten Fall)
            m.add_command(label="Nur-Befund-Ansicht (wie Übung) wieder an", command=self._nb_wieder_an)
            m.add_separator()
        m.add_command(label="Schlüssel-Datei laden…", command=self.load_key_dialog)
        if _praxis_key_path() in _keys.benutzer_schluessel(USER_KEY_PATH):
            m.add_command(label="Gespeicherten Schlüssel entfernen", command=self.remove_user_key)
        m.add_separator()
        m.add_checkbutton(label="Diktat in den Befund: Satzanfang groß", variable=self.gross_satzanfang_var,
                          command=lambda: einstellung_schreiben("gross_satzanfang", bool(self.gross_satzanfang_var.get())))
        m.add_separator()
        # v3.11.0 (Peter 13.10.): Bereitschaft. „An“ heißt: die Verknüpfung liegt im Benutzer-Autostart.
        self.autostart_var.set(self._autostart.an())
        m.add_checkbutton(label="Mit Windows starten (wartet minimiert)", variable=self.autostart_var,
                          command=self._autostart_umschalten, state="normal" if self._exe_pfad else "disabled")
        if self.autostart_var.get():
            ziel = self._autostart.ziel()
            m.add_command(label="   wartet auf: " + _kurzpfad(ziel or "? (Starter fehlt)"), state="disabled")
            if self._exe_pfad and not _bs.gleicher_pfad(ziel, self._exe_pfad):
                m.add_command(label="   → auf diese EXE umstellen", command=self._autostart_umstellen)
        m.add_checkbutton(label="Nach CAS-Befund minimieren", variable=self.nach_cas_minimieren_var,
                          command=lambda: einstellung_schreiben("cas_minimieren", bool(self.nach_cas_minimieren_var.get())))
        m.add_checkbutton(label="IB-Lab-Bausteine übernehmen", variable=self.ibl_var,  # v3.13.0
                          command=self._ibl_umgeschaltet)
        m.add_checkbutton(label="Mammo-Maske bei Mammographie (CAS)", variable=self.maske_var,  # v3.15.0
                          command=self._maske_umgeschaltet)
        m.add_separator()
        m.add_command(label="Audio-Datei laden… (statt Aufnahme)", command=self.audio_laden)   # v3.16.0
        m.add_command(label="Prompt bearbeiten…", command=self.toggle_prompt_view)
        m.add_command(label="Web-App öffnen", command=lambda: __import__("webbrowser").open(
            "https://drpeterkalmar.github.io/RaKScribe26/"))
        m.add_separator()
        m.add_checkbutton(label="SpeechMike-Steuerung (Tasten + Lämpchen)", variable=self.speechmike_var,
                          command=self._speechmike_umschalten)
        smk = getattr(self, "_speechmike", None)
        m.add_command(label="SpeechMike-Diagnose…" + (f"  ({smk.verbunden})" if smk is not None and smk.verbunden
                                                      else "  (nicht verbunden)"), command=self.speechmike_diagnose)
        m.add_separator()
        m.add_command(label=f"STT: Google chirp_3 · LLM: Gemini 3.5 Flash (EU)", state="disabled")
        m.add_command(label="F10 Aufnahme · F9 Neu", state="disabled")
        for zeile in HILFE_SPEECHMIKE:
            m.add_command(label=zeile, state="disabled")
        m.add_command(label="CAS-Diktat (blaues Band): F11 = INS · F12 = EOL → an CAS", state="disabled")  # v3.10.0
        m.add_command(label="Mammo-Maske: " + (_mk.tasten_text(MASKE_TASTEN) or "–") + " · Tastatur: Bild↓/↑ = Feld, F3, F4",
                      state="disabled")  # v3.15.0
        if MASKE_TASTEN_AMBIENT:  # v3.15.4
            m.add_command(label="   SpeechMike Ambient: " + _mk.tasten_text(MASKE_TASTEN_AMBIENT)
                          + " · Text markieren + Record = überschreiben", state="disabled")
        x = self.menu_btn.winfo_rootx()
        y = self.menu_btn.winfo_rooty() + self.menu_btn.winfo_height() + 4
        try:
            m.tk_popup(x - 250, y)
        finally:
            m.grab_release()

    # ── v3.0: Schlüssel laden / Sperre ──
    def load_key_dialog(self):
        from tkinter import filedialog
        import shutil
        path = filedialog.askopenfilename(title="Praxis-Schlüssel wählen (kaiscribe-praxis-key.json)",
                                          filetypes=[("Praxis-Schlüssel", "*.json"), ("Alle Dateien", "*.*")])
        if not path:
            return
        try:
            data = json.loads(_read_text_robust(path))
            if not _keys.ist_praxis_schluessel(data):
                raise ValueError("kein kombinierter Praxis-Schlüssel")
            os.makedirs(USER_KEY_DIR, exist_ok=True)
            shutil.copyfile(path, USER_KEY_PATH)
        except Exception as e:
            messagebox.showerror("Schlüssel nicht erkannt",
                                 "Bitte kaiscribe-praxis-key.json (früher rakscribe-praxis-key.json) aus dem "
                                 "Praxis-Drive wählen.\n\n"
                                 f"Details: {e}")
            return
        global speech_client
        speech_client = None
        init_google_speech()
        self.refresh_key_state()
        if keys_ready():
            messagebox.showinfo("Schlüssel geladen", "Praxis-Schlüssel gespeichert — KaiScribe ist bereit.\n"
                                "Er bleibt auch nach EXE-Updates erhalten.")

    def remove_user_key(self):
        if not messagebox.askyesno("Schlüssel entfernen", "Gespeicherten Praxis-Schlüssel entfernen?"):
            return
        for p in _keys.benutzer_schluessel(USER_KEY_PATH):   # neuer und alter Name im Benutzer-Ordner
            try:
                os.remove(p)
            except Exception:
                pass
        global speech_client, _SA_CREDENTIALS
        speech_client = None
        _SA_CREDENTIALS = None
        init_google_speech()
        self.refresh_key_state()

    def refresh_key_state(self):
        ok = keys_ready()
        if ok:
            self._job.entsperren()
            self.key_chip.configure(text="  ✓ Schlüssel aktiv  ", fg_color="#15261F", text_color=READY_GREEN)
            if self.gate is not None:
                self.gate.destroy()
                self.gate = None
            if not self.is_recording and self._status_raw in ("LOCKED", "READY"):
                self.update_status("READY", "ready")
            self.record_btn.configure(state="normal")
        else:
            self._job.sperren()
            self.key_chip.configure(text="  Kein Schlüssel  ", fg_color="#2D2413", text_color=WARN_AMBER)
            self.record_btn.configure(state="disabled")
            self.update_status("LOCKED", "ready")
            self._show_gate()

    def _show_gate(self):
        if self.gate is not None:
            return
        self.gate = ctk.CTkFrame(self.main_container, fg_color=BGC_MAIN, corner_radius=0)
        self.gate.place(relx=0, rely=0, relwidth=1, relheight=1)
        box = ctk.CTkFrame(self.gate, fg_color=BGC_ELEV, corner_radius=18, border_width=1,
                           border_color=BORDER_STRONG, width=460, height=330)
        box.place(relx=0.5, rely=0.46, anchor="center")
        box.pack_propagate(False)
        ctk.CTkLabel(box, text="🔑", font=(UI_FONT, 30), width=58, height=58, corner_radius=16,
                     fg_color="#1A2640").pack(pady=(28, 10))
        ctk.CTkLabel(box, text="Praxis-Schlüssel laden", font=(UI_FONT, 20, "bold"),
                     text_color=TEXT_PRIMARY).pack()
        ctk.CTkLabel(box, text="KaiScribe ist gesperrt, bis der Schlüssel geladen ist.\n"
                               "Datei: kaiscribe-praxis-key.json (früher rakscribe-praxis-key.json)",
                     font=(UI_FONT, 13), text_color=TEXT_MUTED, justify="center").pack(pady=(8, 18))
        ctk.CTkButton(box, text="Schlüssel-Datei wählen…", height=46, width=320, corner_radius=10,
                      font=(UI_FONT, 14, "bold"), fg_color=ACCENT_PURPLE, hover_color=ACCENT_HOVER,
                      command=self.load_key_dialog).pack()
        ctk.CTkLabel(box, text="Einmal laden genügt — bleibt auch nach Updates gespeichert.",
                     font=(UI_FONT, 11), text_color=TEXT_FAINT).pack(pady=(14, 0))

    def on_device_changed(self, choice):
        self.selected_device_index = self.device_mapping.get(choice, sd.default.device[0])
        print(f"[AUDIO] Eingabegerät geändert auf: {choice} (Index: {self.selected_device_index})")

    def toggle_prompt_view(self):
        if self.prompt_window is None or not self.prompt_window.winfo_exists():
            self.prompt_window = ctk.CTkToplevel(self)
            self.prompt_window.title("System Prompt Konfiguration")
            self.prompt_window.geometry("600x500")
            self.prompt_window.after(10, lambda: self.prompt_window.focus())
            
            txt = ctk.CTkTextbox(self.prompt_window, font=("Consolas", 12))
            txt.pack(fill="both", expand=True, padx=20, pady=20)
            txt.insert("1.0", INITIAL_PROMPT_CONTENT)
            
            def save():
                global INITIAL_PROMPT_CONTENT
                INITIAL_PROMPT_CONTENT = br.prompt_normalisieren(txt.get("1.0", "end-1c"))   # LF wie beim Laden (Cache)
                try:
                    with open(os.path.join(BASE_DIR, "radiology_prompt.txt"), 'w', encoding='utf-8') as f:
                        f.write(INITIAL_PROMPT_CONTENT)
                except: pass
                self.prompt_window.destroy()

            ctk.CTkButton(self.prompt_window, text="Speichern", command=save, fg_color=ACCENT_PURPLE).pack(pady=(0, 20))
        else:
            self.prompt_window.focus()

    def update_status(self, text, type="ready"):
        raw = (text or "").upper()
        self._status_raw = raw
        label, dot, bg = STATUS_STYLE.get(raw, (text, {"busy": WARN_AMBER, "recording": RECORDING_RED}.get(type, READY_GREEN), "#1B2030"))
        if raw in ERGAENZUNG_STATUS and getattr(self, "_einfuegen_ziel", None) is not None:
            label = ERGAENZUNG_STATUS[raw]  # v3.18.9: Diktat geht wörtlich an die Cursor-Stelle im Befund
            n = len(getattr(self, "_ziel_text", "") or "")
            if n:                           # kaiscribe-sammel-2311: Markierung wird ersetzt
                label = MARKIERUNG_STATUS[raw].format(n=n)
            if raw == "PAUSED" and getattr(self, "_erg_offen", 0):   # ergaenzung-ohne-ins-n1: Abschnitt kommt gleich
                label = ERGAENZUNG_STATUS["PROCESSING"] if not n else MARKIERUNG_STATUS["PROCESSING"].format(n=n)
        elif raw in EINBAU_STATUS.get(getattr(self, "_einbau", None), {}):
            label = EINBAU_STATUS[self._einbau][raw]   # 3.19.16: „Ergänzung“ bzw. „Neuer Befund“
        elif raw in ("RECORDING", "PAUSED") and getattr(self, "_maske_lauf", False) \
                and getattr(self, "_maske", None) is not None:
            label = f"{MASKE_STATUS.format(feld=self._maske.feld.label)} · {label}"   # mammo-maske-cursor-rechts-n1
        if raw == "RECORDING" and getattr(self, "_live_aus", False):
            label += " · Live-Anzeige ausgefallen"  # Umbau Schritt 6: Aufnahme läuft trotzdem weiter
        self.status_badge.configure(text=f"   ●  {label}   ", fg_color=bg, text_color=TEXT_PRIMARY)
        # farbiger Punkt: CTkLabel kann nur eine Textfarbe → Pill-Rand über Hintergrund, Punkt in Textfarbe des Status
        self.status_badge.configure(text_color=dot if raw in ("RECORDING", "PAUSED", "ERROR", "PROCESSING", "LOCKED")
                                    else TEXT_PRIMARY)
        self._led_aktualisieren()  # v3.8.0: SpeechMike-LED folgt dem Zustand
        self._kp_rand(raw)         # kaiscribe-kompakt-n1: Aufnahme = roter Rand am Befundfeld
        self._nb_kopf_aktualisieren()   # kaiscribe-nur-befund-exe-n1: Aufnahme-Knopf + Statuszeile über dem Befund

    def update_recording_timer(self):
        if self.is_recording:
            elapsed = int(time.time() - self.recording_start_time)
            pause = self._job.zustand == _js.PAUSED  # v3.8.0
            self.record_btn.configure(text=" Aufnahme Stoppen (F10) · Pause " if pause
                                      else f" Aufnahme Stoppen (F10) ({elapsed}s) ")
            self.after(1000, self.update_recording_timer)

    def update_processing_timer(self):
        if not self.is_recording and self._status_raw == "PROCESSING":
            elapsed = int(time.time() - self.processing_start_time)
            remaining = max(0, self.eta_seconds - elapsed)
            if remaining > 0:
                self.record_btn.configure(text=f" Verarbeite... {elapsed}s (ca. {remaining}s verbleibend) ")
            else:
                self.record_btn.configure(text=f" Fast fertig... {elapsed}s ")
            self.after(1000, self.update_processing_timer)

    def reset_dictation(self):
        # F9/Neu: läuft eine Aufnahme → Mikrofon zu, nichts verarbeiten; läuft die Verarbeitung → Lauf abbrechen
        # (v3.2.3, Gutachten P1-2: Ergebnis wird verworfen, nichts eingefügt). Die Generationsnummer steigt in jedem Fall.
        aktion = self._job.ereignis("reset")
        if aktion == "stop_und_reset":
            self.is_recording = False
            self._aufnahme_stoppen()
        elif aktion == "abbrechen":
            log("[UI] Verarbeitung abgebrochen (F9) — Ergebnis wird verworfen.")
        log("[UI] Zurücksetzen angefordert. Lösche Transkription, Befund und Aufnahmedaten.")
        if aktion not in ("stop_und_reset", "abbrechen"):   # kaiscribe-georg-2011-n1: „↶ Rückgängig“ holt den Stand zurück
            self._stand_merken()                            # (nicht das halbe Diktat einer verworfenen Aufnahme)
        elif self._ergaenzt_befund():   # Kanban #518 (kp 23.11.2026, 2×): F1/F9 während einer Ergänzung – rechts steht ein
            self._stand_merken(diktat=getattr(self, "_basis", "") or "")   # fertiger Befund, der bleibt zurückholbar
        self.final_transcript = ""
        self.stream_transcript = ""
        self.stream_interim = ""
        self._einfuegen_ziel = self._einbau = None
        self._nb_lauf, self._nb_warten = False, []   # kaiscribe-nur-befund-exe-n1: Gerüst kommt gleich neu (neue Sitzung)
        self._stand_leeren()       # 3.19.16: F1/F9 Neu = ausdrücklich neuer Befund, Reset-Stand dieses Falls verworfen
        self._sm_sitzung_leeren()  # v3.8.0: Nachdiktat/Abschnitte/Kontrollschritt verwerfen
        if getattr(self, "_cas", None) is not None:  # v3.10.0: F9 leert nur das Diktat, der CAS-Auftrag bleibt offen
            self._cas_aufnahmen, self._cas_test = [], False
            self._cas_hinweise_zeigen([])
            self._ibl_befund_leeren()  # v3.13.0: die Bausteine bleiben beim Auftrag, nur ihr Stand im Befund geht
        self.transcript_text.delete("1.0", "end")
        self.result_text.delete("1.0", "end")
        self._ibl_geruest_text = None
        self._live_rechts_aus = False    # kaiscribe-geruest-unauffaellig-plaza-n1: Gerüst kommt gleich neu
        if getattr(self, "_maske", None) is not None:   # v3.15.0: Maske wieder wie beim Öffnen (Vorschläge)
            self._maske.neu()
            self._maske_lauf, self._maske_abschnitte, self._maske_offen_k = False, {}, None
            self._maske_warnung_version = self._maske_befund_version = None
            self._maske_warnung, self._maske_ins_warnung = self._maske.werte_abweichung(), False
            log("[MASKE] Neu: alle Felder wieder Vorschlag")
        if getattr(self, "_cas", None) is not None:
            self._ibl_band_zeigen()
            self.after(50, self._ibl_geruest_pruefen)      # v3.14.0: IB-Lab-Gerüst wieder vorab
        if self._job.zustand == _js.LOCKED:
            self.refresh_key_state()
        else:
            self.update_status("READY", "ready")
            self.record_btn.configure(state="normal", text=" Aufnahme Starten (F10) ", fg_color=ACCENT_PURPLE)
        self.level_indicator.configure(width=0)
        self._maske_anzeigen()

    def _aufnahme_stoppen(self):
        if self._aufnahme is not None:
            self._aufnahme.stop()  # der Capture-Thread schließt das Mikrofon

    def _aufnahme_starten(self, gen):
        """Mikrofon (Capture-Thread) und Live-Anzeige (Streaming-Thread) getrennt starten (Gutachten P1-4)."""
        a = _af.Aufnahme(
            sd, self.samplerate, self.selected_device_index,
            streaming=_streaming,                               # v3.16.0: eine Stelle (WAV-Modus: Ausfall)
            request_bauen=lambda b: speech.StreamingRecognizeRequest(audio_content=b),
            on_level=lambda rms: self.after(0, self.update_level_bar, rms),
            on_stream_fehler=lambda e: self._live_anzeige_fehler(gen, e),
            on_capture_fehler=lambda e: self._capture_fehler(gen, e),
            log=log, live=getattr(self, "_live_an", True))
        # Streaming-Text mit der Abschnittsnummer seiner Sitzung (v3.8.0: Anzeige nach SpeechMike-Pausen)
        a.on_text = lambda text, is_final: self.after(0, self.update_interim_text, text, is_final, gen, a.stream_abschnitt)
        self._aufnahme = a
        if getattr(self, "_cas", None) is not None:  # v3.10.0: Aufnahmen dieses CAS-Diktats sammeln (→ <Nr>.wav)
            if not self._basis and not getattr(self, "_maske_lauf", False):   # v3.15.0: Maske = ein Diktat, viele Aufnahmen
                self._cas_aufnahmen = []  # neues Diktat statt Nachdiktat: frühere Aufnahmen gehören nicht dazu
            self._cas_aufnahmen.append(a)
        a.start()

    def _live_anzeige_fehler(self, gen, e):
        """Streaming-Thread: Fehler der Live-Anzeige — nur loggen und anzeigen, die Aufnahme läuft weiter (P1-4)."""
        log_exception("[GOOGLE] Live-Anzeige ausgefallen — Aufnahme läuft weiter")

        def zeigen():
            self._live_aus = True
            if self._status_raw == "RECORDING":
                self.update_status("RECORDING", "recording")
        self._ui(gen, zeigen)

    def _capture_fehler(self, gen, e):
        """Capture-Thread: Mikrofon nicht nutzbar → Aufnahme abbrechen (wie bisher)."""
        log_exception("[RECORD] Fehler im Capture-Thread")
        self._ui(gen, lambda: messagebox.showerror("Aufnahme-Fehler", f"Das Mikrofon konnte nicht genutzt werden:\n{e}"))
        self.after(0, self.cancel_recording_due_to_error, gen)

    def _ui(self, gen, fn):
        """UI-Änderung aus einem Hintergrund-Thread — nur, wenn der Lauf gen noch aktuell ist."""
        self.after(0, lambda: fn() if self._job.aktuell(gen) else None)

    def toggle_recording(self):
        self._toggle_calls = getattr(self, "_toggle_calls", 0) + 1
        aktion = self._job.vorschau("toggle")
        if aktion is None:
            if self._job.zustand == _js.PROCESSING:
                # v3.2.3 (Gutachten P1-2): F10 während "Befund wird erstellt" ignorieren — sonst startete eine neue
                # Aufnahme in den laufenden Job hinein (vermischte/leere Befunde, "Bereit" bei laufendem Mikrofon).
                log("[RECORD] F10 während der Verarbeitung ignoriert.")
            else:
                self.refresh_key_state()  # gesperrt: Schlüssel fehlt
            return
        self._aufnahme_umschalten("toggle", aktion)

    def _aufnahme_umschalten(self, ereignis, aktion, basis="", kontrolle=False):
        """Aufnahme starten bzw. beenden — F10 (ereignis "toggle") und SpeechMike (record/ins) über DENSELBEN Weg.
        v3.8.0: basis = bisheriges Diktat (SpeechMike-Nachdiktat, F10: immer leer), kontrolle = Ergebnis nur anzeigen
        und NICHT einfügen (SpeechMike-INS; F10: False = wie bisher kopieren + einfügen)."""
        if aktion == "start" and self._nb_ohne_fall_gemeldet():   # kaiscribe-startansicht-n1
            return
        if aktion == "start" and not keys_ready():
            self.refresh_key_state()
            return
        # kaiscribe-georg-2011-n1 (Georg 20.11.2026, RH 7: „Aufnahme starten“ hat den ganzen Text gelöscht): würde der
        # Start noch nicht übergebenen Text verwerfen → erst fragen; der Stand wird gemerkt (Rückgängig-Knopf).
        # Merge 3.20.0: steht rechts ein Befund, ergänzt das Diktat ihn seit 3.19.16 (nichts geht verloren) → keine Frage
        nb_start = aktion == "start" and self._nb_aktiv() and not self._maske_aktiv()   # kaiscribe-nur-befund-exe-n1
        if nb_start and self._kp_kette_aktiv() and self._kp_kette_cursor():
            nb_start = False      # kp-evolution-kompakt-n1: Cursor ohne Markierung → wörtlich an der Stelle wie bisher
        if aktion == "start" and not nb_start and not basis and not self._maske_aktiv() and self._start_verwirft_text() \
                and self._einfuege_ziel_ermitteln() is None:
            if not messagebox.askyesno("Aufnahme starten",
                                       "Links/rechts steht noch Text, der nicht an CAS übergeben ist.\n\n"
                                       "Neue Aufnahme starten und den Text ersetzen?\n"
                                       "(„↶ Rückgängig“ holt ihn danach zurück.)"):
                log("[RECORD] Start abgebrochen – vorhandener Text bleibt")
                return
            self._stand_merken()
        if not speech_client:
            if not init_google_speech():
                messagebox.showerror("Fehler", "Google Cloud Speech-to-Text konnte nicht initialisiert werden. Bitte prüfen Sie Ihre Credentials (JSON-Datei) und die Internetverbindung.")
                return
        self._job.ereignis(ereignis)
        gen = self._job.gen

        if aktion == "start":
            log("[RECORD] Aufnahme wird gestartet...")
            self._maske_lauf = self._maske_aktiv()   # v3.15.0: Abschnitt je Feld statt eines Diktats
            self._maske_abschnitte, self._maske_offen_k = {}, None
            self._ziel_text = ""
            if self._maske_lauf and getattr(self, "_maske_seite", "maske") == "rechts":
                # mammo-maske-cursor-rechts-n1 (Peter 03.12.2026, RH091): zuletzt in den Befund rechts geklickt bzw.
                # dort markiert → gleiche Regel wie ohne Maske: Cursor/Markierung rechts gewinnt, das Diktat kommt
                # wörtlich an diese Stelle, die Maske bleibt unverändert (kein Neubau aus der Maske)
                self._einfuegen_ziel = self._einfuege_ziel_ermitteln()
                if self._einfuegen_ziel is not None:
                    self._maske_lauf = False
                    log("[MASKE] Record: Cursor/Markierung im Befund rechts → Ergänzung an Cursor, Maske bleibt "
                        "unverändert")
                else:
                    log("[MASKE] Record: Befund rechts ohne Cursor (Fokus weg) → Maskenfeld")
            else:
                self._einfuegen_ziel = None if self._maske_lauf else self._einfuege_ziel_ermitteln()
            if self._einfuegen_ziel is not None and self._ziel_text:
                log(f"[EINFÜGEN] {MARKIERUNG.format(n=len(self._ziel_text))}: Diktat ersetzt Stelle "
                    f"{self._einfuegen_ziel} (wörtlich, Nur Text {'an' if self.nur_text_aktiv() else 'aus'}).")
            elif self._einfuegen_ziel is not None:
                log(f"[EINFÜGEN] {ERGAENZUNG}: Diktat wird an Stelle {self._einfuegen_ziel} in den Befund eingefügt "
                    f"(wörtlich, Nur Text {'an' if self.nur_text_aktiv() else 'aus'}).")
            self._einbau = self._einbau_bestimmen()
            self._nb_lauf = bool(nb_start)
            if nb_start:
                # kaiscribe-nur-befund-exe-n1: jede Pause/jeder Stopp arbeitet den Abschnitt ein (nie INS, nie Neuaufbau);
                # eine Markierung im Befund wird festgehalten und überdiktiert (§5)
                self._einfuegen_ziel, self._ziel_text, self._einbau = None, "", NB_EINBAU
                self._nb_marke_festhalten()
                self._nb_cursor_festhalten(ohne=bool(self._nb.marke))
                self._nb_vorschau_text = ""
                basis = self.transcript_text.get("1.0", "end-1c").strip()   # links (ausgeblendet) wächst das Diktat
                log("[NURBEFUND] Aufnahme: Pause/Stopp arbeitet ein (ohne INS)")
            self._erg_zuruecksetzen()   # ergaenzung-ohne-ins-n1: Pause fügt ab jetzt abschnittsweise ein (mit Cursor)
            self._vor_lauf = self.result_text.get("1.0", "end-1c")
            self.final_transcript = ""
            self.stream_transcript = ""
            self.stream_interim = ""
            self._live_aus = False
            self._live_an = self._live_anzeige_an()   # live-anzeige-aus-kp-n1: kp → kein Streaming, keine Reparatur
            self._deckel_kuerzel()
            self._stt_fehler = False
            self._basis, self._abschnitte, self._live = basis, [], {}
            self._kontroll_gen, self._befund_wartet, self._gesendet = None, False, False
            neu_befund = self._einbau in (_bf.NEU, _bf.GERUEST)
            if getattr(self, "_cas", None) is not None and neu_befund:   # 3.19.16: Ergänzung → Befund bleibt, samt Stand
                self._cas_hinweise_zeigen([])  # v3.12.0: Hinweise gehören zum vorigen Befund
                self._ibl_befund_leeren()      # v3.13.0: ebenso der Stand der IB-Lab-Werte im Befund
            self.transcript_text.delete("1.0", "end")
            if basis:
                self.transcript_text.insert("1.0", basis)  # Nachdiktat: bisheriges Diktat bleibt stehen
            # 3.19.16: das rechte Feld wird beim Start NIE mehr geleert (Gerüst bzw. Text bleiben sichtbar, bis das
            # Ergebnis kommt; Ergänzungen bauen sich in den stehenden Befund ein)
            log(f"[BEFUNDFELD] Record: {_bf.STATUS.get(self._einbau, self._einbau)}"
                + (" (an Cursor-Stelle)" if self._einbau == _bf.CURSOR else ""))
            self.is_recording = True
            
            self.update_status("RECORDING", "recording")   # v3.18.9: mit Cursor im Befund „Ergänzung an Cursor-Stelle“
            self.record_btn.configure(text=" Aufnahme Stoppen (F10) (0s) ", fg_color=RECORDING_RED)
            self.level_indicator.configure(fg_color=READY_GREEN, width=0)

            self.recording_start_time = time.time()
            self.update_recording_timer()

            self._aufnahme_starten(gen)
            log("[RECORD] Aufnahme- und Live-Anzeige-Thread gestartet." if self._live_an
                else "[RECORD] Aufnahme gestartet (Live-Anzeige aus).")
            self._repariert_anzeigen()   # live aus: „● Aufnahme läuft“
            if self._maske_lauf:
                self._maske_abschnitt_oeffnen()
                log(f"[MASKE] Aufnahme ins Feld {self._maske.feld.id}")
                self._maske_anzeigen()
        else:
            if kontrolle:
                self._kontroll_gen = gen  # v3.8.0 INS: Befund nur anzeigen, EOL schickt ihn weiter
            log("[RECORD] Aufnahme wird beendet...")
            if getattr(self, "_maske_lauf", False):
                self._maske_abschnitt_schliessen(weiter=False)   # letzter Abschnitt gehört dem aktiven Feld
            self.is_recording = False
            self._aufnahme_stoppen()
            self._stopp_zeit = time.time()   # live-anzeige-aus-kp-n1: Stopp → Text links (Log „Text links nach … s“)
            self._repariert_anzeigen()

            self.update_status("PROCESSING", "busy")
            
            # Schätze ETA basierend darauf, ob es ein Normalbefund ist
            raw_est = self.transcript_text.get("1.0", "end-1c").strip()
            if raw_est.startswith("[..") and raw_est.endswith("..]"):
                raw_est = raw_est[3:-3].strip()
            
            is_normal = _nb.is_pure_normal_finding(raw_est, DISPLAY_NAMES) if raw_est else False
            if getattr(self, "_nb_lauf", False):
                self.eta_seconds = 3        # kaiscribe-nur-befund-exe-n1: nur der Rest seit der letzten Pause
            elif is_normal:
                self.eta_seconds = 1
            else:
                self.eta_seconds = 120

            self.processing_start_time = time.time()
            self.record_btn.configure(state="disabled", text=f" Verarbeite... (ca. {self.eta_seconds}s) ")
            self.update_processing_timer()

            maske_lauf = getattr(self, "_maske_lauf", False)
            if not maske_lauf and (getattr(self, "_erg_bis", 0) or getattr(self, "_erg_offen", 0)
                                   or getattr(self, "_nb_lauf", False)):
                # ergaenzung-ohne-ins-n1: die Pausen haben schon eingefügt → nur noch der Rest seit der letzten Pause
                a = self._aufnahme

                def rest():
                    try:
                        if a is not None:
                            a.warten(timeout_stream=1.0)
                        pcm = a.samples() if a is not None else None
                        n = len(pcm) if pcm is not None else 0
                    except Exception:
                        log_exception("[EINFÜGEN] Rest der Ergänzung")
                        n = 0
                    self.after(0, lambda: self._erg_abschnitt(gen, a, n, fertig=True))
                threading.Thread(target=rest, daemon=True).start()
                return

            def wait_and_process():
                try:
                    if maske_lauf:
                        self._maske_verarbeiten(gen)      # v3.15.0: Felder statt eines Diktats
                    else:
                        self._warten_und_verarbeiten(gen)
                except Exception as e:
                    log_exception("[PROCESS] Unerwarteter Fehler")
                    self.after(0, lambda m=f"Fehler bei der Verarbeitung:\n{e}": self._ende_fehler(gen, m))

            threading.Thread(target=wait_and_process, daemon=True).start()

    def _warten_und_verarbeiten(self, gen):
        log("[PROCESS] Warte auf Mikrofon und Live-Anzeige...")
        aufnahme = self._aufnahme
        if aufnahme is not None:
            aufnahme.warten(timeout_stream=6.0)  # letzte Streaming-Antworten dürfen noch eintreffen
        log("[PROCESS] Aufnahme-Threads beendet oder Timeout erreicht.")

        # ═══ CHIRP 3 Volltranskription (v2.9.10) ═══
        # Das Streaming dient nur der Live-Anzeige. Für die finale Transkription wird die KOMPLETTE Aufnahme
        # noch einmal an chirp_3 (STT v2, WER 2,4% vs 16,7%) geschickt.
        chirp_text = all_pcm = None
        try:
            all_pcm = aufnahme.samples() if aufnahme is not None else None  # vollständiger Puffer, auch nach Streaming-Fehler
            if all_pcm is not None and len(all_pcm) > 16000:
                log(f"[CHIRP3] Volltranskription: {len(all_pcm)/16000:.0f}s Audio")
                self._ui(gen, lambda: self.update_status("PROCESSING", "busy"))
                token = _get_stt_access_token()
                chirp_text = _chirp3_worker(all_pcm, 16000, 'eu', token) if token else None
        except Exception:
            log_exception("[CHIRP3] Volltranskription fehlgeschlagen — Streaming-Transkript bleibt.")
        ohne_live = aufnahme is not None and not getattr(aufnahme, "live", True)
        gesperrt = _stt.letzte_sperre() if not (chirp_text and chirp_text.strip()) else None   # tagesdeckel-n1
        if ohne_live and not (chirp_text and chirp_text.strip()) and self._job.aktuell(gen) \
                and all_pcm is not None and len(all_pcm) > 16000:
            chirp_text = self._chirp_neuversuch(all_pcm, 0, len(all_pcm), "[CHIRP3]")   # live-anzeige-aus-kp-n1
        if not self._job.aktuell(gen):
            log("[PROCESS] Lauf abgebrochen — chirp_3-Ergebnis verworfen, keine Befund-Erstellung.")
            return

        # Endtext festlegen: ab hier keine Streaming-Antworten mehr übernehmen (Gutachten P2-5)
        self._job.ereignis("chirp_done", gen)
        basis = getattr(self, "_basis", "")
        self._neuer_text = ""  # v3.8.0: nur das in DIESER Aufnahme Diktierte (Einfügen an der Cursor-Stelle)
        if chirp_text and chirp_text.strip():
            self._neuer_text = chirp_text.strip()
            self.final_transcript = (basis + " " + self._neuer_text).strip()  # v3.8.0: Nachdiktat hängt an
            log(f"[CHIRP3] OK: {len(self.final_transcript)} Zeichen")
            text = self.final_transcript
            t_stopp = getattr(self, "_stopp_zeit", None)

            def links_zeigen():
                self.transcript_text.delete("1.0", "end")
                self.transcript_text.insert("1.0", text)
                if t_stopp:   # live-anzeige-aus-kp-n1: Messwert Stopp → Text links (Bericht)
                    log(f"[CHIRP3] Text links nach {time.time() - t_stopp:.1f} s ab Stopp"
                        + ("" if getattr(self, "_live_an", True) else " (Live-Anzeige aus)"))
            if getattr(self, "_einfuegen_ziel", None) is None:
                self._ui(gen, links_zeigen)
            else:   # ergaenzung-ohne-ins-n1 (Peter 26.11.: „links wird Text angefügt“): links bleibt das Diktat stehen
                log(f"[EINFÜGEN] {ERGAENZUNG}: links bleibt das bisherige Diktat, nichts angehängt.")
        elif ohne_live and all_pcm is not None and len(all_pcm) > 16000:
            # live-anzeige-aus-kp-n1 (unter 1 s Audio wie bisher „Kein Text diktiert“): kein Streaming-Text zum Retten (Reparaturen je Pause gibt es ohne Live-Anzeige
            # nicht; vorhandene nehmen wir trotzdem) → sonst Audio behalten + rote Zeile, nie still leer
            rep = " ".join(t for t in (getattr(self, "_abschnitte", []) or []) if t).strip()
            if rep:
                self._neuer_text = rep
                self.final_transcript = (basis + " " + rep).strip()
                log(f"[CHIRP3] Kein Ergebnis – Text aus {len(rep)} Zeichen reparierter Abschnitte")
            else:
                self._stt_ausfall_merken(gen, all_pcm, "[CHIRP3]")
                self._ui(gen, lambda: self._ende_fehler(gen, ""))
                return
        else:
            if gesperrt and all_pcm is not None and len(all_pcm) > 16000:
                # tagesdeckel-n1 (mit Live-Anzeige, z. B. rg): Audio sichern + rote Zeile; ein schon angezeigter Live-Text
                # wird wie bisher gerettet (kostet nichts mehr)
                self._stt_ausfall_merken(gen, all_pcm, "[CHIRP3]")
            log("[CHIRP3] Kein Ergebnis — nutze Streaming-Transkript weiter.")
            # Rettung: finale Streaming-Abschnitte, sonst der letzte Zwischenstand (wie bisher aus der Anzeige)
            if basis or getattr(self, "_abschnitte", []):  # v3.8.0: Nachdiktat / reparierte Abschnitte nach Pausen
                self._neuer_text = _seg.rettung("", self._abschnitte, getattr(self, "_live", {}))
                salvaged = (basis + " " + self._neuer_text).strip()
            else:
                salvaged = self.stream_transcript.strip() or self.stream_interim.strip()
                self._neuer_text = salvaged
            if salvaged:
                self.final_transcript = salvaged
                log(f"[GOOGLE] Text gerettet: {len(salvaged)} Zeichen")

        self.process_dictation(gen)

    def cancel_recording_due_to_error(self, gen):
        if self._job.ereignis("capture_failed", gen) is None:
            return  # Fehler einer alten Aufnahme — die laufende nicht abwürgen
        log("[RECORD] Aufnahme aufgrund eines Fehlers abgebrochen.")
        self.is_recording = False
        self._aufnahme_stoppen()
        self.update_status("ERROR", "busy")
        self.record_btn.configure(state="normal", text=" Aufnahme Starten (F10) ", fg_color=ACCENT_PURPLE)
        self.level_indicator.configure(fg_color=READY_GREEN, width=0)

    def update_interim_text(self, transcript, is_final, gen, abschnitt=0):
        # Gutachten P2-5: Streaming-Text nur für die Anzeige (stream_transcript), nie in final_transcript; nach dem
        # Endtext (chirp_3) oder aus einem alten Lauf verwirft die Zustandsmaschine verspätete Antworten.
        # v3.8.0: je Abschnitt (SpeechMike-Pausen) — ein reparierter Abschnitt ersetzt seinen Live-Text (segmente.py).
        if self._job.ereignis("stream_final" if is_final else "stream_interim", gen) is None:
            return
        live = self._live.setdefault(abschnitt, ["", ""])
        if not is_final:
            self.stream_interim = transcript
            live[1] = transcript
        else:
            log(f"[GOOGLE] Finaler Zwischenabschnitt erkannt: {len(transcript)} Zeichen")
            self.stream_transcript += transcript + " "
            self.stream_interim = ""
            live[0] += transcript + " "
            live[1] = ""
        self._diktat_anzeigen()
        self._live_rechts_planen()   # kaiscribe-geruest-unauffaellig-plaza-n1: Live-Check rechts (entprellt, ohne Modell)
        if getattr(self, "_maske_lauf", False):
            self._maske_anzeigen()

    def update_level_bar(self, rms):
        max_val = 10000  # Kalibriert auf typische Sprachlautstärke (vorher 1500)
        level = min(rms / max_val, 1.0)
        self.level_indicator.configure(width=level * self.level_container.winfo_width())
        # Dynamische Pegel-Farben (Grün -> Gelb -> Rot)
        color = READY_GREEN
        if level > 0.8:
            color = RECORDING_RED
        elif level > 0.4:
            color = "#F39C12"
        self.level_indicator.configure(fg_color=color)

    def _einfuege_ziel_ermitteln(self):
        """v3.5.0 (Peter 07.10.): Steht der Cursor im Befund-Feld (Fokus dort, RaKScribe vorne, Befund nicht leer),
        wird das nächste Diktat als korrigierter Text an dieser Stelle eingefügt bzw. ersetzt die Markierung.
        Rückgabe (start, ende) als Zeichen-Offsets im Befundtext oder None (= normales Diktat)."""
        self._ziel_text = ""
        try:
            tb = self.result_text._textbox
            if not self.result_text.get("1.0", "end-1c").strip():
                return None
            # kaiscribe-sammel-2311: eine Markierung (eigener Tag, hält auch ohne Fokus/„sel“) wird ersetzt – auch im
            # IB-Lab-Gerüst; die markierte Stelle samt Text wird jetzt festgehalten
            m = self._markierung()
            if m is not None:
                a, b = tb.index(f"1.0+{m[0]}c"), tb.index(f"1.0+{m[1]}c")
                self._ziel_text = tb.get(a, b)
            else:
                if self._nur_geruest():
                    return None                   # v3.14.0: im IB-Lab-Gerüst wird normal diktiert, nicht eingefügt
                if not (getattr(self, "_st_ziel", False) or getattr(self, "_klick_gilt", False)) \
                        and (self.focus_get() is not tb or not _fokus_ist_eigenes_fenster()):
                    return None
                a = b = tb.index("insert")
            self._klick_n_ziel = getattr(self, "_klick_n", 0)
            # Tk-Marken wandern mit, falls während der Aufnahme im Befund getippt wird
            tb.mark_set("diktat_a", a)
            tb.mark_gravity("diktat_a", "left")
            tb.mark_set("diktat_b", b)
            tb.mark_gravity("diktat_b", "right")
            return self._offset(a), self._offset(b)
        except Exception as e:
            log(f"[EINFÜGEN] Cursor-Stelle nicht lesbar: {e}")
            return None

    def _offset(self, index):
        r = self.result_text._textbox.count("1.0", index, "chars")
        return int((r[0] if isinstance(r, tuple) else r) or 0)

    # ── kaiscribe-sammel-2311 (Peter 23.11.2026): Markierung festhalten ──────────────────────────────────────────────
    # RH 156: Markierung beim Start erkannt, PLAY in der Pause → „sel“ weg, Cursor am Markierungsende → eingefügt statt
    # ersetzt. RH 165: in der Pause markiert, beim Weiter-Diktieren nur noch 2 Zeichen der Markierung übrig. Jetzt:
    # jede Auswahl im Befund wird als Tag MARKIERUNG_TAG gemerkt (bleibt sichtbar); sie geht nur durch einen echten
    # Einzelklick ohne Auswahl im Befund weg (dann gilt der Cursor) oder durch eine neue Auswahl (die gilt dann).
    def _markierung_merken(self, _evt=None):
        """<<Selection>> im Befund: neue, nicht leere Auswahl = Markierung. Auswahl weg (Fokuswechsel, PLAY, anderes
        Feld markiert) ändert nichts."""
        try:
            tb = self.result_text._textbox
            r = tb.tag_ranges("sel")
            if r and self._offset(str(r[-1])) > self._offset(str(r[0])):
                tb.tag_remove(MARKIERUNG_TAG, "1.0", "end")
                tb.tag_add(MARKIERUNG_TAG, str(r[0]), str(r[-1]))
        except Exception:
            pass

    def _befund_klick(self, _evt=None):
        """Maustaste im Befund losgelassen: ohne Auswahl = echter Einzelklick → Markierung aufgehoben, Cursor gilt."""
        self._maske_seite = "rechts"   # mammo-maske-cursor-rechts-n1: mit Mammo-Maske gilt jetzt der Befund rechts
        try:
            tb = self.result_text._textbox
            if not tb.tag_ranges("sel"):
                tb.tag_remove(MARKIERUNG_TAG, "1.0", "end")
                self._klick_n = getattr(self, "_klick_n", 0) + 1
            else:
                self._markierung_merken()
        except Exception:
            pass
        self._nb_klick_merken()        # ordi-gleichstand-n1: Ziel des nächsten Nachdiktats (Nur Befund)

    def _markierung(self):
        """Aktuelle Markierung im Befund als (von, bis) – frische Auswahl zuerst, sonst der gemerkte Tag; None = keine."""
        tb = self.result_text._textbox
        self._markierung_merken()
        r = tb.tag_ranges(MARKIERUNG_TAG)
        if not r:
            return None
        a, b = self._offset(str(r[0])), self._offset(str(r[-1]))
        return (a, b) if b > a else None

    def _markierung_setzen(self, von, bis):
        tb = self.result_text._textbox
        tb.tag_remove(MARKIERUNG_TAG, "1.0", "end")
        if bis > von:
            tb.tag_add(MARKIERUNG_TAG, f"1.0+{von}c", f"1.0+{bis}c")

    def _markierung_sichern(self):
        """Vor dem Neuschreiben des Felds (IB-Lab-Gerüst aktualisiert, Werte nachgekommen): (text, von) der Markierung."""
        try:
            m = self._markierung()
            if m is None:
                return None
            return self.result_text.get("1.0", "end-1c")[m[0]:m[1]], m[0]
        except Exception:
            return None

    def _markierung_wiederherstellen(self, gesichert):
        """… danach: derselbe Text (nächstes wörtliches Vorkommen) ist wieder markiert; fehlt er, bleibt nichts markiert."""
        if not gesichert:
            return
        try:
            text, von = gesichert
            a, b, art = markierung_stelle(self.result_text.get("1.0", "end-1c"), von, von + len(text), text)
            if art in ("gleich", "wiedergefunden"):
                self._markierung_setzen(a, b)
                log(f"[EINFÜGEN] Markierung ({len(text)} Zeichen) nach Neuschreiben des Befunds gehalten.")
            else:
                self._markierung_setzen(0, 0)
                log(f"[EINFÜGEN] Markierung ({len(text)} Zeichen) nach Neuschreiben des Befunds nicht mehr da.")
        except Exception:
            log_exception("[EINFÜGEN] Markierung wiederherstellen")

    def _kl_nachziehen(self, neu, von, cursor, gemerkt):
        """kai-sonntag-kaiscribe-n1 (Kanban #567): nach dem Ersetzen einer Markierung K&L-Klammer und Standardsatz des
        Teils passend zum diktierten Grad-Adjektiv (befundfeld.kl_nach_ersetzen). Fehler → Text bleibt wie ersetzt."""
        try:
            neu2, cursor2, aend = _bf.kl_nach_ersetzen(neu, von, cursor, cursor, ersetzt=gemerkt)
        except Exception:
            log_exception("[EINFÜGEN] K&L nachziehen")
            return neu, cursor
        if aend:
            log("[EINFÜGEN] K&L nachgezogen: " + " · ".join(aend))
        return neu2, cursor2

    def _einfuegen_an_ziel(self, gen, ziel, text):
        """Läuft im UI-Thread: korrigierten Text an der gemerkten Stelle einsetzen, Cursor dahinter."""
        if not self._job.aktuell(gen):
            return
        try:  # aktuelle Lage der Marken (falls inzwischen getippt wurde)
            ziel = (self._offset("diktat_a"), self._offset("diktat_b"))
        except Exception:
            pass
        v = getattr(self, "gross_satzanfang_var", None)
        gross = bool(v.get()) if v is not None else True
        vorher = self.result_text.get("1.0", "end-1c")
        # kaiscribe-sammel-2311: ersetzt wird genau der beim Start/Weiter festgehaltene markierte Text
        gemerkt = getattr(self, "_ziel_text", "") or ""
        von, bis, art = markierung_stelle(vorher, ziel[0], ziel[1], gemerkt)
        ziel = (von, bis)
        # kaiscribe-schulter-ergebnis-n1 (Georg 23.11.2026, Punkt 62): Cursor im Ergebnis + „zweitens …“ → neuer Punkt 2,
        # die folgenden rücken nach (nie doppelte Nummern, nie überschreiben); mit Markierung bleibt es beim Ersetzen
        e = _bf.ergebnis_einfuegen(vorher, text, gross, cursor=ziel[0]) if ziel[0] == ziel[1] else None
        neu, cursor = e if e is not None else _einf.einfuegen(vorher, ziel[0], ziel[1], text, gross=gross)
        if gemerkt:   # Kanban #567: Markierung überdiktiert → K&L-Grad/Standardsatz nachziehen
            neu, cursor = self._kl_nachziehen(neu, ziel[0], cursor, gemerkt)
        self._feld_setzen(neu, vorher)   # 3.19.16: Strg+Z im Befundfeld holt den Stand davor zurück
        self._einfuegen_ziel = self._einbau = None  # v3.18.9: verbraucht — danach wieder die normalen Statusmeldungen
        self._ziel_text = ""
        self._ziel_art = art
        if gemerkt:
            log(f"[EINFÜGEN] Markierung ersetzt ({art}): {len(gemerkt)} markierte Zeichen durch {len(text.strip())} "
                f"Zeichen an Stelle {tuple(ziel)}.")
        else:
            log(f"[EINFÜGEN] {ERGAENZUNG}: {len(text.strip())} Zeichen an Stelle {tuple(ziel)} eingefügt.")
        try:
            tb = self.result_text._textbox
            tb.mark_set("insert", f"1.0+{cursor}c")
            tb.see("insert")
            tb.focus_set()
        except Exception:
            pass

    # ── kaiscribe-ergaenzung-ohne-ins-n1 (Peter 26.11.2026, Diktat 20261126060) ─────────────────────────────────────────
    # „Ich setze den Cursor im rechten Fenster an die falsch autobefundete Stelle und will durch Darüberdiktieren schnell
    # korrigieren, ohne tippen zu müssen.“ Vorher kam der Text erst mit INS, EOL in der Pause sagte „Erst INS“, links
    # stand das Diktat angehängt – Peter traute INS nicht und verwarf alles. Jetzt: mit Cursor/Markierung rechts erkennt
    # jede Pause den eben gesprochenen Abschnitt sofort (chirp_3 nur auf diesem Abschnitt + Fehlhör-Liste + Korrektur wie
    # „Nur Text“) und setzt ihn wörtlich an die Stelle (ersetzt die Markierung). Weiter-Diktieren hängt dahinter an, ein
    # Klick/eine neue Markierung in der Pause lenkt den nächsten Abschnitt dorthin. INS/F10 fügt nur noch den Rest seit
    # der letzten Pause ein, nie ein Neuaufbau. EOL in der Pause schließt direkt ab (alles steht ja rechts).
    def _erg_zuruecksetzen(self):
        q = getattr(self, "_erg_q", None)
        if q is not None:
            q.put(None)
        self._erg_q, self._erg_q_gen = None, None
        self._erg_bis, self._erg_offen, self._erg_n = 0, 0, 0
        self._erg_jobs, self._erg_quelle, self._erg_letzt = [], "marken", None
        self._erg_vorher, self._erg_eol, self._erg_mark_n = None, False, 0

    def _erg_ziel_nehmen(self):
        """Ziel des nächsten Abschnitts: die beim Start/Weiter gemerkte Stelle (Tk-Marken, wandern beim Tippen mit) bzw.
        None = hinter dem zuletzt Eingefügten."""
        if getattr(self, "_erg_quelle", "marken") != "marken":
            return None
        self._erg_quelle = "folge"
        z = self._einfuegen_ziel
        try:
            z = (self._offset("diktat_a"), self._offset("diktat_b"))
        except Exception:
            pass
        return {"von": z[0], "bis": z[1], "text": getattr(self, "_ziel_text", "") or ""}

    def _erg_abschnitt(self, gen, a, ende, fertig=False):
        """UI-Thread: Audio seit dem letzten eingefügten Abschnitt bis ende erkennen und einfügen lassen (der Reihe nach)."""
        if not self._job.aktuell(gen):
            return
        start = getattr(self, "_erg_bis", 0)
        self._erg_bis = max(start, ende)
        lang = ende - start >= _seg.MIN_SAMPLES
        if not lang and not fertig:
            log("[EINFÜGEN] Pause ohne neuen Abschnitt (unter 0,5 s) – nichts einzufügen.")
            return
        nb_lauf = bool(getattr(self, "_nb_lauf", False))   # kaiscribe-nur-befund-exe-n1: Abschnitt wird eingearbeitet
        nb_s = getattr(self, "_nb", None)
        job = {"gen": gen, "a": a, "s": start, "e": ende, "ziel": None if nb_lauf else self._erg_ziel_nehmen(),
               "fertig": fertig, "leer": not lang, "nb": nb_lauf,
               "marke": (dict(nb_s.marke) if (nb_lauf and nb_s is not None and nb_s.marke and lang) else None)}
        if job["marke"] is not None:
            nb_s.marke = None          # gehört jetzt diesem Abschnitt
        self._erg_offen = getattr(self, "_erg_offen", 0) + 1
        self._erg_jobs = getattr(self, "_erg_jobs", []) + [job]
        if lang and nb_lauf:
            log(f"[NURBEFUND] Abschnitt ({(ende - start) / self.samplerate:.1f} s) wird erkannt und eingearbeitet"
                + (" (ersetzt die Markierung)." if job["marke"] else "."))
        elif lang:
            log(f"[EINFÜGEN] Abschnitt ({(ende - start) / self.samplerate:.1f} s) wird erkannt und "
                + ("an der markierten Stelle eingesetzt." if job["ziel"] and job["ziel"]["text"] else
                   "an der Stelle eingefügt." if job["ziel"] else "hinter der Ergänzung angehängt."))
        if self._status_raw in ("PAUSED", "PROCESSING"):
            self.update_status(self._status_raw, "recording" if self._status_raw == "PAUSED" else "busy")
        self._repariert_anzeigen()
        q = getattr(self, "_erg_q", None)
        if q is None or getattr(self, "_erg_q_gen", None) != gen:
            q = _Queue()
            self._erg_q, self._erg_q_gen = q, gen
            threading.Thread(target=self._erg_arbeiter, args=(q,), daemon=True).start()
        q.put(job)

    def _erg_arbeiter(self, q):
        """Hintergrund-Thread je Aufnahme: Abschnitte streng der Reihe nach erkennen, einsetzen lassen, dann der nächste."""
        while True:
            job = q.get()
            if job is None:
                return
            text = None
            if not job["leer"] and self._job.aktuell(job["gen"]):
                try:
                    pcm = job["a"].samples() if job["a"] is not None else None
                    token = _get_stt_access_token()
                    roh = _chirp3_worker(pcm[job["s"]:job["e"]], self.samplerate, 'eu', token) \
                        if (pcm is not None and token) else None
                    if roh and roh.strip() and job.get("nb"):
                        # kaiscribe-nur-befund-exe-n1: wie die Übung – Spracherkennung + Fehlhör-Liste, dann nur_befund
                        text = apply_misheard(roh.strip()).strip() or None
                    elif roh and roh.strip():
                        erg = _pl.nur_text_aus_diktat(roh.strip(), _pipeline_kontext())
                        text = None if erg.leer else erg.report
                except Exception:
                    log_exception("[EINFÜGEN] Abschnitt der Ergänzung nicht erkannt")
            if text and job.get("nb") and not job.get("marke"):
                self._nb_cursor_warten()
            fertig = threading.Event()

            def ui(job=job, text=text):
                try:
                    self._erg_einsetzen(job, text)
                finally:
                    fertig.set()
            self.after(0, ui)
            fertig.wait(20)
            if job["fertig"]:
                return

    def _nb_cursor_warten(self, hoechstens=60.0):
        """Hintergrund-Faden: Nachdiktat am Cursor, der Befund wird aber noch geordnet → erst das (≡ App.tsx nbRechnen), dann
        sucht KaiScribe die Stelle im neuen Text."""
        s, bis = getattr(self, "_nb", None), time.monotonic() + hoechstens
        while s is not None and self._nb is s and s.cursor is not None and s.ki_laeuft() and time.monotonic() < bis:
            time.sleep(0.1)

    def _erg_einsetzen(self, job, text):
        """UI-Thread: erkannten Abschnitt an seiner Stelle einsetzen; Strg+Z holt den Stand vor der ganzen Ergänzung."""
        gen = job["gen"]
        if job.get("nb") and self._job.aktuell(gen):
            try:                         # kaiscribe-nur-befund-exe-n1: Abschnitt einarbeiten (nur_befund)
                return self._nb_abschnitt_fertig(job, text)
            except Exception:
                log_exception("[NURBEFUND] Abschnitt nicht eingearbeitet – wird wörtlich angehängt")
                self._kurzhinweis("⚠ Nur Befund: Abschnitt wörtlich angehängt – bitte prüfen", 10000)
                job["nb"], job["ziel"] = False, None
                text = job.get("nb_rest", text)
                self._hermes_ablegen(self._nb)
        self._erg_offen = max(0, getattr(self, "_erg_offen", 0) - 1)
        self._erg_jobs = [j for j in getattr(self, "_erg_jobs", []) if j is not job]
        if not self._job.aktuell(gen):
            log("[EINFÜGEN] Lauf abgebrochen – Abschnitt verworfen, nichts eingefügt.")
            return
        nur_zeichen = False
        self._eol_abschnitt_merken(text)
        if text:
            v = getattr(self, "gross_satzanfang_var", None)
            gross = bool(v.get()) if v is not None else True
            vorher = self.result_text.get("1.0", "end-1c")
            z = job["ziel"]
            if z is None:
                p = getattr(self, "_erg_letzt", None)
                if p is None:
                    p = (self._einfuegen_ziel or (len(vorher), len(vorher)))[1]
                von, bis, art, gemerkt = p, p, "folge", ""
            else:
                gemerkt = z["text"]
                von, bis, art = markierung_stelle(vorher, z["von"], z["bis"], gemerkt)
            von, bis = max(0, min(von, len(vorher))), max(0, min(bis, len(vorher)))
            # kaiscribe-punkt-satzende-n1 (RH 22, 16.12.2026): Abschnitt beginnt mit „Punkt“ → Zeichen ans Wort davor
            text = br.stt_woerter_anschluss(vorher[:von], text) or ""
            if not text.strip():
                nur_zeichen = True
                log("[EINFÜGEN] Abschnitt war nur „Punkt“ o. Ä. und das Zeichen steht schon – nichts eingefügt.")
        if text and text.strip():
            e =_bf.ergebnis_einfuegen(vorher, text, gross, cursor=von) if von == bis else None
            neu, cursor = e if e is not None else _einf.einfuegen(vorher, von, bis, text, gross=gross)
            if gemerkt:   # Kanban #567: Markierung überdiktiert → K&L-Grad/Standardsatz nachziehen
                neu, cursor = self._kl_nachziehen(neu, von, cursor, gemerkt)
            if getattr(self, "_erg_vorher", None) is None:
                self._erg_vorher = vorher
            self._feld_setzen(neu, vorher)
            self._rueck = self._erg_vorher          # Strg+Z = Stand vor der ganzen Ergänzung
            delta = len(neu) - len(vorher)
            for j in self._erg_jobs:                # später angeklickte Stellen rücken mit
                if j["ziel"] is not None and j["ziel"]["von"] >= bis:
                    j["ziel"]["von"] += delta
                    j["ziel"]["bis"] += delta
            self._erg_letzt, self._erg_n = cursor, getattr(self, "_erg_n", 0) + 1
            self._ziel_text, self._ziel_art = "", art
            if not job["fertig"]:
                self._einfuegen_ziel = (cursor, cursor)
            try:
                tb = self.result_text._textbox
                tb.tag_remove(MARKIERUNG_TAG, "1.0", "end")   # die Markierung ist verbraucht
                tb.tag_remove("sel", "1.0", "end")
                for m in ("diktat_a", "diktat_b", "insert"):
                    tb.mark_set(m, f"1.0+{cursor}c")
                tb.see("insert")
                tb.focus_set()
            except Exception:
                pass
            if gemerkt:
                self._erg_mark_n = len(gemerkt)
                log(f"[EINFÜGEN] Markierung ersetzt ({art}): {len(gemerkt)} markierte Zeichen durch {len(text.strip())} "
                    f"Zeichen an Stelle {(von, bis)} (ohne INS).")
            else:
                log(f"[EINFÜGEN] {ERGAENZUNG}: {len(text.strip())} Zeichen an Stelle {(von, bis)} eingefügt (ohne INS).")
        elif not job["leer"] and not nur_zeichen:
            log("[EINFÜGEN] Abschnitt nicht erkannt – nichts eingefügt (Aufnahme bleibt erhalten).")
            self._kurzhinweis("⚠ Ergänzung nicht erkannt – bitte die Stelle noch einmal diktieren", 10000)
        if job["fertig"]:
            if getattr(self, "_erg_offen", 0):
                return
            self._einfuegen_ziel = self._einbau = None
            self._ziel_text = ""
            nb_war = getattr(self, "_nb_lauf", False)
            self._nb_lauf = False
            self._lauf_fertig(gen)
            if nb_war:
                self._nb_nach_aufnahme()
            if getattr(self, "_erg_eol", False):
                self._erg_eol = False
                self._kurzhinweis(ERGAENZUNG_EOL_FERTIG, 8000)
            elif getattr(self, "_erg_n", 0):
                self._kurzhinweis(self._erg_hinweis(), 8000)
            return
        if self._status_raw == "PAUSED":
            self.update_status("PAUSED", "recording")
        self._repariert_anzeigen()
        if text and not getattr(self, "_erg_offen", 0):
            if getattr(self, "_erg_eol", False):
                self._erg_eol = False
                self._kurzhinweis(ERGAENZUNG_EOL_FERTIG, 8000)
            elif self._job.zustand == _js.PAUSED:
                self._kurzhinweis(self._erg_hinweis(" – Record: weiter dahinter · EOL: abschließen"), 8000)

    def _erg_fertig_hinweis(self, text, ms):
        """Hinweis nach dem Einfügen; kam das Einfügen von EOL, sagt er „EOL nochmals zum Abschließen“."""
        if getattr(self, "_erg_eol", False):
            self._erg_eol = False
            text, ms = ERGAENZUNG_EOL_FERTIG, 8000
        self._kurzhinweis(text, ms)

    def _erg_hinweis(self, zusatz=""):
        n = getattr(self, "_erg_mark_n", 0)
        t = f"Markierten Text ersetzt ({n} Zeichen)" if n else f"{ERGAENZUNG} eingefügt"
        if getattr(self, "_ziel_art", "") == "veraendert":
            t += " – die Markierung war inzwischen verändert, bitte prüfen (Strg+Z = zurück)"
        return t + zusatz

    def _erg_ziel_gilt(self):
        return getattr(self, "_einfuegen_ziel", None) is not None and not getattr(self, "_maske_lauf", False)

    def _erg_eol_aktion(self):
        if getattr(self, "_maske_lauf", False):
            return _bf.EOL_SENDEN if self._job.zustand in (_js.READY, _js.ERROR) else _bf.EOL_SPERRE
        return _bf.eol_aktion(self._job.zustand, getattr(self, "_einbau", None), self._erg_ziel_gilt(),
                              getattr(self, "_erg_offen", 0))

    def _erg_abschliessbar(self):
        """Pause, alle Abschnitte stehen rechts → die Aufnahme kann ohne weiteres Einfügen enden."""
        return self._job.zustand == _js.PAUSED and self._erg_eol_aktion() == _bf.EOL_ABSCHLIESSEN

    def _erg_beenden(self, wodurch):
        """Aufnahme in der Pause beenden, ohne noch etwas einzufügen (alles steht schon rechts)."""
        gen = self._job.gen
        self.is_recording = False
        self._aufnahme_stoppen()
        self._job.ereignis("ins")
        self._job.ereignis("report_done", gen)
        q = getattr(self, "_erg_q", None)
        if q is not None:
            q.put(None)
        self._erg_q = None
        self._einfuegen_ziel = self._einbau = None
        self._ziel_text = ""
        self._befund_wartet, self._gesendet = True, False
        self.record_btn.configure(state="normal", text=" Aufnahme Starten (F10) ", fg_color=ACCENT_PURPLE)
        self.level_indicator.configure(fg_color=READY_GREEN, width=0)
        self.update_status("KONTROLLE", "ready")
        self._repariert_anzeigen()
        log(f"[EINFÜGEN] {wodurch} in der Pause: Ergänzung steht rechts – Aufnahme beendet, nichts neu aufgebaut.")

    def _ergaenzung_einfuegen_jetzt(self):
        """Offenes Diktat einer Ergänzung jetzt einfügen: mit Cursor = Pause (Abschnitt kommt an die Stelle), sonst wie INS
        (Ergänzung ans Ende des passenden Befundteils). Nie ein Neuaufbau."""
        z = self._job.zustand
        if z == _js.RECORDING and self._erg_ziel_gilt():
            self._pausieren("stop")
        elif z in (_js.RECORDING, _js.PAUSED):
            self._aufnahme_umschalten("ins", "stop", kontrolle=True)

    def _eol_vorbereiten(self):
        """EOL: True = jetzt weiterschicken. Während einer Ergänzung nie „Erst INS“ – offenes Diktat wird erst eingefügt
        (EOL danach nochmals), in der Pause mit allem rechts schließt EOL direkt ab. „Erst INS“ nur ohne Befund rechts."""
        akt = self._erg_eol_aktion()
        if akt == _bf.EOL_ABSCHLIESSEN:
            self._erg_beenden("EOL")
        elif akt == _bf.EOL_WARTEN:
            self._erg_eol = True
            self._kurzhinweis(ERGAENZUNG_EOL, 8000)
            return False
        elif akt == _bf.EOL_EINFUEGEN:
            self._erg_eol = True
            log("[EINFÜGEN] EOL bei offener Ergänzung – erst einfügen, EOL danach nochmals.")
            self._ergaenzung_einfuegen_jetzt()
            self._kurzhinweis(ERGAENZUNG_EOL, 8000)
            return False
        elif akt == _bf.EOL_SPERRE:
            self._kurzhinweis("Erst INS, Befund prüfen, dann EOL")
            return False
        if self._job.vorschau("eol") is None or not _sm.sendefaehig(self.result_text.get("1.0", "end-1c").strip()):
            self._kurzhinweis("Erst INS, Befund prüfen, dann EOL")
            return False
        self._satzzeichen_jetzt()          # kaiscribe-punkt-satzende-n1: nie „… Trauma Punkt“ an CAS/RIS
        self._nummern_jetzt(sofort=True)   # kaiscribe-nummern-zeller-n1: was nach CAS geht, ist lückenlos nummeriert
        self._druck_schliessen()           # kaiscribe-besprochenes-bauen-n1: Vorschau zeigt nach EOL nichts Altes mehr
        return True

    def _satzzeichen_jetzt(self):
        """kaiscribe-punkt-satzende-n1 (Peter 16.12.2026, RH 22): letzte Sicherung vor EOL (CAS-Brücke wie Strg+V) – ein
        gesprochenes „Punkt“/„Komma“/„Doppelpunkt“ … am Zeilen-/Satzende wird zum Zeichen, egal auf welchem Weg es ins
        Feld kam (Ergänzung ohne Neuaufbau, getippt, Lektor, Senf …). Zeichen für Zeichen (Fett/Cursor bleiben).
        → Anzahl geänderter Stellen."""
        if self._nd_wortgleich():            # kaiscribe-nachdiktat-vidierliste-n1: bestehender Text bleibt Zeichen für Zeichen
            return 0
        try:
            text = self.result_text.get("1.0", "end-1c")
            edits = br.stt_woerter_edits(text)
            if not edits:
                return 0
            neu = br.edits_anwenden(text, edits)
            for attr in ("_maske_befund_text", "_kp_vorschlag_text"):   # keine Handänderung
                if text == getattr(self, attr, None):
                    setattr(self, attr, neu)
            tb = getattr(self.result_text, "_textbox", None)
            if tb is None:
                self.result_text.delete("1.0", "end")
                self.result_text.insert("1.0", neu)
            else:
                nummern_in_tk(tb, text, edits)
            log(f"[BEFUNDFELD] Gesprochenes Satzzeichen vor dem Weiterschicken ersetzt ({len(edits)} Stelle(n)).")
            return len(edits)
        except Exception:
            log_exception("[BEFUNDFELD] Satzzeichen vor EOL")
            return 0

    def _ergaenzung_offen(self):
        """Steht gerade Diktiertes einer Ergänzung noch NICHT rechts? (Aufnahme läuft, wird eingefügt, Nachdiktat offen)"""
        if self._job.zustand not in (_js.RECORDING, _js.PAUSED, _js.PROCESSING):
            return False
        return self._erg_eol_aktion() in (_bf.EOL_EINFUEGEN, _bf.EOL_WARTEN)

    def _ergaenzung_offen_fragen(self, was, offen=False):
        """Fenster zu / CAS abbrechen bei offener Ergänzung: nicht still verlieren (Peter 26.11., Fall 20261126060).
        True = Vorgang abbrechen (Ergänzung wird eingefügt), False = weitermachen. offen = der Aufrufer weiß schon, dass
        Diktiertes offen ist (Nur Befund, _nb_diktat_offen)."""
        if not (offen or self._ergaenzung_offen()) or wav_modus() or os.environ.get("RAKSCRIBE_SELFTEST"):
            return False
        log(f"[EINFÜGEN] {was} bei offener Ergänzung – Rückfrage.")
        if messagebox.askyesno(was, "Das eben Diktierte steht noch nicht im Befund.\n\n"
                                    "Ja = jetzt rechts einfügen (es wird nichts geschlossen)\n"
                                    "Nein = Diktiertes verwerfen und fortfahren"):
            log(f"[EINFÜGEN] {was}: Ergänzung wird zuerst eingefügt.")
            if self._job.zustand != _js.PROCESSING:
                self._ergaenzung_einfuegen_jetzt()
            self._kurzhinweis(f"Ergänzung wird eingefügt – danach „{was}“ bitte noch einmal", 8000)
            return True
        log(f"[EINFÜGEN] {was}: offene Ergänzung verworfen (bestätigt).")
        return False

    def befund_kopieren_knopf(self):
        """Knopf „Befund kopieren“: bei offener Ergänzung erst einfügen (nie ohne das Nachdiktat kopieren)."""
        if self._ergaenzung_offen():
            log("[EINFÜGEN] Befund kopieren bei offener Ergänzung – erst einfügen, dann nochmals kopieren.")
            if self._job.zustand != _js.PROCESSING:
                self._ergaenzung_einfuegen_jetzt()
            self._kurzhinweis("Ergänzung wird eingefügt – danach „Befund kopieren“ noch einmal", 8000)
            return False
        return self.copy_formatted_report(aus_knopf=True)

    # ── 3.19.16 (Peter 20.11.2026, kaiscribe-befundfeld-sicher-n1): Befundfeld nie still überschreiben ─────────────────
    # „Wenn schon was rechts steht und ich dazudiktieren möchte, wird manchmal alles gelöscht oder der Titel ändert sich,
    # irgendwie random.“ Ursache: ohne Fokus im Feld (kurzer Klick in Plaza/CAS) baute jedes Diktat einen neuen Befund.
    # Jetzt: Text rechts → Ergänzung (befundfeld.ergaenzen), neuer Befund nur bei leerem Feld / Gerüst / F1 Neu.
    # Knöpfe im BEFUND-Kopf: Clear all, Reset (erster Vorschlag des Falls), Restructure (Umbau mit Peters Vorrang).
    # Jeder dieser Schritte und jedes Diktat: Strg+Z im Befundfeld holt den Stand davor (ein Schritt, nochmal = wieder vor).
    def _einbau_bestimmen(self):
        if getattr(self, "_maske_lauf", False):
            return _bf.MASKE
        rechts = self.result_text.get("1.0", "end-1c")
        fehl = getattr(self, "_fehl_stand", None)
        if fehl and rechts.strip() == fehl.strip():
            return _bf.NEU      # unvollständiger Mehr-Regionen-Befund, unberührt: wie bisher neu diktieren
        # F10 ohne CAS: der Befund rechts ging schon per Kopieren/Strg+V hinaus → wie nach EOL (neuer Patient)
        fertig = bool(getattr(self, "_gesendet", False) or getattr(self, "_abgeschlossen", False))
        self._abgeschlossen = False
        # kaiscribe-sammel-2311: Markierung im IB-Lab-Gerüst → sie wird ersetzt, das Gerüst wird kein neuer Befund
        geruest = self._nur_geruest() and not (self._einfuegen_ziel is not None and getattr(self, "_ziel_text", ""))
        return _bf.modus(rechts, geruest=geruest, cursor=self._einfuegen_ziel is not None, abgeschlossen=fertig)

    def _feld_setzen(self, text, vorher=None):
        """Befundfeld auf text setzen; vorher (Standard: jetziger Inhalt) kann Strg+Z zurückholen."""
        alt = self.result_text.get("1.0", "end-1c") if vorher is None else vorher
        self.result_text.delete("1.0", "end")
        self.result_text.insert("1.0", text)
        if alt.strip() and alt != text:
            self._rueck = alt

    def _befund_setzen(self, report, fehler=False):
        """UI-Thread: Ergebnis eines Befund-Laufs (neuer Befund bzw. Gerüst ausgebaut) ins Feld, Stände merken."""
        vorher = getattr(self, "_vor_lauf", None)
        self._feld_setzen(report, vorher if vorher is not None else "")
        if self._normalgeruest_aktuell() is not None:   # Georg 11.12.2026: was noch Normaltext ist, bleibt grau (Check)
            self.after(0, self._grau_markieren)
        if fehler:
            self._fehl_stand = report
            return
        self._fehl_stand = None
        self._stand_ks, self._transkript_ks = report, self.final_transcript
        if getattr(self, "_stand_erst", None) is None or getattr(self, "_stand_erst_geruest", False):
            self._stand_erst, self._stand_erst_geruest = report, False   # Reset: erster Befundvorschlag dieses Falls

    def _ergaenzung_einbauen(self, gen, text):
        if not self._job.aktuell(gen):
            return
        v = getattr(self, "gross_satzanfang_var", None)
        gross = bool(v.get()) if v is not None else True
        vorher = self.result_text.get("1.0", "end-1c")
        neu, cursor = _bf.ergaenzen(vorher, text, gross=gross)
        self._feld_setzen(neu, vorher)
        self._einbau = None
        log(f"[BEFUNDFELD] Ergänzung: {len(text.strip())} Zeichen eingebaut (Titel und Text unverändert).")
        try:
            tb = self.result_text._textbox
            tb.mark_set("insert", f"1.0+{cursor}c")
            tb.see("insert")
        except Exception:
            pass
        if getattr(self, "_kompakt", False):   # kaiscribe-kompakt-n1: danach Normalsätze/Ergebnis anpassen (Schalter im ⋯-Menü)
            self.after(400, self._kp_auto_umbau)

    def _stand_leeren(self):
        """Fallwechsel/EOL/F1 Neu: erster und letzter KaiScribe-Stand und der Schritt zurück gehören zum alten Fall."""
        self._abgeschlossen = False
        self._stand_erst = self._stand_ks = self._transkript_ks = self._fehl_stand = None
        self._stand_erst_geruest = False
        self._rueck = None

    # ── kaiscribe-nummern-zeller-n1 (Georg 30.11.2026, Foto 3.31.0 LWS: nach Löschen „1, 2, 3, 6, 8, 9“): „Wenn wir
    # Punkte ändern, musst du direkt die Punkte darunter auch ändern.“ Nur die Nummern am Zeilenanfang im Abschnitt
    # „## Ergebnis“ (befund_regeln.nummern_edits), Zeichen für Zeichen – Cursor, Markierung, Tags bleiben stehen.
    def _nummern_planen(self, _evt=None):
        try:
            if getattr(self, "_nummern_after", None) is not None:
                self.after_cancel(self._nummern_after)
            self._nummern_after = self.after(NUMMERN_ENTPRELLEN_MS, self._nummern_jetzt)
        except Exception:
            pass

    def _nummern_jetzt(self, sofort=False):
        """Ergebnis lückenlos nummerieren. sofort = letzte Sicherung vor Kopieren/EOL/Brücke. Sonst nicht während
        Aufnahme/Pause/Verarbeitung/Mammo-Maske: eine laufende Ergänzung fügt an gemerkten Stellen ein, Restructure
        verwirft bei „währenddessen geändert“ – dann in 1 s erneut versuchen. → True, wenn etwas geändert wurde."""
        with self._nb_ort():
            return self._nummern_rechnen(sofort)

    def _nummern_rechnen(self, sofort):
        self._nummern_after = None
        if self._nd_wortgleich():            # bestehender Befund aus der Vidierliste: nummeriert nur nachdiktat.py
            return False
        if not sofort and (self._job.zustand in (_js.RECORDING, _js.PAUSED, _js.PROCESSING)
                           or getattr(self, "_maske_lauf", False) or getattr(self, "_erg_offen", 0)):
            try:
                self._nummern_after = self.after(1000, self._nummern_jetzt)
            except Exception:
                pass
            return False
        try:
            text = self.result_text.get("1.0", "end-1c")
            edits = br.nummern_edits(text, getattr(self, "_nummern_stand", None))   # Stand des letzten Laufs: „wieder ≥ 2“
            self._nummern_stand = br.edits_anwenden(text, edits) if edits else text
            if not edits:
                return False
            if text == getattr(self, "_maske_befund_text", None):   # mammo-maske-cursor-rechts-n1: keine Handänderung
                self._maske_befund_text = self._nummern_stand
            if text == getattr(self, "_kp_vorschlag_text", None):   # kaiscribe-kompakt-n1: Nummern sind keine Handänderung
                self._kp_vorschlag_text = self._nummern_stand
            n, tb = len(edits), getattr(self.result_text, "_textbox", None)
            if tb is None:                           # (Attrappe ohne Tk-Text) ganzer Text
                self.result_text.delete("1.0", "end")
                self.result_text.insert("1.0", br.edits_anwenden(text, edits))
                edits = []
            nummern_in_tk(tb, text, edits)
            log(f"[BEFUNDFELD] Ergebnis lückenlos neu nummeriert ({n} Nummer(n) angepasst"
                + (", vor dem Weiterschicken)" if sofort else ")"))
            return True
        except Exception:
            log_exception("[BEFUNDFELD] Ergebnis-Nummern")
            return False

    def _rueckgaengig(self, _evt=None):
        """Strg+Z im Befundfeld: Stand vor dem letzten KaiScribe-Schritt (Diktat, Clear all, Reset, Restructure) zurück;
        noch einmal Strg+Z = wieder vor (nichts geht verloren). Ohne gemerkten Stand: normales Strg+Z."""
        if self._nb_rueckgaengig_taste():   # kaiscribe-nur-befund-exe-n1: Strg+Z = „Rückgängig“ wie gesprochen
            return "break"
        alt = getattr(self, "_rueck", None)
        if alt is not None and self._erg_abschliessbar():
            self._erg_beenden("Strg+Z")   # ergaenzung-ohne-ins-n1: Pause nach eingefügter Ergänzung → Stand davor
        if alt is None or self._job.zustand in (_js.RECORDING, _js.PAUSED, _js.PROCESSING):
            return None
        jetzt = self.result_text.get("1.0", "end-1c")
        self.result_text.delete("1.0", "end")
        self.result_text.insert("1.0", alt)
        self._rueck = jetzt
        if getattr(self, "_nb", None) is not None:
            self._nb.rueck_text = alt         # ganzes-diktat-ordi-n1: zurückgeholter KaiScribe-Stand ist kein eingefügter Satz
        log("[BEFUNDFELD] Strg+Z: vorheriger Stand zurück.")
        self._kurzhinweis("Vorheriger Stand zurück – Strg+Z noch einmal = wieder vor", 6000)
        return "break"

    def _befundfeld_frei(self, was):
        if self._job.zustand in (_js.RECORDING, _js.PAUSED, _js.PROCESSING, _js.LOCKED) or getattr(self, "_maske_lauf", False):
            self._kurzhinweis(f"{was}: erst Aufnahme/Verarbeitung abschließen")
            return False
        return True

    def befund_leeren(self):
        """Knopf „Clear all“: rechtes Feld (und das Diktat dazu) leeren; Fenster und CAS-Fall bleiben offen. Das
        nächste Diktat wird ein neuer Befund. Strg+Z holt den Befund zurück, Reset den ersten Vorschlag."""
        if not self._befundfeld_frei("Clear all"):
            return
        vorher = self.result_text.get("1.0", "end-1c")
        self.result_text.delete("1.0", "end")
        if vorher.strip():
            self._rueck = vorher
        self.transcript_text.delete("1.0", "end")
        self.final_transcript = self.stream_transcript = self.stream_interim = ""
        self._einfuegen_ziel = self._einbau = None
        self._stand_ks = self._transkript_ks = self._fehl_stand = None
        self._ibl_geruest_text = None
        self._kp_vorschlag_text, self._kp_geleert = None, True   # kaiscribe-kompakt-n1: bleibt leer (kein neuer Vorschlag)
        self._sm_sitzung_leeren()
        if getattr(self, "_cas", None) is not None:
            self._cas_hinweise_zeigen([])
            self._ibl_befund_leeren()
            self._ibl_band_zeigen()
        log("[BEFUNDFELD] Clear all: Befundfeld geleert, Fall bleibt offen.")
        self.update_status("READY", "ready")
        self.record_btn.configure(state="normal", text=" Aufnahme Starten (F10) ", fg_color=ACCENT_PURPLE)
        self._kurzhinweis("Befundfeld geleert – nächstes Diktat = neuer Befund · Strg+Z holt ihn zurück", 8000)

    def befund_zuruecksetzen(self):
        """Knopf „Reset“: zurück zum ersten Befundvorschlag dieses Falls (alle späteren Diktate/Änderungen verworfen,
        Strg+Z holt den Stand davor)."""
        if not self._befundfeld_frei("Reset"):
            return
        erst = getattr(self, "_stand_erst", None)
        if not erst:
            self._kurzhinweis("Reset: noch kein Befundvorschlag in diesem Fall")
            return
        vorher = self.result_text.get("1.0", "end-1c")
        if vorher == erst:
            self._kurzhinweis("Reset: es steht schon der erste Befundvorschlag da")
            return
        self._feld_setzen(erst, vorher)
        self._stand_ks, self._fehl_stand = erst, None
        if getattr(self, "_cas", None) is not None:
            self._cas_hinweise_zeigen([])
            self.after(300, self._ibl_markieren)
        log("[BEFUNDFELD] Reset: erster Befundvorschlag des Falls wiederhergestellt.")
        self._kurzhinweis("Erster Befundvorschlag wiederhergestellt – Strg+Z = Stand davor", 8000)

    def befund_umbauen(self):
        """Knopf „Restructure“: den aktuellen Text (mit Peters Ergänzungen/Änderungen) über die Befundkette neu aufbauen
        (pipeline.befund_umbauen). Ergebnis nur zur Kontrolle (nie Strg+V), Strg+Z holt den Stand davor."""
        if not self._befundfeld_frei("Restructure"):
            return
        aktuell = self.result_text.get("1.0", "end-1c")
        if not aktuell.strip():
            self._kurzhinweis("Restructure: das Befundfeld ist leer")
            return
        if not keys_ready():
            self.refresh_key_state()
            return
        if self._job.ereignis("ins") is None:
            return
        gen = self._job.gen
        self._kontroll_gen = gen            # wie SpeechMike-INS: nur anzeigen, EOL schickt weiter
        self._befund_wartet = self._gesendet = False
        stand = getattr(self, "_stand_ks", None) or ""
        if stand:   # eingesetzte IB-Lab-Zeilen gehören zum KaiScribe-Stand, nicht zu Peters Vorrang
            stand = "\n".join([stand] + [z for zs in (getattr(self, "_ibl_zeilen", {}) or {}).values() for z in zs])
        cas, ibl = self._cas_hinweis_fuer_lauf(), self._ibl_fuer_lauf()
        log(f"[BEFUNDFELD] Restructure ({len(aktuell)} Zeichen, {'mit' if stand else 'ohne'} KaiScribe-Stand).")
        self.update_status("PROCESSING", "busy")
        self.status_badge.configure(text="   ●  Restructure läuft – dein Text hat Vorrang …   ")
        self.record_btn.configure(state="disabled", text=" Restructure … ")

        def lauf():
            try:
                erg = _pl.befund_umbauen(aktuell, stand, _pipeline_kontext(cas, ibl, getattr(self, "_cas", None)))
            except Exception as e:
                log_exception("[BEFUNDFELD] Restructure")
                msg = GEMINI_401_TEXT if ("401" in str(e) or "Unauthorized" in str(e)) else f"Restructure fehlgeschlagen:\n{e}"
                if isinstance(e, _la.OhneKi):   # ohne-gemini-n1: kein Gemini – Text bleibt, wie er ist
                    msg = f"Restructure: KI nicht verfügbar ({e.grund}) – dein Text bleibt unverändert, bitte später erneut."
                self.after(0, lambda m=msg: self._ende_fehler(gen, m, "Restructure"))
                return
            self.after(0, lambda: self._umbau_fertig(gen, aktuell, erg, ibl))
        threading.Thread(target=lauf, daemon=True).start()

    def _umbau_fertig(self, gen, aktuell, erg, ibl):
        if not self._job.aktuell(gen):
            return
        if erg.leer:
            self._job.ereignis("kein_text", gen)
            self.update_status("READY", "ready")
            self.record_btn.configure(state="normal", text=" Aufnahme Starten (F10) ", fg_color=ACCENT_PURPLE)
            self._kurzhinweis("Restructure: keine Änderung seit dem letzten KaiScribe-Stand – nichts umzubauen", 8000)
            return
        if self.result_text.get("1.0", "end-1c") != aktuell:   # währenddessen getippt → nichts überschreiben
            self._ende_fehler(gen, None)
            self._kurzhinweis("Restructure verworfen: der Befund wurde währenddessen geändert – bitte erneut", 10000)
            return
        self._feld_setzen(erg.report, aktuell)
        self._stand_ks, self._fehl_stand = erg.report, None
        pruef = list(erg.cas_hinweise or [])
        if getattr(self, "_cas", None) is not None:
            self._cas_hinweise_zeigen(pruef)
            self._ibl_nach_lauf(erg)
            self._lauf_protokollieren(erg, "(Restructure)", ibl)
        log(f"[BEFUNDFELD] Restructure fertig: {len(pruef)} Prüfzeile(n).")
        self._lauf_fertig(gen)
        if pruef:
            self._kurzhinweis("⚠ " + pruef[0] + (f" (+{len(pruef) - 1})" if len(pruef) > 1 else ""), 15000)
        else:
            self._kurzhinweis("Befund neu aufgebaut – deine Änderungen haben Vorrang · Strg+Z = Stand davor", 8000)

    def nur_text_aktiv(self):
        v = getattr(self, "nur_text_var", None)
        return bool(v.get()) if v is not None else False

    def _nur_text_umgeschaltet(self):
        an = self.nur_text_aktiv()
        einstellung_schreiben("nur_text", an)
        log(f"[MODUS] Nur Text {'an' if an else 'aus'}")
        self._nur_text_anzeige()

    NUR_TEXT_AN = "⚠ NUR TEXT AN – kein Befund"

    def _nur_text_anzeige(self):
        """kaiscribe-georg-2011-n1 (Georg 20.11.2026, RH 57: „Nur Text“ blieb seit 07:37 an, alle Folgediktate ohne
        Befund): solange an, steht der Schalter deutlich in Bernstein „⚠ NUR TEXT AN – kein Befund“."""
        sw = getattr(self, "nur_text_switch", None)
        if sw is None:
            return
        try:
            an = self.nur_text_aktiv()
            sw.configure(text=self.NUR_TEXT_AN if an else "Nur Text", text_color=WARN_AMBER if an else TEXT_PRIMARY)
        except Exception:
            pass

    def _ergaenzt_befund(self):
        """Ergänzt die laufende Aufnahme/Verarbeitung einen Befund, der beim Record schon rechts stand?"""
        einbau = getattr(self, "_einbau", None)
        if einbau == NB_EINBAU:
            return bool((getattr(self, "_vor_lauf", "") or "").strip())
        return _bf.ergaenzung_laeuft(einbau, self._erg_ziel_gilt())

    def _stand_merken(self, diktat=None):
        """Diktat + Befund vor dem Löschen merken (Rückgängig-Knopf); nur wenn etwas dasteht. diktat = dieser Text statt
        des linken Felds (dort steht während einer Aufnahme das halbe, verworfene Diktat)."""
        try:
            d = self.transcript_text.get("1.0", "end-1c") if diktat is None else diktat
            b = self.result_text.get("1.0", "end-1c")
        except Exception:
            return
        if (d.strip() or b.strip()) and not self._nur_geruest() and not self._kp_unberuehrt():
            self._letzter_stand = (d, b)
            btn = getattr(self, "rueckgaengig_btn", None)
            if btn is not None:
                btn.configure(state="normal")
            log(f"[UI] Stand gemerkt (Diktat {len(d)} / Befund {len(b)} Zeichen) – Rückgängig möglich")

    def rueckgaengig(self, _evt=None):
        """Letzten Stand (Diktat links, Befund rechts) zurückholen – nur, wenn gerade nichts läuft."""
        st = getattr(self, "_letzter_stand", None)
        if not st or self._job.zustand in (_js.RECORDING, _js.PAUSED, _js.PROCESSING):
            return False
        d, b = st
        self.transcript_text.delete("1.0", "end")
        self.transcript_text.insert("1.0", d)
        self.result_text.delete("1.0", "end")
        self.result_text.insert("1.0", b)
        self.final_transcript = d
        self._befund_wartet, self._gesendet = bool(b.strip()), False
        self._letzter_stand = None
        btn = getattr(self, "rueckgaengig_btn", None)
        if btn is not None:
            btn.configure(state="disabled")
        log("[UI] Rückgängig: letzter Stand wiederhergestellt")
        self._kurzhinweis("Letzter Stand wiederhergestellt", 5000)
        return True

    def _start_verwirft_text(self):
        """Ginge beim Aufnahme-Start nicht übergebener Text verloren? Nur wenn das nächste Diktat einen NEUEN Befund
        beginnt (rechts leer bzw. unberührter Fehlstand, 3.19.16 befundfeld.modus) und links/rechts noch Text steht."""
        try:
            rechts = self.result_text.get("1.0", "end-1c").strip()
        except Exception:
            return False
        fehl = (getattr(self, "_fehl_stand", None) or "").strip()
        if rechts and not self._nur_geruest() and not (fehl and rechts == fehl):
            return False            # Ergänzung: der stehende Befund bleibt Zeichen für Zeichen
        if getattr(self, "_abgeschlossen", False):
            return False            # F10 ohne CAS: schon kopiert + eingefügt (wie nach EOL)
        return self._vorhandener_text()

    def _vorhandener_text(self):
        """Steht links/rechts Text, der noch nicht übergeben ist (kein IB-Lab-Gerüst)?"""
        try:
            d = self.transcript_text.get("1.0", "end-1c").strip()
            b = self.result_text.get("1.0", "end-1c").strip()
        except Exception:
            return False
        return bool((d or b) and not self._nur_geruest() and not getattr(self, "_gesendet", False))

    def befund_aus_text(self, _evt=None, kontrolle=False):
        """v3.6.0 (Peter 07.10.): getippten/eingefügten Text im Diktat-Feld ohne Aufnahme zu einem strukturierten
        Befund machen (Knopf „Befund aus Text“ bzw. Strg+Enter im Diktat-Feld). Gleiche Kette wie nach einer Aufnahme
        (Fehlhör-Liste → Bausteine → Regionen → Bypass/Gemini), immer strukturiert — auch wenn „Nur Text“ an ist."""
        if self._maske_aktiv():                # v3.15.0: mit Mammo-Maske = INS (Befund aus den Feldern)
            return self._maske_ins()
        if self._nb_ohne_fall_gemeldet():     # kaiscribe-startansicht-n1
            return "break"
        text = self.transcript_text.get("1.0", "end-1c").strip()
        if not text:
            if kontrolle:  # v3.8.0 SpeechMike-INS ohne Diktat: Hinweis statt Dialog
                self._kurzhinweis("Kein Diktat – erst Record drücken")
                return "break"
            messagebox.showinfo("Befund aus Text", "Bitte zuerst den Diktattext links eintippen oder einfügen.")
            return "break"
        if not keys_ready():
            self.refresh_key_state()
            return "break"
        rechts = self.result_text.get("1.0", "end-1c")
        # kaiscribe-uebung-geruest-fehlt-n3 (Abnahme KL 12.12.2026): steht rechts noch das unberührte Gerüst, gilt auch
        # beim getippten Text (Diktat-Feld links gefüllt) der Gerüst-Modus wie nach einer Aufnahme – ein Ergebnis, nicht
        # je Abschnitt eines (= Übung nurGeruest(…, diktat='')).
        # IB Lab per Menü aus und nur das IB-Lab-Gerüst steht da → wie 3.12.0 ein neuer Befund ohne IB-Lab-Werte
        geruest = self._feld_ist_geruest() and (self._ibl_an() or self._normalgeruest_aktuell() is not None)
        if kontrolle and rechts.strip() and self._job.vorschau("ins") is not None and not geruest:
            # 3.19.16 (Peter 20.11.2026): SpeechMike-INS ohne neue Aufnahme baut einen stehenden Befund nicht still neu
            # (zweimal INS gedrückt → neuer Titel). Neu nur, wenn das Diktat links seit diesem Befund geändert wurde
            # und rechts nichts von Hand dazukam; sonst Hinweis auf Restructure bzw. F1 Neu.
            ks = getattr(self, "_stand_ks", None)
            if ks is None or rechts.strip() != ks.strip():
                self._kurzhinweis("Rechts steht ein geänderter Befund – Restructure baut ihn neu, F1 = Neu", 8000)
                return "break"
            if text == (getattr(self, "_transkript_ks", None) or "").strip():
                self._kurzhinweis("Befund steht schon rechts – EOL schickt ihn weiter", 6000)
                return "break"
        if self._job.ereignis("ins" if kontrolle else "text") is None:  # Aufnahme oder Verarbeitung läuft
            return "break"
        gen = self._job.gen
        self._vor_lauf = rechts      # 3.19.16: Strg+Z holt den Befund davor zurück
        self._einbau = _bf.GERUEST if geruest else _bf.NEU
        log(f"[BEFUNDFELD] Befund aus Text: Einbau {self._einbau}.")
        # v3.8.0 SpeechMike-INS: Ergebnis nur anzeigen (EOL schickt weiter); bei „Nur Text“ der korrigierte Text
        self._kontroll_gen = gen if kontrolle else None
        self._befund_wartet = self._gesendet = False
        nur_befund = not (kontrolle and self.nur_text_aktiv())
        log(f"[TEXT] Befund aus getipptem Text ({len(text)} Zeichen).")
        self.final_transcript = text
        self._einfuegen_ziel = None
        self.result_text.delete("1.0", "end")
        self.update_status("PROCESSING", "busy")
        self.record_btn.configure(state="disabled", text=" Verarbeite... ")
        threading.Thread(target=lambda: self.process_dictation(gen, nur_befund=nur_befund), daemon=True).start()
        return "break"

    def process_dictation(self, gen, nur_befund=False):
        try:
            # Umbau Schritt 15: die ganze Kette ohne Oberfläche in pipeline.py (dieselbe Funktion wie prod_pipeline)
            ziel = None if nur_befund else getattr(self, "_einfuegen_ziel", None)
            if ziel is not None:  # v3.5.0: Diktat an der Cursor-Stelle in den bestehenden Befund (korrigierter Text)
                # v3.8.0: nur das NEU Diktierte einfügen — beim SpeechMike-Nachdiktat steht links das Gesamtdiktat
                erg = _pl.nur_text_aus_diktat(getattr(self, "_neuer_text", "") or self.final_transcript, _pipeline_kontext())
                if erg.leer:
                    self.after(0, lambda: self._ende_kein_text(gen))
                    return
                if not self._job.aktuell(gen):
                    log("[PROCESS] Lauf abgebrochen — Text verworfen, nichts eingefügt.")
                    return
                n_mark = len(getattr(self, "_ziel_text", "") or "")
                self.after(0, lambda t=erg.report: self._einfuegen_an_ziel(gen, ziel, t))
                self.after(0, lambda: self._lauf_fertig(gen))
                self.after(0, lambda: self._job.aktuell(gen) and self._erg_fertig_hinweis(
                    (f"Markierten Text ersetzt ({n_mark} Zeichen)"
                     + (" – die Markierung war inzwischen verändert, bitte prüfen (Strg+Z = zurück)"
                        if getattr(self, "_ziel_art", "") == "veraendert" else ""))
                    if n_mark else f"{ERGAENZUNG} eingefügt", 6000 if not n_mark else 8000))
                return
            if not nur_befund and getattr(self, "_einbau", None) == _bf.ERGAENZUNG:
                # 3.19.16 (Peter 20.11.2026): rechts steht schon ein Befund, kein Cursor → das neu Diktierte (korrigiert
                # wie bei „Nur Text“) wird ans Ende des passenden Befundteils eingebaut, Titel und Text bleiben
                erg = _pl.nur_text_aus_diktat(getattr(self, "_neuer_text", "") or self.final_transcript, _pipeline_kontext())
                if erg.leer:
                    self.after(0, lambda: self._ende_kein_text(gen))
                    return
                if not self._job.aktuell(gen):
                    log("[PROCESS] Lauf abgebrochen — Text verworfen, nichts eingebaut.")
                    return
                self.after(0, lambda t=erg.report: self._ergaenzung_einbauen(gen, t))
                self.after(0, lambda: self._lauf_fertig(gen))
                self.after(0, lambda: self._job.aktuell(gen) and self._erg_fertig_hinweis(
                    "Ergänzung eingebaut – Titel und Text bleiben · Restructure baut den Befund neu · Strg+Z = zurück", 8000))
                return
            if self.nur_text_aktiv() and not nur_befund:  # v3.4.0: nur korrigierte Spracherkennung (Call 0), kein Befund
                self._ui(gen, lambda: (self.result_text.delete("1.0", "end"),
                                       self.result_text.insert("1.0", "... Text wird korrigiert ...")))
                erg = _pl.nur_text_aus_diktat(self.final_transcript, _pipeline_kontext())
                if erg.leer:
                    self.after(0, lambda: self._ende_kein_text(gen))
                    return
                # kaiscribe-georg-2011-n1 (RH 7: keine Lauf-Datei): auch der Nur-Text-Lauf wird sofort gesichert
                self._lauf_protokollieren(erg, self.final_transcript, None)
                if not self._job.aktuell(gen):
                    log("[PROCESS] Lauf abgebrochen — Text verworfen, nichts eingefügt.")
                    return
                self._ui(gen, lambda r=erg.report: self._befund_setzen(r))
                self.after(0, lambda: self._lauf_fertig(gen))
                return
            stt_roh = self.final_transcript  # v3.18.4: STT-Rohtext dieses Laufs (Nachvollziehbarkeit, nur CAS-Merkdatei)
            cas = self._cas_hinweis_fuer_lauf()  # v3.12.0: CAS-Leistungen als Vorrang-Hinweis (None = wie bisher)
            ibl = self._ibl_fuer_lauf()  # v3.13.0: IB-Lab-Bausteine, nach der KI wörtlich eingesetzt (None = wie bisher)
            ctx_l = _pipeline_kontext(cas, ibl, getattr(self, "_cas", None))
            ctx_l.rho_auto = _ra.score_fuer(self._nb_senf(), cas)   # kaiscribe-rho-immer-automatisch-n1
            erg = _pl.befund_aus_diktat(self.final_transcript, ctx_l, beim_start=lambda: self._ui(gen, lambda: (
                self.result_text.delete("1.0", "end"),
                self.result_text.insert("1.0", "... Befund wird geladen ...")
            )))
            if erg.leer:
                self.after(0, lambda: self._ende_kein_text(gen))
                return
            if erg.ohne_ki:
                # kaiscribe-ohne-gemini-n1: KI zweimal nicht verfügbar → Diktat unformatiert; stand vorher etwas im Feld
                # (Gerüst, Befund), bleibt es oben stehen und das Diktat kommt darunter (nie Löschen ohne Rückfrage)
                vor = (getattr(self, "_vor_lauf", "") or "").rstrip()
                if vor and vor not in ("... Befund wird geladen ...", "... Text wird korrigiert ..."):
                    erg.report = vor + "\n\n" + erg.report
            elif getattr(self, "_einbau", None) == _bf.GERUEST and erg.report and not erg.fehler \
                    and self._normalgeruest_aktuell() is not None:
                # kaiscribe-geruest-unauffaellig-plaza-n1: Normal-Gerüst – IB-Lab-Teile wie bisher erhalten (nur das IB-Lab-
                # Gerüst), nicht diktierte Normalteile nach Regel „nicht diktiert“ bzw. „Rest unauffällig“, Ergebnis (b)
                erg.report, gh = _ng.abschluss(erg.teile_report or erg.report, self._ibl_geruest_fuer_abschluss(),
                                               self.final_transcript, normal_intern=self._normalgeruest_aktuell().intern,
                                               kuerzel=str(getattr(self._cas, "benutzer", "") or "").strip().lower())
                if gh:
                    erg.cas_hinweise = list(erg.cas_hinweise or []) + gh
                    log(f"[BEFUNDFELD] Gerüst-Teile behalten/wiederhergestellt: {len(gh)}")
            elif getattr(self, "_einbau", None) == _bf.GERUEST and erg.report and not erg.fehler:
                # kaiscribe-schulter-ergebnis-n1 (Georg 23.11.2026, Punkte 63/67, RH 120/130): Diktat zu EINER Region
                # ändert nur diesen Teil – die übrigen Gerüst-Teile (LAMA-Sätze, GWS-Teile) bleiben wörtlich
                erg.report, gh = _bf.geruest_erhalten(getattr(self, "_vor_lauf", "") or "", erg.report, self.final_transcript)
                if gh:
                    erg.cas_hinweise = list(erg.cas_hinweise or []) + gh
                    log(f"[BEFUNDFELD] Gerüst-Teile behalten/wiederhergestellt: {len(gh)}")
            report, fehler, ausnahmen = erg.report, erg.fehler, erg.ausnahmen
            if getattr(erg, "team", None):   # „<Region> nicht durchgeführt“ → Team-Tagesliste (nie an Peter/Gruppe)
                self._team_hinweise(erg.team)
            if cas is not None or erg.cas_hinweise:
                self._ui(gen, lambda h=erg.cas_hinweise: self._cas_hinweise_zeigen(h))
            unklar = [h for h in (erg.cas_hinweise or []) if " nicht übernommen – " in h]
            if unklar:   # kaiscribe-nummern-zeller-n1: Satz mit unbekanntem Begriff fehlt → deutlich zeigen (auch ohne CAS)
                self._ui(gen, lambda u=unklar: self._kurzhinweis("⚠ " + u[0], 20000))
            if getattr(self, "_cas", None) is not None:  # v3.13.0: Stand der IB-Lab-Werte gehört zu diesem Befund
                self._ui(gen, lambda e=erg: self._ibl_nach_lauf(e))
                self._ui(gen, lambda e=erg, r=stt_roh, i=ibl: self._nachvollzug_merken(e, r, i))
            self._lauf_protokollieren(erg, stt_roh, ibl)   # v3.18.5 (Nachtrag RH 99): je Lauf auf X:, auch ohne EOL

            if not self._job.aktuell(gen):
                log("[PROCESS] Lauf abgebrochen — Befund verworfen, nichts eingefügt.")
                return
            if report:
                self._ui(gen, lambda r=report, f=bool(fehler or erg.ohne_ki): self._befund_setzen(r, fehler=f))
            if erg.ohne_ki:   # ohne-gemini-n1: nichts automatisch einfügen; rote Prüfzeile steht schon (cas_hinweise)
                self._ui(gen, lambda: self._kurzhinweis("⚠ " + _la.OHNE_KI_ZEILE, 20000))
                self.after(0, lambda: self._ende_fehler(gen, None))
                return
            if fehler:  # Mehr-Regionen-Befund unvollständig: fertige Teile stehen in der Box, NICHT einfügen
                msg = ("Befund für Region " + ", ".join(f"„{f}“" for f in fehler)
                       + " konnte nicht erstellt werden — bitte erneut diktieren.\n\n"
                       "Die übrigen Regionen stehen im Befund-Feld; es wurde nichts eingefügt.")
                if any("401" in str(e) or "Unauthorized" in str(e) for e in ausnahmen):
                    msg += "\n\n" + GEMINI_401_TEXT
                elif ausnahmen:
                    msg += f"\n\nFehler: {ausnahmen[0]}"
                self.after(0, lambda m=msg: self._ende_fehler(gen, m))
                return
            # v2.11.1 (Prüfbericht W4): leeren/unvollständigen Befund NIE ins Zielprogramm einfügen
            if not erg.vollstaendig:
                self.after(0, lambda: self._ende_fehler(gen, None))
                return
            # kaiscribe-lektor-einbau-n1: Befund steht rechts → Lektor im Hintergrund (nur mit Schalter, CAS-Befunder)
            self._ui(gen, lambda d=stt_roh: self._lektor_starten(gen, d))
            self.after(0, lambda: self._lauf_fertig(gen))
        except Exception as e:
            log_exception("Befund-Generierung")
            if "401" in str(e) or "Unauthorized" in str(e):
                msg = GEMINI_401_TEXT
            else:
                msg = f"Fehler bei der Befund-Generierung:\n{e}"
            self.after(0, lambda m=msg: self._ende_fehler(gen, m))

    def _ende_kein_text(self, gen):
        if self._job.ereignis("kein_text", gen) is None:
            return
        self._einfuegen_ziel = self._einbau = None  # v3.18.9: keine Ergänzungs-Anzeige über den Lauf hinaus
        messagebox.showinfo("Info", "Kein Text diktiert.")
        self.update_status("READY", "ready")
        self.record_btn.configure(state="normal", text=" Aufnahme Starten (F10) ", fg_color=ACCENT_PURPLE)
        self.level_indicator.configure(fg_color=READY_GREEN, width=0)

    def _ende_fehler(self, gen, msg, titel="Generierungs-Fehler"):
        """Läuft im UI-Thread: Befund gescheitert → Status Fehler, Knopf wieder frei, ggf. Dialog."""
        if self._job.ereignis("report_failed", gen) is None:
            return
        self._einfuegen_ziel = self._einbau = None  # v3.18.9 (wie _ende_kein_text)
        try:   # 3.19.16: „... Befund wird geladen ...“ nicht stehen lassen – der Text von vorher (z. B. Gerüst) kommt zurück
            vor = getattr(self, "_vor_lauf", None)
            if vor and self.result_text.get("1.0", "end-1c").strip() in ("... Befund wird geladen ...",
                                                                         "... Text wird korrigiert ..."):
                self.result_text.delete("1.0", "end")
                self.result_text.insert("1.0", vor)
        except Exception:
            pass
        if msg:
            messagebox.showerror(titel, msg)
        self.update_status("ERROR", "busy")
        self.record_btn.configure(state="normal", text=" Aufnahme Starten (F10) ", fg_color=ACCENT_PURPLE)
        self.level_indicator.configure(fg_color=READY_GREEN, width=0)

    def copy_formatted_report(self, aus_knopf=False):
        """Befund (Markdown + HTML für Word) in die Zwischenablage. v3.2.3 (Gutachten P1-1): gibt True/False zurück,
        versucht es mehrmals (RIS/Teams halten die Zwischenablage oft kurz fest) und liest gegen (clipboard_win.py)."""
        # kaiscribe-nummern-zeller-n1: kopiert wird nur lückenlos nummeriert (das Feld selbst nur in Ruhe – in der Pause
        # einer Ergänzung fügt das Weiter-Diktieren an gemerkten Stellen ein)
        self._nummern_jetzt()
        with self._nb_ort():
            md_text = br.ergebnis_lueckenlos(self.result_text.get("1.0", "end-1c"), getattr(self, "_nummern_stand", None)).strip()
        md_text = br.stt_woerter_befund(md_text)   # kaiscribe-punkt-satzende-n1: nie „… Punkt“ in die Zwischenablage
        if not md_text:
            return False
        if wav_modus():   # v3.16.0: die Zwischenablage gehört dem Menschen am PC
            self._st_kopiert = md_text   # Abnahme: was in die Ablage ginge
            log("[WAV] Zwischenablage nicht angefasst.")
            return True
        ok = _cb.clipboard_set(md_text, cb=win32clipboard, md_to_html=markdown.markdown, log=log)
        if ok:
            self.update_status("COPIED", "ready")
        else:
            log("[COPY] Zwischenablage nach mehreren Versuchen nicht gesetzt (von anderem Programm belegt?)")
            if aus_knopf:  # Knopf „Befund kopieren“: Fehlschlag sichtbar machen, sonst fügt der Arzt den alten Inhalt ein
                self.update_status("ERROR", "busy")
                messagebox.showerror("Nicht kopiert", ZWISCHENABLAGE_GESPERRT)
        return ok

    def _lauf_fertig(self, gen):
        """v3.8.0: Ende eines Laufs. F10 und „Befund aus Text“: kopieren + einfügen (wie bisher). SpeechMike-INS: nur
        anzeigen — der Befund wartet auf EOL (Peter 11.10.: nie etwas Ungesehenes weiterschicken).
        v3.10.0: Mit offenem CAS-Auftrag nie Strg+V (auch nicht nach F10) — EOL schickt den Befund an die Brücke."""
        if gen == getattr(self, "_kontroll_gen", None) or getattr(self, "_cas", None) is not None:
            self._fertig_zur_kontrolle(gen)
        else:
            self._fertig_kopieren_einfuegen(gen)

    def _fertig_zur_kontrolle(self, gen):
        if self._job.ereignis("report_done", gen) is None:
            return
        self.record_btn.configure(state="normal", text=" Aufnahme Starten (F10) ", fg_color=ACCENT_PURPLE)
        self.level_indicator.configure(fg_color=READY_GREEN, width=0)
        self._befund_wartet, self._gesendet = True, False
        self.update_status("KONTROLLE", "ready")
        log("[SPEECHMIKE] Ergebnis steht rechts zur Kontrolle — nichts eingefügt, EOL schickt es weiter.")

    def _fertig_kopieren_einfuegen(self, gen):
        """Läuft im UI-Thread. Nur einfügen, wenn der Lauf noch aktuell ist UND das Kopieren nachweislich klappte —
        sonst würde Strg+V den vorigen Zwischenablage-Inhalt (= letzten Befund) ins RIS schreiben."""
        if self._job.ereignis("report_done", gen) is None:
            return
        self.record_btn.configure(state="normal", text=" Aufnahme Starten (F10) ", fg_color=ACCENT_PURPLE)
        self.level_indicator.configure(fg_color=READY_GREEN, width=0)
        if self.copy_formatted_report():
            self._abgeschlossen = True   # 3.19.16: kopiert (+ Strg+V) = fertig wie EOL → nächstes Diktat = neuer Befund
            self.after(500, lambda: self._job.aktuell(gen) and self._einfuegen())
        else:
            self.update_status("ERROR", "busy")
            messagebox.showerror("Nicht eingefügt", "Der Befund ist fertig, wurde aber NICHT eingefügt.\n\n"
                                 + ZWISCHENABLAGE_GESPERRT)

    def _einfuegen(self):
        """Strg+V ins Vordergrundfenster — außer RaKScribe selbst hat den Fokus (dann liegt der Befund nur kopiert bereit)."""
        if _fokus_ist_eigenes_fenster():
            log("[PASTE] KaiScribe selbst im Vordergrund — kein Strg+V, Befund liegt in der Zwischenablage.")
            self.status_badge.configure(text="   ●  Befund kopiert — im RIS mit Strg+V einfügen   ", text_color=TEXT_PRIMARY)
            return
        self._strg_v()
        self._gesendet = True  # v3.8.0: dieser Befund ist eingefügt — SpeechMike-EOL schickt ihn nicht noch einmal

    def _strg_v(self):
        """Die EINZIGE Stelle, die Strg+V sendet — Aufrufer haben vorher nachweislich erfolgreich kopiert."""
        if wav_modus():   # v3.16.0: nie Tasten an fremde Fenster
            log("[WAV] Strg+V unterdrückt.")
            return
        keyboard.press_and_release('ctrl+v')
        self._einfuege_zaehler = getattr(self, "_einfuege_zaehler", 0) + 1

    # ── v3.8.0: SpeechMike (Peter 11.10., Nachtrag 1–4) ────────────────────────────────────────────────────────────
    # Record = Aufnahme / Pause / Weiter (Pause repariert das bisher Diktierte nur für die Anzeige), Stop = Pause,
    # INS = Befund rechts erstellen (nichts einfügen), EOL = sichtbaren Befund weiterschicken + alles leeren,
    # F1 = Neu, F2 = Nur Text. F10/F9 bleiben exakt wie bisher (register_hotkey).
    def _speechmike_starten(self):
        """Lese-Thread fürs SpeechMike (ohne Gerät/ohne hidapi: eine Protokollzeile, F10/F9 unberührt)."""
        try:
            ohne_geraet = None
            if gast_selbsttest():   # v3.15.0: kein echtes Gerät öffnen (Tasten kommen nur aus dem Selbsttest)
                import types
                ohne_geraet = types.SimpleNamespace(enumerate=lambda *a, **k: [], device=None)
            self._speechmike = _sm.SpeechMikeLeser(
                on_taste=lambda t, gedrueckt, roh: self.after(0, self.speechmike_taste, t, gedrueckt, roh),
                log=log, on_verbindung=lambda b: self.after(0, self._speechmike_status, b), hid_modul=ohne_geraet)
            self._speechmike.starten()
        except Exception:
            log_exception("[SPEECHMIKE] Start fehlgeschlagen")
            self._speechmike = None

    def _speechmike_umschalten(self):
        """v3.8.2: Menü-Schalter SpeechMike-Steuerung. Aus = Lese-Thread beenden (Lämpchen aus, Gerät geschlossen),
        RaKScribe reagiert auf keine SpeechMike-Taste mehr; F10/F9 bleiben. Die Wahl bleibt gespeichert."""
        an = bool(self.speechmike_var.get())
        einstellung_schreiben("speechmike", an)
        smk = getattr(self, "_speechmike", None)
        if an and smk is None:
            log("[SPEECHMIKE] Steuerung eingeschaltet.")
            self._speechmike_starten()
        elif not an and smk is not None:
            try:
                smk.beenden()
            except Exception:
                log_exception("[SPEECHMIKE] Beenden fehlgeschlagen")
            self._speechmike = None
            log("[SPEECHMIKE] Steuerung ausgeschaltet — Gerät freigegeben.")
            self._speechmike_status(None)

    def _speechmike_status(self, beschreibung):
        self._sm_beschreibung = beschreibung
        self.after(0, self._maske_anzeigen)   # v3.15.4: Hilfezeile der Maske mit den Tasten des erkannten Geräts
        chip = getattr(self, "sm_chip", None)
        if chip is not None:
            kurz = getattr(self, "_kopf_breit", True) is False   # v3.12.0: schmales Fenster → kurzer Hinweis
            chip.configure(text=("  SpeechMike ✓  " if kurz else "  SpeechMike verbunden  ") if beschreibung else "",
                           fg_color="#1A2640" if beschreibung else "transparent")
        self._led_aktualisieren()

    def _kopf_anpassen(self, event=None):
        """v3.12.0 (Peter 13.10.: „Bereit“ und „SpeechMike verbunden“ beide lesbar): in einem schmalen Fenster werden
        Mikrofon-Auswahl und SpeechMike-Hinweis kürzer, damit der Status in der Mitte Platz behält."""
        try:
            breit = (event.width if event is not None else self.winfo_width()) >= KOPF_BREIT_AB
        except Exception:
            return
        if breit == getattr(self, "_kopf_breit", None):
            return
        self._kopf_breit = breit
        try:
            self.device_dropdown.configure(width=250 if breit else 130)
        except Exception:
            pass
        if getattr(self, "_sm_beschreibung", None):
            self._speechmike_status(self._sm_beschreibung)

    def speechmike_taste(self, taste, gedrueckt, roh=""):
        """SpeechMike-Taste (aus dem Lese-Thread per after(0)). Belegung speechmike.BELEGUNG — Loslassen und unbelegte
        Tasten (Play, Spulen, INSTR, F3, F4, Command) stehen nur im Protokoll ([SPEECHMIKE]-Zeile mit Rohdaten)."""
        if self._maske_taste(taste, gedrueckt, roh):   # v3.15.0: Mammo-Maske (Spulen, F3/Play, F4/Command — nur mit Maske)
            return
        ereignis = _sm.BELEGUNG.get(taste) if gedrueckt else None
        if ereignis is None:
            return
        {"record": self.sm_record, "stop": self.sm_stop, "ins": self.sm_ins, "eol": self.befund_fertig,
         "reset": self.reset_dictation, "nur_text": self.nur_text_umschalten}[ereignis]()

    def sm_record(self):
        """Record = Aufnahme starten / pausieren / weiter. Ein neuer Start hängt an das Diktat-Feld an (Nachdiktat:
        INS erstellt den Befund dann aus dem Gesamtdiktat) — außer der Befund wurde schon eingefügt."""
        aktion = self._job.vorschau("record")
        if aktion is None:
            if self._job.zustand == _js.PROCESSING:
                self._kurzhinweis("Befund wird erstellt – bitte kurz warten")
            elif self._job.zustand == _js.LOCKED:
                self.refresh_key_state()
            return
        if aktion == "pause":
            self._pausieren("record")
        elif aktion == "weiter":
            self._fortsetzen()
        else:
            bisher = self.transcript_text.get("1.0", "end-1c").strip()
            # v3.15.0: mit Mammo-Maske hält die Maske das Diktat (je Feld) — kein Nachdiktat über das Diktat-Feld
            self._aufnahme_umschalten("record", "start", basis="" if (self._gesendet or self._maske_aktiv()) else bisher)

    def sm_stop(self):
        """Stop-Taste bzw. Schieber auf STOP = Pause (nur während der Aufnahme)."""
        if self._job.vorschau("stop") == "pause":
            self._pausieren("stop")

    def sm_ins(self):
        """INS = „ins rechte Fenster“: Aufnahme beenden bzw. aus dem Diktat-Feld → Befund (bei „Nur Text“: korrigierter
        Text) erscheint rechts zur Kontrolle, editierbar. Es wird NICHTS eingefügt. Steht der Cursor beim Start im
        Befund, wird wie bei F10 (v3.5.0) an der Cursor-Stelle eingefügt."""
        aktion = self._job.vorschau("ins")
        if aktion is None:
            if self._job.zustand == _js.PROCESSING:
                self._kurzhinweis("Befund wird schon erstellt")
            elif self._job.zustand == _js.LOCKED:
                self.refresh_key_state()
            return
        if aktion == "stop":
            self._aufnahme_umschalten("ins", "stop", kontrolle=True)
        elif self._nb_aktiv():                 # kaiscribe-nur-befund-exe-n1: INS entfällt (Befund steht schon rechts)
            log("[NURBEFUND] INS in Ruhe – ohne Funktion (Befund steht schon rechts)")
            self._kurzhinweis("Nur Befund: INS nicht nötig – der Befund steht schon rechts · EOL = fertig", 6000)
        elif self._maske_aktiv():              # v3.15.0: Befund aus den Feldern der Mammo-Maske
            self._maske_ins()
        else:
            self.befund_aus_text(kontrolle=True)

    def befund_fertig(self):
        """SpeechMike-EOL = „alles fertig“ (Peter 11.10., Nachtrag 3): den SICHTBAREN, ggf. von Hand geänderten Befund
        (bzw. Nur-Text-Inhalt) weiterschicken und danach alles leeren — bereit für den nächsten Patienten. Nur mit
        fertigem Befund und ohne laufende Aufnahme/Verarbeitung; nie etwas Ungesehenes, kein Doppeldruck.
        ZENTRALE STELLE für den nächsten Schritt: hier kommt später „Formatierung → Vidierliste“ hinein (heute: kopieren
        + Strg+V ins SpeechMagic-/RIS-Fenster, das vor RaKScribe vorne war).
        v3.10.0: Mit offenem CAS-Auftrag geht der Befund als Datei an die RaKScribe-Brücke (kein Strg+V)."""
        if self._nb_eol_abfangen():     # kaiscribe-nur-befund-exe-n1: EOL vormerken, bis alles eingearbeitet ist
            return None
        if getattr(self, "_cas", None) is not None:
            return self._cas_senden()
        if not self.result_text.get("1.0", "end-1c").strip() and self._nb_ohne_fall_gemeldet():   # kaiscribe-startansicht-n1
            return
        if wav_modus():   # v3.16.0: unbeaufsichtigt nie in ein fremdes Fenster einfügen
            log("[WAV] EOL ohne CAS-Auftrag – nichts weitergeschickt.")
            self._kurzhinweis("WAV-Modus: EOL nur mit CAS-Auftrag")
            return
        if not self._eol_vorbereiten():   # ergaenzung-ohne-ins-n1: offene Ergänzung erst einfügen
            return
        if not self._kp_pruef_schutz():   # kaiscribe-kompakt-n1
            return
        text = self.result_text.get("1.0", "end-1c").strip()
        if self._gesendet:  # F10 hat genau diesen Befund schon eingefügt → nicht doppelt
            self._job.ereignis("eol")
            self._felder_leeren()
            self._kurzhinweis("Befund war schon eingefügt – Felder geleert, bereit")
            return
        if not self.copy_formatted_report():
            self.update_status("ERROR", "busy")
            messagebox.showerror("Nicht weitergeschickt", "Der Befund wurde NICHT weitergeschickt.\n\n"
                                 + ZWISCHENABLAGE_GESPERRT)
            return
        fz = getattr(self, "_fensterziel", None)
        hwnd, titel, aktivieren = fz.ziel() if fz is not None else (None, "kein Fensterziel", False)
        log(f"[SPEECHMIKE] EOL: Befund ({len(text)} Zeichen) weiterschicken → "
            + (f"Fenster „{titel}“" if hwnd else f"nur kopiert ({titel})"))
        self._job.ereignis("eol")
        self._felder_leeren()
        if hwnd:
            self.after(150, lambda: self._eol_einfuegen(hwnd, titel, aktivieren))
        else:
            self._kurzhinweis("Befund kopiert – im RIS mit Strg+V einfügen", 8000)

    def _eol_einfuegen(self, hwnd, titel, aktivieren):
        """Strg+V nur, wenn das Zielfenster nachweislich vorne ist — sonst bleibt es beim Kopieren (+ Hinweis)."""
        fz = self._fensterziel
        if (aktivieren and not fz.aktivieren_und_pruefen(hwnd)) or not fz.ist_vorne(hwnd):
            log(f"[SPEECHMIKE] Zielfenster „{titel}“ nicht sicher vorne — nur kopiert.")
            self._kurzhinweis("Befund kopiert – im RIS mit Strg+V einfügen", 8000)
            return
        self._strg_v()
        self.update_status("COPIED", "ready")
        self._kurzhinweis(f"Befund eingefügt in „{titel[:40]}“ – bereit", 6000)

    def nur_text_umschalten(self):
        """F2 = „Nur Text“ an/aus. Ein schon erstellter Befund bleibt unverändert — der Wechsel wirkt beim nächsten INS
        (Peter 11.10., Nachtrag 4: nichts still über Änderungen hinweg neu erzeugen)."""
        v = getattr(self, "nur_text_var", None)
        if v is None:
            return
        v.set(not bool(v.get()))
        self._nur_text_umgeschaltet()
        self._kurzhinweis("Nur Text: an" if v.get() else "Nur Text: aus (strukturierter Befund)")

    def _pausieren(self, ereignis):
        """Pause: das Mikrofon nimmt nichts mehr auf, das Diktat bleibt. Das bisher Diktierte (Abschnitt seit Start/
        Weiter) wird sofort repariert — chirp_3 + Fehlhör-Liste, NUR für die Anzeige; der Endtext kommt beim Beenden wie
        bisher aus der ganzen Aufnahme (Messung 11.10., docs/benchmarks/pause_segmente_2026-10-11.txt)."""
        if self._job.ereignis(ereignis) != "pause":
            return
        if getattr(self, "_maske_lauf", False):     # v3.15.0: Pause schließt den Abschnitt des aktiven Felds
            return self._maske_pausieren()
        gen, a = self._job.gen, self._aufnahme
        k, start, ende = a.pausieren() if a is not None else (len(self._abschnitte), 0, 0)
        while len(self._abschnitte) <= k:
            self._abschnitte.append(None)
        log(f"[SPEECHMIKE] Pause nach Abschnitt {k + 1} ({(ende - start) / self.samplerate:.1f} s).")
        self.update_status("PAUSED", "recording")
        self.level_indicator.configure(width=0)
        if getattr(self, "_nb_lauf", False):   # kaiscribe-nur-befund-exe-n1: Pause = Abschnitt einarbeiten
            self._erg_abschnitt(gen, a, ende)
            self._nb_kopf_aktualisieren()
            return
        if _bf.pause_fuegt_ein(getattr(self, "_einfuegen_ziel", None) is not None):
            # ergaenzung-ohne-ins-n1 (Peter 26.11.2026): Cursor/Markierung rechts → der Abschnitt wird jetzt erkannt
            # und wörtlich an der Stelle eingefügt (kein INS nötig, links wird nichts angehängt, keine Reparatur links)
            self._erg_abschnitt(gen, a, ende)
            self._repariert_anzeigen()
            return
        self._diktat_anzeigen()
        if not getattr(self, "_live_an", True):
            # live-anzeige-aus-kp-n1 (Peter 24.11.: „das verwirrt eh nur“): keine Reparatur je Pause (kein chirp_3-Aufruf),
            # links bleibt nur das bisherige Diktat; der Text kommt nach Stopp/INS aus der ganzen Aufnahme
            self._repariert_anzeigen()
            return
        if a is not None and ende - start >= _seg.MIN_SAMPLES:
            self._repariert_anzeigen(laeuft=True)
            threading.Thread(target=self._abschnitt_reparieren, args=(gen, a, k, start, ende), daemon=True).start()

    def _abschnitt_reparieren(self, gen, a, k, start, ende):
        """Hintergrund-Thread: Abschnitt k mit chirp_3 (gleiche Engine und Phrasen wie der Endtext) + Fehlhör-Liste."""
        text = None
        try:
            pcm = a.samples()
            token = _get_stt_access_token()
            roh = _anzeige_worker(pcm[start:ende], self.samplerate, 'eu', token) if (pcm is not None and token) else None
            text = apply_misheard(roh.strip()) if roh and roh.strip() else None
        except Exception:
            log_exception("[SPEECHMIKE] Reparatur des Abschnitts fehlgeschlagen — Live-Text bleibt stehen")
        self._ui(gen, lambda: self._abschnitt_fertig(gen, k, text))

    def _abschnitt_fertig(self, gen, k, text):
        if self._job.ereignis("segment_fertig", gen) is None:
            return  # Endtext steht schon oder alter Lauf
        if text:
            self._abschnitte[k] = text
            log(f"[SPEECHMIKE] Abschnitt {k + 1} repariert ({len(text)} Zeichen).")
        self._diktat_anzeigen()
        self._repariert_anzeigen()

    def _fortsetzen(self):
        if self._job.ereignis("record") != "weiter":
            return
        if self._aufnahme is not None:
            self._aufnahme.fortsetzen()
        if getattr(self, "_maske_lauf", False):     # v3.15.0: weiter im (ggf. in der Pause gewechselten) aktiven Feld
            self._maske_abschnitt_oeffnen()
        elif getattr(self, "_nb_lauf", False):      # kaiscribe-nur-befund-exe-n1: in der Pause neu markiert → überdiktieren
            if self._nb is not None and not self._nb.marke:
                self._nb_marke_festhalten()
                self._nb_cursor_festhalten(weiter=True, ohne=bool(self._nb.marke))
        else:
            # v3.15.4 (Peter 15.10.: „warum kann ich nicht mehr rechts … in den Befund reindiktieren?“ — Ordi-Protokoll:
            # Record → Pause → in den Befund geklickt → Record = „weiter“, die Stelle wurde nie gelesen): in der Pause in
            # den Befund geklickt bzw. markiert → das Diktat dieser Aufnahme kommt an diese Stelle (wie seit 3.5.0)
            # kaiscribe-sammel-2311 (Peter 23.11., RH 156/165): eine festgehaltene Markierung bleibt, solange in der
            # Pause weder neu markiert noch ohne Auswahl in den Befund geklickt wurde (PLAY, Fokuswechsel, verlorene
            # „sel“ zählen nicht) – das Diktat ersetzt sie
            alt, alt_text = self._einfuegen_ziel, getattr(self, "_ziel_text", "") or ""
            try:
                m_neu = self._markierung()
            except Exception:
                m_neu = None
            klick = getattr(self, "_klick_n", 0) != getattr(self, "_klick_n_ziel", 0)
            abschnittsweise = bool(getattr(self, "_erg_bis", 0) or getattr(self, "_erg_offen", 0))
            if abschnittsweise and m_neu is not None and any(
                    j["ziel"] and j["ziel"]["text"] and (j["ziel"]["von"], j["ziel"]["bis"]) == tuple(m_neu)
                    for j in getattr(self, "_erg_jobs", [])):
                m_neu = None   # die Markierung wird gerade ersetzt – das ist keine neue Markierung
            if abschnittsweise and m_neu is None and not klick:
                # ergaenzung-ohne-ins-n1: kein neuer Klick, keine neue Markierung → hinter dem Eingefügten weiter
                log("[EINFÜGEN] Weiter diktieren: hängt hinter der eben eingefügten Ergänzung an.")
            elif alt is not None and alt_text and m_neu is None and not klick:
                log(f"[EINFÜGEN] Weiter diktieren: Markierung ({len(alt_text)} Zeichen) bleibt und wird ersetzt.")
            else:
                self._klick_gilt = klick and bool(alt_text)   # Klick im Befund zählt auch ohne Fokus danach
                try:
                    z = self._einfuege_ziel_ermitteln()
                finally:
                    self._klick_gilt = False
                if z is None:
                    self._ziel_text = alt_text          # nichts Neues → bisheriges Ziel gilt weiter
                elif z == alt and self._ziel_text == alt_text:
                    if alt_text:
                        log(f"[EINFÜGEN] Weiter diktieren: Markierung ({len(alt_text)} Zeichen) bleibt und wird ersetzt.")
                else:
                    self._einfuegen_ziel = z
                    self._erg_quelle = "marken"   # ergaenzung-ohne-ins-n1: nächster Abschnitt an die neue Stelle
                    if self._ziel_text:
                        log(f"[EINFÜGEN] In der Pause neu markiert – Diktat ersetzt Stelle {z} "
                            f"({len(self._ziel_text)} Zeichen).")
                    else:
                        log(f"[EINFÜGEN] In der Pause in den Befund geklickt – Diktat wird an Stelle {z} eingefügt.")
        log("[SPEECHMIKE] Weiter diktieren (gleiche Aufnahme).")
        self.update_status("RECORDING", "recording")
        self._repariert_anzeigen()
        self._maske_anzeigen()

    def _diktat_anzeigen(self):
        if getattr(self, "_einfuegen_ziel", None) is not None and not getattr(self, "_maske_lauf", False):
            text = self._basis   # ergaenzung-ohne-ins-n1: Ergänzung rechts → links bleibt das bisherige Diktat
        else:
            text = _seg.anzeige(self._basis, self._abschnitte, self._live)
        self.transcript_text.delete("1.0", "end")
        self.transcript_text.insert("1.0", text)

    def _repariert_anzeigen(self, laeuft=False):
        lbl = getattr(self, "repariert_label", None)
        if lbl is None:
            return
        zustand = self._job.zustand
        if getattr(self, "_einfuegen_ziel", None) is not None and zustand in (_js.RECORDING, _js.PAUSED) \
                and not getattr(self, "_maske_lauf", False):   # ergaenzung-ohne-ins-n1
            lbl.configure(text="● Ergänzung – Pause fügt rechts an der Stelle ein" if zustand == _js.RECORDING
                          else ("● Ergänzung wird rechts eingefügt …" if getattr(self, "_erg_offen", 0)
                                else "● Pause – Ergänzung steht rechts im Befund"),
                          text_color=RECORDING_RED if zustand == _js.RECORDING else WARN_AMBER)
        elif getattr(self, "_stt_fehler", False) and zustand not in (_js.RECORDING, _js.PAUSED):
            fehler = self._stt_fehler if isinstance(self._stt_fehler, str) else STT_FEHLER_TEXT   # tagesdeckel-n1
            lbl.configure(text="⚠ " + fehler, text_color=RECORDING_RED)   # live-anzeige-aus-kp-n1: nie still leer
        elif not getattr(self, "_live_an", True) and zustand == _js.RECORDING:
            lbl.configure(text="● Aufnahme läuft", text_color=RECORDING_RED)
        elif not getattr(self, "_live_an", True) and zustand == _js.PAUSED:
            lbl.configure(text="● Aufnahme pausiert – Text kommt nach Stopp/INS", text_color=WARN_AMBER)
        elif laeuft:
            lbl.configure(text="Repariere bisheriges Diktat …", text_color=TEXT_MUTED)
        elif any(getattr(self, "_abschnitte", []) or []) and zustand in (_js.RECORDING, _js.PAUSED):
            lbl.configure(text="✓ bis zur Pause repariert", text_color=READY_GREEN)
        else:
            lbl.configure(text="")

    def _sm_sitzung_leeren(self):
        self._basis, self._abschnitte, self._live = "", [], {}
        self._kontroll_gen, self._befund_wartet, self._gesendet = None, False, False
        self._repariert_anzeigen()

    def _felder_leeren(self):
        """Nach EOL: alles leeren — bereit für den nächsten Patienten."""
        self._lektor_abbrechen("Felder leeren")
        self.final_transcript = self.stream_transcript = self.stream_interim = ""
        self._einfuegen_ziel = self._einbau = None
        self._erg_zuruecksetzen()
        self._stand_leeren()       # 3.19.16: Fall fertig → Reset-/Restructure-Stand und Strg+Z verworfen
        self._sm_sitzung_leeren()
        self.transcript_text.delete("1.0", "end")
        self.result_text.delete("1.0", "end")
        self.update_status("READY", "ready")
        self.record_btn.configure(state="normal", text=" Aufnahme Starten (F10) ", fg_color=ACCENT_PURPLE)
        self.level_indicator.configure(width=0)

    def _kurzhinweis(self, text, ms=4000):
        """Kurzer Hinweis in der Statuszeile (SpeechMike), danach wieder der normale Status."""
        self._hinweis_nr = getattr(self, "_hinweis_nr", 0) + 1
        nr, raw = self._hinweis_nr, self._status_raw
        self._letzter_hinweis = text
        log(f"[HINWEIS] {text}")
        if getattr(self, "_kompakt", False):     # kaiscribe-kompakt-n1: Hinweis einzeilig in der Fußleiste
            self._kp_meldung(text, "warn" if str(text).startswith("⚠") else "info", max(int(ms), 4000))
        self.status_badge.configure(text=f"   ●  {text}   ")
        self.after(ms, lambda: self._hinweis_nr == nr and self._status_raw == raw and self.update_status(raw, "ready"))

    def _led_aktualisieren(self):
        smk = getattr(self, "_speechmike", None)
        if smk is not None:
            smk.led(_sm.led_fuer(self._job.zustand, getattr(self, "_befund_wartet", False)))

    def _fenster_merken(self):
        try:
            self._fensterziel.merken()
        except Exception:
            pass
        self.after(500, self._fenster_merken)

    def _schliessen(self):
        """Fenster schließen: SpeechMike-LED aus, Lese-Thread beenden. v3.10.0: offener CAS-Auftrag → „abgebrochen“
        (die Brücke startet dann das normale Diktatprogramm)."""
        if self._ergaenzung_offen_fragen("Fenster schließen"):   # ergaenzung-ohne-ins-n1: nie still verlieren
            return
        try:
            if getattr(self, "_cas", None) is not None:
                self._cas_kanal.antworten(self._cas, "abgebrochen", grund="fenster_zu")
        except Exception:
            log_exception("[CAS] Abbruch beim Schließen nicht gemeldet")
        self._nb_lauf_beim_schliessen()
        try:
            if getattr(self, "_speechmike", None) is not None:
                self._speechmike.beenden()
        except Exception:
            pass
        try:
            if getattr(self, "_sm_thread", None) is not None:
                self._sm_thread.stop()
        except Exception:
            pass
        self.destroy()

    # ── senf-ibl-speechmagic-paste-n1 (Peter 21.11.2026): Senf + auffällige IB-Lab-Sätze ins SpeechMagic-Diktatfenster ──
    # Eigener Hintergrund-Thread (sm_einfuegen.Thread), nur Kürzel aus SM_SENF/SM_IBL und nur mit zentraler Freigabe-Datei.
    # Die Oberfläche bekommt nur die Sicherheitsnetz-Warnung (Warteschlange, im Tk-Takt abgeholt) – nie blockierend.
    # kaiscribe-sm-waechter-bleibt-n1 (Peter 23.11. 09:25): in der EXE wacht ein eigener unsichtbarer Prozess
    # (KaiScribe.exe --sm-waechter, sm_waechter_main) – das Fenster startet ihn nur, falls keiner läuft (beim Start und
    # jede Minute), und „Fenster zu“ beendet ihn nie. Im Thread dieses Fensters nur noch im Selbsttest / aus dem Quelltext.
    def _sm_start(self):
        import collections
        self._sm_warnungen = collections.deque()          # append/popleft sind threadsicher
        self._sm_thread = None
        self._sm_prozess = None
        try:
            api = _sme.win32_oder_none()
            if api is None:
                if sys.platform == "win32":
                    log("[SM] Win32 nicht verfügbar – Wächter aus")
                return                                   # kein Windows (Tests am Mac/Linux) → aus
            exe = _bs.exe_pfad()
            self._sm_api = api
            if exe and not os.environ.get("RAKSCRIBE_SELFTEST"):
                self._sm_prozess = exe
                self._sm_prozess_sichern()
                return
            if not _sme.waechter_sperre():              # nie zwei Wächter je Sitzung (z. B. Gast-Selbsttest im Ordi)
                log("[SM] Wächter läuft schon in dieser Windows-Sitzung – hier aus")
                return
            lokal = os.path.join(_cas.ordner_standard(), "speechmagic")
            merker = _sme.Merker(lokal, _sme.MERKER_X_STANDARD)
            w = _sme.Waechter(api, CFG, merker, log=log, warnen=lambda nr, text: self._sm_warnungen.append((nr, text)),
                              ausloeser=os.path.join(_cas.ordner_standard(), _sme.UEBERNEHMEN_DATEI),
                              fehler_protokoll=_sm_fehler_protokoll(_lz.kennung()),
                              sm_text=_sme.birads_haken(lokal, log=log),   # birads-vorbelegen-sm-n1
                              srd=_sme.SrdLeser(log=log).pruefen())   # sm-diktatnummer-unklar-n5: .srd beim Schließen
            self._sm_thread = _sme.Thread(w, log=log).start()
            _sme.Herzschlag(self._sm_thread, neustart=None, log=log).start()   # sm-waechter-haenger-n1: nur Log
            self._sm_waechter = w
            taste = str(getattr(CFG, "sm_uebernehmen_taste", _sme.UEBERNEHMEN_TASTE_STANDARD) or "").strip().lower()
            if taste and taste not in ("aus", "-", "0", "nein") and not gast_selbsttest():
                try:   # Nachtrag Peter 21.11. 21:13: „Übernehmen“ = nur die [SENF]-Marken im offenen Diktat entfernen
                    keyboard.add_hotkey(taste, w.uebernehmen_anfordern, suppress=True)
                    log(f"[SM] Taste „Übernehmen“: {taste}")
                except Exception:
                    log_exception("[SM] Taste Übernehmen")
            log(f"[SM] Wächter gestartet (Senf {', '.join(CFG.sm_senf) or 'aus'}; IB Lab {', '.join(CFG.sm_ibl) or 'aus'})")
        except Exception:
            log_exception("[SM] Start")
        self.after(1000, self._sm_ui_takt)

    def _sm_prozess_sichern(self):
        """Wächter-Prozess da? Sonst starten. Jede Minute wieder (stirbt er, ist er spätestens dann zurück)."""
        try:
            laeuft = _sme.waechter_laeuft() if _sme.waechter_noetig(CFG) else None
            if laeuft:
                # sm-waechter-haenger-n1: ein Wächter der älteren EXE, der sich nach dem Tausch nicht umgestellt hat, hängt
                # (live 03.12.: Takt stand seit 09:19) → beenden und als Nachfolger neu starten (wartet auf den Mutex)
                if _sme.alte_waechter_beenden(self._sm_prozess, getattr(self, "_sm_api", None), log=log):
                    ok = _sme.waechter_starten(self._sm_prozess, nachfolger=True)
                    log(f"[SM] Wächter-Prozess {'gestartet' if ok else 'NICHT gestartet'} (Ersatz für den hängenden; "
                        f"vom Fenster, {_lz.kennung()})")
            elif laeuft is False:
                ok = _sme.waechter_starten(self._sm_prozess)
                log(f"[SM] Wächter-Prozess {'gestartet' if ok else 'NICHT gestartet'} ({_sme.WAECHTER_ARG}; vom Fenster, "
                    f"{_lz.kennung()})")
        except Exception:
            log_exception("[SM] Wächter-Prozess prüfen")
        self.after(_sme.PRUEF_S * 1000, self._sm_prozess_sichern)

    def _sm_ui_takt(self):
        try:
            while self._sm_warnungen:
                nr, text = self._sm_warnungen.popleft()
                self._sm_warnung_zeigen(nr, text)
        except Exception:
            pass
        self.after(1000, self._sm_ui_takt)

    def _sm_warnung_zeigen(self, nr, text):
        """Deutliche, nicht-modale Warnung (bleibt stehen, bis sie weggeklickt wird) + Statuszeile."""
        try:
            self._kurzhinweis(f"Vorschlags-Rahmen noch im Diktat {nr} – vor dem Vidieren löschen", 15000)
            top = tk.Toplevel(self)
            top.title("KaiScribe – Vorschlags-Rahmen noch im Diktat")
            top.attributes("-topmost", True)
            top.configure(bg="#7A1010")
            tk.Label(top, text=text, bg="#7A1010", fg="white", font=(UI_FONT, 13, "bold"), justify="left",
                     wraplength=520, padx=18, pady=14).pack()
            tk.Button(top, text="Verstanden", command=top.destroy, padx=14).pack(pady=(0, 12))
            self._sm_warnung_fenster = top
        except Exception:
            log_exception("[SM] Warnung")

    # ── v3.10.0: CAS-Auftrag der RaKScribe-Brücke (Peter 12.10.: „Digitales Diktat“ ohne SpeechMagic) ────────────────
    # Die Brücke legt cas_auftrag.json ab (cas_auftrag.py). RaKScribe nimmt ihn an, zeigt das Band und holt sich den
    # Fokus; Diktat wie gewohnt (Record/INS/EOL bzw. F10, F11/F12); EOL schreibt den sichtbaren Befund + Aufnahme als
    # Datei und meldet „fertig“. Ein Diktat für Patient A landet nie still bei Patient B (cas_auftrag.entscheidung).
    def _cas_takt(self):
        try:
            self._cas_einmal()
        except Exception:
            log_exception("[CAS] Auftragsprüfung")
        self.after(500, self._cas_takt)

    def _cas_einmal(self):
        k = getattr(self, "_cas_kanal", None)
        if k is None:
            return
        if self._cas is not None:
            grund = k.zurueckgezogen(self._cas)
            if grund:
                nr = self._cas.nr
                self._cas_beenden()
                self._kurzhinweis(f"CAS-Auftrag {nr} beendet ({grund}) – der Text bleibt stehen", 10000)
            else:
                if self._cas.leistungen is None:
                    self._cas_leistungen_holen()
                if self._cas is not None and self._cas.kontext is None:
                    self._cas_kontext_holen()        # v3.14.0: Zuweiser, Info, Vorbefund (nur Anzeige)
                self._ibl_holen()  # v3.13.0: Bausteine kommen beim Start oder später, neue Fassungen ersetzen alte
        neu = k.abholen()
        if neu is not None:
            self._cas_neu(neu)
        bitte = _bs.nach_vorne_abholen(k.ordner)  # v3.11.0: RaKScribe wurde ein zweites Mal gestartet
        if bitte is not None:
            self._zweiter_start(bitte)

    def _cas_leistungen_holen(self):
        """v3.12.0 (Brücke 1.1.0): CAS-Leistungen kommen Sekunden nach dem Auftrag — im CAS-Takt abholen, Band ergänzen.
        Ohne Datei (ältere Brücke, Abfrage gescheitert) bleibt alles wie bisher."""
        liste = self._cas_kanal.leistungen_lesen(self._cas)
        if liste is None:
            return
        if getattr(self._cas, "bestand", None) is not None and not getattr(self, "_nb_fall_an", False):
            liste = self._cas.bestand["vorher"]       # alte Ansicht/Kompakt: Weg wie bisher (nachdiktat nur in Nur Befund)
            self._cas.nachbefund, self._cas.bestand = getattr(liste, "nachbefund", None), None
        self._cas.leistungen = liste
        log(f"[CAS] Leistungen {self._cas.nr}: " + (", ".join(
            f"{l.get('kurz')}({'-' if l.get('ohne_vorlage') else (l.get('vorlage') or '?')})" for l in liste) or "keine"))
        st = getattr(self._cas, "nachbefund", None)    # kaiscribe-nachbefund-n1: schon befundete Leistungen (CAS)
        if st is not None and st.aktiv and self._cas.ibl is not None:
            self._cas.ibl = _cas.ibl_aufbereiten(self._cas.ibl, st)   # IB Lab kam vor den Leistungen
        if st is not None and st.hinweise():
            self._cas_hinweise_zeigen(st.hinweise())  # Gerüst (falls eins kommt) zeigt sie wieder mit
            if st.alle_befundet:
                self._kurzhinweis(_nachb.HINWEIS_ALLE + " – kein Gerüst („Befund kopieren“ bleibt)", 10000)
        self._cas_band_zeigen()
        self._ibl_geruest_pruefen()             # v3.14.0: mit den Leistungen bekommt das Gerüst die richtigen Titel
        self._maske_pruefen()                   # v3.15.0: Mammographie-Leistung → Mammo-Maske
        if getattr(self, "_nb", None) is None and getattr(self._cas, "bestand", None) is not None:
            # kaiscribe-nachdiktat-vidierliste-n1: Leistung ohne Vorlage – der bestehende Befund wird trotzdem gezeigt
            self._nb_geruest(self._cas, _types.SimpleNamespace(intern="", ibl=None, text="", hinweise=[]))
        if getattr(self, "_nb", None) is None and liste and not (st is not None and st.alle_befundet) \
                and not self._cas_hat_inhalt():      # abbrechen-pause-n1: steht schon Text da, nie still leeren → alte Ansicht
            # kaiscribe-ordi-gleichstand-n1: keine Vorlage (24/30, DEXA …) → wie in der Übung leeres Feld, das Diktat steht als Text da
            self._nb_geruest(self._cas, _types.SimpleNamespace(intern="", ibl=None, text="", hinweise=[]), leer=True)
        if getattr(self, "_nb", None) is None:  # kaiscribe-nur-befund-exe-n1: kein Gerüst (Mammo/DEXA/…) → alte Ansicht
            self._nb_ohne_geruest()
        self._plaza_mitlauf("offen")            # kaiscribe-geruest-n2: Plaza-Mitlauf (nur Protokoll, Hintergrund)

    def _plaza_mitlauf(self, ereignis, diktat=None):
        """kaiscribe-geruest-n2 (Phase 2, Georg 11.12.2026): CAS vs. Plaza vs. Diktat nur protokollieren – Thread, nie
        warten, keine Wirkung im Befund. Schalter config.ini PLAZA_MITLAUF (aus = nichts)."""
        try:
            a = getattr(self, "_cas", None)
            ordner = str(getattr(CFG, "plaza_mitlauf", "") or "")
            if a is None or not ordner or a.testbefund or getattr(self, "_cas_test", False):
                return
            _plaza.im_hintergrund(ordner, ereignis, a.nr, list(a.leistungen or []), diktat, log=log,
                                  rechner=os.environ.get("COMPUTERNAME", ""), kuerzel=str(a.benutzer or ""))
        except Exception:
            log_exception("[PLAZA] Mitlauf nicht gestartet")

    def _cas_hinweis_fuer_lauf(self):
        """Vorrang-Hinweis für pipeline.befund_aus_diktat: nur mit offenem Auftrag UND Leistungen, sonst None."""
        a = getattr(self, "_cas", None)
        if a is None or not a.leistungen:
            return None
        h = _cv.CasHinweis(a.leistungen, RADIOLOGY_TEMPLATES)
        # kaiscribe-dexa-doppelt-rh60-n1: nur DEXA im Auftrag → keine Vorlagenwahl nach CAS (bool False), aber die
        # Rho-Regel muss die DEXA kennen (pipeline._rho_dexa)
        return h if (h or h.dexa) else None

    # ── kaiscribe-lektor-einbau-n1 (Peter 26.11.2026 „Go: a“, Schalter AUS bis die Kosten belegt sind) ─────────────────
    # Sobald der Befund rechts steht: EIN Lektor-Aufruf im Hintergrund (lektor.py). Korrekturen nur über den Wächter und
    # nur dort, wo der Arzt inzwischen nichts geändert hat; Prüfzeilen als rote Prüfzeile (Hinweiszeile, nie im Befund).
    # EOL vor der Antwort oder Ausfall → Befund unverändert, kein zweiter Versuch, kein anderes Modell.
    def _lektor_starten(self, gen, diktat):
        self._lektor_abbrechen("neuer Befund")
        a = getattr(self, "_cas", None)
        if a is None or LEKTOR_SCHALTER is None or not self._job.aktuell(gen):
            return
        kz = (getattr(a, "benutzer", "") or "").strip().lower()
        if not LEKTOR_SCHALTER.an_fuer(kz):
            return
        basis = self.result_text.get("1.0", "end-1c")
        if not basis.strip():
            return
        titel = [z.strip("# ").strip() for z in basis.splitlines() if z.startswith("## ")]
        if _lk.normal_oder_baustein(basis, diktat, LEKTOR_POOL,
                                    lambda d, t: _nb.is_pure_normal_finding(d, list(t) + list(titel))):
            log("[LEKTOR] reiner Normal-/Bausteinbefund – kein Lektor")
            if NUTZUNG is not None:
                NUTZUNG.lektor({"lektor": "normal"})
            return
        deckel = LEKTOR_SCHALTER.deckel_usd()
        monat = time.strftime("%Y-%m")
        bisher = _nutz.lektor_monat_usd(NUTZUNG.ordner, monat) if NUTZUNG is not None and NUTZUNG.ordner else 0.0
        if bisher >= deckel:
            log(f"[LEKTOR] Monatsdeckel erreicht ({bisher:.2f} von {deckel:.2f} $) – kein Lektor bis Monatsende")
            if NUTZUNG is not None:
                NUTZUNG.lektor({"lektor": "deckel"})
            return
        log(f"[LEKTOR] gestartet für {kz} ({LEKTOR_SCHALTER.modell()}, {len(basis)} Zeichen, Monat bisher {bisher:.2f} von {deckel:.2f} $)")
        self._lektor_eol_ok = False
        self._lektor = _lk.Lauf(basis, diktat, _lektor_sender(), namen=list(getattr(KI_GEN, "namen", []) or []),
                                kosten_fn=_la.kosten_usd, log=log, modell=LEKTOR_SCHALTER.modell(),
                                melden=(lambda info: NUTZUNG.ki(info)) if NUTZUNG is not None else None,
                                fertig_fn=lambda lauf: self.after(0, lambda: self._lektor_fertig(lauf)))

    def _lektor_abbrechen(self, wodurch):
        lauf = getattr(self, "_lektor", None)
        self._lektor = None
        if lauf is not None:
            lauf.abbrechen(wodurch)

    def _lektor_ruhig(self):
        """Einarbeiten nur, wenn gerade nichts aufgenommen/verarbeitet/eingefügt wird."""
        return self._job.zustand in (_js.READY, _js.ERROR) and not getattr(self, "_erg_offen", 0) \
            and getattr(self, "_einfuegen_ziel", None) is None and not getattr(self, "_maske_lauf", False)

    def _lektor_fertig(self, lauf, versuch=0):
        """UI-Thread: Antwort einarbeiten (nur der eigene, nicht abgebrochene Lauf)."""
        if lauf is not getattr(self, "_lektor", None) or lauf.abgebrochen:
            return
        if not self._lektor_ruhig():
            if versuch < 600:            # bis zu 10 min auf Ruhe warten; EOL/neuer Befund bricht vorher ab
                self.after(1000, lambda: self._lektor_fertig(lauf, versuch + 1))
            return
        jetzt = self.result_text.get("1.0", "end-1c")
        plan, zeilen, z = _lk.zusammenfuehren(lauf.basis, jetzt, lauf.ergebnis, LEKTOR_REGISTER, LEKTOR_POOL)
        if plan and (_lk.W._nfc(jetzt) != jetzt or any(ord(c) > 0xFFFF for c in jetzt)):
            plan = []                    # Zeichen-Positionen wären im Textfeld nicht sicher – nur Prüfzeilen
        try:
            for pos, n, neu in plan:     # absteigend: frühere Positionen bleiben gültig
                self.result_text.delete(f"1.0+{pos}c", f"1.0+{pos + n}c")
                self.result_text.insert(f"1.0+{pos}c", neu)
        except Exception:
            log_exception("[LEKTOR] Einarbeiten")
            self.result_text.delete("1.0", "end")
            self.result_text.insert("1.0", jetzt)
            plan = []
        if plan:
            self._rueck = jetzt          # Strg+Z holt den Stand vor dem Lektor zurück
            self._lektor_zeit = time.monotonic()
            if jetzt == lauf.basis and getattr(self, "_stand_ks", None) == lauf.basis:
                self._stand_ks = self.result_text.get("1.0", "end-1c")   # Restructure: Lektor-Fassung = KaiScribe-Stand
            if jetzt == getattr(self, "_maske_befund_text", None):       # mammo-maske-cursor-rechts-n1: wie oben
                self._maske_befund_text = self.result_text.get("1.0", "end-1c")
        if zeilen:
            self._cas_hinweise_zeigen(list(getattr(self, "_cas_hinweise", []) or []) + zeilen)
        if NUTZUNG is not None:
            NUTZUNG.lektor({"lektor": "uebernommen", "n": z["uebernommen"] if plan else 0, "pruefzeilen": len(zeilen)})
        log(f"[LEKTOR] fertig nach {time.monotonic() - lauf.start:.1f} s: Korrekturen {z['korrekturen']} (übernommen "
            f"{z['uebernommen'] if plan else 0}, Wächter {z['waechter']}, Arzt-Stelle {z['arzt']}), Prüfzeilen "
            f"{len(zeilen)} (verworfen Arzt-Stelle {z['pruef_arzt']})")
        if plan or zeilen:
            self._kurzhinweis(f"Lektor: {z['uebernommen'] if plan else 0} Korrektur(en) übernommen"
                              + (f" · {len(zeilen)} Prüfzeile(n)" if zeilen else "")
                              + (" – Strg+Z = zurück" if plan else ""), 8000)
        self._lektor = None

    def _lektor_eol(self):
        """EOL: hat der Lektor eben (< 3 s) korrigiert, erst ein zweites EOL (nie Ungesehenes senden). Läuft er noch →
        abbrechen, Befund bleibt, wie er ist."""
        if time.monotonic() - getattr(self, "_lektor_zeit", -1e9) < _lk.EOL_SPERRE_S \
                and not getattr(self, "_lektor_eol_ok", False):
            self._lektor_eol_ok = True
            log("[LEKTOR] EOL kurz nach dem Einarbeiten – zweites EOL nötig")
            self._kurzhinweis("Lektor hat eben korrigiert – bitte prüfen, dann EOL noch einmal", 6000)
            return False
        self._lektor_eol_ok = False
        self._lektor_abbrechen("EOL")
        return True

    def _cas_hinweise_zeigen(self, hinweise):
        lbl = getattr(self, "cas_hinweis_label", None)
        self._cas_hinweise = list(hinweise or [])
        if getattr(self, "_kompakt", False):     # kaiscribe-kompakt-n1: Warnungen einzeilig in der Fußleiste
            self._kp_warnung_setzen("cas", self._cas_hinweise)
        if lbl is not None:
            s = getattr(self, "_nb", None)   # ordi-gleichstand-n1: was unter dem Befund ungekürzt steht, nicht doppelt ins Band
            unten = (getattr(s.stand, "hinweise", None) or []) if s is not None and s.ganz and getattr(self, "_nb_ansicht", False) \
                and not getattr(self, "_kompakt", False) else []
            oben = [h for h in self._cas_hinweise if h not in unten]
            text = "⚠  " + "  ·  ".join(oben) if oben else ""
            lbl.configure(text=text if len(text) <= 150 else text[:149] + "…",
                          # kaiscribe-mehrfach-seitenlos-n1: Prüfzeilen („… – bitte prüfen“, Region nicht im CAS-Auftrag)
                          # rot, sonstige Hinweise („laut CAS, nicht diktiert“) amber
                          text_color=RECORDING_RED if any("bitte prüfen" in h or "nicht in den CAS-Leistungen" in h
                                                          for h in oben) else WARN_AMBER)
        if self._cas_hinweise:  # Prüfzeilen mit Diktat-Wortlaut („…“) nur als Zahl ins Protokoll (Umbau Schritt 23)
            log("[CAS] Hinweis: " + " | ".join("Prüfzeile Satz-Zuordnung" if h.startswith(("„", "Diktiert, steht")) else
                                               "Prüfzeile unbekannter Begriff (Satz nicht übernommen)"
                                               if " nicht übernommen – " in h else h for h in self._cas_hinweise))

    # ── v3.13.0: IB-Lab-Vorbefund-Bausteine (Peter 13.10.: „… gleich eventuell vorhandene Bausteine von IBL holt“) ─────────
    # Die Brücke 1.2.0 legt cas_ibl_<id>.json neben den Auftrag (beim Start oder später, neue Fassung = neue Datei).
    # Band-Zeile „IB Lab: FROG rechts ✓“; beim INS setzt pipeline.ibl_anwenden die Messwerte NACH der KI wörtlich ein.
    # Kommen Werte erst nach dem Befund: Knopf „＋ IB Lab einfügen“ (nie still in einen schon geprüften Befund).
    def _ibl_an(self):
        v = getattr(self, "ibl_var", None)
        return True if v is None else bool(v.get())

    def _ibl_bausteine(self):
        a = getattr(self, "_cas", None)
        return _ibl.aus_liste(a.ibl) if (a is not None and a.ibl) else []

    def _ibl_holen(self):
        """CAS-Takt: hat die Brücke eine neue Fassung der Bausteine geschrieben? → übernehmen, Band kurz hervorheben."""
        a = getattr(self, "_cas", None)
        if a is None:
            return
        liste = self._cas_kanal.ibl_lesen(a)
        if liste is None:
            return
        try:   # kaiscribe-frog-einsetzen-n1 (RH 127): FROG-/HIPPO-Text einer zu alten Brücke aus der Ablage nachholen
            liste, geholt = _ibl.text_nachladen(liste, getattr(CFG, "ibl_ablage", ""))
            if geholt:
                log(f"[IBL] Text aus der Ablage nachgeladen (Brücke ohne Text): {', '.join(geholt)}")
        except Exception:
            log_exception("[IBL] Text aus der Ablage")
        try:   # ibl-altfall-format-n1 (Georg 04.12.2026): Abholer-Fassung je Baustein → Altfall vor Regeländerung erkennen
            liste, gelesen = _ibl.programm_nachladen(liste, getattr(CFG, "ibl_ablage", ""))
            if gelesen:
                log(f"[IBL] Abholer-Fassung aus der Ablage: {', '.join(gelesen)}")
        except Exception:
            log_exception("[IBL] Abholer-Fassung aus der Ablage")
        alt = {b.schluessel: b.version for b in self._ibl_bausteine()}
        a.ibl = liste
        neu = self._ibl_bausteine()
        log(f"[IBL] Bausteine {a.nr}: " + (", ".join(f"{b.name} v{b.version} (Ziffer {b.ziffer})" for b in neu) or "keine"))
        if any(b.altfall for b in neu):
            log("[IBL] Altfall vor Regeländerung – nicht übernommen: "
                + ", ".join(f"{b.name} v{b.version} ({b.altfall})" for b in neu if b.altfall))
        self._ibl_band_zeigen(hervorheben=any(alt.get(b.schluessel) != b.version for b in neu))
        if not self._ibl_geruest_pruefen():          # v3.14.0: vor dem Diktat das Gerüst …
            self._ibl_auto_nachtragen()              # … sonst Nachzügler sichtbar in den fertigen Befund

    def _ibl_geruest_fuer_abschluss(self):
        """IB-Lab-Gerüst des Auftrags (wie früher vor dem Diktat) – nur dessen Teile bleiben im Gerüst-Modus wörtlich."""
        a = getattr(self, "_cas", None)
        if a is None or not a.ibl or not self._ibl_an():
            return ""
        try:
            e = _ibl.geruest(self._ibl_bausteine(), list(a.leistungen or []), RADIOLOGY_TEMPLATES)
            return _ibl.anmerkung_absetzen(e.report) if e is not None else ""
        except Exception:
            log_exception("[GERÜST] IB-Lab-Gerüst für den Abschluss")
            return ""

    def _team_hinweise(self, zeilen):
        """Team-Tagesliste (X:\\KaiScribe\\Daten\\team\\team_<Tag>.jsonl): z. B. „Leistung bitte stornieren“. Im
        Hintergrund, Fehler nur als Zeile im Log."""
        a = getattr(self, "_cas", None)
        nr, kz = (a.nr, a.benutzer) if a is not None else ("", "")
        ordner = _umzug.x_pfad(getattr(CFG, "team_ordner", _ng.TEAM_ORDNER_STANDARD))

        def schreiben():
            try:
                pfad = _ng.team_schreiben(ordner, nr, list(zeilen), os.environ.get("COMPUTERNAME", ""), kz)
                log(f"[TEAM] {len(zeilen)} Hinweis(e) für die Tagesliste" + (" geschrieben" if pfad else " – Ordner fehlt"))
            except Exception as e:
                log(f"[TEAM] nicht geschrieben ({type(e).__name__})")
        threading.Thread(target=schreiben, daemon=True).start()

    def _ibl_fuer_lauf(self):
        """Für pipeline.befund_aus_diktat: nur mit offenem Auftrag, Bausteinen mit Inhalt und Menü-Schalter an."""
        a = getattr(self, "_cas", None)
        if a is None or not a.ibl or not self._ibl_an():
            return None
        k = _ibl.IblKontext(self._ibl_bausteine(), cas_leistungen=list(a.leistungen or []))
        return k if k else None

    def _nachvollzug_merken(self, erg, stt_roh, ibl):
        """v3.18.4 (Peter 12.11.2026, RH 38): womit dieser Befund entstand — geht bei EOL in „fertig“ an die Brücke
        (Merkdatei <Nr>.rakscribe.json auf X:), nie ins Protokoll."""
        try:
            module = [b.label for b in ibl.bausteine if b.befundteil or b.ergebnis or _ibl.frog_ohne_diagnose(b)] if ibl else []
            zeilen = len(erg.ibl.zeilen) if getattr(erg, "ibl", None) is not None else 0
            self._cas_nachvollzug = _cas.nachvollzug(
                stt_roh, erg.raw, _modell_name(), br.prompt_version(INITIAL_PROMPT_CONTENT), PROMPT_QUELLE,
                _vorlagen_stand(), erg.vorlagen, module, zeilen, app_version())
        except Exception:
            log_exception("[CAS] Nachvollzug")
            self._cas_nachvollzug = None

    def _eol_abschnitt_merken(self, text):
        """Kanban #824: erkannter Abschnitt einer Ergänzung (Text der Spracherkennung vor dem Einsetzen) für die
        EOL-Lauf-Datei; gehört zum offenen Auftrag, der Rest früherer Aufträge fällt weg."""
        a = getattr(self, "_cas", None)
        if a is None or not (text or "").strip():
            return
        aid = getattr(a, "auftrag_id", a.nr)
        alt = [x for x in getattr(self, "_eol_abschnitte", []) if x[0] == aid]
        self._eol_abschnitte = (alt + [(aid, time.strftime("%H:%M:%S"), str(text)[:4000])])[-200:]

    def _eol_protokollieren(self, a, text):
        """Kanban #824 (RH 22, 16.12.2026: Kompakt-EOL ohne Lauf-Datei, Ursache nicht nachvollziehbar): bei jeder EOL an CAS
        der abgeschickte Text + die Abschnitte der Ergänzungen als <Nr>_<Zeit>.json in den Unterordner „eol“ des Lauf-
        Ordners (30 Tage). Eigener Ordner: Lernschleife und „heute schon diktiert“ lesen nur die Vorschläge daneben."""
        try:
            daten = _cas.lauf_daten(getattr(self, "_cas_nachvollzug", None) or _cas.nachvollzug("", kaiscribe=app_version()),
                                    text, nr=a.nr, benutzer=a.benutzer, rechner=os.environ.get("COMPUTERNAME", ""))
            daten.update(art="eol", kompakt=bool(getattr(self, "_kompakt", False)),
                         abschnitte=[{"zeit": z, "text": t} for i, z, t in getattr(self, "_eol_abschnitte", [])
                                     if i == getattr(a, "auftrag_id", a.nr)])
            self._eol_abschnitte = []
            ordner = _cas.eol_ordner(getattr(CFG, "lauf_ordner", _cas.LAUF_ORDNER_STANDARD))
        except Exception:
            log_exception("[LAUF] EOL-Protokoll vorbereiten")
            return

        def schreiben():
            try:
                pfad = _cas.lauf_schreiben(_umzug.x_pfad(ordner), daten) if ordner else None
                if pfad:
                    log(f"[LAUF] EOL protokolliert: {os.path.basename(pfad)} ({len(daten['abschnitte'])} Abschnitte)")
            except Exception as e:
                log(f"[LAUF] EOL nicht geschrieben ({type(e).__name__})")
        threading.Thread(target=schreiben, daemon=True).start()

    def _lauf_protokollieren(self, erg, stt_roh, ibl, maske=None, warten=0.0):
        """v3.18.5 (Peter 12.11.2026, Nachtrag RH 99: Fenster ohne EOL zu → Vorschlag nicht nachvollziehbar): STT-Text,
        Ergebnisvorschlag, Modell und Prompt-Stand dieses Laufs als <Nr>_<Zeit>.json in den Lauf-Ordner (X:, 30 Tage) —
        im Hintergrund (Netzlaufwerk), Fehler nur als Zeile im Log, nie der Inhalt. v3.19.1 (kaiscribe-mammo-lauf-n1):
        auch nach dem Masken-Befund (INS), dann mit „maske“ = Art (screening/…), sonst gleiches Format."""
        try:
            a = getattr(self, "_cas", None)
            module = [b.label for b in ibl.bausteine if b.befundteil or b.ergebnis or _ibl.frog_ohne_diagnose(b)] if ibl else []
            zeilen = len(erg.ibl.zeilen) if getattr(erg, "ibl", None) is not None else 0
            nv = _cas.nachvollzug(stt_roh, erg.raw, _modell_name(), br.prompt_version(INITIAL_PROMPT_CONTENT),
                                  PROMPT_QUELLE, _vorlagen_stand(), erg.vorlagen, module, zeilen, app_version())
            daten = _cas.lauf_daten(nv, erg.report, nr=a.nr if a is not None else "",
                                    benutzer=a.benutzer if a is not None else "",
                                    rechner=os.environ.get("COMPUTERNAME", ""))
            if maske:
                daten["maske"] = str(maske)
            if _stt.LETZTE_ART:          # transcribe1-umstellung-n1: welche Endtext-Erkennung (chirp/transcribe1/rueckfall)
                daten["stt_art"] = str(_stt.LETZTE_ART)
            ordner = getattr(CFG, "lauf_ordner", _cas.LAUF_ORDNER_STANDARD)
        except Exception:
            log_exception("[LAUF] Protokoll vorbereiten")
            return

        def schreiben():
            try:
                pfad = _cas.lauf_schreiben(_umzug.x_pfad(ordner), daten)   # X:\\KaiScribe vor X:\\RaKScribe
                if pfad:
                    log(f"[LAUF] protokolliert: {os.path.basename(pfad)}")
            except Exception as e:
                log(f"[LAUF] nicht geschrieben ({type(e).__name__})")
        t = threading.Thread(target=schreiben, daemon=True)
        t.start()
        if warten:          # rh59-herkunft: beim Fenster-Schließen kurz warten, sonst endet der Daemon-Thread mit dem Prozess
            t.join(warten)

    def _ibl_nach_lauf(self, erg):
        """UI-Thread nach jedem Befund mit offenem Auftrag: Stand der eingesetzten Werte merken (ohne Bausteine bzw.
        Übernahme aus: nichts im Befund), Hinweise zeigen (nur Anzeige), Band/Knopf nachziehen."""
        e = getattr(erg, "ibl", None)
        a = getattr(self, "_cas", None)
        self._ibl_lauf_auftrag = a.auftrag_id if a is not None else None   # dieser Befund gehört zu diesem Auftrag
        self._ibl_im_befund = dict(e.behandelt) if e is not None else {}
        self._ibl_zeilen = {k: list(v) for k, v in e.eingesetzt.items()} if e is not None else {}
        hinweise = list(e.hinweise) if e is not None else []
        if self._ibl_an():
            hinweise += _ibl.anzeige_hinweise(self._ibl_bausteine())
        self._ibl_hinweise_zeigen(hinweise)
        self._ibl_geruest_text = None            # v3.14.0: jetzt steht der Befund aus dem Diktat da
        self._ibl_band_zeigen()
        self.after(300, self._ibl_markieren)     # v3.14.0: auffällige IB-Lab-Werte im Befund hervorheben
        # läuft noch im Zustand „Verarbeitung“: Knopf erst danach prüfen (Fassung, die während der KI kam)
        self.after(800, lambda: (self._ibl_band_zeigen(), self._ibl_auto_nachtragen()))

    # ── v3.14.0 (Peter 14.10.: „bereits a priori relevante IBL-Zusatzinfos … in den structured report einbauen, wenn ich
    # auf Diktieren klicke“): Gerüst vor dem ersten Wort, auffällige Werte markiert, Nachzügler bis EOL sichtbar eingefügt.
    def _nur_geruest(self):
        """Steht im Befund-Feld genau das unberührte IB-Lab-Gerüst (und kein Diktat)?"""
        try:
            return self._feld_ist_geruest() and not self.transcript_text.get("1.0", "end-1c").strip()
        except Exception:
            return False

    def _feld_ist_geruest(self):
        """Steht im Befund-Feld genau das unberührte Gerüst (Diktat-Feld links egal, z. B. getippter Text vor INS)?"""
        g = getattr(self, "_ibl_geruest_text", None)
        if not g:
            return False
        try:
            return self.result_text.get("1.0", "end-1c").strip() == g.strip()
        except Exception:
            return False

    def _ibl_geruest_pruefen(self):
        """Gerüst (neu) ins Befund-Feld, wenn ein Auftrag mit IB-Lab-Bausteinen offen ist, noch nicht diktiert wird und
        im Feld nichts anderes steht. → True, wenn das Feld das Gerüst zeigt (bzw. jetzt zeigt).
        kaiscribe-kompakt-n1: in der Kompaktansicht statt des Gerüsts der ganze Vorschlag (Senf + Normalgerüst + IB Lab)."""
        if getattr(self, "_kompakt", False):
            return self._kp_vorschlag_pruefen("IB Lab/Leistungen")
        if self._normalgeruest_pruefen():            # Georg 11.12.2026: alle Untersuchungen mit Normaltext vorab
            return True
        a = getattr(self, "_cas", None)
        if a is None or not self._ibl_an() or not a.ibl:
            return False
        if self._job.zustand not in (_js.READY, _js.ERROR):
            return False
        frei = not self.result_text.get("1.0", "end-1c").strip() and not self.transcript_text.get("1.0", "end-1c").strip()
        if not (frei or self._nur_geruest()):
            return False
        e = _ibl.geruest(self._ibl_bausteine(), list(a.leistungen or []), RADIOLOGY_TEMPLATES)
        if e is None:
            return False
        e.report = _ibl.anmerkung_absetzen(e.report)   # kaiscribe-georg-2011-n1 (Punkt 9): „Anmerkung: …“-Block
        if self._nur_geruest() and e.report.strip() == (self._ibl_geruest_text or "").strip():
            return True
        neu = not frei
        gesichert = self._markierung_sichern()      # kaiscribe-sammel-2311: Markierung überlebt das Aktualisieren
        self.result_text.delete("1.0", "end")
        self.result_text.insert("1.0", e.report)
        self._markierung_wiederherstellen(gesichert)
        self._ibl_geruest_text = e.report
        self._stand_ks, self._transkript_ks = e.report, ""     # 3.19.16: KaiScribe-Stand (Restructure-Diff)
        if getattr(self, "_stand_erst", None) is None or getattr(self, "_stand_erst_geruest", False):
            self._stand_erst, self._stand_erst_geruest = e.report, True   # Reset vor dem ersten Befund = Gerüst
        self._ibl_lauf_auftrag = a.auftrag_id
        self._ibl_im_befund = dict(e.behandelt)
        self._ibl_zeilen = {k: list(v) for k, v in e.eingesetzt.items()}
        self._befund_wartet, self._gesendet = True, False
        n = self._ibl_markieren()
        self._ibl_geruest_n = getattr(self, "_ibl_geruest_n", 0) + 1
        log(f"[IBL] Gerüst {a.nr}: {len(e.zeilen)} Zeile(n), {n} auffällig markiert" + (" (aktualisiert)" if neu else ""))
        self._ibl_hinweise_zeigen(_ibl.anzeige_hinweise(self._ibl_bausteine()))
        self._ibl_band_zeigen(hervorheben=neu)
        self._kurzhinweis("IB-Lab-Werte stehen schon im Befund (auffällige markiert) – diktieren wie gewohnt"
                          if not neu else "IB-Lab-Werte aktualisiert – im Befund markiert", 6000)
        return True

    # ── kaiscribe-geruest-unauffaellig-plaza-n1 (Georg 11.12.2026): „alle regionen rechts bereits mit Normalbefund beim
    # öffnen … durch diktieren links live geändert – dann hat man sowas wie einen check“. Logik: normalgeruest.py.
    def _normalgeruest_an(self):
        a = getattr(self, "_cas", None)
        liste = getattr(CFG, "geruest_aus", []) or []
        kz = str(getattr(a, "benutzer", "") or "").strip().lower() if a is not None else ""
        return a is not None and "*" not in liste and kz not in liste

    def _normalgeruest_aktuell(self):
        """Gerüst des offenen Auftrags (normalgeruest.Geruest) oder None."""
        ng = getattr(self, "_normal_geruest", None)
        a = getattr(self, "_cas", None)
        if ng is None or a is None or ng[0] != getattr(a, "auftrag_id", None):
            return None
        return ng[1]

    def _normalgeruest_pruefen(self):
        """Normal-Gerüst (neu) ins Befund-Feld: offener CAS-Auftrag mit Untersuchungen (keine Mammo), Feld leer bzw. noch
        das unberührte Gerüst, keine Aufnahme. IB Lab, Vorbefund-Datum usw. wie nach einem Diktat (kompakt.vorschlag ohne
        Senf), kein Modell. → True, wenn das Feld das Gerüst zeigt."""
        a = getattr(self, "_cas", None)
        if a is None or not a.leistungen or not self._normalgeruest_an():
            return False
        if self._job.zustand not in (_js.READY, _js.ERROR) or getattr(self, "_maske", None) is not None:
            return False
        frei = not self.result_text.get("1.0", "end-1c").strip() and not self.transcript_text.get("1.0", "end-1c").strip()
        if not (frei or self._nur_geruest()):
            return False
        cas = self._cas_hinweis_fuer_lauf()
        # kaiscribe-besprochenes-bauen-n2 (§14, Georg 17.12.2026): Mammo/Mamma-Sono bekommt ein Gerüst NUR in der
        # Nur-Befund-Ansicht und nur für Kürzel im Schalter mammo_geruest (rg an, kp aus) – sonst alte Ansicht/Maske
        mammo = bool(getattr(self, "_nb_fall_an", False)) and _ng.mammo_an(getattr(a, "benutzer", ""))
        if cas is None or not _ng.aktiv(cas, RADIOLOGY_TEMPLATES, mammo=mammo):
            return False
        ibl = self._ibl_fuer_lauf()
        try:
            ctx = _pipeline_kontext(cas, ibl, a)
            ctx.log = log
            g = _ng.geruest(list(a.leistungen or []), RADIOLOGY_TEMPLATES, ctx, self._ibl_bausteine() if ibl else None,
                            mammo=mammo)
        except Exception:
            log_exception("[GERÜST] Normal-Gerüst nicht gebaut")
            return False
        if g is None:
            return False
        self._normal_geruest = (a.auftrag_id, g)
        if self._nur_geruest() and g.text.strip() == (self._ibl_geruest_text or "").strip():
            # kaiscribe-rh58-mammo-vb-fehlt-n1 (RH58 18.12.2026 11:09: derselbe Fall neu geöffnet, „ersetzt“): das Gerüst
            # steht unverändert da, die Nur-Befund-Sitzung gehört aber zum neuen Auftrag – ohne sie ging die alte Ansicht
            # samt Mammo-Maske auf („Warum kommt das Kastl auf der linken Seite auf einmal.“)
            if getattr(self, "_nb", None) is None and getattr(self, "_nb_fall_an", False):
                self._nb_geruest(a, g)
            return True
        # kaiscribe-nervensono-n1: Nervensono öffnet leer – läuft die Nur-Befund-Sitzung dieses Falls schon, nicht neu starten
        if not g.text.strip() and getattr(self, "_nb", None) is not None \
                and str(getattr(self._nb, "nr", "")) == str(getattr(a, "nr", "")):
            return True
        neu = not frei
        gesichert = self._markierung_sichern()
        self.result_text.delete("1.0", "end")
        self.result_text.insert("1.0", g.text)
        self._markierung_wiederherstellen(gesichert)
        self._ibl_geruest_text = g.text
        self._live_letzter, self._live_rechts_aus = g.text, False
        self._stand_ks, self._transkript_ks = g.text, ""
        if getattr(self, "_stand_erst", None) is None or getattr(self, "_stand_erst_geruest", False):
            self._stand_erst, self._stand_erst_geruest = g.text, True
        self._ibl_lauf_auftrag = a.auftrag_id
        e = g.ibl
        if ibl is not None:          # Statistik wie beim IB-Lab-Gerüst (Gerüst mit IB-Lab-Werten gezeigt)
            self._ibl_geruest_n = getattr(self, "_ibl_geruest_n", 0) + 1
        self._ibl_im_befund = dict(e.behandelt) if e is not None else {}
        self._ibl_zeilen = {k: list(v) for k, v in e.eingesetzt.items()} if e is not None else {}
        self._befund_wartet, self._gesendet = True, False
        self._ibl_markieren()
        self.after(0, self._grau_markieren)
        self._cas_hinweise_zeigen(g.hinweise)
        self._geruest_n = getattr(self, "_geruest_n", 0) + 1
        log(f"[GERÜST] {a.nr}: {len(g.titel)} Untersuchung(en), {len(g.text.splitlines())} Zeilen, "
            f"{len(g.hinweise)} Hinweis(e)" + (" (aktualisiert)" if neu else ""))
        if self._nb_geruest(a, g):       # kaiscribe-nur-befund-exe-n1: rg → Nur-Befund-Ansicht wie die Übung
            return True
        self._kurzhinweis("Befund steht schon da (grau = Normaltext) – diktieren Sie nur Abweichungen · "
                          "„Rest unauffällig“ / „Alles unauffällig“" if not neu else "Gerüst aktualisiert", 6000)
        return True

    def _grau_markieren(self, live=None):
        """Grau hinterlegt = eingesetzt, nicht diktiert (nur Anzeige); live = normalgeruest.Live (diktierte Sätze farbig)."""
        g = self._normalgeruest_aktuell()
        tb = getattr(self.result_text, "_textbox", None)
        if tb is None:
            return 0
        try:
            tb.tag_configure("geruest_grau", background=GERUEST_GRAU_BG, foreground=TEXT_MUTED)
            tb.tag_configure("geruest_diktiert", foreground=GERUEST_DIKTIERT)
            tb.tag_remove("geruest_grau", "1.0", "end")
            tb.tag_remove("geruest_diktiert", "1.0", "end")
            if g is None:
                return 0
            text = self.result_text.get("1.0", "end-1c")
            if live is not None:
                stellen, diktiert = live.grau, live.diktiert
            else:
                menge = getattr(self, "_grau_menge", None)
                if menge is None or menge[0] is not g:
                    menge = (g, _ng.normal_saetze(RADIOLOGY_TEMPLATES, g.intern))
                    self._grau_menge = menge
                stellen, diktiert = _ng.graue_stellen(text, menge[1]), []
            for a_, e_ in stellen:
                tb.tag_add("geruest_grau", _ng.tk_index(text, a_), _ng.tk_index(text, e_))
            for a_, e_ in diktiert:
                tb.tag_add("geruest_diktiert", _ng.tk_index(text, a_), _ng.tk_index(text, e_))
            tb.tag_lower("geruest_grau")
            return len(stellen)
        except Exception:
            log_exception("[GERÜST] Grau-Markierung")
            return 0

    def _live_rechts_planen(self):
        """Nach jedem Satzende/Zwischenstand: Live-Check rechts entprellt (GERUEST_LIVE_MS) neu rechnen."""
        if getattr(self, "_nb_lauf", False):     # kaiscribe-nur-befund-exe-n1: Vorschau des laufenden Abschnitts
            job = getattr(self, "_nb_vorschau_job", None)
            if job is not None:
                try:
                    self.after_cancel(job)
                except Exception:
                    pass
            self._nb_vorschau_job = self.after(GERUEST_LIVE_MS, self._nb_vorschau)
            return
        if self._normalgeruest_aktuell() is None or getattr(self, "_einbau", None) != _bf.GERUEST \
                or getattr(self, "_live_rechts_aus", False):
            return
        job = getattr(self, "_live_rechts_job", None)
        if job is not None:
            try:
                self.after_cancel(job)
            except Exception:
                pass
        self._live_rechts_job = self.after(GERUEST_LIVE_MS, self._live_rechts)

    def _live_rechts(self):
        """Live-Stand rechts (lokal, ohne Modell): betroffener Abschnitt ändert sich, Diktiertes farbig, Rest grau. Hat
        der Arzt rechts von Hand geändert, bleibt sein Text (Live-Check aus bis zum fertigen Befund)."""
        self._live_rechts_job = None
        g = self._normalgeruest_aktuell()
        if g is None or self._job.zustand not in (_js.RECORDING, _js.PAUSED) or getattr(self, "_einbau", None) != _bf.GERUEST:
            return
        jetzt = self.result_text.get("1.0", "end-1c")
        if jetzt != getattr(self, "_live_letzter", None):
            self._live_rechts_aus = True
            log("[GERÜST] Befundfeld von Hand geändert – Live-Check rechts aus (Text bleibt)")
            return
        diktat = " ".join(t for t in (self.stream_transcript, self.stream_interim) if t).strip()
        try:
            lv = _ng.live_stand(g.intern, diktat, RADIOLOGY_TEMPLATES, self._cas_hinweis_fuer_lauf(),
                                [z for zs in (g.ibl.eingesetzt.values() if g.ibl is not None else []) for z in zs],
                                kuerzel=str(getattr(getattr(self, "_cas", None), "benutzer", "") or "").strip().lower())
        except Exception:
            log_exception("[GERÜST] Live-Stand")
            self._live_rechts_aus = True
            return
        if lv.text != jetzt:
            gesichert = self._markierung_sichern()
            self.result_text.delete("1.0", "end")
            self.result_text.insert("1.0", lv.text)
            self._markierung_wiederherstellen(gesichert)
            self._live_letzter = lv.text
            self._live_rechts_n = getattr(self, "_live_rechts_n", 0) + 1
        self.after(0, lambda l=lv: self._grau_markieren(l))
        self._cas_hinweise_zeigen(list(g.hinweise) + [h for h in lv.hinweise if h not in g.hinweise])

    # ── kaiscribe-nur-befund-exe-n1 (Georg 15.12.2026: „Ich will in der Ordi aber auch jene Version sehen die ich bei mir
    # zuhause in der Übung habe“): Nur-Befund-Ansicht wie die Übung „Heute live“ – Diktatfenster aus (einblendbar), Befund
    # rechts = nur_befund.fall_rendern (EIN Weg mit dem Übungsdienst, nb_sitzung.py), Leiste links, Einarbeiten nach jeder
    # Pause/jedem Stopp ohne INS, EOL vormerken, Markierung überdiktieren, Ziel Vidierliste/Schreibraum je Arzt zentral.
    # Ohne Gerüst (Mammo, DEXA, Mamma-Sono, kp) → alte Ansicht. Notausgang: ⋯ → „Alte Ansicht“ / „alte Ansicht“ sagen.
    def _nb_w(self, name):
        return getattr(self, name, None)

    def _nb_aktiv(self):
        """Nur-Befund-Sitzung offen UND Ansicht an (sonst alles wie bisher). kaiscribe-kp-evolution-kompakt-n1: auch die
        Kompakt-Ansicht mit gemeinsamer Kette (kp) – dieselbe Sitzung/Rechnung, Kompakt-Oberfläche."""
        return getattr(self, "_nb", None) is not None and (getattr(self, "_nb_ansicht", False) or self._kp_kette_aktiv())

    def _kp_kette_aktiv(self):
        """kaiscribe-kp-evolution-kompakt-n1: Kompakt-Ansicht rechnet Diktate über die gemeinsame Kette (Sitzung offen)."""
        return bool(getattr(self, "_kompakt", False) and getattr(self, "_kp_kette", False)
                    and getattr(self, "_nb", None) is not None)

    # ── kaiscribe-ganzes-diktat-ordi-n1 (Georg 26.12.2026): ganzes Diktat, Wortlautliste ──
    def _nb_ort(self):
        """Regeln des offenen Falls (Nummerieren wie in der Übung); ohne ganzes Diktat ohne Wirkung."""
        s = getattr(self, "_nb", None)
        return s.ort() if s is not None else _contextlib.nullcontext()

    def _nb_datei(self, umgebung, feld, standard):
        if os.environ.get("RAKSCRIBE_SELFTEST"):          # UI-Test/Abnahme: nie die Dateien der Ordi
            return os.environ.get(umgebung) or getattr(CFG, feld + "_test", "aus")
        p = str(getattr(CFG, feld, standard) or "")
        return p if p.strip().lower() in ("aus", "-", "0", "nein") else _umzug.x_pfad(p)

    def _nb_texte_holen(self, kz):
        """Wortlautliste + Hörfehler im Hintergrund lesen (Index bauen dauert Sekunden) → Faden bzw. None."""
        if _nbf.gd is None or not _nbf.gd.an(kz, uebung=False):
            return None
        pfad = self._nb_datei("KAISCRIBE_BEFUND_TEXTE_DATEI", "befund_texte_datei", _nbs.TEXTE_DATEI_STANDARD)

        def lauf():
            q = _nbs.texte_laden(pfad, kz, log)
            self._nb_texte = dict(getattr(self, "_nb_texte", None) or {}, **{kz: q})
            s = getattr(self, "_nb", None)
            if s is not None and s.kuerzel == kz and s.texte is None and not s.ereignisse:
                s.texte = q                               # kam knapp nach dem Öffnen: gilt ab dem ersten Abschnitt
        t = threading.Thread(target=lauf, daemon=True)
        t.start()
        return t

    def _nb_texte_vorladen(self):
        try:
            for kz in (_nbf.regeln().get("ganzes_diktat") or {}).get("ordi") or []:
                self._nb_texte_holen(str(kz).strip().lower())
        except Exception:
            log_exception("[NURBEFUND] Wortlautliste vorladen")

    def _nb_ganz_oeffnen(self, kz):
        """Fall wird geöffnet: Rückweg-Datei lesen („aus“ → wie vor dem ganzen Diktat), Wortlaute bereitlegen (höchstens 2 s
        warten) → Quelle für die Sitzung."""
        try:
            if not _nbs.ganz_schalter(self._nb_datei("KAISCRIBE_GANZES_DIKTAT_DATEI", "ganzes_diktat_datei",
                                                     _nbs.GANZ_DATEI_STANDARD), kz):
                return None
            aus = _nbs.funktionen_schalter(self._nb_datei("KAISCRIBE_ORDI_FUNKTIONEN_DATEI", "ordi_funktionen_datei",
                                                          _nbs.FUNKTIONEN_DATEI_STANDARD), kz)   # ordi-gleichstand-n1
            if aus:
                log(f"[NURBEFUND] ausgeschaltet ({kz}): {', '.join(aus)}")
            t = self._nb_texte_holen(kz)
            if t is not None:
                t.join(2.0)
            q = (getattr(self, "_nb_texte", None) or {}).get(kz)
            log(f"[NURBEFUND] ganzes Diktat an ({kz}), Wortlautliste {len(q['texte']) if q else 'fehlt'}")
            return q
        except Exception:
            log_exception("[NURBEFUND] ganzes Diktat vorbereiten")
            return None

    def _nb_zusatz(self, a, kz):
        """ordi-gleichstand-n1: was die Übung der Rechnung noch mitgibt – Merkmal-Katalog, Alter/Geschlecht (falls die Brücke
        es schickt). Nur mit ganzem Diktat wirksam; fehlt etwas, rechnet der Fall ohne."""
        try:
            k = getattr(a, "kontext", None) or {}
            kat = _nbs.birads_laden(self._nb_datei("KAISCRIBE_BIRADS_DATEI", "birads_datei", _nbs.BIRADS_DATEI_STANDARD), log) \
                if _nbf.gd is not None and _nbf.gd.an(kz, uebung=False) else None      # Schalter/Rückweg prüft die Rechnung
            self._nb_birads_an = _nbs.birads_an_lesen(self._nb_birads_pfad(), kz) if kat else True
            return {"birads": kat, "alter": k.get("alter"), "geschlecht": k.get("geschlecht")}
        except Exception:
            log_exception("[NURBEFUND] Merkmale/Kontext")
            return {}

    def _nb_birads_pfad(self):
        return self._nb_datei("KAISCRIBE_BIRADS_AN_DATEI", "birads_an_datei", _nbs.BIRADS_AN_DATEI_STANDARD)

    def _nb_schalter_pfad(self):
        if os.environ.get("RAKSCRIBE_SELFTEST") and os.environ.get("KAISCRIBE_NUR_BEFUND_DATEI"):
            return os.environ["KAISCRIBE_NUR_BEFUND_DATEI"]   # UI-Test/Abnahme: nie der Schalter der Ordi
        return _umzug.x_pfad(getattr(CFG, "nur_befund_datei", _nbs.SCHALTER_DATEI_STANDARD))

    def _nb_schalter(self):
        try:
            return _nbs.schalter_lesen(self._nb_schalter_pfad())
        except Exception:
            log_exception("[NURBEFUND] Schalter-Datei")
            return {}

    def _nb_config(self):
        if os.environ.get("RAKSCRIBE_SELFTEST") and os.environ.get("KAISCRIBE_NUR_BEFUND") is not None:
            return os.environ.get("KAISCRIBE_NUR_BEFUND")     # nur UI-Test
        return getattr(CFG, "nur_befund", None)

    def _nb_fuer(self, a):
        """Nur-Befund für den Befunder des Auftrags? (config.ini NUR_BEFUND bzw. rg, zentraler Schalter „aus“ gewinnt;
        nie in der Kompaktansicht)."""
        if a is None or getattr(self, "_kompakt", False):
            return False
        try:
            return _nbs.ansicht_an(getattr(a, "benutzer", "") or "", self._nb_config(), self._nb_schalter())
        except Exception:
            log_exception("[NURBEFUND] Schalter")
            return False

    def _nb_schreibraum_an(self):
        """kaiscribe-schreibraum-umschalter-n1: config.ini SCHREIBRAUM = an → Umschalter sichtbar/wirksam (Brücke 2.5.46+).
        Aus (Standard): kein Knopf, „zur Korrektur“ wirkungslos, Ziel immer Vidierliste."""
        if os.environ.get("RAKSCRIBE_SELFTEST") and os.environ.get("KAISCRIBE_SCHREIBRAUM") is not None:
            return os.environ.get("KAISCRIBE_SCHREIBRAUM", "").strip().lower() == "an"   # nur UI-Test
        return str(getattr(CFG, "schreibraum", "aus") or "aus").strip().lower() == "an"

    def _nb_ziel_datei(self):
        if os.environ.get("RAKSCRIBE_SELFTEST") and os.environ.get("KAISCRIBE_NUR_BEFUND_ZIEL_DATEI"):
            return os.environ["KAISCRIBE_NUR_BEFUND_ZIEL_DATEI"]   # UI-Test/Abnahme: nie die Einstellung der Ärzte
        return _umzug.x_pfad(getattr(CFG, "nur_befund_ziel_datei", _nbs.ZIEL_DATEI_STANDARD))

    def _nb_selbsttest(self):
        """Selbsttest-Zustand (Fall N): Ansicht, sichtbare Teile, Sitzung, Statuszeile, Ziel."""
        def sichtbar(name):
            w = getattr(self, name, None)
            try:
                return bool(w is not None and w.winfo_ismapped())
            except Exception:
                return None
        s = getattr(self, "_nb", None)
        st = getattr(s, "stand", None) if s is not None else None
        try:
            status = self.nb_status_label.cget("text") if getattr(self, "_nb_widgets", False) else ""
            knopf = self.nb_record_btn.cget("text") if getattr(self, "_nb_widgets", False) else ""
        except Exception:
            status = knopf = ""
        try:
            links = bool(self._left_card.winfo_ismapped())
        except Exception:
            links = None
        return {"widgets": bool(getattr(self, "_nb_widgets", False)), "ansicht": bool(getattr(self, "_nb_ansicht", False)),
                "sitzung": s is not None, "aktiv": self._nb_aktiv(), "diktat_links_sichtbar": links,
                "leiste_sichtbar": sichtbar("nb_leiste"), "kopf_sichtbar": sichtbar("nb_kopf"),
                "aufnahme_knopf": knopf, "status": status, "ziel": getattr(s, "ziel", None),
                "schreibraum": self._nb_schreibraum_an(), "ziel_knopf_sichtbar": sichtbar("nb_ziel_btn"),
                "ereignisse": len(getattr(s, "ereignisse", []) or []), "eol_vorgemerkt": bool(s is not None and s.eol.vorgemerkt),
                "unten_sichtbar": sichtbar("nb_unten"), "unten": self._nb_unten_kurz(), "birads_knopf": sichtbar("nb_birads_btn"),
                "cursor": bool(getattr(s, "cursor", None)), "ganz": bool(getattr(s, "ganz", False)),
                "rot": len(getattr(st, "rot", []) or []), "notizen": list(getattr(st, "notizen", []) or []),
                "leiste": sorted((getattr(self, "nb_knoepfe", {}) or {}).keys()),
                "schalter": self._nb_schalter(), "einbau": str(getattr(self, "_einbau", "") or ""),
                "ohne_fall": self._nb_ohne_fall(), "leer_schild": sichtbar("nb_leer_label"),
                "druck": self._druck_zustand()}

    def _nb_unten_selbsttest_klick(self, text):
        tb = self.nb_unten_text._textbox
        i = next((i for i, k in enumerate(self._nb_unten_knoepfe) if text.lower() in k["text"].lower()), None)
        if i is None:
            log(f"[SELBSTTEST] Leiste unten: kein Knopf „{text}“")
            return
        von = tb.tag_ranges(f"k{i}")[0]
        tb.see(von)
        self.update_idletasks()
        x, y, b, h = tb.bbox(f"{von}+1c")
        for ereignis in ("<Enter>", "<Motion>", "<Button-1>", "<ButtonRelease-1>"):
            tb.event_generate(ereignis, x=x + b // 2, y=y + h // 2)

    def _nb_unten_kurz(self):
        """Selbsttest: Zeilen der unteren Leiste als Text, Knöpfe in [ ]."""
        return [z["typ"] + ": " + "  ".join(t if isinstance(t, str) else f"[{t['text']}]" for t in z["teile"])
                for z in getattr(self, "_nb_unten_zeilen", None) or []]

    def _nb_widgets_bauen(self):
        rc = self._right_card
        self.nb_kopf = ctk.CTkFrame(rc, fg_color="transparent", height=44)
        self.nb_kopf.pack_propagate(False)
        self.nb_record_btn = ctk.CTkButton(self.nb_kopf, text=" ● Aufnahme (F10) ", width=190, height=34,
                                           font=(UI_FONT, 13, "bold"), fg_color=ACCENT_PURPLE, hover_color=ACCENT_HOVER,
                                           corner_radius=9, command=self.toggle_recording)
        self.nb_record_btn.pack(side="left", padx=(6, 8), pady=5)
        self.nb_sm_label = ctk.CTkLabel(self.nb_kopf, text="", font=(UI_FONT, 12, "bold"), text_color=ACCENT_PURPLE)
        self.nb_sm_label.pack(side="left", padx=(0, 10))
        self.nb_status_label = ctk.CTkLabel(self.nb_kopf, text="", font=(UI_FONT, 13, "bold"), text_color=TEXT_PRIMARY)
        self.nb_status_label.pack(side="left")
        kopf_kw = dict(height=28, font=(UI_FONT, 12), fg_color="transparent", hover_color=BGC_ELEV, border_width=1,
                       border_color=BORDER_STRONG, text_color=TEXT_PRIMARY, corner_radius=8)
        self.nb_diktat_btn = ctk.CTkButton(self.nb_kopf, text="Diktat ▸", width=80, command=self._nb_diktat_umschalten,
                                           **kopf_kw)
        self.nb_diktat_btn.pack(side="right", padx=(6, 6))
        self.nb_ziel_btn = ctk.CTkButton(self.nb_kopf, text=_nbf.ZIEL_NAME[_nbf.ZIEL_VIDIERLISTE], width=130,
                                         command=self._nb_ziel_umschalten, **kopf_kw)
        if self._nb_schreibraum_an():
            self.nb_ziel_btn.pack(side="right", padx=(6, 0))
        self.nb_neu_btn = ctk.CTkButton(self.nb_kopf, text="Befund neu", width=100, command=self._nd_befund_neu, **kopf_kw)
        _Tipp(self.nb_neu_btn, "Alles neu diktieren: leeres Gerüst aus allen Leistungen\nDer bisherige Befund wird erst mit EOL "
                               "ersetzt\nSprache: „Befund neu“ · „Rückgängig“ holt ihn zurück")
        _Tipp(self.nb_ziel_btn, "Ziel dieses Befunds: Vidierliste oder Schreibraum\nbleibt als Ihre Einstellung gemerkt "
                                "(alle PCs)\nSprache: „Zur Korrektur“ / „Direkt vidieren“")
        self.nb_birads_btn = ctk.CTkButton(self.nb_kopf, text="BI-RADS ein", width=100, command=self._nb_birads_umschalten, **kopf_kw)
        _Tipp(self.nb_birads_btn, "Bei jeder diktierten Auffälligkeit die passenden Merkmale zum Antippen zeigen\n"
                                  "aus = Auswahl ausgeblendet, Gewähltes bleibt im Befund")
        self.nb_notiz_label = ctk.CTkLabel(rc, text="", font=(UI_FONT, 12, "bold"), text_color=WARN_AMBER, anchor="w",
                                           justify="left")
        self._nb_unten_bauen(rc)
        self.nb_leer_label = ctk.CTkLabel(self.result_text, text=_nbs.OHNE_FALL, font=(UI_FONT, 20), text_color=TEXT_MUTED)
        self.nb_leer_label.bind("<Button-1>", lambda e: self.result_text.focus_set())
        self.nb_leiste = ctk.CTkFrame(rc, fg_color=BGC_ELEV, width=48, corner_radius=10)
        self.nb_knoepfe = {}
        self._nb_schalter_knoepfe = []      # nur mit Schalter sichtbar (⟲ ganzes Diktat, U✕ Ultraschall weg), je Fall ein-/ausgeblendet
        for z in _nbs.leiste(alle=True):
            b = ctk.CTkButton(self.nb_leiste, text=z.get("zeichen", "?"), width=38, height=38, corner_radius=8,
                              font=(UI_FONT, 17, "bold"), fg_color="transparent", hover_color=BGC_CARD,
                              text_color=TEXT_PRIMARY, command=lambda e=z.get("ereignis"): self._nb_leiste(e))
            if z.get("schalter"):
                self._nb_schalter_knoepfe.append((z.get("ereignis"), b))
            else:
                b.pack(padx=4, pady=(6, 0))
            _Tipp(b, _nbs.tooltip(z))
            self.nb_knoepfe[z.get("ereignis")] = b
        b = ctk.CTkButton(self.nb_leiste, text="⋯", width=38, height=38, corner_radius=8, font=(UI_FONT, 17, "bold"),
                          fg_color="transparent", hover_color=BGC_CARD, text_color=TEXT_PRIMARY, command=self._nb_menue)
        b.pack(padx=4, pady=(6, 6))
        _Tipp(b, "Mehr\nReset (Gerüst) · Clear all · Restructure · Diktat ein/aus · Spickzettel\nAlte Ansicht (Notausgang)")
        self.nb_mehr_btn = b
        tb = self.result_text._textbox
        for k in ("Left", "Right", "Up", "Down", "Home", "End"):     # Cursor mit den Pfeiltasten gesetzt zählt wie ein Klick
            tb.bind(f"<KeyRelease-{k}>", self._nb_klick_merken, add="+")
        tb.tag_configure("nb_grau", background=GERUEST_GRAU_BG, foreground=TEXT_MUTED)
        tb.tag_configure("nb_diktiert", foreground=GERUEST_DIKTIERT)
        tb.tag_configure("nb_gekoppelt", foreground=NB_GEKOPPELT)
        tb.tag_configure("nb_standard", foreground=NB_STANDARD)
        tb.tag_configure("nb_rot", foreground=RECORDING_RED)
        for t in ("nb_grau", "nb_diktiert", "nb_gekoppelt", "nb_standard", "nb_rot"):
            tb.tag_lower(t)
        self._nb_widgets = True

    # ── kaiscribe-ordi-gleichstand-n1 (Georg 01.01.2027): Leiste unter dem Befund wie in der Übung ──
    def _nb_unten_bauen(self, rc):
        """Alles, was die Übung unter dem Befund zeigt (Auswahlzeile, Vorschlagszeile, Notizen, Hinweise, „Nicht im Befund“,
        Prüfzeilen, Vorschlag-Liste) + Tippzeile. Ein Textfeld mit anklickbaren Stellen: bricht um, scrollt, nimmt dem
        Befund nie den Fokus."""
        self.nb_unten = ctk.CTkFrame(rc, fg_color=BGC_INPUT, corner_radius=8)
        self.nb_unten_text = ctk.CTkTextbox(self.nb_unten, height=40, font=(UI_FONT, 13), fg_color="transparent",
                                            text_color=TEXT_PRIMARY, wrap="word", border_width=0,
                                            scrollbar_button_color=BORDER_STRONG)
        t = self.nb_unten_text._textbox
        t.configure(cursor="arrow", takefocus=0, spacing1=2, spacing3=2)
        for typ, farbe in (("br_titel", TEXT_MUTED), ("br", TEXT_PRIMARY), ("hinweis", WARN_AMBER), ("nicht", WARN_AMBER),
                           ("pruef", RECORDING_RED), ("klass", TEXT_MUTED), ("notiz", WARN_AMBER), ("hermes", TEXT_MUTED), ("senf_titel", TEXT_MUTED),
                           ("senf", TEXT_PRIMARY)):
            t.tag_configure("z_" + typ, foreground=farbe, lmargin1=6, lmargin2=18)
        t.tag_configure("knopf", background=BORDER_COLOR, foreground=TEXT_PRIMARY)
        t.tag_configure("knopf_an", background=ACCENT_PURPLE, foreground="#FFFFFF")
        t.tag_configure("knopf_diktiert", background=GERUEST_GRAU_BG, foreground=GERUEST_DIKTIERT)
        t.tag_configure("knopf_aus", background=BGC_INPUT, foreground=TEXT_FAINT)
        self.nb_tippen = ctk.CTkEntry(self.nb_unten, height=30, font=(UI_FONT, 13), fg_color=BGC_MAIN,
                                      border_color=BORDER_STRONG, text_color=TEXT_PRIMARY,
                                      placeholder_text="Satz oder Sprachbefehl tippen (Enter) – wie diktiert")
        self.nb_tippen.pack(side="bottom", fill="x", padx=8, pady=(2, 6))
        self.nb_tippen.bind("<Return>", self._nb_tippen_senden)
        self._nb_unten_sig, self._nb_unten_da, self._nb_unten_knoepfe = None, False, []

    def _nb_unten_zeigen(self):
        """Leiste neu zeichnen, wenn sich etwas geändert hat (Stand, Prüfzeilen im Feld, Knopf, Sperre während der Einarbeitung)."""
        s = getattr(self, "_nb", None)
        da = bool(s is not None and s.ganz and getattr(self, "_nb_ansicht", False) and not getattr(self, "_kompakt", False))
        zeilen = _nbs.unten(s.stand, self.result_text.get("1.0", "end-1c"), getattr(self, "_nb_birads_an", True),
                            getattr(self, "_nb_mehr", None) or (), s.hermes, s.hermes_hinweise) if da else []
        self._nb_unten_zeilen = zeilen
        if not getattr(self, "_nb_widgets", False) or getattr(self, "nb_unten", None) is None:
            return
        try:
            if da != self._nb_unten_da:
                self._nb_unten_da = da
                if da:
                    self.nb_unten.pack(side="bottom", fill="x", padx=10, pady=(0, 8), before=self.nb_leiste)
                else:
                    self.nb_unten.pack_forget()
            b = bool(da and getattr(s.stand, "birads", None))
            self.nb_birads_btn.configure(text="BI-RADS ein" if getattr(self, "_nb_birads_an", True) else "BI-RADS aus")
            if b != getattr(self, "_nb_birads_da", False):
                self._nb_birads_da = b
                if b:
                    self.nb_birads_btn.pack(side="right", padx=(6, 0))
                else:
                    self.nb_birads_btn.pack_forget()
            gesperrt = self._job.zustand == _js.PROCESSING
            sig = (json.dumps(zeilen, ensure_ascii=False, sort_keys=True, default=str), gesperrt)
            if sig == self._nb_unten_sig or not da:
                return
            self._nb_unten_sig = sig
            self.nb_tippen.configure(state="disabled" if gesperrt else "normal")
            tb = self.nb_unten_text._textbox
            oben = tb.yview()[0]
            tb.configure(state="normal")
            for i in range(len(self._nb_unten_knoepfe)):
                tb.tag_delete(f"k{i}")
            tb.delete("1.0", "end")
            self._nb_unten_knoepfe = []
            for n, z in enumerate(zeilen):
                zt = "z_" + z["typ"]
                if n:
                    tb.insert("end", "\n")
                for j, teil in enumerate(z["teile"]):
                    if j:
                        tb.insert("end", "  ", (zt,))
                    if isinstance(teil, str):
                        tb.insert("end", teil, (zt,))
                        continue
                    aus = teil["aus"] or gesperrt
                    tag = f"k{len(self._nb_unten_knoepfe)}"
                    self._nb_unten_knoepfe.append(teil)
                    art = "knopf_aus" if aus else "knopf_diktiert" if teil["diktiert"] else "knopf_an" if teil["an"] else "knopf"
                    tb.insert("end", f"\u00a0{teil['text']}\u00a0", (zt, art, tag))
                    if not aus:
                        tb.tag_bind(tag, "<Button-1>", lambda _e, k=teil: self._nb_unten_klick(k))
                        tb.tag_bind(tag, "<Enter>", lambda _e: tb.configure(cursor="hand2"))
                        tb.tag_bind(tag, "<Leave>", lambda _e: tb.configure(cursor="arrow"))
            tb.configure(state="disabled", cursor="arrow")
            if zeilen:
                self.nb_unten_text.pack(fill="x", padx=6, pady=(4, 0))
                self.nb_unten_text.configure(height=30)
                self.after(1, self._nb_unten_hoehe)
                tb.yview_moveto(oben)
            else:
                self.nb_unten_text.pack_forget()
        except Exception:
            log_exception("[NURBEFUND] Leiste unten")

    def _nb_unten_hoehe(self):
        """So hoch wie der Inhalt, höchstens ein Viertel der Karte (dann scrollt die Leiste) – der Befund behält den Platz."""
        try:
            tb = self.nb_unten_text._textbox
            tb.update_idletasks()
            n = tb.count("1.0", "end", "ypixels")
            n = int((n[0] if isinstance(n, tuple) else n) or 0)
            sk = float(self.nb_unten_text._get_widget_scaling())
            karte = self._right_card.winfo_height() / sk
            self.nb_unten_text.configure(height=max(30, min(n / sk + 12, max(90, karte * 0.27))))
        except Exception:
            log_exception("[NURBEFUND] Leiste unten, Höhe")

    def _nb_unten_klick(self, k):
        """Klick in der Leiste = Ereignis wie in der Übung (derselbe Weg wie diktiert)."""
        s = self._nb if self._nb_aktiv() else None
        if s is None or k.get("aus") or self._job.zustand == _js.PROCESSING:
            return "break"
        if k.get("mehr"):
            m = list(getattr(self, "_nb_mehr", None) or [])
            self._nb_mehr = [x for x in m if x != k["mehr"]] if k["mehr"] in m else m + [k["mehr"]]
            self._nb_unten_zeigen()
            return "break"
        ev = k.get("ev")
        if ev is None:
            self._kurzhinweis(_nbs.BIRADS_DIKTIERT, 5000)
            return "break"
        if ev["art"] == "hermes_doch":
            return self._hermes_doch(s, ev)
        if ev["art"] == "doch":
            s.cursor = None                       # Zurückgeholtes ordnet KaiScribe selbst ein
        self._nb_schritt(dict(ev), "Klick " + ev["art"])
        if self._job.zustand == _js.RECORDING:    # gerade Gesprochenes bleibt sichtbar
            self._nb_vorschau_text = ""
            self._nb_vorschau()
        return "break"

    def _nb_birads_umschalten(self):
        """Nur Anzeige + Merken: kein Rechenschritt, Aufnahme, Cursor und Befund bleiben unberührt."""
        s = getattr(self, "_nb", None)
        an = self._nb_birads_an = not getattr(self, "_nb_birads_an", True)
        pfad, kz = self._nb_birads_pfad(), s.kuerzel if s is not None else ""

        def merken():
            try:
                _nbs.birads_an_schreiben(pfad, kz, an)
            except Exception as e:
                log(f"[NURBEFUND] BI-RADS-Knopf nicht gemerkt ({type(e).__name__}) – gilt hier")
        threading.Thread(target=merken, daemon=True).start()
        log(f"[NURBEFUND] BI-RADS-Auswahl {'ein' if an else 'aus'} ({kz})")
        self._nb_unten_zeigen()

    def _nb_tippen_senden(self, _evt=None):
        """Getippter Satz bzw. Sprachbefehl: genau wie ein diktierter Abschnitt (≡ App.tsx nbTippenSenden)."""
        s = self._nb if self._nb_aktiv() else None
        text = self.nb_tippen.get().strip()
        if s is None or not text or self._job.zustand == _js.PROCESSING:
            return "break"
        self.nb_tippen.delete(0, "end")
        self._nb_getippt(text)
        return "break"

    def _nb_getippt(self, text):
        s = self._nb
        text = self._hermes_heraus(s, text)
        text, alt = _nbs.alte_ansicht_heraus(text)
        druck = False
        if self._druck_an():
            text, druck = _nbs.vorschau_heraus(text)
        text = text.strip()
        if text:
            if not s.marke:
                self._nb_marke_festhalten()
            marke = dict(s.marke) if s.marke else None
            self._nb_cursor_festhalten(ohne=bool(marke))
            try:
                links = self.transcript_text.get("1.0", "end-1c").strip()
                self.transcript_text.delete("1.0", "end")
                self.transcript_text.insert("1.0", (links + " " + text).strip())
            except Exception:
                pass
            self._nb_diktat = (getattr(self, "_nb_diktat", "") + " " + text).strip()
            self._nb_protokolliert = False
            self._nb_getippt_los(s, text, marke, time.monotonic() + 60)
        self._hermes_ablegen(s)
        if druck:
            self._druck_vorschau("Tippzeile")
        if alt:
            self._nb_alte_ansicht("Tippzeile")

    def _nb_getippt_los(self, s, text, marke, bis):
        if self._nb is not s:
            return
        if s.cursor and not marke and s.ki_laeuft() and time.monotonic() < bis:   # erst fertig ordnen, dann die Stelle suchen
            self.after(200, lambda: self._nb_getippt_los(s, text, marke, bis))
            return
        self._nb_schritt(_nbs.ereignis_aus(text, marke), "getippt")

    # ── Nachdiktat am Cursor (kaiscribe-zusatzdiktat-n1, Ordi ab ordi-gleichstand-n1) ──
    def _nb_klick_merken(self, _evt=None):
        """Cursor im Befund gesetzt (ohne Auswahl) → höchstens 60 s lang das Ziel des nächsten Diktats."""
        try:
            tb = self.result_text._textbox
            self._nb_klick = None if tb.tag_ranges("sel") else (self._offset("insert"), time.monotonic(),
                                                               self.result_text.get("1.0", "end-1c"))
        except Exception:
            self._nb_klick = None

    def _nb_cursor_festhalten(self, weiter=False, ohne=False):
        """Record/Weiter/Tippen: frischer Klick im Befund = Ziel. Ohne Klick: beim Start keiner, beim Weiter gilt der alte."""
        s, k = self._nb, getattr(self, "_nb_klick", None)
        self._nb_klick = None
        if s is None or getattr(self, "_kompakt", False):
            return False
        pos = None
        bestand = self._nd_wortgleich()              # Befund aus der Vidierliste: der Cursor gilt, solange er steht (nachdiktat-cursor-n1)
        if k is not None and not ohne and (bestand or time.monotonic() - k[1] < 60):
            feld = self.result_text.get("1.0", "end-1c")
            c = _nbs.cursor_aus(feld, {"text": k[2], "pos": k[0], "letzter": feld}, feld)   # Feld inzwischen neu geordnet
            pos = c["pos"] if c else None
        if pos is None and (weiter or bestand) and not ohne:
            return s.cursor is not None
        an = s.cursor_festhalten(pos, self.result_text.get("1.0", "end-1c"))
        if an:
            log("[NURBEFUND] Nachdiktat am Cursor")
        return an

    def _nb_handbuch(self):
        """⋯ → Handbuch: dieselbe Kurzanleitung wie in der Übung (PDF in der EXE)."""
        pfad = next((p for p in (os.path.join(RESOURCES_DIR, "handbuch.pdf"),
                                 os.path.join(RESOURCES_DIR, "web_app", "public", "handbuch.pdf")) if os.path.exists(p)), None)
        try:
            if not pfad:
                raise OSError("fehlt")
            os.startfile(pfad)
            log("[NURBEFUND] Handbuch geöffnet")
        except Exception as e:
            log(f"[NURBEFUND] Handbuch nicht geöffnet ({type(e).__name__})")
            self._kurzhinweis("Handbuch nicht verfügbar – ⋯ → Spickzettel zeigt die Sprachbefehle", 6000)

    def _nb_layout(self, an):
        """Ansicht umschalten: an = Diktat-Karte weg, Befund über die ganze Breite, Kopf (Aufnahme) + Leiste links."""
        an = bool(an)
        if an == bool(getattr(self, "_nb_ansicht", False)):
            return
        self._nb_ansicht = an
        if not getattr(self, "_nb_widgets", False):
            return
        try:
            rc, rt = self._right_card, self.result_text
            if an:
                if not getattr(self, "_nb_diktat_zeigen", False):
                    self._left_card.grid_remove()
                    rc.grid_configure(column=0, columnspan=2, padx=0)
                self.nb_kopf.pack(fill="x", padx=10, pady=(4, 0), before=rt)
                self.nb_leiste.pack(side="left", fill="y", padx=(8, 0), pady=8, before=rt)
                try:
                    self._right_head.titel.configure(text="BEFUND · Nur Befund")
                except Exception:
                    pass
            else:
                for w in (self.nb_kopf, self.nb_leiste, self.nb_notiz_label):
                    w.pack_forget()
                self._nb_unten_zeigen()
                if not getattr(self, "_kompakt", False):   # kaiscribe-startansicht-n1: rg → kp, Kompakt-Layout steht schon
                    self._left_card.grid()
                    rc.grid_configure(column=1, columnspan=1, padx=(8, 0))
                self._nb_diktat_zeigen = False
                tb = self.result_text._textbox
                for t in ("nb_grau", "nb_diktiert", "nb_gekoppelt", "nb_standard", "nb_rot"):
                    tb.tag_remove(t, "1.0", "end")
                try:
                    self._right_head.titel.configure(text="BEFUND")
                except Exception:
                    pass
        except Exception:
            log_exception("[NURBEFUND] Ansicht umschalten")
        log(f"[NURBEFUND] Ansicht: {'Nur Befund' if an else 'alt (Diktat | Befund)'}")
        self._nb_kopf_aktualisieren()
        self._nb_leer_zeigen()

    def _nb_diktat_umschalten(self):
        """Diktatfenster für die Diagnose ein-/ausblenden (Georg: „eigentlich sinnlos“ – standardmäßig aus)."""
        if not getattr(self, "_nb_ansicht", False) or not getattr(self, "_nb_widgets", False):
            return
        self._nb_diktat_zeigen = not getattr(self, "_nb_diktat_zeigen", False)
        try:
            if self._nb_diktat_zeigen:
                self._left_card.grid()
                self._right_card.grid_configure(column=1, columnspan=1, padx=(8, 0))
            else:
                self._left_card.grid_remove()
                self._right_card.grid_configure(column=0, columnspan=2, padx=0)
            self.nb_diktat_btn.configure(text="◂ Diktat" if self._nb_diktat_zeigen else "Diktat ▸")
        except Exception:
            log_exception("[NURBEFUND] Diktat einblenden")

    def _nb_kopf_aktualisieren(self):
        """Aufnahme-Knopf, SpeechMike-Zustand, Statuszeile (● Aufnahme / ⟳ wird eingearbeitet (n) / ✓ fertig), Ziel."""
        if not getattr(self, "_nb_widgets", False) or not getattr(self, "_nb_ansicht", False):
            self._nb_unten_zeigen()
            return
        self._nb_leer_zeigen()
        try:
            z = self._job.zustand
            s = getattr(self, "_nb", None)
            offen = int(getattr(self, "_erg_offen", 0) or 0) + len(getattr(self, "_nb_warten", []) or [])
            if z == _js.RECORDING:
                self.nb_record_btn.configure(text=" ■ Aufnahme läuft (F10) ", fg_color=RECORDING_RED, state="normal")
            elif z == _js.PAUSED:
                self.nb_record_btn.configure(text=" ● Weiter (Record) ", fg_color=WARN_AMBER, state="normal")
            elif z == _js.PROCESSING:
                self.nb_record_btn.configure(text=" ⟳ wird eingearbeitet ", fg_color=BORDER_STRONG, state="disabled")
            else:
                self.nb_record_btn.configure(text=" ● Aufnahme (F10) ", fg_color=ACCENT_PURPLE, state="normal")
            smk = getattr(self, "_speechmike", None)
            self.nb_sm_label.configure(text=("🎙 SpeechMike" if smk is not None and getattr(smk, "verbunden", None)
                                             else "🎙 F10 / SpeechMike"))
            eol = bool(s is not None and s.eol.vorgemerkt)
            if s is None:
                txt = "Alte Ansicht für diesen Fall (kein Gerüst)" if getattr(self, "_cas", None) is not None else _nbs.OHNE_FALL
            else:
                txt = _nbs.status_text(z in (_js.RECORDING, _js.PAUSED), z == _js.PAUSED, offen, eol)
            if s is not None and z == _js.RECORDING and not offen and not eol and s.ganz and (s.marke or s.cursor):
                txt = f"● Aufnahme – ersetzt markierten Text ({len(s.marke['alt'])} Zeichen)" if s.marke else "● Aufnahme – Nachdiktat am Cursor"
            ganz = s.ganz_status() if s is not None and s.ereignisse and not offen and not eol \
                and z not in (_js.RECORDING, _js.PROCESSING) else ""
            txt = ganz or txt
            farbe = (RECORDING_RED if z == _js.RECORDING else WARN_AMBER if (offen or eol or z == _js.PAUSED or ganz[:1] in ("⟳", "⚠"))
                     else TEXT_MUTED if txt == _nbs.OHNE_FALL else READY_GREEN)
            an = {z["ereignis"] for z in _nbs.leiste(s.kuerzel, text=self.result_text.get("1.0", "end-1c")) if z.get("schalter")} if s is not None else set()
            an = {e for e in an if e != "neu_ordnen" or s.ganz}
            if an != getattr(self, "_nb_schalter_sichtbar", set()):
                self._nb_schalter_sichtbar = an
                for e, b in self._nb_schalter_knoepfe:
                    if e in an:
                        b.pack(padx=4, pady=(6, 0), before=self.nb_knoepfe["fertig"])
                    else:
                        b.pack_forget()
            self.nb_status_label.configure(text=txt, text_color=farbe)
            if s is not None:
                self.nb_ziel_btn.configure(text=_nbf.ZIEL_NAME.get(s.ziel, s.ziel),
                                           text_color=WARN_AMBER if s.ziel == _nbf.ZIEL_SCHREIBRAUM else TEXT_PRIMARY)
            if self._nd_wortgleich():      # kaiscribe-nachdiktat-vidierliste-n1: nur bei bestehendem Befund
                self.nb_neu_btn.pack(side="right", padx=(6, 0))
            else:
                self.nb_neu_btn.pack_forget()
            knopf = self.nb_knoepfe.get("fertig")
            if knopf is not None:     # ⏎ grau, solange noch eingearbeitet wird (EOL wird dann vorgemerkt)
                knopf.configure(text_color=TEXT_MUTED if (offen or z == _js.PROCESSING) else READY_GREEN)
            knopf = self.nb_knoepfe.get("senf_alle")
            if knopf is not None:
                n = len(getattr(getattr(s, "stand", None), "senf", None) or []) if s is not None else 0
                knopf.configure(text=f"S{n}" if n else "S")
            notizen = list(getattr(getattr(s, "stand", None), "notizen", None) or []) if s is not None else []
            if notizen and not s.ganz:          # mit ganzem Diktat stehen die Notizen in der Leiste unten (wie in der Übung)
                self.nb_notiz_label.configure(text="Notiz: " + " · ".join(notizen))
                self.nb_notiz_label.pack(fill="x", padx=16, pady=(0, 2), before=self.result_text)
            else:
                self.nb_notiz_label.pack_forget()
        except Exception:
            log_exception("[NURBEFUND] Kopf")
        self._nb_unten_zeigen()

    def _nb_tipp(self):
        """Leiste: Text für die Statuszeilen-Bestätigung (kurz)."""
        return "Nur Befund: diktieren – Pause/Stopp arbeitet ein · ⏎/EOL = fertig"

    # ── Fall ──
    def _nb_fall_neu(self, a):
        """Neuer CAS-Auftrag: Stand des vorigen Falls weg. Kürzel ohne Nur Befund → alte Ansicht sofort; sonst bleibt die
        Ansicht, bis die Leistungen da sind (Gerüst → Sitzung, kein Gerüst → alte Ansicht)."""
        self._nb, self._nb_warten, self._nb_alt_wunsch = None, [], False
        self._nb_lauf = False
        self._nb_diktat, self._nb_protokolliert = "", False   # rh59-herkunft: Diktat des vorigen Falls nie mitprotokollieren
        an = self._nb_fuer(a)
        self._nb_fall_an = an
        self._nb_frei = False
        if an:
            self._nb_aus_lokal = False
        if not an:
            self._nb_layout(False)
        else:
            nr = getattr(a, "nr", "")
            self.after(NB_WARTEN_MS, lambda: self._nb_ohne_geruest(nr))
        self._nb_kopf_aktualisieren()

    def _nb_ohne_geruest(self, nr=None):
        """Leistungen da (bzw. Frist um), aber kein Gerüst (DEXA, keine Vorlage – rg: siehe ohne_vorlage_an; Mammo/Mamma-Sono nur
        ohne Schalter mammo_geruest) → alte Ansicht."""
        a = getattr(self, "_cas", None)
        if a is None or (nr is not None and getattr(a, "nr", None) != nr):
            return
        if getattr(self, "_nb", None) is None and getattr(self, "_nb_ansicht", False) \
                and self._job.zustand in (_js.READY, _js.ERROR):
            log(f"[NURBEFUND] {a.nr}: kein Gerüst (Mammo/DEXA/Sono ohne Vorlage o. ä.) – alte Ansicht")
            self._nb_layout(False)

    def _nb_geruest(self, a, g, leer=False):
        """Normal-Gerüst steht im Feld (_normalgeruest_pruefen): Nur-Befund-Sitzung starten, Gerüst gerendert zeigen."""
        if a is None or g is None or not getattr(self, "_nb_fall_an", False) or getattr(self, "_kompakt", False) \
                or getattr(self, "_maske", None) is not None or self._job.zustand not in (_js.READY, _js.ERROR):
            return False
        kz = str(getattr(a, "benutzer", "") or "").strip().lower()
        try:
            ibl_saetze = [z for zs in (g.ibl.eingesetzt.values() if g.ibl is not None else []) for z in zs]
            vb = a.vorbefund() if hasattr(a, "vorbefund") else None
            texte = self._nb_ganz_oeffnen(kz)
            if leer and not _nbs.ohne_vorlage_an(kz):
                return False
            s = _nbs.Sitzung(g.intern, RADIOLOGY_TEMPLATES, self._cas_hinweis_fuer_lauf(), ibl_saetze,
                             ziel=(_nbf.ziel_lesen(self._nb_ziel_datei(), kz) if self._nb_schreibraum_an()
                                   else _nbf.ZIEL_VIDIERLISTE), senf=self._nb_senf(), vorbefund=vb,
                             leistungen=list(a.leistungen or []), kuerzel=kz, nr=a.nr, bild=self._senf_bild(),
                             texte=texte, **self._nb_zusatz(a, kz), **self._nd_sitzung(a, g, ibl_saetze))
            s.gilt = lambda: self._nb is s
            st = s.start()
        except Exception:
            log_exception("[NURBEFUND] Sitzung nicht gestartet – alte Ansicht")
            self._nb = None
            self._nb_layout(False)
            return False
        self._nb, self._nb_warten = s, []
        self._nb_klick, self._nb_mehr = None, []
        self._hermes_nachreichen()
        self._nb_layout(True)
        self._nb_anwenden(st, schritt=False)
        self._ibl_geruest_text = self.result_text.get("1.0", "end-1c")   # unberührtes Gerüst (Fall ohne Diktat)
        self._live_letzter = self._stand_ks = self._ibl_geruest_text
        if getattr(self, "_stand_erst_geruest", False):
            self._stand_erst = self._ibl_geruest_text
        log(f"[NURBEFUND] {a.nr} ({kz}): Nur Befund an – Gerüst {len(st.text)} Zeichen, Ziel {s.ziel}, "
            f"Senf {'ja' if s.senf else 'nein'}, Vorbefund {'ja' if vb else 'nein'}")
        if st.nachdiktat:
            self._kurzhinweis(st.hinweise[0], 8000)
            return True
        self._kurzhinweis("Nur Befund: Befund steht schon da – diktieren Sie nur Abweichungen · Pause/Stopp = einarbeiten"
                          " · ⏎/EOL = fertig", 6000)
        return True

    # ── kaiscribe-nachdiktat-vidierliste-n1 (Georg 29.12.2026 „Ja so bauen“): Befund aus der Vidierliste ändern ──
    def _nd_sitzung(self, a, g, ibl_saetze):
        """Zusatz für die Sitzung: bestehender Befund + Gerüst aus ALLEN Leistungen („Befund neu“). {} = wie bisher."""
        b = getattr(a, "bestand", None)
        if b is None:
            return {}
        if not b.get("offen"):
            return {"bestand": b, "neu": {"intern": g.intern, "cas": self._cas_hinweis_fuer_lauf(), "ibl_saetze": ibl_saetze,
                                          "leistungen": list(a.leistungen or [])}}
        alle = list(b["alle"])
        cas = _cv.CasHinweis(alle, RADIOLOGY_TEMPLATES)
        bs = _ibl.aus_liste([dict(x) for x in (a.ibl_alle or [])]) if a.ibl_alle and self._ibl_an() else []
        ik = _ibl.IblKontext(bs, cas_leistungen=alle) if bs else None
        ctx = _pipeline_kontext(cas, ik if ik else None, a)
        ctx.log = log
        n = _ng.geruest(alle, RADIOLOGY_TEMPLATES, ctx, bs if ik else None)
        return {"bestand": b, "neu": {"intern": n.intern if n is not None else "", "cas": cas, "leistungen": alle,
                                      "ibl_saetze": [z for zs in (n.ibl.eingesetzt.values() if n is not None and n.ibl is not None
                                                                  else []) for z in zs]}}

    def _nd_info(self):
        """Stand.nachdiktat der offenen Sitzung ({} = kein bestehender Befund)."""
        s = getattr(self, "_nb", None)
        return (getattr(getattr(s, "stand", None), "nachdiktat", None) or {}) if s is not None and self._nb_aktiv() else {}

    def _nd_wortgleich(self):
        """Steht der bestehende Befund im Feld? Dann ändert kein Automatismus etwas daran (Nummern, Satzzeichen, IB Lab)."""
        i = self._nd_info()
        return bool(i) and not i.get("neu")

    def _nd_befund_neu(self):
        if self._nd_info():
            self._nb_schritt(_nbs.ereignis_aus("Befund neu."), "Knopf Befund neu")

    def _nd_eol(self, text):
        """EOL mit bestehendem Befund → (weiter?, Text, Felder für „fertig“). None = kein bestehender Befund (Weg wie bisher).
        Nichts geändert → Auftrag zurück ohne Text; vidiert → nichts abgelegt, der Text bleibt stehen."""
        i = self._nd_info()
        if not i:
            return None
        e = _nd.eol(i, text)
        log(f"[CAS] EOL Nachdiktat: {e['aktion']}" + (f" ({e['korrektur']['art']})" if e.get("korrektur") else ""))
        if e["aktion"] == "gesperrt":
            self._kurzhinweis("⚠ " + e["hinweis"], 12000)
            return False, text, {}
        if e["aktion"] == "nichts":
            nr = self._cas.nr
            try:
                self._cas_kanal.antworten(self._cas, "abgebrochen", grund="ohne_aenderung")
            except OSError:
                log_exception("[CAS] Rückgabe ohne Änderung nicht gemeldet")
            self._job.ereignis("eol")
            self._cas_beenden()
            self._felder_leeren()
            self._bestaetigung_zeigen(f"✓  {nr}: nichts geändert – der Befund bleibt, wie er ist")
            self._nach_cas_minimieren()
            return False, text, {}
        if e.get("hinweis"):
            self._nd_nachricht = e["hinweis"]
        return True, e["text"], ({"korrektur": e["korrektur"]} if e["aktion"] == "korrektur" else {})

    def _nb_vorbefund_nachgekommen(self, a, vb):
        """kaiscribe-rh58-mammo-vb-fehlt-n1 (RH58/RH74 18.12.2026, Georg: „kein Vorbefund übernommen“, obwohl Vorschlag und
        Mammo-Maske ihn hatten): Kontext der Brücke kam NACH den Leistungen – Gerüst und Nur-Befund-Sitzung waren schon
        ohne Vorbefund gebaut. Jetzt: Vorbefund in die Sitzung (alle Untersuchungsarten: „unverändert“, Datum), Gerüst mit
        Vorbefund neu (Mammo §14: Vorbefund wörtlich + rote Prüfzeile) und – solange nicht von Hand geändert – neu zeigen."""
        s = getattr(self, "_nb", None)
        if s is None or a is None or str(getattr(s, "nr", "")) != str(getattr(a, "nr", "")) or s.vorbefund:
            return False
        intern_neu = None
        try:
            mammo = bool(getattr(self, "_nb_fall_an", False)) and _ng.mammo_an(getattr(a, "benutzer", ""))
            cas = self._cas_hinweis_fuer_lauf()
            if mammo and cas is not None and _ng.mammo_auftrag(cas):
                ibl = self._ibl_fuer_lauf()
                ctx = _pipeline_kontext(cas, ibl, a)
                ctx.log = log
                g = _ng.geruest(list(a.leistungen or []), RADIOLOGY_TEMPLATES, ctx,
                                self._ibl_bausteine() if ibl else None, mammo=True)
                if g is not None and g.intern.strip():
                    intern_neu = g.intern
                    self._normal_geruest = (a.auftrag_id, g)
        except Exception:
            log_exception("[NURBEFUND] Gerüst mit Vorbefund nicht gebaut")
        ruhe = self._job.zustand in (_js.READY, _js.ERROR) and not getattr(self, "_erg_offen", 0)
        unberuehrt = not s.ereignisse and not s.basis
        try:
            st = s.vorbefund_nachtragen(vb, intern_neu, self.result_text.get("1.0", "end-1c") if ruhe else None)
        except Exception:
            log_exception("[NURBEFUND] Vorbefund nicht nachgetragen")
            return False
        log(f"[NURBEFUND] {a.nr}: Vorbefund {vb.get('nr')} nachgekommen – Sitzung ergänzt"
            + (", Gerüst neu" if intern_neu and s.intern == intern_neu else "")
            + (", Feld neu" if st is not None else (", Feld später (Aufnahme läuft)" if not ruhe else "")))
        if st is not None:
            self._nb_anwenden(st, schritt=False)
            if unberuehrt:
                self._ibl_geruest_text = self.result_text.get("1.0", "end-1c")
                self._live_letzter = self._stand_ks = self._ibl_geruest_text
                if getattr(self, "_stand_erst_geruest", False):
                    self._stand_erst = self._ibl_geruest_text
            self._kurzhinweis("Vorbefund nachgekommen – im Befund eingearbeitet (bitte prüfen)", 6000)
        return True

    def _nb_senf(self):
        try:
            return self._kp_senf_daten()
        except Exception:
            return None

    # ── kaiscribe-seite-aus-plaza-bild-n1 (Peter + Georg 22.12.2026): Seite aus dem R/L-Marker der Plaza-Bilder ──
    def _senf_bild(self):
        """Zuletzt gelesene Senf-Ablage im Rohzustand: die Seitenmarker stehen schon drin, solange der Senf noch läuft."""
        d = getattr(getattr(self, "_senf", None), "daten", None)
        return d if isinstance(d, dict) else None

    # ── kaiscribe-rho-immer-automatisch-n1 (Georg 31.12.2026): Rho-Schlussbefund von selbst ──
    def _rho_sehen(self, text):
        """Stand der Rho-Text einmal im Feld, gilt er ab EOL als erledigt (Merkdatei) – auch wenn der Arzt ihn gestrichen hat."""
        a = getattr(self, "_cas", None)
        if a is not None and _ra.br.RHO_TITEL in (text or ""):
            self._rho_gezeigt = a.nr

    def _rho_nachgekommen(self):
        """Rho-Bericht kommt nach dem Öffnen (Nur Befund), Befund noch unberührt → Gerüst einmal neu zeigen. Sonst zählt er
        ab dem nächsten Abschnitt; Kompakt baut seinen Vorschlag selbst neu (_kp_senf_neu)."""
        try:
            a, s, d = getattr(self, "_cas", None), getattr(self, "_nb", None), self._nb_senf()
            if a is None or s is None or d is None or getattr(self, "_kompakt", False) or str(getattr(s, "nr", "")) != str(a.nr) \
                    or _ra.score_fuer(d, s.cas) is None or _ra.beleg(s.senf) is not None or getattr(s, "bestand", None) is not None \
                    or self._job.zustand not in (_js.READY, _js.ERROR) or getattr(self, "_erg_offen", 0):
                return
            if s.ereignisse or s.basis or getattr(self, "_nb_warten", None) \
                    or s.hand_geaendert(self.result_text.get("1.0", "end-1c")):
                return
            alt, s.senf = (s.stand.text if s.stand is not None else ""), d
            st = s.start()
            if st.text != alt:
                self._nb_anwenden(st, schritt=False)
                self._ibl_geruest_text = self.result_text.get("1.0", "end-1c")
                self._live_letzter = self._stand_ks = self._ibl_geruest_text
                if getattr(self, "_stand_erst_geruest", False):
                    self._stand_erst = self._ibl_geruest_text
                log(f"[RHO] {a.nr}: Rho-Bericht nachgekommen – Schlussbefund eingesetzt")
        except Exception:
            log_exception("[RHO] nachgekommener Bericht nicht übernommen – der Formatierer ergänzt ihn")

    def _senf_bild_neu(self):
        """Seitenmarker (neu) in der Ablage und Befund noch unberührt → Vorschlag/Gerüst einmal neu zeigen. Sonst nichts:
        ab dem nächsten Abschnitt zählen sie ohnehin. KaiScribe wartet nie darauf."""
        a, d = getattr(self, "_cas", None), self._senf_bild()
        try:
            if a is None or d is None or _sr.modus(getattr(a, "benutzer", "")) != _sr.BILD:
                return
            seiten = _sr.bild_seiten(d)
            if not seiten or (a.nr, seiten) == getattr(self, "_senf_bild_stand", None):
                return
            if self._job.zustand not in (_js.READY, _js.ERROR) or getattr(self, "_erg_offen", 0):
                return                               # Aufnahme/Abschnitt läuft: beim nächsten Lesen bzw. Abschnitt
            if getattr(self, "_kompakt", False):
                self._senf_bild_stand = (a.nr, seiten)
                if self._kp_unberuehrt():
                    self._kp_vorschlag_pruefen("Seite im Bild")
                return
            s = getattr(self, "_nb", None)
            if s is None or str(getattr(s, "nr", "")) != str(a.nr):
                return                               # Gerüst steht noch nicht: _nb_geruest nimmt die Marker selbst mit
            self._senf_bild_stand = (a.nr, seiten)
            s.bild = d
            feld = self.result_text.get("1.0", "end-1c")
            if s.ereignisse or s.basis or getattr(self, "_nb_warten", None) or s.hand_geaendert(feld):
                return
            alt = s.stand.text if s.stand is not None else ""
            st = s.start()
            if st.text != alt:
                self._nb_anwenden(st, schritt=False)
                self._ibl_geruest_text = self.result_text.get("1.0", "end-1c")
                self._live_letzter = self._stand_ks = self._ibl_geruest_text
                if getattr(self, "_stand_erst_geruest", False):
                    self._stand_erst = self._ibl_geruest_text
                log(f"[SEITE] {a.nr}: Seitenmarker nachgekommen – Gerüst neu gezeigt")
        except Exception:
            log_exception("[SEITE] Seitenmarker nicht übernommen – wie bisher")

    def _nb_ende(self):
        """Auftrag zu Ende (EOL/Abbrechen): Sitzung weg, Ansicht bleibt bis zum nächsten Fall."""
        self._nb, self._nb_warten, self._nb_lauf = None, [], False
        self._nb_kopf_aktualisieren()
        self.after(0, self._nb_startansicht)   # kaiscribe-startansicht-n1: nach DEXA (alte Ansicht), sobald die Felder leer sind

    # ── kaiscribe-startansicht-n1 (Georg 01.01.2027 „Warum schaut das Fenster am Anfang … eigentlich immer so aus?“): vor dem
    # ersten Fall und nach EOL ohne nächsten Fall schon die Nur-Befund-Ansicht, leeres Feld „Bitte Fall wählen“ (≡ Übung).
    # Aufnahme/INS/EOL ohne Fall = nur der Hinweis; Diktieren ohne Patient bleibt über ⋯ (alte Ansicht bis zum nächsten Fall).
    def _nb_ohne_fall(self):
        """Nur-Befund-Ansicht ohne CAS-Auftrag? (WAV-Ablauf der Abnahme: nie)"""
        return bool(getattr(self, "_nb_ansicht", False) and getattr(self, "_nb_widgets", True)
                    and getattr(self, "_cas", None) is None and not getattr(self, "_kompakt", False) and not wav_modus())

    def _nb_ohne_fall_gemeldet(self):
        if not self._nb_ohne_fall():
            return False
        self._kurzhinweis(_nbs.OHNE_FALL + " (Diktieren ohne Patient: ⋯ links)", 6000)
        return True

    def _nb_letzter(self):
        """Kürzel des zuletzt an diesem PC (Windows-Benutzer) diktierenden Arztes."""
        return str(einstellung_lesen("kp_letzter_benutzer", "") or "").strip().lower()

    def _nb_start(self):
        """Programmstart (auch minimiert wartend): Ansicht des zuletzt diktierenden Arztes. Der zentrale Schalter liegt auf X:
        → im Hintergrund lesen, das Fenster wartet nie darauf."""
        kz = self._nb_letzter()
        if not kz or wav_modus() or (os.environ.get("RAKSCRIBE_SELFTEST") and os.environ.get("KAISCRIBE_NB_START") != "1"):
            return

        def lauf():
            if self._nb_fuer(_types.SimpleNamespace(benutzer=kz)):
                self.after(0, self._nb_startansicht, True)
        threading.Thread(target=lauf, daemon=True).start()

    def _nb_startansicht(self, geprueft=False):
        """Kein Fall offen, nichts läuft, beide Felder leer, Arzt mit Nur Befund → leere Nur-Befund-Ansicht."""
        if getattr(self, "_nb_ansicht", False) or not getattr(self, "_nb_widgets", True) or getattr(self, "_cas", None) is not None \
                or getattr(self, "_kompakt", False) or getattr(self, "_nb_frei", False) or getattr(self, "_nb_aus_lokal", False) \
                or self._job.zustand in (_js.RECORDING, _js.PAUSED, _js.PROCESSING) or any(t.strip() for t in self._beide_felder()):
            return False
        if not geprueft and not self._nb_fuer(_types.SimpleNamespace(benutzer=self._nb_letzter())):
            return False
        self._nb_layout(True)
        return True

    def _nb_ohne_patient(self):
        """⋯ → „Diktieren ohne Patient“: alte Ansicht wie bisher, bis zum nächsten CAS-Fall (nicht gemerkt)."""
        if not self._nb_ohne_fall():
            return
        self._nb_frei = True
        self._nb_layout(False)
        self._kurzhinweis("Diktieren ohne Patient: Diktat links, Befund rechts – gilt bis zum nächsten Fall", 8000)

    def _nb_leer_zeigen(self):
        """„Bitte Fall wählen“ im leeren Befundfeld – eigenes Schild, nie Text im Feld (ginge sonst mit EOL hinaus)."""
        lbl = getattr(self, "nb_leer_label", None)
        if lbl is None:
            return
        zeigen = self._nb_ohne_fall() and not self.result_text.get("1.0", "end-1c").strip()
        if zeigen != getattr(self, "_nb_leer_da", False):
            self._nb_leer_da = zeigen
            if zeigen:
                lbl.place(relx=0.5, rely=0.35, anchor="center")
            else:
                lbl.place_forget()

    # ── Anzeige ──
    def _nb_anwenden(self, st, schritt=True, vorschau=False):
        """Stand ins Befundfeld (Ergebnis wie immer lückenlos nummeriert), Marken, Hinweise, Ziel/Fertig/Meldung."""
        s = self._nb
        anzeige = st.text
        self._rho_sehen(anzeige)
        kompakt = self._kp_kette_aktiv()
        try:
            if kompakt:       # kp-evolution-kompakt-n1: Kompakt-Feld (nummeriert, eine Leerzeile zwischen Untersuchungen)
                anzeige = _kp.kette_anzeige(anzeige)
            with self._nb_ort():
                edits = [] if st.nachdiktat and not st.nachdiktat.get("neu") else br.nummern_edits(anzeige, None)
            if edits:
                anzeige = br.edits_anwenden(anzeige, edits)
        except Exception:
            log_exception("[NURBEFUND] Nummern")
        vorher = self.result_text.get("1.0", "end-1c")
        gesichert = self._markierung_sichern() if (s is not None and s.marke) else None
        if anzeige != vorher:
            self.result_text.delete("1.0", "end")
            self.result_text.insert("1.0", anzeige)
            if schritt and not vorschau:
                self._rueck = vorher
        self._markierung_wiederherstellen(gesichert)
        self._nummern_stand = anzeige
        if s is not None:
            s.letzter = anzeige
        self._nb_marken(st, anzeige)
        if kompakt:
            self._kp_senf_markieren()     # unverändert übernommene Vorschlag-Zeilen behalten ihre Farbe
        if vorschau:
            return
        if s is not None:
            s.vorschau_da = False
            s.cursor_angezeigt(anzeige)       # dieselbe Stelle im neuen Text (Nummern, KI-Ergebnis)
        self._befund_wartet, self._gesendet = True, False
        self._cas_hinweise_zeigen(list(st.hinweise or []))
        if s is not None:
            neu = s.ziel_aus_stand(st)
            if neu and not self._nb_schreibraum_an():
                s.ziel = s.ziel_start = _nbf.ZIEL_VIDIERLISTE   # Umschalter aus: Sprachbefehl wirkungslos
                log(f"[NURBEFUND] Ziel {neu} (Sprache) ignoriert – SCHREIBRAUM aus, bleibt Vidierliste")
            elif neu:
                self._nb_ziel_merken(neu, "Sprache")
            if s.fertig_neu(st):
                log("[NURBEFUND] „Fertig“ diktiert – EOL vorgemerkt")
        m = (st.meldungen or [])[-1:] if schritt else []
        if m:
            self._kurzhinweis(str(m[0]), 6000)
        self._nb_kopf_aktualisieren()

    def _nb_marken(self, st, anzeige):
        tb = getattr(self.result_text, "_textbox", None)
        if tb is None:
            return
        try:
            for t in ("nb_grau", "nb_diktiert", "nb_gekoppelt", "nb_standard", "nb_rot", "geruest_grau",
                      "geruest_diktiert"):
                tb.tag_remove(t, "1.0", "end")
            for tag, bereiche in _nbs.marken(st, st.text).items():
                for a_, e_ in bereiche:
                    stueck = st.text[a_:e_]
                    if anzeige is not st.text and anzeige[a_:e_] != stueck:   # Nummern davor verschieben die Stelle
                        i = anzeige.find(stueck, max(0, a_ - 8))
                        if i < 0:
                            continue
                        a_, e_ = i, i + len(stueck)
                    tb.tag_add(tag, _ng.tk_index(anzeige, a_), _ng.tk_index(anzeige, e_))
        except Exception:
            log_exception("[NURBEFUND] Marken")
        self._nb_pruef_x(tb, anzeige)

    def _nb_pruef_x(self, tb, anzeige):
        """kaiscribe-senf-korrigieren-pruefzeile-n1 (Georg 20.12.2026 „Wie wäre die Prüfung entfernbar?“): Klick auf das ⚠
        einer roten Prüfzeile = „erledigt“ (Ereignis pruef_weg, wie „Prüfzeile weg“ – Rückgängig holt sie zurück)."""
        try:
            tb.tag_remove("nb_rot_x", "1.0", "end")
            pos = 0
            for z in anzeige.split("\n"):
                i = z.find("⚠")
                if i >= 0 and not z[:i].strip():
                    tb.tag_add("nb_rot_x", _ng.tk_index(anzeige, pos + i), _ng.tk_index(anzeige, pos + i + 1))
                pos += len(z) + 1
            if not getattr(self, "_nb_pruef_x_gebunden", False):
                tb.tag_configure("nb_rot_x", underline=True)
                tb.tag_bind("nb_rot_x", "<Button-1>", self._nb_pruef_klick)
                tb.tag_bind("nb_rot_x", "<Enter>", lambda _e: (tb.configure(cursor="hand2"), self._kurzhinweis(
                    "Klick auf ⚠ = Prüfzeile erledigt (weg aus dem Befund) · „Prüfzeile weg“ geht auch gesprochen", 4000)))
                tb.tag_bind("nb_rot_x", "<Leave>", lambda _e: tb.configure(cursor="xterm"))
                self._nb_pruef_x_gebunden = True
        except Exception:
            log_exception("[NURBEFUND] Prüfzeile-×")

    def _nb_pruef_klick(self, event=None):
        s = self._nb if self._nb_aktiv() else None
        tb = getattr(self.result_text, "_textbox", None)
        if s is None or tb is None:
            return None
        try:
            zeile = tb.get(f"@{event.x},{event.y} linestart", f"@{event.x},{event.y} lineend").strip() if event is not None else ""
        except Exception:
            zeile = ""
        if not zeile.startswith("⚠"):
            return None
        log("[NURBEFUND] Prüfzeile per Klick erledigt")
        self._nb_schritt({"art": "pruef_weg", "zeile": zeile, "text": ""}, "Klick ⚠")
        return "break"

    # ── Ereignisse ──
    def _nb_marke_festhalten(self):
        """Record/Weiter: Markierung im Befund festhalten (§5) – Klick/Pause danach ändern sie nicht mehr."""
        s = self._nb
        if s is None:
            return
        try:
            m = self._markierung()
        except Exception:
            m = None
        if m is not None:
            s.marke = _nbs.marke_aus(self.result_text.get("1.0", "end-1c"), m[0], m[1])
            if s.marke:
                log(f"[NURBEFUND] Markierung ({len(s.marke['alt'])} Zeichen) wird überdiktiert")
                self._kurzhinweis(f"Ersetzt markierten Text ({len(s.marke['alt'])} Zeichen)", 5000)

    def _nb_schritt(self, ev, wodurch=""):
        """Ereignis einarbeiten (UI-Thread). Läuft noch ein Abschnitt → hinten anstellen (Reihenfolge bleibt)."""
        s = self._nb
        if s is None:
            return None
        if getattr(self, "_erg_offen", 0):
            self._nb_warten = list(getattr(self, "_nb_warten", []) or []) + [(ev, wodurch)]
            self._nb_kopf_aktualisieren()
            return None
        s.senf, s.bild = self._nb_senf() or s.senf, self._senf_bild() or s.bild
        feld = self.result_text.get("1.0", "end-1c")
        if s.hand_geaendert(feld):
            log("[NURBEFUND] Befundfeld von Hand geändert – das ist ab jetzt die Grundlage")
        st = s.ereignis(ev, feld)
        log(f"[NURBEFUND] eingearbeitet ({wodurch or ev.get('art')}): {len(s.ereignisse)} Ereignis(se), "
            f"{st.saetze} Satz/Sätze, {st.befehle} Befehl(e), rot {len(st.rot)}")
        if ev.get("art") == "ersetzen":
            try:
                self._markierung_setzen(0, 0)
            except Exception:
                pass
        self._nb_anwenden(st)
        self._nb_cursor_zeigen()
        self._nb_beschreiben(st)
        return st

    def _nb_cursor_zeigen(self):
        """Befund aus der Vidierliste: der Cursor steht sichtbar hinter dem eben Eingefügten, das nächste Diktat geht dort weiter."""
        s = self._nb
        if s is None or s.cursor is None or not self._nd_wortgleich():
            return
        try:
            tb = self.result_text._textbox
            i = _ng.tk_index(s.cursor["text"], s.cursor["pos"])
            tb.mark_set("insert", i)
            tb.see(i)
        except Exception:
            log_exception("[NURBEFUND] Cursor")

    def _nb_beschreiben(self, st):
        """kaiscribe-diagnose-beschreibung-n1 (Georg 16.12.2026 „Wir sagen diagnose und du beschreibst“): fehlt zu einer
        diktierten Diagnose die Beschreibung, holt ein Hintergrund-Faden sie bei Claude (maskiert, KI_GEN-Weiche wie der
        klassische Weg, zweiter Versuch, sonst ohne KI → Hinweisleiste) und setzt sie ein, wenn inzwischen nichts
        geändert wurde. EOL wartet darauf (wie auf einen offenen Abschnitt)."""
        s = self._nb
        if s is None or st is None or not getattr(st, "prompts", None):
            return
        weiche = KI_GEN
        evs = s.ereignisse
        lauf_nr = s.ki_beginnt(st)
        if s.ganz:       # Diktieren und EOL hängen nie an der KI: nach der Frist gilt der Befund, der schon dasteht
            self.after(int(max(0.0, s.ki_bis - time.monotonic()) * 1000) + 50, lambda: self._nb_frist_um(s, lauf_nr))
        else:
            self._kurzhinweis("Beschreibung zur Diagnose wird ergänzt …", 6000)

        beginn = time.monotonic()

        def kein_gemini(_p, _s=None):
            raise _nbs.KeineKI("kein Gemini")            # Peter 23.11.2026 (ohne-gemini): nie Gemini-Rückfall → ohne KI

        def modell(prompt, system, p=None):
            if weiche is None or weiche.anbieter != "anthropic" or getattr(weiche, "sender", None) is None:
                raise _nbs.KeineKI("kein Claude")       # Gemini-Handschalter / kein Schlüssel: nie Gemini → ohne KI
            if p and p.get("ganz"):                     # kaiscribe-ganzes-diktat-n1: eigenes Modell/Denktiefe, kurze Frist
                return weiche(prompt, system, rolle="beschreibung", gemini=kein_gemini, modell=p.get("modell"),
                              effort=p.get("effort"), frist=60 if s.ganz else 20)
            return weiche(prompt, system, rolle="beschreibung", gemini=kein_gemini)

        def lauf():
            try:
                st2 = s.beschreiben(st, modell)
            except Exception:
                log_exception("[NURBEFUND] Beschreibung")
                st2 = None
            self.after(0, lambda: fertig(st2))

        def fertig(st2):
            s.ki_fertig(lauf_nr)
            if s.ganz and self._nb is s and (st2 is None or s.marke):
                pass         # inzwischen weiter diktiert (jüngerer Lauf übernimmt) bzw. Überdiktieren läuft (→ _nb_nachholen)
            elif st2 is not None and self._nb is s:
                neu = s.beschreibung_uebernehmen(st2, evs, self.result_text.get("1.0", "end-1c"))
                if neu is not None:
                    weg = (getattr(neu, "ganzes_diktat", None) or {}).get("weg")
                    log(f"[NURBEFUND] ganzes Diktat: {weg} nach {time.monotonic() - beginn:.1f} s, {len(s.ereignisse)} Ereignis(se)"
                        if s.ganz else f"[NURBEFUND] Beschreibung: {len(getattr(neu, 'beschrieben', []) or [])} Satz/Sätze ergänzt")
                    self._nb_anwenden(neu, schritt=True)
                else:
                    log("[NURBEFUND] Beschreibung verworfen – inzwischen weiter diktiert/von Hand geändert")
            if self._nb is s and not getattr(self, "_erg_offen", 0) and self._job.zustand in (_js.READY, _js.ERROR):
                self._nb_nach_aufnahme()
            self._nb_kopf_aktualisieren()

        threading.Thread(target=lauf, daemon=True).start()

    def _nb_frist_um(self, s, lauf_nr):
        """KI-Frist um: vorgemerkte EOL geht mit dem Befund, der dasteht (+ Prüfzeile); sonst kommt das Ergebnis nach."""
        if self._nb is not s or s._ki_lauf is not lauf_nr:
            return
        log("[NURBEFUND] ganzes Diktat: Frist um – der bisherige Befund gilt, Ergebnis kommt nach")
        self._nb_nach_aufnahme()

    def _nb_nachholen(self, s):
        """Der Stand wartet noch auf die KI, aber kein Lauf ist unterwegs (Antwort kam während des Überdiktierens)."""
        if s.ganz and s.ereignisse and not s.ki_laeuft() and not s.marke and s.nachgeholt is not s.ereignisse \
                and (getattr(s.stand, "ganzes_diktat", None) or {}).get("weg") == "wartet" \
                and not s.hand_geaendert(self.result_text.get("1.0", "end-1c")):
            s.nachgeholt = s.ereignisse
            self._nb_beschreiben(s.stand)

    def _nb_warten_abarbeiten(self):
        while getattr(self, "_nb_warten", None) and not getattr(self, "_erg_offen", 0) and self._nb is not None:
            ev, wodurch = self._nb_warten.pop(0)
            self._nb_schritt(ev, wodurch)

    def _nb_leiste(self, ereignis):
        """Leisten-Klick = derselbe Sprachbefehl (ein Weg für Klick und Sprache)."""
        if ereignis == "fertig":
            return self.befund_fertig()
        s = self._nb
        if self._nb_ohne_fall_gemeldet():
            return None
        if s is None or not self._nb_aktiv():
            self._kurzhinweis("Nur Befund: für diesen Fall nicht aktiv (alte Ansicht)")
            return None
        feld = self.result_text.get("1.0", "end-1c")
        try:
            pos = self._offset("insert")
        except Exception:
            pos = 0
        text = _nbs.leisten_text(ereignis, s.stand.saetze if s.stand is not None else 0,
                                 _nbs.titel_am_cursor(feld, pos))
        if not text:
            self._kurzhinweis("Nicht durchgeführt: erst in den Abschnitt klicken" if ereignis == "nicht_durchgefuehrt"
                              else "Nicht anwendbar")
            return None
        log(f"[NURBEFUND] Leiste: {ereignis}")
        s.cursor = None                       # Befehl gilt dem ganzen Befund (≡ App.tsx nbLeiste)
        return self._nb_schritt(_nbs.ereignis_aus(text), "Leiste " + ereignis)

    def _nb_abschnitt_fertig(self, job, text):
        """Abschnitt erkannt (Pause/Stopp, UI-Thread): einarbeiten. Fehler beim Rechnen → Ausnahme (Aufrufer fügt den
        Abschnitt dann wörtlich ein, nichts geht verloren)."""
        s = self._nb
        st, alt = None, False
        druck = False
        gesagt = text
        if text and s is not None:
            text = self._hermes_heraus(s, text)
            job["nb_rest"] = text                # geht beim Einarbeiten etwas schief: nur der Befundteil wird wörtlich angehängt
            rest, alt = _nbs.alte_ansicht_heraus(text)
            if alt and self._kp_kette_aktiv():   # kp-evolution-kompakt-n1: Kompakt kennt keine „alte Ansicht“ (⋯ → Vollansicht)
                rest, alt = text, False
            if self._druck_an():
                rest, druck = _nbs.vorschau_heraus(rest)
            if rest.strip():
                s.senf, s.bild = self._nb_senf() or s.senf, self._senf_bild() or s.bild
                feld = self.result_text.get("1.0", "end-1c")
                ton = {"ton": [round(job["s"] / self.samplerate, 3), round(job["e"] / self.samplerate, 3)]}
                st = s.ereignis(_nbs.ereignis_aus(rest.strip(), job.get("marke"), ton), feld)
        # ab hier keine Ausnahme mehr möglich, die den Abschnitt verlieren könnte
        notiz = bool(s is not None and (s.hermes_neu or gesagt and not text))
        if st is None:
            self._nb_vorschau_weg()              # reine Notiz: der Befund steht wieder da wie vor dem Abschnitt
        self._erg_offen = max(0, getattr(self, "_erg_offen", 0) - 1)
        self._erg_jobs = [j for j in getattr(self, "_erg_jobs", []) if j is not job]
        if text:
            try:
                alt_links = self.transcript_text.get("1.0", "end-1c").strip()
                self.transcript_text.delete("1.0", "end")
                self.transcript_text.insert("1.0", (alt_links + " " + text).strip())
            except Exception:
                pass
            self._nb_diktat = (getattr(self, "_nb_diktat", "") + " " + text).strip()
            self._nb_protokolliert = False
        if st is not None:
            if job.get("marke"):
                try:
                    self._markierung_setzen(0, 0)
                except Exception:
                    pass
            log(f"[NURBEFUND] Abschnitt eingearbeitet ({(job['e'] - job['s']) / self.samplerate:.1f} s): "
                f"{len(s.ereignisse)} Ereignis(se), rot {len(st.rot)}" + (" – Markierung ersetzt" if job.get("marke") else ""))
            self._nb_anwenden(st)
            self._nb_cursor_zeigen()
            self._nb_beschreiben(st)
        elif notiz:
            log("[NURBEFUND] Abschnitt war nur eine Notiz an Hermes")
        elif text and not alt and not druck:
            log("[NURBEFUND] Abschnitt ohne Befundtext")
        elif not job["leer"] and not text:
            log("[NURBEFUND] Abschnitt nicht erkannt – nichts eingearbeitet (Aufnahme bleibt erhalten)")
            self._kurzhinweis("⚠ Abschnitt nicht erkannt – bitte noch einmal diktieren", 10000)
        self._hermes_ablegen(s)
        if alt:
            self._nb_alte_ansicht("Sprache")
        self._nb_warten_abarbeiten()
        if druck:
            self._druck_wunsch = True
        if getattr(self, "_druck_wunsch", False) and not getattr(self, "_erg_offen", 0) and not alt:
            self._druck_wunsch = False
            self.after(10, lambda: self._druck_vorschau("Sprache"))
        if job["fertig"]:
            if getattr(self, "_erg_offen", 0):
                return
            self._einfuegen_ziel = self._einbau = None
            self._ziel_text = ""
            self._nb_lauf = False
            self._nb_lauf_protokoll()
            self._lauf_fertig(job["gen"])
            self._nb_nach_aufnahme()
            return
        if self._status_raw == "PAUSED":
            self.update_status("PAUSED", "recording")
        self._nb_kopf_aktualisieren()

    def _nb_nach_aufnahme(self):
        """Aufnahme zu, alles eingearbeitet: vorgemerkte EOL ausführen, Wunsch „alte Ansicht“ umsetzen."""
        s = self._nb
        if getattr(self, "_nb_alt_wunsch", False):
            self._nb_alt_umsetzen()
            return
        if s is not None and self._job.zustand in (_js.READY, _js.ERROR) and not getattr(self, "_erg_offen", 0):
            self._nb_nachholen(s)
        if s is not None and self._job.zustand in (_js.READY, _js.ERROR) and not getattr(self, "_erg_offen", 0) \
                and not s.ki_wartet(self.result_text.get("1.0", "end-1c")) and s.eol.eingearbeitet(0):
            log("[NURBEFUND] alles eingearbeitet – vorgemerkte EOL wird ausgeführt")
            self.after(50, self.befund_fertig)
        self._nb_kopf_aktualisieren()

    def _nb_lauf_protokoll(self, warten=0.0):
        """Lauf-Datei wie nach jedem Befund (heute-schon-diktiert-Warnung, Nachvollzug) – ohne Modell."""
        self._nb_protokolliert = True
        try:
            feld = self.result_text.get("1.0", "end-1c")
            erg = _types.SimpleNamespace(raw=getattr(self, "_nb_diktat", ""), report=feld, vorlagen=[], ibl=None)
            self._cas_nachvollzug = _cas.nachvollzug(getattr(self, "_nb_diktat", ""), "", "nur_befund (ohne Modell)" if not (self._nb is not None and self._nb.ganz)
                                                     else "nur_befund (ganzes Diktat: " + str((getattr(self._nb.stand, "ganzes_diktat", None)
                                                                                              or {}).get("weg") or "-") + ")",
                                                     "", "", _vorlagen_stand(), [], [], 0, app_version())
            self._lauf_protokollieren(erg, getattr(self, "_nb_diktat", ""), None, maske="nur_befund", warten=warten)
        except Exception:
            log_exception("[NURBEFUND] Lauf-Protokoll")
        self._nb_tagesliste(warten=warten)

    def _nb_tagesliste(self, warten=0.0):
        """kaiscribe-besprochenes-bauen-n3 (§9, Georg 12.12.2026): „Unverändert zur Voruntersuchung“ – alter Wortlaut →
        Standard dieses Falls maskiert in die Tagesdatei auf X: (tagesliste_ordi, Schalter tagesliste_ordi rg an/kp aus),
        im Hintergrund; nie Befundtext, Nr oder Namen ins Log."""
        try:
            s = getattr(self, "_nb", None)
            st = getattr(s, "stand", None) if s is not None else None
            paare = [list(x) for x in (getattr(st, "standardisiert", None) or [])]
            a = getattr(self, "_cas", None)
            kz = getattr(a, "benutzer", "") if a is not None else ""
            if not paare or not _tlo.an(kz):
                return
            nr = getattr(a, "nr", "") if a is not None else ""
            namen = list(getattr(KI_GEN, "namen", []) or [])
            ordner = _umzug.x_pfad(_tlo.ORDNER_STANDARD)
            rechner = os.environ.get("COMPUTERNAME", "")
        except Exception:
            log_exception("[TAGESLISTE] vorbereiten")
            return

        def schreiben():
            try:
                if _tlo.sammeln(ordner, kz, nr, paare, namen=namen, rechner=rechner):
                    log(f"[TAGESLISTE] {len(paare)} Wortlaut(e) gesammelt")
            except Exception as e:
                log(f"[TAGESLISTE] nicht geschrieben ({type(e).__name__})")
        t = threading.Thread(target=schreiben, daemon=True)
        t.start()
        if warten:
            t.join(warten)

    def _nb_lauf_beim_schliessen(self, warten=3.0):
        """kaiscribe-rh59-punkt-senf-kopplung-n1-herkunft (17.12.2026): RH59 16.12. – Abschnitt mit Pause eingearbeitet, dann
        Fenster zu (ohne Stopp/EOL) → keine Lauf-Datei, STT-Rohtext nicht nachlesbar. Jetzt: eingearbeitetes, noch nicht
        protokolliertes Nur-Befund-Diktat beim Schließen/Abbrechen schreiben (Fenster zu: höchstens 3 s warten)."""
        try:
            if getattr(self, "_nb_diktat", "") and not getattr(self, "_nb_protokolliert", False):
                log("[NURBEFUND] Auftrag zu ohne Stopp – Lauf-Protokoll wird geschrieben")
                self._nb_lauf_protokoll(warten=warten)
            if getattr(getattr(self, "_nb", None), "hermes", None):
                self._hermes_nachreichen(warten=min(warten, 2.0))
        except Exception:
            log_exception("[NURBEFUND] Lauf-Protokoll beim Schließen")

    # ── kaiscribe-notiz-hermes-n1 (Georg 01.01.2027): „Notiz an Hermes: …“ ──
    def _hermes_heraus(self, s, text):
        """Notiz aus einem Abschnitt nehmen (vor jedem Einarbeiten) → Befundteil; abgelegt wird gleich danach."""
        if s is None or not text:
            return text
        try:
            e = s.hermes_trennen(text)
        except Exception:
            log_exception("[HERMES] Notiz trennen – Text bleibt im Befund")
            return text
        s.hermes_hinweise = list(e["hinweise"])
        s.hermes_neu += [{"id": _nh.kennung(), "text": n} for n in e["notizen"]]
        if e["leer"]:
            s.hermes_hinweise.append("Notiz an Hermes war leer – nichts gespeichert")
        return e["rest"]

    def _hermes_ordner(self):
        """→ (Ablage auf X:, lokaler Puffer); Selbsttest ohne eigenen Ordner: (None, None)."""
        ziel = self._nb_datei("KAISCRIBE_NOTIZEN_HERMES", "notizen_hermes", _nh.ORDNER_STANDARD)
        if os.environ.get("RAKSCRIBE_SELFTEST"):
            return (ziel, ziel + "_puffer") if ziel and ziel != "aus" else (None, None)
        return ziel if ziel and ziel != "aus" else None, os.path.join(USER_KEY_DIR, "notizen_hermes")

    def _hermes_ablegen(self, s):
        """Neue Notizen sofort lokal sichern und anzeigen, dann im Hintergrund nach X: – auch ohne EOL."""
        if s is None or not s.hermes_neu:
            if s is not None and s.hermes_hinweise:
                self._nb_unten_zeigen()
            return
        neu, s.hermes_neu = s.hermes_neu, []
        a = getattr(self, "_cas", None)
        gut = True
        for n in neu:
            try:
                n["e"] = _nh.eintrag(n["text"], s.kuerzel, "ordi", s.nr, self.result_text.get("1.0", "end-1c"),
                                     [str((x or {}).get("text") or "") for x in s.leistungen or getattr(a, "leistungen", None) or []],
                                     app_version(), os.environ.get("COMPUTERNAME", ""), id_=n["id"])
                gut = self._hermes_sichern(n["e"]) and gut
            except Exception as e:                # nie Inhalte ins Log
                gut = False
                log(f"[HERMES] Notiz nicht gesichert ({type(e).__name__})")
            s.hermes.append(n)
        log(f"[HERMES] {len(neu)} Notiz(en) gespeichert")
        self._kurzhinweis("Notiz an Hermes gespeichert – steht nicht im Befund" if gut
                          else "⚠ Notiz an Hermes konnte nicht gespeichert werden", 5000 if gut else 12000)
        self._nb_unten_zeigen()

    def _hermes_sichern(self, e):
        ziel, puffer = self._hermes_ordner()
        if puffer is None:
            return True                           # Selbsttest: nur Anzeige
        try:
            _nh.puffern(puffer, e)
        except OSError as x:                      # eigene Platte geht nicht: gleich nach X:
            log(f"[HERMES] Puffer nicht beschreibbar ({type(x).__name__}) – direkt ablegen")
            if not ziel or not _cas._laufwerk_da(ziel):
                return False
            _nh.schreiben(ziel, e)
            return True
        self._hermes_nachreichen()
        return True

    def _hermes_nachreichen(self, warten=0.0):
        """Puffer → X: im Hintergrund (nach jeder Notiz, beim Öffnen eines Falls, sonst alle 60 s, solange etwas offen ist)."""
        try:
            ziel, puffer = self._hermes_ordner()
            if puffer is None or not os.path.isdir(puffer):
                return
            t = getattr(self, "_hermes_faden", None)
            if t is None or not t.is_alive():
                def lauf():
                    with _HERMES_LOCK:
                        gut, offen = _nh.nachreichen(puffer, ziel, _cas._laufwerk_da)
                    if gut:
                        log(f"[HERMES] {gut} Notiz(en) abgelegt")
                    if offen:
                        log(f"[HERMES] {offen} Notiz(en) warten lokal (X: nicht erreichbar)")
                t = self._hermes_faden = threading.Thread(target=lauf, daemon=True)
                t.start()
            if warten:
                t.join(warten)
                return
            if getattr(self, "_hermes_uhr", None) is None:
                self._hermes_uhr = self.after(60000, self._hermes_runde)
        except Exception:
            log_exception("[HERMES] nachreichen")

    def _hermes_runde(self):
        self._hermes_uhr = None
        _ziel, puffer = self._hermes_ordner()
        if puffer and _nh.offen(puffer):
            self._hermes_nachreichen()

    def _hermes_doch(self, s, ev):
        """Knopf „doch in den Befund“: wie diktiert einarbeiten, Ablage vermerkt es."""
        n = next((x for x in s.hermes if x["id"] == ev["id"]), None)
        if n is None:
            return "break"
        s.hermes.remove(n)
        s.cursor = None
        self._nb_diktat = (getattr(self, "_nb_diktat", "") + " " + n["text"]).strip()
        self._nb_protokolliert = False
        self._nb_schritt(_nbs.ereignis_aus(n["text"]), "Notiz doch in den Befund")
        try:
            n["e"]["zurueckgeholt"] = time.strftime("%Y-%m-%dT%H:%M:%S")
            self._hermes_sichern(n["e"])
        except Exception as e:
            log(f"[HERMES] Vermerk nicht gesichert ({type(e).__name__})")
        self._nb_unten_zeigen()
        return "break"

    def _nb_vorschau_weg(self):
        """Steht noch eine Live-Vorschau da, der Abschnitt bringt aber nichts in den Befund: letzter echter Stand zurück."""
        s = self._nb
        if s is None or s.stand is None or not s.vorschau_da or s.hand_geaendert(self.result_text.get("1.0", "end-1c")):
            return
        s.vorschau_da = False
        self._nb_anwenden(s.stand, schritt=False, vorschau=True)

    def _nb_vorschau(self):
        """§2 Live während des Sprechens: laufender Abschnitt als Vorschau (nicht gemerkt), nur wenn nichts offen ist."""
        self._nb_vorschau_job = None
        s = self._nb
        if s is None or not getattr(self, "_nb_lauf", False) or self._job.zustand != _js.RECORDING \
                or getattr(self, "_erg_offen", 0):
            return
        try:
            live = getattr(self, "_live", {}) or {}
            k = max(live) if live else None
            t = " ".join(x for x in (live.get(k) or ["", ""]) if x).strip() if k is not None else ""
            if not t or t == getattr(self, "_nb_vorschau_text", ""):
                return
            self._nb_vorschau_text = t
            t = s.hermes_trennen(apply_misheard(t), vorlaeufig=True)["rest"]
            if not t.strip():
                return self._nb_vorschau_weg()
            st = s.vorschau(t, self.result_text.get("1.0", "end-1c"))
            if st is not None:
                self._nb_anwenden(st, schritt=False, vorschau=True)
                s.vorschau_da = True
        except Exception:
            log_exception("[NURBEFUND] Vorschau")

    def _nb_eol_abfangen(self):
        """EOL in Nur Befund: läuft die Aufnahme bzw. wird noch eingearbeitet → vormerken (Aufnahme wird beendet), sobald
        alles drin ist, automatisch. Nie EOL mit nicht eingearbeitetem Diktat. → True = EOL jetzt nicht senden."""
        s = self._nb if self._nb_aktiv() else None
        if s is None:
            return False
        z = self._job.zustand
        offen = getattr(self, "_erg_offen", 0) or len(getattr(self, "_nb_warten", []) or [])
        if not offen and z in (_js.READY, _js.ERROR) and s.ki_wartet(self.result_text.get("1.0", "end-1c")):
            jetzt = time.monotonic()
            if s.ganz and s.eol.vorgemerkt and jetzt - getattr(self, "_nb_eol_seit", jetzt) >= 1.5:
                log("[NURBEFUND] zweites EOL – Befund geht so, wie er dasteht (KI noch nicht fertig, Prüfzeile)")
                s.eol.vorgemerkt = False
                return False
            if s.ganz and not s.eol.vorgemerkt:
                self._nb_eol_seit = jetzt
                s.eol.vorgemerkt = True
                log("[NURBEFUND] EOL, Befund wird noch geordnet – vorgemerkt")
                self._kurzhinweis("EOL vorgemerkt – Befund wird noch geordnet, geht dann von selbst · EOL noch einmal = sofort so senden", 9000)
                self._nb_kopf_aktualisieren()
                return True
            offen = 1
        if z in (_js.RECORDING, _js.PAUSED):
            s.eol.vorgemerkt = True
            log("[NURBEFUND] EOL während der Aufnahme – vorgemerkt, Aufnahme wird beendet")
            self._kurzhinweis("EOL vorgemerkt – wird ausgeführt, sobald alles eingearbeitet ist", 8000)
            if self._job.vorschau("ins") == "stop":
                self._aufnahme_umschalten("ins", "stop", kontrolle=True)
            self._nb_kopf_aktualisieren()
            return True
        if z == _js.PROCESSING or offen:
            s.eol.vorgemerkt = True
            log("[NURBEFUND] EOL während der Einarbeitung – vorgemerkt")
            self._kurzhinweis("EOL vorgemerkt – wird ausgeführt, sobald alles eingearbeitet ist", 8000)
            self._nb_kopf_aktualisieren()
            return True
        s.eol.vorgemerkt = False
        return False

    def _eol_extra(self, korrektur=None):
        """Zusatz-Felder der fertig-Antwort: Nur Befund (Ziel/Notizen) + kaiscribe-nachbefund-n1 „nachbefund“ {befundet,
        offen} – die Brücke hängt den Nachtrag an den vorhandenen Befund an (ältere Brücken übergehen die Felder)."""
        extra = self._nb_eol_extra()
        if korrektur:                        # kaiscribe-nachdiktat-vidierliste-n1: ersetzt die gelesene Fassung (Prüfsumme)
            return dict(extra or {}, korrektur=korrektur)
        st = getattr(getattr(self, "_cas", None), "nachbefund", None)
        nb = st.eol_extra() if st is not None else None
        if nb:
            extra = dict(extra or {}, nachbefund=nb)
            log(f"[CAS] EOL Nachtrag: {len(nb['befundet'])} schon befundet, {len(nb['offen'])} offen")
        return extra

    def _nb_pruef_eol(self, text):
        """kaiscribe-senf-korrigieren-pruefzeile-n1 (Georg 20.12.2026 „Wenn ich auf EOL gehe, wo steht das dann?“): offene
        rote Prüfzeilen („⚠ …“) gehen NIE im Befundtext nach CAS (bis 3.35.70 standen sie wörtlich im Brief). Sie gehen als
        Liste „pruefzeilen“ (+ Notizen der Ziel-Datei) an Schreibraum/Vidier-Ansicht. Nur Nur-Befund (kp-Kompakt unverändert)."""
        self._nb_eol_pruef, self._nb_eol_leistung, self._nb_eol_abgabe = [], [], []
        try:        # seite-aus-plaza-bild-n1 (rg + kp): nur die CAS-Leistung widerspricht → Notiz für den Schreibraum
            a = getattr(self, "_cas", None)
            self._nb_eol_leistung = _sr.leistung_pruefen(text, getattr(a, "benutzer", ""), self._senf_bild(),
                                                         list(getattr(a, "leistungen", None) or []))
        except Exception:
            log_exception("[SEITE] Leistungsseite nicht geprüft")
        s = getattr(self, "_nb", None)
        gp = s.ganz_pruefen() if s is not None else []      # ganzes-diktat-n1 → Schreibraum
        if s is not None and s.ganz and isinstance(getattr(self, "_cas_nachvollzug", None), dict):    # Weg, wie er jetzt hinausgeht
            self._cas_nachvollzug["modell"] = f"nur_befund (ganzes Diktat: {(getattr(s.stand, 'ganzes_diktat', None) or {}).get('weg') or '-'})"
        offen = s is not None and s.ganz and (getattr(s.stand, "ganzes_diktat", None) or {}).get("weg") in ("wartet", "ohne_ki", "alt")
        if offen and gp:                     # ganzes-diktat-ordi-n1: nicht fertig geordnet → Prüfzeile, Ziel Schreibraum
            self._nb_eol_pruef = list(gp)
        else:
            self._nb_eol_leistung = list(self._nb_eol_leistung) + gp
        if not self._nb_aktiv() or getattr(self, "_kompakt", False):   # kp-Kompakt: Prüfzeilen-Schutz wie bisher (Peters Wort)
            return text
        try:                                 # ordi-gleichstand-n1: dieselben Prüfungen wie beim Abgeben in der Übung
            self._nb_eol_abgabe = [x for x in s.abgabe_pruefen(self.result_text.get("1.0", "end-1c"), getattr(self, "_nb_birads_an", True))
                                   if x not in self._nb_eol_leistung and x not in self._nb_eol_pruef]
        except Exception:
            log_exception("[NURBEFUND] Abgabe-Prüfung")
        pz = _nbf.pruefzeilen(text)
        if not pz:
            return text
        self._nb_eol_pruef = list(self._nb_eol_pruef) + pz
        log(f"[NURBEFUND] EOL: {len(pz)} offene Prüfzeile(n) aus dem Befundtext genommen → Schreibraum/Vidier-Ansicht")
        return _nbf.ohne_pruefzeilen(text)

    def _nb_eol_extra(self):
        """Ziel + Notizen für die Brücke (fertig-Antwort; ältere Brücken übergehen die Felder). Offene Prüfzeilen →
        „pruefzeilen“ + als „Prüfen: …“ in die Notizen; mit offenen Prüfzeilen geht der Befund in den Schreibraum (die
        Schreibkraft soll wissen, wo sie hinsehen muss), sofern der Schreibraum-Umschalter an ist."""
        s = self._nb if self._nb_aktiv() else None
        if s is None:
            return None
        notizen = list(getattr(s.stand, "notizen", None) or []) if s.stand is not None else []
        pz = list(getattr(self, "_nb_eol_pruef", None) or [])
        lp = list(getattr(self, "_nb_eol_leistung", None) or [])
        notizen += [_nbf.pruef_notiz(z) for z in lp]      # ändert das Ziel nicht (Befund stimmt, nur die Leistung nicht)
        if lp:
            log(f"[SEITE] EOL: Leistung widerspricht Bild/Diktat ({len(lp)}×) → Notiz Schreibraum")
        ab = [_nbf.pruef_notiz(z) for z in getattr(self, "_nb_eol_abgabe", None) or []]   # ändert das Ziel nicht (wie die Übung)
        notizen += [z for z in ab if z not in notizen]
        if ab:
            log(f"[NURBEFUND] EOL: {len(ab)} Punkt(e) für den Schreibraum (Widerspruch/Merkmale)")
        ziel = s.ziel if self._nb_schreibraum_an() else _nbf.ZIEL_VIDIERLISTE
        if pz:
            notizen += [_nbf.pruef_notiz(z) for z in pz]
            if self._nb_schreibraum_an() and ziel != _nbf.ZIEL_SCHREIBRAUM:
                ziel = _nbf.ZIEL_SCHREIBRAUM
                log("[NURBEFUND] EOL: offene Prüfzeile(n) → Ziel Schreibraum (nur dieser Befund)")
        log(f"[NURBEFUND] EOL: Ziel {ziel}" + (f", {len(notizen)} Notiz(en)" if notizen else "")
            + (f", {len(pz)} Prüfzeile(n)" if pz else ""))
        return {"ziel": ziel, "notizen": notizen, "nur_befund": True, **({"pruefzeilen": pz} if pz else {})}

    # ── Ziel, Menü, Rückgängig ──
    def _nb_ziel_merken(self, ziel, wodurch):
        s = self._nb
        kz = s.kuerzel if s is not None else ""
        try:
            if kz:
                _nbf.ziel_schreiben(self._nb_ziel_datei(), kz, ziel)
        except Exception as e:
            log(f"[NURBEFUND] Ziel nicht gemerkt ({type(e).__name__}) – gilt für diesen Befund")
        log(f"[NURBEFUND] Ziel {ziel} ({wodurch}) – als Einstellung für {kz or '?'} gemerkt")
        self._kurzhinweis(f"Dieser Befund {_nbf.ZIEL_NAME.get(ziel, ziel)} (bleibt als Einstellung gemerkt)", 6000)
        self._nb_kopf_aktualisieren()

    def _nb_ziel_umschalten(self):
        s = self._nb
        if s is None or not self._nb_schreibraum_an():
            return
        self._nb_ziel_merken(s.ziel_umschalten(), "Knopf")

    def _nb_zuruecksetzen(self):
        s = self._nb
        if s is None or not self._befundfeld_frei("Reset"):
            return
        self._nb_warten = []
        st = s.zuruecksetzen()
        self._nb_anwenden(st)
        log("[NURBEFUND] Reset: Gerüst des Falls, alle Ereignisse weg (Strg+Z = Stand davor)")
        self._kurzhinweis("Gerüst wiederhergestellt – Strg+Z = Stand davor", 6000)

    def _nb_rueckgaengig_taste(self):
        """Strg+Z im unveränderten Nur-Befund-Feld = „Rückgängig“ wie gesprochen. → True = erledigt."""
        s = self._nb if self._nb_aktiv() else None
        # Befund aus der Vidierliste: nach jedem Diktat steht das Programm auf Pause – Strg+Z gilt auch dort (Abnahme 02.01.2027).
        frei = (_js.READY, _js.ERROR) + ((_js.PAUSED,) if s is not None and self._nd_wortgleich() else ())
        if s is None or not s.ereignisse or self._job.zustand not in frei:
            return False
        if s.hand_geaendert(self.result_text.get("1.0", "end-1c")):
            return False
        self._nb_leiste("rueckgaengig")
        return True

    def _nb_menue(self):
        m = tk.Menu(self, tearoff=0, bg=BGC_ELEV, fg=TEXT_PRIMARY, activebackground=BGC_CARD, activeforeground="#FFFFFF",
                    selectcolor=MENU_HAKEN, bd=0, font=(UI_FONT, 11))
        if self._nd_wortgleich():
            m.add_command(label="Befund neu (alles neu diktieren)", command=self._nd_befund_neu)
        m.add_command(label="Reset (bestehender Befund)" if self._nd_info() else "Reset (Gerüst des Falls)",
                      command=self._nb_zuruecksetzen)
        m.add_command(label="Clear all", command=self.befund_leeren)
        m.add_command(label="Restructure", command=self.befund_umbauen)
        m.add_separator()
        m.add_command(label="Diktat ausblenden" if getattr(self, "_nb_diktat_zeigen", False) else "Diktat einblenden",
                      command=self._nb_diktat_umschalten)
        m.add_command(label="? Spickzettel (Sprachbefehle)", command=self._nb_spickzettel)
        if self._nb is not None and self._nb.ganz:
            m.add_command(label="📖 Handbuch", command=self._nb_handbuch)
        if self._druck_an():
            m.add_command(label="Vorschau (Druckansicht) – nur ansehen", command=lambda: self._druck_vorschau("Menü"))
        m.add_separator()
        if self._nb_ohne_fall():
            m.add_command(label="Diktieren ohne Patient (bis zum nächsten Fall)", command=self._nb_ohne_patient)
        m.add_command(label="Alte Ansicht (Diktat | Befund wie bisher)", command=lambda: self._nb_alte_ansicht("Menü"))
        try:
            b = self.nb_mehr_btn
            m.tk_popup(b.winfo_rootx() + b.winfo_width(), b.winfo_rooty())
        finally:
            m.grab_release()

    def _nb_spickzettel(self):
        zeilen = [f"{a}  –  {b}" for a, b in _nbs.spickzettel(getattr(getattr(self, "_nb", None), "kuerzel", ""))]
        zeilen += ["", "Leiste: " + " · ".join(f"{z.get('zeichen')} {z.get('name')}" for z in _nbs.leiste(getattr(getattr(self, "_nb", None), "kuerzel", ""))),
                   "", _nbs.FALLS_ES_KLEMMT]
        messagebox.showinfo("Nur Befund – Sprachbefehle", "\n".join(zeilen))

    # ── Befund-Vorschau / Druckansicht (Georg 17.12.2026 „Ja“, kaiscribe-besprochenes-bauen-n1) ──────────────────────
    def _druck_an(self):
        """Vorschau für den Arzt dieses Falls? (nur Nur-Befund-Ansicht; Schalter je Kürzel: rg an, kp aus)"""
        if self._nb is None:
            return False
        a = getattr(self, "_cas", None)
        kz = str(getattr(a, "benutzer", "") or "").strip().lower() if a is not None else ""
        return _nbs.vorschau_an(kz or getattr(self._nb, "kuerzel", ""))

    def _druck_kopf(self):
        """Kopf der Vorschau: Untersuchungstag heute, Zuweiser aus dem CAS-Kontext, Kürzel/Arzt; Name/geb. setzt erst CAS."""
        a = getattr(self, "_cas", None)
        kz = str(getattr(a, "benutzer", "") or "").strip().lower() if a is not None else ""
        kz = kz or str(getattr(self._nb, "kuerzel", "") or "")
        k = (getattr(a, "kontext", None) or {}) if a is not None else {}
        return {"name": "(Patient laut CAS)", "geb": "", "datum": time.strftime("%Y-%m-%d"),
                "zuweiser": " ".join(str(k.get("zuweiser") or "").split()), "kuerzel": kz, "arzt": kz}

    def _druck_vorschau(self, wodurch):
        """⋯ → Vorschau bzw. Sprachbefehl „Vorschau“: fertiger Befund mit Briefkopf, Unterschrift und QR in einem eigenen
        Fenster. NUR ANSICHT – Befundfeld, CAS und Brücke bleiben unberührt; Schließen (Esc) = zurück zum Befund."""
        if not self._druck_an():
            self._kurzhinweis("Vorschau ist für dieses Kürzel ausgeschaltet")
            return None
        if self._job.zustand == _js.PROCESSING or getattr(self, "_erg_offen", 0):
            self._druck_wunsch = True
            self._kurzhinweis("Vorschau kommt, sobald alles eingearbeitet ist", 6000)
            return None
        try:
            feld = self.result_text.get("1.0", "end-1c")
            with self._nb_ort():
                text = _druck.text_aus_befund(feld, br.ergebnis_lueckenlos, br.stt_woerter_befund)
            seiten = _druck.seiten(text, self._druck_kopf())
        except Exception:
            log_exception("[VORSCHAU] Rechnen")
            self._kurzhinweis("Vorschau nicht möglich – Befund bleibt unverändert")
            return None
        self._druck_schliessen()
        try:
            top = tk.Toplevel(self)
            top.title(f"Befund-Vorschau – {_druck.VORSCHAU_HINWEIS}")
            m = 1.15
            hoch = max(400, min(int(self.winfo_screenheight()) - 120, int((_druck.H + 40) * m)))
            top.geometry(f"{int(_druck.W * m) + 46}x{hoch}")
            leiste = tk.Frame(top, bg="#2b2b2b")
            leiste.pack(side="top", fill="x")
            tk.Label(leiste, text=f"👁 {_druck.VORSCHAU_HINWEIS} · {len(seiten)} Seite(n)", bg="#2b2b2b", fg="#ffffff",
                     font=(UI_FONT, 11)).pack(side="left", padx=8, pady=6)
            tk.Button(leiste, text="Schließen (Esc)", command=self._druck_schliessen).pack(side="right", padx=8, pady=4)
            rahmen = tk.Frame(top, bg="#6b6b6b")
            rahmen.pack(side="top", fill="both", expand=True)
            lw = tk.Canvas(rahmen, bg="#6b6b6b", highlightthickness=0)
            sb = tk.Scrollbar(rahmen, orient="vertical", command=lw.yview)
            lw.configure(yscrollcommand=sb.set)
            sb.pack(side="right", fill="y")
            lw.pack(side="left", fill="both", expand=True)
            gesamt = _druck.tk_zeichnen(lw, seiten, m)
            lw.configure(scrollregion=(0, 0, int(_druck.W * m) + 24, int(gesamt) + 12))
            lw.bind("<MouseWheel>", lambda e: lw.yview_scroll(int(-e.delta / 120) or (-1 if e.delta > 0 else 1), "units"))
            top.bind("<Escape>", lambda e: self._druck_schliessen())
            top.protocol("WM_DELETE_WINDOW", self._druck_schliessen)
            try:
                top.transient(self)
                top.lift()
                top.focus_force()
            except Exception:
                pass
            self._druck_fenster = top
            self._druck_seiten = len(seiten)
            log(f"[VORSCHAU] geöffnet ({wodurch}): {len(seiten)} Seite(n), nur Ansicht")
        except Exception:
            log_exception("[VORSCHAU] Fenster")
            self._kurzhinweis("Vorschau nicht möglich – Befund bleibt unverändert")
            return None
        return len(seiten)

    def _druck_schliessen(self):
        top = getattr(self, "_druck_fenster", None)
        self._druck_fenster = None
        if top is None:
            return
        try:
            top.destroy()
            log("[VORSCHAU] geschlossen – zurück zum Befund")
        except Exception:
            pass
        try:
            self.result_text.focus_set()
        except Exception:
            pass

    def _druck_zustand(self):
        top = getattr(self, "_druck_fenster", None)
        try:
            offen = bool(top is not None and top.winfo_exists())
        except Exception:
            offen = False
        return {"an": self._druck_an(), "offen": offen, "seiten": getattr(self, "_druck_seiten", 0) if offen else 0}

    # ── Notausgang „Alte Ansicht“ (Nachtrag Georg 15.12.: „Schau bitte dass es morgen bei mir sicher funktioniert.“) ──
    def _nb_alte_ansicht(self, wodurch):
        """Menü ⋯ → „Alte Ansicht“ bzw. Sprachbefehl: zentral für diesen Arzt merken (nächster Fall alt) und jetzt
        umschalten – läuft gerade eine Aufnahme, sobald sie zu Ende eingearbeitet ist."""
        a = getattr(self, "_cas", None)
        kz = str(getattr(a, "benutzer", "") or "").strip().lower() if a is not None else ""
        if not kz:                     # kaiscribe-startansicht-n1: auch ohne offenen Fall für den Arzt an diesem PC merken
            kz = self._nb.kuerzel if self._nb is not None else self._nb_letzter()
        try:
            if kz:
                _nbs.schalter_schreiben(self._nb_schalter_pfad(), kz, _nbs.AUS, wer=os.environ.get("COMPUTERNAME", ""))
            log(f"[NURBEFUND] Alte Ansicht ({wodurch}) – für {kz or '?'} zentral gemerkt")
        except Exception as e:
            log(f"[NURBEFUND] Alte Ansicht ({wodurch}) – Schalter nicht geschrieben ({type(e).__name__}), gilt hier")
        self._nb_aus_lokal = True
        if self._job.zustand in (_js.RECORDING, _js.PAUSED, _js.PROCESSING) or getattr(self, "_erg_offen", 0):
            self._nb_alt_wunsch = True
            self._kurzhinweis("Alte Ansicht – kommt, sobald das Diktat eingearbeitet ist", 8000)
            return
        self._nb_alt_umsetzen()

    def _nb_alt_umsetzen(self):
        self._nb_alt_wunsch = False
        self._nb, self._nb_warten, self._nb_lauf, self._nb_fall_an = None, [], False, False
        self._nb_layout(False)
        self._kurzhinweis("Alte Ansicht: Diktat links, Befund rechts wie bisher (zurück: ☰ → Nur-Befund-Ansicht)", 10000)

    def _nb_wieder_an(self):
        """☰ → „Nur-Befund-Ansicht“: Schalter für diesen Arzt wieder an (gilt ab dem nächsten Fall)."""
        a = getattr(self, "_cas", None)
        if a is None and getattr(self, "_nb_frei", False):   # zurück aus „Diktieren ohne Patient“
            self._nb_frei = False
            if not self._nb_startansicht():
                self._kurzhinweis("Nur-Befund-Ansicht wieder an – gilt ab dem nächsten Fall", 8000)
            return
        kz = str(getattr(a, "benutzer", "") or einstellung_lesen("kp_letzter_benutzer", "") or "").strip().lower()
        if not kz:
            self._kurzhinweis("Nur-Befund-Ansicht: erst ein CAS-Diktat öffnen")
            return
        try:
            _nbs.schalter_schreiben(self._nb_schalter_pfad(), kz, _nbs.AN, wer=os.environ.get("COMPUTERNAME", ""))
        except Exception as e:
            log(f"[NURBEFUND] Schalter nicht geschrieben ({type(e).__name__})")
        self._nb_aus_lokal = False
        log(f"[NURBEFUND] Nur-Befund-Ansicht für {kz} wieder an (ab dem nächsten Fall)")
        self._kurzhinweis("Nur-Befund-Ansicht wieder an – gilt ab dem nächsten Fall", 8000)
        self._nb_startansicht()

    def _ibl_markieren(self):
        """Auffällige IB-Lab-Zeilen im Befund-Feld hervorheben (nur Anzeige). → Zahl der markierten Stellen."""
        try:
            tb = self.result_text._textbox
            if getattr(self, "_kompakt", False):   # kaiscribe-kompakt-n1: helle Ansicht, 10 pt
                # kompakt-handy-n1: IB-Lab-Satz gehört zum Befund – normale Farbe/Schrift, Herkunft nur intern
                tb.tag_configure("ibl_auffaellig", foreground=KP_TEXT, font=(UI_FONT, KP_SCHRIFT_PT))
            else:
                tb.tag_configure("ibl_auffaellig", foreground="#F5A623", font=(UI_FONT, 14, "bold"))
            tb.tag_remove("ibl_auffaellig", "1.0", "end")
            n = 0
            if not self._ibl_an():
                return 0
            for z in _ibl.auffaellige_zeilen(self._ibl_bausteine()):
                start = "1.0"
                while True:
                    pos = tb.search(z, start, stopindex="end", exact=True)
                    if not pos:
                        break
                    ende = f"{pos}+{len(z)}c"
                    tb.tag_add("ibl_auffaellig", pos, ende)
                    n += 1
                    start = ende
            self._ibl_markiert = n
            # v3.18.0: Vorwerte („Vorwert 03/2024: 12°, IB Lab“ in der Quellen-Klammer) grau – nur Anzeige
            tb.tag_configure("ibl_vorwert", foreground=TEXT_MUTED)
            tb.tag_remove("ibl_vorwert", "1.0", "end")
            v = 0
            for t in _ibl.vorwert_stellen(self._ibl_bausteine()):
                start = "1.0"
                while True:
                    pos = tb.search(t, start, stopindex="end", exact=True)
                    if not pos:
                        break
                    ende = f"{pos}+{len(t)}c"
                    tb.tag_add("ibl_vorwert", pos, ende)
                    v += 1
                    start = ende
            self._ibl_vorwerte_markiert = v
            return n
        except Exception:
            log_exception("[IBL] Markieren")
            return 0

    def _ibl_auto_nachtragen(self):
        """Nachzügler (Werte kamen nach dem Befund dieses Auftrags) sichtbar einsetzen — nur ohne laufende Aufnahme und
        nur in einen Befund aus DIESEM Auftrag; kurz vor EOL schützt _cas_senden (zweites EOL nötig)."""
        if not self._ibl_an() or not self._ibl_offen():
            return False
        self.ibl_einfuegen(auto=True)
        return True

    def _ibl_befund_leeren(self):
        """F9, neue Aufnahme, neuer/beendeter Auftrag: der Stand im (alten) Befund und seine Hinweise gelten nicht mehr."""
        self._ibl_im_befund, self._ibl_zeilen, self._ibl_lauf_auftrag = {}, {}, None
        self._ibl_hinweise_zeigen([])

    def _ibl_offen(self):
        """Bausteine (mit Inhalt), die im sichtbaren Befund noch fehlen bzw. dort in einer älteren Fassung stehen — nur für
        einen Befund, der in DIESEM Auftrag entstanden ist (Text von vorher, z. B. nach „Abbrechen“ stehen geblieben,
        bekommt die Werte erst beim nächsten INS, nie per Knopf)."""
        a = getattr(self, "_cas", None)
        if self._nd_wortgleich():            # im bestehenden Befund setzt niemand Werte nach
            return []
        if (a is None or getattr(self, "_ibl_lauf_auftrag", None) != a.auftrag_id
                or not self.result_text.get("1.0", "end-1c").strip()
                or self._job.zustand in (_js.RECORDING, _js.PAUSED, _js.PROCESSING)):
            return []
        im = getattr(self, "_ibl_im_befund", {}) or {}
        da = getattr(self, "_ibl_zeilen", {}) or {}
        # v3.18.8: FROG/HIPPO/KOALA ohne Regeltreffer bringen nichts in den Befund (ibl_bausteine.befund_zeilen) – nur offen,
        # wenn eine ältere Fassung Zeilen im Befund hat, die ersetzt werden müssen
        return [b for b in self._ibl_bausteine() if (_ibl.hat_inhalt(b) or da.get(b.schluessel))
                and im.get(b.schluessel) != b.version]

    def _ibl_band_zeigen(self, hervorheben=False):
        zeile, lbl = getattr(self, "ibl_zeile", None), getattr(self, "ibl_label", None)
        if lbl is None:
            return
        try:
            bausteine = self._ibl_bausteine()
            an = self._ibl_an()
            offen = self._ibl_offen() if (bausteine and an) else []
            text = _ibl.band_text(bausteine, an)
            if offen:
                text += "  ·  neu, nicht im Befund"
            lbl.configure(text=text, text_color=READY_GREEN if an else TEXT_FAINT)
            knopf = getattr(self, "ibl_knopf", None)
            if knopf is not None:
                if offen and an:
                    knopf.pack(side="right", padx=6)
                else:
                    knopf.pack_forget()
            if zeile is not None:
                if bausteine:
                    zeile.pack(side="top", anchor="w")
                else:
                    zeile.pack_forget()
            band = getattr(self, "cas_band", None)
            if band is not None and hasattr(band, "configure"):
                self._band_hoehe()                # v3.14.0: Grundzeile + Kopfzeile + IB-Lab-Zeile
            if hervorheben and bausteine and an:
                self._ibl_hervorheben()
        except Exception:
            log_exception("[IBL] Band")

    def _ibl_hervorheben(self):
        """Kommt etwas nach: Band-Zeile 2,5 s grün hinterlegt (Peter: „kurz hervorheben“)."""
        self._ibl_hervorgehoben = getattr(self, "_ibl_hervorgehoben", 0) + 1
        nr = self._ibl_hervorgehoben
        lbl = self.ibl_label
        lbl.configure(fg_color=READY_GREEN, text_color="#08130D")
        self.after(2500, lambda: self._ibl_hervorgehoben == nr and lbl.configure(
            fg_color="transparent", text_color=READY_GREEN if self._ibl_an() else TEXT_FAINT))

    def _ibl_hinweise_zeigen(self, hinweise):
        self._ibl_hinweise = sorted(dict.fromkeys(hinweise or []), key=lambda h: not h.startswith("⚠"))   # Prüfzeilen zuerst
        if getattr(self, "_kompakt", False):     # kaiscribe-kompakt-n1
            self._kp_warnung_setzen("ibl", [h for h in self._ibl_hinweise if h.startswith("⚠") or "bitte prüfen" in h])
        lbl = getattr(self, "ibl_hinweis_label", None)
        if lbl is not None:
            t = "⚠  " + "  ·  ".join(self._ibl_hinweise) if self._ibl_hinweise else ""
            # kaiscribe-squirrel-ergebnistext-n1: Prüfzeilen („⚠ …“, z. B. SQUIRREL Metall/Verlauf) rot, sonst amber
            lbl.configure(text=t if len(t) <= 140 else t[:126].rstrip() + "…  (Klick: alle)",
                          text_color=RECORDING_RED if any(h.startswith("⚠") for h in self._ibl_hinweise) else WARN_AMBER)
        if self._ibl_hinweise:  # Protokoll ohne Befundinhalt (Umbau Schritt 23): nur Zahl und Module
            module = sorted({h.split(":", 1)[0] for h in self._ibl_hinweise if ":" in h[:24]})
            rot = sum(1 for h in self._ibl_hinweise if h.startswith("⚠"))   # 3.20.1: rote Prüfzeilen belegbar (Abnahme)
            log(f"[IBL] Hinweise: {len(self._ibl_hinweise)}" + (f" ({', '.join(module)})" if module else "")
                + f", rot (Prüfzeile): {rot}")

    def _ibl_umgeschaltet(self):
        einstellung_schreiben("ibl_uebernehmen", self._ibl_an())
        log(f"[IBL] IB-Lab-Bausteine übernehmen: {'an' if self._ibl_an() else 'aus'}")
        self._ibl_band_zeigen()

    def ibl_einfuegen(self, auto=False):
        """Knopf „＋ IB Lab einfügen“: Werte, die nach dem Befund kamen (bzw. eine neue Fassung), in den SICHTBAREN Befund
        einsetzen — dieselben Regeln wie beim INS; eine ältere Fassung wird wörtlich ersetzt.
        v3.14.0 auto=True (Peter 14.10.: „bis EOL nachladen und sichtbar einfügen“): ohne Knopf, mit Hinweis und
        Hervorhebung; ein EOL in den nächsten 3 s muss bestätigt werden (nie etwas Ungesehenes)."""
        offen = self._ibl_offen()
        if not offen or not self._ibl_an():
            self._ibl_band_zeigen()
            return
        zeilen = getattr(self, "_ibl_zeilen", {}) or {}
        alte = [z for b in offen for z in zeilen.get(b.schluessel, [])]
        a = self._cas
        e = _ibl.einsetzen(self.result_text.get("1.0", "end-1c"), offen,
                           diktat=self.final_transcript or self.transcript_text.get("1.0", "end-1c"),
                           cas_leistungen=list(a.leistungen or []), templates=RADIOLOGY_TEMPLATES, entfernen=alte)
        e.report = _ibl.anmerkung_absetzen(e.report)   # kaiscribe-georg-2011-n1 (Punkt 9)
        gesichert = self._markierung_sichern()      # kaiscribe-sammel-2311: Markierung überlebt das Nachtragen
        self.result_text.delete("1.0", "end")
        self.result_text.insert("1.0", e.report)
        self._markierung_wiederherstellen(gesichert)
        self._ibl_im_befund = {**(getattr(self, "_ibl_im_befund", {}) or {}), **e.behandelt}
        self._ibl_zeilen = {**zeilen, **e.eingesetzt}
        hinweise = list(e.hinweise)
        if e.nicht_entfernt:
            hinweise.insert(0, f"ältere IB-Lab-Werte ({len(e.nicht_entfernt)} Zeile(n)) nicht mehr wörtlich im Befund – "
                               "bitte prüfen")
        self._ibl_hinweise_zeigen(hinweise + _ibl.anzeige_hinweise(self._ibl_bausteine()))
        self._befund_wartet, self._gesendet = True, False
        log(("[IBL] nachgekommen, automatisch eingesetzt: " if auto else "[IBL] von Hand eingesetzt: ")
            + ", ".join(f"{b.name} v{b.version}" for b in offen) + f" · {len(e.zeilen)} Zeile(n)")
        self._ibl_markieren()
        if auto:
            self._ibl_auto_zeit = time.monotonic()
            self._ibl_eol_ok = False
            self._ibl_auto_n = getattr(self, "_ibl_auto_n", 0) + 1
            self._kurzhinweis("IB-Lab-Werte nachgekommen und eingefügt (" + ", ".join(b.name for b in offen)
                              + ") – bitte prüfen", 8000)
        self._ibl_band_zeigen(hervorheben=auto)

    def _ibl_details(self):
        """Klick auf die IB-Lab-Zeile: alle Bausteine, Werte und Hinweise (nur lesen)."""
        bausteine = self._ibl_bausteine()
        if not bausteine:
            return
        zeilen = []
        for b in bausteine:
            zeilen.append(f"{b.label} – Version {b.version}" + ("" if (getattr(self, "_ibl_im_befund", {}) or {}).get(
                b.schluessel) != b.version else " (im Befund)"))
            zeilen += [f"   {z}" for z in b.befundteil + b.ergebnis]
            if b.altfall:                                                              # ibl-altfall-format-n1
                zeilen.append(f"   {_ibl.ALTFALL_HINWEIS} ({b.altfall}):")
                zeilen += [f"      {z}" for z in b.alt_text]
            zeilen += [f"   Nicht zugeordnet: {z}" for z in b.nicht_zugeordnet]
            zeilen += [f"   Vorwert – {z}" for z in _ibl.vorwert_zeilen(b)]          # v3.18.0
        h = getattr(self, "_ibl_hinweise", []) or []
        if h:
            zeilen += ["", "Hinweise (nicht im Befund):"] + [f" • {x}" for x in h]
        if not self._ibl_an():
            zeilen += ["", "Übernahme ist aus (Menü ☰ „IB-Lab-Bausteine übernehmen“)."]
        messagebox.showinfo("IB Lab", "\n".join(zeilen))

    def _ibl_eol_pruefen(self, text):
        """EOL: stehen die eingesetzten IB-Lab-Zeilen noch wörtlich im Befund? Nur fürs Protokoll (von Hand Geändertes
        ist die Entscheidung des Arztes)."""
        zeilen = [z for zs in (getattr(self, "_ibl_zeilen", {}) or {}).values() for z in zs]
        if zeilen:
            fehlt = _ibl.gate(text, zeilen)
            log(f"[IBL] EOL: {len(zeilen) - len(fehlt)}/{len(zeilen)} IB-Lab-Zeilen wörtlich im Befund"
                + (" (übrige von Hand geändert)" if fehlt else ""))

    def _cas_hat_inhalt(self):
        if self._job.zustand in (_js.RECORDING, _js.PAUSED, _js.PROCESSING):
            return True
        m = getattr(self, "_maske", None)
        if m is not None and m.heutiges():   # v3.15.0: übernommene/diktierte/getippte Felder sind Inhalt
            return True
        if self._nur_geruest() or self._kp_unberuehrt():   # v3.14.0 / kompakt-n1: Gerüst bzw. Vorschlag ist kein Diktat
            return False
        return bool(self.transcript_text.get("1.0", "end-1c").strip() or self.result_text.get("1.0", "end-1c").strip())

    def _cas_neu(self, a):
        k = self._cas_kanal
        e = _cas.entscheidung(self._cas, self._cas_hat_inhalt())
        if e == "ablehnen":
            k.antworten(a, "abgelehnt", grund="anderes CAS-Diktat offen", offen_nr=self._cas.nr)
            self._cas_nach_vorne()
            self._kurzhinweis(f"Neues CAS-Diktat {a.nr} abgelehnt – erst {self._cas.nr} mit EOL abschließen "
                              "oder im Band abbrechen", 10000)
            return
        if not _ra.fall_oeffnen(a.nr, self._nb_datei("KAISCRIBE_RHO_AUTO_DATEI", "rho_auto_datei", _ra.DATEI_STANDARD),
                                self._nb_datei("KAISCRIBE_RHO_MERK_ORDNER", "rho_merk_ordner", _ra.MERK_ORDNER_STANDARD)):
            log("[RHO] Rho-Text von selbst ist zentral ausgeschaltet (rho_automatisch.json)")
        self._kp_ansicht_fuer(a)         # kaiscribe-kompakt-n1: Ansicht nach Kürzel (Frage danach schon im Kompaktfenster)
        if not (self._job.zustand in (_js.RECORDING, _js.PAUSED, _js.PROCESSING) and self._nb_aktiv()):
            self._nb_fall_neu(a)         # kaiscribe-nur-befund-exe-n1: Ansicht nach Kürzel + zentralem Schalter
        # kaiscribe-georg-2011-n1 (Georg 20.11.2026, Punkt 23): Fall heute schon diktiert (Lauf-Datei da) → Warnung +
        # Bestätigung; „Nein“ gibt den Auftrag an die Brücke zurück
        frueher = [] if (self._cas is not None and self._cas.nr == a.nr) else \
            _cas.heute_diktiert(getattr(CFG, "lauf_ordner", _cas.LAUF_ORDNER_STANDARD), a.nr)
        # kaiscribe-senf-korrigieren-pruefzeile-n1 (Georg 20.12.2026, Vidierliste → „Diktieren“ bei KaiScribe-Befunden): die
        # Ja/Nein-Frage „heute schon diktiert“ wartete auf eine Antwort, oft hinter der Vidierliste – die Brücke bekam
        # 15/120 s keine Antwort (17.12. 13:01–13:09: 5 Klicks, nie angenommen). Jetzt: SOFORT annehmen, nur ein roter
        # Hinweis (nie eine Frage, die den Auftrag aufhält). Zurückgeben geht weiter über „Abbrechen“ im Band.
        frueher_hinweis = _cas.heute_diktiert_hinweis(a.nr, frueher)
        if frueher:
            log(f"[CAS] Auftrag {a.nr}: heute schon diktiert ({len(frueher)} Lauf-Datei(en)) – angenommen ohne Rückfrage "
                "(Nachdiktat, z. B. aus der Vidierliste)")
        if e == "ersetzen":
            k.antworten(self._cas, "ersetzt", grund=f"neuer Auftrag {a.nr}")
        laeuft = self._job.zustand in (_js.RECORDING, _js.PAUSED, _js.PROCESSING)
        if (self._nb_abgebrochen_steht() or self._gesendet) and not laeuft:
            self._felder_leeren()  # schon eingefügter Befund gehört zum vorigen Patienten → frisch beginnen
        inhalt = laeuft or self._cas_hat_inhalt()
        if not inhalt:
            self._stand_leeren()     # 3.19.16: Reset-/Restructure-Stand gehört zum vorigen Fall
        self._bestaetigung_weg()
        self._cas_hinweise_zeigen([])
        self._ibl_befund_leeren()
        self._maske_leeren()             # v3.15.0: eine Maske des vorigen (leeren) Auftrags gilt nicht mehr
        self._cas, self._cas_test = a, False
        self._cas_aufnahmen = [self._aufnahme] if (inhalt and self._aufnahme is not None) else []
        k.antworten(a, "angenommen")
        if self.nur_text_aktiv() and not laeuft:   # kaiscribe-georg-2011-n1 (Georg 20.11.2026, Punkt 5, RH 57)
            self.nur_text_var.set(False)
            self._nur_text_umgeschaltet()
            log("[MODUS] Nur Text beim neuen CAS-Auftrag ausgeschaltet")
            self.after(300, lambda: self._kurzhinweis("„Nur Text“ war an – für das neue CAS-Diktat ausgeschaltet "
                                                      "(strukturierter Befund)", 8000))
        log(f"[CAS] Auftrag {a.nr} ({a.benutzer or '-'}) angenommen" + (" – Diktat läuft bzw. Text steht schon da"
                                                                         if inhalt else ""))
        self._cas_band_zeigen()
        self._ibl_band_zeigen()
        self._senf_start(a)              # kaiscribe-senf-anzeige-n1: nur kp, liest im Hintergrund, blockiert nie
        self._kp_neuer_fall(a)           # kaiscribe-kompakt-n1: Vorschlag aus dem, was schon da ist (Leistungen kommen gleich)
        self._cas_nach_vorne()
        if not keys_ready():  # v3.11.0: minimiert ohne Schlüssel gewartet → Sperre + Hinweis erst jetzt zeigen
            self.refresh_key_state()
            self._kurzhinweis(f"CAS-Diktat {a.nr}: erst den Praxis-Schlüssel laden, dann diktieren", 10000)
        if frueher_hinweis:
            self.after(400, lambda h=frueher_hinweis: self._kurzhinweis(h, 10000))

    def _cas_beenden(self):
        self._nb_lauf_beim_schliessen(warten=0.0)   # rh59-herkunft: Abbrechen nach Pause (ohne Stopp) → trotzdem Lauf-Datei
        if self._nur_geruest() or self._kp_unberuehrt():   # v3.14.0 / kompakt-n1: unberührter Vorschlag gehört zum Auftrag
            self.result_text.delete("1.0", "end")
        self._maske_leeren()             # v3.15.0: die Maske gehört zum Auftrag
        self._ibl_geruest_text = None
        self._normal_geruest = None      # kaiscribe-geruest-unauffaellig-plaza-n1: gehört zum Auftrag
        self._cas, self._cas_aufnahmen, self._cas_test = None, [], False
        self._cas_nachvollzug = None     # v3.18.4: gehört zum Auftrag
        self._stand_erst, self._stand_erst_geruest = None, False   # 3.19.16: Reset-Stand gehört zum Fall
        self._cas_hinweise_zeigen([])
        self._ibl_befund_leeren()
        self._ibl_band_zeigen()
        self._senf_stop()                # der Senf gehört zum Auftrag
        for w in (getattr(self, "cas_kopf_label", None), getattr(self, "vorbefund_knopf", None)):
            if w is not None:
                try:
                    w.pack_forget()
                except Exception:
                    pass
        band = getattr(self, "cas_band", None)
        if band is not None:
            try:
                band.pack_forget()
            except Exception:
                pass
        self._kp_fall_ende()             # kaiscribe-kompakt-n1
        self._nb_ende()                  # kaiscribe-nur-befund-exe-n1: Sitzung gehört zum Auftrag

    def _cas_band_zeigen(self):
        band = getattr(self, "cas_band", None)
        if band is None or self._cas is None:
            return
        if getattr(self, "_kompakt", False):   # kaiscribe-kompakt-n1: statt Band die schmale Kopfzeile
            self._kp_kopf_aktualisieren()
            return
        try:
            text = "●  " + self._cas.band_text()
            if not self._cas.labels():   # ohne Leistungen wie bisher; mit Leistungen sagt es der EOL-Knopf
                text += "   ·   EOL schickt den Befund an CAS"
            self.cas_label.configure(text=text)
            kopf = self._cas.kopfzeile()           # v3.14.0
            lbl = getattr(self, "cas_kopf_label", None)
            if lbl is not None:
                lbl.configure(text=kopf)
                if kopf:
                    lbl.pack(side="top", anchor="w", after=self.cas_label)
                else:
                    lbl.pack_forget()
            vb = self._cas.vorbefund()
            knopf = getattr(self, "vorbefund_knopf", None)
            if knopf is not None:
                if vb:
                    knopf.configure(text="Vorbefund " + _datum_kurz(vb.get("datum")))
                    knopf.pack(side="right", padx=6)
                else:
                    knopf.pack_forget()
            self._band_hoehe()
            band.pack(fill="x", before=self.main_container)
            self._senf_nachpacken()          # Senf-Zeile bleibt direkt unter dem Band
        except Exception:
            log_exception("[CAS] Band")

    # ══════════════ kaiscribe-kompakt-n1 (Peter 04.12.2026): KaiScribe Kompakt – EIN Fenster im SpeechMagic-Stil ══════════════
    # Gleiche Pipeline, gleiche Regeln, nur eine andere Ansicht derselben Widgets: die Vollansicht bleibt Standard für alle
    # anderen Kürzel (config.ini KOMPAKT, Standard kp; ⋯-Menü „Vollansicht“/☰-Menü „Kompaktansicht“, gemerkt je Kürzel).
    # Kompakt = schmale Kopfzeile (RH-Nr. + Untersuchung, Lämpchen oben rechts), EIN Befundfeld, Fußleiste mit 4 Knöpfen
    # (Übernehmen · Neu strukturieren · Zurück · ⋯). Beim Öffnen steht ein Vorschlag aus Senf + Normalgerüst + IB Lab
    # (kompakt.vorschlag, ohne Modell); keine Popups (Fragen/Meldungen im Fenster, _DialogWeiche).
    def _kp_widgets_bauen(self):
        rc = self._right_card
        kf = (UI_FONT, KP_KOPF_PX)
        self.kp_kopf = ctk.CTkFrame(rc, fg_color=KP_BG, corner_radius=0, height=24)
        self.kp_kopf.pack_propagate(False)
        self.kp_lampe = tk.Canvas(self.kp_kopf, width=KP_LAMPE_PX + 6, height=KP_LAMPE_PX + 6, bg=KP_BG,
                                  highlightthickness=0, bd=0)
        self.kp_lampe_oval = self.kp_lampe.create_oval(3, 3, 3 + KP_LAMPE_PX, 3 + KP_LAMPE_PX,
                                                       fill=_kp.FARBEN[_kp.GRAU], outline="#7F868F")
        self.kp_lampe.pack(side="right", padx=(2, 8))
        self.kp_version = ctk.CTkLabel(self.kp_kopf, text=f"v{app_version()}", font=(UI_FONT, 11), text_color=KP_LEISE,
                                       height=20)
        self.kp_version.pack(side="right", padx=(4, 2))
        self.kp_kopf_label = ctk.CTkLabel(self.kp_kopf, text="KaiScribe", font=kf, text_color=KP_TEXT, height=20, anchor="w")
        self.kp_kopf_label.pack(side="left", padx=(8, 4), fill="x", expand=True)
        # Kanban #712: Fragestellung „laut Schein“, nur gepackt wenn vorhanden (Höhe des Kopfs ist fest)
        self.kp_schein_label = ctk.CTkLabel(self.kp_kopf, text="", font=(UI_FONT, 11), text_color=KP_LEISE, height=20,
                                            width=10, anchor="w")
        for w in (self.kp_lampe, self.kp_version):
            w.bind("<Enter>", lambda e: self._kp_tipp(True), add="+")
            w.bind("<Leave>", lambda e: self._kp_tipp(False), add="+")
            w.bind("<Button-1>", lambda e: self._kp_tipp(not getattr(self, "_kp_tipp_an", False)), add="+")
        # Text beim Drüberfahren: im selben Fenster (place), kein eigenes Tooltip-Fenster
        self.kp_tipp = tk.Label(self, text="", font=(UI_FONT, KP_KOPF_PT), bg="#FFFBE6", fg=KP_TEXT, bd=1, relief="solid",
                                justify="left", anchor="w", padx=6, pady=3, wraplength=420)
        self.kp_fuss = ctk.CTkFrame(rc, fg_color=KP_BG, corner_radius=0)
        # BI-RADS/ACR-Leiste (nur Mammo) – Maskenteil inline statt eigener Maske/Popup (Nachtrag 1, Punkt 2)
        # kompakt-handy-n1: Leiste direkt unter dem Kopf (das ⋯-Menü klappt über der Fußleiste auf und überdeckte sie)
        self.kp_birads = ctk.CTkFrame(rc, fg_color=KP_BG, corner_radius=0)
        self._kp_wert_knoepfe = {}
        bk = dict(width=24, height=20, font=(UI_FONT, 11), corner_radius=3, fg_color=KP_KNOPF, hover_color=KP_KNOPF_HOVER,
                  text_color=KP_TEXT, border_width=1, border_color=KP_RAND)
        ctk.CTkLabel(self.kp_birads, text="ACR", font=kf, text_color=KP_LEISE).pack(side="left", padx=(8, 3))
        for v in "ABCD":
            b = ctk.CTkButton(self.kp_birads, text=v, command=lambda v=v: self._kp_wert("acr", v), **bk)
            b.pack(side="left", padx=1)
            self._kp_wert_knoepfe[("acr", v)] = b
        ctk.CTkLabel(self.kp_birads, text="BI-RADS", font=kf, text_color=KP_LEISE).pack(side="left", padx=(10, 3))
        for v in "0123456":
            b = ctk.CTkButton(self.kp_birads, text=v, command=lambda v=v: self._kp_wert("birads", v), **bk)
            b.pack(side="left", padx=1)
            self._kp_wert_knoepfe[("birads", v)] = b
        # Ja/Nein-Leiste statt messagebox
        self.kp_frage_leiste = ctk.CTkFrame(self.kp_fuss, fg_color="#FFF4D6", corner_radius=3, border_width=1,
                                            border_color="#E8C46A")
        self.kp_frage_label = ctk.CTkLabel(self.kp_frage_leiste, text="", font=kf, text_color=KP_TEXT, anchor="w",
                                           justify="left", wraplength=360)
        self.kp_frage_label.pack(side="left", padx=8, pady=4, fill="x", expand=True)
        fk = dict(width=52, height=22, font=kf, corner_radius=3, border_width=1, border_color=KP_RAND)
        ctk.CTkButton(self.kp_frage_leiste, text="Nein", command=lambda: self._kp_antwort(0), fg_color=KP_KNOPF,
                      hover_color=KP_KNOPF_HOVER, text_color=KP_TEXT, **fk).pack(side="right", padx=(2, 6))
        ctk.CTkButton(self.kp_frage_leiste, text="Ja", command=lambda: self._kp_antwort(1), fg_color=KP_AKZENT,
                      hover_color="#185AB0", text_color="#FFFFFF", **fk).pack(side="right", padx=2)
        # eine Statuszeile (Warnungen/Hinweise, nur wenn nötig)
        self.kp_status = ctk.CTkLabel(self.kp_fuss, text="", font=kf, text_color=KP_LEISE, anchor="w", height=18)
        self.kp_knopfzeile = ctk.CTkFrame(self.kp_fuss, fg_color=KP_BG, corner_radius=0)
        self.kp_knopfzeile.pack(side="bottom", fill="x", padx=6, pady=(2, 6))
        kw = dict(height=26, font=kf, corner_radius=3, fg_color=KP_KNOPF, hover_color=KP_KNOPF_HOVER, text_color=KP_TEXT,
                  border_width=1, border_color=KP_RAND)
        self.kp_btn_uebernehmen = ctk.CTkButton(self.kp_knopfzeile, text="Übernehmen", width=98,
                                                command=self._kp_uebernehmen,
                                                **dict(kw, fg_color=KP_AKZENT, hover_color="#185AB0", text_color="#FFFFFF",
                                                       border_color=KP_AKZENT))
        self.kp_btn_struktur = ctk.CTkButton(self.kp_knopfzeile, text="Neu strukturieren", width=122,
                                             command=self.befund_umbauen, **kw)
        self.kp_btn_zurueck = ctk.CTkButton(self.kp_knopfzeile, text="Zurück", width=66, command=self.befund_zuruecksetzen,
                                            **kw)
        self.kp_btn_menue = ctk.CTkButton(self.kp_knopfzeile, text="⋯", width=34, command=self.kp_menue, **kw)
        for b in (self.kp_btn_uebernehmen, self.kp_btn_struktur, self.kp_btn_zurueck):
            b.pack(side="left", padx=(0, 6))
        self.kp_btn_menue.pack(side="right")
        self.kp_knoepfe = [self.kp_btn_uebernehmen, self.kp_btn_struktur, self.kp_btn_zurueck, self.kp_btn_menue]
        self._kp_vordergrund_var = tk.BooleanVar(value=bool(einstellung_lesen("kp_vordergrund", False)))
        self._kp_umbau_var = tk.BooleanVar(value=bool(einstellung_lesen("kp_nach_diktat_umbauen", True)))
        self._kp_mic_var = tk.StringVar(value=self.default_device_name)
        self._kp_widgets = self._kp_bereit = True
        self.bind("<Configure>", self._kp_geometrie_merken, add="+")
        self.after(60, self._kp_start)
        self.after(2000, self._kp_takt)

    # ── Ansicht wählen / umschalten ──
    def _kp_liste(self):
        liste = list(getattr(CFG, "kompakt", list(_kp.KOMPAKT_STANDARD)))
        if os.environ.get("RAKSCRIBE_SELFTEST") and os.environ.get("KAISCRIBE_KOMPAKT") is not None:
            liste = list(_senf.kuerzel_liste(os.environ.get("KAISCRIBE_KOMPAKT"), standard=()))   # nur UI-Test
        return liste

    def _kp_gemerkt(self):
        g = einstellung_lesen("kp_ansicht", {})
        return g if isinstance(g, dict) else {}

    def _kp_start(self):
        """Start (auch minimiert wartend): die Ansicht des zuletzt diktierenden Kürzels – kein Umspringen beim Öffnen."""
        benutzer = str(einstellung_lesen("kp_letzter_benutzer", "") or "")
        an = _kp.ansicht(benutzer, self._kp_liste(), self._kp_gemerkt()) == _kp.KOMPAKT if benutzer else \
            self._kp_gemerkt().get("") == _kp.KOMPAKT
        if an:
            self._kp_umschalten(True, f"Start, zuletzt {benutzer or '–'}")
        else:
            self._nb_start()             # kaiscribe-startansicht-n1

    def _kp_ansicht_fuer(self, a):
        """Neuer CAS-Auftrag: Ansicht nach Kürzel (config.ini KOMPAKT bzw. Peters gemerkte Wahl)."""
        benutzer = str(getattr(a, "benutzer", "") or "")
        if benutzer:
            einstellung_schreiben("kp_letzter_benutzer", benutzer)
        an = _kp.ansicht(benutzer, self._kp_liste(), self._kp_gemerkt()) == _kp.KOMPAKT
        self._kp_umschalten(an, f"Kürzel {benutzer or '–'}", vorschlag=False)

    def _kp_neuer_fall(self, a):
        """Neuer CAS-Auftrag angenommen: Kompakt-Stand des vorigen Falls verwerfen."""
        self._kp_t0 = time.time()
        self._kp_vorschlag_text, self._kp_geleert, self._kp_erst_vorschlag = None, False, False
        self._kp_senf_v, self._kp_senf_gesehen, self._kp_vara_eingebaut = None, set(), False
        self._kp_zeiten, self._kp_warnungen, self._kp_pruef_zeit = {}, {}, None
        self._kp_vorschlag_n, self._kp_herkunft_text = 0, ""
        self._kp_senf_zeilen = []
        if getattr(self, "_kompakt", False):
            self._kp_kopf_aktualisieren()
            self._kp_vorschlag_pruefen("Auftrag")
            self._kp_lampe_aktualisieren()

    def _kp_fall_ende(self):
        """Auftrag zu Ende (EOL/Abbrechen): Kopf „bereit“, Lämpchen grau."""
        self._kp_vorschlag_text, self._kp_geleert, self._kp_erst_vorschlag = None, False, False
        self._kp_warnungen = {}
        self._kp_senf_zeilen = []
        if getattr(self, "_kompakt", False):
            self._kp_kopf_aktualisieren()
            self._kp_status_zeigen()
            self._kp_lampe_aktualisieren()

    def _kp_wahl(self, ansicht):
        """⋯-Menü „Vollansicht“ bzw. ☰-Menü „Kompaktansicht“: wirkt sofort, gemerkt für dieses Kürzel."""
        a = getattr(self, "_cas", None)
        k = str(getattr(a, "benutzer", "") or einstellung_lesen("kp_letzter_benutzer", "") or "").strip().lower()
        g = self._kp_gemerkt()
        g[k] = ansicht
        einstellung_schreiben("kp_ansicht", g)
        self._kp_umschalten(ansicht == _kp.KOMPAKT, f"Menü, gemerkt für {k or 'ohne Kürzel'}")

    def _kp_umschalten(self, an, grund="", vorschlag=True):
        if not getattr(self, "_kp_bereit", False):
            return
        an = bool(an)
        if an == bool(getattr(self, "_kompakt", False)):
            return
        self._kompakt = an
        if getattr(self, "_kp_widgets", False):
            try:
                self._kp_layout(an)
            except Exception:
                log_exception("[KOMPAKT] Ansicht umschalten")
        log(f"[KOMPAKT] Ansicht: {'Kompakt' if an else 'Voll'}" + (f" ({grund})" if grund else ""))
        if an:
            self._kp_kopf_aktualisieren()
            if vorschlag and getattr(self, "_cas", None) is not None:
                self._kp_vorschlag_pruefen("Ansicht")
            self._kp_lampe_aktualisieren()
        elif getattr(self, "_cas", None) is not None:
            if getattr(self, "_kp_kette", False) and not getattr(self, "_nb_ansicht", False):
                self._nb, self._nb_warten, self._kp_kette = None, [], False   # kp-evolution: Vollansicht = alter Weg
            self._cas_band_zeigen()
            self._ibl_band_zeigen()
            v = getattr(self, "_senf", None)
            if v is not None and v.zustand:
                self._senf_zeigen(v.zustand, v.text)
            self._cas_hinweise_zeigen(getattr(self, "_cas_hinweise", []))

    def _kp_layout(self, an):
        rc, rt = self._right_card, self.result_text
        tb = rt._textbox
        if an:
            try:
                if self.state() == "zoomed":
                    self.state("normal")
                self._voll_geo = self.geometry()
            except Exception:
                pass
            for w in (self._kopf_frame, self._kopf_linie, self.cas_band, self.senf_zeile, self.bestaetigung_band,
                      self._right_head, self._right_foot) + tuple(getattr(rc, "linien", ())):
                w.pack_forget()
            self._left_card.grid_remove()
            rc.grid_configure(column=0, columnspan=2, padx=0)
            self.main_container.pack_configure(padx=0, pady=0)
            rc.configure(fg_color=KP_BG, corner_radius=0, border_width=0)
            self.kp_kopf.pack(fill="x", before=rt)
            self.kp_fuss.pack(side="bottom", fill="x", before=rt)
            rt.pack_configure(padx=6, pady=(0, 2))
            rt.configure(font=(UI_FONT, KP_SCHRIFT_PX), fg_color=KP_FELD, text_color=KP_TEXT, border_width=1,
                         border_color=KP_RAND, corner_radius=2, scrollbar_button_color=KP_RAND,
                         scrollbar_button_hover_color=KP_LEISE)
            tb.configure(spacing2=1, padx=8, pady=6, insertbackground=KP_TEXT, selectbackground=KP_MARKIERUNG,
                         selectforeground=KP_TEXT)
            tb.tag_configure("md_title", font=(UI_FONT, KP_SCHRIFT_PT + 1, "bold"), foreground=KP_TITEL, spacing1=2,
                             spacing3=3)
            tb.tag_configure("md_title_n", font=(UI_FONT, KP_SCHRIFT_PT + 1, "bold"), foreground=KP_TITEL, spacing1=12,
                             spacing3=3)
            tb.tag_configure("md_head", font=(UI_FONT, KP_SCHRIFT_PT, "bold"), foreground="#3C4043", spacing1=6,
                             spacing3=2)
            tb.tag_configure(MARKIERUNG_TAG, background=KP_MARKIERUNG)
            tb.tag_configure(KP_PRUEF_TAG, foreground=KP_ROT)
            self.configure(fg_color=KP_BG)
            self.title(f"KaiScribe {app_version()} – Kompakt")
            self.minsize(380, 360)
            self.geometry(str(einstellung_lesen("kp_geometrie", KP_GEOMETRIE) or KP_GEOMETRIE))
            self._kp_vordergrund_setzen()
            self._kp_fuss_ordnen()
        else:
            for w in (self.kp_kopf, self.kp_fuss, self.kp_birads):
                w.pack_forget()
            self.kp_tipp.place_forget()
            rc.configure(fg_color=BGC_CARD, corner_radius=14, border_width=1)
            l1, l2 = getattr(rc, "linien", (None, None))
            if l1 is not None:
                l1.pack(fill="x", padx=1, before=rt)
                self._right_head.pack(fill="x", padx=16, pady=(8, 0), before=l1)
                self._right_foot.pack(side="bottom", fill="x", padx=1, pady=(0, 1), before=rt)
                l2.pack(side="bottom", fill="x", padx=1, before=rt)
            rt.pack_configure(padx=10, pady=8)
            rt.configure(font=(UI_FONT, 15), fg_color="transparent", text_color=TEXT_PRIMARY, border_width=0,
                         corner_radius=6, scrollbar_button_color=BORDER_STRONG)
            tb.configure(spacing2=3, padx=10, pady=8, insertbackground=TEXT_PRIMARY)
            tb.tag_configure("md_title", font=(UI_FONT, 17, "bold"), foreground=ACCENT_PURPLE, spacing1=2, spacing3=6)
            tb.tag_configure("md_title_n", font=(UI_FONT, 17, "bold"), foreground=ACCENT_PURPLE, spacing1=22, spacing3=6)
            tb.tag_configure("md_head", font=(UI_FONT, 15, "bold"), foreground="#FFFFFF", spacing1=12, spacing3=4)
            tb.tag_configure(MARKIERUNG_TAG, background=MARKIERUNG_FARBE)
            tb.tag_configure(KP_PRUEF_TAG, foreground=RECORDING_RED)
            self.main_container.pack_configure(padx=18, pady=16)
            self._left_card.grid()
            rc.grid_configure(column=1, columnspan=1, padx=(8, 0))
            self._kopf_frame.pack(fill="x", before=self.main_container)
            self._kopf_linie.pack(fill="x", before=self.main_container)
            self.configure(fg_color=BGC_MAIN)
            self.title(f"KaiScribe {app_version()} – Röntgen am Kai")
            self.minsize(900, 600)
            self.geometry(getattr(self, "_voll_geo", None) or "1240x820")
            self.attributes("-topmost", False)

    def _kp_geometrie_merken(self, evt=None):
        if not getattr(self, "_kompakt", False) or (evt is not None and evt.widget is not self):
            return
        if getattr(self, "_kp_geo_after", None) is not None:
            try:
                self.after_cancel(self._kp_geo_after)
            except Exception:
                pass

        def speichern():
            self._kp_geo_after = None
            try:
                if getattr(self, "_kompakt", False) and self.state() == "normal":
                    geo = self.geometry()
                    if geo != einstellung_lesen("kp_geometrie", None):
                        einstellung_schreiben("kp_geometrie", geo)   # Position + Größe je Windows-Benutzer
            except Exception:
                pass
        self._kp_geo_after = self.after(800, speichern)

    def _kp_vordergrund_setzen(self):
        try:
            self.attributes("-topmost", bool(getattr(self, "_kompakt", False) and self._kp_vordergrund_var.get()))
        except Exception:
            pass

    def _kp_vordergrund_umschalten(self):
        einstellung_schreiben("kp_vordergrund", bool(self._kp_vordergrund_var.get()))
        self._kp_vordergrund_setzen()

    def _kp_umbau_umschalten(self):
        einstellung_schreiben("kp_nach_diktat_umbauen", bool(self._kp_umbau_var.get()))

    # ── ⋯-Menü (Dropdown im Fenster) ──
    def kp_menue(self):
        mk = dict(tearoff=0, bg="#FFFFFF", fg=KP_TEXT, activebackground=KP_KNOPF_HOVER, activeforeground=KP_TEXT,
                  selectcolor=KP_TEXT, bd=1, font=(UI_FONT, KP_KOPF_PT))
        m = tk.Menu(self, **mk)
        m.add_command(label="Vollansicht", command=lambda: self._kp_wahl(_kp.VOLL))
        m.add_checkbutton(label="Immer im Vordergrund", variable=self._kp_vordergrund_var,
                          command=self._kp_vordergrund_umschalten)
        if not self._kp_kette_aktiv():   # kp-evolution-kompakt-n1: mit gemeinsamer Kette ohne KI-Umbau
            m.add_checkbutton(label="Nach Diktat neu strukturieren", variable=self._kp_umbau_var,
                              command=self._kp_umbau_umschalten)
        m.add_separator()
        m.add_command(label="Befund kopieren", command=self.befund_kopieren_knopf)
        m.add_command(label="Feld leeren", command=self.befund_leeren)   # kompakt-handy-n1: deutsch statt „Clear all“
        if getattr(self, "_cas", None) is not None:
            m.add_command(label=f"CAS-Diktat {self._cas.nr} abbrechen", command=self.cas_abbrechen)
        m.add_separator()
        mic = tk.Menu(m, **mk)
        self._kp_mic_var.set(self.device_dropdown.get())
        for name in self.device_names:
            mic.add_radiobutton(label=name, variable=self._kp_mic_var, value=name,
                                command=lambda n=name: (self.device_dropdown.set(n), self.on_device_changed(n)))
        m.add_cascade(label="Mikrofon", menu=mic)
        ein = tk.Menu(m, **mk)
        ein.add_checkbutton(label="IB-Lab-Bausteine übernehmen", variable=self.ibl_var, command=self._ibl_umgeschaltet)
        ein.add_checkbutton(label="Diktat in den Befund: Satzanfang groß", variable=self.gross_satzanfang_var,
                            command=lambda: einstellung_schreiben("gross_satzanfang", bool(self.gross_satzanfang_var.get())))
        self.autostart_var.set(self._autostart.an())
        ein.add_checkbutton(label="Mit Windows starten (wartet minimiert)", variable=self.autostart_var,
                            command=self._autostart_umschalten, state="normal" if self._exe_pfad else "disabled")
        ein.add_checkbutton(label="Nach CAS-Befund minimieren", variable=self.nach_cas_minimieren_var,
                            command=lambda: einstellung_schreiben("cas_minimieren", bool(self.nach_cas_minimieren_var.get())))
        ein.add_checkbutton(label="SpeechMike-Steuerung (Tasten + Lämpchen)", variable=self.speechmike_var,
                            command=self._speechmike_umschalten)
        m.add_cascade(label="Einstellungen", menu=ein)
        m.add_command(label="Schlüssel-Datei laden…", command=self.load_key_dialog)
        m.add_command(label="Audio-Datei laden… (statt Aufnahme)", command=self.audio_laden)
        m.add_separator()
        m.add_command(label=f"KaiScribe {app_version()} · F10 Aufnahme · F9 Neu · SpeechMike wie gewohnt", state="disabled")
        self._kp_menue_offen = m
        try:
            m.update_idletasks()
            x = self.kp_btn_menue.winfo_rootx() + self.kp_btn_menue.winfo_width() - m.winfo_reqwidth()
            y = self.kp_btn_menue.winfo_rooty() - m.winfo_reqheight() - 2
            m.tk_popup(max(0, x), max(0, y))
        finally:
            m.grab_release()

    # ── Kopf, Lämpchen, Statuszeile, Fragen ──
    def _kp_kopf_aktualisieren(self):
        a = getattr(self, "_cas", None)
        text = _kp.kopf_text(a.nr, a.labels()) if a is not None else "KaiScribe – bereit"
        self._kp_kopf = text
        lbl = getattr(self, "kp_kopf_label", None)
        if lbl is not None:
            try:
                lbl.configure(text=text)
            except Exception:
                pass
        self._kp_schein_start(a)
        self._kp_schein_zeigen()
        self._kp_fuss_ordnen()

    # ── Kanban #712: Fragestellung „laut Schein“ (kompakt.schein_frage) – eigenes Label, nie Teil von _kp_kopf/Befund ──
    def _kp_schein_start(self, a):
        """Je Auftrag einmal: Schein-Datei im Hintergrund lesen (nur Kompaktansicht). Auftrag zu → Frage weg."""
        aid = a.auftrag_id if a is not None and getattr(self, "_kompakt", False) else None
        if aid == getattr(self, "_kp_schein_aid", None):
            return
        self._kp_schein_aid, self._kp_schein_text = aid, ""
        ordner = getattr(CFG, "schein_ordner", _kp.SCHEIN_ORDNER_STANDARD)
        if aid is not None and _senf.ordner_kandidaten(ordner):
            self._kp_schein_lesen(aid, a.nr, ordner, _kp.SCHEIN_VERSUCHE)

    def _kp_schein_lesen(self, aid, nr, ordner, rest):
        if aid != getattr(self, "_kp_schein_aid", None):
            return                           # Auftrag zu Ende oder ein neuer offen
        lauf = {"art": None, "d": None}

        def arbeit():
            try:
                art, lauf["d"] = _senf.lesen(ordner, nr)
            except Exception:
                art = "aus"
            lauf["art"] = art
        t0 = time.time()
        _senf._thread_starten(arbeit)

        def schauen():
            if aid != getattr(self, "_kp_schein_aid", None):
                return
            if lauf["art"] is None and time.time() - t0 <= _senf.LESE_FRIST_S:
                self.after(_senf.PRUEF_MS, schauen)
                return
            if lauf["art"] == "da":
                self._kp_schein_text = _kp.schein_frage(lauf["d"])
                log(f"[SCHEIN] {nr}: Fragestellung {len(self._kp_schein_text)} Zeichen")
                self._kp_schein_zeigen()
            elif lauf["art"] == "fehlt" and rest > 1:   # noch nicht gelesen; kein Laufwerk/zäh → nicht weiter fragen
                self.after(_kp.SCHEIN_NOCHMAL_S * 1000, lambda: self._kp_schein_lesen(aid, nr, ordner, rest - 1))
        self.after(_senf.PRUEF_MS, schauen)

    def _kp_schein_zeigen(self):
        lbl = getattr(self, "kp_schein_label", None)
        if lbl is None:
            return
        try:
            text = _kp.frage_kurz(getattr(self, "_kp_schein_text", ""), getattr(self, "_kp_kopf", ""))
            lbl.configure(text=text)
            if text:
                lbl.pack(side="left", padx=(0, 4))
            else:
                lbl.pack_forget()
        except Exception:
            log_exception("[SCHEIN] Anzeige")

    def _kp_mammo(self):
        a = getattr(self, "_cas", None)
        return a is not None and _kp.vara_erwartet(a.leistungen or [])

    def _kp_fuss_ordnen(self):
        """Leisten über den Knöpfen in fester Reihenfolge: BI-RADS (nur Mammo) · Frage · Statuszeile (nur wenn nötig)."""
        if not getattr(self, "_kp_widgets", False):
            return
        try:
            for w in (self.kp_birads, self.kp_frage_leiste, self.kp_status):
                w.pack_forget()
            if not getattr(self, "_kompakt", False):
                return
            if self._kp_mammo():
                rt = getattr(self, "result_text", None)
                if rt is not None and hasattr(rt, "winfo_exists"):
                    self.kp_birads.pack(side="top", fill="x", pady=(0, 2), before=rt)
                else:
                    self.kp_birads.pack(side="top", fill="x", pady=(0, 2))
                self._kp_leiste_markieren()
            if getattr(self, "_kp_frage_var", None) is not None:
                self.kp_frage_leiste.pack(side="top", fill="x", padx=6, pady=(3, 0))
            if self._kp_status_text():
                self.kp_status.pack(side="top", fill="x", padx=8, pady=(2, 0))
        except Exception:
            log_exception("[KOMPAKT] Fußleiste")

    def _kp_status_text(self):
        if getattr(self, "_kp_tipp_an", False):      # kompakt-handy-n1: Lämpchen-Detail unten statt über dem Titel
            return getattr(self, "_kp_lampe_text", "") or "Vorschlag · IB Lab · Vara: kein CAS-Diktat offen"
        t = getattr(self, "_kp_meldung_text", "")
        if t:
            return t
        w = [h for k in ("cas", "ibl", "senf") for h in (getattr(self, "_kp_warnungen", {}) or {}).get(k, [])]
        if not w:
            return ""
        return "⚠ " + w[0].lstrip("⚠ ").strip() + (f"  (+{len(w) - 1})" if len(w) > 1 else "")

    def _kp_status_zeigen(self):
        lbl = getattr(self, "kp_status", None)
        t = self._kp_status_text()
        if lbl is not None:
            art = getattr(self, "_kp_meldung_art", "info") if getattr(self, "_kp_meldung_text", "") else "warn"
            farbe = {"info": KP_LEISE, "ok": "#1E7B3C", "warn": KP_GELB, "fehler": KP_ROT}.get(art, KP_LEISE)
            if t.startswith("⚠") and art != "fehler":
                farbe = KP_ROT if ("bitte prüfen" in t or "Prüfzeile" in t) else KP_GELB
            try:
                lbl.configure(text=t if len(t) <= 120 else t[:118].rstrip() + "…", text_color=farbe)
            except Exception:
                pass
        self._kp_fuss_ordnen()

    def _kp_meldung(self, text, art="info", ms=None):
        """Einzeilige Meldung in der Fußleiste (statt messagebox/Statuspille)."""
        t = _senf.ohne_senf_wort(" ".join(str(text or "").split()))   # senf-rahmen-ohne-wort-n1
        self._kp_meldung_nr = getattr(self, "_kp_meldung_nr", 0) + 1
        nr = self._kp_meldung_nr
        self._kp_meldung_text, self._kp_meldung_art = t, art
        if art in ("warn", "fehler"):
            log(f"[KOMPAKT] Meldung ({art}): {t[:160]}")
        self._kp_status_zeigen()
        ms = ms or (15000 if art == "fehler" else KP_HINWEIS_MS)
        self.after(ms, lambda: getattr(self, "_kp_meldung_nr", 0) == nr and self._kp_meldung_weg())

    def _kp_meldung_weg(self):
        self._kp_meldung_text = ""
        self._kp_status_zeigen()

    def _kp_warnung_setzen(self, art, hinweise):
        w = getattr(self, "_kp_warnungen", None)
        if not isinstance(w, dict):
            w = self._kp_warnungen = {}
        w[art] = [_senf.ohne_senf_wort(h) for h in (hinweise or []) if h]   # senf-rahmen-ohne-wort-n1: Fußleiste
        self._kp_status_zeigen()

    def _kp_frage(self, text):
        """Ja/Nein im Fenster (statt askyesno): wartet wie ein Dialog (wait_variable), das Fenster bleibt bedienbar."""
        if getattr(self, "_kp_frage_var", None) is not None:
            log("[KOMPAKT] Frage übersprungen – eine andere wartet noch")
            return False
        var = tk.IntVar(master=self, value=-1)
        self._kp_frage_var = var
        t = " ".join(str(text or "").split())
        self._kp_frage_text = t
        log(f"[KOMPAKT] Frage im Fenster: {t[:120]}")
        try:
            self.kp_frage_label.configure(text=t[:300])
            self._kp_fuss_ordnen()
            try:
                self.deiconify()
                self.wait_variable(var)
            except Exception:              # Fenster wird gerade geschlossen → wie „Nein“
                log_exception("[KOMPAKT] Frage im Fenster")
        finally:
            self._kp_frage_var, self._kp_frage_text = None, ""
            self._kp_fuss_ordnen()
        log(f"[KOMPAKT] Antwort: {'Ja' if var.get() == 1 else 'Nein'}")
        return var.get() == 1

    def _kp_antwort(self, wert):
        var = getattr(self, "_kp_frage_var", None)
        if var is not None:
            var.set(int(wert))

    def _kp_tipp(self, zeigen):
        """Lämpchen-Detail (Drüberfahren/Klick): in der Statuszeile unten – das frühere Schild oben rechts verdeckte den
        Befundtitel (Peter-Screenshot 05.12.2026, kaiscribe-kompakt-handy-n1)."""
        self._kp_tipp_an = bool(zeigen) and getattr(self, "_kompakt", False)
        tip = getattr(self, "kp_tipp", None)
        try:
            if tip is not None:
                tip.place_forget()
        except Exception:
            pass
        self._kp_status_zeigen()

    def _kp_rand(self, raw):
        """Aufnahme-Zustand dezent: roter Rand am Textfeld während der Aufnahme, orange in der Pause."""
        if not getattr(self, "_kompakt", False) or not getattr(self, "_kp_widgets", False):
            return
        farbe, breite = {"RECORDING": (KP_ROT, 2), "PAUSED": ("#E37400", 2), "PROCESSING": (KP_AKZENT, 1)}.get(
            raw, (KP_RAND, 1))
        try:
            self.result_text.configure(border_color=farbe, border_width=breite)
        except Exception:
            pass

    def _kp_takt(self):
        try:
            if getattr(self, "_kompakt", False):
                self._kp_lampe_aktualisieren()
                if self._kp_mammo():
                    self._kp_leiste_markieren()
        finally:
            self.after(2000, self._kp_takt)

    # ── Lämpchen (Nachtrag 2) ──
    def _kp_lampe_zustaende(self):
        a = getattr(self, "_cas", None)
        z = {q: _kp.NICHT for q in _kp.QUELLEN}
        gruende, zeiten = {}, dict(getattr(self, "_kp_zeiten", {}) or {})
        if a is None:
            return z, zeiten, gruende
        alt = time.time() - float(getattr(self, "_kp_t0", 0) or time.time())
        v = getattr(self, "_senf", None)
        d = getattr(v, "daten", None) if v is not None else None
        if _senf.aktiv(a.benutzer, getattr(CFG, "senf_anzeige", list(_senf.SENF_ANZEIGE_STANDARD))) and v is not None:
            st = str((d or {}).get("status") or "").strip().lower()
            if v.zustand == _senf.FERTIG:
                z["senf"] = _kp.EINGEBAUT if getattr(self, "_kp_senf_v", None) == v.fertig_v else _kp.DA
            elif v.zustand == _senf.KEIN:
                if st == "uebersprungen":
                    gruende["senf"] = "übersprungen"
                else:
                    z["senf"], gruende["senf"] = _kp.FEHLER, (st or "Zeitüberschreitung")
            elif v.zustand == "aus":
                z["senf"], gruende["senf"] = _kp.FEHLER, "Ablage nicht erreichbar"
            else:
                z["senf"] = _kp.WARTET
        leistungen = a.leistungen or []
        erw = _kp.ibl_erwartet(leistungen, RADIOLOGY_TEMPLATES) if self._ibl_an() else set()
        bs = self._ibl_bausteine() if self._ibl_an() else []
        da = {str(b.modul or "").upper() for b in bs}
        fertig = False
        if bs:
            im = getattr(self, "_ibl_im_befund", {}) or {}
            fertig = all(im.get(b.schluessel) == b.version for b in bs if _ibl.hat_inhalt(b))
        z["ibl"], g = _kp.ibl_zustand(erw, da, fertig, alt)   # kp-lampe-ibl-n1: vermutete Module halten nie auf gelb
        if g:
            gruende["ibl"] = g
        if _kp.vara_erwartet(leistungen):
            if d is not None and _kp.senf_hat_vara(d):
                z["vara"] = _kp.EINGEBAUT if getattr(self, "_kp_vara_eingebaut", False) else _kp.DA
            elif z["senf"] == _kp.FEHLER:
                z["vara"], gruende["vara"] = _kp.FEHLER, "kein Vorschlag"
            elif alt >= _kp.VARA_FRIST_S:
                z["vara"], gruende["vara"] = _kp.FEHLER, "nach 15 min noch nichts"
            else:
                z["vara"] = _kp.WARTET
        for q, w in z.items():
            if w == _kp.EINGEBAUT and q not in zeiten:
                zeiten[q] = time.strftime("%H:%M")
        self._kp_zeiten = zeiten
        return z, zeiten, gruende

    def _kp_lampe_aktualisieren(self):
        try:
            z, zeiten, gruende = self._kp_lampe_zustaende()
            farbe = _kp.lampe(z)
            text = _kp.lampe_text(z, zeiten, gruende)
        except Exception:
            log_exception("[KOMPAKT] Lämpchen")
            return
        if farbe != getattr(self, "_kp_lampe", None):
            log(f"[KOMPAKT] Lämpchen {farbe}: {text}")
        self._kp_lampe, self._kp_lampe_text, self._kp_lampe_z = farbe, text, z
        c = getattr(self, "kp_lampe", None)
        if c is not None:
            try:
                c.itemconfigure(self.kp_lampe_oval, fill=_kp.FARBEN[farbe])
                if getattr(self, "kp_tipp", None) is not None and self.kp_tipp.winfo_ismapped():
                    self.kp_tipp.configure(text=text)
            except Exception:
                pass

    # ── Vorbefüllung ──
    def _kp_unberuehrt(self):
        """Steht genau der letzte Kompakt-Vorschlag im Feld (nichts editiert, nichts diktiert)?"""
        v = getattr(self, "_kp_vorschlag_text", None)
        if not v or not getattr(self, "_kompakt", False):
            return False
        try:
            return (self.result_text.get("1.0", "end-1c") == v
                    and not self.transcript_text.get("1.0", "end-1c").strip())
        except Exception:
            return False

    def _kp_spaeter(self):
        """Aufnahme/Verarbeitung läuft → nie jetzt umbauen; in 1 s erneut (einmal geplant)."""
        if getattr(self, "_kp_spaeter_geplant", False):
            return
        self._kp_spaeter_geplant = True

        def los():
            self._kp_spaeter_geplant = False
            if getattr(self, "_cas", None) is not None and not self._kp_vorschlag_pruefen("nachgeholt"):
                self._ibl_auto_nachtragen()
        self.after(1000, los)

    def _kp_senf_markieren(self):
        """senf-vorschlag-wie-sm-n1: Zeilen, die noch genau so dastehen wie aus dem Senf übernommen, senf-gelb hinterlegen
        (nur Anzeige; Geändertes/Diktiertes verliert die Farbe). → Zahl der markierten Zeilen."""
        tb = getattr(getattr(self, "result_text", None), "_textbox", None)
        if tb is None:
            return 0
        try:
            tb.tag_configure(KP_SENF_TAG, background=KP_SENF_BG)
            tb.tag_remove(KP_SENF_TAG, "1.0", "end")
            zeilen = set(getattr(self, "_kp_senf_zeilen", ()) or ()) if getattr(self, "_kompakt", False) else set()
            n = 0
            if zeilen:
                last = int(tb.index("end-1c").split(".")[0])
                for ln in range(1, last + 1):
                    if tb.get(f"{ln}.0", f"{ln}.end").strip() in zeilen:
                        tb.tag_add(KP_SENF_TAG, f"{ln}.0", f"{ln}.end")
                        n += 1
                tb.tag_lower(KP_SENF_TAG)
            self._kp_senf_markiert = n
            return n
        except Exception:
            return 0

    def _kp_senf_daten(self):
        v = getattr(self, "_senf", None)
        d = getattr(v, "daten", None) if v is not None else None
        return d if (isinstance(d, dict) and str(d.get("status") or "").strip().lower() == _senf.FERTIG) else None

    def _kp_vorschlag_pruefen(self, grund=""):
        """Kompakt + offener CAS-Auftrag: Vorschlag (neu) ins Feld, solange Peter nichts geändert hat. Geändert → sein Text
        bleibt; neue Senf-Punkte nur als Prüfzeilen (_kp_senf_nachtragen), IB-Lab-Nachzügler über den bisherigen Weg.
        → True = erledigt (bzw. später), False = Feld gehört Peter (alter Weg darf sichtbar nachtragen)."""
        if not getattr(self, "_kompakt", False):
            return False
        a = getattr(self, "_cas", None)
        if a is None:
            return False
        if (self._job.zustand not in (_js.READY, _js.ERROR) or getattr(self, "_maske_lauf", False)
                or getattr(self, "_erg_offen", 0)):
            self._kp_spaeter()
            return True
        jetzt = self.result_text.get("1.0", "end-1c")
        leer = not jetzt.strip() and not self.transcript_text.get("1.0", "end-1c").strip()
        if not (self._kp_unberuehrt() or leer):
            self._kp_senf_nachtragen()
            self._kp_lampe_aktualisieren()
            return False
        if leer and getattr(self, "_kp_geleert", False):
            return False                        # „Clear all“: bleibt leer bis zum nächsten Fall
        v = self._kp_vorschlag_bauen(a)
        if v is None or not v.text:
            self._kp_lampe_aktualisieren()
            return False
        self._kp_senf_zeilen = list(getattr(v, "senf_zeilen", []) or [])   # senf-vorschlag-wie-sm-n1: Farbe
        if v.text != jetzt:
            gesichert = self._markierung_sichern()
            try:
                cur = self.result_text._textbox.index("insert")
            except Exception:
                cur = None
            self._feld_setzen(v.text, jetzt)      # Strg+Z holt den Stand davor
            self._markierung_wiederherstellen(gesichert)
            if cur:
                try:
                    self.result_text._textbox.mark_set("insert", cur)
                except Exception:
                    pass
        self._kp_vorschlag_text = v.text
        self._rho_sehen(v.text)
        self._kp_kette_start(a, v.text)       # kaiscribe-kp-evolution-kompakt-n1: gemeinsame Kette ab dem Vorschlag
        self._stand_ks, self._transkript_ks, self._fehl_stand = v.text, "", None
        if getattr(self, "_stand_erst", None) is None or getattr(self, "_kp_erst_vorschlag", False) \
                or getattr(self, "_stand_erst_geruest", False):
            self._stand_erst, self._kp_erst_vorschlag, self._stand_erst_geruest = v.text, True, False
        self._ibl_lauf_auftrag = a.auftrag_id
        self._ibl_im_befund = dict(v.ibl.behandelt) if v.ibl is not None else {}
        self._ibl_zeilen = {k: list(z) for k, z in v.ibl.eingesetzt.items()} if v.ibl is not None else {}
        self._ibl_geruest_text = None
        self._befund_wartet, self._gesendet = True, False
        d = self._kp_senf_daten()
        self._kp_senf_v = _senf.datei_v(d) if (d is not None and v.senf_v is not None) else None
        if d is not None:
            self._kp_senf_v = getattr(getattr(self, "_senf", None), "fertig_v", self._kp_senf_v)
            self._kp_senf_gesehen = _kp.senf_schluessel(d, a.leistungen) | _kp.senf_auffaellig_schluessel(d, a.leistungen)
        self._kp_vara_eingebaut = bool(v.vara)
        self._kp_warnung_setzen("ibl", [h for h in v.hinweise if h.startswith("⚠") or "bitte prüfen" in h])
        self._kp_warnung_setzen("senf", list(getattr(v, "senf_hinweise", []) or []))   # lws-becken-n1: Senf → Fußleiste
        self._ibl_markieren()
        self._kp_senf_markieren()
        self._kp_vorschlag_n = getattr(self, "_kp_vorschlag_n", 0) + 1
        self._kp_herkunft, self._kp_herkunft_text = list(v.herkunft), _kp.herkunft_text(v)
        log(f"[KOMPAKT] Vorschlag {a.nr}" + (f" neu aufgebaut ({grund})" if self._kp_vorschlag_n > 1 and grund else "")
            + f": {len(v.text.splitlines())} Zeilen – {self._kp_herkunft_text}")
        self._kp_lampe_aktualisieren()
        return True

    # ── kaiscribe-kp-evolution-kompakt-n1 (Peter 18.12.2026 „kp bitte auch an der kaiscribe evolution teilhaben lassen
    # und damit den kompaktmodus verbessern“): Kompakt bleibt Peters Oberfläche, jedes Diktat rechnet dieselbe Kette wie
    # Nur Befund (nb_sitzung.Sitzung, Grundlage = Vorschlag). Schalter nur_befund_regeln.json → kompakt_kette (kp).
    def _kp_kette_start(self, a, text):
        """Vorschlag steht (neu) im Feld → Sitzung der gemeinsamen Kette dafür (bzw. keine, wenn das Kürzel sie nicht hat)."""
        kz = str(getattr(a, "benutzer", "") or "").strip().lower()
        self._kp_kette = False
        cas = self._cas_hinweis_fuer_lauf()
        if not getattr(self, "_kompakt", False) or not text.strip() or not _kp.kette_an(kz) \
                or not _kp.kette_fall(cas, RADIOLOGY_TEMPLATES):      # Mammo/DEXA: Kompakt-Weg wie bisher
            if getattr(self, "_kompakt", False) and not getattr(self, "_nb_ansicht", False):
                self._nb = None
            return False
        try:
            s = _kp.kette_sitzung(text, RADIOLOGY_TEMPLATES, cas, senf=self._nb_senf(),
                                  vorbefund=a.vorbefund() if hasattr(a, "vorbefund") else None,
                                  leistungen=list(a.leistungen or []), kuerzel=kz, nr=a.nr,
                                  ziel=(_nbf.ziel_lesen(self._nb_ziel_datei(), kz) if self._nb_schreibraum_an()
                                        else _nbf.ZIEL_VIDIERLISTE), bild=self._senf_bild())
        except Exception:
            log_exception("[KOMPAKT] gemeinsame Kette nicht gestartet – Diktat wie bisher (Ergänzung)")
            self._nb = None
            return False
        neu = getattr(self, "_nb", None) is None or str(getattr(self._nb, "nr", "")) != str(a.nr)
        self._nb, self._nb_warten, self._kp_kette = s, [], True
        if neu:
            log(f"[KOMPAKT] {a.nr} ({kz}): gemeinsame Kette an – Diktat wird wie Nur Befund eingearbeitet "
                f"(Vorschlag {len(text)} Zeichen, Vorbefund {'ja' if s.vorbefund else 'nein'})")
        return True

    def _kp_kette_cursor(self):
        """Kompakt-Kette: steht der Cursor (ohne Markierung) bewusst im Befund? → dann wie bisher wörtlich an der Stelle
        (Peter platziert selbst); Markierung → überdiktieren über die Kette; sonst Abschnitt über die Kette."""
        try:
            if self._markierung() is not None:
                return False
            z = self._einfuege_ziel_ermitteln()
            return z is not None and not getattr(self, "_ziel_text", "")
        except Exception:
            return False

    def _kp_vorschlag_bauen(self, a):
        bausteine = self._ibl_bausteine() if self._ibl_an() else []
        try:
            ctx = _pipeline_kontext(self._cas_hinweis_fuer_lauf(), self._ibl_fuer_lauf())
            ctx.log = log
            return _kp.vorschlag(a.leistungen if a.leistungen is not None else [], RADIOLOGY_TEMPLATES,  # Befundstand
                                 senf=self._kp_senf_daten(), ctx=ctx, bild=self._senf_bild(),
                                 kuerzel=getattr(a, "benutzer", ""),
                                 ibl_bausteine=bausteine,
                                 senf_im_befund=bool(getattr(CFG, "kompakt_senf_befund", False)),
                                 senf_vorschlag=bool(getattr(CFG, "kompakt_senf_vorschlag", True)),
                                 ibl_roh=list(getattr(a, "ibl", None) or []) if self._ibl_an() else [],   # ibl-auffaellig-n1
                                 ibl_vorschlag=bool(getattr(CFG, "kompakt_ibl_vorschlag", True)))
        except Exception:
            self._kp_fehler = getattr(self, "_kp_fehler", 0) + 1
            log_exception("[KOMPAKT] Vorschlag nicht gebaut")
            return None

    def _kp_senf_nachtragen(self):
        """Senf kam, nachdem Peter editiert/diktiert hat: sein Text bleibt; neue Senf-Punkte als „⚠ Prüfen: Senf …“-Zeilen
        am passenden Abschnitt (Tk-Einfügung: Cursor/Markierung bleiben stehen), nie doppelt, nie während der Aufnahme."""
        d = self._kp_senf_daten()
        a = getattr(self, "_cas", None)
        if d is None or a is None:
            return 0
        v = getattr(self, "_senf", None)
        fv = getattr(v, "fertig_v", None)
        text = self.result_text.get("1.0", "end-1c")
        senf_text = bool(getattr(CFG, "kompakt_senf_befund", False))
        einf, keys = _kp.senf_nachtrag(text, d, a.leistungen, getattr(self, "_kp_senf_gesehen", set()),
                                       nur_pruef=not senf_text)
        if not senf_text:                    # lws-becken-n1: Senf-Text nie in den Befund → Fußleiste
            v_neu = self._kp_vorschlag_bauen(a)
            if v_neu is not None:
                # senf-vorschlag-wie-sm-n1: Peter hat schon geändert → nichts „übernommen“, der Senf-Text in die Fußleiste
                self._kp_warnung_setzen("senf", list(getattr(v_neu, "senf_texte", None)
                                                     or getattr(v_neu, "senf_hinweise", []) or []))
        self._kp_senf_gesehen = set(getattr(self, "_kp_senf_gesehen", set()) or set()) | keys | \
            _kp.senf_schluessel(d, a.leistungen)
        self._kp_senf_v = fv
        if _kp.senf_hat_vara(d):
            self._kp_vara_eingebaut = True
        if not einf:
            return 0
        tb = getattr(self.result_text, "_textbox", None)
        if tb is None:
            self.result_text.delete("1.0", "end")
            self.result_text.insert("1.0", _kp.einfuegungen_anwenden(text, einf))
        else:
            n_zeilen = len(text.split("\n"))
            for pos, z in sorted(einf, key=lambda x: x[0], reverse=True):
                if pos >= n_zeilen:
                    tb.insert("end-1c", "\n" + z)
                else:
                    tb.insert(f"{pos + 1}.0", z + "\n")
        self._befund_wartet, self._gesendet = True, False
        log(f"[KOMPAKT] Senf nach Änderungen: {len(einf)} Prüfzeile(n) ergänzt, Text unverändert")
        self._kp_meldung(f"Vorschlag nachgekommen – {len(einf)} Prüfzeile(n) ergänzt, dein Text bleibt", "warn")
        return len(einf)

    def _kp_senf_neu(self):
        if getattr(self, "_kompakt", False) and getattr(self, "_cas", None) is not None:
            if not self._kp_vorschlag_pruefen("Senf"):
                self._ibl_auto_nachtragen()
            self._kp_lampe_aktualisieren()

    # ── Fußleiste: Übernehmen (mit Prüfzeilen-Schutz), BI-RADS ──
    def _kp_uebernehmen(self):
        self.befund_fertig()

    def _kp_pruef_schutz(self):
        """Stehen noch „⚠ Prüfen“-Zeilen im Befund? → erstes Übernehmen warnt (und zeigt die Zeile), ein zweites innerhalb
        KP_BESTAETIGEN_S schickt trotzdem. Nie löscht KaiScribe eine Prüfzeile selbst."""
        if not getattr(self, "_kompakt", False):
            return True
        zeilen = _kp.pruefzeilen(self.result_text.get("1.0", "end-1c"))
        if not zeilen:
            self._kp_pruef_zeit = None
            return True
        t = getattr(self, "_kp_pruef_zeit", None)
        if t is not None and time.monotonic() - t < KP_BESTAETIGEN_S:
            self._kp_pruef_zeit = None
            log(f"[KOMPAKT] Übernehmen trotz {len(zeilen)} Prüfzeile(n) bestätigt")
            return True
        self._kp_pruef_zeit = time.monotonic()
        self._kp_pruef_angehalten = getattr(self, "_kp_pruef_angehalten", 0) + 1
        log(f"[KOMPAKT] Übernehmen angehalten: {len(zeilen)} Prüfzeile(n) im Befund")
        self._kp_meldung(f"⚠ Noch {len(zeilen)} Prüfzeile(n) im Befund – bitte prüfen/löschen · "
                         "nochmals „Übernehmen“ = trotzdem senden", "warn", int(KP_BESTAETIGEN_S * 1000))
        try:
            tb = self.result_text._textbox
            pos = tb.search("⚠", "1.0", stopindex="end")
            if pos:
                tb.see(pos)
        except Exception:
            pass
        return False

    def _kp_wert(self, art, wert):
        if not self._befundfeld_frei("BI-RADS" if art == "birads" else "ACR"):
            return
        vorher = self.result_text.get("1.0", "end-1c")
        neu = _kp.wert_setzen(vorher, art, wert)
        if neu != vorher:
            self._feld_setzen(neu, vorher)
            self._befund_wartet, self._gesendet = True, False
            log(f"[KOMPAKT] {'ACR' if art == 'acr' else 'BI-RADS'} {wert} gesetzt (Leiste)")
            self._kp_leiste_markieren()
            self._kp_meldung(f"{'ACR' if art == 'acr' else 'BI-RADS'} {wert} im Ergebnis · Strg+Z = zurück", "info", 4000)

    def _kp_leiste_markieren(self):
        """Gewählte ACR-/BI-RADS-Taste sichtbar hervorheben (Wert laut Ergebnis, kompakt.werte_lesen)."""
        kn = getattr(self, "_kp_wert_knoepfe", None)
        rt = getattr(self, "result_text", None)
        if not kn or rt is None:
            return
        try:
            w = _kp.werte_lesen(rt.get("1.0", "end-1c"))
        except Exception:
            return
        for (art, v), b in kn.items():
            an = str(w.get(art) or "").upper().startswith(v)
            try:
                b.configure(fg_color=KP_AKZENT if an else KP_KNOPF, text_color="#FFFFFF" if an else KP_TEXT,
                            border_color=KP_AKZENT if an else KP_RAND)
            except Exception:
                pass

    def _kp_auto_umbau(self):
        """Nach einer Ergänzung ohne Cursor (Kompakt, Schalter an): „Neu strukturieren“ – widersprechende Normalsätze
        fliegen raus, das Ergebnis passt sich an (Restructure, Peters Diktat hat Vorrang; Strg+Z = Stand davor)."""
        if not getattr(self, "_kompakt", False) or self._job.zustand != _js.READY or getattr(self, "_erg_offen", 0):
            return
        v = getattr(self, "_kp_umbau_var", None)
        if v is not None and not v.get():
            return
        log("[KOMPAKT] Nach Diktat neu strukturieren (Ergänzung ohne Cursor)")
        self.befund_umbauen()

    def _kp_selbsttest(self):
        """Selbsttest-Felder für den Windows-UI-Test (tests/windows/exe_ui_test.py Fall K)."""
        def sichtbar(w):
            try:
                return bool(w is not None and w.winfo_ismapped())
            except Exception:
                return False
        try:
            knoepfe = [str(b.cget("text")) for b in getattr(self, "kp_knoepfe", []) if sichtbar(b)]
            tops = [w for w in self.winfo_children() if isinstance(w, tk.Toplevel)]
            return {
                "an": bool(getattr(self, "_kompakt", False)),
                "geometrie": self.winfo_geometry(),
                "kopf": getattr(self, "_kp_kopf", ""),
                "knoepfe": knoepfe,
                "schrift_px": KP_SCHRIFT_PX, "schrift_pt": KP_SCHRIFT_PT, "kopf_pt": KP_KOPF_PT,
                "befund_schrift": str(self.result_text.cget("font")),
                "lampe": getattr(self, "_kp_lampe", None),
                "lampe_text": getattr(self, "_kp_lampe_text", ""),
                "status": self._kp_status_text(),
                "frage": getattr(self, "_kp_frage_text", ""),
                "birads_sichtbar": sichtbar(getattr(self, "kp_birads", None)),
                "vorschlag_n": int(getattr(self, "_kp_vorschlag_n", 0)),
                "herkunft": getattr(self, "_kp_herkunft_text", ""),
                "pruefzeilen": len(_kp.pruefzeilen(self.result_text.get("1.0", "end-1c"))),
                "senf_markiert": int(getattr(self, "_kp_senf_markiert", 0)),
                "pruef_angehalten": int(getattr(self, "_kp_pruef_angehalten", 0)),
                "unberuehrt": bool(self._kp_unberuehrt()),
                "fehler": int(getattr(self, "_kp_fehler", 0)),
                "kopfzeile_voll_sichtbar": sichtbar(getattr(self, "_kopf_frame", None)),
                "diktat_links_sichtbar": sichtbar(getattr(self, "_left_card", None)),
                "senf_zeile_sichtbar": sichtbar(getattr(self, "senf_zeile", None)),
                "cas_band_sichtbar": sichtbar(getattr(self, "cas_band", None)),
                "toplevels": len(tops),
                "vordergrund": bool(getattr(self, "_kp_vordergrund_var", None) and self._kp_vordergrund_var.get()),
                "tipp_sichtbar": sichtbar(getattr(self, "kp_tipp", None)),
            }
        except Exception as e:
            return {"fehler_selbsttest": str(e)}

    # ── kaiscribe-senf-anzeige-n1 (Peter 20.11.2026): Opus-Senf als schreibgeschützter Hinweis, nur Kürzel aus SENF_ANZEIGE ──
    # Ablage der VM X:\RaKScribe\Daten\senf\<Nr>.json (ris-mods opus_senf 1.7.0), NUR lesen, im Hintergrund-Thread mit
    # Frist 1 s (senf_anzeige.Verfolgung). „läuft“/noch keine Datei → alle 5 s nachladen, höchstens 10 min. Kein Netz /
    # keine Ablage → Zeile aus. Der Text steht NUR in self.senf_box: nie in transcript_text/result_text, EOL-Datei, Lauf-Datei
    # oder Zwischenablage — kopiert wird ausschließlich in senf_kopieren() (Knopf bzw. Strg+C im Feld).
    def _senf_box_einrichten(self):
        box = getattr(self, "senf_box", None)
        tb = getattr(box, "_textbox", None)
        if tb is None:
            return
        try:
            tb.configure(state="disabled", takefocus=0)     # schreibgeschützt, Tab springt nicht hinein
            tb.bind("<Button-1>", lambda e: tb.focus_set(), add="+")   # Klick → Strg+A/Strg+C wirken im Feld
            for k in ("<Control-a>", "<Control-A>"):
                tb.bind(k, lambda e: self._senf_alles_markieren())
            for k in ("<Control-c>", "<Control-C>", "<<Copy>>"):
                tb.bind(k, lambda e: (self.senf_kopieren(), "break")[1])
            for k in ("<<Paste>>", "<<Cut>>", "<<Clear>>", "<Control-v>", "<Control-V>", "<Control-x>", "<Control-X>"):
                tb.bind(k, lambda e: "break")              # nie ein Einfügeziel
        except Exception:
            log_exception("[SENF] Feld einrichten")

    def _senf_alles_markieren(self):
        tb = getattr(getattr(self, "senf_box", None), "_textbox", None)
        try:
            tb.tag_add("sel", "1.0", "end-1c")
        except Exception:
            pass
        return "break"

    def senf_kopieren(self, aus_knopf=False):
        """NUR auf Peters Aktion (Knopf „Kopieren“ oder Strg+C im Senf-Feld): Markierung, sonst den ganzen Senf als reinen
        Text in die Zwischenablage — für casus belli oder Mails. Sonst ruft niemand diese Methode auf."""
        box = getattr(self, "senf_box", None)
        if box is None:
            return False
        text = ""
        try:
            tb = box._textbox
            if tb.tag_ranges("sel"):
                text = tb.get("sel.first", "sel.last")
        except Exception:
            pass
        if not text.strip():
            text = box.get("1.0", "end-1c")
        text = text.strip()
        if not text:
            return False
        ok = _cb.zwischenablage_setzen(win32clipboard, None, text)
        log(f"[SENF] {'kopiert' if ok else 'NICHT kopiert'} ({len(text)} Zeichen, {'Knopf' if aus_knopf else 'Strg+C'})")
        self._kurzhinweis("Vorschlag kopiert" if ok else "Vorschlag nicht kopiert – Zwischenablage gesperrt", 3000)
        return ok

    def _chirp_sm_an(self):
        """chirp-fachwortliste-n1 (Peter 24.11.2026): SpeechMagic-Fachwortliste für chirp_3 nur, wenn der Befunder des
        offenen CAS-Diktats in config.ini CHIRP_SM steht (Standard: aus = niemand). Ohne CAS-Auftrag → aus."""
        a = getattr(self, "_cas", None)
        liste = getattr(CFG, "chirp_sm", [])
        an = a is not None and _senf.aktiv(a.benutzer, liste)
        if an:
            log(f"[CHIRP3] Fachwortliste SpeechMagic an ({a.benutzer}, {len(_stt.chirp_sm_phrases())} Phrasen, "
                f"Boost {_stt.CHIRP_SM_BOOST})")
        return an

    def _stt_fall_begriffe(self):
        """kaiscribe-nerven-regeln-0101-n1 (Georg Riegler 01.01.2027): Begriffe des Nervendiktats (Nervenkoaptation, Osborne Faszie …) für die
        Spracherkennung, nur solange ein Nervenfall offen ist. Die Kette nennt sie (Stand.stt_hinweise), sonst leer."""
        st = getattr(getattr(self, "_nb", None), "stand", None)
        return [w for w in getattr(st, "stt_hinweise", None) or [] if _nbs.nb.da_ is not None and w in _nbs.nb.da_.STT_BEGRIFFE]

    def _endtext_wahl(self):
        """kaiscribe-transcribe1-umstellung-n1 (Peter 14.12.2026): Endtext-Spracherkennung für den Befunder des offenen
        CAS-Diktats aus der Schalter-Datei (STT_DATEI) → (art, info). Ohne CAS-Auftrag oder ohne Datei → chirp_3."""
        a = getattr(self, "_cas", None)
        if a is None or STT_WAHL is None:
            return _stt.WAHL_CHIRP, {}
        return STT_WAHL.wahl(getattr(a, "benutzer", "") or "")

    def _live_anzeige_an(self):
        """kaiscribe-live-anzeige-aus-kp-n1 (Peter 24.11.2026): Live-Anzeige (Google-Streaming + Reparatur je Pause) nur,
        wenn der Befunder des offenen CAS-Diktats NICHT in config.ini LIVE_ANZEIGE_AUS steht (Standard kp; „aus“ =
        niemand → Rollback). Ohne CAS-Auftrag (Kürzel unbekannt) bleibt sie an wie bisher."""
        a = getattr(self, "_cas", None)
        liste = getattr(CFG, "live_anzeige_aus", ["kp"])
        benutzer = getattr(a, "benutzer", "") if a is not None else ""
        if a is not None and _senf.aktiv(benutzer, liste):
            log(f"[GOOGLE] Live-Anzeige aus für {benutzer} (LIVE_ANZEIGE_AUS) – kein Streaming, keine Abschnitts-Reparatur")
            return False
        return True

    def _deckel_kuerzel(self):
        """tagesdeckel-n1: Befunder des offenen CAS-Diktats für den Zähler je Kürzel (ohne CAS „?“)."""
        if DECKEL is not None:
            a = getattr(self, "_cas", None)
            DECKEL.kuerzel = (getattr(a, "benutzer", "") or "") if a is not None else ""

    def _chirp_neuversuch(self, pcm, start, ende, marke):
        """live-anzeige-aus-kp-n1: chirp_3 lieferte nichts → nach STT_NEUVERSUCH_S genau EIN zweiter Versuch aus dem
        gespeicherten Puffer (je 50-s-Stück die übliche Frist des chirp_3-Requests). Rückgabe Text oder None.
        tagesdeckel-n1: hat der Deckel den ersten Versuch gestoppt (Tagesgrenze/Schleifenbremse) → kein zweiter."""
        if pcm is None or ende - start < _seg.MIN_SAMPLES:
            return None
        if _stt.letzte_sperre():
            return None
        log(f"{marke} Kein Ergebnis – chirp_3 wird einmal wiederholt ({(ende - start) / float(self.samplerate):.0f} s Audio)")
        time.sleep(STT_NEUVERSUCH_S)
        try:
            token = _get_stt_access_token()
            roh = _chirp3_worker(pcm[start:ende], self.samplerate, 'eu', token) if token else None
        except Exception:
            log_exception(f"{marke} chirp_3-Wiederholung fehlgeschlagen")
            return None
        if roh and roh.strip():
            log(f"{marke} chirp_3-Wiederholung OK ({len(roh.strip())} Zeichen)")
            return apply_misheard(roh.strip()) if marke == "[MASKE]" else roh.strip()
        log(f"{marke} chirp_3-Wiederholung ohne Ergebnis")
        return None

    def _stt_ausfall_merken(self, gen, pcm, marke):
        """live-anzeige-aus-kp-n1: Spracherkennung endgültig ohne Text → Audio als WAV behalten (CAS-Aufnahme bleibt
        ohnehin für EOL), rote Zeile links. Nie still leer."""
        pfad = ""
        try:
            if pcm is not None and len(pcm):
                ordner = NICHT_ERKANNT_DIR or os.path.join(USER_KEY_DIR, "nicht_erkannt")
                os.makedirs(ordner, exist_ok=True)
                a = getattr(self, "_cas", None)
                nr = str(getattr(a, "nr", "") or "ohne-cas") if a is not None else "ohne-cas"
                pfad = os.path.join(ordner, f"{time.strftime('%Y%m%d-%H%M%S')}_{nr}.wav")
                _ad.wav_schreiben(pfad, pcm, self.samplerate)
        except Exception:
            log_exception(f"{marke} Audio nicht gesichert")
            pfad = ""
        text = DECKEL_TEXTE.get(_stt.letzte_sperre(), STT_FEHLER_TEXT)   # tagesdeckel-n1: eigener Text bei Sperre
        log(f"{marke} {text} – Audio behalten" + (f": {os.path.basename(pfad)}" if pfad else " (im Speicher)"))

        def zeigen():
            self._stt_fehler = text
            self._repariert_anzeigen()
            self._kurzhinweis("⚠ " + text, 10000)
        self._ui(gen, zeigen)

    def _senf_start(self, a):
        self._senf = None
        self._senf_zeigen("aus", "")
        liste = getattr(CFG, "senf_anzeige", list(_senf.SENF_ANZEIGE_STANDARD))
        # kaiscribe-nur-befund-exe-n1: Nur Befund (rg) braucht den Senf für „Senf übernehmen“ (§8) – still, ohne Senf-Band
        self._senf_still = a is not None and not _senf.aktiv(a.benutzer, liste) and self._nb_fuer(a)
        if a is None or not (_senf.aktiv(a.benutzer, liste) or self._senf_still):
            return
        # kaiscribe-senf-titel-n1: CAS-Leistungen (kommen Sekunden nach dem Auftrag) für lesbare Untersuchungs-Titel
        ordner = getattr(CFG, "senf_ordner", _senf.SENF_ORDNER_STANDARD)
        if os.environ.get("RAKSCRIBE_SELFTEST") and os.environ.get("KAISCRIBE_SENF_ORDNER"):
            ordner = os.environ["KAISCRIBE_SENF_ORDNER"]     # kaiscribe-kompakt-n1: nur UI-Test (Fall K)
        v = _senf.Verfolgung(a.auftrag_id, a.nr, ordner, time.time(),
                             leistungen=lambda: getattr(a, "leistungen", None))
        self._senf = v
        log(f"[SENF] Auftrag {a.nr}: Anzeige an ({a.benutzer})")
        self.after(10, lambda: self._senf_takt(v))

    def _senf_stop(self):
        v = getattr(self, "_senf", None)
        if v is not None and v.zustand != _senf.FERTIG:   # kaiscribe-sm-waechter-bleibt-n1: verpasst? → im Log sichtbar
            log(f"[SENF] {v.nr}: Auftrag zu, Senf noch nicht da ({v.zustand or 'nichts gelesen'}, {v.lesungen} Lesungen)")
        self._senf = None
        self._senf_zeigen("aus", "")

    def _senf_takt(self, v):
        a = getattr(self, "_cas", None)
        if v is not getattr(self, "_senf", None) or a is None or a.auftrag_id != v.auftrag_id:
            return                           # Auftrag zu Ende oder ein neuer offen → diese Verfolgung ist vorbei
        try:
            anz, weiter = v.takt(time.time())
        except Exception:
            log_exception("[SENF] Takt")
            return
        if anz is not None:
            log(f"[SENF] {v.nr}: {anz[0]}" + (f" (nach {v.lesungen} Lesungen, Frist überschritten "
                                                f"{v.zeitueberschreitungen}×)" if v.zeitueberschreitungen else ""))
            self._senf_zeigen(*anz)
        self._senf_bild_neu()
        self._rho_nachgekommen()
        if weiter is not None:
            self.after(weiter, lambda: self._senf_takt(v))

    SENF_FARBEN = {_senf.LAEUFT: TEXT_MUTED, _senf.KEIN: TEXT_MUTED, _senf.FERTIG: "#F2E6C4"}

    def _senf_zeigen(self, zustand, text):
        zeile, box = getattr(self, "senf_zeile", None), getattr(self, "senf_box", None)
        if getattr(self, "_senf_still", False) and zustand != "aus":   # kaiscribe-nur-befund-exe-n1: nur für Nur Befund
            self._senf_sichtbar = False
            self._nb_kopf_aktualisieren()
            return
        self._senf_sichtbar = bool(zeile is not None and box is not None and zustand != "aus" and text)
        if zeile is None or box is None:
            return
        try:
            box.configure(state="normal")
            box.delete("1.0", "end")
            if self._senf_sichtbar:
                box.insert("1.0", text)
            box.configure(state="disabled", text_color=self.SENF_FARBEN.get(zustand, TEXT_MUTED))
            if getattr(self, "_kompakt", False):   # kaiscribe-kompakt-n1: kein Senf-Feld – der Senf kommt in den Befund
                zeile.pack_forget()
                self.after(0, self._kp_senf_neu)
                return
            if not self._senf_sichtbar:
                zeile.pack_forget()
                return
            n = min(4, max(1, text.count("\n") + 1))
            try:                             # Höhe nur Kosmetik – darf das Zeigen nie verhindern
                box.configure(height=24 * n + 8)
                zeile.configure(height=24 * n + 20)
            except Exception:
                pass
            self._senf_nachpacken()
        except Exception:
            log_exception("[SENF] Anzeige")

    def _senf_nachpacken(self):
        zeile = getattr(self, "senf_zeile", None)
        if zeile is None or not getattr(self, "_senf_sichtbar", False) or getattr(self, "_kompakt", False):
            return
        try:
            band = getattr(self, "cas_band", None)
            if band is not None and band.winfo_ismapped():
                zeile.pack(fill="x", after=band)
            else:
                zeile.pack(fill="x", before=self.main_container)
        except Exception:
            log_exception("[SENF] Zeile")

    def _band_hoehe(self):
        """v3.14.0: Höhe des Bands nach den sichtbaren Zeilen (Grundzeile, Kopfzeile, IB-Lab-Zeile)."""
        band = getattr(self, "cas_band", None)
        if band is None or not hasattr(band, "configure"):
            return
        h = 56
        if getattr(self, "_cas", None) is not None and self._cas.kopfzeile():
            h += 18
        if self._ibl_bausteine():
            h += 20
        band.configure(height=h)

    # ── v3.14.0: Kontext aus der Datenbank des RIS (Brücke 2.0.0): Zuweiser, Info, Vorbefund — NUR Anzeige ──────────────
    def _cas_kontext_holen(self):
        a = self._cas
        k = self._cas_kanal.kontext_lesen(a)
        if k is None:
            return
        a.kontext = k
        vb = a.vorbefund()
        log(f"[CAS] Kontext {a.nr}: Zuweiser {'ja' if k.get('zuweiser') else 'nein'}, Info {len(k.get('info') or '')} "
            f"Zeichen, Vorbefund " + (f"{vb.get('nr')} ({len(vb.get('text') or '')} Zeichen)" if vb else "keiner"))
        self._cas_band_zeigen()
        m = getattr(self, "_maske", None)       # v3.15.0: Vorbefund kam nach dem Öffnen der Maske → Vorschläge ergänzen
        if m is not None and vb and m.vorbefund is None and m.vorbefund_setzen(vb):
            self._maske_warnung = m.werte_abweichung()
            log(f"[MASKE] Vorbefund {vb.get('nr')} nachgekommen: {m.zerlegung.anzahl}/{len(m.felder)} Felder")
            self._maske_anzeigen()
        if vb:
            self._nb_vorbefund_nachgekommen(a, vb)   # kaiscribe-rh58-mammo-vb-fehlt-n1: Nur-Befund-Sitzung lief schon
        self._maske_pruefen()

    def _vorbefund_zeigen(self):
        """Fenster mit dem letzten Vorbefund derselben Untersuchung (nur lesen). Der Text geht nie an die KI, nie in
        den Befund und nie ins Protokoll."""
        a = getattr(self, "_cas", None)
        vb = a.vorbefund() if a is not None else None
        if not vb:
            return
        try:
            alt = getattr(self, "_vorbefund_fenster", None)
            if alt is not None and alt.winfo_exists():
                alt.destroy()
            w = ctk.CTkToplevel(self)
            w.title(f"Vorbefund {_datum_kurz(vb.get('datum'))} – {vb.get('untersuchung') or ''} (nur Anzeige)")
            w.geometry("720x620")
            box = ctk.CTkTextbox(w, wrap="word", font=(UI_FONT, 13))
            box.pack(fill="both", expand=True, padx=10, pady=10)
            text = str(vb.get("text") or "")
            if vb.get("gekuerzt"):
                text += "\n\n[… gekürzt – vollständig in CAS]"
            box.insert("1.0", text)
            box.configure(state="disabled")
            w.attributes("-topmost", True)
            w.after(400, lambda: w.attributes("-topmost", False))
            self._vorbefund_fenster = w
            self._vorbefund_gezeigt = getattr(self, "_vorbefund_gezeigt", 0) + 1
            log(f"[CAS] Vorbefund angezeigt ({len(text)} Zeichen)")
        except Exception:
            log_exception("[CAS] Vorbefund")

    def _cas_nach_vorne(self):
        """RaKScribe nach vorne holen (die Brücke hat das Recht dazu per AllowSetForegroundWindow weitergegeben)."""
        if gast_selbsttest():   # v3.15.0: Gast-Selbsttest (Ordi-Probelauf): Fenster zeigen, aber nichts erzwingen
            self.deiconify()
            return
        try:
            self.deiconify()
            self.lift()
            self.attributes("-topmost", True)
            self.after(500, lambda: self.attributes("-topmost", False) if not getattr(self, "_kompakt", False)
                       else self._kp_vordergrund_setzen())   # kaiscribe-kompakt-n1: „immer im Vordergrund“ bleibt
            self.focus_force()
            import ctypes
            ctypes.windll.user32.SetForegroundWindow(ctypes.windll.user32.GetParent(self.winfo_id()))
        except Exception:
            pass

    def _cas_taste(self, was):
        """F11 = INS, F12 = EOL — nur mit offenem CAS-Auftrag (ohne Auftrag bleibt alles wie bisher)."""
        if getattr(self, "_cas", None) is None:
            return None
        (self.sm_ins if was == "ins" else self.befund_fertig)()
        return "break"

    def cas_testbefund(self):
        """Knopf „Testbefund“ im Band (Fern-Test ohne Mikrofon): fester, als TEST markierter Text rechts; EOL schickt ihn."""
        if getattr(self, "_cas", None) is None:
            return
        if self._job.zustand not in (_js.READY, _js.ERROR):
            self._kurzhinweis("Testbefund: erst Aufnahme bzw. Verarbeitung abwarten")
            return
        self.result_text.delete("1.0", "end")
        self.result_text.insert("1.0", _cas.TESTBEFUND)
        self._cas_test, self._cas_aufnahmen = True, []
        self._maske_befund_version = None   # v3.15.0: Testbefund kommt nicht aus der Maske
        self._befund_wartet, self._gesendet = True, False
        self.update_status("KONTROLLE", "ready")
        log("[CAS] Testbefund eingesetzt.")

    def cas_abbrechen(self):
        """Knopf „Abbrechen“ im Band: Auftrag zurückgeben — die Brücke startet das normale Diktatprogramm."""
        if getattr(self, "_cas", None) is None:
            return
        nb = bool(getattr(self, "_nb_fall_an", False)) and not getattr(self, "_kompakt", False)
        if self._ergaenzung_offen_fragen("CAS-Diktat abbrechen", nb and self._nb_diktat_offen()):   # ergaenzung-ohne-ins-n1
            return
        if self._cas is None:            # während der Rückfrage von der Brücke beendet
            return
        nr = self._cas.nr
        try:
            self._cas_kanal.antworten(self._cas, "abgebrochen", grund="knopf")
        except OSError:
            log_exception("[CAS] Abbruch nicht gemeldet")
        self._cas_beenden()
        if nb:
            self._nb_abgebrochen()
        self._kurzhinweis(f"CAS-Diktat {nr} abgebrochen – CAS startet das normale Diktat", 8000)

    # ── kaiscribe-abbrechen-pause-n1: „Abbrechen“ ließ in Nur Befund die Aufnahme (meist pausiert) offen – der nächste Fall
    # galt als „Diktat läuft“: kein Gerüst, alter Text, und die alte Aufnahme wäre dem neuen Patienten zugeordnet worden.
    def _nb_diktat_offen(self):
        """Nur Befund: Diktiertes, das noch nicht im Befund steht (Pause mit allem eingearbeitet = nichts offen)."""
        z = self._job.zustand
        if z in (_js.RECORDING, _js.PROCESSING) or getattr(self, "_erg_offen", 0):
            return True
        return z == _js.PAUSED and not getattr(self, "_nb_lauf", False)   # Aufnahme vor dem Gerüst: wird erst mit INS Text

    def _nb_abgebrochen(self):
        """Nach „Abbrechen“ in Nur Befund (Lauf-Datei ist geschrieben): Aufnahme zu, späte Ergebnisse verworfen. Der Text bleibt
        zum Nachlesen stehen, bis der nächste Fall kommt (_nb_abgebrochen_steht)."""
        if self._job.zustand in (_js.RECORDING, _js.PAUSED, _js.PROCESSING):
            self._job.ereignis("reset")
            self.is_recording = False
            self._aufnahme_stoppen()
            log("[CAS] Abbrechen: laufende Aufnahme beendet, gehört nicht zum nächsten Fall")
            self.final_transcript = self.stream_transcript = self.stream_interim = ""
            self._einfuegen_ziel = self._einbau = None
            self._erg_zuruecksetzen()
            self._sm_sitzung_leeren()
            self.update_status("READY", "ready")
            self.record_btn.configure(state="normal", text=" Aufnahme Starten (F10) ", fg_color=ACCENT_PURPLE)
            self.level_indicator.configure(width=0)
        self._aufnahme = None
        self._abgebrochen_text = self._beide_felder()

    def _beide_felder(self):
        return self.transcript_text.get("1.0", "end-1c"), self.result_text.get("1.0", "end-1c")

    def _nb_abgebrochen_steht(self):
        """Steht noch unverändert der Text des abgebrochenen Falls da? (einmal gefragt, beim nächsten Auftrag)"""
        alt, self._abgebrochen_text = getattr(self, "_abgebrochen_text", None), None
        return alt is not None and any(t.strip() for t in alt) and alt == self._beide_felder()

    def _cas_pcm(self):
        teile = []
        for a in getattr(self, "_cas_aufnahmen", []) or []:
            try:
                s = a.samples()
            except Exception:
                s = None
            if s is not None and len(s):
                teile.append(s.astype("<i2").tobytes())
        return b"".join(teile) or None

    def _cas_senden(self):
        """EOL mit CAS-Auftrag: sichtbaren Befund (+ Aufnahme) als Datei an die Brücke, „fertig“ melden, alles leeren.
        Die Zwischenablage bekommt den Text zusätzlich (Sicherheitsnetz), es wird NICHT eingefügt."""
        if not self._eol_vorbereiten():   # ergaenzung-ohne-ins-n1: offene Ergänzung erst einfügen
            return
        if not self._kp_pruef_schutz():   # kaiscribe-kompakt-n1: „⚠ Prüfen“-Zeile noch im Befund → erst warnen
            return
        text = self.result_text.get("1.0", "end-1c").strip()
        if not self._maske_eol_pruefen():   # v3.15.0: Befund muss zum aktuellen Stand der Maske passen
            return
        if not self._lektor_eol():       # kaiscribe-lektor-einbau-n1: eben korrigiert → EOL nochmals; läuft noch → verworfen
            return
        a = self._cas
        # v3.14.0: kamen IB-Lab-Werte eben erst automatisch hinzu, braucht EOL eine Bestätigung (nie Ungesehenes senden)
        if time.monotonic() - getattr(self, "_ibl_auto_zeit", -1e9) < 3.0 and not getattr(self, "_ibl_eol_ok", False):
            self._ibl_eol_ok = True
            log("[IBL] EOL kurz nach dem automatischen Einsetzen – zweites EOL nötig")
            self._kurzhinweis("IB-Lab-Werte eben eingefügt – bitte prüfen, dann EOL noch einmal", 6000)
            return
        self._ibl_eol_ok = False
        text = self._nb_pruef_eol(text)   # kaiscribe-senf-korrigieren-pruefzeile-n1: ⚠-Zeilen nie nach CAS
        wortgleich = self._nd_wortgleich()
        nd = self._nd_eol(text)              # kaiscribe-nachdiktat-vidierliste-n1 (None = kein bestehender Befund)
        if nd is not None:
            weiter, text, nd_extra = nd
            if not weiter:
                return
        if not wortgleich:                   # im bestehenden Befund bleibt jedes Zeichen, wie es ist
            text = _cas.titel_sichern(text)   # kaiscribe-georg-2011-n1 (RH 67): Titel auch ohne „## “ als Überschrift
            with self._nb_ort():
                text = br.ergebnis_lueckenlos(text, getattr(self, "_nummern_stand", None))   # kaiscribe-nummern-zeller-n1: CAS-Brief lückenlos
            text = br.stt_woerter_befund(text)   # kaiscribe-punkt-satzende-n1: letzte Stelle vor der Brücke (Feld schon in _eol_vorbereiten)
        pcm = self._cas_pcm()
        self._ibl_eol_pruefen(text)
        rho_gezeigt = _ra.br.RHO_TITEL in text or getattr(self, "_rho_gezeigt", None) == a.nr
        try:
            test = self._cas_test or text == _cas.TESTBEFUND
            self._cas_kanal.ergebnis_schreiben(a, text, pcm, self.samplerate, test=test,
                                               nachvollzug=None if test else getattr(self, "_cas_nachvollzug", None),
                                               extra=self._eol_extra((nd[2] if nd else {}).get("korrektur")))   # kaiscribe-nur-befund-exe-n1: Ziel/Notizen
        except OSError as e:
            log_exception("[CAS] Ergebnis nicht geschrieben")
            kopiert = self.copy_formatted_report()
            messagebox.showerror("Nicht an CAS übergeben", f"Der Befund konnte nicht an die Brücke übergeben werden:\n{e}"
                                 "\n\n" + ("Er liegt in der Zwischenablage." if kopiert else ZWISCHENABLAGE_GESPERRT))
            return
        log(f"[CAS] EOL: Befund ({len(text)} Zeichen) an CAS-Diktat {a.nr} übergeben"
            + (f", Aufnahme {len(pcm) / 2 / self.samplerate:.1f} s" if pcm else ", ohne Aufnahme"))
        if not test:
            self._eol_protokollieren(a, text)   # Kanban #824
            if rho_gezeigt and _ra.an():     # kaiscribe-rho-immer-automatisch-n1: gestrichen bleibt gestrichen (Schreibplatz)
                _ra.merken_hintergrund(a.nr, self._nb_datei("KAISCRIBE_RHO_MERK_ORDNER", "rho_merk_ordner",
                                                            _ra.MERK_ORDNER_STANDARD), log)
        try:
            # kaiscribe-geruest-n3: Nur-Befund lässt das linke Feld leer → STT-Rohtext aus dem Nachvollzug nehmen
            self._plaza_mitlauf("befund", self.transcript_text.get("1.0", "end-1c") or self.final_transcript
                                or (getattr(self, "_cas_nachvollzug", None) or {}).get("stt_roh") or "")
        except Exception:
            log_exception("[PLAZA] Mitlauf Befund")
        self.copy_formatted_report()
        self._job.ereignis("eol")
        self._cas_beenden()
        self._felder_leeren()
        self._kurzhinweis(getattr(self, "_nd_nachricht", "") or f"An CAS übergeben: Diktat {a.nr} – bereit", 6000)
        self._nd_nachricht = ""
        titel = befund_titel(text)
        self._bestaetigung_zeigen(f"✓  An CAS übergeben: {a.nr}" + (f"  ·  {titel}" if titel else ""))
        self._nach_cas_minimieren()

    def _bestaetigung_zeigen(self, text):
        """v3.12.0 (Peter 13.10.): grünes Band nach EOL im CAS-Modus, BESTAETIGUNG_MS lang — erst danach minimieren."""
        self._bestaetigung_nr = getattr(self, "_bestaetigung_nr", 0) + 1
        nr = self._bestaetigung_nr
        self._bestaetigung_text = text
        band = getattr(self, "bestaetigung_band", None)
        if getattr(self, "_kompakt", False):     # kaiscribe-kompakt-n1: Bestätigung in der Fußleiste, kein Band
            self._kp_meldung(text, "ok", BESTAETIGUNG_MS + 2000)
            band = None
        if band is not None:
            try:
                self.bestaetigung_label.configure(text=text)
                band.pack(fill="x", before=self.main_container)
            except Exception:
                log_exception("[CAS] Bestätigung")
        self.after(BESTAETIGUNG_MS, lambda: self._bestaetigung_nr == nr and self._bestaetigung_weg())

    def _bestaetigung_weg(self):
        self._bestaetigung_text = ""
        band = getattr(self, "bestaetigung_band", None)
        if band is not None:
            try:
                band.pack_forget()
            except Exception:
                pass

    # ── v3.15.0 Mammo-Maske (Peter 14.10.2026: „… eine Mammographie diktiere und gleich eine Maske aufgeht, wo ich mit
    # einem Knopf am SpeechMike durchspringen kann von Punkt zu Punkt, und die Voruntersuchungsergebnisse … schon drinnen
    # stehen!“). CAS-Auftrag mit Mammographie-Leistung → Maske statt Diktat-Feld (Menü schaltbar, F4 = freies Diktat).
    # Record diktiert ins aktive Feld (ein Abschnitt je Feld, das Mikrofon bleibt offen), Vorspulen/Rückspulen springen,
    # F3 übernimmt den Vorschlag. INS baut den Befund aus den Feldern (offene Vorschläge → erst Warnung), EOL wie gehabt.
    # Der Vorbefund geht nie an die KI und nie ins Protokoll (maske.py, tests/offline/test_maske.py).
    def _maske_leeren(self):
        # Das Diktat-Feld trug während der Maske nur den internen Live-Text der Feld-Abschnitte (versteckt) — der gehört
        # zu dieser Maske und darf nie als „freies Diktat“ an einem nächsten Auftrag hängen bleiben (Probelauf-CI, M12).
        # Der sichtbare Befund rechts bleibt (wie seit 3.10: „der Text bleibt stehen“). Bei Maske aus (F4) = freies
        # Diktat bleibt auch das Diktat-Feld.
        if (getattr(self, "_maske", None) is not None and getattr(self, "_maske_an", False)
                and getattr(self, "transcript_text", None) is not None
                and self._job.zustand not in (_js.RECORDING, _js.PAUSED, _js.PROCESSING)):
            self.transcript_text.delete("1.0", "end")
            self._sm_sitzung_leeren()
        self._maske, self._maske_an, self._maske_lauf = None, False, False
        self._maske_abschnitte, self._maske_offen_k = {}, None
        self._maske_seite, self._maske_befund_text, self._maske_neubau_ok = "maske", None, None
        self._maske_vorher = None
        self._maske_warnung_version = self._maske_befund_version = None
        self._maske_warnung, self._maske_f3_zuletzt, self._maske_ins_warnung = "", None, False
        ui = getattr(self, "_maske_ui", None)
        if ui is not None:
            try:
                ui.verstecken()
            except Exception:
                log_exception("[MASKE] verstecken")
        lbl = getattr(self, "diktat_titel", None)
        if lbl is not None:
            lbl.configure(text="DIKTAT")

    def _maske_aktiv(self):
        """Maske offen UND gezeigt (F4 = freies Diktat schaltet sie aus)."""
        return getattr(self, "_maske", None) is not None and getattr(self, "_maske_an", False)

    def _maske_ui_holen(self):
        ui = getattr(self, "_maske_ui", None)
        if ui is None and getattr(self, "_maske_eltern", None) is not None:
            ui = self._maske_ui = MaskePanel(self, self._maske_eltern)
        return ui

    def _maske_einstellung(self):
        v = getattr(self, "maske_var", None)
        return True if v is None else bool(v.get())

    def _maske_pruefen(self):
        """CAS-Takt (Leistungen bzw. Kontext da): Mammographie-Leistung → Maske, einmal je Auftrag. Steht schon ein freies
        Diktat da (oder läuft die Aufnahme), bleibt sie aus — F4 schaltet sie dann ein."""
        a = getattr(self, "_cas", None)
        d = maske_def()
        if a is None or getattr(self, "_maske", None) is not None or not d or not self._maske_einstellung():
            return
        if getattr(self, "_kompakt", False):   # kaiscribe-kompakt-n1: Mammo als Abschnitte im selben Feld + BI-RADS-Leiste
            return
        if getattr(self, "_nb", None) is not None:   # §14 (besprochenes-bauen-n2): Mammo im Nur-Befund-Gerüst statt Maske
            return
        e = _mk.erkennen(a.leistungen, d)
        if e is None:
            return
        # kaiscribe-rh58-mammo-vb-fehlt-n1 (Georg 18.12.2026, RH58: „Warum kommt das Kastl auf der linken Seite auf einmal.
        # Das brauch ich nicht.“): nie eine Maske, solange die Nur-Befund-Ansicht für den Arzt gilt (Mammo-Gerüst-Schalter)
        # bzw. für Kürzel im Schalter mammo_maske_aus (rg) – kp unverändert
        kz = str(getattr(a, "benutzer", "") or "").strip().lower()
        if (getattr(self, "_nb_fall_an", False) and _ng.mammo_an(kz)) or _ng.mammo_maske_aus(kz):
            if getattr(self, "_maske_gesperrt_nr", None) != a.nr:
                self._maske_gesperrt_nr = a.nr
                log(f"[MASKE] {a.nr} ({kz}): keine Mammo-Maske (Nur-Befund-Ansicht / Schalter mammo_maske_aus)")
            return
        try:
            m = _mk.Maske(d, art=e["art"], seite=e["seite"], sono=e["sono"], vorbefund=a.vorbefund(),
                          normal=_mk.normal_zerlegung(_pl.ORDI_BAUSTEINE, d))
        except Exception:
            log_exception("[MASKE] nicht geöffnet")
            return
        self._maske = m
        self._maske_seite, self._maske_befund_text, self._maske_neubau_ok = "maske", None, None
        frei = (self._job.zustand in (_js.READY, _js.ERROR) and not self.transcript_text.get("1.0", "end-1c").strip()
                and (not self.result_text.get("1.0", "end-1c").strip() or self._nur_geruest()))
        self._maske_an = frei
        vb = m.vorbefund or {}
        log(f"[MASKE] {a.nr}: Mammographie {e['art']}, Sono {'ja' if e['sono'] else 'nein'}"
            + (f", {e['seite']}" if e["seite"] else "") + ", Vorbefund "
            + (f"{vb.get('nr') or '?'} ({m.zerlegung.anzahl}/{len(m.felder)} Felder, Werte "
               f"{'ja' if any(f.vorschlag_werte for f in m.felder) else 'nein'})" if vb else "keiner")
            + f" · {'gezeigt' if frei else 'bereit (' + self._maske_tastenname('maske_umschalten') + ')'} · Tasten: "
            + _mk.tasten_text(self._maske_belegung()))
        abw = m.werte_abweichung()
        if abw:
            log("[MASKE] Hinweis: Werte im Vorbefund-Brief ≠ Doppelbefundung")
        self._maske_warnung = abw
        v = getattr(self, "gross_satzanfang_var", None)
        m.gross_satzanfang = bool(v.get()) if v is not None else True
        if frei:
            self._maske_zeigen()
        else:
            self._kurzhinweis(f"Mammo-Maske bereit – {self._maske_tastenname('maske_umschalten')} schaltet sie ein "
                              "(es steht schon Text da)", 8000)

    def _maske_zeigen(self):
        self._maske_seite = "maske"   # mammo-maske-cursor-rechts-n1: Maske (wieder) an → Record diktiert ins Feld
        ui = self._maske_ui_holen()
        if ui is not None:
            try:
                ui.zeigen()
            except Exception:
                log_exception("[MASKE] zeigen")
        lbl = getattr(self, "diktat_titel", None)
        if lbl is not None:
            lbl.configure(text="MAMMO-MASKE")
        self._maske_anzeigen()

    def _maske_verstecken(self):
        ui = getattr(self, "_maske_ui", None)
        if ui is not None:
            try:
                ui.verstecken()
            except Exception:
                log_exception("[MASKE] verstecken")
        lbl = getattr(self, "diktat_titel", None)
        if lbl is not None:
            lbl.configure(text="DIKTAT")

    def _maske_live(self):
        """Live-Text (Streaming) je Feld: alle noch nicht erkannten Abschnitte dieses Felds."""
        live = {}
        for k, (feld, _s, _t) in sorted((getattr(self, "_maske_abschnitte", {}) or {}).items()):
            t = _seg.live_text((getattr(self, "_live", {}) or {}).get(k)).strip()
            if t:
                live[feld] = (live.get(feld, "") + " " + t).strip()
        return live

    def _maske_kopf(self):
        m = self._maske
        vb = m.vorbefund or {}
        teile = [maske_def().get("name") or "Maske", "Screening" if m.art == "screening" else "kurativ"]
        if m.seite:
            teile.append(m.seite)
        teile.append("mit Sono" if m.sono else "ohne Sono-Leistung")
        if vb:
            jahre = _mk.alter_jahre(vb.get("datum"))
            teile.append(f"Vorbefund {m.datum or '?'}" + (f" (vor {jahre} Jahren)" if jahre and jahre >= 2 else "")
                         + (f" ({vb.get('nr')})" if vb.get("nr") else "")
                         + f" – {m.zerlegung.anzahl} von {len(m.felder)} Feldern erkannt")
        else:
            teile.append("kein Vorbefund")
        return "  ·  ".join(teile)

    def _maske_modell(self):
        """v3.15.4: erkanntes SpeechMike-Modell ({"name", "tasten"}), None = kein SpeechMike verbunden. Selbsttest:
        _st_modell ({} = kein Gerät)."""
        st = getattr(self, "_st_modell", None)
        if st is not None:
            return st or None
        smk = getattr(self, "_speechmike", None)
        if smk is None or not smk.verbunden:
            return None
        return getattr(smk, "modell", None) or {"name": "", "tasten": None}

    def _maske_belegung(self):
        """Tastenbelegung der Maske je erkanntem Gerät (Peter 15.10.): SpeechMike Ambient → masken.json
        „tasten_ambient“ (Play = übernehmen, Command = Maske aus/an); sonst „tasten“ — SpeechMike III/Premium wie bisher."""
        m = self._maske_modell()
        return MASKE_TASTEN_AMBIENT if (m and m.get("tasten") and MASKE_TASTEN_AMBIENT) else MASKE_TASTEN

    def _maske_tasten_verfuegbar(self):
        """Tasten des erkannten SpeechMike (Ambient: ohne F1–F4), None = alle (Premium/unbekannt), _mk.TASTATUR = kein
        SpeechMike verbunden (Fern-Test mit Bild↓/↑, F3, F4)."""
        m = self._maske_modell()
        return _mk.TASTATUR if m is None else m.get("tasten")

    def _maske_tastenname(self, aktion):
        """Name der Taste für Hinweise, z. B. „Play“ (Ambient) bzw. „F3“ (Premium, Tastatur)."""
        return _mk.taste_name(self._maske_belegung() or {}, aktion, self._maske_tasten_verfuegbar())

    def _maske_hilfe(self):
        m = self._maske
        return (f"Feld {m.aktiv + 1}/{len(m.felder)}: {m.feld.label}   ·   Record diktiert ins Feld (markierter Text wird "
                "ersetzt)   ·   " + _mk.tasten_kurz(self._maske_belegung(), self._maske_tasten_verfuegbar())
                + "   ·   INS = Befund")

    def _maske_anzeigen(self):
        if not self._maske_aktiv():
            return
        ui = self._maske_ui_holen()
        if ui is None:
            return
        try:
            # v3.15.4 (Peter 15.10.: in der Pause weder löschen noch übernehmen): gesperrt nur bei laufender Aufnahme bzw.
            # während der Befund entsteht — in der Pause sind Tippen, Markieren, Entf und die Knöpfe frei
            gesperrt = self._job.zustand in (_js.RECORDING, _js.PROCESSING)
            ui.aktualisieren(self._maske, live=self._maske_live(), kopf=self._maske_kopf(), hilfe=self._maske_hilfe(),
                             warnung=self._maske_warnung_text(), gesperrt=gesperrt)
        except Exception:
            log_exception("[MASKE] Anzeige")
        raw = getattr(self, "_status_raw", "")
        if getattr(self, "_maske_lauf", False) and raw in ("RECORDING", "PAUSED"):
            self.update_status(raw)   # mammo-maske-cursor-rechts-n1: „Maske: <Feld>“ folgt dem aktiven Feld

    def _maske_warnung_text(self):
        """Warnung nach INS (nur die NOCH offenen Felder — weg, sobald keins mehr offen ist) + Hinweis zum Vorbefund."""
        teile = []
        if getattr(self, "_maske_ins_warnung", False) and self._maske is not None:
            teile.append(_mk.offene_meldung(self._maske, self._maske_tastenname("uebernehmen")))
        teile.append(getattr(self, "_maske_warnung", "") or "")
        if getattr(self, "_maske", None) is not None:     # v3.19.3: weiteres Datum mitten im Vorbefund-Text → „bitte prüfen“ (nie still ändern)
            teile.append(self._maske.datum_hinweis())
        return "\n".join(t for t in teile if t)

    # Tasten ──────────────────────────────────────────────────────────────────────────────────────────────────────────
    def _maske_taste(self, taste, gedrueckt=True, roh=""):
        """SpeechMike-Taste mit Masken-Belegung (masken.json / config.ini [MASKE]) → True = von der Maske verarbeitet.
        Ohne offene Maske (bzw. Maske aus: nur Maske an) bleiben die Tasten wie bisher (Spulen/F3/F4/Play/Command:
        nichts). v3.15.4: Eine Schieber-Taste (Play) zum Übernehmen zählt erst beim Loslassen und nur, wenn im selben
        Bericht keine Schieberstellung steht — am Ambient ist Play ein Druckknopf; an einem Schieber-SpeechMike wäre
        PLAY eine Stellung, über die man beim Schieben fährt (nie still übernehmen)."""
        if getattr(self, "_maske", None) is None:
            return False
        aktion = (self._maske_belegung() or {}).get(taste)
        if aktion is None:
            if taste in ("PLAY", "COMMAND") and self._maske_an and self._maske_druckknopf(taste, gedrueckt, roh):
                # z. B. ein Ambient, das nicht erkannt wurde: sagen, was geht (SpeechMike III/Premium sonst unverändert)
                self._kurzhinweis(f"{_mk.TASTEN_NAME.get(taste, taste)} ist an diesem SpeechMike in der Maske nicht "
                                  f"belegt – {self._maske_tastenname('uebernehmen')} übernimmt, "
                                  f"{self._maske_tastenname('maske_umschalten')} = Maske aus", 6000)
            return False
        schieber = taste in _sm.SCHIEBER and aktion not in ("naechstes_feld", "voriges_feld")
        if schieber:
            if not self._maske_druckknopf(taste, gedrueckt, roh, melden=True):
                return True
        elif not gedrueckt:
            return False
        if aktion == "maske_umschalten":
            self._maske_umschalten()
            return True
        if not self._maske_an:
            return False
        name = _mk.TASTEN_NAME.get(taste, taste)
        {"naechstes_feld": lambda: self._maske_springen(+1), "voriges_feld": lambda: self._maske_springen(-1),
         "uebernehmen": lambda: self._maske_f3(name)}[aktion]()
        return True

    def _maske_druckknopf(self, taste, gedrueckt, roh, melden=False):
        """Ein Druck als Druckknopf: andere Tasten beim Drücken; Schieber-Tasten (Play) erst beim Loslassen, nur ohne
        Schieberstellung im selben Bericht und höchstens 3 s gehalten (sonst: über die Stellung geschoben)."""
        if taste not in _sm.SCHIEBER:
            return gedrueckt
        if gedrueckt:
            self._maske_schieber_druck = (taste, time.monotonic())
            return False
        druck, self._maske_schieber_druck = getattr(self, "_maske_schieber_druck", None), None
        ok = bool(druck) and druck[0] == taste and not _sm.schieber_stellung(roh) and time.monotonic() - druck[1] <= 3.0
        if not ok and melden:
            log(f"[MASKE] {taste} als Schieberstellung (bzw. zu lang gehalten) – nichts übernommen")
        return ok

    def _maske_tastatur(self, richtung):
        """Bild↓/Bild↑ (Fern-Test ohne SpeechMike) — nur mit gezeigter Maske, sonst wie bisher."""
        if not self._maske_aktiv():
            return None
        self._maske_springen(richtung)
        return "break"

    def _maske_tastatur_aktion(self, aktion):
        """v3.15.4: F3/F4 auf der Tastatur (Fern-Test, Ambient ohne F-Tasten) — wie die SpeechMike-Tasten, nur mit Maske."""
        if getattr(self, "_maske", None) is None:
            return None
        if aktion == "maske_umschalten":
            self._maske_umschalten()
            return "break"
        if not self._maske_an:
            return None
        self._maske_f3("F3")
        return "break"

    def _maske_springen(self, richtung):
        m = self._maske
        if self._job.zustand == _js.PROCESSING:
            self._kurzhinweis("Befund wird erstellt – bitte kurz warten")
            return
        self._maske_seite = "maske"   # mammo-maske-cursor-rechts-n1: Vorspulen/Rückspulen = zurück in die Maske
        if not (m.naechstes() if richtung > 0 else m.voriges()):
            self._kurzhinweis("Letztes Feld – INS erstellt den Befund" if richtung > 0 else "Erstes Feld", 3000)
            return
        if self._job.zustand == _js.RECORDING:
            self._maske_abschnitt_schliessen(weiter=True)    # das Gesagte gehört dem bisherigen Feld, weiter im neuen
        log(f"[MASKE] Feld {m.aktiv + 1}/{len(m.felder)}: {m.feld.id}")
        self._maske_anzeigen()

    def _maske_f3(self, name="F3"):
        """F3 bzw. Play (Ambient) = Vorschlag des aktiven Felds bewusst übernehmen (noch einmal = zurück). Hat das Feld
        heute ein Diktat bzw. getippten Text: zweimal (innerhalb 4 s) = verwerfen. Während der Aufnahme:
        Abschnittsgrenze, danach Gesagtes gehört wieder diesem Feld (Diktat gewinnt)."""
        m = self._maske
        if self._job.zustand == _js.PROCESSING:
            self._kurzhinweis("Befund wird erstellt – bitte kurz warten")
            return
        self._maske_uebernehmen(m.aktiv, taste=True, name=name)

    def _maske_uebernehmen(self, i, taste=False, name=None):
        m = self._maske
        if m is None or self._job.zustand == _js.PROCESSING:
            return
        self._maske_seite = "maske"   # mammo-maske-cursor-rechts-n1: F3/Knopf am Feld = Arbeit in der Maske
        f = m.felder[i]
        name = name or self._maske_tastenname("uebernehmen")
        if f.quelle in (_mk.DIKTAT, _mk.GETIPPT):
            jetzt = time.monotonic()
            vorher = getattr(self, "_maske_f3_zuletzt", None)
            if not taste or (vorher and vorher[0] == i and jetzt - vorher[1] < 4.0):
                self._maske_f3_zuletzt = None
                schnitt = (self._job.zustand == _js.RECORDING and m.aktiv == i
                           and self._maske_abschnitt_schliessen(weiter=False))
                msg = m.verwerfen(i)
                if schnitt:
                    self._maske_weiter_nach_schnitt()
            else:
                self._maske_f3_zuletzt = (i, jetzt)
                msg = (f"{f.label}: heute {'diktiert' if f.quelle == _mk.DIKTAT else 'getippt'} – {name} noch einmal = "
                       "verwerfen")
        else:
            schnitt = (self._job.zustand == _js.RECORDING and m.aktiv == i
                       and self._maske_abschnitt_schliessen(weiter=False))
            msg = m.uebernehmen(i, taste=name)
            if schnitt:
                self._maske_weiter_nach_schnitt()
        log(f"[MASKE] {f.id}: {f.quelle}")
        self._kurzhinweis(msg, 4000)
        self._maske_anzeigen()

    def _maske_weiter_nach_schnitt(self):
        a = self._aufnahme
        if a is not None:
            a.fortsetzen()
            self._maske_abschnitt_oeffnen()

    def _maske_knopf(self, i):
        """Knopf am Feld: übernehmen / zurück / verwerfen / zuschalten (eingeklapptes Sono-Feld)."""
        m = getattr(self, "_maske", None)
        if m is None or self._job.zustand == _js.PROCESSING:
            return
        self._maske_seite = "maske"   # mammo-maske-cursor-rechts-n1
        f = m.felder[i]
        if not f.sichtbar:
            m.sichtbar_schalten(i)
            m.gehe_zu(i)
            log(f"[MASKE] {f.id}: zugeschaltet")
            self._maske_anzeigen()
            return
        self._maske_uebernehmen(i)

    def _maske_klick(self, i, tippen=False):
        m = getattr(self, "_maske", None)
        if m is None or self._job.zustand == _js.PROCESSING:
            return None
        self._maske_seite = "maske"   # mammo-maske-cursor-rechts-n1: Klick in die Maske → Record diktiert ins Feld
        if i != m.aktiv:
            if self._job.zustand == _js.RECORDING:
                m.gehe_zu(i)
                self._maske_abschnitt_schliessen(weiter=True)
            else:
                m.gehe_zu(i)
            log(f"[MASKE] Feld {i + 1}/{len(m.felder)}: {m.feld.id} (Klick)")
            self._maske_anzeigen()
        return None

    def _maske_getippt(self, i, text):
        """Von Hand im Feld geändert (auch Entf/Rücktaste). v3.15.4 (Peter 15.10.: „oder ich lösche ihn selbständig“):
        auch in der Pause — gesperrt nur bei laufender Aufnahme, während der Befund entsteht und solange dieses Feld
        noch erkannt wird."""
        m = getattr(self, "_maske", None)
        if m is None or not (0 <= i < len(m.felder)):
            return
        if self._job.zustand in (_js.RECORDING, _js.PROCESSING) or m.felder[i].wartet:
            return
        if m.tippen(i, text):
            log(f"[MASKE] {m.felder[i].id}: getippt")
            self._maske_anzeigen()

    def _maske_umschalten(self):
        """F4 = Maske aus (freies Diktat wie bisher) / wieder an — nicht während Aufnahme oder Verarbeitung."""
        if getattr(self, "_maske", None) is None:
            return
        if self._job.zustand in (_js.RECORDING, _js.PAUSED, _js.PROCESSING):
            self._kurzhinweis("Maske umschalten: erst die Aufnahme beenden (INS)")
            return
        self._maske_an = not self._maske_an
        if self._maske_an:
            self._maske_zeigen()
            self._kurzhinweis("Mammo-Maske an – Vorspulen/Rückspulen springen, Record diktiert ins Feld", 5000)
        else:
            self._maske_verstecken()
            self._kurzhinweis(f"Maske aus – freies Diktat wie bisher ({self._maske_tastenname('maske_umschalten')} = "
                              "Maske wieder an)", 6000)
        log(f"[MASKE] {'an' if self._maske_an else 'aus (freies Diktat)'}")

    # Aufnahme je Feld ────────────────────────────────────────────────────────────────────────────────────────────────
    def _maske_abschnitt_oeffnen(self):
        """Der laufende Aufnahme-Abschnitt gehört ab jetzt dem aktiven Feld (v3.15.4: mit Markierung/Cursor im Feld
        ersetzt er genau die Markierung bzw. wird an der Stelle eingefügt)."""
        a = self._aufnahme
        k = a.abschnitt if a is not None else 0
        ziel = self._maske_ziel_ermitteln()
        self._maske_abschnitte[k] = self._maske.reservieren(ziel=ziel)
        self._maske_offen_k = k
        if ziel is not None:
            log(f"[MASKE] {self._maske.feld.id}: Diktat {'ersetzt die Markierung' if ziel[1] > ziel[0] else 'an der Cursor-Stelle'}")

    def _maske_ziel_ermitteln(self):
        """v3.15.4 (Peter 15.10.: „wenn ich den bestehenden text markiere wird er durch mein diktat überschrieben“): Text im
        AKTIVEN Feld markiert → (von, bis); nur der Cursor im Feld (hineingeklickt) → an dieser Stelle einfügen — aber nur
        in einem Feld mit heutigem Text: ein grauer Vorschlag wird wie bisher ganz ersetzt (ein Klick aktiviert das Feld,
        er übernimmt nichts). Fokus in einem anderen Feld oder RaKScribe nicht vorne → None (wie bisher)."""
        m, ui = getattr(self, "_maske", None), getattr(self, "_maske_ui", None)
        if m is None or ui is None or not hasattr(ui, "ziel"):
            return None
        try:
            if not getattr(self, "_st_ziel", False) and not _fokus_ist_eigenes_fenster():
                return None
            z = ui.ziel(m.aktiv)
            if z is None:
                return None
            von, bis, markiert = z
            if not markiert and m.feld.quelle in _mk.VORSCHLAG + (_mk.LEER,):
                return None
            return von, bis
        except Exception as e:
            log(f"[MASKE] Markierung/Cursor nicht lesbar: {e}")
            return None

    def _maske_abschnitt_schliessen(self, weiter):
        """Abschnitt des bisherigen Felds schließen (Erkennung im Hintergrund, chirp_3 + Fehlhör-Liste) und — weiter —
        sofort einen neuen fürs aktive Feld öffnen: das Mikrofon bleibt offen, es geht kein Wort verloren."""
        a = self._aufnahme
        if a is None or getattr(self, "_maske_offen_k", None) is None:
            return False
        k, start, ende = a.pausieren()
        self._maske_offen_k = None
        self._maske_abschnitt_erkennen(self._job.gen, a, k, start, ende)
        if weiter:
            a.fortsetzen()
            self._maske_abschnitt_oeffnen()
        return True

    def _maske_abschnitt_erkennen(self, gen, a, k, start, ende):
        if ende - start < _seg.MIN_SAMPLES:      # nur durchgesprungen (Stille) → ändert nichts
            self._maske_abschnitt_text(k, "")
            return
        threading.Thread(target=self._maske_abschnitt_thread, args=(gen, a, k, start, ende), daemon=True).start()

    def _maske_abschnitt_thread(self, gen, a, k, start, ende):
        text = None
        try:
            pcm = a.samples()
            token = _get_stt_access_token()
            roh = _chirp3_worker(pcm[start:ende], self.samplerate, 'eu', token) if (pcm is not None and token) else None
            text = apply_misheard(roh.strip()) if roh and roh.strip() else None
        except Exception:
            log_exception("[MASKE] Spracherkennung eines Felds fehlgeschlagen — Live-Text bleibt")
        if text is None and getattr(a, "live", True) and _stt.letzte_sperre():
            self._stt_ausfall_merken(gen, a.samples(), "[MASKE]")   # tagesdeckel-n1: Live-Text wird unten gerettet
        if text is None and not getattr(a, "live", True):
            # live-anzeige-aus-kp-n1: kein Live-Text als Rettung → chirp_3 einmal wiederholen, sonst Audio behalten + rot
            text = self._chirp_neuversuch(a.samples(), start, ende, "[MASKE]")
            if text is None:
                self._stt_ausfall_merken(gen, a.samples(), "[MASKE]")
                text = ""
        if text is None:   # Rettung wie bisher: der Live-Text (Streaming) dieses Abschnitts
            text = apply_misheard(_seg.rettung("", [], {0: (getattr(self, "_live", {}) or {}).get(k, ["", ""])}))
        self._ui(gen, lambda: self._maske_abschnitt_text(k, text))

    def _maske_abschnitt_text(self, k, text):
        z = (getattr(self, "_maske_abschnitte", {}) or {}).pop(k, None)
        if z is None or getattr(self, "_maske", None) is None:
            return
        feld, sitzung, teil = z
        if self._maske.diktat_fertig(feld, sitzung, teil, text) and (text or "").strip():
            log(f"[MASKE] {self._maske.felder[feld].id}: Diktat-Abschnitt erkannt ({len(text)} Zeichen)")
        self._maske_anzeigen()

    def _maske_pausieren(self):
        self._maske_abschnitt_schliessen(weiter=False)
        self.update_status("PAUSED", "recording")
        self.level_indicator.configure(width=0)
        self._repariert_anzeigen()
        self._maske_anzeigen()

    def _maske_verarbeiten(self, gen):
        """Hintergrund-Thread nach dem Stopp (INS/F10): auf die Erkennung aller Feld-Abschnitte warten, dann Befund."""
        aufnahme = self._aufnahme
        if aufnahme is not None:
            aufnahme.warten(timeout_stream=6.0)
        t0 = time.time()
        while time.time() - t0 < 90 and self._job.aktuell(gen) and getattr(self, "_maske_abschnitte", None):
            time.sleep(0.1)
        if not self._job.aktuell(gen):
            log("[MASKE] Lauf abgebrochen — nichts übernommen.")
            return
        if getattr(self, "_maske_abschnitte", None):
            log(f"[MASKE] {len(self._maske_abschnitte)} Abschnitt(e) ohne Erkennung nach 90 s – ohne sie weiter")
            self._ui(gen, lambda: self._maske_abschnitte.clear())
        self._job.ereignis("chirp_done", gen)
        self._ui(gen, lambda: self._maske_ins_entscheiden(gen, nach_aufnahme=True))

    # INS / EOL ───────────────────────────────────────────────────────────────────────────────────────────────────────
    def _maske_warnen(self):
        m = self._maske
        self._maske_warnung_version = m.version
        self._maske_ins_warnung = True
        erstes = m.offene()[0] if m.offene() else None
        if erstes is not None:
            m.gehe_zu(m.felder.index(erstes))
        log("[MASKE] INS: offen " + ", ".join(f.id for f in m.offene()) + " – Warnung, kein Befund")
        self._kurzhinweis(f"Noch nicht übernommen – {self._maske_tastenname('uebernehmen')} übernimmt, INS noch einmal = "
                          "ohne diese Felder", 8000)
        self._maske_anzeigen()

    def _maske_ins(self):
        """INS in Ruhe mit Maske: Befund aus den Feldern. Offene Vorschläge → erst Warnung; zweites INS ohne Änderung →
        Befund ohne diese Felder (nie still übernommen)."""
        m = self._maske
        if m.wartende() or self._maske_abschnitte:
            self._kurzhinweis("Spracherkennung läuft noch – gleich noch einmal INS")
            return "break"
        if not keys_ready():
            self.refresh_key_state()
            return "break"
        self._maske_ins_entscheiden(None, nach_aufnahme=False)
        return "break"

    def _maske_ins_entscheiden(self, gen, nach_aufnahme):
        m = self._maske
        if m is None:
            return
        offen = m.offene()
        bestaetigt = bool(offen) and self._maske_warnung_version == m.version
        if offen and not bestaetigt:
            if nach_aufnahme:
                self._job.ereignis("report_done", gen)      # Verarbeitung zu Ende, ohne Befund → bereit
                self.record_btn.configure(state="normal", text=" Aufnahme Starten (F10) ", fg_color=ACCENT_PURPLE)
                self.level_indicator.configure(fg_color=READY_GREEN, width=0)
                self.update_status("READY", "ready")
            self._maske_warnen()
            return
        if not offen and not m.heutiges():
            if nach_aufnahme:
                self._job.ereignis("kein_text", gen)
                self.record_btn.configure(state="normal", text=" Aufnahme Starten (F10) ", fg_color=ACCENT_PURPLE)
                self.update_status("READY", "ready")
            self._kurzhinweis(f"Maske leer – Record diktiert ins Feld, {self._maske_tastenname('uebernehmen')} übernimmt "
                              "den Vorbefund", 6000)
            self._maske_anzeigen()
            return
        # mammo-maske-cursor-rechts-n1 (Peter 03.12.2026): stehen rechts Ergänzungen von Hand (z. B. an der Cursor-Stelle
        # diktiert), baut INS den Befund nicht still neu aus der Maske – erst Hinweis, INS noch einmal (ohne Änderung)
        # = Neubau; Strg+Z holt dann den Stand mit den Ergänzungen zurück (3.19.16: nie still überschreiben)
        rechts = self.result_text.get("1.0", "end-1c")
        if self._maske_handaenderung(rechts):
            schluessel = (m.version, rechts)
            if getattr(self, "_maske_neubau_ok", None) != schluessel:
                self._maske_neubau_ok = schluessel
                if nach_aufnahme:
                    self._job.ereignis("report_done", gen)
                    self.record_btn.configure(state="normal", text=" Aufnahme Starten (F10) ", fg_color=ACCENT_PURPLE)
                    self.level_indicator.configure(fg_color=READY_GREEN, width=0)
                    self.update_status("READY", "ready")
                log("[MASKE] INS: rechts stehen Änderungen von Hand – kein Neubau, Hinweis (INS noch einmal = neu)")
                self._kurzhinweis(MASKE_HANDAENDERUNG, 10000)
                self._maske_anzeigen()
                return
            log("[MASKE] INS: Neubau trotz Änderungen von Hand bestätigt (Strg+Z holt sie zurück)")
        self._maske_neubau_ok = None
        self._maske_vorher = rechts
        if not nach_aufnahme:
            if self._job.ereignis("ins") is None:
                return
            gen = self._job.gen
            self._kontroll_gen = gen
            self._befund_wartet = self._gesendet = False
            self.record_btn.configure(state="disabled", text=" Verarbeite... ")
        self.result_text.delete("1.0", "end")
        self.update_status("PROCESSING", "busy")
        self._maske_ins_warnung = False
        log(f"[MASKE] INS: Befund aus {m.zustand()}" + (" (ohne offene Vorschläge, bestätigt)" if offen else ""))
        threading.Thread(target=self._maske_bauen, args=(gen, bool(offen), m.version), daemon=True).start()
        self._maske_anzeigen()

    def _maske_bauen(self, gen, ohne_offene, version):
        """Hintergrund-Thread: KI-Korrektur je diktiertem Feld (nur Peters Diktat), Befund deterministisch zusammensetzen,
        IB-Lab-Werte wörtlich einsetzen."""
        m = self._maske
        try:
            korr = _korrektur
            n_ki = _mk.vorverarbeiten(m, korrektur=korr)
            b = _mk.befund_bauen(m, korrektur=korr, ohne_offene=ohne_offene)
            report, einsatz = b.report, None
            ibl = self._ibl_fuer_lauf()
            if ibl is not None and report:
                diktat = " ".join(f.roh for f in m.felder if f.roh)
                einsatz = _ibl.einsetzen(report, ibl.bausteine, segmente=[report], diktat=diktat,
                                         cas_leistungen=ibl.cas_leistungen, templates=RADIOLOGY_TEMPLATES)
                report = einsatz.report = _ibl.anmerkung_absetzen(einsatz.report)   # Punkt 9
            log(f"[MASKE] Befund: {len(report)} Zeichen, KI-Korrektur {n_ki} Feld(er), Hinweise {len(b.hinweise)}")
        except Exception as e:
            log_exception("[MASKE] Befund aus der Maske")
            self.after(0, lambda m_=f"Befund aus der Maske nicht erstellt:\n{e}": self._ende_fehler(gen, m_))
            return
        # v3.19.1 (kaiscribe-mammo-lauf-n1, Hermi-Vergleich): Lauf-Datei wie im Diktat-Weg, STT je Feld mit Label
        stt_roh = "\n".join(f"{f.label}: {f.roh}" for f in m.felder if f.roh)
        self._lauf_protokollieren(type("Erg", (), {"raw": "", "report": report, "ibl": einsatz, "vorlagen": []})(),
                                  stt_roh, ibl, maske=m.art or "maske")
        if not self._job.aktuell(gen):
            log("[MASKE] Lauf abgebrochen — Befund verworfen.")
            return
        self._ui(gen, lambda: self._maske_befund_zeigen(gen, report, b.hinweise, einsatz, version))

    def _maske_befund_zeigen(self, gen, report, hinweise, einsatz, version):
        self.result_text.delete("1.0", "end")
        self.result_text.insert("1.0", report)
        vorher = getattr(self, "_maske_vorher", None) or ""
        if vorher.strip() and vorher != report:
            self._rueck = vorher            # mammo-maske-cursor-rechts-n1: Strg+Z = Stand vor dem Neubau (samt Ergänzungen)
        self._maske_befund_version = version
        self._cas_hinweise_zeigen(hinweise)
        if einsatz is not None or getattr(self, "_cas", None) is not None:
            self._ibl_nach_lauf(type("Erg", (), {"ibl": einsatz})())
        self._lauf_fertig(gen)
        self._maske_befund_text = self.result_text.get("1.0", "end-1c")   # Vergleich: Änderungen von Hand?
        self._maske_seite = "maske"     # neuer Befund aus der Maske: Record diktiert wieder ins Feld (bis Klick rechts)
        self._maske_anzeigen()

    def _maske_handaenderung(self, rechts):
        """mammo-maske-cursor-rechts-n1: Steht rechts Text, den die Maske so nicht gebaut hat (Ergänzung an Cursor,
        getippt, freier Befund vor dem Einschalten der Maske)? Leeres Feld bzw. unberührtes IB-Lab-Gerüst: nein."""
        r = (rechts or "").strip()
        if not r or self._nur_geruest():
            return False
        return r != (getattr(self, "_maske_befund_text", None) or "").strip()

    def _maske_eol_pruefen(self):
        """EOL mit Maske: nur ein Befund, der aus dem AKTUELLEN Stand der Maske gebaut wurde (sonst erst INS)."""
        m = getattr(self, "_maske", None)
        if m is None or not self._maske_an or self._maske_befund_version is None:
            return True
        if self._maske_befund_version != m.version:
            self._kurzhinweis("Maske seit dem Befund geändert – INS baut ihn neu, dann EOL", 6000)
            log("[MASKE] EOL: Maske seit dem Befund geändert – nicht gesendet")
            return False
        return True

    def _maske_umgeschaltet(self):
        """Menü „Mammo-Maske bei Mammographie (CAS)“ — wirkt ab dem nächsten CAS-Diktat; eine offene Maske bleibt."""
        einstellung_schreiben("maske", self._maske_einstellung())
        log(f"[MASKE] Menü: Mammo-Maske {'an' if self._maske_einstellung() else 'aus'}")

    def _maske_selbsttest(self):
        """Selbsttest-Zustand der Maske (Windows-UI-Test Fall M, Ordi-Probelauf) — synthetische Texte."""
        m = getattr(self, "_maske", None)
        if m is None:
            return {"offen": False}
        ui = getattr(self, "_maske_ui", None)
        return {"offen": True, "an": bool(self._maske_an), "sichtbar": bool(ui is not None and ui.sichtbar),
                "art": m.art, "seite": m.seite, "sono": m.sono, "vorbefund": (m.vorbefund or {}).get("nr"),
                "datum": m.datum, "erkannt": m.zerlegung.anzahl, "feld": m.feld.id, "aktiv": m.aktiv,
                "version": m.version, "befund_version": self._maske_befund_version, "zustand": m.zustand(),
                "warnung": self._maske_warnung_text(), "tasten": _mk.tasten_text(self._maske_belegung()),
                "hilfe": self._maske_hilfe(), "geraet": (self._maske_modell() or {}).get("name", "keins") or "unbekannt",
                "kopf": str(ui.kopf.cget("text")) if ui is not None else "",
                "titel_links": str(self.diktat_titel.cget("text")) if getattr(self, "diktat_titel", None) else "",
                "abschnitte_offen": len(self._maske_abschnitte or {}),
                "felder": [{"id": f.id, "quelle": f.quelle, "sichtbar": f.sichtbar, "wartet": f.wartet,
                            "text": _mk.vorschau(f, m)[:240], "werte": _mk.werte_vorschau(f, m),
                            "roh": (f.roh or "")[:240],     # v3.16.2: Erkanntes vor der Korrektur (E2E-Fehlersuche)
                            "chip": _mk.anzeige_zustand(f, m.datum)} for f in m.felder]}

    # ── v3.11.0: Bereitschaft (Peter 13.10.: „als Symbol in der Taskleiste warten, bis der nächste Befund diktiert
    # werden soll“). Autostart über den lokalen Starter (bereitschaft.py), Einzelinstanz in main(), nach CAS-EOL minimieren.
    def _nach_cas_minimieren(self):
        """Nach EOL im CAS-Modus wieder als Symbol in die Taskleiste (Menü „Nach CAS-Befund minimieren“, Standard an) —
        v3.12.0: erst nach dem grünen Bestätigungsband (~4,6 s) und nur, wenn bis dahin nichts Neues begonnen hat.
        Ohne CAS-Auftrag ändert sich nichts."""
        v = getattr(self, "nach_cas_minimieren_var", None)
        if v is not None and v.get():
            self.after(MINIMIEREN_NACH_EOL_MS, self._minimieren_wenn_ruhig)

    def _minimieren_wenn_ruhig(self):
        if (getattr(self, "_cas", None) is not None or self._job.zustand in (_js.RECORDING, _js.PAUSED, _js.PROCESSING)
                or self.transcript_text.get("1.0", "end-1c").strip() or self.result_text.get("1.0", "end-1c").strip()):
            return  # neuer Auftrag, Aufnahme oder Text seit dem EOL → Fenster bleibt
        log("[BEREITSCHAFT] Nach dem CAS-Befund minimiert – wartet auf das nächste Diktat.")
        self._bestaetigung_weg()
        self.iconify()

    def _zweiter_start(self, bitte):
        """RaKScribe wurde noch einmal gestartet (Doppelklick, Brücke): keine zweite Instanz — zwei würden um denselben
        CAS-Auftrag konkurrieren —, sondern dieses Fenster nach vorne. War es eine andere EXE: Hinweis zum Wechseln."""
        self._zweitstarts = getattr(self, "_zweitstarts", 0) + 1
        exe = bitte.get("exe") or ""
        log(f"[START] Zweiter Start ({exe or '?'}, v{bitte.get('version') or '?'}) – dieses Fenster nach vorne.")
        self._cas_nach_vorne()
        if exe and getattr(self, "_exe_pfad", None) and not _bs.gleicher_pfad(exe, self._exe_pfad):
            self._kurzhinweis(f"KaiScribe {app_version()} läuft schon – für die andere EXE erst dieses Fenster schließen",
                              10000)

    def _autostart_nachziehen(self):
        """Hintergrund-Thread beim Start (Autostart an): Starter auf Stand halten — prüft ggf. X:, darum nicht im UI-Thread."""
        try:
            meldung = self._autostart.nachziehen(self._exe_pfad)
            if meldung:
                log(meldung)
        except Exception:
            log_exception("[AUTOSTART] Nachziehen")

    def _autostart_umschalten(self):
        """Menü-Haken „Mit Windows starten (wartet minimiert)“: an = Verknüpfung im Benutzer-Autostart auf den lokalen
        Starter, der auf DIESE EXE wartet (X: gibt es erst nach dem CAS-Login); aus = Verknüpfung und Starter weg."""
        if self.autostart_var.get():
            self._autostart_ergebnis(*self._autostart.einrichten(self._exe_pfad))
        else:
            self._autostart_ergebnis(*self._autostart.entfernen())

    def _autostart_umstellen(self):
        """Menü „→ auf diese EXE umstellen“: der Starter wartet bisher auf eine andere Datei (z. B. eine alte Kopie)."""
        self._autostart_ergebnis(*self._autostart.einrichten(self._exe_pfad))

    def _autostart_ergebnis(self, ok, text):
        self._autostart_meldung = text
        an = self._autostart.an()
        self.autostart_var.set(an)
        einstellung_schreiben("autostart", an)
        if ok:
            self._kurzhinweis(text, 8000)
        else:
            log(f"[AUTOSTART] {text}")
            messagebox.showerror("Mit Windows starten", text)

    def speechmike_diagnose(self):
        smk = getattr(self, "_speechmike", None)
        if smk is None:
            info = ("SpeechMike-Steuerung ist im Menü ausgeschaltet." if not self.speechmike_var.get()
                    else "SpeechMike-Unterstützung ist nicht gestartet — Details in rakscribe.log.")
        else:
            zeilen = list(smk.verlauf)[-15:]
            modell = (getattr(smk, "modell", None) or {}).get("name")
            info = (f"Gerät: {smk.verbunden or 'nicht verbunden (Anstecken genügt)'}"
                    + (f" — {modell}" if modell else "") + f"\nLED: {smk.led_soll}\n\n"
                    "Letzte Tasten:\n" + ("\n".join(zeilen) or "(noch keine)") + "\n\n" + "\n".join(HILFE_SPEECHMIKE)
                    + f"\n\nAlle Tasten mit Rohdaten: {LOG_FILE_PATH} (Zeilen [SPEECHMIKE]).")
        messagebox.showinfo("SpeechMike-Diagnose", info)

    def register_hotkey(self):
        # Selbsttest ruft dieselben Handler (auf GitHub-Windows erreichen künstliche Tasten den Hook nicht)
        self._hotkeys = {'f10': lambda: self.after(0, self.toggle_recording),
                         'f9': lambda: self.after(0, self.reset_dictation)}
        if gast_selbsttest():   # v3.15.0: keine globalen Tasten neben einer laufenden RaKScribe
            log("[SELBSTTEST] Gast: F9/F10 nicht global angemeldet.")
            return
        keyboard.add_hotkey('f10', self._hotkeys['f10'], suppress=True)
        keyboard.add_hotkey('f9', self._hotkeys['f9'], suppress=True)

def init_runtime():
    """Start der EXE (Umbau Schritt 16): Log-Kopf, Google-Bibliotheken, config.ini, Schlüssel + Speech-Client,
    LLM-Client, Befund-Prompt, Fehlhör-Liste, Vorlagen — in dieser Reihenfolge wie bisher beim Import."""
    global google_speech_available, speech, CFG, LLM_PROVIDER, LLM_MODEL, API_KEY, KI_GEN, KI_KORR, NUTZUNG
    global INITIAL_PROMPT_CONTENT, RAG_BEISPIELE, RADIOLOGY_TEMPLATES, DISPLAY_NAMES, MASKEN, MASKE_TASTEN, MASKE_TASTEN_AMBIENT
    global USER_KEY_DIR, USER_KEY_PATH
    log(f"--- KaiScribe Startup (Frozen: {getattr(sys, 'frozen', False)}) ---")
    log(f"BASE_DIR: {BASE_DIR}")
    # kaiscribe-umzug-n1-exe: %APPDATA%\\RaKScribe einmalig nach %APPDATA%\\KaiScribe kopieren (alt bleibt), danach neu lesen
    try:
        _umzug.benutzer_daten_uebernehmen(log=log)
    except Exception:
        log_exception("[UMZUG] Benutzer-Daten")
    USER_KEY_DIR, USER_KEY_PATH = _keys.user_key_paths()
    log(f"Benutzer-Ordner: {USER_KEY_DIR}")
    log(f"RESOURCES_DIR: {RESOURCES_DIR}")
    # Google Cloud Imports (optional, dynamically checked)
    try:
        from google.cloud import speech as _speech
        from google.oauth2 import service_account  # noqa: F401  (Verfügbarkeit prüfen)
        speech = _speech
        google_speech_available = True
        log("[INIT] Google Cloud Speech Bibliotheken erfolgreich geladen.")
    except Exception:
        log_exception("[INIT] Fehler beim Laden der Google Cloud Speech Bibliotheken")
    # config.ini (Umbau Schritt 10: config.py — Standardwerte, nur Syntaxfehler sind fatal)
    try:
        CFG = _cfg.load_config(CONFIG_FILE_PATH)
    except _cfg.KonfigFehler as e_cfg:
        messagebox.showerror("Konfigurations-Fehler", str(e_cfg))
        sys.exit()
    if CFG.angelegt:
        print(f"[INIT] config.ini fehlte und wurde neu angelegt: {CONFIG_FILE_PATH}")
    for w in CFG.warnungen:
        print(f"[INIT] WARNUNG: {w}")
    LLM_PROVIDER, LLM_MODEL, API_KEY = CFG.llm_provider, CFG.llm_model, CFG.api_key
    _nd.AN_ORDI = list(getattr(CFG, "nachdiktat", []) or [])   # kaiscribe-nachdiktat-vidierliste-n1 (Standard aus)
    _nd.nds.AN_ORDI = list(getattr(CFG, "nachdiktat_mamma_dexa", []) or [])   # kaiscribe-nachdiktat-mamma-dexa-n1 (Standard aus)
    _nachb.AN = list(getattr(CFG, "nachbefund", ["rg"]))   # kaiscribe-nachbefund-n1: Kürzel (Standard rg, aus = niemand)
    _ns.einstellen(CFG.nervensono)    # kaiscribe-nervensono-n1: Arzt-Schalter Nervendiktat (rg an, kp aus)
    print(f"[INIT] Konfiguration: LLM {LLM_PROVIDER} / {LLM_MODEL}")
    KI_GEN, KI_KORR = _ki_weiche(CFG.llm_anbieter), _ki_weiche(CFG.llm_anbieter_korrektur or CFG.llm_anbieter)
    # kaiscribe-sonnet-n2: Zähler je PC/Monat neben dem Lauf-Protokoll; Selbsttest/WAV-Modus und Tests (nicht Windows)
    # zählen nie
    if os.name == "nt" and not os.environ.get("RAKSCRIBE_SELFTEST"):
        # X:\\KaiScribe vor X:\\RaKScribe — erst beim Schreiben auflösen (X: fehlt beim Start oft noch)
        NUTZUNG = _nutz.Zaehler(lambda: _umzug.x_pfad(_nutz.ordner_aus(CFG.lauf_ordner)))
        _stt.ZAEHLER = NUTZUNG.stt
        _af.ZAEHLER = lambda s: NUTZUNG.stt(s, "streaming")   # sonnet-n3-beleg: Live-Anzeige kostet bei Google auch
        print(f"[INIT] Nutzungszähler: {NUTZUNG.ordner} ({NUTZUNG.pc})")
    # kaiscribe-stt-tagesdeckel-n1: Tagesdeckel immer (auch ohne Nutzungszähler), Zähler lokal in %APPDATA%\KaiScribe
    _deckel_einrichten(lambda: USER_KEY_DIR, CFG.stt_tagesdeckel_min)
    print(f"[INIT] Tagesdeckel Spracherkennung: {DECKEL.limit_min} min/Tag ({DECKEL.pfad()}), heute "
          f"{DECKEL.verbraucht_s() / 60:.1f} min")
    if KI_GEN.anbieter != "gemini" or KI_KORR.anbieter != "gemini":
        print(f"[INIT] Befund-KI: {KI_GEN.name()}, Korrektur: {KI_KORR.name()} — maskiert, {KI_GEN.rueckfall_text()}, "
              f"Frist {CFG.anthropic_frist} s"
              + ("" if _keys.load_anthropic_key(BASE_DIR, _schluessel_benutzerpfad()) else
                 (" (WARNUNG: anthropic_api_key fehlt im Praxis-Schlüssel → alles über Gemini)" if CFG.ki_rueckfall else
                  " (WARNUNG: anthropic_api_key fehlt im Praxis-Schlüssel → Befunde ohne KI)")))
    # Initialisiere die Google Cloud Speech Engine beim Start
    if not init_google_speech():
        print("[INIT] Warnung: Google STT konnte beim Start nicht initialisiert werden.")
    _init_llm()
    INITIAL_PROMPT_CONTENT = load_prompt_template()
    # v3.2: RAG-Few-Shots aus practice_reports.db — Standard AUS (A/B 05.10.). config.ini RAG_BEISPIELE = 1 schaltet ein.
    RAG_BEISPIELE = CFG.rag_beispiele
    _init_misheard()
    RADIOLOGY_TEMPLATES = load_templates()
    DISPLAY_NAMES = [v.get("display_name", "") for v in RADIOLOGY_TEMPLATES.values()]
    try:  # v3.15.0: Mammo-Maske (masken.json gebündelt); fehlt sie, arbeitet RaKScribe wie bisher (ohne Maske)
        MASKEN = _mk.laden()
        MASKE_TASTEN = _mk.tasten_belegung(MASKEN, CFG.maske_tasten, log=print)
        MASKE_TASTEN_AMBIENT = _mk.tasten_belegung(MASKEN, CFG.maske_tasten_ambient, log=print, satz="tasten_ambient")
        print(f"[INIT] Masken: {', '.join((MASKEN.get('masken') or {}).keys()) or 'keine'} · Tasten: "
              f"{_mk.tasten_text(MASKE_TASTEN) or '-'} · Ambient: {_mk.tasten_text(MASKE_TASTEN_AMBIENT) or '-'}")
    except Exception:
        log_exception("[INIT] masken.json nicht ladbar — ohne Maske")
        MASKEN, MASKE_TASTEN, MASKE_TASTEN_AMBIENT = {}, {}, {}
    try:
        _lektor_einrichten()
    except Exception:
        log_exception("[INIT] Lektor – bleibt aus")
    try:
        _endtext_einrichten()
    except Exception:
        log_exception("[INIT] Endtext-Schalter – bleibt bei chirp_3")
    try:  # Umbau Schritt 20: gebündelte phrases.json früh prüfen (sonst fiele erst die Spracherkennung aus)
        print(f"[INIT] Phrasen: {len(_stt.medical_phrases())} Streaming, {len(_stt.chirp_phrases())} chirp_3")
    except Exception:
        log_exception("[INIT] phrases.json nicht ladbar")


def _wav_argumente(argv):
    """v3.16.0: Kommandozeile des WAV-Modus → Umgebung des Selbsttest-Gerüsts (immer als Gast)."""
    def wert(name):
        if name in argv:
            i = argv.index(name)
            return argv[i + 1] if i + 1 < len(argv) else ""
        return None
    ablauf = wert("--wav-ablauf")
    if not ablauf:
        return
    ablauf = os.path.abspath(ablauf)
    os.environ["RAKSCRIBE_WAV_ABLAUF"] = ablauf
    os.environ["RAKSCRIBE_SELFTEST"] = os.path.abspath(wert("--zustand") or os.environ.get("RAKSCRIBE_SELFTEST")
                                                       or os.path.splitext(ablauf)[0] + ".zustand.json")
    os.environ["RAKSCRIBE_SELFTEST_GAST"] = "1"
    if wert("--schluessel"):
        os.environ["RAKSCRIBE_WAV_SCHLUESSEL"] = os.path.abspath(wert("--schluessel"))


def _sm_fehler_protokoll(wer):
    """sm-runtimeerror-rg-n1: Traceback-Datei je PC neben rakscribe.log (X:\\KaiScribe\\Programm\\fehler\\<PC>.log)."""
    try:
        return _sme.FehlerProtokoll(os.path.join(os.path.dirname(LOG_FILE_PATH), _sme.FEHLER_ORDNER), _lz.host(), wer,
                                    app_version())
    except Exception:
        log_exception("[SM] Fehler-Protokoll")
        return None


def sm_waechter_main(nachfolger=False):
    """kaiscribe-sm-waechter-bleibt-n1: KaiScribe.exe --sm-waechter — unsichtbarer SpeechMagic-Wächter ohne KaiScribe-Fenster
    (kein Fenster, keine Taskleiste; nur die rote Sicherheitsnetz-Warnung erscheint bei Bedarf). Genau einer je
    Windows-Sitzung (Mutex). Richtet seinen Autostart selbst ein. Neue EXE → Nachfolger starten, enden."""
    frist = time.time() + (_sme.NACHFOLGER_WARTEN_S if nachfolger else 0)
    wer = _lz.kennung()      # kaiscribe-autostart-ueberall-n1: rakscribe.log auf X: gilt für alle PCs → jede Zeile mit PC/Benutzer
    while not _sme.waechter_sperre():
        if time.time() >= frist:
            return                                       # es wacht schon einer → still enden
        time.sleep(1)
    global CFG
    try:
        CFG = _cfg.load_config(CONFIG_FILE_PATH)
    except Exception:
        log_exception(f"[SM] Wächter-Prozess ({wer}): config.ini")
        return
    if not _sme.waechter_noetig(CFG):
        log(f"[SM] Wächter-Prozess ({wer}): SM_SENF, SM_IBL und SM_BIRADS aus – endet")
        return
    api = _sme.win32_oder_none()
    if api is None:
        log(f"[SM] Wächter-Prozess ({wer}): Win32 nicht verfügbar – endet")
        return
    import collections
    exe = _bs.exe_pfad()
    warnungen = collections.deque()
    lokal = os.path.join(_cas.ordner_standard(), "speechmagic")
    # sm-waechter-eingefroren-n1 (09.12.2026, RH030): nativer Absturz ohne jede Spur → faulthandler + Ausnahme-Haken
    _abs.einrichten(os.path.join(_umzug.x_pfad("X:\\" + _umzug.NAME + "\\Daten"), "protokolle"), lokal, _lz.host(),
                    app_version(), wer, log=log)
    merker = _sme.Merker(lokal, _sme.MERKER_X_STANDARD)
    # sm-waechter-haenger-n1 (03.12.2026): hängt ein Einfügen (Frist) oder der Takt (Herzschlag), startet der Prozess neu –
    # offene Diktate gehen per Übergabe-Datei an den Nachfolger, der Merker bleibt (nie doppelt)
    uebergabe_pfad = os.path.join(lokal, _sme.UEBERGABE_DATEI)
    uebergabe = _sme.uebergabe_lesen(uebergabe_pfad) if nachfolger else []
    neustart_sperre = threading.Lock()
    zustand = {}

    def neustart(grund):
        if not neustart_sperre.acquire(False):
            return
        try:
            _sme.uebergabe_schreiben(uebergabe_pfad, zustand["w"].uebergabe())     # lokal, keine Texte
        except Exception:
            pass
        ok = _sme.waechter_starten(exe, nachfolger=True)  # wartet bis NACHFOLGER_WARTEN_S auf den Mutex
        _sme.waechter_sperre_freigeben()
        _sme.log_kurz(log, f"[SM] Wächter-Prozess startet neu ({wer}, pid {os.getpid()}): {grund} – Nachfolger "
                      f"{'gestartet' if ok else 'NICHT gestartet (KaiScribe-Fenster/Anmeldung startet ihn)'}")
        os._exit(3)                                       # beendet auch den hängenden Thread → Zwischenablage frei

    w = _sme.Waechter(api, CFG, merker, log=log, warnen=lambda nr, text: warnungen.append((nr, text)),
                      ausloeser=os.path.join(_cas.ordner_standard(), _sme.UEBERNEHMEN_DATEI),
                      neustart=neustart if exe else None, uebergabe=uebergabe,
                      pegel_lesen=lambda: _cfg.pegel_still_lesen(CONFIG_FILE_PATH),   # sm-pause-pegel-rg-n1: alle 30 s
                      fehler_protokoll=_sm_fehler_protokoll(wer),     # sm-runtimeerror-rg-n1: Traceback je PC
                      sm_text=_sme.birads_haken(lokal, log=log),   # birads-vorbelegen-sm-n1: BI-RADS-Fenster nach SM
                      srd=_sme.SrdLeser(log=log).pruefen())   # sm-diktatnummer-unklar-n5: .srd beim Schließen = letztes Fenster
    zustand["w"] = w
    t = _sme.Thread(w, log=log).start()
    _sme.Herzschlag(t, neustart=neustart if exe else None, log=log).start()
    log(f"[SM] Wächter-Prozess {app_version()} gestartet ({wer}, pid {os.getpid()}{', Nachfolger' if nachfolger else ''}; "
        f"Senf {', '.join(CFG.sm_senf) or 'aus'}; IB Lab {', '.join(CFG.sm_ibl) or 'aus'}; BI-RADS mitlesen {', '.join(CFG.sm_birads) or 'aus'}; {_sme.schwellen_text(CFG)}"
        + (f"; {len(uebergabe)} offene(s) Diktat(e) vom Vorgänger" if uebergabe else "") + ")")
    waechter_ordner = getattr(CFG, "waechter_ordner", _lz.ORDNER_STANDARD)
    lebenszeichen = _lz.Takt(waechter_ordner, app_version(), nachfolger=nachfolger, log=log, lokal=lokal).starten()

    def wachhund_sichern():
        # sm-waechter-eingefroren-n1: Wachhund von außen (eigener Prozess) – stürzt der Wächter ab oder steht er ganz,
        # startet der Wachhund ihn neu
        try:
            _wh.sichern(exe, waechter_ordner, log=log)
        except Exception:
            log_exception("[SM] Wachhund starten")
    wachhund_sichern()
    taste = str(getattr(CFG, "sm_uebernehmen_taste", _sme.UEBERNEHMEN_TASTE_STANDARD) or "").strip().lower()
    if taste and taste not in ("aus", "-", "0", "nein"):
        try:
            keyboard.add_hotkey(taste, w.uebernehmen_anfordern, suppress=True)
            log(f"[SM] Taste „Übernehmen“: {taste}")
        except Exception:
            log_exception("[SM] Taste Übernehmen")

    def autostart():
        try:
            m = _bs.WaechterAutostart(USER_KEY_DIR, log=log, ordner=waechter_ordner).sichern(exe)
            if m:
                log(m)
        except Exception:
            log_exception("[SM] Autostart Wächter")
        # kai-sonntag-kaiscribe-n1 (#541): auch den Fenster-Starter nachziehen (sonst bleibt an PCs ohne Fenster-Start
        # der alte Starter liegen, der den Wächter als „KaiScribe läuft“ zählt) und einmal das Fenster sichern.
        try:
            fenster = _bs.Autostart(USER_KEY_DIR, log=log)
            m = _bs.waechter_starter_nachziehen(fenster, exe)
            if m:
                log(m)
        except Exception:
            log_exception("[AUTOSTART] Nachziehen (Wächter)")
            return
        time.sleep(_bs.FENSTER_NACH_WAECHTER_S)
        try:
            m = _bs.waechter_fenster_starten(fenster, exe, umgebung=_sme.kind_umgebung(os.environ))
            if m:
                log(m)
        except Exception:
            log_exception("[AUTOSTART] Fenster-Start (Wächter)")
    threading.Thread(target=autostart, daemon=True).start()

    root = tk.Tk()                                       # nur für die Warnung; selbst nie sichtbar
    root.withdraw()
    root.title("KaiScribe SM-Wächter")
    pruefung = _sme.Pruefung(_sme.exe_stand(exe))

    def ende(grund):
        log(f"[SM] Wächter-Prozess endet ({wer}): {grund}")
        lebenszeichen.beenden(grund)
        t.stop()
        try:
            root.destroy()
        except Exception:
            pass

    def warn_takt():
        try:
            while warnungen:
                nr, text = warnungen.popleft()
                top = tk.Toplevel(root)
                top.title("KaiScribe – Vorschlags-Rahmen noch im Diktat")
                top.attributes("-topmost", True)
                top.configure(bg="#7A1010")
                tk.Label(top, text=text, bg="#7A1010", fg="white", font=(UI_FONT, 13, "bold"), justify="left",
                         wraplength=520, padx=18, pady=14).pack()
                tk.Button(top, text="Verstanden", command=top.destroy, padx=14).pack(pady=(0, 12))
        except Exception:
            log_exception("[SM] Warnung")
        root.after(1000, warn_takt)

    def pruef_takt():
        try:
            if not t.laeuft():
                if exe:
                    return neustart("Wächter-Thread steht")    # sm-waechter-haenger-n1: nicht still enden
                return ende("Wächter-Thread steht")
            wachhund_sichern()
            aktion, grund = pruefung.pruefen(_sme.exe_stand(exe), _sme.waechter_noetig(CFG), _sme.diktat_offen(w))
            if aktion == "nachfolger":
                ok = _sme.waechter_starten(exe, nachfolger=True)
                return ende(f"{grund} – Nachfolger {'gestartet' if ok else 'NICHT gestartet (KaiScribe startet ihn)'}")
            if aktion == "ende":
                return ende(grund)
        except Exception:
            log_exception("[SM] Wächter-Prüfung")
        root.after(_sme.PRUEF_S * 1000, pruef_takt)

    root.protocol("WM_SAVE_YOURSELF", lambda: ende("Windows-Abmeldung"))
    root.after(1000, warn_takt)
    root.after(_sme.PRUEF_S * 1000, pruef_takt)
    try:
        root.mainloop()
    except BaseException:
        log_exception(f"[SM] Wächter-Prozess ({wer}): Hauptschleife mit Ausnahme beendet")
    # sm-runtimeerror-rg-n1: endet die Hauptschleife, ohne dass ende() lief (Takt läuft noch) → Spur im Log (danach endet der
    # Prozess, der Wachhund startet den Wächter neu)
    if t.laeuft():
        log(f"[SM] Wächter-Prozess ({wer}): Hauptschleife beendet, Takt lief noch ({_sme.prozess_lage()})")


def main():
    # kaiscribe-sm-waechter-bleibt-n1: KaiScribe.exe --sm-waechter [--nachfolger] = nur der unsichtbare SpeechMagic-Wächter
    waechter, nachfolger = _sme.waechter_gewuenscht(sys.argv[1:])
    if waechter:
        sm_waechter_main(nachfolger)
        return
    # v3.11.0: nur EINE RaKScribe je Windows-Sitzung (zwei würden um denselben CAS-Auftrag konkurrieren). Ein zweiter
    # Start holt die laufende nach vorne; der Autostart-Starter (--minimiert) endet dann still.
    minimiert = _bs.minimiert_gewuenscht(sys.argv[1:])
    _wav_argumente(sys.argv[1:])   # v3.16.0: --wav-ablauf <ablauf.json> [--schluessel <key.json>] [--zustand <json>]
    # v3.15.0: der Gast-Selbsttest (Ordi-Probelauf) hat einen eigenen Mutex — eine laufende RaKScribe bleibt unberührt
    erste = (_bs.einzelinstanz_sichern(_bs.MUTEX + f"-Gast-{os.getpid()}") if gast_selbsttest()
             else _bs.einzelinstanz_sichern())
    if not erste:
        try:
            if not minimiert:
                _bs.nach_vorne_bitten(_cas.ordner_standard(), exe=_bs.exe_pfad(), version=app_version())
            log("[START] KaiScribe läuft schon – " + ("Autostart: nichts zu tun." if minimiert
                                                       else "das laufende Fenster wird nach vorne geholt."))
        except Exception:
            log_exception("[START] Zweiter Start")
        return
    init_runtime()
    if wav_modus():
        _wav_modus_einrichten()
    ctk.set_appearance_mode("dark")
    app = RaKScribeApp(minimiert=minimiert)
    global messagebox
    messagebox = _DialogWeiche(messagebox, app)   # kaiscribe-kompakt-n1: im Kompaktmodus keine Popups
    _stt.SM_AKTIV = getattr(app, "_chirp_sm_an", None)   # chirp-fachwortliste-n1: Fachwortliste nur für Kürzel in CHIRP_SM
    _stt.FALL_BEGRIFFE = getattr(app, "_stt_fall_begriffe", None)   # nerven-regeln-0101-n1: Begriffe des Nervendiktats (rg)
    _stt.T1_WAHL = getattr(app, "_endtext_wahl", None)   # transcribe1-umstellung-n1: Schalter je Befunder des CAS-Diktats
    if minimiert:
        # Nur als Symbol in die Taskleiste, ohne Fenster im Vordergrund (kein Fokus-Klau, z. B. bei der CAS-Anmeldung).
        # CTk 6.0.0 versteckt das Fenster in mainloop() (withdraw für die dunkle Titelleiste) und zeigt es nur ohne
        # vorheriges iconify() wieder: das erste iconify() verhindert das Aufblitzen, das zweite legt danach das Symbol
        # in die Taskleiste (Windows-UI-Test Fall G prüft: Fenster minimiert, nicht vorne).
        app.iconify()
        app.after(0, app.iconify)
        log("[START] --minimiert: wartet als Symbol in der Taskleiste.")
    app.mainloop()


if __name__ == "__main__":
    main()
