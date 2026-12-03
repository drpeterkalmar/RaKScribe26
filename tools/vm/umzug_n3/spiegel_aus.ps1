param([ValidateSet('aus','an','lage')][string]$Schritt='lage')
$T='KaiScribe Uebergang-Spiegel'
if ($Schritt -eq 'aus') { Disable-ScheduledTask -TaskPath '\RaK\' -TaskName $T | Out-Null }
if ($Schritt -eq 'an') { Enable-ScheduledTask -TaskPath '\RaK\' -TaskName $T | Out-Null }
$s=(Get-ScheduledTask -TaskPath '\RaK\' -TaskName $T).State
if ($Schritt -ne 'lage') { Add-Content C:\RaK\einrichtung\aenderungen.log ("{0:yyyy-MM-dd HH:mm:ss} kaiscribe-umzug-n3-rakscribe-weg: Aufgabe \RaK\{1} -> {2} (rakadmin; Rueckweg spiegel_aus.ps1 -Schritt an)" -f (Get-Date), $T, $s) }
"SPIEGEL=$s"
