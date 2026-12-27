// Reiter „Wortlautliste“ der KaiScribe-Übung (kaiscribe-wortlaut-training-n1, Georg Riegler 20.12.2026) – reine Logik.
// Eigenständiges Modul: eigene Seite (web_app/wortlaut/index.html), eigener Dienst-Teil (tools/uebung/wortlaut_modul.py).
// Bedienung NUR Klick + Diktat (Nachtrag 1): Zeile antippen → Aufnahme startet sofort → Pause bzw. erneutes Tippen stoppt →
// Ergebnis in der Zeile. Nächste Zeile antippen = vorige bestätigt. Falsch → dieselbe Zeile nochmal (letztes Diktat gilt).
// Ändern (kaiscribe-wortlaut-antippen-n1, Georg 25.12.2026): Normalsatz antippen = bleibt ↔ fällt weg; Beschreibungs-/Ergebnis-
// satz antippen = nur diesen Satz neu diktieren. Beides bestätigt die Zeile nicht und startet nie die Zeilen-Aufnahme.
// Jeder Satz (kaiscribe-wortlaut-frei-n1, Georg 26.12.2026): 🎤 neu sprechen · ✎ schreiben (Feld an Ort und Stelle, leer = fällt
// weg) · „+ Satz“ · „trotzdem behalten/weg“ · „Zurück“ · Hörfehler werden gegen die Zeile verstanden („gehört → verstanden“).
// Test: web_app/wortlaut_test.mjs (ohne Netz/Browser).

export type Zeile = { z: number; nr: string; region: string; struktur?: string; befund: string; grad?: string; art?: string;
  beschreibung: string; ergebnis: string; n?: string; schwierig?: boolean; wort?: boolean; key: string; l: string; sag?: string };
export type Blatt = { name: string; zeilen: Zeile[] };
export type Liste = { blaetter: Blatt[]; leistungen: Record<string, { text?: string }>; stand?: string };
export type ZeilenStand = { bestaetigt?: boolean; diktat?: string; beschreibung?: string; ergebnis?: string; normal_weg?: string[];
  zeit?: string; hinweise?: string[]; versuche?: number; b?: string[]; e?: string[]; normal?: Normalsatz[]; fehlt?: string[];
  zurueck?: boolean; verstanden?: Verstanden[]; pruefen?: string[] };
/** Normalsatz der Untersuchung: steht im Befund oder fällt weg; als = eingeschränkte Fassung („Ansonsten …“); neu = eigener Satz statt
 *  der Vorlage; trotzdem = Wahl gegen den Vorschlag der Automatik. */
export type Normalsatz = { satz: string; weg: boolean; als?: string; neu?: string; trotzdem?: boolean };
/** Beschreibung, Ergebnis, Normalsatz. */
export type Teil = 'B' | 'E' | 'N' | 'K';      // K = Kommentar an Hermes (nur erster Reiter)
/** Gehörtes, das gegen die Zeile verstanden wurde; ganz = alles Gehörte dieser Aufnahme, satz = '' für das Zeilen-Diktat. */
export type Verstanden = { gehoert: string; verstanden: string; ganz: string; teil: Teil | ''; satz: string };
export type Paare = { ganz: string; paare: [string, string][] };
export type Verstehen = { diktat: string; paare: [string, string][]; nochmal: string[]; andere: string; unklar: string[]; prompt?: string };
export type Geaendert = { ok: boolean; meldung: string; trotzdem?: boolean; zeile: ZeilenStand };
export type Stand = Record<string, ZeilenStand>;
export type KetteErgebnis = { fassung?: string; text: string; hinweise: string[]; prompts: { id: string; prompt: string }[];
  system_beschreibung?: string; beschreibung: string; ergebnis: string; normal_weg: string[]; titel?: string; untersuchung?: string;
  b?: string[]; e?: string[]; normal?: Normalsatz[]; fehlt?: string[] };
export type Antworten = Record<string, string | { ohne_ki: string }>;

