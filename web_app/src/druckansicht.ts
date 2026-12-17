// Befund-Vorschau („Druckansicht“) vor EOL – Georg 17.12.2026 „Ja“ (kaiscribe-besprochenes-bauen-n1).
// Gleiche Rechnung wie source_code/druckansicht.py (Gate tests/offline/test_druckansicht.py vergleicht beide wörtlich):
// Briefkopf wie das KaiRIS-Befund-PDF, Titel fett + unterstrichen, „Ergebnis:“ fett, Gruß, Unterschrift, QR rechts unter
// der Unterschrift, mehrseitig „---bitte wenden---“ fett mittig am Ende von Seite 1. NUR ANSICHT – speichert/sendet nichts.
import { NORMAL, FETT } from './druckSchrift.ts';

export type DruckOp =
  | { a: 'text'; x: number; y: number; s: string; b: boolean; g: number; c: string; u?: boolean }
  | { a: 'linie'; x1: number; y1: number; x2: number; y2: number; d: number; c: string }
  | { a: 'ellipse'; cx: number; cy: number; rx: number; ry: number; d: number; c: string; f: boolean }
  | { a: 'rechteck'; x: number; y: number; w: number; h: number; d: number; c: string };
export type DruckSeite = { nr: number; ops: DruckOp[] };
export type DruckKopf = { name?: string; geb?: string; datum?: string; zuweiser?: string; kuerzel?: string; arzt?: string;
  arzt_name?: string; mammo?: boolean | null };

export const W = 595.28, H = 841.89;
const CM = 72 / 2.54;
const LINKS = 2.2 * CM;
const RECHTS = W - 2.0 * CM;
const BREITE = RECHTS - LINKS;
const GROESSE = 11.0;
const ZEILE = 14.0;
const TAB = 1.25 * CM;
const UNTEN = H - 2.6 * CM;
const OBEN_FOLGE = 2.4 * CM;
const QR_CM = 2.0;
export const WENDEN = '---bitte wenden---';
const SCHWARZ = '#000000', ROT = '#9e1721', GRAU = '#616166', HELLGRAU = '#b3b3b3';
const PRAXIS_ZEILEN = ['Priv. Doz. Dr. Peter Kalmar', 'Priv. Doz. Dr. Georg Riegler', 'Fachärzte für Radiologie OG'];
const ADRESSE: [string, boolean][] = [['Körösistraße 9', false], ['8010 Graz', false], ['Telefon 0316 8409050', false], ['', false],
  ['Öffnungszeiten', true], ['Mo–Do 8.00–17.00', false], ['Fr 8.00–13.00', false]];
const FUSS_KLEIN = 'Röntgen am Kai · Kalmar & Riegler OG · Körösistraße 9, 8010 Graz · Telefon 0316 8409050';
const FUSS_WEB = 'www.röntgen-am-kai.at';
const FUSS_ARCHIV = 'Die Bilddaten sind in unserem PACS (Archiv) gespeichert und können digital über Teleimage an '
  + 'angeschlossene Ärzte und über MARC an sämtliche Steiermärkische Krankenanstalten übermittelt werden. '
  + 'Der Befund wurde elektronisch signiert.';
const GRUSS = ['Mit bestem Dank für die Überweisung', 'und herzlichem Gruß'];
export const ARZT_NAME: Record<string, string> = { rg: 'Priv.-Doz. Dr. Georg Riegler', kp: 'Priv.-Doz. Dr. Peter Kalmar' };
export const VORSCHAU_HINWEIS = 'Vorschau – nur Ansicht, nichts gespeichert oder gesendet';

const TEIL = /^(befund|ergebnis|ergebnisse|beurteilung|zusammenfassung)\s*:?\s*$/i;
const ERGEBNIS = /^(ergebnis|ergebnisse|beurteilung|zusammenfassung)\s*:?\s*$/i;
const MAMMO = /mammograph/i;
const AUFZAEHLUNG = /^(\s*(?:\d{1,2}[.)]|[a-z][.)]|[-–•*])[ \t]+)/;

export const r2 = (x: number): number => Math.floor(x * 100 + 0.5) / 100;

export function breite(text: string, fett = false, groesse = GROESSE): number {
  const t = fett ? FETT : NORMAL;
  let s = 0;
  for (const ch of String(text || '')) s += t[ch] ?? 556;
  return s * groesse / 1000.0;
}

