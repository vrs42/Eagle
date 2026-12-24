#!/usr/bin/env python3
"""Add the print's own notes (DECNOTES/DECNOTE) and note markers (MARK/MARKAT) to the PDP-12 (Jun 72 Vol III) sheet
sources, read from the page images of DEC-12-HR1B-D. Rerunnable: earlier notes/markers blocks are replaced.
Coordinates are the note's top left on the print (5100 x 3300); bs2eagle moves a block to the nearest clear spot.
"?" marks characters the scan does not show; the print's slashed zero is written 0.
usage: python3 tools/gen-decnotes-pdp12.py   (from the project root)"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decnotes_lib import apply  # noqa: E402


def at(fx, fy):
    return int(fx * 5100), int(fy * 3300)


KF12P28 = ['* M906 INSTALLED IN P28', '  WHEN KF12 NOT INSTALLED']
DP12TT = ['USE A W076 TELETYPE MODULE WITH DP12-A OPTION.', 'WITH DP12-B OPTION USE M850 LEVEL CONVERTER.',
          'WHEN NEITHER CONNECTOR IS INSERTED, INSTALL', 'G700YA DATAPHONE DISABLE MODULE TO PREVENT',
          'SPURIOUS INTERRUPTS CAUSED BY FLOATING DTTI DATA L.']

NOTES = {   # source file: [(x, y, [lines])], PDF page in the comment
    'b6/EP12-0-CIN.txt': [(*at(.71, .695), ['*NOTE:  THIS SIGNAL IS CONNECTED TO', "        THE 'IP' LIGHT ON THE CONSOLE",
                                            '        LIGHT PANEL.'])],                                    # p44
    'b2/EP12-0-CPS.txt': [(*at(.48, .744), ['*NOTE: SKH CLR SKIPS L SERVES', '       NO LOGICAL PURPOSE HERE EXCEPT',
                                            '       FOR POWER CLEAR. THIS CLEARS', '       COMMON WITH FLIP FLOP ON SKH',
                                            '       PRINT.']),
                          (*at(.636, .763), ["NOTE:  PDP12'S WITH DM01'S PERFORM", '       THE FOLLOWING CHANGES:',
                                             '  **  REPLACE WITH CPTP TP3 H', '  *** REPLACE WITH CPTP TP3 L'] +
                           ['        ' + l for l in ['H35H2-J10P1  DEL', 'J10P1-J04K1  DEL', 'H35H2-J04K1  ADD',
                                                     'J04P1-J10P1  ADD', 'J21D2-H34K1  DEL', 'J21D2-J09E1  ADD',
                                                     'K04K1-J09H1  DEL', 'K04K1-L33B1  DEL', 'L33B1-J09H1  ADD',
                                                     'K04K1-J21D2  ADD']])],                          # p46
    'b2/EP12-0-CPT.txt': [(*at(.78, .687), ['NOTE:', '  * THIS SIGNAL PERMITS AN I/O DEVICE',
                                            '    TO PAUSE THE CPU IF GROUND WIRE', '    IS REMOVED FROM N16V2.  DATA',
                                            '    BREAKS AND TAPE BREAKS ARE', '    STILL PERMITTED.'])],      # p47
    'b2/EP12-0-CPTP.txt': [(*at(.715, .688), ['NOTE:', '    BY TURNING G718 MODULE OVER THE SYSTEM',
                                              '    WILL OPERATE APPROX 150 NSECS FASTER. THIS',
                                              '    SPEED IS BEYOND GUARANTEED OPERATION BUT',
                                              '    POTENTIALLY USEFUL FOR SPECIAL MAINTENANCE',
                                              '    BROKEN LINES INDICATE CONNECTION WHEN MODULE IS INVERTED.'])],   # p48
    'b6/EP12-0-ICB.txt': [(*at(.40, .50), ['NOTE:', '    IF AN FPP12 IS NOT', '    USED, ADD GROUND WIRE',
                                           '    N16V2 TO N19T1.  IF', '    FPP12 IS ADDED', '    TO BUS, GROUND',
                                           '    MUST BE REMOVED.']),
                          (*at(.797, .657), ['* PLACE A M906 CABLE TERMINATOR', '  MODULE AT THE END OF THIS BUS',
                                             '  WHEN USING A MM8I. ADD +5V TO', '  THE RESPECTIVE MODULE SLOT.',
                                             '  (A32A2 OR D32A2)'])],                               # p54
    'b3/EP12-0-IOA.txt': [(*at(.156, .74), ["NOTE:", "    ALL SIGNALS STARTING WITH 'EXT' COME",
                                            '    FROM THE EXTERNAL IO BUS. THE CABLES',
                                            '    ARE SHOWN ON DRAWING ICB. SEE DRAWING',
                                            '    IOB FOR DESCRIPTION OF M516 INPUTS.'])],                 # p57
    'b3/EP12-0-IOB.txt': [(*at(.128, .647), ['NOTE:', '    THE FIRST INPUT OF A M516 IS CLAMPED AT',
                                             '    GND AND +3V. IN ADDITION, THIS INPUT IS',
                                             '    SUPPLIED WITH 220 OHMS TO +5V. THE',
                                             '    SECOND INPUT IS EFFECTIVELY A 500 OHMS',
                                             '    TO 3.3V. BOTH THE FIRST AND SECOND INPUTS',
                                             '    ARE USED FOR COLLECTOR ORED BUS INPUTS',
                                             '    THIRD AND FORTH M516 INPUTS ARE STD TTL', '    GATE INPUTS.']),
                          (*at(.593, .671), ['NOTE:', "    ALL SIGNALS PREFIXED WITH 'EXT' AS WELL",
                                             '    AS IOB DATA IN, IOB CA INCREMENT, AND THE',
                                             '    IOB XL SIGNALS COME FROM THE EXTERNAL IO',
                                             '    BUS. THE CABLE CONNECTIONS ARE SHOWN ON', '    DRAWING ICB.'])],   # p58
    'b3/EP12-0-IOO.txt': [(*at(.765, .698), ['NOTE:', '    THESE TWO INITIALIZE SIGNALS ARE',
                                             '    LOGICALLY IDENTICAL BUT GO OUT ON', '    SEPARATE WIRES.'])],     # p60
    'b6/EP12-0-IPC.txt': [(*at(.088, .775), ['* USE M906 IF SYSTEM', '  DOES NOT HAVE TAPES.']),
                          (*at(.655, .72), ['* ADD GND DISABLE', '  WIRE FOR PDP-12C', '  SYSTEMS ONLY WHICH',
                                            '  DO NOT HAVE VC12 SCOPE', '  CONTROL.'])],                    # p62
    'b1/EP12-0-PRG.txt': [(*at(.748, .654), KF12P28)],                                                    # p74
    'b6/EP12-0-SRF.txt': [(*at(.521, .695), ['* KF12 OPTION', '** M906 INSTALLED IN P28',
                                             '   WHEN KF12 NOT INSTALLED.'])],                              # p84
    'b7/EM12-0-MCS.txt': [(*at(.10, .8991), ['* USE G020 ONLY IF MC12 IS NOT INSTALLED'])],                  # p105
    'b7/EM12-0-MCT.txt': [(*at(.555, .853), ['* USE ONLY IF MC12', '  IS INSTALLED'])],                     # p106
    'b9/TC12-0-LCS.txt': [(*at(.75, .736), ['NOTE:', '    STATE CHANGES ON TRAILING', '    EDGE OF CHANGE STATE PULSE'])],   # p125
    'b9/TC12-0-LTD.txt': [(*at(.106, .13), ['               DELAY SETTINGS',
                                            'DELAY   TU55     TOLL.    SWITCH SET *',
                                            'TTOK    40 USEC  +- 4       5',
                                            'ACIP    180 MSEC +- 20      1',
                                            'XTLX    7 USEC   +- 1       5',
                                            'TAPE    300 MSEC +- 50      1',
                                            'FAIL',
                                            'MARK    7.5 USEC +- 0.3     5',
                                            'CLOCK']),
                          (*at(.106, .295), ['* ON M307 REV.B AND', '  GREATER-SEE', '  B-CS-M307-0-1',
                                             '  FOR DETAILS.'])],                                    # p135
    'b9/TC12-0-LTMR.txt': [(*at(.106, .095), ['MSC 3 TAC TO AC', 'MSC I 3 AC TO TMA SETUP', '',
                                              '          IOT 6151',
                                              'AC BIT  FUNCTION',
                                              '  0     TO MAINT INST REG', '  1     TO MAINT INST REG',
                                              '  2     TO MAINT INST REG', '  3     TO MAINT INST REG',
                                              '  4     CLEAR TAPE DONE', '  5     SKIP ON TAPE DONE',
                                              '  6     GENERATE TT0', '  7     GENERATE TT3',
                                              '  8     SIMULATE MARK INPUT', '  9     SIMULATE DATA 1 INPUT',
                                              ' 10     SIMULATE DATA 2 INPUT', ' 11     SIMULATE DATA 3 INPUT']),
                           (*at(.30, .095), ['          IOT 6152',
                                             'AC BIT  FUNCTION',
                                             '  0     TAPE PRESET', '  1     SHIFT RWB', '  2     TB TO RWB',
                                             '  3     TB + TAC TO TAC', '  4     0 TO TAPE WORD FF',
                                             '  5     SET 8 TAPE', '  6     SET UNIT 1', '  7     SET BKWRD',
                                             '  8     SET WRITE SYNC', '  9     SET 8 TAPE MOTN',
                                             ' 10     SET 8 WRITE', ' 11']),
                           (*at(.48, .095), ['               IOT 6154',
                                             'CONTENTS MAINT',
                                             'INST     REG     ACTION',
                                             '000      0       AC TO TB', '000      1       AC TO TBN',
                                             '001      0       AC TO TAC', '001      1       AC TO TMA',
                                             '010      0       TMA SETUP TO AC', '010      1       TBN TO AC',
                                             '011      0       TB TO AC', '011      1       RWB TO AC',
                                             '100      0       MARK WINDOW TO AC', '100      1       STATES TO AC',
                                             '101      0       UNITS + MTN TO AC', '101      1       TINST TO AC',
                                             '110      0       MISC STATUS 1 TO AC', '110      1       MISC STATUS 2 TO AC',
                                             '111      0       TMA TO AC', '111      1       NOT USED'])],      # p137
    'b9/TC12-0-LTS.txt': [(*at(.143, .46), ['* SEE DWG LTD', '  FOR FREQUENCY']),
                          (*at(.734, .469), ['NOTE:', '    LMU FAIL SET MTN SERVES NO LOGICAL',
                                             '    FUNCTION FOR LC 01 AND LC 00'])],                    # p145
    'b14/VC12-0-DSX.txt': [(*at(.60, .80), ['NOTE: HQ POWER FOR THIS MODULE', '      AND E,F 36 IS DERIVED FROM HQ',
                                            '      POWER SUPPLY SHOWN ON AD12-0-YAD', '*  AG783 CABLE ASSY. MAY',
                                            '   ALSO BE USED.', '** USED WITH VC12-S OPTION'])],            # p153
    'b14/VC12-C-COL.txt': [(*at(.707, .419), ['NOTE:', '    HAND WIRING LIST BELOW REQUIRED',
                                              '    BEFORE INSTALLING INTO THE PDP-12']),
                           (*at(.35, .557), ['                    WIRE LIST',
                                             'SIGNAL           FROM    TO      ADD  DELETE',
                                             'DSC 503 INTEN L  M02B2   M03N2         X',
                                             'GND              R40U2   R40C2         X',
                                             'DSC BUSY H       D39U1   D37N2         X',
                                             '+3V              H01R2   H03R2         X',
                                             'INS N EQ 07 H    L29P1   M02B2   X',
                                             'INS N EQ 06 H    L39H1   H01U2   X',
                                             'INS N EQ 06 H    D36R2   R40U2   X',
                                             'SKL I SENSE L    K40K1   H01R2   X',
                                             'DSC BUSY H       D39U1   D36L1   X'])],                     # p156
    'b11/KF12-0-CON.txt': [(*at(.277, .663), ['** NOTE', '   1. TRAILING EDGE OF API ADD ACC(0)L',
                                              '      SETS BRK DONE FLOP.', '   * M906 INSTALLED IN P28',
                                              '     WHEN KF12 NOT INSTALLED.'])],                       # p166
    'b11/KF12-0-MUX.txt': [(*at(.129, .637), ['NOTE:', '1. * M906 INSTALLED IN P28 WHEN', '     KF12 NOT INSTALLED.',
                                              '2. ** CABLE FROM DM04.'])],                              # p169
    'b11/KF12-0-PA1.txt': [(*at(.797, .306), ['* NOTE:', "    M192 'ENCODER'", '    CHARACTERISTICS:',
                                              "(1) 'E OUT' IS LOW WHEN ALL", '    INPUTS ARE HIGH.',
                                              "(2) WHEN 'E IN' IS HIGH ALL", '    OUTPUTS ARE HIGH.'])],     # p172
    'b11/KF12-0-PA2.txt': [(*at(.785, .653), ['* NOTE:', '  M238 CHARACTERISTICS.', '  I/O PRESET SETS ALL OUTPUTS LOW',
                                              "  WHICH IS LEVEL '17' OR", '  MACHINE LEVEL.'])],               # p173
    'b13/XY12-0-PCL.txt': [(*at(.863, .714), ['NOTE: SKIP AND INT', '      REQUESTS ARE OPEN', '      COLLECTOR OUTPUT'])],   # p196
    'b17/DP12-0-DTTC.txt': [(*at(.306, .466), ['DP12-A',
                                               '    WHEN THE DP12 IS USED TO DRIVE A',
                                               '    TELETYPE AT 110 BAUD, THE M405 (N11)',
                                               '    AND M216 (N12) ARE NOT USED.  G718',
                                               '    MODULE IS PLACED IN SLOT N11 THEREBY',
                                               '    CONNECTING THE PDP-12 TELETYPE TO',
                                               '    THE DP12 INPUT AND OUTPUT MODULES.',
                                               'DP12-B',
                                               '    WHEN THE DP12 IS USED AT OTHER',
                                               '    BAUD RATES (UP TO 10,000 BAUD) THE',
                                               '    CRYSTAL CLOCK (M405, N11) IS SELECTED',
                                               '    TO BE 128 TIMES THE BAUD RATE.',
                                               '    FOR BAUD RATES BETWEEN 10,000 TO',
                                               '    100,000 THE WIRE FROM N12L2 TO N12M1',
                                               '    IS REMOVED AND A WIRE IS ADDED FROM',
                                               '    N12L2 TO N11D2.  THE CRYSTAL RATE IS',
                                               '    THEN SELECTED TO BE 16 TIMES THE BAUD',
                                               '    RATE.',
                                               '    USE CABLE BC01A-25 FOR INTER-CONNECTION',
                                               '    TO DATAPHONE.'])],                                # p202
    'b17/DP12-0-DTTI.txt': [(*at(.518, .857), ['NOTE: ' + DP12TT[0]] + ['      ' + l for l in DP12TT[1:]])],     # p203
    'b17/DP12-0-DTTO.txt': [(*at(.70, .06), ['* NOTE: ' + DP12TT[0]] + ['        ' + l for l in DP12TT[1:]])],   # p204
    'b16/KW12-0-CLTB.txt': [(*at(.839, .648), ['NOTE: DECADE COUNT SEQUENCE'] + ['           ' + q for q in
                             '0110 0111 1000 1001 1010 1011 1100 1101 1110 1111 0000'.split()])],          # p221
    'b10/TC12-F-LTP8.txt': [(*at(.402, .70), ['          IOT 6152',
                                              'AC BIT    FUNCTIONS',
                                              'AC 4(1)   CLEAR BLOCK',
                                              'AC 5(1)',
                                              '          SET BACKWARD',
                                              'AC 6(1)   SELECT UNIT 1',
                                              'AC 7(1)   SET FORWARD',
                                              'AC 9(1)   SET 8 MOTION & FORWARD IF MOTION=0',
                                              'AC 10(1)  SEL 8 TAPE AND AC 11 -> WRITE',
                                              'SKL 14 = SKIP ON 8 BLOCK',
                                              'SKL 17 = SKIP ON 8 WORD',
                                              'TAPE PRESET = 0 -> WRITE',
                                              '              0 -> MOTION',
                                              '              DESELECT 8 TAPE'])],                       # p232
    'b15/AD12-0-YAD.txt': [(*at(.507, .732), ["* AD12'S PRE-WIRED TO EM12 REV.V", '  OR HIGHER USES A905 INSTEAD',
                                              '  OF A404.'])],                                           # p234
    'b15/AD12-0-YADA.txt': [(*at(.162, .74), ['* WHEN PREAMPS ARE NOT USED;', '  SUCH AS WITH THE AGL2;',
                                              '  CABLE IS A W021 OR EQUIVALENT.'])],                     # p235
    'b15/AD12-0-YADB.txt': [(*at(.146, .81), ['* WHEN PREAMPS ARE NOT USE -', '  SUCH AS WITH THE AGL2 -',
                                              '  CABLE IS A W021 OR EQUIVALENT.'])],                     # p236
    'b15/AD12-0-YADC.txt': [(*at(.095, .745), ["* AD12'S PRE-WIRED TO EM12 REV. U OR LOWER",
                                               '  USE M160 INSTEAD OF M7600.'])],                         # p237
}

MARKS = {   # source file: [('MARK', 'slot pad', text) | ('MARKAT', 'x,y', text) | ('BOX', '', text[, below])]
    'b11/KF12-0-PA1.txt': [('MARK', 'P39 S1', '*'), ('MARK', 'P39 J1', '*')],                     # p172, at the M192s
    'b11/KF12-0-PA2.txt': [('MARK', 'R36 M1', '*')],                                             # p173, at the M238
    'b2/EP12-0-CPS.txt': [('MARK', 'J10 P1', '**'), ('MARK', 'J21 D2', '***'),                 # p46, DM01 changes
                          ('MARK', 'K04 K1', '***')],
    'b14/VC12-0-DSX.txt': [('MARK', 'F38 D2', '*'), ('MARK', 'F39 D2', '*')],                     # p153, *W028
    'b15/AD12-0-YADA.txt': [('MARK', 'F32 V1', '*')],                                            # p235, * G783
    'b15/AD12-0-YADB.txt': [('MARK', 'F31 V1', '*'), ('MARK', 'F30 V1', '*')],                    # p236, * G783
    'b15/AD12-0-YADC.txt': [('MARK', 'C36 L2', '*')],                                            # p237, M7600*
}

if __name__ == '__main__':
    n = 0
    for f in sorted(set(NOTES) | set(MARKS)):
        apply(f, NOTES.get(f, []), MARKS.get(f, []))
        n += 1
    print(f'{n} sources, {sum(len(b) for b in NOTES.values())} blocks, '
          f'{sum(len(m) for m in MARKS.values())} markers')
