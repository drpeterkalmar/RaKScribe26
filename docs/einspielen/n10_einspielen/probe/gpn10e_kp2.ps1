$ErrorActionPreference = 'Continue'; $ProgressPreference = 'SilentlyContinue'
$D = 'C:\RaK\tmp\ks65n10e'
$W = "$D\work"
New-Item -ItemType Directory -Force -Path $W | Out-Null
$SHA = 'c861c71bf80f5aec241c5ed23ee98ffa2a93083c60c5c8ad02665a47835b282a'
$exe = "$W\KaiScribe_3.35.65.exe"
if (-not (Test-Path $exe)) { Invoke-WebRequest -UseBasicParsing -Uri 'https://github.com/drpeterkalmar/RaKScribe26/releases/download/3.35.65/KaiScribe.exe' -OutFile $exe -TimeoutSec 900 }
"SHA_OK=" + ((Get-FileHash $exe -Algorithm SHA256).Hash.ToLower() -eq $SHA)
"XEXE_SHA12=" + (Get-FileHash 'X:\KaiScribe\Programm\KaiScribe.exe' -Algorithm SHA256).Hash.Substring(0,12).ToLower()
$h1 = (Get-FileHash 'X:\KaiScribe\Daten\spracherkennung.json' -Algorithm SHA256).Hash.Substring(0,12)
& 'C:\Windows\py.exe' -3.12 -X utf8 "$D\gp_n10e.py" $exe "$D\faelle_kp2.json" "$W\ergebnis_kp2.json" 2>&1 | ForEach-Object { "$_" }
"spracherkennung_hash_gleich=" + ($h1 -eq (Get-FileHash 'X:\KaiScribe\Daten\spracherkennung.json' -Algorithm SHA256).Hash.Substring(0,12))
"XEXE_SHA12_NACH=" + (Get-FileHash 'X:\KaiScribe\Programm\KaiScribe.exe' -Algorithm SHA256).Hash.Substring(0,12).ToLower()
