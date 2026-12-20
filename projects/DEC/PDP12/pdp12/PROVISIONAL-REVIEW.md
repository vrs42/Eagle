# Provisional library parts — review list (2026-12-13)

Order: last night's open issues first, then the parts built without a module schematic.

## G805  (1 slots)
- Used: MCT:EF01
- PROVISIONAL (open issue 2026-12-13): AE2/BM2/BC2 are supply-direction pins (wired explicitly); A[EFHJKLMN]2 are bussed (the -30V / NEG CLAMP bus). The -6V label at BM2 overlaps the symbol body. Negative Regulator
- Status: RESOLVED 2026-12-13: label overlap was bs2eagle stubbing supply pins on the wrong side; fixed there. Symbol unchanged.

## M107  (1 slots)
- Used: IO1:PR12
- (open issue 2026-12-13: the device-select output AD1 drives the decoder enable inside the module; the user marked it ENA / BD1 on M107-DEC, but BD1 is not a pin.) PROVISIONAL M107 device selector (quad), built from its use on PDP-12 KF12-0-IO1 (P/R12): no module schematic or data sheet was found. Device code AND (AD2-AK2, BD2, BE2 into AD1), IOT decoder (IOP1/2/4 on AM2/AN2/AP2, BMB 09-11 on AA1/AB1/AC1, twelve low-true outputs), and a two-input gate BF2/AV2 into BP1. Power pins assumed standard (AA2/BA2 +5V, AC2/BC2/AT1/BT1 ground).
- Status: RESOLVED 2026-12-13: DEV and DEC merged with the device line drawn; CLR separate; old form M107X.

## M222  (7 slots)
- Used: LTR:AB22, LTRA:AB17, LTRB:AB18, LTRC:AB19, LTRD:AB20, LTRE:AB21, LTRF:AB22
- PROVISIONAL (open issue 2026-12-13): the TMA, TMA SETUP, TB and RWB flop outputs feed internal tape-bus gating but are brought out as pins with no load, so 42 gates on LTRA-LTRF show "no output used" and the logic is hidden. Expose the internal use. M222 tape register module (double height, two bits: TMA SET UP, TMA, TBN, TAC, TB, RWB flops, two AND-OR source selects per bit, 2-bit adder onto the register tape bus, RWB shift with TB load). From the M222 module schematic (so-much-stuff.com .../Eagle/projects/DEC/Mxxx/M222/M222B.sch), drawn as on PDP-12 TC12-0-LTRA..LTRF. Gates are named after t
- Status: RESOLVED 2026-12-13: one-symbol M222 with its internal logic; old form kept as M222X; LTRA-LTRF re-laid out.

## M706  (2 slots)
- Used: DTTI:MN09, TTI:M06
- PROVISIONAL (open issue 2026-12-13): BL2 is the READER RUN flop output (pin-only gate); BP2 is the IN STOP flops' clock but shares the text CLOCK_SCALE with BU1. Clarify the labels. BK2 removed (prototype only). M706 TTY Receiver
- Status: RESOLVED 2026-12-13: BP2 text STOP_TIME (stop-time select, backplane jumper A/B per the M706 print); BU1 keeps CLOCK_SCALE; BL2 already a request gate.

## M734  (1 slots)
- Used: IO1:PR13
- PROVISIONAL (open issue 2026-12-13): the WORD A/B/C enables (AA1/AB1/AC1, IO1 EN WORD A/B/C H) are internal enables brought out to pins; their use inside the module is not shown. M734 I/O bus input multiplexer (quad): device selector (code selects AD2-AK2, IOP1/2/4 on AM2/AN2/AP2, IOT1/2/4 out on AA1/AB1/AC1) strobing one of three 12-bit words (A, B, C) onto twelve open-collector bus outputs BA1-BN1. AL2 is a +3V source for unused inputs. From the M734 data sheet (so-much-stuff.com .../Mxxx/M734/M734-ds.pdf). On PDP-12 the P row is the A side, the R row the B side (KF12-0-IO1, P/R13).
- Status: RESOLVED 2026-12-13: one gate, strobes drawn into words A/B/C, shared bus line; old form M734X.

