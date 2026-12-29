cd /tmp/w13; python3 -W ignore fill.py pic > f.txt 2>&1 || { tail -5 f.txt; exit 1; }; grep "total vias\|rror" f.txt; python3 -W ignore wr.py; sleep 1
(python3 -W ignore drc.py > drc.txt 2>&1 & (python3 -W ignore run.py 2>&1 | cut -c1-200 > run.txt) & bash kdrc.sh > k.txt 2>&1 & wait); cat drc.txt run.txt; grep -v -i "fontconf\|lib_\|getcwd" k.txt | cut -c1-330
