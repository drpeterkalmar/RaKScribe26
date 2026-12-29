#!/usr/bin/env python3
r"""Am MAC: KaiScribe-Übungsdienst auf der Automaten-VM einspielen und bedienen (kaiscribe-uebung-n1, 25.11.2026).

  python3 tools/uebung/vm_uebung.py lage                     nur lesen (Port, Aufgabe, laufwerke.cmd, Muster)
  python3 tools/uebung/vm_uebung.py einspielen [--konten]    Web-App bauen (Basis /), Paket prog+web hoch, Aufgabe +
                                                             tailscale serve :8555; --konten: neue Kennwörter kp/rg
                                                             erzeugen → Vaultwarden, nur Hashes auf die VM
  python3 tools/uebung/vm_uebung.py spiegeln <JJJJMMTT> [--erkunden] [--max N]   als rakauto (X:, CAS nur SELECT)
  python3 tools/uebung/vm_uebung.py beleg | start | aus      Zustand / Neustart / Rückweg (Aufgabe aus, serve off)
  python3 tools/uebung/vm_uebung.py zurueck                  voriges Paket (vor dem letzten einspielen) zurück + Neustart
  python3 tools/uebung/vm_uebung.py auffrischen [--ohne-spiegel] [--trocken]
                                                             (kaiscribe-uebung-versionen-n1) fehlende Versionen bauen
                                                             (Heute live = Release „Latest“, Morgen = neuere Fassung auf
                                                             main/Tag, die 5 älteren Tags) → <B>\versionen\<tag>, dann
                                                             auf der VM auffrischen.py (junger voller Tag ≥ 1×/Woche,
                                                             alte Tage > 8 Wochen weg). Ohne Neustart, nightly 19:30.
  python3 tools/uebung/vm_uebung.py geruest [JJJJMMTT]       (ordi-setting-n1) Gerüst wie in der Ordi für einen bzw. alle
                                                             gespiegelten Tage × jede Version neu rechnen (als rakauto, X:)
  python3 tools/uebung/vm_uebung.py paritaet [--version X.Y.Z] [--tag JJJJMMTT]
                                                             (kaiscribe-knie-ganzbein-n1) Paritäts-Gate: alle Fälle aller
                                                             Übungstage durch Ordi-Kette (Brücke + EXE-Kontext) und Übungs-
                                                             Kette (Dienst) → gleich? + jede Leistung Abschnitt/Prüfzeile
  python3 tools/uebung/vm_uebung.py einspielen [--nach-spiegeln]
                                                             Gate PFLICHT: vorher mit dem neuen Paket (rot → kein Einspielen).
                                                             --nach-spiegeln (nur wenn die Übungsdaten selbst veraltet sind):
                                                             einspielen, alle Tage neu spiegeln + Gerüst, dann Gate – rot →
                                                             automatisch zurück auf das vorige Paket
  python3 tools/uebung/vm_uebung.py gate-paket [--tag JJJJMMTT]   (kaiscribe-uebung-geruest-fehlt-n1) Gate mit dem Paket des
                                                             Arbeitsstands (Gerüst beim Öffnen frisch gerechnet ≡ EXE, Soll-
                                                             Fälle) – für freigabe.py, ohne Einspielen
  python3 tools/uebung/vm_uebung.py korrekturen [--seit JJJJMMTT] [--json] [--mit-probe]
                                                             nur lesen, anonym: je Fall abgegeben → korrigiert (Browser-
                                                             Korrektur + in Word geänderte docx) = Quelle für Regel-Vorschläge

  python3 tools/uebung/vm_uebung.py tagesliste [JJJJ-MM-TT]  (kaiscribe-besprochenes-bauen-n3, §9) Abendliste „alter Wortlaut
                                                             → Standard“ aus Übung (teil_b) + Ordi (X:\KaiScribe\Daten\
                                                             tagesliste, von der EXE maskiert) als EINE Liste auf stdout;
                                                             ohne Einträge keine Ausgabe (Abend-Cron, Zustellung an Georg)

VM-Zugang wie ris-mods (vmssh.py als rakadmin, Einmal-Aufgabe als rakauto mit Kennwort aus Vaultwarden per stdin).
Ausgabe: nur Zustände/Zähler – Patientendaten bleiben auf der VM.
"""
import contextlib
import datetime as dt
import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, HIER)
sys.path.insert(0, os.path.expanduser('~/dev/ris-mods/automaten_vm/mac'))
sys.path.insert(0, os.path.expanduser('~/.hermes/scripts'))
import abholer_vm as AV  # noqa: E402
import uebung_kern as K  # noqa: E402

E = 'C:\\RaK\\einrichtung\\uebung'
B = 'C:\\RaK\\kaiscribe_uebung'
PROG = ['uebung_kern.py', 'uebung_dienst.py', 'spiegel.py', 'korrekturen.py', 'auffrischen.py', 'uebung_version.js', 'geruest.py', 'befund_kette.py', 'mamma_zaehlung.py',
        'paritaet.py', 'soll_faelle.py', 'tagesliste_vorbefund.py']
URL = 'https://dexa.taild969f0.ts.net:8555/'
VW_NAME = 'KaiScribe-Übung {}'
VW_NACHBAR = 'DEXA-VM rakauto (Automaten-Konto)'


def ps(q, schritt, frist=300):
    rc, aus = AV.ps(q, os.path.join(HIER, 'uebung_vm.ps1'), '-Schritt ' + schritt, '', frist)
    print(re.sub(r'\b\d{9,}\b', '<nr>', aus)[-4000:])
    return rc


def nm_quelle():
    """node_modules zum Verlinken: eigenes Repo, sonst der Hauptordner (Queue-Arbeitskopien haben keins)."""
    for p in (os.path.join(REPO, 'web_app', 'node_modules'), os.path.expanduser('~/dev/RaKScribe26/web_app/node_modules')):
        if os.path.exists(os.path.join(p, '.bin', 'vite')) and os.path.isfile(os.path.join(os.path.dirname(p), 'package-lock.json')):
            return p
    return None