/** „Alle Befunde“ (kaiscribe-wortlaut-alle-befunde-n1, Georg 26.12.2026, nur rg): Text je Zeile; n = [Normalsatz, fällt weg, eigener Satz]. */
export type Normal = [string, boolean, string];
export type Grad = 'gering' | 'mäßig' | 'hoch';
export const GRADE: Grad[] = ['gering', 'mäßig', 'hoch'];
export type Kommentar = { id: string; text: string; zeit: string; antwort?: string; antwort_zeit?: string; vorschlag?: string[]; grad?: Grad; angenommen?: string };
/** Eine Zeile = eine Diagnose (kaiscribe-wortlaut-zusammenfassen-n1, Georg 27.12.2026): nn = Normalsätze je Untersuchung [Name, Zeile, Sätze],
 *  stufen = eigener Satz je Grad, mehr = andere Beschreibungen derselben Diagnose [Diagnose, Herkunft, Sätze], name/reg/str/anzahl der Gruppe. */
export type Text = { q: string; b: string[]; e: string[]; n: Normal[]; bestaetigt: boolean; zurueck: boolean; kl?: number;
  nn?: [string, string, Normal[]][]; stufen?: Partial<Record<Grad, string[]>>; mehr?: [string, string, string[]][]; kommentare?: Kommentar[];
  name?: string; reg?: string[]; str?: string[]; anzahl?: number };
export type Aussprache = { ok: boolean; gehoert: string; gelernt: [string, string][]; hinweis: string; zeit?: string };
export type Alle = { reihe: string[]; texte: Record<string, Text>; aussprache: Record<string, Aussprache>; geuebt: string[] };
export type TextRuf = { was: 'passt' | 'zurueck' } | { was: 'satz'; teil: 'B' | 'E'; alt: string; neu: string; schreiben?: boolean; grad?: Grad }
  | { was: 'normal'; satz: string; fuer?: string } | { was: 'normalsatz'; satz: string; neu: string; schreiben?: boolean; fuer?: string }
  | { was: 'beschreibung'; saetze: string[]; grad?: Grad } | { was: 'kommentar'; text: string } | { was: 'kommentar_weg' | 'vorschlag'; id: string };
/** Stelle in einer Zeile: Satz (alt '' = neuer Satz), dazu der gewählte Grad bzw. die Untersuchung des Normalsatzes. */
export type Ort = { teil: Teil; alt: string; grad?: Grad; fuer?: string };
export const ortId = (o: Ort): string => `${o.teil}|${o.grad || ''}|${o.fuer || ''}|${o.alt}`;
/** Gesprochenes/Geschriebenes an einer Stelle → Aufruf. Ein Kommentar wird nie Befundtext. */
export function textRuf(o: Ort, neu: string, schreiben = false): TextRuf {
  const s = schreiben ? { schreiben: true } : {};
  if (o.teil === 'K') return { was: 'kommentar', text: neu };
  if (o.teil === 'N') return { was: 'normalsatz', satz: o.alt, neu, ...s, ...(o.fuer ? { fuer: o.fuer } : {}) };
  return { was: 'satz', teil: o.teil, alt: o.alt, neu, ...s, ...(o.grad && o.teil === 'B' ? { grad: o.grad } : {}) };
}

const suchNorm = (s: string): string => s.toLowerCase().replace(/<[^>]*>/g, ' ').replace(/ß/g, 'ss').replace(/k/g, 'c').replace(/ph/g, 'f').replace(/[^a-zäöü0-9]+/g, ' ').trim();
/** Suchfeld: jedes Wort muss vorkommen – in Diagnose, Struktur, Untersuchung oder Beschreibung. */
export function suchen(a: Alle, zeilen: Map<string, Zeile>, frage: string): string[] {
  const w = suchNorm(frage).split(' ').filter(Boolean);
  if (!w.length) return a.reihe;
  return a.reihe.filter(k => {
    const z = zeilen.get(k), t = a.texte[k];
    if (!z || !t) return false;
    const heu = suchNorm([z.befund, z.sag, z.struktur, z.region, t.name, ...(t.reg || []), ...(t.str || []), ...t.b, ...t.e, ...Object.values(t.stufen || {}).flat(),
      ...(t.mehr || []).map(m => m[0])].join(' '));
    return w.every(x => heu.includes(x));
  });
}

