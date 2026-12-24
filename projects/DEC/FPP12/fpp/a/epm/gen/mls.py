import sys; sys.path.insert(0,'/tmp/fa/gen'); from grid import write
pairs=[('A1','B1'),('D1','E1'),('F1','H1'),('E2','F2'),('J1','K1'),('H2','J2'),('L1','M1'),('K2','L2'),('N1','P1'),('R1','S1'),('P2','R2'),('V1','U1')]
G=[]
for slot,reg,b0 in (('N19','MLS1',24),('N20','MLS2',36),('M20','MLS3',48)):
    for i,(a,o) in enumerate(pairs):
        G.append((slot,o,f'{a}="{reg} B {b0+i} L" {o}="{reg} B {b0+i} H"'))
write('/home/claude/fpp/a/epm/src/FPP12-A-MLS.txt','FPP12-A-MLS','MULTIPLEXER LEAST SIG',
 'Source: FPP12A_schem_Sep73, PDF page 68 (D-BS-FPP12-A-MLS). Full (-AE) drawing.',G,{'N19':'M611','N20':'M611','M20':'M611'},
 ['Printed note: in locations N19, N20 and M20, pins C1, M2 and N2 are grounded.'],cols=3,rows=12,dx=1300,dy=220)