type Lauf = [string, boolean, boolean];

function inline(zeile: string): Lauf[] {
  const out: Lauf[] = [];
  zeile.split('**').forEach((teil, i) => { if (teil) out.push([teil, i % 2 === 1, false]); });
  return out;
}

/** KaiScribe-Befund → [Absätze, mammo] (≡ druckansicht.absaetze). */
export function absaetze(text: string): [Lauf[][], boolean] {
  const out: Lauf[][] = [];
  let mammo = false;
  const leer = (n: number) => {
    let k = 0;
    for (let i = out.length - 1; i >= 0; i--) { if (out[i].length) break; k++; }
    for (let i = 0; i < Math.max(0, n - k); i++) out.push([]);
  };
  for (const roh of String(text || '').replace(/\r\n/g, '\n').replace(/\r/g, '\n').split('\n')) {
    const z = roh.trimEnd();
    const m = /^#{1,6}\s*(.*)$/.exec(z);
    if (m) {
      const t = m[1].replace(/\*\*/g, '').trim();
      if (!t) continue;
      if (TEIL.test(t)) {
        if (ERGEBNIS.test(t)) {
          if (out.length) leer(1);
          out.push([['Ergebnis:', true, false]]);
        }
        continue;
      }
      if (MAMMO.test(t)) mammo = true;
      if (out.some(a => a.length)) {
        while (out.length && !out[out.length - 1].length) out.pop();
        leer(2);
      }
      out.push([[t, true, true]]);
      out.push([]);
      continue;
    }
    if (!z.trim()) {
      if (out.length && out[out.length - 1].length) out.push([]);
      continue;
    }
    if (ERGEBNIS.test(z.trim())) {
      if (out.length) leer(1);
      out.push([['Ergebnis:', true, false]]);
      continue;
    }
    out.push(inline(z));
  }
  while (out.length && !out[out.length - 1].length) out.pop();
  return [out, mammo];
}

type Stueck = [number, string, boolean, boolean];
type Roh = [number, string, boolean, boolean, string];

export function zeilenUmbrechen(absatz: Lauf[], breiteMax = BREITE, groesse = GROESSE): Stueck[][] {
  if (!absatz.length) return [[]];
  const text = absatz.map(a => a[0]).join('');
  let einzug = 0.0;
  const m = AUFZAEHLUNG.exec(text);
  if (m) {
    let x = 0.0;
    for (const ch of m[1]) x = ch === '\t' ? (Math.trunc(x / TAB) + 1) * TAB : x + breite(ch, absatz[0][1], groesse);
    einzug = x < breiteMax / 2 ? x : 0.0;
  }
  const zeilen: Roh[][] = [];
  let akt: Roh[] = [], x = 0.0, erste = true;
  const neueZeile = () => {
    while (akt.length && (akt[akt.length - 1][4] === 'leer' || akt[akt.length - 1][4] === 'tab')) akt.pop();
    zeilen.push(akt);
    akt = []; x = einzug; erste = false;
  };
  for (const [lt, fett, unter] of absatz) {
    for (const mm of lt.matchAll(/\t|[ \u00a0]+|[^ \t\u00a0]+/g)) {
      let t = mm[0];
      const art = t === '\t' ? 'tab' : (t.replace(/[ \u00a0]/g, '') === '' ? 'leer' : 'wort');
      if (art === 'tab') {
        const nx = (Math.trunc(x / TAB + 1e-6) + 1) * TAB;
        if (nx > breiteMax) { neueZeile(); continue; }
        akt.push([x, '', fett, unter, 'tab']);
        x = nx;
        continue;
      }
      let w = breite(t, fett, groesse);
      if (art === 'leer') {
        if (!akt.length && !erste) continue;
        akt.push([x, t, fett, unter, 'leer']);
        x += w;
        continue;
      }
      if (x + w > breiteMax + 0.01 && akt.some(a => a[4] === 'wort')) neueZeile();
      if (x + w > breiteMax + 0.01) {
        let stueck = '';
        for (const ch of t) {
          if (x + breite(stueck + ch, fett, groesse) > breiteMax && stueck) {
            akt.push([x, stueck, fett, unter, 'wort']);
            neueZeile();
            stueck = '';
          }
          stueck += ch;
        }
        t = stueck; w = breite(stueck, fett, groesse);
      }
      akt.push([x, t, fett, unter, 'wort']);
      x += w;
    }
  }
  neueZeile();
  return zeilen.map(z => {
    const neu: Stueck[] = [];
    for (const [x0, t, fett, unter, art] of z) {
      if (art === 'tab' || !t) continue;
      const l = neu[neu.length - 1];
      if (l && l[2] === fett && l[3] === unter && Math.abs(l[0] + breite(l[1], fett, groesse) - x0) < 0.05) neu[neu.length - 1] = [l[0], l[1] + t, fett, unter];
      else neu.push([x0, t, fett, unter]);
    }
    return neu;
  });
}

