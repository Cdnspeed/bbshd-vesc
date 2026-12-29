cd /root/w
for s in top bottom; do ./k.sh kicad-cli pcb render --side $s --rotate "0,0,-19.5" --zoom .92 -w 2400 -h 1700 --background opaque -o /w/rn13_$s.png "/w/pk13/BBSHD Logic V12.kicad_pcb" >/dev/null 2>&1 & done; wait