## -30V  (0 slots)
- Used: 
- PROVISIONAL -30 V supply symbol (supply2 style; supply2 has no -30V).
- Status: RESOLVED 2026-12-13: accepted as is (user).

## -6V  (0 slots)
- Used: 
- PROVISIONAL -6 V supply symbol (supply2 style; supply2 has no -6V).
- Status: RESOLVED 2026-12-13: accepted as is (user).

## A131  (4 slots)
- Used: YAD:D33, YADA:D32, YADB:D30, YADB:D31
- PROVISIONAL A131 8-channel FET multiplexer (single), built from its use on PDP-12 AD12-0-YAD (D33) and AD12-0-YADA/YADB (D32, D31, D30): no module schematic was found. Inputs CH 0-7 (N2 K1 L2 M1 T2 P1 S1 R2) switch onto NODE (V2, wired between modules, passive) when GROUP L (H1) is low and the channel address matches A2 (B1/F1, IR 11), A1 (D1/E1, IR 10), A0 (C1/A1, IR 09); U1 is the return (YAD MPX RTN H) for the switch drivers. Analog supplies: D2 +15V REG, E2 -15V REG, F2 HQ GND; A2 +5V, B2 -15V, C2 ground.
- Status: RESOLVED 2026-12-13: checked against A131-0-1 rev C (A131B print + Eagle sch); U1 CLAMP, E2 NC on module.

## A214  (12 slots)
- Used: YADA:E30, YADA:E31, YADA:E32, YADA:E33, YADB:E26, YADB:E27, YADB:E28, YADB:E29, YADB:F26, YADB:F27, YADB:F28, YADB:F29
- PROVISIONAL A214 dual differential preamplifier (single), built from its use on PDP-12 AD12-0-YADA/YADB (E26-E33, F26-F29): no module schematic was found. Amp A J2+/L2- to K2, amp B R2+/P2- to T2. Supplies as drawn: D2/V2 +15V REG, E2 -15V REG, F2/U2 HQ GND; A2 +10V or +5V (VCC here), B2 -15V, C2 ground.
- Status: RESOLVED 2026-12-13: checked against A214-0-1 rev B; V2/U2 are offset-pot ends.

## A215  (1 slots)
- Used: YAD:D34
- PROVISIONAL A215 analog buffer (single), built from its use on PDP-12 AD12-0-YAD (D34): no module schematic was found. A filter capacitor to ground on each channel contact (R2 S1 P1 T2 M1 L2 K1 N2, passive), the multiplexer node buffer P2+ to V2, the return follower U2 (YAD MPX RTN H), and +7V (H2) / -7V (J2) references for the parameter pots. Analog supplies: D2 +15V REG, E2 -15V REG, F2 HQ GND; A2 +5V, B2 -15V, C2 ground.
- Status: RESOLVED 2026-12-13: checked against A215-0-1 rev A; filter caps return to J2.

## A404  (1 slots)
- Used: YAD:EF34
- PROVISIONAL A404 sample and hold (quad), built from its use on PDP-12 AD12-0-YAD (E/F34): no module schematic was found. Contacts on the E row are the A side, on the F row the B side. IN (ES2) to OUT (EV2), held while HOLD L (FF2) is low; EU2-FJ2 jumpered on the backplane; EH2/EJ2 adjustment; FH2 grounded. Supplies ED2/FL2 +15V REG, EE2/FM2 -15V REG, EF2/FK2 HQ GND. Later EM12s use an A405.
- Status: RESOLVED 2026-12-13: checked against A404-0-1 rev A; offset network labels; BH2 NC on module.

