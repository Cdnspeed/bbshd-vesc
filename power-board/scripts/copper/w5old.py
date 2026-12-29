import sys,os,shutil;sys.path.insert(0,'/tmp/w10');os.environ['CSH']='2';os.environ.setdefault('POUT','/tmp/w10/p2')
import con4 as K;from con4 import *
pts=list(pts);pts[3]=(39.1,-7.2)
BTP=[(43.2,-13.3,54.3),(45.1,-2.1,41.4)]
CAND=int(os.environ.get('CAND','0'))
R2='/mnt/project-files/Shrimp-18FET-R2/VESC Shrimp_AMPLIFIER_18FET/';D='/mnt/project-files/Shrimp-12FET-R12/VESC Shrimp_AMPLIFIER_12FET/';LB='Idividual Parts Footprints, Symbols, 3D CAD/';LIBN='Idividual Parts Footprints, Symbols, 3D CAD'
os.makedirs(D+LB,exist_ok=True)
bd=load(R2+'VESC Shrimp_AMPLIFIER.kicad_pcb');F={ref(f):f for f in g(bd,'footprint')};SY={}
OF=lambda a,r:(130+pol(a,r)[0],100+pol(a,r)[1])
UID=lambda:Q(uuid.uuid4())
def setp(f,d):
    for p in g(f,'property'):
        if p[1] in d:p[2]=Q(d[p[1]])
def dup(src,name):
    SY[name]=(src,str(uuid.uuid4()));F[name]=clone(F[src],name,SY[name][1])
# --- MOSFETs
ORD=[('Q1','Q2'),('Q3','Q4'),('Q13','Q14'),('Q7','Q8'),('Q5','Q6'),('Q15','Q16'),('Q11','Q12'),('Q9','Q10'),('Q17','Q18')]
for k,pr in enumerate(ORD):
    tp=('Q7','Q8',8) if (k%3)%2==0 else ('Q5','Q6',-8)
    for i in(0,1):
        t=copy.deepcopy(F0[tp[i]]);rot(t,-tp[2]);a=at(t);place(t,a[0],a[1]+DM,a[2]);rot(t,float(ANG[k]));a=at(t);place(F[pr[i]],*a)
        e=af.translate(court(F[pr[i]]),-130,-100);assert e.symmetric_difference(FS[k][i]).area<.3,(pr[i],e.symmetric_difference(FS[k][i]).area)
PH='ABC';h=math.degrees(math.asin(6.53/sol))
# --- big parts
for j,a in enumerate(PC):
    place(F[('H8','H9','H10')[j]],*OF(a,r0),a+180)
    place(F[('R119','R121','R123')[j]],*OF(a+per/2,25.2),a+per/2)
for n,(x_,y_,t_) in zip(('H11','H12'),BTP):place(F[n],130+x_,100+y_,-t_)
CO=[('C208','C209'),('C29','C207'),('C26','C210')]
for j,a in enumerate(PC):
    for s,n in zip((h,-h),CO[j]):place(F[n],*OF(a+s,sol),a+s)
# --- solder pads instead of screw terminals
def spad(n,name,w_,h_,desc,hole=0):
    f=F[n];net=g(g(f,'pad')[0],'net')[0][-1];f[1]=Q(LIBN+':'+name)
    f[:]=[e for e in f if not(isinstance(e,list) and e[0] in('fp_line','fp_arc','fp_circle','fp_poly','fp_rect','fp_text','model','pad','descr','tags','zone'))]
    ln=lambda x1,y1,x2,y2,l,wd:['fp_line',['start',r3(x1),r3(y1)],['end',r3(x2),r3(y2)],['stroke',['width',wd],['type','default']],['layer',Q(l)],['uuid',UID()]]
    X=[]
    for l,wd,m in(('B.CrtYd','0.05',.1),('B.Fab','0.1',0))+((('F.CrtYd','0.05',.1),) if hole else ()):
        a_,b_=w_/2+m,h_/2+m;c=[(-a_,-b_),(a_,-b_),(a_,b_),(-a_,b_),(-a_,-b_)];X+=[ln(*p,*q,l,wd) for p,q in zip(c,c[1:])]
    X.append(['pad',Q('1'),'thru_hole' if hole else 'smd','roundrect',['at','0','0',r3(at(f)[2])],['size',r3(w_),r3(h_)],*([['drill',r3(hole)]] if hole else []),['layers',*map(Q,('*.Cu','*.Mask') if hole else ('B.Cu','B.Mask'))],['roundrect_rratio','0.08'],['net',Q(net)],['pintype',Q('passive')],['uuid',UID()]])
    k=[i for i,e in enumerate(f) if isinstance(e,list) and e[0]=='duplicate_pad_numbers_are_jumpers'][0];f[k+1:k+1]=X
    for e in f:
        if isinstance(e,list) and e[0]=='attr':e[1:]=['through_hole' if hole else 'smd']
    setp(f,{'Value':desc,'Description':desc,'Mfg Part #':'','Manufacturer':'','Link':'','Datasheet':'','*Package/Footprint':'Bare pad'})
