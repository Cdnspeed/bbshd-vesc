import sys;sys.path.insert(0,'/tmp/w13');from cu import *
from shapely.strtree import STRtree
from sol import FL
S_=[(g(s,'net')[0][-1],g(s,'layer')[0][1],LineString([[float(v) for v in g(s,k)[0][1:3]] for k in('start','end')]).buffer(float(g(s,'width')[0][1])/2)) for s in g(bd,'segment')]
V_=[(g(v,'net')[0][-1],[float(z) for z in g(v,'at')[0][1:3]]) for v in g(bd,'via')]
worst=9;bad=[]
for l in LY:
    O=[(x[2],x[4],x[0]+'.'+x[1]) for x in PADS if l in x[3]]+[(n,p,'trk') for n,k,p in S_ if k==l]+[(n,Point(v).buffer(.25),'via') for n,v in V_]+[(n,q,'fill') for n,p in FL[l] for q in getattr(p,'geoms',[p])]
    T=STRtree([o[1] for o in O])
    for i,o in enumerate(O):
        for j in T.query(o[1].buffer(.2)):
            if j<=i or O[j][0]==o[0]:continue
            if o[2].split('.')[0]==O[j][2].split('.')[0] and '.' in o[2]:continue
            d=o[1].distance(O[j][1]);worst=min(worst,d)
            if d<.175:bad.append((l,o[2],o[0],O[j][2],O[j][0],round(d,3)))
print('min clearance between nets',round(worst,3),'violations',len(bad),bad[:12])
H=[(n,v,.15) for n,v in V_]+[(x[2],x[4].centroid.coords[0],None) for x in PADS if x[5]]
print('via hole-to-hole min',round(min(math.dist(a[1],b[1])-.3 for i,a in enumerate(H[:len(V_)]) for b in H[i+1:len(V_)] if abs(a[1][0]-b[1][0])<1.2),3))
print('copper to edge',round(min(OUTL.exterior.distance(Point(v).buffer(.25)) for _,v in V_),2),round(min(OUTL.exterior.distance(p) for l in LY for _,p in FL[l]),2),'pads',round(min((OUTL.exterior.distance(x[4]),x[0]) for x in PADS if x[2])[0],2))
import networkx as nx
G=nx.Graph();N=[]
for l in LY:
    for n,p in [(x[2],x[4]) for x in PADS if l in x[3] and x[2]]+[(n,p) for n,k,p in S_ if k==l]+[(n,Point(v).buffer(.25)) for n,v in V_]+[(n,q) for n,p in FL[l] for q in getattr(p,'geoms',[p])]:N.append((n,l,p))
for l in LY:
    I=[i for i,x in enumerate(N) if x[1]==l];T=STRtree([N[i][2] for i in I])
    for i in I:
        G.add_node(i)
        for j in T.query(N[i][2],'intersects'):
            if N[I[j]][0]==N[i][0]:G.add_edge(i,I[j])
key={}
for i,x in enumerate(N):
    if x[2].area<4 or True:
        k=(x[0],round(x[2].centroid.x,3),round(x[2].centroid.y,3),round(x[2].area,3))
        if k in key and N[key[k]][1]!=x[1] and (abs(x[2].area-Point(0,0).buffer(.25).area)<1e-6 or any(p[5] and p[4].equals(x[2]) for p in PADS)):G.add_edge(i,key[k])
        key[k]=i
for n in sorted({x[0] for x in N}):
    c=[c for c in nx.connected_components(G) if N[next(iter(c))][0]==n]
    pc=[sum(any(N[i][2].equals(p[4]) for p in PADS if p[2]==n) for i in k) for k in c] if len(c)>1 else [];nm=[[p[0]+'.'+p[1] for p in PADS if p[2]==n and any(N[i][2].equals(p[4]) for i in k)] for k in c]
    if len(c)>1:print('NET',n,'pieces',len(c),'pads in pieces',pc[:8],[z for z in nm if len(z)<20])
print('connectivity checked',len({x[0] for x in N}),'nets, tracks',len(S_),'vias',len(V_),'zones',len(g(bd,'zone')))
