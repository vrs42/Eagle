#!/bin/sh
# rollup-ae.sh - build the FPP12A full (-AE, with EPM) merged draft (run from anywhere)
# Sheet list (the module utilization notes sheet MU last, so the logic sheets keep their numbers): base sheets (fpp/a/srclist.txt) minus the -AB extracts a full EPM sheet replaces, plus fpp/a/epm/src.
set -e
cd "$(dirname "$0")/../../.."
export BS_SOURCE="FPP12A drawings (FPP12-A set, Sep 73)"
EX=""; for f in fpp/a/epm/src/*.txt; do b=$(basename $f .txt); EX="$EX ${b%-[0-9]}"; done
{ for f in $(cat fpp/a/srclist.txt); do b=$(basename $f .txt); skip=0
    for e in $EX; do [ "$b" = "$e" ] && skip=1; done; [ $skip = 0 ] && echo $f; done; ls fpp/a/epm/src/*.txt; } |
  python3 -c "import sys,os;l=[x.strip() for x in sys.stdin];print('\n'.join(sorted(l,key=lambda p:(os.path.basename(p)=='FPP12-A-MU.txt',os.path.basename(p)[:-4].replace('-','~')))))" > fpp/a/epm/srclist-AE.txt
for f in $(cat fpp/a/epm/srclist-AE.txt); do d=$(dirname $(dirname $f))/sch; python3 -I tools/bs2eagle.py $f lbrnew/dec-m.lbr $d > /dev/null; done
python3 -I tools/batchcheck.py lbrnew/dec-m.lbr $(cat fpp/a/epm/srclist-AE.txt) > fpp/a/epm/batchcheck-AE.txt
T=$(mktemp -d); i=0; L=""
for f in $(cat fpp/a/epm/srclist-AE.txt); do i=$((i+1)); n=$(grep -m1 '^SHEET' $f | awk '{print $2}'); d=$(dirname $(dirname $f))/sch
  sed "s/\"SUPPLY_/\"S${i}_SUPPLY_/g" $d/$n.sch > $T/$n.sch; L="$L $T/$n.sch"; done
python3 -I tools/merge.py $T/m.sch fpp/a/epm/merge/merge-report.txt $L
PDP12_ROWS=ABCDEFHJKLMN IDX_SLOTS=32 IDX_MACHINE=FPP12A \
IDX_SOURCE="the FPP12A print set (Sep 73), full -AE form with EPM.  PG = FPP12A_schem_Sep73 PDF page." \
  python3 -I tools/add_index.py $T/m.sch fpp/a/epm/merge/FPP12A-AE-draft.sch lbrnew/dec-m.lbr $(cat fpp/a/epm/srclist-AE.txt)
# ERC approvals: the owner's (epm/merge/approvals-AE.tsv once an Eagle-saved -AE draft has been extracted with
# approvals.py extract; until then the -AB ones), then 202s for inputs the sources mark NC (bare on the print),
# then 114s for the inputs of unplaced gates (anchor offsets learnt from the last Eagle-saved draft)
A=fpp/a/epm/merge/approvals-AE.tsv; [ -f $A ] || A=fpp/a/merge/approvals-AB.tsv
D=fpp/a/epm/merge/FPP12A-AE-draft.sch
python3 -I tools/approvals.py apply $D $A $D fpp/a/epm/merge/approvals-report.txt > /dev/null
python3 -I tools/approve_nc.py $D $D fpp/a/epm/merge/approve-nc-report.txt $(cat fpp/a/epm/srclist-AE.txt) > /dev/null
L=fpp/a/epm/merge/FPP12A-AE-eagle-saved.sch; [ -f $L ] || L=fpp/a/merge/FPP12A-AB-draft.sch
python3 -I tools/approve_unplaced.py $L $D $D fpp/a/epm/merge/approve-unplaced-report.txt > /dev/null
python3 -I tools/erc.py $D fpp/a/epm/merge/erc-report.txt
rm -rf $T
grep -E '^(SLOT TYPE|PINS USED|GATES DRAWN|SIGNALS DRIVEN ON|SIGNALS USED BUT)' fpp/a/epm/batchcheck-AE.txt
grep -E '^[A-Z].*\([0-9]+\)$' fpp/a/epm/merge/erc-report.txt
# board placement script (run in the Eagle board after "board" from the schematic)
python3 -I tools/rows_backplane_scr.py $D fpp/a/epm/merge/FPP12A-AE-backplane.scr
