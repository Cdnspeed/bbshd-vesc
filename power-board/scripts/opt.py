import sys;from base import *
import shapely
seed=int(sys.argv[1]);mode=sys.argv[2];rng=np.random.default_rng(seed)
# signed distance grid
gx=np.arange(75,185,.25);gy=np.arange(45,142,.25);X,Y=np.meshgrid(gx,gy)
P=shapely.points(X,Y);bd=B.boundary;shapely.prepare(B);shapely.prepare(bd)
SD=np.where(shapely.contains(B,P),1,-1)*shapely.distance(bd,P)
def sd(x,y):
    i=np.clip((x-75)/.25,0,len(gx)-1.01);j=np.clip((y-45)/.25,0,len(gy)-1.01);a=i.astype(int);b=j.astype(int);u=i-a;v=j-b
    return SD[b,a]*(1-u)*(1-v)+SD[b,a+1]*u*(1-v)+SD[b+1,a]*(1-u)*v+SD[b+1,a+1]*u*v
e=np.linspace(-1,1,9);per=np.array([(t,s) for t in e for s in(-1,1)]+[(s,t) for t in e for s in(-1,1)])/2*[L,WD]
# params: thA, pitch1,pitch2 ; inner pair (t,r,ang)x2 ; outer x2 ; inner long radial (ang 90) outer tangential (0)
base0=np.array([73.85,54.5,54.5, -5.4,29.8,90, 5.4,29.8,90, -8.2,43.3,0, 8.2,43.3,0])
sc=np.array([8,3,3,2,1.5,8,2,1.5,8,2,1.5,8,2,1.5,8.])
def geo(p):
    n=len(p);th=np.stack([p[:,0],p[:,0]-p[:,1],p[:,0]-p[:,1]-p[:,2]],1)
    t=p[:,[3,6,9,12]];r=p[:,[4,7,10,13]];a=np.radians(p[:,[5,8,11,14]])
    T=np.radians(th)[:,:,None]           # local: t tangential (+ = clockwise), r outward
    # unit out (cos,-sin), tang clockwise (sin,cos) in y-down
    ox,oy=np.cos(T),-np.sin(T);tx,ty=np.sin(T),np.cos(T)
    cx=130+t[:,None]*tx+r[:,None]*ox;cy=100+t[:,None]*ty+r[:,None]*oy
    ux=np.cos(a)[:,None]*tx+np.sin(a)[:,None]*ox;uy=np.cos(a)[:,None]*ty+np.sin(a)[:,None]*oy
    return [q.reshape(n,12) for q in(cx,cy,ux,uy)]
I,J=np.triu_indices(12,1)
def gaps(p):
    cx,cy,ux,uy=geo(p);vx,vy=-uy,ux
    x=cx[...,None]+per[:,0]*ux[...,None]+per[:,1]*vx[...,None];y=cy[...,None]+per[:,0]*uy[...,None]+per[:,1]*vy[...,None]
    edge=sd(x,y).min(-1)
    dx=SC[:,0]-cx[...,None];dy=SC[:,1]-cy[...,None]
    a=np.abs(dx*ux[...,None]+dy*uy[...,None])-L/2;b=np.abs(dx*vx[...,None]+dy*vy[...,None])-WD/2
    scr=np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)
    DX=cx[:,J]-cx[:,I];DY=cy[:,J]-cy[:,I];g=-1e9
    for AX,AY,BX,BY,own,(s1,s2) in((ux[:,I],uy[:,I],ux[:,J],uy[:,J],L,(L,WD)),(vx[:,I],vy[:,I],ux[:,J],uy[:,J],WD,(L,WD)),(ux[:,J],uy[:,J],ux[:,I],uy[:,I],L,(L,WD)),(vx[:,J],vy[:,J],ux[:,I],uy[:,I],WD,(L,WD))):
        g=np.maximum(g,np.abs(DX*AX+DY*AY)-own/2-(np.abs(AX*BX+AY*BY)*s1+np.abs(-AX*BY+AY*BX)*s2)/2)
    return edge,scr,g
def cost(p,m=2.,sg=2.2,gg=.6,pg=1.0):
    e_,s,g=gaps(p);same=(I//4==J//4)
    c=(np.maximum(m-e_,0)**2).sum(1)+(np.maximum(sg-s,0)**2).sum((1,2))+4*(np.maximum(np.where(same,gg,pg)-g,0)**2).sum(1)
    return c
def run(sym,m,free=True):
    N=240;D=15;S=sc.copy()
    if not free:S[[5,8,11,14]]=1e-9
    p=base0+S*rng.normal(size=(N,D))
    def fix(p):
        if sym:
            p[:,6]=-p[:,3];p[:,7]=p[:,4];p[:,8]=180-p[:,5];p[:,12]=-p[:,9];p[:,13]=p[:,10];p[:,14]=-p[:,11]
        return p
    p=fix(p);c=cost(p,m)
    for k in range(3500):
        i=rng.integers(N,size=(3,N));F=rng.uniform(.4,.9,(N,1));b=p[np.argsort(c)[rng.integers(0,24,N)]]
        q=p+F*(b-p)+F*(p[i[0]]-p[i[1]]);q=np.where(rng.random((N,D))<.85,q,p);q=fix(q);cq=cost(q,m);w=cq<c;p[w]=q[w];c[w]=cq[w]
        if c.min()<1e-6:break
    b=p[c.argmin()];e_,s,g=gaps(b[None]);same=I//4==J//4
    return c.min(),b,e_.min(),s.min(),g[0][same].min(),g[0][~same].min(),(e_<m-.05).sum()
sym,free=dict(symsq=(1,0),symtilt=(1,1),free=(0,1))[mode]
import pickle;out={}
for m in(2.,1.5,1.):
    r=run(sym,m,free);out[m]=r;print(mode,seed,'edge target',m,'cost %.3f'%r[0],'edge %.2f screw %.2f same %.2f between %.2f n under %d'%r[2:],np.round(r[1],1).tolist(),flush=True)
pickle.dump(out,open(f'o_{mode}_{seed}.pkl','wb'))
