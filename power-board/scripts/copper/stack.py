import sys;sys.path.insert(0,'/tmp/w13');import sol,run
from multiprocessing import Pool
import copy
FL0=sol.FL
V={'6L 2oz':([.07]*6,()),
 '6L 2oz out 1oz in':([.07,.035,.035,.035,.035,.07],()),
 '4L 2oz':([.07]*6,('In3.Cu','In4.Cu')),
 '4L 2oz out 1oz in':([.07,.035,.035,.07,.07,.07],('In3.Cu','In4.Cu')),
 '4L 4oz':([.14]*6,('In3.Cu','In4.Cu')),
 '4L 3oz':([.105]*6,('In3.Cu','In4.Cu')),
 '8L 2oz':([.07,.07,.07,.14,.14,.07],())}
def J(a):
    n,k=a;t,drop=V[n];run.t=t
    f={l:([] if l in drop else z) for l,z in FL0.items()}
    sol.FL.clear();sol.FL.update(f)
    if drop:
        P=[x for x in sol.PADS]
        sol.PADS[:]=[(x[0],x[1],x[2],[l for l in x[3] if l not in drop],*x[4:]) for x in P]
    _,d,_J=run.job(k);return n,k,d['R_uohm'],d['viamax'],d['bad']
if __name__=='__main__':
    ks=['V','G',('L',0),('L',1),('L',2),('H',0),('H',1),('H',2),('D',0),('D',1),('D',2)]
    names=sys.argv[1:] or list(V);R={}
    with Pool(4,maxtasksperchild=1) as p:
        for n,k,r,v,b in p.imap_unordered(J,[(n,k) for n in names for k in ks],chunksize=1):R[n,k]=(r,v,b)
    for n in names:
        a=lambda c:sum(R[n,(c,j)][0] for j in range(3))/3
        rv,rg=R[n,'V'][0],R[n,'G'][0];H,L,D=a('H'),a('L'),a('D')
        bat=1e4*(rv+rg)*1e-6;ph=3*106.07**2*.5*(H+L+D)*1e-6
        print(f'{n:20s} V {rv:.0f} G {rg:.0f} uohm  H {H:.0f} L {L:.0f} D {D:.0f}  battery loss@100A {bat:.1f} W  phase loss@150Apk {ph:.1f} W  worst via V {R[n,"V"][1]:.1f} G {R[n,"G"][1]:.1f} L {max(R[n,("L",j)][1] for j in range(3)):.1f} D {max(R[n,("D",j)][1] for j in range(3)):.1f}','bad',sum(R[n,k][2] for k in ks))
