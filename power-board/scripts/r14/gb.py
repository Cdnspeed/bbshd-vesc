from ch6 import *
import se3
se3.STEP=10
S=LineString
def axis(p):
    s,h=SL[p];o=next(x[4] for x in PADS if x[0]==h).centroid.coords[0]
    return S([o]+({'A':[(110.2,86.3)]}.get(p,[]))+[s])
def gap(p,q):
    h=next(x[4] for x in PADS if x[0]==SL[p][1]);s=SL[p][0]
    return round(axis(p).distance(q)-3.25,2),round(h.distance(q),2),round(Point(s).distance(q)-3.25,2)
MV=json.load(open('/tmp/kc/root/work/mv.json'))
if __name__=='__main__':
    print('=====');print({h:[round(v,1) for v in next(x[4] for x in PADS if x[0]==h).bounds] for h in('H8','H9','H10')})
    for r,v in MV.items():
        q=rect(v[4],*((2.8,1.4) if r[0]=='C' else (2.4,1.0)),v[5]);print(r,'gap insul,pad,slot',gap(r and v[0][-1],q))
    for sz in('0805','0603'):
        R=run('B','GL');o=cand(R,cl=.1,sz=sz,maxg=6,maxs=3.5);cw,ch={'0603':(2.4,1.0),'0805':(2.8,1.4)}[sz]
        L=[]
        for z in o:
            q=rect(z[3],cw,ch,z[4])
            if HL.intersects(q):pass
            g=gap('B',q);L.append((min(g),g,z,round(math.dist(z[2],z[3]),1)))
        L.sort(key=lambda t:-t[0]);print(sz,len(L));sh=[]
        for t in L:
            if all(math.dist(t[2][3],w[2][3])>1.0 for w in sh):
                sh.append(t);print(t[0],t[1],t[2][0],[[round(float(a),2) for a in b] for b in(t[2][2],t[2][3],t[2][5])],t[2][4],t[3])
            if len(sh)>22:break
