import sys;sys.path.insert(0,'/tmp/w13');from gr import *
import uuid
R1,R2,STC,PRE,ESC=pickle.load(open('/tmp/w13/r2.pkl','rb'))
CLR=.2;COLW=6.6;COLT=44.2;I=['In1.Cu','In2.Cu','In3.Cu','In4.Cu'];B='B.Cu';FC='F.Cu';CX,CY=130,100;PH='ABC'
polw=lambda a,r:(CX-r*math.sin(math.radians(a)),CY-r*math.cos(math.radians(a)))
def sec(a0,a1,r0,r1,n=60):
    A=np.linspace(a0,a1,n);return Polygon([polw(a,r1) for a in A]+[polw(a,r0) for a in A[::-1]])
bx=lambda a,t0,t1,y0,y1:Polygon([W(a,t0,y0),W(a,t1,y0),W(a,t1,y1),W(a,t0,y1)])
TR=[];VI=[]
cen=lambda r,num:next(((x[4].centroid.x,x[4].centroid.y) for x in PADS if x[0]==r and x[1]==num))
for R in(R1,R2):
    for n,(S_,V_) in R.items():
        n=n.split('#')[0]
        for l,p,q,w in S_:TR.append((n,l,p,q,w))
        for v in V_:VI.append((n,*v))
for n,(p,q) in ESC.items():TR.append((n,B,p,q,.17))
TR.append(('GL_C',FC,cen('C146','1'),cen('R184','2'),.25));VI+=PRE;_k=[]
for v in VI:
    c=[w for w in _k if w[0]==v[0] and math.dist(w[1:],v[1:])<.68]
    if c:
        for l in LY:
            if any(t[1]==l and t[0]==v[0] and min(math.dist(t[2],v[1:]),math.dist(t[3],v[1:]))<.02 for t in TR) and math.dist(c[0][1:],v[1:])>.01:TR.append((v[0],l,c[0][1:],v[1:],.25))
    else:_k.append(v)
VI=_k;_rv=set(map(tuple,_k))
BD=OUTL.buffer(-.62);Z=[];h=PER/2
SG=[-1,-1,1];TP=[(-3.75,5.75),(-3.75,5.75),(-5.75,3.75)]
RL_=[None,PCO[0]-24.45,PCO[1]-24.45]      # where the previous phase's shunt starts
def clip(j,q):     # stay inside this phase's own sector near the hub
    a=PC[j];lo=PCO[j]-24.45;hi=RL_[j]-.7 if RL_[j] else a+31
    return q.intersection(sec(lo,hi,17,60))
for j,a in enumerate(PC):
    p=PH[j];b_=lambda t0,t1,y0,y1:bx(a,t0,t1,y0,y1);tp0=TP[j][0];ao=PCO[j]
    col=b_(-COLW,COLW,34,47.45)
    left=lambda y1:unary_union([b_(-10.65,tp0-.45,19,y1),sec(ao-24.45,a-14,19,y1)])
    ob=[x[4] for x in PADS if x[2]=='LS_'+p and x[3]==[B]]
    Z.append(('SH_'+p,[FC],unary_union([clip(j,b_(-10.65,10.65,24.55,36.95)),b_(-10.65,10.65,31,36.95),col]),30))
    Z.append(('LS_'+p,[FC],clip(j,unary_union([b_(-12,10.3,19,24.15),left(29.4)])),40))
    Z.append(('SH_'+p,['In1.Cu'],unary_union([clip(j,b_(tp0-.6,10.65,24.75,36.95)),b_(-10.65,10.65,31.3,36.95),b_(-COLW,COLW,34,COLT)]),30))
    Z.append(('LS_'+p,['In1.Cu'],clip(j,unary_union([b_(-12,10.3,19,24.3),left(30.6)])),40))
    Z.append(('LS_'+p,I[1:],clip(j,unary_union([b_(-12,10.3,19,24.2),left(30.8)])),30))
    s=SG[j];q=(-10.3,5.9) if s<0 else (-5.9,10.3)
    sn=lambda t0,t1,y0,y1:bx(a,min(s*t0,s*t1),max(s*t0,s*t1),y0,y1)
    Z.append(('SH_'+p,[B],unary_union([b_(TP[j][0]-.4 if s<0 else -5.2,TP[j][1]+.2 if s<0 else 5.2,24.4,31.6),sn(4,6.9,27.6,31.6),b_(-3,3,31,36.9)]),30))
    Z.append(('LS_'+p,[B],clip(j,unary_union([b_(-12,10.3,19,24.1),left(27.4)]+([] if s>0 else [b_(-10.4,-7.2,19,27.3)]))),29))
    Z.append(('SNUB_'+p,[B],unary_union([x[4].buffer(.25) for x in PADS if x[2]=='SNUB_'+p]+[sn(11.6,13.9,29.5,31.0)]),50))
    c2=next(x[4] for x in PADS if x[0]=='C%d'%(211+j) and x[1]=='2')
    if s<0:Z.append(('LS_'+p,[B],unary_union([c2.buffer(.3),LineString([c2.centroid,ob[0].centroid]).buffer(.8)]),45))
    else:
        Z.append(('LS_'+p,[B],unary_union([c2.buffer(.3),b_(12.0,15.4,26.8,29.0)]),45))
        SNZ=unary_union([b_(5.4,7.4,23.5,29.3),b_(5.4,15.4,27.9,29.3)]);Z.append(('LS_'+p,['In2.Cu','In3.Cu'],SNZ,46))
