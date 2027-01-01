// KaiScribe-Übungsmodus (kaiscribe-uebung-n1, Peter/Georg 25.11.2026): ein vergangener Ordi-Tag zum Üben – „nichts wird
// irgendwo hin geschickt“. Die Fälle kommen zur Laufzeit vom Übungsdienst auf der Ordi-VM (nur Tailnet, Anmeldung je
// Kürzel kp/rg), nie aus dem Bundle (öffentlich auf GitHub Pages).
//
// HARTE SPERRE (im Code, keine Einstellung): Im Übungsmodus darf die App nur noch mit der Spracherkennung (Google),
// der Befund-KI (Claude maskiert / Gemini EU), dem Schlüssel-Nachladen (Drive, nur lesen) und dem Übungsdienst reden.
// Alles andere – Zwischenablage (der Weg ins CAS), sendBeacon, WebSocket, XHR/fetch zu anderen Zielen (lokaler Whisper,
// Brücke, Plaza …), window.open – wird abgefangen, nicht ausgeführt und gezählt. Test: web_app/uebung_test.mjs.
import type { NbEreignis, NbStand, NbZiel, SpAnsicht, SpFallKurz } from './nurBefund.ts';
import type { HermesEintrag, HermesTeilung } from './notizHermes.ts';

export const UEBUNG_BALKEN = 'ÜBUNG – nichts wird gesendet';
export const UEBUNG_KUERZEL = ['kp', 'rg'] as const;

// Ziele, die im Übungsmodus erreichbar bleiben (Host genau, https)
export const ERLAUBTE_HOSTS = [
  'oauth2.googleapis.com',            // STT-Token
  'eu-speech.googleapis.com',         // Live-Anzeige + chirp_3 (EU)
  'aiplatform.eu.rep.googleapis.com', // Gemini EU (Korrektur/Rückfall)
  'api.anthropic.com',                // Claude Sonnet maskiert (Befund-KI)
  'www.googleapis.com',               // Drive: Claude-Schlüssel nachladen (nur lesen)
];

/** ?uebung (Dienst = eigene Herkunft, App vom Übungsdienst ausgeliefert) bzw. ?uebung=https://… (App von Pages,
 *  Dienst im Tailnet). null = kein Übungsmodus. Nur https (oder http auf localhost für Tests). */
export function uebungBasis(href: string): string | null {
  let u: URL;
  try { u = new URL(href); } catch { return null; }
  if (!u.searchParams.has('uebung')) return null;
  const wert = (u.searchParams.get('uebung') || '').trim();
  if (!wert || wert === '1') return u.origin;
  try {
    const d = new URL(wert);
    const lokal = d.hostname === 'localhost' || d.hostname === '127.0.0.1';
    if (d.protocol !== 'https:' && !(lokal && d.protocol === 'http:')) return null;
    return d.origin;
  } catch {
    return null;
  }
}

/** kaiscribe-uebung-versionen-n1: Ereignis, mit dem das ☰-Menü die Versionsliste der Versionsleiste
 *  (/uebung-version.js, vom Übungsdienst in jede Version eingehängt) öffnet. */
export const UEBUNG_VERSION_EREIGNIS = 'uebung-version';

/** Einmal-Code nach einem Versionswechsel (?wechsel=…) – nur Zeichen eines token_urlsafe, sonst null. */
export function uebungWechselCode(href: string): string | null {
  try {
    const c = new URL(href).searchParams.get('wechsel') || '';
    return /^[A-Za-z0-9_-]{8,64}$/.test(c) ? c : null;
  } catch {
    return null;
  }
}

export type Versuch = { art: string; ziel: string };

/** Sperre an einem Fenster-Objekt (Browser: window; Test: Attrappe) einrichten. Gibt die Liste der abgefangenen
 *  Versuche zurück (live). Doppelt einrichten ist harmlos. */
