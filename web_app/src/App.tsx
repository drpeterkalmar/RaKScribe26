import React, { useState, useEffect, useRef } from 'react';
import { useLatest } from './useLatest.ts';
import {
  Mic, MicOff, Copy, Check, Upload, Download, Sparkles, X, KeyRound, Menu, Trash2,
  RotateCcw, ShieldCheck, FileKey, LoaderCircle, CircleAlert, AudioLines, WandSparkles, Headset, CirclePause, Pencil, History, FileText
} from 'lucide-react';
// Umbau Schritt 20 (Gutachten P2-13): Vorlagen nur noch EINMAL im Repo-Root (wie misheard_words.json)
import templatesData from '../../templates.json';
// Umbau Schritt 20: Phrasenlisten der Spracherkennung — EINE Datei für EXE + Web
import phrasesData from '../../phrases.json';
// v3.1: Fehlhör-Liste — EINE Quelle für Web + EXE (Repo-Root /misheard_words.json, kein Spiegel)
import misheardData from '../../misheard_words.json';
import { compileMisheard, misheardPromptBlock, applyMisheard, misheardHinweisZeilen, type MisheardFile } from './misheard';
// v3.2: EIN Befund-Prompt für Web + EXE (Repo-Root /radiology_prompt.txt, versioniert) + gemeinsame
// deterministische Regeln (Sync: source_code/befund_regeln.py, Fixtures: befund_regeln_fixtures.json)
import genPromptRaw from '../../radiology_prompt.txt?raw';
// Umbau Schritt 21 (Gutachten P2-12): Versionsnummer aus der Datei /VERSION (eine Quelle für EXE, Web, Release)
import appVersionRaw from '../../VERSION?raw';
import { stripPromptMarker, setUnnumUebung, ergebnisLueckenlos, nummernEdits, editsAnwenden, cursorNachEdits, sttWoerterBefund, sttWoerterAnschluss, type VorrangDaten } from './befundRegeln';
import vorrangData from '../../vorlagen_vorrang.json';
// Umbau Schritt 17: Vorlagen-Erkennung + Befundtitel (src/detect.ts); Bypass/Regeln nutzt src/pipeline.ts
import { type TemplatesMap } from './detect.ts';
// Umbau Schritt 8 (Gutachten P2-7/P2-9/P2-10): Netz mit Abbruch, Spracherkennung, Lauf-Verwaltung
import { istAbbruch, fehlermeldung } from './net.ts';
// Umbau Schritt 18: Gemini-Aufrufe (Call 0/1/2, Schlüsselprüfung) und Befund-Kette als Module
import { correctTranscriptionWithGemini, testGeminiAPI } from './gemini.ts';
import { befundAusDiktat, befundUmbauen, nurTextAusDiktat, type PipelineKontext } from './pipeline.ts';
import { einfuegen, markdownOffset } from './einfuegen.ts';
import { ergaenzen, modus, eolAktion, pauseFuegtEin, type Modus } from './befundfeld.ts';
// kaiscribe-kompakt-handy-n1 (Peter 05.12.2026): Kompaktansicht als Testumgebung fürs Handy (?ansicht=kompakt)
import Kompakt from './Kompakt.tsx';
import Schreibplatz from './Schreibplatz.tsx';   // grundgeruest-bau-c §12 (Übung zuerst)
import { ansichtWaehlen, ANSICHT_SPEICHER, type Ansicht } from './kompakt.ts';
// v3.18.9 (Peter 12.11.): Cursor im Befund beim Record → wörtliche Ergänzung dort (wie RaKScribe.py ERGAENZUNG)
const ERGAENZUNG = 'Ergänzung an Cursor-Stelle';
// kaiscribe-ergaenzung-ohne-ins-n1 (Peter 26.11.2026): jede Pause fügt den Abschnitt sofort rechts ein (ohne INS),
// EOL nie „Erst INS“, solange rechts ein Befund steht. Texte = RaKScribe.py ERGAENZUNG_STATUS / ERGAENZUNG_EOL*
const ERGAENZUNG_REST = 'der übrige Befund bleibt';
const ERGAENZUNG_AUFNAHME = `${ERGAENZUNG} · Aufnahme läuft · Pause = einfügen – ${ERGAENZUNG_REST}`;
const ERGAENZUNG_PAUSE = `${ERGAENZUNG} · Pause – steht rechts · Record: weiter · EOL: abschließen`;
const ERGAENZUNG_LAEUFT = `${ERGAENZUNG} wird eingefügt… – ${ERGAENZUNG_REST}`;
const ERGAENZUNG_EOL = 'Ergänzung wird eingefügt – danach EOL nochmals zum Abschließen';
const ERGAENZUNG_EOL_FERTIG = 'Ergänzung eingefügt – EOL nochmals zum Abschließen';
const NUMMERN_ENTPRELLEN_MS = 300;   // kaiscribe-nummern-zeller-n1: Ergebnis-Nummern ~300 ms nach der letzten Änderung (Sync: RaKScribe.py)
// 3.19.16 (Peter 20.11.2026, kaiscribe-befundfeld-sicher-n1): steht rechts schon Text, ist jedes Diktat eine Ergänzung
// (Titel und Text bleiben); neuer Befund nur bei leerem Feld. Statuszeilen = RaKScribe.py EINBAU_STATUS.
const EINBAU_STATUS: Partial<Record<Modus, { aufnahme: string; pause: string }>> = {
  ergaenzung: { aufnahme: 'Ergänzung · Aufnahme läuft', pause: 'Ergänzung · Pause – Record: weiter · INS: einbauen' },
  neu: { aufnahme: 'Neuer Befund · Aufnahme läuft', pause: 'Neuer Befund · Pause – Record: weiter · INS: Befund erstellen' },
  geruest: { aufnahme: 'Neuer Befund (IB-Lab-Gerüst) · Aufnahme läuft',
    pause: 'Neuer Befund (IB-Lab-Gerüst) · Pause – Record: weiter · INS: Befund erstellen' },
};
import { transcribeAudio, transcribeFullAudioWithGoogle, mitFallback, getSttToken, type SttKontext, type SttWort, type SttSchluessel, type Phrasen } from './stt.ts';
import { LaufVerwaltung, befundLauf, uiAktion, type Lauf, type BefundUi, type AppZustand } from './lauf.ts';
// v3.8.0 (Peter 11.10.): SpeechMike-Tasten + LEDs direkt über WebHID (Sync: source_code/speechmike.py)
import { SpeechMikeVerbindung, webHid, BELEGUNG, ledFuer, sendefaehig } from './speechmike.ts';
import { diktatAnzeige, type Abschnitt } from './segmente.ts';
// Umbau Schritt 9 (Gutachten P2-8): 16 kHz Int16 schon im Audio-Callback, WAV per Ausschnitt
import { Resampler16k, Int16Puffer, float32ToInt16At16k, wavFromInt16, sliceWav } from './audio.ts';
import { kiAnbieterAusSpeicher, anthropicSchluesselNachladen, OHNE_KI_ZEILE, geminiNoetig, versucheAnthropic, endgueltig } from './llmAnbieter.ts';  // Befund-KI-Anbieter (Standard Claude seit sonnet-n2)
// kaiscribe-uebung-n1 (25.11.2026): Übungsmodus – gespiegelter Ordi-Tag vom VM-Dienst, nichts wird gesendet (Sperre: uebung.ts)
import { befundUeberDienst } from './uebungKette.ts';
import { hermesAn, hermesVerdacht, puffern, nachreichen, notfall, type HermesEintrag, type HermesNotiz } from './notizHermes.ts';
// kaiscribe-grundgeruest-bau-a (Georg 12.12.2026): Ansicht „Nur Befund“ (rg) – Leiste, Statuszeile, EOL-Vormerkung
import { nbAktiv, ndAn, ndNachHand, ndBestand, hinweiseMitHand, cursorErlaubt, handsaetze, leisteFuer, NbGanz, ganzNochmal, SPICKZETTEL, HANDBUCH, ZIEL_NAME, tooltip, leistenText, titelAmCursor, EolVormerkung, nbStatus, nbMarken, markeAus, senfText, senfGruppen, senfZeile, sttPhrasen, type NbEreignis, type NbTon, type NbStand, type NbKlass, klassMitnehmen, klassErgaenzen, type NbZiel, type NbCursor, cursorAus, nbBeschreiben, type NbAntworten, vorschauAn, vorschauHeraus, pruefzeilen } from './nurBefund.ts';
import { druckSeiten, VORSCHAU_HINWEIS, W as DRUCK_W, H as DRUCK_H, type DruckSeite } from './druckansicht.ts';
import { uebungBasis, uebungWechselCode, UEBUNG_VERSION_EREIGNIS, jetztMs, UebungDienst, UEBUNG_BALKEN, UEBUNG_KUERZEL, tagAnzeige, abschnitte, ausAbschnitten, geruestText, nurGeruest, ansichtText, markenEinsetzen, LIVE_MS, OHNE_FALL, UEBUNG_TAG_SPEICHER, startTag, type LiveStand, type UebungFall, type UebungFallKurz, type Zahlen, type Loesung, type BefundTeil } from './uebung.ts';
import { reportToHtml } from './berichtHtml.ts';
import { biradsMitnehmen, biradsKlick, biradsZeile, biradsStelle, biradsPlatz, biradsEinsetzen, type NbBirads } from './biradsAuswahl.ts';

// Types: Template / TemplatesMap in src/detect.ts

const templates = templatesData as TemplatesMap;
const DISPLAY_NAMES = Object.values(templates).map(t => t.display_name);
// Region nicht erkannt → Vorlage „allgemein“ aus templates.json (Umbau Schritt 24: doppelte Kopie ALLGEMEIN_FALLBACK entfällt)

// Phrasenlisten (phrases.json): 6-s-Chunks mit medical_web, chirp_3 mit chirp (wie bisher, ohne Doppelte)
const PHRASEN: Phrasen = { medical: phrasesData.medical_web, chirp: phrasesData.chirp };




// ─────────────────────────────────────────────────────────────────────────
// isNormalFinding — erkennt reine Normalbefunde für RAG-Bypass (kein LLM nötig)
// Wird von Recording- und Upload-Pfad verwendet. Negations-aware.
// ─────────────────────────────────────────────────────────────────────────
// (v3.2: Bypass-Entscheidung = isPureNormalFinding in normalbypass.ts — gleiche Semantik wie die EXE, gemeinsame Fixtures)

// (WAV/Downsampling: src/audio.ts — Umbau Schritt 9; alter Encoder als Referenz in web_app/audio_test.mjs)


// v3.0: Kein Login mehr. Die App ist gesperrt, bis der Praxis-Schlüssel geladen ist (Drag & Drop irgendwo
// ins Fenster oder Menü → „Schlüssel laden“). Erkennt praxis-key.json, SA-JSON (roh/Base64) und AQ.-Keys.
// Beide Schlüssel bleiben lokal im Browser (localStorage) — nichts verlässt das Gerät außer zu Google.

// Key-Generation-Marker: Bei Key-Rotation diesen Wert hochzählen. Gespeicherte
// Keys mit älterer Markierung werden beim Start verworfen (Fix für veraltete
// localStorage-Keys, die den frischen Key blockiert haben — vgl. 401 in der EXE).
const KEY_VERSION = '2';
// Gen-Prompt = gemeinsame Datei radiology_prompt.txt (Versionsmarker entfernt). Seit Umbau Schritt 19 (Gutachten P3-2)
// immer direkt aus dem Bundle — der frühere localStorage-Prompt (Editor gibt es seit v3.0 nicht mehr) entfällt.
const GEN_PROMPT = stripPromptMarker(genPromptRaw);
const APP_VERSION = appVersionRaw.trim();
// Übungsmodus: ?uebung (App vom Übungsdienst) bzw. ?uebung=https://… (App von Pages) – sonst null (normaler Betrieb)
const UEBUNG_BASIS: string | null = typeof window !== 'undefined' ? uebungBasis(window.location.href) : null;
// kaiscribe-privat-n1 (05.11.2026): Download-Ziel beim Bau einstellbar – am neuen Ort (netcup) liegt die EXE neben der
// Web-App (VITE_EXE_DOWNLOAD=./download/KaiScribe.exe, tools/web_netcup_bauen.sh). Ohne Angabe wie bisher das Release.
// kaiscribe-umzug-n1-exe (20.11.2026): Asset heißt KaiScribe.exe (rakscribe26.exe liegt im Übergang daneben).
const EXE_DOWNLOAD: string = import.meta.env.VITE_EXE_DOWNLOAD
  || 'https://github.com/drpeterkalmar/RaKScribe26/releases/latest/download/KaiScribe.exe';
// v3.1: Fehlhör-Liste — auto-Regeln laufen deterministisch VOR Call 0 (auch ohne Gemini),
// llm-Regeln landen als Tabelle im Call-0-Prompt. Pflege NUR in /misheard_words.json.
const MISHEARD: MisheardFile = misheardData as MisheardFile;
const MISHEARD_COMPILED = compileMisheard(MISHEARD);
const MISHEARD_PROMPT_BLOCK = misheardPromptBlock(MISHEARD);

// Umbau Schritt 19: getypter Zugriff auf Fenster-Erweiterungen (statt `window as any`)
type PraxisFenster = Window & { __praxisSttKey?: SttSchluessel | null; webkitAudioContext?: typeof AudioContext };
const fenster = window as PraxisFenster;
const AudioKontextKlasse = (): typeof AudioContext => window.AudioContext || (fenster.webkitAudioContext as typeof AudioContext);
type PraxisSchluessel = { type?: string; private_key?: string; vertex_api_key?: string; anthropic_api_key?: string; stt?: SttSchluessel };

// Gespeicherte Schlüssel beim Start (vorher im Mount-Effect). Stale-Key-Schutz: Schlüssel einer älteren
// Key-Generation verwerfen (Fix für veraltete localStorage-Keys, die den frischen Key blockiert haben).
function gespeicherterVertexKey(): string {
  const k = localStorage.getItem('vertex_api_key');
  // v3.3.2 (Gutachten P3-8): auch ein allein liegender STT-Schlüssel alter Generation wird entfernt
  if ((k || localStorage.getItem('praxis_stt_key')) && localStorage.getItem('key_version') !== KEY_VERSION) {
    console.log('[INIT] Veralteter gespeicherter Key (alte Key-Generation) verworfen');
    localStorage.removeItem('vertex_api_key');
    localStorage.removeItem('praxis_stt_key');
    return '';
  }
  return k || '';
}
// v3.0: STT-Schlüssel aus dem letzten Laden wiederherstellen (kein erneutes Reinziehen nötig)
function gespeicherterSttKey(): SttSchluessel | null {
  const s = localStorage.getItem('praxis_stt_key');
  if (s && localStorage.getItem('key_version') === KEY_VERSION) {
    try {
      const j = JSON.parse(s) as SttSchluessel;
      if (j && j.private_key) {
        fenster.__praxisSttKey = j;
        return j;
      }
    } catch { /* ignorieren */ }
  }
  return null;
}

async function audioEingaenge(requestPermission: boolean): Promise<MediaDeviceInfo[] | null> {
  try {
    if (requestPermission) {
      const tempStream = await navigator.mediaDevices.getUserMedia({ audio: true });
      tempStream.getTracks().forEach(track => track.stop());
    }
    const devices = await navigator.mediaDevices.enumerateDevices();
    return devices.filter(device => device.kind === 'audioinput');
  } catch (err) {
    console.error("Fehler beim Laden der Audiogeräte:", err);
    return null;
  }
}

async function loadPraxisKey(pw: string): Promise<boolean> {
  if (!pw) return false;
  let candidate = pw;

  // Base64-Hülle erkennen (stt-key.b64 / vertex-key.b64): kein '{', aber Base64-Zeichensatz
  if (!candidate.startsWith('{') && !candidate.startsWith('AQ.')) {
    try {
      const bin = atob(candidate.replace(/\s+/g, ''));
      const bytes = Uint8Array.from(bin, c => c.charCodeAt(0));
      const decoded = new TextDecoder().decode(bytes).trim();
      if (decoded.startsWith('{')) candidate = decoded;
    } catch { /* kein Base64 — weiter als roher Text */ }
  }

  if (candidate.startsWith('AQ.')) {
    // Vertex-API-Key (Gemini) — als LLM-Key übernehmen
    localStorage.setItem('vertex_api_key', candidate);
    localStorage.setItem('key_version', KEY_VERSION);
    window.dispatchEvent(new Event('vertex-key-external'));
    console.log('[KEY] Vertex API-Key erkannt');
    return true;
  }

  try {
    const json = JSON.parse(candidate) as PraxisSchluessel;
    if (json.type === 'service_account' && json.private_key) {
      // STT-Key global verfügbar machen (App setzt ihn beim Mount via Event)
      fenster.__praxisSttKey = json as SttSchluessel;
      localStorage.setItem('praxis_stt_key', JSON.stringify(json));
      localStorage.setItem('key_version', KEY_VERSION);
      window.dispatchEvent(new Event('praxis-stt-key'));
      console.log('[KEY] STT Service-Account-Key erkannt');
      return true;
    }
    if (json.vertex_api_key && json.stt && json.stt.private_key) {
      // Kombinierter Praxis-Key: EIN Login setzt LLM- und STT-Key (Drive: rakscribe-praxis-key.json)
      localStorage.setItem('vertex_api_key', json.vertex_api_key);
      // kaiscribe-haiku-ab-n1: optionaler Anthropic-Schlüssel — wirkt nur mit localStorage llm_anbieter = anthropic
      if (json.anthropic_api_key) localStorage.setItem('anthropic_api_key', json.anthropic_api_key);
      localStorage.setItem('key_version', KEY_VERSION);
      fenster.__praxisSttKey = json.stt;
      localStorage.setItem('praxis_stt_key', JSON.stringify(json.stt));
      window.dispatchEvent(new Event('vertex-key-external'));
      window.dispatchEvent(new Event('praxis-stt-key'));
      console.log('[KEY] Kombinierter Praxis-Key erkannt (LLM + STT)');
      return true;
    }
  } catch { /* kein JSON */ }
  return false;
}

