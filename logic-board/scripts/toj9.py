import pickle,json,sys,os
sys.path.insert(0,'/root/w')
from cfg9 import OUT;from frame import f2k
nets,RT,FIX,KC,bad,lanes=pickle.load(open(sys.argv[1],'rb'))
G=.1;X0,Y0=78.,46.;NX,NY=1040,900;SZ=NX*NY;LAY={8:['F.Cu','In2.Cu','In3.Cu','In5.Cu','In6.Cu','B.Cu'],6:['F.Cu','In2.Cu','In3.Cu','B.Cu'],4:['F.Cu','B.Cu']}[int(os.environ.get('LYR','8'))];W=[.15,.5,.3,.5]
T=[];V=set()
kk=lambda x,y:tuple(round(v,5) for v in f2k(x,y))
P=lambda u:kk(X0+(u%NX)*G,Y0+(u%SZ//NX)*G)
for n,(segs,f) in RT.items():
    for s in segs:
        run=[s[0]]
        def fl(run):
            if len(run)<2:return
            q=[run[0]]
            for a,b,c in zip(run,run[1:],run[2:]):
                if b-a!=c-b:q.append(b)
            q.append(run[-1])
            for a,b in zip(q,q[1:]):T.append((nets[n],LAY[a//SZ],W[KC[n]],P(a),P(b)))
        for a,b in zip(s,s[1:]):
            if a//SZ!=b//SZ:fl(run);run=[b];V.add((nets[n],)+P(a))
            else:run.append(b)
        fl(run)
for n,L in FIX.items():
    for x,y in L:V.add((nets[n],)+kk(float(x),float(y)))
for L in lanes:
    for a,b in zip(L,L[1:]):T.append(('+3.3V VCC','In3.Cu',.5,a,b))
json.dump(dict(tracks=T,vias=sorted(V),out=[kk(*q) for q in OUT.buffer(-.62).exterior.coords]),open(sys.argv[2],'w'));print(len(T),len(V))
