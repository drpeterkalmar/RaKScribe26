// „Alle Befunde“ (erster Reiter, nur rg) und Aussprache-Zeilen der übrigen Reiter (kaiscribe-wortlaut-alle-befunde-n1, Georg 26.12.2026).
// Erster Reiter = nur Text: „Passt“ oder Satz sprechen/schreiben. Übrige Reiter = nur Aussprache: antippen, sprechen, Hörfehler sofort gelernt.
import { memo, useEffect, useRef, useState, type ReactNode } from 'react';
import { sagText, type Aussprache, type Teil, type Text, type Zeile } from './wortlaut.ts';

export type Offen = { teil: Teil; alt: string; text: string };
export type Taten = {
  passt(z: Zeile): void; zurueck(z: Zeile): void; normal(z: Zeile, satz: string): void;
  sprechen(z: Zeile, teil: Teil, alt: string): void; schreiben(z: Zeile, teil: Teil, alt: string, vor: string): void;
  tippen(text: string): void; fertig(): void; schliessen(): void;
  ueben(z: Zeile): void; entlernen(z: Zeile, gehoert: string): void;
};

/** Platzhalter lesbar: <Grad> → Grad (abgesetzt). */
function Satz({ t }: { t: string }): ReactNode {
  return <span>{t.split(/(<[^>]+>)/).map((x, i) => (i % 2 ? <i key={i} className="wl-platz">{x.slice(1, -1)}</i> : x))}</span>;
}

function Kopf({ z }: { z: Zeile }) {
  return (
    <div className="wl-befund"><span className="wl-struktur">{z.region}{z.struktur && z.struktur !== 'allgemein' ? ` · ${z.struktur}` : ''} · </span><b>{z.befund}</b>
      {z.n ? <span className="wl-n"> · {z.n}×</span> : null}</div>
  );
}

export const TextZeile = memo(function TextZeile({ z, t, nr, an, offen, meldung, taten }: {
  z: Zeile; t: Text; nr: number; an: string | null; offen: Offen | null; meldung: string; taten: Taten }) {
  const [alle, setAlle] = useState(false);
  const feld = (f: Offen) => (
    <div className="wl-feld" data-teil={f.teil}>
      <textarea autoFocus aria-label="Satz schreiben" value={f.text} rows={Math.max(2, Math.ceil(f.text.length / 38))} maxLength={400} enterKeyHint="done"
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
  const ist = (teil: Teil, alt: string) => (offen?.teil === teil && offen.alt === alt ? offen : null);
  const knoepfe = (teil: Teil, alt: string, vor: string) => (
    <>
      <button type="button" className="wl-knopf wl-sprechen" aria-label={an === teil + alt ? 'Aufnahme beenden' : 'Satz sprechen'} onClick={() => taten.sprechen(z, teil, alt)}>{an === teil + alt ? '●' : '🎤'}</button>
      <button type="button" className="wl-knopf wl-schreiben" aria-label="Satz schreiben" onClick={() => taten.schreiben(z, teil, alt, vor)}>✎</button>
    </>
  );
  const klasse = (teil: Teil, alt: string) => 'wl-satz' + (an === teil + alt ? ' wl-satz-an' : '');
  const saetze = (teil: 'B' | 'E', liste: string[]) => (
    <>
      <div className="wl-lbl">{teil === 'B' ? 'Beschreibung' : 'Ergebnis'}</div>
      {liste.map((s, i) => { const f = ist(teil, s); return f ? <div key={i}>{feld(f)}</div> : (
        <div key={i} className={klasse(teil, s)} data-teil={teil}>
          <button type="button" className="wl-text" onClick={() => taten.schreiben(z, teil, s, s)}><Satz t={s} /></button>
          {knoepfe(teil, s, s)}
        </div>
      ); })}
      {ist(teil, '') ? feld(offen!) : (
        <div className={klasse(teil, '') + ' wl-plus'} data-plus={teil}>
          <button type="button" className="wl-text" onClick={() => taten.schreiben(z, teil, '', '')}><span>+ Satz</span></button>
          {knoepfe(teil, '', '')}
        </div>
      )}
    </>
  );
  const bleiben = t.n.filter(n => !n[1] && !n[2]).length;
  return (
    <div className={`wl-z wl-tz${t.bestaetigt ? ' wl-erledigt' : ''}`} data-key={z.key} data-art={t.bestaetigt ? 'erledigt' : 'offen'} data-q={t.q}>
      <div className="wl-nr">{nr}</div>
      <div className="wl-was">
        <Kopf z={z} />
        {t.q === 'vorschlag' && <div className="wl-marke" data-testid="vorschlag">Vorschlag</div>}
        <div className="wl-passt">
          {t.bestaetigt ? <span className="wl-ok">✓ gilt im Diktat</span>
            : <button type="button" className="wl-knopf wl-fertig" data-testid="passt" onClick={() => taten.passt(z)}>Passt</button>}
          {t.zurueck && <button type="button" className="wl-knopf wl-zurueck" onClick={() => taten.zurueck(z)}>↶ Zurück</button>}
        </div>
        {meldung && <div className="wl-hinweis" data-testid="meldung">{meldung}</div>}
      </div>
      <div className="wl-erg wl-aendern">
        {saetze('B', t.b)}
        {t.s?.map(([g, x]) => <div key={g} className="wl-satz wl-stufe" data-stufe={g}><span className="wl-text"><b>{g}: </b><Satz t={x} /></span></div>)}
        {saetze('E', t.e)}
        {t.n.length > 0 && (
          <button type="button" className="wl-nlbl" aria-expanded={alle} onClick={() => setAlle(!alle)}>
            Normalsätze: {t.n.filter(n => n[1]).length} fallen weg, {t.n.length - t.n.filter(n => n[1]).length} bleiben {bleiben ? (alle ? '▴' : '▾') : ''}</button>
        )}
        {t.n.filter(n => alle || n[1] || n[2] || ist('N', n[0])).map(([s, weg, neu]) => { const f = ist('N', s); return f ? <div key={s}>{feld(f)}</div> : (
          <div key={s} className={`${klasse('N', s)} wl-normal${weg ? ' wl-weg' : ''}`} data-weg={weg ? '1' : '0'} data-teil="N">
            <button type="button" className="wl-text" aria-pressed={!weg} onClick={() => taten.normal(z, s)}>
              <span>{neu || s}</span><small>{weg ? 'fällt weg' : neu ? 'dein Satz' : 'bleibt'}</small></button>
            {knoepfe('N', s, neu || s)}
          </div>
        ); })}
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
