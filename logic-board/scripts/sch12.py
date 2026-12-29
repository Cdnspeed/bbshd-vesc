import sys,copy,uuid,json;sys.path.insert(0,'/root/w')
from sx import *
S=parse(open('/root/w/pk11/BBSHD Logic V10.kicad_sch').read());U=lambda:Q(str(uuid.uuid4()));r3=lambda v:('%.4f'%v).rstrip('0').rstrip('.')
sub=[('BBSHD Logic V10','BBSHD Logic V11')]
def ren(e):
    for i,x in enumerate(e):
        if isinstance(x,list):ren(x)
        elif isinstance(x,Q) and x=='BBSHD Logic V10':e[i]=Q('BBSHD Logic V11')
ren(S);sy={ref(s):s for s in g(S,'symbol')};ID=json.load(open('/root/w/ids11.json'));A=[]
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

L=g(S,'lib_symbols')[0]
# AP2553 symbol from the six pin one
u=copy.deepcopy(next(x for x in g(L,'symbol') if x[1]=='SCT2330TVBR:SCT2330TVBR'))
def rl(e):
    for i,x in enumerate(e):
        if isinstance(x,list):rl(x)
        elif isinstance(x,Q):e[i]=Q(x.replace('SCT2330TVBR','AP2553W6'))
rl(u);u[1]=Q('AP2553W6:AP2553W6')
# left side top to bottom: IN EN GND, right side: OUT ILIM FAULT
M={('-16.51','3.81'):('1','IN','power_in'),('-16.51','0'):('3','EN','input'),('-16.51','-3.81'):('2','GND','power_in'),('16.51','3.81'):('6','OUT','power_out'),('16.51','0'):('5','ILIM','passive'),('16.51','-3.81'):('4','~{FAULT}','open_collector')}
n=0
for z in g(u,'symbol'):
    for p in g(z,'pin'):
        k=M[tuple(g(p,'at')[0][1:3])];g(p,'number')[0][1]=Q(k[0]);g(p,'name')[0][1]=Q(k[1]);p[1]=k[2];n+=1
assert n==6
L.append(u);lib=copy.deepcopy(u);lib[1]=Q('AP2553W6')
D='/root/w/pk12/';FL='Idividual Parts Footprints, Symbols, 3D CAD/'
open(D+FL+'AP2553W6.kicad_sym','w').write(ser(['kicad_symbol_lib',['version','20241209'],['generator',Q('kicad_symbol_editor')],lib])+'\n')
t=open(D+'sym-lib-table').read()
if 'AP2553W6' not in t:
    l=[x for x in t.split('\n') if '"SCT2330TVBR"' in x][0];open(D+'sym-lib-table','w').write(t.replace(l,l+'\n'+l.replace('SCT2330TVBR','AP2553W6')))
NC=g(S,'no_connect')
def refs(s,x,y,dx,dy):place(s,'Reference',x+dx,y+dy,0,'left');place(s,'Value',x+dx,y+dy+2.54,0,'left')
Y=590.55
# U104 limiter
s=clone('U103','U104',895.35,Y,0);g(s,'lib_id')[0][1]=Q('AP2553W6:AP2553W6');part(s,'IC USB SWITCH ADJ LIMIT SOT-26','AP2553W6-7','Diodes Incorporated','AP2553W6','SOT-26','');place(s,'Reference',887.73,Y-10.16,0,'left');place(s,'Value',887.73,Y-7.62,0,'left')
xl,xr=895.35-16.51,895.35+16.51
lab('+5V',xl,Y-3.81,180);lab('+5V',xl,Y,180);lab('GND',xl,Y+3.81,180);lab('DISPLAY 5V LIMITED',xr,Y-3.81,0);lab('DISPLAY LIMIT SET',xr,Y,0)
e=copy.deepcopy(NC[0]);g(e,'at')[0][1:]=[r3(xr),r3(Y+3.81)];g(e,'uuid')[0][1]=U();A.append(e)
y=632.46
for r,x,a,v in(('R212',868.68,'DISPLAY LIMIT SET',0),('C206',886.46,'+5V',1),('C207',904.24,'DISPLAY 5V LIMITED',1)):
    if v:s=clone('C205' if r!='C207' else 'C111',r,x,y,0)
    else:s=clone('R35',r,x,y,0);part(s,'RES 20K OHM 1% 1/16W 0402','RC0402FR-0720KL','YAGEO',desc='')
    refs(s,x,y,2.54,-1.27);lab(a,x,y-3.81,90);lab('GND',x,y+3.81,270)
