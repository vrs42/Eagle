# Batch 6 - checkpoint (4 of 8 sheets)

Done: MEA(p63) SRF(p84) TTI(p85) TTO(p86). All generate with 0 errors and 0 schcheck problems.
To do: MPG(p64; listed in the index as MPC, the title block says EP12-0-MPG "MEM PAGE EXTN CONTROL"), CIN(p44),
cables ICB(p54), IPC(p62).

## Renaming extended
"-X L" is now renamed "X H" as well as "-X H" -> "X L". 84 renames over 39 sheets, all listed in RENAMES.txt.
The extension joined FLK LINK EN, PRA CARRY 02, PMA HALF WORD, CYI CARRY OK, SLA 2 WORD FORMAT, CPR L MODE and others; no new
double drivers.

## Merge trial (tools/merge.py, merge/PDP12-master.sch)
39 sheets -> one 39-sheet Eagle schematic: 186 parts, 1201 gate placements, 1394 named nets.
- Library subsets from each sheet merge with no clashes; part types agree.
- Unnamed nets are renamed per sheet (N$<sheet>_...) so they cannot join across sheets.
- A gate may appear only once in Eagle: 11 gates appear on two or three sheets (stubs carrying a shared M216 clear, shared
  pull-ups). The placement using the gate's output is kept; the others are removed and their stub labels join by name.
- Pins left with two different net names: only the two known print conflicts (L07 K2 and J12 K2, below).
- The merged file has not been opened in Eagle here; ERC in Eagle is the next check.
The trial found one real problem the per-sheet checks could not: SRF's "M121 P07" gates collide with IOB's M133 in P07.

