# dec-m work for you (updated 2026-12-07 night)

Module schematics are on so-much-stuff.com under pdp8/trunk/Eagle/projects/DEC/<Mxxx|Gxxx|Wxxx|Rxxx>/<part>/.
tools/modcheck.py compares a dec-m deviceset with one (contacts, directions, contacts tied inside). Details of every
change are in dec-m-CHANGES.txt.

## Provisional parts: now checked
- Verified, unchanged except the description: M212, M221, M169, M901, G853. Also confirmed: M304, W603, R303, M222 (new).
- Fixed: M127 (spurious U1 pull-up removed), G882 (read amplifier + write driver symbols), G916 (E2, J2, N2 added; F2/H2/J2 wired-OR),
  W520 (three comparators), W512 (outputs open-collector style, wired-OR).
- Still provisional: M905 (no schematic on the site), -30V and -6V supply symbols.

## Existing parts with a mismatch against the module schematic (not changed - yours to decide)
- M706 (M706D.sch): AP1, BP1, BL2 added as requested gates (TTI's MP1/NL2). Still open: pin directions on gate G$3 differ
  from the module on AJ2 (dec-m out, module D input), AK1 (dec-m in, module flop output) and AD1 (dec-m out; the module's +3V source).
- W076 (W076D.sch, left alone - used in many of your drawings): the module also uses D2 (TTI data), F2, N2, P2 and R2 (-30V); TTO's "J2" is not an edge contact
  (J1/J2 are the module's cable jacks), so TTO's magnet driver on H2 is the edge contact.
- R303: dec-m's T1 GND pad is not connected in the module (harmless).

## Library issues found
- M660, W512, M452 and W076: each device's connect list repeats every connect three times.

## No existing gates were moved.

## 2026-12-08
- M127, M169, M212, M221 redrawn and verified against so-much-stuff schematics; removed from provisional list. See lib/dec-m-CHANGES.txt.
- Remaining provisional: M905, -30V, -6V; M706 G$3 directions; W076 untouched by request.

## 2026-12-08 (KF12)
- Added M205, M238 (from module schematics), M734 (from data sheet). PROVISIONAL: M107, M192 (from KF12 prints) - verify against module prints if found.
- M905 gained side-2 requested gates D2-V2. M212/M169/M127/M221 device views respaced.
- M207X added (per-flop J-K gates, like M206X); M207 itself unchanged.
