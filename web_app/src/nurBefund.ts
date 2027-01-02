// kaiscribe-grundgeruest-bau-a (Georg Riegler 12.12.2026, Bau-Go): Ansicht „Nur Befund“ (rg) in der Übung.
// Die Befund-Logik (Einarbeiten, Sprachbefehle, Kopplung Beschreibung↔Ergebnis) rechnet der Übungsdienst mit
// source_code/nur_befund.py DER Fassung (wie die EXE, ohne Modell) → hier nur Oberfläche: Leiste, Statuszeile,
// EOL-Vormerkung, Markierung, Marken. Regeln/Leiste/Spickzettel: nur_befund_regeln.json (eine Stelle).
// Test: web_app/nur_befund_test.mjs, E2E: tools/uebung/e2e_uebung_web.py --soll (NB-Fälle) / --nurbefund.
import regelnJson from '../../nur_befund_regeln.json' with { type: 'json' };
import type { BrKlick, NbBirads } from './biradsAuswahl.ts';

// grundgeruest-bau-c §12: ton = Sekunden des Abschnitts in der Aufnahme, woerter = Wortzeitstempel (Schreibarbeitsplatz)
export type NbTon = { ton?: [number, number]; woerter?: { w: string; von: number; bis: number }[] };
export type NbEreignis = ({ art: 'diktat'; text: string } | { art: 'ersetzen'; alt: string; text: string; nr?: number }
  | { art: 'pruef_weg'; zeile: string; text: string } | { art: 'nd_neu'; text: string } | { art: 'doch'; text: string }
  | { art: 'cursor'; text: string; pos: number } | { art: 'handsatz'; text: string; saetze: string[] } | NbKlick | BrKlick) & NbTon & { gesehen?: string };   // pruef_weg: × an einer roten Prüfzeile (kaiscribe-senf-korrigieren-pruefzeile-n1)

// kaiscribe-klassifikation-erkennen-n1 (Georg Riegler 26.12.2026 17:31): Vorschlagszeile „Garden III (Varuskippung, …)“ –
// ein Klick übernimmt, der zweite nimmt zurück. Rechnet klassifikation_erkennen.py DER Fassung; nie Teil des Befundtexts.
export type NbRueck = { titel?: string; e_alt?: string[]; e_neu?: string[]; b_neu?: string[]; b_weg?: [string, string][] };
export type NbKlass = { id: string; text: string; grund: string; aktiv: boolean; gruppe: string; titel: string; rueck: NbRueck; fest?: boolean };
export type NbKlick = { art: 'klass'; id: string; an: boolean; text: string; fest?: boolean; rueck?: NbRueck; v?: { text: string; grund: string; gruppe: string; titel: string } };

/** Befund von Hand geändert (= neue Grundlage): schon Übernommenes steht darin fest, bleibt aber zurücknehmbar. */
export const klassMitnehmen = (l: NbKlass[] | undefined): NbKlick[] => (l || []).filter(k => k.aktiv).map(k => (
  { art: 'klass', id: k.id, an: true, text: '', fest: true, rueck: k.rueck, v: { text: k.text, grund: k.grund, gruppe: k.gruppe, titel: k.titel } }));
/** Klick auf etwas, das schon fest in der Grundlage steht → Rücknahme-Angaben mitgeben. */
export const klassErgaenzen = (evs: NbEreignis[], ev: NbEreignis): NbEreignis => {
  if (ev.art !== 'klass' || ev.fest) return ev;
  const f = [...evs].reverse().find((e): e is NbKlick => e.art === 'klass' && e.id === ev.id && !!e.fest);
  return f ? { ...ev, fest: true, rueck: f.rueck, v: f.v } : ev;
};

/** Feld von Hand geändert, nachdem „Befund neu“ galt: es bleibt dabei (≡ nb_sitzung.Sitzung.nach_hand). */
export const ndNachHand = (st: NbStand | null | undefined): NbEreignis[] => (st?.nachdiktat?.neu ? [{ art: 'nd_neu', text: '' }] : []);

/** #969: was seit dem letzten Stand von KaiScribe von Hand dazukam (zusammenhängende neue Sätze als ein
 *  Stück) + früher Eingefügtes, das noch dasteht (letzter = Maschinenstände, auch der mit Strg+Z zurückgeholte) – die Fassung lässt diese Normalsätze beim nächsten Diktat stehen. */
