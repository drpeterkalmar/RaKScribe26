import re,sys,collections
tag=sys.argv[1]
L=[l[3:].rstrip() for l in open('k1_aus.u8',encoding='utf-8') if l.startswith('L: ['+tag)]
ku={};st=collections.defaultdict(list)
for l in L:
    m=re.search(r'\[SM\] (R\d+\.\d+): (.*)',l)
    if not m: continue
    nr,r=m.groups(); t=l[12:20]
    k=re.search(r'SpeechMagic-Diktat \((\w+)\) erkannt',r)
    if k: ku.setdefault(nr,k.group(1))
    st[nr].append((t,r))
for K in ('kp','rg'):
    nrs=[n for n in ku if ku[n]==K]
    oeff=sum(1 for n in nrs for t,r in st[n] if 'erkannt' in r and 'SpeechMagic-Diktat' in r)
    fort=sum(1 for n in nrs for t,r in st[n] if 'Fortsetzung' in r and 'SpeechMagic-Diktat' in r)
    ein=[n for n in nrs if any('Kontrolle nach 3 s' in r and 'steht drin' in r for t,r in st[n])]
    nie=[n for n in nrs if any('noch nicht eingef' in r for t,r in st[n]) and n not in ein]
    schon=[n for n in nrs if n not in ein and any('schon einmal eingef' in r for t,r in st[n])]
    ohne=[n for n in nrs if n not in ein and n not in nie]
    print(f'== {tag} {K}: Nummern {len(nrs)}, Öffnungen {oeff} (davon Fortsetzung {fort}), eingefügt {len(ein)}, nie (Senf fertig, nicht eingefügt) {len(nie)}, sonst {len(ohne)}')
    pe=[];gr=[]
    for n in nrs:
        for i,(t,r) in enumerate(st[n]):
            m=re.search(r'Pause erkannt \(([\d.]+) s still, Peak . ([\d.]+)(?:, Schwelle ([\d.]+), Rauschboden ([\d.–-]+))?\), Feld ([\d.]+) s',r)
            if m:
                p=float(m.group(2)); pe.append((n,t,m.group(1),p,m.group(3),m.group(4),float(m.group(5))))
                nxt=[x for x in st[n][i+1:i+4]]
                if p>0.03 or float(m.group(5))<2.0: gr.append((n,t,r,nxt))
    print(' Pause erkannt:',len(pe),'Feld<2.0:',sum(1 for x in pe if x[6]<2.0),'Peak>0.03:',sum(1 for x in pe if x[3]>0.03))
    if pe:
        ps=sorted(x[3] for x in pe); print(' Peak≤ min/med/max',ps[0],ps[len(ps)//2],ps[-1]); print(' Schwellen',collections.Counter(x[4] for x in pe)); bs=sorted(float(x[5]) for x in pe if x[5] and x[5] not in '–-'); print(' Boden',bs[:1],bs[len(bs)//2:len(bs)//2+1] if bs else '',bs[-1:], 'ohne Boden',sum(1 for x in pe if not x[5] or x[5] in '–-'))
    for g in gr: print(' GRENZ',g[0],g[1],g[2][:120],'| danach:',[ (t,r[:70]) for t,r in g[3]])
    # nach Einfügen: Kontrolle-Folgen
    for n in nrs:
        for t,r in st[n]:
            if re.search(r'NICHT eingef|nicht mehr im Text|Senf weg|weitergeschrieben',r): print(' FOLGE',n,t,r[:150])
    for n in nie+ohne:
        sp=[(t,r) for t,r in st[n] if 'es wird gesprochen' in r]
        pz=[(t,r) for t,r in st[n] if 'Pause' in r]
        print(' NICHT',n,'Öffn',sum(1 for t,r in st[n] if 'SpeechMagic-Diktat' in r),'| letzte Sprechen:',(sp[-1][0]+' '+re.sub(r'.*es wird gesprochen ','',sp[-1][1])) if sp else '-','|',[x[1][:60] for x in pz][:2],'|',[r[:60] for t,r in st[n] if 'geschlossen' in r][-1:])
