// wortlaut_test.mjs — Reiter „Wortlautliste“ der Übung (kaiscribe-wortlaut-training-n1, Georg 20.12.2026), ohne Netz/Browser.
// Nur Klick + Diktat: Pause beendet die Aufnahme, nächste offene Zeile, Fortschritt je Schlüssel, Dienst-Client, harte Sperre.
//   cd web_app && node --experimental-strip-types --no-warnings wortlaut_test.mjs
import { readFileSync } from 'node:fs';
import { PausenWaechter, PAUSE_MS, OHNE_SPRACHE_MS, MAX_AUFNAHME_MS, rmsVon, fortschritt, blattFortschritt, naechsteOffene, zeilenArt,
  zeilenHinweise, wortGetroffen, WortlautDienst, codeAusHash, sagText, fehltText, umgeschaltet, hoerText, verstandenGruppen,
  textFortschritt, geuebtFortschritt, naechsteUngeuebte, ersteSeite, ortId, textRuf, suchen, weitereBeschreibungen } from './src/wortlaut/wortlaut.ts';

let fail = 0, n = 0;
const check = (ok, label, got) => { n++; if (!ok) fail++; console.log(ok ? 'PASS' : 'FAIL', '|', label, ok ? '' : `\n      got ${JSON.stringify(got)?.slice(0, 400)}`); };

// ── Pause beendet die Aufnahme (erst nach Sprache) ──
let w = new PausenWaechter(0.02);
const lauf = (bloecke) => bloecke.map(([rms, t]) => w.block(rms, t));
check(lauf([[0.001, 0], [0.001, 500], [0.001, 2000]]).every(x => x === 'weiter'), 'Stille vor dem Sprechen beendet nicht');
w = new PausenWaechter(0.02);
let r = lauf([[0.001, 0], [0.1, 300], [0.1, 800], [0.001, 900], [0.001, 900 + PAUSE_MS - 10], [0.001, 900 + PAUSE_MS]]);
check(r.slice(0, 5).every(x => x === 'weiter') && r[5] === 'pause', 'nach Sprache: Pause ≥ PAUSE_MS → Stopp', r);
w = new PausenWaechter(0.02);
r = lauf([[0.1, 0], [0.001, 100], [0.1, 900], [0.001, 1000], [0.001, 1000 + PAUSE_MS - 1]]);
check(r.every(x => x === 'weiter'), 'kurze Atempause (< PAUSE_MS) beendet nicht', r);
w = new PausenWaechter(0.02);
check(w.block(0, 0) === 'weiter' && w.block(0, OHNE_SPRACHE_MS) === 'leer', 'ganz ohne Sprache → leer (nichts senden)');
w = new PausenWaechter(0.02);
check(w.block(0.1, 0) === 'weiter' && w.block(0.1, MAX_AUFNAHME_MS) === 'max', 'Höchstdauer → Stopp');
check(PAUSE_MS <= 1500, 'Pause kurz genug fürs Tempo (≤ 1,5 s)', PAUSE_MS);
check(Math.abs(rmsVon(new Float32Array([0.5, -0.5])) - 0.5) < 1e-9 && rmsVon(new Float32Array(0)) === 0, 'Pegel (RMS)');

// ── Liste / Fortschritt ──
const z = (key, extra = {}) => ({ z: 1, nr: '1', region: 'Abdomen', befund: 'Steatosis hepatis', beschreibung: 'Die Leber <Grad> echoreich.', ergebnis: '<Grad> Steatosis hepatis.', key, l: 'abd', ...extra });
const b1 = { name: 'Kurzliste Georg', zeilen: [z('a'), z('b')] };
const b2 = { name: 'Abdomen', zeilen: [z('a'), z('c'), z('d'), z('e')] };
const liste = { blaetter: [b1, b2], leistungen: {} };
const stand = { a: { bestaetigt: true, diktat: 'x' }, c: { diktat: 'y' } };
check(JSON.stringify(fortschritt(liste, stand)) === JSON.stringify({ erledigt: 1, gesamt: 5 }), 'Fortschritt: gleiche Gruppe in Kurzliste + Blatt zählt einmal', fortschritt(liste, stand));
check(JSON.stringify(blattFortschritt(b2, stand)) === JSON.stringify({ erledigt: 1, gesamt: 4 }), 'Fortschritt je Blatt');
check(naechsteOffene(b2, stand, 'a') === 'd', 'nächste offene Zeile (übersprungen: erledigt + schon diktiert)', naechsteOffene(b2, stand, 'a'));
check(naechsteOffene(b2, stand, 'e') === 'd', 'nächste offene Zeile: am Ende von vorne', naechsteOffene(b2, stand, 'e'));
check(naechsteOffene({ name: 'x', zeilen: [z('a')] }, stand, 'a') === null, 'alles erledigt → keine');
const rechnet = new Set(['d']);
check([zeilenArt('a', stand, null, rechnet), zeilenArt('c', stand, null, rechnet), zeilenArt('d', stand, null, rechnet), zeilenArt('e', stand, 'e', rechnet), zeilenArt('b', stand, null, rechnet)].join() === 'erledigt,neu,rechnet,aufnahme,offen',
  'Farben: grün erledigt · neu · rechnet · Aufnahme · weiß offen');
