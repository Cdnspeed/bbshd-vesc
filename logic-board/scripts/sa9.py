import sys,random
from pl9 import *
import multiprocessing as mp
from nets9 import N
NN=dict(N)
NN.update({('H24','1'):'DD1',('D106','1'):'DD1',('H25','1'):'DD2',('D107','1'):'DD2',('SJ1','2'):'DD1',('SJ1','1'):'CANH',('SJ1','3'):'U1T',('R203','1'):'U1T',('R203','2'):'SCK',('SJ2','2'):'DD2',('SJ2','1'):'CANL',('SJ2','3'):'U1R',('R204','1'):'U1R',('R204','2'):'MISO',('SJ3','1'):'HLD',('SJ3','2'):'GND',('SJ3','3'):'BTN',('Q102','2'):'BTN',('R202','1'):'KEY SIGNAL',('R202','2'):'HLD'})
P['R111']=__import__('copy').deepcopy(P['R125'])
for _q in P['R111']['pads']:_q['net']=NN[('R111',_q['n'])]
D0={k:list(v) for k,v in d.items()}
D0['L101'][:2]=[151.25,77.75];D0['C107'][:2]=[143.5,77]
CONV='U101 C101 C102 C103 C104 R103 R104 R105 R106 R110'.split()
for n in CONV:D0[n][0]+=.75;D0[n][1]-=1.5
D0.update(SJ1=[121,75.4,90,1],SJ2=[121,80,90,1],SJ3=[142,74,0,1],R202=[142,72,0,1],R203=[118,83,0,1],R204=[116,83,0,1])
MOV=CONV+'C106 C107 C201 D103 D104 D105 R113 R115 C114 R112 Q101 R111 R201 R125 Q102 R114 Q105 SJ1 SJ2 SJ3 R202 R203 R204 R116 R145 R146 C119 R144 L101'.split()
W={'Net-(U101-SW)':3,'Net-(U101-FB)':2.5,'Net-(U101-BST)':3,'Net-(U101-RON)':2,'Net-(C104-Pad1)':1.5,'+12V':.5,'KEY':.4,'SCK':.3,'MISO':.3,'+3.3V VCC':0,'CANH':.8,'CANL':.8,'DD1':1,'DD2':1,'CAN_TX':0,'BTN':.6,'HLD':.6,'KEY SIGNAL':.4,'SUPPLY FUSED':.7}
nl={}
for (r,p),n in NN.items():
    if r in D0 and r in P and any(q['n']==p for q in P[r]['pads']) and n!='GND' and W.get(n,1)>0:nl.setdefault(n,set()).add((r,p))
nl={n:v for n,v in nl.items() if any(r in MOV for r,_ in v) and len(v)>1}
by={m:[n for n,v in nl.items() if any(r==m for r,_ in v)] for m in MOV}
def pw(D,rp):
    if rp[0][0]=='H':return tuple(HN[rp[0]])
    return pad(rp[0],*D[rp[0]],rp[1])
def mst(D,n):
    q=[pw(D,z) for z in nl[n]];q0=[q.pop()];L=0
    dist=[math.dist(q0[0],z) for z in q]
    while q:
        i=min(range(len(q)),key=dist.__getitem__);L+=dist[i];c=q.pop(i);dist.pop(i);dist=[min(a,math.dist(c,z)) for a,z in zip(dist,q)]
    return L*W.get(n,1)
occ={s:shapely.union_all([g(n,*D0[n]) for n in D0 if n[0]!='H' and n not in MOV and D0[n][3]==s]) for s in(0,1)}
mfix=fix
def one(D,G,m):
    o=G[m];s=0
    e=o.difference(ins).area
    if e>0:s+=2+4*e
    x=o.distance(occ[D[m][3]])
    if x<.42:s+=2+6*(.42-x)+3*o.intersection(occ[D[m][3]]).area
    if o.distance(mfix)<.4:s+=4
    for k in MOV:
        if k!=m and D[k][3]==D[m][3]:
            a,b=D[k],D[m]
            if abs(a[0]-b[0])+abs(a[1]-b[1])<14:
                x=o.distance(G[k])
                if x<.42:s+=2+8*(.42-x)+4*o.intersection(G[k]).area
    return s
