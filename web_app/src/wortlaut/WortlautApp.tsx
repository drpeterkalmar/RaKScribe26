// Reiter „Wortlautliste“ (kaiscribe-wortlaut-training-n1, Georg Riegler 20.12.2026): die bestehende Wortlautliste als
// Tabelle (Blatt-Reiter oben, Zeilen = Gruppen) – Zeile antippen → Aufnahme läuft sofort → Pause/erneutes Tippen stoppt →
// Beschreibung + Ergebnis erscheinen in der Zeile. Nächste Zeile antippen = vorige bestätigt. Keine Menüs, keine Dialoge.
// Ändern (kaiscribe-wortlaut-antippen-n1): Normalsatz antippen = bleibt ↔ fällt weg; Satz antippen = nur diesen neu diktieren.
// Gleiche Spracherkennung (chirp_3 EU, Fehlhör-Liste) und Befund-Kette (nur_befund der live-Fassung im Übungsdienst) wie
// die Übung/Ordi. Eigenständig: nichts hier wird von der RH-Übung importiert außer der harten Sperre.
import { useCallback, useEffect, useRef, useState } from 'react';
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
  WortlautDienst, codeAusHash, sagText, fehltText, umgeschaltet, type Teil, type Liste, type Stand, type Zeile, type Antworten, type KetteErgebnis,
} from './wortlaut.ts';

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
  satz?: { teil: Teil; alt: string } };
const satzId = (key: string, teil: Teil, alt: string): string => `${key}|${teil}|${alt}`;

