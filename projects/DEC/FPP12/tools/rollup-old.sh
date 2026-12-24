#!/bin/sh
# rollup-old.sh - build the older PDP-12 (Mar69) tree: sheets old/src -> old/sch, master and reports in old/merge
# (run from the project root; shares lbrnew/dec-m.lbr and the tools with the current tree)
set -e
export BS_SOURCE="PDP-12 Maint. Manual Vol III (Mar 69)"
SRC=$(cat old/srclist.txt)
for f in $SRC; do python3 -I tools/bs2eagle.py $f lbrnew/dec-m.lbr old/sch > /dev/null; done
# alternative sheets (built, not merged): old/variants.txt - EAE DISABLE (no KE12), KW12B/C SIMPLE CLOCK (instead of KW12A)
for f in $(cat old/variants.txt); do python3 -I tools/bs2eagle.py $f lbrnew/dec-m.lbr old/sch-variants > /dev/null; done
python3 -I tools/batchcheck.py lbrnew/dec-m.lbr $SRC > old/merge/batchcheck-report.txt
python3 -I tools/merge.py /tmp/om.sch old/merge/merge-report.txt $(python3 -I tools/order.py old/sch $SRC)
PDP12_ROWS=ABCDEFHJKLMN python3 -I tools/add_index.py /tmp/om.sch /tmp/omi.sch lbrnew/dec-m.lbr $SRC
python3 -I tools/approvals.py apply /tmp/omi.sch old/merge/approvals.tsv old/merge/PDP12A-master.sch old/merge/approvals-report.txt
python3 -I tools/erc.py old/merge/PDP12A-master.sch old/merge/erc-report.txt
python3 -I tools/backplane_scr.py old/merge/PDP12A-master.sch old/merge/PDP12A-backplane.scr ABCDEF,HJKLMN
grep -E 'CONFLICTS \(' old/merge/batchcheck-report.txt
