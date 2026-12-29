import sys;sys.path.insert(0,'/tmp/w13');from cu import *;from pg import W,POL,poly,rec,PC,PCO,PER,PH,YI,YO,PI_,PO,CANY
from PIL import Image,ImageDraw
import subprocess,shutil
G=.1;MG=0;b_=OUTL.bounds;X0,Y0=b_[0]-1,b_[1]-1;GW,GH_=int((b_[2]-b_[0]+2)/G),int((b_[3]-b_[1]+2)/G)
def ras(p):
    im=Image.new('1',(GW,GH_));d=ImageDraw.Draw(im)
    for z in getattr(p,'geoms',[p]):
        if z.is_empty or z.geom_type!='Polygon':continue
        d.polygon([((x-X0)/G-.5,(y-Y0)/G-.5) for x,y in z.exterior.coords],fill=1)
        for i in z.interiors:d.polygon([((x-X0)/G-.5,(y-Y0)/G-.5) for x,y in i.coords],fill=0)
    return np.array(im)
edt_=lambda m:(edt(~m)*G) if m.any() else np.full(m.shape,99.)
cell=lambda x,y:(int((y-Y0)/G),int((x-X0)/G))
pt=lambda i,j:(X0+(j+.5)*G,Y0+(i+.5)*G)
edge=edt(ras(OUTL))*G
PADP={}
for x in PADS:PADP.setdefault((x[0],x[1]),[]).append(x)
# vias fixed before routing
PRE=[]
for a,ao in zip(PC,PCO):
    for s in(-1,1):
        PRE+=[('V_IN',*W(a,s*5.2,37.4)),('V_IN',*W(a,s*8.6,37.4)),('GND',*W(ao,s*3.75,32.75)),('GND',*W(ao,s*11.3,32.75))]
for r_ in('IC103','IC104','IC105'):
    q=next(x[4] for x in PADS if x[0]==r_ and x[1]=='9');c_=q.centroid;t_=math.radians(-PER);k_=list(q.minimum_rotated_rectangle.exterior.coords);u1=(np.array(k_[1])-k_[0]);u1/=np.hypot(*u1);u2=np.array([-u1[1],u1[0]])
    for a_ in(-.5,.5):
        for b_ in(-.5,.5):PRE.append(('GND',*(np.array([c_.x,c_.y])+a_*u1+b_*u2)))
RV=unary_union([Polygon([POL(a-PER/2+d,r) for d,r in((-7,26),(-7.5,32.3),(7.5,32.3),(7,26))]) for a in PCO])  # shunt return via field
ESC={}
for j,a in enumerate(PCO):
    for net,num in(('SHUNT HIGH ','4'),('SHUNT LOW ','3')):
        c=PADP[(('R119','R121','R123')[j],num)][0][4].centroid;q=POL(a-PER/2,25.2);u=POL(a-PER/2,1);u=(130-u[0],100-u[1]);rt_={'SHUNT HIGH A':21.28,'SHUNT LOW A':20.93,'SHUNT HIGH B':21.4,'SHUNT LOW B':21.03}.get(net+PH[j]);k=min(np.arange(2,6,.01),key=lambda k:abs(math.dist((c.x+u[0]*k,c.y+u[1]*k),(130,100))-rt_)) if rt_ else 3.95;ESC[net+PH[j]]=((c.x,c.y),(c.x+u[0]*k,c.y+u[1]*k))
ESC['SHUNT HIGH C']=(ESC['SHUNT HIGH C'][0],(152.4,87.3));ESC['SHUNT LOW C']=(ESC['SHUNT LOW C'][0],(154.9,86.16))
RL=Point(130,100).buffer(31.2,90).difference(Point(130,100).buffer(22.3,90)).intersection(unary_union([Polygon([(130,100)]+[POL(a+d,60) for d in np.linspace(-31,23,20)]) for a in PC]))
LX=[x[4] for x in PADS if x[5] and x[2]==''] # npth
def term(ref,num):
    o=[]
    for x in PADP[(ref,num)]:
        c=x[4].centroid;i,j=cell(c.x,c.y)
        o.append([(LY.index(l),i,j) for l in x[3]])
    return o
import bus;bus.sense(ESC);from bus import BUS,segs
EX=[(n,[LY[5]],LineString(e).buffer(.085)) for n,e in ESC.items()]+[(n,l or LY,p) for n,l,p in bus.copper()]
def bcell(n):
    o=[]
    for v in BUS[n]['vias']:o+=[(l,*cell(*v)) for l in range(6)]
    return o
