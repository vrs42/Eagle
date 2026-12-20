# PDP-12 Vol III transcription - open issues (76 sheets: EP12 processor + EM12 memory + MC12 memory extension + TC12 LINC tape), 2026-12-07

## Roll-up
- 76 sheets, 533 parts, 2860 gate placements, 2014 named nets. Every sheet: 0 errors, schcheck/geocheck clean.
- Sheets are merged in print order (PDF page order), each described as "<prefix> <title> (<drawing> rev <rev>)".
- Cross-check: no slot-type conflicts, no pin conflicts, no gate drawn twice. Merge: no library clashes.
- Logic signals with a driver: 1643 of 1777 (92%; was 1151 of 1280 before TC12).
- 134 nets have only logic inputs (driver not in the set, or a name mismatch).
- ERC: 5 multiple drivers (all known, below; the LTR wired-AND pair is now W512 + G916 open-collector),
  18 unconnected inputs, 0 missing pull-ups.

## Print issues (as printed, need a decision or another source)
- PRG CLEAR SKIPS H is driven on PRG (R02) and on SKH (K33, through the M905) - probably KF12 vs non-KF12 alternatives.
- RCA SET AC H: two L10 outputs tied together on RCA.
- MCT B FIELD (0)H, MCT B FIELD (1)H, MCT MEM BEGIN L: two identical gates in parallel (DEC's drive doubling) - ERC shows multiple drivers.
- B01: G624 on MCS (bits 8-11 inhibit resistors), G625 on MCT.
- MCT resistor-to-G228 pairing too dense to read: C01 U2/M1, D01 L2/E1/U2/M1, A03 F2 and the second B02 U2-F2 left unconnected.
  G624 A01 D2 is printed twice (X and Y source -15 resistors); only the X source connection is made.
- MCT regulator area: G826 FK2 line and pencilled 5K / 100 uF / 5.5 ohm parts not transcribed.
- J12 K2 is RES CLR LK-FL L (KF12 restore gating, not in the set); the 1969 set uses CST IO PRESET L.
- IOC "+3V K21U1 H" read as a transposed +3V K12U1 H.
- MXR: the DF flops are drawn upside down (SRF SET DF 0-2 L on the shared A1, the "1" side on F1/J2/M1); transcribed that way.
- MCT STROBE L and MCT MEM DONE L are wired-AND between MCT (E14/E15) and MXB (H11) - not ERC errors, listed by batchcheck.

## TC12 (LINC tape) print issues
- Resolved: LIP D16 F1, read as LIP TAPE CUT H, is LIP TAPE OUT H (the name RCB, RCD and IPC use).
- Resolved: B37 K2 is LTMR TAPE PRESET L as drawn on LTMR; LGP's LIP TAPE PRESET L is an equivalent buffer (B28 P2 vs B28 L1, both from LIP TAPE PRESET H).
- Resolved: E08 K2 (shared clear of P2/S1/V2) is CST IO PRESET L on both MCT and LCX; it is placed once, with MCT's E08 P2 gate.
- Resolved: +3V B22U2 H (W603 F16 V2 on LTR) comes from the B half of the LTRF M222 (AB22 BU2), placed on LTR.
- Resolved: LTRF bit 11 contacts printed AS1/AP2 are AS2/AP1. The M222 module schematic (M222B.sch) shares AS2 (TMA) and AP1 (TMA SET UP) between both bits; AS1 and AP2 are bit 10 inputs (MB data, MSC IN). All six LTR sheets match the module's contact use.
- Resolved (driver spelling): LTRF BC1 LTT TAPE FAIL DELAY H -> LTD TAPE FAIL DELAY H; LTRE BC1 LTS TTOK H -> LTD TTOK H;
  LTR F13 E2 LCS MARK (1)H -> LCX MARK (1)H; IPC L02 LCX TF 00-02 (1)H -> LCXF TF 00-02 (1)H; LGP B31 T2 PRA MB 02 (1)H -> PRB MB 02 (1)H;
  LRL/LWN LWN MARK WORD L -> LWN WORD MARK L (the A32 D1 driver).
- Resolved: LMU C26 L1 (faint) confirmed by the older print.
- Resolved: LTM B38 F1, printed LTM SIMULATE TP? L, is TP3 - LTT uses it as the maintenance trigger of the TP3 timer (C18 R1).
- Resolved: LTC cable labels UNIT 1-8 taken as LTC UNIT n H. LTRA A16 P1 printed LIN RCG H with pencilled "RDG ?" (taken as LIN RDG H); LTRB A16 E2 LTRF EN INSTR H with pencilled "LTM ?" (taken as LTM EN INSTR H).
- LWN MARK WRITE H (LTRC AB19 AM2, ANDed with LTM EN STATUS 1 H onto TAPE BUS 04 - a status bit, so H fits) vs LWN MARK WRITE L
  (LWN A34 L1, an AND-OR-invert; its only load is LTR F13 K2 -> LTR MARK WRITE -3 H). Nothing in the set makes the H.
  Left as printed. Check the TC12 status-word definition (bit 4) to tell a missing inverter from a drafting slip.
- Resolved: LCXF E22 J2 inputs, printed -LRE EN DF L / -LRE EN IF L, are LRE EN TDF H / LRE EN TIF H (LRE A26 F1/K1).
- Not a misspelling: LTC WRITE ON H is the tape-unit write-enable line arriving on the W023 cable (E05 L2), converted by W603 F16 R2
  to LTC WRITE EN L and inverted to LTC WRITE EN H. It shows as undriven only because the cable is passive.
- LTP8 ... and LPT8 ... signals (TAPE SEL, WORD, BM, LD TAC, SET 8 MTN...) come from the PDP-8 mode tape sheets, not in the set.
- M222 BN2 is bare on LTRA and LTRB (that gate's BM2 is grounded); left unconnected, as printed.
- Resolved: LTRB BE1 and LTRE BM1 carry a GND symbol drawn on its side; tied to GND.
- LTR HEAD signals and LTR T READ -3 L are the head connections (analog side). The CHAN L read outputs are now driven (G882 U2).

## Probable name mismatches (input-only nets whose source sheet is in the set)
- RCC EN-AC H (PRA-PRF adders) vs RCC EN -AC H (RCA K28): one spelling is wrong; neither is driven.
- CSI (FILLS+EX)MFTS0 L (RCB) and CST (FILLS+EX) MFTS0 L (CPS) vs CSI's CSI (FILLS+EX) MFTS0 L/H.
- MXF EA2 H (MCT E08) vs MXF EA 2 H / MXF EA 2 L, which MXF now drives.
- CSI (FILLS+EX)MFTS0 H (MXF L10 P2, printed -CSI (FILLS+EX)MFTS0 L) is another spelling of CSI's (FILLS+EX) MFTS0.
- CON ADV (0)/(1)H, CON CLOCK PULSE H/L, CON ENAB 5 L and CON AFI REQ OK L (MXR) come from a CON sheet not in the set.
- PRA/PRB/PRC/PRE/PRF AC EQ MB n-m H (K35 on SKH?) and PRF ADDR MATCH 10-11 H: no PR sheet drives these names.
- PRA ADDER 02 L, PRB ADDER 01/04 L, PRC ADDER 06 L (shift-in of the M221s): check the neighbour sheets' adder names.
- PRE MB 05 (1)H (J24): bit 05 is on PRC - probably PRC MB 05 (1)H.
- PRG EN AC TO MQ L, PRG EN MB H(1)H, PRG LD AC L, PRG LD PC L, PRG MQ LD L: not driven by PRG as named.
- CPR EN RUN H (L38), INS N-2 H (K22), RCD EN 1 TRAP (1)H (K16), RCS (SRO+OPR) SH R L (H28), RCC J24 E1 L (P33).
- TTI IN STOP 2 (0)H, TTI KEYBOARD SELECT H, TTO TPR FLG (0)H, TTO TT INT REQ L.

## Unconnected inputs (mostly bare stubs on the prints)
- F17 D2 X (R303 on CST), H24 K2, J10 K1, J13 T2, J27 R1, K12 L1/S1 (CPR), M06 BP2 (W076 on TTO),
  L24 V2 U2 (MXF, drawn with no signal), M32 M1 R2 (MXR, an M169 enable with no signal).
- Resolved: MXR's SRF inputs (IB 00-02 L, SET DF 0-2 L, CLR DF 00-02 L) match SRF's outputs by name and polarity.
- Resolved: MXB M720 H11 strobe output is E2 (module schematic); the print's F2 is an E missing its bottom stroke.
- Resolved: MXR M32 H1, printed MXR SF 01 (1)H, is a misprint for MXR SF 00 (1)H (IB 00-02 restore from SF 00-02).
- Resolved: MXF IF EN (1)H (L27 P2) has no loads; that is expected, since the (1)L side (now (0)H) drives L10 R2 -> MXF EN IF ADD H.
- Resolved: MXR M32 C1, printed MXF EN IF SW H (not drawn on MXF), is tied to MXF EN IF ADD H (L10 S2).
- Resolved: MXR's MXF 0-IF-IB-0-2 L and SRF's MXF 0-IF-IB-DF 02 L now use MXF's spellings, MXF 0-IF-IB L and MXF 0-IF-IB-DF0-2 L.
- Resolved: the MXR pull-ups on SF 00-02 (0)H are deliberate (they help rise time on the totem-pole outputs).
- Resolved: MXF's M112, printed in C10 (MXY's G221 slot), is placed in L10 S2 per the older module locators.
- Resolved: the MPG L27 P2 stub is gone; MXF carries the flop (MXF IF EN).

## Library (dec-m) items
- M222 is now a real deviceset built from the module schematic (M222B.sch); LTRA-LTRF use its functional gates.
- Checked against the module schematics (so-much-stuff.com) and no longer provisional: M212, M221, M169, M127 (U1 pull-up removed),
  M901, G853, G882 (now a read amplifier and a write driver), G916 (E2, J2, N2 added; F2/H2/J2 wired-OR), W520 (now three comparators), W512 (outputs oc).
  Also confirmed: M304, W603, R303. Still provisional: M905 (no schematic on the site), -30V and -6V supply symbols.
- M706: AP1 (MP1), BL2 (NL2) and BP1 added as requested gates. W076 has no J pin (on the module J1/J2 are cable jacks, not edge contacts).
- Duplicate connects (x3) in M660, W512, M452, W076, W021.
- Stand-ins by value: CD06 (EM12) and CD13 (MC12) = G610 valued G611; B01 (MCT) = G624 valued G625.

## Sheets not in this set that drive the remaining input-only nets
- KF12 option (RES, PUSH, PTRS, MUX, CON ...), KE12 EAE (EAEC, EAES, EAET),
  DP12 (DTTI), KT12 (TSS), AD12 (YAD), LTP8/LPT8. (MC12 and TC12 are now in the set.)

## 2026-12-08 update — module redraws + TC12-F
- M127, M169, M212, M221 redrawn DEC-style (per-bit / per-section gates, shared contacts shown as "(shared)" text); no longer provisional. Gate names changed for M169 (K1/V2 symbols), M212 (bit symbols), M221 (HD1/HV2/HA1/JS2/JU2 composite gates; JT2/JV2/HH2/HK2 gone) — in existing drawings delete old instances before UPDATE.
- TC12-F-LTP8 (PDF p.232) transcribed: b10/TC12-F-LTP8.txt.
- Driver spelling applied: LRL A25 K1 "LTP8 WORD L" -> "LTP8 TAPE WORD L"; SKL "LPT8 WORD H" -> "LTP8 TAPE WORD H", "LPT8 BLOCK (1)H" -> "LTP8 BLOCK (1)H".
- LWN/LIP gates moved to clear the larger M212 symbol (two pre-existing wire touches fixed).
- Roll-up: 77 sheets, 538 parts, 2856 gates, 2039 nets; 1678/1802 logic signals driven (93%); ERC 5 multiple drivers (unchanged), 18 unconnected inputs, 0 missing pull-ups.
- Still open: LWN MARK WRITE H origin, LTRA/LTRB BN2, M905/-30V/-6V provisional, M706 G$3 pin directions, W076 (left alone).
- Remaining Vol III sections: VC12, KF12, KE12, XY12, DP12, KW12, AD12.

## 2026-12-08 (later) — KF12 (pages 166-177)
- KF12 transcribed: CON, IO1, MAIN, MUX, MUX1, MUX2, PA1, PA2, PTRS, PUSH, RES, SSB (b11/, see b11/PROGRESS.md).
- New library parts: M205, M238 (verified), M734 (data sheet), M107 and M192 (provisional, from the prints); M905 side 2 requested gates.
- RESOLVED: MUX gate printed "M133 P33" C1 is in P32 C1 - the module locator lists two MUX gates in P32 and none in P33, so the MUX print label is a drafting error (PRG keeps P33 C1).
- RESOLVED: RES inverter for RES MB TO IB DF UF H is P08 V2 - the module locator lists RES in P08.
- OPEN: IOB P37 U2 uses MUX KF12 BRK REQ L; KF12-0-MUX drives MUX KF12 BRK REQ H (R31 J2).
- OPEN: RES SET 8 MODE L / RES SET L MODE L are driven by CPR (K13 H2, L09 F2) and RES (P04 T2, P38 N2): wired on the CPR print with totem-pole gates.
- OPEN: R34 M207 is a single generic gate in dec-m; with flops used on two sheets both placements carry all pins. A per-flop M207 (like M216) would be cleaner - left alone since existing drawings use G$1.
- IOO WC OVERFLOW, TSS UF, MCT PWR CLR come from sheets outside the set.
- Remaining Vol III sections: VC12 (~149-162), KE12 (~187-194), XY12/KT12 (~195-200), DP12 (~201-211), KW12 (~212-230), AD12/AM12 (~233-253).

## 2026-12-08 (late) — M207X and KT12
- M207X added (one J-K gate per flop, like M206X; M207 untouched). KF12 R34 uses it, so CON and MUX each place only their own flops.
- KT12-0-TSS (time sharing option, PDF p.200) transcribed in b12/: drives TSS UF, TSS SUF, TSS INT RQST L, INT SKIP BUS L, resolving the TSS loads on CPR, INS, RCD, SSB and PA1.
- RESOLVED (locator): RES inverter is P08 V2; MUX PRI 0 gate is P32 C1.
- OPEN: IOB P37 U2 uses MUX KF12 BRK REQ L; KF12-0-MUX drives MUX KF12 BRK REQ H.
- XY12 (p.196, PCL plotter control) is one M704 quad module drawn as internal gates: needs an M704 library part first.
- Remaining Vol III: XY12, DM12 (~184-185), KE12 (~188-194), VC12, DP12, KW12, AD12/AM12.
- Roll-up: 90 sheets, 599 parts, 3224 gate placements, 2317 named nets; 1991 of 2081 logic signals driven (96%).
- XY12-0-PCL (p.196) transcribed in b13/ with the existing dec-m M704 block (MN05); W025 N04 cable. PCL INT RQST BUS L (the M704 driver name) now also on PA1 (was PCL INT RQST L) and IOB (was PCL INT REQ L).
- MUX KF12 BRK REQ L on IOB left open (no good answer yet).

## 2026-12-08 (evening) — VC12 (pages 152-156)
- VC12 transcribed in b14/: DSC (display control), DSX (horizontal D-A), DSY (vertical D-A), DSI (display int reg), C-COL (colour control, VC12-C option).
- New library parts, all block parts built from the prints: M711 (C/D37), A615 (E/F37, E/F36), M7601 (D36), all provisional; W681 partial (from W681A.sch).
- DSC start gate printed "M127 E22": E22 is M121 elsewhere and its V2 AND-NOR section is the function drawn, so M121 E22 V2 is used.
- DSX/DSY +3V drawn without a source: tied to +3V B35U1 H (B35 M117 pull-ups placed on DSI).
- Driver spelling: DSX "DSC SHIFT H" -> "DSC SHFT H"; "DSC INTIALIZE L" -> "DSC INITIALIZE L".
- Scope cable: W028 F38/F39 placed (drawn in parallel); the G783 alternative is in a note only.
- COL: the option's backplane wire list (adds/deletes) is not applied; COL outputs carry COL names, and its CHAN-flop contacts (F36 S2/T2/V2) are placed on DSY.
- OPEN: +15V HQ, -15V HQ, HQ GND 36/37 come from the AD12 HQ supply (AD12-0-YAD), not yet transcribed.
- Roll-up: 96 sheets, 627 parts, 3299 gate placements, 2395 named nets; 2069 of 2160 logic signals driven (96%); ERC 7 multiple drivers (unchanged).
- Remaining Vol III: DM12 (~184-185), KE12 (~188-194), DP12 (~201-211), KW12 (~212-230), AD12/AM12 (~233-253).

## 2026-12-08 (morning) — AD12 (pages 233-237)
- AD12 transcribed in b15/: YAD (A-D converter), YADA (channels 10-17), YADB (channels 20-37), YADC (A-D control). The rest of the AD12/AM12 section (pp. 238-258) is specifications, parts lists and panel/relay-panel assembly and wiring drawings (7005964 analog panel, 7006046 analog ext panel, 7005963 relay panel): not logic, not transcribed.
- New library parts, all block parts built from the prints and provisional: A131, A214, A215, A404, A811, M7600; G783 cable connector (plain PIN gates).
- Slots C31 (M216), D29 (M113) and L03 (M119) are shared with TC12-0-LIP, TC12-F-LTP8 and EP12-0-CYI; gates do not overlap.
- Decode: A131 contacts B1/F1 = IR 11 (1)/(0), D1/E1 = IR 10 (1)/(0), C1/A1 = IR 09 (1)/(0), read from the channel decode pattern; H1 is the group enable (YADC N EQ nn L from M113 D29).
- YADB E26 printed "A216": A214 used. YADC "RCL LOAD MSC 04 H" -> RCL LOAD MSC 4 H; "YAD AL 05" -> YAD AD 05.
- IPC L02 A1 printed "YADC AD 02 (1)H": YADC has no bit-2 inverter, so the driver YAD AD 02 (1)H is used.
- G783 side-2 guard lines (T2-S2, P2-M2, K2-H2, E2-D2) and the W023 E35 panel 120 VAC contacts are not placed (notes on the sheets).
- OPEN: CLR EXT A-D START H, CLR MODE 00 (1)H, CLC CLOCK PRESET H come from KW12 (not yet transcribed). +15V REG, -15V REG, HQ GND, and the VC12 HQ supplies are undriven power nets. AN CHAN nn HI/LO are external inputs.
- Roll-up: 100 sheets, 664 parts, 3446 gate placements, 2528 named nets; 2149 of 2244 logic signals driven (96%); ERC 7 multiple drivers (unchanged).
- Remaining Vol III: DM12 (~184-185), KE12 (~188-194), DP12 (~201-211), KW12 (~212-230).

## 2026-12-08 (late morning) — KW12 (pages 213-221)
- KW12 transcribed in b16/: CLC, CLEA, CLEB, CLEC, CLIO, CLKA, CLKB, CLR, CLTB. Page 222 (D-CS-7006335 clock control panel circuit) and 223-230 (panel assembly, parts lists, spec) are not logic and are not transcribed.
- New provisional library parts: M719 (sectioned: channel, decade counter, amps, gates, R, C), M217 (bit A-D + control), M503 (ST/PA/REF/HQ), M405.
- Shared slots check clean: D29 (M113, with AD12 and TC12), D24, D23, F19 (M216, shared resets A1/K2 placed once), D26 M623, C27 M115.
- M623 D26: the third input of each section taken as the common enable (pattern of the drawn sections); the N2 section's second driver (CLR LOAD CNT H) is placed on CLIO.
- Spelling/driver fixes: IOB P07 R1 "CLIO INT REQ L" -> CLIO INT RQST L; YADC "CLR MODE 00 (1)H" -> CLR MODE 0 (1)H; CLIO "PRF AC 05" -> PRC AC 05; CLIO "CLC LD CONTROL 2 H" -> CLC LD CTRL 2 H; CLR "-CLTB ... HERTZ H" -> the CLTB L outputs, "FRA AC 00" -> PRA AC 00, "CLR CLOCK PRESET L" -> CLC CLOCK PRESET L; CLEA "CLEA EVENT 3" flop = CLEA EVENT 1.
- Judgement calls: CLR A10 E1 output drawn at the 0 side (named CLR COUNT SYNC (0)H); CLTB decade B1 tied to the one-shot L output; M503 HQ supply polarity per CLEB/CLEC (CLEA prints E2/D2 swapped); CLEA..C cable contacts named CLEx EXT IN HI/LO/THR.
- AD12's KW12 inputs (CLR EXT A-D START H, CLR MODE 0 (1)H, CLC CLOCK PRESET H) are now driven.
- Roll-up: 109 sheets, 703 parts, 3596 gate placements, 2681 named nets; 2296 of 2388 logic signals driven (96%); ERC 7 multiple drivers (unchanged); D26 E2 unconnected as printed.
- Remaining Vol III: DM12 (~184-185), KE12 (~188-194), DP12 (~201-211). KP12 power fail (p.210) also not yet done.

## 2026-12-08 (morning, cont.) — DP12 (pages 201-207)
- DP12 transcribed in b17/: DTTC (dataphone clock), DTTI (teletype receiver, M706 M09/N09), DTTO (teletype transmitter, M707 M10/N10). Pages 201/205 are the DP12-A/-B drawing lists; 206-207 are cable/connector assemblies (not logic).
- DTTI/DTTO are the TTI/TTO circuits; placed with the same M706/M707 contact assignments under DTTI/DTTO names, with the print's differences: device codes, +3V M08V1 H pull-ups, clock inputs from DTTC, N03 (W076) serial in / reader run / magnet driver, and pull-ups L13 U1 (DTTI SKIP L), L13 V1 (DTTO SKIP L), L21 V1 (DTTI TT AC CLEAR L), K22 U1 (DTTI TT INT L).
- DTTC: the crystal-clock configuration (M405 N11 + M216 N12 divider, DP12-B) is placed; the DP12-A G718 jumper card in N11 is noted only. The standard N12 L2-M1 wiring is placed (the 10K-100K baud rewire is noted).
- DTTO NJ1 "+3V NJ1 H" is named +3V N10 J1 H to keep it apart from TTO's net of the same printed name. DTTI NR2 uses the typed "DTTI IN STOP 2 (1)L" (default; the pencilled STOP 1 is a local change).
- IOB's "DTTI TT AC CLEAR L" is now driven.
- Same open item as TTI: M706 G$3 pin directions (KEYBOARD SELECT, IN STOP report as undriven).
- Roll-up: 112 sheets; ERC 7 multiple drivers (unchanged).
- Remaining Vol III: DM12 (~184-185), KE12 (~191-194), KP12 power fail (p.210).

## 2026-12-08 (late morning) — KE12, DM12, KP12; index and locator. Vol III logic complete.
- KE12 in b18/: EAEC (EAE control), EAES (step counter & MQ control), EAET (EAE timing). Page 192 (KE12-0-EAED, M906 K27 disable terminator, inserted only without KE12) is not placed.
- DM12 in b19/: MUX3 (device 1) and MUX4 (device 2), the KF12-0-MUX2 circuit with M623 R23/R24 and R26/R27, M906 R25/R28, and R22 J1/L1/M1/P1 and S1/D2/E2/H2 pull-ups. MUX3's ADD ACC pull-up is printed R26 L1 (R26 is an M623); R25 L1 is used.
- KP12 in b20/: PWF (power fail / restart), M703 F03 by contact, M111 A35 L2, M113 J25 U1 pull-up. Its printed "M113 B16 U1" pull-up on PWF PWR LOW (0)H conflicts with TC12 LTRA/LTRB's +3V B16U1 H and is not placed (OPEN).
- KE12 slips: EAET DIVIDE STOP gate printed L35 (all L35 used) -> L36 F2; EAE ON input printed "M23" -> M33 F2; EAES SC 04 flop is in M216 J29 S1. RCS loads respelled to the KE12 drivers (EAEC R SH EN L, EAEC AC TO MQ EN L, EAES EA MQ SH L 1 L); IPC "PWF POWER LOW (0)H" -> PWF PWR LOW (0)H.
- RESOLVED: KF12-0-MUX2 R19 S2 -> IOC WC OVERFLOW (0)H (owner).
- DTTI NR2 back to the typed DTTI IN STOP 2 (1)L (default; the pencilled STOP 1 is a local change).
- The master now starts with a cover index (sheet 1: master sheet number, drawing, rev, title, Vol III PDF page) and a module locator (sheets 2-3: slot, module, master sheet numbers). Logic sheets are 4-121. Built by tools/add_index.py after merge.py.
- Roll-up: 118 logic sheets (+3 index), 749 parts, 3810 gate placements, 2788 named nets; 2407 of 2459 logic signals driven (98%); ERC 7 multiple drivers (unchanged).

## 2026-12-08 (noon) — ERC pass and backplane placement
- Library pin directions (logged in dec-m-CHANGES.txt): M706X AL2/BR2 -> out; analog supply contacts of A131/A214/A215/A404/A811/A615/M503 -> pas; M711 AD2/AE2 -> pas.
- Driver-spelling fixes (noted on each sheet): CSI (FILLS+EX) MFTS0 H/L family (RCB, MXF, CPS, CST), CSI (KEY STEP EX*MFTS0) L (CST), MXF EA 2 H (MCT), PRF ADDRESS MATCH 10-11 H (CPR), PRG LOAD AC/LOAD PC/MQ LOAD L (RCL), RCC EN -AC H (RCC driver was read "=AC"; PRA-PRF, FLK), RCS (SRO+OPR) SHIFT R L (RCS), RCD EN T TRAP (1)H (PMA), MUX1 API ADD ACC/BREAK (1)H (PRG), PRC MB 05 (1)H (RCS), TTO TT INT L (IOB), RES CLEAR LK FL L (FLE, FLK, RCD), PUSH IB TO IF L (SRF), MCT POWER CLEAR L (CST, IPC, RES).
- CST K32 M700 renamed KL32 (the quad CPTP calls KL32).
- Result: ERC only-input nets 51 -> 24; 99% of logic signals driven.
- Remaining only-input nets, needing a judgement or the prints: PRx AC EQ MB n-m H on SKL vs PRx AC-EQ MB n-m L from the PR boards (polarity differs); RES MB TO AC MD FL L / MD LK L (PRG) vs RES MB TO AC MD FL LK L; MUX PRI API (1)H; IOO WC OVERFLOW (1)H (MUX2); IOO BMB 09 (0)H; PRA/PRB/PRC ADDER single loads; CPR EN RUN H; INS N-2 H; PRG EN AC TO MQ L; PRG EN MB H(1)H; RCC J24 E1 L; RCC J28 R2 TIE; M906 P28 D1; LWN MARK WRITE H; MUX KF12 BRK REQ L (left as decided).
- Backplane: merge/PDP12-backplane.scr (tools/backplane_scr.py). Generate the board from PDP12-master.sch, then run the script. Rows A,B,C,D,E,F,H,J,K,L,M,N,P,R top to bottom, 2.75" apart; slots 0.5" apart, 40 at the left. 484 placed; P07X parked to the right.  (P07X since resolved: it is M121 P09 E1/L1/S1, per the owner.)
- RESOLVED: AB02 on TC12-0-LTR is a connector in the TU55 transport (the locator, p.98, has B02 = G624). The part is renamed TU55-AB02 and parked beside the backplane by the board script.
- Backplane update: A/B of a pair 2.75" apart, pairs abutting (pair pitch 2.75" + 2.625" H807 body). The 48 unused positions of rows A..R x 01..40 are EMPTY (dec-m) parts, listed on sheet 1, so the board script places blank slots as well (532 placed).
- Backplane fix: quads are recognised by their -2 package, not only by a two-row name. H15-H20 (M221, H/J), M06/M07 (M706/M707, M/N) and N04 (W025, M/N; named by its lower row) now span their row pair; the EMPTY list drops J15-J20, N06, N07, M04 (39 empty). All 560 positions are filled once, except AB02/B02 (OPEN).
- Sheet 1 now carries supply2 VCC, GND and -15V symbols (SUPPLY_IDX_1..3), so the EMPTY parts' implicit power pins (A2 VCC, C2 GND, B2 -15V) join those nets on the board.
- CST L38 A1 "-CPR EN RUN L" -> CPR ENABLE RUN H (owner).
- CPS K22 E1 "INS N-2 H" -> INS N EQ 02 H; SRF P09 P1 (faded) -> PRE MB 09 (0)H (owner).
- PRG R02 E1 D1 -> CON ENAB 5 L (tied to C1, owner).
- RESOLVED: IOB P37 U2 -> MUX KF12 BRK REQ H (owner; P37 V2 inverts it into R30 S1).
- RESOLVED (owner): KF12 MUX R07 B1 output -> MUX PRI API (1)H (SSB P03 J1/H2 follow); SKL K35 inputs -> PRx AC-EQ MB n-m L from the PR boards. ERC only-input nets now 11.
- RESOLVED (owner): PRA AL2, PRB AB1/AL2, PRC AL2 shift inputs -> the neighbouring board's ADDER L outputs.
- RESOLVED (owner): RCB J26 N1 "PRG EN MB H(1)H" -> PRG EN MB H.
- RESOLVED (owner): PRG P33 J1 -> RCC TS3 JMPS+INTER L. RCC J28 R2/S2 are unused AND inputs tied together (net RCC J28 UNUSED R2-S2); its ERC only-input entry is expected.
- RESOLVED (owner): PRG RES MB TO AC MD LK L / MD FL L -> RES MB TO AC MD FL LK L.
- Expected ERC multiple drivers (owner): MCT B FIELD (0)H / (1)H (M617 B10 paralleled pairs), MCT MEM BEGIN L (M111 D21 K1/P1), RCA SET AC H (M112 L10 N1/N2). Remaining real multiple drivers: RES SET 8 MODE L (CPR K13 vs KF12 RES P04), RES SET L MODE L (CPR L09 vs KF12 RES P38).
- RESOLVED (owner): SKH K33 S2 drives M905 P02 P1 (net SKH CLEAR SKIPS OUT H, no printed name); P02 R1 brings PRG CLEAR SKIPS H (PRG R02 E1) in to J27 S1.

## 2026-12-08 — CPR K12 RES SET inputs (user reading)
- The print labels inputs above the net and outputs below. So RES SET 8 MODE L and RES SET L MODE L from KF12 RES enter at K12 P1 and K12 J1. These were bare stubs before.
- K13 H2 -> K12 N1 and L09 F2 -> K12 H1 are unnamed nets on the print. They are now the local nets $K12_N1 and $K12_H1.
- ERC: multiple drivers 6 -> 4, all four of them the confirmed same-value pairs. Unconnected inputs 36 -> 34.

## 2026-12-12 — folded in the user's PDP12-vrs.sch / dec-m.lbr / vrs.txt
- Library: adopted the user's dec-m.lbr (M706X AL2/BR2 back to inputs; G882-READ, M107-DEC and M734 cosmetic). See dec-m-CHANGES.txt.
- TTI M06 / DTTI MN09: AL2 = IOC IOP 4 H; BV2 = (D)TTI IN STOP 2 (0)H.
- LTRC AB19 AM2 = LWN MARK WRITE L (driver A34 L1, shared with LTR F13 K2; observed on a real machine). LWN MARK WRITE H is gone.
- RCS K23 D2 = RES MB TO AC MD FL LK L (KF12 R40 N1; observed on real machines). PRG EN AC TO MQ L is gone.
- LCS B29 T2 R2 = $B16_N2 (tied with S2).
- LIP C23 L1: F1/H1 from C16 F2; J1 LTS TTS 01 (1)H; K1 LCX NO PAUSE (0)H.
- MXF L24 V2: R2/S2 from M27 F2; T2 MPG SAVE FIELD LOAD L; U2 MPG LINC SET DF L.
- RCB J27 R1: B1 CST MFTS0 H; C1/D1 CST STEP EXAM (0)H.
- FLE J13 T2 H2 = +3V L12V1 H.
- VCC: CLC D27 K2/L2, D28 B1; CST N25 B1; DTTC N25 K1/K2.
- ERC now: multiple drivers 4 (the confirmed same-value pairs); only-input nets 1 (the J28 tie); unconnected inputs 29; single-pin nets 272.
- tools/schdiff.py: a connectivity diff of two masters (used to check this against PDP12-vrs.sch).
- OPEN: "J13 B1 -> +3V L12V1 H" (FLK J13 R1 B1 is printed -RCS MUL COM AC TO MQ H) and "K22 V2 / L21 S1 P2 same net" (no L21 S1 P2 found). Not applied.

## 2026-12-12 — Eagle ERC approvals carried between builds
- Eagle's approval "hashes" are plain text: code,sheet,x,y,names. Codes: 106 only one pin, 114 pin of an unplaced gate, 202 unconnected input, 206 multiple drivers, 209 only input pins.
- tools/approvals.py extract <eagle-saved.sch> merge/approvals.tsv: records what each approval points at (sheet name, part, gate, instance position). Replaces the set: the Eagle-saved file is authoritative.
- tools/approvals.py apply: re-anchors each approval on a new master. The sheet is found by name, so renumbering is fine; a moved gate shifts the coordinate. Approvals whose item is gone, or whose condition no longer holds, are dropped and listed in merge/approvals-report.txt.
- tools/erc.py: approved items are counted, not listed. It now matches Eagle's list (apart from 114 and supply-pin warnings, which erc.py doesn't check).
- tools/rollup.sh: the whole roll-up in one script.
- From PDP12-vrs.sch: 474 approvals; 473 carried; 1 dropped (FLE J13 T2 IN1D, now on +3V L12V1 H).
- Left unapproved: unconnected D36 D1, M06 BP2, MN09 BP2; single-pin IO1 IOT SET LEV H, TTI SHIFT L.

