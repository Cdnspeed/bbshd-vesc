import json,math,sys,random,numpy as np,shapely,time
sys.path.insert(0,'/root/w')
from cfg8 import OUT;from frame import *
from shapely.geometry import Polygon,Point,box;from shapely.ops import unary_union
D=json.load(open('cy16.json'));seed=int(sys.argv[1]);random.seed(seed);GAP=.6;RG=.5
SH={}
for r in('IC101','D113','R135','R147'):
    q=k2f(D[r]['x'],D[r]['y']);D[r]['x'],D[r]['y']=f2k(q[0],q[1]-.75);SH[r]=[D[r]['x'],D[r]['y'],D[r]['rot'],'',.75]
S4='C119 C120 C121 C122 C123 C124 C36 R146 R147 R148 R160 R164 R165 R168 R171 R172 R202 R203 R204 R207 R208 R209 R210 R37 R8'.split();S6='R117 R142 R145 D2 D3'.split()
MV=S4+S6
# size -> (pad x offset, pad w, pad h, courtyard hx, hy)
SZ={'0603':(.75,.6,.9,1.195,.595),'0805':(.95,.7,1.3,1.445,.795)}
CRIT={'C120':3,'R207':2,'R208':2,'R209':2,'R210':2,'C36':1.5,'C124':1.5,'R172':1.5,'C122':1.5,'R148':1.5,'R37':1.5,'R164':.6,'C123':1}
def poly(cx,cy,a,b):
    t=math.radians(a);c,s=math.cos(t),math.sin(t);return Polygon([(cx+x*c+y*s,cy-x*s+y*c) for x,y in((b[0],b[1]),(b[2],b[1]),(b[2],b[3]),(b[0],b[3]))])
pins=[];FC=[];FP=[]
for r,f in D.items():
    if r in MV:continue
    x,y=k2f(f['x'],f['y']);a=f['rot']-19.5;t=math.radians(a);c,s=math.cos(t),math.sin(t)
    if r[0]=='M' and r[1:].isdigit():FC.append(Point(x,y).buffer(2.55));continue
    if f['bot'] and f['cy']:FC.append(poly(x,y,a,f['cy']))
    for p in f['pads']:
        pins.append((p[5],x+p[1]*c+p[2]*s,y-p[1]*s+p[2]*c))
        if p[6]>0 or f['bot']:FP.append(poly(x,y,a,(p[1]-p[3]/2,p[2]-p[4]/2,p[1]+p[3]/2,p[2]+p[4]/2)).buffer(.2 if p[6]>0 and r not in('JM','JP') else .75 if r=='U1' else 0))
FPB5=unary_union(FP).buffer(RG-.01,join_style=2);FCU=unary_union(FC);FPB=unary_union(FP).buffer(GAP-.01,join_style=2);IN=OUT.buffer(-.65);shapely.prepare(FCU);shapely.prepare(FPB);shapely.prepare(IN)
IG={'GND','+3.3V VCC','+5V'}
C={}
for r in MV:
    f=D[r];x0,y0=k2f(f['x'],f['y']);L=[];net={p[0]:p[5] for p in f['pads']};w=CRIT.get(r,1);rad=2. if w>=2 else 4.
    step=.25;n=int(rad/step);gx,gy=round(x0*4)/4,round(y0*4)/4
    a0=round((f['rot']-19.5)%360)
    rel={k:(math.cos(math.radians(a0)),-math.sin(math.radians(a0))) for k in '12'}
    for sz in(('0603',) if r in('R207','R208','R209','R210') else ('0805','0603') if r not in('D2','D3') else ('0805',)):
        o,pw,ph,hx,hy=SZ[sz]
        X,Y=np.meshgrid(gx+np.arange(-n,n+1)*step,gy+np.arange(-n,n+1)*step);X=X.ravel();Y=Y.ravel()
        for a in(0,90,180,270):
            v=a%180==90;cx,cy=(hy,hx) if v else(hx,hy)
            cb=shapely.box(X-cx,Y-cy,X+cx,Y+cy);ok=shapely.contains(IN,cb)&~shapely.intersects(FCU,cb)
            ux,uy=math.cos(math.radians(a)),-math.sin(math.radians(a));qw,qh=(ph,pw) if v else(pw,ph);P=[]
            for sg in(-1,1):
                px,py=X+sg*o*ux,Y+sg*o*uy;ok&=~shapely.intersects(FPB5 if r in('R207','R208','R209','R210') else FPB,shapely.box(px-qw/2,py-qh/2,px+qw/2,py+qh/2));P.append((px,py))
            for i in np.nonzero(ok)[0]:
                d=math.hypot(X[i]-x0,Y[i]-y0);cc=0
                for k,(px,py) in zip('12',P):
                    if net[k] in IG:continue
                    q=[math.hypot(px[i]-z[1],py[i]-z[2]) for z in pins if z[0]==net[k]]
                    if q:cc+=.25*min(q)
                turn=0 if a==a0 else 1.2 if a==(a0+180)%360 else .8
                L.append((w*d+turn+cc+(3. if sz=='0603' else 0),X[i],Y[i],a,sz,cx,cy,[(p[0][i],p[1][i]) for p in P],qw,qh))
    L.sort(key=lambda z:z[0]);C[r]=L
    if 0:print(r,len(L),L[0][:5] if L else None)
