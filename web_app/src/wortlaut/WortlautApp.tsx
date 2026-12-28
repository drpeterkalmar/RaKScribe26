// Reiter „Wortlautliste“ (kaiscribe-wortlaut-training-n1, Georg Riegler 20.12.2026): die bestehende Wortlautliste als
// Tabelle (Blatt-Reiter oben, Zeilen = Gruppen) – Zeile antippen → Aufnahme läuft sofort → Pause/erneutes Tippen stoppt →
// Beschreibung + Ergebnis erscheinen in der Zeile. Nächste Zeile antippen = vorige bestätigt. Keine Menüs, keine Dialoge.
// Ändern (kaiscribe-wortlaut-antippen-n1): Normalsatz antippen = bleibt ↔ fällt weg; Satz antippen = nur diesen neu diktieren.
// Jeder Satz (kaiscribe-wortlaut-frei-n1): 🎤 neu sprechen · ✎ schreiben · „+ Satz“ · „trotzdem …“ · „Zurück“ · Hörfehler verstehen.
// Gleiche Spracherkennung (chirp_3 EU, Fehlhör-Liste) und Befund-Kette (nur_befund der live-Fassung im Übungsdienst) wie
// die Übung/Ordi. Eigenständig: nichts hier wird von der RH-Übung importiert außer der harten Sperre.
import { Fragment, useCallback, useEffect, useMemo, useRef, useState } from 'react';
import phrasesData from '../../../phrases.json';
import misheardData from '../../../misheard_words.json';
import { compileMisheard, applyMisheard, type MisheardFile } from '../misheard.ts';
import { transcribeFullAudioWithGoogle, getSttToken, type Phrasen, type SttSchluessel } from '../stt.ts';
import { Resampler16k, Int16Puffer, wavFromInt16 } from '../audio.ts';
import { kiAnbieterAusSpeicher, versucheAnthropic, anthropicSchluesselNachladen } from '../llmAnbieter.ts';
import { sttPhrasen } from '../nurBefund.ts';
import { sperreEinrichten } from '../uebung.ts';
import { fehlermeldung } from '../net.ts';
import {
  BALKEN, PausenWaechter, rmsVon, fortschritt, blattFortschritt, naechsteOffene, zeilenArt, zeilenHinweise, wortGetroffen,
  WortlautDienst, codeAusHash, sagText, fehltText, hoerText, verstandenGruppen, umgeschaltet,
  textFortschritt, geuebtFortschritt, naechsteUngeuebte, ersteSeite, ortId, textRuf, suchen, weitereBeschreibungen, type Alle, type Ort, type TextRuf,
  type Teil, type Verstanden, type Verstehen, type Paare, type Geaendert, type Normalsatz, type Liste, type Stand, type Zeile, type Antworten, type KetteErgebnis,
} from './wortlaut.ts';
import { TextZeile, AusspracheZeile, Mehr, type Taten } from './AlleBefunde.tsx';

const PHRASEN: Phrasen = { medical: phrasesData.medical_web, chirp: phrasesData.chirp };
const FEHLHOER = compileMisheard(misheardData as MisheardFile);
const KEY_VERSION = '2';
const HERKUNFT = window.location.origin;
sperreEinrichten(window as unknown as Record<string, unknown>, HERKUNFT);
const dienst = new WortlautDienst(HERKUNFT);
/** Uhr in ms (eigene Funktion: Aufnahme-/Anzeigezeit, wie uebung.jetztMs). */
const uhr = (): number => performance.now();

function sttSchluessel(): SttSchluessel | null {
  try {
    if (localStorage.getItem('key_version') !== KEY_VERSION) return null;
    const j = JSON.parse(localStorage.getItem('praxis_stt_key') || 'null') as SttSchluessel | null;
    return j && j.private_key ? j : null;
  } catch { return null; }
}

function schluesselDateiLesen(text: string): boolean {
  let t = text.trim();
  if (!t.startsWith('{')) { try { const d = new TextDecoder().decode(Uint8Array.from(atob(t.replace(/\s+/g, '')), c => c.charCodeAt(0))).trim(); if (d.startsWith('{')) t = d; } catch { /* roh */ } }
  try {
    const j = JSON.parse(t) as { type?: string; private_key?: string; stt?: SttSchluessel; vertex_api_key?: string; anthropic_api_key?: string };
    if (j.type === 'service_account' && j.private_key) { localStorage.setItem('praxis_stt_key', JSON.stringify(j)); localStorage.setItem('key_version', KEY_VERSION); return true; }
    if (j.stt?.private_key) {
      localStorage.setItem('praxis_stt_key', JSON.stringify(j.stt));
      if (j.vertex_api_key) localStorage.setItem('vertex_api_key', j.vertex_api_key);
      if (j.anthropic_api_key) localStorage.setItem('anthropic_api_key', j.anthropic_api_key);
      localStorage.setItem('key_version', KEY_VERSION);
      return true;
    }
  } catch { /* kein JSON */ }
  return false;
}

type Aufnahme = { key: string; puffer: Int16Puffer; resampler: Resampler16k; waechter: PausenWaechter; t0: number; fertig: boolean;
  satz?: Ort };
type Feld = Ort & { key: string; vor: string; text: string };
const satzId = (key: string, o: Ort): string => `${key}|${ortId(o)}`;

