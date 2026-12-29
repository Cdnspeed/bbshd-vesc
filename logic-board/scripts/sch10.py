import sys,copy,uuid,json,glob;sys.path.insert(0,'/root/w')
from sx import *
S=parse(open('/root/w/pk7/BBSHD Logic V7.kicad_sch').read());U=lambda:Q(str(uuid.uuid4()));r3=lambda v:('%.4f'%v).rstrip('0').rstrip('.')
def ren(e):
    for i,x in enumerate(e):
        if isinstance(x,list):ren(x)
        elif isinstance(x,Q) and x=='BBSHD Logic V7':e[i]=Q('BBSHD Logic V9')
ren(S)
sy={ref(s):s for s in g(S,'symbol')};ID=json.load(open('/root/w/ids8.json'));A=[];RN=[]
LIB='Idividual Parts Footprints, Symbols, 3D CAD:'
def setp(s,k,v):
    for p in g(s,'property'):
        if p[1]==k:p[2]=Q(v);return
    raise KeyError(k)
def gp(s,k):return next(p[2] for p in g(s,'property') if p[1]==k)
L=g(S,'lib_symbols')[0]
J=[x for x in g(parse(open('/root/w/root/usr/share/kicad/symbols/Jumper.kicad_sym').read()),'symbol') if x[1]=='SolderJumper_3_Open'][0]
J=copy.deepcopy(J);J[1]=Q('BBSHD:SolderJumper_3_Open');L.append(J)
base=g(sy['R117'],'instances')[0]
def mv(s,x,y):
    a=g(s,'at')[0];dx,dy=x-float(a[1]),y-float(a[2])
    def f(e):
        if isinstance(e,list):
            if e and e[0]=='at':e[1]=r3(float(e[1])+dx);e[2]=r3(float(e[2])+dy)
            else:
                for z in e:f(z)
    f(s)
def clone(src,r,x,y,rot=0,**kw):
    s=copy.deepcopy(sy[src]);i=[k for k,e in enumerate(s) if isinstance(e,list) and e[0]=='instances'][0];s[i]=copy.deepcopy(base)
    setp(s,'Reference',r)
    for p in g(s[i],'project'):
        for h in g(p,'path'):g(h,'reference')[0][1]=Q(r)
    u=U();g(s,'uuid')[0][1]=u;ID[r]=str(u);g(s,'dnp')[0][1]='no'
    for p in g(s,'pin'):
        if g(p,'uuid'):g(p,'uuid')[0][1]=U()
    mv(s,x,y);g(s,'at')[0][3]=str(rot)
    for k,v in kw.items():setp(s,k,v)
    A.append(s);return s
def place(s,k,x,y,a,just=None):
    p=next(p for p in g(s,'property') if p[1]==k);g(p,'at')[0][1:]=[r3(x),r3(y),str(a)];e=g(p,'effects')[0]
    for j in g(e,'justify'):e.remove(j)
    for j in g(e,'hide'):e.remove(j)
    for j in g(p,'hide'):p.remove(j)
    if just:e.append(['justify',just])
GL=[e for e in g(S,'global_label') if e[1]=='KEY'][0]
def lab(t,x,y,a):
    e=copy.deepcopy(GL);e[1]=Q(t);mv(e,x,y);g(e,'at')[0][3]=str(a);g(e,'uuid')[0][1]=U()
    ef=g(e,'effects')[0]
    for j in g(ef,'justify'):ef.remove(j)
    ef.append(['justify','left' if a in(0,90) else 'right'])
    for p in g(e,'property'):g(p,'at')[0][1:]=[r3(x),r3(y),'0']
    A.append(e)
def res(src,r,x,y,**kw):
    s=clone(src,r,x,y,90,**kw);place(s,'Reference',x,y-2.54,90);place(s,'Value',x-3.81,y+2.54,90,'left')
