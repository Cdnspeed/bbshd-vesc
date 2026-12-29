cd /root/w; LYR=6 python3 toj9.py t$1/routes.pkl r$1.json;  python3 nudge.py r$1.json 97.86 86.24 -.002 -.006; python3 patch9.py r$1.json; python3 nudge2.py r$1.json; [ -f nudge3.py ] && python3 nudge3.py r$1.json; ./k.sh python3 /w/export7.py /w/n$2/p.kicad_pcb /w/r$1.json /w/n$2/r$1.kicad_pcb
./k.sh python3 /w/final11.py /w/n$2/r$1.kicad_pcb; sed -i 's/SQW-1010/SQW-110/g' "pk11/BBSHD Logic V10.kicad_pcb"
./k.sh kicad-cli pcb drc --schematic-parity --severity-all --format json -o /w/pk11/drc.json "/w/pk11/BBSHD Logic V10.kicad_pcb" | tail -2; python3 drcs.py pk11/drc.json 30 | cut -c1-260
