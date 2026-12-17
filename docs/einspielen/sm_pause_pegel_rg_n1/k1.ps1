# sm-pause-pegel-rg-n1-kontrolle: NUR LESEN (RL, Lebenszeichen, config.ini PEGEL-Zeilen). ASCII only. Keine Befundtexte.
$ErrorActionPreference = 'Continue'
function M([string]$s) { $s = $s -replace '2026(\d\d)(\d\d)(\d{3})', 'R$1$2.$3'; $s = $s -replace '\d{9,}', '<N>'; if ($s.Length -gt 260) { $s = $s.Substring(0,260) }; $s }
"0) jetzt " + (Get-Date -Format 'yyyy-MM-dd HH:mm:ss') + " auf " + $env:COMPUTERNAME
$RL = 'X:\KaiScribe\Programm\rakscribe.log'; $RL1 = $RL + '.1'
$z = @()
foreach ($f in @($RL1, $RL)) { if (Test-Path $f) { $c = Get-Content $f -Encoding UTF8; "RL {0}: {1} Zeilen, erste {2}, LWT {3:yyyy-MM-dd HH:mm:ss}" -f (Split-Path $f -Leaf), $c.Count, (($c | Select-Object -First 1) -replace '^(.{0,22}).*','$1'), (Get-Item $f).LastWriteTime; $z += $c } else { "fehlt $f" } }
"1) Lebenszeichen"
Get-ChildItem 'X:\KaiScribe\Daten\waechter' -Filter *.json -ErrorAction SilentlyContinue | Sort-Object LastWriteTime | ForEach-Object {
  $j = $null; try { $j = Get-Content $_.FullName -Raw -Encoding UTF8 | ConvertFrom-Json } catch {}
  $felder = if ($j) { ($j.PSObject.Properties | Where-Object { $_.Name -match 'version|host|pc|benutzer|user|zeit|start|stand' } | ForEach-Object { "$($_.Name)=$($_.Value)" }) -join '; ' } else { 'unlesbar' }
  "{0} | {1:yyyy-MM-dd HH:mm:ss} | {2}" -f $_.Name, $_.LastWriteTime, (M $felder) }
$exe = Get-Item 'X:\KaiScribe\Programm\KaiScribe.exe' -ErrorAction SilentlyContinue
if ($exe) { "EXE FileVersion={0} Length={1} LWT={2:yyyy-MM-dd HH:mm:ss}" -f $exe.VersionInfo.FileVersion, $exe.Length, $exe.LastWriteTime }
"2) config.ini PEGEL-Zeilen"
$ci = 'X:\KaiScribe\Programm\config.ini'
if (Test-Path $ci) { "config LWT {0:yyyy-MM-dd HH:mm:ss} Hash {1}" -f (Get-Item $ci).LastWriteTime, ((Get-FileHash $ci -Algorithm SHA256).Hash.Substring(0,12)); Get-Content $ci | Where-Object { $_ -match 'PEGEL' } | ForEach-Object { "CFG: $_" } }
Get-ChildItem 'X:\KaiScribe\Programm' -Filter 'config.ini*' | ForEach-Object { "Datei {0} {1:yyyy-MM-dd HH:mm:ss}" -f $_.Name, $_.LastWriteTime }
"3) SM-Zeilen 15.-17.12. (gefiltert)"
$pat = 'SpeechMagic-Diktat \(\w+\) erkannt|Pause erkannt|es wird gesprochen|Kontrolle nach|Diktat geschlossen|NICHT eingef|nicht mehr im Text|nicht ruhig|Versuch \d+/\d+|Stille-Schwelle|Prozess .* gestartet|Prozess endet|Fortsetzung|Diktat zu vor|Notschalter|startet neu'
$z | Where-Object { $_ -match '^\[?2026-12-1[567] ' -and $_ -match '\[SM\]' -and $_ -match $pat } | ForEach-Object { "L: " + (M $_) }
'K1=ok'