Z.append(('V_IN',[FC],BD,1));Z.append(('V_IN',['In1.Cu','In3.Cu'],BD,1));Z.append(('GND',['In2.Cu','In4.Cu',B],BD,1))
# ground pads of the shunts reach In1 and In3 too
for a in PCO:Z.append(('GND',['In1.Cu','In3.Cu'],Polygon([polw(a-h+2.5,19),polw(a-h+2.5,32.3),polw(a-h-10.2,32.3),polw(a-h-10.2,19)]),25))
Z.append(('GND',[FC,'In1.Cu','In3.Cu'],Polygon([polw(PC[0]+h+4,19),polw(PC[0]+h+4,52),(70,140),(120,140)]),20))
for k,q in STC.items():
    for z in q:Z.append(({'GH':'SH_'+k[3:],'GL':'GND'}[k[:2]],['In3.Cu'],z,60))
bv=[x[4].buffer(.55) for x in PADS if x[2]=='V_IN' and B in x[3] and not x[5]]+[x[4].buffer(.8) for x in PADS if x[2]=='V_IN' and x[5]]
bv+=[bx(a,-12.6,12.3,35.3,38.25) for a in PC]
for q in getattr(unary_union(bv),'geoms',[unary_union(bv)]):Z.append(('V_IN',[B],q.buffer(.25).buffer(-.25),50))
# ---- via farms
_C={}
def tree_ok(net,pts_,vd=.5,inpad=()):
    key=(net,inpad)
    if key not in _C:_C[key]=_mk(net,vd,inpad)
    allob,padx,npth,bd_=_C[key];out=[];ex=np.array([(v[1],v[2],.66 if v[0]==net else .75) for v in VI]+[(1e9,1e9,0)]*len(pts_));ne=len(VI)
    for x,y in pts_:
        q=Point(x,y)
        if not bd_.contains(q) or allob.intersects(q) or padx.intersects(q) or npth.intersects(q):continue
        if (np.hypot(ex[:ne,0]-x,ex[:ne,1]-y)<ex[:ne,2]).any():continue
        out.append((net,x,y));ex[ne]=(x,y,.66);ne+=1
    VI.extend(out);return len(out)
def _mk(net,vd,inpad):
    ob={l:unary_union([x[4] for x in PADS if l in x[3] and x[2]!=net]+[LineString([t[2],t[3]]).buffer(t[4]/2) for t in TR if t[1]==l and t[0]!=net]) for l in LY}
    from shapely.prepared import prep as P_
    allob=P_(unary_union(list(ob.values())).buffer(CLR+vd/2+.05))
    padx=P_(unary_union([x[4] for x in PADS if not(x[0] in inpad)]).buffer(vd/2+.08))
    npth=P_(unary_union([x[4].buffer(1.85) for x in PADS if x[5] and x[2]=='']))
    bd_=P_(OUTL.buffer(-.9));return allob,padx,npth,bd_
cnt={}
TERM=('H8','H9','H10');BAT=('H11','H12');SHN=('R119','R121','R123');ICS=('IC103','IC104','IC105')
STZ={n:unary_union([z[2] for z in Z if z[3]==60 and z[0]!=n]).buffer(.47) for n in {x[2] for x in PADS}}
_t0=tree_ok
def tree_ok(net,pts_,vd=.5,inpad=()):
    u=STZ.get(net);return _t0(net,[q for q in pts_ if u is None or not u.intersects(Point(q))],vd,inpad)
