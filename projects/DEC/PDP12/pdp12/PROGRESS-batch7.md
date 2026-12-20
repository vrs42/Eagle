# Batch 7: EM12 core memory (PDF pages 105-108)

## MCX (p107, D-BS-EM12-0-MCX rev B "MCX X AXIS SELECTION") - done 2026-12-06
- G221 C07, C08 (X source, MA 00-02), D02, D03 (X return, MA 03-05); CD06 = G610 valued G611 (same pinout), G610 CD04.
  0 errors, schcheck 0 problems, geocheck clean. Builds in ~10 s.
- The 8x8 X diode/winding matrix is in the core stack and is not drawn (as on the PDP-8/I set).
- Two-slot parts are named after both rows (CD06, CD04); print contacts Cxx are the A-prefixed pads, Dxx the B-prefixed.
- D02/D03 are placed MR90 (Eagle: rotate 90, then mirror) so their outputs run straight up to CD04 in the print's order (K2 -> DC2 ...).
  The first package used MR270 with the tools mirroring before rotating; Eagle rotates first, so those pins were all misplaced. Fixed.
- Print correction: D02 H2 "PRB MA 04 (1)H" struck through and corrected to PRC MA 04 (1)H.

## MCS (p105, D-BS-EM12-0-MCS rev A "MCS SENSE AMPS & INHIBIT DRIVERS") - done 2026-12-06
- Netlist complete: G228 A04/B04/B03 inhibit drivers, G624 A03/B02/B01, G021 A07-A09/B07-B09 sense amps,
  W025 AB05 (inhibit), AB06 (sense field 0), AB11 (sense field 1). 0 errors.
- Laid out like the PDP-8/I sense sheet: AB05 contacts (R270) over the G228 output gates (R90), G624 resistors (R90) under them,
  the G228 logic boxes left of their four driver columns, G021s below with AB06/AB11 contacts (R90) under their inputs.
  0 errors, schcheck 0 problems, geocheck clean; builds in ~15 s.
- SLICE kept as inked (net on every G021 S2); the pencil "G021 pin S2: N.C." is NOTEd.

## Generator changes (tools/bs2eagle.py)
- GATE lines take an optional placement: R90, R180, R270, MR0, MR90, MR180, MR270 (mirrored, then rotated).
- Module frames drawn round a symbol's gates (G221, G228, G021 ...) no longer block wires leaving its pins.
- Local nets with passive/io pins (resistor boards, cables, analog drivers) are exempt from the one-driver rule.
- Vertical Z routes for pins that face each other up/down (rotated outputs into connector bars).
- schrender, schcheck and geocheck understand mirrored instances (Eagle order: rotate, then mirror).

## MCY (p108, D-BS-EM12-0-MCY rev B "MCY Y AXIS SELECTION") - done 2026-12-06
- G221 C02, C03 (Y source, MA 06-08), D07, D08 (Y return, MA 09-11, placed MR90); G610 CD04 (source side, C-row pads)
  and G611 CD06 (return side, D-row pads) - the connectors swap roles relative to MCX. 0 errors, checks clean.

## geocheck: new FRAME check (bodies, gate texts, net labels past the frame's inner border). It found six overruns on
## CPS (K07 H2), IOR (L04 V2) and MPG (J06 U1, L22 U1); those gates were nudged in and all sheets pass.

## Library and naming decisions (user, 2026-12-06)
- A module with the same pinout and symbols as one in dec-m is placed as that module with its own value (PART slot MODULE VALUE):
  G611 = G610 valued G611 (provisional G611 deviceset removed); G625 = G624 valued G625. M901 keeps its own deviceset
  (the M903's grounded contacts carry signals on the M901).
- The G805 busses each supply's taps together at the source, so dec-m's G805 is used as is. MCS's MCT MEMORY SUPPLY +1..+3
  are the -6V bus and -1..-3 the -30V bus (new -6V supply symbol, copied from -30V).

## Left: MCT (p106, memory control). Reading notes in MCT-notes.md; the G228 X/Y driver inputs still to read.

## MCT (p106, D-BS-EM12-0-MCT rev C "MCT MEMORY CONTROL") - done 2026-12-06
- M216 E08 (MEM ENABLE, FIELD, READ, INHIBIT, WRITE), M617 B10 buffers, M111 D21, M113 B16, M115 C25, M310 E10-E13 delay
  lines, M360 E14/E15 strobes (wired MCT STROBE L), G228 C01/D01 X/Y read-write drivers, G624 A03/A01/B02, G625 B01 (as G624),
  G826 EF02, G805 EF01, W025 AB05 thermistor contacts. 0 errors, checks clean.
- See the NOTEs for the unreadable resistor-to-driver pairing, the doubled A01 D2, and the B01 G624/G625 clash.
## Batch 7 (EM12) complete: MCS, MCT, MCX, MCY.
