import glob, os
for p in sorted(glob.glob(r"X:\KaiScribe\Programm\KaiScribe.exe.vor3.35.*"), key=os.path.getmtime)[-8:]: print("ALT", os.path.basename(p))
