#!/bin/sh
# rollup-ab.sh - build the FPP12A -AB (no EPM) merged draft from the full -AE sources (run from anywhere)
# The -AB sheet sources are made, not edited: tools/ab_extract.py filters every -AE source to the slots fitted on an
# -AB (fpp/a/ab/src, srclist-AB.txt). Edit the -AE sources (fpp/a/src, fpp/a/epm/src) and rerun this.
set -e
cd "$(dirname "$0")/../../.."
export BS_SOURCE="FPP12A drawings (FPP12-A set, Sep 73)"
sh fpp/a/epm/rollup-ae.sh > /dev/null           # refreshes srclist-AE.txt (and the -AE draft)
python3 -I tools/ab_extract.py fpp/a/epm/srclist-AE.txt fpp/a/ab/src > fpp/a/ab/srclist-AB.txt 2> fpp/a/ab/dropped-sheets.txt
mkdir -p fpp/a/ab/sch fpp/a/ab/merge
for f in $(cat fpp/a/ab/srclist-AB.txt); do python3 -I tools/bs2eagle.py $f lbrnew/dec-m.lbr fpp/a/ab/sch > /dev/null; done
python3 -I tools/batchcheck.py lbrnew/dec-m.lbr $(cat fpp/a/ab/srclist-AB.txt) > fpp/a/ab/batchcheck-AB.txt
T=$(mktemp -d); i=0; L=""
for f in $(cat fpp/a/ab/srclist-AB.txt); do i=$((i+1)); n=$(grep -m1 '^SHEET' $f | awk '{print $2}')
  sed "s/\"SUPPLY_/\"S${i}_SUPPLY_/g" fpp/a/ab/sch/$n.sch > $T/$n.sch; L="$L $T/$n.sch"; done
python3 -I tools/merge.py $T/m.sch fpp/a/ab/merge/merge-report.txt $L
PDP12_ROWS=ABCDEFHJKL IDX_SLOTS=32 IDX_MACHINE=FPP12A \
IDX_SOURCE="the FPP12A print set (Sep 73), -AB form (no EPM).  PG = FPP12A_schem_Sep73 PDF page." \
  python3 -I tools/add_index.py $T/m.sch fpp/a/ab/merge/FPP12A-AB-draft.sch lbrnew/dec-m.lbr $(cat fpp/a/ab/srclist-AB.txt)
# ERC approvals: the owner's -AB ones once an Eagle-saved -AB draft is extracted (ab/merge/approvals-AB.tsv), else
# the -AE ones (approvals.py drops those that no longer apply); then 202s for NC inputs, 114s for unplaced gates
A=fpp/a/ab/merge/approvals-AB.tsv; [ -f $A ] || A=fpp/a/epm/merge/approvals-AE.tsv
D=fpp/a/ab/merge/FPP12A-AB-draft.sch
python3 -I tools/approvals.py apply $D $A $D fpp/a/ab/merge/approvals-report.txt > /dev/null
python3 -I tools/approve_nc.py $D $D fpp/a/ab/merge/approve-nc-report.txt $(cat fpp/a/ab/srclist-AB.txt) > /dev/null
L=fpp/a/ab/merge/FPP12A-AB-eagle-saved.sch; [ -f $L ] || L=fpp/a/epm/merge/FPP12A-AE-eagle-saved.sch
python3 -I tools/approve_unplaced.py $L $D $D fpp/a/ab/merge/approve-unplaced-report.txt > /dev/null
python3 -I tools/erc.py $D fpp/a/ab/merge/erc-report.txt
rm -rf $T
cat fpp/a/ab/dropped-sheets.txt | wc -l
grep -E '^(SLOT TYPE|PINS USED|GATES DRAWN|SIGNALS DRIVEN ON|SIGNALS USED BUT)' fpp/a/ab/batchcheck-AB.txt
grep -E '^[A-Z].*\([0-9]+\)$' fpp/a/ab/merge/erc-report.txt
python3 -I tools/rows_backplane_scr.py $D fpp/a/ab/merge/FPP12A-AB-backplane.scr
