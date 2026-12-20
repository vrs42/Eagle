# KF12 automatic priority interrupt (PDF pages 166-177) - progress, 2026-12-08

All 12 KF12 logic sheets are transcribed (b11/): CON (control gating), IO1 (IOT generator), MAIN (maintenance),
MUX (multiplexer control), MUX1 (channel multiplexer MUX-API), MUX2 (channel multiplexer, device 0), PA1 (priority
levels in), PA2 (priority decoding), PTRS (stack & vector pointers), PUSH (push gating), RES (restore gating) and
SSB (save status bits). Each builds with 0 errors; schcheck and geocheck are clean. Slots follow the module
utilization drawing D-MU-EP12-0-1 sheet 2 (PDF p.90), summarised in b11/SLOTS.txt.

Library (tools/gen_kf12_lib.py, logged in dec-m-CHANGES.txt):
- M205 (5 D flops) and M238 (2 x 74193 up/down counters) from their module schematics; modcheck matches.
- M734 (I/O bus input multiplexer, quad) from its data sheet.
- M107 (device selector, quad) and M192 (dual 8-to-3 priority encoder) PROVISIONAL, built from the prints.
- M905: side-2 contacts D2-V2 added as requested gates (R16 jumpers on PA1).
- M212/M169/M127/M221 device views respaced (tools/respace_gates.py).

Cross-sheet decisions:
- P28 is the KF12 M401 clock; the M906 "installed when KF12 is not installed" in P28 on PRG and SRF is now a note.
- R34 (M207, one generic gate) is used by CON (CON ADV) and MUX (MUX EN BRK 0-2): both sheets list every pin with
  the same nets (local nets named CON ADV J H, MUX EN BRK 1/2 J H).
- PA1 R16 (M905) jumpers: each pair is one net named after the processor request (driver name); EXT LEV n names in a note.
- Driver spellings: PA2 TRIAL (printed TRAIL on IO1/PUSH), RES MB TO IB DF UF (SRF's three "IF" loads changed),
  RES MB TO AC1 L, PUSH LK MD FL LEV TO MB, PUSH IF DF UF TO MB, MUX PRI API (1)L / H, IO1 RESTORE L, MPG MEM EXT H,
  CPR 8 MODE H, IOO B BREAK.
- MUX "M133 P33" C1 gate is in P32 C1: the module locator shows two MUX gates in P32 and none in P33 (print drafting error).
- RES M611 for RES MB TO IB DF UF H read as P08 V2 (label illegible; P34/P37 V2 taken).

Roll-up: 89 sheets, 595 parts, 3195 gate placements, 2303 named nets; 1977 of 2069 logic signals driven (96%).
ERC: 7 multiple drivers (5 as before + RES SET 8 MODE L, RES SET L MODE L wired with CPR as on the CPR print).
