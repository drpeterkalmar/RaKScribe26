@echo off
call C:\RaK\laufwerke.cmd cmd /c start "" /low /wait C:\Windows\py.exe -3.12 -X utf8 C:\RaK\einrichtung\wortlaut\wl_extrakt.py --von 20251212 --bis 20261212 --pause 0.5 --aus C:\RaK\einrichtung\wortlaut\aus > C:\RaK\einrichtung\wortlaut\lauf.log 2>&1
echo FERTIG> C:\RaK\einrichtung\wortlaut\lauf_fertig.txt
