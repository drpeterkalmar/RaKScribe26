// kaiscribe-birads-auswahl-n1 (Georg Riegler 28.12.2026 09:43/09:47): Auswahlzeile direkt bei der diktierten Brust-Auffälligkeit.
// Merkmale, Zuordnung und Satz rechnet source_code/birads_auswahl.py der Fassung (Merkmal-Datei nur am Übungsserver, nie im Repo).
// Hier nur die Anzeige: die Zeile steht im angezeigten Befund unter ihrem Satz, nie im Befundtext (Kopie, Abgabe, Bearbeiten).
// Test: web_app/birads_auswahl_test.mjs
export type BrAnker = { satz: string; art: string; seite: string; uhr: string; k: number; mod?: string };
export type BrWert = { id: string; text: string; an: boolean; diktiert: boolean; unter?: string };
export type BrZeile = {
  id: string; titel: string; satz: string; nr: number; mod: string; hinweis: string; wahl: Record<string, string[]>; anker: BrAnker;
  merkmale: { id: string; name: string; haupt: boolean; werte: BrWert[] }[]; bereiche?: { id: string; text: string }[];
};
export type NbBirads = { an: boolean; zeilen: BrZeile[]; pruef: string[] };
export type BrKlick = {
  art: 'birads'; id: string; an: boolean; text: string; anker: BrAnker; merkmal?: string; wert?: string;
  fest?: boolean; satz_neu?: string; mod?: string; wahl?: Record<string, string[]>;
};

/** Befund von Hand geändert (= neue Grundlage): jede Zeile behält ihre Auffälligkeit, Gewähltes bleibt zurücknehmbar. */
export const biradsMitnehmen = (b: NbBirads | undefined): BrKlick[] => (b?.zeilen || []).map(z => (
  { art: 'birads', id: z.id, an: true, text: '', fest: true, anker: z.anker, satz_neu: z.satz, mod: z.mod, wahl: z.wahl }));

/** Klick auf einen Wert → Ereignis; null = Diktiertes (nimmt man im Diktat zurück, nicht hier). */
export function biradsKlick(z: BrZeile | undefined, merkmal: string, wert: string): BrKlick | null {
  if (!z) return null;
  const basis = { art: 'birads' as const, id: z.id, text: '', anker: z.anker, merkmal, wert };
  if (merkmal === '_mod') return { ...basis, an: true };
  const w = z.merkmale.find(m => m.id === merkmal)?.werte.find(x => x.id === wert);
  if (!w) return null;
  if ((z.wahl[merkmal] || []).includes(wert)) return { ...basis, an: false };
  return w.an ? null : { ...basis, an: true };
}

const esc = (t: string) => t.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const knopf = (i: number, m: string, w: BrWert, aus: boolean) => `<button type="button" class="br-w${w.an ? ' on' : ''}${w.an && w.diktiert ? ' dikt' : ''}" `
  + `data-z="${i}" data-m="${esc(m)}" data-w="${esc(w.id)}" aria-pressed="${w.an}"${aus ? ' disabled' : ''}>${esc(w.text)}</button>`;

/** Eine Auswahlzeile als HTML (steht in der formatierten Ansicht im Absatz → nur span/button). */
export function biradsZeile(z: BrZeile, i: number, o: { mehr: boolean; aus: boolean; titel: boolean }): string {
  const gruppe = (m: BrZeile['merkmale'][number]) => {
    let unter = '';
    return `<span class="br-gruppe" role="group" aria-label="${esc(m.name)}"><span class="br-name">${esc(m.name)}</span>` + m.werte.map(w => {
      const kopf = w.unter && w.unter !== unter ? `<span class="br-unter">${esc(w.unter)}:</span>` : '';
      unter = w.unter || '';
      return kopf + knopf(i, m.id, w, o.aus);
    }).join('') + '</span>';
  };
  const haupt = z.merkmale.filter(m => m.haupt), rest = z.merkmale.filter(m => !m.haupt);
  const imRest = rest.reduce((n, m) => n + m.werte.filter(w => w.an).length, 0);
  return `<span class="br-zeile" data-z="${i}" role="group" aria-label="Merkmale ${esc(z.titel)}">`
    + (o.titel ? `<span class="br-titel">${esc(z.titel)}</span>` : '')
    + (z.bereiche ? `<span class="br-gruppe"><span class="br-name">Welche Merkmale?</span>${z.bereiche.map(b =>
      knopf(i, '_mod', { ...b, an: false, diktiert: false }, o.aus)).join('')}</span>` : '')
    + haupt.map(gruppe).join('')
    + (rest.length ? `<button type="button" class="br-mehr" data-z="${i}" data-mehr="1" aria-expanded="${o.mehr}">${o.mehr ? 'weniger' : 'mehr'}${!o.mehr && imRest ? ` (${imRest})` : ''}</button>` : '')
    + (o.mehr ? rest.map(gruppe).join('') : '')
    + (z.hinweis ? `<span class="br-hinweis">${esc(z.hinweis)}</span>` : '') + '</span>';
}

/** Ende des Satzes der Zeile im Befundtext (die nr-te gleiche Stelle) oder -1. */
export function biradsStelle(text: string, z: BrZeile): number {
  let i = -1;
  for (let k = 0; k <= z.nr; k++) { i = text.indexOf(z.satz, i + 1); if (i < 0) return -1; }
  return i + z.satz.length;
}

/** Platzhalter \u0007<i>\u0007 hinter dem Satz jeder Zeile in den schon mit Marken (\u0001–\u0006) versehenen Text setzen. */
export function biradsPlatz(markiert: string, text: string, zeilen: BrZeile[]): string {
  const st = zeilen.map((z, i) => ({ i, p: biradsStelle(text, z) })).filter(x => x.p >= 0).sort((a, b) => a.p - b.p || a.i - b.i);
  let aus = '', n = 0, k = 0;
  const setzen = () => { while (k < st.length && st[k].p === n) aus += `\u0007${st[k++].i}\u0007`; };
  for (let j = 0; j < markiert.length; j++) {
    const c = markiert[j];
    // eslint-disable-next-line no-control-regex
    if (/[\u0001-\u0006]/.test(c)) { if (c !== '\u0003') setzen(); aus += c; continue; }
    setzen();
    aus += c; n++;
  }
  setzen();
  return aus;
}
/** Platzhalter im fertigen HTML durch die Zeilen ersetzen. */
export const biradsEinsetzen = (html: string, zeile: (i: number) => string): string =>
  // eslint-disable-next-line no-control-regex
  html.replace(/\u0007(\d+)\u0007/g, (_m, i: string) => zeile(Number(i)));