def web_bauen(ziel):
    w = os.path.join(REPO, 'web_app')
    env = dict(os.environ)
    nm = nm_quelle()
    eigen = os.path.join(w, 'node_modules')
    if nm and not os.path.exists(os.path.join(eigen, '.bin', 'vite')) and os.path.realpath(nm) != os.path.realpath(eigen):
        if os.path.islink(eigen):          # n2-übung 17.12.2026: leerer Ordner (Vite-Cache eines gescheiterten Baus) ≠ da
            os.unlink(eigen)
        elif os.path.isdir(eigen):
            shutil.rmtree(eigen)
        os.symlink(nm, eigen)   # ignoriert (.gitignore), bleibt harmlos liegen
    r = subprocess.run(['npm', 'run', 'build', '--', '--base=/', '--outDir', ziel, '--emptyOutDir'], cwd=w, env=env,
                       capture_output=True, text=True, timeout=600)
    if r.returncode or not os.path.isfile(os.path.join(ziel, 'index.html')):
        raise SystemExit('UEBUNG_VM FEHLER Web-Bau ' + (r.stdout + r.stderr)[-800:])
    print('WEB gebaut', sum(len(f) for _d, _s, f in os.walk(ziel)), 'Dateien')


KS_DATEN = ('config.ini', 'radiology_prompt.txt')    # + alle *.json der Repo-Wurzel (Vorlagen, Regeln, Bausteine)
KS_OHNE = ('RaKScribe.py',)                         # die Tk-Oberfläche braucht das Gerüst nicht


def ks_dateien(wurzel):
    """kaiscribe-uebung-ordi-setting-n1: source_code + Daten einer Fassung fürs Gerüst (geruest.py) → [(Pfad, Name)]."""
    sc = os.path.join(wurzel, 'source_code')
    aus = [(os.path.join(sc, n), n) for n in sorted(os.listdir(sc)) if n.endswith('.py') and n not in KS_OHNE]
    aus += [(os.path.join(wurzel, n), n) for n in sorted(os.listdir(wurzel))
            if (n.endswith('.json') or n in KS_DATEN) and os.path.isfile(os.path.join(wurzel, n))]
    return aus


# kaiscribe-wortlaut-training-n1: Reiter „Wortlautliste“ = eigenständiges Modul – kommt nur mit, wenn seine Dateien da sind
# (spurlos entfernbar: Dateien löschen, nächstes einspielen spiegelt prog ohne sie)
WORTLAUT_PROG = ('wortlaut_modul.py', 'wortlaut_hoeren.py', 'wortlaut_liste.json', 'wortlaut_texte.py', 'wortlaut_texte.json', 'wortlaut_gruppen.json', 'wortlaut_worte.txt')
# Aussprache-Lernen: dieselbe Einordnung wie der Nachtlauf (tools/fehlhoer)
WORTLAUT_FEHL = ('kern.py', 'person_lernen.py')


def wortlaut_web_bauen(ziel):
    """Eigener Web-Bau des Reiters (web_app/wortlaut/, Basis /wortlaut/) → None, wenn es den Reiter nicht (mehr) gibt."""
    w = os.path.join(REPO, 'web_app')
    if not os.path.isfile(os.path.join(w, 'wortlaut', 'vite.config.ts')):
        return None
    r = subprocess.run(['npx', 'vite', 'build', '--config', 'wortlaut/vite.config.ts', '--outDir', ziel, '--emptyOutDir'],
                       cwd=w, capture_output=True, text=True, timeout=600)
    if r.returncode or not os.path.isfile(os.path.join(ziel, 'index.html')):
        raise SystemExit('UEBUNG_VM FEHLER Wortlaut-Web-Bau ' + (r.stdout + r.stderr)[-800:])
    return ziel


def wortlaut_holen(ziel):
    """Ergebnisse des Reiters (<B>\\wortlaut\\<kürzel>.json, nur Wortlaut – keine Patientendaten) → ziel. → ok"""
    with tempfile.TemporaryDirectory() as t:
        q = AV.quelle(t)
        p = os.path.join(t, 'wl_holen.ps1')
        with open(p, 'w', encoding='utf-8-sig') as f:
            f.write("$d = '%s\\wortlaut'\n"
                    "if (-not (Test-Path $d)) { 'WL_LEER'; exit 0 }\n"
                    "Get-ChildItem $d -Filter '??.json' | ForEach-Object { 'WL_DATEI ' + $_.Name + ' ' + "
                    "[Convert]::ToBase64String([IO.File]::ReadAllBytes($_.FullName)) }\n'WL_ENDE'\n" % B)
        rc, aus = AV.ps(q, p, '', '', 300)
    if 'WL_LEER' in aus:
        return True
    if rc or 'WL_ENDE' not in aus:
        print('UEBUNG_VM WORTLAUT holen fehlgeschlagen', aus.strip()[-200:])
        return False
    import base64  # noqa: PLC0415
    os.makedirs(ziel, exist_ok=True)
    for z in aus.splitlines():
        m = re.match(r'^WL_DATEI ([a-z]{2}\.json) ([A-Za-z0-9+/=]+)$', z.strip())
        if m:
            with open(os.path.join(ziel, m.group(1)), 'wb') as f:
                f.write(base64.b64decode(m.group(2)))
    return True