export const handsaetze = (st: NbStand | null | undefined, letzter: (string | null)[], feld: string, bisher: NbEreignis[]): NbEreignis[] => {
  if (!st?.handsatz) return [];
  const teile = (t: string) => (t || '').split('\n').map(z => z.trim()).filter(z => z && !/^(##|⚠)/.test(z))
    .map(z => z.replace(/^\d+\.\s+/, '').split(/(?<=[.!?])\s+/));
  const n = (x: string) => x.toLowerCase().replace(/\s+/g, ' ').trim();
  const zahl = new Map<string, number>();
  for (const l of letzter) {
    const z = new Map<string, number>();
    for (const x of teile(l || '').flat()) z.set(n(x), (z.get(n(x)) || 0) + 1);
    z.forEach((k, x) => zahl.set(x, Math.max(k, zahl.get(x) || 0)));
  }
  const neu: string[] = [];
  for (const z of teile(feld)) {
    let block: string[] = [];
    for (const x of z) {
      const k = zahl.get(n(x)) || 0;
      if (!/[a-zäöüß0-9]/i.test(x)) continue;   // einzelner „.“ nach dem Löschen ist kein eingefügter Satz
      if (k) { zahl.set(n(x), k - 1); if (block.length) neu.push(block.join(' ')); block = []; }
      else block.push(x);
    }
    if (block.length) neu.push(block.join(' '));
  }
  const alt = bisher.flatMap(e => e.art === 'handsatz' ? e.saetze : []).filter(x => n(feld).includes(n(x)));
  const alle = [...new Set([...alt, ...neu])].slice(0, 200);
  return alle.length ? [{ art: 'handsatz', text: '', saetze: alle }] : [];
};

/** nachdiktat-cursor-n1: steht der bestehende Befund aus der Vidierliste im Feld (nicht „Befund neu“)? */
export const ndBestand = (st: NbStand | null | undefined): boolean => st?.nachdiktat?.aktiv === true && !st.nachdiktat.neu;
/** nachdiktat-grad-n1 (Georg 02.01.2027): Hinweiszeilen; ist ein Befund aus der Vidierliste von Hand weitergeschrieben, gelten die
 *  Grad-Hinweise zum jetzigen Text (hand = Hinweise des Dienstes zu genau diesem Text) – ≡ nb_sitzung.hinweise_mit_hand. */
const GRAD_HINWEIS = /^Grad im (?:Ergebnis|Befund) geändert – /;
export const hinweiseMitHand = (st: NbStand | null | undefined, feld: string, hand: { text: string; hinweise: string[] } | null): string[] =>
  !st ? [] : hand && ndBestand(st) && feld !== st.text && hand.text === feld
    ? [...(st.hinweise || []).filter(h => !GRAD_HINWEIS.test(h)), ...hand.hinweise.filter(h => GRAD_HINWEIS.test(h))] : st.hinweise || [];
/** nachdiktat-cursor-n1: darf ein Diktat an den Cursor? Befund aus der Vidierliste sofort, sonst ab dem ersten Diktat/der ersten
 *  Handänderung (im frischen Gerüst wird normal diktiert) – ≡ nb_sitzung.cursor_festhalten. */
export const cursorErlaubt = (st: NbStand | null | undefined, o: { ereignisse: number; basis: boolean; hand: boolean }): boolean =>
  st?.cursor?.an === true && (ndBestand(st) || o.basis || o.hand || (st.nachdiktat?.aktiv ? st.saetze > 0 : o.ereignisse > 0));
/** zusatzdiktat-n1: Cursor beim Start des Nachdiktats: Text, Stelle, letzter Stand von KaiScribe davor. */
export type NbCursor = { text: string; pos: number; letzter: string };
/** Dieselbe Stelle in einem inzwischen neu geordneten Text (Zeichen davor bzw. dahinter müssen genau einmal vorkommen); sonst null. */
export const cursorAus = (text: string, c: NbCursor, letzter: string): NbCursor | null => {
  if (text === c.text) return c;
  for (const n of [60, 30, 15]) {
    const v = c.text.slice(Math.max(0, c.pos - n), c.pos), h = c.text.slice(c.pos, c.pos + n);
    for (const [s, dazu] of [[v, v.length], [h, 0]] as [string, number][]) {
      const i = s.trim().length >= 12 ? text.indexOf(s) : -1;
      if (i >= 0 && text.indexOf(s, i + 1) < 0) return { text, pos: i + dazu, letzter };
    }
  }
  return null;
};

/** Rote Prüfzeilen („⚠ …“) des Befunds – je eine ×-Schaltfläche (≡ nur_befund.pruefzeilen). */
export const pruefzeilen = (text: string): string[] => (text || '').split('\n').map(z => z.trim()).filter(z => z.startsWith('⚠'));
export type NbStand = {
  text: string; diktiert: [number, number][]; grau: [number, number][]; gekoppelt: [number, number][]; rot: [number, number][];
  hinweise: string[]; notizen: string[]; meldungen: string[]; ziel: 'vidierliste' | 'schreibraum' | null; fertig: boolean;
  saetze: number; befehle: number; fassung?: string; handsatz?: boolean;
  // Teil B (kaiscribe-grundgeruest-bau-b): §8 Senf per Sprache, §9 „Unverändert zur Voruntersuchung“
  standard?: [number, number][]; senf?: SenfPunkt[]; einarbeiten?: boolean; senf_falsch?: { nr: number }[]; stt_hinweise?: string[];
  standardisiert?: [string, string][]; vorbefund_nachladen?: boolean;
  // kaiscribe-diagnose-beschreibung-n1: fehlende KI-Antworten (Diagnose → Beschreibung) und ergänzte Sätze
  prompts?: NbPrompt[]; system_beschreibung?: string; beschrieben?: string[];
  beschreibungen?: { titel: string; diktat: string; alt: string; neu: string }[];
  klass_vorschlag?: NbKlass[];
  birads?: NbBirads;   // kaiscribe-birads-auswahl-n1: Auswahlzeilen (fehlt = keine Mammo/nicht rg/keine Merkmal-Datei)
  nicht?: { text: string; grund: string; inhalt: string }[];   // zusatzdiktat-n1: diktiert, aber nicht im Befund (nie Teil des Texts)
  cursor?: { an?: boolean; pos?: number };                      // zusatzdiktat-n1: Nachdiktat an der Cursorstelle (source_code/nachsatz.py)
  nachdiktat?: { aktiv?: boolean; neu?: boolean; gesperrt?: boolean };   // kaiscribe-nachdiktat-vidierliste-n1: bestehender Befund aus der Vidierliste
  ganzes_diktat?: { weg?: string; pruefen?: string[]; fehler?: number };   // kaiscribe-ganzes-diktat-n1 (Prüfpunkte → Schreibraum)
};
export type NbPrompt = { id: string; prompt: string; modell?: string; effort?: string; ganz?: boolean };

export const BESCHREIBUNG_SYSTEM = 'Du bist ein radiologischer Schreibassistent. Antworte nur mit JSON.';
export type NbAntworten = Record<string, string | { ohne_ki: string; ganz?: boolean }>;

/** kaiscribe-diagnose-beschreibung-n1 (Georg 16.12.2026 „Wir sagen diagnose und du beschreibst“): fehlende Antworten des
 *  Beschreibungs-Schritts beim Modell holen (maskiertes Claude wie der klassische Weg, zweiter Versuch, sonst ohne KI →
 *  Hinweisleiste) und den Stand neu rechnen lassen. rechnen(antworten) = /api/nurbefund mit denselben Ereignissen.
 *  modell(prompt, system) wirft OhneKi bzw. liefert null (Gemini-Handschalter → hier nie Gemini: ohne KI). */
export async function nbBeschreiben(st: NbStand, antworten: NbAntworten, rechnen: (a: NbAntworten) => Promise<NbStand>,
  modell: (prompt: string, system: string) => Promise<string | null>, runden = 2): Promise<NbStand> {
  for (let r = 0; r < runden && st.prompts && st.prompts.length; r++) {
    const offen = st.prompts.filter(p => !(p.id in antworten));
    if (!offen.length) break;
    await Promise.all(offen.map(async p => {
      try {
        const t = await modell(p.prompt, st.system_beschreibung || BESCHREIBUNG_SYSTEM);
        antworten[p.id] = t === null ? { ohne_ki: 'kein Anthropic' } : t;
      } catch (e: unknown) {
        if (e instanceof Error && e.name === 'AbortError') throw e;
        antworten[p.id] = { ohne_ki: (e instanceof Error ? e.name : 'ki_fehler').slice(0, 40) };
      }
    }));
    st = await rechnen(antworten);
  }
  return st;
}

/** kaiscribe-ganzes-diktat-n1 (Georg 25.12.2026): Lauf „ganzes Diktat → Befund“ neben dem Diktieren her. evs = Ereignisse, für
 *  die gerechnet wird; id = Prompt, der gerade beim Modell ist (gleicher Prompt nach „Fertig“ → kein zweiter Aufruf). */
export class NbGanz<E> {
  readonly ctrl = new AbortController();
  ids = new Set<string>();   // Prompts, die gerade beim Modell sind (mehrere Teile gleichzeitig)
  evs: E[];
  fehler = 0;                // misslungene Versuche in Folge (Anzeige; ab 1 darf die zweite EOL trotzdem abgeben)
  constructor(evs: E[]) { this.evs = evs; }
  abbrechen() { this.ctrl.abort(); }
  /** Neuer Stand desselben Falls: braucht er genau die Antworten, die schon unterwegs sind? → weiterlaufen lassen. */
  passt(st: NbStand, evs: E[]): boolean {
    const offen = (st.prompts || []).filter(p => p.ganz);
    if (this.ctrl.signal.aborted || !offen.length || !offen.every(p => this.ids.has(p.id))) return false;
    this.evs = evs;
    return true;
  }
  /** Antworten holen (Teile gleichzeitig, danach höchstens eine Reparatur) → fertiger Stand; null = abgebrochen.
   *  kaiscribe-gross-schnell-n1 (Karte #949): KEINE Frist – der regelbasierte Zwischenstand ist nie der Endstand. Fehlt die
   *  Antwort, wird mit Pausen weiter versucht (melden → Anzeige). Nur ein Fehler, der sich durch Warten nicht ändert
   *  (kein Schlüssel, HTTP 4xx …: endgueltig), endet ohne KI. Blockiert das Diktat nie. */
  async lauf(st: NbStand, antworten: NbAntworten, rechnen: (evs: E[], a: NbAntworten) => Promise<NbStand>,
    modell: (p: NbPrompt, system: string, signal: AbortSignal) => Promise<string | null>,
    o: { zweitMs?: number; pausenMs?: number[]; endgueltig?: (e: unknown) => boolean; melden?: () => void } = {}): Promise<NbStand | null> {
    const pausen = o.pausenMs || [2000, 5000, 10000, 20000, 30000];
    const zu = () => this.ctrl.signal.aborted;
    const beharrlich = async <T>(ruf: () => Promise<T>, hoechstens = Infinity): Promise<T> => {
      for (let n = 0; ; n++) {
        try {
          const x = await ruf();
          if (n) { this.fehler = 0; o.melden?.(); }
          return x;
        } catch (e: unknown) {
          if (zu() || o.endgueltig?.(e) || n + 1 >= hoechstens) throw e;
          this.fehler = Math.max(this.fehler, n + 1); o.melden?.();
          await warte(pausen[Math.min(n, pausen.length - 1)], this.ctrl.signal);
          if (zu()) throw e;
        }
      }
    };
    try {
      for (let r = 0; r < 6 && !zu(); r++) {
        const offen = (st.prompts || []).filter(p => !(p.id in antworten));
        if (!offen.length) break;
        this.ids = new Set(offen.map(p => p.id));
        await Promise.all(offen.map(async p => {
          let a: NbAntworten[string];
          try {
            const t = await beharrlich(() => schnellster(sig => modell(p, st.system_beschreibung || BESCHREIBUNG_SYSTEM, sig),
              o.zweitMs ?? 10000, this.ctrl.signal));
            a = t === null ? { ohne_ki: 'kein Anthropic', ganz: true } : t;
          } catch (e: unknown) { a = { ohne_ki: (e instanceof Error ? e.name : 'ki_fehler').slice(0, 40), ganz: true }; }
          if (!zu()) antworten[p.id] = a;
        }));
        if (zu()) return null;
        let evs: E[];
        do { evs = this.evs; st = await beharrlich(() => rechnen(evs, antworten), 8); } while (evs !== this.evs && !zu());
        this.ids = new Set();
      }
      return zu() ? null : st;
    } catch (e: unknown) {
      if (zu()) return null;
      throw e;
    }
  }
}
const warte = (ms: number, signal: AbortSignal): Promise<void> => new Promise(ok => {
  const uhr = setTimeout(ok, ms);
  signal.addEventListener('abort', () => { clearTimeout(uhr); ok(); }, { once: true });
});
/** Ein Aufruf; ist nach zweitMs keine Antwort da, läuft ein zweiter daneben, die erste gute Antwort zählt (einzelne Aufrufe
 *  hängen gemessen bis 50 s, der gleiche Aufruf braucht sonst 3–15 s). Fehler erst, wenn alle laufenden gescheitert sind. */
export function schnellster<T>(ruf: (signal: AbortSignal) => Promise<T>, zweitMs: number, signal: AbortSignal): Promise<T> {
  return new Promise<T>((ok, nein) => {
    const c = new AbortController();
    let offen = 0, aus = false;
    const ende = (f: () => void) => { if (aus) return; aus = true; clearTimeout(uhr); signal.removeEventListener('abort', ab); f(); c.abort(); };
    const ab = () => ende(() => nein(new Error('Abgebrochen')));
    const start = () => {
      if (aus) return;
      offen++;
      ruf(c.signal).then(x => ende(() => ok(x)), e => { offen--; if (!offen) ende(() => nein(e)); });
    };
    const uhr = setTimeout(start, zweitMs);
    signal.addEventListener('abort', ab);
    if (signal.aborted) ab(); else start();
  });
}
/** War die KI nicht erreichbar: beim nächsten Diktat/„Neu ordnen“ wieder versuchen (statt für immer ohne KI). */
export const ganzNochmal = (a: NbAntworten): void => {
  for (const k of Object.keys(a)) { const x = a[k]; if (typeof x !== 'string' && x.ganz) delete a[k]; }
};
export type SenfPunkt = { nr: number; untersuchung: string; befund: string; ergebnis: string; sperre: string; uebernommen: boolean; falsch: boolean; eingearbeitet?: boolean };
export type NbZiel = 'vidierliste' | 'schreibraum';
export type LeistenZeichen = { zeichen: string; name: string; wirkung: string; sprache: string; taste: string; ereignis: string; folgt?: string; schalter?: string };

const R = regelnJson as unknown as { kuerzel_standard: string[]; leiste: LeistenZeichen[]; spickzettel_sprache: [string, string][];
  handbuch?: { seiten: { zeilen?: { sagen: string; spick?: string }[] }[][] };
  vorschau?: { kuerzel?: string[]; muster?: string }; ganzes_diktat?: { uebung?: string[] }; nachdiktat?: { uebung?: string[] };
  brust_regeln?: { uebung?: string[] } };
/** Nachdiktat aus der Vidierliste für dieses Kürzel in der Übung? (≡ nachdiktat.an) */
export const ndAn = (kuerzel: string): boolean => (R.nachdiktat?.uebung || []).includes((kuerzel || '').trim().toLowerCase());
/** Ganzes Diktat lesen für dieses Kürzel in der Übung? (≡ ganzes_diktat.an) */
export const ganzAn = (kuerzel: string): boolean => (R.ganzes_diktat?.uebung || []).includes((kuerzel || '').trim().toLowerCase());
export const LEISTE: LeistenZeichen[] = R.leiste.filter(z => !z.schalter);
/** Mammographie mit Ultraschall im Titel oder als Absatz? (≡ nb_sitzung.sono_im_text) */
export const sonoImText = (text: string): boolean => /^##.*Mammographie.*Mammasonographie/m.test(text)
  || (/^##.*Mammographie/m.test(text) && /^Sonographie:/m.test(text));
/** Leiste je Kürzel: Zeichen mit Schalter nur, wo er an ist; U✕ nur, wenn im Befund (text) bei einer Mammographie ein Ultraschall steht. */
export const leisteFuer = (kuerzel: string, text?: string): LeistenZeichen[] => R.leiste.filter(z => !z.schalter
  || (z.schalter === 'ganzes_diktat' && ganzAn(kuerzel))
  || (z.schalter === 'brust_regeln' && (R.brust_regeln?.uebung || []).includes((kuerzel || '').trim().toLowerCase()) && (text === undefined || sonoImText(text))));
/** Spickzettel und Handbuch kommen aus derselben Quelle: die Beispiele des Handbuchs (spick) stehen oben, dann alle weiteren Befehle. */
export const SPICKZETTEL: [string, string][] = [
  ...(R.handbuch?.seiten || []).flat().flatMap(a => a.zeilen || []).filter(z => z.spick).map(z => [`„${z.sagen}“`, z.spick] as [string, string]),
  ...R.spickzettel_sprache];
/** Kleines Handbuch (PDF, gebaut mit tools/handbuch/bauen.py) – liegt neben der App jeder Fassung. */
export const HANDBUCH = `${import.meta.env?.BASE_URL || './'}handbuch.pdf`;
export const ZIEL_NAME: Record<NbZiel, string> = { vidierliste: '→ Vidierliste', schreibraum: '→ Schreibraum' };

/** Nur-Befund für dieses Kürzel? Standard laut Regeln (rg); ?nurbefund=0/1 in der Adresse übersteuert (Diagnose/Tests). */
export function nbAktiv(kuerzel: string, href: string): boolean {
  try {
    const p = new URL(href).searchParams.get('nurbefund');
    if (p === '0') return false;
    if (p === '1') return true;
  } catch { /* keine URL */ }
  return R.kuerzel_standard.includes((kuerzel || '').toLowerCase());
}

/** Tooltip je Leisten-Zeichen: Name, Wirkung, Sprachbefehl, SpeechMike-Taste (Georg: „Jedes Zeichen muss mit einer
 *  sichtbaren Beschreibung – wenn man drüberfährt – belegt sein“). */
export const tooltip = (z: LeistenZeichen): string =>
  `${z.name}\n${z.wirkung}\nSprache: ${z.sprache}\nTaste: ${z.taste}${z.folgt ? `\n(folgt mit ${z.folgt})` : ''}`;

/** Leisten-Klick = derselbe Sprachbefehl als Ereignis (ein Weg für Klick und Sprache). null = nicht anwendbar. */
export function leistenText(ereignis: string, o: { saetze: number; titelAmCursor: string }): string | null {
  switch (ereignis) {
    case 'unauffaellig': return o.saetze > 0 ? 'Rest unauffällig.' : 'Alles unauffällig.';
    case 'nicht_durchgefuehrt': return o.titelAmCursor ? `${o.titelAmCursor} nicht durchgeführt.` : null;
    case 'seite_wechseln': return 'Seite wechseln.';
    case 'sono_weg': return 'Die Sonographie bitte streichen.';            // kaiscribe-brust-regeln-0101-n1
    case 'rueckgaengig': return 'Rückgängig.';
    case 'senf_alle': return 'Vorschlag übernehmen.';   // senf-rahmen-ohne-wort-n1                          // Teil B §8 (ohne ⚠/Trauma/Tumor)
    case 'senf_einarbeiten': return 'Vorschlag einarbeiten.';   // Georg 25.12.2026: wirkt wie diktiert
    case 'unveraendert': return 'Unverändert zur Voruntersuchung.';       // Teil B §9
    case 'neu_ordnen': return 'Befund neu ordnen.';                        // kaiscribe-ganzes-diktat-n1
    case 'pruef_weg': return 'Prüfzeile weg.';                             // kaiscribe-senf-korrigieren-pruefzeile-n1
    default: return null;
  }
}

/** Titel (## …) des Abschnitts, in dem pos liegt ("" = keiner / Ergebnis am Schluss). */
export function titelAmCursor(text: string, pos: number): string {
  const vor = (text || '').slice(0, Math.max(0, pos)).split('\n').reverse();
  for (const z of vor) {
    const s = z.trim();
    if (/^##\s*ergebnis:?$/i.test(s)) return '';
    const m = /^##\s+(.+)$/.exec(s);
    if (m && !/^(befund|ergebnis|nebenbefunde?):?$/i.test(m[1].trim())) return m[1].trim();
  }
  return '';
}

/** §3 EOL vormerken (≡ nur_befund.EolVormerkung): EOL während der Einarbeitung → vorgemerkt, sobald alles drin ist
 *  automatisch. Nie EOL mit nicht eingearbeitetem Diktat; rote Zeilen blockieren nicht. */
export class EolVormerkung {
  vorgemerkt = false;
  eol(offen: number): 'jetzt' | 'vorgemerkt' {
    if (offen > 0) { this.vorgemerkt = true; return 'vorgemerkt'; }
    this.vorgemerkt = false;
    return 'jetzt';
  }
  eingearbeitet(offen: number): boolean {
    if (this.vorgemerkt && offen <= 0) { this.vorgemerkt = false; return true; }
    return false;
  }
}

/** Statuszeile §1: „● Aufnahme“ / „⟳ wird eingearbeitet (n)“ / „EOL vorgemerkt“ / „✓ fertig“. ordnet = die KI liest noch das
 *  ganze Diktat (versuche = misslungene Anläufe), ungeordnet = KI nicht erreichbar → nie „fertig“ (kaiscribe-gross-schnell-n1). */
export function nbStatus(o: { aufnahme: boolean; pause: boolean; offen: number; eolVorgemerkt: boolean; ordnet?: boolean; versuche?: number;
  ungeordnet?: boolean }): string {
  if (o.ordnet && o.offen <= 0) {
    return '⟳ Befund wird noch geordnet …' + (o.versuche ? ` (KI antwortet nicht, Versuch ${o.versuche + 1})` : '')
      + (o.eolVorgemerkt ? ' · EOL vorgemerkt' : '');
  }
  if (o.eolVorgemerkt) return `⟳ wird eingearbeitet (${Math.max(1, o.offen)}) · EOL vorgemerkt`;
  if (o.offen > 0) return `⟳ wird eingearbeitet (${o.offen})`;
  if (o.aufnahme) return o.pause ? '❚❚ Pause – alles eingearbeitet' : '● Aufnahme';
  return o.ungeordnet ? '⚠ noch nicht geordnet – „⟲ Neu ordnen“' : '✓ fertig';
}

/** Marken für die formatierte Ansicht (wie uebung.markenEinsetzen): \u0001 grau, \u0002 diktiert, \u0004 automatisch
 *  nachgezogen (Kopplung), \u0005 rot, \u0006 markiert (gelb, wird überdiktiert), \u0003 Ende. Vorrang bei Überlappung:
 *  rot > markiert > nachgezogen > diktiert > grau. */
export function nbMarken(text: string, b: { grau?: [number, number][]; diktiert?: [number, number][]; gekoppelt?: [number, number][];
  rot?: [number, number][]; markiert?: [number, number][] }): string {
  const alle: [number, number, string, number][] = [];
  const dazu = (l: [number, number][] | undefined, m: string, p: number) => (l || []).forEach(([a, e]) => alle.push([a, e, m, p]));
  dazu(b.rot, '\u0005', 5); dazu(b.markiert, '\u0006', 4); dazu(b.gekoppelt, '\u0004', 3); dazu(b.diktiert, '\u0002', 2); dazu(b.grau, '\u0001', 1);
  const gut = alle.filter(([a, e]) => Number.isInteger(a) && Number.isInteger(e) && 0 <= a && a < e && e <= text.length)
    .sort((x, y) => y[3] - x[3] || x[0] - y[0]);
  const gewaehlt: [number, number, string][] = [];
  for (const [a, e, m] of gut) {
    const teil = text.slice(a, e);
    if (gewaehlt.some(([a2, e2]) => a < e2 && a2 < e)) continue;
    if (teil.includes('\n')) {   // über mehrere Zeilen (z. B. Markierung): je Zeile einzeln
      let pos = a;
      for (const z of teil.split('\n')) { if (z) gewaehlt.push([pos, pos + z.length, m]); pos += z.length + 1; }
      continue;
    }
    gewaehlt.push([a, e, m]);
  }
  gewaehlt.sort((x, y) => x[0] - y[0]);
  let aus = '', pos = 0;
  for (const [a, e, m] of gewaehlt) {
    if (a < pos) continue;
    aus += text.slice(pos, a) + m + text.slice(a, e) + '\u0003';
    pos = e;
  }
  return aus + text.slice(pos);
}

/** Markierung beim Record festhalten (§5): Text + Fundstelle (die wievielte gleiche Stelle) – Klick/Pause danach
 *  ändern sie nicht mehr. null = keine Markierung. */
export function markeAus(text: string, von: number, bis: number): { alt: string; nr: number; von: number; bis: number } | null {
  if (!(bis > von) || von < 0 || bis > text.length) return null;
  const alt = text.slice(von, bis);
  if (!alt.trim()) return null;
  let nr = 0, i = text.indexOf(alt);
  while (i >= 0 && i < von) { nr++; i = text.indexOf(alt, i + 1); }
  return { alt, nr, von, bis };
}

/** Teil B §8: Senf-Punkt-Knöpfe = derselbe Sprachbefehl („Senf 2 übernehmen.“ / „Senf 2 falsch.“). */
export const senfText = (nr: number, art: 'uebernehmen' | 'falsch' | 'einarbeiten'): string => `Vorschlag ${nr} ${art === 'uebernehmen' ? 'übernehmen' : art}.`;

/** Gruppen je Untersuchung für die Anzeige (Nummern laufen über alle Untersuchungen). */
export function senfGruppen(p: SenfPunkt[] | undefined): { untersuchung: string; punkte: SenfPunkt[] }[] {
  const out: { untersuchung: string; punkte: SenfPunkt[] }[] = [];
  for (const x of p || []) {
    const g = out.find(o => o.untersuchung === x.untersuchung);
    if (g) g.punkte.push(x); else out.push({ untersuchung: x.untersuchung, punkte: [x] });
  }
  return out;
}

/** Kurztext eines Senf-Punkts: Befund (→ Ergebnis). */
export const senfZeile = (x: SenfPunkt): string => (x.befund || '') + (x.ergebnis ? (x.befund ? ' → ' : '') + x.ergebnis : '');

/** Teil B §8 STT-Hinweisliste: Senf-Fachwörter des Falls + die Senf-Befehle zusätzlich zu den festen Phrasen (chirp_3
 *  bewusst kurz: höchstens 20 Fall-Wörter). */
export function sttPhrasen<T extends { medical: string[]; chirp: string[] }>(basis: T, hinweise: string[] | undefined, nb: boolean): T {
  if (!nb) return basis;
  const h = (hinweise || []).filter(w => w && !basis.chirp.includes(w));
  const befehle = ['Vorschlag übernehmen', 'Vorschlag einarbeiten', 'Vorschlag falsch', 'Senf übernehmen', 'Senf in den Text übernehmen', 'Senf falsch', 'unverändert zur Voruntersuchung'];
  return { ...basis, medical: [...basis.medical, ...h, ...befehle], chirp: [...basis.chirp, ...h.slice(0, 20), ...befehle] };
}


// ── kaiscribe-grundgeruest-bau-c §12: Schreibarbeitsplatz (Ansicht der Damen; Logik = source_code/schreibplatz.py im Dienst) ──
export type SpStelle = { nr: number; zeile: number; text: string; a: number; e: number; herkunft: 'diktiert' | 'standard' | 'titel' | 'leer';
  ton: [number, number][]; original: string; umformuliert: boolean; ersetzt: boolean; vorher: string; gelb: boolean; rueckfrage: boolean; abschnitt: string };
export type SpPlan = { befehle: [number, number][]; abspielen: [number, number][] };
export type SpRegeln = { tempo: number[]; tempo_start: number; ruecksprung_s: number; spulen_s: number; tasten: Record<string, string>;
  fusschalter: Record<string, string>; rueckfrage_knopf: string; herkunft: Record<string, string> };
export type SpRisiko = { art: 'seite' | 'verneinung' | 'zahl' | 'einheit'; nr: number; zeile: number; satz: string; grund: string; ton: [number, number][]; anzeige: string };
export type SpAnsicht = { risiko?: SpRisiko[]; pruefzeilen?: string[]; v: number; version: number; zustand: string; hinweis: string; aenderung: ['+' | '-', string][]; zeilen: SpStelle[];
  zahlen: Record<string, number>; tooltips: string[]; plan: SpPlan; notizen: string[]; cas: string; ton: boolean; regeln: SpRegeln;
  rueckfragen: { zeile: number; text: string; frage: string; wer: string; zeit: string; v: number; offen: boolean }[] };
export type SpFallKurz = { tag: string; id: string; version: number; zustand: string; rueckfragen: number; ton: boolean; pruef?: string[] };

/** kaiscribe-senf-korrigieren-pruefzeile-n1: Übungsliste Prüfzeilen für den Schreibraum (nur_befund_regeln.json). */
export const SR_PRUEF = (regelnJson as unknown as { schreibraum_pruefzeilen?: { tun: string; faelle: { fall: string; pruefzeile: string; tun: string }[] } })
  .schreibraum_pruefzeilen || { tun: '', faelle: [] };

/** ≡ schreibplatz.ueberspringen: Abspielposition in einem Sprachbefehl → Ende des Befehls (Datei bleibt vollständig). */
export function spUeberspringen(t: number, plan: SpPlan | null | undefined): number {
  for (const [a, e] of plan?.befehle || []) if (a <= t && t < e) return e;
  return t;
}
/** ≡ schreibplatz.zeile_bei: Abspielen → Stelle (diktierte zuerst), sonst null. */
export function spStelleBei(z: SpStelle[], t: number): number | null {
  let beste: number | null = null;
  for (const x of z) for (const [a, e] of x.ton || []) if (a <= t && t < e) { if (x.herkunft === 'diktiert') return x.nr; if (beste === null) beste = x.nr; }
  return beste;
}
/** ≡ schreibplatz.ton_von: Klick auf eine Stelle → Ton-Beginn, sonst null. */
export const spTonVon = (x: SpStelle | undefined): number | null => (x && x.ton.length ? Math.min(...x.ton.map(t => t[0])) : null);
/** Stellen je Textzeile (für die Anzeige). */
export function spZeilen(z: SpStelle[]): SpStelle[][] {
  const out: SpStelle[][] = [];
  for (const x of z) { (out[x.zeile] ||= []).push(x); }
  return Array.from(out, x => x || []);
}
/** Nächste Tempo-Stufe (Taste schneller/langsamer). */
export function spTempo(stufen: number[], jetzt: number, richtung: 1 | -1): number {
  const s = [...(stufen && stufen.length ? stufen : [1])].sort((a, b) => a - b);
  const i = s.findIndex(x => Math.abs(x - jetzt) < 1e-6);
  const j = Math.max(0, Math.min(s.length - 1, (i < 0 ? s.indexOf(1) : i) + richtung));
  return s[j] ?? 1;
}

// ── Befund-Vorschau / Druckansicht (Georg 17.12.2026 „Ja“, kaiscribe-besprochenes-bauen-n1) ≡ nb_sitzung.py ──
const VORSCHAU_MUSTER = R.vorschau?.muster ? new RegExp(R.vorschau.muster, 'i') : null;
/** Vorschau für dieses Kürzel? (nur_befund_regeln.json → vorschau.kuerzel; rg an, kp aus) */
export const vorschauAn = (kuerzel: string): boolean => (R.vorschau?.kuerzel || []).map(k => k.toLowerCase()).includes((kuerzel || '').trim().toLowerCase());
/** Fuß: „bei ordnungsgemäßen Gelenkwinkeln“ bleibt bei Arthrodese/Material? (fuss_gelenkwinkel.kuerzel; ≡ nur_befund.fuss_gelenkwinkel_an) */
export const fussGelenkwinkelAn = (kuerzel?: string): boolean =>
  (regelnJson.fuss_gelenkwinkel?.kuerzel || []).includes((kuerzel || '').trim().toLowerCase());
/** Sprachbefehl „Vorschau“/„Druckansicht“ nur als eigener Satz aus dem Abschnitt nehmen → [Rest, gefunden] (≡ vorschau_heraus). */
export function vorschauHeraus(text: string): [string, boolean] {
  if (!VORSCHAU_MUSTER) return [text || '', false];
  const saetze = (text || '').split(/(?<=[.!?])\s+/).map(x => x.trim()).filter(Boolean);
  const rest: string[] = [];
  let gefunden = false;
  for (const x of saetze) {
    if (VORSCHAU_MUSTER.test(x.replace(/[.!?]+$/, '').trim())) gefunden = true; else rest.push(x);
  }
  return [gefunden ? rest.join(' ') : (text || ''), gefunden];
}