const h = zeilenHinweise(z('a', { befund: 'Steatosis hepatis', beschreibung: 'Erhöhte Echogenität des Leberparenchyms.', ergebnis: '' }));
check(h[0] === 'Steatosis hepatis' && h.includes('Echogenität') && h.includes('Leberparenchyms') && !h.some(x => x.includes('<')), 'STT-Hinweise: Befund + Fachwörter, ohne Platzhalter', h);
check(wortGetroffen('Transparenzminderungen', 'Randständige Transparenzminderungen.') && !wortGetroffen('Transparenzminderungen', 'Transparenz Minderungen'), 'Wörter-Blatt: Wort getroffen?');
check(sagText(z('a', { sag: 'Mäßiggradige Steatosis hepatis.' })) === 'Sag z. B.: Mäßiggradige Steatosis hepatis.' && sagText({ ...z('w'), wort: true, befund: 'hautparallel' }) === 'Sag: hautparallel', 'Zeile zeigt einen fertigen Satz statt Platzhaltern');
check(fehltText(['Grad', 'Seite']) === 'Grad und Seite nochmal sagen' && fehltText(['Seite'], ['Seite']) === 'Seite nochmal sagen' && fehltText([]) === '' && fehltText(undefined) === '', 'Hinweis Grad/Seite fehlt');
{
  const s0 = { diktat: 'x', bestaetigt: true, normal: [{ satz: 'A.', weg: true }, { satz: 'B.', weg: false }] };
  const s1 = umgeschaltet(s0, 'A.');
  check(s1.normal[0].weg === false && s1.normal[1].weg === false && s1.bestaetigt === true && s0.normal[0].weg === true, 'Normalsatz umschalten: nur dieser, Bestätigung unverändert', s1);
}
const li = JSON.parse(readFileSync(new URL('../tools/uebung/wortlaut_liste.json', import.meta.url), 'utf-8'));
const ohne = li.blaetter.flatMap(b => b.zeilen).filter(x => !x.wort && (!x.sag || /[<>{}⟨⟩⟦⟧[\]…]/.test(x.sag)));
check(ohne.length === 0, 'Liste: jede Zeile hat einen sprechbaren Beispielsatz ohne Platzhalter', ohne.slice(0, 3));
check(codeAusHash('#c=abcdEFGH_-12') === 'abcdEFGH_-12' && codeAusHash('#c=<script>') === null && codeAusHash('') === null, 'Einmal-Code aus #c= (nur gültige Zeichen)');

