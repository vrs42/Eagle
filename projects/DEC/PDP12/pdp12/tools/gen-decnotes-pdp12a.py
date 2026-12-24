#!/usr/bin/env python3
"""Add the print's notes and markers to the older PDP-12 (Mar 69 Vol III) sheet sources in old/src.
The Mar 69 pages were checked one by one against the Jun 72 notes (gen-decnotes-pdp12.py): a sheet gets the Jun 72
block where the Mar 69 page prints the same note, and nothing where it does not. Differences found:
  CIN (p41)  no note.            CPS (p43)  only the SKH CLR SKIPS note; the DM01 change list is not there.
  ICB (p51)  only the FPP12 ground-wire note; the M906 terminator note is not there.
  DSX (p149) no "** USED WITH VC12-S OPTION" line.   YAD (p207), YADC (p210)  no note.
  DTTI (p172), DTTO (p173): the boxed "STOP BIT SELECTOR SWITCH" text is handwritten on the copy (a pen note), left out.
usage: python3 tools/gen-decnotes-pdp12a.py   (from the project root)"""
import importlib.util
import os
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decnotes_lib import apply  # noqa: E402

spec = importlib.util.spec_from_file_location('g72', os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                                 'gen-decnotes-pdp12.py'))
g72 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g72)


def sheet(path):
    return re.search(r'^SHEET\s+(\S+)', open(path).read(), re.M).group(1)


NOTES72 = {sheet(f): b for f, b in g72.NOTES.items()}
MARKS72 = {sheet(f): b for f, b in g72.MARKS.items()}
NOTES72.pop('EP12-0-CIN')
NOTES72['EP12-0-CPS'] = NOTES72['EP12-0-CPS'][:1]
NOTES72['EP12-0-ICB'] = NOTES72['EP12-0-ICB'][:1]
x, y, lines = NOTES72['VC12-0-DSX'][0]
NOTES72['VC12-0-DSX'] = [(x, y, [l for l in lines if not l.startswith('**')])]
NOTES72.pop('AD12-0-YAD')
NOTES72.pop('AD12-0-YADC')
MARKS72.pop('EP12-0-CPS')           # the ** / *** marks go with the DM01 list
MARKS72.pop('AD12-0-YADC')          # its marker goes with the M7600 note, not on the Mar 69 page

if __name__ == '__main__':
    n = 0
    for f in open('old/srclist.txt').read().split():
        s = sheet(f)
        if s in NOTES72 or s in MARKS72:
            apply(f, NOTES72.get(s, []), MARKS72.get(s, []))
            n += 1
    print(f'{n} sources')
