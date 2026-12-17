// druckansicht_test.mjs — Befund-Vorschau (Übung) ≡ source_code/druckansicht.py (kaiscribe-besprochenes-bauen-n1).
// Aufruf durch tests/offline/test_druckansicht.py:  node --experimental-strip-types --no-warnings druckansicht_test.mjs <faelle.json>
// Ausgabe: JSON {seiten: [...je Fall], heraus: [...je Satz]} – der Python-Test vergleicht wörtlich.
import { readFileSync } from 'node:fs';
import { druckSeiten } from './src/druckansicht.ts';
import { vorschauHeraus, vorschauAn } from './src/nurBefund.ts';
import { NORMAL, FETT } from './src/druckSchrift.ts';

const f = JSON.parse(readFileSync(process.argv[2], 'utf8'));
const out = {
  seiten: f.faelle.map(x => druckSeiten(x.text, x.kopf)),
  heraus: f.saetze.map(t => vorschauHeraus(t)),
  an: f.kuerzel.map(k => vorschauAn(k)),
  schrift: { NORMAL, FETT },
};
process.stdout.write(JSON.stringify(out));