SPEC=[]   # net,w,clr,viacost,terms(list of node lists),layer cost dict,composite
def sp(net,w,terms,cost,vc=2.,comp=False,clr=.2,d=None):SPEC.append(dict(dclr=d or clr,net=net,w=w,clr=clr,vc=vc,terms=terms,cost=cost,comp=comp))
F_,I1,I2,I3,I4,B_=LY
HSQ=[('Q3','Q1'),('Q5','Q7'),('Q9','Q11')];LSQ=[('Q4','Q2'),('Q6','Q8'),('Q10','Q12')]
IC=['IC103','IC104','IC105'];SN=['R119','R121','R123']
P=lambda r,n,k=0:term(r,str(n))[k]
dterm=lambda q:[n for k in range(6) for n in term(q,'D')[k]]
def build():
    for j,p in enumerate(PH):
        n=lambda s:s[j]
        gsr,gsc=(('R185','R186','R187')[j],('C141','C142','C143')[j]);glr,glc=(('R183','R118','R184')[j],('C144','C145','C146')[j])
        pn=lambda r,net:next(x[1] for x in PADS if x[0]==r and x[2]==net)
        sp('GH_'+p,.4,[bcell('GH_'+p)]+[P(('R132','R133','R134')[j],2),P(('R139','R140','R141')[j],2)]+[P(q,'G') for q in HSQ[j]]+[P(gsr,pn(gsr,'GH_'+p)),P(gsc,pn(gsc,'GH_'+p))],{B_:1.3,F_:1.3},vc=6)
        sp('GL_'+p,.4,[bcell('GL_'+p)]+[P(('R129','R130','R131')[j],1),P(('R136','R137','R138')[j],2)]+[P(q,'G') for q in LSQ[j]]+[P(glr,pn(glr,'GL_'+p)),P(glc,pn(glc,'GL_'+p))],{B_:1.3,F_:1.3},vc=6)
        sp('SHUNT HIGH '+p,.2,[bcell('SHUNT HIGH '+p),P('JM',{'A':5,'B':7,'C':9}[p])],{B_:1},vc=6)
        sp('SHUNT LOW '+p,.2,[bcell('SHUNT LOW '+p),P('JM',{'A':6,'B':8,'C':10}[p])],{B_:1},vc=6)
        sp('SH_'+p,.3,[[x for x in dterm(LSQ[j][-1])],P(gsr,pn(gsr,'SH_'+p)),P(gsc,pn(gsc,'SH_'+p))],{F_:1},vc=3);SPEC[-1]['tag']='s'
        sp('LS_'+p,.25,[P(LSQ[j][-1],'S',0),P(glr,pn(glr,'LS_'+p)),P(glc,pn(glc,'LS_'+p))],{F_:1},vc=3);SPEC[-1]['tag']='l'
        ic=IC[j]
        sp('HO_'+p,.25,[P(ic,3),P(('R132','R133','R134')[j],1),P(('D120','D121','D122')[j],1)],{B_:1,I4:2})
        sp('LO_'+p,.25,[P(ic,8),P(('R129','R130','R131')[j],2),P(('D123','D124','D125')[j],1)],{B_:1,I4:2})
        sp('HOFF_'+p,.4,[P(('D120','D121','D122')[j],2),P(('R139','R140','R141')[j],1)],{B_:1,I4:2})
        sp('LOFF_'+p,.4,[P(('D123','D124','D125')[j],2),P(('R136','R137','R138')[j],1)],{B_:1,I4:2})
        sp('HB_'+p,.4,[P(ic,2),P(('C135','C136','C137')[j],2)],{B_:1})
        sp('HI_'+p,.2,[P(ic,5),P(('R188','R190','R192')[j],2),P('JM',{'A':14,'B':16,'C':18}[p])],{B_:1,I4:1})
        sp('LI_'+p,.2,[P(ic,6),P(('R189','R191','R193')[j],1),P('JM',{'A':13,'B':15,'C':17}[p])],{B_:1,I4:1})
        sp('SENS_'+p,.2,[P(('R126','R127','R128')[j],2),P(('R180','R181','R182')[j],1),P('JM',{'A':1,'B':2,'C':3}[p])],{B_:1.2,I4:1})
    for j,p in enumerate(PH):
        sh='SH_'+p;gp=P(('R139','R140','R141')[j],2)[0];rr=('R126','R127','R128')[j]
        near=[(l,a,b) for l in(3,4) for a in range(gp[1]-21,gp[1]+22) for b in range(gp[2]-21,gp[2]+22) if (a-gp[1])**2+(b-gp[2])**2<441]
        sp(sh,.3,[P(IC[j],4),P(('C135','C136','C137')[j],1),P(rr,next(x[1] for x in PADS if x[0]==rr and x[2]==sh))],{B_:1,I3:2.5,I4:1.2},vc=2)
    sp('+12V',.4,[bcell('+12V')]+[P('JP',5),P('IC103',1),P('C127',2) if PADP[('C127','2')][0][2]=='+12V' else P('C127',1)]+[P(i,1) for i in IC[1:]]+[P(c,next(x[1] for x in PADS if x[0]==c and x[2]=='+12V')) for c in('C128','C129')],{B_:1.3,I4:1,I3:1});xx=X0+(np.arange(GW)+.5)*G;SPEC[-1]['zone']={I4:np.tile(xx<142,(GH_,1)),I3:np.tile(xx>141,(GH_,1))}
    sp('TEMP',.2,[P('TH101',next(x[1] for x in PADS if x[0]=='TH101' and x[2]=='TEMP')),P('JM',4)],{B_:1.2,I4:1})
    sp('GND',.3,[P('TH101',next(x[1] for x in PADS if x[0]=='TH101' and x[2]=='GND')),[(l,*cell(*v[1:])) for v in PRE if v[0]=='GND' for l in(0,2,4,5) if math.dist(v[1:],W(PC[0],0,32))<14]],{B_:1,F_:2,I4:1.5},vc=2);SPEC[-1]['tag']='t'
    sf=[x[1] for x in PADS if x[0]=='F101' and x[2]=='SUPPLY FUSED'][0]
    sp('SUPPLY FUSED',.7,[P('F101',sf),P('JP',1),P('JP',2)],{B_:1})
