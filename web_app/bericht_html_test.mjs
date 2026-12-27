// bericht_html_test.mjs — „Formatiert“ zeigt dieselben Nummern wie der Befund (Georg 27.12.2026, Übung RH8: Punkt 4 stand als „1.“).
//   cd web_app && node --experimental-strip-types --no-warnings bericht_html_test.mjs
import { reportToHtml } from './src/berichtHtml.ts';
let fail = 0;
const check = (ok, label, got) => { if (!ok) fail++; console.log(ok ? 'PASS' : 'FAIL', '|', label, ok ? '' : got); };
/** Was der Browser anzeigt: je <li> die Nummer (value bzw. Zählung der Liste). */
const nummern = (html) => [...html.matchAll(/<ol>(.*?)<\/ol>/g)].flatMap(m => { let n = 0; return [...m[1].matchAll(/<li(?: value="(\d+)")?>/g)].map(x => (n = x[1] ? +x[1] : n + 1)); });
const G = '\u0004', E = '\u0003', D = '\u0002', R = '\u0005';
const kopf = '## Kniegelenk rechts in 2 Ebenen\n\n## Befund\nNormale Form.\n\n## Ergebnis\n';
let h = reportToHtml(kopf + `${G}1.${E} ${G}Gonarthrose.${E}\n${G}2.${E} ${G}Femoropatellararthrose.${E}\n${G}3.${E} ${G}Cyamella.${E}\n4. ${G}Gelenkerguss.${E}`);
check(JSON.stringify(nummern(h)) === '[1,2,3,4]' && (h.match(/<ol>/g) || []).length === 1, 'RH8: Nummern 1–3 markiert, 4 nicht → eine Liste 1 bis 4', h);
check(!/<p>[^<]*<span[^>]*>\d/.test(h) && !/\d\.<\/span>/.test(h), 'keine Nummer als Absatz', h);
h = reportToHtml(kopf + `1. A.\n2. B.\n${D}3. C.${E}\n${R}4.${E} D.\n5. E.`);
check(JSON.stringify(nummern(h)) === '[1,2,3,4,5]' && h.includes('<span class="ks-diktiert">C.</span>'), 'nachträglich eingefügter Punkt (Senf-Vorschlag, Farbe über Nummer und Text)', h);
check((h.match(/<span/g) || []).length === (h.match(/<\/span>/g) || []).length, 'Farbmarken bleiben paarig', h);
h = reportToHtml('## Ergebnis\n1. A.\n2. B.\n\n3. C.\n4. D.');
check(JSON.stringify(nummern(h)) === '[1,2,3,4]', 'Leerzeile in der Liste: Nummer kommt aus dem Text', h);
h = reportToHtml('## Ergebnis\nUnauffälliger Befund.\n- a\n- b');
check(h === '<h3>Ergebnis</h3><p>Unauffälliger Befund.</p><ul><li>a</li><li>b</li></ul>', 'übrige Darstellung unverändert', h);
console.log(fail ? `${fail} FEHLER` : 'ALLES GRÜN');
process.exit(fail ? 1 : 0);