export type Weitere = { diagnose: string; herkunft: string; saetze: string[]; gleich: boolean };
const HERKUNFT: Record<string, string> = { georg: 'von dir bestätigt', lehrbuch: 'Lehrbuch', bibliothek: 'Satzbibliothek', bisher: 'aus bisherigen Befunden', vorschlag: 'Vorschlag' };
/** Andere Beschreibungen, die passen könnten: erst dieselbe Diagnose, dann dieselbe Struktur, dann der Rest der Region. */
export function weitereBeschreibungen(a: Alle, zeilen: Map<string, Zeile>, key: string): Weitere[] {
  const t = a.texte[key], z = zeilen.get(key);
  if (!t || !z || t.kl) return [];
  const da = new Set([t.b.join(' '), ...Object.values(t.stufen || {}).map(x => x.join(' '))]), reg = new Set(t.reg || [z.region]);
  const str = new Set((t.str || [z.struktur || '']).map(suchNorm).filter(x => x && x !== 'allgemein'));
  const eigene: Weitere[] = [], gleiche: Weitere[] = [], rest: Weitere[] = [];
  const dazu = (ziel: Weitere[], x: Weitere) => { const s = x.saetze.join(' '); if (s && !da.has(s)) { da.add(s); ziel.push(x); } };
  for (const [diagnose, herkunft, saetze] of t.mehr || []) dazu(eigene, { diagnose, herkunft, saetze, gleich: true });
  const andere = a.reihe.filter(k => k !== key && a.texte[k] && !a.texte[k].kl && zeilen.get(k) && (a.texte[k].reg || [zeilen.get(k)!.region]).some(r => reg.has(r)));
  const istGleich = (k: string) => (a.texte[k].str || [zeilen.get(k)!.struktur || '']).some(x => str.has(suchNorm(x)));
  for (const gleich of [true, false]) {
    for (const k of andere) {
      if (istGleich(k) !== gleich) continue;
      dazu(gleich ? gleiche : rest, { diagnose: a.texte[k].name || zeilen.get(k)!.befund, herkunft: HERKUNFT[a.texte[k].q] || '', saetze: a.texte[k].b, gleich });
    }
  }
  return [...eigene, ...gleiche, ...rest];
}

export const textFortschritt = (a: Alle): { erledigt: number; gesamt: number } => {
  const t = a.reihe.map(k => a.texte[k]).filter(Boolean);
  return { erledigt: t.filter(x => x.bestaetigt).length, gesamt: t.length };
};
export function geuebtFortschritt(zeilen: Zeile[], geuebt: Set<string>): { erledigt: number; gesamt: number } {
  const k = new Set(zeilen.map(z => z.key));
  return { erledigt: [...k].filter(x => geuebt.has(x)).length, gesamt: k.size };
}
/** Nächste noch nicht geübte Zeile im Blatt nach `nach`, sonst null. */
export function naechsteUngeuebte(b: Blatt, geuebt: Set<string>, nach: string): string | null {
  const i = b.zeilen.findIndex(z => z.key === nach);
  return [...b.zeilen.slice(i + 1), ...b.zeilen.slice(0, Math.max(i, 0))].find(z => z.key !== nach && !geuebt.has(z.key))?.key ?? null;
}
/** So viele Zeilen zeichnen, dass die erste offene mit Vorlauf sichtbar ist (der Rest kommt beim Rollen). */
export const ersteSeite = (a: Alle): number => Math.max(0, a.reihe.findIndex(k => a.texte[k] && !a.texte[k].bestaetigt)) + 40;

export const BALKEN = 'ÜBUNG – Wortlautliste · nichts geht in die Ordi';
/** Pause, die eine Aufnahme beendet (nach erkannter Sprache), und Grenzen. */
export const PAUSE_MS = 1200;
export const MAX_AUFNAHME_MS = 25_000;
export const OHNE_SPRACHE_MS = 8000;

