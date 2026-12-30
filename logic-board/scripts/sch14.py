import sys,copy,uuid,json;sys.path.insert(0,'/root/w')
from sx import *
F='/root/w/pk14/BBSHD Logic V13.kicad_sch';S=parse(open('/root/w/pk13/BBSHD Logic V12.kicad_sch').read());U=lambda:Q(str(uuid.uuid4()));n=0
def ren(e):
    global n
    for i,x in enumerate(e):
        if isinstance(x,list):ren(x)
        elif isinstance(x,Q) and x=='BBSHD Logic V12':e[i]=Q('BBSHD Logic V13');n+=1
ren(S);sy={ref(s):s for s in g(S,'symbol')};L=g(S,'lib_symbols')[0];print('renamed',n)
FP='Idividual Parts Footprints, Symbols, 3D CAD:Header_Program_4+3_P2.54mm';NM='PROGRAM_HEADER'
def setp(s,k,v):
    for p in g(s,'property'):
        if p[1]==k:p[2]=Q(v);return 1
u=next(x for x in g(L,'symbol') if 'TagConnect' in x[1])
def rl(e):
    for i,x in enumerate(e):
        if isinstance(x,list):rl(x)
        elif isinstance(x,Q) and 'Conn_ARM_SWD_TagConnect_TC2030-NL' in x:e[i]=Q(x.replace('Connector:','').replace('Conn_ARM_SWD_TagConnect_TC2030-NL',NM))
rl(u);u[1]=Q(NM+':'+NM)
new={'1':('1','VCC_+3.3V','passive',-10.16,5.08,0),'5':('2','GND','passive',-10.16,-5.08,0),'2':('4','SWCLK','passive',10.16,5.08,180),'4':('3','SWDIO','passive',10.16,0,180),'6':('5','NRST','passive',10.16,-5.08,180),'3':('6','BT_SWDIO','passive',10.16,-10.16,180)}
last=None
for z in g(u,'symbol'):
    for p in g(z,'pin'):
        a=new[g(p,'number')[0][1]];g(p,'number')[0][1]=Q(a[0]);g(p,'name')[0][1]=Q(a[1]);p[1]=a[2];p[2]='line';g(p,'at')[0][1:]=[str(a[3]),str(a[4]),str(a[5])]
        if a[0]=='6':last=(z,p)
    for r in g(z,'circle'):z.remove(r)
    for r in g(z,'rectangle'):
        c=sorted([g(r,'start')[0],g(r,'end')[0]],key=lambda q:float(q[2]));c[0][2]='-17.78';print(ser(r)[:160])
p=copy.deepcopy(last[1]);g(p,'number')[0][1]=Q('7');g(p,'name')[0][1]=Q('BT_SWCLK');g(p,'at')[0][2]='-15.24';last[0].append(p)
V={'Value':'PROGRAMMING HEADER','Footprint':FP,'Datasheet':'','Description':'2.54 mm pin header holes, 4 + 3 pins, for the processor and the Bluetooth module'}
for k,v in V.items():setp(u,k,v)
lib=copy.deepcopy(u);lib[1]=Q(NM);D='/root/w/pk14/';FL='Idividual Parts Footprints, Symbols, 3D CAD/'
open(D+FL+NM+'.kicad_sym','w').write(ser(['kicad_symbol_lib',['version','20241209'],['generator',Q('kicad_symbol_editor')],lib])+'\n')
t=open('/root/w/pk13/sym-lib-table').read();l=[x for x in t.split('\n') if '"AP2553W6"' in x][0];open(D+'sym-lib-table','w').write(t.replace(l,l+'\n'+l.replace('AP2553W6',NM)))
s=sy['P7'];g(s,'lib_id')[0][1]=Q(NM+':'+NM)
for k,v in V.items():setp(s,k,v)
pp=g(s,'pin')
q=copy.deepcopy(pp[0]);q[1]=Q('7');g(q,'uuid')[0][1]=U();s.insert(s.index(pp[-1])+1,q)
for q in g(s,'property'):
    if q[1]=='Value':g(q,'at')[0][1:3]=['40.64','81.28']
