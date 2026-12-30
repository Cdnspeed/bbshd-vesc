cd /root/w; LYR=6 python3 toj9.py t$1/routes.pkl r$1.json; python3 patch9.py r$1.json; python3 nudge2.py r$1.json; python3 nudge12.py r$1.json; python3 nudge14.py r$1.json; ./k.sh python3 /w/export7.py /w/n1401/p.kicad_pcb /w/r$1.json /w/n1401/r$1.kicad_pcb
./k.sh python3 /w/final14.py /w/n1401/r$1.kicad_pcb; sed -i 's/SQW-1010/SQW-110/g' "pk14/BBSHD Logic V13.kicad_pcb"
./k.sh kicad-cli pcb drc --schematic-parity --severity-all --format json -o /w/pk14/drc.json "/w/pk14/BBSHD Logic V13.kicad_pcb" | tail -3; python3 drcs.py pk14/drc.json 40 | cut -c1-260
