import sys; sys.path.insert(0,'/tmp/fa/gen'); from grid import write
P={'M11':'M172','M12':'M172','M13':'M172','M14':'M172','K21':'M611'}
gates=[('F2','D1','E2'),('A1','B1','D2'),('M1','N1','M2'),('K2','L1','L2'),('S1','V1','U1'),('T2','R1','S2'),('J1','K1','J2'),('F1','H1','H2'),('P2','P1','R2')]
G=[]
for slot,top,shf in (('M14',59,1),('M13',50,1),('M12',41,2),('M11',32,2)):
    G.append((slot,'SEL',f'C1="MQG DIVIDE SHFT {shf} H" E1="MQG DIVIDE SHFT {shf} L"'))
    for k,(o,a,b) in enumerate(gates):
        n=top-k
        reg='MLS3' if n>=48 else 'MLS2' if n>=36 else 'MLS1'
        da='AMSW CARRY OUT L' if n==59 else f'MQ {n+1:02d} L'
        G.append((slot,o,f'{a}="{da}" {b}="{reg} B {n:02d} L" {o}="MQG LD {n:02d} H"'))
    G.append((slot,'N2',None))
G=[g for g in G if g[2]]
G+=[('K21','F2','E2="AST2 ENAB MSB SHFT H" F2="MQG DIVIDE SHFT 1 L"'),('K21','J2','H2="MQG DIVIDE SHFT 1 L" J2="MQG DIVIDE SHFT 1 H"'),
    ('K21','K1','J1="AST2 ENAB MSB SHFT H" K1="MQG DIVIDE SHFT 2 L"'),('K21','M1','L1="MQG DIVIDE SHFT 2 L" M1="MQG DIVIDE SHFT 2 H"')]
src='Source: FPP12A_schem_Sep73, PDF page 77 (D-BS-FPP12-A-MQG). Full (-AE) drawing.'
notes=['M172 (provisional library part): each gate is NOT(SA.DA + SB.DB); SA = C1 = MQG DIVIDE SHFT n H, SB = E1 = MQG DIVIDE SHFT n L. The print writes the inputs as -MQ nn H / -MLSx B nn H (the L wires) and the outputs as -MQG LD nn L (the H wires). Printed note: M11-M14 N2 grounded.',
  'Print slips: M13 K2 data B printed -MLS2 B 47 L and M12 J1 data B -MLS1 B 35 L (taken as the L wires, as on every other gate); M11 J1 data B printed -MLS1 B 28 H for bit 26 (taken as MLS1 B 26 L); M12 E1 printed -MQG DIVIDE SHFT 2 L (taken as MQG DIVIDE SHFT 2 L); M11 E2 printed -MQLS1 B 32 H.',
  'Top bit: MQG LD 59 takes -AMSW CARRY OUT H (AMSW CARRY OUT L) where the other bits take the next MQ bit.']
write('/home/claude/fpp/a/epm/src/FPP12-A-MQG-1.txt','FPP12-A-MQG-1','MULTIPLIER QUOTIENT GATING',src+' Sheet 1 of 2 (MQG LD 59-42).',G[:20],P,notes,rows=12,dy=230)
write('/home/claude/fpp/a/epm/src/FPP12-A-MQG-2.txt','FPP12-A-MQG-2','MULTIPLIER QUOTIENT GATING',src+' Sheet 2 of 2 (MQG LD 41-24, divide shift enables).',G[20:],P,[],rows=12,dy=230)