# Bluetooth half goes
for r in('P8','#PWR0165','#PWR027'):S.remove(sy[r])
P8={(85.09,55.88),(85.09,66.04),(90.17,60.96),(110.49,66.04),(30.48,60.96)};k=0
for w in list(g(S,'wire')):
    if tuple(map(float,g(w,'pts')[0][1][1:3])) in P8 or tuple(map(float,g(w,'pts')[0][2][1:3])) in P8:S.remove(w);k+=1
for w in list(g(S,'no_connect')):
    if tuple(map(float,g(w,'at')[0][1:3])) in P8:S.remove(w);k+=1
print('removed',k)
for e in g(S,'global_label'):
    if e[1] in('NRF_SWCLK','NRF_SWDIO') and abs(float(g(e,'at')[0][1])-110.49)<.01:
        y={'NRF_SWDIO':71.12,'NRF_SWCLK':76.2}[e[1]];dx=50.8-float(g(e,'at')[0][1]);dy=y-float(g(e,'at')[0][2])
        for a in [g(e,'at')[0]]+[g(q,'at')[0] for q in g(e,'property')]:a[1]='%.2f'%(float(a[1])+dx);a[2]='%.2f'%(float(a[2])+dy)
val=lambda r:next(p[2] for p in g(sy[r],'property') if p[1]=='Value')
def like(r,o,**kw):
    for p in g(sy[o],'property'):
        if p[1] in('Value','Manufacturer','Mfg Part #','Link','Description','Manufacturer_Name','Manufacturer_Part_Number'):setp(sy[r],p[1],p[2])
    for k,v in kw.items():setp(sy[r],{'MPN':'Mfg Part #'}.get(k,k),v)
like('R166','R165');Z=dict(Link='',Manufacturer='UNI-ROYAL')
for r,v,m in(('R167','RES 3.3K OHM 1% 1/16W 0402','0402WGF3301TCE'),('R202','RES 12K OHM 1% 1/16W 0402','0402WGF1202TCE')):
    for k,x in dict(Value=v,Manufacturer='UNI-ROYAL',**{'Mfg Part #':m,'Link':''}).items():setp(sy[r],k,x)
for k,x in {'Value':'DIODE ZENER 12V 500MW SOD123','Mfg Part #':'MM1Z12','Manufacturer':'','Link':''}.items():setp(sy['D103'],k,x)
for r in('D109','D119','D201'):like(r,'D104')
print({r:(val(r),next((p[2] for p in g(sy[r],'property') if p[1]=='Mfg Part #'),None)) for r in('R165','R166','R167','R202','D103','D109','D104')})
for e in g(S,'text'):
    if e[1].startswith('Programming interface for Bluetooth') or ('luetooth' in e[1] and 'Pads on the board' in e[1]):e[1]=Q('V13: moved. The Bluetooth module is programmed through P7,\\npins 6 (SWDIO) and 7 (SWCLK), with 3.3 V and GND on pins 1 and 2.')
    elif 'Pads on the board to connect' in e[1]:e[1]=Q('Programming header for the STM32 (pins 1 to 5) and the Bluetooth module (pins 1, 2, 6, 7).\\n2.54 mm pin header holes for an ST-Link or J-Link with plain jumper wires.')
    if 'P8' in e[1] or 'Tag' in e[1] or 'BLE prog' in e[1] or 'SWD' in e[1]:print(repr(e[1]));e[1]=Q(e[1].replace('through P8','through P7 pins 6 and 7'))
open(F,'w').write(ser(S)+'\n')
json.dump({r:{p[1]:p[2] for p in g(sy[r],'property')} for r in('P7','R166','R167','R202','D103','D109','D119','D201')},open('/root/w/fld14.json','w'))