def paket(t):
    web = os.path.join(t, 'web')
    web_bauen(web)
    wl_web = wortlaut_web_bauen(os.path.join(t, 'wortlaut_web')) if all(
        os.path.isfile(os.path.join(HIER, n)) for n in WORTLAUT_PROG) else None
    z = os.path.join(t, 'paket.zip')
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
        for n in PROG:
            zf.write(os.path.join(HIER, n), 'prog/' + n)
        zf.write(os.path.join(REPO, 'source_code', 'ki_maske.py'), 'prog/ki_maske.py')
        zf.write(os.path.join(REPO, 'tests', 'regel_register', 'soll_faelle.json'), 'prog/soll_faelle.json')   # Gate: Soll-Fälle
        for p, n in ks_dateien(REPO):                   # Gerüst wie in der Ordi: KaiScribe-Code der eingespielten Fassung
            zf.write(p, 'prog/ks/' + n)
        if wl_web:                                      # Reiter „Wortlautliste“ (eigenständiges Modul)
            for n in WORTLAUT_PROG:
                zf.write(os.path.join(HIER, n), 'prog/' + n)
            for n in WORTLAUT_FEHL:
                zf.write(os.path.join(os.path.dirname(HIER), 'fehlhoer', n), 'prog/' + n)
            for d, _s, fs in os.walk(wl_web):
                for f in fs:
                    p = os.path.join(d, f)
                    zf.write(p, 'prog/wortlaut_web/' + os.path.relpath(p, wl_web).replace(os.sep, '/'))
        for d, _s, fs in os.walk(web):
            for f in fs:
                p = os.path.join(d, f)
                zf.write(p, 'web/' + os.path.relpath(p, web).replace(os.sep, '/'))
    return z


# ───────────────────────── Versionen (kaiscribe-uebung-versionen-n1) ─────────────────────────
MENUE_MARKE = 'uebung-version-wahl'        # Bauten mit diesem Menüpunkt haben das ☰-Versionsmenü selbst


def git(*a, cwd=REPO, frist=120):
    r = subprocess.run(['git', *a], cwd=cwd, capture_output=True, text=True, timeout=frist)
    if r.returncode:
        raise SystemExit('UEBUNG_VM FEHLER git ' + ' '.join(a[:3]) + ' ' + r.stderr[-300:])
    return r.stdout.strip()


def stand_holen():
    """live = Release „Latest“ (in der Ordi eingespielt), Tags, VERSION/Commit auf origin/main."""
    r = subprocess.run(['gh', 'release', 'view', '--json', 'tagName', '-q', '.tagName'], cwd=REPO, capture_output=True,
                       text=True, timeout=60)
    live = r.stdout.strip()
    git('fetch', '--quiet', '--tags', 'origin', 'main', frist=180)
    tags = [t for t in git('tag', '--list').split() if K.VERSION_RE.match(t)]
    if r.returncode or not K.VERSION_RE.match(live):
        # gh ohne Anmeldung (z. B. im Werkbank-Lauf): Release-Tags entstehen beim Einspielen → neuester Tag
        if not tags:
            raise SystemExit('UEBUNG_VM FEHLER Live-Version (gh release view) ' + (r.stderr or live)[-200:])
        live = max(tags, key=K.version_schluessel)
        print('VERSIONEN live aus dem neuesten Tag (gh nicht lesbar):', live)
    main_commit = git('rev-parse', 'origin/main')
    main_version = git('show', 'origin/main:VERSION').strip()
    return live, tags, main_version, main_commit


def soll_versionen(plan, main_commit):
    """[(tag, art, commit)] in Anzeige-Reihenfolge."""
    aus = [(plan['live'], 'live', git('rev-parse', plan['live'] + '^{commit}'))]
    if plan['morgen']:
        aus.append((plan['morgen'], 'morgen', main_commit if plan['morgen_quelle'] == 'main'
                    else git('rev-parse', plan['morgen'] + '^{commit}')))
    aus += [(t, 'aelter', git('rev-parse', t + '^{commit}')) for t in plan['aelter']]
    return aus


def zu_bauen(soll, vm_manifest, vm_da):
    """Tags, deren Bau auf der VM fehlt, von einem anderen Commit stammt oder noch keinen source_code fürs Gerüst hat
    (ordi-setting-n1: Bauten davor werden einmal neu gebaut)."""
    gebaut = (vm_manifest or {}).get('gebaut') or {}
    return [(t, a, c) for t, a, c in soll if t not in vm_da or (gebaut.get(t) or {}).get('commit') != c
            or not (gebaut.get(t) or {}).get('ks')]


def manifest_neu(plan, soll, alt, gebaut_neu):
    gebaut = {t: v for t, v in ((alt or {}).get('gebaut') or {}).items() if t in {x[0] for x in soll}}
    gebaut.update(gebaut_neu)
    return {'live': plan['live'], 'morgen': plan['morgen'], 'morgen_quelle': plan['morgen_quelle'],
            'aelter': plan['aelter'], 'gebaut': gebaut, 'stand': dt.datetime.now().isoformat(timespec='seconds')}


def _lock_hash(p):
    try:
        with open(p, 'rb') as f:
            return hashlib.sha256(f.read()).hexdigest()
    except OSError:
        return None


