// kompakt_test.mjs — Web: KaiScribe Kompakt am Handy (src/kompakt.ts, kaiscribe-kompakt-handy-n1 05.12.2026), ohne Netz.
// Gate Python ≡ TS: dieselben Fälle wie source_code/kompakt.py (tests/offline/kompakt_gemeinsam.json, erzeugt mit
// tools/kompakt_testfaelle.py) + Testfälle (src/kompakt_faelle.json): synthetisch, Vorschlag ohne Modell, Schalter.
//   cd web_app && node --experimental-strip-types --no-warnings kompakt_test.mjs
import { readFileSync } from 'node:fs';
import { senfNachtrag, einfuegungenAnwenden, wertSetzen, werteLesen, lampe, lampeText, kopfText, rhText, pruefzeilen,
  ansichtWaehlen, vorschlagFuer, senfFuer, zustaendeFuer, senfSchluessel, PRUEF } from './src/kompakt.ts';

let fail = 0, n = 0;
const check = (ok, label, got) => { n++; if (!ok) fail++; if (!ok || process.env.ALLE) console.log(ok ? 'PASS' : 'FAIL', '|', label, ok ? '' : `\n      got ${JSON.stringify(got)?.slice(0, 600)}`); };
const G = JSON.parse(readFileSync(new URL('../tests/offline/kompakt_gemeinsam.json', import.meta.url), 'utf-8'));
const F = JSON.parse(readFileSync(new URL('./src/kompakt_faelle.json', import.meta.url), 'utf-8'));
const fall = Object.fromEntries(F.faelle.map(f => [f.id, f]));

// ── gemeinsame Fälle: TS = Python ──
for (const c of G.senf_nachtrag) {
  const f = fall[c.fall];
  const [einf, keys] = senfNachtrag(c.text, f.senf);
  check(JSON.stringify(einf) === JSON.stringify(c.einf), `senf_nachtrag ${c.fall}: Einfügungen = Python`, { ts: einf, py: c.einf });
  check(JSON.stringify(keys) === JSON.stringify(c.keys), `senf_nachtrag ${c.fall}: Schlüssel = Python`, { ts: keys, py: c.keys });
  const neu = einfuegungenAnwenden(c.text, einf);
  check(neu === c.neu, `einfuegungen_anwenden ${c.fall} = Python`, { ts: neu, py: c.neu });
  const [zw] = senfNachtrag(neu, f.senf, keys);
  check(JSON.stringify(zw) === JSON.stringify(c.zweiter), `senf_nachtrag ${c.fall}: zweiter Durchlauf = Python (nie doppelt)`, zw);
}
for (const c of G.wert_setzen) {
  const neu = wertSetzen(c.text, c.art, c.wert);
  check(neu === c.neu, `wert_setzen ${c.art} ${c.wert} = Python (${c.text.slice(0, 30).replace(/\n/g, ' ')})`, { ts: neu, py: c.neu });
}
for (const c of G.werte_lesen) check(JSON.stringify(werteLesen(c.text)) === JSON.stringify(c.werte), 'werte_lesen = Python', [werteLesen(c.text), c.werte]);
for (const c of G.pruefzeilen) check(JSON.stringify(pruefzeilen(c.text)) === JSON.stringify(c.zeilen), 'pruefzeilen = Python', pruefzeilen(c.text));
for (const c of G.lampe) {
  check(lampe(c.zustaende) === c.farbe, `lampe ${JSON.stringify(c.zustaende)} = ${c.farbe}`, lampe(c.zustaende));
  check(lampeText(c.zustaende, c.zeiten, c.gruende) === c.text, 'lampe_text = Python', [lampeText(c.zustaende, c.zeiten, c.gruende), c.text]);
}
for (const c of G.kopf) {
  check(kopfText(c.nr, c.labels) === c.kopf && rhText(c.nr) === c.rh, `kopf_text ${c.nr} = Python`, [kopfText(c.nr, c.labels), c.kopf]);
}
check(G.senf_nachtrag.length >= 27 && G.wert_setzen.length >= 16 && G.lampe.length >= 16, 'genug gemeinsame Fälle', Object.fromEntries(Object.entries(G).map(([k, v]) => [k, v.length])));

