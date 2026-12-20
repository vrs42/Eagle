#!/bin/sh
# rollup.sh - rebuild the merged master and its reports from the sheet sources (run from the project root)
set -e
# alternative sheets (built, not merged): variants/ -> sch-variants/ (KW12B/C SIMPLE CLOCK instead of KW12A)
for f in variants/*.txt; do python3 -I tools/bs2eagle.py $f lbrnew/dec-m.lbr sch-variants > /dev/null; done
SRC="$(grep -l '^SHEET' b[1-9]/*.txt b1[0-9]/*.txt b20/*.txt) rcc/EP12-0-RCC.txt ins/EP12-0-INS.txt"
python3 -I tools/batchcheck.py lbrnew/dec-m.lbr $SRC > merge/batchcheck-report.txt
sed -n '/RENAMED "-X H/,$p' merge/batchcheck-report.txt > RENAMES.txt
python3 -I tools/merge.py /tmp/m.sch merge/merge-report.txt $(python3 -I tools/order.py all24 $SRC)
python3 -I tools/add_index.py /tmp/m.sch /tmp/mi.sch lbrnew/dec-m.lbr $SRC
python3 -I tools/approvals.py apply /tmp/mi.sch merge/approvals.tsv merge/PDP12-master.sch merge/approvals-report.txt
python3 -I tools/erc.py merge/PDP12-master.sch merge/erc-report.txt
python3 -I tools/backplane_scr.py merge/PDP12-master.sch merge/PDP12-backplane.scr
grep -E 'CONFLICTS \(' merge/batchcheck-report.txt
