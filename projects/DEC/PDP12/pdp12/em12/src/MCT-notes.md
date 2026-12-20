# MCT reading notes (p106, D-BS-EM12-0-MCT rev C "MCT MEMORY CONTROL")

## Control flops, M216 E08 (shared A1 = CST IO PRESET L)
- MEM ENABLE (gate E1): S=D1 (+3V B10U1 L), D=C1 (M111 D21 J2), C=B1 (CPTP START MEMORY H), R=A1; 1=E1 (unused), 0=F1 -> M617 B10 A1.
- FIELD (gate H2): S=F2 (+3V B10U1 L), D=E2 (MXF EA2 H), C=D2 (M111 D21 T2 net), 1=H2 -> M617 B10 M1,F1; 0=J2 -> M617 B10 V2/J2 group.
- READ (gate L1), INHIBIT (gate P2), WRITE (gate S1): see below (need K2 shared reset; U1/M2/P1 D inputs grounded).

## M617 B10 (pull-up +3V B10V1 H)
- E1 gate: A1 = E08 F1; B1 C1 D1 = +3V B10V1 H; E1 = MCT B MEM ENABLE H.
- S1 gate (M1 N1 P1 R1) and L1 gate (F1 H1 J1 K1) paralleled: M1 = F1 = E08 H2; others +3V B10V1 H; S1 = L1 = MCT B FIELD (0)H.
- V2 gate (R2 S2 T2 U2) and J2 gate (D2 E2 F2 H2) paralleled -> MCT B FIELD (1)H; one input each from E08 J2 (check which).
- P2 gate: K2 = E08 R2 (INHIBIT 0); L2 M2 N2 = +3V B10V1 H; P2 = MCT B INHIBIT H.

## Start chain
- M113 B16 F2: D2 = -MXF EA 0 H, E2 = -MXF EA 1 H -> M111 D21 H2 -> J2 -> E08 C1 and M113 B16 H1.
- M113 B16 K1: H1 = D21 J2, J1 = CPTP START MEMORY H -> M111 D21 S2 -> T2 -> M310 E10 H2, E08 D2.
- M310 E10: H2 in; L2/E1 -> F1 (.10us); N2/H1 -> J1 (.20us).
- M111 D21 J1 -> K1 = MCT MEM BEGIN L; M111 D21 N1 -> P1 -> E08 K1 (READ set). (check which E10 tap feeds which)

## Corrections/additions from the middle crop
- M111 D21 J1 and N1 both from M310 E10 F1 (.10us); D21 K1 and P1 paralleled = MCT MEM BEGIN L, which also sets READ (E08 K1).
- READ (gate L1): S=K1 (MCT MEM BEGIN L), D printed "U1" (typo: J1) grounded, C=H1 = M310 E11 F1 (= E12 H2), R=A1; 1=L1, 0=M1 unused.
- INHIBIT (gate P2): S=N2 = M111 D21 V2, D=M2 grounded, C=L2 = MCT MEM FINISH H, R=K2 (CST IO PRESET L); 0=R2 -> M617 B10 K2; 1=P2 unused.
- WRITE (gate S1): S=R1 = M111 D21 U1, D=P1 grounded, C=N1 = MCT MEM FINISH H, R=K2; 1=S1, 0=U1 (check use).
- M111 D21 U2 <- E12 F1 (.15us), V2 -> INHIBIT S. M111 D21 V1 <- E12 J1 (.20us), U1 -> WRITE S.
- M310 E11: H2 <- E10 J1; R2 (.3us) E1 -> F1 -> E12 H2, READ C.  M310 E12: M2/E1 -> F1 (.15us); N2/H1 -> J1 (.20us) -> E13 H2, D21 V1.
- M310 E13: H2 -> T2 (.4us) E1 -> F1 = MCT MEM FINISH H.  M360 E14: U2 = MCT MEM FINISH H -> V2 = MCT MEM DONE L.
- Shared resets: E08 A1 and K2 both CST IO PRESET L.
- M360 E14 (strobe field 0): P2 = E10 J1 net (= E11 H2), R2 = MCT FIELD (0)H (= E08 J2) -> delay -> S2 = MCT STROBE FIELD 0 H -> T2 (OC).
- M360 E15 (* only if MC12 installed): P2 same, R2 = MCT FIELD (1)H (= E08 H2) -> S2 = MCT STROBE FIELD 1 H -> T2 (OC).
  E14 T2 and E15 T2 wired: MCT STROBE L.
- Name E08 FIELD outputs MCT FIELD (1)H (H2) and MCT FIELD (0)H (J2).
- M115 C25: T2 = PWF STOP OK H, U2 = V2 = -MCT POWER OK H -> V1 = MCT PWR STOP L.

## Power section (bottom left) - partly pencil
- W025 B05 (part AB05) S2/T2 (pads BS2/BT2) = thermistor (in the stack) -> G826 FR2 / FS2.
- G826 E02/F02 (part EF02): FR2, FS2 thermistor; EJ2 = -MCT POWER OK H; ES2 = -MCT POWER CLEAR H; EH2 = PWF STOP OK H;
  EF2 = -MCT SHUTDOWN H; FV2 -> MCT MEMORY SUPPLY -0 (pencil -30V); FM2 / FK2 / FJ2 -> G805 (pencil -6V on FM2 line).
- G805 E01/F01 (part EF01): EV2 transistor; inked list EP2 ER2 ES2 ET2 EU2 FC2 FD2 FE2 FF2 (grounds?); PENCIL taps:
  FM2 +0, FN2 +0, FP2 +1, FR2 +2, FS2 +3, FT2 +4, FU2 +5, FV2 +6; EF2 -0, EH2 -1, EJ2 -2, EK2 -3, EL2 -4, EM2 -5, EN2 -6.
- LIBRARY CONFLICT: dec-m G805 makes AF2,AH2-AN2 implicit -30V and BM2-BV2 implicit -6V power pins (would merge the taps).
- G624 A03: E2/H2 capacitor (E2 GND), U2-F2 resistor, J2 -15 -> D2; G624 A01: J2 E2/H2 cap, -15 -> D2 (x2), U2 F2;
  G624 B02: U2 F2 (x2), J2, H2/E2 cap; G625 B01: D2 resistor to -15, E2 = MCT NEG CLAMP H.  M2-R2 resistor: MCT NEG CLAMP H.
  MCT MEMORY SUPPLY +0 / -0 buses.

## X/Y read/write drivers (bottom right) - to read in detail
- G228 C01: X R/W SOURCE (outputs L2/F2, K1/E1), Y R/W SOURCE (U2/P2, S1/M1); G228 D01: X R/W RETURN (L2/F2, K1/E1), Y R/W RETURN (U2/P2, S1/M1).
- NAND inputs D2/E2, D1/A1, M2/N2, L1 on each, from the bus bundle: +3V B10U1 H, MCT READ (1)H, MCT WRITE (1)H, MCT B FIELD...;
  V2 = MCT NEG CLAMP H on both. Output transistors' emitters/collectors go to the G624 A01/B02 resistors and the supply buses.
- Still to read: the exact NAND inputs from the bus bundle; the transistor-to-resistor wiring; inked G805 pin list meaning.

## Open questions for the user
- G805 taps vs dec-m's G805 (implicit -30V/-6V pins on AF2-AN2 / BM2-BV2).
- G625 is not in dec-m (provisional copy of G624?).
