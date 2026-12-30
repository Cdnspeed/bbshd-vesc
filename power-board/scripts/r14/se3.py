from sp import *
import itertools
from shapely.prepared import prep
from shapely.strtree import STRtree
def rect(c,w,h,a):return af.rotate(box(c[0]-w/2,c[1]-h/2,c[0]+w/2,c[1]+h/2),a,origin=c)
crt=unary_union([c for n,c in CB])
KO=unary_union([x[4].buffer(1.6) for x in PADS if x[0] in('H1','H2','H3','H4')])
SZ6=(.8,.8,.95,2.6,1.2);SZ8=(.95,1.0,1.4,3.1,1.6)
SRC={'GH':'SH','GL':'LS'}
STEP=15
trk={l:[(t[0],LineString([t[2],t[3]]).buffer(t[4]/2)) for t in TR if t[1]==l] for l in LY}
def forb(net,l,d,vias=True):
    return [x[4].buffer(d) for x in PADS if l in x[3] and x[2]!=net]+[p.buffer(d) for n,p in trk[l] if n!=net]+([Point(v[1:]).buffer(.25+d) for v in VI if v[0]!=net] if vias else [])
def run(p,n1):
    gn=n1+'_'+p;sn=SRC[n1]+'_'+p
    # allowed pad area on B
    A=lambda net:OUTL.buffer(-.65).difference(unary_union(forb(net,B,.2)))
    Ag,As=A(gn),A(sn)
    viaok=lambda net:OUTL.buffer(-.9).difference(unary_union([q for l in LY for q in forb(net,l,.45,False)]+[Point(v[1:]).buffer(.66 if v[0]==net else .75) for v in VI]+[x[4].buffer(.3) for x in PADS if (x[3]!=[B] or x[2]!=net) and not (x[2]==net and x[1]=='G') and x[0] not in NEW]+[KO.buffer(.3)]))
    Vg,Vs=viaok(gn),viaok(sn)
    # vias must land on own copper on F (gate) / any pour (source)
    gF=unary_union([q for n,q in trk['F.Cu'] if n==gn and 1]);g2=unary_union([q for l in('In2.Cu',) for n,q in trk[l] if n==gn])
    sp_=unary_union([q.buffer(-.3) for l in('F.Cu','In1.Cu') for n,q in FL[l] if n==sn])
    GP=unary_union([x[4].buffer(-.26) for x in PADS if x[2]==gn and x[1]=='G']);Vg=Vg.intersection(unary_union([gF,g2]).buffer(.05).union(GP));SB=unary_union([q for n,q in FL[B] if n==sn]).buffer(-.3);Vs=Vs.intersection(sp_)
    gv=[v[1:] for v in VI if v[0]==gn];sv=[v[1:] for v in VI if v[0]==sn]
    return dict(Ag=Ag,As=As,Vg=Vg,Vs=Vs,gv=gv,sv=sv,gn=gn,sn=sn,SB=SB)
def cand(R,cl=.05,sz='0402',maxg=4,maxs=2.5):
    hp,pw,ph,cw,ch={'0402':(.48,.56,.62,1.9,.95),'0603':SZ6,'0805':SZ8}[sz]
    out=[];Ag,As=prep(R['Ag'].buffer(-.0)),prep(R['As']);C=prep(crt.buffer(cl).union(KO))
    gall=[(tuple(v),0) for v in R['gv']];
    # sample new gate via points
    if not R['Vg'].is_empty:
        b=R['Vg'].bounds;gall+=[((x,y),1) for x in np.arange(b[0],b[2],.3) for y in np.arange(b[1],b[3],.3) if R['Vg'].contains(Point(x,y))]
    for q in getattr(R['Vg'],'geoms',[R['Vg']]):
        if q.area>1e-4:c=q.representative_point();gall.append(((c.x,c.y),1));c=q.centroid;gall.append(((c.x,c.y),1)) if q.contains(c) else 0
    pts={}
    Vs=prep(R['Vs']) ;SBp=prep(R['SB']);trB=prep(R['Ag'].buffer(-.15))
    seen=set()
    for (gx,gy),new in gall:
        for dx in np.arange(-maxg,maxg+.01,.4):
            for dy in np.arange(-maxg,maxg+.01,.4):
                pg=(gx+dx,gy+dy);d=math.hypot(dx,dy)
                if d>maxg or not Ag.contains(Point(pg)):continue
                if d>.1 and not trB.contains(LineString([(gx,gy),pg])):continue
                k=(round(pg[0]*2),round(pg[1]*2),new,round(gx,1),round(gy,1))
                if k in seen:continue
                seen.add(k)
                for a in range(0,360,STEP):
                    u=(math.cos(math.radians(a)),math.sin(math.radians(a)));c=(pg[0]+hp*u[0],pg[1]+hp*u[1]);ps=(pg[0]+2*hp*u[0],pg[1]+2*hp*u[1])
                    if C.intersects(rect(c,cw,ch,a)):continue
                    if not Ag.contains(rect(pg,pw,ph,a)) or not As.contains(rect(ps,pw,ph,a)):continue
                    # source: new via at pad or nearby
                    best=ps if SBp.contains(Point(ps)) else None
                    for q in ([] if best else [ps])+([] if best else [(ps[0]+r*math.cos(t),ps[1]+r*math.sin(t)) for r in(.8,1.3,1.8,2.4) for t in np.arange(0,6.28,.52)]):
                        if math.dist(q,(gx,gy))<.7:continue
                        if Vs.contains(Point(q)) and (q==ps or As.contains(LineString([ps,q]).buffer(.15))):best=q;break
                    if best is None:
                        for q in R['sv']:
                            if math.dist(q,ps)<maxs and As.contains(LineString([ps,q]).buffer(.15)):best=q;break
                    if best:out.append((round(d+math.dist(best,ps)+.3*new,2),new,(round(gx,2),round(gy,2)),c,a,best))
    return sorted(out)
if __name__=='__main__':
    for p in 'ABC':
        for n in('GH','GL'):
            R=run(p,n);o=cand(R);print(R['gn'],'n',len(o))
            sh=[]
            for z in o:
                if all(math.dist(z[3],w[3])>1.5 for w in sh):sh.append(z)
                if len(sh)>=8:break
            for z in sh:print('   ',z[0],'newvia' if z[1] else 'via',z[2],'c',[round(v,2) for v in z[3]],z[4],[round(v,2) for v in z[5]])
