# adds one RC snubber per phase (SH_x - R - SNUB_x - C - LS_x) to the R10 board and schematic; run once on a fresh copy of R10
import sys,os,copy,uuid;sys.path.insert(0,'/tmp/w13');from cu import *
from pg import PC,W
P=os.path.dirname(D)+'/';LIB='Idividual Parts Footprints, Symbols, 3D CAD';UID=lambda:Q(str(uuid.uuid4()));r3=lambda v:('%.6f'%v).rstrip('0').rstrip('.') if abs(v)>1e-9 else '0'
assert 'R201' not in F and not any(n in F for n in('C211','C212','C213'))
SP={'R':dict(fp='R_2512_6332Metric',half=3.0,w=1.25,h=3.24,bl=3.175,bw=1.6,cx=3.8,cy=1.8,tpl='R126',t=1.85,y=29.66,
     model='${KICAD10_3DMODEL_DIR}/Resistor_SMD.3dshapes/R_2512_6332Metric.step',descr='Resistor 2512 (6332 Metric), snubber',tags='resistor',
     pr={'Value':'RES 1.5 OHM 5% 3W 2512','Mfg Part #':'35221R5JT','Manufacturer':'TE Connectivity','*Package/Footprint':'2512','Link':'https://www.digikey.com/en/products/detail/te-connectivity-passive-product/35221R5JT/5245030','Description':'Resistor, thick film, phase snubber'}),
    'C':dict(fp='C_1206_3216Metric',half=1.475,w=1.15,h=1.8,bl=1.6,bw=.8,cx=2.2,cy=1.0,tpl='C117',t=-4.2,y=29.0,
     model='${KICAD10_3DMODEL_DIR}/Capacitor_SMD.3dshapes/C_1206_3216Metric.step',descr='Capacitor 1206 (3216 Metric), snubber',tags='capacitor',
     pr={'Value':'CAP CER 4700PF 630V C0G 1206','Mfg Part #':'C1206X472JBGACTU','Manufacturer':'KEMET','*Package/Footprint':'1206','Link':'https://www.digikey.com/en/products/detail/kemet/C1206X472JBGACTU/5414844','Description':'Ceramic capacitor, phase snubber'})}
def fpt(s,name,side,x,y,ang,nets,path):
    f=copy.deepcopy(F[s['tpl']]);B=side
    f[:]=[e for e in f if not(isinstance(e,list) and e[0] in('fp_line','fp_arc','fp_poly','fp_text','pad','model','embedded_fonts','fp_circle','teardrops'))]
    f[1]=Q(LIB+':'+s['fp']);g(f,'descr')[0][1]=Q(s['descr']);g(f,'tags')[0][1]=Q(s['tags']);g(f,'uuid')[0][1]=UID();g(f,'at')[0][:]=['at',r3(x),r3(y),r3(ang)]
    for p in g(f,'property'):
        for u in g(p,'uuid'):u[1]=UID()
        if p[1]=='Reference':p[2]=Q(name)
        elif p[1] in s['pr']:p[2]=Q(s['pr'][p[1]])
        elif p[1] not in('Type','ki_fp_filters'):p[2]=Q('')
        for a in g(p,'at'):a[:]=['at','0','0',r3(ang+180 if abs(ang)>90 else ang)]
    if path:g(f,'path')[0][1]=Q('/'+path)
    L=lambda a,b,c,d_,l,w:['fp_line',['start',r3(a),r3(b)],['end',r3(c),r3(d_)],['stroke',['width',str(w)],['type','solid']],['layer',Q(B+l)],['uuid',UID()]]
    rc=lambda u,v,l,w:[L(-u,-v,u,-v,l,w),L(u,-v,u,v,l,w),L(u,v,-u,v,l,w),L(-u,v,-u,-v,l,w)]
    e=s['half']-s['w']/2-.25;f+=[L(-e,k*s['bw'],e,k*s['bw'],'.SilkS',.15) for k in(1,-1)]+rc(s['cx'],s['cy'],'.CrtYd',.05)+rc(s['bl'],s['bw'],'.Fab',.1)
    for i,k in((0,-1),(1,1)):
        f.append(['pad',Q(str(i+1)),'smd','roundrect',['at',r3(k*s['half']),'0',r3(ang)],['size',str(s['w']),str(s['h'])],['layers',Q(B+'.Cu'),Q(B+'.Mask'),Q(B+'.Paste')],['roundrect_rratio',r3(.25/s['w'])]]+([['net',Q(nets[i])]] if nets else [])+[['pintype',Q('passive')]]*bool(nets)+[['uuid',UID()]])
    f+=[['embedded_fonts','no'],['model',Q(s['model']),['offset',['xyz','0','0','0']],['scale',['xyz','1','1','1']],['rotate',['xyz','0','0','0']]]]
    return f
