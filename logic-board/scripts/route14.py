import json,math,time,sys,os,numpy as np,shapely
from numba import njit
from shapely.geometry import Polygon,Point,box
from shapely import affinity
from scipy.ndimage import distance_transform_edt as edt
from cfg8 import OUT,ST;from frame import k2f
R=json.load(open('geo.json'))
for p_ in R['pads']:p_['c']=list(k2f(*p_['c']));p_['polys']={l:[k2f(*q) for q in v] for l,v in p_['polys'].items()}
for z_ in R['keep']:z_['poly']=[k2f(*q) for q in z_['poly']]
G=.1;X0,Y0=78.,46.;NX,NY=1040,900;LAY={8:['F.Cu','In2.Cu','In3.Cu','In5.Cu','In6.Cu','B.Cu'],6:['F.Cu','In2.Cu','In3.Cu','B.Cu'],4:['F.Cu','B.Cu']}[int(os.environ.get('LYR','8'))];NL=len(LAY)
for p_ in R['pads']:
    if 'In1.Cu' in p_['polys']:
        for l_ in('In5.Cu','In6.Cu'):p_['polys'][l_]=p_['polys']['In1.Cu']
for z_ in R['keep']:
    if 'In1.Cu' in z_['layers']:z_['layers']+=['In5.Cu','In6.Cu']
XX,YY=np.meshgrid(X0+np.arange(NX)*G,Y0+np.arange(NY)*G)
nets=sorted({p['net'] for p in R['pads'] if p['net'] and 'unconn' not in p['net']});NI={n:i for i,n in enumerate(nets)}
# class: (halfwidth, clearance)
Q=float(os.environ.get('CLR','.2'));CL=[(.075,Q),(.25,Q),(.15,Q),(.25,Q),(.225,Q),(.225,Q)]
def klass(n):
    if n in('+12V','DISPLAY SUPPLY','DISPLAY 5V','DISPLAY 5V LIMITED') or n.startswith(('GL_','LO_','Net-(D123','Net-(D124','Net-(D125','Net-(U103-SW','Net-(U103-BST')):return 1
    if n.startswith(('SH_','GH_','HO_','Net-(IC103-HB','Net-(IC104-HB','Net-(IC105-HB','Net-(D120','Net-(D121','Net-(D122','Net-(U101-SW')):return 3
    if n.startswith(('Net-(U101-BST','Net-(C104','Net-(Q105-D','Net-(D103','KEY','Net-(D104','Net-(D105')) and n!='KEY SIGNAL':return 2
    if n in('+5V','SUPPLY FUSED','DISPLAY BATTERY','Net-(J101-Pad1)','Net-(U2-OUT_ANT)','Net-(U2-OUT_MOD)'):return 2
    return 0
KC=np.array([klass(n) for n in nets]);VK=np.array([5 if k in(2,3) else 4 for k in KC])  # via class
EDGE=float(os.environ.get('EDGE','.6'))+.01
def ddist(poly,pad):
    # distance from each cell in window to polygon
    x0,y0,x1,y1=poly.bounds;i0=max(int((x0-pad-X0)/G),0);i1=min(int((x1+pad-X0)/G)+2,NX);j0=max(int((y0-pad-Y0)/G),0);j1=min(int((y1+pad-Y0)/G)+2,NY)
    if i1<=i0 or j1<=j0:return None
    pts=shapely.points(XX[j0:j1,i0:i1],YY[j0:j1,i0:i1]);return j0,j1,i0,i1,shapely.distance(poly,pts)
FREE=-2;BLK=-1
own=np.full((6,NL,NY,NX),FREE,np.int32)     # track hard map per class
vown=np.full((6,NY,NX),FREE,np.int32)       # via hard map per class (1 and 3)
def stamp(M,w,mask,net):
    j0,j1,i0,i1=w;s=M[j0:j1,i0:i1];s[mask&(s!=FREE)&(s!=net)]=BLK;s[mask&(s==FREE)]=net
inside=edt(shapely.contains_xy(OUT,XX,YY))*G
for k,(h,c) in enumerate(CL):
    own[k][:,inside<h+EDGE]=BLK;vown[k][inside<.225+EDGE]=BLK