def sj(r,x,y,v):
    s=clone('R117',r,x,y,0);g(s,'lib_id')[0][1]=Q('BBSHD:SolderJumper_3_Open')
    for p in g(s,'property'):
        if p[1] in('Datasheet','Description'):p[2]=Q('')
    s[:]=[e for e in s if not(isinstance(e,list) and e[0]=='property' and e[1] not in('Reference','Value','Footprint','Datasheet','Description'))]
    setp(s,'Value',v);setp(s,'Footprint',LIB+'SolderJumper_3_Open');setp(s,'Description','Solder jumper, 3 pads, shipped open: no part to buy');g(s,'in_bom')[0][1]='no'
    p3=copy.deepcopy(g(s,'pin')[-1]);p3[1]=Q('3');g(p3,'uuid')[0][1]=U();s.insert(s.index(g(s,'pin')[-1])+1,p3)
    place(s,'Reference',x,y-5.08,0);place(s,'Value',x,y-2.794,0)
X=1016.0
P220={'Link':gp(sy['R35'],'Link')}
for r,n,y,w,c,rr,t in(('SJ1','DISPLAY DATA 1',375.92,'CAN H or UART TX','CANH','R203','SCK'),('SJ2','DISPLAY DATA 2',396.24,'CAN L or UART RX','CANL','R204','MISO')):
    sj(r,X,y,w);lab(c,X-5.08,y,180);lab(n,X,y+3.81,270);res('R35',rr,X+8.89,y);lab(t,X+12.7,y,0)
sj('SJ3',X,416.56,'KEY: HELD or BUTTON');lab('GND',X,420.37,270);lab('KEY BUTTON',X+5.08,416.56,0)
res('R117','R202',X-8.89,416.56,Value='RES 11K OHM 1% 1/16W 0402',Footprint=gp(sy['R35'],'Footprint'),**{'*Package/Footprint':'0402','Mfg Part #':'RC0402FR-0711KL','Link':'','Manufacturer':'YAGEO'});lab('KEY SIGNAL',X-12.7,416.56,180)
# KEY circuit: fitted again
for r in('D104','D105'):sy[r][:]=[e for e in sy[r] if not(isinstance(e,list) and e[0]=='property' and e[1]=='Your Instructions / Notes')]
for r in 'Q101 Q102 D103 D104 D105 R111 R112 R113 R114 R115 C114'.split():g(sy[r],'dnp')[0][1]='no'
for r in('D104','D105'):
    for k,v in(('Value','DIODE STANDARD 200V 200MA SOD123'),('Footprint',gp(sy['D109'],'Footprint')),('*Package/Footprint','SOD-123'),('Mfg Part #','BAV21W-7-F'),('Manufacturer','Diodes Incorporated'),('Link',''),('Description','Diode 200 V 200 mA')):setp(sy[r],k,v)
for k in('Value','Footprint','Mfg Part #','Link','Manufacturer','*Package/Footprint'):setp(sy['R117'],k,gp(sy['R115'],k));setp(sy['R111'],k,gp(sy['R116'],k))
J2=[x for x in g(parse(open('/root/w/root/usr/share/kicad/symbols/Jumper.kicad_sym').read()),'symbol') if x[1]=='SolderJumper_2_Open'][0]
J2=copy.deepcopy(J2);J2[1]=Q('BBSHD:SolderJumper_2_Open');L.append(J2)
for r_,y_,v_,p_,q_ in(('SJ4',416.56,'KEY: HELD','KEY','KEY HELD'),('SJ5',426.72,'KEY: BUTTON','SUPPLY FUSED','BUTTON SUPPLY')):
    sj(r_,X+45.72,y_,v_);z_=A[-1];z_.remove([p for p in g(z_,'pin') if p[1]=='3'][0]);g(z_,'lib_id')[0][1]=Q('BBSHD:SolderJumper_2_Open');setp(z_,'Footprint',LIB+'SolderJumper_2_Open');setp(z_,'Description','Solder jumper, 2 pads, shipped open: no part to buy')
    lab(p_,X+40.64,y_,180);lab(q_,X+50.8,y_,0)