/** Pausen-Erkennung über den Pegel (RMS je Block): erst nach Sprache zählt Stille. */
export class PausenWaechter {
  private sprache = false;
  private stilleSeit = -1;
  private start = -1;
  schwelle: number;
  constructor(schwelle = 0.015) { this.schwelle = schwelle; }
  /** rms eines Blocks + Zeit (ms) → 'weiter' | 'pause' (Sprache und danach PAUSE_MS still) | 'leer' (zu lange nichts) | 'max'. */
  block(rms: number, t: number): 'weiter' | 'pause' | 'leer' | 'max' {
    if (this.start < 0) this.start = t;
    if (t - this.start >= MAX_AUFNAHME_MS) return 'max';
    if (rms >= this.schwelle) { this.sprache = true; this.stilleSeit = -1; return 'weiter'; }
    if (!this.sprache) return t - this.start >= OHNE_SPRACHE_MS ? 'leer' : 'weiter';
    if (this.stilleSeit < 0) this.stilleSeit = t;
    return t - this.stilleSeit >= PAUSE_MS ? 'pause' : 'weiter';
  }
  get hatteSprache(): boolean { return this.sprache; }
}

export const rmsVon = (d: Float32Array): number => {
  let s = 0;
  for (let i = 0; i < d.length; i++) s += d[i] * d[i];
  return d.length ? Math.sqrt(s / d.length) : 0;
};

/** Erledigt = bestätigt. Zählung über eindeutige Schlüssel (Kurzliste/„Automatisch übernommen“ = dieselben Gruppen). */
export function fortschritt(liste: Liste | null, stand: Stand): { erledigt: number; gesamt: number } {
  const keys = new Set<string>();
  for (const b of liste?.blaetter || []) for (const z of b.zeilen) keys.add(z.key);
  let erledigt = 0;
  for (const k of keys) if (stand[k]?.bestaetigt) erledigt++;
  return { erledigt, gesamt: keys.size };
}

export function blattFortschritt(b: Blatt, stand: Stand): { erledigt: number; gesamt: number } {
  return { erledigt: b.zeilen.filter(z => stand[z.key]?.bestaetigt).length, gesamt: b.zeilen.length };
}

/** Nächste offene Zeile nach `nach` (gleiches Blatt, dann ab Anfang) – null, wenn alles erledigt. */
export function naechsteOffene(b: Blatt, stand: Stand, nach: string | null, ausser: string | null = null): string | null {
  const i = nach ? b.zeilen.findIndex(z => z.key === nach) : -1;
  const reihe = [...b.zeilen.slice(i + 1), ...b.zeilen.slice(0, i + 1)];
  const z = reihe.find(x => !stand[x.key]?.bestaetigt && !stand[x.key]?.diktat && x.key !== ausser && x.key !== nach);
  return z ? z.key : null;
}

/** Zustand einer Zeile für die Farbe: offen (weiß) · aufnahme · rechnet · neu (Ergebnis da, noch nicht weiter) · erledigt (grün). */
export type ZeilenArt = 'offen' | 'aufnahme' | 'rechnet' | 'neu' | 'erledigt';
export function zeilenArt(key: string, stand: Stand, aufnahme: string | null, rechnet: Set<string>): ZeilenArt {
  if (aufnahme === key) return 'aufnahme';
  if (rechnet.has(key)) return 'rechnet';
  if (stand[key]?.bestaetigt) return 'erledigt';
  if (stand[key]?.diktat) return 'neu';
  return 'offen';
}

/** Wörter der Zeile als STT-Hinweis (chirp_3-PhraseSet, kurz): Befund + Fachwörter des Vorschlags. */
export function zeilenHinweise(z: Zeile): string[] {
  const aus: string[] = [];
  const add = (w: string) => { const t = w.trim(); if (t && t.length >= 4 && !aus.includes(t)) aus.push(t); };
  add(z.befund.replace(/\s*\(verneint\)\s*$/, ''));
  for (const w of `${z.beschreibung} ${z.ergebnis}`.replace(/<[^>]+>/g, ' ').split(/[^A-Za-zÄÖÜäöüß-]+/)) {
    if (w.length >= 8 && /[a-zäöüß]/.test(w)) add(w);
  }
  return aus.slice(0, 12);
}

