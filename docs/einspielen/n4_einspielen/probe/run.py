# Mac: Probe-Dateien auf die VM laden und starten, später Ergebnis lesen. Aufruf: run.py start | lesen
import os, sys, tempfile
sys.path.insert(0, os.path.expanduser('~/dev/ris-mods/automaten_vm/mac'))
import abholer_vm as AV
HIER = os.path.dirname(os.path.abspath(__file__))
Z = 'C:\\RaK\\tmp\\ks62n4'
with tempfile.TemporaryDirectory() as t:
    q = AV.quelle(t)
    if sys.argv[1] == 'start':
        for f in ('gp_n4.py', 'faelle_n4.json', 'gpn4.ps1', 'start.ps1'):
            AV.hoch(q, os.path.join(HIER, f), Z + '\\' + f)
        print(AV.ps(q, os.path.join(HIER, 'start.ps1'), frist=300))
    else:
        s = os.path.join(t, 'l.ps1')
        open(s, 'w').write("Get-Content -Raw 'C:\\RaK\\tmp\\ks62n4\\aus.txt'\n")
        print(AV.ps(q, s, frist=120)[1])
