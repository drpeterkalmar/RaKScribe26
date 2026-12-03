# Rueckweg kaiscribe-umzug-n3-rakscribe-weg: X:\_Archiv\20261203\RaKScribe -> X:\RaKScribe (als rakauto auf der Automaten-VM)
$ErrorActionPreference = 'Stop'
$Q = 'X:\_Archiv\20261203\RaKScribe'; $Z = 'X:\RaKScribe'
$RB = 'C:\Users\rakauto\AppData\Local\RaK-Befund'
function Z([string]$t) { (Get-Date -Format 'HH:mm:ss') + ' ' + $t }
if (Test-Path $Z) { Z 'X:\RaKScribe gibt es schon - nichts verschoben'; 'RUECKWEG=rot'; exit 1 }
Move-Item -LiteralPath $Q -Destination $Z
Z "zurueck: $Q -> $Z"
$an = @(Get-ChildItem (Join-Path $Z 'Daten') -Directory -Filter 'anfrage.aus-umzug-n3-*' | Sort-Object Name | Select-Object -Last 1)
if ($an.Count -and -not (Test-Path (Join-Path $Z 'Daten\anfrage'))) { Rename-Item $an[0].FullName 'anfrage'; Z ('anfrage zurueck aus ' + $an[0].Name) }
# DB-Dienst sanft neu (bedient danach wieder den alten Briefkasten mit)
$stopp = Join-Path $RB 'db-dienst.stopp'
[IO.File]::WriteAllText($stopp, 'rueckweg kaiscribe-umzug-n3')
$e = (Get-Date).AddSeconds(180)
do { Start-Sleep 3; $p = @(Get-CimInstance Win32_Process | Where-Object { [string]$_.CommandLine -match 'bruecke\.py"?\s+--db-dienst' }) } while ($p.Count -gt 0 -and (Get-Date) -lt $e)
Remove-Item $stopp -Force
Start-ScheduledTask -TaskPath '\RaK\' -TaskName 'RaK DB-Dienst'
Add-Content 'C:\RaK\einrichtung\aenderungen.log' ("{0:yyyy-MM-dd HH:mm:ss} kaiscribe-umzug-n3-rakscribe-weg RUECKWEG: X:\_Archiv\20261203\RaKScribe -> X:\RaKScribe, anfrage zurueck, DB-Dienst neu" -f (Get-Date))
Z 'Jetzt noch als rakadmin: C:\RaK\einrichtung\u3\spiegel_aus.ps1 -Schritt an'
'RUECKWEG=ok'