def conf(a,b):
    if abs(a[1]-b[1])<a[5]+b[5]-.001 and abs(a[2]-b[2])<a[6]+b[6]-.001:return 1
    if abs(a[1]-b[1])>4 or abs(a[2]-b[2])>4:return 0
    for p in a[7]:
        for q in b[7]:
            dx=max(abs(p[0]-q[0])-(a[8]+b[8])/2,0);dy=max(abs(p[1]-q[1])-(a[9]+b[9])/2,0)
            if dx*dx+dy*dy<(GAP-.01)**2:return 1
    return 0
R=[r for r in MV if C[r]];cur={r:C[r][0] for r in R};t0=time.time();T=6.;best=None
def E(r,z):return z[0]+PEN*sum(conf(z,cur[o]) for o in R if o!=r)
while time.time()-t0<20:
    k=(time.time()-t0)/20;T=3*(.02/3)**k;PEN=3+30*k
    for _ in range(300):
        r=random.choice(R);L=C[r];z=L[min(int(random.expovariate(1/(len(L)*(.02+.12*(1-k))+3))),len(L)-1)];d=E(r,z)-E(r,cur[r])
        if d<0 or random.random()<math.exp(-d/T):cur[r]=z
PEN=60
def tot():return sum(z[0] for z in cur.values())+PEN*sum(conf(cur[a],cur[b]) for i,a in enumerate(R) for b in R[i+1:])
bt=tot();bc=dict(cur)
while time.time()-t0<55:
    cur=dict(bc);c=random.choice(R);near=sorted(R,key=lambda o:math.hypot(cur[o][1]-cur[c][1],cur[o][2]-cur[c][2])+random.random()*2)[:random.randint(2,6)];random.shuffle(near)
    keep=[o for o in R if o not in near]
    for r in near:
        b=None
        for z in C[r]:
            if b and z[0]>=b[0]:break
            nn=PEN*sum(conf(z,cur[o]) for o in keep)
            if b is None or z[0]+nn<b[0]:b=(z[0]+nn,z)
        cur[r]=b[1];keep.append(r)
    t=tot()
    if t<bt-1e-6:bt=t;bc=dict(cur)
cur=bc
for _ in range(0):
    for r in R:cur[r]=min(C[r],key=lambda z:z[0]+(PEN*sum(conf(z,cur[o]) for o in R if o!=r)))
cf=[(a,b) for i,a in enumerate(R) for b in R[i+1:] if conf(cur[a],cur[b])]
print(seed,'cost',round(sum(z[0] for z in cur.values()),1),'conf',cf,'0603:',[r for r in R if cur[r][4]=='0603'],'none',[r for r in MV if not C[r]])
json.dump({r:[*f2k(z[1],z[2]),(z[3]+19.5)%360,z[4],round(math.hypot(z[1]-k2f(D[r]['x'],D[r]['y'])[0],z[2]-k2f(D[r]['x'],D[r]['y'])[1]),2)] for r,z in cur.items()}|{r:v for r,v in SH.items() if r!='R147'},open(f'pos17_{seed}.json','w'))
