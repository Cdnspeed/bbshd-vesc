import sys,copy,uuid,json;sys.path.insert(0,'/root/w')
from sx import *
S=parse(open('/root/w/pk9/BBSHD Logic V9.kicad_sch').read());U=lambda:Q(str(uuid.uuid4()));r3=lambda v:('%.4f'%v).rstrip('0').rstrip('.')
sub=[('BBSHD Logic V9','BBSHD Logic V10')]
def ren(e):
    for i,x in enumerate(e):
        if isinstance(x,list):ren(x)
        elif isinstance(x,Q) and x=='BBSHD Logic V9':e[i]=Q('BBSHD Logic V10')
ren(S);sy={ref(s):s for s in g(S,'symbol')};ID=json.load(open('/root/w/ids10.json'));A=[]
LIB='Idividual Parts Footprints, Symbols, 3D CAD:'
def setp(s,k,v):
    for p in g(s,'property'):
        if p[1]==k:p[2]=Q(v);return
def mv(s,x,y):
    a=g(s,'at')[0];dx,dy=x-float(a[1]),y-float(a[2])
    def f(e):
        if isinstance(e,list):
            if e and e[0]=='at':e[1]=r3(float(e[1])+dx);e[2]=r3(float(e[2])+dy)
            else:
                for z in e:f(z)
    f(s)
base=g(sy['R117'],'instances')[0]
def place(s,k,x,y,a,just=None):
    p=next(p for p in g(s,'property') if p[1]==k);g(p,'at')[0][1:]=[r3(x),r3(y),str(a)];e=g(p,'effects')[0]
    for j in g(e,'justify')+g(e,'hide'):e.remove(j)
    for j in g(p,'hide'):p.remove(j)
    if just:e.append(['justify',just])
def clone(src,r,x,y,rot,**kw):
    s=copy.deepcopy(sy[src]);i=[k for k,e in enumerate(s) if isinstance(e,list) and e[0]=='instances'][0];s[i]=copy.deepcopy(base);setp(s,'Reference',r)
    for p in g(s[i],'project'):
        for h in g(p,'path'):g(h,'reference')[0][1]=Q(r)
    u=U();g(s,'uuid')[0][1]=u;ID[r]=str(u);g(s,'dnp')[0][1]='no'
    for m in g(s,'mirror'):s.remove(m)
    for p in g(s,'pin'):
        if g(p,'uuid'):g(p,'uuid')[0][1]=U()
    mv(s,x,y);g(s,'at')[0][3]=str(rot)
    for k,v in kw.items():setp(s,k,v)
    A.append(s);return s
GL=[e for e in g(S,'global_label') if e[1]=='KEY'][0]
def lab(t,x,y,a):
    e=copy.deepcopy(GL);e[1]=Q(t);mv(e,x,y);g(e,'at')[0][3]=str(a);g(e,'uuid')[0][1]=U();ef=g(e,'effects')[0]
    for j in g(ef,'justify'):ef.remove(j)
    ef.append(['justify','left' if a in(0,90) else 'right'])
    for p in g(e,'property'):g(p,'at')[0][1:]=[r3(x),r3(y),'0']
    A.append(e)
def text(t,x,y):
    e=copy.deepcopy(next(e for e in g(S,'text') if e[1]=='Current sensors amplifier'));e[1]=Q(t);g(e,'at')[0][1:3]=[r3(x),r3(y)];g(e,'uuid')[0][1]=U()
    ef=g(e,'effects')[0]
    for j in g(ef,'justify'):ef.remove(j)
    ef.append(['justify','left','top']);A.append(e)
def part(s,val,mpn,mk,fp=None,pk=None,desc=None):
    for k,v in(('Value',val),('Mfg Part #',mpn),('Manufacturer',mk),('Link',''),('Footprint',LIB+fp if fp else None),('*Package/Footprint',pk),('Description',desc)):
        if v is not None:setp(s,k,v)
# amplifier input resistors
X=1068.07
for i,(r,n) in enumerate((('R205','SHUNT HIGH A'),('R206','SHUNT LOW A'),('R207','SHUNT HIGH B'),('R208','SHUNT LOW B'),('R209','SHUNT HIGH C'),('R210','SHUNT LOW C'))):
    y=563.88+10.16*i;s=clone('R35',r,X,y,90);part(s,'RES 10 OHM 1% 1/16W 0402','RC0402FR-0710RL','YAGEO',desc='');place(s,'Reference',X,y-2.54,90);place(s,'Value',X-7.62,y+2.54,90,'left')
    lab(n,X-3.81,y,180);lab(n+' IN',X+3.81,y,0)
k=0
for e in g(S,'global_label'):
    a=g(e,'at')[0]
    if e[1].startswith('SHUNT') and 480<float(a[2])<520:e[1]=Q(e[1]+' IN');k+=1
assert k==6
# hall filter capacitors, converter bypass
for c,x,n,src in(('C202',1040.13,'HALL U SIGNAL','C103'),('C203',1057.91,'HALL V SIGNAL','C103'),('C204',1075.69,'HALL W SIGNAL','C103'),('C205',1093.47,'+12V','C103')):
    y=655.32;s=clone('C116',c,x,y,0);place(s,'Reference',x+2.54,y-1.27,0,'left');place(s,'Value',x+2.54,y+1.27,0,'left');lab(n,x,y-3.81,90);lab('GND',x,y+3.81,270)
    if c!='C205':part(s,'CAP CER 1NF 100V X8R 0402','CGA2B2X8R2A102K050BA','TDK',desc='')
    else:part(s,'CAP CER 0.1UF 50V X7R 0402','CGA2B3X7R1H104K050EE','TDK',desc='')