def version_bauen(tag, commit, ziel, t):
    """Einen Stand (Tag/Commit) in einer Wegwerf-Arbeitskopie bauen, Vite-Basis /v/<tag>/ → ziel. → menue (bool)."""
    wt = os.path.join(t, 'wt-' + tag)
    git('worktree', 'add', '--detach', wt, commit, frist=180)
    try:
        w = os.path.join(wt, 'web_app')
        nm_haupt = nm_quelle()
        if nm_haupt and _lock_hash(os.path.join(w, 'package-lock.json')) == \
                _lock_hash(os.path.join(os.path.dirname(nm_haupt), 'package-lock.json')):
            os.symlink(nm_haupt, os.path.join(w, 'node_modules'))
        else:
            r = subprocess.run(['npm', 'ci', '--no-audit', '--no-fund'], cwd=w, capture_output=True, text=True, timeout=900)
            if r.returncode:
                raise SystemExit('UEBUNG_VM FEHLER npm ci ' + tag + ' ' + (r.stdout + r.stderr)[-500:])
        r = subprocess.run(['npm', 'run', 'build', '--', f'--base=/v/{tag}/', '--outDir', ziel, '--emptyOutDir'], cwd=w,
                           capture_output=True, text=True, timeout=900)
        if r.returncode or not os.path.isfile(os.path.join(ziel, 'index.html')):
            raise SystemExit('UEBUNG_VM FEHLER Web-Bau ' + tag + ' ' + (r.stdout + r.stderr)[-800:])
        with open(os.path.join(w, 'src', 'App.tsx'), encoding='utf-8') as f:
            menue = MENUE_MARKE in f.read()
        ks = os.path.join(ziel, '_ks')                  # ordi-setting-n1: Gerüst mit dem Code DIESER Fassung (nie ausgeliefert)
        os.makedirs(ks, exist_ok=True)
        for p, n in ks_dateien(wt):
            shutil.copy2(p, os.path.join(ks, n))
        print('VERSION gebaut', tag, commit[:8], 'menue' if menue else 'ohne-menue (Versionsleiste vom Dienst)')
        return menue
    finally:
        subprocess.run(['git', 'worktree', 'remove', '--force', wt], cwd=REPO, capture_output=True, timeout=120)


def vm_versionen_lesen(q):
    rc, aus = AV.ps(q, os.path.join(HIER, 'uebung_vm.ps1'), '-Schritt versionen-lesen', '', 120)
    m, da = None, []
    for z in aus.splitlines():
        if z.startswith('VERSIONEN_JSON '):
            try:
                m = json.loads(z[len('VERSIONEN_JSON '):]) or None
            except ValueError:
                m = None
        elif z.startswith('VERSIONEN_DA '):
            da = [x for x in z[len('VERSIONEN_DA '):].strip().split(',') if K.VERSION_RE.match(x)]
    if rc:
        raise SystemExit('UEBUNG_VM FEHLER versionen-lesen ' + aus[-400:])
    return m, da


def versionen_auffrischen(t, q, trocken=False):
    live, tags, main_version, main_commit = stand_holen()
    plan = K.versionen_plan(tags, live, main_version)
    vm_m, vm_da = vm_versionen_lesen(q)
    # kaiscribe-uebung-geruest-fehlt-n1 (Georg 12.12.2026 „erst testen, dann freigeben“): eine Version wird erst „Heute
    # live“/„Morgen“, wenn ihr Freigabe-Beleg grün ist (tools/uebung/freigabe.py) – sonst bleibt die bisherige
    import freigabe as FG  # noqa: PLC0415
    for art in ('live', 'morgen'):
        v = plan[art]
        if not v or (vm_m or {}).get(art) == v:
            continue
        gut, grund = FG.ok(v, main_commit if (art == 'morgen' and plan['morgen_quelle'] == 'main') else v)
        if gut:
            print(f'VERSIONEN {art} {v} freigegeben')
            continue
        alt = (vm_m or {}).get(art)
        if art == 'live':
            # Latest (noch) ohne Beleg → neueste freigegebene Version über dem bisherigen live
            ersatz = K.live_ersatz(tags, v, alt, lambda t: FG.ok(t, t)[0])
            if ersatz:
                print(f'VERSIONEN live {v} NICHT FREIGEGEBEN ({grund}) → neueste freigegebene {ersatz}')
                plan = K.versionen_plan(tags, ersatz, main_version)   # morgen (= Latest) wird unten selbst geprüft
                continue
        print(f'VERSIONEN {art} {v} NICHT FREIGEGEBEN ({grund}) → bleibt {alt or "-"}')
        if art == 'live' and not alt:
            continue                    # erste Einrichtung ohne bisherige Version: nichts anderes da
        plan[art] = alt
        if art == 'morgen':
            plan['morgen_quelle'] = (vm_m or {}).get('morgen_quelle') if alt else None
    soll = soll_versionen(plan, main_commit)
    print('VERSIONEN soll live=%s morgen=%s(%s) aelter=%s' % (plan['live'], plan['morgen'] or '-',
                                                             plan['morgen_quelle'] or '-', ','.join(plan['aelter'])))
    bauen = zu_bauen(soll, vm_m, vm_da)
    gleich = vm_m and all(vm_m.get(x) == plan[x] for x in ('live', 'morgen', 'aelter'))
    if not bauen and gleich and not (set(vm_da) - {x[0] for x in soll}):
        print('VERSIONEN aktuell (nichts zu bauen)')
        return True
    print('VERSIONEN zu bauen: ' + (', '.join(f'{x[0]}({x[1]})' for x in bauen) or '-'))
    if trocken:
        return True
    out = os.path.join(t, 'versionen')
    os.makedirs(out)
    gebaut_neu = {}
    for tag, art, commit in bauen:
        menue = version_bauen(tag, commit, os.path.join(out, tag), t)
        gebaut_neu[tag] = {'commit': commit, 'menue': menue, 'ks': True,
                           'zeit': dt.datetime.now().isoformat(timespec='seconds')}
    m = manifest_neu(plan, soll, vm_m, gebaut_neu)
    with open(os.path.join(out, 'versionen.json'), 'w', encoding='utf-8') as f:
        json.dump(m, f, ensure_ascii=False)
    z = os.path.join(t, 'versionen.zip')
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
        for d, _s, fs in os.walk(out):
            for fn in fs:
                p = os.path.join(d, fn)
                zf.write(p, os.path.relpath(p, out).replace(os.sep, '/'))
    shutil.rmtree(out, ignore_errors=True)
    AV.hoch(q, z, E + '\\versionen.zip')
    return ps(q, 'versionen', 600) == 0


def kennwort_neu():
    abc = 'abcdefghjkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789'      # SMS-tauglich, ohne 0/O/1/l/I
    return '-'.join(''.join(secrets.choice(abc) for _ in range(5)) for _ in range(4))


