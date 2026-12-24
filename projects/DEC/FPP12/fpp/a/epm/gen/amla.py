import sys; sys.path.insert(0,'/tmp/fa/gen'); from grid import write
P={'K25':'M191','K24':'M191','K23':'M126','K21':'M611','H27':'M611','D14':'M133','D16':'M611','K09':'M202','L04':'M135','K12':'M133','L08':'M133','L03':'M117 M137'}
G=[
('K25','E2','H2="ALS2 PROP 3 L" J2="ALS2 GEN 3 L" J1="ALS3 PROP 2 L" H1="ALS3 GEN 2 L" L1="ALS3 PROP 1 L" K1="ALS3 GEN 1 L" K2="ALS3 PROP 0 L" L2="ALS3 GEN 0 L" F1="RG6 CARRY IN H" F2="AMLA PROP OUT 0 L" E2="AMLA GEN OUT 0 L" D2="AMLA C2 H" D1="AMLA C1 H" E1="AMLA C0 H"'),
('K25','N2','R2="ALS1 PROP 7 L" S2="ALS1 GEN 7 L" S1="ALS1 PROP 6 L" R1="ALS1 GEN 6 L" V1="ALS2 PROP 5 L" U1="ALS2 GEN 5 L" U2="ALS2 PROP 4 L" V2="ALS2 GEN 4 L" P1="AMLA CARRY 0 H" P2="AMLA PROP OUT 1 L" N2="AMLA GEN OUT 1 L" M2="AMLA C5 H" M1="AMLA C4 H" N1="AMLA C3 H"'),
('K24','E2','H2=NC J2=NC J1=NC H1=NC L1="AMLA PROP OUT 1 L" K1="AMLA GEN OUT 1 L" K2="AMLA PROP OUT 0 L" L2="AMLA GEN OUT 0 L" F1="RG6 CARRY IN H" F2=NC E2=NC D2=NC D1="AMLA CARRY 1 H" E1="AMLA CARRY 0 H"'),
('K23','F1','F2="TMSC EPM EN L" E2="RG6 CARRY IN H" D2="TMSC EPM EN H" E1="AMLA CARRY 1 H" F1=$K23_F1'),
('K21','B1','A1=$K23_F1 B1="AMLA MUXED EXT CARRY H"'),
('K23','D1','H1="TMSC EPM EN L" A1="EXT CGEN L" B1="TMSC EPM EN H" C1="ALS1 GEN 8 L" D1=$K23_D1'),
('K21','E1','D1=$K23_D1 E1="AMLA MUXED EXT GEN L"'),
('K23','L2','N2="TMSC EPM EN L" M2="EXT PROP L" M1="TMSC EPM EN H" K2="ALS1 PROP 8 L" L2=$K23_L2'),
('K21','H1','F1=$K23_L2 H1="AMLA MUXED EXT PROP L"'),
('K23','J2','N1="TMSC EPM EN L" J1="EXT OUT 00 H" K1="TMSC EPM EN H" H2="ALS1 OUT 24 H" J2="AMLA MUXED EXT 00 L"'),
('H27','J2','H2="AMLA MUXED EXT 00 L" J2="AMLA MUXED EXT 00 H"'),
('H27','M1','L1="ID1 STF L" M1="AMLA H27 M1 H"'),
('K09','H1','L2="+3V L08U1 H" M2="AMLA H27 M1 H" N2="TMSC EPM H" M1="SGB MINI STATE 2 H" J1="SGB ST14 H" K1="+3V L08U1 H" L1="+3V L08U1 H" K2="+3V L08U1 H" N1="SGB EPM RESET L" P2="AMLA STF ROUND (1)H" H1="AMLA STF ROUND (0)H"'),
('D14','C1','A1="CAR7 FPIR 11 (1)H" B1="AMLA STF ROUND (0)H" C1=$D14_C1'),
('D16','L2','K2=$D14_C1 L2="AMLA GATED IR11 H"'),
('L04','V1','T2="AMLA STF ROUND (1)H" U2="EAC1 FAC 24 (1)H" V2="+3V L03U1 H" V1="AMLA SET FAC 24 RND L"'),
('K12','S2','P2="AMLA SET FAC 24 RND L" R2="AMLA FAC 24 RND (0)H" S2="AMLA FAC 24 RND (1)H"'),
('K12','V2','T2="AMLA FAC 24 RND (1)H" U2="AMLA STF ROUND (1)H" V2="AMLA FAC 24 RND (0)H"'),
('H27','L2','K2="SPI3 NRM LD B L" L2="AMLA NRM LD B H"'),
('K12','S1','P1="AMLA NRM LD B H" R1="AMLA FAC 24 RND (1)H" S1="AMLA FAC 24 TO BEXT L"'),
('L08','U1','U1="+3V L08U1 H"'),('L03','U1','U1="+3V L03U1 H"'),
]
src='Source: FPP12A_schem_Sep73, PDF page 24 (D-BS-FPP12-A-AMLA). Full (-AE) drawing; replaces the -AB extract.'
notes=['K25/K24 M191 look-ahead: K25 E2 covers ALS3 groups 0-2 and ALS2 group 3 (carry in RG6 CARRY IN H, carries AMLA C0-C2 H); K25 N2 covers ALS2 4-5 and ALS1 6-7 (carry in AMLA CARRY 0 H, carries AMLA C3-C5 H); K24 E2 combines the two (AMLA CARRY 0/1 H). K24 P3/G3/P2/G2 and its P, G, CN+Z are bare on the print. "ASL2 PROP 5 L" read as ALS2.',
 'Muxes (K23, M126): select the base signal when TMSC EPM EN L is high and the EPM signal when TMSC EPM EN H is high. Printed note: K21 M?, K21 N?, K21 C1 and K23 L? grounded (last characters illegible; not drawn).',
 'K09 M202 STF ROUND flop: the print draws L2/M2/N2 on the J gate and J1/K1/L1 on the K gate, the reverse of the library (from the module schematic); wired by contact. K2 (tied to the L2 rail) and K1/L1/L2 on +3V L08U1; clock M1 = SGB MINI STATE 2 H; N1 = SGB EPM RESET L. P2 = AMLA STF ROUND (1)H, H1 = AMLA STF ROUND (0)H (held by the K05 M906 terminator H2 on an -AB, drawn on ARS1). "SGB ST 14 H" written SGB ST14 H.',
 'K12 S2/V2 FAC 24 RND latch, set by L04 V1 (AMLA STF ROUND (1)H . EAC1 FAC 24 (1)H); cleared by "AMLA STF ROUND (0)L" written AMLA STF ROUND (1)H. Pull-ups +3V L08U1 and L03U1 placed here (first use).']
write('/home/claude/fpp/a/epm/src/FPP12-A-AMLA.txt','FPP12-A-AMLA','ADDER MULT AND LOOK AHEAD LOGIC',src,G,P,notes,rows=12,dy=230)
