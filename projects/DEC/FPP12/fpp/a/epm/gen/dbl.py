import sys; sys.path.insert(0,'/tmp/fa/gen'); from grid import write
P={'L04':'M135','L05':'M133','K06':'M611','L03':'M117 M137','K02':'M734'}
G=[
('L04','D1','A1="SSG ENABLE 0 L" B1="SSG ENABLE 1 L" C1="SSG ENABLE 2 L" D1="DBL EN 0,1,2 H"'),
('L05','F1','D1="DBL EN 0,1,2 H" E1="SGB INITIATE H" F1="DBL BRK REQ ACTIV 1 L"'),
('L04','U1','P1="DBL BRK REQ ACTIV 1 L" R1="ARS1 FB TO TBL L" S1="SSG EXIT FAC BRKREQ L" U1=$L04_U1'),
('K06','E1','D1=$L04_U1 E1="DBL BRK REQ ACTIV L"'),
('L04','J1','E1="DRI EXECUTE 0 L" F1="DRI EXECUTE 1 L" H1="DRI EXECUTE 2 L" J1=$L04_J1'),
('L05','C1','A1=$L04_J1 B1="DRI DATA REF INST H" C1="DBL BRK REQ OPAD L"'),
('L04','H2','D2="DBL BRK REQ OPAD L" E2="SSG DEP BRK REQ L" F2="SSG EXIT 0 TO MEM L" H2="DBL BRK REQ OPADDR H"'),
('K06','H1','F1="DBL BRK REQ OPADDR H" H1="DBL BRK REQ OPADDR L"'),
('L04','N1','K1="DRI STR EN FAC TO MB L" L1="SSG DEP BRK REQ L" M1="SSG EXIT FAC BRKREQ L" N1=$L04_N1'),
('K06','B1','A1=$L04_N1 B1="DBL EPM IN BRK L"'),
('L03','E1','A1="SSG DEP OLS1 TO MB L" B1="SSG EXIT FAC1 TO MB L" C1="CI2 READ OLSW1 L" D1="DRI STR FAC1 TO MB L" E1="DBL ENAB 1 H"'),
('L03','L1','F1="SSG DEP OLS2 TO MB L" H1="SSG EXIT FAC2 TO MB L" J1="CI2 READ OLSW2 L" K1="DRI STR FAC2 TO MB L" L1="DBL ENAB 2 H"'),
('L03','S1','M1="SSG DEP OLS3 TO MB L" N1="SSG EXIT FAC3 TO MB L" P1="CI2 READ OLSW3 L" R1="DRI STR FAC3 TO MB L" S1="DBL ENAB 3 H"'),
]
write('/home/claude/fpp/a/epm/src/FPP12-A-DBL-1.txt','FPP12-A-DBL-1','DATA BREAK LOGIC (EXTENDED MODE)',
 'Source: FPP12A_schem_Sep73, PDF page 54 (D-BS-FPP12-A-DBL). Full (-AE) drawing; the K/L02 M734 is on FPP12-A-DBL-2.',G,P,
 ['Printed note: in location K06, pins C1, M2 and N2 are grounded.',
  'Print spellings: ARS1 FB-TBL L written ARS1 FB TO TBL L; SSB INITIATE H written SGB INITIATE H; SSG EXIT FAC BRK REQ L written SSG EXIT FAC BRKREQ L (SSG driver); DBL EPM INBRK L written DBL EPM IN BRK L (as on the base sheets, K05 H1); K06 H1 output printed DBL BRK REQ OPADDR L.'])
A=['AF1','AH1','AJ1','AK1','AL1','AM1','AN1','AP1','AR1','AS1','AU1','AV1']
B=['AD1','AE1','AR2','AS2','AT2','AU2','AV2','BD2','BE2','BF2','BU1','BV1']
C=['BH2','BJ2','BK2','BL2','BM2','BN2','BP2','BR2','BS2','BT2','BU2','BV2']
O=['BA1','BB1','BC1','BD1','BE1','BF1','BH1','BJ1','BK1','BL1','BM1','BN1']
pins=[f'{p}="MLS1 B {24+i} H"' for i,p in enumerate(A)]+[f'{p}="MLS2 B {36+i} H"' for i,p in enumerate(B)]+[f'{p}="MLS3 B {48+i} H"' for i,p in enumerate(C)]
pins+=[f'{p}="DBC3 DATA {i:02d} L"' for i,p in enumerate(O)]
pins+=['AM2="DBL ENAB 1 H"','AN2="DBL ENAB 2 H"','AP2="DBL ENAB 3 H"','AD2="DBC1 ENAB DATA H"','AE2=NC','AF2=NC','AH2=NC','AJ2=NC','AK2=NC',
       'AA1="DBL STROBE 1 H"','AB1="DBL STROBE 2 H"','AC1="DBL STROBE 3 H"']
L=['# Source: FPP12A_schem_Sep73, PDF page 54 (D-BS-FPP12-A-DBL), the M734 in K/L02. Print pins K.. = library A.., L.. = library B..','',
   'SHEET FPP12-A-DBL-2 - "DATA BREAK LOGIC (EXTENDED MODE) - EPM WORD MULTIPLEXER"','SCALE 1.0','','PART K02 M734','',
   'GATE K02 M @1000,1350 '+' '.join(pins),
   'NOTE "Printed note 1: DBC1 ENAB DATA H qualifies the outputs ENAB 1, 2 or 3 H as qualified by the inputs KM2, KN2 or KP2. Code inputs KE2-KK2 drawn unconnected."',
   'NOTE "The strobes are printed KA1 ENAB 1 H, KB1 ENAB 2 H, KC1 ENAB 3 H at the word blocks, but KC1 ENAB 2 H / KB1 ENAB 3 H at the decoder box; named DBL STROBE 1-3 H after the word blocks (A, B, C)."',
   'NOTE "Bus outputs LA1-LN1 are the DBC3 DATA 00-11 L lines shared with H02/H03 on DBC3."']
open('/home/claude/fpp/a/epm/src/FPP12-A-DBL-2.txt','w').write('\n'.join(L)+'\n')