def konten_anlegen(t):
    """Kennwörter kp/rg erzeugen, in Vaultwarden (Org/Sammlung wie der rakauto-Eintrag) ablegen, Hash-Datei zurück."""
    import vw_get
    env = vw_get._session()
    hashes = {}
    try:
        items = vw_get._items(env)
        nachbar = next((i for i in items if i.get('name') == VW_NACHBAR), None)
        for k in K.KUERZEL:
            name = VW_NAME.format(k)
            alt = next((i for i in items if i.get('name') == name), None)
            pw = kennwort_neu()
            item = {"type": 1, "name": name, "notes": (
                f"KaiScribe-Übungsmodus (Web), Anmeldung als „{k}“. Link {URL} (nur Tailnet). Angelegt vom Job kaiscribe-uebung-n1 "
                "25.11.2026. Nur für " + ("Peter" if k == 'kp' else "Georg (Weitergabe per Praxis-SMS/Mail an ihn)") + "."),
                "login": {"username": k, "password": pw, "uris": [{"match": None, "uri": URL}]},
                "organizationId": (nachbar or {}).get('organizationId'), "collectionIds": (nachbar or {}).get('collectionIds') or [],
                "favorite": False, "fields": [], "reprompt": 0}
            enc = subprocess.run([vw_get._bw_bin(), 'encode'], input=json.dumps(item), capture_output=True, text=True,
                                 env=env, timeout=60).stdout.strip()
            if alt:
                r = vw_get._bw(['edit', 'item', alt['id'], enc], env)
            else:
                r = vw_get._bw(['create', 'item', enc], env)
            if r.returncode:
                raise SystemExit('UEBUNG_VM FEHLER Vaultwarden ' + name)
            hashes[k] = K.kennwort_hash(pw)
            pw = None
            print('VAULTWARDEN', name, 'geändert' if alt else 'angelegt')
        vw_get._bw(['sync'], env)
    finally:
        vw_get._lock(env)
    p = os.path.join(t, 'konten.json')
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(hashes, f)
    return p


def hoch_nochmal(q, lokal, ziel, versuche=3):
    """kaiscribe-rh76-n1 (19.12.2026 18:05 „scp: Connection closed“ 2×): Hochladen mit Wiederholung – ssh/scp der VM
    bricht unter Last gelegentlich ab; nach 3 Versuchen wie bisher Abbruch."""
    import time
    for i in range(versuche):
        try:
            return AV.hoch(q, lokal, ziel)
        except SystemExit:
            if i == versuche - 1:
                raise
            print('UEBUNG_VM hochladen wiederholt (%d/%d)' % (i + 2, versuche))
            time.sleep(10 * (i + 1))


def kennwort_da():
    """Gibt es den Vaultwarden-Eintrag rakauto hier (Mac ja, Hetzner nein)? Ohne → Ersatzweg interaktive Aufgabe."""
    if os.environ.get('UEBUNG_VM_INTERAKTIV') == '1':
        return False
    try:
        AV.kennwort()
        return True
    except Exception as e:      # VwEintragFehlt, SystemExit, kein bw … (Hetzner, 19.12.2026)
        print('UEBUNG_VM rakauto-Kennwort nicht da (%s) → interaktive Aufgabe' % type(e).__name__)
        return False
    finally:
        try:
            import signal
            signal.alarm(0)
        except (ImportError, AttributeError, ValueError):
            pass


def alskonto_lauf(q, skript_vm, frist):
    """kaiscribe-uebung-korrekturen-1912-n1: wie AV.alskonto (Kennwort aus Vaultwarden), sonst als angemeldetes rakauto
    ohne Kennwort (vm_als_konto_interaktiv.ps1) – so geht korrekturen/geruest/paritaet auch vom Hetzner-Nachtlauf."""
    global _KENNWORT_DA
    if _KENNWORT_DA is None:
        _KENNWORT_DA = kennwort_da()
    if _KENNWORT_DA:
        return AV.alskonto(q, skript_vm, frist)
    return AV.ps(q, os.path.join(HIER, 'vm_als_konto_interaktiv.ps1'), "-Skript '%s' -Frist %d" % (skript_vm, frist), '',
                 frist + 120)


_KENNWORT_DA = None


def alskonto_py(t, q, skript, argumente, frist=None):
    """Python-Skript aus prog als rakauto (X: über laufwerke.cmd) → (ok, Ausgabe)."""
    teile = ", ".join("'%s'" % x for x in argumente)
    huelle = ("$ErrorActionPreference = 'Continue'\n[Console]::OutputEncoding = [Text.Encoding]::UTF8\n"
              "$env:PYTHONIOENCODING = 'utf-8'\n"
              "$a = @('/c', 'C:\\RaK\\laufwerke.cmd', 'C:\\Windows\\py.exe', '-3.12', '-X', 'utf8', '%s\\prog\\%s', %s)\n"
              "& cmd.exe @a 2>&1 | ForEach-Object { \"$_\" }\n'PY_RC=' + $LASTEXITCODE\n" % (B, skript, teile))
    p = os.path.join(t, 'lauf.ps1')
    with open(p, 'w', encoding='utf-8-sig') as f:
        f.write(huelle)
    hoch_nochmal(q, p, E + '\\lauf.ps1')
    for versuch in (1, 2):      # kaiscribe-rh76-n1: abgebrochene Verbindung (kein ALSKONTO_RC) einmal wiederholen
        try:
            rc, aus = alskonto_lauf(q, E + '\\lauf.ps1', frist or int(os.environ.get('VM_FRIST', '1500')))
        except subprocess.TimeoutExpired:
            rc, aus = 1, 'UEBUNG_VM Zeitüberschreitung'
        if 'ALSKONTO_RC=' in aus or versuch == 2:
            break
        print('UEBUNG_VM Lauf als Konto wiederholt (keine Rückmeldung: %s)' % aus.strip()[-120:])
    return 'PY_RC=0' in aus, aus


