// kaiscribe-uebung-cas-leistungen-n1 (Georg 11.12.2026: „das muss so funktionieren wie in echt“): In der Übung rechnet
// NICHT die Web-Kette (pipeline.ts, ohne CAS-Leistungen, mit Call 0/Call 2), sondern der Übungsdienst mit der
// Python-Kette der gewählten KaiScribe-Fassung (tools/uebung/befund_kette.py = pipeline.befund_aus_diktat der EXE, mit
// den CAS-Leistungen des Falls im Brücken-Format und den IB-Lab-Bausteinen). Das Modell ruft weiter der Browser
// (Praxis-Schlüssel nur hier): Dienst nennt die fehlenden Prompts → Browser ruft das Modell (genAufruf, gleicher Weg wie
// der Gen-Aufruf der Web-App, Systemtext der Fassung) → Antworten zurück → … bis der Befund fertig ist.
// Test: web_app/uebung_test.mjs (Block „Befund-Kette“), Dienst: tests/offline/test_uebung_befund_kette.py.
import { genAufruf, SYS_MSG } from './gemini.ts';
import { OhneKi, OHNE_KI_ZEILE } from './llmAnbieter.ts';
import type { PipelineKontext } from './pipeline.ts';
import type { KetteAntwort, KetteAntworten } from './uebung.ts';

export const KETTE_RUNDEN = 6;   // Diktat mit Regionen = 1 Runde, + Abschluss; mehr gibt es in der EXE-Kette nicht

export type KetteDienst = { befund: (tag: string, id: string, diktat: string, antworten: KetteAntworten, geruest?: string) => Promise<KetteAntwort> };
export type Modell = (prompt: string, system: string) => Promise<string>;

const abbruch = () => { const e = new Error('Abgebrochen'); e.name = 'AbortError'; return e; };

/** Befund eines Übungsfalls mit der EXE-Kette des Übungsdienstes → Befundtext. Rote Prüfzeilen der EXE (CAS-Hinweise,
 *  „… bestellt, aber nicht diktiert“, Hörfehler, unklare Begriffe) gehen an ctx.pruefzeilen, „ohne KI“ an ctx.ohneKi. */
export async function befundUeberDienst(d: KetteDienst, tag: string, id: string, diktat: string, ctx: PipelineKontext,
  modell: Modell = (p, s) => genAufruf(p, ctx, s), geruest = ''): Promise<string> {
  const antworten: KetteAntworten = {};
  for (let runde = 0; runde < KETTE_RUNDEN; runde++) {
    if (ctx.signal?.aborted) throw abbruch();
    const r = geruest ? await d.befund(tag, id, diktat, antworten, geruest) : await d.befund(tag, id, diktat, antworten);
    if (r.fertig) {
      if (r.ohne_ki) ctx.ohneKi?.(r.ohne_ki);
      const zeilen = (r.hinweise || []).filter(h => h && h !== OHNE_KI_ZEILE);
      if (zeilen.length) ctx.pruefzeilen?.(zeilen);
      console.log(`[ÜBUNG] Befund mit der KaiScribe-Kette ${r.fassung || ''} (${r.cas ?? 0} CAS-Leistungen, Vorlagen: ${(r.vorlagen || []).join(', ') || '–'})`);
      return r.report || '';
    }
    const offen = (r.prompts || []).filter(p => !(p.id in antworten));
    if (!offen.length) throw new Error('Übungsdienst: Befund-Kette kommt nicht weiter');
    ctx.status(offen.length > 1 ? `Strukturiere ${offen.length} Untersuchungen (KaiScribe-Kette wie in der Ordi)...`
      : 'Strukturiere (KaiScribe-Kette wie in der Ordi)...');
    await Promise.all(offen.map(async p => {
      try {
        antworten[p.id] = await modell(p.prompt, r.system || SYS_MSG);
      } catch (e: unknown) {
        if (!(e instanceof OhneKi)) throw e;
        antworten[p.id] = { ohne_ki: e.grund };   // wie die EXE: Kette nimmt das Diktat unformatiert + Prüfzeile
      }
    }));
  }
  throw new Error('Übungsdienst: Befund-Kette braucht zu viele Runden');
}
