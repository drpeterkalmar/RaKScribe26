// KaiScribe-Übung: Versionsleiste (kaiscribe-uebung-versionen-n1, Georg 07.12.2026: „Versionen switchen, z. B. Peters
// Version für morgen gegen eine ältere“). Der Übungsdienst hängt diese Datei in JEDE ausgelieferte index.html ein
// (vor allen anderen Skripten, data-version/data-art vom Dienst) – also auch in alte Bauten ohne eigenes Versionsmenü.
//
//  • Knopf unten rechts (rot): „KaiScribe 3.35.0 · heute live ☰“ → Liste Heute live · Morgen (ausgegraut ohne
//    freigegebene Fassung) · ältere. Wahl → POST /api/version (Server speichert je Kürzel) → Seite der Version laden,
//    neue Bauten melden sich mit dem Einmal-Code an, ohne Kennwort.
//  • „Neue Version verfügbar – neu laden“, wenn sich die Live-Version geändert hat (Abfrage /api/status alle 5 min).
//  • Jede Anfrage an /api/ des Übungsdienstes trägt X-Uebung-Version → Abgaben/Korrekturen speichern die Version.
// Redet NUR mit dem Übungsdienst (eigene Herkunft, /api/…); die harte Sperre der App (uebung.ts) bleibt unberührt.
(function (wurzel) {
  'use strict';
  var ART_TEXT = { live: 'heute live', morgen: 'morgen', aelter: 'älter' };
  var ABFRAGE_MS = 5 * 60 * 1000;

  function artText(art) { return ART_TEXT[art] || ''; }

  /** Menü-Einträge aus der Versionsliste des Dienstes. */
  function eintraege(liste, aktiv, wahl) {
    return (liste || []).map(function (v) {
      var label = v.wahl === 'live' ? 'Heute live (' + v.tag + ')'
        : v.wahl === 'morgen' ? (v.tag ? 'Morgen (' + v.tag + ')' : 'Morgen (keine neue Fassung freigegeben)')
          : v.tag;
      return { wahl: v.wahl, tag: v.tag, label: label, aus: !v.da, on: v.wahl === wahl || (!wahl && v.tag === aktiv) };
    });
  }

  function zielUrl(tag, code, probe) {
    return (tag ? '/v/' + tag + '/' : '/') + '?uebung' + (probe ? '&probe' : '') +
      (code ? '&wechsel=' + encodeURIComponent(code) : '');
  }

  /** Nach der Anmeldung: liegt diese Seite auf einer anderen Version als der gewählten? */
  function brauchtWechsel(info, eigen) {
    return !!(info && info.aktiv && eigen && info.aktiv !== eigen);
  }

  /** „Heute live“ geöffnet, inzwischen ist eine neuere Live-Version eingespielt. */
  function neueVersion(status, eigen, art) {
    var v = status && status.versionen;
    return !!(art === 'live' && eigen && v && v.live && v.live !== eigen);
  }

  // ── Tagesauswahl (kaiscribe-uebung-ferien-viele-tage-n1, Georg 18.12.2026: „viele Tage und Übungsfälle“) ──
  // Der Dienst liefert zu /api/tage je Tag Zahlen (Fälle, kp/rg, Röntgen/Sono/Mammo/DEXA); die Leiste beschriftet damit
  // die Tagesauswahl jeder Fassung und hängt daneben den Filter „nur Röntgen“/„nur Sono“ … (→ /api/faelle?art=…).
  var ARTEN = [['', 'Alle Arten'], ['roentgen', 'nur Röntgen'], ['sono', 'nur Sono'], ['mammo', 'nur Mammo'], ['dexa', 'nur DEXA']];
  var ART_KURZ = { roentgen: 'Rö', sono: 'Sono', mammo: 'Mammo', dexa: 'DEXA' };

  function tagLabel(t, i, filter) {
    if (!/^\d{8}$/.test(t || '')) return t;
    var d = t.slice(6, 8) + '.' + t.slice(4, 6) + '.' + t.slice(0, 4);
    if (!i || !i.faelle) return d;
    var arzt = 'kp ' + (i.kp || 0) + ' · rg ' + (i.rg || 0);
    var kopf = (i.wochentag ? i.wochentag + ' ' : '') + d;
    var teile = filter && ART_KURZ[filter]
      ? [kopf, (i[filter] || 0) + ' ' + ART_KURZ[filter] + ' (von ' + i.faelle + ')', arzt]
      : [kopf, i.faelle + ' Fälle', arzt, 'Rö ' + (i.roentgen || 0), 'Sono ' + (i.sono || 0)];
    return teile.join(' · ') + (i.ohne_vorschlag ? ' · ohne Vorschlag' : '');
  }

  function mitArt(url, filter) {
    if (!filter || !ART_KURZ[filter] || /[?&]art=/.test(url)) return url;
    return url + (url.indexOf('?') < 0 ? '?' : '&') + 'art=' + encodeURIComponent(filter);
  }

  var api = { artText: artText, eintraege: eintraege, zielUrl: zielUrl, brauchtWechsel: brauchtWechsel, neueVersion: neueVersion,
    tagLabel: tagLabel, mitArt: mitArt, ARTEN: ARTEN };
  if (typeof module === 'object' && module.exports) module.exports = api;
  if (!wurzel || !wurzel.document || !wurzel.fetch) return;

  // ─────────────────────────── im Browser ───────────────────────────
  var w = wurzel, doc = w.document;
  var skript = doc.currentScript || {};
  var ds = skript.dataset || {};
  var eigen = /^\d+\.\d+\.\d+$/.test(ds.version || '') ? ds.version : '';
  var art = ds.art || '';
  var probe = /[?&]probe(?:[=&]|$)/.test(w.location.search);
  var token = '';
  var info = null;          // {live, morgen, liste, wahl, aktiv}
  var status = null;
  var echt = w.fetch;
  var tagInfo = null;       // {tag: {faelle, kp, rg, roentgen, sono, mammo, dexa, wochentag, ohne_vorschlag}}
  var artFilter = '';
  try { artFilter = w.localStorage.getItem('uebung_art') || ''; } catch (e) { artFilter = ''; }
  if (!ART_KURZ[artFilter]) artFilter = '';

  function eigeneApi(url) {
    try {
      var u = new URL(url, w.location.href);
      return u.origin === w.location.origin && u.pathname.indexOf('/api/') === 0 ? u.pathname : '';
    } catch (e) { return ''; }
  }

  w.fetch = function (input, init) {
    var url = typeof input === 'string' ? input : (input && input.url) || String(input);
    var pfad = eigeneApi(url);
    if (pfad && eigen) {
      init = Object.assign({}, init || {});
      var h = new Headers(init.headers || (typeof input === 'object' && input.headers) || {});
      h.set('X-Uebung-Version', eigen);
      init.headers = h;
    }
    if (pfad === '/api/faelle' && typeof input === 'string') input = mitArt(input, artFilter);
    var r = echt.call(w, input, init);
    if (pfad === '/api/tage') {
      r.then(function (res) {
        if (res.ok) res.clone().json().then(function (j) { tagInfo = (j && j.info) || null; tageAnpassen(); }, function () {});
      }, function () {});
    }
    if (pfad === '/api/anmelden') {
      r.then(function (res) {
        if (res.ok) res.clone().json().then(angemeldet, function () {});
      }, function () {});
    } else if (pfad === '/api/abmelden') {
      token = ''; info = null; zeichnen();
    }
    return r;
  };

  function rufen(pfad, body) {
    var kopf = { 'Content-Type': 'application/json' };
    if (token) kopf.Authorization = 'Bearer ' + token;
    return echt.call(w, pfad, body ? { method: 'POST', headers: kopf, body: JSON.stringify(body) } : { headers: kopf })
      .then(function (r) { return r.json().then(function (j) { if (!r.ok) throw new Error(j.fehler || r.status); return j; }); });
  }

  function angemeldet(j) {
    if (!j || !j.token) return;
    token = j.token;
    info = j.versionen || null;
    zeichnen();
    // Gewählte Version ≠ diese Seite (z. B. anderes Kürzel am selben Browser) → einmal hinüber (Schutz gegen Schleifen)
    if (brauchtWechsel(info, eigen)) {
      var zuletzt = Number(w.sessionStorage.getItem('uebung_wechsel') || 0);
      if (Date.now() - zuletzt > 60000) wechseln(info.wahl || 'live');
      else hinweis('Gewählt ist ' + info.aktiv + ' – diese Seite zeigt ' + eigen + '.', 'Wechseln', function () { wechseln(info.wahl || 'live'); });
    }
  }

  function wechseln(wahl) {
    hinweis('Version wird gewechselt …');
    rufen('/api/version', { wahl: wahl }).then(function (j) {
      w.sessionStorage.setItem('uebung_wechsel', String(Date.now()));
      w.location.assign(zielUrl(j.aktiv, j.wechsel, probe));
    }, function (e) { hinweis('Wechsel ging nicht: ' + e.message); });
  }

  // ── Oberfläche ──
  var stil = doc.createElement('style');
  stil.textContent =
    '#uv-knopf{position:fixed;right:10px;bottom:10px;z-index:9000;background:#b00020;color:#fff;border:0;border-radius:16px;' +
    'padding:6px 12px;font:600 13px system-ui,sans-serif;box-shadow:0 2px 8px rgba(0,0,0,.35);cursor:pointer}' +
    '#uv-panel{position:fixed;right:10px;bottom:48px;z-index:9001;background:#1c212c;color:#eee;border:2px solid #b00020;' +
    'border-radius:10px;padding:10px;min-width:260px;max-width:92vw;font:14px system-ui,sans-serif;box-shadow:0 4px 18px rgba(0,0,0,.5)}' +
    '#uv-panel h3{margin:0 0 6px;font-size:14px}#uv-panel button{display:block;width:100%;text-align:left;margin:3px 0;' +
    'min-height:40px;padding:6px 10px;border-radius:8px;border:1px solid #444;background:#262c39;color:#eee;font:inherit;cursor:pointer}' +
    '#uv-panel button.on{border-color:#e33;background:#3a1e25;font-weight:700}#uv-panel button:disabled{opacity:.45;cursor:default}' +
    '#uv-panel small{display:block;color:#aaa;margin-top:6px}' +
    '#uv-hinweis{position:fixed;left:50%;transform:translateX(-50%);bottom:56px;z-index:9002;background:#b00020;color:#fff;' +
    'border-radius:10px;padding:8px 14px;font:600 14px system-ui,sans-serif;box-shadow:0 4px 14px rgba(0,0,0,.45)}' +
    '#uv-hinweis button{margin-left:10px;min-height:36px;border:0;border-radius:8px;padding:4px 12px;font:inherit;cursor:pointer}' +
    '@media (max-width:700px){#uv-knopf{bottom:calc(92px + env(safe-area-inset-bottom))}' +
    '#uv-panel{bottom:calc(132px + env(safe-area-inset-bottom))}#uv-hinweis{bottom:calc(140px + env(safe-area-inset-bottom))}}';
  var knopf = doc.createElement('button');
  knopf.id = 'uv-knopf';
  knopf.type = 'button';
  knopf.setAttribute('aria-label', 'Version wählen');
  var panel = null, hinweisEl = null;

  function zeichnen() {
    knopf.textContent = 'KaiScribe ' + (eigen || '?') + (art ? ' · ' + artText(art) : '') + ' ☰';
    if (panel) panelZeigen();
  }

  function panelZeigen() {
    if (!panel) { panel = doc.createElement('div'); panel.id = 'uv-panel'; panel.setAttribute('role', 'menu'); doc.body.appendChild(panel); }
    panel.innerHTML = '';
    var h = doc.createElement('h3');
    h.textContent = 'Version (diese Seite: ' + (eigen || '?') + ')';
    panel.appendChild(h);
    var liste = (info && info.liste) || (status && status.versionen && status.versionen.liste) || [];
    eintraege(liste, info && info.aktiv, info && info.wahl).forEach(function (e) {
      var b = doc.createElement('button');
      b.type = 'button';
      b.setAttribute('role', 'menuitemradio');
      b.setAttribute('aria-checked', e.on ? 'true' : 'false');
      b.textContent = (e.on ? '● ' : '') + e.label;
      b.className = e.on ? 'on' : '';
      b.disabled = e.aus || !token;
      b.onclick = function () { panelZu(); wechseln(e.wahl); };
      panel.appendChild(b);
    });
    var s = doc.createElement('small');
    s.textContent = token ? 'Wechsel lädt die Seite neu – einen laufenden Fall vorher abgeben. Die Wahl gilt für dein Kürzel an jedem Gerät.'
      : 'Erst anmelden, dann wählen.';
    panel.appendChild(s);
  }

  function panelZu() { if (panel) { panel.remove(); panel = null; } }

  function hinweis(text, knopfText, aktion) {
    if (hinweisEl) hinweisEl.remove();
    hinweisEl = doc.createElement('div');
    hinweisEl.id = 'uv-hinweis';
    hinweisEl.setAttribute('role', 'status');
    hinweisEl.textContent = text;
    if (knopfText) {
      var b = doc.createElement('button');
      b.type = 'button';
      b.textContent = knopfText;
      b.onclick = aktion;
      hinweisEl.appendChild(b);
    }
    doc.body.appendChild(hinweisEl);
  }

  function statusHolen() {
    echt.call(w, '/api/status').then(function (r) { return r.json(); }).then(function (j) {
      status = j;
      if (neueVersion(status, eigen, art)) {
        hinweis('Neue Version verfügbar (' + status.versionen.live + ')', 'Neu laden', function () {
          w.location.assign(zielUrl(null, null, probe));
        });
      }
      if (panel) panelZeigen();
    }, function () {});
  }

  // Tagesauswahl beschriften + Art-Filter daneben (nur fremde Knoten/Texte, React-Zustand bleibt unberührt)
  var tageGeplant = false;
  function tageAnpassen() {
    if (tageGeplant) return;
    tageGeplant = true;
    w.setTimeout(function () {
      tageGeplant = false;
      var sel = doc.querySelector('select[aria-label="Übungstag"]');
      if (!sel) return;
      Array.prototype.forEach.call(sel.options, function (o) {
        var l = tagLabel(o.value, tagInfo && tagInfo[o.value], artFilter);
        if (o.textContent !== l) o.textContent = l;
      });
      if (!doc.getElementById('uv-art')) {
        var f = doc.createElement('select');
        f.id = 'uv-art';
        f.className = 'mic-select';
        f.setAttribute('aria-label', 'Untersuchungsart');
        ARTEN.forEach(function (a) {
          var o = doc.createElement('option');
          o.value = a[0];
          o.textContent = a[1];
          f.appendChild(o);
        });
        f.value = artFilter;
        f.onchange = function () {
          artFilter = ART_KURZ[f.value] ? f.value : '';
          try { w.localStorage.setItem('uebung_art', artFilter); } catch (e) { /* privat */ }
          tageAnpassen();
          var s2 = doc.querySelector('select[aria-label="Übungstag"]');      // Fälle des Tags neu laden (React onChange)
          if (s2) s2.dispatchEvent(new Event('change', { bubbles: true }));
        };
        sel.parentNode.insertBefore(f, sel.nextSibling);
      }
    }, 0);
  }
  if (w.MutationObserver) {
    new w.MutationObserver(function (m) {
      for (var i = 0; i < m.length; i++) {
        if (m[i].type === 'childList' && m[i].target && m[i].target.id !== 'uv-art') { tageAnpassen(); return; }
      }
    }).observe(doc.documentElement, { childList: true, subtree: true });
  }

  knopf.onclick = function () { if (panel) panelZu(); else panelZeigen(); };
  w.addEventListener('uebung-version', function () { panelZeigen(); });   // ☰-Menü der App (neue Bauten)
  w.addEventListener('keydown', function (e) { if (e.key === 'Escape') panelZu(); });
  function start() {
    doc.head.appendChild(stil);
    doc.body.appendChild(knopf);
    zeichnen();
    statusHolen();
    w.setInterval(statusHolen, ABFRAGE_MS);
    doc.addEventListener('visibilitychange', function () { if (!doc.hidden) statusHolen(); });
  }
  if (doc.body) start(); else doc.addEventListener('DOMContentLoaded', start);
})(typeof window !== 'undefined' ? window : null);
