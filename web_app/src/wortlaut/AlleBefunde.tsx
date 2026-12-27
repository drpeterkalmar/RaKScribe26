// „Alle Befunde“ (erster Reiter, nur rg) und Aussprache-Zeilen der übrigen Reiter (kaiscribe-wortlaut-alle-befunde-n1, Georg 26.12.2026).
// Erster Reiter = nur Text: „Passt“ oder Satz sprechen/schreiben. Übrige Reiter = nur Aussprache: antippen, sprechen, Hörfehler sofort gelernt.
// Eine Zeile je Diagnose (kaiscribe-wortlaut-zusammenfassen-n1, Georg 27.12.2026): Kommentar an Hermes, weitere Beschreibungen, Grad, Seite – erst nach Antippen.
import { memo, useEffect, useRef, useState, type ReactNode } from 'react';
import { GRADE, ortId, sagText, type Aussprache, type Grad, type Normal, type Ort, type Text, type TextRuf, type Weitere, type Zeile } from './wortlaut.ts';

export type Offen = Ort & { text: string };
export type Taten = {
  passt(z: Zeile): void; zurueck(z: Zeile): void; rufen(z: Zeile, d: TextRuf): void;
  sprechen(z: Zeile, o: Ort): void; schreiben(z: Zeile, o: Ort, vor: string): void;
  tippen(text: string): void; fertig(): void; schliessen(): void;
  ueben(z: Zeile): void; entlernen(z: Zeile, gehoert: string): void;
  weitere(key: string): Weitere[]; vorschau(key: string, grad: string, seite: string): Promise<{ b: string[]; e: string[] } | null>;
};

/** Platzhalter lesbar: <Grad> → Grad (abgesetzt). */
function Satz({ t }: { t: string }): ReactNode {
  return <span>{t.split(/(<[^>]+>)/).map((x, i) => (i % 2 ? <i key={i} className="wl-platz">{x.slice(1, -1)}</i> : x))}</span>;
}

function Kopf({ z, t }: { z: Zeile; t?: Text }) {
  const wo = t?.reg ? t.reg.join(', ') : z.region + (z.struktur && z.struktur !== 'allgemein' ? ` · ${z.struktur}` : ''), n = t?.anzahl || z.n;
  return (
    <div className="wl-befund"><span className="wl-struktur">{wo} · </span><b>{t?.name || z.befund}</b>
      {n ? <span className="wl-n"> · {n}×</span> : null}</div>
  );
}

const datum = (z?: string): string => (z ? `${z.slice(8, 10)}.${z.slice(5, 7)}.` : '');
const SEITEN = ['rechts', 'links', 'beidseits'];

