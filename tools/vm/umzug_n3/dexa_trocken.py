import os, sys
sys.path.insert(0, r"C:\RaK\dexa-automat")
import dexa_automat as A
print("DEXA_TROCKEN", A.VERSION, A.ZENTRAL, [os.path.isdir(z) for z in A.ZENTRAL], "trotzdem(00000000000)=", A.trotzdem_da(A.ZENTRAL, "00000000000"))
