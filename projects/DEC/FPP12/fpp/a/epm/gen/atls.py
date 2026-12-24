import sys; sys.path.insert(0,'/tmp/fa/gen'); from grid import write
P1={'M19':'M139','M18':'M139','M16':'M117 M137','K11':'M139','L11':'M611','M20':'M611','K26':'M133'}
P2={'N12':'M139','M18':'M139','K11':'M139','L11':'M611','N19':'M611','N20':'M611','M16':'M117 M137','K10':'M126','M19':'M139'}
def pins(pl,names): return ' '.join(f'{p}="{n}"' for p,n in zip(pl,names))
J2=['A1','B1','C1','D1','D2','E2','F2','H2']; PP=['F1','H1','J1','K1','K2','L2','M2','N2']; V2=['M1','N1','P1','R1','R2','S2','T2','U2']
als=lambda r,a,b: [f'ALS{r} OUT {n:02d} L' for n in range(a,b)]
G1=[('M19','J2',pins(J2,als(1,24,32))+' J2=$M19_J2'),('M20','T2','S2=$M19_J2 T2=$M20_T2'),
 ('M19','P2',pins(PP,als(1,32,36)+als(2,36,40))+' P2=$M19_P2'),('M20','V2','U2=$M19_P2 V2=$M20_V2'),
 ('M19','V2',pins(V2,als(2,40,48))+' V2=$M19_V2'),('L11','B1','A1=$M19_V2 B1=$L11_B1'),
 ('M18','J2',pins(J2,als(3,48,56))+' J2=$M18_J2'),('L11','E1','D1=$M18_J2 E1=$L11_E1'),
 ('M16','E1',pins(['A1','B1','C1','D1'],als(3,56,60))+' E1=$M16_E1'),('L11','H1','F1=$M16_E1 H1=$L11_H1'),
 ('K11','P2','F1=$M20_T2 H1=$M20_V2 J1=$L11_B1 K1=$L11_E1 K2=$L11_H1 L2="+3V K11V1 H" M2="+3V K11V1 H" N2="+3V K11V1 H" P2="ATLS LSWS EQ 0 L"'),
 ('K11','V1','V1="+3V K11V1 H"'),
 ('K26','V2','T2="TMSC EPM EN (0)L" U2="ATLS LSWS EQ 0 L" V2="ATLS OREG LSWS EQ 0 H"'),
 ('M18','U1','U1="+3V M18U1 H"'),('M19','U1','U1="+3V M19U1 H"')]
fac=lambda a,b: [f'EAC{1 if n<42 else 2} FAC {n:02d} (0)H' for n in range(a,b)]
G2=[('N12','J2',pins(J2,fac(24,32))+' J2=$N12_J2'),('N19','T2','S2=$N12_J2 T2=$N19_T2'),
 ('N12','P2',pins(PP,fac(32,40))+' P2=$N12_P2'),('N19','V2','U2=$N12_P2 V2=$N19_V2'),
 ('N12','V2',pins(V2,fac(40,48))+' V2=$N12_V2'),('N20','T2','S2=$N12_V2 T2=$N20_T2'),
 ('K11','J2',pins(J2,fac(55,60)+['CAR2 FAC 23 (0)H','+3V K11U1 H','+3V K11U1 H'])+' J2=$K11_J2'),('L11','F2','E2=$K11_J2 F2=$L11_F2'),
 ('M18','P2',pins(PP,fac(48,55)+['$L11_F2'])+' P2=$M18_P2'),('N20','V2','U2=$M18_P2 V2=$N20_V2'),
 ('M16','L1','F1=$N19_T2 H1=$N19_V2 J1=$N20_T2 K1=$N20_V2 L1=$M16_L1'),
 ('K10','D1','H1=$M16_L1 A1="TMSC EPM EN H" B1="TMSC EPM EN L" C1="CAR2 FAC 23 (1)H" D1="ATLS FAC LSWS EQ 0 H"'),
 ('N12','U1','U1="+3V N12U1 H"')]
G1=[(s,g,p.replace('="$','=$').replace('$L11_F2"','$L11_F2')) for s,g,p in G1]
G2=[(s,g,p.replace('"$L11_F2"','$L11_F2')) for s,g,p in G2]
src='Source: FPP12A_schem_Sep73, PDF page 34 (D-BS-FPP12-A-ATLS). Full (-AE) drawing; replaces the -AB extract.'
write('/home/claude/fpp/a/epm/src/FPP12-A-ATLS-1.txt','FPP12-A-ATLS-1','ARITHMETIC TESTS LSWS (EXTENDED MODE)',src+' Sheet 1 of 2 (ALS outputs 24-59 zero).',G1,P1,[
 'ALS1-3 OUT 24-59 zero detect: M19/M18 M139 and M16 E1 (bits 56-59) through L11/M20 inverters into K11 P2. The print labels the K11 output F2; the library M139 gate with inputs F1-N2 outputs on P2, taken as P2. K11 L2/M2/N2 tied to "+3V K11 V1" (the M139 V1 pull-up). "-ALSn OUT nn H" written ALSn OUT nn L.',
 'K26 V2: "TMSC EPM EN (0)L" kept as printed. Pull-ups +3V M18U1/M19U1 (used on EAC1/EAC2) are drawn here with their slots. Printed grounded-pin list (K10 L1, L11 N2, L11 C1, M19 E1, M17 L1, M19 S1, M18 E1, M18 L1, M18 S1, K11 E1, K11 L1, K11 S1) not drawn.'],rows=12,dy=230)
write('/home/claude/fpp/a/epm/src/FPP12-A-ATLS-2.txt','FPP12-A-ATLS-2','ARITHMETIC TESTS LSWS (EXTENDED MODE)',src+' Sheet 2 of 2 (FAC 24-59 zero).',G2,P2,[
 'EAC1/EAC2 FAC 24-59 (0)H zero detect: N12 J2/P2/V2, M18 P2 and K11 J2 (FAC 55-59 plus CAR3 FAC 23 (0)H, written CAR2 FAC 23 (0)H as elsewhere; F2/H2 on +3V K11U1) through N19/N20/L11 inverters into M16 L1, then the K10 D1 mux (EPM: M16 L1; base: CAR2 FAC 23 (1)H).',
 'The -AB name ATLS M18 L1 L for the K10 H1 input is now the local net from M16 L1 (the -AB extract read the slot as M18). Pull-up +3V N12U1 (used on EAC1) drawn here.'],rows=12,dy=230)
