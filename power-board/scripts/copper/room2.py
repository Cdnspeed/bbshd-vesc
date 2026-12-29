import sys;sys.path.insert(0,'/tmp/w10');from cu import *
import shapely
LOG,=pickle.load(open('/tmp/w10/log6.pkl','rb'));C=Point(130,100)
for n in('JA','JB','JC'):
    p=np.array(court(F[n]).exterior.coords)-[130,100];print(n,'reaches r',round(np.hypot(*p.T).max(),1))
hold=unary_union([court(F[n]) for n in F if n[0] in 'HJ']+[Point(at(F[n])[:2]).buffer(2.6) for n in('H1','H2','H3','H4','H5')])
G=.25;X,Y=np.meshgrid(np.arange(76,184,G),np.arange(46,150,G));P=np.c_[X.ravel(),Y.ravel()];rng=np.random.default_rng(1)
def pack(D,lim,useLOG=True,rmax=None):
    ob=[hold.buffer(D/2+.3)]+([LOG.buffer(D/2+.3)] if useLOG else [])
    ok=OUTL.buffer(-(D/2+.2)).difference(unary_union(ob))
    if rmax:ok=ok.intersection(C.buffer(rmax-D/2,64))
    if ok.is_empty:return 0
    A=P[shapely.contains_xy(ok,P[:,0],P[:,1])]
    if not len(A):return 0
    a=np.degrees(np.arctan2(130-A[:,0],100-A[:,1]));best=0
    for s in range(150):
        o=np.argsort(a*(1 if s%2 else -1)+rng.normal(0,.01+(s%10)*.6,len(A)));av=np.ones(len(A),bool);k=0
        for i in o:
            if av[i]:k+=1;av&=np.hypot(*(A-A[i]).T)>=D+.3
        best=max(best,k)
    return best
# surface-mount cans need no holes, so only component-side space counts (ceramics allowed to move)
for D in(8.3,10.3,12.8,16.3,18.3):print(D,'logic board as is:',pack(D,0),'| opening r 48.5:',pack(D,0,rmax=48.2))
