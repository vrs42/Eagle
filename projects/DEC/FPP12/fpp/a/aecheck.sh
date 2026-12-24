#!/bin/sh
# aecheck.sh - batchcheck the full -AE set: base sheets, minus the -AB extracts that a full EPM sheet replaces,
# plus every full EPM sheet in epm/src.  Writes fpp/a/epm/batchcheck-AE.txt
cd "$(dirname "$0")/../.."
EX=""
for f in fpp/a/epm/src/*.txt; do b=$(basename $f .txt); b=${b%-[0-9]}; EX="$EX $b"; done
L=""
for f in $(cat fpp/a/srclist.txt); do b=$(basename $f .txt); skip=0
  for e in $EX; do [ "$b" = "$e" ] && skip=1; done; [ $skip = 0 ] && L="$L $f"; done
python3 -I tools/batchcheck.py lbrnew/dec-m.lbr $L fpp/a/epm/src/*.txt > fpp/a/epm/batchcheck-AE.txt
grep -E '^(SLOT TYPE|PINS USED|GATES DRAWN|SIGNALS DRIVEN ON|SIGNALS USED BUT)' fpp/a/epm/batchcheck-AE.txt
