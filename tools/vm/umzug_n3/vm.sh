#!/bin/bash
# vm.sh <skript.ps1> [weitere dateien] : laeuft als rakauto in der Sitzung (schtasks /it) mit X:, Ausgabe -> <skript>_aus.txt
P=$1; shift; B=$(basename $P .ps1)
S="ssh -o BatchMode=yes -o ConnectTimeout=20 dexa-rakauto"
printf '@echo off\r\nset D=%%TEMP%%\\ksn3\r\ncall C:\\RaK\\laufwerke.cmd powershell.exe -NoProfile -ExecutionPolicy Bypass -File %%D%%\\%s.ps1 %s > %%D%%\\%s_aus.txt 2>&1\r\necho FERTIG> %%D%%\\fertig.txt\r\n' "$B" "$ARGS" "$B" > lauf_$B.cmd
$S "mkdir %TEMP%\\ksn3 2>nul & echo." >/dev/null
scp -q "$P" lauf_$B.cmd "$@" dexa-rakauto:AppData/Local/Temp/ksn3/ || exit 1
$S "del %TEMP%\\ksn3\\fertig.txt 2>nul & schtasks /create /f /tn ksn3 /tr %TEMP%\\ksn3\\lauf_$B.cmd /sc once /st 23:59 /it >nul & schtasks /run /tn ksn3" 2>&1 | tail -1
for i in $(seq 1 ${WARTE:-100}); do sleep 5; r=$($S "if exist %TEMP%\\ksn3\\fertig.txt echo JA" 2>&1); [ -n "$r" ] && break; done
scp -q dexa-rakauto:AppData/Local/Temp/ksn3/${B}_aus.txt . && iconv -f cp850 -t utf-8 ${B}_aus.txt 2>/dev/null > ${B}_aus.u8 || cp ${B}_aus.txt ${B}_aus.u8
echo "fertig nach $((i*5))s"; 
