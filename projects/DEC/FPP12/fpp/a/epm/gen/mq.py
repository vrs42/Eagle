import sys; sys.path.insert(0,'/tmp/fa/gen'); from grid import write
P={'M08':'M245','N08':'M245','N09':'M245','N10':'M245','N11':'M245','K21':'M611','M09':'M611','M10':'M611'}
D=dict(LD='E2',DD='H1',DC='J1',DB='L1',DA='L2',CLK='H2',SH='F1',RD='K1',DS='K2',DO='D1',CO='D2',BO='F2',AO='J2',DOL='E1')
M=dict(LD='N2',DD='R1',DC='S1',DB='V1',DA='V2',CLK='R2',SH='P1',RD='U1',DS='U2',DO='M1',CO='M2',BO='P2',AO='S2',DOL='N1')
secs=[('M08','D1',D,59),('N08','M1',M,55),('N08','D1',D,51),('N09','M1',M,47),('N09','D1',D,43),('N10','M1',M,39),('N10','D1',D,35),('N11','M1',M,31),('N11','D1',D,27)]
G=[]
for slot,g,p,b in secs:
    ds='MQR1 23 H' if b==27 else f'MQ {b-4:02d} H'
    pins=[f'{p["LD"]}="MQ LD MQLSWS H"',f'{p["CLK"]}="RG4 CLOCK MQ H"',f'{p["SH"]}="RG4 MQ SHFT H"',f'{p["RD"]}="MQ ZERO MQ L"',f'{p["DS"]}="{ds}"']
    for k,(i,o) in enumerate((('DD','DO'),('DC','CO'),('DB','BO'),('DA','AO'))):
        pins+= [f'{p[i]}="MQG LD {b-k:02d} H"',f'{p[o]}="MQ {b-k:02d} H"']
    pins.append(f'{p["DOL"]}="MQ {b:02d} L"')
    G.append((slot,g,' '.join(pins)))
G+=[('K21','L2','K2="SGB FTH1 ENABLE H" L2="MQ ZERO MQ L"'),('K21','P1','N1="RG4 LD MQ MSW L" P1="MQ LD MQLSWS H"')]
pairs=[('A1','B1'),('D1','E1'),('F1','H1'),('E2','F2'),('J1','K1'),('H2','J2'),('L1','M1'),('K2','L2'),('N1','P1'),('R1','S1'),('P2','R2'),('V1','U1'),('S2','T2'),('U2','V2')]
inv=[58,57,56,54,53,52,50,49,48,46,45,44,42,41]+[40,38,37,36,34,33,32,30,29,28,26,25]
for k,b in enumerate(inv):
    slot='M09' if k<14 else 'M10'; i,o=pairs[k%14]
    G.append((slot,o,f'{i}="MQ {b:02d} H" {o}="MQ {b:02d} L"'))
src='Source: FPP12A_schem_Sep73, PDF page 76 (D-BS-FPP12-A-MQ). Full (-AE) drawing.'
notes=['M245 4-bit shift registers, MQ 24-59 (M08 D1 section, N08-N11 both sections; M08 M1 is the TMSC state register). Each section shifts up: its serial input DS takes the top bit of the section below (MQ 27-24 take MQR1 23 H).',
       'Data inputs printed MQG LD nn H (from the MQG gating). Printed note: in locations M09 and M10, pins C1, M2 and N2 are grounded.']
write('/home/claude/fpp/a/epm/src/FPP12-A-MQ-1.txt','FPP12-A-MQ-1','MULTIPLIER QUOTIENT',src+' Sheet 1 of 2 (registers).',G[:11],P,notes,cols=4,x0=500,dx=1050,dy=230)
write('/home/claude/fpp/a/epm/src/FPP12-A-MQ-2.txt','FPP12-A-MQ-2','MULTIPLIER QUOTIENT',src+' Sheet 2 of 2 (inverters).',G[11:],P,[],cols=4,rows=12,dy=230)