def korrekturen(t, q, extra):
    if any(not re.fullmatch(r'--seit|\d{8}|--json|--mit-probe', x) for x in extra):
        raise SystemExit('UEBUNG_VM FEHLER Argumente')
    ok, aus = alskonto_py(t, q, 'korrekturen.py', ['--basis', B] + extra, 180)   # läuft in Sekunden (14 Abgaben ≈ 1 s)
    if '--json' in extra:
        zeilen = [z for z in aus.splitlines() if z.lstrip().startswith('[')]
    else:
        zeilen = [z for z in aus.splitlines() if z.startswith(('KORREKTUR', '  ', 'PY_RC', 'Traceback')) or re.match(r'^\w*Error', z)]
    print('\n'.join(re.sub(r'\b\d{9,}\b', '<nr>', z) for z in zeilen))
    return ok


def geruest(t, q, extra):
    if any(not K.TAG_RE.match(x) for x in extra) or len(extra) > 1:
        raise SystemExit('UEBUNG_VM FEHLER Argumente')
    ok, aus = alskonto_py(t, q, 'geruest.py', ['--alle', '--basis', B] + (['--tag', extra[0]] if extra else []), 1500)
    print('\n'.join(re.sub(r'\b\d{9,}\b', '<nr>', z) for z in aus.splitlines()
                    if z.startswith(('GERUEST', 'PY_RC', 'Traceback')) or re.match(r'^\w*Error', z)))
    return ok


ORDI_TAGESLISTE = 'X:\\KaiScribe\\Daten\\tagesliste'


def tagesliste_zeilen(aus):
    """Ausgabe von tagesliste_vorbefund.py (als rakauto) → nur die Listenzeilen (ohne PY_RC/Hülle); Fehler → None."""
    if 'PY_RC=0' not in aus:
        return None
    zeilen = [z.rstrip() for z in aus.splitlines() if not z.startswith(('PY_RC=', 'ALSKONTO_RC='))]
    while zeilen and not zeilen[0].strip():
        zeilen.pop(0)
    while zeilen and not zeilen[-1].strip():
        zeilen.pop()
    return [re.sub(r'\b\d{9,}\b', '<nr>', z) for z in zeilen]


def tagesliste(t, q, extra):
    if len(extra) > 1 or any(not re.fullmatch(r'\d{4}-\d{2}-\d{2}', x) for x in extra):
        raise SystemExit('UEBUNG_VM FEHLER Argumente')
    datum = extra[0] if extra else dt.date.today().isoformat()
    # stdout gehört allein der Liste (Cron: leer = keine Nachricht) → Hilfszeilen (hochladen …, ALSKONTO_RC=…) auf stderr
    with contextlib.redirect_stdout(sys.stderr):
        ok, aus = alskonto_py(t, q, 'tagesliste_vorbefund.py', [B, '--datum', datum, '--ordi', ORDI_TAGESLISTE, '--still'], 300)
    zeilen = tagesliste_zeilen(aus) if ok else None
    if zeilen is None:
        sys.stderr.write('UEBUNG_VM TAGESLISTE FEHLER\n')
        return False
    if zeilen:
        print('\n'.join(zeilen))
    return True


def alskonto_datei(t, q, pfad_vm, argumente, frist=None):
    """Python-Datei (voller VM-Pfad) als rakauto (X: über laufwerke.cmd) → (ok, Ausgabe)."""
    teile = ", ".join("'%s'" % x for x in [pfad_vm] + list(argumente))
    huelle = ("$ErrorActionPreference = 'Continue'\n[Console]::OutputEncoding = [Text.Encoding]::UTF8\n"
              "$env:PYTHONIOENCODING = 'utf-8'\n"
              "$a = @('/c', 'C:\\RaK\\laufwerke.cmd', 'C:\\Windows\\py.exe', '-3.12', '-X', 'utf8', %s)\n"
              "& cmd.exe @a 2>&1 | ForEach-Object { \"$_\" }\n'PY_RC=' + $LASTEXITCODE\n" % teile)
    p = os.path.join(t, 'datei_lauf.ps1')
    with open(p, 'w', encoding='utf-8-sig') as f:
        f.write(huelle)
    AV.hoch(q, p, E + '\\datei_lauf.ps1')
    rc, aus = AV.alskonto(q, E + '\\datei_lauf.ps1', frist or int(os.environ.get('VM_FRIST', '2400')))
    return 'PY_RC=0' in aus, aus


_LUECKE = re.compile(r'^PARITAET   (?:luecken|oeffnen-luecke): |^PARITAET   oeffnen: .*Übung zeigt \d+ Abschnitt')
_GRUND = re.compile(r'^PARITAET   (?:oeffnen|abweichend|alt|fehler|geruest): ')


def paritaet_zeilen(aus):
    """#834 (Cron dca0d148f07b 17.12.2026: „oeffnen_abweichend=1“ ohne Fall – die Cron-Ausgabe behält nur das Ende): Gate-
    Ausgabe → Zeilen zum Zeigen. Lücken-Hinweise (zählen nicht/sind nur Hinweis) zuerst, alles andere in Reihenfolge danach,
    und alles, was ROT macht, steht UNGEKÜRZT als „PARITAET GRUND“-Block direkt vor „PARITAET GESAMT“. Ältere eingespielte
    Gates ohne eigenen GRUND-Block bekommen ihn hier aus ihren Abweichungs-/fehlt-/Fehler-Zeilen."""
    zeilen = [re.sub(r'\b\d{9,}\b', '<nr>', z) for z in aus.splitlines()
              if z.startswith(('PARITAET', 'PY_RC', 'Traceback')) or re.match(r'^\w*Error', z)]
    luecken = [z for z in zeilen if _LUECKE.match(z)]
    rest = [z for z in zeilen if not _LUECKE.match(z)]
    if not any(z.startswith('PARITAET GRUND') for z in rest):
        grund = [z for z in rest if _GRUND.match(z)]
        block = ([f'PARITAET GRUND {len(grund)} (Abweichung/fehlt/Fehler, ungekürzt):']
                 + ['PARITAET   grund: ' + z[len('PARITAET   '):] for z in grund]) if grund else ['PARITAET GRUND keiner']
        i = next((n for n, z in enumerate(rest) if z.startswith('PARITAET GESAMT')), len(rest))
        rest[i:i] = block
    return luecken + rest


