import sys,json,uuid,copy,shutil,os;sys.path.insert(0,'/tmp/w13');from cu import *
S='/mnt/project-files/Shrimp-12FET-R12/VESC Shrimp_AMPLIFIER_12FET';O='/tmp/kc/root/work/p14'
if os.path.exists(O):shutil.rmtree(O)
shutil.copytree(S,O)
LIB='Idividual Parts Footprints, Symbols, 3D CAD'
shutil.copy('/mnt/project-files/BBSHD-Logic-V14/KiCad/'+LIB+'/R_0603_1608Metric_REDUCED.kicad_mod',O+'/'+LIB+'/')
MV=json.load(open('/tmp/kc/root/work/mv14.json'));r3=lambda v:('%.6f'%v).rstrip('0').rstrip('.') if abs(v)>5e-7 else '0';U=lambda:Q(str(uuid.uuid4()))
oldp=[x[4] for x in PADS if x[0] in MV]
VAL={'C':{'Value':'CAP CER 10NF 50V X7R 0805','Footprint':LIB+':C_0805_2012Metric_REDUCED','*Package/Footprint':'0805','Manufacturer':'Samsung Electro-Mechanics','Mfg Part #':'CL21B103KBANNNC','Link':'','Datasheet':''},
     'R':{'Value':'RES 10K OHM 1% 1/10W 0603','Footprint':LIB+':R_0603_1608Metric_REDUCED','*Package/Footprint':'0603','Manufacturer':'UNI-ROYAL','Mfg Part #':'0603WAF1002T5E','Link':'','Datasheet':''}}
rl=load(O+'/'+LIB+'/R_0603_1608Metric_REDUCED.kicad_mod')
def flipl(s):return {'F.':'B.','B.':'F.'}.get(s[:2],s[:2])+s[2:]
def bside(e):  # library F element -> B, mirrored in y
    e=copy.deepcopy(e)
    def w(x):
        for i in x:
            if isinstance(i,list):
                if i[0] in('start','end','at','mid','center','xy') and len(i)>2:i[2]=r3(-float(i[2]))
                if i[0] in('layer','layers'):
                    for k in range(1,len(i)):i[k]=Q(flipl(i[k]))
                w(i)
    w(e);return e
new=[]
for r,(gn,sn,nv,gv,c,ang,sv,*pour) in MV.items():
    f=F[r];t='C' if r[0]=='C' else 'R'
    if t=='C':body=[copy.deepcopy(e) for e in F['C127'] if isinstance(e,list) and e[0] in('fp_line','fp_poly','fp_rect','fp_circle','fp_arc','pad','model','fp_text')]
    else:body=[bside(e) for e in rl if isinstance(e,list) and e[0] in('fp_line','fp_poly','fp_rect','fp_circle','fp_arc','pad','fp_text')]+[copy.deepcopy(e) for e in rl if isinstance(e,list) and e[0]=='model']
    nets={p[1]:g(p,'net')[0][1] for p in g(f,'pad')};pt={p[1]:g(p,'pinfunction') for p in g(f,'pad')}
    gp=[k for k,v in nets.items() if v==gn][0]
    # pad 1 sits at local -x; direction pad gate->source is (cos ang, sin ang) with y down
    th=-ang if gp=='1' else 180-ang
    th=(th+180)%360-180
    f[:]=[e for e in f if not(isinstance(e,list) and e[0] in('fp_line','fp_poly','fp_rect','fp_circle','fp_arc','pad','model','fp_text'))]
    emb=[e for e in f if isinstance(e,list) and e[0]=='embedded_fonts'];f[:]=[e for e in f if e not in emb]
    for e in body:
        for q in g(e,'uuid'):q[1]=U()
        for q in g(e,'effects'):
            if not g(q,'justify'):q.append(['justify','mirror'])
        if e[0]=='pad':
            a=g(e,'at')[0];a[:]=['at',a[1],a[2],r3(th)]
            e[:]=[x for x in e if not(isinstance(x,list) and x[0]=='net')]+[['net',Q(nets[e[1]])]]
            if not g(e,'uuid'):e.append(['uuid',U()])
        f.append(e)
    f+=emb
    f[1]=Q(VAL[t]['Footprint']);g(f,'layer')[0][1]=Q('B.Cu');g(f,'at')[0][:]=['at',r3(c[0]),r3(c[1]),r3(th)]
    if t=='R':
        for k in('descr','tags'):
            if g(rl,k) and g(f,k):g(f,k)[0][1]=g(rl,k)[0][1]
    else:
        g(f,'descr')[0][1]=g(F['C127'],'descr')[0][1]
    for p in g(f,'property'):
        if p[1] in VAL[t]:p[2]=Q(VAL[t][p[1]])
        for a in g(p,'at'):
            if p[1]!='Reference' and p[1]!='Value':a[1:3]=['0','0']
            a[3:]=[r3(th)]
        for l in g(p,'layer'):l[1]=Q('B.'+l[1][2:])
        for e in g(p,'effects'):
            if not g(e,'justify'):e.append(['justify','mirror'])
    pp=pads(f);src=[k for k in nets if k!=gp][0]
    print(r,gn,'gate pad',[round(v,2) for v in pp[gp]],'source',[round(v,2) for v in pp[src]])
    assert math.dist(pp[gp],(2*c[0]-pp[src][0],2*c[1]-pp[src][1]))<.01
    u=(math.cos(math.radians(ang)),math.sin(math.radians(ang)));assert (pp[src][0]-pp[gp][0])*u[0]+(pp[src][1]-pp[gp][1])*u[1]>1
    new.append((r,gn,sn,pp[gp],gv,pp[src],sv,nv,bool(pour and pour[0])))
