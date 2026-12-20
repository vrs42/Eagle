# Batch 1 (EP12 register control) - progress

Sheets: PRG(p74) RCA(p75) RCB(p76) RCD(p78) RCL(p79) RCS(p80) SLA(p83)
Renders: b1/<NAME>.png (300 dpi), tiles b1/<NAME>-zRC.png (row 0/1 at y0=0/1484;
col 0/1/2 at x0=0/1529/3058; col 2 tiles scaled by 1.0195), overview b1/<NAME>-ov.png (1/3 scale)
Library: lbrnew/dec-m.lbr    Output: b1out/
Command: python3 -I tools/bs2eagle.py b1/EP12-0-XXX.txt lbrnew/dec-m.lbr b1out
         python3 -I tools/schcheck.py b1out/EP12-0-XXX.sch

## Done
- RCB rev D: 43 gates, 20 parts, 114 nets. SCALE 1.05. Clean.
- RCA rev A: 32 gates, 17 parts, 77 nets. SCALE 1.1. Clean. Flags: M216 1/0 pin labels vs dec-m;
  J29 K2 = "+3V M34U1 H" (slot M34 unknown); L10 paralleled M112 gates.
- RCD rev D: 27 gates, 13 parts, 70 nets. SCALE 1.0. Clean. M39 drawn like dec-m (1=V2), J12/J29
  drawn flipped -> implied FF names follow dec-m. CPT vs CST IO PRESET L. "+3V L40U1 H" (L40 unknown).

- RCS rev B: 14 gates, 6 parts, 39 nets. SCALE 1.0. Clean. Faint print; J23 bus readings flagged.

- RCL rev H: 43 gates, 19 parts, ~113 nets. SCALE 1.1. Clean.
- SLA rev A: 49 gates, 17 parts, ~98 nets. SCALE 1.1. Clean. Confirms RCC's "SLA EC TS5 L" is
  SLA EX TS5 L (fixed in RCC). K37 output printed with no polarity ("SLA INDIRECT 2 WORD"), taken as L.
- PRG rev B: 34 gates, 13 parts, ~66 nets. SCALE 1.1. Clean (1 warning: net "M906 P28 D1" has no
  polarity - it is unnamed on the print). Hand-drawn sheet; several faint readings noted.
  Needed new part M611 (PROVISIONAL, only the 10 inverters seen here). M906 already in dec-m.

## Batch 1 complete (RCC and INS regenerated with current tools as well)

## Conventions learned
- A signal name labels the line directly BELOW its text; a "[" bracket from that line up to
  the pin above ties that pin to the same signal (J26 A1/B1, K1/L1 on RCB).
- "+3V <slot><pin> H" = that module's pull-up pin used as logic 1: place the PULL-UP gate.
- Generator canonicalises names (no blanks around + and *, none between ")" and H/L).

## Cross-sheet check
python3 -I tools/batchcheck.py lbrnew/dec-m.lbr rcc/EP12-0-RCC.txt ins/EP12-0-INS.txt b1/EP12-0-*.txt
All 9 sheets (RCC INS PRG RCA RCB RCD RCL RCS SLA): 0 slot-type conflicts, 0 reused pins,
0 duplicate gates, 0 multiply-driven signals. 193 signals still come from sheets not yet done;
113 outputs go to sheets not yet done. Report: b1out/batch1.check.txt
Naming mismatch for the master schematic: RCL uses PRG LD AC L / PRG LD PC L / PRG MQ LD L,
PRG makes PRG LOAD AC L / PRG LOAD PC L / PRG MQ LOAD L. Left as printed.

## Tool changes this batch
- tools/batchcheck.py (new); tools/tiles.py (new)
- paralleled identical gates on one net are reported as a warning, not an error
- overlapping wires of a net are merged before junctions are placed; routes may not pass through pins
- canon() name normalisation; wires prefer to avoid label text (fall back if impossible);
  schcheck reports pins lying on top of each other.
- local nets need exactly one driver: RCC's unnamed J28 R2/S2 tie is now net "RCC J28 R2 TIE".

## After batch 1
- M216 inverted mode (confirmed by user: a known DEC practice, like De Morgan alternate symbols):
  a flop drawn inverted takes its implied (1)/(0) names from the print's labels. J12 (RCD) and
  J29 (RCA) now have (1) on V1, (0) on V2.
