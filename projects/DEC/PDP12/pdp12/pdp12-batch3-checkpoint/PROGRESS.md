# Batch 3 (IO and skips) - progress

Sheets: IOA(p57) IOB(p58) IOC(p59) IOO(p60) IOR(p61) SKH(p81) SKL(p82)

## Done (all clean: 0 errors, 0 schcheck problems)
- IOR rev B: relay buffer flops L04 (drawn inverted) and M900 relay connectors. Confirms "IOR IO PRESET L" (INR's spelling is right).
- IOC rev H: SCALE 1.3. IOP shift register, WC overflow / add accepted / interrupt flops, M310 IO timing chain.
- IOB rev F: bus receivers (M516), M623 skip-bus drivers (open collector), M906 terminators on the external IO bus.
- SKH rev D: skip flip-flop and H bit (J29 E1/H2, matching the J29 E1 stub on CPS).

## Waiting on the library
- SKL: M141 needs two more AND-NOR gates (outputs wire-ANDed onto SKL I/X SENSE L):
    A1 = NOR of (N2*P2) (N1*P1) (R2*S2) (R1*S1);  B1 = NOR of (C1*D1) (E1*F1) (H1*J1) (J2*K2).
- SKH: M905 (P02, pin R1 on the PRG CLEAR SKIPS H line) is not in dec-m; left unplaced.
- CST (batch 2): M304, R303, W603.

## Not started: IOA (p57, heavy), IOO (p60)

## Generator change
- Vertical label stubs now also for vertical input pins (M900 connector contacts); passive pins unchanged.

## Cross-check (19 sheets) - b3out/batch3-partial.check.txt
0 slot conflicts, 0 duplicate gates.
Pin conflict (known): L07 K2 "CST IO PRESET L" (CPR) vs "CPT IO PRESET L" (CPT).
New double driver: PRG CLEAR SKIPS H - PRG R02 E1 and SKH K33 S2 (via M905 P02 R1; likely option-dependent).
Suspect name: IOC K12 B1-D1 "+3V K21U1 H" - K21 is an M160 (no pull-up).
Open lead: IOC J10 K1 input J1 drawn unconnected.
