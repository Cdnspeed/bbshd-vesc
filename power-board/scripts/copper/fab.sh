C="chroot /tmp/kc/root /usr/bin/env HOME=/tmp LANG=C.UTF-8"
$C python3 /work/rot.py 2>&1 | grep -v -i "font\|sitecust\|Syntax"
L=F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts
one(){ $C kicad-cli pcb export gerbers --no-protel-ext --subtract-soldermask -l $L -o /work/fab/$2/ /work/fab/$1.kicad_pcb >/dev/null 2>&1
$C kicad-cli pcb export drill --excellon-separate-th -o /work/fab/$2/ /work/fab/$1.kicad_pcb >/dev/null 2>&1
$C kicad-cli pcb export pos --format csv --units mm --side both -o /work/fab/$2/$1-pos.csv /work/fab/$1.kicad_pcb >/dev/null 2>&1
$C kicad-cli pcb drc --severity-all --format json -o /work/fab/$1.json /work/fab/$1.kicad_pcb 2>&1 | grep Found; }
one orig ref & one turned out & wait
