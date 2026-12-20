# Batch 5 - complete

Sheets: CYI(p51) FLE(p52) FLK(p53) MQR(p65) PMA(p66) PMB(p67). All generate with 0 errors and 0 schcheck problems.
New provisional dec-m parts: M212 (MQR) and M169 (PMA, PMB); see dec-m-CHANGES.txt.

## Name rule added: "-X H" is renamed "X L"
bs2eagle.py and batchcheck.py now rewrite any name of the form "-X H" (including "-X (1)H") to "X L" as they read a sheet.
Sources keep the printed name; each sheet's .check.txt lists its renames with line numbers, and RENAMES.txt lists all 70
over the 35 sheets with the sheets they occur on. "-X L" names are left alone.
Effect: signals used but not driven 281 -> 229, driven but not used 264 -> 179 (with batch 5 added); no new double drivers.
Merges made by the rule that are worth a look:
- PRA: "-PRA CARRY IN 01 H" (J14 L1) now joins "PRA CARRY IN 01 L" (bit-01 carry-in HM1). Looks right.
- FLE: J13 J2 "-PRA PARTIAL SUM 00 H" now joins PRA's "PRA PARTIAL SUM 00 L".
- The PR shift chain "-PRx ADDER nn H" now joins "PRx ADDER nn L".

## Findings
- J12 K2 (shared clear of an M216): RCD prints "CPT IO PRESET L" (SAVE PC flop, J12 V2); FLE and FLK print "RES CLR LK-FL L"
  (FLOW = J12 S1, LINK = J12 P2). Same physical pin; the RCD print does say J12. Not resolved.
- CYI: "INC ADM H" -> INS ADM H; "PRG EN BK INCR H" -> PRG EN BK INCREMENT H; output "CYI ADD NDX" has no polarity (PRA uses H).
- MQR: MQ 00 AC(0) pin printed F2 (bit 3's 0 output); P2 used, as on K25.
- PMB: "PMB BNSC 07 H" -> PMB BMSC 07 H. PMA: K15 M1 and V2 both show YAD AD 02 (1)H; K16 V2 S2 "RCD EN 1 TRAP (1)H".
- FLK: "-FLK LINK EN L" (H12 T2) vs "FLK LINK EN H" (K21 U2) - same wire under -X L = X H, not joined (rule covers -X H only).
  Likewise "-PRA CARRY 02 L" (PRA) vs "PRA CARRY 02 H" (SKL).

## Remaining logic sheets
CIN(p44) MEA(p63) MPC(p64) SRF(p84) TTI(p85) TTO(p86); cables ICB(p54) IPC(p62).
