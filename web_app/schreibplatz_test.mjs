// schreibplatz_test.mjs — Web: Schreibraum (Übung) kaiscribe-grundgeruest-bau-c §12, ohne Netz.
// Gleiche Regeln wie source_code/schreibplatz.py (ueberspringen/zeile_bei/ton_von) + Wortzeitstempel aus der chirp_3-Antwort.
//   cd web_app && node --experimental-strip-types --no-warnings schreibplatz_test.mjs
import { readFileSync } from 'node:fs';
import { spUeberspringen, spStelleBei, spTonVon, spZeilen, spTempo } from './src/nurBefund.ts';
import { sttSekunden, woerterAus } from './src/stt.ts';

let fail = 0, n = 0;
const check = (ok, label, got) => { n++; if (!ok) fail++; console.log(ok ? 'PASS' : 'FAIL', '|', label, ok ? '' : `\n      got ${JSON.stringify(got)?.slice(0, 400)}`); };

const plan = { befehle: [[3.288, 6.0], [6.5, 8.5]], abspielen: [[0, 3.288], [6, 6.5], [8.5, 11.5]] };
check(spUeberspringen(7.0, plan) === 8.5 && spUeberspringen(1.0, plan) === 1.0, 'Befehl beim Abspielen übersprungen (≡ ueberspringen)');
const st = (nr, zeile, herkunft, ton) => ({ nr, zeile, text: 'x', a: 0, e: 1, herkunft, ton, original: '', umformuliert: false, ersetzt: false, vorher: '', gelb: false, rueckfrage: false, abschnitt: '' });
const Z = [st(0, 0, 'titel', []), st(1, 1, 'standard', [[0, 3.3]]), st(2, 1, 'diktiert', [[0, 3.3]]), st(3, 3, 'diktiert', [[9, 11]])];
check(spStelleBei(Z, 1) === 2 && spStelleBei(Z, 10) === 3 && spStelleBei(Z, 7) === null, 'Abspielen → Stelle, diktierte zuerst (≡ zeile_bei)');
check(spTonVon(Z[3]) === 9 && spTonVon(Z[0]) === null, 'Klick → Ton-Beginn (≡ ton_von)');
check(JSON.stringify(spZeilen(Z).map(z => z.map(x => x.nr))) === '[[0],[1,2],[],[3]]', 'Stellen je Zeile');
check(spTempo([0.75, 1, 1.25], 1, 1) === 1.25 && spTempo([0.75, 1, 1.25], 0.75, -1) === 0.75 && spTempo([0.75, 1, 1.25], 0.9, -1) === 0.75, 'Tempo-Stufen');
check(sttSekunden('1.200s') === 1.2 && sttSekunden({ seconds: '2', nanos: 500000000 }) === 2.5 && sttSekunden(undefined) === 0, 'Google-Dauer → Sekunden');
const w = woerterAus({ results: [{ alternatives: [{ transcript: 'a b', words: [{ word: 'Kleiner', startOffset: '0.1s', endOffset: '0.5s' }, { word: 'Erguss', startOffset: { seconds: 0, nanos: 600000000 }, endOffset: '1s' }] }] }, { alternatives: [{ transcript: '' }] }] });
check(JSON.stringify(w) === JSON.stringify([{ w: 'Kleiner', von: 0.1, bis: 0.5 }, { w: 'Erguss', von: 0.6, bis: 1 }]), 'Wortzeitstempel aus chirp_3-Antwort', w);
const stt = readFileSync('./src/stt.ts', 'utf8');
check(/enableWordTimeOffsets: true/.test(stt) && /if \(data\.error && woerter\) data = await \(await anfrage\(false\)\)\.json\(\)/.test(stt),
  'Wortzeitstempel nur auf Wunsch; abgelehnt → gleicher Aufruf ohne (Text unverändert)');
const app = readFileSync('./src/App.tsx', 'utf8');
check(/transcribeAudio\(wav, true, \{ \.\.\.sttKontext\(lauf\), woerter \}\)/.test(app) && (app.match(/woerter \}\)/g) || []).length === 1,
  'nur der Nur-Befund-Abschnitt fragt Wortzeitstempel an (Ordi-/Web-Weg unverändert)');
check(/spTonHoch\(ueTag, f\.id, j\.sp_version, wavFromInt16\(ton\)\)/.test(app), 'Abgabe legt die ganze Aufnahme ab (Datei vollständig)');
const sp = readFileSync('./src/Schreibplatz.tsx', 'utf8');
check(!/clipboard|navigator\.sendBeacon|window\.open/.test(sp), 'Schreibraum (Übung) kopiert/sendet nichts');
console.log(`\n${n - fail}/${n} ${fail ? 'FEHLER' : 'grün'}`);
process.exit(fail ? 1 : 0);
