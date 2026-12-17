// KaiScribe Kompakt in der Web-App – Testumgebung fürs Handy (kaiscribe-kompakt-handy-n1, Peter 05.12.2026).
// Optik wie die EXE-Kompaktansicht (source_code/RaKScribe.py _kp_*): hell, ruhig, kleine Schrift, Kopfzeile
// „Test N · Untersuchung“ + Lämpchen, EIN Befundfeld, vier Knöpfe Übernehmen · Neu strukturieren · Zurück · ⋯, rote
// „⚠ Prüfen“-Zeilen, BI-RADS/ACR-Leiste nur bei Mammo, keine Popups. Am Handy: großer runder Aufnahme-Knopf.
// Logik: src/kompakt.ts (≡ source_code/kompakt.py), Testfälle: src/kompakt_faelle.json (synthetisch, EXE-Vorbefüllung).
// „Übernehmen“ schreibt nirgendwohin (Testmodus): Zwischenablage + Hinweis in der Fußleiste.
import React, { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react';
import { Mic, Square, LoaderCircle } from 'lucide-react';
import faelleData from './kompakt_faelle.json';
import { FARBEN, einfuegungenAnwenden, lampe, lampeText, pruefzeilen, senfFuer, senfNachtrag, senfSchluessel,
  vorschlagFuer, wertSetzen, werteLesen, zustaendeFuer, SENF_SPAETER_MS, type Art, type Schalter, type Testfall } from './kompakt.ts';

const FAELLE: Testfall[] = (faelleData as unknown as { faelle: Testfall[] }).faelle;
export type KpStatus = 'ready' | 'recording' | 'paused' | 'processing' | 'copied';
const BESTAETIGEN_MS = 15000;   // zweites „Übernehmen“ trotz Prüfzeile (wie EXE KP_BESTAETIGEN_S)
const RUECKMELDUNG_AN = 'hermes@roentgen-am-kai.at';
const RUECKMELDUNG_BETREFF = 'KaiScribe Kompakt Handy-Test';

type Props = {
  version: string; keysReady: boolean; status: KpStatus; statusText: string;
  text: string; tippen: (t: string) => void;
  editorRef: React.RefObject<HTMLTextAreaElement | null>; pegelRef: React.RefObject<HTMLDivElement | null>;
  vorschlagSetzen: (t: string, neuerFall: boolean) => void;   // KaiScribe-Stand (Ziel von „Zurück“), Rückgängig-fähig
  feldSetzen: (t: string) => void;                            // KaiScribe-Schritt (Senf-Nachtrag, Leiste), Rückgängig-fähig
  aufnahme: (ziel: [number, number] | null) => void;
  umbauen: () => void; zurueck: () => void; leeren: () => void; rueckgaengig: () => boolean;
  kopieren: (t: string) => Promise<boolean>;
  vollansicht: () => void; schluessel: () => void;
  umbauNachDiktat: boolean; setUmbauNachDiktat: (an: boolean) => void;
};

const uhrzeit = () => new Date().toLocaleTimeString('de-AT', { hour: '2-digit', minute: '2-digit' });
// Meldungen der Web-Kette in Handy-Sprache (Strg+Z/EOL gibt es am Handy nicht)
const handy = (t: string) => (t || '').replace(/Strg\+Z( noch einmal)?/g, '⋯ → Rückgängig').replace(/\bEOL\b/g, 'Übernehmen')
  .replace(/^Restructure/, 'Neu strukturieren').replace(/^Reset/, 'Zurück').replace(/^Clear all/, 'Feld leeren');
const STILL = new Set(['Bereit', 'Befund prüfen – Übernehmen schickt ihn weiter']);

export default function Kompakt(p: Props) {
  const [fallId, setFallId] = useState<string>(() => {
    const g = localStorage.getItem('kp_testfall');
    return FAELLE.some(f => f.id === g) ? g! : FAELLE[0].id;
  });
  const [schalter, setSchalter] = useState<Schalter>(() => {
    try { return { senfSpaeter: false, varaAus: false, ...JSON.parse(localStorage.getItem('kp_schalter') || '{}') }; }
    catch { return { senfSpaeter: false, varaAus: false }; }
  });
  const fall = FAELLE.find(f => f.id === fallId) ?? FAELLE[0];
  const [senfDa, setSenfDa] = useState<boolean>(!schalter.senfSpaeter);
  const [zeiten, setZeiten] = useState<Record<string, string>>({});
  const [detail, setDetail] = useState(false);
  const [menue, setMenue] = useState(false);
  const [rueck, setRueck] = useState(false);
  const [notiz, setNotiz] = useState('');
  const [meldung, setMeldung] = useState<{ t: string; art: 'info' | 'ok' | 'warn' | 'fehler' } | null>(null);
  const warnBisRef = useRef(0);
  const letzterVorschlagRef = useRef('');
  const geleertRef = useRef(false);
  const gesehenRef = useRef<string[]>([]);
  const blurRef = useRef<{ t: number; sel: [number, number] } | null>(null);
  const zielRef = useRef<[number, number] | null>(null);
  const hinterRef = useRef<HTMLDivElement>(null);
  const pRef = useRef(p);
  pRef.current = p;

  const melden = (t: string, art: 'info' | 'ok' | 'warn' | 'fehler' = 'info') => setMeldung(t ? { t, art } : null);

  // ── Testfall laden (beim Start, bei Fall-/Schalterwechsel): Vorschlag wie die EXE beim Öffnen, kein Modell ──
  const laden = (f: Testfall, s: Schalter) => {
    const da = !s.senfSpaeter;
    const v = vorschlagFuer(f, s, da);
    setSenfDa(da);
    setZeiten(da ? { senf: uhrzeit(), ibl: uhrzeit(), vara: uhrzeit() } : { ibl: uhrzeit() });
    letzterVorschlagRef.current = v;
    geleertRef.current = false;
    gesehenRef.current = da ? senfSchluessel(senfFuer(f, s)) : [];
    warnBisRef.current = 0;
    pRef.current.vorschlagSetzen(v, true);
    melden(s.senfSpaeter ? 'Vorschlag kommt später (~20 s) – Lämpchen gelb' : '');
  };
  useEffect(() => { laden(fall, schalter); }, [fallId, schalter]);   // eslint-disable-line react-hooks/exhaustive-deps

  // ── „Senf kommt später“: nach ~20 s; Feld unberührt → still neu aufbauen, geändert → nur ⚠-Zeilen ──
  useEffect(() => {
    if (senfDa || !schalter.senfSpaeter) return;
    let t = window.setTimeout(function kommt() {
      const q = pRef.current;
      if (q.status !== 'ready') { t = window.setTimeout(kommt, 1000); return; }   // nie während Aufnahme/Verarbeitung
      const senf = senfFuer(fall, schalter);
      setSenfDa(true);
      setZeiten(z => ({ ...z, senf: uhrzeit(), vara: uhrzeit() }));
      if (geleertRef.current && !q.text.trim()) { melden('Vorschlag eingetroffen – Feld bleibt leer (geleert)'); return; }
      if (q.text === letzterVorschlagRef.current) {
        const v = vorschlagFuer(fall, schalter, true);
        letzterVorschlagRef.current = v;
        gesehenRef.current = senfSchluessel(senf);
        q.vorschlagSetzen(v, false);
        melden('Vorschlag eingetroffen – neu aufgebaut', 'ok');
        return;
      }
      const [einf, keys] = senfNachtrag(q.text, senf, gesehenRef.current);
      gesehenRef.current = [...gesehenRef.current, ...keys];
      if (einf.length) q.feldSetzen(einfuegungenAnwenden(q.text, einf));
      melden(einf.length ? `Vorschlag eingetroffen – dein Text bleibt, ${einf.length} Prüfzeile(n) ergänzt` : 'Vorschlag eingetroffen – steht schon alles da', einf.length ? 'warn' : 'ok');
    }, SENF_SPAETER_MS);
    return () => window.clearTimeout(t);
  }, [senfDa, schalter, fall]);

  // Meldungen der Kette (Aufnahme, Verarbeitung, Neu strukturieren …) in die Fußleiste
  useEffect(() => {
    const t = handy(p.statusText);
    if (!t || STILL.has(t)) return;
    melden(t, t.startsWith('⚠') ? 'warn' : /fehl|Fehler|verweigert/i.test(t) ? 'fehler' : 'info');
  }, [p.statusText]);

  // Feld wächst mit dem Inhalt (kein Riesenfenster mit leerem Raum, Peter-Screenshot 05.12.)
  useLayoutEffect(() => {
    const ed = p.editorRef.current;
    if (!ed) return;
    ed.style.height = 'auto';
    ed.style.height = `${Math.max(ed.scrollHeight, 160)}px`;
    if (hinterRef.current) hinterRef.current.style.height = ed.style.height;
  }, [p.text, p.editorRef]);

  const { z, gruende } = zustaendeFuer(fall, schalter, senfDa);
  const farbe = lampe(z);
  const detailText = lampeText(z, zeiten, gruende);
  const werte = useMemo(() => werteLesen(p.text), [p.text]);
  const beschaeftigt = p.status === 'processing';
  const aufnahmeLaeuft = p.status === 'recording' || p.status === 'paused';
  const frei = p.status === 'ready';

  const fallWaehlen = (id: string) => { localStorage.setItem('kp_testfall', id); setMenue(false); if (id === fallId) laden(fall, schalter); else setFallId(id); };
  const schalten = (k: keyof Schalter) => {
    const s = { ...schalter, [k]: !schalter[k] };
    localStorage.setItem('kp_schalter', JSON.stringify(s));
    setSchalter(s);
  };
  const zielMerken = () => {
    const ed = p.editorRef.current;
    if (!p.text.trim()) zielRef.current = null;
    else if (ed && document.activeElement === ed) zielRef.current = [ed.selectionStart, ed.selectionEnd];
    else if (blurRef.current && Date.now() - blurRef.current.t < 2500) zielRef.current = blurRef.current.sel;
    else zielRef.current = null;
  };
  const aufnahmeKnopf = () => {
    if (!p.keysReady) { p.schluessel(); return; }
    p.aufnahme(aufnahmeLaeuft ? null : zielRef.current);
    zielRef.current = null;
    blurRef.current = null;
  };
  const uebernehmen = async () => {
    if (!frei) { melden('Erst Aufnahme/Verarbeitung abschließen', 'warn'); return; }
    const text = p.text.trim();
    if (!text) { melden('Kein Befund im Feld', 'warn'); return; }
    const pz = pruefzeilen(text);
    if (pz.length && Date.now() > warnBisRef.current) {
      warnBisRef.current = Date.now() + BESTAETIGEN_MS;
      melden(`⚠ ${pz.length} Prüfzeile(n) stehen noch – bitte prüfen. Nochmal „Übernehmen“ = trotzdem`, 'warn');
      return;
    }
    warnBisRef.current = 0;
    const ok = await p.kopieren(text);
    melden(`Testmodus – würde jetzt ins CAS übernommen${ok ? ' · Befund in der Zwischenablage' : ' · Kopieren hat der Browser abgelehnt'}`, ok ? 'ok' : 'warn');
  };
  const leeren = () => { setMenue(false); geleertRef.current = true; p.leeren(); };
  const rueckgaengig = () => { setMenue(false); if (!p.rueckgaengig()) melden('Nichts zum Rückgängigmachen', 'info'); };
  const kopieren = async () => { setMenue(false); const ok = await p.kopieren(p.text.trim()); melden(ok ? 'Befund kopiert' : 'Kopieren hat der Browser abgelehnt', ok ? 'ok' : 'warn'); };
  const wert = (art: Art, v: string) => {
    if (!frei) return;
    const neu = wertSetzen(p.text, art, v);
    if (neu !== p.text) { p.feldSetzen(neu); melden(`${art === 'acr' ? 'ACR' : 'BI-RADS'} ${v} im Ergebnis · ⋯ → Rückgängig = zurück`); }
  };
  const rueckText = () => [
    `Testfall: ${fall.id} (${fall.name})`,
    `Schalter: Vorschlag später ${schalter.senfSpaeter ? 'an' : 'aus'} · Vara fällt aus ${schalter.varaAus ? 'an' : 'aus'}`,
    `KaiScribe ${p.version} · ${navigator.userAgent.slice(0, 120)}`,
    '', 'Notiz:', notiz.trim() || '–', '', 'Befundtext (synthetischer Testfall):', p.text.trim(),
  ].join('\n');
  const mailHref = () => `mailto:${RUECKMELDUNG_AN}?subject=${encodeURIComponent(`${RUECKMELDUNG_BETREFF} – ${fall.id}`)}&body=${encodeURIComponent(rueckText().slice(0, 1800))}`;
  const teilen = async () => {
    try { await navigator.share?.({ title: RUECKMELDUNG_BETREFF, text: rueckText() }); setRueck(false); melden('Rückmeldung geteilt – danke', 'ok'); }
    catch { /* abgebrochen */ }
  };

  const zeilen = p.text.split('\n');
  return (
    <div className="kp-app" data-fall={fall.id}>
      <header className="kp-kopf">
        <span className="kp-titel" title={fall.name}>{fall.kopf}</span>
        <span className="kp-version">v{p.version}</span>
        <button className={`kp-lampe kp-lampe-${farbe}`} onClick={() => setDetail(d => !d)} aria-expanded={detail}
          aria-label={`Lämpchen ${farbe}: ${detailText}`} style={{ background: FARBEN[farbe] }} />
      </header>
      {detail && <div className="kp-lampe-detail" role="status" onClick={() => setDetail(false)}>{detailText.split(' · ').map(t => <span key={t}>{t}</span>)}</div>}
      <div className="kp-test-balken">Testmodus · synthetischer Fall · nichts geht ins CAS</div>
      {fall.mammo && (
        <div className="kp-leiste" role="toolbar" aria-label="ACR und BI-RADS">
          <span className="kp-gruppe"><span className="kp-leiste-l">ACR</span>
            {'ABCD'.split('').map(v => <button key={v} className={werte.acr.startsWith(v) ? 'an' : ''} aria-pressed={werte.acr.startsWith(v)} onClick={() => wert('acr', v)}>{v}</button>)}</span>
          <span className="kp-gruppe"><span className="kp-leiste-l">BI-RADS</span>
            {'0123456'.split('').map(v => <button key={v} className={werte.birads.startsWith(v) ? 'an' : ''} aria-pressed={werte.birads.startsWith(v)} onClick={() => wert('birads', v)}>{v}</button>)}</span>
        </div>
      )}
      <div className={`kp-feld ${aufnahmeLaeuft ? 'kp-feld-aufnahme' : ''} ${beschaeftigt ? 'kp-feld-arbeit' : ''}`}>
        <div className="kp-hinter" ref={hinterRef} aria-hidden="true">
          {zeilen.map((z, i) => {
            if (z.trimStart().startsWith('⚠')) return <div key={i} className="kp-pz">{z}</div>;
            const h = /^(##\s+)(.*)$/.exec(z);
            if (h) {
              const abschnitt = /^(befund|ergebnis|nebenbefunde?)\s*:?$/i.test(h[2].trim());
              return <div key={i} className={abschnitt ? 'kp-h kp-h-abschnitt' : 'kp-h kp-h-titel'}><span className="kp-raute">{h[1]}</span>{h[2]}</div>;
            }
            return <div key={i}>{z || '\u200b'}</div>;
          })}
        </div>
        <textarea ref={p.editorRef} className="kp-text" value={p.text} spellCheck={false} aria-label="Befund"
          placeholder="Feld leer – Aufnahme startet einen neuen Befund"
          onChange={e => p.tippen(e.target.value)} readOnly={beschaeftigt}
          onBlur={e => { blurRef.current = { t: Date.now(), sel: [e.currentTarget.selectionStart, e.currentTarget.selectionEnd] }; }} />
      </div>

      <div className="kp-unten">
        <div className={`kp-meldung kp-meldung-${meldung?.art ?? 'info'}`} role="status" aria-live="polite">{meldung?.t ?? ''}</div>
        <div className="kp-aufnahme-zeile">
          <button className={`kp-aufnahme ${aufnahmeLaeuft ? 'laeuft' : ''}`} disabled={beschaeftigt}
            onPointerDown={e => { if (!aufnahmeLaeuft) { e.preventDefault(); zielMerken(); } }} onClick={aufnahmeKnopf}
            aria-label={aufnahmeLaeuft ? 'Aufnahme beenden' : 'Aufnahme starten'}>
            {beschaeftigt ? <LoaderCircle size={30} className="spin" /> : aufnahmeLaeuft ? <Square size={26} /> : <Mic size={30} />}
          </button>
          <div className="kp-pegel"><div ref={p.pegelRef} className="kp-pegel-bar" /></div>
        </div>
        <div className="kp-knoepfe">
          <button className="kp-btn kp-primaer" onClick={() => void uebernehmen()} disabled={!frei}>Übernehmen</button>
          <button className="kp-btn" onClick={p.umbauen} disabled={!frei || !p.keysReady}>Neu strukturieren</button>
          <button className="kp-btn" onClick={p.zurueck} disabled={!frei}>Zurück</button>
          <button className="kp-btn kp-mehr" onClick={() => setMenue(m => !m)} aria-expanded={menue} aria-label="Mehr">⋯</button>
        </div>
      </div>

      {menue && (
        <div className="kp-schleier" onClick={e => { if (e.target === e.currentTarget) setMenue(false); }}>
          <div className="kp-menue" role="menu">
            <div className="kp-menue-titel">Testfall …</div>
            <div className="kp-faelle">
              {FAELLE.map((f, i) => <button key={f.id} role="menuitemradio" aria-checked={f.id === fallId} className={f.id === fallId ? 'an' : ''}
                onClick={() => fallWaehlen(f.id)}><b>{i + 1}</b> {f.name}</button>)}
            </div>
            <label className="kp-schalter"><input type="checkbox" checked={schalter.senfSpaeter} onChange={() => schalten('senfSpaeter')} /> Vorschlag kommt später (~20 s)</label>
            <label className="kp-schalter"><input type="checkbox" checked={schalter.varaAus} onChange={() => schalten('varaAus')} /> Vara fällt aus</label>
            <div className="kp-menue-sep" />
            <button role="menuitem" onClick={rueckgaengig}>Rückgängig</button>
            <button role="menuitem" onClick={leeren}>Feld leeren</button>
            <button role="menuitem" onClick={() => void kopieren()}>Befund kopieren</button>
            <label className="kp-schalter"><input type="checkbox" checked={p.umbauNachDiktat} onChange={e => p.setUmbauNachDiktat(e.target.checked)} /> Nach Diktat neu strukturieren</label>
            <div className="kp-menue-sep" />
            <button role="menuitem" onClick={() => { setMenue(false); setRueck(true); }}>Rückmeldung …</button>
            <button role="menuitem" onClick={() => { setMenue(false); p.schluessel(); }}>Schlüssel {p.keysReady ? 'ersetzen' : 'einfügen'} …</button>
            <button role="menuitem" onClick={() => { setMenue(false); p.vollansicht(); }}>Vollansicht</button>
            <div className="kp-menue-fuss">KaiScribe {p.version} · Kompakt · Testmodus · {p.keysReady ? 'Schlüssel aktiv' : 'kein Schlüssel – Diktat gesperrt'}</div>
          </div>
        </div>
      )}

      {rueck && (
        <div className="kp-schleier" onClick={e => { if (e.target === e.currentTarget) setRueck(false); }}>
          <div className="kp-menue kp-rueck" role="dialog" aria-label="Rückmeldung">
            <div className="kp-menue-titel">Rückmeldung zum Testfall {FAELLE.indexOf(fall) + 1}</div>
            <textarea className="kp-notiz" value={notiz} onChange={e => setNotiz(e.target.value)} placeholder="Was passt nicht / was fehlt?" rows={4} />
            <div className="kp-klein">Geht mit Fall, Schaltern und dem (synthetischen) Befundtext an {RUECKMELDUNG_AN}. Screenshots in den Chat gehen auch.</div>
            <div className="kp-knoepfe">
              <a className="kp-btn kp-primaer" href={mailHref()} onClick={() => { setRueck(false); melden('Mail-Programm geöffnet – danke', 'ok'); }}>Per Mail</a>
              {typeof navigator !== 'undefined' && 'share' in navigator && <button className="kp-btn" onClick={() => void teilen()}>Teilen …</button>}
              <button className="kp-btn" onClick={() => setRueck(false)}>Schließen</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

