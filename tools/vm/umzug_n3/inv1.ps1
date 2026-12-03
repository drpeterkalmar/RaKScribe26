$ErrorActionPreference='Continue'
$r='X:\RaKScribe'
"== TOP"
Get-ChildItem $r -Force | % { "{0}|{1}|{2:yyyy-MM-dd HH:mm}|{3}" -f $(if($_.PSIsContainer){'D'}else{'F'}),$_.Name,$_.LastWriteTime,$(if($_.PSIsContainer){''}else{$_.Length}) }
"== DIRS (Anzahl, Neuste)"
Get-ChildItem $r -Directory -Force | % { $f=Get-ChildItem $_.FullName -Recurse -File -Force -EA SilentlyContinue; $n=$f|sort LastWriteTime -Desc|select -First 1; "{0}|{1}|{2:N0}|{3:yyyy-MM-dd HH:mm}|{4}" -f $_.Name,$f.Count,(($f|measure Length -Sum).Sum),$n.LastWriteTime,$n.FullName.Replace($r,'') }
"== NEUSTE 40 seit 25.11."
Get-ChildItem $r -Recurse -Force -EA SilentlyContinue | ? { $_.LastWriteTime -gt (Get-Date '2026-11-25') } | sort LastWriteTime -Desc | select -First 40 | % { "{0:MM-dd HH:mm:ss}|{1}|{2}" -f $_.LastWriteTime,$_.FullName.Replace($r,''),$(if($_.PSIsContainer){'D'}else{$_.Length}) }
"== Zaehl je Unterordner seit 02.12."
Get-ChildItem $r -Recurse -File -Force -EA SilentlyContinue | ? { $_.LastWriteTime -gt (Get-Date '2026-12-02') } | group { $_.DirectoryName.Replace($r,'') } | % { "{0}|{1}" -f $_.Name,$_.Count }
"== KaiScribe TOP"
Get-ChildItem X:\KaiScribe -Force | % { "{0}|{1:yyyy-MM-dd HH:mm}" -f $_.Name,$_.LastWriteTime }
"== waechter"
Get-ChildItem X:\KaiScribe\Daten\waechter -Force -EA SilentlyContinue | sort LastWriteTime -Desc | select -First 30 | % { "{0}|{1:MM-dd HH:mm}|{2}" -f $_.Name,$_.LastWriteTime,$_.Length }
"== Aufgaben VM mit RaKScribe"
schtasks /query /fo csv /v 2>$null | ConvertFrom-Csv | ? { ($_.'Auszuführende Aufgabe' + $_.'Task To Run' + $_.Aufgabenname + $_.TaskName) -match 'RaKScribe|Spiegel|DB-Dienst' } | % { "{0}|{1}|{2}|{3}" -f $_.Aufgabenname,$_.Status,$_.'Auszuführende Aufgabe',$_.'Letzte Laufzeit' } | select -Unique
"== spiegel.log tail"
Get-Content C:\RaK\umzug_n2\spiegel.log -Tail 15 -EA SilentlyContinue