export const TextZeile = memo(function TextZeile({ z, t, nr, anzahlWeitere, an, offen, meldung, taten }: {
  z: Zeile; t: Text; nr: number; anzahlWeitere: number; an: string | null; offen: Offen | null; meldung: string; taten: Taten }) {
  const [alle, setAlle] = useState<Set<string>>(new Set());      // Untersuchungen mit aufgeklappten Normalsätzen
  const [mehr, setMehr] = useState(false);
  const [weitere, setWeitere] = useState<Weitere[] | null>(null);  // aufgeklappt: andere Beschreibungen
  const [grad, setGrad] = useState<Grad | ''>('');
  const [seite, setSeite] = useState('');
  const [vorschau, setVorschau] = useState<{ b: string[]; e: string[] } | null>(null);
  const g = grad || undefined;
  const eigen = grad ? t.stufen?.[grad] : undefined;
  useEffect(() => {
    let da = true;
    if (!grad && !seite) return;
    void taten.vorschau(z.key, grad, seite).then(v => { if (da) setVorschau(v); });
    return () => { da = false; };
  }, [grad, seite, t, z, taten]);
  const feld = (f: Offen) => (
    <div className="wl-feld" data-teil={f.teil}>
      <textarea autoFocus aria-label={f.teil === 'K' ? 'Kommentar an Hermes' : 'Satz schreiben'} value={f.text} rows={Math.max(2, Math.ceil(f.text.length / 38))} maxLength={f.teil === 'K' ? 600 : 400} enterKeyHint="done"
        onFocus={ev => ev.target.setSelectionRange(ev.target.value.length, ev.target.value.length)}
        onChange={ev => taten.tippen(ev.target.value.replace(/\n+/g, ' '))}
        onKeyDown={ev => {
          if (ev.key === 'Enter' && !ev.nativeEvent.isComposing) { ev.preventDefault(); taten.fertig(); }
          if (ev.key === 'Escape') { ev.preventDefault(); taten.schliessen(); }
        }} />
      <button type="button" className="wl-knopf wl-fertig" onClick={() => taten.fertig()}>Fertig</button>
      <button type="button" className="wl-knopf" onClick={() => taten.schliessen()}>Abbrechen</button>
    </div>
  );
  const ist = (o: Ort) => (offen && ortId(offen) === ortId(o) ? offen : null);
  const laeuft = (o: Ort) => an === ortId(o);
  const knoepfe = (o: Ort, vor: string) => (
    <>
      <button type="button" className="wl-knopf wl-sprechen" aria-label={laeuft(o) ? 'Aufnahme beenden' : o.teil === 'K' ? 'Kommentar sprechen' : 'Satz sprechen'} onClick={() => taten.sprechen(z, o)}>{laeuft(o) ? '●' : '🎤'}</button>
      <button type="button" className="wl-knopf wl-schreiben" aria-label={o.teil === 'K' ? 'Kommentar schreiben' : 'Satz schreiben'} onClick={() => taten.schreiben(z, o, vor)}>✎</button>
    </>
  );
  const klasse = (o: Ort) => 'wl-satz' + (laeuft(o) ? ' wl-satz-an' : '');
  const plus = (o: Ort, text: string) => (ist(o) ? feld(offen!) : (
    <div className={klasse(o) + ' wl-plus'} data-plus={o.teil}>
      <button type="button" className="wl-text" onClick={() => taten.schreiben(z, o, '')}><span>{text}</span></button>
      {knoepfe(o, '')}
    </div>
  ));
  const saetze = (teil: 'B' | 'E', liste: string[]) => (
    <>
      {liste.map((s, i) => { const o: Ort = { teil, alt: s, ...(teil === 'B' && g ? { grad: g } : {}) }, f = ist(o); return f ? <div key={i}>{feld(f)}</div> : (
        <div key={i} className={klasse(o)} data-teil={teil}>
          <button type="button" className="wl-text" onClick={() => taten.schreiben(z, o, s)}><Satz t={s} /></button>
          {knoepfe(o, s)}
        </div>
      ); })}
      {plus({ teil, alt: '', ...(teil === 'B' && g ? { grad: g } : {}) }, '+ Satz')}
    </>
  );
  const normal = (name: string, fuer: string, n: Normal[]) => {
    const auf = alle.has(fuer), weg = n.filter(x => x[1]).length, bleiben = n.filter(x => !x[1] && !x[2]).length;
    const o = (s: string): Ort => ({ teil: 'N', alt: s, fuer });
    return (
      <div key={fuer} className="wl-nblock" data-fuer={fuer}>
        <button type="button" className="wl-nlbl" aria-expanded={auf} onClick={() => setAlle(x => { const y = new Set(x); if (!y.delete(fuer)) y.add(fuer); return y; })}>
          Normalsätze{name ? ` ${name}` : ''}: {weg} fallen weg, {n.length - weg} bleiben {bleiben ? (auf ? '▴' : '▾') : ''}</button>
        {n.filter(x => auf || x[1] || x[2] || ist(o(x[0]))).map(([s, w, neu]) => { const f = ist(o(s)); return f ? <div key={s}>{feld(f)}</div> : (
          <div key={s} className={`${klasse(o(s))} wl-normal${w ? ' wl-weg' : ''}`} data-weg={w ? '1' : '0'} data-teil="N">
            <button type="button" className="wl-text" aria-pressed={!w} onClick={() => taten.rufen(z, { was: 'normal', satz: s, fuer })}>
              <span>{neu || s}</span><small>{w ? 'fällt weg' : neu ? 'dein Satz' : 'bleibt'}</small></button>
            {knoepfe(o(s), neu || s)}
          </div>
        ); })}
      </div>
    );
  };
  const k = t.kommentare || [], neu = k.filter(x => x.vorschlag && !x.angenommen).length;
  const wahl = (x: string, jetzt: string, setzen: () => void) => (
    <button key={x} type="button" className={`wl-knopf wl-wahl${x === jetzt ? ' an' : ''}`} aria-pressed={x === jetzt} onClick={setzen}>{x || 'ohne'}</button>
  );
  return (
    <div className={`wl-z wl-tz${t.bestaetigt ? ' wl-erledigt' : ''}${k.length ? ' wl-mitk' : ''}`} data-key={z.key} data-art={t.bestaetigt ? 'erledigt' : 'offen'} data-q={t.q}>
      <div className="wl-nr">{nr}</div>
      <div className="wl-was">
        <Kopf z={z} t={t} />
        {t.q === 'vorschlag' && <div className="wl-marke" data-testid="vorschlag">Vorschlag</div>}
        <div className="wl-passt">
          {t.bestaetigt ? <span className="wl-ok">✓ gilt im Diktat</span>
            : <button type="button" className="wl-knopf wl-fertig" data-testid="passt" onClick={() => taten.passt(z)}>Passt</button>}
          {t.zurueck && <button type="button" className="wl-knopf wl-zurueck" onClick={() => taten.zurueck(z)}>↶ Zurück</button>}
        </div>
        <button type="button" className="wl-knopf wl-mehrknopf" data-testid="mehr" aria-expanded={mehr} onClick={() => { setMehr(!mehr); if (mehr) { setGrad(''); setSeite(''); setVorschau(null); } }}>
          {k.length ? `💬 ${k.length}${neu ? ' · Vorschlag da' : k.some(x => x.antwort) ? ' · Antwort da' : ''} · ` : ''}Grad, Seite, Kommentar {mehr ? '▴' : '▾'}</button>
        {meldung && <div className="wl-hinweis" data-testid="meldung">{meldung}</div>}
      </div>
      <div className="wl-erg wl-aendern">
        {mehr && !t.kl && (
          <div className="wl-extra" data-testid="extra">
            <div className="wl-lbl">Grad</div>
            <div className="wl-wahlen" data-testid="grad">{['', ...GRADE].map(x => wahl(x, grad, () => setGrad(x as Grad | '')))}</div>
            {grad && <div className="wl-hinweis" data-testid="gradhinweis">{eigen ? `Eigener Satz für „${grad}“ (leer schreiben = weg)` : `Kein eigener Satz für „${grad}“: Es gilt der allgemeine mit dem diktierten Grad. Ändern legt einen eigenen fest.`}</div>}
            <div className="wl-lbl">Seite</div>
            <div className="wl-wahlen" data-testid="seite">{['', ...SEITEN].map(x => wahl(x, seite, () => setSeite(x)))}</div>
            {(grad || seite) && vorschau && (
              <div className="wl-vorschau" data-testid="vorschau"><small>So steht es dann im Befund (nur Vorschau, Grad und Seite kommen aus dem Diktat):</small>
                {vorschau.b.map((s, i) => <div key={'b' + i}>{s}</div>)}{vorschau.e.map((s, i) => <div key={'e' + i} className="wl-nurerg">→ {s}</div>)}</div>
            )}
          </div>
        )}
        <div className="wl-lbl">Beschreibung{grad ? ` bei „${grad}“` : ''}</div>
        {saetze('B', eigen || t.b)}
        {!grad && GRADE.filter(x => t.stufen?.[x]).map(x => <div key={x} className="wl-satz wl-stufe" data-stufe={x}><span className="wl-text"><span><b>{x}: </b><Satz t={t.stufen![x]!.join(' ')} /></span></span></div>)}
        {anzahlWeitere > 0 && (
          <button type="button" className="wl-nlbl wl-weiterelbl" data-testid="weitere" aria-expanded={!!weitere} onClick={() => setWeitere(weitere ? null : taten.weitere(z.key))}>
            {anzahlWeitere} weitere {anzahlWeitere === 1 ? 'Beschreibung' : 'Beschreibungen'} {weitere ? '▴' : '▾'}</button>
        )}
        {weitere && (
          <div className="wl-weitere" data-testid="weitereliste">
            <small>Antippen ersetzt die Beschreibung oben, „Zurück“ macht es rückgängig. Das Ergebnis bleibt.</small>
            {weitere.map((w, i) => (
              <button key={i} type="button" className="wl-verstanden" data-gleich={w.gleich ? '1' : '0'}
                onClick={() => { setWeitere(null); taten.rufen(z, { was: 'beschreibung', saetze: w.saetze, ...(g ? { grad: g } : {}) }); }}>
                <span><Satz t={w.saetze.join(' ')} /></span><small>{w.diagnose} · {w.herkunft}</small></button>
            ))}
          </div>
        )}
        <div className="wl-lbl">Ergebnis</div>
        {t.name?.includes(', ') && <small className="wl-hinweis">Im Ergebnis steht der Name, den du diktierst.</small>}
        {saetze('E', t.e)}
        {t.nn ? t.nn.map(([name, fuer, n]) => normal(name, fuer, n)) : t.n.length > 0 && normal('', z.key, t.n)}
        {mehr && (
          <div className="wl-komm" data-testid="kommentare">
            <div className="wl-lbl">Kommentar an Hermes</div>
            {k.map(x => (
              <div key={x.id} className="wl-kommentar" data-id={x.id}>
                <div>{x.text} <small>{datum(x.zeit)}</small>
                  <button type="button" className="wl-knopf wl-kweg" aria-label="Kommentar löschen" onClick={() => taten.rufen(z, { was: 'kommentar_weg', id: x.id })}>✕</button></div>
                {x.antwort ? <div className="wl-antwort" data-testid="antwort"><b>Hermes {datum(x.antwort_zeit)}: </b>{x.antwort}</div> : <small>Hermes liest einmal am Tag.</small>}
                {x.vorschlag && (
                  <div className="wl-vorschlagneu" data-testid="vorschlagneu"><small>Vorschlag{x.grad ? ` für „${x.grad}“` : ''}:</small><Satz t={x.vorschlag.join(' ')} />
                    {x.angenommen ? <span className="wl-ok">✓ übernommen</span>
                      : <button type="button" className="wl-knopf wl-fertig" onClick={() => taten.rufen(z, { was: 'vorschlag', id: x.id })}>Passt</button>}</div>
                )}
              </div>
            ))}
            {plus({ teil: 'K', alt: '' }, '+ Kommentar')}
            <small>Kommt nie in den Befund. Bitte keine Patientennamen.</small>
          </div>
        )}
      </div>
    </div>
  );
});

