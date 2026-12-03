# kaiscribe-umzug-n3 Schritt 2 (als rakauto in der Sitzung, X:): X:\RaKScribe -> X:\_Archiv\20261203\RaKScribe (nichts loeschen)
param([string]$Seit = '')
$ErrorActionPreference = 'Stop'
$Q = 'X:\RaKScribe'; $AD = 'X:\_Archiv\20261203'; $Z = Join-Path $AD 'RaKScribe'
$LISTE = Join-Path $AD 'RaKScribe-sha256.txt'
$AEND = 'C:\RaK\einrichtung\aenderungen.log'
function Z([string]$t) { (Get-Date -Format 'HH:mm:ss') + ' ' + $t }
function Liste([string]$wurzel) {
  Get-ChildItem $wurzel -Recurse -File -Force | Sort-Object FullName | ForEach-Object {
    '{0}  {1}  {2}' -f (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash, $_.Length, $_.FullName.Substring($wurzel.Length + 1) }
}
if (-not (Test-Path $Q)) { 'S2=rot X:\RaKScribe fehlt'; exit 1 }
if (Test-Path $Z) { 'S2=rot Ziel gibt es schon'; exit 1 }
# Gegenprobe
$t = [datetime]::ParseExact($Seit, 'yyyy-MM-ddTHH:mm:ss', $null)
$alle = @(Get-ChildItem $Q -Recurse -Force) + @(Get-Item $Q -Force)
$neu = @($alle | Where-Object { $_.LastWriteTime -gt $t -or $_.CreationTime -gt $t })
Z ("GEGENPROBE seit {0} ({1:N0} min): {2} neu/geaendert von {3}" -f $Seit, ((Get-Date) - $t).TotalMinutes, $neu.Count, $alle.Count)
if ($neu.Count -gt 0) { $neu | Select-Object -First 10 | ForEach-Object { '  ' + $_.FullName }; 'S2=rot Gegenprobe - nicht verschoben'; exit 2 }
if (((Get-Date) - $t).TotalMinutes -lt 30) { 'S2=rot Gegenprobe kuerzer als 30 min'; exit 2 }
New-Item -ItemType Directory -Force -Path $AD | Out-Null
$v = @(Liste $Q)
[IO.File]::WriteAllLines($LISTE, $v, (New-Object Text.UTF8Encoding $false))
$bytes = ($v | ForEach-Object { [int64]($_ -split '  ')[1] } | Measure-Object -Sum).Sum
Z ("PRUEFSUMMEN vorher: {0} Dateien, {1:N0} Byte -> {2}" -f $v.Count, $bytes, $LISTE)
try { Move-Item -LiteralPath $Q -Destination $Z } catch { Z ('VERSCHIEBEN fehlgeschlagen: ' + $_.Exception.Message); 'S2=rot nicht verschoben (Ordner bleibt)'; exit 3 }
Z ('VERSCHOBEN ' + $Q + ' -> ' + $Z + '; X:\RaKScribe da: ' + (Test-Path $Q))
$n = @(Liste $Z)
$gleich = ($n.Count -eq $v.Count) -and (@(Compare-Object $v $n -SyncWindow 0).Count -eq 0)
Z ("PRUEFSUMMEN nachher: {0} Dateien, gleich={1}" -f $n.Count, $gleich)
$rw = @"
Rueckweg kaiscribe-umzug-n3-rakscribe-weg (03.12.2026): X:\RaKScribe wurde hierher verschoben (nichts geloescht).
Pruefsummen: RaKScribe-sha256.txt (SHA256, Bytes, relativer Pfad; vor dem Verschieben, nachher gleich=$gleich).
Zurueck (als rakauto auf der Automaten-VM, X: verbunden):
  powershell -NoProfile -ExecutionPolicy Bypass -File X:\_Archiv\20261203\rueckweg_rakscribe.ps1
  = Ordner zurueck nach X:\RaKScribe, Daten\anfrage.aus-umzug-n3-* -> Daten\anfrage, DB-Dienst sanft neu (bedient dann wieder den alten Briefkasten).
Danach als rakadmin: C:\RaK\einrichtung\u3\spiegel_aus.ps1 -Schritt an  (Aufgabe "\RaK\KaiScribe Uebergang-Spiegel" wieder an).
DEXA-Automat 1.8.19 liest X:\KaiScribe\Bruecke zuerst und X:\RaKScribe\Bruecke als Rueckfall - kein Rueckweg noetig
(sonst C:\RaK\einrichtung\u3\u3_vm.ps1 -Schritt zurueck als rakadmin = 1.8.18).
"@
Copy-Item (Join-Path $env:TEMP 'ksn3\rueckweg_rakscribe.ps1') (Join-Path $AD 'rueckweg_rakscribe.ps1') -Force
[IO.File]::WriteAllText((Join-Path $AD 'RUECKWEG.txt'), $rw, (New-Object Text.UTF8Encoding $true))
Add-Content $AEND ("{0:yyyy-MM-dd HH:mm:ss} kaiscribe-umzug-n3-rakscribe-weg: X:\RaKScribe -> {1} ({2} Dateien, {3:N0} Byte, Pruefsummen gleich={4}, Liste {5}). Rueckweg X:\_Archiv\20261203\RUECKWEG.txt" -f (Get-Date), $Z, $v.Count, $bytes, $gleich, $LISTE)
'S2=' + $(if ($gleich -and -not (Test-Path $Q)) { 'ok' } else { 'gelb' })
