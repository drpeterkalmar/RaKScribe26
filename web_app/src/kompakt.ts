// KaiScribe Kompakt am Handy (kaiscribe-kompakt-handy-n1, Peter 05.12.2026: „Bereite eine Testumgebung fürs Handy vor,
// ähnlich zum existierenden original KaiScribe.“) – Logik der Kompaktansicht in der Web-App.
// Sync: source_code/kompakt.py. Gemeinsame Fälle tests/offline/kompakt_gemeinsam.json (kompakt_test.mjs ≡ Python).
// Die Vorbefüllung der Testfälle rechnet die EXE-Logik selbst (tools/kompakt_testfaelle.py → kompakt_faelle.json); hier
// steht, was die Web-App LIVE rechnet: Senf-Nachtrag nach Peters Änderungen (nur ⚠-Zeilen), BI-RADS/ACR-Leiste,
// Lämpchen, Kopfzeile, Prüfzeilen, Ansicht (Link ?ansicht=kompakt bzw. gemerkt).
import { bloecke, inhaltDa, letzteInhaltszeile, regionen } from './befundfeld.ts';
import { ergebnisNummerieren, vorlageNormalisieren } from './befundRegeln.ts';

export const PRUEF = '⚠ Prüfen: ';
const PRUEF_RX = /^\s*⚠/;

// ── Ansicht: Link ?ansicht=kompakt|voll gilt vor der gemerkten Wahl (localStorage kp_ansicht_web), Standard voll ──
export type Ansicht = 'voll' | 'kompakt';
export const ANSICHT_SPEICHER = 'kp_ansicht_web';
export function ansichtWaehlen(href: string, gemerkt: string | null): Ansicht {
  let p: string | null;
  try { p = new URL(href).searchParams.get('ansicht'); } catch { p = null; }
  if (p === 'kompakt' || p === 'voll') return p;
  return gemerkt === 'kompakt' ? 'kompakt' : 'voll';
}

// ── Lämpchen (Nachtrag 2) ──
export type Farbe = 'grau' | 'gelb' | 'gruen' | 'rot';
export type Zustand = 'nicht' | 'wartet' | 'da' | 'eingebaut' | 'fehler';
export type Quelle = 'senf' | 'ibl' | 'vara';
export const QUELLEN: Quelle[] = ['senf', 'ibl', 'vara'];
export const NAMEN: Record<Quelle, string> = { senf: 'Vorschlag', ibl: 'IB Lab', vara: 'Vara' };   // senf-rahmen-ohne-wort-n1
/** senf-rahmen-ohne-wort-n1 (Peter 17.12.2026): sichtbarer Text nie mit „Senf“ (= Python senf_anzeige.ohne_senf_wort). */
export const ohneSenfWort = (t: string): string =>
  t.replace(/senf(?!korn)/gi, w => (w === w.toUpperCase() ? 'VORSCHLAG' : w[0] === w[0].toUpperCase() ? 'Vorschlag' : 'vorschlag'));
export const FARBEN: Record<Farbe, string> = { grau: '#9AA0A6', gelb: '#E8B10C', gruen: '#2EAD5B', rot: '#D93025' };
export type Zustaende = Partial<Record<Quelle, Zustand>>;

export function lampe(z: Zustaende): Farbe {
  const w = QUELLEN.map(q => z[q] ?? 'nicht');
  if (w.every(x => x === 'nicht')) return 'grau';
  if (w.some(x => x === 'fehler')) return 'rot';
  if (w.some(x => x === 'wartet' || x === 'da')) return 'gelb';
  return 'gruen';
}

export function lampeText(z: Zustaende, zeiten: Partial<Record<Quelle, string>> = {}, gruende: Partial<Record<Quelle, string>> = {}): string {
  return QUELLEN.map(q => {
    const s = z[q] ?? 'nicht', n = NAMEN[q];
    if (s === 'eingebaut') return `${n} ✓ eingebaut` + (zeiten[q] ? ` ${zeiten[q]}` : '') + (gruende[q] ? ` (${gruende[q]})` : '');
    if (s === 'da') return `${n} ✓ liegt vor – wird eingebaut`;
    if (s === 'wartet') return `${n} … wartet`;
    if (s === 'fehler') return `${n} ✗ kein Ergebnis` + (gruende[q] ? ` (${gruende[q]})` : '');
    return `${n} – nicht zuständig` + (gruende[q] ? ` (${gruende[q]})` : '');
  }).join(' · ');
}

// ── Kopfzeile „RH 44 · Fuß bds.“ ──
export function rhText(nr: string): string {
  const n = String(nr ?? '').trim();
  return /^20\d{6}\d{1,5}$/.test(n) ? `RH ${parseInt(n.slice(8), 10)}` : n;
}
export function kopfText(nr: string, labels: string[]): string {
  const l = labels || [];
  const teile = [rhText(nr), ...l.slice(0, 4)].filter(Boolean);
  if (l.length > 4) teile.push('…');
  return teile.join(' · ');
}