// ── Dienst-Client ──
const rufe = [];
const fake = async (u, init = {}) => {
  rufe.push([u, init.method || 'GET', init.headers?.Authorization || '', init.body ? JSON.parse(init.body) : null]);
  if (u.endsWith('/api/anmelden')) return { ok: true, status: 200, json: async () => ({ token: 'T1', kuerzel: 'rg' }) };
  if (u.endsWith('/api/wortlaut/liste')) return { ok: false, status: 404, json: async () => ({ fehler: 'aus' }) };
  return { ok: true, status: 200, json: async () => ({ ok: true }) };
};
const d = new WortlautDienst('https://dexa.example.ts.net:8555/', fake);
await d.anmelden('rg', 'pw');
await d.bestaetigen('abdomen|leber|steatosis hepatis');
await d.befund('k', 'Diktat.', {});
await d.umschalten('k', 'Normale Lordose.', 'bleibt');
await d.satzNeu('k', 'B', 'Alt.', 'Neu.', 'neu');
check(rufe[3][0].endsWith('/api/wortlaut/aendern') && rufe[3][3].soll === 'bleibt' && rufe[4][3].teil === 'B' && rufe[4][3].alt === 'Alt.' && rufe[4][3].neu === 'Neu.', 'Ändern: Normalsatz bzw. EIN Satz an den eigenen Dienst', rufe.slice(3));
check(rufe[1][0] === 'https://dexa.example.ts.net:8555/api/wortlaut/bestaetigen' && rufe[1][2] === 'Bearer T1' && rufe[1][3].key === 'abdomen|leber|steatosis hepatis', 'Bestätigen mit Token an den eigenen Dienst', rufe[1]);
check(rufe[2][3].diktat === 'Diktat.' && rufe[2][0].endsWith('/api/wortlaut/befund'), 'Befund: Diktat an die Kette des Dienstes');
await d.umschalten('k', 'S.', 'bleibt', true); await d.satzSchreiben('k', 'N', 'S.', ''); await d.zurueck('k'); await d.verstehen('k', 'HTB', '', '{}');
check(rufe[5][3].trotzdem === true && !('trotzdem' in rufe[3][3]) && rufe[6][3].schreiben === true && rufe[6][3].neu === '' && rufe[7][3].zurueck === true
  && rufe[8][0].endsWith('/api/wortlaut/verstehen') && rufe[8][3].antwort === '{}', 'trotzdem / schreiben (leer) / Zurück / verstehen', rufe.slice(5));
{
  const p = (gehoert, verstanden, ganz) => ({ gehoert, verstanden, ganz, teil: '', satz: '' });
  const g = verstandenGruppen([p('HTB', 'H-TEP', 'x'), p('mäßig gerade', 'mäßiggradig', 'x'), p('a', 'b', 'y')]);
  check(g.length === 2 && g[0].text === 'gehört: HTB → verstanden: H-TEP · gehört: mäßig gerade → verstanden: mäßiggradig' && verstandenGruppen(undefined).length === 0, 'gehört → verstanden, je Aufnahme ein Knopf', g);
  check(hoerText({ andere: 'Meniskusriss', unklar: ['x'] }).startsWith('Andere Diagnose') && hoerText({ andere: '', unklar: ['HTB'] }).includes('HTB') && hoerText(null) === '', 'Hinweis andere Diagnose / unklar');
}
// ── „Alle Befunde“ (nur Text) + Aussprache (kaiscribe-wortlaut-alle-befunde-n1) ──
{
  const t = (bestaetigt) => ({ q: 'vorschlag', b: [], e: [], n: [], bestaetigt, zurueck: false });
  const a = { reihe: ['a', 'b', 'c'], texte: { a: t(true), b: t(false), c: t(false) }, aussprache: {}, geuebt: ['a'] };
  // ── eine Zeile je Diagnose (kaiscribe-wortlaut-zusammenfassen-n1) ──
  const zz = new Map([['s', z('s', { region: 'Hüfte/Becken', struktur: 'Symphyse', befund: 'Osteochondrose' })], ['i', z('i', { region: 'Hüfte/Becken', struktur: 'ISG', befund: 'SI-Gelenksarthrose' })],
    ['l', z('l', { region: 'LWS', struktur: 'Facettengelenke', befund: 'Spondylarthrose' })], ['n', z('n', { region: 'LWS', struktur: 'Facettengelenke', befund: 'Arthrose' })], ['o', z('o', { region: 'LWS', struktur: 'Knochen', befund: 'Osteopenie' })]]);
  const tx = (b, extra = {}) => ({ q: 'lehrbuch', b: [b], e: [], n: [], bestaetigt: false, zurueck: false, ...extra });
  const gr = { reihe: ['s', 'i', 'l', 'n', 'o'], aussprache: {}, geuebt: [], texte: { s: tx('Sklerosierung am Symphysenspalt.'), i: tx('Gelenkspalt der SI-Gelenke.'),
    l: tx('Verschmälerung.', { name: 'Facettengelenksarthrose, Spondylarthrose', reg: ['LWS', 'HWS'], str: ['Facettengelenke'], mehr: [['Arthrose (HWS)', 'Lehrbuch', ['Alte Fassung.']]] }),
    n: tx('Andere Fassung.'), o: tx('Strähnige Kalksalzminderung.'), x: tx('Nebenzeile', { bestaetigt: true }) } };
  check(textFortschritt(gr).gesamt === 5 && textFortschritt(gr).erledigt === 0, 'Fortschritt zählt Diagnosen, nicht Nebenzeilen', textFortschritt(gr));
  check(suchen(gr, zz, 'symphyse').join() === 's' && suchen(gr, zz, 'Fazetten').length === 0 && suchen(gr, zz, 'facetten hws').join() === 'l' && suchen(gr, zz, '').length === 5, 'Suche: Diagnose, Struktur, Beschreibung, Untersuchung');
  const wb = weitereBeschreibungen(gr, zz, 'l');
  check(wb.map(x => x.saetze[0]).join('|') === 'Alte Fassung.|Andere Fassung.|Strähnige Kalksalzminderung.' && wb[1].gleich && !wb[2].gleich, 'weitere Beschreibungen: gleiche Diagnose, gleiche Struktur, dann Rest der Region', wb);
  check(textRuf({ teil: 'K', alt: '' }, 'Bitte kürzer.', true).was === 'kommentar' && textRuf({ teil: 'E', alt: 'x', grad: 'hoch' }, 'y').grad === undefined
    && textRuf({ teil: 'B', alt: 'x', grad: 'hoch' }, 'y').grad === 'hoch' && textRuf({ teil: 'N', alt: 's', fuer: 'k' }, 'y').fuer === 'k', 'Kommentar wird nie Befundtext; Grad nur bei der Beschreibung');
  check(ortId({ teil: 'N', alt: 's', fuer: 'a' }) !== ortId({ teil: 'N', alt: 's', fuer: 'b' }), 'gleicher Normalsatz in zwei Untersuchungen ist nicht dieselbe Stelle');
  check(JSON.stringify(textFortschritt(a)) === '{"erledigt":1,"gesamt":3}' && ersteSeite(a) === 41, 'Alle Befunde: Fortschritt, erste offene Zeile im Bild');
  const g = new Set(['a', 'c']);
  check(JSON.stringify(geuebtFortschritt([...b2.zeilen, z('a')], g)) === '{"erledigt":2,"gesamt":4}' && naechsteUngeuebte(b2, g, 'a') === 'd' && naechsteUngeuebte(b2, new Set(['a', 'c', 'd', 'e']), 'a') === null,
    'Aussprache: geübt je Schlüssel einmal, nächste ungeübte Zeile');
  const vorher = rufe.length;
  await d.text('k', { was: 'passt' }); await d.text('k', { was: 'satz', teil: 'B', alt: 'Alt.', neu: 'Neu.' });
  await d.aussprache('k', { diktat: 'HTB' }); await d.aussprache('k', { entlernen: 'HTB' });
  const x = rufe.slice(vorher);
  check(x[0][0].endsWith('/api/wortlaut/text') && x[0][3].was === 'passt' && x[1][3].teil === 'B' && x[2][0].endsWith('/api/wortlaut/aussprache')
    && x[2][3].diktat === 'HTB' && !('was' in x[2][3]) && x[3][3].entlernen === 'HTB', 'Text und Aussprache gehen getrennte Wege', x);
}
let msg = '';
try { await d.liste(); } catch (e) { msg = e.message; }
check(msg === 'Die Wortlautliste ist gerade ausgeschaltet', 'Schalter aus → klare Meldung', msg);

