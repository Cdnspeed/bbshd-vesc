import sys,numpy as np
from scipy.ndimage import label
d=sys.argv[1];want=sys.argv[2:]
L=open(d+'/prob.txt').read().split('\n');W,H,G,n=L[0].split();W,H,n=int(W),int(H),int(n);k=1
for i in range(n):
    h=L[k].split();k+=1;T=[]
    for _ in range(int(h[4])):
        v=list(map(int,L[k].split()));k+=1;T.append(np.array(v[1:]).reshape(-1,3))
    if want and not any(w in h[0] for w in want):continue
    b=np.fromfile(f'{d}/{i}.bin',np.uint8).reshape(7,H,W);m=b[:6]>0;via=b[6]>0
    for t in T:
        for l,r,c in t:m[l,r,c]=True
    # label per layer, union through vias
    lab=np.zeros((6,H,W),int);off=0
    for l in range(6):
        q,z=label(m[l],np.ones((3,3)));lab[l]=np.where(q,q+off,0);off+=z
    p=list(range(off+1))
    def f(x):
        while p[x]!=x:p[x]=p[p[x]];x=p[x]
        return x
    for r,c in np.argwhere(via):
        q=[x for x in lab[:,r,c] if x]
        for x in q[1:]:p[f(x)]=f(q[0])
    for t in T:
        s={f(lab[tuple(x)]) for x in t}
        for x in t[1:]:p[f(lab[tuple(x)])]=f(lab[tuple(t[0])])
    print(h[0],[f(lab[tuple(t[0])]) for t in T],'n',[len(t) for t in T])