text('V10 ADDITIONS\\n\\nR205 to R210: 10 ohm in series with each current sensing input of IC101.\\nThey limit the current when switching spikes push the inputs below ground.\\n10 ohm is the most the amplifier allows. Placed beside IC101.\\n\\nLIMIT: keep the total load on 5 V (display, sensors, throttle)\\nunder about 0.4 A. More can pull down the 12 V gate drive supply.\\nFIRMWARE: turn off the processor\'s internal pull-ups on the hall\\ninputs. With 10k in series the low level is otherwise too high.',1036.32,538.48)
text('C202 to C204: 1 nF noise filter on each hall signal, beside the processor.\\nC205: 0.1 uF beside pins VIN and GND of U103.',1036.32,673.1)
part(sy['R167'],'RES 3.6K OHM 1% 1/16W 0402','RC0402FR-073K6L','YAGEO',desc='')
part(sy['L101'],'FIXED IND 68UH 1.6A 208MOHM SMD','SRR1050A-680Y','Bourns',desc='')
part(sy['L102'],'FIXED IND 10UH 4.5A 68MOHM SMD','SMMS0630-100M','Shun Xiang Nuo','SMMS0630-100M',desc='');[sy['L102'].remove(p) for p in g(sy['L102'],'property') if p[1] not in('Reference','Value','Footprint','Datasheet','Description','Manufacturer','Mfg Part #')]
part(sy['C109'],'CAP CER 0.1UF 50V X7R 0402','CGA2B3X7R1H104K050EE','TDK',desc='')
part(sy['U103'],'IC REG BUCK ADJ 3A TSOT23-6 SCT2330TVBR','SCT2330TVBR','Silicon Content Technology','SCT2330TVBR',desc='')
for r in('U103','L101','L102','C109','R167'):setp(sy[r],'Datasheet','')
g(sy['U103'],'lib_id')[0][1]=Q('SCT2330TVBR:SCT2330TVBR')
L=g(S,'lib_symbols')[0];u=next(x for x in g(L,'symbol') if x[1]=='RT8259GJ6:RT8259GJ6')
def rl(e,m):
    for i,x in enumerate(e):
        if isinstance(x,list):rl(x,m)
        elif isinstance(x,Q):
            for a,b in m:x=Q(x.replace(a,b))
            e[i]=x
u[1]=Q('SCT2330TVBR:SCT2330TVBR');rl(u[2:],[]);[rl(e,[('RT8259GJ6','SCT2330TVBR'),('RT8258GJ6','SCT2330TVBR')]) for e in u[2:]]
M={'1':('6','BST'),'2':('4','GND'),'3':('1','FB'),'4':('2','EN'),'5':('3','VIN'),'6':('5','SW')};pins=[p for z in g(u,'symbol') for p in g(z,'pin')];assert len(pins)==6
for p in pins:
    o=g(p,'number')[0][1];g(p,'number')[0][1]=Q(M[o][0]);g(p,'name')[0][1]=Q(M[o][1]);
    if M[o][1]=='SW':p[1]='output'
lib=copy.deepcopy(u);lib[1]=Q('SCT2330TVBR')
open('/root/w/pk11/Idividual Parts Footprints, Symbols, 3D CAD/SCT2330TVBR.kicad_sym','w').write(ser(['kicad_symbol_lib',['version','20241209'],['generator',Q('kicad_symbol_editor')],lib])+'\n')
# instance pins: only the numbers are listed there, and all six stay
def rmw(P):
    for w in g(S,'wire'):
        if sorted((float(p[1]),float(p[2])) for p in g(g(w,'pts')[0],'xy'))==sorted(P):S.remove(w);return
    raise KeyError(P)
for P in([(769.62,64.77),(767.08,64.77)],[(767.08,64.77),(767.08,69.85)],[(777.24,64.77),(779.78,64.77)],[(817.88,64.77),(820.42,64.77)],[(828.04,64.77),(847.09,64.77)]):rmw(P)
for j in list(g(S,'junction')):
    if tuple(map(float,g(j,'at')[0][1:3])) in((779.78,64.77),(817.88,64.77),(847.09,64.77)):S.remove(j)
for r in('D101','D102','#PWR0196'):S.remove(sy[r]);ID.pop(r,None)
for e in g(S,'text'):
    if e[1].startswith('1.2V divided'):e[1]=Q('Feedback, 0.8 V. V10: SCT2330 replaces the discontinued RT8259 (D101 and D102 no longer needed).')
    e[1]=Q(e[1].replace('V9:','V10:').replace('V9 DISPLAY','V10 DISPLAY'))
i=[k for k,e in enumerate(S) if isinstance(e,list) and e[0]=='sheet_instances'][0];S[i:i]=A
open('/root/w/pk11/BBSHD Logic V10.kicad_sch','w').write(ser(S)+'\n');json.dump(ID,open('/root/w/ids11.json','w'));print(len(A))