padcells=[];padinfo=[]
allv=[]
for p in R['pads']:
    n=NI.get(p['net'],-3);c0=.15
    ck=CL[KC[n]][1] if n>=0 else Q
    if p['np'] or not p['polys']:
        poly=Point(p['c']).buffer(p['drill']/2+.12);pol={l:poly for l in LAY};
        if p['r'][0]=='M':pol['F.Cu']=pol['B.Cu']=Point(p['c']).buffer(2.1)
        n=BLK
    else:pol={l:Polygon(q) for l,q in p['polys'].items()}
    if p['r'] in('JM','JP'):
        for l in('In2.Cu','In3.Cu','In5.Cu','In6.Cu'):pol[l]=Point(p['c']).buffer(.5)
    for l,poly in pol.items():
        if l not in LAY:continue
        li=LAY.index(l);w=ddist(poly,.9);
        if w is None:continue
        W_=w[:4];d=w[4]
        for k,(h,c) in enumerate(CL):stamp(own[k,li],W_,d<h+max(c,ck)+.006,n if n!=-3 else BLK)
        for k in(4,5):
            c=CL[k][1];stamp(vown[k],W_,d<.225+max(c,ck)+.002,n if n!=-3 else BLK)
            if not p['drill'] :stamp(vown[k],W_,d<.245,BLK)   # no via touching any smd pad
        if p['drill']:
            for k in(4,5):stamp(vown[k],W_,d<.45,BLK)
    if n>=0:
        cells=[]
        for l,poly in pol.items():
            if l not in LAY or (p['r'] in('JM','JP') and l[:2]=='In'):continue
            q=poly.buffer(-.06);x0,y0,x1,y1=poly.bounds;i0,i1=int((x0-X0)/G),int((x1-X0)/G)+2;j0,j1=int((y0-Y0)/G),int((y1-Y0)/G)+2
            m=shapely.contains_xy(q,XX[j0:j1,i0:i1],YY[j0:j1,i0:i1]);J,I_=np.nonzero(m);cells+=[(LAY.index(l)*NY+j+j0)*NX+i+i0 for j,i in zip(J,I_)]
        assert cells,p
        padcells.append(cells);padinfo.append((n,p['r'],p['n'],p['c'],bool(p['drill'])))
for z in R['keep']:
    if not(z['tr'] or z['via']):continue
    m=shapely.contains_xy(Polygon(z['poly']).buffer(.3),XX,YY)
    if z['tr']:
        for l in z['layers']:
            if l in LAY:
                for k in range(6):own[k,LAY.index(l)][m]=BLK
    if z['via']:
        for k in range(6):vown[k][m]=BLK
ANG=np.degrees(np.arctan2(XX-130,100-YY))-19.5;RADI=np.hypot(XX-130,YY-100)
COR=((ANG>-93)&(ANG<-62.5))|((ANG>-37)&(ANG<-4))|((ANG>32)&(ANG<50))   # strips where In3 also carries signals
KEEP3=[]
for a0,a1 in():
    # 3.3 V lane: follow the outer edge, 0.75 mm inside
    L=[]
    for a in np.arange(a0,a1+.1,1.):
        t=math.radians(a);u=(math.sin(t),-math.cos(t))
        for r in np.arange(48,25,-.05):
            if OUT.buffer(-.75).contains(Point(130+u[0]*r,100+u[1]*r)):L.append((130+u[0]*r,100+u[1]*r));break
    KEEP3.append(L)
lane=np.zeros((NY,NX),bool)
from shapely.geometry import LineString
laneg=[LineString(L).simplify(.02).intersection(OUT) for L in KEEP3]
for i_,(n_,*_q) in enumerate(padinfo):
    pass
# J101 signal must reach its pad: allow its own net there
N=NL*NY*NX;SZ=NY*NX
occ=np.zeros((6,N),np.int16);hist=np.zeros(N,np.float32);vhist=np.zeros(SZ,np.float32);hv=hist
RAD=np.array([[CL[a][0]+CL[b][0]+max(CL[a][1],CL[b][1]) for b in range(6)] for a in range(6)])
own_=own.reshape(6,N);vown_=vown.reshape(6,SZ)
@njit(cache=True)
def push(H,V,n,k,v):
    i=n
    while i>0:
        p=(i-1)>>1
        if H[p]<=k:break
        H[i]=H[p];V[i]=V[p];i=p
    H[i]=k;V[i]=v;return n+1
@njit(cache=True)
def pop(H,V,n):
    k=H[0];v=V[0];n-=1;x=H[n];y=V[n];i=0
    while True:
        c=2*i+1
        if c>=n:break
        if c+1<n and H[c+1]<H[c]:c+=1
        if H[c]>=x:break
        H[i]=H[c];V[i]=V[c];i=c
    H[i]=x;V[i]=y;return k,v,n
