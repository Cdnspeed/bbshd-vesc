from se2 import *
from multiprocessing import Pool
W_=unary_union([x[4] for x in PADS if x[0] in('H8','H9','H10')]).buffer(1.0)
HL=unary_union([x[4] for x in PADS if x[5] and x[2]]).buffer(1.2)
def job(k):
    p,n,sz=k;R=run(p,n);o=cand(R,cl=.1,sz=sz,maxg=5)
    L=.95 if sz=='0805' else .8
    o=[z for z in o if not W_.intersects(Point(z[3]).buffer(L)) and not HL.intersects(Point(z[3]).buffer(L)) and z[3][1]<101 and z[2][1]<101]
    return k,R['sn'],o
if __name__=='__main__':
    with Pool(4) as P:r=P.map(job,[(p,n,s) for p in 'ABC' for n in('GH','GL') for s in('0805','0603')],chunksize=1)
    pickle.dump(r,open('ch2.pkl','wb'))
    for k,sn,o in r:
        sh=[]
        for z in o:
            if all(math.dist(z[3],w[3])>1.8 for w in sh):sh.append(z)
            if len(sh)>=5:break
        print('##',k,len(o),[(z[0],z[1],[float(round(v,2)) for v in z[2]],[float(round(v,2)) for v in z[3]],z[4]) for z in sh])
