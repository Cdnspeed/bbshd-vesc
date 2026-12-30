import sys,shutil,os,json;sys.path.insert(0,'/root/w')
from sx import *
if os.path.exists('/root/w/pk16'):shutil.rmtree('/root/w/pk16')
shutil.copytree('/root/w/pk15','/root/w/pk16')
D='/root/w/pk16/'
for e in('kicad_pcb','kicad_pro','kicad_sch'):os.rename(D+'BBSHD Logic V14.'+e,D+'BBSHD Logic V15.'+e)
for x in('drc.json','erc.json'):
    if os.path.exists(D+x):os.remove(D+x)
p=D+'BBSHD Logic V15.kicad_pro';t=open(p).read().replace('BBSHD Logic V14','BBSHD Logic V15');open(p,'w').write(t)
F=D+'BBSHD Logic V15.kicad_sch';S=parse(open(F).read())
def ren(e):
    for i,x in enumerate(e):
        if isinstance(x,list):ren(x)
        elif isinstance(x,Q) and x=='BBSHD Logic V14':e[i]=Q('BBSHD Logic V15')
ren(S);sy={ref(s):s for s in g(S,'symbol')}
LB='Idividual Parts Footprints, Symbols, 3D CAD:';C={};pos=json.load(open('/root/w/pos.json'))
def put(refs,val,mpn,man,**k):
    for r in refs.split():
        sz=pos[r][3];v,m=(val,mpn) if isinstance(val,str) else (val[sz=='0603'],mpn[sz=='0603'])
        fp='LED_0805_2012Metric' if r in('D2','D3') else r[0]+('_0805_2012Metric_REDUCED' if sz=='0805' else '_0603_1608Metric_REDUCED')
        C[r]={'Value':v,'Mfg Part #':m,'Manufacturer':man,'Link':'','Manufacturer_Name':man,'Manufacturer_Part_Number':m,'Footprint':LB+fp,**k}
U='UNI-ROYAL';Y='YAGEO';SA='Samsung Electro-Mechanics'
def res(refs,name,code):put(refs,('RES %s 1%% 1/8W 0805'%name,'RES %s 1%% 1/10W 0603'%name),('0805W8F%sT5E'%code,'0603WAF%sT5E'%code),U)
put('C119 C120 C121 C122 C123',('CAP CER 0.1UF 50V X7R 0805','CAP CER 0.1UF 50V X7R 0603'),('CC0805KRX7R9BB104','CC0603KRX7R9BB104'),Y)
put('C124',('CAP CER 10NF 50V X7R 0805','CAP CER 10NF 50V X7R 0603'),('CL21B103KBANNNC','0603B103K500NT'),SA)
put('C36','CAP CER 2.2UF 50V X5R 0805','CL21A225KBQNNNE',SA)
res('R146','0 OHM JUMPER','0000');res('R147 R160 R165 R8','1K OHM','1001');res('R148 R203 R204 R37','220 OHM','2200');res('R164 R168','2K OHM','2001');res('R171','10K OHM','1002');res('R202','22K OHM','2202');res('R207 R208 R209 R210','10 OHM','100J');res('R142','22 OHM','220J');res('R145','56 OHM','560J');res('R117','180K OHM','1803')
put('R172','RES 2K OHM 0.1% 1/8W 0805','ERA-6AEB202V','Panasonic')
put('D2','LED RED CLEAR 0805','NCD0805R1','NationStar');put('D3','LED GREEN CLEAR 0805','KT-0805G','Hubei KENTO')
for r,v in C.items():
    for k,x in v.items():
        for p in g(sy[r],'property'):
            if p[1]==k:p[2]=Q(x)
open(F,'w').write(ser(S)+'\n')
json.dump({r:{p[1]:p[2] for p in g(sy[r],'property')} for r in C},open('/root/w/fld16.json','w'))
print(len(C),set(pos)-set(C))
