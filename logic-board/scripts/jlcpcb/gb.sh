cd /root/w; rm -rf gbp gbv; mkdir gbp gbv
./k.sh python3 -c "
import pcbnew as k,json
P=json.load(open('/w/pan2.json'))['P'];b=k.LoadBoard('/w/pk13/BBSHD Logic V12.kicad_pcb');b.GetDesignSettings().SetAuxOrigin(k.VECTOR2I(k.FromMM(P[0]),k.FromMM(P[3])));k.SaveBoard('/w/v12o.kicad_pcb',b)" 2>&1 | tail -1
cp "jp12/BBSHD Logic V12 panel.kicad_pcb" "gbp-in.kicad_pcb"
L=F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts
for x in "gbp /w/gbp-in.kicad_pcb" "gbv /w/v12o.kicad_pcb"; do set -- $x
./k.sh kicad-cli pcb export gerbers --layers $L --use-drill-file-origin --subtract-soldermask --no-netlist -o /w/$1/ $2 | tail -1
./k.sh kicad-cli pcb export drill --drill-origin plot --excellon-separate-th --excellon-units mm --generate-map --map-format gerberx2 -o /w/$1/ $2 | tail -1; done