rng=lambda x0,x1,n:np.linspace(x0,x1,n)
def spaced(P,d):
    o=[]
    for q in P:
        if all(math.dist(q,r)>=d for r in o) and fits('V_IN',q):o.append(q)
    return o
def fits(net,q):
    n=len(VI);r=tree_ok(net,[q]);del VI[n:];return r
for j,a in enumerate(PC):cnt['Vrow '+PH[j]]=tree_ok('V_IN',spaced([W(a,s*t,y) for y in (37.4,37.6,37.8,38.0,38.2) for t in np.arange(7.1,13.2,.1) for s in(1,-1)],1.12))
for j,a in enumerate(PC):
    p=PH[j];w_=lambda T,Y:[W(a,t,y) for y in Y for t in T]
    zz=lambda net,l:unary_union([z[2] for z in Z if z[0]==net and l in z[1]]).buffer(-.3)
    lf,l1,lb=(zz('LS_'+p,l) for l in(FC,'In1.Cu',B));sf,s1,sb=(zz('SH_'+p,l) for l in(FC,'In1.Cu',B));lfb=unary_union([z[2] for z in Z if z[0]=='LS_'+p and z[1]==[FC]]).buffer(.47)
    P1=next(x[4] for x in PADS if x[2]=='LS_'+p and x[3]==[B] and x[0] in SHN)
    ins=lambda P,*zs:[q for q in P if all(z.contains(Point(q)) for z in zs)]
    G_=[W(a,t,y) for y in np.arange(19.3,30.8,.33) for t in np.arange(-14,-3.6,.33)]
    cnt['LS_'+p+' shunt']=tree_ok('LS_'+p,ins(sorted(G_,key=lambda q:round(P1.distance(Point(q)),1)),lf,l1,P1.buffer(.6)),inpad=SHN)
    cnt['LS_'+p+' row']=tree_ok('LS_'+p,ins(w_(np.arange(-10,10.1,.1),(23.72,23.6,23.8,20.2,20.0,19.8,20.35)),lf,l1))
    pad=next(x[4] for x in PADS if x[0]==TERM[j]).buffer(-.3)
    cnt['SH_'+p]=tree_ok('SH_'+p,[q for q in ins(w_(np.arange(-6,6.1,.75),np.arange(24.9,31.6,.75))+w_(np.arange(-6,6.1,.25),np.arange(24.9,31.6,.25)),sf,s1,sb) if not lfb.contains(Point(q))],inpad=TERM)
    cnt['SHd_'+p]=tree_ok('SH_'+p,ins(w_(np.arange(-10.2,10.25,.15),(33.75,33.6,33.4,33.2,32.6)),sf,s1))
    cnt['SHhi_'+p]=tree_ok('SH_'+p,ins(w_(np.arange(-6.2,6.25,.15),(37.35,43.8))+[q for t in(3.2,-3.2,4.1,-4.1) for q in w_((t,),np.arange(37.3,44,.75))],sf,s1))
    if SG[j]>0:cnt['LS snub '+p]=tree_ok('LS_'+p,w_(np.arange(12.2,15.3,.1),(28.7,28.55,28.4,28.8)))
    a=PCO[j]
    gz=Polygon([polw(a-h+2.5,19),polw(a-h+2.5,32.3),polw(a-h-10.2,32.3),polw(a-h-10.2,19)]).buffer(-.3)
    fsh=unary_union([z[2] for z in Z if z[1]==[FC] and z[0][:2] in('SH','LS')])
    P_=[polw(a+o,r) for r in np.arange(20,32.3,.4) for o in np.arange(-24,-38,-.8)]
    cnt['GND shunt '+p]=tree_ok('GND',[q for q in sorted([q for q in P_ if SNZ.distance(Point(q))>.46],key=lambda q,P1=[x[4] for x in PADS if x[0]==SHN[j] and x[1]=='1'][0]:P1.distance(Point(q))) if gz.contains(Point(q))],inpad=SHN)
for n in BAT:
    q=next(x for x in PADS if x[0]==n);e=q[4].buffer(1.0);b_=e.bounds
    cnt[n]=tree_ok(q[2],[(x,y) for y in np.arange(b_[1],b_[3],1.05) for x in np.arange(b_[0],b_[2],1.05) if e.contains(Point(x,y))],inpad=BAT)
