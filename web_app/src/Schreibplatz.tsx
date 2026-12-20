// kaiscribe-grundgeruest-bau-c §12 (Georg Riegler 12.12.2026): Schreibarbeitsplatz der Damen – ZUERST nur in der Übung.
// Georg: „Bisher wurde Wort für Wort korrigiert und die Damen wussten immer wo was im Text steht. Das lösen wir indem du das
// Diktat mit der Zeile matchst.“ Logik (Zeilen, Herkunft, Ton-Stellen, Befehle überspringen, Sperre/Version) rechnet der
// Übungsdienst mit source_code/schreibplatz.py DER Fassung; hier nur Anzeige + Abspielen.
// - Klick auf eine Zeile → Ton an dieser Stelle; beim Abspielen ist die gerade gesprochene Zeile hervorgehoben.
// - Herkunft nur „diktiert“ (prüfen) / „Standard“ (nur lesen); Sprachbefehle werden beim Abspielen übersprungen.
// - ersetzt / umformuliert (Original im Tooltip, nur Sinnfehler korrigieren); gelb = unklar → „Rückfrage an Arzt“.
// - Tasten/Tempo laut nur_befund_regeln.json → schreibplatz (Fußschalter: Belegung erst nach Beleg des Ist-Wegs).
import { useEffect, useRef, useState } from 'react';
import type { UebungDienst } from './uebung.ts';
import { spStelleBei, spTonVon, spUeberspringen, spZeilen, spTempo, SR_PRUEF, type SpAnsicht, type SpFallKurz } from './nurBefund.ts';

const fehlertext = (e: unknown) => (e instanceof Error ? e.message : String(e));

