from gb import *
import se3
se3.STEP=15
DM={'0805':(2.8,1.4),'0603':(2.4,1.0)}
def job(p):
    R=run(p,'GL');R['Vg']=R['Vg'].buffer(-50) # existing vias only
    out={}
    for sz in DM:
        L=[]
        for z in cand(R,cl=.1,sz=sz,maxg=4.5,maxs=1.6):
            q=rect(z[3],*DM[sz],z[4])
            if z[3][1]>106:continue
            ps=(z[3][0]*2-0,0);g=gap(p,q)
            if min(g)<.9:continue
            L.append((z,g,q))
        out[sz]=L
    H=next(x[4] for x in PADS if x[0]==SL[p][1])
    pr=[];SBp=R['SB']
    cs=sorted(out['0805'],key=lambda t:t[0][0]-1.0*min(min(t[1]),2.5));rs=sorted(out['0603'],key=lambda t:.5*t[0][0]-min(min(t[1]),2.5))
    for c in cs[:150]:
        for r in rs[:1500]:
            if c[2].buffer(.45).intersects(r[2]):continue
            pr.append(((c[0][0]-min(min(c[1]),2.5))+.5*r[0][0]-min(min(r[1]),2.5),c,r));break
    pr.sort(key=lambda t:t[0])
    return p,len(out['0805']),len(out['0603']),[(s,[(t[0][:5]+(tuple(t[0][5]),SBp.contains(Point(t[0][5]))),t[1]) for t in(c,r)]) for s,c,r in pr[:4]]
if __name__=='__main__':
    with Pool(3) as P:
        r=P.map(job,'ABC')
    pickle.dump(r,open('pj.pkl','wb'));print('=====')
    for p,a,b,L in r:
        print(p,a,b)
        for s,x in L:
            for z,g in x:print('  ',round(s,2),z[0],[[round(float(v),2) for v in w] for w in(z[2],z[3],z[5])],z[4],'inpour',z[6],'gaps',g)