for n in ICS:
    q=next(x[4] for x in PADS if x[0]==n and x[1]=='9').buffer(-.25);b_=q.bounds
    cnt[n]=tree_ok('GND',[(x,y) for y in np.arange(b_[1],b_[3],.3) for x in np.arange(b_[0],b_[2],.3) if q.contains(Point(x,y))],inpad=ICS)
# battery + : under the upper bodies and beside their drain pads
for j,a in enumerate(PC):
    P_=[W(a,s*t,y) for t in(13.2,12.0,16.8) for s in(1,-1) for y in np.arange(37.4,47.4,1.17)]
    cnt['V_'+PH[j]]=tree_ok('V_IN',P_)
grid=[(x+(.6 if k%2 else 0),y) for k,y in enumerate(np.arange(48,136,1.05)) for x in np.arange(78,182,1.2)]
inn=unary_union([wedge for wedge in[Point(130,100).buffer(31.4).intersection(sec(PC[2]-h,PC[0]+h,1,40))]])
fshp=unary_union([z[2] for z in Z if z[1]==[FC] and z[0][:2] in('SH','LS')]).buffer(.3)
def nearp(net,layer,d,refs=None):
    u=unary_union([x[4] for x in PADS if x[2]==net and layer in x[3] and (refs is None or x[0][0] in refs)]).buffer(d)
    return [q for q in grid if u.contains(Point(q)) and not inn.contains(Point(q)) and not fshp.contains(Point(q))]
from shapely.prepared import prep as PR
def fast(n,q):return all(math.dist(q,v[1:])>.66 for v in VI)
def ensure(k):
    c=0;fz=PR(unary_union([z[2] for z in Z if z[1]==[FC] and z[0][:2] in('SH','LS')]))
    for x in PADS:
        if x[2] in('V_IN','GND') and x[3]==[B] and x[0][0] in 'CDFTJIR' and x[0] not in('R119','R121','R123'):
            e=x[4].buffer(1.0 if x[2]=='GND' and (x[4].centroid.y>108 or x[0]=='TH101') else .62);have=sum(1 for v in VI if v[0]==x[2] and e.contains(Point(v[1:])))
            if have>=k:continue
            b=e.bounds;gr=[(u,w) for u in np.arange(b[0],b[2],.2) for w in np.arange(b[1],b[3],.2) if e.contains(Point(u,w))]
            gr.sort(key=lambda q:(fz.contains(Point(q)),-math.dist(q,(CX,CY))))
            n0=len(VI);tree_ok(x[2],gr);del VI[n0+k-have:]
            while x[0]!='TH101' and len(VI)-n0+have>1 and len(VI)>n0 and fz.contains(Point(VI[-1][1:])):VI.pop();c+=len(VI)-n0
            if have+len(VI)-n0==0:
                c0=x[4].centroid;oth=unary_union([y[4] for y in PADS if B in y[3] and y[2]!=x[2]]+[LineString([t[2],t[3]]).buffer(t[4]/2) for t in TR if t[1]==B and t[0]!=x[2]]+[Point(v[1:]).buffer(.25) for v in VI if v[0]!=x[2]])
                e2=x[4].buffer(3);b=e2.bounds;g2=[(u,w) for u in np.arange(b[0],b[2],.25) for w in np.arange(b[1],b[3],.25) if e2.contains(Point(u,w)) and not fz.contains(Point(u,w)) and LineString([c0,(u,w)]).distance(oth)>.41]
                g2.sort(key=lambda q:x[4].distance(Point(q)))
                for q in g2:
                    if fast(x[2],q) and tree_ok(x[2],[q]):TR.append((x[2],B,tuple(c0.coords[0]),q,.4));print('offset via',x[0],x[2],round(x[4].distance(Point(q)),2));break
                else:
                    cand=sorted([y for y in PADS if B in y[3] and y[2]==x[2] and y[0]!=x[0]],key=lambda y:y[4].distance(x[4]))[:4]
                    for y in cand:
                        if LineString([c0,y[4].centroid]).distance(oth)>.41:TR.append((x[2],B,tuple(c0.coords[0]),tuple(y[4].centroid.coords[0]),.4));print('bridge',x[0],y[0]);break
                    else:print('no via possible at',x[0],x[1],x[2])
    return c