def _paritaet_zeigen(aus):
    print('\n'.join(paritaet_zeilen(aus)))


def paritaet(t, q, extra, paket_vm=None):
    """kaiscribe-knie-ganzbein-n1: Paritäts-Gate auf der VM (eingespielt, eine Version oder ein hochgeladenes Paket)."""
    i = 0
    while i < len(extra):
        if extra[i] == '--version' and i + 1 < len(extra) and K.VERSION_RE.match(extra[i + 1]) \
                or extra[i] == '--tag' and i + 1 < len(extra) and K.TAG_RE.match(extra[i + 1]):
            i += 2
            continue
        if extra[i] in ('--zeige', '--alle-tage'):   # Diagnose: Wort-Unterschied; ferien-viele-tage-n1: alle Tage
            i += 1
            continue
        raise SystemExit('UEBUNG_VM FEHLER Argumente')
    if paket_vm:
        AV.hoch(q, os.path.join(HIER, 'paritaet.py'), E + '\\paritaet.py')
        ok, aus = alskonto_datei(t, q, E + '\\paritaet.py', ['--basis', B, '--paket', paket_vm] + extra)
    else:
        ok, aus = alskonto_py(t, q, 'paritaet.py', ['--basis', B] + extra, 2400)
        # Cron-Doktor 11.12.2026: eingespielte Fassung ist älter als das Gate (prog\paritaet.py fehlt noch) →
        # nichts zu prüfen, kein ROT. Das Gate vor dem Einspielen (paket_vm) bleibt Pflicht.
        if not ok and re.search(r"can't open file .*paritaet\.py.*No such file", aus):
            print('UEBUNG_VM PARITAET UEBERSPRUNGEN (Gate in der eingespielten Fassung noch nicht vorhanden)')
            return True
    _paritaet_zeigen(aus)
    print('UEBUNG_VM PARITAET ' + ('GRUEN' if ok else 'ROT'))
    return ok


def alle_neu_spiegeln(t, q):
    """Alle vorhandenen Übungstage mit dem eingespielten Spiegel (Brücken-Code) neu erzeugen (CAS nur SELECT) + Gerüst."""
    ok, aus = alskonto_py(t, q, 'auffrischen.py', ['--basis', B, '--tage-auflisten'], 300)
    tage = sorted({m for m in re.findall(r'AUFFRISCHEN TAG (\d{8})', aus)})
    print('UEBUNG_VM neu spiegeln: ' + (' '.join(tage) or '-'))
    alle_ok = ok and bool(tage)
    for tag in tage:
        alle_ok = spiegeln(t, q, tag, ['--max', '200']) and alle_ok
    return alle_ok


def spiegeln(t, q, tag, extra):
    if not K.TAG_RE.match(tag) or any(not re.fullmatch(r'--erkunden|--max|\d{1,3}', x) for x in extra):
        raise SystemExit('UEBUNG_VM FEHLER Argumente')
    teile = ", ".join("'%s'" % x for x in ['--tag', tag, '--basis', B] + extra)
    huelle = ("$ErrorActionPreference = 'Continue'\n[Console]::OutputEncoding = [Text.Encoding]::UTF8\n"
              "$env:PYTHONIOENCODING = 'utf-8'\n"
              "$a = @('/c', 'C:\\RaK\\laufwerke.cmd', 'C:\\Windows\\py.exe', '-3.12', '-X', 'utf8', '%s\\prog\\spiegel.py', %s)\n"
              "& cmd.exe @a 2>&1 | ForEach-Object { \"$_\" }\n'PY_RC=' + $LASTEXITCODE\n" % (B, teile))
    p = os.path.join(t, 'spiegel_lauf.ps1')
    with open(p, 'w', encoding='utf-8-sig') as f:
        f.write(huelle)
    AV.hoch(q, p, E + '\\spiegel_lauf.ps1')
    rc, aus = AV.alskonto(q, E + '\\spiegel_lauf.ps1', int(os.environ.get('VM_FRIST', '1500')))
    zeilen = [z for z in aus.splitlines() if z.lstrip().startswith(('SPIEGEL', 'GERUEST', 'PY_RC', 'ALSKONTO', 'Traceback', '  File'))
              or re.match(r'^\w*Error', z)]
    print('\n'.join(re.sub(r'\b\d{9,}\b', '<nr>', z) for z in zeilen)[-4000:])
    return 'PY_RC=0' in aus


ABLAGEN = os.path.join(REPO, 'tests', 'regel_register', 'uebung_ablagen.json')