## A615  (2 slots)
- Used: DSX:EF37, DSY:EF36
- PROVISIONAL A615 D/A converter (quad), built from its use on PDP-12 VC12-0-DSX (E/F37) and VC12-0-DSY (E/F36): no module schematic was found. A CHAN flop and a 9-bit input register (bits 3-11, loaded by LOAD; bits 7-11 have low-true D inputs, clear inputs for bit 7 and bits 8-11; bits 7 and 8 reach the ladder through DAC 7/DAC 8, jumpered to the 0 outputs or driven externally), and two toggle flops A9/A10 with set/clear, all summed into the analogue OUTPUT (AJ2) and, through a resistor, AH2. HQ supplies on AD2/AE2/AF2; -15V on AB2; +5V on AA2/BA2.
- Status: RESOLVED 2026-12-13: checked against A615-0-1 rev C; no change.

## A811  (1 slots)
- Used: YAD:CD35
- PROVISIONAL A811 10-bit A-D converter (quad), built from its use on PDP-12 AD12-0-YAD (C/D35): no module schematic was found. Contacts on the C row are the A side, on the D row the B side. ANALOG IN (DV2), START (CH2), DONE (DM2), bits 2-11 (2^9..2^0) on CE2 CD2 CN2 CM2 DL2 DR2 DK2 DP2 DS2 DT2. Supplies DJ2 +15V REG, CV2 -15V REG, DN2 HQ GND, CA2 +5V.
- Status: RESOLVED 2026-12-13: checked against A811-0-1 rev F; +15V on BU2 (YAD DU2 was misread DJ2).

## M192  (1 slots)
- Used: PA1:P39
- PROVISIONAL M192 dual 8-line to 3-line priority encoder (74148 type), built from its use on PDP-12 KF12-0-PA1 (P39): no module schematic or data sheet was found. Encoder H1: inputs 0-7 on E2 D1 E1 F1 K1 L1 L2 K2, GS H1, A2 H2, A1 F2, A0 D2, E OUT J1, E IN J2. Encoder R1: inputs N2 M1 N1 P1 U1 V1 V2 U2, GS R1, A2 R2, A1 P2, A0 M2, E OUT S1, E IN S2. Print note: E OUT is low when all inputs are high; with E IN high all outputs are high. Power assumed standard (A2 +5V, C2/T1 ground).
- Status: open

## M217  (4 slots)
- Used: CLKA:E03, CLKA:E04, CLKB:E04, CLKB:E07
- PROVISIONAL M217 4-bit clock counter (single), built from its use on PDP-12 KW12-0-CLKA/CLKB (E03, E04, E07): no module schematic was found. Four bits A-D, each a counter flop CNT (1)/(0), a buffer flop BUF (1)/(0) loaded from CNT, a load gate from AC and an open-collector bus gate (BUS L); the counter ripples D to A internally, bit D clocked by V1. Shared control CLR CNT L V2, LOAD CNT L2, CNT TO BUF N2, CLR BUF L S2, AC TO BUF E1, BUF TO AC M1. +5V A2, ground C2.
- Status: RESOLVED 2026-12-13: checked against M217A Eagle schematic.

## M405  (2 slots)
- Used: CLTB:F18, DTTC:N11
- PROVISIONAL M405 crystal clock (single), from its use on PDP-12 KW12-0-CLTB (F18, 400 kHz): D2 clock H, E2 clock L, J2 grounded. +5V A2, ground C2.
- Status: RESOLVED 2026-12-13: checked against M405A Eagle schematic; J2 NC on module.

## M503  (4 slots)
- Used: CLEA:F23, CLEB:F23, CLEC:F24, CLR:F24
- PROVISIONAL M503 Schmitt trigger / pulse amplifier (single), built from its use on PDP-12 KW12-0-CLEA/CLEB/CLEC/CLR (F23, F24): no module schematic was found. Two Schmitt triggers (H2/H1/J2 to P2, K2/K1/L2 to R2), two pulse amplifiers (S2 to S1/T2, U2 to R1/V2), +6.2V/-6.2V threshold references (E1/D1), HQ supplies D2 +15V HQ, E2 -15V HQ, F2 HQ GND. +5V A2, ground C2.
- Status: RESOLVED 2026-12-13: follows the M503-0-1 print (D1 +6.2V, E1 -6.2V); NOTE on CLEC for the KW12 print's reversed labels.

