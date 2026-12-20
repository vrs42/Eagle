# Batch 4 (processor register bits) - complete

Sheets: PRA(p68) PRB(p69) PRC(p70) PRD(p71) PRE(p72) PRF(p73). All generate with 0 errors, 0 warnings, 0 schcheck problems.
Each sheet is one M221 (H15/J15 ... H20/J20) drawn with its internals; PRA adds M627 J14 and M160 H13 gates (LINC count / carry),
PRF adds M113 K28 F1 (PRF ADDER 11 H). Generated from b4/spec_PRx.py by b4/genpr.py.

## M221 (PROVISIONAL in dec-m, see dec-m-CHANGES.txt)
Box symbols, one gate per block, named after the output pin. Shared pins live on the bit-0 gates; the print draws them on both bits.

## Findings
- Shift/carry chain naming: the receiving sheet names neighbour signals "-PRx ADDER nn H" / "-PRB CARRY 02 H", while the sending
  sheet makes "PRx ADDER nn L" / "PRB CARRY 02 L". Same wire under -X H = X L, but they don't join by name. Transcribed as printed;
  the master schematic will need them joined (or a rule that treats -X H as X L).
- PRA: J14 L1 drives "-PRA CARRY IN 01 H" but the bit-01 carry input HM1 is labelled "PRA CARRY IN 01 L" (no wire drawn).
- SKL uses "PRA CARRY 02 H"; nothing drives that name (PRA has "-PRA CARRY 02 L" and "PRA CARRY 00 H").
- PRC JU2 printed "PR CARRY OK 4-5 L" (transcribed PRC). PRD bit 06 internal gate input printed "PRD MA 05(1)H".
- "RCB EN MB 2-4 H" (not 2-9) confirmed from RCB, which drives it.
- Bits 4/5 split the MA/MB enables: bit 04 uses EN MA 0-4 / EN MB 2-4, bit 05 uses EN MA 5-11 / EN MB 5-11.
- PRD-PRF take BMSC/TMSC from PMB, PRA-PRC from PMA.

## Remaining logic sheets (for batch 5+)
CIN(p44) CYI(p51) FLE(p52) FLK(p53) MEA(p63) MPC(p64) MQR(p65) PMA(p66) PMB(p67) SRF(p84) TTI(p85) TTO(p86); cables ICB(p54) IPC(p62).
