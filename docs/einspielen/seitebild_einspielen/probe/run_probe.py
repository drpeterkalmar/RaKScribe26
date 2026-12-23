#!/usr/bin/env python3
"""VM-Probe Stufe „bild“: run_probe.py neu <sha256> | x <sha256> [e]  (neu = EXE aus dem Release, x = Datei von X:)."""
import json, os, sys
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, "..", "..", "..", "..", "tools", "buero"))
import vm_tausch as VT  # noqa: E402
WAS, SHA = sys.argv[1], sys.argv[2]
NUR = sys.argv[3] if len(sys.argv) > 3 else ""
NAME = WAS + (("_" + (NUR if len(NUR) == 1 else "teil")) if NUR else "")
faelle = json.load(open(os.path.join(HIER, "faelle.json"), encoding="utf-8"))
if NUR:
    faelle = [f for f in faelle if f["gruppe"] == NUR or any(t in f["id"] for t in NUR.split(","))]
fdatei = os.path.join(HIER, "faelle_%s.json" % NAME)
json.dump(faelle, open(fdatei, "w", encoding="utf-8"), ensure_ascii=False)
hole = ("if (-not (Test-Path $exe)) { Invoke-WebRequest -UseBasicParsing -Uri 'https://github.com/drpeterkalmar/RaKScribe26/releases/download/3.35.78/KaiScribe.exe' -OutFile $exe -TimeoutSec 900 }"
        if WAS == "neu" else "Copy-Item -LiteralPath 'X:\\KaiScribe\\Programm\\KaiScribe.exe' -Destination $exe -Force")
ps = r'''
$D = 'C:\RaK\tmp\ks78'; $W = "$D\work_@N@"
New-Item -ItemType Directory -Force -Path $W | Out-Null
foreach ($f in 'gp_78.py','faelle_@N@.json') { Copy-Item -LiteralPath "C:\RaK\einrichtung\ks_tausch\$f" -Destination "$D\$f" -Force }
$exe = "$W\KaiScribe.exe"
@HOLE@
"SHA_OK=" + ((Get-FileHash $exe -Algorithm SHA256).Hash.ToLower() -eq '@SHA@')
"XEXE_SHA12=" + (Get-FileHash 'X:\KaiScribe\Programm\KaiScribe.exe' -Algorithm SHA256).Hash.Substring(0,12).ToLower()
& 'C:\Windows\py.exe' -3.12 -X utf8 "$D\gp_78.py" $exe "$D\faelle_@N@.json" "$W\ergebnis.json" 2>&1 | ForEach-Object { "$_" }
'''.replace("@N@", NAME).replace("@SHA@", SHA).replace("@HOLE@", hole)
aus = VT.lauf(ps, hoch=[os.path.join(HIER, "gp_78.py"), fdatei], frist=3400)
open(os.path.join(HIER, "..", "vm_ergebnis", "lauf_%s.txt" % NAME), "w", encoding="utf-8").write(aus)
os.unlink(fdatei)
print(aus[-600:])
