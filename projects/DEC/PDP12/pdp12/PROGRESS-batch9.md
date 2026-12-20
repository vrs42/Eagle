# TC12 LINC tape control (PDF pages 125-147) - progress, 2026-12-07

All 23 TC12 sheets are transcribed: LCS, LCX, LCXF, LGP, LIN, LIP, LMU, LRE, LRL, LTC, LTD, LTM, LTMR, LTR,
LTRA-LTRF (tape registers, M222 drawn with its functional gates), LTS, LTT (TAPE TIME PULSES) and LWN (TAPE MARK WINDOW).
Each builds with 0 errors; schcheck and geocheck are clean (a few label overlaps remain in the auto-routing).

- Pull-ups are placed on the sheet that first uses them (LCX E19 U1, LCXF C22, LGP A31/B32, LIP A31/B28, LMU E19 V1,
  LRE C23 U1, LTD C28/C30 R1, LTRA B16 U1, LTRB C26 U1, LTS C23 V1, LWN A34 U1).
- Library: W520, G853, G882 provisional (copies of M901); M222 built from its module schematic (tools/gen_m222_lib.py), LTRA-LTRF converted with tools/m222_regate.py; G916 gained F2/H2.
- LTR MARK ON L and LTR WRITE ON L are wired-AND (W512 plus G916 power protect).
- LTT: TP0 and TP3 M304 triggers OR the read path (local nets) with the maintenance LTM SIMULATE TP0/TP3 L.
- LWN: one M212 (A38) as a 5-bit loadable window register, shift selects grounded; flops WIND00-02 are drawn with an
  inverted D, so outputs are named as printed. Mark decoder A37/B33 (M117) and A35 (M111).
- Driver spellings used where loads differ (LTD TAPE FAIL DELAY H, LWN WORD MARK L); see ISSUES-TODO.md.

Roll-up: 76 sheets, 533 parts, 2860 gate placements, 2014 named nets; logic signals with a driver 1643 of 1777 (92%).

### 2026-12-08
- Redrew M127/M169/M212/M221 symbols (tools/decsym.py, redraw_*.py, m221_regate.py); converted PRA..PRF.
- Added TC12-F-LTP8 (b10). Fixed LRL/SKL LTP8 spellings. Full rebuild into all23: all sheets ERRORS (0), schcheck 0 problems.