@njit(cache=True)
def search(src,ns,tgt,mark,g,par,stampv,sid,net,k,vk,own,vown,occ,hist,vhist,pres,viac,bias,lw,NL,NY,NX,H,V,bx,plane,pok):
    SZ=NY*NX;n=0
    x0,x1,y0,y1=bx
    def_h=0.
    for i in range(ns):
        u=src[i];g[u]=0.;par[u]=-1;stampv[u]=sid
        p=u%SZ;x=p%NX;y=p//NX;dx=max(x0-x,0,x-x1);dy=max(y0-y,0,y-y1);h=max(dx,dy)+.414*min(dx,dy)
        n=push(H,V,n,h*.95,u)
    pops=0
    while n>0:
        f,u,n=pop(H,V,n)
        l=u//SZ;p=u%SZ;x=p%NX;y=p//NX
        dx=max(x0-x,0,x-x1);dy=max(y0-y,0,y-y1);h=(max(dx,dy)+.414*min(dx,dy))*.95
        if f>g[u]+h+1e-3:continue
        pops+=1
        if mark[u]==sid:return u,pops
        if plane and par[u]>=0 and par[u]//SZ!=l and pok[p]:return u,pops
        for dy in(-1,0,1):
            for dx in(-1,0,1):
                if dx==0 and dy==0:continue
                a=x+dx;b=y+dy
                if a<0 or b<0 or a>=NX or b>=NY:continue
                v=u+dy*NX+dx;o=own[k,v]
                if o!=-2 and o!=net:continue
                c=(1.4142 if dx and dy else 1.)*lw[l]*(1.+hist[v])*bias[v]
                c+=pres*occ[k,v]
                c+=g[u]
                if stampv[v]!=sid or c<g[v]-1e-4:
                    stampv[v]=sid;g[v]=c;par[v]=u
                    dx2=max(x0-a,0,a-x1);dy2=max(y0-b,0,b-y1)
                    n=push(H,V,n,c+(max(dx2,dy2)+.414*min(dx2,dy2))*.95,v)
        o=vown[vk,p]
        if o==-2 or o==net:
            oc=0
            for m in range(NL):oc+=occ[vk,m*SZ+p]
            c=g[u]+viac+pres*oc+vhist[p]*4
            for m in range(NL):
                if m==l:continue
                v=m*SZ+p;o=own[k,v]
                if o!=-2 and o!=net:continue
                if stampv[v]!=sid or c<g[v]-1e-4:
                    stampv[v]=sid;g[v]=c;par[v]=u;n=push(H,V,n,c+h,v)
        if n>len(H)-50:break
    return -1,pops
NEAR=[(a,b) for a in range(-6,7) for b in range(-6,7) if 0<a*a+b*b<36.5]
def viablock(vk,p,undo):
    x=p%NX;y=p//NX;M=vown_[vk]
    for a,b in NEAR:
        q=(y+b)*NX+x+a
        if 0<=q<SZ and M[q]!=BLK:undo.append((q,M[q]));M[q]=BLK
@njit(cache=True)
def stampocc(occ,cells,kind,k,vk,RAD,s,NL,NY,NX,seen,tok):
    # kind 0 track cell, 1 via ; net counted once per cell
    SZ=NY*NX
    for q in range(6):
        tok+=1
        for t in range(len(cells)):
            u=cells[t];p=u%SZ;x=p%NX;y=p//NX;l0=u//SZ
            r=(RAD[k,q] if kind[t]==0 else RAD[vk,q])/.1-1e-4;R=int(r)+1
            for l in range(NL):
                if kind[t]==0 and l!=l0:continue
                for dy in range(-R,R+1):
                    for dx in range(-R,R+1):
                        if (dx*dx+dy*dy<r*r or (dx!=0 and dy!=0 and dx*dx+dy*dy<r*r+.02)) and 0<=x+dx<NX and 0<=y+dy<NY:
                            v=(l*NY+y+dy)*NX+x+dx
                            if seen[v]!=tok:seen[v]=tok;occ[q,v]+=s
    return tok
