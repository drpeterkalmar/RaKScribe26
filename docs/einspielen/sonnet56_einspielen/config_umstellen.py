#!/usr/bin/env python3
"""X:\\KaiScribe\\Programm\\config.ini: NUR die Zeile ANTHROPIC_MODELL = claude-sonnet-5-5 auskommentieren (byte-genau, mit Sicherung)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tools", "buero"))
import vm_tausch as VT  # noqa: E402

aus = VT.lauf(r'''
$p = 'X:\KaiScribe\Programm\config.ini'
$l1 = [Text.Encoding]::GetEncoding(28591)
$alt = $l1.GetString([IO.File]::ReadAllBytes($p))
$muster = '(?m)^ANTHROPIC_MODELL[ \t]*=[ \t]*claude-sonnet-5-5(?=[ \t]*\r?$)'
$n = [regex]::Matches($alt, $muster).Count
"TREFFER=$n"
if ($n -ne 1) { "CFG=abbruch"; exit 1 }
$s = "$p.vor-sonnet56-" + (Get-Date -Format 'yyyyMMdd-HHmmss')
Copy-Item -LiteralPath $p -Destination $s
"SICHERUNG=" + (Split-Path $s -Leaf) + " gleich=" + ((Get-FileHash $p).Hash -eq (Get-FileHash $s).Hash)
[IO.File]::WriteAllBytes($p, $l1.GetBytes([regex]::Replace($alt, $muster, '# $0')))
$a = $l1.GetString([IO.File]::ReadAllBytes($s)) -split "`n"
$b = $l1.GetString([IO.File]::ReadAllBytes($p)) -split "`n"
$d = @(0..([Math]::Max($a.Count, $b.Count) - 1) | Where-Object { $a[$_] -cne $b[$_] })
"ZEILEN_ALT=$($a.Count) ZEILEN_NEU=$($b.Count) GEAENDERT=$($d.Count)"
$d | ForEach-Object { "alt: " + $a[$_].TrimEnd("`r") ; "neu: " + $b[$_].TrimEnd("`r") }
"BYTES_PLUS=" + ((Get-Item -LiteralPath $p).Length - (Get-Item -LiteralPath $s).Length)
"CFG=ok"
''', frist=600)
sys.exit(0 if "CFG=ok" in aus and "GEAENDERT=1\n" in aus.replace("\r", "") + "\n" else 1)