export default function App() {
  // v3.0 Key-Gate (ersetzt den Login)
  const [keyError, setKeyError] = useState<string>('');
  const [menuOpen, setMenuOpen] = useState<boolean>(false);
  const [spDienst, setSpDienst] = useState<UebungDienst | null>(null);   // grundgeruest-bau-c §12: Schreibraum (Übung) offen
  const [dragActive, setDragActive] = useState<boolean>(false);
  const [pasteOpen, setPasteOpen] = useState<boolean>(false);
  const [pasteValue, setPasteValue] = useState<string>('');
  const [reportView, setReportView] = useState<'formatiert' | 'text'>('formatiert');
  // v3.4.0 (Peter 07.10.): Schalter „Nur Text“ — rechts nur die korrigierte Spracherkennung, kein Befund
  const [nurText, setNurText] = useState<boolean>(() => localStorage.getItem('nur_text') === '1');
  const nurTextRef = useLatest(nurText);
  // v3.7.0 (Peter 07.10.): Option „Satzanfang groß“ beim Diktat in den Befund (Standard an)
  const [grossSatzanfang, setGrossSatzanfang] = useState<boolean>(() => localStorage.getItem('gross_satzanfang') !== '0');
  const grossSatzanfangRef = useLatest(grossSatzanfang);

  // Configuration States
  const [vertexApiKey, setVertexApiKey] = useState<string>(gespeicherterVertexKey);
  const [sttKeyJson, setSttKeyJson] = useState<SttSchluessel | null>(gespeicherterSttKey);
  const keysReady = !!vertexApiKey && !!(sttKeyJson && sttKeyJson.private_key);
  // Umbau Schritt 8 (Gutachten P2-9): Ergebnis der einmaligen Schlüsselprüfung je geladenem Gemini-Schlüssel
  const [keyPruefung, setKeyPruefung] = useState<{ key: string; stand: 'ok' | 'fehler'; meldung?: string }>({ key: '', stand: 'ok' });
  useEffect(() => {
    if (!vertexApiKey) return;
    let aktiv = true;
    testGeminiAPI(vertexApiKey)
      .then(() => { if (aktiv) setKeyPruefung({ key: vertexApiKey, stand: 'ok' }); })
      .catch((e: Error) => {
        console.warn('[KEY] Schlüsselprüfung fehlgeschlagen:', e.message);
        if (aktiv) setKeyPruefung({ key: vertexApiKey, stand: 'fehler', meldung: e.message });
      });
    return () => { aktiv = false; };
  }, [vertexApiKey]);
  // kaiscribe-webapp-schluessel-n1 (Kanban #351): fehlt der Claude-Schlüssel (alte praxis-key.json geladen), holt die
  // App ihn mit dem STT-Dienstkonto selbst aus Drive. Scheitert das, bleibt Gemini (gezählter Rückfall), nächster Start erneut.
  useEffect(() => {
    if (!vertexApiKey || !sttKeyJson?.private_key) return;
    const ab = new AbortController();
    anthropicSchluesselNachladen(bereich => getSttToken(sttKeyJson, ab.signal, bereich), localStorage, ab.signal)
      .then(e => { if (e === 'geladen') console.log('[KEY] Claude-Schlüssel aus Drive nachgeladen'); })
      .catch((e: Error) => { if (!ab.signal.aborted) console.warn('[KEY] Claude-Schlüssel aus Drive nicht geladen:', e.message); });
    return () => ab.abort();
  }, [vertexApiKey, sttKeyJson]);
  const keysReadyRef = useLatest(keysReady);
  const audioUploadRef = useRef<HTMLInputElement>(null);
  const keyFileRef = useRef<HTMLInputElement>(null);
  const menuRef = useRef<HTMLDivElement>(null);
  const [audioDevices, setAudioDevices] = useState<MediaDeviceInfo[]>([]);
  const [selectedDeviceId, setSelectedDeviceId] = useState<string>(() => localStorage.getItem('selected_audio_device_id') || '');

  // Application States
  const [status, setStatus] = useState<'ready' | 'recording' | 'paused' | 'processing' | 'copied'>('ready');  // v3.8.0: paused = SpeechMike-Pause
  const statusRef = useLatest(status);
  const [statusText, setStatusText] = useState<string>('Bereit');
  const [transcript, setTranscript] = useState<string>('');
  const [structuredReport, setStructuredReport] = useState<string>('');
  // v3.5.0 (Peter 07.10.): Befund bearbeitbar; Diktat an der Cursor-Stelle einfügen bzw. Markierung überschreiben
  const structuredReportRef = useLatest(structuredReport);
  const reportEditorRef = useRef<HTMLTextAreaElement>(null);
  // kaiscribe-kompakt-handy-n1: Ansicht aus Link ?ansicht=kompakt|voll, sonst gemerkt (Standard: Vollansicht unverändert)
  const [ansicht, setAnsicht] = useState<Ansicht>(() => UEBUNG_BASIS ? 'voll' : ansichtWaehlen(window.location.href, localStorage.getItem(ANSICHT_SPEICHER)));
  const [kpOhneSchluessel, setKpOhneSchluessel] = useState<boolean>(false);
  const [kpUmbauAn, setKpUmbauAn] = useState<boolean>(() => localStorage.getItem('kp_nach_diktat_umbauen') !== '0');
  const kpUmbauRef = useRef<boolean>(false);
  const kpVorTextRef = useRef<string>('');
  const kpVorStatusRef = useRef<string>('ready');
  const ansichtRef = useLatest(ansicht);
  // Kompakt: keine Popups – Meldung in die Fußleiste (Statuszeile), Vollansicht wie bisher (alert)
  const hinweis = (meldung: string, kurz?: string) => {
    if (ansichtRef.current === 'kompakt') setStatusText('⚠ ' + (kurz ?? meldung).replace(/\s+/g, ' ').trim());
    else alert(meldung);
  };
  const nummernStandRef = useRef<string | null>(null);   // kaiscribe-nummern-zeller-n1: Stand beim letzten Nummern-Lauf („wieder ≥ 2“)
  const einfuegeZielRef = useRef<[number, number] | null>(null);    // beim Start der Aufnahme gemerkte Stelle
  // ergaenzung-ohne-ins-n1: abschnittsweises Einfügen je Pause (Stand dieser Aufnahme)
  const ergBisRef = useRef(0);                                      // bis hierher (Samples) erkannt/eingefügt
  const ergOffenRef = useRef(0);                                    // Abschnitte, die gerade erkannt werden
  const ergKetteRef = useRef<Promise<void>>(Promise.resolve());     // streng der Reihe nach einfügen
  const ergZielRef = useRef<[number, number] | null>(null);         // Stelle beim Start
  const ergLetztRef = useRef<number | null>(null);                  // Cursor hinter dem zuletzt Eingefügten
  const ergVorherRef = useRef<string | null>(null);                 // Strg+Z: Stand vor der ganzen Ergänzung
  const ergEolRef = useRef(false);                                  // Einfügen kam von EOL → „EOL nochmals“
  const ueWortgleichRef = useRef(false);                            // Übung: bestehender Befund aus der Vidierliste im Feld (nachdiktat-vidierliste-n1)
  const [cursorSetzen, setCursorSetzen] = useState<[number, number] | null>(null);  // nach Render in den Editor
  const [isCopied, setIsCopied] = useState<boolean>(false);
  const [pendingCopyText, setPendingCopyText] = useState<string>('');

  // Auto-copy helper with fallback
  const copyTextToClipboard = async (text: string, nachholen = true): Promise<boolean> => {
    if (!text || UEBUNG_BASIS) return false;   // Übung: nie in die Zwischenablage (der Weg ins CAS) – hart gesperrt
    // kaiscribe-punkt-satzende-n1: nie „… Trauma Punkt“ hinaus (letzte Stelle vor Zwischenablage/EOL)
    const brief = sttWoerterBefund(ergebnisLueckenlos(text, nummernStandRef.current));   // kaiscribe-nummern-zeller-n1: was hinausgeht, ist lückenlos nummeriert
    try {
      if (typeof ClipboardItem !== 'undefined' && navigator.clipboard.write) {
        const html = `<html><head><meta charset="utf-8"></head><body>${reportToHtml(brief)}</body></html>`;
        await navigator.clipboard.write([new ClipboardItem({
          'text/plain': new Blob([brief], { type: 'text/plain' }),
          'text/html': new Blob([html], { type: 'text/html' }),
        })]);
      } else {
        await navigator.clipboard.writeText(brief);
      }
      setIsCopied(true);
      setTimeout(() => setIsCopied(false), 3000);
      setPendingCopyText(''); // Clear any pending copy
      return true;
    } catch (err) {
      console.warn("Auto-copy failed, saving for when tab is focused:", err);
      if (nachholen) setPendingCopyText(brief); // Save for later when window is focused (EOL: nicht nachholen, Hinweis)
      return false;
    }
  };

  // Listen for window focus to trigger pending copies
  useEffect(() => {
    const handleWindowFocus = () => {
      if (pendingCopyText) {
        copyTextToClipboard(pendingCopyText);
      }
    };
    window.addEventListener('focus', handleWindowFocus);
    return () => window.removeEventListener('focus', handleWindowFocus);
  }, [pendingCopyText]);

  // (v3.2: Mock-RAG-Beispiele entfernt — unnummerierte Spielzeug-Befunde matchten fast jedes Diktat und
  //  verdrängten Template-Format und Nummerierung; die Telegram-Referenz arbeitet ohne Beispiele.)


  // Audio recording refs
  const audioContextRef = useRef<AudioContext | null>(null);
  const mediaStreamRef = useRef<MediaStream | null>(null);
  const processorRef = useRef<ScriptProcessorNode | null>(null);
  // Umbau Schritt 9: EIN wachsender 16-kHz-Int16-Puffer statt Liste von Float32-Blöcken in nativer Rate
  const pufferRef = useRef<Int16Puffer>(new Int16Puffer());
  const resamplerRef = useRef<Resampler16k | null>(null);
  // Pegel ohne React-State (Gutachten P2-8a): Callback schreibt in die Ref, requestAnimationFrame zeichnet
  const micLevelRef = useRef<number>(0);
  const levelBarRef = useRef<HTMLDivElement>(null);
  const rafRef = useRef<number>(0);
  const wakeLockRef = useRef<WakeLockSentinel | null>(null);

  // States and refs for chunked transcription feedback
  const [isTranscribingChunk, setIsTranscribingChunk] = useState<boolean>(false);
  const chunkIntervalRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const lastProcessedIndexRef = useRef<number>(0);  // Umbau Schritt 9: Sample-Index im Puffer
  const chunkTranscriptsRef = useRef<string[]>([]);
  const pendingPromisesRef = useRef<Promise<string>[]>([]);
  const activeRequestsCountRef = useRef<number>(0);
  const actualSampleRateRef = useRef<number>(16000);
  // v3.8.0 SpeechMike: Pause (Audio verwerfen, Mikrofon bleibt offen), reparierte Abschnitte, Nachdiktat, Kontrollschritt
  const pausiertRef = useRef<boolean>(false);
  const aufnahmeOffenRef = useRef<boolean>(false);     // Aufnahme läuft oder pausiert (Reparatur darf noch anzeigen)
  const abschnitteRef = useRef<Abschnitt[]>([]);
  const laufendVonRef = useRef<number>(0);              // erster Live-Chunk des laufenden Abschnitts
  const segStartRef = useRef<number>(0);                // erstes Sample des laufenden Abschnitts
  const basisRef = useRef<string>('');                  // bisheriges Diktat (Nachdiktat)
  // 3.19.16 Befundfeld (Sync: RaKScribe.py): Art des laufenden Diktats, erster/letzter KaiScribe-Stand des Falls
  // (Reset / Restructure-Diff), ein Schritt zurück (Strg+Z), Feldinhalt vor dem Lauf
  const einbauRef = useRef<Modus | null>(null);
  const geruestLaufRef = useRef<string>('');
  // kaiscribe-geruest-n2 (Georg 11.12.2026): Live-Check rechts wie die EXE – Stand vom Übungsdienst (normalgeruest der
  // Fassung), entprellt; von Hand geändert → aus bis zum fertigen Befund (RaKScribe._live_rechts)
  const [liveMarken, setLiveMarken] = useState<LiveStand | null>(null);
  const liveLetzterRef = useRef<string | null>(null);   // kaiscribe-knie-ganzbein-n1: Gerüst beim Start (EXE _vor_lauf im GERUEST-Modus)
  const standErstRef = useRef<string | null>(null);
  const standKsRef = useRef<string | null>(null);
  const transkriptKsRef = useRef<string | null>(null);
  const rueckRef = useRef<string | null>(null);
  const vorLaufRef = useRef<string | null>(null);
  const gesendetRef = useRef<boolean>(false);           // sichtbarer Befund wurde schon automatisch kopiert (F10)
  const [befundWartet, setBefundWartet] = useState<boolean>(false);  // INS-Ergebnis wartet auf EOL (LED grün)
  const [repariert, setRepariert] = useState<'' | 'laeuft' | 'fertig'>('');
  const [smVerbunden, setSmVerbunden] = useState<string | null>(null);
  const [hidVerfuegbar] = useState<boolean>(() => webHid() !== null);
  // v3.8.2 (Peter 12.10.): SpeechMike-Steuerung abschaltbar — aus = Gerät nicht öffnen, keine Tasten, kein Lämpchen
  const [smAn, setSmAn] = useState<boolean>(() => localStorage.getItem('speechmike') !== '0');
  const smRef = useRef<SpeechMikeVerbindung | null>(null);


  // Schlüssel aus Datei/Drag & Drop/Einfügen übernehmen (loadPraxisKey meldet per Event) — Umbau Schritt 19:
  // Startwerte kommen aus gespeicherterVertexKey/gespeicherterSttKey, Listener werden wieder abgemeldet (P3-2)
  useEffect(() => {
    const onVertexKey = () => {
      const k = localStorage.getItem('vertex_api_key');
      if (k) setVertexApiKey(k);
    };
    const onPraxisKey = () => {
      const k = fenster.__praxisSttKey;
      if (k && k.private_key) setSttKeyJson(k);
    };
    window.addEventListener('vertex-key-external', onVertexKey);
    window.addEventListener('praxis-stt-key', onPraxisKey);
    localStorage.removeItem('is_authenticated');
    // P3-2: der Prompt kommt immer aus radiology_prompt.txt — alte localStorage-Kopie entfernen
    localStorage.removeItem('system_prompt');
    localStorage.removeItem('system_prompt_version');
    // (v3.0: frühere Auto-Load-Fallbacks vertex-key.txt/.b64/stt-key.* entfernt — Schlüssel kommen nur per Drag & Drop/Menü)
    return () => {
      window.removeEventListener('vertex-key-external', onVertexKey);
      window.removeEventListener('praxis-stt-key', onPraxisKey);
    };
  }, []);

  useEffect(() => {
    let aktiv = true;
    const laden = (requestPermission: boolean) => {
      audioEingaenge(requestPermission).then(g => { if (aktiv && g) setAudioDevices(g); });
    };
    laden(true);
    const handleDeviceChange = () => laden(false);
    navigator.mediaDevices.addEventListener('devicechange', handleDeviceChange);
    return () => {
      aktiv = false;
      navigator.mediaDevices.removeEventListener('devicechange', handleDeviceChange);
    };
  }, []);

  // Save config changes
  // Config auto-saved on change

  // v3.0: Schlüssel laden (Datei, Drag & Drop oder Einfügen) — ersetzt Login/Logout
  const applyKeyText = async (txt: string) => {
    setKeyError('');
    const ok = await loadPraxisKey(txt.trim());
    if (!ok) {
      setKeyError('Schlüssel nicht erkannt. Bitte den Praxis-Schlüssel (kaiscribe- bzw. rakscribe-praxis-key.json) aus dem Praxis-Drive verwenden.');
      return false;
    }
    setMenuOpen(false); setPasteOpen(false); setPasteValue('');
    return true;
  };

  const handleKeyFile = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0];
    e.target.value = '';
    if (!f) return;
    try { await applyKeyText(await f.text()); }
    catch { setKeyError('Datei konnte nicht gelesen werden.'); }
  };

  const removeKeys = () => {
    localStorage.removeItem('vertex_api_key');
    localStorage.removeItem('praxis_stt_key');
    localStorage.removeItem('anthropic_api_key');
    localStorage.removeItem('key_version');
    fenster.__praxisSttKey = null;
    setVertexApiKey('');
    setSttKeyJson(null);
    setMenuOpen(false);
  };


  // v3.3.2 (Gutachten P3-4): Esc schließt auch den Dialog „Schlüssel einfügen“
  useEffect(() => {
    if (!pasteOpen) return;
    const onKey = (e: KeyboardEvent) => { if (e.key === 'Escape') setPasteOpen(false); };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [pasteOpen]);

  // Menü schließen bei Klick außerhalb / Esc
  useEffect(() => {
    if (!menuOpen) return;
    const onDown = (e: MouseEvent) => { if (menuRef.current && !menuRef.current.contains(e.target as Node)) setMenuOpen(false); };
    const onKey = (e: KeyboardEvent) => { if (e.key === 'Escape') setMenuOpen(false); };
    window.addEventListener('mousedown', onDown);
    window.addEventListener('keydown', onKey);
    return () => { window.removeEventListener('mousedown', onDown); window.removeEventListener('keydown', onKey); };
  }, [menuOpen]);





  // (Vorlagen-Erkennung: src/detect.ts — Umbau Schritt 17)

  // Run full-text search simulation in the local report list

  // (Google STT / chirp_3 / Whisper: src/stt.ts — Umbau Schritt 8)

  // Beliebige Audiodatei (OGG/MP3/WAV) → mono 16kHz WAV (für Google STT)
  const decodeFileToWavBlob = async (file: File | Blob): Promise<Blob> => {
    const arrayBuffer = await file.arrayBuffer();
    const audioContext = new (AudioKontextKlasse())();
    try {
      const decodedAudio = await audioContext.decodeAudioData(arrayBuffer);
      // Gutachten P2-8c: Rate prüfen — unter 16 kHz würde das Audio sonst als 16 kHz (zu schnell) verschickt
      if (decodedAudio.sampleRate < 16000) {
        throw new Error(`Audiodatei mit ${decodedAudio.sampleRate} Hz wird nicht unterstützt (mindestens 16 kHz).`);
      }
      let channelData: Float32Array;
      if (decodedAudio.numberOfChannels > 1) {
        const length = decodedAudio.length;
        channelData = new Float32Array(length);
        for (let ch = 0; ch < decodedAudio.numberOfChannels; ch++) {
          const chData = decodedAudio.getChannelData(ch);
          for (let i = 0; i < length; i++) {
            channelData[i] += chData[i] / decodedAudio.numberOfChannels;
          }
        }
      } else {
        channelData = decodedAudio.getChannelData(0);
      }
      const samples = float32ToInt16At16k(channelData, decodedAudio.sampleRate);
      if (samples.length === 0) {
        throw new Error('Audiodatei ist leer oder zu kurz.');
      }
      return wavFromInt16(samples);  // Umbau Schritt 9: ohne zweiten AudioContext (gleiche Bytes)
    } finally {
      await audioContext.close();
    }
  };

  // ─────────────────────────────────────────────────────────────────────────

  // (Gemini-Aufrufe: src/gemini.ts, Befund-Kette: src/pipeline.ts — Umbau Schritt 18)

  // Umbau Schritt 8 (Gutachten P2-7): jede Aufnahme / jeder Upload = ein Lauf mit AbortController.
  // „Neu“/F9 bricht ab; ein abgebrochener oder überholter Lauf schreibt nichts mehr und kopiert nichts.
  const laeufeRef = useRef(new LaufVerwaltung());
  const aufnahmeLaufRef = useRef<Lauf | null>(null);
  const sttKontext = (lauf: Lauf): SttKontext => ({ sttKey: sttKeyJson, phrasen: sttPhrasen(PHRASEN, nbSttRef.current, !!nbAnRef.current),   // grundgeruest-bau-b §8
    signal: lauf.signal, status: lauf.nurAktuell(setStatusText) });
  // Umbau Schritt 18: Kontext für Gemini-Aufrufe (src/gemini.ts) und Befund-Kette (src/pipeline.ts)
  // ohne-gemini-n1: Befund dieses Laufs ohne KI (Diktat unformatiert) → Prüfzeile statt „Bereit“, nicht kopieren
  const ohneKiRef = useRef(false);
  const unklarRef = useRef<string[]>([]);   // kaiscribe-nummern-zeller-n1: Prüfzeilen „… nicht übernommen – unbekannt (Hörfehler?)“
  const genKontext = (lauf: Lauf, signal: AbortSignal): PipelineKontext => ({
    apiKey: vertexApiKey, prompt: GEN_PROMPT, signal, status: lauf.nurAktuell(setStatusText), ki: kiAnbieterAusSpeicher(),
    ohneKi: lauf.nurAktuell(() => { ohneKiRef.current = true; }),
    pruefzeilen: lauf.nurAktuell((zeilen: string[]) => { unklarRef.current = [...unklarRef.current, ...zeilen]; }),
    misheard: { compiled: MISHEARD_COMPILED, block: MISHEARD_PROMPT_BLOCK },
    misheardHinweise: (text: string) => misheardHinweisZeilen(text, MISHEARD),   // kaiscribe-fehlhoer-lernen-n1
    templates, vorrang: vorrangData as VorrangDaten, displayNames: DISPLAY_NAMES,
    kuerzel: ueAngemeldet,
  });
  // v3.5.0: Steht der Cursor im Befund-Editor (und ist ein Befund da), wird das nächste Diktat dort eingefügt.
  // Aufruf VOR dem Fokuswechsel (F10-keydown bzw. mousedown auf dem Aufnahme-Knopf).
  const einfuegeZielMerken = () => {
    const ed = reportEditorRef.current;
    einfuegeZielRef.current = ed && document.activeElement === ed && structuredReportRef.current.trim()
      ? [ed.selectionStart, ed.selectionEnd] : null;
  };

  // Klick/Markierung in der formatierten Ansicht → Text-Ansicht (bearbeitbar) mit Cursor an derselben Stelle
  const formatiertAngeklickt = (e: React.MouseEvent<HTMLDivElement>) => {
    if ((e.target as Element).closest?.('.br-zeile')) return;   // Klick auf die BI-RADS-Auswahl ist kein Bearbeiten
    const md = structuredReportRef.current;
    const sel = window.getSelection();
    const knoten = (n: Node | null) => {
      if (!n || n.nodeType !== Node.TEXT_NODE) return null;
      const alle: Node[] = [];
      const w = document.createTreeWalker(e.currentTarget, NodeFilter.SHOW_TEXT);
      for (let t = w.nextNode(); t; t = w.nextNode()) if (!t.parentElement?.closest('.br-zeile')) alle.push(t);   // Auswahlzeilen sind kein Befundtext
      const i = alle.indexOf(n);
      if (i < 0) return null;
      const txt = n.textContent ?? '';
      // Vorkommen des gleichen Textstücks in den Textknoten davor (wie indexOf im Markdown weiterzählt)
      const vorkommen = txt ? alle.slice(0, i).reduce((s, t) => s + ((t.textContent ?? '').split(txt).length - 1), 0) : 0;
      return { txt, vorkommen };
    };
    let a = md.length, b = md.length;
    if (sel && sel.rangeCount) {
      const r = sel.getRangeAt(0);
      const ka = knoten(r.startContainer), kb = knoten(r.endContainer);
      const oa = ka ? markdownOffset(md, ka.txt, r.startOffset, ka.vorkommen) : null;
      const ob = kb ? markdownOffset(md, kb.txt, r.endOffset, kb.vorkommen) : null;
      if (oa !== null) { a = oa; b = ob !== null && ob >= oa ? ob : oa; }
    }
    setReportView('text');
    setCursorSetzen([a, b]);
  };
  // kaiscribe-nummern-zeller-n1 (Georg 30.11.2026, Foto 3.31.0 LWS „1, 2, 3, 6, 8, 9“; Sync: RaKScribe.py _nummern_jetzt):
  // nach jeder Änderung des Befunds (getippt, diktiert, Reset, Restructure) ~300 ms entprellt die Ergebnis-Punkte lückenlos
  // neu nummerieren – nur die Nummern, Cursor/Markierung bleiben an denselben Wörtern. Nicht während Aufnahme/Pause/
  // Verarbeitung (Ergänzung fügt an gemerkten Stellen ein, Restructure verwirft „währenddessen geändert“) – danach löst
  // der Statuswechsel den Lauf aus; Kopieren/EOL nummerieren zusätzlich in copyTextToClipboard.
  useEffect(() => {
    const beschaeftigt = (s: string) => s === 'processing' || s === 'recording' || s === 'paused';
    if (beschaeftigt(status)) return;
    const t = window.setTimeout(() => {
      if (beschaeftigt(statusRef.current)) return;
      const akt = structuredReportRef.current;
      const e = ueWortgleichRef.current ? [] : nummernEdits(akt, nummernStandRef.current);   // bestehender Befund (nachdiktat): jedes Zeichen bleibt
      const neu = e.length ? editsAnwenden(akt, e) : akt;
      nummernStandRef.current = neu;
      if (!e.length) return;
      const ed = reportEditorRef.current;
      if (ed && document.activeElement === ed) setCursorSetzen([cursorNachEdits(ed.selectionStart, e), cursorNachEdits(ed.selectionEnd, e)]);
      structuredReportRef.current = neu;
      setStructuredReport(neu);
    }, NUMMERN_ENTPRELLEN_MS);
    return () => window.clearTimeout(t);
  }, [structuredReport, status, structuredReportRef, statusRef]);
  useEffect(() => {
    const ed = reportEditorRef.current;
    if (!cursorSetzen || !ed) return;
    ed.focus();
    ed.setSelectionRange(cursorSetzen[0], cursorSetzen[1]);
    setCursorSetzen(null);
  }, [cursorSetzen, reportView]);

  // Befund (Regionen → Bypass | Call 1 + 2) oder im Nur-Text-Modus nur der korrigierte Text (Call 0 lief schon)
  // v3.5.0: mit gemerkter Cursor-Stelle → korrigierter Text in den bestehenden Befund (Ergebnis = ganzer Befund)
  const befundOderText = (text: string, ctx: PipelineKontext, ziel: [number, number] | null = null, ergaenzung = false): Promise<string> => {
    if (ergaenzung && !ziel) {  // 3.19.16: ans Ende des passenden Befundteils, Titel und Text bleiben (befundfeld.ts)
      const [neu, cursor] = ergaenzen(structuredReportRef.current, nurTextAusDiktat(text, ctx), grossSatzanfangRef.current);
      if (reportView === 'text') setCursorSetzen([cursor, cursor]);
      return Promise.resolve(neu);
    }
    if (ziel) {
      const vor = structuredReportRef.current;   // kaiscribe-punkt-satzende-n1: „Punkt“ am Abschnittsanfang → ans Wort davor
      const [neu, cursor] = einfuegen(vor, ziel[0], ziel[1], sttWoerterAnschluss(vor.slice(0, ziel[0]), nurTextAusDiktat(text, ctx)), grossSatzanfangRef.current);
      setReportView('text');
      setCursorSetzen([cursor, cursor]);
      return Promise.resolve(neu);
    }
    return nurTextRef.current ? Promise.resolve(nurTextAusDiktat(text, ctx)) : befundKette(text, ctx);
  };
  // v3.8.0: kontrolle = SpeechMike-INS → Ergebnis nur anzeigen, NICHT kopieren (EOL schickt es weiter)
  // 3.19.16: Befundfeld setzen, vorher (Standard: jetziger Inhalt) holt Strg+Z zurück
  const feldSetzen = (text: string, vorher: string = structuredReportRef.current) => {
    if (vorher.trim() && vorher !== text) rueckRef.current = vorher;
    setStructuredReport(text);
  };
  const standLeeren = () => { standErstRef.current = standKsRef.current = transkriptKsRef.current = rueckRef.current = null; };
  const ohneKiFertig = (sonst: () => void) => () => {
    if (!ohneKiRef.current) {
      sonst();
      // kaiscribe-knie-ganzbein-n1 (Georg 11.12.2026: Überschrift „nicht fett“): fertiger Befund steht wie in der EXE
      // formatiert da (Titel fett) – nicht als Rohtext „## …“ der Ansicht „Bearbeiten“
      setReportView('formatiert');
      const u = unklarRef.current;   // kaiscribe-nummern-zeller-n1: rote Prüfzeile sichtbar (Sync: EXE CAS-Hinweise)
      if (u.length) setStatusText('⚠ ' + u[0] + (u.length > 1 ? ` (+${u.length - 1})` : ''));
      return;
    }
    setStatus('ready');
    setStatusText('⚠ ' + OHNE_KI_ZEILE);
  };
  // art: 'neu' = neuer Befund (Stände merken), sonst Ergänzung/Cursor (Peters Text → kein neuer KaiScribe-Stand)
  const befundUi = (kontrolle = false, art: 'neu' | 'ergaenzung' = 'neu'): BefundUi => (ohneKiRef.current = false, unklarRef.current = [], {
    transkript: setTranscript,
    befund: (t: string) => {
      if (art === 'neu') {
        feldSetzen(t, vorLaufRef.current ?? '');
        if (!ohneKiRef.current) {   // ohne-gemini-n1: unformatiertes Diktat ist kein KaiScribe-Stand (Restructure baut es neu)
          standKsRef.current = t;
          if (standErstRef.current === null) standErstRef.current = t;
        }
      } else feldSetzen(t);
      einbauRef.current = null;
    },
    status: setStatusText,
    fertig: ohneKiFertig(kontrolle
      ? () => {
        setStatus('ready'); setBefundWartet(true);
        setStatusText(ergEolRef.current ? ERGAENZUNG_EOL_FERTIG : 'Befund prüfen – EOL schickt ihn weiter');   // ergaenzung-ohne-ins-n1
        ergEolRef.current = false;
      }
      : () => { setStatus('ready'); setStatusText('Bereit'); }),
    fehler: (meldung: string) => { setStatus('ready'); setStatusText('Fehler bei der Verarbeitung.'); hinweis(meldung); },
    kopieren: kontrolle ? () => undefined : async (report: string) => {
      if (ohneKiRef.current) return false;   // ohne-gemini-n1: unformatiertes Diktat nie automatisch weiter
      const ok = await copyTextToClipboard(report);
      if (ok) gesendetRef.current = true;
      return ok;
    },
  });
  // Diktat-Feld während der Aufnahme: bisheriges Diktat + reparierte Abschnitte + Live-Chunks (src/segmente.ts)
  const anzeigeAktualisieren = () =>
    setTranscript(einfuegeZielRef.current ? basisRef.current   // ergaenzung-ohne-ins-n1: links bleibt das Diktat
      : diktatAnzeige(basisRef.current, abschnitteRef.current, chunkTranscriptsRef.current, laufendVonRef.current));

  // Helper function to process the next chunk of recorded audio (Live-Anzeige)
  const processNextAudioChunk = (lauf: Lauf) => {
    const samples = pufferRef.current.ansicht();
    const lastProcessedIndex = lastProcessedIndexRef.current;

    if (samples.length > lastProcessedIndex) {
      // Umbau Schritt 9: Chunk = Ausschnitt aus dem 16-kHz-Puffer (kein AudioContext je Chunk)
      const wavBlob = sliceWav(samples, lastProcessedIndex, samples.length);
      lastProcessedIndexRef.current = samples.length;

      const chunkIdx = chunkTranscriptsRef.current.length;
      chunkTranscriptsRef.current.push(''); // placeholder
      
      activeRequestsCountRef.current++;
      setIsTranscribingChunk(true);
      
      const p = transcribeAudio(wavBlob, false, sttKontext(lauf)).then(text => {
        if (!lauf.aktuell()) return '';
        chunkTranscriptsRef.current[chunkIdx] = text.trim();
        if (aufnahmeOffenRef.current) anzeigeAktualisieren();  // v3.8.0: ohne Pause = alle Chunks wie bisher
        else setTranscript(chunkTranscriptsRef.current.filter(t => t.trim()).join(' '));
        return text.trim();
      }).catch(err => {
        if (!istAbbruch(err)) console.error("Fehler bei Chunk-Transkription:", err);
        return '';
      }).finally(() => {
        if (!lauf.aktuell()) return;
        activeRequestsCountRef.current--;
        if (activeRequestsCountRef.current <= 0) {
          setIsTranscribingChunk(false);
        }
      });
      
      pendingPromisesRef.current.push(p);
    }
  };

  // Mikrofon, Audio-Graph und Stream schließen (Stopp und Neu/F9)
  const audioStoppen = () => {
    if (UEBUNG_BASIS && ueAufnahmeStartRef.current) {   // Übung: Aufnahmedauer beim Übungsdienst buchen (eigener Deckel)
      const s = Math.ceil((jetztMs() - ueAufnahmeStartRef.current) / 1000);
      ueAufnahmeStartRef.current = 0;
      if (ueStoppRef.current) { clearTimeout(ueStoppRef.current); ueStoppRef.current = null; }
      void ueDienstRef.current?.stt(s).then(j => setUeSttRest(j.stt_rest_s)).catch(() => {});
    }
    if (processorRef.current) {
      processorRef.current.onaudioprocess = null;  // keine verspäteten Blöcke nach dem Stopp
      processorRef.current.disconnect();
      processorRef.current = null;
    }
    cancelAnimationFrame(rafRef.current);
    micLevelRef.current = 0;
    if (levelBarRef.current) levelBarRef.current.style.width = '0%';
    // Gutachten P2-8d: Bildschirmsperre wieder erlauben
    wakeLockRef.current?.release().catch(() => {});
    wakeLockRef.current = null;
    if (audioContextRef.current) {
      audioContextRef.current.close();
      audioContextRef.current = null;
    }
    if (mediaStreamRef.current) {
      mediaStreamRef.current.getTracks().forEach(track => track.stop());
      mediaStreamRef.current = null;
    }
  };

  // kaiscribe-startansicht-n1: kein Fall offen (Nur Befund) → Aufnahme/Abgabe/Leiste ohne Wirkung, nur der Hinweis
  const ohneFallGemeldet = (): boolean => {
    if (ohneFallRef.current) setStatusText(OHNE_FALL);
    return ohneFallRef.current;
  };
  // Start Audio Recording — v3.8.0: basis = bisheriges Diktat (SpeechMike-Nachdiktat; F10/Knopf: leer wie bisher)
  const startRecording = async (basis = '') => {
    if (ohneFallGemeldet()) return;
    try {
      if (!vertexApiKey) {
        hinweis("Fehler: Bitte tragen Sie Ihren Vertex AI API-Key in den Einstellungen ein!", 'Schlüssel fehlt – ⋯ → Schlüssel einfügen');
        setStatusText("Fehler: Vertex API-Key fehlt");
        setStatus('ready');
        return;
      }

      // Umbau Schritt 8 (Gutachten P2-9): Schlüssel wird einmal nach dem Laden geprüft. Nur wenn diese Prüfung
      // fehlschlug, vor dem Start erneut prüfen (Netzwackler beim Laden sperrt nicht dauerhaft).
      if (keyPruefung.key === vertexApiKey && keyPruefung.stand === 'fehler' && geminiNoetig(kiAnbieterAusSpeicher())) {
        setStatusText("Verifiziere API-Key...");
        setStatus('processing');
        try {
          await testGeminiAPI(vertexApiKey);
          setKeyPruefung({ key: vertexApiKey, stand: 'ok' });
        } catch (verifyErr: unknown) {
          setKeyPruefung({ key: vertexApiKey, stand: 'fehler', meldung: fehlermeldung(verifyErr) });
          setStatus('ready');
          setStatusText('API-Key ungültig');
          hinweis("Fehler bei der Key-Verifikation:\n\n" + fehlermeldung(verifyErr) + "\n\nBitte überprüfen Sie Ihren API-Key in den Einstellungen.",
            'Schlüssel ungültig: ' + fehlermeldung(verifyErr));
          return;
        }
      }

      if (UEBUNG_BASIS) {   // Übung: eigener STT-Deckel (60 min/Tag je Kürzel, an Ordi-Tagen vor 17:00 knapper)
        const d = ueDienstRef.current;
        if (!d?.token || !ueFallRef.current) { setStatusText('Übung: erst anmelden und links einen Fall wählen'); return; }
        const j = await d.stt(0).catch(() => null);
        if (ohneFallGemeldet()) return;   // Tag in der Zwischenzeit gewechselt
        setUeSttRest(j?.stt_rest_s ?? 0);
        if (!j || j.stt_rest_s <= 0) { setStatusText('Übung: Spracherkennungs-Kontingent für heute aufgebraucht'); return; }
        ueAufnahmeStartRef.current = jetztMs();
        ueStoppRef.current = setTimeout(() => setUeZeitUm(z => z + 1), Math.max(5, j.stt_rest_s / (j.faktor || 2)) * 1000);
      }
      const lauf = laeufeRef.current.neu();
      aufnahmeLaufRef.current = lauf;
      // 3.19.16: schon automatisch kopierter Befund (F10/Knopf) = fertig wie nach EOL → nächstes Diktat = neuer Befund
      const abgeschlossen = gesendetRef.current;
      basisRef.current = basis;
      abschnitteRef.current = [];
      laufendVonRef.current = 0;
      segStartRef.current = 0;
      pausiertRef.current = false;
      aufnahmeOffenRef.current = true;
      gesendetRef.current = false;
      setBefundWartet(false);
      setRepariert('');
      setTranscript(basis);
      // 3.19.16: das rechte Feld wird beim Start nie mehr geleert — Text rechts = Ergänzung (befundfeld.ts modus)
      // kaiscribe-knie-ganzbein-n1: Übung mit unberührtem IB-Lab-Gerüst = EXE-Modus GERUEST (neuer Befund, Ordi-Kette)
      const zielJetzt = einfuegeZielRef.current;
      const geruest = !!UEBUNG_BASIS && nurGeruest(ueFallRef.current, structuredReportRef.current, basis,
        !!zielJetzt && zielJetzt[0] !== zielJetzt[1]);
      if (geruest) einfuegeZielRef.current = null;   // Cursor im Gerüst: wie die EXE neuer Befund statt Einfügen
      geruestLaufRef.current = geruest ? structuredReportRef.current : '';
      einbauRef.current = modus(structuredReportRef.current, geruest, !!einfuegeZielRef.current, false, abgeschlossen);
      vorLaufRef.current = structuredReportRef.current;
      ergBisRef.current = 0; ergOffenRef.current = 0; ergKetteRef.current = Promise.resolve();
      ergZielRef.current = einfuegeZielRef.current; ergLetztRef.current = null; ergVorherRef.current = null;
      ergEolRef.current = false;
      setStatus('recording');
      setStatusText(einfuegeZielRef.current ? ERGAENZUNG_AUFNAHME
        : EINBAU_STATUS[einbauRef.current]?.aufnahme ?? 'Aufnahme läuft...');
      // kaiscribe-grundgeruest-bau-a: Nur Befund – jeder Abschnitt (Pause/Stopp) wird eingearbeitet, Markierung festgehalten
      nbAufnahmeRef.current = nbAnRef.current;
      if (nbAnRef.current) {
        if (zielJetzt && zielJetzt[0] !== zielJetzt[1]) nbAuswahlRef.current = { von: zielJetzt[0], bis: zielJetzt[1], zeit: jetztMs() };
        const m = nbMarkeRef.current || nbMarkeFesthalten();
        // zusatzdiktat-n1 (Georg 31.12.2026): Cursor im Befund → das Nachdiktat gehört dorthin, nicht „irgendwohin“
        nbCursorFesthalten(m || !zielJetzt || zielJetzt[0] !== zielJetzt[1] ? null : zielJetzt[0], !!m);
        einfuegeZielRef.current = null; einbauRef.current = null; geruestLaufRef.current = '';
        nbBisRef.current = 0; nbChunkVonRef.current = 0; nbVorschauRef.current = '';
        setStatusText(m ? `● Aufnahme – ersetzt markierten Text (${m.alt.length} Zeichen)` : nbCursorRef.current ? '● Aufnahme – Nachdiktat am Cursor' : '● Aufnahme');
      }
      pufferRef.current = new Int16Puffer();

      // Reset chunk refs
      lastProcessedIndexRef.current = 0;
      chunkTranscriptsRef.current = [];
      pendingPromisesRef.current = [];
      activeRequestsCountRef.current = 0;
      setIsTranscribingChunk(false);

      // Request microphone without DSP constraints to preserve raw speech quality
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: {
          deviceId: selectedDeviceId ? { exact: selectedDeviceId } : undefined,
          echoCancellation: false,
          noiseSuppression: false,
          autoGainControl: false
        }
      });
      mediaStreamRef.current = stream;
      // Gutachten P2-8d: Bildschirm bleibt während der Aufnahme an (iPhone beendet sonst die Aufnahme)
      navigator.wakeLock?.request('screen').then(lock => {
        if (mediaStreamRef.current === stream) wakeLockRef.current = lock;
        else lock.release().catch(() => {});
      }).catch(() => { /* nicht unterstützt oder abgelehnt — Aufnahme läuft trotzdem */ });

      // Start AudioContext at native preferred hardware sample rate (avoids resampling dropouts)
      const AudioContextClass = AudioKontextKlasse();
      const audioContext = new AudioContextClass();
      audioContextRef.current = audioContext;
      actualSampleRateRef.current = audioContext.sampleRate;
      resamplerRef.current = new Resampler16k(audioContext.sampleRate);
      console.log(`[AUDIO] AudioContext initialized at native sample rate: ${audioContext.sampleRate} Hz`);

      const source = audioContext.createMediaStreamSource(stream);
      const processor = audioContext.createScriptProcessor(4096, 1, 1);
      processorRef.current = processor;

      source.connect(processor);
      processor.connect(audioContext.destination);

      processor.onaudioprocess = (e) => {
        if (pausiertRef.current) { micLevelRef.current = 0; return; }  // v3.8.0: Pause — Mikrofon offen, Audio verwerfen
        const inputData = e.inputBuffer.getChannelData(0);
        // Umbau Schritt 9: sofort auf 16 kHz Int16 — nur das landet im Puffer
        if (resamplerRef.current) pufferRef.current.anhaengen(resamplerRef.current.push(inputData));

        let sum = 0;
        for (let i = 0; i < inputData.length; i++) sum += inputData[i] * inputData[i];
        micLevelRef.current = Math.min(100, Math.round(Math.sqrt(sum / inputData.length) * 400));
      };

      // Pegelanzeige: höchstens einmal pro Bildschirmbild, ohne React-Neuzeichnen der App
      const pegelZeichnen = () => {
        if (levelBarRef.current) levelBarRef.current.style.width = `${micLevelRef.current}%`;
        rafRef.current = requestAnimationFrame(pegelZeichnen);
      };
      cancelAnimationFrame(rafRef.current);
      rafRef.current = requestAnimationFrame(pegelZeichnen);

      // Set up chunked interval for real-time visual feedback
      if (chunkIntervalRef.current) {
        clearInterval(chunkIntervalRef.current);
      }
      chunkIntervalRef.current = setInterval(() => processNextAudioChunk(lauf), 6000);

    } catch (err: unknown) {
      console.error(err);
      setStatus('ready');
      setStatusText('Fehler beim Mikrofonzugriff.');
      hinweis("Mikrofonzugriff verweigert oder nicht verfügbar: " + fehlermeldung(err),
        'Mikrofon nicht erlaubt – in Safari: aA → Website-Einstellungen → Mikrofon „Erlauben“');
    }
  };

  // Stop Audio Recording & Process Result — v3.8.0: auch aus der Pause; kontrolle = SpeechMike-INS (nicht kopieren)
  const stopRecording = async (kontrolle = false) => {
    if (status !== 'recording' && status !== 'paused') return;
    const lauf = aufnahmeLaufRef.current ?? laeufeRef.current.neu();
    aufnahmeOffenRef.current = false;
    pausiertRef.current = false;
    setRepariert('');

    setStatus('processing');
    setStatusText('Verarbeite Audio...');

    if (chunkIntervalRef.current) {
      clearInterval(chunkIntervalRef.current);
      chunkIntervalRef.current = null;
    }

    // Rest des Resamplers in den Puffer, dann den letzten Chunk BEFORE closing context
    if (resamplerRef.current) pufferRef.current.anhaengen(resamplerRef.current.flush());
    resamplerRef.current = null;
    if (nbAufnahmeRef.current) {   // kaiscribe-grundgeruest-bau-a: Rest seit der letzten Pause einarbeiten, nie neu bauen
      audioStoppen();
      nbAbschnitt(lauf, pufferRef.current.laenge, true);
      return;
    }
    if (ergBisRef.current > 0 || ergOffenRef.current > 0) {
      // ergaenzung-ohne-ins-n1: die Pausen haben schon eingefügt → nur noch der Rest seit der letzten Pause, nie neu bauen
      audioStoppen();
      setStatusText(ERGAENZUNG_LAEUFT);
      ergAbschnitt(lauf, pufferRef.current.laenge, true, kontrolle);
      return;
    }
    processNextAudioChunk(lauf);
    audioStoppen();

    // Rettung ohne Volltranskription: Live-Chunks bzw. reparierte Abschnitte (ohne Pause = alle Chunks wie bisher)
    const chunkText = () => diktatAnzeige('', abschnitteRef.current, chunkTranscriptsRef.current, laufendVonRef.current);
    // v3.8.0 Nachdiktat: links steht das Gesamtdiktat (bisher + neu); mit Cursor im Befund wird nur das NEUE eingefügt
    const basis = basisRef.current;
    const mitBasis = (t: string) => [basis, t].map(x => x.trim()).filter(Boolean).join(' ');
    const ziel = einfuegeZielRef.current;  // v3.5.0: gemerkte Cursor-Stelle (null = normaler Befund)
    einfuegeZielRef.current = null;
    const ergaenzung = einbauRef.current === 'ergaenzung';  // 3.19.16: Text rechts, kein Cursor → einbauen
    const nurNeu = !!ziel || ergaenzung;
    await befundLauf(lauf, {
      transkribieren: async () => {
        const st = lauf.nurAktuell(setStatusText);
        // Wait for any active/pending chunk requests to finish
        if (pendingPromisesRef.current.length > 0) {
          st('Warte auf ausstehende Chunk-Transkriptionen...');
          await Promise.all(pendingPromisesRef.current);
        }

        // FULL-AUDIO RE-TRANSCRIPTION: das komplette Diktat noch einmal an chirp_3 (voller Kontext)
        let finalRawText = '';
        let sttFehler: unknown = null;
        try {
          // Das komplette Diktat liegt schon als 16-kHz-Int16 im Puffer (Umbau Schritt 9)
          const alle = pufferRef.current.ansicht();
          if (alle.length > 0) {
            const fullWavBlob = wavFromInt16(alle);
            console.log(`[FULL-AUDIO] Re-transcribing complete recording (${alle.length} samples, ${(alle.length / 16000).toFixed(1)}s)`);
            st('Volltranskription läuft (komplettes Diktat)...');
            finalRawText = (await transcribeAudio(fullWavBlob, true, sttKontext(lauf))).trim();
          }
        } catch (fullAudioErr: unknown) {
          if (istAbbruch(fullAudioErr)) throw fullAudioErr;
          console.warn('[FULL-AUDIO] Re-transcription failed, falling back to chunk transcripts:', fehlermeldung(fullAudioErr));
          sttFehler = fullAudioErr;
          finalRawText = chunkText();
        }

        // If full-audio transcription returned empty, also fall back
        if (!finalRawText.trim()) {
          console.warn('[FULL-AUDIO] Empty result, falling back to chunk transcripts.');
          finalRawText = chunkText();
        }
        // Gutachten P2-10: ohne verwertbaren Text die echte Google-Meldung zeigen statt „kein Text erkannt“
        if (!finalRawText.trim() && sttFehler) throw sttFehler;
        return nurNeu ? finalRawText : mitBasis(finalRawText);  // v3.8.0: Nachdiktat hängt an (Ergänzung: nur neu)
      },
      // kaiscribe-uebung-cas-leistungen-n1: Übung = EXE-Kette (kein Call 0; die Fehlhör-Liste wendet die Kette selbst an)
      korrigieren: ueEXEKette(!!ziel || ergaenzung) ? async text => text
        : (text, signal) => correctTranscriptionWithGemini(text, genKontext(lauf, signal)),
      // v3.2: gleiche Kette wie die EXE (Regionen trennen → je Region Bypass oder Gemini → Ergebnis nummerieren)
      befundErstellen: (text, signal) => befundOderText(text, genKontext(lauf, signal), ziel, ergaenzung),
    }, { ...befundUi(kontrolle, nurNeu ? 'ergaenzung' : 'neu'), transkript: (t: string) => {
      setTranscript(ziel ? basis : nurNeu ? mitBasis(t) : t);   // ergaenzung-ohne-ins-n1: Cursor → links nichts anhängen
      if (!nurNeu) transkriptKsRef.current = t;
    } },
    { transkriptVorPruefung: true, fehlerPrefix: 'Fehler bei der Transkription oder KI-Strukturierung: ' });
  };

  // v3.8.0 SpeechMike-Pause: Audio ab jetzt verwerfen (Mikrofon bleibt offen → „Weiter“ ohne Anlaufzeit) und den
  // Abschnitt seit Start/Weiter sofort reparieren (chirp_3 + Fehlhör-Liste) — NUR für die Anzeige; der Endtext kommt
  // beim Beenden wie bisher aus der ganzen Aufnahme (Messung 11.10., docs/benchmarks/pause_segmente_2026-10-11.txt).
  const pausieren = () => {
    const lauf = aufnahmeLaufRef.current;
    if (!lauf || statusRef.current !== 'recording') return;
    pausiertRef.current = true;
    if (resamplerRef.current) {
      pufferRef.current.anhaengen(resamplerRef.current.flush());
      resamplerRef.current = new Resampler16k(actualSampleRateRef.current);
    }
    processNextAudioChunk(lauf);  // letzter Live-Chunk dieses Abschnitts
    const start = segStartRef.current, ende = pufferRef.current.laenge;
    const abschnitt: Abschnitt = { chunkVon: laufendVonRef.current, chunkBis: chunkTranscriptsRef.current.length, text: null };
    abschnitteRef.current = [...abschnitteRef.current, abschnitt];
    laufendVonRef.current = chunkTranscriptsRef.current.length;
    setStatus('paused');
    if (nbAufnahmeRef.current) { nbAbschnitt(lauf, ende, false); return; }   // Nur Befund: Abschnitt einarbeiten
    setStatusText(einfuegeZielRef.current ? ERGAENZUNG_PAUSE
      : einbauRef.current && EINBAU_STATUS[einbauRef.current] ? EINBAU_STATUS[einbauRef.current]!.pause
        : 'Pause – Record: weiter · INS: Befund erstellen');
    if (pauseFuegtEin(!!einfuegeZielRef.current)) { ergAbschnitt(lauf, ende, false, true); return; }  // ohne INS
    anzeigeAktualisieren();
    if (ende - start < 8000) return;  // unter 0,5 s: nichts zu reparieren
    setRepariert('laeuft');
    transcribeAudio(sliceWav(pufferRef.current.ansicht(), start, ende), true, sttKontext(lauf)).then(t => {
      if (!lauf.aktuell() || !aufnahmeOffenRef.current) return;  // Endtext läuft schon oder neuer Lauf
      const text = applyMisheard(t.trim(), MISHEARD_COMPILED);
      if (text) abschnitt.text = text;
      anzeigeAktualisieren();
      setRepariert(text ? 'fertig' : '');
    }).catch((err: unknown) => {
      if (!istAbbruch(err)) console.warn('[SPEECHMIKE] Reparatur des Abschnitts fehlgeschlagen — Live-Text bleibt:', fehlermeldung(err));
      if (lauf.aktuell() && aufnahmeOffenRef.current) setRepariert('');
    });
  };

  // ergaenzung-ohne-ins-n1 (Sync: RaKScribe.py _erg_abschnitt/_erg_einsetzen): Audio seit dem zuletzt Eingefügten bis
  // ende erkennen (chirp_3 nur auf diesem Abschnitt → Fehlhör-Liste + Call 0 → wie „Nur Text“) und wörtlich an die
  // Stelle setzen (erster Abschnitt: Cursor/Markierung beim Start, danach hinter das zuletzt Eingefügte). fertig = Stopp.
  const ergAbschnitt = (lauf: Lauf, ende: number, fertig: boolean, kontrolle: boolean) => {
    const s = ergBisRef.current;
    ergBisRef.current = Math.max(s, ende);
    const lang = ende - s >= 8000;
    if (!lang && !fertig) return;   // unter 0,5 s: nichts einzufügen
    const wav = lang ? sliceWav(pufferRef.current.ansicht(), s, ende) : null;
    ergOffenRef.current++;
    if (statusRef.current === 'paused') setStatusText(ERGAENZUNG_LAEUFT);
    ergKetteRef.current = ergKetteRef.current.then(async () => {
      let t = '';
      if (wav && lauf.aktuell()) {
        try {
          const roh = (await transcribeAudio(wav, true, sttKontext(lauf))).trim();
          if (roh) t = nurTextAusDiktat(await correctTranscriptionWithGemini(roh, genKontext(lauf, lauf.signal)), genKontext(lauf, lauf.signal));
        } catch (err: unknown) {
          if (!istAbbruch(err)) console.warn('[EINFÜGEN] Abschnitt der Ergänzung nicht erkannt:', fehlermeldung(err));
        }
      }
      ergOffenRef.current = Math.max(0, ergOffenRef.current - 1);
      if (!lauf.aktuell()) return;
      const z = ergLetztRef.current !== null ? [ergLetztRef.current, ergLetztRef.current] : ergZielRef.current;
      let nurZeichen = false;   // kaiscribe-punkt-satzende-n1: „Punkt“ am Abschnittsanfang → ans Wort davor
      if (t && z) { t = sttWoerterAnschluss(structuredReportRef.current.slice(0, z[0]), t); nurZeichen = !t.trim(); }
      if (t.trim() && z) {
        const vorher = structuredReportRef.current;
        const [neu, cursor] = einfuegen(vorher, z[0], z[1], t, grossSatzanfangRef.current);
        if (ergVorherRef.current === null) ergVorherRef.current = vorher;
        structuredReportRef.current = neu;   // nächster Abschnitt baut auf diesem Stand auf
        setStructuredReport(neu);
        rueckRef.current = ergVorherRef.current;
        ergLetztRef.current = cursor;
        setReportView('text');
        setCursorSetzen([cursor, cursor]);
      } else if (wav && !nurZeichen) setStatusText('⚠ Ergänzung nicht erkannt – bitte die Stelle noch einmal diktieren');
      if (fertig) {
        if (ergOffenRef.current) return;
        einfuegeZielRef.current = null;
        einbauRef.current = null;
        setStatus('ready');
        setReportView('formatiert');   // kaiscribe-knie-ganzbein-n1: Ergänzung fertig → Titel wieder fett (wie EXE)
        if (kontrolle) { setBefundWartet(true); setStatusText(ergEolRef.current ? ERGAENZUNG_EOL_FERTIG : `${ERGAENZUNG} eingefügt`); }
        else if (await copyTextToClipboard(structuredReportRef.current)) { gesendetRef.current = true; setStatusText(`${ERGAENZUNG} eingefügt`); }
        ergEolRef.current = false;
      } else if (statusRef.current === 'paused' && !ergOffenRef.current) {
        setStatusText(t && ergEolRef.current ? ERGAENZUNG_EOL_FERTIG : ERGAENZUNG_PAUSE);
        if (t) ergEolRef.current = false;
      }
    });
  };
  // Pause, alles steht rechts → Aufnahme ohne weiteres Einfügen beenden (EOL schließt direkt ab)
  const ergBeenden = () => {
    aufnahmeOffenRef.current = false;
    pausiertRef.current = false;
    if (chunkIntervalRef.current) { clearInterval(chunkIntervalRef.current); chunkIntervalRef.current = null; }
    resamplerRef.current = null;
    audioStoppen();
    einfuegeZielRef.current = null;
    einbauRef.current = null;
    setStatus('ready');
  };
  // EOL/„Befund kopieren“ während einer Ergänzung: offenes Diktat erst einfügen (nie still verlieren, nie „Erst INS“)
  const ergJetztEinfuegen = () => {
    if (statusRef.current === 'recording' && einfuegeZielRef.current) pausieren();
    else if (statusRef.current === 'recording' || statusRef.current === 'paused') void stopRecording(true);
  };
  const ergEolAktion = () => eolAktion(statusRef.current === 'recording' ? 'RECORDING' : statusRef.current === 'paused' ? 'PAUSED'
    : statusRef.current === 'processing' ? 'PROCESSING' : 'READY', einbauRef.current, !!einfuegeZielRef.current, ergOffenRef.current);

  const fortsetzen = () => {
    if (statusRef.current !== 'paused') return;
    segStartRef.current = pufferRef.current.laenge;
    pausiertRef.current = false;
    setStatus('recording');
    setStatusText(einfuegeZielRef.current ? ERGAENZUNG_AUFNAHME
      : einbauRef.current && EINBAU_STATUS[einbauRef.current] ? EINBAU_STATUS[einbauRef.current]!.aufnahme : 'Aufnahme läuft...');
  };

  // Manual Copy Result
  const handleCopyReport = async () => {
    if (['einfuegen', 'warten'].includes(ergEolAktion())) {   // ergaenzung-ohne-ins-n1: erst die offene Ergänzung
      if (statusRef.current !== 'processing') ergJetztEinfuegen();
      setStatusText('Ergänzung wird eingefügt – danach „Befund kopieren“ noch einmal');
      return;
    }
    if (!structuredReport) return;
    await copyTextToClipboard(structuredReport);
  };

  // Audio File Upload Handler — feeds uploaded audio through the same STT + Gemini pipeline
  const handleAudioUpload = async (file: File) => {
    if (UEBUNG_BASIS) { setStatusText('Übung: bitte diktieren – Audio-Dateien sind hier aus'); return; }
    // Umbau Schritt 8 (Gutachten P2-7): keine zweite Kette parallel zu Aufnahme oder Verarbeitung
    if (statusRef.current === 'processing' || statusRef.current === 'recording' || statusRef.current === 'paused') {
      setStatusText(statusRef.current !== 'processing'
        ? 'Bitte zuerst die Aufnahme beenden — Audio-Datei nicht übernommen.'
        : 'Bitte warten — es wird gerade ein Befund erstellt. Audio-Datei nicht übernommen.');
      return;
    }
    const lauf = laeufeRef.current.neu();
    gesendetRef.current = false;
    setBefundWartet(false);
    setStatus('processing');
    setStatusText('Verarbeite hochgeladenes Audio...');
    setTranscript('');
    vorLaufRef.current = structuredReportRef.current;  // 3.19.16: Strg+Z holt den Befund davor zurück
    standLeeren();
    rueckRef.current = vorLaufRef.current.trim() ? vorLaufRef.current : null;
    setStructuredReport('');

    await befundLauf(lauf, {
      // Step 1: Transkription via Google Cloud STT (Whisper nur lokal als Fallback)
      transkribieren: async () => {
        lauf.nurAktuell(setStatusText)('Spracherkennung läuft (Google Cloud STT)...');
        const ctx = sttKontext(lauf);
        return mitFallback(async () => transcribeFullAudioWithGoogle(await decodeFileToWavBlob(file), ctx), file, ctx);
      },
      // Step 1.5: LLM-Korrektur der STT-Ergebnisse
      korrigieren: (text, signal) => correctTranscriptionWithGemini(text, genKontext(lauf, signal)),
      // Step 2: v3.2 — dieselbe Kette wie Aufnahme und EXE (Regionen trennen → Bypass/Gemini → Ergebnis nummerieren)
      befundErstellen: (text, signal) => befundOderText(text, genKontext(lauf, signal)),
    }, befundUi(), { statusVorBefund: 'KI-Strukturierung läuft (Gemini Flash)...', fehlerPrefix: 'Fehler bei Audio-Upload-Verarbeitung: ' });
  };

  // v3.6.0 (Peter 07.10.): getippten/eingefügten Text im Diktat-Feld ohne Aufnahme strukturieren (Knopf bzw.
  // Strg+Enter). Gleiche Kette wie die EXE (befund_aus_text): Fehlhör-Liste → Befund; kein Call 0 (getippter Text hat
  // keine Spracherkennungsfehler), immer strukturiert — auch bei „Nur Text“.
  // v3.8.0: kontrolle = SpeechMike-INS ohne Aufnahme → Ergebnis nur anzeigen (EOL schickt weiter); bei „Nur Text“ die
  // Nur-Text-Kette (Fehlhör-Liste → Call 0 → Satz-Bausteine, Peter 11.10. Nachtrag 4). Knopf/Strg+Enter wie bisher.
  const befundAusText = async (kontrolle = false) => {
    if (statusRef.current === 'processing' || statusRef.current === 'recording' || statusRef.current === 'paused'
      || !keysReadyRef.current || ohneFallGemeldet()) return;
    const text = transcript.trim();
    if (!text) {
      setStatusText(kontrolle ? 'Kein Diktat – erst Record drücken' : 'Bitte zuerst den Diktattext links eintippen oder einfügen.');
      return;
    }
    const rechts = structuredReportRef.current;
    // kaiscribe-uebung-geruest-fehlt-n1/n3 (Soll-Fall RH57, Abnahme KL 12.12.2026) = RaKScribe.befund_aus_text
    // (_feld_ist_geruest): steht rechts noch das unberührte Gerüst, gilt auch beim getippten Text der Gerüst-Modus
    // (neuer Befund, Gerüst-Teile, Ergebnis (b)) – auch bei INS ohne den „geänderter Befund“-Riegel
    const geruest = !!UEBUNG_BASIS && nurGeruest(ueFallRef.current, rechts, '', false);
    if (kontrolle && rechts.trim() && !geruest) {
      // 3.19.16 (Sync: RaKScribe.py befund_aus_text): SpeechMike-INS ohne neue Aufnahme baut einen stehenden Befund
      // nicht still neu — nur, wenn links seit diesem Befund geändert wurde und rechts nichts von Hand dazukam
      if (standKsRef.current === null || rechts.trim() !== standKsRef.current.trim()) {
        setStatusText('Rechts steht ein geänderter Befund – Restructure baut ihn neu, F1 = Neu');
        return;
      }
      if (text === (transkriptKsRef.current ?? '').trim()) { setStatusText('Befund steht schon rechts – EOL schickt ihn weiter'); return; }
    }
    const lauf = laeufeRef.current.neu();
    einfuegeZielRef.current = null;
    geruestLaufRef.current = geruest ? rechts : '';
    einbauRef.current = geruest ? 'geruest' : 'neu';
    vorLaufRef.current = rechts;
    transkriptKsRef.current = text;
    gesendetRef.current = false;
    setBefundWartet(false);
    setStatus('processing');
    setStructuredReport('');
    const nurTextKette = kontrolle && nurTextRef.current;
    await befundLauf(lauf, {
      transkribieren: async () => text,
      korrigieren: nurTextKette
        ? (t, signal) => correctTranscriptionWithGemini(t, genKontext(lauf, signal))
        : ueEXEKette() ? async t => t   // Übung: die EXE-Kette wendet die Fehlhör-Liste selbst an (nicht doppelt)
          : async t => applyMisheard(t, MISHEARD_COMPILED),
      befundErstellen: nurTextKette
        ? async t => nurTextAusDiktat(t, genKontext(lauf, lauf.signal))
        : (t, signal) => befundKette(t, genKontext(lauf, signal)),
    }, befundUi(kontrolle), { statusVorBefund: 'KI-Strukturierung läuft (Gemini Flash)...', fehlerPrefix: 'Fehler bei der KI-Strukturierung: ' });
  };

  // Reset fields — Umbau Schritt 8: bricht laufende Aufnahme/Verarbeitung ab (nichts wird mehr eingefügt)
  const handleReset = () => {
    laeufeRef.current.abbrechen();
    einfuegeZielRef.current = null;
    aufnahmeLaufRef.current = null;
    if (chunkIntervalRef.current) {
      clearInterval(chunkIntervalRef.current);
      chunkIntervalRef.current = null;
    }
    audioStoppen();
    resamplerRef.current = null;
    lastProcessedIndexRef.current = 0;
    chunkTranscriptsRef.current = [];
    pendingPromisesRef.current = [];
    activeRequestsCountRef.current = 0;
    setIsTranscribingChunk(false);
    // v3.8.0 SpeechMike: Pause, Abschnitte, Nachdiktat, Kontrollschritt verwerfen
    pausiertRef.current = false;
    aufnahmeOffenRef.current = false;
    abschnitteRef.current = [];
    laufendVonRef.current = 0;
    segStartRef.current = 0;
    basisRef.current = '';
    gesendetRef.current = false;
    einbauRef.current = null;
    standLeeren();  // 3.19.16: F1/F9 Neu und EOL = neuer Fall → Reset-/Restructure-Stand und Strg+Z verworfen
    setBefundWartet(false);
    setRepariert('');

    setTranscript('');
    setStructuredReport('');
    setStatus('ready');
    setStatusText('Bereit');
  };

  // ── 3.19.16 (Peter 20.11.2026): Knöpfe im Befund-Kopf (Sync: RaKScribe.py befund_leeren/_zuruecksetzen/_umbauen) ──
  const befundfeldFrei = (was: string): boolean => {
    if (statusRef.current !== 'ready' || !keysReadyRef.current) { setStatusText(`${was}: erst Aufnahme/Verarbeitung abschließen`); return false; }
    return true;
  };
  const befundLeeren = () => {  // Clear all: Feld (und Diktat dazu) leeren, nächstes Diktat = neuer Befund
    if (!befundfeldFrei('Clear all')) return;
    const vorher = structuredReportRef.current;
    if (vorher.trim()) rueckRef.current = vorher;
    setStructuredReport('');
    setTranscript('');
    basisRef.current = '';
    gesendetRef.current = false;
    setBefundWartet(false);
    standKsRef.current = transkriptKsRef.current = null;
    einfuegeZielRef.current = null;
    einbauRef.current = null;
    setStatusText('Befundfeld geleert – nächstes Diktat = neuer Befund · Strg+Z holt ihn zurück');
  };
  const befundZuruecksetzen = () => {  // Reset: erster Befundvorschlag dieses Falls
    if (!befundfeldFrei('Reset')) return;
    const erst = standErstRef.current;
    if (!erst) { setStatusText('Reset: noch kein Befundvorschlag in diesem Fall'); return; }
    if (structuredReportRef.current === erst) { setStatusText('Reset: es steht schon der erste Befundvorschlag da'); return; }
    feldSetzen(erst);
    standKsRef.current = erst;
    setStatusText('Erster Befundvorschlag wiederhergestellt – Strg+Z = Stand davor');
  };
  const befundUmbauenKnopf = async () => {  // Restructure: Peters Änderungen haben Vorrang, nur zur Kontrolle
    if (!befundfeldFrei('Restructure')) return;
    const aktuell = structuredReportRef.current;
    if (!aktuell.trim()) { setStatusText('Restructure: das Befundfeld ist leer'); return; }
    const lauf = laeufeRef.current.neu();
    setStatus('processing');
    setStatusText('Restructure läuft – dein Text hat Vorrang …');
    try {
      const erg = await befundUmbauen(aktuell, standKsRef.current ?? '', genKontext(lauf, lauf.signal));
      if (!lauf.aktuell()) return;
      setStatus('ready');
      if (erg.leer) { setStatusText('Restructure: keine Änderung seit dem letzten KaiScribe-Stand – nichts umzubauen'); return; }
      if (structuredReportRef.current !== aktuell) { setStatusText('Restructure verworfen: der Befund wurde währenddessen geändert – bitte erneut'); return; }
      feldSetzen(erg.report, aktuell);
      standKsRef.current = erg.report;
      setBefundWartet(true);
      setStatusText(erg.hinweise.length ? `⚠ ${erg.hinweise[0]}${erg.hinweise.length > 1 ? ` (+${erg.hinweise.length - 1})` : ''}`
        : 'Befund neu aufgebaut – deine Änderungen haben Vorrang · Strg+Z = Stand davor');
    } catch (err: unknown) {
      if (!lauf.aktuell()) return;
      setStatus('ready');
      setStatusText('Restructure fehlgeschlagen.');
      if (!istAbbruch(err)) hinweis('Restructure fehlgeschlagen: ' + fehlermeldung(err), 'Neu strukturieren fehlgeschlagen: ' + fehlermeldung(err));
    }
  };
  // Strg+Z im Befund (beide Ansichten): Stand vor dem letzten KaiScribe-Schritt, nochmal = wieder vor
  const rueckgaengig = (): boolean => {
    const alt = rueckRef.current;
    if (alt === null || statusRef.current !== 'ready') return false;
    rueckRef.current = structuredReportRef.current;
    nbRueckTextRef.current = alt;      // zurückgeholter Stand ist nichts von Hand Eingefügtes (handsaetze)
    setStructuredReport(alt);
    setStatusText('Vorheriger Stand zurück – Strg+Z noch einmal = wieder vor');
    return true;
  };
  const strgZ = (e: React.KeyboardEvent) => {
    if ((e.ctrlKey || e.metaKey) && !e.shiftKey && e.key.toLowerCase() === 'z' && nbAnRef.current
      && structuredReportRef.current === nbLetzterRef.current && nbEvRef.current.length) {   // Nur Befund: ↶ wie gesprochen
      e.preventDefault(); nbLeisteRef.current('rueckgaengig'); return;
    }
    if ((e.ctrlKey || e.metaKey) && !e.shiftKey && e.key.toLowerCase() === 'z' && rueckgaengig()) e.preventDefault();
  };

  // ── kaiscribe-kompakt-handy-n1: Kompaktansicht (Testumgebung fürs Handy) – gleiche Kette, nur andere Oberfläche ──
  const ansichtSetzen = (a: Ansicht) => {
    localStorage.setItem(ANSICHT_SPEICHER, a);
    const u = new URL(window.location.href);
    if (u.searchParams.has('ansicht')) { u.searchParams.set('ansicht', a); window.history.replaceState(null, '', u.toString()); }
    setMenuOpen(false);
    setAnsicht(a);
  };
  // Vorschlag eines Testfalls = KaiScribe-Stand (Ziel von „Zurück“, Basis für „Neu strukturieren“); neuer Fall = Stände neu
  const kompaktVorschlagSetzen = (t: string, neuerFall: boolean) => {
    if (statusRef.current !== 'ready') return;
    if (neuerFall) { standLeeren(); setTranscript(''); }
    feldSetzen(t);
    standErstRef.current = standKsRef.current = t;
    gesendetRef.current = false;
    einfuegeZielRef.current = null;
    einbauRef.current = null;
    setBefundWartet(false);
  };
  // Runder Aufnahme-Knopf: Start/Stopp (statt SpeechMike/F10). Cursor/Markierung → dort wörtlich, sonst Ergänzung im
  // passenden Abschnitt (danach Neu strukturieren, wenn eingeschaltet). Nie automatisch kopieren (kontrolle = true).
  const kompaktAufnahme = (ziel: [number, number] | null) => {
    if (!keysReady) { setKpOhneSchluessel(false); return; }
    if (status === 'recording' || status === 'paused') { void stopRecording(true); return; }
    if (status !== 'ready') return;
    einfuegeZielRef.current = ziel && structuredReportRef.current.trim() ? ziel : null;
    kpUmbauRef.current = !einfuegeZielRef.current && !!structuredReportRef.current.trim();
    kpVorTextRef.current = structuredReportRef.current;
    void startRecording();
  };

  // Refs to avoid stale closures in global keyboard event listeners (Umbau Schritt 19: useLatest)
  // ── kaiscribe-uebung-n1: Übungsmodus ──
  const ueDienstRef = useRef<UebungDienst | null>(UEBUNG_BASIS ? (() => {
    const d = new UebungDienst(UEBUNG_BASIS);
    d.probe = new URL(window.location.href).searchParams.has('probe');   // Live-Probe: Testeintrag, kein Regel-Vorschlag
    return d;
  })() : null);
  const ueAufnahmeStartRef = useRef<number>(0);
  const ueStoppRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const [ueAngemeldet, setUeAngemeldet] = useState<string>('');
  const [ueKuerzel, setUeKuerzel] = useState<string>(() => localStorage.getItem('uebung_kuerzel') || 'kp');
  useEffect(() => { setUnnumUebung(UEBUNG_BASIS !== null && ueKuerzel === 'rg'); }, [ueKuerzel]);   // Übung rg: Vergleich und Beurteilbarkeit ohne Nummer (Georg 28.12.2026)
  const [ueKennwort, setUeKennwort] = useState<string>('');
  const [ueFehler, setUeFehler] = useState<string>('');
  const [ueTage, setUeTage] = useState<string[]>([]);
  const [ueTag, setUeTag] = useState<string>('');
  const [ueFaelle, setUeFaelle] = useState<UebungFallKurz[]>([]);
  const [ueFall, setUeFall] = useState<UebungFall | null>(null);
  const ueFallRef = useLatest(ueFall);
  const ueTagRef = useLatest(ueTag);
  // ── kaiscribe-grundgeruest-bau-a (Georg 12.12.2026): „Nur Befund“ für rg – Befund rechts = nur_befund der Fassung
  // (Übungsdienst /api/nurbefund, wie die EXE, ohne Modell) aus Gerüst + Ereignissen (eingearbeitete Diktat-Abschnitte,
  // Leisten-Klicks, Markierung überdiktiert). Diktatfenster ausgeblendet (für Diagnose einblendbar), INS ohne Funktion.
  const nbArzt = !!UEBUNG_BASIS && !!ueAngemeldet && nbAktiv(ueAngemeldet, typeof window !== 'undefined' ? window.location.href : '');
  const nbAn = nbArzt && !!ueFall?.geruest_normal;
  const nbAnRef = useLatest(nbAn);
  // kaiscribe-startansicht-n1 (Georg 01.01.2027): ohne offenen Fall dieselbe Ansicht mit leerem Feld „Bitte Fall wählen“ –
  // nur die ANSICHT (nbSicht); Rechnung, Aufnahme, EOL und Leiste hängen weiter am offenen Fall (nbAn).
  const ohneFall = nbArzt && !ueFall;
  const nbSicht = nbAn || ohneFall;
  const nbArztRef = useLatest(nbArzt);
  const ohneFallRef = useLatest(ohneFall);
  const [nbStand, setNbStand] = useState<NbStand | null>(null);
  const nbNdRef = useRef<NbStand | null>(null);
  // kaiscribe-notiz-hermes-n1: gespeicherte Notizen dieses Falls (nur Anzeige), noch nicht abgelegte, Stand vor der Live-Vorschau
  const [nbHermes, setNbHermes] = useState<HermesNotiz[]>([]);
  const [nbHermesHinweise, setNbHermesHinweise] = useState<string[]>([]);
  const nbHermesNeuRef = useRef<{ n: HermesNotiz; tag: string; fall: UebungFall }[]>([]);
  const nbHermesReinRef = useRef<boolean>(false);
  const nbVorRef = useRef<{ st: NbStand | null; text: string } | null>(null);
  const nbRueckTextRef = useRef<string | null>(null);   // mit Strg+Z zurückgeholter Stand (#969)
  const nbAntRef = useRef<NbAntworten>({});   // diagnose-beschreibung-n1: KI-Antworten des Falls (Beschreibung aus Diagnose)
  const nbSttRef = useLatest<string[] | undefined>(nbStand?.stt_hinweise);   // Teil B §8: Senf-Fachwörter für die Spracherkennung
  const [nbOffen, setNbOffen] = useState<number>(0);
  const [nbEolVor, setNbEolVor] = useState<boolean>(false);
  const [nbZiel, setNbZiel] = useState<NbZiel>('vidierliste');
  const nbZielRef = useLatest(nbZiel);
  const [nbZielGemerkt, setNbZielGemerkt] = useState<NbZiel>('vidierliste');
  const [nbDiktatZeigen, setNbDiktatZeigen] = useState<boolean>(false);
  const [nbMenue, setNbMenue] = useState<boolean>(false);
  // kaiscribe-besprochenes-bauen-n1: Befund-Vorschau (Druckansicht, Georg 17.12.2026) – nur Ansicht
  const [druck, setDruck] = useState<DruckSeite[] | null>(null);
  const druckWunschRef = useRef<boolean>(false);
  // Befund-Vorschau: Esc schließt (zurück zum Befund)
  useEffect(() => {
    if (!druck) return;
    const onKey = (e: KeyboardEvent) => { if (e.key === 'Escape') setDruck(null); };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [druck]);

  const [nbSpick, setNbSpick] = useState<boolean>(false);
  const [nbTippen, setNbTippen] = useState<string>('');
  const [nbMarke, setNbMarke] = useState<{ alt: string; nr: number; von: number; bis: number } | null>(null);
  const nbMarkeRef = useLatest(nbMarke);
  const nbKlassRef = useRef<NbKlass[]>([]);          // Vorschlagszeile des gezeigten Stands (klassifikation-erkennen-n1)
  // kaiscribe-birads-auswahl-n1: Auswahlzeilen des gezeigten Stands, Knopf ein/aus (am Server gemerkt), aufgeklappte „mehr“
  const nbBiradsRef = useRef<NbBirads | undefined>(undefined);
  const [brAn, setBrAn] = useState<boolean>(true);
  const [brMehr, setBrMehr] = useState<string[]>([]);
  const nbCursorRef = useRef<NbCursor | null>(null);   // zusatzdiktat-n1: Cursor beim Start des Nachdiktats (Text + Stelle)
  const nbKlickRef = useRef<{ pos: number; zeit: number; text: string } | null>(null);
  const nbEvRef = useRef<NbEreignis[]>([]);          // eingearbeitete Ereignisse dieses Falls
  const nbBasisRef = useRef<string>('');             // von Hand geänderter Stand ('' = Gerüst des Falls)
  const nbLetzterRef = useRef<string | null>(null);  // zuletzt von KaiScribe gesetzter Text (≠ Feld → von Hand geändert)
  const nbOffenRef = useRef<number>(0);
  const nbGanzRef = useRef<NbGanz<NbEreignis> | null>(null);      // laufender KI-Lauf „ganzes Diktat“ (blockiert das Diktat nie)
  const nbGanzStandRef = useRef<NbStand | null>(null);             // fertig, während gerade weitergesprochen wird → danach zeigen
  const [nbGanzLaeuft, setNbGanzLaeuft] = useState<boolean>(false);
  const [nbGanzVersuche, setNbGanzVersuche] = useState<number>(0);   // KI antwortet nicht: wievielter Versuch
  // kaiscribe-gross-schnell-n1: KI nicht erreichbar → der Zwischenstand gilt nie als fertig; erst die zweite EOL gibt ihn ab
  const [nbUngeordnet, setNbUngeordnet] = useState<boolean>(false);
  const nbUngeordnetRef = useRef<boolean>(false);      // true = nächste EOL warnt zuerst
  const nbUngeordnetSetzen = (u: boolean) => { nbUngeordnetRef.current = u; setNbUngeordnet(u); };
  const nbKetteRef = useRef<Promise<void>>(Promise.resolve());
  const nbEolRef = useRef<EolVormerkung>(new EolVormerkung());
  const nbAufnahmeRef = useRef<boolean>(false);
  const nbBisRef = useRef<number>(0);                // Audio bis hier eingearbeitet (Samples)
  const nbChunkVonRef = useRef<number>(0);           // Live-Chunks ab hier = laufender Abschnitt (Vorschau)
  const nbVorschauRef = useRef<string>('');
  const nbZielServerRef = useRef<NbZiel | null>(null);
  const nbFertigRef = useRef<boolean>(false);
  const nbAuswahlRef = useRef<{ von: number; bis: number; zeit: number } | null>(null);
  // kaiscribe-geruest-n2: Live-Check rechts während der Aufnahme im Gerüst-Modus (nur Normal-Gerüst, entprellt LIVE_MS)
  useEffect(() => {
    if (!UEBUNG_BASIS || (status !== 'recording' && status !== 'paused') || !geruestLaufRef.current
      || !ueFallRef.current?.geruest_normal || liveLetzterRef.current === null) return;
    const d = ueDienstRef.current, f = ueFallRef.current, tag = ueTagRef.current, diktat = transcript;
    const t = window.setTimeout(() => {
      const jetzt = structuredReportRef.current;
      if (jetzt !== liveLetzterRef.current) { liveLetzterRef.current = null; setLiveMarken(null); return; }  // von Hand geändert
      if (!d || !f) return;
      void d.live(tag, f.id, diktat).then(lv => {
        if (structuredReportRef.current !== jetzt || liveLetzterRef.current !== jetzt) return;
        if (statusRef.current !== 'recording' && statusRef.current !== 'paused') return;
        liveLetzterRef.current = lv.text;
        setStructuredReport(lv.text);
        setLiveMarken(lv);
      }).catch(() => undefined);
    }, LIVE_MS);
    return () => window.clearTimeout(t);
  }, [transcript, status]);   // eslint-disable-line react-hooks/exhaustive-deps
  // kaiscribe-uebung-cas-leistungen-n1 (Georg 11.12.2026 „das muss so funktionieren wie in echt“): in der Übung rechnet
  // der Übungsdienst den Befund mit der EXE-Kette der gewählten Fassung (CAS-Leistungen des Falls, IB Lab) – das Modell
  // ruft weiter der Browser (uebungKette.ts). Ohne Übung bzw. ohne Fall: Web-Kette wie bisher.
  const ueEXEKette = (nurText = false): boolean =>
    !!UEBUNG_BASIS && !!ueDienstRef.current && !!ueFallRef.current && !!ueTagRef.current && !nurText && !nurTextRef.current;
  const befundKette = (text: string, ctx: PipelineKontext): Promise<string> => {
    const d = ueDienstRef.current, f = ueFallRef.current;
    if (!ueEXEKette() || !d || !f) return befundAusDiktat(text, ctx);
    const g = einbauRef.current === 'geruest' ? geruestLaufRef.current : '';   // kaiscribe-knie-ganzbein-n1
    return befundUeberDienst(d, ueTagRef.current, f.id, text, ctx, undefined, g);
  };
  const [ueSttRest, setUeSttRest] = useState<number>(0);
  const [ueErgebnis, setUeErgebnis] = useState<{ ablage: string; zahlen?: Zahlen; befund: string } | null>(null);
  const [ueLoesung, setUeLoesung] = useState<Loesung | null>(null);
  // kaiscribe-uebung-n2 (Peter 30.11.): Korrigieren im Browser statt in Word – abgegebener Befund im CAS-Layout, editierbar
  const [ueKorr, setUeKorr] = useState<{ abgegeben: string; gespeichert: string | null; fassungen: number; zeit: string | null;
    abschnitte: BefundTeil[]; meldung: string } | null>(null);
  const [ueVariante, setUeVariante] = useState<string>('anonym');
  const [ueZeitUm, setUeZeitUm] = useState<number>(0);   // Übungs-Kontingent während der Aufnahme erreicht → stoppen
  const uebungAnmelden = async (wechsel?: string) => {
    const d = ueDienstRef.current;
    if (!d) return;
    setUeFehler('');
    try {
      // kaiscribe-uebung-versionen-n1: nach dem Versionswechsel meldet der Einmal-Code der vorigen Seite an (kein Kennwort)
      const j = wechsel ? await d.wechselAnmelden(wechsel) : await d.anmelden(ueKuerzel, ueKennwort);
      localStorage.setItem('uebung_kuerzel', j.kuerzel);
      setUeKennwort('');
      setUeAngemeldet(j.kuerzel);
      void d.nbZiel().then(z => { setNbZielGemerkt(z.ziel); setNbZiel(z.ziel); }).catch(() => undefined);   // grundgeruest-bau-a
      setUeVariante(j.variante);
      setUeSttRest(j.stt_rest_s);
      const t = await d.tage();
      setUeTage(t.tage);
      // kaiscribe-startansicht-n1: letzter Tag mit Fällen dieses Arztes; nach dem Versionswechsel der von Hand gewählte Tag
      const tag = nbAktiv(j.kuerzel, window.location.href)
        ? startTag(t.tage, t.info, j.kuerzel, wechsel ? sessionStorage.getItem(UEBUNG_TAG_SPEICHER) : null) : t.tage[0];
      if (tag) await uebungTagWaehlen(tag);
    } catch (err) {
      setUeFehler(fehlermeldung(err));
    }
  };
  const uebungTagWaehlen = async (tag: string) => {
    const d = ueDienstRef.current;
    if (!d) return;
    if (nbArztRef.current) {   // kaiscribe-startansicht-n1: kein Fall mehr offen → leeres Feld; laufendes Diktat geht vor
      if (statusRef.current !== 'ready' || nbOffenRef.current > 0 || nbEolRef.current.vorgemerkt) {
        setStatusText('Erst die laufende Aufnahme/Verarbeitung beenden'); return;
      }
      handleReset(); nbFallStart('', ''); d.bestandSetzen('');
      setLiveMarken(null); liveLetzterRef.current = null; setUeKorr(null);
    }
    setUeTag(tag); setUeFall(null); setUeErgebnis(null); setUeLoesung(null);
    try { setUeFaelle((await d.faelle(tag)).faelle); } catch (err) { setUeFehler(fehlermeldung(err)); setUeFaelle([]); }
  };
  // kaiscribe-uebung-versionen-n1 – Versionswechsel (☰ → Version): ?wechsel=<Einmal-Code> einlösen und aus der Adresse nehmen
  const uebungAnmeldenRef = useLatest(uebungAnmelden);
  useEffect(() => {
    if (!UEBUNG_BASIS) return;
    const u = new URL(window.location.href);
    const code = uebungWechselCode(u.href);
    if (!code) return;
    u.searchParams.delete('wechsel');
    window.history.replaceState(null, '', u.pathname + u.search.replace(/=(?=&|$)/g, '') + u.hash);
    void Promise.resolve().then(() => uebungAnmeldenRef.current(code));
  }, [uebungAnmeldenRef]);
  const uebungFallWaehlen = async (id: string) => {
    const d = ueDienstRef.current;
    if (!d || statusRef.current !== 'ready') { setStatusText('Erst die laufende Aufnahme/Verarbeitung beenden'); return; }
    handleReset();
    d.bestandSetzen(''); ueWortgleichRef.current = false; nbNdRef.current = null;
    setUeErgebnis(null); setUeLoesung(null); setUeKorr(null);
    try {
      const fall = (await d.fall(ueTag, id)).fall;
      setUeFall(fall);
      // kaiscribe-nachdiktat-vidierliste-n1: Beispielfall kommt aus der Vidierliste → der geschriebene Befund steht gleich da
      if (ueFaelle.find(x => x.id === id)?.vidierliste && ndAn(ueAngemeldet) && nbAktiv(ueAngemeldet, window.location.href)) { await ndOeffnen(ueTag, id); return; }
      // kaiscribe-uebung-ordi-setting-n1 (Georg 08.12.: „Das Setting muss gleich sein wie in der Arbeit“): das Gerüst, das
      // der Arzt am Diktier-PC beim Öffnen sieht, steht schon im Befundfeld (Reset = dieses Gerüst); das Diktat ergänzt es
      const g = geruestText(fall);
      if (g) kompaktVorschlagSetzen(g, true);
      setLiveMarken(null); liveLetzterRef.current = null;
      if (g && fall.geruest_normal) {   // kaiscribe-geruest-n2: grau = eingesetzter Normaltext (wie die EXE)
        void d.live(ueTag, id, '').then(lv => {
          if (structuredReportRef.current.trim() === lv.text.trim()) { liveLetzterRef.current = structuredReportRef.current; setLiveMarken(lv); }
        }).catch(() => undefined);
      }
      setReportView('formatiert');   // kaiscribe-knie-ganzbein-n1: Gerüst wie in der EXE mit fetten Titeln
      // grundgeruest-bau-a; n2-übung 17.12.2026: auch mit LEEREM Normal-Gerüst (Nervensono öffnet leer) wie die EXE (_nb_geruest)
      if (fall.geruest_normal && nbAktiv(ueAngemeldet, window.location.href)) nbFallStart(ueTag, id);
      setStatusText(g ? 'Fall geladen – Gerüst wie in der Ordi steht im Befund · Diktat (F10) ergänzt es'
        : 'Fall geladen – Diktat (F10) oder Text tippen + „Befund aus Text“');
      // schon abgegeben (z. B. in der Ordi, jetzt am Handy/Heim-PC): Korrigieren/Lösung gleich wieder anbieten
      if (ueFaelle.find(x => x.id === id)?.abgegeben) {
        const k = await d.korrekturHolen(ueTag, id).catch(() => null);
        if (k) setUeErgebnis({ ablage: k.ablage, befund: k.korrigiert ?? k.abgegeben });
      }
    } catch (err) { setUeFehler(fehlermeldung(err)); }
  };
  const uebungAbgeben = async () => {
    const d = ueDienstRef.current, f = ueFallRef.current;
    const text = structuredReportRef.current.trim();
    if (!d || !f || !text) { setStatusText('Übung: erst einen Fall wählen und einen Befund erstellen'); return; }
    try {
      const nbJetzt = nbAnRef.current;
      const j = await d.abgabe(ueTag, f.id, text, transcript,
        nbJetzt ? { ziel: nbZielRef.current, notizen: nbStand?.notizen || [], ereignisse: nbEvRef.current,   // bau-c §12
          ...(nbBasisRef.current ? { basis: nbBasisRef.current } : {}),
          ...(nbStand?.ganzes_diktat?.weg ? { antworten: nbAntRef.current } : {}) } : {});
      if (j.nichts) { setStatusText(j.hinweis || 'Nichts geändert'); return; }   // nachdiktat-vidierliste-n1: EOL ohne Änderung schreibt nichts
      const abgelegt = j.befund ?? text;
      // grundgeruest-bau-c §12: ganze Aufnahme (Datei vollständig, auch Sprachbefehle) zur Schreibplatz-Fassung ablegen
      const ton = pufferRef.current.ansicht();
      if (nbJetzt && j.sp_version && ton.length > 1600) {
        void d.spTonHoch(ueTag, f.id, j.sp_version, wavFromInt16(ton)).catch(() => setStatusText('⚠ Ton für den Schreibraum nicht abgelegt'));
      }
      setUeErgebnis({ ablage: j.ablage, zahlen: j.zahlen, befund: abgelegt });
      setUeFaelle(l => l.map(x => x.id === f.id ? { ...x, abgegeben: true, korrigiert: false } : x));
      setBefundWartet(false);
      setStatusText(j.hinweis || (d.bestand ? `Übung: bisherige Fassung ersetzt (${j.ablage}) – alte bleibt gesichert` : `Übung abgelegt (${j.ablage}) – nichts gesendet`));
      // gleich danach: Korrigieren-Ansicht (Peter 30.11.: alles am Handy/Heim-PC, Word nur noch optional)
      setUeKorr({ abgegeben: abgelegt, gespeichert: null, fassungen: 0, zeit: null, abschnitte: abschnitte(abgelegt), meldung: '' });
    } catch (err) {
      setStatusText('Übung: Abgabe fehlgeschlagen – ' + fehlermeldung(err));
    }
  };
  // ── kaiscribe-grundgeruest-bau-a: Nur-Befund-Ablauf ──
  const nbOffenSetzen = (n: number) => { nbOffenRef.current = Math.max(0, n); setNbOffen(nbOffenRef.current); };
  /** Stand des Dienstes übernehmen: Feld, Marken, Hinweise; Ziel-Befehl → als neue Einstellung merken; „Fertig“ → EOL. */
  const nbAnwenden = (st: NbStand, vorschau = false) => {
    const vorher = structuredReportRef.current;
    if (!vorschau) nbVorRef.current = null; else nbVorRef.current ??= { st: nbNdRef.current, text: vorher };
    if (!vorschau && vorher !== st.text) rueckRef.current = vorher;
    structuredReportRef.current = st.text;
    nbLetzterRef.current = st.text; nbKlassRef.current = st.klass_vorschlag || []; nbBiradsRef.current = st.birads;
    ueWortgleichRef.current = !!st.nachdiktat?.aktiv && !st.nachdiktat.neu;
    nbNdRef.current = st; nbRueckTextRef.current = null;
    if (!vorschau) nbUngeordnetSetzen(['ohne_ki', 'alt'].includes(st.ganzes_diktat?.weg || ''));
    setStructuredReport(st.text);
    setNbStand(vorschau ? { ...st, meldungen: nbStand?.meldungen || [] } : st);
    setReportView('formatiert');
    if (vorschau) return;
    const d = ueDienstRef.current;
    if (st.ziel && st.ziel !== nbZielServerRef.current) {          // „zur Korrektur“ / „direkt vidieren“ diktiert
      nbZielServerRef.current = st.ziel;
      if (st.ziel !== nbZielRef.current) {
        setNbZiel(st.ziel); setNbZielGemerkt(st.ziel);
        void d?.nbZielSetzen(st.ziel).catch(() => undefined);   // IMMER die letzte Einstellung merken (Georg 12.12.)
      }
    }
    if (st.fertig && !nbFertigRef.current) { nbFertigRef.current = true; nbEolRef.current.vorgemerkt = true; setNbEolVor(true); }
    const m = st.meldungen[st.meldungen.length - 1];
    if (m) setStatusText(m);
  };
  /** Ein Ereignis einarbeiten (Reihenfolge bleibt, auch wenn die Spracherkennung der Abschnitte parallel läuft). */
  const nbRechnen = async (ev0: NbEreignis) => {
    const d = ueDienstRef.current, f = ueFallRef.current;
    if (!d || !f) return;
    let c = ev0.art === 'diktat' ? nbCursorRef.current : null;
    if (c && nbGanzRef.current) {                          // der Befund wird gerade noch geordnet: erst das, dann die Stelle suchen
      for (let i = 0; i < 300 && nbGanzRef.current; i++) await new Promise(ok => window.setTimeout(ok, 200));
      if (f !== ueFallRef.current) return;
      if (nbGanzStandRef.current) nbGanzZeigen();
      c = nbLetzterRef.current === null ? null : cursorAus(structuredReportRef.current, c, nbLetzterRef.current);
    }
    if (c && ndBestand(nbNdRef.current) && c.text === c.letzter) {   // Vidierliste (nachdiktat-cursor-n1): Kette bleibt → Rückgängig je Schritt
      ev0 = { ...ev0, art: 'cursor', pos: c.pos, gesehen: c.text } as NbEreignis;
    } else if (c) {                                        // Grundlage = genau der Text, in dem der Cursor stand
      nbBasisRef.current = c.text;
      nbEvRef.current = [...ndNachHand(nbNdRef.current), ...handsaetze(nbNdRef.current, [c.letzter, nbRueckTextRef.current], c.text, nbEvRef.current), ...klassMitnehmen(nbKlassRef.current), ...biradsMitnehmen(nbBiradsRef.current)];
      ev0 = { ...ev0, art: 'cursor', pos: c.pos, gesehen: c.text } as NbEreignis;
    } else if (nbLetzterRef.current !== null && structuredReportRef.current !== nbLetzterRef.current) {
      nbBasisRef.current = structuredReportRef.current;   // von Hand geändert: das ist ab jetzt die Grundlage
      nbEvRef.current = [...ndNachHand(nbNdRef.current), ...handsaetze(nbNdRef.current, [nbLetzterRef.current, nbRueckTextRef.current], nbBasisRef.current, nbEvRef.current), ...klassMitnehmen(nbKlassRef.current), ...biradsMitnehmen(nbBiradsRef.current)];
    }
    const ev = klassErgaenzen(nbEvRef.current, ev0);
    const evs = [...nbEvRef.current, ev];
    const basis = nbBasisRef.current, ant = nbAntRef.current;
    ganzNochmal(ant);
    if (ev.art !== 'cursor' && /punkt/i.test(ev.text) && structuredReportRef.current) ev.gesehen = structuredReportRef.current.slice(0, 8000);   // „Streiche Punkt 3“
    const st = await d.nurBefund(ueTagRef.current, f.id, evs, basis, ant);
    if (f !== ueFallRef.current) return;
    nbEvRef.current = evs;
    if (ev0.art === 'cursor') nbCursorRef.current = typeof st.cursor?.pos === 'number' ? { text: st.text, pos: st.cursor.pos, letzter: st.text } : null;
    if (ev.art === 'ersetzen') setNbMarke(null);
    nbGanzStandRef.current = null;
    if (nbGanzRef.current && !nbGanzRef.current.passt(st, evs)) nbGanzAus();
    nbAnwenden(st);
    if (ev0.art === 'cursor' && ndBestand(st) && nbCursorRef.current) nbCursorZeigen(nbCursorRef.current.pos, st.text);
    if (st.prompts?.some(p => p.ganz)) { if (!nbGanzRef.current) nbGanzStart(st, evs, basis); return; }
    // kaiscribe-diagnose-beschreibung-n1: diktierte Diagnose → Beschreibung (KI wie der klassische Weg, Dienst prüft)
    if (st.prompts && st.prompts.length) {
      setStatusText('Beschreibung zur Diagnose wird ergänzt …');
      const ki = kiAnbieterAusSpeicher();
      const st2 = await nbBeschreiben(st, ant, a => d.nurBefund(ueTagRef.current, f.id, evs, basis, a),
        (p, sys) => versucheAnthropic('gen', p, sys, ki ? { ...ki, anbieter: 'anthropic' } : ki));
      if (f !== ueFallRef.current || structuredReportRef.current !== nbLetzterRef.current || nbEvRef.current !== evs) return;
      nbAnwenden(st2);
      if (st2.beschrieben && st2.beschrieben.length) setStatusText('Beschreibung aus der Diagnose ergänzt – bitte prüfen');
    }
  };
  // ── kaiscribe-ganzes-diktat-n1: die KI liest das ganze Diktat, sobald ein Abschnitt fertig ist (Diktatpause) – weiter diktieren
  //    geht sofort; EOL/Vorschau warten auf das Ergebnis (ohne Frist: der regelbasierte Stand
  //    ist nur Zwischenstand, kaiscribe-gross-schnell-n1)
  const nbGanzAus = () => { nbGanzRef.current?.abbrechen(); nbGanzRef.current = null; setNbGanzLaeuft(false); setNbGanzVersuche(0); };
  /** offene Schritte inkl. KI-Lauf (für EOL, Vorschau, „✓ fertig“) */
  const nbAlle = () => nbOffenRef.current + (nbGanzRef.current ? 1 : 0);
  const nbGanzStart = (st0: NbStand, evs: NbEreignis[], basis: string) => {
    const d = ueDienstRef.current, f = ueFallRef.current, tag = ueTagRef.current, ant = nbAntRef.current;
    if (!d || !f) return;
    const g = new NbGanz<NbEreignis>(evs);
    nbGanzRef.current = g; setNbGanzLaeuft(true); setNbGanzVersuche(0);
    setStatusText('⟳ Befund wird noch geordnet …');
    const ki = kiAnbieterAusSpeicher();
    void g.lauf(st0, ant, (e, a) => d.nurBefund(tag, f.id, e, basis, a),
      (p, sys, signal) => versucheAnthropic('gen', p.prompt, sys,
        ki ? { ...ki, anbieter: 'anthropic', fristMs: 60000, ...(p.modell ? { modell: p.modell } : {}), ...(p.effort ? { effort: p.effort } : {}) } : ki, undefined, signal),
      { zweitMs: (st0.prompts?.length || 0) > 1 ? 10000 : 15000, endgueltig,
        melden: () => { if (nbGanzRef.current === g) setNbGanzVersuche(g.fehler); } })
      .then(st => {
        if (!st || nbGanzRef.current !== g || f !== ueFallRef.current) return;
        if (structuredReportRef.current !== nbLetzterRef.current) {   // inzwischen von Hand geändert: nichts überschreiben
          setStatusText('Von Hand geändert – bleibt so. „⟲ Neu ordnen“ ordnet den Befund mit deiner Änderung');
          return;
        }
        if (nbEvRef.current !== g.evs) return;
        nbGanzStandRef.current = st;
        if (!nbVorschauRef.current) nbGanzZeigen();      // während des Sprechens steht die Live-Vorschau → nach dem Abschnitt
      })
      .catch((err: unknown) => { if (nbGanzRef.current === g) { nbUngeordnetSetzen(true); setStatusText('⚠ Befund noch nicht geordnet: ' + fehlermeldung(err)); } })
      .finally(() => {
        if (nbGanzRef.current !== g) return;
        nbGanzRef.current = null; setNbGanzLaeuft(false); setNbGanzVersuche(0);
        nbNachSchritt();
      });
  };
  const nbGanzZeigen = () => {
    const st = nbGanzStandRef.current;
    nbGanzStandRef.current = null;
    if (!st || structuredReportRef.current !== nbLetzterRef.current) return;
    nbAnwenden(st);
    const n = st.ganzes_diktat?.pruefen?.length || 0;
    setStatusText(st.ganzes_diktat?.weg === 'ohne_ki' ? '⚠ KI nicht erreichbar – Befund noch NICHT geordnet: „⟲ Neu ordnen“ versucht es noch einmal'
      : st.ganzes_diktat?.weg === 'alt' ? '⚠ Befund ließ sich nicht sicher ordnen – bitte prüfen oder „⟲ Neu ordnen“'
      : n ? `Befund geordnet – ${n} Punkt(e) zum Prüfen im Schreibraum: ${st.ganzes_diktat?.pruefen?.[0] || ''}` : '✓ Befund geordnet');
  };
  /** nach jedem Schritt: fertiges KI-Ergebnis zeigen, vorgemerkte EOL/Vorschau ausführen */
  const nbNachSchritt = () => {
    if (!nbOffenRef.current && nbGanzStandRef.current && !nbVorschauRef.current) nbGanzZeigen();
    nbFertigPruefen();
    if (druckWunschRef.current && !nbAlle()) { druckWunschRef.current = false; setTimeout(() => druckOeffnenRef.current(), 0); }
  };
  // ── kaiscribe-notiz-hermes-n1 (Georg 01.01.2027): „Notiz an Hermes: …“ nie im Befund, abgelegt auch ohne EOL ──
  /** Abschnitt vor dem Einarbeiten teilen → Befundteil (leer = reine Notiz: kein Ereignis, Markierung/Cursor bleiben). */
  const hermesHeraus = async (text: string): Promise<string> => {
    const d = ueDienstRef.current, fall = ueFallRef.current, tag = ueTagRef.current;
    if (!hermesAn(ueAngemeldet)) return text;
    setNbHermesHinweise([]);
    if (!d || !fall || !hermesVerdacht(text)) return text;
    const fragen = () => d.notizTrennen(tag, fall.id, text);
    try {
      const e = await fragen().catch(() => new Promise(ok => window.setTimeout(ok, 800)).then(fragen));
      if (!e.an) return text;
      if (ueFallRef.current === fall) setNbHermesHinweise([...e.hinweise, ...(e.leer ? ['Notiz an Hermes war leer – nichts gespeichert'] : [])]);
      nbHermesNeuRef.current.push(...e.notizen.map(n => ({ n, tag, fall })));
      if (!e.rest.trim()) nbHermesReinRef.current = true;
      return e.rest;
    } catch {                          // Dienst weg: der Abschnitt bleibt im Befund UND liegt als Notiz im Browser zum Nachreichen
      nbHermesNeuRef.current.push({ n: notfall(text), tag, fall });
      return text;
    }
  };
  const hermesNachreichen = () => {
    const d = ueDienstRef.current;
    if (d && hermesAn(ueAngemeldet)) void nachreichen(window.localStorage, ueAngemeldet, e => d.notizAblegen(e)).catch(() => undefined);
  };
  const hermesAblegen = () => {
    const neu = nbHermesNeuRef.current;
    if (!neu.length) return;
    nbHermesNeuRef.current = [];
    let gut = true;
    for (const { n, tag, fall } of neu) {
      const e: HermesEintrag = { ...n, tag, fall: fall.id, kuerzel: ueAngemeldet, befund: fall === ueFallRef.current ? structuredReportRef.current : '' };
      if (!puffern(window.localStorage, e)) { gut = false; void ueDienstRef.current?.notizAblegen(e).catch(() => undefined); }
    }
    setNbHermes(l => [...l, ...neu.filter(x => x.fall === ueFallRef.current).map(x => x.n)]);
    setStatusText(gut ? 'Notiz an Hermes gespeichert – steht nicht im Befund' : 'Notiz an Hermes wird gesendet …');
    hermesNachreichen();
  };
  /** Die Live-Vorschau steht noch da, der Abschnitt war aber nur eine Notiz: letzter echter Stand zurück. */
  const hermesVorschauWeg = () => {
    const v = nbVorRef.current;
    nbVorRef.current = null;
    if (!v || structuredReportRef.current !== nbLetzterRef.current) return;
    const rueck = rueckRef.current;
    if (v.st && v.st.text === v.text) nbAnwenden({ ...v.st, meldungen: [] });
    else { structuredReportRef.current = v.text; nbLetzterRef.current = v.text; setStructuredReport(v.text); }
    rueckRef.current = rueck;
  };
  const hermesDoch = (n: HermesNotiz) => {
    const fall = ueFallRef.current;
    if (!fall) return;
    setNbHermes(l => l.filter(x => x.id !== n.id));
    nbCursorRef.current = null;
    setTranscript(x => (x ? x + ' ' : '') + n.text);
    nbSchritt(Promise.resolve({ art: 'diktat', text: n.text }));
    puffern(window.localStorage, { ...n, tag: ueTagRef.current, fall: fall.id, kuerzel: ueAngemeldet, befund: structuredReportRef.current, zurueckgeholt: true });
    hermesNachreichen();
  };
  const nbNachdiktatRef = useRef<string>('');
  const nbSchritt = (quelle: Promise<NbEreignis | null>) => {
    nbOffenSetzen(nbOffenRef.current + 1);
    const fall = ueFallRef.current;
    // grundgeruest-bau-c §12: Arzt diktiert nach EOL nach → Schreibraum sperrt den Befund bis zur neuen Fassung
    if (fall && nbNachdiktatRef.current !== ueTagRef.current + '/' + fall.id && ueFaelle.find(x => x.id === fall.id)?.abgegeben) {
      nbNachdiktatRef.current = ueTagRef.current + '/' + fall.id;
      void ueDienstRef.current?.spAktion(ueTagRef.current, fall.id, 'nachdiktat').catch(() => undefined);
    }
    nbKetteRef.current = nbKetteRef.current.then(async () => {
      const ev = await quelle.catch(() => null);
      if (ev && fall === ueFallRef.current) await nbRechnen(ev);
      if (!ev && nbHermesReinRef.current) { nbHermesReinRef.current = false; if (fall === ueFallRef.current) hermesVorschauWeg(); }
    }).catch((err: unknown) => { setStatusText('⚠ Einarbeitung fehlgeschlagen: ' + fehlermeldung(err)); })
      .finally(() => {
        hermesAblegen();
        nbOffenSetzen(nbOffenRef.current - 1); nbNachSchritt();
      });
  };
  /** §3: vorgemerkte EOL ausführen, sobald alles eingearbeitet ist (rote Zeilen blockieren nicht). */
  // zu = Aufnahme ist gerade geschlossen worden (statusRef zieht erst beim nächsten Zeichnen nach) – kaiscribe-nb-aufnahme-fehlt-n1:
  // SpeechMike Stop (= Pause) → EOL hing sonst für immer (kein offener Abschnitt mehr, der später noch einmal prüft)
  const nbFertigPruefen = (zu = false) => {
    const auf = !zu && (statusRef.current === 'recording' || statusRef.current === 'paused');
    if (!auf && nbEolRef.current.eingearbeitet(nbAlle())) {
      setNbEolVor(false);
      if (nbUngeordnetRef.current) nbUngeordnetMelden(); else void nbAbgeben();
    }
    else if (!nbAlle() && !auf) setStatusText(s0 => (s0.startsWith('⟳') ? '✓ fertig' : s0));
  };
  /** EOL bei nicht geordnetem Befund: nicht still abgeben – erst die nächste EOL gibt ihn auf Wunsch trotzdem ab. */
  const nbUngeordnetMelden = () => {
    nbUngeordnetRef.current = false;
    setStatusText('⚠ Befund ist noch nicht geordnet – „⟲ Neu ordnen“, oder EOL noch einmal = trotzdem abgeben');
  };
  const nbAbgeben = async () => {
    if (!structuredReportRef.current.trim()) { setStatusText('Noch kein Befund'); return; }
    await uebungAbgeben();
  };
  const nbEol = () => {
    if (!ueFallRef.current) return;
    if (statusRef.current === 'recording' || statusRef.current === 'paused') {
      nbEolRef.current.vorgemerkt = true; setNbEolVor(true);
      setStatusText('EOL vorgemerkt – wird ausgeführt, sobald alles eingearbeitet ist');
      void stopRecording(true);
      return;
    }
    // EOL schon vorgemerkt und nur die KI antwortet nicht: zweite EOL = trotzdem abgeben (Prüfzeile im Schreibraum)
    if (nbEolRef.current.vorgemerkt && !nbOffenRef.current && nbGanzRef.current?.fehler) {
      nbGanzAus(); nbEolRef.current.vorgemerkt = false; setNbEolVor(false);
      void nbAbgeben();
      return;
    }
    if (!nbAlle() && nbUngeordnetRef.current) { nbUngeordnetMelden(); return; }
    if (nbEolRef.current.eol(nbAlle()) === 'vorgemerkt') {
      setNbEolVor(true); setStatusText('EOL vorgemerkt – wird ausgeführt, sobald alles eingearbeitet ist');
      return;
    }
    void nbAbgeben();
  };
  /** Markierung beim Record festhalten (§5): letzte Auswahl im Befund (≤ 60 s) – Klick/Pause danach ändern sie nicht. */
  const nbMarkeFesthalten = () => {
    const a = nbAuswahlRef.current;
    nbAuswahlRef.current = null;
    const m = a && jetztMs() - a.zeit < 60000 ? markeAus(structuredReportRef.current, a.von, a.bis) : null;
    setNbMarke(m);
    return m;
  };
  /** zusatzdiktat-n1: Cursor als Ziel des Nachdiktats – nur wenn die Fassung es kann und schon etwas diktiert/geändert ist.
   *  Befund aus der Vidierliste (nachdiktat-cursor-n1): sofort und ohne Frist, solange der Cursor an seiner Stelle steht. */
  const nbCursorFesthalten = (pos: number | null, marke = false) => {
    const text = structuredReportRef.current, st = nbNdRef.current, k = nbKlickRef.current;
    nbKlickRef.current = null;
    if (pos === null && !marke && ndBestand(st)) pos = k?.text === text ? k.pos : nbCursorRef.current?.text === text ? nbCursorRef.current.pos : null;
    nbCursorRef.current = pos !== null && text.trim()
      && cursorErlaubt(st, { ereignisse: nbEvRef.current.length, basis: !!nbBasisRef.current, hand: text !== nbLetzterRef.current })
      ? { text, pos, letzter: nbLetzterRef.current ?? text } : null;
  };
  /** Cursor sichtbar hinter das eben Eingefügte; am Handy und beim Tippen nur gemerkt (keine aufspringende Tastatur, Fokus bleibt). */
  const nbCursorZeigen = (pos: number, text: string) => {
    nbKlickRef.current = { pos, zeit: jetztMs(), text };
    if (document.activeElement?.classList.contains('nb-tippen') || window.matchMedia?.('(pointer: coarse)').matches) return;
    setReportView('text');
    setCursorSetzen([pos, pos]);
  };
  const nbAuswahl = (e: React.SyntheticEvent<HTMLTextAreaElement>) => {
    const t = e.currentTarget;
    nbKlickRef.current = t.selectionEnd === t.selectionStart && document.activeElement === t ? { pos: t.selectionStart, zeit: jetztMs(), text: t.value } : null;
    nbAuswahlRef.current = t.selectionEnd > t.selectionStart ? { von: t.selectionStart, bis: t.selectionEnd, zeit: jetztMs() } : null;
  };
  const nbEreignisAus = (text: string, marke: { alt: string; nr: number } | null, ton?: NbTon): NbEreignis =>
    ({ ...(marke ? { art: 'ersetzen' as const, alt: marke.alt, nr: marke.nr, text } : { art: 'diktat' as const, text }), ...(ton || {}) });
  /** Befund-Vorschau (Druckansicht, Georg 17.12.2026): fertiger Befund mit Briefkopf, Unterschrift, QR – NUR Ansicht
   *  (≡ EXE: druckansicht.text_aus_befund + seiten). Speichert/sendet nichts, ändert das Befundfeld nicht. */
  const druckOeffnen = () => {
    if (!vorschauAn(ueAngemeldet)) { setStatusText('Vorschau ist für dieses Kürzel ausgeschaltet'); return; }
    if (nbAlle()) { druckWunschRef.current = true; setStatusText('Vorschau kommt, sobald alles eingearbeitet ist'); return; }
    const text = sttWoerterBefund(ergebnisLueckenlos(structuredReportRef.current, null)).trim();
    setNbMenue(false);
    setDruck(druckSeiten(text, { name: ueFallRef.current?.id || '', datum: ueTagRef.current, kuerzel: ueAngemeldet, arzt: ueAngemeldet }));
  };
  const druckOeffnenRef = useLatest(druckOeffnen);
  /** Sprachbefehl „Vorschau“ (eigener Satz) aus dem Diktat nehmen → Rest (leer = nur der Befehl). */
  const druckAusDiktat = (t: string): string => {
    if (!vorschauAn(ueAngemeldet)) return t;
    const [rest, gef] = vorschauHeraus(t);
    if (gef) druckWunschRef.current = true;
    return rest.trim();
  };
  /** Getippter Satz (Übung ohne Mikrofon, Handy): genau wie ein diktierter Abschnitt. */
  const nbTippCursor = (marke: boolean) => {
    const k = nbKlickRef.current;
    nbCursorFesthalten(!marke && k && jetztMs() - k.zeit < 60000 && (!ndBestand(nbNdRef.current) || k.text === structuredReportRef.current) ? k.pos : null, marke);
  };
  const nbTippenSenden = () => {
    const t0 = nbTippen.trim();
    if (!t0 || !ueFallRef.current) return;
    if (hermesAn(ueAngemeldet) && hermesVerdacht(t0)) {        // notiz-hermes-n1: erst teilen, der Befundteil geht wie getippt weiter
      const m0 = nbMarkeRef.current || nbMarkeFesthalten();
      const k0 = nbKlickRef.current, c0 = nbCursorRef.current;
      nbTippCursor(!!m0);
      setNbTippen('');
      nbSchritt(hermesHeraus(t0).then(r => {
        const rest = druckAusDiktat(r).trim();
        if (!rest) { nbKlickRef.current ??= k0; nbCursorRef.current ??= c0; return null; }   // reine Notiz: Cursor bleibt, wie er war
        setTranscript(x => (x ? x + ' ' : '') + rest);
        return nbEreignisAus(rest, m0);
      }));
      return;
    }
    const t = druckAusDiktat(t0);
    if (!t) { setNbTippen(''); druckWunschRef.current = false; druckOeffnen(); return; }
    const m = nbMarkeRef.current || nbMarkeFesthalten();
    nbTippCursor(!!m);
    setNbTippen('');
    setTranscript(x => (x ? x + ' ' : '') + t);
    nbSchritt(Promise.resolve(nbEreignisAus(t, m)));
  };
  /** Leisten-Klick = derselbe Sprachbefehl (ein Weg für Klick und Sprache). */
  const nbLeiste = (ereignis: string) => {
    if (ohneFallGemeldet()) return;
    if (ereignis === 'fertig') { nbEol(); return; }
    const ed = reportEditorRef.current;
    const pos = ed ? ed.selectionStart : 0;
    const text = leistenText(ereignis, { saetze: nbStand?.saetze || 0, titelAmCursor: titelAmCursor(structuredReportRef.current, pos) });
    nbCursorRef.current = null;
    if (!text) { setStatusText(ereignis === 'nicht_durchgefuehrt' ? 'Nicht durchgeführt: erst in den Abschnitt klicken' : 'Nicht anwendbar'); return; }
    nbSchritt(Promise.resolve({ art: 'diktat', text }));
  };
  const nbZielUmschalten = () => {
    const z: NbZiel = nbZielRef.current === 'vidierliste' ? 'schreibraum' : 'vidierliste';
    setNbZiel(z); setNbZielGemerkt(z); nbZielServerRef.current = z;
    void ueDienstRef.current?.nbZielSetzen(z).catch(() => undefined);
    setStatusText(`Dieser Befund ${ZIEL_NAME[z]} (bleibt als Einstellung gemerkt)`);
  };
  /** Abschnitt der Aufnahme einarbeiten (Pause bzw. Stopp): Spracherkennung nur dieses Stücks → Fehlhör-Liste → Ereignis. */
  const nbAbschnitt = (lauf: Lauf, ende: number, fertig: boolean) => {
    const s0 = nbBisRef.current;
    nbBisRef.current = Math.max(s0, ende);
    nbChunkVonRef.current = chunkTranscriptsRef.current.length;
    nbVorschauRef.current = '';
    if (ende - s0 >= 8000) {
      const wav = sliceWav(pufferRef.current.ansicht(), s0, ende);
      const marke = nbMarkeRef.current;
      nbSchritt((async () => {
        // grundgeruest-bau-c §12: Abschnitt-Zeiten in der Aufnahme + Wortzeitstempel (Zeile ↔ Ton im Schreibraum)
        const woerter: SttWort[] = [];
        const roh = (await transcribeAudio(wav, true, { ...sttKontext(lauf), woerter })).trim();
        const t1 = applyMisheard(roh, MISHEARD_COMPILED).trim();
        const t = (await hermesHeraus(t1)).trim();
        if (t1 && !t) return null;            // reine Notiz an Hermes
        if (t !== t1) woerter.length = 0;     // Wortzeiten gehören zum ganzen Abschnitt: ohne die Notiz keine
        if (!t) { setStatusText('⚠ Abschnitt nicht erkannt – bitte noch einmal diktieren'); return null; }
        setTranscript(x => (x ? x + ' ' : '') + t);
        const tb = druckAusDiktat(t);         // „Vorschau“ als eigener Satz → nach dem Einarbeiten öffnen
        if (!tb) return null;
        const v0 = s0 / 16000;
        return nbEreignisAus(tb, marke, { ton: [Math.round(v0 * 1000) / 1000, Math.round(ende / 16) / 1000],
          ...(woerter.length ? { woerter: woerter.map(w => ({ w: w.w, von: Math.round((v0 + w.von) * 1000) / 1000, bis: Math.round((v0 + w.bis) * 1000) / 1000 })) } : {}) });
      })());
    }
    if (fertig) {
      nbAufnahmeRef.current = false;
      setStatus('ready');
      if (!nbOffenRef.current) { if (nbGanzStandRef.current) nbGanzZeigen(); nbFertigPruefen(true); }
    } else setStatusText(nbStatus({ aufnahme: true, pause: true, offen: nbOffenRef.current, eolVorgemerkt: nbEolRef.current.vorgemerkt }));
  };
  /** Neuer Fall: Ereignisse leeren, gemerktes Ziel, Grau-Marken des Gerüsts. */
  const nbFallStart = (tag: string, id: string) => {
    nbGanzAus(); nbGanzStandRef.current = null; nbUngeordnetSetzen(false);
    nbBiradsRef.current = undefined; setBrMehr([]);
    nbNdRef.current = null; nbRueckTextRef.current = null;
    nbKlassRef.current = []; nbEvRef.current = []; nbBasisRef.current = ''; nbAntRef.current = {}; nbLetzterRef.current = structuredReportRef.current;
    nbOffenSetzen(0); nbEolRef.current = new EolVormerkung(); setNbEolVor(false); nbFertigRef.current = false;
    setNbHermes([]); setNbHermesHinweise([]); nbVorRef.current = null; hermesNachreichen();
    setNbMarke(null); nbAuswahlRef.current = null; nbCursorRef.current = null; nbKlickRef.current = null; setNbStand(null); setNbTippen('');
    setNbZiel(nbZielGemerkt); nbZielServerRef.current = nbZielGemerkt;
    const d = ueDienstRef.current;
    if (id) void d?.nurBefund(tag, id, []).then(st => {
      if (ueFallRef.current?.id === id && st.birads) setBrAn(st.birads.an);
      if (ueFallRef.current?.id === id) nbNdRef.current ??= st;      // schon vor dem ersten Diktat von Hand eingefügt
      if (ueFallRef.current?.id === id && structuredReportRef.current === st.text) { setNbStand(st); nbLetzterRef.current = st.text; nbBiradsRef.current = st.birads; }
      // kaiscribe-uebung-mamma-geruest-oeffnen-n1: schon weitergeschrieben/gesprochen → nur der Knopf „BI-RADS ein/aus“, Text bleibt
      else if (ueFallRef.current?.id === id && st.birads) setNbStand(x => x ?? st);
    }).catch(() => undefined);
  };
  /** kaiscribe-nachdiktat-vidierliste-n1 (Georg 29.12.2026): Fall aus der Vidierliste – der geschriebene Befund steht schon da,
   *  diktiert wird nur die Änderung. Rechnet source_code/nachdiktat.py der Fassung (wie die EXE mit der Brücke). */
  const ndOeffnen = async (tag: string, id: string) => {
    const d = ueDienstRef.current;
    if (!d || statusRef.current !== 'ready') { setStatusText('Erst die laufende Aufnahme/Verarbeitung beenden'); return; }
    try {
      const b = await d.bestandHolen(tag, id);
      if (ueFallRef.current?.id !== id) return;
      nbFallStart('', '');
      d.bestandSetzen(b.text);
      setUeErgebnis(null); setUeKorr(null);
      const st = await d.nurBefund(tag, id, []);
      if (ueFallRef.current?.id !== id) return;
      setLiveMarken(null); liveLetzterRef.current = null;
      if (!st.nachdiktat?.aktiv) { d.bestandSetzen(''); nbAnwenden(st); setStatusText('Diese Untersuchung wird wie bisher befundet (Mammographie/Knochendichte)'); return; }
      // kaiscribe-nachdiktat-mamma-dexa-n1: Knochendichte allein hat kein Gerüst – der geschriebene Befund öffnet trotzdem Nur Befund (wie die EXE)
      setUeFall(f => f && f.id === id && !f.geruest_normal ? { ...f, geruest_normal: true } : f);
      nbAnwenden(st);
      setStatusText(st.hinweise[0] || 'Bestehender Befund geladen');
    } catch (err) { d.bestandSetzen(''); setUeFehler(fehlermeldung(err)); setStatusText('Aus der Vidierliste nicht geöffnet – ' + fehlermeldung(err)); }
  };
  const nbZuruecksetzen = () => {   // ⋯ → Reset: Gerüst des Falls, alle Ereignisse weg (Strg+Z = Stand davor)
    if (ohneFallGemeldet() || !ueFallRef.current) return;
    nbGanzAus(); nbGanzStandRef.current = null; nbUngeordnetSetzen(false);
    nbEvRef.current = []; nbBasisRef.current = ''; nbLetzterRef.current = null; nbCursorRef.current = null;
    const d = ueDienstRef.current, f = ueFallRef.current;
    void d?.nurBefund(ueTagRef.current, f.id, []).then(st => { nbAnwenden(st); setStatusText('Gerüst wiederhergestellt'); });
  };
  const nbLeisteRef = useLatest(nbLeiste);
  // §2 Live während des Sprechens: laufender Abschnitt als Vorschau (nicht gemerkt), entprellt wie der Live-Check
  const nbVorschauRechnen = (nochmal = false) => {
    const d = ueDienstRef.current, f = ueFallRef.current;
    if (!d || !f || nbOffenRef.current > 0 || structuredReportRef.current !== nbLetzterRef.current) return;
    const live = chunkTranscriptsRef.current.slice(nbChunkVonRef.current).join(' ').trim();
    if (!live || (live === nbVorschauRef.current && !nochmal)) return;
    nbVorschauRef.current = live;
    const m = nbMarkeRef.current, c = nbGanzRef.current ? null : nbCursorRef.current, t = applyMisheard(live, MISHEARD_COMPILED);
    if (nbCursorRef.current && !c) return;                 // Befund wird noch geordnet: keine Vorschau an einer alten Stelle
    const kette = !!c && ndBestand(nbNdRef.current) && c.text === c.letzter;   // Vidierliste: gleiche Rechnung wie nach dem Abschnitt
    void d.nurBefund(ueTagRef.current, f.id, c && kette ? [...nbEvRef.current, { art: 'cursor', text: t, pos: c.pos, gesehen: c.text }]
      : c ? [...ndNachHand(nbNdRef.current), { art: 'cursor', text: t, pos: c.pos, gesehen: c.text }]
      : [...nbEvRef.current, nbEreignisAus(t, m)], c && !kette ? c.text : nbBasisRef.current, nbAntRef.current, hermesAn(ueAngemeldet) && hermesVerdacht(t))
      .then(st => {
        if (nbOffenRef.current > 0 || statusRef.current !== 'recording' || f !== ueFallRef.current
          || structuredReportRef.current !== nbLetzterRef.current) return;
        nbAnwenden(st, true);
      }).catch(() => undefined);
  };
  useEffect(() => {
    if (!UEBUNG_BASIS || !nbAufnahmeRef.current || status !== 'recording') return;
    const t = window.setTimeout(() => nbVorschauRechnen(), LIVE_MS);
    return () => window.clearTimeout(t);
  }, [transcript, status]);   // eslint-disable-line react-hooks/exhaustive-deps
  // kaiscribe-nachdiktat-grad-n1 (Georg 02.01.2027): Befund aus der Vidierliste von Hand geändert → nur Hinweis, wenn der Grad im
  // Ergebnis und in der Beschreibung nicht mehr zusammenpassen; am Text ändert sich nichts
  const [nbGradHand, setNbGradHand] = useState<{ text: string; hinweise: string[] } | null>(null);
  useEffect(() => {
    const d = ueDienstRef.current, f = ueFallRef.current;
    if (!UEBUNG_BASIS || !d || !f || !ndBestand(nbStand) || !structuredReport.trim() || structuredReport === nbStand?.text) return;
    const t = window.setTimeout(() => {
      void d.nurBefund(ueTagRef.current, f.id, [], structuredReport)
        .then(st => { if (f === ueFallRef.current) setNbGradHand({ text: structuredReport, hinweise: st.hinweise || [] }); }).catch(() => undefined);
    }, LIVE_MS);
    return () => window.clearTimeout(t);
  }, [structuredReport, nbStand]);   // eslint-disable-line react-hooks/exhaustive-deps
  // ── kaiscribe-birads-auswahl-n1 (Georg 28.12.2026): Auswahlzeile bei der Auffälligkeit, Knopf ein/aus ──
  const brUmschalten = () => {   // nur Anzeige + Merken: kein Rechenschritt, Aufnahme/Cursor/Befund bleiben unberührt
    const an = !brAn;
    setBrAn(an);
    void ueDienstRef.current?.biradsSetzen(an).catch(() => undefined);
  };
  const brKlick = (e: React.MouseEvent<HTMLElement>) => {
    const k = (e.target as Element).closest?.('button[data-z]') as HTMLButtonElement | null;
    const z = k && nbStand?.birads?.zeilen[Number(k.dataset.z)];
    if (!k || !z || k.disabled) return;
    if (k.dataset.mehr) { setBrMehr(l => l.includes(z.id) ? l.filter(x => x !== z.id) : [...l, z.id]); return; }
    const ev = biradsKlick(z, k.dataset.m || '', k.dataset.w || '');
    if (!ev) { setStatusText('Diktiertes Merkmal – anderes Merkmal antippen oder neu diktieren'); return; }
    nbSchritt(Promise.resolve(ev));
    if (statusRef.current === 'recording') void nbKetteRef.current.then(() => nbVorschauRechnen(true));   // gerade Gesprochenes bleibt sichtbar
  };
  const brZeilen = nbAn && brAn ? nbStand?.birads?.zeilen || [] : [];
  const brInline = reportView === 'formatiert' && !!structuredReport && nbStand?.text === structuredReport;
  const brHtml = (i: number, titel: boolean) => {
    const z = brZeilen[i];
    return z ? biradsZeile(z, i, { mehr: brMehr.includes(z.id), aus: !ueFall || status === 'processing', titel: titel || brZeilen.some((y, j) => j !== i && y.satz === z.satz && y.nr === z.nr) }) : '';
  };
  const brUnten = brZeilen.map((z, i) => ({ z, i })).filter(({ z }) => !brInline || biradsStelle(structuredReport, z) < 0);
  const uebungLoesung = async () => {
    const d = ueDienstRef.current, f = ueFallRef.current;
    if (!d || !f) return;
    try { setUeLoesung(await d.loesung(ueTag, f.id)); setUeKorr(null); } catch (err) { setStatusText(fehlermeldung(err)); }
  };
  const uebungKorrigieren = async () => {
    const d = ueDienstRef.current, f = ueFallRef.current;
    if (!d || !f) return;
    try {
      const k = await d.korrekturHolen(ueTag, f.id);
      setUeKorr({ abgegeben: k.abgegeben, gespeichert: k.korrigiert, fassungen: k.fassungen, zeit: k.zeit,
        abschnitte: abschnitte(k.korrigiert ?? k.abgegeben), meldung: k.fassungen ? `Fassung ${k.fassungen} geladen` : '' });
    } catch (err) { setStatusText(fehlermeldung(err)); }
  };
  const korrAendern = (i: number, teil: Partial<BefundTeil>) =>
    setUeKorr(k => k && { ...k, meldung: '', abschnitte: k.abschnitte.map((a, j) => j === i ? { ...a, ...teil } : a) });
  const korrSpeichern = async () => {
    const d = ueDienstRef.current, f = ueFallRef.current, k = ueKorr;
    if (!d || !f || !k) return;
    const text = ausAbschnitten(k.abschnitte);
    if (!text.trim()) { setUeKorr({ ...k, meldung: 'Leer – nichts gespeichert' }); return; }
    try {
      const j = await d.korrektur(ueTag, f.id, text);
      setUeKorr({ ...k, gespeichert: text, fassungen: j.fassung, zeit: j.zeit,
        meldung: `Fassung ${j.fassung} gespeichert · ${j.zahlen.fehlt} Wörter entfernt, ${j.zahlen.neu} neu` });
      setUeFaelle(l => l.map(x => x.id === f.id ? { ...x, korrigiert: true } : x));
      setStatusText(`Korrektur gespeichert (Fassung ${j.fassung}) – nichts gesendet`);
    } catch (err) { setUeKorr({ ...k, meldung: 'Nicht gespeichert – ' + fehlermeldung(err) }); }
  };
  const korrVerwerfen = () =>
    setUeKorr(k => k && { ...k, abschnitte: abschnitte(k.gespeichert ?? k.abgegeben),
      meldung: k.gespeichert ? `Zurück auf Fassung ${k.fassungen}` : 'Zurück auf die Abgabe' });
  const korrGeaendert = !!ueKorr && ausAbschnitten(ueKorr.abschnitte) !== ausAbschnitten(abschnitte(ueKorr.gespeichert ?? ueKorr.abgegeben));
  const uebungWord = async () => {
    const d = ueDienstRef.current, f = ueFallRef.current;
    if (!d || !f) return;
    try {
      const b = await d.word(ueTag, f.id);
      const a = document.createElement('a');
      a.href = URL.createObjectURL(b);
      a.download = ueErgebnis?.ablage || `${f.id}_${d.kuerzel}.docx`;
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 5000);
    } catch (err) { setStatusText(fehlermeldung(err)); }
  };
  const startRecordingRef = useLatest(startRecording);
  const stopRecordingRef = useLatest(stopRecording);
  const handleResetRef = useLatest(handleReset);
  const einfuegeZielMerkenRef = useLatest(einfuegeZielMerken);
  const handleAudioUploadRef = useLatest(handleAudioUpload);

  // ── v3.8.0 SpeechMike (Peter 11.10., Nachtrag 1–4) — gleiche Belegung wie die EXE (speechmike.ts BELEGUNG):
  // Record = Aufnahme/Pause/Weiter, INS = Befund rechts (nichts kopieren), EOL = sichtbaren Befund weiterschicken +
  // leeren, Stop = Pause, F1 = Neu, F2 = Nur Text. F10/F9 bleiben unverändert.
  const appZustand: AppZustand = !keysReady ? 'LOCKED' : status === 'recording' ? 'RECORDING' : status === 'paused' ? 'PAUSED'
    : status === 'processing' ? 'PROCESSING' : 'READY';
  // EOL = „alles fertig“. ZENTRALE STELLE (Sync: RaKScribe.py befund_fertig): hier kommt später „Formatierung →
  // Vidierliste“ hinein. Heute: den SICHTBAREN (ggf. geänderten) Befund kopieren und alles leeren — in fremde Fenster
  // einfügen kann der Browser nicht. Ohne fertigen Befund (Aufnahme/Pause/Verarbeitung/leer) wird nichts geschickt.
  const befundFertig = async () => {
    if (ohneFallGemeldet()) return;
    if (UEBUNG_BASIS && nbAnRef.current) { nbEol(); return; }   // Nur Befund: EOL ggf. vormerken (§3)
    const akt = ergEolAktion();   // ergaenzung-ohne-ins-n1 (Sync: RaKScribe.py _eol_vorbereiten)
    if (akt === 'warten') { ergEolRef.current = true; setStatusText(ERGAENZUNG_EOL); return; }
    if (akt === 'einfuegen') { ergEolRef.current = true; ergJetztEinfuegen(); setStatusText(ERGAENZUNG_EOL); return; }
    if (akt === 'sperre') { setStatusText('Erst INS, Befund prüfen, dann EOL'); return; }
    if (akt === 'abschliessen') ergBeenden();
    const text = structuredReportRef.current.trim();
    if ((akt !== 'abschliessen' && !uiAktion(appZustand, 'eol')) || !sendefaehig(text)) { setStatusText('Erst INS, Befund prüfen, dann EOL'); return; }
    if (UEBUNG_BASIS) { await uebungAbgeben(); return; }   // Übung: EOL = in die Übungsablage, NICHT kopieren/senden
    if (!await copyTextToClipboard(text, false)) {
      setStatusText('Nicht kopiert – Browserfenster anklicken, dann EOL erneut');
      return;
    }
    handleReset();
    setStatusText('Befund kopiert – im RIS mit Strg+V einfügen');
  };
  const smTaste = (taste: string, gedrueckt: boolean) => {
    const e = gedrueckt ? BELEGUNG[taste] : undefined;
    if (!e) return;  // Loslassen und unbelegte Tasten: nur Protokoll (speechmike.ts schreibt die Rohdaten)
    if (e === 'nur_text') {  // F2 — ein fertiges Ergebnis bleibt stehen, der Wechsel wirkt beim nächsten INS
      const an = !nurTextRef.current;
      setNurText(an);
      localStorage.setItem('nur_text', an ? '1' : '0');
      setStatusText(an ? 'Nur Text: an' : 'Nur Text: aus (strukturierter Befund)');
      return;
    }
    if (e !== 'reset' && ohneFallGemeldet()) return;
    if (e === 'eol') { void befundFertig(); return; }
    if (e === 'ins' && nbAnRef.current) { setStatusText('INS nicht nötig – wird nach jeder Pause automatisch eingearbeitet'); return; }
    const aktion = uiAktion(appZustand, e);
    if (!aktion) {
      if (appZustand === 'PROCESSING') setStatusText(e === 'ins' ? 'Befund wird schon erstellt' : 'Befund wird erstellt – bitte kurz warten');
      return;
    }
    if (e === 'reset') handleReset();
    else if (aktion === 'pause') pausieren();
    else if (aktion === 'weiter') fortsetzen();
    else if (e === 'record' && aktion === 'start') {
      einfuegeZielMerken();
      void startRecording(gesendetRef.current ? '' : transcript.trim());  // Nachdiktat, außer schon kopiert (F10)
    } else if (e === 'ins' && aktion === 'stop') void stopRecording(true);
    else if (e === 'ins' && aktion === 'text_start') void befundAusText(true);
  };
  const smTasteRef = useLatest(smTaste);
  const befundFertigRef = useLatest(befundFertig);
  // ergaenzung-ohne-ins-n1 (Peter 26.11., Fall 20261126060): offene Ergänzung beim Schließen des Tabs nicht still verlieren
  const ergEolAktionRef = useLatest(ergEolAktion);
  useEffect(() => {
    const warnen = (e: BeforeUnloadEvent) => {
      if (['einfuegen', 'warten'].includes(ergEolAktionRef.current())) { e.preventDefault(); e.returnValue = ''; }
    };
    window.addEventListener('beforeunload', warnen);
    return () => window.removeEventListener('beforeunload', warnen);
  }, [ergEolAktionRef]);
  useEffect(() => {
    if (ueZeitUm && (statusRef.current === 'recording' || statusRef.current === 'paused')) {
      setStatusText('Übung: Spracherkennungs-Kontingent erreicht – Aufnahme gestoppt');
      void stopRecordingRef.current();
    }
  }, [ueZeitUm, statusRef, stopRecordingRef]);
  useEffect(() => {
    const hid = webHid();
    if (!hid || !smAn) return;  // kein WebHID (Safari/iPhone/Firefox) oder im Menü ausgeschaltet → nichts öffnen
    const v = new SpeechMikeVerbindung(hid, { taste: (t, g) => smTasteRef.current(t, g), status: setSmVerbunden });
    smRef.current = v;
    void v.start();
    return () => { v.stop(); smRef.current = null; setSmVerbunden(null); };
  }, [smTasteRef, smAn]);
  useEffect(() => {
    smRef.current?.led(ledFuer(appZustand, befundWartet));  // Fehler beim LED-Setzen sind nie fatal
  }, [appZustand, befundWartet, smVerbunden]);

  // Drag & Drop irgendwo ins Fenster
  useEffect(() => {
    let depth = 0;
    const hasFiles = (e: DragEvent) => Array.from(e.dataTransfer?.types || []).includes('Files');
    const onEnter = (e: DragEvent) => { if (!hasFiles(e)) return; e.preventDefault(); depth++; setDragActive(true); };
    const onOver = (e: DragEvent) => { if (hasFiles(e)) e.preventDefault(); };
    const onLeave = (e: DragEvent) => { if (!hasFiles(e)) return; depth = Math.max(0, depth - 1); if (!depth) setDragActive(false); };
    const onDrop = async (e: DragEvent) => {
      if (!hasFiles(e)) return;
      e.preventDefault(); depth = 0; setDragActive(false);
      const f = e.dataTransfer?.files?.[0];
      if (!f) return;
      if (/^audio\//.test(f.type) || /\.(ogg|mp3|wav|m4a|opus|webm)$/i.test(f.name)) {
        if (keysReadyRef.current) handleAudioUploadRef.current(f);
        else setKeyError('Bitte zuerst den Praxis-Schlüssel laden — danach können Audio-Dateien verarbeitet werden.');
        return;
      }
      try { await applyKeyText(await f.text()); } catch { setKeyError('Datei konnte nicht gelesen werden.'); }
    };
    window.addEventListener('dragenter', onEnter);
    window.addEventListener('dragover', onOver);
    window.addEventListener('dragleave', onLeave);
    window.addEventListener('drop', onDrop);
    return () => {
      window.removeEventListener('dragenter', onEnter);
      window.removeEventListener('dragover', onOver);
      window.removeEventListener('dragleave', onLeave);
      window.removeEventListener('drop', onDrop);
    };
  }, [keysReadyRef, handleAudioUploadRef]);

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'F10') {
        e.preventDefault();
        if (statusRef.current === 'recording' || statusRef.current === 'paused') {
          stopRecordingRef.current();
        } else if (statusRef.current === 'ready' && keysReadyRef.current) {
          einfuegeZielMerkenRef.current();
          startRecordingRef.current();
        }
      } else if (e.key === 'F9') {
        e.preventDefault();
        handleResetRef.current();
      } else if (e.key === 'F12' && UEBUNG_BASIS) {   // Übung: F12 = EOL (Befund in die Übungsablage)
        e.preventDefault();
        void befundFertigRef.current();
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => {
      window.removeEventListener('keydown', handleKeyDown);
    };
  }, [statusRef, keysReadyRef, startRecordingRef, stopRecordingRef, handleResetRef, einfuegeZielMerkenRef, befundFertigRef]);

  // Clean up interval on unmount
  useEffect(() => {
    return () => {
      if (chunkIntervalRef.current) {
        clearInterval(chunkIntervalRef.current);
      }
    };
  }, []);


  const befundUmbauenKnopfRef = useLatest(befundUmbauenKnopf);
  // kaiscribe-kompakt-handy-n1: nach einer Ergänzung ohne Cursor automatisch „Neu strukturieren“ (wie EXE _kp_auto_umbau)
  useEffect(() => {
    const vor = kpVorStatusRef.current;
    kpVorStatusRef.current = status;
    if (ansicht !== 'kompakt' || status !== 'ready' || vor !== 'processing' || !kpUmbauRef.current) return;
    kpUmbauRef.current = false;
    if (structuredReportRef.current === kpVorTextRef.current) return;   // Diktat ohne Ergebnis (Fehler, nichts erkannt)
    if (kpUmbauAn) window.setTimeout(() => { void befundUmbauenKnopfRef.current(); }, 400);
  }, [status, ansicht, kpUmbauAn]);   // eslint-disable-line react-hooks/exhaustive-deps
  // iPhone zoomt beim Antippen kleiner Eingabefelder hinein – nur in der Kompaktansicht abschalten
  useEffect(() => {
    const m = document.querySelector('meta[name="viewport"]');
    if (!m) return;
    const alt = m.getAttribute('content') || '';
    if (ansicht === 'kompakt') m.setAttribute('content', 'width=device-width, initial-scale=1.0, maximum-scale=1.0, viewport-fit=cover');
    document.documentElement.classList.toggle('kp-modus', ansicht === 'kompakt');
    return () => { m.setAttribute('content', alt); };
  }, [ansicht]);

  // ── v3.0 Render ────────────────────────────────────────────────────────────
  const stateLabel = !keysReady ? 'Gesperrt' : status === 'recording' ? 'Aufnahme' : status === 'paused' ? 'Pause' : status === 'processing' ? 'Verarbeitung' : status === 'copied' ? 'Kopiert' : 'Bereit';
  const partialKey = !keysReady && (!!vertexApiKey || !!sttKeyJson);

  // Key-Gate: App gesperrt, bis der Praxis-Schlüssel geladen ist (Kompakt: Testfälle auch ohne Schlüssel ansehbar)
  const schluesselGate = !keysReady && !(ansicht === 'kompakt' && kpOhneSchluessel) && (
        <div className="gate" role="dialog" aria-modal="true" aria-labelledby="gate-title">
          <div className="gate-card">
            <h1 id="gate-title">Praxis-Schlüssel laden</h1>
            <p className="gate-text">KaiScribe ist gesperrt, bis der Schlüssel geladen ist.</p>
            <div className="gate-drop">
              <KeyRound size={26} />
              <span><strong>Praxis-Schlüssel</strong> (praxis-key.json) hierher ziehen</span>
              <small>aus dem Praxis-Drive</small>
            </div>
            <label className="btn btn-primary btn-wide">
              <FileKey size={18} /> Schlüssel-Datei wählen
              <input ref={keyFileRef} type="file" className="visually-hidden" onChange={handleKeyFile} />
            </label>
            <button className="btn btn-ghost btn-wide" onClick={() => setPasteOpen(true)}>
              <KeyRound size={16} /> Schlüssel einfügen
            </button>
            {partialKey && !keyError && (
              <div className="gate-note">
                <CircleAlert size={15} /> Nur ein Teilschlüssel geladen ({vertexApiKey ? 'Spracherkennung' : 'Befund-KI'} fehlt) — bitte die kombinierte praxis-key.json laden.
              </div>
            )}
            {keyError && <div className="gate-error"><CircleAlert size={15} /> {keyError}</div>}
            {ansicht === 'kompakt' && (
              <button className="btn btn-ghost btn-wide kp-ohne-schluessel" onClick={() => setKpOhneSchluessel(true)}>
                Testfälle ohne Schlüssel ansehen (Diktat gesperrt)
              </button>)}
            <p className="gate-foot">Einmal laden genügt — der Schlüssel bleibt in diesem Browser gespeichert.<br />iPhone: im Dateidialog „Durchsuchen → Google Drive“.</p>
          </div>
        </div>);
  // Schlüssel einfügen
  const schluesselEinfuegen = pasteOpen && (
        <div className="gate gate-top" role="dialog" aria-modal="true" onMouseDown={e => { if (e.target === e.currentTarget) setPasteOpen(false); }}>
          <div className="gate-card">
            <button className="icon-button gate-close" onClick={() => setPasteOpen(false)} aria-label="Schließen"><X size={18} /></button>
            <h1>Schlüssel einfügen</h1>
            <p className="gate-text">Inhalt der praxis-key.json (oder Base64 / AQ.-Key) einfügen.</p>
            <textarea className="paste-area" value={pasteValue} onChange={e => setPasteValue(e.target.value)} placeholder='{"vertex_api_key": …, "stt": {…}}' autoFocus />
            {keyError && <div className="gate-error"><CircleAlert size={15} /> {keyError}</div>}
            <button className="btn btn-primary btn-wide" disabled={!pasteValue.trim()} onClick={() => applyKeyText(pasteValue)}>
              <Check size={16} /> Übernehmen
            </button>
          </div>
        </div>);

  if (ansicht === 'kompakt') {
    return (
      <div className="app app-kompakt">
        <Kompakt version={APP_VERSION} keysReady={keysReady} status={status} statusText={statusText}
          text={structuredReport} tippen={setStructuredReport} editorRef={reportEditorRef} pegelRef={levelBarRef}
          vorschlagSetzen={kompaktVorschlagSetzen} feldSetzen={t => feldSetzen(t)}
          aufnahme={kompaktAufnahme} umbauen={() => void befundUmbauenKnopf()} zurueck={befundZuruecksetzen}
          leeren={befundLeeren} rueckgaengig={rueckgaengig} kopieren={t => copyTextToClipboard(t, false)}
          vollansicht={() => ansichtSetzen('voll')}
          schluessel={() => { if (keysReady) setPasteOpen(true); else setKpOhneSchluessel(false); }}
          umbauNachDiktat={kpUmbauAn} setUmbauNachDiktat={an => { localStorage.setItem('kp_nach_diktat_umbauen', an ? '1' : '0'); setKpUmbauAn(an); }} />
        {schluesselGate}
        {schluesselEinfuegen}
      </div>
    );
  }

  return (
    <div className={`app ${keysReady ? '' : 'is-locked'} ${UEBUNG_BASIS ? 'is-uebung' : ''}`}>
      {UEBUNG_BASIS && (
        <div className="uebung-balken" role="status">
          {UEBUNG_BALKEN} · KaiScribe {APP_VERSION}{ueAngemeldet ? ` · ${ueAngemeldet} · ${ueVariante}${ueTag ? ' · Tag ' + tagAnzeige(ueTag) : ''} · STT noch ${Math.floor(ueSttRest / 60)} min` : ''}
        </div>
      )}
      {/* Top bar */}
      <header className="topbar">
        <div className="brand">
          <div className="brand-mark" aria-hidden="true"><AudioLines size={18} /></div>
          <div className="brand-text">
            <span className="brand-name">KaiScribe</span>
            <span className="brand-sub">Röntgen am Kai</span>
          </div>
          <span className="version-chip">v{APP_VERSION}</span>
        </div>

        <div className={`state-pill state-${keysReady ? status : 'locked'}`} title={statusText}>
          <span className="state-dot" />
          <span className="state-label">{stateLabel}</span>
          {keysReady && statusText && statusText !== 'Bereit' && <span className="state-detail">{statusText}</span>}
        </div>

        <div className="topbar-actions">
          {smVerbunden && <span className="key-chip sm-chip" title={smVerbunden}><Headset size={14} /> SpeechMike verbunden</span>}
          <span className={`key-chip ${keysReady ? 'ok' : 'missing'}`}>
            {keysReady ? <ShieldCheck size={14} /> : <KeyRound size={14} />}
            {keysReady ? 'Schlüssel aktiv' : 'Kein Schlüssel'}
          </span>

          <select
            value={selectedDeviceId}
            onChange={e => {
              setSelectedDeviceId(e.target.value);
              localStorage.setItem('selected_audio_device_id', e.target.value);
            }}
            className="mic-select"
            title="Mikrofon"
            aria-label="Mikrofon"
          >
            <option value="">Standard-Mikrofon</option>
            {audioDevices.map(device => (
              <option key={device.deviceId} value={device.deviceId}>
                {device.label || `Mikrofon (${device.deviceId.slice(0, 8)}…)`}
              </option>
            ))}
          </select>

          <div className="menu" ref={menuRef}>
            <button className="icon-button" onClick={() => setMenuOpen(o => !o)} aria-label="Menü" aria-expanded={menuOpen}>
              <Menu size={20} />
            </button>
            {menuOpen && (
              <div className="menu-panel" role="menu">
                <label className="menu-item" role="menuitem">
                  <FileKey size={16} /> Schlüssel-Datei laden…
                  <input type="file" className="visually-hidden" onChange={handleKeyFile} />
                </label>
                <button className="menu-item" role="menuitem" onClick={() => { setPasteOpen(true); setMenuOpen(false); }}>
                  <KeyRound size={16} /> Schlüssel einfügen…
                </button>
                {(vertexApiKey || sttKeyJson) && (
                  <button className="menu-item danger" role="menuitem" onClick={removeKeys}>
                    <Trash2 size={16} /> Schlüssel entfernen
                  </button>
                )}
                {hidVerfuegbar && (
                  <label className="menu-item" role="menuitemcheckbox" aria-checked={smAn}
                    title="Aus: KaiScribe öffnet das SpeechMike nicht und reagiert auf keine SpeechMike-Taste (F10/F9 bleiben)">
                    <input type="checkbox" checked={smAn} onChange={e => {
                      setSmAn(e.target.checked);
                      localStorage.setItem('speechmike', e.target.checked ? '1' : '0');
                    }} />
                    SpeechMike-Steuerung
                  </label>)}
                {hidVerfuegbar && smAn && (smVerbunden
                  ? <div className="menu-item menu-static" title={smVerbunden}><Headset size={16} /> SpeechMike verbunden</div>
                  : <button className="menu-item" role="menuitem" onClick={() => { setMenuOpen(false); void smRef.current?.verbinden(); }}>
                    <Headset size={16} /> SpeechMike verbinden
                  </button>)}
                <div className="menu-sep" />
                <label className="menu-item" role="menuitemcheckbox" aria-checked={grossSatzanfang}
                  title="Beim Diktieren in den Befund: in einer neuen Zeile oder nach einem Satzende groß beginnen">
                  <input type="checkbox" checked={grossSatzanfang} onChange={e => {
                    setGrossSatzanfang(e.target.checked);
                    localStorage.setItem('gross_satzanfang', e.target.checked ? '1' : '0');
                  }} />
                  Diktat in den Befund: Satzanfang groß
                </label>
                {UEBUNG_BASIS && (
                  // kaiscribe-uebung-versionen-n1: Versionswahl (Liste kommt von der Versionsleiste des Übungsdienstes)
                  <button className="menu-item uebung-version-wahl" role="menuitem" onClick={() => {
                    setMenuOpen(false); window.dispatchEvent(new Event(UEBUNG_VERSION_EREIGNIS));
                  }} title="Heute live · Morgen · ältere Versionen – die Wahl gilt für dein Kürzel">
                    <History size={16} /> Version (v{APP_VERSION})…
                  </button>)}
                {UEBUNG_BASIS && ueAngemeldet && (
                  // kaiscribe-grundgeruest-bau-c §12: Schreibarbeitsplatz der Damen – zuerst in der Übung (Ordi erst nach Georgs Ok)
                  <button className="menu-item uebung-schreibraum" role="menuitem" onClick={() => { setMenuOpen(false); setSpDienst(ueDienstRef.current); }}
                    title="Nur-Befund-Abgaben wie am Schreibplatz: Zeile anklicken = Ton, diktiert/Standard, Rückfrage an Arzt">
                    <FileText size={16} /> Schreibraum (Übung)…
                  </button>)}
                {!UEBUNG_BASIS && (
                  <button className="menu-item" role="menuitem" onClick={() => ansichtSetzen('kompakt')}
                    title="KaiScribe Kompakt zum Ausprobieren am Handy – synthetische Testfälle, nichts geht ins CAS">
                    <Sparkles size={16} /> Kompaktansicht (Handy-Test)
                  </button>)}
                <div className="menu-sep" />
                <a className="menu-item" role="menuitem" href={EXE_DOWNLOAD} target="_blank" rel="noopener noreferrer">
                  <Download size={16} /> Windows-App herunterladen
                </a>
                <div className="menu-foot">
                  <span>STT: {sttKeyJson ? 'Google chirp_3' : '—'}</span>
                  <span>LLM: {vertexApiKey ? 'Gemini 3.5 Flash (EU)' : '—'}</span>
                  <span><kbd>F10</kbd> Aufnahme · <kbd>F9</kbd> Neu</span>
                  <span>SpeechMike: Record = Aufnahme/Pause · INS = Befund erstellen · EOL = fertig &amp; weiter</span>
                  <span>F1 = Neu · F2 = Nur Text (dann zeigt INS den korrigierten Text)</span>
                  <span>In den Befund rechts klicken/markieren, Record, sprechen, Pause = steht sofort rechts (ohne INS, ohne Nur Text) · EOL = fertig</span>
                  <span>Steht rechts schon ein Befund: Record = Ergänzung (Titel und Text bleiben) · neuer Befund nur bei leerem Feld oder F1</span>
                  <span>Befund-Kopf: Clear all = Feld leeren · Reset = erster Vorschlag · Restructure = neu aufbauen (deine Änderungen haben Vorrang) · Strg+Z im Befund = Schritt zurück</span>
                </div>
              </div>
            )}
          </div>
        </div>
      </header>

      {/* Workspace */}
      <main className={`workspace ${UEBUNG_BASIS ? 'mit-uebung' : ''} ${nbSicht && !nbDiktatZeigen ? 'nb-an' : ''}`} aria-hidden={!keysReady}>
        {UEBUNG_BASIS && (
          <section className="panel uebung-panel" aria-label="Übungsfälle">
            <div className="panel-head">
              <h2>Übung</h2>
              {ueAngemeldet && ueTage.length > 0 && (
                <select className="mic-select" value={ueTag} onChange={e => { sessionStorage.setItem(UEBUNG_TAG_SPEICHER, e.target.value); void uebungTagWaehlen(e.target.value); }} aria-label="Übungstag">
                  {ueTage.map(t => <option key={t} value={t}>{tagAnzeige(t)}</option>)}
                </select>
              )}
            </div>
            {ueAngemeldet && ueFaelle.length > 0 && (
              <select className="mic-select uebung-fall-auswahl" value={ueFall?.id || ''} aria-label="Fall"
                onChange={e => { if (e.target.value) void uebungFallWaehlen(e.target.value); }} disabled={status !== 'ready'}>
                <option value="">Fall wählen ({ueFaelle.length})</option>
                {ueFaelle.map(f => <option key={f.id} value={f.id}>
                  {f.id} {f.zeit || ''} · {(f.untersuchungen || []).join('; ') || '—'} · {f.alter ?? '?'} J.{f.korrigiert ? ' ✓✓' : f.abgegeben ? ' ✓' : ''}
                </option>)}
              </select>
            )}
            <div className="uebung-liste" role="list">
              {!ueAngemeldet && <div className="muted">Bitte anmelden.</div>}
              {ueAngemeldet && ueFaelle.length === 0 && <div className="muted">Keine Fälle für {ueAngemeldet} an diesem Tag.</div>}
              {ueFaelle.map(f => (
                <button key={f.id} role="listitem" className={`uebung-fall ${ueFall?.id === f.id ? 'on' : ''}`}
                  onClick={() => void uebungFallWaehlen(f.id)} disabled={status !== 'ready'}>
                  <strong>{f.id}</strong> <span className="muted">{f.zeit || ''}</span> {f.abgegeben ? <Check size={13} /> : null}
                  {f.vidierliste ? <span className="muted">Vidierliste: {f.vidierliste}</span> : null}
                  {f.korrigiert ? <Pencil size={12} aria-label="korrigiert" /> : null}
                  <span className="uebung-fall-text">{(f.untersuchungen || []).join('; ') || '—'} · {f.alter ?? '?'} J. {f.geschlecht || ''}</span>
                </button>
              ))}
            </div>
            {ueFall && (
              <div className="uebung-karte" aria-label="Fallkarte">
                <div><strong>{ueFall.id}</strong> · {ueFall.alter ?? '?'} J. · {ueFall.geschlecht || '?'}</div>
                <div><span className="muted">Leistung:</span> {(ueFall.untersuchungen || []).join('; ') || '—'}</div>
                {ueFall.zuweisung && <div><span className="muted">Zuweisung:</span> {ueFall.zuweisung}</div>}
                {ansichtText(ueFall) && <div><span className="muted">Ansicht:</span> {ansichtText(ueFall)}</div>}
                {ueFall.ibl_band ? <div><span className="muted">{ueFall.ibl_band}</span></div>
                  : (ueFall.ibl || []).map(b => <div key={b.modul}><span className="muted">IB Lab {b.modul}{b.text ? ':' : ''}</span> {b.text && <span className="pre">{b.text}</span>}</div>)}
                {(ueFall.ibl_hinweise || []).map(h => <div key={h} className="muted">{h}</div>)}
                {ueFall.senf && <div><span className="muted">Vorschlag:</span> <span className="pre">{ueFall.senf}</span></div>}
                {ueFall.vorbefund && <div><span className="muted">Vorbefund {ueFall.vorbefund.datum || ''}:</span> <span className="pre">{ueFall.vorbefund.text}</span></div>}
                {(ueFall.hinweise || []).map(h => <div key={h} className="muted">{h}</div>)}
              </div>
            )}
          </section>
        )}
        <section className={`panel ${nbSicht && !nbDiktatZeigen ? 'nb-versteckt' : ''}`} aria-hidden={nbSicht && !nbDiktatZeigen}>
          <div className="panel-head">
            <h2><Mic size={16} /> Diktat</h2>
            {nbSicht && <button className="btn btn-ghost btn-sm" onClick={() => setNbDiktatZeigen(false)} title="Diktatfenster wieder ausblenden (Nur Befund)">ausblenden</button>}
            {(status === 'recording' || status === 'paused') && (
              <div className="level" aria-label="Pegel">
                <div className="level-track"><div className="level-bar" ref={levelBarRef} style={{ width: '0%' }} /></div>
              </div>
            )}
            {isTranscribingChunk && <LoaderCircle size={16} className="spin muted" />}
            {repariert === 'laeuft' && <span className="repaired muted"><LoaderCircle size={13} className="spin" /> repariere …</span>}
            {repariert === 'fertig' && (status === 'recording' || status === 'paused') && <span className="repaired"><Check size={13} /> bis zur Pause repariert</span>}
          </div>
          <textarea
            value={transcript + (isTranscribingChunk ? ' [..]' : '')}
            onChange={e => {
              const v = e.target.value.endsWith(' [..]') ? e.target.value.slice(0, -5) : e.target.value;
              setTranscript(v);
            }}
            onKeyDown={e => {
              if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); befundAusText(); }
            }}
            placeholder="Das Diktat erscheint hier live. Du kannst auch Text eintippen oder einfügen und mit „Befund aus Text“ (Strg+Enter) strukturieren lassen."
            className="editor"
            disabled={!keysReady}
          />
          <div className="panel-foot">
            {status === 'recording' || status === 'paused' ? (
              <button onClick={() => stopRecording()} className="btn btn-record is-recording">
                {status === 'paused' ? <CirclePause size={18} /> : <MicOff size={18} />} Aufnahme stoppen <kbd>F10</kbd>
              </button>
            ) : (
              <button onMouseDown={einfuegeZielMerken} onClick={() => startRecording()} disabled={status === 'processing' || !keysReady} className="btn btn-record">
                <Mic size={18} /> Aufnahme starten <kbd>F10</kbd>
              </button>
            )}
            <button
              onClick={() => befundAusText()}
              disabled={status === 'processing' || status === 'recording' || status === 'paused' || !keysReady || !transcript.trim()}
              className="btn btn-ghost"
              title="Getippten oder eingefügten Text zu einem strukturierten Befund machen (Strg+Enter)"
            >
              <WandSparkles size={16} /> Befund aus Text
            </button>
            <button
              onClick={() => audioUploadRef.current?.click()}
              disabled={status === 'processing' || status === 'recording' || status === 'paused' || !keysReady || !!UEBUNG_BASIS}
              className="btn btn-ghost"
              title="Sprachnachricht oder Audio-Datei hochladen (auch per Drag & Drop)"
            >
              <Upload size={16} /> Audio
            </button>
            <input
              ref={audioUploadRef}
              type="file"
              accept="audio/*,.ogg,.mp3,.wav,.m4a,.opus,.webm"
              className="visually-hidden"
              onChange={e => {
                if (e.target.files?.[0]) {
                  handleAudioUpload(e.target.files[0]);
                  e.target.value = '';
                }
              }}
            />
            <button onClick={handleReset} className="btn btn-ghost" title="Zurücksetzen (F9)" disabled={!keysReady}>
              <RotateCcw size={16} /> Neu
            </button>
          </div>
        </section>

        <section className="panel panel-report">
          <div className="panel-head">
            <h2><Sparkles size={16} /> Befund</h2>
            {/* 3.19.16 (Peter 20.11.2026): drei Knöpfe per Maus; SpeechMike-Belegung unverändert */}
            <button className="btn btn-ghost btn-sm" onClick={befundLeeren} disabled={status !== 'ready' || !structuredReport} title="Befundfeld leeren – nächstes Diktat = neuer Befund (Strg+Z holt ihn zurück)">Clear all</button>
            <button className="btn btn-ghost btn-sm" onClick={befundZuruecksetzen} disabled={status !== 'ready'} title="Zurück zum ersten Befundvorschlag dieses Falls">Reset</button>
            <button className="btn btn-ghost btn-sm" onClick={() => void befundUmbauenKnopf()} disabled={status !== 'ready' || !structuredReport || !keysReady} title="Befund aus dem aktuellen Text neu aufbauen – deine Änderungen haben Vorrang">Restructure</button>
            {isCopied && <span className="copied"><Check size={13} /> Kopiert</span>}
            {status === 'processing' && <LoaderCircle size={16} className="spin muted" />}
            <label className="switch" title="Nur die korrigierte Spracherkennung übernehmen, ohne strukturierten Befund">
              <input type="checkbox" checked={nurText} onChange={e => {
                setNurText(e.target.checked);
                localStorage.setItem('nur_text', e.target.checked ? '1' : '0');
              }} />
              <span className="switch-track" aria-hidden="true"><span className="switch-thumb" /></span>
              Nur Text
            </label>
            <div className="seg" role="tablist" aria-label="Ansicht">
              <button role="tab" aria-selected={reportView === 'formatiert'} className={reportView === 'formatiert' ? 'on' : ''} onClick={() => setReportView('formatiert')}>Formatiert</button>
              <button role="tab" aria-selected={reportView === 'text'} className={reportView === 'text' ? 'on' : ''} onClick={() => setReportView('text')} title="Befund mit der Tastatur bearbeiten">Bearbeiten</button>
            </div>
          </div>
          {nbSicht && (
            <div className="nb-status" role="status" aria-live="polite">
              {/* kaiscribe-nb-aufnahme-fehlt-n1 (Georg 14.12.): das Diktatfenster ist im NB-Modus aus → Aufnahme-Knopf HIER */}
              {status === 'recording' || status === 'paused' ? (
                <button onClick={() => void stopRecording()} className="btn btn-sm btn-record is-recording nb-aufnahme"
                  title="Aufnahme beenden – der Rest wird eingearbeitet (F10)">
                  {status === 'paused' ? <CirclePause size={15} /> : <MicOff size={15} />} {status === 'paused' ? 'Pause – stoppen' : 'Aufnahme läuft – stoppen'} <kbd>F10</kbd>
                </button>
              ) : (
                <button onMouseDown={einfuegeZielMerken} onClick={() => void startRecording()} disabled={status === 'processing' || !keysReady}
                  className="btn btn-sm btn-record nb-aufnahme" title="Aufnahme starten – jede Pause/jedes Stopp wird automatisch eingearbeitet (F10, SpeechMike Record)">
                  <Mic size={15} /> Aufnahme starten <kbd>F10</kbd>
                </button>
              )}
              {hidVerfuegbar && smAn && (smVerbunden
                ? <span className="nb-sm" title={smVerbunden}><Headset size={14} /> SpeechMike verbunden</span>
                : <button className="btn btn-ghost btn-sm nb-sm-verbinden" onClick={() => void smRef.current?.verbinden()}
                    title="SpeechMike mit dem Browser verbinden (einmal erlauben)"><Headset size={14} /> SpeechMike verbinden</button>)}
              <span className={`nb-zustand ${nbOffen > 0 || nbGanzLaeuft || nbEolVor ? 'laeuft' : status === 'recording' ? 'auf' : ''}`}>
                {ohneFall ? 'Kein Fall offen' : nbStatus({ aufnahme: status === 'recording' || status === 'paused', pause: status === 'paused', offen: nbOffen, eolVorgemerkt: nbEolVor,
                  ordnet: nbGanzLaeuft, versuche: nbGanzVersuche, ungeordnet: nbUngeordnet })}
              </span>
              {nbStand?.birads && (   /* kaiscribe-birads-auswahl-n1: jederzeit ein/aus, die Aufnahme läuft weiter */
                <button className={`btn btn-ghost btn-sm br-schalter ${brAn ? 'on' : ''}`} aria-pressed={brAn} onMouseDown={e => e.preventDefault()} onClick={brUmschalten}
                  title={brAn ? 'Auswahlzeile bei Auffälligkeiten ausblenden – Gewähltes bleibt im Befund' : 'Bei jeder diktierten Auffälligkeit die passenden Merkmale zum Antippen zeigen'}>
                  BI-RADS {brAn ? 'ein' : 'aus'}
                </button>
              )}
              {ueFall && !nbStand?.nachdiktat?.aktiv && ndAn(ueAngemeldet) && ueFaelle.find(x => x.id === ueFall.id)?.abgegeben && (
                <button className="btn btn-ghost btn-sm nd-oeffnen" disabled={status !== 'ready'} onMouseDown={e => e.preventDefault()} onClick={() => void ndOeffnen(ueTag, ueFall.id)}
                  title="Der abgegebene Befund steht wieder da wie beim „Diktieren“ aus der Vidierliste – nur die Änderung diktieren">Aus Vidierliste öffnen</button>
              )}
              {nbStand?.nachdiktat?.aktiv && !nbStand.nachdiktat.neu && (
                <button className="btn btn-ghost btn-sm nd-neu" disabled={status === 'processing'} onMouseDown={e => e.preventDefault()}
                  onClick={() => nbSchritt(Promise.resolve({ art: 'diktat', text: 'Befund neu.' }))}
                  title="Alles neu diktieren: leeres Gerüst. Der bisherige Befund wird erst mit EOL ersetzt, „Rückgängig“ holt ihn zurück">Befund neu</button>
              )}
              {nbMarke && <span className="nb-marke-info">Ersetzt markierten Text ({nbMarke.alt.length} Zeichen)</span>}
              <span className="nb-meldung">{statusText}</span>
            </div>
          )}
          <div className={nbSicht ? 'nb-reihe' : 'nb-ohne'}>
          {nbSicht && (
            <nav className="nb-leiste" aria-label="Kurzbefehle">
              {leisteFuer(ueAngemeldet, structuredReport).map(z => {
                const aus = !!z.folgt || (z.ereignis === 'fertig' && !ohneFall && (!structuredReport || nbEolVor))
                  || (z.ereignis !== 'fertig' && status === 'processing');
                return (
                  <button key={z.zeichen} className={`nb-knopf ${z.ereignis === 'fertig' && nbOffen + (nbGanzLaeuft ? 1 : 0) > 0 ? 'wartet' : ''}`} title={tooltip(z)}
                    aria-label={z.name} disabled={aus} onMouseDown={e => e.preventDefault()} onClick={() => nbLeiste(z.ereignis)}>{z.zeichen}</button>
                );
              })}
              <button className="nb-knopf" title={'Weitere: Reset, Clear all, Restructure, Spickzettel, Diktatfenster'} aria-label="Weitere"
                onMouseDown={e => e.preventDefault()} onClick={() => setNbMenue(m => !m)}>⋯</button>
              {nbMenue && (
                <div className="nb-menue" role="menu">
                  <button role="menuitem" onClick={() => { setNbMenue(false); nbZuruecksetzen(); }}>{nbStand?.nachdiktat?.aktiv ? 'Reset (bestehender Befund)' : 'Reset (Gerüst)'}</button>
                  <button role="menuitem" onClick={() => { setNbMenue(false); befundLeeren(); }}>Clear all</button>
                  <button role="menuitem" onClick={() => { setNbMenue(false); void befundUmbauenKnopf(); }}>Restructure (KI)</button>
                  {vorschauAn(ueAngemeldet) && <button role="menuitem" onClick={() => { setNbMenue(false); druckOeffnen(); }}
                    title="Fertiger Befund mit Briefkopf, Unterschrift und QR – nur ansehen (auch: „Vorschau“ sagen)">👁 Vorschau (Druckansicht)</button>}
                  <button role="menuitem" onClick={() => { setNbMenue(false); setNbSpick(true); }}>? Spickzettel</button>
                  <button role="menuitem" title="Kurze Anleitung (2 Seiten) zum Lesen und Drucken" onClick={() => { setNbMenue(false); window.open(HANDBUCH, '_blank', 'noopener'); }}>📖 Handbuch</button>
                  <button role="menuitem" onClick={() => { setNbMenue(false); setNbDiktatZeigen(v => !v); }}>{nbDiktatZeigen ? 'Diktatfenster ausblenden' : 'Diktatfenster zeigen (Diagnose)'}</button>
                </div>
              )}
            </nav>
          )}
          <div className="nb-feld">
          {ohneFall ? <div className="report-view report-empty">{OHNE_FALL}</div> : reportView === 'formatiert' ? (
            structuredReport
              ? <div className="report-view" tabIndex={0} onKeyDown={strgZ} title="Klicken zum Bearbeiten oder um an dieser Stelle zu diktieren" onMouseUp={formatiertAngeklickt} onClick={brKlick}
                onMouseDown={e => { if ((e.target as Element).closest?.('.br-zeile')) e.preventDefault(); }} dangerouslySetInnerHTML={{ __html: biradsEinsetzen(reportToHtml(
                nbAn && nbStand && nbStand.text === structuredReport
                  ? biradsPlatz(nbMarken(structuredReport, { grau: nbStand.grau, diktiert: nbStand.diktiert, gekoppelt: nbStand.gekoppelt, rot: nbStand.rot,
                    markiert: nbMarke ? (() => { let i = -1; for (let k = 0; k <= nbMarke.nr; k++) { i = structuredReport.indexOf(nbMarke.alt, i + 1); if (i < 0) break; } return i >= 0 ? [[i, i + nbMarke.alt.length] as [number, number]] : []; })() : [] }), structuredReport, brZeilen)
                  : liveMarken && liveMarken.text === structuredReport
                ? markenEinsetzen(structuredReport, liveMarken.grau, liveMarken.diktiert) : structuredReport), i => brHtml(i, false)) }} />
              : <div className="report-view report-empty">Der strukturierte Befund erscheint hier nach dem Diktat und wird automatisch kopiert.</div>
          ) : (
            <textarea ref={reportEditorRef} value={structuredReport} onChange={e => setStructuredReport(e.target.value)} onKeyDown={strgZ}
              onSelect={nbAuswahl}
              className="editor editor-report" placeholder="Noch kein Befund."
              title="Befund bearbeiten. Cursor setzen oder Text markieren und F10: das Diktat wird an dieser Stelle eingefügt." />
          )}
          </div>
          </div>
          {nbSicht && (
            <div className="nb-unten">
              {nbAn && nbHermes.map(n => (
                <div key={n.id} className="nb-hermes">Notiz gespeichert: {n.text}{' '}
                  <button className="nb-senf-knopf" disabled={!ueFall || status === 'processing'} title="Steht nicht im Befund – ein Klick schreibt den Satz doch hinein"
                    onMouseDown={e => e.preventDefault()} onClick={() => hermesDoch(n)}>doch in den Befund</button>
                </div>
              ))}
              {nbAn && nbHermesHinweise.map(h => <div key={h} className="nb-hinweis">{h}</div>)}
              {brUnten.map(({ z, i }) => (   /* beim Bearbeiten steht die Auswahl unter dem Feld, sonst direkt unter dem Satz */
                <div key={z.id} className="br-unten" onMouseDown={e => e.preventDefault()} onClick={brKlick} dangerouslySetInnerHTML={{ __html: brHtml(i, true) }} />
              ))}
              {nbAn && brAn && (nbStand?.birads?.pruef || []).map(h => <div key={h} className="nb-hinweis br-pruef">⚠ {h}</div>)}
              {(nbStand?.klass_vorschlag || []).map(k => (   /* Georg 26.12.2026: „du schlägst uns die adäquate Klassifikation vor“ */
                <button key={k.id} className={`nb-klass ${k.aktiv ? 'on' : ''}`} aria-pressed={k.aktiv} disabled={!ueFall || status === 'processing'}
                  title={k.aktiv ? 'Übernommen – noch ein Klick nimmt es zurück' : 'Ein Klick übernimmt in den Befund – ohne Klick kommt nichts hinein'}
                  onMouseDown={e => e.preventDefault()}
                  onClick={() => nbSchritt(Promise.resolve({ art: 'klass', id: k.id, an: !k.aktiv, text: '' }))}>
                  {k.aktiv ? '✓ Übernommen' : 'Vorschlag'}{k.titel && ` ${k.titel}`}: {k.text} <span className="muted">({k.grund})</span>
                </button>
              ))}
              {(nbStand?.notizen || []).map((n, i) => <div key={'n' + i} className="nb-notiz">📝 Notiz fürs Sekretariat: {n}</div>)}
              {hinweiseMitHand(nbStand, structuredReport, nbGradHand).map((h, i) => <div key={'h' + i} className="nb-hinweis">{h}</div>)}
              {(nbStand?.nicht || []).slice(-3).map((x, i) => (   /* zusatzdiktat-n1: nichts verschwindet still – ein Klick holt es zurück */
                <div key={'x' + i} className="nb-hinweis nb-nicht">Nicht im Befund: „{x.text}“ <span className="muted">({x.grund})</span>{' '}
                  {x.inhalt && <button className="nb-senf-knopf" disabled={!ueFall || status === 'processing'} title={`„${x.inhalt}“ in den Befund schreiben`}
                    onMouseDown={e => e.preventDefault()}
                    onClick={() => { nbCursorRef.current = null; nbSchritt(Promise.resolve({ art: 'doch', text: x.inhalt })); }}>doch übernehmen</button>}
                </div>
              ))}
              {pruefzeilen(structuredReport).map((z, i) => (   /* Georg 20.12.: Prüfzeile entfernbar (× = erledigt) */
                <div key={'p' + i} className="nb-hinweis nb-pruef">
                  <button className="nb-senf-knopf" title="Prüfzeile erledigt – weg aus dem Befund (auch gesprochen: „Prüfzeile weg“)"
                    disabled={!ueFall || status === 'processing'} onMouseDown={e => e.preventDefault()}
                    onClick={() => nbSchritt(Promise.resolve({ art: 'pruef_weg', zeile: z, text: '' }))}>×</button> {z}
                </div>
              ))}
              {!!nbStand?.senf?.length && (   /* Teil B §8: Senf nummeriert je Untersuchung – Knopf = Sprachbefehl */
                <div className="nb-senf" aria-label="Vorschlag">
                  {nbStand.einarbeiten && (   /* Georg 25.12.2026: „eine option wo du den text auch mitänderst“ */
                    <button className="nb-senf-knopf" disabled={!ueFall || status === 'processing'} title="„Vorschlag einarbeiten“ – alle Punkte wie diktiert (⚠ nur einzeln)"
                      onMouseDown={e => e.preventDefault()} onClick={() => nbSchritt(Promise.resolve({ art: 'diktat', text: 'Vorschlag einarbeiten.' }))}>alle einarbeiten</button>
                  )}
                  {senfGruppen(nbStand.senf).map(g => (
                    <div key={g.untersuchung} className="nb-senf-gruppe">
                      <div className="nb-senf-titel">Vorschlag · {g.untersuchung}</div>
                      {g.punkte.map(x => (
                        <div key={x.nr} className={`nb-senf-punkt ${x.uebernommen ? 'drin' : ''} ${x.falsch ? 'falsch' : ''}`}>
                          <b className="nb-senf-nr">{x.nr}</b>
                          {x.sperre && <span className="nb-senf-sperre" title={'Nur einzeln übernehmen (' + x.sperre + ')'}>⚠</span>}
                          <span className="nb-senf-text">{senfZeile(x)}</span>
                          <button className="nb-senf-knopf" disabled={x.uebernommen || !ueFall || status === 'processing'} title={`„${senfText(x.nr, 'uebernehmen')}“`}
                            onMouseDown={e => e.preventDefault()} onClick={() => nbSchritt(Promise.resolve({ art: 'diktat', text: senfText(x.nr, 'uebernehmen') }))}>{x.uebernommen ? '✓' : 'übernehmen'}</button>
                          {nbStand.einarbeiten && (
                            <button className="nb-senf-knopf" disabled={x.eingearbeitet || !ueFall || status === 'processing'} title={`„${senfText(x.nr, 'einarbeiten')}“ – wie diktiert, Text wird angepasst`}
                              onMouseDown={e => e.preventDefault()} onClick={() => nbSchritt(Promise.resolve({ art: 'diktat', text: senfText(x.nr, 'einarbeiten') }))}>{x.eingearbeitet ? '✓ eingearbeitet' : 'einarbeiten'}</button>
                          )}
                          <button className="nb-senf-knopf" disabled={x.falsch || !ueFall || status === 'processing'} title={`„${senfText(x.nr, 'falsch')}“ – wird gesammelt`}
                            onMouseDown={e => e.preventDefault()} onClick={() => nbSchritt(Promise.resolve({ art: 'diktat', text: senfText(x.nr, 'falsch') }))}>{x.falsch ? '✗ falsch' : 'falsch'}</button>
                        </div>
                      ))}
                    </div>
                  ))}
                </div>
              )}
              <div className="nb-tippen-zeile">
                <input className="nb-tippen" value={nbTippen} placeholder="Satz oder Sprachbefehl tippen (Enter) – wie diktiert"
                  aria-label="Satz tippen" onChange={e => setNbTippen(e.target.value)} disabled={!ueFall || status === 'processing'}
                  onKeyDown={e => { if (e.key === 'Enter') { e.preventDefault(); nbTippenSenden(); } }} />
              </div>
            </div>
          )}
          {UEBUNG_BASIS ? (
            <div className="panel-foot">
              {ueErgebnis ? (
                <>
                  <span className="hint">Abgelegt: {ueErgebnis.ablage}</span>
                  <button onClick={() => void uebungKorrigieren()} className="btn btn-ghost"><Pencil size={16} /> Korrigieren</button>
                  <button onClick={() => void uebungLoesung()} className="btn btn-ghost">Lösung zeigen</button>
                  <button onClick={() => void uebungWord()} className="btn btn-ghost" title="Optional: Word-Datei aufs Gerät laden"><Download size={16} /> Word</button>
                </>
              ) : <span className="hint">Übung: EOL / F12 legt den Befund ab – nichts wird gesendet</span>}
              {nbSicht && !ueErgebnis && (
                <button className={`btn btn-ghost nb-ziel ${nbZiel}`} onClick={nbZielUmschalten}
                  title={'Wohin geht dieser Befund? Klick wechselt (bleibt als Einstellung gemerkt).\nSprache: „Zur Korrektur“ (Schreibraum) / „Direkt vidieren“ (Vidierliste)'}>
                  {ZIEL_NAME[nbZiel]}
                </button>
              )}
              {nbArzt && !nbSicht && ueFall && ndAn(ueAngemeldet) && ueFaelle.find(x => x.id === ueFall.id)?.abgegeben && (   /* Knochendichte allein: klassische Ansicht */
                <button className="btn btn-ghost nd-oeffnen" disabled={status !== 'ready'} onClick={() => void ndOeffnen(ueTag, ueFall.id)}
                  title="Der abgegebene Befund steht wieder da wie beim „Diktieren“ aus der Vidierliste – nur die Änderung diktieren">Aus Vidierliste öffnen</button>
              )}
              <button onClick={() => void befundFertig()} disabled={!ohneFall && (!structuredReport || !ueFall || (status !== 'ready' && !nbAn) || nbEolVor)} className="btn btn-primary">
                <Check size={16} /> Abgeben <kbd>F12</kbd>
              </button>
            </div>
          ) : (
          <div className="panel-foot">
            <span className="hint">Für RIS oder Word</span>
            <button onClick={handleCopyReport} disabled={!structuredReport} className="btn btn-primary">
              <Copy size={16} /> Befund kopieren
            </button>
          </div>
          )}
        </section>
      </main>

      {/* Übung am Handy (kaiscribe-uebung-n2): F10/F12 gibt es dort nicht → sichtbare Knöpfe Diktat + Abgabe */}
      {UEBUNG_BASIS && keysReady && ueAngemeldet && (
        <div className="uebung-handyleiste" role="toolbar" aria-label="Übung">
          {status === 'recording' || status === 'paused'
            ? <button className="btn btn-record is-recording" onClick={() => stopRecording()}><MicOff size={18} /> Diktat stoppen</button>
            : <button className="btn btn-record" onClick={() => startRecording()} disabled={status === 'processing' || (!ueFall && !ohneFall)}><Mic size={18} /> Diktat</button>}
          {ueErgebnis
            ? <button className="btn btn-primary" onClick={() => void uebungKorrigieren()}><Pencil size={16} /> Korrigieren</button>
            : <button className="btn btn-primary" onClick={() => void befundFertig()} disabled={!ohneFall && (!structuredReport || !ueFall || status !== 'ready')}><Check size={16} /> Abgabe</button>}
        </div>
      )}

      {schluesselGate}

      {/* Übung: Anmeldung je Kürzel */}
      {UEBUNG_BASIS && keysReady && !ueAngemeldet && (
        <div className="gate" role="dialog" aria-modal="true" aria-labelledby="ue-titel">
          <div className="gate-card">
            <h1 id="ue-titel">Übung – Anmeldung</h1>
            <p className="gate-text">{UEBUNG_BALKEN}. Gespiegelter Ordi-Tag, Befunde landen nur in der Übungsablage.</p>
            <select className="mic-select" value={ueKuerzel} onChange={e => setUeKuerzel(e.target.value)} aria-label="Kürzel">
              {UEBUNG_KUERZEL.map(k => <option key={k} value={k}>{k}</option>)}
            </select>
            <input className="paste-area uebung-kennwort" type="password" value={ueKennwort} placeholder="Kennwort" aria-label="Kennwort"
              onChange={e => setUeKennwort(e.target.value)} onKeyDown={e => { if (e.key === 'Enter') void uebungAnmelden(); }} autoFocus />
            {ueFehler && <div className="gate-error"><CircleAlert size={15} /> {ueFehler}</div>}
            <button className="btn btn-primary btn-wide" disabled={!ueKennwort} onClick={() => void uebungAnmelden()}>
              <Check size={16} /> Anmelden
            </button>
          </div>
        </div>
      )}

      {druck && (
        <div className="gate gate-top druck-gate" role="dialog" aria-modal="true" aria-label="Befund-Vorschau"
          onMouseDown={e => { if (e.target === e.currentTarget) setDruck(null); }}>
          <div className="druck-karte">
            <div className="druck-leiste">
              <span>👁 {VORSCHAU_HINWEIS} · {druck.length} {druck.length === 1 ? 'Seite' : 'Seiten'}</span>
              <button className="btn btn-primary btn-sm" onClick={() => setDruck(null)} autoFocus>Schließen (Esc)</button>
            </div>
            <div className="druck-seiten">
              {druck.map(p => (
                <svg key={p.nr} className="druck-seite" viewBox={`0 0 ${DRUCK_W} ${DRUCK_H}`} role="img" aria-label={`Seite ${p.nr}`}>
                  <rect x="0" y="0" width={DRUCK_W} height={DRUCK_H} fill="#fff" />
                  {p.ops.map((op, i) => op.a === 'text'
                    ? <text key={i} x={op.x} y={op.y} fontSize={op.g} fontWeight={op.b ? 700 : 400} fill={op.c} xmlSpace="preserve"
                        fontFamily="Helvetica, Arial, sans-serif">{op.s}</text>
                    : op.a === 'linie' ? <line key={i} x1={op.x1} y1={op.y1} x2={op.x2} y2={op.y2} stroke={op.c} strokeWidth={op.d} />
                    : op.a === 'ellipse' ? <ellipse key={i} cx={op.cx} cy={op.cy} rx={op.rx} ry={op.ry} stroke={op.c} strokeWidth={op.d} fill={op.f ? op.c : 'none'} />
                    : <rect key={i} x={op.x} y={op.y} width={op.w} height={op.h} stroke={op.c} strokeWidth={op.d} fill="none" />)}
                </svg>
              ))}
            </div>
          </div>
        </div>
      )}
      {nbSpick && (
        <div className="gate gate-top" role="dialog" aria-modal="true" onMouseDown={e => { if (e.target === e.currentTarget) setNbSpick(false); }}>
          <div className="gate-card nb-spick">
            <h3>Spickzettel – Nur Befund</h3>
            <table><tbody>
              {leisteFuer(ueAngemeldet).map(z => <tr key={z.zeichen}><td className="nb-z">{z.zeichen}</td><td><b>{z.name}</b> – {z.wirkung}<br /><span className="muted">{z.sprache}{z.folgt ? ` · folgt mit ${z.folgt}` : ''}</span></td></tr>)}
              {SPICKZETTEL.map(([a, b]) => <tr key={a}><td className="nb-z">🎙</td><td><b>{a}</b> – {b}</td></tr>)}
            </tbody></table>
            <button className="btn btn-primary" onClick={() => setNbSpick(false)}>Schließen</button>
          </div>
        </div>
      )}
      {/* Übung: Korrigieren im Browser (kaiscribe-uebung-n2) – abgegebener Befund im CAS-Befundlayout, direkt editierbar */}
      {UEBUNG_BASIS && ueKorr && (
        <div className="gate gate-top uebung-korr-gate" role="dialog" aria-modal="true" aria-labelledby="korr-titel">
          <div className="gate-card uebung-korr">
            <button className="icon-button gate-close" onClick={() => setUeKorr(null)} aria-label="Schließen"><X size={18} /></button>
            <h1 id="korr-titel">Korrigieren {ueFall?.id}</h1>
            <p className="gate-text">So wie im CAS: Text direkt ändern, dann „Korrektur speichern“. Mehrfach speichern geht – die letzte Fassung gilt.</p>
            <div className="cas-blatt" aria-label="Befund (CAS-Layout)">
              <div className="cas-kopf">
                <div className="cas-qr" aria-hidden="true">QR</div>
                <div className="cas-praxis"><strong>Röntgen am Kai</strong><small>Fachärzte für Radiologie</small></div>
              </div>
              <div className="cas-fall">{ueFall?.id} · {ueFall?.alter ?? '?'} J. · {ueFall?.geschlecht || '?'} · Untersuchungstag {tagAnzeige(ueTag)}</div>
              {(ueFall?.untersuchungen || []).length > 0 && <div className="cas-leistung">Leistung laut CAS: {(ueFall?.untersuchungen || []).join('; ')}</div>}
              {ueKorr.abschnitte.map((a, i) => (
                <div key={i} className="cas-abschnitt">
                  {a.titel !== null && (a.teil
                    ? <div className="cas-teil">{a.titel}</div>
                    : <input className="cas-titel" value={a.titel} aria-label={`Titel ${i + 1}`} onChange={e => korrAendern(i, { titel: e.target.value })} />)}
                  {(a.text || a.teil || a.titel === null) && (
                    <textarea className="cas-text" value={a.text} aria-label={`Text ${a.titel || i + 1}`}
                      ref={el => { if (el) { el.style.height = 'auto'; el.style.height = `${el.scrollHeight + 2}px`; } }}
                      rows={Math.max(2, a.text.split('\n').length + 1)} onChange={e => korrAendern(i, { text: e.target.value })} />)}
                </div>
              ))}
              <div className="cas-fuss">Befund: {ueAngemeldet} (Übung) · Unterschrift</div>
            </div>
            <div className="uebung-korr-stand" role="status">{ueKorr.meldung || (ueKorr.fassungen ? `Fassung ${ueKorr.fassungen} gespeichert` : 'Noch nicht korrigiert')}{korrGeaendert ? ' · ungespeicherte Änderung' : ''}</div>
            <div className="uebung-korr-knoepfe">
              <button className="btn btn-primary" onClick={() => void korrSpeichern()} disabled={!korrGeaendert && ueKorr.fassungen > 0}><Check size={16} /> Korrektur speichern</button>
              <button className="btn btn-ghost" onClick={korrVerwerfen} disabled={!korrGeaendert}><RotateCcw size={16} /> Verwerfen</button>
              <button className="btn btn-ghost" onClick={() => void uebungLoesung()} disabled={korrGeaendert} title={korrGeaendert ? 'Erst speichern oder verwerfen' : ''}>Lösung zeigen</button>
            </div>
          </div>
        </div>
      )}

      {/* Übung: Lösung = damals vidierter Befund zum Nachlesen, erst nach der Abgabe. NACHTRAG Georg 09.12.2026: weiter zeigen
          (auch Handy), aber NICHT vergleichen – keine Markierung, keine Gegenüberstellung mit der Abgabe */}
      {UEBUNG_BASIS && ueLoesung && (
        <div className="gate gate-top uebung-korr-gate" role="dialog" aria-modal="true" onMouseDown={e => { if (e.target === e.currentTarget) setUeLoesung(null); }}>
          <div className="gate-card uebung-loesung">
            <button className="icon-button gate-close" onClick={() => setUeLoesung(null)} aria-label="Schließen"><X size={18} /></button>
            <h1>Lösung {ueFall?.id}</h1>
            <p className="gate-text">Damals vidierter Befund – zum Nachlesen, ohne Vergleich.</p>
            <section className="uebung-stufe on" aria-label="Damals vidiert">
              <div className="pre uebung-echt">{ueLoesung.loesung}</div>
            </section>
          </div>
        </div>
      )}

      {schluesselEinfuegen}

      {UEBUNG_BASIS && spDienst && <Schreibplatz dienst={spDienst} onClose={() => setSpDienst(null)} />}

      {/* Drag-Overlay */}
      {dragActive && (
        <div className="drop-overlay">
          <div className="drop-box">
            <Upload size={32} />
            <span>{keysReady ? 'Loslassen — Schlüssel oder Audio-Datei' : 'Loslassen, um den Schlüssel zu laden'}</span>
          </div>
        </div>
      )}
    </div>
  );
}
