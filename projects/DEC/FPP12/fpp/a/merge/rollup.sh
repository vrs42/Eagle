#!/bin/sh
# rollup.sh - rebuild the FPP12A -AB merged draft (run from the project root)
set -e
export BS_SOURCE="FPP12A drawings (FPP12-A set, Sep 73)"
ls fpp/a/src/*.txt | python3 -c "import sys;l=[x.strip() for x in sys.stdin];print('\n'.join(sorted(l,key=lambda p:p[:-4].replace('-','~'))))" > fpp/a/srclist.txt
for f in $(cat fpp/a/srclist.txt); do python3 -I tools/bs2eagle.py $f lbrnew/dec-m.lbr fpp/a/sch > /dev/null; done
python3 -I tools/batchcheck.py lbrnew/dec-m.lbr $(cat fpp/a/srclist.txt) > fpp/a/batchcheck-report.txt
T=$(mktemp -d); i=0; L=""
for f in $(cat fpp/a/srclist.txt); do i=$((i+1)); n=$(grep -m1 '^SHEET' $f | awk '{print $2}')
  sed "s/\"SUPPLY_/\"S${i}_SUPPLY_/g" fpp/a/sch/$n.sch > $T/$n.sch; L="$L $T/$n.sch"; done
python3 -I tools/merge.py $T/m.sch fpp/a/merge/merge-report.txt $L
sed -i "s#$T/#fpp/a/sch/#g" fpp/a/merge/merge-report.txt
PDP12_ROWS=ABCDEFHJKL IDX_SLOTS=32 IDX_MACHINE=FPP12A \
IDX_SOURCE="the FPP12A print set (Sep 73), -AB form.  PG = FPP12A_schem_Sep73 PDF page." \
  python3 -I tools/add_index.py $T/m.sch fpp/a/merge/FPP12A-AB-draft.sch lbrnew/dec-m.lbr $(cat fpp/a/srclist.txt)
python3 -I tools/erc.py fpp/a/merge/FPP12A-AB-draft.sch fpp/a/merge/erc-report.txt
grep -E 'CONFLICTS \(|PINS USED FOR|GATES DRAWN|SIGNALS USED' fpp/a/batchcheck-report.txt
rm -rf $T
# carry the owner's ERC approvals (approvals-AB.tsv, made by approvals.py extract from the Eagle-saved draft);
# approvals.py re-anchors any whose gate has moved and drops those that no longer apply
python3 -I tools/approvals.py apply fpp/a/merge/FPP12A-AB-draft.sch fpp/a/merge/approvals-AB.tsv fpp/a/merge/FPP12A-AB-draft.sch fpp/a/merge/approvals-report.txt > /dev/null
python3 -I tools/erc.py fpp/a/merge/FPP12A-AB-draft.sch fpp/a/merge/erc-report.txt
