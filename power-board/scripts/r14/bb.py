from gb import *
import se3
AX={p:axis(p) for p in'ABC'};HP={p:next(x[4] for x in PADS if x[0]==SL[p][1]) for p in'ABC'}
def gall(q):
    return round(min(a.distance(q) for a in AX.values())-3.25,2),round(min(h.distance(q) for h in HP.values()),2)
DM={'0805':(2.8,1.4),'0603':(2.4,1.0)}
def job(sz):
    se3.STEP=15;R=run('B','GL');L=[]
    for z in cand(R,cl=.1,sz=sz,maxg=8,maxs=3.5):
        if z[3][1]>95 or z[3][0]<108:continue
        q=rect(z[3],*DM[sz],z[4]);g=gall(q);L.append((min(g),g,z))
    return sz,L
if __name__=='__main__':
    print('=====')
    V=json.load(open('/tmp/kc/root/work/mv14.json'))
    for r,v in V.items():print(r,gall(rect(v[4],*DM['0805' if r[0]=='C' else '0603'],v[5])))
    print('Q6 gate',gall(Point(121.33,79.79)),'Q8 gate',gall(Point(131.49,76.07)),'edge at x 125',[round(y,1) for y in np.arange(78,84,.1) if OUTL.contains(Point(125,y))][-1])
    with Pool(2) as P:r=P.map(job,DM)
    pickle.dump(r,open('bb.pkl','wb'))
    for sz,L in r:
        for thr in(1.2,.5):
            K=sorted([t for t in L if t[0]>=thr],key=lambda t:t[2][0]);print(sz,'gap>=',thr,len(K));sh=[]
            for t in K:
                if all(math.dist(t[2][3],w[2][3])>1.2 for w in sh):sh.append(t);print('  ',t[0],t[1],t[2][0],t[2][1],[[round(float(a),2) for a in b] for b in(t[2][2],t[2][3],t[2][5])],t[2][4])
                if len(sh)>9:break
