import sys;sys.path.insert(0,'/tmp/w13');from gr import *
def loc(a,x,y):
    dx,dy=130-x,100-y;s,c=math.sin(math.radians(a)),math.cos(math.radians(a));return dx*c-dy*s,dx*s+dy*c
o=[x for x in PADS if x[0] not in() and ('F.Cu' in x[3] or 'B.Cu' in x[3])]
P_={}
for net in('SHUNT HIGH C','SHUNT LOW C'):
    s=ESC[net][0];print(net,s,ESC[net][1],loc(PC[2],*ESC[net][1]))
    ob=unary_union([x[4] for x in o if x[2]!=net]);obB=unary_union([x[4] for x in o if x[2]!=net and 'B.Cu' in x[3]])
    c=[]
    for x in np.arange(149,154.2,.1):
        for y in np.arange(84,93,.1):
            q=Point(x,y);r=math.dist((x,y),(130,100))
            if ob.distance(q)>=.45 and OUTL.exterior.distance(q)>.9 and OUTL.contains(q):
                # two-piece trace: down the gap to k then to via
                d=np.array(ESC[net][1])-s;d/=np.hypot(*d)
                for k in np.arange(2.2,4.4,.2):
                    m=tuple(np.array(s)+d*k)
                    if LineString([s,m,(x,y)]).buffer(.085).distance(obB)>=.17:c.append((round(math.dist(s,m)+math.dist(m,(x,y)),2),round(x,1),round(y,1),round(r,2),round(k,1)));break
    c.sort();P_[net]=c;print(len(c),c[:3])
b=min(((h[0]+l[0],h,l) for h in P_['SHUNT HIGH C'][:200] for l in P_['SHUNT LOW C'][:200] if math.dist(h[1:3],l[1:3])>.72),default=None);print(b)
best=None
A_=[c for c in P_['SHUNT HIGH C'] if c[0]<5.6];B__=[c for c in P_['SHUNT LOW C'] if c[0]<5.6]
sh,sl=ESC['SHUNT HIGH C'][0],ESC['SHUNT LOW C'][0]
def okl(s,q,net):return LineString([s,q]).buffer(.085).distance(unary_union([x[4] for x in o if x[2]!=net and 'B.Cu' in x[3]]))>=.17
A_=[c for c in A_ if okl(sh,c[1:3],'SHUNT HIGH C')];B__=[c for c in B__ if okl(sl,c[1:3],'SHUNT LOW C')]
for h in A_:
    for l in B__:
        H_,L_=h[1:3],l[1:3]
        if math.dist(H_,L_)<.72 or LineString([sl,L_]).distance(Point(H_))<.54 or LineString([sh,H_]).distance(Point(L_))<.54 or LineString([sl,L_]).distance(LineString([sh,H_]))<.375:continue
        s=h[0]+l[0]
        if best is None or s<best[0]:best=(s,h,l)
print(len(A_),len(B__),best)