SM=[m for m in MOV if m[0] in 'RC']
def al(D):
    s=0
    for m in SM:
        a=D[m];ok=0
        for k in SM:
            b=D[k]
            if k!=m and b[3]==a[3] and (b[2]-a[2])%180==0:
                X,Y=abs(a[0]-b[0]),abs(a[1]-b[1])
                if (X<.01 and Y<4.5) or (Y<.01 and X<4.5):ok=1;break
        s-=.8*ok
    return s
def spec(D):
    u=lambda k:pad('U101',*D['U101'],k);s=0
    for c in('C102','C101'):s+=(1.5 if c=='C102' else .8)*(math.dist(pad(c,*D[c],'1'),u('2'))+.6*math.dist(pad(c,*D[c],'2'),u('1')))
    s+=.5*math.dist(pad('C106',*D['C106'],'1'),pad('L101',*D['L101'],'2'))+.4*math.dist(pad('C107',*D['C107'],'1'),pad('L101',*D['L101'],'2'))
    s+=.3*math.dist(D['SJ1'][:2],D['SJ2'][:2])+(D['SJ1'][2]%180!=D['SJ2'][2]%180)*2+2*min(abs(D['SJ1'][1]-D['SJ2'][1]),1.5)
    s+=al(D)
    return s
def run(seed):
    R=random.Random(seed);D={k:list(v) for k,v in D0.items()};G={m:g(m,*D[m]) for m in MOV}
    nc={n:mst(D,n) for n in nl};sp=spec(D);NIT=int(sys.argv[1])
    best=None
    for it in range(NIT):
        T=4*(1-it/NIT)**2+.02;m=R.choice(MOV);o=list(D[m]);og=G[m];ms=[m]
        r=R.random();k=None
        if r<.12:
            k=R.choice(MOV)
            if k==m or D[k][3]!=D[m][3]:k=None
        if k:
            ok,okg=list(D[k]),G[k];b0=one(D,G,m)+one(D,G,k);D[m][:2],D[k][:2]=ok[:2],o[:2];G[m]=g(m,*D[m]);G[k]=g(k,*D[k]);ms=[m,k]
        else:
            b0=one(D,G,m)
            if r<.3 and m!='U101':D[m][2]=R.choice((0,90,180,270))
            else:
                z=R.choice((.25,.5,1,2,4)) if T>.5 else R.choice((.25,.25,.5,1));D[m][0]=round(D[m][0]+R.uniform(-z,z)*4)/4 if 0 else round((o[0]+R.uniform(-z,z))*4)/4;D[m][1]=round((o[1]+R.uniform(-z,z))*4)/4
            G[m]=g(m,*D[m])
        b1=sum(one(D,G,q) for q in ms);ch={n for q in ms for n in by[q]};nn={n:mst(D,n) for n in ch};s2=spec(D)
        de=(b1-b0)*(1+3*it/NIT)+sum(nn[n]-nc[n] for n in ch)+s2-sp
        if de<=0 or R.random()<math.exp(-de/T):nc.update(nn);sp=s2
        else:
            D[m]=o;G[m]=og
            if k:D[k]=ok;G[k]=okg
    return sum(nc.values())+sp+3*len(bad(D,MOV)),seed,D
if __name__=='__main__':
    with mp.Pool(4) as p:o=p.map(run,range(int(sys.argv[2])))
    o.sort(key=lambda z:z[0])
    for c,s,D in o:print(round(c,1),s,bad(D,MOV)[:6])
    json.dump(o[0][2],open('pl900.json','w'))
