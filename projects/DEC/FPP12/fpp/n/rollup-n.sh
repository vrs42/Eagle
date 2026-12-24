#!/bin/sh
# rollup-n.sh - build the FPP12 (non-A) merged draft (run from anywhere)
# The FPP12 sheet sources are made, not edited: tools/make_n.py copies the FPP12A sources of the shared drawings and
# applies fpp/n/n-edits.txt (fpp/n/src, srclist-N.txt). Edit those two and rerun this.
set -e
cd "$(dirname "$0")/../.."
export BS_SOURCE="FPP12 drawings (FPP12-0 set, Sep 73)"
python3 -I tools/make_n.py fpp/a/epm/srclist-AE.txt fpp/n/src > fpp/n/srclist-N.txt
echo fpp/n/FPP12-0-MU.txt >> fpp/n/srclist-N.txt          # hand-written notes sheet, last
mkdir -p fpp/n/sch fpp/n/merge
for f in $(cat fpp/n/srclist-N.txt); do python3 -I tools/bs2eagle.py $f lbrnew/dec-m.lbr fpp/n/sch > /dev/null; done
python3 -I tools/batchcheck.py lbrnew/dec-m.lbr $(cat fpp/n/srclist-N.txt) > fpp/n/batchcheck-N.txt
T=$(mktemp -d); i=0; L=""
for f in $(cat fpp/n/srclist-N.txt); do i=$((i+1)); n=$(grep -m1 '^SHEET' $f | awk '{print $2}')
  sed "s/\"SUPPLY_/\"S${i}_SUPPLY_/g" fpp/n/sch/$n.sch > $T/$n.sch; L="$L $T/$n.sch"; done
python3 -I tools/merge.py $T/m.sch fpp/n/merge/merge-report.txt $L
PDP12_ROWS=ABCDEFHJ IDX_SLOTS=32 IDX_MACHINE=FPP12 \
IDX_SOURCE="the FPP12 print set (Sep 73).  PG = FPP12_schem_Sep73 PDF page." \
  python3 -I tools/add_index.py $T/m.sch fpp/n/merge/FPP12-N-draft.sch lbrnew/dec-m.lbr $(cat fpp/n/srclist-N.txt)
# ERC approvals: the owner's FPP12 ones once an Eagle-saved draft is extracted (merge/approvals-N.tsv), else
# the -AB ones (approvals.py drops those that no longer apply); then 202s for NC inputs, 114s for unplaced gates
A=fpp/n/merge/approvals-N.tsv; [ -f $A ] || A=fpp/n/merge/approvals-from-AB.tsv   # the -AB ones, sheet names mapped to FPP12-0-x
D=fpp/n/merge/FPP12-N-draft.sch
python3 -I tools/approvals.py apply $D $A $D fpp/n/merge/approvals-report.txt > /dev/null
python3 -I tools/approve_nc.py $D $D fpp/n/merge/approve-nc-report.txt $(cat fpp/n/srclist-N.txt) > /dev/null
L=fpp/n/merge/FPP12-N-eagle-saved.sch; [ -f $L ] || L=fpp/a/ab/merge/FPP12A-AB-eagle-saved.sch
python3 -I tools/approve_unplaced.py $L $D $D fpp/n/merge/approve-unplaced-report.txt > /dev/null
python3 -I tools/erc.py $D fpp/n/merge/erc-report.txt
rm -rf $T
grep -E '^(SLOT TYPE|PINS USED|GATES DRAWN|SIGNALS DRIVEN ON|SIGNALS USED BUT)' fpp/n/batchcheck-N.txt
grep -E '^[A-Z].*\([0-9]+\)$' fpp/n/merge/erc-report.txt
python3 -I tools/rows_backplane_scr.py $D fpp/n/merge/FPP12-N-backplane.scr
