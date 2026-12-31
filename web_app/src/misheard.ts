// misheard.ts — Fehlhör-Liste (misheard_words.json) für die Web-App.
// Gleiche Semantik wie source_code/misheard.py (EXE). Regeln NUR in der JSON pflegen.
//
//   auto-Regeln: deterministische Ersetzung (Wortgrenzen Unicode-sicher, Groß/Klein egal,
//                Leerzeichen tolerant) — läuft VOR Call 0, greift also auch ohne Gemini.
//   llm-Regeln : nur als Prompt-Hinweis (Call-0-Tabelle), weil kontextabhängig.
//   hint-Regeln: kaiscribe-fehlhoer-lernen-n1 – unsichere, nachts gelernte Verhörer: nie ersetzen, eigener
//                Prompt-Abschnitt „NICHT ersetzen“ + rote Prüfzeile (misheardHinweisZeilen). Sync: misheard.py.

export interface MisheardRule {
  hear: string[];
  mean: string;
  mode: 'auto' | 'llm' | 'hint';
  regex?: boolean;
  /** Muster über den ganzen Text: Regel greift nur, wenn nur_wenn vorkommt und nicht_wenn nicht. Sync: misheard.py _bedingt. */
  nur_wenn?: string;
  nicht_wenn?: string;
  show?: string[];
  mean_show?: string;
  note?: string;
  group?: 'stt' | 'jargon';
  source?: string;
}

export interface MisheardFile {
  version: string;
  rules: MisheardRule[];
}

export interface Compiled { re: RegExp; repl: string; ja?: RegExp; nein?: RegExp }

const B_LEFT = '(?<![\\p{L}\\p{N}_])';
const B_RIGHT = '(?![\\p{L}\\p{N}_])';

const escapeLiteral = (s: string): string =>
  s.trim().split(/\s+/).map(tok => tok.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('\\s+');

const regel = (r: MisheardRule, h: string, flags: string): RegExp =>
  new RegExp(B_LEFT + '(?:' + (r.regex ? h : escapeLiteral(h)) + ')' + B_RIGHT, flags);

export function compileMisheard(file: MisheardFile): Compiled[] {
  const out: Compiled[] = [];
  for (const r of file.rules) {
    if (r.mode !== 'auto') continue;
    for (const h of r.hear) out.push({
      re: regel(r, h, 'giu'), repl: r.mean,
      ...(r.nur_wenn ? { ja: new RegExp(r.nur_wenn, 'iu') } : {}), ...(r.nicht_wenn ? { nein: new RegExp(r.nicht_wenn, 'iu') } : {}),
    });
  }
  return out;
}

/** kaiscribe-fehlhoer-lernen-n1: rote Prüfzeilen für hint-Regeln, deren gehörter Text im Diktat steht (je Regel
 *  höchstens eine Zeile). Ersetzt wird nichts. Sync: misheard.py hint_pruefzeilen. */
export function misheardHinweisZeilen(text: string, file: MisheardFile): string[] {
  const zeilen: string[] = [];
  if (!text) return zeilen;
  for (const r of file.rules) {
    if (r.mode !== 'hint') continue;
    for (const h of r.hear) {
      const m = regel(r, h, 'iu').exec(text);
      if (m) {
        const z = `Möglicher Hörfehler: „${m[0].trim().split(/\s+/).join(' ')}“ – gemeint vielleicht „${r.mean_show ?? r.mean}“? Bitte prüfen (nicht automatisch ersetzt)`;
        if (!zeilen.includes(z)) zeilen.push(z);
        break;
      }
    }
  }
  return zeilen;
}

export function applyMisheard(text: string, compiled: Compiled[]): string {
  let t = text;
  for (const c of compiled) {
    if ((c.ja && !c.ja.test(t)) || c.nein?.test(t)) continue;
    t = t.replace(c.re, c.repl);
  }
  return t;
}

const fmt = (r: MisheardRule): string => {
  const shown = (r.show ?? r.hear).map(h => `"${h}"`).join(' / ');
  return `- ${shown} → "${r.mean_show ?? r.mean}"${r.note ? ` (${r.note})` : ''}`;
};

/** Prompt-Block für Call 0 (ersetzt die frühere handgepflegte Tabelle in App.tsx). */
export function misheardPromptBlock(file: MisheardFile): string {
  const stt = file.rules.filter(r => (r.group ?? 'stt') !== 'jargon' && r.mode !== 'hint');
  const jargon = file.rules.filter(r => r.group === 'jargon' && r.mode !== 'hint');
  const hint = file.rules.filter(r => r.mode === 'hint');
  return [
    '## BEKANNTE STT-FEHLER (automatisch korrigieren):',
    ...stt.map(fmt),
    '',
    '## PRAXIS-JARGON (Dr. Kalmar / Dr. Riegler Shortcut-Phrasen):',
    ...jargon.map(fmt),
    // kaiscribe-fehlhoer-lernen-n1: nur wenn es hint-Regeln gibt (sonst byte-gleich wie bisher)
    ...(hint.length ? ['', '## MÖGLICHE STT-FEHLER (NICHT ersetzen – wörtlich lassen, die Stelle wird zum Prüfen markiert):', ...hint.map(fmt)] : []),
  ].join('\n');
}
