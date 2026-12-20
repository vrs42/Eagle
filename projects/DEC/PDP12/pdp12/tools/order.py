#!/usr/bin/env python3
"""Print schematic paths in print-set order.

usage: order.py SCHDIR SOURCE.txt...

Each transcription names its sheet on the SHEET line and its place in the print set
in a "PDF page N" comment; the schematics in SCHDIR are listed in page order (sheets
without a page go last, alphabetically), ready to pass to merge.py.
"""
import os
import re
import sys


def main():
    schdir, sources = sys.argv[1], sys.argv[2:]
    page = {}
    for src in sources:
        text = open(src).read()
        m = re.search(r'^SHEET\s+(\S+)', text, re.M)
        p = re.search(r'PDF page (\d+)', text)
        if m:
            page[m.group(1)] = int(p.group(1)) if p else 10 ** 6
    schs = [f for f in os.listdir(schdir) if f.endswith('.sch')]
    schs.sort(key=lambda f: (page.get(f[:-4], 10 ** 6), f))
    for f in schs:
        print(os.path.join(schdir, f))


if __name__ == '__main__':
    main()
