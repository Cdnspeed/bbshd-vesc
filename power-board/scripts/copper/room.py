import sys;sys.path.insert(0,'/tmp/w10');from cu import *
LOG,=pickle.load(open('/tmp/w10/log6.pkl','rb'))
fc=unary_union([x[4] for x in PADS if 'F.Cu' in x[3] and not x[5]]+[court(f) for n,f in F.items() if n[0]=='Q'])
CAN=[n for n,f in F.items() if '100ZLH' in str(f[1])];print(CAN,[(n,[round(v,1) for v in at(F[n])[:2]],round(math.dist(at(F[n])[:2],(130,100)),1)) for n in CAN])
fix=unary_union([court(F[n]) for n in F if n[0] in 'HJ' ]+[Point(at(F[n])[:2]).buffer(2.6) for n in('H1','H2','H3','H4','H5')])
small=[n for n,f in F.items() if n not in CAN and n[0] in 'CRTFD' and 'B.Cu' in str(f)]
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
G=.25;xs=np.arange(76,184,G);ys=np.arange(46,150,G);X,Y=np.meshgrid(xs,ys);P=np.c_[X.ravel(),Y.ravel()]
import shapely
res={}
for D,p in((10,5),(12.5,5),(16,7.5),(18,7.5)):
    ok=OUTL.buffer(-(D/2+.3)).difference(unary_union([LOG.buffer(D/2+.45),fix.buffer(D/2+.45)]))
    # leads: both 1.6mm pads must clear MOSFET side
    m=shapely.contains_xy(ok,P[:,0],P[:,1]);no=fc.buffer(1.1)
    pts=[]
    for x,y in P[m]:
        for t in np.arange(0,180,15):
            dx,dy=p/2*math.cos(math.radians(t)),p/2*math.sin(math.radians(t))
            if not(no.contains(Point(x+dx,y+dy)) or no.contains(Point(x-dx,y-dy))):pts.append((x,y));break
    A=np.array(pts).reshape(-1,2);best=[]
    ang=(np.degrees(np.arctan2(130-A[:,0],100-A[:,1])) if len(A) else np.array([]))
    # greedy packing from many starts, sweep by angle
    rng=np.random.default_rng(0)
    for s in range(300):
        if not len(A):break
        o=np.argsort(ang*(1 if s%2 else -1)+rng.normal(0,.01+ (s%10)*.6,len(A)));av=np.ones(len(A),bool);sel=[]
        for i in o:
            if av[i]:sel.append(i);av&=np.hypot(*(A-A[i]).T)>=D+.4
        if len(sel)>len(best):best=sel
    res[D]=(ok,A,A[best] if len(best) else A);print(D,'spots',len(A),'max cans',len(best),[(round(float(a),1),round(float(b),1),round(float(ang[i]))) for i,(a,b) in zip(best,A[best])] if len(best) else '')
fig,ax=plt.subplots(1,4,figsize=(28,7))
for a,(D,(ok,A,S)) in zip(ax,res.items()):
    pl=lambda g,**k:[a.add_patch(plt.Polygon(np.array(z.exterior.coords),**k)) for z in getattr(g,'geoms',[g]) if z.geom_type=='Polygon']
    pl(OUTL,fc='#eee',ec='k');pl(LOG,fc='#9c9',alpha=.6);pl(fix,fc='#fc3');pl(unary_union([court(F[n]) for n in small]),fc='#aaa')
    for n in CAN:a.add_patch(plt.Circle(at(F[n])[:2],6.25,fill=False,ec='b',ls=':'))
    if len(A):a.plot(A[:,0],A[:,1],'r.',ms=1)
    for c in S:a.add_patch(plt.Circle(c,D/2,fill=False,ec='r',lw=2))
    a.set_title(f'{D} mm: {len(S)}');a.set_xlim(76,184);a.set_ylim(150,46);a.set_aspect('equal')
plt.tight_layout();plt.savefig('/tmp/w10/room.png',dpi=60)