export default function WortlautApp() {
  const [angemeldet, setAngemeldet] = useState(false);
  const [kuerzel, setKuerzel] = useState(() => localStorage.getItem('uebung_kuerzel') || 'rg');
  const [kennwort, setKennwort] = useState('');
  const [liste, setListe] = useState<Liste | null>(null);
  const [stand, setStand] = useState<Stand>({});
  const [blattNr, setBlattNr] = useState(() => Number(localStorage.getItem('wl_blatt') || 0) || 0);
  const [aufnahmeKey, setAufnahmeKey] = useState<string | null>(null);
  const [aufnahmeSatz, setAufnahmeSatz] = useState<string | null>(null);   // ein einzelner Satz wird neu diktiert
  const [satzMeldung, setSatzMeldung] = useState<{ key: string; satz: string; text: string } | null>(null);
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
    const offen = Object.entries(j.stand || {}).filter(([, s]) => s.diktat && !s.bestaetigt)
      .sort((a, b) => String(b[1].zeit || '').localeCompare(String(a[1].zeit || '')));
    letzteRef.current = offen.length ? offen[0][0] : null;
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
      await dienst.bestaetigen(key);
      standSetzen(key, { bestaetigt: true });
    }).catch(e => setFehler('Bestätigen: ' + fehlermeldung(e)));
  };

  const blatt = liste?.blaetter[Math.min(blattNr, (liste?.blaetter.length || 1) - 1)] || null;

  const erkennen = async (z: Zeile, samples: Int16Array) => {
    void dienst.stt(Math.ceil(samples.length / 16000)).catch(() => undefined);
    const roh = (await transcribeFullAudioWithGoogle(wavFromInt16(samples), { sttKey: sttKey!, phrasen: sttPhrasen(PHRASEN, zeilenHinweise(z), true) })).trim();
    return { roh, diktat: applyMisheard(roh, FEHLHOER).trim() };
  };
  const zeileVon = (key: string) => liste?.blaetter.flatMap(b => b.zeilen).find(x => x.key === key);

  /** Nur EIN Satz neu diktiert → nur dieser wird ersetzt. */
  const satzVerarbeiten = async (key: string, teil: Teil, alt: string, samples: Int16Array) => {
    const z = zeileVon(key);
    if (!z || !sttKey) return;
    setStatus('… erkenne');
    try {
      const { roh, diktat } = await erkennen(z, samples);
      if (!diktat) { setStatus('Nichts erkannt – Satz nochmal antippen'); return; }
      const j = await dienst.satzNeu(key, teil, alt, diktat, roh);
      standSetzen(key, j.zeile);
      setStatus('');
    } catch (e) { setStatus(''); setFehler(fehlermeldung(e)); }
  };

  const verarbeiten = async (key: string, samples: Int16Array, tStopp: number) => {
    const z = zeileVon(key);
    if (!z || !sttKey) return;
    setRechnet(r => new Set(r).add(key));
    try {
      const { roh, diktat } = await erkennen(z, samples);
      if (!diktat) { setStatus('Nichts erkannt – Zeile nochmal antippen'); return; }
      let erg: KetteErgebnis;
      const antworten: Antworten = {};
      if (z.wort) {
        erg = { text: diktat, hinweise: wortGetroffen(z.befund, diktat) ? [] : ['Wort nicht wörtlich erkannt'], prompts: [], beschreibung: diktat, ergebnis: '', normal_weg: [] };
      } else {
        erg = await dienst.befund(key, diktat, antworten);
      }
      standSetzen(key, { diktat, beschreibung: erg.beschreibung, ergebnis: erg.ergebnis, normal_weg: erg.normal_weg, hinweise: erg.hinweise, bestaetigt: false,
        b: erg.b, e: erg.e, normal: erg.normal, fehlt: erg.fehlt });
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
        antworten, b: erg.b, e: erg.e });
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
    const laufend = aufnahmeRef.current;
    if (laufend) stoppen(laufend.key);
    const vorige = letzteRef.current;
    if (vorige && vorige !== key) bestaetigen(vorige);
    if (laufend && laufend.key !== key && laufend.key !== vorige) bestaetigen(laufend.key);
  };

  /** Normalsatz antippen: bleibt ↔ fällt weg. Keine Aufnahme, keine Bestätigung dieser Zeile. */
  const umschalten = (z: Zeile, satz: string, weg: boolean) => {
    setFehler('');
    setSatzMeldung(null);
    vorigeAbschliessen(z.key);
    letzteRef.current = z.key;
    standSetzen(z.key, umgeschaltet(standRef.current[z.key] || {}, satz));
    ketteRef.current[z.key] = (ketteRef.current[z.key] || Promise.resolve()).then(async () => {
      const j = await dienst.umschalten(z.key, satz, weg ? 'bleibt' : 'weg');
      standSetzen(z.key, j.zeile);
      if (j.meldung) setSatzMeldung({ key: z.key, satz, text: j.meldung });
    }).catch(e => { standSetzen(z.key, umgeschaltet(standRef.current[z.key] || {}, satz)); setFehler('Nicht gespeichert: ' + fehlermeldung(e)); });
  };

  const tippen = async (z: Zeile, satz?: { teil: Teil; alt: string }) => {
    setFehler('');
    setSatzMeldung(null);
    const laufend = aufnahmeRef.current;
    if (laufend && laufend.key === z.key && (!satz || (laufend.satz?.teil === satz.teil && laufend.satz.alt === satz.alt))) { stoppen(z.key); return; }
    vorigeAbschliessen(z.key);
    if (!sttKey) { setFehler('Spracherkennungs-Schlüssel fehlt – oben „Schlüssel-Datei wählen“'); return; }
    try {
      await audioBereit();
    } catch (e) { setFehler('Mikrofon: ' + fehlermeldung(e)); return; }
    aufnahmeRef.current = { key: z.key, puffer: new Int16Puffer(), resampler: new Resampler16k(audioRef.current!.ctx.sampleRate),
      waechter: new PausenWaechter(), t0: uhr(), fertig: false, satz };
    if (satz) setAufnahmeSatz(satzId(z.key, satz.teil, satz.alt)); else setAufnahmeKey(z.key);
    setNaechste(null);
    setStatus(satz ? '● Diesen Satz neu sprechen; kurze Pause oder Tippen beendet' : '● Aufnahme – sprechen; kurze Pause oder Tippen beendet');
  };

  useEffect(() => () => { audioRef.current?.stream.getTracks().forEach(t => t.stop()); void audioRef.current?.ctx.close(); }, []);

  const fp = fortschritt(liste, stand);
  /** Beschreibung/Ergebnis satzweise: jeder Satz ist antippbar. */
  const saetze = (z: Zeile, teil: Teil, liste_: string[]) => liste_.map((satz, i) => {
    const an = aufnahmeSatz === satzId(z.key, teil, satz);
    return (
      <button key={i} type="button" className={`wl-satz${an ? ' wl-satz-an' : ''}`} data-teil={teil} onClick={() => void tippen(z, { teil, alt: satz })}>
        <span>{satz}</span><small>{an ? '● sprechen' : 'neu sprechen'}</small>
      </button>
    );
  });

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
          <span className="wl-fp" data-testid="fortschritt">{fp.erledigt} von {fp.gesamt} erledigt · {kuerzel}</span>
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
          {liste?.blaetter.map((b, i) => {
            const bf = blattFortschritt(b, stand);
            return (
              <button key={b.name} role="tab" aria-selected={b === blatt} className={b === blatt ? 'an' : bf.erledigt === bf.gesamt ? 'fertig' : ''}
                onClick={() => { setBlattNr(i); localStorage.setItem('wl_blatt', String(i)); setNaechste(null); window.scrollTo(0, 0); }}>
                {b.name} <small>{bf.erledigt}/{bf.gesamt}</small>
              </button>
            );
          })}
        </div>
        <div className="wl-hilfe">Zeile antippen und sprechen. Passt etwas nicht: den Satz antippen.</div>
        {(status || fehler) && <div className={fehler ? 'wl-status wl-fehler' : 'wl-status'} data-testid="status">{fehler || status}</div>}
      </div>
      <div className="wl-tabelle" data-testid="tabelle">
        {blatt?.zeilen.map(z => {
          const s = stand[z.key];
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
                    {fehltText(s.fehlt) && <div className="wl-fehlt" data-testid="fehlt">{fehltText(s.fehlt)}</div>}
                    {!z.wort && (
                      <div className="wl-aendern" onClick={ev => ev.stopPropagation()} onKeyDown={ev => ev.stopPropagation()}>
                        {!!(s.b || []).length && <div className="wl-lbl">Beschreibung</div>}
                        {saetze(z, 'B', s.b || [])}
                        {!!(s.e || []).length && <div className="wl-lbl">Ergebnis</div>}
                        {saetze(z, 'E', s.e || [])}
                        {!!(s.normal || []).length && <div className="wl-lbl">Normalsätze</div>}
                        {(s.normal || []).map(n => (
                          <button key={n.satz} type="button" className={`wl-satz wl-normal${n.weg ? ' wl-weg' : ''}`} data-weg={n.weg ? '1' : '0'}
                            aria-pressed={!n.weg} onClick={() => umschalten(z, n.satz, n.weg)}>
                            <span>{!n.weg && n.als ? n.als : n.satz}</span>
                            <small>{satzMeldung?.key === z.key && satzMeldung.satz === n.satz ? satzMeldung.text : n.weg ? 'fällt weg' : 'bleibt'}</small>
                          </button>
                        ))}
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