@njit(cache=True)
def overuse(occ,cells,kind,k,vk,NL,SZ,hist,vhist,inc):
    c=0
    for t in range(len(cells)):
        u=cells[t]
        if kind[t]==0:
            if occ[k,u]>1:
                c+=1;hist[u]+=inc
        else:
            p=u%SZ;b=False
            for l in range(NL):
                if occ[vk,l*SZ+p]>1:b=True
            if b:c+=1;vhist[p]+=inc
    return c
pinsof={}
for i,(n,r,q,c,t) in enumerate(padinfo):pinsof.setdefault(n,[]).append(i)
gg=np.zeros(N,np.float32);par=np.zeros(N,np.int64);sv=np.zeros(N,np.int32);mk=np.zeros(N,np.int32);H=np.zeros(6000000,np.float32);V=np.zeros(6000000,np.int64);seen=np.zeros(N,np.int32)
vhist[:]=np.where(COR.reshape(-1),float(os.environ.get('SV','6')),0.)
bias1=np.ones(N,np.float32);sid=0;tok=0
lw=np.ones(8)
routes={}
POK=np.ones(SZ,np.bool_);PAL=np.ones(SZ,np.bool_)
PL={'GND','+3.3V VCC'}
FIX={}  # preset vias: net -> list of (x,y)
def cellof(x,y):return int(round((y-Y0)/G)),int(round((x-X0)/G))
def epvias():
    for p in R['pads']:
        if (p['r'] in('U101') and p['n']=='9') or (p['r']=='U2' and p['n']=='28') or (p['r']=='U102' and p['n']=='2' and Polygon(list(p['polys'].values())[0]).area>5):
            poly=Polygon(list(p['polys'].values())[0]);n=NI[p['net']];q=poly.buffer(-.36)
            if q.is_empty:continue
            x0,y0,x1,y1=q.bounds;L=[]
            x0,y0,x1,y1=q.bounds;cx,cy=poly.centroid.x,poly.centroid.y;cand=sorted([(x,y) for x in np.arange(x0,x1,.1) for y in np.arange(y0,y1,.1) if q.contains(Point(x,y))],key=lambda t:-max(abs(t[0]-cx),abs(t[1]-cy)))
            obs=[Polygon(v) for z in R['pads'] if z is not p and z['net']!=p['net'] and math.dist(z['c'],(cx,cy))<8 for v in z['polys'].values()];obs=shapely.union_all(obs)
            for c in cand:
                if len(L)<12 and obs.distance(Point(c))>.46 and all(math.dist(c,t)>=.8 for t in L) and all(math.dist(z['c'],c)>z['drill']/2+.55 for z in R['pads'] if z['drill']):L.append(c)
            FIX.setdefault(n,[]).extend(L);print(p['r'],len(L),end=' ')
epvias();print()
fixcells={}
for n,L in FIX.items():
    c=[]
    for x,y in L:
        j,i=cellof(x,y);c.append(j*NX+i)
    fixcells[n]=c
    for x,y in L:
        poly=Point(x,y).buffer(.225)
        for l in range(NL):
            w=ddist(poly,.9)
            for k,(h,cc) in enumerate(CL):stamp(own[k,l],w[:4],w[4]<h+cc+.004,n)
        w=ddist(poly,.9)
        for k in(4,5):stamp(vown[k],w[:4],w[4]<.225+CL[k][1]-1e-6,n);stamp(vown[k],w[:4],w[4]<.4,BLK)
