from bb import *
from scipy.interpolate import CubicSpline
# height above the component side: 0 at board. wire8.py routes of the 3D thread (board face z=-0.12, logic slot top at z=-11.74)
def route(p):
    pad={'A':(103.355,93.325),'B':(119.961,74.432)}[p];a=math.radians({'A':-106.15,'B':-160.65}[p]);d=np.array([-math.cos(a),math.sin(a)]) 
    st=np.array(pad)+1.2*d;s=SL[p][0];via=[(110.2,86.3,4.6)] if p=='A' else []
    P=np.array([(st[0],st[1],3.6)]+via+[(s[0],s[1],11.62)]);u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    c=CubicSpline(u,P,bc_type=((1,(d[0],d[1],0)),(1,(0,0,1))));return c(np.linspace(0,u[-1],600))
print('=====')
V=json.load(open('/tmp/kc/root/work/mv14.json'));V3=json.load(open('/tmp/kc/root/work/mv.json'))
for nm,VV in(('R14',V),('R13',V3)):
    for r in('C144','R183','C145','R118'):
        v=VV[r];q=rect(v[4],*DM['0805' if r[0]=='C' else '0603'],v[5]);H=1.35 if r[0]=='C' else .55
        o=[]
        for p in'AB':
            W=route(p);m=min(math.hypot(q.distance(Point(x,y)),max(0,z-H)) for x,y,z in W)-3.25;o.append((p,round(m,2)))
        print(nm,r,'3D gap to insulated wire',o)
print([tuple(np.round(x,1)) for x in route('A')[::60]])
