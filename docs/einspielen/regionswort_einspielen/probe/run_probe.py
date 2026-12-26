#!/usr/bin/env python3
"""VM-Abnahme: run_probe.py <version> <sha256> [<id,id> = nur diese Fälle] → ../vm_ergebnis/<version>.json"""
import base64, os, sys, json
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, "..", "..", "..", "..", "tools", "buero"))
import vm_tausch as VT  # noqa: E402
V, SHA = sys.argv[1], sys.argv[2]
faelle = json.load(open(os.path.join(HIER, "faelle.json"), encoding="utf-8"))
if len(sys.argv) > 3:
    faelle = [f for f in faelle if f["id"] in sys.argv[3].split(",")]
fp = os.path.join(HIER, "faelle_%s.json" % V)
json.dump(faelle, open(fp, "w", encoding="utf-8"), ensure_ascii=False)
ps = r'''
$D = 'C:\RaK\tmp\ks_probe_@V@'; $W = "$D\work"
New-Item -ItemType Directory -Force -Path $W | Out-Null
foreach ($f in 'gp.py','faelle_@V@.json') { Copy-Item -LiteralPath "C:\RaK\einrichtung\ks_tausch\$f" -Destination "$D\$f" -Force }
$exe = "$W\KaiScribe_@V@.exe"
if (-not (Test-Path $exe)) { Invoke-WebRequest -UseBasicParsing -Uri 'https://github.com/drpeterkalmar/RaKScribe26/releases/download/@V@/KaiScribe.exe' -OutFile $exe -TimeoutSec 900 }
"SHA_OK=" + ((Get-FileHash $exe -Algorithm SHA256).Hash.ToLower() -eq '@SHA@')
"XEXE_SHA12=" + (Get-FileHash 'X:\KaiScribe\Programm\KaiScribe.exe' -Algorithm SHA256).Hash.Substring(0,12).ToLower()
& 'C:\Windows\py.exe' -3.12 -X utf8 "$D\gp.py" $exe "$D\faelle_@V@.json" "$W\ergebnis.json" 2>&1 | ForEach-Object { "$_" }
"B64=" + [Convert]::ToBase64String([IO.File]::ReadAllBytes("$W\ergebnis.json"))
'''.replace("@V@", V).replace("@SHA@", SHA)
aus = VT.lauf(ps, hoch=[os.path.join(HIER, "gp.py"), fp], frist=3400)
os.remove(fp)
erg = os.path.join(HIER, "..", "vm_ergebnis", V + ("_teil" if len(sys.argv) > 3 else "") + ".json")
for z in aus.splitlines():
    if z.startswith("B64="):
        open(erg, "wb").write(base64.b64decode(z[4:]))
    else:
        print(z)