SPF={}
for n,a in zip(('H8','H9','H10'),PC):
    place(F[n],*OF(a,23.95),a+180);SPF[n]=('SolderPad_12.4x6.1mm','SOLDER PAD PHASE WIRE');spad(n,SPF[n][0],12.4,6.1,SPF[n][1])
for n in('H11','H12'):SPF[n]=('SolderPad_8.0x6.0mm','SOLDER PAD BATTERY WIRE');spad(n,SPF[n][0],8.0,6.0,SPF[n][1])
# --- ceramics
dup('C206','C211')
CN=['C20','C21','C22','C24','C27','C28','C30','C31','C37','C38','C39','C40','C65','C66','C67','C68','C69','C70','C117','C118']+['C%d'%i for i in range(201,207)]+['C211']
for n,q in zip(CN,sorted(ce,key=lambda q:-math.degrees(math.atan2(-q.centroid.x,-q.centroid.y)))):
    x,y=q.centroid.x,q.centroid.y;b=list(q.exterior.coords);L1=max(zip(b,b[1:]),key=lambda s:math.dist(*s));th=-math.degrees(math.atan2(L1[1][1]-L1[0][1],L1[1][0]-L1[0][0]))
    place(F[n],130+x,100+y,th)
    P=pads(F[n]);nt={p[1]:g(p,'net')[0][-1] for p in g(F[n],'pad')};vi=[k for k in nt if nt[k]=='V_IN'][0];gd=[k for k in nt if nt[k]=='GND'][0]
    if math.dist(P[vi],(130,100))<math.dist(P[gd],(130,100))-.5:place(F[n],130+x,100+y,th+180)
