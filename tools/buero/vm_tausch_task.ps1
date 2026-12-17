param([string]$Skript, [int]$Frist = 540)
$n = 'RaK-Tausch-' + (Get-Date -Format 'HHmmss')
New-Item -ItemType Directory -Force -Path 'C:\RaK\tmp\tausch' | Out-Null
$out = 'C:\RaK\tmp\tausch\' + $n + '.txt'
$a = New-ScheduledTaskAction -Execute 'cmd.exe' -Argument ('/c powershell.exe -NoProfile -ExecutionPolicy Bypass -File "' + $Skript + '" > ' + $out + ' 2>&1')
$p = New-ScheduledTaskPrincipal -UserId rakauto -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $n -TaskPath '\RaK\' -Action $a -Principal $p -Force | Out-Null
Start-ScheduledTask -TaskPath '\RaK\' -TaskName $n
$ende = (Get-Date).AddSeconds($Frist)
do { Start-Sleep 3; $st = (Get-ScheduledTask -TaskPath '\RaK\' -TaskName $n).State } while ($st -eq 'Running' -and (Get-Date) -lt $ende)
if ($st -eq 'Running') { 'LAEUFT_NOCH ' + $out; exit }
Get-Content -LiteralPath $out -ErrorAction SilentlyContinue
'TASK_RC=' + (Get-ScheduledTaskInfo -TaskPath '\RaK\' -TaskName $n).LastTaskResult
Unregister-ScheduledTask -TaskPath '\RaK\' -TaskName $n -Confirm:$false
