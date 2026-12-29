
import sys;sys.path.insert(0,'/tmp/w13');from gr import *
C_=[(n,l or LY,p) for n,l,p in bus.copper()]+[(v[0],LY,Point(v[1:]).buffer(.25)) for v in PRE]+[(n,[LY[5]],LineString(e).buffer(.085)) for n,e in ESC.items()]
inn=OUTL.buffer(-.6);k=0
for i,(n,l,p) in enumerate(C_):
    if not inn.contains(p):print('EDGE',n,round(p.difference(inn).area,3),p.difference(inn).centroid)
    for q in LX:
        if p.distance(q.centroid)<2.6 and q.area<9:print('SCREW',n,round(p.distance(q.centroid),2))
    for x in PADS:
        if x[2] and x[2]!=n and set(l)&set(x[3]) and p.distance(x[4])<.199:print('PAD',n,x[0],x[1],x[2],round(p.distance(x[4]),3),l[0] if len(l)==1 else 'via',[round(c,1) for c in p.centroid.coords[0]])
    for m,l2,q in C_[:i]:
        if m!=n and not(m[:2] in('GH','GL') and n==bus.RET(m)) and set(l)&set(l2) and p.distance(q)<.199:print('BUS',n,m,sorted(set(l)&set(l2))[0],len(l),len(l2),round(p.distance(q),3),[round(c,1) for c in (p.intersection(q.buffer(.2))).centroid.coords[0]])
