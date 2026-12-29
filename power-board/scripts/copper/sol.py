import sys;sys.path.insert(0,'/tmp/w13');from cu import *;from rt import Grid
import scipy.sparse as sp;from scipy.sparse.linalg import spsolve
FL,TR,VI,Z=pickle.load(open('/tmp/w13/fill.pkl','rb'))
H=.25
class GG(Grid):pass
def solve(net,src,snk,t,rho=2.2e-5,pic=None):  # src/snk: list of (pads, amps); rho ohm*mm at ~100C ; t mm per layer
    import rt;rt.G=H
    b=OUTL.bounds;g_=Grid(b[0]-1,b[1]-1,b[2]+1,b[3]+1)
    M=[]
    for l in LY:
        m=np.zeros((g_.h,g_.w),bool)
        for n,p in FL[l]:
            if n==net:m|=g_.ras(p)
        for x in PADS:
            if l in x[3] and x[2]==net:m|=g_.ras(x[4])
        M.append(m)
    M=np.array(M);idx=-np.ones(M.shape,int);idx[M]=np.arange(M.sum());N=M.sum()
    R=[];C=[];Vv=[]
    def link(a,b,gg):
        R.extend([a,b]);C.extend([b,a]);Vv.extend([gg,gg])
    for k in range(6):
        gs=t[k]/rho
        for d in((0,1),(1,0)):
            A_=idx[k][:g_.h-d[0],:g_.w-d[1]];B_=idx[k][d[0]:,d[1]:];q=(A_>=0)&(B_>=0);a,b_=A_[q],B_[q]
            R.append(a);C.append(b_);Vv.append(np.full(len(a),gs));R.append(b_);C.append(a);Vv.append(np.full(len(a),gs))
    ga=math.pi*.3*.025/rho;dz=.3
    r2,c2,v2=[],[],[];vs=[(v[1],v[2]) for v in VI if v[0]==net]+[(x[4].centroid.x,x[4].centroid.y) for x in PADS if x[2]==net and x[5]]
    vl=[]
    for x,y in vs:
        i,j=int((y-g_.y0)/H),int((x-g_.x0)/H);last=None
        for k in range(6):
            if idx[k,i,j]>=0:
                if last is not None:
                    gg=ga/(dz*(k-last));r2+=[idx[last,i,j],idx[k,i,j]];c2+=[idx[k,i,j],idx[last,i,j]];v2+=[gg,gg];vl.append((idx[last,i,j],idx[k,i,j],gg))
                last=k
    # the MOSFET can is one solid drain: tie its drain pads together
    for q in sorted({x[0] for x in PADS if x[2]==net and x[1]=='D'}):
        ds=[x for x in PADS if x[0]==q and x[1]=='D'];n_=[]
        for x in ds:
            m=g_.ras(x[4])&M[0];n_.append(idx[0][m])
        c0=[z[len(z)//2] for z in n_]
        for a_,b_ in zip(c0,c0[1:]):r2+=[a_,b_];c2+=[b_,a_];v2+=[1/20e-6]*2
    R=np.concatenate(R+[np.array(r2,int)]);C=np.concatenate(C+[np.array(c2,int)]);V=np.concatenate(Vv+[np.array(v2)])
    W_=sp.csr_matrix((V,(R,C)),(N,N));
    from scipy.sparse.csgraph import connected_components as cc
    nc,lab=cc(W_)
    I_=np.zeros(N);ps=[]
    def nodes(pp):
        o=[]
        for q in pp:
            k=LY.index(q[3][0] if not q[5] else 'B.Cu');m=g_.ras(q[4])&M[k];o.append(idx[k][m])
        return np.concatenate(o)
    for pp,a in src:n=nodes(pp);I_[n]+=a/len(n)
    sn=nodes(snk);main=lab[sn[0]]
    bad=sum(1 for pp,a in src if (lab[nodes(pp)]!=main).any())
    keep=np.flatnonzero(lab==main);rr=-np.ones(N,int);rr[keep]=np.arange(len(keep))
    L_=sp.diags(np.asarray(W_.sum(1)).ravel())-W_;L_=L_[keep][:,keep].tolil(copy=False).tocsr()
    gd=np.zeros(len(keep));gd[rr[sn]]=1e4;A=L_+sp.diags(gd)
    from scipy.sparse.linalg import cg,spilu,LinearOperator
    try:
        import pyamg;ml=pyamg.smoothed_aggregation_solver(A.tocsr());u=ml.solve(I_[keep],tol=1e-8,accel='cg')
    except ImportError:u=spsolve(A.tocsc(),I_[keep])
    U_=np.zeros(N);U_[keep]=u
    P=float(I_@U_);J=np.zeros(M.shape)
    for k in range(6):
        v=np.full(M[k].shape,np.nan);v[M[k]]=U_[idx[k][M[k]]]
        dx=np.nan_to_num(np.diff(v,axis=1,append=np.nan))/H/rho;dy=np.nan_to_num(np.diff(v,axis=0,append=np.nan))/H/rho
        J[k]=np.hypot(dx,dy)
    iv=[abs(U_[a]-U_[b_])*q for a,b_,q in vl]
    return dict(P=P,J=J,viamax=max(iv),nv=len(vs),bad=bad,vdrop=[float(U_[nodes(pp)].mean()) for pp,a in src],M=M)
