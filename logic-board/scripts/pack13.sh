cd /root/w; O=/mnt/project-files/BBSHD-Logic-V12
mkdir -p "$O/Layers" "$O/scripts" "$O/Parts list"
bash ren13.sh; ./k.sh python3 /w/bomx13.py; python3 plist13.py | grep 'fitted\|cost\|dnp' | cut -c1-120; python3 jp13.py
./k.sh python3 /w/lyx13.py; python3 lyp13.py | tail -1
cp ly_all.png "$O/Layers/All layers.png"; for n in 1 2 3 4 5 6; do f=$(ls /mnt/project-files/BBSHD-Logic-V11/Layers | grep "^Layer $n"); cp ly_$n.png "$O/Layers/$f"; done
cp rn13_bottom.png "$O/Logic board V12, motor side.png"; cp rn13_top.png "$O/Logic board V12, power board side.png"
cp pk13/drc.json "$O/KiCad check report.json"; rm -f pk13/*.kicad_prl
rm -rf "$O/KiCad"; mkdir "$O/KiCad"; cp -r pk13/. "$O/KiCad/"; rm -f "$O/KiCad/drc.json"
cp sch12.py sch13.py apply12.py apply13.py pl12.py lab12.py final13.py nudge12.py plist13.py jp13.py route12.py bomx13.py lyx13.py lyp13.py cmpn13.py chk13.sh done13.sh run12.sh ren13.sh pack13.sh pl1302.json ids13.json r1302a.json "$O/scripts/"; cp pk13n.xml "$O/scripts/netlist V12.xml"
(cd "$O/KiCad" && python3 -c "
import zipfile,os
z=zipfile.ZipFile('/root/w/v12.zip','w',zipfile.ZIP_DEFLATED)
for r,_,f in os.walk('.'):
    for x in f:z.write(os.path.join(r,x))
z.close()"); cp v12.zip "$O/BBSHD Logic V12 KiCad project.zip"
