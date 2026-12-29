from pg import *
import subprocess
from PIL import Image,ImageDraw
b=load(R9+'pcb');OUTL,_,_=outline(b,snap=4)
HS=[(161.9,84.0),(135.1,64.8),(104.1,75.6),(95.3,105.7)]
sc=[Point(p).buffer(2.6) for p in HS]
back=[Point(W(a,s*6.45,CANY)).buffer(6.5) for a in PC for s in(1,-1)]+[rec(a,t-1.35,t+1.35,34.2-2.05,34.2+2.05) for a in PC for t in(-11.2,-8,-4.8,-1.6,1.6,4.8,8,11.2)]+[rec(a+PER/2,-3.94,3.94,25.2-3.53,25.2+3.53) for a in PC]+[rec(a,-5.7,5.7,20.85,26.95) for a in PC]
PHI=float(sys.argv[1]) if len(sys.argv)>1 else 206
JMC=tuple(map(float,sys.argv[2].split(','))) if len(sys.argv)>2 else (102.6,124.2)
def wo(q,phi=PHI,O=JMC):
    th=math.radians(phi);return O[0]+q[0]*math.cos(th)+q[1]*math.sin(th),O[1]-q[0]*math.sin(th)+q[1]*math.cos(th)
def fr(q,phi=PHI,O=JMC):
    th=math.radians(phi);x,y=q[0]-O[0],q[1]-O[1];return x*math.cos(th)-y*math.sin(th),x*math.sin(th)+y*math.cos(th)
JMR=Polygon([wo(q) for q in((-10.35,-2.85),(10.35,-2.85),(10.35,2.85),(-10.35,2.85))])
if __name__=='__main__':
    print('JM edge',round(OUTL.exterior.distance(JMR),2) if OUTL.contains(JMR) else 'OUT')
    fet=unary_union([rec(PC[0],s*PI_-3.2,s*PI_+3.2,YI-5.1,YI+5.1) for s in(1,)]+[rec(PC[0],s*PO-5.1,s*PO+5.1,YO-3.2,YO+3.2) for s in(1,)])
    FREE=OUTL.buffer(-.7).difference(unary_union([x.buffer(.4) for x in back+sc]+[JMR.buffer(.2)])).intersection(Polygon([(78,98),(117,98),(117,136),(78,136)]))
    print('free',round(FREE.area))
    g2=float(sys.argv[3]) if len(sys.argv)>3 else .5
    two=lambda x,w,h:(2*x+w,h,[(-x,0),(x,0)])
    R08=two(.95,.7,1.3);C08=two(.95,.7,1.4);C06=two(.75,.6,.9);R04=two(.5,.5,.6);Dp=(1.1+.2,3.45,[(0,.65),(0,-1.25)])
    UU=(4.3,4.2,[(-1.9,1.2),(-1.9,.4),(-1.9,-.4),(-1.9,-1.2),(1.9,-1.2),(1.9,-.4),(1.9,.4),(1.9,1.2)])
    T1=dict(U=UU,CB=C06,CV=C08,RH=R08,RL=R08,DH=Dp,DL=Dp,RFH=R08,RFL=R08,PH=R04,PL=R04);N=list(T1);ix={n:i for i,n in enumerate(N)}
    jp=[(-9+2*(i//2),1.64 if i%2==0 else -1.64) for i in range(20)]
    FX=[];E=[]
    # lane targets toward the phases, header side target generic
    order=sys.argv[4] if len(sys.argv)>4 else 'ABC'
    lane=dict(A=(97.5,103),B=(98.5,103),C=(99.5,103))
    k1=len(FX);FX+=[fr(lane[p]) for p in order]
    k2=len(FX);FX+=[(x,1.6) for x in(3,5,7)]
    for a,ap,b_,bp,w in [('U',1,'CB',1,4),('U',3,'CB',0,4),('U',0,'CV',1,4),('U',6,'CV',0,3),('U',2,'RH',0,2),('U',2,'DH',0,2),('DH',1,'RFH',0,1.5),('RFH',1,'RH',1,1.5),('U',7,'RL',1,2),('U',7,'DL',0,2),('DL',1,'RFL',0,1.5),('RFL',1,'RL',0,1.5),('U',4,'PH',1,1),('U',5,'PL',0,1)]:E.append((ix[a],ap,ix[b_],bp,w))
    for a,ap,k,w in(('RH',1,k1,.6),('RL',0,k1,.5),('U',3,k1,.4),('PH',1,k2,.7),('PL',0,k2,.7)):E.append((ix[a],ap,-1,k,w))
    pol_=[Polygon([fr(q) for q in z.exterior.coords],[[fr(q) for q in i.coords] for i in z.interiors]) for z in getattr(FREE,'geoms',[FREE])];fl=unary_union(pol_);bb=fl.bounds
    G_=.1;Wd=int((bb[2]-bb[0])/G_)+4;H=int((bb[3]-bb[1])/G_)+4;X0,Y0=bb[0]-.2,bb[1]-.2
    im=Image.new('1',(Wd,H));d=ImageDraw.Draw(im)
    for z in getattr(fl,'geoms',[fl]):
        d.polygon([((x-X0)/G_,(y-Y0)/G_) for x,y in z.exterior.coords],fill=1)
        for i in z.interiors:d.polygon([((x-X0)/G_,(y-Y0)/G_) for x,y in i.coords],fill=0)
    A=np.array(im).astype(int);s=f'{Wd} {H} {X0} {Y0} {G_}\n'+'\n'.join(''.join(map(str,r)) for r in A)+f'\n{len(N)}\n'
    for n in N:w,h,p=T1[n];s+=f'{w+g2} {h+g2} {len(p)} '+' '.join(f'{a} {b}' for a,b in p)+'\n'
    s+=f'{len(FX)} '+' '.join(f'{a} {b}' for a,b in FX)+f'\n{len(E)}\n'+''.join('%d %d %d %d %g\n'%(e if len(e)==5 else 0) for e in E)+'5.8 9 -0.001 0.001\n'
    ps=[subprocess.Popen(['./md',str(i+1),'25'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) for i in range(4)]
    for p in ps:p.stdin.write(s);p.stdin.close()
    R=[]
    for p in ps:
        l=p.stdout.read().split('\n');h=list(map(float,l[0].split()));R.append((h,[tuple(map(float,x.split())) for x in l[1:] if x]))
    R.sort(key=lambda r:(r[0][1]>1e-6,r[0][1] if r[0][1]>1e-6 else r[0][0]));print([[round(x,2) for x in r[0]] for r in R])
    pickle.dump((PHI,JMC,order,N,T1,R),open('/tmp/w13/lob.pkl','wb'))
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    f,ax=plt.subplots(1,3,figsize=(30,13))
    for a,(h,X) in zip(ax,R):
        for z in getattr(fl,'geoms',[fl]):
            a.fill(*z.exterior.xy,fc='#eee',ec='#999')
        for j in range(3):
            for n,(x,y,r) in zip(N,X):
                w_,h_=T1[n][:2];w_,h_=(h_,w_) if r%180 else (w_,h_);x+=(j-1)*h[2];y+=(j-1)*h[3];a.fill([x-w_/2,x+w_/2,x+w_/2,x-w_/2],[y-h_/2,y-h_/2,y+h_/2,y+h_/2],fc=['#9cf','#fc9','#9d9'][j],ec='k');a.text(x,y,n,ha='center',va='center',fontsize=9)
        a.set_aspect('equal');a.set_title(str([round(q,1) for q in h]))
    f.tight_layout();f.savefig('/tmp/w13/lob.png',dpi=45)