/** Zeilen „⚠ …“ (Übernehmen warnt, solange eine dasteht). */
export const pruefzeilen = (text: string): string[] => (text || '').split('\n').filter(z => PRUEF_RX.test(z));

// ── BI-RADS-/ACR-Leiste (nur Mammo) ──
const ACR_RX = () => /(?<![\p{L}\d_])(ACR)([\s:]*)([A-Da-d1-4])(?:(?<=[1-4])\3)?(?![\p{L}\d_])/gu;   // „ACR: 22“ = re/li gleich
const BIRADS_RX = () => /(?<![\p{L}\d_])(BI[\s-]?RADS)([\s:]*)([0-6](?:\s?[a-c](?![\p{L}\d_]))?)(?:(?<=\d)\3)?(?![\p{L}\d_])/giu;
export type Art = 'acr' | 'birads';
const ACR_ZIFFER: Record<string, string> = { '1': 'A', '2': 'B', '3': 'C', '4': 'D' };

/** Stehender Wert für die markierte Taste: letzte Stelle im letzten Ergebnis, sonst im Text. */
export function werteLesen(text: string): Record<Art, string> {
  const t = text || '';
  const zeilen = t.split('\n');
  const bl = bloecke(t).filter(b => b.ergebnis);
  const bereich = bl.length ? zeilen.slice(bl[bl.length - 1].ergebnis![0], bl[bl.length - 1].ergebnis![1]).join('\n') : '';
  const out = { acr: '', birads: '' } as Record<Art, string>;
  for (const [art, rx] of [['acr', ACR_RX], ['birads', BIRADS_RX]] as [Art, () => RegExp][]) {
    let m = [...bereich.matchAll(rx())];
    if (!m.length) m = [...t.matchAll(rx())];
    out[art] = m.length ? m[m.length - 1][3].replace(/ /g, '').toUpperCase() : '';
  }
  out.acr = ACR_ZIFFER[out.acr] ?? out.acr;   // kaiscribe-kompakt-mammo-n1 (RH 60): „ACR: 3“ = Taste C
  return out;
}

export function wertSetzen(text: string, art: Art, wert: string): string {
  const rx = art === 'acr' ? ACR_RX : BIRADS_RX;
  const label = art === 'acr' ? 'ACR' : 'BI-RADS';
  const t = text || '';
  const zeilen = t.split('\n');
  const ersetzen = (z: string) => z.replace(rx(), (_m, g1: string, g2: string) => `${g1}${g2 || ' '}${wert}`);
  const bl = bloecke(t).filter(b => b.ergebnis);
  if (bl.length) {
    const [a, e] = bl[bl.length - 1].ergebnis!;
    const treffer: number[] = [];
    for (let i = a; i < Math.min(e, zeilen.length); i++) if (rx().test(zeilen[i])) treffer.push(i);
    if (treffer.length) {
      for (const i of treffer) zeilen[i] = ersetzen(zeilen[i]);
      return zeilen.join('\n');
    }
    const j = letzteInhaltszeile(zeilen, a, e);
    zeilen.splice((j ?? a - 1) + 1, 0, `${label} ${wert}.`);
    return ergebnisNummerieren(zeilen.join('\n'));
  }
  const alle = zeilen.map((z, i) => rx().test(z) ? i : -1).filter(i => i >= 0);
  if (alle.length) {
    const i = alle[alle.length - 1];
    zeilen[i] = ersetzen(zeilen[i]);
    return zeilen.join('\n');
  }
  return (t.trim() ? t.replace(/\s+$/, '') + '\n' : '') + `${label} ${wert}.`;
}

// ── Senf nach Peters Änderungen: nur „⚠ Prüfen: Senf …“-Zeilen (sein Text bleibt Zeichen für Zeichen) ──
export type SenfBlock = { name: string; befund: string[]; neben: string[]; ergebnis: string[]; vara: string[]; pruef: string[] };
const PRUEF_WEG = /^\s*⚠\s*Prüfen:\s*(?:(?:Senf|Vorschlag)\s*)?/i;
const norm = (t: string): string => vorlageNormalisieren(String(t ?? '').replace(PRUEF_WEG, ''));
const schonDa = (satz: string, textN: string, text: string): boolean => {
  const n = norm(satz);
  return !!n && (textN.includes(n) || inhaltDa(satz, text, 0.85));
};