export function sperreEinrichten(w: Record<string, unknown>, dienst: string): Versuch[] {
  const g = w as unknown as {
    __uebungSperre?: Versuch[]; fetch?: typeof fetch; navigator?: { sendBeacon?: unknown; clipboard?: Record<string, unknown> };
    XMLHttpRequest?: { prototype: { open: (...a: unknown[]) => unknown } }; WebSocket?: unknown; open?: unknown;
    location?: { origin?: string };
  };
  if (g.__uebungSperre) return g.__uebungSperre;
  const versuche: Versuch[] = [];
  g.__uebungSperre = versuche;
  const dienstHerkunft = new URL(dienst).origin;
  const eigen = g.location?.origin || '';
  const erlaubt = (ziel: string): boolean => {
    let u: URL;
    try { u = new URL(ziel, eigen || dienstHerkunft); } catch { return false; }
    if (u.origin === dienstHerkunft) return true;
    if (eigen && u.origin === eigen && !u.pathname.startsWith('/api/')) return true;   // App-Dateien (Bundle) der eigenen Herkunft
    return u.protocol === 'https:' && ERLAUBTE_HOSTS.includes(u.hostname);
  };
  const gesperrt = (art: string, ziel: string) => {
    versuche.push({ art, ziel: String(ziel).slice(0, 120) });
    return new Error(`${UEBUNG_BALKEN} (${art} gesperrt)`);
  };
  const echtesFetch = g.fetch;
  if (echtesFetch) {
    g.fetch = ((input: RequestInfo | URL, init?: RequestInit) => {
      const ziel = typeof input === 'string' ? input : input instanceof URL ? input.href : (input as Request).url;
      if (!erlaubt(ziel)) return Promise.reject(gesperrt('fetch', ziel));
      return echtesFetch.call(w, input, init);
    }) as typeof fetch;
  }
  const xhr = g.XMLHttpRequest;
  if (xhr?.prototype?.open) {
    const echtOpen = xhr.prototype.open;
    xhr.prototype.open = function (this: unknown, ...a: unknown[]) {
      if (!erlaubt(String(a[1]))) throw gesperrt('xhr', String(a[1]));
      return echtOpen.apply(this, a);
    };
  }
  if (g.navigator) {
    if ('sendBeacon' in g.navigator) {
      try {
        Object.defineProperty(g.navigator, 'sendBeacon', { configurable: true, value: (z: string) => { gesperrt('beacon', z); return false; } });
      } catch { /* schreibgeschützt: bleibt, App nutzt sendBeacon nicht */ }
    }
    const cb = g.navigator.clipboard;
    if (cb) {
      for (const k of ['write', 'writeText']) {
        try {
          Object.defineProperty(cb, k, { configurable: true, value: () => Promise.reject(gesperrt('zwischenablage', k)) });
        } catch { /* Attrappe ohne defineProperty */ }
      }
    }
  }
  if (g.WebSocket) {
    g.WebSocket = function (ziel: string) { throw gesperrt('websocket', ziel); } as unknown;
  }
  if (typeof g.open === 'function') {
    const echtOpen = g.open as (...a: unknown[]) => unknown;
    g.open = (ziel?: string, ...rest: unknown[]) => {
      if (!ziel || !erlaubt(String(ziel))) { gesperrt('fenster', String(ziel)); return null; }
      return echtOpen.call(w, ziel, ...rest);
    };
  }
  return versuche;
}

// ───────────────────────────── Dienst ─────────────────────────────
export type Leistung = { kurz?: string; text?: string; modalitaet?: string | null };
export type UebungFallKurz = { id: string; zeit?: string; untersuchungen?: string[]; alter?: number | null; geschlecht?: string; abgegeben?: boolean; korrigiert?: boolean;
  /** kaiscribe-nachdiktat-vidierliste-n1: Beispielfall „kommt aus der Vidierliste“ (Kurztext, was zu üben ist) */ vidierliste?: string };
