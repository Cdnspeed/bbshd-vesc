import sys,re,math,heapq,json,pickle;sys.path.insert(0,'/tmp/w13');from geo import *
import numpy as np
from scipy.ndimage import distance_transform_edt as edt
from matplotlib.path import Path
D='/mnt/project-files/Shrimp-12FET-R12/VESC Shrimp_AMPLIFIER_12FET/VESC Shrimp_AMPLIFIER.kicad_pcb'
LY=['F.Cu','In1.Cu','In2.Cu','In3.Cu','In4.Cu','B.Cu']
bd=load(D);F={ref(f):f for f in g(bd,'footprint')}
OUTL,_,_=outline(bd,snap=4)
def padpoly(f,p):
    e=g(p,'at')[0];x,y=xf(at(f),float(e[1]),float(e[2]));a=float(e[3]) if len(e)>3 else 0
    w,h=[float(v) for v in g(p,'size')[0][1:3]]
    if p[3]=='circle':return Point(x,y).buffer(w/2)
    b=box(x-w/2,y-h/2,x+w/2,y+h/2)
    if p[3]=='custom':
        pr=[]
        for q in g(p,'primitives'):
            for z in g(q,'gr_poly'):
                pt=[]
                for t in g(z,'pts')[0][1:]:
                    if t[0]=='xy':pt.append((float(t[1]),float(t[2])))
                    elif t[0]=='arc':pt+=arc(*[tuple(float(v) for v in g(t,k)[0][1:3]) for k in('start','mid','end')],8)
                if len(pt)>2:pr.append(Polygon([(x+u,y+v) for u,v in pt]).buffer(0))
        b=unary_union([b]+pr)
    return af.rotate(b,-a,origin=(x,y))
PADS=[]  # ref,num,net,layers,poly,hole
for n,f in F.items():
    for p in g(f,'pad'):
        l=g(p,'layers')[0][1:];th=p[2] in('thru_hole','np_thru_hole')
        cu=LY if th else [x for x in LY if x in l]
        if not cu:continue
        PADS.append((n,p[1],(g(p,'net') or [['','']])[0][-1],cu,padpoly(f,p),th))
