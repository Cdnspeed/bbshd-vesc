import json,math,numpy as np
from shapely.geometry import *;from shapely.affinity import rotate,translate;from shapely.ops import unary_union
d=json.load(open('/mnt/project-files/Shrimp-18FET-R10/Logic board interface.json'))
B=Polygon(d['power_board_outline']);print('board bounds',B.bounds,'area',B.area)
H=(130,100)
so=unary_union([Point(p).buffer(2.9) for p in d['standoffs'].values()])
caps=[v['center'] for v in d['capacitors'].values()]
# capacitor leads: 5 mm pitch, direction from the pads in the board
import subprocess,re
s=open('p2.kicad_pcb').read();leads=[]
for m in re.finditer(r'\n\t\(footprint "[^"]*"(.*?)\n\t\)',s,re.S):
    b=m.group(1)
    if '"Reference" "C' in b and 'ALUM' in b:
        x,y,*a=[float(q) for q in re.search(r'\n\t\t\(at ([^)]*)\)',b).group(1).split()];a=a[0] if a else 0
        for p in re.finditer(r'\(pad "[12]" [^\n]*\n\s*\(at ([\d.-]+) ([\d.-]+)',b):
            px,py=float(p.group(1)),float(p.group(2));t=math.radians(a);leads.append((x+px*math.cos(t)+py*math.sin(t),y-px*math.sin(t)+py*math.cos(t)))
print('leads',len(leads))
def rc(th,r,t,rad,tan):  # rectangle, centre angle th deg (y up), radius r, tangential offset t
    p=box(-tan/2,-rad/2,tan/2,rad/2);a=math.radians(th)
    p=translate(p,t,r);p=rotate(p,th-90,origin=(0,0));return Polygon([(H[0]+x,H[1]-y) for x,y in p.exterior.coords])
IN=B.buffer(-2)
LD=unary_union([Point(p).buffer(1.6) for p in leads])
per=54.5
for name,use in(('board, screws and capacitor leads as now',LD),('capacitors free to move',None)):
  best=None
  for th0 in np.arange(154,174,1.):
   for layout in('in-rad/out-tan','both-rad','both-tan'):
    for r1 in np.arange(24,40,.5):
      for dr in(0,):
        a,b=(15.2,10.3)
        rin=(a if layout!='both-tan' else b);tin=(b if layout!='both-tan' else a)
        rout=(b if layout!='both-rad' else a);tout=(a if layout!='both-rad' else b)
        r2=r1+rin/2+rout/2+.6
        bad=0;R=[]
        for k in range(3):
            th=th0-per*k
            for r,rr,tt in((r1,rin,tin),(r2,rout,tout)):
                for sg in(1,-1):R.append(rc(th,r,sg*(tt/2+.15),rr,tt))
        out=sum(q.difference(IN).area for q in R);cs=sum(q.intersection(so).area for q in R);cl=sum(q.intersection(use).area for q in R) if use is not None else 0
        ov=sum(R[i].intersection(R[j]).area for i in range(12) for j in range(i) if i//4!=j//4)
        t=out+cs+cl+ov
        if best is None or t<best[0]:best=(t,th0,layout,r1,dict(outside=round(out),screws=round(cs),leads=round(cl),overlap=round(ov)))
  print(name,'| conflict mm2 (0 = fits):',best)
print('area 12 TOLT',12*10.1*15,'18 L8 pads',18*10.2*6.4)