export type UebungFall = UebungFallKurz & {
  leistungen?: Leistung[]; ibl?: { modul: string; text: string }[]; senf?: string | null;
  vorbefund?: { datum?: string; kurz?: string; text?: string } | null; zuweisung?: string | null; hinweise?: string[];
  /** kaiscribe-uebung-ordi-setting-n1 (Georg 08.12.2026): Befund-Vorschlag wie am Diktier-PC – vom Übungsdienst mit dem
   *  KaiScribe-Code der gewählten Version gerechnet (kp: Kompakt-Vorschlag, rg: IB-Lab-Gerüst); steht beim Öffnen im
   *  Befundfeld, das Diktat ergänzt ihn (wie in der Ordi). */
  geruest?: string; ansicht?: 'kompakt' | 'voll'; ibl_band?: string; ibl_hinweise?: string[]; geruest_version?: string;
  /** kaiscribe-geruest-n2 (Georg 11.12.2026): Normal-Gerüst aller Untersuchungen (EXE ab 3.35.12) – grau/Live-Check per /api/live. */
  geruest_normal?: boolean;
};
/** kaiscribe-geruest-n2: Live-Stand rechts wie die EXE (normalgeruest.live_stand der Fassung im Übungsdienst, kein Modell).
 *  grau = eingesetzt und nicht diktiert, diktiert = farbig; Bereiche = Zeichen-Offsets in text. */
export type LiveStand = { text: string; grau: [number, number][]; diktiert: [number, number][]; hinweise: string[]; befehl: string; fassung?: string };
/** Marken für die formatierte Ansicht: \u0001 = Anfang grau, \u0002 = Anfang farbig, \u0003 = Ende (reportToHtml setzt
 *  daraus <span>). Keine eigene Logik – nur die Bereiche des Dienstes. Überlappende/ungültige Bereiche fallen weg. */
export const markenEinsetzen = (text: string, grau: [number, number][] = [], diktiert: [number, number][] = []): string => {
  const b = [...grau.map(([a, e]) => [a, e, '\u0001'] as const), ...diktiert.map(([a, e]) => [a, e, '\u0002'] as const)]
    .filter(([a, e]) => Number.isInteger(a) && Number.isInteger(e) && 0 <= a && a < e && e <= text.length)
    .sort((x, y) => x[0] - y[0]);
  let aus = '', pos = 0;
  for (const [a, e, m] of b) {
    if (a < pos || text.slice(a, e).includes('\n')) continue;
    aus += text.slice(pos, a) + m + text.slice(a, e) + '\u0003';
    pos = e;
  }
  return aus + text.slice(pos);
};
/** Live-Check entprellt wie die EXE (GERUEST_LIVE_MS). */
export const LIVE_MS = 1500;
export type DiffOp = ['=' | '-' | '+', string];
export type Zahlen = { gleich: number; fehlt: number; neu: number; aehnlich_prozent: number };
/** Lösung (NACHTRAG Georg 09.12.2026): der damals vidierte Befund zum Nachlesen – OHNE Vergleich (keine Markierung,
 *  keine Gegenüberstellung mit der Abgabe). Die übrigen Felder liefert der Dienst nur noch für ältere Bauten. */
export type Loesung = { loesung: string; vergleich?: boolean; diff?: DiffOp[]; zahlen?: Zahlen; abgabe?: string;
  korrektur?: string | null; diff_korrektur?: DiffOp[] | null; zahlen_korrektur?: Zahlen | null };
/** kaiscribe-uebung-cas-leistungen-n1: Antwort von POST /api/befund (EXE-Kette der Fassung im Übungsdienst). */
export type KetteAntwort = { fertig: boolean; prompts?: { id: string; prompt: string }[]; system?: string; report?: string;
  hinweise?: string[]; vorlagen?: string[]; ohne_ki?: string; fehler?: string[]; fassung?: string; cas?: number; leer?: boolean };
export type KetteAntworten = Record<string, string | { ohne_ki: string }>;
export type KorrekturStand = { abgegeben: string; korrigiert: string | null; fassungen: number; zeit: string | null; ablage: string; versuch: number };

export class UebungDienst {
  basis: string;
  token = '';
  kuerzel = '';
  variante = 'anonym';
  sttRestS = 0;
  probe = false;   // Live-Probe des Jobs (?uebung&probe): Abgabe/Korrektur als Testeintrag, zählt nie als Regel-Vorschlag
  private f: typeof fetch;

