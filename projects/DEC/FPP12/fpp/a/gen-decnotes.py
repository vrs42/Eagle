#!/usr/bin/env python3
"""Add the print's own notes (DECNOTES/DECNOTE) to the FPP12A sheet sources, read from the page images of
FPP12A_schem_Sep73. Rerunnable: any DECNOTES/DECNOTE lines already in a source are replaced.
Coordinates are the note's top left on the print (5100 x 3300); bs2eagle moves a block to the nearest clear spot when
the sheet's layout differs from the print. "?" marks characters the scan does not show. "0" is written for the
print's slashed zero.  usage: python3 fpp/a/gen-decnotes.py   (from the repository root)"""
import os

EPM = 'fpp/a/epm/src/FPP12-A-'
BASE = 'fpp/a/src/FPP12-A-'
EPMDIS = ['* EPM DISABLE MODULE']
GND = 'ARE GROUNDED'

DBC2N = ['NOTES: 1. REPLACE M623 WITH', '           M633 WHEN USING NEG BUS.', '           (SLOTS D05, C03)',
          '        2. THIS SIGNAL IS WIRED TO', '           ARS1 FB-TBL L WHEN THE FPP12-AE',
          '           OPTION IS NOT INSTALLED.', '           (K06L1 - ?04R1) DELETE THIS',
          '           WIRE WHEN ADDING THE FPP12-AE', '           OPTION.',
          '        3. EPM DISABLE MODULE.']
TRI = '(TRIANGLE)'   # the print's open triangle marker
MU = [   # module utilization drawing D-MU-FPP12-A-01, one block per sheet (rows), PDF pp. 102-107
    (300, 400, ['SHEET 1 (ROWS A, B)    NOTES:',
                '* FOR NEG BUS REPLACE M101 WITH M100. (FPP12-AN)',
                '  IF A FPP12-AN, MAKE ADD/DELETES INDICATED ON PRINTS CAR8 AND CI1.',
                '  IF A FPP12-AB, MAKE ADD/DELETES ON PRINTS CAR 8 AND DBC1.',
                '** IN LAST DEVICE ON POS BUS PLACE G717 IN THIS SLOT. (ETCH REV B)',
                '*** IF PDP8E, ADD M906 TERMINATOR TO THE END OF THE MB BUS.',
                '    +5V MUST BE SUPPLIED TO PIN A2.']),
    (300, 1050, ['SHEET 2 (ROWS C, D)    NOTES:',
                 '* FOR NEG BUS (FPP12-AN) REPLACE M101 AND M623 WITH M100 AND M633',
                 '  RESPECTIVELY. IF A FPP12-AN, MAKE ADD/DELETES INDICATED ON PRINTS',
                 '  CAR8 AND CI1. IF A FPP12-AB MAKE ADD/DELETES INDICATED ON PRINTS',
                 '  CAR8 AND DBC1.',
                 TRI + ' ADD FOR FPP12-AE(EPM)']),
    (300, 1650, ['SHEET 3 (ROWS E, F)    NOTES:',
                 '* FOR NEG BUS (FPP12-AN) REPLACE M101 AND M623 WITH M100 AND M633',
                 '  RESPECTIVELY. IF A FPP12-AN MAKE ADD/DELETES INDICATED ON PRINTS',
                 '  CAR8 AND CI1. IF A FPP12-AB MAKE ADD/DELETES INDICATED ON PRINTS',
                 '  CAR8 AND DBC1.']),
    (2700, 400, ['SHEET 4 (ROWS H, J)    NOTES:',
                 'IF A FPP12-AN MAKE ADD/DELETES INDICATED ON PRINTS CAR8 AND CI1.',
                 'IF A FPP12-AB MAKE ADD/DELETES INDICATED ON PRINTS CAR8 AND DBC1.',
                 TRI + ' ADD FOR FPP12-AE (EPM)']),
    (2700, 950, ['SHEET 5 (ROWS K, L)',
                 TRI + ' ADD FOR FPP12-AE(EPM)',
                 '+ ADD FOR FPP12-A, REMOVE WHEN ADDING THE FPP12-AE OPTION.',
                 'NOTE: WHEN ADDING MODULES FOR THE FPP12-AE (EPM) DELETE',
                 '      L04R1 TO K06E1. SEE DBC2 PRINT.']),
    (2700, 1500, ['SHEET 6 (ROWS M, N)',
                  TRI + ' ADD FOR FPP12-AE (EPM)']),
]