## 2026-12-12 — M706 BK2 dropped; lint pass
- dec-m M706: output pin BK2 removed (only the prototype M706 drives it). TTI M06 and DTTI MN09 no longer carry TTI/DTTI SHIFT L. See dec-m-CHANGES.txt.
- tools/lint.py (report: merge/lint-report.txt) flags the patterns that turned out to be misreads:
  - NC inputs, ranked A (another input of the gate is a $local net: the bracket/tied-pair signature), B (last input), C (other).
  - Nets named like +5V ties that should be VCC.
  - Tagged (noted) and (approved). A NOTE does not lower the rank: the five bracket misreads all had NOTEs explaining them away.
  - Run on the pre-fix sources, it puts every bracket misread at rank A and flags all five +5V names.
- Now: no rank A; all rank B/C items are approved in Eagle except D36 D1 (VC12 COL) and M06/MN09 BP2.
- OPEN: VC12 COL D36 D1. The print shows it tied to "+3V" labelled A34 N1, but A34 is TC12's M121, whose N1 is a gate input, not a pull-up.
- TODO: label/gate overlap cleanup: 89 overlaps on 33 sheets, worst MXB and MPG (11 each), MXF (7) and CST (6). merge/overlap-report.txt lists them.

## 2026-12-12 (late) — DTTC N25 K1; MPG close-but-unconnected
- DTTC N25 J1 K1 (the M304's OUTN output) is open again; only K2 is VCC (user).
- MPG K33 V2 -> L21 S2 P2 (MPG START CLEAR L): the two stubs were separate segments meeting end to end at the label point, which Eagle reports as close-but-unconnected. The user had joined them with a junction.
- bs2eagle.py now merges segments of one net whose wires share an end point (join_touching). The label stays where the stubs meet. This was the only case in the master; no other sheet's drawing changed (checked by comparing every sheet's instances, wires, labels and junctions).

