import sys;sys.path.insert(0,'/tmp/w13');from cu import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.path import Path as MP;from matplotlib.patches import PathPatch
FL,TR,VI,Z=pickle.load(open('/tmp/w13/fill.pkl','rb'))
x0,y0,x1,y1=map(float,sys.argv[1:5]);out=sys.argv[5]
col=lambda n:{'V_IN':'#e4572e','GND':'#777','SH_':'#5b8fd6','LS_':'#d6a400','GH_':'#8e44ad','GL_':'#16a085'}.get(n if n in('V_IN','GND') else n[:3],'#e91e63')
f,ax=plt.subplots(2,3,figsize=(27,18*(y1-y0)/(x1-x0)+1))
for x,l in zip(ax.flat,LY):
    for n,p in FL[l]:
        for q in getattr(p,'geoms',[p]):
            V=[];C=[]
            for r in[q.exterior,*q.interiors]:c=list(r.coords);V+=c;C+=[1]+[2]*(len(c)-2)+[79]
            x.add_patch(PathPatch(MP(V,C),fc=col(n),ec='none',alpha=.55))
    for t in TR:
        if t[1]==l:x.plot(*zip(t[2],t[3]),color=col(t[0]),lw=t[4]*1500/(x1-x0)/2.6)
    for p in PADS:
        if l in p[3]:
            x.fill(*p[4].exterior.xy,fc=col(p[2]) if p[2] else 'w',ec='k',lw=.7)
            c=p[4].centroid
            if x0<c.x<x1 and y0<c.y<y1 and p[4].area<30 and l in('F.Cu','B.Cu'):x.text(c.x,c.y,p[0]+'.'+p[1],fontsize=6,ha='center')
    for v in VI:
        if x0<v[1]<x1 and y0<v[2]<y1:x.plot(v[1],v[2],'o',color=col(v[0]),mec='k',ms=5)
    x.set_xlim(x0,x1);x.set_ylim(y1,y0);x.set_aspect('equal');x.set_title(l)
f.tight_layout();f.savefig(out,dpi=60)