x=922.02;s=clone('R174','R213',x,y,0);refs(s,x,y,2.54,-1.27);lab('DISPLAY 5V LIMITED',x,y-3.81,90);lab('GND',x,y+3.81,270)
x=939.8;yq=594.36;s=clone('D115','D203',x,yq,270);place(s,'Reference',x+2.54,yq-1.27,0,'left');place(s,'Value',x+2.54,yq+1.27,0,'left');lab('DISPLAY 5V LIMITED',x,yq-3.81,90);lab('GND',x,yq+3.81,270)
# diode: anode at the limiter, cathode at the jumper
y=609.6;x=965.2;s=clone('D115','D202',x,y,0);part(s,'DIODE SCHOTTKY 100V 5A SLIMSMA','VSSAF510-M3/H','Vishay','D_SMA','DO-221AC','');place(s,'Reference',x-2.54,y-5.08,0,'left');place(s,'Value',x-10.16,y+5.08,0,'left')
lab('DISPLAY 5V',x-3.81,y,180);lab('DISPLAY 5V LIMITED',x+3.81,y,0)
# selector
y=662.94;x=878.84;s=clone('SJ3','SJ7',x,y,0,Value='DISPLAY POWER: BAT+ or 5V');lab('DISPLAY BATTERY',x-5.08,y,180);lab('DISPLAY 5V',x+5.08,y,0);lab('DISPLAY SUPPLY',x,y+3.81,270)
# always on
y=640.08;x=939.8;s=clone('R201','R211',x,y-6.35,0);refs(s,x,y-6.35,2.54,-1.27);lab('SUPPLY FUSED',x,y-10.16,90);lab('KEY BYPASS',x,y-2.54,270)
x=939.8;yy=y+22.86;s=clone('SJ4','SJ6',x,yy,0,Value='KEY BYPASS: ALWAYS ON');lab('KEY BYPASS',x-5.08,yy,180);lab('CONTROLLER ON_OFF',x+5.08,yy,0)
k=0
for e in g(S,'global_label'):
    a=g(e,'at')[0]
    if e[1]=='DISPLAY BATTERY' and a[1]=='670.56':e[1]=Q('DISPLAY SUPPLY');k+=1
assert k==1
text('V11 ADDITIONS\\n\\nSJ7 chooses what the display wire H19 (BAT+) carries: battery voltage through fuse F1, or 5 V.\\nSet it BEFORE connecting a display. Battery voltage destroys a 5 V display.\\nU104 limits the display to about 1.25 A (R212), so a short in its cable does not pull down the board supplies.\\nD202 keeps battery voltage out of the 5 V supply, even if all three pads of SJ7 are joined.\\nR213 drains its leakage, so the output of U104 stays low while the board is off.\\nC207 (22 uF) and D203 stop the output of U104 swinging below ground when a cable short is cut off.\\n5 V is off while the controller is off, so a display on 5 V cannot switch the controller on.\\n\\nSJ6 closed: KEY is bypassed. The controller is on whenever the battery is connected and it always draws power.\\nSJ6 open: KEY works as before, with no parasitic draw. R211 keeps KEY safe if SJ4 is closed too.\\n\\nU101 must be the 1 A LM5164. The 0.5 A LM5163 is too small for a display on 5 V.',845.82,540)
for e in g(S,'text'):
    if e[1].startswith('V10 DISPLAY POWER, KEY'):e[1]=Q(e[1].replace('V10 DISPLAY','V11 DISPLAY').replace('All five jumpers are shipped open.','All seven jumpers are shipped open. SJ6 (KEY bypass) and SJ7 (display power) are in the V11 block.').replace('KEY HELD.\\nNever set','KEY HELD, SJ7 BAT+. On 5 V: SJ7 5V, and SJ6 closed or a switch on KEY.\\nNever set'))
    elif e[1].startswith('V10 ADDITIONS'):
        o='LIMIT: keep the total load on 5 V (display, sensors, throttle)\\nunder about 0.4 A. More can pull down the 12 V gate drive supply.';assert o in e[1];e[1]=Q(e[1].replace(o,'LIMIT: keep the total load on 5 V (display, sensors, throttle)\\nunder about 1.5 A, with the LM5164 as U101 (V11).'))
    elif 'BATTERY VOLTAGE output, live even' in e[1]:e[1]=Q('V11: DISPLAY POWER, set by SJ7. BAT+ setting: battery voltage, live even when the controller is off (fuse F1).\\n5V setting: limited 5 V, only while the controller is on. Connect to the display supply pin (P+, brown wire).')
i=[k for k,e in enumerate(S) if isinstance(e,list) and e[0]=='sheet_instances'][0];S[i:i]=A
open('/root/w/pk12/BBSHD Logic V11.kicad_sch','w').write(ser(S)+'\n');json.dump(ID,open('/root/w/ids12.json','w'));print(len(A))
