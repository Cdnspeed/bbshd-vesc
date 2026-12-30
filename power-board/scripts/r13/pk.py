import pickle,math,json
from shapely.geometry import *
r={k:(sn,o) for k,sn,o in pickle.load(open('/tmp/w13/ch2.pkl','rb'))}
CAPS={'GH_A':'C141','GL_A':'C144','GH_B':'C142','GL_B':'C145','GH_C':'C143','GL_C':'C146'}
RES={'GH_A':'R185','GL_A':'R183','GH_B':'R186','GL_B':'R118','GH_C':'R187','GL_C':'R184'}
HP={'0805':.95,'0603':.8}
def geo(z,sz):
    a=math.radians(z[4]);c=z[3];u=(math.cos(a),math.sin(a));h=HP[sz];pg=(c[0]-h*u[0],c[1]-h*u[1]);ps=(c[0]+h*u[0],c[1]+h*u[1])
    return dict(g=unary([LineString([z[2],pg]).buffer(.2),Point(pg).buffer(.65)]),s=unary([LineString([ps,z[5]]).buffer(.25),Point(ps).buffer(.65)]),body=LineString([pg,ps]).buffer(.75,cap_style=3),pg=pg,ps=ps)
from shapely.ops import unary_union as unary
out={};allb=[]
for gn in CAPS:
    k=gn[3],gn[:2];sn,C=r[(*k,'0805')];_,R=r[(*k,'0603')]
    best=None
    for c in C[:150]:
        G=geo(c,'0805')
        for q in R[:500]:
            if best and c[0]*2+q[0]>=best[0]:break
            H=geo(q,'0603')
            if G['body'].distance(H['body'])<.5:continue
            if G['g'].distance(H['s'])<.21 or G['s'].distance(H['g'])<.21:continue
            nv=[c[2],c[5],q[2],q[5]]
            if any(0.01<math.dist(a,b)<.68 for i,a in enumerate(nv) for b in nv[i+1:]):continue
            if any(G['body'].distance(b)<.4 or H['body'].distance(b)<.4 for b in allb):continue
            best=(c[0]*2+q[0],c,q)
    print(gn,best);allb+=[geo(best[1],'0805')['body'],geo(best[2],'0603')['body']]
    fl=lambda z:[float(z[0]),int(z[1]),[*map(float,z[2])],[*map(float,z[3])],z[4],[*map(float,z[5])]]
    out[CAPS[gn]]=[gn,sn,*fl(best[1])[1:]];out[RES[gn]]=[gn,sn,*fl(best[2])[1:]]
json.dump(out,open('/tmp/kc/root/work/mv.json','w'),indent=1)