/** Wörter-Blatt: gehört = Wort (ohne Groß/Klein, Satzzeichen)? */
export const wortGetroffen = (wort: string, gehoert: string): boolean => {
  const n = (s: string) => s.toLowerCase().replace(/[^a-zäöüß0-9]+/g, ' ').trim();
  return (' ' + n(gehoert) + ' ').includes(' ' + n(wort) + ' ');
};

// ───────────────────────────── Dienst ─────────────────────────────
export class WortlautDienst {
  basis: string;
  token = '';
  kuerzel = '';
  private f: typeof fetch;
  constructor(basis: string, f: typeof fetch = (...a) => fetch(...a)) { this.basis = basis.replace(/\/$/, ''); this.f = f; }
  private async rufen<T>(pfad: string, body?: unknown): Promise<T> {
    const kopf: Record<string, string> = {};
    if (this.token) kopf.Authorization = 'Bearer ' + this.token;
    if (body !== undefined) kopf['Content-Type'] = 'application/json';
    const r = await this.f(this.basis + pfad, body !== undefined ? { method: 'POST', headers: kopf, body: JSON.stringify(body) } : { headers: kopf });
    const j = await r.json().catch(() => ({}));
    if (!r.ok) {
      const e = new Error(r.status === 401 ? 'Bitte anmelden' : r.status === 403 ? 'Kennwort falsch' : r.status === 429 ? 'Zu viele Versuche – 15 min gesperrt'
        : r.status === 404 && (j as { fehler?: string }).fehler === 'aus' ? 'Die Wortlautliste ist gerade ausgeschaltet' : `Übungsdienst: Fehler ${r.status}`);
      (e as Error & { status?: number }).status = r.status;
      throw e;
    }
    return j as T;
  }
  async anmelden(kuerzel: string, kennwort: string) {
    const j = await this.rufen<{ token: string; kuerzel: string }>('/api/anmelden', { kuerzel, kennwort });
    this.token = j.token; this.kuerzel = j.kuerzel; return j;
  }
  async codeAnmelden(code: string) {
    const j = await this.rufen<{ token: string; kuerzel: string }>('/api/anmelden', { wechsel: code });
    this.token = j.token; this.kuerzel = j.kuerzel; return j;
  }
  liste() { return this.rufen<{ liste: Liste; stand: Stand; kuerzel: string; stt_rest_s: number; alle?: Alle }>('/api/wortlaut/liste'); }
  befund(key: string, diktat: string, antworten: Antworten) {
    return this.rufen<KetteErgebnis>('/api/wortlaut/befund', { key, diktat, antworten });
  }
  speichern(d: { key: string; blatt: string; roh: string; diktat: string; beschreibung: string; ergebnis: string; text: string;
    normal_weg: string[]; hinweise: string[]; fassung?: string; ms: number; antworten?: Antworten; b?: string[]; e?: string[]; verstanden?: Paare }) {
    return this.rufen<{ ok: boolean; versuche: number; zeile?: ZeilenStand }>('/api/wortlaut/speichern', d);
  }
  /** Normalsatz umschalten. */
  umschalten(key: string, satz: string, soll: 'bleibt' | 'weg', trotzdem = false) {
    return this.rufen<Geaendert>('/api/wortlaut/aendern', { key, satz, soll, ...(trotzdem ? { trotzdem } : {}) });
  }
  /** Einen Satz durch das neu Diktierte ersetzen (alt '' = neuer Satz). */
  satzNeu(key: string, teil: Teil, alt: string, neu: string, roh: string, dazu: { verstanden?: Paare; ohne_verstehen?: boolean } = {}) {
    return this.rufen<Geaendert>('/api/wortlaut/aendern', { key, teil, alt, neu, roh, ...dazu });
  }
  /** Geschriebener Satz: gilt genau so; leer = Satz fällt weg. */
  satzSchreiben(key: string, teil: Teil, alt: string, neu: string) {
    return this.rufen<Geaendert>('/api/wortlaut/aendern', { key, teil, alt, neu, schreiben: true });
  }
  /** Stand vor der letzten Änderung. */
  zurueck(key: string) { return this.rufen<Geaendert>('/api/wortlaut/aendern', { key, zurueck: true }); }
  /** Erkanntes gegen die Zeile verstehen; kommt ein prompt zurück, mit dessen Antwort nochmals rufen. */
  verstehen(key: string, diktat: string, satz = '', antwort?: string) {
    return this.rufen<Verstehen>('/api/wortlaut/verstehen', { key, diktat, satz, ...(antwort === undefined ? {} : { antwort }) });
  }
  bestaetigen(key: string) { return this.rufen<{ ok: boolean; pruefen?: string[] }>('/api/wortlaut/bestaetigen', { key }); }
  /** „Alle Befunde“: eine Änderung am Text der Zeile. */
  text(key: string, d: TextRuf) { return this.rufen<{ text: Text; meldung: string }>('/api/wortlaut/text', { key, ...d }); }
  /** Fertiger Satz mit Beispiel-Grad/-Seite – nur Anzeige. */
  vorschau(key: string, grad: string, seite: string) { return this.rufen<{ b: string[]; e: string[] }>('/api/wortlaut/vorschau', { key, grad, seite }); }
  /** Übrige Reiter: Gesprochenes lernen bzw. eben Gelerntes zurücknehmen – ändert nie den Text. */
  aussprache(key: string, d: { diktat: string } | { entlernen: string }) {
    return this.rufen<{ aussprache: Aussprache; geuebt: string[] }>('/api/wortlaut/aussprache', { key, ...d });
  }
  /** STT-Deckel der Übung: Rest abfragen (0) bzw. Sekunden buchen. */
  stt(sekunden: number) { return this.rufen<{ stt_rest_s: number }>('/api/stt', { sekunden }); }
  /** Übungsfälle (zurück): Einmal-Code für die andere Seite. */
  code() { return this.rufen<{ code: string | null }>('/api/wortlaut/code', {}); }
}

