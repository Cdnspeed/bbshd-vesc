cd /tmp/w13; bash rebuild.sh; python3 -W ignore chk.py; python3 -W ignore gr.py > g1.txt 2>&1; grep "^it\|BAD\|rror" g1.txt|tail -1;python3 -W ignore gr2.py > g2.txt 2>&1; grep "^it\|BAD\|rror" g2.txt|tail -1
python3 -W ignore fill.py pic > f.txt 2>&1 || { tail -5 f.txt; exit 1; }; grep "total vias\|rror\|offset\|bridge\|no via" f.txt
