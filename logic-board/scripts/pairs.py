import pcbnew,sys,math
b=pcbnew.LoadBoard(sys.argv[1])
def pts(n):
    o=[]
    for t in b.GetTracks():
        if t.GetNetname()==n and t.GetClass()!='PCB_VIA':
            a,c=t.GetStart(),t.GetEnd();k=max(1,int(t.GetLength()/2e5))
            o+=[((a.x+(c.x-a.x)*i/k)/1e6,(a.y+(c.y-a.y)*i/k)/1e6,b.GetLayerName(t.GetLayer())) for i in range(k+1)]
    return o
for p in 'ABC':
    H,L=pts('SHUNT HIGH '+p),pts('SHUNT LOW '+p);d=[min((math.dist(q[:2],r[:2]),r[2]) for r in H) for q in L]
    print(p,'max gap %.2f mean %.2f'%(max(x[0] for x in d),sum(x[0] for x in d)/len(d)),'same layer %.2f'%(sum(x[1]==q[2] for x,q in zip(d,L))/len(L)))
