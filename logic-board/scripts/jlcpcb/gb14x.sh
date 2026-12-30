cd /root/w; rm -rf gbp14 gbv14; mkdir gbp14 gbv14
./k.sh python3 -c "
import pcbnew as k,json
P=json.load(open('/w/pan2.json'))['P'];b=k.LoadBoard('/w/pk15/BBSHD Logic V14.kicad_pcb');b.GetDesignSettings().SetAuxOrigin(k.VECTOR2I(k.FromMM(P[0]),k.FromMM(P[3])));k.SaveBoard('/w/v14o.kicad_pcb',b)" 2>&1 | tail -1
cp "jp14/BBSHD Logic V14 panel.kicad_pcb" "gbp14-in.kicad_pcb"
L=F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts
for x in "gbp14 /w/gbp14-in.kicad_pcb" "gbv14 /w/v14o.kicad_pcb"; do set -- $x
./k.sh kicad-cli pcb export gerbers --layers $L --use-drill-file-origin --subtract-soldermask --no-netlist -o /w/$1/ $2 | tail -1
./k.sh kicad-cli pcb export drill --drill-origin plot --excellon-separate-th --excellon-units mm --generate-map --map-format gerberx2 -o /w/$1/ $2 | tail -1; done
