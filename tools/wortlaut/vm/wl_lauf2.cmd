@echo off
call C:\RaK\laufwerke.cmd cmd /c start "" /low /wait C:\Windows\py.exe -3.12 -X utf8 C:\RaK\einrichtung\wortlaut\wl_extrakt2.py --von 20260901 --bis 20261212 --pause 0.5 --stand stand2.json --aus C:\RaK\einrichtung\wortlaut\aus > C:\RaK\einrichtung\wortlaut\lauf2.log 2>&1
echo FERTIG> C:\RaK\einrichtung\wortlaut\lauf2_fertig.txt
