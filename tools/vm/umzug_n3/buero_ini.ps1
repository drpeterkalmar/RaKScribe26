$ErrorActionPreference='Stop'
$f="$env:LOCALAPPDATA\RaK-Befund\RaKScribe-Format.ini"
$z=Get-Date -Format 'yyyyMMdd-HHmmss'
$t=[IO.File]::ReadAllText($f)
if ($t -match '(?m)^\s*(zentral|db_briefkasten)\s*=') { 'SCHON: ' + (($t -split "`r?`n" | ? { $_ -match '^\s*(zentral|db_briefkasten)\s*=' }) -join '; '); 'BUERO_INI=schon'; return }
Copy-Item $f "$f.vor-umzug-n3-$z"
$neu = $t.TrimEnd("`r","`n") + "`r`n# kaiscribe-umzug-n3 ($z): Formatierer 2.5.10 (Testlaeufe Buero-PC) liest/spiegelt X:\KaiScribe statt X:\RaKScribe (archiviert)`r`nzentral = X:\KaiScribe\Bruecke`r`ndb_briefkasten = X:\KaiScribe\Daten`r`n"
[IO.File]::WriteAllText($f, $neu, (New-Object Text.UTF8Encoding $false))
'SICHERUNG ' + "$f.vor-umzug-n3-$z"
Get-Content $f | ? { $_ -match '^\s*[a-z_]+\s*=' }
'BUERO_INI=ok'
