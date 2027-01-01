// kaiscribe-notiz-hermes-n1 (Georg Riegler 01.01.2027 „ja beides so bauen.“): „Notiz an Hermes: …“ beim Diktieren. Trennen rechnet der
// Übungsdienst mit source_code/notiz_hermes.py DER Fassung (wie die EXE); hier nur Anzeige, Puffer im Browser und Nachreichen.
import regelnJson from '../../nur_befund_regeln.json' with { type: 'json' };

export type HermesNotiz = { id: string; zeit: string; text: string };
export type HermesEintrag = HermesNotiz & { tag: string; fall: string; befund: string; zurueckgeholt?: boolean; kuerzel?: string };
export type HermesTeilung = { an: boolean; rest: string; notizen: HermesNotiz[]; hinweise: string[]; leer: boolean };
type Speicher = Pick<Storage, 'getItem' | 'setItem'>;

export const HERMES_PUFFER = 'uebung_notizen_hermes';
/** Schalter nur_befund_regeln.json → notiz_hermes.uebung (rg; kp aus). */
export const hermesAn = (kuerzel: string) =>
  ((regelnJson as unknown as { notiz_hermes?: { uebung?: string[] } }).notiz_hermes?.uebung || []).includes((kuerzel || '').trim().toLowerCase());
/** Kommt überhaupt etwas wie „Notiz“/„Hermes“ vor? Sonst kein Aufruf, der Abschnitt geht unverändert weiter. */
export const hermesVerdacht = (t: string) => /noti[zts]|hermes|hermi/i.test(t);

export const pufferLesen = (s: Speicher): HermesEintrag[] => {
  try { const l = JSON.parse(s.getItem(HERMES_PUFFER) || '[]'); return Array.isArray(l) ? l : []; } catch { return []; }
};
const schreiben = (s: Speicher, l: HermesEintrag[]) => { try { s.setItem(HERMES_PUFFER, JSON.stringify(l.slice(-200))); return true; } catch { return false; } };
/** Gleiche Notiz noch einmal (z. B. „doch in den Befund“) ersetzt die alte. → gesichert? */
export const puffern = (s: Speicher, e: HermesEintrag) => schreiben(s, [...pufferLesen(s).filter(x => x.id !== e.id), e]);

let laeuft: Promise<number> = Promise.resolve(0);
/** Puffer → Übungsdienst, nacheinander; gelöscht wird erst nach der Bestätigung. → so viele warten noch */
export const nachreichen = (s: Speicher, kuerzel: string, senden: (e: HermesEintrag) => Promise<unknown>): Promise<number> => {
  laeuft = laeuft.catch(() => 0).then(async () => {
    for (const e of pufferLesen(s).filter(x => !x.kuerzel || x.kuerzel === kuerzel)) {
      try { await senden(e); } catch { break; }
      const roh = JSON.stringify(e);
      schreiben(s, pufferLesen(s).filter(x => JSON.stringify(x) !== roh));
    }
    return pufferLesen(s).length;
  });
  return laeuft;
};
/** Dienst nicht erreichbar: der ganze Abschnitt als Notiz (nichts geht verloren). Ortszeit wie der Dienst. */
export const notfall = (text: string, jetzt = new Date()): HermesNotiz => ({
  id: 'n' + Math.random().toString(36).slice(2, 10).padEnd(8, '0') + jetzt.getTime().toString(36),
  zeit: new Date(jetzt.getTime() - jetzt.getTimezoneOffset() * 60000).toISOString().slice(0, 19), text });
