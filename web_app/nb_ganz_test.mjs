// nb_ganz_test.mjs — Web: Lauf „ganzes Diktat“ der Übung (kaiscribe-gross-schnell-n1, Karte #949), ohne Netz.
//   cd web_app && node --experimental-strip-types --no-warnings nb_ganz_test.mjs   (läuft in tests/offline/test_ganzes_diktat.py mit)
import { NbGanz, schnellster, nbStatus, klassMitnehmen, klassErgaenzen, handsaetze, hinweiseMitHand } from './src/nurBefund.ts';
import { endgueltig, OhneKi } from './src/llmAnbieter.ts';

let fail = 0;
const check = (ok, label, got) => { if (!ok) fail++; console.log(ok ? 'PASS' : 'FAIL', '|', label, ok ? '' : `\n      got ${JSON.stringify(got)}`); };
const schlaf = (ms, wert) => new Promise(ok => setTimeout(() => ok(wert), ms));
const P = (...ids) => ids.map(id => ({ id, prompt: id, ganz: true }));
/** Dienst-Attrappe: braucht die Antworten soll, danach fertig. */
const dienst = (...soll) => async (_evs, a) => {
  const offen = soll.filter(x => !(x in a));
  const ohne = Object.values(a).some(x => typeof x !== 'string');
  return { text: offen.length ? 'alt' : ohne ? 'alt' : 'neu', prompts: P(...offen), ganzes_diktat: { weg: offen.length ? 'wartet' : ohne ? 'ohne_ki' : 'neu' } };
};
const o = { zweitMs: 1000, pausenMs: [5], endgueltig };

