$ErrorActionPreference = 'Continue'; $ProgressPreference = 'SilentlyContinue'
$D = 'C:\RaK\tmp\ks62n4'
$W = "$D\work"
New-Item -ItemType Directory -Force -Path $W | Out-Null
$SHA = 'cba54892a99e5847a619e535a379dcc3385575199883280428ebabf8b5846436'
$exe = "$W\KaiScribe_3.35.61.exe"
if (-not (Test-Path $exe)) { Invoke-WebRequest -UseBasicParsing -Uri 'https://github.com/drpeterkalmar/RaKScribe26/releases/download/3.35.61/KaiScribe.exe' -OutFile $exe -TimeoutSec 900 }
"SHA_OK=" + ((Get-FileHash $exe -Algorithm SHA256).Hash.ToLower() -eq $SHA)
"XEXE_SHA12=" + (Get-FileHash 'X:\KaiScribe\Programm\KaiScribe.exe' -Algorithm SHA256).Hash.Substring(0,12).ToLower()
$h1 = (Get-FileHash 'X:\KaiScribe\Daten\spracherkennung.json' -Algorithm SHA256).Hash.Substring(0,12)
& 'C:\Windows\py.exe' -3.12 -X utf8 "$D\gp_n4.py" $exe "$D\faelle_n4.json" "$W\ergebnis.json" 2>&1 | ForEach-Object { "$_" }
"spracherkennung_hash_gleich=" + ($h1 -eq (Get-FileHash 'X:\KaiScribe\Daten\spracherkennung.json' -Algorithm SHA256).Hash.Substring(0,12))
"XEXE_SHA12_NACH=" + (Get-FileHash 'X:\KaiScribe\Programm\KaiScribe.exe' -Algorithm SHA256).Hash.Substring(0,12).ToLower()
