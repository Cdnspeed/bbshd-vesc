import sys;sys.path.insert(0,'/root/w')
from fit9 import *
import itertools
d=json.load(open('pl871.json'))
SMD=lambda n:n[0]!='H'
hs=shapely.union_all([Point(v).buffer(1.05) for v in HN.values()]);con=shapely.union_all([Point(*k2f(*p['mating_pin_xy'])).buffer(1.1) for v in I['connectors'].values() for p in v['pins'].values()]);fix=hs.union(con)
def bad(D,names=None,c=.4):
    o=[];G={n:g(n,*D[n]) for n in D if SMD(n)}
    for n in (names or G):
        if not ins.contains(G[n]):o.append((n,'edge',round(G[n].difference(ins).area,2)))
        if G[n].distance(fix)<.4:o.append((n,'hole'))
        for m in G:
            if m!=n and D[m][3]==D[n][3] and G[m].distance(G[n])<c-.01 and (names is None or m not in names or m>n):o.append((n,m,round(G[m].distance(G[n]),2)))
    return o
if __name__=='__main__':
    b0=bad(d);print(len(b0),b0)
    CL='L101 U101 C101 C102 C103 C104 C106 R103 R104 R105 R106 R110 C201 R125 R111 R201 Q101 R112 D103 C114 R113'.split()
    print({n:d[n] for n in CL+['J101','F1','R102','C48_2','C48_1','U2','Q102','R114','Q105','C107','R115','D105','D104']})
    for dx in np.arange(.5,3.1,.25):
        for dy in np.arange(-1.5,1.6,.25):
            D={k:list(v) for k,v in d.items()}
            for n in CL:D[n][0]+=dx;D[n][1]+=dy
            b=bad(D,CL)
            if len(b)<9:print(round(dx,2),round(dy,2),len(b),b[:9])