/** → [Einfügungen [Zeilenindex im ORIGINALTEXT, Zeile], neue Schlüssel für „gesehen“] (wie kompakt.py senf_nachtrag). */
export function senfNachtrag(textIn: string, senf: SenfBlock[], gesehenIn: Iterable<string> = []): [[number, string][], string[]] {
  const gesehen = new Set(gesehenIn);
  const text = textIn || '';
  const textN = norm(text);
  const zeilen = text.split('\n');
  const bl = bloecke(text).filter(b => b.befund || b.ergebnis);
  const neuKeys = new Set<string>();
  const jePos = new Map<number, string[]>();
  const zielPos = (name: string): number => {
    let ziel = null as (typeof bl)[number] | null;
    if (name) {
      const nn = norm(name);
      ziel = bl.find(b => norm(b.titel || '') === nn) ?? null;
      if (!ziel) {
        const reg = regionen(name);
        ziel = bl.find(b => reg.size > 0 && [...regionen(b.titel || '')].some(k => reg.has(k))) ?? null;
      }
    }
    ziel = ziel ?? bl[0] ?? null;
    if (!ziel) return zeilen.length;
    if (ziel.befund) {
      const [a, e] = ziel.befund;
      const j = letzteInhaltszeile(zeilen, a, e);
      return (j ?? a - 1) + 1;
    }
    return ziel.ergebnis![0] - 1;
  };
  for (const b of senf || []) {
    const punkte: [string, string][] = [...b.befund.map(z => ['', z] as [string, string]), ...b.neben.map(z => ['Nebenbefund: ', z] as [string, string]),
      ...b.ergebnis.map(z => ['Ergebnis: ', z] as [string, string]), ...b.vara.map(z => ['', z] as [string, string]),
      ...b.pruef.map(z => ['', z] as [string, string])];
    for (const [vor, z] of punkte) {
      const key = norm(z);
      if (!key || gesehen.has(key) || neuKeys.has(key) || schonDa(z, textN, text)) continue;
      neuKeys.add(key);
      const zeile = ohneSenfWort(z.startsWith('⚠') ? z : `${PRUEF}Vorschlag ${vor}${z}`.replace('Vorschlag Nebenbefund', 'Vorschlag – Nebenbefund'));
      const pos = zielPos(b.name);
      if (!jePos.has(pos)) jePos.set(pos, []);
      jePos.get(pos)!.push(zeile);
    }
  }
  const einf: [number, string][] = [];
  for (const pos of [...jePos.keys()].sort((x, y) => x - y)) for (const z of jePos.get(pos)!) einf.push([pos, z]);
  return [einf, [...neuKeys].sort()];
}

export function einfuegungenAnwenden(text: string, einf: [number, string][]): string {
  const zeilen = (text || '').split('\n');
  for (const [pos, z] of [...einf].sort((x, y) => y[0] - x[0])) zeilen.splice(pos, 0, z);
  return zeilen.join('\n');
}

/** Alle Senf-Punkte normalisiert (was im Vorschlag schon steht bzw. schon gezeigt wurde – „nie doppelt“). */
export const senfSchluessel = (senf: SenfBlock[]): string[] =>
  [...new Set((senf || []).flatMap(b => [...b.befund, ...b.neben, ...b.ergebnis, ...b.vara, ...b.pruef]).map(norm).filter(Boolean))];

// ── Testfälle (synthetisch, kompakt_faelle.json) ──
export type Testfall = { id: string; name: string; kopf: string; untersuchungen: string[]; ibl: string[]; ibl_da: boolean;
  vara: boolean; mammo: boolean; vorschlag: string; ohne_senf: string; ohne_vara: string; senf: SenfBlock[];
  senf_ohne_vara: SenfBlock[] | null };
export type Schalter = { senfSpaeter: boolean; varaAus: boolean };
export const SENF_SPAETER_MS = 20000;

/** Vorschlag beim Öffnen eines Testfalls (Senf kommt später → ohne Senf; Vara fällt aus → Senf ohne Vara-Zeile). */
export const vorschlagFuer = (f: Testfall, s: Schalter, senfDa: boolean): string =>
  !senfDa ? f.ohne_senf : s.varaAus ? f.ohne_vara : f.vorschlag;
export const senfFuer = (f: Testfall, s: Schalter): SenfBlock[] => (s.varaAus && f.senf_ohne_vara) || f.senf;

/** Lämpchen-Zustände eines Testfalls (wie _kp_lampe_zustaende der EXE, Zeiten = Uhrzeit des Einbaus). */
export function zustaendeFuer(f: Testfall, s: Schalter, senfDa: boolean): { z: Zustaende; gruende: Partial<Record<Quelle, string>> } {
  const z: Zustaende = { senf: senfDa ? 'eingebaut' : 'wartet' };
  const gruende: Partial<Record<Quelle, string>> = {};
  if (f.ibl.length) z.ibl = f.ibl_da ? 'eingebaut' : 'wartet';
  else { z.ibl = 'nicht'; gruende.ibl = 'keine Röntgen-Region mit IB Lab'; }
  if (f.vara) {
    if (s.varaAus) { z.vara = 'fehler'; gruende.vara = 'keine Vara-Zeile nach 15 min'; }
    else z.vara = senfDa ? 'eingebaut' : 'wartet';
  } else z.vara = 'nicht';
  return { z, gruende };
}