# --- connectors
def sock(src,name,cols,pn,desc,nets):
    dup(src,name);f=F[name];f[1]=Q(LIBN+':'+pn);sh=(5-cols)  # drop columns, recentre
    keep=2*cols;half=cols*1.0
    f[:]=[e for e in f if not(isinstance(e,list) and(e[0] in('fp_line','fp_arc','fp_circle','fp_poly','model') or(e[0]=='pad' and int(e[1])>keep)))]
    for p in g(f,'pad'):
        i=int(p[1]);a_=g(p,'at')[0];a_[1]=r3(-(cols-1)+2*((i-1)//2));a_[2]=r3(1.64 if i%2 else -1.64);g(p,'net')[0][-1]=Q(nets[i-1])
        for z in g(p,'pinfunction'):p.remove(z)
    u=g(f,'units')
    for z in u:
        for y in g(z,'unit'):g(y,'pins')[0][1:]=[Q(str(i)) for i in range(1,keep+1)]
    W_=half+.35
    ln=lambda x1,y1,x2,y2,l,w:['fp_line',['start',r3(x1),r3(y1)],['end',r3(x2),r3(y2)],['stroke',['width',w],['type','default']],['layer',Q(l)],['uuid',UID()]]
    k=[i for i,e in enumerate(f) if isinstance(e,list) and e[0]=='pad'][0];X=[]
    for l,w,wx,wy in(('B.CrtYd','0.05',half+.35,2.85),('B.Fab','0.1',half+.12,1.975)):
        c=[(-wx,-wy),(wx,-wy),(wx,wy),(-wx,wy),(-wx,-wy)];X+=[ln(*p,*q,l,w) for p,q in zip(c,c[1:])]
    for s in(-1,1):X.append(ln(s*(half+.12),-1.975,s*(half+.12),1.975,'B.SilkS','0.15'))
    X.append(['fp_circle',['center',r3(-half+.1-.35),'2.6'],['end',r3(-half+.3-.35),'2.6'],['stroke',['width','0'],['type','solid']],['fill','yes'],['layer',Q('B.SilkS')],['uuid',UID()]])
    f[k:k]=X
    setp(f,{'Value':desc,'Mfg Part #':pn,'Link':'','Datasheet':'','Description':desc})
    return f
tpl=copy.deepcopy(F['J1'])
import pickle as _pickle
CONN={}
JMN=['SENS_A','GND','SENS_B','SENS_C','CURR_C','GND','CURR_B','CURR_REF','CURR_A','GND','TEMP','+3.3V VCC','GND','LI_A','LI_B','GND','LI_C','HI_C','HI_B','HI_A']
CONN['JP']=['SUPPLY FUSED','SUPPLY FUSED','GND','GND','+12V','GND'];sock('J1','JP',3,'SQW-103-01-L-D-VS','CONN RCPT 2MM 6POS DL VERT SMD',CONN['JP']);place(F['JP'],170.8,77.4,-56)
CONN['JM']=JMN
_p=g(F['J1'],'pad');_mx=max(int(p[1]) for p in _p)
F['_J']=copy.deepcopy(F['J1'])
while _mx<20:
    c=copy.deepcopy(_p[0]);refresh(c);_mx+=1;c[1]=Q(str(_mx));F['_J'].append(c)
_u=[x for x in F['_J'] if isinstance(x,list) and x[0]=='embedded_fonts']
for x in _u:F['_J'].remove(x);F['_J'].append(x)
sock('_J','JM',10,'SQW-110-01-L-D-VS','CONN RCPT 2MM 20POS DL VERT SMD',JMN);place(F['JM'],102.4,117.7,169.5);del F['_J'];SY['JM']=('J1',SY['JM'][1])
for q in('J1',):pass
del F['J1'],F['J2']
# --- mounting: H1-H4 M2 clearance holes, H5 soldered standoff
dup('H1','H3');dup('H1','H4');dup('H1','H5')
for n,p in zip(('H1','H2','H3','H4','H5'),pts):place(F[n],130+p[0],100+p[1],0)
# --- gate drivers and current amplifiers, one set per phase
LV=load('/mnt/project-files/BBSHD-Logic-V2/Logic board placement V2.kicad_pcb');LF={ref(f):f for f in g(LV,'footprint')}
def toB(f):
    if g(f,'layer')[0][1]=='B.Cu':return f
    f0=at(f)[2]
    def sw(e):
        for i,y in enumerate(e):
            if isinstance(y,list):sw(y)
            elif isinstance(y,Q) and y[:2] in('F.','B.') and y[2:] in('Cu','Mask','Paste','SilkS','CrtYd','Fab','Adhes'):e[i]=Q({'F.':'B.','B.':'F.'}[y[:2]]+y[2:])
    sw(f)
    for k in('fp_line','fp_arc','fp_circle','fp_poly'):
        for e in g(f,k):
            for z in [q for kk in('start','mid','end','center') for q in g(e,kk)]+[q for p in g(e,'pts') for q in g(p,'xy')]:z[2]=r3(-float(z[2]))
    for p in g(f,'pad')+g(f,'property'):
        if not g(p,'at'):continue
        z=g(p,'at')[0];z[2]=r3(-float(z[2]));o=float(z[3]) if len(z)>3 else 0;z[3:]=[r3(2*f0-o)]
    return f
DRV={}
PNET={}
Nn,Pp,Cc=_pickle.load(open('/tmp/w10/plc.pkl','rb'));Pl=dict(zip(Nn,Cc[CAND][2]));print('driver placement',CAND,Cc[CAND][:2])
SETS={'U':('IC103','IC104','IC105'),'CB':('C135','C136','C137'),'CV':('C127','C128','C129'),'RH':('R132','R133','R134'),'RL':('R129','R130','R131'),'DH':('D120','D121','D122'),'DL':('D123','D124','D125'),
 'RFH':('R139','R140','R141'),'RFL':('R136','R137','R138'),'PH':('R188','R190','R192'),'PL':('R189','R191','R193'),'IA':('IC106','IC107','IC108'),'CI':('C147','C148','C149'),'RS':('R126','R127','R128'),'RD':('R180','R181','R182')}
WANT={'U':['+12V','HB_','HO_','SH_','HI_','LI_','GND','LO_','GND'],'CB':['SH_','HB_'],'CV':['GND','+12V'],'RH':['HO_','GH_'],'RL':['GL_','LO_'],'DH':['HO_','HOFF_'],'DL':['LO_','LOFF_'],'RFH':['HOFF_','GH_'],'RFL':['LOFF_','GL_'],
 'PH':['GND','HI_'],'PL':['LI_','GND'],'IA':['CURR_','GND','SHUNT HIGH ','SHUNT LOW ','CURR_REF','+3.3V VCC'],'CI':['GND','+3.3V VCC'],'RS':['SH_','SENS_'],'RD':['SENS_','GND']}
NN=lambda x,p:x+p if x[-1] in '_ ' else x
TMPL={'U':'IC104','CB':'C136','CV':'C128','RH':'R132','RL':'R132','DH':'D124','DL':'D124','RFH':'R136','RFL':'R136','PH':'R190','PL':'R190','CI':'C48_1','RS':'R126','RD':'R190'}
def ia():
    f=toB(copy.deepcopy(LF['R133']));f[1]=Q(LIBN+':INA181_SOT-23-6');u0=at(f)
    k=[i for i,e in enumerate(f) if isinstance(e,list) and e[0]=='pad'];pt=copy.deepcopy(f[k[0]]);f[:]=[e for e in f if not(isinstance(e,list) and(e[0]=='pad' or e[0] in('model','descr','tags') or e[0].startswith('fp_')))]
    for z in g(pt,'pinfunction'):pt.remove(z)
    X=[]
    for i,(x_,y_) in enumerate([(-1.1375,.95),(-1.1375,0),(-1.1375,-.95),(1.1375,-.95),(1.1375,0),(1.1375,.95)]):
        q=copy.deepcopy(pt);refresh(q);q[1]=Q(str(i+1));g(q,'at')[0][1:]=[r3(x_),r3(y_),r3(u0[2])];g(q,'size')[0][1:]=['1.325','0.6'];X.append(q)
    ln=lambda x1,y1,x2,y2,l,w:['fp_line',['start',r3(x1),r3(y1)],['end',r3(x2),r3(y2)],['stroke',['width',w],['type','default']],['layer',Q(l)],['uuid',UID()]]
    for l,w,a_,b_ in(('B.CrtYd','0.05',1.9,1.55),('B.Fab','0.1',.8,1.45)):
        c=[(-a_,-b_),(a_,-b_),(a_,b_),(-a_,b_),(-a_,-b_)];X+=[ln(*p,*q,l,w) for p,q in zip(c,c[1:])]
    X.append(['fp_circle',['center','-1.6','1.75'],['end','-1.45','1.75'],['stroke',['width','0'],['type','solid']],['fill','yes'],['layer',Q('B.SilkS')],['uuid',UID()]])
    for u in g(f,'units'):
        for y in g(u,'unit'):g(y,'pins')[0][1:]=[Q(str(i)) for i in range(1,7)]
    f[k[0]-0 if 0 else len(f):]=[];i=len(f)-(1 if isinstance(f[-1],list) and f[-1][0]=='embedded_fonts' else 0);f[i:i]=X
    setp(f,{'Value':'IC CURR SENSE AMP 20V/V INA181A1IDBVR','Description':'Bidirectional current sense amplifier, gain 20, SOT-23-6','Mfg Part #':'INA181A1IDBVR','Manufacturer':'Texas Instruments','*Package/Footprint':'SOT-23-6','Link':'','Datasheet':'https://www.ti.com/lit/gpn/INA181'});return f
DP={}
for key,refs in SETS.items():
    for j,rn in enumerate(refs):
        src=ia() if key=='IA' else toB(copy.deepcopy(LF[TMPL[key]]));uid=str(uuid.uuid4());c=clone(src,rn,uid);SY[rn]=(key,uid);w=[NN(x,PH[j]) for x in WANT[key]]
        for p in g(c,'pad'):
            net_=w[int(p[1])-1]
            for z in g(p,'net'):p.remove(z)
            ii=[i for i,e in enumerate(p) if isinstance(e,list) and e[0] in('pinfunction','pintype','uuid')][0];p.insert(ii,['net',Q(net_)])
            for z in g(p,'pinfunction'):p.remove(z)
        for z in g(c,'sheetfile'):z[1]=Q('VESC Shrimp_AMPLIFIER.kicad_sch')
        x_,y_,t_=Pl[key];v=Point(x_,y_);v=af.rotate(v,-PC[j],origin=(0,0));place(c,130+v.x,100+v.y,t_+PC[j]);F[rn]=c;DP[rn]=(key,w)
    # orientation check against the placement study pads
    q=pads(F[refs[1]]);o=Pp[key]['p'][0];nm='1'
    e_=(lambda a:(130+a.x,100+a.y))(af.rotate(Point(Pl[key][0]+o[0]*math.cos(math.radians(Pl[key][2]))+o[1]*math.sin(math.radians(Pl[key][2])),Pl[key][1]-o[0]*math.sin(math.radians(Pl[key][2]))+o[1]*math.cos(math.radians(Pl[key][2]))),-PC[1],origin=(0,0)))
    if math.dist(q['1'],e_)>.35:
        for j,rn in enumerate(refs):a=at(F[rn]);place(F[rn],a[0],a[1],a[2]+180)
        q=pads(F[refs[1]])
    if math.dist(q['1'],e_)>.35:print('ORIENT?',key,math.dist(q['1'],e_))
# --- small parts: same pattern per phase
SM={'gh':[('R185','C141'),('R186','C142'),('R187','C143')],'gl':[('R183','C144'),('R118','C145'),('R184','C146')]}
sf=lambda n:g(F[n],'layer')[0][1]
cc=lambda n:af.translate(court(F[n]),-130,-100)
SMALL=[x for v in SM.values() for p in v for x in p]+['F101','TH101','D110']
def occ(sd):return [cc(n) for n in F if sf(n)==sd and n not in SMALL]
of=unary_union(occ('F.Cu')+[Point(p).buffer(2.4) for p in pts]);inb=MB.buffer(-1)
def pat(names,tgt,rr):
    global of
    best=None
    for o in np.arange(-27,29,.5):
        for r in np.arange(*rr,.25):
            x,y=pol(o,r);d=math.dist((x,y),tgt)
            if best and d>=best[0]:continue
            for t in range(0,180,15):
                c0=af.rotate(box(x-1,y-.55,x+1,y+.55),-(o+t),origin=(x,y))
                if all(q.intersection(of).area<.005 and inb.contains(q) for q in(af.rotate(c0,-a,origin=(0,0)) for a in PC)):best=(d,o,r,t);break
    d,o,r,t=best
    for n,a in zip(names,PC):place(F[n],*OF(a+o,r),a+o+t)
    of=unary_union([of]+[cc(n).buffer(.1) for n in names]);return n,round(d,1),o,r
gg=lambda i:Point(sum(p[i].x for p in G_[3:6])/3,sum(p[i].y for p in G_[3:6])/3)
tg=[af.rotate(G_[4][0],PC[1],origin=(0,0)),af.rotate(G_[5][1],PC[1],origin=(0,0))]
for key,i in(('gh',0),('gl',1)):
    for w in(0,1):print(key,pat([p[w] for p in SM[key]],(tg[i].x,tg[i].y),(17,47)))
ob=unary_union(occ('B.Cu')+[Point(p).buffer(2.7) for p in pts])
def near(n,tgt,w,hh,extra=.2):
    global ob
    b=None
    for x in np.arange(-50,51,.5):
        for y in np.arange(-50,33,.5):
            d=math.dist((x,y),tgt)
            if b and d>=b[0]:continue
            for t in range(0,180,15):
                c=af.rotate(box(x-w/2,y-hh/2,x+w/2,y+hh/2).buffer(extra),-t,origin=(x,y))
                if inb.contains(c) and c.intersection(ob).area<.005:b=(d,x,y,t);break
    place(F[n],130+b[1],100+b[2],b[3]);ob=ob.union(cc(n));print(n,[float(round(v,1)) for v in b])
place(F['D110'],165.8,90.2,-130.4);place(F['F101'],167.2,79.9,-52);ob=unary_union([ob,cc('D110'),cc('F101')])
if math.dist(pads(F['F101'])['2'],(169.7,75.7))>math.dist(pads(F['F101'])['1'],(169.7,75.7)):place(F['F101'],167.2,79.9,128)
near('TH101',(-18.5,-23.25),2.9,1.4)
ls={'Net-(C144-Pad2)':'LS_A','Net-(C145-Pad2)':'LS_B','Net-(C146-Pad2)':'LS_C'}
for q in F.values():renet(q,ls)
# --- checks on placement
bad=[];N=sorted(F)
for i,a in enumerate(N):
    ca=cc(a)
    if ca.area>.1 and ca.difference(MB).area>.02:bad.append((a,'EDGE'))
    for b in N[i+1:]:
        if sf(a)==sf(b) and ca.area>.1 and ca.intersection(cc(b)).area>.02:bad.append((a,b,round(ca.intersection(cc(b)).area,2)))
print('PLACEMENT PROBLEMS',bad,'parts',len(F))
OUTL=af.translate(MB,130,100);LOG=af.translate(L,130,100)
import pickle as _pk
LOG6=LOG;print('logic outline change mm2',round(LOG.symmetric_difference(LOG6).area,2),'pads to R6 logic outline',[(n,round(court(F[n]).distance(LOG6),2)) for n in('H8','H9','H10','H11','H12')]);LOG=LOG6
if __name__=='__main__':
    drop={'gr_line','gr_arc','gr_poly','gr_text','footprint'}
    new=[x for x in bd if not(isinstance(x,list) and x and x[0] in drop)]
    emb=[x for x in new if isinstance(x,list) and x[0]=='embedded_fonts'];new=[x for x in new if x not in emb]+list(F.values())
    ex=[(round(x,4),round(y,4)) for x,y in OUTL.simplify(.01).exterior.coords]
    new+=[['gr_line',['start',r3(p[0]),r3(p[1])],['end',r3(q[0]),r3(q[1])],['stroke',['width','0.05'],['type','default']],['layer',Q('Edge.Cuts')],['uuid',UID()]] for p,q in zip(ex,ex[1:])]
    new.append(['gr_poly',['pts']+[['xy',r3(x),r3(y)] for x,y in LOG.simplify(.02).exterior.coords],['stroke',['width','0.1'],['type','dash']],['fill','no'],['layer',Q('Cmts.User')],['uuid',UID()]])
    new+=emb;open(D+'VESC Shrimp_AMPLIFIER.kicad_pcb','w',encoding='utf8').write(ser(new)+'\n')
    # schematic
    st=load(R2+'VESC Shrimp_AMPLIFIER.kicad_sch');ss={ref(s):s for s in g(st,'symbol')}
    inb_=lambda e:580<float(e[1])<710 and 440<float(e[2])<500
    def rm(e):
        if e[0]=='wire':return all(inb_(q) for q in g(g(e,'pts')[0],'xy'))
        return e[0] in('global_label','symbol','junction') and inb_(g(e,'at')[0])
    J0=copy.deepcopy(ss['J1']);jl=[z for z in g(st,'lib_symbols')[0][1:] if z[1]=='6100XX21821_61002021821_1'][0]
    lbs=g(st,'lib_symbols')[0]
    def lib(cols,pn):
        z=copy.deepcopy(jl);z[1]=Q('61002021821:'+pn);setp(z,{'Mfg Part #':pn,'Value':pn,'Footprint':LIBN+':'+pn,'Link':''})
        xm=-3.81+2.54*(cols-1)+1.27
        for i,u in enumerate(g(z,'symbol')):
            u[1]=Q(pn+('_0_0' if i==0 else '_1_0'))
            for e in [y for y in u if isinstance(y,list)]:
                if e[0]=='rectangle':g(e,'end')[0][1]=r3(xm)
                elif e[0]=='pin':
                    if float(g(e,'at')[0][1])>xm:u.remove(e)
                else:
                    x=float((g(e,'mid') or g(g(e,'pts')[0],'xy'))[0][1])
                    if x>xm:u.remove(e)
            if len(u)==2:z.remove(u)
        lbs.append(z)
    EFF=lambda h=0:['effects',['font',['size','1.27','1.27']]]+([['hide','yes']] if h else [])
    def boxsym(name,pins,w_,h_):   # pins: num,name,x,y,ang
        z=['symbol',Q(name),['pin_names',['offset','0.5']],['exclude_from_sim','no'],['in_bom','yes'],['on_board','yes']]
        for k,v in(('Reference','U'),('Value',name.split(':')[-1]),('Footprint',''),('Datasheet',''),('Description','')):z.append(['property',Q(k),Q(v),['at','0',r3(h_+2 if k=='Reference' else -h_-2),'0'],EFF(k not in('Reference','Value'))])
        nm=name.split(':')[-1]
        z.append(['symbol',Q(nm+'_0_1'),['rectangle',['start',r3(-w_),r3(h_)],['end',r3(w_),r3(-h_)],['stroke',['width','0.254'],['type','default']],['fill',['type','background']]]])
        z.append(['symbol',Q(nm+'_1_1')]+[['pin','passive','line',['at',r3(x),r3(y),str(a)],['length','2.54'],['name',Q(n),EFF()],['number',Q(str(k)),EFF()]] for k,n,x,y,a in pins]);z.append(['embedded_fonts','no']);lbs.append(z)
    two_=lambda n:[(i+1,str(i+1),-7.62 if i%2==0 else 7.62,2.54*((n//2-1)/2-(i//2)),0 if i%2==0 else 180) for i in range(n)]
    def twr(n):
        o=[]
        for i in range(n):o.append((i+1,str(i+1),-7.62 if i%2==0 else 7.62,2.54*(n//4-i//2),0 if i%2==0 else 180))
        return o
    boxsym('BBSHD:SQW-110',twr(20),5.08,2.54*6);boxsym('BBSHD:SQW-103',twr(6),5.08,2.54*2.5)
    boxsym('BBSHD:INA181A1',[(1,'OUT',7.62,2.54,180),(2,'GND',7.62,-2.54,180),(3,'IN+',-7.62,2.54,0),(4,'IN-',-7.62,0,0),(5,'REF',-7.62,-2.54,0),(6,'VS',7.62,0,180)],5.08,5.08)
    _bs=load('reference folder/VESC Shrimp/VESC Shrimp_BRAIN/VESC Shrimp_BRAIN.kicad_sch');_bl={l[1]:l for l in g(_bs,'lib_symbols')[0][1:]};_have={l[1] for l in lbs[1:]}
    for n in('UCC27211DRMR:UCC27211DRMR','Device:R','Device:C','Device:D_Schottky'):
        if n not in _have:lbs.append(copy.deepcopy(_bl[n]))
    st[:]=[e for e in st if not(isinstance(e,list) and e and rm(e))] if 0 else [e for e in st if not(isinstance(e,list) and e and e[0] in('wire','global_label','symbol','junction') and rm(e))]
    A=[]
    def lab(name,x,y,a):
        return ['global_label',Q(name),['shape','input'],['at',r3(x),r3(y),str(a)],['effects',['font',['size','1.27','1.27']],['justify','left' if a in(0,90) else 'right']],['uuid',UID()],['property',Q('Intersheetrefs'),Q('${INTERSHEET_REFS}'),['at',r3(x),r3(y),'0'],['hide','yes'],['effects',['font',['size','1.27','1.27']]]]]
    def symb(src,name,uid,x,y,ang=None):
        c=copy.deepcopy(src);refresh(c);a=g(c,'at')[0];dx,dy=x-float(a[1]),y-float(a[2])
        for e in [a]+[e for p in g(c,'property') for e in g(p,'at')]:e[1]=r3(float(e[1])+dx);e[2]=r3(float(e[2])+dy)
        if ang is not None:a[3]=str(ang)
        g(c,'uuid')[0][1]=Q(uid)
        for p in g(c,'property'):
            if p[1]=='Reference':p[2]=Q(name)
        for i in g(c,'instances'):
            for p in g(i,'project'):
                for q_ in g(p,'path'):g(q_,'reference')[0][1]=Q(name)
        A.append(c);return c
    PJ=g(g(ss['C206'],'instances')[0],'project')[0]
    def inst(lib_,name,uid,x,y,nets,props):
        L_=[l for l in lbs[1:] if l[1]==lib_][0];pn=[(q[1],g(q,'number')[0][1],[float(v) for v in g(q,'at')[0][1:]]) for u in g(L_,'symbol') for q in g(u,'pin')]
        c=['symbol',['lib_id',Q(lib_)],['at',r3(x),r3(y),'0'],['unit','1'],['exclude_from_sim','no'],['in_bom','yes'],['on_board','yes'],['dnp','no'],['uuid',Q(uid)]]
        for k,v in props.items():c.append(['property',Q(k),Q(v),['at',r3(x+(0 if k!='Reference' else 0)),r3(y+(-8.9 if k=='Reference' else 9.5)),'0'],EFF(k not in('Reference',))])
        c+=[['pin',Q(n),['uuid',UID()]] for _,n,_ in pn]
        c.append(['instances',['project',PJ[1],['path',g(PJ,'path')[0][1],['reference',Q(name)],['unit','1']]]]);A.append(c)
        for _,n,(px,py,pa) in pn:A.append(lab(nets[int(n)-1],x+px,y-py,{0:180,180:0,90:270,270:90}[int(pa)]))
    def props(f):return {p[1]:p[2] for p in g(f,'property')}
    def pr(n):
        d={'Reference':n};q=props(F[n]);q.pop('Reference',0);d.update(q);d['Footprint']=F[n][1];return d
    inst('BBSHD:SQW-110','JM',SY['JM'][1],640.08,480.06,CONN['JM'],pr('JM'));inst('BBSHD:SQW-103','JP',SY['JP'][1],690.88,480.06,CONN['JP'],pr('JP'))
    LAY={'U':(0,0),'CB':(45.72,0),'CV':(68.58,0),'RH':(91.44,0),'RL':(114.3,0),'RFH':(137.16,0),'RFL':(160.02,0),'DH':(190.5,-10.16),'DL':(190.5,10.16),'PH':(45.72,33.02),'PL':(68.58,33.02),'RS':(91.44,33.02),'RD':(114.3,33.02),'CI':(137.16,33.02),'IA':(175.26,33.02)}
    LS_={'U':'UCC27211DRMR:UCC27211DRMR','IA':'BBSHD:INA181A1','DH':'Device:D_Schottky','DL':'Device:D_Schottky'}
    for key,refs in SETS.items():
        for j,n in enumerate(refs):inst(LS_.get(key,'Device:C' if key[0]=='C' else 'Device:R'),n,SY[n][1],744.22+LAY[key][0],558.8+76.2*j+LAY[key][1],DP[n][1],pr(n))
    X0=ss['C206'];g_=[s for s in g(st,'symbol') if ref(s)=='#PWR0205'][0]
    symb(X0,'C211',SY['C211'][1],605.79,656.59);A.append(lab('V_IN',605.79,652.78,90));symb(g_,'#PWR0220',str(uuid.uuid4()),605.79,660.4)
    for i,n in enumerate(('H3','H4','H5')):
        c=symb(ss['H1'],n,SY[n][1],1089.66+i*16.51,807.72)
    for n,(fpn,desc) in SPF.items():setp(ss[n],{'Footprint':LIBN+':'+fpn,'Value':desc,'Description':desc,'Mfg Part #':'','Manufacturer':'','Link':'','Datasheet':'','*Package/Footprint':'Bare pad'})
    i=[k for k,x in enumerate(st) if isinstance(x,list) and x[0]=='sheet_instances'][0];st[i:i]=A
    open(D+'VESC Shrimp_AMPLIFIER.kicad_sch','w',encoding='utf8').write(ser(st)+'\n')
    for n in('VESC Shrimp_AMPLIFIER.kicad_pro','fp-lib-table','sym-lib-table'):shutil.copy(R2+n,D+n)
    for n in os.listdir(R2+LB):shutil.copy(R2+LB+n,D+LB+n)
    def front(e):
        for i,y in enumerate(e):
            if isinstance(y,list):front(y)
            elif isinstance(y,Q) and y.startswith('B.'):e[i]=Q('F.'+y[2:])
        for j in g(e,'justify'):
            if 'mirror' in j:j.remove('mirror')
            if len(j)==1:e.remove(j)
    for n in('JM','JP','H8','H11','IC106','IC103','D120'):
        fl=copy.deepcopy(F[n]);name=fl[1].split(':')[-1];fl[1]=Q(name);fl=[e for e in fl if not(isinstance(e,list) and e[0] in('at','path','sheetname','sheetfile','units','uuid'))];front(fl)
        for p in g(fl,'pad'):
            for k in('net','pinfunction','pintype'):
                for e in g(p,k):p.remove(e)
            a_=g(p,'at')[0];a_[:]=a_[:3];a_[2]=r3(-float(a_[2]))
        for k in('fp_line','fp_circle'):
            for e in g(fl,k):
                for kk in('start','end','center'):
                    for z in g(e,kk):z[2]=r3(-float(z[2]))
        for p in g(fl,'property'):
            if g(p,'at'):a_=g(p,'at')[0];a_[:]=a_[:3]+['0']
        setp(fl,{'Reference':'REF**'});fl[2:2]=[['version','20260206'],['generator',Q('pcbnew')],['generator_version',Q('10.0')]]
        open(D+LB+name+'.kicad_mod','w').write(ser(fl)+'\n')