def ablage_referenz(t, q, extra):
    """n2-übung (17.12.2026): Übungsdienst-Ablagen (Diktat + abgegeben + korrigiert, NUR maskiert, Leistungen ohne Nummern)
    → tests/regel_register/uebung_ablagen.json (Fälle ub:<id> des Qualitäts-Gates). Nur lesen."""
    i, arg = 0, []
    while i < len(extra):
        if extra[i] in ('--von', '--bis') and i + 1 < len(extra) and K.TAG_RE.match(extra[i + 1]):
            arg += extra[i:i + 2]
            i += 2
            continue
        raise SystemExit('UEBUNG_VM FEHLER Argumente')
    AV.hoch(q, os.path.join(HIER, 'ablage_referenz.py'), E + '\\ablage_referenz.py')
    ok, aus = alskonto_datei(t, q, E + '\\ablage_referenz.py', ['--basis', B] + arg, 900)
    faelle, zaehler = [], {}
    for z in aus.splitlines():
        if z.startswith('ABLAGE {'):
            faelle.append(json.loads(z[len('ABLAGE '):]))
        elif z.startswith('ABLAGE_ZAEHLER '):
            zaehler = json.loads(z[len('ABLAGE_ZAEHLER '):])
        elif z.startswith(('PY_RC', 'Traceback')) or re.match(r'^\w*Error', z):
            print(z)
    if not ok or not zaehler:
        print('UEBUNG_VM ABLAGE-REFERENZ ROT')
        return False
    for f in faelle:          # zweite Sicherung am Mac: keine langen Nummern/E-Mail im Repo
        for n in ('diktat', 'abgegeben', 'korrigiert'):
            if f.get(n) and (re.search(r'\d{5,}', f[n]) or '@' in f[n]):
                raise SystemExit(f'UEBUNG_VM FEHLER Maske {f["id"]} {n}')
    doc = ('Übungsdienst-Ablagen (Diktat der Übung, abgegeben, korrigiert – maskiert, vm_uebung.py ablage-referenz, '
           'tools/uebung/ablage_referenz.py). Fälle ub:<id> des Qualitäts-Gates (Nur-Befund-Weg, rg).')
    with open(ABLAGEN, 'w', encoding='utf-8') as f:
        json.dump({'_doc': doc, 'zaehler': zaehler, 'faelle': sorted(faelle, key=lambda x: x['id'])}, f,
                  ensure_ascii=False, indent=1)
        f.write('\n')
    print('UEBUNG_VM ABLAGE-REFERENZ', len(faelle), 'Fälle', json.dumps({k: v for k, v in zaehler.items() if k != 'tage'}))
    return True


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ('lage', 'einspielen', 'spiegeln', 'beleg', 'start', 'aus', 'zurueck', 'korrekturen',
                             'auffrischen', 'geruest', 'paritaet', 'neu-spiegeln', 'gate-paket', 'ablage-referenz',
                             'tagesliste'):
        raise SystemExit(__doc__)
    with tempfile.TemporaryDirectory() as t:
        q = AV.quelle(t)
        if a[0] in ('lage', 'beleg', 'start', 'aus', 'zurueck'):
            sys.exit(ps(q, a[0]))
        if a[0] == 'korrekturen':
            sys.exit(0 if korrekturen(t, q, a[1:]) else 1)
        if a[0] == 'spiegeln':
            sys.exit(0 if spiegeln(t, q, a[1], a[2:]) else 1)
        if a[0] == 'geruest':
            sys.exit(0 if geruest(t, q, a[1:]) else 1)
        if a[0] == 'tagesliste':
            sys.exit(0 if tagesliste(t, q, a[1:]) else 1)
        if a[0] == 'paritaet':
            sys.exit(0 if paritaet(t, q, a[1:]) else 1)
        if a[0] == 'gate-paket':        # Freigabe (freigabe.py): Gate mit dem Paket dieses Stands, ohne Einspielen
            z = paket(t)
            AV.hoch(q, z, E + '\\paket.zip')
            sys.exit(0 if paritaet(t, q, a[1:], paket_vm=E + '\\paket.zip') else 1)
        if a[0] == 'ablage-referenz':
            sys.exit(0 if ablage_referenz(t, q, a[1:]) else 1)
        if a[0] == 'neu-spiegeln':
            sys.exit(0 if alle_neu_spiegeln(t, q) else 1)
        if a[0] == 'auffrischen':
            if any(x not in ('--ohne-spiegel', '--trocken') for x in a[1:]):
                raise SystemExit('UEBUNG_VM FEHLER Argumente')
            ok = versionen_auffrischen(t, q, '--trocken' in a)
            if '--ohne-spiegel' not in a:
                ok2, aus = alskonto_py(t, q, 'auffrischen.py', ['--basis', B] + (['--trocken'] if '--trocken' in a else []))
                print('\n'.join(re.sub(r'\b\d{9,}\b', '<nr>', z) for z in aus.splitlines()
                                if z.startswith(('AUFFRISCHEN', 'SPIEGEL', 'GERUEST', 'PY_RC', 'Traceback'))
                                or re.match(r'^\w*Error', z)))
                ok = ok and ok2
            if not ('--trocken' in a):   # kaiscribe-knie-ganzbein-n1: Gate für die eingespielte Fassung (rot = melden)
                ok = paritaet(t, q, []) and ok
            sys.exit(0 if ok else 1)
        if any(x not in ('--konten', '--ohne-versionen', '--nach-spiegeln') for x in a[1:]):
            raise SystemExit('UEBUNG_VM FEHLER Argumente')
        z = paket(t)
        AV.hoch(q, z, E + '\\paket.zip')
        nach = '--nach-spiegeln' in a
        if not nach and not paritaet(t, q, [], paket_vm=E + '\\paket.zip'):   # Gate PFLICHT vor dem Einspielen
            print('UEBUNG_VM EINSPIELEN ABGEBROCHEN: Paritäts-Gate rot (nichts eingespielt)')
            sys.exit(1)
        if '--konten' in a:
            k = konten_anlegen(t)
            AV.hoch(q, k, E + '\\konten.json')
            os.remove(k)
        rc = ps(q, 'einrichten', 600)
        if rc == 0 and '--ohne-versionen' not in a:     # kaiscribe-uebung-versionen-n1: fehlende Versionen gleich mit
            rc = 0 if versionen_auffrischen(t, q) else 1
        if rc == 0 and nach:            # Übungsdaten neu (Brücken-Code), dann Gate – rot → voriges Paket zurück
            alle_neu_spiegeln(t, q)
            if not paritaet(t, q, []):
                print('UEBUNG_VM PARITAET ROT nach dem Neu-Spiegeln → zurück auf das vorige Paket')
                ps(q, 'zurueck')
                rc = 1
        sys.exit(rc)


if __name__ == '__main__':
    main()
