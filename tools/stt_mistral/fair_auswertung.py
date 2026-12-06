#!/usr/bin/env python3
"""stt-mistral-vergleich-n2: Auswertung der voxtral_*.json + chirp_3-Altwerte ohne reine Schreibweise-Unterschiede.

WERfair = Wortfehler ohne Zusammenschreibung (Ellbogen Flexion = Ellbogenflexion) und ph/f; Hörfehler = kurze, ähnlich
geschriebene Ersetzungen (Fehlhörer), je Satz Dateien (6 Oggs bzw. 9 Synthetik). Vorsicht: Die Oggs-Referenzen
stammen teils aus chirp-Texten (N1) → chirp_3 eher zu gut. Aufruf: python3 tools/stt_mistral/fair_auswertung.py
"""
import json, glob, difflib, collections, importlib.util, sys  # noqa: E401
spec=importlib.util.spec_from_file_location('vx','tools/stt_mistral/voxtral_ab.py');vx=importlib.util.module_from_spec(spec);spec.loader.exec_module(vx)
Z=[]
for f in sorted(glob.glob("docs/benchmarks/stt_mistral/voxtral_2026*.json")): Z+=json.load(open(f))["zeilen"]
basis=json.load(open(vx.BASIS)); pub={r["file"] for r in basis["laeufe"]}
for r in basis["laeufe"]: Z.append({"variante":"chirp_3 +85","datei":r["file"],"txt":r["txt"]})
REF=dict(vx.REF); REF.update(vx.SYN)
def fair(ref,hyp):
    """Fehler ohne reine Schreibweise (Zusammenschreibung, sonographie/sonografie). Gibt (fehler, wörter, hörfehler)."""
    r,h=vx.norm(ref),vx.norm(hyp); err=0; hf=0
    for op,i1,i2,j1,j2 in difflib.SequenceMatcher(None,r,h,autojunk=False).get_opcodes():
        if op=="equal": continue
        a,b="".join(r[i1:i2]).replace("ph","f"),"".join(h[j1:j2]).replace("ph","f")
        if a==b: continue
        err+=max(i2-i1,j2-j1)
        if op=="replace" and difflib.SequenceMatcher(None,a,b).ratio()>=0.45: hf+=i2-i1
    return err,len(r),hf
agg=collections.defaultdict(lambda:[0,0,0,0])
for z in Z:
    grp="oggs" if z["datei"] in pub else "syn"
    e,n,hf=fair(REF[z["datei"]],z["txt"]); a=agg[(grp,z["variante"])]; a[0]+=e;a[1]+=n;a[2]+=hf;a[3]+=1
for k in sorted(agg): e,n,hf,c=agg[k]; print(f"{k[0]:5} {k[1]:30} WERfair {100*e/n:5.1f}%  Hörfehler je Lauf-Satz {hf/c*({'oggs':6,'syn':9}[k[0]]):5.1f}  (n={c})")
