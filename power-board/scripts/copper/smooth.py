from gr import *
from shapely.strtree import STRtree
def smooth(R,specs,fixed,rounds=2):
    # fixed: list of (net,layer list,poly) copper that does not move (pads are added here); R: {name:(S,V)}
    W_={s['net']:(s['w'],s['dclr'] if s['comp'] else s['clr'],s['comp']) for s in specs}
    base=lambda n:n.split('#')[0]
    ob={l:[(x[2],x[4]) for x in PADS if l in x[3] and not(x[5] and x[2]=='')]+[(e[0],e[2]) for e in fixed if l in e[1]] for l in LY}
    np_=unary_union([p.buffer(1.7) for p in LX]);inn=OUTL.buffer(-.66);kz=Point(130,100).buffer(25.5)
    n0=sum(len(S) for S,V in R.values())
    for _ in range(rounds):
        for n in list(R):
            S,V=R[n];w,c,comp=W_[n];b=base(n);out=[]
            for l in sorted({s[0] for s in S}):
                O=[(m,p) for m,p in ob[l] if m!=b];C=[.205]*len(O)
                for m,(S2,V2) in R.items():
                    if base(m)==b:continue
                    O+=[(m,LineString([s[1],s[2]]).buffer(s[3]/2)) for s in S2 if s[0]==l and s[1]!=s[2]];C+=[max(c,W_[m][1])]*(len(O)-len(C))
                    O+=[(m,Point(v).buffer(.25)) for v in V2];C+=[.21]*(len(O)-len(C))
                if comp and l==I2:
                    k0=len(O);O+=[(m,p) for m,p in ob[I3] if m!=b];C+=[.29]*(len(O)-k0)
                T=STRtree([o[1] for o in O])
                def free(p,q):
                    if math.dist(p,q)<1e-6:return True
                    L=LineString([p,q]);B=L.buffer(w/2)
                    if not inn.contains(B) or B.intersects(np_):return False
                    if n[:5]=='SHUNT' and not kz.contains(L) and math.degrees(math.atan2(130-L.centroid.x,100-L.centroid.y))<100 and L.centroid.y<104:return False
                    return all(B.distance(O[k][1])>=C[k] for k in T.query(B.buffer(.6)))
                g_={};key=lambda p:(round(p[0],3),round(p[1],3))
                E=[s for s in S if s[0]==l]
                # split at touching nodes
                nodes={key(p) for s in E for p in(s[1],s[2])}|{key(v) for v in V}
                for s in E:
                    L=LineString([s[1],s[2]]);on=sorted({p for p in nodes if L.distance(Point(p))<.004}|{key(s[1]),key(s[2])},key=lambda p:math.dist(p,s[1]))
                    for p,q in zip(on,on[1:]):
                        if p!=q:g_.setdefault(p,set()).add(q);g_.setdefault(q,set()).add(p)
                vs={key(v) for v in V};padn={p for p in g_ if any(m==b and P.buffer(.02).contains(Point(p)) for m,P in ob[l])}
                stop={p for p in g_ if len(g_[p])!=2 or p in vs}
                seen=set()
                for p in stop:
                    for q in g_[p]:
                        if (p,q) in seen:continue
                        ch=[p,q];seen.add((p,q))
                        while ch[-1] not in stop:
                            nx=[z for z in g_[ch[-1]] if z!=ch[-2]][0];ch.append(nx)
                        seen.add((ch[-1],ch[-2]))
                        # keep one point inside every own pad the chain passes through
                        must=[0]+[i for i in range(1,len(ch)-1) if ch[i] in padn and not(ch[i-1] in padn and ch[i+1] in padn)]+[len(ch)-1]
                        D=[]
                        for a_,b_ in zip(must,must[1:]):
                            seg=ch[a_:b_+1];d=[]
                            for u,v in zip(seg,seg[1:]):
                                k=max(1,int(math.dist(u,v)/.8));d+=[(u[0]+(v[0]-u[0])*t/k,u[1]+(v[1]-u[1])*t/k) for t in range(k)]
                            d.append(seg[-1]);i=0;pt_=[d[0]]
                            def octi(p,q):
                                dx,dy=q[0]-p[0],q[1]-p[1];ax,ay=abs(dx),abs(dy);m=min(ax,ay)
                                if m<.02 or abs(ax-ay)<.02:return [[q]]
                                g1=(p[0]+math.copysign(m,dx),p[1]+math.copysign(m,dy));g2=(q[0]-math.copysign(m,dx),q[1]-math.copysign(m,dy));return [[g1,q],[g2,q]]
                            def best(p,q):
                                for c_ in octi(p,q):
                                    z=[p]+c_
                                    if all(free(e,f) for e,f in zip(z,z[1:])):return c_
                                return [q] if math.dist(p,q)<.6 and free(p,q) else None
                            while i<len(d)-1:
                                j=len(d)-1;c_=None
                                while j>i+1:
                                    c_=best(d[i],d[j])
                                    if c_:break
                                    j=j-1 if j-i<12 else i+max(11,int((j-i)*.8))
                                if not c_:j=i+1;c_=[d[j]]
                                pt_+=c_;i=j
                            D+=pt_ if not D else pt_[1:]
                        q0=[D[0]]
                        for k in range(1,len(D)-1):
                            a1,b1,c1=q0[-1],D[k],D[k+1]
                            if abs((b1[0]-a1[0])*(c1[1]-a1[1])-(b1[1]-a1[1])*(c1[0]-a1[0]))>1e-6:q0.append(b1)
                        q0.append(D[-1]);out+=[(l,u,v,w) for u,v in zip(q0,q0[1:])]
            R[n]=(out,V)
    print('smoothing: segments',n0,'->',sum(len(S) for S,V in R.values()));return R
