// v3.0: Befund formatiert anzeigen/kopieren. Bewusst minimal (nur ##, Listen, Absätze, **fett**), kein HTML aus dem Modell.
const escapeHtml = (t: string) => t.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
// eslint-disable-next-line no-control-regex
const OL = /^([\u0001-\u0006]*)(\d+)[.)]([\u0001-\u0006]*)\s+(.*)$/;
export function reportToHtml(md: string): string {
  const out: string[] = [];
  let list: 'ol' | 'ul' | null = null;
  const closeList = () => { if (list) { out.push(`</${list}>`); list = null; } };
  const inline = (t: string) => escapeHtml(t).replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
  for (const raw of md.split('\n')) {
    const line = raw.trim();
    if (!line) { closeList(); continue; }
    const h = line.match(/^#{1,4}\s+(.*)$/);
    // Die Nummer kann selbst markiert sein („\u00043.\u0003 …“, Kopplung im ganzen Diktat): sonst wurden nur die unmarkierten Punkte zur Liste
    // und Punkt 4 stand als „1.“ da (Georg 27.12.2026, RH8). Die Nummer kommt immer aus dem Text (value), nie aus der Zählung des Browsers.
    const ol = line.match(OL);
    const ul = line.match(/^[-*•]\s+(.*)$/);
    if (h) { closeList(); out.push(`<h3>${inline(h[1])}</h3>`); }
    else if (ol) { if (list !== 'ol') { closeList(); out.push('<ol>'); list = 'ol'; } out.push(`<li value="${ol[2]}">${inline(ol[1] + ol[3] + ol[4])}</li>`); }
    else if (ul) { if (list !== 'ul') { closeList(); out.push('<ul>'); list = 'ul'; } out.push(`<li>${inline(ul[1])}</li>`); }
    else { closeList(); out.push(`<p>${inline(line)}</p>`); }
  }
  closeList();
  // kaiscribe-geruest-n2: Marken aus markenEinsetzen (grau = eingesetzt, farbig = diktiert) – nur Anzeige
  // kaiscribe-grundgeruest-bau-a: \u0004 nachgezogen (Kopplung), \u0005 rot (Prüfzeile), \u0006 markiert (wird überdiktiert)
  return out.join('').split('\u0001').join('<span class="ks-grau">').split('\u0002').join('<span class="ks-diktiert">')
    .split('\u0004').join('<span class="ks-gekoppelt">').split('\u0005').join('<span class="ks-rot">')
    .split('\u0006').join('<span class="ks-markiert">').split('\u0003').join('</span>');
}
