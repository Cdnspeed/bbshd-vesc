import json,math,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as Pg
cen=json.load(open('cen15.json'));d=json.load(open('ord16v.json'));H={r for c,g,n,cl in d['hand'] for r in g};a=math.radians(19.5)
rot=lambda x,y:(x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a))
g=json.load(open('g1612.json'))
import sys;sys.path.insert(0,'/root/w');from cfg9 import OUT;from frame import f2k
out=[rot(*f2k(*p)) for p in OUT.exterior.coords]
fig,ax=plt.subplots(2,1,figsize=(24,32))
for i,(bot,t) in enumerate(((True,'Motor side: 50 parts to solder'),(False,'Power board side: 6 parts to solder'))):
    s=-1 if bot else 1;X=ax[i];X.add_patch(Pg([(s*x,y) for x,y in out],fc='#eef3ee',ec='#345',lw=2))
    for f in cen:
        if bool(f['bot'])!=bot or f['ref'][:2] in('FI','TO','MB','SJ') or not f['pads'] or f['ref'][0]=='M':continue
        h=f['ref'] in H;b=math.radians(f['rot']);pts=[]
        for n,x,y,w,hh,net in f['pads']:
            c=[(x+u*w/2,y+v*hh/2) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))];q=[rot(f['x']+px*math.cos(b)+py*math.sin(b),f['y']-px*math.sin(b)+py*math.cos(b)) for px,py in c];q=[(s*x_,y_) for x_,y_ in q];pts+=q
            X.add_patch(Pg(q,fc=('#c0392b' if n=='1' and h and len(f['pads'])>2 or (n=='1' and h and f['ref'][0]=='D') else '#e08e0b' if h else '#c9d2d9'),ec='none'))
        if h:
            cx=sum(p[0] for p in pts)/len(pts);cy=sum(p[1] for p in pts)/len(pts);big=max(p[0] for p in pts)-min(p[0] for p in pts)>4
            X.text(cx,cy,f['ref'],fontsize=17 if big else 9.5,rotation=0 if big or f['ref'][0] in 'DQLS' else 90,ha='center',va='center',weight='bold',color='#102030',bbox=dict(fc='white',ec='none',alpha=.6,pad=.4))
    X.set_aspect('equal');X.autoscale();X.invert_yaxis();X.axis('off');X.set_title(t,fontsize=24,weight='bold')
fig.text(.5,.03,'Red pad: pin 1, or the cathode (band) of a diode. Grey: already soldered by JLCPCB.',ha='center',fontsize=18);plt.tight_layout(rect=(0,.045,1,1));plt.savefig('jout15/Hand soldering map.png',dpi=110)
