import sys,shutil,os,json,copy;sys.path.insert(0,'/root/w')
from sx import *
if os.path.exists('/root/w/pk15'):shutil.rmtree('/root/w/pk15')
shutil.copytree('/root/w/pk14','/root/w/pk15')
D='/root/w/pk15/'
for e in('kicad_pcb','kicad_pro','kicad_sch'):os.rename(D+'BBSHD Logic V13.'+e,D+'BBSHD Logic V14.'+e)
p=D+'BBSHD Logic V14.kicad_pro';t=open(p).read().replace('BBSHD Logic V13','BBSHD Logic V14');open(p,'w').write(t)
F=D+'BBSHD Logic V14.kicad_sch';S=parse(open(F).read());n=0
def ren(e):
    global n
    for i,x in enumerate(e):
        if isinstance(x,list):ren(x)
        elif isinstance(x,Q) and x=='BBSHD Logic V13':e[i]=Q('BBSHD Logic V14');n+=1
ren(S);sy={ref(s):s for s in g(S,'symbol')};L=g(S,'lib_symbols')[0];print('renamed',n)
def setp(s,k,v):
    for p in g(s,'property'):
        if p[1]==k:p[2]=Q(v);return 1
LB='Idividual Parts Footprints, Symbols, 3D CAD:'
C={}
def put(refs,val,mpn,man,**k):
    for r in refs.split():C[r]={'Value':val,'Mfg Part #':mpn,'Manufacturer':man,'Link':'','Manufacturer_Name':man,'Manufacturer_Part_Number':mpn,**k}
UR='UNI-ROYAL';SA='Samsung Electro-Mechanics';FH='Fenghua'
put('C4 C5 C9 C10 C11 C12 C36 C131 C132','CAP CER 2.2UF 6.3V X5R 0402','CL05A225MQ5NSNC',SA)
put('C201','CAP CER 1UF 25V X5R 0402','CL05A105KA5NQNC',SA)
put('C104','CAP CER 47PF 50V C0G/NP0 0603','CL10C470JB8NNNC',SA)
put('C106 C108','CAP CER 22UF 25V X5R 1206','CL31A226KAHNNNE',SA)
put('C2 C8','CAP CER 33PF 50V C0G/NP0 0402','0402CG330J500NT',FH)
put('R104','RES 330K OHM 1% 1/10W 0603','0603WAF3303T5E',UR)
put('R106','RES 470K OHM 1% 1/10W 0603','0603WAF4703T5E',UR)
put('R105 R110 R112','RES 51K OHM 1% 1/10W 0603','0603WAF5102T5E',UR)
put('R109','RES 27K OHM 1% 1/16W 0402','0402WGF2702TCE',UR)
put('R108','RES 5.1K OHM 1% 1/16W 0402','0402WGF5101TCE',UR)
put('R178 R179 R149 R151 R153 R164 R168','RES 2K OHM 1% 1/16W 0402','0402WGF2001TCE',UR)
put('R111','RES 330K OHM 1% 1/8W 0805 (150V)','0805W8F3303T5E',UR)
put('R116 R201 R211','RES 680K OHM 1% 1/8W 0805 (150V)','0805W8F6803T5E',UR)
put('R117','RES 180K OHM 1% 1/10W 0603','0603WAF1803T5E',UR)
put('R202','RES 22K OHM 1% 1/16W 0402','0402WGF2202TCE',UR)
put('R144 R145','RES 56 OHM 1% 1/10W 0603','0603WAF560JT5E',UR)
put('D104 D105 D109 D119 D201','DIODE STANDARD 1000V 1A SOD123FL','SM4007PL','MDD')
put('D106 D107 D111 D112 D113 D114 D116 D117 D118 D126','TVS DIODE 5VWM 9.2VC 200W SOD123FL','SMF5.0A','hongjiacheng')
put('D108','DIODE ZENER 3.9V 1W SOD123','MM1W3V9','hongjiacheng')
put('D115 D203','DIODE SCHOTTKY 20V 1A SOD323','B5817WS','hongjiacheng')
put('Q101','MOSFET P-CH 30V SOT23','HL2307','hongjiacheng')
put('Q102 Q103 Q104 Q105','MOSFET N-CH 100V 170MA SOT23','BSS123','hongjiacheng',Footprint=LB+'SOT-23')
put('Y1','CRYSTAL 8.0000MHZ 20PF 5032','X50328MSB2GI','YXC',Footprint=LB+'Crystal_5032_2pads')
for r,v in C.items():
    if r not in sy:print('missing',r);continue
    for k,x in v.items():setp(sy[r],k,x)
# two-pad crystal: symbol pins 2 and 4 go
NM='CRYSTAL_5032';y=sy['Y1'];u=copy.deepcopy(next(x for x in g(L,'symbol') if x[1]=='Device:Crystal_GND24'))
def rl(e):
    for i,x in enumerate(e):
        if isinstance(x,list):rl(x)
        elif isinstance(x,Q) and 'Crystal_GND24' in x:e[i]=Q(x.replace('Device:','').replace('Crystal_GND24',NM))
rl(u)
for z in g(u,'symbol'):
    for p in list(g(z,'pin')):
        if g(p,'number')[0][1] in('2','4'):z.remove(p)
lib=copy.deepcopy(u);u[1]=Q(NM+':'+NM);L.append(u)
open(D+'Idividual Parts Footprints, Symbols, 3D CAD/'+NM+'.kicad_sym','w').write(ser(['kicad_symbol_lib',['version','20241209'],['generator',Q('kicad_symbol_editor')],lib])+'\n')
t=open(D+'sym-lib-table').read();l=[x for x in t.split('\n') if '"PROGRAM_HEADER"' in x][0];open(D+'sym-lib-table','w').write(t.replace(l,l+'\n'+l.replace('PROGRAM_HEADER',NM)))
g(y,'lib_id')[0][1]=Q(NM+':'+NM)
for p in list(g(y,'pin')):
    if p[1] in('2','4'):y.remove(p)
if not any(g(s,'lib_id')[0][1]=='Device:Crystal_GND24' for s in g(S,'symbol')):L.remove(next(x for x in g(L,'symbol') if x[1]=='Device:Crystal_GND24'))
X,Y=370.84,106.68;pts=[(X,Y-6.35),(X,Y+6.35)]
near=lambda a,b:abs(a[0]-b[0])<.02 and abs(a[1]-b[1])<.02
wires=[(w,[tuple(map(float,q[1:3])) for q in g(w,'pts')[0][1:]]) for w in g(S,'wire')]
for w,q in wires:
    if any(near(a,b) for a in q for b in pts):S.remove(w)
for s in g(S,'symbol'):
    a=tuple(map(float,g(s,'at')[0][1:3]))
    if abs(a[0]-X)<8 and abs(a[1]-Y)<16:print(ref(s),a,g(s,'lib_id')[0][1])

bad=[(370.84,96.52),(364.49,96.52),(364.49,116.84),(370.84,116.84),(370.84,119.38)]
for w in g(S,'wire'):
    q=[tuple(map(float,z[1:3])) for z in g(w,'pts')[0][1:]]
    if all(any(near(z,b) for b in bad) for z in q):S.remove(w)
for w in g(S,'junction'):
    if near(tuple(map(float,g(w,'at')[0][1:3])),(370.84,116.84)):S.remove(w)
S.remove(sy['#PWR0191'])
open(F,'w').write(ser(S)+'\n')
json.dump({r:{p[1]:p[2] for p in g(sy[r],'property')} for r in C if r in sy},open('/root/w/fld15.json','w'))
