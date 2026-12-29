import sys;sys.path.insert(0,'/tmp/w13');from cu import *
from pg import PC,W
from sol import FL,TR,VI,Z
import numpy as np
from itertools import product
def loc(a,x,y):
    dx,dy=130-x,100-y;s,c=math.sin(math.radians(a)),math.cos(math.radians(a));return dx*c-dy*s,dx*s+dy*c
if __name__=='__main__':
    print('W check',W(PC[0],1,30),loc(PC[0],*W(PC[0],1,30)))
    for j,a in enumerate(PC):
        p='ABC'[j]
        inv=lambda q:Polygon([loc(a,*c) for c in q.exterior.coords])
        print(p,'B pads local',[(x[0],x[1],[round(v,1) for v in inv(x[4]).bounds]) for x in PADS if 'B.Cu' in x[3] and not x[5] and abs(loc(a,*x[4].centroid.coords[0])[0])<17 and 18<loc(a,*x[4].centroid.coords[0])[1]<36 and x[0][0] in 'HRTCD'])
        print('  LS vias',sorted([tuple(round(v,1) for v in loc(a,x,y)) for n,x,y in VI if n=='LS_'+p and 26<loc(a,x,y)[1]<33 and abs(loc(a,x,y)[0])<17],key=lambda q:q[0]))
        print('  other vias',[(n,)+tuple(round(v,1) for v in loc(a,x,y)) for n,x,y in VI if n!='LS_'+p and 26.5<loc(a,x,y)[1]<33 and abs(loc(a,x,y)[0])<16])
        print('  B tracks',[(n,[round(v,1) for v in loc(a,*u)],[round(v,1) for v in loc(a,*w_)],w) for n,l,u,w_,w in TR if l=='B.Cu' and 24<loc(a,*u)[1]<34 and abs(loc(a,*u)[0])<17])
