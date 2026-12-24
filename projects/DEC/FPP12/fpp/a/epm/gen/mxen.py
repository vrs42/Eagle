import sys; sys.path.insert(0,'/tmp/fa/gen'); from grid import write
P={'K30':'M611','L19':'M135','L21':'M611','M15':'M611','M17':'M611','L18':'M133'}
def fan(src,trip,name):
    return [(s,o,f'{i}={src} {o}="{name%(k+1)}"') for k,(s,i,o) in enumerate(trip)]
G=[('K30','B1','A1="RG8 ENABLE 0 TO B H" B1=$K30_B1'),
   ('L19','D1','A1=$K30_B1 B1="CI2 READ OLSWS L" C1="SSG DEP BRK REQ L" D1=$L19_D1'),
   ('L21','T2','S2=$L19_D1 T2=$L21_T2')]
G+=fan('$L21_T2',[('M15','A1','B1'),('M15','D1','E1'),('M15','F1','H1')],'MXEN 0 TO BMLS%d H')
G+=[('K30','K1','J1="RG8 ENABLE FAC TO B H" K1=$K30_K1'),
    ('L19','N1','K1=$K30_K1 L1="SSG EXIT FAC BRKREQ L" M1="DRI STR EN FAC TO MB L" N1=$L19_N1'),
    ('M15','T2','S2=$L19_N1 T2=$M15_T2')]
G+=fan('$M15_T2',[('M17','L1','M1'),('M17','K2','L2'),('M17','N1','P1')],'MXEN FAC TO BMLS%d H')
G+=[('K30','E1','D1="RG8 ENABLE MUL SHFT H" E1=$K30_E1')]
G+=fan('$K30_E1',[('M15','E2','F2'),('M15','J1','K1'),('M15','H2','J2')],'MXEN 0 SHFT TO BMLS%d H')
G+=[('K30','F2','E2="RG7 ENAB 0-A H" F2=$K30_F2')]
G+=fan('$K30_F2',[('M15','R1','S1'),('M15','P2','R2'),('M15','V1','U1')],'MXEN 0 TO AMLS%d H')
G+=[('L18','C1','A1="DBL BRK REQ OPADDR L" B1="DBL BRK REQ ACTIV L" C1=$L18_C1'),
    ('L19','J1','E1=$L18_C1 F1="SGB MINI STATE 1 H" H1="DBL EPM IN BRK L" J1="MXEN MB TO MUX L"')]
G+=fan('"MXEN MB TO MUX L"',[('M17','A1','B1'),('M17','D1','E1'),('M17','F1','H1')],'MXEN MB TO BMLS%d H')
G+=fan('"MXEN MB TO MUX L"',[('M17','E2','F2'),('M17','J1','K1'),('M17','H2','J2')],'MXEN MB TO AMLS%d H')
G+=[('K30','H1','F1="RG9 ENABLE FAC TO A H" H1=$K30_H1')]
G+=fan('$K30_H1',[('M15','L1','M1'),('M15','K2','L2'),('M15','N1','P1')],'MXEN FAC TO AMLS%d H')
G+=[('K30','J2','H2="RG8 ENABLE DIV SHFT H" J2=$K30_J2')]
G+=fan('$K30_J2',[('M17','R1','S1'),('M17','P2','R2'),('M17','V1','U1')],'MXEN 0 SHFT TO AMLS%d H')
G+=[('K30','M1','L1="RG8 ENABLE MQ BMSW H" M1=$K30_M1')]
G+=fan('$K30_M1',[('M15','U2','V2'),('M17','S2','T2'),('M17','U2','V2')],'MXEN MQ TO BLS%d H')
write('/home/claude/fpp/a/epm/src/FPP12-A-MXEN.txt','FPP12-A-MXEN','MULTIPLEXER ENABLES (EXTENDED MODE)',
 'Source: FPP12A_schem_Sep73, PDF page 80 (D-BS-FPP12-A-MXEN). Full (-AE) drawing.',G,P,
 ['Printed note: in locations M15 and M17, pins C1, M2 and N2 are grounded.',
  'Print spellings: RG7 ENAB O TO A H written RG7 ENAB 0-A H; RG8 ENABLE MQ TO BMSW H written RG8 ENABLE MQ BMSW H (RG8 driver); MXEN M1 TO BLS3 H written MXEN MQ TO BLS3 H; DBL BRK REQ ACTIVADD L written DBL BRK REQ ACTIV L; -DBL REQ IN BRK H taken as DBL EPM IN BRK L (the DBL K06 B1 output). Check the last two.',
  'The MLS sheets print the MQ selects as MXEN MQ TO BMLSn H; the driver names here are MXEN MQ TO BLSn H.'],rows=12,dy=215)