  constructor(basis: string, f: typeof fetch = (...a) => fetch(...a)) {
    this.basis = basis.replace(/\/$/, '');
    this.f = f;
  }

  private async rufen<T>(pfad: string, init: RequestInit = {}): Promise<T> {
    const kopf: Record<string, string> = { ...(init.headers as Record<string, string> || {}) };
    if (this.token) kopf.Authorization = 'Bearer ' + this.token;
    if (init.body) kopf['Content-Type'] = 'application/json';
    const r = await this.f(this.basis + pfad, { ...init, headers: kopf });
    const j = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(({ 401: 'Bitte neu anmelden', 403: j.fehler === 'erst abgeben' ? 'Erst abgeben, dann Lösung' : j.fehler === 'wechsel abgelaufen' ? 'Bitte anmelden (Versionswechsel abgelaufen)' : 'Kennwort falsch',
      429: 'Zu viele Versuche – 15 min gesperrt', 404: 'Nicht gefunden' } as Record<number, string>)[r.status] || (r.status === 409 && pfad === '/api/abgabe' && typeof j.fehler === 'string' ? j.fehler : `Übungsdienst: Fehler ${r.status}`));
    return j as T;
  }

  async anmelden(kuerzel: string, kennwort: string) {
    const j = await this.rufen<{ token: string; kuerzel: string; variante: string; stt_rest_s: number }>('/api/anmelden',
      { method: 'POST', body: JSON.stringify({ kuerzel, kennwort }) });
    this.token = j.token; this.kuerzel = j.kuerzel; this.variante = j.variante; this.sttRestS = j.stt_rest_s;
    return j;
  }
  /** Versionswechsel: Einmal-Code der vorigen Seite statt Kennwort (kaiscribe-uebung-versionen-n1). */
  async wechselAnmelden(code: string) {
    const j = await this.rufen<{ token: string; kuerzel: string; variante: string; stt_rest_s: number }>('/api/anmelden',
      { method: 'POST', body: JSON.stringify({ wechsel: code }) });
    this.token = j.token; this.kuerzel = j.kuerzel; this.variante = j.variante; this.sttRestS = j.stt_rest_s;
    return j;
  }
  tage() { return this.rufen<{ tage: string[]; stt_rest_s: number; info?: TageInfo }>('/api/tage'); }
  faelle(tag: string) { return this.rufen<{ faelle: UebungFallKurz[]; variante: string }>(`/api/faelle?tag=${tag}`); }
  fall(tag: string, id: string) { return this.rufen<{ fall: UebungFall }>(`/api/fall?tag=${tag}&id=${encodeURIComponent(id)}`); }
  async stt(sekunden: number) {
    const j = await this.rufen<{ stt_rest_s: number; faktor: number }>('/api/stt', { method: 'POST', body: JSON.stringify({ sekunden }) });
    this.sttRestS = j.stt_rest_s;
    return j;
  }
  // kaiscribe-grundgeruest-bau-a: Nur-Befund gibt Ziel (Vidierliste/Schreibraum) + Notizen fürs Sekretariat mit (nie im Befund)
  // grundgeruest-bau-c §12: Nur-Befund gibt zusätzlich die Ereignisse (mit Ton-Zeiten) + Basis mit → Schreibplatz-Fassung
  abgabe(tag: string, id: string, befund: string, diktat: string, extra: { ziel?: string; notizen?: string[]; ereignisse?: NbEreignis[]; basis?: string; antworten?: KetteAntworten } = {}) {
    return this.rufen<{ ok: boolean; ablage: string; versuch: number; zahlen?: Zahlen; sp_version?: number; nichts?: boolean; hinweis?: string; befund?: string }>('/api/abgabe',
      { method: 'POST', body: JSON.stringify({ tag, id, befund, diktat, ...extra, ...(this.bestand ? { bestand: this.bestand } : {}), ...(this.probe ? { probe: true } : {}) }) });
  }
  /** kaiscribe-grundgeruest-bau-a (Georg 12.12.2026): Befund der Nur-Befund-Ansicht = nur_befund.rendern der Fassung im
   *  Dienst (Gerüst + Ereignisse; basis = von Hand geänderter Stand). Kein Modell. */
  // kaiscribe-diagnose-beschreibung-n1: antworten = KI-Antworten des Beschreibungs-Schritts (fehlende kommen als
  // st.prompts zurück, nbBeschreiben in nurBefund.ts holt sie beim Modell)
  // notiz-hermes-n1: vorschau = laufender Abschnitt (letztes Ereignis), „Notiz an Hermes: …“ lässt der Dienst darin weg
  nurBefund(tag: string, id: string, ereignisse: NbEreignis[], basis = '', antworten?: KetteAntworten, vorschau = false) {
    return this.rufen<NbStand>('/api/nurbefund', { method: 'POST', body: JSON.stringify({ tag, id, ereignisse, ...(basis ? { basis } : {}),
      ...(antworten ? { antworten } : {}), ...(this.bestand ? { bestand: this.bestand } : {}), ...(vorschau ? { vorschau } : {}) }) });
  }
  /** kaiscribe-notiz-hermes-n1: Abschnitt → Befundteil + Notizen; danach jede Notiz mit dem Befund dazu ablegen. */
  notizTrennen(tag: string, id: string, text: string) {
    return this.rufen<HermesTeilung>('/api/notiz', { method: 'POST', body: JSON.stringify({ aktion: 'trennen', tag, id, text }) });
  }
  notizAblegen(e: HermesEintrag) {
    return this.rufen<{ ok: boolean }>('/api/notiz', { method: 'POST', body: JSON.stringify({ aktion: 'ablegen', tag: e.tag, id: e.fall,
      notiz_id: e.id, zeit: e.zeit, text: e.text, befund: e.befund, ...(e.zurueckgeholt ? { zurueckgeholt: true } : {}) }) });
  }
  /** kaiscribe-nachdiktat-vidierliste-n1 (Georg 29.12.2026): gelesene Fassung des geschriebenen Befunds; '' = Fall wie bisher. */
  bestand = '';
  bestandSetzen(text: string) { this.bestand = text; }
  bestandHolen(tag: string, id: string) {
    return this.rufen<{ text: string; stand?: { vidiert?: boolean }; beispiel?: boolean }>(`/api/bestand?tag=${tag}&id=${encodeURIComponent(id)}`);
  }
  /** → Vidierliste / → Schreibraum: zuletzt gewählte Einstellung je Kürzel (zentral, an jedem Gerät gleich). */
  nbZiel() { return this.rufen<{ ziel: NbZiel }>('/api/nbziel'); }
  nbZielSetzen(ziel: NbZiel) { return this.rufen<{ ziel: NbZiel }>('/api/nbziel', { method: 'POST', body: JSON.stringify({ ziel }) }); }
  /** Knopf „BI-RADS ein/aus“ je Kürzel merken (kaiscribe-birads-auswahl-n1). */
  biradsSetzen(an: boolean) { return this.rufen<{ an: boolean }>('/api/birads', { method: 'POST', body: JSON.stringify({ an }) }); }
  /** Befund wie in der Ordi: Diktat + bisherige Modell-Antworten → fehlende Prompts oder fertiger Befund (uebungKette.ts). */
  // kaiscribe-knie-ganzbein-n1: geruest = unberührtes IB-Lab-Gerüst beim Diktat-Start (EXE-Modus GERUEST)
  befund(tag: string, id: string, diktat: string, antworten: KetteAntworten, geruest = '') {
    return this.rufen<KetteAntwort>('/api/befund', { method: 'POST', body: JSON.stringify({ tag, id, diktat, antworten, ...(geruest ? { geruest } : {}) }) });
  }
  /** kaiscribe-geruest-n2: Gerüst (ohne Diktat) bzw. Live-Stand (mit Diktat) wie die EXE. */
  live(tag: string, id: string, diktat: string) {
    return this.rufen<LiveStand>('/api/live', { method: 'POST', body: JSON.stringify({ tag, id, diktat }) });
  }
  loesung(tag: string, id: string) { return this.rufen<Loesung>(`/api/loesung?tag=${tag}&id=${encodeURIComponent(id)}`); }
  /** Korrektur im Browser (kaiscribe-uebung-n2): Stand holen bzw. neue Fassung speichern (nur zur eigenen Abgabe). */
  korrekturHolen(tag: string, id: string) { return this.rufen<KorrekturStand>(`/api/korrektur?tag=${tag}&id=${encodeURIComponent(id)}`); }
  korrektur(tag: string, id: string, text: string) {
    return this.rufen<{ ok: boolean; fassung: number; zeit: string; ablage: string; zahlen: Zahlen }>('/api/korrektur',
      { method: 'POST', body: JSON.stringify({ tag, id, text, ...(this.probe ? { probe: true } : {}) }) });
  }
  // ── grundgeruest-bau-c §12 Schreibarbeitsplatz ──
  spListe() { return this.rufen<{ faelle: SpFallKurz[] }>('/api/schreibplatz/liste'); }
  spAnsicht(tag: string, id: string, v = 0) {
    return this.rufen<SpAnsicht>(`/api/schreibplatz?tag=${tag}&id=${encodeURIComponent(id)}${v ? `&v=${v}` : ''}`);
  }
  spAktion(tag: string, id: string, aktion: 'oeffnen' | 'erledigt' | 'rueckfrage' | 'nachdiktat', extra: { zeile?: number; text?: string; frage?: string } = {}) {
    return this.rufen<{ ok: boolean; meldung: string; zustand: string; version: number }>('/api/schreibplatz/aktion',
      { method: 'POST', body: JSON.stringify({ tag, id, aktion, ...extra }) });
  }
  /** Ton der Fassung v (vollständige Datei) hochladen. */
  async spTonHoch(tag: string, id: string, v: number, wav: Blob) {
    const r = await this.f(`${this.basis}/api/schreibplatz/ton?tag=${tag}&id=${encodeURIComponent(id)}&v=${v}`,
      { method: 'POST', body: wav, headers: { Authorization: 'Bearer ' + this.token, 'Content-Type': 'audio/wav' } });
    if (!r.ok) throw new Error(`Ton nicht abgelegt (${r.status})`);
    return r.json();
  }
  async spTon(tag: string, id: string, v: number): Promise<Blob> {
    const r = await this.f(`${this.basis}/api/schreibplatz/ton?tag=${tag}&id=${encodeURIComponent(id)}&v=${v}`, { headers: { Authorization: 'Bearer ' + this.token } });
    if (!r.ok) throw new Error('Kein Ton');
    return r.blob();
  }
  async word(tag: string, id: string): Promise<Blob> {
    const r = await this.f(`${this.basis}/api/word?tag=${tag}&id=${encodeURIComponent(id)}`, { headers: { Authorization: 'Bearer ' + this.token } });
    if (!r.ok) throw new Error('Word nicht verfügbar');
    return r.blob();
  }
}