NOTES = {   # sheet: [(x, y, [lines])], PDF page in the comment
    'ADEN': [(2835, 2250, EPMDIS)],                                                       # p19
    'ALS1': [(1200, 2280, ['NOTE: IN LOCATION L21, PINS C1, M2', '        AND N2 ' + GND])],  # p20 (printed "AND M2"; owner: N2)
    'ALS2': [(1580, 2370, ['NOTE: IN LOCATION L25, PINS C1, M2', '        AND N2 ' + GND + '.'])],  # p21
    'AMLA': [(2450, 2160, ['NOTE: THESE PINS ' + GND, '        K21M2', '        K21N2', '        K21C1',
                           '        K23L1']),
             (3150, 2330, EPMDIS)],                                                       # p24
    'ARS1': [(2585, 2376, ['* NOTE: CR4 SET BY AC 05', '            CR5 SET BY AC 06', '            CR6 SET BY AC 04',
                           '', '** EPM DISABLE MODULE'])],                                # p26
    'AST3': [(2963, 2584, ['*( SIG. AST3 ENAB SHFT B L PERMITS', '   SHIFTING OF B UNTIL SHIFT',
                           '   COUNTER = 0 WHEN ALIGNING A', '   NUMBER DURING A FLOATING ADD',
                           '   OR SUBTRACT. THE SHIFT COUNTER', '   STARTS NEGATIVE AND INCREMENTS',
                           '   TO 0. SIG. ~ CAR6 SC EQ 1', '   OR 0 H HAS FEWER GATE DELAYS',
                           '   THAN ~ CAR6 DONE H.)'])],                                # p31
    'ATLS-1': [(2625, 2317, ['NOTE: THESE PINS ' + GND] + ['        ' + p for p in
               'K10L1 L11M2 L11C1 L11N2 M19E1 M19L1 M19S1 M18E1 M18L1 M18S1 K11E1 K11L1 K11S1'.split()])],  # p34
    'CAR6': [(2770, 2508, ['* THE SIG. CAR6 STATE DONE (0) L', '   IS USED TO MAINTAIN CAR6 DONE H',
                           '   FOR 1/2 CLOCK CYCLE AFTER STG', '   STATE CHANGE L VANISHES'])],   # p40
    'CAR8': [(2234, 2122, ['* NOTE: CR4 SET BY AC 05', '            CR5 SET BY AC 06', '            CR6 SET BY AC 04']),
             (3805, 2122, ["NOTE: ON PDP-8 COMPUTERS, REMOVE THE", "   'EXT ENAB INT PAUSE H' SIGNAL.",
                           '   DELETE F05U2 TO B03V2.'])],                              # p42
    'CI1': [(3946, 2106, ['* NOTE: REPLACE M101 WITH M100', '   WHEN USING NEG BUS'])],      # p43
    'CI1-2': [(3805, 1690, ['* REPLACE M101 WITH M100 WHEN USING', '   NEG BUS.',
                            '** ON THE NEG BUS, THE COMPLEMENT IS USED.', '   MAKE THESE CHANGES: (FPP12-AN)', ''] +
               ['   ' + l for l in [
                   'CI1 IOP 1 H           C01M2 - E01M2   DEL', 'CI1 IOP 1 H           A01H1 - C01M2   DEL',
                   'CI1 IOP 1 H           C01M2 - E01M2   ADD', 'CI1 IOP 1 H           C01M2 - A01F1   ADD',
                   'CI1 IOP 2 H           C01N2 - E01N2   DEL', 'CI1 IOP 2 H           C01N2 - A01P1   DEL',
                   'CI1 IOP 2 H           C01N2 - E01N2   ADD', 'CI1 IOP 2 H           C01N2 - A01N1   ADD',
                   'CI1 IOP 4 H           C01P2 - E01P2   DEL', 'CI1 IOP 4 H           C01P2 - A01S1   DEL',
                   'CI1 IOP 4 H           C01P2 - E01P2   ADD', 'CI1 IOP 4 H           C01P2 - A01R1   ADD',
                   'CI1 INIT L            B31P2 - A21D1   DEL', 'CI1 INIT H            B31P2 - A21E1   ADD',
                   'CI1 ADD ACC (1) L     A11V2 - D04D1   DEL', 'CI1 ADD ACC (1) L     D04D1 - D30N1   DEL', '',
                   'CI1 BTS 05 (1) L      D30N1 - A11S2   ADD', 'CI1 BREAK (0) H       D04D1 - F03V2   ADD']])],  # p44
    'CI2': [(1973, 2336, ['* NOTE: 1. MMSW-A00 THRU MMSW-A11 ARE', '           CONNECTED TO EXTERNAL DATA LINES.',
                          '        2. MLSW-B12 THRU MLSW-B23 ARE', '           CONNECTED TO EXTERNAL DATA LINES.',
                          '        3. REPLACE M623 WITH M633 WHEN', '           USING NEG BUS.'])],   # p45
    'CI3': [(3463, 330, ['* NOTE: REPLACE M623 WITH M633', '   WHEN USING NEG. BUS.']),
            (4146, 2462, EPMDIS)],                                                        # p47
    'DBC1': [(4130, 230, ['* NOTES:', "  1. ON PDP-8 POS. BUS COMPUTERS", "     REMOVE 'CI1 ADD ACC (1) L' (D30N1",
                          "     TO D04D1) AND ADD 'CI1 BTS 5 (1) H'", '     (D30N1 TO A11T2) (FPP12-AB) ALSO',
                          '     DO PART OF NOTE 2 DELETE A11V2-', '     D04D1 AND ADD F03V2-D04D1', '     ONLY.',
                          '  2. ON PDP-8 NEG BUS COMPUTERS', '     (FPP12-AN) REPLACE CI1 ADD',
                          '     ACC (0) H WITH CI1 BREAK 0 H.', '     SEE ADD/DELETES ON CI1.'])],   # p49
    'DBC2': [(2860, 2380, DBC2N)],                                                        # p50
    'DBC2-1B': [(2860, 2380, DBC2N)],      # p50 is split over DBC2 and DBC2-1B; the "SEE NOTE 2/3" markers are here
    # 'MU' (module utilization notes sheet) is added below
    'DBC3-1C': [(3870, 2080, ['NOTES: 1. REPLACE M623 WITH M633', '           WHEN USING NEG BUS.', '           (SLOTS C04, F05)',
                              '        2. EPM DISABLE MODULE.', "        3. EPM SIGNALS ONLY; WILL READ 1'S",
                              '           TO AC ON READ STATES WITH NO EPM', '           MODULES.'])],   # p52
    'DBL-1': [(1860, 2360, ['NOTE: IN LOCATION K06, PINS C1, M2', '        AND N2 ' + GND])],        # p54
    'DBL-2': [(4100, 2125, ['NOTE: 1. DBC1 ENAB DATA H QUALIFIES', '          THE OUTPUTS ENAB 1, 2 OR 3',
                            '          H AS QUALIFIED BY THE INPUTS', '          KM2, KN2 OR KP2.'])],   # p54
    'EXT-2': [(3500, 1987, EPMDIS)],                                                       # p62
    'MLS': [(2830, 2703, ['NOTE: IN LOCATIONS N19, N20 AND M20,', '        PINS C1, M2 AND N2 ' + GND])],  # p68
    'MLS1-A': [(2397, 2462, ['NOTE: THESE PINS ' + GND] + ['        ' + p for p in
               'M21N1 N21L1 M22N1 N22L1 M23N1 N23L1 M24N1 N24L1'.split()])],          # p69
    'MLS2-A': [(1606, 2354, ['NOTE: THESE PINS ' + GND] + ['        ' + p for p in
               'M25N1 N25L1 M26N1 N26L1 M27N1 N27L1 M28N1 N28L1'.split()])],          # p70
    'MLS3-A': [(1851, 2335, ['NOTE: THESE PINS ' + GND] + ['        ' + p for p in
               'M29N1 N29L1 M30N1 N30L1 M31N1 N31L1 M32N1 N32L1'.split()])],          # p71
    'MQ-2': [(1860, 2485, ['NOTE: IN LOCATIONS M09 AND M10, PINS', '        C1, M2 AND N2 ' + GND])],    # p76
    'MQG-2': [(2860, 2493, ['NOTE: THESE PINS ' + GND, '        M11N2', '        M12N2', '        M13N2',
                            '        M14N2'])],                                            # p77
    'MXEN': [(1153, 2446, ['NOTE: IN LOCATIONS M15 AND M17, PINS C1,', '        M2 AND N2 ' + GND + '.'])],  # p80
    'RG1': [(440, 2248, ['* NOTE:', '   SIGNALS DEP3 0-B L AND AST3 ENAB SHFT B L', '   WERE SWAPPED SUCH THAT THE LATTER',
                         '   WAS PLACED ON H13 L2 TO REDUCE', '   GATE DELAYS.'])],          # p81
    'RG2': [(3096, 2343, EPMDIS)],                                                         # p82
    'SSG': [(2433, 2630, ['NOTE: IN LOCATION L07, PINS C1, M2 AND', '        N2 ' + GND + '.'])],   # p97
    'STG2': [(3728, 2228, ['NOTE:', '* ADJUST M401 FREQ TO 5 MHZ', '   OR 1 PULSE EVERY 200 N SEC.'])],   # p99
    'TMSC-1': [(2866, 2485, ['NOTE: FOLLOWING PINS ARE', '   GROUNDED: K19E1, L1, S1', '* EPM DISABLE MODULE'])],  # p101
    'IOC-1': [(1780, 2343, ['NOTES:', '   PLACE G717 (ETCH REV B) MODULE', '   IN LAST DEVICE ON POS BUS.'])],  # p109
    'IOC-2': [(3488, 1218, ['(THIS CABLE IS USED WITH PDP8 OR', ' LINC8 COMPUTERS WITH NO DM01)'])],        # p109
}


