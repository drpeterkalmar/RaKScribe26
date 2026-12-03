$ErrorActionPreference='SilentlyContinue'
"== PROZESSE"
Get-CimInstance Win32_Process | ? { $_.CommandLine -match '(?i)rakscribe|kaiscribe|befund_format|RaK-Befund|bruecke' } | % { "{0}|{1}|{2}" -f $_.ProcessId,$_.Name,($_.CommandLine -replace '\s+',' ').Substring(0,[Math]::Min(220,($_.CommandLine -replace '\s+',' ').Length)) }
"== AUTOSTART cas"
$sh=New-Object -ComObject WScript.Shell
Get-ChildItem "$env:APPDATA\Microsoft\Windows\Start Menu\Programs\Startup","$env:ProgramData\Microsoft\Windows\Start Menu\Programs\StartUp" -Filter *.lnk | % { $l=$sh.CreateShortcut($_.FullName); "{0}|{1} {2}" -f $_.Name,$l.TargetPath,$l.Arguments }
Get-ItemProperty HKCU:\Software\Microsoft\Windows\CurrentVersion\Run,HKLM:\Software\Microsoft\Windows\CurrentVersion\Run | % { $_.PSObject.Properties | ? { $_.Value -match '(?i)rakscribe|kaiscribe|befund|RaK' } | % { "RUN {0}={1}" -f $_.Name,$_.Value } }
"== AUFGABEN"
Get-ScheduledTask | % { $a=($_.Actions | % { "$($_.Execute) $($_.Arguments)" }) -join ' ; '; if($a -match '(?i)rakscribe|RaKScribe'){ "{0}{1}|{2}|{3}" -f $_.TaskPath,$_.TaskName,$_.State,$a.Substring(0,[Math]::Min(200,$a.Length)) } }
"== VIEWPROGRAMM (HKCU)"
Get-ChildItem HKCU:\Software\Astral\CASMED\ViewProgramm -Recurse | % { $p=Get-ItemProperty $_.PSPath; foreach($n in 'Programm','Program','Pfad'){ if($p.$n){ "{0}|{1}={2}" -f $_.PSChildName,$n,$p.$n } } }
"== FORMATIERER-INI (nur Schluessel briefkasten/zentral/protokoll)"
foreach($f in @(Get-ChildItem "$env:LOCALAPPDATA\RaK-Befund","C:\KaiScribe","C:\RaKScribe-Py","C:\RaKScribe-Bruecke" -Recurse -Filter *.ini -Depth 4)){ $z=Select-String -LiteralPath $f.FullName -Pattern '^\s*(briefkasten|db_briefkasten|zentral|protokoll_spiegeln|rakscribe_exe)\s*=' ; if($z){ foreach($y in $z){ "{0}|{1}" -f $f.FullName,$y.Line.Trim() } } }
"== RAKSTART"
Get-ChildItem X:\RaK-Start\protokolle -Filter "*CASWS14*" | sort LastWriteTime -Desc | select -First 2 | % { "{0}|{1:MM-dd HH:mm}" -f $_.Name,$_.LastWriteTime }
"BUERO_INV=fertig"
