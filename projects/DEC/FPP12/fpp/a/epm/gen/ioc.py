R1=['B1','D1','E1','H1','J1','L1','M1','P1','S1','U1','V1']
R2=['A2','B2','D2','E2','H2','K2','M2','P2','S2','T2','V2']
def bits(fmt,a,b,pins): return dict(zip(pins,[fmt%i for i in range(a,b+1)]))
S={}
S[1]={**bits('IOO BAC %02d (1)H',0,8,R1[:9]),**bits('IOO BAC %02d (1)H',9,11,['D2','E2','H2']),
      'K2':'IOO BIOP 1 H','M2':'IOO BIOP 2 H','P2':'IOO BIOP 4 H','S2':'IOO BTS 5 (1)H','T2':'IOO BTS 2 (1)H','V2':'IOO BA INITIALIZE H'}
S[2]={'B1':'IOO BMB 00 (1)H','D1':'IOO BMB 01 (1)H','E1':'IOO BMB 02 (1)H','H1':'IOO BMB 03 (0)H','J1':'IOO BMB 03 (1)H',
      'L1':'IOO BMB 04 (0)H','M1':'IOO BMB 04 (1)H','P1':'IOO BMB 05 (0)H','S1':'IOO BMB 05 (1)H',
      'D2':'IOO BMB 06 (0)H','E2':'IOO BMB 06 (1)H','H2':'IOO BMB 07 (0)H','K2':'IOO BMB 07 (1)H','M2':'IOO BMB 08 (0)H',
      'P2':'IOO BMB 08 (1)H','S2':'IOO BMB 09 (1)H','T2':'IOO BMB 10 (1)H','V2':'IOO BMB 11 (1)H'}
S[3]={**bits('EXT AC BUS %02d L',0,8,R1[:9]),**bits('EXT AC BUS %02d L',9,11,['D2','E2','H2']),
      'K2':'EXT SKIP BUS L','M2':'EXT INT RQST BUS L','P2':'EXT AC CLEAR CONT BUS L','S2':'EXT B RUN (0)H','V2':'EXT ENAB INT PAUSE H'}
S4={**bits('EXT DATA ADD %02d L',0,8,R1[:9]),**bits('EXT DATA ADD %02d L',9,11,['D2','E2','H2']),
      'K2':'EXT BREAK RQST L','M2':'IOB DATA IN H','P2':'IOO B BREAK (0)H','S2':'IOO B ADD ACCEPTED (0)H',
      'T2':'EXT MB INCREMENTED L','V2':'IOO BB INITIALIZE H'}
S5={**bits('EXT DATA %02d L',0,8,R1[:9]),**bits('EXT DATA %02d L',9,11,['D2','E2','H2']),
      'K2':'EXT 3 CYCLE L','M2':'IOB CA INCREMENT H','P2':'IOO B WC OVERFLOW (0)H','S2':'EXT EXT DATA ADD 1 L',
      'T2':'EXT EXT DATA ADD 2 L','V2':'EXT EXT DATA ADD 3 L'}
W={'D':'EXT EXT DATA ADD 02 L','E':'EXT EXT DATA ADD 01 L','H':'EXT EXT DATA ADD 00 L'}
def col(slot,sig,x,pair=None):
    L=[f'BOX {x-150},230 {x+150},2050',f'TEXT {x-140},200 "{slot} M904"']
    for band,pins in ((0,R1),(1,R2)):
        for k,p in enumerate(pins):
            y=300+band*1000+k*75
            if p in sig: n=f'"{sig[p]}"'
            elif pair: n=f'${pair}_{p}'      # unlabelled line: carried straight through the pair
            else: n='NC'
            L.append(f'GATE {slot} {p} @{x},{y} {p}={n}')
    return L
hdr=lambda n,t,pg:['# Source: FPP12A_schem_Sep73, PDF page 109 (D-IC-FPP12-A-IOC "I/O CONNECTORS"). M904 cables drawn as M903 (same',
 '# pinout, grounds A1 C1 F1 K1 N1 R1 T1 C2 F2 J2 L2 N2 R2 U2 implicit) with value M904; each A0n/B0n pair is bussed pin for pin.','',
 f'SHEET FPP12-A-IOC-{n} - "{t}"','SCALE 1.0','']
a=hdr('1','I/O CONNECTORS - I/O BUS IN/OUT',109)
for s in ('A01','B01','A02','B02','A03','B03'): a.append(f'PART {s} M903 M904')
a.append('')
for i,n in enumerate((1,2,3)):
    a+=col(f'A0{n}',S[n],300+i*1150,f'A0{n}'); a+=col(f'B0{n}',S[n],750+i*1150,f'A0{n}')
a+=['NOTE "A01-A03 / B01-B03: the PDP-12 I/O bus cable in and out (positive bus). The lines drawn unlabelled (U1, V1, A2, B2, and B03 T2) are carried straight through each pair; named here A0n_<pin>."',
    'NOTE "Print spellings: EXT AC 00 BUS L written EXT AC BUS 00 L (CI2/CI3 driver spelling). EXT ENAB INT PAUSE H marked on the print (handwritten) as the CAR8 page."']
open('/home/claude/fpp/a/src/FPP12-A-IOC-1.txt','w').write('\n'.join(a)+'\n')
b=hdr('2','I/O CONNECTORS - DATA BREAK',109)
b+=['PART B04 M903 M904','PART B05 M903 M904','PART B10 W021','']
b+=col('B04',S4,400); b+=col('B05',S5,1700)
b+=['BOX 2850,230 3250,1200','TEXT 2860,200 "B10 W021"']
for k,(g,n) in enumerate(W.items()):
    b.append(f'GATE B10 {g} @3000,{300+k*75} {g}2="{n}"')
b+=['NOTE "B04 and B05 carry the data break bus (A04 is the AIP cable on DBC1). B04 K2 printed EXT BRK RQST L, written EXT BREAK RQST L (DBC2 driver spelling)."',
    'NOTE "B05 P2 printed IOO B WC OVERFLOW H; written IOO B WC OVERFLOW (0)H to match CI1-2 B08 V1. B05 S2/T2/V2 printed EXT EXT DATA ADD 1/2/3 L, kept as printed (the extension bits elsewhere are 00-02; see REVIEW)."',
    'NOTE "B10 W021: printed note - this cable is used with PDP-8 or LINC-8 computers with no DM01. Unlabelled lines on B04, B05 and B10 are left open."']
open('/home/claude/fpp/a/src/FPP12-A-IOC-2.txt','w').write('\n'.join(b)+'\n')
