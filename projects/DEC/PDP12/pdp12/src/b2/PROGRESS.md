# Batch 2 (EP12 central processor timing and states) - progress

Sheets: CPR(p45) CPS(p46) CPT(p47) CPTP(p48) CSI(p49) CST(p50) INR(p55)
Renders from the Vol III upload (not dl/hr1b.pdf, which is Vol II): pdftoppm -r 300 -gray, page as listed.
Output: b2out/

## Done
- CPR rev H: 32 gates. SCALE 1.0. Clean. M141 open-collector outputs wire-ANDed onto K10 N2 (new WIREDAND keyword).
- CPS rev R: 61 gates. SCALE 1.4. Clean (1 cosmetic label touch). 12 M216 flops, most drawn inverted.
- CPT rev E: 41 gates. SCALE 1.0. Clean. TS1-TS4 gate latches; recycle/pause/IOT/mem-idle flops.
- CPTP rev F: 37 gates. SCALE 1.0. Clean (3 cosmetic label overlaps). Delay lines M310 + jumper G718 (new, provisional).

- CSI rev C: 31 gates + 52 connector/capacitor pins. SCALE 1.0. Clean. New provisional G793 (cable connector)
  and G916 (capacitor module). L40 is an M113 here, so RCD now places its L40 U1 pull-up.
- INR rev C: 44 gates. SCALE 1.2. Clean. IR flops in two rows of six (one row on the print).

## CST (p50) rev K - done 2026-12-06, 0 errors / 0 schcheck problems
Uses provisional M304 (N25), R303 (F17), W603 (N26) and G916 D2 (N37 power protect); M700 K32/L32 from dec-m as is.
Notes: L39 T2/U2 printed "CSI(KEY STEP EX MFTS0) L", taken as CSI's "CSI (KEY STEP EX*MFTS0) L";
J29 K2 "+3V M34U1 H" (slot M34 type unknown, also on RCA); unnamed nets N25 M1, K33 F1, L22 S1 given
names "CST N25 M1" etc.; unlabelled resistors near M38 and N26 not modelled.
Needs three module types not in dec-m and not documented on the sheet: M304 (two uses, N25), R303 (F17),
W603 (N26); plus the M700 at K32/L32 drawn with its internal logic (pins KS2 KR2 KP2 KN2 KT2 KE2 LD2 KJ2
KK2 KF2 KH2 KL2), W512 (N27, in dec-m) and another G916 pin (D2, "POWER PROTECT"). Wants the module prints.

## Conventions learned this batch
- M216 "inverted mode": when the print bubbles the D input, its "1" is dec-m's 0 pin and its top set bubble is
  dec-m's R. The netlist is by pad, so only the implied (1)/(0) names change; they follow the print.
- dec-m M216 puts the shared reset pins in one gate (A1 in E1, K2 in P2). A gate placed only to carry A1/K2 is a
  stub; batchcheck now counts a gate as drawn twice only if two placements both use its output pin.
- DEC flip-flop convention "X (1)L" = "X (0)H": batchcheck now joins these and lists them separately.

## Tool changes this batch
- bs2eagle: WIREDAND <net> (several open-collector outputs on one net); vertical label stubs for delay-line taps
  (labels R90/R270); passive pins take their stub side from the pin rotation.
- schrender: draws R90/R270 labels.
- batchcheck: stub-aware duplicate-gate rule; (1)L = (0)H aliasing.

## Cross-sheet (15 sheets: batch 1 + CPR CPS CPT CPTP CSI INR) - b2out/batch2.check.txt
0 slot conflicts, 0 duplicate gates, 0 multiply-driven signals, 12 names joined by (1)L = (0)H.
1 pin conflict: L07 K2 is "CST IO PRESET L" on CPR, "CPT IO PRESET L" on CPT.
Every CP*, CSI and INR signal batch 1 needed is now driven, except "-NAME H" complements.
Likely misprint: CPS K04 C1 "CST (FILLS+EX) MFTS0 L" - CSI makes CSI (FILLS+EX) MFTS0 L.
