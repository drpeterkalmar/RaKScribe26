$ErrorActionPreference='SilentlyContinue'
$rx='(?i)(X:|casmed\$)\\+RaKScribe(\\|"|''|$)'
"== VM-Dateien mit X:\RaKScribe (ohne Sicherungen)"
$wurzeln='C:\RaK','C:\KaiScribe\Py','C:\Users\rakauto\AppData\Local','C:\Users\rakauto\AppData\Roaming\Microsoft\Windows\Start Menu','C:\Users\rakauto\Desktop','C:\RaKScribe-Py'
foreach($w in $wurzeln){
 Get-ChildItem $w -Recurse -File -Include *.py,*.ps1,*.cmd,*.bat,*.vbs,*.ini,*.json,*.txt,*.conf,*.cfg -EA SilentlyContinue |
  ? { $_.FullName -notmatch '(?i)\\(_alt|sicherung|\.git|site-packages|__pycache__|Lib|node_modules|venv|logs?)\\|\.vor[-_]|\.alt$|\.bak|\.log$|spiegel\.log|kontrolle|ergebnis|probe' -and $_.Length -lt 3MB } |
  % { $f=$_; $t=Select-String -LiteralPath $f.FullName -Pattern $rx -EA SilentlyContinue | select -First 3; if($t){ foreach($z in $t){ "{0}:{1}:{2}|{3:yyyy-MM-dd}" -f $f.FullName,$z.LineNumber,($z.Line.Trim() -replace '\s+',' ').Substring(0,[Math]::Min(160,($z.Line.Trim() -replace '\s+',' ').Length)),$f.LastWriteTime } } }
}
"== Aufgaben-XML mit RaKScribe"
Get-ScheduledTask | % { $x = Export-ScheduledTask -TaskName $_.TaskName -TaskPath $_.TaskPath; if($x -match $rx -or $x -match 'RaKScribe'){ $c=($x | Select-String -Pattern '<Command>.*</Command>|<Arguments>.*</Arguments>|<WorkingDirectory>.*</WorkingDirectory>' -AllMatches).Matches.Value -join ' '; "{0}{1}|{2}|{3}" -f $_.TaskPath,$_.TaskName,$_.State,$c } }
"== Verknuepfungen rakauto"
$sh=New-Object -ComObject WScript.Shell
Get-ChildItem 'C:\Users\rakauto\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup','C:\Users\rakauto\Desktop','C:\ProgramData\Microsoft\Windows\Start Menu\Programs\StartUp' -Filter *.lnk | % { $l=$sh.CreateShortcut($_.FullName); "{0}|{1} {2}" -f $_.Name,$l.TargetPath,$l.Arguments }
"== X:\RaKScribe Unterordner: neuste Datei je Ordner"
Get-ChildItem X:\RaKScribe -Recurse -Directory | % { $n=Get-ChildItem $_.FullName -File | sort LastWriteTime -Desc | select -First 1; $c=@(Get-ChildItem $_.FullName -File).Count; "{0}|{1}|{2:yyyy-MM-dd HH:mm}|{3}" -f $_.FullName.Replace('X:\RaKScribe',''),$c,$n.LastWriteTime,$n.Name }
"== Bruecke-Schalter neu vs alt"
Get-ChildItem X:\KaiScribe\Bruecke -File | ? { $_.Name -match '\.(txt|json|tsv)$' } | % { $a="X:\RaKScribe\Bruecke\"+$_.Name; "{0}|{1:MM-dd HH:mm}|alt={2}" -f $_.Name,$_.LastWriteTime,(Test-Path $a) }
"== nur alt (Bruecke, ohne weg-spiegel)"
Get-ChildItem X:\RaKScribe\Bruecke -File | ? { $_.Name -notmatch 'weg-spiegel' -and -not (Test-Path ("X:\KaiScribe\Bruecke\"+$_.Name)) } | % { "{0}|{1:yyyy-MM-dd}" -f $_.Name,$_.LastWriteTime }
"== format-Logs neu (Version je PC)"
Get-ChildItem X:\KaiScribe\Daten\protokolle -Filter 'format_*.log' | % { $l=Select-String -LiteralPath $_.FullName -Pattern 'gestartet v' | select -Last 1; "{0}|{1:MM-dd HH:mm}|{2}" -f $_.Name,$_.LastWriteTime,($l.Line.Substring(0,[Math]::Min(120,$l.Line.Length))) }
Get-ChildItem X:\KaiScribe\Daten\protokolle -Filter 'bruecke_*.log' | % { $l=Select-String -LiteralPath $_.FullName -Pattern '\[start\] v' | select -Last 1; "{0}|{1:MM-dd HH:mm}|{2}" -f $_.Name,$_.LastWriteTime,($l.Line.Substring(0,[Math]::Min(120,$l.Line.Length))) }
"== db-dienst.log dienst-alt"
$L='C:\Users\rakauto\AppData\Local\RaK-Befund\db-dienst.log'
Get-Content $L -Tail 20000 -Encoding UTF8 | ? { $_ -match '\[dienst-alt\]' } | select -Last 5
"anzahl dienst-alt Antworten seit 25.11.: " + @(Get-Content $L -Tail 200000 -Encoding UTF8 | ? { $_ -match '^2026-1(1-2[5-9]|1-30|2-)' -and $_ -match '\[dienst-alt\] \d{11} f' }).Count
Get-Content $L -Tail 20000 -Encoding UTF8 | ? { $_ -match '\[dienst\] (gestartet|Übergang)|\[roboter\] v' } | select -Last 4
"== Prozesse"
Get-CimInstance Win32_Process | ? { $_.CommandLine -match 'python|pythonw' } | % { "{0}|{1}" -f $_.ProcessId,($_.CommandLine.Substring(0,[Math]::Min(200,$_.CommandLine.Length))) }
