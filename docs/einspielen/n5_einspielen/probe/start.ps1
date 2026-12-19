$n = 'RaK-Gpn5'
$a = New-ScheduledTaskAction -Execute 'cmd.exe' -Argument '/c C:\RaK\laufwerke.cmd powershell.exe -NoProfile -ExecutionPolicy Bypass -File C:\RaK\tmp\ks62n5\gpn5.ps1 > C:\RaK\tmp\ks62n5\aus.txt 2>&1'
$p = New-ScheduledTaskPrincipal -UserId rakauto -LogonType Interactive -RunLevel Limited
Unregister-ScheduledTask -TaskPath '\RaK\' -TaskName $n -Confirm:$false -ErrorAction SilentlyContinue
Register-ScheduledTask -TaskName $n -TaskPath '\RaK\' -Action $a -Principal $p -Force | Out-Null
Start-ScheduledTask -TaskPath '\RaK\' -TaskName $n
'gestartet'