// ── Testfälle: synthetisch, vollständig, Brief-Abdeckung ──
const ids = F.faelle.map(f => f.id);
check(F.faelle.length >= 8, '≥ 8 Testfälle', ids);
for (const id of ['fuss-frog', 'becken-hippo', 'knie-koala', 'gws-squirrel', 'lws-rho', 'thorax', 'mammo-unauffaellig', 'mammo-auffaellig', 'mehrfach'])
  check(ids.includes(id), `Testfall ${id} vorhanden`, ids);
const alles = JSON.stringify(F);
check(!/\b20\d{9,11}\b/.test(alles) && !/\b9990\d{8}\b/.test(alles), 'keine echten Diktat-/Accession-Nummern in den Testfällen', alles.match(/\b20\d{9,11}\b|\b9990\d{8}\b/));
check(F.faelle.every(f => /^Test \d+ · /.test(f.kopf)), 'Kopfzeile „Test N · Untersuchung“ statt echter RH-Nummer', F.faelle.map(f => f.kopf));
check(F.faelle.every(f => f.vorschlag.startsWith('## ') && f.vorschlag.includes('## Befund') && f.vorschlag.includes('## Ergebnis')),
  'jeder Vorschlag mit Titel · Befund · Ergebnis', F.faelle.filter(f => !f.vorschlag.includes('## Ergebnis')).map(f => f.id));
