#!/usr/bin/env python3
"""VM-Probe 3.35.76 : Probe-Skript + Fälle auf die VM (Gast, Nur-Befund, eigene Lauf-Datei im Gast-Ordner, nichts auf X:)."""
import os, sys
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, "..", "..", "..", "..", "tools", "buero"))
import vm_tausch as VT  # noqa: E402
SHA = sys.argv[1]
ps = r'''
$D = 'C:\RaK\tmp\ks76'; $W = "$D\work"
New-Item -ItemType Directory -Force -Path $W | Out-Null
foreach ($f in 'gp_76.py','faelle_rg.json') { Copy-Item -LiteralPath "C:\RaK\einrichtung\ks_tausch\$f" -Destination "$D\$f" -Force }
$SHA = '@SHA@'
$exe = "$W\KaiScribe_X.exe"
Copy-Item -LiteralPath 'X:\KaiScribe\Programm\KaiScribe.exe' -Destination $exe -Force
"XEXE_VERSION=" + (Get-Item 'X:\KaiScribe\Programm\KaiScribe.exe').VersionInfo.FileVersion
"XCFG_MODELLZEILE=" + ((Select-String -LiteralPath 'X:\KaiScribe\Programm\config.ini' -Pattern 'ANTHROPIC_MODELL').Line -join ' | ')
"SHA_OK=" + ((Get-FileHash $exe -Algorithm SHA256).Hash.ToLower() -eq $SHA)
"XEXE_SHA12=" + (Get-FileHash 'X:\KaiScribe\Programm\KaiScribe.exe' -Algorithm SHA256).Hash.Substring(0,12).ToLower()
$h1 = (Get-FileHash 'X:\KaiScribe\Daten\spracherkennung.json' -Algorithm SHA256).Hash.Substring(0,12)
foreach ($k in 'rg') {
  & 'C:\Windows\py.exe' -3.12 -X utf8 "$D\gp_76.py" $exe "$D\faelle_$k.json" "$W\ergebnis_$k.json" 2>&1 | ForEach-Object { "$_" }
}
"spracherkennung_hash_gleich=" + ($h1 -eq (Get-FileHash 'X:\KaiScribe\Daten\spracherkennung.json' -Algorithm SHA256).Hash.Substring(0,12))
"XEXE_SHA12_NACH=" + (Get-FileHash 'X:\KaiScribe\Programm\KaiScribe.exe' -Algorithm SHA256).Hash.Substring(0,12).ToLower()
'''.replace("@SHA@", SHA)
hoch = [os.path.join(HIER, n) for n in ("gp_76.py", "faelle_rg.json")]
aus = VT.lauf(ps, hoch=hoch, frist=3400)
open(os.path.join(HIER, "..", "vm_ergebnis", "beleg_aus.txt"), "w", encoding="utf-8").write(aus)
