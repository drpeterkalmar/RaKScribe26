$ErrorActionPreference = 'Continue'
$ProgressPreference = 'SilentlyContinue'
$TAG = '3.35.29'; $SHA = '99b4523268e6bc7662ffa49876005f05b4586e37680dda8e8d04b20964f7d721'
$URL = "https://github.com/drpeterkalmar/RaKScribe26/releases/download/$TAG/KaiScribe.exe"
$W = Join-Path $env:LOCALAPPDATA 'hermes\work\ks_tausch'; New-Item -ItemType Directory -Force -Path $W | Out-Null
Copy-Item 'C:\RaK\einrichtung\ks_tausch\kaiscribe_x_tauschen.ps1' (Join-Path $W 'kaiscribe_x_tauschen.ps1') -Force
function T([string[]]$a) { & powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $W 'kaiscribe_x_tauschen.ps1') @a 2>&1 | ForEach-Object { "$_" } | Where-Object { $_ -notmatch 'daneben .*\.alt' } }
"Uhrzeit " + (Get-Date -Format 's') + " PC " + $env:COMPUTERNAME + " Benutzer " + $env:USERNAME
$v = Join-Path $W "v$TAG"
if (Test-Path $v) { Rename-Item $v ("v$TAG-alt-" + (Get-Date -Format 'HHmmss')) }
New-Item -ItemType Directory -Force -Path $v | Out-Null
try { Invoke-WebRequest -UseBasicParsing -Uri $URL -OutFile "$v\KaiScribe.exe" -TimeoutSec 600 } catch { "Download-Fehler: $_" }
$h = (Get-FileHash -LiteralPath "$v\KaiScribe.exe" -Algorithm SHA256).Hash.ToLower()
"Download Bytes " + (Get-Item "$v\KaiScribe.exe").Length + " SHA_OK=" + ($h -eq $SHA)
if ($h -ne $SHA) { Remove-Item "$v\KaiScribe.exe"; "KS_TAUSCH=rot GRUND=Download"; exit 1 }
T @('-Schritt', 'exe', '-Tag', $TAG, '-Sha', $SHA)
T @('-Schritt', 'lage')
$h2 = (Get-FileHash 'X:\KaiScribe\Programm\KaiScribe.exe' -Algorithm SHA256).Hash.ToLower(); "X_SHA_NACH=" + $h2 + " ok=" + ($h2 -eq $SHA)
'config_ini_hash=' + (Get-FileHash 'X:\KaiScribe\Programm\config.ini' -Algorithm SHA256).Hash.Substring(0,12)
'nur_befund.json vorhanden=' + (Test-Path 'X:\KaiScribe\Daten\nur_befund.json')
'spracherkennung_hash=' + (Get-FileHash 'X:\KaiScribe\Daten\spracherkennung.json' -Algorithm SHA256).Hash.Substring(0,12)
$a = @(Get-ChildItem -LiteralPath 'X:\KaiScribe\Programm' | Where-Object { $_.Name -like 'KaiScribe.exe.vor*.alt' } | Sort-Object LastWriteTime -Descending)
"Sicherungen: {0}; zurueck naehme {1}" -f $a.Count, $a[0].Name
