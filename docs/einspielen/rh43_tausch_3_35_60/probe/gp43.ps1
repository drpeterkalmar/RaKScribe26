$ErrorActionPreference = 'Continue'; $ProgressPreference = 'SilentlyContinue'
$D = Join-Path $env:TEMP 'ks43'
$W = Join-Path $env:LOCALAPPDATA 'hermes\work\gp43'
New-Item -ItemType Directory -Force -Path $W | Out-Null
$SHA = '006ce572365b0b40d6b2b4c3d1ca27c8961a7764dac5546a169dcb5a26444bb4'
$exe = "$W\KaiScribe_3.35.60.exe"
if (-not (Test-Path $exe)) { Invoke-WebRequest -UseBasicParsing -Uri 'https://github.com/drpeterkalmar/RaKScribe26/releases/download/3.35.60/KaiScribe.exe' -OutFile $exe -TimeoutSec 900 }
"SHA_OK=" + ((Get-FileHash $exe -Algorithm SHA256).Hash.ToLower() -eq $SHA)
"XEXE_SHA12=" + (Get-FileHash 'X:\KaiScribe\Programm\KaiScribe.exe' -Algorithm SHA256).Hash.Substring(0,12).ToLower()
$h1 = (Get-FileHash 'X:\KaiScribe\Daten\spracherkennung.json' -Algorithm SHA256).Hash.Substring(0,12)
& 'C:\Windows\py.exe' -3.12 -X utf8 "$D\gp_rh43.py" $exe "$D\soll_rh43.json" 'C:\RaK\kaiscribe_uebung\daten\20261218\anonym.json' 'RH43,RH10,RH16,RH22,RH28,RH46,RH53,RH78' "$W\ergebnis.json" 2>&1 | ForEach-Object { "$_" }
"spracherkennung_hash_gleich=" + ($h1 -eq (Get-FileHash 'X:\KaiScribe\Daten\spracherkennung.json' -Algorithm SHA256).Hash.Substring(0,12))
"XEXE_SHA12_NACH=" + (Get-FileHash 'X:\KaiScribe\Programm\KaiScribe.exe' -Algorithm SHA256).Hash.Substring(0,12).ToLower()
