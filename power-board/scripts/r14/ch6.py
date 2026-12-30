from se3 import *
from multiprocessing import Pool
SL={'A':((119.301,80.207),'H8'),'B':((130.422,77.504),'H9'),'C':((143.362,81.897),'H10')}
def _hu(p,s,h):
    q=next(x[4] for x in PADS if x[0]==h);o=q.centroid.coords[0];r=list(q.minimum_rotated_rectangle.exterior.coords)[:4]
    m=sorted([((r[k][0]+r[(k+1)%4][0])/2,(r[k][1]+r[(k+1)%4][1])/2) for k in range(4)],key=lambda z:-math.dist(z,o))[:2]
    e=min(m,key=lambda z:math.dist(z,s));pt=[o,e,s]+({'A':[(110.2,86.3)]}.get(p,[]))
    return unary_union([MultiPoint(pt).convex_hull.buffer(3.25+.5),q.buffer(.8),Point(s).buffer(4.0)])
HU={p:_hu(p,s,h) for p,(s,h) in SL.items()}
W_=unary_union(list(HU.values()));HL=unary_union([x[4] for x in PADS if x[5] and x[2]]).buffer(1.2)
import se3
def job(k):
    se3.STEP=8 if k[0]=='B' else 15
    p,n,sz=k;R=run(p,n);o=cand(R,cl=.1,sz=sz,maxg=(3 if k[0]=='B' else 6),maxs=3.5);cw,ch={'0603':(2.4,1.0),'0805':(2.8,1.4)}[sz]
    return k,R['sn'],[z for z in o if not W_.intersects(rect(z[3],cw,ch,z[4])) and not HL.intersects(rect(z[3],cw,ch,z[4])) and z[3][1]<106]
if __name__=='__main__':
    MV=json.load(open('/tmp/kc/root/work/mv.json'))
    for r,v in MV.items():
        q=rect(v[4],*((2.8,1.4) if r[0]=='C' else (2.4,1.0)),v[5]);print(r,[round(x,1) for x in v[4]],'distance to wire area',round(min(h.distance(q) for h in HU.values()),2))
    with Pool(4) as P:r=P.map(job,[(p,'GL',s) for p in 'ABC' for s in('0805','0603')],chunksize=1)
    pickle.dump(r,open('ch6.pkl','wb'))
    for k,sn,o in r:
        sh=[]
        for z in o:
            if all(math.dist(z[3],w[3])>1.8 for w in sh):sh.append(z)
            if len(sh)>=6:break
        print('##',k,len(o),[(z[0],z[1],[float(round(v,2)) for v in z[2]],[float(round(v,2)) for v in z[3]],z[4],[float(round(v,1)) for v in z[5]]) for z in sh])
