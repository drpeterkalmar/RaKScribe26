// uebung_test.mjs — Web: KaiScribe-Übungsmodus (src/uebung.ts, kaiscribe-uebung-n1 25.11.2026), ohne Netz.
// HARTE SPERRE: im Übungsmodus fängt die App jeden Ausgang ab (Zwischenablage = Weg ins CAS, fremde fetch/XHR-Ziele,
// sendBeacon, WebSocket, window.open) – 0 echte Aufrufe. Erlaubt bleiben nur STT/Befund-KI/Drive-Schlüssel + Übungsdienst.
// Dazu: Quelltext-Prüfung, dass App.tsx im Übungsmodus nie kopiert/sendet, und der Dienst-Client.
//   cd web_app && node --experimental-strip-types --no-warnings uebung_test.mjs
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { geminiNoetig } from './src/llmAnbieter.ts';
import { uebungBasis, startTag, OHNE_FALL, sperreEinrichten, UebungDienst, ERLAUBTE_HOSTS, UEBUNG_BALKEN, abschnitte, ausAbschnitten, uebungWechselCode, UEBUNG_VERSION_EREIGNIS, geruestText, nurGeruest, ansichtText, markenEinsetzen, LIVE_MS } from './src/uebung.ts';

let fail = 0, n = 0;
const check = (ok, label, got) => { n++; if (!ok) fail++; console.log(ok ? 'PASS' : 'FAIL', '|', label, ok ? '' : `\n      got ${JSON.stringify(got)?.slice(0, 400)}`); };

// ── Übungsmodus erkennen ──
check(uebungBasis('https://drpeterkalmar.github.io/RaKScribe26/') === null, 'ohne ?uebung kein Übungsmodus');
check(uebungBasis('https://dexa.example.ts.net:8555/?uebung') === 'https://dexa.example.ts.net:8555', '?uebung → eigene Herkunft');
check(uebungBasis('https://drpeterkalmar.github.io/RaKScribe26/?uebung=https://dexa.example.ts.net:8555/x') === 'https://dexa.example.ts.net:8555', '?uebung=https://… → Dienst');
check(uebungBasis('https://x.github.io/?uebung=http://boese.example') === null, 'http-Dienst (nicht lokal) abgelehnt');
check(uebungBasis('http://localhost:5173/?uebung=http://127.0.0.1:8555') === 'http://127.0.0.1:8555', 'lokaler Test-Dienst erlaubt');

// ── Sperre an einem Attrappen-Fenster ──
const echt = [];
const DIENST = 'https://dexa.example.ts.net:8555';
const w = {
  location: { origin: 'https://drpeterkalmar.github.io' },
  fetch: async (u) => { echt.push(['fetch', String(u)]); return { ok: true, status: 200, json: async () => ({}) }; },
  XMLHttpRequest: class { open(m, u) { echt.push(['xhr', u]); } },
  WebSocket: class { constructor(u) { echt.push(['ws', u]); } },
  open: (u) => { echt.push(['open', u]); return {}; },
  navigator: {
    sendBeacon: (u) => { echt.push(['beacon', u]); return true; },
    clipboard: { writeText: async () => { echt.push(['clip', 'writeText']); }, write: async () => { echt.push(['clip', 'write']); } },
  },
};
const versuche = sperreEinrichten(w, DIENST);
check(sperreEinrichten(w, DIENST) === versuche, 'doppelt einrichten: dieselbe Sperre');

const AUSGAENGE = [
  'http://localhost:8765/whisper',                       // lokaler Whisper
  'http://127.0.0.1:8766/bruecke',                       // Brücke
  'https://plaza.ordi.local/wado?x',                     // Plaza
  'https://elga.gv.at/api',                              // ELGA
  'https://marc.example/upload', 'https://teleimage.example/x',
  'https://hooks.example/speechmagic',
  'https://api.telegram.org/bot/sendMessage',
  'https://evil.googleapis.com.example.com/x',           // ähnlicher Hostname
  'http://eu-speech.googleapis.com/v1/speech:recognize', // erlaubter Host, aber ohne https
  'https://drpeterkalmar.github.io/api/irgendwas',       // eigene Herkunft, aber API-Pfad
  'https://drpeterkalmar.github.io/api/korrektur',       // kaiscribe-uebung-n2: Korrektur NUR an den Übungsdienst
  'https://dexa.example.ts.net.boese.example/api/korrektur',
];
for (const ziel of AUSGAENGE) {
  let fehler = null;
  try { await w.fetch(ziel, { method: 'POST' }); } catch (e) { fehler = e; }
  check(fehler && String(fehler.message).includes(UEBUNG_BALKEN), `fetch gesperrt: ${ziel}`, fehler?.message);
}
let xf = null; try { new w.XMLHttpRequest().open('POST', 'http://127.0.0.1:8766/cas'); } catch (e) { xf = e; }
check(!!xf, 'XHR zu fremdem Ziel gesperrt');
let wf = null; try { new w.WebSocket('wss://x.example/socket'); } catch (e) { wf = e; }
check(!!wf, 'WebSocket gesperrt');
check(w.navigator.sendBeacon('https://x.example/log', 'daten') === false, 'sendBeacon gesperrt');
check(w.open('https://x.example/') === null, 'window.open fremd gesperrt');
let cf = 0;
await w.navigator.clipboard.writeText('Befund').catch(() => cf++);
await w.navigator.clipboard.write([]).catch(() => cf++);
check(cf === 2, 'Zwischenablage (Weg ins CAS) gesperrt: writeText + write');
check(echt.length === 0, 'SPERRE: 0 echte Aufrufe an gesperrte Ziele', echt);
check(versuche.length === AUSGAENGE.length + 6, 'jeder Versuch gezählt', versuche.length);

