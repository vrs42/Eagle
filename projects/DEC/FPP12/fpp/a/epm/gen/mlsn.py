import xml.etree.ElementTree as ET
lib=ET.parse('/home/claude/lbrnew/dec-m.lbr').getroot()
ds=[d for d in lib.iter('deviceset') if d.get('name')=='M178'][0]
p2g={}
for c in ds.iter('connect'): p2g[c.get('pad')]=c.get('gate')
def q(s): return s if s in('GND','NC') or s.startswith('$') else f'"{s}"'
cols=[('NV1',['NM2','NH2','NA1','MP2','ML1','MA1']),('MB1',['NN2','NH1','NB1','MR2','MJ2','MC1']),
      ('NU2',['NV2','NN1','NF2','MV1','MR1','MK1']),('MH2',['NT2','NM1','NE2','MU1','MP1','MJ1']),
      ('MF1',['NP1','NJ1','NC1','MS2','MK2','ME1']),('NP2',['NU1','NL2','NF1','MV2','MN2','MF2']),
      ('NR1',['NR2','NK2','NE1','MU2','MM2','ME2']),('MD1',['NS2','NJ2','ND1','MT2','ML2','MH1'])]
outs=['NS1','NK1','ND2','MS1','MM1','MD2']
def pad(p): return {'M':'A','N':'B'}[p[0]]+p[1:]
def module(slot,colnets,outnets):
    """colnets: list of 8 (select, [6 data top->bottom]) or None (select grounded, data open)"""
    a={}
    for (sp,dps),cn in zip(cols,colnets):
        if cn is None:
            a[pad(sp)]='GND'
            for d in dps: a[pad(d)]='NC'
        else:
            a[pad(sp)]=cn[0]
            for d,n in zip(dps,cn[1]): a[pad(d)]=n
    for o,n in zip(outs,outnets): a[pad(o)]=n
    by={}
    for p,n in a.items(): by.setdefault(p2g[p],[]).append(f'{p}={q(n)}')
    L=[f'PART {slot} M178']
    pos={'G$1':(1150,650),'G$2':(2200,650),'G$3':(3250,650),'G$4':(1150,1830),'G$5':(2200,1830),'G$6':(3250,1830)}
    for g in sorted(by): L.append(f'GATE {slot} {g} @{pos[g][0]},{pos[g][1]} '+' '.join(by[g]))
    return L
def bits(fmt,hi,n=6): return [fmt%(hi-i) for i in range(n)]
def sheet(name,title,src,slot,colnets,outnets,notes):
    L=[f'# {src}','',f'SHEET {name} - "{title}"','SCALE 1.0','']+module(slot,colnets,outnets)
    L+=[f'NOTE "{n}"' for n in notes]
    open(f'/home/claude/fpp/a/epm/src/{name}.txt','w').write('\n'.join(L)+'\n')
N=None
for reg,page,word,slots,top,eac in (('MLS1',69,1,['21','22','23','24'],35,'EAC1'),('MLS2',70,2,['25','26','27','28'],47,None),('MLS3',71,3,['29','30','31','32'],59,'EAC2')):
    lo=top-11
    for k,(half,hi) in enumerate((('A',top),('A',top-6),('B',top),('B',top-6))):
        slot='M'+slots[k]; mod='MN'+slots[k]
        e=eac or ('EAC2' if k in (0,2) else 'EAC1')
        sel=lambda w: f'MXEN {w} TO {half}{reg} H'
        sh=bits('ALS%d OUT %%02d H'%word,hi+1) if half=='A' else bits('ALS%d OUT %%02d H'%word,hi-1)
        # cross-word fixes: the 0 SHFT inputs at the word ends
        fix=[]
        for i,n in enumerate(sh):
            b=int(n.split()[2])
            want={True:'ALS1',False:None}
            if b>top or b<lo:
                if b==60: sh[i]='GND'; fix.append('top bit of A 0 SHFT input grounded on the print')
                elif b==23: sh[i]='ALSW OUT 23 H'
                else:
                    real=f'ALS{(b-24)//12+1} OUT {b:02d} H'
                    if real!=n: fix.append(f'{n} printed for bit {b}; written {real}')
                    sh[i]=real
        cn=[N,N,N,
            ((f'MXEN MQ TO BLS{word} H',bits('MQ %02d H',hi)) if half=='B' else N),
            (sel('0 SHFT'),sh),(sel('0'),bits('ALS%d OUT %%02d H'%word,hi)),
            (sel('FAC'),bits(e+' FAC %02d (1)H',hi)),(sel('MB'),bits('CI1 BMB %02d (1)H',11 if hi==top else 5))]
        notes=['M178 in M/N'+slots[k]+' (print pins M.. = library A.., N.. = library B..). Columns '+('1-3' if half=='B' else '1-4')+' have the select grounded and the data inputs open.']
        if half=='B' and hi==top: notes.append('The MQ column fifth input is printed MA1 (as on all three first B-word modules, MN23, MN27, MN31); taken as MP1, the pin the same column uses on MN24, MN28, MN32. Check.')
        notes+=fix
        if half=='B': notes.append('MQ select printed MXEN MQ TO BMLS%d H; written MXEN MQ TO BLS%d H (MXEN driver).'%(word,word))
        name=f'FPP12-A-{reg}-{"ABCD"[k]}'
        sheet(name,f'MULTIPLEXER LEAST SIG WORD {word} - {half} {hi}-{hi-5} ({mod})',
              f'Source: FPP12A_schem_Sep73, PDF page {page} (D-BS-FPP12-A-{reg}). One M178 per Eagle sheet (the printed sheet has four).',
              slot,cn,bits(f'{reg} {half} %02d L',hi),notes)
