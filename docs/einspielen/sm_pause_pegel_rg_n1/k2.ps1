# NUR LESEN: alle RL-Zeilen zu einigen rg-Nummern 16.12. (gekuerzt, ohne Text). ASCII only.
$RL = 'X:\KaiScribe\Programm\rakscribe.log'
$z = Get-Content $RL -Encoding UTF8
foreach ($n in @('20261216004','20261216016','20261216043','20261216015','20261216047','20261216094')) {
  "== $n"
  $z | Where-Object { $_ -match $n } | ForEach-Object { $s = $_ -replace '20261216(\d{3})','R1216.$1'; $s = $s -replace '\d{9,}','<N>'; if ($s.Length -gt 150) { $s = $s.Substring(0,150) }; $s } | Select-Object -First 25 }
"== SENF rg Tageszaehlung 16.12."
$z | Where-Object { $_ -like '[2026-12-16*' -and $_ -match '\[SENF\]|\[SMSENF\]|\[NURBEFUND\]' } | ForEach-Object { ($_ -replace '^\[[^\]]+\]\s*','') -replace '\d{9,}','<N>' -replace '\d+','#' } | ForEach-Object { if ($_.Length -gt 70) { $_.Substring(0,70) } else { $_ } } | Group-Object | Sort-Object Count -Descending | Select-Object -First 30 | % { "{0} x {1}" -f $_.Count, $_.Name }
'K2=ok'
