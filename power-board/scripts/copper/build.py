# R11 copy -> 12 TOLT MOSFETs, moved pads/snubbers/sensor, formed-lead capacitor holes
import sys,os,copy,uuid,math,pickle;sys.path.insert(0,'/tmp/w13');from cu import *
P=os.path.dirname(D)+'/';LIB='Idividual Parts Footprints, Symbols, 3D CAD';UID=lambda:Q(str(uuid.uuid4()))
r3=lambda v:('%.6f'%v).rstrip('0').rstrip('.') if abs(v)>1e-9 else '0'
assert 'Q13' in F
sys.path.insert(0,'/tmp/tolt');os.chdir('/tmp/tolt')
from place import th,tin,ri,to,ro,fr,AL
os.chdir('/tmp/w13')
MP={'Value':'MOSFET N-CH 135V TOLT','Datasheet':'https://www.farnell.com/datasheets/4334671.pdf','Description':'N-channel 135 V OptiMOS 6, top side cooled','*Package/Footprint':'PG-HDSOP-16 (TOLT)','Link':'https://www.farnell.com/datasheets/4334671.pdf','Mfg Part #':'IPTC020N13NM6'}
FN='Infineon_PG-HDSOP-16_TOLT'
def pads16(nets,ang,ref0):
    o=[]
    for k in range(8):
        y=-4.2+1.2*k;o.append(('G' if k==7 else 'S',-6.75,y));
    for k in range(8):o.append(('D',6.75,4.2-1.2*k))
    r=[]
    for n,x,y in o:
        e=['pad',Q(n),'smd','roundrect',['at',r3(x),r3(y),r3(ang)],['size','2.5','0.8'],['layers',Q('F.Cu'),Q('F.Mask'),Q('F.Paste')],['roundrect_rratio','0.15']]
        if nets:e.append(['net',Q(nets[n])])
        e+=[['pintype',Q('passive')],['uuid',UID()]];r.append(e)
    return r
def shape():
    L=lambda a,b,c,d_,l,w:['fp_line',['start',r3(a),r3(b)],['end',r3(c),r3(d_)],['stroke',['width',str(w)],['type','solid']],['layer',Q('F.'+l)],['uuid',UID()]]
    rc=lambda u,v,l,w:[L(-u,-v,u,-v,l,w),L(u,-v,u,v,l,w),L(u,v,-u,v,l,w),L(-u,v,-u,-v,l,w)]
    return [L(-5.0,-4.95,5.0,-4.95,'SilkS',.12),L(-5.0,4.95,5.0,4.95,'SilkS',.12),L(-4.6,-4.2,-3.8,-4.2,'SilkS',.3)]+rc(8.05,5.15,'CrtYd',.05)+rc(5.0,5.05,'Fab',.1)
def fet(n,x,y,ang):
    f=F[n];old={x_[1]:x_[2] for x_ in PADS if x_[0]==n}
    f[:]=[e for e in f if not(isinstance(e,list) and e[0] in('fp_line','fp_arc','fp_poly','fp_text','fp_circle','fp_rect','pad','model','teardrops','embedded_fonts'))]
    a0=at(f)[2];f[1]=Q(LIB+':'+FN);g(f,'at')[0][:]=['at',r3(x),r3(y),r3(ang)]
    for k,v in(('descr','Infineon PG-HDSOP-16 TOLT, top side cooled'),('tags','TOLT HDSOP-16')):
        for e in g(f,k):e[1]=Q(v)
    for p in g(f,'property'):
        if p[1] in MP:p[2]=Q(MP[p[1]])
        for a in g(p,'at'):a[:]=['at','0','0',r3(ang)]
    f+=shape()+pads16(old,ang,n)+[['embedded_fonts','no']]
HS=[('Q3','Q1'),('Q5','Q7'),('Q9','Q11')];LS=[('Q4','Q2'),('Q6','Q8'),('Q10','Q12')]  # (blunt-end side, pointed-end side)
nets={x[0]:x[2] for x in PADS if x[1]=='S'}
for j,a in enumerate(th):
    for i,s in enumerate((-1,1)):      # my t is minus the phase-frame t
        u,l=HS[j][i],LS[j][i]
        assert nets[u]=='SH_'+'ABC'[j] and nets[l]=='LS_'+'ABC'[j],(u,l,nets[u],nets[l])
        fet(u,*fr(a,s*to,ro),a-90 if s>0 else a+90);fet(l,*fr(a,s*tin,ri),a)
    # moved parts
DEL=['Q%d'%k for k in range(13,19)]
bd[:]=[x for x in bd if not(isinstance(x,list) and x and (x[0]=='footprint' and ref(x) in DEL or x[0] in('segment','via','zone')))]
def mv(n,x,y,ang):
    f=F[n];o=at(f)[2];d_=ang-o;g(f,'at')[0][:]=['at',r3(x),r3(y),r3(ang)]
    for k in('pad','property','fp_text'):
        for p in g(f,k):
            for a in g(p,'at'):
                if len(a)>3:a[3]=r3(float(a[3])+d_)
                elif abs(d_)>1e-6:a.append(r3(d_))
WC={'A':'H8','B':'H9','C':'H10'}
def orient(n,num,target):  # place so that pad num is nearest target
    f=F[n]