def dump(d,specs,extra=[]):   # extra: (net,layers,poly) copper already there
    shutil.rmtree(d,ignore_errors=True);__import__('os').makedirs(d)
    f=open(d+'/prob.txt','w');f.write(f'{GW} {GH_} {G} {len(specs)}\n')
    rout=ras(Point(130,100).buffer(70).difference(Point(130,100).buffer(25.5)).intersection(Polygon([(130,100)]+[POL(a,90) for a in np.linspace(100,-50,40)])));rv=ras(RV);rl=ras(RL);cache={}
    def ds(net,l):
        k=(net,l)
        if k not in cache:
            m=np.zeros((GH_,GW),bool)
            u=[x[4] for x in PADS if l in x[3] and x[2]!=net and not(x[5] and x[2]=='')]+[Point(v[1:]).buffer(.25) for v in PRE if v[0]!=net]+[e[2] for e in extra if l in e[1] and e[0]!=net];u=[q.buffer(MG if q.area>1 or q.area<.2 else 0) for q in u]
            for q in u:m|=ras(q) if q.area>3 else m
            im=Image.new('1',(GW,GH_));dr=ImageDraw.Draw(im)
            for q in u:
                for z in getattr(q,'geoms',[q]):
                    if z.geom_type=='Polygon':
                        dr.polygon([((x-X0)/G-.5,(y-Y0)/G-.5) for x,y in z.exterior.coords],fill=1);c=z.representative_point();i,j=cell(c.x,c.y);dr.point((j,i),1)
            cache[k]=edt_(np.array(im))
        return cache[k]
    np_=edt_(np.any([ras(p) for p in LX],axis=0));allp=edt_(np.any([ras(x[4]) for x in PADS if x[2]],axis=0));pv=np.zeros((GH_,GW),bool);thp=edt_(np.any([ras(x[4]) for x in PADS if x[5] and x[2]],axis=0))
    for v in PRE:pv[cell(*v[1:])]=True
    pv=edt_(pv)
    for i,s in enumerate(specs):
        w=s['w'];f.write(f"{(s['net']+s.get('tag','')).replace(' ','~')} {w} {s['dclr']} {s['vc']} {len(s['terms'])}\n")
        for t in s['terms']:f.write(f'{len(t)} '+' '.join('%d %d %d'%tuple(n) for n in t)+'\n')
        C=np.zeros((6,GH_,GW),np.uint8);D_={l:ds(s['net'],l) for l in LY}
        need=s['clr']+w/2+(.075 if s['net'][:2] in('HO','LO','HB') else .12)
        for l,c in s['cost'].items():
            ok=(D_[l]>=need)&(edge>=w/2+.7)&(np_>=1.7+w/2)
            if s['comp'] and l in(I2,I3):ok&=(D_[I3]>=need+.05)&(thp>=need+.6)
            cc=np.full((GH_,GW),c*10)
            if l in(I2,I4):cc=np.where(rl,c*35,cc);cc=np.where(rv,c*60,cc)
            if s['net'][:5]=='SHUNT':ok=ok&~rout
            if 'zone' in s and l in s['zone']:cc=np.where(s['zone'][l],np.minimum(cc,c*30) if s['net']=='+12V' else 2,c*40)
            if 'near' in s and l==I3:cc=np.where(s['near'],4,np.minimum(cc*2.5,250))
            C[LY.index(l)]=np.where(ok,np.clip(cc,1,250),0)
        vo=np.min([D_[l] for l in LY],axis=0)>=.25+.2+.1
        vo&=(allp>=.25+.12)&(edge>=.25+.7)&(np_>=1.95)&(pv>=.8)
        open(f'{d}/{i}.bin','wb').write(C.tobytes()+vo.astype(np.uint8).tobytes())
    f.close()
