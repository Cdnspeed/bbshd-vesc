cd /root/w; O=/mnt/project-files/BBSHD-Logic-V11
bash ren12.sh; ./k.sh python3 /w/bomx12.py; python3 plist12.py | grep 'fitted\|cost\|dnp' | cut -c1-120; python3 jp12.py
./k.sh python3 /w/lyx12.py; python3 lyp12.py | tail -1
cp ly_all.png "$O/Layers/All layers.png"; for n in 1 2 3 4 5 6; do f=$(ls /mnt/project-files/BBSHD-Logic-V10/Layers | grep "^Layer $n"); cp ly_$n.png "$O/Layers/$f"; done
cp rn12_bottom.png "$O/Logic board V11, motor side.png"; cp rn12_top.png "$O/Logic board V11, power board side.png"
cp pk12/drc.json "$O/KiCad check report.json"; rm -f pk12/*.kicad_prl
rm -rf "$O/KiCad"; mkdir "$O/KiCad"; cp -r pk12/. "$O/KiCad/"; rm -f "$O/KiCad/drc.json"
cp sch12.py apply12.py pl12.py lab12.py final12.py nudge12.py plist12.py jp12.py route12.py bomx12.py lyx12.py lyp12.py cmpn12.py chk12.sh done12.sh run12.sh ren12.sh pack12.sh pl1203.json ids12.json r1203a.json "$O/scripts/"; rm -f "$O/scripts/"*120[12]*; cp pk12n.xml "$O/scripts/netlist V11.xml"
(cd "$O/KiCad" && python3 -c "
import zipfile,os
z=zipfile.ZipFile('/root/w/v11.zip','w',zipfile.ZIP_DEFLATED)
for r,_,f in os.walk('.'):
    for x in f:z.write(os.path.join(r,x))
z.close()"); cp v11.zip "$O/BBSHD Logic V11 KiCad project.zip"
