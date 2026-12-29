import os,shutil
from pg import *
from shapely.geometry import *
exec(open('/tmp/w10/build.py').read().split("bd=load(AMP)")[0].split("t0=T(PSI")[0].replace("import sys,copy,uuid,json;sys.path.insert(0,'/tmp/w10');from lay import *","").replace("PSI,DX,DY=12,0,-1.5",""))
exec(open('/tmp/w10/build.py').read().split("OUT=af.affine_transform(O,I);CV=af.affine_transform(CAV,I)\n")[1].split("bd=load(AMP)")[0])
D='/mnt/project-files/Shrimp-12FET-R12/VESC Shrimp_AMPLIFIER_12FET/';SRC=os.path.dirname(R9)+'/';LIBN='Idividual Parts Footprints, Symbols, 3D CAD';LB=LIBN+'/'
UID=lambda:Q(uuid.uuid4())
bd=load(R9+'pcb');F={ref(f):f for f in g(bd,'footprint')};OUTL,_,_=outline(bd,snap=4)
def setp(f,d):
    for p in g(f,'property'):
        if p[1] in d:p[2]=Q(d[p[1]])
SY={}
def dup(src,name):SY[name]=('',str(uuid.uuid4()));F[name]=clone(F[src],name,SY[name][1])
ORD=[('Q1','Q2'),('Q3','Q4'),('Q13','Q14'),('Q7','Q8'),('Q5','Q6'),('Q15','Q16'),('Q11','Q12'),('Q9','Q10'),('Q17','Q18')]
for k,(hs,lo) in enumerate(ORD):
    a=PC[k//3];s=1-k%3;place(F[hs],*W(a,s*PO,YO),a+180);place(F[lo],*W(a,s*PI_,YI),a-90)
exec(open('/tmp/w13/w5old.py').read().split("# --- solder pads instead of screw terminals")[1].split("SPF={}")[0])
SPF={}
for j,n in enumerate(('H8','H9','H10')):place(F[n],*W(PC[j],0,23.9),PC[j]+180);SPF[n]=('SolderPad_11.4x6.1mm','SOLDER PAD PHASE WIRE');spad(n,SPF[n][0],11.4,6.1,SPF[n][1])
for n,(x,y,t) in zip(('H11','H12'),[(173.2,86.7,-54.3),(175.1,97.9,-41.4)]):place(F[n],x,y,t);SPF[n]=('SolderPad_8.0x6.0mm','SOLDER PAD BATTERY WIRE');spad(n,SPF[n][0],8.0,6.0,SPF[n][1])
for j,n in enumerate(('R119','R121','R123')):place(F[n],*POL(PC[j]-PER/2+(1.5 if j==2 else 0),25.2+(2.4 if j==2 else 0)),PC[j]-PER/2+180)
for j,(p,q) in enumerate((('C208','C209'),('C29','C207'),('C26','C210'))):
    for n,s in((p,1),(q,-1)):place(F[n],*W(PC[j],s*6.52,CANY),PC[j])
CN=['C20','C21','C22','C24','C27','C28','C30','C31','C37','C38','C39','C40','C65','C66','C67','C68','C69','C70','C117','C118']+['C%d'%i for i in range(201,207)]+['C211']
DROPC=CN[24:]
for i,n in enumerate(CN[:24]):place(F[n],*W(PC[i//8],-11.2+3.2*(i%8),34.2),PC[i//8]-90)
DROP=DROPC+['JA','JB','JC','JS','H5']
for n in DROP:F.pop(n)
for n,p in zip(('H1','H2','H3','H4'),[(95.3,105.7),(104.1,75.6),(135.1,64.8),(161.9,84.0)]):place(F[n],*p,0)
# gate to source parts, one tidy pair each at the right end of every phase
for j,a in enumerate(PC):
    for n,t,y in((('R185','R186','R187')[j],-13.7,34.6),(('C141','C142','C143')[j],-13.7,33.5),(('R183','R118','R184')[j],-12.6,30.2),(('C144','C145','C146')[j],-12.6,29.0)):place(F[n],*W(a,t+(.5 if j==0 and t<-13 else 0),y),a+(180 if n in('R185','R186','R187','R183','R118','R184') else 0))
place(F['D110'],165.8,90.2,-130.4);place(F['F101'],167.2,79.9,-52)
if math.dist(pads(F['F101'])['2'],(169.7,75.7))>math.dist(pads(F['F101'])['1'],(169.7,75.7)):place(F['F101'],167.2,79.9,128)
place(F['TH101'],*W(PC[0],-9.6,29.6),PC[0])
# ---- connectors, rebuilt from the original socket
tplF={ref(f):f for f in g(load('/mnt/project-files/Shrimp-18FET-R2/VESC Shrimp_AMPLIFIER_18FET/VESC Shrimp_AMPLIFIER.kicad_pcb'),'footprint')}
F['J1']=tplF['J1']
exec("def sock"+open('/tmp/w13/w5old.py').read().split("def sock")[1].split("tpl=copy.deepcopy")[0])
CONN={'JP':['SUPPLY FUSED','SUPPLY FUSED','GND','GND','+12V','GND'],'JM':['SENS_A','SENS_B','SENS_C','TEMP','SHUNT HIGH A','SHUNT LOW A','SHUNT HIGH B','SHUNT LOW B','SHUNT HIGH C','SHUNT LOW C','GND','GND','LI_A','HI_A','LI_B','HI_B','LI_C','HI_C','GND','GND']}
_old={'x':['SHUNT HIGH C','SHUNT LOW C','SHUNT HIGH B','SHUNT LOW B','SHUNT HIGH A','SHUNT LOW A','SENS_C','GND','SENS_B','GND','SENS_A','TEMP','LI_C','HI_C','GND','GND','LI_B','HI_B','LI_A','HI_A']}
sock('J1','JP',3,'SQW-103-01-L-D-VS','CONN RCPT 2MM 6POS DL VERT SMD',CONN['JP']);place(F['JP'],170.8,77.4,-56)
F['_J']=copy.deepcopy(F['J1']);_p=g(F['J1'],'pad');_mx=max(int(p[1]) for p in _p)
_u=[x for x in F['_J'] if isinstance(x,list) and x[0]=='embedded_fonts']
for x in _u:F['_J'].remove(x)
while _mx<20:c=copy.deepcopy(_p[0]);refresh(c);_mx+=1;c[1]=Q(str(_mx));F['_J'].append(c)
F['_J']+=_u
PHI=206;JMC=(102.3,123.7)
def wo(q):th=math.radians(PHI);return JMC[0]+q[0]*math.cos(th)+q[1]*math.sin(th),JMC[1]-q[0]*math.sin(th)+q[1]*math.cos(th)
sock('_J','JM',10,'SQW-110-01-L-D-VS','CONN RCPT 2MM 20POS DL VERT SMD',CONN['JM']);place(F['JM'],*JMC,PHI);del F['_J'],F['J1']
# ---- gate driver group
src=open('/tmp/w13/w5old.py').read()
exec(src[src.index("LV=load("):src.index("DRV={}")])
SETS={'U':('IC103','IC104','IC105'),'CB':('C135','C136','C137'),'CV':('C127','C128','C129'),'RH':('R132','R133','R134'),'RL':('R129','R130','R131'),'DH':('D120','D121','D122'),'DL':('D123','D124','D125'),
 'RFH':('R139','R140','R141'),'RFL':('R136','R137','R138'),'PH':('R188','R190','R192'),'PL':('R189','R191','R193'),'RS':('R126','R127','R128'),'RD':('R180','R181','R182')}
WANT={'U':['+12V','HB_','HO_','SH_','HI_','LI_','GND','LO_','GND'],'CB':['SH_','HB_'],'CV':['GND','+12V'],'RH':['HO_','GH_'],'RL':['GL_','LO_'],'DH':['HO_','HOFF_'],'DL':['LO_','LOFF_'],'RFH':['HOFF_','GH_'],'RFL':['LOFF_','GL_'],
 'PH':['GND','HI_'],'PL':['LI_','GND'],'RS':['SH_','SENS_'],'RD':['SENS_','GND']}
TMPL={'U':'IC104','CB':'C136','CV':'C128','RH':'R132','RL':'R132','DH':'D124','DL':'D124','RFH':'R136','RFL':'R136','PH':'R190','PL':'R190','RS':'R126','RD':'R190'}
# local x, y, rotation inside one module (y grows from the connector toward the MOSFETs)
_ph,_jm,_or,_N,_T,_R=pickle.load(open('/tmp/w13/lob_final.pkl','rb'));_h,_X=_R[0]
MOD={n:x for n,x in zip(_N,_X)};MX=dict(zip(_or,(-_h[2],0,_h[2])))
DP={};NN=lambda x,p:x+p if x[-1]=='_' else x
for key,refs in SETS.items():
    for j,rn in enumerate(refs):
        SY[rn]=('',str(uuid.uuid4()));c=clone(toB(copy.deepcopy(LF[TMPL[key]])),rn,SY[rn][1]);w=[NN(x,PH[j]) for x in WANT[key]];DP[rn]=(key,w)
        for p in g(c,'pad'):
            for z in g(p,'net')+g(p,'pinfunction')+g(p,'teardrops'):p.remove(z)
            ii=[i for i,e in enumerate(p) if isinstance(e,list) and e[0] in('pintype','uuid')][0];p.insert(ii,['net',Q(w[int(p[1])-1])])
        for z in g(c,'sheetfile'):z[1]=Q('VESC Shrimp_AMPLIFIER.kicad_sch')
        if key in MOD:x,y,r=MOD[key];q=(x+MX[PH[j]],y)
        else:
            q=(6.05,15.4+2.0*j) if key=='RS' else (8.75,15.4+2.0*j);r=0
        place(c,*wo(q),PHI+r);F[rn]=c
for n in SETS['RD']:setp(F[n],{'Value':'RES 2K OHM 0.1% 0.13W 0402','Mfg Part #':'TNPW04022K00BEED','Link':'https://www.digikey.com/en/products/detail/vishay-dale/TNPW04022K00BEED/1606342'})
for n in SETS['RH']+SETS['RL']:setp(F[n],{'Value':'RES 10 OHM 1% 0805','Mfg Part #':'RCS080510R0FKEA'})
if __name__=='__main__' or os.environ.get('CHK'):
    cc=lambda n:court(F[n]);sf=lambda n:g(F[n],'layer')[0][1];N=sorted(F);bad=[]
    PB={n:unary_union([Point(0,0)]) for n in N}
    def pp(f):
        o=[]
        for p in g(f,'pad'):
            e=g(p,'at')[0];x,y=xf(at(f),float(e[1]),float(e[2]));w,h=[float(v) for v in g(p,'size')[0][1:3]];o.append(af.rotate(box(x-w/2,y-h/2,x+w/2,y+h/2),-(float(e[3]) if len(e)>3 else 0),origin=(x,y)))
        return unary_union(o)
    PB={n:pp(F[n]) for n in N};gaps=[]
    for i,a in enumerate(N):
        if cc(a).area>.1 and cc(a).difference(OUTL).area>.02:bad.append((a,'EDGE',round(cc(a).difference(OUTL).area,2)))
        for b in N[i+1:]:
            if sf(a)!=sf(b):continue
            if cc(a).intersection(cc(b)).area>.02:bad.append((a,b,round(cc(a).intersection(cc(b)).area,2)))
            gp=PB[a].distance(PB[b]);
            if gp<.5:gaps.append((round(gp,2),a,b))
    print('PROBLEMS',bad,'parts',len(F));print('pad gaps under 0.5',sorted(gaps)[:12],len(gaps))
    print('JM pins 1,2,19,20',[tuple(round(v,2) for v in xf(at(F['JM']),float(-9 if i<3 else 9),(1 if i%2 else -1))) for i in(1,2,19,20)])
if __name__=='__main__':
    drop={'segment','via','zone','gr_line','gr_arc','gr_poly','gr_text','footprint'}
    new=[x for x in bd if not(isinstance(x,list) and x and x[0] in drop)]
    emb=[x for x in new if isinstance(x,list) and x[0]=='embedded_fonts'];new=[x for x in new if x not in emb]+list(F.values())
    ex=[(round(x,4),round(y,4)) for x,y in OUTL.simplify(.01).exterior.coords]
    new+=[['gr_line',['start',r3(p[0]),r3(p[1])],['end',r3(q[0]),r3(q[1])],['stroke',['width','0.05'],['type','default']],['layer',Q('Edge.Cuts')],['uuid',UID()]] for p,q in zip(ex,ex[1:])]
    new+=emb;open(D+'VESC Shrimp_AMPLIFIER.kicad_pcb','w',encoding='utf8').write(ser(new)+'\n')
    # schematic
    os.makedirs(D+LB,exist_ok=True)
    st=load(R9+'sch');ss={ref(s):s for s in g(st,'symbol')};lbs=g(st,'lib_symbols')[0]
    for n in DROP:
        if n in ss and n[0]!='J':
            s=ss[n];x0,y0=[float(v) for v in g(s,'at')[0][1:3]];st.remove(s)
            if n=='C211':
                for e in g(st,'symbol')+g(st,'global_label'):
                    x,y=[float(v) for v in g(e,'at')[0][1:3]]
                    if abs(x-x0)<.1 and abs(y-y0)<4.2 and e is not s:st.remove(e)
    inb_=lambda e:580<float(e[1])<710 and 440<float(e[2])<500
    def rm(e):
        if e[0]=='wire':return all(inb_(q) for q in g(g(e,'pts')[0],'xy'))
        return e[0] in('global_label','symbol','junction') and inb_(g(e,'at')[0])
    st[:]=[e for e in st if not(isinstance(e,list) and e and e[0] in('wire','global_label','symbol','junction') and rm(e))]
    A=[]
    def lab(name,x,y,a):
        return ['global_label',Q(name),['shape','input'],['at',r3(x),r3(y),str(a)],['effects',['font',['size','1.27','1.27']],['justify','left' if a in(0,90) else 'right']],['uuid',UID()],['property',Q('Intersheetrefs'),Q('${INTERSHEET_REFS}'),['at',r3(x),r3(y),'0'],['hide','yes'],['effects',['font',['size','1.27','1.27']]]]]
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
    PJ=g(g(ss['C20'],'instances')[0],'project')[0]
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
    for n,(fpn,desc) in SPF.items():setp(ss[n],{'Footprint':LIBN+':'+fpn,'Value':desc,'Description':desc})
    for n in F:
        if n in ss and n[0] in 'QCRDFTH':
            for p in g(F[n],'path'):p[1]=Q('/'+g(ss[n],'uuid')[0][1])
    i=[k for k,x in enumerate(st) if isinstance(x,list) and x[0]=='sheet_instances'][0];st[i:i]=A
    open(D+'VESC Shrimp_AMPLIFIER.kicad_sch','w',encoding='utf8').write(ser(st)+'\n')
    for n in('VESC Shrimp_AMPLIFIER.kicad_pro','fp-lib-table','sym-lib-table'):shutil.copy(SRC+n,D+n)
    for n in os.listdir(SRC+LB):shutil.copy(SRC+LB+n,D+LB+n)
    for n in('SQW-104-01-L-D-VS','SQW-102-01-L-D-VS','SolderPad_12.4x6.1mm','SolderHole_4.5mm_6.4x7.0mm'):
        if os.path.exists(D+LB+n+'.kicad_mod'):os.remove(D+LB+n+'.kicad_mod')
    def front(e):
        for i,y in enumerate(e):
            if isinstance(y,list):front(y)
            elif isinstance(y,Q) and y.startswith('B.'):e[i]=Q('F.'+y[2:])
        for j in g(e,'justify'):
            if 'mirror' in j:j.remove('mirror')
            if len(j)==1:e.remove(j)
    for n in('JM','JP','H8','H11','IC103','D120'):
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