## M711  (1 slots)
- Used: DSC:CD37
- PROVISIONAL M711 VC12 display control (quad), built from its use on PDP-12 VC12-0-DSC (C/D37): no module schematic was found. One block: DSI IN 00-11 (0) shift-complete detect, CLK 1/CLK 2 shift clock (DSC SHFT), DSC ACTIVE/BUSY, intensify, load strobes (LD IN/HORZ/VERT, SET IN 11), DSC SIZE, HA/VA 9-10 steering, VA7/VA8 and INITIALIZE. Power pins assumed standard (AA2/BA2 +5V, AC2/BC2/AT1/BT1 ground).
- Status: RESOLVED 2026-12-13: checked against M711-0-1 rev C; AB2 -15V request gate added.

## M719  (12 slots)
- Used: CLC:F20, CLC:F21, CLEA:F20, CLEB:F21, CLEC:F22, CLIO:F20, CLIO:F22, CLR:F21, CLR:F22, CLTB:F20, CLTB:F21, CLTB:F22
- PROVISIONAL M719 KW12 clock module (single), built from its use on PDP-12 KW12 prints at F20, F21 and F22: no module schematic was found. Sections: CH, one clock input channel (input, pre-event, event, enable and interrupt-enable flops and the gating drawn on KW12-0-CLEA/CLEB/CLEC); CNT, a decade counter (KW12-0-CLTB: count H1, preset B1, divide-by-10 output A1, C1 tap); E1 and D2 amplifiers (D1 to E1, E2 to D2); T2 and M2 two-input gates (S2/V1 to T2, P2/N2 to M2; drawn as NAND/NOR by DeMorgan on different sheets); U1 a resistor to +5V and B2 a capacitor to ground (one-shot timing). +5V A2, g
- Status: RESOLVED 2026-12-13: checked against M719-0-1; labels F1/K2/L2 from the print.

## M870  (1 slot, KW12B/C only: KW12-0-CLUB F25)

- PROVISIONAL block, added 2026-12-14 (tools/gen_m870.py). No module print; logic is drawn inside a dashed box on CLUB (enable flop, flag flop, interrupt-enable latch, skip and interrupt gates). Contacts as printed.

## M7600  (1 slots)
- Used: YADC:C36
- PROVISIONAL M7600 A-D control (single), built from its use on PDP-12 AD12-0-YADC (C36): no module schematic was found (older AD12s use an M760). One block: LOAD A-D IR strobe (J1), 5 us delay and 1 us pulser to YADC START (P1), A-D BUSY, HOLD, A-D PAUSE and FAST SAM flops, A-D RECYCLE L (A1, open collector, pull-up at M119 L03 V1). +5V A2, ground C2.
- Status: open

## M7601  (1 slots)
- Used: COL:D36
- PROVISIONAL M7601 colour scope control (VC12-C option), a chip-level card drawn on PDP-12 VC12-C-COL (D36). One block of its contacts: red/green colour flop E5 (loaded from AC 08/09 by RCL LD MSC 4), two one-shots E2/E6 (colour-change and red delay), SKL I SENSE (INS N EQ 06/07), COL BUSY gating and a discrete driver U1 -> B1 (COL RED L). +5V A2, -15V B2, ground C2/T1.
- Status: open

## M905  (2 slots)
- Used: SKH:P02, PA1:R16
- Cable connector (M905). PROVISIONAL: one passive gate per side-1 contact as drawn on PDP-12 EP12-0-SKH (slot P02, A1-V1; only R1 carries a signal there). Side-2 contacts D2-V2 added as requested gates (KF12-0-PA1, R16, where each side-1/side-2 pair is jumpered: A1-B1, C1-D1, ... U2-V2). Power not modelled. Verify against the M905 print.
- Status: open