/** kaiscribe-uebung-ordi-setting-n1: Gerüst eines Falls fürs Befundfeld ("" = leer lassen). */
export const geruestText = (f: UebungFall | null | undefined): string => (f && typeof f.geruest === 'string' ? f.geruest.trim() : '');
/** kaiscribe-knie-ganzbein-n1 (Georg 11.12.2026, Übung 09.12. RH57: „ich diktier das kniegelenk. Keine Überschrift
 *  anstattdessen ganzbeinaufnahme oben“) = RaKScribe._nur_geruest: Vollansicht (nicht Kompakt), im Befundfeld steht genau
 *  das unberührte IB-Lab-Gerüst und links noch kein Diktat → das Diktat baut einen NEUEN Befund mit der Ordi-Kette (IB-Lab-
 *  Werte setzt die Kette wieder ein, nicht diktierte Gerüst-Teile bleiben) – nicht „Ergänzung“ ans Ganzbein-Gerüst.
 *  Eine Markierung im Gerüst wird wie in der EXE ersetzt (kein Gerüst-Modus). */
export const nurGeruest = (f: UebungFall | null | undefined, befund: string, diktat: string, markierung = false): boolean => {
  const g = geruestText(f);
  return !!g && f?.ansicht !== 'kompakt' && (befund || '').trim() === g && !(diktat || '').trim() && !markierung;
};

