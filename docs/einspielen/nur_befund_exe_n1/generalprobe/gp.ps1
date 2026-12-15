$ErrorActionPreference = 'Continue'; $ProgressPreference = 'SilentlyContinue'
$D = Join-Path $env:TEMP 'ksn3'
$W = Join-Path $env:LOCALAPPDATA 'hermes\work\gp_lauf'
New-Item -ItemType Directory -Force -Path $W | Out-Null
$SHA = '99b4523268e6bc7662ffa49876005f05b4586e37680dda8e8d04b20964f7d721'
$exe = "$W\KaiScribe_3.35.29.exe"
if (-not (Test-Path $exe)) { Invoke-WebRequest -UseBasicParsing -Uri 'https://github.com/drpeterkalmar/RaKScribe26/releases/download/3.35.29/KaiScribe.exe' -OutFile $exe -TimeoutSec 600 }
"SHA_OK=" + ((Get-FileHash $exe -Algorithm SHA256).Hash.ToLower() -eq $SHA)
"XEXE_SHA12=" + (Get-FileHash 'X:\KaiScribe\Programm\KaiScribe.exe' -Algorithm SHA256).Hash.Substring(0,12).ToLower()
$h1 = (Get-FileHash 'X:\KaiScribe\Daten\spracherkennung.json' -Algorithm SHA256).Hash.Substring(0,12)
& 'C:\Windows\py.exe' -3.12 -X utf8 "$D\gp.py" $exe "$env:LOCALAPPDATA\hermes\work\gp_basis\daten\20261215\anonym.json" "$W\ergebnis.json" 2>&1 | ForEach-Object { "$_" }
"spracherkennung_hash_gleich=" + ($h1 -eq (Get-FileHash 'X:\KaiScribe\Daten\spracherkennung.json' -Algorithm SHA256).Hash.Substring(0,12))
"XEXE_SHA12_NACH=" + (Get-FileHash 'X:\KaiScribe\Programm\KaiScribe.exe' -Algorithm SHA256).Hash.Substring(0,12).ToLower()
