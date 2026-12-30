from se import *
import sys
FC='F.Cu'
CF=[(n,court(f)) for n,f in F.items() if g(f,'layer')[0][1]=='F.Cu' and n not in NEW]
print('F side parts',[n for n,_ in CF])
cq=unary_union([c for _,c in CF])
P_=[x for x in PADS if x[0] not in NEW]
hol=[x[4].buffer(.3) for x in PADS if x[5] and x[2]]
SZ={'0805':(1.0,1.4,1.0,(3.5,1.95)),'0603':(.8,.95,.8,(2.95,1.45))}   # half pitch, w,h: pad centre offset, pad size along, across
SP={'0805':(1.05,1.3,1.45,(3.7,1.9)),'0603':(.85,1.0,1.0,(3.0,1.45))}
def runF(gn,sn,sz,gap,maxd):
    hp,pw,ph,(cw,ch)=SP[sz]
    fb=lambda net:unary_union([x[4].buffer(.2) for x in P_ if FC in x[3] and x[2]!=net]+[p.buffer(.2) for n,p in trk[FC] if n!=net]+[Point(v[1:]).buffer(.45) for v in VI if v[0]!=net]+hol)
    A=lambda net:OUTL.buffer(-.7).difference(fb(net))
    Ag,As=A(gn),A(sn);pg_=prep(Ag);ps_=prep(As);C=prep(cq.buffer(gap).union(KO.buffer(.0)))
    # sources: own-net F pour, or a via onto own pour
    sF=unary_union([q for n,q in FL[FC] if n==sn]);sFp=prep(sF.buffer(-.4))
    viaS=OUTL.buffer(-.9).difference(unary_union([q for l in LY for q in forb(sn,l,.45,False)]+[Point(v[1:]).buffer(.66 if v[0]==sn else .75) for v in VI]+[KO.buffer(.3)]))
    viaS=prep(viaS.intersection(unary_union([q.buffer(-.3) for l in('In1.Cu','In2.Cu','In3.Cu','In4.Cu') for n,q in FL[l] if n==sn])))
    G=[x[4].centroid.coords[0] for x in PADS if x[2]==gn and x[1]=='G']+[v[1:] for v in VI if v[0]==gn and v[2]<101]
    o=[]
    b=unary_union([Point(q).buffer(maxd) for q in G]).bounds
    for x in np.arange(b[0],b[2],.35):
        for y in np.arange(b[1],b[3],.35):
            if min(math.dist((x,y),q) for q in G)>maxd or not OUTL.contains(Point(x,y)) or C.contains(Point(x,y)):continue
            for a in range(0,360,15):
                if C.intersects(rect((x,y),cw,ch,a)):continue
                u=(math.cos(math.radians(a)),math.sin(math.radians(a)));pg=(x-hp*u[0],y-hp*u[1]);ps=(x+hp*u[0],y+hp*u[1])
                if not pg_.contains(rect(pg,pw,ph,a)) or not ps_.contains(rect(ps,pw,ph,a)):continue
                s=0 if sFp.intersects(rect(ps,pw,ph,a)) else None
                if s is None:
                    for r in(0,.5,.8,1.2,1.7,2.2):
                        for t in np.arange(0,6.28,.52):
                            q=(ps[0]+r*math.cos(t),ps[1]+r*math.sin(t))
                            if viaS.contains(Point(q)) and ps_.contains(LineString([ps,q]).buffer(.15)):s=r+.3;break
                        if s is not None:break
                if s is None:continue
                o.append((round(min(math.dist(pg,q) for q in G)+s,2),(round(x,2),round(y,2)),a,round(s,2)))
    return sorted(o)
if __name__=='__main__':
    for gn in('GH_A','GL_A','GH_B','GL_B','GH_C','GL_C'):
        sn={'GH':'SH','GL':'LS'}[gn[:2]]+gn[2:]
        old=[p for p in PADS if p[0] in NEW and p[2]==gn]
        G=[x[4].centroid.coords[0] for x in PADS if x[2]==gn and x[1]=='G']+[v[1:] for v in VI if v[0]==gn]
        print(gn,'now',[(p[0],round(min(math.dist(p[4].centroid.coords[0],q) for q in G),1)) for p in old])
        for sz in('0805','0603'):
            o=runF(gn,sn,sz,.6,13);sh=[]
            for z in o:
                if all(math.dist(z[1],w[1])>2.2 for w in sh):sh.append(z)
                if len(sh)>=6:break
            print('  ',sz,len(o),sh,flush=True)