def run(d,specs,it):
    r=subprocess.run(['./ro',d,str(it)],capture_output=True,text=True);print(r.stderr[-1500:])
    L=open(d+'/out.txt').read().split('\n');k=1;out={};A=GW*GH_
    for s in specs:
        nm,n=L[k].split();k+=1;S=[];V=[]
        for _ in range(int(n)):
            q=list(map(int,L[k].split()))[1:];k+=1;q=[(z//A,(z%A)//GW,(z%A)%GW) for z in q];i=0
            while i<len(q)-1:
                a,b=q[i],q[i+1]
                if a[0]!=b[0]:V.append(pt(a[1],a[2]));i+=1;continue
                e=i+1;st=(b[1]-a[1],b[2]-a[2])
                while e+1<len(q) and q[e+1][0]==a[0] and (q[e+1][1]-q[e][1],q[e+1][2]-q[e][2])==st:e+=1
                S.append((LY[a[0]],pt(*a[1:]),pt(*q[e][1:]),s['w']));i=e
        out[s['net']]=(S,list(dict.fromkeys(V)))
    return out
if __name__=='__main__':
    build()
    if 'pair' in __import__('sys').argv:
        R0=pickle.load(open('/tmp/w13/r1.pkl','rb'))[1]
        for z in SPEC:
            if z['net'][:10]=='SHUNT LOW ':z['near']=ras(unary_union([LineString([x[1],x[2]]).buffer(.35) for x in R0['SHUNT HIGH '+z['net'][-1]][0]]))
    dump('/tmp/w13/p1',SPEC,EX)
    for z in SPEC:
        if 'tag' in z:z['net']+='#'+z['tag']
    R1=run('/tmp/w13/p1',SPEC,60)
    for n,(S,V) in R1.items():print(n,'len %.0f'%sum(math.dist(a[1],a[2]) for a in S),'vias',len(V),{l:round(sum(math.dist(a[1],a[2]) for a in S if a[0]==l)) for l in LY if any(a[0]==l for a in S)})
    pickle.dump((SPEC,R1,PRE,ESC),open('/tmp/w13/r1.pkl','wb'))
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    f,ax=plt.subplots(2,2,figsize=(30,26))
    for a,l in zip(ax.flat,('F.Cu','In2.Cu','In4.Cu','B.Cu')):
        a.plot(*OUTL.exterior.xy,'k')
        for x in PADS:
            if l in x[3]:a.fill(*x[4].exterior.xy,fc='#ddd',ec='#999',lw=.4)
        for k,(n,(S,V)) in enumerate(R1.items()):
            c=plt.cm.tab20(k%20)
            for s in S:
                if s[0]==l:a.plot(*zip(s[1],s[2]),color=c,lw=s[3]*7)
            for v in V:a.plot(*v,'o',color=c,ms=4)
        for v in PRE:a.plot(*v[1:],'x',color='r' if v[0]=='V_IN' else 'k',ms=4)
        a.set_aspect('equal');a.invert_yaxis();a.set_title(l)
    f.tight_layout();f.savefig('/tmp/w13/r1.png',dpi=48)
