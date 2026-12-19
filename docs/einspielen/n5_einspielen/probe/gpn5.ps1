$ErrorActionPreference = 'Continue'; $ProgressPreference = 'SilentlyContinue'
$D = 'C:\RaK\tmp\ks62n5'
$W = "$D\work"
New-Item -ItemType Directory -Force -Path $W | Out-Null
$SHA = '865382cc4a258c64925ed099107ef50cb5ed4167a7db0490d22cddcd8728a626'
$exe = "$W\KaiScribe_3.35.62.exe"
if (-not (Test-Path $exe)) { Invoke-WebRequest -UseBasicParsing -Uri 'https://github.com/drpeterkalmar/RaKScribe26/releases/download/3.35.62/KaiScribe.exe' -OutFile $exe -TimeoutSec 900 }
"SHA_OK=" + ((Get-FileHash $exe -Algorithm SHA256).Hash.ToLower() -eq $SHA)
"XEXE_SHA12=" + (Get-FileHash 'X:\KaiScribe\Programm\KaiScribe.exe' -Algorithm SHA256).Hash.Substring(0,12).ToLower()
$h1 = (Get-FileHash 'X:\KaiScribe\Daten\spracherkennung.json' -Algorithm SHA256).Hash.Substring(0,12)
& 'C:\Windows\py.exe' -3.12 -X utf8 "$D\gp_n5.py" $exe "$D\faelle_n5.json" "$W\ergebnis.json" 2>&1 | ForEach-Object { "$_" }
"spracherkennung_hash_gleich=" + ($h1 -eq (Get-FileHash 'X:\KaiScribe\Daten\spracherkennung.json' -Algorithm SHA256).Hash.Substring(0,12))
"XEXE_SHA12_NACH=" + (Get-FileHash 'X:\KaiScribe\Programm\KaiScribe.exe' -Algorithm SHA256).Hash.Substring(0,12).ToLower()