/** Kurzinfo zur Ansicht wie in der Ordi (Fallkarte). */
export const ansichtText = (f: UebungFall | null | undefined): string =>
  !f?.ansicht ? '' : f.ansicht === 'kompakt' ? 'Kompakt (Vorschlag + IB Lab vorbefüllt, wie in der Ordi)' : 'Vollansicht (Gerüst wie in der Ordi)';

/** Uhrzeit in ms (eigene Funktion: Aufnahmedauer für den Übungs-Deckel). */
export const jetztMs = (): number => Date.now();

/** kaiscribe-startansicht-n1 (Georg 01.01.2027): Hinweis im leeren Befundfeld, bevor ein Fall offen ist (≡ nb_sitzung.OHNE_FALL). */
export const OHNE_FALL = 'Bitte Fall wählen';
/** Von Hand gewählter Übungstag (nur diese Registerkarte) – bleibt beim Versionswechsel. */
export const UEBUNG_TAG_SPEICHER = 'uebung_tag';
/** Zahlen je Übungstag (/api/tage): Fälle gesamt und je damals diktierendem Arzt. */
export type TageInfo = Record<string, Record<string, unknown> | undefined>;
/** Tag beim Anmelden: von Hand gewählt (falls noch da), sonst der jüngste mit Fällen dieses Kürzels, sonst der erste der Liste. */
export function startTag(tage: string[], info: TageInfo | undefined, kuerzel: string, gewaehlt: string | null = null): string | undefined {
  if (gewaehlt && tage.includes(gewaehlt)) return gewaehlt;
  return tage.filter(t => Number(info?.[t]?.[kuerzel]) > 0).sort().pop() ?? tage[0];
}
export const tagAnzeige = (t: string) => (/^\d{8}$/.test(t) ? `${t.slice(6, 8)}.${t.slice(4, 6)}.${t.slice(0, 4)}` : t);

