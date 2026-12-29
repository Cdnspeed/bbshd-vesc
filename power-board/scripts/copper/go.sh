cd /tmp/w13; python3 -u fill.py && python3 wr.py && sleep 2 && (python3 drc.py & python3 run.py | cut -c1-190 & wait)