# The print's note markers ("*", "**", "SEE NOTE n"). MARK slot pad "text": bs2eagle puts the text as near that pin as
# is clear. MARKAT x,y "text": fixed position (beside a dashed M906 box, in source coordinates).
# On the EPM sheets the M906 EPM-disable boxes are not drawn (the module is not fitted with the EPM; its contacts are
# drawn on the base sheets), so the marker names the module contact instead.
def boxmark(path, t, below=None):
    for l in open(path):
        if l.startswith('BOX'):
            x1, y1, x2, y2 = map(int, l.split()[1].split(',') + l.split()[2].split(','))
            out = [('MARKAT', f'{x1 - 45},{(y1 + y2) // 2}', t)]
            if below:
                out.append(('MARKAT', f'{x1 + 30},{y2 + 70}', below))
            return out
    raise SystemExit(f'no BOX in {path}')


MARKS = {   # sheet: [('MARK', 'slot pad', text) | ('TEXT', 'x,y', text) | ('BOX', '', text[, below])]
    'ADEN': [('MARK', 'K26 A1', '* M906 K05'), ('MARK', 'K26 P2', '* M906 K05 P1')],             # p19
    'AMLA': [('MARK', 'K09 H1', '* M906 K05 H2')],                                                # p24
    'ARS1': [('BOX', '', '**')],                                                                  # p26
    'AST3': [('MARK', 'J23 L1', '*')],                                                            # p31
    'CAR6': [('MARK', 'E07 S1', '*')],                                                            # p40
    'CAR8': [('MARK', 'D29 S1', '*'), ('MARK', 'F05 U2', '*')],                                    # p42
    'CI1': [('MARK', 'E04 P1', '*')],                                                             # p43
    'CI1-2': [('MARK', 'B08 B1', '*'), ('MARK', 'A10 F1', '**'), ('MARK', 'A10 N1', '**'),
              ('MARK', 'A10 R1', '**'), ('MARK', 'A11 S2', '**'), ('MARK', 'A21 E1', '**')],     # p44
    'CI2': [('MARK', 'C05 D1', '* SEE NOTE 3')],                                                  # p45
    'CI3': [('MARK', 'F05 P2', '*'), ('BOX', '', '*')],                                           # p47
    'DBC1': [('MARK', 'D04 D1', '* (NOTE 2)'), ('MARK', 'D30 N1', '* (NOTE 1)')],                  # p49
    'DBC2': [('MARKAT', '3000,105', '* SEE NOTE 1'), ('MARKAT', '4300,105', '* SEE NOTE 1')],      # p50
    'DBC2-1B': [('MARKAT', '2200,650', '* SEE NOTE 2'), ('MARKAT', '65,2400', '*'), ('MARKAT', '130,2620', 'SEE NOTE 3')],
    'DBC3-1B': [('MARK', 'H02 AV1', '* SEE NOTE 3')],                                             # p52
    'DBC3-1C': [('MARK', 'F05 D1', '*'), ('BOX', '', '*', 'SEE NOTE 2')],                          # p52
    'DBL-2': [('MARK', 'K02 AD2', 'SEE NOTE 1')],                                                 # p54
    'EXT-2': [('BOX', '', '*')],                                                                  # p62
    'RG1': [('MARK', 'H13 L2', '*')],                                                             # p81
    'RG2': [('BOX', '', '*')],                                                                    # p82
    'STG2': [('MARK', 'C15 D2', '*'), ('MARK', 'C16 B1', '*'), ('MARK', 'C16 E1', '*')],         # p99
    'TMSC-1': [('MARK', 'K08 J2', '* M906 K05 S1'), ('MARK', 'K06 J2', '* M906 K05 N1'),
               ('MARK', 'M07 P1', '* M906 K05 K1'), ('MARK', 'L05 K1', '* M906 K05 E2'),
               ('MARK', 'L07 R2', '* M906 K05 F1'), ('MARK', 'K06 K1', '* M906 K05 R1'),
               ('MARK', 'K27 T2', '* M906 K05 D2')],                                              # p101
    'TMSC-2': [('MARK', 'K21 U2', '* M906 K05 C1'), ('MARK', 'L05 F2', '* M906 K05 A1')],         # p101
}


