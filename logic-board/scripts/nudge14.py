import json,math,sys
f=sys.argv[1];R=json.load(open(f));k=0
V=(-math.sin(math.radians(19.5)),-math.cos(math.radians(19.5)))
# keep 0.2 mm to R159 pad 2: move the D3 diagonal's near corner 3 um away
P=(99.86,90.52);T=[t for t in R['tracks'] if t[0]=='Net-(D3-A)' and t[1]=='F.Cu']
pts=sorted({tuple(p) for t in T for p in(t[3],t[4])},key=lambda p:math.dist(p,P));print(pts[:4])
for p in pts[:2]:
    d=math.dist(p,P);n=[round(p[0]+(p[0]-P[0])/d*.003,5),round(p[1]+(p[1]-P[1])/d*.003,5)]
    for z in R['tracks']+R['vias']:
        if z[0]!='Net-(D3-A)':continue
        if len(z)==3:
            if math.dist(z[1:],p)<1e-4:z[1],z[2]=n;k+=1
        else:
            for i in(3,4):
                if math.dist(z[i],p)<1e-4:z[i]=n;k+=1
print(k);json.dump(R,open(f,'w'))
