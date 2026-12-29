import re,math,glob,json
from shapely.geometry import *;from shapely.affinity import *;from shapely.ops import unary_union
P='/mnt/project-files/'
d=json.load(open(P+'Shrimp-18FET-R11/Logic board interface.json'));mv=json.load(open(P+'Shrimp-18FET-R11-TOLT/R11-TOLT placement.json'))
v7=json.load(open(P+'BBSHD-Logic-V7/Logic board interface V7.json'));LG=Polygon(v7['logic_outline'])
B=Polygon(d['power_board_outline']).buffer(-.5)
t=open(glob.glob(P+'Shrimp-18FET-R11/VESC*/*.kicad_pcb')[0]).read()
import numpy as np
for tolt in(0,1):
    ob=[]
    for m in re.split(r'\n\t\(footprint ',t)[1:]:
        ref=re.search(r'"Reference" "([^"]+)"',m)[1];at=re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)',m);x,y,r=float(at[1]),float(at[2]),float(at[3] or 0);lay=re.search(r'\(layer "([^"]+)"',m)[1]
        if ref in d['capacitors'] or ref[0] in'QM':continue
        if tolt and ref in mv['moved_parts']:x,y=mv['moved_parts'][ref]
        ps=[]
        for p in re.finditer(r'\(pad "[^"]*" \w+ \w+\s*\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)\s*\(size ([-\d.]+) ([-\d.]+)\)',m):
            a=math.radians(r);px,py=float(p[1]),float(p[2]);X=x+px*math.cos(a)+py*math.sin(a);Y=y-px*math.sin(a)+py*math.cos(a);w,h=float(p[4]),float(p[5]);ps.append(rotate(box(X-w/2,Y-h/2,X+w/2,Y+h/2),-float(p[3] or 0)))
        if ps:ob.append((ref,lay,MultiPolygon(ps).convex_hull.buffer(.25)))
    for n,s in d['standoffs'].items():ob.append((n,'',Point(s).buffer(2.6)))
    for n,c in d['capacitors'].items():
        ce=mv['capacitors'][n]['center'] if False else c['center'];ob.append((n,'',Point(ce).buffer(6.5)))
    O=unary_union([o for _,_,o in ob]);print(tolt,set(l for _,l,_ in ob))
    for s in(10.5,8.5,6.8):
        c=[]
        for x in np.arange(79,182,.5):
            for y in np.arange(48,137,.5):
                if not B.contains(Point(x,y)) or O.distance(Point(x,y))<s/2:continue
                for k in range(0,90,10):
                    q=translate(rotate(box(-s/2,-s/2,s/2,s/2),k,origin=(0,0)),x,y)
                    if B.contains(q) and not O.intersects(q):c.append((float(x),float(y),k,q));break
        best=[];rg=np.random.default_rng(0)
        for _ in range(100):
            z=[]
            for i in rg.permutation(len(c)):
                if all(not c[i][3].intersects(c[j][3]) for j in z):z.append(i)
            if len(z)>len(best):best=z
        print(s,len(c),len(best),[(c[i][:3],round(c[i][3].intersection(LG).area/c[i][3].area,2)) for i in best])