def apply(path, blocks, marks=()):
    keep, inmarks = [], False
    for l in open(path):                  # drop an earlier notes block and markers block (its TEXT lines too)
        if l.startswith('# DEC print markers'):
            inmarks = True
            continue
        if inmarks and l.startswith('TEXT '):
            continue
        inmarks = inmarks and l.startswith(('MARK', 'TEXT '))
        if not l.startswith(('DECNOTES', 'DECNOTE ', '# DEC print notes', 'MARK ', 'MARKAT ')):
            keep.append(l)
    while keep and not keep[-1].strip():
        keep.pop()
    if marks:
        keep.append('\n# DEC print markers\n')
        for m in marks:
            if m[0] == 'BOX':
                for kw, a, t in boxmark(path, m[2], m[3] if len(m) > 3 else None):
                    keep.append(f'{kw} {a} "{t}"\n')
            else:
                keep.append(f'{m[0]} {m[1]} "{m[2]}"\n')
    if blocks:
        keep.append('\n# DEC print notes (verbatim from the print; drawn on layer 97 Info)\n')
    for x, y, lines in blocks:
        keep.append(f'DECNOTES {x},{y}\n')
        keep += [f'DECNOTE "{t}"\n' for t in lines]
    open(path, 'w').write(''.join(keep))


NOTES['TMSC-2'] = [(2866, 2485, EPMDIS)]
NOTES['MU'] = MU        # p101 is split; its markers are on both halves
n = 0
for sheet in sorted(set(NOTES) | set(MARKS)):
    for pre in (EPM, BASE):                     # the -AE source and, where there is one, the -AB extract
        p = pre + sheet + '.txt'
        if os.path.exists(p):
            apply(p, NOTES.get(sheet, []), MARKS.get(sheet, [])); n += 1
blocks = NOTES
print(f'{n} sources, {len(NOTES)} sheets, {sum(len(b) for b in NOTES.values())} blocks')