// erlaubte Ziele gehen durch
const ERLAUBT = ['https://oauth2.googleapis.com/token', 'https://eu-speech.googleapis.com/v1/speech:recognize',
  'https://eu-speech.googleapis.com/v2/projects/rakscribe/locations/eu/recognizers/_:recognize',
  'https://aiplatform.eu.rep.googleapis.com/v1/x', 'https://api.anthropic.com/v1/messages',
  'https://www.googleapis.com/drive/v3/files?q=x', DIENST + '/api/faelle?tag=20261123', DIENST + '/api/korrektur',
  'https://drpeterkalmar.github.io/RaKScribe26/assets/index.js'];
for (const z of ERLAUBT) await w.fetch(z, {});
check(echt.length === ERLAUBT.length && echt.every(([a], i) => a === 'fetch' && echt[i][1] === ERLAUBT[i]), 'erlaubte Ziele (STT, KI, Drive, Übungsdienst, Bundle) gehen durch', echt);
check(ERLAUBTE_HOSTS.length === 5, 'genau 5 erlaubte fremde Hosts', ERLAUBTE_HOSTS);

// ── Quelltext: alle Netz-Ziele der App sind abgedeckt, App.tsx sendet in der Übung nie ──
const src = (f) => readFileSync(new URL('./src/' + f, import.meta.url), 'utf8');
const app = src('App.tsx');
const hosts = new Set();
for (const f of ['stt.ts', 'gemini.ts', 'llmAnbieter.ts', 'net.ts', 'pipeline.ts', 'App.tsx']) {
  for (const m of src(f).matchAll(/https?:\/\/([a-z0-9.-]+)(?::\d+)?\//gi)) hosts.add(m[1]);
}
const unbekannt = [...hosts].filter(h => !ERLAUBTE_HOSTS.includes(h) && !['github.com', 'localhost'].includes(h));
check(unbekannt.length === 0, 'alle Netz-Ziele im Quelltext sind erlaubt oder gesperrt (github.com = EXE-Link, localhost = Whisper gesperrt)', unbekannt);
check(/if \(!text \|\| UEBUNG_BASIS\) return false;/.test(app), 'App: copyTextToClipboard im Übungsmodus sofort false (nie kopieren)');
check(/if \(UEBUNG_BASIS\) \{ await uebungAbgeben\(\); return; \}/.test(app), 'App: EOL im Übungsmodus = Abgabe in die Übungsablage');
check(/if \(UEBUNG_BASIS\) \{ setStatusText\('Übung: bitte diktieren/.test(app), 'App: Audio-Upload im Übungsmodus aus');
// kaiscribe-uebung-n2: Korrigieren im Browser, Lösung in drei Stufen, Handy-Knöpfe – die Korrektur geht NUR an den Dienst
check(app.includes('Korrektur speichern') && app.includes('korrVerwerfen') && app.includes('cas-blatt'), 'App: Korrigieren-Ansicht (CAS-Layout, Speichern, Verwerfen)');
// NACHTRAG Georg 09.12.2026 (kaiscribe-uebung-ordi-setting-n1): Lösung weiter zeigen (auch Handy), aber NICHT vergleichen
check(app.includes('Lösung zeigen') && app.includes('aria-label="Damals vidiert"') && app.includes('ohne Vergleich'),
  'App: „Lösung zeigen“ bleibt (damals vidierter Befund zum Nachlesen)');
check(!app.includes('<del') && !app.includes('<ins') && !app.includes('DiffText') && !app.includes('uebung-stufen-wahl')
  && !app.includes('1 · KaiScribe-Abgabe') && !app.includes('Übereinstimmung'),
  'App: kein Vergleich mit damals – keine Markierung, keine Stufen-Gegenüberstellung, keine Übereinstimmungs-Zahl');
// kaiscribe-uebung-ordi-setting-n1: Gerüst wie in der Ordi steht beim Öffnen im Befundfeld (Reset = dieses Gerüst)
check(/const g = geruestText\(fall\);\s*if \(g\) kompaktVorschlagSetzen\(g, true\);/.test(app),
  'App: Gerüst des Falls beim Öffnen ins Befundfeld (erster Vorschlag)');
check(app.includes('uebung-handyleiste') && />\s*Abgabe<\/button>/.test(app) && /> Diktat<\/button>/.test(app), 'App: Handy-Knöpfe „Diktat“ und „Abgabe“');
check(/e\.key === 'F12' && UEBUNG_BASIS/.test(app), 'App: F12 bleibt am PC');
const uts = src('uebung.ts');
check([...new Set((uts.match(/[`']\/api\/[a-z]+/g) || []).map(x => x.slice(1)))].sort().join() === '/api/abgabe,/api/anmelden,/api/befund,/api/bestand,/api/birads,/api/faelle,/api/fall,/api/korrektur,/api/live,/api/loesung,/api/nbziel,/api/notiz,/api/nurbefund,/api/schreibplatz,/api/stt,/api/tage',
  'Client: nur die bekannten Übungsdienst-Pfade (n2: /api/korrektur, cas-leistungen-n1: /api/befund, geruest-n2: /api/live, grundgeruest-bau-a: /api/nurbefund + /api/nbziel, bau-c: /api/schreibplatz, birads-auswahl-n1: /api/birads, nachdiktat-vidierliste-n1: /api/bestand, notiz-hermes-n1: /api/notiz)', uts.match(/[`']\/api\/[a-z]+/g));
check(app.includes('uebung-balken') && app.includes('{UEBUNG_BALKEN}'), 'App: roter Dauerbalken');
const main = src('main.tsx');
check(main.indexOf('sperreEinrichten(') > 0 && main.indexOf('sperreEinrichten(') < main.indexOf('createRoot('), 'main.tsx: Sperre VOR dem ersten Render');

// ── Dienst-Client ──
const rufe = [];
const fake = async (u, init = {}) => {
  rufe.push({ u, init });
  const pfad = new URL(u).pathname;
  const ant = {
    '/api/anmelden': [200, { token: 't1', kuerzel: 'kp', variante: 'anonym', stt_rest_s: 3600 }],
    '/api/tage': [200, { tage: ['20261123'], stt_rest_s: 3600 }],
    '/api/loesung': [403, { fehler: 'erst abgeben' }],
    '/api/stt': [200, { stt_rest_s: 3540, faktor: 2 }],
  }[pfad] || [404, {}];
  return { ok: ant[0] < 300, status: ant[0], json: async () => ant[1], blob: async () => new Blob(['PK']) };
};
const d = new UebungDienst(DIENST + '/', fake);
await d.anmelden('kp', 'geheim');
check(d.token === 't1' && d.kuerzel === 'kp' && d.variante === 'anonym', 'Client: Anmeldung');
await d.tage();
check(rufe.at(-1).init.headers.Authorization === 'Bearer t1' && rufe.at(-1).u === DIENST + '/api/tage', 'Client: Token im Kopf, Basis ohne //');
let lf = null; try { await d.loesung('20261123', 'RH12'); } catch (e) { lf = e.message; }
check(lf === 'Erst abgeben, dann Lösung', 'Client: Lösung vor Abgabe → Hinweis', lf);
await d.stt(30);
check(d.sttRestS === 3540 && JSON.parse(rufe.at(-1).init.body).sekunden === 30, 'Client: STT buchen');
check(!JSON.stringify(rufe).includes('geheim') || rufe[0].u.endsWith('/api/anmelden'), 'Client: Kennwort nur an /api/anmelden');
await d.korrektur('20261123', 'RH12', '## Knie\nKein Erguss.').catch(() => null);
check(rufe.at(-1).u === DIENST + '/api/korrektur' && rufe.at(-1).init.method === 'POST' && JSON.parse(rufe.at(-1).init.body).text.includes('Kein Erguss')
  && !('probe' in JSON.parse(rufe.at(-1).init.body)), 'Client: Korrektur an den Übungsdienst (ohne Probe-Kennzeichen)');
d.probe = true;
await d.korrektur('20261123', 'RH12', 'x').catch(() => null);
await d.abgabe('20261123', 'RH12', 'x', '').catch(() => null);
check(rufe.slice(-2).every(r => JSON.parse(r.init.body).probe === true), 'Client: Live-Probe kennzeichnet Abgabe + Korrektur als Testeintrag');
await d.korrekturHolen('20261123', 'RH12').catch(() => null);
check(rufe.at(-1).u === DIENST + '/api/korrektur?tag=20261123&id=RH12' && !rufe.at(-1).init.method, 'Client: Korrektur-Stand holen (GET)');

// ── Korrigieren: Befund in Abschnitte (Titel/Befund/Ergebnis) und zurück, ohne Verlust ──
const md = '## Kniegelenk rechts in 2 Ebenen\n\n## Befund:\nKein Erguss.\nGelenkspalt frei.\n\n## Ergebnis:\n1. Unauffällig.';
const ab = abschnitte(md);
check(ab.length === 3 && ab[0].titel === 'Kniegelenk rechts in 2 Ebenen' && !ab[0].teil && ab[0].text === ''
  && ab[1].teil && ab[1].text === 'Kein Erguss.\nGelenkspalt frei.' && ab[2].titel === 'Ergebnis:', 'Abschnitte: Titel, Befund, Ergebnis', ab);
check(ausAbschnitten(ab) === md, 'Abschnitte: verlustfrei zurück', ausAbschnitten(ab));
const kombi = 'Vorspann ohne Titel\n## **Hand links**\nText A\n## Hand rechts\n\n## Ergebnis\n1. x\n2. y\n';
check(ausAbschnitten(abschnitte(kombi)) === 'Vorspann ohne Titel\n\n## Hand links\nText A\n\n## Hand rechts\n\n## Ergebnis\n1. x\n2. y',
  'Abschnitte: Vorspann, Kombi-Titel, Fett-Titel', ausAbschnitten(abschnitte(kombi)));
const ab2 = abschnitte(md); ab2[1] = { ...ab2[1], text: 'Kleiner Erguss.' };
check(ausAbschnitten(ab2).includes('## Befund:\nKleiner Erguss.\n\n## Ergebnis:'), 'Abschnitte: Änderung landet im richtigen Teil');

// ── Gemini-Schlüsselprüfung sperrt die Aufnahme nur noch, wenn Gemini wirklich gebraucht wird (Spend cap 25.11.) ──
const ki = (o) => ({ anbieter: 'anthropic', korrektur: 'anthropic', modell: 'm', anthropicKey: 'k', fristMs: 45000, rueckfall: false, ...o });
check(geminiNoetig(ki({})) === false, 'Claude für Befund+Korrektur mit Schlüssel → Gemini-Prüfung sperrt nicht');
check(geminiNoetig(ki({ anthropicKey: '' })) && geminiNoetig(ki({ rueckfall: true })) && geminiNoetig(ki({ korrektur: 'gemini' }))
  && geminiNoetig(ki({ anbieter: 'gemini' })) && geminiNoetig(undefined), 'sonst (ohne Schlüssel, Rückfall an, Gemini eingestellt) wie bisher');

// ── Versionswahl (kaiscribe-uebung-versionen-n1, Georg 07.12.2026) ──
check(uebungWechselCode('https://d.ts.net:8555/v/3.33.19/?uebung&wechsel=Ab_c-12345678') === 'Ab_c-12345678', 'Wechsel-Code aus der Adresse');
check(uebungWechselCode('https://d.ts.net:8555/?uebung&wechsel=<script>') === null && uebungWechselCode('https://d.ts.net/?uebung') === null,
  'Wechsel-Code: nur token_urlsafe-Zeichen, sonst keiner');
{
  const aufrufe = [];
  const d = new UebungDienst('https://d.ts.net:8555', async (u, i) => { aufrufe.push([u, i]); return { ok: true, status: 200, json: async () => ({ token: 'T2', kuerzel: 'rg', variante: 'anonym', stt_rest_s: 100 }) }; });
  await d.wechselAnmelden('Ab_c-12345678');
  check(d.token === 'T2' && d.kuerzel === 'rg' && aufrufe[0][0] === 'https://d.ts.net:8555/api/anmelden'
    && JSON.parse(aufrufe[0][1].body).wechsel === 'Ab_c-12345678' && !('kennwort' in JSON.parse(aufrufe[0][1].body)),
  'Versionswechsel meldet mit dem Einmal-Code an (kein Kennwort)', aufrufe);
}
const require = createRequire(import.meta.url);
const UV = require('../tools/uebung/uebung_version.js');
const liste = [{ wahl: 'live', tag: '3.35.0', art: 'live', da: true }, { wahl: 'morgen', tag: null, art: 'morgen', da: false },
  { wahl: '3.33.19', tag: '3.33.19', art: 'aelter', da: true }, { wahl: '3.33.17', tag: '3.33.17', art: 'aelter', da: false }];
const ein = UV.eintraege(liste, '3.33.19', '3.33.19');
check(ein.map(e => e.label).join('|') === 'Heute live (3.35.0)|Morgen (keine neue Fassung freigegeben)|3.33.19|3.33.17'
  && ein[1].aus && !ein[0].aus && ein[2].on && !ein[0].on && ein[3].aus, 'Versionsleiste: Heute live · Morgen ausgegraut · ältere, Wahl markiert', ein);
check(UV.eintraege([{ wahl: 'morgen', tag: '3.36.0', da: true }], null, 'morgen')[0].label === 'Morgen (3.36.0)', 'Versionsleiste: Morgen mit Nummer');
check(UV.zielUrl('3.33.19', 'Ab_c-1', false) === '/v/3.33.19/?uebung&wechsel=Ab_c-1' && UV.zielUrl(null, null, true) === '/?uebung&probe',
  'Versionsleiste: Ziel-Adresse (Version + Einmal-Code, Probe bleibt)');
check(UV.brauchtWechsel({ aktiv: '3.33.19' }, '3.35.0') && !UV.brauchtWechsel({ aktiv: '3.35.0' }, '3.35.0') && !UV.brauchtWechsel(null, '3.35.0'),
  'Versionsleiste: nach Anmeldung auf die gewählte Version, sonst bleiben');
check(UV.neueVersion({ versionen: { live: '3.36.0' } }, '3.35.0', 'live') && !UV.neueVersion({ versionen: { live: '3.35.0' } }, '3.35.0', 'live')
  && !UV.neueVersion({ versionen: { live: '3.36.0' } }, '3.33.19', 'aelter') && !UV.neueVersion({ versionen: null }, '3.35.0', 'live'),
  '„Neue Version verfügbar“ nur, wenn Heute live offen ist und sich live geändert hat');
const uvQuelle = readFileSync('../tools/uebung/uebung_version.js', 'utf8');
check(!/https?:\/\//.test(uvQuelle) && !/navigator\.clipboard|sendBeacon|WebSocket|window\.open/.test(uvQuelle),
  'Versionsleiste redet nur mit dem Übungsdienst (keine Adressen, keine Zwischenablage)');
const appQ = readFileSync('src/App.tsx', 'utf8');
check(appQ.includes('uebung-version-wahl') && appQ.includes('UEBUNG_VERSION_EREIGNIS') && UEBUNG_VERSION_EREIGNIS === 'uebung-version'
  && uvQuelle.includes("addEventListener('uebung-version'"), '☰-Menü „Version“ öffnet die Versionsliste der Leiste');
check(/\{UEBUNG_BALKEN\} · KaiScribe \{APP_VERSION\}/.test(appQ), 'roter Balken nennt die Version');

// ── Gerüst wie in der Ordi (kaiscribe-uebung-ordi-setting-n1) ──
check(geruestText({ id: 'RH1', geruest: '  ## Becken\nLCE 23°  ' }) === '## Becken\nLCE 23°' && geruestText({ id: 'RH1' }) === ''
  && geruestText(null) === '', 'geruestText: Gerüst getrimmt, ohne Gerüst leer');
check(ansichtText({ id: 'RH1', ansicht: 'kompakt' }).startsWith('Kompakt') && ansichtText({ id: 'RH1', ansicht: 'voll' }).startsWith('Vollansicht')
  && ansichtText({ id: 'RH1' }) === '', 'ansichtText: Kompakt/Voll wie in der Ordi');

// ── Befund-Kette wie in der Ordi (kaiscribe-uebung-cas-leistungen-n1, Georg 11.12.2026) ──
{
  const { befundUeberDienst, KETTE_RUNDEN } = await import('./src/uebungKette.ts');
  const { OhneKi, OHNE_KI_ZEILE } = await import('./src/llmAnbieter.ts');
  const { SYS_MSG } = await import('./src/gemini.ts');
  const ctxLog = () => { const l = { status: [], pruef: [], ohne: [] };
    return [l, { status: t => l.status.push(t), pruefzeilen: z => l.pruef.push(...z), ohneKi: g => l.ohne.push(g) }]; };
  // Attrappe des Übungsdienstes: Runde 1 → zwei Prompts, Runde 2 (beide beantwortet) → fertig
  const aufrufe = [];
  const dienst = { befund: async (tag, id, diktat, antworten) => {
    aufrufe.push({ tag, id, diktat, antworten: { ...antworten } });
    if (!antworten.a || !antworten.b) return { fertig: false, system: 'SYS-DER-FASSUNG', prompts: [{ id: 'a', prompt: 'P-HWS' }, { id: 'b', prompt: 'P-SCHULTER' }] };
    return { fertig: true, fassung: '3.35.8', cas: 3, report: '## Halswirbelsäule in 2 Ebenen\n…', vorlagen: ['x'],
      hinweise: ['Schulter (Sono) bestellt, aber nicht diktiert – bitte prüfen'] };
  } };
  const modellRufe = [];
  const modell = async (p, s) => { modellRufe.push([p, s]); return 'ANTWORT-' + p; };
  const [l, ctx] = ctxLog();
  const out = await befundUeberDienst(dienst, '20261204', 'RH9', 'HWS … Schulter …', ctx, modell);
  check(out.startsWith('## Halswirbelsäule in 2 Ebenen') && aufrufe.length === 2 && aufrufe[1].antworten.a === 'ANTWORT-P-HWS'
    && aufrufe[1].antworten.b === 'ANTWORT-P-SCHULTER' && aufrufe[0].tag === '20261204' && aufrufe[0].id === 'RH9',
  'Kette: Dienst nennt Prompts → Modell im Browser → Antworten zurück → Befund der EXE-Kette', aufrufe);
  check(modellRufe.length === 2 && modellRufe.every(([, s]) => s === 'SYS-DER-FASSUNG'), 'Kette: Modell mit dem Systemtext der Fassung, je Prompt einmal', modellRufe);
  check(l.pruef.length === 1 && l.pruef[0].startsWith('Schulter (Sono) bestellt') && l.ohne.length === 0,
    'Kette: Prüfzeilen der EXE (CAS-Hinweise) als rote Prüfzeile', l);
  // ohne KI: OhneKi im Browser → {ohne_ki} an den Dienst, Ergebnis-Flag → ctx.ohneKi, OHNE_KI_ZEILE nicht doppelt
  const ant2 = [];
  const d2 = { befund: async (_t, _i, diktat, antworten) => { ant2.push({ ...antworten });
    return antworten.k ? { fertig: true, report: diktat, ohne_ki: antworten.k.ohne_ki, hinweise: [OHNE_KI_ZEILE] }
      : { fertig: false, system: '', prompts: [{ id: 'k', prompt: 'P' }] }; } };
  const sysGesehen = [];
  const [l2, ctx2] = ctxLog();
  const out2 = await befundUeberDienst(d2, 't', 'RH1', 'Knie rechts', ctx2, async (_p, s) => { sysGesehen.push(s); throw new OhneKi('zeit', 'gen'); });
  check(out2 === 'Knie rechts' && ant2[1].k.ohne_ki === 'zeit' && l2.ohne[0] === 'zeit' && l2.pruef.length === 0 && sysGesehen[0] === SYS_MSG,
    'Kette: KI nicht verfügbar → Diktat unformatiert + ohne-KI-Zeile einmal (wie EXE); leerer Systemtext → SYS_MSG', { ant2, l2 });
  // anderer Modell-Fehler bricht ab (kein stiller Befund), Dienst hängt → Fehler, Abbruch-Signal
  let f3 = '';
  try { await befundUeberDienst(d2, 't', 'RH1', 'x', ctxLog()[1], async () => { throw new Error('HTTP 500'); }); } catch (e) { f3 = e.message; }
  check(f3 === 'HTTP 500', 'Kette: anderer Modell-Fehler wird gemeldet (kein Befund)', f3);
  let f4 = '';
  const haengt = { befund: async () => ({ fertig: false, prompts: [{ id: 'a', prompt: 'P' }] }) };
  try { await befundUeberDienst(haengt, 't', 'RH1', 'x', ctxLog()[1], async () => 'A'); } catch (e) { f4 = e.message; }
  check(/kommt nicht weiter/.test(f4), 'Kette: Dienst fragt dieselben Prompts erneut → Fehler statt Endlosschleife', f4);
  let zaehl = 0, f5 = '';
  const immerNeu = { befund: async () => ({ fertig: false, prompts: [{ id: 'p' + (zaehl++), prompt: 'P' }] }) };
  try { await befundUeberDienst(immerNeu, 't', 'RH1', 'x', ctxLog()[1], async () => 'A'); } catch (e) { f5 = e.message; }
  check(/zu viele Runden/.test(f5) && zaehl === KETTE_RUNDEN, 'Kette: höchstens KETTE_RUNDEN Runden', [f5, zaehl]);
  const ab = new AbortController(); ab.abort();
  let f6 = null;
  try { await befundUeberDienst(dienst, 't', 'RH1', 'x', { ...ctxLog()[1], signal: ab.signal }, modell); } catch (e) { f6 = e; }
  check(f6?.name === 'AbortError', 'Kette: abgebrochener Lauf fragt den Dienst nicht mehr', f6?.name);
  // Client + App: /api/befund mit Antworten, App rechnet in der Übung über den Dienst, ohne Übung wie bisher
  const rufe = [];
  const cli = new UebungDienst('https://d.example', async (u, init) => { rufe.push([u, init]); return { ok: true, status: 200, json: async () => ({ fertig: true, report: 'R' }) }; });
  cli.token = 'T';
  const rr = await cli.befund('20261204', 'RH9', 'diktat', { ['a'.repeat(64)]: 'x' });
  const body = JSON.parse(rufe[0][1].body);
  check(rr.report === 'R' && rufe[0][0] === 'https://d.example/api/befund' && rufe[0][1].method === 'POST'
    && body.tag === '20261204' && body.id === 'RH9' && body.diktat === 'diktat' && body.antworten['a'.repeat(64)] === 'x'
    && rufe[0][1].headers.Authorization === 'Bearer T', 'Client: POST /api/befund mit Diktat und Antworten', rufe);
  check(/befundUeberDienst\(d, ueTagRef\.current, f\.id, text, ctx, undefined, g\)/.test(appQ) && /if \(!ueEXEKette\(\) \|\| !d \|\| !f\) return befundAusDiktat\(text, ctx\)/.test(appQ)
    && /: befundKette\(text, ctx\);/.test(appQ) && /\(t, signal\) => befundKette\(t, genKontext\(lauf, signal\)\)/.test(appQ),
  'App: Übung = EXE-Kette über den Dienst (Diktat und Befund aus Text), ohne Übung/Fall Web-Kette wie bisher');
  check(/ueEXEKette\(!!ziel \|\| ergaenzung\) \? async text => text/.test(appQ) && /ueEXEKette\(\) \? async t => t/.test(appQ),
    'App: in der Übung kein Call 0 / keine doppelte Fehlhör-Korrektur vor der EXE-Kette');
}

// ── kaiscribe-knie-ganzbein-n1 (Georg 11.12.2026, Übung 09.12. RH57: Knie diktiert → nur „Ganzbeinaufnahme“ oben, nicht fett) ──
{
  const G = '## Ganzbeinaufnahme im Stand\n\n## Befund\nHKA-Winkel rechts 179,2°.\n\n## Ergebnis\nRegelrechte Beinachse rechts.';
  const rg = { id: 'RH57', ansicht: 'voll', geruest: G }, kp = { id: 'RH57', ansicht: 'kompakt', geruest: G };
  check(nurGeruest(rg, G + '\n', '') === true, 'Gerüst-Modus: Vollansicht, unberührtes IB-Lab-Gerüst, noch kein Diktat → neuer Befund (EXE _nur_geruest)');
  check(nurGeruest(rg, G + '\nKniegelenk: Gonarthrose.', '') === false, 'Gerüst geändert → kein Gerüst-Modus (Ergänzung wie EXE)');
  check(nurGeruest(rg, G, 'Kniegelenk: Gonarthrose.') === false, 'links steht schon Diktat → kein Gerüst-Modus (Nachdiktat)');
  check(nurGeruest(rg, G, '', true) === false, 'Markierung im Gerüst → ersetzt (kein Gerüst-Modus, wie EXE)');
  check(nurGeruest(kp, G, '') === false, 'Kompakt (kp) → wie die EXE Ergänzung des Vorschlags, kein Gerüst-Modus');
  check(nurGeruest({ id: 'RH1', ansicht: 'voll' }, '', '') === false && nurGeruest(null, G, '') === false, 'ohne Gerüst/Fall → nie');
  check(/const geruest = !!UEBUNG_BASIS && nurGeruest\(ueFallRef\.current, structuredReportRef\.current, basis,/.test(appQ)
    && /einbauRef\.current = modus\(structuredReportRef\.current, geruest, !!einfuegeZielRef\.current, false, abgeschlossen\)/.test(appQ),
  'App: Aufnahme-Start fragt den Gerüst-Modus ab (vorher fest „false“ → Knie-Diktat als Ergänzung ans Ganzbein-Gerüst)');
  check(/const g = einbauRef\.current === 'geruest' \? geruestLaufRef\.current : ''/.test(appQ),
    'App: im Gerüst-Modus geht das Gerüst an die Ordi-Kette (Gerüst-Teile behalten wie die EXE)');
  check((appQ.match(/setReportView\('formatiert'\)/g) || []).length >= 4 && /sonst\(\);\s*\/\/[^\n]*\n[^\n]*\n\s*setReportView\('formatiert'\)/.test(appQ),
    'App: fertiger Befund/Ergänzung/Fall-Laden → Ansicht „Formatiert“ (Titel fett wie EXE, nicht „## …“)');
  const { befundUeberDienst } = await import('./src/uebungKette.ts');
  const gesehen = [];
  const d = { befund: async (tag, id, diktat, ant, geruest) => { gesehen.push(geruest); return { fertig: true, report: 'R' }; } };
  const ctx = { status: () => {}, pruefzeilen: () => {}, ohneKi: () => {} };
  await befundUeberDienst(d, 't', 'RH57', 'Knie', ctx, async () => 'x', G);
  await befundUeberDienst(d, 't', 'RH57', 'Knie', ctx, async () => 'x');
  check(gesehen[0] === G && gesehen[1] === undefined, 'Kette: Gerüst nur im Gerüst-Modus an den Dienst', gesehen);
  const rufe = [];
  const cli = new UebungDienst('https://d.example', async (u, o) => { rufe.push([u, o]); return { ok: true, status: 200, json: async () => ({ fertig: true }) }; });
  cli.token = 'T';
  await cli.befund('t', 'RH57', 'Knie', {}, G);
  await cli.befund('t', 'RH57', 'Knie', {});
  check(JSON.parse(rufe[0][1].body).geruest === G && !('geruest' in JSON.parse(rufe[1][1].body)), 'Client: geruest nur wenn gesetzt', rufe.map(r => r[1].body));
}

// kaiscribe-geruest-n2: Live-Check rechts – Bereiche vom Dienst (normalgeruest der Fassung), keine eigene JS-Logik
{
  const T = '## Knie\nPatella regelrecht. Kein Erguss.\n## Ergebnis\n1. Regelrecht.';
  const a = T.indexOf('Patella'), b = T.indexOf('Kein');
  const m = markenEinsetzen(T, [[b, b + 12]], [[a, a + 19]]);
  check(m.replace(/[\u0001-\u0003]/g, '') === T && m.includes('\u0002Patella regelrecht.\u0003') && m.includes('\u0001Kein Erguss.\u0003'),
    'markenEinsetzen: grau/farbig um genau die Bereiche, Text unverändert', m);
  check(markenEinsetzen(T, [[0, T.length]]) === T && markenEinsetzen(T, [[5, 3], [-1, 2], [0, 999]]) === T,
    'markenEinsetzen: ungültig/über Zeilen → keine Marke', markenEinsetzen(T, [[0, T.length]]));
  check(markenEinsetzen(T, [[a, b + 5]], [[b, b + 12]]).split('\u0003').length === 2, 'markenEinsetzen: Überlappung → nur der erste Bereich');
  check(LIVE_MS === 1500, 'Live-Check entprellt wie die EXE (1,5 s)');
  const app = readFileSync(new URL('./src/App.tsx', import.meta.url), 'utf8');
  check(/d\.live\(tag, f\.id, diktat\)/.test(app) && /liveLetzterRef\.current = null; setLiveMarken\(null\)/.test(app)
    && /markenEinsetzen\(structuredReport, liveMarken\.grau, liveMarken\.diktiert\)/.test(app),
    'App: Live-Stand vom Dienst, von Hand geändert → Live aus, Marken nur bei gleichem Text');
  const rufe = [];
  const cli = new UebungDienst('https://d.example', async (u, o) => { rufe.push([u, o]); return { ok: true, status: 200, json: async () => ({ text: 'X', grau: [], diktiert: [], hinweise: [], befehl: '' }) }; });
  cli.token = 'T';
  const lv = await cli.live('20261209', 'RH57', 'Alles unauffällig.');
  check(rufe[0][0].endsWith('/api/live') && JSON.parse(rufe[0][1].body).diktat === 'Alles unauffällig.' && lv.text === 'X',
    'Client: POST /api/live {tag, id, diktat}', rufe.map(r => r[0]));
}

// ── kaiscribe-startansicht-n1 (Georg 01.01.2027): Tag beim Anmelden, leere Nur-Befund-Ansicht vor dem ersten Fall ──
{
  const tage = ['20270101', '20261231', '20261230'];
  const info = { 20270101: { faelle: 0, rg: 0 }, 20261231: { faelle: 9, kp: 9, rg: 0 }, 20261230: { faelle: 20, kp: 5, rg: 15 } };
  check(startTag(tage, info, 'rg') === '20261230', 'Starttag: jüngster Tag mit Fällen dieses Arztes', startTag(tage, info, 'rg'));
  check(startTag(tage, info, 'kp') === '20261231', 'Starttag: je Kürzel');
  check(startTag([...tage].reverse(), info, 'rg') === '20261230', 'Starttag: Reihenfolge der Liste egal');
  check(startTag(tage, info, 'rg', '20261231') === '20261231', 'Starttag: von Hand gewählter Tag bleibt');
  check(startTag(tage, info, 'rg', '20250101') === '20261230', 'Starttag: gewählter Tag nicht mehr da → jüngster mit Fällen');
  check(startTag(tage, {}, 'rg') === '20270101' && startTag(tage, undefined, 'rg') === '20270101' && startTag([], info, 'rg') === undefined,
    'Starttag: gar keine Fälle bzw. alter Dienst ohne Zahlen → wie bisher der erste');
  const app = readFileSync(new URL('./src/App.tsx', import.meta.url), 'utf8');
  const py = readFileSync(new URL('../source_code/nb_sitzung.py', import.meta.url), 'utf8');
  check(OHNE_FALL === 'Bitte Fall wählen' && py.includes(`OHNE_FALL = "${OHNE_FALL}"`), 'Hinweis in Übung und Ordi gleich');
  check(/const nbAn = nbArzt && !!ueFall\?\.geruest_normal;/.test(app) && /const ohneFall = nbArzt && !ueFall;/.test(app)
    && /const nbSicht = nbAn \|\| ohneFall;/.test(app), 'App: nur die Ansicht gilt ohne Fall, gerechnet wird am offenen Fall');
  for (const f of ['const startRecording = async', 'const befundFertig = async', 'const nbLeiste ='])
    check(app.slice(app.indexOf(f), app.indexOf(f) + 140).includes('ohneFallGemeldet()'), `App: ohne Fall nur der Hinweis (${f})`);
}

console.log(`\n${n - fail}/${n} PASS`);
process.exit(fail ? 1 : 0);