## Findings
- SRF: three M121 gates printed "P07", but P07 is an M133 (IOB, and SRF's own "M133 P07" gate). The M121 gates are on a made-up
  slot P07X until the real slot is found. An M121 output printed "U2" is taken as J2.
- J12 K2 (shared clear): RCD "CPT IO PRESET L" vs FLE/FLK "RES CLR LK-FL L" - one pin, two names.
- L07 K2: CPR "CST IO PRESET L" vs CPT "CPT IO PRESET L".
- TTI: M706 pins MP1 and NL2 are not in dec-m (see CHANGES); "PL2" pencilled to ML2 (used).
- TTO: "TTO TT INT L" here vs "TTO TT INT REQ L" elsewhere; title block has no revision letter.
- MEA: INT IO BUS 05-10 L are wired-AND of 2-4 M623 outputs on this sheet alone.

## Supply symbols (generator change, all sheets)
Each sheet gets one supply symbol per power-pin name used by its modules: VCC and GND on every sheet, -15V on CST and TTO,
-30V on TTI and TTO. They are your supply2 symbols, copied unchanged from supply2.lbr (put supply2.lbr next to dec-m.lbr; the
generator picks it up), placed in the lower left corner with a short stub as parts SUPPLY_<sheet>_<n> (unique across sheets).
-30V, which supply2 lacks, comes from a provisional supply2-style symbol in dec-m. A sheet net already called GND joins the
supply's net.

## MPG (p64, D-BS-EP12-0-MPG rev L "MEM PAGE EXTN CONTROL") - done 2026-12-06
- 28 modules, 61 gate placements, 117 nets; 0 errors, schcheck 0 problems, geocheck clean.
- All ten field flops (IB 03/04, IF 03/04, DF 03/04, SF 06-09) plus INT INHIBIT and INH SYNC. IF03, DF03, DF04, SF06 and INH SYNC
  are drawn inverted by DEC; nets follow the print's 1/0 labels.
- Corrected from the reading notes: IF 03's D input is IB 03 (0) (not L12 S1); L26 N2 is MPG LINC SET L (to K26 U2, L22 B1, K12 M2/N2);
  L22 E1 inputs are SRF LD IB 0-4 L, MPG LINC SET L, L26 S1 and +3V K36U1 H; L05 V2's four inputs are all MPG EN SAVE FIELD L;
  SF 06-09 all clock on MPG LOAD SF H; DF 03/04 clock on L09 S2; K36 K2 sets IB 04 and IF 04.
- Renames: -INS (LJMP*XX EQ 0) H -> INS (LJMP*X EQ 0) L (print's "XX" taken as INS's X); -CPS DEFER SET H -> CPS DEFER SET L.
- L07 K2 (SF 09 clear) is CPT IO PRESET L here, agreeing with CPT; CPR's CST IO PRESET L is the odd one out.
- Merge: 40 sheets, 1345 gates. Only-input nets 275 -> 264. L27 P2 is a stub for the shared K2 (its D/C/S are unused).
- Left: CIN (p44), cable sheets ICB (p54) and IPC (p62).

## CIN (p44, D-BS-EP12-0-CIN rev D "CONSOLE INDICATORS") - done 2026-12-06
- Four M900 console-cable connectors N29-N32, 120 contacts, one indicator signal each; 0 errors, schcheck/geocheck clean.
- 102 of the 120 signals join signals already in the set (mostly by the (1)L = (0)H convention). The 18 that do not come from
  sheets outside this set: LCS (BLOCK, CHK WRD, IDLE, SEARCH, TURN ARND), LCX (EX ADD FORMAT, MARK, NO PAUSE), LIN TINR 09-11,
  LIP PROGRESS, MXR DF 00-02, MXR IF 00-02.
- RESOLVED (IOR's contacts are on the other side of N28): IOR (relay buffer) also placed an M900 at N29, with IOR R 03/04/01/05 (0)H on F2/K2/N2/P2, where CIN has
  MPG IF 03, MPG IF 04, INR IR 06 and MXR DF 00 (1)L. IOR's other slots (L04, L05, L08) sit in this same rack and agree with MPG,
  so the two N29s really are one slot. One of the prints is wrong, or the relay buffer's connectors are in a different place.
  The merge keeps CIN's N29 contacts.
- Left: cable sheets ICB (p54) and IPC (p62).

## ICB (p54, D-BS-EP12-0-ICB rev H "IO & EXT MEM CABLES") - done 2026-12-06
- Six M903 (N13-N18) and five W021 (N20-N24), 145 signal contacts; 0 errors, schcheck/geocheck clean.
- All IOO/IOB names match the I/O sheets. Undriven here: EXT bus lines (driven out on the cable) and MXB/MXF (memory
  extension sheets, not in this set). Print notes on the FPP12 ground wire and the MM8I M906 terminator are in NOTEs.

## IPC (p62, D-BS-EP12-0-IPC rev K "INTER PROC CABLES") - done 2026-12-06
- Three M901 (H01, M02, L02; new PROVISIONAL dec-m deviceset) and six M903, 214 contacts; 0 errors, schcheck/geocheck clean.
- Typos corrected (NOTEd): L02 A1 "YAD AD 02" -> YADC; L02 H2 "MPGDF 03" -> MPG DF 03; M02 F1 "CPT TS RECYCLE" -> CPT T5 RECYCLE;
  M02 S1 "CST D0" -> CST DO; K01 M1 faint "PRC MB 06 (0)H" -> PRD MB 06 (0)H.
- H01 A2 (+5V) is the VCC net; the generator now places a supply symbol for any contact tied to a supply by name.
- Found via IPC's H02: SKL's M112 is H32, not H02 (fixed on SKL).

## Batch 6 complete: 43 sheets. Merged ERC: 2 multiple drivers (both print issues), 11 unconnected inputs,
## 139 input-only nets (signals from sheets outside this set), 2 unplaced pull-ups (+3V K21U1 H, +3V M34U1 H).

## K2 conflicts resolved 2026-12-06 (user's decisions)
- L07 K2 -> CST IO PRESET L (as CPR prints it); CPT's and MPG's L07 P2 stubs changed from CPT IO PRESET L.
- J12 K2 -> RES CLR LK-FL L (as FLE/FLK print it; from the KF12 restore gating). RCD's J12 P2 stub changed from CPT IO PRESET L.
  The 1969 print set shows all three J12 flops on CST IO PRESET L (the non-KF12 machine).
- Cross-check and merge now report no pin conflicts.

## Pull-ups placed on their first-use sheets 2026-12-06
- IOC: "+3V K21U1 H" (K21 is an M160, whose U1 is a gate input used on FLK) taken as a transposed "+3V K12U1 H" (K12 is an M617
  whose spare inputs are tied to its own pull-up, as on MPG). K12 U1 placed on IOC (p59); MPG (p64) keeps the label only.
- CST: M34 placed as an M117 (type per the user) with just its U1 pull-up (p50); RCA (p75) keeps the label only.
- The merged ERC now has no unplaced pull-ups.
