cd /root/w
for s in top bottom; do ./k.sh kicad-cli pcb render --side $s --rotate "0,0,-19.5" --zoom .92 -w 2400 -h 1700 --background opaque -o /w/rn12_$s.png "/w/pk12/BBSHD Logic V11.kicad_pcb" >/dev/null 2>&1 & done; wait
