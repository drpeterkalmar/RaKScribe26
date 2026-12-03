# kaiscribe-umzug-n3: Kontrolle nach dem Verschieben (nur lesen, als rakauto mit X:)
param([string]$Seit = '')
$ErrorActionPreference = 'Continue'
$t = [datetime]::ParseExact($Seit, 'yyyy-MM-ddTHH:mm:ss', $null)
function Z([string]$x) { (Get-Date -Format 'HH:mm:ss') + ' ' + $x }
Z ("X:\RaKScribe da={0}; Archiv da={1}; RUECKWEG.txt={2}; rueckweg_rakscribe.ps1={3}" -f (Test-Path X:\RaKScribe), (Test-Path X:\_Archiv\20261203\RaKScribe), (Test-Path X:\_Archiv\20261203\RUECKWEG.txt), (Test-Path X:\_Archiv\20261203\rueckweg_rakscribe.ps1))
Get-ChildItem X:\ -Directory | ? { $_.Name -match '(?i)scribe' } | % { Z ('X-ORDNER ' + $_.Name) }
"== Lebenszeichen"
Get-ChildItem X:\KaiScribe\Daten\waechter -Filter *.json | % { $j = Get-Content $_.FullName -Raw | ConvertFrom-Json; Z ("LZ {0} geaendert {1:HH:mm:ss} version={2} zustand={3} start={4}" -f $_.Name, $_.LastWriteTime, $j.version, $j.zustand, $j.start) }
"== DB-Dienst seit Verschieben"
$L = 'C:\Users\rakauto\AppData\Local\RaK-Befund\db-dienst.log'
$z = @(Get-Content $L -Tail 3000 -Encoding UTF8 | ? { $_ -match '^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)' -and [datetime]$Matches[1] -ge $t })
Z ("DBLOG zeilen={0} dienst-alt={1} fehler={2}" -f $z.Count, @($z | ? { $_ -match 'dienst-alt' }).Count, @($z | ? { $_ -cmatch 'Fehler|Traceback|Error' }).Count)
$z | ? { $_ -cmatch 'Fehler|Traceback|Error|dienst-alt' } | select -First 5 | % { '  ' + $_.Substring(0, [Math]::Min(200, $_.Length)) }
Z ('dienst.json neu ' + (Get-Item X:\KaiScribe\Daten\dienst.json).LastWriteTime.ToString('HH:mm:ss'))
"== Opus-Senf"
Z ('Poller-Prozesse=' + @(Get-CimInstance Win32_Process | ? { [string]$_.CommandLine -match 'senf_opus_vm\.py' }).Count)
foreach ($f in @(Get-ChildItem C:\RaK\opus_senf\log\takt_letzt.txt, C:\RaK\opus_senf\log\vm_opus_letzt.txt)) { $x = ((Get-Content $f.FullName | Out-String) -replace '\s+', ' '); Z ("{0} {1:HH:mm:ss}: {2}" -f $f.Name, $f.LastWriteTime, $x.Substring(0, [Math]::Min(400, $x.Length))) }
Get-ScheduledTask -TaskPath '\RaK\' | ? { $_.TaskName -match '(?i)senf' } | % { $i = $_ | Get-ScheduledTaskInfo; Z ("AUFGABE {0} {1} letzter={2:HH:mm:ss} rc={3} naechster={4:HH:mm:ss}" -f $_.TaskName, $_.State, $i.LastRunTime, $i.LastTaskResult, $i.NextRunTime) }
$sl = @(Get-Content C:\RaK\opus_senf\log\senf_202612.log -Tail 3000 -Encoding UTF8 | ? { $_ -match '^(\d{4}-\d\d-\d\d[ T]\d\d:\d\d:\d\d)' -and [datetime]($Matches[1] -replace 'T',' ') -ge $t })
Z ("SENF.LOG seit Verschieben zeilen={0} fehler={1}" -f $sl.Count, @($sl | ? { $_ -cmatch 'FEHLER|Traceback|RaKScribe' }).Count)
Z ('senf neu: ' + @(Get-ChildItem X:\KaiScribe\Daten\senf | ? { $_.LastWriteTime -ge $t }).Count + ' seit Verschieben, juengste ' + (Get-ChildItem X:\KaiScribe\Daten\senf | sort LastWriteTime -Desc | select -First 1).LastWriteTime.ToString('MM-dd HH:mm'))
"== DEXA-Automat (trocken: Import + Freigabe-Suche)"
& py -3.12 -X utf8 (Join-Path $env:TEMP 'ksn3\dexa_trocken.py') 2>&1 | select -Last 3
$al = 'C:\Users\rakauto\AppData\Local\hermes\work\dexa_sr\automat\automat.log'
$d = @(Get-Content $al -Encoding UTF8 -Tail 2000 | ? { $_.Length -ge 19 -and $_.Substring(0, 19) -ge $Seit })
Z ("AUTOMAT.LOG seit Verschieben zeilen={0} fehler={1}" -f $d.Count, @($d | ? { $_ -cmatch 'FEHLER|Traceback' }).Count)
$ap = 'C:\Users\rakauto\AppData\Local\hermes\work\dexa_sr\automat\automat_an_peter.txt'
if (Test-Path $ap) { Z ('AN_PETER ' + (Get-Item $ap).LastWriteTime.ToString('HH:mm:ss') + ' ' + (@(Get-Content $ap -Encoding UTF8 | ? { $_ -match '^DEXA_STAND' })[0])) }
"== Formatierer-Zeiger (zentral_umschalten -Lage -Probe)"
& powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $env:TEMP 'ksn3\zentral_umschalten.ps1') -Lage -Probe 2>&1 | select -First 12 | % { '  ' + $_ }
Get-ChildItem X:\KaiScribe\Daten\protokolle -Filter 'format_DEXA.log' | % { Z ("format_DEXA.log {0:HH:mm:ss}" -f $_.LastWriteTime) }
"== Spiegel"
Z ('Spiegel-Log juengste Zeile: ' + (Get-Content C:\RaK\umzug_n2\spiegel.log -Tail 1).Substring(0, 40))
'NACH=fertig'
