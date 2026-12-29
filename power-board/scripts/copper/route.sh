cd "/mnt/project-files/Bafang BBSHD VESC pcb/"; python3 /tmp/w13/w11.py > w.txt; head -1 w.txt; python3 /tmp/w13/fixs.py; sleep 2; cd /tmp/w13
python3 chk.py; python3 -W ignore gr.py >g1.txt; grep "^it\|BAD" g1.txt|tail -2; grep "SHUNT\|+12\|TEMP" g1.txt; python3 gr2.py | grep -v pieces