type Zeile = { art: 'text' | 'sig' | 'qr'; r: Stueck[]; abs: number; spalten?: number; k?: number };
const istLeer = (z: Zeile) => z.art === 'text' && !z.r.some(([, t]) => t.trim());
const istUeberschrift = (z: Zeile) => z.art === 'text' && z.r.length > 0 && z.r.every(([, , f]) => f)
  && z.r.reduce((n, [, t]) => n + Array.from(t).length, 0) <= 90;

export function seitenAufteilen(zeilen: Zeile[], schlussAb: number, hoeheErste: number, hoeheFolge: number, zeileH = ZEILE): Zeile[][] {
  const n = zeilen.length;
  const absatz = zeilen.map(z => z.abs);
  const g = schlussAb < n ? schlussAb : n;
  let noetig = schlussAb < n ? 2 : 3;
  let k = g;
  while (k > 0 && noetig > 0) { k--; if (!istLeer(zeilen[k])) noetig--; }
  let gruppeAb = g > 0 ? k : 0;
  while (gruppeAb > 0 && gruppeAb < n && absatz[gruppeAb - 1] === absatz[gruppeAb]) gruppeAb--;
  const gruppeH = (n - gruppeAb) * zeileH;
  const seiten: Zeile[][] = [];
  let akt: Zeile[] = [], frei = hoeheErste, i = 0;
  while (i < n) {
    const z = zeilen[i];
    if (!akt.length && istLeer(z) && seiten.length) { i++; continue; }
    if (i === gruppeAb && akt.length && gruppeH > frei && gruppeH <= hoeheFolge) { seiten.push(akt); akt = []; frei = hoeheFolge; continue; }
    if (istUeberschrift(z) && akt.length && i + 1 < n && frei < 2 * zeileH && !istLeer(zeilen[i + 1])) { seiten.push(akt); akt = []; frei = hoeheFolge; continue; }
    if (frei < zeileH && akt.length) {
      const a = absatz[i];
      if (akt.length > 2 && i > 0 && absatz[i - 1] === a && (i + 1 >= n || absatz[i + 1] !== a || i < 2 || absatz[i - 2] !== a)) { akt.pop(); i--; }
      seiten.push(akt); akt = []; frei = hoeheFolge;
      continue;
    }
    akt.push(z);
    frei -= zeileH;
    i++;
  }
  if (akt.length || !seiten.length) seiten.push(akt);
  return seiten;
}

class Seite {
  ops: DruckOp[] = [];
  text(x: number, y: number, s: string, fett = false, groesse = GROESSE, farbe = SCHWARZ, unter = false) {
    if (!s) return;
    const op: DruckOp = { a: 'text', x: r2(x), y: r2(y), s, b: !!fett, g: groesse, c: farbe };
    if (unter) op.u = true;
    this.ops.push(op);
  }
  textRechts(xr: number, y: number, s: string, fett = false, groesse = GROESSE, farbe = SCHWARZ) { this.text(xr - breite(s, fett, groesse), y, s, fett, groesse, farbe); }
  textMitte(y: number, s: string, fett = false, groesse = GROESSE, farbe = SCHWARZ) { this.text((W - breite(s, fett, groesse)) / 2, y, s, fett, groesse, farbe); }
  linie(x1: number, y1: number, x2: number, y2: number, dicke = 0.6, farbe = SCHWARZ) {
    this.ops.push({ a: 'linie', x1: r2(x1), y1: r2(y1), x2: r2(x2), y2: r2(y2), d: dicke, c: farbe });
  }
  ellipse(cx: number, cy: number, rx: number, ry: number, farbe: string, fuellen = false, dicke = 1.0) {
    this.ops.push({ a: 'ellipse', cx: r2(cx), cy: r2(cy), rx: r2(rx), ry: r2(ry), d: dicke, c: farbe, f: !!fuellen });
  }
  rechteck(x: number, y: number, w: number, h: number, farbe = GRAU, dicke = 0.8) {
    this.ops.push({ a: 'rechteck', x: r2(x), y: r2(y), w: r2(w), h: r2(h), d: dicke, c: farbe });
  }
}

