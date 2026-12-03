param([string]$Seit="")
$r='X:\RaKScribe'
$a=@(Get-ChildItem $r -Recurse -Force -EA SilentlyContinue) + @(Get-Item $r -Force)
"JETZT={0:yyyy-MM-dd HH:mm:ss} eintraege={1}" -f (Get-Date),$a.Count
$n=$a | sort LastWriteTime -Desc | select -First 3
$n | % { "NEUSTE {0:yyyy-MM-dd HH:mm:ss}|{1}" -f $_.LastWriteTime,$_.FullName }
if ($Seit) { $t=[datetime]::ParseExact($Seit,'yyyy-MM-ddTHH:mm:ss',$null); $neu=@($a | ? { $_.LastWriteTime -gt $t -or $_.CreationTime -gt $t }); "SEIT $Seit neu/geaendert=" + $neu.Count; $neu | select -First 10 | % { "  {0:HH:mm:ss}|{1}" -f $_.LastWriteTime,$_.FullName } }
