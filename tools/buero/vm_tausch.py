#!/usr/bin/env python3
r"""KaiScribe-EXE auf X: über die VM tauschen bzw. zurück (kaiscribe-nb-aufnahme-fehlt-n1, 15.12.2026).

Der Büro-PC (CASWS14) ist seit 12.12.2026 aus; die VM (DEXA, Konto rakauto, X: über C:\RaK\laufwerke.cmd) führt dasselbe
Tauschskript aus (ris-mods ordi-hermes/kaiscribe_x_tauschen.ps1 2.1: Sicherung *.vor<Tag>-<Zeit>.alt, Ruhe-Sperre, Zeitsperre
Mo–Fr 06:30–20:10, nie hart beenden). Ausgabe nur Zeiten/Größen/SHA256/Versionen.

  python3 tools/buero/vm_tausch.py lage                       nur lesen: EXE auf X:, Sicherungen, Wächter-Lebenszeichen je PC,
                                                              welche Sicherung „zurueck“ nähme
  python3 tools/buero/vm_tausch.py exe <Tag> <sha256> <datei> [--trotzdem]
                                                              EXE (geprüft) auf die VM, dann -Schritt exe (nur mit grünem
                                                              Freigabe-Beleg: tools/uebung/freigabe.py ok <Tag> --commit <Tag>;
                                                              --trotzdem = auch Mo–Fr 06:30–20:10, nur auf Peters Wort –
                                                              Ruhe-Sperre 20 min und „nicht umbenennbar“ gelten weiter)
                                                              --beleg-commit <sha> = Beleg gegen diesen Commit statt gegen das Tag prüfen
                                                              (wenn nach dem Tag nur Test-/Werkzeugdateien geändert wurden, z. B. 3.35.72)
  python3 tools/buero/vm_tausch.py zurueck [--trotzdem]       RÜCKWEG: jüngste KaiScribe.exe.vor*.alt wieder an ihren Platz
                                                              (--trotzdem = auch Mo–Fr 06:30–20:10, nur auf Peters/Georgs Wort)
rc 0 = ok/gelesen.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
RIS = os.path.expanduser('~/dev/ris-mods')
sys.path.insert(0, os.path.join(RIS, 'automaten_vm', 'mac'))
Z = 'C:\\RaK\\einrichtung\\ks_tausch'
TAUSCH_PS1 = os.path.join(RIS, 'ordi-hermes', 'kaiscribe_x_tauschen.ps1')
if sys.platform.startswith('linux') and not os.environ.get('VM_SSH_HOST'):
    os.environ['VM_SSH_HOST'] = 'dexa-vm-admin'  # Hetzner: ssh-config-Eintrag statt rakadmin@IP (scp sonst „Connection closed“)

KOPF = r"""$ErrorActionPreference = 'Continue'
$W = Join-Path $env:LOCALAPPDATA 'hermes\work\ks_tausch'
New-Item -ItemType Directory -Force -Path $W | Out-Null
Copy-Item -LiteralPath 'C:\RaK\einrichtung\ks_tausch\kaiscribe_x_tauschen.ps1' -Destination (Join-Path $W 'kaiscribe_x_tauschen.ps1') -Force
"Uhrzeit " + (Get-Date -Format 'yyyy-MM-dd HH:mm:ss') + " PC " + $env:COMPUTERNAME + " Benutzer " + $env:USERNAME
function T([string[]]$a) { & powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $W 'kaiscribe_x_tauschen.ps1') @a 2>&1 | ForEach-Object { "$_" } }
"""
LAGE = r"""
T @('-Schritt', 'lage') | Where-Object { $_ -notmatch 'daneben .*\.alt' }
$p = 'X:\KaiScribe\Programm'
$a = @(Get-ChildItem -LiteralPath $p -ErrorAction SilentlyContinue | Where-Object { $_.Name -like 'KaiScribe.exe.vor*.alt' } | Sort-Object LastWriteTime -Descending)
"Sicherungen: {0}; zurueck naehme {1} sha={2}" -f $a.Count, $a[0].Name, (Get-FileHash -LiteralPath $a[0].FullName -Algorithm SHA256).Hash.Substring(0,12).ToLower()
"--- Lebenszeichen Waechter (je PC)"
Get-ChildItem -LiteralPath 'X:\KaiScribe\Daten\waechter' -Filter *.json -ErrorAction SilentlyContinue | ForEach-Object {
  try { $j = Get-Content -LiteralPath $_.FullName -Raw | ConvertFrom-Json } catch { $j = $null }
  "{0} version={1} zustand={2} alter_min={3}" -f $_.BaseName, $j.version, $j.zustand, [int]((Get-Date) - $_.LastWriteTime).TotalMinutes }