export function datumDe(d: unknown): string {
  const s = String(d ?? '').trim();
  const m = /^(\d{4})-?(\d{2})-?(\d{2})/.exec(s);
  return m ? `${m[3]}.${m[2]}.${m[1]}` : s;
}

function kopfErste(s: Seite, kopf: DruckKopf): number {
  s.ellipse(2.45 * CM, 1.95 * CM, 0.5 * CM, 0.5 * CM, ROT, false, 2.6);
  s.ellipse(2.33 * CM, 1.88 * CM, 0.17 * CM, 0.27 * CM, '#9e9ea3', true);
  s.ellipse(2.62 * CM, 2.05 * CM, 0.13 * CM, 0.21 * CM, '#bfbfc4', true);
  s.text(3.15 * CM, 2.15 * CM, 'röntgen am kai', true, 17, GRAU);
  PRAXIS_ZEILEN.forEach((z, k) => s.text(1.9 * CM, 3.05 * CM + k * 0.38 * CM, z, false, 8, GRAU));
  ADRESSE.forEach(([z, rot], k) => s.text(16.0 * CM, 1.75 * CM + k * 0.36 * CM, z, rot, 8, rot ? ROT : GRAU));
  s.textMitte(5.55 * CM, 'BEFUND', true, 16);
  let y = 6.5 * CM;
  const name = String(kopf.name || '').trim() || '–';
  const geb = datumDe(kopf.geb) || '–';
  s.text(LINKS, y, `Name: ${name}, geb.: ${geb}`);
  s.textRechts(RECHTS, y, `Graz, am ${datumDe(kopf.datum) || '–'}/${kopf.kuerzel || ''}/`);
  y += ZEILE;
  if (kopf.zuweiser) { s.text(LINKS, y, `ZW: ${kopf.zuweiser}`); y += ZEILE; }
  if (kopf.datum) { s.text(LINKS, y, `Untersuchung vom ${datumDe(kopf.datum)}`, false, 9.5, GRAU); y += ZEILE; }
  s.ellipse(-3.2 * CM, H + 2.2 * CM, 5.0 * CM, 5.0 * CM, ROT, false, 7);
  return y + 0.6 * ZEILE;
}

function kopfFolge(s: Seite, kopf: DruckKopf, nr: number): number {
  const name = String(kopf.name || '').trim() || '–';
  s.text(LINKS, 1.5 * CM, `Name: ${name}, geb.: ${datumDe(kopf.geb) || '–'}`, false, 8.5, GRAU);
  s.textRechts(RECHTS, 1.5 * CM, `Fortsetzung von Seite ${nr - 1}`, false, 8.5, GRAU);
  s.linie(LINKS, 1.65 * CM, RECHTS, 1.65 * CM, 0.4, HELLGRAU);
  return OBEN_FOLGE;
}

function archivZeilen(groesse = 6.5): string[] {
  const zeilen: string[] = [];
  let akt = '';
  for (const w of FUSS_ARCHIV.split(/\s+/)) {
    const neu = (akt + ' ' + w).trim();
    if (akt && breite(neu, false, groesse) > BREITE) { zeilen.push(akt); akt = w; } else akt = neu;
  }
  return [...zeilen, akt];
}

function fuss(s: Seite, nr: number, gesamt: number) {
  if (nr === 1) archivZeilen().forEach((z, k) => s.textMitte(H - 1.95 * CM + k * 0.27 * CM, z, false, 6.5, GRAU));
  s.textMitte(H - 1.2 * CM, FUSS_KLEIN, false, 7, GRAU);
  s.textMitte(H - 0.8 * CM, FUSS_WEB, false, 9, ROT);
  s.textRechts(RECHTS, H - 0.8 * CM, `Seite ${nr} von ${gesamt}`, false, 8, GRAU);
}