s_=clone('D109','D201',X+45.72,396.24,0);place(s_,'Reference',X+45.72,393.7,0);place(s_,'Value',X+45.72,399.0,0);lab('+3.3V VCC',X+45.72-3.81,396.24,180);lab('KEY SIGNAL',X+45.72+3.81,396.24,0)
for k_,v_ in(('Value','MOSFET P-CH 30V 4.3A SOT23'),('Mfg Part #','AO3407A'),('Manufacturer','Alpha & Omega Semiconductor'),('Link','')):setp(sy['Q101'],k_,v_)
S.remove(sy['#PWR0204']);lab('KEY BUTTON',999.49,168.91,270)
for e in g(S,'global_label'):
    a=g(e,'at')[0]
    if e[1]=='SUPPLY FUSED' and a[1:3]==['925.83','170.18']:e[1]=Q('BUTTON SUPPLY');RN.append(1)
    if e[1]=='KEY' and a[1:3]==['1018.54','256.54']:e[1]=Q('KEY HELD');RN.append(2)
    if a[1:3]==['676.91','537.21']:assert e[1]=='CANH';e[1]=Q('DISPLAY DATA 1')
    if a[1:3]==['676.91','560.07']:assert e[1]=='CANL';e[1]=Q('DISPLAY DATA 2')
k=0
for e in g(S,'text'):
    if e[1].startswith('V7: display switches'):e[1]=Q('V9: KEY (PL, orange wire). Set by jumpers SJ3, SJ4 and SJ5.\\nHELD: display holds battery voltage here while on (Waveshare 1.75).\\nBUTTON: display pulls this pin to ground while its button is pressed.');k+=1
    elif e[1].startswith('V7: BATTERY'):e[1]=Q(e[1].replace('V7:','V9:'));k+=1
    elif e[1].startswith('CANbus communication.\\nConnect'):e[1]=Q('V9: DISPLAY DATA. Jumpers SJ1 and SJ2 choose CAN (Bafang CAN display) or 3.3 V UART (Waveshare 1.75).\\nH24 = CANH or UART TX (from the controller). H25 = CANL or UART RX (to the controller).\\n\\n'+e[1]);k+=1
    elif e[1].startswith('Rotary encoder communicaion'):e[1]=Q('V9: SCK and MISO are shared with the UART display. Do not use an encoder here with SJ1 and SJ2 set to UART.\\n\\n'+e[1]);k+=1
    elif e[1].startswith('V7 DISPLAY POWER'):
        k+=1;e[1]=Q('V9 DISPLAY POWER, KEY AND DATA\\n\\nAll five jumpers are shipped open.\\nKEY HELD: SJ3 to HELD, SJ4 closed, SJ5 open. KEY BUTTON: SJ3 to BUTTON, SJ4 open, SJ5 closed. Never close SJ4 and SJ5 together.\\n\\nWaveshare 1.75 (UART, holds battery voltage on KEY): SJ1 UART, SJ2 UART, KEY HELD.\\nNever set SJ1 and SJ2 to CAN with the Waveshare connected: up to 4.5 V on its RX pin.\\nBafang CAN display: SJ1 CAN, SJ2 CAN. KEY HELD if it puts battery voltage on KEY, KEY BUTTON if it pulls KEY to ground.\\nMeasure the real display before choosing.\\n\\nHELD: R201 and R110 turn KEY into the enable voltage of U101, on above about 22 V, off below about 20.5 V. C201 filters bounce.\\nR202 beside R117 scales KEY for the processor (84 V reads about 2.3 V on PA3).\\nBUTTON: the original Shrimp circuit. Q102 lets the processor hold the power on; R117 alone gives the original KEY scaling.\\nSJ5 is the only battery feed of the button circuit. Open (HELD) the board draws only the shutdown current of U101; closed (BUTTON) R111 draws about 0.2 mA at 84 V.\\nD104 and D105 are 200 V parts and D201 clamps the processor pin to 3.3 V, in case battery voltage reaches KEY in the wrong setting.\\nBUTTON needs firmware that drives PC15 high to hold the power on straight after reset.\\nBUTTON limit: leakage from KEY to ground (a wet connector) can turn the board on, at about 300k for a typical Q101, 700k for the lowest threshold, 2M when hot. HELD is not affected.\\n\\nUART uses PC10 (TX) and PC11 (RX), UART4 in the firmware. R203 and R204 protect the pins.')
assert k==5 and sorted(RN)==[1,2]
i=[k for k,e in enumerate(S) if isinstance(e,list) and e[0]=='sheet_instances'][0];S[i:i]=A
open('/root/w/s10.kicad_sch','w').write(ser(S)+'\n');json.dump(ID,open('/root/w/ids10.json','w'));print(len(A))