KEEP={}
WNEW=set()
def routenet(n,pres,viac):
    global sid
    k=int(KC[n]);vk=int(VK[n]);pins=list(pinsof[n]);nm=nets[n];plane=nm in PL
    bias=bias1
    if nm.startswith('SHUNT') or nm=='USB_DM SIGNAL':
        o=NI[nm.replace('LOW','HIGH').replace('DM','DP') if 'HIGH' not in nm else nm.replace('HIGH','LOW')]
        if o in routes:
            bias=np.ones(N,np.float32)*float(os.environ.get('PB','1.'))
            for u,t in zip(*routes[o][:2]):
                if t==0:
                    x=u%NX;y=(u%SZ)//NX;l=u//SZ;a=bias.reshape(NL,NY,NX)[l];a[max(y-4,0):y+5,max(x-4,0):x+5]=.35
    cells=[];kind=[];segs=[];fail=[];undo=[]
    if plane:
        for q in pins:
            if padinfo[q][4]:continue   # through-hole pads touch the plane directly
            if padinfo[q][1] in('U101') and padinfo[q][2]=='9' or (padinfo[q][1]=='U2' and padinfo[q][2]=='28'):continue
            sid+=1;s=np.array(padcells[q]);
            P=KEEP.get((n,q))
            if P is not None:P=list(P)
            else:
                u,_=search(s,len(s),None,mk,gg,par,sv,sid,n,k,vk,own_,vown_,occ,hist,vhist,pres,viac*.2,bias,lw,NL,NY,NX,H,V,(0,NX,0,NY),True,POK if nm!='GND' else PAL)
                if u<0:fail.append(q);continue
                P=[]
                while u>=0:P.append(u);u=par[u]
            segs.append(P[::-1])
            for a,b in zip(P,P[1:]):
                if a//SZ!=b//SZ:cells.append(b);kind.append(1);viablock(vk,b%SZ,undo)
            for a in P[1:]:cells.append(a);kind.append(0)
    else:
        tree=list(padcells[pins[0]]);todo=pins[1:]
        while todo:
            sid+=1;xs=[];ys=[]
            for q in todo:
                c=np.array(padcells[q]);mk[c]=sid;xs+=[(c%NX).min(),(c%NX).max()];yy=(c%SZ)//NX;ys+=[yy.min(),yy.max()]
            s=np.array(tree)
            u,_=search(s,len(s),None,mk,gg,par,sv,sid,n,k,vk,own_,vown_,occ,hist,vhist,pres,viac,bias,lw,NL,NY,NX,H,V,(min(xs),max(xs),min(ys),max(ys)),False,PAL)
            if u<0:
                fail+=todo;break
            hit=[q for q in todo if u in set(padcells[q])][0];todo.remove(hit)
            P=[]
            while u>=0:P.append(u);u=par[u]
            segs.append(P[::-1]);tree+=P+padcells[hit]
            for a,b in zip(P,P[1:]):
                if a//SZ!=b//SZ:cells.append(b);kind.append(1);viablock(vk,b%SZ,undo)
            for a in P:cells.append(a);kind.append(0)
    for q_,v_ in undo[::-1]:vown_[vk][q_]=v_
    return np.array(cells,np.int64),np.array(kind,np.int8),segs,fail
DX=np.array([1,1,0,-1,-1,-1,0,1]);DY=np.array([0,1,1,1,0,-1,-1,-1])
@njit(cache=True)
def search2(src,ns,mark,g,par,stampv,sid,net,k,vk,own,vown,occ,viac,bias,NL,NY,NX,H,V,bx,plane,pok,B45,B90):
    SZ=NY*NX;n=0;x0,x1,y0,y1=bx
    for i in range(ns):
        p=src[i]%SZ;x=p%NX;y=p//NX;dx=max(x0-x,0,x-x1);dy=max(y0-y,0,y-y1);h=.75*(max(dx,dy)+.414*min(dx,dy))
        for d in range(8):
            u=src[i]*8+d;g[u]=0.;par[u]=-1;stampv[u]=sid;n=push(H,V,n,h,u)
    while n>0:
        f,s,n=pop(H,V,n);u=s>>3;d=s&7
        l=u//SZ;p=u%SZ;x=p%NX;y=p//NX
        dx=max(x0-x,0,x-x1);dy=max(y0-y,0,y-y1);h=.75*(max(dx,dy)+.414*min(dx,dy))
        if f>g[s]+h+1e-2:continue
        if mark[u]==sid:return s
        if plane and par[s]>=0 and (par[s]>>3)//SZ!=l and pok[p]:return s
        for t in range(-2,3):
            e=(d+t)&7;a=x+DX[e];b=y+DY[e]
            if a<0 or b<0 or a>=NX or b>=NY:continue
            v=(l*NY+b)*NX+a;o=own[k,v]
            if (o!=-2 and o!=net) or occ[k,v]>0:continue
            c=g[s]+(1.4142 if e&1 else 1.)*bias[v]+(0. if t==0 else B45 if abs(t)==1 else B90);w=v*8+e
            if stampv[w]!=sid or c<g[w]-1e-4:
                stampv[w]=sid;g[w]=c;par[w]=s
                dx2=max(x0-a,0,a-x1);dy2=max(y0-b,0,b-y1);n=push(H,V,n,c+.75*(max(dx2,dy2)+.414*min(dx2,dy2)),w)
        o=vown[vk,p]
        if o==-2 or o==net:
            ok=True
            for m in range(NL):
                if occ[vk,m*SZ+p]>0:ok=False
            if ok:
                c=g[s]+viac
                for m in range(NL):
                    if m==l:continue
                    v=m*SZ+p;o=own[k,v]
                    if (o!=-2 and o!=net) or occ[k,v]>0:continue
                    for e in range(8):
                        w=v*8+e
                        if stampv[w]!=sid or c<g[w]-1e-4:stampv[w]=sid;g[w]=c;par[w]=s;n=push(H,V,n,c+h,w)
        if n>len(H)-80:break
    return -1