// ── Quelltext: harte Sperre, nur Klick + Diktat, eigenständig ──
const app = readFileSync(new URL('./src/wortlaut/WortlautApp.tsx', import.meta.url), 'utf8');
check(/sperreEinrichten\(window/.test(app), 'Sperre wie die Übung (nur STT/Befund-KI/Drive/Dienst)');
check(!/clipboard|sendBeacon|window\.open|alert\(|confirm\(|prompt\(/.test(app), 'keine Zwischenablage/Dialoge/Fenster');
check(/onClick=\{\(\) => void tippen\(z\)\}/.test(app) && /stoppenRef\.current\(a\.key\)/.test(app), 'Zeile antippen = Aufnahme; Pause stoppt');
check(/bestaetigen\(vorige\)/.test(app), 'nächste Zeile antippen bestätigt die vorige');
check(/transcribeFullAudioWithGoogle/.test(app) && /applyMisheard/.test(app), 'gleiche Spracherkennung (chirp_3) + Fehlhör-Liste wie die Übung');
check(/versucheAnthropic\('gen'/.test(app), 'Beschreibungs-Schritt: Claude wie in der Übung');
check(/feldFertig\(\)/.test(app) && /ev\.key === 'Escape'/.test(app) && /trotzdem behalten/.test(app) && /trotzdem weg/.test(app) && /\+ Satz/.test(app), 'jeder Satz: schreiben, trotzdem, + Satz');
const css = readFileSync(new URL('./src/wortlaut/wortlaut.css', import.meta.url), 'utf8');
check(/min-height: 64px/.test(css) && /min-height: 44px/.test(css), 'Touch-Ziele groß (Zeile ≥ 64 px, Reiter ≥ 44 px)');
const haupt = readFileSync(new URL('./index.html', import.meta.url), 'utf8') + readFileSync(new URL('./src/App.tsx', import.meta.url), 'utf8');
check(!/wortlaut/i.test(haupt), 'Haupt-App (Ordi/Übung) kennt den Reiter nicht (eigener Bau)');

console.log(`\n${n - fail}/${n} grün`);
process.exit(fail ? 1 : 0);