"""


def lauf(ps1_text, hoch=(), frist=900):
    import abholer_vm as AV  # noqa: PLC0415
    with tempfile.TemporaryDirectory() as t:
        q = AV.quelle(t)
        for d in list(hoch) + [TAUSCH_PS1]:
            AV.hoch(q, d, Z + '\\' + os.path.basename(d))
        s = os.path.join(t, 'ks_schritt.ps1')
        with open(s, 'w', encoding='utf-8-sig') as f:
            f.write(KOPF + ps1_text)
        AV.hoch(q, s, Z + '\\ks_schritt.ps1')
        h = os.path.join(t, 'huelle.ps1')
        with open(h, 'w', encoding='utf-8-sig') as f:
            f.write("$ErrorActionPreference = 'Continue'\n[Console]::OutputEncoding = [Text.Encoding]::UTF8\n"
                    "$a = @('/c', 'C:\\RaK\\laufwerke.cmd', 'powershell.exe', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', "
                    "'%s\\ks_schritt.ps1')\n& cmd.exe @a 2>&1 | ForEach-Object { \"$_\" }\n'PS_RC=' + $LASTEXITCODE\n" % Z)
        AV.hoch(q, h, Z + '\\huelle.ps1')
        try:
            _rc, aus = AV.alskonto(q, Z + '\\huelle.ps1', frist)
        except (Exception, SystemExit) as e:  # noqa: BLE001 – Hetzner: Vaultwarden-Eintrag rakauto fehlt (VwEintragFehlt)
            # Ersatzweg (kaiscribe-3-35-59-tausch-wiederholen, 18.12.2026): als rakadmin Einmal-Aufgabe für das
            # angemeldete Konto rakauto (Interactive, ohne Kennwort, mit X:), Ausgabe aus Datei, Aufgabe danach weg.
            import signal  # noqa: PLC0415
            signal.alarm(0)  # kennwort() hat alarm(120) gesetzt und nicht zurückgenommen (sonst rc 142 mitten im Lauf)
            print('alskonto nicht möglich (%s) – Ersatzweg Einmal-Aufgabe rakauto' % type(e).__name__)
            name = 'k' + str(os.getpid())
            _rc, aus = AV.ps(q, os.path.join(HIER, 'vm_tausch_task.ps1'), '-Name %s -Frist %d' % (name, frist), '',
                             frist + 120)
    print(aus)
    return aus


def main(a):
    if not a or a[0] not in ('lage', 'exe', 'zurueck'):
        print(__doc__)
        return 2
    if a[0] == 'lage':
        aus = lauf(LAGE)
        return 0 if 'KS_TAUSCH=gelesen' in aus else 1
    if a[0] == 'zurueck':
        extra = ", '-Trotzdem'" if '--trotzdem' in a else ''
        aus = lauf("T @('-Schritt', 'zurueck'%s)\n" % extra + LAGE)
        return 0 if 'KS_TAUSCH=ok SCHRITT=zurueck' in aus else 1
    if len(a) < 4 or not re.fullmatch(r'\d+\.\d+\.\d+', a[1]) or not re.fullmatch(r'[0-9a-f]{64}', a[2]):
        print(__doc__)
        return 2
    tag, sha, datei = a[1], a[2], a[3]
    bc = a[a.index('--beleg-commit') + 1] if '--beleg-commit' in a and a.index('--beleg-commit') + 1 < len(a) else tag
    r = subprocess.run([sys.executable, os.path.join(REPO, 'tools', 'uebung', 'freigabe.py'), 'ok', tag, '--commit', bc],
                       capture_output=True, text=True, timeout=120)
    print(r.stdout.strip())
    if r.returncode:
        return 1
    ps = (r"""$v = Join-Path $W 'v%(tag)s'
New-Item -ItemType Directory -Force -Path $v | Out-Null
Copy-Item -LiteralPath 'C:\RaK\einrichtung\ks_tausch\%(name)s' -Destination (Join-Path $v 'KaiScribe.exe') -Force
T @('-Schritt', 'exe', '-Tag', '%(tag)s', '-Sha', '%(sha)s'%(trotzdem)s)
""" % {'tag': tag, 'sha': sha, 'name': os.path.basename(datei),
       'trotzdem': ", '-Trotzdem'" if '--trotzdem' in a else ''}) + LAGE
    aus = lauf(ps, hoch=[datei])
    if not re.search(r'KS_TAUSCH=(ok|schon) SCHRITT=exe', aus):
        return 1
    print('NOCH NICHT FERTIG: am Büro-PC CASWS14 Wächter-Start (version=%s, laeuft) UND offene "Error"-Fenster prüfen; '
          'bei Fehlern altes KaiScribe-Fenster normal schließen und neu starten.' % tag)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
