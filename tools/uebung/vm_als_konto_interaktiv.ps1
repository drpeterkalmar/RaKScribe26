<#
KaiScribe-Übung (kaiscribe-uebung-korrekturen-1912-n1, 19.12.2026): wie ris-mods vm_als_konto.ps1, aber OHNE Kennwort –
Aufgabe als angemeldetes rakauto (LogonType Interactive). Ersatzweg, wenn der Aufrufer (Hetzner) den Vaultwarden-Eintrag
„DEXA-VM rakauto (Automaten-Konto)“ nicht hat. X: kommt über laufwerke.cmd im Skript. Ausgabe wie vm_als_konto.ps1
(ALSKONTO_RC=… + Ausgabe des Skripts).
  -Skript C:\RaK\einrichtung\uebung\lauf.ps1 [-Frist 180]
#>
param([Parameter(Mandatory = $true)][string]$Skript, [string]$Konto = 'rakauto', [int]$Frist = 180)
$ErrorActionPreference = 'Stop'
$U = 'C:\RaK\einrichtung\alskonto'
New-Item -ItemType Directory -Force $U | Out-Null
icacls $U /grant ("${Konto}:(OI)(CI)M") | Out-Null
$id = [guid]::NewGuid().ToString('N').Substring(0, 8)
$aus = Join-Path $U "aus_$id.txt"
$huelle = Join-Path $U "lauf_$id.ps1"
Set-Content -Path $huelle -Encoding UTF8 -Value @"
`$ErrorActionPreference = 'Continue'
try { & '$Skript' *>&1 | ForEach-Object { "`$_" } | Set-Content -Path '$aus' -Encoding UTF8 }
catch { 'FEHLER: ' + `$_.Exception.Message | Set-Content -Path '$aus' -Encoding UTF8 }
"@
$n = 'RaK-AlsKontoI-' + $id
$a = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -NonInteractive -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$huelle`""
$p = New-ScheduledTaskPrincipal -UserId $Konto -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $n -TaskPath '\RaK\' -Action $a -Principal $p -Force | Out-Null
try {
  Start-ScheduledTask -TaskPath '\RaK\' -TaskName $n
  $ende = (Get-Date).AddSeconds($Frist)
  do { Start-Sleep 2; $st = (Get-ScheduledTask -TaskPath '\RaK\' -TaskName $n).State } while ($st -eq 'Running' -and (Get-Date) -lt $ende)
  Start-Sleep 1
  'ALSKONTO_RC=' + (Get-ScheduledTaskInfo -TaskPath '\RaK\' -TaskName $n).LastTaskResult + ' KONTO=' + $Konto + ' WEG=interaktiv'
} finally {
  Unregister-ScheduledTask -TaskPath '\RaK\' -TaskName $n -Confirm:$false
  if (Test-Path $aus) { Get-Content $aus; Remove-Item $aus -Force }
  Remove-Item $huelle -Force -ErrorAction SilentlyContinue
}
