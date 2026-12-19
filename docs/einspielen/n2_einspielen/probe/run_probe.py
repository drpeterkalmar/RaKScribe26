#!/usr/bin/env python3
"""VM-Probe 3.35.69 (n2-einspielen): lädt Probe-Skript + Fälle auf die VM (Gast, Nur-Befund, kein CAS, nichts auf X: schreiben)."""
import os, sys
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, "..", "..", "..", "..", "tools", "buero"))
import vm_tausch as VT  # noqa: E402
SHA = sys.argv[1]
ps = r'''
$D = 'C:\RaK\tmp\ks69n2e'; $W = "$D\work"
New-Item -ItemType Directory -Force -Path $W | Out-Null
foreach ($f in 'gp_n2e.py','faelle_rg.json') { Copy-Item -LiteralPath "C:\RaK\einrichtung\ks_tausch\$f" -Destination "$D\$f" -Force }
$SHA = '@SHA@'
$exe = "$W\KaiScribe_3.35.69.exe"
if (-not (Test-Path $exe)) { Invoke-WebRequest -UseBasicParsing -Uri 'https://github.com/drpeterkalmar/RaKScribe26/releases/download/3.35.69/KaiScribe.exe' -OutFile $exe -TimeoutSec 900 }
"SHA_OK=" + ((Get-FileHash $exe -Algorithm SHA256).Hash.ToLower() -eq $SHA)
"XEXE_SHA12=" + (Get-FileHash 'X:\KaiScribe\Programm\KaiScribe.exe' -Algorithm SHA256).Hash.Substring(0,12).ToLower()
$h1 = (Get-FileHash 'X:\KaiScribe\Daten\spracherkennung.json' -Algorithm SHA256).Hash.Substring(0,12)
foreach ($k in 'rg') {
  & 'C:\Windows\py.exe' -3.12 -X utf8 "$D\gp_n2e.py" $exe "$D\faelle_$k.json" "$W\ergebnis_$k.json" 2>&1 | ForEach-Object { "$_" }
}
"spracherkennung_hash_gleich=" + ($h1 -eq (Get-FileHash 'X:\KaiScribe\Daten\spracherkennung.json' -Algorithm SHA256).Hash.Substring(0,12))
"XEXE_SHA12_NACH=" + (Get-FileHash 'X:\KaiScribe\Programm\KaiScribe.exe' -Algorithm SHA256).Hash.Substring(0,12).ToLower()
'''.replace("@SHA@", SHA)
hoch = [os.path.join(HIER, n) for n in ("gp_n2e.py", "faelle_rg.json")]
aus = VT.lauf(ps, hoch=hoch, frist=1500)
open(os.path.join(HIER, "..", "vm_ergebnis", "lauf_aus.txt"), "w", encoding="utf-8").write(aus)