export default function Schreibplatz({ dienst, onClose }: { dienst: UebungDienst; onClose: () => void }) {
  const [liste, setListe] = useState<SpFallKurz[]>([]);
  const [wahl, setWahl] = useState<{ tag: string; id: string } | null>(null);
  const [a, setA] = useState<SpAnsicht | null>(null);
  const [tonUrl, setTonUrl] = useState<string>('');
  const [aktiv, setAktiv] = useState<number | null>(null);
  const [tempo, setTempo] = useState<number>(1);
  const [meldung, setMeldung] = useState<string>('');
  const [frage, setFrage] = useState<{ nr: number; text: string } | null>(null);
  const [frageText, setFrageText] = useState<string>('');
  const audioRef = useRef<HTMLAudioElement | null>(null);

  useEffect(() => { void dienst.spListe().then(j => setListe(j.faelle)).catch(e => setMeldung(fehlertext(e))); }, [dienst]);

  const laden = async (tag: string, id: string, v = 0) => {
    setWahl({ tag, id }); setA(null); setAktiv(null); setMeldung('');
    if (tonUrl) URL.revokeObjectURL(tonUrl);
    setTonUrl('');
    try {
      const o = await dienst.spAktion(tag, id, 'oeffnen');          // Sperre: Arzt diktiert nach → nur lesen
      if (o.meldung) setMeldung(o.meldung);
      const j = await dienst.spAnsicht(tag, id, v);
      setA(j); setTempo(j.regeln?.tempo_start || 1);
      if (j.ton) setTonUrl(URL.createObjectURL(await dienst.spTon(tag, id, j.v)));
    } catch (e) { setMeldung(fehlertext(e)); }
  };

  useEffect(() => { if (audioRef.current) audioRef.current.playbackRate = tempo; }, [tempo, tonUrl]);

  // Abspielen → Zeile hervorheben; Sprachbefehle überspringen (Datei bleibt vollständig)
  const zeit = () => {
    const el = audioRef.current;
    if (!el || !a) return;
    const t = el.currentTime;
    const weiter = spUeberspringen(t, a.plan);
    if (weiter !== t) { el.currentTime = weiter; return; }
    setAktiv(spStelleBei(a.zeilen, t));
  };
  const springen = (nr: number) => {
    const el = audioRef.current;
    const t = spTonVon(a?.zeilen.find(x => x.nr === nr));
    if (!el || t === null) return;
    el.currentTime = Math.max(0, t - 0.05);
    void el.play().catch(() => undefined);
  };
  const steuern = (was: string) => {
    const el = audioRef.current;
    if (!el || !a) return;
    const r = a.regeln;
    if (was === 'wiedergabe') { if (el.paused) void el.play().catch(() => undefined); else { el.pause(); el.currentTime = Math.max(0, el.currentTime - (r?.ruecksprung_s || 0)); } }
    if (was === 'zurueck') el.currentTime = Math.max(0, el.currentTime - (r?.spulen_s || 3));
    if (was === 'vor') el.currentTime = Math.min(el.duration || 1e9, el.currentTime + (r?.spulen_s || 3));
    if (was === 'langsamer') setTempo(x => spTempo(r?.tempo || [], x, -1));
    if (was === 'schneller') setTempo(x => spTempo(r?.tempo || [], x, 1));
  };
  // Tasten wie im Regel-Register (F2 zurück, F3 Wiedergabe/Pause, F4 vor, F7/F8 Tempo) – auch beim Tippen
  useEffect(() => {
    const tasten = a?.regeln?.tasten || {};
    const h = (e: KeyboardEvent) => {
      const was = tasten[e.key];
      if (!was) return;
      e.preventDefault();
      steuern(was);
    };
    window.addEventListener('keydown', h);
    return () => window.removeEventListener('keydown', h);
  });

  const rueckfrage = async () => {
    if (!wahl || !frage) return;
    try {
      const j = await dienst.spAktion(wahl.tag, wahl.id, 'rueckfrage', { zeile: frage.nr, text: frage.text, frage: frageText });
      setMeldung(j.meldung); setFrage(null); setFrageText('');
      setA(await dienst.spAnsicht(wahl.tag, wahl.id, a?.v || 0));
    } catch (e) { setMeldung(fehlertext(e)); }
  };
  const fertig = async () => {
    if (!wahl) return;
    try {
      const j = await dienst.spAktion(wahl.tag, wahl.id, 'erledigt');
      setMeldung(j.ok ? 'Als erledigt markiert (Übung – nichts an CAS)' : j.meldung);
      setListe((await dienst.spListe()).faelle);
    } catch (e) { setMeldung(fehlertext(e)); }
  };
  const gesperrt = a?.zustand === 'gesperrt';

  return (
    <div className="sp-overlay" role="dialog" aria-label="Schreibraum (Übung)">
      <div className="sp-kopf">
        <strong>Schreibraum (Übung)</strong>
        <span className="sp-info">Nur Befund (rg) · Zeile anklicken = Ton · F3 Wiedergabe/Pause · F2/F4 spulen · F7/F8 Tempo</span>
        <button className="sp-zu" onClick={onClose} aria-label="Schließen">✕</button>
      </div>
      <div className="sp-rumpf">
        <aside className="sp-liste">
          {!liste.length && <p className="sp-leer">Noch keine Nur-Befund-Abgabe mit Ton (in der Übung diktieren, EOL).</p>}
          {liste.map(f => (
            <button key={f.tag + f.id} className={`sp-fall ${wahl?.id === f.id && wahl?.tag === f.tag ? 'aktiv' : ''}`} onClick={() => void laden(f.tag, f.id)}>
              {f.pruef?.length ? <b style={{ color: '#b00020' }} title={f.pruef.join('\n')}>⚠ </b> : null}{f.id} <small>{f.tag} · v{f.version} · {f.zustand}{f.rueckfragen ? ` · ${f.rueckfragen} Rückfrage` : ''}{f.pruef?.length ? ` · ${f.pruef.length} Prüfzeile` : ''}{f.ton ? ' · 🔊' : ''}</small>
            </button>
          ))}
          {SR_PRUEF.faelle.length > 0 && (   /* Georg 20.12.: Übungsliste Prüfzeilen für den Schreibraum */
            <details className="sp-pruef-uebung" open>
              <summary><b style={{ color: '#b00020' }}>⚠ Übung: Prüfzeilen</b></summary>
              <p><small>{SR_PRUEF.tun}</small></p>
              {SR_PRUEF.faelle.map((x, i) => (
                <div key={i} className="sp-pruef-fall"><b>{x.fall}</b><div style={{ color: '#b00020' }}>⚠ {x.pruefzeile}</div><small>Was tun: {x.tun}</small></div>
              ))}
            </details>
          )}
        </aside>
        <section className="sp-haupt">
          {meldung && <div className="sp-meldung">{meldung}</div>}
          {a && (
            <>
              {a.hinweis && <div className="sp-hinweis">{a.hinweis}{a.aenderung.length > 0 && (
                <ul className="sp-aenderung">{a.aenderung.map(([op, z], i) => <li key={i} className={op === '+' ? 'neu' : 'weg'}>{op} {z}</li>)}</ul>)}</div>}
              <div className="sp-leiste">
                {a.ton && tonUrl ? (
                  <audio ref={audioRef} src={tonUrl} controls onTimeUpdate={zeit} onSeeked={zeit} className="sp-ton" />
                ) : <span className="sp-ohne-ton">kein Ton zu dieser Fassung</span>}
                <label>Tempo <select value={tempo} onChange={e => setTempo(Number(e.target.value))}>
                  {(a.regeln?.tempo || [1]).map(t => <option key={t} value={t}>{Math.round(t * 100)} %</option>)}</select></label>
                <span className="sp-zahlen">v{a.v}/{a.version} · {a.zahlen.diktiert} diktiert prüfen · {a.zahlen.standard} Standard
                  {a.zahlen.gelb ? ` · ${a.zahlen.gelb} gelb` : ''}</span>
                {a.version > 1 && <select value={a.v} onChange={e => wahl && void laden(wahl.tag, wahl.id, Number(e.target.value))}>
                  {Array.from({ length: a.version }, (_x, i) => i + 1).map(v => <option key={v} value={v}>Fassung v{v}</option>)}</select>}
              </div>
              {(a.pruefzeilen || []).map((z, i) => (   /* kaiscribe-senf-korrigieren-pruefzeile-n1: Prüfzeilen des Arztes, eine Anzeige mit der STT-Prüfung */
                <div key={'p' + i} className="sp-risiko" role="alert" style={{ color: '#b00020', fontWeight: 600, margin: '2px 0' }}>
                  ⚠ Prüfen (Arzt): {z}
                </div>))}
              {(a.risiko || []).map((r, i) => (
                <div key={i} className="sp-risiko" role="alert" style={{ color: '#b00020', fontWeight: 600, margin: '2px 0' }}>
                  ⚠ {r.art === 'seite' ? 'Seite' : r.art === 'verneinung' ? 'Verneinung' : 'Zahl/Einheit'}: „{r.satz}“ – {r.grund}
                  {r.ton.length > 0 && <button className="sp-risiko-ton" onClick={() => springen(r.nr)}>Ton anhören</button>}
                </div>))}
              <div className="sp-legende"><span className="sp-st diktiert">diktiert – prüfen</span><span className="sp-st standard">Standard – nur lesen</span>
                <span className="sp-st ersetzt">ersetzt</span><span className="sp-st umformuliert">umformuliert</span><span className="sp-st gelb">unklar</span></div>
              {a.notizen.map((n, i) => <div key={i} className="nb-notiz">📝 Notiz fürs Sekretariat: {n}</div>)}
              <div className={`sp-text ${gesperrt ? 'gesperrt' : ''}`}>
                {spZeilen(a.zeilen).map((stellen, zi) => (
                  <div key={zi} className={`sp-zeile ${stellen[0]?.herkunft === 'titel' ? 'titel' : ''}`}>
                    {stellen.length === 0 || stellen.every(x => x.herkunft === 'leer') ? ' ' : stellen.map(x => (
                      <span key={x.nr} data-nr={x.nr}
                        className={`sp-st ${x.herkunft} ${x.ersetzt ? 'ersetzt' : ''} ${x.umformuliert ? 'umformuliert' : ''} ${x.gelb ? 'gelb' : ''} ${aktiv === x.nr ? 'spielt' : ''} ${x.ton.length ? 'mit-ton' : ''}`}
                        title={a.tooltips[x.nr]} onClick={() => springen(x.nr)}>
                        {x.herkunft === 'titel' ? x.text.replace(/^\s*#+\s*/, '') : x.text}{' '}
                        {x.gelb && !gesperrt && <button className="sp-rueckfrage" onClick={ev => { ev.stopPropagation(); setFrage({ nr: x.nr, text: x.text }); }}>
                          {a.regeln?.rueckfrage_knopf || 'Rückfrage an Arzt'}</button>}
                      </span>
                    ))}
                  </div>
                ))}
              </div>
              {frage && (
                <div className="sp-frage">
                  <div>Rückfrage zu: „{frage.text.trim()}“</div>
                  <input value={frageText} onChange={e => setFrageText(e.target.value)} placeholder="Frage an den Arzt (optional)" autoFocus />
                  <button onClick={() => void rueckfrage()}>Senden (Übung)</button><button onClick={() => setFrage(null)}>Abbrechen</button>
                </div>
              )}
              {a.rueckfragen.length > 0 && <div className="sp-rueckfragen">Rückfragen: {a.rueckfragen.map((r, i) =>
                <div key={i}>v{r.v} · „{r.text.trim()}“{r.frage ? ` – ${r.frage}` : ''} {r.offen ? '(offen)' : ''}</div>)}</div>}
              <div className="sp-fuss">
                <button onClick={() => void fertig()} disabled={gesperrt}>Erledigt</button>
                <span className="sp-info">Nach CAS geht nur der Text – nie Farben (Übung: nichts wird gesendet).</span>
              </div>
            </>
          )}
        </section>
      </div>
    </div>
  );
}