cnt['pads']=ensure(2)
cnt['V fet']=0;cnt['V B']=tree_ok('V_IN',nearp('V_IN',B,1.0));cnt['G B']=tree_ok('GND',nearp('GND',B,1.2))
print(cnt,'total vias',len(VI))
# ---- fills
for v in [v for v in VI if v[0]=='GND']:
    q=Point(v[1:]).buffer(.25);m=[t for t in TR if t[0]!='GND' and LineString([t[2],t[3]]).buffer(t[4]/2).distance(q)<.2]
    if m:
        e=[t for t in TR if t[0]=='GND' and min(math.dist(t[2],v[1:]),math.dist(t[3],v[1:]))<.02]
        print('tight GND via',v,m,len(e))
        if not e:VI.remove(v)
        else:
            a_,b_=np.array(m[0][2]),np.array(m[0][3]);d=(b_-a_)/math.dist(a_,b_);n_=np.array([-d[1],d[0]]);w=np.array(v[1:]);n_=n_*np.sign(np.dot(w-a_,n_));nw=tuple(float(x) for x in w+n_*.03)
            VI[VI.index(v)]=('GND',*nw)
            for i,t in enumerate(TR):
                if t[0]=='GND':TR[i]=(t[0],t[1],*[nw if math.dist(p,v[1:])<.02 else p for p in t[2:4]],t[4])
def fill():
    out={}
    for l in LY:
        zs=sorted([z for z in Z if l in z[1]],key=lambda z:-z[3]);done=[]
        obj=[(x[2],x[4],1.55 if x[0] in('H1','H2','H3','H4') else .25 if x[5] and x[2]=='' else CLR) for x in PADS if l in x[3]]+[(t[0],LineString([t[2],t[3]]).buffer(t[4]/2),CLR) for t in TR if t[1]==l]+[(v[0],Point(v[1:]).buffer(.25,8),CLR) for v in VI]
        nets={z[0] for z in zs};ob={n:unary_union([p.buffer(c) for m,p,c in obj if m!=n]) for n in nets};own={n:unary_union([p for m,p,c in obj if m==n]) for n in nets}
        for n,_,p,pr in zs:
            q=p.intersection(BD).difference(ob[n])
            for m,d,pp in done:
                q=q.difference(d.buffer(CLR+.02) if m!=n else d.buffer(-.0))
            q=q.buffer(-.1).buffer(.1)
            q=[k for k in getattr(q,'geoms',[q]) if k.area>.1 and k.intersects(own[n])]
            if q:u=unary_union(q);done.append((n,u,pr));out.setdefault(l,[]).append((n,u))
    return out
if __name__=='__main__':
    FL=fill();pickle.dump((FL,TR,VI,Z),open('/tmp/w13/fill.pkl','wb'))
    for l in LY:print(l,{n:0 for n,_ in FL[l]} and {n:round(sum(p.area for m,p in FL[l] if m==n)) for n in sorted({m for m,_ in FL[l]})})
    if 'pic' not in sys.argv:sys.exit()
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    col=lambda n:{'V_IN':'#e4572e','GND':'#777','SH_':'#5b8fd6','LS_':'#d6a400','GH_':'#8e44ad','GL_':'#16a085'}.get(n if n in('V_IN','GND') else n[:3],'#e91e63')
    fig,axs=plt.subplots(2,3,figsize=(27,19))
    for x,l in zip(axs.flat,LY):
        x.plot(*OUTL.exterior.xy,'k',lw=1.5)
        for n,p in FL[l]:
            for q in getattr(p,'geoms',[p]):
                from matplotlib.path import Path as MP;from matplotlib.patches import PathPatch
                V=[];C=[]
                for r in [q.exterior,*q.interiors]:c=list(r.coords);V+=c;C+=[1]+[2]*(len(c)-2)+[79]
                x.add_patch(PathPatch(MP(V,C),fc=col(n),ec='none',alpha=.8))
        for t in TR:
            if t[1]==l:x.plot(*zip(t[2],t[3]),color=col(t[0]),lw=2)
        for p in PADS:
            if l in p[3]:x.fill(*p[4].exterior.xy,fc=col(p[2]) if p[2] else 'w',ec='k',lw=.4)
        for v in VI:x.plot(v[1],v[2],'.',color='w',ms=1.5)
        x.set_aspect('equal');x.set_xlim(183,77);x.set_ylim(136,47);x.axis('off');x.set_title(l,fontsize=20)
    plt.tight_layout();fig.suptitle('Copper by layer, seen from the motor side: red battery +, grey ground, blue phase, yellow low-side source',fontsize=24);plt.savefig('/tmp/w13/fill.png',dpi=int(__import__("os").environ.get("DPI","70")))
