from pj import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as PG,Circle
MV=json.load(open('/tmp/kc/root/work/mv14.json'));V13=json.load(open('/tmp/kc/root/work/mv.json'))
f,ax=plt.subplots(figsize=(12,10.5));fl=lambda q:[(260-x,y) for x,y in q.exterior.coords]
ax.add_patch(PG(fl(OUTL),fc='#eef1ee',ec='#333',lw=1.5))
for x in PADS:
    if B in x[3] and x[0] not in MV and x[4].geom_type=='Polygon':ax.add_patch(PG(fl(x[4]),fc='#cfcfcf',ec='none'))
for n,c in CB:
    if c.geom_type=='Polygon':ax.add_patch(PG(fl(c),fc='none',ec='#bbb',lw=.6))
for p,(s,h) in SL.items():
    a=axis(p);q=a.buffer(3.25);ax.add_patch(PG(fl(q),fc='#e69f00',alpha=.45,ec='#8a5f00'));ax.add_patch(PG(fl(next(x[4] for x in PADS if x[0]==h)),fc='#b87333',alpha=.6))
    ax.text(260-a.centroid.x,a.centroid.y,'Phase %s wire'%p,ha='center',fontsize=11,weight='bold')
for r,v in V13.items():
    if v[4]!=MV[r][4]:ax.add_patch(PG(fl(rect(v[4],*DM['0805' if r[0]=='C' else '0603'],v[5])),fc='none',ec='#c00',ls='--',lw=1.3))
for r,v in MV.items():
    ax.add_patch(PG(fl(rect(v[4],*DM['0805' if r[0]=='C' else '0603'],v[5])),fc='#0072b2',ec='k',lw=.6));ax.annotate(r,(260-v[4][0],v[4][1]),(260-v[4][0]-1.5,v[4][1]+2.6),fontsize=9.5,weight='bold',color='#003b5c')
ax.set_aspect('equal');ax.autoscale();ax.invert_yaxis();ax.axis('off');ax.set_xlim(260-164,260-78);ax.set_ylim(112,50)
ax.set_title('R14, component side. Orange: planned 8 AWG wires with insulation. Blue: the twelve gate parts. Dashed red: R13.\nPhase A\'s insulated wire passes about 2.6 mm clear above C145 and R118 on the planned route.',fontsize=11)
f.savefig('/mnt/project-files/Shrimp-12FET-R14/R14 gate parts and phase wires.png',dpi=120,bbox_inches='tight')