check(fall['fuss-frog'].vorschlag.includes(PRUEF) && fall['fuss-frog'].vorschlag.includes('(IB Lab FROG)'), 'Fuß: FROG-Satz + ⚠-Widerspruch', fall['fuss-frog'].vorschlag);
check(!/\n\n[^#\n][^\n]*\(IB Lab FROG\)/.test(fall['fuss-frog'].vorschlag), 'Fuß: IB-Lab-Satz im Befund, kein eigener Absatz', fall['fuss-frog'].vorschlag);
check(fall['mammo-unauffaellig'].vorschlag.includes(PRUEF + 'Vorbefund vom 12.03.2025 übernommen') && fall['mammo-unauffaellig'].vorschlag.includes('Vara: 18'),
  'Mammo unauffällig: Vorbefund + ⚠ + Vara', fall['mammo-unauffaellig'].vorschlag);
{ // kaiscribe-kompakt-mammo-n1 (RH 60): Senf „Mammo“ + Sono → EIN Abschnitt, Langform-Titel, kein Gerüst, Absätze getrennt
  const pn = fall['mammo-plaza-name'].vorschlag;
  check((pn.match(/^## (?!Befund|Ergebnis)/gm) || []).length === 1 && pn.startsWith('## Mammographie beidseits und Mammasonographie beidseits\n')
    && !pn.includes('BI-RADS 1') && !pn.includes('## Mammo\n') && pn.includes('\nInspektion und Palpation: Unauffällig.\n')
    && pn.includes(PRUEF + 'Vorbefund vom 20.05.2024 übernommen') && fall['mammo-plaza-name'].ohne_senf === '',
  'Mammo + Sono, Senf „Mammo“: ein Abschnitt, Langform-Titel, kein Gerüst, rote Vorbefund-Zeile', pn);
  check(werteLesen(pn).acr === 'C' && werteLesen(pn).birads === '2', 'Mammo: Leiste = Text (ACR: 3 → C, BI-RADS 2)', werteLesen(pn));
}
check(fall['mammo-auffaellig'].vorschlag.includes('BI-RADS 4') && !fall['mammo-auffaellig'].vorschlag.includes('Vorbefund') && fall['mammo-auffaellig'].vorschlag.includes('Vara: 81'),
  'Mammo auffällig: BI-RADS 4, Vara 81, keine Vorbefund-Übernahme', fall['mammo-auffaellig'].vorschlag);
check(!/empfohlen/.test(fall['mammo-auffaellig'].vorschlag + fall['lws-rho'].vorschlag), 'keine erfundene Empfehlung im Vorschlag');
check((fall['mehrfach'].vorschlag.match(/^## (?!Befund|Ergebnis)/gm) || []).length === 2, 'Mehrfach: zwei Titel', fall['mehrfach'].vorschlag);
check(fall['lws-rho'].vorschlag.includes('Rho'), 'LWS: Rho-Zeile', fall['lws-rho'].vorschlag);
check(!fall['thorax'].ibl.length && fall['fuss-frog'].ibl.includes('FROG') && fall['becken-hippo'].ibl.includes('HIPPO'), 'IB Lab erwartet je Region (Thorax keins)');

// ── Schalter „Senf kommt später“ / „Vara fällt aus“ ──
const fu = fall['fuss-frog'], ma = fall['mammo-unauffaellig'];
const aus = { senfSpaeter: false, varaAus: false };
check(vorschlagFuer(fu, { ...aus, senfSpaeter: true }, false) === fu.ohne_senf && fu.ohne_senf !== fu.vorschlag, 'Senf später: erst ohne Senf (Gerüst + IB Lab)');
check(lampe(zustaendeFuer(fu, { ...aus, senfSpaeter: true }, false).z) === 'gelb', 'Senf später: Lämpchen gelb');
check(lampe(zustaendeFuer(fu, aus, true).z) === 'gruen', 'Senf da + IB Lab eingebaut: grün');
check(lampe(zustaendeFuer(fall['thorax'], aus, true).z) === 'gruen' && zustaendeFuer(fall['thorax'], aus, true).z.ibl === 'nicht', 'Thorax: IB Lab nicht zuständig, grün');
const va = { ...aus, varaAus: true };
check(lampe(zustaendeFuer(ma, va, true).z) === 'rot' && !vorschlagFuer(ma, va, true).includes('Vara:'), 'Vara fällt aus: rot, keine Vara-Zeile', vorschlagFuer(ma, va, true));
check(lampeText(zustaendeFuer(ma, va, true).z, {}, zustaendeFuer(ma, va, true).gruende).includes('Vara ✗ kein Ergebnis'), 'Vara-Ausfall im Lämpchen-Text');
check(!senfFuer(ma, va).some(b => b.vara.length) && senfFuer(ma, aus).some(b => b.vara.length), 'Senf-Bausteine ohne Vara beim Ausfall');
// Feld geändert, dann kommt der Senf: Text bleibt, nur ⚠-Zeilen
const peter = fu.ohne_senf.replace('## Ergebnis', 'Diktiert: Weichteile unauffällig.\n\n## Ergebnis');
const [einf] = senfNachtrag(peter, fu.senf);
const neu = einfuegungenAnwenden(peter, einf);
check(einf.length > 0 && einf.every(([, z]) => z.startsWith('⚠')) && peter.split('\n').every(z => neu.split('\n').includes(z)),
  'Senf nach Änderung: Peters Text bleibt, nur ⚠-Zeilen dazu', neu);
const [nochmal] = senfNachtrag(fu.vorschlag, fu.senf, senfSchluessel(fu.senf));
check(nochmal.length === 0, 'schon gezeigte Senf-Punkte kommen nicht noch einmal', nochmal);

// ── Ansicht ──
check(ansichtWaehlen('https://drpeterkalmar.github.io/RaKScribe26/?ansicht=kompakt', null) === 'kompakt', '?ansicht=kompakt → Kompakt');
check(ansichtWaehlen('https://drpeterkalmar.github.io/RaKScribe26/', null) === 'voll', 'ohne Link/Wahl → Standard-Ansicht bleibt');
check(ansichtWaehlen('https://x/?ansicht=voll', 'kompakt') === 'voll' && ansichtWaehlen('https://x/', 'kompakt') === 'kompakt', 'Link vor gemerkter Wahl, Wahl gemerkt');

console.log(`${fail ? 'FAIL' : 'PASS'} | kompakt_test: ${n - fail}/${n}`);
process.exit(fail ? 1 : 0);