## TODO (user, 2026-12-12) — library: expose hidden internal logic
- Some dec-m parts hide key internal logic but bring an intermediate output out on a pin. That gives an "only one pin on net" warning on the intermediate output and hides the logic. The user added stubs and text labels on the gates where the internal connection is used; wants a clearer treatment in the library. Raise this again when we next work on the library.

## VC12 COL D36 D1 — direction settled, source open
- The print shows D1 going to E2 pin 3 inside the card: one input of the AND trigger gate of a 74121-style one-shot (pin 4 is tied to +3.5 V on the card). D1 is an input; the dec-m M7601 already has it as one.
- Outside the card the print ties it to "+3V A34 N1" (lettering clear; the 3 is overwritten). A34 is TC12's M121, and A34 N1 carries LCX MARK (0)H (LWN A34 S1). It isn't a +3V source. A34's real pull-ups are U1 (+3V A34U1 H, used on LWN) and V1 (+3V A34V1 H, LCS/LIN).
- RESOLVED 2026-12-13: D36 D1 = +3V A34U1 H (user; VCC would serve equally). A1/D2 stay open; the outputs they feed are unused (user confirmed).

## 2026-12-13 — new ERC category: NO OUTPUT USED
- tools/erc.py lists every placed gate none of whose outputs reaches a pin outside the gate (user request: either the gate shouldn't be placed, or a load was missed). Gates accepted on purpose go in merge/unused-ok.txt ("PART GATE reason") and are counted, not listed.
- Accepted: KF12 CON R34 E1 (placed only to carry the shared clear A1); M706 BL2 on TTI/DTTI (drawn with no connection).
- Open (46):
  - 42 M222 register bits on LTRA-LTRF (AB17-AB22: TMA, TMA SETUP, TB, RWB (1)H). They feed the M222's internal tape-bus gating, so they belong with the library item on hidden internal logic.
  - LWN A38 D1 (M212 stage, both outputs open).
  - IO1: P08 K1 (IO1 IOT SET LEV H), PR12 AD1 (IO1 DEV 77 H), PR13 AA1 (IO1 EN WORD A/B/C H). No loads anywhere in the transcription, not even near-miss names.
- 2026-12-13: LWN A38 D1 accepted (unused-ok.txt): the print draws five stages (WIND SHADE, WIND 00-03); D1 is dec-m's bit-0 gate, placed only for the shared controls.
- M706 BL2 is the READER RUN flop's 1 output (print NL2, an unlabelled stub); it's already a request gate. The reader drive itself leaves on AU2 (TTI READER ENABLE / DTTI B READER RUN H), so BL2 is an internal output brought to a pin: the same pattern as the library hidden-logic item.
- 2026-12-13: IO1 PR13 AA1 accepted: IO1 EN WORD A/B/C H are the M734's internal WORD A/B/C enables brought out to pins (user). Same library hidden-logic pattern.
- 2026-12-13: IO1 PR12 AD1 accepted: the print draws IO1 DEV 77 H (PD1) into the M107 decoder box, i.e. the decoder enable (the user's ENA/BD1 label on M107-DEC).
- OPEN: IO1 P08 K1, IO1 IOT SET LEV H. It's in the dashed box at the top right of the IO1 print, with RFLD / R STACK / RVECTR (those three feed the M734 selects). No load on any KF12 sheet or elsewhere in Vol III, under any spelling.
- 2026-12-13: IO1 P08 K1 accepted. The set-level IOT (device 77, IOP 2) reaches the PA2 present-level register through IO1 IOT 2 L directly (PA2 P38 H2, checked on the print). IO1 IOT SET LEV H is a spare inverted copy with no load in Vol III.
- NO OUTPUT USED now lists only the 42 M222 register bits (library hidden-logic item).
- PENDING: a colleague of the user is checking whether P08 K1 is bare on real hardware. If something is wired there, its load is missing from the transcription; take it out of unused-ok.txt.
- 2026-12-13: M706 BP2 fixed on TTI and DTTI. On both prints NT2 (the CLOCK SCALE 2 1-output) runs past NP2 into the IN STOP 1 clock, so BP2 = (D)TTI CLOCK SCALE 2 (1)H, the same as BU1. It had been transcribed NC: a missed wire. Library: BU1 and BP2 both carry the text CLOCK_SCALE; BP2 could say IN STOP CLOCK (library pass).
- ERC: no unapproved unconnected inputs left. The only remaining item is the single-pin IO1 IOT SET LEV H (P08 K1, pending the hardware check).

## 2026-12-13 — MCT supply warnings (Eagle, sheet 48)
- The user confirmed the G805 busses A[EFHJKLMN]2 together. The print's "E2 - MCT NEG CLAMP H" contact is on the G805 box (AE2), not on B01, so MCT NEG CLAMP H is the -30V bus (the "-n" taps that MCS/MXI already call -30V). Renamed to -30V on MCT, MCX, MCY, MXX and MXY (the G228 X/Y drivers' V2), with notes.
- MCT B01 E (G625 capacitor) is now H2 -6V, E2 GND, like B02 E. It had E2 = NEG CLAMP and H2 open.
- G805 EF01 (AE2 -30V, BM2 -6V, BC2 GND) and G826 EF02 (BM2 -6V, BV2 -30V) are dec-m *supply* pins, which Eagle doesn't connect by name; now wired explicitly. EF01 moved down to clear the B01 D label.
- Library cosmetic: the '-6V' label at the G805's BM2 overlaps its own symbol body.
- tools/erc.py doesn't check supply pins; Eagle does. Worth adding.

## 2026-12-13 — M222 as one symbol (provisional item 1 resolved)
- dec-m: one-symbol M222 (all internal logic drawn, from M222B.sch); the old separate-gate part is now M222X. See dec-m-CHANGES.txt. Design iterated with the user: prototype v1 to v4 in proto/.
- LTRA-LTRF: the 15 AB17-AB22 gate lines merged into one `GATE ABxx M` line (no conflicting assignments); SCALE 1.2 -> 2.0 (D size) to fit the 683 mm symbol; other gates keep their print positions (all below it).
- LTRB/LTRD/LTRF: the unnamed C26 -> AV1 RWB serial-input wire can't be drawn into the big symbol, so it's named: LTRB RWB 03 / LTRD RWB 07 / LTRF RWB 11 SERIAL IN H (noted on each sheet).
- Checks: all 7 LTR sheets build with 0 errors, 0 label overlaps, 0 schcheck problems; pad-level connectivity identical to before (apart from those three names).
- New tooling checks for symbols: pin inner end on its line, connection point clear of every symbol line, first stub clear of bodies (/tmp/pincheck.py; to fold into lint).
- ERC: NO OUTPUT USED is now 0 (the 42 M222 register bits are gone). 54 Eagle approvals referenced the old M222 gate names and were dropped. 53 single-pin nets and 2 unconnected inputs (BN2, the INSTR enable, on LTRA/LTRB) need re-approving in Eagle.

## TODO (user, 2026-12-13) — improve the board layout script
- The user wants tools/backplane_scr.py (the board-layout script) improved. Raise this again when we next have a slot for it.

## 2026-12-13 — approvals re-done for the M222 layout
- The user re-approved in Eagle after the M222 change; merge/approvals.tsv re-extracted: 474 approvals, all anchored, all carried into the rebuilt master.
- Eagle code 101 (unconnected pin, any direction) now handled like 202 by tools/approvals.py (the M706 BL2 stubs).
- My ERC: everything approved except IO1 IOT SET LEV H (P08 K1), pending the hardware check.

## 2026-12-13 — M107 merged (provisional item resolved)
- dec-m M107 is now DEV and DEC in one gate, with the device line into the six gating ANDs drawn as on the IO1 print; CLR is a separate gate with no implicit connection (user agreed; the print shows none). Old form is M107X.
- IO1: PR12 AD1 + BH2 merged into `GATE PR12 M @2600,250`; pad-level connectivity identical; no new label overlaps (R33's PJUMP/IO PRESET overlap was already there).
- unused-ok.txt: PR12 AD1 removed (stale; gate M's outputs are used).
- 6 Eagle approvals referenced the old PR12 gates (single-pin IO1 DEV 77 H and IOT 3-2/5-4/6-4/7-2/7-4 L); re-approve in Eagle.

## 2026-12-13 — M734 merged (provisional item resolved)
- User's new approvals extracted (474) and carried; the 6 PR12 single-pin nets are approved. "BD1" in the M107 discussion was a typo for AD1.
- dec-m M734 is now one gate: code-select AND x IOP 1/2/4 -> strobes AA1/AB1/AC1, each drawn into its word block; words share one line into the bus drivers. Old form M734X.
- IO1: the five PR13 gate lines merged into `GATE PR13 M @1450,1700`; AA1/AB1/AC1 left open (their nets IO1 EN WORD A/B/C H had no other load; the print's names are in a NOTE). Pad-level connectivity otherwise identical. 3 approvals for those single-pin nets dropped as gone; PR13 AA1 removed from unused-ok.txt.
- 2026-12-13: M734 word pitch 53G -> 44G so the EXT IO BUS labels stay inside the frame (user); PR13 moved to @1450,1750 so the AC1 strobe clears R33's CON CLR BRK REQ L label. TODO: a frame-edge check in bs2eagle (labels past the border aren't reported) and a label-vs-symbol-line check (the AC1 crossing wasn't reported either).

## 2026-12-13 — M706 labels (provisional item resolved)
- From the M706 print (M706K.pdf, M706-0-1 rev L): BU1, BT2, BP2 are not joined inside the module; BP2 is the stop-time select (jumpers A BT2-BP2 / B BS1-BP2, C BR2-BV2 / D BR2-BU2; AD=1, BD=1.5, AC=2.0 units). PDP-12 TTI/DTTI wire A and C: 2 stop units.
- dec-m symbol M706X: BP2 text -> STOP_TIME; BU1 stays CLOCK_SCALE (user).

## 2026-12-13 — G805 label overlap (provisional item resolved)
- Cause was bs2eagle, not the symbol: supply-direction pins (sup/pwr) wired explicitly fell through to the output rule and got a stub to the right, into the symbol. They now stub by their side (left/right, or up/down for R90/R270). All sheets rebuilt: only EM12-0-MCT changed (G805 -30V/-6V labels now left of the pins, GND below), connectivity identical.

## 2026-12-13 — analog modules checked against prints
- User supplied the so-much-stuff Axxx index; A131B (and Eagle .sch), A214B (and .sch), A215A, A404A, A615B, A811E prints read.
- Confirmed: A615 every contact; A131 decode/channel order (IR 09/10/11 weights 4/2/1, CH 7..0 on R2 S1 P1 T2 M1 L2 K1 N2), QUALIFY low = enabled; A214 polarities; A215, A404, A811 signal contacts.
- Fixed: AD12-0-YAD D35 +15V REG is DU2 (smudged U read as J); A811 pin BJ2 -> BU2. Library labels for A131 U1/E2, A214 V2/U2, A404 offset network. Rebuilt DSX, DSY, YAD, YADA, YADB: only CD35 BJ2 -> BU2 changed.
- Backplane-only contacts (wired on the PDP-12 print, not used by the module): A131 E2 (-15V REG), A404 FH2 (ground).

## 2026-12-13 — M719, M217, M405, M503 checked
- M719 (M719A print), M217 (M217A.sch), M405 (M405A.sch): confirmed; label/description updates only (dec-m-CHANGES.txt). No sheet connectivity change.
- OPEN (user decision): M503 threshold references. Module print: D1 +6.2V, E1 -6.2V. KW12-0-CLEC print (and our sheets/library): E1 +6.2V, D1 -6.2V. The ST1/ST2/PA contacts all match.
- Still to check: M711 (M711C.pdf available). No prints found for M7600, M7601, M192, M905.
- 2026-12-13: M503 resolved (user: follow the module print; library D1 +6.2V / E1 -6.2V, NOTE on CLEC). M711 checked against M711C: all contacts confirmed; AB2 -15V added as a request gate.
- Remaining provisional, no prints found: M7600, M7601, M192, M905; -30V/-6V supply symbols (only provisional because supply2 lacks them).
- User: extra backplane contacts (A131 E2, A404 FH2, M405 J2) are probably there for module substitutions.

## 2026-12-13 — backplane layout script reworked (user's reminder item)
- tools/backplane_scr.py now lays out the PDP-12 as seen from the module side: two left-aligned frames, A-F (EM12 logic frame, Vol III p.96-99) on top and H-R (EP12; H-N on older machines) below, 2" apart. Row letters are columns (A-B 2.75", pair to pair 5.375"); slots 01-40 top to bottom at 0.5"; modules rotated R90 (contact A to the left, side 1 up); quads with their A section in the left column of the pair. Column/slot/frame labels on tDocu. Eagle's default 160 x 100 mm outline is deleted at the end (DISPLAY LAST / GRID LAST untested in 6.6).
- tools/backplane_preview.py draws a PNG of the placed module bodies for checking.
- Confirmed by the user: 2" gap between frames, flush left (power supplies fill the void at the top right). Still to check in Eagle: R90 gives side 1 up (else R270); DISPLAY LAST / GRID LAST accepted.

## 2026-12-13 — overlap cleanup
- bs2eagle label checks extended: labels must stay inside the frame's inner border, off the title block, and must not cross any line drawn inside a symbol (every symbol wire, rotated, Liang-Barsky clip). parse() now resets SCALE to 1.0 per sheet.
- tools/nudge.py: greedy per-sheet search that nudges the gates involved in each label problem (own gate first, then the crossed slot, then nearby gates on the other label's net; offsets up to 2 grid steps, then 4) and keeps a move only if the problem count drops with no new body/pin collision or body past the frame. --write rewrites @x,y (backup .bak).
- Result: 78 label problems on 26 sheets (89 before the new checks) -> 4. Manual: MPG L22 U1 / LIP A31 V1 pull-ups moved off the top border, MPG L26 V1 off pin L07-H2, MPG L27 V2 +150 px, J06 P2 +175 px. All 118 logic sheets rebuilt: pad-level connectivity identical; 471 approvals kept (4 re-anchored).
- Accepted (library, not layout): EP12-0-CST KL32 AR2/AE2/AM2/AT2 labels sit inside the M700 drawing because the symbol puts those pins inside its body. TODO (library): redraw M700 with its pins at the edge.
- Note: schrender's font is wider than Eagle's, so near-touching labels in renders (e.g. MXF top row) should be judged in Eagle.

## 2026-12-13 — older machine (PDP-12A) tree set up
- old/slots-raw.txt, old/slot-diff.txt (slot table; 404 identical), old/old-revs.txt (title-block revisions incl. RCA p.71 rev 00, whose scan is placed small on the page), old/sheet-plan.txt.
- old/src (100 sheets: 65 same revision, 35 to re-read, see old/TODO-reread.txt), old/srclist.txt, tools/rollup-old.sh -> old/sch, old/merge/PDP12A-master.sch, ERC, PDP12A-backplane.scr (frames ABCDEF,HJKLMN). add_index.py takes PDP12_ROWS; backplane_scr.py takes a frames argument.
- TODO (both trees): transcribe EM12-0-IPCM (Jun72 rev J) and KW12 CLUB (rev B), never transcribed (user: no known reason; passive pins made ERC easier, but they belong in the results). Older-only: IOD (probably the forerunner of IOO), KE12-0-EAED.

## 2026-12-14  Older PDP-12A re-reads, batch 1
- Done (17 of 35): CYI, RCC, CIN, CST, IPC, SKH, RCB, LIP, CLC, CLEA, CLEB, CLEC, CLIO, CLR, TSS, YAD, YADC (see old/TODO-reread.txt for each change).
- Common threads: no PRG on the older machine (RCB/RCC/SKH/CYI take other signals); interrupt request bus is INT INT RQST BUS L, driven directly by CLIO D26 and TSS M21 (IPC M02 A2); EM12-00055 (KW12 M503 input swap, CLR A10 sync/strobe flops) not yet applied on the older prints.
- YADC C36 rev D is an M760: placed as dec-m M7600 with value M760 (same contacts as drawn); no library change.
- Rollup-old: 0 slot conflicts; parked P03 P04 P07 P37 R30 (IOB/CPS) remain until those re-reads.

## 2026-12-14  Older PDP-12A re-reads complete (35 of 35)
- All different-revision sheets re-read against the Mar69 prints; per-sheet changes in old/TODO-reread.txt, owner review items in old/REVIEW-for-owner.txt.
- No KF12/PRG/SRF/RES signals remain on the older tree; all P- and R-row parts are gone (only the TU55 is parked). Slot conflicts 0.
- Older-tree ERC: MULTIPLE DRIVERS 4 (same-gate duplicates also in the current tree), ONLY INPUT 4 (COL color option inputs on s79, TPR FLG on M08).
- Still to do: old-only sheets IPCM (rev H, p.101), IOD (rev A, p.57), EAED (rev A, p.161), CLUB (rev A, p.201); IPCM and CLUB for the current tree too.

## 2026-12-14  Remaining four sheets
- IOD: the Mar69 index name for EP12-0-IOO rev A (same drawing as Jun72); copied into the older tree.
- IPCM: transcribed for both trees (old rev H p.101, merged; current rev J p.104, b6/, merged). Memory ends of the IPC cables (A39-E39, A40-D40). Four wires differ from the IPC end in both revisions, transcribed as printed (see the sheet NOTEs / old/REVIEW-for-owner.txt). Older-tree empty slots 30 -> 15.
- EAED (old only): K27 M906 EAE disable, used only without a KE12. Alternative sheet: built to old/sch-variants, not merged (old/variants.txt).
- CLUB: KW12B/C simple clock, transcribed for both trees (old rev A, current rev B variants/KW12-0-CLUB.txt). Alternative to the KW12A, so built to sch-variants/ and not merged. F25 uses a new provisional M870; F18 placed as the KW12B M401 (KW12C uses an M405).
- rollup.sh / rollup-old.sh build the variant sheets into sch-variants dirs (order.py merges everything in the sheet dir, so variants must stay out of all24/old/sch).

## ACTION (pending hardware): KW12A M503 reference polarity
- Measure CLEC F24 D1 and E1 on a real KW12A. Rev D print (EM12-00055, 1-3-72): D1 -6.2V, E1 +6.2V. Rev C and the M503 module print: D1 +6.2V, E1 -6.2V. DECOLOG copies lack the EM12 section, so the ECO text is unavailable. Update KW12-0-CLEC NOTEs (both trees) when measured.

## DONE (2026-12-14, hardware): MC12 MXR M32 U2 on the older PDP-12A
- Confirm that M32 U2 is open on a rev D (Mar69) MXR, as drawn. Rev F ties it to CON AFI REQ OK L with an L25 pull-up. Update MC12-0-MXR NOTE (old tree) when confirmed.

## ACTION (pending hardware): VC12 DSX CHAN polarity on the scope cable (older PDP-12A)
- Rev C (Mar69 p.149) cable D2 is DSX CHAN (1)H; rev F uses DSX CHAN (0)H. Confirm on hardware which flop output drives the cable. Update VC12-0-DSX NOTE (old tree) when confirmed.

## Low priority: M870 inner logic
- dec-m M870 is a provisional block. Nicer: draw the inner logic from the CLUB dashed box (enable flop, flag flop, interrupt-enable latch, skip/interrupt gates) as an M870X-style symbol. Not critical; no known users of the KW12B/C configuration.

## ACTION (pending hardware): IPC/IPCM cable wires
- Four wires disagree between the IPC and IPCM prints (A39T2, B39T2, C39V2, E39J1). See HARDWARE-CHECKS.txt check 4. All hardware action items are listed there as continuity checks.

## 2026-12-14  Hardware check results applied
- IPCM (both trees): the four cable wires now carry the IPC-end signals (continuity confirmed); printed IPCM labels kept in a NOTE.
- TTO/DTTO (both trees): M707 BK2 flag output named TTO/DTTO TPR FLG (1)L (drawn unconnected on the prints).
- CLEC and DSX: the owner's machine is an older PDP-12A, so it matches the older prints (as expected); current-tree NOTEs say so, nets follow the Jun72 prints.
- DSY (old): F36 S2/T2/V2 empty, confirmed.
- RESOLVED: owner found M32 U2 continuous with M32 B1 and J1; tied to +3V M26V1 H in old MXR. ERC clean.
- old/merge/unused-ok.txt added (copy of the current tree's).