/** Übrige Reiter: antippen und sprechen. Der Text kommt aus dem ersten Reiter und bleibt, wie er ist. */
export const AusspracheZeile = memo(function AusspracheZeile({ z, t, a, geuebt, art, naechste, taten }: {
  z: Zeile; t?: Text; a?: Aussprache; geuebt: boolean; art: '' | 'aufnahme' | 'rechnet'; naechste: boolean; taten: Taten }) {
  const zustand = art || (a && !a.ok ? 'neu' : geuebt ? 'erledigt' : 'offen');
  return (
    <div role="button" tabIndex={0} data-key={z.key} data-art={zustand} className={`wl-z wl-${zustand}${naechste ? ' wl-naechste' : ''}`}
      onClick={() => taten.ueben(z)} onKeyDown={e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); taten.ueben(z); } }}>
      <div className="wl-nr">{z.nr}</div>
      <div className="wl-was">
        <Kopf z={z} />
        <div className="wl-vorschlag">{sagText(z)}</div>
      </div>
      <div className="wl-erg">
        {art === 'aufnahme' && <div className="wl-rec">● Aufnahme …</div>}
        {art === 'rechnet' && <div className="wl-rech">… erkenne</div>}
        {!art && (a?.ok || geuebt && !a) && <div className="wl-ok" data-testid="haken">✓ {a ? 'richtig gehört' : 'schon geübt'}</div>}
        {!art && a && <div className="wl-diktat">„{a.gehoert}“</div>}
        {!art && a?.gelernt.map(([h, m]) => (
          <button key={h} type="button" className="wl-verstanden" data-testid="gelernt" onKeyDown={ev => ev.stopPropagation()}
            onClick={ev => { ev.stopPropagation(); taten.entlernen(z, h); }}>
            <span>gelernt: {h} → {m}</span><small>stimmt nicht? antippen</small>
          </button>
        ))}
        {!art && a?.hinweis && <div className="wl-hinweis" data-testid="hinweis">{a.hinweis}</div>}
        {t && <div className="wl-nurtext" data-testid="nurtext">{t.b.map((s, i) => <div key={'b' + i}><Satz t={s} /></div>)}
          {t.e.map((s, i) => <div key={'e' + i} className="wl-nurerg">→ <Satz t={s} /></div>)}</div>}
      </div>
    </div>
  );
});

/** Lange Liste: weitere Zeilen erst beim Rollen zeichnen. */
export function Mehr({ mehr }: { mehr: () => void }) {
  const el = useRef<HTMLDivElement | null>(null);
  useEffect(() => {
    const o = new IntersectionObserver(e => { if (e.some(x => x.isIntersecting)) mehr(); }, { rootMargin: '1500px' });
    if (el.current) o.observe(el.current);
    return () => o.disconnect();
  });
  return <div ref={el} className="wl-mehr">…</div>;
}