// ───────────────────────────── Korrigieren (kaiscribe-uebung-n2) ─────────────────────────────
/** Befund-Abschnitt für die Korrigieren-Ansicht: Überschrift (## …) + Text darunter. titel null = Text vor der ersten
 *  Überschrift. teil = „Befund:“/„Ergebnis:“ (wie im CAS fett), sonst Untersuchungstitel (fett unterstrichen). */
export type BefundTeil = { titel: string | null; text: string; teil: boolean };
const TEIL_RE = /^(befund|ergebnis|zusammenfassung|beurteilung)\s*:?\s*$/i;

export function abschnitte(md: string): BefundTeil[] {
  const aus: BefundTeil[] = [];
  let akt: { titel: string | null; zeilen: string[] } | null = null;
  const schliessen = () => {
    if (!akt) return;
    const z = [...akt.zeilen];
    while (z.length && !z[0].trim()) z.shift();
    while (z.length && !z[z.length - 1].trim()) z.pop();
    if (akt.titel !== null || z.length) aus.push({ titel: akt.titel, text: z.join('\n'), teil: akt.titel !== null && TEIL_RE.test(akt.titel) });
  };
  for (const zeile of String(md || '').replace(/\r\n?/g, '\n').split('\n')) {
    const m = /^#{1,6}\s*(.*)$/.exec(zeile);
    if (m) { schliessen(); akt = { titel: m[1].replace(/\*\*/g, '').trim(), zeilen: [] }; continue; }
    if (!akt) akt = { titel: null, zeilen: [] };
    akt.zeilen.push(zeile);
  }
  schliessen();
  return aus;
}

export function ausAbschnitten(a: BefundTeil[]): string {
  return a.map(x => [x.titel !== null ? `## ${x.titel.trim()}` : '', x.text.replace(/\s+$/, '')].filter(Boolean).join('\n'))
    .filter(Boolean).join('\n\n');
}