# remove old tracks, vias, teardrops
def P(s,k):return tuple(float(v) for v in g(s,k)[0][1:3])
KG={'GH_A':[(99.25,78.15),(92.95,84.45)],'GL_A':[(104.25,80.25)],'GH_B':[(130.65,63.25),(130.55,63.35),(131.35,63.95)],'GL_B':[(131.85,68.65),(131.85,67.85)],'GH_C':[(160.65,79.65),(160.65,75.35)],'GL_C':[]}
kill=[]
for s in g(bd,'segment'):
    n=g(s,'net')[0][1];l=g(s,'layer')[0][1];a,b=P(s,'start'),P(s,'end');L=LineString([a,b]);d=min(L.distance(p) for p in oldp)
    if l=='F.Cu' and n[:3] in('SH_','LS_') and d<10:kill.append(s)
    if l=='F.Cu' and n in KG and (d<.01 and n!='GL_C' or n=='GL_C' and abs(float(g(s,'width')[0][1])-.25)<.01 or any(math.dist(q,k)<.05 for q in(a,b) for k in KG[n])):kill.append(s)
    if l=='B.Cu' and n=='GH_B' and min(a[1],b[1])<100 and max(a[0],b[0])<131 and min(a[0],b[0])>119:kill.append(s)
print('removed tracks');[print('  ',g(s,'net')[0][1],g(s,'layer')[0][1],P(s,'start'),P(s,'end')) for s in kill if g(s,'net')[0][1][0]=='G']
for v in g(bd,'via'):
    if g(v,'net')[0][1]=='GH_B' and math.dist(P(v,'at'),(130.451,63.3531))<.05:kill.append(v);print('via gone')
for z in g(bd,'zone'):
    if g(z,'attr') and g(z,'layer') and g(z,'layer')[0][1]=='F.Cu':kill.append(z)
ids={id(x) for x in kill};bd[:]=[x for x in bd if id(x) not in ids]
VS=[(g(v,'net')[0][1],P(v,'at')) for v in g(bd,'via')];add=[]
def seg(n,a,b,w=.4):
    if math.dist(a,b)>.03:add.append(['segment',['start',r3(a[0]),r3(a[1])],['end',r3(b[0]),r3(b[1])],['width',str(w)],['layer',Q('B.Cu')],['net',Q(n)],['uuid',U()]])
nvia=0
for r,gn,sn,pg,gv,ps,sv,nv,pour in new:
    for n,p,v in((gn,pg,gv),(sn,ps,sv))[:1 if pour else 2]:
        e=[q for m,q in VS if m==n and math.dist(q,v)<.05]
        if not e:
            add.append(['via',['at',r3(v[0]),r3(v[1])],['size','0.5'],['drill','0.3'],['layers',Q('F.Cu'),Q('B.Cu')],['net',Q(n)],['uuid',U()]]);VS.append((n,tuple(v)));nvia+=1
        seg(n,p,e[0] if e else v)
print('new vias',nvia,'tracks',len(add)-nvia)
i=max(k for k,x in enumerate(bd) if isinstance(x,list) and x[0]=='segment');bd[i+1:i+1]=add
for f in g(bd,'title_block'):pass
open(O+'/VESC Shrimp_AMPLIFIER.kicad_pcb','w',encoding='utf8').write(ser(bd)+'\n')
p=O+'/VESC Shrimp_AMPLIFIER.kicad_sch';s=load(p);k=0
for x in g(s,'symbol'):
    r=next((q[2] for q in g(x,'property') if q[1]=='Reference'),'')
    if r in MV:
        k+=1
        for q in g(x,'property'):
            if q[1] in VAL[r[0]]:q[2]=Q(VAL[r[0]][q[1]])
print('schematic parts',k);open(p,'w',encoding='utf8').write(ser(s)+'\n')
