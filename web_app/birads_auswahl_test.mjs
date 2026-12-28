// birads_auswahl_test.mjs — Auswahlzeile bei der Brust-Auffälligkeit: nur Anzeige (kaiscribe-birads-auswahl-n1), ohne Netz.
//   cd web_app && node --experimental-strip-types --no-warnings birads_auswahl_test.mjs   (läuft in tests/offline/test_birads_auswahl.py mit)
// Merkmale erfunden (die echten Listen sind geschützt und nie im Repo).
import { biradsMitnehmen, biradsKlick, biradsZeile, biradsStelle, biradsPlatz, biradsEinsetzen } from './src/biradsAuswahl.ts';
import { nbMarken } from './src/nurBefund.ts';
import { reportToHtml } from './src/berichtHtml.ts';

let fail = 0;
const check = (ok, label, got) => { if (!ok) fail++; console.log(ok ? 'PASS' : 'FAIL', '|', label, ok ? '' : `\n      got ${JSON.stringify(got)}`); };
const w = (id, an = false, diktiert = false, mehr = {}) => ({ id, text: id, an, diktiert, ...mehr });
const zeile = (satz, nr = 0, mehr = {}) => ({ id: 'a'.repeat(16), titel: 'Herd links', satz, nr, mod: 'sono', hinweis: '', wahl: { form: ['wolkig'] },
  anker: { satz: 'Herd links.', art: 'herd', seite: 'links', uhr: '', k: 0 },
  merkmale: [{ id: 'form', name: 'Form', haupt: true, werte: [w('wolkig', true), w('kantig')] }, { id: 'farbe', name: 'Farbe', haupt: true, werte: [w('blau', true, true), w('grün', false, false, { unter: 'nicht blau' })] },
    { id: 'dazu', name: 'Dazu', haupt: false, werte: [w('punkte', true)] }], ...mehr });

const T = '## Mammasonographie\n\n## Befund\nVorher. Herd links. Nachher.\nHerd links.\n\n## Ergebnis\nHerd links.';
const z0 = zeile('Herd links.'), z1 = zeile('Herd links.', 1);
check(biradsStelle(T, z0) === T.indexOf('Herd links.') + 11 && biradsStelle(T, z1) > biradsStelle(T, z0) && biradsStelle(T, zeile('Fehlt.')) === -1, 'Stelle im Text');
const m = nbMarken(T, { diktiert: [[T.indexOf('Herd links.'), T.indexOf('Herd links.') + 11]] });
const html = biradsEinsetzen(reportToHtml(biradsPlatz(m, T, [z0, z1])), i => `[Z${i}]`);
check(html.includes('Vorher. <span class="ks-diktiert">Herd links.</span>[Z0] Nachher.') || html.includes('Vorher. <span class="ks-diktiert">Herd links.[Z0]</span> Nachher.'), 'Zeile steht direkt unter ihrem Satz', html);
check(html.includes('<p>Herd links.[Z1]</p>') && html.split('[Z').length === 3, 'zweite gleiche Stelle, nie im Ergebnis', html);
check(biradsEinsetzen(reportToHtml(biradsPlatz(m, T, [])), () => 'X') === reportToHtml(m), 'aus: Anzeige Zeichen für Zeichen wie bisher');
check(!/\u0007/.test(html), 'kein Platzhalter bleibt stehen');
const h = biradsZeile(z0, 0, { mehr: false, aus: false, titel: false });
check(h.includes('data-w="kantig"') && !h.includes('data-w="punkte"') && h.includes('mehr (1)') && h.includes('nicht blau:'), 'Hauptmerkmale sichtbar, Rest hinter „mehr“', h);
check(biradsZeile(z0, 0, { mehr: true, aus: false, titel: true }).includes('data-w="punkte"'), 'aufgeklappt');
check(!/<(?:div|p|ul|section)/.test(h), 'nur Elemente, die in einem Absatz stehen dürfen');
check(biradsZeile(zeile('x', 0, { titel: '<b>"' }), 0, { mehr: false, aus: true, titel: true }).includes('&lt;b&gt;&quot;'), 'Text wird nie als HTML eingesetzt');
check(biradsZeile(z0, 0, { mehr: false, aus: true, titel: false }).includes(' disabled'), 'gesperrt während der Verarbeitung');
check(biradsKlick(z0, 'form', 'kantig')?.an === true && biradsKlick(z0, 'form', 'wolkig')?.an === false, 'Klick wählt, zweiter nimmt zurück');
check(biradsKlick(z0, 'farbe', 'blau') === null && biradsKlick(z0, 'farbe', 'gibt es nicht') === null && biradsKlick(undefined, 'a', 'b') === null, 'Diktiertes und Unbekanntes: kein Ereignis');
check(biradsKlick(z0, '_mod', 'mammo')?.wert === 'mammo', 'Mammo | Sono');
const f = biradsMitnehmen({ an: true, pruef: [], zeilen: [z0] });
check(f.length === 1 && f[0].fest && f[0].satz_neu === 'Herd links.' && f[0].wahl.form[0] === 'wolkig' && biradsMitnehmen(undefined).length === 0, 'Handänderung: Zeile wird mitgenommen', f);

console.log(fail ? `\n${fail} FEHLER` : '\nalles grün');
process.exit(fail ? 1 : 0);