sch=load(P+'VESC Shrimp_AMPLIFIER.kicad_sch');sy={}
for x in g(sch,'symbol'):
    for p in g(x,'property'):
        if p[1]=='Reference':sy[p[2]]=x
lib={l[1]:l for l in g(sch,'lib_symbols')[0][1:]};ADD=[];BF=[]
EF=lambda h=0:['effects',['font',['size','1.27','1.27']]]+([['hide','yes']] if h else [])
def lab(n,x,y,a):return ['global_label',Q(n),['shape','input'],['at',r3(x),r3(y),str(a)],['effects',['font',['size','1.27','1.27']],['justify','left' if a in(0,90) else 'right']],['uuid',UID()],['property',Q('Intersheetrefs'),Q('${INTERSHEET_REFS}'),['at',r3(x),r3(y),'0'],['hide','yes'],EF()]]
for j,a in enumerate(PC):
    ph='ABC'[j]
    for k,s in SP.items():
        n=('R20%d'%(j+1)) if k=='R' else 'C21%d'%(j+1);nets=['SH_'+ph,'SNUB_'+ph] if k=='R' else ['SNUB_'+ph,'LS_'+ph]
        uid=str(uuid.uuid4());fp=fpt(s,n,'B',*W(a,s['t'],s['y']),a,nets,uid);BF.append(fp)
        t=sy[{'R':'R126','C':'C135'}[k]];lid=g(t,'lib_id')[0][1];X=744.22+(137.16 if k=='R' else 160.02);Y=558.8+76.2*j+33.02
        c=copy.deepcopy(t);g(c,'at')[0][:]=['at',r3(X),r3(Y),'0'];g(c,'uuid')[0][1]=Q(uid)
        for m in g(c,'mirror'):c.remove(m)
        for p in g(c,'property'):c.remove(p)
        i=[q for q,e in enumerate(c) if isinstance(e,list) and e[0]=='pin'][0]
        pr={p[1]:p[2] for p in g(fp,'property')};pr['Footprint']=fp[1]
        c[i:i]=[['property',Q(u),Q(v),['at',r3(X),r3(Y+(-8.9 if u=='Reference' else 9.5)),'0'],EF(u!='Reference')] for u,v in pr.items()]
        for p in g(c,'pin'):g(p,'uuid')[0][1]=UID()
        for q in g(g(g(c,'instances')[0],'project')[0],'path'):g(q,'reference')[0][1]=Q(n)
        ADD.append(c)
        for u in g(lib[lid],'symbol'):
            for q in g(u,'pin'):
                px,py,pa=[float(v) for v in g(q,'at')[0][1:]];ADD.append(lab(nets[int(g(q,'number')[0][1])-1],X+px,Y-py,{0:180,180:0,90:270,270:90}[int(pa)]))
i=[k for k,x in enumerate(sch) if isinstance(x,list) and x[0]=='sheet_instances'][0];sch[i:i]=ADD
open(P+'VESC Shrimp_AMPLIFIER.kicad_sch','w',encoding='utf8').write(ser(sch)+'\n')
i=[k for k,x in enumerate(bd) if isinstance(x,list) and x[0]=='footprint'][-1]+1;bd[i:i]=BF
open(D,'w',encoding='utf8').write(ser(bd)+'\n')
for s in SP.values():
    f=fpt(s,'REF**','F',0,0,0,None,None);f[1]=Q(s['fp']);f=[e for e in f if not(isinstance(e,list) and e[0] in('at','path','sheetname','sheetfile','units','uuid'))]
    def fr(e):
        for i,y in enumerate(e):
            if isinstance(y,list):fr(y)
            elif isinstance(y,Q) and y.startswith('B.'):e[i]=Q('F.'+y[2:])
        for q in g(e,'justify'):
            if 'mirror' in q:q.remove('mirror')
            if len(q)==1:e.remove(q)
    fr(f);f[2:2]=[['version','20260206'],['generator',Q('pcbnew')],['generator_version',Q('10.0')]]
    open(P+LIB+'/'+s['fp']+'.kicad_mod','w').write(ser(f)+'\n')
print('added',[ref(f) for f in BF])
