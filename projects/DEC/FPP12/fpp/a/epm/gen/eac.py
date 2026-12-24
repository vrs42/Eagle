import sys; sys.path.insert(0,'/tmp/fa/gen'); from grid import write
fl=[('E1','C1','B1','D1','A1','E1','F1'),('H2','E2','D2','F2',None,'H2','J2'),('L1','J1','H1','K1',None,'L1','M1'),
    ('P2','M2','L2','N2','K2','P2','R2'),('S1','P1','N1','R1',None,'S1','U1'),('V2','T2','S2','U2',None,'V2','V1')]
def sheet(reg,page,mods):
    G=[];P={}
    for slot,b0,als,lsw,clr,pu in mods:
        P[slot]='M216'
        for k,(g,d,c,s,r,q,qn) in enumerate(fl):
            b=b0+k
            pins=f'{d}="ALS{als} OUT {b:02d} H" {c}="SGB LD FAC LSW{lsw} L" {s}="+3V {pu} H" '+(f'{r}="SGB CLR FAC{clr} L" ' if r else '')+f'{q}="{reg} FAC {b:02d} (1)H" {qn}="{reg} FAC {b:02d} (0)H"'
            G.append((slot,g,pins))
    write(f'/home/claude/fpp/a/epm/src/FPP12-A-{reg}.txt',f'FPP12-A-{reg}','EXTENDED ACCUMULATOR LSW'+reg[-1],
      f'Source: FPP12A_schem_Sep73, PDF page {page} (D-BS-FPP12-A-{reg}). Full (-AE) drawing.',G,P,
      ['M216 flip-flops: D = ALS OUT, clock = SGB LD FAC LSW, direct set = the +3V pull-up, direct clear (A1 / K2, shared by three flops) = SGB CLR FAC. Outputs are unlabelled on the print; named '+reg+' FAC nn (1)H / (0)H, as the MLS sheets use them.',
       'The pull-up sources +3V N12U1, M18U1 and M19U1 are named after their slots; the pull-up gates (M139 U1 in N12, M18, M19) are drawn on ATLS-1/2, with the other gates.'],cols=3,rows=6,x0=600,dx=1350,dy=230)
sheet('EAC1',59,[('N13',24,1,1,1,'N12U1'),('N14',30,1,1,1,'N12U1'),('N15',36,2,2,2,'M18U1')])
sheet('EAC2',60,[('N16',42,2,2,2,'M18U1'),('N17',48,3,3,3,'M19U1'),('N18',54,3,3,3,'M19U1')])