/** Einmal-Code aus dem Reiter-Knopf (#c=…), danach aus der Adresse entfernt. */
export function codeAusHash(hash: string): string | null {
  const m = /(?:^#|&)c=([A-Za-z0-9_-]{8,64})/.exec(hash || '');
  return m ? m[1] : null;
}

/** Was sagen: fertiger, sprechbarer Satz mit Grad und Seite statt Platzhaltern. */
export const sagText = (z: Zeile): string => (z.wort ? `Sag: ${z.befund}` : z.sag ? `Sag z. B.: ${z.sag}` : '');

/** „Grad und Seite nochmal sagen“ bzw. '' (nie geraten, nie ergänzt). */
export const fehltText = (...fehlt: (string[] | undefined)[]): string => {
  const w = [...new Set(fehlt.flatMap(f => f || []))];
  return w.length ? `${w.join(' und ')} nochmal sagen` : '';
};

/** Hinweise aus dem Verstehen: andere Diagnose gesprochen bzw. Wort nicht sicher verstanden. */
export const hoerText = (v: Verstehen | null): string => (!v ? '' : v.andere ? 'Andere Diagnose gehört – so übernommen, wie gesprochen'
  : v.unklar.length ? `Nicht sicher verstanden: ${v.unklar.join(', ')}` : '');

/** Verstandenes je Aufnahme zusammengefasst: „gehört: HTB → verstanden: H-TEP“. */
export function verstandenGruppen(v?: Verstanden[]): (Verstanden & { text: string })[] {
  const m = new Map<string, Verstanden & { text: string }>();
  for (const x of v || []) {
    const id = `${x.teil}|${x.satz}|${x.ganz}`, t = `gehört: ${x.gehoert} → verstanden: ${x.verstanden}`, g = m.get(id);
    if (g) g.text += ` · ${t}`; else m.set(id, { ...x, text: t });
  }
  return [...m.values()];
}

/** Sofort-Anzeige nach dem Antippen (der Dienst rechnet nach und hat das letzte Wort). */
export const umgeschaltet = (s: ZeilenStand, satz: string): ZeilenStand => ({ ...s, normal: (s.normal || []).map(n => (n.satz === satz ? { ...n, weg: !n.weg } : n)) });
