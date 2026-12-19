$n = 'RaK-Gpn10e-kp2'
$a = New-ScheduledTaskAction -Execute 'cmd.exe' -Argument '/c C:\RaK\laufwerke.cmd powershell.exe -NoProfile -ExecutionPolicy Bypass -File C:\RaK\tmp\ks65n10e\gpn10e_kp2.ps1 > C:\RaK\tmp\ks65n10e\aus_kp2.txt 2>&1'
$p = New-ScheduledTaskPrincipal -UserId rakauto -LogonType Interactive -RunLevel Limited
Unregister-ScheduledTask -TaskPath '\RaK\' -TaskName $n -Confirm:$false -ErrorAction SilentlyContinue
Register-ScheduledTask -TaskName $n -TaskPath '\RaK\' -Action $a -Principal $p -Force | Out-Null
Start-ScheduledTask -TaskPath '\RaK\' -TaskName $n
'gestartet'
