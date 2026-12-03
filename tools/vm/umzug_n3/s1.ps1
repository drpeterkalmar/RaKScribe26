# kaiscribe-umzug-n3 Schritt 1 (als rakauto in der Sitzung): Spiegel aus, DB-Dienst sanft neu ohne [dienst-alt]
$ErrorActionPreference = 'Stop'
$RB = 'C:\Users\rakauto\AppData\Local\RaK-Befund'
$L = Join-Path $RB 'db-dienst.log'
$AEND = 'C:\RaK\einrichtung\aenderungen.log'
$ZEIT = Get-Date -Format 'yyyyMMdd-HHmmss'
function Z([string]$t) { (Get-Date -Format 'HH:mm:ss') + ' ' + $t }
function Proz { @(Get-CimInstance Win32_Process | Where-Object { [string]$_.CommandLine -match 'bruecke\.py"?\s+--db-dienst' }) }
# Ruhe: Roboter 60 s still, kein Word
$ende = (Get-Date).AddMinutes(10); $ruhig = $false
do {
  $rob = Get-Content $L -Tail 400 -Encoding UTF8 | Where-Object { $_ -match '^\d{4}-\d\d-\d\d \d\d:\d\d:\d\d \[roboter\]' } | Select-Object -Last 1
  $t1 = if ($rob) { [datetime]::ParseExact($rob.Substring(0, 19), 'yyyy-MM-dd HH:mm:ss', $null) } else { [datetime]::MinValue }
  $word = @(Get-Process WINWORD -ErrorAction SilentlyContinue).Count
  if ($t1 -lt (Get-Date).AddSeconds(-60) -and $word -eq 0) { $ruhig = $true; break }
  Start-Sleep 10
} while ((Get-Date) -lt $ende)
Z ("RUHE={0} letzte Roboterzeile {1:HH:mm:ss} word={2}" -f $ruhig, $t1, $word)
if (-not $ruhig) { 'S1=rot keine Ruhe'; exit 1 }
# 1. Spiegel aus
try { Disable-ScheduledTask -TaskPath '\RaK\' -TaskName 'KaiScribe Uebergang-Spiegel' | Out-Null; Z ('SPIEGEL ' + (Get-ScheduledTask -TaskPath '\RaK\' -TaskName 'KaiScribe Uebergang-Spiegel').State) } catch { Z ("SPIEGEL disable fehlgeschlagen: " + $_.Exception.Message) }
# 2. DB-Dienst sanft stoppen
$stopp = Join-Path $RB 'db-dienst.stopp'
[IO.File]::WriteAllText($stopp, "kaiscribe-umzug-n3 $ZEIT")
$e2 = (Get-Date).AddSeconds(180)
do { Start-Sleep 3; $p = Proz } while ($p.Count -gt 0 -and (Get-Date) -lt $e2)
if ($p.Count -gt 0) { Remove-Item $stopp -Force; Z ('DB-Dienst endet nicht: ' + (($p | % { $_.ProcessId }) -join ',') + ' - Stopp zurueck'); 'S1=rot'; exit 1 }
Z 'DB-Dienst sanft beendet'
# 3. alter Briefkasten: anfrage umbenennen (leer) -> neuer Dienst bedient ihn nicht mehr
$an = 'X:\RaKScribe\Daten\anfrage'
if (Test-Path $an) { $n = @(Get-ChildItem $an -Force).Count; Rename-Item $an "anfrage.aus-umzug-n3-$ZEIT"; Z "anfrage ($n Dateien) -> anfrage.aus-umzug-n3-$ZEIT" }
Z ('dienst.json alt da: ' + (Test-Path 'X:\RaKScribe\Daten\dienst.json'))
# 4. starten
Remove-Item $stopp -Force
$t0 = Get-Date
Start-ScheduledTask -TaskPath '\RaK\' -TaskName 'RaK DB-Dienst'
Start-Sleep 50
Get-Content $L -Tail 300 -Encoding UTF8 | Where-Object { $_ -match '^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)' -and [datetime]$Matches[1] -ge $t0.AddSeconds(-2) -and $_ -match '\[dienst(-alt)?\]|\[roboter\] v|Übergang|Fehler|Traceback' } | ForEach-Object { 'DBLOG ' + $_.Substring(0, [Math]::Min(200, $_.Length)) }
$p = Proz
Z ('PROZ=' + (($p | % { $_.ProcessId }) -join ','))
Add-Content $AEND ("{0:yyyy-MM-dd HH:mm:ss} kaiscribe-umzug-n3-rakscribe-weg: Aufgabe '\RaK\KaiScribe Uebergang-Spiegel' deaktiviert; DB-Dienst sanft neu gestartet; X:\RaKScribe\Daten\anfrage -> anfrage.aus-umzug-n3-{1} (kein [dienst-alt] mehr). Rueckweg: Ordner zurueckbenennen, Spiegel aktivieren, DB-Dienst neu (db-dienst.stopp)." -f (Get-Date), $ZEIT)
'S1=' + $(if ($p.Count -gt 0) { 'ok' } else { 'rot' })
