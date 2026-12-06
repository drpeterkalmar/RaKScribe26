// misheard_hint_test.mjs — kaiscribe-fehlhoer-lernen-n1: Web-Engine für mode 'hint' (Prüfzeilen + Call-0-Block).
// Wird von tests/offline/test_fehlhoer_lernen.py aufgerufen und mit der Python-Engine verglichen (PY ≡ TS).
//
//   node --experimental-strip-types misheard_hint_test.mjs <liste.json> <texte.json>
import { readFileSync } from 'node:fs';
import { compileMisheard, applyMisheard, misheardHinweisZeilen, misheardPromptBlock } from './src/misheard.ts';

const file = JSON.parse(readFileSync(process.argv[2], 'utf8'));
const texte = JSON.parse(readFileSync(process.argv[3], 'utf8'));
const compiled = compileMisheard(file);
process.stdout.write(JSON.stringify({
  block: misheardPromptBlock(file),
  zeilen: texte.map(t => misheardHinweisZeilen(t, file)),
  ersetzt: texte.map(t => applyMisheard(t, compiled)),
}));
