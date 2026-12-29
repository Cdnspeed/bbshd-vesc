import sys;sys.argv=['x','1','symsq'];src=open('opt.py').read().split("sym,free=")[0];exec(src)
# exact square pattern: A=th0+pA, B, C ; two rows ; scan
rng=np.random.default_rng(0);N=400000
def mk(n,c=None,s=1):
    lo=np.array([165,57,57,5.3,28,8.2,41]);hi=np.array([170,61,61,6.2,29.6,9,42.6])
    q=lo+(hi-lo)*rng.random((n,7)) if c is None else np.clip(c+s*(hi-lo)*rng.normal(size=(n,7)),lo-1,hi+1)
    z=np.zeros(n);k=z+90
    return q,np.stack([q[:,0],q[:,1],q[:,2],-q[:,3],q[:,4],k,q[:,3],q[:,4],k,-q[:,5],q[:,6],z,q[:,5],q[:,6],z],1)
def score(p):
    e_,s,g=gaps(p);same=I//4==J//4
    return np.minimum.reduce([e_.min(1),s.min((1,2))-1.4,np.where(same,g,9).min(1)+.45,np.where(same,9,g).min(1)+.1]),e_.min(1),s.min((1,2)),np.where(same,g,9).min(1),np.where(same,9,g).min(1)
dev=lambda q:abs(q[:,0]-163.85)+abs(q[:,0]-q[:,1]-109.35)+abs(q[:,0]-q[:,1]-q[:,2]-54.85)
q,p=mk(60000);best=None
for k in range(40):
    sc_=score(p);v=sc_[0]-.004*dev(q);i=v.argmax()
    if best is None or v[i]>best[0]:best=(v[i],q[i],[round(float(x[i]),2) for x in sc_])
    q,p=mk(8000,best[1],.3*.88**k)
print(best, 'centres',best[1][0],best[1][0]-best[1][1],best[1][0]-best[1][1]-best[1][2])
import pickle;pickle.dump(best,open('sq.pkl','wb'))
