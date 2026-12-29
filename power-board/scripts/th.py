from canopt_ import *
import pickle,itertools
F_=unary_union(fets(10.6,10.3)).buffer(.25)
# solder pads per lead row
lr=[]
for k,a in enumerate(th):
    for s in(-1,1):
        for e in(-1,1):
            lr.append(rec(a,s*tin,ri+e*6.8,9.2,2.4));lr.append(rec(a,s*to+e*6.8,ro,2.4,9.2))
F_=F_.union(unary_union(lr).buffer(.35))
bob=unary_union([q for n,q in {**part,**new}.items()]).buffer(.3).union(unary_union([Point(h).buffer(2.6) for h in SC]))
pr=.8  # pad radius, 0.8 mm hole
ok=[]
for x in np.arange(75,185,.2):
    for y in np.arange(46,140,.2):
        p=Point(x,y)
        if B.contains(p) and B.boundary.distance(p)>=pr+.5 and F_.distance(p)>=pr and bob.distance(p)>=pr:ok.append((x,y))
ok=np.array(ok);res={}
for n,v in d['capacitors'].items():
    c=np.array(v['center']);D=np.hypot(*(ok-c).T);C=ok[D<8.2]
    best=None
    for i in range(len(C)):
        dd=np.hypot(*(C-C[i]).T);J=np.where((dd>=3.6)&(dd<=9))[0]
        for j in J:
            if j<=i:continue
            u=C[i]-C[j];
            # rotation of can free: exits c +-2.5 along k
            k=u/np.hypot(*u);e1=c+2.5*k;e2=c-2.5*k
            m=max(np.hypot(*(C[i]-e1)),np.hypot(*(C[j]-e2)))
            if best is None or m<best[0]:best=(m,C[i],C[j],dd[j])
    a=math.degrees(math.atan2(100-c[1],c[0]-130))%360
    print(n,'angle %.1f'%a,'free spots',len(C),'lead bend mm',None if best is None else round(best[0],2),None if best is None else (best[1].round(1),best[2].round(1),round(best[3],1),'r',[round(math.dist(H,q),1) for q in best[1:3]],'edge',[round(B.boundary.distance(Point(q)),2) for q in best[1:3]]))
    res[n]=best
pickle.dump((ok,res),open('th.pkl','wb'))
