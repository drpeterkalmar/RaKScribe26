param([string]$Name, [int]$Frist = 840)
$d = 'C:\RaK\tmp\ks_tausch'
New-Item -ItemType Directory -Force -Path $d | Out-Null
$n = 'RaK-KsTausch-' + $Name
$o = Join-Path $d ($Name + '.txt')
Remove-Item -LiteralPath $o -ErrorAction SilentlyContinue
$a = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument ('-NoProfile -ExecutionPolicy Bypass -Command "& ''C:\RaK\einrichtung\ks_tausch\huelle.ps1'' *> ''' + $o + '''"')
$p = New-ScheduledTaskPrincipal -UserId rakauto -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $n -TaskPath '\RaK\' -Action $a -Principal $p -Force | Out-Null
Start-ScheduledTask -TaskPath '\RaK\' -TaskName $n
$ende = (Get-Date).AddSeconds($Frist)
do { Start-Sleep 3; $st = (Get-ScheduledTask -TaskPath '\RaK\' -TaskName $n).State } while ($st -eq 'Running' -and (Get-Date) -lt $ende)
if ($st -eq 'Running') { 'LAEUFT_NOCH'; exit }
'TASK_RC=' + (Get-ScheduledTaskInfo -TaskPath '\RaK\' -TaskName $n).LastTaskResult
Unregister-ScheduledTask -TaskPath '\RaK\' -TaskName $n -Confirm:$false
Get-Content -LiteralPath $o -Encoding UTF8