for i,(p,a) in enumerate(AL.items()):
    s=-1 if p=='C' else 1;f=F[WC[p]];mv(WC[p],*fr(a,-s*1.0,27.45),at(f)[2])
    for q in g(f,'pad'):
        z=g(q,'size')[0];assert max(map(float,z[1:]))>11,z;z[1:]=['9.5' if float(v)>11 else v for v in z[1:]]
    # resistor along the row, SH pad beside the phase pad
    def put(n,t,r,num,tt,rr,base):
        for dl in(0,180):
            mv(n,*fr(a,t,r),base+dl);q=pads(F[n])[num]
            if math.dist(q,fr(a,tt,rr))<math.dist(fr(a,t,r),fr(a,tt,rr)):return
        raise SystemExit('orient '+n)
    put('R20%d'%(i+1),s*7.75,29.55,'1',0,29.55,a-90);put('C21%d'%(i+1),s*12.8,29.5,'1',s*12.8,40,a)
mv('TH101',*fr(AL['A'],-7.6,27.2),AL['A'])
TH=pickle.load(open('/tmp/tolt/th.pkl','rb'))[1]
for n,b_ in TH.items():
    f=F[n];A=at(f);c=np.array(A[:2]);P1,P2=map(np.array,b_[1:3]);o1=np.array(pads(f)['1']);
    if math.dist(P1,o1)+math.dist(P2,pads(f)['2'])>math.dist(P2,o1)+math.dist(P1,pads(f)['2']):P1,P2=P2,P1
    th_=math.radians(A[2])
    for q,T_ in zip(sorted(g(f,'pad'),key=lambda e:e[1]),(P1,P2)):
        dx,dy=T_-c;u=dx*math.cos(th_)-dy*math.sin(th_);v=dx*math.sin(th_)+dy*math.cos(th_)
        z=g(q,'at')[0];z[1],z[2]=r3(u),r3(v);g(q,'size')[0][1:]=['1.4','1.4'];q[3]='circle';[q.remove(w_) for w_ in g(q,'roundrect_rratio')];g(q,'drill')[0][1]='0.8'
    f[1]=Q(LIB+':CP_12.5x25_FormedLeads_'+n)
RV_={**{'R%d'%k:('33','RCS080533R0FKEA') for k in range(129,135)},**{'R%d'%k:('10','RCS080510R0FKEA') for k in range(136,142)}}
def setp(x,d_):
    for p in g(x,'property'):
        if p[1] in d_:p[2]=Q(d_[p[1]])
vals={n:{p[1]:p[2] for p in g(F[n],'property')} for n in RV_};print({n:(v['Value'],v['Mfg Part #']) for n,v in vals.items()})
import re
def rv(n):
    o,m=RV_[n];return {'Value':re.sub(r'(?i)(\d+\.?\d*) ?OHM',o+' OHM',vals[n]['Value']),'Mfg Part #':m,'Link':''}
for n in RV_:setp(F[n],rv(n))
for n in('H8','H9','H10'):   # shorter wire pads, shorter courtyards
    f=F[n]
    for e in f:
        if isinstance(e,list) and e[0] in('fp_line','fp_rect','fp_poly'):
            for k in('start','end'):
                for q in g(e,k):
                    v=float(q[1])
                    if abs(v)>5.5:q[1]='%.4f'%(v-math.copysign(.95,v))
open(D,'w',encoding='utf8').write(ser(bd)+'\n')
# library footprints
f=['footprint',Q(FN),['version','20260206'],['generator',Q('pcbnew')],['generator_version',Q('10.0')],['layer',Q('F.Cu')],['descr',Q('Infineon PG-HDSOP-16 TOLT, top side cooled, toe trimmed')],['attr','smd']]+shape()+pads16(None,0,0)
open(P+LIB+'/'+FN+'.kicad_mod','w').write(ser(f)+'\n')
# schematic
p=P+'VESC Shrimp_AMPLIFIER.kicad_sch';s=load(p);rf=lambda x:next((q[2] for q in g(x,'property') if q[1]=='Reference'),'')
lib={l[1]:l for l in g(s,'lib_symbols')[0][1:]};kill=set();pin=set()
for x in g(s,'symbol'):
    r=rf(x)
    if r in DEL:
        A=[float(v) for v in g(x,'at')[0][1:]];kill.add(id(x));m=g(x,'mirror')
        for u in g(lib[g(x,'lib_id')[0][1]],'symbol'):
            for q in g(u,'pin'):
                px,py=[float(v) for v in g(q,'at')[0][1:3]]
                if m:px=-px if m[0][1]=='y' else px;py=-py if m[0][1]=='x' else py
                assert A[2]==0;pin.add((round(A[0]+px,2),round(A[1]-py,2)))
    if r in nets and r[0]=='Q' and r not in DEL:setp(x,{**MP,'Footprint':LIB+':'+FN})
    if r in RV_:setp(x,rv(r))
    if r in WC.values():pass
    if r in TH:setp(x,{'Footprint':LIB+':CP_12.5x25_FormedLeads_'+r})
nl=0
for x in s:
    if isinstance(x,list) and x[0]=='global_label' and tuple(round(float(v),2) for v in g(x,'at')[0][1:3]) in pin:kill.add(id(x));nl+=1
print('removed symbols/labels',len(kill)-nl,nl,'pins',len(pin))
s[:]=[x for x in s if id(x) not in kill];open(p,'w',encoding='utf8').write(ser(s)+'\n')
