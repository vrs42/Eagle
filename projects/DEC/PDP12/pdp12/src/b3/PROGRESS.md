# Batch 3 (IO and skips) - complete

Sheets: IOA(p57) IOB(p58) IOC(p59) IOO(p60) IOR(p61) SKH(p81) SKL(p82)
All 7 generate with 0 errors and 0 schcheck problems.

- IOA rev A: 24 M111 receivers (L14, L15) with M906 terminators (L16, L17) on EXT DATA / EXT DATA ADD,
  and 12 M516 bus receivers (M17, M18) driving IOA IO BUS 00-11 H. Inputs 3/4 of receivers 00-03 are tied
  to "+3V L24V1 H" (L24 M117 pull-up placed).
- IOB rev F: bus receivers (M516), M623 skip-bus drivers (open collector), M906 terminators.
  Fixed this round: the boxed spare inputs of M19 J2/P2/V2 are now tie nets ("IOB M19 J2 TIE" etc.),
  not NC. The second M516 input has an internal pull-up, so the tie holds all three high.
- IOC rev H, IOR rev B: unchanged since the checkpoint.
- IOO rev A: M623 output drivers pairing AC/MB bits onto M906 terminators (L18-L20); M660 drivers for
  IOP, TS and initialize lines.
- SKH rev D: the provisional M905 is now placed (P02 R1 on PRG CLEAR SKIPS H).
- SKL: M141 A1/B1 were in the library after all; outputs wire-ANDed with the new WIREDAND keyword.

## Generator changes (tools/bs2eagle.py)
- WIREDAND keyword: wired-AND / open-collector-style nets with several drivers.
- Vertical label stubs for vertical in/out pins (delay-line taps, connector contacts).
- Passive and io pins (pins with no direction, such as M516 IN2) take their stub side from the
  pin rotation. Previously, io pins always stubbed right, so the label on M516 IN2 ran into the gate.
- All 22 sheets were regenerated with the current generator and library. CPT needed L22 P2 / J04 N2
  moved up (one label had started to short against CPTP TP4 L); all other sheets are unchanged in content.

## Cross-check over all 22 sheets (all-sheets.check.txt)
0 slot conflicts, 0 duplicate gates.
- Pin conflict (known): L07 K2 "CST IO PRESET L" (CPR) vs "CPT IO PRESET L" (CPT).
- Double driver: PRG CLEAR SKIPS H, PRG R02 E1 and SKH K33 S2 (via M905 P02 R1); likely option-dependent.
- IOB prints "EXT EXT DATA ADD 00-02 L"; IOA has "EXT DATA ADD 00-11 L". Transcribed as printed;
  probably the same signals.
- IOA pencil note: "Rev B shows pull-ups from L20 on DTTI inputs" (this is the rev A sheet).
- Suspect name: IOC K12 "+3V K21U1 H"; K21 is an M160 (no pull-up).
- Open lead: IOC J10 K1, input J1 drawn unconnected.
- SKL K40 L2/M2 are both printed "INS N EQ 16 H".

## IOR correction 2026-12-06
- The four contacts drawn on M900 "N29" (F2 IOR R 03, K2 IOR R 04, N2 IOR R 01, P2 IOR R 05) are on the other side of N28
  (per the user). N29 is the CIN console-indicator connector. IOR now places only N28; the N29 pin conflict is gone.
## SKL correction 2026-12-06
- The M112 printed "H32" was read as H02 (this font's 3 looks like a J). H02 is IPC's M903 cable connector; SKL now uses H32.
