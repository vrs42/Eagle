# Older PDP-12 (PDP-12A, "Mar69" Vol III) — first inventory

Source: PDP12_MaintVol3_SchemsMar69.pdf (233 pages, OCR layer only on the text pages; drawing title blocks don't OCR reliably).

## Backplane
- Intro text: rows A–F memory (upper), H–N processor (lower), 40 slots each. No P or R rows.
- Logic frame assy D-AD-7005976-0-0 (PDF p.88): processor frame H–N, 40 slots.
- Module utilization charts (the older module locator):
  - D-MU-EP12-0-1, rack H–L, rev H — PDF p.84
  - D-MU-EP12-0-2, rack M–N, rev K — PDF p.85 (p.86 is a second scan of the same chart)
  - D-MU-EM12-0-1 / -0-2, memory racks A–D / E–F — around PDF p.94 and p.96 (not yet viewed)
- Caveat: these charts carry ECOs dated into 1970 (e.g. EP12-00030). The "Mar69" manual has at least some
  drawings at later revisions. Check which revision the target machine actually matches.

## Options in the older set (drawing index D-DI-PDP12-0-1, PDF p.18–19)
EP12, EM12, MC12, TC12 (+TC12-F), VC12, KE12, XY12, KT12, DP12-A/-B, KM12 (power fail), KW12-A/-B/-C, AD12, AG12, AM12.
No KF12 (confirmed by the user) and no DM12 (the user thinks the DM04 served).

## EP12 sheets: older vs current
Older EP12 block schematics (from the index image): CST CIN CPR CPS CPT CPTP CSI CYI FLE FLK ICB INR INS
IOA IOB IOC IOD IOR IPC MEA MPG PMA PMB PRA–PRF RCA RCB RCC RCD RCL RCS SKH SKL MQR SLA TTI TTO.
- Only in the current set: **PRG** (Processor Register Gating) and **SRF** (Set & Restore Fields). These two
  hold 24 of the 30 EP12 parts in rows P/R, so they arrived with the KF12 support.
- The current IOO "IO OUTPUT BUFFERS" appears to be the older IOD (check).
- The other P/R hooks on processor sheets: IOB P07, R30 (M133); CPS P03 (M133), P04 (M611); SKH P02 (M905).
  These are probably KF12 interface gating, absent or different on the older machine.

## So, for the older machine
1. Drop KF12 (12 sheets) and DM12 MUX3/MUX4; leave out PRG and SRF.
2. Re-read IOB, CPS and SKH (and any sheet that loads PRG/SRF signals) from the older prints.
3. Transcribe the two older MU charts into a slot table and diff it against the current locator. That gives the
   repack directly: same module in the same slot = shared; moved or changed = re-read.
4. Then the per-sheet older prints, for sheets whose slots or revisions differ.

## Slot table (2026-12-13)
- old/slots-raw.txt: all 12 rows x 40 slots read from the four MU charts (p.93 A-D, p.94 E-F, p.84 H-L, p.85 M-N), cell by cell
  (tools: /tmp grid crops; slot 1 / pitch measured per page). Checked against the current master where they overlap.
- tools/slotdiff.py -> old/slot-diff.txt. Of the slots used on either machine: 405 identical (incl. C36 M7600 and D36 M7601,
  whose old cells are hard to read), plus:
  - G020 (old) vs G021 (new) at A/B07-09: the old chart's own footnote says "use G021 if MC12 is installed".
  - Only on the old chart: cable/power modules A-D39/40 (M903/M901), E40 and M01 (G780), E39 (M901, confirmed on IPCM by the user), K27 (M906).
    Probably still fitted on the newer machine but drawn on no logic sheet; not a logic change.
  - Only in the new: G610 at C04/C06/C11/C13 (inside the stack area; the old chart shows only stack arrows there),
    A10 M216, E35 W023.
  - Changed: F25 "M CABLE" -> G783 (KW12 CLE*), N04 W023 -> W025 (XY12 PCL), N25 M304 (old cell confirmed by the user).
  - Rows P/R (61 modules) exist only on the newer machine.
- Conclusion: the module placement in A-N is essentially unchanged, so module-level repacking is not an issue; what's
  left is per-sheet revision differences (next step: compare the older drawing index revisions with the current ones).

## Sheet plan (2026-12-13)
- The older drawing index has no revision column, so old revisions were read from each sheet's title block
  (old/old-revs.txt, with PDF pages). tools: page title-block montages. old/sheet-plan.txt has the classification.
- 66 sheets at the same revision (copy), 34 at a different revision (re-read), 4 only in the older set
  (IPCM, IOD, EAED, CLUB), 19 only in the current set (KF12, DM12 MUX3/4, PRG, SRF, IOO, RCA, VC12-C-COL).
- IOD (old) is probably the current IOO. RCA is in the older index but its page seems to be missing from the scan
  (p.71 is blank); IPCM (J) and KW12-12-CLUB (B) exist in the Jun72 manual but were never transcribed (ask the user).
