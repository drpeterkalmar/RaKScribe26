#!/usr/bin/env python3
"""Vorher/Nachher der Übung: stand.py <name> [--sichern] → ../vm_ergebnis/stand_<name>.txt (nur Zähler, Prüfsummen, Zeiten)."""
import os, sys
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, "..", "..", "..", "..", "tools", "buero"))
import vm_tausch as VT  # noqa: E402
name = sys.argv[1]
ps = r'''
$B = 'C:\RaK\kaiscribe_uebung'
$F = @(Get-ChildItem $B -Recurse -File -ErrorAction SilentlyContinue | Where-Object { $_.FullName -notmatch '\\(prog|web|versionen|vorher|neu|__pycache__)\\' })
$D = @($F | Where-Object { $_.Name -match '^abgaben\.json$|\.korrektur\.json$|^wortlaut.*\.json$|^versionen_wahl\.json$' -or $_.FullName -match '\\(wortlaut|korrekturen|abgaben)\\' })
"ANZAHL abgaben_json=$(@($D | ? Name -eq 'abgaben.json').Count) korrektur=$(@($D | ? Name -like '*.korrektur.json').Count) wortlaut=$(@($D | ? { $_.FullName -match 'wortlaut' }).Count) alle=$($D.Count)"
foreach ($f in ($D | Sort-Object FullName)) { 'H {0} {1}' -f (Get-FileHash $f.FullName -Algorithm SHA256).Hash.Substring(0,12), $f.FullName.Substring($B.Length+1) }
if ('@SICHERN@' -eq '1') { $z = "C:\RaK\einrichtung\uebung\sicherung_" + (Get-Date -Format 'yyyyMMdd_HHmm'); foreach ($f in $D) { $p = Join-Path $z $f.FullName.Substring($B.Length+1); New-Item -ItemType Directory -Force (Split-Path $p) | Out-Null; Copy-Item -LiteralPath $f.FullName $p }; "SICHERUNG $z" }
"--- letzte Aenderungen"
$F | Sort-Object LastWriteTime -Descending | Select-Object -First 8 | % { '{0:MM-dd HH:mm} {1}' -f $_.LastWriteTime, $_.FullName.Substring($B.Length+1) }
'--- Wahl / Versionen'
foreach ($n in 'versionen_wahl.json','versionen\versionen.json','daten\versionen_wahl.json') { $p = Join-Path $B $n; if (Test-Path $p) { "$n " + ((Get-Content $p -Raw) -replace '\s+',' ') } }
'''.replace("@SICHERN@", "1" if "--sichern" in sys.argv else "0")
aus = VT.lauf(ps, frist=600)
z = [x for x in aus.splitlines() if not x.startswith("hochladen")]
open(os.path.join(HIER, "..", "vm_ergebnis", "stand_%s.txt" % name), "w").write("\n".join(z) + "\n")
print("\n".join(x[:600] for x in z if not x.startswith("H ")))