export default function WortlautApp() {
  const [angemeldet, setAngemeldet] = useState(false);
  const [kuerzel, setKuerzel] = useState(() => localStorage.getItem('uebung_kuerzel') || 'rg');
  const [kennwort, setKennwort] = useState('');
  const [liste, setListe] = useState<Liste | null>(null);
  const [stand, setStand] = useState<Stand>({});
  const [blattNr, setBlattNr] = useState(() => Number(localStorage.getItem('wl_blatt') || 0) || 0);
  // rg (kaiscribe-wortlaut-alle-befunde-n1): erster Reiter „Alle Befunde“ = nur Text, übrige Reiter = nur Aussprache
  const [alle, setAlle] = useState<Alle | null>(null);
  const [reiter, setReiter] = useState(() => Number(localStorage.getItem('wl_reiter') || 0) || 0);     // 0 = „Alle Befunde“
  const [anzahl, setAnzahl] = useState(40);
  const [frage, setFrage] = useState('');                                   // Suchfeld über „Alle Befunde“
  const [textMeldung, setTextMeldung] = useState<{ key: string; text: string } | null>(null);
  const [aufnahmeKey, setAufnahmeKey] = useState<string | null>(null);
  const [aufnahmeSatz, setAufnahmeSatz] = useState<string | null>(null);   // ein einzelner Satz wird neu diktiert
  const [satzMeldung, setSatzMeldung] = useState<{ key: string; satz: string; text: string; soll: 'bleibt' | 'weg'; trotzdem: boolean } | null>(null);
  const [feld, setFeldStand] = useState<Feld | null>(null);                 // offenes Schreibfeld (höchstens eines)
  const [hoeren, setHoeren] = useState<Record<string, { nochmal: string[]; text: string }>>({});
  const feldRef = useRef<Feld | null>(null);
  const setFeld = (f: Feld | null) => { feldRef.current = f; setFeldStand(f); };
  const [rechnet, setRechnet] = useState<Set<string>>(new Set());
  const [naechste, setNaechste] = useState<string | null>(null);
  const [status, setStatus] = useState('');
  const [fehler, setFehler] = useState('');
  const [sttKey, setSttKey] = useState<SttSchluessel | null>(sttSchluessel);
  const [zeiten, setZeiten] = useState<Record<string, number>>({});
  const standRef = useRef<Stand>({});
  const letzteRef = useRef<string | null>(null);          // Zeile mit Ergebnis, noch nicht bestätigt (nächster Tipp bestätigt)
  const ketteRef = useRef<Record<string, Promise<unknown>>>({});
  const aufnahmeRef = useRef<Aufnahme | null>(null);
  const audioRef = useRef<{ ctx: AudioContext; stream: MediaStream; proc: ScriptProcessorNode } | null>(null);
  const zeilenEl = useRef<Record<string, HTMLDivElement | null>>({});

  const standSetzen = useCallback((key: string, s: Stand[string]) => {
    // Ref sofort mitziehen: „Bestätigen“ läuft in derselben Kette direkt nach dem Speichern (vor dem nächsten Zeichnen)
    standRef.current = { ...standRef.current, [key]: { ...(standRef.current[key] || {}), ...s } };
    setStand(alt => ({ ...alt, [key]: { ...(alt[key] || {}), ...s } }));
  }, []);

  // ── Anmeldung: Einmal-Code vom Reiter-Knopf, sonst Sitzung, sonst Formular ──
  const laden = useCallback(async () => {
    const j = await dienst.liste();
    setListe(j.liste);
    standRef.current = j.stand || {};
    setStand(j.stand || {});
    setKuerzel(j.kuerzel);
    setAngemeldet(true);
    const offen = Object.entries(j.stand || {}).filter(([, s]) => s.diktat && !s.bestaetigt && !s.pruefen?.length)
      .sort((a, b) => String(b[1].zeit || '').localeCompare(String(a[1].zeit || '')));
    letzteRef.current = offen.length && !j.alle ? offen[0][0] : null;
    setAlle(j.alle || null);
    if (j.alle) setAnzahl(ersteSeite(j.alle));
    if (j.stt_rest_s <= 0) setStatus('Übungs-Spracherkennung für heute aufgebraucht');
  }, []);

  useEffect(() => {
    const code = codeAusHash(window.location.hash);
    const t = sessionStorage.getItem('wl_token');
    (async () => {
      try {
        if (code) {
          history.replaceState(null, '', window.location.pathname);
          await dienst.codeAnmelden(code);
        } else if (t) {
          dienst.token = t;
        } else return;
        sessionStorage.setItem('wl_token', dienst.token);
        await laden();
      } catch (e) {
        sessionStorage.removeItem('wl_token');
        setFehler(fehlermeldung(e));
      }
    })();
  }, [laden]);

  useEffect(() => {   // Claude-Schlüssel für den Beschreibungs-Schritt wie die Übung aus Drive nachladen
    if (!sttKey) return;
    anthropicSchluesselNachladen(b => getSttToken(sttKey, undefined, b), localStorage).catch(() => undefined);
  }, [sttKey]);

  const anmelden = async () => {
    setFehler('');
    try {
      await dienst.anmelden(kuerzel, kennwort);
      localStorage.setItem('uebung_kuerzel', kuerzel);
      sessionStorage.setItem('wl_token', dienst.token);
      setKennwort('');
      await laden();
    } catch (e) { setFehler(fehlermeldung(e)); }
  };

  const zurUebung = async () => {
    let ziel = '/?uebung';
    try { const j = await dienst.code(); if (j.code) ziel += '&wechsel=' + encodeURIComponent(j.code); } catch { /* ohne Code */ }
    window.location.assign(ziel);
  };

  // ── Aufnahme (Mikrofon bleibt nach dem ersten Tippen offen → Start sofort) ──
  const audioBereit = async () => {
    if (audioRef.current) {
      if (audioRef.current.ctx.state === 'suspended') await audioRef.current.ctx.resume();
      return audioRef.current;
    }
    const stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false } });
    const K = window.AudioContext || (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext;
    const ctx = new K();
    const src = ctx.createMediaStreamSource(stream);
    const proc = ctx.createScriptProcessor(2048, 1, 1);
    src.connect(proc); proc.connect(ctx.destination);
    proc.onaudioprocess = e => {
      const a = aufnahmeRef.current;
      if (!a || a.fertig) return;
      const d = e.inputBuffer.getChannelData(0);
      a.puffer.anhaengen(a.resampler.push(d));
      const w = a.waechter.block(rmsVon(d), uhr());
      if (w === 'pause' || w === 'max') stoppenRef.current(a.key);
      else if (w === 'leer') abbrechenRef.current(a.key, 'Nichts gehört – nochmal antippen');
    };
    audioRef.current = { ctx, stream, proc };
    return audioRef.current;
  };

  const abbrechen = (key: string, meldung: string) => {
    const a = aufnahmeRef.current;
    if (!a || a.key !== key) return;
    a.fertig = true;
    aufnahmeRef.current = null;
    setAufnahmeKey(null);
    setAufnahmeSatz(null);
    setStatus(meldung);
  };
  const abbrechenRef = useRef(abbrechen);

  const bestaetigen = (key: string) => {
    const vorher = ketteRef.current[key] || Promise.resolve();
    ketteRef.current[key] = vorher.then(async () => {
      if (!standRef.current[key]?.diktat || standRef.current[key]?.bestaetigt) return;
      const j = await dienst.bestaetigen(key);
      standSetzen(key, j.ok ? { bestaetigt: true, pruefen: [] } : { pruefen: j.pruefen || [] });
    }).catch(e => setFehler('Bestätigen: ' + fehlermeldung(e)));
  };

  const blatt = (alle && !reiter ? null : liste?.blaetter[Math.min(alle ? reiter - 1 : blattNr, (liste?.blaetter.length || 1) - 1)]) || null;
  const zeilen = useMemo(() => new Map((liste?.blaetter || []).flatMap(b => b.zeilen).reverse().map(z => [z.key, z] as const)), [liste]);
  const geuebt = useMemo(() => new Set(alle?.geuebt || []), [alle]);
  const treffer = useMemo(() => (alle ? suchen(alle, zeilen, frage) : []), [alle, zeilen, frage]);
  const mehrZahl = useMemo(() => new Map(alle && !reiter ? treffer.slice(0, anzahl).map(k => [k, weitereBeschreibungen(alle, zeilen, k).length] as const) : []), [alle, zeilen, treffer, anzahl, reiter]);
  const nummer = useMemo(() => new Map((alle?.reihe || []).map((k, i) => [k, i + 1] as const)), [alle?.reihe]);

  const erkennen = async (z: Zeile | null, samples: Int16Array) => {
    void dienst.stt(Math.ceil(samples.length / 16000)).catch(() => undefined);
    const roh = (await transcribeFullAudioWithGoogle(wavFromInt16(samples), { sttKey: sttKey!, phrasen: sttPhrasen(PHRASEN, z ? zeilenHinweise(z) : [], true) })).trim();
    return { roh, diktat: applyMisheard(roh, FEHLHOER).trim() };
  };
  const zeileVon = (key: string) => liste?.blaetter.flatMap(b => b.zeilen).find(x => x.key === key);

  /** Erkanntes gegen die Zeile verstehen (Lautähnlichkeit im Dienst, sonst EIN KI-Aufruf); ohne Dienst gilt das Gehörte. */
  const verstehen = async (z: Zeile, diktat: string, satz = ''): Promise<Verstehen | null> => {
    try {
      const v = await dienst.verstehen(z.key, diktat, satz);
      if (!v.prompt) return v;
      const ki = kiAnbieterAusSpeicher();
      const t = await versucheAnthropic('gen', v.prompt, 'Du bist ein radiologischer Schreibassistent. Antworte nur mit JSON.',
        ki ? { ...ki, anbieter: 'anthropic' } : ki).catch(() => null);
      return t === null ? v : await dienst.verstehen(z.key, diktat, satz, t);
    } catch { return null; }
  };
  const paareVon = (v: Verstehen | null, ganz: string): { verstanden?: Paare } => (v?.paare.length ? { verstanden: { ganz, paare: v.paare } } : {});

  /** Eine Änderung in die Kette der Zeile hängen und den neuen Stand zeigen. */
  const inKette = (key: string, ruf: () => Promise<Geaendert>, danach?: (j: Geaendert) => void, beiFehler?: () => void) => {
    ketteRef.current[key] = (ketteRef.current[key] || Promise.resolve()).then(async () => {
      const j = await ruf();
      standSetzen(key, j.zeile);
      danach?.(j);
    }).catch(e => { beiFehler?.(); setFehler('Nicht gespeichert: ' + fehlermeldung(e)); });
  };

  /** „Alle Befunde“: eine Änderung am Text; erst die Antwort des Dienstes gilt. */
  const textRufen = (key: string, d: TextRuf) => {
    setFehler('');
    setTextMeldung(null);
    ketteRef.current[key] = (ketteRef.current[key] || Promise.resolve()).then(async () => {
      const j = await dienst.text(key, d);
      setAlle(a => a && { ...a, texte: { ...a.texte, [key]: j.text } });
      if (j.meldung) setTextMeldung({ key, text: j.meldung });
    }).catch(e => setFehler('Nicht gespeichert: ' + fehlermeldung(e)));
  };
  /** Gesprochenes: im ersten Reiter ein Satz Text, sonst nur die Aussprache (ohne Zeilen-Hinweise an die Erkennung, sonst hört sie sich selbst). */
  const gesprochen = async (key: string, samples: Int16Array, satz?: Ort) => {
    if (!sttKey) return;
    setRechnet(r => new Set(r).add(key));
    setStatus('… erkenne');
    try {
      const { diktat } = await erkennen(satz && satz.teil !== 'K' ? zeileVon(key) || null : null, samples);
      setStatus('');
      if (!diktat) { setStatus('Nichts erkannt – nochmal antippen'); return; }
      if (satz) {
        textRufen(key, textRuf(satz, diktat));
        return;
      }
      const j = await dienst.aussprache(key, { diktat });
      setAlle(a => a && { ...a, aussprache: { ...a.aussprache, [key]: j.aussprache }, geuebt: j.geuebt });
    } catch (e) { setStatus(''); setFehler(fehlermeldung(e)); }
    finally { setRechnet(r => { const n = new Set(r); n.delete(key); return n; }); }
  };

  /** Nur EIN Satz neu diktiert → nur dieser wird ersetzt. */
  const satzVerarbeiten = async (key: string, teil: Teil, alt: string, samples: Int16Array) => {
    const z = zeileVon(key);
    if (!z || !sttKey) return;
    setStatus('… erkenne');
    try {
      const { roh, diktat } = await erkennen(z, samples);
      if (!diktat) { setStatus('Nichts erkannt – Satz nochmal antippen'); return; }
      const v = await verstehen(z, diktat, alt);
      if (v?.nochmal.length) { setStatus(fehltText(v.nochmal) + ' – der Satz ist unverändert'); return; }
      const j = await dienst.satzNeu(key, teil, alt, v?.diktat || diktat, roh, paareVon(v, diktat));
      standSetzen(key, j.zeile);
      setStatus(j.meldung || hoerText(v));
    } catch (e) { setStatus(''); setFehler(fehlermeldung(e)); }
  };

  /** Zeilen-Diktat: Aufnahme (Ton) oder das schon Gehörte unverändert (text = „verstanden“ zurückgenommen). */
  const verarbeiten = async (key: string, samples: Int16Array | null, tStopp: number, text = '') => {
    const z = zeileVon(key);
    if (!z || (samples && !sttKey)) return;
    setRechnet(r => new Set(r).add(key));
    try {
      const { roh, diktat: gehoert } = samples ? await erkennen(z, samples) : { roh: text, diktat: text };
      if (!gehoert) { setStatus('Nichts erkannt – Zeile nochmal antippen'); return; }
      const v = samples && !z.wort ? await verstehen(z, gehoert) : null;
      const diktat = v?.diktat || gehoert;
      setHoeren(h => ({ ...h, [key]: { nochmal: v?.nochmal || [], text: hoerText(v) } }));
      let erg: KetteErgebnis;
      const antworten: Antworten = {};
      if (z.wort) {
        erg = { text: diktat, hinweise: wortGetroffen(z.befund, diktat) ? [] : ['Wort nicht wörtlich erkannt'], prompts: [], beschreibung: diktat, ergebnis: '', normal_weg: [] };
      } else {
        erg = await dienst.befund(key, diktat, antworten);
      }
      standSetzen(key, { diktat, beschreibung: erg.beschreibung, ergebnis: erg.ergebnis, normal_weg: erg.normal_weg, hinweise: erg.hinweise, bestaetigt: false,
        b: erg.b, e: erg.e, normal: erg.normal, fehlt: erg.fehlt, pruefen: [],
        verstanden: (v?.paare || []).map(([g, r]) => ({ gehoert: g, verstanden: r, ganz: gehoert, teil: '' as const, satz: '' })) });
      setZeiten(t => ({ ...t, [key]: (uhr() - tStopp) / 1000 }));
      setStatus('');
      if (erg.prompts.length) {   // Diagnose → Beschreibung (KI wie in der Übung/Ordi), Ergebnis davor schon sichtbar
        setStatus('Beschreibung zur Diagnose wird ergänzt …');
        const ki = kiAnbieterAusSpeicher();
        for (let runde = 0; runde < 2 && erg.prompts.length; runde++) {
          await Promise.all(erg.prompts.filter(p => !(p.id in antworten)).map(async p => {
            try {
              const t = await versucheAnthropic('gen', p.prompt, erg.system_beschreibung, ki ? { ...ki, anbieter: 'anthropic' } : ki);
              antworten[p.id] = t === null ? { ohne_ki: 'kein Anthropic' } : t;
            } catch (e) { antworten[p.id] = { ohne_ki: (e instanceof Error ? e.name : 'ki_fehler').slice(0, 40) }; }
          }));
          erg = await dienst.befund(key, diktat, antworten);
        }
        standSetzen(key, { beschreibung: erg.beschreibung, ergebnis: erg.ergebnis, normal_weg: erg.normal_weg, hinweise: erg.hinweise, b: erg.b, e: erg.e, normal: erg.normal });
        setStatus('');
      }
      const g = await dienst.speichern({ key, blatt: blatt?.name || '', roh, diktat, beschreibung: erg.beschreibung, ergebnis: erg.ergebnis,
        text: erg.text, normal_weg: erg.normal_weg, hinweise: erg.hinweise, fassung: erg.fassung, ms: Math.round(uhr() - tStopp),
        antworten, b: erg.b, e: erg.e, ...paareVon(v, gehoert) });
      standSetzen(key, { ...(g.zeile || {}), zeit: new Date().toISOString(), versuche: (standRef.current[key]?.versuche || 0) + 1 });
    } catch (e) {
      setFehler(fehlermeldung(e));
    } finally {
      setRechnet(r => { const n = new Set(r); n.delete(key); return n; });
    }
  };

  const stoppen = (key: string) => {
    const a = aufnahmeRef.current;
    if (!a || a.key !== key || a.fertig) return;
    a.fertig = true;
    aufnahmeRef.current = null;
    setAufnahmeKey(null);
    setAufnahmeSatz(null);
    const rest = a.resampler.flush();
    if (rest.length) a.puffer.anhaengen(rest);
    if (!a.waechter.hatteSprache) { setStatus('Nichts gehört – nochmal antippen'); return; }
    const samples = a.puffer.ansicht().slice();
    const t = uhr();
    if (alle) {
      const satz = a.satz;
      ketteRef.current[key] = (ketteRef.current[key] || Promise.resolve()).then(() => gesprochen(key, samples, satz));
      if (satz || !blatt) return;
      const n = naechsteUngeuebte(blatt, geuebt, key);
      setNaechste(n);
      return;
    }
    letzteRef.current = key;
    if (a.satz) {
      const { teil, alt } = a.satz;
      ketteRef.current[key] = (ketteRef.current[key] || Promise.resolve()).then(() => satzVerarbeiten(key, teil, alt, samples));
      return;
    }
    ketteRef.current[key] = (ketteRef.current[key] || Promise.resolve()).then(() => verarbeiten(key, samples, t));
    if (blatt) {
      const n = naechsteOffene(blatt, standRef.current, key, key);
      setNaechste(n);
      if (n) setTimeout(() => zeilenEl.current[n]?.scrollIntoView({ behavior: 'smooth', block: 'center' }), 50);
    }
  };
  const stoppenRef = useRef(stoppen);
  useEffect(() => { stoppenRef.current = stoppen; abbrechenRef.current = abbrechen; });

  /** Andere Zeile berührt: laufende Aufnahme fertig rechnen, die vorige Zeile gilt als bestätigt. */
  const vorigeAbschliessen = (key: string) => {
    const f = feldRef.current;            // offenes Schreibfeld nicht verlieren: Getipptes gilt, leer/unverändert = nur schließen
    if (f) { if (f.text.trim() && f.text.trim() !== f.vor) feldFertig(); else setFeld(null); }
    const laufend = aufnahmeRef.current;
    if (laufend) stoppen(laufend.key);
    const vorige = letzteRef.current;
    if (vorige && vorige !== key) bestaetigen(vorige);
    if (laufend && laufend.key !== key && laufend.key !== vorige) bestaetigen(laufend.key);
  };

  /** Normalsatz antippen: bleibt ↔ fällt weg. Keine Aufnahme, keine Bestätigung dieser Zeile. */
  const umschalten = (z: Zeile, satz: string, weg: boolean, trotzdem = false) => {
    setFehler('');
    setSatzMeldung(null);
    vorigeAbschliessen(z.key);
    letzteRef.current = z.key;
    standSetzen(z.key, umgeschaltet(standRef.current[z.key] || {}, satz));
    const soll = weg ? 'bleibt' : 'weg';
    inKette(z.key, () => dienst.umschalten(z.key, satz, soll, trotzdem),
      j => { if (j.meldung) setSatzMeldung({ key: z.key, satz, text: j.meldung, soll, trotzdem: !!j.trotzdem }); },
      () => standSetzen(z.key, umgeschaltet(standRef.current[z.key] || {}, satz)));
  };

  /** ✎ Schreibfeld an Ort und Stelle öffnen, mit dem Satz vorbelegt. */
  const schreiben = (z: Zeile, o: Ort, vor: string) => {
    setFehler('');
    setSatzMeldung(null);
    vorigeAbschliessen(z.key);
    if (!alle) letzteRef.current = z.key;
    setFeld({ ...o, key: z.key, vor, text: vor });
  };
  /** Enter/„Fertig“: der Text gilt genau so; leer = Satz fällt weg. */
  const feldFertig = () => {
    const f = feldRef.current;
    if (!f) return;
    setFeld(null);
    const neu = f.text.trim();
    if (!neu && !f.alt) return;
    if (alle) {
      if (neu !== f.vor) textRufen(f.key, textRuf(f, neu, true));
      return;
    }
    if (neu === f.vor) {                  // unverändert: ein weggefallener Normalsatz soll damit stehen bleiben
      if (f.teil === 'N' && standRef.current[f.key]?.normal?.find(n => n.satz === f.alt)?.weg) inKette(f.key, () => dienst.umschalten(f.key, f.alt, 'bleibt', true));
      return;
    }
    inKette(f.key, () => dienst.satzSchreiben(f.key, f.teil, f.alt, neu));
  };
  const zurueck = (z: Zeile) => {
    setFehler('');
    setSatzMeldung(null);
    setFeld(null);
    vorigeAbschliessen(z.key);
    letzteRef.current = z.key;
    setHoeren(h => ({ ...h, [z.key]: { nochmal: [], text: '' } }));
    inKette(z.key, () => dienst.zurueck(z.key));
  };
  /** „gehört → verstanden“ antippen: das Gehörte gilt doch. */
  const dochGehoert = (z: Zeile, v: Verstanden) => {
    setFehler('');
    setSatzMeldung(null);
    vorigeAbschliessen(z.key);
    letzteRef.current = z.key;
    const teil = v.teil;
    if (teil) inKette(z.key, () => dienst.satzNeu(z.key, teil, v.satz, v.ganz, v.ganz, { ohne_verstehen: true }));
    else ketteRef.current[z.key] = (ketteRef.current[z.key] || Promise.resolve()).then(() => verarbeiten(z.key, null, uhr(), v.ganz));
  };

  const tippen = async (z: Zeile, satz?: Ort) => {
    setFehler('');
    setSatzMeldung(null);
    const laufend = aufnahmeRef.current;
    if (laufend && laufend.key === z.key && (!satz || (laufend.satz && ortId(laufend.satz) === ortId(satz)))) { stoppen(z.key); return; }
    vorigeAbschliessen(z.key);
    if (!sttKey) { setFehler('Spracherkennungs-Schlüssel fehlt – oben „Schlüssel-Datei wählen“'); return; }
    try {
      await audioBereit();
    } catch (e) { setFehler('Mikrofon: ' + fehlermeldung(e)); return; }
    aufnahmeRef.current = { key: z.key, puffer: new Int16Puffer(), resampler: new Resampler16k(audioRef.current!.ctx.sampleRate),
      waechter: new PausenWaechter(), t0: uhr(), fertig: false, satz };
    if (satz) setAufnahmeSatz(satzId(z.key, satz)); else setAufnahmeKey(z.key);
    setNaechste(null);
    setStatus(satz?.teil === 'K' ? '● Kommentar an Hermes – sprechen; kurze Pause oder Tippen beendet' : satz ? '● Diesen Satz neu sprechen; kurze Pause oder Tippen beendet' : '● Aufnahme – sprechen; kurze Pause oder Tippen beendet');
  };

  useEffect(() => () => { audioRef.current?.stream.getTracks().forEach(t => t.stop()); void audioRef.current?.ctx.close(); }, []);

  // Taten der rg-Zeilen: gleichbleibendes Objekt, damit beim Tippen/Sprechen nur die betroffene Zeile neu gezeichnet wird
  const tatenRef = useRef<Taten | null>(null);
  useEffect(() => {
    tatenRef.current = {
      passt: z => { vorigeAbschliessen(z.key); textRufen(z.key, { was: 'passt' }); },
      zurueck: z => { setFeld(null); vorigeAbschliessen(z.key); textRufen(z.key, { was: 'zurueck' }); },
      rufen: (z, d) => { vorigeAbschliessen(z.key); textRufen(z.key, d); },
      weitere: key => (alle ? weitereBeschreibungen(alle, zeilen, key) : []),
      vorschau: (key, grad, seite) => dienst.vorschau(key, grad, seite).catch(() => null),
      sprechen: (z, o) => void tippen(z, o),
      schreiben: (z, o, vor) => schreiben(z, o, vor),
      tippen: text => { if (feldRef.current) setFeld({ ...feldRef.current, text }); },
      fertig: () => feldFertig(), schliessen: () => setFeld(null),
      ueben: z => void tippen(z),
      entlernen: (z, gehoert) => {
        setFehler('');
        dienst.aussprache(z.key, { entlernen: gehoert }).then(j => setAlle(a => a && { ...a, aussprache: { ...a.aussprache, [z.key]: j.aussprache }, geuebt: j.geuebt }))
          .catch(e => setFehler('Nicht gespeichert: ' + fehlermeldung(e)));
      },
    };
  });
  const [taten] = useState<Taten>(() => ({
    passt: z => tatenRef.current!.passt(z), zurueck: z => tatenRef.current!.zurueck(z), rufen: (z, d) => tatenRef.current!.rufen(z, d),
    weitere: k => tatenRef.current?.weitere(k) || [], vorschau: (k, g, s) => tatenRef.current!.vorschau(k, g, s),
    sprechen: (z, o) => tatenRef.current!.sprechen(z, o), schreiben: (z, o, v) => tatenRef.current!.schreiben(z, o, v),
    tippen: t => tatenRef.current!.tippen(t), fertig: () => tatenRef.current!.fertig(), schliessen: () => tatenRef.current!.schliessen(),
    ueben: z => tatenRef.current!.ueben(z), entlernen: (z, g) => tatenRef.current!.entlernen(z, g),
  }));
  useEffect(() => {        // beim Öffnen zur ersten offenen Zeile, auch nach einer Pause von Tagen
    if (!alle || reiter) return;
    const k = alle.reihe.find(x => alle.texte[x] && !alle.texte[x].bestaetigt);
    if (k && k !== alle.reihe[0]) document.querySelector(`[data-key="${CSS.escape(k)}"]`)?.scrollIntoView({ block: 'center' });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [!alle, reiter]);
  useEffect(() => { if (alle && naechste) document.querySelector(`[data-key="${CSS.escape(naechste)}"]`)?.scrollIntoView({ behavior: 'smooth', block: 'center' }); }, [naechste, !alle]); // eslint-disable-line react-hooks/exhaustive-deps

  const fp = alle ? (reiter ? geuebtFortschritt([...zeilen.values()], geuebt) : textFortschritt(alle)) : fortschritt(liste, stand);
  /** Schreibfeld statt des Satzes. */
  const feldZeile = (f: Feld) => (
    <div className="wl-feld" data-teil={f.teil}>
      <textarea autoFocus aria-label="Satz schreiben" value={f.text} rows={Math.max(2, Math.ceil(f.text.length / 38))} maxLength={400} enterKeyHint="done"
        onFocus={ev => ev.target.setSelectionRange(ev.target.value.length, ev.target.value.length)}
        onChange={ev => setFeld({ ...f, text: ev.target.value.replace(/\n+/g, ' ') })}
        onKeyDown={ev => {
          if (ev.key === 'Enter' && !ev.nativeEvent.isComposing) { ev.preventDefault(); feldFertig(); }
          if (ev.key === 'Escape') { ev.preventDefault(); setFeld(null); }
        }} />
      <button type="button" className="wl-knopf wl-fertig" onClick={feldFertig}>Fertig</button>
      <button type="button" className="wl-knopf" onClick={() => setFeld(null)}>Abbrechen</button>
    </div>
  );
  const feldOffen = (z: Zeile, teil: Teil, alt: string) => (feld?.key === z.key && feld.teil === teil && feld.alt === alt ? feld : null);
  /** Die zwei kleinen Knöpfe am Satz. */
  const knoepfe = (z: Zeile, teil: Teil, alt: string, vor: string) => {
    const an = aufnahmeSatz === satzId(z.key, { teil, alt });
    return (
      <>
        <button type="button" className="wl-knopf wl-sprechen" aria-label={an ? 'Aufnahme beenden' : 'Satz sprechen'} title="sprechen" onClick={() => void tippen(z, { teil, alt })}>{an ? '●' : '🎤'}</button>
        <button type="button" className="wl-knopf wl-schreiben" aria-label="Satz schreiben" title="schreiben" onClick={() => schreiben(z, { teil, alt }, vor)}>✎</button>
      </>
    );
  };
  const satzKlasse = (z: Zeile, teil: Teil, alt: string) => `wl-satz${aufnahmeSatz === satzId(z.key, { teil, alt }) ? ' wl-satz-an' : ''}`;
  /** Beschreibung/Ergebnis satzweise, darunter „+ Satz“. */
  const saetze = (z: Zeile, teil: 'B' | 'E', liste_: string[]) => (
    <>
      <div className="wl-lbl">{teil === 'B' ? 'Beschreibung' : 'Ergebnis'}</div>
      {liste_.map((satz, i) => {
        const f = feldOffen(z, teil, satz);
        return f ? <Fragment key={i}>{feldZeile(f)}</Fragment> : (
          <div key={i} className={satzKlasse(z, teil, satz)} data-teil={teil}>
            <button type="button" className="wl-text" onClick={() => void tippen(z, { teil, alt: satz })}><span>{satz}</span></button>
            {knoepfe(z, teil, satz, satz)}
          </div>
        );
      })}
      {feldOffen(z, teil, '') ? feldZeile(feld!) : (
        <div className={satzKlasse(z, teil, '') + ' wl-plus'} data-plus={teil}>
          <button type="button" className="wl-text" onClick={() => schreiben(z, { teil, alt: '' }, '')}><span>+ Satz</span></button>
          {knoepfe(z, teil, '', '')}
        </div>
      )}
    </>
  );
  const normalsatz = (z: Zeile, n: Normalsatz) => {
    const f = feldOffen(z, 'N', n.satz);
    if (f) return <Fragment key={n.satz}>{feldZeile(f)}</Fragment>;
    const m = satzMeldung?.key === z.key && satzMeldung.satz === n.satz ? satzMeldung : null;
    const text = !n.weg ? n.neu || n.als || n.satz : n.satz;
    return (
      <div key={n.satz} className={`${satzKlasse(z, 'N', n.satz)} wl-normal${n.weg ? ' wl-weg' : ''}`} data-weg={n.weg ? '1' : '0'} data-teil="N">
        <button type="button" className="wl-text" aria-pressed={!n.weg} onClick={() => umschalten(z, n.satz, n.weg)}>
          <span>{text}</span>
          <small>{m ? m.text : n.weg ? 'fällt weg' : n.neu ? 'dein Satz' : 'bleibt'}</small>
        </button>
        {knoepfe(z, 'N', n.satz, text)}
        {m?.trotzdem && (
          <button type="button" className="wl-knopf wl-trotzdem" onClick={() => umschalten(z, n.satz, m.soll === 'bleibt', true)}>
            {m.soll === 'bleibt' ? 'trotzdem behalten' : 'trotzdem weg'}</button>
        )}
      </div>
    );
  };

  const reiterWaehlen = (i: number) => {
    vorigeAbschliessen('');
    setReiter(i); localStorage.setItem('wl_reiter', String(i));
    setNaechste(null); setTextMeldung(null);
    window.scrollTo(0, 0);
  };

  if (!angemeldet) {
    return (
      <div className="wl">
        <div className="wl-balken">{BALKEN}</div>
        <div className="wl-anmelden">
          <h1>Wortlautliste</h1>
          <p>Anmeldung wie in der KaiScribe-Übung.</p>
          <div className="wl-kuerzel">
            {['rg', 'kp'].map(k => <button key={k} className={k === kuerzel ? 'an' : ''} onClick={() => setKuerzel(k)}>{k}</button>)}
          </div>
          <input type="password" placeholder="Kennwort" value={kennwort} autoComplete="current-password"
            onChange={e => setKennwort(e.target.value)} onKeyDown={e => { if (e.key === 'Enter') void anmelden(); }} />
          <button className="wl-gross" onClick={() => void anmelden()}>Anmelden</button>
          {fehler && <div className="wl-fehler">{fehler}</div>}
          <a href="/?uebung">← zu den Übungsfällen</a>
        </div>
      </div>
    );
  }

  return (
    <div className="wl">
      <div className="wl-kopf">
        <div className="wl-balken">{BALKEN}</div>
        <div className="wl-zeile1">
          <button className="wl-link" onClick={() => void zurUebung()}>← Übungsfälle</button>
          <b>Wortlautliste</b>
          <span className="wl-fp" data-testid="fortschritt">{fp.erledigt} von {fp.gesamt} {alle && reiter ? 'geübt' : 'erledigt'} · {kuerzel}</span>
          {!sttKey && (
            <label className="wl-schluessel">Schlüssel-Datei wählen
              <input type="file" accept=".json,.b64,.txt,application/json" onChange={async e => {
                const f = e.target.files?.[0];
                if (f && schluesselDateiLesen(await f.text())) { setSttKey(sttSchluessel()); setFehler(''); } else setFehler('Schlüssel nicht erkannt');
              }} />
            </label>
          )}
        </div>
        <div className="wl-reiter" role="tablist">
          {alle && (
            <button role="tab" aria-selected={!reiter} className={reiter ? '' : 'an'} onClick={() => reiterWaehlen(0)}>
              Alle Befunde <small>{textFortschritt(alle).erledigt}/{textFortschritt(alle).gesamt}</small></button>
          )}
          {liste?.blaetter.map((b, i) => {
            const bf = alle ? geuebtFortschritt(b.zeilen, geuebt) : blattFortschritt(b, stand);
            return (
              <button key={b.name} role="tab" aria-selected={b === blatt} className={b === blatt ? 'an' : bf.erledigt === bf.gesamt ? 'fertig' : ''}
                onClick={() => { if (alle) { reiterWaehlen(i + 1); return; } setBlattNr(i); localStorage.setItem('wl_blatt', String(i)); setNaechste(null); window.scrollTo(0, 0); }}>
                {b.name} <small>{bf.erledigt}/{bf.gesamt}</small>
              </button>
            );
          })}
        </div>
        {alle && !reiter && (
          <div className="wl-suche">
            <input type="search" aria-label="Suchen" placeholder="Suchen, z. B. Symphyse" value={frage} onChange={e => { setFrage(e.target.value); window.scrollTo(0, 0); }} />
            {frage.trim() && <span data-testid="suchzahl">{treffer.length} {treffer.length === 1 ? 'Zeile' : 'Zeilen'}</span>}
          </div>
        )}
        <div className="wl-hilfe">{!alle ? 'Zeile antippen und sprechen. An jedem Satz: 🎤 neu sprechen · ✎ schreiben (leer = fällt weg).'
          : reiter ? 'Nur Aussprache: Zeile antippen und sprechen. Falsch Gehörtes wird sofort gelernt, der Text bleibt.'
            : 'Text je Befund: „Passt“ oder Satz ändern (🎤 sprechen · ✎ schreiben, leer = fällt weg). Gilt danach im Übungsdiktat.'}</div>
        {(status || fehler) && <div className={fehler ? 'wl-status wl-fehler' : 'wl-status'} data-testid="status">{fehler || status}</div>}
      </div>
      <div className="wl-tabelle" data-testid="tabelle">
        {alle && !reiter && treffer.length === 0 && <div className="wl-hinweis">Nichts gefunden</div>}
        {alle && !reiter && treffer.slice(0, anzahl).map(k => {
          const z = zeilen.get(k), t = alle.texte[k];
          return z && t && <TextZeile key={k} z={z} t={t} nr={nummer.get(k) || 0} anzahlWeitere={mehrZahl.get(k) || 0} taten={taten} meldung={textMeldung?.key === k ? textMeldung.text : ''}
            an={aufnahmeSatz?.startsWith(k + '|') ? aufnahmeSatz.slice(k.length + 1) : null}
            offen={feld?.key === k ? feld : null} />;
        })}
        {alle && !reiter && anzahl < treffer.length && <Mehr mehr={() => setAnzahl(n => n + 40)} />}
        {alle && blatt?.zeilen.map(z => (
          <AusspracheZeile key={blatt.name + z.z} z={z} t={alle.texte[z.key]} a={alle.aussprache[z.key]} geuebt={geuebt.has(z.key)} taten={taten}
            naechste={naechste === z.key} art={aufnahmeKey === z.key ? 'aufnahme' : rechnet.has(z.key) ? 'rechnet' : ''} />
        ))}
        {!alle && blatt?.zeilen.map(z => {
          const s = stand[z.key];
          const hoer = hoeren[z.key];
          const fehltHier = fehltText(s?.fehlt, hoer?.nochmal);
          const art = zeilenArt(z.key, stand, aufnahmeKey, rechnet);
          return (
            <div key={blatt.name + z.z} ref={el => { zeilenEl.current[z.key] = el; }} role="button" tabIndex={0}
              data-key={z.key} data-art={art}
              className={`wl-z wl-${art}${naechste === z.key ? ' wl-naechste' : ''}`}
              onClick={() => void tippen(z)} onKeyDown={e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); void tippen(z); } }}>
              <div className="wl-nr">{z.nr}</div>
              <div className="wl-was">
                <div className="wl-befund">{z.struktur && z.struktur !== 'allgemein' ? <span className="wl-struktur">{z.struktur} · </span> : null}<b>{z.befund}</b>
                  {z.grad && z.grad !== '–' && !/[<⟨{]/.test(z.grad) && z.grad !== 'laut Diktat' ? <span className="wl-grad"> {z.grad}</span> : null}{z.schwierig ? <span className="wl-warn" title="Originale uneinheitlich"> ⚠</span> : null}
                  {z.n ? <span className="wl-n"> · {z.n}×</span> : null}</div>
                <div className="wl-vorschlag">{sagText(z)}</div>
              </div>
              <div className="wl-erg">
                {art === 'aufnahme' && <div className="wl-rec">● Aufnahme …</div>}
                {art === 'rechnet' && !s?.diktat && <div className="wl-rech">… erkenne</div>}
                {s?.diktat && (
                  <>
                    <div className="wl-diktat">„{s.diktat}“</div>
                    {verstandenGruppen(s.verstanden).map(v => (
                      <button key={`${v.teil}|${v.satz}|${v.ganz}`} type="button" className="wl-verstanden" data-testid="verstanden"
                        onClick={ev => { ev.stopPropagation(); dochGehoert(z, v); }} onKeyDown={ev => ev.stopPropagation()}>
                        <span>{v.text}</span><small>stimmt nicht? antippen</small>
                      </button>
                    ))}
                    {fehltHier && <div className="wl-fehlt" data-testid="fehlt">{fehltHier}</div>}
                    {hoer?.text && <div className="wl-hinweis" data-testid="hoeren">{hoer.text}</div>}
                    {!!s.pruefen?.length && !s.bestaetigt && (
                      <div className="wl-fehlt wl-pruefen" data-testid="pruefen" onClick={ev => ev.stopPropagation()} onKeyDown={ev => ev.stopPropagation()}>
                        <span>Bitte ansehen: {s.pruefen.join(' · ')}</span>
                        <button type="button" className="wl-knopf" onClick={() => bestaetigen(z.key)}>Passt so</button>
                      </div>
                    )}
                    {!z.wort && (
                      <div className="wl-aendern" onClick={ev => ev.stopPropagation()} onKeyDown={ev => ev.stopPropagation()}>
                        {saetze(z, 'B', s.b || [])}
                        {saetze(z, 'E', s.e || [])}
                        {!!(s.normal || []).length && <div className="wl-lbl">Normalsätze</div>}
                        {(s.normal || []).map(n => normalsatz(z, n))}
                        {s.zurueck && <button type="button" className="wl-knopf wl-zurueck" onClick={() => zurueck(z)}>↶ Zurück</button>}
                      </div>
                    )}
                    {s.hinweise && s.hinweise.length > 0 && <div className="wl-hinweis">{s.hinweise.join(' · ')}</div>}
                    {zeiten[z.key] !== undefined && <div className="wl-zeit">{zeiten[z.key].toFixed(1)} s</div>}
                  </>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
