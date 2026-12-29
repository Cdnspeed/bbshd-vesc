import json,math
from shapely.geometry import Polygon,box,Point,LineString
from shapely.ops import unary_union
d=json.load(open('pan.json'));B=Polygon(d['o']);x0,y0,x1,y1=B.bounds
x0=round(x0-.025,3);x1=round(x1+.025,3);y0=round(y0-.025,3);y1=round(y1+.025,3)
B=B.buffer(0);P=box(x0,y0-7,x1,y1+7);C=B.exterior;L=C.length
obs=unary_union([Polygon(c) for r,s,c in d['c'] if r[0]!='H'])
fr=P.difference(B.buffer(2)).buffer(-1.25).buffer(1.25,join_style=1).intersection(P)
# square the panel's outer corners again
pts=[(164.3,74.4),(152.3,92.8),(131.4,57.8),(113,113.8),(87.2,121.6),(95.7,69.3)]
tabs=[];holes=[];W=4.4;pit=.95
for p in pts:
    s=C.project(Point(p));q=[C.interpolate((s+(i-2)*pit)%L) for i in range(5)];e=[C.interpolate((s+t)%L) for t in(-W/2-.35,W/2+.35)]
    a,b=e;h=a.distance(b);n=((b.y-a.y)/h,-(b.x-a.x)/h);m=q[2]
    if B.contains(Point(m.x+n[0]*.5,m.y+n[1]*.5)):n=(-n[0],-n[1])
    tabs.append(Polygon([(a.x-n[0]*.4,a.y-n[1]*.4),(b.x-n[0]*.4,b.y-n[1]*.4),(b.x+n[0]*4,b.y+n[1]*4),(a.x+n[0]*4,a.y+n[1]*4)]))
    holes+=[(k.x+n[0]*.1,k.y+n[1]*.1) for k in q]
    near=sorted((round(Polygon(c).distance(LineString([a,b])),2),r) for r,sd,c in d['c'] if r[0]!='H')[:3];print(p,near)
S=unary_union([B,fr,*tabs])
S=S.buffer(.5).buffer(-.5)
S=S.intersection(P)
if S.geom_type!='Polygon':
    print([round(g.area,2) for g in S.geoms]);S=max(S.geoms,key=lambda g:g.area)
# corners
S=unary_union([S]+[box(X,Y,X+5,Y+5) for X in(x0,x1-5) for Y in(y0-7,y1+2)])
S=S.simplify(.0004)
chg=S.intersection(B.buffer(1.5)).difference(B).difference(unary_union([t.buffer(1) for t in tabs]));print('extra near board away from tabs',round(chg.area,3),'lost',round(B.difference(S).area,4))
print('solid',S.geom_type,'slots',len(S.interiors),[round(Polygon(i).area,1) for i in S.interiors],P.bounds)
gap=min(fr.difference(unary_union([t.buffer(.5) for t in tabs])).distance(B),9);print('gap',round(gap,3))
fid=[(x0+15,y0-7+3.85),(x1-15,y0-7+3.85),(x0+15,y1+7-3.85),(x1-25,y1+7-3.85)]
tool=[(X,Y) for X in(x0+5,x1-5) for Y in(y0-4.5,y1+4.5)]
for h in holes:
    assert obs.distance(Point(h))>.6
json.dump(dict(ext=list(S.exterior.coords),ints=[list(i.coords) for i in S.interiors],holes=holes,fid=fid,tool=tool,P=P.bounds),open('pan2.json','w'))
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as p
f,a=p.subplots(figsize=(11,10));a.fill(*S.exterior.xy,color='#9c9')
for i in S.interiors:a.fill(*i.xy,color='w')
for r,s,c in d['c']:a.fill(*zip(*c),color='b' if s=='F' else 'r',alpha=.3)
a.plot(*zip(*holes),'k.',ms=3);a.plot(*zip(*fid),'yo');a.plot(*zip(*tool),'ko');a.invert_yaxis();a.set_aspect('equal');p.tight_layout();p.savefig('panc.png',dpi=70)