type SchlussZeile = Omit<Zeile, 'abs'> & { gruppe: number };
function schluss(kopf: DruckKopf, mammo: boolean): SchlussZeile[] {
  const arzt = String(kopf.arzt || kopf.kuerzel || '').trim().toLowerCase();
  const name = String(kopf.arzt_name || ARZT_NAME[arzt] || '').trim() || 'Unterschrift';
  const z: SchlussZeile[] = [{ art: 'text', r: [], gruppe: 0 }, { art: 'text', r: [], gruppe: 1 }];
  for (const g of GRUSS) z.push({ art: 'text', r: [[0.0, g, false, false]], gruppe: 2 });
  if (mammo) {
    z.push({ art: 'text', r: [], gruppe: 3 });
    z.push({ art: 'text', r: [[0.0, 'Erstbefunder:', false, false], [BREITE / 2, 'Zweitbefunder:', false, false]], gruppe: 4 });
    z.push({ art: 'sig', r: [], spalten: 2, gruppe: 4 });
    z.push({ art: 'text', r: [[0.0, name, false, false], [BREITE / 2, '(nach der Zweitlesung)', false, false]], gruppe: 4 });
  } else {
    z.push({ art: 'sig', r: [], spalten: 1, gruppe: 4 });
    z.push({ art: 'text', r: [[0.0, name, false, false]], gruppe: 4 });
  }
  const n = Math.ceil(QR_CM * CM / ZEILE);
  for (let k = 0; k < n; k++) z.push({ art: 'qr', r: [], k, gruppe: 5 });
  return z;
}

/** Befund-Text (wie im Befundfeld) + Kopf → Seiten (≡ druckansicht.seiten). */
export function druckSeiten(text: string, kopfIn?: DruckKopf): DruckSeite[] {
  const kopf: DruckKopf = { ...(kopfIn || {}) };
  let [abs, mammo] = absaetze(text);
  if (kopf.mammo !== undefined && kopf.mammo !== null) mammo = !!kopf.mammo;
  if (!abs.length) abs = [[['(Noch kein Befundtext.)', false, false]]];
  const zeilen: Zeile[] = [];
  abs.forEach((a, k) => { for (const r of zeilenUmbrechen(a)) zeilen.push({ art: 'text', r, abs: k }); });
  const schlussAb = zeilen.length;
  for (const { gruppe, ...z } of schluss(kopf, mammo)) zeilen.push({ ...z, abs: abs.length + gruppe });
  const y1 = kopfErste(new Seite(), kopf);
  const hoeheFolge = UNTEN - OBEN_FOLGE;
  let teile = seitenAufteilen(zeilen, schlussAb, UNTEN - y1, hoeheFolge);
  if (teile.length > 1) teile = seitenAufteilen(zeilen, schlussAb, UNTEN - y1 - 1.5 * ZEILE, hoeheFolge);
  const gesamt = teile.length;
  return teile.map((inhalt, i) => {
    const nr = i + 1;
    const s = new Seite();
    let y = nr === 1 ? kopfErste(s, kopf) : kopfFolge(s, kopf, nr);
    for (const z of inhalt) {
      if (z.art === 'text') {
        for (const [x, t, fett, unter] of z.r) {
          s.text(LINKS + x, y, t, fett, GROESSE, SCHWARZ, unter && !!t.trim());
          if (unter && t.trim()) s.linie(LINKS + x, y + 1.6, LINKS + x + breite(t.trimEnd(), fett), y + 1.6, 0.6);
        }
      } else if (z.art === 'sig') {
        for (let sp = 0; sp < (z.spalten || 1); sp++) s.text(LINKS + sp * BREITE / 2, y, '(Unterschrift)', false, 8, HELLGRAU);
      } else if (z.art === 'qr' && z.k === 0) {
        const q = QR_CM * CM;
        const x0 = RECHTS - q, y0 = y - ZEILE + 3.5;
        s.rechteck(x0, y0, q, q, GRAU, 0.8);
        s.text(x0 + (q - breite('QR', true, 14)) / 2, y0 + q / 2 + 2, 'QR', true, 14, GRAU);
        s.text(x0 + (q - breite('Link zu den Bildern', false, 6)) / 2, y0 + q - 5, 'Link zu den Bildern', false, 6, GRAU);
      }
      y += ZEILE;
    }
    if (nr === 1 && gesamt > 1) s.textMitte(y + 0.5 * ZEILE, WENDEN, true, GROESSE);
    fuss(s, nr, gesamt);
    return { nr, ops: s.ops };
  });
}