BUN=float(os.environ.get('BUN','.8'))
def polish(passes,tlim):
    global tok,sid
    t0=time.time();g2=np.zeros(N*8,np.float32);p2=np.zeros(N*8,np.int64);s2=np.zeros(N*8,np.int32);H2=np.zeros(30000000,np.float32);V2=np.zeros(30000000,np.int64);kept=0
    B45,B90,VC=float(os.environ.get('B45','6')),float(os.environ.get('B90','20')),float(os.environ.get('VC','14'))
    def bends(segs):
        c=0
        for s in segs:
            for a,b,e in zip(s,s[1:],s[2:]):c+=(b-a!=e-b)
        return c
    def length(segs):return sum(1.414 if abs(a-b)%NX not in(0,1,NX-1) else 1. for s in segs for a,b in zip(s,s[1:]) if a//SZ==b//SZ)*.1
    for ps in range(passes):
        print('polish',ps,'bends',sum(bends(r[2]) for r in routes.values()),'mm',round(sum(length(r[2]) for r in routes.values())),'vias',sum(int(r[1].sum()) for r in routes.values() if len(r[0])),round(time.time()-t0),flush=True)
        L=sorted(routes,key=lambda n:-bends(routes[n][2])) if ps%2==0 else sorted(routes,key=lambda n:length(routes[n][2]))
        if os.environ.get('ONLY') and WNEW:L=[n for n in L if n in WNEW]
        for n in L:
            if time.time()-t0>tlim:return
            r=routes[n]
            if not len(r[0]) or r[3]:continue
            k=int(KC[n]);vk=int(VK[n]);pins=list(pinsof[n]);nm=nets[n];plane=nm in PL
            tok=stampocc(occ,r[0],r[1],k,vk,RAD,-1,NL,NY,NX,seen,tok)
            bias=bias1
            if nm.startswith('SHUNT LOW') or nm=='USB_DM SIGNAL':
                o=NI[nm.replace('LOW','HIGH').replace('DM','DP')]
                if o in routes:
                    bias=np.ones(N,np.float32)*2.
                    for u,t in zip(*routes[o][:2]):
                        if t==0:
                            x=u%NX;y=(u%SZ)//NX;l=u//SZ;a=bias.reshape(NL,NY,NX)[l];a[max(y-4,0):y+5,max(x-4,0):x+5]=1.
            if BUN<1:
                bias=bias.copy();oc=(occ[k].reshape(NL,NY,NX)>0)
                nb=np.zeros_like(oc)
                for dy,dx in((1,0),(-1,0),(0,1),(0,-1)):nb|=np.roll(oc,(dy,dx),(1,2))
                nb&=~oc;bias[nb.reshape(-1)]*=BUN      # lane right beside another trace: cheaper, so traces run parallel
            cells=[];kind=[];segs=[];undo=[];fail=False
            def add(P):
                segs.append(P[::-1])
                for a,b in zip(P,P[1:]):
                    if a//SZ!=b//SZ:cells.append(b);kind.append(1);viablock(vk,b%SZ,undo)
            def back(s):
                P=[]
                while s>=0:
                    if not P or P[-1]!=(s>>3):P.append(int(s>>3))
                    s=p2[s]
                return P
            if plane:
                for q in pins:
                    if padinfo[q][4]:continue
                    if padinfo[q][1] in('U101') and padinfo[q][2]=='9' or (padinfo[q][1]=='U2' and padinfo[q][2]=='28'):continue
                    sid+=1;s=np.array(padcells[q])
                    u=search2(s,len(s),mk,g2,p2,s2,sid,n,k,vk,own_,vown_,occ,VC*.2,bias,NL,NY,NX,H2,V2,(0,NX,0,NY),True,POK if nm!='GND' else PAL,B45,B90)
                    if u<0:fail=True;break
                    P=back(u);add(P);cells+=P[1:];kind+=[0]*(len(P)-1)
            else:
                tree=list(padcells[pins[0]]);todo=pins[1:]
                while todo:
                    sid+=1;xs=[];ys=[]
                    for q in todo:
                        c=np.array(padcells[q]);mk[c]=sid;xs+=[(c%NX).min(),(c%NX).max()];yy=(c%SZ)//NX;ys+=[yy.min(),yy.max()]
                    s=np.array(tree)
                    u=search2(s,len(s),mk,g2,p2,s2,sid,n,k,vk,own_,vown_,occ,VC,bias,NL,NY,NX,H2,V2,(min(xs),max(xs),min(ys),max(ys)),False,PAL,B45,B90)
                    if u<0:fail=True;break
                    e=u>>3;hit=[q for q in todo if e in set(padcells[q])][0];todo.remove(hit)
                    P=back(u);add(P);tree+=P+padcells[hit];cells+=P;kind+=[0]*len(P)
            for q_,v_ in undo[::-1]:vown_[vk][q_]=v_
            if not fail:
                c0=length(r[2])+.1*B45*bends(r[2])+.1*VC*r[1].sum();c1=length(segs)+.1*B45*bends(segs)+.1*VC*sum(kind)
                if c1<c0-1e-6 or (BUN<1 and ps<passes-1 and c1<c0*1.15):routes[n]=(np.array(cells,np.int64),np.array(kind,np.int8),segs,[])
                else:kept+=1
            r=routes[n];tok=stampocc(occ,r[0],r[1],k,vk,RAD,1,NL,NY,NX,seen,tok)
    print('polish end bends',sum(bends(r[2]) for r in routes.values()),'mm',round(sum(length(r[2]) for r in routes.values())),'vias',sum(int(r[1].sum()) for r in routes.values() if len(r[0])),round(time.time()-t0),flush=True)
def main(maxit,tlim,resume=None):
    global tok
    t0=time.time();order=sorted(pinsof,key=lambda n:(0 if KC[n]==3 else 1 if KC[n]==1 and nets[n][0]!='+' else 2 if nets[n] in PL else 3,-sum(1 for _ in [0]),np.ptp([padinfo[q][3][0] for q in pinsof[n]])+np.ptp([padinfo[q][3][1] for q in pinsof[n]])))
    order=[n for n in order if len(pinsof[n])>1 or nets[n] in PL]
    todo=order;pres=float(os.environ.get('P0','1.0'));cnt={};best=None
    if os.environ.get('WARM'):
        import pickle
        n0,RT0,_a,_b,_c,_d=pickle.load(open(os.environ['WARM'],'rb'));G0=json.load(open(os.environ['WGEO']));old={}
        for p in G0['pads']:
            if p['net'] and 'unconn' not in p['net']:c=k2f(*p['c']);old.setdefault(p['net'],set()).add((p['r'],p['n'],round(c[0],2),round(c[1],2)))
        new={}
        for p in R['pads']:
            if p['net'] and 'unconn' not in p['net']:new.setdefault(p['net'],set()).add((p['r'],p['n'],round(p['c'][0],2),round(p['c'][1],2)))
        drop=[]
        for i,(sg,fl) in RT0.items():
            nm=n0[i]
            if nm in PL and nm in NI and not os.environ.get('NOKEEP'):
                n=NI[nm];k=int(KC[n]);vk=int(VK[n]);st={int(s_[0]):[int(v) for v in s_] for s_ in sg}
                for q in pinsof[n]:
                    pc=set(int(v) for v in padcells[q])
                    for u0,s_ in st.items():
                        if u0 in pc and all(own_[k][v] in(FREE,n) for v in s_) and all(vown_[vk][v2%SZ] in(FREE,n) for v1,v2 in zip(s_,s_[1:]) if v1//SZ!=v2//SZ):KEEP[(n,q)]=s_[::-1];break
                print('keep',nm,len([1 for z in KEEP if z[0]==n]),'of',len(pinsof[n]))
            if nm in PL or nm not in NI or old.get(nm)!=new.get(nm) or (os.environ.get('DROP') and nm.startswith(os.environ['DROP'])):drop.append(nm);continue
            n=NI[nm];k=int(KC[n]);vk=int(VK[n]);cells=[];kind=[];ok=True
            for S in sg:
                P=S[::-1]
                for a,b in zip(P,P[1:]):
                    if a//SZ!=b//SZ:
                        cells.append(b);kind.append(1)
                        if vown_[vk][b%SZ] not in(FREE,n):ok=False
                for a in P:
                    cells.append(a);kind.append(0)
                    if own_[k][a] not in(FREE,n):ok=False
            if not ok or not cells:drop.append(nm);continue
            routes[n]=(np.array(cells,np.int64),np.array(kind,np.int8),[list(x) for x in sg],[]);tok=stampocc(occ,routes[n][0],routes[n][1],k,vk,RAD,1,NL,NY,NX,seen,tok)
        todo=[n for n in order if n not in routes];WNEW.update(n for n in todo if nets[n] not in PL);print('warm',len(routes),'reroute',len(todo),[nets[n] for n in todo],flush=True)
    for it in range(maxit):
        WNEW.update(todo)
        for n in todo:
            if n in routes and len(routes[n][0]):tok=stampocc(occ,routes[n][0],routes[n][1],KC[n],VK[n],RAD,-1,NL,NY,NX,seen,tok)
            routes[n]=routenet(n,pres,8.)
            while routes[n][3] and KC[n]!=0:
                KC[n]={3:2,1:2,2:0}[int(KC[n])];VK[n]=5 if KC[n]==2 else 4;routes[n]=routenet(n,pres,8.);print('narrow',nets[n],KC[n])
            if len(routes[n][0]):tok=stampocc(occ,routes[n][0],routes[n][1],KC[n],VK[n],RAD,1,NL,NY,NX,seen,tok)
        bad={}
        for n in order:
            r=routes[n]
            c=overuse(occ,r[0],r[1],KC[n],VK[n],NL,SZ,hist,vhist,float(os.environ.get('HI','.3'))) if len(r[0]) else 0
            if c or r[3]:bad[n]=c
        nf=sum(len(routes[n][3]) for n in order)
        print(it,'conflict nets',len(bad),'cells',sum(bad.values()),'hard fails',nf,round(time.time()-t0),flush=True)
        if it==0:print([(nets[n],[padinfo[q][1:3] for q in routes[n][3]]) for n in order if routes[n][3]])
        if it%8==7 and len(bad)<9:
            for n in bad:
                q=routes[n]
                if len(q[0]):
                    u=q[0][occ[KC[n],q[0]]>1];print('   ',nets[n],KC[n],sorted({(round(X0+(v%NX)*G),round(Y0+(v%SZ)//NX*G),LAY[v//SZ][:3]) for v in u})[:4])
        if not bad:break
        if time.time()-t0>tlim:break
        rng=np.random.default_rng(it+1000*int(os.environ.get('SEED','0')));todo=list(bad)
        for n in bad:
            cnt[n]=cnt.get(n,0)+1
            if cnt[n]>=10 and KC[n]!=0 and it>12:
                r=routes[n];tok=stampocc(occ,r[0],r[1],KC[n],VK[n],RAD,-1,NL,NY,NX,seen,tok) if len(r[0]) else tok
                old=int(KC[n]);KC[n]={3:2,1:2,2:0}[old];VK[n]=5 if KC[n]==2 else 4;cnt[n]=0;routes[n]=(r[0][:0],r[1][:0],[],[]);print('narrow',nets[n],old,KC[n])
        AL=int(os.environ.get('ALL','0'))
        if AL and it<int(os.environ.get('AIT','30')) and it%AL==0:todo=list(order)
        elif AL and it%4==0:
            pt=np.zeros(N,bool)
            for n in bad:
                r=routes[n]
                if not len(r[0]):continue
                u=r[0][occ[KC[n],r[0]]>1]
                for d in range(-6,7):
                    for e in range(-6,7):pt[np.clip(u+d*NX+e,0,N-1)]=True
            todo+=[n for n in order if n not in bad and len(routes[n][0]) and pt[routes[n][0]].any()]
        rng.shuffle(todo);pres=min(pres*float(os.environ.get('PG','1.5')),float(os.environ.get('PC','500')))
    return bad
if __name__=='__main__':
    bad=main(int(sys.argv[1]),float(sys.argv[2]))
    print({nets[n]:c for n,c in bad.items()},flush=True)
    import pickle
    if not bad:polish(int(os.environ.get('PASS','4')),float(os.environ.get('PT','400')))
    pickle.dump((nets,{n:(r[2],r[3]) for n,r in routes.items()},FIX,KC,bad,[list(L.coords) if L.geom_type=='LineString' else [c for q in L.geoms for c in q.coords] for L in []]),open(sys.argv[3] if len(sys.argv)>3 else 'routes.pkl','wb'))
