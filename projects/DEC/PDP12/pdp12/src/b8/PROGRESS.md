# MC12 memory extension (PDF pages 109-115) - progress, 2026-12-07

All six MC12 sheets are transcribed (page 116 is blank): MXB (p110), MXF (p111), MXI (p112), MXR (p113), MXX (p114), MXY (p115).
Each builds with 0 errors; schcheck and geocheck are clean.

- MXB MEM EXTN BUFFER: M617 MA/MB buffers M22-M25, M720/M360 timing; MCT STROBE L and MCT MEM DONE L are wired-AND with MCT.
- MXF MEM EXTN FIELD: IF/DF/BF/TF enable flops (M216 L27, which also holds MPG's INT INHIBIT flops) and EA 0-2 drivers.
  Its M112 is printed in C10, which MXY gives to a G221; it is placed in L10 S2, which the older module locators list for MXF.
- MXR MEM EXTN REGISTER: SF 00-05 (M30), IB/IF 00-02 (M31, M169 M32 select, M113 M27/N40 switch loads), DF/BF 00-02 (M29, M121 M28).
  Pull-ups +3V M22V1/M23V1/M25V1 H, L23 U1/V1, L24 U1 and L25 U1 are placed here, where they are first used.
  The IB 00 select input printed MXR SF 01 (1)H is taken as SF 00 (NOTE). DF flops are drawn upside down as on the print (MR180).
- MXI INHIBIT DRIVERS: the EM12 MCS inhibit half with slots A13/B13/B14 (G228), A14/A15/B15 (G624) and cable AB12 (W025 A12+B12),
  enabled by MCT B FIELD (1)H. The G624 capacitor is on H2/E2 here (MCS: V2/C2).
- MXX / MXY X and Y AXIS SELECTION: MCX/MCY with G221 C14/C15/D09/D10 (X) and C10/C09/D14/D15 (Y); connectors CD13 (G610 valued G611)
  and CD11 (G610), shared by X and Y as on EM12.

Roll-up: 53 sheets, 401 parts, 2200 gates, 1535 named nets; logic signals with a driver 1151 of 1283 (90%).
Sheets are merged in print (PDF page) order with tools/order.py.