{ // kaiscribe-handsatz-wortlaut-n1 (#969): welche Sätze kamen von Hand dazu?
  const st = { handsatz: true }, m = '## Hüfte\n\n## Befund\nSatz eins ist glatt. Satz zwei ist frei.\n\n## Ergebnis\nRegelrecht.';
  const hand = m.replace(' Satz zwei', ' Neu ist glatt. Auch neu. Satz zwei');
  const e = handsaetze(st, [m, null], hand, []);
  check(JSON.stringify(e) === '[{"art":"handsatz","text":"","saetze":["Neu ist glatt. Auch neu."]}]', 'eingefügte Sätze als ein Stück', e);
  check(handsaetze(st, [hand, null], hand.replace('Auch neu.', 'Auch neu. Drittens.'), e)[0].saetze.length === 2, 'früher Eingefügtes bleibt gemerkt');
  check(!handsaetze(st, [hand, null], m, e).length, 'von Hand wieder gelöscht → nicht mehr gemerkt');
  check(handsaetze(st, [m.replace('Satz eins ist glatt. ', ''), null], m, [])[0].saetze[0] === 'Satz eins ist glatt.', 'gleichlautender Gerüstsatz wieder eingefügt');
  check(!handsaetze(st, [m.replace('Satz eins ist glatt. ', ''), m], m, []).length, 'Strg+Z ist nichts von Hand Eingefügtes');
  check(!handsaetze({}, [m, null], hand, []).length, 'Fassung ohne Schalter (kp) → nichts mitschicken');
}
{ // Teile gleichzeitig
  const g = new NbGanz([1]); let auf = 0, max = 0;
  const st = await g.lauf({ prompts: P('a', 'b', 'c') }, {}, dienst('a', 'b', 'c'), async p => { max = Math.max(max, ++auf); await schlaf(20); auf--; return p.id; }, o);
  check(st?.text === 'neu' && max === 3, 'drei Teile laufen gleichzeitig', [st, max]);
}
{ // Aussetzer: weiter versuchen, nie der alte Befund als Ende
  const g = new NbGanz([1]); let n = 0; const m = [];
  const st = await g.lauf({ prompts: P('a') }, {}, dienst('a'), async () => { if (++n < 5) throw new OhneKi('Frist', 'gen'); return 'x'; }, { ...o, melden: () => m.push(g.fehler) });
  check(st?.text === 'neu' && n === 5 && m.join() === '1,2,3,4,0', 'KI antwortet erst beim 5. Versuch → geordneter Befund, Anzeige zählt mit', [st, n, m]);
}
{ // Dienst kurz weg
  const g = new NbGanz([1]); let n = 0; const d = dienst('a');
  const st = await g.lauf({ prompts: P('a') }, {}, async (e, a) => { if (++n < 3) throw new Error('Netz'); return d(e, a); }, async () => 'x', o);
  check(st?.text === 'neu' && n === 3, 'Übungsdienst kurz nicht erreichbar → noch einmal', [st, n]);
}
for (const grund of ['Schlüssel', 'HTTP 401']) {
  const g = new NbGanz([1]); let n = 0;
  const st = await g.lauf({ prompts: P('a') }, {}, dienst('a'), async () => { n++; throw new OhneKi(grund, 'gen'); }, o);
  check(st?.ganzes_diktat.weg === 'ohne_ki' && n === 1, `${grund}: Warten hilft nicht → sofort „noch nicht geordnet“`, [st, n]);
}
{ // Zweitaufruf neben einem hängenden
  let n = 0; const t0 = Date.now(); let weg = false;
  const x = await schnellster(sig => { const k = ++n; if (k === 1) { sig.addEventListener('abort', () => { weg = true; }); return schlaf(3000, 'langsam'); } return schlaf(10, 'schnell'); }, 30, new AbortController().signal);
  check(x === 'schnell' && n === 2 && weg && Date.now() - t0 < 1000, 'hängender Aufruf: der zweite zählt, der erste wird abgebrochen', [x, n, weg]);
  n = 0;
  check(await schnellster(async () => { n++; return 'ok'; }, 20, new AbortController().signal) === 'ok' && (await schlaf(50), n === 1), 'schnelle Antwort: kein zweiter Aufruf', n);
}
{ // Weiterdiktiert: gleicher Bedarf → weiterlaufen, anderer → abbrechen
  const g = new NbGanz([1]);
  const l = g.lauf({ prompts: P('a', 'b') }, {}, dienst('a', 'b'), async p => schlaf(p.id === 'a' ? 5 : 40, p.id), o);
  await schlaf(15);
  check(g.passt({ prompts: P('b') }, [1, 2]) && g.evs.length === 2 && !g.passt({ prompts: P('b', 'c') }, [1]) && !g.passt({ prompts: [] }, [1]), 'passt: nur wenn alle offenen Teile schon unterwegs sind');
  check((await l)?.text === 'neu', 'Lauf mit neuen Ereignissen fertig');
  const h = new NbGanz([1]); const w = h.lauf({ prompts: P('a') }, {}, dienst('a'), () => schlaf(5000, 'x'), o);
  await schlaf(5); h.abbrechen();
  check(await w === null, 'abgebrochen → nichts wird angezeigt');
}
const s = x => nbStatus({ aufnahme: false, pause: false, offen: 0, eolVorgemerkt: false, ...x });
check(s({ ordnet: true }).includes('wird noch geordnet') && s({ ordnet: true, versuche: 2, eolVorgemerkt: true }).includes('Versuch 3) · EOL vorgemerkt')
  && s({ ungeordnet: true }).includes('noch nicht geordnet') && s({}) === '✓ fertig' && s({ offen: 2, ordnet: true }).includes('eingearbeitet (2)'), 'Statuszeile: nie „fertig“, solange nicht geordnet');
{ // kaiscribe-klassifikation-erkennen-n1: Vorschlagszeile – nach einer Handänderung bleibt Übernommenes zurücknehmbar
  const k = { id: '0:garden:garden-iii', text: 'Garden III', grund: 'Varuskippung', gruppe: '0:garden:', titel: '', rueck: { e_neu: ['x (Garden III).'], e_alt: ['x.'] } };
  const m = klassMitnehmen([{ ...k, aktiv: true }, { ...k, id: '0:mayo:x', aktiv: false }]);
  check(m.length === 1 && m[0].fest && m[0].an && m[0].rueck.e_alt[0] === 'x.' && m[0].v.text === 'Garden III' && klassMitnehmen(undefined).length === 0, 'nur Übernommenes wird mitgenommen', m);
  const ab = klassErgaenzen(m, { art: 'klass', id: k.id, an: false, text: '' });
  check(ab.fest && !ab.an && ab.rueck === m[0].rueck, 'Rücknahme nach Handänderung bringt die Angaben mit', ab);
  const neu = { art: 'klass', id: '0:mayo:x', an: true, text: '' };
  check(klassErgaenzen(m, neu) === neu && klassErgaenzen([], ab) === ab && klassErgaenzen(m, { art: 'diktat', text: 'a' }).art === 'diktat', 'alles andere bleibt, wie es ist');
}
{ // kaiscribe-nachdiktat-grad-n1: von Hand getippt → Grad-Hinweis zum jetzigen Text, am Stand ändert sich nichts
  const alt = 'Grad im Befund geändert – „A“ steht unverändert im Ergebnis', neu = 'Grad im Ergebnis geändert – Beschreibung „B“ steht unverändert im Befund';
  const st = { text: 'T', hinweise: ['H', alt], nachdiktat: { aktiv: true, neu: false } }, hand = { text: 'T2', hinweise: ['H2', neu] };
  const gleich = (a, b) => JSON.stringify(a) === JSON.stringify(b);
  check(gleich(hinweiseMitHand(st, 'T2', hand), ['H', neu]), 'Grad-Hinweis beim Tippen ersetzt den alten, andere Hinweise bleiben');
  check(gleich(hinweiseMitHand(st, 'T', hand), st.hinweise) && gleich(hinweiseMitHand(st, 'T3', hand), st.hinweise), 'zurückgetippt oder weitergetippt: kein veralteter Hinweis');
  check(gleich(hinweiseMitHand({ ...st, nachdiktat: undefined }, 'T2', hand), st.hinweise) && gleich(hinweiseMitHand(null, 'T', hand), []), 'nur bei einem Befund aus der Vidierliste');
}
console.log(fail ? `${fail} FEHLER` : 'ALLE OK');
process.exit(fail ? 1 : 0);
